"""核对成品中生活区四扇校门、临街接栏和二号门至十字口的路面。
运行方式见 README。通道尺寸为模型抽检用矩形，不能代替实际校方的通行公告。
"""
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_roads import planar_network, world_coords, sp, cut_walls


def xy(u, v):
    return ((u-800)*.552253, (1600-v)*.54912)


def frame(obj):
    center = np.array(xy(*obj['路口中心 A01']))
    angle = math.radians(obj['横向角度'])
    unit = np.array([math.cos(angle), -math.sin(angle)])
    forward = np.array([unit[1], -unit[0]])
    return lambda x, y: center + unit*x + forward*y


def local_xy(obj, pos):
    origin = pos(0,0)
    basis = np.column_stack([pos(1,0)-origin, pos(0,1)-origin])
    return (world_coords(obj)[:,:2]-origin) @ basis


def check_setback(scene, objects, pos):
    # V1.0.7 门线坐标固定在地图上。量取一号门实际岗亭进深的中点，避免仅更新定位属性。
    old = xy(746.789,2009.729)
    assert math.dist(old,pos(0,8)) < .025, '一号门没有沿校道向内平移 8 米'
    booth, = [o for o in objects if '双岗亭与通廊' in o.name]
    depth = local_xy(booth,pos)[:,1]
    assert abs(depth.max()+depth.min()) < .05, (booth.name,depth.min(),depth.max())
    # 从路面镶嵌后的白色三角面重组条带。斑马线应留在原人行道，未随门岗后退。
    paint = scene.objects['生活区 | 门前网格线与过街斑马线']
    coords = local_xy(paint,pos)
    stripes = sp.union_all([sp.Polygon(coords[list(f.vertices)]) for f in paint.data.polygons
                            if f.normal.z>.99 and '冷白标线' in paint.data.materials[f.material_index].name
                            and abs(coords[f.vertices[0],1]-11.502)<3], grid_size=.001)
    bars = [p for p in sp.get_parts(stripes) if p.area>.05]
    assert len(bars)==11, ('一号门斑马线', len(bars))
    for j,p in enumerate(sorted(bars,key=lambda p:p.centroid.x),-5):
        assert math.dist(p.centroid.coords[0],(j*.632,11.502))<.035 and .65<p.area<.73, p.bounds
    return {'相对上版向内退距米':round(math.dist(old,pos(0,0)),3), '斑马线条数':len(bars),
            '斑马线中心距门线米':round(stripes.centroid.y,3)}


def check_cabinets(obj, pos, x, width):
    # 对左右机箱分别核对基脚、进深、厚度及高度。净距采用整个设备的横向投影。
    mesh = world_coords(obj)
    across,along = local_xy(obj,pos).T
    across -= x
    assert not obj.hide_render and not obj.hide_viewport and obj.visible_get(), obj.name
    assert np.max(abs(along))<1.0 and np.max(abs(across))<.87, obj.name
    edges = []
    for sign in (-1,1):
        side = sign*across>0
        z = mesh[side,2]
        assert len(z)>20 and z.min()<.13 and z.max()>1, (obj.name,sign)
        assert np.ptp(along[side])>1 and np.ptp(across[side])>.12, (obj.name,sign)
        edges.append(float(np.min(sign*across[side])))
    assert min(edges)>width/2, (obj.name,edges)
    return {'机箱数':len(edges),'机箱间最小横向投影净距米':round(sum(edges),3),
            '设备最高点米':round(float(mesh[:,2].max()),3)}


def check_aprons(objects, roads, expected):
    # 按标高和材料独立识别连至人行道的斜坡。避免仅检查门口截面，漏掉路口圆角。
    slopes = []
    for obj in objects:
        coords = world_coords(obj)
        for f in obj.data.polygons:
            if f.normal.z < .99 or f.normal.z > .999998 or len(f.vertices) < 4:
                continue
            pts = coords[list(f.vertices)]
            if abs(pts[:,2].min()+.03) < .001 and .043 < pts[:,2].max() < .051:
                assert obj.data.materials[f.material_index].name.startswith('门房 · ')
                ramp = sp.Polygon(pts[:,:2])
                assert ramp.is_valid and ramp.area > 1, (obj.name,ramp)
                assert not sp.intersects(roads,ramp), (obj.name,ramp.intersection(roads).area)
                slopes.append(ramp)
    assert len(slopes)==expected, (objects[0].name,len(slopes))
    return {'接至人行道的缓坡数':len(slopes),'缓坡与车道相交数':0}


def fence_links(scene):
    # 从门前短翼沿共用立柱追到街边，不能靠距离近但实际断开的栏片通过。
    from collections import defaultdict
    graph = defaultdict(set)
    street = set()
    nodes={}
    def node(q):
        # 与 verify_fence 一样，立柱间允许 1 mm 浮点误差，包括跨越取整分界的端点。
        x,y=q.xy
        i,j=round(x*1000),round(y*1000)
        for u in range(i-1,i+2):
            for v in range(j-1,j+2):
                p=nodes.get((u,v))
                if p and math.dist(p,(x,y))<=.001:return p
        nodes[i,j]=(x,y)
        return x,y
    for obj in scene.objects:
        if not obj.name.startswith('外围绿带'):continue
        length = (obj.data['净跨内竖杆']+1)*.137
        lo,hi = [node(obj.matrix_world @ Vector((x,0,0))) for x in (0,length)]
        if '门岗侧翼' in obj.name:
            graph[lo].add(hi)
            graph[hi].add(lo)
        else:
            street.update((lo, hi))
    links = []
    for p in graph:
        if len(graph[p])!=1 or p in street:continue
        seen = set()
        stack = [p]
        while stack:
            q = stack.pop()
            if q in seen:continue
            seen.add(q)
            stack.extend(graph[q]-seen)
        links.append((p, bool(street & seen)))
    return links


