// The followers who walk with the player, shared by the courtyard and the
// dungeon. Out of a fight each walks to its place behind the leader. In a
// fight each joins the party as a fighter its own brain drives, and when the
// fight ends it stands where it finished.
import { fighters } from '../encounter.mjs';
import { placeFor, followStep, followerInputs } from '../sim/follower-brain.mjs';

export const followerId=slot=>'f'+slot;
const walkSpeed=3.4;

// list: [{slot, id}] from activeFollowers(save), already checked as fighters.
export function createEscort({rigs,actorsRoot,list}){
  const walkers=list.filter(f=>Object.hasOwn(fighters,f.id)).map(f=>({
    slot:f.slot,id:f.id,key:followerId(f.slot),name:fighters[f.id].name,
    x:0,z:0,angle:0,clip:'Idle',version:0,stats:{yaw:fighters[f.id].yaw??0},view:null}));
  let loaded=null;
  return {
    walkers,
    // Load every follower's model once. A follower whose rig fails stands in.
    load(){
      loaded??=Promise.all(walkers.map(async w=>{
        w.view=await rigs.viewOrStandIn(w.id,{arts:true});
        actorsRoot.add(w.view.root);
      }));
      return loaded;
    },
    // Stand each follower at its place behind the leader at once.
    place(leader,bounds){
      for(const w of walkers){
        const p=placeFor(leader,w.slot,bounds);
        w.x=clamp(p.x,bounds?.x);w.z=clamp(p.z,bounds?.z);w.angle=leader.angle;w.clip='Idle';w.version++;
      }
    },
    // One step of walking toward each place. Far behind, a follower runs.
    step(leader,dt,bounds){
      for(const w of walkers){
        const s=followStep(w,placeFor(leader,w.slot,bounds));
        const clip=s.x||s.z?'Move':'Idle';
        if(clip!==w.clip){w.clip=clip;w.version++;}
        if(!s.x&&!s.z){continue;}
        const speed=walkSpeed*(s.run?1.6:1);
        w.x=clamp(w.x+s.x*speed*dt,bounds?.x);w.z=clamp(w.z+s.z*speed*dt,bounds?.z);
        w.angle=Math.atan2(s.x,s.z);
      }
    },
    // The party specs for a fight, standing where each follower stands now.
    specs({growthOf,gearOf,artifactsOf=()=>({})}){
      return walkers.map(w=>({id:w.key,fighterId:w.id,control:'ai',growth:growthOf(w.id),gear:gearOf(w.id),artifacts:artifactsOf(w.id)}));
    },
    // Put fighters where their walkers stand, after createParty.
    enter(world){
      for(const w of walkers){
        const a=world.actors.find(x=>x.id===w.key);
        if(a)Object.assign(a,{x:w.x,z:w.z,angle:w.angle});
      }
    },
    // The brain's inputs for every follower in a party world.
    inputs(world){return followerInputs(world,walkers.map(w=>w.key));},
    // After a fight each walker stands where its fighter finished.
    leave(world){
      for(const w of walkers){
        const a=world.actors.find(x=>x.id===w.key);
        if(a)Object.assign(w,{x:a.x,z:a.z,angle:a.angle,clip:'Idle',version:w.version+1});
      }
    },
    // Pose each model from the fight's actor, or the walker outside one.
    pose(world,dt){
      for(const w of walkers){
        if(!w.view)continue;
        const a=world?.actors.find(x=>x.id===w.key)??w;
        rigs.pose(w.view,a,dt);
      }
    },
    release(){for(const w of walkers)if(w.view){rigs.release(w.view);w.view=null;}loaded=null;},
  };
}
function clamp(v,h){return h==null?v:Math.max(-h+.6,Math.min(h-.6,v));}
