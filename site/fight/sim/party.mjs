// Party combat: any number of fighters on two sides, built from the duel's own
// rules. Pure logic with no rendering, DOM or storage, so a server can run it.
import {
  actor, change, distance, face, walk, listen, reaches, connect, release, tick,
  pressure, checkWord, controlPlayer, controlEnemy, separate, fighters, opponents
} from '../encounter.mjs';
import { battleStats, hasBeastVariants, maxRank, foeCap } from '../stats.mjs';
import { disciplines } from '../disciplines.mjs';

export const room=Object.freeze({standard:{x:8,z:5.5},large:{x:11,z:7.5},boss:{x:13,z:9}});
export const tokensPerTarget=2;
export const reviveRange=1.2;
export const reviveTime=3;
export const reviveShare=.3;
export const revivesPerRoom=2;
const idle=Object.freeze({x:0,z:0,guard:false,attack:false,dodge:false,melee:false,ranged:false,magic:false});

function member(spec,index,count,bounds){
  const {id,fighterId,control='local',tier=1,custom=false,skills={},growth,gear,artifacts}=spec;
  if(!Object.hasOwn(fighters,fighterId))throw Error('Unknown fighter '+fighterId);
  const stats={...fighters[fighterId],...battleStats(fighterId,{growth,gear,tier:hasBeastVariants(fighterId)?tier:1,controlled:true,custom,artifacts})};
  const levels={};
  for(const skill of disciplines(fighterId)){
    const rank=skills[skill]??1;
    if(!Number.isInteger(rank)||rank<1||rank>maxRank)throw RangeError('Invalid skill '+skill);
    levels[skill]=rank;
  }
  const z=(index-(count-1)/2)*1.4;
  return {...actor('player',-bounds.x*.55,z,stats),id,fighterId,side:'party',control,bounds,
    skills:levels,focus:100,maxFocus:100,guarding:false,guardLock:0,perfect:0,counter:0,
    targetId:null,downed:false,revive:0,revives:0};
}
// A build's ranks, trimmed so the foe's own training plus the build stays
// within the foe cap in every attribute.
function fit(fighterId,tier,build){
  const base=battleStats(fighterId,{tier,opponentPreset:true}).attributes;
  return Object.fromEntries(Object.entries(build).map(([k,v])=>[k,Math.max(0,Math.min(v,foeCap-base[k]))]));
}
function foe(spec,index,count,bounds){
  const {id,fighterId,tier=1,gear,build,epithet}=spec;
  if(!Object.hasOwn(opponents,fighterId))throw Error('Unknown opponent '+fighterId);
  // A descent foe carries its own build, which may pass the player's cap.
  const stats={...opponents[fighterId],...battleStats(fighterId,build?{tier,gear,opponentPreset:true,growth:fit(fighterId,tier,build),descent:true}:{tier,gear,opponentPreset:true}),...(epithet?{epithet}:{})};
  const boss=stats.group==='bosses'||fighterId==='vesper-cant';
  const z=(index-(count-1)/2)*1.6;
  const a={...actor('enemy',bounds.x*.55,z,stats),id,fighterId,side:'foes',control:'ai',bounds,
    bossPhase:boss?1:0,curseTimer:0,threat:{},targetId:null,downed:false};
  a.angle=-Math.PI/2;
  return a;
}
const hooks=Object.freeze({
  hit(world,a,b,damage){
    if(b.side==='foes'&&a.side==='party')b.threat[a.id]=(b.threat[a.id]??0)+damage;
  },
  defeat(world,a,b){
    b.downed=true;b.revive=0;b.guarding=false;b.landing=null;
    change(b,'Yield',true);
    const standing=side=>world.actors.some(x=>x.side===side&&!x.downed);
    if(!standing('foes')){
      world.phase='won';
      for(const x of world.actors)if(x.side==='party'&&!x.downed)change(x,'Victory');
    }else if(!standing('party')){
      world.phase='lost';
      for(const x of world.actors)if(x.side==='foes'&&!x.downed)change(x,'Victory');
    }
  }
});

// party and foes: [{id,fighterId,...}]. ids must be unique across both sides.
export function createParty({party,foes,size='standard',localId=party[0]?.id}){
  const bounds=room[size];
  if(!bounds)throw Error('Unknown room size '+size);
  const ids=[...party,...foes].map(x=>x.id);
  if(new Set(ids).size!==ids.length||ids.some(id=>typeof id!=='string'||!id))throw Error('Fighter ids must be unique strings');
  if(!party.length||!foes.length)throw Error('Both sides need a fighter');
  return {
    actors:[...party.map((s,i)=>member(s,i,party.length,bounds)),...foes.map((s,i)=>foe(s,i,foes.length,bounds))],
    localId,bounds,hooks,
    usage:{melee:0,ranged:0,magic:0},projectiles:[],sigils:[],phase:'ready',message:'',flash:0
  };
}

