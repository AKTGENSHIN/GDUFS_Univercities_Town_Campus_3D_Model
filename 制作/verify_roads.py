"""只读检查已保存校区场景的道路。使用 Blender 后台模式与 Shapely 2.x。
blender -b --factory-startup 工程.blend --python-exit-code 1 --python 制作/verify_roads.py -- 报告.json
"""
from pathlib import Path
import json
import sys
from collections import Counter

import bpy
import numpy as np

try:
    import shapely as sp
except ModuleNotFoundError:
    # 可选本地依赖目录，不随工程分发。
    sys.path.insert(0, str(Path(__file__).resolve().parent / '检查' / 'lib'))
    import shapely as sp


GRID = .002  # 米，合并不同物体原点导致的浮点缝隙


def read(seq, prop, width=1, dtype='i'):
    data = np.empty(len(seq)*width, dtype=dtype)
    seq.foreach_get(prop, data)
    return data.reshape(-1, width) if width > 1 else data


def world_coords(obj):
    mat = np.array(obj.matrix_world)
    return read(obj.data.vertices, 'co', 3, 'f') @ mat[:3,:3].T + mat[:3,3]


def a01(x, y):
    return [round(x/.552253+800, 1), round(1600-y/.54912, 1)]


def extent(shape):
    left,bottom,right,top = shape.bounds
    return a01(left, top) + a01(right, bottom)


def planar_network(scene):
    # 只抽取交付模型中的实际朝上面，不依赖建模时的中心线。
    roads, walks = [], []
    collection = bpy.data.collections['道路系统']
    for obj in collection.all_objects:
        if obj.type != 'MESH' or obj.name not in scene.objects:
            continue
        mesh = obj.data
        coords = world_coords(obj)
        starts = read(mesh.polygons, 'loop_start')
        n = read(mesh.polygons, 'loop_total')
        links = read(mesh.loops, 'vertex_index')
        slots = read(mesh.polygons, 'material_index')
        up = read(mesh.polygons, 'normal', 3, 'f') @ np.linalg.inv(np.array(obj.matrix_world)[:3,:3])
        horizontal = up[:,2] > .995*np.linalg.norm(up, axis=1)
        for i,mat in enumerate(mesh.materials):
            if not mat:
                continue
            paint = '标线' in mat.name and not obj.name.startswith('体育馆北侧')
            if mat.name.startswith('细砾沥青') or paint:
                dest = roads
            elif mat.name.startswith('人行道'):
                dest = walks
            else:
                continue
            valid = horizontal & (slots == i)
            for count in np.unique(n[valid]):
                seq = starts[valid & (n == count), None] + np.arange(count)
                dest.append(sp.polygons(coords[links[seq], :2]))

    def merge(groups):
        if not groups:
            raise ValueError('未找到车道或人行道，请检查材质命名。')
        faces = np.concatenate(groups)
        result = sp.union_all(faces[sp.area(faces)>1e-8], grid_size=GRID)
        if not result.is_valid or result.is_empty:
            raise ValueError('无有效路面，请检查网格。')
        sp.prepare(result)
        return result
    return merge(roads), merge(walks)


def obstacles(scene, roads, walks):
    items, trees = Counter(), Counter()
    for obj in scene.objects:
        groups = tuple(c.name for c in obj.users_collection)
        plant = any(c.startswith('绿化') for c in groups)
        if not (plant or any(c.startswith('场景配套') for c in groups)):
            continue
        name = obj.name.partition(' ')[0]
        if name.startswith('小汽车'):
            continue
        x,y,_ = obj.matrix_world.translation
        if sp.contains_xy(roads,x,y):
            items[name] += 1
        if plant and sp.contains_xy(walks,x,y):
            trees[name] += 1
    return {'车道内非机动车及固定物总数':sum(items.values()),'车道内分类':dict(items),
            '人行道内绿植总数':sum(trees.values()),'人行道内分类':dict(trees)}


