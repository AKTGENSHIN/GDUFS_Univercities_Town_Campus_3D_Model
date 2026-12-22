# 宿舍立面有些窗线距承托墙不足 5 mm。按原生成构件的材质和尺寸识别，
# 保持楼体轮廓不变，将装饰面沿局部外法线分层。适用于首版和脚本重建的网格。
def fix_dorm_surfaces():
    import bpy
    import numpy as np
    from collections import Counter

    counts = Counter()
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH' or obj.data.get('gdufs_dorm_relief_v1'):
            continue
        dorm = obj.name.startswith(('北苑 ', '南苑 ')) and '栋' in obj.name
        apartment = obj.name.startswith(('师苑公寓', '友苑 · ', 'C15 公寓'))
        if not (dorm or apartment):
            continue
        m = obj.data
        if m.users != 1 or m.shape_keys or obj.mode != 'OBJECT':
            continue
        slots = {s.name.removeprefix('生活区 · '): i for i, s in enumerate(m.materials) if s}
        if '阳台深窗' not in slots:
            continue

        def read(seq, key, width=1, kind=np.int32):
            values = np.empty(len(seq)*width, dtype=kind)
            seq.foreach_get(key, values)
            return values if width == 1 else values.reshape(-1,width)

        co = read(m.vertices, 'co', 3, 'f')
        normals = read(m.polygons, 'normal', 3, 'f')
        mat = read(m.polygons, 'material_index')
        loop = read(m.loops, 'vertex_index')
        starts = read(m.polygons, 'loop_start')
        ids = np.flatnonzero(np.diff(np.r_[starts,len(loop)]) == 4)
        corners = loop[starts[ids,None] + np.arange(4)]
        # 单独的面片有四个各自只用一次的顶点，实体的外表面不满足此条件。
        single = (np.bincount(loop, minlength=len(co))[corners] == 1).all(axis=1)
        delta = np.ptp(co[corners],axis=1)
        panel = single & (np.abs(normals[ids,2]) < .0001)
        height = delta[:,2]
        mid = mat[ids]
        offset = np.zeros(len(ids))
        def lift(materials, h, millimetres):
            valid = np.isin(mid, [slots.get(n,-1) for n in materials])
            offset[panel & valid & (np.abs(height-h)<.0001)] = millimetres/1000

        panes = ('阳台深窗', '阳台背墙', '浮法玻璃', '反光玻璃')
        lift(('机箱格栅',), .45, 22)
        lift(('浅灰马赛克',), .031, 46)
        if dorm:
            # 中央小窗、上下饰板和竖梃。外墙面到玻璃约 4 cm。
            lift(('阳台深窗',), .68, 35)
            lift(('浅灰檐边',), .64, 65)
            lift(('浅色挑檐',), .06, 85)
            lift(('暖白瓷砖',), .23, 35)
            lift(('阳台深窗',), 1.21, 32)
            # 旧的阳台深窗在主体外墙内 16.5 mm。一起前移窗芯、窗梃与压条。
            lift(panes, 2.34, 59)
            lift(('夹层与雨棚',), 2.32, 80)
            lift(('白色栏杆',), .06, 96)
            lift(panes, 2.21, 32)
            lift(('浅灰马赛克',), 2.21, 56)
            lift(panes, 1.79, 17)
            lift(('浅灰马赛克',), 1.79, 24)
            lift(('白色栏杆',), .57, 26)
            lift(('白色栏杆',), 1.01, 115)
        else:
            lift(panes, 1.98, 32)
            lift(('铝框',), 2.03, 58)
            lift(('白色栏杆',), .069, 79)
            lift(('暖白瓷砖',), .4, 31)

        idx = np.flatnonzero(offset > 0)
        if not len(idx):
            continue
        co[corners[idx]] += (normals[ids[idx]] * offset[idx,None])[:,None,:]
        counts['panels'] += len(idx)
        if dorm:
            # 水平护栏是独立长方体。按长宽和高度识别，连同端面一起移动，
            # 用两侧楼体的中线判断向外方向，避免沿长轴移动。
            def material(name):
                return mid == slots.get(name,-1)
            def near(values, value):
                return np.abs(values-value)<.00012
            u,v = delta[:,0],delta[:,1]
            xy = co[corners,:2].mean(axis=1)
            top = normals[ids,2] > .99999
            backbone = top & material('浅灰马赛克') & near(v,12.44*.54912) & (u>12)
            bridge = top & (material('陶土色面砖') | material('暖红面砖')) & near(u,11.15*.552253) & (v>10)
            longrail = material('白色栏杆') & (u>10) & near(v,.102*.54912)
            shortrail = material('栏杆铝合金') & (v>10) & near(u,.11*.552253)
            for axis,base,rail,distance in [(1,backbone,longrail,.115),(0,bridge,shortrail,.026)]:
                anchor = xy[base,axis]
                keep = rail & (np.abs(normals[ids,2])>.99999)
                if not len(anchor) or not keep.any():
                    continue
                dif = xy[keep,axis,None] - anchor[None,:]
                dv = dif[np.arange(len(dif)),np.argmin(np.abs(dif),axis=1)]
                # 只移动能验证与原生成轴线吻合的栏杆。
                expected = 8.075*.54912 if axis == 1 else 7.76*.552253
                which = np.abs(np.abs(dv)-expected)<.0002
                vi = corners[keep][which]
                co[vi,axis] += np.sign(dv[which,None])*distance
                counts['rails'] += len(vi)//2
            # 山墙端廊竖杆与蓝色横栏的表面原本只差 1.7 mm。
            # 保持杆件厚度，把竖杆移到横栏外侧，留出约 2 cm 的交接宽度。
            ends = material('白色栏杆') & near(u,.14*.552253) & near(v,.09*.54912)
            ends &= np.abs(normals[ids,2])>.99999
            if ends.any() and backbone.any():
                sign = np.sign(xy[ends,0]-np.mean(xy[backbone,0]))
                co[corners[ends],0] += sign[:,None]*.020
                counts['end_posts'] += len(sign)//2
            # 宿舍院落纵向踏步和横铺陶砖原顶面均为 113 mm，保留砖面，
            # 给踏步增加 22 mm 厚的压边，底面及两侧轮廓不动。
            landing = top & material('花岗石踏步') & near(u,3.6*.552253)
            landing &= (v>18) & near(co[corners[:,0],2],.113)
            co[corners[landing],2] += .022
            counts['landings'] += int(landing.sum())
        m.vertices.foreach_set('co',co.ravel())
        m.update()
        m['gdufs_dorm_relief_v1'] = True
        counts['objects'] += 1
    return dict(counts)
