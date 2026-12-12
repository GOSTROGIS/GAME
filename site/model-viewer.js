import { applyBeastVariant, beastRegions, beastTiers } from './fight/beast-variants.mjs';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { assertSelfContainedGlb } from '../apps/client/src/world/AssetResidencyManager.ts';

export async function showModel(stage, asset, signal) {
  const response = await fetch(asset.url, {signal});
  if (!response.ok) throw Error('The model download failed.');
  const bytes = await response.arrayBuffer();
  if (bytes.byteLength !== asset.bytes) throw Error('The model download was incomplete.');
  const digest = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)), b=>b.toString(16).padStart(2,'0')).join('');
  if (digest !== asset.sha256) throw Error('The downloaded model failed its integrity check.');
  assertSelfContainedGlb(bytes);
  signal.throwIfAborted();
  const {scene: model, animations} = await new GLTFLoader().parseAsync(bytes,'');
  const geometries=new Set(),materials=new Set(),textures=new Set();
  model.traverse(o=>{
    if (o.geometry) geometries.add(o.geometry);
    for (const m of [o.material].flat().filter(Boolean)) {
      materials.add(m);
      for (const v of Object.values(m)) if (v?.isTexture) textures.add(v);
    }
  });
  let renderer,controls,observer,reflections,stopPlayback,clearVariants;
  const dispose=()=>{
    stopPlayback?.(); clearVariants?.(); observer?.disconnect(); controls?.dispose();
    for(const t of textures){t.dispose();t.source?.data?.close?.();}
    for(const m of materials)m.dispose();
    for(const g of geometries)g.dispose();
    reflections?.dispose();
    if(renderer){renderer.dispose();renderer.forceContextLoss();renderer.domElement.remove();}
  };
  if(signal.aborted){dispose();signal.throwIfAborted();}
  signal.addEventListener('abort',dispose,{once:true});
  try {
    renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
    renderer.setPixelRatio(Math.min(devicePixelRatio,2));
    renderer.toneMapping=THREE.ACESFilmicToneMapping;
    stage.append(renderer.domElement);
    const scene=new THREE.Scene();
    const studio=new RoomEnvironment();
    const generator=new THREE.PMREMGenerator(renderer);
    try {
      reflections=generator.fromScene(studio,.035);
      scene.environment=reflections.texture;
      scene.environmentIntensity=.39;
    } finally {studio.dispose();generator.dispose();}
    const bounds=new THREE.Box3();
    model.updateMatrixWorld(true);
    model.traverseVisible(o=>{
      if(!o.isMesh)return;
      const source=o.isSkinnedMesh?o:o.geometry;
      if(!source.boundingBox)source.computeBoundingBox();
      bounds.union(source.boundingBox.clone().applyMatrix4(o.matrixWorld));
    });
    const center=bounds.getCenter(new THREE.Vector3());
    const span=bounds.getSize(new THREE.Vector3()).length()||1;
    const camera=new THREE.PerspectiveCamera(32,1,span*.008,span*30);
    const startDirection=asset.key==='bestiary/bread_mite_swarm'
      ? new THREE.Vector3(.82,.95,1).normalize()
      : new THREE.Vector3(.24,.13,1).normalize();
    camera.position.copy(center).addScaledVector(startDirection,span*1.6);
    camera.lookAt(center);
    const horizontal=new THREE.Vector3(1,0,0).applyQuaternion(camera.quaternion);
    const vertical=new THREE.Vector3(0,1,0).applyQuaternion(camera.quaternion);
    const corners=[];
    function frameBounds(box){
      corners.length=0;
      for(const x of [box.min.x,box.max.x])
        for(const y of [box.min.y,box.max.y])
          for(const z of [box.min.z,box.max.z])corners.push(new THREE.Vector3(x,y,z).sub(center));
    }
    frameBounds(bounds);
    scene.add(model,new THREE.HemisphereLight(0xe0ebff,0x51443a,.62));
    const softbox=(color,intensity,x,y,z)=>{
      const light=new THREE.DirectionalLight(color,intensity);
      light.position.set(x,y,z);scene.add(light);
    };
    softbox(0xffdfb7,2.7,-2,3,4);
    softbox(0xa6caed,1.8,3,2,-2);
    softbox(0xeab291,.65,-2,.2,-3);
    controls=new OrbitControls(camera,renderer.domElement);
    controls.target.copy(center);controls.enablePan=false;controls.minDistance=span*.35;controls.maxDistance=span*10;
    const draw=()=>renderer.render(scene,camera);
    let lastFit;
    const resize=()=>{
      const width=stage.clientWidth,height=stage.clientHeight;
      if(!width || !height)return;
      renderer.setSize(width,height,false);camera.aspect=width/height;
      const tan=Math.tan(THREE.MathUtils.degToRad(camera.fov*.5));
      const fit=Math.max(...corners.map(p=>p.dot(startDirection)+1.12*Math.max(
        Math.abs(p.dot(horizontal))/(tan*camera.aspect),Math.abs(p.dot(vertical))/tan)));
      if(lastFit)camera.position.sub(center).multiplyScalar(fit/lastFit).add(center);
      else camera.position.copy(center).addScaledVector(startDirection,fit);
      lastFit=fit;
      controls.position0.copy(center).addScaledVector(startDirection,fit);
      camera.updateProjectionMatrix();controls.update();draw();
    };
    controls.addEventListener('change',draw);controls.update();controls.saveState();
    observer=new ResizeObserver(resize);observer.observe(stage);resize();
    const clips=animations.filter(clip=>clip.duration>0);
    if(clips.length)stopPlayback=addPlayback(stage,model,clips,draw,extent=>{
      // Change framing once per selection. Preserve the visitor's orbit and zoom.
      const box=bounds.clone().union(extent);
      camera.position.sub(center);
      box.getCenter(center);
      camera.position.add(center);
      controls.target.copy(center);
      controls.target0.copy(center);
      frameBounds(box);
      resize();
    });
    if(asset.beast)clearVariants=addVariants(stage,model,draw);
    return action=>{
      if(action==='reset'){controls.reset();return;}
      const pos=camera.position.clone().sub(center);
      pos.applyAxisAngle(new THREE.Vector3(0,1,0),action==='left'?-.24:.24);
      camera.position.copy(center).add(pos);controls.update();draw();
    };
  } catch(error) {
    signal.removeEventListener('abort',dispose);dispose();throw error;
  }
}

