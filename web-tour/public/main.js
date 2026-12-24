import { campus } from './campus.js';
import { places, spawn } from './places.js';

const $=selector=>document.querySelector(selector);
const world=$('#world'), map=$('#map'), help=$('#help'),stick=$('#stick');
const pad=i=>String(i+1).padStart(2,'0');
const rad=Math.PI/180;
let player,scene,index=0,busy=true,dirty=true,timer,lastTime=performance.now();
let look=null,joystick=null,joyX=0,joyY=0;
const keys=new Set();
const active=()=>!busy&&!map.open&&!help.open;
const isLocked=()=>document.pointerLockElement===world;
function notify(text,time=2300){
  clearTimeout(timer);
  $('#message').textContent=text;
  $('#message').classList.toggle('on',!!text);
  timer=setTimeout(()=>$('#message').classList.remove('on'),time);
}
function progress(p){
  $('#meter i').style.width=p+'%';
  $('#status').textContent=(p>77?'准备步行路线':'加载校园场景')+'  '+Math.round(p)+'%';
}
function failed(err){
  console.error(err);
  busy=true;
  $('#loading').classList.remove('done');
  $('#status').textContent='无法载入校园。请检查网络，并确认浏览器已启用 WebGL 2。';
  $('#retry').hidden=false;
}
$('#retry').onclick=()=>location.reload();
world.addEventListener('webglcontextlost',()=>failed(Error('WebGL 上下文丢失')));
function clearControls(){
  keys.clear();
  look=null;
  releaseStick();
}
function releaseMouse(){
  if(isLocked())document.exitPointerLock();
  clearControls();
}
function modal(el){
  if(busy)return;
  releaseMouse();
  if(el.open){el.close();return}
  map.close();help.close();
  el.showModal();
}
for(const d of [map,help]){
  d.querySelector('.dismiss').onclick=()=>d.close();
  d.addEventListener('click',e=>{if(e.target===d)d.close()});
}
$('#helpBtn').onclick=()=>modal(help);
$('#mini').onclick=$('#openMap').onclick=()=>modal(map);
$('#show').onclick=$('#hide').onclick=()=>document.body.classList.toggle('clean');
async function fullscreen(){
  try{
    if(document.fullscreenElement)await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  }catch{notify('浏览器未允许全屏，可使用浏览器的全屏功能')}
}
if(!document.fullscreenEnabled)$('#fullscreen').hidden=true;
$('#fullscreen').onclick=fullscreen;
document.addEventListener('fullscreenchange',()=>{
  $('#fullscreen use').setAttribute('href',document.fullscreenElement?'#shrink':'#expand');
});
const position=(el,x,y)=>{
  el.style.left=(x+400)/9+'%';el.style.top=(920-y)/18+'%';
};
const plan=$('#plan'), stops=$('#stops');
for(const [i,[name,x,y]] of places.entries()){
  const btn=document.createElement('button'),pin=document.createElement('button');
  btn.innerHTML='<b>'+pad(i)+'</b>'+name+'<svg><use href="#next"/></svg>';
  pin.textContent=pad(i);
  pin.title=name;pin.setAttribute('aria-label',name);
  position(pin,x,y);
  btn.onclick=pin.onclick=e=>{e.stopPropagation();jump(i)};
  plan.append(pin);stops.append(btn);
}
// Keep nearby stops tappable at any screen size, with a short line back to the site.
new ResizeObserver(()=>{
  const {clientWidth:w,clientHeight:h}=plan;
  if(!w||!h)return;
  const points=[...plan.querySelectorAll('button')].map((btn,i)=>{
    const [,x,y]=places[i];
    const a=(x+400)*w/900,b=(920-y)*h/1800;
    return {btn,a,b,x:a,y:b};
  });
  const size=points[0].btn.offsetWidth+4;
  for(let pass=0;pass<16;pass++){
    points.forEach((p,i)=>{
      for(let j=0;j<i;j++){
        const q=points[j],dx=p.x-q.x,dy=p.y-q.y;
        const d=Math.max(.001,Math.hypot(dx,dy));
        if(d>=size)continue;
        const s=(size-d)*.5/d;
        p.x+=dx*s;p.y+=dy*s;q.x-=dx*s;q.y-=dy*s;
      }
    });
  }
  for(const p of points){
    p.btn.style.left=p.x+'px';
    p.btn.style.top=p.y+'px';
    p.btn.style.setProperty('--arm',Math.hypot(p.a-p.x,p.b-p.y)+'px');
    p.btn.style.setProperty('--angle',Math.atan2(p.b-p.y,p.a-p.x)+'rad');
  }
}).observe(plan);
plan.onclick=e=>{
  if(busy||!player)return;
  const rect=plan.getBoundingClientRect();
  const x=(e.clientX-rect.left)/rect.width*900-400;
  const y=920-(e.clientY-rect.top)/rect.height*1800;
  const [a,b]=scene.walk.nearest(x,y);
  if(Math.hypot(a-x,b-y)>22){notify('请选靠近校道的位置');map.close();return}
  const feet=scene.walk.height(a,b);
  jump(nearest(a,b),{x:a,y:b,feet,eye:feet+1.66,yaw:player.yaw,pitch:0});
};
function nearest(x,y){
  let best=Infinity,idx=0;
  for(const [i,[,a,b]] of places.entries()){
    const d=(x-a)**2+(y-b)**2;
    if(d<best){idx=i;best=d}
  }
  return idx;
}
function setLocation(i){
  index=i;
  $('#placeName').textContent=places[i][0];
  $('#counter').textContent=pad(i)+' / '+places.length;
  [stops,plan].forEach(parent=>parent.querySelectorAll('button').forEach((btn,j)=>btn.classList.toggle('active',j===i)));
}
async function jump(i,destination){
  if(busy)return;
  busy=true;
  releaseMouse();
  map.close();help.close();
  const place=(i+places.length)%places.length;
  const p=destination||spawn(scene.walk,place);
  notify('正在前往 '+places[place][0]+(destination?'附近':''),30000);
  try{
    await scene.prepare(p.x,p.y);
    player=p;setLocation(place);
    dirty=true;
    notify('');
  }catch(err){
    console.error(err);notify('地点加载失败，请稍后重试');
  }finally{busy=false}
}
$('#previous').onclick=()=>jump(index-1);
$('#nextStop').onclick=()=>jump(index+1);
$('#reset').onclick=()=>jump(index);

