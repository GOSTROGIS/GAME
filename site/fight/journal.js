// Inlined into fight/journal/index.html as a module script, so these
// imports resolve from that page.
// The save comes from boot, never from storage.mjs directly: this inlined
// script's imports are not version stamped, so a second copy of storage.mjs
// would read the old localStorage keys instead of the current save.
import { character, storage } from '../platform/boot.mjs';
import { createStore } from '../save.mjs';
import { activeFollowers } from '../followers.mjs';
import { fighters } from '../encounter.mjs';
(() => {
  const byId=id=>document.getElementById(id);
  const select=byId('place'),pages=Array.from(document.querySelectorAll('article'));
  const params=new URLSearchParams(location.search);
  const read=key=>{try{return storage.getItem(key)??null;}catch{return null;}};
  const id=params.get('player')||character;
  const key='hollow-march:yard-growth:v1'+(id==='bell-warden'?'':':'+id);
  let record;
  try{record=JSON.parse(read(key));}catch{}
  const visits=record?.mastery?.regions;
  const visited=new Set(Array.isArray(visits)?visits:[]);
  const unvisited=[];
  for(const [i,option] of Array.from(select.options).entries()){
    if(visited.has(option.value))option.textContent+=' ✓';
    else unvisited.push(i);
  }
  const wins=new Set(Array.isArray(record?.mastery?.foes)?record.mastery.foes:[]);
  const duels=Array.from(document.querySelectorAll('.duel'));
  const rivals=duels.filter(a=>!wins.has(a.dataset.foe));
  for(const a of duels){
    if(!wins.has(a.dataset.foe))continue;
    a.classList.add('won');
    a.textContent='✓ Rematch';
    a.setAttribute('aria-label',a.getAttribute('aria-label').replace('Challenge','Rematch'));
  }
  byId('defeated').textContent=(duels.length-rivals.length)+' / '+duels.length+' leaders beaten';
  byId('rival').disabled=!rivals.length;
  let previous;
  byId('rival').onclick=()=>{
    const start=previous&&previous.closest('article')===pages[select.selectedIndex]
      ?rivals.indexOf(previous)+1
      :rivals.findIndex(a=>pages.indexOf(a.closest('article'))>=select.selectedIndex);
    previous=rivals[start]??rivals[0];
    show(pages.indexOf(previous.closest('article')));
    previous.focus();
  };
  // The followers who walk with this character, as the yard's muster board
  // has them. Only the save's own character has a company.
  let company=[];
  try{if(id===character)company=activeFollowers(createStore(storage).load()).filter(f=>Object.hasOwn(fighters,f.id)).map(f=>fighters[f.id].name);}catch{}
  byId('traveller').textContent=id.replace(/[-_]/g,' ').replace(/\b\w/g,c=>c.toUpperCase())+
    (company.length?' · With you: '+company.join(', '):'')+
    ' · Win in Earned mode to mark a region and collect its discovery bonus.';
  byId('tally').textContent=(pages.length-unvisited.length)+' / '+pages.length+' visited';
  byId('unseen').disabled=!unvisited.length;
  function show(index){
    select.selectedIndex=(index+pages.length)%pages.length;
    pages.forEach((page,i)=>page.hidden=i!==select.selectedIndex);
    const url=new URL(location.href);
    url.searchParams.set('place',select.value);
    history.replaceState(null,'',url);
  }
  select.onchange=()=>show(select.selectedIndex);
  byId('prev').onclick=()=>show(select.selectedIndex-1);
  byId('next').onclick=()=>show(select.selectedIndex+1);
  byId('unseen').onclick=()=>show(unvisited.find(i=>i>select.selectedIndex)??unvisited[0]);
  show(Math.max(0,pages.findIndex(p=>p.dataset.place===params.get('place'))));
})();
