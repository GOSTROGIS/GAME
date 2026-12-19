import { keepDrawing } from '../platform/shell.mjs';
import { storage, shell, character } from '../platform/boot.mjs';
import { createPlayPad, trackDevice } from '../platform/input.mjs';
import { createTouchControls } from '../platform/touch.mjs';
import { fightButtons, fightActions, fightInput } from '../world/fight-controls.mjs';
import * as T from 'three';
import { createAtmosphere } from '../world/atmosphere.mjs';
import { createFollowCamera } from '../world/camera.mjs';
import { createGovernor } from '../world/quality.mjs';
import { presetFor } from '../world/presets.mjs';
import { disposeTree } from '../world/dispose.mjs';
import { createRigs } from '../world/rigs.mjs';
import { combatView } from '../combat-view.mjs';
import { createFoeBars } from '../world/foe-bars.mjs';
import { createEscort } from '../world/escort.mjs';
import { activeFollowers, recruit, partyTools } from '../followers.mjs';
import { fighters } from '../encounter.mjs';
import { createParty, stepParty, room as roomSizes } from '../sim/party.mjs';
import { generateFloor, neighbours } from '../sim/floor.mjs';
import { populate, storyFloor, descentFor } from '../sim/spawns.mjs';
import { createRun, doors, move, clearRoom, rest, die, touchBloodstain, touchReach, gather, use, found } from '../sim/run.mjs';
import { createRng } from '../sim/rng.mjs';
import { regionForDescent } from '../sim/descent.mjs';
import { item, gradeNames, toolKinds, consumables } from '../sim/items.mjs';
import { dropsFor, clearSpoils } from '../sim/loot.mjs';
import { packSize, stashSize, stow, take } from '../sim/pack.mjs';
import { createStore, bank, move as moveSlot, ownedSet, grantKit, progressFor, stashOf, stashStack, beltOf } from '../save.mjs';
import { openNodes, openRoutes, clearNode, finishRoute } from '../sim/map.mjs';
import { allRoutes as storyRoutes, withStory } from '../quests/story.mjs';
import { report, loadRecord, routeDone } from '../quests/book.mjs';
import { readOutfit, protection } from '../armour.mjs';
import { awardVictory, readGrowth } from '../growth-store.mjs';
import { awardRun, wornRanks, wornArtifacts } from '../artifacts.mjs';
import { createPartyAuras } from '../world/auras.mjs';
import { arch, brazier, bloodstain, keyMesh, doorPoint, dropMesh, obstacle } from './props.mjs';
import { drawMinimap } from './minimap.mjs';
import { createMusic, fightPiece, regionPiece, heatOf, scenes } from '../music.mjs';
import { openProvisions, beltText } from './provisions.mjs';

// One generated floor, played room by room.
// ?region=Dunmire&tier=1&seed=1, or ?route=reed-tithe&floor=0&seed=1.
// quality=ultra|high|medium|low locks the render tier. shot=1 renders only
// when window.dungeon.frame(t) is called, for screenshots and tests.
const params=new URLSearchParams(location.search);
const shot=params.has('shot');
if(shot)document.body.classList.add('shot');
const seed=Number(params.get('seed')??1);
// How far down the descent this floor is. Each floor deeper builds its foes
// stronger, up to the foe cap.
// A new floor's seed, so a descent never repeats a floor.
const freshSeed=()=>1+Math.floor(Math.random()*2147483646);
const descent=Math.max(1,Math.floor(Number(params.get('descent')??1))||1);
// A story floor is set. With scale=1 its foes are rebuilt to the player's
// own rank: the mean of the six attributes the save has grown.
const storyDescent=()=>{
  if(params.get('scale')!=='1')return 1;
  const grown=Object.values(readGrowth(storage,character)??{}).filter(Number.isFinite);
  const mean=grown.length?grown.reduce((a,b)=>a+b,0)/6:0;
  return descentFor(10+Math.round(mean));
};
// The descent from the Sill Yard, or a floor opened with no region, crosses a
// new region every few floors. A floor entered from the March map stays in
// the region the map chose.
const descending=params.get('from')==='courtyard'||!params.has('region');
const floor=params.has('route')
  ?storyFloor(params.get('route'),Number(params.get('floor')??0),{descent:storyDescent()})
  :populate(generateFloor({seed,region:descending?regionForDescent(descent):params.get('region'),tier:Number(params.get('tier')??1)}),{descent});
