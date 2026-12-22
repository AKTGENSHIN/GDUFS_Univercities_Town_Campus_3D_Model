"""只读核验成品中实际使用的植被。省略 -- 报告.json 时仅输出到终端。
blender -b --factory-startup 工程.blend --python-exit-code 1 --python 制作/verify_plants.py -- 报告.json
"""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

import bpy
import numpy as np


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read(items, key, width=1, dtype='i'):
    values = np.empty(len(items) * width, dtype=dtype)
    items.foreach_get(key, values)
    return values.reshape(-1, width) if width > 1 else values


def source_info(mesh, credits):
    info = {key: mesh.get(key) for key in ('植物原型', '来源编号', '来源页面', '许可')}
    for key, value in info.items():
        check(isinstance(value, str) and value.strip(), f'{mesh.name} 缺少{key}')
    url = urlsplit(info['来源页面'])
    check(url.scheme in ('http', 'https') and url.hostname, f'{mesh.name} 来源页面无效')
    license_name, _, artist = info['许可'].partition(' · ')
    if license_name == 'CC BY 4.0':
        title = info['来源编号'].split(' · ')[0]
        for term in (title, artist, info['来源页面'], license_name, 'creativecommons.org/licenses/by/4.0/'):
            check(term and term in credits, f'{mesh.name} 内嵌署名缺少作品名、作者、来源或许可 {term}')
        check(any(word in credits for word in ('改编', '修改', '调整')), f'{mesh.name} 未注明改动')
    else:
        check(license_name == 'CC0 1.0', f'{mesh.name} 请人工复核许可 {license_name}')
    return info


def image_info(image):
    # 从 Blender 读取实际解码的像素，文件名或打包标记本身不能证明贴图可读。
    packed = image.packed_file
    check(packed and packed.size > 0 and not image.library, f'{image.name} 未内嵌')
    w, h = image.size
    count = len(image.pixels)
    check(w > 0 and h > 0 and count == w*h*4, f'{image.name} 无有效像素')
    pixels = np.empty(count, dtype='f')
    image.pixels.foreach_get(pixels)
    check(np.isfinite(pixels).all(), f'{image.name} 贴图像素异常')
    return {'像素尺寸': [w, h], '内嵌字节': packed.size}


def mesh_textures(mesh, images):
    # 按实际使用的材质槽检查渲染 UV。枝叶可能共用贴图，图像数据块只解码一次。
    uv_layer = next((layer for layer in mesh.uv_layers if layer.active_render), None)
    check(uv_layer and len(uv_layer.uv) == len(mesh.loops), f'{mesh.name} 缺少完整的渲染 UV')
    uv = read(uv_layer.uv, 'vector', 2, 'f')
    check(np.isfinite(uv).all(), f'{mesh.name} UV 坐标异常')
    corners = read(mesh.loop_triangles, 'loops', 3)
    a, b, c = uv[corners].transpose(1, 0, 2)
    area = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1]) - (c[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1])
    slots = read(mesh.loop_triangles, 'material_index')
    used = set()
    for index in np.unique(slots):
        material = mesh.materials[int(index)]
        check(material and material.node_tree, f'{mesh.name} 材质槽 {index} 失效')
        check(np.any(np.abs(area[slots == index]) > 1e-12), f'{material.name} UV 全部退化')
        nodes = [n for n in material.node_tree.nodes if n.type == 'TEX_IMAGE']
        check(nodes and any(out.is_linked for n in nodes for out in n.outputs),
              f'{material.name} 缺少已连接的贴图')
        for node in nodes:
            image = node.image
            check(image, f'{material.name} 有空图像节点')
            if image.name not in images:
                images[image.name] = image_info(image)
            used.add(image.name)
    return {'渲染UV': uv_layer.name, '贴图': sorted(used)}


