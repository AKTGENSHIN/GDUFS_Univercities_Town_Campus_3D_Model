"""正门广场灯具。据广外 2025 年 9 月 5 日校园焕新报道校对总量。
灯位沿 B03、H04、H08 可见的树池外缘、广场两侧与门前铺装推定。
在路面镶嵌与植被净空处理完成后，由 finish.py 调用。
"""


def place_plaza_lights(scene):
    import math
    import bpy
    from mathutils import Vector

    # 局部坐标与 landmarks.py 中的 origin 一致。避开正门、馆名和湖岸三条取景轴线。
    high = [(150, -39), (148, 39), (253, -39), (254, 39), (308, -35), (308, 35),
            (-139, -85), (-80, -85), (-33, -82), (-139, 43), (-78, 43), (-16, 43), (48, 43)]
    garden = [(-136, 57), (-76, 57), (-36, 57)]
    # 从上方投射射线可见，原 y=-56 的七处位于德馨楼屋顶投影内，退到楼前砖带。
    adjust = dict(zip(range(106, 221, 19), (115, 131, 144, 163, 182, 193, 217)))
    co, si = math.cos(.648), math.sin(.648)

    def point(x, y):
        return Vector(((x*co+y*si-40)*.552253, (400+x*si-y*co)*.54912, 0))

    bpy.context.view_layer.update()
    # 只在铺地、草地取样，避免拾取灯具自身、楼顶、树冠及广告牌。
    surfaces = [(o, o.matrix_world.inverted()) for o in scene.objects if o.type == 'MESH'
                and o.name.startswith(('正门南广场 |', '语心广场 |', '外环东路 178 号 |', '场地 |'))]

    def ground(p):
        heights = []
        ray = Vector((p.x, p.y, .23))
        for obj, inverse in surfaces:
            hit, loc, _, _ = obj.ray_cast(inverse @ ray, (0, 0, -1), distance=.38)
            if hit:
                heights.append((obj.matrix_world @ loc).z)
        if not heights:
            raise ValueError(f'正门广场灯具下无地面 {p}')
        return max(heights)

    for prefix, positions, target in [('广场高杆灯', high, 18), ('庭院灯', garden, 38)]:
        lights = sorted((o for o in scene.objects if o.name.startswith(prefix+' ')), key=lambda o: o.name)
        if not lights:
            raise ValueError('找不到原始灯具 '+prefix)
        for lamp in lights:
            if prefix == '庭院灯':
                for x, new_x in adjust.items():
                    if (lamp.location.xy-point(x, -56).xy).length < .03:
                        lamp.location = point(new_x, -40)
                        break
            # 旧实例曾使用统一标高，在草地、不同铺装之间需逐个纠正。
            lamp.location.z = ground(lamp.location)
        source = lights[0]
        for x, y in positions:
            if len(lights) >= target:
                break
            pos = point(x, y)
            if any((o.location.xy-pos.xy).length < 2 for o in lights):
                continue
            pos.z = ground(pos)
            lamp = source.copy()
            lamp.name = f'{prefix} {len(lights)+1:04d}'
            lamp.location = pos
            source.users_collection[0].objects.link(lamp)
            lights.append(lamp)
        if len(lights) != target:
            raise ValueError(f'{prefix} 应为 {target} 套，实为 {len(lights)} 套')
        print('正门广场', prefix, len(lights), flush=True)
    bpy.context.view_layer.update()
