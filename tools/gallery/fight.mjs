import { copyFile,mkdir,readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { dirname,resolve } from 'node:path';
import { build } from 'vite';

export async function publishFight(root,out){
  const src=resolve(root,'site/fight'),dest=resolve(out,'fight');
  await mkdir(resolve(dest,'assets'),{recursive:true});
  for(const name of ['index.html','fight.css','assets/sill-yard.webp','assets/bell-warden.glb','assets/knucklelatch.glb']){
    if(name.endsWith('.glb')){
      const bytes=await readFile(resolve(src,name));
      if(bytes.toString('ascii',0,4)!=='glTF'||bytes.readUInt32LE(8)!==bytes.length)throw Error('Unresolved fight model: '+name);
      const doc=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
      if(!doc.skins?.length||doc.animations?.map(a=>a.name).sort().join()!=='Attack,Hit,Idle,Move'||doc.animations.some(a=>!a.channels.length))throw Error('Fight rig or clips missing: '+name);
    }
    await copyFile(resolve(src,name),resolve(dest,name));
  }
  const clientRequire=createRequire(resolve(root,'apps/client/package.json'));
  const three=dirname(clientRequire.resolve('three'));
  await build({root,configFile:false,logLevel:'warn',resolve:{alias:[
    {find:/^three$/,replacement:resolve(three,'three.module.js')},
    {find:/^three\/addons\//,replacement:resolve(three,'../examples/jsm')+'/'}
  ]},build:{outDir:dest,emptyOutDir:false,lib:{entry:resolve(src,'fight.js'),formats:['es'],fileName:()=>'fight.js'}}});
}