const travel=['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowLeft','ArrowDown','ArrowRight','ShiftLeft','ShiftRight'];
window.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey||e.ctrlKey||busy)return;
  if(e.code==='KeyM'&&!help.open&&!e.repeat){modal(map);return}
  if(!active())return;
  if(travel.includes(e.code)){e.preventDefault();keys.add(e.code);return}
  if(e.repeat)return;
  if(e.code==='KeyR')jump(index);
  if(e.code==='KeyQ')jump(index-1);
  if(e.code==='KeyE')jump(index+1);
  if(e.code==='KeyH')$('#hide').click();
  if(e.code==='KeyF')fullscreen();
  if(e.code==='Slash')modal(help);
});
window.addEventListener('keyup',e=>keys.delete(e.code));
window.addEventListener('blur',clearControls);
document.addEventListener('visibilitychange',clearControls);
window.addEventListener('resize',()=>{dirty=true});
function turn(dx,dy,rate){
  player.yaw+=dx*rate;
  player.pitch=Math.max(-1.44,Math.min(1.44,player.pitch-dy*rate));
  dirty=true;
}
world.addEventListener('pointerdown',e=>{
  if(!active()||look||e.button!==0||isLocked())return;
  world.setPointerCapture(e.pointerId);
  look={id:e.pointerId,x:e.clientX,y:e.clientY,travel:0};
});
world.addEventListener('pointermove',e=>{
  if(!active()||isLocked()||look?.id!==e.pointerId)return;
  const dx=e.clientX-look.x,dy=e.clientY-look.y;
  look.x=e.clientX;look.y=e.clientY;look.travel+=Math.abs(dx)+Math.abs(dy);
  turn(dx,dy,e.pointerType==='mouse'?.0038:.005);
});
world.addEventListener('pointerup',async e=>{
  if(!active()||look?.id!==e.pointerId)return;
  const click=look.travel<4&&e.pointerType==='mouse';
  look=null;
  if(click&&world.requestPointerLock){
    try{await world.requestPointerLock()}catch{notify('按住鼠标拖动即可环视')}
  }
});
world.addEventListener('lostpointercapture',e=>{if(look?.id===e.pointerId)look=null});
document.addEventListener('pointerlockchange',()=>{
  clearControls();
  document.body.classList.toggle('locked',isLocked());
  $('#mouseHint').textContent=isLocked()?'Esc 释放':'拖动环视';
  if(isLocked())notify('按 Esc 释放鼠标');
});
document.addEventListener('mousemove',e=>{
  if(isLocked()&&active())turn(e.movementX,e.movementY,.0022);
});
function releaseStick(){
  joystick=null;joyX=joyY=0;$('#stick span').style.transform='';
}
function updateStick(e){
  if(joystick!==e.pointerId)return;
  const r=stick.getBoundingClientRect(),x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2;
  const radius=r.width*.34,divisor=Math.max(radius,Math.hypot(x,y));
  joyX=x/divisor;joyY=-y/divisor;
  $('#stick span').style.transform='translate('+joyX*radius+'px,'+-joyY*radius+'px)';
}
stick.onpointerdown=e=>{
  if(!active()||joystick!==null)return;
  joystick=e.pointerId;
  stick.setPointerCapture(joystick);
  updateStick(e);
};
stick.onpointermove=updateStick;
stick.onpointerup=stick.onpointercancel=stick.onlostpointercapture=e=>{if(e.pointerId===joystick)releaseStick()};
function step(dt){
  const has=(a,b)=>+(keys.has(a)||keys.has(b));
  const f=has('KeyW','ArrowUp')-has('KeyS','ArrowDown')+joyY;
  const r=has('KeyD','ArrowRight')-has('KeyA','ArrowLeft')+joyX;
  const norm=Math.hypot(f,r);
  if(norm<.06)return;
  const speed=has('ShiftLeft','ShiftRight')||Math.hypot(joyX,joyY)>.94?6.5:3.1;
  const s=Math.sin(player.yaw),c=Math.cos(player.yaw),d=dt*speed/Math.max(1,norm);
  const [x,y]=scene.walk.move(player.x,player.y,(s*f+c*r)*d,(c*f-s*r)*d,player.feet);
  const feet=scene.walk.height(x,y,player.feet);
  if(feet===null)return;
  Object.assign(player,{x,y,feet,eye:feet+1.66});
  dirty=true;
}

