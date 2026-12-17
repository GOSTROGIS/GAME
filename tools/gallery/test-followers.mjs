import test from 'node:test';
import assert from 'node:assert/strict';
import {emptySave,parseSave,stashStack,bank} from '../../site/fight/save.mjs';
import {followerSlots,recruitChance,followerStashStack,followersOf,recruit,assign,activeFollowers,moveInSlot,checkFollowers} from '../../site/fight/followers.mjs';
import {packSize,stashSize} from '../../site/fight/sim/pack.mjs';
import {fighters} from '../../site/fight/encounter.mjs';

const known=id=>Object.hasOwn(fighters,id);
const join=(save,id)=>recruit(save,id,{roll:0,playerId:'bell-warden',known});

test('a beaten fighter joins on a one in a hundred roll',()=>{
  const save=emptySave();
  assert.equal(recruitChance,0.01);
  assert.equal(recruit(save,'alma_tern',{roll:0.01,playerId:'bell-warden',known}),false,'a roll of 0.01 misses');
  assert.equal(recruit(save,'alma_tern',{roll:0.0099,playerId:'bell-warden',known}),true);
  assert.deepEqual(followersOf(save).recruited,['alma_tern']);
  assert.equal(join(save,'alma_tern'),false,'a follower joins once');
  assert.equal(join(save,'bell-warden'),false,'the player never recruits their own body');
  assert.equal(join(save,'not_a_fighter'),false);
  assert.equal(parseSave(JSON.stringify(save)).ok,true);
});

test('new recruits fill empty slots, and three follow at once',()=>{
  const save=emptySave();
  for(const id of ['alma_tern','joss_ell','perrin_lark','kell_oren'])join(save,id);
  assert.equal(followerSlots,3);
  assert.deepEqual(activeFollowers(save),[{slot:0,id:'alma_tern'},{slot:1,id:'joss_ell'},{slot:2,id:'perrin_lark'}]);
  assert.equal(followersOf(save).recruited.length,4,'the fourth waits in the yard');
});

test('a slot keeps its pack and stash whoever holds it',()=>{
  const save=emptySave();
  for(const id of ['alma_tern','joss_ell','kell_oren'])join(save,id);
  assign(save,2,null);
  const f=followersOf(save);
  f.slots[0].pack.push({id:'tincture',n:3});
  f.slots[0].stash.push({id:'salts',n:9});
  assert.equal(assign(save,0,'kell_oren'),true);
  assert.equal(f.slots[0].who,'kell_oren');
  assert.deepEqual(f.slots[0].pack,[{id:'tincture',n:3}],'kell_oren inherits slot 1');
  assert.deepEqual(f.slots[0].stash,[{id:'salts',n:9}]);
  assert.equal(assign(save,1,'kell_oren'),true,'a follower who holds a slot swaps with the one already there');
  assert.equal(f.slots[0].who,'joss_ell');
  assert.equal(f.slots[1].who,'kell_oren');
  assert.equal(assign(save,1,'nobody'),false,'only recruits can fill a slot');
  assert.equal(assign(save,5,'alma_tern'),false);
  assert.equal(parseSave(JSON.stringify(save)).ok,true);
});

test('stacks move between a slot pack and its stash',()=>{
  const save=emptySave();join(save,'alma_tern');
  const slot=followersOf(save).slots[0];
  slot.pack.push({id:'tincture',n:5});
  assert.equal(moveInSlot(save,0,'pack','stash',0),true);
  assert.deepEqual(slot.stash,[{id:'tincture',n:5}]);
  assert.deepEqual(slot.pack,[]);
  assert.equal(moveInSlot(save,0,'stash','stash',0),false);
  slot.pack.push(...Array.from({length:packSize},()=>({id:'salts',n:5})));
  assert.equal(moveInSlot(save,0,'stash','pack',0),false,'a full pack takes nothing');
});

test('the followers part of a save is checked',()=>{
  assert.equal(followerStashStack,stashStack);
  const save=emptySave();join(save,'alma_tern');
  const bad=mutate=>{const s=structuredClone(save);mutate(s.followers);return checkFollowers(s.followers);};
  assert.equal(checkFollowers(save.followers),null);
  assert.match(bad(f=>f.slots.pop()),/3 follower slots/);
  assert.match(bad(f=>{f.slots[1].who='alma_tern';}),/slot 2/);
  assert.match(bad(f=>{f.slots[1].who='joss_ell';}),/slot 2/);
  assert.match(bad(f=>{f.recruited.push('alma_tern');}),/recruited/);
  assert.match(bad(f=>{f.slots[0].stash=Array.from({length:stashSize+1},()=>({id:'tincture',n:1}));}),/more than/);
  assert.match(bad(f=>{f.slots[0].pack=[{id:'tincture',n:99}];}),/bad count/);
  assert.match(bad(f=>{f.extra=1;}),/unknown field/);
  assert.equal(parseSave(JSON.stringify({...save,followers:{recruited:[],slots:[]}})).ok,false);
});

test('gear in a follower slot becomes owned when a run is banked',()=>{
  const save=emptySave();join(save,'alma_tern');
  followersOf(save).slots[0].stash.push({id:'armour:mail',n:1});
  bank(save,{pack:[],belt:{},keyItems:[]},'bell-warden');
  assert.ok(save.owned.includes('armour:mail'));
});

import {createParty,stepParty} from '../../site/fight/sim/party.mjs';
import {followerInputs,placeBehind,placeFor,followStep} from '../../site/fight/sim/follower-brain.mjs';

