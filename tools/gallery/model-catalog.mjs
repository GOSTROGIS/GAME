import { hasBeastVariants } from "../../site/fight/stats.mjs";
import { cp,copyFile,mkdir,readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { dirname,resolve } from 'node:path';
import {renderWebp} from './derived-webp.mjs';
import { build } from 'vite';

export async function loadModelCatalog(root) {
  const data=JSON.parse(await readFile(resolve(root,'site/model-catalog/catalog.json'),'utf8'));
  if(!/^[a-f\d]{40}$/.test(data.revision))throw Error('Invalid model catalog revision');
  for(const [key,rec] of Object.entries(data.actors)){
    if(rec.archiveRevision!==undefined && !/^[a-f0-9]{40}$/.test(rec.archiveRevision))throw Error('Invalid archive revision for '+key);
    if(!/^(origins|cast|bestiary|register)\/[a-z0-9_]+$/.test(key)||
       rec.model!==`work/actor-drafts/${key}/courtyard/model.glb` && !/^work\/(actor-drafts\/(origins|cast|bestiary)\/[a-z0-9_]+\/[a-z0-9._-]+|bell-warden-rig-draft)\.glb$/.test(rec.model)||
       !/^[a-f\d]{64}$/.test(rec.sha256)||!Number.isSafeInteger(rec.bytes)||rec.bytes<20)throw Error('Invalid model record '+key);
  }
  return data;
}

export async function publishModelCatalog({root,out,base,yardPath,catalog,comparisons,entries,link,e,file,shell}){
  const dir=resolve(out,'models');
  await mkdir(dir,{recursive:true});
  await cp(resolve(root,'site/model-catalog/thumbs'),resolve(dir,'thumbs'),{recursive:true});
  await cp(resolve(root,'site/model-catalog/portraits'),resolve(dir,'portraits'),{recursive:true});
  await cp(resolve(root,'site/model-catalog/views'),resolve(dir,'views'),{recursive:true});
  await copyFile(resolve(root,'site/model-catalog.js'),resolve(dir,'catalog.js'));
  const clientRequire=createRequire(resolve(root,'apps/client/package.json'));
  const threeBuild=dirname(clientRequire.resolve('three'));
  await build({root,configFile:false,logLevel:'warn',resolve:{alias:[
    {find:/^three$/,replacement:resolve(threeBuild,'three.module.js')},
    {find:/^three\/addons\//,replacement:resolve(threeBuild,'../examples/jsm')+'/'}
  ]},build:{outDir:dir,emptyOutDir:false,lib:{entry:resolve(root,'site/model-viewer.js'),formats:['es'],fileName:()=> 'viewer.js'}}});
  const fronts=resolve(dir,'front');
  await mkdir(fronts,{recursive:true});
  for(const {key} of entries){
    const fileName=key.replace('/','-')+'.webp';
    // The first tile in the pinned four-view sheet is the uncropped front render.
    await renderWebp(resolve(dir,'views',fileName), resolve(fronts,fileName), {extract:{left:0,top:0,width:480,height:480}}, {quality:88});
    if(!comparisons.has(key)) throw Error('Missing art comparison for '+key);
  }
  const keys=new Set(entries.map(x=>x.key));
  if(keys.size!==entries.length||keys.size!==Object.keys(catalog.actors).length||entries.some(x=>!catalog.actors[x.key]))throw Error('3D catalog coverage differs from canonical roster');
  const families=new Map();
  const latestFirst=[...entries].sort((a,b)=>
    (catalog.actors[b.key].studio?.timestamp||0)-(catalog.actors[a.key].studio?.timestamp||0));
  const cards=latestFirst.map(({key,name,family,familyName,profile,spoiler})=>{
    const item=catalog.actors[key],id=key.replace('/','-'),group=key.split('/')[0];
    if(item.studio && (!/^[0-9a-f]{40}$/.test(item.studio.commit) || !Number.isSafeInteger(item.studio.timestamp)))throw Error('Invalid render commit for '+key);
    const history=item.studio?` <a href="https://github.com/GOSTROGIS/HOLLOW-MARCH-WEB/commit/${item.studio.commit}">Render commit</a>`:'';
    if(family)families.set(family,familyName);
    const type=familyName||(group==='origins'?'Playable origin':'Character');
    const url='https://media.githubusercontent.com/media/GOSTROGIS/HOLLOW-MARCH-WEB/'+(item.archiveRevision??catalog.revision)+'/actor-production/'+item.model;
    return `<article class="card model-card" data-model-card data-key="${e(key)}" data-yard="${e(yardPath(key))}" data-beast="${+!!hasBeastVariants(key)}" data-name="${e(name.toLocaleLowerCase())}" data-roster="${group}" data-family="${e(family||'')}" data-tested="${+item.webgl}" data-studio="${+!!item.studio}" data-rendered="${+(item.view==='render')}" data-spoiler="${+spoiler}" ${spoiler?'hidden':''}>
    ${comparisons.get(key)}
    <div class="card-body"><span class="eyebrow">${e(type)}</span><h2>${e(name)}</h2><p>${item.webgl?'WebGL joint checked':'First-pass 3D draft'}</p>
    <button type="button" data-open-model>View in 3D</button><p class="model-links"><a href="${link('models/views/'+id+'.webp')}">Four Blender views</a> <a data-model-file href="${url}" data-bytes="${item.bytes}" data-sha256="${item.sha256}">Download GLB</a> <a href="${link(profile)}">Profile</a>${history}</p></div></article>`;
  }).join('');
  const options=[...families].sort((a,b)=>a[1].localeCompare(b[1])).map(([id,name])=>`<option value="${e(id)}">${e(name)}</option>`).join('');
  const content=`<section class="section shell"><h1>3D production gallery</h1><p class="lead">${entries.length} character and creature drafts. Open a model to orbit it, or download its GLB.</p>
  <div class="model-tools"><label>Find an actor<input id="model-search" type="search"></label><label>Roster<select id="model-roster"><option value="">All actors</option><option value="origins">Origins</option><option value="cast">Cast</option><option value="bestiary">Bestiary</option><option value="register">Faction registers</option></select></label><label>Creature family<select id="model-family"><option value="">All families</option>${options}</select></label><label>Review<select id="model-review"><option value="">All stages</option><option value="studio">Latest studio renders</option><option value="tested">WebGL joint checked</option><option value="rendered">Blender view available</option></select></label></div>
  <label class="model-spoilers"><input id="model-spoilers" type="checkbox"> Show expansion cast and bosses (spoilers)</label><p aria-live="polite" id="model-results"></p><div class="grid model-grid">${cards}</div></section>
  <dialog id="model-dialog" aria-labelledby="model-title"><header><h2 id="model-title"></h2><button type="button" data-close>Close</button></header><div class="model-stage"></div><p role="status"></p><div class="model-controls"><button data-camera="left">Rotate left</button><button data-camera="right">Rotate right</button><button data-camera="reset">Reset view</button><a data-yard-link hidden>Fight in Sill Yard</a><a data-download>Download GLB</a></div></dialog>
  <script type="module" src="${base}models/catalog.js"></script>`;
  await file('models/index.html',shell('3D production gallery',content,'3D models'));
}

