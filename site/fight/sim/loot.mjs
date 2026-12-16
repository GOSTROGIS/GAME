import {item,rarities,consumables,gearItems} from './items.mjs';
import {toolGrade} from './pack.mjs';

// Drop tables and rolls. Rarity weights follow the spec by dungeon tier.
// A foe rolls on its own table when one is given, otherwise on the default:
// consumables, every tool grade and the gear the player's fighter can wear.
export {rarities};
export const rarityWeights={
  1:{common:70,uncommon:25,rare:5,relic:0},
  2:{common:58,uncommon:30,rare:11,relic:1},
  3:{common:46,uncommon:34,rare:17,relic:3},
  4:{common:34,uncommon:36,rare:23,relic:7}
};

const beasts=new Set(['bestiary','mutants']);
export const dropChance=group=>group==='bosses'?1:beasts.has(group)?.4:.5;
export const cuttersBonus=.1;

const tools=[];
for(const kind of ['pry','cutters','lantern','spade'])for(let g=1;g<=4;g++)tools.push('tool:'+kind+':'+g);

// The default table depends only on the wearer, so it is built once each.
const defaults=new Map();
export function tableFor({foeId,wearer,tables}={}){
  const own=tables?.[foeId];
  if(!own&&defaults.has(wearer))return defaults.get(wearer);
  const ids=own??[...consumables.map(c=>c.id),...tools,...gearItems(wearer).map(i=>i.id)];
  const table=Object.freeze(ids.map(id=>{
    const it=item(id);
    if(!it)throw Error('Unknown item in the drop table'+(own?' of '+foeId:'')+': '+id);
    return Object.freeze({id,rarity:it.rarity});
  }));
  if(!own)defaults.set(wearer,table);
  return table;
}

// A rarity with nothing in the table is left out and the rest renormalised,
// so a table never comes up empty for want of a relic.
export function rollRarity(rng,tier,available=rarities){
  const weights=rarityWeights[tier]??rarityWeights[1];
  const open=rarities.filter(r=>available.includes(r)&&weights[r]>0);
  if(!open.length)return null;
  let pick=rng.next()*open.reduce((sum,r)=>sum+weights[r],0);
  for(const r of open){pick-=weights[r];if(pick<0)return r;}
  return open[open.length-1];
}

export function roll(rng,{tier,table}){
  const rarity=rollRarity(rng,tier,[...new Set(table.map(e=>e.rarity))]);
  return rarity?rng.pick(table.filter(e=>e.rarity===rarity)).id:null;
}

export function dropsFor(rng,{tier,foeId,group,wearer,belt,tables}){
  const table=tableFor({foeId,wearer,tables});
  if(group==='bosses')return [roll(rng,{tier,table}),roll(rng,{tier,table})].filter(Boolean);
  const chance=dropChance(group)+(toolGrade(belt,'cutters')?cuttersBonus:0);
  if(!rng.chance(chance))return [];
  const id=roll(rng,{tier,table});
  return id?[id]:[];
}

// What clearing a room turns up beyond the foes' own drops. A pry bar opens
// the room's strongbox for one more roll, a spade turns up a consumable 15%
// of the time, and a room behind a skill door always rolls once more.
export const spadeChance=.15;
export function clearSpoils(rng,{tier,belt,wearer,sideRoom=false}){
  const table=tableFor({wearer}),out=[];
  if(toolGrade(belt,'pry'))out.push(roll(rng,{tier,table}));
  if(sideRoom)out.push(roll(rng,{tier,table}));
  if(toolGrade(belt,'spade')&&rng.chance(spadeChance))out.push(rng.pick(consumables).id);
  return out.filter(Boolean);
}