def verify(scene):
    bpy.context.view_layer.update()
    roads,_ = planar_network(scene)
    links = fence_links(scene)
    report = {'工程':Path(bpy.data.filepath).name,
              '口径':'以模型实物水平截面核对通行净空。车道抽检门线前后各 3 米，一、二号门人行口各 2 米，三、四号门左右闸道从校内 3.5 米至校外 3.85 米。高度为 0.35、0.93、1.5、1.9 米。宽度是通过检查的矩形宽度。二号门校道只取两排楼之间，标线计入沥青。'}
    def pedestrian_lanes(width):
        offset = .5523*width/2+.24+1.16
        return [('左侧人行闸机',-offset,.95),('右侧人行闸机',offset,.95)]

    plans = {
        1: ((735,2019), [('车道',0,5),('行人一',5.197,.88),('行人二',6.512,.88)]),
        2: ((822,2626), [('车道',0,7),('行人一',6.854,.88),('行人二',8.169,.88)]),
        3: ((314,2928), [('车道',0,4.4)]+pedestrian_lanes(13.6)),
        4: ((373,2435), pedestrian_lanes(13))}
    for n,(anchor,corridors) in plans.items():
        objects = [o for o in scene.objects if o.type=='MESH' and o.get('生活区门号')==n]
        assert objects and sum(len(o.data.polygons) for o in objects)>100, n
        pos = frame(objects[0])
        assert math.dist(pos(0,0),xy(*anchor))<.6, n
        for o in objects:
            mesh = world_coords(o)
            assert np.linalg.norm(mesh[:,:2]-pos(0,0),axis=1).min()<12 and mesh[:,2].max()>1, o.name
        ends = [(p,ok) for p,ok in links if math.dist(p,pos(0,0))<17]
        assert len(ends)==2 and all(ok for p,ok in ends), (n,ends)
        assert np.dot(ends[0][0]-pos(0,0),ends[1][0]-pos(0,0))<0
        nearby=[]
        for o in scene.objects:
            if o.type!='MESH' or o.users_collection[0].name.startswith(('地貌','道路系统','绿化')):continue
            bounds=np.array([o.matrix_world @ Vector(c) for c in o.bound_box])
            if np.any(bounds[:,:2].max(axis=0)<pos(0,0)-13) or np.any(bounds[:,:2].min(axis=0)>pos(0,0)+13):continue
            if bounds[:,2].max()>.34 and bounds[:,2].min()<2:nearby.append(o)
        details = check_setback(scene,objects,pos) if n==1 else {}
        if n in (1,3,4):
            details.update(check_aprons(objects,roads,2 if n==1 else 4))
        if n in (3,4):
            assert sum('人行闸机' in o.name for o in objects)==2, n
        cuts = [(o.name,z,cut_walls(o,z)) for o in nearby for z in (.35,.93,1.5,1.9)]
        lanes={}
        for label,x,w in corridors:
            if label.endswith('闸机'):
                gate, = [o for o in objects if label in o.name]
                details[label]=check_cabinets(gate,pos,x,w)
                lo,hi=-3.5,3.85
            else:
                hi=3 if label=='车道' else 2
                lo=-hi
            rect=sp.Polygon([pos(x+a*w/2,b) for a,b in [(-1,lo),(1,lo),(1,hi),(-1,hi)]])
            for name,z,lines in cuts:
                if lines is not None:
                    assert not sp.intersects(rect,lines).any(),(n,label,name,z)
            if label=='车道':
                assert roads.buffer(.02).contains(rect), (n,label,rect.difference(roads).area)
            lanes[label]=w
        report[f'生活区{n}号门']={'门线中点A01':[round(v,3) for v in objects[0]['路口中心 A01']],
                                '组成':[o.name for o in objects], '临街接栏端数':len(ends),'通过抽检的宽度米':lanes,
                                **details}
    sections=[]
    for u in range(638,794,5):
        cut=sp.LineString([xy(u,2593),xy(u,2652)])
        pieces=[p for p in sp.get_parts(roads.buffer(.005).intersection(cut)) if p.length>.01]
        assert len(pieces)==1,(u,pieces)
        sections.append(pieces[0].length)
    assert 10.3<min(sections) and max(sections)<10.8, sections
    report['二号门内校道']={'单幅断面数':len(sections),'断面最窄米':round(min(sections),2),
                            '断面最宽米':round(max(sections),2)}
    return report


if __name__=='__main__':
    assert bpy.app.background
    result=verify(bpy.context.scene)
    text=json.dumps(result,ensure_ascii=False,indent=2)
    if '--' in sys.argv:
        Path(sys.argv[sys.argv.index('--')+1]).write_text(text+'\n',encoding='utf8')
    print(text)
