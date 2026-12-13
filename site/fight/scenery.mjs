import * as T from 'three';

const places={
  'third-knot':{slate:0x688898,sky:0x102532,glow:0x9aefff,edge:0x304453},
  'reed-tithe':{slate:0x668f78,sky:0x152c29,glow:0xa9e4b3,edge:0x304436},
  'silent-index':{slate:0x9299b1,sky:0x1b1e30,glow:0xbcbcff,edge:0x38394b},
  'second-fever':{slate:0xa07c6c,sky:0x311b18,glow:0xff682a,edge:0x4d3329}
};

// Build each room once. All blocks sharing a primitive share one draw call.
function build(id){
  const root=new T.Group(),palette=places[id],batches=new Map();
  let seed=6389;
  const random=()=>((seed=seed*16807%2147483647)/2147483647);
  function piece(kind,color,x,y,z,w,h,d,rx=0,ry=0,rz=0){
    if(!batches.has(kind))batches.set(kind,[]);
    const pose=new T.Object3D();
    pose.position.set(x,y,z);pose.scale.set(w,h,d);pose.rotation.set(rx,ry,rz);pose.updateMatrix();
    batches.get(kind).push({color:new T.Color(color),matrix:pose.matrix});
  }
  const bar=(...args)=>piece('block',...args);
  const light=(...args)=>piece('light',palette.glow,...args);
  const stone=palette.edge;
  const coast=id==='third-knot',bog=id==='reed-tithe',abbey=id==='silent-index';
  const copper=0x95734c;
  // Threshold and cut corner tiles. No obstacles inside the playable region.
  for(const side of [-1,1]){
    for(let i=-8;i<=8;i++){
      const x=i*.61,z=side*3.32;
      bar(stone,x,.004,z,.59,.044,.27,0,.012*(random()-.5));
      if(i%2===0)bar(copper,x,.03,z,.09,.012,.09,0,Math.PI/4);
    }
    for(let i=-5;i<=5;i++)bar(stone,side*5,.01,i*.59,.29,.05,.57);
  }
  if(coast){
    // Ribs of three wrecks rising through the ice, with one lit stern each.
    for(let ship=-1;ship<=1;ship++){
      const cx=ship*3.72;
      for(let i=-6;i<=6;i++){
        const x=cx+i*.244,z=-4.11-i*i*.014;
        const h=.38+.37*random()+i*i*.021+ship*i*.052;
        bar(0x362f2b,x,h*.42,z,.128,h,.16,-.28,0,-i*.062);
        for(let n=0;n<3;n++){
          const y=.125+n*.16+.008*i*i;
          bar(n===2?copper:0x594e42,x,y,z-y*.28+.1,.263,.135,.105,0,i*.104,i*.068);
        }
      }
      const x=cx-.54,z=-3.69;
      piece('rod',0x483933,x,.53,z,.058,1.06,.058);
      bar(0x5e4435,x+.33,1.02,z,1.31,.07,.09,0,0,.07);
      piece('rod',copper,x+.74,.91,z,.021,.32,.021);
      light(x+.74,.58,z,.15,.32,.15,0,.8);
      for(const y of [.41,.75])piece('rod',copper,x+.74,y,z,.21,.065,.21);
      for(const side of [-1,1])bar(copper,x+.74+.14*side,.58,z,.035,.34,.035);
    }
    for(const side of [-1,1]){
      for(let i=0;i<75;i++){
        const h=.15+random()**2*1.32;
        piece('reed',i%3?0x73a5b3:0xc7dfdf,side*(5.14+random()),h*.32,random()*7.2-3.6,.34,h,.28,random()*.4,random(),side*.3);
      }
      for(let i=-2;i<=2;i++){
        const x=i*2.12,z=side*3.32;
        bar(copper,x,.07,z,.36,.09,.28);
        light(x,.132,z,.23,.049,.14);
      }
    }
    // Ropes sag between the low lamps. Keep the centre clear for telegraphs.
    for(const side of [-1,1])for(let i=-2;i<2;i++)for(let j=0;j<14;j++){
      const t=(j+.5)/14;
      bar(0x936846,2.12*(i+t),.041,side*(3.32+.86*t*(1-t)),.166,.038,.038,0,-side*Math.atan(.86*(1-2*t)/2.12));
    }
    // Recessed tide marks in the stone.
    for(const x of [-1.52,0,1.52])for(let i=0;i<24;i++){
      const a=i*Math.PI/12;
      bar(copper,x+.74*Math.sin(a),-.005,.74*Math.cos(a),.184,.006,.034,0,a);
    }
  }else if(bog){
    // Half-submerged split pilings, bronze mooring bands and sedge clumps.
    for(const side of [-1,1]){
      for(let i=0;i<120;i++){
        const x=side*(4.83+random()*2.1),z=random()*8-4;
        const h=.14+random()**2*1.45;
        piece('reed',i%4?0x516235:0x9d8650,x,h*.44,z,.03,h,.035,random()*.5-.25,random(),side*(.1+random()*.44));
        if(i%5===0)piece('rod',0x795431,x-side*h*.12,h*.86,z,.04,.23,.04,0,0,.16*side);
      }
      for(const z of [-3.19,-1.7,1.7,3.19]){
        const h=.65+random()*.67,x=5.06*side;
        piece('rod',0x4e392a,x,h/2,z,.18,h,.18);
        for(const y of [h*.7,h*.79])piece('rod',copper,x,y,z,.2,.04,.2);
      }
    }
    for(let i=0;i<85;i++){
      const x=(random()-.5)*10,z=(i%2?1:-1)*(3.63+random()*1.33);
      piece('rod',i%3?0x395c3c:0x749357,x,.035,z,.15,.018,.13,0,random()*5);
      if(i%8===0)light(x,.07,z,.07,.06,.07,0,.88);
    }
  }else if(abbey){
    for(let i=-3;i<=3;i++){
      const x=i*1.6,z=-4.35;
      for(const s of [-1,1]){
        bar(stone,x+s*.73,.91,z,.19,1.82,.45);
        for(let j=0;j<6;j++){
          const a=(j+.5)*.177;
          bar(j%2?0x625f67:0x55515d,x+s*(1.42*Math.cos(a)-.69),1.8+1.42*Math.sin(a),z,.21,.242,.42,0,0,s*a);
        }
        for(const h of [.18,1.74])bar(copper,x+s*.73,h,z,.31,.09,.52);
      }
      for(let j=-2;j<=2;j++){
        const h=.23+random()*.38;
        piece('rod',0xbfb59d,x+j*.19,h/2,-3.79,.054,h,.054);
        light(x+j*.19,h+.04,-3.79,.04,.12,.04);
      }
    }
    // Inlaid compass rose cut into the centre of the slate.
    for(let i=0;i<16;i++){
      const a=i*Math.PI/8,length=i%2?.62:1.15;
      for(const side of [-1,1]){
        const x=.51+length*.5;
        bar(copper,x*Math.sin(a)+side*.09*Math.cos(a),-.006,x*Math.cos(a)-side*.09*Math.sin(a),.021,.006,length,0,a-side*Math.atan(.18/length));
      }
    }
  }else{
    for(let i=-7;i<=7;i++){
      const x=i*.65;
      const h=.74+random()*.75;
      bar(stone,x,h/2,-4.13,.62,h,.58);
      for(let j=-2;j<=2;j++)light(x+j*.09,h*.56,-3.83,.035,h*.45,.028);
      bar(0x292327,x,h,-4.13,.68,.12,.66);
      for(const s of [-1,1]){
        const z=s*2.98;
        bar(0x22191d,x,.001,z,.62,.022,.31);
        for(let j=-2;j<=2;j++)light(x+j*.105,.014,z,.046,.005,.218);
      }
    }
  }
  for(const [kind,batch] of batches){
    const geo=kind==='reed'?new T.ConeGeometry(1,1,4):kind==='rod'?new T.CylinderGeometry(1,1,1,9):new T.BoxGeometry();
    const mat=kind==='light'?new T.MeshBasicMaterial({toneMapped:false}):new T.MeshStandardMaterial({roughness:.89});
    const mesh=new T.InstancedMesh(geo,mat,batch.length);
    batch.forEach(({matrix,color},i)=>{mesh.setMatrixAt(i,matrix);mesh.setColorAt(i,color);});
    mesh.receiveShadow=true;
    root.add(mesh);
  }
  const positions=new Float32Array(3*115);
  for(let i=0;i<positions.length;i+=3){
    positions[i]=(random()-.5)*12;positions[i+1]=random()*3;positions[i+2]=(random()-.5)*8;
  }
  const geometry=new T.BufferGeometry();
  geometry.setAttribute('position',new T.BufferAttribute(positions,3));
  root.add(new T.Points(geometry,new T.PointsMaterial({color:palette.glow,size:.025,transparent:true,opacity:.68,depthWrite:false})));
  return {root,update(dt){
    if(!dt)return;
    for(let i=1;i<positions.length;i+=3)positions[i]=(positions[i]+dt*(coast?-.38:bog?.11:abbey?-.14:.55)+3)%3;
    geometry.attributes.position.needsUpdate=true;
  }};
}

export function createScenery(scene,floor,rim){
  const rooms=new Map(),daylight=rim.color.clone();
  let active;
  return {
    select(checkpoint){
      const id=checkpoint?.dungeon.id,place=places[id];
      if(active)active.root.visible=false;
      if(place&&!rooms.has(id)){
        const room=build(id);
        scene.add(room.root);rooms.set(id,room);
      }
      active=rooms.get(id);
      if(active)active.root.visible=true;
      floor.material.color.setHex(place?.slate??0x9daba4);
      scene.background.setHex(place?.sky??0x252b2a);
      scene.fog.color.copy(scene.background);
      rim.color.copy(daylight);
      if(place)rim.color.setHex(place.glow);
    },
    update(dt){active?.update(dt);}
  };
}
