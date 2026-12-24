"""Blender 5.3 background export. Source is never saved. World space is east, up, south."""
import bpy, json, re, hashlib, struct, gzip
import numpy as np
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'public' / 'data'
WORK = ROOT / '.work' / 'textures'
for path in (OUT, WORK):
    path.mkdir(parents=True, exist_ok=True)
sha = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert sha == 'ede0233575a4536c8449301477410682a1ab15f5db47786d520a2404165e1bd5'
source = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
meshes = [o for o in source.objects if o.type == 'MESH' and not o.hide_render]
images, mapped, slots = {}, {}, []

def unpack(im):
    if im.name not in images:
        key = f'{len(images):02d}.src'
        (WORK / key).write_bytes(im.packed_file.data)
        images[im.name] = key
    return images[im.name]

def surface(m):
    if not m: return [174,175,175,0]
    name = m.name
    if name in mapped: return mapped[name]
    nodes = list(m.node_tree.nodes) if m.node_tree else []
    pics = [n.image for n in nodes if n.type == 'TEX_IMAGE' and n.image]
    groups = ' '.join(n.node_tree.name for n in nodes if n.type == 'GROUP' and n.node_tree)
    rgb = np.array(m.diffuse_color[:3])
    mode = 0
    if pics:
        im = pics[0]
        mask = next((t for t in pics if 'alpha' in t.name),None)
        cut = bool(mask or re.search('ficus_(0|11|8|14|2)[.]|pine_needles|fan_leaf|dry_leaf',im.name))
        leaf = bool(mask or re.search('Leaves|Frond|Skirt|needles|Branches',name))
        slot = [unpack(im),unpack(mask) if mask else None,cut,leaf]
        if slot not in slots: slots.append(slot)
        mode = 16 + slots.index(slot)
        rgb = [.75,1,.64] if leaf else [.93,.87,.78]
        if 'ficus' in im.name and leaf: rgb = [.51,.77,.41]
        if '双池' in name: rgb = [1,1,1]
        if '涂白' in name: mode,rgb = 0,[.69,.67,.62]
    elif '窗玻璃' in groups or (re.search('玻璃|幕墙|窗面|天光窗|窗芯|反射窗',name) and '灯' not in name): mode = 4
    elif '水面' in name or '涟漪' in groups: mode = 5
    elif '沥青' in name+groups: mode = 2
    elif '草被' in groups or re.search('草地|草皮|草坪|草坡|草带|草面',name): mode = 3
    elif re.search('金属|不锈钢|铜字|烤漆|铝合金|铝板',name): mode = 7
    elif re.search('树冠|绿叶|树叶|绿篱|灌木|小叶|春梢|花叶|簕杜鹃|草叶|细叶|掌叶|乔木.*叶',name): mode = 8
    elif re.search('砖|陶板|铺地',name+groups): mode = 6
    elif re.search('石|花岗|岩|路缘|粗面|板缝|铺装|水磨|晶石',name+groups): mode = 1
    value = np.rint(np.sqrt(np.clip(rgb,0,1))*255).astype(int).tolist()+[mode]
    mapped[name] = value
    return value

def attr(data,name,n,kind='f'):
    a = np.empty(len(data)*n,kind)
    data.foreach_get(name,a)
    return a.reshape(-1,n)

def varint(values):
    # Delta + zigzag, then LEB128. Channels are independent to improve gzip locality.
    a = np.diff(values.flatten(),prepend=np.int32(0)).astype('i')
    u = ((a << 1) ^ (a >> 31)).astype('u4')
    v = np.column_stack([u >> shift for shift in range(0,32,7)])
    b = ((v & 127) | ((v > 127)*128).astype('u4')).astype('u1')
    return b[(v != 0) | (np.arange(5) == 0)].tobytes()

