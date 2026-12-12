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

// A fit names the asset, the upper-body preview framing in unscaled glTF
// coordinates, and the choices this build of that character can actually wear.
export const wardenId='bell-warden';
export const fittings=new Map([
  [wardenId,{name:'Bell Warden',file:'gear.glb',center:[-.05,.735,0],span:.7,slots}],
  ['alma_tern',{name:'Alma Tern',file:'alma-gear.glb',center:[.05,1.36,0],span:1.08,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Uncovered'},
      {id:'prove',name:'Woad baker’s cap',hp:4,speed:.12,weight:3},
      {id:'lintel',name:'Keystone circlet',damage:3,hp:-5,weight:8}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'shirt',name:'Gathered shirt'},
      {id:'quilt',name:'Quilted leather',hp:8,speed:.08,weight:9},
      {id:'kiln',name:'Kiln tiles',hp:26,speed:-.18,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'linen',name:'Rolled sleeves'},
      {id:'sift',name:'Sifter’s wraps',damage:2,speed:.04,weight:4},
      {id:'stoke',name:'Stoker’s cuffs',damage:6,speed:-.12,weight:13}
    ]}
  ]}]
]);

export function loadout(input,id=wardenId) {
  const {slots}=fittings.get(id)??fittings.get(wardenId);
  return Object.fromEntries(slots.map(({key,items})=>[
    key,items.find(item=>item.id===input?.[key])?.id ?? items[0].id
  ]));
}

export function bonuses(input,id=wardenId) {
  const {slots}=fittings.get(id);
  const equipped=loadout(input,id), total={hp:0,damage:0,speed:0,weight:0};
  for(const {key,items} of slots){
    const item=items.find(item=>item.id===equipped[key]);
    for(const stat of Object.keys(total)) total[stat]+=item[stat]??0;
  }
  total.speed=Number(total.speed.toFixed(2));
  return total;
}

const storageKey=id=>'hollow-march:wardrobe:v1:'+id;
export function readGear(id){
  try { return loadout(JSON.parse(localStorage.getItem(storageKey(id))),id); }
  catch { return loadout(null,id); }
}
export function saveGear(id,input){
  try { localStorage.setItem(storageKey(id), JSON.stringify(loadout(input,id))); return true; }
  catch { return false; }
}
