"""在后台从交付的 .blend 输出同位置桥梁与建筑对照，保持工程中的 16 个机位不变。"""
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
camera=bpy.data.objects.new('桥梁与建筑校核',bpy.data.cameras.new('桥梁与建筑校核'))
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
        ('桥侧花槽',(1105.1,1682.4,-0.4),(878.6,1370.7,3.7),28),
        ('湖岸全景',(842,1321,0.26),(1077,1644,3.9),27),
        ('桥面石栏',(840,1399,2.91),(877,1365,3.45),27),
        ('图书馆门廊',(666.07,1259.82,4.5),(607.87,1303.89,10),31),
        ('校名石',(1021.9,999.22,2.5),(992.01,1024.35,2.4),31),
        ('北苑阳台',(579,2378,10.1),(507,2306,12.6),26),
        ('北苑门厅',(568,2339,2.2),(533,2316,2.1),34)]:
    camera.location=pos(*eye)
    camera.rotation_euler=(pos(*target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=lens
    camera.data.clip_start=.6
    camera.data.clip_end=3500
    scene.render.filepath=str(output/(name+'-'+output_version+'.png'))
    bpy.ops.render.render(write_still=True)
