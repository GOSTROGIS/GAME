// The follower brain. It turns a follower's view of a party fight into the
// same input record a player's keys or pad make, so followers fight under
// exactly the rules the player does. Out of a fight it walks a follower to
// its place behind the leader. It is deterministic: no clock and no random,
// so a replay and a server get the same moves.
import { distance } from '../encounter.mjs';
import { living, partyTarget } from './party.mjs';

const still=Object.freeze({x:0,z:0,guard:false,attack:false,dodge:false,melee:false,ranged:false,magic:false});

// Where each slot stands behind the leader, in the leader's own frame:
// back is behind, side is to the right. The gaps fit the largest bodies
// on the roster, so two big followers do not stand inside each other.
export const places=Object.freeze([{back:1.6,side:-1.4},{back:1.6,side:1.4},{back:3,side:0}]);
// Where each slot stands when its place behind would be outside the room,
// as when the leader has just come through a door: beside, or ahead.
export const flanks=Object.freeze([{back:0,side:-1.8},{back:0,side:1.8},{back:-1.8,side:0}]);

function at(leader,{back,side}){
  const fx=Math.sin(leader.angle),fz=Math.cos(leader.angle);
  return {x:leader.x-fx*back+fz*side,z:leader.z-fz*back-fx*side};
}
// Bounds are a room's half sizes, with the same .6 margin the walkers keep.
const inside=(p,b)=>!b||(Math.abs(p.x)<=b.x-.6&&Math.abs(p.z)<=b.z-.6);

// The spot a follower in slot walks to, behind a leader at (x, z) facing angle.
export function placeBehind(leader,slot){return at(leader,places[slot%places.length]);}

// The spot a follower in slot takes in a room of the given half sizes: its
// place behind if that is inside, else its flank, else its place behind as is
// (the caller clamps it to the room). Deterministic, like the rest.
export function placeFor(leader,slot,bounds){
  const behind=placeBehind(leader,slot);
  if(inside(behind,bounds))return behind;
  const flank=at(leader,flanks[slot%flanks.length]);
  return inside(flank,bounds)?flank:behind;
}

// A walking direction toward a place, or none once close enough. Far behind,
// the follower hurries; the caller scales speed with run.
export function followStep(from,to,near=.35){
  const dx=to.x-from.x,dz=to.z-from.z,d=Math.hypot(dx,dz);
  if(d<=near)return {x:0,z:0,run:false,gap:d};
  return {x:dx/d,z:dz/d,run:d>3,gap:d};
}

// One tick of a follower in a party fight. It closes on its target, strikes
// in reach, steps aside from a foe already swinging at it, and now and then
// uses its ranged and magic arts the way a player would.
export function followerInput(world,a){
  if(a.downed||world.phase!=='playing')return still;
  const target=partyTarget(world,a,{});
  if(!target)return still;
  const d=distance(a,target);
  const reach=Math.max(.9,(a.stats.engage??a.stats.reach??1.6)*.9);
  const dx=(target.x-a.x)/Math.max(.001,d),dz=(target.z-a.z)/Math.max(.001,d);
  const swinging=living(world,'foes').some(e=>e.clip==='Attack'&&e.targetId===a.id&&distance(e,a)<(e.stats.reach??2)+.6&&e.age<.25);
  // A counter that only moves when the follower acts, so the arts it uses
  // follow from the fight itself.
  a.brain=(a.brain??0)+1;
  if(swinging&&a.stamina>=40&&!a.evadeCooldown)return {...still,x:-dz,z:dx,dodge:true};
  const magic=a.skills?.magic&&a.focus>=60&&a.brain%9===0;
  const ranged=a.skills?.ranged&&d>reach*1.6&&a.stamina>=50&&a.brain%5===0;
  if(magic)return {...still,magic:true};
  if(ranged)return {...still,ranged:true};
  if(d>reach)return {...still,x:dx,z:dz};
  return {...still,attack:a.stamina>=30,melee:a.skills?.melee&&a.brain%7===0&&a.stamina>=50};
}

// Inputs for every follower in a party world, keyed by actor id.
export function followerInputs(world,ids){
  const out={};
  for(const a of world.actors)if(ids.includes(a.id))out[a.id]=followerInput(world,a);
  return out;
}
