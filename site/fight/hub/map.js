import { storage, shell, character } from '../platform/boot.mjs';
import { createStore, progressFor } from '../save.mjs';
import { openNodes, openRoutes } from '../sim/map.mjs';
import { createInput, prompt } from '../platform/input.mjs';
import { layoutFor, nodeAt, stepToward, drawMap, readPalette } from './map-view.mjs';
import { activeFollowers } from '../followers.mjs';
import { fighters } from '../encounter.mjs';
import { battleStats } from '../stats.mjs';
import { readGrowth } from '../growth-store.mjs';
import { withStory, routeById } from '../quests/story.mjs';
import { createMusic, scenes } from '../music.mjs';
import { loadRecord, saveRecord, syncWithMap, routeDone, report } from '../quests/book.mjs';

// The March map shows the save's own character's progress. ?at= puts the
// walker on a node, as when returning from a floor.
// shot=1 draws only when window.march.frame(t) is called, for tests.
const params=new URLSearchParams(location.search);
const shot=params.has('shot');
const fighter=character;
const $=id=>document.getElementById(id);

// The save store from platform/boot.mjs: localStorage on the web, files on
// desktop, memory when the browser refuses storage.
const store=createStore(storage);
const save=store.load();
createMusic({storage}).play(scenes.map);
const progress=progressFor(save,fighter);

// The followers walking with this character, so the March tells the same
// story as the yard and the dungeon. Set before the first layout, which
// measures the header.
const company=activeFollowers(save).filter(f=>Object.hasOwn(fighters,f.id)).map(f=>
  fighters[f.id].name+' · level '+battleStats(f.id,{growth:readGrowth(storage,f.id),controlled:true}).level);
$('company').textContent=company.length?'With you: '+company.join(', '):'';
$('company').hidden=!company.length;

const map=withStory(await fetch('../data/map.json').then(r=>r.json()));
// The quest book decides which story routes count as finished: a route that
// ends in a choice waits for it.
const questRecord=loadRecord(storage,fighter);
if(syncWithMap(questRecord,progress))saveRecord(storage,fighter,questRecord);
const finished=routeDone(questRecord,progress);
const relief=new Image();relief.src='relief.webp';
const palette=readPalette(getComputedStyle(document.documentElement));
const open=openNodes(map,progress),cleared=new Set(progress.cleared);
const byId=new Map(map.nodes.map(n=>[n.id,n]));
const numerals=['I','II','III','IV'];

// The walker starts where the page was told, or on the last node cleared.
let selected=[params.get('at'),progress.cleared.at(-1),map.start].find(id=>id&&open.has(id));
let walker={from:selected,to:selected,k:1};

const canvas=$('relief-map'),ctx=canvas.getContext('2d');
let L,dpr=1;
// The free area for the map: below the title block, above the prompt bar,
// inside the title-safe inset, measured from the page in canvas pixels.
function resize(){
  dpr=Math.min(2,devicePixelRatio||1);
  canvas.width=Math.round(innerWidth*dpr);canvas.height=Math.round(innerHeight*dpr);
  // Measured with the longest region name in the title, so walking between
  // regions never moves the map.
  const title=$('title'),shown=title.textContent;
  title.textContent=map.nodes.reduce((a,n)=>n.id.length>a.length?n.id:a,'');
  const head=title.closest('header').getBoundingClientRect(),foot=$('prompts').getBoundingClientRect();
  title.textContent=shown;
  const safe=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hud-gutter'))||24;
  const readScale=shell.uiScale*shell.textScale;
  L=layoutFor(map,canvas.width,canvas.height,{
    top:(head.bottom+safe*.5)*dpr,bottom:(innerHeight-foot.top+safe*.5)*dpr,
    left:Math.max(safe,innerWidth*.025)*dpr,right:Math.max(safe,innerWidth*.025)*dpr,
    // Room for one name beside the map. On a phone that would take most of
    // the width, so it is capped at two fifths and names turn inward instead.
    label:Math.min(230*readScale,(innerWidth-2*Math.max(safe,innerWidth*.025))*.4)*dpr,
  });
}
addEventListener('resize',resize);
shell.onScale(resize);
shell.onPixelRatio(resize);

const input=createInput();
const panel=$('node');
const panelOpen=()=>!panel.hidden;

// Standing on a node is a visit, for the quests that send you somewhere.
const visited=new Set();
function describe(id){
  const n=byId.get(id);
  if(!visited.has(id)){visited.add(id);
    const done=report(storage,fighter,{type:'visit',region:id},{save,store}).filter(d=>d.quest.kind==='side');
    if(done.length)$('prompts').textContent='Quest done: '+done.map(d=>d.quest.title).join('; ');}
  $('title').textContent=n.id;
  $('subtitle').textContent='Tier '+numerals[n.tier-1]+(cleared.has(id)?' · cleared':'')+(n.mouths?' · '+(n.mouths.length>1?n.mouths.length+' dungeon mouths':'dungeon mouth'):'');
}

