// The reliquary: every artifact the party holds, and who wears which. The
// character finds them all and can hand any of them to a follower, three to
// each bearer. Wearing one adds its ranks past the 9,999 cap.
import { artifactById, artifactsOf, equip, unequip, slots, wornRanks, passArtifact, partyArtifacts, takeBack } from '../artifacts.mjs';
import { createArtifactViewer } from '../catalogue/render.mjs';
import { fighters } from '../encounter.mjs';

const rarityName={common:'Common',uncommon:'Uncommon',rare:'Rare',epic:'Epic',mythic:'Mythic',relic:'Relic'};
const attributeName={vigor:'Vigor',endurance:'Endurance',strength:'Strength',dexterity:'Dexterity',resolve:'Resolve',focus:'Focus'};
const reach={self:'its bearer',partners:'partners',party:'the party'};
const order=['relic','mythic','epic','rare','uncommon','common'];

// party: the ids of the character and the active followers, character first.
export function createReliquary({dialog,save,store,wearer,toast,party=()=>[wearer],onChange=()=>{}}){
  const $=sel=>dialog.querySelector(sel);
  let chosen=null,viewer=null,bearer=wearer;
  const load=artifactById;
  const nameOf=id=>id===wearer?'You':fighters[id]?.name??id;
  const held=()=>partyArtifacts(save);
  const entry=id=>held().find(h=>h.id===id);

  function bearers(){
    const box=$('.reliquary-bearers');box.replaceChildren();
    const ids=party();
    if(!ids.includes(bearer))bearer=wearer;
    box.hidden=ids.length<2;
    for(const id of ids){
      const b=document.createElement('button');
      b.type='button';b.setAttribute('role','radio');b.dataset.bearer=id;
      b.setAttribute('aria-checked',String(id===bearer));
      b.textContent=nameOf(id)+' · '+artifactsOf(save,id).equipped.length+'/'+slots;
      b.onclick=()=>{bearer=id;draw();};
      box.append(b);
    }
  }
  function summary(){
    const worn=wornRanks(save,bearer);
    const parts=Object.entries(worn).filter(([,r])=>r>0).map(([k,r])=>attributeName[k]+' +'+r.toLocaleString());
    $('.reliquary-worn').textContent=(bearer===wearer?'':nameOf(bearer)+': ')+artifactsOf(save,bearer).equipped.length+' of '+slots+' worn'+(parts.length?' · '+parts.join(' · '):'');
  }
  function list(){
    const box=$('.reliquary-list');box.replaceChildren();
    const items=held().map(h=>({...h,a:load(h.id)}))
      .sort((x,y)=>order.indexOf(x.a.rarity)-order.indexOf(y.a.rarity)||x.a.name.localeCompare(y.a.name));
    $('.reliquary-empty').hidden=items.length>0;
    box.hidden=!items.length;
    for(const {a,holder,worn} of items){
      const row=document.createElement('div');
      row.setAttribute('role','option');row.tabIndex=0;row.dataset.id=a.id;
      row.setAttribute('aria-selected',String(a.id===chosen));
      row.className='rarity-'+a.rarity;
      const name=document.createElement('span');name.textContent=a.name;
      const meta=document.createElement('span');
      meta.textContent=rarityName[a.rarity]+(worn?' · worn by '+nameOf(holder):holder!==wearer?' · held by '+nameOf(holder):'');
      row.append(name,meta);
      row.onclick=()=>{chosen=a.id;draw();};
      row.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();row.click();}};
      box.append(row);
    }
  }
  function detail(){
    const d=$('.reliquary-detail');
    const h=chosen&&entry(chosen);
    d.hidden=!h;
    if(!h)return;
    const a=load(chosen);
    viewer??=createArtifactViewer($('.artifact-view'));
    viewer.show(a);
    $('.reliquary-rarity').textContent=rarityName[a.rarity]+(a.handmade&&a.lore?.region?' · '+a.lore.region:'');
    $('.reliquary-name').textContent=a.name;
    $('.reliquary-text').textContent=a.description;
    $('.reliquary-perks').textContent=a.perks.map(p=>attributeName[p.attribute]+' +'+p.ranks.toLocaleString()).join(' · ')
      +(a.effect.kind==='none'?'':' · '+a.effect.id+' on '+reach[a.effect.target]);
    const onBearer=h.worn&&h.holder===bearer;
    const full=artifactsOf(save,bearer).equipped.length>=slots;
    const b=$('.reliquary-wear');
    b.textContent=onBearer?(bearer===wearer?'Take it off':'Take it back')
      :bearer===wearer?(h.holder===wearer?'Wear it':'Take it back and wear it')
      :'Give it to '+nameOf(bearer);
    b.disabled=!onBearer&&full;
    b.title=b.disabled?nameOf(bearer)+(bearer===wearer?' wear':' wears')+' all '+slots+'. Take one off first.':'';
  }
  function draw(){bearers();summary();list();detail();}
  $('.reliquary-wear').onclick=()=>{
    const h=chosen&&entry(chosen);
    if(!h)return;
    try{
      if(h.worn&&h.holder===bearer){
        if(bearer===wearer)unequip(save,wearer,chosen);
        else takeBack(save,bearer,wearer,chosen);
      }else if(h.holder===bearer)equip(save,bearer,chosen);
      else passArtifact(save,h.holder,bearer,chosen);
    }catch(e){toast(e.message);return;}
    store.write(save);draw();onChange();
  };
  $('.reliquary-done').onclick=()=>dialog.close();
  dialog.addEventListener('close',()=>{if(!dialog.open)viewer?.stop();});
  return {
    open(){
      if(chosen&&!entry(chosen))chosen=null;
      chosen??=artifactsOf(save,wearer).equipped[0]??held()[0]?.id??null;
      draw();dialog.showModal();
      dialog.querySelector('[aria-selected=true]')?.focus();
    }
  };
}
