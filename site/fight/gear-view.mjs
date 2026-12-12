import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export async function pieces({file},digest){
  const {scene}=await new GLTFLoader().loadAsync('assets/'+file);
  if(digest&&scene.children.some(piece=>piece.userData.fit!==digest)) throw Error('Gear needs refitting for this model');
  return scene.children;
}

// The Blender pieces and the body share a mesh-local origin. The glTF inverse
// binds include the arena placement, but the game scales the outer scene again.
// Compose only the original placement, independent of animation or world scale.
export function fit(model, pieces, {slots}) {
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
export function preview(model, parts, fitting){
  const stand=clone(model);
  stand.scale.setScalar(1);
  stand.position.fromArray(fitting.center).negate();
  const apply=fit(stand,parts,fitting);
  return {stand,apply,span:fitting.span,dispose(){
    stand.traverse(o=>o.skeleton?.dispose());
  }};
}

// One WebGL context for all wearers. Never retain a departed opponent's rig.
export function turntable(){
  const turntable=new T.Group();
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
  return (canvas,{stand,apply,span},equipment,yaw)=>{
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
    const half=span*.5*Math.max(1,h/w);
    camera.top=half;
    camera.bottom=-half;
    camera.right=half*w/h;
    camera.left=-camera.right;
    camera.updateProjectionMatrix();
    turntable.rotation.y=yaw;
    turntable.add(stand);
    try{ renderer.render(scene,camera); }finally{ turntable.remove(stand); }
  };
}
