import * as T from 'three';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { weatherize } from './atmosphere/surface.mjs';

// Shared by every swaying or flowing prop. The atmosphere updates them each frame.
export const propUniforms={windTime:{value:0},windDir:{value:new T.Vector2(1,0)},windStrength:{value:0}};
// Bend a material's vertices with the wind, more towards the top of the prop.
function sway(material,stiffness=1){
  material.onBeforeCompile=shader=>{
    Object.assign(shader.uniforms,propUniforms);
    shader.vertexShader=shader.vertexShader
      .replace('#include <common>','#include <common>\nuniform float windTime,windStrength;uniform vec2 windDir;')
      .replace('#include <begin_vertex>',`#include <begin_vertex>
  {
    #ifdef USE_INSTANCING
      vec3 base=instanceMatrix[3].xyz;
    #else
      vec3 base=vec3(0.0);
    #endif
    float bend=max(transformed.y,0.0);bend*=bend*${(0.18/stiffness).toFixed(3)};
    float phase=windTime*1.7+base.x*.7+base.z*.9;
    float push=windStrength*.35+sin(phase)*.25+sin(phase*2.3)*.1;
    transformed.x+=windDir.x*push*bend;transformed.z+=windDir.y*push*bend;
  }`);
  };
  material.customProgramCacheKey=()=>'sway'+stiffness;
  return material;
}
// Molten flow: bright cracks moving along x over a dark crust.
// heat 1 runs molten; heat 0 is a cooled flow with only a few live seams.
function lavaMaterial(heat){
  return new T.ShaderMaterial({
    uniforms:{...propUniforms,heat:{value:heat}},fog:false,
    vertexShader:`varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}`,
    fragmentShader:`uniform float windTime,heat;varying vec2 vUv;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.0-2.0*f);return mix(mix(h(i),h(i+vec2(1,0)),u.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),u.x),u.y);}
float fbm(vec2 p){float v=0.0,a=.5;for(int i=0;i<5;i++){v+=a*n(p);p*=2.1;a*=.5;}return v;}
void main(){
  vec2 p=vUv*vec2(14.0,2.0);p.x-=windTime*.35;
  float f=fbm(p+fbm(p*1.7+windTime*.12));
  float crust=smoothstep(mix(.18,.42,heat),mix(.3,.62,heat),f);
  vec3 hot=mix(vec3(4.0,1.1,.18),vec3(6.5,3.2,.7),smoothstep(.2,.0,f))*mix(.35,1.0,heat);
  vec3 col=mix(hot,mix(vec3(.04,.035,.045),vec3(.05,.03,.025),heat),crust);
  gl_FragColor=vec4(col,1.0);
}`});
}

// Room shells: a raised slab with bevelled edges, weathered flagstones and
// rounded boulders or ruins around it. No hard 90° silhouettes: slabs are
// bevelled, rocks are noise-displaced spheres with smooth normals.
function rng(seed){let s=seed>>>0||1;return()=>((s=Math.imul(s^s>>>15,2246822519)+0x9e3779b9>>>0)/4294967296);}
function valueNoise(seed){
  const r=rng(seed),table=new Float32Array(256*256);
  for(let i=0;i<table.length;i++)table[i]=r();
  const at=(x,y)=>table[((y&255)<<8)|(x&255)];
  return (x,y)=>{
    const xi=Math.floor(x),yi=Math.floor(y),xf=x-xi,yf=y-yi,u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf);
    const a=at(xi,yi),b=at(xi+1,yi),c=at(xi,yi+1),d=at(xi+1,yi+1);
    return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v;
  };
}
function fbm(n,x,y,oct=5){let v=0,a=.5,f=1;for(let i=0;i<oct;i++){v+=a*n(x*f,y*f);f*=2.03;a*=.5;}return v;}

