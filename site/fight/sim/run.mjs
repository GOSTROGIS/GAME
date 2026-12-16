import {room as roomSizes} from './party.mjs';

// One trip into a floor, kept as plain JSON so it can be saved and replayed.
// The floor itself is rebuilt from its seed, so a saved run stores only what
// the party did: where it stands, what it cleared and what it carries.
export const touchReach=1.2;

const lockName=lock=>lock.colour+' '+lock.shape;
// JSON writes -0 as 0, so store 0 to keep a saved stain equal to the live one.
const round=v=>Math.round(v*100)/100||0;

export function createRun({floor,party,inventory=[]}){
  if(!party?.length)throw Error('A run needs a party');
  return {
    floor,
    phase:'exploring',
    room:floor.start,
    lastRest:floor.start,
    cleared:floor.rooms.filter(r=>!r.foes?.length).map(r=>r.id),
    keys:[],
    gathered:[],
    inventory:[...inventory],
    bloodstain:null,
    deaths:0,
    vitals:party.map(id=>({id,hp:1,stamina:1,focus:1}))
  };
}

export function doors(run){
  const here=run.room;
  return run.floor.links
    .filter(l=>l.a===here||l.b===here)
    .map(l=>({to:l.a===here?l.b:l.a,lock:l.lock,open:!l.lock||run.keys.includes(lockName(l.lock))}));
}

export function move(run,to){
  if(run.phase!=='exploring')throw Error('The party cannot leave a room in phase '+run.phase);
  const door=doors(run).find(d=>d.to===to);
  if(!door)throw Error(`No door from room ${run.room} to room ${to}`);
  if(!door.open)throw Error(`The ${lockName(door.lock)} door is locked`);
  run.room=to;
  if(!run.cleared.includes(to))run.phase='fighting';
  return run;
}

export function gather(run,item){
  run.gathered.push(item);
  return run;
}

export function clearRoom(run){
  if(run.phase!=='fighting')throw Error('There is nothing to clear in phase '+run.phase);
  const here=run.floor.rooms[run.room];
  run.cleared.push(here.id);
  if(here.key&&!run.keys.includes(lockName(here.key)))run.keys.push(lockName(here.key));
  if(here.kind==='boss'){
    run.inventory.push(...run.gathered);
    run.gathered=[];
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

// Death leaves what was gathered this run where the party fell and sends it
// back to the last rest point. An older bloodstain is lost.
export function die(run,{x,z}){
  if(run.phase==='complete')throw Error('The floor is already cleared');
  const here=run.floor.rooms[run.room],half=roomSizes[here.size];
  run.bloodstain=run.gathered.length?{
    room:here.id,
    x:round(Math.max(-half.x,Math.min(half.x,x))),
    z:round(Math.max(-half.z,Math.min(half.z,z))),
    items:run.gathered
  }:null;
  run.gathered=[];
  run.room=run.lastRest;
  run.phase='exploring';
  run.deaths++;
  for(const v of run.vitals)Object.assign(v,{hp:1,stamina:1,focus:1});
  return run;
}

export function touchBloodstain(run,{x,z}){
  const stain=run.bloodstain;
  if(!stain||stain.room!==run.room||Math.hypot(stain.x-x,stain.z-z)>touchReach)return false;
  run.gathered.push(...stain.items);
  run.bloodstain=null;
  return true;
}