// The save holds the stash, the pack carried in, the tool belt, the key
// slot and the gear the player owns. Without storage the run still plays,
// and nothing outlives the page.
// The save store from platform/boot.mjs: localStorage on the web, files on
// desktop, memory when the browser refuses storage.
const store=createStore(storage);
const save=store.load();
const music=createMusic({storage});
// The save's own character goes down, whoever it is.
const wearer=character;
const kitGiven=grantKit(save,wearer);
if(kitGiven)store.write(save);
// The glow, particles or shadow of what the character wears.
const auras=createPartyAuras([wearer,...activeFollowers(save).map(f=>f.id)].map(id=>({key:id,worn:wornArtifacts(save,id)})));
const run=createRun({floor,party:[wearer],pack:save.pack,belt:beltOf(save,wearer),keyItems:save.keyItems,partyBelt:partyTools(save)});
const seen=new Set([floor.start]);
const dungeonSlug=floor.story?'route:'+params.get('route'):'dungeon:'+floor.region+':'+floor.tier;
// Mastery's depth: the story floor, or how far down the descent this is.
const depth=floor.story?Number(params.get('floor')??0)+1:Math.min(999,descent);
// What lies on the floor of each room, waiting to be picked up.
const ground=new Map();
let clears=0,paused=false,fullWarned=0;
// The carried part of the pack, the belt and the key slot are saved as they
// change, so a closed tab never refunds a used tincture or loses a tool.
function persist(){
  save.pack=run.pack.map(s=>({id:s.id,n:s.n-(s.found??0)})).filter(s=>s.n>0);
  save.belts[wearer]={...run.belt};save.keyItems=[...run.keyItems];
  store.write(save);
}
const walkSpeed=3.4,doorReach=1.4,restReach=2.6;
// A floor entered from the March map reports back to it. A region floor at or
// above the node's tier clears the node. A story route moves floor by floor,
// and its last floor finishes the route and clears its home node.
const fromMap=params.get('from')==='map';
const fromCourtyard=params.get('from')==='courtyard';
const marchMap=fetch('../data/map.json').then(r=>r.ok?r.json():null).then(m=>m&&withStory(m)).catch(()=>null);
const storyIndex=Number(params.get('floor')??0);
const storyRoute=floor.story?storyRoutes.find(d=>d.id===floor.story.route):null;
const lastStoryFloor=storyRoute?storyIndex>=storyRoute.floors.length-1:false;
async function recordMarch(){
  const map=await marchMap;
  if(!map)return [];
  const progress=progressFor(save,wearer),opened=[];
  const clear=id=>{if(openNodes(map,progress).has(id))opened.push(...clearNode(map,progress,id));};
  if(!storyRoute){
    const node=map.nodes.find(n=>n.id===floor.region);
    if(node&&floor.tier>=node.tier)clear(node.id);
  }else if(lastStoryFloor){
    const home=map.nodes.find(n=>n.routes.includes(storyRoute.id));
    // A route walked before the map had opened it (by a typed address)
    // counts for nothing until it is reached the proper way.
    if(home&&openRoutes(map,progress,home.id,routeDone(loadRecord(storage,wearer),progress)).includes(storyRoute.id)){
      finishRoute(map,progress,storyRoute.id);
      clear(home.id);
    }
  }
  store.write(save);
  return opened;
}
const mapUrl=()=>'../hub/?'+new URLSearchParams({at:params.get('at')??floor.region,fighter:wearer}).toString();

const $=id=>document.getElementById(id);
$('title').textContent=floor.story?floor.story.name:floor.region;
$('subtitle').textContent=floor.story?floor.region+(floor.scaled?' · scaled to you':'')+' · '+floor.story.lore:'Tier '+['I','II','III','IV'][floor.tier-1]+' · depth '+descent.toLocaleString();

let renderer;
try{renderer=new T.WebGLRenderer({antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:shot});}
catch(error){
  const note=document.createElement('p');note.id='nogl';
  note.textContent=globalThis.hollowMarchHost?'The dungeon could not start its graphics. Update your graphics driver, then restart the game.':'The dungeon needs WebGL 2, which this browser did not provide. Try a current desktop browser with hardware acceleration on.';
  document.body.append(note);throw error;
}
$('stage').append(renderer.domElement);
const world=createAtmosphere(renderer);
const follow=createFollowCamera();
let governor=createGovernor({locked:params.get('quality')});
const dressing=new T.Group();world.scene.add(dressing);
const actorsRoot=new T.Group();world.scene.add(actorsRoot);
const flickers=[];
let layout=null,fight=null,views=new Map(),loading=null;
const explorer={x:0,z:0,angle:Math.PI/2,clip:'Idle',version:0,stats:{yaw:fighters[wearer].yaw??0}};

function resize(){
  const w=innerWidth,h=innerHeight;
  renderer.setSize(w,h,false);follow.resize(w,h);world.setSize(w,h);
}
const applyWorld=()=>world.apply(presetFor(floor.region),governor.tier,follow.camera,layout);

