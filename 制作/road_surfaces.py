"""道路表面镶嵌。保留原材质和分组，把线漆、路缘、路面、步道和草坪分成互不重叠的区域。"""


def fix_road_surfaces():
    import bpy
    from collections import defaultdict
    from math import floor
    from mathutils import Vector, geometry

    bpy.context.view_layer.update()
    scene = bpy.context.scene
    ground = scene.objects.get('场地 | 中环东路两侧及外围背景')
    roads = bpy.data.collections.get('道路系统')
    marker = '路面已镶嵌'
    if not ground or not roads or ground.data.get(marker):
        return {'objects': 0}

    objects = [ground] + [o for o in roads.objects
                          if o.type == 'MESH' and not o.name.startswith('外围绿带')]
    import numpy as np
    street_set = set(objects)
    # 选择首版原生几何，排除实例、曲面、植被、导入物体以及带变形数据的模型。
    groups = ('生活区','行政办公区','博学楼','崇实楼','体育运动区','人行设施',
              '入口与广场','校区门户','语心广场')
    for o in scene.objects:
        # 可转动的轴套与轴承座留有机械间隙。不要把低位轴套当成路面镶到固定轴承上。
        if o.get('独立转子'):
            continue
        # 门翼按斜距分跨，有些栏片仅使用一次。它们的柱脚必须保留完整土层。
        if o.type != 'MESH' or '净跨内竖杆' in o.data or o.data.users != 1 or o.data.shape_keys or o.data.uv_layers:
            continue
        if not any(c.name.startswith(groups) for c in o.users_collection):
            continue
        if min(pt[2] for pt in o.bound_box) > .22 or abs(o.location.z) > .001:
            continue
        objects.append(o)

    # 使用原始物体的 Z 坐标区分层次。漆线镶在路面上，台阶留在原高度。
    vertices, coords, edges = [], {}, set()
    levels = {0: -.060, 1: -.030, 2: -.014}
    pool = scene.objects.get('游泳场 | 双池、分道与出发台')

    def surface_height(ob, z):
        if ob == pool:
            # inputs 仍用原标高裁出可见轮廓。漆线和砖缝与其所在表面齐平。
            if abs(z-.253)<.0001:
                z = .238
            elif .1449 <= z <= .1461:
                z = .135
        if ob == ground:
            return 0
        if ob in street_set and z < .015:
            return 1 if z < -.022 else 2
        if z < -.022:
            return 1
        if z <= -.014:
            return 2
        key = 3 + round((z+.014)*100000)
        levels[key] = round(z,5)
        return key
    inputs, output = [], defaultdict(list)
    index = defaultdict(list)
    old_faces = defaultdict(list)
    cell = 16.0

    def add_point(xy):
        if xy not in coords:
            coords[xy] = len(vertices)
            vertices.append(Vector(xy))
        return coords[xy]

    def add_surface(poly, obj, material, z):
        ids = [add_point(v) for v in poly]
        for a, b in zip(ids, ids[1:] + ids[:1]):
            if a != b:
                edges.add((min(a, b), max(a, b)))
        x, y = zip(*poly)
        bounds = min(x), max(x), min(y), max(y)
        # 车行区域优先于穿过的低铺装，实际高度由 rank 决定。
        rank = surface_height(obj,z)
        number = len(inputs)
        priority = z + .09 if obj in street_set and rank == 2 else z
        inputs.append((priority, rank, obj, material, bounds, poly))
        for i in range(floor(bounds[0]/cell), floor(bounds[1]/cell) + 1):
            for j in range(floor(bounds[2]/cell), floor(bounds[3]/cell) + 1):
                index[i, j].append(number)

    def collect_paving(ob):
        # 只重铺完全位于地面附近的独立薄板与单面漆线。与高墙、阶梯、
        # 斜坡相连的顶点均保持原状。每个物体在局部坐标中保留原点。
        m = ob.data
        def read(seq,key,dtype,n=1):
            a = np.empty(len(seq)*n,dtype=dtype)
            seq.foreach_get(key,a)
            return a if n==1 else a.reshape(-1,n)
        co = read(m.vertices,'co','f',3)
        links = read(m.loops,'vertex_index','i')
        starts = read(m.polygons,'loop_start','i')
        z = co[:,2]
        low = np.minimum.reduceat(z[links],starts)
        high = np.maximum.reduceat(z[links],starts)
        normals = read(m.polygons,'normal','f',3)
        flat = (high-low<.00003)
        upright = np.abs(normals[:,2]) < 1.e-5
        # 游泳场还要纳入白边、蓝衬、水面和 T 线。浮绳、扶梯与跳台
        # 因有斜面或高于此范围，仍作为完整的三维构件保留。
        ceiling = .254 if ob == pool else .217
        excluded = (low < -.091) | (high > ceiling) | ~(flat|upright)
        face_id = np.repeat(np.arange(len(starts)),np.diff(np.r_[starts,len(links)]))
        while True:
            reject = np.zeros(len(co),bool)
            reject[links[excluded[face_id]]] = True
            bad = np.logical_or.reduceat(reject[links],starts)
            if np.array_equal(bad,excluded):
                break
            excluded=bad
        single = np.logical_and.reduceat(np.bincount(links)[links] == 1,starts)
        top = ~excluded & flat & ((normals[:,2]>.99)|single) & (high>-.055)
        if not top.any():
            return
        keep = excluded.copy()
        # 保留两座田径场的地基轮廓和原始外框测量基准。
        if '田径场' in ob.name:
            keep[0] = True
        old_faces[ob].extend(np.flatnonzero(keep).tolist())
        for i in np.flatnonzero(top):
            f = m.polygons[int(i)]
            poly = [(ob.matrix_world @ m.vertices[v].co).xy[:] for v in f.vertices]
            add_surface(poly,ob,f.material_index,float(high[i]))

    for ob in objects:
        if ob not in street_set:
            collect_paving(ob)
            continue
        mesh = ob.data
        xyz = [tuple(ob.matrix_world @ v.co) for v in mesh.vertices]
        for face in mesh.polygons:
            material = face.material_index
            name = mesh.materials[material].name
            xyzs = [xyz[i] for i in face.vertices]
            z = xyzs[0][2]
            paint = name == '道路 · 冷白标线'
            if ob.name.startswith('体育馆北侧') and paint:
                if face.normal.z > .999:
                    add_surface([pt[:2] for pt in xyzs], ob, material, z)
                continue
            if paint and face.normal.z < .999:
                # 删除原虚线和过街线薄盒的底面及侧面，只以朝上的漆面划分区域。
                continue
            if (abs(face.normal.z) < .999 or not -.061 <= z <= .014
                    or (ob == ground and name != '绿地 · 草坡')):
                old_faces[ob].append(face.index)
                continue
            add_surface([pt[:2] for pt in xyzs], ob, material, z)

    # 道路的小半径转弯有非凸四边形。用约束边细分，再按三角形
    # 质心判断覆盖，避免自交轮廓的绕向反转把材质放到路外。
    points, _, triangles, *_ = geometry.delaunay_2d_cdt(
        vertices, sorted(edges), [], 0, .001, False)
    for ids in index.values():
        ids.sort(key=lambda k: (inputs[k][0], k), reverse=True)

    def contains(poly, x, y):
        inside = False
        a, b = poly[-1]
        for u, v in poly:
            if (b > y) != (v > y) and x < (u-a)*(y-b)/(v-b) + a:
                inside = not inside
            a, b = u, v
        return inside

    def top(x, y):
        for k in index.get((floor(x/cell), floor(y/cell)), ()):
            _, rank, obj, material, (l, r, b, t), poly = inputs[k]
            if l <= x <= r and b <= y <= t and contains(poly, x, y):
                return rank, obj, material
        return None

    junctions = {}
    areas = [0., 0., 0., 0.]
    stats = {'objects': len(objects), 'source_faces': len(inputs),
             'surface_triangles': 0, 'curb_faces': 0}
    for tri in triangles:
        a, b, c = [points[i] for i in tri]
        cross = (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
        if abs(cross) < 1e-10:
            continue
        owner = top((a.x+b.x+c.x)/3, (a.y+b.y+c.y)/3)
        if not owner:
            continue
        rank, ob, material = owner
        areas[min(rank,3)] += abs(cross) * .5
        if cross < 0:
            tri = tri[::-1]
        output[ob].append((material, [(i, rank) for i in tri]))
        stats['surface_triangles'] += 1
        for u, v in zip(tri, tri[1:] + tri[:1]):
            other = junctions.pop((v, u), None)
            if other is None:
                junctions[u, v] = owner
            elif other[0] != rank:
                # CCW 顶面的逆向边，加竖直封边填补与相邻低面的高差。
                lower = min(rank, other[0])
                high, target, slot = max((owner, other), key=lambda x: x[0])
                i, j = (u, v) if high == rank else (v, u)
                wall = [(i, lower), (j, lower), (j, high), (i, high)]
                output[target].append((slot, wall))
                stats['curb_faces'] += 1

    for (u,v), (rank,ob,slot) in junctions.items():
        if rank>2:
            output[ob].append((slot, [(u,0),(v,0),(v,rank),(u,rank)]))
            stats['curb_faces']+=1
    stats['area_m2'] = [round(v, 3) for v in areas]
    if not all(areas):
        raise ValueError('道路细分未找到全部三类地表，保留原网格。')

    replacements = []
    for ob in objects:
        if not output[ob]:
            continue
        me = ob.data
        mesh = me.copy()
        mesh.clear_geometry()
        inv = ob.matrix_world.inverted()
        verts, faces, slots, local = [], [], [], {}
        # 转回各自的单精度局部坐标时，极靠近的交点会合并。
        # 对合并后退化的三角形不建面，避免产生零面积法线。
        unique = {}

        def point(key):
            if key not in local:
                i, level = key
                if level < 0:
                    local[key] = len(verts)
                    verts.append(tuple(me.vertices[i].co))
                else:
                    co = tuple(inv @ Vector((*points[i], levels[level])))
                    if co not in unique:
                        unique[co] = len(verts)
                        verts.append(co)
                    local[key] = unique[co]
            return local[key]

        for num in old_faces[ob]:
            f = me.polygons[num]
            slots.append(f.material_index)
            faces.append([point((i, -1)) for i in f.vertices])
        used_faces = set()
        for slot, poly in output[ob]:
            indices = [point(k) for k in poly]
            signature = tuple(sorted(indices))
            if len(set(indices)) < len(poly) or signature in used_faces:
                stats['surface_triangles' if len(poly) == 3 else 'curb_faces'] -= 1
                continue
            used_faces.add(signature)
            slots.append(slot)
            faces.append(indices)
        mesh.from_pydata(verts, [], faces)
        mesh.polygons.foreach_set('material_index', slots)
        mesh.update()
        if mesh.validate(verbose=False, clean_customdata=False):
            raise ValueError('道路网格无效，保留原场景。' + ob.name)
        replacements.append((ob, mesh))
    for ob, mesh in replacements:
        previous = ob.data
        name = previous.name
        ob.data = mesh
        if not previous.users:
            bpy.data.meshes.remove(previous)
            mesh.name = name
    stats['objects'] = len(replacements)
    ground.data[marker] = True
    return stats
