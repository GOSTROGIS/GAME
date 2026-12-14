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

test('hazards pause, lock on windup and resolve through the normal damage path',()=>{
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

test('the missing rest rewards leaving and returning, or clearing both pulses',()=>{
  const routes=createExpeditions(memory());
  const play=plan=>{
    const world=ready(routes,'missing-rest');
    const p=world.player;
    world.phase='playing';
    world.enemy.stats.speed=0;
    routes.tick(world,4.1);
    const [record,command]=world.sigils;
    assert.deepEqual([record.signal,command.signal],['record','command']);
    assert.equal(command.inner,record.radius);
    assert.equal(command.delay,record.duration);
    assert(command.duration>record.duration+1);
    const hp=p.hp;
    let first;
    for(let i=0;i<155;i++){
      // An ordinary walk, with neither guard nor invulnerability.
      const z=i<26&&plan!=='wait'?1:i>=86&&i<112&&plan==='return'?-1:0;
      step(world,{x:plan==='sprint'?1:0,z},1/60);
      if(i===82){
        first=hp-p.hp;
        assert.deepEqual(world.sigils,[command]);
        world.phase='paused';
        const left=command.remaining;
        step(world,{x:0,z:0},5);
        assert.equal(command.remaining,left);
        world.phase='playing';
      }
    }
    assert.deepEqual(world.sigils,[]);
    return [first,hp-p.hp-first];
  };
  assert.deepEqual(play('return'),[0,0]);
  assert.deepEqual(play('sprint'),[0,0]);
  assert.deepEqual(play('wait'),[8,0]);
  assert.deepEqual(play('linger'),[0,8]);
});

test('the pane opens only in the expedition and its crossing notes spare the recorded centre',()=>{
  const routes=createExpeditions(memory());
  for(const id of ['bram_kettle','orik_senn','dravik_soot']){
    const floor=ready(routes,'missing-rest');
    assert.equal(floor.opponent,id);
    floor.phase='won';
    assert(routes.finish(floor));
  }
  const world=ready(routes,'missing-rest');
  assert.equal(world.opponent,'nyx_vey');
  assert.equal(world.enemy.bossPhase,1);
  const free=encounter('nyx_vey',{tier:4});
  assert.equal(free.enemy.bossPhase,0);
  assert.equal(free.enemy.stats.group,'register');
  assert.equal(free.enemy.stats.level,world.enemy.stats.level);
  world.enemy.stats.speed=0;
  world.phase='playing';
  for(const [hp,count] of [[world.enemy.stats.hp/2,2],[1,4]]){
    world.enemy.hp=hp;
    step(world,{x:0,z:0},1/60);
    assert.equal(world.sigils.length,count);
    const {x,z}=world.player;
    assert(world.sigils.every(m=>Math.hypot(x-m.x,z-m.z)>m.radius));
    if(count===4)assert.deepEqual(world.sigils.map(s=>s.duration).sort(),[1.36,1.36,2.22,2.22]);
    for(let i=0;i<150;i++)step(world,{x:0,z:0},1/60);
    assert.equal(world.sigils.length,0);
    assert.equal(world.player.hp,world.player.stats.hp);
  }
});

test('the Wax Chart turns the safe gaps and keeps Tallow’s guardian role in the kitchen',()=>{
  const routes=createExpeditions(memory());
  for(let depth=1;depth<=4;depth++){
    const world=ready(routes,'wax-chart');
    assert.equal(world.depth,depth);
    assert.equal(world.enemy.stats.group,depth===4?'bosses':'cast');
    world.phase='playing';
    for(const rotation of [0,Math.PI/4]){
      routes.tick(world,rotation?7-.65*depth:4.5-.45*depth);
      const [centre,...candles]=world.sigils;
      assert.equal(candles.length,4);
      const gap=rotation+Math.PI/4;
      for(const mark of candles){
        assert(mark.remaining<centre.remaining);
        assert(Math.hypot(mark.x-centre.x,mark.z-centre.z)>mark.radius+centre.radius);
        assert(Math.hypot(mark.x-centre.x-1.61*Math.cos(gap),mark.z-centre.z-1.61*Math.sin(gap))>mark.radius);
      }
      assert(Math.abs(candles[0].x-centre.x-1.61*Math.cos(rotation))<1e-6);
      world.sigils.length=0;
    }
    world.phase='won';
    routes.finish(world);
  }
  assert.equal(routes.status(player,'wax-chart').clears,1);
  assert.equal(encounter('mother_tallow').enemy.stats.group,'cast');
});

test('the Borrowed Pulse punishes early exits and lets the player walk out on the second beat',()=>{
  function play(start){
    const routes=createExpeditions(memory());
    const world=ready(routes,'borrowed-pulse');
    world.phase='playing';
    world.enemy.stats.speed=0;
    routes.tick(world,4.1);
    const [band,heart]=world.sigils;
    assert.equal(band.inner,heart.radius);
    assert.equal(heart.delay,band.duration);
    assert.deepEqual([band.signal,heart.signal],['command','record']);
    const hp=world.player.hp;
    let first;
    for(let i=0;i<154;i++){
      step(world,{x:0,z:i>=start&&i<start+28?1:0},1/60);
      if(i===83)first=hp-world.player.hp;
    }
    assert.equal(world.sigils.length,0);
    return [first,hp-world.player.hp-first];
  }
  assert.deepEqual(play(0),[8,0]);
  assert.deepEqual(play(85),[0,0]);
  assert.deepEqual(play(Infinity),[0,8]);
});
