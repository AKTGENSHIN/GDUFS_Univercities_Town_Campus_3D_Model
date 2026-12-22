# 校园配置原型。几何使用 Blender 东、北、上坐标和米制尺寸。
def make_street_furniture():
    import math as m
    from mathutils import Matrix, Vector
    pi=m.pi
    catalog={k:[] for k in ('car','lamp','high','cycle','bench','garden','lakeside')}
    def material(n,h,r=.55,metal=.15):
        return mat('街景 · '+n,h,r,metal)
    tire=material('橡胶','#222629',.87,0)
    dark=material('消光炭黑','#343b41',.57,.36)
    silver=material('拉丝铝','#ccd2ce',.3,.69)
    white=material('喷塑白钢','#e3e1da',.46,.24)
    alloy=material('钢构','#889497',.4,.66)
    ivory=material('灯罩玻璃','#fff4d2',.27,.09)
    glass=material('深色车窗','#2b404c',.14,.36)
    red=material('红色尾灯','#b52020',.19,.21)
    yellow=material('反光黄','#ffad25',.24,.18)
    wood=material('木质座板','#a56a3d',.71,.04)
    plate=material('车牌蓝','#125088',.36,.23)
    def start(n):begin('公共设施｜道路与广场',n)
    def keep(k):
        obj=flush()
        old=obj.data
        name=old.name
        mesh=old.copy()
        mesh.transform(Matrix.Translation(obj.location))
        bpy.data.objects.remove(obj,do_unlink=True)
        if old.users==0:bpy.data.meshes.remove(old)
        mesh.name=name
        mesh.update()
        assert 0<len(mesh.polygons)<5000,(k,len(mesh.polygons))
        catalog[k].append(mesh)
    def pt(p):
        x,y,z=p
        return 800+x/.552253,1600-y/.54912,z
    def rod(p,q,r,c,n=10):
        beam(pt(p),pt(q),r/.55,c,n)
    def slab(x,y,z,w,d,h,c):
        box(*pt((x,y,z)),w/.552253,d/.54912,h,c)
    def loft(rows,col,closed=False):
        n=len(rows[0])
        q=len(rows)
        ff=[]
        for j in range(q if closed else q-1):
            u=j*n;v=(j+1)%q*n
            for i in range(n):
                l=(i+1)%n
                ff.append((u+i,u+l,v+l,v+i))
        if not closed:ff.extend([tuple(reversed(range(n))),tuple(range((q-1)*n,q*n))])
        emit([p for row in rows for p in row],ff,col)
    def lathe(x,y,rs,c,n=16):
        loft([[(x+r*m.cos(i*2*pi/n),y+r*m.sin(i*2*pi/n),z) for i in range(n)] for z,r in rs],c)
    def wheel(x,y,z,R,r,c,n=24,k=7):
        rows=[]
        for i in range(n):
            a=2*pi*i/n
            row=[]
            for j in range(k):
                b=2*pi*j/k
                u=R+r*m.cos(b)
                row.append((x+u*m.cos(a),y+r*m.sin(b),z+u*m.sin(a)))
            rows.append(row)
        loft(rows,c,True)
    def oval(x,y,z,w,d,h,c):
        loft([[(x+w*m.cos(i*pi/8)*r,y+d*m.sin(i*pi/8)*r,z+v*h) for i in range(16)]
              for v,r in [(0,.62),(.16,.94),(.48,1),(.85,.84),(1,.54)]],c)
    # Family sedans and compact crossovers. Local X is forward.
    for idx,(colorcode,long,h,tail) in enumerate([
        ('#eeeeea',4.68,1.48,-1.88),('#bdc5c9',4.45,1.53,-1.81),
        ('#344452',4.64,1.65,-2.05),('#e2e1da',4.24,1.56,-1.94),
        ('#8b979f',4.84,1.57,-1.92),('#4a494c',4.32,1.42,-1.70)]):
        start('校园私家车 · '+str(idx+1))
        body=material('车漆 '+str(idx+1),colorcode,.24,.31)
        a=long/2
        w=.925 if h>=1.57 else .892
        belt=.98+.34*(h-1.45)
        def section(x,r,b,t):
            return [(x,-r+.115,b),(x,r-.115,b),(x,r-.02,b+.084),(x,r,b+.25),
                    (x,r,t-.113),(x,r-.051,t-.041),(x,r-.16,t),(x,0,t+.03),
                    (x,-r+.16,t),(x,-r+.051,t-.041),(x,-r,t-.113),(x,-r,b+.25),(x,-r+.02,b+.084)]
        loft([section(*item) for item in [
            (-a,.735,.29,belt-.12),(-a+.105,w-.09,.23,belt-.04),
            (-a+.28,w-.03,.23,belt),(-a+.65,w,.225,belt+.016),
            (0,w-.015,.208,belt-.016),(a-.74,w,.219,belt-.035),
            (a-.35,w-.026,.23,belt-.113),(a-.092,w-.113,.253,belt-.18),
            (a,w-.23,.318,belt-.26)]],body)
        topback=tail+(.39 if idx in (2,3) else .76)
        topfront=.31
        bottomfront=1.14
        windowrows=[(tail,.762,belt-.068),(topback,.672,h-.063),(topback+.178,.672,h-.018),
                    (.07,.672,h),(.31,.67,h-.035),(bottomfront,.783,belt-.058)]
        def cabin(x,r,t):
            return [(x,-w+.046,belt-.13),(x,w-.046,belt-.13),
                    (x,r,t-.028),(x,r-.08,t),(x,0,t+.017),(x,-r+.08,t),(x,-r,t-.028)]
        loft([cabin(*row) for row in windowrows],glass)
        loft([[(x,-.69,t-.061),(x,.69,t-.061),(x,.618,t+.009),
               (x,0,t+.041),(x,-.618,t+.009)] for x,r,t in windowrows[1:5]],body)
        slab(0,0,.175,long*.79,1.55,.145,dark)
        for sign in (-1,1):
            points=[(x,sign*r,t-.027) for x,r,t in windowrows]
            for j in range(len(points)-1):
                rod(points[j],points[j+1],.049 if j in (0,4) else .024,body,8)
            rod((-.35,.696*sign,h-.018),(-.28,(w-.061)*sign,belt-.06),.041,dark)
            rod((tail+.015,(w-.05)*sign,belt-.051),(1.09,(w-.051)*sign,belt-.058),.013,silver)
            for x in (tail+.34,-.28,1.05):
                rod((x,(w-.011)*sign,belt-.061),(x,(w-.011)*sign,.358),.006,dark,6)
            for x in (-1.16,-.102):slab(x,sign*(w-.01),belt-.152,.17,.031,.03,silver)
            rod((.75,.775*sign,belt),(.72,.98*sign,belt+.072),.031,dark)
            oval(.715,.977*sign,belt+.04,.091,.118,.088,body)
            slab(0,(w-.02)*sign,.276,2.21,.046,.053,dark)
            for x in (-a+.88,a-.872):
                y=sign*(w-.05)
                # Slightly proud sidewall, silver split-spoke alloy and hub.
                wheel(x,y,.327,.258,.069,tire,24,8)
                rod((x,y-sign*.053,.327),(x,y+sign*.056,.327),.214,dark,24)
                wheel(x,y+sign*.061,.327,.189,.013,silver,24,6)
                rod((x,y,.327),(x,y+sign*.076,.327),.059,silver)
                for j in range(7):
                    ang=j*2*pi/7
                    rod((x,y+.069*sign,.327),(x+.191*m.cos(ang),y+.068*sign,.327+.191*m.sin(ang)),.014,silver,6)
            rod((a+.008,.413*sign,.617),(a-.121,.755*sign,.712),.056,ivory)
            rod((-a-.003,.399*sign,.695),(-a+.028,.764*sign,.697),.063,red)
            slab(-a+.004,.676*sign,.644,.046,.149,.03,yellow)
        slab(a-.013,0,.396,.052,1.13,.158,dark)
        for j in range(3):slab(a+.019,0,.422+.042*j,.016,1.01,.008,alloy)
        for s in (-1,1):slab(s*(a+.027),0,.487,.021,.442,.128,plate if idx not in (1,3) else '#70bc8e')
        keep('car')

    def pole(h,r=.084):
        lathe(0,0,[(0,.22),(.047,.22),(.08,.16),(.35,.144),(.47,r+.01),(h,r*.53)],white)
        for j in [-1,1]:
            for k in [-1,1]:rod((j*.12,k*.12,.045),(j*.12,k*.12,.083),.018,alloy,6)
        for z in (.35,.43):lathe(0,0,[(z,.146),(z+.037,.146)],alloy)
    start('校道路灯 · 弯臂')
    pole(6.62)
    arm=[(0,0,6.6),(.085,0,6.92),(.28,0,7.12),(.75,0,7.29),(1.84,0,7.495)]
    for a,b in zip(arm,arm[1:]):rod(a,b,.052,white)
    rod((.014,0,6.64),(.9,0,7.31),.028,alloy)
    oval(1.98,0,7.42,.502,.215,.141,alloy)
    oval(2.06,0,7.357,.333,.152,.09,ivory)
    keep('lamp')

    start('正门广场 · 高杆灯')
    pole(14.77,.126)
    lathe(0,0,[(14.43,.155),(14.58,.205),(14.78,.204),(14.945,.12)],alloy)
    for i in range(6):
        a=i*pi/3
        x,y=m.cos(a),m.sin(a)
        rod((.1*x,.1*y,14.587),(.912*x,.912*y,14.77),.05,white)
        rod((0,0,14.04),(.59*x,.59*y,14.69),.032,alloy)
        oval(.951*x,.951*y,14.68,.274,.274,.215,white)
        oval(.951*x,.951*y,14.61,.213,.213,.112,ivory)
    keep('high')

    start('庭院灯 · 乳白灯罩')
    pole(3.04,.074)
    lathe(0,0,[(2.91,.078),(3.03,.16),(3.07,.18)],alloy)
    lathe(0,0,[(3.065,.158),(3.405,.214),(3.45,.196)],ivory)
    lathe(0,0,[(3.45,.299),(3.483,.297),(3.58,.066),(3.626,.033)],dark)
    for i in range(4):
        u,v=m.cos(i*pi/2),m.sin(i*pi/2)
        rod((u*.172,v*.172,3.057),(u*.229,v*.229,3.45),.012,alloy,6)
    keep('garden')

    # I03 湖边草坡可见的蓝杆庭院灯，玻璃罩向上放宽，横向压条单独建模。
    start('湖岸灯 · 蓝色锥杆')
    blue=material('湖岸灯杆','#35758a',.39,.32)
    lathe(0,0,[(0,.131),(.11,.131),(.18,.089),(2.52,.068),(2.65,.10)],blue)
    lathe(0,0,[(2.65,.093),(3.44,.237)],ivory)
    for i in range(6):
        a=i*pi/3
        rod((.098*m.cos(a),.098*m.sin(a),2.64),(.24*m.cos(a),.24*m.sin(a),3.44),.012,blue,6)
    for i in range(4):
        z=2.69+.21*i;r=.115+.038*i
        lathe(0,0,[(z,r),(z+.036,r)],blue)
    lathe(0,0,[(3.433,.261),(3.475,.26),(3.54,.059)],blue)
    keep('lakeside')

    start('校道休息椅 · 实木板条')
    for j in range(5):
        slab(0,(j-2)*.096,.418,1.892,.086,.044,wood)
    for j in range(4):
        slab(0,.23+j*.022,.548+j*.094,1.892,.041,.08,wood)
    for s in [-1,1]:
        x=s*.733
        for v in [-1,1]:
            slab(x,v*.192,.003,.109,.14,.026,dark)
            rod((x,v*.192,.026),(x,v*.151,.404),.038,dark)
        slab(x,0,.363,.08,.47,.054,alloy)
        rod((x,.205,.382),(x,.332,.887),.034,alloy)
        rod((x,-.163,.423),(x,-.134,.621),.02,alloy)
        rod((x,-.134,.621),(x,.276,.624),.023,alloy)
        slab(x,.027,.62,.076,.368,.026,wood)
        for i in range(4):
            rod((x,.21+i*.022,.589+i*.094),(x,.20+i*.022,.589+i*.094),.008,silver)
    rod((-.72,0,.355),(.72,0,.355),.026,alloy)
    keep('bench')

    for idx,col in enumerate(['#dbb427','#259cb3','#d5652a']):
        start('共享自行车 · '+str(idx+1))
        c=material('自行车漆 '+str(idx+1),col,.34,.34)
        for x in (-.536,.557):
            wheel(x,0,.333,.309,.024,tire,30,8)
            wheel(x,0,.333,.283,.019,alloy,28,6)
            for s in (-1,1):
                rod((x,0,.333),(x,s*.076,.333),.032,silver)
                for i in range(9):
                    a=2*pi*i/9+s*.176
                    rod((x,s*.043,.333),(x+.279*m.cos(a),0,.333+.279*m.sin(a)),.0031,silver,5)
                if x<0:
                    rod((x,s*.064,.333),(-.108,s*.018,.8),.014,c)
                    rod((x,s*.064,.333),(-.011,s*.024,.275),.017,c)
                else:
                    rod((x,s*.065,.333),(.451,s*.047,.743),.018,c)
            for i in range(10):
                a=.44+i*.23
                rod((x+.359*m.cos(a),0,.333+.359*m.sin(a)),
                    (x+.359*m.cos(a+.23),0,.333+.359*m.sin(a+.23)),.024,dark,7)
        rod((-.011,0,.275),(-.126,0,.83),.029,c)
        rod((-.005,0,.275),(.46,0,.69),.029,c)
        rod((-.073,0,.594 if idx==1 else .492),(.437,0,.806),.021,c)
        rod((-.124,0,.813),(-.15,0,.93),.017,alloy)
        oval(-.127,0,.908,.136,.084,.066,dark)
        rod((.46,0,.68),(.399,0,.98),.026,c)
        rod((.399,0,.98),(.337,0,1.097),.021,alloy)
        rod((.338,-.241,1.095),(.338,.241,1.095),.017,alloy)
        for s in (-1,1):
            rod((.338,.195*s,1.095),(.291,s*.31,1.092),.022,dark)
            rod((-.011,s*.064,.275),(-.111*s,s*.064,.275+.115*s),.011,alloy)
            slab(-.111*s,s*.117,.263+.115*s,.073,.111,.024,dark)
        rod((-.011,-.035,.275),(-.011,.035,.275),.094,c,16)
        rod((-.54,-.023,.32),(-.039,-.023,.29),.023,dark)
        rod((-.264,-.04,.318),(-.389,-.158,.008),.01,dark)
        # Wire basket and rear reflector.
        slab(.636,0,.82,.261,.341,.022,dark)
        for s in (-1,1):
            for t in (-1,1):
                rod((.636+s*.127,t*.164,.829),(.636+s*.147,t*.18,1.016),.007,dark)
            for i in range(3):
                z=.886+.064*i
                slab(.636,s*.179,z,.296,.009,.011,dark)
                slab(.636+s*.147,0,z,.01,.352,.011,dark)
        slab(-.754,0,.594,.033,.087,.047,red)
        keep('cycle')
    return catalog
furniture=make_street_furniture()

