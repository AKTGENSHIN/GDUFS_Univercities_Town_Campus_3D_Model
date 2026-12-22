"""风采园三号门。以单通道全高转闸样本确定构造，表面颜色按现场反馈。

门线局部坐标以米计，正 Y 朝街。两组闸道相向布置，通行侧靠中央车道。
固定梳齿与三翼转臂错开半个齿距，转子以立轴为原点，独立选中后可绕 Z 轴转动。
"""


def full_height_turnstile(cx, side, B, R, O, F, P, begin_rotor):
    from math import pi, sin, cos

    black = mat('转闸 · 黑色粉末涂层', '#202327', .39, .38, .035)
    satin = mat('转闸 · 黑色圆管', '#292d32', .29, .57)
    frame = mat('转闸 · 黑色框边', '#303439', .36, .39, .026)
    cap = mat('转闸 · 圆管端塞', '#111418', .53)
    inset = mat('转闸 · 深色嵌条', '#101317', .48, .16)
    nickel = mat('转闸 · 镀镍轴承及紧固件', '#899198', .24, .78)
    glass = mat('转闸 · 读卡面板', '#09161b', .18, .24)
    green = mat('转闸 · 方向灯', '#45ffa2', .27)
    led = mats[green].node_tree.nodes.get('Principled BSDF')
    led.inputs['Emission Color'].default_value = color('#36ff97')
    led.inputs['Emission Strength'].default_value = 1.65
    white = mat('转闸 · 读卡标识', '#e6eaec', .44)
    axis, pitch, first = .054, .16, .231

    def xx(offset):
        return cx + side*offset

    def cover(width, depth, z, height, bevel, paint):
        u, v = width/2, depth/2
        P([(cx+x,y) for x,y in ((u-bevel,v),(-u+bevel,v),(-u,v-bevel),(-u,-v+bevel),
                                (-u+bevel,-v),(u-bevel,-v),(u,-v+bevel),(u,v-bevel))],
          z,height,paint)

    def front(d, t, y, z, r, length, paint, n=12):
        R((xx(d),t*y,z),(xx(d),t*(y+length),z),r,paint,n)

    def display(t):
        # 方向灯、刷卡无线标志和背光玻璃分别成型。校内外两面都可见。
        cx_led = xx(-.373)
        front(-.373,t,.746,2.234,.068,.012,frame,28)
        front(-.373,t,.757,2.234,.059,.006,glass,28)
        arrow = [(-.01,-.042),(.01,-.042),(.01,.004),(.034,-.016),
                 (.034,.009),(0,.043),(-.034,.009),(-.034,-.016),(-.01,.004)]
        F([(cx_led+t*x,t*.766,2.234+z) for x,z in arrow],green)
        d = .047
        x = xx(d)
        B(x,t*.755,1.044,.139,.057,.294,frame)
        B(x,t*.785,1.056,.127,.021,.268,inset)
        B(x,t*.798,1.068,.113,.009,.241,glass)
        B(x,t*.806,1.274,.078,.006,.009,green)
        for r in (.015,.026,.037):
            points = [(x+t*(r*cos(j*pi/16)-.016),t*.806,1.188+r*sin(j*pi/16)) for j in range(-4,5)]
            for a,b in zip(points,points[1:]):
                R(a,b,.0018,white)
        front(d,t,.802,1.11,.008,.005,green)
        for k in range(3):
            B(x,t*.768,1.36+.016*k,.062,.008,.006,inset)
        # 小型识别屏和防雨檐，避免大面积亮色遮盖黑色栅架。
        B(x,t*.755,1.406,.136,.052,.224,black)
        B(x,t*.787,1.417,.12,.019,.202,glass)
        B(x,t*.798,1.451,.083,.006,.116,'#193041')
        for dx in (-.021,.021):
            front(d+dx,t,.797,1.593,.012,.006,nickel)
            front(d+dx,t,.802,1.593,.009,.005,glass)
        B(x,t*.79,1.625,.159,.131,.015,frame)
        for l in (-1,1):
            B(x+l*.052,t*.798,1.467,.004,.005,.087,white)

    # 顶箱外壳、检修盖、滴水边和底板。主箱距铺地 2.07 米。
    cover(1.467,1.467,2.114,.022,.009,inset)
    cover(1.5,1.5,2.136,.181,.014,black)
    cover(1.489,1.489,2.317,.009,.013,inset)
    cover(1.5,1.5,2.326,.018,.015,frame)
    cover(1.348,1.407,2.344,.009,.02,inset)
    cover(1.338,1.396,2.353,.015,.02,black)
    for direction in (-1,1):
        display(direction)
        for dx in (-.681,.681):
            for z in (2.17,2.283):
                front(dx,direction,.749,z,.006,.006,nickel,6)
            O(xx(dx*.91),direction*.636,2.368,.009,.006,nickel,6)
        for j in range(7):
            B(xx(.437+j*.029),direction*.751,2.207,.011,.004,.056,inset)

    # 侧护栏、半幅背栅与刷卡柱。保留面向车道一半的出入口。
    for s in (-1,1):
        x = xx(s*.714)
        for t in (-1,1):
            B(x,t*.714,.044,.124,.124,.02,frame)
            for u in (-1,1):
                for v in (-1,1):
                    O(x+u*.044,t*.714+v*.044,.064,.008,.01,nickel,6)
            B(x,t*.714,.064,.056,.056,2.05,black)
            B(x,t*.714,.075,.068,.068,.065,frame)
        for z in (.098,1.016,2.045):
            B(x,0,z,.044,1.38,.043,black)
        for j in range(-5,6):
            if s==1 and not j:
                continue
            B(x,.118*j,.128,.03,.03,1.942,black)
        # 将外框缝至原有门柱，固定隔片不穿过转子的扫掠区域。
        for z in (.168,1.027,2.044):
            B(xx(s*.913),0,z,.359,.041,.042,black)
        for d in (.815,.94,1.055):
            B(xx(s*d),0,.209,.023,.024,1.839,black)
    for t in (-1,1):
        B(xx(.047),t*.714,.044,.089,.081,.023,frame)
        B(xx(.047),t*.714,.067,.073,.059,2.047,black)
        for z in (.098,1.016,2.045):
            B(xx(.383),t*.714,z,.61,.043,.043,black)
        for k in range(1,6):
            B(xx(.08+k*.101),t*.714,.132,.028,.028,1.93,black)

    # 固定端在非通行侧。横杆伸入三片转翼的间隙，距轴套保留机械余量。
    B(xx(.715),0,.069,.067,.071,2.045,frame)
    for j in range(11):
        z = first+pitch*(j+.5)
        R((xx(.087),0,z),(xx(.694),0,z),.0185,black,14)
        R((xx(.079),0,z),(xx(.088),0,z),.019,cap,14)
        R((xx(.667),0,z),(xx(.689),0,z),.022,frame,14)
    for z,r,h,metal in ((.044,.119,.023,black),(.067,.086,.026,nickel),
                        (.093,.072,.028,frame),(2.099,.081,.015,nickel)):
        O(cx,0,z,r,h,metal,32)
    for k in range(6):
        a = k*pi/3
        O(cx+.102*cos(a),.102*sin(a),.067,.009,.01,nickel,6)

    begin_rotor()
    O(cx,0,.125,axis,1.97,satin,36)
    for z in (.135,2.041):
        O(cx,0,z,.067,.042,black,32)
        O(cx,0,z+.014,.068,.009,nickel,32)
    # 静止姿态是一翼横过通行面，另外两翼分居梳齿两侧。
    for j in range(12):
        z = first+pitch*j
        O(cx,0,z-.026,.059,.052,black,24)
        for k in range(3):
            a = pi+2*pi*k/3
            def radial(d):
                return (xx(d*cos(a)),d*sin(a),z)
            R(radial(.053),radial(.08),.0235,frame,16)
            R(radial(.077),radial(.655),.019,satin,16)
            R(radial(.651),radial(.66),.0195,black,16)
            R(radial(.66),radial(.665),.018,cap,16)
