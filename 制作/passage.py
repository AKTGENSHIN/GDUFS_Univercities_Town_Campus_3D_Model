"""博学楼前的下沉广场。横向为 A01 像素，Z 为米，平面数据与场地开洞共用。"""


def passage_openings():
    # 教学区沿卫星图可见的两个梯口和中间绿岛描边。生活区沿原有广场轴线。
    c,s=cos(radians(-38)),sin(radians(-38))
    west=[(739+x*c-y*s,2084+x*s+y*c) for x,y in
          [(-144,-22),(0,-22),(0,22),(-144,22)]]
    return [west,[(819,1896),(877,1896),(918,1903),(954,1930),
                  (866,1986),(839,2003),(822,1985),(817,1965)]]


def build_passage(ports):
    W,P=ports
    A,B,D,E,K,F,G,L=P
    C=(851,1965)
    base=-4.65
    street_z=-.03
    rise=(street_z-base)/30
    group='人行设施 | 隧道广场'
    def item(name):
        begin(group,'下穿通道 | '+name)

    def blend(a,b,f):
        return tuple(x+(y-x)*f for x,y in zip(a,b))

    def top(q,z,c):
        poly(q,z,0,c)

    def slant(q,h,c):
        pts=[(*p,v) for p,v in zip(q,h)]
        if area(q)>0:pts.reverse()
        face(pts,c)

    def frame(l,r,u,v):
        return lambda t,w:blend(blend(l,u,t),blend(r,v,t),w)

    def patch(f,a,b,l,r):
        return [f(a,l),f(a,r),f(b,r),f(b,l)]

    def palette(n,c,r=.77,m=0,noise=.16):
        return mat('下沉广场 · '+n,c,r,m,noise)

    cut=palette('米黄花岗石','#caa890')
    coping=palette('浅色压顶','#dec6ab')
    joints=palette('砂浆缝','#88776b')
    plain=palette('灰麻石','#bdb8ac')
    grey=palette('深麻石','#8c837a')
    nose=palette('防滑条','#58534c')
    iron=palette('墨绿铁艺','#236154',.43,.36,.01)
    plaster=palette('洞壁面砖','#e0d8c3')
    cool=palette('洞壁勒脚','#7c9690')
    soffit=palette('顶板','#9a978c')
    lamp=palette('乳白灯罩','#fff2cc',.24,0,0)
    bs=mats[lamp].node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(1,.84,.59,1)
    bs.inputs['Emission Strength'].default_value=7
    soil=palette('种植土','#473e32')
    rng=random.Random(617)

    def rail(a,b,z,h,high=1.08,guard=True):
        length=math.dist(a,b)
        n=max(1,math.ceil(length/3.4))
        def pt(f,dz=0):
            return (*blend(a,b,f),z+(h-z)*f+dz)
        for i in range(n+1):
            beam(pt(i/n,-.035),pt(i/n,high),.073,iron)
        for dz in (high,high-.32,.14):
            beam(pt(0,dz),pt(1,dz),.063,iron)
        if guard:
            for i in range(n):
                for j in range(1,7):
                    f=(i+j/7)/n
                    beam(pt(f,.14),pt(f,high-.32),.026,iron,6)

    def retaining(a,b):
        wall(a,b,base-.18,1.02,.25-base,joints)
        length=math.dist(a,b)
        for i in range(11):
            off=1.15 if i%2 else 0
            ends=[0]+[x for x in np.arange(2.5-off,length,2.5) if length-x>.18]+[length]
            for v,u in zip(ends,ends[1:]):
                wall(blend(a,b,(v+.014)/length),blend(a,b,(u-.014)/length),
                     base+.425*i,1.18,.414,rng.choice((cut,cut,cut,coping)))
        wall(a,b,-.04,1.35,.18,coping)
        rail(a,b,.14,.14)

    item('扇形基坑与挡墙')
    for a,b in [(G,L),(L,A),(E,K),(K,F)]:
        retaining(a,b)
    for p in (G,L,A,B,D,E,K,F):
        cyl(*p,base-.05,.66,.18-base,cut,12)
        cyl(*p,.122,.69,.063,coping,12)
    fillminus([L,C,K,F,G],[ring(834,1977.2,5.335,48)],base,plain)
    top(ring(834,1977.2,4.695,48),base,plain)
    strip(ring(834,1977.2,5.015,48),.22,base,plain,loop=True)
    # 开口上方仅做两侧落脚平台。原先的整片广场和分隔线会横穿新增台阶。
    item('地面平台')
    top([(715,1894),(754,1840),(762,1820),(917,1820),(980,1889),
         (963,1937),E,D,B,A,(814,1882),(780,1882),(754,1906)],street_z,tweed)
    # 两路台阶之间为随梯段逐级抬高的种植岛，挡墙在坡脚收低。
    item('阶梯绿岛')
    island=frame(C,C,B,D)
    for j,(a,b) in enumerate([(0,.20),(.20,.41),(.41,.556),(.556,.77),(.77,1)]):
        h=base+(1.04,2.02,2.87,3.55,4.62)[j]
        q=patch(island,a,b,0,1)
        poly(q if a else q[1:],base-.085,h-base+.085,cut)
        top(patch(island,a+.026,b-.022,.07,.93),h+.012,green)
        for w in [0,1]:
            wall(island(a,w),island(b,w),h-.023,.87,.132,coping)
        for row,t in enumerate(np.linspace(a+.045,b-.04,4 if j==4 else 3)):
            count=max(1,round(13*t))
            for idx in range(count):
                p=island(t,(idx+.5)/count)
                kind='pink' if (row+idx+j)%3==0 else 'bush'
                plant(kind,*p,rng.uniform(.71,1.03),rng.random()*6,h-.012)
        if j>0:
            wall(island(a,0),island(a,1),h-.042,.69,.127,coping)

    # 卫星图上两处人行横道对应北侧出入口两边。
    item('生活区洞口侧墙')
    left,right=blend(W[1],W[2],10/44),blend(W[1],W[2],34/44)
    for a,b in [(W[1],left),(right,W[2])]:
        retaining(a,b)

    # 两个洞从生活区贯通至教学区，独立地面和顶板，中间设连续实体隔墙。
    bore=frame(left,right,G,F)
    item('双洞边墙及中隔墙')
    for l,r in [(0,.042),(.958,1)]:
        for z,h,c in [(base-.18,.85,cool),(base+.67,2.39,plaster),
                      (base+3.06,.13,cool),(base+3.19,.26,plaster)]:
            poly(patch(bore,0,1,l,r),z,h,c)
    item('两洞中墙 · 连续窗台和倒角通窗')
    poly(patch(bore,0,1,.47,.53),base-.18,1.04,plaster)
    poly(patch(bore,0,1,.464,.536),base+.86,.105,grey)
    poly(patch(bore,0,1,.47,.53),base+2.97,.48,plaster)
    for j in range(15):
        t=j/14
        a,b=max(t-.009,0),min(t+.009,1)
        poly(patch(bore,a,b,.47,.53),base+.96,2.01,plaster)
        for d,u in [(-1,a),(1,b)]:
            if 0<u<1:
                q=patch(bore,u,u+d*.004,.47,.53)
                slant(q,[base+2.71]*2+[base+2.97]*2,plaster)
                for p,r in ((q[0],q[3]),(q[1],q[2])):
                    face([(*p,base+2.71),(*r,base+2.97),(*p,base+2.97)],plaster)
    blue=palette('展板蓝框','#155989',.4,.21)
    guide=palette('提示砖','#e4b35e')
    floor=palette('洞内方砖','#c7b3a0')
    accent=palette('宣传栏朱红','#af352c')
    def tiling(key,w,h,angle,vertical=False):
        # 使用本地坐标。洞壁沿洞轴展开，墙脚与墙面共用砖缝方向。
        nt=mats[key].node_tree
        n,link=nt.nodes,nt.links.new
        coord=next(i for i in n if i.type=='TEX_COORD')
        ramp=next(i for i in n if i.type=='VALTORGB')
        bump=next(i for i in n if i.type=='BUMP')
        bs=next(i for i in n if i.type=='BSDF_PRINCIPLED')
        turn=n.new('ShaderNodeMapping')
        turn.inputs['Rotation'].default_value[2]=radians(-angle)
        link(coord.outputs['Object'],turn.inputs['Vector'])
        uv=turn.outputs[0]
        if vertical:
            split=n.new('ShaderNodeSeparateXYZ')
            xy=n.new('ShaderNodeCombineXYZ')
            link(uv,split.inputs[0])
            link(split.outputs[0],xy.inputs[0])
            link(split.outputs[2],xy.inputs[1])
            uv=xy.outputs[0]
        tile=n.new('ShaderNodeTexBrick')
        tile.offset=0
        tile.inputs['Scale'].default_value=1
        tile.inputs['Brick Width'].default_value=w
        tile.inputs['Row Height'].default_value=h
        tile.inputs['Mortar Size'].default_value=.004
        tile.inputs['Mortar Smooth'].default_value=.65
        tile.inputs['Color1'].default_value=(.94,.93,.91,1)
        tile.inputs['Color2'].default_value=(1.03,1.02,1.02,1)
        tile.inputs['Mortar'].default_value=(.49,.46,.43,1)
        link(uv,tile.inputs[0])
        mix=n.new('ShaderNodeMixRGB')
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=.93
        link(ramp.outputs[0],mix.inputs[1])
        link(tile.outputs[0],mix.inputs[2])
        link(mix.outputs[0],bs.inputs['Base Color'])
        link(tile.outputs[0],bump.inputs['Height'])
        bump.inputs['Strength'].default_value=.27
        bump.inputs['Distance'].default_value=.008

    tiling(plaster,.32,.16,44.25,True)
    tiling(floor,.55,.55,44.25)
    tiling(plain,.82,.53,0)
    tiling(guide,.31,.31,44.25)
    for i,(l,r) in enumerate([(.042,.47),(.53,.958)],1):
        item(f'第{i}隧道')
        mid=(l+r)*.5
        tactile=(l+.075 if i==1 else r-.075)
        for u,v,c in [(l,l+.025,nose),(l+.025,tactile-.022,floor),
                      (tactile-.022,tactile+.022,guide),(tactile+.022,r-.025,floor),
                      (r-.025,r,nose)]:
            if c==floor:
                for j in range(14):
                    top(patch(bore,j/14,(j+.056)/14,u,v),base,grey)
                    top(patch(bore,(j+.056)/14,(j+1)/14,u,v),base,floor)
            else:top(patch(bore,0,1,u,v),base,c)
        poly(patch(bore,0,1,l,r),-1.20,.78,soffit)
        if i==1:
            for x in (0,1):
                q=patch(bore,0,.014,0,1) if not x else patch(bore,.986,1,0,1)
                poly(q,-1.21,1.35,cut)
                a,b=bore(x,0),bore(x,1)
                wall(a,b,.12,2.6,.115,coping)
                rail(a,b,.235,.235)
        for w in (mid-.102,mid+.102):
            beam((*bore(.014,w),-1.232),(*bore(.986,w),-1.232),.038,steel)
            for j in range(15):
                p=bore((j+.5)/15,w)
                cyl(*p,-1.275,.36,.075,steel,16)
                cyl(*p,-1.31,.32,.039,lamp,16)
        # 外侧展板以色块表示，无实拍文字纹理。分段落在墙内侧。
        for j in range(9):
            h=(j+1)/10
            def panel(a,b,d,z,u,c):
                w=l+d if i==1 else r-d
                wall(bore(a,w),bore(b,w),base+z,.028,u,c)
            panel(h-.043,h+.043,.002,.99,1.44,blue)
            for k in range(4):
                x=h-.041+k*.0206
                panel(x,x+.0198,.0035,1.07,1.11,accent if (j+k)%4==0 else lime)
                panel(x+.002,x+.0178,.005,1.96,.115,blue if k%2 else cut)
                for y in range(4):
                    panel(x+.003,x+.016,.005,1.27+y*.135,.04,coping)
        # 在灯罩下加入间隔布置的实光，地面行走视角也可辨别洞壁。
        for j in range(5):
            light=bpy.data.lights.new('下穿通道 · 灯带补光','AREA')
            light.energy=235
            light.color=(1,.955,.90)
            light.shape='RECTANGLE'
            light.size=3
            light.size_y=7
            ob=linkobj(bpy.data.objects.new(f'隧道{i} · 顶灯 {j+1}',light),group)
            ob.location=xyz(*bore((j+.5)/5,mid),-1.37)
            ob.rotation_euler[2]=.8

    def steps(f,limit,north):
        # 三段踏步之间是可停留的平层。踢面与踏面用同一组断点，深度不相互覆盖。
        windows=[(.052,.196),(.407,.551),(.768,.912)]
        t,z=0,base
        for j,(a,b) in enumerate(windows):
            top(patch(f,t,a,0,limit),z,plain)
            for w in ((.033,.974) if north else (.052,)):
                rail(f(t,w),f(a,w),z,z,.89,False)
                rail(f(a,w),f(b,w),z,z+10*rise,.89,False)
            for k in range(10):
                t=a+(b-a)*k/10
                nxt=a+(b-a)*(k+1)/10
                p,q=f(t,0),f(t,limit)
                face([(*p,z),(*q,z),(*q,z+rise),(*p,z+rise)],grey)
                z+=rise
                top(patch(f,t,t+.0016,0,limit),z,nose)
                top(patch(f,t+.0016,nxt,0,limit),z,plain if k%2 else walk)
            t=b
        top(patch(f,t,1,0,limit),street_z,plain)

    north=frame(L,C,A,B)
    # 2025 年的两侧改造图。用米制正交距离量坡宽，斜交的边界按比例截取。
    def offset(p):
        x=(E[0]-K[0])*.552253
        y=(E[1]-K[1])*.54912
        return abs(x*(p[1]-K[1])*.54912-y*(p[0]-K[0])*.552253)/hypot(x,y)
    h0=blend(K,C,8.40/offset(C))
    h1=blend(E,D,8.40/offset(D))
    east=frame(C,h0,D,h1)
    slope=frame(h0,K,h1,E)
    W0,W1,W2,W3=W
    def west(u,v):
        # 生活区正 V 方向朝食堂，与卫星图红带相合。坡脚留转向平台。
        return blend(blend(W1,W0,(18+125.5*u)/144),blend(W2,W3,(18+125.5*u)/144),
                     (22+6.90+8/.55032*v)/44)
    red=palette('红色沥青','#a44d47',.86,0,.31)
    copper=palette('木色扶手','#985538',.48,.04)
    fence=palette('浅色竖杆','#e5ddd0',.41,.33)
    def upgraded(f,end_z):
        def level(t):
            return base+(end_z-base)*t
        def pt(t,w,d=0):
            return (*f(t,w),level(t)+d)
        for j in range(80):
            a,b=j/80,(j+1)/80
            for l,r,c in [(0,.021,coping),(.021,.988,red),(.988,1,coping)]:
                slant(patch(f,a,b,l,r),[level(a)]*2+[level(b)]*2,c)
        for h,r,c in [(1.03,.084,copper),(.16,.045,fence)]:
            beam(pt(0,.012,h),pt(1,.012,h),r,c)
        n=round(math.dist(f(0,0),f(1,0))/.295)
        for k in range(n+1):
            t=k/n
            beam(pt(t,.012),pt(t,.012,1.024),.049 if k%10==0 else .023,fence,6)
        # 交错的三角花池，留出绕行通路。侧面按实际坡面生成。
        for k,t in enumerate([.196,.381,.587,.765]):
            side=1 if k%2 else 0
            path=[(t-.065,.045),(t+.066,.045),(t+.005,.556)]
            points=[pt(a,1-w if side else w) for a,w in path]
            h=max(p[2] for p in points)+.37
            xy=[p[:2] for p in points]
            for a,b in zip(points,points[1:]+points[:1]):
                face([a,b,(*b[:2],h),(*a[:2],h)],cut)
                wall(a[:2],b[:2],h-.034,.19,.11,coping)
            top(xy,h,soil)
            for j in range(4):
                for m in range(5-j):
                    u=.15+.104*j
                    v=(m-(4-j)*.5)*.017
                    plant('pink',*f(t+v,1-u if side else u),.38,rng.random()*6,h-.037)
    item('教学区红色骑行坡道')
    upgraded(slope,street_z)
    item('生活区红色骑行坡道')
    upgraded(west,.104)
    for w in [0,1]:
        face([(*west(0,w),base),(*west(1,w),base),(*west(1,w),.104)],cut)

    item('博学楼前宽阶及错列树池')
    steps(north,1,True)
    # 从正面看，两段树池错开，留出中间的连续通路。
    for j,(a,b) in enumerate([(.201,.394),(.558,.754)]):
        z=base+10*rise*(j+1)
        for k,w in enumerate((.105,.375,.77) if j==0 else (.14,.56,.89)):
            l=w-.047
            r=w+.047
            poly(patch(north,a,b,l,r),z-.03,.63,cut)
            poly(patch(north,a,b,l-.003,r+.003),z+.59,.105,coping)
            poly(patch(north,a+.01,b-.01,l+.009,r-.009),z+.69,.043,soil)
            for i in range(8):
                for d in (-1,1):
                    p=north(a+.022+i*.021,w+.017*d)
                    plant('pink' if (i+d+k)%3 else 'bush',*p,.54,rng.random()*6,z+.711)
            if (j,k) in ((0,1),(1,1),(1,2)):
                plant('tree',*north((a+b)*.5,w),.58,rng.random()*6,z+.712)
            for i in range(1,4):
                u=a+(b-a)*i/4
                wall(north(u,l-.002),north(u,r+.002),z,.038,.587,joints)
    item('东侧石阶与分道斜坡')
    steps(east,1,False)
    # 当踏步高过斜坡时封闭其外露侧面。
    for j,(a,b) in enumerate([(.052,.196),(.407,.551),(.768,.912)]):
        end=[.407,.768,1][j]
        for k in range(10):
            t=a+(b-a)*k/10
            v=a+(b-a)*(k+1)/10 if k<9 else end
            z=base+rise*(j*10+k+1)
            p,q=east(t,1),east(v,1)
            face([(*p,base-.02),(*q,base-.02),(*q,z),(*p,z)],cut)
    for j,(a,b) in enumerate([(.206,.39),(.565,.75)]):
        z=base+10*rise*(j+1)
        w=(.40,.63)[j]
        poly(patch(east,a,b,w-.052,w+.052),z-.03,.65,cut)
        poly(patch(east,a+.016,b-.016,w-.044,w+.044),z+.62,.05,soil)
        for v in np.linspace(a+.031,b-.031,6):
            plant('pink',*east(v,w),.68,rng.random()*6,z+.64)
    # 斜坡与梯段间收边至竖栏下方。
    for i in range(48):
        a,b=i/48,(i+1)/48
        za=base+(street_z-base)*a+.16
        zb=base+(street_z-base)*b+.16
        p,q,r,s=patch(slope,a,b,-.021,.018)
        slant([p,q,r,s],[za,za,zb,zb],cut)
        for u,v in [(p,s),(r,q)]:
            x,y=(za,zb) if u==p else (zb,za)
            face([(*u,base-.07),(*v,base-.07),(*v,y),(*u,x)],cut)
        if not i or i==47:
            u,v,z=(p,q,za) if not i else (r,s,zb)
            face([(*u,base-.07),(*v,base-.07),(*v,z),(*u,z)],cut)
    item('下沉广场 · 环形嵌线与灯具')
    for x,y in [(834,1977.2)]:
        for rad in [4.8,5.23]:
            strip(ring(x,y,rad,48),.21,base,grey,loop=True)
    for x,y,z in [(820,1967,base),(851,1968,base),(865,1983,base),
                                (821,1894,street_z),(877,1894,street_z)]:
        cyl(x,y,z-.08,.31,.28,grey)
        cyl(x,y,z,.121,3.95,steel,10)
        cyl(x,y,z+3.91,.401,.116,lamp)
        cyl(x,y,z+4.02,.51,.125,iron)
