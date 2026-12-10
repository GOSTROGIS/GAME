import {readFile, writeFile, stat} from 'node:fs/promises';
import {resolve, join} from 'node:path';
import {createHash} from 'node:crypto';
import sharp from 'sharp';
import {BESTIARY,ENEMY_FAMILIES} from '../../packages/content/src/bestiary.data.js';

const repo=resolve(import.meta.dirname,'../..');
const [drafts,destination]=process.argv.slice(2).map(p=>resolve(p));
const roster=JSON.parse(await readFile(join(repo,'assets/3d/actors/roster.json')));
const byId=new Map(roster.filter(r=>r.family).map(r=>[r.key.split('/')[1],r]));
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
const data=b=>'data:image/webp;base64,'+b.toString('base64');
const unique=new Map();
const blocks=[];
let total=0, rendered=0, pairs=0;
for(const family of ENEMY_FAMILIES){
  const cards=[], masks=[];
  for(const item of BESTIARY.filter(i=>i.familyId===family.id)){
    const row=byId.get(item.id);
    if(!row||row.family!==family.id||!row.concept)throw Error('Missing individual reference for '+item.id);
    const source=await readFile(join(repo,row.concept));
    const hash=createHash('sha256').update(source).digest('hex');
    if(unique.has(hash))throw Error('Shared individual concept: '+item.id+' / '+unique.get(hash));
    unique.set(hash,item.id);
    const dir=join(drafts,row.key);
    const mask=row.cutout?join(repo,row.cutout):join(dir,'mask-draft.png');
    const alpha=await sharp(mask).extractChannel('alpha').threshold(128).png().toBuffer();
    const box=await sharp(alpha).trim({background:'#000000',threshold:1}).png().toBuffer();
    const bits=await sharp(box).resize(64,64,{fit:'contain',background:'#000000'}).greyscale().raw().toBuffer();
    masks.push({name:item.name,bits});
    const shape=await sharp(box).resize(120,110,{fit:'contain',background:'#000000'}).webp().toBuffer();
    const ref=await sharp(source).resize(230,240,{fit:'inside'}).webp({quality:84}).toBuffer();
    const individual=join(dir,'individual-design-views','combat.png');
    const combat=await stat(individual).catch(()=>null)?individual:join(dir,'views','combat.png');
    let preview='<span>Combat view pending</span>';
    if(await stat(combat).catch(()=>null)){
      const img=await sharp(combat).resize(180).webp().toBuffer();
      preview='<img alt="Draft combat view" src="'+data(img)+'">';
      rendered++;
    }
    const s=item.silhouette;
    cards.push('<article><h3>'+esc(item.name)+'</h3><div class="ref"><img alt="Individual concept" src="'+data(ref)+'"></div><div class="pair"><img alt="Reference outline" src="'+data(shape)+'">'+preview+'</div><p>'+esc(item.combatRole)+' · '+esc(s.posture)+' · '+esc(s.shape)+'</p><p>'+esc(item.lore)+'</p></article>');
    total++;
  }
  const comparisons=[];
  for(let a=0;a<masks.length;a++)for(let b=a+1;b<masks.length;b++){
    let intersect=0,union=0;
    for(let i=0;i<masks[a].bits.length;i++){
      const x=masks[a].bits[i]>127,y=masks[b].bits[i]>127;
      intersect+=Number(x&&y);union+=Number(x||y);
    }
    comparisons.push({a:masks[a].name,b:masks[b].name,ratio:intersect/union});pairs++;
  }
  comparisons.sort((a,b)=>b.ratio-a.ratio);
  const closest=comparisons[0];
  blocks.push('<section id="'+esc(family.id)+'"><h2>'+esc(family.name)+'</h2><p>Closest reference outlines: '+esc(closest.a)+' and '+esc(closest.b)+' ('+Math.round(100*closest.ratio)+'% overlap).</p><div class="grid">'+cards.join('')+'</div></section>');
}
if(total!==BESTIARY.length||total!==byId.size)throw Error('Roster mismatch');
await writeFile(destination,'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Bestiary design review</title><style>body{background:#161817;color:#ebe7dd;font:16px/1.45 system-ui;margin:3vw}h1,h2,h3{font-family:Georgia,serif}h1{font-size:2.6em}h2{border-bottom:1px solid #797364;margin-top:2em}a{color:#deb78a}nav{display:flex;flex-wrap:wrap;gap:.4em 1em}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(230px,100%),1fr));gap:1em}article{background:#252824;padding:.9em}h3{margin:.1em 0 .6em}.ref,.pair{display:flex;align-items:center;justify-content:center;background:#191b19}.ref{height:240px}.pair{margin-top:4px;gap:4px;height:110px}.pair>*{max-width:49%;max-height:110px}.pair span{font-size:.8em;padding:.5em}img{object-fit:contain;max-width:100%}</style><h1>Bestiary design review</h1><p>'+total+' individual concepts in '+blocks.length+' families. Each card shows the concept, its outline and the available Blender combat view. Outline overlap compares front references at a common size. It helps select siblings for closer inspection.</p><nav>'+ENEMY_FAMILIES.map(f=>'<a href="#'+esc(f.id)+'">'+esc(f.name)+'</a>').join('')+'</nav>'+blocks.join('')+'</html>');
console.log({forms:total,families:blocks.length,uniqueConcepts:unique.size,siblingPairs:pairs,combatViews:rendered});
