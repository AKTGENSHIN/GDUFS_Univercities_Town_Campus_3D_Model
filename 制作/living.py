# 广外大学城校区生活区，A01 影像地面投影，像素坐标平面与米制高度。
# 历史楼栋编号参照 A05，阳台重复单元参照 G01/G02。
# 航摄中屋檐向西北偏离首层，宿舍估算东移 11 px、南移 8 px。
def build_living():
    import math as m
    from random import Random
    rng = Random(25325)
    pi=m.pi
    east='生活区｜北苑与师苑'
    south='生活区｜南苑'
    plaza='生活区｜食堂和公共建筑'
    gardens='生活区｜院路与附属'
    def paint(n,k,rough=.73,metal=0,noise=.09):
        return mat('生活区 · '+n, k, rough=rough,metal=metal,noise=noise)
    brick=paint('陶土色面砖','#c28066',noise=.17)
    brick2=paint('暖红面砖','#b37157',noise=.18)
    stone=paint('浅灰马赛克','#c4c7c4',noise=.12)
    cream=paint('暖白瓷砖','#e9e3d5',noise=.1)
    white=paint('浅色挑檐','#f1eee4')
    parapet=paint('浅灰檐边','#cfcec6')
    grey=paint('夹层与雨棚','#8b9696')
    roof=paint('混凝土天面','#b6ab96',noise=.24)
    roof2=paint('修缮后天面','#d7cfbb',noise=.13)
    roof3=paint('深灰卷材天面','#656769',noise=.22)
    dormroof=paint('灰色隔热面层','#868580',noise=.21)
    turquoise=paint('宿舍端廊蓝绿栏杆','#25848a',.38,.17,.045)
    canopy=paint('文采园彩钢瓦','#3878a3',.43,.36,.07)
    slab=paint('花岗石踏步','#b7b4a9',noise=.2)
    wallgrey=paint('架空层墙面','#8c928c')
    lightwell=paint('阳台背墙','#697a7c')
    vent=paint('机箱格栅','#586968',.54,.23)
    frame=paint('铝框','#5b676a',.42,.48,.02)
    satin=paint('栏杆铝合金','#d0d6d5',.36,.54,.01)
    silver=paint('白色栏杆','#dce0dc',.42,.28,.02)
    glass=paint('阳台深窗','#263f48',.25,.25,.015)
    pane=paint('浮法玻璃','#577681',.21,.28,.018)
    tint=paint('反光玻璃','#819ca0',.19,.28,.01)
    blue=paint('蓝灰幕墙','#4b788d',.18,.33,.01)
    red=paint('活动中心红色铝板','#b22b29',.44,.2,.04)
    wine=paint('红板凹缝','#772522',.53,.1,.03)
    paving=paint('陶砖地坪','#bd9f8c',noise=.22)
    path=paint('灰色透水砖','#aea99e',noise=.18)
    green=paint('植床','#628348',noise=.26)
    darkgreen=paint('树篱','#45693a',noise=.31)
    timber=paint('室外木椅','#936346',noise=.19)
    drain=paint('灰色落水管','#9da4a2',.6,.12)
    sand=paint('压顶石','#c3bdac')
    inks=paint('深色字体','#473733')
    navy=paint('蓝色座牌','#234968')
    whiteText=paint('白色标识','#f8f0d9')
    tiles=[glass,pane,glass,glass,lightwell,pane,tint]
    class Local:
        def __init__(self,x,y,a=0):
            self.x=x
            self.y=y
            self.a=a
            self.c=m.cos(a)
            self.s=m.sin(a)
        def p(self,x,y):
            return self.x+self.c*x-self.s*y, self.y+self.s*x+self.c*y
        def B(self,x,y,z,w,d,h,c,a=0):
            # Street-facing paths, plinths and lowest supports extend into turf.
            if -.06<z<.16 and (c in (path,paving) or h>1.2):
                h+=z+.08
                z=-.08
            box(*self.p(x,y),z,w,d,h,c,self.a+a)
        def C(self,x,y,z,r,h,c,n=10):
            cyl(*self.p(x,y),z,r,h,c,n)
        def P(self,pts,z,h,c):
            poly([self.p(x,y) for x,y in pts],z,h,c)
        def L(self,p,q,r,c,n=6):
            beam((*self.p(*p[:2]),p[2]),(*self.p(*q[:2]),q[2]),r,c,n)
        def side(self,x,y,a=0):
            return Local(*self.p(x,y),self.a+a)
        def text(self,t,x,y,z,size,c):
            label(t,(*self.p(x,y),z),size,c,self.a)
        def panel(self,x,y,z,w,h,c):
            a,b=self.p(x-w/2,y),self.p(x+w/2,y)
            face([(*a,z),(*b,z),(*b,z+h),(*a,z+h)],c)
    def curtain(F,w,h,z0=0,bay=3.25,step=1.45,g=blue):
        # In-plane transoms with three-dimensional vertical mullions.
        n=max(2,round(w/bay))
        F.B(0,-.14,z0,w,.24,h,frame)
        for i in range(n):
            x=(i+.5)*w/n-w*.5
            F.panel(x,.03,z0+.08,w/n-.15,h-.16,rng.choice((g,g,g,g,pane,tint)))
        for i in range(n+1): F.B(i*w/n-w/2,.1,z0,.118,.15,h,satin)
        nh=max(1,round(h/step))
        for j in range(nh+1):
            F.B(0,.15,z0+j*h/nh,w,.13,.065,satin)
    def walks(points,width=4,z=.052,finish=path):
        # Above the grass and below the road surface, including at junctions.
        z=-.03+.2*(z-.05)
        for a,b in zip(points,points[1:]):
            wall(a,b,-.075,width,z+.075,finish)
        for a in points[1:-1]:
            cyl(*a,-.074,width/2,z+.0755,finish,10)
    def raised_bed(x,y,w,d,ang=0):
        box(x,y,-.073,w,d,.443,sand,ang)
        box(x,y,.37,w-.78,d-.78,.09,green,ang)
        box(x,y,.46,w-1.08,d-1.08,rng.uniform(.21,.47),darkgreen,ang)
    def headhouse(F,x,y,w,d,z):
        F.B(x,y,z,w,d,1.8,parapet)
        F.B(x,y,z+1.8,w+.7,d+.7,.16,white)
        F.B(x,y+d/2+.05,z+.08,1.62,.15,1.65,vent)
        F.B(x,y-d/2-.05,z+1.1,w*.56,.12,.5,frame)
    def handrail(R,length,z0,z1=None,n=0):
        if z1==None:z1=z0
        count=n or max(2,round(length/3.35))
        for i in range(count+1):
            R.C(0,length*i/count,z0+(z1-z0)*i/count,.071,1.04,satin,6)
        for h in (.31,.53,.75,1.02):
            R.L((0,0,z0+h),(0,length,z1+h),.064 if h>1 else .041,silver)
    def steps(F,w,run,z,h,n,c=slab):
        # Start at low end. Flight rises towards negative local Y.
        base=min(z-.02,-.078) if z<.2 else z-.02
        for i in range(n):
            F.B(0,-(i+.5)*run/n,base,w,run/n+.015,z+h*(i+1)/n-base,c)
        for i in (-1,1):
            handrail(F.side(i*(w/2-.23),-run),run,z+h,z)
        if w>12:handrail(F.side(0,-run),run,z+h,z)
    def ac_unit(F,x,y,z):
        F.B(x,y,z,1.62,.66,.57,stone)
        F.panel(x-.17,y+.34,z+.06,1.05,.45,vent)
        for dh in (.2,.33,.45):
            F.panel(x-.17,y+.347,z+dh,1.05,.031,stone)

    floor0=3.62
    storey=3.21
    top=floor0+6*storey
    # G01、G02 的晒台两侧有实墙，栏杆止于墙边。用独立随机数避免改动院落绿化。
    life=Random(260831)
    diode=paint('门禁指示灯','#54c793',.28,.14)
    reader=paint('刷卡面板','#152a32',.28,.19)
    laundry=[paint('晾晒 · '+name,col) for name,col in (
        ('雾蓝','#729bb1'),('靛青','#334a60'),('亚麻','#d8cfb5'),
        ('豆绿','#839b83'),('浅灰','#d7e1e0'),('砖红','#b26759'))]
    def balcony(F,x,z,width,exterior):
        # 水平尺寸为 A01 像素。扶手插入左右墙端，立杆在扶手内侧。
        for h in (.70,1.03,1.39):
            F.B(x,.047,z+h,width+.09,.094,.043 if h<1.2 else .062,silver)
        for t in (-.24,.24):
            F.B(x+width*t,-.015,z+.373,.076,.092,1.044,satin)
        if exterior and life.random()<.27:
            F.B(x,-.66,z+2.56,width+.06,.073,.042,satin)
            for dx in life.sample((-.28,0,.28),life.choice((1,2,2,3))):
                u=x+dx*width
                hue=life.choice(laundry)
                drop=life.uniform(.54,.98)
                # 带折痕的两段布面搭上晾杆，末端高于花槽。
                for t in (-1,1):
                    face([(*F.p(u,-.576),z+2.58),(*F.p(u+.42*t,-.654),z+2.58),
                          (*F.p(u+.44*t,-.705),z+2.58-drop),(*F.p(u,-.603),z+2.54-drop)],hue)

    def apt_facade(F,w,clay,exterior=True,shade=0,split=False):
        # Paired recessed drying balconies with a projecting utility wall.
        count=round((w-5)/13.15)
        bay=(w-5)/count
        F.B(0,-2.13,floor0,w,.6,top-floor0,lightwell)
        for i in range(count+1):
            x=(i-count/2)*bay
            if not i%3 and exterior:
                F.C(x,.222,floor0,.104,top-floor0,drain,8)
                for k in range(6):
                    F.C(x,.222,floor0+k*storey+.49,.143,.075,satin,8)
            F.B(x,-.94,floor0,.47,2.05,top-floor0,cream if i%3 else clay)
            F.B(x,-.56,.09,.88,1.03,floor0-.09,parapet)
        for i in range(count):
            x=(i+.5-count/2)*bay
            core_color=clay if (i+shade)%3==0 else (stone if (i+shade)%3==1 else grey)
            cw=bay*.38
            F.B(x,-.79,floor0+.025,cw,1.85,top-floor0-.05,core_color)
            for k in range(6):
                z=floor0+k*storey
                # 成对小气窗与中间浅色瓷砖，避免原先一整块无开口白板。
                for s in (-1,1):
                    u=x+s*cw*.273
                    F.panel(u,.144,z+1.37,cw*.26,.68,glass)
                    F.B(u,.233,z+1.338,cw*.287,.202,.075,white)
                    F.B(u,.175,z+2.19,.69,.132,.36,cream)
                    F.panel(u,.302,z+2.24,.51,.26,vent)
                    F.panel(u,.365,z+2.34,.51,.041,satin)
                F.B(x,.20,z+1.39,.98,.184,.64,cream)
                for s in (-1,1):
                    xm=x+s*bay*.342
                    lo=cw/2
                    hi=bay*.5-.235
                    balcony(F,x+s*(lo+hi)/2,z,hi-lo,exterior)
                    F.panel(xm,-1.81,z+.19,bay*.24,2.34,rng.choice(tiles))
                    F.panel(xm,-1.79,z+.19,.098,2.32,grey)
                    F.panel(xm,-1.775,z+2.,bay*.24,.06,silver)
                # 2026 暑期六栋整体改造并配分体空调。外机数量与托架位置属估算。
                if exterior and (split or (i+k)%3==0):
                    ac_unit(F,x,.445,z+.49)
                    for off in (-.59,.59):
                        F.B(x+off,.43,z+.423,.104,.69,.072,frame)
                if exterior and rng.random()<.19:
                    F.B(x+bay*.35,-.67,z+.36,1.3,1.05,.35,timber)
                    F.B(x+bay*.35,-.67,z+.7,1.44,1.13,.32,green)
        for k in range(6):
            z=floor0+k*storey
            F.B(0,-1.05,z,w+1,2.83,.32,cream)
            F.B(0,-.92,z+.32,w+1,2.64,.067,white)
        for s in (-1,1):
            F.B(s*(w/2-1),-.94,floor0,2.32,2.15,top-floor0,clay)
            for k in range(6):
                F.panel(s*(w/2-1),.15,floor0+k*storey+1.13,1.01,1.21,glass)
    def dorm_bar(x0,x1,cy,number,clay,front=1,renewed=False):
        w=x1-x0-3.25
        X=(x0+x1)*.5
        F=Local(X,cy)
        F.B(0,0,.035,w+4,20,.146,path)
        # Leave both ends open at street level. The centre retains a glazed lobby.
        podium=.56*w
        F.B(0,0,.181,podium,10.32,floor0-.142,wallgrey)
        F.B(0,0,floor0-.25,w,14.95,.27,cream)
        for u in (-.466,-.383,-.317,.317,.383,.466):
            for v in (-3.63,3.63):
                F.B(u*w,v,.14,.96,.96,floor0-.35,cream)
            F.B(u*w,0,floor0-.54,.93,13.8,.34,parapet)
        F.B(0,0,floor0,w,12.44,top-floor0,stone)
        for s in (1,-1):
            B=F.side(0,s*8,0 if s==1 else pi)
            apt_facade(B,w,clay,s==front,number%3,number==6)
            B.B(0,-2.8,.373,podium,.19,2.66,frame)
            panes=round(podium/5.)
            for j in range(panes):
                x=((j+.5)/panes-.5)*podium
                B.panel(x,-2.689,.57,podium/panes-.28,2.21,rng.choice(tiles))
                B.panel(x,-2.67,.57,.15,2.21,stone)
            B.B(0,-2.6,3.0,w-.38,1.04,.49,clay)
        for s in (1,-1):
            end=F.side(s*w/2,0,-s*pi/2)
            # A full-height terracotta gable with open corner landings.
            end.B(1.98,-.59,floor0,12.22,1.83,top-floor0,clay)
            end.B(-7.68,-.61,floor0,.84,1.88,top-floor0,clay)
            end.B(-5.69,.35,floor0,3.15,.08,top-floor0,glass)
            end.B(-4.06,.43,floor0,.29,.94,top-floor0,white)
            end.B(-7.31,.43,floor0,.29,.94,top-floor0,white)
            end.B(0,0,floor0-.4,16.35,.86,.41,cream)
            for t in (-7.34,0,7.34):
                end.B(t,-.27,.12,.86,.88,floor0-.2,cream)
            for i in range(6):
                z=floor0+i*storey
                end.B(-5.68,.66,z,3.63,1.03,.35,white)
                for dz in (.56,.8,1.04,1.29):
                    end.B(-5.68,1.03,z+dz,3.39,.134,.081,turquoise)
                for dx in (-1.48,0,1.48):
                    end.B(-5.68+dx,1.03,z+.31,.09,.14,1.04,silver)
            if s==1:
                end.B(2.16,.32,top-5.25,5.35,.24,2.9,cream)
                end.text(str(number),2.16,.481,top-3.83,1.73,navy)
        # Roof eave, parapets and seam strips.
        F.B(0,0,top-.1,w+3.25,19.61,.37,white)
        F.B(0,0,top+.27,w+2.8,18.46,.104,roof2 if renewed else dormroof)
        for s in (-1,1):
            F.B(0,9.24*s,top+.3,w+3.07,.25,.27,parapet)
            F.B(s*(w*.5+1.42),0,top+.3,.26,18.31,.28,parapet)
        if not renewed:
            for i in range(1,round(w/13)):
                F.B((i/round(w/13)-.5)*w,0,top+.371,.11,18.24,.019,grey)
            if number in (1,2,3,4,5,6):
                x=front*(-.164 if number<5 else .164)*w
                F.B(x,0,top+.377,w*.56,15.8,.054,roof3)
                for k in range(12):
                    F.B(x-w*.255+k*w*.046,0,top+.43,.09,15.8,.025,stone)
        headhouse(F,.27*w*front,1,8.2,6.3,top+.375)
        for j in range(3):
            F.B(-.3*w*front+3.6*j,3.2,top+.38,2.81,2.42,.7,parapet)
            F.B(-.3*w*front+3.6*j,3.2,top+1.08,2.24,1.93,.042,vent)
    def crosswing(x,ya,yb,clay):
        d=yb-ya
        cy=(ya+yb)*.5
        F=Local(x,cy)
        F.B(0,0,.06,16,d,.107,paving)
        F.B(0,0,.166,7,d,floor0-.166,wallgrey)
        F.B(0,0,floor0,11.15,d,top-floor0,clay)
        for s in (-1,1):
            B=F.side(s*5.62,0,-s*pi/2)
            n=max(3,round(d/6.5))
            for i in range(n+1):
                x=(i/n-.5)*d
                B.B(x,1.9,.1,.5,.59,top-.11,cream)
            for k in range(6):
                z=floor0+k*storey+.14
                B.B(0,1,z-.14,d+1,2.7,.35,cream)
                B.B(0,2.19,z+.21,d,.25,.41,cream)
                B.B(0,2.14,z+1.18,d,.11,.068,satin)
                B.B(0,2.14,z+.94,d,.11,.046,satin)
                for i in range(n):
                    x=((i+.5)/n-.5)*d
                    B.panel(x,0,z+.34,d/n-.96,1.79,rng.choice(tiles))
                    B.panel(x,.04,z+.34,.11,1.79,stone)
                    B.panel(x,2.225,z+.61,.11,.57,silver)
        F.B(0,0,top-.035,17.65,d+.52,.29,cream)
        F.B(0,0,top+.254,16.98,d+.36,.113,roof2 if clay==brick and 2370<cy<2740 else dormroof)
    def dorm(number,y,north,southern,cross,length=56):
        zone='北苑' if number<7 else '南苑'
        cat=east if number<7 else south
        begin(cat,zone+' '+str(number).zfill(2)+' 栋 · 双排宿舍与连廊')
        clay=brick if number in (1,2,5,6,7,8,9,11,13) else brick2
        cy=y+length*.5
        dorm_bar(*north,y,number,clay,-1,number in (6,7,8))
        dorm_bar(*southern,y+length,number,clay,1,number in (6,7,8))
        for x in cross:
            crosswing(x,y+8.4,y+length-8.4,clay)
        # Faced entry and covered passage.
        s=1 if number in (1,2,3,4,7,8) else -1
        ent=Local(cross[1 if s>0 else 0]+8*s,cy,-s*pi/2)
        ent.B(0,-.42,.12,12,1.36,3.2,stone)
        # 2025 校方宿舍道闸维保公告确认两校区刷卡门禁，双通道及读卡器为外观估算。
        # 保留原有背景随机序列，入口中心改为退进暗廊，两边保留玻璃值班窗。
        ent.B(0,.31,.12,9.68,.16,2.72,reader)
        for side in (-1,1):
            u=3.63*side
            ent.B(u,.49,.15,2.28,.29,.73,parapet)
            for dx in (-.56,.56):
                ent.panel(u+dx,.46,.88,1.03,1.61,rng.choice((blue,blue,blue,blue,pane,tint)))
            for x in (2.51,3.62,4.76):
                ent.B(side*x,.535,.87,.095,.16,1.69,satin)
            ent.B(u,.54,2.52,2.32,.19,.104,satin)
            ent.B(u,.61,.82,2.39,.31,.083,white)
            ent.B(side*2.41,.55,.11,.16,.34,2.58,frame)
            ent.B(side*1.19,1.94,2.845,1.38,.43,.09,whiteText)
        ent.B(0,.53,2.65,9.6,.3,.23,frame)
        # 柜体长约 1.2 米，净通行宽约 1 米。两条通道的翼板按收回状态处理。
        for x in (-2.34,0,2.34):
            ent.B(x,2.03,.10,.45,2.12,.115,frame)
            ent.B(x,2.03,.21,.41,2.05,.84,satin)
            ent.B(x,2.03,1.045,.45,2.09,.077,frame)
            ent.B(x,2.62,1.113,.35,.62,.044,reader)
            ent.B(x,2.73,1.151,.21,.085,.035,diode)
            ent.panel(x,3.125,.74,.285,.20,reader)
            ent.panel(x,3.182,.816,.194,.051,diode)
        ent.B(0,1.23,2.92,13,4.91,.33,navy)
        ent.B(0,1.25,3.25,13.23,4.96,.09,white)
        ent.B(0,3.7,2.82,9,.18,.7,navy)
        ent.text(zone+' '+str(number)+' 栋',0,3.924,3.16,.46,whiteText)
        for i in (-1,1):
            ent.B(i*6,2.9,.06,.56,.74,2.89,stone)
        ent.B(0,10,.024,13,23,.086,path)
        x0,x1=cross
        gap=x1-x0-16
        mid=(x0+x1)/2
        # Raised garden beds and perimeter walkway between both wings.
        box(mid,cy,-.08,gap+1.4,length-17,.155,path)
        for s in (-1,1):
            raised_bed(mid+(gap*.25-1)*s,cy,gap*.5-9,length-28)
            box(mid,cy+(length*.5-12.3)*s,.079,gap-2,1.33,.034,paving)
            if 'plant' in globals():
                u=mid+(gap*.25-1)*s
                plant('tree',u,cy-4*s,.82+.05*(number%3),s*.74,.46)
                for i in (-1,0,1):
                    plant('pink' if i==0 else 'bush',u+4*i,cy+6*s,.68,s*.34,.51)
        box(mid,cy,.074,3.6,length-18,.039,slab)
        if number!=8:
            raised_bed(mid,y-12.87,min(62,gap+8),3.1)
        if number!=7:
            raised_bed(mid,y+length+12.87,min(62,gap+8),3.1)
        if number in (7,8):
            # 原先的通长花台会挡住后场通道，缩短后移到东侧进场路两边。
            begin(gardens,'南苑场边花台 · '+str(number)+' 栋侧')
            raised_bed(399,court_y+(-7.8 if number==7 else 7.8),23,3.1)

    # bar endpoints, northern axis, southern axis, and cross-wing centerlines in A01 pixels.
    # A01 屋顶轮廓及 A02 生活区图，增加两翼之间的场边退距。
    y7,y8=2543,2667
    court_y=(y7+59+y8)/2
    dorm(1,1939,(350,476),(363,488),(386,457))
    dorm(2,2056,(380,496),(393,506),(412,480))
    dorm(3,2171,(407,533),(420,546),(444,513))
    dorm(4,2288,(416,542),(430,555),(454,525))
    dorm(5,2405,(629,745),(617,732),(648,717))
    dorm(6,2520,(591,706),(578,692),(609,678))
    dorm(7,y7,(333,436),(321,451),(346,424),59)
    dorm(8,y8,(290,405),(270,386),(304,376),56)
    dorm(9,2668,(493,623),(482,610),(515,589),59)
    dorm(10,2668,(641,771),(628,759),(663,738),59)
    dorm(11,2790,(401,530),(389,518),(422,495),59)
    dorm(12,2790,(548,709),(535,666),(570,643),59)
    dorm(13,2911,(395,595),(383,512),(417,489),59)
    begin(south,'南苑 08 栋 · 南翼')
    # 保持最南翼与主路的退距，只缩短连接北侧两排的连廊。
    dorm_bar(259,361,2778,8,brick,1,True)
    crosswing(287,y8+56+8.4,2778-8.4,brick)

    def badminton():
        # A01 可见南苑的青绿色条带，四片并列及具体位置按用户反馈。
        # 在球场局部用米工作，避免东西、南北不同的像素比例改变场地尺寸。
        sx,sy=.552253,.54912
        level=.015
        def p(x,y,z):
            return (344+x/sx,court_y+y/sy,level+z)
        def panel(x0,x1,y0,y1,c):
            face([p(x0,y0,0),p(x0,y1,0),p(x1,y1,0),p(x1,y0,0)],c)
        def rod(u,v,r,c,n=6):
            beam(p(*u),p(*v),r/.55,c,n)
        jade=paint('羽毛球场 · 青绿面层','#397f68',noise=.085)
        border=paint('羽毛球场 · 缓冲区','#638f75',noise=.095)
        stripe=paint('羽毛球场 · 白色界线','#f3f5e6',noise=.02)
        steel=paint('羽毛球场 · 网柱','#276280',.36,.32)
        cord=paint('羽毛球场 · 深色网绳','#343130',.86)
        tape=paint('羽毛球场 · 网带','#efeee3')
        begin(gardens,'南苑羽毛球场 · 场边走道与排水沟')
        # 东侧接生活区主路。南北两侧各留 2 米以上步道，避开比赛范围。
        for side in (-1,1):
            panel(-21.5,21.5,*sorted((side*9.25,side*11.35)),path)
            panel(*sorted((side*18.3,side*21.5)),-9.25,9.25,paving)
            for j in range(30):
                x=-18.3+j*1.22
                panel(x,x+1.2,*sorted((side*9,side*9.25)),slab)
                panel(x+1.2,x+1.22,*sorted((side*9,side*9.25)),frame)
            panel(-18.3,18.3,*sorted((side*8,side*9)),border)
            panel(*sorted((side*18,side*18.3)),-8,8,border)

        for i in range(4):
            mid=(i-1.5)*9
            begin(south,'南苑羽毛球场 %02d · 单双打界线与球网'%(i+1))
            # 13.40 × 6.10 米，以白线外沿为界。漆面与底色共边共高，不叠面。
            xx=(-4.5,-3.05,-3.01,-2.59,-2.55,-.02,.02,2.55,2.59,3.01,3.05,4.5)
            yy=(-8,-6.70,-6.66,-5.94,-5.90,-2.02,-1.98,1.98,2.02,5.90,5.94,6.66,6.70,8)
            for l,r in zip(xx,xx[1:]):
                for a,b in zip(yy,yy[1:]):
                    u,v=abs(l+r)/2,abs(a+b)/2
                    if u>3.05 or v>6.7:
                        c=border
                    elif u>3.01 or 2.55<u<2.59 or v>6.66 or 5.90<v<5.94 or 1.98<v<2.02 or (u<.02 and v>1.98):
                        c=stripe
                    else:
                        c=jade
                    panel(mid+l,mid+r,a,b,c)

            # 网柱内缘贴双打边线。中心下垂 26 毫米，包边白带折后宽 37.5 毫米。
            for side in (-1,1):
                x=mid+3.078*side
                rod((x,0,-.025),(x,0,1.55),.028,steel,14)
                rod((x,0,-.015),(x,0,.042),.056,frame,14)
                rod((x,0,1.50),(x,0,1.534),.034,satin,14)
                for z in (.81,1.13,1.47):
                    rod((x,0,z),(x+side*.056,0,z),.012,satin)
            def top_z(x):
                return 1.524+.026*(x/3.05)**2
            # 按约 19 mm 的真实网眼建空隙，横绳沿白带曲线等距下垂。
            for j in range(321):
                x=6.1*(j/320-.5)
                z=top_z(x)
                rod((mid+x,0,z-.76),(mid+x,0,z-.035),.001,cord,4)
            for j in range(16):
                a=6.1*(j/16-.5)
                b=6.1*((j+1)/16-.5)
                za,zb=top_z(a),top_z(b)
                face([p(mid+a,0,za),p(mid+b,0,zb),p(mid+b,0,zb-.0375),p(mid+a,0,za-.0375)],tape)
                for k in range(1,39):
                    d=.0375+k*(.76-.0375)/38
                    rod((mid+a,0,za-d),(mid+b,0,zb-d),.001 if k<38 else .0025,cord,4)
    badminton()


    def apartments(F,w,d,num,name,style=0,ang=0):
        # Narrow single-corridor teacher & visitor residence wings.
        base=3.55
        dh=3.21
        ht=base+(num-1)*dh
        c=brick if style!=1 else brick2
        F.B(0,0,.045,w+3,d+4,.123,path)
        F.B(0,0,.167,w-2.1,d-4.85,ht-.167,c)
        n=round(w/6.9)
        u=(w-1)/n
        for s in [-1,1]:
            A=F.side(0,s*d/2,0 if s==1 else pi)
            for i in range(n):
                x=(i+.5-n/2)*u
                if i%4==1:
                    A.B(x,-1.22,base,u-.19,2.41,ht-base,cream)
                else:
                    A.B(x,-2.18,base,u,.58,ht-base,stone)
                for j in range(num):
                    z=base+dh*(j-1) if j else .22
                    y=.006 if (i%4==1 and j) else (-1.871 if j else -2.406)
                    A.panel(x,y,z+.52,u*.72,1.98,rng.choice(tiles))
                    A.panel(x,y+.01,z+.51,.136,2.03,frame)
                    A.panel(x,y+.02,z+2.08,u*.72,.069,silver)
                    if j and i%4!=1:
                        A.panel(x,.142,z+.66,.14,.64,silver)
                        if s>0 and j%3==i%3:
                            ac_unit(A,x-u*.33,-1.56,z+1.78)
                A.B(x-u/2,-1.05,.1,.32,2.2,ht-.1,parapet)
            for j in range(1,num):
                z=base+dh*(j-1)
                A.B(0,-1.11,z,w+.12,2.79,.27,cream)
                A.B(0,-.02,z+.22,w,.28,.42,white)
                for h in (.91,1.27):
                    A.B(0,.086,z+h,w,.124,.055,silver)
            S=F.side(s*(w/2-.7),0,-s*pi/2)
            S.B(0,0,.15,d,1.34,ht-.15,c)
            S.B(0,.7,.2,d*.24,.4,ht-.22,cream)
            S.B(0,.93,base,d*.14,.08,ht-base,glass)
            for j in range(num-1):
                S.panel(0,1,base+j*dh,d*.16,.4,cream)
        F.B(0,0,ht,w+1.58,d+1.2,.33,cream)
        F.B(0,0,ht+.33,w+1,d+.48,.095,roof if style else roof2)
        for s in (-1,1):
            F.B(0,s*(d/2+.25),ht+.32,w+.76,.29,.36,stone)
            F.B(s*(w/2+.38),0,ht+.32,.3,d+.46,.36,stone)
        for j in (-.31,.31):
            headhouse(F,w*j,-2.,6,4,ht+.425)
            F.B(w*j,2.52,ht+.425,5.6,2.3,.75,stone)
            F.B(w*j,2.52,ht+1.175,5.05,1.9,.069,vent)
        if name:
            F.B(0,d*.5+.35,2.75,12,3.78,.41,navy)
            F.text(name,0,d*.5+2.255,2.96,.45,whiteText)
    for x,y,w,d,nm,style in [(681,2280,100,19,'C15',0),(688,2346,108,20,'',1),(859,2324,118,21,'',1),(809,2256,88,23,'',1)]:
        begin(east,'C15 公寓' if nm else '师苑公寓 · '+('西' if x<740 else ('北' if y<2300 else '东'))+'座')
        apartments(Local(x,y),w,d,7,nm,style)
        walks([(x-w*.5-6,y+15),(x+w*.5+5,y+15)],4.3,.053)
    begin(east,'友苑 · 北翼与中庭')
    apartments(Local(801,2412),88,19,7,'',2)
    apartments(Local(886,2401),122,22,7,'友苑',2)
    apartments(Local(844,2449,pi*.5),74,21,7,'',2)
    begin(east,'友苑 · 南翼与中庭')
    apartments(Local(813,2491),107,25,7,'',1)
    apartments(Local(791,2532,pi*.5),59,18,7,'',1)
    apartments(Local(764,2573),106,21,7,'',1)

    begin(gardens,'师苑与北苑 · 屋旁支路和绿带')
    for pts,w in [
        ([(580,2309),(709,2309),(751,2284),(889,2284)],7),
        ([(581,2367),(742,2367),(924,2367)],6),
        ([(738,2262),(744,2305),(748,2355),(752,2464)],5),
        ([(877,2432),(908,2432),(948,2424)],5),
        ([(753,2515),(739,2480),(775,2465),(803,2465)],5),
        ([(585,2482),(684,2482),(711,2510)],5),
        ([(577,2476),(604,2476),(598,2512)],4),
        ([(865,2497),(822,2535),(820,2571)],5),
        ([(599,2238),(718,2248),(743,2264)],5),
        ([(605,2234),(609,2379),(601,2419),(566,2434)],6),
    ]:walks(pts,w,.047)
    # 二号门旁花池退至门岗和外翼以北，原位置正穿过门岗围栏。
    for x,y,w,d in [(672,2262,65,3),(652,2323,47,4),(846,2345,71,4),(799,2296,38,3),(798,2441,30,9),(904,2454,27,5),(789,2585,37,5)]:
        raised_bed(x,y,w,d)
    begin(gardens,'宿舍组团 · 连接步道')
    for pts in [
       [(318,1904),(356,1904),(497,1904),(510,1939),(521,2021),(558,2105),(572,2215)],
       [(365,2016),(493,2016),(527,2028)],
       [(394,2130),(550,2130),(571,2154)],
       [(423,2245),(563,2245),(580,2248)],
       [(406,2363),(547,2363),(576,2366)],
       [(336,2526),(445,2526),(494,2557)],
       [(382,court_y),(458,court_y)],
       [(402,2729),(428,2753),(550,2753),(746,2753)],
       [(365,2867),(464,2876),(652,2876)],
       [(375,2777),(388,2802),(381,2858),(375,2935),(358,2976)],
       [(266,2744),(234,2799),(326,2799),(356,2791)],
       [(552,2984),(513,2992),(361,2992),(329,2964)]
    ]: walks(pts,4.35,.046,paving)
    for pts in [
        [(468,2650),(438,2701),(424,2743),(393,2775)],
        [(619,2648),(616,2717),(615,2735)],
        [(535,2762),(527,2817),(521,2864)],
        [(678,2768),(680,2856),(663,2874)],
        [(457,2741),(498,2741),(534,2751)],
        [(345,1967),(392,1966),(497,1966),(514,1978)],
        [(388,2085),(567,2086),(592,2107)],
        [(431,2199),(572,2199)],
        [(441,2315),(566,2315)],
        [(565,2430),(639,2430)],
        [(524,2516),(566,2549),(598,2549)],
        [(428,y7+29.5),(497,y7+29.5)],
        [(366,y8+28),(421,y8+28)],
        [(424,2698),(525,2698)],
        [(608,2697),(665,2697)],
        [(384,2819),(415,2819)],
        [(497,2819),(558,2819)],
        [(340,2943),(414,2943)]
    ]: walks(pts,3.59,.039,path)

    def screens(F,w,h,z,cols,colour=cream):
        # Grid of deep shadow openings behind a perforated breeze-block face.
        F.B(0,-.19,z,w,.38,h,colour)
        dx=w/cols
        n=max(2,round(h/(dx*.55)))
        for i in range(cols):
            for j in range(n):
                F.panel((i+.5-cols/2)*dx,.009,z+(j+.24)*h/n,dx*.41,.41*h/n,vent)
    def upper(F,w,d,stories,dh,cl=brick,podium=3.8):
        height=podium+stories*dh
        F.B(0,0,.035,w+7,d+7,.121,path)
        F.B(0,0,.155,w-6,d-6,podium-.151,wallgrey)
        F.B(0,0,podium,w-1,d-1,stories*dh,cl)
        F.B(0,0,height,w+2,d+2,.39,cream)
        F.B(0,0,height+.39,w+1.51,d+1.51,.105,roof)
        for s in (-1,1):
            for B,L in [(F.side(0,d*.5*s,0 if s>0 else pi),w),(F.side(w*.5*s,0,-s*pi/2),d)]:
                n=max(2,round(L/7.6))
                for j in range(n):
                    x=((j+.5)/n-.5)*L
                    B.panel(x,-2.987,.35,L/n-.53,podium-.76,rng.choice((glass,pane,pane)))
                    B.panel(x,-2.965,.33,.14,podium-.73,satin)
                for i in range(n+1):
                    B.B((i/n-.5)*(L-1),-.51,.15,.83,.85,podium-.15,parapet)
                B.B(0,0,podium-.38,L+.9,1.34,.58,cream)
                for i in range(stories):
                    z=podium+i*dh
                    for j in range(n):
                        x=((j+.5)/n-.5)*L
                        B.B(x,-.43,z+.87,L/n-.9,.27,dh*.54,frame)
                        B.panel(x,-.28,z+.99,L/n-1.14,dh*.54-.24,rng.choice(tiles))
                        for f in (-.17,.17):
                            B.panel(x+f*(L/n-1),-.265,z+.9,.095,dh*.54-.06,satin)
                        B.B(x,-.21,z+.854,L/n-.58,.61,.091,white)
                    if i+1<stories:
                        B.B(0,-.32,z+dh-.22,L-.57,.56,.24,cream)
                B.B(0,.51,height+.48,L+1.45,.41,.34,cream)
        return height+.494
    def services(F,w,d,ht):
        # Low monitor strips, fan boxes and screen transoms on dining hall roofs.
        for j in [-1,0,1]:
            A=F.side(0,j*d*.195)
            A.B(0,0,ht,w*.47,5.5,1,wallgrey)
            A.B(0,0,ht+1,w*.482,6.13,.18,vent)
            for i in range(6):
                A.B((i-2.5)*w*.075,0,ht+1.18,w*.069,5.53,.084,pane)
        for s in [-1,1]:
            for i in range(4):
                F.B(s*w*.38,(i-1.5)*5,ht,5.5,3.72,1.64,stone)
                F.C(s*w*.38,(i-1.5)*5,ht+1.64,1.51,.16,vent,12)
        headhouse(F,0,d*.39,10,8,ht)
    begin(plaza,'综合后勤楼 · 抱合院与外挂格栅')
    upper(Local(376,1818),145*.62,27,3,3.41,cream)
    upper(Local(352,1836,-.16),33,51,3,3.41,brick)
    upper(Local(396,1870),141,19,4,3.65,cream)
    upper(Local(414,1842),75,14,2,3.7,stone)
    for i in range(10):
        box(333+i*1.6,1879.97,4.3,.38,1.78,13.5,white)
    walks([(326,1895),(490,1895),(520,1925)],7.6,.043)
    box(402,1849,-.079,156,83,.117,path)

    begin(plaza,'校医院 · 门诊部与红砖端墙')
    # Stepped plan following the triangular roadside plot.
    A=Local(362,1743,.44)
    upper(A,84,24,2,3.84,stone)
    B=Local(323,1741,-.17)
    upper(B,49,23,2,3.84,parapet)
    A.B(-34,0,.13,11,26,12.56,brick2)
    for i in range(16):
        A.B(-25+i*4.22,12.51,3.88,.51,2.51,7.89,white)
    A.B(5,12.62,10.98,66,1.87,1.27,cream)
    A.text('门 诊 部   Out-patient',4,13.62,11.66,.69,wine)
    A.B(4,13,3.47,39,6.31,.13,tint)
    for i in (-1,1):
        A.C(4+18*i,15,.16,.25,3.32,satin)
    A.B(-3,17,.023,74,12,.109,paving)
    walks([(331,1767),(395,1780),(463,1803)],5.1,.058)

    begin(plaza,'文采园 · 第一食堂')
    F=Local(595,1991,m.radians(-38))
    ht=upper(F,84,145,2,4.3,brick,4.56)
    services(F,84,145,ht)
    # Retain the three elevated roof strips of A01. A low-pitched blue steel
    # cover is visible in the older panorama, current finish not measurable.
    for pos in (-28.275,0,28.275):
        R=F.side(0,pos)
        for side in (-1,1):
            edge=side*5.72
            a,b=(0,edge) if side>0 else (edge,0)
            p=ht+2.74
            q=ht+1.43
            za,zb=(p,q) if side>0 else (q,p)
            face([(*R.p(-21.5,a),za),(*R.p(-21.5,b),zb),
                  (*R.p(21.5,b),zb),(*R.p(21.5,a),za)],canopy)
            R.B(0,edge,ht+1.24,43.44,.22,.21,canopy)
            for n in range(-10,11):
                R.L((n*2.08,0,p),(n*2.08,edge,q),.067,canopy,5)
            for n in range(-2,3):
                R.C(n*9.4,edge*.85,ht,.112,1.55,satin,6)
        R.L((-21.65,0,ht+2.74),(21.65,0,ht+2.74),.19,blue)
    F.B(0,72.43,11.59,84,1.12,1.56,brick)
    F.text('文 采 园',-23,73.08,12.47,1.09,inks)
    F.text('WENCAI  GARDEN',-23,73.08,11.83,.28,inks)
    F.B(0,73,4.04,81,11,.36,cream)
    for i in range(-4,5):
        F.B(i*9,77.5,.126,.94,.8,3.936,parapet)
    F.B(0,77,.041,92,17,.074,paving)
    F.B(-55,48,.095,31,15,4.12,cream)
    F.B(-55,48,4.21,32,16,.24,parapet)
    F.B(-55,55.56,.35,27.5,.18,2.81,pane)
    for i in range(-4,5):
        F.B(-55+i*3,55.7,.22,.13,.14,3,white)
    F.B(-54,48,4.45,31,15,.17,roof3)
    F.B(-43,0,.012,11,146,.055,path)
    F.B(0,-78,.017,88,12,.047,paving)
    begin(gardens,'文采园后场 · 通道及车位')
    F.B(0,-98,-.079,66,33,.135,grey)
    for j in range(-3,4):
        F.B(j*5,-107,.057,.19,10,.009,white)
    walks([(469,1833),(484,1881),(514,1935)],8.5,.049)


    begin(plaza,'博雅园 · 第二食堂与室外楼梯')
    F=Local(741,2182,m.radians(-38))
    ht=upper(F,88,70,2,4.54,cream,4.72)
    F.B(0,-2,.045,97,85,.084,paving)
    F.B(-30,7,.15,17,54,ht+.61,brick)
    for i in (-1,1):
        F.B(0,i*35.65,4.57,90,3.96,.58,brick)
        F.B(0,i*35.65,9.11,90,3.96,.58,brick)
    G=F.side(-46,-8,pi*.5)
    G.B(0,0,.13,13,22,14.88,glass)
    for i in [-1,1]:
        G.B(i*6,2,.12,1.21,25,16.2,brick if i<0 else white)
        G.B(i*6,14,.14,1.43,1.8,16.85,brick if i<0 else white)
    for j in range(4):
        G.B(0,11,j*4.55+.22,13,8,.28,cream)
        for i in (-1,1):
            G.B(0,13.88,j*4.55+1+.26*i,11,.13,.073,silver)
    G.B(0,2,16.28,13,25,.48,white)
    G.B(0,14.1,10.12,12,.62,1.35,white)
    G.text('博 雅 园',0,14.48,10.77,.81,wine)
    steps(G.side(0,33),10.57,21,.125,4.59,28)
    services(F,88,70,ht)
    F.B(4,37,.03,64,13,.072,paving)
    walks([(588,2221),(660,2221),(685,2204)],8,.054)

    begin(plaza,'风采园 · 第三食堂')
    F=Local(281,2845,m.radians(17))
    ht=upper(F,89,63,2,4.22,brick,4.31)
    services(F,89,63,ht)
    F.B(0,31.38,11.37,89,1.05,1.33,brick)
    F.text('风 采 园',1,31.98,12,.84,whiteText)
    G=F.side(45,0,-pi/2)
    G.B(0,1.05,3.68,58,6.57,.39,stone)
    G.B(0,2,.046,62,12,.081,paving)
    for i in range(-3,4):
        G.B(i*8,3,.15,.73,.81,3.59,parapet)
    screens(G.side(0,.7),59,7.2,4.59,31)
    F.B(-46,-1,.12,13,43,ht-1.65,cream)
    F.B(0,33,9.,86,5,.43,cream)
    for i in range(-10,10):
        F.B(i*4.19,33.78,4.33,.52,2.56,4.89,white)
    walks([(236,2798),(318,2798),(353,2812)],5,.04)

    # Student centre: a deep multi-purpose room behind the red glazed stair.
    begin(plaza,'学生活动中心 · 多功能厅和北楼')
    W=Local(508,2438,m.radians(18))
    W.B(0,0,.065,48,90,11.85,stone)
    W.B(0,0,11.91,49,91,.58,white)
    W.B(0,0,12.49,44,85,.18,roof2)
    for j in range(-11,12):W.B(j*1.87,0,12.65,.12,84,.061,parapet)
    for i in range(-6,7):
        W.B(24.12,i*6.57,.14,.71,.73,11.92,cream)
    W.B(24.07,0,5.29,.24,86,5.03,blue)
    U=Local(461,2397)
    ht=upper(U,104,22,2,3.83,stone)
    U.B(-13,3.67,ht,19,9,.87,parapet)
    U.B(4,-7,.071,116,18,.079,path)
    screens(U.side(0,-11.31,pi),97,6.57,4.42,49)

    begin(plaza,'学生活动中心 · 赤红楼梯塔与悬挑走廊')
    T=Local(455,2464,m.radians(33))
    T.B(0,1,.031,114,29,.083,paving)
    # Sloping flights, piazza, main hall on pilotis.
    T.B(-29,-2,.1,44,18,8.47,stone)
    T.B(-29,-2,8.57,46,20,.57,cream)
    T.B(-29,-2,9.14,45,19,.24,roof3)
    curtain(T.side(-29,7.1),41,7.61,.46,3.24,1.4,pane)
    T.B(-31,9.7,3.8,35,5.7,1.25,cream)
    for i in range(-8,9):
        T.B(-31+i*2,11.86,4.96,.45,1.92,3.1,cream)
    T.B(-31,9.86,8.11,36,6.63,.51,cream)
    for i in [-48,-13]:
        T.B(i,11.05,.14,.83,2.82,8.25,white)
    T.B(20,0,5.35,62,13,.63,cream)
    T.B(20,0,5.98,62,12.52,3.43,blue)
    T.B(20,0,9.41,63,14,.52,cream)
    T.B(20,0,9.93,61.6,12.9,.14,roof)
    curtain(T.side(20,6.36),61.93,3.43,5.98,2.32,1.18,tint)
    curtain(T.side(51.25,0,-pi/2),12.6,3.45,5.98,2.17,1.2,tint)
    for k in range(4):
        T.B(20,6.87,8.11+.27*k,61.89,.76,.056,satin)
    T.B(6,6.78,5.3,24,.37,1.23,cream)
    T.text('学 生 活 动 中 心',6,7.034,6.05,.66,inks)
    T.text('STUDENT RECREATION CENTER',6,7.034,5.53,.197,inks)
    R=T.side(28,3)
    R.B(0,-.4,.105,13,22,12.93,red)
    R.B(0,10.67,.14,13,.54,12.85,wine)
    for i in range(-3,4):
        for j in range(10):
            R.panel(i*1.83,10.96,.14+j*1.285,1.768,1.257,red)
    for i in [-1,1]:
        for j,z in [(0,.38),(1,4.12),(2,7.45)]:
            R.B(i*2.25,11.05,z,3.94,.25,2.82,wine)
            R.panel(i*2.25,11.19,z+.19,3.23,2.45,tint if j==2 else pane)
            R.panel(i*2.25,11.21,z+.19,.121,2.39,frame)
        R.B(i*4.74,11.21,.13,.37,.56,10.25,red)
    R.B(0,11.21,.13,.39,.56,10.25,red)
    for i,ch in enumerate('学生就业创业中心'):
        R.text(ch,-5.55,11.25,8.92-i*.91,.65,whiteText)
    # G04 shows an open passage beneath the fully enclosed skybridge.
    # Preserve 2.35 m of clear height above the upper landing.
    for x,w in [(6,21),(40,10.8)]:
        steps(T.side(x,18),w,19,.114,2.88,18)
        end=9.7 if x==40 else 9.
        T.B(x,-.5*(1+end),-.078,w,end-.98,3.072,slab)
        for side in (-1,1):
            edge=6.8 if x==40 and side<0 else end
            handrail(T.side(x+side*(w/2-.23),-edge),edge-1,2.994)
    # The narrow east landing meets the hall, the wider one continues
    # towards the courtyard along the exposed side of the hall.
    curtain(W.side(-2,45.27),9.62,2.26,3,2.3,1.76,pane)
    steps(T.side(2.5,-28,pi),14,19,.016,2.978,19)
    T.B(2.5,-30,-.078,15,4,.094,path)
    handrail(T.side(16.3,-8.7,pi/2),7,2.994)
    for i in range(6):
        for y in (-3.6,3.6):
            T.C(-5+i*9.4,y,5.308,.31,.049,cream,8)
    walks([(387,2435),(413,2449),(462,2494),(489,2519)],8,.054)
    walks([(400,2404),(396,2426),(426,2452)],6,.052)
    begin(gardens,'生活区 · 路侧宣传栏和休憩座椅')
    for A in [Local(498,2065,-.12),Local(564,2290,-pi/2),Local(568,2182,-pi/2),Local(714,2599,.01)]:
        for j in (-1,0,1):
            u=j*8
            for s in (-1,1):A.C(u+s*3.77,0,.03,.113,2.4,frame,6)
            A.B(u,0,.61,7.53,.38,1.73,stone)
            A.B(u,0,2.38,8,2.98,.13,blue)
            A.panel(u,.2,1.91,7.29,.29,navy)
            for i in (-1,0,1):
                A.panel(u+i*2.36,.21,.72,2.11,1.07,cream)
        A.B(0,0,-.033,26,4.25,.114,path)
    for i,(x,y,a) in enumerate([(408,2023,0),(465,2360,0),(435,2139,0),(651,2381,0),(777,2602,0),(565,2744,0),(644,2863,0),(421,2466,.57)]):
        U=Local(x,y,a)
        U.B(0,0,.05,10,4,.08,path)
        for j in [-1,1]:U.B(j*2.2,0,.13,.55,1.1,.39,frame)
        for j in [-1,0,1]:
            U.B(0,j*.41,.52,6.75,.38,.085,timber)
            U.B(0,-.58,.85+j*.14,6.75,.14,.115,timber)
        U.B(0,-.58,.54,4.74,.12,.4,frame)

    # Negative-level plaza. Its exact opening is reserved in the terrain mesh.
    # 隧道双洞及两侧端墙统一由 passage.py 生成，地坪恰好接到端墙轴线。
    begin(plaza,'博雅园下沉广场 · 通道接口与石阶')
    S=Local(739,2084,m.radians(-38))
    z=-4.65
    S.B(-72,0,z-.23,144,44,.23,slab)
    for s in (-1,1):
        S.B(-72,s*22,-4.72,145,.91,4.83,paving)
        S.B(-72,s*22,.11,145,1.32,.2,sand)
        for i in range(6):
            S.B(-72,s*21.52,z+.46+.73*i,144,.11,.072,cream)
        handrail(S.side(0,s*22,pi/2),143,.3,.3,26)
    S.B(-144,0,-4.72,1.22,44,4.74,sand)
    S.B(-152,0,-.06,17,46,.164,slab)
    S.B(-118.25,-7,z-.015,4,27,.026,grey)
    steps(S.side(-118.5,-7,-pi/2),27,25,z,4.754,30)
    # 生活区靠食堂侧的加宽坡道、分隔栏和花池由 passage.py 生成。
    for i in range(8):
        u=-108+i*13
        S.B(u,-7,z+.002,.41,27,.015,paving)
    for y in [5.8,-1.3,-9.1,-13.2]: S.B(-65,y,z+.001,104,.48,.011,paving)
    for i in range(3):
        x=-100+i*21
        S.B(x,-16,z,14,8,.46,sand)
        S.B(x,-16,z+.46,12.6,6.7,.087,green)
        S.B(x,-16,z+.547,11,5,.47,darkgreen)
        S.B(x,-11.51,z+.29,13,1.41,.127,timber)
        if 'plant' in globals():
            plant('tree',*S.p(x,-16),.68,.55*i,z+.54)
    for x in [-135,-109,-82,-55,-28]:
        S.B(x,-21.13,-3.4,3,.61,.27,white)
        S.B(x,-21.08,-3.42,3.22,.61,.08,drain)

build_living()

