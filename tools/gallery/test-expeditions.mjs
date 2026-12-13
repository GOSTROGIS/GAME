import test from 'node:test';
import assert from 'node:assert/strict';
import {dungeons,createExpeditions} from '../../site/fight/expeditions.mjs';
import {encounter,step,opponents} from '../../site/fight/encounter.mjs';
import {readMastery,victory} from '../../site/fight/mastery.mjs';

const player='bell-warden';
const first=dungeons[0].id;
function memory(){
  const records=new Map();
  return {getItem:key=>records.get(key)??null,setItem:(key,value)=>records.set(key,value)};
}
function ready(routes,id=first,custom=false){
  const {floor}=routes.status(player,id);
  return routes.prepare(encounter(floor.opponent,{tier:floor.tier,custom}),id,custom);
}

test('complete every authored floor through the actual simulation and resume after reload',()=>{
  const store=memory();
  const seen=new Set();
  let mastery=readMastery(['melee','ranged','magic']);
  for(const {id,floors} of dungeons){
    assert(floors.length>=3&&floors.length<=5);
    for(const [index,floor] of floors.entries()){
      const routes=createExpeditions(store);
      const {opponent,tier}=floor;
      assert(!seen.has(opponent));
      seen.add(opponent);
      assert.equal(opponents[opponent].region,floor.region);
      assert.equal(routes.status(player,id).floor,floor);
      const world=routes.prepare(encounter(opponent,{tier,
        growth:{vigor:100,strength:80,dexterity:40,endurance:50},
        skills:{ranged:60,magic:60,melee:60}
      }),id,false);
      assert.equal(world.depth,index+1);
      assert.equal(world.dungeon,id);
      assert.equal(world.region,floor.region);
      assert.equal(world.enemy.stats.group==='bosses',index===floors.length-1);
      assert.equal(world.enemy.bossPhase,index===floors.length-1?1:0);
      world.phase='playing';
      for(let frame=0;frame<5400&&world.phase==='playing';frame++){
        routes.tick(world,1/60);
        step(world,{x:0,z:0,ranged:true,magic:world.player.focus>=40},1/60);
      }
      assert.equal(world.phase,'won',opponent);
      mastery=victory(mastery,{...world,enemy:world.enemy.stats}).next;
      assert(routes.finish(world));
      assert.equal(routes.finish(world),'');
      assert.equal(routes.status('perrin_lark',id).depth,1);
    }
    const final=createExpeditions(store).status(player,id);
    assert.equal(final.depth,1);
    assert.equal(final.clears,1);
    assert(mastery.floors.includes(id+'/'+floors.length));
  }
  assert.equal(mastery.floors.length,dungeons.length);
  assert.equal(mastery.victories,seen.size);
});

test('practice, losses, free duels, mismatched tiers and stale attempts cannot advance',()=>{
  const routes=createExpeditions(memory());
  const duel=encounter();
  assert.equal(routes.status(player,''),null);
  assert.equal(routes.prepare(duel,''),duel);
  assert.equal(duel.dungeon,undefined);
  const wrong=encounter(dungeons[0].floors[0].opponent,{tier:4});
  routes.prepare(wrong,first,false);
  assert.equal(wrong.depth,undefined);
  for(const world of [duel,wrong,ready(routes,first,true)]){
    world.phase='won';
    routes.finish(world);
    assert.equal(routes.status(player,first).depth,1);
  }
  const lost=ready(routes);
  lost.phase='lost';
  routes.finish(lost);
  assert.equal(routes.status(player,first).depth,1);
  const attempts=[ready(routes),ready(routes)];
  for(const world of attempts){
    world.phase='won';
    routes.finish(world);
    assert.equal(routes.status(player,first).depth,2);
    assert.equal(routes.status(player,dungeons[1].id).depth,1);
  }
});

test('red hazards pause, lock on windup and resolve through the normal damage path',()=>{
  const routes=createExpeditions(memory());
  for(const {id} of dungeons){
    const world=ready(routes,id);
    world.phase='paused';
    routes.tick(world,10);
    assert.equal(world.sigils.length,0);
    world.phase='playing';
    routes.tick(world,4.1);
    const seals=world.sigils;
    assert(seals.length>0&&seals.every(m=>m.hostile&&m.remaining>1));
    const {x,z}=seals[0];
    world.player.x+=1;
    routes.tick(world,.2);
    assert.deepEqual([seals[0].x,seals[0].z],[x,z]);
    Object.assign(world.player,{x,z});
    world.enemy.stats.speed=0;
    const hp=world.player.hp;
    for(let i=0;i<160;i++)step(world,{x:0,z:0},1/60);
    assert(world.player.hp<hp);
    assert.equal(world.sigils.length,0);
  }
});

test('bad or unavailable storage keeps a working session and reports unsaved progress',()=>{
  for(const data of ['{','{"depth":15,"clears":-2}',null]){
    const routes=createExpeditions({
      getItem(){if(data===null)throw Error();return data;},
      setItem(){throw Error();}
    });
    const current=routes.status(player,first);
    assert.equal(current.depth,1);
    assert.equal(current.clears,0);
    const world=ready(routes);
    world.phase='won';
    assert.match(routes.finish(world),/Session only/);
    assert.equal(routes.status(player,first).saved,false);
    assert.equal(routes.status(player,first).depth,2);
  }
});

test('the three coastal witnesses keep their own regions and the last guards only her dungeon',()=>{
  const store=memory(),id='third-knot',routes=createExpeditions(store);
  for(const place of ['Veil Coast','Gloamharbor','Veil Coast Frontier','Veil Coast']){
    const world=ready(routes,id);
    assert.equal(world.region,place);
    if(world.depth===4){
      assert.equal(world.enemy.bossPhase,1);
      assert.equal(encounter('liria_whelp').enemy.bossPhase,0);
      assert.equal(opponents.liria_whelp.group,'register');
      world.phase='playing';
      routes.tick(world,3);
      assert.deepEqual(world.sigils.map(m=>Math.round(m.duration*1000)),[1180,1760,2340]);
    }
    world.phase='won';
    routes.finish(world);
  }
  assert.equal(routes.status(player,id).clears,1);
});

test('Liria leaves a safe gap in the cord until the last phase',()=>{
  const world=encounter('liria_whelp');
  world.enemy.bossPhase=1;
  world.phase='playing';
  world.enemy.stats.speed=0;
  world.enemy.hp=world.enemy.stats.hp/2;
  const tick=()=>step(world,{x:0,z:0},1/60);
  tick();
  assert.equal(world.sigils.length,2);
  const {x,z}=world.player;
  assert(world.sigils.every(m=>Math.hypot(m.x-x,m.z-z)>m.radius));
  for(let i=0;i<100;i++)tick();
  assert.equal(world.player.hp,world.player.stats.hp);
  world.enemy.hp=1;
  tick();
  assert.equal(world.sigils.length,3);
  const last=world.sigils.at(-1);
  assert.deepEqual([last.x,last.z],[x,z]);
  assert(last.remaining>world.sigils[0].remaining);
  for(let i=0;i<140;i++)tick();
  assert(world.player.hp<world.player.stats.hp);
});
