import { fighters } from './encounter.mjs';
import { AnimationClip, Quaternion, QuaternionKeyframeTrack, Vector3 } from 'three';
import gestures from './warden-arts.json' with {type:'json'};

const up=new Vector3(0,1,0);
const compact=name=>name.replaceAll('.','').toLowerCase();
const sideNames={R:'-1',L:'1'};

// Map the upper body only. Authored locomotion owns the planted feet, even
// on inverted Washhouse bodies whose front limbs bear their full weight.
function bindings(id,model,yaw){
  const bones=new Map();
  model.updateMatrixWorld(true);
  model.traverse(b=>{
    if(b.isBone)bones.set(compact(b.name),b);
  });
  const result=[],used=new Set();
  function bind(source,bone,weight=1){
    if(!bone||used.has(bone)||!gestures.restWorld[source])return;
    used.add(bone);
    const intoLocal=bone.getWorldQuaternion(new Quaternion()).invert()
      .multiply(new Quaternion().setFromAxisAngle(up,yaw))
      .multiply(new Quaternion().fromArray(gestures.restWorld[source]));
    result.push({source,bone,weight,intoLocal,back:intoLocal.clone().invert()});
  }
  if(id==='bell-warden'){
    for(const name of Object.keys(gestures.restWorld))bind(name,bones.get(compact(name)));
    return result;
  }
  const find=(...names)=>names.map(n=>bones.get(n)).find(Boolean);
  // Dorra's six counting hands support her weight on the ground.
  if(find('knuckled_limb_4'))return null;
  const chest=find('chest','spine','shell','back');
  const lower=find('spine');
  if(lower!==chest)bind('spine',lower,.6);
  bind('chest',chest,.84);
  bind('neck',find('neck','inverted_nape','filter_nape','central_nape'),.65);
  bind('head',find('head'),.76);
  const facing=new Quaternion().setFromAxisAngle(up,-yaw);
  const position=bone=>bone.getWorldPosition(new Vector3()).applyQuaternion(facing);
  for(const [label,num] of Object.entries(sideNames)){
    const s=label.toLowerCase(),idx=label==='R'?0:1;
    const forearm=find('forearm'+num,'fore'+num,'forearm'+s,s+'forearm','arm'+idx+'1','wrist_'+idx,
      s+'middistal','shepherd_sleeve'+idx+'lower');
    const arm=find('upper_arm'+s,'arm'+num,'arm'+s,'arm'+idx+'0','sleeve'+num,
      'knuckled_limb_'+idx,s+'midbase','shepherd_sleeve'+idx,'arm'+num+'proximal',
      'beating_arm'+num+'proximal',idx?'single_writing_armproximal':'vacant_sleeve')
      ??Array.from(bones.values()).find(b=>compact(b.name).endsWith('sleeve'+num+'proximal'))
      ??(forearm?.parent?.isBone&&forearm.parent!==chest?forearm.parent:null);
    if(!arm)continue;
    const elbow=forearm??arm.children.find(c=>/distal|lower/i.test(c.name));
    const hand=find('hand'+s,'hand'+num,'hand'+idx,'counting_hand_'+idx,s+'glove',s+'midhand',
      idx?'writing_hand':'glove');
    const shoulder=position(arm);
    const side=/^(Lupper|Rupper|upperL|upperR|Lmidbase|Rmidbase)$/.test(arm.name)
      ? (shoulder.x<0?'R':'L') : label;
    // Some arms are modelled as separate pieces with their hands parented
    // to one shared prop. Only their baked animation solves both grips.
    if(hand&&!arm.getObjectById(hand.id))return null;
    const raised=elbow&&position(elbow).sub(shoulder).normalize().y>-.45;
    const lift=raised ? .38 : .72;
    bind('upper_arm.'+side,arm,lift);
    bind('forearm.'+side,elbow,raised ? .27 : .48);
    // Sera carries the crook with a transformed foot at shoulder height.
    const grip=hand??find('shepherd_sleeve'+idx+'foot');
    if(elbow&&grip){
      // An upward or level forearm must unfold as the shoulder lifts.
      // Measure flexion in the actor's facing plane, ignoring bone roll.
      const wrist=position(grip).sub(position(elbow));
      const pitch=Math.atan2(Math.max(0,wrist.z),-wrist.y);
      const extend=Math.min(1,Math.max(0,(pitch-.48)/1.15));
      const joint=result.find(b=>b.bone===elbow);
      if(joint){
        joint.weight*=1-extend;
        joint.unfold=extend*(lift+Math.max(0,pitch-Math.PI/2)*.45);
      }
    }
    bind('hand.'+side,hand,.44);
  }
  return result;
}

