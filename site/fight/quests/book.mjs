// One character's quest book: the record in storage, events fed in from the
// yard, the dungeon and the map, and the rewards paid when a quest is done.
import {keys,gameStorage} from '../platform/storage.mjs';
import {emptyRecord,checkRecord,indexCatalogue,record,choose,isDone} from './engine.mjs';
import {storyQuests,allRoutes,routeQuest,floorQuest,routeById} from './story.mjs';
import {sideQuests} from './side.mjs';
import {grantMarks} from '../growth-store.mjs';
import {artifactsOf,isArtifactId,artifactById} from '../artifacts.mjs';
import {followersOf} from '../followers.mjs';

let cached=null;
export function catalogue(){
  return cached??=indexCatalogue([...storyQuests(),...sideQuests()]);
}

export function loadRecord(storage,fighter){
  let r=null;
  try{r=JSON.parse((storage??gameStorage())?.getItem(keys.quests(fighter))??'null');}catch{}
  return r&&!checkRecord(r)?r:emptyRecord();
}
export function saveRecord(storage,fighter,rec){
  try{(storage??gameStorage()).setItem(keys.quests(fighter),JSON.stringify(rec));return true;}catch{return false;}
}

// Routes walked before the quest book existed count as written: every floor
// of a finished route is done. A route with a choice still waits for it.
export function syncWithMap(rec,progress){
  const book=catalogue();let changed=false;
  for(const id of progress?.routes??[]){
    const r=routeById(id);if(!r)continue;
    for(let i=1;i<=r.floors.length;i++)if(!isDone(rec,floorQuest(id,i))){rec.done[floorQuest(id,i)]=0;delete rec.progress[floorQuest(id,i)];changed=true;}
    if(!r.choice&&!isDone(rec,routeQuest(id))&&book.has(routeQuest(id))){rec.done[routeQuest(id)]=0;changed=true;}
  }
  return changed;
}

// Whether a route counts as finished for the map: its last floor cleared,
// and its choice made when it has one.
export function routeDone(rec,progress){
  return id=>progress.routes.includes(id)&&(!routeById(id)?.choice||isDone(rec,routeQuest(id)));
}

// Pay a finished quest. Marks to the wallet, a named artifact into the
// collection, a named fighter into the followers. Returns lines to show.
export function pay(storage,save,fighter,q){
  const out=[],r=q.reward??{};
  if(r.marks){const g=grantMarks(storage,fighter,r.marks);if(g)out.push('+'+g.toLocaleString('en')+' marks');}
  if(r.artifact&&isArtifactId(r.artifact)&&save){
    const a=artifactsOf(save,fighter);
    if(!a.owned.includes(r.artifact)){a.owned.push(r.artifact);out.push('Artifact: '+artifactById(r.artifact).name);}
  }
  if(r.recruit&&save){
    const f=followersOf(save);
    if(r.recruit!==fighter&&!f.recruited.includes(r.recruit)){f.recruited.push(r.recruit);
      const slot=f.slots.find(s=>s.who===null);if(slot)slot.who=r.recruit;out.push('Joins you: '+r.recruitName);}
  }
  if(r.title)out.push('Title: '+r.title);
  return out;
}

// Feed one event. Saves the record and pays every quest it finished.
// Returns [{quest, paid:[lines]}].
export function report(storage,fighter,event,{save=null,store=null}={}){
  const book=catalogue(),rec=loadRecord(storage,fighter);
  const done=record(book,rec,{...event,at:Date.now()});
  if(!done.length&&!Object.keys(rec.progress).length){saveRecord(storage,fighter,rec);return [];}
  const out=done.map(id=>{const q=book.get(id);return {quest:q,paid:pay(storage,save,fighter,q)};});
  saveRecord(storage,fighter,rec);
  if(out.some(x=>x.paid.length)&&save&&store)store.write(save);
  return out;
}

export function answer(storage,fighter,id,option,{save=null,store=null}={}){
  const book=catalogue(),rec=loadRecord(storage,fighter);
  const done=choose(book,rec,id,option,Date.now());
  const out=done.map(x=>{const q=book.get(x);return {quest:q,paid:pay(storage,save,fighter,q)};});
  saveRecord(storage,fighter,rec);
  if(save&&store)store.write(save);
  return out;
}

export {allRoutes};
