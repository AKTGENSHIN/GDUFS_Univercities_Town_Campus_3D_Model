# 从 A01 的绿色植被区采样冠层，再剔除道路、水面、楼廊、广场。
def landscape():
    rng=random.Random(85213)
    im=bpy.data.images.load(str(satfile));w,h=im.size[:]
    buf=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(buf)
    rgb=buf.reshape(h,w,4)[::-1,:,:3]
    bpy.data.images.remove(im)
    R,G,B=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    foliage=(G>R*1.032)&(G>B*1.055)&(G<.5)&(R<.51)
    block=np.zeros((h,w),dtype=np.uint8)
    def mark(x,y,r,s=None):
        s=s if s!=None else r
        block[max(0,int(y-s)):max(0,int(y+s+1)),max(0,int(x-r)):max(0,int(x+r+1))]=1
    for path,r,k,out in roads:
        for x,y,a in intervals(path,3):mark(x,y,r*.5+(4 if k>=0 else 1))
    # Per-strip occupancy for high walls and roof panels
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.users_collection[0].name in ('地貌与水系','道路系统'):continue
        m=o.data;coords=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',coords.ravel())
        coords+=np.array(o.location)
        pts=coords[(coords[:,2]>1.5)&(coords[:,2]<48)]
        if len(pts)==0:continue
        X=pts[:,0]/.552253+800;Y=1600-pts[:,1]/.54912
        valid=(X>0)&(X<w)&(Y>0)&(Y<h)
        block[Y[valid].astype(int),X[valid].astype(int)]=1
    block=block.astype(bool)
    for i in [1,2,3]:
        block=block|np.roll(block,i,axis=0)|np.roll(block,-i,axis=0)
        block=block|np.roll(block,i,axis=1)|np.roll(block,-i,axis=1)
    for x,y,w1,d in [(740,1894,22,22),(735,2019,24,24),(747,2010,24,24),(822,2626,20,30),
                     (314,2928,26,20),(373,2435,23,23),(344,2635,44,24),(416,2635,34,5),
                     (1383,2026,24,24),(1295,1998,19,19),(298,1171,104,174),(310,1432,110,95),(412,858,132,128),(315,936,65,73),(821,630,117,165),(566,474,105,87),(619,1038,96,84),(1011,1025,45,50),(664,319,106,30),(754,386,52,31)]:mark(x,y,w1,d)
    for x,y,a in intervals([(930,990),(588,1272)],6):mark(x,y,51)
    for p in [[(111,1527),(141,1230),(148,960),(204,716),(628,31),(776,114),(874,208),(1000,473),(1060,893),(1174,1255),(1394,1460),(1616,1610),(1500,1929),(1362,2101),(1030,2371),(765,2710),(601,2887),(396,3050),(175,2897),(353,2297),(260,1721)]]:
        bounds=p
    mark(823,1839,85,28)
    for j in range(33):
        a=-.648
        x,y=origin.p(296,j*4-64)
        if j%3==0 and abs(j-16)>8:plant('bush',x,y,1.05)
    for p,q,z in [((828,1413),(922,1342),2.2),((920,1555),(1038,1462),2.2),((1021,1677),(1129,1603),2.2)]:
        for x,y,a in intervals([p,q],2):mark(x,y,9)
    # fill gaps along the shore
    for p in lakes[:2]:
        for x,y,a in intervals(shift(p,-4,True),3.6):
            ix,iy=round(x),round(y)
            if block[iy,ix] or rng.random()>.64:continue
            plant('pink' if rng.random()<.17 else 'bush',x,y,rng.uniform(.43,.84))
        for x,y,a in intervals(shift(p,-10,True),22):
            if not block[int(y),int(x)] and rng.random()<.87:plant('tree',x,y,rng.uniform(.84,1.2))
    # crown density and varied canopy, exclusion test for each sample
    occupied=defaultdict(list)
    def crowd(x,y,r,add=True):
        k=int(x/22);l=int(y/22)
        for i in range(k-1,k+2):
            for j in range(l-1,l+2):
                if any((x-a)**2+(y-b)**2<(r+s)**2 for a,b,s in occupied.get((i,j),[])):return True
        if add:occupied[k,l].append((x,y,r))
        return False
    for a,x,y,z,s,b in ask:
        if a in ('tree','palm'):crowd(x,y,6*s)
    for i in range(66000):
        x=rng.randrange(26,1740);y=rng.randrange(38,3170)
        if block[y,x] or not foliage[y,x]:continue
        inner=inside(x,y,bounds)
        if not inner:continue
        if any(inside(x,y,r) for r in lakes+portals):continue
        if foliage[y-6:y+7,x-6:x+7].mean()<(.35 if inner else .59):continue
        k=rng.random();a='tree' if k<.83 else ('pine' if k<.89 else 'bush')
        scale=rng.uniform(.8,1.52) if inner else rng.uniform(1.1,1.79)
        rad=5.75*scale if a=='tree' else 4.6*scale
        if crowd(x,y,rad):continue
        z=-.06
        for cx,cy,rx,ry,hh,ang in [(951,1991,89,39,8,-.82),(988,2085,60,64,5.8,0)]:
            d=(((x-cx)*cos(ang)+(y-cy)*sin(ang))/rx)**2+((-(x-cx)*sin(ang)+(y-cy)*cos(ang))/ry)**2
            z=max(z,hh*max(0,1-d)**2-.08)
        plant(a,x,y,scale,z=z-.08)
        if rng.random()<.33:plant('bush',x+2,y-1,rng.uniform(.65,1.6),z=z-.1)
    # double rows of street trees, parking, lights, benches
    for path,width,kind,outer in roads:
        if outer or kind!=1:continue
        for side in [-1,1]:
            for x,y,a in intervals(shift(path,side*(width/2+11)),21,11):
                if 0<x<w and 0<y<h and not block[int(y),int(x)] and not crowd(x,y,5.4) and not any(inside(x,y,r) for r in lakes+portals):
                    plant('tree',x,y,rng.uniform(.9,1.24))
        for x,y,a in intervals(shift(path,3.7),111,26):
            if rng.random()<.51:plant('car',x,y,.96,a,0)
    for p,q in [((623,1930),(658,1986)),((692,1415),(688,1478)),((407,2039),(444,2039)),((762,1686),(762,1724)),((738,2421),(738,2446))]:
        for x,y,a in intervals([p,q],1.75):plant('cycle',x,y,.97,a+1.26)
    names={'tree':'常绿乔木','pine':'松柏','palm':'棕榈','bush':'灌木','pink':'簕杜鹃','high':'广场高杆灯','lamp':'道路灯','bench':'休息长椅','cycle':'自行车','car':'小汽车','garden':'庭院灯'}
    allmodels={**flora,**furniture}
    groups={'tree':'绿化 | 树冠与行道树','palm':'绿化 | 棕榈与松柏','pine':'绿化 | 棕榈与松柏','bush':'绿化 | 灌木和簕杜鹃','pink':'绿化 | 灌木和簕杜鹃'}
    obs=Counter()
    for k,x,y,z,s,a in ask:
        if not inside(x,y,boundary):continue
        a0,b0=x-origin.x,y-origin.y
        u0,v0=origin.co*a0+origin.si*b0,origin.co*b0-origin.si*a0
        if 277<u0<366 and abs(v0)<37 and k in ('lamp','car','tree'):continue
        if k in ('tree','bush','pine','palm','cycle','car','lamp') and any(inside(x,y,r) for r in lakes) and z<.09:continue
        if any(inside(x,y,r) for r in portals) and z>=-.03:continue
        if k in ('lamp','garden') and math.dist((x,y),(834,1290))<39:continue
        if k in ('tree','pine') and math.dist((x,y),(842,1301))<23:continue
        if k=='tree' and abs((x-875)*.59+(y-1375)*.81)<17 and math.dist((x,y),(875,1375))<72:continue
        if not road_clear(k,x,y,z,s,a):continue
        # 先按原标高区分停放与行驶，再把胎底贴合镶嵌后的地面。
        if k=='car':z=.043 if z>.045 else -.014
        obs[k]+=1
        g=groups.get(k,'场景配套 | 车辆与单车' if k in ('car','cycle') else '场景配套 | 灯具和座椅')
        obj=bpy.data.objects.new(names[k]+' %04d'%obs[k],rng.choice(allmodels[k]))
        obj.location=xyz(x,y,z);obj.rotation_euler.z=-(a if a!=None else rng.random()*6.283)
        obj.scale=(s,s,s*(rng.uniform(.94,1.12) if k in flora else 1))
        if k=='tree':adapt_tree(obj,x,y,z,s)
        linkobj(obj,g)
    log(obs)
