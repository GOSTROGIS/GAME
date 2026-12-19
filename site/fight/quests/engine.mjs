// Quests: the story routes cut into floors, and the side quests the march's
// people give. Pure rules over a catalogue and one character's quest record.
// Nothing here touches the page, the save or storage; quests/book.mjs does.
//
// A quest is
//   {id, kind:'story'|'side', title, region, giver?, act?, road?, chain?,
//    requires:[ids]   every one done first,
//    any:[ids]        some done first (a fork rejoining): need of them, default 1,
//    steps:[step],    done in order,
//    before:[[who,line]], after:[[who,line]],
//    choice?:{prompt, options:[{id,label,after?}]},
//    reward:{marks?, artifact?, recruit?, title?}}
//
// A step names one thing the game already does:
//   {do:'floor', route, floor}         clear that story floor
//   {do:'route', route}                finish a whole story route
//   {do:'win', count, opponent?, group?, region?, faction?}
//                                      win fights, earned, matching all given
//   {do:'descend', depth, region?}     clear a descent floor at that depth or deeper
//   {do:'clear', count, region?}       clear any floors
//   {do:'recruit', count, id?}         gain followers
//   {do:'artifact', count}             find artifacts on finished floors
//   {do:'escort', id, floors}          clear floors with that follower walking with you
//   {do:'timed', seconds, opponent?, region?}
//                                      win one fight inside the time
//   {do:'visit', region}               stand on that node of the March map
//   {do:'puzzle', puzzle}              solve the named puzzle in the quest book
//   {do:'choose'}                      answer the quest's choice in the quest book

export const stepKinds=Object.freeze(['floor','route','win','descend','clear','recruit','artifact','escort','timed','visit','puzzle','choose']);

export const emptyRecord=()=>({done:{},progress:{},choices:{},seen:[]});

export function checkRecord(r){
  if(!r||typeof r!=='object'||Array.isArray(r))return 'the quest record is not an object';
  for(const k of Object.keys(r))if(!['done','progress','choices','seen'].includes(k))return 'the quest record has an unknown field: '+k;
  if(!r.done||typeof r.done!=='object')return 'done is malformed';
  if(!r.progress||typeof r.progress!=='object')return 'progress is malformed';
  if(!r.choices||typeof r.choices!=='object')return 'choices is malformed';
  if(!Array.isArray(r.seen))return 'seen is malformed';
  for(const [id,p] of Object.entries(r.progress))
    if(!p||!Number.isInteger(p.step)||p.step<0||!Number.isInteger(p.count)||p.count<0)return 'progress of '+id+' is malformed';
  return null;
}

// Check a catalogue once, when it is built: unknown references, bad steps
// and cycles are content bugs, so they throw.
export function indexCatalogue(list){
  const byId=new Map();
  for(const q of list){
    if(!q||typeof q.id!=='string'||!q.id)throw Error('A quest has no id');
    if(byId.has(q.id))throw Error('Two quests share the id '+q.id);
    if(q.kind!=='story'&&q.kind!=='side')throw Error(q.id+' has an unknown kind');
    if(!Array.isArray(q.steps)||!q.steps.length)throw Error(q.id+' has no steps');
    for(const s of q.steps)if(!stepKinds.includes(s.do))throw Error(q.id+' has an unknown step '+s.do);
    if(q.steps.some(s=>s.do==='choose')&&!q.choice?.options?.length)throw Error(q.id+' asks a choice it does not offer');
    if(q.need!=null&&!(Number.isInteger(q.need)&&q.need>=1&&q.need<=(q.any?.length??0)))throw Error(q.id+' needs more of any than it lists');
    byId.set(q.id,q);
  }
  for(const q of list)for(const r of [...(q.requires??[]),...(q.any??[])])
    if(!byId.has(r))throw Error(q.id+' requires an unknown quest '+r);
  // Depth-first cycle check over requires and any.
  const state=new Map();
  const visit=(id,path)=>{
    if(state.get(id)==='done')return;
    if(state.get(id)==='open')throw Error('Quest cycle: '+[...path,id].join(' > '));
    state.set(id,'open');
    const q=byId.get(id);
    for(const r of [...(q.requires??[]),...(q.any??[])])visit(r,[...path,id]);
    state.set(id,'done');
  };
  for(const q of list)visit(q.id,[]);
  return byId;
}

export const isDone=(record,id)=>Object.hasOwn(record.done,id);

// Open: every requirement done, at least one of any done, and not itself done.
export function isOpen(byId,record,id){
  const q=byId.get(id);
  if(!q||isDone(record,id))return false;
  if((q.requires??[]).some(r=>!isDone(record,r)))return false;
  if(q.any?.length&&q.any.filter(r=>isDone(record,r)).length<(q.need??1))return false;
  return true;
}

