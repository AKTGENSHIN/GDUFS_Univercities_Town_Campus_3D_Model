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
water=mat('语心湖 · 水面','#33756c',.18,.17,noise=.18)
steel=mat('铝合金压边','#929d9e',.36,.65)
# 水纹使用局部坐标，水下河床与岸边实际低于道路
def ripple():
    t=mats[water].node_tree
    n=next(i for i in t.nodes if i.type=='TEX_NOISE');n.inputs['Scale'].default_value=1.7;n.inputs['Detail'].default_value=3
    b=next(i for i in t.nodes if i.type=='BUMP');b.inputs['Strength'].default_value=.17;b.inputs['Distance'].default_value=.12
    b=next(i for i in t.nodes if i.type=='BSDF_PRINCIPLED');b.inputs['Coat Weight'].default_value=.32;b.inputs['Coat Roughness'].default_value=.088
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
    ext=smooth([(588,-8),(640,-8),(799,106),(944,323),(1034,663),(1127,980),(1280,1272),(1476,1458),(1659,1584),(1616,1715),(1534,1969),(1380,2198),(1110,2358),(967,2491),(871,2672),(790,2822),(681,2939),(523,3057),(415,3130),(280,3059),(138,3014),(172,2790),(306,2428),(336,2279),(300,1988),(244,1760),(181,1589),(128,1466),(106,1024),(151,752),(345,355)],2,True)
    global boundary
    ext=shift(ext,-8,True)
    boundary=ext
    lake=smooth([(697,1356),(770,1312),(837,1287),(897,1313),(916,1345),(1011,1478),(1118,1610),(1147,1651),(1097,1713),(928,1851),(910,1845),(1017,1733),(1056,1705),(1035,1673),(1027,1613),(989,1545),(926,1542),(920,1494),(925,1420),(840,1401),(804,1367),(766,1370)],2,True)
    channel=smooth([(370,592),(411,527),(481,662),(551,692),(674,815),(738,832),(994,845),(1007,896),(913,884),(754,922),(800,1048),(747,1067),(729,931),(655,841),(594,782),(486,675)],2,True)
    river=smooth([(1608,-602),(1860,-602),(1420,180),(1180,648),(1171,939),(1303,1251),(1561,1510),(2184,1747),(2480,1757),(2480,1896),(2184,1889),(1500,1621),(1201,1327),(1030,905),(1086,605),(1290,183)],3,True)
    lakes.extend([lake,channel])
    ports=[[(611.98,2155.32),(725.46,2066.66),(752.54,2101.34),(639.07,2189.99)],[(809.2,2014),(865,1882),(945,1918),(837.2,2049.8)]]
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
        joinr(p,q,-.06,-2.48,green,True)
        joinr(q,q,-2.48,-3.9,'#605849',True)
        poly(q,-2.42,0,water)
        strip(q,.82,-2.35,'#7f8a70',loop=True)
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
    start=(739,2084);end=(823.2,2031.9)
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
    begin('道路系统','教学区 | 知行广场西侧路')
    # tie to main gate
    road([(602,1784),(654,1742),(731,1828),(749,1850),(926,1850),(971,1882),(1081,1808)],15,1)
    # bypass edge, high-volume streets 
    outside=[
        [(602,32),(676,67),(763,130),(925,348),(1009,700),(1107,1014),(1272,1308),(1470,1495),(1616,1601)],
        [(199,1562),(246,1576),(319,1601),(539,1715),(732,1929),(880,2175),(1031,2360),(1045,2377)],
        [(166,2990),(221,2980),(319,3011),(415,3072)],
        [(218,1562),(276,1747),(312,1980),(370,2278),(347,2419),(293,2524),(184,2848),(169,3002)],
        [(605,28),(390,383),(203,731),(146,1012),(145,1438),(218,1562)],
        [(395,3067),(508,3022),(652,2910),(759,2805),(843,2655),(934,2471),(1031,2360),(1310,2161),(1469,1982),(1620,1601)],
        [(310,2418),(346,2414)]]
    for i,ps in enumerate(outside):
        begin('道路系统',['外环东路','中环东路','内环东路','贝岗村侧道路','校区西侧道路','东南侧道路','贝岗来路'][i])
        p=smooth(ps,2);road(p,[41,42,38,24,25,27,20][i],2 if i<=2 else 1,smoothing=0,outer=True)
    begin('道路系统','教学区 | 沿湖环线与会堂支路')
    primary=[
    [(590,1797),(617,1775),(660,1736),(585,1670),(480,1639),(416,1581),(422,1505),(426,1384),(427,1223),(474,1054),(561,947),(659,815),(783,810),(933,825),(966,819),(965,726),(929,540),(858,395),(791,267),(725,173),(636,107),(578,86)],
    [(453,1104),(519,1173),(666,1354),(721,1337),(830,1270),(890,1249),(1118,1537),(1189,1647),(1230,1729),(1156,1785),(1074,1830),(951,1939)],
    [(470,1036),(514,1118),(556,1152),(628,1186)],[(657,815),(714,925),(727,1017),(779,1085)],
    [(918,824),(947,936),(998,1046),(1104,1216),(1242,1360),(1327,1511),(1407,1561),(1491,1600)],
    [(1104,1521),(1144,1582),(1192,1588),(1283,1573),(1334,1506)],
    [(1226,1720),(1274,1814),(1308,1889),(1356,1997),(1403,2039),(1424,2060)],
    [(1197,1751),(1248,1815),(1319,1896),(1211,2009),(1058,2077),(991,2199)],
    [(1291,1877),(1180,1826),(1109,1864),(1027,1900)],
    [(1341,1973),(1270,2052),(1217,2060),(1253,2177),(1317,2155)],
    [(966,821),(985,793),(977,737)],[(622,844),(574,778),(501,707),(401,639),(322,621)]]
    primary.extend([[(933,1904),(893,1863),(841,1863),(748,1863),(674,1810)],[(979,1021),(1033,1013),(1097,982)],[(589,142),(558,244),(505,335),(465,388),(393,425)],
                    [(1204,1665),(1187,1697),(1264,1758)],[(494,1565),(564,1663),(646,1707)]])
    for j,p in enumerate(primary):road(p,15.7 if j!=6 else 18,1 if j not in [2,7,9,10] else 0)
    begin('道路系统','生活区 | 校道与宿舍间巷道')
    road([(743,2010),(729,2023),(600,2123),(580,2180),(580,2330),(564,2430),(509,2553),(442,2660),(378,2781),(319,2938),(280,3017)],14,1)
    road([(345,2416),(490,2540),(574,2606),(680,2620),(803,2616),(851,2587)],14,1)
    for p in [[(283,1782),(444,1787),(481,1810),(506,1895)],[(575,2371),(733,2373),(873,2371),(945,2371)],[(580,2235),(664,2251),(752,2254)],[(381,2371),(550,2371)],[(348,1897),(480,1897),(500,1936),(502,2016),(532,2070),(547,2103)],[(472,2650),(673,2635)],[(389,2768),(749,2761)],[(352,2884),(658,2871)]]:
        road(p,7,0,1)
    begin('道路系统','教学区 | 庭园步道')
    paths=[
    [(424,1404),(622,1404),(686,1398),(804,1391),(822,1414)],[(658,1354),(674,1504),(694,1627),(787,1660),(842,1654),(884,1645),(972,1618)],
    [(441,1558),(620,1564),(688,1554),(845,1515),(927,1540)],[(518,1635),(627,1620),(706,1644),(776,1640),(838,1670),(856,1784),(818,1826)],
    [(742,1832),(780,1765),(871,1769),(985,1769),(1020,1761)],[(1098,1754),(1037,1827),(946,1872)],
    [(983,1659),(1003,1641),(1024,1682)],[(919,1552),(935,1578),(1004,1646),(1028,1691)],
    [(547,578),(491,549),(455,452),(421,399)],[(445,379),(540,279),(695,277),(776,296)],
    [(444,390),(449,496),(516,637),(609,703),(674,781)],[(531,846),(554,736),(473,694),(369,642),(292,782),(242,895),(193,1144),(188,1466),(213,1537)],
    [(924,870),(939,915),(1002,1003)],[(509,971),(523,1034),(627,1166)],[(454,673),(339,821),(203,924)],[(551,908),(603,883),(645,890),(700,1020)]]
    for p in paths:walkway(p,6.8)
    # pedestrian links over the north channel
    for p,q,w in [((618,853),(671,795),21),((918,820),(940,912),19)]:
        wall(p,q,-.85,w,.836,walk)
        for sign in (-1,1):
            us=shift([p,q],w*.5*sign);wall(*us,-.9,.67,1.15,edge)
            beam((*us[0],1.12),(*us[1],1.12),.13,steel)
            for x,y,a in intervals(us,3):cyl(x,y,.19,.15,.97,steel,5)