landscape()


def bridge_flowers():
    # 长槽沿拱度分段，用同一套簕杜鹃网格，不给每个植株复制网格。
    rng=random.Random(53002)
    for n,(p,a) in enumerate(lake_boxes,1):
        obj=bpy.data.objects.new('簕杜鹃 桥侧 %03d'%n,rng.choice(flora['pink']))
        obj.location=xyz(*p)
        obj.rotation_euler.z=-a+rng.uniform(-.17,.17)
        obj.scale=(rng.uniform(.35,.48),rng.uniform(.26,.39),rng.uniform(.29,.76))
        obj['桥侧花槽']=True
        linkobj(obj,'绿化 | 灌木和簕杜鹃')


bridge_flowers()


def lakeside_lamps():
    # 滨水步道靠陆侧，路口留空。按实景灯型估排，点位为模型坐标。
    for n,(x,y) in enumerate([(808,1389),(940,1574),(962,1595),(983,1630),
                              (981,1762),(946,1791),(912,1817)],1):
        if not road_clear('tree',x,y,0,1,0) or inside(x,y,lakes[0]):continue
        obj=bpy.data.objects.new('湖畔矮灯 %02d'%n,furniture['lakeside'][0])
        obj.location=xyz(x,y,-.066)
        linkobj(obj,'场景配套 | 灯具和座椅')


lakeside_lamps()

