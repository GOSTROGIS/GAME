import { keepDrawing } from '../platform/shell.mjs';
import { storage, shell, slotId, character } from '../platform/boot.mjs';
import { createPlayPad, trackDevice } from '../platform/input.mjs';
import { createTouchControls } from '../platform/touch.mjs';
import * as T from 'three';
import { createAtmosphere } from '../world/atmosphere.mjs';
import { createFollowCamera } from '../world/camera.mjs';
import { createGovernor } from '../world/quality.mjs';
import { presetFor } from '../world/presets.mjs';
import { combatView } from '../combat-view.mjs';
import { createFoeBars } from '../world/foe-bars.mjs';
import { createRigs } from '../world/rigs.mjs';
import { createEscort } from '../world/escort.mjs';
import { activeFollowers } from '../followers.mjs';
import { createMuster } from './muster.mjs';
import { fighters, opponents } from '../encounter.mjs';
import { buildRoster, paintPortrait, groupName } from '../roster.mjs';
import { room as roomSizes, createParty, stepParty } from '../sim/party.mjs';
import { fightButtons, fightActions, fightInput } from '../world/fight-controls.mjs';
import { readOutfit, protection } from '../armour.mjs';
import { awardVictory, readGrowth } from '../growth-store.mjs';
import { report } from '../quests/book.mjs';
import { courtyard, stationAt } from '../sim/courtyard.mjs';
import { createStore, move as moveSlot, stashOf, beltOf, grantKit } from '../save.mjs';
import { arch, brazier } from '../dungeon/props.mjs';
import { openProvisions } from '../dungeon/provisions.mjs';
import { chest, duelRing, armourStand, lectern, stairDown, musterBoard, reliquary as reliquaryCabinet, stall, questBook } from './props.mjs';
import { createShop } from './shop.mjs';
import { createReliquary } from './reliquary.mjs';
import { wornRanks, wornArtifacts } from '../artifacts.mjs';
import { createPartyAuras } from '../world/auras.mjs';
import { createWardrobe } from '../gear-ui.mjs';
import { createGrowth } from '../growth.mjs';
import { battleStats } from '../stats.mjs';
import { ownedSet } from '../save.mjs';
import { createMusic, fightPiece, heatOf, scenes } from '../music.mjs';

// The Sill Yard courtyard: the hub the game opens into. The character of the
// save being played walks one room in the region's own weather and light, and
// each station opens what it stands for. ?quality= locks the render tier,
// shot=1 renders only when window.courtyard.frame(t) is called.
const params=new URLSearchParams(location.search);
const shot=params.has('shot');
const $=id=>document.getElementById(id);
// The save's own character, always. A link cannot swap it.
const wearer=character;
const half=roomSizes[courtyard.size];
$('subtitle').textContent=fighters[wearer].name+' · Hearthmere';

let renderer;
try{renderer=new T.WebGLRenderer({antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:shot});}
catch(error){
  const note=document.createElement('p');note.id='nogl';
  note.textContent=globalThis.hollowMarchHost?'The Sill Yard could not start its graphics. Update your graphics driver, then restart the game.':'The Sill Yard needs WebGL 2, which this browser did not provide. Try a current browser with hardware acceleration on.';
  document.body.append(note);throw error;
}
$('stage').append(renderer.domElement);
const world=createAtmosphere(renderer);
const follow=createFollowCamera();
const governor=createGovernor({locked:params.get('quality')});
const dressing=new T.Group(),actorsRoot=new T.Group();
world.scene.add(dressing,actorsRoot);
const rigs=createRigs({actorsRoot});
// Darts, sigils and the guard ward, the same ornaments the duel page draws,
// so a ranged or magic art reads as one and not as another swing.
const foeBars=createFoeBars();
const drawCombat=combatView(world.scene);
const flickers=[];

