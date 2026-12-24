# 摄影机和自然光，Cycles 默认 CPU 打开以便跨机器；本地用 OptiX 加速预览
arguments=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
preview='draft' in arguments
scene.world=bpy.data.worlds.new('校园晴空')
scene.world.use_nodes=True
nodes=scene.world.node_tree.nodes;links=scene.world.node_tree.links
bg=nodes.get('Background');bg.inputs['Color'].default_value=(.6,.773,1.,1);bg.inputs['Strength'].default_value=.56
# two-tone background for low-altitude views
tex=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ');ramp=nodes.new('ShaderNodeValToRGB')
tex.location=(-850,200);sep.location=(-600,200);ramp.location=(-360,200)
links.new(tex.outputs['Normal'],sep.inputs[0])
mul=nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=-2.75;mul.location=(-490,-30)
links.new(sep.outputs[2],mul.inputs[0]);links.new(mul.outputs[0],ramp.inputs[0])
ramp.color_ramp.elements[0].color=(1.25,1.62,2.1,1);ramp.color_ramp.elements[1].color=(.17,.47,1.2,1)
links.new(ramp.outputs[0],bg.inputs[0])
day=bpy.data.lights.new('上午日照','SUN');day.energy=3.1;day.angle=.052;day.color=(1,.902,.764)
sun=linkobj(bpy.data.objects.new('日光 | 东南',day),'日照和机位')
sun.location=(500,-380,710);sun.rotation_euler=Vector((-500,380,-710)).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES';scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.render.resolution_percentage=100;scene.render.film_transparent=False;scene.render.use_persistent_data=True
scene.cycles.samples=48;scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
scene.cycles.use_denoising=True;scene.cycles.use_adaptive_sampling=True
scene.cycles.transparent_max_bounces=64
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.24
cams={};pref={}
def camera(key,name,at,to,lens=40,width=0,dims=(1920,1200)):
    data=bpy.data.cameras.new(name)
    data.clip_end=8000;data.clip_start=.25;data.lens=lens
    if width:data.type='ORTHO';data.ortho_scale=width
    cam=linkobj(bpy.data.objects.new(name,data),'日照和机位')
    cam.location=xyz(*at);cam.rotation_euler=(Vector(xyz(*to))-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
    cams[key]=cam;pref[key]=dims
    cam['建议出图尺寸']=' × '.join(map(str,dims))
camera('all','01 · 全校鸟瞰',(-1840,2610,1470),(776,1540,0),width=1855,dims=(2560,1320))
camera('core','02 · 语心湖与教学组团',(1420,762,272),(789,1320,2),37)
camera('gate','03 · 正门望向图书馆',(*origin.p(343,0),2.82),(*origin.p(-170,0),11.77),39)
camera('lib','04 · 图书馆与语心广场',(*origin.p(83,25),17),(*origin.p(-180,-51),12),39)
camera('lake','05 · 语心湖三桥',(837,1305,5.16),(985,1522,2.01),26)
camera('sports','06 · 体育区',(1302,1418,272),(635,747,0),37)
camera('life','07 · 宿舍生活区',(-240,3080,211),(563,2376,6),39)
camera('plan','08 · 正北俯视总图',(841,1545,1520),(841,1545,0),width=1783,dims=(1420,2400))
camera('tower','09 · 钟楼与博学楼',(632,1548,16),(735,1527,18.7),26)
camera('gym','10 · 体育馆与主看台',(145,686,116),(684,543,12),37)
camera('front','11 · 校园中轴与湖岸',(1803,1920,200),(829,1204,12),46)
camera('hall','12 · 教学楼与知行广场',(806,2060,70),(846,1904,1.8),27)
camera('sign','13 · 湖畔校名装置',(*origin.p(-8,93),3.53),(*origin.p(13,155),.49),33)
camera('dorm','14 · 北苑宿舍街景',(579,2378,10.1),(507,2306,12.6),26)
camera('field','15 · 田径场看台',(901,605,4.62),(698,648,9.98),25)
camera('office','16 · 行政区与湖畔广场',(906,1459,116),(1201,1790,5),36)
cams['plan'].data.sensor_fit='VERTICAL'
scene.frame_start=1;scene.frame_end=len(cams)
for i,cam in enumerate(cams.values(),1):
    marker=scene.timeline_markers.new(cam.name,frame=i)
    marker.camera=cam
scene.frame_set(2);scene.camera=cams['core']
scene.render.resolution_x=1920;scene.render.resolution_y=1200
for screen in bpy.data.screens:
    for ar in screen.areas:
        if ar.type=='VIEW_3D':
            v=ar.spaces.active
            v.shading.type='SOLID';v.shading.color_type='MATERIAL'
            v.shading.light='STUDIO'
            v.overlay.show_overlays=False
            v.region_3d.view_location=Vector(xyz(818,1470,0));v.region_3d.view_distance=710
            v.region_3d.view_rotation=cams['core'].rotation_euler.to_quaternion()
            v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=9
            v.lens=38
# 独立命名空间，避免重建脚本的全局变量覆盖修复模块。
import runpy
runpy.run_path(str(SRC/'viewport_fix.py'))['stabilize'](scene, pool_plan)
scene['植被校核']=json.dumps(runpy.run_path(str(SRC/'plant_clearance.py'))['run'](scene,road_refs,plant_meshes),ensure_ascii=False)
runpy.run_path(str(SRC/'plaza_lighting.py'))['place_plaza_lights'](scene)
bpy.data.texts.new('近景校核与来源').write((ROOT/'参考资料'/'近景校核.md').read_text(encoding='utf8'))
bpy.data.texts.new('下沉广场与校界').write((ROOT/'参考资料'/'下沉广场与校界.md').read_text(encoding='utf8'))
bpy.data.texts.new('生活区入口与球场').write((ROOT/'参考资料'/'生活区入口与球场.md').read_text(encoding='utf8'))
bpy.data.texts.new('植物来源与署名').write((ROOT/'参考资料'/'植被来源.md').read_text(encoding='utf8'))
scene['比例与朝向']='1 单位 = 1 m。+Y 北，+X 东。A01 图上 (800,1600) 为局部原点。'
scene['范围']='外环东路 178 号 · 广外大学城校区外部场景，2025年卫星底图，校验至2026年可见资料'
scene['说明']='摄影参考重建。位置和高度含估算，不供测量。楼内及邻校未制作。'
scene['定位影像']='Source: Esri, Vantor, Earthstar Geographics, and the GIS User Community. WV02 2025-03-25'
scene['全景参考']='720云 / c6vkOl2q58q / 校门、广场、语心湖、艺术学院外、教学楼 A、宿舍及体育馆上空等视点'
if (ROOT/'场景说明.md').exists():
    textblock=bpy.data.texts.new('请先阅读 · 校区说明');textblock.write((ROOT/'场景说明.md').read_text(encoding='utf8'))
for f in fonts.values():
    if not f.packed_file:f.pack()
for o in list(bpy.context.selected_objects):o.select_set(False)
for col in scene.collection.children:
    if col.name.startswith('绿化'):col.color_tag='COLOR_04'
    elif col.name.startswith('道路') or col.name.startswith('地貌'):col.color_tag='COLOR_05'
    elif col.name.startswith('生活'):col.color_tag='COLOR_03'
    else:col.color_tag='COLOR_02'
if 'nosave' not in arguments:
    bpy.context.preferences.filepaths.save_version=0
    savepath=OUT/('试排.blend' if preview else '广外大学城校区-场景-V0.9-重建.blend')
    if savepath.exists():
        from datetime import datetime
        savepath=OUT/(savepath.stem+'-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(savepath),compress=True)
def render_views():
    if not any(key in cams for key in arguments):return
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='OPTIX'
        if any(d.use for d in prefs.devices):scene.cycles.device='GPU'
    except Exception as e:log('CPU fallback',e)
    scene.cycles.samples=4 if preview else 16
    for key in arguments:
        if key not in cams:continue
        scene.frame_set(list(cams.keys()).index(key)+1);scene.camera=cams[key];w,h=pref[key];scene.render.resolution_x=w;scene.render.resolution_y=h
        scene.render.resolution_percentage=49 if preview else 100
        dest=SRC/'检查' if preview else OUT/'V0.9-渲染图'
        dest.mkdir(exist_ok=True)
        scene.render.filepath=str(dest/(key+'.png' if preview else cams[key].name+'.png'))
        log('Rendering',key);bpy.ops.render.render(write_still=True);log('Rendered',key)
render_views()

