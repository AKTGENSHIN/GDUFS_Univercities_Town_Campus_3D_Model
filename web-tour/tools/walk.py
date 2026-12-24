"""Build web-tour/public/data/walk.bin from the open V1.0 file, without editing it.
blender -b --factory-startup --disable-autoexec campus.blend --python-exit-code 1 --python tools/walk.py
"""
from pathlib import Path
import hashlib
import struct

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "ede0233575a4536c8449301477410682a1ab15f5db47786d520a2404165e1bd5"
# Original XY metres, 25 cm horizontal samples, 5 cm vertical resolution.
RATE = 4
X, Y, W, H = -395, -845, 890*RATE, 1730*RATE
# A second floor in the two bores underneath Zhonghuan East Road.
BX, BY, BW, BH = -48, -282, 80*RATE, 80*RATE
HOLE = -100
DEAD = 255


def spans(a, b):
    """Expand parallel scan intervals into sample positions and source indices."""
    left = np.ceil(a-1e-5).astype(int)
    right = np.floor(b+1e-5).astype(int)
    size = np.maximum(0, right+1-left)
    index = np.repeat(np.arange(len(a)), size)
    pos = np.arange(len(index)) + (left - np.cumsum(size) + size)[index]
    return pos, index


def mix(p, q, value):
    d = q-p
    return p + d * ((value - p[:, 1]) / np.where(d[:, 1] == 0, 1, d[:, 1]))[:, None]


def raster(tri):
    """Scan the first two axes, interpolating depth along the third."""
    for start in range(0, len(tri), 16000):
        part = tri[start:start+16000]
        # Always use the longest edge in Y as one side.
        order = np.argsort(part[:, :, 1], axis=1)
        a, b, c = part[np.arange(len(part))[:, None], order].transpose(1, 0, 2)
        y, ix = spans(a[:, 1], c[:, 1])
        p = mix(a[ix], c[ix], y)
        use_ab = (y < b[ix, 1])[:, None]
        q = mix(np.where(use_ab, a[ix], b[ix]), np.where(use_ab, b[ix], c[ix]), y)
        # Avoid expanding the entire base terrain into one in-memory array.
        for first in range(0, len(ix), 1024):
            sl = slice(first, first + 1024)
            left, right = p[sl, 0], q[sl, 0]
            x, j = spans(np.minimum(left, right), np.maximum(left, right))
            if len(j):
                delta = right - left
                k = (x-left[j]) / np.where(abs(delta[j]) <= 1.e-8, 1, delta[j])
                z = p[sl, 2][j] + k * (q[sl, 2] - p[sl, 2])[j]
                yield x, y[sl][j], z


def read(seq, key, dtype, width=3):
    values = np.empty(len(seq)*width, dtype)
    seq.foreach_get(key, values)
    return values.reshape(-1, width) if width > 1 else values


