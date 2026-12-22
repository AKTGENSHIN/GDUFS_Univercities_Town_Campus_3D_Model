# 图书馆、会堂、德馨楼、语心广场、入口与拱桥
class Base:
    def __init__(self,xy,a):self.x,self.y=xy;self.a=a;self.co=cos(a);self.si=sin(a)
    def p(self,x,y):return self.x+x*self.co-y*self.si,self.y+x*self.si+y*self.co
    def b(self,x,y,z,w,d,h,c,rot=0):box(*self.p(x,y),z,w,d,h,c,self.a+rot)
    def c(self,x,y,z,r,h,c,n=12):cyl(*self.p(x,y),z,r,h,c,n)
    def p3(self,x,y,z):return (*self.p(x,y),z)
    def sub(self,x,y,rot):return Base(self.p(x,y),self.a+rot)
    def pg(self,p,z,h,c):poly([self.p(*i) for i in p],z,h,c)
    def sign(self,s,x,y,z,size,c,font='simhei',k=1):return label(s,self.p3(x,y,z),size,c,self.a,font,k)
    def f(self,p,c):face([self.p3(*i) for i in p],c)
    def side(self,p1,p2):
        u=self.p(*p1);v=self.p(*p2)
        return Base(((u[0]+v[0])/2,(u[1]+v[1])/2),atan2(v[1]-u[1],v[0]-u[0])),math.dist(u,v)
origin=Base((760,1200),-.648)
champ=mat('图书馆 · 福建红花岗岩','#bd7861',.65,noise=.21)
darktile=mat('入口 · 花岗岩烧面','#b2674e',.83,noise=.4)
rocktile=mat('校名石 · 凿面花岗岩','#be755c',.8,noise=.36)
glazing=[mat('幕墙 · 天光'+str(i),col,.2,.43) for i,col in enumerate(['#3f6275','#597586','#719099','#455965','#496571','#78939e'])]
alum=mat('幕墙 · 深灰边框','#37404a',.39,.52)
ceiling=mat('挑檐 · 檐底铝板','#ece3d3',.44,.2)
bronze=mat('馆名 · 金属拉丝字','#f5ce77',.25,.55)
canopy=mat('屋面 · 铝镁板','#9ca3a1',.59,.24,noise=.12)
crest=mat('主楼 · 屋面分仓','#c8c3ac',.72,noise=.28)
chalkstone=mat('桥梁 · 石灰石','#c5c0ae',.72,noise=.32)
pave=mat('语心广场 · 红棕砖','#a06c5b',.8,noise=.25)
pave2=mat('语心广场 · 淡红线脚','#d99686',.8,noise=.19)
seed=random.Random(431)
zn='语心广场 · 公共建筑'
def panes(t,x,y,z,w,h,n,m,outline=True):
    for i in range(n):
        u=x-w/2+(i+.5)*w/n
        for j in range(m):
            t.b(u,y,z+j*h/m,w/n,.25,h/m,seed.choice(glazing))
        if outline:t.b(u-w/n/2,y+.19,z,.19,.28,h,alum)
    if outline:
        for j in range(m+1):t.b(x,y+.19,z+j*h/m,w,.28,.105,alum)
def bands(t,x,y,z,w,h,n=5):
    for j in range(n*4+1):t.b(x,y+.015,z+h*j/(n*4),w,.045,.026,'#8d5846')
    for j in range(round(w/2.8)):t.b(x-w/2+j*2.8,y+.02,z,.04,.042,h,'#995f50')
