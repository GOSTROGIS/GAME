import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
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
  const {scene: model} = await new GLTFLoader().parseAsync(bytes,'');
  const geometries=new Set(),materials=new Set(),textures=new Set();
  model.traverse(o=>{
    if (o.geometry) geometries.add(o.geometry);
    for (const m of [o.material].flat().filter(Boolean)) {
      materials.add(m);
      for (const v of Object.values(m)) if (v?.isTexture) textures.add(v);
    }
  });
  let renderer,controls,observer;
  const dispose=()=>{
    observer?.disconnect(); controls?.dispose();
    for(const t of textures){t.dispose();t.source?.data?.close?.();}
    for(const m of materials)m.dispose();
    for(const g of geometries)g.dispose();
    if(renderer){renderer.dispose();renderer.forceContextLoss();renderer.domElement.remove();}
  };
  if(signal.aborted){dispose();signal.throwIfAborted();}
  signal.addEventListener('abort',dispose,{once:true});
  try {
    renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});
    renderer.setPixelRatio(Math.min(devicePixelRatio,2));
    renderer.toneMapping=THREE.ACESFilmicToneMapping;
    stage.append(renderer.domElement);
    const scene=new THREE.Scene();
    scene.background=new THREE.Color(0x29292c);
    const bounds=new THREE.Box3().setFromObject(model,true);
    const center=bounds.getCenter(new THREE.Vector3());
    const span=bounds.getSize(new THREE.Vector3()).length()||1;
    const camera=new THREE.PerspectiveCamera(32,1,span*.008,span*30);
    camera.position.copy(center).add(new THREE.Vector3(.24,.17,1).normalize().multiplyScalar(span*1.85));
    scene.add(model,new THREE.HemisphereLight(0xfff4de,0x83818b,2));
    const light=new THREE.DirectionalLight(0xffe7bc,2.8);
    light.position.set(-2,3,4);scene.add(light);
    controls=new OrbitControls(camera,renderer.domElement);
    controls.target.copy(center);controls.enablePan=false;controls.minDistance=span*.35;controls.maxDistance=span*5;
    const draw=()=>renderer.render(scene,camera);
    const resize=()=>{
      const width=stage.clientWidth,height=stage.clientHeight;
      renderer.setSize(width,height,false);camera.aspect=width/Math.max(1,height);camera.updateProjectionMatrix();draw();
    };
    controls.addEventListener('change',draw);controls.update();controls.saveState();
    observer=new ResizeObserver(resize);observer.observe(stage);resize();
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