export function openQuests(byId,record){
  return [...byId.keys()].filter(id=>isOpen(byId,record,id));
}

// Where a quest stands: locked, open, done.
export function standing(byId,record,id){
  return isDone(record,id)?'done':isOpen(byId,record,id)?'open':'locked';
}

const need=s=>s.do==='floor'||s.do==='route'||s.do==='timed'||s.do==='visit'||s.do==='puzzle'||s.do==='choose'?1
  :s.do==='descend'?1:s.do==='escort'?s.floors:s.count??1;

export function stepOf(record,q){
  const p=record.progress[q.id]??{step:0,count:0};
  return {index:p.step,step:q.steps[p.step]??null,count:p.count,need:q.steps[p.step]?need(q.steps[p.step]):0};
}

// Does an event move this step on?
// Events: {type:'win', opponent, group, region, faction, earned, seconds}
//         {type:'floor', route?, floor?, region, depth, story, followers:[ids], artifact:bool}
//         {type:'route', route}
//         {type:'recruit', id}
//         {type:'visit', region}
//         {type:'puzzle', puzzle}
export function matches(step,e){
  const where=s=>!s.region||s.region===e.region;
  switch(step.do){
    case 'win':return e.type==='win'&&e.earned!==false&&where(step)
      &&(!step.opponent||step.opponent===e.opponent)&&(!step.group||step.group===e.group)&&(!step.faction||step.faction===e.faction);
    case 'timed':return e.type==='win'&&e.earned!==false&&where(step)&&(!step.opponent||step.opponent===e.opponent)
      &&Number.isFinite(e.seconds)&&e.seconds<=step.seconds;
    case 'floor':return e.type==='floor'&&e.route===step.route&&e.floor===step.floor;
    case 'route':return e.type==='route'&&e.route===step.route;
    case 'descend':return e.type==='floor'&&!e.story&&where(step)&&e.depth>=step.depth;
    case 'clear':return e.type==='floor'&&where(step);
    case 'artifact':return e.type==='floor'&&e.artifact===true;
    case 'escort':return e.type==='floor'&&(e.followers??[]).includes(step.id);
    case 'recruit':return e.type==='recruit'&&(!step.id||step.id===e.id);
    case 'visit':return e.type==='visit'&&e.region===step.region;
    case 'puzzle':return e.type==='puzzle'&&e.puzzle===step.puzzle;
    default:return false;
  }
}

// Feed one event to every open quest. Returns the ids finished by it, in
// catalogue order. A quest finished here can open others, and a later step
// of a quest is only moved by a later event.
export function record(byId,rec,e){
  const finished=[];
  for(const id of openQuests(byId,rec)){
    const q=byId.get(id);
    const at=stepOf(rec,q);
    if(!at.step||!matches(at.step,e))continue;
    let {index,count}=at;
    count++;
    if(count>=at.need){index++;count=0;}
    if(index>=q.steps.length){delete rec.progress[id];rec.done[id]=e.at??0;finished.push(id);}
    else rec.progress[id]={step:index,count};
  }
  return finished;
}

// Answer a quest's choice. The choose step must be the current one.
export function choose(byId,rec,id,option,at=0){
  const q=byId.get(id);
  if(!isOpen(byId,rec,id))throw Error(id+' is not open');
  const s=stepOf(rec,q);
  if(s.step?.do!=='choose')throw Error(id+' is not waiting on a choice');
  if(!q.choice.options.some(o=>o.id===option))throw Error(id+' has no option '+option);
  rec.choices[id]=option;
  const index=s.index+1;
  if(index>=q.steps.length){delete rec.progress[id];rec.done[id]=at;return [id];}
  rec.progress[id]={step:index,count:0};
  return [];
}

// Every quest a quest opens directly: the reverse edges, for the map.
export function dependents(byId){
  const out=new Map([...byId.keys()].map(id=>[id,[]]));
  for(const q of byId.values())for(const r of [...(q.requires??[]),...(q.any??[])])out.get(r).push(q.id);
  return out;
}

// Depth of each quest from the roots: the column it is drawn in.
export function layers(byId){
  const depth=new Map();
  const of=id=>{
    if(depth.has(id))return depth.get(id);
    const q=byId.get(id),ups=[...(q.requires??[]),...(q.any??[])];
    const d=ups.length?1+Math.max(...ups.map(of)):0;
    depth.set(id,d);return d;
  };
  for(const id of byId.keys())of(id);
  return depth;
}
