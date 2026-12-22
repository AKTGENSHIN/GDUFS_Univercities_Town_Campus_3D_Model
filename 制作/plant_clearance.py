"""在植被实例就位后调用 run(scene, refs, meshes)，原地修正穿插，不另存工程。
按米制世界坐标检查，不改原型网格。植物局部原点位于干基，局部 Z 朝上。
"""
import json
import math
import sys
import random
from itertools import product
from collections import Counter, defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

try:
    import shapely as sp
except ModuleNotFoundError:
    sys.path.insert(0, str(Path(__file__).resolve().parent / '检查' / 'lib'))
    import shapely as sp


def read(seq, prop, width=1, dtype='i'):
    a = np.empty(len(seq) * width, dtype)
    seq.foreach_get(prop, a)
    return a.reshape(-1, width) if width > 1 else a


def belongs(o, prefix):
    return any(c.name.startswith(prefix) for c in o.users_collection)


def bvh(tris):
    return BVHTree.FromPolygons(tris.reshape(-1, 3).tolist(),
                                np.arange(tris.size // 3).reshape(-1, 3).tolist(),
                                all_triangles=True)


def reserved(x, y):
    # 不把临近的行道树移回宿舍球场、球场入口或校门通行口。
    u,v=x/.552253+800,1600-y/.54912
    return (303<u<385 and 2613<v<2656 or 385<=u<449 and 2631<v<2638
            or any(abs(u-a)<w and abs(v-b)<h for a,b,w,h in (
                (735,2019,22,22),(747,2010,22,22),(822,2626,15,29),(314,2928,25,16),(373,2435,20,21))))


class Site:
    def __init__(self, scene):
        walls, soil, grass, hills, roads, walks, bridges = [], [], [], [], [], [], []
        paving = []
        for ob in scene.objects:
            if ob.type != 'MESH' or belongs(ob, ('绿化', '日照和机位')):
                continue
            m = ob.data
            mat = np.array(ob.matrix_world, dtype='d')
            # 用每跨四个三角面代替细铁艺。只检查栏身高度，保留上方树冠。
            if '净跨内竖杆' in m:
                length = (m['净跨内竖杆'] + 1) * .137
                corners = np.array(list(product((0, length), (-.047, .047), (.12, 2.34))))
                world = corners @ mat[:3, :3].T + mat[:3, 3]
                walls.append(world[[[0, 4, 5], [5, 1, 0], [2, 6, 7], [7, 3, 2]]].astype('f'))
                continue
            xyz = read(m.vertices, 'co', 3, 'f') @ mat[:3, :3].T + mat[:3, 3]
            tri = xyz[read(m.loop_triangles, 'vertices', 3)].astype('f')
            if not len(tri):
                continue
            z = tri[:, :, 2]
            lo, hi = z.min(axis=1), z.max(axis=1)
            if belongs(ob, '场景配套'):
                walls.append(tri)
                continue
            normals = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            level = (np.abs(normals[:, 2]) > .000001) & (hi - lo < .01)
            slots = read(m.loop_triangles, 'material_index')
            names = [ma.name if ma else '' for ma in m.materials]
            if belongs(ob, '道路系统'):
                for i, name in enumerate(names):
                    if name.startswith('人行道'):
                        dest = walks
                    elif name.startswith(('细砾沥青', '道路 ·')) or '标线' in name:
                        dest = roads
                    else:
                        continue
                    use = (slots == i) & level & (normals[:, 2] > 0) & (hi < .25)
                    if use.any():
                        dest.append(sp.polygons(tri[use, :, :2]))
                continue
            if '拱桥' in ob.name:
                bridges.append(sp.MultiPoint(xyz[:, :2]).convex_hull.buffer(.25))
            terrain = belongs(ob, '地貌与水系') and '拱桥' not in ob.name
            if not terrain:
                # 地面低矮铺装、花池和矮篱可与根部共存。立柱、围网和高处挑檐需避让。
                mask = (hi > 1.25) & (lo < 32)
                if mask.any():
                    walls.append(tri[mask])
            green = [i for i, name in enumerate(names)
                     if any(t in name for t in ('绿地 ·', '植床', '中庭草坪', '种植土'))]
            earth = np.isin(slots, green) & (np.abs(normals[:, 2]) > .000001)
            # 只使用实际植床、地表和低铺装。花丛与装饰色块不能作承托面。
            hard = [i for i, name in enumerate(names) if name.endswith(
                ('淡灰楼板', '院坪细石', '浅砂岩', '象牙小方砖', '压顶石', '花岗岩压顶'))]
            slab = level & (lo > -.25) & (hi < 1.25) & np.isin(slots, hard)
            use = earth | slab | (level & (hi > -.25) & (hi < .22) & (lo > -.25))
            if use.any():
                soil.append(tri[use])
                grass.append(earth[use])
                paving.append(slab[use])
                hills.append(np.full(use.sum(), ob.name.startswith('凤凰山')))
        self.ground = bvh(np.concatenate(soil))
        self.green = np.concatenate(grass)
        self.paving = np.concatenate(paving)
        self.hill = np.concatenate(hills)
        self.bridges = sp.union_all(bridges)
        self.routes = [sp.STRtree(np.concatenate(g)) for g in (roads, walks)]
        self.obstacles = np.concatenate(walls)
        self.low = self.obstacles.min(axis=1)
        self.high = self.obstacles.max(axis=1)
        self.index = sp.STRtree(sp.box(self.low[:, 0] - .001, self.low[:, 1] - .001,
                                      self.high[:, 0] + .001, self.high[:, 1] + .001))

    def footing(self, x, y, z, moved):
        # 保留下穿通道下沉花坛的独立标高。
        if z < -1:
            return None if moved else z
        p, _, i, _ = self.ground.ray_cast((x, y, z + (2.2 if moved else .78)),
                                          (0, 0, -1), 4.5 if moved else 1.6)
        if p is None or not self.green[i] and moved:
            return None if moved else z
        # 留出院坪、低台和花池边缘。原位有专设植床的树不适用该条件。
        if not moved and z <= .005 and self.paving[i] and p.z-z > .17:
            return None
        # 承托面有多个重叠面时，不把已埋住的根拔到装饰铺板上。
        if moved or z > p.z + .003 or self.green[i] and p.z - z > .24:
            return float(p.z) - .025
        return z

    def distances(self, x, y):
        q = sp.Point(x, y)
        return [float(g.query_nearest(q, return_distance=True, all_matches=False)[1][0])
                for g in self.routes]

    def clashes(self, shape, a, pos):
        # 先在平面上剔除远处三角形，再把邻近构件转入树木局部坐标。
        # 同一个原型的 BVH 可用于所有旋转和缩放的实例。
        corners = shape.box @ a.T + pos
        x, y, low = corners.min(axis=0)
        u, v, high = corners.max(axis=0)
        ids = self.index.query(sp.box(x, y, u, v))
        ids = ids[(self.low[ids, 2] < high) & (self.high[ids, 2] > low)]
        if not len(ids):
            return False
        part = bvh((self.obstacles[ids] - pos) @ np.linalg.inv(a).T)
        if part.ray_cast((0, 0, .15), (0, 0, 1), max(.01, shape.height - .15))[0] is not None:
            return True
        return bool(shape.tree().overlap(part))


class Shape:
    def __init__(self, mesh):
        self.mesh = mesh
        self.xyz = read(mesh.vertices, 'co', 3, 'f')
        self.box = np.array(list(product(*zip(self.xyz.min(axis=0), self.xyz.max(axis=0)))))
        order = self.xyz[:, 2].argsort()
        self.z = self.xyz[order, 2]
        self.height = float(self.z[-1])
        self.r = np.maximum.accumulate(np.linalg.norm(self.xyz[order, :2], axis=1))
        self.bvh = None

    def tree(self):
        if self.bvh is None:
            faces = read(self.mesh.loop_triangles, 'vertices', 3)
            self.bvh = BVHTree.FromPolygons(self.xyz.tolist(), faces.tolist(), all_triangles=True)
        return self.bvh

    def radii(self, a, base):
        # 只限制净空以下的植被，保留行道树在路面上方形成的连续树荫。
        xy = max(np.linalg.norm(a[:, 0]), np.linalg.norm(a[:, 1]))
        idx = np.searchsorted(self.z, (np.array([3.25, 1.96]) - base) / a[2, 2], 'right')
        return self.r[np.maximum(0, idx - 1)] * xy + .035


def rotate(a, angle, scale):
    c, s = math.cos(angle) * scale, math.sin(angle) * scale
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, .65 + .35 * scale]]) @ a


