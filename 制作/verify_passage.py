"""从保存后的校区实网格复查中环东路双洞及两侧共五个出入口。
blender -b 校区.blend --python-exit-code 1 --python 制作/verify_passage.py -- 成果/V0.9-通道自检.json
与生成脚本独立，检测区间按 A01 的广场、洞口和两组上街位置划定。
"""
from collections import deque
import json
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

try:
    import shapely as sp
except ModuleNotFoundError:
    sys.path.insert(0, str(Path(__file__).resolve().parent/'检查'/'lib'))
    import shapely as sp


GRID, HEIGHT, MAX_STEP = .15, 1.9, .18


def point(x, y):
    return np.array([(x-800)*.552253, (1600-y)*.54912])


def dorm(u, v):
    c, s = np.cos(np.deg2rad(38)), np.sin(np.deg2rad(38))
    return point(739+c*u+s*v, 2084-s*u+c*v)


def rect(u, v, a, b):
    return sp.Polygon([dorm(u, a), dorm(v, a), dorm(v, b), dorm(u, b)])


def band(a, b, c, d):
    # 向街面延伸约 2 米，检查上部落脚平台。
    return sp.Polygon([a, b, d+.05*(d-b), c+.05*(c-a)])


def end(a, b, c, d):
    u = c+.025*(c-a)
    v = d+.025*(d-b)
    return sp.LineString([.75*u+.25*v, .25*u+.75*v]).buffer(.24)


WEST = np.array([dorm(0, -12), dorm(0, 12)])
CAMPUS = np.array([point(822, 1985), point(839, 2003)])
TUNNEL = sp.Polygon([*WEST, *CAMPUS[::-1]])
NORTH = (point(817, 1965), point(851, 1965), point(819, 1896), point(877, 1896))
EAST = (point(851, 1965), point(857.1, 1973.55), point(918, 1903), point(940.94, 1920.2))
RAMP = (EAST[1], point(866, 1986), EAST[3], point(954, 1930))
LOW = sp.Polygon([*CAMPUS, RAMP[1], NORTH[1], NORTH[0]])
REGION = sp.union_all([TUNNEL, LOW, rect(-148, 0, -22, 22), band(*NORTH),
                       band(*EAST), band(*RAMP)]).buffer(.06)


def read(seq, key, dtype):
    data = np.empty(len(seq)*3, dtype)
    seq.foreach_get(key, data)
    return data.reshape(-1, 3)


def geometry(scene):
    # 仅保留本区内与地面或行人净空相交的三角面，含栏杆、灯杆与绿化。
    support = REGION.buffer(.5)
    sp.prepare(support)
    chunks = []
    for obj in scene.objects:
        if obj.type != 'MESH' or obj.hide_viewport:
            continue
        m = np.array(obj.matrix_world)
        corners = np.array(obj.bound_box) @ m[:3, :3].T + m[:3, 3]
        lo, hi = corners.min(0), corners.max(0)
        if (lo[2] > 2.2 or hi[2] < -5.3 or
                not support.intersects(sp.box(*lo[:2], *hi[:2]))):
            continue
        mesh = obj.data
        verts = read(mesh.vertices, 'co', 'f') @ m[:3, :3].T + m[:3, 3]
        tri = verts[read(mesh.loop_triangles, 'vertices', 'i')].astype('f')
        lo, hi = tri.min(1), tri.max(1)
        center = (lo+hi)*.5
        keep = ((lo[:, 2] < 2.2) & (hi[:, 2] > -5.3) &
                (sp.intersects_xy(support, center[:, 0], center[:, 1]) |
                 (np.linalg.norm(hi[:, :2]-lo[:, :2], axis=1) > .9)))
        chunks.append(tri[keep])
    tri = np.concatenate(chunks).reshape(-1, 3)
    return BVHTree.FromPolygons(tri.tolist(), np.arange(len(tri)).reshape(-1, 3).tolist(),
                                all_triangles=True)