// Weathered flagstones: irregular stones from a tiling Voronoi pattern, with
// rounded, worn tops, soft mortar joints, grime, cracks and per-stone tint.
// Colour, roughness and a normal map all come from one height field.
// Building the field costs about a hundred million distance tests, a second
// or more on the main thread, and a dungeon floor rebuilds its room at every
// door. Keep the last few sets and reuse them. Kept textures are marked
// shared so room teardown does not free them. Older sets are freed here.
const stoneSets=new Map(),keptSets=6;
function flagstones(base,options={}){
  const key=JSON.stringify([new T.Color(base).getHex(),options]);
  let set=stoneSets.get(key);
  if(set)stoneSets.delete(key);
  else{
    set=drawFlagstones(base,options);
    for(const t of Object.values(set))t.userData.shared=true;
  }
  stoneSets.set(key,set);
  while(stoneSets.size>keptSets){
    const [oldest,old]=stoneSets.entries().next().value;
    stoneSets.delete(oldest);
    for(const t of Object.values(old))t.dispose();
  }
  return set;
}
function drawFlagstones(base,{seed=7,size=512,stones=7}={}){
  const n=valueNoise(seed),r=rng(seed+1);
  const pts=[];
  for(let j=0;j<stones;j++)for(let i=0;i<stones;i++)pts.push([(i+.15+r()*.7)/stones,(j+.15+r()*.7)/stones,.7+r()*.45,r()]);
  const height=new Float32Array(size*size),tint=new Float32Array(size*size),moss=new Float32Array(size*size);
  for(let y=0;y<size;y++)for(let x=0;x<size;x++){
    // Warp the lookup so joints wander instead of running straight.
    const u=x/size+(fbm(n,x/70,y/70,3)-.5)*.05,v=y/size+(fbm(n,x/70+40,y/70+40,3)-.5)*.05;
    let f1=9,f2=9,id=0;
    for(const [px,py,,k] of pts)for(let oy=-1;oy<=1;oy++)for(let ox=-1;ox<=1;ox++){
      const d=Math.hypot(u-px-ox,v-py-oy);
      if(d<f1){f2=f1;f1=d;id=k;}else if(d<f2)f2=d;
    }
    const edge=(f2-f1)*stones;
    const top=Math.min(1,edge/.22);
    const crown=Math.sin(top*Math.PI/2)**.6;
    const wear=fbm(n,x/34,y/34);
    const crack=Math.max(0,1-Math.abs(fbm(n,x/26+31,y/26+7,4)-.5)*30)*(fbm(n,x/110,y/110)>.6?1:0);
    const stone=pts.find(p=>p[3]===id);
    const k=y*size+x;
    height[k]=crown*(.6+wear*.4)-crack*.3;
    tint[k]=(stone?stone[2]:1)*(.72+wear*.45)*(.45+.55*crown)*(1-crack*.4);
    moss[k]=(1-top)*fbm(n,x/18+9,y/18+3,3);
  }
  const make=fill=>{
    const c=document.createElement('canvas');c.width=c.height=size;
    const ctx=c.getContext('2d'),img=ctx.createImageData(size,size);
    for(let k=0;k<size*size;k++)fill(img.data,k*4,k);
    ctx.putImageData(img,0,0);
    const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;return t;
  };
  const col=new T.Color(base),grime=new T.Color(0x2c2a24);
  const map=make((d,i,k)=>{
    const s=tint[k],m=moss[k]*.6,c=col.clone().multiplyScalar(s).lerp(grime,m);
    d[i]=Math.min(255,c.r*255);d[i+1]=Math.min(255,c.g*255);d[i+2]=Math.min(255,c.b*255);d[i+3]=255;
  });
  map.colorSpace=T.SRGBColorSpace;
  const roughnessMap=make((d,i,k)=>{const v=150+95*(1-height[k]*.7)+moss[k]*20;d[i]=d[i+1]=d[i+2]=Math.min(255,v);d[i+3]=255;});
  const normalMap=make((d,i,k)=>{
    const x=k%size,y=(k/size)|0,h=(xx,yy)=>height[((yy+size)%size)*size+((xx+size)%size)];
    const dx=(h(x+1,y)-h(x-1,y))*2.6,dy=(h(x,y+1)-h(x,y-1))*2.6;
    const l=Math.hypot(dx,dy,1);
    d[i]=(-dx/l*.5+.5)*255;d[i+1]=(-dy/l*.5+.5)*255;d[i+2]=(1/l*.5+.5)*255;d[i+3]=255;
  });
  return {map,roughnessMap,normalMap};
}

