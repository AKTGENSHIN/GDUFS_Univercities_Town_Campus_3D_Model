"""语心湖实网格复核。只读当前工程，可在 -- 后指定 JSON 报告。
blender -b 工程.blend --python-exit-code 1 --python 制作/verify_bridges.py -- 成果/V0.9-桥梁自检.json
使用三座桥在 A01 的既定轴线。移动整桥后需要同步轴线。
"""
import json
import sys
from collections import deque
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


ENDS = [((822, 1414), (928, 1337)), ((918, 1550), (1022, 1472)),
        ((1024, 1682), (1129, 1603))]
STEP = .2
HALF_WIDTH = .4
CLEARANCE = 1.9
RISER = .18


def xy(pt):
    return np.array([(pt[0]-800)*.552253, (1600-pt[1])*.54912])


def number(x, digits=3):
    return round(float(x), digits) if np.isfinite(x) else None


def pixel(p):
    return [round(float(p[0]/.552253+800), 1), round(float(1600-p[1]/.54912), 1)]


def read(seq, key, width=1, dtype='i'):
    arr = np.empty(len(seq)*width, dtype)
    seq.foreach_get(key, arr)
    return arr.reshape(-1, width) if width != 1 else arr


def axes(pair):
    a, b = map(xy, pair)
    length = np.linalg.norm(b-a)
    u = (b-a)/length
    return a, u, np.array([-u[1], u[0]]), float(length)


def runs(mask, positions, minimum=0):
    ids = np.nonzero(np.diff(np.r_[0, mask, 0].astype(int)))[0].reshape(-1, 2)
    return [(round(float(positions[i]), 2), round(float(positions[j-1]), 2))
            for i, j in ids if positions[j-1]-positions[i] >= minimum]


