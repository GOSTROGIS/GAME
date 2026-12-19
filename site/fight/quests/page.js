import { storage, character } from '../platform/boot.mjs';
import { createStore, progressFor } from '../save.mjs';
import { fighters } from '../encounter.mjs';
import { standing, stepOf, isDone, layers } from './engine.mjs';
import { catalogue, loadRecord, saveRecord, syncWithMap, answer } from './book.mjs';
import { acts, allRoutes, routeQuest } from './story.mjs';
import { regionsOrder } from './side.mjs';
import { puzzleById } from './puzzles.mjs';
import { createMusic, scenes } from '../music.mjs';

// The quest book for the save's own character. ?quest= opens one quest.
const params=new URLSearchParams(location.search);
const $=id=>document.getElementById(id);
const store=createStore(storage);
const save=store.load();
createMusic({storage}).play(scenes.book);
const fighter=character;
const book=catalogue();
let rec=loadRecord(storage,fighter);
if(syncWithMap(rec,progressFor(save,fighter)))saveRecord(storage,fighter,rec);

let tab='story',selected=params.get('quest')??null,graphGroup='story';

const nameOf=id=>fighters[id]?.name??id;
const el=(tag,props={},...kids)=>{const e=document.createElement(tag);Object.assign(e,props);e.append(...kids);return e;};
const mark={done:'✓',open:'◆',locked:'·'};

function tally(){
  const all=[...book.values()],done=all.filter(q=>isDone(rec,q.id));
  const story=all.filter(q=>q.kind==='story'&&q.steps[0].do==='floor');
  const side=all.filter(q=>q.kind==='side');
  $('tally').textContent=`${fighters[fighter]?.name??'You'} · story ${story.filter(q=>isDone(rec,q.id)).length} of ${story.length} · side quests ${side.filter(q=>isDone(rec,q.id)).length} of ${side.length}`;
}

function questButton(q){
  const s=standing(book,rec,q.id);
  const b=el('button',{type:'button',className:'quest '+s},
    el('span',{className:'mark',textContent:mark[s]}),
    el('span',{textContent:s==='locked'&&q.kind==='side'?'A quest not yet offered':q.title}),
    el('span',{className:'where',textContent:q.region??''}));
  if(q.id===selected)b.setAttribute('aria-current','true');
  b.addEventListener('click',()=>{selected=q.id;render();});
  return b;
}

function storyList(){
  const out=[];
  for(const a of acts){
    const g=el('div',{className:'group'},el('h2',{textContent:a.act.name}),el('p',{textContent:a.act.lore}));
    for(const r of allRoutes.filter(x=>x.act===a.act.id)){
      g.append(el('p',{className:'kicker',textContent:r.name+' · '+r.region}));
      for(const q of book.values())if(q.kind==='story'&&q.route===r.id)g.append(questButton(q));
    }
    out.push(g);
  }
  return out;
}

function sideList(){
  const by=new Map();
  for(const q of book.values())if(q.kind==='side')(by.get(q.region)??by.set(q.region,[]).get(q.region)).push(q);
  if(!by.size)return [el('p',{textContent:'Nobody on the march has asked you for anything yet.'})];
  return regionsOrder.filter(r=>by.has(r)).map(r=>{
    const qs=by.get(r),open=qs.filter(q=>standing(book,rec,q.id)!=='locked');
    const g=el('div',{className:'group'},el('h2',{textContent:r}),el('p',{textContent:`${qs.filter(q=>isDone(rec,q.id)).length} of ${qs.length} done`}));
    for(const q of open)g.append(questButton(q));
    if(open.length<qs.length)g.append(el('p',{className:'where',textContent:(qs.length-open.length)+' more wait on other quests.'}));
    return g;
  });
}

function scene(lines){
  return el('div',{className:'scene'},...lines.map(([who,line])=>el('p',{},el('b',{textContent:who}),line)));
}

