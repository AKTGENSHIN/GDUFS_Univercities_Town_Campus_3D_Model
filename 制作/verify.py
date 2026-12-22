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
if s.get('广外表面修复') == 'V1.0.1':
    views3d = [a.spaces.active for screen in data.screens for a in screen.areas if a.type=='VIEW_3D']
    assert views3d and all(v.clip_start >= 1 and v.clip_end == 4500 for v in views3d)
    assert all(not v.shading.show_cavity and not v.shading.show_object_outline for v in views3d)
    assert all(c.clip_start >= 1 for c in data.cameras)
    assert any(m.get('路面已镶嵌') for m in data.meshes)
    view_report = {'校验视区个数':len(views3d), '自由视角裁剪范围（米）':[1,4500],
                   '已处理宿舍及公寓':sum(bool(m.get('gdufs_dorm_relief_v1')) for m in data.meshes),
                   '已处理楼体拼缝':sum(bool(m.get('接缝已修整')) for m in data.meshes)}
z={'文件名':Path(data.filepath).name,'Blender 版本':bpy.app.version_string, '每单位米数':s.unit_settings.scale_length,
   '场地外框长宽（米）':dims,'相机与帧号':views,'已打包字体和字节数':fonts,
   '集合及物体数':{col.name:len(col.objects) for col in data.collections},'场景物体':len(s.objects),
   '网格数据块':len(data.meshes),'不重复网格面数':sum(len(m.polygons) for m in data.meshes),
   '材质数':len(data.materials),'失效网格':checks,'外部链接库数量':len(data.libraries),
   '说明':'单个网格的结构校验及相机切换、材质引用、字体、场地标尺抽查。物理尺寸和现实位置仍需实测。'}
if view_report: z['视口修复']=view_report
Path(data.filepath).with_name('工程自检.json').write_text(json.dumps(z,ensure_ascii=False,indent=2),encoding='utf8')
print('PASS',len(data.meshes),len(s.objects),len(data.materials))