function roundedSlab(w,d,radius,depth){
  const s=new T.Shape(),x=w/2-radius,z=d/2-radius;
  s.moveTo(-x,-d/2);s.lineTo(x,-d/2);s.absarc(x,-z,radius,-Math.PI/2,0);
  s.lineTo(w/2,z);s.absarc(x,z,radius,0,Math.PI/2);
  s.lineTo(-x,d/2);s.absarc(-x,z,radius,Math.PI/2,Math.PI);
  s.lineTo(-w/2,-z);s.absarc(-x,-z,radius,Math.PI,Math.PI*1.5);
  const g=new T.ExtrudeGeometry(s,{depth,bevelEnabled:true,bevelThickness:.12,bevelSize:.22,bevelSegments:6,curveSegments:24});
  g.rotateX(Math.PI/2);g.translate(0,0,0);
  // Planar UVs in world units so the flagstones keep their size on any room.
  const p=g.attributes.position,uv=g.attributes.uv;
  for(let i=0;i<p.count;i++)uv.setXY(i,p.getX(i)/6,p.getZ(i)/6);
  g.computeVertexNormals();
  return g;
}
function boulder(r,seed,squash=.6){
  // Shared vertices give smooth shading instead of flat facets.
  const g=mergeVertices(new T.IcosahedronGeometry(1,5).deleteAttribute('normal').deleteAttribute('uv')),n=valueNoise(seed),p=g.attributes.position,v=new T.Vector3();
  for(let i=0;i<p.count;i++){
    v.fromBufferAttribute(p,i);
    const k=1+(fbm(n,v.x*2+5,v.z*2+v.y*1.3+9,4)-.5)*.55;
    v.multiplyScalar(r*k);v.y*=squash;
    p.setXYZ(i,v.x,v.y,v.z);
  }
  g.computeVertexNormals();
  return g;
}
function lamp(scene,color,x,z,lights){
  const post=new T.Mesh(new T.CylinderGeometry(.06,.09,1.5,14),weatherize(new T.MeshStandardMaterial({color:0x2d2622,roughness:.6,metalness:.4})));
  post.position.set(x,.75,z);post.castShadow=true;scene.add(post);
  const cage=new T.Mesh(new T.CylinderGeometry(.14,.16,.3,12,1,true),new T.MeshStandardMaterial({color:0x6b5338,metalness:.8,roughness:.35,side:T.DoubleSide}));
  cage.position.set(x,1.62,z);scene.add(cage);
  const glow=new T.Mesh(new T.SphereGeometry(.1,18,12),new T.MeshBasicMaterial({color:new T.Color(color).multiplyScalar(4),toneMapped:true}));
  glow.position.set(x,1.62,z);scene.add(glow);
  const light=new T.PointLight(color,6,7,1.6);light.position.set(x,1.62,z);scene.add(light);
  lights.push(light);
}
function wreck(scene,x,z,seed){
  const r=rng(seed),wood=weatherize(new T.MeshStandardMaterial({color:0x3a302a,roughness:.92}));
  for(let i=-5;i<=5;i++){
    const h=1.1+r()*.6+Math.abs(i)*.06,lean=(r()-.5)*.25;
    const curve=new T.CatmullRomCurve3([
      new T.Vector3(x+i*.32,-.2,z+.6),new T.Vector3(x+i*.32+lean*.4,h*.5,z+.15),new T.Vector3(x+i*.32+lean,h,z-.5)
    ]);
    const rib=new T.Mesh(new T.TubeGeometry(curve,20,.05+r()*.02,8),wood);
    rib.castShadow=true;scene.add(rib);
  }
  const keel=new T.Mesh(new T.CapsuleGeometry(.09,3.4,6,12),wood);
  keel.rotation.z=Math.PI/2;keel.position.set(x,.02,z+.6);scene.add(keel);
}

