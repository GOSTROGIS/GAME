import assert from 'node:assert/strict';
import { registerHooks } from 'node:module';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fighters } from '../../site/fight/encounter.mjs';
import { battleStats, beastAnatomy } from '../../site/fight/stats.mjs';
import { fittings, bonuses, saveGear } from '../../site/fight/gear.mjs';
import { armourOptions, outfit, protection, saveOutfit, readOutfit } from '../../site/fight/armour.mjs';
import { three, readActor, T } from './socket-body.mjs';

const hook=registerHooks({resolve(name,context,next){
  if(name==='three')return {url:three.href,shortCircuit:true};
  if(name.startsWith('three/addons/'))return {url:new URL(name.replace('three/addons/','../examples/jsm/'),three).href,shortCircuit:true};
  return next(name,context);
}});
const {clad}=await import('../../site/fight/gear-view.mjs');
hook.deregister();

const storage=new Map();
Object.defineProperty(globalThis,'localStorage',{value:{
  getItem:key=>storage.get(key),setItem:(key,value)=>storage.set(key,value)
}});
const warden='bell-warden';
saveGear(warden,{wrists:'tide'});
assert.equal(readOutfit(warden).wrists,'tide');
saveOutfit(warden,{armour:'plate',head:'reed'},'player');
saveOutfit(warden,{armour:'silk',head:'vigil'},'enemy');
assert.equal(readOutfit(warden,'enemy').armour,'silk');
assert.equal(readOutfit(warden,'player').armour,'plate');
assert.equal(readOutfit(warden,'player').head,'reed');
assert.equal(outfit({armour:'unknown'},warden).armour,'original');
assert.equal(battleStats(warden,{gear:protection({armour:'plate',wrists:'tide'},warden)}).weight,48);

const [production,...only]=process.argv.slice(2);
let count=0;
for(const [id,spec] of Object.entries(fighters)){
  if(only.length&&!only.includes(id))continue;
  if(beastAnatomy(id)){
    assert.deepEqual(armourOptions(id),[]);
    continue;
  }
  count++;
  const choices=armourOptions(id);
  assert.equal(choices.length,5,id);
  const stats=choices.map(({id:armour})=>battleStats(id,{gear:protection({armour},id)}));
  assert.deepEqual(stats[0],battleStats(id,{gear:bonuses({},id)}));
  assert.equal(new Set(stats.map(s=>s.weight)).size,5);
  assert(stats[4].physicalResist>stats[1].physicalResist);
  assert(stats[4].magicResist<stats[1].magicResist);
  assert(stats[4].speed<stats[1].speed&&stats[4].stamina<stats[2].stamina);
  if(!production)continue;
  const {scene,animations}=await readActor(id,spec,production);
  // readActor strips materials to avoid texture decoding. Restore names to
  // test the ornamental exclusions against the actual exported primitives.
  const bytes=await readFile(spec.key?resolve(production,spec.url.split('/actor-production/')[1]):new URL('../../site/fight/assets/'+id+'.glb',import.meta.url));
  const doc=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
  const names=doc.meshes.flatMap(m=>m.primitives.map(p=>doc.materials[p.material]?.name??''));
  let index=0;
  scene.traverse(o=>{if(o.isMesh)o.material={name:names[index++]??''};});
  const rig=clad(scene,'plate',fittings.get(id).span);
  assert(rig.layers.length,id+' has no coverage');
  const mixer=new T.AnimationMixer(scene);
  const attack=animations.find(a=>a.name==='Attack');
  mixer.clipAction(attack).play();
  mixer.setTime(attack.duration/2);
  scene.updateMatrixWorld(true);
  for(const {source,layer} of rig.layers){
    assert.equal(source.skeleton,layer.skeleton);
    const v=layer.geometry.index.getX(0);
    const a=source.getVertexPosition(v,new T.Vector3());
    const b=layer.getVertexPosition(v,new T.Vector3());
    assert(a.distanceTo(b)<.00001,id+' drifts during attacks');
  }
  rig.dispose();
  assert(rig.layers.every(({layer})=>!layer.parent));
}
assert(count);
console.log('Armour and legacy saves checked for '+count+' humanoids'+(production?' including animated rigs':''));
