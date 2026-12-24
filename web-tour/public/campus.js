import * as T from './vendor/three.module.min.js';
import { arrayMap, decodeMesh, fetchAsset, loadMesh, sizeOfTree } from './geometry.js';
import { lighting, makeDistantTrees } from './light.js';
import { createWalk } from './walk.js';

const nextFrame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
const bytes=async name=>(await fetchAsset(name)).arrayBuffer();
const boxDistance=(b,x,z)=>Math.hypot(Math.max(b[0]-x,x-b[3],0),Math.max(b[2]-z,z-b[5],0));

export async function campus(canvas,progress){
  const small=matchMedia('(pointer:coarse)').matches || innerWidth<700;
  const renderer=new T.WebGLRenderer({canvas,alpha:false,antialias:true,powerPreference:'high-performance'});
  const scene=new T.Scene();
  const camera=new T.PerspectiveCamera(63,1,.105,555);
  camera.rotation.order='YXZ';
  function resize(){
    const aspect=innerWidth/innerHeight;
    camera.aspect=aspect;
    const portraitFov=2*Math.atan(.56/aspect)*180/Math.PI;
    camera.fov=Math.min(106,Math.max(62,portraitFov));
    camera.updateProjectionMatrix();
    const max=small?1.35e6:2.65e6;
    renderer.setPixelRatio(Math.min(devicePixelRatio,small?1.65:1.5,Math.sqrt(max/(innerWidth*innerHeight))));
    renderer.setSize(innerWidth,innerHeight,false);
  }
  resize();
  window.addEventListener('resize',resize);
  let value=3;
  function stage(p,cost){return p.then(data=>{progress(value+=cost);return data})}
  const [meta,map,common,leaves,paving,forest]=await Promise.all([
    stage(fetchAsset('campus.json').then(r=>r.json()),7),
    stage(bytes('walk.bin'),10),stage(bytes('common.bin'),23),
    stage(arrayMap('leaves',6,27),12),stage(arrayMap('paving',3,6),5),
    stage(new T.TextureLoader().loadAsync('./data/forest.webp'),5)
  ]);
  const walk=createWalk(map);
  const sun=lighting({leaves,paving},meta,small);
  const sprites=makeDistantTrees(forest,sun.uniforms);
  scene.add(sun.sky,sprites);
  const blocks=meta.tiles;
  const props=meta.models;
  const plants=props.filter(p=>p.tree);
  const shared=[...blocks.filter(t=>!t.fine),...props.filter(t=>!t.tree)];
  const view=new DataView(common);
  let cursor=0;
  for(const [i,item] of shared.entries()){
    const n=view.getUint32(cursor,true);
    cursor+=4;
    attach(item,decodeMesh(common.slice(cursor,cursor+n)));
    cursor+=n;
    if(i%25===0){progress(65+12*i/shared.length);await nextFrame()}
  }
  if(cursor!==common.byteLength)throw Error('模型清单与数据版本不一致');
  for(const p of props){
    p.matrices=p.instances.map(a=>new T.Matrix4().set(...a,0,0,0,1));
    p.layer=plants.indexOf(p);
    p.size=sizeOfTree(p.box);
  }
  function attach(t,g){
    const o=t.instances?new T.InstancedMesh(g,sun.surface,t.instances.length):new T.Mesh(g,sun.surface);
    if(t.instances){o.frustumCulled=false;o.count=0}
    o.visible=false;
    scene.add(o);
    t.mesh=o;
  }
  let refresh=true,shadowDirty=true,alive=true;
  const last=new T.Vector3(Infinity,0,0);
  const lightPos=last.clone();
  const treeRange=t=>t.size<5?(small?10:15):(small?22:36);
  const fineRange=small?82:118;
  function nearby(x,z){
    const needed=[];
    for(const t of blocks)if(t.fine){
      t.d=boxDistance(t.box,x,z);
      if(t.d<fineRange&&!t.mesh)needed.push(t);
    }
    for(const t of plants){
      t.d=Infinity;
      for(const a of t.instances)t.d=Math.min(t.d,Math.hypot(a[3]-x,a[11]-z));
      if(t.d<treeRange(t)+7&&!t.mesh)needed.push(t);
    }
    return needed.sort((a,b)=>a.d-b.d);
  }
  function stream(t){
    if(t.pending)return t.pending;
    t.pending=loadMesh(t).then(g=>{
      attach(t,g);
      refresh=shadowDirty=true;
    }).finally(()=>{t.pending=null});
    return t.pending;
  }
  async function prepare(x,y,progress){
    const tasks=nearby(x,-y).filter(t=>!t.tree&&t.d<65);
    let done=0;
    await Promise.all(tasks.map(async item=>{
      await stream(item);
      progress?.(78+19*(++done/tasks.length));
    }));
    refresh=shadowDirty=true;
  }

  function update(x,z){
    const needed=nearby(x,z);
    const pending=plants.concat(blocks).filter(t=>t.pending).length;
    const waiting=needed.filter(t=>!t.pending&&(!t.retry||t.retry<Date.now()));
    for(const t of waiting.slice(0,Math.max(0,4-pending))){
      stream(t).catch(e=>{
        console.warn('局部细节加载失败，将重试',t.file,e);
        t.retry=Date.now()+5000;
        setTimeout(()=>{refresh=true},5100);
      });
    }
    for(const t of blocks){
      if(!t.mesh)continue;
      const d=boxDistance(t.box,x,z);
      if(t.fine&&d>fineRange+95){
        scene.remove(t.mesh);
        t.mesh.geometry.dispose();
        t.mesh=null;
      }else t.mesh.visible=d<(t.fine?fineRange:405);
    }
    let count=0;
    const {rootScale,cell}=sprites.geometry.attributes;
    for(const t of props){
      const range=t.tree?treeRange(t):t.size<3?85:155;
      let used=0;
      for(const [i,a] of t.instances.entries()){
        const sq=(a[3]-x)**2+(a[11]-z)**2;
        if(t.mesh&&sq<range*range){
          t.mesh.setMatrixAt(used++,t.matrices[i]);
        }else if(t.tree&&sq<(t.size<5?115:375)**2){
          rootScale.setXYZW(count,a[3],a[7]+(t.box[1]+t.box[4])*.5*a[5],a[11],Math.hypot(a[0],a[8])*t.size);
          cell.setXY(count++,t.layer,t.size*a[5]);
        }
      }
      if(t.mesh){
        t.mesh.count=used;
        t.mesh.visible=used>0;
        if(used)t.mesh.instanceMatrix.needsUpdate=true;
      }
    }
    sprites.geometry.instanceCount=count;
    rootScale.needsUpdate=cell.needsUpdate=true;
    last.set(x,0,z);
    refresh=false;
  }
  let lastBake=0, lastDraw=0;
  function render(player,force=false){
    const {x,y,eye,yaw,pitch}=player;
    const now=performance.now();
    if(!alive)return;
    if(!force&&!refresh&&!shadowDirty&&now-lastDraw<600)return;
    camera.position.set(x,eye,-y);
    camera.rotation.set(pitch,-yaw,0);
    if(refresh||(x-last.x)**2+(-y-last.z)**2>4)update(x,-y);
    if((shadowDirty&&now-lastBake>280)||lightPos.distanceToSquared(camera.position)>19*19){
      lightPos.copy(camera.position);
      sprites.visible=sun.sky.visible=false;
      sun.bake(renderer,scene,lightPos);
      sprites.visible=sun.sky.visible=true;
      lastBake=now;
      shadowDirty=false;
    }
    renderer.render(scene,camera);
    lastDraw=now;
  }
  canvas.addEventListener('webglcontextlost',()=>{alive=false});
  return {walk,prepare,render};
}
