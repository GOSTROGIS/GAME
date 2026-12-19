import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

// The courtyard's stations: the stash chest, the duel ring, the armour
// stand, the growth lectern and the stair down. The brazier and the arches
// come from the dungeon's props. Edges are rounded and surfaces worn, like
// the dungeon's dressing: no hard boxes, nothing floating.
const wood=new T.MeshStandardMaterial({color:0x3b2a1e,roughness:.86,metalness:0});
const darkWood=new T.MeshStandardMaterial({color:0x281c14,roughness:.9,metalness:0});
const iron=new T.MeshStandardMaterial({color:0x26211f,roughness:.48,metalness:.85});
const brass=new T.MeshStandardMaterial({color:0x8a6a32,roughness:.38,metalness:.9});
const stone=new T.MeshStandardMaterial({color:0x48413b,roughness:.94,metalness:0});
const vellum=new T.MeshStandardMaterial({color:0xcbbf9e,roughness:.95,metalness:0});
const shadowed=m=>{m.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true;}});return m;};
const glow=(color,k=2.4)=>new T.MeshBasicMaterial({color:new T.Color(color).multiplyScalar(k),toneMapped:false});

// An iron-bound chest on a low stone plinth.
export function chest(){
  const g=new T.Group();
  const plinth=new T.Mesh(new RoundedBoxGeometry(1.9,.18,1.2,3,.07),stone);plinth.position.y=.09;g.add(plinth);
  const body=new T.Mesh(new RoundedBoxGeometry(1.6,.7,.95,4,.08),wood);body.position.y=.18+.35;g.add(body);
  const lid=new T.Mesh(new T.CylinderGeometry(.48,.48,1.6,20,1,false,0,Math.PI),darkWood);
  lid.rotation.z=Math.PI/2;lid.position.y=.18+.7;g.add(lid);
  for(const x of [-.55,0,.55]){
    const band=new T.Mesh(new T.TorusGeometry(.49,.035,8,24,Math.PI),iron);band.rotation.y=Math.PI/2;band.position.set(x,.88,0);g.add(band);
    const side=new T.Mesh(new RoundedBoxGeometry(.07,.72,.99,2,.02),iron);side.position.set(x,.53,0);g.add(side);
  }
  const lock=new T.Mesh(new RoundedBoxGeometry(.2,.24,.08,2,.03),brass);lock.position.set(0,.78,.5);g.add(lock);
  return shadowed(g);
}

// A chalk ring worn into the stones, with four iron posts.
export function duelRing(radius=1.5){
  const g=new T.Group();
  const chalk=new T.Mesh(new T.RingGeometry(radius-.09,radius,96),new T.MeshStandardMaterial({color:0xd8d0bd,roughness:1,transparent:true,opacity:.55,depthWrite:false}));
  chalk.rotation.x=-Math.PI/2;chalk.position.y=.015;g.add(chalk);
  const inner=new T.Mesh(new T.RingGeometry(radius*.55-.04,radius*.55,72),chalk.material);inner.rotation.x=-Math.PI/2;inner.position.y=.016;g.add(inner);
  for(let i=0;i<4;i++){
    const a=Math.PI/4+i*Math.PI/2;
    const post=new T.Mesh(new T.CylinderGeometry(.06,.09,.9,10),iron);
    post.position.set(Math.cos(a)*(radius+.35),.45,Math.sin(a)*(radius+.35));g.add(post);
    const cap=new T.Mesh(new T.SphereGeometry(.1,12,8),brass);cap.position.set(post.position.x,.92,post.position.z);g.add(cap);
  }
  return shadowed(g);
}

