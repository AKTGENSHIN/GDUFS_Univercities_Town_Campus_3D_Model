"""在 Blender 后台检查南苑楼间球场。读取保存后的世界坐标，不改动文件。
blender -b --factory-startup 工程.blend --python-exit-code 1 --python 制作/verify_courts.py -- 成果/V0.9-球场自检.json
"""
from pathlib import Path
import json
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_roads import read, world_coords, sp
from verify_shore import triangles, region
from verify_fence import mesh_tree


def projection(tri):
    # 同一网格先精确拼合细长三角面，再将合并后的边界取整至 1 毫米。
    patches = sp.polygons(tri[:, :, :2])
    return sp.set_precision(sp.union_all(patches[sp.area(patches)>1e-9]), .001)


def check_court(obj):
    mesh = obj.data
    tri = triangles(obj)
    slots = read(mesh.loop_triangles, 'material_index')

    def material(name):
        index = mesh.materials.find('生活区 · 羽毛球场 · '+name)
        assert index >= 0 and (slots == index).any(), (obj.name, name)
        return tri[slots == index]

    lines = material('白色界线')
    low = lines.min(axis=(0, 1))
    high = lines.max(axis=(0, 1))
    width, length, rise = high-low
    assert np.allclose((width, length, rise), (6.10, 13.40, 0), atol=.0001), obj.name
    centre = (high+low)/2
    # 独立生成标准双打、单打和发球区漆线轮廓，防止只画外框也能过检。
    expected = []
    for side in (-1, 1):
        for x in (2.57, 3.03):
            expected.append(sp.box(side*x-.02, -6.70, side*x+.02, 6.70))
        for y in (2., 5.92, 6.68):
            expected.append(sp.box(-3.05, side*y-.02, 3.05, side*y+.02))
        expected.append(sp.box(-.02, side*2, .02, side*6.68))
    paint = projection(lines-centre)
    # 两端网柱底座局部遮挡边线，按实测占地裁出该处。
    sockets = projection(tri[np.all(abs(tri[:, :, 2]-centre[2]-.042)<.0001, axis=1)]-centre)
    assert len(sp.get_parts(sockets)) == 2
    diff = paint.symmetric_difference(sp.union_all(expected).difference(sockets)).area
    assert diff < .001, (obj.name, diff)
    net = (material('网带')-centre).reshape(-1, 3)
    height = [net[np.abs(net[:, 0]-x)<.001, 2].max() for x in (-3.05, 0, 3.05)]
    assert np.allclose(height, (1.55, 1.524, 1.55), atol=.0001), obj.name
    posts = (material('网柱')-centre).reshape(-1, 3)
    for sign in (-1, 1):
        upright = posts[posts[:, 0]*sign > 0]
        assert upright[:, 2].min() <= .001 and abs(upright[:, 2].max()-1.55) < .001
        assert abs(np.abs(upright[:, 0]).min()-3.05) < .001
    # 地面包括边线、缓冲带及两个网柱底座，不包含球网。
    flat = tri[tri[:, :, 2].max(axis=1)<centre[2]+.05]
    footprint = projection(flat)
    assert abs(footprint.area - 144) < .005 and footprint.covers(sp.Point(centre[:2]))
    return footprint, {'名称': obj.name, '场面含缓冲带平方米': round(footprint.area, 3),
                       '界线外沿长宽米': [round(float(t), 3) for t in (length, width)],
                       '网带西中东高度米': [round(float(t), 3) for t in height],
                       '扣除柱脚后的漆线差异平方米': round(diff, 4)}


def vegetation(scene, floor, edges):
    # 除碰穿长方体外壳的树枝，还检查完全落在壳内的叶片和低灌。
    x0, y0, x1, y1 = floor.bounds
    z0, z1 = .015, 9.015
    corners = [(x, y, z) for z in (z0, z1) for x, y in
               [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]]
    sides = [(i, (i+1)%4, 4+(i+1)%4, i+4) for i in range(4)]
    boundary = BVHTree.FromPolygons(corners, [(0,1,2,3), (7,6,5,4)] + sides)
    roots, canopy = [], []
    for obj in scene.objects:
        if obj.type != 'MESH' or not any(g.name.startswith('绿化') for g in obj.users_collection):
            continue
        x, y, _ = obj.matrix_world.translation
        if sp.contains_xy(edges, x, y):
            roots.append(obj.name)
        box = np.array([obj.matrix_world @ Vector(pt) for pt in obj.bound_box])
        if (box.max(axis=0)<(x0, y0, z0)).any() or (box.min(axis=0)>(x1, y1, z1)).any():
            continue
        pts = world_coords(obj)
        inside = (pts >= (x0, y0, z0)) & (pts <= (x1, y1, z1))
        if inside.all(axis=1).any() or boundary.overlap(mesh_tree(obj)):
            canopy.append(obj.name)
    return roots, canopy