// The gate to the March in the south wall and the stair down in the north.
const gatePoint={x:0,z:half.z,dx:0,dz:1};
const layout={half,openings:[{x:gatePoint.x,z:gatePoint.z}]};
const applyWorld=()=>world.apply(presetFor(courtyard.region),governor.tier,follow.camera,layout);
function resize(){renderer.setSize(innerWidth,innerHeight,false);follow.resize(innerWidth,innerHeight);world.setSize(innerWidth,innerHeight);}
resize();addEventListener('resize',resize);
applyWorld();

const place=(mesh,id,angle=0)=>{
  const s=courtyard.stations.find(x=>x.id===id);
  mesh.position.set(s.x,0,s.z);mesh.rotation.y=angle;dressing.add(mesh);
  if(mesh.userData.flicker)flickers.push(mesh);
  return mesh;
};
place(chest(),'stash',.2);
place(brazier(),'rest');
place(stairDown(),'dungeon');
place(armourStand(),'gear',Math.PI/2);
place(lectern(),'growth',-Math.PI/2);
place(duelRing(),'duel');
place(musterBoard(),'muster',-Math.PI/2);
place(reliquaryCabinet(),'relics',Math.PI/2);
place(stall(),'shop',0);
place(questBook(),'quests',Math.PI);
dressing.add(arch(gatePoint,null,true));

// The walker. The same speed and clamp as a dungeon room.
const walkSpeed=3.4;
const explorer={x:courtyard.start.x,z:courtyard.start.z,angle:Math.PI,clip:'Idle',version:0,stats:{yaw:fighters[wearer].yaw??0}};
let me=null,paused=false;
// stage names how far loading has got, so a page that never gets ready says where it stopped.
let stage='rig';
rigs.viewOrStandIn(wearer,{arts:true}).then(async v=>{stage='dress';me=v;actorsRoot.add(v.root);await dressUp(v);stage='ready';api.ready=true;challenge();}).catch(error=>{toast('Your character could not be loaded: '+error.message);api.ready=true;});

const store=createStore(storage);
const save=store.load();
const music=createMusic({storage});
music.play(scenes.yard);
globalThis.yardMusic=music;
if(grantKit(save,wearer))store.write(save);

// The followers in the save's three slots walk behind the character and
// fight beside it in the ring. The muster board changes who they are.
let escort=null;
function muster(){
  for(const w of escort?.walkers??[])if(w.view)wardrobe.detach(w.id,w.view.root.children[0]);
  escort?.release();
  escort=createEscort({rigs,actorsRoot,list:activeFollowers(save)});
  const mine=escort;
  // Each follower wears its own gear, fitted onto its walking model so the
  // wardrobe can dress it in place.
  mine.load().then(()=>{
    if(escort!==mine)return;
    mine.place(explorer,half);
    for(const w of mine.walkers)if(w.view)wardrobe.attach(w.view.root.children[0],w.id,fighters[w.id].sha256,undefined,w.key);
  });
}
muster();
const followerGrowth=id=>readGrowth(storage,id);
const followerGear=id=>protection(readOutfit(id,'player',ownedSet(save)),id);

// The Gear and Stats · Growth panels are the yard's own, opened here for the
// character in the courtyard. The gear is fitted onto the walking model, so
// what is equipped shows at once. Panels pause walking while open.
const growth=createGrowth({onChange:restat});
growth.select(wearer);
const wardrobe=createWardrobe({onChange:restat,getGrowth:id=>id===growthActor?growth.growth:readGrowth(storage,id),getCustom:()=>growth.custom,
  getOwned:()=>{try{return ownedSet(store.load());}catch{return null;}}});
