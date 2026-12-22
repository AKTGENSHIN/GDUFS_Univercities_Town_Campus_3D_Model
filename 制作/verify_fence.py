"""检查交付文件中校园铁艺栅栏的实际网格。须在 Blender 后台运行。
在 -- 后给出可选的 JSON 路径。道路平面与 verify_roads 采用同一口径。
"""
from pathlib import Path
import json
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_roads import a01, planar_network, read, sp, world_coords


def inspect_panel(mesh):
    xyz = read(mesh.vertices, 'co', 3, 'f')
    # 逐跨抽查实际竖杆数、柱脚和矛头，而非只统计物体数量。
    picks = np.unique(xyz[(abs(xyz[:, 2]-2.339) < .0001) & (xyz[:, 1] > 0), 0])
    posts = xyz[(abs(xyz[:, 2]+.14) < .0001) & (xyz[:, 1] > 0), 0]
    n = mesh['净跨内竖杆']
    length = (n+1)*.137
    assert len(picks) == n*2, mesh.name
    centres = picks.reshape(-1, 2).mean(axis=1)
    assert np.allclose(centres, .137*np.arange(1, n+1), atol=.0001), mesh.name
    anchors = np.sort(posts).reshape(-1, 2).mean(axis=1)
    expected = [0, length] if mesh['独立末柱'] else [0]
    assert len(anchors) == len(expected) and np.allclose(anchors, expected, atol=.0001), mesh.name
    return length, anchors


def mesh_tree(obj, floor=None):
    xyz = world_coords(obj)
    ids = read(obj.data.loop_triangles, 'vertices', 3)
    if floor is not None:
        z = xyz[ids, 2]
        ids = ids[(z.min(axis=1) <= 2.74) & (z.max(axis=1) >= floor)]
    if len(ids):
        return BVHTree.FromPolygons(xyz.tolist(), ids.tolist(), all_triangles=True)


def verify(scene):
    panels = [o for o in scene.objects if o.type == 'MESH' and o.name.startswith('外围绿带')]
    assert panels, '校区围栏缺失'
    dimensions = {m: inspect_panel(m) for m in {o.data for o in panels}}
    lines, pins, ends = [], [], []
    for o in panels:
        length, anchors = dimensions[o.data]
        def xy(x):
            return tuple((o.matrix_world @ Vector((x, 0, 0))).xy)
        edge = sp.LineString([xy(0), xy(length)])
        lines.append(edge)
        pins.extend(sp.Point(xy(t)) for t in anchors)
        ends.append(sp.Point(xy(length)))
    pin_tree = sp.STRtree(pins)
    line_tree = sp.STRtree(lines)
    duplicates = [(i, j) for i, j in pin_tree.query(pins, 'dwithin', distance=.23).T if i < j]
    missing = [a01(p.x, p.y) for p in ends if not len(pin_tree.query(p, 'dwithin', distance=.001))]
    roads, walks = planar_network(scene)
    # 取栏片两侧各 10.5 厘米，含柱脚的约略宽度。转角处柱脚中心另验。
    area = sp.buffer(lines, .105, quad_segs=3)
    drive = [panels[i].name for i in np.flatnonzero(sp.intersects(roads, area))]
    foot = [panels[i].name for i in np.flatnonzero(sp.intersects(walks, area))]
    collisions = []
    grounded = set()
    cache = {}
    for o in scene.objects:
        if o.type != 'MESH' or o.name.startswith('外围绿带'):
            continue
        group = o.users_collection[0].name
        if group.startswith('绿化'):
            continue
        pts = np.array([o.matrix_world @ Vector(v) for v in o.bound_box])
        bounds = sp.box(*pts[:, :2].min(axis=0), *pts[:, :2].max(axis=0))
        if pts[:, 2].min() <= .15 and pts[:, 2].max() >= -.14 and not group.startswith('场景配套'):
            inv = o.matrix_world.inverted()
            for i in pin_tree.query(bounds):
                if i in grounded:
                    continue
                p = pins[i]
                src = inv @ Vector((p.x, p.y, .15))
                hit, loc, _, _ = o.ray_cast(src, (0, 0, -1), distance=.29)
                if hit and -.14 <= (o.matrix_world @ loc).z <= .15:
                    grounded.add(i)
        # 在建筑、门岗、下沉通道和配套设施中检查超出路面高度的实体。
        if group.startswith(('地貌与水系', '道路系统')) or pts[:, 2].max() < .14:
            continue
        near = line_tree.query(bounds, 'dwithin', distance=.17)
        if not len(near):
            continue
        tree = mesh_tree(o, .14)
        if tree is None:
            continue
        for j in near:
            if j not in cache:
                cache[j] = mesh_tree(panels[j])
            if tree.overlap(cache[j]):
                collisions.append([o.name, panels[j].name])
    floating = [a01(p.x, p.y) for i, p in enumerate(pins) if i not in grounded]
    result = {
        '工程': Path(bpy.data.filepath).name,
        '依据': '依据网格投影、柱脚垂线和三角面相交复查。地面接触允许柱脚埋入。'
                '不检查枝叶或地下结构，不用于推断现实的总围长或通行条件。',
        '栏片数': len(panels), '共享栏片网格数': len(dimensions),
        '栏线长度米': round(sum(edge.length for edge in lines), 2),
        '柱脚数': len(pins), '教学区示意柱头灯数': sum(int(o.data['柱头灯']) for o in panels),
        '近距重复立柱': len(duplicates), '缺末柱位置A01': missing, '柱脚未接地A01': floating,
        '车道投影重叠': drive, '步道投影重叠': foot, '地上构件相交': collisions}
    return result


if __name__ == '__main__':
    if not bpy.app.background:
        raise RuntimeError('请在 Blender 后台运行')
    bpy.context.view_layer.update()
    report = verify(bpy.context.scene)
    content = json.dumps(report, ensure_ascii=False, indent=2)
    print(content)
    if '--' in sys.argv and len(sys.argv) > sys.argv.index('--')+1:
        Path(sys.argv[sys.argv.index('--')+1]).write_text(content+'\n', encoding='utf8')
    assert not any(report[key] for key in ('近距重复立柱', '缺末柱位置A01', '柱脚未接地A01',
                                         '车道投影重叠', '步道投影重叠', '地上构件相交'))
