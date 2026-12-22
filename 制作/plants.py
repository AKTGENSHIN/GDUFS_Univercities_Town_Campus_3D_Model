"""从已打包的公开模型读取共享网格。来源和转换方法见 参考资料/植被来源.md。"""
def campus_flora_models():
    import hashlib

    def append_meshes(path,names):
        with bpy.data.libraries.load(str(path),link=False) as (src,dst):
            missing=set(names)-set(src.meshes)
            if missing:raise ValueError((path,missing))
            dst.meshes=list(names)
        for mesh in dst.meshes:
            mesh.use_fake_user=False
        return dst.meshes

    keys='street avenue ficus island broad jacaranda palm_tall palm_medium pine shrub_a shrub_b'.split()
    names=['校园植被 · '+k for k in keys]
    flowers=['岭南植物 · 簕杜鹃 · 花灌木'+str(i) for i in (1,2)]
    library=OUT/'广外大学城校区-场景-V1.0.4.blend'
    before=set(bpy.data.images)
    if library.exists():
        meshes=append_meshes(library,names+flowers)
    else:
        meshes=[append_meshes(SRC/'检查'/'植物'/(k+'.blend'),[n])[0] for k,n in zip(keys,names)]
        meshes+=append_meshes(OUT/'广外大学城校区-场景-V1.0.3.blend',flowers)

    # 两种棕榈共用源贴图。色彩空间、透明解释相同的相同内容只打包一次。
    packed={}
    for im in list(bpy.data.images):
        if im in before:continue
        if not im.packed_file:raise ValueError('缺少内嵌贴图 '+im.name)
        sig=(hashlib.sha256(im.packed_file.data).digest(),im.colorspace_settings.name,im.alpha_mode)
        if sig in packed:
            im.user_remap(packed[sig])
            bpy.data.images.remove(im)
        else:
            packed[sig]=im
    db=dict(zip(keys,meshes))
    # 保留旧版每类选择列表的长度，避免改变场景配套设施的随机序列。
    def group(names):return [db[k] for k in names.split()]
    return db,dict(tree=group('street street island broad ficus ficus'),
        palm=group('palm_tall palm_medium'),pine=group('pine pine'),
        bush=group('shrub_a shrub_b shrub_a'),pink=meshes[-2:])


def adapt_tree(obj,x,y,z,s):
    # 单独的随机源按栽植点固定。湖岸留低垂展冠，校道用成排卵形冠，林地增加老榕。
    rng=random.Random(round(x*100)*1000003+round(y*100))
    p=rng.random()
    xy=1.
    height=1.
    if s<=.71 or .23<z<.58:
        key='street'
        xy,height=.82,.79
    elif 790<x<1260 and 1250<y<1850:
        key='island' if p<.34 else 'broad' if p<.57 else 'ficus' if p<.84 else 'street'
    elif z>=-.05:
        key='street' if p<.76 else 'ficus' if p<.92 else 'island'
        xy=1.06
    else:
        key='street' if p<.41 else 'ficus' if p<.72 else 'island' if p<.85 else 'broad' if p<.966 else 'jacaranda'
    if key=='ficus':
        xy*=.94
        height*=.91
    obj.data=plant_meshes[key]
    obj.scale.x*=xy*rng.uniform(.96,1.06)
    obj.scale.y*=xy*rng.uniform(.96,1.06)
    obj.scale.z*=height


plant_meshes,flora=campus_flora_models()

