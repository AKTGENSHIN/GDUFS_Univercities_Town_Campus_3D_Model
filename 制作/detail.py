# 细部按照片取色或由周边材质推测。车位与人行横道只作景观布置。
def surfaces():
    for key in [rocktile,darktile]:
        t=mats[key].node_tree
        n=next(i for i in t.nodes if i.type=='TEX_NOISE')
        n.inputs['Scale'].default_value=16 if key==rocktile else 6.4
        b=next(i for i in t.nodes if i.type=='BUMP')
        b.inputs['Strength'].default_value=.71 if key==rocktile else .26
        b.inputs['Distance'].default_value=.055
    for key,l,d,th,ang in [(pave,.62,.3,.007,-.648),(pave2,.61,.33,.005,-.648),(walk,.82,.49,.008,-.648),(tweed,.33,.17,.004,0),(brick,.61,.32,.006,-.648)]:
        t=mats[key].node_tree;nd=t.nodes;conn=t.links.new
        coord=next(i for i in nd if i.type=='TEX_COORD')
        ramp=next(i for i in nd if i.type=='VALTORGB')
        bs=next(i for i in nd if i.type=='BSDF_PRINCIPLED')
        bump=next(i for i in nd if i.type=='BUMP')
        turn=nd.new('ShaderNodeMapping');turn.location=(-650,-340)
        turn.inputs['Rotation'].default_value[2]=ang;conn(coord.outputs['Object'],turn.inputs['Vector'])
        til=nd.new('ShaderNodeTexBrick');til.location=(-414,-393)
        til.offset=.5 if key in [walk,tweed] else 0
        til.inputs['Scale'].default_value=1
        til.inputs['Brick Width'].default_value=l;til.inputs['Row Height'].default_value=d
        til.inputs['Mortar Size'].default_value=th*.5;til.inputs['Mortar Smooth'].default_value=.69
        til.inputs['Color1'].default_value=(.88,.86,.85,1)
        til.inputs['Color2'].default_value=(1.1,1.085,1.08,1)
        til.inputs['Mortar'].default_value=(.41,.39,.39,1)
        conn(turn.outputs[0],til.inputs[0])
        tint=nd.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.82
        tint.location=(-95,368);conn(ramp.outputs[0],tint.inputs[1]);conn(til.outputs['Color'],tint.inputs[2])
        conn(tint.outputs[0],bs.inputs['Base Color'])
        bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.005
        conn(til.outputs['Color'],bump.inputs['Height'])
    t=mats[water].node_tree
    b=next(i for i in t.nodes if i.type=='BUMP')
    b.inputs['Strength'].default_value=.33
    n=next(i for i in t.nodes if i.type=='TEX_NOISE');n.inputs['Scale'].default_value=4.3
    b=next(i for i in t.nodes if i.type=='BSDF_PRINCIPLED');b.inputs['Coat Weight'].default_value=.18
    b.inputs['Roughness'].default_value=.25
