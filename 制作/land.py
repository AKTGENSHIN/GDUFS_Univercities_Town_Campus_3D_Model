# 路线、岸线与总平面，北向上。长度单位见 build.py。
grass=mat('绿地 · 草坡','#628443',.92,noise=.38)
green=mat('绿地 · 湖岸草坡','#7b984f',.88,noise=.39)
slate=mat('细砾沥青','#565960',.87,noise=.26)
walk=mat('人行道 · 暖灰花岗岩','#c7bba4',.78,noise=.23)
tweed=mat('人行道 · 透水砖','#b78b76',.84,noise=.28)
chalk=mat('道路 · 冷白标线','#fbf4dc',.69)
yellow=mat('道路 · 黄色标线','#ffbd35',.73)
edge=mat('花岗岩压顶','#dddbcd',.72,noise=.16)
brick=mat('广场 · 赤陶铺地','#b56e59',.86,noise=.23)
lime=mat('灰白面砖','#e4ddd0',.71,noise=.19)
charcoal=mat('黑色铁件','#262e36',.46,.6)
water=mat('语心湖 · 水面','#294836',.072,.31,noise=.12)
steel=mat('铝合金压边','#929d9e',.36,.65)
# 水纹使用局部坐标，水下河床与岸边实际低于道路
def ripple():
    t=mats[water].node_tree
    n=next(i for i in t.nodes if i.type=='TEX_NOISE');n.inputs['Scale'].default_value=1.7;n.inputs['Detail'].default_value=3
    b=next(i for i in t.nodes if i.type=='BUMP');b.inputs['Strength'].default_value=.046;b.inputs['Distance'].default_value=.058
    b=next(i for i in t.nodes if i.type=='BSDF_PRINCIPLED');b.inputs['Coat Weight'].default_value=.7;b.inputs['Coat Roughness'].default_value=.033
ripple()
def smooth(p,n=2,loop=False):
    for _ in range(n):
        b=[] if loop else [p[0]]
        for (x,y),(u,v) in zip(p,p[1:]+(p[:1] if loop else [])):
            b.extend([(.75*x+.25*u,.75*y+.25*v),(.25*x+.75*u,.25*y+.75*v)])
        p=b if loop else b+[p[-1]]
    return p
def inside(x,y,p):
    ok=False
    for (a,b),(u,v) in zip(p,p[1:]+p[:1]):
        if (b>y)!=(v>y) and x<a+(y-b)*(u-a)/(v-b):ok=not ok
    return ok
def shift(p,d,loop=False):
    def norm(a,b):
        x=b[0]-a[0];y=b[1]-a[1];k=hypot(x,y)+1e-10;return (-y/k,x/k)
    out=[]
    for i,(x,y) in enumerate(p):
        l=norm(p[i-1],p[i]) if i or loop else norm(p[0],p[1])
        r=norm(p[i],p[(i+1)%len(p)]) if i<len(p)-1 or loop else l
        k=d/max(.55,1+l[0]*r[0]+l[1]*r[1]);out.append((x+(l[0]+r[0])*k,y+(l[1]+r[1])*k))
    return out
def joinr(p,q,z,h,c,loop=False):
    for i in range(-int(loop),len(p)-1):
        a,b,d,e=p[i],p[i+1],q[i+1],q[i]
        face([(*a,z),(*e,h),(*d,h),(*b,z)],c)
def strip(p,w,z,c,d=0,loop=False):
    joinr(shift(p,d-w/2,loop),shift(p,d+w/2,loop),z,z,c,loop)
def intervals(p,step,off=0):
    pos=off
    for (x,y),(u,v) in zip(p,p[1:]):
        a=atan2(v-y,u-x);L=hypot(u-x,v-y)
        while pos<L:
            yield x+cos(a)*pos,y+sin(a)*pos,a
            pos+=step
        pos-=L
def fillminus(ext,holes,z,c):
    # constrained triangulation with holes, preserving the exact shoreline
    vs=[];ff=[]
    for pl in [ext]+holes:
        ff.append(list(range(len(vs),len(vs)+len(pl))));vs.extend(Vector(p) for p in pl)
    v,e,f,*_=geometry.delaunay_2d_cdt(vs,[],ff,0,1e-4)
    for t in f:
        a,b,d=[v[i] for i in t];x,y=(a+b+d)/3
        if inside(x,y,ext) and not any(inside(x,y,p) for p in holes):
            face([(v[i].x,v[i].y,z) for i in t[::-1]],c)
ask=[];roads=[];lakes=[];portals=[];avoid=[]
def plant(t,x,y,s=1,a=None,z=-.045):
    ask.append((t,x,y,z,s,a))
def prof(p,q,t,d=0):
    a=atan2(q[1]-p[1],q[0]-p[0])
    return p[0]+cos(a)*t-sin(a)*d,p[1]+sin(a)*t+cos(a)*d