// Whose growth the lectern shows: the character, or a follower picked on the
// muster board. Each keeps its own level and ranks.
let growthActor=wearer;
function restat(){
  const id=growthActor;
  const stats={...battleStats(id,{growth:growth.growth,gear:wardrobe.bonuses(id,'player')??{},controlled:true,custom:growth.custom,artifacts:wornRanks(save,id)}),name:fighters[id].name};
  growth.update(stats,null);
}
async function dressUp(v){
  const model=v.root.children[0];
  await wardrobe.attach(model,wearer,fighters[wearer].sha256,undefined,'player');
  restat();
}
const gearOpener=()=>document.querySelector('#wardrobe button');
for(const id of ['yard-gear','yard-growth'])document.getElementById(id)?.addEventListener('close',()=>{
  paused=false;
  if(id==='yard-growth'&&growthActor!==wearer){growthActor=wearer;growth.select(wearer);restat();}
});
const board=createMuster({dialog:$('muster'),save,store,storage,wearer,toast,onChange(){muster();auras.clear();auras=partyAuras();},
  onGrowth(id){growthActor=id;growth.select(id);restat();paused=true;document.getElementById('growth').click();},
  onGear(slot){if(wardrobe.openFor('f'+slot))paused=true;else toast('Gear for this follower is still loading.');}});
$('muster').addEventListener('close',()=>{if(!document.querySelector('dialog[open]'))paused=false;});
// Worn artifacts show on the character and followers, and change with the reliquary.
const partyAuras=()=>createPartyAuras([wearer,...activeFollowers(save).map(f=>f.id)].map(id=>({key:id,worn:wornArtifacts(save,id)})));
let auras=partyAuras();
const relics=createReliquary({dialog:$('reliquary'),save,store,wearer,toast,
  party:()=>[wearer,...activeFollowers(save).map(f=>f.id)],
  onChange(){restat();auras.clear();auras=partyAuras();}});
$('reliquary').addEventListener('close',()=>{if(!document.querySelector('dialog[open]'))paused=false;});
const shop=createShop({dialog:$('shop'),save,wearer});
$('shop').addEventListener('close',()=>{if(!document.querySelector('dialog[open]'))paused=false;});

function toast(text){
  const t=$('toast');t.textContent=text;t.classList.add('on');
  clearTimeout(toast.timer);toast.timer=setTimeout(()=>t.classList.remove('on'),2600);
}

// Each station's action. Everything happens here in the courtyard: the
// stash, the brazier, gear, growth, and duels in the ring.
const actions={
  stash(){
    paused=true;
    openProvisions($('provisions'),{save,stash:stashOf(save,wearer),belt:beltOf(save,wearer),title:'The stash',
      note:'Everything '+fighters[wearer].name+' keeps in the Sill Yard. What sits in the pack goes down with you.',doneLabel:'Close',
      onMove(from,to,i){if(moveSlot(save,from,to,i,wearer))store.write(save);else toast('No room there.');},
      onDone(){paused=false;}});
  },
  async rest(){toast('You rest by the brazier. Everything is saved.');await storage.flush();},
  // The descent picks its own region by depth (sim/descent.mjs).
  dungeon(){go('../dungeon/?'+new URLSearchParams({tier:'1',seed:String(1+Math.floor(Math.random()*2147483646)),descent:'1',from:'courtyard'}));},
  gate(){go('../hub/?'+new URLSearchParams({at:'Hearthmere',fighter:wearer}));},
  duel(){openRing();},
  gear(){
    const opener=gearOpener();
    if(!opener||opener.disabled){toast(fighters[wearer].name+' has no fitted gear to change.');return;}
    paused=true;opener.click();
  },
  growth(){restat();paused=true;document.getElementById('growth').click();},
  muster(){paused=true;board.open();},
  relics(){paused=true;relics.open();},
  shop(){paused=true;shop.open();},
  quests(){go('../quests/');},
};
// The duel ring's opponent panel: the same roster list as the title screen.
let ringMark=null,foe=null;
function pickFoe(key){
  foe=key;ringMark(key);
  const f=opponents[key];
  $('ring-name').textContent=f.name;
  $('ring-group').textContent=groupName[f.group]??'The Sill Yard';
  $('ring-region').textContent=f.region??'';
  paintPortrait($('ring-portrait'),key,f,()=>foe===key);
}
function openRing(){
  if(!ringMark){
    ringMark=buildRoster($('ring-list'),$('ring-search'),opponents,pickFoe);
    $('ring-fight').addEventListener('click',fightFoe);
    $('ring-back').addEventListener('click',()=>$('ring').close());
    $('ring').addEventListener('close',()=>{paused=false;});
    $('ring-list').addEventListener('keydown',e=>{
      if(e.code==='ArrowDown'||e.code==='ArrowUp'){e.preventDefault();stepFoe(e.code==='ArrowDown'?1:-1);}
      if(e.code==='Enter'){e.preventDefault();fightFoe();}
    });
  }
  paused=true;
  $('ring').showModal();
  const first=foe??$('ring-list').querySelector('[role=option]:not([hidden])')?.dataset.body;
  if(first)pickFoe(first);
  $('ring-list').querySelector('[aria-selected=true]')?.focus();
}
function stepFoe(by){
  const rows=[...$('ring-list').querySelectorAll('[role=option]:not([hidden])')];
  if(!rows.length)return;
  const at=rows.findIndex(r=>r.dataset.body===foe);
  const next=rows[(at+by+rows.length)%rows.length];
  pickFoe(next.dataset.body);next.focus();next.scrollIntoView({block:'nearest'});
}
function fightFoe(){
  if(!foe)return;
  $('ring').close();
  startDuel(foe);
}

