/** Local Windows control only. No management endpoint is exposed on the website. */
import {execFileSync,spawn} from 'node:child_process';
import {openSync,closeSync,existsSync,readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
import {setTimeout as sleep} from 'node:timers/promises';
import QR from 'qrcode-generator';
import sharp from 'sharp';

process.chdir(resolve(import.meta.dirname,'..'));
const exe=resolve('.work/cloudflared.exe');
const pinned='6957105acaf646bd45a85f651057bde93738a7124dc41d6324f8abfe530a7264';
const idFile='.work/share.pid',log='.work/share.log';
const possible=()=>existsSync(idFile)?Number(readFileSync(idFile,'utf8').trim()):0;
function verified(id,stop=false){
  if(!Number.isSafeInteger(id)||id<=0)return false;
  const cmd="$p=Get-Process -Id "+id+" -ErrorAction SilentlyContinue; "+
    "if($p -and $p.Path -eq (Resolve-Path -LiteralPath '.work\\cloudflared.exe').Path){"+
    (stop?"Stop-Process -InputObject $p -ErrorAction Stop; ":"")+"Write-Output 'match'}";
  return execFileSync('powershell.exe',['-NoProfile','-NonInteractive','-Command',cmd],{windowsHide:true}).toString().trim()==='match';
}
const matchURL=()=>readFileSync(log,'utf8').match(/https:\/\/[a-z0-9-]+\.trycloudflare\.com\b/i)?.[0];
async function share(){
  let id=possible();
  if(process.argv.includes('--stop')){
    if(verified(id,true)){
      writeFileSync(idFile,'0');
      console.log('已停止校园外网分享。');
    }else console.log('当前没有运行本项目的外网分享进程。');
    return;
  }
  if(!existsSync(exe)||createHash('sha256').update(readFileSync(exe)).digest('hex')!==pinned){
    throw Error('缺少已核验的 cloudflared.exe，或版本与记录不符。请查阅说明。');
  }
  execFileSync(process.execPath,['server.mjs','--start','--lan'],{stdio:'inherit',windowsHide:true});
  const home=await fetch('http://127.0.0.1:8787/data/campus.json',{signal:AbortSignal.timeout(5000)});
  if(!home.ok||(await home.json()).source!=='ede0233575a4536c8449301477410682a1ab15f5db47786d520a2404165e1bd5')throw Error('校园服务未就绪');
  if(!verified(id)){
    const stream=openSync(log,'w');
    const child=spawn(exe,['tunnel','--no-autoupdate','--protocol','http2','--url','http://127.0.0.1:8787'],
      {detached:true,windowsHide:true,stdio:['ignore','ignore',stream]});
    closeSync(stream);
    child.unref();
    id=child.pid;
    if(!id)throw Error('启动外网分享失败');
    writeFileSync(idFile,String(id));
  }
  console.log('正在验证外网链接…');
  let url;
  for(let attempt=0;attempt<35;attempt++){
    await sleep(1000);
    const candidate=matchURL();
    if(!candidate)continue;
    try{
      const result=await fetch(candidate+'/',{signal:AbortSignal.timeout(5500)});
      if(result.ok&&(await result.text()).includes('漫游广外南')){
        url=candidate+'/';break;
      }
    }catch{}
    if(attempt>4&&!verified(id))break;
  }
  if(!url)throw Error('外网还未连通，请检查 .work/share.log，稍后重新运行。');
  const qr=QR(0,'M');
  qr.addData(url);
  qr.make();
  const size=qr.getModuleCount()+8, pixels=Buffer.alloc(size*size,255);
  for(let y=4;y<size-4;y++)for(let x=4;x<size-4;x++){
    if(qr.isDark(y-4,x-4))pixels[y*size+x]=0;
  }
  const png=await sharp(pixels,{raw:{width:size,height:size,channels:1}})
    .resize(size*14,size*14,{kernel:'nearest'}).png().toBuffer();
  writeFileSync('漫游广外南-扫码游览.png',png);
  writeFileSync('同学访问地址.local.txt',url+'\r\n');
  const html=[
    '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>分享漫游广外南</title>',
    '<style>*{box-sizing:border-box}body{background:#eff3ed;color:#173f3e;font:16px/1.7 "Microsoft YaHei",sans-serif;margin:0}main{background:white;border-radius:26px;text-align:center;max-width:min(500px,94vw);margin:5vh auto;padding:30px 20px}h1{margin:0;font-size:30px}img{width:min(75%,280px)}p{margin:0}a{color:#0c5650;overflow-wrap:anywhere;font:15px/1.5 monospace}button{font:inherit;border:0;background:#0c5650;color:white;padding:10px 24px;cursor:pointer;border-radius:30px;margin:19px 0}small{display:block;color:#627470}</style>',
    '<main><h1>漫游广外南</h1><p>用手机扫码，直接进入大学城校区</p><img alt="访问二维码" src="data:image/png;base64,'+png.toString('base64')+'"><p><a href="'+url+'">'+url+'</a></p>',
    '<button onclick="navigator.clipboard.writeText(document.querySelector(\'a\').href).then(()=>this.textContent=\'已复制链接\').catch(()=>this.textContent=\'请选中上面的地址复制\')">复制分享链接</button>',
    '<small>所有拿到链接的人都能访问。请保持电脑开机且联网。<br>停止分享或关闭电脑后，这个链接和二维码会失效。</small></main></html>'
  ].join('');
  writeFileSync('.work/share.html',html);
  console.log(url);
}
share().catch(e=>{console.error(e.message);process.exitCode=1});
