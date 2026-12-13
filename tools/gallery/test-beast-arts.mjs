import { registerHooks } from 'node:module';
import assert from 'node:assert/strict';
import { readActor, three, T } from './socket-body.mjs';
import { fighters } from '../../site/fight/encounter.mjs';
import { disciplines } from '../../site/fight/disciplines.mjs';
import { beastAnatomy } from '../../site/fight/stats.mjs';

const hook=registerHooks({resolve(name,context,next){
  if(name==='three')return {url:three.href,shortCircuit:true};
  return next(name,context);
}});
const {beastArts}=await import('../../site/fight/beast-arts.mjs');
hook.deregister();
const total={Crush:0,Guard:0,Dart:0,Sigil:0};
const supports=/foot|hoof|leg|thigh|shin|tarsus|walk|paw|pad/i;
const forms=new Set();
for(const [id,spec] of Object.entries(fighters)){
  const body=beastAnatomy(id);
  if(!body)continue;
  forms.add(body.form);
  const {scene,animations}=await readActor(id,spec,process.argv[2]??'../GAME-production/actor-production');
  const attack=T.AnimationClip.findByName(animations,'Attack');
  const clips=beastArts(id,scene,animations);
  const expected=['Crush','Guard'];
  if(disciplines(id).includes('ranged'))expected.push('Dart');
  if(disciplines(id).includes('magic'))expected.push('Sigil');
  assert.deepEqual(clips.map(c=>c.name),expected,id);
  const mixer=new T.AnimationMixer(scene),bones=[],feet=[];
  scene.traverse(n=>{
    if(n.isBone){
      bones.push(n);
      if(supports.test(n.name))feet.push(n);
    }
  });
  const footing=()=>{
    scene.updateMatrixWorld(true);
    return feet.map(n=>n.getWorldPosition(new T.Vector3()));
  };
  const atRest=footing();
  const native=mixer.clipAction(attack).play();
  mixer.update(spec.impact);
  const atContact=footing();
  native.stop();
  const poses=new Set();
  for(const clip of clips){
    const why=id+' '+clip.name;
    assert(clip.tracks.length&&clip.validate(),why+' empty or invalid');
    assert.equal(clip.duration,1);
    let travel=0;
    for(const track of clip.tracks){
      const bone=scene.getObjectByName(track.name.split('.')[0]);
      assert(bone,why+' '+track.name);
      assert(track.values.every(Number.isFinite),why+' nonfinite key');
      if(clip.name==='Guard'){
        const sample=track.createInterpolant();
        assert.deepEqual([...sample.evaluate(0)],[...sample.evaluate(1)],why+' loop seam');
      }
      if(track.name.endsWith('.quaternion')&&track.times.includes(.5)){
        const interpolant=track.createInterpolant(),q=t=>new T.Quaternion().fromArray(interpolant.evaluate(t));
        travel=Math.max(travel,q(0).angleTo(q(.5)));
        assert(Math.abs(q(.5).length()-1)<.0001,why+' invalid contact rotation');
      }
    }
    if(id==='prism_larva'&&clip.name==='Sigil'){
      // The seven shadows turn in order as the flash crosses the shell.
      for(let i=0;i<7;i++){
        const wave=clip.tracks.find(track=>track.name==='Shadow'+i+'.quaternion');
        assert(wave,why+' missing shadow '+i);
        const pose=wave.createInterpolant(),at=t=>new T.Quaternion().fromArray(pose.evaluate(t));
        const rest=at(0);
        const distances=[...wave.times].map(t=>rest.angleTo(at(t)));
        assert(Math.max(...distances)>.1,why+' shadow '+i+' did not turn');
        assert.equal(distances.indexOf(Math.max(...distances)),6+i*2,why+' shadow timing '+i);
      }
    }
    assert(travel>.01,why+' no motion');
    const action=mixer.clipAction(clip).play();
    const reference=clip.name==='Crush'?atContact:atRest;
    mixer.update(.5);
    const placed=footing();
    for(let i=0;i<placed.length;i++){
      assert(placed[i].distanceTo(reference[i])<.0001,why+' moved support '+feet[i].name);
    }
    poses.add(bones.map(b=>b.quaternion.toArray().map(x=>x.toFixed(4)).join(',')).join('/'));
    action.stop();
    total[clip.name]++;
  }
  assert.equal(poses.size,clips.length,id+' duplicate contact poses');
  mixer.uncacheRoot(scene);
}
assert(Object.values(total).every(n=>n>0));
console.log('Checked contact poses, support joints and guard loops across '+forms.size+' beast forms.',total);
