"""从本地保存的授权模型制作 Blender 共享网格库。只在 Blender 后台执行。
来源、输入格式和许可见 参考资料/植被来源.md。正常重建直接复用成品内的同一套原型。
"""
from pathlib import Path
import sys
import json
import struct
import bpy
import numpy as np
from mathutils import Matrix

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'制作'/'检查'/'植物'
PREFIX='校园植被 · '
if not bpy.app.background:
    raise RuntimeError('请在独立的 Blender 后台进程中运行。')


def read(seq,key,width=1,dtype='i'):
    a=np.empty(len(seq)*width,dtype=dtype)
    seq.foreach_get(key,a)
    return a.reshape(-1,width) if width>1 else a


def mesh_data(m):
    v=read(m.vertices,'co',3,'f')
    index=read(m.loops,'vertex_index')
    return v,index,read(m.polygons,'loop_start'),read(m.polygons,'material_index')


def texture(file):
    im=bpy.data.images.load(str(D/file),check_existing=True)
    if not im.packed_file:
        im.pack()
        im.filepath_raw='//植被贴图/'+im.name
    return im


def surface(name,rgb,leaf=False,alpha=None,cutoff=.26,tint=(1.,1.,1.)):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=(.092,.211,.045,1) if leaf else (.154,.11,.076,1)
    t=mat.node_tree
    def add(kind,x,y):
        nd=t.nodes.new('ShaderNode'+kind)
        nd.location=x,y
        return nd
    link=t.links.new
    bs=t.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.64 if leaf else .83
    tex=add('TexImage',-950,230)
    tex.image=texture(rgb)
    # 同一网格实例之间只轻调明暗，保留原叶色、叶脉和树皮细节。
    mult=add('MixRGB',-350,290)
    mult.blend_type='MULTIPLY'
    mult.inputs[0].default_value=1
    link(tex.outputs['Color'],mult.inputs[1])
    if leaf:
        oi=add('ObjectInfo',-980,-220)
        ramp=add('ValToRGB',-685,-55)
        ramp.color_ramp.elements[0].color=(*(a*b for a,b in zip(tint,(.72,.84,.81))),1)
        ramp.color_ramp.elements[1].color=(*(a*b for a,b in zip(tint,(1.08,1.1,.95))),1)
        link(oi.outputs['Random'],ramp.inputs[0])
        link(ramp.outputs['Color'],mult.inputs[2])
        # 少量透射提亮逆光面，防止树冠下部发黑。
        back=add('BsdfTranslucent',30,-460)
        blend=add('MixShader',430,170)
        blend.inputs[0].default_value=.19
        link(mult.outputs[0],back.inputs['Color'])
        link(bs.outputs[0],blend.inputs[1])
        link(back.outputs[0],blend.inputs[2])
        out=t.nodes.get('Material Output')
        out.location=(930,160)
        link(blend.outputs[0],out.inputs[0])
    else:
        mult.inputs[2].default_value=(*tint,1)
    link(mult.outputs[0],bs.inputs['Base Color'])
    if alpha:
        if alpha is True:
            mask=tex.outputs['Alpha']
        else:
            a=add('TexImage',-950,-490)
            a.image=texture(alpha)
            a.image.colorspace_settings.name='Non-Color'
            mask=a.outputs['Color']
        clip=add('Math',-340,-230)
        clip.operation='GREATER_THAN'
        clip.inputs[1].default_value=cutoff
        link(mask,clip.inputs[0])
        # 裁切整个表面，包括叶背透光材质。
        if leaf:
            mix=add('MixShader',690,160)
            transp=add('BsdfTransparent',430,-130)
            link(clip.outputs[0],mix.inputs[0])
            link(transp.outputs[0],mix.inputs[1])
            link(blend.outputs[0],mix.inputs[2])
            link(mix.outputs[0],out.inputs[0])
        else:
            link(clip.outputs[0],bs.inputs['Alpha'])
    for nd in t.nodes:nd.select=False
    tex.select=True
    t.nodes.active=tex
    return mat


