"""在后台从交付的 .blend 输出同位置下沉广场、校界和临水建筑对照，保持工程中的 16 个机位不变。"""
from pathlib import Path
import bpy
from mathutils import Vector

if not bpy.app.background:
    raise RuntimeError('请仅在 Blender 后台模式使用。')
scene=bpy.context.scene
version=scene['广外表面修复']
# The stored version remains the input for historical checks.
output_version = {f'V1.0.{i}': f'V0.{i}' for i in range(11)}.get(version, version)
output=Path(__file__).resolve().parents[1]/'成果'/'视口对照'
output.mkdir(parents=True,exist_ok=True)
for mark in list(scene.timeline_markers):
    scene.timeline_markers.remove(mark)
camera=bpy.data.objects.new('下沉广场、校界和临水建筑校核',bpy.data.cameras.new('下沉广场、校界和临水建筑校核'))
scene.collection.objects.link(camera)
scene.camera=camera
scene.render.engine='CYCLES'
scene.cycles.samples=20
scene.cycles.transparent_max_bounces=64
scene.render.resolution_x,scene.render.resolution_y=1680,1020
scene.render.resolution_percentage=100
prefs=bpy.context.preferences.addons['cycles'].preferences
if 'OPTIX' in [d[0] for d in prefs.get_device_types(bpy.context)]:
    prefs.compute_device_type='OPTIX'
    prefs.refresh_devices()
    for device in prefs.devices:
        device.use=device.type=='OPTIX'
    if any(d.use for d in prefs.devices):
        scene.cycles.device='GPU'

def pos(x,y,z):
    return Vector(((x-800)*.552253,(1600-y)*.54912,z))


for name,eye,target,lens in [
        ('下沉广场双梯',(792,2062,66),(850,1930,-1),26),
        ('双隧道口',(856,1972,-2.36),(825,1999,-3.42),25),
        ('东侧骑行坡',(937,1890,8),(838,1996,-4.1),32),
        ('洞内通窗',(779,2038,-2.95),(736,2081,-3.1),22),
        ('生活区骑行坡',(623,2177,6),(739,2084,-5),32),
        ('博学楼岸线',(1036,1830,27.7),(1039,1736,5.5),24),
        ('博学楼转角',(1095,1772,24),(1020,1730,5.9),28),
        ('校园铁栏',(680,1908,2.9),(677,1917,1.24),25),
        ('沿街围栏',(706,1940,1.65),(692,1935,1.27),28)]:
    camera.location=pos(*eye)
    camera.rotation_euler=(pos(*target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=lens
    camera.data.clip_start=.6
    camera.data.clip_end=3500
    scene.render.filepath=str(output/(name+'-'+output_version+'.png'))
    bpy.ops.render.render(write_still=True)
