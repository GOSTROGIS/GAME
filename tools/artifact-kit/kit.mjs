// The artifact kit page. Every change rebuilds the artifact, shows it and
// checks it against the handmade list and the procedural catalogue.
import {forms, materials, motifs, wear, regions} from '../../site/fight/catalogue/parts.mjs';
import {effects, rarities, relic, attributes, targets, procedureNumberOfParts} from '../../site/fight/catalogue/artifact.mjs';
import {checkHandmade, fromEntry} from '../../site/fight/catalogue/handmade.mjs';
import {createArtifactViewer} from '../../site/fight/catalogue/render.mjs';

const form=document.getElementById('entry');
const field=name=>form.elements[name];
const bands=[relic,...[...rarities].reverse()];
const cap=s=>s[0].toUpperCase()+s.slice(1);
let list=[],viewer=null;

function fill(name,items,label=x=>cap(x.name??x.noun??x.word??x.id)){
  field(name).replaceChildren(...items.map(x=>{const o=document.createElement('option');o.value=x.id??x;o.textContent=typeof x==='string'?x:label(x);return o;}));
}
fill('form',forms);fill('material',materials);fill('motif',motifs,m=>cap(m.id));fill('wear',wear);
fill('region',regions);fill('rarity',bands);fill('effect',effects,e=>cap(e.id)+' · '+e.kind);
fill('target',targets);

function perkRows(){
  const band=bands.find(b=>b.id===field('rarity').value);
  const box=document.getElementById('perks');
  const old=[...box.querySelectorAll('.perk')].map(r=>({attribute:r.querySelector('select').value,ranks:r.querySelector('input').value}));
  box.replaceChildren();
  for(let i=0;i<band.perks;i++){
    const row=document.createElement('div');row.className='perk';
    const a=document.createElement('label');a.textContent='Perk '+(i+1);
    const s=document.createElement('select');s.name='perk-attr-'+i;
    s.replaceChildren(...attributes.map(x=>{const o=document.createElement('option');o.value=x;o.textContent=cap(x);return o;}));
    s.value=old[i]?.attribute??attributes[i];
    a.append(s);
    const r=document.createElement('label');r.textContent='Ranks '+band.ranks[0]+' to '+band.ranks[1];
    const n=document.createElement('input');n.type='number';n.name='perk-ranks-'+i;n.min=band.ranks[0];n.max=band.ranks[1];
    n.value=Math.min(band.ranks[1],Math.max(band.ranks[0],Number(old[i]?.ranks)||band.ranks[0]));
    r.append(n);row.append(a,r);box.append(row);
  }
}

function entry(){
  const fx=effects.find(e=>e.id===field('effect').value);
  const band=bands.find(b=>b.id===field('rarity').value);
  const perks=[];
  for(let i=0;i<band.perks;i++)perks.push({attribute:field('perk-attr-'+i).value,ranks:Number(field('perk-ranks-'+i).value)});
  const lore={};
  if(field('maker').value.trim())lore.maker=field('maker').value.trim();
  lore.region=field('region').value;
  return {
    id:field('id').value.trim(),name:field('name').value.trim(),description:field('description').value.trim(),
    rarity:band.id,perks,effect:{id:fx.id,target:fx.kind==='none'?'self':field('target').value},
    look:{form:field('form').value,material:field('material').value,motif:field('motif').value,wear:field('wear').value},lore
  };
}

function update(){
  field('target').disabled=effects.find(e=>e.id===field('effect').value).kind==='none';
  const e=entry();
  const problems=checkHandmade(e,list);
  const box=document.getElementById('problems');
  box.replaceChildren(...(problems.length?problems:['Ready to add.']).map(t=>{const li=document.createElement('li');li.textContent=t.replace(/^[^:]*: /,'');if(!problems.length)li.className='ok';return li;}));
  document.getElementById('add').disabled=problems.length>0;
  document.querySelector('#preview .name').textContent=e.name||'Unnamed';
  document.querySelector('#preview .text').textContent=e.description;
  try{viewer??=createArtifactViewer(document.querySelector('.artifact-view'));viewer.show(fromEntry(e));}catch{}
}

// Walks the parts from the current choice until no procedural or handmade
// artifact wears them.
function freeLook(){
  const axes=[['form',forms],['material',materials],['motif',motifs],['wear',wear]];
  const fx=field('effect').value;
  for(let step=1;step<5000;step++){
    const pick=axes.map(([name,kit])=>[name,kit[Math.floor(Math.random()*kit.length)].id]);
    const look=Object.fromEntries(pick);
    if(procedureNumberOfParts({...look,effect:fx})!==null)continue;
    if(list.some(o=>!o.model&&o.effect.id===fx&&['form','material','motif','wear'].every(k=>o.look[k]===look[k])))continue;
    for(const [name,id] of pick)field(name).value=id;
    return update();
  }
}

async function load(){
  list=await fetch('/kit/list').then(r=>r.json());
  document.querySelector('.count').textContent=list.length+' handmade artifacts so far';
  const next=list.reduce((n,e)=>Math.max(n,Number(e.id.slice(1))),0)+1;
  field('id').value='H'+String(next).padStart(5,'0');
  update();
}

document.getElementById('free').onclick=freeLook;
document.getElementById('add').onclick=async()=>{
  const out=await fetch('/kit/add',{method:'POST',body:JSON.stringify(entry())}).then(r=>r.json());
  document.getElementById('saved').textContent=out.ok?'Added. The list now holds '+out.count+'.':'Not added: '+out.problems.join(' ');
  if(out.ok){for(const n of ['name','description','maker'])field(n).value='';await load();}
};
form.addEventListener('input',e=>{if(e.target.name==='rarity')perkRows();update();});
form.addEventListener('change',e=>{if(e.target.name==='rarity')perkRows();update();});
field('rarity').value='relic';perkRows();freeLook();
window.kit={entry,update,freeLook,get list(){return list;}};
load();
