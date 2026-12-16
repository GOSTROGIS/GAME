import { createHash } from 'node:crypto';
import { fittings } from '../../site/fight/gear.mjs';
import { copyFile,mkdir,readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { dirname,resolve } from 'node:path';
import { build } from 'vite';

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
  // The field journal loads the save store and shell as plain modules, so the
  // platform layer is published beside the bundle as well as inside it.
  await mkdir(resolve(dest,'platform'),{recursive:true});
  for(const name of ['boot.mjs','storage.mjs','shell.mjs','input.mjs'])
    await copyFile(resolve(src,'platform',name),resolve(dest,'platform',name));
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
}
