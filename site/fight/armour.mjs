import { fittings, loadout, bonuses, wardrobeKey, saveGear, readGear } from './gear.mjs';
import { beastAnatomy } from './stats.mjs';
import { disciplines } from './disciplines.mjs';

// The underlying costume is the zero-cost option. All three disciplines
// remain available in any armour, including the heaviest harness.
export const armour = [
  {id:'original',name:'Original costume',description:'No extra weight or protection.'},
  {id:'silk',name:'Votive silk',description:'Wards against spells. The binding draws on stamina.',
    weight:4,magicResist:.23,physicalResist:.02,stamina:-8},
  {id:'hide',name:'Courser leather',description:'Flexible hides favour long pursuits over standing firm.',
    weight:10,magicResist:.06,physicalResist:.07,stamina:14,poise:-3},
  {id:'mail',name:'Ferryman’s mail',description:'Interlocked rings blunt both steel and sorcery.',
    weight:20,magicResist:.13,physicalResist:.14,poise:4,speed:-.12},
  {id:'plate',name:'Cathedral plate',description:'Braces against blows and arrows. Slow and tiring to carry.',
    weight:34,magicResist:.03,physicalResist:.23,poise:12,speed:-.27,stamina:-12}
];

export function armourOptions(id){
  return fittings.has(id)&&!beastAnatomy(id)&&disciplines(id).length===3?armour:[];
}

export function outfit(input,id){
  const layer=armourOptions(id).find(a=>a.id===input?.armour)??armour[0];
  return {...loadout(input,id),armour:layer.id};
}

export function protection(input,id){
  const set=outfit(input,id);
  const layer=armour.find(a=>a.id===set.armour);
  const total=bonuses(set,id);
  total.weight+=layer.weight??0;
  total.speed=Number((total.speed+(layer.speed??0)).toFixed(2));
  for(const key of ['physicalResist','magicResist','stamina','poise'])total[key]=layer[key]??0;
  return total;
}

// Preserve existing accessory saves. Separation by role lets a mirror
// encounter compare two sets on the same character.
const storage=(id,role)=>'hollow-march:armour:v1:'+wardrobeKey(id,role);
export function readOutfit(id,role){
  let armour;
  try{armour=localStorage.getItem(storage(id,role));}catch{}
  return outfit({...readGear(id,role),armour},id);
}
export function saveOutfit(id,input,role){
  const set=outfit(input,id);
  if(!saveGear(id,set,role))return false;
  try{localStorage.setItem(storage(id,role),set.armour);return true;}catch{return false;}
}
