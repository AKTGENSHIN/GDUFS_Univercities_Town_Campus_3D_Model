# 在独立的 Blender 后台进程中打开交付物后核验，既不改写也不另存工程。
import bpy, sys, math, json
from pathlib import Path
from mathutils import Vector
from collections import Counter
s=bpy.context.scene
data=bpy.data
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1.
assert s.frame_current==2 and s.camera.name.startswith('02')
views=[]
for n in range(1,17):
    s.frame_set(n)
    views.append(s.camera.name)
    assert s.camera.name.startswith(str(n).zfill(2)),(n,s.camera.name)
assert len(data.cameras)==16
s.frame_set(2)
fonts=[(f.name, f.packed_file.size if f.packed_file else None) for f in data.fonts if f.filepath and f.filepath!='<builtin>']
assert all(u[1] for u in fonts),fonts
assert not data.libraries
assert len(data.texts)>0
assert not [im for im in data.images if im.source=='FILE' and not im.packed_file and im.filepath]
checks={}
for m in data.meshes:
    if not len(m.vertices) or not len(m.polygons):checks[m.name]='empty'
    elif m.validate(verbose=False,clean_customdata=False):checks[m.name]='invalid geometry'
def measure(name,angle,pts):
    ob=next(o for o in s.objects if o.name.startswith(name) and '田径场' in o.name)
    a=math.cos(angle);b=math.sin(angle)
    x=[];y=[]
    for v in ob.data.vertices[:pts]:
        p=ob.matrix_world@v.co
        x.append(p.x*a-p.y*b)
        y.append(p.x*b+p.y*a)
    return [round(max(y)-min(y),3),round(max(x)-min(x),3)]
dims={'主体育场':measure('主体育场',-.232,122),'西体育场':measure('西体育场',0,5)}
print(dims,fonts,checks,views,flush=True)
assert abs(dims['主体育场'][0]-180)<.1 and abs(dims['主体育场'][1]-104)<.1
assert abs(dims['西体育场'][0]-184)<.1 and abs(dims['西体育场'][1]-108)<.1
invalid=[o.name for o in s.objects if not all(math.isfinite(k) for k in o.location)]
assert not invalid
assert not checks,checks
# 修复版需确保实际保存的屏幕也带有视口设置。
view_report = {}
if s.get('广外表面修复') in ('V1.0.1','V1.0.2','V1.0.3','V1.0.4','V1.0.5','V1.0.6','V1.0.7','V1.0.8','V1.0.9'):
    views3d = [a.spaces.active for screen in data.screens for a in screen.areas if a.type=='VIEW_3D']
    assert views3d and all(v.clip_start >= 1 and v.clip_end == 4500 for v in views3d)
    assert all(not v.shading.show_cavity and not v.shading.show_object_outline for v in views3d)
    assert all(c.clip_start >= 1 for c in data.cameras)
    assert any(m.get('路面已镶嵌') for m in data.meshes)
    view_report = {'校验视区个数':len(views3d), '自由视角裁剪范围（米）':[1,4500],
                   '已处理宿舍及公寓':sum(bool(m.get('gdufs_dorm_relief_v1')) for m in data.meshes),
                   '已处理楼体拼缝':sum(bool(m.get('接缝已修整')) for m in data.meshes)}
if s.get('广外表面修复') in ('V1.0.2','V1.0.3','V1.0.4','V1.0.5','V1.0.6','V1.0.7','V1.0.8','V1.0.9'):
    pool=s.objects['游泳场 | 双池、分道与出发台']
    m=pool.data
    layout=next(a.spaces.active for a in data.screens['Layout'].areas if a.type=='VIEW_3D')
    assert layout.shading.color_type=='TEXTURE' and layout.region_3d.view_perspective=='PERSP'
    assert m.uv_layers.active.name=='双池平面投影'
    atlas=data.images['游泳场 · 双池俯视']
    assert atlas.packed_file and tuple(atlas.size)==(440,320)
    mask=pool.modifiers['分道绳 · 高空预览']
    assert mask.show_viewport and not mask.show_render
    live=pool.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    assert len(m.vertices)-len(live.vertices)==1080
    horizontal=[f for f in m.polygons if f.normal.z>.9999 and f.center.z<.239]
    water=[sum(f.area for f in horizontal if abs(f.center.z-.238)<1.e-5 and f.center.x*side>0)
           for side in (-1,1)]
    assert all(abs(area-25*50)<.05 for area in water)
    # 铺装面积允许边界小幅裁切，重叠的整块衬底会使总面积大幅增加。
    covered=sum(f.area for f in horizontal)
    assert abs(covered-84.5*61)<55 and covered<=84.5*61+.1
    view_report['游泳场']={'含标线水面面积（平方米）':[round(a,2) for a in water],
                         '双池俯视贴图（已打包字节）':atlas.packed_file.size,
                         '正式渲染保留分道绳完整截面':not mask.show_render}
z={'文件名':Path(data.filepath).name,'Blender 版本':bpy.app.version_string, '每单位米数':s.unit_settings.scale_length,
   '场地外框长宽（米）':dims,'相机与帧号':views,'已打包字体和字节数':fonts,
   '集合及物体数':{col.name:len(col.objects) for col in data.collections},'场景物体':len(s.objects),
   '网格数据块':len(data.meshes),'不重复网格面数':sum(len(m.polygons) for m in data.meshes),
   '材质数':len(data.materials),'失效网格':checks,'外部链接库数量':len(data.libraries),
   '说明':'单个网格的结构校验及相机切换、材质引用、字体、场地标尺抽查。物理尺寸和现实位置仍需实测。'}
if view_report: z['视口修复']=view_report
if s.get('广外表面修复') in ('V1.0.5','V1.0.6','V1.0.7','V1.0.8','V1.0.9'):
    lights={prefix:sum(o.name.startswith(prefix+' ') for o in s.objects)
            for prefix in ('广场高杆灯','庭院灯','湖畔矮灯')}
    assert lights['广场高杆灯']==18 and lights['庭院灯']==38, lights
    circle=[o for o in s.objects if o.type=='MESH' and
            any(c.name.startswith('绿化') for c in o.users_collection)
            and math.hypot(o.location.x-18.56,o.location.y-168.98)<13.75]
    assert len(circle)==25 and all(o.name.startswith('灌木 ') and o.location.z>0 for o in circle), [
        (o.name,o.location.z) for o in circle]
    z['近景']={'灯具套数':lights,'湖畔圆台花坛株数':len(circle),
              '桥侧植株':json.loads(s['植被校核'])['桥栏花篮']}
# Preserve the historic version stored by Blender. Only name the output after the file.
import re
_report_version=re.search(r'-(V[0-9]+[.][0-9]+)(?=-|[.]blend$)',Path(data.filepath).name)
_report_prefix=_report_version[1]+'-' if _report_version else ''
Path(data.filepath).with_name(_report_prefix+'工程自检.json').write_text(json.dumps(z,ensure_ascii=False,indent=2),encoding='utf8')
print('PASS',len(data.meshes),len(s.objects),len(data.materials))