def cut_walls(obj,level):
    # 每个三角形与水平截面的交线。从同一侧统一包含边界，避免双算顶点。
    vertices = world_coords(obj)
    if vertices[:,2].max() <= level or vertices[:,2].min() > level:
        return None
    triangles = read(obj.data.loop_triangles,'vertices',3)
    high = vertices[triangles,2] > level
    keep = high.any(axis=1) & ~high.all(axis=1)
    if not keep.any():
        return None
    indices = triangles[keep]
    other = np.roll(indices,-1,axis=1)
    crossing = high[keep] != np.roll(high[keep],-1,axis=1)
    a,b = vertices[indices[crossing]],vertices[other[crossing]]
    t = (level-a[:,2])/(b[:,2]-a[:,2])
    points = a[:,:2] + (b[:,:2]-a[:,:2])*t[:,None]
    lines = sp.linestrings(points.reshape(-1,2,2))
    return lines[sp.length(lines)>1e-7]


def wall_report(scene, roads, level):
    groups = {'建筑及场地构件':[], '门岗':[], '外围护栏':[]}
    for obj in scene.objects:
        if obj.type != 'MESH' or '车闸及人行道' in obj.name:
            continue
        coll = obj.users_collection[0].name
        if coll.startswith(('绿化','场景配套','地貌与水系')):
            continue
        if coll.startswith('校区门户'):
            category = '门岗'
        elif '护栏' in obj.name or obj.name.startswith('外围绿带'):
            category = '外围护栏'
        else:
            category = '建筑及场地构件'
        lines = cut_walls(obj,level)
        if lines is None:
            continue
        lines = lines[sp.intersects(roads, lines)]
        if not len(lines):
            continue
        section = sp.union_all(sp.intersection(lines,roads),grid_size=GRID)
        if section.length < .01:
            continue
        # 缓冲区只用于归并邻近线段，长度直接统计原相交线。
        clusters = sp.get_parts(section.buffer(1.0))
        groups[category].append({'物体':obj.name, '截线长度米':round(section.length,2),
                                 '位置A01':[a01(p.centroid.x,p.centroid.y) for p in clusters]})
    return groups


def topology(roads):
    # 检测连续沥青及标线。石材广场、门槛等打断沥青，不能据此断言不能通行。
    def components(gap):
        parts = sp.get_parts(roads.buffer(gap/2, quad_segs=3))
        return sorted((p for p in parts if p.area >= 1.),key=lambda p:-p.area)
    parts = components(.02)
    if not parts:
        raise ValueError('未检测到可统计的路面。')
    return {'车道投影面积平方米':round(roads.area,2),
            '容差2厘米连通片数':len(parts),
            '最大连通片面积占比':round(parts[0].area/sum(p.area for p in parts),5),
            '容差1米连通片数':len(components(1.)),
            '其余较大片区A01左上右下':[extent(p) for p in parts[1:11]]}


def main():
    if not bpy.app.background:
        raise RuntimeError('请在独立 Blender 后台进程运行。')
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower() != '.json':
        raise ValueError('请在 -- 后指定一个 JSON 报告路径。')
    path = Path(args[0])
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    roads,walks = planar_network(scene)
    result = {
        '工程':Path(bpy.data.filepath).name,
        '口径':'道路系统内沥青和标线的朝上面，排除体育馆北侧停车线。物件按原点检测，构件取 0.45、0.88、1.2、1.75 米水平截面，排除车闸及人行道组合件、地貌和配景。连通片忽略不足 1 平方米的碎片，铺装换材分界也会分片，不等于实地可通行性。',
        '路面连通':topology(roads),
        '物件检测':obstacles(scene,roads,walks),
        '墙面与车道相交':{str(h)+'米':wall_report(scene,roads,h) for h in (.45,.88,1.2,1.75)}
    }
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('ROADS',result['工程'],result['物件检测'],
          '车道连通片',result['路面连通']['容差2厘米连通片数'],
          '各高度交叉物体数',{k:sum(map(len,v.values())) for k,v in result['墙面与车道相交'].items()})


if __name__ == '__main__':
    main()