// An armour stand: a cross of dark wood with a pauldron and a cloak.
export function armourStand(){
  const g=new T.Group();
  const base=new T.Mesh(new T.CylinderGeometry(.45,.55,.14,18),stone);base.position.y=.07;g.add(base);
  const pole=new T.Mesh(new T.CylinderGeometry(.06,.07,1.8,10),darkWood);pole.position.y=1.04;g.add(pole);
  const bar=new T.Mesh(new T.CapsuleGeometry(.05,1,4,10),darkWood);bar.rotation.z=Math.PI/2;bar.position.y=1.7;g.add(bar);
  const chestPlate=new T.Mesh(new T.SphereGeometry(.36,20,14,0,Math.PI*2,0,Math.PI*.62),iron);
  chestPlate.scale.set(1,1.2,.62);chestPlate.position.set(0,1.38,.02);chestPlate.rotation.x=Math.PI;g.add(chestPlate);
  for(const s of [-1,1]){
    const pauldron=new T.Mesh(new T.SphereGeometry(.2,16,10,0,Math.PI*2,0,Math.PI/2),iron);
    pauldron.position.set(s*.42,1.68,0);pauldron.rotation.z=-s*.5;g.add(pauldron);
  }
  const helm=new T.Mesh(new T.SphereGeometry(.17,16,12),iron);helm.scale.y=1.2;helm.position.y=1.98;g.add(helm);
  return shadowed(g);
}

// A lectern holding the open growth ledger, lit by a small candle.
export function lectern(){
  const g=new T.Group();
  const base=new T.Mesh(new T.CylinderGeometry(.32,.42,.12,16),stone);base.position.y=.06;g.add(base);
  const stem=new T.Mesh(new T.CylinderGeometry(.09,.12,1.05,12),darkWood);stem.position.y=.62;g.add(stem);
  const desk=new T.Mesh(new RoundedBoxGeometry(.85,.08,.6,3,.03),wood);desk.position.y=1.18;desk.rotation.x=-.42;g.add(desk);
  for(const s of [-1,1]){
    const page=new T.Mesh(new RoundedBoxGeometry(.36,.025,.48,2,.01),vellum);
    page.position.set(s*.19,1.23,0);page.rotation.set(-.42,0,s*.06);g.add(page);
  }
  const candle=new T.Mesh(new T.CylinderGeometry(.035,.04,.18,10),vellum);candle.position.set(.38,1.3,.2);g.add(candle);
  const flame=new T.Mesh(new T.SphereGeometry(.035,10,8),glow(0xffb05a,3));flame.scale.y=1.8;flame.position.set(.38,1.43,.2);g.add(flame);
  const light=new T.PointLight(0xffa050,2.2,4,1.8);light.position.set(.38,1.6,.2);g.add(light);
  g.userData.flicker=t=>{light.intensity=2+.4*Math.sin(t*12)*Math.sin(t*4.7);flame.scale.y=1.6+.3*Math.sin(t*15);};
  return shadowed(g);
}

// The stair down: a dark well in the floor with a worn stone rim.
export function stairDown(){
  const g=new T.Group();
  const rim=new T.Mesh(new T.TorusGeometry(1.05,.16,10,40),stone);rim.rotation.x=Math.PI/2;rim.position.y=.08;rim.scale.z=.6;g.add(rim);
  const well=new T.Mesh(new T.CircleGeometry(1,40),new T.MeshBasicMaterial({color:0x020203}));well.rotation.x=-Math.PI/2;well.position.y=.03;g.add(well);
  for(let i=0;i<5;i++){
    const step=new T.Mesh(new RoundedBoxGeometry(1.1-i*.1,.08,.26,2,.03),stone);
    step.position.set(0,-.02-i*.03,-.55+i*.24);g.add(step);
  }
  const ember=new T.PointLight(0x6a8aa0,1.6,5,1.6);ember.position.set(0,-.4,0);g.add(ember);
  return shadowed(g);
}

