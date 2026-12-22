"""道路外缘的校园铁栅栏。由 detail.py 在道路、门房与通道轮廓成形后调用。

生活区竖杆、矛头和高低交错的横档取自南方+ 2018-01-04 走访照片。
教学区按 B02、H02 及学校 2019-05-30 围蔽工程公告保留铁艺与柱头灯。
位置沿 A01 道路边界拟合。高度、颜色、栏距与灯位均为外观推定。
"""


def build_perimeter():
    import shapely as sp

    flush()
    collection_name='道路系统'
    cache={}
    fence_materials=[
        mat('校界 · 生活区炭灰铁艺','#363f4a',.42,.35),
        mat('校界 · 教学区灰色铁艺','#53626d',.43,.35),
        mat('校界 · 压铸枪灰饰头','#626d76',.32,.47),
        mat('校界 · 混凝土矮基','#aea699',.88,noise=.2),
        mat('校界 · 灯罩乳白玻璃','#eee9d6',.29,.03),
        mat('校界 · 黑钢底座','#2f363e',.54,.34)]
    # 共享标准栏片。仅沿本地 X 轴调整跨长，避免为数万根竖杆复制网格。
    def template(n,study,light,end):
        key=(n,study,light,end)
        if key in cache:return cache[key]
        pts=[];polys=[];indices=[]
        length=(n+1)*.137
        paint=int(study)
        def extrusion(x,rings,color,y=0):
            k=len(pts)
            for z,w,d in rings:
                pts.extend([(x+u*w/2,y+v*d/2,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))])
            polys.append((k+3,k+2,k+1,k))
            for i in range(len(rings)-1):
                a=k+4*i
                for j in range(4):
                    b=a+(j+1)%4
                    polys.append((a+j,b,b+4,a+j+4))
            a=k+4*(len(rings)-1)
            polys.append((a,a+1,a+2,a+3))
            indices.extend([color]*(2+4*(len(rings)-1)))

        def rect(x,z,w,d,h,color,y=0):
            extrusion(x,[(z,w,d),(z+h,w,d)],color,y)

        def post(x,lamp):
            # 每一跨仅自带左立柱，末跨补右柱，转角没有成对重叠的立柱。
            rect(x,-.14,.214,.226,.219,3)
            rect(x,.075,.174,.168,.029,5)
            rect(x,.10,.12,.12,2.17,paint)
            rect(x,.103,.136,.136,.105,paint)
            extrusion(x,[(2.268,.152,.152),(2.303,.152,.152),(2.33,.078,.078)],2)
            if lamp:
                extrusion(x,[(2.328,.16,.16),(2.371,.205,.205)],5)
                extrusion(x,[(2.368,.172,.172),(2.61,.201,.201)],4)
                for sx in (-1,1):
                    for sy in (-1,1):rect(x+sx*.092,2.37,.017,.017,.24,paint,sy*.092)
                extrusion(x,[(2.607,.25,.25),(2.636,.25,.25),(2.708,.048,.048)],paint)
                rect(x,2.702,.042,.042,.037,2)

        post(0,light)
        if end:post(length,False)
        # 低混凝土收边，留出框架和地面间的透空。栅条头部由颈圈过渡为四棱尖。
        rect(length/2,-.12,length-.19,.171,.147,3)
        rect(length/2,.129,length-.108,.049,.046,paint)
        rect(length/2,2.083,length-.108,.059,.057,paint)
        for j in range(1,n+1):
            x=.137*j
            rect(x,.137,.026,.033,2.041,paint)
            extrusion(x,[(2.171,.04,.04),(2.19,.047,.047),(2.206,.03,.03),
                         (2.247,.047,.042),(2.339,.003,.003)],paint)
            if j<n:
                rect(x+.0685,1.81 if j%2 else 1.60,.116,.024,.025,paint)
        zone='教学' if study else '生活'
        mesh=bpy.data.meshes.new(f'校界 · {zone}区 {n} 杆'+(' 柱灯' if light else '')+(' 收边' if end else ''))
        mesh.from_pydata(pts,[],polys)
        for c in fence_materials:mesh.materials.append(resolve(c))
        mesh.polygons.foreach_set('material_index',np.asarray(indices,dtype=np.int32))
        mesh.update()
        mesh['净跨内竖杆']=n
        mesh['柱头灯']=light
        mesh['独立末柱']=end
        cache[key]=mesh
        return mesh

    def panel(a,b,study,light,end,title):
        x,y,z=xyz(*a)
        u,v,_=xyz(*b)
        length=hypot(u-x,v-y)
        n=max(2,round(length/.137)-1)
        mesh=template(n,study,light,end)
        # 门翼位于道路中心线缓冲之外，纳入门房实体以便后续植被避让。
        group='校区门户 · 次入口' if title=='门岗侧翼' else collection_name
        obj=linkobj(bpy.data.objects.new('外围绿带 | '+title,mesh),group)
        obj.location=(x,y,z)
        obj.rotation_euler.z=atan2(v-y,u-x)
        obj.scale.x=length/((n+1)*.137)

    # 短翼在门亭外缘结束。教学区西门紧贴中环东路，沿街段直接衔接翼端。
    west=[]
    wings={}
    for idx,a,b in gate_wings:
        if idx==0:west.append(b)
        if idx in (1,2,4,5):wings.setdefault(idx,[]).append(b)
        panel(a,b,idx in (0,3),False,idx==3,'门岗侧翼')
    series=[('outer',1,'外环东路'),('middle',-1,'中环教学区'),('middle',1,'中环生活区'),
            ('west_s',-1,'广外西路南段'),('west_n',-1,'广外西路北段'),('east',-1,'广外东路'),
            ('inner',-1,'内环生活区')]
    entrances={('middle',1):1,('east',-1):2,('inner',-1):4,('west_s',-1):5}
    mask=sp.Polygon(boundary).buffer(-.48)
    for key,side,title in series:
        path,w,kind,outer=road_refs[key]
        track=sp.LineString(shift(path,(w*.5+6.5)*side))
        # 在转角内侧相邻路段的挤入区少放一根立柱。避开道路、步道、水面和下沉口。
        steps=round(track.length/5.32)
        nodes=[track.interpolate(i/steps,normalized=True).coords[0] for i in range(steps+1)]
        if key=='middle' and side<0:
            left,right=sorted(west,key=lambda pt:track.project(sp.Point(pt)))
            lo,hi=[track.project(sp.Point(pt)) for pt in (left,right)]
            nodes=[q for i,q in enumerate(nodes) if i*track.length/steps<lo-3.1 or i*track.length/steps>hi+3.1]
            nodes.extend((left,right))
            nodes.sort(key=lambda pt:track.project(sp.Point(pt)))

        def usable(a,b):
            if math.dist(a,b)>9.5 or not mask.contains(sp.LineString([a,b])):return False
            return all(fence_clear(*v,u) for u,v in ([a,b],shift([a,b],.29),shift([a,b],-.29)))
        gate=entrances.get((key,side))
        if gate is not None:
            # 斜交处不能沿道路直接截断。两端分别从门翼折回最近的可用街边立柱，
            # 跨长按真实斜距重新均分，门前整段不设栏。连接段自带起柱，末柱由街边供给。
            project=lambda p:track.project(sp.Point(p))
            left,right=sorted(wings[gate],key=project)
            lo,hi=project(left),project(right)
            retained=[]
            for sign,b,d in [(-1,left,lo),(1,right,hi)]:
                candidates=[q for q in nodes if sign*(project(q)-d)>3.6]
                if sign<0:candidates.reverse()
                for j,q in enumerate(candidates[:-1]):
                    if math.dist(q,b)>36:raise RuntimeError(f'{title} 门岗过远 {b}')
                    if not usable(q,candidates[j+1]):continue
                    length=math.dist(q,b)
                    n=max(1,round(length/5.32))
                    pts=[(b[0]+(q[0]-b[0])*k/n,b[1]+(q[1]-b[1])*k/n) for k in range(n+1)]
                    if not all(usable(a,c) for a,c in zip(pts,pts[1:])):continue
                    for a,c in zip(pts,pts[1:]):panel(a,c,False,False,False,'门岗侧翼')
                    retained.extend(candidates[j:])
                    break
                else:raise RuntimeError(f'{title} 无法连接到门岗 {b}')
            nodes=sorted(retained,key=project)
        segments=list(zip(nodes,nodes[1:]))
        flags=[usable(a,b) for a,b in segments]+[False]
        for j,(a,b) in enumerate(segments):
            if not flags[j]:continue
            study=(side<0 if key=='middle' else a[1]<2350 if key=='east' else key not in ('west_s','inner'))
            light=study and j%6==2 and flags[j+1] and (j>0 and flags[j-1])
            panel(a,b,study,light,not flags[j+1],title)


build_perimeter()