// Rigs come from world/rigs.mjs, shared with the courtyard.
const rigKit=createRigs({actorsRoot,onStandIn:()=>toast('A foe arrives in borrowed shape.')});
const {rig,view,viewOrStandIn,release,pose}=rigKit;
// Darts, sigils and the guard ward, so each art shows what it is.
const foeBars=createFoeBars();
const drawCombat=combatView(world.scene);
// The followers in the save's three slots come down too, and fight beside
// the player. They load once and walk from room to room.
const escort=createEscort({rigs:rigKit,actorsRoot,list:activeFollowers(save)});
const followerGrowth=id=>readGrowth(storage,id);
const followerGear=id=>protection(readOutfit(id,'player',ownedSet(save)),id);
// A beaten fighter's one in a hundred chance to join. Tests swap the roll.
let recruitRoll=()=>Math.random();

function toast(text){
  const t=$('toast');t.textContent=text;t.classList.add('on');
  clearTimeout(toast.timer);toast.timer=setTimeout(()=>t.classList.remove('on'),2600);
}
// The first floor of a new region on the descent says so.
if(!floor.story&&descending&&descent>1&&regionForDescent(descent-1)!==floor.region)
  setTimeout(()=>toast('The descent opens into '+floor.region+'.'),600);
// Fetch the rigs of the rooms next door while this one is played, so the
// next door opens on a fight instead of a wait. One at a time.
async function prefetch(){
  for(const d of doors(run)){
    if(run.cleared.includes(d.to))continue;
    for(const f of floor.rooms[d.to].foes??[])try{await rig(f.fighterId);}catch{}
  }
}

function hud(){
  $('keys').replaceChildren(...run.keys.map(k=>{const s=document.createElement('span');s.textContent=k;s.dataset.colour=k.split(' ')[0];return s;}));
  const me=fight?.actors.find(a=>a.side==='party');
  $('health').style.width=(me?Math.max(0,me.hp/me.stats.hp):run.vitals[0].hp)*100+'%';
  // The player's health as a number too, so gains from ranks and gear show.
  $('hpnum').textContent=me?Math.max(0,Math.round(me.hp)).toLocaleString()+' / '+me.stats.hp.toLocaleString():'';
  // One thin bar per follower, under the player's.
  const rows=escort.walkers.map(w=>{
    const a=fight?.actors.find(x=>x.id===w.key),row=document.createElement('div');row.className='follower';
    const name=document.createElement('span');name.textContent=w.name;
    const bar=document.createElement('i');bar.style.width=(a?Math.max(0,a.hp/a.stats.hp):1)*100+'%';
    if(a?.downed)row.classList.add('down');
    row.append(name,bar);return row;
  });
  $('party').replaceChildren(...rows);
  const here=floor.rooms[run.room];
  $('room').textContent=loading?'The room stirs':run.phase==='complete'?'Floor cleared':here.kind==='boss'?'The guardian':here.rest&&!fight?(document.querySelector('.touch-ui.shown')?'Rest point · walk to the brazier and tap Rest':device.device==='gamepad'?'Rest point · press A at the brazier':'Rest point · press E at the brazier'):fight?'Hostiles':'Clear';
  drawMinimap($('map'),run,seen);
}
// The pack strip and the belt change only on pickups, use and death.
function packHud(){
  const slots=[];
  for(let i=0;i<packSize;i++){
    const s=run.pack[i],el=document.createElement('span');
    el.className='slot'+(s?'':' empty');
    if(s){
      const it=item(s.id);el.dataset.rarity=it.rarity;el.title=it.name;
      el.textContent=it.kind==='consumable'?it.name.split(' ').pop():it.kind==='armour'?'Armour':'Gear';
      if(s.n>1){const n=document.createElement('b');n.textContent=s.n;el.append(n);}
      if(s.found)el.classList.add('found');
    }
    slots.push(el);
  }
  $('pack').replaceChildren(...slots);
  $('belt').textContent='Belt: '+beltText(run.belt)+(run.keyItems.length?' · Key slot: '+run.keyItems.map(id=>item(id).name).join(', '):'');
}
function placeDrop(g){
  const m=dropMesh(item(g.id).rarity,g.x*3+g.z);
  m.position.set(g.x,0,g.z);g.mesh=m;
  dressing.add(m);flickers.push(m);
}
// Foes and room spoils fall where they stood, inside the room.
function drop(id,x,z){
  const here=floor.rooms[run.room],half=roomSizes[here.size];
  const g={id,x:Math.max(-half.x+.6,Math.min(half.x-.6,x)),z:Math.max(-half.z+.6,Math.min(half.z-.6,z))};
  if(!ground.has(here.id))ground.set(here.id,[]);
  ground.get(here.id).push(g);
  placeDrop(g);
  return g;
}
function pickUp(){
  const list=ground.get(run.room);
  if(!list?.length)return;
  for(const g of [...list]){
    if(Math.hypot(g.x-explorer.x,g.z-explorer.z)>touchReach)continue;
    const it=item(g.id),where=gather(run,g.id);
    if(where==='full'){
      if(performance.now()-fullWarned>4000){toast('Your pack is full. '+it.name+' stays where it lies.');fullWarned=performance.now();}
      continue;
    }
    list.splice(list.indexOf(g),1);
    dressing.remove(g.mesh);flickers.splice(flickers.indexOf(g.mesh),1);disposeTree(g.mesh);
    toast(where==='belt'?'On your belt: '+it.name:where==='key'?'In the key slot: '+it.name:'Taken: '+it.name);
    if(where==='belt'||where==='key')persist();
    packHud();
  }
}

