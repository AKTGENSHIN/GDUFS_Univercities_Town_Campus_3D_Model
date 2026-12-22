# 广东外语外贸大学大学城校区 | 运动区
# A01 的像素为配准基准。场地包围尺寸据广外体育部 2017 统计。
# 其余高度、屋面弧度、看台排距、家具及场地画线等为照片与常用尺寸推估。
def build_gdufs_sports():
    from math import cos, sin, pi, asin, sqrt, atan2, hypot
    group = '体育运动区'
    def M(name, col, r=.72, m=0, n=.0):
        return mat('运动区 · '+name,col,rough=r,metal=m,noise=n)
    shell=M('暖白预制混凝土','#eceae0',n=.045)
    canopy=M('看台银灰屋面','#b6b9b3',.5,.29,.063)
    petal=M('看台柳叶采光带','#7e969d',.24,.31,.035)
    concrete=M('浅灰清水混凝土','#b8b5ac',n=.18)
    dark=M('灰蓝夹层玻璃','#294650',.19,.31)
    sky=M('通廊反光玻璃','#537985',.18,.33)
    black=M('深灰金属','#353e42',.44,.43)
    white=M('白色氟碳漆','#eaece7',.42,.19)
    alu=M('铝镁锰板','#b5b8b4',.42,.4,.058)
    steel=M('镀锌钢','#8e979a',.38,.55)
    translucent=M('膜材浅米白','#faf4df',.54,.09,.035)
    louvers=M('银色格栅','#d4d9d8',.45,.4)
    skylight=M('条形天窗','#c7e0e6',.22,.34)
    logo=M('场名字红','#ac2727',.42,.19)
    blue=M('场名字蓝','#164780',.42,.19)
    brick=M('体育馆前红砖','#ac7663',n=.23)
    sand=M('浅砂岩','#d6b791',n=.1)
    tile=M('泳池白地砖','#eadfc8',n=.095)
    tar=M('硬地沥青','#656c70',n=.22)
    court=M('红色弹性面层','#ac4d38',n=.135)
    court2=M('中绿丙烯酸','#397e65',n=.12)
    court3=M('翠绿球场','#466f55',n=.085)
    court4=M('青绿场地','#408272',n=.1)
    track=M('红色跑道','#a64939',n=.1)
    track2=M('跑道隔道色差','#b25143',n=.09)
    lines=M('球场白线','#f3f5e7',n=.01)
    gold=M('橙黄标线','#f4bc34')
    fence=M('墨绿浸塑网柱','#244e40',.6,.21)
    hoop=M('球架深蓝','#17608a',.47,.12)
    clay=M('砂坑','#d9bb82',n=.25)
    pool=M('泳池浅蓝','#54bbcb',.19,.26,.14)
    pool2=M('泳池深蓝','#278899',.2,.26,.13)
    pool3=M('深水区','#275c67',.24,.23,.16)
    chairs=[M('座席蓝','#39779c'),M('座席藏青','#2e576a'),M('座席砖红','#ac4a3c'),M('座席浅灰','#d8dadc')]
    lawn=[[M('天然草坪浅','#6f904a',n=.235),M('天然草坪深','#659045',n=.24)],
          [M('人工草坪浅','#388147',n=.14),M('人工草坪深','#337947',n=.14)]]
    sun=M('照明灯罩','#fff6d9',.18)
    def patch(name): begin(group,name)
    # 原点使用卫星像素坐标，组件按米绘制。局部 +y 沿球场长轴朝南。
    def frame(u,v,a=0):
        ca,sa=cos(a),sin(a)
        def point(x,y,z=0):
            return (u+(x*ca-y*sa)/.55225,v+(x*sa+y*ca)/.54912,z)
        def B(x,y,z,w,d,h,c,da=0):
            box(*point(x,y,z),w/.55225,d/.54912,h,c,a+da)
        def R(p,q,r,c,n=6):
            beam(point(*p),point(*q),r/.55,c,n)
        def O(x,y,z,r,h,c,n=12):
            cyl(*point(x,y,z),r/.55,h,c,n)
        def F(points,c):
            face([point(*p) for p in points],c)
        def P(points,z,h,c):
            poly([point(*p)[:2] for p in points],z,h,c)
        def T(s,x,y,z,size,c,da=0):
            label(s,point(x,y,z),size,c,a+da)
        def L(p,q,z,width,c):
            x,y=p; xx,yy=q
            dx,dy=xx-x,yy-y
            ll=hypot(dx,dy)
            if ll<.001:return
            sx,sy=-dy*.5*width/ll,dx*.5*width/ll
            F([(x-sx,y-sy,z),(x+sx,y+sy,z),(xx+sx,yy+sy,z),(xx-sx,yy-sy,z)],c)
        def arc(x,y,r,z,c,width=.075,t0=0,t1=2*pi,n=40):
            for i in range(n):
                aa=t0+(t1-t0)*i/n;bb=t0+(t1-t0)*(i+1)/n
                F([(x+cos(t)*rr,y+sin(t)*rr,z) for rr,t in ((r-width/2,aa),(r-width/2,bb),(r+width/2,bb),(r+width/2,aa))],c)
        return point,B,R,O,F,P,T,L,arc

    # 围网。细网用双面窄条，避免全三维圆管面数过高。
    def nets(fr,x,y,w,d,h,gaps=True):
        _,B,R,O,F,P,T,L,A=fr
        corners=[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]
        for i,(a,b) in enumerate(corners):
            c,g=corners[(i+1)%4]
            ll=hypot(c-a,g-b)
            dx=(c-a)/ll;dy=(g-b)/ll
            def pos(t,z):return a+dx*t,b+dy*t,z
            k=max(2,round(ll/4))
            lo=0.
            for j in range(k+1):
                hi=ll*j/k
                O(*pos(hi,.12),.055,h,fence,6)
                if j and not(gaps and i in (1,3) and j==k//2):
                    for l in (.29,h+.1):
                        R(pos(lo,l),pos(hi,l),.038,fence,5)
                    for kk in range(1,8):
                        t=lo+(hi-lo)*kk/8
                        F([pos(t-.008,.3),pos(t+.008,.3),pos(t+.008,h+.08),pos(t-.008,h+.08)],fence)
                    for kk in range(1,int((h-.2)/.4)):
                        t=.25+kk*.4
                        F([pos(lo,t-.008),pos(hi,t-.008),pos(hi,t+.008),pos(lo,t+.008)],fence)
                lo=hi
    def mast(fr,x,y,H=11,k=2,facing=1):
        _,B,R,O,F,P,T,L,A=fr
        O(x,y,.06,.25,.53,concrete)
        O(x,y,.53,.13,H-.53,steel)
        O(x,y,H-.58,.16,.6,steel)
        S=(k-1)*.7
        B(x,y,H-.5,.19,S+.6,.19,black)
        for j in range(k):
            yy=y-S/2+j*.7
            B(x+.18*facing,yy,H-.46,.38,.55,.41,black)
            B(x+.38*facing,yy,H-.445,.038,.51,.36,sun)
            if k>3:
                B(x+.16*facing,yy,H+.01,.33,.54,.41,steel)
                B(x+.346*facing,yy,H+.025,.035,.49,.36,sun)
        if k>3:
            for sign in (-1,1):
                R((x,y,H-1.8),(x,y+S/2*sign,H-.43),.045,steel)

    # 两座田径场。400 m 参考内圈半径 36.5 m，直段 84.39 m。
    # 180 × 104 与 184 × 108 两个统计数值用作场地外缘，不作为白线尺寸。
    def stadium(fr,art):
        _,B,R,O,F,P,T,L,A=fr
        h,w=(184,108) if art else (180,104)
        title='西体育场 · 人造草' if art else '主体育场 · 天然草'
        patch(title+' | 田径场')
        if art:
            P([(-w/2,-h/2),(-w/2,h/2-12),(-w/2+12,h/2),(w/2,h/2),(w/2,-h/2)],-.05,.155,track)
        else:
            p=[(52*cos(pi*j/60),38+52*sin(pi*j/60)) for j in range(61)]+[(52*cos(pi+pi*j/60),-38+52*sin(pi+pi*j/60)) for j in range(61)]
            P(p,-.05,.155,track)
        D=42.195
        for j in range(8):
            r=36.5+(j+.5)*1.22
            col=track if j%2==0 else track2
            for s in (-1,1):
                L((s*r,-D),(s*r,D),.118,1.22,col)
                t0=0 if s==1 else pi
                A(0,D*s,r,.118,col,1.22,t0,t0+pi,72)
        for j in range(9):
            r=36.5+j*1.22
            for s in (-1,1):
                L((s*r,-D),(s*r,D),.157,.071,lines)
                t0=0 if s==1 else pi
                A(0,D*s,r,.157,lines,.071,t0,t0+pi,72)
        for j in range(8):
            for s in (-1,1):
                for stagger in (0,1):
                    t=j*.095*stagger+.0002
                    L((s*(36.5+j*1.22)*cos(t),s*(D+(36.5+j*1.22)*sin(t))),
                      (s*(37.72+j*1.22)*cos(t),s*(D+(37.72+j*1.22)*sin(t))),.159,.09,lines)
                for tt in (9,29,64,78):
                    L((s*(36.5+j*1.22),s*(tt-D)),(s*(36.74+j*1.22),s*(tt-D)),.16,.09,gold)
        for s in (-1,1):
            L((36.5*s,0),(46.26*s,0),.161,.07,lines)
            # 弧形内圈的半圆区，标示跳高与投掷设施
            A(0,67*s,1.23,.154,lines,.09)
            L((-8,75*s),(8,75*s),.155,.07,lines)
            for u in (-1,1):
                L((0,67*s),(u*5,55*s),.157,.061,lines)
            if not art or s==-1:
                for t in (-1,1):
                    B(s*48.15,t*29,.111,2.65,7.7,.064,sand)
                    B(s*48.15,t*29,.175,2.43,7.48,.012,clay)
                    L((s*48.88,-25),(s*48.88,25),.169,.06,lines)
                    L((s*47.42,-25),(s*47.42,25),.169,.06,lines)
            for j in (-1,1):
                if art or s>0:mast(fr,s*(w/2-2),j*53,20,6,-s)
        if not art:
            for j in (-1,1):mast(fr,-48,j*60,20,6,1)
        else:
            nets(fr,0,0,108.3,184.2,2.4)
        patch(title+' | 足球及标线')
        w,l=34,52.5
        B(0,0,.118,72,111,.048,lawn[art][1])
        for j in range(14):
            B(0,-l+(j+.5)*7.5,.161,68,7.5,.021,lawn[art][j%2])
        z=.202
        for s in (-1,1):
            L((w*s,-l),(w*s,l),z,.145,lines)
            L((-w,s*l),(w,s*l),z,.145,lines)
            for wd,dep in ((20.16,16.5),(9.16,5.5)):
                yc=s*(l-dep)
                for u in (-1,1):
                    L((wd*u,yc),(wd*u,s*l),z,.132,lines)
                L((-wd,yc),(wd,yc),z,.132,lines)
            O(0,s*(l-11),.181,.17,.026,lines,16)
            tb=asin(5.5/9.15)
            aa=pi if s==1 else 0
            A(0,s*(l-11),9.15,z,lines,.127,aa+tb,aa+pi-tb,22)
            # 球门含背架和网线
            for u in (-1,1):
                x=3.66*u
                R((x,s*l,.16),(x,s*l,2.64),.066,white)
                R((x,s*l,2.64),(x,s*(l+.98),2.64),.039,white)
                R((x,s*(l+.98),2.64),(x,s*(l+2.06),.23),.042,white)
                R((x,s*l,.23),(x,s*(l+2.06),.23),.038,white)
                # 角旗
                ang=0 if u<0 and s<0 else pi/2 if u>0 and s<0 else pi if u>0 else 1.5*pi
                A(w*u,l*s,1,z,lines,.116,ang,ang+.5*pi,9)
                x=w*u
                O(x,s*l,.16,.034,1.66,gold,7)
                for i in range(3):
                    F([(x,s*l,1.82-i*.1),(x+.24,s*l+.088,1.78-i*.1),(x+.43,s*l+.09,1.76-i*.1),(x+.43,s*l+.09,1.66-i*.1),(x+.24,s*l+.088,1.68-i*.1),(x,s*l,1.72-i*.1)],gold if i==1 else logo)
            R((-3.66,s*l,2.64),(3.66,s*l,2.64),.066,white)
            R((-3.66,s*(l+.98),2.64),(3.66,s*(l+.98),2.64),.032,white)
            for j in range(1,33):
                x=-3.66+7.32*j/33
                R((x,s*(l+.98),2.64),(x,s*(l+2.06),.23),.009,white,4)
                R((x,s*l,2.64),(x,s*(l+.98),2.64),.009,white,4)
            for j in range(12):
                y=s*(l+2.06-j*.09);z0=.23+j*.201
                R((-3.66,y,z0),(3.66,y,z0),.009,white,4)
                for u in (-1,1):
                    R((u*3.66,s*l,z0),(u*3.66,y,z0),.009,white,4)
        L((-w,0),(w,0),z,.129,lines)
        A(0,0,9.15,z,lines,.128,0,2*pi,60)
        O(0,0,.181,.18,.026,lines,16)
        if art:
            for s in (-1,1):
                for u in (-1,1):
                    L((33*u,s*1.2),(33*u,s*51.2),.197,.082,gold)
                    L((-33,s*(26.2+25*u)),(33,s*(26.2+25*u)),.197,.082,gold)
                    L((33*u,s*15.2),(23*u,s*15.2),.197,.082,gold)
                    L((33*u,s*37.2),(23*u,s*37.2),.197,.082,gold)
                    L((23*u,s*15.2),(23*u,s*37.2),.197,.082,gold)
                L((0,s*1.2),(0,s*51.2),.197,.082,gold)
                A(0,26.2*s,5.5,.197,gold,.082)
    west=frame(300,1170)
    east=frame(829,627,-.232)
    stadium(west,True)
    stadium(east,False)

    def gym():
        # 主体育馆。两张银灰曲面围拢中央拱脊，东端伸出楔形挑檐，十条天窗。
        patch('体育馆 | 节点广场与入口')
        square=[(468,409),(533,370),(609,380),(664,416),(752,466),(862,451),(930,643),(937,763),(805,778),(751,780),(667,738),(634,649),(567,617),(489,625),(462,512)]
        poly(square,-.07,.11,brick)
        # 体育馆上空全景 + A01。红砖广场东西向成对白色窄带，按广场边缘裁切。
        for j in range(29):
            for offset in (-.56,.56):
                yy=455+j*11.36+offset
                cross=sorted(a+(c-a)*(yy-b)/(d-b) for (a,b),(c,d) in zip(square,square[1:]+square[:1]) if min(b,d)<=yy<max(b,d))
                if len(cross)==2:
                    lo=cross[0]+1.5;hi=min(cross[1]-1.5,690+max(0,yy-600)*.38)
                    if hi>lo:box((lo+hi)/2,yy,.041,hi-lo,.37,.009,shell)
        poly([(560,294),(765,294),(834,408),(704,423),(699,361),(560,356)],-.07,.113,tar)
        for j in range(7):
            x=608+j*20
            box(x,322,.044,.16,43,.008,concrete)
        _,B,R,O,F,P,T,L,A=frame(564,467,.038)
        for j in range(5):
            B(-3,49.4-j*.44,.04,34+j*.45,.44,.16*(j+1),concrete)
        B(-3,43.5,.035,36,8,.805,shell)
        B(-3,41,.835,32,1.65,3.95,dark)
        B(-3,43.5,4.8,33,6.85,.35,alu)
        for j in range(17):
            B(-19+2*j,41.86,.84,.096,.145,3.98,louvers)
        for j in range(9):
            O(-19+j*4,46.1,.84,.145,3.96,white)
        B(-3,46.73,5.125,11.6,.14,1.42,shell)
        T('体 育 馆',-3,46.985,5.86,1.48,logo)
        for j in range(2):
            for k in range(2):mast(frame(564,467),-34+j*70,51+k*9,6,2,1-j*2)
        def q(t,v,s,zoff=0):
            c=cos(t);sn=max(0.,sin(t))
            x=52.2*c+14.5*(max(0,c)**7)*(1-.06*v)
            y=s*(41.8*sn)*v
            z=5.2+23.4*(sn**1.18)-(11.6*sn**.95+1.1)*v**1.68
            return (x,y,z+zoff)
        def hull(t,s,z,offset=0):
            x,y,H=q(t,1,s)
            return (x*.9+offset*cos(t),y*.95+s*offset*sin(t),z if z is not None else H-.5)
        for side in (-1,1):
            patch('体育馆 | '+('北' if side<0 else '南')+'百叶幕墙与红墙')
            for j in range(72):
                ta,tb=j*pi/72,(j+1)*pi/72
                def wallpatch(za,zb,off,m):
                    v=[hull(ta,side,za,off),hull(tb,side,za,off),hull(tb,side,zb,off),hull(ta,side,zb,off)]
                    F(v if side<0 else v[::-1],m)
                wallpatch(.01,None,0,dark if j%3 else sky)
                wallpatch(.01,1.1,.09,concrete)
                R(hull(ta,side,.1,.12),hull(ta,side,None,.12),.09,white)
                if 8<=j<=19 or 52<=j<=63:
                    wallpatch(.95,None,.19,logo if j<=19 else alu)
                    for k in range(6):
                        z=1.65+k*1.23
                        if z+1<hull(ta,side,None)[2]:wallpatch(z,z+.5,.215,sky)
                else:
                    for k in range(22):
                        z=1.52+k*.63
                        if z+.1 < min(hull(ta,side,None)[2],hull(tb,side,None)[2]):
                            wallpatch(z,z+.182,.28,louvers)
                            F([hull(ta,side,z,.08),hull(ta,side,z,.32),hull(tb,side,z,.32),hull(tb,side,z,.08)],white)
                F([hull(ta,side,None),hull(tb,side,None),q(tb,1,side,-.48),q(ta,1,side,-.48)],concrete)
                if j%4==0:R(hull(ta,side,.1,.29),hull(ta,side,None,.29),.19,white,8)
            patch('体育馆 | '+('北' if side<0 else '南')+'曲面银顶与天窗')
            for j in range(90):
                t0,t1=j*pi/90,(j+1)*pi/90
                for k in range(15):
                    a,b=k/15,(k+1)/15
                    roof=[q(t0,a,side),q(t1,a,side),q(t1,b,side),q(t0,b,side)]
                    F(roof if side>0 else roof[::-1],alu)
                    if j in range(2,89,2):R(q(t0,a,side,.022),q(t0,b,side,.022),.042,steel,5)
                R(q(t0,1,side,-.18),q(t1,1,side,-.18),.41,louvers,10)
                R(q(t0,.962,side,.006),q(t1,.962,side,.006),.1,white)
                F([q(t0,1,side),q(t1,1,side),q(t1,1,side,-.52),q(t0,1,side,-.52)],louvers)
                if side==1:
                    R(q(t0,0,side,.08),q(t1,0,side,.08),1.39,alu,16)
                    R(q(t0,0,side,1.43),q(t1,0,side,1.43),.109,white)
            for k in range(-2,3):
                t=pi/2+k*.16
                for j in range(14):
                    a=.08+.68*j/14
                    b=.08+.68*(j+1)/14
                    roof=[q(t-.047,a,side,.22),q(t+.047,a,side,.22),q(t+.047,b,side,.22),q(t-.047,b,side,.22)]
                    F(roof if side>0 else roof[::-1],skylight)
                    for tt in (t-.047,t+.047):
                        R(q(tt,a,side,.22),q(tt,b,side,.22),.104,white)
                    if j%2==0:R(roof[0],roof[1],.061,white)
                    if j in (0,13):
                        v=a if j==0 else b
                        R(q(t-.047,v,side,.22),q(t+.047,v,side,.22),.117,white)
        patch('体育馆 | 南入口绿岛')
        for j in range(7):
            B(-20+j*5.8,55.7,.05,5.2,3.8,.4,sand)
            B(-20+j*5.8,55.7,.45,4.88,3.48,.2,lawn[0][1])
    gym()

    def stand(fr):
        _,B,R,O,F,P,T,L,A=fr
        patch('主体育场 | 西看台门厅与外廊')
        def back(y):return -91+30*(y/72)**2
        def start(y):return -54.-max(0.,abs(y)-52)*.15
        def rowx(y,f):return start(y)+(back(y)+4.2-start(y))*f
        def fascia(y):return 12.2-6.6*(abs(y)/70)**2
        def corridor(a,b,f,g,z,h,col):
            P([(rowx(a,f),a),(rowx(b,f),b),(rowx(b,g),b),(rowx(a,g),a)],z,h,col)
        # 28 个轴跨，中央拱廊较高，两翼渐降
        for j in range(28):
            ya,yb=-70+j*5,-65+j*5
            yc=(ya+yb)/2
            cap=fascia(yc)
            rear=back(yc)
            P([(start(ya),ya),(start(yb),yb),(back(yb)+.5,yb),(back(ya)+.5,ya)],.04,2.0,shell)
            P([(start(ya)-.12,ya),(start(yb)-.12,yb),(back(yb)+.35,yb),(back(ya)+.35,ya)],.13,1.56,dark)
            P([(start(ya),ya),(start(yb),yb),(back(yb)-1.5,yb),(back(ya)-1.5,ya)],2.04,.28,shell)
            if 2<=j<26:
                # 将平台后墙限制在最后一排下，保留完整的阶梯形内轮廓。
                corridor(ya,yb,.974,1.008,2.32,cap-3.05,shell)
                if j%4==0:
                    B(rear+4.1,yc,2.33,.87,3.22,4.2,dark)
                    B(rear+3.61,yc,2.33,.095,.1,4.2,louvers)
                else:
                    for k in range(3):
                        for i in range(3):
                            yy=yc+(k-1)*.72
                            B(back(yy)+3.97,yy,3.26+i*.86,.34,.34,.38,sky)
            P([(back(ya)-1.,ya),(back(yb)-1.,yb),(rowx(yb,.993),yb),(rowx(ya,.993),ya)],cap-.68,.69,shell)
            for edge in (ya,yb):
                if edge==yb and j<27:continue
                O(back(edge)+.4,edge,2.28,.418,fascia(edge)-2.41,white)
                O(back(edge)+.01,edge,.035,.18,2.1,white)
                if edge==ya:
                    if j not in (5,10,17,22):
                        for z in (.23,1.04):
                            R((back(ya)-1.26,ya,2.31+z),(back(yb)-1.26,yb,2.31+z),.046,steel)
                    for z in (.33,.68,1.06):
                        R((back(ya)-.73,ya,fascia(ya)+z),(back(yb)-.73,yb,fascia(yb)+z),.044,steel)
                R((back(edge)-1.26,edge,2.29),(back(edge)-1.26,edge,3.39),.055,steel)
                R((back(edge)-.73,edge,fascia(edge)-.09),(back(edge)-.73,edge,fascia(edge)+1.06),.056,steel)
            for g in (1.,2.,3.):
                B(rear+g,yc,cap-1.23,.18,.18,.56,steel)
                B(rear+g,yc,cap-1.28,.2,.2,.065,sun)
            if j in (5,10,17,22):
                # 沿看台曲率布置相向台阶，中央平台通往二层，保留架空梯腹。
                def slab(a,b,z,th,material):
                    P([(back(a)-1.38,a),(back(b)-1.38,b),(back(b)-5.32,b),(back(a)-5.32,a)],z,th,material)
                slab(ya,yb,1.99,.33,shell)
                for y in (ya,yc,yb):
                    O(back(y)-4.93,y,.035,.189,2.01,white)
                    R((back(y)-5.18,y,2.32),(back(y)-5.18,y,3.44),.047,steel)
                for z in (2.65,2.91,3.17,3.44):
                    R((back(ya)-5.18,ya,z),(back(yb)-5.18,yb,z),.045,steel)
                for side in (-1,1):
                    def stair(k,x,z=0.):
                        y=yc+side*(2.5+k*.342)
                        return back(y)-x,y,2.32-.162*k+z
                    for i in range(14):
                        slab(stair(i,0)[1],stair(i+1,0)[1],max(.036,2.32-.162*i-.335),min(.335,2.284-.162*i),concrete)
                    for x in (1.61,5.18):
                        for a,b in ((0,7),(7,14)):
                            R(stair(a,x,-.08),stair(b,x,-.08),.20,white,8)
                            for z in (.33,.59,.85,1.12):R(stair(a,x,z),stair(b,x,z),.043,steel)
                        for k in (0,3,7,10,13):
                            R(stair(k,x),stair(k,x,1.12),.047,steel)
            if abs(yc)>=64:continue
            for i in range(22):
                f=i/22;t=(i+1)/22
                z1=2.32+(cap-2.32)*t
                corridor(ya,yb,f,t,2.313,z1-2.313,concrete)
                for g in range(2):
                    yy=ya+g*2.5
                    if j%4==0 and g==0:continue
                    y0=yy+.12;y1=yy+2.38
                    corridor(y0,y1,f+.009,f+.037,z1,.28,chairs[(0 if i<9 else 2) if (j//4)%2==0 else 1])
                    corridor(y0,y1,f+.032,f+.038,z1+.27,.34,chairs[3 if i%7==0 else 1])
        patch('主体育场 | 西立面彩绘长卷与红色校名')
        # 依据体育馆上空全景还原二层连续彩绘的位置与主色，图案作几何概括。
        palette=[M('壁画碧蓝','#277f9d'),M('壁画水绿','#2d9d99'),M('壁画橙红','#c54b34'),M('壁画橙黄','#e6973f'),M('壁画深蓝','#345579')]
        def panel(y,d,out=1.31):
            return back(y)-out,y,fascia(y)+d
        for i in range(256):
            a=i*.5-64;b=a+.5
            F([panel(a,-.96),panel(a,.06),panel(b,.06),panel(b,-.96)],white)
            F([panel(a,.06),panel(a,1.25),panel(b,1.25),panel(b,.06)],palette[(i//16)%5])
            F([panel(a,.085+.48*(1+sin(a*.59)),1.33),panel(a,.06,1.33),panel(b,.06,1.33),panel(b,.085+.48*(1+sin(b*.59)),1.33)],palette[(i//16+2)%5])
            def wave(t):return .57+.38*sin(.59*t)
            F([panel(a,wave(a),1.345),panel(a,wave(a)+.1,1.345),panel(b,wave(b)+.1,1.345),panel(b,wave(b),1.345)],white)
            for v in (.01,1.26):R(panel(a,v),panel(b,v),.052,alu,6)
        for i,char in enumerate('广东外语外贸大学'):
            y=(i-3.5)*2.36
            T(char,*panel(y,-.46,1.465),1.09,logo,atan2(1,60*y/72**2))
        patch('主体育场 | 悬索弧顶、山墙与桁架')
        # 独立贝壳状看台屋面，东直弦西侧圆弧。
        def can(y,t):
            x=back(y)-2.8
            x2=-55.6-.048*abs(y)
            z=16.8+2.75*(y/73)**2+1.02*sin(pi*t)-.56*cos(y*pi/14)
            return (x*(1-t)+x2*t,y,z+4.9*t)
        def low(y,t):
            x,v,z=can(y,t)
            return x,v,z-2.36
        for j in range(72):
            a,b=-72+j*2,-70+j*2
            for k in range(8):
                u,v=k/8,(k+1)/8
                F([can(a,u),can(b,u),can(b,v),can(a,v)],canopy)
                if j%4==0:
                    R(can(a,u),can(a,v),.128,alu)
                    R(low(a,u),low(a,v),.115,white)
                    R(low(a,u),can(a,v),.068,white)
                    R(low(a,u),can(a,u),.061,white)
            for t in (0.,.5,1.):
                R(can(a,t),can(b,t),.26 if t in (0.,1.) else .082,alu,10)
                R(low(a,t),low(b,t),.15,white,8)
                R(low(a,t),can(b,t),.071,white)
                R(can(a,t),low(b,t),.071,white)
            if j%3==0 and abs(a)<70:
                x,y,z=low(a,0)
                O(back(y)+2.9,y,fascia(y)-.4,.29,2.47,steel)
                R((back(y)+2.9,y,fascia(y)+2),(x,y,z),.28,white)
                R((back(y)+2.9,y,fascia(y)+2),low(y,.4),.193,steel)
            if j%2==0:
                x,y,z=can(a,1)
                R((x,y,z),(x,y,z+2.87),.062,white)
                R((x,y,z+2.87),(x,y+4,can(a+4,1)[2]+2.87),.1,white)
                R((x,y,z),(x,y+4,can(a+4,1)[2]+2.87),.062,white)
        # 六道柳叶状采光带按 A01 可辨曲线分布在弧形灰顶，非西侧体育馆的条形天窗。
        for y0 in (-46,-30,-14,2,18,34):
            def leaf(t,side):
                y=y0-(1.53-.59*y0/46)*sin(t*pi)+side*.93*sin(pi*t)**.8
                x,y,z=can(y,.049+t*.898)
                return x,y,z+.208
            for i in range(24):
                a=i/24;b=(i+1)/24
                v=[leaf(a,-1),leaf(a,1),leaf(b,1),leaf(b,-1)]
                if i==0:v=v[1:]
                if i==23:v=v[:-1]
                F(v,petal)
                for side in (-1,1):R(leaf(a,side),leaf(b,side),.06,louvers)
                if i and i%3==0:R(leaf(a,-1),leaf(a,1),.031,steel)
        # 看台临场面与后门方向均设字架，穿孔网格沿曲面退让。
        for side in (-1,1):
            for z in (14.12,16.99):R((-94.14,0,z),(-94.14,side*6,z),.053,white)
            R((-94.14,side*6,14.12),(-94.14,side*6,16.99),.053,white)
            R((-94.14,side*6,14.12),low(side*6,0),.065,white)
            R((-94.14,side*6,16.99),can(side*6,0),.065,white)
            for z in (21.12,24.89):R((-55.19,0,z),(-55.19,side*20,z),.073,white)
            for y in (5,10,15,20):
                R((-55.19,side*y,21.12),(-55.19,side*y,24.89),.068,white)
                R((-55.19,side*y,21.12),low(side*y,1),.078,white)
                R((-55.19,side*y,24.89),can(side*y,1),.078,white)
        for sign in (-1,1):
            # 两座拉索桅杆
            tip=(-65.8,sign*70,38.7)
            R((-63,sign*68,.08),(-65,sign*69,30),.51,white,12)
            R((-65,sign*69,30),tip,.33,white,10)
            R((-66,sign*69.5,29),(-60,sign*69.5,29),.142,white)
            for k in range(4):
                R(tip,can(sign*(9+15*k),1),.053,steel)
                R(tip,can(sign*(9+15*k),0),.072,steel)
            for h in (-1,1):
                end=(-65+h*7,sign*79,1)
                R(tip,end,.09,steel)
                B(end[0],end[1],.06,2.1,2.1,1.5,concrete)
        T('体 育 场',-94.45,0,15.86,2.15,blue,pi/2)
        T('S T A D I U M',-94.27,0,14.61,.65,blue,pi/2)
        T('广东外语外贸大学体育场',-54.9,0,23.61,2.62,logo,-pi/2)
        T('GUANGDONG UNIVERSITY OF FOREIGN STUDIES STADIUM',-54.98,0,21.86,.74,logo,-pi/2)
    stand(east)

    # 南北球场群。以卫星图可见的场芯和方向定位，场地标准划线独立建面。
    def racket(x,y,tennis=True):
        fr=frame(x,y)
        _,B,R,O,F,P,T,L,A=fr
        w,d=(10.97,23.77) if tennis else (9.,18.)
        dw,dd=(18.55,35.7) if tennis else (14.7,24.7)
        B(0,0,-.06,dw,dd,.17,court)
        B(0,0,.107,w,d,.032,court3 if tennis else court2)
        z=.153
        for s in (-1,1):
            for a in (w/2,4.115) if tennis else (w/2,):
                L((s*a,-d/2),(s*a,d/2),z,.077,lines)
            L((-w/2,s*d/2),(w/2,s*d/2),z,.077,lines)
            sx,yc=(4.115,6.4) if tennis else (4.5,3)
            L((-sx,s*yc),(sx,s*yc),z,.077,lines)
            O(s*(w/2+.83),0,.11,.062,1.1 if tennis else 2.55,fence,8)
            if tennis:
                L((0,0),(0,s*6.4),z,.077,lines)
                L((0,s*d/2),(0,s*(d/2-.21)),z,.077,lines)
        if not tennis:L((-4.5,0),(4.5,0),z,.077,lines)
        ht=1.17 if tennis else 2.56
        for j in range(8):
            x0=(j-4)*(w+1.66)/8
            x1=(j-3)*(w+1.66)/8
            y0=ht-.127*(1-(j-4)**2/16)
            y1=ht-.127*(1-(j-3)**2/16)
            R((x0,0,y0),(x1,0,y1),.038,white,5)
            for k in range(6):
                a=k*.136
                F([(x0,0,y0-a-.018),(x1,0,y1-a-.018),(x1,0,y1-a-.005),(x0,0,y0-a-.005)],black)
            for k in range(7):
                a=x0+(x1-x0)*k/7;h=y0+(y1-y0)*k/7
                F([(a-.006,0,h-.84),(a+.006,0,h-.84),(a+.006,0,h),(a-.006,0,h)],black)
        if tennis:
            B(8.1,2,.114,.72,2.12,.47,white)
            B(8.1,-2,.114,.72,2.12,.47,white)
            B(8.1,0,2.27,1.54,6.17,.11,translucent)
            for yy in (-2.,2.):O(8.64,yy,.114,.068,2.16,steel,6)
    def basketball(x,y):
        fr=frame(x,y)
        _,B,R,O,F,P,T,L,A=fr
        B(0,0,-.05,17.73,31.55,.158,court)
        B(0,0,.1,15,28,.038,court4)
        z=.159
        for s in (-1,1):
            B(0,s*11.1,.138,4.9,5.8,.011,brick)
            L((-7.5,s*14),(7.5,s*14),z,.09,lines)
            L((7.5*s,-14),(7.5*s,14),z,.09,lines)
            L((-2.45,s*8.2),(2.45,s*8.2),z,.085,lines)
            for k in (-1,1):
                L((2.45*k,s*8.2),(2.45*k,s*14),z,.075,lines)
                L((6.6*k,s*11.01),(6.6*k,s*14),z,.075,lines)
            t0=.21+(pi if s==1 else 0)
            A(0,s*12.425,6.75,z,lines,.084,t0,t0+pi-.42,30)
            A(0,s*8.2,1.8,z,lines,.077,n=22)
            A(0,s*12.425,1.25,z,lines,.076,pi if s==1 else 0,2*pi if s==1 else pi,16)
            B(0,s*15.09,.11,.77,1.04,.42,hoop)
            R((0,s*15.09,.54),(0,s*15.09,2.59),.107,hoop)
            for i in (-1,1):
                R((0,s*15.09,1.65),(.43*i,s*12.84,3.23),.069,hoop)
                R((0,s*15.09,2.59),(.43*i,s*12.84,3.55),.062,hoop)
            B(0,s*12.82,3.005,1.83,.089,1.085,louvers)
            for u in (-1,1):
                B(u*.3,s*12.767,3.15,.032,.012,.45,white)
                B(0,s*12.767,3.375+.225*u,.63,.012,.032,white)
            B(0,s*12.7,3.15,.17,.25,.065,logo)
            for j in range(12):
                a=j*pi/6;b=a+pi/6
                p=(.229*cos(a),s*12.425+.229*sin(a),3.19)
                R(p,(.229*cos(b),s*12.425+.229*sin(b),3.19),.02,logo,5)
                if not j%2:
                    R(p,(.163*cos(a),s*12.425+.163*sin(a),2.81),.009,white,4)
        L((-7.5,0),(7.5,0),z,.092,lines)
        A(0,0,1.8,z,lines,.082,n=28)
    patch('硬地网球 | 双打场群')
    for x in (345,379,413,447):racket(x,774)
    for x in (345,379,413,447,481,515):racket(x,846)
    for x,y,w in ((396,774,75.1),(430,846,112.85)):
        fr=frame(x,y)
        nets(fr,0,0,w,36.45,3.45)
        for s in (-1,1):
            for t in (-1,1):mast(fr,s*(w/2+.29),t*13,10,2,-s)
    patch('篮球场 | 南区与泳池西侧')
    for j in range(6):basketball(228+j*33,1368)
    for x in (261,294):
        for y in (1426,1484):basketball(x,y)
    for y in (846,904,962):basketball(309,y)
    for x,y,w,d in ((310.5,1368,109.1,31.9),(277.5,1455,36.45,63.59),(309,904,18.42,95.65)):
        fr=frame(x,y)
        nets(fr,0,0,w,d,2.69)
        for s in (-1,1):
            for t in (-1,1):mast(fr,s*(w/2+.31),t*(d/2-3),9.8,2,-s)
    patch('排球场 | 南区与泳池西侧')
    for x in (329,356,383):
        for y in (1423,1469):racket(x,y,False)
    for y in (899,962):racket(273,y,False)
    nets(frame(356,1446),0,0,45.3,50.66,2.95)
    nets(frame(273,930.5),0,0,16.2,60.2,2.95)
    for yy in (1425,1466):mast(frame(356,yy),23.61,0,10,3,-1)
    for j in range(2):
        B=frame(332+j*39,1512)[1]
        B(0,0,-.035,20.81,17.2,.161,tar)
        B(0,0,.126,13.4,6.1,.014,court3)
        for s in (-1,1):
            B(s*6.7,0,.14,.055,6.1,.016,lines)
            B(0,s*3.05,.14,13.4,.055,.016,lines)
        B(0,0,.14,.142,6.28,1.33,fence)
        B(0,0,1.47,.148,6.29,.056,lines)

    patch('游泳场 | 双池、分道与出发台')
    _,B,R,O,F,P,T,L,A=frame(397.5,939.9)
    # 俯视贴图和实际网格共用这份坐标与绘制顺序。贴图的 +Y 指北。
    plan = []
    def surface(x,y,z,w,d,h,c):
        B(x,y,z,w,d,h,c)
        plan.append((x,-y,w,d,c))
    surface(0,0,-.05,84.5,61,.185,tile)
    for i in range(-10,11):
        surface(i*4,0,.135,.034,60,.01,concrete)
    for i in range(-7,8):surface(0,i*4,.135,84,.034,.011,concrete)
    for j,xx in enumerate((-17.42,18.43)):
        surface(xx,0,.146,26.62,51.66,.075,white)
        surface(xx,0,.209,25.64,50.65,.023,sky)
        surface(xx,0,.222,25,50,.016,pool if j else pool3)
        for i in range(10):
            x=xx-11.25+i*2.5
            surface(x,0,.238,.174,46.2,.015,pool2 if j else dark)
            for s in (-1,1):
                surface(x,s*23.09,.239,1.16,.23,.014,pool2 if j else dark)
                B(x,s*25.44,.222,.26,.34,.43,steel)
                B(x,s*25.38,.651,.68,.63,.126,white)
                B(x,s*25.38,.775,.6,.57,.033,hoop)
            if i>0:
                for k in range(10):
                    y=-22.5+k*5
                    rope=logo if k in (0,9) else (gold if i==5 else (white if k%2 else hoop))
                    R((x-1.25,y-2.5,.27),(x-1.25,y+2.5,.27),.046,rope)
                    plan.append((x-1.25,-y,.092,5,rope))
        for s in (-1,1):
            for y in (-19,0,19):
                for k in (-1,1):
                    R((xx+s*12.82,y+k*.31,.24),(xx+s*12.82,y+k*.31,1.07),.032,steel)
                    R((xx+s*12.82,y+k*.31,1.07),(xx+s*12.12,y+k*.31,.25),.031,steel)
    patch('游泳场 | 膜结构与附属用房')
    for i in range(4):
        y=-25+12.5*i
        for a in range(8):
            for b in range(8):
                def sheet(u,v):
                    return (.24+(u-.5)*(8.13-1.19*sin(pi*v)),y+v*12.5,4.15+1.08*(1-u*2)*(1-v*2))
                F([sheet(a/8,b/8),sheet(a/8,(b+1)/8),sheet((a+1)/8,(b+1)/8),sheet((a+1)/8,b/8)],translucent)
        for s in (-1,1):
            O(.24+4.06*s,y,.146,.115,5.12,white,8)
            if i==3:O(.24+4.06*s,y+12.5,.146,.115,5.12,white,8)
            R((.24+4.06*s,y,5.17),(.24+4.06*s,y+12.5,3.06),.044,steel)
    B(36.91,0,.146,8.76,50.61,3.82,shell)
    B(36.91,0,3.96,9.51,51.39,.31,alu)
    B(32.5,0,1.23,.15,48,2.15,sky)
    for k in range(18):B(32.38,-24+48*k/17,.18,.19,.172,3.7,white)
    B(20.2,33.4,.02,37.1,7.15,3.05,shell)
    for j in range(11):B(3.8+j*3.2,37.01,.87,2.2,.152,1.6,sky)
    for s in (-1,1):
        F([(x,33.4+dy,z) for x,dy,z in ((1,0,4.36),(39.4,0,4.36),(39.4,4*s,3.09),(1,4*s,3.09))],court)
    # 东池南侧横向浅色条带按活动遮阳构架表达，形式及高度待核实。
    for side in (4.42,31.68):
        B(side,11.82,4.52,.23,14.97,.31,steel)
        for y in (4.54,11.82,19.1):
            O(side,y,.18,.14,4.5,white,8)
    for j in range(7):
        y=4.54+2.08*j
        for side in (-1,1):
            xa=4.42;xb=31.68
            F([(xa,y+1,5.15),(xb,y+1,5.15),(xb,y+1+.94*side,4.82),(xa,y+1+.94*side,4.82)],louvers if side>0 else white)
        R((4.42,y,4.82),(31.68,y,4.82),.1,steel)
    nets(frame(397.5,939.9),0,0,84.57,61.17,2.14)
    for x in (-38.,33.):
        for y in (-28.,28.):mast(frame(397.5,939.9),x,y,9,3,1 if x<0 else -1)
    return plan
pool_plan=build_gdufs_sports()

