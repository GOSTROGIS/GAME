import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// Each disk, plume or seal has a stem at the origin of its Blender mesh.
// Place that stem on the measured surface and orient its face outwards.
export function pinPieces(templates,fitting,digest){
  if(digest!==fitting.digest)throw Error('Re-measure the sockets for '+fitting.name);
  const parts=[];
  for(const source of templates){
    const {item,slot}=source.userData;
    const mounts=fitting.sockets[slot];
    if(!mounts?.length||!fitting.slots.find(s=>s.key===slot)?.items.some(i=>i.id===item))
      throw Error('Unknown fastening '+item);
    source.traverse(o=>{
      if(o.material?.name==='March enamel'||o.material?.name==='March velvet'){
        o.material.color.setHex(fitting.enamel);
        if(o.material.name==='March velvet')o.material.color.multiplyScalar(.38);
      }
    });
    for(const [bone,x,y,z,radius,yaw,pitch] of mounts){
      const piece=source.clone();
      piece.userData={item,bone,fit:digest};
      piece.position.set(x,y,z);
      piece.rotation.set(-pitch,yaw,0,'YXZ');
      piece.scale.setScalar(radius);
      piece.updateMatrix();
      parts.push(piece);
    }
  }
  return parts;
}

export async function pieces(fitting,digest){
  const {file}=fitting;
  const {scene}=await new GLTFLoader().loadAsync(new URL('assets/'+file,import.meta.url).href);
  // Vesper's bundled model is verified against the local bytes at build time.
  if(fitting.sockets)return pinPieces(scene.children,fitting,fitting.local&&digest===undefined?fitting.digest:digest);
  if(digest&&scene.children.some(piece=>piece.userData.fit!==digest)) throw Error('Gear needs refitting for this model');
  return scene.children;
}

// The Blender pieces and the body share a mesh-local origin. The glTF inverse
// binds include the arena placement, but the game scales the outer scene again.
// Compose only the original placement, independent of animation or world scale.
export function fit(model, pieces, {slots,sockets,span}) {
  let skin;
  model.traverse(o=>{if(!skin && o.isSkinnedMesh)skin=o;});
  if(!skin) throw Error('Missing gear rig');
  const rest=new T.Matrix4();
  // Shared pins already include the skinned mesh placement in their measurements.
  if(!sockets)for(let o=skin; o!==model; o=o.parent)rest.premultiply(o.matrix);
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
  let shell;
  const apply=equipment=>{
    const type=equipment.armour??'original';
    if(type!==(shell?.type??'original')){
      shell?.dispose();
      shell=type==='original'?undefined:clad(model,type,span);
    }
    const visible=new Set(slots.map(({key})=>equipment[key]));
    for(const {obj,item} of attachments) obj.visible=visible.has(item);
  };
  apply.dispose=()=>shell?.dispose();
  return apply;
}

