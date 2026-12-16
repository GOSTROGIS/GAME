import * as T from 'three';

// Dungeon dressing on top of a region room: door arches, the rest brazier,
// the bloodstain and keys. Stone and iron are worn and dark, and the only
// things that glow are flames, lock sigils and the stain.
export const lockColours=Object.freeze({crimson:0xc0303a,gold:0xd8a840,violet:0x8a4cc8,silver:0xc8d0d8});

// Where a door to a neighbouring grid room sits on this room's wall.
export function doorPoint(here,there,half){
  const dx=Math.sign(there.x-here.x),dz=Math.sign(there.y-here.y);
  return {x:dx*half.x,z:dz*half.z,dx,dz};
}

// Shared by every arch and brazier, so room teardown leaves them alone.
const shared=m=>{m.userData.shared=true;return m;};
const stone=shared(new T.MeshStandardMaterial({color:0x3a3430,roughness:.92,metalness:0}));
const iron=shared(new T.MeshStandardMaterial({color:0x221d1c,roughness:.5,metalness:.85}));
const dark=shared(new T.MeshBasicMaterial({color:0x020203}));
const glow=(color,k=3.5)=>new T.MeshBasicMaterial({color:new T.Color(color).multiplyScalar(k),toneMapped:false});

// The lock's shape, drawn as a small sigil that glows in its colour.
function sigil(shape,color){
  const g=new T.Group(),m=glow(color);
  if(shape==='crescent'){
    const c=new T.Mesh(new T.TorusGeometry(.2,.055,10,32,Math.PI*1.25),m);c.rotation.z=Math.PI*.38;g.add(c);
  }else if(shape==='eye'){
    const ring=new T.Mesh(new T.TorusGeometry(.2,.035,10,32),m);ring.scale.y=.55;g.add(ring);
    g.add(new T.Mesh(new T.SphereGeometry(.07,14,10),m));
  }else if(shape==='tooth'){
    const t=new T.Mesh(new T.ConeGeometry(.12,.38,14),m);t.rotation.z=Math.PI;g.add(t);
  }else{
    const pts=[[0,.2],[.08,.18],[.12,.06],[.15,-.12],[.2,-.16],[0,-.16]].map(([x,y])=>new T.Vector2(x,y));
    g.add(new T.Mesh(new T.LatheGeometry(pts,18),m));
  }
  return g;
}

// An arch with a dark mouth. A locked arch carries iron bars and its sigil.
export function arch(point,lock,opened){
  const g=new T.Group();
  g.position.set(point.x,0,point.z);
  g.rotation.y=Math.atan2(point.dx,point.dz);
  const width=2.4;
  // A door on the near wall would stand between the camera and the fight,
  // so it is a low threshold: two stone stubs and a dark step down.
  const near=point.dz>0,height=near?.7:3;
  for(const side of [-1,1]){
    const post=new T.Mesh(new T.CylinderGeometry(.32,.42,height,12),stone);
    post.position.set(side*width/2,height/2-.1,0);post.castShadow=post.receiveShadow=true;g.add(post);
  }
  if(near){
    const step=new T.Mesh(new T.PlaneGeometry(width-.5,1.6),dark);
    step.rotation.x=-Math.PI/2;step.position.set(0,.02,.4);g.add(step);
  }else{
    const lintel=new T.Mesh(new T.TorusGeometry(width/2,.3,12,28,Math.PI),stone);
    lintel.position.y=height-.15;lintel.castShadow=true;g.add(lintel);
    const mouth=new T.Mesh(new T.PlaneGeometry(width-.5,height+.9),dark);
    mouth.position.set(0,(height+.9)/2-.1,.35);mouth.rotation.y=Math.PI;g.add(mouth);
  }
  if(lock&&!opened){
    for(const y of near?[.45]:[.8,1.7,2.6]){
      const bar=new T.Mesh(new T.CapsuleGeometry(.06,width-.6,4,10),iron);
      bar.rotation.z=Math.PI/2;bar.position.set(0,y,.05);bar.castShadow=true;g.add(bar);
    }
    const mark=sigil(lock.shape,lockColours[lock.colour]);
    mark.position.set(0,near?.9:1.7,-.08);mark.rotation.y=Math.PI;g.add(mark);
    const light=new T.PointLight(lockColours[lock.colour],3,4,1.6);light.position.set(0,near?.9:1.7,-.6);g.add(light);
  }
  return g;
}