// Sample the whole native pose for rigs with disconnected grips. A single
// time map per action keeps translations and joint rotations synchronized.
// Dart springs back after the flick. Sigil suspends the draw and unwinds it.
// Guard freezes the feet in a brace while the head follows a breathing loop.
function linkedArts(id,model,animations){
  const attack=animations.find(a=>a.name==='Attack');
  const impact=fighters[id].impact;
  const frames=Math.ceil(attack.duration*24)*2;
  const paths={
    Crush:[[0,0],[.36,.68*impact],[.5,impact],[1,attack.duration]],
    Dart:[[0,0],[.25,.28*impact],[.5,.88*impact],[.6,impact],[1,attack.duration]],
    Sigil:[[0,0],[.35,.6*impact],[.5,.69*impact],[.64,.69*impact],[1,0]],
    Guard:[[0,.37*impact],[1,.37*impact]]
  };
  return Object.entries(paths).map(([name,path])=>{
    const count=name==='Guard'?24:frames;
    const times=Array.from({length:count+1},(_,i)=>i/count);
    const sourceTimes=times.map(t=>{
      const end=path.findIndex(([at],i)=>i>0&&t<=at);
      const [a,from]=path[end-1],[b,to]=path[end];
      return from+(to-from)*(t-a)/(b-a);
    });
    const tracks=attack.tracks.map(track=>{
      const sample=track.createInterpolant();
      const values=[];
      const head=name==='Guard'&&/^head[.]quaternion$/i.test(track.name)
        &&model.getObjectByName(track.name.split('.')[0]);
      const breathe=head&&!head.getObjectByName('Hand-1')&&!head.getObjectByName('Hand1');
      const nod=new Quaternion(),axis=new Vector3(1,0,0);
      for(let i=0;i<=count;i++){
        const pose=sample.evaluate(sourceTimes[i]);
        if(breathe){
          const angle=.023*(Math.cos(times[i]*2*Math.PI)-1);
          nod.fromArray(pose).multiply(new Quaternion().setFromAxisAngle(axis,angle)).normalize().toArray(values,values.length);
        }else values.push(...pose);
      }
      return new track.constructor(track.name,times,values);
    });
    return new AnimationClip(name,1,tracks);
  });
}

export function humanArts(id,model,yaw=0,animations=[]){
  const bound=bindings(id,model,yaw*Math.PI/180);
  if(!bound)return linkedArts(id,model,animations);
  return Object.entries(gestures.clips).map(([name,clip])=>{
    const tracks=[];
    for(const {source,bone,weight,intoLocal,back,unfold} of bound){
      const values=clip.tracks[source];
      if(!values)continue;
      const frames=values.length/4;
      const times=[],poses=[];
      const delta=new Quaternion(),q=new Quaternion();
      const axis=unfold&&new Vector3(1,0,0).applyQuaternion(intoLocal);
      const base=id==='bell-warden'?new Quaternion().fromArray(gestures.rest[source]):bone.quaternion;
      for(let i=0;i<frames;i++){
        const time=i*clip.duration/(frames-1);
        const contact=clip.contact;
        // Both halves occupy half the normalized clip. The simulation drives
        // windup and recovery separately using the equipped rig's hit frame.
        times.push(!contact?time/clip.duration:time<=contact?
          .5*time/contact:.5+.5*(time-contact)/(clip.duration-contact));
        delta.fromArray(values,i*4).premultiply(intoLocal).multiply(back).normalize();
        q.identity().slerp(delta,weight);
        if(unfold){
          const arm=clip.tracks[source.replace('forearm','upper_arm')];
          const pitch=2*Math.atan2(arm[i*4],arm[i*4+3]);
          q.premultiply(delta.setFromAxisAngle(axis,Math.max(0,-pitch)*unfold));
        }
        q.premultiply(base).normalize().toArray(poses,i*4);
      }
      tracks.push(new QuaternionKeyframeTrack(bone.name+'.quaternion',times,poses));
    }
    if(!tracks.length)throw new Error('Missing upper-body bindings for '+id+' '+name);
    return new AnimationClip(name,1,tracks);
  });
}