class Faces:
    def __init__(self):
        self.parts = []
        self.tags = []
        self.tree = None

    def add(self, tri, grass=None):
        if len(tri):
            self.parts.append(tri)
            if grass is not None:
                self.tags.append(grass)

    def finish(self):
        if self.parts:
            tri = np.concatenate(self.parts)
            self.parts.clear()
            self.tree = BVHTree.FromPolygons(
                tri.reshape(-1, 3).tolist(),
                np.arange(tri.size//3).reshape(-1, 3).tolist(), all_triangles=True)
            if self.tags:
                self.tags = np.concatenate(self.tags)

    def height(self, p, start=5., upwards=False):
        if self.tree is None:
            return np.nan
        pos = (p[0], p[1], start)
        v = self.tree.ray_cast(pos, (0, 0, 1 if upwards else -1), 14)[0]
        return v.z if v is not None else np.nan

    def blocked(self, p, n, z):
        if self.tree is None:
            return False
        return self.tree.ray_cast((p[0]-4.4*n[0], p[1]-4.4*n[1], z),
                                  (n[0], n[1], 0.), 8.8)[0] is not None


def surfaces(scene):
    # 对象包围盒粗筛，再按实际三角面剔除检测带外几何。斜桥沿轴线采样，
    # 不假定校园路网、树木及配套仍与生成器坐标逐一对应。
    frames = list(map(axes, ENDS))
    all_faces, ground, water = Faces(), Faces(), Faces()
    decks = {'语心湖 | 第%d座石拱桥' % i: Faces() for i in range(1, 4)}
    for obj in scene.objects:
        if obj.type != 'MESH':
            continue
        mat = np.array(obj.matrix_world, dtype='d')
        bounds = np.array(obj.bound_box) @ mat[:3, :3].T + mat[:3, 3]
        if bounds[:, 2].min() > 5 or bounds[:, 2].max() < -6:
            continue
        targets = []
        for a, u, n, length in frames:
            along = (bounds[:, :2]-a) @ np.array([u, n]).T
            if (along[:, 0].min() < length+19 and along[:, 0].max() > -39 and
                    along[:, 1].min() < 7 and along[:, 1].max() > -7):
                targets.append((a, u, n, length))
        if not targets:
            continue
        m = obj.data
        xyz = read(m.vertices, 'co', 3, 'f') @ mat[:3, :3].T + mat[:3, 3]
        tri = xyz[read(m.loop_triangles, 'vertices', 3)].astype('f')
        keep = np.zeros(len(tri), bool)
        for a, u, n, length in targets:
            local = (tri[:, :, :2]-a) @ np.array([u, n]).T
            keep |= ((local[:, :, 0].min(axis=1) < length+19) &
                     (local[:, :, 0].max(axis=1) > -39) &
                     (local[:, :, 1].min(axis=1) < 7) &
                     (local[:, :, 1].max(axis=1) > -7))
        keep &= (tri[:, :, 2].min(axis=1) < 5) & (tri[:, :, 2].max(axis=1) > -6)
        if not keep.any():
            continue
        tri = tri[keep]
        idx = read(m.loop_triangles, 'material_index')[keep]
        names = [ma.name if ma else '' for ma in m.materials]
        turf = np.isin(idx, [i for i, name in enumerate(names)
                            if any(t in name for t in ('草坡', '草坪', '绿地', '植床', '水面'))])
        all_faces.add(tri, turf)
        if obj.name in decks:
            decks[obj.name].add(tri)
        elif any(c.name.startswith('地貌') for c in obj.users_collection):
            ground.add(tri)
            wet = np.isin(idx, [i for i, name in enumerate(names) if '水面' in name])
            water.add(tri[wet])
    for surface in [all_faces, ground, water, *decks.values()]:
        surface.finish()
    for name, deck in decks.items():
        if deck.tree is None:
            raise ValueError('未找到桥梁三角面 ' + name)
    return all_faces, ground, water, decks


def through(ok, h, left, right):
    # 以 0.8m 横向净宽沿铺装找路。四邻接限制垂直跳变，不允许跳过堵点。
    span = round(HALF_WIDTH/STEP)
    valid = np.zeros_like(ok)
    sw = np.lib.stride_tricks.sliding_window_view
    valid[:, span:-span] = (sw(ok, 2*span+1, axis=1).all(axis=2) &
                            (np.ptp(sw(h, 2*span+1, axis=1), axis=2) <= RISER+.001))
    q = deque((left, int(j)) for j in np.flatnonzero(valid[left]))
    valid[left] = False
    while q:
        i, j = q.popleft()
        if i == right:
            return True
        for x, y in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if x >= left and valid[x, y] and abs(h[x, y]-h[i, j]) <= RISER+.001:
                valid[x, y] = False
                q.append((x, y))
    return False


def walking(surface, deck, frame):
    a, u, n, length = frame
    xs = np.linspace(-36, length+16, round((length+52)/STEP)+1)
    ys = np.arange(-20, 21)*STEP
    h = np.full((len(xs), len(ys)), np.nan)
    open_cell = np.zeros_like(h, dtype=bool)
    green = np.zeros_like(open_cell)
    for i, x in enumerate(xs):
        mid = a+x*u
        z = deck.height(mid) if 0 <= x <= length else .08
        if not np.isfinite(z):
            z = .08
        for j, y in enumerate(ys):
            px, py = mid+n*y
            p, normal, face, _ = surface.tree.ray_cast((px, py, z+.53), (0, 0, -1), 1.03)
            if p is None or normal.z < .70:
                continue
            h[i, j] = p.z
            green[i, j] = surface.tags[face]
            open_cell[i, j] = surface.tree.ray_cast(
                (px, py, p.z+.036), (0, 0, 1), CLEARANCE-.036)[0] is None
    center = len(ys)//2
    on_deck = (xs > .25) & (xs < length-.25)
    # 只将与桥轴相连的连续净宽计入桥面宽度。
    mask = open_cell[on_deck] & ~green[on_deck]
    half = [np.cumprod(part, axis=1).sum(axis=1)
            for part in (mask[:, center::-1], mask[:, center:])]
    widths = np.maximum(0, half[0]+half[1]-2)*STEP
    lane = h[:, center]
    jump = np.flatnonzero(np.abs(np.diff(lane)) > RISER+.001)
    def route(l, r):
        return through(open_cell & ~green, h, int(np.argmin(abs(xs-l))), int(np.argmin(abs(xs-r))))
    return {'桥面至两端各外延6米铺装可通': route(-6, length+6),
            '西延36米至东延16米铺装可通': route(xs[0], xs[-1]),
            '桥面中央最窄连续净宽米': round(float(widths.min()), 2),
            '中轴受阻或无承托区间米': runs(~open_cell[:, center], xs),
            '中轴草地或水面区间米': runs(green[:, center], xs),
            '中轴突变位置A01及高差米': [pixel(a+xs[i]*u) + [round(float(lane[i+1]-lane[i]), 3)]
                                      for i in jump[:20]]}


def examine(all_faces, ground, water, deck, frame):
    a, u, n, length = frame
    xs = np.arange(.025, length, .05)
    points = a+xs[:, None]*u
    top = np.array([deck.height(p) for p in points])
    bottom = np.array([deck.height(p, -5.9, True) for p in points])
    level = water.height(a+.5*length*u, 1.)
    if not np.isfinite(level):
        raise ValueError('语心湖水面未命中，请核实水面材质名及桥轴。')
    # 从两侧贯通检测净孔。出现贴水的装饰缝时不作为桥洞。
    holes = np.array([not deck.blocked(p, n, level+.22) for p in points])
    shore = np.array([ground.blocked(p, n, level+.22) for p in points])
    wet = np.array([ground.height(p, 1.) <= level+.08 for p in points])
    arches = []
    for lo, hi in runs(holes, xs, .80):
        mask = (xs >= lo-.005) & (xs <= hi+.005)
        clear = mask & ~shore & wet
        arches.append({'区间米': [lo, hi], '净宽米': round(hi-lo+.05, 2),
                       '未被岸坡遮挡宽度米': round(int(clear.sum())*.05, 2),
                       '中心线拱顶距水面米': number(np.nanmax(bottom[mask])-level, 2)})
    edges = []
    for label, base, direction in [('西', a, u), ('东', a+length*u, -u)]:
        inside = deck.height(base+.025*direction)
        outside = all_faces.height(base-.025*direction, .65)
        approach = [all_faces.height(base-direction*x, .65) for x in np.arange(.025, 6.01, .05)]
        changes = np.abs(np.diff(approach))
        edges.append({'岸侧': label, '桥面标高米': number(inside),
                      '外侧铺装标高米': number(outside), '端部高差米': number(inside-outside),
                      '桥外6米内最大单次高差米': number(max(changes[np.isfinite(changes)], default=np.nan))})
    grades = np.abs(top[20:]-top[:-20])  # 1 米水平距离
    return {'轴线长度米': round(length, 2), '水面标高米': round(level, 3),
            '桥面最高点米': number(np.nanmax(top)), '桥面每米最大升降米': number(np.nanmax(grades)),
            '轴线水域区间米': runs(wet, xs, .8), '实际拱孔数': len(arches),
            '拱孔': arches, '桥头': edges, '桥轴漏面区间米': runs(~np.isfinite(top), xs),
            '桥轴厚度小于2厘米区间米': runs((top-bottom)<.02, xs, .2),
            **walking(all_faces, deck, frame)}


def run(scene):
    all_faces, ground, water, decks = surfaces(scene)
    return {'工程': Path(bpy.data.filepath).name,
            '口径': '实网格米制采样。以西桥头为零，桥轴向东为正。距水面22厘米测净孔。'
                    '在桥头内外各2.5厘米测高差，桥面、拱孔及桥外6米沿轴每5厘米取样。'
                    '通行检查用20厘米网格，净宽0.8米、净高1.9米、单步高差上限18厘米。'
                    '草地不计铺装。结果用于模型复核，不作实地通行或无障碍认证。',
            '桥梁': {name: examine(all_faces, ground, water, deck, axes(pair))
                    for pair, (name, deck) in zip(ENDS, decks.items())}}


if __name__ == '__main__':
    result = run(bpy.context.scene)
    if bpy.context.scene.get('广外表面修复') in ('V1.0.5','V1.0.6','V1.0.7','V1.0.8','V1.0.9'):
        assert len(result['桥梁']) == 3
        for name, row in result['桥梁'].items():
            assert row['实际拱孔数'] == 5, name
            assert all(a['净宽米'] == a['未被岸坡遮挡宽度米'] for a in row['拱孔']), name
            assert not row['桥轴漏面区间米'] and not row['桥轴厚度小于2厘米区间米'], name
            assert row['西延36米至东延16米铺装可通'] and row['桥面至两端各外延6米铺装可通'], name
            assert all(abs(e['端部高差米']) < .01 for e in row['桥头']), name
    payload = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
    print(payload, flush=True)
    if '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 1:
        output = Path(sys.argv[sys.argv.index('--')+1])
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(payload+'\n', encoding='utf8')
