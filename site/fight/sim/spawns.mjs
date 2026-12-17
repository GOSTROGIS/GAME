import {fighters} from '../encounter.mjs';
import {battleStats,attributes,baseRank,foeCap} from '../stats.mjs';
import {dungeons} from '../expeditions.mjs';
import {createRng} from './rng.mjs';
import {generateFloor} from './floor.mjs';

// Who fights where. Pools are read from the live catalog each time, so a new
// rig that Codex adds with a home region joins that region's rooms with no
// roster to update here.
export const roomFoes=Object.freeze({standard:[1,2],large:[2,3]});

const strength=id=>{
  const s=battleStats(fighters[id],{tier:1});
  return s.hp*s.damage;
};
const strongest=ids=>ids.reduce((best,id)=>strength(id)>strength(best)?id:best);

export function regionFighters(region,catalog=fighters){
  return Object.keys(catalog).filter(id=>catalog[id].region===region).sort();
}

// Bosses fight only in boss rooms, so rooms draw from everyone else.
export function spawnPool(region,catalog=fighters){
  const all=regionFighters(region,catalog);
  const rank=all.filter(id=>catalog[id].group!=='bosses');
  return rank.length?rank:all;
}

export const storyRoutes=region=>dungeons.filter(d=>d.region===region);

// The authored guardian of the region's first story route, otherwise the
// strongest boss of the region, otherwise its strongest fighter.
export function regionalBoss(region){
  const route=storyRoutes(region)[0];
  if(route)return route.floors.at(-1).opponent;
  const all=regionFighters(region);
  if(!all.length)throw Error('No fighters call '+region+' home');
  const bosses=all.filter(id=>fighters[id].group==='bosses');
  return strongest(bosses.length?bosses:all);
}

// How strong foes are at a depth of the descent: a rank in every attribute,
// rising on a curve to foeCap about 250 floors down.
export function descentRank(descent){
  const d=Math.max(1,Math.floor(descent));
  return Math.min(foeCap,baseRank+Math.round(5*(d-1)**1.5));
}

// Every foe is built fresh: its rank shared unevenly across the attributes,
// so two of the same body fight differently, and an epithet to tell them apart.
const epithets=['the Unwept','of the Long Ledger','Who Kept the Lamp','the Twice-Buried','of Salt and Hinge','the Late Bell',
  'Who Counts Doors','the Ashen Tithe','of the Drowned Choir','the Unasked','Who Walks Backward','the Sour Wick',
  'of the Last Clause','the Hollow Oath','Who Wore the Rain','the Lean Hour','of Nine Knots','the Cracked Seal',
  'Who Sang Under Stone','the Borrowed Name','of the Grey Shift','the Quiet Debt','Who Mends Nets','the Ninth Hand'];
export function foeBuild(rng,rank){
  const spend=Math.max(0,rank-baseRank);
  const weights=attributes.map(()=>.45+.55*rng.next());
  const top=Math.max(...weights);
  return Object.fromEntries(attributes.map((k,i)=>[k,Math.round(spend*weights[i]/top)]));
}

// Rooms draw from every fighter in the March, with those who call the region
// home three times as likely, so no two floors are peopled alike.
export function descentPool(region,catalog=fighters){
  const home=new Set(spawnPool(region,catalog));
  const away=Object.keys(catalog).filter(id=>!home.has(id)&&catalog[id].group!=='bosses');
  return [...home,...home,...home,...away].sort();
}

export function populate(floor,{guardian,descent=1}={}){
  const boss=guardian??regionalBoss(floor.region);
  if(!fighters[boss])throw Error('Unknown guardian '+boss);
  const pool=descentPool(floor.region).filter(id=>id!==boss);
  const rng=createRng(`spawns:${floor.seed}:${floor.region}:${floor.tier}:${boss}:${descent}`);
  const rank=descentRank(descent);
  const foe=fighterId=>({fighterId,tier:floor.tier,build:foeBuild(rng,rank),epithet:rng.pick(epithets)});
  const rooms=floor.rooms.map(room=>{
    if(room.kind==='start')return {...room,foes:[]};
    if(room.kind==='boss')return {...room,foes:[foe(boss)]};
    const [low,high]=roomFoes[room.size];
    const count=low+rng.int(high-low+1);
    return {...room,foes:Array.from({length:count},()=>foe(rng.pick(pool)))};
  });
  return {...floor,guardian:boss,descent,rooms};
}

// A story route's floor keeps its authored opponent as the guardian, with the
// floor's name, lore and hazard, inside a generated layout of its home region.
export function storyFloor(routeId,index,seed){
  const route=dungeons.find(d=>d.id===routeId);
  if(!route)throw Error('Unknown story route '+routeId);
  const stage=route.floors[index];
  if(!stage)throw RangeError(`${route.name} has no floor ${index+1}`);
  const floor=generateFloor({seed,region:stage.region,tier:stage.tier});
  return {
    ...populate(floor,{guardian:stage.opponent}),
    story:{route:route.id,name:stage.name,lore:stage.lore,hazard:stage.hazard}
  };
}