def road(pts,w,kind=0,smoothing=2,outer=False):
    p=smooth(pts,smoothing);roads.append((p,w,kind,outer))
    z=-.018+.00017*len(roads)
    strip(p,w+7,-.051+.0001*len(roads),walk if outer else tweed)
    strip(p,w,z,slate)
    for sign in (-1,1):
        strip(p,.55,z+.002,edge,w*.5*sign)
        if kind:strip(p,.25,z+.003,white_c,(w*.5-.62)*sign)
    if kind:
        for sign in (-1,1):
            strip(p,.22,z+.004,yellow,.34*sign)
            if kind==2:
                for d in (.17,.33):
                    for x,y,a in intervals(shift(p,sign*w*d),14,3):box(x,y,z+.006,6,.24,.002,white_c,a)
        if outer:
            for x,y,a in intervals(p,131,13):
                plant('car',x-sin(a)*w*.25,y+cos(a)*w*.25,.99,a,.008)
        for sign in (-1,1):
            side=shift(p,(w*.5+2)*sign)
            for x,y,a in intervals(side,61,12+(sign+1)*8):plant('lamp',x,y,.95,a-sign*pi/2)
            if outer:
                for x,y,a in intervals(shift(p,(w*.5+9)*sign),22,5):plant('tree',x,y,1.02)
def walkway(p,w=6,c=walk):
    p=smooth(p,1);strip(p,w,-.036+.0001*len(roads),c);roads.append((p,w,-1,False))
white_c=chalk
layout()


