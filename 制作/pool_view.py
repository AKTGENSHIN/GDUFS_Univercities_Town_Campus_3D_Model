"""体育区双池的实体视图显示。保留完整分道绳网格及原渲染材质。"""
import bpy
import numpy as np

POOL = '游泳场 | 双池、分道与出发台'
WIDTH, HEIGHT = 88, 64


def _atlas(plan):
    # 在平面上按 40 像素/米采样，再按 20 厘米的覆盖率计算视口颜色。
    # 只在垂直于泳道的方向增加少量滤波，抑制移动时的点状亮斑。
    w, h = WIDTH * 5, HEIGHT * 5
    pixels = np.empty((h*8,w*8,4), dtype=np.float32)

    def color(name):
        rgb = np.array(bpy.data.materials[name].diffuse_color[:3])
        return (*np.where(rgb <= .0031308, rgb*12.92, 1.055*rgb**(1/2.4)-.055), 1.)

    def span(pos, size, n):
        center = n*4 + pos*40
        return slice(round(center-size*20), round(center+size*20))

    pixels[:] = color(plan[0][-1])
    for x,y,dx,dy,material in plan:
        pixels[span(y,dy,h), span(x,dx,w)] = color(material)
    rgba = pixels.reshape(h,8,w,8,4).mean(axis=(1,3))
    rgba[:,1:-1] = .25*rgba[:,:-2] + .5*rgba[:,1:-1] + .25*rgba[:,2:]
    image = bpy.data.images.new('游泳场 · 双池俯视', width=w, height=h, alpha=False)
    image.colorspace_settings.name = 'sRGB'
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    return image


def set_pool_view(scene, plan):
    obj = scene.objects[POOL]
    mesh = obj.data
    if mesh.get('双池俯视贴图'):
        return
    uv = mesh.uv_layers.new(name='双池平面投影')
    image = _atlas(plan)
    slots = {}
    underside = set()
    for face in mesh.polygons:
        # 不修改出发台、扶梯和其他运动场使用的原材质。
        points = [mesh.vertices[i].co for i in face.vertices]
        low, high = min(p.z for p in points), max(p.z for p in points)
        slot = face.material_index
        rope = (.223 < low and high < .317 and
                mesh.materials[slot].name.split(' · ')[-1]
                in {'场名字红','橙黄标线','白色氟碳漆','球架深蓝'})
        if rope:
            underside.update(i for i in face.vertices if mesh.vertices[i].co.z < .27)
        elif high > .2381 or face.normal.z < 0:
            continue
        if slot not in slots:
            # 活动图像节点只供实体模式采样，保留原有的 Cycles 着色连接。
            mat = mesh.materials[slot].copy()
            mat.name = mesh.materials[slot].name + ' · 双池'
            mat.roughness, mat.metallic = .32, .24
            nodes = mat.node_tree.nodes
            texture = nodes.new('ShaderNodeTexImage')
            texture.label = '实体视图 · 俯视细线滤波'
            texture.image = image
            texture.location = (-620,-440)
            nodes.active = texture
            slots[slot] = len(mesh.materials)
            mesh.materials.append(mat)
        face.material_index = slots[slot]
        for loop,p in zip(face.loop_indices,points):
            uv.data[loop].uv = (.5+p.x/WIDTH, .5+p.y/HEIGHT)
    mesh.update()
    # 六边形分道绳的下半圈在远处会与表面交替出现。仅在视口
    # 预览保留上半圈，近景编辑可以关闭此修改器。渲染仍用完整截面。
    assert len(underside) == 2*9*10*6
    group = obj.vertex_groups.new(name='分道绳 · 下半圈')
    group.add(sorted(underside),1.,'REPLACE')
    mask = obj.modifiers.new('分道绳 · 高空预览', 'MASK')
    mask.vertex_group = group.name
    mask.invert_vertex_group = True
    mask.show_render = False
    mesh['双池俯视贴图'] = True
    scene.display.shading.color_type = 'TEXTURE'
    for a in bpy.data.screens['Layout'].areas:
        if a.type == 'VIEW_3D':
            a.spaces.active.shading.color_type = 'TEXTURE'