// The muster board: a timber frame with three hanging plaques, one for each
// follower slot, and a lantern on the post.
// The reliquary: a glass-fronted cabinet on a stone foot, lit from inside,
// where found artifacts are kept and chosen.
export function reliquary(){
  const g=new T.Group();
  const foot=new T.Mesh(new RoundedBoxGeometry(1.2,.18,.7,3,.04),stone);foot.position.y=.09;g.add(foot);
  const body=new T.Mesh(new RoundedBoxGeometry(1,1.5,.55,3,.04),darkWood);body.position.y=.93;g.add(body);
  const pane=new T.Mesh(new RoundedBoxGeometry(.78,1.1,.02,2,.01),new T.MeshStandardMaterial({color:0x2a3432,roughness:.08,metalness:.2,transparent:true,opacity:.35}));
  pane.position.set(0,.98,.28);g.add(pane);
  for(const y of [.62,1.02,1.38]){
    const shelf=new T.Mesh(new RoundedBoxGeometry(.8,.03,.4,2,.01),wood);shelf.position.set(0,y,.02);g.add(shelf);
    const relic=new T.Mesh(new T.IcosahedronGeometry(.07,1),glow(0xe4c77e,1.6));relic.position.set((y*7%3-1)*.22,y+.09,.05);g.add(relic);
  }
  const cap=new T.Mesh(new T.ConeGeometry(.62,.32,4),darkWood);cap.rotation.y=Math.PI/4;cap.position.y=1.84;g.add(cap);
  for(const x of [-.5,.5]){const hinge=new T.Mesh(new T.SphereGeometry(.035,8,6),brass);hinge.position.set(x,1.5,.29);g.add(hinge);}
  const light=new T.PointLight(0xffd59a,1.4,3.5,1.8);light.position.set(0,1.1,.5);g.add(light);
  g.userData.flicker=t=>{light.intensity=1.25+.2*Math.sin(t*5.3)*Math.sin(t*2.1);};
  return shadowed(g);
}

// The pedlar's stall: a canvas awning on four posts over a cloth-covered
// counter, with the day's wares glinting on it.
export function stall(){
  const g=new T.Group();
  const cloth=new T.MeshStandardMaterial({color:0x5a2a24,roughness:.92,metalness:0});
  for(const [x,z] of [[-.8,-.35],[.8,-.35],[-.8,.35],[.8,.35]]){
    const post=new T.Mesh(new T.CylinderGeometry(.05,.06,2.1,10),darkWood);post.position.set(x,1.05,z);g.add(post);
  }
  const counter=new T.Mesh(new RoundedBoxGeometry(1.7,.85,.7,3,.04),wood);counter.position.y=.43;g.add(counter);
  const drape=new T.Mesh(new RoundedBoxGeometry(1.72,.5,.72,2,.02),cloth);drape.position.y=.62;g.add(drape);
  const awning=new T.Mesh(new T.CylinderGeometry(.45,.45,1.9,24,1,true,0,Math.PI),cloth);awning.rotation.z=Math.PI/2;awning.position.y=2.05;awning.material.side=T.DoubleSide;g.add(awning);
  for(let i=0;i<5;i++){
    const ware=new T.Mesh(new T.IcosahedronGeometry(.05+.015*(i%2),1),glow([0xe4c77e,0x7ab4ff,0xff7a2a,0x9bd08a,0xff4b5c][i],1.4));
    ware.position.set(-.6+i*.3,.92,0);g.add(ware);
  }
  const light=new T.PointLight(0xffc98a,1.6,4,1.8);light.position.set(0,1.6,.5);g.add(light);
  g.userData.flicker=t=>{light.intensity=1.45+.25*Math.sin(t*6.1)*Math.sin(t*2.7);};
  return shadowed(g);
}