def collect():
    """Separate supporting surfaces, water and obstacles using V1.0 names."""
    floors, walls, water, trees = [], [], [], []
    dg = bpy.context.evaluated_depsgraph_get()
    cache = {}
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH' or obj.hide_render or obj.name.startswith('展示台'):
            continue
        ev = obj.evaluated_get(dg)
        matrix = np.asarray(ev.matrix_world)
        name = obj.name
        collection = obj.users_collection[0].name
        box = np.array(ev.bound_box) @ matrix[:3, :3].T + matrix[:3, 3]
        if box[:, 2].min() > 8:
            continue
        if (collection.startswith('绿化') or
                any(word in name for word in ('密冠乔木', '垂水树冠', '连续树列', '乔木', '棕榈', ' · 叠冠'))):
            # A single contact at each tree base, so overhanging branches
            # don't close off the pedestrian paths underneath them.
            trees.append(matrix[:3, 3])
            continue

        mesh = ev.data
        key = mesh.as_pointer()
        if key not in cache:
            verts = read(mesh.vertices, "co", "f")
            tris = read(mesh.loop_triangles, "vertices", "i")
            mi = read(mesh.loop_triangles, "material_index", "i", 1)
            mats = [m.name if m else '' for m in mesh.materials]
            cache[key] = verts, tris, mi, mats
        verts, tris, mi, mats = cache[key]
        t = (verts @ matrix[:3, :3].T + matrix[:3, 3])[tris].astype('f')
        if not t.size:
            continue
        low = t[:, :, 2].min(axis=1)
        high = t[:, :, 2].max(axis=1)
        wet = np.isin(mi, [i for i, m in enumerate(mats) if '水面' in m or '深水区' in m])
        if np.any(wet):
            water.append(t[wet])
        # Ground near zero includes roads, curbs, grass, squares and tracks.
        # Limit the elevated exceptions to specifically modelled walks.
        support = (high <= .265) & (low > -5.0)
        if '凤凰山' in name:
            support[:] = True
        elif '石拱桥' in name or '铺石磨边' in name:
            support |= np.isin(mi, [i for i, m in enumerate(mats)
                                    if '桥面' in m or '砂浆缝' in m])
        elif any(word in name for word in ('踏步', '踏面', '宽阶', '门前平台', '石阶', '高台折角')):
            support |= (high < 5.0) & np.isin(mi, [i for i, m in enumerate(mats)
                                                  if '石' in m or '踏' in m or '缝' in m])
        elif name.startswith('图书馆 | 三角'):
            support |= (high <= 1.48) & np.isin(mi, [i for i, m in enumerate(mats)
                                                    if '花岗岩' in m or '压顶' in m])
        if not collection.startswith('场景配套') and np.any(support):
            floor = t[support & ~wet]
            n = np.cross(floor[:, 1]-floor[:, 0], floor[:, 2]-floor[:, 0])
            # Reject walls, steep banks and cap faces with zero area.
            floors.append(floor[abs(n[:, 2]) > .73 * np.linalg.norm(n, axis=1)])
        if name.startswith(('场地 |', '凤凰山')):
            continue
        limit = 6.9 if any(s in name for s in ('阶', '台', '体育馆', 'R16')) else 4.45
        keep = (low <= limit) & (high > .20)
        if box[:, 2].min() < -.16:
            keep |= (low < 2) & (high > -4.5)
        if keep.any():
            walls.append(t[keep & ~wet])
    return np.concatenate(floors), np.concatenate(water), walls, np.array(trees)


def pixels(points):
    t = points.astype('d')
    t[..., :2] = (t[..., :2] - (X, Y)) * RATE
    return t


def fill(floor, t, basement):
    ox, oy = (BX-X)*RATE, (BY-Y)*RATE
    for x, y, z in raster(pixels(t)):
        valid = (x >= 0) & (y >= 0) & (x < W) & (y < H)
        np.maximum.at(floor, (y[valid], x[valid]), z[valid])
        if basement is not None:
            lower = (x >= ox) & (y >= oy) & (x < ox+BW) & (y < oy+BH) & (z < -3)
            np.maximum.at(basement, (y[lower]-oy, x[lower]-ox), z[lower])


def obstacles(tri):
    # Project each face along its dominant normal. The two side views
    # catch thin vertical fences/walls invisible to a downward ray.
    t = pixels(tri)
    t[:, :, 2] *= RATE
    n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    dominant = np.argmax(abs(n), axis=1)
    for axis, order in enumerate(((1, 2, 0), (0, 2, 1), (0, 1, 2))):
        for p in raster(t[dominant == axis][:, :, order]):
            x, y, z = (p[order.index(a)] for a in range(3))
            yield np.rint(x).astype(int), np.rint(y).astype(int), z / RATE
    # Include railings and posts too narrow to cover even one sample.
    p = t.mean(1)
    yield np.rint(p[:, 0]).astype(int), np.rint(p[:, 1]).astype(int), p[:, 2]/RATE


def mark(floor, mask, x, y, z):
    h, w = floor.shape
    take = (x >= 0) & (x < w) & (y >= 0) & (y < h)
    if take.any():
        u, v = x[take], y[take]
        delta = z[take] - floor[v, u]
        bad = (delta > .31) & (delta < 1.87)
        mask[v[bad], u[bad]] = True


def library_landing(floor):
    # V1.0's platform lip crosses the last treads, jumping from 0.84 m
    # directly to 1.43 m. Blend the contact plane at that lip only.
    region = np.s_[(146-Y)*RATE:(199-Y)*RATE, (-132-X)*RATE:(-85-X)*RATE]
    yy, xx = np.mgrid[region]
    dx, dy = xx/RATE + X - 106.039, yy/RATE + Y - 316.098
    along = -.7989*dx - .60146*dy - 255.10
    across = -.60146*dx + .7989*dy
    tread = ((along > 2.25) & (along < 3.2) &
             (across > -13.5) & (across < 37) & (floor[region] > .45))
    ramp = np.minimum(1.43, .64 + .85 * (along-2.25))
    patch = floor[region]
    patch[tread] = np.maximum(patch[tread], ramp[tread])


