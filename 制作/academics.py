# -*- coding: utf-8 -*-
"""广外大学城 · 博学楼、崇实楼及办公区
对位基准为 A01。A04 / A05 识别组团及连廊，D01—D08、E04—E07、F01—F04 核对各立面。
平面轮廓以像素记录，Z 以米记录。层高、屋顶设备和遮挡部分为根据重复开间推估。
"""
def build_academics():
    from math import sin, cos, atan2, hypot, pi, sqrt
    from random import Random
    rng = Random(2631)
    half=pi/2
    group='博学楼 · A–G 及钟楼'
    study='崇实楼 · 实验组团'
    work='行政办公区 · 院系与交流中心'
    # D01 / D04：暖色面砖、象牙色廊墙、蓝灰遮阳板
    pale=mat('教学 · 象牙小方砖','#f0ede1',.72,noise=.1)
    pearl=mat('教学 · 淡灰楼板','#d3d2c9',.76,noise=.085)
    paint=mat('教学 · 暖白顶棚','#fbfaf0',.64)
    tile=mat('教学 · 陶橙面砖','#d88a5d',.71,noise=.16)
    terra=mat('教学 · 赤陶色塔楼','#be664b',.67,noise=.14)
    apricot=mat('教学 · 杏黄色饰墙','#e8a562',.74,noise=.12)
    gold=mat('教学 · 钟楼赭金面砖','#d99050',.62,noise=.12)
    charcoal=mat('教学 · 时针与刻度','#2a323b',.33,.48)
    skirting=mat('教学 · 石质台基','#948e80',.76,noise=.18)
    glazing=[mat('教学 · 窗反射'+str(i+1),s,.24,.33) for i,s in enumerate(
         ['#526f80','#608292','#405965','#74939d','#385465','#6d7d7f'])]
    cool=mat('教学 · 蓝灰窗间板','#87a6ba',.42,.17)
    stairglass=mat('教学 · 楼梯幕墙','#638996',.22,.39)
    lakeblue=mat('教学 · 湖岸走廊浅蓝护板','#84a8c6',.51,.13)
    lakerail=mat('教学 · 湖岸栏杆蓝色烤漆','#487799',.39,.38)
    metal=mat('教学 · 铝合金框','#dbe2e4',.33,.34)
    bal=mat('教学 · 灰钢栏杆','#647783',.38,.4)
    shade=mat('教学 · 窗下压顶','#afaa9e',.72)
    roof=mat('教学 · 砂灰隔热层','#cdc5b2',.87,noise=.28)
    seam=mat('教学 · 屋顶分仓带','#b7ad9a',.82,noise=.18)
    darkroof=mat('教学 · 深灰隔热层','#8d8983',.84,noise=.25)
    gable=mat('行政 · 石板灰陶瓦','#555665',.8,noise=.19)
    gable2=mat('行政 · 屋面瓦侧坡','#62606a',.78,noise=.18)
    fascia=mat('行政 · 瓦棱与滴水','#474752',.72)
    wallred=mat('行政 · 棕红色墙砖','#a54d3f',.74,noise=.13)
    warm=mat('行政 · 米色构架','#eae1d1',.73,noise=.1)
    stone=mat('行政 · 粗面花岗岩','#ada99a',.74,noise=.26)
    pool=mat('交流 · 天蓝水面','#3f94ab',.23,.38)
    pave=mat('教学 · 院坪细石','#cdc1ab',.8,noise=.2)
    brick=mat('教学 · 广场陶砖','#ad7966',.8,noise=.18)
    lawn=mat('教学 · 中庭草坪','#748e48',.87,noise=.3)

    class Local:
        def __init__(self,x,y,angle=0):
            self.x=x; self.y=y; self.a=angle
            self.c=cos(angle); self.s=sin(angle)
        def xy(self,x=0,y=0):
            return (self.x+x*self.c-y*self.s,self.y+x*self.s+y*self.c)
        def frame(self,x,y,d=0):
            return Local(*self.xy(x,y),self.a+d)
        def b(self,x,y,z,w,d,h,m):
            box(*self.xy(x,y),z,w,d,h,m,self.a)
        def post(self,x,y,z,r,h,m,n=12):
            cyl(*self.xy(x,y),z,r,h,m,n)
        def rod(self,x,y,z,u,v,t,r,m,n=6):
            beam((*self.xy(x,y),z),(*self.xy(u,v),t),r,m,n)
        def f(self,vs,m):
            face([(*self.xy(x,y),z) for x,y,z in vs],m)
        def sign(self,s,x,y,z,h,m):
            label(s,(*self.xy(x,y),z),h,m,self.a)
    def segment(x1,y1,x2,y2):
        return Local((x1+x2)*.5,(y1+y2)*.5,atan2(y2-y1,x2-x1)),hypot(x2-x1,y2-y1)
    def window(q,x,z,w,h,cols=3,deep=False,glass=None):
        # 竖梃、亮子、外挑窗台。传入的坐标系 +Y 朝室外。
        q.b(x,.081,z,w,.17,h,glass or rng.choice(glazing))
        q.b(x,.195,z+h-.055,w+.22,.23,.113,metal)
        q.b(x,.24,z-.065,w+.28,.49,.12,pearl)
        q.b(x,.214,z+h*.737,w,.15,.069,metal)
        for i in range(cols+1):
            q.b(x+w*(i/cols-.5),.225,z,.113,.18,h,metal)
        if deep:
            q.b(x,.62,z+h+.05,w+.43,1.35,.11,shade)
    def curtain(q,x,z,w,h,nx,ny,colour=stairglass,outer=True):
        q.b(x,.071,z,w,.18,h,colour)
        for j in range(nx+1):
            q.b(x+w*(j/nx-.5),.215,z,.14,.22,h,metal)
        for j in range(ny+1):
            q.b(x,.22,z+h*j/ny-.05,w+.18,.23,.103,metal)
            if outer and j<ny:
                q.b(x,.218,z+h*(j+.72)/ny,w,.135,.057,metal)
    def guard(q,L,z,h=.92,y=0,low=False):
        q.b(0,y,z+h,L,.13,.08,bal)
        q.b(0,y,z+h*.5,L,.09,.045,bal)
        n=max(1,round(L/(5.8 if low else 3.6)))
        for i in range(n+1): q.b((i/n-.5)*L,y,z,.113,.13,h,bal)
    def canopy(q,w,d,z,h=1.72,m=tile):
        for side in (-1,1):
            for t in (-1,1):
                q.b(side*(w*.5-.38),t*(d*.5-.39),z,.78,.78,h,m)
            q.b(side*(w*.5-.38),0,z+h-.27,.78,d,.32,m)
            q.b(0,side*(d*.5-.39),z+h-.27,w,.78,.32,m)
        n=max(3,round(w/3.1))
        for i in range(1,n): q.b(w*(i/n-.5),0,z+h-.25,.47,d-.9,.24,m)
    def hatch(q,w,d,z,m=roof,machines=True):
        q.b(0,0,z,w,d,.17,m)
        for s in (-1,1):
            q.b(0,(d*.5-.18)*s,z+.16,w,.36,.39,pearl)
            q.b((w*.5-.18)*s,0,z+.16,.36,d-.74,.39,pearl)
        for i in range(1,int(w/8)):
            q.b(-w/2+8*i,0,z+.166,.066,d-.8,.009,seam)
        if machines and w>35 and d>10:
            x=rng.choice([-1,1])*(w*.5-11)
            y=1 if rng.random()>.5 else -1
            q.b(x,0,z+.17,9.5,7,.075,shade)
            q.b(x,y*1.3,z+.24,8.9,4,.67,pearl)
            for j in (-1,0,1):
                q.post(x+2.72*j,y*1.3,z+.91,1.09,.08,bal)
                q.post(x+2.72*j,y*1.3,z+.99,.86,.024,charcoal)
                q.b(x+2.72*j,y*1.3,z+1.012,1.7,.15,.02,bal)
            q.b(x,-2.4*y,z+.2,8,.85,.31,cool)
            q.b(x*.5,-2.4*y,z+.174,abs(x)+.5,.38,.14,metal)
    def stairfront(q,w,z=0,steps=5,depth=.66,h=.15,m=stone):
        for i in range(steps):
            q.b(0,depth*(i+.5),z,w,depth+.006,(steps-i)*h,m)
    def gallery(q,w,depth,n=5,storey=3.95,z=.28,external=True):
        # +Y 为面向院落一侧，走道在 Y=[0, depth]。
        span=max(2,round(w/11.9))
        for i in range(span+1):
            x=(i/span-.5)*(w-.9)
            q.b(x,depth-.6,.06,.9,.85,z+n*storey-.06,pale)
        for j in range(n+1):
            top=z+j*storey
            q.b(0,depth*.5,top-.26,w,depth+.08,.26,pearl)
            if 0<j<n:
                q.b(0,depth-.19,top-.07,w,.48,.83,pale)
                q.b(0,depth-.16,top+.72,w,.52,.068,pearl)
                q.b(0,depth-.2,top+.998,w,.115,.062,bal)
                for i in range(2*span+1):
                    q.b((i/(2*span)-.5)*(w-.22),depth-.11,top+.28,.141,.14,.76,bal)
            elif j==n:
                q.b(0,depth-.15,top-.51,w,.42,.95,pale)
            if j<n and external:
                for i in range(span):
                    x=(i+.5)*w/span-w*.5
                    ww=w/span
                    q.b(x-.16*ww,.076,top+.9,ww*.52,.19,1.7,rng.choice(glazing))
                    q.b(x-.16*ww,.19,top+2.14,ww*.52,.12,.073,metal)
                    q.b(x-.16*ww,.19,top+.9,.12,.13,1.7,metal)
                    q.b(x+.308*ww,.07,top,ww*.21,.17,2.52,glazing[4])
                    q.b(x+.308*ww,.194,top+2.06,ww*.21,.12,.08,metal)
    def bridge(p1,p2,d=7.8,n=5,step=3.95,spans=None,foot=.03):
        q,w=segment(*p1,*p2)
        q.b(0,0,foot,w,d,.18-foot,pave)
        for j in range(1,n+1):
            z=.28+j*step
            q.b(0,0,z-.29,w,d,.297,pearl)
            for s in [-1,1]:
                q.b(0,s*(d/2-.145),z-.2,w,.36,.97 if j<n else .67,pale)
                if j<n:
                    q.b(0,s*(d/2-.145),z+1.02,w,.132,.073,bal)
                    q.b(0,s*(d/2-.145),z+.67,w,.47,.09,metal)
        if spans is None:spans=max(1,round(w/12))
        for i in range(spans+1):
            for s in [-1,1]:
                q.b((w-.8)*(i/spans-.5),s*(d*.5-.53),.04,.91,.87,.24+n*step,pale)
                if i<spans: q.b(w*((i+.5)/spans-.5),s*(d*.5-.18),step,.14,.16,(n-1)*step,bal)
    def wing(x,y,w,d=22,a=0,n=5,m=tile,step=3.95,g=5.2,float0=False,lab=False,foot=.002):
        # +Y 为教室面，-Y 为院廊。
        q=Local(x,y,a);top=.28+n*step
        q.b(0,0,foot,w+.66,d+.7,.272-foot,skirting)
        q.b(0,0,.265,w+.68,d+.72,.04,pearl)
        facade=q.frame(0,d*.5)
        span=max(3,round(w/7.45))
        bw=w/span
        for j in range(n):
            z=.28+j*step
            if j==0 and float0:
                for i in range(span+1):
                    for s in [-1,1]:
                        q.b((i/span-.5)*(w-1.3),g/2+s*((d-g)/2-.73),z,1.24,1.24,step,pale)
                continue
            colour=(pale if j==n-1 or j==0 else m)
            q.b(0,g*.5,z,w,d-g,step,colour)
            if j in (1,2):
                for i in range(span):
                    q.b((i+.5)*bw-w/2,d*.5+.044,z-.16,bw*.838,.09,1.29,cool)
            for i in range(span):
                x0=(i+.5)*bw-w/2
                ww=bw*(.884 if j==n-1 else .752 if j!=n-2 else .58)
                window(facade,x0,z+(1.07 if j!=0 else .79),ww,2.24 if j!=n-2 else 1.91,4 if ww>5.1 else 3)
                if not lab and j==n-2:
                    q.b(x0,d*.5+.29,z+.93,.51,.47,2.17,m)
            if j==n-1:
                q.b(0,d*.5+.64,z+3.28,w+.5,1.58,.19,terra if not lab else pearl)
                q.b(0,d*.5+.145,z+.18,w,.31,.72,m)
            if j in (1,3) and not lab: q.b(0,d*.5+.052,z-.14,w,.126,.16,shade)
        if g>0: gallery(q.frame(0,-d/2+g,pi),w,g,n,step)
        if float0: stairfront(facade,w*.65,.01,2,.51,.145)
        hatch(q,w+.4,d+.42,top,roof,True)
        return q
    def core(x,y,w,d,a=0,m=terra,top=20.6,z=.15,glass=True,pavilion=False):
        q=Local(x,y,a)
        q.b(0,0,z,w,d,top-z,m)
        if 0<z<=1:
            q.b(0,0,-.07,w+.18,d+.18,z+.072,skirting)
        if z>1:
            for i in (-1,1):
                for j in (-1,1):
                    q.b(i*(w/2-.93),j*(d/2-.92),.07,1.33,1.36,z-.06,m)
            q.b(0,0,z-.19,w+.07,d+.09,.24,pale)
        if glass:
            a0=q.frame(0,d/2)
            curtain(a0,-w*.09,z+.66,w*.43,top-z-1.56,max(2,round(w*.43/2.5)),round((top-z)/3.82))
            for i in range(1,round((top-z)/3.82)):
                a0.b(-w*.09,.22,z+.66+(top-z-1.56)*i/round((top-z)/3.82)-.22,w*.43,.24,.44,pearl)
        hatch(q,w+.15,d+.13,top,darkroof,False)
        if pavilion: canopy(q,w*.84,d*.77,top+.16,1.87,m)
        return q
    def yard(x,y,w,d,ang=0):
        q=Local(x,y,ang)
        q.b(0,0,-.038,w,d,.105,pave)
        q.b(0,0,.067,w-1.85,d-1.85,.018,brick)
        for s in (-1,1):
            for t in (-1,1):
                xx,yy=w*s*.199,d*t*.218
                ww,dd=w*.33,d*.32
                q.b(xx,yy,.086,ww,dd,.145,pearl)
                q.b(xx,yy,.231,ww-.7,dd-.72,.05,lawn)
        q.b(0,0,.088,w,1.52,.009,pave)
        q.b(0,0,.088,1.52,d,.01,pave)
    def walk(x,y,u,v,width=7.6):
        q,l=segment(x,y,u,v)
        q.b(0,0,-.04,l,width,.12,brick)
        for s in (-1,1):q.b(0,s*(width*.5-.61),.08,l,.74,.012,pave)
    # 博学楼 A。D02、D08 可见五层、门厅跨三开间、两层架空跨廊及右手玻璃电梯井。
    begin(group,'博学楼 A 座 · 门廊与学生服务大厅')
    wing(788.5,1801,57,22,0,float0=True)
    wing(887.5,1801,53,22,0)
    core(755,1801,11.5,22.3,0,pale,21.43)
    core(916,1801,10,22.5,0,pale,20.76)
    # A 座正门右手长窗，依据全景所见将右侧通高楼梯幕墙、玻璃压条和米白色连梁分层。
    lift=core(864,1801,10.4,23.1,0,terra,22.3,.15,False)
    curtain(lift.frame(0,11.55),-.05,.28,8.96,19.24,5,5,glazing[2],False)
    for s in (-1,1):
        lift.b(s*4.94,11.84,.17,.81,1.48,22.95,terra)
        lift.b(s*4.94,11.9,23.12,.91,1.56,.09,pearl)
    for j in range(5):
        z=.28+j*3.848
        lift.b(0,11.85,z+1.94,9.12,.18,.122,metal)
        lift.b(0,11.87,z+3.73,9.12,.24,.19,metal)
        for i in range(2):
            zz=z+i*1.887
            side=(-1)**i
            lift.f([(-3.97*side,11.737,zz+.01),(-3.97*side,11.737,zz+.19),
                    (1.42*side,11.737,zz+2.06),(1.42*side,11.737,zz+1.88)],'#91a19f')
            lift.b(2.78*side,11.745,zz+1.88,2.77,.051,.148,'#aab8b8')
    lift.b(0,11.89,19.42,9.2,.45,.19,metal)
    lift.b(0,11.91,22.15,9.2,1.2,.21,tile)
    q=Local(838.2,1801)
    q.b(0,0,16.02,42.4,22.05,4.32,pale)
    for side in (0,pi):
        f=q.frame(0,11.025*(1 if side==0 else -1),side)
        for j in range(6): window(f,(j-2.5)*6.82,17.24,3.01,1.87,2)
    q.b(0,10.24,15.72,42.63,1.65,.73,pale)
    q.b(0,10.18,15.64,42.06,1.21,.08,pearl)
    for x in (-7.1,7.1):
        q.b(x,10.03,0,1.83,1.76,16.1,pale)
        q.b(x,10.03,.04,2.03,1.92,.27,skirting)
    for x in (-20,-7.1,7.1,20):
        q.b(x,-9.9,.01,1.08,1.2,16.1,pale)
    for j in (2,3):
        z=.28+j*3.95
        q.b(0,-5.94,z-.31,42.4,9.9,.31,pearl)
        for side in (-10.7,-1.19):
            q.b(0,side,z-.22,42.4,.43,.92,pale)
            guard(q,42,z+.67,.374,side,True)
    hatch(q,42.32,22.32,20.34,roof,False)
    walk(838,1762,838,1840,37)
    walk(808,1790,810,1759,9)
    walk(789,1759,838,1759,9)
    q=Local(886,1812.48)
    q.b(0,-.2,.31,22,.39,3.3,pale)
    curtain(q,0,.31,21.6,2.46,8,1)
    q.b(0,.28,1.45,21.77,.13,.111,cool)
    for i in [-.55,.55]:q.b(i,.38,.97,.14,.17,1.11,bal)
    q.b(0,.39,2.87,22,.39,1.03,pearl)
    q.sign('学生服务大厅',0,.65,3.37,.63,'#275276')
    stairfront(q,22,.005,2,.63,.15)
    begin(group,'博学楼 B 座 · 天井')
    wing(733.5,1668,78,19.6,pi)
    wing(733.5,1735,78,21.5,0)
    wing(692,1702,87,21.5,half)
    core(680,1675,16,21,half,apricot,20.12,.2,True,True)
    core(680,1737,16,20,half,apricot,20.23,.2,True,True)
    core(782,1668,17.7,20,-half,terra,21.24,4.23)
    core(782,1736,19.5,22,-half,tile,20.32,.2)
    bridge((784,1676),(784,1727),10.3)
    bridge((784,1744),(784,1793),8.7)
    yard(738,1702,67,45)
    begin(group,'博学楼 C 座 · 衔接 B、D 座')
    wing(656,1601,100,23,0,float0=True)
    core(586,1607,31,43,half,tile,20.46,.12,True,True)
    core(625,1614,27,11,0,pale,19.44)
    core(719,1626,39,28,-half,terra,20.17,4.23)
    bridge((695,1603),(720,1616),11.7)
    bridge((715,1643),(715,1663),8.5)
    bridge((614,1540),(614,1594),10.9)
    walk(614,1570,803,1570,11)
    begin(group,'博学楼 D 座 · 西侧方庭')
    wing(562,1469,117,21,pi)
    wing(560.5,1535,116,21,0)
    wing(505,1485,56,24,half)
    core(493,1467,22,16,half,tile,20.29,0,True,True)
    core(493,1535,20,16,half,apricot,20.19,0,True,True)
    core(546,1455,33,17,pi,tile,20.26,.1,True,True)
    bridge((615,1474),(615,1530),12.6)
    core(626,1469,22,17,-half,pale,20.38)
    yard(567,1502,87,43)
    walk(578,1488,578,1570)
    walk(565,1570,614,1570)
    # 湖西的 E/F/G 组团。A04 和 E05 可见中央橙色体量前凸，两侧浅色楼翼退后。
    # 岸带草坪标高为 -0.06 米，台基、廊板和柱脚在草地内再下埋 8 厘米。
    lake_foot=-.14
    def folded_galleries(q,L,s):
        outer=L*.5
        inner=outer-21.2
        far=outer-4.65
        mid=(inner+far)*.5
        wid=far-inner
        # 端翼实体相对转角走廊内退约 2.6 米，三面连续开窗，首层留玻璃门。
        r=q.frame(s*mid,2.1)
        r.b(0,0,lake_foot,wid+.3,25.66,.28-lake_foot,skirting)
        r.b(0,0,.28,wid,25.4,19.75,pale)
        frontwall=r.frame(0,12.7)
        backwall=r.frame(0,-12.7,pi)
        flank=r.frame(s*wid*.5,0,-s*half)
        side=r.frame(-s*wid*.5,0,s*half)
        for j in range(5):
            z=.28+j*3.95
            frontwall.b(0,.102,z,wid,.23,.97,cool if j else pearl)
            window(frontwall,0,z+.97,14.76,2.45,7)
            frontwall.b(0,.53,z+3.44,wid,1.32,.115,pearl)
            for g in (flank,side):
                g.b(0,.077,z,25.34,.16,.96,cool if j else pearl)
                for i in [-1,0,1]:
                    if i==0:
                        curtain(g,0,z+.01,5.12,2.92,3,1,glazing[2])
                        g.b(0,.32,z+1.31,.17,.185,.61,metal)
                    else:
                        window(g,i*8.32,z+.975,7.27,2.34,4)
                g.b(0,.42,z+3.39,25.53,1.1,.131,pearl)
            window(backwall,3.67,z+1.06,6.42,2.15,3)
            window(backwall,-3.67,z+1.06,6.42,2.15,3)
        # 外廊为整层连续折板，两端分别接入中央连廊和教学翼；背面不封顶墙。
        front=[(12.84,.72),(12.84,12.66),(14.66,17.2),(18.54,20.63),
               (outer-14,21.32),(outer-5.91,21.32),(outer-1.88,19.48),
               (outer+.35,15.72),(outer+.35,7.27),(outer+.35,-1.86),(outer+.35,-10.62)]
        plate=front+[(far-.06,-10.62),(far-.06,14.73),(inner+.12,14.73),(inner+.12,.72)]
        corners=[q.xy(s*u,v) for u,v in plate]
        path=[q.xy(s*u,v) for u,v in front]
        poly(corners,lake_foot,.279-lake_foot,pave)
        for j in range(1,6):
            z=.28+j*3.95
            poly(corners,z-.254,.254,pearl if j<5 else roof)
            for p1,p2 in zip(path,path[1:]):
                f,w=segment(*p1,*p2)
                if j==5:
                    f.b(0,0,z-.71,w+.25,.72,1.41,pale)
                    f.b(0,0,z+.68,w+.3,.94,.097,pearl)
                    continue
                # E05 所示浅蓝护板为通长实体，上缘为窄金属栏，板底设两道滴水。
                f.b(0,0,z-.315,w+.15,.59,.33,pearl)
                f.b(0,0,z-.16,w+.16,.43,.929,lakeblue)
                f.b(0,0,z+.755,w+.15,.491,.061,pearl)
                f.b(0,0,z+1.05,w+.13,.131,.076,lakerail)
                f.b(0,0,z+.89,w+.13,.082,.044,lakerail)
                cells=max(1,round(w/3.64))
                for m in range(cells):
                    f.b((m/cells-.5)*w,0,z+.74,.126,.146,.34,lakerail)
        for u,v in front[1:]:
            q.b(s*u,v,.06,.807,.82,20.03,pale)
            q.b(s*u,v,lake_foot,1.06,1.05,.43-lake_foot,skirting)
        # 走廊收边与屋顶楼梯间，反复出现的陶色格架见 D05。
        q.b(s*(outer-.89),-10.05,lake_foot,3.31,1.77,20.71-lake_foot,pale)
        q.b(s*14.22,12.21,.13,3.13,2.16,20.62,pale)
        q.b(s*mid,-10.46,20.01,wid,.39,.59,pearl)
        r.b(0,0,20.03,wid,25.4,.13,roof)
        for i in range(-1,2):
            r.b(i*5.61,0,20.157,.077,24.95,.03,seam)
        r.b(0,-4.86,20.14,12.92,9.12,.77,pearl)
        r.b(0,-4.86,20.91,13.52,9.76,.18,darkroof)
        canopy(r.frame(0,7.25),18.26,10.65,20.09,2.02,tile)
        for u in [-6.1,6.1]:
            r.b(u,11.98,20.15,.88,.89,1.77,pale)
    def lake_portal(bridge_x,bridge_y,L=89):
        # 把门廊中轴直接落在各座拱桥的桥头，门厅向湖面前出，下面可穿行。
        dx,dy,yard_edge={822:(106,-77,781),918:(104,-78,882.5),1024:(105,-79,984.5)}[bridge_x]
        q=Local(bridge_x,bridge_y,atan2(-dx,dy)).frame(0,-24.2)
        # 奇数跨保证桥头轴线上不会落柱。
        bridge(q.xy(-L*.5+5.2,-3.08),q.xy(L*.5-5.2,-3.08),7.88,spans=5,foot=lake_foot)
        for s in (-1,1):
            folded_galleries(q,L,s)
        core(*q.xy(0,10.23),25.61,27.94,q.a,apricot,16.81,4.23,False)
        gate=q.frame(0,24.2)
        # 玻璃砖大窗及横向分缝，两道浅色中梃、窄条窗和两侧遮阳板。
        curtain(gate,2.54,5.16,13.04,10.61,2,3,glazing[3],False)
        for i in range(1,26):
            gate.b(2.54+13.04*(i/26-.5),.193,5.16,.053,.088,10.61,metal)
        for i in range(1,39):
            gate.b(2.54,.198,5.16+10.61*i/39,13.05,.096,.034,metal)
        gate.b(2.54,.32,5.16,.291,.3,10.61,metal)
        for j in (1,2):
            gate.b(2.54,.37,5.16+10.61*j/3-.11,13.3,.53,.23,metal)
        for j in (1,2,3):
            z=.28+j*3.95
            window(gate,-7.43,z+.96,3.12,2.34,2)
            for s in (-1,1):
                side=q.frame(s*12.805,10.23,-s*half)
                window(side,-s*7.28,z+.92,9.56,2.18,5,True)
                window(side,s*4.33,z+.92,8.84,2.18,5,True)
        for s in (-1,1):
            q.b(s*11.73,17.93,.13,1.22,1.33,4.13,apricot)
            q.b(s*12.28,5.27,4.2,1.84,5.12,14.79,apricot)
            q.b(s*11.92,15.5,16.89,1.1,1.46,1.94,apricot)
        canopy(q.frame(0,13.32),24.91,22.48,16.97,2.28,apricot)
        rear=q.frame(0,-3.74,pi)
        for j in (1,2,3):
            for i in (-1,0,1):
                window(rear,i*8.23,1.24+j*3.95,6.79,2.23,4)
        # 门廊止于桥头，留出中央过桥净宽。入口两侧台阶不再压入桥面。
        q.b(0,5.1,lake_foot,25.8,38.2,.145-lake_foot,pave)
        q.b(0,22.7625,.022,25.8,2.875,.128,stone)
        for s in (-1,1):
            q.b(s*9.2,25.52,lake_foot,7.4,2.64,.15-lake_foot,stone)
            stairfront(q.frame(s*8.27,26.84),5.46,.04,1,.57,.11)
        # 从每座门廊末端接至实际院坪边界。斜边两侧长度不同。
        def end(u):return (q.x+u*q.c-yard_edge)/q.s
        for u,v,c in [(-4.6,-4.15,stone),(-4.15,4.15,pave),(4.15,4.6,stone)]:
            q.f([(u,-14,.145),(v,-14,.145),(v,end(v),.067),(u,end(u),.067)],c)
        for u in (-4.6,4.6):
            q.f([(u,-14,-.06),(u,-14,.145),(u,end(u),.067),(u,end(u),-.06)],stone)
    begin(group,'博学楼 E 座 · 近图书馆')
    wing(749,1398,72,21.2,pi,foot=lake_foot)
    wing(768,1465,98,21.5,0,foot=lake_foot)
    wing(738,1431,47,16.5,half,5,pale)
    core(724,1441,21,13,half,pale,20.3)
    lake_portal(822,1414,86)
    yard(765,1431,32,39)
    bridge((818,1470),(818,1524),9.2)
    begin(group,'博学楼 F 座 · 双翼与内院')
    wing(803,1532,122,21.6,pi,foot=lake_foot)
    wing(862,1601,114,21.8,0,foot=lake_foot)
    wing(804,1567,49,21,half,5,pale)
    core(785,1572,31.9,21,half,terra,20.37,4.38)
    core(803,1590,22,17,half,tile,21.66)
    lake_portal(918,1550,90)
    # 转角两座翼楼之间补一小段跨廊，避免只在角柱处相接。
    bridge((860,1533),(875,1538),9.6,spans=1)
    bridge((913,1610),(913,1661),9.1)
    yard(850,1566,65,44)
    begin(group,'博学楼 G 座 · 湖南段')
    wing(935.5,1668,81,21.6,pi,foot=lake_foot)
    # A01、A04 显示横翼在 x≈1016 处与斜翼交接，保留西端 x=888。
    # 旧横翼延伸到了 x=1039，越过斜廊并探入湖尾。
    wing(952,1735,128,21.8,0,foot=lake_foot)
    wing(910,1702,47,17.4,half,5,pale)
    core(897,1735,20,12,half,pale,20.36)
    lake_portal(1024,1682,86)
    yard(952,1702,65,43)
    walk(838,1767,854,1611,11)
    walk(784,1669,902,1669,7)
    walk(656,1573,805,1669,8)
    walk(672,1396,675,1575,7)
    walk(612,1480,781,1480,7)
    walk(676,1517,737,1517,7)
    walk(785,1575,783,1669,6)
    walk(662,1398,731,1398,6)
    walk(735,1511,735,1572,7)

    # D01–03 玻璃钟楼，南北陶土墙，西侧楼梯塔。四个表盘指针独立成实体。
    begin(group,'博学楼 F 西 · 钟楼与四向表盘')
    clock=Local(735,1527)
    clock.b(0,0,.02,13.4,12.87,36.85,gold)
    clock.b(0,0,0,13.9,13.29,.42,skirting)
    bridge((740,1527),(749,1527),8.3)
    for angle,width,depth,colour in [(half,12.87,13.4,pale),(0,13.4,12.87,gold),(-half,12.87,13.4,pale),(pi,13.4,12.87,gold)]:
        f=clock.frame(0,0,angle).frame(0,depth*.5)
        f.b(0,.082,.42,width,.18,36.46,colour)
        f.b(0,.33,29.25,width+.97,1.34,.19,pearl)
        f.b(0,.33,34.87,width+.97,1.34,.2,pearl)
        for side in (-1,1):
            f.b(side*(width*.5-.3),.26,.32,.56,.52,36.96,tile)
        if angle in (half,-half):
            # 依据 D01 的可见折返楼梯，用玻璃后的光带示意休息平台与楼梯。
            f.b(-.46,.205,.49,10.67,.19,26.96,stairglass)
            for j in range(7):
                z=.57+j*3.82
                for end in (0,1):
                    zz=z+end*1.91
                    i=(-1)**end
                    f.b(-.46+2.42*i,.31,zz,4.84,.09,.29,'#b7cac5')
                    f.f([(-.46,.37,zz),(-.46,.37,zz+.29),(-.46-i*4.93,.37,zz+2.20),(-.46-i*4.93,.37,zz+1.91)],'#b3c3be')
            for j in range(5):
                f.b(-5.81+2.68*j,.41,.42,.128,.18,27.17,metal)
            for j in range(15):
                f.b(-.46,.45,.55+1.91*j,10.86,.18,.088,metal)
        elif angle==0:
            curtain(f,4.84,1.67,2.25,25.84,1,13)
        # 表面刻度，钟面距竖向贴砖平面 12 cm。
        z=32.14
        for k in range(12):
            a=pi*k/6
            radius=2.08
            r=.61 if k%3==0 else .49
            f.rod((radius-r)*sin(a)/.55,.39,z+(radius-r)*cos(a),radius*sin(a)/.55,.39,z+radius*cos(a),.193 if k%3==0 else .141,charcoal,6)
        for a,r,th,colour in [(9.5*pi/6,1.35,.147,charcoal),(pi/2+.26,1.81,.1,charcoal),(.5,1.93,.052,wallred)]:
            f.rod(-.75*sin(a),.62,z-.4125*cos(a),r*sin(a)/.55,.62,z+r*cos(a),th,colour,8)
        f.rod(0,.44,z,0,.92,z,.346,wallred,14)
    hatch(clock,13.4,12.87,36.85,darkroof,False)
    clock.post(4.17,3,37,.127,3.25,bal,8)
    clock.post(4.17,3,40.25,.051,1.73,bal,8)
    # E04、E06、E07：西南面贯通的遮阳长廊、移位柱列和外露折梯。
    begin(study,'崇实楼 · 湖东长廊、外梯与遮阳构架')
    q,l=segment(900,1210,1150,1545)
    n=5;step=4.1;top=step*n+.34
    q.b(0,0,-.03,l,20.4,.32,stone)
    q.b(0,0,.29,l,20.4,.06,pale)
    # 靠湖侧两处入口。第一桥与外廊间用短坡收口，第二桥避开梯底低净空。
    entry=q.frame(119.8-l/2,10.2)
    for u,v,m in [(-4,-3.55,stone),(-3.55,3.55,pearl),(3.55,4,stone)]:
        entry.f([(u,0,.35),(u,7.1,-.03),(v,7.1,-.03),(v,0,.35)],m)
    for u in (-4,4):
        entry.f([(u,0,-.03),(u,7.1,-.03),(u,0,.35)],stone)
    for i in range(3):
        q.b(289.1-l/2,10.2+.62*(i+.5),-.032,5.45,.62,.382-.127*i,pearl)
    q.b(0,-5.87,.33,l,7.34,top-.33,pale)
    # A04 实验翼中庭所见的采光立面。端部设竖向玻璃，庭侧贯通窗带带遮阳板。
    court=q.frame(0,-9.54,pi)
    for i in range(33):
        x=((i+.5)/33-.5)*l
        w=l/33
        court.b(x-w*.5+.51,.35,.34,.98,.79,top-.32,pearl)
        for j in range(n):
            z=.34+step*j
            court.b(x,.066,z,w-.89,.14,.99,cool if j in (1,2,3) else pearl)
            window(court,x+.13,z+.94,w-2.55,2.44,5,True)
    for s in (-1,1):
        end=q.frame(s*l/2,-5.87,-s*half)
        curtain(end,0,.74,5.72,19.39,3,5)
        q.b(s*(l/2-.44),9.91,.08,1.3,2.68,top,pale)
        for j in range(1,5):
            guard(q.frame(s*(l/2-.24),3.45,-s*half),11.46,.34+step*j,1.01)
    gallery(q.frame(0,-2.25),l,8.25,n,step,.34,True)
    for i in range(23):
        x=(i/22-.5)*(l-1.8)
        q.post(x,8.58,.07,.685,top-.05,paint,12)
        q.post(x,8.58,.06,.76,.34,pearl,12)
    # 矩形的屋顶大挑板与屋面上可辨识的分格和采光条。
    q.b(0,.36,top-.08,l+2.44,23.1,.42,pale)
    q.b(0,.36,top+.34,l+2.24,22.92,.17,darkroof)
    q.b(0,11.77,top-.12,l+2.36,.6,.57,cool)
    for j in range(45):
        q.b((j/44-.5)*l,0,top+.5,.31,22.65,.05,pearl)
    for j in range(6):q.b(0,j*4.29-10.35,top+.511,l+.42,.25,.057,shade)
    for j in range(22):
        x=((j+.5)/22-.5)*l
        q.b(x,-3,top+.53,5.3,8.4,.11,pearl)
        q.b(x,-3,top+.64,4.55,7.41,.07,glazing[3])
    q.b(0,10.3,4.12,l,7.5,.32,cool)
    q.b(0,13.96,4.12,l,.31,.52,cool)
    guard(q,l-1,4.56,.52,13.63,True)
    for center,width in [(34,57),(113,56),(241,52),(322,50),(395,42)]:
        c=q.frame(center-l/2,0)
        c.b(0,2,.32,width,15.5,16.42,tile)
        c.b(0,2,16.74,width,15.5,3.95,stairglass)
        # 贯通玻璃砖竖带及天窗格栅。
        u=c.frame(0,9.75)
        sx=width*.206
        curtain(u,sx,4.55,7.98,12.25,6,10,glazing[3],False)
        for j in range(4):
            u.b(0,.29,16.78+j*1.03,width,.54,.118,bal)
        for j in range(1,round(width/1.43)):
            u.b(j*width/round(width/1.43)-width*.5,.23,16.76,.132,.34,4.02,metal)
        for k in range(4):
            z=.34+k*step
            window(u,-width*.332,z+1.13,width*.236,1.91,5,True)
            window(u,-width*.038,z+1.13,width*.222,1.91,5,True)
            window(u,width*.368,z+1.13,width*.109,1.91,2,True)
        if center>380:
            u.b(width/2-.69,.69,.3,1.4,1.55,20.44,paint)
    for x0 in (73,183,282,359):
        r=q.frame(x0-l*.5,6.15)
        # 三跨钢筋混凝土室外楼梯，起步平台在首层外廊。
        for j in range(4):
            z=.34+j*step
            s=(-1)**j
            for i in range(20):
                r.b(s*(i-9.5)*1.08,0,z+(i+1)*step/20-.24,1.1,5.5,.24,pearl)
            for side in (-2.54,2.54):
                r.rod(-10.8*s,side,z-.14,10.8*s,side,z+step-.14,.46,pale)
                r.rod(-10.8*s,side,z+.93,10.8*s,side,z+step+.93,.089,bal)
                for i in range(6):r.b(s*(-10.8+4.32*i),side,z+step*i/5,.099,.111,.97,bal)
            r.b(13.3*s,0,z+step-.31,5.4,5.52,.31,pale)
            guard(r.frame(13.3*s,2.66),5.38,z+step)
    # 实验楼的 E/D 及 C/B/A 东西向教学翼，开间及内廊分向两个建筑内院。
    for letter,x0,x1,y,a in [('E',929,1070,1243,pi),('D',983,1108,1315,0),('C',1047,1203,1398,pi),('B',1098,1237,1469,0),('A',1152,1274,1538,0)]:
        begin(study,'崇实楼 '+letter+' 区 · 教学翼')
        w=x1-x0
        wing((x0+x1)/2,y,w,24.2,a,5,tile,step,5.76,False,True)
        core(x1-10,y,24.8,21,-half,tile,21.07,.18,True)
        core(x0+9,y,24.9,12.6,-half,pale,20.93,.19,False)
        for i in [1,2]:
            x=x0+i*w/3
            box(x,y-12.1*cos(a),.2,2.93,.87,20.89,pale)
            box(x,y+12.14*cos(a),.17,2.91,.66,20.93,pearl)
        if letter=='D':
            for dx in [1017,1040,1062]:
                cyl(dx,1313,21.01,6.3,.46,shade,20)
                cyl(dx,1313,21.47,6,.16,paint,20)
                cyl(dx,1313,21.63,1,.13,pearl,10)
    begin(study,'崇实楼 · 东向联络翼与内庭')
    for x,y,h in [(1067,1279,49),(1198,1433,48),(1242,1504,48)]:
        wing(x,y,h,24,-half,5,tile,4.1,5.1,False,True)
    bridge((1199,1466),(1247,1488),12.64,5,4.1)
    bridge((1187,1404),(1187,1466),7.6,5,4.1)
    bridge((1067,1297),(1084,1313),10.2,5,4.1)
    yard(1017,1279,70,45)
    yard(1143,1433,74,43)
    yard(1196,1504,61,41)
    walk(1011,1366,1158,1366,8)
    walk(1101,1325,1099,1385,7)
    walk(1078,1325,1101,1325,7)

    def hip(q,w,d,z,h,lines=True):
        # 立面 F01，略出檐的深灰四坡瓦屋盖。脊体为三维实体。
        if d>w:
            q=q.frame(0,0,half);w,d=d,w
        u=w*.5;v=d*.5;t=max(.4,u-v*.81);p=z+h
        q.b(0,0,z-.27,w-.38,d-.38,.24,warm)
        q.b(0,0,z-.065,w,d,.12,fascia)
        q.f([(-u,v,z),(u,v,z),(t,0,p),(-t,0,p)],gable)
        q.f([(u,-v,z),(-u,-v,z),(-t,0,p),(t,0,p)],gable)
        q.f([(u,v,z),(u,-v,z),(t,0,p)],gable2)
        q.f([(-u,-v,z),(-u,v,z),(-t,0,p)],gable2)
        q.b(0,0,p-.058,t*2+.88,.45,.178,fascia)
        for a in [-1,1]:
            for b in [-1,1]: q.rod(u*a,v*b,z+.033,t*a,0,p+.028,.152,fascia,6)
            if lines:
                for i in range(1,int(v/.99)):
                    f=i/v
                    q.b(0,(1-f)*a*v,z+f*h-.018,(u-(u-t)*f)*2,.115,.053,fascia)
                    q.b(a*(u-(u-t)*f),0,z+f*h-.018,.115,(1-f)*v*2,.053,fascia)
    def office(x,y,w,d,n=4,a=0,lift=1.66,c=wallred,slope=2.88):
        step=3.82;z=lift+step*n
        q=Local(x,y,a)
        q.b(0,0,-.07,w+.65,d+.65,lift+.07,stone)
        q.b(0,0,lift-.2,w+.86,d+.86,.27,pale)
        q.b(0,0,lift,w,d,step*n,warm)
        q.b(0,0,z-.39,w+1.66,d+1.71,.41,pearl)
        bay=max(2,round(w/10.7))
        stepw=(w-1.48)/bay
        for s in [-1,1]:
            f=q.frame(0,d*.5*s,0 if s==1 else pi)
            for i in range(bay+1):
                xx=(i/bay-.5)*(w-1.48)
                f.b(xx,.37,lift,1.15,1.35,n*step,warm if i%3!=0 else pale)
                f.b(xx,.42,lift-.07,1.4,1.5,.48,stone)
                f.b(xx,.47,z-.46,1.59,1.59,.36,warm)
            for j in range(n):
                y0=lift+step*j
                if j>0:
                    f.b(0,.121,y0-.49,w-.98,.247,1.47,c)
                    f.b(0,.29,y0-.56,w-.97,.37,.16,pearl)
                for i in range(bay):
                    xx=((i+.5)/bay-.5)*(w-1.48)
                    window(f,xx,y0+1.08,stepw*.786,2.04,4)
                    if lift>1.5 and not j:
                        f.b(xx,.61,.41,stepw*.57,.15,.64,glazing[4])
                        f.b(xx,.72,.4,.13,.11,.69,metal)
            f=q.frame(s*w*.5,0,-s*half)
            k=max(1,round(d/9.9))
            for j in range(n):
                for i in range(k):
                    window(f,((i+.5)/k-.5)*d,lift+j*step+1.07,d/k*.49,2.08,2)
        hip(q,w+4.02,d+4.01,z+.25,slope)
    def entry(q,w,title,h=2.1):
        stairfront(q,w,0,round(h/.15),.62,.15,stone)
        count=round(h/.15)
        for s in [-1,1]:
            for i in range(count):
                q.b(s*w*.5,(i+.5)*.62,.025,1.16,.632,.45+h-i*.15,stone)
        q.b(0,-5.03,0,w+.91,10.29,h,stone)
        q.b(0,-5.06,h-.14,w+1.02,10.29,.15,warm)
        curtain(q.frame(0,-7.43),0,h,15.48,3.11,8,1)
        q.b(0,-7.8,h,16.47,.77,3.94,warm)
        q.b(0,-7.17,h+1.45,15.47,.13,.11,bal)
        for side in (-1,1):
            for y0 in (-1.32,-8.82):
                x=side*(w*.5-1.33)
                q.b(x,y0,h,2.7,2.67,4.07,stone)
                q.b(x,y0,h+4.02,2.33,2.29,3.55,pale)
                q.b(x,y0,h,3.08,2.98,.39,skirting)
                q.b(x,y0,h+4,2.92,2.81,.26,warm)
                q.b(x,y0,h+7.24,2.75,2.72,.36,warm)
                for k in range(1,7):
                    q.b(x,y0,h+k*.557,2.72,2.69,.035,skirting)
        q.b(0,-4.64,h+7.5,w+.92,12.2,.47,pale)
        q.b(0,-1.32,h+4.2,w-3.71,1.37,2.47,pale)
        q.sign(title,0,-.526,h+5.54,.927,'#263841')
        q.sign('Faculty Building' if '院系' in title else 'Administration Building',0,-.526,h+4.7,.31,'#344653')
        if '院系' in title:
            for s in [-1,1]:
                q.f([(0,1.46,h+10.48),(s*w*.56,1.46,h+7.96),(0,1.46,h+7.96)],warm)
                q.f([(s*w*.6,2,h+7.91),(s*w*.6,-11,h+7.91),(0,-11,h+10.64),(0,2,h+10.64)],gable)
                q.rod(s*w*.6,2,h+7.91,0,2,h+10.64,.27,fascia,8)
            q.b(0,-4.5,h+10.53,.52,13.25,.2,fascia)
        else:
            hip(q.frame(0,-4.65),w+3,13.6,h+8.01,1.31,False)
    begin(work,'院系办公楼 · 临湖门廊及东西三翼')
    office(1359,1703,122,26,4,0,1.21)
    office(1389,1764,127,26,4,0,1.24)
    office(1357,1819,91,26,4,0,1.27)
    office(1296,1759,94,25,4,half,1.21)
    office(1388,1733,35,9,3,half,1.22,warm,1.1)
    office(1388,1791,33,9,3,half,1.22,warm,1.1)
    office(1317,1764,21,17,3,0,1.22,warm,1.94)
    entry(Local(1274,1759,half),24.95,'院系办公楼',1.2)
    yard(1347,1734,63,31)
    yard(1344,1791,69,26)
    begin(work,'校办公楼 · 主楼与圆弧翼')
    office(1148,1887,148,34,4,0,2.1)
    office(1142,1962,78,29,4,0,2.1)
    office(1210,1927,77,26,4,-half,2.1)
    office(1107,1926,44,15,3,half,2.1,warm,1.74)
    entry(Local(1232,1926,-half),25.8,'校办公楼',2.1)
    # 东南圆弧平台及窗扇
    cen=(1188,1960)
    arc=[(cen[0]+33*cos(t*pi/36),cen[1]+33*sin(t*pi/36)) for t in range(19)]
    poly([cen]+arc,.01,2.1,stone)
    poly([cen]+arc,2.11,11.45,warm)
    poly([cen]+arc,13.56,.21,darkroof)
    for i in range(0,18,2):
        k,w=segment(*arc[i+2],*arc[i])
        for j in range(3):window(k,0,3.1+j*3.82,w*.72,2.03,2)
        k.b(0,.31,13.64,w+.18,.58,.57,pearl)
    yard(1157,1926,70,39)
    begin(work,'八角楼 · 湖滨会议楼')
    h0=1.76
    sx,sy=1161,1822
    for j in range(2):
        H=h0+4.57*j
        cyl(sx,sy,H,23.65,4.55,warm,8)
        cyl(sx,sy,H-.15,26.65,.47,pearl,8)
        cyl(sx,sy,H+.32,23.73,.8,wallred,8)
        for k in range(8):
            q=Local(sx,sy,(k+.5)*pi/4).frame(0,23.65*cos(pi/8))
            curtain(q,0,H+1.25,15.8,2.67,6,1,glazing[0])
            q.post(9.56,1.4,H,.66,4.6,pale)
            guard(q,19.43,H+.24,1,2.78)
    cyl(sx,sy,-.03,26.6,h0,stone,8)
    cyl(sx,sy,10.76,28.2,.49,pale,8)
    for j in range(8):
        k,k2=j*pi/4,(j+1)*pi/4
        p1=(sx+28.5*cos(k),sy+28.5*sin(k),11.25)
        p2=(sx+28.5*cos(k2),sy+28.5*sin(k2),11.25)
        c=(sx,sy,15.28)
        face([p2,p1,c],gable if j%2==0 else gable2)
        beam(p1,c,.22,fascia,7)
        beam(p1,p2,.23,fascia,7)
    cyl(sx,sy,15.17,1.04,.49,fascia)
    q=Local(sx,sy,-2.25)
    stairfront(q.frame(0,25),21,.01,12,.61,.145)
    office(1184,1856,36,12,2,.93,1.74,warm,1.28)
    begin(work,'学术交流中心 · 屋院与泳池')
    # 参照 A01 南部灰色多坡顶，确定相接门楼与南侧小池的关系。
    office(1161,2116,69,39,4,0,.75,warm,3.25)
    office(1235,2118,68,48,4,0,.75,wallred,3.9)
    office(1245,2109,73,27,4,half,.75,wallred,2.57)
    office(1168,2191,61,24,4,0,.75,warm,2.1)
    office(1115,2212,65,21,4,0,.75,warm,2.34)
    office(1098,2146,56,30,4,0,.75,warm,2.35)
    for i in range(3):office(1024+i*21.2,2166,31,17,3,half,.75,warm,1.8)
    office(1083,2189,36,11,2,half,.75,warm,1.22)
    office(1145,2157,48,12,2,half,.75,warm,1.48)
    office(1204,2115,29,11,3,0,.75,warm,1.52)
    box(1121,2229,.006,47,14,.26,pale)
    box(1121,2229,.27,44,11.73,.17,pool)
    for x in (1102,1114,1126,1138):
        box(x,2229,.44,.19,10.73,.01,'#81c6cf')
    box(1121,2229,.443,44,.27,.01,'#e2f5f3')
    yard(1123,2181,33,31)
    walk(1224,2090,1255,2043,10)
    walk(1269,2118,1294,2092,10)
    office(1299,2063,34,19,2,.89,.27,warm,1.64)

build_academics()