def bores(tree):
    # 使每条横断线都穿过两道边墙。中间开窗窗台需连续，不能将同一宽洞误认成两洞。
    results = [[], []]
    sill = 0
    for t in np.linspace(.008, .992, 101):
        a, b = WEST*(1-t)+CAMPUS*t
        delta = b-a
        axis = np.r_[delta/np.linalg.norm(delta), 0.]
        spans = []
        for i, f in enumerate((.25, .75)):
            x, y = a+delta*f
            bottom = tree.ray_cast((x, y, -3.0), (0, 0, -1), 2.1)[0]
            ceiling = tree.ray_cast((x, y, -3.0), (0, 0, 1), 2.1)[0]
            span = [tree.ray_cast((x, y, -4.28), v, 9)[3] for v in (-axis, axis)]
            if bottom and ceiling and None not in span:
                spans.append(span)
                results[i].append((sum(span), ceiling.z-bottom.z, bottom.z))
        if len(spans) == 2 and .5*np.linalg.norm(delta)-spans[0][1]-spans[1][0] > .08:
            sill += 1
    out = []
    for i, hits in enumerate(results):
        record = {'洞号': i+1, '地面顶板和两壁齐备断面数': len(hits)}
        if hits:
            widths, heights, floor = np.array(hits).T
            record.update({'最小横断净宽米': round(float(widths.min()), 3),
                           '最小中轴净高米': round(float(heights.min()), 3),
                           '中轴地坪起伏米': round(float(np.ptp(floor)), 3)})
        out.append(record)
    return {'单洞采样断面数': 101, '中隔窗台或立柱分隔断面数': sill, '逐洞': out}


def openings(tree):
    # 涵洞帽石越过洞口，射线原点取在其下。其余部位顺着各自的上下行方向
    # 跨过接缝，排除撞上花坛和扶手的点位，计算最长连续衔接段。
    def strip(a, b, direction, level, threshold, start=.34):
        length = np.linalg.norm(b-a)
        axis = (b-a)/length
        across = np.array([-axis[1], axis[0]])
        if across @ direction < 0:
            across = -across
        distances = np.arange(.025, length, .05)
        best, segment = [], []
        for dist in distances:
            feet = []
            for sign in (-1, 1):
                x, y = a+dist*axis+sign*.075*across
                p, normal, _, _ = tree.ray_cast((x, y, start), (0, 0, -1), 5.4)
                if (p is not None and normal.z > .8 and abs(p.z-level) < .21 and
                        tree.ray_cast((x, y, p.z+.032), (0, 0, 1), HEIGHT-.032)[0] is None):
                    feet.append(p.z)
            if len(feet) == 2 and abs(feet[0]-feet[1]) <= threshold:
                segment.append(abs(feet[0]-feet[1]))
                if len(segment) > len(best):
                    best = segment
            else:
                segment = []
        return {'连续可跨段米': round(max(len(best)-1, 0)*.05, 2),
                '该段最大高差米': round(max(best), 3) if best else None}

    points = {}
    for name, mouth in [('生活区洞口', WEST), ('教学区洞口', CAMPUS)]:
        a, b = mouth
        for i in (0, 1):
            points[f'{name}{i+1}'] = strip(a+.5*i*(b-a), a+.5*(i+1)*(b-a),
                                           CAMPUS[0]-WEST[0], -4.65, .02, -2.1)
    for label, q, z in [('北梯', NORTH, -.03), ('东梯', EAST, -.03), ('教学区坡道', RAMP, -.03),
                        ('生活区台阶', [dorm(u, v) for u in (-118.5, -143.5) for v in (-20.5, 6.5)], .104),
                        ('生活区坡道', [dorm(u, v) for u in (-18, -143.5) for v in (6.9, 21.4)], .104)]:
        a, b, c, d = q
        limit = .065 if '坡道' in label else MAX_STEP+.001
        points[label+'下口'] = strip(a, b, c-a, -4.65, limit)
        points[label+'上口'] = strip(c, d, c-a, z, limit)
    return points


def sample(tree):
    west, south, east, north = REGION.bounds
    X, Y = np.meshgrid(np.arange(west-GRID, east+2*GRID, GRID),
                       np.arange(south-GRID, north+2*GRID, GRID))
    sp.prepare(REGION)
    ids = np.flatnonzero(sp.intersects_xy(REGION, X, Y))
    x, y = X.ravel()[ids], Y.ravel()[ids]
    # 两端帽石有悬挑，端口外的下沉平台仍在帽石下方。
    below = sp.intersects_xy(TUNNEL.buffer(1.25), x, y)
    h = np.full(X.size, np.nan)
    # 洞内从顶板下方向下测地坪，避免把中环东路算作通道。
    for i, u, v, z in zip(ids, x, y, np.where(below, -2.1, .34)):
        p, normal, _, _ = tree.ray_cast((u, v, z), (0, 0, -1), 5.4)
        if p is None or normal.z < .8 or p.z < -4.85:
            continue
        if tree.ray_cast((u, v, p.z+.032), (0, 0, 1), HEIGHT-.032)[0] is None:
            h[i] = p.z
    # 沿前后左右至少各留两个步长。踏步允许高度逐格变化。
    h = h.reshape(X.shape)
    fit = np.isfinite(h)
    for axis in (0, 1):
        for d in (-1, 1):
            nxt = np.roll(h, d, axis=axis)
            step = np.abs(nxt-h) <= MAX_STEP+.001
            fit &= step & np.roll(step, d, axis=axis)
    return X, Y, h.ravel(), fit.ravel()


