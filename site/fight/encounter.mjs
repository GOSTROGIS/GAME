import { disciplines } from './disciplines.mjs';
import { battleStats, hasBeastVariants, maxRank } from './stats.mjs';
import { marchOpponents } from './march-opponents.mjs';

const warden = { name:'Bell Warden',reach:2.05, attack:1, impact:13/24, hit:11/24 };
export const opponents={
  ...marchOpponents,
  knucklelatch:{reach:2.32,attack:20/24,impact:11/24,hit:10/24,name:'Knucklelatch',engage:1.7,brief:'Watch the hinge claw. Step aside when the ground turns amber, then close in during recovery.'},
  'vesper-cant':{name:'Vesper Cant',reach:4.15,halfWidth:.63,engage:3.3,attack:1.8,impact:1,hit:17/30,brief:'Vesper folds her wings before Last Absolution. Leave the gold lane or evade as her wings sweep open. Strike during her recovery.'}
};
export function actor(kind,x,z,stats) {
  // Allocate the displayed damage once. A missed graze loses its own
  // share instead of carrying extra damage into a later contact.
  let spent=0;
  const strikes=(stats.grazes??[]).map(({time,share,offset=0})=>{
    const damage=Math.min(stats.damage-spent,Math.round(stats.damage*share));
    spent+=damage;
    return {time,damage,offset};
  });
  strikes.push({time:stats.impact,damage:stats.damage-spent,offset:stats.finalOffset??0});
  return {kind,x,z,strikes,strike:0,angle:kind==='player'?Math.PI/2:-Math.PI/2,stats,hp:stats.hp,stamina:stats.stamina,
    clip:'Idle',age:0,version:0,hitDone:false,cooldown:0,evade:0,evadeCooldown:0,dx:0,dz:0};
}
export const fighters=Object.freeze({'bell-warden':warden,...opponents});
export function encounter(opponent='knucklelatch',{playerId='bell-warden',playerTier=1,custom=false,skills={},growth,gear,enemyGear,tier=1}={}) {
  if(!Object.hasOwn(opponents,opponent))throw Error('Unknown opponent '+opponent);
  if(!Object.hasOwn(fighters,playerId))throw Error('Unknown player '+playerId);
  const player={...fighters[playerId],...battleStats(playerId,{growth,gear,tier:hasBeastVariants(playerId)?playerTier:1,controlled:true,custom})};
  const enemy={...opponents[opponent],...battleStats(opponent,{tier,gear:enemyGear,opponentPreset:true})};
  const levels={};
  for(const skill of disciplines(playerId)){
    const rank=skills[skill]??1;
    if(!Number.isInteger(rank)||rank<1||rank>maxRank)throw RangeError('Invalid skill '+skill);
    levels[skill]=rank;
  }
  const boss=enemy.group==='bosses'||opponent==='vesper-cant';
  return {playerId,opponent,
    player:{...actor('player',-2.4,.35,player),skills:levels,focus:100,maxFocus:100,
      guarding:false,guardLock:0,perfect:0,counter:0},
    enemy:{...actor('enemy',2.4,-.35,enemy),bossPhase:boss?1:0,curseTimer:0},
    usage:{melee:0,ranged:0,magic:0},projectiles:[],sigils:[],phase:'ready',message:'',flash:0};
}
export function change(a,clip,force=false) {
  if(a.clip===clip&&!force)return;
  a.style=null;
  a.riposte=false;
  a.guarding=false;
  a.landing=null;
  a.sentence=null;
  a.clip=clip;a.age=0;a.version++;a.strike=0;a.hitDone=false;
}
export const distance=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
export function face(a,b){a.angle=Math.atan2(b.x-a.x,b.z-a.z);}
const wallX=4.6,wallZ=2.8;
// The Yard's duel arena. A party room gives each actor its own bounds.
export const arena=Object.freeze({x:wallX,z:wallZ});
export function walk(a,x,z,speed,dt){
  const {x:bx,z:bz}=a.bounds??arena;
  a.x=Math.max(-bx,Math.min(bx,a.x+x*speed*dt));
  a.z=Math.max(-bz,Math.min(bz,a.z+z*speed*dt));
}
// Only locomotion is turn-limited. Dodges and attack aim stay responsive.
export function turn(a,heading,dt){
  if(!a.stats.turnRate){a.angle=heading;return;}
  const limit=a.stats.turnRate*dt;
  const delta=heading-a.angle;
  const angle=Math.atan2(Math.sin(delta),Math.cos(delta));
  a.angle=Math.abs(angle)<=limit?heading:a.angle+Math.sign(angle)*limit;
}
export function markLanding(a){
  const {radius,centers}=a.stats.circle;
  const sin=Math.sin(a.angle),cos=Math.cos(a.angle);
  // Lock every mark at windup so a miss or a sidestep never retargets the next blow.
  const marks=centers??[[0,a.stats.reach-radius]];
  a.landing=marks.reduceRight((next,[side,ahead])=>({
    x:a.x+sin*ahead+cos*side,z:a.z+cos*ahead-sin*side,radius,next
  }),null);
}
export function listen(a,b,fromX,fromZ){
  const circle=a.stats.circle;
  if(!a.landing||!circle.lockAt||a.age<circle.listenFrom||a.age>=circle.lockAt)return;
  // A collision or a blocked attempt to move is not a footfall.
  if((b.clip==='Move'||b.clip==='Dodge')&&(b.x!==fromX||b.z!==fromZ)){
    face(a,b);markLanding(a);
  }
}
// The halo reads BE STILL AND BOW. The false conjunction is on the
// nearest rail from the start of the cast, well before its turn to glow.
function sentence(target,caster){
  // If either rail is reachable, prefer the one away from the caster.
  const z=Math.abs(target.z)<.65?(caster.z>target.z?-2.35:2.35):Math.sign(target.z)*2.35;
  let x=Math.min(3.35,Math.max(-2.35,target.x));
  // Never put the interrupt directly under a stationary target.
  if(Math.hypot(x-target.x,z-target.z)<.92)x+=x>0?-1.1:1.1;
  return {x,z,broken:false};
}
export function checkWord(a,b){
  if(!a.sentence||a.hitDone)return;
  if(Math.abs(a.sentence.x-b.x)<=.46&&Math.abs(a.sentence.z-b.z)<=.44){
    a.sentence.broken=true;
    a.hitDone=true;
  }
}
export function attack(a,b){
  a.stamina-=20;
  face(a,b);change(a,'Attack',true);
  a.style='attack';
  // Anchor the landing to the ground even if the bodies push one another.
  // Aim one candle at the target. Both bands and the path between
  // them keep this bearing until impact, even if the target moves.
  const split=a.stats.splitOffset;
  if(split)a.angle+=Math.asin(Math.min(.8,split/distance(a,b)));
  if(a.stats.circle)markLanding(a);
  if(a.stats.key==='bestiary/abbot_of_exact_words')a.sentence=sentence(b,a);
}
function inCone({cone,reach,halfWidth},forward,side){
  if(forward<cone.start||forward>reach)return false;
  const t=(forward-cone.start)/(reach-cone.start);
  return Math.abs(side)<=cone.halfWidth+(halfWidth-cone.halfWidth)*t;
}
// Whether one contact of a's authored strike covers b. A party room asks this
// for every opponent, so a sweep or a pool can catch several at once.
export function reaches(a,b,offset){
  const d=distance(a,b),alignment=((b.x-a.x)*Math.sin(a.angle)+(b.z-a.z)*Math.cos(a.angle))/Math.max(.001,d);
  const forward=d*alignment,side=(b.x-a.x)*Math.cos(a.angle)-(b.z-a.z)*Math.sin(a.angle);
  const lateral=a.stats.splitOffset?Math.abs(side)-a.stats.splitOffset:side-offset;
  return a.stats.cone ? inCone(a.stats,forward,side) :
    a.landing ? distance(a.landing,b)<=a.landing.radius : a.stats.pool ? d<=a.stats.reach : a.stats.halfWidth ? forward>=0 && forward<=a.stats.reach && Math.abs(lateral)<=a.stats.halfWidth : d<=a.stats.reach && alignment>=.3;
}
export function impact(world,a,b){
  const {damage,offset}=a.strikes[a.strike++];
  a.hitDone=a.strike===a.strikes.length;
  const inside=reaches(a,b,offset);
  if(a.landing?.next)a.landing=a.landing.next;
  if(inside)connect(world,a,b,damage,'melee',a.hitDone);
}
// A short re-arm delay prevents tapping guard every frame to stay invulnerable.
export function block(world,target,damage){
  if(target.perfect>0){
    target.counter=1.3;
    target.perfect=0;
    world.message='Perfect guard · counter now';
    return 0;
  }
  const cost=Math.ceil(damage*.85);
  if(target.stamina>=cost){
    target.stamina-=cost;
    world.message='Blocked';
    return Math.ceil(damage*.2);
  }
  target.stamina=0;
  target.guardLock=.8;
  change(target,'Hit',true);
  return damage;
}
// A duel world has no hooks. A party world uses world.hooks to track threat,
// credit only the local player's skills and down a fighter instead of ending play.
export function connect(world,a,b,raw,skill,final,force=1){
  if(world.phase!=='playing'||b.evade>0||!raw||b.downed)return;
  const resist=skill==='magic'?b.stats.magicResist:b.stats.physicalResist;
  // Compress the long mastery tail. Rank 1 leaves every authored contact intact.
  const mastery=a.skills?1+.5*Math.log10(a.skills[skill])/3:1;
  let damage=Math.max(1,Math.round(raw*mastery*(1-resist)));
  const guarded=b.guarding;
  if(guarded)damage=block(world,b,damage);
  if(!damage)return;
  if(a.kind==='player'){
    if(world.localId==null||a.id===world.localId)world.usage[skill]+=Math.min(b.hp,damage);
    if(skill==='melee')a.focus=Math.min(a.maxFocus,a.focus+8);
  }
  b.hp=Math.max(0,b.hp-damage);
  world.hooks?.hit?.(world,a,b,damage);
  // The first tap opens a counter window through the rest of a flurry.
  const committed=b.clip==='Attack'&&b.strike===0;
  const protectedTell=committed&&(b.fighterId??(b.kind==='enemy'?world.opponent:world.playerId))==='vesper-cant';
  const poise=b.stats.poise+(committed&&b.stats.key?5:0);
  const stagger=final&&!protectedTell&&!guarded&&damage*force>=poise;
  if(stagger){change(b,'Hit',true);b.cooldown=b.kind==='enemy'?.46:.12;}
  world.flash=.18;
  if(guarded&&!b.guarding)world.message='Guard shattered';
  if(!guarded)world.message=b.kind==='enemy'?(stagger?'Guard broken':'Guard holds'):
    skill==='magic'?'The curse erupts':a.stats.key?a.stats.name+' connects':a.stats.halfWidth?'Last Absolution strikes':'The hinge catches you';
  if(!b.hp){
    if(world.hooks?.defeat)world.hooks.defeat(world,a,b);
    else{change(a,'Victory');change(b,'Yield');world.phase=b.kind==='enemy'?'won':'lost';}
  }
}
// Drive each rig to its authored contact frame at the tempo of the chosen art.
// No alternative attack can inherit multi-hit, lane or sentence effects.
const arts={
  melee:{stamina:34,windup:.82},
  ranged:{stamina:16,windup:.35},
  magic:{stamina:0,windup:.45}
};
const artKeys=Object.keys(arts);
export function beginArt(p,e,input){
  const style=artKeys.find(key=>input[key]&&p.skills[key]);
  if(!style)return;
  const riposte=style==='melee'&&p.counter>0;
  const cost=riposte?0:arts[style].stamina;
  if(p.stamina<cost||(style==='magic'&&p.focus<36))return;
  p.stamina-=cost;
  if(style==='magic')p.focus-=36;
  face(p,e);change(p,'Attack',true);
  p.style=style;
  p.riposte=riposte;
  if(riposte)p.counter=0;
}
function mark(world,target,radius,duration,damage,hostile){
  world.sigils.push({x:target.x,z:target.z,radius,remaining:duration,duration,damage,hostile});
}
export function release(world,p,e){
  p.hitDone=true;
  const {damage}=p.stats,dx=Math.sin(p.angle),dz=Math.cos(p.angle);
  if(p.style==='ranged'){
    world.projectiles.push({x:p.x,z:p.z,dx,dz,radius:.22,damage:damage*.7});
  }else if(p.style==='magic'){
    mark(world,e,1.35,.65,damage*1.25,false);
  }else{
    const d=distance(p,e);
    if(d<=2.25&&(e.x-p.x)*dx+(e.z-p.z)*dz>=.25*d)
      connect(world,p,e,damage*(p.riposte?2:1.5),'melee',true,2);
  }
}
export function resolveEffects(world,p,e,dt){
  if(world.projectiles.length)world.projectiles=world.projectiles.filter(shot=>{
    const travel=dt*9;
    const along=Math.max(0,Math.min(travel,(e.x-shot.x)*shot.dx+(e.z-shot.z)*shot.dz));
    if(Math.hypot(e.x-shot.x-along*shot.dx,e.z-shot.z-along*shot.dz)<=shot.radius+.32){
      connect(world,p,e,shot.damage,'ranged',true);
      return false;
    }
    shot.x+=travel*shot.dx;shot.z+=travel*shot.dz;
    return Math.abs(shot.x)<=wallX+.5&&Math.abs(shot.z)<=wallZ+.5;
  });
  if(world.sigils.length)world.sigils=world.sigils.filter(seal=>{
    seal.remaining-=dt;
    if(seal.remaining>0)return true;
    const target=seal.hostile?p:e;
    const d=distance(seal,target);
    if(d<=seal.radius&&(seal.inner==null||d>seal.inner))
      connect(world,seal.hostile?e:p,target,seal.damage,'magic',true);
    return false;
  });
}
// Each rite leaves a different escape route. Marks never track after placement.
const flanks=new Set(['the_long_father','sister_orra','gorath_of_the_glove','vesca_shortcloth','mother_nacre_open_rib','canoness_vael_kindly_knife','deacon_halix_bell_of_noon']);
const echo=new Set(['the_lord_of_the_minute','mardek_twice_paid','abbot_of_exact_words','sahr_the_red','esh_of_the_last_amen','the_unentered','vathriel']);
const roots=new Set(['mother_of_reeds','zaroth_the_gardener','mother_ossua','grandmother_grell','orrabas','the_lodger_in_brass']);
function sealAt(world,x,z,radius,delay,scale){
  const {x:bx,z:bz}=world.bounds??arena;
  if(Math.abs(x)>bx+radius*.5||Math.abs(z)>bz+radius*.5)return;
  mark(world,{x,z},radius,delay,world.enemy.stats.damage*scale,true);
}
export function pressure(world,p,e,dt){
  if(!e.bossPhase||world.phase!=='playing')return;
  const phase=e.hp*3<=e.stats.hp?3:e.hp*3<=e.stats.hp*2?2:1;
  if(phase>e.bossPhase){
    e.bossPhase=phase;
    e.curseTimer=0;
  }
  if(phase===1)return;
  e.curseTimer-=dt;
  if(e.curseTimer>0)return;
  e.curseTimer=phase===2?5:3.6;
  const id=world.opponent;
  if(id==='nyx_vey'){
    // Two staves of a tune: first across the player’s path, then along it.
    // Leave the original centre free for the return after a cyan pulse.
    const d=distance(e,p);
    const dx=d?(e.x-p.x)/d:1,dz=d?(e.z-p.z)/d:0;
    for(const side of [-1,1]){
      sealAt(world,p.x+side*dz*1.79,p.z-side*dx*1.79,.77,1.36,.47);
      if(phase===3)sealAt(world,p.x+side*dx*1.79,p.z+side*dz*1.79,.77,2.22,.56);
    }
  }else if(id==='liria_whelp'){
    // The cord is measured once. Both ends tighten first, leaving a gap
    // in the middle until she ties the third knot in the last phase.
    const d=Math.max(.01,distance(e,p));
    const dx=(e.x-p.x)/d,dz=(e.z-p.z)/d;
    const spread=Math.max(1.13,Math.min(2.2,d*.5));
    for(const side of [-1,1]){
      const x=p.x+side*spread*dx,z=p.z+side*spread*dz;
      sealAt(world,x,z,.86,1.44,.5);
    }
    if(phase===3)mark(world,p,1.18,2.18,e.stats.damage*.76,true);
  }else if(echo.has(id)){
    // The second toll is wider. Stay out until the last inscription fades.
    mark(world,p,.95,1.05,e.stats.damage*.45,true);
    if(phase===3)mark(world,p,1.85,2.05,e.stats.damage*.7,true);
  }else if(flanks.has(id)){
    // A pair of hands closes on the dodge lanes. Retreat along the centre.
    const d=Math.max(.01,distance(e,p)),dx=(e.x-p.x)/d,dz=(e.z-p.z)/d;
    for(const side of [-1,1])sealAt(world,p.x-side*dz*1.5,p.z+side*dx*1.5,.99,1.65,.5);
    if(phase===3)mark(world,p,.98,1.16,e.stats.damage*.55,true);
  }else if(roots.has(id)){
    // The guardian claims its own ground first, then the player's.
    mark(world,e,2.1,1.52,e.stats.damage*.65,true);
    if(phase===3)mark(world,p,1.12,1.12,e.stats.damage*.45,true);
  }else{
    mark(world,p,1.15,1.3,e.stats.damage*.5,true);
    if(phase===3){
      const t=Math.min(1,2/Math.max(.01,distance(e,p)));
      mark(world,{x:p.x+t*(e.x-p.x),z:p.z+t*(e.z-p.z)},1.05,1.9,e.stats.damage*.6,true);
    }
  }
}
export function tick(a,dt){
  if(a.kind==='player'){
    for(const key of ['counter','guardLock','perfect'])a[key]=Math.max(0,a[key]-dt);
    if(a.clip==='Idle'||a.clip==='Move')a.focus=Math.min(a.maxFocus,a.focus+dt*5);
  }
  if(!a.guarding&&a.clip!=='Attack'&&a.clip!=='Dodge')a.stamina=Math.min(a.stats.stamina,a.stamina+dt*25);
  const tempo=arts[a.style] ? a.stats.impact/(a.riposte ? .24 : arts[a.style].windup) : 1;
  a.age+=dt*tempo;
  for(const k of ['cooldown','evadeCooldown','evade'])a[k]=Math.max(0,a[k]-dt);
  if(a.clip==='Attack'&&a.age>=a.stats.attack){change(a,'Idle');a.cooldown=a.kind==='enemy'?(a.stats.recovery??.7):.1;}
  if(a.clip==='Hit'&&a.age>=a.stats.hit&&a.hp>0)change(a,'Idle');
}
// The controlled fighter's movement, guard, evasion and attacks for one tick.
export function controlPlayer(p,e,input,dt){
  const len=Math.hypot(input.x,input.z),x=len?input.x/len:0,z=len?input.z/len:0;
  const wasGuarding=p.guarding;
  p.guarding=false;
  if(p.clip==='Hit'||p.clip==='Attack')return;
  if(input.dodge&&!p.evadeCooldown&&p.stamina>=25){p.stamina-=25;p.evade=.25;p.evadeCooldown=.95;p.dx=len?x:-Math.sin(p.angle);p.dz=len?z:-Math.cos(p.angle);}
  if(p.evade){p.angle=Math.atan2(p.dx,p.dz);walk(p,p.dx,p.dz,7,dt);change(p,'Dodge');}
  else if(input.attack&&!p.cooldown&&p.stamina>=20)attack(p,e);
  else if(!p.cooldown)beginArt(p,e,input);
  if(p.clip!=='Attack'&&!p.evade){
    if(input.guard&&p.stamina>0&&(wasGuarding||!p.guardLock)){
      change(p,len?'Move':'Idle');
      face(p,e);walk(p,x,z,p.stats.speed*.35,dt);
      p.guarding=true;
      if(!wasGuarding){p.perfect=.2;p.guardLock=.55;}
    }
    else if(len){turn(p,Math.atan2(x,z),dt);walk(p,x,z,p.stats.speed,dt);change(p,'Move');}
    else change(p,'Idle');
  }
}
// The opponent's pursuit and attack decision against one target for one tick.
export function controlEnemy(e,p,dt){
  if(e.clip==='Attack'||e.clip==='Hit')return;
  const d=distance(p,e);
  const {x:bx,z:bz}=e.bounds??arena;
  turn(e,Math.atan2(p.x-e.x,p.z-e.z),dt);
  // Back out of the blind spot before committing to a distant attack.
  const near=e.stats.circle?e.stats.reach-2*e.stats.circle.radius:e.stats.cone?.start;
  if(near!=null && d<near+.05){
    // Pick the nearest usable attack position, even when pinned in a corner.
    let x=0,z=0,best=Infinity;
    for(let i=0;i<16;i++){
      // Static directions avoid oscillation as the actor turns against a wall.
      const angle=Math.PI*i/8;
      const tx=p.x-Math.sin(angle)*e.stats.engage,tz=p.z-Math.cos(angle)*e.stats.engage;
      if(Math.abs(tx)>bx||Math.abs(tz)>bz)continue;
      const gap=Math.hypot(tx-e.x,tz-e.z);
      if(gap<best){best=gap;x=(tx-e.x)/gap;z=(tz-e.z)/gap;}
    }
    walk(e,x,z,e.stats.speed,dt);
    change(e,'Move');
  }
  else if(d>e.stats.engage){walk(e,Math.sin(e.angle),Math.cos(e.angle),e.stats.speed,dt);change(e,'Move');}
  else if(!e.cooldown&&e.stamina>=20)attack(e,p);else change(e,'Idle');
}
// Push two overlapping bodies apart equally.
export function separate(p,e){
  const gap=distance(p,e);
  if(gap<.93){const nx=gap>.001?(p.x-e.x)/gap:1,nz=gap>.001?(p.z-e.z)/gap:0;
    walk(p,nx,nz,(.93-gap)*.5,1);walk(e,-nx,-nz,(.93-gap)*.5,1);}
}
// Advance a's attack against b: a contact frame, a released art or the Abbot's word.
export function strike(world,a,b){
  checkWord(a,b);
  if(a.clip!=='Attack'||a.hitDone)return;
  if(a.style==='attack'){
    if(a.age>=a.strikes[a.strike].time)impact(world,a,b);
  }else if(a.age>=a.stats.impact)release(world,a,b);
}
export function step(world,input,dt){
  if(world.phase!=='playing')return;
  const p=world.player,e=world.enemy;
  const px=p.x,pz=p.z,ex=e.x,ez=e.z;
  tick(p,dt);tick(e,dt);world.flash=Math.max(0,world.flash-dt);
  controlPlayer(p,e,input,dt);
  controlEnemy(e,p,dt);
  listen(e,p,px,pz);listen(p,e,ex,ez);
  separate(p,e);
  for(const [a,b] of [[p,e],[e,p]]){
    if(world.phase!=='playing')break;
    strike(world,a,b);
  }
  if(world.phase==='playing')resolveEffects(world,p,e,dt);
  pressure(world,p,e,dt);
}