export const living=(world,side)=>world.actors.filter(a=>a.side===side&&!a.downed);
const byId=(world,id)=>world.actors.find(a=>a.id===id);
function nearest(from,list){
  let best=null,gap=Infinity;
  for(const a of list){const d=distance(from,a);if(d<gap){gap=d;best=a;}}
  return best;
}
// A party fighter keeps an explicit or previous target while it stands, else takes the nearest foe.
export function partyTarget(world,a,input){
  const foes=living(world,'foes');
  const chosen=byId(world,input?.target??a.targetId);
  return chosen&&chosen.side==='foes'&&!chosen.downed?chosen:nearest(a,foes);
}
// A foe fights the standing party member with the most threat, else the nearest.
export function foeTarget(world,e){
  const party=living(world,'party');
  let best=null,most=0;
  for(const a of party){const t=e.threat[a.id]??0;if(t>most){most=t;best=a;}}
  return best??nearest(e,party);
}
// Foes winding up an attack against an actor.
export function holders(world,target){
  return living(world,'foes').filter(e=>e.clip==='Attack'&&e.targetId===target.id).length;
}
// Without a token a foe keeps its distance and circles the target.
function circle(e,target,dt){
  const d=Math.max(.001,distance(e,target));
  const tx=-(target.z-e.z)/d,tz=(target.x-e.x)/d;
  face(e,target);
  walk(e,tx,tz,e.stats.speed*.35,dt);
  change(e,'Move');
}
function tag(list,from,owner){
  for(let i=from;i<list.length;i++)list[i].owner??=owner;
}
function revive(world,dt){
  for(const a of world.actors){
    if(a.side!=='party'||!a.downed||a.revives>=revivesPerRoom||world.phase!=='playing')continue;
    const helped=living(world,'party').some(b=>distance(a,b)<=reviveRange);
    a.revive=helped?a.revive+dt:0;
    if(a.revive>=reviveTime){
      a.downed=false;a.revive=0;a.revives++;
      a.hp=Math.max(1,Math.round(a.stats.hp*reviveShare));
      change(a,'Idle',true);
    }
  }
}
function effects(world,dt){
  const {x:bx,z:bz}=world.bounds;
  if(world.projectiles.length)world.projectiles=world.projectiles.filter(shot=>{
    const travel=dt*9;
    const owner=byId(world,shot.owner);
    for(const e of living(world,'foes')){
      const along=Math.max(0,Math.min(travel,(e.x-shot.x)*shot.dx+(e.z-shot.z)*shot.dz));
      if(Math.hypot(e.x-shot.x-along*shot.dx,e.z-shot.z-along*shot.dz)<=shot.radius+.32){
        if(owner)connect(world,owner,e,shot.damage,'ranged',true);
        return false;
      }
    }
    shot.x+=travel*shot.dx;shot.z+=travel*shot.dz;
    return Math.abs(shot.x)<=bx+.5&&Math.abs(shot.z)<=bz+.5;
  });
  if(world.sigils.length)world.sigils=world.sigils.filter(seal=>{
    seal.remaining-=dt;
    if(seal.remaining>0)return true;
    const caster=byId(world,seal.owner)??living(world,seal.hostile?'foes':'party')[0];
    if(!caster)return false;
    for(const target of living(world,seal.hostile?'party':'foes')){
      if(world.phase!=='playing')break;
      const d=distance(seal,target);
      if(d<=seal.radius&&(seal.inner==null||d>seal.inner))connect(world,caster,target,seal.damage,'magic',true);
    }
    return false;
  });
}
function strikeAll(world,a,target){
  if(target)checkWord(a,target);
  if(a.clip!=='Attack'||a.hitDone)return;
  if(a.style==='attack'){
    if(a.age<a.strikes[a.strike].time)return;
    const {damage,offset}=a.strikes[a.strike++];
    a.hitDone=a.strike===a.strikes.length;
    const caught=living(world,a.side==='party'?'foes':'party').filter(b=>reaches(a,b,offset));
    if(a.landing?.next)a.landing=a.landing.next;
    for(const b of caught){if(world.phase!=='playing')break;connect(world,a,b,damage,'melee',a.hitDone);}
  }else if(target&&a.age>=a.stats.impact){
    const shots=world.projectiles.length,marks=world.sigils.length;
    release(world,a,target);
    tag(world.projectiles,shots,a.id);tag(world.sigils,marks,a.id);
  }
}
// inputs: {[actorId]: input record}. Fighters without one stand idle.
export function stepParty(world,inputs,dt){
  if(world.phase!=='playing')return;
  const before=new Map(world.actors.map(a=>[a.id,[a.x,a.z]]));
  for(const a of world.actors)if(!a.downed)tick(a,dt);
  world.flash=Math.max(0,world.flash-dt);
  for(const a of living(world,'party')){
    const input=inputs[a.id]??idle;
    const target=partyTarget(world,a,input);
    if(!target)continue;
    if(a.clip!=='Attack')a.targetId=target.id;
    controlPlayer(a,a.clip==='Attack'?byId(world,a.targetId)??target:target,input,dt);
  }
  for(const e of living(world,'foes')){
    if(e.clip==='Attack'||e.clip==='Hit')continue;
    const target=foeTarget(world,e);
    if(!target)continue;
    e.targetId=target.id;
    if(distance(e,target)<=e.stats.engage&&holders(world,target)>=tokensPerTarget)circle(e,target,dt);
    else controlEnemy(e,target,dt);
  }
  for(const e of living(world,'foes')){
    const target=byId(world,e.targetId);
    if(target&&!target.downed){const [x,z]=before.get(target.id);listen(e,target,x,z);}
  }
  const standing=world.actors.filter(a=>!a.downed);
  for(let i=0;i<standing.length;i++)for(let j=i+1;j<standing.length;j++)separate(standing[i],standing[j]);
  for(const a of standing){
    if(world.phase!=='playing')break;
    if(a.downed)continue;
    const target=byId(world,a.targetId);
    strikeAll(world,a,target&&!target.downed?target:null);
  }
  if(world.phase==='playing')effects(world,dt);
  for(const e of living(world,'foes')){
    if(!e.bossPhase||world.phase!=='playing')continue;
    const target=byId(world,e.targetId);
    if(!target||target.downed)continue;
    const marks=world.sigils.length;
    pressure({phase:world.phase,opponent:e.fighterId,enemy:e,sigils:world.sigils,bounds:world.bounds,dungeon:world.dungeon},target,e,dt);
    tag(world.sigils,marks,e.id);
  }
  revive(world,dt);
}
