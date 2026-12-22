# Secondary gatehouses and southeast inscription boulder. A01 map anchors, B02, B04, A02 and H02 elevations.
def build_gates():
    from math import cos, sin, pi, radians
    from random import Random
    rng=Random(721)
    groupname='校区门户 · 次入口'
    brick=mat('门房 · 赭红面砖','#ab5140',.81,0,.24)
    rose=mat('门房 · 陶红饰面','#bf5d49',.78,0,.16)
    trim=mat('门房 · 象牙白挑檐','#f3efe6',.58,0,.1)
    plaster=mat('门房 · 灰白勒脚','#dddcd4',.72,0,.14)
    stone=mat('门房 · 浅灰铺地','#b8b6af',.91,0,.2)
    gold=mat('次门 · 铜字','#e8ba77',.39,.48,.1)
    steel=mat('次门 · 不锈钢','#bbc3c5',.27,.69,.04)
    iron=mat('次门 · 深灰铁艺','#394045',.42,.45,.06)
    pane=mat('门房 · 反光窗','#4e6b6d',.24,.36,.08)
    light='#fdfbf0'
    def frame(u,v,angle):
        a=radians(angle)
        ca,sa=cos(a),sin(a)
        def p(x,y,z=0):return (u+(x*ca-y*sa)/.552253,v+(x*sa+y*ca)/.54912,z)
        def B(x,y,z,w,d,h,c,da=0):box(*p(x,y,z),w/.552253,d/.54912,h,c,a+da)
        def R(p1,p2,r,c,n=6):beam(p(*p1),p(*p2),r/.55,c,n)
        def O(x,y,z,r,h,c,n=12):cyl(*p(x,y,z),r/.55,h,c,n)
        def F(points,c):face([p(*pp) for pp in points],c)
        def P(points,z,h,c):poly([p(*pp)[:2] for pp in points],z,h,c)
        def T(s,x,y,z,size,c,da=0,font='simhei',scale=1):label(s,p(x,y,z),size,c,a+da,font=font,scale=scale)
        return p,B,R,O,F,P,T

    # Local x runs left to right from the public side. The central lane is kept at the width of the site plan.
    for idx,(name,u,v,ang,pxwidth,side) in enumerate([
            ('教学区西门',617,1774,50,16,-1),('生活区1号门',717,2033,-128,14,1),
            ('生活区2号门',824,2603,-120,14,1),('教学区东南门',1403,2039,-45,18,1)]):
        begin(groupname,name+' · 双岗亭与通廊')
        p,B,R,O,F,P,T=frame(u,v,ang)
        edge=.55*pxwidth/2
        east=idx==3
        finish=rose if east else brick
        sign='教学区东门' if east else name
        passage=4.25 if idx==0 else 3.55
        def window(cx,cy,width,axis,normal,pieces):
            # Box sections are oriented through a local façade frame.
            def W(t,s,z,w,d,h,c):
                B(cx+t if axis==0 else cx+s*normal,cy+s*normal if axis==0 else cy+t,z,
                  w if axis==0 else d,d if axis==0 else w,h,c)
            W(0,.055,1.08,width+.07,.12,1.28,trim)
            W(0,.125,1.145,width-.08,.035,1.145,pane)
            W(0,.1,1.025,width+.19,.24,.065,plaster)
            for k in range(pieces+1):W(-width/2+.04+(width-.08)*k/pieces,.151,1.137,.046,.034,1.167,trim)
            W(0,.153,2.104,width-.04,.032,.033,trim)
        for s in (-1,1):
            main=s==side
            extra=passage if main else 0
            w=3.55 if main else 3.95
            x=s*(edge+extra+w/2)
            roofx=x-s*extra/2
            roofw=w+extra
            B(roofx,0,-.058,roofw+.56,5.15,.18,stone)
            B(x,0,.115,w+.09,4.04,.76,plaster)
            B(x,0,.83,w+.15,4.12,.085,trim)
            B(x,0,.915,w,3.98,2.345,finish)
            # Front masonry and the two return walls.
            for i in range(1,5 if east else 24):
                zz=.92+i*(.45 if east else .095)
                B(x,1.993,zz,w,.012,.013 if east else .007,'#914338')
                B(x-s*w/2,0,zz,.014,3.965,.011 if east else .007,'#914338')
            if east:
                for i in range(1,5):B(x-w/2+w*i/5,1.995,.94,.012,.011,2.23,'#964637')
            if main:
                window(x,1.99,2.2,0,1,3)
                T(sign,x,2.037,2.67,.29,gold)
            else:
                T('广东外语外贸大学',x,2.048,2.19,.39,gold,font='simkai',scale=.98)
                T('GUANGDONG UNIVERSITY OF FOREIGN STUDIES',x,2.049,1.78,.145,gold,scale=1.01)
            window(x,-1.99,2.05,0,-1,3)
            window(x-s*w/2,.82,1.45,1,-s,2)
            B(x-s*(w/2+.06),-.92,.13,.126,1.03,2.29,trim)
            B(x-s*(w/2+.135),-.92,.17,.041,.87,2.17,'#d1d0c2')
            B(x-s*(w/2+.16),-.92,1.12,.024,.73,1.105,pane)
            B(x-s*(w/2+.19),-.58,.99,.059,.036,.24,steel)
            # The lower cornice bridges the walkway but leaves the vehicle lanes open.
            B(roofx,0,3.14,roofw+.05,4.05,.174,finish)
            B(roofx,0,3.278,roofw+.67,4.61,.13,trim)
            B(roofx,0,3.408,roofw+.84,4.78,.129,trim)
            B(roofx,0,3.537,roofw+.78,4.72,.062,plaster)
            B(roofx,0,3.6,roofw+.61,4.55,.038,'#bab2a7')
            if not east:
                B(x,0,3.625,w-.16,3.79,.338,'#8f3d34')
                B(x,0,3.962,w+.32,4.24,.11,trim)
                B(x,0,4.072,w+.46,4.38,.077,trim)
                B(x,0,4.15,w+.31,4.23,.03,'#aea69c')
            else:B(roofx,0,3.637,roofw+.8,4.7,.07,trim)
            if main:
                B(s*(edge+extra/2),0,.124,extra-.19,5.1,.015,'#c2735e' if idx in (1,2) else '#c6beb5')
                for yy in (-1.73,1.73):
                    post=s*(edge+.31)
                    B(post,yy,.12,.663,.651,.838,plaster)
                    B(post,yy,.941,.689,.68,.09,trim)
                    B(post,yy,1.032,.545,.553,2.132,finish)
                    B(post,yy,1.032,.143,.575,2.1,trim)
                    B(post,yy,3.112,.625,.65,.119,trim)
                    B(post,yy+.33,2.83,.267,.19,.242,iron)
                    B(post,yy+.435,2.87,.212,.022,.16,light)
                    B(s*(edge+extra/2),yy*.73,3.133,extra-.77,.12,.055,light)
                    rz=3.71 if east else 3.637
                    R((s*(edge+.12),yy,rz+.29),(s*(edge+extra-.1),yy,rz+.29),.021,steel)
                    for j in range(6):O(s*(edge+.14+(extra-.25)*j/5),yy,rz,.017,.31,steel,6)
                # Access control pedestals, card readers and retractable fins.
                spaces=4 if idx==0 else 3
                step=(extra-.92)/spaces
                for j in range(spaces+1):
                    xx=s*(edge+.71+j*step)
                    B(xx,0,.141,.206,1.32,.91,steel)
                    B(xx,0,1.05,.221,1.34,.073,iron)
                    B(xx,.48,1.126,.17,.202,.018,'#4492a7')
                    B(xx,.662,.57,.157,.024,.402,'#356995')
                    B(xx,.679,.763,.07,.01,.042,'#8bff96')
                    if j<spaces:
                        B(xx+s*.254,0,.28,.305,.054,.679,'#70a4b1')
                        R((xx,.25,1.12),(xx,.25,1.402),.022,steel)
                        B(xx,.25,1.4,.18,.07,.22,iron)
                        B(xx,.29,1.43,.145,.019,.169,pane)
            # Outer fence wings only. The longer perimeter belongs to the site model.
            length=3.4
            xx=s*(edge+extra+w)
            for j in range(3): B(xx+s*j*length/2,0,-.03,.094,.094,2.38,iron)
            for z in (.22,1.94,2.19):B(xx+s*length/2,0,z,length,.071,.052,iron)
            for j in range(19):B(xx+s*(j+.5)*length/19,0,.18,.029,.038,2.14,iron)

        begin(groupname,name+' · 车闸及人行道')
        # Flush flared threshold and paving for the reader queues.
        for s in (-1,1):
            out=edge+(passage+3.55 if s==side else 3.95)
            P([(s*edge,-4.6),(s*(out-.55),-4.6),(s*(out+.19),-2.41),
               (s*(out+.19),3.09),(s*(out-.18),4.65),(s*edge,4.65)],-.056,.089,stone)
        if idx==0:
            P([(-edge,-2.6),(edge,-2.6),(edge,1.96),(7.19,4.84),(7.19,8.42),
               (-7.19,8.42),(-7.19,4.84),(-edge,1.96)],-.041,.08,'#656365')
        if idx in (0,3):
            P([(-.38,-1.73),(.38,-1.73),(.38,1.55),(.25,1.82),(-.25,1.82),(-.38,1.55)],.018,.18,stone)
            B(0,.18,.197,.49,.78,1.29,'#9b9d94')
            B(0,.18,1.484,.54,.846,.068,steel)
            B(0,.58,.975,.31,.033,.342,iron)
            for s in (-1,1):
                length=edge-.427
                xx=s*(.274+length/2)
                B(xx,.02,1.086,length,.091,.089,trim)
                B(xx,.02,.266,length,.052,.054,steel)
                for i in range(12):
                    xp=s*(.274+length*(i+.5)/12)
                    B(xp,.02,.31,.034,.045,.774,steel)
                    B(xp,.02,1.08,.49*length/12,.1,.104,'#d5362e' if not east else '#eaba40')
                O(s*(edge-.109),.02,.014,.061,1.118,iron)
        else:
            # Paired half-open, wheeled stainless concertina panels.
            for s in (-1,1):
                length=edge*(.56 if idx==1 else .45)
                xx=s*(edge-length/2)
                for z in (.23,1.72,2.173):B(xx,0,z,length,.057,.05,steel)
                for j in range(10):
                    xp=s*(edge-length*j/9)
                    B(xp,0,.173,.053,.092,2.081,steel)
                    if j%3==0:
                        R((xp,-.066,.124),(xp,.066,.124),.11,iron,10)
                        B(xp,0,.23,.087,.105,2.135,steel)
                    if j<9:
                        for z1,z2 in ((.26,1.71),(1.71,.26)):R((xp,.064,z1),(xp-s*length/9,.064,z2),.018,steel)
        for s in (-1,1):
            for r in (2.93,4.31):
                x=s*(edge+.32)
                O(x,r,-.02,.089,.858,iron)
                O(x,r,.658,.091,.076,'#f4cd66')
                O(x,r,.839,.091,.031,steel)
        if idx==0:
            for k in range(-8,9):
                x=k*.81
                P([(x-.21,5),(x+.21,5),(x+.21,7.72),(x-.21,7.72)],.041,0,light)
                P([(x+.21,5),(x+.34,5.25),(x+.34,8.14),(x+.21,7.72)],.042,0,'#91c6d8')
        if east:
            for k in range(-5,6):
                x=k*1.24
                B(x,4.65,.02,.31,.49,.23,stone)
                B(x,4.65,.234,.33,.51,.068,iron)
                B(x,4.65,.297,.319,.499,.078,'#f6cf50')

    # B04. Inscription sits on the flat portion of an irregular weathered stone, surrounded by hand-placed bedding.
    begin(groupname,'教学区东南门 · 题名石与花坛')
    p,B,R,O,F,P,T=frame(1295,1998,-67)
    granite=[mat('校名石 · '+k,c,.91,0,.4) for k,c in [('黄锈石','#c69364'),('晒面','#d3a578'),('背阴','#ad7450'),('斑驳','#bb875b')]]
    base=mat('校名石 · 红花岗岩','#b57a68',.84,0,.31)
    turf=mat('校名石 · 草坪','#88984b',.9,0,.24)
    leaf=[mat('门前灌木 · '+k,c,.91,0,.2) for k,c in [('新梢','#84954b'),('荫面','#425d2a'),('叶面','#60783d')]]
    def outline(rx,ry):
        return [(rx*cos(2*pi*j/40),ry*sin(2*pi*j/40)-.35) for j in range(40)]
    P(outline(7.67,3.61),-.052,.222,plaster)
    P(outline(7.52,3.46),.169,.044,turf)
    P([(-2.76,-1.22),(2.76,-1.22),(2.98,2.76),(-2.98,2.76)],.199,.046,'#d9cebd')
    B(0,0,.245,5.43,1.52,.345,base)
    B(0,0,.589,5.48,1.59,.05,'#ca9480')
    form=[(-1.15,.621),(1.21,.625),(1.51,.792),(1.719,1.03),(2.084,1.3),(2.35,1.39),(2.48,1.68),(2.456,2.06),
          (2.51,2.64),(2.409,2.99),(2.212,3.142),(1.64,3.104),(1.35,3.151),(.55,3.143),(.02,3.106),(-.452,3.061),
          (-.94,3.09),(-1.69,3.101),(-2.114,3.026),(-2.319,2.917),(-2.459,2.71),(-2.5,2.431),(-2.469,2.035),(-2.277,1.647),
          (-2.133,1.368),(-2.02,1.052),(-1.844,.923),(-1.422,.766)]
    rings=[]
    for scale,y in [(.8,.65),(.933,.46),(1.0,.075),(.976,-.342),(.875,-.661)]:
        rings.append([(x*scale,y+ (0 if scale==.8 else rng.uniform(-.07,.07)),1.946+(z-1.946)*scale) for x,z in form])
    F(rings[0],granite[0])
    F(rings[-1][::-1],granite[3])
    for k in range(4):
        for j in range(len(form)):
            a,b,c,d=rings[k][j-1],rings[k+1][j-1],rings[k+1][j],rings[k][j]
            cols=(0,1,1,3) if a[2]>2.57 else (0,2,3,0)
            F([a,b,c],granite[rng.choice(cols)])
            F([a,c,d],granite[rng.choice(cols)])
    T('广东外语外贸大学',0,.668,2.065,.567,'#c82721',font='simkai',scale=.87)
    def tuft(x,y,z,wx,wy,h,colors,n=8):
        r0=[(x,y,z-.5*h)]*n
        for frac,rad in ((-.31,.79),(.037,1),(.324,.81),(.5,0)):
            shift=rng.uniform(-.15,.15)
            r1=[(x+wx*rad*cos(2*pi*j/n+shift)*rng.uniform(.89,1.1),y+wy*rad*sin(2*pi*j/n+shift)*rng.uniform(.89,1.1),z+h*frac) for j in range(n)]
            for j in range(n):
                q=[r0[j-1],r0[j],r1[j],r1[j-1]]
                if rad==0:q.pop()
                if frac==-.31:q.pop(0)
                F(q[::-1],rng.choice(colors))
            r0=r1
    for s in (-1,1):
        for x,y in ((3.8,.47),(5.67,.33),(4.89,-1.51)):
            x*=s
            O(x,y,.18,.059,.6,'#77513f')
            tuft(x,y,1.02,.69,.72,1.37,leaf,10)
            for i in range(13):
                a=i*2*pi/13
                tuft(x+.526*cos(a),y+.53*sin(a),1.09+rng.uniform(-.34,.31),.243,.235,.53,leaf,6)
        for i in range(2):
            for j in range(15):
                x=s*(3.13+.169*j)
                y=2.56-(x*x-9)*.044-.19*i
                O(x,y,.206,.079,.142,'#905142',8)
                tuft(x,y,.399,.111,.109,.162,leaf,5)
                tuft(x+.011,y,.49,.066,.067,.097,['#d8394a','#f18382','#f7b2aa','#b42c3d'],4)
        x=s*6.52
        B(x,1.023,.21,.106,.11,.551,iron)
        B(x,1.023,.76,.102,.108,.113,'#fff9cf')
        B(x,1.023,.873,.133,.14,.043,iron)
    for i in range(105):
        xx,yy=rng.uniform(-2.724,2.724),rng.uniform(.86,2.54)
        O(xx,yy,.24,rng.uniform(.031,.069),rng.uniform(.017,.052),rng.choice([plaster,stone,light]),6)

build_gates()

