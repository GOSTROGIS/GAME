import {item} from './sim/items.mjs';
import {packSize,stashSize,stow} from './sim/pack.mjs';
import {skillKinds} from './sim/floor.mjs';
import {fittings} from './gear.mjs';
import {checkFollowers} from './followers.mjs';
import { checkArtifacts } from './artifacts.mjs';

// The dungeon save: the stash, the pack carried into the next run, the tool
// belt, the key slot and the gear the player owns. It goes through a storage
// object (localStorage in the page, a Map-backed stand-in in tests), and a
// save that fails any check is set aside under its own key, never trusted
// and never silently overwritten.
export const saveKey='hollow-march:dungeon:v1';
export const saveVersion=3;
export const emptySave=()=>({version:saveVersion,stashes:{},belts:{},pack:[],keyItems:[],owned:[],kits:[],map:{}});

// Each character has its own stash, and a stash stacks every item it can
// hold, so a stash never needs more slots than the items its character can
// own. The stack cap is the most that stays safe everywhere the save is read:
// the Unity port reads counts as a C# int, whose largest value is
// 2,147,483,647, and a whole pack topping up one stash stack must not pass
// it. The size of a whole save is checked against saveBudget in the tests.
export const int32Max=2147483647;
const packTopUp=packSize*5;
export const stashStack=int32Max-packTopUp;
// The largest a serialised save may grow, in characters. localStorage gives
// an origin 5 MiB, shared by every page on gostrogis.github.io and counted
// in UTF-16, so a million characters keeps this save near 40% of it. An
// Xbox save update allows 16 MB, so the console has far more room.
export const saveBudget=1000000;

// Map progress for one fighter, made on first use. Saves from before the map
// existed have no map, which means nothing cleared yet.
export function progressFor(save,fighterId){
  save.map??={};
  return save.map[fighterId]??={cleared:[],routes:[]};
}
// A fighter's first trip into a dungeon comes with a starting kit, once.
export const startingKit=Object.freeze(['tincture','tincture','tincture','tool:lantern:1']);

function checkSlots(list,limit,where,cap=it=>it.stack){
  if(!Array.isArray(list))return where+' is not a list';
  if(list.length>limit)return where+' holds more than '+limit+' slots';
  for(const slot of list){
    if(!slot||typeof slot!=='object'||Object.keys(slot).some(k=>k!=='id'&&k!=='n'))return where+' has a malformed slot';
    const it=item(slot.id);
    if(!it||!['consumable','gear','armour'].includes(it.kind))return where+' holds an unknown item: '+String(slot.id);
    if(!Number.isInteger(slot.n)||slot.n<1||slot.n>cap(it))return where+' has a bad count for '+slot.id;
  }
  return null;
}

export function checkSave(save){
  if(!save||typeof save!=='object'||Array.isArray(save))return 'not an object';
  if(save.version!==saveVersion)return 'unknown version '+String(save.version);
  // A field the save does not know is refused, so a write to a renamed field
  // fails loudly instead of being dropped on the next load.
  const known=new Set(['version','stashes','belts','pack','keyItems','owned','kits','map','unclaimed','unclaimedBelt','followers','artifacts']);
  const stray=Object.keys(save).find(k=>!known.has(k));
  if(stray)return 'the save has an unknown field: '+stray;
  if(!save.stashes||typeof save.stashes!=='object'||Array.isArray(save.stashes))return 'the stashes are not an object';
  for(const [id,list] of Object.entries(save.stashes)){
    if(!fittings.has(id))return 'a stash belongs to an unknown character: '+id;
    const bad=checkSlots(list,stashSize,'the stash of '+id,()=>stashStack);
    if(bad)return bad;
  }
  if(save.unclaimed!==undefined){const bad=checkSlots(save.unclaimed,stashSize,'the unclaimed stash',()=>stashStack);if(bad)return bad;}
  const slots=checkSlots(save.pack,packSize,'the pack');
  if(slots)return slots;
  const badBelt=belt=>{
    if(!belt||typeof belt!=='object'||Array.isArray(belt))return 'the belt is not an object';
    for(const [kind,grade] of Object.entries(belt))
      if(!skillKinds.includes(kind)||!Number.isInteger(grade)||grade<1||grade>4)return 'the belt holds a bad tool: '+kind;
    return null;
  };
  if(!save.belts||typeof save.belts!=='object'||Array.isArray(save.belts))return 'the belts are not an object';
  for(const [id,belt] of Object.entries(save.belts)){
    if(!fittings.has(id))return 'a belt belongs to an unknown character: '+id;
    const bad=badBelt(belt);if(bad)return bad;
  }
  if(save.unclaimedBelt!==undefined){const bad=badBelt(save.unclaimedBelt);if(bad)return bad;}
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
  // Saves from before followers existed have none, which means no recruits yet.
  if(save.followers!==undefined){const bad=checkFollowers(save.followers);if(bad)return bad;}
  // Saves from before artifacts existed have none.
  if(save.artifacts!==undefined){const bad=checkArtifacts(save.artifacts,fittings);if(bad)return bad;}
  return null;
}

