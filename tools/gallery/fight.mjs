import { createHash } from 'node:crypto';
import { fittings } from '../../site/fight/gear.mjs';
import { copyFile,cp,mkdir,readdir,readFile,writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { dirname,relative,resolve,sep } from 'node:path';
import { build } from 'vite';

// Game modules import JSON from outside site/fight (the model catalog and the
// March roster under packages/). The yard's bundle inlines those, but the
// dungeon, map and lab load the copied modules as they are, so each such file
// is published under fight/shared/ and the copied module is pointed at it.
export async function publishSharedData(root,src,dest){
  for(const file of (await gameFiles(src)).filter(f=>/\.m?js$/.test(f))){
    let text=await readFile(file,'utf8'),changed=false;
    text=await replaceAsync(text,/(from\s*|import\s*\(\s*)(['"])(\.{1,2}\/[^'"]+\.json)\2/g,async(whole,lead,quote,spec)=>{
      const target=resolve(dirname(file),spec);
      if(target.startsWith(src+sep))return whole;
      const place=resolve(dest,'shared',relative(root,target));
      await mkdir(dirname(place),{recursive:true});
      await copyFile(target,place);
      const copied=resolve(dest,relative(src,file));
      let path=relative(dirname(copied),place).split(sep).join('/');
      if(!path.startsWith('.'))path='./'+path;
      changed=true;
      return lead+quote+path+quote;
    });
    if(changed)await writeFile(resolve(dest,relative(src,file)),text);
  }
}

// Every file under dir at any depth, except the vendored three.js.
async function gameFiles(dir){
  const out=[];
  for(const e of await readdir(dir,{withFileTypes:true})){
    const path=resolve(dir,e.name);
    if(e.isDirectory()){if(e.name!=='vendor')out.push(...await gameFiles(path));}
    else out.push(path);
  }
  return out;
}

async function replaceAsync(text,pattern,fn){
  const parts=[];let last=0;
  for(const m of text.matchAll(pattern)){parts.push(text.slice(last,m.index),await fn(...m));last=m.index+m[0].length;}
  return parts.join('')+text.slice(last);
}

export async function publishFight(root,out){
  const src=resolve(root,'site/fight'),dest=resolve(out,'fight');
  await mkdir(resolve(dest,'assets'),{recursive:true});
  for(const name of ['index.html','fight.css','gear.css','growth.css','assets/sill-yard.webp','assets/bell-warden.glb','assets/knucklelatch.glb','assets/vesper-cant.glb']){
    if(name.endsWith('.glb')){
      const bytes=await readFile(resolve(src,name));
      if(bytes.toString('ascii',0,4)!=='glTF'||bytes.readUInt32LE(8)!==bytes.length)throw Error('Unresolved fight model: '+name);
      const doc=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
      const required=name.endsWith('bell-warden.glb')?'Attack,Dodge,Hit,Idle,Move,Victory,Yield':'Attack,Hit,Idle,Move,Victory,Yield';
      if(!doc.skins?.length||doc.animations?.map(a=>a.name).sort().join()!==required||doc.animations.some(a=>!a.channels.length))throw Error('Fight rig or clips missing: '+name);
      const durations={Victory:1.5,Yield:1.25,Dodge:.25};
      for(const clip of doc.animations){
        if(!Object.hasOwn(durations,clip.name))continue;
        const duration=durations[clip.name];
        for(const sampler of clip.samplers){
          const input=doc.accessors[sampler.input],output=doc.accessors[sampler.output];
          if(input.min[0]!==0||input.max[0]!==duration||input.count!==duration*24+1||output.count!==input.count)
            throw Error('Incorrect combat timing: '+name+' '+clip.name);
        }
      }
      if(name.endsWith('vesper-cant.glb')){
        if(createHash('sha256').update(bytes).digest('hex')!==fittings.get('vesper-cant')?.digest)
          throw Error('Refit Vesper Cant to the bundled model');
        const attack=doc.animations.find(a=>a.name==='Attack');
        const moving=new Set(attack.channels.filter(c=>c.target.path==='rotation').map(c=>doc.nodes[c.target.node].name));
        if(!['wing.L','wing.R','wingtip.L','wingtip.R'].every(n=>moving.has(n)))throw Error('Vesper attack lacks independently animated wings');
      }
    }
    await copyFile(resolve(src,name),resolve(dest,name));
  }
  // The dungeon, the March map, the lab and the field journal load their
  // modules as plain files through import maps, so the whole game tree is
  // published beside the yard's bundle. The bundle step below writes
  // fight.js over the unbundled copy.
  await cp(src,dest,{recursive:true,filter:path=>!path.endsWith('.md')});
  await publishSharedData(root,src,dest);
  for(const file of new Set(Array.from(fittings.values(),f=>f.file))){
    const name='assets/'+file;
    const gear=await readFile(resolve(src,name));
    if(gear.toString('ascii',0,4)!=='glTF'||gear.readUInt32LE(8)!==gear.length)
      throw Error('Unresolved gear model: '+name);
    await copyFile(resolve(src,name),resolve(dest,name));
  }
  for(const name of ['sister-sile','orrin-wake']){
    await copyFile(resolve(root,'site/infirmary/saints',name+'.glb'),resolve(dest,'assets',name+'.glb'));
  }
  const clientRequire=createRequire(resolve(root,'apps/client/package.json'));
  const three=dirname(clientRequire.resolve('three'));
  await build({root,configFile:false,logLevel:'warn',resolve:{alias:[
    {find:/^three$/,replacement:resolve(three,'three.module.js')},
    {find:/^three\/addons\//,replacement:resolve(three,'../examples/jsm')+'/'}
  ]},build:{outDir:dest,emptyOutDir:false,target:'es2022',lib:{entry:resolve(src,'fight.js'),formats:['es'],fileName:()=>'fight.js'}}});
  await stampVersions(dest,buildVersion());
}

// The version every published game file is stamped with: the commit when the
// build runs in Actions or a checkout, else the build time.
export function buildVersion(){
  if(process.env.GITHUB_SHA)return process.env.GITHUB_SHA.slice(0,10);
  try{return execFileSync('git',['rev-parse','--short=10','HEAD'],{encoding:'utf8'}).trim();}catch{return Date.now().toString(36);}
}

// Pages lets a browser keep any file for ten minutes. A page from a new deploy
// that loads one of its modules from the old one breaks, so every page, script
// and stylesheet the game loads by a relative path is stamped with the build's
// version. Each deploy is then fetched whole. The vendored three.js is left
// alone: it never changes between deploys.
export async function stampVersions(dest,version){
  const files=await gameFiles(dest);
  const stamp=path=>path+'?v='+version;
  let stamped=0;
  for(const file of files){
    let text;
    if(file.endsWith('.html')){
      text=await readFile(file,'utf8');
      const next=text.replace(/(<script\b[^>]*\ssrc=|<link\b[^>]*\shref=)(["'])((?!https?:|\/\/|data:|#)[^"'?#]+\.(?:mjs|js|css))\2/g,
        (whole,lead,quote,path)=>{stamped++;return lead+quote+stamp(path)+quote;});
      if(next!==text)await writeFile(file,next);
    }else if(/\.m?js$/.test(file)){
      text=await readFile(file,'utf8');
      const next=text.replace(/(\bfrom\s*|\bimport\s*\(\s*|\bimport\s+|\bfetch\s*\(\s*)(['"])(\.{1,2}\/[^'"?#]+\.(?:mjs|js|json))\2/g,
        (whole,lead,quote,path)=>{stamped++;return lead+quote+stamp(path)+quote;});
      if(next!==text)await writeFile(file,next);
    }
  }
  return stamped;
}
