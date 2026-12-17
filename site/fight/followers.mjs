// Followers. A named fighter beaten in a dungeon has a small chance to join
// the player for good. Up to three follow at once, one in each slot, and a
// slot owns its own pack and stash: whoever holds the slot carries them, so
// swapping who fills a slot never moves an item. Each follower keeps its own
// growth under its own fighter id, the same store the player's growth uses.
// Pure data with no DOM or storage, so the save checks and a server share it.
import {item} from './sim/items.mjs';
import {packSize,stashSize} from './sim/pack.mjs';
import {skillKinds} from './sim/floor.mjs';

export const followerSlots=3;
export const recruitChance=0.01;
// The same stack cap save.mjs gives every stash. A test keeps the two equal.
export const followerStashStack=2147483647-packSize*5;

const idPattern=/^[a-z0-9][a-z0-9_-]*$/;
const emptySlot=()=>({who:null,pack:[],stash:[]});
export const emptyFollowers=()=>({recruited:[],slots:Array.from({length:followerSlots},emptySlot)});

// The followers part of a save, made on first use.
export function followersOf(save){
  save.followers??=emptyFollowers();
  return save.followers;
}

// Roll to recruit a beaten fighter. roll is a number in [0, 1). The player's
// own body, a fighter already recruited and an unknown id never join.
export function recruit(save,id,{roll,playerId,known}){
  if(!(roll<recruitChance)||id===playerId||!idPattern.test(id)||(known&&!known(id)))return false;
  const f=followersOf(save);
  if(f.recruited.includes(id))return false;
  f.recruited.push(id);
  // A new recruit fills the first empty slot, so it follows at once.
  const open=f.slots.find(s=>!s.who);
  if(open)open.who=id;
  return true;
}

// Put a recruited follower in a slot, or empty it with null. A follower who
// already holds another slot swaps places with whoever is here. The packs
// and stashes stay with their slots.
export function assign(save,index,id){
  const f=followersOf(save),slot=f.slots[index];
  if(!slot)return false;
  if(id===null){slot.who=null;return true;}
  if(!f.recruited.includes(id))return false;
  const other=f.slots.find(s=>s.who===id);
  if(other&&other!==slot)other.who=slot.who;
  slot.who=id;
  return true;
}

// The followers who come along, in slot order.
export function activeFollowers(save){
  return (save.followers?.slots??[]).map((s,slot)=>({slot,id:s.who})).filter(s=>s.id);
}

// A slot's tool belt, made on first use. Saves from before slot belts have
// none, which means an empty belt.
export function slotBelt(save,index){
  const slot=followersOf(save).slots[index];
  if(!slot)throw RangeError('No follower slot '+(index+1));
  slot.belt??={};
  return slot.belt;
}

// The best grade of each tool carried by the followers who come along. Doors
// and obstacles below open to the party's best tool, whoever carries it.
export function partyTools(save){
  const best={};
  for(const {slot} of activeFollowers(save))
    for(const [kind,grade] of Object.entries(save.followers.slots[slot].belt??{}))best[kind]=Math.max(best[kind]??0,grade);
  return best;
}

// Hand one tool from the player's belt to a slot's belt, or back. A tool
// already on the other belt changes places, so no tool is ever lost.
export function passTool(save,index,playerBelt,kind,toSlot){
  if(!skillKinds.includes(kind))return false;
  const belt=slotBelt(save,index);
  const [from,to]=toSlot?[playerBelt,belt]:[belt,playerBelt];
  if(!from[kind])return false;
  const moving=from[kind],staying=to[kind];
  to[kind]=moving;
  if(staying)from[kind]=staying;else delete from[kind];
  return true;
}

// Move one stack between a slot's pack and its stash. A stack tops up a stack
// of the same item first. Returns false when there is no room.
export function moveInSlot(save,index,from,to,at){
  const slot=followersOf(save).slots[index];
  if(!slot||from===to)return false;
  const side=where=>where==='pack'?slot.pack:where==='stash'?slot.stash:null;
  const source=side(from),target=side(to),entry=source?.[at];
  if(!entry||!target)return false;
  const limit=to==='pack'?packSize:stashSize,cap=to==='stash'?followerStashStack:item(entry.id).stack,before=entry.n;
  let left=before;
  for(const s of target)if(s.id===entry.id&&s.n<cap){const add=Math.min(cap-s.n,left);s.n+=add;left-=add;}
  if(left&&target.length>=limit){entry.n=left;return left<before;}
  if(left)target.push({id:entry.id,n:left});
  source.splice(at,1);
  return true;
}

function checkList(list,limit,where,cap){
  if(!Array.isArray(list))return where+' is not a list';
  if(list.length>limit)return where+' holds more than '+limit+' slots';
  for(const s of list){
    if(!s||typeof s!=='object'||Object.keys(s).some(k=>k!=='id'&&k!=='n'))return where+' has a malformed slot';
    const it=item(s.id);
    if(!it||!['consumable','gear','armour'].includes(it.kind))return where+' holds an unknown item: '+String(s.id);
    if(!Number.isInteger(s.n)||s.n<1||s.n>cap(it))return where+' has a bad count for '+s.id;
  }
  return null;
}

// Why the followers part of a save is malformed, or null when it is sound.
export function checkFollowers(f){
  if(!f||typeof f!=='object'||Array.isArray(f))return 'the followers are not an object';
  if(Object.keys(f).some(k=>k!=='recruited'&&k!=='slots'))return 'the followers have an unknown field';
  const {recruited,slots}=f;
  if(!Array.isArray(recruited)||new Set(recruited).size!==recruited.length||recruited.some(id=>typeof id!=='string'||!idPattern.test(id)))
    return 'the recruited list is malformed';
  if(!Array.isArray(slots)||slots.length!==followerSlots)return 'there must be '+followerSlots+' follower slots';
  const held=new Set();
  for(const [i,s] of slots.entries()){
    const where='follower slot '+(i+1);
    if(!s||typeof s!=='object'||Object.keys(s).some(k=>!['who','pack','stash','belt'].includes(k)))return where+' is malformed';
    if(s.belt!==undefined){
      if(!s.belt||typeof s.belt!=='object'||Array.isArray(s.belt))return where+"'s belt is malformed";
      for(const [kind,grade] of Object.entries(s.belt))
        if(!skillKinds.includes(kind)||!Number.isInteger(grade)||grade<1||grade>4)return where+"'s belt holds a bad tool: "+kind;
    }
    if(s.who!==null&&(!recruited.includes(s.who)||held.has(s.who)))return where+' holds a follower it cannot';
    if(s.who)held.add(s.who);
    const bad=checkList(s.pack,packSize,where+"'s pack",it=>it.stack)??checkList(s.stash,stashSize,where+"'s stash",()=>followerStashStack);
    if(bad)return bad;
  }
  return null;
}
