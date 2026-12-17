// The title screen. It opens the save slots without picking one, so nothing
// is created until the player chooses Continue, a save, or a new character.
// The roster is read from fighters, never kept here, so every character
// Codex adds can be chosen as a body the moment it lands.
import { openSlots } from '../platform/slots.mjs';
import { createSaveStore, keys } from '../platform/storage.mjs';
import { createShell, textSizes } from '../platform/shell.mjs';
import { createInput, prompt } from '../platform/input.mjs';
import { fighters } from '../encounter.mjs';

const find=id=>document.getElementById(id);
const slots=openSlots();
const settings=await createSaveStore(slots.settings,{flushMs:0});
const shell=createShell({storage:settings});
const input=createInput();

const groups=[['origins','Origins'],['people','Factionless'],['cast','Cast'],['register','Registers'],['enemies','March beasts'],['mutants','The Washhouse Kin'],['bosses','Bosses'],['bestiary','Field guide']];
const groupName=Object.fromEntries(groups);
const places={yard:'The Sill Yard',dungeon:'Dungeon floor',hub:'March map',journal:'Field journal',lab:'Atmosphere lab'};
const bodyName=id=>fighters[id]?.name??id;
// A painting where the site has one: the archive's, then the roster's.
const portraitsOf=id=>[
  fighters[id]?.key&&`../../models/portraits/${fighters[id].key.replace('/','-')}.webp`,
  `../../march-roster/portraits/${id}.webp`,
].filter(Boolean);

function playtime(ms){
  const minutes=Math.floor(ms/60000),hours=Math.floor(minutes/60);
  return hours?`${hours} h ${minutes%60} min`:`${minutes} min`;
}
function when(t){return new Date(t).toLocaleDateString(undefined,{day:'numeric',month:'short',year:'numeric'});}
function describe(meta){
  const parts=[bodyName(meta.body),playtime(meta.playtimeMs),places[meta.location]??meta.location];
  return parts.join(' · ');
}
const play=id=>{slots.choose(id).then(()=>shell.go('courtyard',{slot:id}));};

// One screen shows at a time. Focus moves to its first control, so a pad
// or keyboard can drive every screen without a pointer.
let screen='menu';
function show(name){
  screen=name;document.body.dataset.screen=name;
  for(const el of document.querySelectorAll('.screen'))el.hidden=el.id!==(name==='load'?'saves':name);
  if(name==='menu')refreshMenu();
  if(name==='load')refreshSaves();
  if(name==='settings')refreshSettings();
  if(name==='new')openBuilder();
  requestAnimationFrame(()=>focusables()[0]?.focus());
  paintPrompts();
}
const focusables=()=>[...document.querySelectorAll('.screen:not([hidden]) :is(button,input,[role=option]):not([disabled]):not([hidden])')]
  .filter(el=>el.offsetParent!==null&&!el.closest('[hidden]'));

async function refreshMenu(){
  const list=await slots.list(),last=await slots.last();
  const lastMeta=list.find(m=>m.id===last)??list[0];
  find('continue').disabled=!lastMeta;
  find('continue-note').textContent=lastMeta?(lastMeta.name&&lastMeta.name!==bodyName(lastMeta.body)?lastMeta.name+' · ':'')+describe(lastMeta):'No saves yet';
  find('load').disabled=!list.length;
  find('load-note').textContent=list.length?`${list.length} ${list.length===1?'save':'saves'}`:'';
  find('quit').hidden=!shell.features.quit;
  if(document.activeElement?.disabled)focusables()[0]?.focus();
}

async function refreshSaves(){
  const list=await slots.list(),cap=await slots.cap();
  find('saves-room').textContent=Number.isFinite(cap)?`${list.length} of ${cap} saves in use on this ${shell.platform==='web'?'browser':'system'}.`:`${list.length} saves.`;
  const ol=find('slot-list');ol.replaceChildren();
  for(const meta of list){
    const li=document.createElement('li');
    const text=document.createElement('div');
    text.innerHTML='<div class="who"></div><div class="what"></div>';
    text.querySelector('.who').textContent=meta.name??bodyName(meta.body);
    text.querySelector('.what').textContent=`${describe(meta)} · last played ${when(meta.updatedAt)}`;
    const go=button('Play',()=>play(meta.id),'primary');
    const del=button('Delete',()=>{
      const ask=document.createElement('div');ask.className='confirm';
      ask.textContent=`Delete ${meta.name??bodyName(meta.body)}? Its growth, gear, stash and progress go with it, and this cannot be undone.`;
      const yes=button('Delete for good',async()=>{await slots.remove(meta.id);await refreshSaves();(focusables()[0])?.focus();});
      const no=button('Keep',()=>{ask.remove();del.focus();});
      ask.append(yes,no);li.append(ask);no.focus();
    });
    li.append(text,go,del);ol.append(li);
  }
  if(!list.length){const li=document.createElement('li');li.textContent='No saves yet.';ol.append(li);}
}
function button(label,fn,cls){
  const b=document.createElement('button');b.type='button';if(cls)b.className=cls;
  b.innerHTML='<span></span>';b.firstChild.textContent=label;b.addEventListener('click',fn);return b;
}