const img=$('#plan img'),radar=$('#radar').getContext('2d'),compass=$('#scale').getContext('2d');
compass.canvas.width=540;compass.canvas.height=90;
img.onload=()=>{dirty=true};
let lastHud=-Infinity;
function updateHud(){
  const {x,y,yaw}=player;
  const closest=nearest(x,y),[,a,b]=places[closest];
  const d=Math.hypot(a-x,b-y);
  if(closest!==index)setLocation(closest);
  $('#near').textContent=d>24?'最近地点':'当前位置';
  position($('#me'),x,y);
  $('#me').classList.toggle('at-stop',d<20);
  radar.fillStyle='#e2ead8';radar.fillRect(0,0,360,360);
  if(img.complete&&img.naturalWidth){
    radar.drawImage(img,2*(x+400)-152,2*(920-y)-152,304,304,0,0,360,360);
  }
  radar.save();radar.translate(180,180);radar.rotate(yaw);
  const cone=radar.createRadialGradient(0,0,12,0,0,147);
  cone.addColorStop(0,'#007f8bbb');cone.addColorStop(1,'#007f8b00');
  radar.beginPath();radar.moveTo(0,0);radar.arc(0,0,147,-2.20,-.94);radar.fillStyle=cone;radar.fill();
  radar.beginPath();radar.moveTo(0,-30);radar.lineTo(21,23);radar.lineTo(0,15);radar.lineTo(-21,23);
  radar.closePath();radar.lineWidth=5;radar.lineJoin='round';radar.strokeStyle='white';radar.stroke();radar.fillStyle='#08605f';radar.fill();
  radar.restore();
  const angle=yaw/rad,center=Math.round(angle/5);
  compass.clearRect(0,0,540,90);compass.textAlign='center';
  for(let i=center-15;i<=center+15;i++){
    const px=270+(i*5-angle)*4;
    const strong=i%9===0;
    compass.fillStyle=strong?'white':'#ffffffa8';
    compass.fillRect(px,57,strong?3:2,strong?17:(i%3===0?12:7));
    if(strong){
      compass.font='bold 25px Arial';
      compass.fillText(['N','NE','E','SE','S','SW','W','NW'][((i/9)%8+8)%8],px,43);
    }else if(i%3===0){
      compass.font='19px Arial';
      compass.fillText((i*5%360+360)%360,px,43);
    }
  }
}
function frame(t){
  const dt=Math.max(0,Math.min((t-lastTime)/1000,.09));
  lastTime=t;
  // Don't evict the destination's newly streamed blocks using the previous position.
  if(busy){requestAnimationFrame(frame);return}
  if(active())step(dt);
  if(dirty||t-lastHud>350){updateHud();lastHud=t}
  scene.render(player,dirty);dirty=false;
  requestAnimationFrame(frame);
}
async function start(){
  scene=await campus(world,progress);
  player=spawn(scene.walk,0);
  setLocation(0);
  await scene.prepare(player.x,player.y,progress);
  scene.render(player,true);
  busy=false;
  progress(100);
  $('#loading').classList.add('done');
  document.body.classList.add('ready');
  requestAnimationFrame(frame);
}
start().catch(failed);
