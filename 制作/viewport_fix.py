"""广外外景 V1.0.1。修复脚本生成的初版几何，不修改 Blender 全局偏好。"""
from pathlib import Path
import importlib.util
import bpy
from mathutils import Quaternion, Vector


def _local(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name+'.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def stabilize(scene):
    if scene.get("广外表面修复") != "V1.0.1":
        for name in ('dorm_surfaces','road_surfaces','building_surfaces'):
            module = _local(name)
            print(name,getattr(module,'fix_'+name)(),flush=True)
        scene['广外表面修复'] = 'V1.0.1'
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
                # 初始自由视角对准本次复查的教学楼、中环东路和生活区。
                r=v.region_3d
                r.view_perspective='PERSP'
                r.view_location=Vector((-49.77,-27.0,48.52))
                r.view_distance=340
                r.view_rotation=Quaternion((-.1982898,-.0798446,-.3888779,-.8961472)).normalized()
                v.lens=38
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