def prototype(mesh, objects, credits, images, unit):
    check(not mesh.library and len(mesh.vertices) and len(mesh.loop_triangles), f'{mesh.name} 非本地有效网格')
    coords = read(mesh.vertices, 'co', 3, 'f')
    check(np.isfinite(coords).all(), f'{mesh.name} 顶点坐标异常')
    local_height = float(np.ptp(coords[:, 2]))
    heights = []
    for obj in objects:
        # 世界高度不计平移。对有倾角的物体直接投影所有顶点。
        x, y, z = obj.matrix_world[2][:3]
        span = local_height * abs(z) if x == y == 0 else float(np.ptp(coords @ (x, y, z)))
        check(math.isfinite(span) and span > 0, f'{obj.name} 高度异常')
        heights.append(span * unit)
    row = {'株数': len(objects), '共享网格': len(objects) > 1, '网格用户数': mesh.users,
           '每株三角面': len(mesh.loop_triangles),
           '株高范围米': [round(min(heights), 3), round(max(heights), 3)]}
    if mesh.name.startswith('岭南植物 · 簕杜鹃'):
        # 保留原工程的程序花灌木，不要求其具有外部来源、UV 和图像纹理。
        row.update({'植物原型': mesh['植物原型'], '来源': '原场景程序建模'})
    else:
        check(mesh.name.startswith('校园植被 · '), f'未识别的绿化网格 {mesh.name}')
        row.update(source_info(mesh, credits))
        row.update(mesh_textures(mesh, images))
    return row


def verify(scene):
    groups = defaultdict(list)
    classes = Counter()
    for obj in scene.objects:
        if obj.type == 'MESH' and any(c.name.startswith('绿化') for c in obj.users_collection):
            groups[obj.data].append(obj)
            classes[obj.name.partition(' ')[0]] += 1
    count = sum(classes.values())
    check(count, '场景中没有绿化网格')
    text = bpy.data.texts.get('植物来源与署名')
    check(text and not text.library and text.as_string().strip(), '缺少内嵌的植物来源与署名')
    credits = text.as_string()
    images, rows = {}, {}
    for mesh in sorted(groups, key=lambda m: m.name):
        rows[mesh.name] = prototype(mesh, groups[mesh], credits, images, scene.unit_settings.scale_length)

    # 仅交叉核对生成时记录的数量，避免再执行会移动植株的净空调整。
    clearance = json.loads(scene.get('植被校核', 'null'))
    check(isinstance(clearance, dict) and clearance.get('保留株数') == count, '植被校核记录与现存株数不符')
    removed = clearance.get('移除实例', [])
    check(clearance.get('移除株数') == len(removed) and clearance.get('处理株数') == count + len(removed),
          '植被校核记录中的处理、移除或保留数量不一致')
    return {
        '工程': Path(bpy.data.filepath).name, '绿化总株数': count, '分类株数': dict(sorted(classes.items())),
        '原型数量': len(rows), '共享原型数量': sum(r['共享网格'] for r in rows.values()),
        '不重复三角面': sum(r['每株三角面'] for r in rows.values()),
        '按株展开三角面': sum(r['每株三角面'] * r['株数'] for r in rows.values()),
        '内嵌贴图数量': len(images), '内嵌贴图总字节': sum(i['内嵌字节'] for i in images.values()),
        '署名文本': text.name, '原型': rows, '贴图': images, '植被校核': clearance,
        '说明': '按绿化集合中的实际网格统计，株高取世界坐标垂直跨度。植被校核为生成时保存的记录。'
    }


def main():
    check(bpy.app.background, '请在独立 Blender 后台进程中运行')
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    check(not args or len(args) == 1 and Path(args[0]).suffix.lower() == '.json', '可选参数为 -- 报告.json')
    result = verify(bpy.context.scene)
    content = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
    if args:
        path = Path(args[0])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content+'\n', encoding='utf-8')
    else:
        print(content)
    print('PASS', result['工程'], '植株', result['绿化总株数'], '原型', result['原型数量'],
          '内嵌贴图', result['内嵌贴图数量'])


if __name__ == '__main__':
    main()