// A duel in the ring. It is the dungeon's fight: the same engine, the same
// controls and the same rewards, with one opponent across the ring.
let duel=null,foeView=null;
async function startDuel(key,tier=1){
  const ring=courtyard.stations.find(x=>x.id==='duel');
  const gear=protection(readOutfit(wearer,'player',ownedSet(store.load())),wearer);
  duel=createParty({party:[{id:'warden',fighterId:wearer,control:'player',gear,growth:readGrowth(storage,wearer),artifacts:wornRanks(save,wearer)},...escort.specs({growthOf:followerGrowth,gearOf:followerGear,artifactsOf:id=>wornRanks(save,id)})],
    foes:[{id:'foe0',fighterId:key,tier}],size:courtyard.size});
  duelStarted=performance.now();
  const mine=duel.actors[0],theirs=duel.actors.find(a=>a.side==='foes');
  // Side by side across the ring, facing each other, so the camera sees both.
  // Followers stand behind the character.
  Object.assign(mine,{x:ring.x-1.8,z:ring.z,angle:Math.PI/2});
  Object.assign(theirs,{x:ring.x+1.8,z:ring.z,angle:-Math.PI/2});
  escort.place(mine,half);escort.enter(duel);
  duel.foeId=key;
  fightPiece(key,opponents[key].region).then(p=>{if(duel?.foeId===key)music.play(p);});
  paused=false;keys.clear();
  $('duel-me').textContent=fighters[wearer].name;$('duel-foe').textContent=opponents[key].name;
  $('duel-hud').hidden=false;document.body.classList.add('dueling');
  toast(opponents[key].name+' steps into the ring.');
  const view=await rigs.viewOrStandIn(key);
  if(!duel||duel.foeId!==key){rigs.release(view);return;}
  foeView=view;actorsRoot.add(view.root);
  duel.phase='playing';
}
// A challenge from the field journal: ?duel= names the opponent and ?tier=
// its strength. The character walks to the ring and the duel begins.
function challenge(){
  const key=params.get('duel');
  if(!key||!Object.hasOwn(opponents,key))return;
  const tier=Math.max(1,Math.min(4,Number(params.get('tier'))||1));
  api.goto('duel');foe=key;startDuel(key,tier);
}
let duelStarted=0,musicClock=0;
function endDuel(){
  const mine=duel.actors[0],theirs=duel.actors.find(a=>a.side==='foes');
  escort.leave(duel);
  if(duel.phase==='won'){
    const r=awardVictory(storage,wearer,duel.foeId,{enemy:theirs.stats,usage:duel.usage,region:courtyard.region});
    // Each follower in the ring grows on its own, on the same rules.
    for(const w of escort.walkers)awardVictory(storage,w.id,duel.foeId,{enemy:theirs.stats,usage:duel.usage,region:courtyard.region});
    growth.select(wearer);
    // Duels in the ring count for the quest book, but not as fights in any region.
    const done=report(storage,wearer,{type:'win',opponent:duel.foeId,group:opponents[duel.foeId].group,region:null,
      earned:!/^Practice/.test(r.summary??''),seconds:(performance.now()-duelStarted)/1000},{save,store})
      .filter(d=>d.quest.kind==='side');
    toast(opponents[duel.foeId].name+' yields.'+(r.gain?' +'+r.gain+' marks.':'')+(r.summary?' '+r.summary:'')
      +(done.length?' Quest done: '+done.map(d=>d.quest.title).join('; ')+'.':''));
  }else toast(duel.phase==='lost'?'You yield the ring. Nothing is lost.':'You step out of the ring.');
  explorer.x=mine.x;explorer.z=mine.z;explorer.angle=mine.angle;explorer.clip='Idle';explorer.version++;
  if(foeView){rigs.release(foeView);foeView=null;}
  music.sting(duel.phase==='won'?scenes.floorDone:'taken_for_now');music.play(scenes.yard);
  duel=null;$('duel-hud').hidden=true;document.body.classList.remove('dueling');
  storage.flush();
}
async function go(url){paused=true;await storage.flush();api.navigate(new URL(url,location.href).href);}
function interact(){
  if(paused||duel)return;
  const s=stationAt(explorer.x,explorer.z);
  if(s)actions[s.action]();
}

