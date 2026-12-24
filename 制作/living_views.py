"""在后台从交付的 .blend 输出同位置生活区出入口与球场对照，保持工程中的 16 个机位不变。"""
from pathlib import Path
import bpy,sys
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
if 'turnstiles' in args:
    # 同一街侧机位复拍两版。与门岗本体解耦，确保移动一号门后相机不跟着移动。
    import math
    def street(n,x,y,z):
        u,v,ang={1:(746.789,2009.729,-127.997),3:(313.999,2927.529,25.216),
                 4:(373.415,2434.528,131.362)}[n]
        a=math.radians(ang)
        return (u+(x*math.cos(a)-y*math.sin(a))/.552253,
                v+(x*math.sin(a)+y*math.cos(a))/.54912,z)
    views=[
        ('一号门退距',street(1,.5,30,21),street(1,0,-4,1.4),37),
        ('三号门双侧闸机',street(3,-2.9,19,3.65),street(3,.55,0,1.36),32),
        ('四号门双侧闸机',street(4,2.2,18,3.2),street(4,0,0,1.35),32),
        ('风采园右侧通道',street(3,3.57,3.72,1.86),street(3,5.14,0,.94),41),
        ('贝岗门左侧通道',street(4,-3.17,4.93,1.83),street(4,-5.53,-.33,1.14),37),
        ('三号门左侧转闸',street(3,-3.01,5.69,1.81),street(3,-5.46,0,1.14),40),
        ('三号门右侧转闸',street(3,6.98,5.51,1.62),street(3,5.1,0,1.14),39)]
if 'draft' in args:
    scene.cycles.samples=5
    scene.render.resolution_percentage=50
    output=Path(__file__).resolve().parent/'检查'/('转闸' if 'turnstiles' in args else '生活区')
    output.mkdir(parents=True,exist_ok=True)
for i,(name,eye,target,lens) in enumerate(views,1):
    if 'spin' in args and ('turnstiles' not in args or i!=6):continue
    if any(a.isdigit() for a in args) and str(i) not in args:continue
    camera.location=pos(*eye)
    camera.rotation_euler=(pos(*target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=lens
    camera.data.clip_start=.6
    camera.data.clip_end=3500
    if 'spin' in args:
        # 在后台内存副本中转一格。成品的帧范围、镜头和转子不写回。
        rotor, = [o for o in scene.objects if o.get('独立转子') and '左侧转子' in o.name]
        scene.frame_start,scene.frame_end=1,60
        for frame in range(1,61):
            fraction=max(0,min(1,(frame-5)/50))
            rotor.rotation_euler.z=-math.radians(120)*fraction**2*(3-2*fraction)
            rotor.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
        scene.render.resolution_x,scene.render.resolution_y=1184,720
        scene.cycles.samples=10
        scene.render.use_persistent_data=True
        scene.render.fps=24
        scene.render.fps_base=1
        scene.render.image_settings.media_type='VIDEO'
        scene.render.ffmpeg.format='MPEG4'
        scene.render.ffmpeg.codec='H264'
        scene.render.ffmpeg.constant_rate_factor='HIGH'
        scene.render.use_file_extension=False
        scene.render.filepath=str(output/('三号门转动演示-'+output_version+'.mp4'))
        bpy.ops.render.render(animation=True)
        break
    scene.render.filepath=str(output/(name+'-'+output_version+'.png'))
    bpy.ops.render.render(write_still=True)