def library():
    begin(zn,'图书馆 | 三角形体、内庭与东向柱廊')
    t=origin.sub(-184,-51,-pi/2)
    # 斜边两翼围合三角内院，退台与空中花园
    t.pg([(-109,-3),(-94,4),(100,4),(95,-18),(29,-111),(-24,-149),(-96,-63)],-.08,1.48,walk)
    for j in range(10):t.b(-29,11.5-j*.99,0,96,.995,.14*(j+1),edge)
    t.b(-1,2.4,.75,200,8,.68,edge)
    outline=[(-104,-2),(104,-2),(87,-22),(21,-104),(-22,-141),(-92,-63)]
    courtyard=[(-46,-35),(35,-35),(28,-43),(-2,-75),(-22,-90),(-44,-63)]
    for k in range(6):
        l=(k+1)%6
        q=[outline[k],outline[l],courtyard[l],courtyard[k]]
        top=27.8 if k in [0,1,2,5] else 23.7
        t.pg(q,1.35,top-1.35,lime if k else alum);t.pg(q,top,.3,crest)
        u,L=t.side(outline[k],outline[l]);v,J=t.side(courtyard[l],courtyard[k])
        for e,w in [(u,L),(v,J)]:
            e.b(0,.25,top+.05,w,.52,.7,lime)
            if k and w>10:
                count=max(3,int(w/4.7));post=w/count
                for j in range(5 if top<25 else 6):
                    y=2.52+j*4.18
                    for i in range(count):
                        x=(i+.5)*post-w/2
                        e.b(x,.27,y,post-.48,.35,2.63,seed.choice(glazing))
                        e.b(x,.6,y,.13,.28,2.64,alum)
                    e.b(0,.48,y-.2,w,.8,.17,edge)
                for i in range(0,count,4):e.b(i*post-w/2,.45,1.3,1.1,1.4,top-1.2,champ)
    t.b(0,-1,1.4,202,3,26.6,glazing[0]);panes(t,0,1,1.45,200,26,59,12)
    t.b(0,-13,28.4,221,43,.65,ceiling)
    t.b(0,-13,29.02,221,43,.24,canopy)
    t.b(0,8.57,28.3,221,.35,.85,alum)
    for i in range(-109,110,4):t.b(i,-13,29.25,.12,43,.08,steel)
    # 正面深凹大厅与大屏风
    for x,w in [(-79,15),(-7.8,15),(78,9)]:
        t.b(x,3,1.36,w,6.5,22.6,champ);bands(t,x,6.26,1.42,w,22.5)
    t.b(-43,3.1,22.46,87,6.25,1.55,champ)
    t.b(38,2.7,7.6,81,6.7,1.87,champ)
    for x in [-66,-50,-34,-18]:
        t.c(x,4.9,1.35,.98,21.15,steel,18)
        for j in range(1,7):t.c(x,4.9,j*3.07,.998,.08,alum,16)
    for x in range(1,79,13):t.b(x,3.8,1.3,2.6,5,6.65,champ)
    for x in range(1,76,4):t.b(x,4.2,9.45,.72,4.25,18.85,ceiling)
    for i in range(5):t.b(38,3.8,9.4+i*4.23,76,4.7,.13,steel)
    for x in list(range(84,106,2))+list(range(-104,-86,2)):t.b(x,2.3,1.42,.83,3.1,22.3,edge)
    t.b(-42,6.7,5.53,59,11,.49,alum)
    t.b(-42,6.7,6.03,56,9,.09,glazing[4])
    for x in [-62,-53,-42,-31,-22]:
        t.b(x,2.8,1.5,8.4,1,3.85,glazing[1]);t.b(x,3.41,1.48,.14,.25,3.89,edge)
    for x in [-58,-42,-26]:beam(t.p3(x,2,10.1),t.p3(x,11.7,6.4),.075,steel)
    t.sign('图 书 馆',-42,6.22,8.38,1.86,bronze)
    t.sign('L I B R A R Y',-42,6.54,7.01,.79,bronze)
    for j,ch in enumerate('明德尚行 学贯中西'):
        if ch!=' ':t.sign(ch,-7.5,6.47,21-j*1.49,1.2,bronze,'simkai')
    
    for x,y,w,d in [(54,-34,13,10),(-71,-42,13,17),(-27,-109,15,14),(14,-69,11,9)]:
        t.b(x,y,27.5,w,d,2.25,edge);t.b(x,y,29.76,w+1,d+1,.23,steel)
        for i in [-3,3]:t.c(x+i,y,30,2.3,.76,steel);t.c(x+i,y,30.76,1.95,.06,alum)
    t.b(-24,-96,24,16,15,4,walk)
    # 上下两条自行车停车带
    for dx in [-98,47]:
        for i in range(17):plant('cycle',*t.p(dx+i*2,11),1,t.a+1.5,.015)
    for dx in [-79,14,48,82]:plant('tree',*t.p(dx,17),.69,z=.08)
