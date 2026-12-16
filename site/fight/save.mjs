import {item} from './sim/items.mjs';
import {packSize,stashSize,stow} from './sim/pack.mjs';
import {skillKinds} from './sim/floor.mjs';
import {fittings} from './gear.mjs';

// The dungeon save: the stash, the pack carried into the next run, the tool
// belt, the key slot and the gear the player owns. It goes through a storage
// object (localStorage in the page, a Map-backed stand-in in tests), and a
// save that fails any check is set aside under its own key, never trusted
// and never silently overwritten.
export const saveKey='hollow-march:dungeon:v1';
export const emptySave=()=>({version:1,stash:[],pack:[],belt:{},keyItems:[],owned:[],kits:[],map:{}});

// Map progress for one fighter, made on first use. Saves from before the map
// existed have no map, which means nothing cleared yet.
export function progressFor(save,fighterId){
  save.map??={};
  return save.map[fighterId]??={cleared:[],routes:[]};
}
// A fighter's first trip into a dungeon comes with a starting kit, once.
export const startingKit=Object.freeze(['tincture','tincture','tincture','tool:lantern:1']);

function checkSlots(list,limit,where){
  if(!Array.isArray(list))return where+' is not a list';
  if(list.length>limit)return where+' holds more than '+limit+' slots';
  for(const slot of list){
    if(!slot||typeof slot!=='object'||Object.keys(slot).some(k=>k!=='id'&&k!=='n'))return where+' has a malformed slot';
    const it=item(slot.id);
    if(!it||!['consumable','gear','armour'].includes(it.kind))return where+' holds an unknown item: '+String(slot.id);
    if(!Number.isInteger(slot.n)||slot.n<1||slot.n>it.stack)return where+' has a bad count for '+slot.id;
  }
  return null;
}

export function checkSave(save){
  if(!save||typeof save!=='object'||Array.isArray(save))return 'not an object';
  if(save.version!==1)return 'unknown version '+String(save.version);
  const slots=checkSlots(save.stash,stashSize,'the stash')??checkSlots(save.pack,packSize,'the pack');
  if(slots)return slots;
  if(!save.belt||typeof save.belt!=='object'||Array.isArray(save.belt))return 'the belt is not an object';
  for(const [kind,grade] of Object.entries(save.belt))
    if(!skillKinds.includes(kind)||!Number.isInteger(grade)||grade<1||grade>4)return 'the belt holds a bad tool: '+kind;
  const unique=list=>Array.isArray(list)&&new Set(list).size===list.length;
  if(!unique(save.keyItems)||save.keyItems.some(id=>item(id)?.kind!=='key'))return 'the key slot is malformed';
  if(!unique(save.owned)||save.owned.some(id=>!['gear','armour'].includes(item(id)?.kind)))return 'the owned list is malformed';
  // Saves from before kits existed have no list, which means no kit given yet.
  if(save.kits!==undefined&&(!unique(save.kits)||save.kits.some(id=>!fittings.has(id))))return 'the kit list is malformed';
  if(save.map!==undefined){
    if(!save.map||typeof save.map!=='object'||Array.isArray(save.map))return 'the map is not an object';
    for(const [id,p] of Object.entries(save.map))
      if(!fittings.has(id)||!p||!unique(p.cleared)||!unique(p.routes)||[...p.cleared,...p.routes].some(x=>typeof x!=='string'))return 'the map progress for '+id+' is malformed';
  }
  return null;
}

export function parseSave(text){
  let save;
  try{save=JSON.parse(text);}catch{return {ok:false,error:'not JSON'};}
  const error=checkSave(save);
  return error?{ok:false,error}:{ok:true,save};
}

// The pieces the player already wears in saved wardrobes, so the change to
// owned gear takes nothing away. Opponent wardrobes are left out.
export function grandfather(storage){
  const owned=new Set(),keys=[];
  for(let i=0;i<storage.length;i++)keys.push(storage.key(i));
  const playerId=suffix=>suffix==='bell-warden'?suffix:suffix.startsWith('player:')?suffix.slice(7):null;
  for(const key of keys){
    if(key.startsWith('hollow-march:wardrobe:v1:')){
      const id=playerId(key.slice(25));
      let set=null;
      try{set=JSON.parse(storage.getItem(key));}catch{}
      if(!id||!set||typeof set!=='object')continue;
      for(const slot of fittings.get(id)?.slots??[]){
        const piece='gear:'+id+':'+slot.key+':'+set[slot.key];
        if(item(piece))owned.add(piece);
      }
    }else if(key.startsWith('hollow-march:armour:v1:')&&playerId(key.slice(23))){
      const layer='armour:'+storage.getItem(key);
      if(item(layer))owned.add(layer);
    }
  }
  return [...owned].sort();
}

export function createStore(storage){
  const fresh=()=>({...emptySave(),owned:grandfather(storage)});
  return {
    load(){
      let raw=null;
      try{raw=storage.getItem(saveKey);}catch{}
      if(raw==null){const save=fresh();this.write(save);return save;}
      const parsed=parseSave(raw);
      if(parsed.ok)return parsed.save;
      try{storage.setItem(saveKey+':rejected',raw);}catch{}
      const save=fresh();
      this.write(save);
      return save;
    },
    write(save){
      const error=checkSave(save);
      if(error)throw Error('Refusing to write a bad save: '+error);
      try{storage.setItem(saveKey,JSON.stringify(save));return true;}catch{return false;}
    }
  };
}

export const ownedSet=save=>new Set(save.owned);

// Move one slot between the stash and the pack. A stack tops up a stack of
// the same item first. Returns false when there is no room.
export function move(save,from,to,index){
  const source=save[from],target=save[to],limit=to==='pack'?packSize:stashSize;
  const slot=source?.[index];
  if(!slot||!target||from===to)return false;
  const stack=item(slot.id).stack,before=slot.n;
  let left=before;
  for(const s of target)if(s.id===slot.id&&s.n<stack){const add=Math.min(stack-s.n,left);s.n+=add;left-=add;}
  if(left&&target.length>=limit){slot.n=left;return left<before;}
  if(left)target.push({id:slot.id,n:left});
  source.splice(index,1);
  return true;
}

// A finished floor hands its pack, belt and key slot back to the save, and
// every piece of gear in the pack or stash becomes owned.
export function bank(save,run){
  save.pack=run.pack.map(({id,n})=>({id,n}));
  save.belt={...run.belt};
  save.keyItems=[...run.keyItems];
  const owned=new Set(save.owned);
  for(const {id} of [...save.pack,...save.stash])if(['gear','armour'].includes(item(id).kind))owned.add(id);
  save.owned=[...owned].sort();
  return save;
}

// Give a fighter its starting kit if it has never had one. Consumables go to
// the pack, or the stash when the pack is full. Tools go on the belt.
export function grantKit(save,fighterId){
  save.kits??=[];
  if(save.kits.includes(fighterId))return false;
  for(const id of startingKit)
    if(stow({slots:save.pack,belt:save.belt,keyItems:save.keyItems},id)==='full')
      stow({slots:save.stash,belt:save.belt,keyItems:save.keyItems,limit:stashSize},id);
  save.kits.push(fighterId);
  return true;
}