// Build the current room: region world at its size, doors, rest brazier,
// bloodstain, and the fight if its foes are awake.
async function enterRoom(fromRoom){
  const here=floor.rooms[run.room],half=roomSizes[here.size];
  seen.add(here.id);
  const exits=doors(run).map(d=>({...d,point:doorPoint(here,floor.rooms[d.to],half)}));
  layout={half,openings:exits.map(d=>({x:d.point.x,z:d.point.z}))};
  applyWorld();
  for(const c of dressing.children)disposeTree(c);
  dressing.clear();flickers.length=0;
  for(const d of exits){
    dressing.add(arch(d.point,d.lock,d.unlocked));
    if(d.obstacle)dressing.add(obstacle(d.point,d.obstacle.kind,d.cleared));
  }
  for(const g of ground.get(here.id)??[])placeDrop(g);
  if(here.rest){const b=brazier();b.position.set(-half.x+2.4,0,-half.z+2);dressing.add(b);flickers.push(b);}
  if(run.bloodstain?.room===here.id){const s=bloodstain();s.position.set(run.bloodstain.x,0,run.bloodstain.z);dressing.add(s);flickers.push(s);}
  const entry=exits.find(d=>d.to===fromRoom)?.point;
  explorer.x=entry?entry.x-entry.dx*1.8:0;explorer.z=entry?entry.z-entry.dz*1.8:0;
  explorer.angle=entry?Math.atan2(-entry.dx,-entry.dz):Math.PI/2;
  for(const v of views.values())release(v);
  views=new Map();fight=null;
  const awake=run.phase==='fighting';
  // The music changes as the room is entered. The guardian brings its own
  // piece; other rooms fight to the region's.
  (awake?fightPiece(here.kind==='boss'?here.foes[0]?.fighterId:null,floor.region):regionPiece(floor.region)).then(p=>music.play(p));
  const job=(async()=>{
    // The Warden stands in the room at once. Foes join as their rigs arrive,
    // and the fight waits for them.
    const warden=await viewOrStandIn(wearer,{arts:true});
    views.set('warden',warden);actorsRoot.add(warden.root);
    await escort.load();
    escort.place(explorer,half);
    if(awake){
      const gear=protection(readOutfit(wearer,'player',ownedSet(save)),wearer);
      fight=createParty({party:[{id:'warden',fighterId:wearer,control:'player',gear,growth:readGrowth(storage,wearer),artifacts:wornRanks(save,wearer)},...escort.specs({growthOf:followerGrowth,gearOf:followerGear,artifactsOf:id=>wornRanks(save,id)})],
        foes:here.foes.map((f,i)=>({id:'foe'+i,fighterId:f.fighterId,tier:f.tier,build:f.build,epithet:f.epithet})),size:here.size});
      const me=fight.actors[0];me.x=explorer.x;me.z=explorer.z;me.angle=explorer.angle;
      escort.enter(fight);
      const foes=fight.actors.filter(a=>a.side==='foes');
      const built=await Promise.all(foes.map(a=>viewOrStandIn(a.fighterId)));
      foes.forEach((a,i)=>{views.set(a.id,built[i]);actorsRoot.add(built[i].root);});
      fight.phase='playing';
    }
    prefetch();
  })();
  loading=job;
  follow.reveal();
  hud();
  await job;
  if(loading===job){loading=null;hud();}
}

