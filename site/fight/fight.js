import { storage as gameSaves, shell, slotId } from './platform/boot.mjs';
import { gameStorage } from './platform/storage.mjs';
import { createPlayPad, trackDevice } from './platform/input.mjs';
import { procession, dressShadows } from './procession.mjs';
import { createExpeditions, dungeons } from './expeditions.mjs';
import { createScenery } from './scenery.mjs';
import { humanArts } from './human-arts.mjs';
import { beastArts } from './beast-arts.mjs';
import { disciplines } from './disciplines.mjs';
import { combatView } from './combat-view.mjs';
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { encounter,step,opponents,fighters } from './encounter.mjs';

import { createWhistle } from './whistle.mjs';
import { hasBeastVariants, challengerTraining } from './stats.mjs';
import { legacyProfiles, ranksPerTier } from './legacy-opponents.mjs';
import { createWardrobe } from './gear-ui.mjs';
import { createStore, ownedSet } from './save.mjs';
import { createGrowth } from './growth.mjs';
import { beastRegions, beastTiers, applyBeastVariant } from './beast-variants.mjs';

const find=id=>document.getElementById(id);
const stage=find('stage'), banner=find('banner'), start=find('start'), pause=find('pause'), reset=find('reset');
const keys=new Set(),held=new Map(),queued={};
const chooser=find('opponent'),region=find('region'),tier=find('tier');
const player=find('player'),playerRegion=find('player-region'),playerTier=find('player-tier');
const saveKey='hollow-march:yard-player:v1';
const params=new URLSearchParams(location.search);
let openedPanel=false;
// Sent here from the courtyard: the way back leads first in the header.
if(params.get('from')==='courtyard'){
  const back=document.createElement('a');back.href='courtyard/';back.textContent='Back to the courtyard';back.className='back-courtyard';
  document.querySelector('header')?.prepend(back);
}
for(const [id,label] of [['origins','Origins'],['people','Factionless'],['cast','Cast'],['register','Registers'],['enemies','March beasts'],['mutants','The Washhouse Kin'],['bosses','Bosses'],['bestiary','Field guide']]){
  const group=document.createElement('optgroup');
  group.label=label;
  for(const [key,entry] of Object.entries(opponents)){
    if(entry.group===id)group.append(new Option(entry.name,key));
  }
  if(group.children.length)chooser.append(group);
}
for(const node of chooser.children)player.append(node.cloneNode(true));
let selected=params.get('player');
try{selected??=gameStorage().getItem(saveKey);}catch{}
if(Object.hasOwn(fighters,selected))player.value=selected;
if(Object.hasOwn(opponents,params.get('opponent')))chooser.value=params.get('opponent');
// Older links can include an ignored beast tier on a person. Only
// opt these opponents into training through an explicit training value.
function trainingKey(id){
  return challengerTraining(id)&&!legacyProfiles[id]?.opponentTraining?'training':'tier';
}
for(const [select,options] of [[region,beastRegions],[tier,beastTiers],[playerRegion,beastRegions],[playerTier,beastTiers]]){
  for(const {id,label} of options)select.append(new Option(label,id));
  const value=params.get(select===tier?trainingKey(chooser.value):select.id);
  if(options.some(o=>String(o.id)===value))select.value=value;
}
const progression=createGrowth({onChange:refit});
progression.select(player.value);
// The player wears only gear they own. It is read on every wardrobe change,
// so a floor cleared in another tab shows up here. Without storage nothing
// can be owned or saved, so the wardrobe stays free.
let dungeonSave=null;
dungeonSave=createStore(gameSaves);
// Tests and tools read the open save through this, as the dungeon page's window.dungeon.saves.
window.yard={saves:gameSaves,slotId};
const ownedGear=()=>{try{return dungeonSave?ownedSet(dungeonSave.load()):null;}catch{return null;}};
const gear=createWardrobe({onChange:refit,getGrowth:()=>progression.growth,getCustom:()=>progression.custom,getTier:()=>Number(tier.value),getOwned:ownedGear});
const journeys=createExpeditions();
const routes=find('routes');
let route=dungeons.find(d=>d.id===params.get('dungeon'))?.id??'';
let checkpoint,report='',advance=false;
let duel=[chooser.value,region.value,tier.value];
for(const dungeon of dungeons){
  const button=document.createElement('button');
  button.type='button';button.dataset.route=dungeon.id;button.textContent=dungeon.name;
  routes.append(button);
}
routes.addEventListener('click',event=>{
  const button=event.target.closest('button');
  if(!button||route===button.dataset.route)return;
  if(!route)duel=[chooser.value,region.value,tier.value];
  route=button.dataset.route;
  if(!route)[chooser.value,region.value,tier.value]=duel;
  configure();
});
function chooseFloor(){
  checkpoint=journeys.status(player.value,route);
  advance=false;report='';
  for(const b of routes.children)b.setAttribute('aria-pressed',String(route===b.dataset.route));
  for(const field of [chooser,region,tier])field.disabled=!!checkpoint;
  find('trail').hidden=!checkpoint;
  document.body.dataset.route=route;
  find('banner').querySelector('.kicker').textContent=checkpoint?'DUNGEON ENCOUNTER':'FREE DUEL';
  if(!checkpoint)return;
  const {dungeon,floor,depth,clears,saved}=checkpoint;
  chooser.value=floor.opponent;region.value=floor.region;tier.value=String(floor.tier);
  find('land').textContent=floor.region+' / FLOOR '+depth+' OF '+dungeon.floors.length;
  find('room').textContent=floor.name;
  find('story').textContent=(depth===1?dungeon.lore+' ':'')+floor.lore;
  find('record-route').textContent=progression.custom?'Practice · No progress':
    (saved?'Checkpoint · ':'Session only · ')+clears+' clear'+(clears===1?'':'s');
  find('steps').replaceChildren(...dungeon.floors.map((room,i)=>{
    const step=document.createElement('li');
    step.title=room.name;step.setAttribute('aria-label',room.name);
    step.textContent=i+1<depth?'✓':i===dungeon.floors.length-1?'♛':String(i+1);
    if(i+1===depth)step.setAttribute('aria-current','step');
    return step;
  }));
}
chooseFloor();
const fresh=()=>journeys.prepare({...encounter(chooser.value,{
  playerId:player.value,playerTier:Number(playerTier.value),custom:progression.custom,
  skills:progression.skills,growth:progression.growth,gear:gear.bonuses(player.value,'player'),
  enemyGear:gear.bonuses(chooser.value,'enemy'),tier:Number(tier.value)
}),region:hasBeastVariants(chooser.value)&&region.value!=='original'
    ?region.value:opponents[chooser.value].region??'Hearthmere'},route,progression.custom);