def facade(x,y,w,d,h,n,c=champ):
    # 一般翼楼，自四周布置窗格、退台和压边
    box(x,y,0,w,d,h,c);box(x,y,h,w+2,d+2,.44,crest)
    for a,W,D in [(0,w,d),(pi,w,d),(pi/2,d,w),(-pi/2,d,w)]:
        t=Base((x,y),a);t.b(0,D/2,h+.3,W,.46,.75,edge)
        for i in range(n):
            for j in range(max(2,int(W/6.3))):
                b=W/max(2,int(W/6.3));u=-W/2+b*(j+.5)
                t.b(u,D/2+.12,1.3+i*h/n,b*.65,.3,h/n*.56,seed.choice(glazing))
                t.b(u,D/2+.31,1.3+i*h/n,.16,.16,h/n*.56,edge)
            t.b(0,D/2+.31,1.12+i*h/n,W,.78,.11,lime)
def auditorium():
    begin(zn,'凤鸣会堂 | 弧顶剧场与南侧柱厅')
    t=origin.sub(-33,-125,0)
    t.b(-2,-78,.07,87,150,17,darktile)
    t.b(-3,-112,17,68,49,4.2,champ)
    # 横向起拱铝板顶，前厅框架
    for j in range(25):
        u=-48+j*3.84;v=u+3.84
        def ht(x):return 22.7-4.52*(x/48)**2
        t.f([(u,-65,ht(u)),(v,-65,ht(v)),(v,-158,ht(v)),(u,-158,ht(u))],canopy)
        beam(t.p3(u,-158,ht(u)),t.p3(u,-65,ht(u)),.13,edge,6)
        for y in (-158,-65):t.f([(u,y,16.8),(v,y,16.8),(v,y,ht(v)),(u,y,ht(u))],steel)
    panes(t,0,0,1.2,76,15.65,16,6)
    for s in [-1,1]:
        t.b(s*37,1,.1,6,15,17.9,champ)
        t.b(s*43,-74,0,5.5,138,17.9,champ)
        for i in range(12):
            t.b(s*45.9,-i*11-6,3,.3,6,10,glazing[1])
    t.b(0,4,16.8,72,16,.9,edge)
    for x in range(-30,31,12):t.b(x,7.6,.7,1.35,2.3,16.3,lime)
    for j in range(8):t.b(0,13.6-j,0,70,1.05,(j+1)*.15,edge)
    t.b(0,5,.08,76,12,1.12,walk)
    t.b(0,1.6,4.6,56,6,.45,alum);t.sign('凤 鸣 会 堂',0,1.9,13.7,1.5,bronze,'simkai')
    t.b(-68,-63,.09,51,68,9.25,darktile);t.b(-68,-63,9.35,53,70,.36,crest)
    t.b(-67,-28.7,.41,55,1.2,8.64,lime);panes(t,-68,-27.9,1.6,49,6,13,3)
    for j in range(8):t.b(-89+j*6,-27.8,0,.95,4.3,9.25,edge)
    begin(zn,'德馨楼 | 艺术学院 · 浅红外挂板与竖向遮阳')
    t=origin.sub(167,-50,0)
    t.b(0,-17,0,129,34,23.6,champ);t.b(0,-17,23.48,132,36,.66,crest)
    for s in [0,pi]:
        u=t.sub(0,-17,s);panes(u,0,17.2,2.5,100,19.32,35,10)
        for j in range(24):u.b(-50+j*4.33,18.61,2.88,.81,3.01,17.51,ceiling)
        u.b(0,17.8,21.89,104,2,1.23,champ)
        for j in [-58,58]:
            u.b(j,17.17,1.3,4.8,.38,20.71,glazing[0])
            for i in range(7):u.b(j,17.42,i*3.28+1.33,5,.32,.24,steel)
    for side in [-1,1]:
        esc=t.sub(side*64.54,-17,-side*pi/2)
        bands(esc,0,.05,.1,33.92,23.36,6)
        panes(esc,side*6,.27,1.33,8,20.18,4,11)
        for dx in [-5,0,5]:esc.b(side*6+dx,.85,1,1,1.75,21.13,ceiling)
    t.b(-27,3.4,5.39,39,10,.6,steel)
    t.sign('德 馨 楼',-27,3.26,7.45,1.56,bronze)
    for j in range(7):t.b(-26,8-j,0,41,1.01,.18*(j+1),edge)
    facade(869,977,34,77,23.54,6);facade(824,949,106,33,23.65,6)
    for j in range(12):box(779+j*8.3,931,3,1.48,5,18.37,ceiling)
    for j in range(8):box(853+j*.06,970+j*4,24,5,3.4,.98,steel)
    begin(zn,'语心报告厅 | 德馨楼南侧')
    u=origin.sub(153,68,pi);u.b(0,-14,.04,97,43,11.4,champ)
    u.b(0,-14,11.46,101,48,.63,canopy)
    panes(u,0,7.7,.35,80,10,21,5)
    for j in range(-45,46,5):u.b(j,9,0,.72,3,11.59,edge)
    u.b(0,11,3.63,41,10,.56,steel)
    for sign in [-1,1]:
        f=u.sub(sign*48.55,-14,-sign*pi/2)
        bands(f,0,.03,.12,42.71,11.3,3)
        panes(f,0,.21,1.5,28,8.3,8,4)
        for dx in range(-14,15,7):f.b(dx,.53,1.3,.59,1.51,8.69,lime)
    f=u.sub(0,-35.5,pi);bands(f,0,.04,.1,97,11.1,3)
    for dx in [-30,0,30]:panes(f,dx,.19,3.5,22,5.65,6,4)
    u.sign('语 心 报 告 厅',0,10.3,6.31,1.26,bronze)
