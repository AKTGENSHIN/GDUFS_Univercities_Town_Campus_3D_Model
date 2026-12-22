"""广外外景 V1.0.7。从原始建模脚本生成，不修改 Blender 全局偏好。"""
from pathlib import Path
import importlib.util
import bpy
from mathutils import Vector


def _local(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name+'.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def stabilize(scene, pool_plan):
    if not scene.get("广外表面修复"):
        for name in ('dorm_surfaces','road_surfaces','building_surfaces'):
            module = _local(name)
            print(name,getattr(module,'fix_'+name)(),flush=True)
        _local('pool_view').set_pool_view(scene, pool_plan)
        scene['广外表面修复'] = 'V1.0.7'
    # 只调整当前文件，保留显卡设置和应用首选项。
    scene.display.viewport_aa = '8'
    scene.display.shading.show_cavity = False
    scene.display.shading.show_object_outline = False
    for screen in bpy.data.screens:
        for ar in screen.areas:
            if ar.type!='VIEW_3D':
                continue
            v=ar.spaces.active
            v.clip_start=1.0
            v.clip_end=4500
            v.shading.show_cavity=False
            v.shading.show_object_outline=False
            v.lock_camera=False
            if screen.name == 'Layout':
                # 广外东路上方向西看，打开即见二号门、沿街围栏与进校主路。
                r=v.region_3d
                r.view_perspective='PERSP'
                eye=Vector(((896-800)*.552253,(1600-2635)*.54912,19))
                target=Vector(((799-800)*.552253,(1600-2624)*.54912,1.2))
                r.view_location=target
                r.view_distance=(eye-target).length
                r.view_rotation=(target-eye).to_track_quat('-Z','Y')
                v.lens=54
    for marker in scene.timeline_markers:
        cam=marker.camera
        if not cam:
            continue
        data=cam.data
        if data.type=='ORTHO':
            data.clip_start=1.
            data.clip_end=3400 if marker.frame==1 else 2300
        else:
            data.clip_start=min(20.,max(1.,cam.location.z*.08))
            data.clip_end=8000.
    bpy.context.view_layer.update()
