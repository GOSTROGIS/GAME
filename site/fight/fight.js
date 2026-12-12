import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { encounter,step,opponents } from './encounter.mjs';

const find=id=>document.getElementById(id);
const stage=find('stage'), banner=find('banner'), start=find('start'), pause=find('pause'), reset=find('reset');
const keys=new Set(),held=new Map(),queued={attack:false,dodge:false};
const chooser=find('opponent');
const request=new URLSearchParams(location.search).get('opponent');
if(Object.hasOwn(opponents,request))chooser.value=request;
const fresh=()=>encounter(chooser.value);
function describe(){find('foe-name').textContent=world.enemy.stats.name;find('brief').textContent=world.enemy.stats.brief;find('crab').max=world.enemy.stats.hp;}
let world=fresh(), ready=false, shown='';
describe();
chooser.onchange=()=>{
  world=fresh();describe();clearInput();pause.hidden=true;
  const url=new URL(location.href);url.searchParams.set('opponent',chooser.value);history.replaceState(null,'',url);
  dialog('Hold the yard',world.enemy.stats.brief,ready?'Enter the yard':'Loading fighters…');
};
function clearInput(){keys.clear();held.clear();queued.attack=queued.dodge=false;}
function dialog(title,brief,action){banner.hidden=false;find('title').textContent=title;find('brief').textContent=brief;start.textContent=action;start.focus();}
function play(){if(!ready)return;if(world.phase!=='paused')world=fresh();world.phase='playing';clearInput();banner.hidden=true;pause.hidden=false;stage.focus();shown='';}
function stop(){if(world.phase!=='playing')return;world.phase='paused';clearInput();pause.hidden=true;dialog('A moment’s rest','The fight is paused.','Resume fight');}
start.onclick=play;reset.onclick=()=>{world=fresh();play();};pause.onclick=stop;
const inputs={ArrowLeft:'left',KeyA:'left',ArrowRight:'right',KeyD:'right',ArrowUp:'up',KeyW:'up',ArrowDown:'down',KeyS:'down'};
window.addEventListener('keydown',e=>{
  if(e.code==='KeyP'&&!e.repeat&&['playing','paused'].includes(world.phase)){e.preventDefault();world.phase==='paused'?play():stop();return;}
  if(e.target===chooser||world.phase!=='playing'||!(e.code in inputs||['Space','ShiftLeft','ShiftRight'].includes(e.code)))return;
  if(e.target.tagName==='BUTTON'&&e.code==='Space')return;
  e.preventDefault();if(inputs[e.code])keys.add(e.code);
  else if(!e.repeat)queued[e.code==='Space'?'attack':'dodge']=true;
});
window.addEventListener('keyup',e=>keys.delete(e.code));window.addEventListener('blur',stop);
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
for(const b of document.querySelectorAll('[data-dir],[data-act]')){
  b.addEventListener('pointerdown',e=>{if(world.phase!=='playing')return;e.preventDefault();b.setPointerCapture(e.pointerId);
    if(b.dataset.dir)held.set(e.pointerId,b.dataset.dir);else queued[b.dataset.act]=true;stage.focus({preventScroll:true});});
  for(const event of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(event,e=>held.delete(e.pointerId));
  b.addEventListener('click',e=>{if(!e.detail&&world.phase==='playing'&&b.dataset.act)queued[b.dataset.act]=true;});
}
function input(){const dirs=new Set([...keys].map(k=>inputs[k]).concat([...held.values()]));
  return {x:Number(dirs.has('right'))-Number(dirs.has('left')),z:Number(dirs.has('down'))-Number(dirs.has('up')),...queued};}
async function boot(){
  const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.65));renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
  renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.18;stage.append(renderer.domElement);
  const scene=new T.Scene();scene.background=new T.Color(0x252b2a);scene.fog=new T.FogExp2(0x252b2a,.037);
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
  const floor=new T.Mesh(new T.PlaneGeometry(16.5,11),new T.MeshStandardMaterial({map:slate,color:0x9daba4,roughness:.98}));
  floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;floor.position.y=-.015;scene.add(floor);
  for(const z of [-3.55,3.55])stone(10.5,.12,.17,0,.01,z,0x423e33);
  for(const x of [-5.2,5.2])stone(.17,.12,7.25,x,.01,0,0x423e33);
  for(const x of [-5.65,5.65])for(const z of [-3.8,0,3.8]){
    stone(.6,1.1,.64,x,.45,z,0x292d2b);stone(.76,.13,.8,x,1,z,0x49463d);
    const flame=new T.Mesh(new T.OctahedronGeometry(.18),new T.MeshBasicMaterial({color:0xffcf86}));flame.scale.y=1.7;flame.position.set(x,1.26,z);scene.add(flame);
  }
  const arc=new T.Mesh(new T.RingGeometry(.55,2.29,42,1,-.83,1.66),new T.MeshBasicMaterial({color:0xe99e4a,transparent:true,opacity:.54,depthWrite:false,side:T.DoubleSide}));
  arc.geometry.rotateZ(-Math.PI/2);arc.geometry.rotateX(-Math.PI/2);scene.add(arc);
  const saint=opponents['vesper-cant'];
  const lane=new T.Group();
  const stripe=(width,length,color,opacity,x,z)=>{
    const mesh=new T.Mesh(new T.PlaneGeometry(width,length),new T.MeshBasicMaterial({color,transparent:true,opacity,depthWrite:false}));
    mesh.rotation.x=-Math.PI/2;mesh.position.set(x,.035,z);lane.add(mesh);return mesh;
  };
  const fill=stripe(saint.halfWidth*2,saint.reach,0xffd17c,.30,0,saint.reach/2);
  for(const side of [-1,1])stripe(.045,saint.reach,0xffefac,.98,side*saint.halfWidth,saint.reach/2);
  scene.add(lane);
  const loader=new GLTFLoader();
  async function load(name,id){
    const g=await loader.loadAsync('assets/'+name+'.glb');const root=new T.Group(),model=g.scene;
    const box=new T.Box3().setFromObject(model),size=box.getSize(new T.Vector3()),center=box.getCenter(new T.Vector3());
    const scale=id==='player'?2.25/size.y:name==='vesper-cant'?2.75/size.y:2.15/Math.max(size.x,size.z);
    model.scale.multiplyScalar(scale);model.position.set(-center.x*scale,-box.min.y*scale,-center.z*scale);root.add(model);scene.add(root);
    model.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=false;n.frustumCulled=false;}});
    const mixer=new T.AnimationMixer(model),actions={};for(const c of g.animations)actions[c.name]=mixer.clipAction(c);
    for(const n of ['Idle','Move','Attack','Hit','Victory','Yield',...(id==='player'?['Dodge']:[])])if(!actions[n])throw Error('Missing '+n+' clip for '+name);
    const marker=new T.Mesh(new T.RingGeometry(.49,.52,48),new T.MeshBasicMaterial({color:id==='player'?0xaacfc3:0xc58d68,side:T.DoubleSide}));marker.rotation.x=-Math.PI/2;marker.position.y=.018;root.add(marker);
    return {root,mixer,actions,previous:null,version:-1,actor:null};}
  const [hero,crab,vesper]=await Promise.all([load('bell-warden','player'),load('knucklelatch','enemy'),load('vesper-cant','enemy')]);
  const witnesses=await Promise.all(['sister-sile','orrin-wake'].map(async(name,index)=>{
    const {scene:model}=await loader.loadAsync('assets/'+name+'.glb');
    const bounds=new T.Box3().setFromObject(model),scale=2.05/(bounds.max.y-bounds.min.y),center=bounds.getCenter(new T.Vector3());
    model.scale.multiplyScalar(scale);model.position.set((index?2.8:-2.8)-center.x*scale,-bounds.min.y*scale,-3.68-center.z*scale);
    scene.add(model);model.visible=false;return model;
  }));
  function pose(view,a,dt){
    view.root.position.set(a.x,0,a.z);view.root.rotation.y=a.angle;
    if(view.actor!==a||view.version!==a.version){const act=view.actions[a.clip];view.previous?.fadeOut(.075);act.reset();
      const once=a.clip!=='Idle'&&a.clip!=='Move';act.setLoop(once?T.LoopOnce:T.LoopRepeat,once?1:Infinity);act.clampWhenFinished=once;
      act.fadeIn(view.previous ? .075 : 0).play();view.previous=act;view.actor=a;view.version=a.version;}
    view.mixer.update(dt);
  }
  let aspect=1;new ResizeObserver(()=>{const {width,height}=stage.getBoundingClientRect();aspect=width/height;renderer.setSize(width,height,false);}).observe(stage);
  ready=true;start.disabled=false;start.textContent='Enter the yard';reset.disabled=false;
  let last=performance.now(),acc=0;
  let outcomeTime=0;
  function frame(now){
    const elapsed=(now-last)/1000,dt=Math.min(.06,elapsed);last=now;
    if(world.phase==='playing'){acc+=dt;while(acc>=1/60){step(world,input(),1/60);queued.attack=queued.dodge=false;acc-=1/60;}}
    else acc=0;
    const p=world.player,e=world.enemy,paused=world.phase==='paused';
    const holy=world.opponent==='vesper-cant';
    for(const witness of witnesses)witness.visible=holy;
    crab.root.visible=!holy;vesper.root.visible=holy;
    const ended=world.phase==='won'||world.phase==='lost';
    const animationStep=paused?0:ended?elapsed:dt;
    pose(hero,p,animationStep);pose(holy?vesper:crab,e,animationStep);
    const midX=(p.x+e.x)*.5,midZ=(p.z+e.z)*.5;
    // Keep the back of the ward in frame while preserving a close view of the duel.
    const focusZ=holy?Math.min(-.7,midZ):midZ;
    const eyeHeight=holy?.85:.63;
    const half=Math.max(holy?3.35:2.7, (Math.abs(p.x-e.x)*.5+1.6)/aspect,Math.abs(p.z-e.z)*.34+1.9);
    camera.left=-half*aspect;camera.right=half*aspect;camera.top=half;camera.bottom=-half;camera.updateProjectionMatrix();
    camera.position.set(midX,7.2,focusZ+8.9);camera.lookAt(midX,eyeHeight,focusZ);
    lane.visible=holy&&e.clip==='Attack'&&e.age<saint.impact+.19&&world.phase==='playing';lane.position.set(e.x,0,e.z);lane.rotation.y=e.angle;fill.material.opacity=e.hitDone?.86:.19+.25*Math.min(1,e.age/saint.impact);
    arc.visible=!holy&&e.clip==='Attack'&&!e.hitDone&&world.phase==='playing';arc.position.set(e.x,.025,e.z);arc.rotation.y=e.angle;
    for(const [id,a,max] of [['warden',p,100],['crab',e,e.stats.hp]])if(find(id).value!==a.hp){find(id).value=a.hp;find(id+'-v').textContent=a.hp+' / '+max;}
    const cue=world.phase==='playing'?(lane.visible?'Last Absolution · leave the gold lane':arc.visible?'Claw winding up':world.flash>0?world.message:''):'';
    if(find('cue').textContent!==cue)find('cue').textContent=cue;
    outcomeTime=ended?outcomeTime+elapsed:0;
    if(ended)pause.hidden=true;
    if(ended&&outcomeTime>=1.5&&shown!==world.phase){shown=world.phase;pause.hidden=true;clearInput();
      dialog(world.phase==='won'?'The yard is yours':(holy?'The last light falls':'The hinge closes'),world.phase==='won'?e.stats.name+' yields. Change your timing and try another bout.':e.stats.brief,'Fight again');}
    stage.dataset.phase=world.phase;stage.dataset.warden=p.clip;stage.dataset.opponent=world.opponent;stage.dataset.enemy=e.clip;stage.dataset.knucklelatch=holy?'':e.clip;
    renderer.render(scene,camera);requestAnimationFrame(frame);
  }requestAnimationFrame(frame);
}
boot().catch(err=>{console.error(err);find('title').textContent='The yard could not open';find('brief').textContent='This fight needs WebGL and both model downloads. Reload to try again.';start.textContent='Reload';start.disabled=false;start.onclick=()=>location.reload();});
