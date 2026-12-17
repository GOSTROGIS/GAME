// Builds an artifact's 3D model from its look recipe: a body, its fittings,
// the material with its wear, and the effect it gives off. Shapes are lathed
// or rounded with enough segments that no edge reads as a hard facet.
import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const lathe=(points,segments=48)=>new T.LatheGeometry(points.map(([x,y])=>new T.Vector2(x,y)),segments);

function bodyGeometry(body,[w,h]){
  switch(body){
    case 'torus':return new T.TorusGeometry(w*.5,h*.5,24,64);
    case 'cylinder':return new T.CylinderGeometry(w*.5,w*.5,h,40,1);
    case 'disc':return new T.CylinderGeometry(w*.5,w*.5,Math.max(h,.04),48,1);
    case 'box':return new RoundedBoxGeometry(w,h,w*.75,4,Math.min(w,h)*.08);
    case 'slab':return new RoundedBoxGeometry(w,h,w*.18,4,w*.05);
    case 'sphere':return new T.SphereGeometry(w*.5,48,32);
    case 'cone':return lathe([[0,h],[w*.12,h*.96],[w*.28,h*.7],[w*.42,h*.25],[w*.5,0],[w*.46,0]]);
    case 'twin-cone':return lathe([[w*.45,h],[w*.42,h*.8],[w*.08,h*.52],[w*.08,h*.48],[w*.42,h*.2],[w*.45,0]]);
    case 'bottle':return lathe([[0,0],[w*.5,0],[w*.52,h*.12],[w*.5,h*.55],[w*.22,h*.75],[w*.18,h],[0,h]]);
    case 'cup':return lathe([[0,0],[w*.35,0],[w*.38,.04],[w*.08,h*.12],[w*.07,h*.5],[w*.45,h*.62],[w*.5,h],[w*.46,h],[w*.4,h*.68],[0,h*.66]]);
    case 'shaft':return new T.CylinderGeometry(w*.5,w*.42,h,24,1);
    case 'crystal':{const g=new T.OctahedronGeometry(w*.5,1);g.scale(1,h/w,1);return g;}
    case 'feather':{const g=new T.SphereGeometry(w*.5,32,24);g.scale(.35,h/w,1);return g;}
    case 'shell':return new T.SphereGeometry(w*.5,48,24,0,Math.PI*2,0,Math.PI*.55);
    case 'curved-cone':{
      const curve=new T.QuadraticBezierCurve3(new T.Vector3(0,0,0),new T.Vector3(h*.45,h*.2,0),new T.Vector3(h*.3,h*.85,0));
      const g=new T.TubeGeometry(curve,40,w*.5,20,false);
      // Taper toward the tip.
      const p=g.attributes.position,c=new T.Vector3();
      for(let i=0;i<p.count;i++){
        const t=Math.floor(i/21)/40;curve.getPoint(t,c);
        const k=1-.8*t;p.setXYZ(i,c.x+(p.getX(i)-c.x)*k,c.y+(p.getY(i)-c.y)*k,c.z+(p.getZ(i)-c.z)*k);
      }
      g.computeVertexNormals();return g;
    }
    case 'figure':return lathe([[0,0],[w*.5,0],[w*.5,h*.08],[w*.32,h*.12],[w*.36,h*.5],[w*.22,h*.62],[w*.3,h*.72],[w*.28,h*.9],[w*.12,h],[0,h]]);
    case 'frame':{const g=new T.TorusGeometry(w*.42,.035,16,4);g.rotateZ(Math.PI/4);g.scale(1,h/w,1);return g;}
    case 'links':return null;
    default:throw Error('Unknown artifact body '+body);
  }
}

// The motif, cut into the surface as a bump pattern and, on a glowing
// artifact, lit from within. Each motif draws its own figure, repeated.
const figures={
  lines:['tallies','ledger','rain','grain','ladders','stitches','ropes'],
  dots:['eyes','coins','lamps','bells','nails','salt','stars'],
  spirals:['spirals','knots','waves','roots','thorns'],
};
const motifCache=new Map();
function motifTexture(id){
  if(motifCache.has(id))return motifCache.get(id);
  const c=document.createElement('canvas');c.width=c.height=256;
  const x=c.getContext('2d');
  x.fillStyle='#000';x.fillRect(0,0,256,256);
  x.strokeStyle=x.fillStyle='#fff';x.lineWidth=5;x.lineCap='round';
  let h=0;for(const ch of id)h=(h*31+ch.charCodeAt(0))>>>0;
  const n=4+h%4,step=256/n;
  const family=Object.keys(figures).find(f=>figures[f].includes(id))??'glyphs';
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    const cx=(i+.5)*step,cy=(j+.5)*step,r=step*.32;
    x.beginPath();
    if(family==='lines'){x.moveTo(cx-r,cy-r*((h>>i)&1?1:-.4));x.lineTo(cx+r,cy+r*.6);}
    else if(family==='dots'){x.arc(cx,cy,r*(.35+((h>>j)&3)*.15),0,Math.PI*2);x.fill();continue;}
    else if(family==='spirals'){for(let t=0;t<12;t+=.3){const k=t/12*r;x.lineTo(cx+Math.cos(t)*k,cy+Math.sin(t)*k);}}
    else{x.moveTo(cx-r,cy);x.lineTo(cx+r,cy);x.moveTo(cx,cy-r);x.lineTo(cx,cy+r*((h>>i)&1?1:.4));x.moveTo(cx-r*.5,cy-r*.6);x.lineTo(cx+r*.5,cy-r*.6);}
    x.stroke();
  }
  const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(2,2);t.colorSpace=T.NoColorSpace;
  motifCache.set(id,t);
  return t;
}

