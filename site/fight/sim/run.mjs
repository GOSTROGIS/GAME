import {room as roomSizes} from './party.mjs';
import {item} from './items.mjs';
import {stow,take,dropFound,settle,toolGrade,packSize} from './pack.mjs';

// One trip into a floor, kept as plain JSON so it can be saved and replayed.
// The floor itself is rebuilt from its seed, so a saved run stores only what
// the party did: where it stands, what it cleared and what it carries.
export const touchReach=1.2;

const lockName=lock=>lock.colour+' '+lock.shape;
// JSON writes -0 as 0, so store 0 to keep a saved stain equal to the live one.
const round=v=>Math.round(v*100)/100||0;

// The pack is the fighter's 12 slots. The belt and the key slot carry over
// from run to run and are never lost. Door keys sit on run.keys, a ring
// shared by the party, kept through death and emptied with the floor.
// partyBelt is the best of the followers' belts. It opens the way, and
// nothing found goes onto it.
export function createRun({floor,party,pack=[],belt={},keyItems=[],partyBelt={}}){
  if(!party?.length)throw Error('A run needs a party');
  if(pack.length>packSize)throw Error('A pack holds '+packSize+' slots');
  return {
    floor,
    phase:'exploring',
    room:floor.start,
    lastRest:floor.start,
    cleared:floor.rooms.filter(r=>!r.foes?.length).map(r=>r.id),
    keys:[],
    pack:pack.map(({id,n})=>({id,n})),
    belt:{...belt},
    partyBelt:{...partyBelt},
    keyItems:[...keyItems],
    bloodstain:null,
    deaths:0,
    vitals:party.map(id=>({id,hp:1,stamina:1,focus:1}))
  };
}

export function doors(run){
  const here=run.room;
  return run.floor.links
    .filter(l=>l.a===here||l.b===here)
    .map(l=>({to:l.a===here?l.b:l.a,lock:l.lock,obstacle:l.obstacle??null,
      unlocked:!l.lock||run.keys.includes(lockName(l.lock)),
      cleared:!l.obstacle||Math.max(toolGrade(run.belt,l.obstacle.kind),toolGrade(run.partyBelt,l.obstacle.kind))>=l.obstacle.grade}))
    .map(d=>({...d,open:d.unlocked&&d.cleared}));
}

export function move(run,to){
  if(run.phase!=='exploring')throw Error('The party cannot leave a room in phase '+run.phase);
  const door=doors(run).find(d=>d.to===to);
  if(!door)throw Error(`No door from room ${run.room} to room ${to}`);
  if(!door.unlocked)throw Error(`The ${lockName(door.lock)} door is locked`);
  if(!door.cleared)throw Error(`The way to room ${to} needs a ${door.obstacle.kind} of grade ${door.obstacle.grade}`);
  run.room=to;
  if(!run.cleared.includes(to))run.phase='fighting';
  return run;
}

// What the party picks up on this floor is marked as found until the floor
// is cleared. Returns where it went: slot, belt, key, full or unknown.
export function gather(run,id){
  return stow({slots:run.pack,belt:run.belt,keyItems:run.keyItems},id,{found:true});
}

// Spend one consumable and say what it restores, or null if none is held.
export function use(run,id){
  const it=item(id);
  if(it?.kind!=='consumable'||!take(run.pack,id))return null;
  return it.restore;
}

export const found=run=>run.pack.filter(s=>s.found>0).map(s=>({id:s.id,n:s.found}));

export function clearRoom(run){
  if(run.phase!=='fighting')throw Error('There is nothing to clear in phase '+run.phase);
  const here=run.floor.rooms[run.room];
  run.cleared.push(here.id);
  if(here.key&&!run.keys.includes(lockName(here.key)))run.keys.push(lockName(here.key));
  if(here.kind==='boss'){
    settle(run.pack);
    run.phase='complete';
  }else run.phase='exploring';
  return run;
}

// Resting heals everyone and wakes the foes of every room cleared so far.
export function rest(run){
  if(run.phase!=='exploring')throw Error('The party cannot rest in phase '+run.phase);
  if(!run.floor.rooms[run.room].rest)throw Error(`Room ${run.room} has no rest point`);
  run.lastRest=run.room;
  run.cleared=run.floor.rooms.filter(r=>!r.foes?.length).map(r=>r.id);
  for(const v of run.vitals)Object.assign(v,{hp:1,stamina:1,focus:1});
  return run;
}

// Death leaves what was found on this floor where the party fell and sends
// it back to the last rest point. An older bloodstain is lost.
export function die(run,{x,z}){
  if(run.phase==='complete')throw Error('The floor is already cleared');
  const here=run.floor.rooms[run.room],half=roomSizes[here.size];
  const lost=dropFound(run.pack);
  run.bloodstain=lost.length?{
    room:here.id,
    x:round(Math.max(-half.x,Math.min(half.x,x))),
    z:round(Math.max(-half.z,Math.min(half.z,z))),
    items:lost
  }:null;
  run.room=run.lastRest;
  run.phase='exploring';
  run.deaths++;
  for(const v of run.vitals)Object.assign(v,{hp:1,stamina:1,focus:1});
  return run;
}

// Touching the stain takes back what fits. Anything that does not fit stays
// on the stain, which remains until it is emptied or lost to a new death.
export function touchBloodstain(run,{x,z}){
  const stain=run.bloodstain;
  if(!stain||stain.room!==run.room||Math.hypot(stain.x-x,stain.z-z)>touchReach)return false;
  const left=[];
  for(const {id,n} of stain.items){
    let kept=0;
    while(kept<n&&gather(run,id)!=='full')kept++;
    if(kept<n)left.push({id,n:n-kept});
  }
  run.bloodstain=left.length?{...stain,items:left}:null;
  return true;
}