def infill(scene, site, refs, meshes, models):
    """G03 主路两侧补齐树列。E06 湖侧保留草坡与桥头视线，只补低矮灌丛。"""
    rng = random.Random(71430)
    trunks, poles, shrubs = [], [], []
    for ob in scene.objects:
        if belongs(ob, '绿化'):
            group = shrubs if ob.dimensions.z < 3.2 else trunks
        elif ob.name.startswith(('道路灯', '庭院灯', '休息长椅', '广场高杆灯')):
            group = poles
        else:
            continue
        group.append(ob.location.xy[:])
    added = Counter()

    def near(group, x, y, limit):
        return any(abs(x-u) < limit and (x-u)**2+(y-v)**2 < limit**2 for u, v in group)

    for road in ('spine', 'gate4', 'gate2', 'lake'):
        path, width, _, _ = refs[road]
        line = sp.LineString(path)
        tree = road != 'lake'
        for side in ((-1, 1) if tree else (1,)):
            for d in np.arange(22, line.length-18, 15.7 if tree else 2.76):
                q, t = line.interpolate(d), line.interpolate(d+1)
                if not tree:
                    if q.x > 1180 or not 1250 < q.y < 1665:
                        continue
                    if any(math.dist((q.x, q.y), p) < 22 for p in [(928, 1337), (1022, 1472), (1129, 1603)]):
                        continue
                    if int(d / 26) % 4 == 0:
                        continue
                key = 'avenue' if tree else rng.choice(['shrub_a', 'shrub_b'])
                mesh = meshes[key]
                if mesh not in models:
                    models[mesh] = Shape(mesh)
                shape = models[mesh]
                size = rng.uniform(.92, 1.12) if tree else rng.uniform(.65, .92)
                scale = np.diag([size, size, size*rng.uniform(.95, 1.06)])
                for gap in ((7.8, 9.6, 11.8, 14) if tree else (7.5, 9, 10.5, 12)):
                    offset = side*(width/2+gap)
                    x = (q.x-offset*(t.y-q.y)-800)*.552253
                    y = (1600-q.y-offset*(t.x-q.x))*.54912
                    if reserved(x,y):continue
                    if near(poles, x, y, 2.35 if tree else 1.35) or near(trunks, x, y, 5.55 if tree else 1.18):
                        continue
                    if near(shrubs, x, y, 1.32 if tree else 1.05):
                        continue
                    ground, _, i, _ = site.ground.ray_cast((x, y, .3), (0, 0, -1), .6)
                    if i is None or not site.green[i] or abs(ground.z+.06) > .01:
                        continue
                    pos = np.array((x, y, ground.z-.025))
                    distances = site.distances(x, y)
                    if np.any(shape.radii(scale, pos[2]) > distances):
                        continue
                    if min(distances) < (1.38 if tree else .9):
                        continue
                    start = rng.random()*2*math.pi
                    for step in range(4):
                        a = rotate(scale, start+step*math.pi/2, 1.)
                        if not site.clashes(shape, a, pos):
                            break
                    else:
                        continue
                    added[road] += 1
                    title, col = ('常绿乔木', '绿化 | 树冠与行道树') if tree else ('灌木', '绿化 | 灌木和簕杜鹃')
                    label = {'spine':'生活区主路', 'gate4':'贝岗门', 'gate2':'二号门', 'lake':'语心湖'}[road]
                    obj = bpy.data.objects.new(f'{title} {label} {added[road]:03}', mesh)
                    bpy.data.collections[col].objects.link(obj)
                    mat = np.eye(4)
                    mat[:3, :3], mat[:3, 3] = a, pos
                    obj.matrix_world = Matrix(mat.tolist())
                    (trunks if tree else shrubs).append((x, y))
                    break
    return dict(added)