def piece(v,idx,counts,uv,mat,budget=None):
    # 原始 UV 按面角保存，减面仅施加于木质部分。
    ids,flat=np.unique(idx,return_inverse=True)
    m=bpy.data.meshes.new('局部网格')
    m.vertices.add(len(ids))
    m.vertices.foreach_set('co',np.asarray(v[ids],dtype='f').ravel())
    m.loops.add(len(idx))
    m.loops.foreach_set('vertex_index',flat.ravel().astype('i'))
    m.polygons.add(len(counts))
    m.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(counts[:-1])].astype('i'))
    m.update(calc_edges=True)
    m.uv_layers.new(name='UVMap',do_init=False).uv.foreach_set('vector',np.ascontiguousarray(uv,'f').ravel())
    m.materials.append(mat)
    o=bpy.data.objects.new('局部网格',m)
    bpy.context.collection.objects.link(o)
    if budget:
        m.polygons.foreach_set('use_smooth',np.ones(len(counts),dtype=bool))
        if len(m.loop_triangles)>budget:
            dec=o.modifiers.new('树干与枝条减面','DECIMATE')
            dec.ratio=budget/len(m.loop_triangles)
            bpy.context.view_layer.objects.active=o
            bpy.ops.object.modifier_apply(modifier=dec.name)
    return o