def routes(X, Y, h, fit):
    # 沿四邻接查找从一侧平台经指定洞到另一侧平台的连续路径。
    def cells(shape):
        sp.prepare(shape)
        return sp.intersects_xy(shape, X, Y).ravel()

    tunnel = cells(TUNNEL)
    mid = (WEST+CAMPUS)*.5
    start = [cells(sp.Point(*(.75*a+.25*b)).buffer(.45)) for a, b in (mid, mid[::-1])]
    zones = [('教学区北梯', band(*NORTH), end(*NORTH)),
             ('教学区东梯', band(*EAST), end(*EAST)),
             ('教学区坡道', band(*RAMP), end(*RAMP)),
             # 从生活区面向教学区，A01 红带位于右手侧、博雅园一边。
             ('生活区台阶', rect(-148, -18, -22, 6.8), rect(-147, -145, -15, 3)),
             ('生活区坡道', rect(-148, -18, 6.8, 22), rect(-147, -145, 9, 19))]
    arms = [(label, cells(area), cells(stop)) for label, area, stop in zones]
    plaza = cells(LOW.union(rect(-18, 0, -22, 22)))
    row = X.shape[1]
    output = {}
    for i, f in enumerate((0., .5)):
        slot = sp.Polygon([p[0]+u*(p[1]-p[0]) for p, u in
                           [(WEST, f), (WEST, f+.5), (CAMPUS, f+.5), (CAMPUS, f)]])
        trunk = (plaza | (tunnel & cells(slot))) & fit & (h < -4.38)
        reached = {}
        for label, arm, stop in arms:
            allowed = trunk | (arm & fit)
            max_jump = .065 if '坡道' in label else MAX_STEP+.001
            sources = np.flatnonzero(start[i] & trunk)
            queue = deque(sources.tolist())
            allowed[sources] = False
            reached[label] = False
            while queue:
                k = queue.popleft()
                if stop[k] and h[k] > -.22:
                    reached[label] = True
                    break
                for j in (k-1, k+1, k-row, k+row):
                    if allowed[j] and abs(h[k]-h[j]) <= max_jump:
                        allowed[j] = False
                        queue.append(j)
        output[f'第{i+1}隧道'] = reached
    return output


def main():
    if not bpy.app.background:
        raise RuntimeError('请在 Blender 后台运行通道自检。')
    tree = geometry(bpy.context.scene)
    report = {'工程': Path(bpy.data.filepath).name,
              '口径': '双洞沿轴向各取101处，横断宽度在标高-4.28米测量。各通道中心至两端街面'
                      '分别检查连通性，禁用另一洞及其他梯坡。网格间距0.15米，四向各留0.3米，'
                      '上方净空1.9米，单步高差上限0.18米，坡道0.065米。出入口每5厘米取样，'
                      '跨接缝两边各7.5厘米，记录最长连续可跨段及段内最大高差。仅反映模型采样，'
                      '不能代替现场测量、无障碍或安全认证。',
              '双洞': bores(tree), '出入口衔接': openings(tree), '分区可达': routes(*sample(tree))}
    result = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
    print(result, flush=True)
    if '--' in sys.argv and len(sys.argv) > sys.argv.index('--')+1:
        path = Path(sys.argv[sys.argv.index('--')+1])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(result+'\n', encoding='utf8')
    assert report['双洞']['中隔窗台或立柱分隔断面数'] == 101, '洞间分隔不连续'
    for bore in report['双洞']['逐洞']:
        assert bore['地面顶板和两壁齐备断面数'] == 101, bore
        assert bore['最小中轴净高米'] >= HEIGHT and bore['最小横断净宽米'] >= 1.2, bore
    assert all(mouth['连续可跨段米'] >= .8 for mouth in report['出入口衔接'].values()), '端口过窄或落差过大'
    assert all(all(row.values()) for row in report['分区可达'].values()), '部分路径不连续'


if __name__ == '__main__':
    main()