// Input: keyboard, a gamepad and touch all reach the same steering.
const keys=new Set();
addEventListener('keydown',e=>{
  if(paused||e.target.closest?.('input,select,textarea'))return;
  keys.add(e.code);
  if(e.repeat)return;
  if(duel){if(e.code==='Escape'){duel.phase='yielded';endDuel();}return;}
  if(e.code==='KeyE'||e.code==='Enter')interact();
  if(e.code==='Escape')go('../title/');
});
addEventListener('keyup',e=>keys.delete(e.code));
addEventListener('blur',()=>keys.clear());
const playPad=createPlayPad(),device=trackDevice(playPad);
const touch=createTouchControls({buttons:[...fightButtons,{action:'interact',label:'Use',size:'big'}]});
function steer(pad,tap){
  if(paused)return {x:0,z:0};
  let x=(keys.has('KeyD')||keys.has('ArrowRight')?1:0)-(keys.has('KeyA')||keys.has('ArrowLeft')?1:0);
  let z=(keys.has('KeyS')||keys.has('ArrowDown')?1:0)-(keys.has('KeyW')||keys.has('ArrowUp')?1:0);
  if(!x&&!z){x=pad.x;z=pad.z;}
  if(!x&&!z){x=(pad.held.has('right')?1:0)-(pad.held.has('left')?1:0);z=(pad.held.has('down')?1:0)-(pad.held.has('up')?1:0);}
  if(!x&&!z){x=tap.x;z=tap.z;}
  return {x,z};
}
function walk(input,dt){
  const len=Math.hypot(input.x,input.z);
  const clip=len?'Move':'Idle';
  if(clip!==explorer.clip){explorer.clip=clip;explorer.version++;}
  if(!len)return;
  explorer.x=Math.max(-half.x+.6,Math.min(half.x-.6,explorer.x+input.x/len*walkSpeed*dt));
  explorer.z=Math.max(-half.z+.6,Math.min(half.z-.6,explorer.z+input.z/len*walkSpeed*dt));
  explorer.angle=Math.atan2(input.x,input.z);
}

// The prompt names the station in reach. On a touch screen the Use button
// shows only then.
let shown=null;
function prompt(){
  const s=paused||duel?null:stationAt(explorer.x,explorer.z);
  touch.showButton('interact',Boolean(s));
  for(const a of fightActions)touch.showButton(a,Boolean(duel));
  if(s?.id===shown)return;
  shown=s?.id??null;
  $('prompt').hidden=!s;
  if(s)$('prompt').querySelector('span').textContent=s.label;
}