def nucleus():
    begin('入口与广场','语心广场 | 交叉花岗石带与圆形节点')
    t=origin
    t.pg([(-193,-173),(-154,-189),(-103,-160),(44,-150),(85,-109),(123,-62),(271,-48),(275,53),(102,64),(46,106),(-8,105),(-42,89),(-124,81),(-172,64),(-176,22)],-.058,.064,pave)
    for x in [-137,-88,-39,10,59]:
        t.b(x,-20,.007,1.96,190,.005,walk)
    for y in (-107,-60,-13,34,73):t.b(-43,y,.012,204,2.61,.005,lime)
    for i in range(-9,10):t.b(-55,-16+i*8.5,.017,197,.095,.003,'#724e44')
    for s in [-1,1]:t.b(-20,-20,.021,268,6.2,.005,pave2,s*pi/4)
    for x,y,r in [(-10,-100,28),(83,13,24),(3,118,25)]:
        t.c(x,y,.017,r,.038,walk,64);t.c(x,y,.054,r-4,.01,brick,64)
        t.c(x,y,.065,r-7,.01,pave,64);t.c(x,y,.074,r-9,.01,walk if y>90 else brick,64)
        if y>90:
            t.c(x,y,.081,r-13,.12,walk,64)
            f=t.sub(x,y+1,pi)
            f.b(0,0,.15,14.5,1.72,.54,ceiling)
            f.sign('I',-6,0,1.34,1.85,'#fbfaf2','arialbd')
            f.sign('GDUFS',2.24,0,1.34,1.85,'#fbfaf2','arialbd',.8)
            def heart(a,j):
                return (-4.12+1.35*sin(a)**3,j,1.53+.05*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a)))
            for j in [-.26,.26]:f.f([heart(i*pi/30,j) for i in range(60)],'#c71328')
            for i in range(60):
                a=i*pi/30;b=a+pi/30
                f.f([heart(a,-.26),heart(a,.26),heart(b,.26),heart(b,-.26)],'#9b1a2c')
            f.sign('广东外语外贸大学',0,.89,.42,.205,'#ae6059','simkai')
            for i in range(-12,13):
                u=i*1.42;v=-11+.022*u*u
                f.c(u,v,.12,1.51,.38,'#386026',9)
                plant('bush',*f.p(u,v),.55,z=.1)
                for j in range(8):
                    f.c(u+seed.uniform(-1,1),v+seed.uniform(-.66,.66),.43,.145,seed.uniform(.21,.43),seed.choice(['#ffcb50','#ffe75c','#ff9821']),7)
    for x in [-136,-111,-86]:
        for y in [-76,-55,-34,-13]:
            t.b(x,y,.04,7,7,.24,lime);t.b(x,y,.28,6.3,6.3,.06,green)
            plant('tree',*t.p(x,y),.48,z=.32)
    begin('入口与广场','正门南广场 | 新铺沥青、双黄线、人行道与树池')
    t.b(185,0,.012,190,75,.05,tweed)
    t.b(188,0,.063,196,49,.03,slate)
    for s in [-1,1]:
        t.b(188,.55*s,.093,196,.3,.012,yellow)
        for x in range(97,278,12):
            for y in [8,16,23.6]:t.b(x,s*y,.096,5.8,.26,.012,yellow)
        for x in range(112,277,17):
            t.b(x,s*30,.062,7.5,7.5,.5,lime);t.b(x,s*30,.57,5.84,5.84,.016,green)
            plant('tree',*t.p(x,s*30),.65,z=.54)
            if x%2:plant('bench',*t.p(x,s*26),1,t.a+(pi if s>0 else 0),.08)
        for x in range(108,278,34):plant('garden',*t.p(x,s*36),1,z=.05)
    for x,y in [(-150,-107),(-155,37),(48,-78),(48,56),(101,-34),(106,38),(199,-39),(210,41),(266,-40),(266,40)]:plant('high',*t.p(x,y),.97,z=.05)
    for x in [-142,-110,-74,-36,5,46]:
        for y in [-98,67]:plant('garden',*t.p(x,y),1,z=.09)
    for k in range(9):
        for y in [50,-56]:plant('garden',*t.p(106+19*k,y),.85,z=.09)
    begin('入口与广场','外环东路 178 号 | 正门八方校名石')
    # 东北朝向，字面向外环东路
    u=t.sub(291,0,-pi/2)
    u.b(0,5,-.07,110,42,.104,walk)
    u.pg([(-56,24),(55,24),(43,81),(-37,96)],-.066,.079,walk)
    u.b(0,.1,.038,55,14,.23,green)
    u.b(0,.3,.27,42,4,.94,darktile)
    for j,ch in enumerate('广东外语外贸大学'):
        x=(j-3.5)*5.2;u.b(x,0,1.21,4.88,3.95,2.54,rocktile)
        u.sign(ch,x,2.12,2.48,2.13,edge,'STXINGKA')
    u.sign('GUANGDONG   UNIVERSITY   OF   FOREIGN   STUDIES',0,2.42,.765,.83,edge,'arialbd',1.01)
    for i in range(-4,5):
        u.c(i*5,6.32,.28,.29,.22,alum)
        if i%2==0:
            x=i*6 if abs(i)==4 else i*4.5
            if i==0:continue
            plant('pink',*u.p(x,4.4),.37,z=.24)
            for b in range(27):
                a=b*pi/13.5
                u.b(x+1.84*cos(a),4.4+1.35*sin(a),.264,.27,.13,.235,ceiling,a+pi/2)
            for j in range(25):
                a=seed.random()*2*pi;d=seed.random()
                u.c(x+1.15*d*cos(a),4.4+1.06*d*sin(a),.55+seed.random()*.126,.095,.07+seed.random()*.064,seed.choice(['#bf243b','#fa5266','#ec471f']),6)
    for s in [-1,1]:
        u.b(35*s,0,.05,6,8,3.15,champ);u.b(35*s,0,3.21,9,12,.5,edge)
        u.b(35*s,4.1,1.11,5.4,.19,1.61,glazing[2])
        for k in range(7):u.c((25+1.06*k)*s,2,.02,.18,.87,steel)
        plant('palm',*u.p(s*41,-6),1.06)
