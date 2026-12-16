import * as T from 'three';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { weatherize } from './atmosphere/surface.mjs';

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
function flagstones(base,{seed=7,size=512,stones=7}={}){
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
export function buildRoom(style,preset,half={x:8,z:5.5}){
  const root=new T.Group(),lights=[];
  const tex=flagstones(preset.ground.color,{seed:style.length*31});
  const floorMat=weatherize(new T.MeshStandardMaterial({...tex,roughness:1,metalness:0,normalScale:new T.Vector2(1.1,1.1)}));
  const slab=new T.Mesh(roundedSlab(half.x*2+1.2,half.z*2+1.2,1.1,.6),floorMat);
  slab.position.y=-.12;slab.receiveShadow=true;root.add(slab);
  const rockMat=weatherize(new T.MeshStandardMaterial({color:new T.Color(preset.ground.color).multiplyScalar(.55),roughness:.95}));
  const r=rng(style.length*97);
  // A ring of boulders beyond the slab edge, kept outside the fighting area.
  for(let i=0;i<34;i++){
    const a=i/34*Math.PI*2,ex=Math.cos(a),ez=Math.sin(a);
    const k=1/Math.max(Math.abs(ex)/(half.x+2.2),Math.abs(ez)/(half.z+2.2));
    if(ez>.3&&Math.abs(ex)<.8&&style==='coast')continue;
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
    for(let i=0;i<9;i++){
      const floe=new T.Mesh(boulder(.7+r()*1.1,i*7+3,.16),ice);
      floe.position.set((r()-.5)*24,-.02,half.z+2.5+r()*5);floe.receiveShadow=true;root.add(floe);
    }
  }
  return {root,lights,halfSize:half};
}
