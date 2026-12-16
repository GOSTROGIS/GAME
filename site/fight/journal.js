// Inlined into fight/journal/index.html as a module script, so these
// imports resolve from that page.
import '../platform/boot.mjs';
import { gameStorage } from '../platform/storage.mjs';
(() => {
  const byId=id=>document.getElementById(id);
  const select=byId('place'),pages=Array.from(document.querySelectorAll('article'));
  const params=new URLSearchParams(location.search);
  const read=key=>{try{return gameStorage()?.getItem(key)??null;}catch{return null;}};
  const id=params.get('player')||read('hollow-march:yard-player:v1')||'bell-warden';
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
  for(const a of document.querySelectorAll('.paths a,.duel,#back')){
    const url=new URL(a.href);
    url.searchParams.set('player',id);
    if(a.id==='back'&&params.has('dungeon'))url.searchParams.set('dungeon',params.get('dungeon'));
    a.href=url;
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
  byId('traveller').textContent=id.replace(/[-_]/g,' ').replace(/\b\w/g,c=>c.toUpperCase())+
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