const stepText=s=>{
  switch(s.do){
    case 'floor':return `Clear ${allRoutes.find(r=>r.id===s.route)?.floors[s.floor]?.name??'the floor'}`;
    case 'route':return `Finish ${allRoutes.find(r=>r.id===s.route)?.name??s.route}`;
    case 'win':return `Win ${s.count>1?s.count+' fights':'a fight'}`+(s.opponent?' against '+nameOf(s.opponent):'')+(s.region?' in '+s.region:'');
    case 'timed':return `Beat ${s.opponent?nameOf(s.opponent):'a foe'}${s.region?' in '+s.region:''} inside ${s.seconds} seconds`;
    case 'descend':return `Clear a descent floor at depth ${s.depth.toLocaleString('en')} or deeper`+(s.region?' in '+s.region:'');
    case 'clear':return `Clear ${s.count} floors`+(s.region?' in '+s.region:'');
    case 'recruit':return s.id?`Win ${nameOf(s.id)} to your side`:`Gain ${s.count} followers`;
    case 'artifact':return `Find ${s.count} artifacts`;
    case 'escort':return `Clear ${s.floors} floors with ${nameOf(s.id)} walking with you`;
    case 'visit':return `Walk to ${s.region} on the March map`;
    case 'puzzle':return `Solve ${puzzleById(s.puzzle)?.title??'the puzzle'} at the puzzle table`;
    case 'choose':return 'Decide';
  }
};

function detail(){
  const d=$('detail');d.replaceChildren();
  const q=selected&&book.get(selected);
  if(!q){d.append(el('p',{className:'lore',textContent:'Choose a quest to read it.'}));return;}
  const s=standing(book,rec,q.id);
  d.append(el('p',{className:'kicker',textContent:(q.kind==='story'?'Story':'Side quest')+' · '+(q.region??'')+(q.giver?' · '+nameOf(q.giver):'')}));
  if(s==='locked'&&q.kind==='side'){d.append(el('h2',{textContent:'Not yet offered'}),el('p',{className:'lore',textContent:'Someone will ask once you have done what opens it.'}));return;}
  d.append(el('h2',{textContent:q.title}));
  if(q.lore)d.append(el('p',{className:'lore',textContent:q.lore}));
  if(q.before?.length&&s!=='locked')d.append(scene(q.before));
  const at=stepOf(rec,q);
  d.append(el('ol',{},...q.steps.map((st,i)=>el('li',{className:s==='done'||i<at.index?'past':i===at.index&&s==='open'?'now':'',
    textContent:stepText(st)+(i===at.index&&s==='open'&&at.need>1?` (${at.count} of ${at.need})`:'')}))));
  if(s==='open'&&at.step?.do==='choose'){
    d.append(el('p',{textContent:q.choice.prompt}));
    const box=el('div',{className:'choice'});
    for(const o of q.choice.options){
      const b=el('button',{type:'button',textContent:o.label});
      b.addEventListener('click',()=>{answer(storage,fighter,q.id,o.id,{save,store});rec=loadRecord(storage,fighter);render();});
      box.append(b);
    }
    d.append(box);
  }
  if(s==='open'&&at.step?.do==='puzzle'){
    const a=el('a',{className:'solve',href:'puzzle/?'+new URLSearchParams({id:at.step.puzzle,quest:q.id}),textContent:'Go to the puzzle table'});
    d.append(el('p',{},a));
  }
  if(s==='done'){
    const picked=q.choice?.options.find(o=>o.id===rec.choices[q.id]);
    if(picked)d.append(el('p',{className:'reward',textContent:'You chose: '+picked.label}),scene(picked.after??[]));
    if(q.after?.length)d.append(scene(q.after));
  }
  const r=q.reward??{},bits=[];
  if(r.marks)bits.push(r.marks.toLocaleString('en')+' marks');
  if(r.artifact)bits.push('an artifact');
  if(r.recruit)bits.push(nameOf(r.recruit)+' joins you');
  if(r.title)bits.push('the title '+r.title);
  if(q.kind==='story'&&q.steps[0].do==='floor'&&q.id.endsWith(':'+allRoutes.find(x=>x.id===q.route)?.floors.length))bits.push('the route’s artifact');
  if(bits.length)d.append(el('p',{className:'reward',textContent:'Reward: '+bits.join(', ')}));
  if(s==='open'&&q.steps[at.index]?.do==='floor'){
    const route=q.steps[at.index].route;
    d.append(el('p',{className:'lore',textContent:'Walk out to '+allRoutes.find(x=>x.id===route).region+' on the March map and take the story way there.'}));
  }
}

// A route on the map is open as soon as its first floor is.
function routeStanding(id){
  if(!book.has(id))return 'locked';
  const q=book.get(id);
  if(q.kind!=='story'||!id.startsWith('story:')||id.split(':').length!==2)return standing(book,rec,id);
  if(isDone(rec,id))return 'done';
  const r=allRoutes.find(x=>routeQuest(x.id)===id);
  return r.floors.some((f,i)=>standing(book,rec,id+':'+(i+1))!=='locked')?'open':'locked';
}

