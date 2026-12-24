"""从截图附近向外拉远，分开检测视口颜色跳变和水面被底层遮挡。
独立后台运行，不保存场景。加 -- previews 可导出同机位工作台预览。
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import bpy
import numpy as np
from mathutils import Vector, Quaternion

if not bpy.app.background:
    raise RuntimeError('此测试仅供 Blender 后台进程运行')

s = bpy.context.scene
version = s['广外表面修复']
# The stored version remains the input for historical checks.
output_version = {f'V1.0.{i}': f'V0.{i}' for i in range(11)}.get(version, version)
pool = s.objects['游泳场 | 双池、分道与出发台']
view = next(a.spaces.active for a in bpy.data.screens['Layout'].areas if a.type=='VIEW_3D')
# 让后台 Workbench 使用已保存的 Layout 视口设置和修改器状态。
for mod in pool.modifiers:
    mod.show_render = mod.show_viewport
for marker in list(s.timeline_markers):
    s.timeline_markers.remove(marker)
cam = bpy.data.objects.new('泳池检测',bpy.data.cameras.new('泳池检测'))
s.collection.objects.link(cam)
s.camera = cam
cam.rotation_mode = 'QUATERNION'
cam.data.clip_start,cam.data.clip_end = view.clip_start,view.clip_end
s.render.engine = 'BLENDER_WORKBENCH'
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGB'
s.display.render_aa = 'OFF'
sh = s.display.shading
for key in ('light','color_type','studio_light','show_cavity','show_object_outline'):
    setattr(sh,key,getattr(view.shading,key))


def pose(d, step, w=480, h=432):
    # 模拟广角视口中央的裁剪，透视和每米像素数不随裁剪大小变化。
    s.render.resolution_x,s.render.resolution_y = w,h
    cam.data.lens = 1105*36/w
    cam.data.shift_x,cam.data.shift_y = 96.14/w,-66.3/w
    cam.rotation_quaternion = (Quaternion((0,0,1),.837+step*.006) @
                               Quaternion((1,0,0),.478+step*.002))
    cam.location = pool.location+cam.rotation_quaternion @ Vector((-d*.087,d*.060,d+step))
    bpy.context.view_layer.update()


def render(path):
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def sample(path, points):
    render(path)
    image = bpy.data.images.load(str(path),check_existing=False)
    w,h = image.size
    pixels = np.empty(w*h*4,'f')
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    matrix = cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=w,y=h)
    projected = points @ np.array(matrix @ cam.matrix_world.inverted()).T
    x,y = ((projected[:,:2]/projected[:,3:]*.5+.5)*[w,h]).astype('i').T
    assert np.all((0<=x)&(x<w)&(0<=y)&(y<h))
    return pixels.reshape(h,w,4)[y,x,:3]


if 'previews' in sys.argv:
    dest = Path(__file__).resolve().parents[1]/'成果'/'视口对照'
    dest.mkdir(exist_ok=True)
    for d, label in ((287.55,'游泳场'),(800.,'游泳场远景')):
        pose(d,0,736,560)
        render(dest/(label+'-'+output_version+'.png'))

# 每 25 厘米采样，避开池边、梯子、出发台和东池遮棚的投影。
# 远处多个位置可落在同一像素上，计数表示模型位置而非独立像素。
points = np.array([tuple(pool.location+Vector((cx+x/4,y/4,.238)))+(1,)
                   for cx in (-17.42,18.43) for x in range(-40,41)
                   for y in range(-88 if cx<0 else 8,89)])
with TemporaryDirectory(prefix='gdufs-pool-') as tmp:
    frame = Path(tmp)/'pool.png'
    for layers in (False,True):
        for ob in s.objects:
            ob.hide_render = ob != pool if layers else not ob.name.startswith('游泳场')
        if layers:
            # 单独为衬底、白边和地砖标红，水面、T 线和浮绳标绿。
            # 去掉真实颜色的差异，可以直接判断水下整块面是否穿出来。
            sh.light, sh.color_type = 'FLAT','MATERIAL'
            for mat in pool.data.materials:
                name = mat.name.split(' · ')[1]
                base = name in {'泳池白地砖','浅灰清水混凝土','通廊反光玻璃'}
                mat.diffuse_color = (1,0,0,1) if base else (0,1,0,1)
            # 白边和部分浮绳共用白漆，单独为池沿指定检测颜色。
            red = bpy.data.materials.new('白边检测')
            red.diffuse_color = (1,0,0,1)
            pool.data.materials.append(red)
            for f in pool.data.polygons:
                if abs(f.center.z-.221)<1.e-5 and f.normal.z>.99:
                    f.material_index = len(pool.data.materials)-1
            pool.data.update()
        for distance in (287.55,800.,1450.):
            frames = []
            for i in range(-3,4):
                pose(distance,i)
                frames.append(sample(frame,points))
            samples = np.array(frames)
            assert np.any(samples[:,:,1]>.2)
            if layers:
                hidden = samples[:,:,0] > samples[:,:,1]
                print('POOL layers', version, distance, 'occluded points',
                      hidden.any(axis=0).sum(), 'of',len(points),flush=True)
                if version in ('V1.0.2','V1.0.3','V1.0.4','V1.0.5','V1.0.6','V1.0.7','V1.0.8','V1.0.9'):
                    assert not hidden.any(), '检测到水下叠层透出'
            else:
                delta = np.ptp(samples,axis=0).max(axis=1)
                rms = np.sqrt(np.mean(np.var(samples,axis=0)))
                print('POOL motion', version, distance, 'RGB temporal RMS',round(float(rms),5),
                      'p95 range',round(float(np.percentile(delta,95)),5),flush=True)
                if version in ('V1.0.2','V1.0.3','V1.0.4','V1.0.5','V1.0.6','V1.0.7','V1.0.8','V1.0.9'):
                    assert rms < .035 and np.percentile(delta,95)<.18
