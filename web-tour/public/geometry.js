import * as T from './vendor/three.module.min.js';

export async function fetchAsset(name) {
  const response=await fetch('./data/'+name);
  if (!response.ok) throw new Error(name+' · HTTP '+response.status);
  return response;
}

// WebGL2 array layers keep wrapped UVs and their mip levels independent.
export async function arrayMap(file,columns,count) {
  const img=new Image();
  img.src='./data/'+file+'.webp';
  await img.decode();
  const size=img.width/columns;
  const canvas=document.createElement('canvas');
  canvas.width=canvas.height=size;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  const data=new Uint8Array(size*size*count*4);
  ctx.setTransform(1,0,0,-1,0,size);
  for(let i=0;i<count;i++){
    ctx.clearRect(0,0,size,size);
    ctx.drawImage(img,(i%columns)*size,Math.floor(i/columns)*size,size,size,0,0,size,size);
    data.set(ctx.getImageData(0,0,size,size).data,i*size*size*4);
  }
  const tex=new T.DataArrayTexture(data,size,size,count);
  tex.wrapS=tex.wrapT=T.RepeatWrapping;
  tex.generateMipmaps=true;
  tex.minFilter=T.LinearMipmapLinearFilter;
  tex.magFilter=T.LinearFilter;
  tex.needsUpdate=true;
  return tex;
}

export async function loadMesh(item){
  const data=await (await fetchAsset(item.file+'.bin')).arrayBuffer();
  return decodeMesh(data);
}

export function decodeMesh(data){
  const bytes=new Uint8Array(data);
  const [magic,n,k,hasUV]=new Uint32Array(data,0,4);
  if(magic!==0x31464447 || n>5e6 || k>15e6)throw Error('模型数据不完整');
  let offset=16;
  function channel(target,stride,start,divisor){
    let value=0;
    for(let i=start;i<target.length;i+=stride){
      let word=0,shift=0,b;
      do{
        b=bytes[offset++];
        word|=(b&127)<<shift;
        shift+=7;
      }while(b&128);
      value+=(word>>>1)^-(word&1);
      target[i]=value/divisor;
    }
  }
  const g=new T.BufferGeometry(), p=new Float32Array(n*3);
  for(let i=0;i<3;i++)channel(p,3,i,4000);
  g.setAttribute('position',new T.BufferAttribute(p,3));
  if(hasUV){
    const uv=new Float32Array(n*2);
    channel(uv,2,0,8192);
    channel(uv,2,1,8192);
    g.setAttribute('uv',new T.BufferAttribute(uv,2));
  }
  g.setAttribute('paint',new T.BufferAttribute(bytes.slice(offset,offset+n*4),4,true));
  offset+=n*4;
  const idx=n>65535?new Uint32Array(k):new Uint16Array(k);
  channel(idx,1,0,1);
  if(offset!==bytes.length) throw Error('下载的网格长度有误');
  g.setIndex(new T.BufferAttribute(idx,1));
  g.computeBoundingSphere();
  return g;
}

export function sizeOfTree(box){
  return Math.max(box[4]-box[1],2*Math.max(-box[0],box[3],-box[2],box[5]))*1.06;
}