const simStep=1/60;
let debt=0;
function frame(t,dt){
  if(duel&&(musicClock+=dt)>.4){musicClock=0;music.heat(heatOf(duel));}
  const pad=playPad.read();device.update(pad);
  const tap=touch.read();
  const panel=document.querySelector('dialog[open]');
  if(panel){
    touch.reset();
    // B on a pad leaves a panel the way Escape does.
    if(pad.pressed.has('dodge')){if(panel.id==='provisions')panel.dispatchEvent(new Event('cancel',{cancelable:true}));else panel.close();}
    if(panel.id==='ring'){
      if(pad.pressed.has('down')||pad.pressed.has('up'))stepFoe(pad.pressed.has('down')?1:-1);
      if(pad.pressed.has('attack'))fightFoe();
    }
  }
  else if(duel){
    if(pad.pressed.has('menu')){duel.phase='yielded';endDuel();}
  }
  else{
    if(pad.pressed.has('attack')||tap.pressed.has('interact'))interact();
    if(pad.pressed.has('menu'))go('../title/');
  }
  const input={...steer(pad,tap),...fightInput(keys,pad,tap,Boolean(duel))};
  debt=Math.min(debt+dt,simStep*6);
  while(debt>=simStep){
    debt-=simStep;
    if(duel){
      if(duel.phase!=='playing')continue;
      stepParty(duel,{warden:input,...escort.inputs(duel)},simStep);
      if(duel.phase!=='playing'){endDuel();debt=0;break;}
    }else{walk(input,simStep);escort.step(explorer,simStep,half);}
  }
  const mine=duel?duel.actors[0]:explorer,theirs=duel?.actors.find(a=>a.side==='foes');
  escort.pose(duel,dt);
  auras.update(performance.now()/1000,Object.fromEntries([[wearer,me?.root],...escort.walkers.map(w=>[w.id,w.view?.root??null])]));
  if(me)rigs.pose(me,mine,dt);
  if(foeView&&theirs)rigs.pose(foeView,theirs,dt);
  drawCombat(duel?{player:mine,enemy:theirs,phase:duel.phase,projectiles:duel.projectiles,sigils:duel.sigils}:{player:explorer,enemy:explorer,phase:'ready',projectiles:[],sigils:[]});
  follow.update(duel?[mine,theirs]:[explorer],dt);
  world.update(t,dt,{x:mine.x,z:mine.z},follow.camera,mine);
  if(duel){
    $('duel-me-hp').style.width=Math.max(0,mine.hp/mine.stats.hp)*100+'%';
    $('duel-foe-hp').style.width=Math.max(0,theirs.hp/theirs.stats.hp)*100+'%';
  }
  for(const f of flickers)f.userData.flicker(t);
  world.render(t,follow.camera);
  foeBars.update(duel,follow.camera,()=>foeView?.root);
  prompt();
}

// A hidden tab stops the loop and the clock, as in the dungeon.
if(!shot){
  let clock=0,prev=performance.now(),handle=0;
  const loop=now=>{
    const dt=Math.min(.1,Math.max(0,(now-prev)/1000));prev=now;clock+=dt;
    if(me){const before=governor.tier;if(governor.sample(dt*1000,clock)!==before)applyWorld();}
    frame(clock,dt);handle=requestAnimationFrame(loop);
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
shell.onSuspend(()=>storage.flush());

const api=window.courtyard={
  ready:false,get stage(){return stage;},explorer,wearer,slotId,save,store,board,get escort(){return escort;},muster,stationAt,actions,pickFoe,get foe(){return foe;},get auras(){return auras;},get duel(){return duel;},startDuel,endDuel,saves:storage,
  // Leaving the courtyard. Tests swap this to read where a station leads.
  navigate(href){location.href=href;},
  // Tests and screenshots: walk to a station, then draw a frame.
  goto(id){const s=courtyard.stations.find(x=>x.id===id);explorer.x=s.x;explorer.z=s.z+(s.id==='gate'?-1:1);explorer.version++;},
  frame(t,dt=1/60){frame(t,dt);},
  // The clip the character's model plays, for tests: an art plays its own.
  get poseClip(){return me?.clip??null;},
  get prompt(){return $('prompt').hidden?null:$('prompt').querySelector('span').textContent;},
};
