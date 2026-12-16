import { createStore, progressFor } from '../save.mjs';
import { openNodes, openRoutes } from '../sim/map.mjs';
import { createInput, prompt } from '../platform/input.mjs';
import { layoutFor, nodeAt, stepToward, drawMap, readPalette } from './map-view.mjs';

// The March map. ?fighter= picks whose progress is shown (the Bell Warden by
// default), ?at= puts the walker on a node, as when returning from a floor.
// shot=1 draws only when window.march.frame(t) is called, for tests.
const params=new URLSearchParams(location.search);
const shot=params.has('shot');
const fighter=params.get('fighter')??'bell-warden';
const $=id=>document.getElementById(id);

function memoryStorage(){
  const m=new Map();
  return {get length(){return m.size;},key:i=>[...m.keys()][i]??null,getItem:k=>m.has(k)?m.get(k):null,setItem:(k,v)=>{m.set(k,String(v));},removeItem:k=>{m.delete(k);}};
}
const storage=(()=>{try{localStorage.getItem('hollow-march');return localStorage;}catch{return memoryStorage();}})();
const store=createStore(storage);
const save=store.load();
const progress=progressFor(save,fighter);

const map=await fetch('../data/map.json').then(r=>r.json());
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
function resize(){
  dpr=Math.min(2,devicePixelRatio||1);
  canvas.width=Math.round(innerWidth*dpr);canvas.height=Math.round(innerHeight*dpr);
  L=layoutFor(map,canvas.width,canvas.height);
}
addEventListener('resize',resize);resize();

const input=createInput();
const panel=$('node');
const panelOpen=()=>!panel.hidden;

function describe(id){
  const n=byId.get(id);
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
  const routes=openRoutes(map,progress,n.id);
  for(const route of routes)
    add((progress.routes.includes(route)?'Walk again: ':'Story: ')+route.replace(/-/g,' '),
      ()=>go(`../dungeon/?route=${route}&floor=0&seed=${runSeed()}&from=map&at=${back}&fighter=${fighter}`));
  if(n.routes.length>routes.length)add('A sealed way. Finish '+routes.at(-1).replace(/-/g,' ')+' to find it.',()=>{}).disabled=true;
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
  if(pressed.has('back')){go('../');return;}
  if(pressed.has('confirm')&&walker.k>=1){openPanel();return;}
  if(walker.k<1)return;
  for(const dir of ['left','right','up','down'])
    if(pressed.has(dir)){walkTo(stepToward(map,open,selected,dir));break;}
}

function render(t){
  drawMap(ctx,{map,L,relief,open,cleared,selected,walker,t,palette,dpr});
}

describe(selected);showPrompts();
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