let world=fresh(),ready=false,shown='',selectFighter;
const sound=find('sound');
const whistle=createWhistle(sound,()=>world);
function describe(){
  const journal=new URL('journal/',location.href);
  journal.searchParams.set('player',world.playerId);
  journal.searchParams.set('place',world.region);
  if(route)journal.searchParams.set('dungeon',route);
  find('journal').href=journal;
  whistle.select(world.opponent);
  const {player:p,enemy:e}=world;
  find('player-name').textContent=p.stats.name;
  const playerCoats=hasBeastVariants(world.playerId);
  find('player-variants').hidden=!playerCoats;
  if(!playerCoats)playerTier.selectedIndex=0;
  find('foe-name').textContent=e.stats.name;
  const preset=!!challengerTraining(world.opponent);
  const baseLevel=world.opponent==='vesper-cant'?20:1;
  const boss=preset||e.stats.group==='bosses';
  const controls=find('variants');
  controls.hidden=!e.stats.anatomy&&!boss;
  for(const menu of [playerRegion,region])menu.title=menu.selectedOptions[0].text;
  region.hidden=find('region-label').hidden=boss;
  find('tier-label').textContent=boss?'Training':'Tier';
  find('tier-help').hidden=!boss;
  if(boss)find('tier-help').textContent=preset?'The opponent starts at level '+baseLevel+'. Each higher tier adds 10 ranks.':'Each tier gives the boss 10 growth ranks.';
  for(const {id,label} of beastTiers){
    tier.options[id-1].textContent=boss?'Tier '+id+' · Level '+(baseLevel+ranksPerTier*(preset?id-1:id)):label;
  }
  const profile=find('profile');
  profile.hidden=!e.stats.key;
  if(e.stats.key){
    profile.textContent=e.stats.name+' profile';
    const register=legacyProfiles[world.opponent]?.register;
    profile.href=register?'../factions/'+register+'/register/#'+world.opponent:
      e.stats.group==='origins'?'../characters/origins/'+world.opponent+'/':
      (e.stats.key.startsWith('bestiary/')?'../bestiary/forms/':'../characters/cast/')+world.opponent+'/';
  }else profile.removeAttribute('href');
  find('warden').max=p.stats.hp;
  find('crab').max=e.stats.hp;
  find('stamina').max=p.stats.stamina;
  showArts();
  hud(p,e);
  progression.update(p.stats,e.stats);
}
function showArts(){
  const available=disciplines(world.playerId);
  const ranks=progression.skills;
  for(const button of document.querySelectorAll('[data-school]')){
    const school=button.dataset.school;
    button.hidden=!available.includes(school);
    button.querySelector('small').textContent=school+' · '+ranks[school];
  }
  find('focus').hidden=!available.includes('magic');
}
function hud(p,e){
  for(const [id,a] of [['warden',p],['crab',e]]){
    const label=a.hp+' / '+a.stats.hp;
    if(find(id).value!==a.hp)find(id).value=a.hp;
    if(find(id+'-v').textContent!==label)find(id+'-v').textContent=label;
  }
  find('stamina').value=p.stamina;
  find('focus').max=p.maxFocus;
  find('focus').value=p.focus;
  const phase=e.bossPhase;
  const state=phase?['','I · Watchful','II · Wrath','III · Reckoning'][phase]:'';
  if(find('phase').textContent!==state)find('phase').textContent=state;
  const defense=p.counter>0?'Counter · Q':p.guarding?'Guarding':'';
  if(find('defense').textContent!==defense)find('defense').textContent=defense;
  for(const [id,active] of [['guard',p.guarding],['melee',p.counter>0]]){
    find(id).classList.toggle('lit',!!active);
  }
}
function refit(configuring=false){
  whistle.stop();
  chooseFloor();
  const old=world.opponent;
  world=fresh();describe();clearInput();pause.hidden=true;shown='';
  if(configuring!==true&&old!==world.opponent&&selectFighter&&ready){selectFighter();return;}
  progression.setPhase(world.phase);gear.setPhase(world.phase);
  if(ready)dialog('Hold the yard',world.enemy.stats.brief,'Enter the yard');
}
function configure(event){
  if(world.playerId!==player.value){
    progression.select(player.value);
    // Choosing a fighter here never changes whose save this is.
  }
  // Training ranks and beast markings have independent meanings.
  if(event?.target===chooser&&(!!challengerTraining(world.opponent)!==!!challengerTraining(chooser.value)||(world.enemy.stats.group==='bosses')!==(opponents[chooser.value].group==='bosses')))tier.selectedIndex=0;
  refit(true);
  const url=new URL(location.href);
  if(route)url.searchParams.set('dungeon',route);else url.searchParams.delete('dungeon');
  url.searchParams.delete('tier');
  url.searchParams.delete('training');
  for(const select of [player,chooser,playerRegion,playerTier,region,tier]){
    if(route&&[chooser,region,tier].includes(select)){url.searchParams.delete(select.id);continue;}
    if(select!==chooser&&select!==player&&(select.parentElement.hidden||select.hidden||select.selectedIndex===0))url.searchParams.delete(select.id);
    else url.searchParams.set(select===tier?trainingKey(chooser.value):select.id,select.value);
  }
  history.replaceState(null,'',url);
  selectFighter?.();
}
describe();
find('brief').textContent=world.enemy.stats.brief;
player.onchange=playerRegion.onchange=playerTier.onchange=chooser.onchange=region.onchange=tier.onchange=configure;
function clearInput(){keys.clear();held.clear();for(const key in queued)queued[key]=false;}
function dialog(title,brief,action){
  if(checkpoint&&title==='Hold the yard'){
    title=checkpoint.floor.name;
    brief=checkpoint.floor.hazard+' '+brief;
    if(action==='Enter the yard')action='Enter floor '+checkpoint.depth;
  }
  banner.hidden=false;find('title').textContent=title;find('brief').textContent=brief;start.textContent=action;if(!document.querySelector("dialog[open]")&&!start.disabled)start.focus({preventScroll:true});}
