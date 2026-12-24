import sharp from 'sharp';
import { copyFile, readFile, mkdir, writeFile } from 'node:fs/promises';
import { gzipSync } from 'node:zlib';
const out='public/data/', src='.work/textures/';
await mkdir('public/vendor',{recursive:true});
for (const f of ['three.module.min.js','three.core.min.js']) {
  await copyFile('node_modules/three/build/'+f,'public/vendor/'+f);
}
await copyFile('node_modules/three/LICENSE','public/vendor/THREE-LICENSE.txt');
const meta=JSON.parse(await readFile(out+'campus.json'));
const {slots}=JSON.parse(await readFile(src+'index.json'));
const size=384;
const raw = file => sharp(src+file).resize(size,size,{fit:'fill'}).ensureAlpha().raw().toBuffer();
async function atlas(rows,cols,dest) {
  const layers=[];
  for(const [i,[name,mask,cut]] of rows.entries()){
    const data=await raw(name);
    if(mask || !cut){
      const a=mask?await raw(mask):null;
      for(let p=3;p<data.length;p+=4)data[p]=a?a[p-3]:255;
    }
    layers.push({input:data,raw:{width:size,height:size,channels:4},left:i%cols*size,top:Math.floor(i/cols)*size});
  }
  await sharp({create:{width:size*cols,height:size*Math.ceil(rows.length/cols),channels:4,background:'#00000000'}})
    .composite(layers).webp({quality:84,alphaQuality:84,effort:5}).toFile(out+dest+'.webp');
}
await atlas(slots,6,'leaves');
await atlas(meta.surfaces.map(f=>[f]),3,'paving');
await writeFile(out+'walk.bin.gz',gzipSync(await readFile(out+'walk.bin'),{level:8}));
// One request for the common geometry, the detailed blocks stay independent.
const pack=[];
for(const item of [...meta.tiles.filter(t=>!t.fine),...meta.models.filter(t=>!t.tree)]){
  const bytes=await readFile(out+item.file+'.bin');
  const size=Buffer.alloc(4);
  size.writeUInt32LE(bytes.length);
  pack.push(size,bytes);
}
const common=Buffer.concat(pack);
await writeFile(out+'common.bin',common);
await writeFile(out+'common.bin.gz',gzipSync(common,{level:7}));
