# -*- coding:utf-8 -*-
# 从 A01 的原始像素坐标定位，原点位于图幅中点附近。Z 为米。
import bpy, os, sys, math, random, time, json, gc
from pathlib import Path
from math import sin, cos, atan2, sqrt, hypot, pi, radians
from mathutils import Vector, Matrix, geometry
from collections import Counter,defaultdict
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'成果'
OUT.mkdir(exist_ok=True)
SRC=ROOT/'制作'
satfile=next((ROOT/'参考资料'/'原图').rglob('A01*.jpg'))
t0=time.time()
def log(*args): print('%.1fs:'%(time.time()-t0),*args,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='广外 · 大学城校区'
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1
scene.unit_settings.length_unit='METERS'
def xyz(x,y,z=0):return ((x-800)*.552253,(1600-y)*.54912,z)
def color(s):
    s=s.strip('#')
    if len(s)==3:s=''.join(ch*2 for ch in s)
    v=[int(s[i:i+2],16)/255 for i in (0,2,4)]
    return tuple([(c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4) for c in v]+[1])
def collection(s):
    if s in bpy.data.collections:return bpy.data.collections[s]
    col=bpy.data.collections.new(s);scene.collection.children.link(col);return col
mats={}
def mat(name,col,rough=.65,metal=0.,noise=0.):
    if name in mats:return name
    m=bpy.data.materials.new(name);m.use_nodes=True
    rgb=color(col);m.diffuse_color=rgb;m.roughness=rough;m.metallic=metal
    nt=m.node_tree;nd=nt.nodes;link=nt.links.new
    bs=nd.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=rgb;bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    if noise>.015:
        tex=nd.new('ShaderNodeTexNoise');tex.location=(-600,190)
        tex.inputs['Scale'].default_value=.68 if '草坡' not in name else .075
        tex.inputs['Detail'].default_value=4.2;tex.inputs['Roughness'].default_value=.65
        coord=nd.new('ShaderNodeTexCoord');coord.location=(-840,240)
        link(coord.outputs['Object'],tex.inputs['Vector'])
        ramp=nd.new('ShaderNodeValToRGB');ramp.location=(-330,260)
        for e,s,p in zip(ramp.color_ramp.elements,[-1,1],[.25,.75]):
            e.position=p;e.color=tuple([c*(1+s*noise) for c in rgb[:3]]+[1.])
        link(tex.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
        if noise>=.1:
            bump=nd.new('ShaderNodeBump');bump.location=(-270,-100)
            bump.inputs['Strength'].default_value=noise*.62;bump.inputs['Distance'].default_value=.09
            link(tex.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
    mats[name]=m;return name
def resolve(c):
    if c not in mats: mat(c,c)
    return mats[c]
def linkobj(obj,group):
    collection(group).objects.link(obj)
    return obj
# Building faces are batched by building and material, so linked details stay editable.
verts=[];faces=[];materials=[];slots={};group='';part='';public=[]
def flush():
    global verts,faces,materials,slots
    if not verts:return
    mesh=bpy.data.meshes.new(part);mesh.from_pydata(verts,[],faces)
    for c in slots:mesh.materials.append(resolve(c))
    mesh.polygons.foreach_set('material_index',np.asarray(materials,dtype=np.int32))
    mesh.update()
    obj=linkobj(bpy.data.objects.new(part,mesh),group)
    # Keep local origins near the actual building.
    b=np.asarray(verts,dtype=np.float32)
    cent=(b.min(0)+b.max(0))/2
    p=Vector((float(cent[0]),float(cent[1]),0))
    mesh.transform(Matrix.Translation(-p));obj.location=p
    verts=[];faces=[];materials=[];slots={}
    return obj
def begin(g,n):
    global group,part
    flush();group=g;part=n
def emit(p,ff,c):
    k=len(verts);verts.extend(p);s=slots.setdefault(c,len(slots))
    faces.extend(tuple(k+i for i in f) for f in ff);materials.extend([s]*len(ff))
def face(q,c):
    k=len(verts);verts.extend(xyz(*p) for p in q);faces.append(tuple(range(k,len(verts))));materials.append(slots.setdefault(c,len(slots)))
cube=((0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4))
def box(x,y,z,w,d,h,c,a=0):
    if abs(h)<1e-6:h=.002
    co=cos(a);si=sin(a);wx=co*w/2;wy=si*w/2;dx=-si*d/2;dy=co*d/2
    pt=[(x-wx-dx,y-wy-dy),(x+wx-dx,y+wy-dy),(x+wx+dx,y+wy+dy),(x-wx+dx,y-wy+dy)]
    emit([xyz(u,v,b) for b in (z,z+h) for u,v in pt],cube,c)
def wall(p,q,z,th,h,c):
    x,y=p;u,v=q
    box((x+u)/2,(y+v)/2,z,hypot(u-x,v-y),th,h,c,atan2(v-y,u-x))
def area(p):return sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))*.5
def poly(p,z,h,c):
    p=list(p)
    if p[0]==p[-1]:p=p[:-1]
    if area(p)<0:p.reverse()
    if h==0:face([(x,y,z) for x,y in p[::-1]],c);return
    n=len(p);ff=[tuple(range(n)),tuple(reversed(range(n,n+n)))]
    ff.extend(((i+1)%n,i,i+n,(i+1)%n+n) for i in range(n))
    emit([xyz(u,v,b) for b in (z,z+h) for u,v in p],ff,c)
def ring(x,y,r,n=32,ry=None):
    return [(x+cos(2*pi*i/n)*r,y+sin(2*pi*i/n)*(r if ry==None else ry)) for i in range(n)]
def cyl(x,y,z,r,h,c,n=16):poly(ring(x,y,r,n),z,h,c)
def beam(p,q,r,c,n=8):
    u=Vector(xyz(*p));v=Vector(xyz(*q));d=(v-u).normalized()
    if d.length<.01:return
    l=d.orthogonal().normalized()*r*.55;f=d.cross(l)
    rr=[l*cos(2*pi*i/n)+f*sin(2*pi*i/n) for i in range(n)]
    ff=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    ff.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    emit([tuple(t+a) for t in (u,v) for a in rr],ff,c)
fonts={}
def label(text,p,size,c,a=0,font='simhei',scale=1.0):
    if font not in fonts: fonts[font]=bpy.data.fonts.load('C:/Windows/Fonts/'+font+'.ttf')
    data=bpy.data.curves.new('铭文 · '+text,'FONT');data.body=text;data.font=fonts[font];data.align_x='CENTER';data.align_y='CENTER'
    data.size=size;data.extrude=.028;data.bevel_depth=.005;data.bevel_resolution=1;data.resolution_u=3
    data.materials.append(resolve(c));o=linkobj(bpy.data.objects.new('铭文 · '+text,data),group)
    o.location=xyz(*p);o.rotation_euler=(pi/2,0,-a);o.scale.x=scale
    return o
def readmodule(s):
    log(s)
    fn=SRC/(s+'.py')
    if not fn.exists():log('缺少',s);return
    exec(compile(fn.read_text(encoding='utf-8-sig'),str(fn),'exec'),globals())
    flush()
    log('done',s,len(bpy.data.objects),sum(len(m.polygons) for m in bpy.data.meshes))
for m in ('land','landmarks','entrance_details','academics','living','sport','pedestrian_gates','rotary_gate','gates','road_network','street','plants','detail','trees','finish'):readmodule(m)


