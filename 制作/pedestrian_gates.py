"""生活区侧门开闸状态。门线坐标为米，+Y 向街道，石材顶面标高 0.044。

外形借鉴校方 B02 翻新门岗照片，设备规格参照 GWXJ2025-04 东南门单机芯摆闸。
并非 3、4 号门实测设备。
"""


def pedestrian_gate(cx, side, B, R, O, F, P):
    from math import cos, sin, pi

    steel = mat('摆闸 · 拉丝银钢', '#becad0', .33, .68, .04)
    edge = mat('摆闸 · 亮钢折边', '#e1e8eb', .21, .75)
    dark = mat('摆闸 · 石墨压铸件', '#33404a', .38, .48)
    glass = mat('摆闸 · 黑玻璃', '#12232e', .19, .29)
    blade = mat('摆闸 · 水青透明亚克力', '#82bec9', .19)
    screen = mat('摆闸 · 识别屏', '#16516c', .31)
    light = mat('摆闸 · 通行绿灯', '#3cffb6', .23)
    white = mat('摆闸 · 白色丝印', '#e9f7ff', .34)
    label = mat('摆闸 · 防夹蓝贴', '#12559e', .46)
    cyan = mat('摆闸 · 湖蓝面贴', '#079dd0', .45)
    # 仅使用本模块专属材质。保留实色模式下可辨的青色轮廓。
    bs = mats[blade].node_tree.nodes.get('Principled BSDF')
    bs.inputs['Alpha'].default_value = .27
    bs = mats[light].node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value = color('#35ffb0')
    bs.inputs['Emission Strength'].default_value = 1.6

    def rim(w, h, r):
        """从右上角逆时针一圈，每个圆角三段。"""
        return [(i*(w/2-r)+r*cos((3*k+n)*pi/6),
                 j*(h/2-r)+r*sin((3*k+n)*pi/6))
                for k, (i, j) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))
                for n in range(4)]

    def band(bottom, top, material):
        # A01 的平面纵轴与 Blender 相反，外侧按反向环序成面。
        for j in range(len(top)):
            F([bottom[j], bottom[j-1], top[j-1], top[j]], material)

    def panel(x, y, z, facing, tilt=0):
        """返回沿屏幕局部坐标绘制圆角面板、图标和光学镜片的工具。"""
        sn, cs = sin(tilt), cos(tilt)

        def pt(u, v, d):
            return (x+facing*u, y+facing*(cs*d-sn*v), z+cs*v+sn*d)

        def plate(u, v, w, h, r, back, front, material):
            outline = rim(w, h, r)
            a, b = [[pt(u+i, v+j, d) for i, j in outline] for d in (back, front)]
            F(a[::-1], material)
            # 面板在 XZ 平面，正面绕序与机箱顶面相反。
            band(b, a, material)
            F(b, material)
        return pt, plate

    def terminal(x, sign):
        y = sign*.297
        O(x, y, 1.051, .066, .021, dark, 16)
        O(x, y, 1.072, .049, .024, edge)
        O(x, y, 1.096, .031, .257, steel)
        R((x-.052, y, 1.34), (x+.052, y, 1.34), .036, dark, 12)
        pt, plate = panel(x, y+sign*.045, 1.408, sign, .185)
        plate(0, 0, .176, .286, .022, -.053, 0, dark)
        plate(0, 0, .177, .287, .023, -.012, .004, edge)
        plate(0, 0, .168, .277, .019, .002, .011, glass)
        # 128 × 188 mm 竖屏。双镜头、补光条和屏幕中的取景框。
        plate(0, -.006, .128, .188, .009, .009, .015, screen)
        for s in (-1, 1):
            R(pt(s*.021, .111, .01), pt(s*.021, .111, .017), .012, steel, 12)
            R(pt(s*.021, .111, .016), pt(s*.021, .111, .021), .009, glass, 12)
            plate(s*.073, 0, .006, .111, .002, .01, .015, white)
            for t in (-1, 1):
                F([pt(s*u, t*v, .018) for u, v in
                   ((.024, .055), (.047, .055), (.047, .029), (.042, .029),
                    (.042, .05), (.024, .05))][::-s*t], white)
        R(pt(0, .014, .014), pt(0, .014, .02), .02, white, 16)
        F([pt(u, v, .019) for u, v in ((-.032, -.036), (.032, -.036),
           (.026, -.021), (.012, -.014), (-.012, -.014), (-.026, -.021))], white)
        plate(0, -.074, .058, .007, .003, .014, .019, light)
        plate(0, -.119, .073, .021, .005, .01, .015, dark)

    def wing(s):
        # 两扇向校内收回，警示贴及固定夹板最内侧距通道中心 495 mm。
        x = cx+s*.526
        O(x, .042, .191, .025, .662, steel)
        for z in (.218, .738):
            O(x, .042, z, .031, .068, dark)
            B(cx+s*.552, .042, z+.008, .079, .086, .05, steel)
            B(cx+s*.514, -.026, z+.014, .034, .166, .041, edge)
            R((cx+s*.504, -.08, z+.034), (cx+s*.495, -.08, z+.034), .01, dark)
        yz = [(.026, .204), (.026, .826), (-.416, .826), (-.46, .782),
              (-.46, .248), (-.416, .204)]
        a, b = [[(cx+s*d, y, z) for y, z in yz[::s]] for d in (.499, .513)]
        F(a, blade)
        F(b[::-1], blade)
        band(a, b, blade)
        B(cx+s*.506, -.26, .471, .018, .225, .236, label)
        for d, sign in ((.495, s), (.517, -s)):
            for k in (-1, 1):
                q = [(-.26+k*u, z) for u, z in ((.016, .588), (.077, .536),
                     (.077, .561), (.046, .588), (.077, .616), (.077, .641))]
                F([(cx+s*d, v, z) for v, z in q[::sign*k]], white)

    for s in (side, -side):
        x = cx+s*.689
        # 门外看右手刷入，门内看右手刷出。机身两端均设置可见方向灯。
        P([(x+i, j) for i, j in rim(.238, 1.472, .047)], .044, .092, dark)
        # B02 的中空机身由前后支柱托起，侧窗内有窄支撑固定摆臂。
        B(x, 0, .369, .224, .9, .022, edge)
        B(x, 0, .388, .015, .913, .454, blade)
        B(x, .042, .39, .222, .062, .455, steel)
        for t in (-1, 1):
            P([(x+i, t*.581+j) for i, j in rim(.225, .284, .045)], .37, .47, steel)
            B(x, t*.443, .383, .207, .026, .46, dark)
        last = None
        for z, w, d, r, material in (
                (.133, .209, 1.417, .038, dark),
                (.155, .226, 1.447, .045, edge),
                (.37, .226, 1.447, .045, steel),
                (.84, .226, 1.447, .045, None),
                (.862, .228, 1.452, .046, edge),
                (.932, .228, 1.452, .046, glass),
                (.947, .243, 1.527, .062, steel),
                (.997, .248, 1.55, .065, edge),
                (1.038, .248, 1.55, .065, dark),
                (1.055, .222, 1.522, .054, glass)):
            ring = [(x+i, j, z) for i, j in rim(w, d, r)]
            if material is None:
                F(last[::-1], steel)
                F(ring, steel)
            elif last is not None:
                band(last, ring, material)
            last = ring
        F(last[::-1], glass)
        for t in (-1, 1):
            pt, plate = panel(x, t*.723, .794, t)
            plate(0, -.337, .126, .49, .014, -.005, .009, cyan)
            for k in range(3):
                plate(0, -.225-k*.07, .044, .044, .011, .007, .013, white)
                plate(0, -.225-k*.07, .024, .024, .006, .01, .016, cyan)
            R(pt(0, 0, -.006), pt(0, 0, .011), .076, edge, 20)
            R(pt(0, 0, .009), pt(0, 0, .018), .068, glass, 20)
            F([pt(u, v, .022) for u, v in ((-.011, -.056), (.011, -.056),
               (.011, .019), (.039, -.006), (.039, .023), (0, .062),
               (-.039, .023), (-.039, -.006), (-.011, .019))], light)
            B(x, t*.779, 1.004, .107, .012, .025, light)
            # 读卡区和由内而外扩展的非接触波纹。
            P([(x+i, t*.568+j) for i, j in rim(.151, .196, .021)], 1.053, .008, dark)
            B(x, t*.639, 1.061, .085, .011, .005, light)
            for r in (.021, .035, .049):
                # 圆弧共用左侧圆心。
                curve = [(x-.023+r*cos(k*.26), t*(.549+r*sin(k*.26)), 1.066)
                         for k in range(-3, 4)]
                for a, b in zip(curve, curve[1:]):
                    R(a, b, .0034, white)
            # 内侧六对前置、六对后置红外光窗。
            for j in range(6):
                y = t*(.103+.105*j)
                R((x-s*.113, y, .897), (x-s*.12, y, .897), .017, steel, 10)
                R((x-s*.119, y, .897), (x-s*.124, y, .897), .012, glass, 10)
            # 向外的检修盖板拼缝、紧固件和散热槽。
            B(x+s*.113, t*.516, .181, .006, .007, .634, dark)
            for z in (.212, .79):
                R((x+s*.112, t*.552, z), (x+s*.119, t*.552, z), .009, dark)
            for k in range(5):
                B(x+s*.114, t*.325, .213+.025*k, .006, .192, .009, dark)
        wing(s)
        terminal(x, s)
