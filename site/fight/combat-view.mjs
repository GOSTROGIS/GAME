import * as T from 'three';

// World-space ornaments. Reuse the geometry across duels and grow each
// pool only to the number of marks or shots alive on a single tick.
export function combatView(scene){
  const gold=0xffcf72, blue=0x70caff, ember=0xff5336;
  function mesh(parent,geometry,color,opacity=1){
    const object=new T.Mesh(geometry,new T.MeshBasicMaterial({
      color,opacity,transparent:true,depthWrite:false,side:T.DoubleSide,
      toneMapped:false,blending:T.AdditiveBlending
    }));
    parent.add(object);
    return object;
  }
  function ring(parent,r,width,color,sides=64){
    const hoop=mesh(parent,new T.RingGeometry(r-width,r,sides),color);
    hoop.rotation.x=-Math.PI/2;
    return hoop;
  }
  function group(){
    const root=new T.Group();
    scene.add(root);
    return root;
  }
  function seal(color){
    const root=group();
    ring(root,1,.026,color);
    ring(root,.90,.009,color);
    for(let i=0;i<2;i++)ring(root,.88,.026,color,4).rotation.z=i*Math.PI/4;
    const pulse=ring(root,1,.06,color);
    const glow=mesh(root,new T.CircleGeometry(1,48),color,.14);
    glow.rotation.x=-Math.PI/2;
    return mark=>{
      root.visible=!!mark;
      if(!mark)return;
      const t=Math.max(0,1-mark.remaining/(mark.duration-(mark.delay??0)));
      root.position.set(mark.x,.048,mark.z);
      root.scale.setScalar(mark.radius);
      root.rotation.y=t*Math.PI/2;
      pulse.scale.setScalar(Math.max(.02,1-t));
      glow.material.opacity=.08+.5*t*t*t;
    };
  }
  // The centre and the band resolve independently. Keep the unlit centre
  // open as the second pulse shrinks, matching the collision boundary.
  function band(){
    const root=group(),pink=0xff3388;
    const outer=ring(root,1,.018,pink),inner=ring(root,1,.033,pink);
    const pulse=ring(root,1,.04,pink);
    let fill,ratio;
    return mark=>{
      root.visible=!!mark;
      if(!mark)return;
      const cut=mark.inner/mark.radius;
      if(ratio==null||Math.abs(ratio-cut)>1e-6){
        if(fill){root.remove(fill);fill.geometry.dispose();fill.material.dispose();}
        fill=ring(root,1,1-cut,pink);
        ratio=cut;
      }
      const t=Math.max(0,1-mark.remaining/(mark.duration-mark.delay));
      root.position.set(mark.x,.047,mark.z);
      root.scale.setScalar(mark.radius);
      inner.scale.setScalar(cut);
      pulse.scale.setScalar(1-(1-cut)*t);
      pulse.visible=t>0;
      inner.material.opacity=outer.material.opacity=t>0?1:.45;
      fill.material.opacity=t>0?.12+.35*t*t:.038;
    };
  }
  function dart(){
    const root=group();
    const tip=mesh(root,new T.OctahedronGeometry(.12),0xffefbd);
    tip.scale.z=2.2;
    const trail=mesh(root,new T.ConeGeometry(.083,.9,8),gold,.58);
    trail.rotation.x=-Math.PI/2;trail.position.z=-.45;
    return shot=>{
      root.visible=!!shot;
      if(!shot)return;
      root.position.set(shot.x,.85,shot.z);
      root.rotation.y=Math.atan2(shot.dx,shot.dz);
    };
  }
  function pool(create){
    const draw=[];
    return items=>{
      while(draw.length<items.length)draw.push(create());
      for(let i=0;i<draw.length;i++)draw[i](items[i]);
    };
  }
  const shots=pool(dart),hostile=pool(()=>seal(ember)),friendly=pool(()=>seal(blue));
  const record=pool(()=>seal(0x11e9e9)),command=pool(band);
  const ward=group();
  ring(ward,.76,.035,gold);
  ring(ward,.70,.025,gold,6);
  const curtain=mesh(ward,new T.CylinderGeometry(.76,.76,1.3,32,1,true),gold,.085);
  curtain.position.y=.65;
  const crown=group();
  ring(crown,1,.018,ember);
  ring(crown,.9,.014,ember,12);
  const spikes=[];
  for(let i=0;i<12;i++){
    const angle=i*Math.PI/6;
    const spike=mesh(crown,new T.OctahedronGeometry(.06),ember,.78);
    spike.position.set(Math.sin(angle),.075,Math.cos(angle));
    spikes.push(spike);
  }
  return ({player:p,enemy:e,phase,projectiles,sigils})=>{
    const active=phase==='playing'||phase==='paused';
    shots(active?projectiles:[]);
    hostile(active?sigils.filter(m=>m.hostile&&!m.signal):[]);
    record(active?sigils.filter(m=>m.signal==='record'):[]);
    command(active?sigils.filter(m=>m.signal==='command'):[]);
    friendly(active?sigils.filter(m=>!m.hostile):[]);
    ward.visible=active&&(p.guarding||p.counter>0);
    ward.position.set(p.x,.04,p.z);
    ward.rotation.y=p.angle;
    curtain.material.opacity=p.counter>0?.25:.085;
    crown.visible=active&&e.bossPhase>1;
    if(crown.visible){
      crown.position.set(e.x,.04,e.z);
      crown.rotation.y=e.angle;
      crown.scale.setScalar(Math.min(1.45,e.stats.viewRadius??1));
      for(const [i,spike] of spikes.entries()){
        spike.scale.y=(i%2?1:2)*(e.bossPhase-1);
        spike.position.y=spike.scale.y*.06;
      }
    }
  };
}
