// The story: every route, act by act, cut into one quest per floor. The seven
// routes from expeditions.mjs keep their floors; the acts add the rest and
// say what opens each route. Routes that are written live here; nothing is
// listed before its floors exist.
import {dungeons} from '../expeditions.mjs';
import * as act1 from './acts/act1.mjs';
import * as act2 from './acts/act2.mjs';
import * as act3 from './acts/act3.mjs';
import * as act4 from './acts/act4.mjs';
import * as act5 from './acts/act5.mjs';

export const acts=[act1,act2,act3,act4,act5];

function floorsOf(region,stages,hazard){
  return stages.map(([opponent,name,lore,place=region],i)=>({opponent,name,lore,region:place,tier:Math.min(4,i+1),hazard}));
}

// Every route in act order. A known route takes its floors from
// expeditions.mjs and its links and scenes from the act.
export const allRoutes=(()=>{
  const out=[];
  for(const a of acts){
    for(const [id,meta] of Object.entries(a.known??{})){
      const d=dungeons.find(r=>r.id===id);
      if(!d)throw Error(a.act.id+' names an unknown route '+id);
      out.push({...d,hazard:d.floors[0].hazard,act:a.act.id,requires:meta.requires??[],any:meta.any??[],need:meta.need,
        before:meta.before??[],after:meta.after??[],choice:meta.choice??null});
    }
    for(const r of a.routes)out.push({...r,act:a.act.id,requires:r.requires??[],any:r.any??[],
      before:r.before??[],after:r.after??[],choice:r.choice??null,floors:floorsOf(r.region,r.floors,r.hazard)});
  }
  const ids=new Set();
  for(const r of out){if(ids.has(r.id))throw Error('Two routes share the id '+r.id);ids.add(r.id);}
  for(const r of out)for(const x of [...r.requires,...r.any])if(!ids.has(x))throw Error(r.id+' requires an unknown route '+x);
  // Act by act, each route after everything that opens it, ties kept in
  // the order written.
  const byId=new Map(out.map(r=>[r.id,r])),depth=new Map();
  const of=id=>{if(depth.has(id))return depth.get(id);depth.set(id,0);const r=byId.get(id),ups=[...r.requires,...r.any];
    const d=ups.length?1+Math.max(...ups.map(of)):0;depth.set(id,d);return d;};
  const order=new Map(out.map((r,i)=>[r.id,i])),actOrder=new Map(acts.map((a,i)=>[a.act.id,i]));
  return out.sort((a,b)=>actOrder.get(a.act)-actOrder.get(b.act)||of(a.id)-of(b.id)||order.get(a.id)-order.get(b.id));
})();

export const routeById=id=>allRoutes.find(r=>r.id===id)??null;

// The map shows each route at its home region, in act order, and opens it by
// its own requirements instead of by the order on the node.
export function withStory(map){
  const nodes=map.nodes.map(n=>({...n,routes:allRoutes.filter(r=>r.region===n.id).map(r=>r.id)}));
  for(const r of allRoutes)if(!nodes.some(n=>n.id===r.region))throw Error(r.id+' has no home on the map: '+r.region);
  const routeRules=Object.fromEntries(allRoutes.map(r=>[r.id,{requires:r.requires,any:r.any,need:r.need??(r.any.length?1:0)}]));
  return {...map,nodes,routeRules};
}

// Quest ids. A route's floors are quests story:<route>:<n> (n from 1), and the
// route itself is story:<route>, done when its last floor is.
export const floorQuest=(route,n)=>`story:${route}:${n}`;
export const routeQuest=route=>`story:${route}`;

export function storyQuests(){
  const out=[];
  for(const r of allRoutes){
    const first=[...r.requires.map(routeQuest)],any=r.any.map(routeQuest);
    r.floors.forEach((f,i)=>{
      out.push({id:floorQuest(r.id,i+1),kind:'story',act:r.act,route:r.id,title:f.name,region:f.region,
        lore:f.lore,giver:null,
        requires:i?[floorQuest(r.id,i)]:first,any:i?[]:any,need:i?undefined:r.need,
        steps:[{do:'floor',route:r.id,floor:i}],
        before:i?[]:r.before,after:[],reward:{}});
    });
    const last=floorQuest(r.id,r.floors.length);
    out.push({id:routeQuest(r.id),kind:'story',act:r.act,route:r.id,title:r.name,region:r.region,lore:r.lore,giver:null,
      requires:[last],steps:r.choice?[{do:'choose'}]:[{do:'route',route:r.id}],choice:r.choice,
      before:[],after:r.after,reward:{}});
  }
  return out;
}