def layout():
    begin('地貌与水系','场地 | 中环东路两侧及外围背景')
    ext=smooth([(579,0),(653,0),(801,105),(943,312),(1044,637),(1118,913),(1255,1200),(1445,1420),(1601,1538),(1692,1590),(1667,1713),(1494,2015),(1388,2164),(1102,2366),(944,2587),(809,2811),(699,2944),(514,3076),(396,3147),(279,3008),(89,2918),(114,2839),(270,2447),(256,2354),(335,2280),(272,1965),(207,1680),(102,1594),(102,1507),(105,1258),(104,1045),(161,803),(269,545)],2,True)
    global boundary
    ext=shift(ext,-8,True)
    boundary=ext
    lake=smooth([(697,1356),(770,1312),(837,1287),(897,1313),(916,1345),(1011,1478),(1118,1610),(1147,1651),(1097,1713),(928,1851),(910,1845),(1017,1733),(1056,1705),(1035,1673),(1027,1613),(989,1545),(926,1542),(920,1494),(925,1420),(840,1401),(804,1367),(766,1370)],2,True)
    channel=smooth([(337,611),(366,548),(436,636),(498,695),(608,790),(717,833),(899,842),(1019,862),(1041,903),(942,879),(882,911),(753,923),(764,981),(785,1053),(735,1070),(727,975),(679,918),(621,829),(559,783),(474,703),(394,645)],2,True)
    river=smooth([(1608,-602),(1860,-602),(1420,180),(1180,648),(1171,939),(1303,1251),(1561,1510),(2184,1747),(2480,1757),(2480,1896),(2184,1889),(1500,1621),(1201,1327),(1030,905),(1086,605),(1290,183)],3,True)
    lakes.extend([lake,channel])
    ports=[[(611.98,2155.32),(725.46,2066.66),(752.54,2101.34),(639.07,2189.99)],[(823.6,2003.2),(865,1882),(945,1918),(851.6,2039)]]
    portals.extend(ports)
    fillminus(ext,lakes+ports,-.06,grass)
    rim=shift(ext,-2,True)
    joinr(ext,rim,-.06,-1.84,'#918365',True)
    joinr(rim,rim,-1.84,-7.3,'#bfaf93',True)
    joinr(rim,ext,-7.3,-8.1,'#897960',True)
    poly(ext,-8.16,.06,'#6b6557')
    begin('地貌与水系','展示台 | 中性背景，可隐藏')
    box(795,1576,-8.5,36000,36000,.32,mat('展示台 · 米灰','#c6d0ce',.96))
    for k,p in enumerate(lakes):
        begin('地貌与水系',['语心湖 | 草坡与水面','北涌 | 体育馆与德馨楼之间','外围河道 | 环境参照'][k])
        if area(p)<0:p.reverse()
        q=shift(p,5 if not k else 8,True)
        if not k:
            # 石质驳岸沿水线收口，替代浮在湖面上的窄色片。
            lip=shift(p,4.35,True)
            joinr(p,lip,-.06,-2.079,green,True)
            joinr(lip,q,-2.079,-2.079,mat('语心湖 · 驳岸盖石','#887d68',.81,noise=.3),True)
            joinr(q,q,-2.079,-2.32,'#635f4e',True)
            joinr(q,q,-2.32,-3.9,'#434936',True)
        else:
            joinr(p,q,-.06,-2.48,green,True)
            joinr(q,q,-2.48,-3.9,'#605849',True)
            strip(q,.82,-2.35,'#7f8a70',loop=True)
        poly(q,-2.42,0,water)
    # 凤凰山局部起伏
    begin('地貌与水系','凤凰山 | 林地起伏估计')
    for cx,cy,rx,ry,h,a in [(951,1991,89,39,8,-.82),(988,2085,60,64,5.8,0),]:
        last=None
        for j in range(11):
            r=1-.096*j
            t=[(cx+x*cos(a)-y*sin(a),cy+x*sin(a)+y*cos(a)) for x,y in ring(0,0,rx*r,42,ry*r)]
            z=h*(1-r*r)**2-.08
            if last:joinr(last,t,prev,z,grass,True)
            last=t;prev=z
        poly(t,z,0,grass)
    # sinking plaza, east side of the pedestrian underpass
    begin('人行设施','知行广场 | 下穿通道与教学区台阶')
    p,q,r,s=ports[1]
    for u,v in [(p,q),(r,s),(q,r)]:
        wall(u,v,-4.85,1.25,4.92,walk);wall(u,v,.08,1.46,.32,edge)
    poly(ports[1],-4.82,.17,walk)
    start=(739,2084);end=(837.6,2021.1)
    wall(start,end,-4.84,23.8,.19,tweed);wall(start,end,-1.22,22,.73,walk)
    for sign in (-1,1):
        t=shift([start,end],10.5*sign);wall(*t,-4.74,1,3.84,lime)
    m=ports[0]
    for u,v in [(m[1],m[2]),(p,s)]:
        wall(u,v,-1.28,3.3,1.18,edge)
    def mix(a,b,f):return (a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
    for j in range(30):
        h=.157*j
        t=.52+j*.016
        pts=[mix(p,q,t),mix(p,q,t+.0162),mix(s,r,t+.0162),mix(s,r,t)]
        poly(pts,-4.69,h+.11,edge if j%2 else lime)
    for f in (.08,.92):
        u,v=mix(p,s,f),mix(q,r,f)
        wall(mix(u,v,.12),mix(u,v,.48),-4.65,4.6,.62,green)
        for x,y,a in intervals([mix(u,v,.12),mix(u,v,.48)],4.4,1):plant('bush',x,y,.8,0,-4.15)
    poly([(699,1843),(730,1820),(917,1820),(958,1864),(940,1917),(865,1882),(825,1979),(728,1932)],-.052,.045,tweed)
    # retaining pattern across upper terrace
    for j in range(7):
        wall((741,1836+j*6),(924,1836+j*6),-.007,.36,.012,edge)
def walkway(p,w=6):
    roads.append((smooth(p,1),w,-1,False))
white_c=chalk
layout()