def contact_grid(floor, mask):
    # Distance to a wall: at least one quarter metre at grid centres.
    mask |= floor < -4.8
    blocked = mask.copy()
    for axis in (0, 1):
        for direction in (-1, 1):
            blocked |= np.roll(mask, direction, axis)
    cells = np.clip(np.rint((floor+4.8)*20), 0, DEAD-1).astype('u1')
    cells[blocked] = DEAD
    return cells


def restrict_to_campus(surface, tunnel):
    # Join contiguous horizontal spans where the 35 cm step test passes.
    # Drop isolated mesh interiors so a teleport never lands inside one.
    def joins(a, b):
        return (a != DEAD) & (b != DEAD) & (np.abs(a.astype('i2')-b) <= 7)

    def spans_and_links(grid, offset):
        start = np.ones_like(grid, bool)
        a, b = grid[:, 1:], grid[:, :-1]
        start[:, 1:] = ~joins(a, b) & ((a != DEAD) | (b != DEAD))
        ids = np.cumsum(start, dtype='i4').reshape(grid.shape) + offset
        # One link for each overlap of a pair of adjacent spans suffices.
        touch = joins(grid[1:], grid[:-1])
        touch[:, 1:] &= (start[1:, 1:] | start[:-1, 1:] | ~touch[:, :-1])
        return ids, (ids[:-1][touch], ids[1:][touch])

    above, e1 = spans_and_links(surface, 0)
    below, e2 = spans_and_links(tunnel, int(above[-1, -1]))
    x, y = (BX-X)*RATE, (BY-Y)*RATE
    entry = np.s_[y:y+BH, x:x+BW]
    joint = joins(surface[entry], tunnel)
    e3 = (above[entry][joint], below[joint])
    a, b = [np.concatenate(edges) for edges in zip(e1, e2, e3)]
    parent = np.arange(int(below[-1, -1]) + 1, dtype='i4')
    while len(a):
        np.minimum.at(parent, np.maximum(a, b), np.minimum(a, b))
        while np.any(parent[parent] != parent):
            parent = parent[parent]
        a, b = parent[a], parent[b]
        more = a != b
        a, b = a[more], b[more]
    main = parent[above[(334-Y)*RATE, (130-X)*RATE]]
    surface[parent[above] != main] = DEAD
    tunnel[parent[below] != main] = DEAD


def pack(cells, x, y):
    # 1 byte height + 2 bytes run length. Split every row at its edges.
    run = cells != np.roll(cells, 1, axis=1)
    run[:, 0] = True
    starts = np.flatnonzero(run)
    pairs = np.empty((len(starts), 3), 'u1')
    pairs[:, 0] = cells.ravel()[starts]
    pairs[:, 1:] = np.diff(np.r_[starts, cells.size]).astype('<u2').view('u1').reshape(-1, 2)
    h, w = cells.shape
    print('Walk', x, y, w, h, len(starts), 'runs,', np.sum(cells != DEAD), 'open cells', flush=True)
    return struct.pack('<hhHHI', x, y, w, h, len(starts)) + pairs.tobytes()


def main():
    if hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() != SOURCE:
        raise ValueError('Expected the published V1.0 blend file')
    t, water, walls, trees = collect()
    print('Ground/water/obstacles/trees:', len(t), len(water), sum(map(len, walls)), len(trees), flush=True)
    floor = np.full((H, W), HOLE, 'f')
    basement = np.full((BH, BW), HOLE, 'f')
    mask = np.zeros((H, W), bool)
    below = np.zeros((BH, BW), bool)
    fill(floor, t, basement)
    library_landing(floor)
    for x, y, z in raster(pixels(water)):
        wet = floor[y, x] < z+.085
        mask[y[wet], x[wet]] = True
    print('Ground sampled', flush=True)
    for i in range(0, len(walls), 80):
        for x, y, z in obstacles(np.concatenate(walls[i:i+80])):
            mark(floor, mask, x, y, z)
            mark(basement, below, x-(BX-X)*RATE, y-(BY-Y)*RATE, z)
    trees = pixels(trees)
    mark(floor, mask, np.rint(trees[:, 0]).astype(int), np.rint(trees[:, 1]).astype(int), trees[:, 2]+1.)
    surface, tunnel = contact_grid(floor, mask), contact_grid(basement, below)
    restrict_to_campus(surface, tunnel)
    out = ROOT / 'public/data/walk.bin'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(b'WLK1' + pack(surface, X, Y) + pack(tunnel, BX, BY))


if __name__ == '__main__':
    main()
