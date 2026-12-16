import {fittings} from '../gear.mjs';
import {armour,armourOptions} from '../armour.mjs';

// Every item the dungeons can drop, named by a plain string id so packs,
// stashes and saves stay JSON. Gear comes from the fittings and armour
// layers that already exist, so a fitting Codex adds drops on its own.
export const gradeNames=['tin','iron','steel','ashsteel'];
export const rarities=['common','uncommon','rare','relic'];

export const consumables=[
  {id:'tincture',name:'Wound tincture',restore:{hp:.35}},
  {id:'salts',name:'Smelling salts',restore:{stamina:.5}},
  {id:'clarity',name:'Clarity drops',restore:{focus:.4}}
];

export const toolKinds=[
  {kind:'pry',name:'pry bar',opens:'rusted grate',perk:'Opens strongboxes: a cleared room rolls once more on its table.'},
  {kind:'cutters',name:'cutters',opens:'thornwire snarl',perk:'Each foe defeated has a further 10% chance to drop.'},
  {kind:'lantern',name:'lantern',opens:'unlit passage',perk:'The minimap shows what lies in the rooms next to a seen room, and outlines the rooms beyond.'},
  {kind:'spade',name:'spade',opens:'silted culvert',perk:'Clearing a room has a 15% chance to turn up a consumable.'}
];

const armourRarity={silk:'uncommon',hide:'uncommon',mail:'rare',plate:'relic'};
const pieceRarity=['','uncommon','rare'];
const cap=s=>s[0].toUpperCase()+s.slice(1);

export function item(id){
  if(typeof id!=='string')return null;
  const consumable=consumables.find(c=>c.id===id);
  if(consumable)return {...consumable,kind:'consumable',stack:5,rarity:'common'};
  const parts=id.split(':');
  if(parts[0]==='tool'&&parts.length===3){
    const tool=toolKinds.find(t=>t.kind===parts[1]),grade=Number(parts[2]);
    if(!tool||!Number.isInteger(grade)||grade<1||grade>4||String(grade)!==parts[2])return null;
    return {id,kind:'tool',tool:tool.kind,grade,stack:0,rarity:rarities[grade-1],
      name:cap(gradeNames[grade-1])+' '+tool.name};
  }
  if(parts[0]==='armour'&&parts.length===2){
    const layer=armour.find(a=>a.id===parts[1]);
    if(!layer||!armourRarity[layer.id])return null;
    return {id,kind:'armour',layer:layer.id,stack:1,rarity:armourRarity[layer.id],name:layer.name};
  }
  if(parts[0]==='gear'&&parts.length===4){
    const [,wearer,slotKey,pieceId]=parts;
    const slot=fittings.get(wearer)?.slots.find(s=>s.key===slotKey);
    const index=slot?.items.findIndex(p=>p.id===pieceId)??-1;
    if(index<1||!pieceRarity[index])return null;
    return {id,kind:'gear',wearer,slot:slotKey,piece:pieceId,stack:1,rarity:pieceRarity[index],
      name:slot.items[index].name};
  }
  if(parts[0]==='key'&&parts.length===2&&/^[a-z0-9_-]{1,60}$/.test(parts[1]))
    return {id,kind:'key',stack:0,rarity:'rare',name:cap(parts[1].replace(/[_-]/g,' '))};
  return null;
}

// The gear a fighter can find for itself: every piece past the starter in
// each of its slots, and the armour layers its body can carry.
export function gearItems(fighterId){
  const ids=[];
  for(const slot of fittings.get(fighterId)?.slots??[])
    slot.items.forEach((p,i)=>{if(i>0&&i<pieceRarity.length)ids.push(`gear:${fighterId}:${slot.key}:${p.id}`);});
  for(const layer of armourOptions(fighterId))if(armourRarity[layer.id])ids.push('armour:'+layer.id);
  return ids.map(item);
}
