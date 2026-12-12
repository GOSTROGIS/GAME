const dialog=document.querySelector('#model-dialog');
const status=dialog.querySelector('[role=status]');
const stage=dialog.querySelector('.model-stage');
let job,rotate;
dialog.addEventListener('close',()=>{ job?.abort();rotate=undefined; });
dialog.querySelector('[data-close]').addEventListener('click',()=>dialog.close());
for(const control of dialog.querySelectorAll('[data-camera]'))control.addEventListener('click',()=>rotate?.(control.dataset.camera));
for(const open of document.querySelectorAll('[data-open-model]')){
  open.addEventListener('click',async()=>{
    job?.abort();const controller=new AbortController();job=controller;
    const card=open.closest('article');const link=card.querySelector('[data-model-file]');
    dialog.querySelector('h2').textContent=card.querySelector('h2').textContent;
    const yard=dialog.querySelector('[data-yard-link]');
    yard.hidden=!card.dataset.yard;
    if(yard.hidden)yard.removeAttribute('href');
    else yard.href=card.dataset.yard;
    const download=dialog.querySelector('[data-download]');download.href=link.href;
    for(const c of dialog.querySelectorAll('[data-camera]'))c.disabled=true;
    status.textContent='Loading 3D model…';dialog.showModal();
    try{
      const {showModel}=await import('./viewer.js');
      controller.signal.throwIfAborted();
      const nextRotate=await showModel(stage,{key:card.dataset.key,beast:card.dataset.beast==='1',url:link.href,bytes:Number(link.dataset.bytes),sha256:link.dataset.sha256},controller.signal);
      if(controller.signal.aborted)return;
      rotate=nextRotate;
      for(const c of dialog.querySelectorAll('[data-camera]'))c.disabled=false;
      status.textContent='Drag to orbit. Scroll or pinch to zoom.';
    }catch(error){
      if(!controller.signal.aborted)status.textContent='3D preview unavailable. You can download the GLB below.';
    }
  });
}
const search=document.querySelector('#model-search'), roster=document.querySelector('#model-roster'),family=document.querySelector('#model-family'),review=document.querySelector('#model-review');
const spoilers=document.querySelector('#model-spoilers');
const cards=Array.from(document.querySelectorAll('[data-model-card]'));
const result=document.querySelector('#model-results');
function update(){
  const query=search.value.trim().toLocaleLowerCase();
  let visible=0;
  for(const card of cards){
    const d=card.dataset;
    card.hidden=!((d.spoiler!=='1'||spoilers.checked)&&d.name.includes(query)&&(!roster.value||d.roster===roster.value)&&(!family.value||d.family===family.value)&&(!review.value||d[review.value]==='1'));
    if(!card.hidden)visible++;
  }
  result.textContent=visible+' of '+cards.length+' models';
}
for(const el of [search,roster,family,review,spoilers])el.addEventListener('input',update);
const params=new URLSearchParams(location.search);
if(params.get('review')==='studio')review.value='studio';
review.addEventListener('change',()=>{
  const url=new URL(location.href);
  if(review.value==='studio')url.searchParams.set('review','studio');
  else url.searchParams.delete('review');
  history.replaceState(null,'',url);
});
const entry=params.get('entry');
const selected=entry&&cards.find(c=>c.dataset.key===entry);
if(selected)search.value=selected.querySelector('h2').textContent;
update();
