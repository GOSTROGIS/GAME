import test from 'node:test';
import assert from 'node:assert/strict';
import {fighters} from '../../site/fight/encounter.mjs';
import {dungeons} from '../../site/fight/expeditions.mjs';
import {generateFloor,solve,neighbours} from '../../site/fight/sim/floor.mjs';
import {spawnPool,regionalBoss,populate,storyFloor,roomFoes,regionFighters} from '../../site/fight/sim/spawns.mjs';
import {createRun,doors,move,clearRoom,rest,die,gather,touchBloodstain} from '../../site/fight/sim/run.mjs';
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
      if(r.kind==='boss'){assert.deepEqual(r.foes,[{fighterId:f.guardian,tier}]);continue;}
      const [low,high]=roomFoes[r.size];
      assert(r.foes.length>=low&&r.foes.length<=high);
      for(const foe of r.foes){assert.notEqual(foe.fighterId,f.guardian);assert.equal(foe.tier,tier);}
    }
  }
  const a=populate(generateFloor({seed:5,region:'Dunmire',tier:2}));
  assert.deepEqual(populate(generateFloor({seed:5,region:'Dunmire',tier:2})),a);
});

test('story route floors keep their authored guardians, lore and hazards',()=>{
  for(const route of dungeons)route.floors.forEach((stage,i)=>{
    const f=storyFloor(route.id,i,11);
    assert.equal(f.guardian,stage.opponent);
    assert(fighters[f.guardian],stage.opponent+' is not playable');
    assert.equal(f.region,stage.region);
    assert.equal(f.tier,stage.tier);
    assert.deepEqual(f.story,{route:route.id,name:stage.name,lore:stage.lore,hazard:stage.hazard});
    assert.equal(f.rooms[f.boss].foes[0].fighterId,stage.opponent);
  });
  assert.throws(()=>storyFloor('reed-tithe',4,1),/no floor 5/);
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

test('a full run clears every floor and hands gathered items to the inventory',()=>{
  for(const tier of [1,2,3,4])for(let seed=1;seed<=300;seed++){
    const floor=populate(generateFloor({seed,region:'Cinderward',tier}));
    const run=createRun({floor,party:['bell-warden','ally'],inventory:['ration']});
    gather(run,'ash coin');
    playThrough(run);
    assert.equal(run.phase,'complete',`seed ${seed} tier ${tier}`);
    assert.deepEqual(run.inventory,['ration','ash coin']);
    assert.deepEqual(run.gathered,[]);
  }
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

test('the bloodstain holds gathered items, comes back on touch and is lost on a second death',()=>{
  const floor=populate(generateFloor({seed:8,region:'Hollow Abbey',tier:2}));
  const run=createRun({floor,party:['a']});
  const to=doors(run).find(d=>d.open).to;
  move(run,to);gather(run,'wax seal');
  die(run,{x:2.345,z:-99});
  assert.equal(run.room,floor.start);
  assert.deepEqual(run.gathered,[]);
  assert.deepEqual(run.bloodstain,{room:to,x:2.35,z:-floorHalf(floor,to).z,items:['wax seal']});
  assert.equal(touchBloodstain(run,{x:2.35,z:0}),false,'the stain is in another room');
  move(run,to);
  assert.equal(touchBloodstain(run,{x:2.3,z:-floorHalf(floor,to).z+.5}),true);
  assert.deepEqual(run.gathered,['wax seal']);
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
    gather(run,'item');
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