function refreshSettings(){
  const row=find('text-sizes');row.replaceChildren();
  for(const size of textSizes){
    const b=button(`${Math.round(size*100)}%`,()=>{shell.setTextScale(size);settings.flush();refreshSettings();});
    b.setAttribute('aria-pressed',String(shell.textScale===size));row.append(b);
  }
  const fs=find('fullscreen');fs.hidden=!shell.features.fullscreen;
  find('fullscreen-note').textContent=shell.fullscreen?'On':'Off';
}
find('fullscreen').addEventListener('click',async()=>{await shell.setFullscreen(!shell.fullscreen);setTimeout(refreshSettings,200);});

// The builder. Bodies are grouped the way the duel ring groups them, and
// the search matches name, people and region.
let chosen='bell-warden',built=false;
function openBuilder(){
  if(!built){buildRoster();built=true;}
  find('make-error').textContent='';
  pick(chosen);
}
function buildRoster(){
  const box=find('bodies');
  const order=[['',''],...groups];
  for(const [id,label] of order){
    const members=Object.entries(fighters).filter(([,f])=>(f.group??'')===id);
    if(!members.length)continue;
    if(label){const h=document.createElement('h4');h.textContent=label;box.append(h);}
    for(const [key,f] of members){
      const row=document.createElement('div');
      row.setAttribute('role','option');row.tabIndex=-1;row.dataset.body=key;
      row.dataset.search=[f.name,f.region,groupName[f.group]].filter(Boolean).join(' ').toLowerCase();
      row.innerHTML='<span></span><span></span>';
      row.firstChild.textContent=f.name;row.lastChild.textContent=f.region??'';
      row.addEventListener('click',()=>pick(key));
      box.append(row);
    }
  }
  find('search').addEventListener('input',e=>{
    const q=e.target.value.trim().toLowerCase();
    for(const row of box.querySelectorAll('[role=option]'))row.hidden=Boolean(q)&&!row.dataset.search.includes(q);
    for(const h of box.querySelectorAll('h4')){
      let n=h.nextElementSibling,any=false;
      while(n&&n.tagName!=='H4'){if(!n.hidden)any=true;n=n.nextElementSibling;}
      h.hidden=!any;
    }
  });
}
function pick(key){
  const named=find('name');
  if(!named.value||named.value===bodyName(chosen))named.value=bodyName(key);
  chosen=key;
  for(const row of find('bodies').querySelectorAll('[role=option]'))row.setAttribute('aria-selected',String(row.dataset.body===key));
  const f=fighters[key];
  find('body-name').textContent=f.name;
  find('body-group').textContent=groupName[f.group]??'The Sill Yard';
  find('body-region').textContent=f.region??'';
  const frame=find('portrait'),sources=portraitsOf(key);
  frame.replaceChildren();frame.classList.add('empty');
  const img=new Image();img.alt='';
  img.onload=()=>{if(chosen===key)frame.classList.remove('empty');};
  img.onerror=()=>{if(sources.length)img.src=sources.shift();};
  img.src=sources.shift();frame.append(img);
}
find('make').addEventListener('submit',async e=>{
  e.preventDefault();
  const name=find('name').value.trim()||bodyName(chosen);
  const made=await slots.create({name,body:chosen,entries:{[keys.player]:chosen}});
  if(!made.ok){find('make-error').textContent=made.reason;return;}
  play(made.id);
});

document.addEventListener('click',e=>{
  const go=e.target.closest('[data-go]')?.dataset.go;
  if(!go)return;
  if(go==='continue')slots.last().then(async id=>play(id??(await slots.list())[0].id));
  else if(go==='quit')shell.quit();
  else show(go);
});

// Pads and keys: up and down walk the controls, confirm presses, back
// returns to the menu. In the roster list, up and down also pick the body.
function paintPrompts(){
  const d=input.device,k=a=>`<kbd>${prompt(d,a)}</kbd>`;
  find('prompts').innerHTML=`<span>${k('move')}Choose</span><span>${k('confirm')}Select</span>`+(screen==='menu'?'':`<span>${k('back')}Back</span>`);
}
let device=input.device;
function frame(){
  const {pressed}=input.poll();
  if(input.device!==device){device=input.device;paintPrompts();}
  const list=focusables(),at=list.indexOf(document.activeElement);
  if(pressed.has('down')||pressed.has('up')){
    const step=pressed.has('down')?1:-1;
    const next=list[(at+step+list.length)%list.length]??list[0];
    next?.focus();next?.scrollIntoView({block:'nearest'});
    if(next?.dataset.body)pick(next.dataset.body);
  }
  if(pressed.has('confirm')&&document.activeElement&&document.activeElement!==document.body){
    if(document.activeElement.dataset.body)find('name').focus();
    else document.activeElement.click();
  }
  if(pressed.has('back')&&screen!=='menu')show('menu');
  requestAnimationFrame(frame);
}
show('menu');
requestAnimationFrame(frame);
