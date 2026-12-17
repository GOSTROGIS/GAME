import {existsSync} from 'node:fs';
import {receipts} from './production-receipts.mjs';
import {registerHooks} from 'node:module';
import assert from 'node:assert/strict';
import {readActor,three,T} from './socket-body.mjs';
import {fighters} from '../../site/fight/encounter.mjs';
import {disciplines} from '../../site/fight/disciplines.mjs';

const hook=registerHooks({resolve(name,context,next){
  if(name==='three')return {url:three.href,shortCircuit:true};
  return next(name,context);
}});
const {humanArts}=await import('../../site/fight/human-arts.mjs');
hook.deregister();
const production=process.argv[2]??'../GAME-production/actor-production';
// These checks read the separate actor-production checkout. Without it there
// is nothing to check, so say so plainly and stop instead of failing on a path.
if(!existsSync(production)){
  console.log('test-human-arts skipped: no actor-production checkout at '+production+'. Pass its path as the first argument.');
  process.exit(0);
}
const checked=await receipts('test-human-arts',production,[
  'socket-body.mjs','../../site/fight/human-arts.mjs','../../site/fight/disciplines.mjs',
  '../../site/fight/stats.mjs','../../site/fight/warden-arts.json'
]);
let total=0;
for(const [id,spec] of Object.entries(fighters)){
  if(disciplines(id).length!==3)continue;
  const {url,...details}=spec;
  if(spec.key && checked.has(spec.key,[id,details,url.split('/actor-production/')[1],disciplines(id)])){
    total++;
    continue;
  }
  const {scene,animations}=await readActor(id,spec,production);
  const baseline=JSON.stringify(animations.map(c=>T.AnimationClip.toJSON(c)));
  const clips=humanArts(id,scene,spec.yaw,animations);
  assert.equal(JSON.stringify(animations.map(c=>T.AnimationClip.toJSON(c))),baseline,id+" modified source clip");
  assert.deepEqual(clips.map(c=>c.name).sort(),['Crush','Dart','Guard','Sigil']);
  const mixer=new T.AnimationMixer(scene);
  const contacts=new Set();
  for(const clip of clips){
    const why=id+' '+clip.name;
    assert(clip.validate(),why);
    assert.equal(clip.duration,1);
    for(const t of clip.tracks){
      assert(scene.getObjectByName(t.name.split('.')[0]),why+' '+t.name);
      if(/foot|shin|thigh|pelvis/i.test(t.name)){
        const base=animations.find(c=>c.name==='Attack');
        assert(base.tracks.some(o=>o.name===t.name),why+' invented leg track');
      }
      if(!t.name.endsWith('.quaternion'))continue;
      for(let i=0;i<t.values.length;i+=4){
        const q=new T.Quaternion().fromArray(t.values,i);
        assert(Math.abs(q.length()-1)<.00001,why);
      }
    }
    const action=mixer.clipAction(clip).play();
    mixer.update(.5);
    contacts.add(clip.tracks.map(t=>Array.from(t.createInterpolant().evaluate(.5),x=>x.toFixed(5)).join(',')).join('/'));
    action.stop();
  }
  assert.equal(contacts.size,4,id+' duplicate poses');
  mixer.uncacheRoot(scene);
  total++;
}
await checked.commit();
console.log('Distinct contact poses and normalized joint rotations on '+total+' humanoid rigs.');