def run(scene, refs, meshes):
    """只处理绿化集合内的网格实例。完成全部计算后统一写回位姿。"""
    bpy.context.view_layer.update()
    plants = [o for o in scene.objects if o.type == 'MESH' and belongs(o, '绿化')]
    if not plants:
        return {'处理株数': 0}
    site = Site(scene)
    models, occupied, pending = {}, defaultdict(dict), []
    report, lost, retained = Counter(), [], []
    tags = {}

    def cell(x, y):
        return math.floor(x / 5), math.floor(y / 5)

    def free(x, y, r, owner):
        i, j = cell(x, y)
        for u in range(i-1, i+2):
            for v in range(j-1, j+2):
                for key, (p, q, size) in occupied.get((u, v), {}).items():
                    if key != owner and (x-p)**2 + (y-q)**2 < (r+size)**2:
                        return False
        return True

    for ob in plants:
        if ob.data not in models:
            models[ob.data] = Shape(ob.data)
        shape = models[ob.data]
        mat = np.array(ob.matrix_world, dtype='d')
        x, y, z = mat[:3, 3]
        # 正门、教学区和下沉广场专设树池均有独立标高，山坡则按实际地表就位。
        fixed = z < -1 or z > .005
        if z > .005:
            _, _, idx, _ = site.ground.ray_cast((x, y, z + .78), (0, 0, -1), 1.6)
            if idx is not None and site.hill[idx]:
                fixed = False
        shrub = '灌木' in ob.name or '杜鹃' in ob.name or shape.height * mat[2, 2] < 3.2
        r = .34 if shrub else 1.3
        occupied[cell(x, y)][ob.name] = (x, y, r)
        tags[ob] = (mat, fixed, r)

    for ob in plants:
        mat, fixed, radius = tags[ob]
        shape = models[ob.data]
        x, y, z = mat[:3, 3]
        a = mat[:3, :3]
        # 三座拱桥两侧为挂在石栏上的花篮，支点就在栏杆上。
        if (z > 1 or ob.get('桥侧花槽')) and sp.contains_xy(site.bridges, x, y):
            report['桥栏花篮'] += 1
            continue
        base = site.footing(x, y, z, False)

        def fit(u, v, level, trials):
            if level is None or reserved(u,v):
                return None
            # I ♥ GDUFS 圆台只保留专设花坛。散植优先移到附近绿地。
            if not fixed and math.hypot(u-18.56, v-168.98) < 13.95:
                return None
            dist = site.distances(u, v)
            pt = np.array([u, v, level])
            for scale, angles in trials:
                if np.any(shape.radii(rotate(a, 0, scale), level) > dist):
                    continue
                for degrees in angles:
                    b = rotate(a, math.radians(degrees), scale)
                    if not site.clashes(shape, b, pt):
                        return b, pt, degrees, scale
            return None

        angles = (0, 90, 180, 270)
        match = fit(x, y, base, [(1, angles), (.89, angles), (.77, angles)])
        if match is None and not fixed:
            # 先尝试邻近绿地，不将树移上铺装、楼顶或其他树干。
            for length in (.65, 1.4, 2.5, 3.8, 5.2):
                for j in range(8):
                    u, v = x + length*math.cos(j*math.pi/4), y + length*math.sin(j*math.pi/4)
                    if not free(u, v, radius, ob.name):
                        continue
                    match = fit(u, v, site.footing(u, v, z, True), [(1, (0,)), (.82, (0, 180))])
                    if match:
                        break
                if match:
                    break
        if match is None and fixed:
            match = fit(x, y, base, [(.67, angles), (.58, angles)])
            if match is None:
                retained.append(ob.name)
                match = (a, np.array([x, y, base]), 0, 1)
        if match is None:
            lost.append(ob.name)
            del occupied[cell(x, y)][ob.name]
            pending.append((ob, None))
            continue
        b, pt, degrees, scale = match
        u, v, level = pt
        if x != u or y != v:
            del occupied[cell(x, y)][ob.name]
            occupied[cell(u, v)][ob.name] = (u, v, radius)
            report['横移'] += 1
        if degrees:
            report['转向'] += 1
        if scale != 1:
            report['缩冠'] += 1
        if abs(level - z) > .0001:
            report['贴地调整'] += 1
        if degrees or scale != 1 or np.any(pt != mat[:3, 3]):
            target = mat.copy()
            target[:3, :3], target[:3, 3] = b, pt
            pending.append((ob, Matrix(target.tolist())))

    for ob, matrix in pending:
        if matrix is None:
            bpy.data.objects.remove(ob, do_unlink=True)
        else:
            ob.matrix_world = matrix
    bpy.context.view_layer.update()
    added = infill(scene, site, refs, meshes, models)
    bpy.context.view_layer.update()
    total = len(plants) + sum(added.values())
    result = {'处理株数': total, '保留株数': total-len(lost), '增植株数': added,
              '原型数量': len(models), **report, '移除株数': len(lost),
              '移除实例': lost, '原位树池待核': retained}
    print('植被净空', json.dumps(result, ensure_ascii=False), flush=True)
    return result
