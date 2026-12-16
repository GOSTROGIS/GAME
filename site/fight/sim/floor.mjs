import {createRng} from './rng.mjs';

// A floor is a small grid of rooms joined by doors, rebuilt the same way from
// its seed, region and tier. The layout is a spanning tree grown from the
// start room with a few extra doors for loops. The boss room is a dead end at
// the greatest distance from the start. Locked doors take a key of the same
// colour and shape, and every key lies in a room that can be reached before
// its own door, so no floor can trap the party.
export const roomCounts=Object.freeze({1:8,2:11,3:14,4:16});
export const lockCounts=Object.freeze({1:2,2:3,3:4,4:4});
// One rest point per five rooms, on top of the start room.
export const restCounts=Object.freeze({1:1,2:2,3:2,4:3});
export const loopShare=.15;
export const largeShare=.3;
export const colours=Object.freeze(['crimson','gold','violet','silver']);
export const shapes=Object.freeze(['crescent','eye','tooth','bell']);
const steps=[[1,0],[-1,0],[0,1],[0,-1]];
const attempts=64;

export function neighbours(floor,id){
  const out=[];
  for(const l of floor.links){
    if(l.a===id)out.push(l.b);
    else if(l.b===id)out.push(l.a);
  }
  return out;
}

// Rooms reachable from the start with the given keys, as a door-by-door walk.
function reach(floor,start,canPass){
  const seen=new Set([start]),queue=[start];
  while(queue.length){
    const id=queue.shift();
    for(const l of floor.links){
      if(l.a!==id&&l.b!==id)continue;
      const other=l.a===id?l.b:l.a;
      if(seen.has(other)||!canPass(l))continue;
      seen.add(other);
      queue.push(other);
    }
  }
  return seen;
}

const lockName=lock=>lock.colour+' '+lock.shape;

// Walk the floor as a player would: open every door whose key is in hand,
// pick up every key in reach, repeat until nothing changes. Without tools
// the walk ignores skill doors. With a tools record, {pry:2} and so on,
// a skill door opens only to its kind of tool at or above its grade.
export function solve(floor,{tools}={}){
  const keys=new Set();
  const skilled=l=>!tools||!l.obstacle||(tools[l.obstacle.kind]??0)>=l.obstacle.grade;
  let reached;
  for(;;){
    reached=reach(floor,floor.start,l=>(!l.lock||keys.has(lockName(l.lock)))&&skilled(l));
    const before=keys.size;
    for(const id of reached){
      const key=floor.rooms[id].key;
      if(key)keys.add(lockName(key));
    }
    if(keys.size===before)return {reached,keys};
  }
}

function depthsFrom(floor,start){
  const out=new Map([[start,0]]),queue=[start];
  while(queue.length){
    const id=queue.shift();
    for(const n of neighbours(floor,id))if(!out.has(n)){out.set(n,out.get(id)+1);queue.push(n);}
  }
  return out;
}

