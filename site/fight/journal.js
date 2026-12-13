(() => {
  const byId=id=>document.getElementById(id);
  const select=byId('place'),pages=Array.from(document.querySelectorAll('article'));
  const params=new URLSearchParams(location.search);
  const read=key=>{try{return localStorage.getItem(key);}catch{return null;}};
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
  for(const a of document.querySelectorAll('.paths a,#back')){
    const url=new URL(a.href);
    url.searchParams.set('player',id);
    if(a.id==='back'&&params.has('dungeon'))url.searchParams.set('dungeon',params.get('dungeon'));
    a.href=url;
  }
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
