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
              '口径':'以模型实物水平截面核对通行净空。车道抽检门线前后各 3 米，人行口各 2 米，高度为 0.35、0.93、1.5、1.9 米。宽度是通过检查的矩形宽度。二号门校道只取两排楼之间，标线计入沥青。'}
    plans = {
        1: ((747,2010), [('车道',0,5),('行人一',5.197,.88),('行人二',6.512,.88)]),
        2: ((822,2626), [('车道',0,7),('行人一',6.854,.88),('行人二',8.169,.88)]),
        3: ((314,2928), [('车道',0,4.4)]),
        4: ((373,2435), [('贝岗行人通道',-2.86,1.4)])}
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
        lanes={}
        for label,x,w in corridors:
            d=3 if label=='车道' else 2
            rect=sp.Polygon([pos(x+a*w/2,b*d) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
            for o in nearby:
                for z in (.35,.93,1.5,1.9):
                    lines=cut_walls(o,z)
                    if lines is not None:
                        assert not sp.intersects(rect,lines).any(),(n,label,o.name,z)
            if label=='车道':
                assert roads.buffer(.02).contains(rect), (n,label,rect.difference(roads).area)
            lanes[label]=w
        report[f'生活区{n}号门']={'门线中点A01':[round(v,3) for v in objects[0]['路口中心 A01']],
                                '组成':[o.name for o in objects], '临街接栏端数':len(ends),'通过抽检的宽度米':lanes}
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