const runSeed=()=>Math.floor(Date.now()%1e6);
function go(url){location.href=url;}
function openPanel(){
  const n=byId.get(selected);
  $('node-tier').textContent='Tier '+numerals[n.tier-1]+(cleared.has(n.id)?' · cleared':'');
  $('node-name').textContent=n.id;
  $('node-places').textContent=n.settlements.join(' · ');
  $('node-mouth').textContent=(n.mouths??[]).map(m=>(m.name===m.mouth?'The '+m.name:'The '+m.name+' dungeon at '+m.mouth)+' runs at tier '+m.band+'.').join(' ');
  const actions=$('node-actions');actions.replaceChildren();
  const add=(label,fn,primary)=>{
    const b=document.createElement('button');b.type='button';b.textContent=label;
    if(primary)b.className='primary';
    b.addEventListener('click',fn);actions.append(b);return b;
  };
  const back=encodeURIComponent(n.id);
  add('Enter at tier '+numerals[n.tier-1],()=>go(`../dungeon/?region=${encodeURIComponent(n.id)}&tier=${n.tier}&seed=${runSeed()}&from=map&at=${back}&fighter=${fighter}`),true);
  const routes=openRoutes(map,progress,n.id,finished);
  // A story is set. The second button walks the same floors with every foe
  // rebuilt to the player's own rank.
  for(const route of routes){
    const name=routeById(route)?.name??route.replace(/-/g,' ');
    add((progress.routes.includes(route)?'Walk again: ':'Story: ')+name,
      ()=>go(`../dungeon/?route=${route}&floor=0&from=map&at=${back}&fighter=${fighter}`));
    add('Scaled to you: '+name,
      ()=>go(`../dungeon/?route=${route}&floor=0&scale=1&from=map&at=${back}&fighter=${fighter}`));
  }
  // Routes still sealed name what opens them.
  for(const id of n.routes.filter(r=>!routes.includes(r))){
    const r=routeById(id),wants=[...r.requires,...r.any].filter(x=>!finished(x)).map(x=>routeById(x).name);
    add('A sealed way. '+(wants.length?'Finish '+wants.join(r.any.length&&!r.requires.length?' or ':', ')+' to find it.':'It opens from the quest book.'),()=>{}).disabled=true;
  }
  add('Open the quest book',()=>go('../quests/'));
  add('Close',closePanel);
  panel.hidden=false;
  actions.querySelector('button').focus();
  showPrompts();
}
function closePanel(){panel.hidden=true;canvas.focus?.();showPrompts();}

function walkTo(id){
  if(!id||id===selected||!open.has(id))return;
  walker={from:selected,to:id,k:0};selected=id;describe(id);
}

function showPrompts(){
  const d=input.device,k=a=>`<kbd>${prompt(d,a)}</kbd>`;
  $('prompts').innerHTML=panelOpen()
    ?`<span>${k('move')}Choose</span><span>${k('confirm')}Go</span><span>${k('back')}Close</span>`
    :`<span>${k('move')}Walk</span><span>${k('confirm')}Region</span><span>${k('back')}Sill Yard</span>`;
}
let shownDevice=null;

// Pointer: tap a node to walk there, tap the selected node to open it.
canvas.addEventListener('pointerup',e=>{
  if(panelOpen()){closePanel();return;}
  const id=nodeAt(map,L,e.offsetX*dpr,e.offsetY*dpr,Math.max(34,L.scale*26));
  if(!id||!open.has(id))return;
  if(id===selected&&walker.k>=1){input.tap('confirm');return;}
  walkTo(id);input.tap('down');input.poll();
});

function step(dt){
  const {pressed,device}=input.poll();
  if(device!==shownDevice){shownDevice=device;showPrompts();}
  if(walker.k<1)walker.k=Math.min(1,walker.k+dt/.35);
  if(panelOpen()){
    const buttons=[...panel.querySelectorAll('button:not([disabled])')];
    const at=buttons.indexOf(document.activeElement);
    if(pressed.has('back'))closePanel();
    else if(pressed.has('confirm'))(buttons[at]??buttons[0])?.click();
    else if(pressed.has('down'))buttons[(at+1)%buttons.length]?.focus();
    else if(pressed.has('up'))buttons[(at-1+buttons.length)%buttons.length]?.focus();
    return;
  }
  if(pressed.has('back')){go('../courtyard/');return;}
  if(pressed.has('confirm')&&walker.k>=1){openPanel();return;}
  if(walker.k<1)return;
  for(const dir of ['left','right','up','down'])
    if(pressed.has(dir)){walkTo(stepToward(map,open,selected,dir));break;}
}

function render(t){
  drawMap(ctx,{map,L,relief,open,cleared,selected,walker,t,palette,dpr,readScale:shell.uiScale*shell.textScale});
}

describe(selected);showPrompts();resize();
let last=performance.now();
function loop(now){
  const dt=Math.min(.1,(now-last)/1000);last=now;
  step(dt);render(now/1000);
  requestAnimationFrame(loop);
}
await new Promise(r=>relief.complete?r():relief.addEventListener('load',r,{once:true}));
if(!shot)requestAnimationFrame(loop);

window.march={map,progress,open,cleared,get selected(){return selected;},walkTo,openPanel,closePanel,
  step,frame(t=0){walker.k=1;render(t);},panelOpen,input};