def minor():
    rr=random.Random(344)
    begin('道路系统','体育馆北侧 | 硬地与停车线')
    for y,x,n in [(303,572,37),(322,572,37),(333,572,38),(350,576,39),(367,711,17),(388,711,18),(400,711,19)]:
        for i in range(n+1):
            u=x+4.88*i
            box(u,y,.047,.21,9.76,.009,chalk)
            if i<n and rr.random()<.25:plant('car',u+2.44,y,rr.uniform(.95,1.04),rr.choice([1,-1])*pi/2,.06)
        box(x+2.44*n,y+(4.8 if y in (322,350,388) else -4.8),.047,4.88*n,.24,.01,chalk)
    for x in [570,625,682,742]:
        plant('lamp',x,292,1,pi/2)
    for p,q in [((545,286),(561,324)),((698,412),(705,443)),((750,446),(877,454)),((877,454),(913,480)),((783,439),(856,437)),((848,438),(852,462)),((609,397),(641,363))]:
        walkway([p,q],12,slate)
    for p,q in [((573,372),(689,375)),((627,153),(716,230)),((599,209),(700,235)),((558,287),(580,227)),((794,451),(849,454)),((952,651),(918,491)),((181,1042),(183,1299)),((195,1007),(192,1303)),((416,1025),(409,1280)),((459,739),(498,748)),((266,843),(371,677)),((283,688),(223,843)),((560,811),(493,901)),((415,1507),(425,1418)),((771,909),(912,897)),((804,914),(896,906)),((906,984),(912,951)),((924,966),(918,930)),((942,923),(975,888)),((1011,1060),(1073,1159)),((1010,1125),(1046,1181)),((961,1199),(1037,1212)),((877,1348),(899,1319)),((696,1363),(771,1326)),((761,1375),(824,1342)),((440,1271),(455,1371)),((650,995),(676,1049)),((641,1003),(671,1055)),((666,946),(681,1015)),((883,1837),(942,1779))]:
        for x,y,a in intervals([p,q],rr.uniform(14,19),3):
            x+=rr.uniform(-2.1,2.1);y+=rr.uniform(-2.1,2.1)
            if any(inside(x,y,p) for p in lakes+portals):continue
            plant('tree',x,y,rr.uniform(.95,1.52))
            if rr.random()<.87:plant('bush',x-1,y-5,rr.uniform(.8,1.7))
    # 近景道路的入口人行横道
    begin('道路系统','路口 | 过街与让行标线')
    for idx in (1,2,3,4,5,6):
        path,w,kind,ext=roads[idx]
        L=sum(math.dist(i,j) for i,j in zip(path,path[1:]))
        for s in [47,L-48]+({1:[1118],2:[771],4:[830],5:[685],6:[1190]}.get(idx,[])):
            x,y,a=next(intervals(path,9999,s));t=Base((x,y),a)
            for n in range(-int(w/3.35),int(w/3.35)+1):
                t.b(0,n*1.58,.008,7.5,.75,.004,white_c)
            for sign in [-1,1]:t.b(-sign*6.3,w*.26*sign,.008,.62,w*.45,.005,white_c)
    # 南门道路横向排水格栅和岗前分流柱
    begin('入口与广场','正门 | 岗亭侧缘')
    t=origin.sub(291,0,-pi/2)
    for x in (-1,1):
        for i in range(11):
            t.c(x*34,10+.48*i,.04,.15,.85,steel)
        t.b(x*32,22,.036,33,.77,.01,alum)
        for i in range(67):t.b(x*(16+i*.49),22,.047,.125,.72,.005,steel)
    # 下穿通道可见段的压顶、防护栏和墙面照明
    begin('人行设施','下穿通道 | 扶手、分缝与照明')
    p,q,r,s=portals[1]
    for x,y in [(p,q),(s,r)]:
        for u,v,a in intervals([x,y],3.38):
            cyl(u,v,.27,.091,.98,steel,7)
            cyl(u,v,-4.32,.133,4.54,edge,7)
        for h in [.69,1.24]:beam((*x,h),(*y,h),.124,steel)
    for u,v,a in intervals([(739,2084),(823.2,2031.9)],9,3):
        box(u,v,-1.37,2.9,.74,.16,lime,a)
    # 民用围栏以分段立柱和两道水平杆简化。入口与横路留出缺口。
    begin('道路系统','外围绿带 | 分段护栏')
    for idx,side in [(1,1),(2,-1),(2,1),(4,-1),(5,-1),(6,-1)]:
        path,w,kind,ext=roads[idx]
        p=shift(path,(w*.5+6.5)*side)
        prev=None
        for x,y,a in intervals(p,5.85,21):
            if min(math.dist((x,y),poi) for poi in [(620,80),(329,599),(234,1524),(260,1710),(362,2401),(175,2969),(1031,2360),(1046,997),(814,2597),(1424,2060),(1620,1601),(605,1774),(738,2045),(790,1985),(280,3014),(1402,2041)])<53:
                prev=None;continue
            if not inside(x,y,boundary):prev=None;continue
            box(x,y,-.092,.3,.31,1.41,charcoal,a)
            if prev:
                wall(prev,(x,y),-.085,.66,.33,walk)
                for h in [.58,1.24]:wall(prev,(x,y),h,.138,.082,steel)
                for t in (.25,.5,.75):box(x*t+prev[0]*(1-t),y*t+prev[1]*(1-t),.24,.081,.105,1,steel,a)
            prev=(x,y)
def seat_letters():
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type!='FONT':continue
        s=o.data.body
        if s=='I' or s=='GDUFS':
            v=[i[1] for i in o.bound_box]
            o.scale.y=1.44/(max(v)-min(v))
            o.location.z=.685-min(v)*o.scale.y
            if s=='GDUFS':
                u=[i[0] for i in o.bound_box];o.scale.x=5.10/(max(u)-min(u))
        if s.startswith('GUANGDONG   UNIVERSITY'):
            u=[i[0] for i in o.bound_box];o.scale.x=20.6/(max(u)-min(u))
surfaces();minor();seat_letters()
