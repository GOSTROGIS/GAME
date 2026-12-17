import test from 'node:test';
import assert from 'node:assert/strict';
import {fighters} from '../../site/fight/encounter.mjs';
import {dungeons} from '../../site/fight/expeditions.mjs';
import {generateFloor,solve,neighbours} from '../../site/fight/sim/floor.mjs';
import {spawnPool,regionalBoss,populate,storyFloor,roomFoes,regionFighters,descentRank,descentFor} from '../../site/fight/sim/spawns.mjs';
import {foeCap} from '../../site/fight/stats.mjs';
import {createParty} from '../../site/fight/sim/party.mjs';
import {createRun,doors,move,clearRoom,rest,die,gather,use,found,touchBloodstain} from '../../site/fight/sim/run.mjs';
import {createRng} from '../../site/fight/sim/rng.mjs';
import regions from '../../site/fight/data/regions.json' with {type:'json'};

const regionNames=Object.keys(regions.regions);

test('every region has a playable spawn pool and a boss',()=>{
  for(const region of regionNames){
    const pool=spawnPool(region);
    assert(pool.length,region+' has no spawn pool');
    for(const id of pool){assert(fighters[id]);assert.equal(fighters[id].region,region);}
    assert(fighters[regionalBoss(region)],region+' has no playable boss');
  }
});

test('a story region is guarded by its first route guardian',()=>{
  assert.equal(regionalBoss('Dunmire'),'mother_of_reeds');
  assert.equal(regionalBoss('Hollow Abbey'),'abbot_of_exact_words');
  assert.equal(regionalBoss('Cinderward'),'sethra_flux');
  const meridian=regionFighters('White Meridian');
  assert(meridian.includes(regionalBoss('White Meridian')));
});

test('populated rooms follow the room size, and only the boss room holds the boss',()=>{
  for(const tier of [1,2,3,4])for(let seed=1;seed<=200;seed++){
    const f=populate(generateFloor({seed,region:'Graven March',tier}));
    for(const r of f.rooms){
      if(r.kind==='start'){assert.equal(r.foes.length,0);continue;}
      if(r.kind==='boss'){assert.equal(r.foes.length,1);assert.equal(r.foes[0].fighterId,f.guardian);assert.equal(r.foes[0].tier,tier);continue;}
      const [low,high]=roomFoes[r.size];
      assert(r.foes.length>=low&&r.foes.length<=high);
      for(const foe of r.foes){assert.notEqual(foe.fighterId,f.guardian);assert.equal(foe.tier,tier);}
    }
  }
  const a=populate(generateFloor({seed:5,region:'Dunmire',tier:2}));
  assert.deepEqual(populate(generateFloor({seed:5,region:'Dunmire',tier:2})),a);
});

test('each floor deeper builds stronger foes, up to the foe cap, and no two alike',()=>{
  assert.equal(descentRank(1),10);
  let last=0;
  for(const d of [1,2,10,50,100,200,252])assert(descentRank(d)>last),last=descentRank(d);
  assert.equal(descentRank(10000),foeCap);
  const deep=populate(generateFloor({seed:7,region:'Dunmire',tier:1}),{descent:120});
  const foes=deep.rooms.flatMap(r=>r.foes);
  const builds=new Set(foes.map(f=>JSON.stringify(f.build)));
  assert.equal(builds.size,foes.length,'every foe has its own build');
  for(const f of foes)assert(Math.max(...Object.values(f.build))===descentRank(120)-10&&f.epithet);
  // Away fighters join the region's own.
  const bodies=new Set(Array.from({length:40},(_,i)=>populate(generateFloor({seed:i+1,region:'Dunmire',tier:1})).rooms.flatMap(r=>r.foes.map(f=>f.fighterId))).flat());
  assert(bodies.size>regionFighters('Dunmire').length,'foes come from beyond the region');
  const party=createParty({party:[{id:'p',fighterId:'bell-warden'}],foes:[{id:'e',...populate(generateFloor({seed:7,region:'Dunmire',tier:1}),{descent:400}).rooms.find(r=>r.foes.length).foes[0]}]});
  assert(party.actors[1].stats.hp>6223,'the deepest foes outlast a capped player');
});

test('story route floors keep their authored guardians, lore and hazards',()=>{
  for(const route of dungeons)route.floors.forEach((stage,i)=>{
    const f=storyFloor(route.id,i);
    assert.equal(f.guardian,stage.opponent);
    assert(fighters[f.guardian],stage.opponent+' is not playable');
    assert.equal(f.region,stage.region);
    assert.equal(f.tier,stage.tier);
    assert.deepEqual(f.story,{route:route.id,name:stage.name,lore:stage.lore,hazard:stage.hazard});
    assert.equal(f.rooms[f.boss].foes[0].fighterId,stage.opponent);
  });
  assert.throws(()=>storyFloor('reed-tithe',4),/no floor 5/);
});

