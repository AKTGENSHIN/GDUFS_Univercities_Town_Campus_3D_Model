# 只在独立进程中对中环东路运行。平光材质、无轮廓、无抗锯齿。
import bpy, numpy as np, math
from tempfile import TemporaryDirectory
if not bpy.app.background:
    raise RuntimeError('请在 Blender 独立后台进程中运行。')
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene
tmp=TemporaryDirectory(prefix='gdufs-motion-')
out=Path(tmp.name)
label=s.get('广外表面修复','V1.0.0')
assert '中环东路' in s.objects and any(o.name.startswith('场地 | 中环东路') for o in s.objects)
for m in list(s.timeline_markers):
    s.timeline_markers.remove(m)
for o in s.objects:
    o.hide_render=not (o.name.startswith('场地 | 中环东路') or o.name=='中环东路'
                       or (label in ('V1.0.3','V1.0.4','V1.0.5','V1.0.6','V1.0.7','V1.0.8','V1.0.9') and o.name in bpy.data.collections['道路系统'].objects))
cam=bpy.data.objects.new('检测',bpy.data.cameras.new('检测'));s.collection.objects.link(cam)
s.camera=cam
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=1060
s.render.resolution_y=680
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.display.render_aa='OFF'
sh=s.display.shading
sh.light='FLAT'
sh.color_type='MATERIAL'
sh.show_cavity=False
sh.show_object_outline=False
cam.data.lens=42
v=next(a.spaces.active for a in bpy.data.screens['Layout'].areas if a.type=='VIEW_3D')
cam.data.clip_start=v.clip_start
cam.data.clip_end=v.clip_end
# 与 land.py 的中环东路控制点一致，每个截面取道路中部的 13 个点。
# 平面坐标以米为单位，保留连续九帧均落在成像范围内的采样点。
p=np.array([(199,1562),(246,1576),(319,1601),(539,1715),(732,1929),(880,2175),(1031,2360),(1045,2377)],dtype=float)
if label in ('V1.0.3','V1.0.4','V1.0.5','V1.0.6','V1.0.7','V1.0.8','V1.0.9'):
    import runpy
    p=np.array(runpy.run_path(str(Path(__file__).with_name('road_layout.py')))['MIDDLE'],dtype=float)
for _ in range(2):
    p=np.vstack([p[0],np.stack([.75*p[:-1]+.25*p[1:],.25*p[:-1]+.75*p[1:]],axis=1).reshape(-1,2),p[-1]])
samples=[]
for a,b in zip(p,p[1:]):
    if not 1630<a[1]<2210:continue
    dist=np.linalg.norm(b-a); right=np.array((a[1]-b[1],b[0]-a[0]))/dist
    for f in np.linspace(0,1,round(dist/2),endpoint=False):
        for d in np.linspace(-12,12,13):
            x,y=a+f*(b-a)+right*d
            samples.append(((x-800)*.552253,(1600-y)*.54912,-.014,1))
points=np.array(samples)
center=Vector(np.mean(points[:,:3],axis=0))
results=[];visible=[]
for frame in range(9):
    t=.58+.013*frame
    cam.location=center+Vector((441*math.cos(t),441*math.sin(t),305.))
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    fn=str(out/(label+'-motion%d.png'%frame))
    s.render.filepath=fn
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(fn)
    w,h=im.size
    buf=np.empty(w*h*4,'f');im.pixels.foreach_get(buf)
    col=buf.reshape((h,w,4))
    mat=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=w,y=h)@cam.matrix_world.inverted()
    clip=points@np.array(mat).T
    x,y=((clip[:,:2]/clip[:,3:]*.5+.5)*np.array([w,h])).astype('i').T
    valid=(x>0)&(x<w-1)&(y>0)&(y<h-1)
    rgb=col[y.clip(0,h-1),x.clip(0,w-1),:3]
    assert np.std(rgb[:,0])>.001, '测试图没有渲染出可辨材质'
    grass=(rgb[:,1]>rgb[:,0]*1.14)&(rgb[:,1]>rgb[:,2]*1.14)
    results.append(grass);visible.append(valid)
    bpy.data.images.remove(im)
ok=np.all(visible,axis=0)
data=np.stack(results)[:,ok]
print('TEMPORAL',label,data.shape,'class flips',int(np.sum((data[1:]!=data[:-1]).any(axis=0))),'grass pixels',int(data.sum()),'of',data.size,'per frame',data.sum(axis=1).tolist(),'clip',cam.data.clip_start,cam.data.clip_end)
tmp.cleanup()
assert data.shape[1] > 5000
if label in ('V1.0.1','V1.0.2','V1.0.3','V1.0.4','V1.0.5','V1.0.6','V1.0.7','V1.0.8','V1.0.9'):
    # 在不同显卡和驱动下，允许少量边缘像素偏差。
    assert data.mean()<.001, '路面出现过多草地像素'
