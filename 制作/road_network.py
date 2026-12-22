"""由同一组中心线裁切道路、步道、标线、护栏及物件占地。
平面计算用 A01 像素，最终高程和比例在 road_surfaces.py 和 build.py 统一处理。
"""
def construct_roads():
    import runpy
    try:
        import shapely as sp
    except ModuleNotFoundError:
        sys.path.insert(0,str(SRC/'检查'/'lib'))
        import shapely as sp

    refs,lines,bodies,names = {},{},{},{}
    paths = [sp.LineString(p).buffer(w/2) for p,w,k,_ in roads if k==-1]
    def add(key,name,w,kind,pts,start=None,end=None,smoothness=2,outer=False):
        pts=list(pts)
        for idx,target in [(0,start),(-1,end)]:
            if target:
                ref=lines[target]
                pts[idx]=ref.interpolate(ref.project(sp.Point(pts[idx]))).coords[0]
        pts=smooth(pts,smoothness)
        refs[key]=(pts,w,kind,outer)
        roads.append(refs[key])
        names[key]=name
        lines[key]=sp.LineString(pts)
        # 主轴尽头是正门字墙，圆头会多延伸半个路宽。
        cap='flat' if key in ('main','parking','parking_w') else 'round'
        bodies[key]=lines[key].buffer(w/2,quad_segs=6,cap_style=cap)
    def path(pts,w):
        pts=smooth(pts,1)
        roads.append((pts,w,-1,False))
        paths.append(sp.LineString(pts).buffer(w/2,quad_segs=4))
    runpy.run_path(str(SRC/'road_layout.py'))['layout'](add,path,origin.p)

    def paint(g,z,col):
        # 大带孔轮廓按局部网格切片，避免在全校地形的 CDT 中引入跨区长边。
        if g.is_empty:return
        for p in sp.get_parts(g):
            if p.geom_type!='Polygon' or p.area<.0002:continue
            if len(p.interiors) or len(p.exterior.coords)>80:
                x,y,u,v=p.bounds
                if max(u-x,v-y)<12:
                    paint(sp.constrained_delaunay_triangles(p),z,col)
                elif u-x>v-y:
                    for a,b in [(x-1,(x+u)/2),((x+u)/2,u+1)]:
                        paint(p.intersection(sp.box(a,y-1,b,v+1)),z,col)
                else:
                    for a,b in [(y-1,(y+v)/2),((y+v)/2,v+1)]:
                        paint(p.intersection(sp.box(x-1,a,u+1,b)),z,col)
                continue
            pts=list(p.exterior.coords)[:-1]
            if p.exterior.is_ccw:pts.reverse()
            face([(x,y,z) for x,y in pts],col)

    def rounded(g,r):
        return g.buffer(r,quad_segs=5).buffer(-r,quad_segs=5).simplify(.045)
    def band(line,w):
        return line.buffer(w/2,cap_style='flat',quad_segs=3)
    def stripe(p,q,w):
        return band(sp.LineString([p,q]),w)
    def segment(x,y,a,x1,x2,d,w):
        def p(t):return x+cos(a)*t-sin(a)*d,y+sin(a)*t+cos(a)*d
        return stripe(p(x1),p(x2),w)

    raw=sp.union_all(list(bodies.values()))
    full=rounded(raw,4.8).union(raw)
    voids=sp.union_all([sp.Polygon(p).buffer(.6) for p in portals+lakes])
    foot=full.buffer(3.85,quad_segs=4).simplify(.07)
    extra=sp.union_all(paths).difference(voids)
    begin('道路系统','步行系统 | 桥头与楼间步道')
    paint(extra,-.039,walk)
    begin('道路系统','路侧铺装 | 外围人行道与校内透水砖')
    paint(foot,-.037,tweed)
    street=sp.union_all([bodies[k] for k,r in refs.items() if r[3]])
    paint(street.buffer(3.8,quad_segs=4).simplify(.06),-.036,walk)
    begin('道路系统','路口 | 圆角及连续浅灰路缘')
    paint(full.buffer(.52,quad_segs=3).simplify(.03),-.024,edge)
    paint(full.difference(raw),-.02,slate)
    for k,g in bodies.items():
        begin('道路系统',names[k])
        paint(g,-.017,slate)

    # 路口以两条道路的公共区域外扩，停止线、斑马线与分道线共用避让轮廓。
    joints=[]
    for i,(k,g) in enumerate(bodies.items()):
        for t in list(bodies)[:i]:
            if g.intersects(bodies[t]):
                joints.append(g.intersection(bodies[t]).buffer(5.5,quad_segs=4))
    junction=sp.union_all(joints)
    bars=[];reserved=[]
    for k,x,y in [('middle',597,1780),('middle',679,1869),
                  ('outer',1090,956),('outer',1123,1056),('east',1384,2091),
                  ('east',840,2653),('west_s',363,2389),('west_n',272,694),
                  ('spine',573,2212),('spine',558,2444),('gate2',548,2573),
                  ('west',449,1191),('lake',948,1323),('lake',1049,1452),
                  ('lake',1142,1579),('west',697,1796),('west_gate',828,1860),('west_gate',884,1860)]:
        l=lines[k];w=refs[k][1]
        d=l.project(sp.Point(x,y))
        pt=l.interpolate(d);x,y=pt.coords[0]
        u,v=l.interpolate(d+1).coords[0];a=atan2(v-y,u-x)
        pad=segment(x,y,a,-8,8,0,w+2)
        if any(pad.intersects(r) for r in reserved):continue
        reserved.append(pad)
        n=round((w-1)/1.65)
        for i in range(n):
            bars.append(segment(x,y,a,-3.7,3.7,(i-(n-1)/2)*1.65,.82))
        for sign in (-1,1):
            bars.append(segment(x,y,a+pi/2,.4*sign,(w/2-.8)*sign,sign*6.7,.55))
    crossings=sp.union_all(reserved)
    gate_spans=[sp.LineString([b for idx,_,b in gate_wings if idx==i]) for i in (1,2,4,5)]
    gate_zone=sp.union_all(gate_spans).buffer(11)
    keep=full.difference(junction.union(crossings))
    white=[];gold=[];islands=[]
    for k,(p,w,kind,outer) in refs.items():
        if kind==0:continue
        if kind==2:
            islands.append(band(lines[k],3.6))
            for s in (-1,1):
                gold.append(band(lines[k].offset_curve(2.09*s),.28))
                for off in ([.202,.342] if w>35 else [.278]):
                    for x,y,a in intervals(shift(p,s*w*off),15,7):
                        white.append(segment(x,y,a,-3,3,0,.27))
        elif outer:
            for s in (-1,1):gold.append(band(lines[k].offset_curve(.47*s),.28))
        elif k=='gate2':
            # K07 显示校道两侧白实线和中间黄虚线。门前的网格区不再叠线。
            clear=keep.difference(gate_zone.buffer(3))
            for sign in (-1,1):
                white.append(band(lines[k].offset_curve(sign*(w/2-.85)),.245).intersection(clear))
            for x,y,a in intervals(p,12,6):
                dash=segment(x,y,a,-2.7,2.7,0,.265)
                if clear.contains(dash):gold.append(dash)
        else:
            gold.append(band(lines[k],.26).difference(gate_zone))
    begin('道路系统','市政道路 | 分隔带与车道线')
    paint(sp.union_all(islands).intersection(keep),-.012,mat('道路 · 分隔带标线','#a7a389',.81))
    paint(sp.union_all(white).intersection(keep),-.008,chalk)
    paint(sp.union_all(gold).intersection(keep),-.009,yellow)
    paint(band(full.buffer(-.78).boundary,.245).intersection(street.buffer(1)),.001,chalk)
    begin('道路系统','路口 | 人行横道与停止线')
    paint(sp.union_all(bars).intersection(full.buffer(-.5)),.003,white_c)
    begin('道路系统','生活区 | 门前网格线与过街斑马线')
    for tone,col in [('黄',yellow),('白',chalk)]:
        strokes=sp.union_all([sp.Polygon(pts) for pts,t in gate_paint if t==tone])
        paint(strokes.intersection(full),.005,col)
    begin('道路系统','正门南广场 | 双黄线与虚线')
    for s in (-1,1):
        paint(stripe(origin.p(102,.55*s),origin.p(251,.55*s),.31),-.009,yellow)
        for u in range(109,243,12):
            for v in (8,16,23.5):
                paint(stripe(origin.p(u-2.9,v*s),origin.p(u+2.9,v*s),.27),-.008,yellow)

    # 北涌两处桥面随车道与步道连续镶嵌，下部为独立梁体。
    for k,title in [('west','西桥'),('east_loop','东桥')]:
        begin('人行设施','北涌 | '+title+'梁板及栏杆')
        center=lines[k]
        span=center.intersection(sp.Polygon(lakes[1]).buffer(4))
        for line in sp.get_parts(span):
            if line.length<3:continue
            p=list(line.coords);w=refs[k][1]+6.6
            for a,b in zip(p,p[1:]):wall(a,b,-.94,w,.84,walk)
            for sign in (-1,1):
                side=shift(p,sign*(w/2-.65))
                for a,b in zip(side,side[1:]):
                    wall(a,b,-.17,.65,.38,edge)
                    for z in (.54,1.16):beam((*a,z),(*b,z),.095,steel)
                for x,y,a in intervals(side,3.6):box(x,y,.17,.34,.34,1.06,edge,a)
    # 所有配景在实例化前再按完整路网检查，含后续脚本布置的树、车与灯。
    fence_paths=[sp.LineString(shift(refs[k][0],s*(refs[k][1]/2+6.5))) for k,s in
                 [('outer',1),('middle',-1),('middle',1),('west_s',-1),('west_n',-1),('east',-1),('inner',-1)]]
    walk_mask=foot.union(extra).buffer(.72)
    green_exclusion=walk_mask.union(sp.union_all(fence_paths).buffer(.94)).union(gate_zone)
    drive=full.buffer(1.1)
    no_park=junction.union(crossings).buffer(5).union(gate_zone.buffer(5))
    rail_mask=walk_mask.union(junction).union(voids)
    for g in (green_exclusion,drive,no_park,rail_mask,full):sp.prepare(g)
    def fence_clear(x,y,prev):
        q=sp.LineString([prev,(x,y)]) if prev else sp.Point(x,y)
        return not rail_mask.intersects(q)
    def road_clear(k,x,y,z,s,a):
        if k=='lamp' and sp.contains_xy(gate_zone,x,y):return False
        if k=='car':
            if z>.045:return not sp.contains_xy(drive,x,y)
            if sp.contains_xy(no_park,x,y):return False
            return full.contains(segment(x,y,a,-4.3*s,4.3*s,0,3.7*s))
        if k in ('pine','palm','bush','pink','tree'):
            return not sp.contains_xy(green_exclusion,x,y)
        return not sp.contains_xy(drive,x,y)
    for key,(p,w,kind,outer) in refs.items():
        if not kind:continue
        for sign in (-1,1):
            for x,y,a in intervals(shift(p,sign*(w*.5+2.55)),59,19):
                if not sp.contains_xy(no_park,x,y):plant('lamp',x,y,.95,a-sign*pi/2)
            if outer:
                for x,y,a in intervals(shift(p,sign*(w*.5+10.5)),20,11):
                    plant('tree',x,y,1.05)
                lane=.38 if key=='inner' else (.272 if kind==2 else .267)
                for x,y,a in intervals(shift(p,sign*w*lane),131,42 if sign==1 else 91):
                    plant('car',x,y,.98,a+(pi if sign<0 else 0),-.014)
    return refs,fence_clear,road_clear


road_refs,fence_clear,road_clear=construct_roads()