// One isolated pose, redrawn only on a change or turn. The yard keeps its
// own animated character, so canceling a preview never affects the fight.
export function preview(model, parts, fitting){
  const stand=clone(model);
  stand.scale.setScalar(1);
  stand.position.fromArray(fitting.center).negate();
  const apply=fit(stand,parts,fitting);
  return {stand,apply,span:fitting.span,facing:fitting.yaw??0,dispose(){
    apply.dispose();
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
  return (canvas,{stand,apply,span,facing},equipment,yaw)=>{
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
    turntable.rotation.y=yaw-facing;
    turntable.add(stand);
    try{ renderer.render(scene,camera); }finally{ turntable.remove(stand); }
  };
}

// Project the weave in bind space. Unlike a screen-space texture it follows
// the wearer's turns and bends, even on pieces without UVs.
const finishes={
  silk:{colour:0x381e38,metal:.13,rough:.59,thickness:.002,pattern:`
    vec2 quilt=abs(fract(vec2(p.x+p.y,p.x-p.y)*8.0)-0.5);
    float cord=max(quilt.x,quilt.y);
    dye*=1.12-0.64*cord;
    dye=mix(dye,brass,0.35*stripe(cord-0.46,0.018));
    dye=mix(dye,brass,0.52*stripe(length(quilt)-0.12,0.025));`},
  hide:{colour:0x542519,metal:.06,rough:.76,thickness:.004,pattern:`
    vec2 panel=fract(p*vec2(5.0,8.0))-0.5;
    float seam=abs(panel.y);
    dye*=0.98+0.22*panel.y-0.56*stripe(seam-0.49,0.03);
    float stitch=stripe(seam-0.38,0.014)*stripe(fract(panel.x*6.0)-0.5,0.32);
    dye=mix(dye,brass,0.64*stitch);
    dye=mix(dye,brass,stripe(length(panel*vec2(1.6,1.0)-vec2(0.0,0.26)),0.054));`},
  mail:{colour:0x37494c,metal:.61,rough:.42,thickness:.005,pattern:`
    vec2 tile=p*vec2(29.0,42.0);
    vec2 a=fract(tile)-0.5;
    vec2 b=fract(tile+0.5)-0.5;
    float links=max(stripe(length(a)-0.38,0.078),stripe(length(b)-0.38,0.078));
    dye*=0.46+links*1.26;
    dye=mix(dye,brass,0.56*stripe(fract(p.y*5.0)-0.5,0.027));`},
  plate:{colour:0x37445c,metal:.72,rough:.32,thickness:.008,pattern:`
    float flange=fract((p.y-0.28*abs(p.x))*7.0);
    float rib=abs(fract(p.x*8.0+0.5)-0.5);
    dye*=0.72+flange*0.57+0.45*stripe(rib,0.1);
    dye*=1.0-0.84*stripe(flange-0.04,0.035);
    dye=mix(dye,brass,max(stripe(flange-0.11,0.029),stripe(length(vec2(rib,flange-0.23)),0.042)));`}
};
function finish(type,span,map){
  const {colour,metal,rough,thickness,pattern}=finishes[type];
  const material=new T.MeshStandardMaterial({name:'Sill Yard '+type,map,color:colour,roughness:rough,metalness:metal});
  material.customProgramCacheKey=()=>type;
  material.onBeforeCompile=shader=>{
    shader.uniforms.armourSpan={value:span};
    shader.vertexShader='varying vec3 weave; uniform float armourSpan;\n'+shader.vertexShader.replace(
      '#include <begin_vertex>',`
      weave=position/armourSpan;
      vec3 transformed=position+normal*armourSpan*${thickness};
    `);
    shader.fragmentShader=`
      varying vec3 weave;
      float stripe(float x,float width){
        float edge=min(0.1,0.5*fwidth(x)+0.001);
        return 1.0-smoothstep(width-edge,width+edge,abs(x));
      }
    `+shader.fragmentShader.replace('#include <color_fragment>',`
      vec3 dye=diffuse;
      vec3 brass=vec3(0.46,0.23,0.08);
      vec2 p=weave.xy+vec2(0.37,0.13)*weave.z;
      ${pattern}
      #ifdef USE_MAP
        // Retain garment wear, folds and the artist's painted shadows.
        float wear=dot(sampledDiffuseColor.rgb,vec3(0.299,0.587,0.114));
        dye*=0.36+1.1*sqrt(wear);
      #endif
      diffuseColor.rgb=dye;
    `);
  };
  return material;
}

// Reuse the authored weights and bind matrices instead of guessing a chest
// radius. Keep face, hands, props and loose hair on their original meshes.
export function clad(model,type,span){
  const materials=new Map();
  const layers=[];
  model.traverse(source=>{
    if(!source.isSkinnedMesh)return;
    const {geometry,skeleton}=source;
    // Leave applied ornament, fastenings and straps outside the new cloth.
    if(/harness|tarnish|brass|gilt|gold|filigree|oxblood|stud|buckle|strap|jewel|tassel|pearl|button|thread|lace trim|silver trim/i.test(source.material.name))return;
    const {position,normal,skinIndex,skinWeight}=geometry.attributes;
    if(!position||!normal||!skinIndex||!skinWeight)return;
    const torso=/^(spine|chest|body|torso|shell|back|boiler|pelvis|hips|mantle|clavicle|upper_arm|arm|sleeve|split_torso|[lr]_upper)/i;
    const targets=skeleton.bones.map(b=>torso.test(b.name));
    const covered=new Uint8Array(position.count);
    for(let i=0;i<position.count;i++){
      let amount=0;
      for(let j=0;j<4;j++)if(targets[skinIndex.getComponent(i,j)])amount+=skinWeight.getComponent(i,j);
      covered[i]=Number(amount>=.65);
    }
    const indices=[];
    const at=i=>geometry.index?geometry.index.getX(i):i;
    const n=geometry.index?.count??position.count;
    for(let i=0;i<n;i+=3){
      const a=at(i),b=at(i+1),c=at(i+2);
      if(covered[a]&&covered[b]&&covered[c])indices.push(a,b,c);
    }
    if(!indices.length)return;
    const surface=new T.BufferGeometry();
    for(const key of ['position','normal','skinIndex','skinWeight'])surface.setAttribute(key,geometry.attributes[key]);
    surface.setIndex(indices);
    const map=geometry.attributes.uv?source.material.map??null:null;
    if(map)surface.setAttribute('uv',geometry.attributes.uv);
    if(!materials.has(map))materials.set(map,finish(type,span,map));
    const layer=new T.SkinnedMesh(surface,materials.get(map));
    layer.bind(skeleton,source.bindMatrix);
    layer.frustumCulled=false;
    layers.push({source,layer});
  });
  for(const {source,layer} of layers)source.add(layer);
  return {type,layers,dispose(){
    for(const {layer} of layers){
      layer.removeFromParent();
      // Only the index belongs to us. The body still uses these buffers.
      for(const key of Object.keys(layer.geometry.attributes))layer.geometry.deleteAttribute(key);
      layer.geometry.dispose();
    }
    for(const material of materials.values())material.dispose();
  }};
}