function build(rng,{seed,region,tier}){
  const n=roomCounts[tier];
  const width=Math.ceil(Math.sqrt(n))+1;
  const layout=rng.split('layout');
  const cell=(x,y)=>x+','+y;
  const start={id:0,x:layout.int(width),y:layout.int(width)};
  const rooms=[start],taken=new Map([[cell(start.x,start.y),0]]);
  const floor={start:0,rooms,links:[]};
  while(rooms.length<n){
    const open=[];
    for(const r of rooms)for(const [dx,dy] of steps){
      const x=r.x+dx,y=r.y+dy;
      if(x<0||y<0||x>=width||y>=width||taken.has(cell(x,y)))continue;
      open.push([r.id,x,y]);
    }
    if(!open.length)return null;
    const [from,x,y]=layout.pick(open);
    const room={id:rooms.length,x,y};
    rooms.push(room);
    taken.set(cell(x,y),room.id);
    floor.links.push({a:from,b:room.id,lock:null});
  }
  // The boss takes the deepest dead end of the tree before any loop is added.
  let depth=depthsFrom(floor,0);
  const leaves=rooms.filter(r=>r.id&&neighbours(floor,r.id).length===1);
  const deepest=Math.max(...leaves.map(r=>depth.get(r.id)));
  const boss=layout.pick(leaves.filter(r=>depth.get(r.id)===deepest)).id;
  const linked=new Set(floor.links.map(l=>Math.min(l.a,l.b)+':'+Math.max(l.a,l.b)));
  const extra=[];
  for(const r of rooms)for(const [dx,dy] of [[1,0],[0,1]]){
    const other=taken.get(cell(r.x+dx,r.y+dy));
    if(other==null||other===boss||r.id===boss)continue;
    const name=Math.min(r.id,other)+':'+Math.max(r.id,other);
    if(!linked.has(name))extra.push({a:Math.min(r.id,other),b:Math.max(r.id,other),lock:null});
  }
  floor.links.push(...layout.shuffle(extra).slice(0,Math.round(n*loopShare)));
  depth=depthsFrom(floor,0);
  if(depth.get(boss)!==Math.max(...depth.values())||neighbours(floor,boss).length!==1)return null;

  const locks=rng.split('locks');
  const doors=locks.shuffle(floor.links.filter(l=>l.a&&l.b)).slice(0,lockCounts[tier]);
  const kinds=locks.shuffle(colours.flatMap(colour=>shapes.map(shape=>({colour,shape}))));
  doors.forEach((l,i)=>{l.lock=kinds[i];});
  const keyed=new Map(),opened=new Set();
  let pending=[...doors];
  while(pending.length){
    const reached=reach(floor,0,l=>!l.lock||opened.has(l));
    const inside=pending.filter(l=>reached.has(l.a)&&reached.has(l.b));
    const frontier=pending.filter(l=>reached.has(l.a)!==reached.has(l.b));
    const door=inside[0]??(frontier.length?locks.pick(frontier):null);
    if(!door)return null;
    const spots=[...reached].filter(id=>id&&id!==boss&&!keyed.has(id));
    if(!spots.length)return null;
    keyed.set(locks.pick(spots),door.lock);
    opened.add(door);
    pending=pending.filter(l=>l!==door);
  }

  const rest=rng.split('rest');
  const nearBoss=new Set([boss,...neighbours(floor,boss)]);
  const eligible=rooms.filter(r=>r.id&&!nearBoss.has(r.id)).sort((a,b)=>depth.get(a.id)-depth.get(b.id)||a.id-b.id);
  const count=restCounts[tier];
  if(eligible.length<count)return null;
  // Spread the rest points through the floor: one from each depth band.
  const rests=new Set([0]);
  for(let i=0;i<count;i++){
    const band=eligible.slice(Math.floor(i*eligible.length/count),Math.floor((i+1)*eligible.length/count));
    rests.add(rest.pick(band).id);
  }

  const sizes=rng.split('sizes');
  const out={
    seed,region,tier,start:0,boss,width,
    rooms:rooms.map(r=>({
      id:r.id,x:r.x,y:r.y,depth:depth.get(r.id),
      kind:r.id===0?'start':r.id===boss?'boss':'room',
      size:r.id===boss?'boss':r.id&&sizes.chance(largeShare)?'large':'standard',
      rest:rests.has(r.id),
      key:keyed.get(r.id)??null
    })),
    links:floor.links.map(({a,b,lock})=>({a,b,lock}))
  };
  skillDoors(createRng(`floor:${seed}:${region}:${tier}:doors`),out,n-1);
  return out;
}

// Skill doors block a loop or the way into a side room that holds no key,
// no rest point and no boss, so every floor stays completable without any
// tool. They come from their own stream after the layout is final, so the
// rooms, links, locks and keys of a seed never move because of them.
export const skillKinds=Object.freeze(['pry','cutters','lantern','spade']);
function skillDoors(rng,floor,treeLinks){
  const leaf=id=>neighbours(floor,id).length===1;
  const quiet=id=>{const r=floor.rooms[id];return r.kind==='room'&&!r.key&&!r.rest;};
  const candidates=floor.links.filter((l,i)=>!l.lock&&l.a&&l.b&&(
    i>=treeLinks||(leaf(l.a)&&quiet(l.a))||(leaf(l.b)&&quiet(l.b))));
  const want=Math.max(1,Math.round(floor.rooms.length/6));
  const goal=solve(floor);
  let placed=0;
  for(const l of rng.shuffle(candidates)){
    if(placed>=want)break;
    l.obstacle={kind:rng.pick(skillKinds),grade:1+rng.int(floor.tier)};
    const {reached,keys}=solve(floor,{tools:{}});
    if(!reached.has(floor.boss)||keys.size!==goal.keys.size)delete l.obstacle;
    else placed++;
  }
}

export function generateFloor({seed,region,tier}){
  if(!roomCounts[tier])throw RangeError('Unknown floor tier '+tier);
  if(typeof region!=='string'||!region)throw TypeError('A floor needs a region');
  for(let attempt=0;attempt<attempts;attempt++){
    const floor=build(createRng(`floor:${seed}:${region}:${tier}:${attempt}`),{seed,region,tier});
    if(floor)return floor;
  }
  throw Error(`No valid floor for ${region} tier ${tier} seed ${seed} in ${attempts} attempts`);
}