// The quest map: story routes act by act, or one region's side quests.
// Columns are depth from the first quest, so every quest sits to the right
// of what opens it.
function graph(){
  const filter=$('graph-filter');filter.replaceChildren();
  const groups=['story',...regionsOrder.filter(r=>[...book.values()].some(q=>q.kind==='side'&&q.region===r))];
  for(const g of groups){
    const b=el('button',{type:'button',textContent:g==='story'?'The story':g});
    b.setAttribute('aria-pressed',String(g===graphGroup));
    b.addEventListener('click',()=>{graphGroup=g;graph();});
    filter.append(b);
  }
  const nodes=graphGroup==='story'
    ?allRoutes.map(r=>({id:routeQuest(r.id),label:r.name,ups:[...r.requires,...r.any].map(routeQuest),lane:r.act}))
    :[...book.values()].filter(q=>q.kind==='side'&&q.region===graphGroup).map(q=>({id:q.id,label:q.title,
      ups:[...(q.requires??[]),...(q.any??[])].filter(x=>book.get(x)?.region===graphGroup||book.get(x)?.kind==='story'),lane:graphGroup}));
  const ids=new Set(nodes.map(n=>n.id));
  for(const n of nodes)for(const u of n.ups)if(!ids.has(u)){const q=book.get(u);ids.add(u);nodes.push({id:u,label:(q?.kind==='story'?'Story: ':'')+(q?.title??u),ups:[],lane:'outside'});}
  const local=new Map(nodes.map(n=>[n.id,{requires:n.ups.filter(u=>ids.has(u))}]));
  const depth=layers(local);
  const W=210,H=44,GX=60,GY=14;
  const cols=new Map();
  for(const n of nodes){const c=depth.get(n.id);(cols.get(c)??cols.set(c,[]).get(c)).push(n);}
  const pos=new Map();
  for(const [c,list] of cols)list.forEach((n,i)=>pos.set(n.id,{x:20+c*(W+GX),y:20+i*(H+GY)}));
  const width=20+(Math.max(...cols.keys())+1)*(W+GX),height=20+Math.max(...[...cols.values()].map(l=>l.length))*(H+GY);
  const svg=$('graph-svg');svg.replaceChildren();
  svg.setAttribute('width',width);svg.setAttribute('height',height);svg.setAttribute('viewBox',`0 0 ${width} ${height}`);
  svg.setAttribute('aria-label','Quest map, '+(graphGroup==='story'?'the story':graphGroup));
  const NS='http://www.w3.org/2000/svg',mk=(t,a)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e;};
  for(const n of nodes)for(const u of n.ups){
    const a=pos.get(u),b=pos.get(n.id);if(!a||!b)continue;
    const x1=a.x+W,y1=a.y+H/2,x2=b.x,y2=b.y+H/2;
    svg.append(mk('path',{d:`M${x1},${y1} C${x1+GX/2},${y1} ${x2-GX/2},${y2} ${x2},${y2}`,class:'edge'+(isDone(rec,u)?' lit':'')}));
  }
  for(const n of nodes){
    const p=pos.get(n.id),s=routeStanding(n.id);
    const g=mk('g',{class:'node '+s,transform:`translate(${p.x},${p.y})`,tabindex:'0',role:'button'});
    const q=book.get(n.id);
    const label=s==='locked'&&q?.kind==='side'?'Not yet offered':n.label;
    g.append(mk('rect',{width:W,height:H,rx:0}));
    const t=mk('text',{x:10,y:H/2+5});t.textContent=(mark[s]+' '+label).slice(0,30);g.append(t);
    const title=mk('title',{});title.textContent=label;g.append(title);
    const pick=()=>{if(!book.has(n.id))return;selected=n.id;detail();};
    g.addEventListener('click',pick);g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();pick();}});
    svg.append(g);
  }
}

function render(){
  tally();
  for(const b of document.querySelectorAll('#tabs button'))b.setAttribute('aria-selected',String(b.dataset.tab===tab));
  $('list').hidden=tab==='map';$('graph').hidden=tab!=='map';
  if(tab==='map')graph();
  else $('list').replaceChildren(...(tab==='story'?storyList():sideList()));
  detail();
}
for(const b of document.querySelectorAll('#tabs button'))b.addEventListener('click',()=>{tab=b.dataset.tab;render();});
if(selected&&book.get(selected)?.kind==='side')tab='side';
render();
window.questBook={get record(){return rec;},book,render};