// The surface: the material's colour dulled by grime, roughened by chips.
function surface(look){
  const colour=new T.Color(look.colour).lerp(new T.Color(0x1a1612),look.grime*.45);
  return new T.MeshPhysicalMaterial({
    color:colour,roughness:Math.min(1,look.rough+look.chips*.25),metalness:look.metal,
    clearcoat:look.metal?0:.3,clearcoatRoughness:.4,
    emissive:new T.Color(look.glow),emissiveIntensity:0,
    bumpMap:motifTexture(look.motif),bumpScale:2.5,emissiveMap:motifTexture(look.motif)
  });
}

// Each fitting adds a small part in a contrasting metal, set with a stone in
// the glow colour where a stone belongs.
function fitting(name,i,look,size,trim,stone){
  const [w,h]=size,g=new T.Group();
  const top=h*.5+.02,side=w*.5;
  const stud=(r=.05)=>new T.Mesh(new T.SphereGeometry(r,20,14),stone);
  const ring=(r=.08,t=.018)=>new T.Mesh(new T.TorusGeometry(r,t,12,32),trim);
  switch(name){
    case 'setting':case 'face':{const s=stud(Math.min(.09,w*.18));s.position.set(0,0,Math.max(.05,h*.6));g.add(s);break;}
    case 'chain':case 'loop':case 'cord':case 'ties':{for(let k=0;k<4;k++){const r=ring(.05,.012);r.position.set(0,top+.05+k*.085,0);r.rotation.y=k%2?Math.PI/2:0;g.add(r);}break;}
    case 'bow':{const r=ring(w*1.6,.03);r.position.y=top+w*1.4;g.add(r);break;}
    case 'bit':{const b=new T.Mesh(new RoundedBoxGeometry(w*2.2,w*1.6,w*.7,2,w*.15),trim);b.position.set(w*1.1,-h*.4,0);g.add(b);break;}
    case 'points':{for(let k=0;k<7;k++){const a=k/7*Math.PI*2,c=new T.Mesh(new T.ConeGeometry(.035,.16,12),trim);c.position.set(Math.cos(a)*w*.5,.08,Math.sin(a)*w*.5);g.add(c);}break;}
    case 'rowel':{const r=new T.Mesh(new T.TorusGeometry(.12,.02,8,12),trim);r.position.set(w*.6,0,0);g.add(r);break;}
    case 'whorl':{const d=new T.Mesh(new T.CylinderGeometry(w*1.8,w*1.8,.05,32),trim);d.position.y=-h*.25;g.add(d);break;}
    case 'clapper':{const s=stud(w*.1);s.position.y=-h*.45;g.add(s);break;}
    case 'needle':case 'nib':{const c=new T.Mesh(new T.ConeGeometry(Math.max(.02,w*.2),h*.25,16),trim);c.position.y=-h*.6;c.rotation.x=Math.PI;g.add(c);break;}
    case 'stopper':case 'cap':case 'caps':case 'knob':case 'head':case 'wick':{const s=new T.Mesh(new T.CylinderGeometry(w*.16,w*.2,.08,20),trim);s.position.y=top;g.add(s);break;}
    case 'base':case 'feet':case 'foot':case 'holder':case 'cradle':{const s=new T.Mesh(new T.CylinderGeometry(w*.55,w*.6,.06,32),trim);s.position.y=-h*.5-.03;g.add(s);break;}
    default:{
      // Bands, rims, hinges and the rest: a trim ring round the body, offset
      // so two fittings never sit on the same line.
      const r=ring(Math.max(.06,w*.52),.02);r.rotation.x=Math.PI/2;r.position.y=(i?-.22:.22)*h;g.add(r);
      const s=stud(.03);s.position.set(side,(i?-.22:.22)*h,0);g.add(s);
    }
  }
  return g;
}

// Particles drawn as soft points that rise and fade around the artifact.
function particles(look,kind){
  const n=60,pos=new Float32Array(n*3),seed=[];
  for(let i=0;i<n;i++){seed.push([Math.random()*Math.PI*2,.25+Math.random()*.45,Math.random()]);}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));
  const dark=kind==='ash'||kind==='smoke';
  const m=new T.PointsMaterial({color:dark?0x9a928a:look.glow,size:kind==='moths'?.07:.04,transparent:true,opacity:.85,depthWrite:false,
    blending:dark?T.NormalBlending:T.AdditiveBlending});
  const points=new T.Points(g,m);
  const fall=kind==='frost'||kind==='ash';
  points.userData.tick=t=>{
    for(let i=0;i<n;i++){
      const [a,r,o]=seed[i],k=(t*.25+o)%1;
      pos[i*3]=Math.cos(a+t*.3)*r;pos[i*3+2]=Math.sin(a+t*.3)*r;pos[i*3+1]=(fall?.9-k*1.4:-.5+k*1.4);
    }
    g.attributes.position.needsUpdate=true;
  };
  points.userData.tick(0);
  return points;
}

