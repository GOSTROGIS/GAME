import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { slots, bonuses, loadout, readGear, saveGear } from '../../site/fight/gear.mjs';
import { encounter, step } from '../../site/fight/encounter.mjs';
import { battleStats } from '../../site/fight/stats.mjs';

async function documentFor(file){
  const bytes=await readFile(new URL('../../site/fight/assets/'+file+'.glb',import.meta.url));
  assert.equal(bytes.toString('ascii',0,4),'glTF');
  assert.equal(bytes.readUInt32LE(8),bytes.length);
  return JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
}
const warden=await documentFor('bell-warden');
const skeleton=new Set(warden.skins[0].joints.map(i=>warden.nodes[i].name));
const gear=await documentFor('gear');
const pieces=new Map();
for(const node of gear.nodes){
  const {bone,item}=node.extras;
  assert(skeleton.has(bone),bone);
  assert(gear.meshes[node.mesh].primitives.length>=2);
  if(!pieces.has(item)) pieces.set(item,new Set());
  assert(!pieces.get(item).has(bone));
  pieces.get(item).add(bone);
}
for(const {key,items} of slots){
  assert(!pieces.has(items[0].id));
  for(const item of items.slice(1)){
    const mounts=pieces.get(item.id);
    assert(mounts?.size,item.id);
    if(key==='wrists')assert.deepEqual(mounts,new Set(['forearm.R','forearm.L']));
  }
}
assert.equal(pieces.size,6);
assert.deepEqual(bonuses({head:'tide',wrists:'alder',weight:-100}),bonuses());
assert.deepEqual(battleStats('bell-warden',{gear:bonuses()}),battleStats('bell-warden'));
const variants=new Set();
for(const head of slots[0].items){
  for(const shoulders of slots[1].items){
    for(const wrists of slots[2].items){
      const gear=bonuses({head:head.id,shoulders:shoulders.id,wrists:wrists.id});
      const stats=battleStats('bell-warden',{gear});
      assert(stats.speed>0 && stats.hp>0 && stats.damage>0);
      variants.add(JSON.stringify(gear));
    }
  }
}
assert.equal(variants.size,27);
const heavy=loadout({head:'vigil',shoulders:'vestry',wrists:'tide'});
const stats=battleStats('bell-warden',{gear:bonuses(heavy)});
assert.equal(stats.hp,118);
assert.equal(stats.damage,32);
assert(stats.weight>stats.loadLimit);
const trained=battleStats('bell-warden',{growth:{endurance:3},gear:bonuses(heavy)});
assert.equal(trained.weight,trained.loadLimit);
assert(trained.speed>stats.speed);
// Check the actual stride and hit, not just the comparison labels.
for(const gear of [bonuses(),bonuses(heavy),bonuses({head:'reed',shoulders:'alder',wrists:'thread'})]){
  const world=encounter('knucklelatch',{gear});
  const expected=battleStats('bell-warden',{gear});
  world.phase='playing';
  assert.equal(world.player.hp,expected.hp);
  const x=world.player.x;
  step(world,{x:1,z:0},1/60);
  assert(Math.abs(world.player.x-x-expected.speed/60)<1e-8);
  world.enemy.x=world.player.x+1.7;
  world.enemy.z=world.player.z;
  world.enemy.cooldown=1;
  for(let frame=0;frame<38;frame++)step(world,{x:0,z:0,attack:!frame},1/60);
  assert.equal(world.enemy.hp,world.enemy.stats.hp-expected.damage);
}
const cache=new Map();
Object.defineProperty(globalThis,'localStorage',{configurable:true,value:{
  getItem:key=>cache.get(key),setItem:(key,value)=>cache.set(key,value)
}});
assert(saveGear('bell-warden',heavy));
assert.deepEqual(readGear('bell-warden'),heavy);
assert.deepEqual(readGear('other'),loadout());
cache.set([...cache.keys()][0],'bad data');
assert.deepEqual(readGear('bell-warden'),loadout());
delete globalThis.localStorage;
assert.equal(saveGear('bell-warden',heavy),false);
console.log('Verified six fitted pieces, ten bone attachments, 27 loadouts, overload, growth and local saves.');