test('story floors are set, and scale on request with the same rooms and faces',()=>{
  const route=dungeons[0];
  const a=storyFloor(route.id,0),b=storyFloor(route.id,0);
  assert.deepEqual(a,b,'a story floor is the same on every walk');
  assert.equal(a.scaled,false);
  const depth=descentFor(800);
  assert(descentRank(depth)>=800&&descentRank(depth-1)<800);
  const s=storyFloor(route.id,0,{descent:depth});
  assert.equal(s.scaled,true);
  assert.deepEqual(s.rooms.map(r=>r.foes.map(f=>f.fighterId+f.epithet)),a.rooms.map(r=>r.foes.map(f=>f.fighterId+f.epithet)));
  for(const f of s.rooms.flatMap(r=>r.foes))assert.equal(Math.max(...Object.values(f.build)),descentRank(depth)-10);
});

// Walk a whole floor the way a player would: head for the nearest room not
// yet cleared through open doors, clear it, and end on the boss.
function playThrough(run){
  for(let guard=0;guard<400&&run.phase!=='complete';guard++){
    if(run.phase==='fighting'){clearRoom(run);continue;}
    move(run,nextStep(run));
  }
  return run;
}
function nextStep(run){
  const first=new Map(),queue=[run.room];
  first.set(run.room,null);
  while(queue.length){
    const id=queue.shift();
    if(!run.cleared.includes(id))return first.get(id);
    for(const d of doors({...run,room:id}))if(d.open&&!first.has(d.to)){
      first.set(d.to,first.get(id)??d.to);
      queue.push(d.to);
    }
  }
  throw Error('No uncleared room is reachable');
}

test('a full run clears every floor without tools and keeps what was found',()=>{
  for(const tier of [1,2,3,4])for(let seed=1;seed<=300;seed++){
    const floor=populate(generateFloor({seed,region:'Cinderward',tier}));
    const run=createRun({floor,party:['bell-warden','ally'],pack:[{id:'tincture',n:2}]});
    assert.equal(gather(run,'tincture'),'slot');
    assert.equal(gather(run,'armour:mail'),'slot');
    playThrough(run);
    assert.equal(run.phase,'complete',`seed ${seed} tier ${tier}`);
    assert.deepEqual(run.pack,[{id:'tincture',n:3},{id:'armour:mail',n:1}]);
    assert.deepEqual(found(run),[]);
  }
});

test('skill doors refuse the party until it carries the right tool',()=>{
  let checked=0;
  for(let seed=1;seed<=300;seed++){
    const floor=populate(generateFloor({seed,region:'Dunmire',tier:3}));
    for(const l of floor.links.filter(l=>l.obstacle)){
      const {kind,grade}=l.obstacle;
      const bare=createRun({floor,party:['a']});
      assert.throws(()=>move({...bare,room:l.a},l.b),/needs a/);
      if(grade>1)assert.throws(()=>move({...bare,room:l.a,belt:{[kind]:grade-1}},l.b),/needs a/);
      assert.equal(move({...bare,room:l.a,belt:{[kind]:grade}},l.b).room,l.b);
      checked++;
    }
  }
  assert.ok(checked>300);
});

test('consumables are spent one at a time and the belt and key slot survive death',()=>{
  const floor=populate(generateFloor({seed:5,region:'Dunmire',tier:2}));
  const run=createRun({floor,party:['a'],pack:[{id:'tincture',n:1}],belt:{lantern:2},keyItems:['key:wax_seal']});
  assert.deepEqual(use(run,'tincture'),{hp:.35});
  assert.equal(use(run,'tincture'),null);
  assert.equal(use(run,'armour:mail'),null);
  move(run,doors(run).find(d=>d.open).to);
  gather(run,'tool:pry:3');gather(run,'key:iron_tally');
  die(run,{x:0,z:0});
  assert.deepEqual(run.belt,{lantern:2,pry:3});
  assert.deepEqual(run.keyItems,['key:wax_seal','key:iron_tally']);
  assert.equal(run.bloodstain,null,'tools and key items never form a stain');
});

