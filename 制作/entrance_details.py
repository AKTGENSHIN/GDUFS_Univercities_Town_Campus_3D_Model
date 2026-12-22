"""在 landmarks 之后执行。坐标沿用图书馆和校名石的局部框架。
分格与铭牌据 C01、C02、B01、B06，南广场铺装及树池以 H04、H08 为准。
"""


def entrance_details():
    t = origin.sub(-184, -51, -pi/2)
    u = origin.sub(291, 0, -pi/2)
    rng = random.Random(284)
    silver = mat('图书馆 · 银灰铝板', '#cad0cc', .39, .34)
    frame = mat('图书馆 · 门厅框料', '#40515b', .4, .45)
    sky = mat('图书馆 · 乳蓝玻璃背板', '#8da5ae', .31, .19)
    dark = mat('图书馆 · 窗带阴影', '#263c47', .36, .15)
    reveal = mat('图书馆 · 石材嵌缝', '#884d42', .8)
    begin(zn, '图书馆 | 凹口门框、石材分格和横向窗带')
    # B06 可见正面红色门框左上反折形成水平凹口。右侧竖排校训在石板外侧。
    def stone(left, right, bottom, top, y, cols, rows):
        w = (right-left)/cols
        h = (top-bottom)/rows
        t.b((left+right)/2, y-.095, bottom, right-left, .12, top-bottom, champ)
        for i in range(1, cols):
            t.b(left+i*w, y-.025, bottom, .039, .034, top-bottom, reveal)
        for j in range(1, rows):
            t.b((left+right)/2, y, bottom+j*h, right-left, .036, .018, reveal)

    # 将面板立在原有承重结构外，避开原有分缝与校训字背。
    for x, w in ((-88.9, 23.8), (58.95, 79.7)):
        t.b(x, 5.05, .045, w, 2.58, .724, chalkstone)
    t.b(-91.8, 3.37, 1.45, 10.8, 5.87, 22.54, champ)
    t.b(-70.2, 3.59, 1.45, 3.18, 5.52, 18.99, champ)
    stone(-97.2, -68.61, 1.46, 20.44, 6.43, 9, 22)
    stone(-97.2, -86.5, 20.44, 21.91, 6.43, 3, 2)
    t.b(-77.58, 6.318, 20.45, 17.84, .052, 1.46, dark)
    t.b(-49.2, 3.24, 21.91, 96, 6.08, .6, champ)
    stone(-97.2, -1.2, 21.91, 24.04, 6.43, 32, 3)
    stone(-15.3, -.3, 1.46, 21.91, 6.392, 5, 23)
    for x in range(-82, 95, 16):
        t.b(x, 2.48, 24.06, .86, 2.31, 4.33, silver)
    for y in (1.52, 1.66):
        t.b(-32, y, 26.48, 131, .11, .109, frame)
    # 与幕墙柱距对齐，三跨中每跨有两道深色可开启窗及浅色楼板带。
    for x in (-58, -42, -26):
        for z in (9.15, 13.39, 17.63):
            t.b(x, 1.52, z, 15.82, .26, .95, sky)
            t.b(x, 1.69, z+.96, 15.75, .13, .11, silver)
            for dx in (-5.12, 5.12):
                t.b(x+dx, 1.55, z+1.22, 2.62, .28, 1.21, frame)
                t.b(x+dx, 1.725, z+1.31, 2.31, .106, 1.04, dark)
                t.b(x+dx, 1.823, z+1.33, .112, .106, 1.03, alum)
                t.b(x+dx, 1.902, z+1.32, 2.47, .156, .069, silver)
        for dx in (-4, 0, 4):
            t.b(x+dx, 1.9, 8.12, .105, .092, 13.72, frame)
    for x in range(1, 76, 4):
        for z in (10.54, 14.77, 19, 23.23):
            t.b(x, 6.344, z, .713, .045, .052, alum)
    for i in range(17):
        x = 3+4*i
        for j in range(3):
            t.b(x, 1.59, 10.3+4.23*j, 3.15, .23, .98, sky)
            t.b(x, 1.56, 11.41+4.23*j, 3.1, .28, .86, dark)

    begin(zn, '图书馆 | 三跨馆名、铝合金门扇和挑檐')
    # 复用原铭文，避免双层字。原图的三字分别在四根圆柱之间。
    def move_sign(previous, body, x, y, z, size):
        obj = bpy.data.objects['铭文 · '+previous]
        obj.data.body = body
        obj.data.size = size
        obj.name = obj.data.name = '图书馆铭文 · '+body
        obj.location = xyz(*t.p3(x, y, z))

    move_sign('图 书 馆', '图', -58, 8.99, 8.48, 2.05)
    move_sign('L I B R A R Y', 'LIBRARY', -42, 4.13, 4.55, .77)
    for x, ch in ((-58, '图'), (-42, '书'), (-26, '馆')):
        if ch != '图':
            t.sign(ch, x, 8.99, 8.48, 2.05, bronze)
        t.b(x, 5.23, 7.36, 13.96, 7.8, .24, silver)
        t.b(x, 9.14, 7.38, 13.92, .13, .092, frame)
        for dx in (-.96, .96):
            t.b(x+dx, 8.79, 7.56, .105, .12, 1.04, bronze)
        for dx in (-6.36, -3.18, 0, 3.18, 6.36):
            t.b(x+dx, 5.18, 7.26, .116, 7.55, .105, frame)
        # 双扇中门，固定侧窗，窄边亮窗与横向防撞条。
        for j in range(6):
            cx = x+(j-2.5)*2.24
            t.b(cx, 3.63, 1.447, 2.21, .098, 2.66, glazing[(j+3)%6])
            t.b(cx, 3.718, 1.48, 2.24, .051, .127, silver)
            t.b(cx, 3.736, 2.54, 2.24, .051, .068, ceiling)
            if j in (2, 3):
                side = 1 if j == 2 else -1
                for z in (2.22, 2.98):
                    t.b(cx+side*.8, 3.87, z, .09, .37, .043, silver)
                t.c(cx+side*.8, 4.02, 2.15, .05, .95, steel, 8)
        for j in range(7):
            t.b(x+(j-3)*2.24, 3.806, 1.45, .146, .16, 3.96, silver)
        t.b(x, 3.93, 4.11, 13.65, .24, .86, dark if x == -42 else glazing[3])
        t.b(x, 4.08, 4.048, 13.7, .19, .074, silver)
        t.b(x, 4.08, 4.987, 13.7, .19, .076, silver)
    # 薄檐下反折板和左端屋顶圆形金属围护。
    for j in range(43):
        t.b(-107.1+5.1*j, 8.79, 28.34, 5.04, .16, .66, steel)
    for j in range(36):
        a = 2*pi*j/36
        x, y = -72+9.8*cos(a), -12+9.8*sin(a)
        t.c(x, y, 29.24, .079, 3.27, steel, 8)
        b = a+2*pi/36
        for z in (29.48, 30.92, 32.49):
            beam(t.p3(x, y, z), t.p3(-72+9.8*cos(b), -12+9.8*sin(b), z), .083, steel)
    t.c(-72, -12, 29.23, .136, 10.28, steel)

    begin('入口与广场', '正门 | 八方校名石凿面和花圃围边')
    # B01、B06 的浮雕面不同于下部平滑基座。用微起伏三角面压出不规则凿痕。
    rough = mat('校名石 · 赤红劈裂面', '#b86551', .89, .015, .31)
    # B01 英文校名接近整条基座宽度，保留原字高。
    caption = bpy.data.objects['铭文 · GUANGDONG   UNIVERSITY   OF   FOREIGN   STUDIES']
    caption.scale.x = 1.345
    for i in range(8):
        center = (i-3.5)*5.2
        nx, nz = 39, 36
        points, facets = [], []
        for j in range(nz+1):
            for k in range(nx+1):
                border = k in (0, nx) or j in (0, nz)
                dx, dz = (0, 0) if border else (rng.uniform(-.27, .27), rng.uniform(-.27, .27))
                x = center+4.867*((k+dx)/nx-.5)
                z = 1.217+2.526*(j+dz)/nz
                y = 1.996 if border else rng.uniform(2.002, 2.045)
                points.append(xyz(*u.p3(x, y, z)))
                if j and k:
                    q = len(points)-1
                    a, b, c = q-nx-2, q-nx-1, q-1
                    facets.extend([(a, b, q), (a, q, c)] if rng.random() < .5 else [(a, b, c), (b, q, c)])
        # 倒边收至石材内部，防止斜视时看到浮在基座外的凿面。
        stride = nx+1
        perimeter = ([k for k in range(nx)] + [j*stride+nx for j in range(nz)] +
                     [nz*stride+k for k in range(nx, 0, -1)] + [j*stride for j in range(nz, 0, -1)])
        offset = len(points)
        for j, index in enumerate(perimeter):
            x = center+4.88*((index%stride)/nx-.5)
            z = 1.211+2.538*((index//stride)/nz)
            points.append(xyz(*u.p3(x, 1.961, z)))
            k = (j+1)%len(perimeter)
            facets.append((perimeter[k], index, offset+j, offset+k))
        emit(points, facets, rough)
    for i in range(-4, 5):
        # 草地前沿的地灯采用朝字墙倾斜的灯杯。
        beam(u.p3(i*5, 6.38, .42), u.p3(i*5, 6.17, .56), .26, alum, 12)
        beam(u.p3(i*5, 6.16, .564), u.p3(i*5, 6.12, .58), .198, ceiling, 12)
    for i in (-24, -9, 9, 24):
        for j in range(27):
            a = 2*pi*j/27
            x, y = i+1.84*cos(a), 4.4+1.35*sin(a)
            u.c(x, y, .472, .086, .128, ceiling, 8)
            u.c(x, y, .601, .061, .033, ceiling, 8)


entrance_details()
