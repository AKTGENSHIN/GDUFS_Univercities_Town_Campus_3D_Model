import { chromium } from 'playwright-core';
import { spawn } from 'node:child_process';
import sharp from 'sharp';

const port=18784;
const server=spawn(process.execPath,['server.mjs','--port',String(port)],{windowsHide:true});
const browser=await chromium.launch({channel:'chrome',headless:true});
try{
  const page=await browser.newPage();
  page.on('pageerror',console.error);
  page.on('console',m=>console.log(m.text()));
  await page.route('**/bake',route=>route.fulfill({contentType:'text/html',body:'<!doctype html><title>本地烘焙</title>'}));
  if(server.exitCode!==null)throw Error('构建端口不可用');
  await page.goto('http://127.0.0.1:'+port+'/bake');
  const result=await page.evaluate(async()=>{
    const T=await import('/vendor/three.module.min.js');
    const {loadMesh,fetchAsset,arrayMap,sizeOfTree}=await import('/geometry.js');
    const meta=await (await fetchAsset('campus.json')).json();
    const gl=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
    const scene=new T.Scene();
    const trees=meta.models.filter(o=>o.tree);
    const tex=await arrayMap('leaves',6,meta.textures.length);
    const leaf=new T.ShaderMaterial({
      side:T.DoubleSide,uniforms:{atlas:{value:tex}},
      vertexShader:'attribute vec4 paint; varying vec4 p; varying vec3 w; varying vec2 v; void main(){v=uv; p=paint; w=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:[
        'precision highp sampler2DArray; uniform sampler2DArray atlas; varying vec4 p; varying vec3 w; varying vec2 v;',
        'void main(){float id=floor(p.a*255.+.5)-16.; vec4 a=vec4(1.); if(id>=0.)a=texture(atlas,vec3(v,id));if(a.a<.32)discard;',
        'vec3 n=normalize(cross(dFdx(w),dFdy(w)));float f=.66+.39*abs(dot(n,normalize(vec3(.55,.78,.45))));',
        'gl_FragColor=vec4(a.rgb*p.rgb*f*(.77+.32*smoothstep(0.,7.,w.y)),1.);}'
      ].join('\n')
    });
    // Orthographic cutouts of the V1.0 mesh. The runtime keeps full geometry close by.
    gl.setSize(4*384,4*384);
    gl.autoClear=false;
    gl.setClearColor(0x000000,0);
    gl.clear();
    for(const [i,t] of trees.entries()){
      const g=await loadMesh(t);
      const s=sizeOfTree(t.box)/2, h=(t.box[1]+t.box[4])/2;
      const cam=new T.OrthographicCamera(-s,s,s,-s,.1,60);
      cam.position.set(0,h,25);
      scene.clear();
      scene.add(new T.Mesh(g,leaf));
      gl.setViewport((i%4)*384,(3-Math.floor(i/4))*384,384,384);
      gl.render(scene,cam);
      g.dispose();
    }
    const forest=gl.domElement.toDataURL();
    gl.setSize(1800,3600);
    gl.setViewport(0,0,1800,3600);
    gl.setClearColor(0xe4ece2,1);
    gl.clear();
    const mapCam=new T.OrthographicCamera(-450,450,900,-900,.1,300);
    mapCam.up.set(0,0,-1);
    mapCam.position.set(50,180,-20);
    mapCam.lookAt(50,0,-20);
    const paper=new T.ShaderMaterial({
      side:T.DoubleSide,
      vertexShader:'attribute vec4 paint;varying vec4 p; varying float h; void main(){h=position.y;p=paint;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:[
        'varying vec4 p; varying float h;void main(){int t=int(p.a*255.+.5);vec3 c=vec3(.89,.92,.84);',
        'if(t==2)c=vec3(.98,.98,.94);else if(t==3||t==8)c=vec3(.74,.84,.68);else if(t==5)c=vec3(.44,.75,.78);',
        'else if(h>3.)c=mix(vec3(.79,.75,.67),vec3(.60,.64,.6),clamp(h/50.,0.,1.));',
        'else if(p.r>p.g*1.35)c=vec3(.88,.7,.56);else if(p.g>p.r*1.2)c=vec3(.63,.79,.62);',
        'else if(h>-.04)c=vec3(.956,.935,.88);gl_FragColor=vec4(c,1.);}'
      ].join('\n')
    });
    for(const item of meta.tiles.filter(t=>!t.fine)){
      const g=await loadMesh(item);
      scene.clear();scene.add(new T.Mesh(g,paper));
      gl.render(scene,mapCam);
      g.dispose();
    }
    const map=document.createElement('canvas');map.width=1800;map.height=3600;
    const ctx=map.getContext('2d');ctx.drawImage(gl.domElement,0,0);
    for(const t of trees){
      if(t.box[4]<4)continue;
      for(const a of t.instances){
        ctx.beginPath();
        ctx.arc((a[3]+400)*2,(a[11]+920)*2,Math.max(1.6,a[5]*5),0,Math.PI*2);
        ctx.fillStyle='rgba(105,155,110,.55)';ctx.fill();
      }
    }
    return {forest,map:map.toDataURL()};
  });
  for(const [f,data] of Object.entries(result)){
    await sharp(Buffer.from(data.split(',')[1],'base64')).webp({quality:90,alphaQuality:93}).toFile('public/data/'+f+'.webp');
    if(f==='map')await sharp('public/data/map.webp').resize(405).png().toFile('.work/map.png');
  }
  await page.setViewportSize({width:1200,height:750});
  await page.evaluate(async()=>{
    const {campus}=await import('/campus.js');
    const {spawn}=await import('/places.js');
    document.body.style.margin='0';
    const canvas=document.createElement('canvas');
    canvas.style.cssText='width:100vw;height:100vh;display:block';
    document.body.replaceChildren(canvas);
    const scene=await campus(canvas,()=>{});
    const origin=spawn(scene.walk,0);
    await scene.prepare(origin.x,origin.y);
    for(let i=0;i<20;i++){
      scene.render(origin,true);
      await new Promise(resolve=>setTimeout(resolve,55));
    }
  });
  await sharp(await page.screenshot()).webp({quality:78}).toFile('public/data/cover.webp');
}finally{
  await browser.close();
  server.kill();
}