def encode(key,parts):
    p = np.concatenate([t[0] for t in parts]).reshape(-1,3)
    c = np.repeat(np.concatenate([t[1] for t in parts]),3,axis=0)
    uv = any(t[2] is not None for t in parts)
    # Quantization of 0.25 mm keeps narrow paving and sign lettering separated.
    arr = np.empty((len(p),6 if uv else 4),'i')
    arr[:,:3] = np.rint(p*4000)
    arr[:,3] = np.ascontiguousarray(c).view('i').ravel()
    if uv:
        coords = np.concatenate([t[2] if t[2] is not None else np.zeros((len(t[0]),3,2)) for t in parts])
        arr[:,4:] = np.rint(coords.reshape(-1,2)*8192)
    _,first,remap = np.unique(arr.view('V'+str(arr.strides[0])).ravel(),return_index=True,return_inverse=True)
    order = first.argsort()
    v = arr[first[order]]
    idx = np.empty(len(first),'i')
    idx[order] = np.arange(len(order))
    indices = idx[remap.ravel()]
    data = [struct.pack('<4sIII',b'GDF1',len(v),len(indices),int(uv))]
    data.extend(varint(v[:,axis]) for axis in range(v.shape[1]) if axis != 3)
    data.append(v[:,3].tobytes())
    data.append(varint(indices))
    raw = b''.join(data)
    target = OUT / (key+'.bin')
    target.write_bytes(raw)
    gz = gzip.compress(raw,compresslevel=5,mtime=0)
    target.with_suffix('.bin.gz').write_bytes(gz)
    bounds = np.round([*p.min(axis=0),*p.max(axis=0)],3).tolist()
    return dict(file=key,box=bounds,kb=round(len(gz)/1024,2),tri=len(indices)//3)

def extract(obj,local):
    ev = obj.evaluated_get(deps)
    # Omit only the decorative bevel modifier, retaining masks and terrain displacement.
    me = obj.data if obj.modifiers and all(m.type=='BEVEL' for m in obj.modifiers) else ev.data
    verts = attr(me.vertices,'co',3)
    if not local:
        mat = np.asarray(ev.matrix_world,dtype='f')
        verts = verts @ mat[:3,:3].T + mat[:3,3]
    verts = verts[:,[0,2,1]].copy()
    verts[:,2] *= -1
    tri = attr(me.loop_triangles,'vertices',3,'i')
    if not len(tri): return None
    pts = verts[tri]
    poly = attr(me.loop_triangles,'polygon_index',1,'i').ravel()
    mi = attr(me.polygons,'material_index',1,'i').ravel()[poly]
    colors = np.asarray([surface(m) for m in me.materials] or [surface(None)],'u1')[mi]
    uv = None
    if np.max(colors[:,3]) >= 16 and me.uv_layers.active:
        uv = attr(me.uv_layers.active.data,'uv',2)[attr(me.loop_triangles,'loops',3,'i')]
    return pts,colors,uv

# Static blocks can be streamed independently. Large triangles also define the far skyline.
counts = Counter(o.data.name for o in meshes if not o.modifiers)
static, repeat = defaultdict(list), defaultdict(list)
rot = np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]],'f')
for obj in meshes:
    name = obj.data.name
    if not obj.modifiers and (counts[name] >= 9 or name.startswith(('校园植被','岭南植物'))):
        repeat[name].append(obj)
        continue
    result = extract(obj,False)
    if result is None: continue
    p,c,uv = result
    centers = p[:,:,[0,2]].mean(1)
    x,z = np.floor(centers/112).astype('i').T
    extent = np.ptp(p,axis=1).max(axis=1)
    far = extent > 1.18
    big = extent > 75
    tile = np.where(big,0,((x+128)*256+(z+128))*2 + (~far))
    for k in np.unique(tile):
        idx = tile==k
        static[int(k)].append((p[idx],c[idx],uv[idx] if uv is not None else None))

meta = dict(source=sha,objects=len(meshes),tiles=[],models=[],textures=[],surfaces=[])
for i,(name,objs) in enumerate(repeat.items()):
    geom = extract(objs[0],True)
    if geom is None: continue
    m = encode('m%02d'%i,[geom])
    m['tree'] = name.startswith(('校园植被','岭南植物'))
    m['instances'] = [np.round((rot @ np.array(o.matrix_world) @ rot.T)[:3],6).ravel().tolist() for o in objs]
    meta['models'].append(m)
    if m['tree']: print('tree',name,m['file'],m['box'],len(objs),flush=True)
for i,key in enumerate(sorted(static)):
    m = encode('b%05d'%key,static.pop(key))
    m['fine'] = bool(key%2)
    meta['tiles'].append(m)
    if i%60==0: print('blocks',i,flush=True)
meta['textures'] = [dict(clip=t[2],leaf=t[3]) for t in slots]
for key in ('Granite','Asphalt','Turf','Glazing','Ripples','Cladding'):
    meta['surfaces'].append(unpack(bpy.data.images['Campus13_'+key+'.png']))
(WORK/'index.json').write_text(json.dumps(dict(slots=slots,images=images)),encoding='utf-8')
(OUT/'campus.json').write_text(json.dumps(meta,separators=(',',':')),encoding='utf-8')
for group in [meta['models'],meta['tiles']]:
    print(len(group),'files',sum(m['tri'] for m in group),'triangles',round(sum(m['kb'] for m in group)/1024,2),'MiB',flush=True)
print('materials',len(mapped),'images',len(images),flush=True)