def examine(scene):
    courts = sorted((o for o in scene.objects if o.name.startswith('南苑羽毛球场 ')
                     and '单双打' in o.name), key=lambda o:o.name)
    assert len(courts) == 4, '四片场地未齐'
    footprints, results = zip(*(check_court(obj) for obj in courts))
    floor = sp.union_all(footprints, grid_size=.001)
    assert abs(floor.area-576)<.005 and abs(floor.envelope.area-576)<.005
    edges = projection(triangles(scene.objects['南苑羽毛球场 · 场边走道与排水沟']))
    site = sp.union_all([floor, edges], grid_size=.001)
    assert abs(site.area-43*22.7)<.01
    roots, canopy = vegetation(scene, floor, site)

    # 在两排宿舍和南翼之间，按屋面投影核对每条连廊的中央四米宽条带。
    rows = [[triangles(o) for o in scene.objects if o.name.startswith(f'南苑 {i:02d} 栋')]
            for i in (7, 8)]
    roofs, approaches = [], [site]
    for parts in rows:
        tri = np.concatenate(parts)
        roofs.append(projection(tri[tri[:, :, 2].min(axis=1)>22.7]))
        approaches.append(projection(tri[tri[:, :, 2].max(axis=1)<.20]))
    bridges = [(346,2543,2602), (424,2543,2602), (304,2667,2723),
               (376,2667,2723), (287,2723,2778)]
    connected = [roofs[int(y>2600)].covers(region(x-3.62,y,x+3.62,t)) for x,y,t in bridges]
    gap = roofs[0].distance(roofs[1])
    assert abs(gap-24.925) < .002 and all(connected), (gap, connected)

    # 步道自身伸得够长仍可能止于草坪，所以额外核对终点落在实际车道上。
    streets = []
    west, south, east, north = region(370,2550,510,2710).bounds
    for obj in [scene.objects['宿舍组团 · 连接步道'], *bpy.data.collections['道路系统'].objects]:
        if obj.type != 'MESH':
            continue
        tri = triangles(obj)
        lo, hi = tri.min(axis=1), tri.max(axis=1)
        mask = (lo[:, 2]>-.055) & (hi[:, 2]<.05) & (hi[:, 0]>west) & (lo[:, 0]<east)
        mask &= (hi[:, 1]>south) & (lo[:, 1]<north)
        if mask.any():
            approaches.append(projection(tri[mask]))
            asphalt = [i for i, mat in enumerate(obj.data.materials)
                       if mat.name.startswith('细砾沥青') or '标线' in mat.name]
            if asphalt:
                mask &= np.isin(read(obj.data.loop_triangles, 'material_index'), asphalt)
                streets.append(projection(tri[mask]))
    road = sp.union_all(streets, grid_size=.001)
    paved = sp.union_all(approaches, grid_size=.001).buffer(.003)
    links = {}
    for label,x,u,y in [('7栋入口',436,497,2572.5), ('8栋入口',388,421,2695), ('球场东侧',382,458,2634.5)]:
        links[label] = (paved.covers(region(x, y-1.2, u, y+1.2))
                        and road.covers(region(u-.2, y-.2, u+.2, y+.2)))
    return {'工程': Path(bpy.data.filepath).name,
            '口径': '使用模型网格。屋檐取标高22.7米以上投影，连廊检查屋面中央约4米宽条带。'
                    '三处接路检查1.3米宽连续铺装投影。植被按场地和步道内根点、四片场地上方9米内的实际网格检查。'
                    '数据不代表实地测量或通行认证。',
            '屋檐净距米': round(gap, 3), '连廊接合数': sum(connected), '接主路': links,
            '场内和场边步道植株根点': roots, '场地上方植被侵入': canopy, '球场': results}


if __name__ == '__main__':
    if not bpy.app.background:
        raise RuntimeError('仅供 Blender 后台检查')
    bpy.context.view_layer.update()
    report = examine(bpy.context.scene)
    content = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
    print(content, flush=True)
    if '--' in sys.argv:
        path = Path(sys.argv[sys.argv.index('--')+1])
        if path.suffix.lower() != '.json':
            raise ValueError('请在 -- 后给出 JSON 报告名')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content+'\n',encoding='utf8')
    assert all(report['接主路'].values())
    assert not report['场内和场边步道植株根点'] and not report['场地上方植被侵入']