// A rest point: an iron brazier with a low fire that lights the floor.
export function brazier(){
  const g=new T.Group();
  const bowl=new T.Mesh(new T.CylinderGeometry(.55,.32,.4,18,1,true),iron);bowl.position.y=1;bowl.castShadow=true;g.add(bowl);
  for(let i=0;i<3;i++){
    const leg=new T.Mesh(new T.CylinderGeometry(.04,.05,1.05,8),iron);
    const a=i/3*Math.PI*2;leg.position.set(Math.cos(a)*.3,.5,Math.sin(a)*.3);leg.rotation.set(Math.sin(a)*.25,0,-Math.cos(a)*.25);g.add(leg);
  }
  const embers=new T.Mesh(new T.SphereGeometry(.42,16,8,0,Math.PI*2,0,Math.PI/2),glow(0xff7a2a,2.6));embers.position.y=1.02;embers.scale.y=.35;g.add(embers);
  // Two nested additive cones read as fire rather than a solid cone.
  const fire=(color,k,opacity)=>new T.MeshBasicMaterial({color:new T.Color(color).multiplyScalar(k),toneMapped:false,transparent:true,opacity,blending:T.AdditiveBlending,depthWrite:false});
  const flame=new T.Group();flame.position.y=1.2;g.add(flame);
  const outer=new T.Mesh(new T.ConeGeometry(.3,.85,16,1,true),fire(0xff6a20,2.2,.55));outer.position.y=.4;flame.add(outer);
  const inner=new T.Mesh(new T.ConeGeometry(.15,.5,14,1,true),fire(0xffd27a,3.2,.85));inner.position.y=.25;flame.add(inner);
  const light=new T.PointLight(0xff8a3a,9,9,1.5);light.position.y=1.7;g.add(light);
  g.userData.flicker=t=>{
    flame.scale.set(1,.8+.25*Math.sin(t*11)*Math.sin(t*7.3),1);flame.rotation.y=t*.7;
    light.intensity=8+1.6*Math.sin(t*13)*Math.sin(t*5.1);
  };
  return g;
}

// Old blood, darkest at the middle and gone at the rim: stop, red, green, blue, alpha.
const poolStops=[[0,70,6,10,.95],[.55,52,4,8,.8],[1,30,2,4,0]];

// The bloodstain: a dark pool on the floor with a faint red pulse around it.
export function bloodstain(){
  const g=new T.Group();
  const c=document.createElement('canvas');c.width=c.height=256;
  const x=c.getContext('2d');
  const r=x.createRadialGradient(128,128,8,128,128,120);
  for(const [at,...channels] of poolStops)r.addColorStop(at,'rgb'+'a('+channels.join(',')+')');
  x.fillStyle=r;
  for(let i=0;i<9;i++){const a=i*2.4,d=i?40:0;x.beginPath();x.arc(128+Math.cos(a)*d,128+Math.sin(a)*d,i?48:90,0,Math.PI*2);x.fill();}
  const pool=new T.Mesh(new T.PlaneGeometry(2.2,2.2),new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false}));
  pool.rotation.x=-Math.PI/2;pool.position.y=.03;pool.renderOrder=9;g.add(pool);
  const halo=new T.Mesh(new T.RingGeometry(.7,.78,48),glow(0xff2a2a,2));halo.rotation.x=-Math.PI/2;halo.position.y=.04;g.add(halo);
  const light=new T.PointLight(0xff2020,2.5,4,1.6);light.position.y=.6;g.add(light);
  g.userData.isStain=true;
  g.userData.flicker=t=>{const k=.5+.5*Math.sin(t*2.2);halo.scale.setScalar(1+.12*k);light.intensity=1.5+2*k;};
  return g;
}

// A key lying in a cleared room until the party takes it.
export function keyMesh(lock){
  const g=new T.Group(),m=glow(lockColours[lock.colour],2.2);
  const bow=new T.Mesh(new T.TorusGeometry(.14,.04,10,24),m);bow.position.x=-.3;g.add(bow);
  const shaft=new T.Mesh(new T.CylinderGeometry(.03,.03,.5,10),m);shaft.rotation.z=Math.PI/2;g.add(shaft);
  const bit=new T.Mesh(new T.BoxGeometry(.08,.14,.04),m);bit.position.set(.2,-.08,0);g.add(bit);
  g.position.y=.6;
  const light=new T.PointLight(lockColours[lock.colour],2,3,1.6);g.add(light);
  g.userData.flicker=t=>{g.rotation.y=t*1.2;g.position.y=.6+.06*Math.sin(t*2);};
  return g;
}