test('a stain larger than the free slots returns what fits and keeps the rest',()=>{
  const floor=populate(generateFloor({seed:9,region:'Dunmire',tier:2}));
  const run=createRun({floor,party:['a']});
  const to=doors(run).find(d=>d.open).to;
  move(run,to);
  for(let i=0;i<4;i++)gather(run,'armour:silk');
  die(run,{x:0,z:0});
  for(let i=0;i<10;i++)assert.equal(gather(run,'armour:hide'),'slot');
  move(run,to);
  assert.equal(touchBloodstain(run,{x:0,z:0}),true);
  assert.equal(run.pack.length,12);
  assert.deepEqual(run.bloodstain.items,[{id:'armour:silk',n:2}]);
  run.pack.splice(0,2);
  touchBloodstain(run,{x:0,z:0});
  assert.equal(run.bloodstain,null);
});

test('locked doors refuse the party until the key is found',()=>{
  for(let seed=1;seed<=200;seed++){
    const floor=populate(generateFloor({seed,region:'Dunmire',tier:4}));
    assert(!floor.links.some(l=>l.lock&&(l.a===floor.start||l.b===floor.start)),'the start room never opens onto a lock');
    const run=createRun({floor,party:['a']});
    for(const lock of floor.links.filter(l=>l.lock)){
      assert.throws(()=>move({...run,room:lock.a},lock.b),/locked/);
      const held={...run,room:lock.a,keys:[lock.lock.colour+' '+lock.lock.shape]};
      assert.equal(move(held,lock.b).room,lock.b);
    }
  }
});

test('resting heals and wakes cleared rooms, and only works at a rest point',()=>{
  const floor=populate(generateFloor({seed:3,region:'Dunmire',tier:3}));
  const run=createRun({floor,party:['a','b']});
  const first=doors(run).find(d=>d.open);
  move(run,first.to);clearRoom(run);
  run.vitals[0].hp=.2;
  const restRoom=floor.rooms[first.to].rest;
  if(!restRoom)assert.throws(()=>rest(run),/no rest point/);
  move(run,floor.start);
  rest(run);
  assert.equal(run.vitals[0].hp,1);
  assert(!run.cleared.includes(first.to));
  assert.equal(run.lastRest,floor.start);
});

test('the bloodstain holds found items, comes back on touch and is lost on a second death',()=>{
  const floor=populate(generateFloor({seed:8,region:'Hollow Abbey',tier:2}));
  const run=createRun({floor,party:['a']});
  const to=doors(run).find(d=>d.open).to;
  move(run,to);gather(run,'armour:silk');
  die(run,{x:2.345,z:-99});
  assert.equal(run.room,floor.start);
  assert.deepEqual(run.pack,[]);
  assert.deepEqual(run.bloodstain,{room:to,x:2.35,z:-floorHalf(floor,to).z,items:[{id:'armour:silk',n:1}]});
  assert.equal(touchBloodstain(run,{x:2.35,z:0}),false,'the stain is in another room');
  move(run,to);
  assert.equal(touchBloodstain(run,{x:2.3,z:-floorHalf(floor,to).z+.5}),true);
  assert.deepEqual(run.pack,[{id:'armour:silk',n:1,found:1}]);
  assert.equal(run.bloodstain,null);
  die(run,{x:0,z:0});
  die(run,{x:0,z:0});
  assert.equal(run.bloodstain,null,'dying before recovery removes the stain');
  assert.equal(run.deaths,3);
});
const floorHalf=(floor,id)=>({standard:{x:8,z:5.5},large:{x:11,z:7.5},boss:{x:13,z:9}})[floor.rooms[id].size];

test('the bloodstain lands in the same room and position after a save and rebuild, for any seed',()=>{
  for(const tier of [1,2,3,4])for(let seed=1;seed<=10000;seed++){
    const floor=populate(generateFloor({seed,region:'Veil Coast',tier}));
    const run=createRun({floor,party:['a']});
    const where=createRng('death:'+seed+':'+tier);
    move(run,where.pick(doors(run).filter(d=>d.open)).to);
    gather(run,'tincture');
    const x=(where.next()-.5)*40,z=(where.next()-.5)*40;
    die(run,{x,z});
    const saved=JSON.parse(JSON.stringify({...run,floor:{seed,region:'Veil Coast',tier}}));
    const rebuilt={...saved,floor:populate(generateFloor(saved.floor))};
    assert.deepEqual(rebuilt.floor,floor);
    assert.deepEqual(rebuilt.bloodstain,run.bloodstain);
    const half=floorHalf(floor,run.bloodstain.room);
    assert(Math.abs(run.bloodstain.x)<=half.x&&Math.abs(run.bloodstain.z)<=half.z);
  }
});