// Keep the viewer still until the visitor presses Play or moves the timeline.
// Sample in seconds so stepping through an action works on slower devices too.
function addPlayback(stage, model, clips, draw, fit) {
  const extents=new Map();
  const mixer=new THREE.AnimationMixer(model);
  const row=document.createElement('div');
  row.className='model-playback';
  const select=document.createElement('select');
  select.setAttribute('aria-label','Animation');
  for(const [i,clip] of clips.entries())select.add(new Option(clip.name||'Clip '+(i+1),String(i)));
  // Frame the resting silhouette even when the exporter sorts Attack first.
  const idle=clips.findIndex(clip=>clip.name==="Idle");
  if(idle>=0)select.selectedIndex=idle;
  const button=document.createElement('button');
  button.type='button';
  const timeline=document.createElement('input');
  timeline.type='range';
  timeline.min='0';
  timeline.step='any';
  timeline.setAttribute('aria-label','Animation time');
  const time=document.createElement('span');
  row.append(select,button,timeline,time);
  stage.after(row);
  let action,clip,frame,started;
  function pause(){
    cancelAnimationFrame(frame);
    frame=undefined;
    button.textContent='Play';
  }
  function seek(t){
    action.time=t;
    mixer.update(0);
    timeline.value=String(t);
    time.textContent=t.toFixed(2)+' / '+clip.duration.toFixed(2)+' s';
    timeline.setAttribute('aria-valuetext',time.textContent);
    draw();
  }
  function choose(){
    pause();
    action?.stop();
    clip=clips[Number(select.value)];
    timeline.max=String(clip.duration);
    action=mixer.clipAction(clip).reset().setLoop(THREE.LoopOnce,1);
    action.clampWhenFinished=true;
    action.play().paused=true;
    if(!extents.has(clip)){
      // Sample deformed vertices, including narrow parts such as the Kite's tail.
      // Bound the work per mesh and cache the result across repeated plays.
      const extent=new THREE.Box3(),point=new THREE.Vector3();
      for(let step=0;step<=16;step++){
        action.time=clip.duration*step/16;
        mixer.update(0);
        model.updateMatrixWorld(true);
        model.traverseVisible(mesh=>{
          if(!mesh.isMesh)return;
          const count=mesh.geometry.attributes.position.count;
          const stride=Math.max(1,Math.floor(count/512));
          for(let i=0;i<count;i+=stride){
            extent.expandByPoint(mesh.getVertexPosition(i,point).applyMatrix4(mesh.matrixWorld));
          }
        });
      }
      extents.set(clip,extent);
    }
    seek(0);
    fit(extents.get(clip));
  }
  function tick(now){
    const elapsed=Math.max(0,(now-started)/1000);
    const loop=clip.name==='Idle'||clip.name==='Move';
    seek(loop ? elapsed%clip.duration : Math.min(elapsed,clip.duration));
    if(!loop && elapsed>=clip.duration)pause();
    else frame=requestAnimationFrame(tick);
  }
  button.addEventListener('click',()=>{
    if(frame!==undefined){pause();return;}
    if(action.time>=clip.duration)seek(0);
    started=performance.now()-action.time*1000;
    button.textContent='Pause';
    frame=requestAnimationFrame(tick);
  });
  select.addEventListener('change',choose);
  timeline.addEventListener('input',()=>{pause();seek(timeline.valueAsNumber);});
  choose();
  return ()=>{
    pause();
    mixer.stopAllAction();
    mixer.uncacheRoot(model);
    row.remove();
  };
}

// The base GLB remains downloadable. The preview and fight share the same
// material overrides and URL values, including when switching during a clip.
function addVariants(stage,model,draw) {
  const row=document.createElement('div');
  row.className='model-variants';
  const yard=stage.closest('dialog')?.querySelector('[data-yard-link]:not([hidden])');
  const initial=yard?.href;
  function choice(title,entries) {
    const label=document.createElement('label');
    const control=document.createElement('select');
    for(const {id,label} of entries)control.add(new Option(label,String(id)));
    label.append(title,control);
    row.append(label);
    return control;
  }
  const region=choice('Region',beastRegions);
  const tier=choice('Tier',beastTiers);
  region.value='original';
  tier.value='1';
  function update() {
    applyBeastVariant(model,region.value,Number(tier.value));
    if(initial){
      const url=new URL(initial);
      if(region.value!=='original')url.searchParams.set('region',region.value);
      if(tier.value!=='1')url.searchParams.set('tier',tier.value);
      yard.href=url.href;
    }
    draw();
  }
  region.addEventListener('change',update);
  tier.addEventListener('change',update);
  const reset=document.createElement('button');
  reset.type='button';
  reset.textContent='Original';
  reset.setAttribute('aria-label','Restore original appearance');
  reset.addEventListener('click',()=>{
    region.value='original';
    tier.value='1';
    update();
  });
  row.append(reset);
  (stage.parentElement.querySelector('.model-playback')||stage).after(row);
  return ()=>{
    applyBeastVariant(model);
    row.remove();
  };
}