def bridges():
    # Each vault is open and has individual voussoirs. Dimensions follow the shore crossings.
    for i,(p,q) in enumerate([((822,1414),(928,1337)),((918,1550),(1022,1472)),((1024,1682),(1129,1603))]):
        begin('地貌与水系','语心湖 | 第%d座石拱桥'%(i+1))
        t=Base(p,atan2(q[1]-p[1],q[0]-p[0]));L=math.dist(p,q);w=10.6
        roads.append(([p,q],w,-1,False))
        def top(x):return .08+2.08*sin(pi*x/L)
        cut=.146*L
        for a,b in [(0,cut),(L-cut,L)]:
            t.f([(a,-w/2,top(a)),(a,w/2,top(a)),(b,w/2,top(b)),(b,-w/2,top(b))],chalkstone)
            for s in [-1,1]:
                y=s*w*.5
                t.f([(a,y,-3.15),(b,y,-3.15),(b,y,top(b)),(a,y,top(a))],chalkstone)
                for z,r in [(.04,.19),(.54,.112),(1.06,.156)]:beam(t.p3(a,y,top(a)+z),t.p3(b,y,top(b)+z),r,edge,6)
                for j in range(17):
                    x=a+(b-a)*j/16
                    t.b(x,y,top(x)-.13,.27,.28,.76,edge)
                    if j%4==0:
                        t.b(x,y,top(x)-.13,.52,.52,1.38,edge);t.c(x,y,top(x)+1.25,.17,.28,charcoal,6)
        for j in range(5):
            span=(L-cut*2)/5
            for k in range(16):
                x1=cut+(j+k/16)*span;x2=x1+span/16
                def vault(u):return -2.84+(top(cut+(j+.5)*span)+1.66)*sqrt(max(0,1-((u-.5)/.437)**2))
                z1=vault(k/16);z2=vault((k+1)/16)
                e,f=top(x1),top(x2)
                t.f([(x1,-w/2,e),(x1,w/2,e),(x2,w/2,f),(x2,-w/2,f)],chalkstone)
                t.f([(x1,w/2,z1),(x1,-w/2,z1),(x2,-w/2,z2),(x2,w/2,z2)],walk)
                for s in [-1,1]:
                    y=s*w*.5
                    t.f([(x1,y,z1),(x2,y,z2),(x2,y,f),(x1,y,e)],chalkstone)
                    y+=s*.13
                    t.f([(x1,y,z1-.03),(x2-.02,y,z2-.03),(x2-.02,y,z2+.33),(x1,y,z1+.33)],edge if k%2 else walk)
                    for z,r in [(.04,.19),(.54,.112),(1.06,.156)]:beam(t.p3(x1,y,e+z),t.p3(x2,y,f+z),r,edge,6)
                    t.b(x1,y,e,.27,.26,.54,edge)
                    if k%4==0:
                        t.b(x1,y,e,.52,.52,1.22,edge)
                        t.b(x1,y,e+1.22,.59,.59,.11,chalkstone)
                        t.c(x1,y,e+1.33,.16,.28,charcoal,6)
                    if k==7 and j in [1,3]:plant('pink',*t.p(x1,y),.42,z=e+.32)
        for pt in [p,q]:cyl(*pt,-.09,7,.17,walk,20)
        walkway([(p[0]-14,p[1]+6),p],9)
        walkway([q,t.p(L+38,0)],10.6)
