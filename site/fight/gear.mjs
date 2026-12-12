// Gear is held separately from earned growth. Switching pieces never spends a level.
export const slots = [
  {key:'head', label:'Head', items:[
    {id:'bare', name:'Uncovered'},
    {id:'reed', name:'Ferryman’s hood', hp:8, speed:.1, weight:5},
    {id:'vigil', name:'Vigil coronet', damage:4, hp:-6, weight:8},
  ]},
  {key:'shoulders', label:'Shoulders', items:[
    {id:'mantle', name:'Warden’s mantle'},
    {id:'alder', name:'Alder stole', speed:.31, hp:-5, weight:8},
    {id:'vestry', name:'Vestry pauldrons', hp:24, speed:-.24, weight:24},
  ]},
  {key:'wrists', label:'Wrists', items:[
    {id:'linen', name:'Plain sleeves'},
    {id:'thread', name:'Oath wraps', damage:3, hp:-4, weight:3},
    {id:'tide', name:'Tide cuffs', damage:5, speed:-.17, weight:14},
  ]}
];

export function loadout(input) {
  return Object.fromEntries(slots.map(({key,items})=>[
    key,items.find(item=>item.id===input?.[key])?.id ?? items[0].id
  ]));
}

export function bonuses(input) {
  const equipped=loadout(input), total={hp:0,damage:0,speed:0,weight:0};
  for(const {key,items} of slots){
    const item=items.find(item=>item.id===equipped[key]);
    for(const stat of Object.keys(total)) total[stat]+=item[stat]??0;
  }
  total.speed=Number(total.speed.toFixed(2));
  return total;
}

const storageKey=id=>'hollow-march:wardrobe:v1:'+id;
export function readGear(id){
  try { return loadout(JSON.parse(localStorage.getItem(storageKey(id)))); }
  catch { return loadout(); }
}
export function saveGear(id,input){
  try { localStorage.setItem(storageKey(id), JSON.stringify(loadout(input))); return true; }
  catch { return false; }
}