const keys=new Set();
addEventListener('keydown',e=>{
  if(paused)return;
  keys.add(e.code);
  // Interacting and drinking happen once per press. A held key repeats, and
  // would otherwise drink one tincture after another.
  if(e.repeat)return;
  if(e.code==='KeyE')interact();
  const quick={Digit1:'tincture',Digit2:'salts',Digit3:'clarity'}[e.code];
  if(quick)drink(quick);
});
// A key released while the window is in the background never sends keyup.
addEventListener('blur',()=>keys.clear());
// A consumable mends the Warden in a fight. Outside one there is nothing to mend.
// A follower low on health drinks a tincture from its own slot's pack, at
// most one every four seconds. What it drinks is gone from the slot.
function followersDrink(){
  for(const w of escort.walkers){
    const a=fight.actors.find(x=>x.id===w.key),slot=save.followers?.slots[w.slot];
    if(!a||a.downed||!slot||a.hp>a.stats.hp*.35||(a.drankAt??-9)>fight.clock-4)continue;
    if(!take(slot.pack,'tincture'))continue;
    a.hp=Math.min(a.stats.hp,a.hp+a.stats.hp*item('tincture').restore.hp);
    a.drankAt=fight.clock;
    store.write(save);
    toast(w.name+' drinks a wound tincture.');
  }
  fight.clock=(fight.clock??0)+simStep;
}
function drink(id){
  const me=fight?.actors.find(a=>a.side==='party');
  const name=consumables.find(c=>c.id===id).name;
  if(!me||me.downed||fight.phase!=='playing'){toast('Keep the '+name.toLowerCase()+' for a fight.');return false;}
  const restore=use(run,id);
  if(!restore){toast('No '+name.toLowerCase()+' in the pack.');return false;}
  if(restore.hp)me.hp=Math.min(me.stats.hp,me.hp+me.stats.hp*restore.hp);
  if(restore.stamina)me.stamina=Math.min(me.stats.stamina,me.stamina+me.stats.stamina*restore.stamina);
  if(restore.focus)me.focus=Math.min(me.maxFocus,me.focus+me.maxFocus*restore.focus);
  persist();packHud();
  return true;
}
addEventListener('keyup',e=>keys.delete(e.code));
// A gamepad joins the keyboard: read once per frame in simulate().
const playPad=createPlayPad(),device=trackDevice(playPad);
let pad={x:0,z:0,held:new Set(),pressed:new Set(),connected:false};
// Phones and tablets: a thumb stick and buttons, read with the pad each frame.
const touch=createTouchControls({buttons:[
  {action:'tincture',label:'Tinct',size:'small'},{action:'salts',label:'Salts',size:'small'},{action:'clarity',label:'Clar',size:'small'},
  ...fightButtons,
  {action:'interact',label:'Rest'},
]});
let tap={x:0,z:0,held:new Set(),pressed:new Set()};
function nearRest(){
  const here=floor.rooms[run.room],half=roomSizes[here.size];
  return Boolean(!fight&&here.rest&&run.phase==='exploring'&&Math.hypot(explorer.x-(-half.x+2.4),explorer.z-(-half.z+2))<=restReach);
}
function touchButtons(){
  for(const a of [...fightActions,'tincture','salts','clarity'])touch.showButton(a,Boolean(fight));
  touch.showButton('interact',nearRest());
}
function steer(){
  if(paused)return {x:0,z:0,...fightInput(keys,pad,tap,false)};
  let x=(keys.has('KeyD')||keys.has('ArrowRight')?1:0)-(keys.has('KeyA')||keys.has('ArrowLeft')?1:0);
  let z=(keys.has('KeyS')||keys.has('ArrowDown')?1:0)-(keys.has('KeyW')||keys.has('ArrowUp')?1:0);
  // The stick moves. The d-pad moves too while exploring, and drinks in a fight.
  if(!x&&!z){x=pad.x;z=pad.z;}
  if(!x&&!z){x=tap.x;z=tap.z;}
  if(!x&&!z&&!fight){x=(pad.held.has('right')?1:0)-(pad.held.has('left')?1:0);z=(pad.held.has('down')?1:0)-(pad.held.has('up')?1:0);}
  return {x,z,...fightInput(keys,pad,tap,Boolean(fight))};
}
// One-shot pad actions: A interacts outside a fight, the d-pad drinks inside
// one, and in an open panel A presses the focused button and B leaves it.
function padActions(){
  const open=document.querySelector('dialog[open]');
  if(open){
    if(pad.pressed.has('attack'))document.activeElement?.closest('dialog')===open&&document.activeElement.click();
    if(pad.pressed.has('dodge'))open.dispatchEvent(new Event('cancel',{cancelable:true}));
    return;
  }
  if(paused)return;
  if(!fight&&pad.pressed.has('attack'))interact();
  if(tap.pressed.has('interact'))interact();
  for(const id of ['tincture','salts','clarity'])if(tap.pressed.has(id))drink(id);
  if(fight){
    const quick={left:'tincture',up:'salts',right:'clarity'};
    for(const [dir,id] of Object.entries(quick))if(pad.pressed.has(dir))drink(id);
  }
}
function interact(){
  const here=floor.rooms[run.room],half=roomSizes[here.size];
  if(fight||!here.rest||run.phase!=='exploring')return;
  if(Math.hypot(explorer.x-(-half.x+2.4),explorer.z-(-half.z+2))>restReach)return;
  rest(run);toast('You rest. The rooms behind you stir again.');hud();
}

