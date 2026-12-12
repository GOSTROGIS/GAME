import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { slots } from './gear.mjs';

export async function pieces(){
  const {scene}=await new GLTFLoader().loadAsync('assets/gear.glb');
  return scene.children;
}

// The Blender pieces and the body share a mesh-local origin. The glTF inverse
// binds include the arena placement, but the game scales the outer scene again.
// Compose only the original placement, independent of animation or world scale.
export function fit(model, pieces) {
  let skin;
  model.traverse(o=>{if(!skin && o.isSkinnedMesh)skin=o;});
  if(!skin) throw Error('Missing gear rig');
  const rest=new T.Matrix4();
  for(let o=skin; o!==model; o=o.parent) rest.premultiply(o.matrix);
  const {bones,boneInverses}=skin.skeleton;
  const attachments=pieces.map(piece=>{
    const {bone,item}=piece.userData;
    const index=bones.findIndex(b=>b.name===T.PropertyBinding.sanitizeNodeName(bone));
    if(index<0) throw Error('Missing joint for '+item);
    const obj=piece.clone();
    obj.visible=false;
    obj.applyMatrix4(boneInverses[index].clone().multiply(rest));
    obj.traverse(m=>{if(m.isMesh){m.castShadow=true;m.frustumCulled=false;}});
    return {bone:bones[index],obj,item};
  });
  for(const slot of slots){
    for(const {id} of slot.items.slice(1)){
      if(!attachments.some(a=>a.item===id)) throw Error('Missing gear piece '+id);
    }
  }
  for(const {bone,obj} of attachments) bone.add(obj);
  return equipment=>{
    const visible=new Set(Object.values(equipment));
    for(const {obj,item} of attachments) obj.visible=visible.has(item);
  };
}

// One isolated pose, redrawn only on a change or turn. The yard keeps its
// own animated character, so canceling a preview never affects the fight.
export function preview(model, parts){
  const stand=clone(model);
  stand.scale.setScalar(1);
  stand.position.set(0,0,0);
  const apply=fit(stand,parts);
  const turntable=new T.Group();
  turntable.add(stand);
  stand.position.set(.05,-.735,0);
  const scene=new T.Scene();
  scene.add(turntable,new T.HemisphereLight(0xfef2d1,0x605648,1.9));
  const light=new T.DirectionalLight(0xffdfbf,2.4);
  light.position.set(-1,2,2);
  const rim=new T.DirectionalLight(0xbee3ed,3.4);
  rim.position.set(1,1,-2);
  scene.add(light,rim);
  const camera=new T.OrthographicCamera(-.35,.35,.35,-.35,.1,10);
  camera.position.set(0,.26,2);
  camera.lookAt(0,0,0);
  let renderer;
  return (canvas,equipment,yaw)=>{
    if(!renderer){
      renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
      renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
      renderer.toneMapping=T.ACESFilmicToneMapping;
      renderer.toneMappingExposure=1.2;
      const room=new RoomEnvironment();
      const pm=new T.PMREMGenerator(renderer);
      scene.environment=pm.fromScene(room,.032).texture;
      scene.environmentIntensity=.7;
      pm.dispose();
      room.dispose();
    }
    apply(equipment);
    const {clientWidth:w,clientHeight:h}=canvas;
    renderer.setSize(w,h,false);
    camera.right=.35*w/h;
    camera.left=-camera.right;
    camera.updateProjectionMatrix();
    turntable.rotation.y=yaw;
    renderer.render(scene,camera);
  };
}