function play(){if(!ready)return;if(advance){configure();return;}if(world.phase!=='paused')world=fresh();world.phase='playing';whistle.start();gear.setPhase(world.phase);progression.setPhase(world.phase);clearInput();banner.hidden=true;pause.hidden=false;stage.focus();shown='';}
function stop(){if(world.phase!=='playing')return;world.phase='paused';whistle.stop();clearInput();pause.hidden=true;dialog('A moment’s rest','The fight is paused.','Resume fight');}
start.onclick=play;reset.onclick=()=>{if(advance){configure();return;}world=fresh();play();};pause.onclick=stop;
const actions={Space:'attack',ShiftLeft:'dodge',ShiftRight:'dodge',KeyQ:'melee',KeyE:'ranged',KeyR:'magic'};
const inputs={KeyF:'guard',ArrowLeft:'left',KeyA:'left',ArrowRight:'right',KeyD:'right',ArrowUp:'up',KeyW:'up',ArrowDown:'down',KeyS:'down'};
window.addEventListener('keydown',e=>{
  if(document.querySelector('dialog[open]')||e.target.tagName==='SELECT')return;
  if(e.code==='KeyP'&&!e.repeat&&['playing','paused'].includes(world.phase)){e.preventDefault();world.phase==='paused'?play():stop();return;}
  if(e.target===chooser||world.phase!=='playing'||!(e.code in inputs||e.code in actions))return;
  if(e.target.tagName==='BUTTON'&&e.code==='Space')return;
  e.preventDefault();if(inputs[e.code])keys.add(e.code);
  else if(!e.repeat)queued[actions[e.code]]=true;
});
window.addEventListener('keyup',e=>keys.delete(e.code));window.addEventListener('blur',stop);
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
for(const b of document.querySelectorAll('[data-dir],[data-act]')){
  b.addEventListener('pointerdown',e=>{if(world.phase!=='playing')return;e.preventDefault();b.setPointerCapture(e.pointerId);
    if(b.dataset.dir)held.set(e.pointerId,b.dataset.dir);else queued[b.dataset.act]=true;stage.focus({preventScroll:true});});
  for(const event of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(event,e=>held.delete(e.pointerId));
  b.addEventListener('click',e=>{if(!e.detail&&world.phase==='playing'&&b.dataset.act)queued[b.dataset.act]=true;});
}
// A gamepad joins the keyboard and the touch pad. It is read once per frame.
const playPad=createPlayPad(),device=trackDevice(playPad);
let pad={x:0,z:0,held:new Set(),pressed:new Set(),connected:false};
function readPad(){
  pad=playPad.read();device.update(pad);
  if(document.querySelector('dialog[open]'))return;
  if(pad.pressed.has('menu')&&['playing','paused'].includes(world.phase)){world.phase==='paused'?play():stop();return;}
  // With the banner up, A presses its button: start, resume or the next floor.
  if(world.phase!=='playing'){if(pad.pressed.has('attack')&&!banner.hidden&&!start.disabled)start.click();return;}
  for(const a of ['attack','dodge','melee','ranged','magic'])if(pad.pressed.has(a))queued[a]=true;
}
function input(){const dirs=new Set([...keys].map(k=>inputs[k]).concat([...held.values()]));
  let x=Number(dirs.has('right'))-Number(dirs.has('left')),z=Number(dirs.has('down'))-Number(dirs.has('up'));
  if(!x&&!z){x=pad.x;z=pad.z;}
  if(!x&&!z){x=Number(pad.held.has('right'))-Number(pad.held.has('left'));z=Number(pad.held.has('down'))-Number(pad.held.has('up'));}
  return {guard:dirs.has('guard')||pad.held.has('guard'),x,z,...queued};}
async function boot(){
  const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.65));renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
  renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.18;stage.append(renderer.domElement);
  const scene=new T.Scene();
  const drawCombat=combatView(scene);
  scene.background=new T.Color(0x252b2a);scene.fog=new T.FogExp2(0x252b2a,.037);
  const room=new RoomEnvironment(),pm=new T.PMREMGenerator(renderer),env=pm.fromScene(room,.06);scene.environment=env.texture;scene.environmentIntensity=.48;room.dispose();pm.dispose();
  const camera=new T.OrthographicCamera(-6,6,4,-4,.1,70);
  const sun=new T.DirectionalLight(0xffe2b0,3.1);sun.position.set(-4,8,3);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);
  Object.assign(sun.shadow.camera,{left:-8,right:8,top:7,bottom:-7});sun.shadow.normalBias=.025;scene.add(sun,new T.HemisphereLight(0xcce4e8,0x494030,1.65));
  const rim=new T.DirectionalLight(0xabd0df,2.2);rim.position.set(3,4,-5);scene.add(rim);
  function stone(w,h,d,x,y,z,color){const obj=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshStandardMaterial({color,roughness:.93}));
    obj.position.set(x,y,z);obj.receiveShadow=true;obj.castShadow=h>.25;scene.add(obj);return obj;}
  stone(20,.21,13,0,-.18,0,0x303735);
  const slate=await new T.TextureLoader().loadAsync('assets/sill-yard.webp');
  slate.colorSpace=T.SRGBColorSpace;slate.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
  // Reflect the outer slate beyond the rail for wide camera views. The original
  // 16.5 by 11 center still samples [0,1] on each axis, preserving the painted rings.
  slate.wrapS=slate.wrapT=T.MirroredRepeatWrapping;
  slate.repeat.set(2,2);
  slate.offset.set(-.5,-.5);
  const floor=new T.Mesh(new T.PlaneGeometry(33,22),new T.MeshStandardMaterial({map:slate,color:0x9daba4,roughness:.98}));
  floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;floor.position.y=-.015;scene.add(floor);
  for(const z of [-3.55,3.55])stone(10.5,.12,.17,0,.01,z,0x423e33);
  for(const x of [-5.2,5.2])stone(.17,.12,7.25,x,.01,0,0x423e33);
  for(const x of [-5.65,5.65])for(const z of [-3.8,0,3.8]){
    stone(.6,1.1,.64,x,.45,z,0x292d2b);stone(.76,.13,.8,x,1,z,0x49463d);
    const flame=new T.Mesh(new T.OctahedronGeometry(.18),new T.MeshBasicMaterial({color:0xffcf86}));flame.scale.y=1.7;flame.position.set(x,1.26,z);scene.add(flame);
  }
  const scenery=createScenery(scene,floor,rim);
  const arc=new T.Mesh(new T.BufferGeometry(),new T.MeshBasicMaterial({color:0xe99e4a,transparent:true,opacity:.54,depthWrite:false,side:T.DoubleSide}));
  scene.add(arc);
  // Both actors can burrow in a mirror match. The two markers share unit geometry.
  const landingDisk=new T.CircleGeometry(1,64), landingRim=new T.RingGeometry(.915,1,64);
  function landingMarker(color,y){
    const marker=new T.Group();
    marker.rotation.x=-Math.PI/2;
    marker.visible=false;
    scene.add(marker);
    for(const geometry of [landingDisk,landingRim]){
      marker.add(new T.Mesh(geometry,new T.MeshBasicMaterial({
        color,transparent:true,opacity:geometry===landingDisk ? .28 : .95,depthWrite:false
      })));
    }
    return actor=>{
      const spot=actor.landing;
      marker.visible=!!spot&&actor.age<actor.stats.impact+.19&&world.phase==='playing';
      if(!marker.visible)return;
      marker.position.set(spot.x,y,spot.z);
      marker.scale.setScalar(spot.radius);
      const since=actor.strikes[actor.strike-1]?.time??0;
      const next=actor.strikes[actor.strike]?.time;
      marker.children[0].material.opacity=actor.hitDone ? .68 : .17+.22*(actor.age-since)/(next-since);
    };
  }
  const enemyLanding=landingMarker(0xffbd63,.034), playerLanding=landingMarker(0x81e9eb,.031);
  // Create the four inscriptions only when the Abbot first casts. Their
  // brightening follows the four groups of engraved letters on his halo.
  function inscription(){
    let tablets;
    return (actor,player)=>{
      const mark=actor.sentence;
      if(!mark&&!tablets)return;
      if(!tablets){
        tablets=['BE','STILL','OR','BOW'].map((word,i)=>{
          const canvas=document.createElement('canvas');
          canvas.width=256;canvas.height=160;
          const ctx=canvas.getContext('2d');
          ctx.fillStyle='#17191c';ctx.fillRect(0,0,256,160);
          ctx.strokeStyle=ctx.fillStyle=i===2?(player?'#91ecec':'#ffd067'):'#efe1bc';
          ctx.lineWidth=i===2?11:4;
          ctx.strokeRect(7,7,242,146);
          if(i===2){ctx.lineWidth=3;ctx.strokeRect(21,21,214,118);}
          ctx.font='bold '+(word==='STILL'?63:83)+'px Georgia, serif';
          ctx.textAlign='center';ctx.textBaseline='middle';
          ctx.fillText(word,128,85,222);
          const map=new T.CanvasTexture(canvas);map.colorSpace=T.SRGBColorSpace;
          const tile=new T.Mesh(new T.PlaneGeometry(.92,.88),new T.MeshBasicMaterial({
            map,transparent:true,depthWrite:false,toneMapped:false
          }));
          tile.rotation.x=-Math.PI/2;
          scene.add(tile);
          return tile;
        });
      }
      tablets.forEach((tile,i)=>{
        tile.visible=!!mark&&world.phase==='playing'&&actor.age<actor.stats.impact+.18;
        if(!tile.visible)return;
        tile.position.set(mark.x+i-2,player ? .054 : .058,mark.z);
        tile.material.opacity=mark.broken ? .36 : actor.age*24>=[6,12,19,26][i] ? 1 : i===2 ? .85 : .28;
      });
    };
  }
  const enemyWords=inscription(), playerWords=inscription();
  const saint=opponents['vesper-cant'];
  const lane=new T.Group();
  const stripe=(width,length,color,opacity,x,z)=>{
    const mesh=new T.Mesh(new T.PlaneGeometry(width,length),new T.MeshBasicMaterial({color,transparent:true,opacity,depthWrite:false}));
    mesh.rotation.x=-Math.PI/2;mesh.position.set(x,.035,z);lane.add(mesh);return mesh;
  };
  const fill=stripe(saint.halfWidth*2,saint.reach,0xffd17c,.30,0,saint.reach/2);
  for(const side of [-1,1])stripe(.045,saint.reach,0xffefac,.98,side*saint.halfWidth,saint.reach/2);
  scene.add(lane);
  // Render both attacks independently. Amber shows a threat, pale
  // lines bracket the open path. A player's own cast uses cool blue.
  function splitWarning(player){
    const group=new T.Group();scene.add(group);
    const strip=(color,opacity)=>{
      const m=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({color,transparent:true,opacity,depthWrite:false}));
      m.rotation.x=-Math.PI/2;group.add(m);return m;
    };
    const path=strip(0xfff7c6,.24);
    const bands=[-1,1].map(sign=>({sign,
      danger:strip(player?0x75b7fe:0xff963f,.38),edge:strip(0xffffe1,.95)}));
    return actor=>{
      const {splitOffset,halfWidth,reach,impact}=actor.stats;
      group.visible=!!splitOffset&&(!player||actor.style==='attack')&&actor.clip==='Attack'&&actor.age<impact+.19&&world.phase==='playing';
      if(!group.visible)return;
      group.position.set(actor.x,player ? .044 : .039,actor.z);group.rotation.y=actor.angle;
      const gap=splitOffset-halfWidth;
      path.position.z=reach/2;path.scale.set(2*gap,reach,1);
      for(const {sign,danger,edge} of bands){
        danger.position.set(sign*splitOffset,0,reach/2);danger.scale.set(2*halfWidth,reach,1);
        edge.position.set(sign*gap,.001,reach/2);edge.scale.set(.04,reach,1);
      }
    };
  }
  const splitPlayer=splitWarning(true),splitEnemy=splitWarning(false);
  function coneWarning(player){
    const plane=new T.PlaneGeometry(1,1);
    const dust=new T.Mesh(plane,new T.MeshBasicMaterial({
      color:player?0x75b7fe:0xffbc58,transparent:true,opacity:.36,depthWrite:false,side:T.DoubleSide
    }));
    scene.add(dust);
    let last;
    return actor=>{
      const {cone,reach,halfWidth,impact}=actor.stats;
      dust.visible=!!cone&&(!player||actor.style==='attack')&&actor.clip==='Attack'&&actor.age<impact+.19&&world.phase==='playing';
      if(!dust.visible)return;
      if(last!==actor.stats){
        // Two cross sections. Keep the narrow end at the hood.
        const p=plane.attributes.position;
        for(const i of [0,1]){
          const sign=i?1:-1;
          p.setXYZ(i,sign*cone.halfWidth,0,cone.start);
          p.setXYZ(i+2,sign*halfWidth,0,reach);
        }
        p.needsUpdate=true;
        plane.computeBoundingSphere();
        last=actor.stats;
      }
      dust.position.set(actor.x,player ? .044 : .039,actor.z);
      dust.rotation.y=actor.angle;
    };
  }
  const conePlayer=coneWarning(true),coneEnemy=coneWarning(false);
  const loader=new GLTFLoader();
  async function load(name,id,signal){
    const spec=fighters[name];
    let g;
    if(spec?.key){
      const response=await fetch(spec.url,{signal});
      if(!response.ok)throw Error('Model download failed ('+response.status+')');
      const bytes=await response.arrayBuffer();
      const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
      if(digest!==spec.sha256)throw Error('Wrong revision for '+name);
      signal.throwIfAborted();
      g=await loader.parseAsync(bytes,'');
    }else g=await loader.loadAsync('assets/'+name+'.glb');
    const root=new T.Group(),model=g.scene;
    const mixer=new T.AnimationMixer(model),actions={};
    for(const c of g.animations)actions[c.name]=mixer.clipAction(c);
    if(id==='player'){
      const extra=disciplines(name).length===3?humanArts(name,model,spec.yaw,g.animations):beastArts(name,model,g.animations);
      for(const c of extra)actions[c.name]=mixer.clipAction(c);
    }
    for(const n of ['Idle','Move','Attack','Hit','Victory','Yield',...(name==='bell-warden'?['Dodge']:[])]){
      if(!actions[n])throw Error('Missing '+n+' clip for '+name);
      if(spec?.frames&&Math.abs(actions[n].getClip().duration*24-spec.frames[n])>.001)
        throw Error('Unexpected duration for '+name+' '+n);
    }
    const box=new T.Box3().setFromObject(model),size=box.getSize(new T.Vector3()),center=box.getCenter(new T.Vector3());
    const scale=spec?.height?spec.height/size.y:name==='bell-warden'?2.25/size.y:name==='vesper-cant'?2.75/size.y:2.15/Math.max(size.x,size.z);
    // March exports include floor contact and may have invisible particle controls.
    // Keep the rig origin on the flagstones so authored hoof and foot travel survives.
    model.scale.multiplyScalar(scale);
    if(!spec?.key)model.position.set(-center.x*scale,-box.min.y*scale,-center.z*scale);
    root.add(model);
    model.traverse(n=>{if(n.isMesh){n.receiveShadow=false;n.frustumCulled=false;}});
    const marker=new T.Mesh(new T.RingGeometry(.49,.52,48),new T.MeshBasicMaterial({color:id==='player'?0xaacfc3:0xc58d68,side:T.DoubleSide}));
    marker.rotation.x=-Math.PI/2;marker.position.y=.018;root.add(marker);
    return {name,model,root,mixer,actions,previous:null,version:-1,actor:null};
  }
  function release(view){
    gear.detach(view.name,view.model);
    scene.remove(view.root);
    applyBeastVariant(view.model);
    view.mixer.stopAllAction();
    view.mixer.uncacheRoot(view.model);
    const resources=new Set();
    view.root.traverse(n=>{
      if(!n.isMesh)return;
      resources.add(n.geometry);
      if(n.skeleton)resources.add(n.skeleton);
      for(const m of [n.material].flat()){
        resources.add(m);
        for(const t of Object.values(m))if(t?.isTexture)resources.add(t);
      }
    });
    for(const r of resources){r.dispose();if(r.isTexture)r.image?.close?.();}
  }
  let witnesses=[];
  const loadWitnesses=procession(async(name,index)=>{
    const {scene:model}=await loader.loadAsync('assets/'+name+'.glb');
    const bounds=new T.Box3().setFromObject(model),scale=2.05/(bounds.max.y-bounds.min.y),center=bounds.getCenter(new T.Vector3());
    model.scale.multiplyScalar(scale);model.position.set((index?2.8:-2.8)-center.x*scale,-bounds.min.y*scale,-3.68-center.z*scale);
    scene.add(model);model.visible=false;return model;
  });
  const techniques={melee:'Crush',ranged:'Dart',magic:'Sigil'};
  function pose(view,a,dt){
    view.root.position.set(a.x,0,a.z);view.root.rotation.y=a.angle-(a.stats.yaw??0)*Math.PI/180;
    const style=a.clip==='Attack'?techniques[a.style]:null;
    const guard=a.guarding&&a.clip==='Idle';
    if(view.actor!==a||view.version!==a.version||view.guard!==guard){
      view.guard=guard;
      // Only the Warden has a dedicated dodge take. Compress a full
      // stride into the evasion window on the six-action rigs.
      const stride=a.clip==='Dodge'&&!view.actions.Dodge;
      const act=view.actions[guard?'Guard':style??(stride?'Move':a.clip)];
      if(view.previous!==act)view.previous?.fadeOut(.075);
      act.reset().setEffectiveTimeScale(stride?act.getClip().duration/.25:guard?.5:1);
      const once=a.clip!=='Idle'&&a.clip!=='Move';act.setLoop(once?T.LoopOnce:T.LoopRepeat,once?1:Infinity);act.clampWhenFinished=once;
      act.fadeIn(view.previous ? .075 : 0).play();view.previous=act;view.actor=a;view.version=a.version;}
    // The simulation advances through authored frames at each art's tempo.
    // Preserve real-time fades without advancing the attack twice.
    if(a.clip==='Attack'&&view.previous){
      view.previous.setEffectiveTimeScale(0);
      const {impact,attack}=a.stats;
      const fraction=a.age<impact?.5*a.age/impact:.5+.5*(a.age-impact)/Math.max(1/60,attack-impact);
      view.previous.time=style?Math.min(1,fraction):Math.min(a.age,view.previous.getClip().duration);
    }
    view.mixer.update(dt);
  }
  let aspect=1;new ResizeObserver(()=>{const {width,height}=stage.getBoundingClientRect();aspect=width/height;renderer.setSize(width,height,false);}).observe(stage);
  const views={player:null,enemy:null};
  let controller;
  async function mount(role,id,signal){
    if(views[role]?.name===id)return;
    if(views[role])release(views[role]);
    views[role]=null;
    // Each side owns its own skeleton, mixer, materials and equipment.
    const next=await load(id,role,signal);
    await gear.attach(next.model,id,fighters[id].sha256,signal,role);
    if(signal.aborted){release(next);return;}
    dressShadows(id,next.model);
    views[role]=next;
    scene.add(next.root);
  }
  selectFighter=async()=>{
    controller?.abort();
    controller=new AbortController();
    const {signal}=controller;
    const {opponent,playerId}=world;
    scenery.select(checkpoint);
    ready=false;reset.disabled=start.disabled=true;
    dialog('Hold the yard',world.enemy.stats.brief,'Loading fighters…');
    try{
      const [saints]=await Promise.all([loadWitnesses(opponent),
        mount('player',playerId,signal),mount('enemy',opponent,signal)]);
      if(signal.aborted)return;
      if(saints.length)witnesses=saints;
      const fighter=views.enemy;
      if(hasBeastVariants(world.playerId))applyBeastVariant(views.player.model,playerRegion.value,Number(playerTier.value));
      const stats=world.enemy.stats;
      if(hasBeastVariants(world.opponent))applyBeastVariant(fighter.model,region.value,Number(tier.value));
      const width=stats.halfWidth;
      lane.scale.set((width??saint.halfWidth)/saint.halfWidth,1,stats.reach/saint.reach);
      arc.geometry.dispose();
      const angle=stats.pool?Math.PI:Math.acos(.3);
      arc.geometry=new T.RingGeometry(.5,stats.reach,64,1,-angle,angle*2);
      arc.geometry.rotateZ(-Math.PI/2);arc.geometry.rotateX(-Math.PI/2);
      ready=true;start.disabled=reset.disabled=false;start.onclick=play;
      dialog('Hold the yard',stats.brief,'Enter the yard');
      // A courtyard station sent the player here for one panel: open it.
      const panel=params.get('panel');
      if(panel&&!openedPanel){
        openedPanel=true;
        (panel==='gear'?document.querySelector('#wardrobe button'):panel==='growth'?document.getElementById('growth'):null)?.click();
      }
    }catch(error){
      if(signal.aborted)return;
      controller.abort();
      console.error(error);
      dialog('Fighter unavailable','Could not load the matchup. Check your connection or choose another fighter.','Retry download');
      start.disabled=false;start.onclick=selectFighter;
    }
  };
  selectFighter();
  let last=performance.now(),acc=0;
  let outcomeTime=0,marks=0,awarded,preview=0;
  function frame(now){
    const elapsed=(now-last)/1000,dt=Math.min(.06,elapsed);last=now;
    // Leave the arena still under either modal. Slider input and the
    // wardrobe preview should not compete with two animated fighters.
    if(ready&&(gear.open||progression.open)){requestAnimationFrame(frame);return;}
    readPad();
    if(world.phase==='playing'){acc+=dt;while(acc>=1/60){journeys.tick(world,1/60);step(world,input(),1/60);for(const key in queued)queued[key]=false;acc-=1/60;}}
    else acc=0;
    whistle.update();
    const p=world.player,e=world.enemy,paused=world.phase==='paused';
    const holy=world.opponent==='vesper-cant';
    for(const witness of witnesses)witness.visible=holy;
    const ended=world.phase==='won'||world.phase==='lost';
    const animationStep=paused?0:ended?elapsed:dt;
    const {player:hero,enemy:fighter}=views;
    if(hero)pose(hero,p,animationStep);if(fighter)pose(fighter,e,animationStep);
    // Center the entire silhouette, including tails behind the opponent.
    const radius=e.stats.viewRadius??1.6;
    const body=p.stats.viewRadius??1.6;
    let left=Math.min(p.x-body,e.x-radius),right=Math.max(p.x+body,e.x+radius);
    // Fit the full inscription on narrow screens. Ease in before the
    // first word lights up and return to the duel after the tiles fade.
    for(const actor of [p,e]){
      const mark=actor.sentence;
      if(!mark)continue;
      const t=T.MathUtils.smoothstep(Math.min(actor.age,actor.stats.impact+.42-actor.age),0,.22);
      left+=t*Math.min(0,mark.x-2.65-left);
      right+=t*Math.max(0,mark.x+1.65-right);
    }
    const midX=(left+right)*.5,midZ=(p.z+e.z)*.5;
    const span=(right-left)*.5;
    // Keep the back of the ward in frame while preserving a close view of the duel.
    const focusZ=holy?Math.min(-.7,midZ):midZ;
    const eyeHeight=holy?.85:.63;
    // Reserve vertical space for high rolls through the entire duel.
    const overhead=Math.max(legacyProfiles[world.playerId]?.viewHeight??0,legacyProfiles[world.opponent]?.viewHeight??0);
    const half=Math.max(holy?3.35:2.7,overhead*.90, span/aspect,Math.abs(p.z-e.z)*.34+Math.max(1.9,.6*Math.max(radius,body)+.52));
    // Present the March silhouettes in three-quarter view on either side of
    // the briefing. Blend back to gameplay facing before the first attack.
    preview=world.phase==='ready'?1:Math.max(0,preview-4*animationStep);
    const weight=preview*preview*(3-2*preview);
    let lift=half*(aspect<1?.42:.22);
    if(e.stats.key||p.stats.key){
      const height=Math.max(overhead,p.stats.height??0,e.stats.height??0);
      const wide=e.stats.viewRadius||p.stats.viewRadius;
      lift=T.MathUtils.clamp(half-.88-.76*height,-half*.2,half*.24);
      // Leave room under the HUD for tall, crested models in portrait view.
      if(height>3&&aspect<1)lift=Math.min(lift,half*.13);
      if(wide&&aspect<1)lift=Math.min(lift,half*.16);
      if(hero&&fighter&&weight){
        const spread=wide?0:weight*T.MathUtils.clamp(half*aspect*.52-2.4,0,1.1);
        hero.root.position.x-=spread;
        fighter.root.position.x+=spread;
        if(p.stats.key)hero.root.rotation.y-=(p.stats.viewRadius&&aspect>=1?.41:.74)*weight;
        const turn=e.stats.viewRadius&&aspect>=1 ? .41 : .74;
        fighter.root.rotation.y+=turn*weight;
      }
    }
    camera.left=-half*aspect;camera.right=half*aspect;
    // The briefing lift fades after starting. Allow extra room above moving crests.
    const vertical=lift*weight-overhead*.20*(1-weight);
    camera.top=half-vertical;camera.bottom=-half-vertical;camera.updateProjectionMatrix();
    camera.position.set(midX,7.2,focusZ+8.9);camera.lookAt(midX,eyeHeight,focusZ);
    enemyWords(e,false);playerWords(p,true);
    splitPlayer(p);splitEnemy(e);
    conePlayer(p);coneEnemy(e);
    lane.visible=!e.stats.cone&&!e.stats.splitOffset&&!e.sentence?.broken&&!!e.stats.halfWidth&&e.clip==='Attack'&&e.age<e.stats.impact+.19&&world.phase==='playing';
    if(lane.visible){
      // Flash the lane that just connected or missed, then reveal the next one.
      const last=e.strikes[e.strike-1];
      const pulse=e.hitDone||(last&&e.age<last.time+.09);
      const strike=pulse?last:e.strikes[e.strike];
      const since=last?.time??0;
      lane.position.set(e.x,0,e.z);lane.rotation.y=e.angle;
      lane.translateX(strike.offset);
      fill.material.opacity=pulse?.42:.14+.15*(e.age-since)/(strike.time-since);
    }
    enemyLanding(e);playerLanding(p);
    arc.visible=!e.landing&&!e.stats.halfWidth&&e.clip==='Attack'&&!e.hitDone&&world.phase==='playing';
    arc.position.set(e.x,.025,e.z);arc.rotation.y=e.angle;
    scenery.update(animationStep);
    drawCombat(world);
    hud(p,e);
    const heard=e.stats.circle?.lockAt;
    const warning=(e.clip==='Attack'&&(e.strike>0||(heard&&e.age>=heard))?e.stats.response:null)
      ??e.stats.cue??(holy?'Last Absolution · leave the gold lane':'Claw winding up');
    const broken=e.sentence?.broken||p.sentence?.broken;
    const seal=world.sigils.some(mark=>mark.hostile&&!mark.signal);
    const signal=world.phase==='playing'&&world.sigils.find(mark=>mark.signal)?.signal;
    const call=signal==='record'?'Cyan · Leave the disc':signal==='command'?(world.dungeon==='borrowed-pulse'?'Pink · Hold centre until the ring fades':'Pink · Return to centre or clear the ring'):'';
    const cue=world.phase==='playing'?(broken?'Sentence broken · no damage':((e.stats.cone||e.stats.splitOffset)&&e.clip==='Attack'&&!e.hitDone)||lane.visible||arc.visible||e.landing&&!e.hitDone?warning:seal?'Leave the red seal':world.flash>0?world.message:''):'';
    const notice=call&&cue?call+'\n'+cue:call||cue;
    if(find('cue').textContent!==notice)find('cue').textContent=notice;
    if(world.phase==='won'&&awarded!==world){
      awarded=world;marks=progression.award(world.opponent,world);
      report=journeys.finish(world);
      advance=!!report&&!progression.custom;
      showArts();
    }
    outcomeTime=ended?outcomeTime+elapsed:0;
    const duration=Math.max(1.5,(p.stats.frames?.[p.clip]??0)/24,(e.stats.frames?.[e.clip]??0)/24);
    const phase=ended&&outcomeTime<duration?'playing':world.phase;
    progression.setPhase(phase);gear.setPhase(phase);
    if(ended)pause.hidden=true;
    if(ended&&outcomeTime>=duration&&shown!==world.phase){
      shown=world.phase;clearInput();
      const loss=holy?'The last light falls':e.stats.key?p.stats.name+' yields':'The hinge closes';
      const next=advance?(world.depth===checkpoint.dungeon.floors.length?'Begin another descent':'Continue to floor '+(world.depth+1)):'Fight again';
      dialog(world.phase==='won'?(world.dungeon?'Floor cleared':'The yard is yours'):loss,world.phase==='won'?e.stats.name+' yields.'+(marks?' You earned '+marks+' marks.':'')+' '+progression.summary+(report?' · '+report:''):e.stats.brief,next);
    }
    stage.dataset.player=world.playerId;stage.dataset.playerClip=p.clip;
    stage.dataset.playerMotion=hero?.previous?.getClip().name??'';
    stage.dataset.style=p.style??'';
    stage.dataset.marks=world.sigils.length;
    stage.dataset.shots=world.projectiles.length;
    stage.dataset.phase=world.phase;stage.dataset.warden=p.clip;stage.dataset.opponent=world.opponent;
    stage.dataset.enemy=e.clip;stage.dataset.knucklelatch=world.opponent==='knucklelatch'?e.clip:'';
    renderer.render(scene,camera);requestAnimationFrame(frame);
  }requestAnimationFrame(frame);
}
boot().catch(err=>{console.error(err);find('title').textContent='The yard could not open';find('brief').textContent='This fight needs WebGL and both model downloads. Reload to try again.';start.textContent='Reload';start.disabled=false;start.onclick=()=>location.reload();});

// The Places menu closes on Escape or a click outside it.
{
  const places=document.querySelector('.places');
  if(places){
    document.addEventListener('click',event=>{if(places.open&&!places.contains(event.target))places.open=false;});
    places.addEventListener('keydown',event=>{if(event.key==='Escape'&&places.open){places.open=false;places.querySelector('summary').focus();}});
  }
}
