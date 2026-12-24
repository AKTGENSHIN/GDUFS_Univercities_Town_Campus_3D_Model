import { chromium } from 'playwright-core';
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import { createWalk } from '../public/walk.js';
import { places,spawn } from '../public/places.js';
import { decodeMesh } from '../public/geometry.js';

const url=process.argv[2]||'http://127.0.0.1:8787/';
const external=url.startsWith('https:');
const base=external?'remote':'local';
await fs.mkdir('.work',{recursive:true});
const walk=createWalk((await fs.readFile('public/data/walk.bin')).buffer);
for(const [i,[name,x,y]] of places.entries()){
  const p=spawn(walk,i);
  assert.equal(p.x,x,name);assert.equal(p.y,y,name);
  assert(Number.isFinite(p.feet),name);
}
const route=[[128.936,333.336],[121.01,327.369],[122.731,314.195],[129.948,303.794],[124.571,296.304],[114.997,289.784],[104.804,291.336],[96.44,285.038],[34.321,238.347],[8.007,231.967],[-16.806,223.625],[-81.971,174.578],[-91.126,171.127],[-99.064,167.905],[-100.75,166.636]];
const xy=([x,y])=>[(x-800)*.552253,(1600-y)*.54912];
const bridges=[[[822,1414],[928,1337]],[[918,1550],[1022,1472]],[[1024,1682],[1129,1603]]].map(seg=>seg.map(xy));
function traverse(points){
  let [x,y]=points[0],z=walk.height(x,y);
  for(const [a,b] of points.slice(1)){
    const n=Math.ceil(Math.hypot(a-x,b-y)*10),dx=(a-x)/n,dy=(b-y)/n;
    for(let i=0;i<n;i++){
      [x,y]=walk.move(x,y,dx,dy,z);
      z=walk.height(x,y,z);
      assert.notEqual(z,null);
    }
    assert(Math.hypot(a-x,b-y)<.002);
  }
}
for(const path of [route,...bridges]){traverse(path);traverse([...path].reverse())}
const meta=JSON.parse(await fs.readFile('public/data/campus.json'));
for(const item of [...meta.models,...meta.tiles]){
  const data=await fs.readFile('public/data/'+item.file+'.bin');
  const mesh=decodeMesh(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength));
  mesh.computeBoundingBox();
  assert.equal(mesh.index.count,3*item.tri);
  const bounds=[...mesh.boundingBox.min,...mesh.boundingBox.max];
  assert(bounds.every((c,i)=>Math.abs(c-item.box[i])<.001),item.file);
  mesh.dispose();
}
const browser=await chromium.launch({channel:'chrome',headless:true});
const errors=[];
async function open(options){
  const page=await browser.newPage(options);
  page.on('pageerror',err=>{errors.push(err.message);console.error(err.message)});
  page.on('console',m=>{if(m.type()==='error'||m.type()==='warning')console.log(m.text().slice(0,300))});
  page.on('response',r=>{if(r.status()>=400)errors.push([r.url(),r.status()])});
  page.on('requestfailed',r=>console.log('requestfailed',r.url(),r.failure()));
  const start=Date.now();
  await page.goto(url,{waitUntil:'domcontentloaded',timeout:60000});
  await page.waitForSelector('#loading.done',{state:'attached',timeout:100000});
  console.log(base,options.viewport,'ready after',Date.now()-start,'ms');
  await page.waitForTimeout(external?5000:1500);
  console.log('downloaded',await page.evaluate(()=>Math.round(performance.getEntriesByType('resource').reduce((v,r)=>v+r.transferSize,0)/1024)),'KiB');
  return page;
}
try{
  const p=await open({viewport:{width:1440,height:900}});
  const shot=name=>p.screenshot({path:'.work/'+base+'-'+name+'.png'});
  const marker=()=>p.locator('#me').getAttribute('style');
  await shot('home');
  const start=await marker();
  await p.keyboard.down('w');
  await p.waitForTimeout(780);
  await p.keyboard.up('w');
  assert.notEqual(await marker(),start,'W moves the map marker');
  await p.mouse.move(760,320);await p.mouse.down();
  await p.mouse.move(907,392,{steps:7});await p.mouse.up();
  await shot('move');
  await p.keyboard.press('m');
  await p.waitForSelector('#map[open]');
  await shot('map');
  await p.locator('#stops button').nth(5).click();
  await p.waitForFunction(()=>document.querySelector('#placeName').textContent==='语心湖石桥',null,{timeout:50000});
  await p.waitForTimeout(1200);
  await shot('lake');
  await p.keyboard.press('h');
  assert.equal(await p.locator('#hud').isVisible(),false);
  await p.keyboard.press('h');
  await p.locator('#helpBtn').click();await p.waitForSelector('#help[open]');
  await p.keyboard.press('Escape');
  await p.waitForSelector('#help',{state:'hidden'});
  await p.mouse.click(780,400);await p.waitForTimeout(250);
  console.log('pointer lock',await p.evaluate(()=>!!document.pointerLockElement));
  await p.evaluate(()=>document.exitPointerLock());
  await p.waitForTimeout(150);
  if(!external){
    await p.locator('#fullscreen').click();
    await p.waitForTimeout(320);
    console.log('fullscreen',await p.evaluate(()=>!!document.fullscreenElement));
    await p.locator('#fullscreen').click();
    for(const [i,[name]] of places.entries()){
      await p.locator('#openMap').click();
      await p.locator('#stops button').nth(i).click();
      await p.waitForFunction(n=>document.querySelector('#placeName').textContent===n,name);
      await p.waitForTimeout(800);
      await shot('place'+i);
    }
  }
  await p.close();
  if(!external){
    const phone=await open({viewport:{width:390,height:844},hasTouch:true,isMobile:true,deviceScaleFactor:1});
    await phone.screenshot({path:'.work/phone.png'});
    const client=await phone.context().newCDPSession(phone);
    const touch=(type,touchPoints)=>client.send('Input.dispatchTouchEvent',{type,touchPoints});
    let before=await phone.locator('#me').getAttribute('style');
    const {x,y,width,height}=await phone.locator('#stick').boundingBox();
    const cx=x+width/2,cy=y+height/2;
    await touch('touchStart',[{x:cx,y:cy,id:1},{x:280,y:370,id:2}]);
    await touch('touchMove',[{x:cx,y:cy-30,id:1},{x:340,y:350,id:2}]);
    await phone.waitForTimeout(720);
    await touch('touchEnd',[]);
    assert.notEqual(await phone.locator('#me').getAttribute('style'),before);
    await phone.locator('#openMap').tap();
    await phone.waitForSelector('#map[open]');
    await phone.screenshot({path:'.work/phone-map.png'});
    await phone.locator('#stops button').nth(2).tap();
    await phone.waitForFunction(()=>document.querySelector('#placeName').textContent==='图书馆');
    await phone.waitForTimeout(750);
    await phone.screenshot({path:'.work/phone-library.png'});
    await phone.setViewportSize({width:844,height:390});
    await phone.waitForTimeout(450);
    await phone.screenshot({path:'.work/phone-wide.png'});
    await phone.locator('#openMap').tap();
    await phone.waitForSelector('#map[open]');
    await phone.screenshot({path:'.work/phone-wide-map.png'});
    await phone.close();
  }
  assert.deepEqual(errors,[]);
  console.log('PASS geometry, route, bridges, interaction and HTTP resources');
}finally{await browser.close()}
