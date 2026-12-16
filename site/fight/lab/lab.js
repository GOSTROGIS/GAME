import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { createAtmosphere } from '../world/atmosphere.mjs';
import { createFollowCamera } from '../world/camera.mjs';
import { createGovernor } from '../world/quality.mjs';
import { presetFor, regions, styles } from '../world/presets.mjs';

// Sample rooms for the dungeon atmosphere. ?region=…&tier=…&shot=1&t=…
// With shot=1 the page renders only when window.lab.frame(t) is called, so
// screenshots are deterministic.
const params=new URLSearchParams(location.search);
const shot=params.has('shot');
if(shot)document.body.classList.add('shot');
const regionSelect=document.getElementById('region'),tierSelect=document.getElementById('tier'),fps=document.getElementById('fps');
for(const s of styles)regionSelect.append(new Option('Style · '+s,s));
for(const r of regions)regionSelect.append(new Option(r,r));
regionSelect.value=params.get('region')??'coast';
tierSelect.value=params.get('tier')??'auto';

let renderer;
try{renderer=new T.WebGLRenderer({antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:shot});}
catch(error){
  // Say so plainly instead of leaving a black page, as the Yard does.
  const note=document.createElement('p');note.id='nogl';
  note.textContent='The atmosphere lab needs WebGL 2, which this browser did not provide. Try a current desktop browser with hardware acceleration on.';
  document.getElementById('stage').append(note);throw error;
}
document.getElementById('stage').append(renderer.domElement);
const world=createAtmosphere(renderer);
const follow=createFollowCamera(params.has('pitch')?{tiltDegrees:Number(params.get('pitch'))}:{});
let governor=createGovernor({locked:tierSelect.value==='auto'?null:tierSelect.value});
const apply=()=>world.apply(presetFor(regionSelect.value),governor.tier,follow.camera);

function resize(){
  const w=innerWidth,h=innerHeight;
  renderer.setSize(w,h,false);follow.resize(w,h);world.setSize(w,h);
}
// A hostile warning ring. It never takes fog and draws over the weather.
const warning=new T.Mesh(new T.RingGeometry(.86,1,64),new T.MeshBasicMaterial({color:0xff5a2a,transparent:true,opacity:.95,depthWrite:false,fog:false,toneMapped:false}));
warning.rotation.x=-Math.PI/2;warning.renderOrder=10;
const warningFill=new T.Mesh(new T.CircleGeometry(.86,64),new T.MeshBasicMaterial({color:0xff5a2a,transparent:true,opacity:.22,depthWrite:false,fog:false,toneMapped:false}));
warningFill.rotation.x=-Math.PI/2;warningFill.renderOrder=10;
world.scene.add(warning,warningFill);
const playerRing=new T.Mesh(new T.RingGeometry(.49,.53,48),new T.MeshBasicMaterial({color:0xaacfc3,fog:false,toneMapped:false}));
playerRing.rotation.x=-Math.PI/2;playerRing.renderOrder=10;world.scene.add(playerRing);

const fighters=[];
async function load(name,x,z,angle,height){
  const g=await new GLTFLoader().loadAsync('../assets/'+name+'.glb');
  const model=g.scene,box=new T.Box3().setFromObject(model),size=box.getSize(new T.Vector3()),c=box.getCenter(new T.Vector3());
  const s=height/size.y;model.scale.multiplyScalar(s);model.position.set(-c.x*s,-box.min.y*s,-c.z*s);
  model.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true;n.frustumCulled=false;}});
  const root=new T.Group();root.add(model);root.position.set(x,0,z);root.rotation.y=angle;world.scene.add(root);
  const mixer=new T.AnimationMixer(model),clip=g.animations.find(a=>a.name==='Idle')??g.animations[0];
  if(clip)mixer.clipAction(clip).play();
  fighters.push({root,mixer});
  return root;
}
resize();apply();
addEventListener('resize',resize);
regionSelect.onchange=tierSelect.onchange=()=>{
  governor=createGovernor({locked:tierSelect.value==='auto'?null:tierSelect.value});
  apply();
  const url=new URL(location.href);url.searchParams.set('region',regionSelect.value);url.searchParams.set('tier',tierSelect.value);history.replaceState(null,'',url);
};
const warden=await load('bell-warden',-1.6,.4,Math.PI/2,2.25);
const latch=await load('knucklelatch',1.9,-.5,-Math.PI/2,2.15);
// ?fighters=4 fills the room for the frame-time check: four fighters, as in a full party fight.
if(Number(params.get('fighters'))>=4){await load('bell-warden',-3.4,2.3,Math.PI/3,2.25);await load('knucklelatch',3.7,2,-Math.PI/2.5,2.15);}
warning.position.set(warden.position.x+.3,.03,warden.position.z);warningFill.position.copy(warning.position);
playerRing.position.set(warden.position.x,.02,warden.position.z);

let last=0,frameStart=performance.now();
function frame(t,dt){
  for(const f of fighters)f.mixer.update(dt);
  const pts=fighters.map(f=>f.root.position);
  follow.update(pts,dt);
  const focus={x:(pts[0].x+pts[1].x)/2,z:(pts[0].z+pts[1].z)/2};
  world.update(t,dt,focus,follow.camera,pts[0]);
  warningFill.material.opacity=.12+.2*(.5+.5*Math.sin(t*3));
  if(Math.floor(t*3)!==Math.floor((t-dt)*3)&&world.preset.water.present)world.water.ripple(-7+(t*1.7)%14,6.8,1);
  world.render(t,follow.camera);
}
window.lab={
  ready:true,
  // Render the frame at time t after warming the animation and settling.
  frame(t,{settle=1}={}){world.settle(settle);frame(t,1/60);return true;},
  setRegion(name){regionSelect.value=name;apply();},
  setTier(name){governor=createGovernor({locked:name});apply();},
  // Milliseconds per frame over n frames, waiting for the GPU after each one.
  bench(n=60){
    const gl=renderer.getContext(),px=new Uint8Array(4);
    frame(5,1/60);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);
    const times=[];
    for(let i=0;i<n;i++){const a=performance.now();frame(5+i/60,1/60);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);times.push(performance.now()-a);}
    times.sort((x,y)=>x-y);return {median:times[n>>1],p90:times[Math.floor(n*.9)]};
  },
  world
};
if(!shot){
  const loop=now=>{
    const dt=Math.min(.05,(now-frameStart)/1000);frameStart=now;last+=dt;
    const before=governor.tier,tier=governor.sample(dt*1000,last);
    if(tier!==before)apply();
    fps.textContent=governor.tier.toUpperCase()+' · '+Math.round(1/Math.max(dt,1e-3))+' fps';
    frame(last,dt);requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}
