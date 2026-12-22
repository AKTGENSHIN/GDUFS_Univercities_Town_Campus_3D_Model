"""语心湖三桥。平面锚点沿用 A01，砌体、花槽及石栏参照 E01–06。
局部 x 顺桥向东，y 指向南侧，横纵断面在米制下生成。单元不叠画道路平面。
"""
def build_stone_bridges():
    try:
        import shapely as sp
    except ModuleNotFoundError:
        sys.path.insert(0,str(SRC/'检查'/'lib'))
        import shapely as sp
    rng=random.Random(58124)
    def shades(tag,colors,rough=.8):
        return [mat('语心湖 · '+tag+str(k+1),s,rough,noise=.17) for k,s in enumerate(colors.split())]
    stones=shades('凿面砌石 ','#bcb8aa #cdcabb #d5d1c7 #c3bdae #d2cec0 #c9c7bb')
    joints=mat('语心湖 · 砂浆缝','#948e80',.92)
    wet=shades('水线风化 ','#72715d #86836b #90907b')
    arch=shades('拱券 ','#d6ccb3 #ccc2ad #dbd3be #c8b99e')
    tile=shades('桥面铺石 ','#b9b4a8 #c3bcad #c3bfb6 #b8b3aa')
    parapet=mat('语心湖 · 白石栏柱','#e4e0d3',.63,noise=.105)
    grey=mat('语心湖 · 青灰勾边','#817e70',.84)
    earth=mat('语心湖 · 槽内土','#503e2f',.93)
    light=mat('语心湖 · 乳白灯罩','#f6e3af',.26,.12)
    twig=mat('语心湖 · 花藤','#6a5b37',.9)
    foliage=shades('垂枝 ','#4d732e #315628 #6b8d36 #739249 #3d632d')
    bracts=shades('花苞 ','#c92768 #e75b96 #b61957 #f380a3')
    global lake_boxes
    lake_boxes=[]
    endpoints=[((822,1414),(928,1337),20.8,61.0),
               ((918,1550),(1022,1472),17.85,61.7),
               ((1024,1682),(1129,1603),14.0,61.3)]
    for number,(p,q,first,last) in enumerate(endpoints,1):
        begin('地貌与水系','语心湖 | 第%d座石拱桥'%number)
        t=Base(p,atan2(q[1]-p[1],q[0]-p[0]))
        scale=hypot(.552253*t.co,.54912*t.si)
        across=hypot(.552253*t.si,.54912*t.co)
        L=math.dist(p,q)*scale
        r=5.3*across
        roads.append(([p,q],10.6,-2,False))
        def pt(x,y,z):return t.p3(x/scale,y/across,z)
        def panel(points,c,rev=False):
            face([pt(*v) for v in (points[::-1] if rev else points)],c)
        def block(x,y,z,w,d,h,c):t.b(x/scale,y/across,z,w/scale,d/across,h,c)
        def rod(a,b,radius,c,n=8):beam(pt(*a),pt(*b),radius/.55,c,n)
        def deck(x):
            f=x/L
            return .15-.18*f+2.39*sin(pi*f)
        def span(a,b,y,v,d,h,c):
            # 随桥面的六面体，v 是相对桥面的底标高。
            za,zb=deck(a)+v,deck(b)+v
            points=[xyz(*pt(x,j,z+k)) for k in (0,h)
                    for x,j,z in ((a,y-d/2,za),(b,y-d/2,zb),(b,y+d/2,zb),(a,y+d/2,za))]
            emit(points,cube,c)

        # 下缘由实际拱腹界定。岸边的实心桥台连续封底，桥台不悬挑到水中。
        wet_width=last-first
        soffit=[(0,-3.08),(first,-3.08)]
        arcs=[]
        for j,(start,frac) in enumerate(zip((0,.167,.381,.652,.865),(.135,.181,.238,.181,.135))):
            center=first+(start+frac*.5)*wet_width
            radius=wet_width*frac*.5
            apex=min(deck(center)-.74,(-.29,.79,1.55,.79,-.29)[j])
            rise=apex+2.64
            inner=[];outer=[]
            for angle in np.linspace(0.,pi,33):
                dx=-cos(angle);dz=sin(angle)
                x=center+radius*dx
                z=-2.64+rise*dz
                inner.append((x,z))
                outer.append((x+.348*dx,z+.348*dz))
            if j:soffit.append((inner[0][0],-3.08))
            soffit.extend(inner)
            soffit.append((inner[-1][0],-3.08))
            arcs.append((inner,outer))
        soffit.append((L,-3.08))
        for (a,u),(b,v) in zip(soffit,soffit[1:]):
            panel([(a,-r,u),(b,-r,v),(b,r,v),(a,r,u)],grey if max(u,v)<-1.97 else stones[0])
        # 纵向灰边和横向拼缝与走行面共面镶嵌，侧栏基座另起石台。
        N=26
        cuts=np.linspace(0,L,4*N+1)
        for a,b in zip(cuts,cuts[1:]):
            for y,v,c in [(-r,-r+.45,stones[1]),(-r+.45,-r+.57,grey),
                          (r-.57,r-.45,grey),(r-.45,r,stones[1])]:
                panel([(a,y,deck(a)),(a,v,deck(a)),(b,v,deck(b)),(b,y,deck(b))],c)
            half=r-.57
            for y,v in zip(np.linspace(-half,half,6)[:-1],np.linspace(-half,half,6)[1:]):
                end=b-.014
                for u,w,m in [(y,v-.012,rng.choice(tile)),(v-.012,v,joints)]:
                    panel([(a,u,deck(a)),(a,w,deck(a)),(end,w,deck(end)),(end,u,deck(end))],m)
            panel([(end,-half,deck(end)),(end,half,deck(end)),(b,half,deck(b)),(b,-half,deck(b))],joints)
        for x,reverse in [(0,True),(L,False)]:
            panel([(x,-r,-3.08),(x,-r,deck(x)),(x,r,deck(x)),(x,r,-3.08)],stones[0],reverse)

        wall_outline=sp.Polygon(soffit+[(x,deck(x)) for x in reversed(cuts)])
        if not wall_outline.is_valid:raise ValueError('桥洞轮廓无效')
        def cladding(band,c,y):
            for g in sp.get_parts(band):
                if g.geom_type!='Polygon' or g.area<1.e-7:continue
                # 凹形薄缝在三角化前先按边界约束，避免 Blender 自动扇分穿入邻砖。
                parts=[g] if len(g.exterior.coords)<=5 and g.equals(g.convex_hull) and not g.interiors else sp.get_parts(sp.constrained_delaunay_triangles(g))
                for part in parts:
                    if part.area<1.e-7:continue
                    coords=list(sp.orient_polygons(part).exterior.coords)[:-1]
                    for side in (-1,1):
                        panel([(x,side*y,z) for x,z in coords],c,side<0)
        # 砌块逐排错缝，在拱券和坡顶处裁断，避免旧版悬空的单片拱圈。
        rings=sp.union_all([sp.Polygon(inner+outer[::-1]) for inner,outer in arcs])
        field=wall_outline.difference(rings)
        for row in range(24):
            z=-3.08+row*.244
            band=field.intersection(sp.box(-1,z,L+1,z+.244))
            if band.is_empty:continue
            x=-.31*(row%2)
            while x<L:
                b=x+rng.uniform(.58,.82)
                brick=band.intersection(sp.box(x,z,b,z+.244))
                if not brick.is_empty:
                    core=brick.intersection(sp.box(x,z,b-.012,z+.232))
                    cladding(brick.difference(core),joints,r)
                    cladding(core,rng.choice(wet if z < -2.03 else stones),r)
                x=b
        for inner,outer in arcs:
            for k in range(len(inner)-1):
                a,b=inner[k:k+2];u,v=outer[k:k+2]
                c=rng.choice(arch) if a[1]>-2.05 else wet[0]
                for s in (-1,1):
                    y=s*(r+.062)
                    panel([(x,y,z) for x,z in (a,b,v,u)],c,s<0)
                    for i,j in ((a,b),(v,u)):
                        panel([(i[0],s*r,i[1]),(i[0],y,i[1]),(j[0],y,j[1]),(j[0],s*r,j[1])],c,s>0)

        def lantern(x,y,z):
            # 小方灯的金属灯脚、乳白玻璃、四棱帽与顶钮。
            block(x,y,z,.145,.145,.045,charcoal)
            block(x,y,z+.046,.122,.122,.164,light)
            for a in (-.064,.064):
                for b in (-.064,.064):
                    block(x+a,y+b,z+.045,.013,.013,.167,charcoal)
            block(x,y,z+.21,.194,.194,.026,charcoal)
            vertices=[xyz(*pt(x+u,y+v,z+.236)) for u,v in
                      [(-.097,-.097),(.097,-.097),(.097,.097),(-.097,.097)]]
            emit(vertices+[xyz(*pt(x,y,z+.304))],[(4,(k+1)%4,k) for k in range(4)],charcoal)
            t.c(x/scale,y/across,z+.296,.034,.038,charcoal,8)
        def trail(x,y,s):
            z=deck(x)+.23
            u=rng.uniform(-.25,.25)
            h=rng.uniform(.18,.84)
            a=(x,y,z-.32)
            for n in range(7):
                f=n/6
                b=(x+u*f+.042*sin(n*1.6),y+s*(.225+.26*min(f*3.,1.)+.05*sin(f*pi)),z+.19*sin(f*pi)-h*f*f)
                rod(a,b,.007,twig,4)
                for flip in (-1,1):
                    d=rng.uniform(.07,.16)*flip
                    i,j,k=b
                    c=rng.choice(foliage)
                    panel([b,(i+d*.43,j+.042,k+.06),(i+d,j+s*.032,k+rng.uniform(.014,.10)),
                           (i+d*.4,j-.04,k+.046)],c)
                    if rng.random()<.36:
                        c=rng.choice(bracts)
                        for ang in (0,2.09,4.18):
                            panel([(i,j,k+.056),(i+.067*cos(ang),j+.067*sin(ang),k+.109),
                                   (i+.056*cos(ang+1.6),j+.056*sin(ang+1.6),k+.114)],c)
                a=b
        # 大柱间四道小柱，扶手与灯脚分开建模，按弧面变化收口。
        stations=np.linspace(.23,L-.23,N+1)
        for s in (-1,1):
            y=s*(r-.18)
            for a,b in zip(stations,stations[1:]):
                span(a,b,y,-.045,.36,.158,parapet)
                for z,rad in ((.61,.047),(.994,.069)):
                    rod((a+.104,y,deck(a+.104)+z),(b-.104,y,deck(b-.104)+z),rad,parapet,10)
                for n in range(1,6):
                    x=a+(b-a)*n/6
                    block(x,y,deck(x)+.076,.138,.16,.913 if n==3 else .537,parapet)
            for x in stations:
                z=deck(x)
                block(x,y,z-.037,.273,.287,1.232,parapet)
                block(x,y,z+1.195,.311,.321,.061,stones[2])
                lantern(x,y,z+1.256)
            for box_id,center in enumerate((.204,.384,.616,.796)):
                x=L*center
                half=L*.066
                line=np.linspace(x-half,x+half,15)
                for a,b in zip(line,line[1:]):
                    span(a,b,s*(r+.27),-.565,.61,.118,stones[0])
                    span(a,b,s*(r+.524),-.45,.102,.482,parapet)
                    span(a,b,s*(r+.525),.032,.134,.045,stones[2])
                    span(a,b,s*(r+.237),-.45,.472,.423,earth)
                for v in (x-half,x+half):block(v,s*(r+.239),deck(v)-.45,.086,.495,.495,stones[1])
                for a in np.linspace(x-half+.15,x+half-.15,21):
                    trail(a,s*(r+.21),s)
                # 保留原有十二株。新增实例在树位确定后再链接，不打乱全校配景顺序。
                for n,a in enumerate(np.linspace(x-half+.54,x+half-.54,11)):
                    if n==5 and box_id in (1,2):continue
                    lake_boxes.append((pt(a,s*(r+.234),deck(a)-.061),t.a))

                if box_id in (1,2):
                    plant('pink',*t.p(x/scale,s*(r+.246)/across),.62,z=deck(x)-.055)
        obj=flush()
        obj['轴长_m']=L
        obj['券孔范围_m']=[first,last]
        obj['西东端标高_m']=[.15,-.03]
        walkway([(p[0]-14,p[1]+6),p],9)
        walkway([q,t.p(L/scale+(46 if number!=3 else 30),0)],10.6)


build_stone_bridges()