export function musterBoard(){
  const g=new T.Group();
  for(const x of [-.95,.95]){
    const post=new T.Mesh(new T.CylinderGeometry(.07,.09,2.1,10),darkWood);post.position.set(x,1.05,0);g.add(post);
    const foot=new T.Mesh(new T.CylinderGeometry(.18,.22,.12,12),stone);foot.position.set(x,.06,0);g.add(foot);
  }
  const beam=new T.Mesh(new T.CapsuleGeometry(.06,1.9,4,10),darkWood);beam.rotation.z=Math.PI/2;beam.position.y=2;g.add(beam);
  const board=new T.Mesh(new RoundedBoxGeometry(1.75,.9,.08,3,.03),wood);board.position.set(0,1.35,0);g.add(board);
  for(const x of [-.55,0,.55]){
    const plaque=new T.Mesh(new RoundedBoxGeometry(.42,.55,.03,2,.01),vellum);plaque.position.set(x,1.35,.06);plaque.rotation.z=(x*.07);g.add(plaque);
    const nail=new T.Mesh(new T.SphereGeometry(.03,8,6),brass);nail.position.set(x,1.6,.09);g.add(nail);
  }
  const lamp=new T.Mesh(new T.SphereGeometry(.07,12,8),glow(0xffb05a,3));lamp.position.set(.95,2.15,.12);g.add(lamp);
  const light=new T.PointLight(0xffa050,2,4.5,1.8);light.position.set(.95,2.2,.4);g.add(light);
  g.userData.flicker=t=>{light.intensity=1.8+.35*Math.sin(t*11)*Math.sin(t*3.9);};
  return shadowed(g);
}

// The quest book on its own lectern under a lantern post: a chained book
// open at a ribbon, and a spike of folded requests the march has left.
export function questBook(){
  const g=new T.Group();
  const base=new T.Mesh(new T.CylinderGeometry(.26,.32,.14,14),stone);base.position.y=.07;g.add(base);
  const stem=new T.Mesh(new T.CylinderGeometry(.08,.1,1.05,10),darkWood);stem.position.y=.6;g.add(stem);
  const desk=new T.Mesh(new RoundedBoxGeometry(.78,.06,.52,3,.02),wood);desk.position.set(0,1.16,0);desk.rotation.x=-.42;g.add(desk);
  for(const side of [-1,1]){
    const page=new T.Mesh(new RoundedBoxGeometry(.34,.025,.44,2,.008),vellum);
    page.position.set(side*.18,1.2,.01);page.rotation.x=-.42;page.rotation.z=side*.06;g.add(page);
  }
  const ribbon=new T.Mesh(new T.BoxGeometry(.03,.005,.3),new T.MeshStandardMaterial({color:0x6e2525,roughness:.8}));ribbon.position.set(0,1.215,.12);ribbon.rotation.x=-.42;g.add(ribbon);
  const chain=new T.Mesh(new T.TorusGeometry(.12,.012,6,16,Math.PI),iron);chain.position.set(.38,1.05,.05);chain.rotation.y=Math.PI/2;g.add(chain);
  const post=new T.Mesh(new T.CylinderGeometry(.05,.07,2.2,10),darkWood);post.position.set(-.62,1.1,-.1);g.add(post);
  const spike=new T.Mesh(new T.ConeGeometry(.02,.34,6),iron);spike.position.set(-.62,1.55,.02);spike.rotation.x=Math.PI/2;g.add(spike);
  for(let i=0;i<4;i++){
    const note=new T.Mesh(new RoundedBoxGeometry(.16,.2,.01,1,.004),vellum);
    note.position.set(-.62,1.55,.06+i*.03);note.rotation.z=(i-1.5)*.18;g.add(note);
  }
  const lamp=new T.Mesh(new T.SphereGeometry(.07,12,8),glow(0xffb05a,3));lamp.position.set(-.62,2.25,.05);g.add(lamp);
  const light=new T.PointLight(0xffa050,1.8,4,1.8);light.position.set(-.55,2.2,.4);g.add(light);
  g.userData.flicker=t=>{light.intensity=1.6+.3*Math.sin(t*9.7)*Math.sin(t*4.3);};
  return shadowed(g);
}
