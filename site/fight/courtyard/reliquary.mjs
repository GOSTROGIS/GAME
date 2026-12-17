// The reliquary: the artifacts this character has found, and the three it
// wears. Wearing one adds its ranks past the 9,999 cap.
import { artifact, artifactsOf, equip, unequip, slots, wornRanks } from '../artifacts.mjs';
import { numberOf } from '../catalogue/artifact.mjs';
import { createArtifactViewer } from '../catalogue/render.mjs';

const rarityName={common:'Common',uncommon:'Uncommon',rare:'Rare',epic:'Epic',mythic:'Mythic'};
const attributeName={vigor:'Vigor',endurance:'Endurance',strength:'Strength',dexterity:'Dexterity',resolve:'Resolve',focus:'Focus'};
const reach={self:'its bearer',partners:'partners',party:'the party'};
const order=['mythic','epic','rare','uncommon','common'];

export function createReliquary({dialog,save,store,wearer,toast,onChange=()=>{}}){
  const $=sel=>dialog.querySelector(sel);
  let chosen=null,viewer=null;
  const mine=()=>artifactsOf(save,wearer);
  const load=id=>artifact(numberOf(id));

  function summary(){
    const worn=wornRanks(save,wearer);
    const parts=Object.entries(worn).filter(([,r])=>r>0).map(([k,r])=>attributeName[k]+' +'+r.toLocaleString());
    $('.reliquary-worn').textContent=mine().equipped.length+' of '+slots+' worn'+(parts.length?' · '+parts.join(' · '):'');
  }
  function list(){
    const box=$('.reliquary-list');box.replaceChildren();
    const items=mine().owned.map(load).sort((a,b)=>order.indexOf(a.rarity)-order.indexOf(b.rarity)||a.name.localeCompare(b.name));
    $('.reliquary-empty').hidden=items.length>0;
    box.hidden=!items.length;
    for(const a of items){
      const row=document.createElement('div');
      row.setAttribute('role','option');row.tabIndex=0;row.dataset.id=a.id;
      row.setAttribute('aria-selected',String(a.id===chosen));
      row.className='rarity-'+a.rarity;
      const name=document.createElement('span');name.textContent=a.name;
      const meta=document.createElement('span');
      meta.textContent=rarityName[a.rarity]+(mine().equipped.includes(a.id)?' · worn':'');
      row.append(name,meta);
      row.onclick=()=>{chosen=a.id;draw();};
      row.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();row.click();}};
      box.append(row);
    }
  }
  function detail(){
    const d=$('.reliquary-detail');
    d.hidden=!chosen;
    if(!chosen)return;
    const a=load(chosen);
    viewer??=createArtifactViewer($('.artifact-view'));
    viewer.show(a);
    $('.reliquary-rarity').textContent=rarityName[a.rarity];
    $('.reliquary-name').textContent=a.name;
    $('.reliquary-text').textContent=a.description;
    $('.reliquary-perks').textContent=a.perks.map(p=>attributeName[p.attribute]+' +'+p.ranks.toLocaleString()).join(' · ')
      +(a.effect.kind==='none'?'':' · '+a.effect.id+' on '+reach[a.effect.target]);
    const worn=mine().equipped.includes(a.id);
    const b=$('.reliquary-wear');
    b.textContent=worn?'Take it off':'Wear it';
    b.disabled=!worn&&mine().equipped.length>=slots;
    b.title=b.disabled?'All '+slots+' are worn. Take one off first.':'';
  }
  function draw(){summary();list();detail();}
  $('.reliquary-wear').onclick=()=>{
    if(!chosen)return;
    const worn=mine().equipped.includes(chosen);
    if(worn)unequip(save,wearer,chosen);
    else{try{equip(save,wearer,chosen);}catch(e){toast(e.message);return;}}
    store.write(save);draw();onChange();
  };
  $('.reliquary-done').onclick=()=>dialog.close();
  dialog.addEventListener('close',()=>viewer?.stop());
  return {
    open(){
      if(chosen&&!mine().owned.includes(chosen))chosen=null;
      chosen??=mine().equipped[0]??mine().owned[0]??null;
      draw();dialog.showModal();
      dialog.querySelector('[aria-selected=true]')?.focus();
    }
  };
}
