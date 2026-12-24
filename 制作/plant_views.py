"""在后台从交付的 .blend 输出同位置树木对照，保持工程中的 16 个机位不变。"""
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
camera=bpy.data.objects.new('树木校核',bpy.data.cameras.new('树木校核'))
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


for name,eye,target,lens in [('生活区主路',(579,2360,3.65),(573,2312,4.8),27),
        ('沿湖校道',(1014,1406,3.1),(981,1363,4.9),26),
        ('南苑树列',(542,2499,3.1),(552,2450,4.35),27)]:
    camera.location=pos(*eye)
    camera.rotation_euler=(pos(*target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=lens
    camera.data.clip_start=.6
    camera.data.clip_end=3500
    scene.render.filepath=str(output/(name+'-'+output_version+'.png'))
    bpy.ops.render.render(write_still=True)
