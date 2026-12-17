import {existsSync} from 'node:fs';
import {receipts} from './production-receipts.mjs';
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
const production=process.argv[2]??'../GAME-production/actor-production';
// These checks read the separate actor-production checkout. Without it there
// is nothing to check, so say so plainly and stop instead of failing on a path.
if(!existsSync(production)){
  console.log('test-beast-arts skipped: no actor-production checkout at '+production+'. Pass its path as the first argument.');
  process.exit(0);
}
const checked=await receipts('test-beast-arts',production,[
  'socket-body.mjs','../../site/fight/beast-arts.mjs','../../site/fight/disciplines.mjs',
  '../../site/fight/stats.mjs','../../site/fight/warden-arts.json'
]);
const total={Crush:0,Guard:0,Dart:0,Sigil:0};
const supports=/foot|hoof|leg|thigh|shin|tarsus|walk|paw|pad/i;
const forms=new Set();
for(const [id,spec] of Object.entries(fighters)){
  const body=beastAnatomy(id);
  if(!body)continue;
  forms.add(body.form);
  const {url,...details}=spec;
  if(spec.key && checked.has(spec.key,[id,details,url.split('/actor-production/')[1],disciplines(id),body])){
    total.Crush++;total.Guard++;
    if(disciplines(id).includes('ranged'))total.Dart++;
    if(disciplines(id).includes('magic'))total.Sigil++;
    continue;
  }
  const {scene,animations}=await readActor(id,spec,production);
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
    if(clip.name==='Guard'&&(id==='ledger_crawler'||id==='cairn_hound')){
      const [joint,degrees]=id==='ledger_crawler'?['Ledger',4]:['Ear1',6];
      const track=clip.tracks.find(t=>t.name===joint+'.quaternion');
      assert(track,why+' missing '+joint);
      const sample=track.createInterpolant();
      const pose=t=>new T.Quaternion().fromArray(sample.evaluate(t));
      assert(Math.abs(pose(0).angleTo(pose(.5))-degrees*Math.PI/180)<.0001,why+' guard angle '+joint);
    }
    if(clip.name==='Guard'&&id==='reliquary_millipede'){
      const tail=clip.tracks.find(t=>t.name==='Tail.quaternion').createInterpolant();
      const at=t=>new T.Quaternion().fromArray(tail.evaluate(t));
      assert(Math.abs(at(0).angleTo(at(.5))-6*Math.PI/180)<.0001,why+' shell turn');
      const guard=mixer.clipAction(clip).play();
      for(let i=0;i<96;i++){
        mixer.update(1/96);
        footing().forEach((p,j)=>assert(p.distanceTo(atRest[j])<.0001,why+' drift '+feet[j].name));
      }
      guard.stop();
    }
    if(clip.name==='Guard'&&id==='shard_tick'){
      for(const sign of [-1,1]){
        const track=clip.tracks.find(t=>t.name==='Hinges'+sign+'.quaternion');
        assert(track,why+' missing palp '+sign);
        const sample=track.createInterpolant();
        const pose=t=>new T.Quaternion().fromArray(sample.evaluate(t));
        assert(Math.abs(pose(0).angleTo(pose(.5))-5*Math.PI/180)<.0001,why+' hinge '+sign);
      }
    }
    if(clip.name==='Sigil'||clip.name==='Dart'){
      // Each turn is sampled at 24 Hz. The signals must remain staggered,
      // even when a native clip is retimed for its own impact.
      const checkPeak=(joint,frame,minTurn=.1)=>{
        const wave=clip.tracks.find(track=>track.name===joint+'.quaternion');
        assert(wave,why+' missing '+joint);
        const pose=wave.createInterpolant(),at=t=>new T.Quaternion().fromArray(pose.evaluate(t));
        const rest=at(0);
        const distances=[...wave.times].map(t=>rest.angleTo(at(t)));
        assert(Math.max(...distances)>minTurn,why+' static '+joint);
        assert.equal(distances.indexOf(Math.max(...distances)),frame,why+' timing '+joint);
      };
      if(id==='the_borrowed_saint')for(let i=1;i<=4;i++){
        for(const sign of [-1,1])checkPeak('Arm'+sign*i,7+2*i);
      }
      if(id==='crypt_assembler')for(const sign of [-1,1])checkPeak('Boom'+sign,12);
      if(id==='choirmaster_without_lungs')checkPeak('Baton',12);
      if(id==='saint_of_closed_mirrors')for(const sign of [-1,1])checkPeak('Mirror'+sign,12);
      if(id==='coral_reeve')for(let i=0;i<8;i++)checkPeak('Polyp'+i,7+i);
      if(id==='urn_moth')for(const sign of [-1,1])checkPeak('Wake'+sign,12);
      if(id==='chalice_adder')checkPeak('Cup',12);
      if(id==='cradle_spider')checkPeak('Sac',12);
      if(id==='parish_that_walks')checkPeak('Bell',12);
      if(id==='glasswood_hart')for(const sign of [-1,1])checkPeak('Crown'+sign,12);
      if(id==='urn_whisper')checkPeak('Lid',12);
      if(id==='wall_canticle')for(const sign of [-1,1])checkPeak('Stone'+sign,12);
      if(id==='resonance_beadle')for(const sign of [-1,1])checkPeak('Crescent'+sign,12);
      if(id==='stone_soprano')for(const sign of [-1,1])checkPeak('Hinge'+sign,12);
      if(id==='cantor_oss')checkPeak('Eye',12);
      if(id=='breathless_note')checkPeak('Curl',12);
      if(id=='interval_thief')for(const sign of [-1,1])checkPeak('Iris'+sign,12);
      if(id=='tooth_rook')for(const sign of [-1,1])checkPeak('Wing'+sign,12);
      if(id=='needle_pilgrim')for(const sign of [-1,1])checkPeak('Vane'+sign,12);
      if(id=='vesper_engine')checkPeak('Wheel',12);
      if(id=='house_that_cares')checkPeak('Porch',12);
      if(id=='folded_registrar')checkPeak('Leaf3',12);
      if(id=='puddle_face')for(const sign of [-1,1])checkPeak('Eye'+sign,12,2.5*Math.PI/180);
      if(id=='river_remembers_backward')for(const sign of [-1,1])checkPeak('Ebb'+sign,12);
      if(id=='sleeve_crawler')checkPeak('Breath1',12);
      if(id=='ninth_breath_collector')for(const sign of [-1,1])checkPeak('Mask'+sign,12);
      if(id=='destination_erased')checkPeak('Knell10',12);
      if(id=='lung_tax_office')for(let i=0;i<4;i++)checkPeak('Stack'+i,12);
      if(id=='communion_walker')for(let i=0;i<8;i++)checkPeak('Singer'+i,12);
      if(id=='grave_cap')for(const sign of [-1,1])checkPeak('Lid'+sign,12);
      if(id=='hawser_hand')checkPeak('Hub',12);
      if(id=='orchard_below')for(const sign of [-1,1])checkPeak('Arbor'+sign,12);
      if(id=='castfin')for(const sign of [-1,1])checkPeak('Wing'+sign,12,4.9*Math.PI/180);
      if(id=='folio_heron')checkPeak('Wing1',12);
      if(id=='lanternhind')for(const sign of [-1,1])checkPeak('Ear'+sign,12);
      if(id=='weir_mother')for(const sign of [-1,1])checkPeak('Fan'+sign,12);
      if(id=='mortar_lung')checkPeak('Jaw',12);
      if(id=='vowel_eel')checkPeak('Ray3',12);
      if(id=='vitrifier')for(const sign of [-1,1])checkPeak('Wing'+sign,12);
      if(id=='quench_dancer')for(const sign of [-1,1])checkPeak('Wing'+sign,12,4.9*Math.PI/180);
      if(id=='candlewake_crane')for(const sign of [-1,1])checkPeak('Wing'+sign,12);
      if(id=='plummet_ray')checkPeak('Tail',12);
      if(id=='capstan_octopus')checkPeak('Winch',12);
      if(id=='counterpoise_frog')checkPeak('Stone',12,4.9*Math.PI/180);
      if(id=='lichen_back')checkPeak('Cap0',12,5.9*Math.PI/180);
      if(id=='widow_in_the_glass')for(const sign of [-1,1])checkPeak('Mirror'+sign,12,8.9*Math.PI/180);
      if(id=='ribcage_screecher')checkPeak('Resonance',12,4.9*Math.PI/180);
      if(id=='ropewalker')checkPeak('Clapper',12,11.9*Math.PI/180);
      if(id=='bell_without_tower')checkPeak('Crown',12,5.9*Math.PI/180);
      if(id=='splinter_doe')checkPeak('Ear1',12,5.9*Math.PI/180);
      if(id=='reflection_finch')checkPeak('Tail',12,5.9*Math.PI/180);
      if(id=='exhale_rag')checkPeak('Wisp',12,6.9*Math.PI/180);
      if(id=='salt_compass')checkPeak('Palm1',12,4.9*Math.PI/180);
      if(id=='meridian_widow')for(const sign of [-1,1])checkPeak('Arc'+sign,12,7.9*Math.PI/180);
      if(id=='buoy_corpse')for(const sign of [-1,1])checkPeak('Chain'+sign,12,6.9*Math.PI/180);
      if(id=='gutter_shuttle')checkPeak('Drop',12,4.9*Math.PI/180);
      if(id=='spoutback')checkPeak('Drop',12,4.9*Math.PI/180);
      if(id=='notchbill')checkPeak('Jaw',12,8.9*Math.PI/180);
      if(id==='vigil_stag')for(let i=0;i<16;i++)checkPeak('Tag'+i,4+i);
      if(id==='suture_scorpion')for(const sign of [-1,1])checkPeak('Pincer'+sign,12);
      if(id==='wick_fox')for(const sign of [-1,1])checkPeak('Tail'+sign,12);
      if(id==='cantor_in_oak')for(const sign of [-1,1])checkPeak('Wing'+sign,12);
      if(id==='knotjaw')for(const sign of [-1,1])checkPeak('Head'+sign,12);
      if(id==='gantry_elk')for(const sign of [-1,1])checkPeak('Antler'+sign,12);
      if(id==='silhouette_press')for(const sign of [-1,1])checkPeak('Feeler'+sign,12);
      if(id==='shuttleback')checkPeak('Shuttle',12);
      if(id==='destination_without_land')for(let i=0;i<4;i++)checkPeak('Token'+i,9+2*i);
      if(id==='root_fingerling')for(let i=0;i<5;i++)checkPeak('Finger'+i,8+2*i);
      if(id==='prism_larva')for(let i=0;i<7;i++)checkPeak('Shadow'+i,6+i*2);
      if(id==='maw_behind_mercy'){
        for(const side of [1,-1]){
          checkPeak('Brace2'+side,9);
          checkPeak('Arm'+side,11);
          checkPeak('Brace3'+side,13);
        }
        checkPeak('Brace41',15);
      }
      if(id==='sapmirror_lynx')for(const side of [1,-1])checkPeak('Mirror'+side,12);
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
await checked.commit();
console.log('Checked contact poses, support joints and guard loops across '+forms.size+' beast forms.',total);