def merge(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs:ob.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1:bpy.ops.object.join()
    return obs[0]


def finish(obs,key,label,asset,source,dim,license='CC0 1.0',root=None):
    o=merge(obs)
    m=o.data
    v=read(m.vertices,'co',3,'f')
    # 只依树干基部而非偏冠包围盒定位，轻微埋根。
    low=v[:,2].min()
    if root is None:
        root=np.median(v[v[:,2]<low+np.ptp(v[:,2])*.019,:2],axis=0)
    v[:,:2]-=np.asarray(root)
    v[:,2]-=low
    v*=np.asarray(dim)/np.ptp(v,axis=0)
    v[:,2]-=.035 if dim[-1]<3 else .085
    m.vertices.foreach_set('co',v.ravel())
    m.name=PREFIX+key
    m['植物原型']=label
    m['来源编号']=asset
    m['来源页面']=source
    m['许可']=license
    m['公称高度_m']=dim[2]
    m['冠径_m']=max(dim[:2])
    m.update()
    if m.validate(clean_customdata=False):
        if m.validate(clean_customdata=False):raise RuntimeError(key)
    for ma in m.materials:
        for node in ma.node_tree.nodes:
            if node.type=='TEX_IMAGE':
                im=node.image
                if not im.packed_file:im.pack()
                im.filepath_raw='//植被贴图/'+im.name
    print('原型',m.name,tuple(np.round(v.min(axis=0),2)),tuple(np.round(v.max(axis=0),2)),
          len(m.loop_triangles),'tris',flush=True)
    bpy.data.libraries.write(str(D/(key+'.blend')),{m},fake_user=True,compress=True)


def components(m):
    a,b=read(m.edges,'vertices',2).T
    r=np.arange(len(m.vertices),dtype='i')
    for _ in range(64):
        x,y=r[a],r[b]
        if np.array_equal(x,y):break
        np.minimum.at(r,x,y)
        np.minimum.at(r,y,x)
        r=r[r]
    return r


def haven(key,spec):
    asset,suffix,label,dim,nsample,growth,wood,twig=spec
    with bpy.data.libraries.load(str(D/(asset+'_1k.blend')),link=False) as (a,b):
        b.objects=[asset+suffix]
    m=b.objects[0].data
    v,idx,s,mat=mesh_data(m)
    counts=read(m.polygons,'loop_total')
    uv=read(m.uv_layers[0].uv,'vector',2,'f')
    roots=components(m)
    rng=np.random.default_rng(24051)
    obs=[]
    for i,original in enumerate(m.materials):
        name=original.name[len(asset):]
        leaf=name=='_leaves'
        branch=name=='_branches'
        is_bush=asset.startswith('searsia')
        sel=mat==i
        if not sel.any():continue
        tag=name
        if is_bush or asset=='tree_small_02' and name=='_trunk':tag=''
        if asset=='tree_small_02' and branch:tag='_branch'
        base=asset+tag
        tint=(.83,1.08,.92) if leaf else (.89,.91,.92)
        if asset.startswith('island') and leaf:tint=(.66,1.,.9)
        if is_bush and leaf:tint=(.93,1.22,.86)
        ma=surface(label+' · '+('叶' if leaf else '枝' if branch else '干'),
                   base+'_diff_1k.jpg',leaf,base+'_alpha_1k.png' if leaf else None,tint=tint)
        if leaf or branch or is_bush:
            # 按连接岛筛选整片叶子与枝条，不随机删单独三角面。
            groups,inv,n=np.unique(roots[idx[s[sel]]],return_inverse=True,return_counts=True)
            if leaf:
                valid=n<10 if asset=='tree_small_02' else n>0
                subset=rng.choice(np.flatnonzero(valid),min(nsample,valid.sum()),replace=False)
                keep=np.zeros(len(n),bool)
                keep[subset]=True
                sel[sel]=keep[inv]
                # 在原叶片的局部中心放大补偿取样密度，不改变整冠的外形与生长走向。
                vi=np.unique(idx[np.repeat(sel,counts)])
                _,lab=np.unique(roots[vi],return_inverse=True)
                cent=np.zeros((len(subset),3))
                np.add.at(cent,lab,v[vi])
                cent/=np.bincount(lab)[:,None]
                v[vi]=cent[lab]+(v[vi]-cent[lab])*growth
            elif len(n)>400:
                lower=np.full_like(v,np.inf)
                upper=np.full_like(v,-np.inf)
                np.minimum.at(lower,roots,v)
                np.maximum.at(upper,roots,v)
                spans=np.linalg.norm(upper[groups]-lower[groups],axis=1)
                limit=min(len(n),420 if is_bush else 850)
                sel[sel]=np.isin(inv,np.argsort(spans)[-limit:])
        layer=read(m.uv_layers[1].uv,'vector',2,'f') if asset=='tree_small_02' and branch else uv
        which=np.repeat(sel,counts)
        obs.append(piece(v,idx[which],counts[sel],layer[which],ma,
                         None if leaf else twig if branch else wood))
    finish(obs,key,label,asset,'https://polyhaven.com/a/'+asset,dim,root=(0,0))


def ficus():
    # 源 GLB 使用旧版 SpecularGlossiness 和多套 UV。读原始坐标和材质指定的 UV0。
    f=(D/'ficus-microcarpa.glb').read_bytes()
    length=struct.unpack_from('<I',f,12)[0]
    j=json.loads(f[20:20+length])
    raw=f[28+length:]
    def buf(i):
        view=j['bufferViews'][i]
        start=view.get('byteOffset',0)
        return raw[start:start+view['byteLength']]
    def attr(i,dim):
        a=j['accessors'][i]
        dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        base=j['bufferViews'][a['bufferView']]
        step=np.dtype(dtype).itemsize
        return np.ndarray((a['count'],dim),dtype=dtype,buffer=buf(a['bufferView']),
                          offset=a.get('byteOffset',0),strides=(base.get('byteStride',dim*step),step))
    obs=[]
    for item in j['meshes']:
        p=item['primitives'][0]
        m=j['materials'][p['material']]
        spec=m['extensions']['KHR_materials_pbrSpecularGlossiness']['diffuseTexture']
        im=j['images'][j['textures'][spec['index']]['source']]
        name='ficus_'+str(spec['index'])+('.png' if im['mimeType']=='image/png' else '.jpg')
        (D/name).write_bytes(buf(im['bufferView']))
        leaf='Leaves' in m['name']
        ma=surface('细叶榕 · '+m['name'],name,leaf,True if m.get('alphaMode')=='MASK' else None,
                   m.get('alphaCutoff',.5),tint=(.91,1.03,.91) if leaf else (.85,.88,.86))
        v=attr(p['attributes']['POSITION'],3)
        idx=attr(p['indices'],1).astype('i').ravel()
        uv=attr(p['attributes']['TEXCOORD_0'],2)[idx].copy()
        uv[:,1]=1-uv[:,1]
        obs.append(piece(v,idx,np.full(len(idx)//3,3,'i'),uv,ma,
                         7500 if m['name']=='BanyanTreeBark' else None))
    credit=j['asset']['extras']
    finish(obs,'ficus','细叶榕 · 气根','Chinese Banyan (Ficus Microcarpa) · Valery.Li',
           credit['source'],(10.,9.65,11.2),'CC BY 4.0 · Valery.Li')


def fix_pine(mesh):
    for mat in mesh.materials:
        if not mat or not mat.name.startswith('pine_'):
            continue
        t=mat.node_tree
        leaf=mat.name.startswith('pine_needles')
        mat.diffuse_color=(.084,.190,.042,1) if leaf else (.175,.091,.038,1)
        tex=next(n for n in t.nodes if n.type=='TEX_IMAGE' and '_color' in n.image.name)
        if leaf and not mat.get('pine_transmission'):
            im=tex.image
            # Workbench uses image alpha, independently of the Cycles node tree.
            im.alpha_mode='STRAIGHT'
            bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
            out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
            link=t.links.new
            def new(typ,x,y):
                n=t.nodes.new('ShaderNode'+typ)
                n.location=(x,y)
                return n
            rgb=new('MixRGB',bs.location.x-265,bs.location.y+100)
            rgb.blend_type='MULTIPLY'
            rgb.inputs[0].default_value=1.
            rgb.inputs[2].default_value=(1.62,1.85,1.48,1.)
            link(tex.outputs['Color'],rgb.inputs[1])
            link(rgb.outputs[0],bs.inputs['Base Color'])
            # Cut out the complete front/back shader. Keep the glTF mask threshold.
            alpha=bs.inputs['Alpha'].links[0]
            clip=alpha.from_socket
            t.links.remove(alpha)
            bs.inputs['Alpha'].default_value=1
            x,y=bs.location
            back=new('BsdfTranslucent',x,y-760)
            thin=new('MixShader',x+355,y)
            thin.inputs[0].default_value=.36
            link(rgb.outputs[0],back.inputs['Color'])
            link(bs.outputs[0],thin.inputs[1])
            link(back.outputs[0],thin.inputs[2])
            clear=new('BsdfTransparent',x+355,y-240)
            cut=new('MixShader',x+640,y)
            link(clip,cut.inputs[0])
            link(clear.outputs[0],cut.inputs[1])
            link(thin.outputs[0],cut.inputs[2])
            out.location=(x+915,y)
            link(cut.outputs[0],out.inputs[0])
            mat['pine_transmission']=True
        for n in t.nodes:
            n.select=n==tex
        t.nodes.active=tex


def other(key):
    if key=='pine':
        bpy.ops.import_scene.gltf(filepath=str(D/'scots-pine-lod1.ready.glb'),import_pack_images=True)
        obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
        for o in obs:
            fix_pine(o.data)
            o.data.transform(o.matrix_world)
            o.parent=None
            o.matrix_world=Matrix.Identity(4)
        finish(obs,key,'松树 · 疏层冠','Scots Pine','https://tevy.dev/models/scots-pine',(4.85,4.74,9.15))
    elif key.startswith('palm'):
        bpy.ops.import_scene.gltf(filepath=str(D/'palm.glb'),import_pack_images=True)
        root=bpy.data.objects['palm_'+key[5:]]
        obs=list(root.children)
        for o in obs:
            o.data.transform(o.matrix_world)
            o.parent=None
            o.matrix_world=Matrix.Identity(4)
            if not o.users_collection or o.name not in bpy.context.scene.objects:
                bpy.context.collection.objects.link(o)
        dims=(5.35,5.2,12.3) if key=='palm_tall' else (5.25,5.4,9.5)
        finish(obs,key,'蒲葵形 · 华盛顿棕','Washingtonia robusta — Miami Fan Palm Trio',
               'https://willitblender.dev/assets/01445efe-5024-4977-974b-4f04e582e1f6',dims)


# 公称尺寸来自校园图中的相对比例，非原物种的植物学标尺。
PH={
    'avenue':('tree_small_02','_LOD1','行道树 · 浓荫',(7.35,7.65,9.25),21000,2.84,3100,6600),
    'street':('tree_small_02','_LOD1','行道树 · 细枝卵形冠',(7.2,7.65,10.),5400,3.44,2900,4100),
    'island':('island_tree_01','_LOD1','滨水乔木 · 斜干',(8.2,8.6,9.3),2650,3.69,2900,3900),
    'broad':('island_tree_02','_LOD1','滨水乔木 · 展冠',(8.8,8.45,7.7),2300,3.56,2700,3600),
    'jacaranda':('jacaranda_tree','_LOD1','蓝花楹 · 绿叶期',(11.9,10.6,11.2),1440,3.9,3000,6100),
    'shrub_a':('searsia_burchellii','_small_LOD2','常绿灌丛 · 阔形',(1.89,2.1,1.38),2240,2.03,1120,0),
    'shrub_b':('searsia_lucida','_e_LOD2','常绿灌丛 · 立形',(1.72,1.54,1.42),1820,1.88,1180,0)
}

if __name__=='__main__':
    keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for key in keys or [*PH,'ficus','pine','palm_tall','palm_medium']:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if key in PH:haven(key,PH[key])
        elif key=='ficus':ficus()
        else:other(key)