def officesquare():
    begin('入口与广场','行政区 | 湖端阶梯广场与树池')
    u=origin.sub(0,0,0)
    t=Base((1164,1710),.86)
    t.b(13,17,-.052,100,98,.07,pave)
    for i in range(7):
        t.b(13,-27+i*14,.021,100,1.23,.01,lime)
        t.b(-29+i*14,17,.031,1.23,96,.01,lime)
    for j in range(6):
        t.c(-15,17,.047,28-2.36*j,.126*j+.07,edge if j%2 else walk,48)
    t.c(-15,17,.74,13,.31,green,32)
    for i in range(5):plant('bush',*t.p(-15+8*cos(i*1.25),17+8*sin(i*1.25)),1,z=1.)
    for j in [-1,1]:
        for i in range(3):plant('palm',*t.p(8+19*i,17+37*j),.92,z=.04)
    # A座与新景观石
    r=Base((838,1823),0)
    r.b(0,0,-.06,130,24,.095,walk)
    for s in [-1,1]:
        for i in range(4):plant('palm',*r.p(s*(24+12*i),5),.81,z=.03)
    r.b(0,8,.05,13,4,.76,alum)
    for i in range(16):
        a=i*pi/8;b=(i+1)*pi/8
        def rock(a,s,z):return r.p3(5.73*cos(a)*s+.34*sin(3*a),8+1.8*sin(a)*s,z+.16*cos(4*a))
        r.f([rock(a,1,.78),rock(b,1,.78),rock(b,.88,2.13),rock(a,.88,2.13)],'#959284')
        r.f([rock(a,.88,2.13),rock(b,.88,2.13),r.p3(.2,8,2.46)],'#aea997')
    r.sign('广 东 外 语 外 贸 大 学',0,10.08,.52,.29,bronze)
library();auditorium();nucleus();bridges();officesquare()

