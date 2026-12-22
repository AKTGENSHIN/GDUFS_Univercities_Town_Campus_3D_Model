"""只裁去同一楼体内被嵌入式构件盖住的矩形区域，避免整面叠放。
对未接触的独立装饰面不挖洞。按局部坐标处理，保留建筑原点、材质和物体变换。
"""
import math
from collections import defaultdict

import bpy
import numpy as np


def _read(seq, prop, dtype='i', n=1):
    data = np.empty(len(seq)*n, dtype)
    seq.foreach_get(prop, data)
    return data if n == 1 else data.reshape(-1, n)


def _subtract(rects, mask):
    a,b,c,d = mask
    for l,r,t,u in rects:
        x,y = max(l,a),min(r,b)
        p,q = max(t,c),min(u,d)
        if x >= y or p >= q:
            yield (l,r,t,u)
            continue
        if x > l: yield (l,x,t,u)
        if r > y: yield (y,r,t,u)
        if p > t: yield (x,y,t,p)
        if u > q: yield (x,y,q,u)


def _cells(rect):
    l,r,t,u = rect
    for a in range(math.floor(l/4),math.floor(r/4)+1):
        for b in range(math.floor(t/4),math.floor(u/4)+1):
            yield a,b


def _cuts(mesh):
    co = _read(mesh.vertices,'co','f',3)
    p = mesh.polygons
    ids = _read(mesh.loops,'vertex_index')
    starts = _read(p,'loop_start')
    counts = np.diff(np.r_[starts,len(ids)])
    axes = _read(p,'normal','f',3)
    areas = _read(p,'area','f')
    mats = _read(p,'material_index')
    lo = np.minimum.reduceat(co[ids],starts,axis=0)
    hi = np.maximum.reduceat(co[ids],starts,axis=0)
    span = hi-lo
    mask = (counts==4)&(areas>.0004)&(hi[:,2]>.24)
    # 每个顶点相邻棱边的最大进深。仅实体至少延伸到背板处时切开背板。
    mn = co.copy()
    mx = co.copy()
    np.minimum.at(mn,ids,np.repeat(lo,counts,axis=0))
    np.maximum.at(mx,ids,np.repeat(hi,counts,axis=0))
    changes = {}
    for axis in range(3):
        i,j = (axis+1)%3,(axis+2)%3
        ok = mask & (span[:,axis]<.000015)
        ok &= abs(span[:,i]*span[:,j]-areas) < (1.e-6*areas+.00000001)
        for side in (-1,1):
            indices = np.flatnonzero(ok & (side*axes[:,axis]>.99999))
            if not len(indices):
                continue
            corners = ids[starts[indices,None]+np.arange(4)]
            inward = np.max((mn if side==1 else -mx)[corners,axis],axis=1)
            depth = lo[indices,axis]*side
            rects = np.column_stack((lo[indices,i],hi[indices,i],lo[indices,j],hi[indices,j])).tolist()
            # 从前往后。等深时优先保留窄收边，小装饰件胜过大底板。
            order = np.lexsort((indices,areas[indices],-depth))
            index = defaultdict(list)
            for k in order:
                k = int(k)
                f = int(indices[k])
                z = depth[k]
                region = rects[k]
                a,b,c,d = region
                nearby = set()
                for cell in _cells(region):
                    for other in reversed(index[cell]):
                        if depth[other]-z > .0251:
                            break
                        nearby.add(other)
                    index[cell].append(k)
                pieces = [region]
                for other in sorted(nearby):
                    if inward[other] > z+.000003:
                        continue
                    if mats[f]==mats[indices[other]] and depth[other]-z>.0001:
                        continue
                    l,r,t,u = rects[other]
                    if min(r,b)-max(l,a)<.00002 or min(u,d)-max(t,c)<.00002:
                        continue
                    pieces = list(_subtract(pieces,rects[other]))
                    if not pieces:
                        break
                if pieces == [region]:
                    continue
                quads = []
                for l,r,t,u in pieces:
                    if r-l < .000015 or u-t < .000015:
                        continue
                    q = []
                    for x,y in ((l,t),(r,t),(r,u),(l,u)):
                        v = [0.,0.,0.]
                        v[axis],v[i],v[j] = float(z*side),x,y
                        q.append(tuple(v))
                    quads.append(q if side==1 else q[::-1])
                changes[f] = quads
    return changes


def fix_building_surfaces():
    groups = ('生活区','行政办公区','博学楼','崇实楼','语心广场','校区门户','入口与广场')
    stats = {'objects':0,'trimmed':0,'covered':0}
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or not any(c.name.startswith(groups) for c in ob.users_collection):
            continue
        m = ob.data
        if '净跨内竖杆' in m or m.users!=1 or m.shape_keys or m.uv_layers or m.get('接缝已修整'):
            continue
        cuts = _cuts(m)
        if not cuts:
            continue
        nv = [tuple(v.co) for v in m.vertices]
        replacement = {v:i for i,v in enumerate(nv)}
        fs,slots = [],[]
        for f in m.polygons:
            if f.index not in cuts:
                fs.append(f.vertices[:])
                slots.append(f.material_index)
                continue
            parts = cuts[f.index]
            stats['trimmed' if parts else 'covered'] += 1
            for q in parts:
                out = []
                for v in q:
                    if v not in replacement:
                        replacement[v] = len(nv)
                        nv.append(v)
                    out.append(replacement[v])
                fs.append(out)
                slots.append(f.material_index)
        # 交界处两个方向相反的面裁切后可能恰好重合，保留一份。
        unique = {}
        for face,slot in zip(fs,slots):
            unique.setdefault(tuple(sorted(face)), (face,slot))
        fs,slots = zip(*unique.values())
        mesh = m.copy()
        mesh.clear_geometry()
        used = sorted({v for f in fs for v in f})
        remap = dict(zip(used,range(len(used))))
        mesh.from_pydata([nv[i] for i in used],[],[[remap[i] for i in f] for f in fs])
        mesh.polygons.foreach_set('material_index',np.asarray(slots,dtype='i'))
        mesh.update()
        if mesh.validate(verbose=True,clean_customdata=False):
            raise ValueError('楼体裁切异常 '+ob.name)
        nm = m.name
        ob.data = mesh
        if not m.users:
            bpy.data.meshes.remove(m)
        mesh.name = nm
        mesh['接缝已修整'] = True
        stats['objects'] += 1
    return stats