// Build the room for a style. Returns {root, lights, halfSize}.
export function buildRoom(style,preset,half={x:8,z:5.5},openings=[]){
  const root=new T.Group(),lights=[];
  const tex=flagstones(preset.ground.color,{seed:style.length*31});
  const floorMat=weatherize(new T.MeshStandardMaterial({...tex,roughness:1,metalness:0,normalScale:new T.Vector2(1.1,1.1)}));
  const slab=new T.Mesh(roundedSlab(half.x*2+1.2,half.z*2+1.2,1.1,.6),floorMat);
  slab.position.y=-.12;slab.receiveShadow=true;root.add(slab);
  // Rocks sit darker than the floor; on a pale salt floor they need to drop further to read as stone.
  const groundColor=new T.Color(preset.ground.color),pale=groundColor.r*.3+groundColor.g*.59+groundColor.b*.11>.55;
  const rockMat=weatherize(new T.MeshStandardMaterial({color:groundColor.clone().multiplyScalar(pale?.34:.55),roughness:.95}));
  const r=rng(style.length*97);
  // A ring of boulders beyond the slab edge, kept outside the fighting area.
  for(let i=0;i<34;i++){
    const a=i/34*Math.PI*2,ex=Math.cos(a),ez=Math.sin(a);
    const k=1/Math.max(Math.abs(ex)/(half.x+2.2),Math.abs(ez)/(half.z+2.2));
    if(ez>.3&&Math.abs(ex)<.8&&style==='coast')continue;
    // Leave the doorways of a dungeon room clear of boulders.
    if(openings.some(o=>Math.hypot(ex*k-o.x,ez*k-o.z)<3.2))continue;
    const rock=new T.Mesh(boulder(.45+r()*.9,i*13+style.length),rockMat);
    rock.position.set(ex*k+(r()-.5)*.8,-.1,ez*k+(r()-.5)*.8);rock.rotation.y=r()*6;
    rock.castShadow=rock.receiveShadow=true;root.add(rock);
  }
  const lamps=[[-half.x+.6,-half.z+.6],[half.x-.6,-half.z+.6],[-half.x+.6,half.z-.6],[half.x-.6,half.z-.6]];
  for(const [x,z] of lamps)lamp(root,preset.light.lamp,x,z,lights);
  if(style==='coast'){
    wreck(root,-4.5,-half.z-2.6,3);
    wreck(root,4.2,-half.z-3.1,9);
    const ice=weatherize(new T.MeshPhysicalMaterial({color:0xcfe6f2,roughness:.12,transmission:.35,thickness:.4,clearcoat:1,clearcoatRoughness:.08}));
    // Ice only where the region's sea freezes.
    for(let i=0;i<(preset.features.floes?9:0);i++){
      const floe=new T.Mesh(boulder(.7+r()*1.1,i*7+3,.16),ice);
      floe.position.set((r()-.5)*24,-.02,half.z+2.5+r()*5);floe.receiveShadow=true;root.add(floe);
    }
  }
  const extra=props[style]?.(root,lights,preset,half,r)??{};
  if(preset.features.shrines)for(const [x,z,turn] of [[-half.x-1.6,-half.z+1.2,.5],[half.x+1.5,-half.z+.4,-.4]])shrine(root,lights,x,z,turn);
  if(!preset.water.present){
    // Land beyond the slab, darker and rougher than the fighting floor.
    const outer=flagstones(new T.Color(preset.ground.color).multiplyScalar(.6).getStyle(),{seed:style.length*53,stones:4});
    for(const t of Object.values(outer))t.repeat.set(10,10);
    const land=new T.Mesh(new T.PlaneGeometry(90,70),weatherize(new T.MeshStandardMaterial({...outer,roughness:1})));
    land.rotation.x=-Math.PI/2;land.position.y=-.34;land.receiveShadow=true;root.add(land);
  }
  return {root,lights,halfSize:half,...extra};
}

