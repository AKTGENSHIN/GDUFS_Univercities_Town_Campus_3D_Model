"""在后台从交付的 .blend 输出同位置生活区出入口与球场对照，保持工程中的 16 个机位不变。"""
from pathlib import Path
import bpy,sys
from mathutils import Vector

if not bpy.app.background:
    raise RuntimeError('请仅在 Blender 后台模式使用。')
scene=bpy.context.scene
version=scene['广外表面修复']
output=Path(__file__).resolve().parents[1]/'成果'/'视口对照'
output.mkdir(parents=True,exist_ok=True)
for mark in list(scene.timeline_markers):
    scene.timeline_markers.remove(mark)
camera=bpy.data.objects.new('生活区出入口与球场校核',bpy.data.cameras.new('生活区出入口与球场校核'))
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


views=[
    ('二号门与主路',(896,2635,19),(799,2624,1.2),30),
    ('二号门内校道',(838,2628,44),(697,2623,0),30),
    ('三号门与风采园',(328,2997,22),(304,2900,3),31),
    ('四号门贝岗门',(328,2394,12),(382,2440,1.5),32),
    ('一号门临街侧',(793,1975,6),(746,2010,1.6),33),
    ('一号门与中环东路',(677,2068,27),(750,2007,0),27),
    ('南苑七八栋',(205,2634.5,68),(358,2634.5,2),40),
    ('楼间羽毛球场',(396,2623,3.8),(344,2636,1),32)]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'draft' in args:
    scene.cycles.samples=5
    scene.render.resolution_percentage=50
    output=Path(__file__).resolve().parent/'检查'/'生活区'
    output.mkdir(parents=True,exist_ok=True)
for i,(name,eye,target,lens) in enumerate(views,1):
    if any(a.isdigit() for a in args) and str(i) not in args:continue
    camera.location=pos(*eye)
    camera.rotation_euler=(pos(*target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=lens
    camera.data.clip_start=.6
    camera.data.clip_end=3500
    scene.render.filepath=str(output/(name+'-'+version+'.png'))
    bpy.ops.render.render(write_still=True)
