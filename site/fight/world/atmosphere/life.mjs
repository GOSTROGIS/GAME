import * as T from 'three';

// Small living lights outside the character catalog. Moths circle the lamps,
// lantern flies blink over the reeds, wisps drift low around the room's edge and
// shy away from the player. Each mote is a GPU quad moving on its own looping path.
// Crows are the one dark kind: they draw over the scene instead of adding light.
export const kinds={
  moths:{color:[1,.78,.45],size:.05,speed:2.2,radius:.55,height:[1.3,2],blink:0,around:'lamps',dark:0},
  lanternflies:{color:[.75,1,.35],size:.07,speed:.6,radius:2.5,height:[.3,1.6],blink:1,around:'edge',dark:0},
  wisps:{color:[.55,.85,1],size:.16,speed:.35,radius:3,height:[.4,1.4],blink:.3,around:'edge',dark:0},
  crows:{color:[.03,.025,.035],size:.42,speed:.28,radius:7,height:[6,9],blink:0,around:'sky',dark:1}
};
const vertex=`
attribute vec2 corner;
attribute vec4 seed;
attribute vec3 anchor;
uniform float time,speed,radius,size,blink,lo,hi;
uniform vec3 player;
varying vec2 vCorner;varying float vGlow;
void main(){
  float t=time*speed*(.6+seed.x*.8)+seed.y*40.0;
  vec3 p=anchor+vec3(sin(t)*radius*(.5+seed.z),0.0,cos(t*1.3+seed.w*6.0)*radius*(.5+seed.x));
  p.y=mix(lo,hi,.5+.5*sin(t*.7+seed.z*9.0));
  // Shy of the player: push out of a 1.6 unit bubble.
  vec2 away=p.xz-player.xz;float d=length(away);
  if(d<1.6)p.xz+=normalize(away+1e-4)*(1.6-d);
  vec3 right=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]);
  vec3 up=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);
  vec3 w=p+(right*corner.x+up*corner.y)*size*(.7+seed.w*.6);
  vCorner=corner;
  vGlow=mix(1.0,step(.55,fract(time*.4+seed.y*7.0))*(.3+.7*sin(time*9.0+seed.x*20.0)*.5+.5),blink);
  gl_Position=projectionMatrix*viewMatrix*vec4(w,1.0);
}`;
const fragment=`
uniform vec3 color;uniform float dark,time;varying vec2 vCorner;varying float vGlow;
void main(){
  if(dark>.5){
    // A bird seen from below: two swept wings that beat.
    vec2 p=vCorner*2.0;float beat=sin(time*7.0)*.35;
    float wing=abs(p.y-(abs(p.x)*(.45+beat)-.1));
    float a=(1.0-smoothstep(.07,.16,wing))*(1.0-smoothstep(.75,.95,abs(p.x)));
    if(a<.05)discard;
    gl_FragColor=vec4(color,a*.9);return;
  }
  float d=length(vCorner*2.0);
  float a=exp(-d*d*5.0)*vGlow;
  if(a<.01)discard;
  gl_FragColor=vec4(color*3.0*a,a);
}`;

function rng(seed){let s=seed>>>0||1;return()=>((s=Math.imul(s^s>>>15,2246822519)+0x9e3779b9>>>0)/4294967296);}

export function createLife(){
  const root=new T.Group();
  const swarms=[];
  const uniforms={time:{value:0},player:{value:new T.Vector3(0,0,1e3)}};
  function swarm(kind,wanted,tier,lamps,half,salt){
    const k=kinds[kind];
    const count=Math.max(1,Math.round(wanted*tier.life)),r=rng(kind.length*131+salt);
    const g=new T.InstancedBufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(new Array(12).fill(0),3));
    g.setAttribute('corner',new T.Float32BufferAttribute([-.5,-.5,.5,-.5,.5,.5,-.5,.5],2));
    g.setIndex([0,1,2,0,2,3]);
    const seeds=new Float32Array(count*4),anchors=new Float32Array(count*3);
    for(let i=0;i<count;i++){
      for(let j=0;j<4;j++)seeds[i*4+j]=r();
      let x,z;
      if(k.around==='lamps'&&lamps.length){const l=lamps[i%lamps.length];x=l.x;z=l.z;}
      else if(k.around==='sky'){x=(r()-.5)*half.x*1.5;z=-half.z*.5+(r()-.5)*half.z;}
      else{const a=r()*Math.PI*2;x=Math.cos(a)*(half.x+.5+r()*3);z=Math.sin(a)*(half.z+.5+r()*3);}
      anchors.set([x,0,z],i*3);
    }
    g.setAttribute('seed',new T.InstancedBufferAttribute(seeds,4));
    g.setAttribute('anchor',new T.InstancedBufferAttribute(anchors,3));
    g.instanceCount=count;
    const m=new T.Mesh(g,new T.ShaderMaterial({
      uniforms:{...uniforms,speed:{value:k.speed},radius:{value:k.radius},size:{value:k.size},blink:{value:k.blink},
        lo:{value:k.height[0]},hi:{value:k.height[1]},color:{value:new T.Color(...k.color)},dark:{value:k.dark}},
      vertexShader:vertex,fragmentShader:fragment,transparent:true,depthWrite:false,
      blending:k.dark?T.NormalBlending:T.AdditiveBlending,fog:false
    }));
    m.frustumCulled=false;m.renderOrder=6;
    return m;
  }
  return {
    root,
    // list: the preset's [{kind,count}]. lamps: lamp positions for moths.
    apply(list,tier,{lamps=[],half}){
      for(const m of swarms.splice(0)){root.remove(m);m.geometry.dispose();m.material.dispose();}
      list.forEach(({kind,count},i)=>{
        if(!kinds[kind]||count<1)return;
        const m=swarm(kind,count,tier,lamps,half,i);swarms.push(m);root.add(m);
      });
    },
    get count(){return swarms.reduce((n,m)=>n+m.geometry.instanceCount,0);},
    update(t,player){uniforms.time.value=t;if(player)uniforms.player.value.set(player.x,0,player.z);}
  };
}