function glowLight(root,lights,color,x,y,z,power=6,range=8){
  const light=new T.PointLight(color,power,range,1.6);light.position.set(x,y,z);root.add(light);lights.push(light);return light;
}
const emissive=(color,k=4)=>new T.MeshBasicMaterial({color:new T.Color(color).multiplyScalar(k)});

// A road shrine: an iron halo hung upside down from a bracket, a votive
// candle at its foot. The halo sags under its own weight; nothing floats.
function shrine(root,lights,x,z,turn){
  const iron=new T.MeshStandardMaterial({color:0x25201f,metalness:.85,roughness:.45});
  const wood=weatherize(new T.MeshStandardMaterial({color:0x332822,roughness:.9}));
  const g=new T.Group();g.position.set(x,0,z);g.rotation.y=turn;
  const post=new T.Mesh(new T.CylinderGeometry(.09,.12,2.4,14),wood);post.position.y=1.1;post.castShadow=true;g.add(post);
  const arm=new T.Mesh(new T.CapsuleGeometry(.05,.7,4,10),wood);arm.rotation.z=Math.PI/2;arm.position.set(.38,2.15,0);g.add(arm);
  const chain=new T.Mesh(new T.CylinderGeometry(.012,.012,.32,6),iron);chain.position.set(.68,1.98,0);g.add(chain);
  // Inverted: the open gap of the ring faces down, the crown points at the ground.
  const halo=new T.Mesh(new T.TorusGeometry(.26,.03,10,40,Math.PI*1.7),iron);
  halo.position.set(.68,1.56,0);halo.rotation.z=-Math.PI/2-Math.PI*.15;halo.castShadow=true;g.add(halo);
  for(let i=0;i<7;i++){
    const a=-Math.PI*.35-i/6*Math.PI*1.3,spike=new T.Mesh(new T.ConeGeometry(.025,.16,8),iron);
    spike.position.set(.68+Math.cos(a)*.31,1.56+Math.sin(a)*.31,0);spike.rotation.z=a-Math.PI/2;g.add(spike);
  }
  const wax=new T.Mesh(new T.CylinderGeometry(.05,.06,.22,10),new T.MeshStandardMaterial({color:0xd9ccb0,roughness:.6}));
  wax.position.set(.25,.11,.12);g.add(wax);
  const flame=new T.Mesh(new T.SphereGeometry(.035,8,6),emissive(0xffa04a,6));flame.scale.y=1.8;flame.position.set(.25,.28,.12);g.add(flame);
  root.add(g);
  const p=new T.Vector3(.25,.4,.12).applyAxisAngle(new T.Vector3(0,1,0),turn).add(g.position);
  glowLight(root,lights,0xffa04a,p.x,p.y,p.z,2.2,3.5);
}