// What the quest book finished, as one line for a toast or a note.
function questNote(done){
  const side=done.filter(d=>d.quest.kind==='side');
  if(!side.length)return '';
  return ' Quest done: '+side.map(d=>d.quest.title+(d.paid.length?' ('+d.paid.join(', ')+')':'')).join('; ')+'.';
}
function finishFight(){
  if(fight.phase==='won'){
    const here=floor.rooms[run.room];
    const me=fight.actors[0];explorer.x=me.x;explorer.z=me.z;explorer.angle=me.angle;
    const won=fight,foes=won.actors.filter(a=>a.side==='foes');
    const rng=createRng(`spoils:${seed}:${floor.region}:${floor.tier}:${here.id}:${clears++}`);
    // Experience for every foe, on the same rules as a duel.
    let marks=0,summary='';
    const questsDone=[];
    for(const f of foes){
      const r=awardVictory(storage,wearer,f.fighterId,{enemy:f.stats,usage:won.usage,region:floor.region,dungeon:dungeonSlug,depth});
      marks+=r.gain;if(r.summary)summary=r.summary;
      questsDone.push(...report(storage,wearer,{type:'win',opponent:f.fighterId,group:f.stats.group,region:floor.region,
        earned:!/^Practice/.test(r.summary??'')},{save,store}));
      // Each follower grows on its own, on the same rules.
      for(const w of escort.walkers)awardVictory(storage,w.id,f.fighterId,{enemy:f.stats,usage:won.usage,region:floor.region,dungeon:dungeonSlug,depth});
    }
    escort.leave(won);
    // Every beaten fighter has a one in a hundred chance to join for good.
    const joined=foes.filter(f=>recruit(save,f.fighterId,{roll:recruitRoll(),playerId:wearer,known:id=>Object.hasOwn(fighters,id)})).map(f=>fighters[f.fighterId].name);
    for(const f of foes)if(joined.includes(fighters[f.fighterId].name))questsDone.push(...report(storage,wearer,{type:'recruit',id:f.fighterId},{save,store}));
    if(joined.length){store.write(save);setTimeout(()=>toast(joined.join(' and ')+(joined.length>1?' join':' joins')+' you. Choose who follows at the muster board in the Sill Yard.'),2700);}
    for(const f of foes)for(const id of dropsFor(rng.split('foe:'+f.id),{tier:floor.tier,foeId:f.fighterId,group:f.stats.group,wearer,belt:run.belt}))
      drop(id,f.x,f.z);
    const side=neighbours(floor,here.id).length===1&&floor.links.some(l=>l.obstacle&&(l.a===here.id||l.b===here.id));
    clearSpoils(rng.split('room'),{tier:floor.tier,belt:run.belt,wearer,sideRoom:side}).forEach((id,i)=>drop(id,(i-.5)*1.2,-1));
    // The guardian's room ends the floor, so its spoils go straight into the
    // pack, and whatever does not fit goes to the stash.
    let overflow=0;
    if(here.kind==='boss')for(const g of [...(ground.get(here.id)??[])]){
      if(gather(run,g.id)==='full'){
        if(stow({slots:stashOf(save,wearer),belt:run.belt,keyItems:save.keyItems,limit:stashSize,stack:stashStack},g.id)==='full')continue;
        overflow++;
      }
      ground.get(here.id).splice(ground.get(here.id).indexOf(g),1);
      dressing.remove(g.mesh);flickers.splice(flickers.indexOf(g.mesh),1);disposeTree(g.mesh);
    }
    const before=found(run);
    clearRoom(run);fight=null;
    if(run.phase!=='complete')regionPiece(floor.region).then(p=>{if(!fight)music.play(p);});
    if(here.key){const k=keyMesh(here.key);k.position.x=explorer.x+1;k.position.z=explorer.z;dressing.add(k);flickers.push(k);toast('Taken: the '+here.key.colour+' '+here.key.shape+' key');}
    else if(marks)toast('+'+marks+' marks'+(summary?' · '+summary:''));
    if(run.phase==='complete'){
      toast('The guardian falls. The floor is yours.');
      music.sting(storyRoute&&lastStoryFloor?scenes.routeDone:scenes.floorDone);
      bank(save,run,wearer);
      // Every finished floor gives an artifact, chosen by the floor and its seed.
      const runKey=floor.story?`story:${floor.story.route}:${storyIndex}:${floor.descent}`:`descent:${seed}:${floor.region}:${floor.tier}:${descent}`;
      const found=shot?null:awardRun(save,wearer,runKey,{region:floor.region,guaranteed:Boolean(storyRoute&&lastStoryFloor)});
      store.write(save);
      // The quest book hears of the floor, and of the route if this was its last.
      questsDone.push(...report(storage,wearer,{type:'floor',route:floor.story?.route,floor:floor.story?storyIndex:undefined,
        story:Boolean(floor.story),region:floor.region,depth:floor.story?0:descent,artifact:Boolean(found?.isNew),
        followers:escort.walkers.map(w=>w.id)},{save,store}));
      if(storyRoute&&lastStoryFloor)questsDone.push(...report(storage,wearer,{type:'route',route:storyRoute.id},{save,store}));
      const recorded=recordMarch();
      setTimeout(async()=>{
        const opened=await recorded;
        const note='What you found is yours now. Gear you found can be worn in the Sill Yard.'
          +(overflow?' The pack was full, so '+overflow+' went to the stash.':'')
          +(opened.length?' The way opens to '+opened.join(', ')+'.':'')
          +(found?' Artifact: '+found.artifact.name+', '+found.artifact.rarity+(found.isNew?'.':' (already yours).')+' '+found.artifact.description:'')
          +questNote(questsDone)
          +(storyRoute?.choice&&lastStoryFloor?' A choice waits for you in the quest book in the Sill Yard.':'');
        const next=storyRoute&&!lastStoryFloor;
        // Below every cleared floor is a deeper one, built afresh. Going back
        // up is the other way out.
        const label=next?'Down to the next floor':'Descend to depth '+(descent+1).toLocaleString();
        const back=next?null:fromMap?{label:'Back to the map',onClick:()=>{location.href=mapUrl();}}
          :fromCourtyard?{label:'Back up to the Sill Yard',onClick:()=>{location.href='../courtyard/';}}:null;
        provisions('Floor cleared',note,before,label,()=>{
          if(next)location.search=new URLSearchParams({...Object.fromEntries(params),floor:String(storyIndex+1),seed:String(seed+1)}).toString();
          else location.search=new URLSearchParams({...Object.fromEntries(params),seed:String(freshSeed()),descent:String(descent+1)}).toString();
        },back);
      },1800);
    }
    if(questsDone.length&&run.phase!=='complete')setTimeout(()=>toast(questNote(questsDone).trim()),3600);
    hud();packHud();
  }else if(fight.phase==='lost'){
    const me=fight.actors[0];
    die(run,{x:me.x,z:me.z});
    persist();packHud();
    toast(run.bloodstain?'You fall. What you found stays where you fell.':'You fall.');
    music.sting(scenes.fallen);
    enterRoom(null);
  }
}

