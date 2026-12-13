import { createHash } from 'node:crypto';
import catalog from '../../site/model-catalog/catalog.json' with {type:'json'};
import reviews from '../../site/model-catalog/action-reviews.json' with {type:'json'};
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { slots, fittings, bonuses, loadout, readGear, saveGear } from '../../site/fight/gear.mjs';
import { encounter, fighters, opponents, step } from '../../site/fight/encounter.mjs';
import { battleStats, beastAnatomy } from '../../site/fight/stats.mjs';

async function documentFor(file){
  const bytes=await readFile(new URL('../../site/fight/assets/'+file+'.glb',import.meta.url));
  assert.equal(bytes.toString('ascii',0,4),'glTF');
  assert.equal(bytes.readUInt32LE(8),bytes.length);
  if(file==='bell-warden'){
    const key='origins/bell_warden';
    const digest=createHash('sha256').update(bytes).digest('hex');
    assert.equal(digest,catalog.actors[key].sha256);
    assert.equal(digest,reviews[key].sha256);
    assert.equal(bytes.length,catalog.actors[key].bytes);
  }
  return JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
}
const warden=await documentFor('bell-warden');
const skeleton=new Set(warden.skins[0].joints.map(i=>warden.nodes[i].name));
for(const bone of ['head','Bell','Clapper'])assert(skeleton.has(bone),bone);
for(const [name,frames] of Object.entries({Idle:48,Move:18,Attack:24,Hit:11,Dodge:6,Victory:36,Yield:30})){
  const clip=warden.animations.find(a=>a.name===name);
  assert(clip?.channels.length,name);
  const end=Math.max(...clip.channels.map(c=>warden.accessors[clip.samplers[c.sampler].input].max[0]));
  assert(Math.abs(end*24-frames)<.001,name);
}
const gear=await documentFor('gear');
const pieces=new Map();
for(const node of gear.nodes){
  const {bone,item}=node.extras;
  assert(skeleton.has(bone),bone);
  assert(gear.meshes[node.mesh].primitives.length>=2);
  if(!pieces.has(item)) pieces.set(item,new Set());
  assert(!pieces.get(item).has(bone));
  pieces.get(item).add(bone);
}
for(const {key,items} of slots){
  assert(!pieces.has(items[0].id));
  for(const item of items.slice(1)){
    const mounts=pieces.get(item.id);
    assert(mounts?.size,item.id);
    if(key==='wrists')assert.deepEqual(mounts,new Set(['forearm.R','forearm.L']));
  }
}
assert.equal(pieces.size,6);
assert.deepEqual(bonuses({head:'tide',wrists:'alder',weight:-100}),bonuses());
assert.deepEqual(battleStats('bell-warden',{gear:bonuses()}),battleStats('bell-warden'));
const variants=new Set(), outfits=[];
for(const head of slots[0].items){
  for(const shoulders of slots[1].items){
    for(const wrists of slots[2].items){
      const gear=bonuses({head:head.id,shoulders:shoulders.id,wrists:wrists.id});
      const stats=battleStats('bell-warden',{gear});
      assert(stats.speed>0 && stats.hp>0 && stats.damage>0);
      outfits.push(gear);
      variants.add(JSON.stringify(gear));
    }
  }
}
assert.equal(variants.size,27);
const heavy=loadout({head:'vigil',shoulders:'vestry',wrists:'tide'});
const stats=battleStats('bell-warden',{gear:bonuses(heavy)});
assert.equal(stats.hp,118);
assert.equal(stats.damage,32);
assert(stats.weight>stats.loadLimit);
const trained=battleStats('bell-warden',{growth:{endurance:3},gear:bonuses(heavy)});
assert.equal(trained.weight,trained.loadLimit);
assert(trained.speed>stats.speed);
// Check the actual stride and hit, not just the comparison labels.
for(const gear of outfits){
  const world=encounter('knucklelatch',{gear});
  const expected=battleStats('bell-warden',{gear});
  world.phase='playing';
  assert.equal(world.player.hp,expected.hp);
  const x=world.player.x;
  step(world,{x:1,z:0},1/60);
  assert(Math.abs(world.player.x-x-expected.speed/60)<1e-8);
  world.enemy.x=world.player.x+1.7;
  world.enemy.z=world.player.z;
  world.enemy.cooldown=1;
  for(let frame=0;frame<38;frame++)step(world,{x:0,z:0,attack:!frame},1/60);
  assert.equal(world.enemy.hp,world.enemy.stats.hp-expected.damage);
}
const road=await documentFor('road-gear');
const models=new Map();
for(const node of road.nodes){
  const {slot,item}=node.extras;
  assert(!models.has(item));
  assert(road.meshes[node.mesh].primitives.length>=2,item);
  models.set(item,slot);
}
assert.equal(models.size,6);
for(const actor of Object.keys(fighters)){
  assert.equal(fittings.has(actor),!beastAnatomy(actor),'Check '+actor+' with fit-road-gear.mjs');
}
for(const [actor,fitting] of fittings){
  assert(Object.hasOwn(fighters,actor),actor);
  if(!fitting.sockets)continue;
  const {name,sha256}=fighters[actor];
  assert.equal(name,fitting.name);
  assert.equal(fitting.region,fighters[actor].region??'Graven March');
  assert(Math.abs(fitting.yaw-(fighters[actor].yaw??0)*Math.PI/180)<1e-6,actor);
  assert.equal(fitting.file,'road-gear.glb');
  const expected=actor==='vesper-cant'
    ?createHash('sha256').update(await readFile(new URL('../../site/fight/assets/vesper-cant.glb',import.meta.url))).digest('hex')
    :sha256;
  assert.equal(fitting.digest,expected,'Re-measure '+actor+' with fit-road-gear.mjs');
  assert(fitting.center.length===3&&fitting.center.every(Number.isFinite)&&fitting.span>0);
  const pins=[];
  for(const {key,items} of fitting.slots){
    for(const {id} of items.slice(1))assert.equal(models.get(id),key);
    const sockets=fitting.sockets[key];
    assert(sockets.length>0&&sockets.length<=(key==='head'?1:2));
    const joints=new Set();
    for(const [joint,x,y,z,r,yaw,pitch,index,i] of sockets){
      assert(joint&&!joints.has(joint));
      joints.add(joint);
      assert([x,y,z,r,yaw,pitch].every(Number.isFinite)&&r>0);
      assert([index,i].every(v=>Number.isInteger(v)&&v>=0));
      for(const p of pins)assert(Math.hypot(x-p.x,y-p.y,z-p.z)>r+p.r,actor+' has overlapping sockets');
      pins.push({x,y,z,r});
    }
  }
  const [heads,arms,wrists]=fitting.slots;
  const choices=new Set();
  for(const h of heads.items)for(const s of arms.items)for(const w of wrists.items){
    const gear=bonuses({head:h.id,shoulders:s.id,wrists:w.id},actor);
    choices.add(JSON.stringify(gear));
    const {player,enemy}=encounter(actor,{playerId:actor,gear,enemyGear:gear});
    for(const unit of [player,enemy]){
      const stats=battleStats(actor,{gear,controlled:unit===player});
      for(const key of ['hp','damage','weight','speed'])assert.equal(unit.stats[key],stats[key]);
      assert(stats.hp>0&&stats.speed>0&&stats.damage>0);
    }
  }
  assert.equal(choices.size,27);
}
// Names are checked against Blender bind joints before the Yard sanitizes
// punctuation. A paired shoulder slot can move with sleeves or props.
const pairOf=joint=>[joint+'.-1',joint+'.1'];
const customMounts={
  griff_thatcham:{wrists:pairOf('Cuff')},
  joric_loam:{wrists:pairOf('Cuff')},
  alma_fenning:{head:pairOf('Ear')},
  batty_latchford:{head:pairOf('Ear')},
  nelle_latchford:{head:pairOf('Ear')},
  esh_of_the_last_amen:{head:pairOf('Fold')},
  kethran:{head:['Yoke']},
  the_lord_of_the_minute:{head:['Dial']},
  mardek_twice_paid:{shoulders:pairOf('Dish')},
  vesca_shortcloth:{head:['Halo'],shoulders:pairOf('Knee')},
  the_lodger_in_brass:{shoulders:pairOf('Post')},
  avar_smoke:{head:['Lace'],shoulders:pairOf('Flue')},
  grandmother_grell:{head:['Crown']},
  gorath_of_the_glove:{head:['Stump']},
  orrabas:{shoulders:pairOf('Mane')},
  sahr_the_red:{wrists:[...pairOf('Forearm'),...pairOf('Lower Forearm')]}
};
const sleeved=new Set([
  'netta_aster',
  'iri_north',
  'aven_tongueless',
  'brother_iven',
  'seln_clause',
  'moira_quiet',
  'gatewarden_nhal',
  'dain_coal',
  'mera_bolt',
  'tarn_widow',
  'sava_quench',
  'orik_senn',
  'roan_drel',
  'tess_fen',
  'vellin_the_unwritten','arch_lumen_seraphel_orr','nerin_veil','maela_voss',
  'alda_rime','oris_clegg','bram_caul','avren_doss','gloamfarer','grave_tithe_runner',
  'thorn_poacher','kett_sable','neris_thorn','ysra_pell','nima_reed','nabroth',
  'cal_harrow','iva_pell'
]);
// Each fitted opponent has its own digest, mount points, bonuses and save.
for(const [actor,fitting] of fittings){
  if(actor==='bell-warden'||fitting.sockets)continue;
  const outfit=await documentFor(fitting.file.replace(/\.glb$/,''));
  const mounts=new Map();
  for(const node of outfit.nodes){
    const {item,bone,fit}=node.extras;
    assert.equal(fit,opponents[actor].sha256,`Refit ${fitting.name} to the reviewed body`);
    assert(outfit.meshes[node.mesh].primitives.length>=2);
    if(!mounts.has(item))mounts.set(item,new Set());
    assert(!mounts.get(item).has(bone));
    mounts.get(item).add(bone);
  }
  const joints={
    head:['Head'],
    shoulders:pairOf(sleeved.has(actor)?'Sleeve':'Arm'),
    wrists:pairOf('Forearm'),
    ...customMounts[actor]
  };
  for(const {key,items} of fitting.slots){
    for(const {id} of items.slice(1))assert.deepEqual(mounts.get(id),new Set(joints[key]));
  }
  assert.equal(mounts.size,6);
  const [heads,shoulders,wrists]=fitting.slots;
  const choices=new Set();
  for(const h of heads.items)for(const s of shoulders.items)for(const w of wrists.items){
    const enemyGear=bonuses({head:h.id,shoulders:s.id,wrists:w.id},actor);
    choices.add(JSON.stringify(enemyGear));
    const world=encounter(actor,{gear:bonuses(heavy),enemyGear});
    const expected=battleStats(actor,{gear:enemyGear});
    const {enemy,player}=world;
    assert.equal(enemy.hp,expected.hp);
    assert.equal(player.hp,118);
    world.phase='playing';
    enemy.z=player.z;
    const x=enemy.x;
    step(world,{x:0,z:0},1/60);
    assert(Math.abs(enemy.x-x+expected.speed/60)<1e-8);
    const expectedImpact=opponents[actor].impact;
    // A ground circle can miss from too close. Stand just inside its trigger.
    const aim=opponents[actor].circle;
    enemy.x=player.x+(aim?aim.engage-.01:1.35);
    for(let frame=0;frame<Math.ceil(expectedImpact*60)+3;frame++)step(world,{x:0,z:0},1/60);
    assert.equal(player.hp,118-expected.damage);
  }
  assert.equal(choices.size,27);
  assert.deepEqual(bonuses(heavy,actor),bonuses({},actor));
}
const cache=new Map();
Object.defineProperty(globalThis,'localStorage',{configurable:true,value:{
  getItem:key=>cache.get(key),setItem:(key,value)=>cache.set(key,value)
}});
assert(saveGear('bell-warden',heavy));
assert.deepEqual(readGear('bell-warden'),heavy);
assert.deepEqual(readGear('other'),loadout());
const actor='alma_tern';
const tileSet={head:'lintel',shoulders:'kiln',wrists:'stoke'};
assert(saveGear(actor,tileSet));
assert.deepEqual(readGear(actor),tileSet);
assert.deepEqual(readGear('bell-warden'),heavy);
assert.deepEqual(bonuses(tileSet,actor),{hp:21,damage:9,speed:-.3,weight:43});
assert.deepEqual(bonuses(tileSet),bonuses());
const windows={head:'tracery',shoulders:'chapel',wrists:'rosette'};
assert(saveGear('joss_ell',windows));
assert.deepEqual(readGear('joss_ell'),windows);
assert.deepEqual(readGear(actor),tileSet);
assert.deepEqual(readGear('bell-warden'),heavy);
assert.deepEqual(bonuses(windows,'joss_ell'),{hp:33,damage:7,speed:-.33,weight:44});
assert.deepEqual(bonuses(tileSet,'joss_ell'),bonuses());
assert.deepEqual(bonuses(windows,actor),bonuses());
const tablets={head:'epitaph',shoulders:'pediment',wrists:'type'};
assert(saveGear('perrin_lark',tablets));
assert.deepEqual(readGear('perrin_lark'),tablets);
assert.deepEqual(readGear('joss_ell'),windows);
assert.deepEqual(readGear(actor),tileSet);
assert.deepEqual(readGear('bell-warden'),heavy);
assert.deepEqual(bonuses(tablets,'perrin_lark'),{hp:32,damage:8,speed:-.38,weight:45});
assert.deepEqual(bonuses(tablets,'joss_ell'),bonuses());
assert.deepEqual(bonuses(windows,'perrin_lark'),bonuses());
const grain={head:'crown',shoulders:'granary',wrists:'tally'};
assert(saveGear('kell_oren',grain));
assert.deepEqual(readGear('kell_oren'),grain);
assert.deepEqual(readGear('perrin_lark'),tablets);
assert.deepEqual(bonuses(grain,'kell_oren'),{hp:34,damage:8,speed:-.34,weight:46});
assert.deepEqual(bonuses(grain,'perrin_lark'),bonuses());
assert.deepEqual(bonuses(tablets,'kell_oren'),bonuses());
// Existing saves stay on their original side. A mirror has two loadouts.
const field={head:'harvest',shoulders:'sheaf',wrists:'haycord'};
assert(saveGear('kell_oren',field,'player'));
assert.deepEqual(readGear('kell_oren','player'),field);
assert.deepEqual(readGear('kell_oren','enemy'),grain);
assert.deepEqual(bonuses(field,'kell_oren'),{hp:13,damage:2,speed:.29,weight:13});
assert(saveGear('bell-warden',loadout(),'enemy'));
assert.deepEqual(readGear('bell-warden','player'),heavy);
assert.deepEqual(readGear('bell-warden','enemy'),loadout());
const courier={head:'courier',shoulders:'waxcloth',wrists:'dispatch'};
const postal={head:'lockbox',shoulders:'letterplate',wrists:'sealpress'};
assert(saveGear('halric_penn',courier,'player'));
assert(saveGear('halric_penn',postal,'enemy'));
assert.deepEqual(readGear('halric_penn','player'),courier);
assert.deepEqual(readGear('halric_penn','enemy'),postal);
assert.deepEqual(bonuses(courier,'halric_penn'),{hp:12,damage:3,speed:.27,weight:15});
assert.deepEqual(bonuses(postal,'halric_penn'),{hp:34,damage:8,speed:-.38,weight:45});
assert.deepEqual(bonuses(postal,'mavis_latch'),bonuses());
for(const [id,{slots}] of fittings){
  for(const [role,i] of [['player',1],['enemy',2]]){
    const kit=Object.fromEntries(slots.map(s=>[s.key,s.items[i].id]));
    assert(saveGear(id,kit,role));
    assert.deepEqual(readGear(id,role),kit);
  }
  assert.notDeepEqual(readGear(id,'player'),readGear(id,'enemy'));
}
cache.set([...cache.keys()][0],'bad data');
assert.deepEqual(readGear('bell-warden'),loadout());
delete globalThis.localStorage;
assert.equal(saveGear('bell-warden',heavy),false);
console.log(`Verified ${fittings.size} outfits with six fitted pieces and 27 loadouts each, overload, growth, combat and separate saves.`);
