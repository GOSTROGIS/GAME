import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as cloneRig } from 'three/addons/utils/SkeletonUtils.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { fighters } from '../encounter.mjs';
import { disciplines } from '../disciplines.mjs';
import { humanArts } from '../human-arts.mjs';
import { beastArts } from '../beast-arts.mjs';

// The clip each art plays. Without these a Crush, a Dart and a Sigil all
// played the plain Attack swing, so every art looked like melee.
export const techniques=Object.freeze({melee:'Crush',ranged:'Dart',magic:'Sigil'});

// Rigs, loaded once per fighter and cloned for each actor that uses it. The
// dungeon and the courtyard share this. Catalog rigs are large and slow to
// fetch, so their bytes are kept in the browser's Cache Storage after the
// first visit. The SHA-256 check runs on cached bytes too, so a stale or
// damaged copy is fetched again.
const rigCache='hollow-march-rigs-v1';
const gameRoot=new URL('../',import.meta.url);
const sha=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');

// The Knucklelatch ships with the page, so it stands in for a foe whose rig
// cannot be fetched. The fight itself still uses the real foe's stats.
export const standIn='knucklelatch';

export function createRigs({actorsRoot,onStandIn}={}){
  const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder),rigs=new Map();
  // Lossless compressed copies, about half the size, built by
  // tools/gallery/web-rigs.mjs and listed by the hash of the rig they copy.
  // Without a manifest, or for a rig it does not list, the page loads the
  // source. A copy is used only if its own hash checks out. A manifest that
  // never answers counts as none, so a stalled request cannot hold the yard.
  const copies=fetch(new URL('rigs/manifest.json',gameRoot),{signal:AbortSignal.timeout?.(20000)}).then(r=>r.ok?r.json():{rigs:{}}).catch(()=>({rigs:{}}));
  async function cached(url,expect){
    const store=await globalThis.caches?.open(rigCache).catch(()=>null);
    const hit=await store?.match(url);
    if(hit){
      const bytes=await hit.arrayBuffer();
      if(await sha(bytes)===expect)return bytes;
      await store.delete(url);
    }
    const response=await fetch(url);
    if(!response.ok)throw Error('Model download failed ('+response.status+')');
    const bytes=await response.arrayBuffer();
    if(await sha(bytes)!==expect)throw Error('Wrong revision of '+url);
    await store?.put(url,new Response(bytes.slice(0),{headers:{'content-type':'model/gltf-binary'}})).catch(()=>{});
    return bytes;
  }
  async function copyOf(sourceSha){
    const entry=sourceSha&&(await copies).rigs?.[sourceSha];
    if(!entry)return null;
    // Catalog copies live in LFS and carry their own pinned url. The game's
    // own copies sit next to the manifest.
    try{return await cached(entry.url??new URL('rigs/'+entry.file,gameRoot).href,entry.sha256);}
    catch(error){console.warn('Compressed rig unusable, loading the source: '+error.message);return null;}
  }
  async function rigBytes(id){
    const spec=fighters[id];
    if(spec?.key)return await copyOf(spec.sha256)??await cached(spec.url,spec.sha256);
    const local=(await copies).local?.[id];
    const copy=await copyOf(local);
    if(copy)return copy;
    const response=await fetch(new URL('assets/'+id+'.glb',gameRoot));
    if(!response.ok)throw Error('Model download failed ('+response.status+')');
    return response.arrayBuffer();
  }
  function rig(id){
    if(rigs.has(id))return rigs.get(id);
    const job=rigBytes(id).then(bytes=>loader.parseAsync(bytes,''));
    // A failed rig is forgotten so a later room can try it again.
    job.catch(()=>rigs.delete(id));
    rigs.set(id,job);
    return job;
  }
  // arts: build the Crush, Dart and Sigil clips, for a fighter the player or
  // a follower controls. Foes use their own authored attacks.
  async function view(fighterId,{arts=false}={}){
    const g=await rig(fighterId),spec=fighters[fighterId];
    const model=cloneRig(g.scene),root=new T.Group();
    const box=new T.Box3().setFromObject(model),size=box.getSize(new T.Vector3()),c=box.getCenter(new T.Vector3());
    const scale=spec?.height?spec.height/size.y:fighterId==='bell-warden'?2.25/size.y:2.15/Math.max(size.x,size.z);
    model.scale.multiplyScalar(scale);
    if(!spec?.key)model.position.set(-c.x*scale,-box.min.y*scale,-c.z*scale);
    model.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=false;n.frustumCulled=false;}});
    root.add(model);
    const mixer=new T.AnimationMixer(model),actions={};
    for(const clip of g.animations)actions[clip.name]=mixer.clipAction(clip);
    if(arts){
      try{
        const extra=disciplines(fighterId).length===3?humanArts(fighterId,model,spec?.yaw,g.animations):beastArts(fighterId,model,g.animations);
        for(const clip of extra)actions[clip.name]=mixer.clipAction(clip);
      }catch(error){console.warn('No art clips for '+fighterId+': '+error.message);}
    }
    return {root,mixer,actions,current:null,clip:null,version:-1};
  }
  async function viewOrStandIn(fighterId,options){
    try{return await view(fighterId,options);}
    catch(error){
      console.warn('Rig for '+fighterId+' failed, standing in: '+error.message);
      onStandIn?.(fighterId);
      return view(standIn,options);
    }
  }
  // A clone shares geometry and materials with its rig, which stay loaded for
  // the next room. Its skeletons and animation state are its own: each skinned
  // mesh keeps a bone texture on the GPU until its skeleton is disposed.
  function release(v){
    actorsRoot?.remove(v.root);
    v.mixer.stopAllAction();
    v.mixer.uncacheRoot(v.mixer.getRoot());
    const skeletons=new Set();
    v.root.traverse(n=>{if(n.skeleton)skeletons.add(n.skeleton);});
    for(const s of skeletons)s.dispose();
  }
  function pose(v,a,dt){
    v.root.position.set(a.x,0,a.z);
    v.root.rotation.y=a.angle-(a.stats?.yaw??0)*Math.PI/180;
    // An art plays its own clip when the rig has one.
    const art=!a.downed&&a.clip==='Attack'&&techniques[a.style]&&v.actions[techniques[a.style]]?techniques[a.style]:null;
    const clip=a.downed?'Yield':art??a.clip;
    if(v.clip!==clip||v.version!==a.version){
      const next=v.actions[clip]??v.actions.Idle;
      if(next){
        if(v.current!==next)v.current?.fadeOut(.1);
        const once=clip!=='Idle'&&clip!=='Move';
        next.reset().setLoop(once?T.LoopOnce:T.LoopRepeat,once?1:Infinity);
        next.clampWhenFinished=once;next.fadeIn(.1).play();
        v.current=next;
      }
      v.clip=clip;v.version=a.version;
    }
    // An art clip runs at the art's own tempo, the way the duel page plays
    // it: half the clip up to impact, the other half through recovery.
    if(art&&v.current&&a.stats?.impact){
      v.current.setEffectiveTimeScale(0);
      const {impact,attack}=a.stats;
      const fraction=a.age<impact?.5*a.age/impact:.5+.5*(a.age-impact)/Math.max(1/60,attack-impact);
      v.current.time=Math.min(1,fraction)*v.current.getClip().duration;
    }
    v.mixer.update(dt);
  }
  return {rig,view,viewOrStandIn,release,pose};
}
