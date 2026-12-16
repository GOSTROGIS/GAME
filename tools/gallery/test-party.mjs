import test from 'node:test';
import assert from 'node:assert/strict';
import {connect} from '../../site/fight/encounter.mjs';
import {createParty,stepParty,living,holders,tokensPerTarget,reviveShare,room} from '../../site/fight/sim/party.mjs';

const dt=1/60;
const play=world=>Object.assign(world,{phase:'playing'});
const pair=()=>play(createParty({
  party:[{id:'a',fighterId:'bell-warden'},{id:'b',fighterId:'bell-warden'}],
  foes:[{id:'x',fighterId:'knucklelatch'}]
}));
// Close on the target and strike whenever the stroke is ready.
function chase(world,id){
  const a=world.actors.find(x=>x.id===id);
  const t=world.actors.find(x=>x.id===a.targetId)??living(world,'foes')[0];
  if(!t)return {x:0,z:0};
  const dx=t.x-a.x,dz=t.z-a.z,d=Math.hypot(dx,dz);
  return {x:d>1.6?dx/d:0,z:d>1.6?dz/d:0,attack:d<=1.9};
}
const run=(world,frames,drive=()=>({}))=>{for(let i=0;i<frames&&world.phase==='playing';i++)stepParty(world,drive(world),dt);};

test('a party room places both sides inside its bounds',()=>{
  const w=pair();
  assert.equal(w.actors.length,3);
  assert.deepEqual(w.actors.map(a=>a.side),['party','party','foes']);
  for(const a of w.actors){
    assert(Math.abs(a.x)<=room.standard.x&&Math.abs(a.z)<=room.standard.z);
    assert.deepEqual(a.bounds,room.standard);
  }
  assert.throws(()=>createParty({party:[{id:'a',fighterId:'bell-warden'}],foes:[{id:'a',fighterId:'knucklelatch'}]}),/unique/);
});

test('movement stops at the room walls, which are wider than the duel arena',()=>{
  const w=pair();
  run(w,600,()=>({a:{x:-1,z:1}}));
  const a=w.actors[0];
  assert.equal(a.x,-room.standard.x);
  assert.equal(a.z,room.standard.z);
  assert(room.standard.x>4.6);
});

test('no more than two foes wind up against one fighter at once',()=>{
  const w=play(createParty({
    party:[{id:'a',fighterId:'bell-warden'}],
    foes:['w','x','y','z'].map(id=>({id,fighterId:'knucklelatch'}))
  }));
  const a=w.actors[0];
  a.hp=a.stats.hp=1e6;
  let most=0,circled=false;
  for(let i=0;i<900&&w.phase==='playing';i++){
    stepParty(w,{},dt);
    most=Math.max(most,holders(w,a));
    circled||=living(w,'foes').some(e=>e.clip==='Move'&&Math.hypot(e.x-a.x,e.z-a.z)<=e.stats.engage);
  }
  assert.equal(most,tokensPerTarget);
  assert(circled,'a foe without a token circles inside its engage range');
});

test('a foe fights the party member with the most threat, not the nearest',()=>{
  const w=pair();
  const [a,b,x]=w.actors;
  a.x=x.x-1.5;a.z=x.z;b.x=-6;b.z=-4;
  x.threat.b=50;
  run(w,1);
  assert.equal(x.targetId,'b');
  delete x.threat.b;
  run(w,1);
  assert.equal(x.targetId,'a');
});

test('damage from party fighters builds threat on the foe they hit',()=>{
  const w=pair();
  const [a,,x]=w.actors;
  connect(w,a,x,10,'melee',false);
  assert.equal(x.threat.a,10);
});

test('one authored sweep catches every foe inside it',()=>{
  const w=play(createParty({
    party:[{id:'a',fighterId:'bell-warden'}],
    foes:[{id:'x',fighterId:'knucklelatch'},{id:'y',fighterId:'knucklelatch'}]
  }));
  const [a,x,y]=w.actors;
  a.x=0;a.z=0;x.x=1.2;x.z=.25;y.x=1.2;y.z=-.25;
  for(const e of [x,y])e.cooldown=99;
  run(w,1,()=>({a:{x:0,z:0,attack:true}}));
  run(w,40);
  assert(x.hp<x.stats.hp,'first foe hit');
  assert(y.hp<y.stats.hp,'second foe hit');
});

test('a downed ally stands again after three seconds beside a friend',()=>{
  const w=pair();
  const [a,b,x]=w.actors;
  x.cooldown=1e9;x.x=7;x.z=5;x.stats.speed=0;
  connect(w,x,b,1e6,'melee',true);
  assert(b.downed);
  assert.equal(w.phase,'playing');
  a.x=b.x+.9;a.z=b.z;
  run(w,170);
  assert(b.downed,'still down before three seconds');
  run(w,20);
  assert(!b.downed);
  assert.equal(b.hp,Math.round(b.stats.hp*reviveShare));
  assert.equal(b.revives,1);
});

test('the party wins when every foe is down and loses when every member is down',()=>{
  const win=pair();
  connect(win,win.actors[0],win.actors[2],1e6,'melee',true);
  assert.equal(win.phase,'won');
  const loss=pair();
  connect(loss,loss.actors[2],loss.actors[0],1e6,'melee',true);
  assert.equal(loss.phase,'playing');
  connect(loss,loss.actors[2],loss.actors[1],1e6,'melee',true);
  assert.equal(loss.phase,'lost');
});

test('two against three fights to a result',()=>{
  const w=play(createParty({
    party:[{id:'a',fighterId:'bell-warden'},{id:'b',fighterId:'bell-warden'}],
    foes:['x','y','z'].map(id=>({id,fighterId:'knucklelatch'}))
  }));
  run(w,60*180,world=>({a:chase(world,'a'),b:chase(world,'b')}));
  assert(['won','lost'].includes(w.phase),w.phase);
});

test('the same inputs give the same world after 3,600 steps',()=>{
  const make=()=>play(createParty({
    party:[{id:'a',fighterId:'bell-warden'},{id:'b',fighterId:'bell-warden'}],
    foes:['x','y','z'].map(id=>({id,fighterId:'knucklelatch'}))
  }));
  const one=make(),two=make();
  const drive=world=>({a:chase(world,'a'),b:{...chase(world,'b'),guard:world.actors[1].age%2<.3}});
  for(let i=0;i<3600;i++){stepParty(one,drive(one),dt);stepParty(two,drive(two),dt);}
  assert.equal(JSON.stringify(one),JSON.stringify(two));
});