// A version 1 save had one stash shared by every character. It is kept
// whole as the unclaimed stash, and the first character to open a stash
// takes it, so nothing is lost and nothing is copied.
// Version 2 kept one tool belt for every character. The same way, it is
// kept whole and the first character to open a belt takes it.
export function migrate(save){
  if(!save||typeof save!=='object')return save;
  if(save.version===1){
    const {stash,...rest}=save;
    save={...rest,version:2,stashes:{}};
    if(Array.isArray(stash)&&stash.length)save.unclaimed=stash;
  }
  if(save.version===2){
    const {belt,...rest}=save;
    save={...rest,version:3,belts:{}};
    if(belt&&typeof belt==='object'&&Object.keys(belt).length)save.unclaimedBelt=belt;
  }
  return save;
}

// One character's tool belt, made on first use.
export function beltOf(save,fighterId){
  save.belts??={};
  const belt=save.belts[fighterId]??={};
  if(save.unclaimedBelt){
    for(const [kind,grade] of Object.entries(save.unclaimedBelt))if(!(belt[kind]>=grade))belt[kind]=grade;
    delete save.unclaimedBelt;
  }
  return belt;
}

// One character's stash, made on first use. The unclaimed stash from an
// older save joins the first stash that is opened.
export function stashOf(save,fighterId){
  save.stashes??={};
  const stash=save.stashes[fighterId]??=[];
  if(save.unclaimed){
    for(const {id,n} of save.unclaimed)for(let i=0;i<n;i++)stow({slots:stash,belt:{},keyItems:[],limit:stashSize,stack:stashStack},id);
    delete save.unclaimed;
  }
  return stash;
}

export function parseSave(text){
  let save;
  try{save=migrate(JSON.parse(text));}catch{return {ok:false,error:'not JSON'};}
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
export function move(save,from,to,index,fighterId){
  const side=where=>where==='pack'?save.pack:where==='stash'&&fighterId?stashOf(save,fighterId):null;
  const source=side(from),target=side(to),limit=to==='pack'?packSize:stashSize;
  const slot=source?.[index];
  if(!slot||!target||from===to)return false;
  const stack=to==='stash'?stashStack:item(slot.id).stack,before=slot.n;
  let left=before;
  for(const s of target)if(s.id===slot.id&&s.n<stack){const add=Math.min(stack-s.n,left);s.n+=add;left-=add;}
  if(left&&target.length>=limit){slot.n=left;return left<before;}
  if(left)target.push({id:slot.id,n:left});
  source.splice(index,1);
  return true;
}

// A finished floor hands its pack, its fighter's belt and the key slot back to the save, and
// every piece of gear in the pack or stash becomes owned.
export function bank(save,run,fighterId){
  save.pack=run.pack.map(({id,n})=>({id,n}));
  save.belts??={};
  beltOf(save,fighterId);
  save.belts[fighterId]={...run.belt};
  save.keyItems=[...run.keyItems];
  const owned=new Set(save.owned);
  for(const {id} of [...save.pack,...Object.values(save.stashes??{}).flat(),...(save.followers?.slots??[]).flatMap(s=>[...s.pack,...s.stash])])if(['gear','armour'].includes(item(id).kind))owned.add(id);
  save.owned=[...owned].sort();
  return save;
}

// Give a fighter its starting kit if it has never had one. Consumables go to
// the pack, or the stash when the pack is full. Tools go on the belt.
export function grantKit(save,fighterId){
  save.kits??=[];
  if(save.kits.includes(fighterId))return false;
  for(const id of startingKit)
    if(stow({slots:save.pack,belt:beltOf(save,fighterId),keyItems:save.keyItems},id)==='full')
      stow({slots:stashOf(save,fighterId),belt:beltOf(save,fighterId),keyItems:save.keyItems,limit:stashSize,stack:stashStack},id);
  save.kits.push(fighterId);
  return true;
}
