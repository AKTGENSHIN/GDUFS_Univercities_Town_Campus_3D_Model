"""从保存后的网格检查教学区湖岸。用法同 verify_roads.py，依赖 Shapely 2.x。
blender -b --factory-startup 工程.blend --python-exit-code 1 --python 制作/verify_shore.py -- 成果/V0.9-湖岸自检.json
"""
from pathlib import Path
import json
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_roads import read, world_coords, extent, sp


def triangles(obj):
    return world_coords(obj)[read(obj.data.loop_triangles, 'vertices', 3)]


def projection(tris):
    # 实际三角面转米制平面并集，1 mm 网格消除浮点尾差。
    patches = sp.polygons(tris[:, :, :2])
    return sp.union_all(patches[sp.area(patches) > 1e-8], grid_size=.001)


def region(x0, y0, x1, y1):
    return sp.box((x0-800)*.552253, (1600-y1)*.54912,
                  (x1-800)*.552253, (1600-y0)*.54912)


def examine(scene):
    shore = scene.objects['语心湖 | 草坡与水面']
    faces = triangles(shore)
    lake = projection(faces)
    idx = shore.data.materials.find('语心湖 · 水面')
    if idx < 0:
        raise ValueError('未找到语心湖水面材质')
    wet = projection(faces[read(shore.data.loop_triangles, 'material_index') == idx])
    coords = world_coords(shore)
    raw = [sp.Polygon(coords[list(f.vertices), :2])
           for f in shore.data.polygons if f.material_index == idx]
    if lake.is_empty or wet.is_empty:
        raise ValueError('空湖面')
    results = {}
    for obj in scene.objects:
        if obj.type != 'MESH' or not obj.name.startswith(('博学楼', '崇实楼')):
            continue
        parts = triangles(obj)
        base = projection(parts[parts[:, :, 2].max(axis=1) < .5])
        if base.is_empty:
            continue
        over = base.intersection(wet)
        row = {'水面重叠平方米': round(over.area, 3),
               '水面及岸坡合计重叠平方米': round(base.intersection(lake).area, 3),
               '距坡顶最近米': round(base.distance(lake), 3),
               '距水线最近米': round(base.distance(wet), 3)}
        if over.area:
            row['水面重叠范围A01'] = extent(over)
        if obj.name.startswith('博学楼 G 座'):
            # 桥端铺装高于草地，单独取图二楼角和斜廊，不把桥端台阶算入墙基。
            corner = base.intersection(region(1000, 1705, 1052, 1750))
            buried = projection(parts[parts[:, :, 2].max(axis=1) <= -.06])
            row['东南角近地投影平方米'] = round(corner.area, 3)
            # 台基上方压边每侧外挑约 5.5 mm。面积判断允许 1 cm 的水平出挑。
            row['扣除1厘米压边后未落地面积平方米'] = round(corner.difference(buried.buffer(.01)).area, 3)
        results[obj.name] = row
    # 保留沿湖步道和两座广场的净距，避免仅靠向对岸移动整条水道来消除交叠。
    facilities = {}
    tail = region(900, 1698, 1180, 1860)
    for name in ('步行系统 | 桥头与楼间步道', '行政区 | 湖端阶梯广场与树池'):
        tris = triangles(scene.objects[name])
        low = (tris[:, :, 2].max(axis=1) < .30) & (tris[:, :, 2].min(axis=1) > -.5)
        shape = projection(tris[low]).intersection(tail)
        if shape.is_empty:
            raise ValueError('未测得湖尾铺装 '+name)
        facilities[name] = {'水面及岸坡合计重叠平方米': round(shape.intersection(lake).area, 3),
                            '距坡顶最近米': round(shape.distance(lake), 3)}
    return {'工程': Path(bpy.data.filepath).name,
            '口径': '教学区网格三顶点均低于 0.5 米的三角面投影并集，含楼座所在对象内的近地铺装。'
                    '按实际水面及岸坡网格计算最近水平距离与投影交叠。G 座东南角检测窗为 A01 '
                    '(1000,1705) 至 (1052,1750)，以 -0.06 米草坪标高检查台基。'
                    '湖尾铺装检测窗为 A01 (900,1698) 至 (1180,1860)。数值为模型尺寸。',
            '原始水面轮廓有效': all(p.is_valid for p in raw),
            '水面连通片数': len(sp.get_parts(wet)),
            '湖尾铺装': facilities,
            '教学区': results}


def validate(report):
    assert report['原始水面轮廓有效'] and report['水面连通片数'] == 1
    for name, row in report['湖尾铺装'].items():
        assert row['水面及岸坡合计重叠平方米'] == 0 and row['距坡顶最近米'] > 0, name
    rows = report['教学区']
    assert all(any(name.startswith('博学楼 '+letter+' 座') for name in rows)
               for letter in 'ABCDEFG')
    for name, row in rows.items():
        assert row['水面及岸坡合计重叠平方米'] == 0 and row['距坡顶最近米'] > 0, name
        if name.startswith('博学楼 G 座'):
            assert row['东南角近地投影平方米'] > 0
            assert row['扣除1厘米压边后未落地面积平方米'] < .01, row


if __name__ == '__main__':
    if not bpy.app.background:
        raise RuntimeError('仅供 Blender 后台检查')
    result = examine(bpy.context.scene)
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    payload = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
    if args:
        output = Path(args[0])
        if output.suffix.lower() != '.json':
            raise ValueError('请提供 JSON 输出路径')
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(payload+'\n', encoding='utf8')
    else:
        print(payload)
    if bpy.context.scene.get('广外表面修复') != 'V1.0.5':
        validate(result)
    print('SHORE', result['工程'], next(row for name, row in result['教学区'].items()
                                         if name.startswith('博学楼 G 座')))