test('followers fight a room on their own and win it',()=>{
  const world=createParty({party:[{id:'p',fighterId:'bell-warden'},{id:'f1',fighterId:'alma_tern',control:'ai'},{id:'f2',fighterId:'joss_ell',control:'ai'}],
    foes:[{id:'e',fighterId:'knucklelatch'}]});
  world.phase='playing';
  const start=world.actors.find(a=>a.id==='f1');const x0=start.x;
  let t=0;
  for(;t<120&&world.phase==='playing';t+=1/60)stepParty(world,followerInputs(world,['f1','f2']),1/60);
  assert.equal(world.phase,'won','two followers beat a foe with the player standing idle');
  assert.notEqual(start.x,x0,'a follower walked to its foe');
  // The same fight gives the same result: the brain uses no clock or random.
  const again=createParty({party:[{id:'p',fighterId:'bell-warden'},{id:'f1',fighterId:'alma_tern',control:'ai'},{id:'f2',fighterId:'joss_ell',control:'ai'}],
    foes:[{id:'e',fighterId:'knucklelatch'}]});
  again.phase='playing';
  let u=0;
  for(;u<120&&again.phase==='playing';u+=1/60)stepParty(again,followerInputs(again,['f1','f2']),1/60);
  assert.equal(Math.round(u*60),Math.round(t*60));
});

test('out of a fight a follower walks to its place behind the leader',()=>{
  const leader={x:0,z:0,angle:0};
  const spot=placeBehind(leader,2);
  assert.ok(spot.z<0&&Math.abs(spot.x)<1e-9,'slot 3 stands straight behind');
  assert.ok(placeBehind(leader,0).x!==placeBehind(leader,1).x,'slots 1 and 2 stand apart');
  const step=followStep({x:0,z:-6},{x:0,z:0});
  assert.equal(step.run,true);
  assert.ok(step.z>0);
  assert.equal(followStep({x:0,z:-.2},{x:0,z:0}).x,0,'close enough stands still');
});

test('at a doorway followers stand beside the leader, not piled on the wall',()=>{
  const room={x:6,z:6};
  // The leader has just come in through the north door and faces south.
  const leader={x:0,z:5,angle:Math.PI};
  const spots=[0,1,2].map(slot=>placeFor(leader,slot,room));
  for(const p of spots)assert.ok(Math.abs(p.x)<=5.4&&Math.abs(p.z)<=5.4,'every spot is inside the room: '+JSON.stringify(p));
  for(let i=0;i<3;i++)for(let j=i+1;j<3;j++){
    const d=Math.hypot(spots[i].x-spots[j].x,spots[i].z-spots[j].z);
    assert.ok(d>=1.5,'slots '+i+' and '+j+' stand '+d.toFixed(2)+' apart');
  }
  // In the open the place behind is kept.
  const open={x:0,z:0,angle:0};
  assert.deepEqual(placeFor(open,2,room),placeBehind(open,2));
});

import {protection} from '../../site/fight/armour.mjs';
import {fittings} from '../../site/fight/gear.mjs';

test('a beast with no fitted gear can follow and fight',()=>{
  const beast=Object.keys(fighters).find(id=>!fittings.has(id));
  assert.ok(beast,'the roster has a fighter without fittings');
  const gear=protection({},beast);
  assert.deepEqual([gear.hp,gear.damage],[0,0]);
  const world=createParty({party:[{id:'p',fighterId:'bell-warden'},{id:'f0',fighterId:beast,control:'ai',gear}],foes:[{id:'e',fighterId:'knucklelatch'}]});
  assert.equal(world.actors[1].fighterId,beast);
});

test('a slot keeps its own tool belt, tools pass both ways, and the party opens the way with its best',async()=>{
  const {slotBelt,passTool,partyTools,followersOf,checkFollowers}=await import('../../site/fight/followers.mjs');
  const {createRun,doors}=await import('../../site/fight/sim/run.mjs');
  const save={version:3,stashes:{},belts:{},pack:[],keyItems:[],owned:[],kits:[],map:{}};
  const f=followersOf(save);f.recruited.push('kell_oren');f.slots[0].who='kell_oren';
  const mine={lantern:3,pry:1};
  assert.equal(passTool(save,0,mine,'lantern',true),true);
  assert.deepEqual([mine,slotBelt(save,0)],[{pry:1},{lantern:3}]);
  mine.lantern=1;
  assert.equal(passTool(save,0,mine,'lantern',false),true,'taking back swaps with the lesser lantern');
  assert.deepEqual([mine.lantern,slotBelt(save,0).lantern],[3,1]);
  assert.equal(passTool(save,0,mine,'spade',true),false,'no spade to give');
  passTool(save,0,mine,'pry',true);
  assert.deepEqual(partyTools(save),{lantern:1,pry:1});
  assert.equal(checkFollowers(save.followers),null);
  slotBelt(save,1).cutters=9;
  assert.match(checkFollowers(save.followers),/bad tool/);
  delete slotBelt(save,1).cutters;
  // A floor whose way needs a grade 2 lantern opens when a follower carries one.
  const floor={start:0,rooms:[{id:0},{id:1,foes:[]}],links:[{a:0,b:1,obstacle:{kind:'lantern',grade:2}}]};
  assert.equal(doors(createRun({floor,party:['p'],belt:{}})).at(0).open,false);
  assert.equal(doors(createRun({floor,party:['p'],belt:{},partyBelt:{lantern:2}})).at(0).open,true);
});