function explore(input,dt){
  const here=floor.rooms[run.room],half=roomSizes[here.size];
  const len=Math.hypot(input.x,input.z);
  explorer.clip=len?'Move':'Idle';
  if(len){
    explorer.x=Math.max(-half.x,Math.min(half.x,explorer.x+input.x/len*walkSpeed*dt));
    explorer.z=Math.max(-half.z,Math.min(half.z,explorer.z+input.z/len*walkSpeed*dt));
    explorer.angle=Math.atan2(input.x,input.z);
  }
  if(run.bloodstain&&touchBloodstain(run,explorer)){
    toast(run.bloodstain?'Your pack is full. Some of it stays on the stain.':'You take back what you left.');
    if(!run.bloodstain)removeStain();
    packHud();
  }
  pickUp();
  if(!len||run.phase!=='exploring')return;
  for(const d of doors(run)){
    const p=doorPoint(here,floor.rooms[d.to],half);
    if(Math.hypot(explorer.x-p.x,explorer.z-p.z)>doorReach)continue;
    if(input.x*p.dx+input.z*p.dz<=0)continue;
    if(!d.unlocked){toast('Locked. It wants the '+d.lock.colour+' '+d.lock.shape+' key.');continue;}
    if(!d.cleared){
      const tool=toolKinds.find(t=>t.kind===d.obstacle.kind);
      toast('A '+tool.opens+'. It needs a '+gradeNames[d.obstacle.grade-1]+' '+tool.name+' or better.');
      continue;
    }
    const from=run.room;move(run,d.to);enterRoom(from);return;
  }
}
// The stain is taken: lift it off the floor and out of the flicker list.
function removeStain(){
  for(const c of dressing.children.filter(c=>c.userData.isStain)){
    dressing.remove(c);
    flickers.splice(flickers.indexOf(c),1);
  }
  hud();
}