const props={
  plateau(root,lights,preset,half,r){
    const stone=weatherize(new T.MeshStandardMaterial({color:new T.Color(preset.ground.color).multiplyScalar(.75),roughness:.95}));
    // Cairns: stones stacked by hand, each resting on the one below.
    for(const [x,z] of [[-half.x-2.6,-1.5],[half.x+2.4,1.8],[-3.2,-half.z-2.8],[4.6,-half.z-2.2],[-half.x-1.8,half.z+1.6]]){
      let y=-.1;
      for(let k=0;k<4+Math.floor(r()*3);k++){
        const s=.55-k*.08,b=new T.Mesh(boulder(s,k*17+x*3,.6),stone);
        y+=s*.55;b.position.set(x+(r()-.5)*.08,y,z+(r()-.5)*.08);b.rotation.y=r()*6;b.castShadow=true;root.add(b);y+=s*.45;
      }
    }
    // Standing stones lean a little, set deep in the turf.
    for(let i=0;i<6;i++){
      const a=-Math.PI*.15-i/5*Math.PI*.7,dist=half.x+5+r()*3;
      const g=new T.CylinderGeometry(.35,.55,2.6+r()*1.6,9,4);g.translate(0,1.2,0);
      const p=g.attributes.position;for(let k=0;k<p.count;k++)p.setX(k,p.getX(k)*.55);
      g.computeVertexNormals();
      const m=new T.Mesh(mergeVertices(g),stone);m.position.set(Math.cos(a)*dist,-.3,Math.sin(a)*dist*.8);
      m.rotation.set((r()-.5)*.12,r()*6,(r()-.5)*.12);m.castShadow=true;root.add(m);
    }
    const grass=sway(new T.MeshStandardMaterial({color:0x8d8460,roughness:.9}),1.2);
    const geo=new T.ConeGeometry(.02,.5,4,3);geo.translate(0,.25,0);
    const tufts=new T.InstancedMesh(geo,grass,1400),m=new T.Matrix4(),q=new T.Quaternion(),e=new T.Euler();
    let i=0;
    while(i<1400){
      const x=(r()-.5)*40,z=(r()-.5)*30;
      if(Math.abs(x)<half.x+.9&&Math.abs(z)<half.z+.9)continue;
      e.set((r()-.5)*.5,r()*6,(r()-.5)*.5);
      m.compose(new T.Vector3(x,-.32,z),q.setFromEuler(e),new T.Vector3(1,.5+r()*1.1,1));
      tufts.setMatrixAt(i,m);tufts.setColorAt(i,new T.Color().setHSL(.11+r()*.04,.22+r()*.12,.32+r()*.18));i++;
    }
    root.add(tufts);
    return {};
  },
  bog(root,lights,preset,half,r){
    const reed=sway(new T.MeshStandardMaterial({color:0x6b7341,roughness:.85}),.8);
    const geo=new T.ConeGeometry(.035,1,5,4);geo.translate(0,.5,0);
    const reeds=new T.InstancedMesh(geo,reed,900),m=new T.Matrix4(),q=new T.Quaternion(),e=new T.Euler();
    let i=0;
    while(i<900){
      const x=(r()-.5)*36,z=(r()-.5)*26;
      if(Math.abs(x)<half.x+1&&Math.abs(z)<half.z+1)continue;
      const h=.6+r()**2*1.6;
      e.set((r()-.5)*.25,r()*6,(r()-.5)*.25);
      m.compose(new T.Vector3(x,-.1,z),q.setFromEuler(e),new T.Vector3(1,h,1));
      reeds.setMatrixAt(i,m);reeds.setColorAt(i,new T.Color().setHSL(.16+r()*.06,.35,.25+r()*.2));
      i++;
    }
    reeds.castShadow=true;root.add(reeds);
    const wood=weatherize(new T.MeshStandardMaterial({color:0x3e2f24,roughness:.9}));
    for(const [x,z] of [[-half.x-1.4,-2],[-half.x-1.6,2.4],[half.x+1.5,-1.4],[half.x+1.2,2.8],[-3,-half.z-1.5],[3.5,half.z+1.4]]){
      const h=1+r()*1.3,pile=new T.Mesh(new T.CylinderGeometry(.13,.17,h,12),wood);
      pile.position.set(x,h/2-.3,z);pile.rotation.z=(r()-.5)*.3;pile.castShadow=true;root.add(pile);
      const band=new T.Mesh(new T.TorusGeometry(.16,.025,8,20),new T.MeshStandardMaterial({color:0x8a6a42,metalness:.8,roughness:.4}));
      band.rotation.x=Math.PI/2;band.position.set(x,h*.7-.3,z);root.add(band);
    }
    return {life:'lanternflies'};
  },
  abbey(root,lights,preset,half,r){
    const stone=weatherize(new T.MeshStandardMaterial({color:0x4a4853,roughness:.9}));
    for(let i=-3;i<=3;i++){
      const x=i*2.6,z=-half.z-1.6;
      for(const s of [-1,1]){
        const col=new T.Mesh(new T.CylinderGeometry(.26,.32,3.4,20),stone);col.position.set(x+s*1.05,1.7-.1,z);col.castShadow=true;root.add(col);
        const base=new T.Mesh(new RoundedBoxGeometry(.8,.35,.8,3,.08),stone);base.position.set(x+s*1.05,.05,z);root.add(base);
      }
      const arch=new T.Mesh(new T.TorusGeometry(1.05,.22,14,32,Math.PI),stone);arch.position.set(x,3.3,z);arch.castShadow=true;root.add(arch);
    }
    // A rose window behind the arcade, lit from within.
    const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');
    g.translate(256,256);
    const hues=['#3b6fd8','#c7352c','#e2b23a','#2f9e7c','#7c3fb0'];
    for(let ring=5;ring>=1;ring--)for(let k=0;k<ring*6;k++){
      g.save();g.rotate(k/(ring*6)*Math.PI*2);g.fillStyle=hues[(k+ring)%hues.length];
      g.beginPath();g.ellipse(0,-ring*40,16+ring*2,22+ring*3,0,0,Math.PI*2);g.fill();g.restore();
    }
    g.strokeStyle='#1a1410';g.lineWidth=10;for(let ring=1;ring<=6;ring++){g.beginPath();g.arc(0,0,ring*40,0,Math.PI*2);g.stroke();}
    const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;
    const rose=new T.Mesh(new T.CircleGeometry(2.4,64),new T.MeshBasicMaterial({map:tex,color:new T.Color(2.2,2.2,2.2)}));
    rose.position.set(0,4.6,-half.z-4.2);root.add(rose);
    glowLight(root,lights,0x9fb4ff,0,3.8,-half.z-2.6,10,12);
    const wax=new T.MeshStandardMaterial({color:0xe9dcc0,roughness:.6});
    for(let i=0;i<26;i++){
      const x=(r()-.5)*half.x*2,z=-half.z-.55-r()*.4,h=.15+r()*.35;
      const candle=new T.Mesh(new T.CylinderGeometry(.04,.045,h,10),wax);candle.position.set(x,h/2,z);root.add(candle);
      const flame=new T.Mesh(new T.SphereGeometry(.035,8,6),emissive(0xffb35a,6));flame.scale.y=1.8;flame.position.set(x,h+.05,z);root.add(flame);
    }
    return {life:'moths'};
  },
  kiln(root,lights,preset,half,r){
    const heat=preset.features.lava;
    const brick=weatherize(new T.MeshStandardMaterial({color:0x5a3a30,roughness:.9}));
    for(const [x,z,h] of [[-6,-half.z-3,9],[-1.5,-half.z-4.2,12],[4.5,-half.z-3.4,10],[9,-half.z-1.5,7]]){
      const pts=[];for(let i=0;i<=10;i++){const t=i/10;pts.push(new T.Vector2(.9-.35*t+.06*Math.sin(t*9),t*h));}
      const stack=new T.Mesh(new T.LatheGeometry(pts,28),brick);stack.position.set(x,-.2,z);stack.castShadow=true;root.add(stack);
      const lip=new T.Mesh(new T.TorusGeometry(.58,.12,10,28),brick);lip.rotation.x=Math.PI/2;lip.position.set(x,h-.2,z);root.add(lip);
    }
    // Furnace mouths along the back wall glow through the haze.
    for(const x of [-5,0,5]){
      const mouth=new T.Mesh(new T.CircleGeometry(.85,40,0,Math.PI),heat>.3?emissive(0xff6a20,.4+4.6*heat):new T.MeshStandardMaterial({color:0x0b0909,roughness:1}));
      mouth.position.set(x,0,-half.z-1.4);root.add(mouth);
      const hood=new T.Mesh(new T.TorusGeometry(.95,.22,12,30,Math.PI),brick);hood.position.set(x,0,-half.z-1.42);root.add(hood);
      if(heat>.3)glowLight(root,lights,0xff6a20,x,.8,-half.z-.8,9*heat,8);
    }
    // A channel of molten slag crossing in front of the room.
    const lava=new T.Mesh(new T.PlaneGeometry(40,1.6,1,1),lavaMaterial(heat));
    lava.rotation.x=-Math.PI/2;lava.position.set(0,-.2,half.z+2.3);root.add(lava);
    for(let x=-16;x<=16;x+=5.5)glowLight(root,lights,0xff5a14,x,.5,half.z+2.3,.6+4.4*heat,6);
    const slag=new T.MeshStandardMaterial({color:0x1c1714,roughness:.7,metalness:.2});
    for(let i=0;i<10;i++){
      const heap=new T.Mesh(new T.ConeGeometry(.8+r()*1.4,.8+r()*1.6,24,4),slag);
      heap.position.set((r()<.5?-1:1)*(half.x+2+r()*4),-.1,(r()-.5)*14);root.add(heap);
    }
    return {life:'wisps'};
  },
  coast(){return {life:'wisps'};},
  salt(root,lights,preset,half,r){
    const mesa=new T.MeshStandardMaterial({color:0xb79a7c,roughness:1});
    for(let i=0;i<7;i++){
      const g=new T.CylinderGeometry(3+r()*5,4+r()*6,3+r()*5,9,3);
      const p=g.attributes.position;for(let k=0;k<p.count;k++)p.setX(k,p.getX(k)*(1+(r()-.5)*.25));
      g.computeVertexNormals();
      const m=new T.Mesh(g,mesa);m.position.set(-36+i*12+(r()-.5)*4,0,-38-r()*6);root.add(m);
    }
    const salt=new T.MeshStandardMaterial({color:0xf3efe6,roughness:.5});
    for(let i=0;i<14;i++){
      const h=.4+r()*1.8,pillar=new T.Mesh(new T.CylinderGeometry(.12+r()*.2,.3+r()*.25,h,9,3),salt);
      pillar.position.set((r()<.5?-1:1)*(half.x+1.5+r()*6),h/2-.15,(r()-.5)*16);pillar.castShadow=true;root.add(pillar);
    }
    return {life:'none'};
  },
  city(root,lights,preset,half,r){
    const wall=weatherize(new T.MeshStandardMaterial({color:0x4a4038,roughness:.92}));
    const lit=emissive(0xffb460,3.2),dark=new T.MeshStandardMaterial({color:0x101214,roughness:.3,metalness:.6});
    for(let i=0;i<6;i++){
      const w=3+r()*2,h=4+r()*4,x=-13+i*5.2,z=-half.z-3.2-r()*1.2;
      const house=new T.Mesh(new RoundedBoxGeometry(w,h,3,3,.15),wall);house.position.set(x,h/2-.2,z);house.castShadow=true;root.add(house);
      const roof=new T.Mesh(new T.ConeGeometry(w*.75,1.6+r(),4),new T.MeshStandardMaterial({color:0x2a2726,roughness:.8}));
      roof.rotation.y=Math.PI/4;roof.position.set(x,h+.5,z);root.add(roof);
      for(let row=0;row<Math.floor(h/1.6);row++)for(let k=0;k<2;k++){
        const pane=new T.Mesh(new RoundedBoxGeometry(.55,.8,.06,2,.04),r()<.55?lit:dark);
        pane.position.set(x-w/4+k*w/2,1.1+row*1.6,z+1.52);root.add(pane);
      }
    }
    const grate=new T.MeshStandardMaterial({color:0x1d1d1d,metalness:.8,roughness:.4});
    for(const [x,z] of [[-3,1.5],[4,-2.2]]){
      for(let k=-3;k<=3;k++){const bar=new T.Mesh(new T.CapsuleGeometry(.025,.8,4,8),grate);bar.rotation.x=Math.PI/2;bar.position.set(x+k*.11,.01,z);root.add(bar);}
    }
    return {life:'moths'};
  }
};
