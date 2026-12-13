// Exercise the browser's actual Three bindings in Node without image decoders.
// node tools/gallery/check-fitted-gear.mjs ../GAME-production/actor-production [actor IDs]
import {readFile} from 'node:fs/promises';
import {registerHooks} from 'node:module';
import assert from 'node:assert/strict';
import {T,three,readActor} from './socket-body.mjs';
import {fighters} from '../../site/fight/encounter.mjs';
import {fittings} from '../../site/fight/gear.mjs';
const hook=registerHooks({resolve(name,context,next){
 if(name==='three')return {url:three.href,shortCircuit:true};
 if(name.startsWith('three/addons/'))return {url:new URL(name.replace('three/addons/','../examples/jsm/'),three).href,shortCircuit:true};
 return next(name,context);
}});
const {fit,preview}=await import('../../site/fight/gear-view.mjs');
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
hook.deregister();
const [production,...only]=process.argv.slice(2);
if(!production)throw Error('Pass the actor-production directory, optionally followed by actor IDs');
let fits=0,swaps=0,poses=0,attachments=0,largest=0;
const actors=only.length?only:[...fittings].filter(([,v])=>!v.sockets).map(([id])=>id);
for(const id of actors){
 const fitting=fittings.get(id);
 assert(fitting&&!fitting.sockets,'Expected a custom outfit for '+id);
 const {scene,animations,hash}=await readActor(id,fighters[id]??{},production);
 assert(animations.length,id+' missing animations');
 const meshes=[];
 scene.traverseVisible(o=>{if(o.isSkinnedMesh)meshes.push(o)});
 const bytes=await readFile(new URL('../../site/fight/assets/'+fitting.file,import.meta.url));
 const parts=(await new GLTFLoader().parseAsync(new Uint8Array(bytes).buffer,'')).scene.children;
 // The local Warden predates digest metadata. Its model is pinned by check-gear.mjs.
 const digest=id==='bell-warden'?undefined:hash;
 assert(parts.every(p=>p.userData.fit===digest&&p.userData.item&&p.userData.bone),id);
 const {stand,apply,dispose}=preview(scene,parts,fitting);
 const wear=fit(scene,parts,fitting);
 const pinned=root=>{
  const nodes=[];
  root.traverse(o=>{if(o.userData.item&&o.userData.fit===digest)nodes.push(o)});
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

 scene.updateMatrixWorld(true);
 // Compare each attachment with a garment vertex fully weighted to the
 // same joint. The distance in model units must survive movement, outer
 // scene scaling and all six actions. Individual Blender contact reviews
 // establish the rest fit, which this check uses as the reference.
 const pins=clothes.map(o=>{
  const bone=T.PropertyBinding.sanitizeNodeName(o.userData.bone);
  assert.equal(o.parent.name,bone);
  const box=new T.Box3().setFromObject(o),center=box.getCenter(new T.Vector3());
  const local=o.worldToLocal(center.clone());
  const xyz=new T.Vector3();
  let nearest=Infinity,best;
  for(const mesh of meshes){
   const idx=mesh.skeleton.bones.indexOf(o.parent);
   if(idx===-1)continue;
   const {position,skinWeight,skinIndex}=mesh.geometry.attributes;
   for(let i=0;i<position.count;i++){
    if(skinIndex.getX(i)!==idx||skinWeight.getX(i)<.99999)continue;
    mesh.getVertexPosition(i,xyz).applyMatrix4(mesh.matrixWorld);
    const d=center.distanceTo(xyz);
    if(d<nearest){nearest=d;best={mesh,i}}
   }
  }
  if(!best){
   // Joss and Halric have blended sleeve weights. Compare their
   // attachments to the authored bind transform at those joints.
   const blended=(id==='joss_ell'&&bone==='Arm-1')||
     (id==='halric_penn'&&['Arm-1','Arm1'].includes(bone));
   assert(blended,id+' '+bone+' has no rigid surface');
   const skin=meshes.find(mesh=>mesh.skeleton.bones.includes(o.parent));
   assert(skin,id+' '+bone+' missing from skeleton');
   const idx=skin.skeleton.bones.indexOf(o.parent);
   const rest=skin.matrixWorld.clone();
   const mesh=parts.find(p=>p.userData.item===o.userData.item&&p.userData.bone===o.userData.bone);
   const bind=local.clone().applyMatrix4(mesh.matrix).applyMatrix4(rest).applyMatrix4(skin.skeleton.boneInverses[idx]);
   return {o,bind,local,nearest:0};
  }
  return {o,...best,local,nearest};
 });
 const target=new T.Vector3(),actual=new T.Vector3();
 function check(pose){
  scene.updateMatrixWorld(true);
  for(const {o,mesh,i,local,nearest,bind} of pins){
   if(bind)target.copy(bind).applyMatrix4(o.parent.matrixWorld);
   else mesh.getVertexPosition(i,target).applyMatrix4(mesh.matrixWorld);
   const distance=Math.abs(o.localToWorld(actual.copy(local)).distanceTo(target)/scene.scale.x-nearest);
   assert(distance<.0001,id+' '+pose+' '+o.userData.bone+' radius drift '+distance);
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
  if(a.name==='Attack'&&Number.isFinite(fighters[id]?.impact))times.add(fighters[id].impact);
  for(const time of [...times].sort((a,b)=>a-b)){
   mixer.setTime(time);check(a.name+' '+time);
  }
  action.stop();
 }
 fits++;
}
assert(fits);
console.log({fits,swaps,poses,attachments,largest});
