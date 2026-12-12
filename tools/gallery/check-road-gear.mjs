// Exercise the browser's actual Three bindings in Node without image decoders.
import {registerHooks} from 'node:module';
import assert from 'node:assert/strict';
import {T,three,readActor,accessories} from './socket-body.mjs';
import {fighters} from '../../site/fight/encounter.mjs';
import {fittings} from '../../site/fight/gear.mjs';
const hook=registerHooks({resolve(name,context,next){
 if(name==='three')return {url:three.href,shortCircuit:true};
 if(name.startsWith('three/addons/'))return {url:new URL(name.replace('three/addons/','../examples/jsm/'),three).href,shortCircuit:true};
 return next(name,context);
}});
const {pinPieces,fit,preview}=await import('../../site/fight/gear-view.mjs');
hook.deregister();
const [production,...only]=process.argv.slice(2);
if(!production)throw Error('Pass the actor-production directory, optionally followed by actor IDs');
const library=await accessories();
let fits=0,swaps=0,poses=0,attachments=0,largest=0;
for(const [id,fitting] of fittings){
 if(!fitting.sockets||(only.length&&!only.includes(id)))continue;
 const {scene,animations,hash}=await readActor(id,fighters[id],production);
 const meshes=[];
 scene.traverseVisible(o=>{if(o.isSkinnedMesh)meshes.push(o)});
 const templates=library.scene.children;
 assert.throws(()=>pinPieces(templates,fitting,'wrong body'),/Re-measure/);
 const parts=pinPieces(templates,fitting,hash);
 let enamel=0;
 for(const piece of parts)piece.traverse(o=>{
  if(o.material?.name==='March enamel'){
   enamel++;
   assert.equal(o.material.color.getHex(),fitting.enamel);
  }
 });
 assert(enamel>=parts.length,id+' has undyed regalia');
 const {stand,apply,dispose}=preview(scene,parts,fitting);
 const wear=fit(scene,parts,fitting);
 const pinned=root=>{
  const nodes=[];
  root.traverse(o=>{if(o.userData.fit===hash)nodes.push(o)});
  assert.equal(nodes.length,parts.length);
  return nodes;
 };
 const clothes=pinned(scene),copies=pinned(stand);
 const [heads,shoulders,wrists]=fitting.slots;
 for(const head of heads.items)for(const arm of shoulders.items)for(const wrist of wrists.items){
  const load={head:head.id,shoulders:arm.id,wrists:wrist.id};
  wear(load);
  apply({});
  assert(copies.every(o=>!o.visible));
  for(const o of clothes)assert.equal(o.visible,Object.values(load).includes(o.userData.item));
  apply(load);
  wear({});
  assert(clothes.every(o=>!o.visible));
  for(const o of copies)assert.equal(o.visible,Object.values(load).includes(o.userData.item));
  swaps++;
 }
 dispose();
 const pins=clothes.map(o=>{
  const {item,bone}=o.userData;
  const slot=fitting.slots.find(s=>s.items.some(i=>i.id===item));
  const socket=fitting.sockets[slot.key].find(([b])=>b===bone);
  assert.equal(o.parent.name,bone);
  const mesh=meshes[socket[7]],i=socket[8],{skinWeight,skinIndex}=mesh.geometry.attributes;
  assert.equal(mesh.skeleton.bones[skinIndex.getX(i)],o.parent);
  assert(skinWeight.getX(i)>.99999);
  return {o,mesh,i};
 });
 const target=new T.Vector3(),actual=new T.Vector3();
 function check(pose){
  scene.updateMatrixWorld(true);
  for(const {o,mesh,i} of pins){
   mesh.getVertexPosition(i,target).applyMatrix4(mesh.matrixWorld);
   const distance=o.getWorldPosition(actual).distanceTo(target);
   assert(distance<.0001,id+' '+pose+' '+o.userData.bone+' moved off garment by '+distance);
   largest=Math.max(largest,distance);
   attachments++;
  }
  poses++;
 }
 check('rest');
 scene.scale.setScalar(1.4);scene.rotation.y=1.2;scene.position.set(-1.9,0,.31);
 const mixer=new T.AnimationMixer(scene);
 for(const a of animations){
  const action=mixer.clipAction(a).setLoop(T.LoopOnce,1);
  action.clampWhenFinished=true;
  action.reset().play();
  const times=new Set(a.tracks.flatMap(track=>Array.from(track.times)));
  if(a.name==='Attack')times.add(fighters[id].impact);
  for(const time of [...times].sort((a,b)=>a-b)){
   mixer.setTime(time);check(a.name+' '+time);
  }
  action.stop();
 }
 fits++;
}
assert(fits);
console.log({fits,swaps,poses,attachments,largest});