export function buildArtifact(artifact){
  const {look,effect}=artifact;
  const root=new T.Group();
  const body=surface(look);
  const trim=new T.MeshStandardMaterial({color:look.metal?0x2a2622:0x8a6a32,roughness:.35,metalness:.9});
  const stone=new T.MeshPhysicalMaterial({color:look.glow,emissive:look.glow,emissiveIntensity:.35,roughness:.08,metalness:0,transmission:.4,thickness:.2});
  const geometry=bodyGeometry(look.body,look.size);
  if(geometry){
    geometry.computeBoundingBox();
    const box=geometry.boundingBox,centre=new T.Vector3();box.getCenter(centre);
    geometry.translate(-centre.x,-centre.y,-centre.z);
    root.add(new T.Mesh(geometry,body));
  }else{
    for(let k=0;k<5;k++){const l=new T.Mesh(new T.TorusGeometry(look.size[0]*.6,look.size[0]*.18,16,32),body);l.position.y=(k-2)*look.size[0]*.8;l.rotation.y=k%2?Math.PI/2:0;root.add(l);}
  }
  look.fittings.forEach((name,i)=>root.add(fitting(name,i,look,look.size,trim,stone)));
  // Fit every artifact to the same height so the viewer frames them alike.
  const bounds=new T.Box3().setFromObject(root),size=new T.Vector3();bounds.getSize(size);
  root.scale.setScalar(1.1/Math.max(size.x,size.y,size.z));
  const ticks=[];
  if(effect.kind==='glow'){
    body.emissiveIntensity=.6;
    const light=new T.PointLight(look.glow,2.2,3,1.6);root.add(light);
    if(effect.id==='halo'){const h=new T.Mesh(new T.TorusGeometry(.5,.012,8,64),new T.MeshBasicMaterial({color:new T.Color(look.glow).multiplyScalar(2),toneMapped:false}));h.rotation.x=Math.PI/2;h.position.y=.64/root.scale.y;root.add(h);}
    ticks.push(t=>{light.intensity=1.8+.5*Math.sin(t*2.3);});
  }else if(effect.kind==='particles'){
    const p=particles(look,effect.id);p.scale.setScalar(1/root.scale.x);root.add(p);ticks.push(p.userData.tick);
  }else if(effect.kind==='shadow'){
    const ghost=root.children[0].clone();ghost.material=new T.MeshBasicMaterial({color:0x05060a,transparent:true,opacity:.35,depthWrite:false});
    root.add(ghost);ticks.push(t=>{ghost.position.set(Math.sin(t*.9)*.12,-.04,Math.cos(t*.9)*.12-.1);});
  }
  root.userData.tick=t=>{root.rotation.y=t*.5;for(const f of ticks)f(t);};
  return root;
}

// One small viewer: a renderer bound to a canvas, showing one artifact at a
// time on a dark stage with a warm key light and a cool rim.
export function createArtifactViewer(canvas){
  const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true});
  renderer.setPixelRatio(Math.min(2,devicePixelRatio));
  renderer.toneMapping=T.ACESFilmicToneMapping;
  renderer.toneMappingExposure=1.35;
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(32,1,.1,20);
  camera.position.set(0,.35,2.95);camera.lookAt(0,0,0);
  scene.add(new T.HemisphereLight(0x8fa3b0,0x1a120c,.9));
  const key=new T.DirectionalLight(0xffe2b0,2.4);key.position.set(1.5,2,2);scene.add(key);
  const rim=new T.DirectionalLight(0x6e9aad,1.6);rim.position.set(-2,1,-1.5);scene.add(rim);
  let shown=null,frame=0;
  const start=performance.now();
  function size(){
    const w=canvas.clientWidth||1,h=canvas.clientHeight||1;
    renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();
  }
  function loop(){
    frame=requestAnimationFrame(loop);
    if(!shown)return;
    size();shown.userData.tick((performance.now()-start)/1000);renderer.render(scene,camera);
  }
  function dispose(object){object.traverse(n=>{n.geometry?.dispose();if(n.material)for(const m of [].concat(n.material))m.dispose();});}
  return {
    show(artifact){
      if(shown){scene.remove(shown);dispose(shown);}
      shown=artifact?buildArtifact(artifact):null;
      if(shown)scene.add(shown);
      if(!frame)loop();
    },
    // Draws one frame at a set time, for tests and stills.
    still(t){if(shown){size();shown.userData.tick(t);renderer.render(scene,camera);}},
    stop(){cancelAnimationFrame(frame);frame=0;}
  };
}