// The fight simulation runs in fixed 1/60 s steps, as it was designed and
// tested, whatever the display rate. A slow frame runs several steps, up to
// a cap, so a stall slows the game down instead of jumping it ahead.
const simStep=1/60,maxSteps=6;
let simDebt=0;
function simulate(dt){
  pad=playPad.read();device.update(pad);tap=touch.read();
  if(document.querySelector('dialog[open]')){touch.reset();tap={x:0,z:0,held:new Set(),pressed:new Set()};}
  padActions();touchButtons();
  const input=steer();
  if(loading){simDebt=0;return;}
  simDebt=Math.min(simDebt+dt,simStep*maxSteps);
  while(simDebt>=simStep){
    simDebt-=simStep;
    if(fight){
      stepParty(fight,{warden:input,...escort.inputs(fight)},simStep);
      followersDrink();
      if(fight.phase!=='playing'){finishFight();simDebt=0;break;}
    }else{explore(input,simStep);escort.step(explorer,simStep,roomSizes[floor.rooms[run.room].size]);}
    // A door or a death started loading the next room: stop stepping this one.
    if(loading){simDebt=0;break;}
  }
}
function frame(t,dt){
  simulate(dt);
  const points=[];
  for(const [id,v] of views){
    const a=fight?fight.actors.find(x=>x.id===id):id==='warden'?explorer:null;
    if(!a)continue;
    pose(v,a,dt);
    if(!a.downed)points.push(a);
  }
  if(!points.length)points.push(explorer);
  escort.pose(fight,dt);
  auras.update(performance.now()/1000,Object.fromEntries([[wearer,views.get('warden')?.root],...escort.walkers.map(w=>[w.id,w.view?.root??null])]));
  if(fight){const mine=fight.actors[0],foe=fight.actors.find(a=>a.side==='foes'&&!a.downed)??fight.actors.find(a=>a.side==='foes');
    drawCombat({player:mine,enemy:foe,phase:fight.phase,projectiles:fight.projectiles,sigils:fight.sigils});}
  else drawCombat({player:explorer,enemy:explorer,phase:'ready',projectiles:[],sigils:[]});
  follow.update(points,dt);
  const me=points[0];
  world.update(t,dt,{x:me.x,z:me.z},follow.camera,me);
  for(const f of flickers)f.userData.flicker(t);
  world.render(t,follow.camera);
  foeBars.update(fight,follow.camera,id=>views.get(id)?.root);
  if(fight)hud();
  // The music follows the fight, a few times a second.
  if((musicClock+=dt)>.4){musicClock=0;music.heat(heatOf(fight,{boss:floor.rooms[run.room]?.kind==='boss'}));}
}
let musicClock=0;

function provisions(title,note,foundList,doneLabel,onDone,extra=null){
  paused=true;keys.clear();
  openProvisions($('provisions'),{save,stash:stashOf(save,wearer),belt:beltOf(save,wearer),title,note,found:foundList,doneLabel,extra,
    onMove(from,to,i){if(moveSlot(save,from,to,i,wearer)){store.write(save);}else toast('No room there.');},
    onDone(){paused=false;onDone?.();}});
}

resize();addEventListener('resize',resize);
const firstRoom=enterRoom(null);
packHud();
// Before the first step: choose what to carry. The run takes the pack as it
// leaves the panel. Screenshots and tests skip it.
if(!shot&&params.get('provision')!=='0')provisions(floor.story?floor.story.name:floor.region,
  (kitGiven?'A starting kit waits in your pack: three wound tinctures, and a tin lantern on your belt. ':'')+
  'Twelve slots go down with you. Tools ride on the belt and never take a slot.',[],'Descend',()=>{
    run.pack.splice(0,run.pack.length,...save.pack.map(({id,n})=>({id,n})));
    packHud();
  });

window.dungeon={recordMarch,saves:storage,music,
  ready:false,run,floor,seen,
  get fight(){return fight;},escort,
  // Tests: the roll that decides whether a beaten fighter joins.
  set recruitRoll(f){recruitRoll=f;},
  explorer,ground,save,store,drop,drink,persist,provisions,
  frame(t,{settle=1}={}){world.settle(settle);frame(t,1/60);return true;},
  // Step into a room as if through its door, for tests and screenshots.
  async goto(id){
    const from=run.room;
    if(run.phase==='fighting')run.phase='exploring';
    run.room=id;
    run.phase=run.cleared.includes(id)?'exploring':'fighting';
    await enterRoom(from);return run.room;
  },
  // Defeat every foe in the room.
  clear(){
    if(!fight)return false;
    for(const a of fight.actors)if(a.side==='foes'){a.downed=true;a.hp=0;}
    fight.phase='won';finishFight();return true;
  },
  setQuality(name){governor=createGovernor({locked:name});applyWorld();},
  // GPU memory in use, to catch leaks between rooms.
  get memory(){return {...renderer.info.memory,programs:renderer.info.programs?.length??0};},
  world
};
// The room draws while the Warden's rig loads, instead of a black page.
// A hidden tab stops the loop and the clock, so nothing piles up meanwhile.
if(!shot){
  let last=0,prev=performance.now(),handle=0;
  const loop=now=>{
    const dt=Math.min(.1,Math.max(0,(now-prev)/1000));prev=now;last+=dt;
    // Rig parsing stalls the page while a room loads. Those frames say
    // nothing about render cost, so the quality governor skips them.
    if(!loading){const before=governor.tier,tier=governor.sample(dt*1000,last);if(tier!==before)applyWorld();}
    frame(last,dt);handle=requestAnimationFrame(loop);
  };
  handle=requestAnimationFrame(loop);
  const context=keepDrawing(renderer.domElement,{
    stop(){cancelAnimationFrame(handle);},
    start(){prev=performance.now();handle=requestAnimationFrame(loop);},
    lower(){governor.lower();applyWorld();}
  });
  document.addEventListener('visibilitychange',()=>{
    cancelAnimationFrame(handle);
    if(!document.hidden&&!context.lost){prev=performance.now();handle=requestAnimationFrame(loop);}
  });
}
await firstRoom;
window.dungeon.ready=true;
