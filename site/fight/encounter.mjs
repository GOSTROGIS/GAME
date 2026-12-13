import { battleStats, hasBeastVariants } from './stats.mjs';
import { marchOpponents } from './march-opponents.mjs';

const warden = { name:'Bell Warden',reach:2.05, attack:1, impact:13/24, hit:11/24 };
export const opponents={
  ...marchOpponents,
  knucklelatch:{reach:2.32,attack:20/24,impact:11/24,hit:10/24,name:'Knucklelatch',engage:1.7,brief:'Watch the hinge claw. Step aside when the ground turns amber, then close in during recovery.'},
  'vesper-cant':{name:'Vesper Cant',reach:4.15,halfWidth:.63,engage:3.3,attack:1.8,impact:1,hit:17/30,brief:'Vesper folds her wings before Last Absolution. Leave the gold lane or evade as her wings sweep open. Strike during her recovery.'}
};
function actor(kind,x,z,stats) {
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
export function encounter(opponent='knucklelatch',{playerId='bell-warden',playerTier=1,custom=false,growth,gear,enemyGear,tier=1}={}) {
  if(!Object.hasOwn(opponents,opponent))throw Error('Unknown opponent '+opponent);
  if(!Object.hasOwn(fighters,playerId))throw Error('Unknown player '+playerId);
  const player={...fighters[playerId],...battleStats(playerId,{growth,gear,tier:hasBeastVariants(playerId)?playerTier:1,controlled:true,custom})};
  const enemy={...opponents[opponent],...battleStats(opponent,{tier,gear:enemyGear,opponentPreset:true})};
  return {playerId,opponent,player:actor('player',-2.4,.35,player),enemy:actor('enemy',2.4,-.35,enemy),phase:'ready',message:'',flash:0};
}
function change(a,clip,force=false) {
  if(a.clip===clip&&!force)return;
  a.landing=null;
  a.sentence=null;
  a.clip=clip;a.age=0;a.version++;a.strike=0;a.hitDone=false;
}
const distance=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
function face(a,b){a.angle=Math.atan2(b.x-a.x,b.z-a.z);}
const wallX=4.6,wallZ=2.8;
function walk(a,x,z,speed,dt){
  a.x=Math.max(-wallX,Math.min(wallX,a.x+x*speed*dt));
  a.z=Math.max(-wallZ,Math.min(wallZ,a.z+z*speed*dt));
}
// Only locomotion is turn-limited. Dodges and attack aim stay responsive.
function turn(a,heading,dt){
  if(!a.stats.turnRate){a.angle=heading;return;}
  const limit=a.stats.turnRate*dt;
  const delta=heading-a.angle;
  const angle=Math.atan2(Math.sin(delta),Math.cos(delta));
  a.angle=Math.abs(angle)<=limit?heading:a.angle+Math.sign(angle)*limit;
}
function markLanding(a){
  const {radius,centers}=a.stats.circle;
  const sin=Math.sin(a.angle),cos=Math.cos(a.angle);
  // Lock every mark at windup so a miss or a sidestep never retargets the next blow.
  const marks=centers??[[0,a.stats.reach-radius]];
  a.landing=marks.reduceRight((next,[side,ahead])=>({
    x:a.x+sin*ahead+cos*side,z:a.z+cos*ahead-sin*side,radius,next
  }),null);
}
function listen(a,b,fromX,fromZ){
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
function checkWord(a,b){
  if(!a.sentence||a.hitDone)return;
  if(Math.abs(a.sentence.x-b.x)<=.46&&Math.abs(a.sentence.z-b.z)<=.44){
    a.sentence.broken=true;
    a.hitDone=true;
  }
}
function attack(a,b){
  a.stamina-=20;
  face(a,b);change(a,'Attack',true);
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
function impact(world,a,b){
  const {damage,offset}=a.strikes[a.strike++];
  a.hitDone=a.strike===a.strikes.length;
  const d=distance(a,b),alignment=((b.x-a.x)*Math.sin(a.angle)+(b.z-a.z)*Math.cos(a.angle))/Math.max(.001,d);
  const forward=d*alignment,side=(b.x-a.x)*Math.cos(a.angle)-(b.z-a.z)*Math.sin(a.angle);
  const lateral=a.stats.splitOffset?Math.abs(side)-a.stats.splitOffset:side-offset;
  const inside=a.stats.cone ? inCone(a.stats,forward,side) :
    a.landing ? distance(a.landing,b)<=a.landing.radius : a.stats.pool ? d<=a.stats.reach : a.stats.halfWidth ? forward>=0 && forward<=a.stats.reach && Math.abs(lateral)<=a.stats.halfWidth : d<=a.stats.reach && alignment>=.3;
  if(a.landing?.next)a.landing=a.landing.next;
  if(!inside||b.evade>0||!damage)return;
  b.hp=Math.max(0,b.hp-damage);
  // The first tap opens a counter window through the rest of a flurry.
  const committed=b.clip==='Attack'&&b.strike===0;
  const protectedTell=committed&&(b.kind==='enemy'?world.opponent:world.playerId)==='vesper-cant';
  const poise=b.stats.poise+(committed&&b.stats.key?5:0);
  const stagger=a.hitDone&&!protectedTell&&damage>=poise;
  if(stagger){change(b,'Hit',true);b.cooldown=b.kind==='enemy'?.46:.12;}
  world.flash=.18;
  world.message=b.kind==='enemy'?(stagger?'Guard broken':'Guard holds'):
    a.stats.key?a.stats.name+' connects':a.stats.halfWidth?'Last Absolution strikes':'The hinge catches you';
  if(!b.hp){change(a,'Victory');change(b,'Yield');world.phase=b.kind==='enemy'?'won':'lost';}
}
function tick(a,dt){
  if(a.clip!=='Attack'&&a.clip!=='Dodge')a.stamina=Math.min(a.stats.stamina,a.stamina+dt*25);
  a.age+=dt;for(const k of ['cooldown','evadeCooldown','evade'])a[k]=Math.max(0,a[k]-dt);
  if(a.clip==='Attack'&&a.age>=a.stats.attack){change(a,'Idle');a.cooldown=a.kind==='enemy'?(a.stats.recovery??.7):.1;}
  if(a.clip==='Hit'&&a.age>=a.stats.hit&&a.hp>0)change(a,'Idle');
}
export function step(world,input,dt){
  if(world.phase!=='playing')return;
  const p=world.player,e=world.enemy;
  const px=p.x,pz=p.z,ex=e.x,ez=e.z;
  tick(p,dt);tick(e,dt);world.flash=Math.max(0,world.flash-dt);
  const len=Math.hypot(input.x,input.z),x=len?input.x/len:0,z=len?input.z/len:0;
  if(p.clip!=='Hit'&&p.clip!=='Attack'){
    if(input.dodge&&!p.evadeCooldown&&p.stamina>=25){p.stamina-=25;p.evade=.25;p.evadeCooldown=.95;p.dx=len?x:-Math.sin(p.angle);p.dz=len?z:-Math.cos(p.angle);}
    if(p.evade){p.angle=Math.atan2(p.dx,p.dz);walk(p,p.dx,p.dz,7,dt);change(p,'Dodge');}
    else if(input.attack&&!p.cooldown&&p.stamina>=20)attack(p,e);
    else if(len){turn(p,Math.atan2(x,z),dt);walk(p,x,z,p.stats.speed,dt);change(p,'Move');}
    else change(p,'Idle');
  }
  const d=distance(p,e);
  if(e.clip!=='Attack'&&e.clip!=='Hit'){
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
        if(Math.abs(tx)>wallX||Math.abs(tz)>wallZ)continue;
        const gap=Math.hypot(tx-e.x,tz-e.z);
        if(gap<best){best=gap;x=(tx-e.x)/gap;z=(tz-e.z)/gap;}
      }
      walk(e,x,z,e.stats.speed,dt);
      change(e,'Move');
    }
    else if(d>e.stats.engage){walk(e,Math.sin(e.angle),Math.cos(e.angle),e.stats.speed,dt);change(e,'Move');}
    else if(!e.cooldown&&e.stamina>=20)attack(e,p);else change(e,'Idle');
  }
  listen(e,p,px,pz);listen(p,e,ex,ez);
  const gap=distance(p,e);
  if(gap<.93){const nx=gap>.001?(p.x-e.x)/gap:1,nz=gap>.001?(p.z-e.z)/gap:0;
    walk(p,nx,nz,(.93-gap)*.5,1);walk(e,-nx,-nz,(.93-gap)*.5,1);}
  for(const [a,b] of [[p,e],[e,p]]){
    if(world.phase!=='playing')break;
    checkWord(a,b);
    if(a.clip==='Attack'&&!a.hitDone&&a.age>=a.strikes[a.strike].time)impact(world,a,b);
  }
}
