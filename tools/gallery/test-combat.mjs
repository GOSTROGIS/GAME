import assert from 'node:assert/strict';
import {encounter, fighters, step} from '../../site/fight/encounter.mjs';
import {disciplines} from '../../site/fight/disciplines.mjs';

function start(options={},opponent='knucklelatch'){
  const w=encounter(opponent,options);
  w.phase='playing';
  w.enemy.stats.speed=0;
  w.enemy.cooldown=99;
  w.enemy.z=w.player.z;
  return w;
}
function advance(w,frames=1,input={}){
  for(let i=0;i<frames;i++)step(w,{x:0,z:0,...input},1/60);
}
function freeze(w){
  w.phase='paused';
  const snapshot=JSON.stringify(w);
  advance(w,300);
  assert.equal(JSON.stringify(w),snapshot);
  w.phase='playing';
}
assert.throws(()=>encounter('knucklelatch',{skills:{ranged:10000}}),RangeError);
for(const playerId of Object.keys(fighters)){
  for(const style of ['melee','ranged','magic']){
    const w=start({playerId});
    const {player:p,enemy:e}=w;
    e.x=p.x+1.25;
    advance(w,1,{[style]:true});
    assert(!p.sentence&&!p.landing,playerId);
    if(!disciplines(playerId).includes(style)){
      assert.equal(p.clip,'Idle',playerId);
      assert.equal(p.focus,100);
      assert.equal(p.stamina,p.stats.stamina);
      continue;
    }
    assert.equal(p.style,style,playerId);
    advance(w,180);
    assert.equal(e.stats.hp-e.hp,Math.round(p.stats.damage*({melee:1.5,ranged:.7,magic:1.25})[style]),playerId+' '+style);
    assert.equal(w.usage[style],e.stats.hp-e.hp);
  }
}
const shot=start({skills:{ranged:999},enemyGear:{physicalResist:.2}});
advance(shot,1,{ranged:true});
assert.equal(shot.player.stamina,84);
advance(shot,25);
assert.equal(shot.projectiles.length,1);
freeze(shot);
advance(shot,45);
assert.equal(shot.usage.ranged,Math.round(23*1.5*.7*.8));
assert.equal(shot.projectiles.length,0);
for(const style of ['ranged','magic']){
  const miss=start();
  advance(miss,1,{[style]:true});
  advance(miss,30);
  freeze(miss);
  miss.enemy.z=-2;
  advance(miss,100);
  assert.equal(miss.usage[style],0);
  assert.equal(miss.projectiles.length+miss.sigils.length,0);
}
const cast=start({enemyGear:{magicResist:.2}});
advance(cast,1,{magic:true});
assert.equal(cast.player.focus,64);
advance(cast,50);
assert.equal(cast.sigils.length,1);
assert.equal(cast.usage.magic,0);
advance(cast,30);
assert.equal(cast.usage.magic,Math.round(23*1.25*.8));
const fatal=start();
fatal.enemy.hp=3;
advance(fatal,1,{ranged:true});
advance(fatal,90);
assert.equal(fatal.phase,'won');
assert.equal(fatal.usage.ranged,3);
const spent=start();
spent.player.focus=30;
spent.player.stamina=10;
for(const style of ['melee','ranged','magic']){
  advance(spent,1,{[style]:true});
  assert.equal(spent.player.clip,'Idle');
}
function close(){
  const w=start();
  w.enemy.x=w.player.x+1.4;
  w.enemy.cooldown=0;
  return w;
}
const blocked=close();
advance(blocked,30,{guard:true});
assert.equal(blocked.player.hp,100-Math.ceil(blocked.enemy.stats.damage*.2));
assert.equal(blocked.player.stamina,100-Math.ceil(blocked.enemy.stats.damage*.85));
assert.equal(blocked.player.counter,0);
const broken=close();
broken.player.stamina=3;
advance(broken,30,{guard:true});
assert.equal(broken.player.hp,100-broken.enemy.stats.damage);
assert.equal(broken.player.clip,'Hit');
const timed=close();
advance(timed,22);
advance(timed,8,{guard:true});
assert.equal(timed.player.hp,100);
assert(timed.player.counter>0);
advance(timed,1,{melee:true});
assert.equal(timed.player.stamina,100);
assert.equal(timed.player.counter,0);
advance(timed,16);
assert.equal(timed.usage.melee,46);
for(const escape of [true,false]){
  const w=start({gear:{magicResist:.2}},'vesper-cant');
  assert.equal(w.enemy.bossPhase,1);
  w.enemy.hp=Math.floor(w.enemy.stats.hp*2/3);
  advance(w);
  assert.equal(w.enemy.bossPhase,2);
  assert.equal(w.sigils.length,1);
  freeze(w);
  advance(w,90,{x:escape?1:0});
  assert.equal(w.player.hp,100-(escape?0:Math.round(w.enemy.stats.damage*.5*.8)));
  w.enemy.hp=1;
  advance(w);
  assert.equal(w.enemy.bossPhase,3);
  assert.equal(w.sigils.length,2);
  assert(w.sigils.every(s=>s.hostile));
  const hp=w.player.hp;
  advance(w,125,{z:-1});
  assert.equal(w.player.hp,hp);
}
console.log('Alternate attacks on '+Object.keys(fighters).length+' rigs, mastery, resistance, guarding, counters and boss phases passed.');

for(const [id,count] of [['the_long_father',3],['mother_of_reeds',2],['vathriel',2]]){
  const w=start({},id);
  w.enemy.hp=1;
  advance(w);
  assert.equal(w.sigils.length,count);
  const centres=w.sigils.map(({x,z})=>[x,z]);
  if(id==='mother_of_reeds')assert.equal(centres[0][0],w.enemy.x);
  if(id==='vathriel')assert.deepEqual(centres[0],centres[1]);
  if(id==='the_long_father')assert(centres[0][1]<w.player.z&&centres[1][1]>w.player.z);
  advance(w,30,{z:1});
  assert.deepEqual(w.sigils.map(({x,z})=>[x,z]),centres);
}
