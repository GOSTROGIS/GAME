import * as T from 'three';

// Stateless GPU weather. Each particle is a quad whose position is computed in
// the vertex shader from its seed, the time and the shared wind, inside a box
// that travels with the camera focus. Nothing hangs in the sky: every kind
// falls, drifts or rises and then wraps back to the other end of the box.
const kinds={
  // speed: fall speed, size: quad [width, length], drift: wind response,
  // flutter: sideways wobble, rise: upward motion instead of falling.
  rain:{speed:13,size:[.011,.32],drift:.9,flutter:0,color:[.78,.86,.95],alpha:.24,streak:1,additive:0},
  snow:{speed:1.3,size:[.046,.046],drift:1.6,flutter:.55,color:[.92,.95,1],alpha:.75,streak:0,additive:0},
  embers:{speed:-1.1,size:[.034,.034],drift:1.2,flutter:.8,color:[1,.55,.18],alpha:1,streak:0,additive:1},
  dust:{speed:.18,size:[.035,.035],drift:3.2,flutter:1.4,color:[.98,.94,.86],alpha:.4,streak:0,additive:0},
  spores:{speed:-.12,size:[.04,.04],drift:.6,flutter:1.1,color:[.78,1,.62],alpha:.9,streak:0,additive:1}
};
export const weatherShare={rain:.32,snow:.75,embers:.06,dust:.5,spores:.08};

const vertex=`
attribute vec2 corner;
attribute vec4 seed;
uniform float time,speed,drift,flutter,streak,windStrength,gust;
uniform vec2 size,wind;
uniform vec3 focus,box;
varying vec2 vCorner;
varying float vFade,vSeed;
void main(){
  vec3 p=seed.xyz*box;
  float t=time+seed.w*37.0;
  vec3 vel=vec3(wind.x*windStrength*drift,-speed,wind.y*windStrength*drift);
  p+=vel*t;
  p.x+=sin(t*1.7+seed.w*31.0)*flutter*(.6+gust);
  p.z+=cos(t*1.3+seed.w*17.0)*flutter*.7;
  // Wrap into a box centred on the focus, so the weather follows the fight.
  vec3 lo=focus-box*.5;
  p=mod(p-lo,box)+lo;
  vec3 axis,side;
  vec3 camRight=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]);
  vec3 camUp=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);
  if(streak>.5){
    axis=normalize(vel);
    vec3 toCam=normalize(cameraPosition-p);
    side=normalize(cross(axis,toCam));
  }else{axis=camUp;side=camRight;}
  float scale=.45+1.1*fract(seed.w*91.7);
  vec2 sz=size*scale;
  if(streak<.5&&speed>.5){axis=normalize(mix(camUp,normalize(vel),.6));sz.y*=1.0+min(length(vel)*.18,1.4);}
  vec3 w=p+side*corner.x*sz.x+axis*corner.y*sz.y;
  float camDist=distance(p,cameraPosition);
  vCorner=corner;vSeed=seed.w;
  vFade=smoothstep(0.0,.6,p.y-lo.y)*smoothstep(box.y,box.y*.75,p.y-lo.y)*smoothstep(2.5,6.0,camDist);
  gl_Position=projectionMatrix*viewMatrix*vec4(w,1.0);
}`;
const fragment=`
uniform vec3 color;uniform float alpha,streak,additive,time;
varying vec2 vCorner;varying float vFade,vSeed;
void main(){
  float d=streak>.5?(1.0-abs(vCorner.x*2.0))*smoothstep(-1.0,.2,vCorner.y*2.0):1.0-smoothstep(.15,1.0,length(vCorner*2.0));
  float a=d*alpha*vFade;
  if(additive>.5)a*=.6+.4*sin(time*6.0+vSeed*50.0);
  if(a<.004)discard;
  gl_FragColor=vec4(color*(additive>.5?2.2:1.0),a);
}`;

// A deterministic seed stream for particle layout, so screenshots repeat.
function seeds(count,seed){
  let s=seed>>>0||1;
  const next=()=>((s=Math.imul(s^s>>>15,2246822519)+0x9e3779b9>>>0)/4294967296);
  const out=new Float32Array(count*4);
  for(let i=0;i<out.length;i++)out[i]=next();
  return out;
}

function layer(kind,capacity){
  const k=kinds[kind];
  const g=new T.InstancedBufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute([0,0,0,0,0,0,0,0,0,0,0,0],3));
  g.setAttribute('corner',new T.Float32BufferAttribute([-.5,-.5,.5,-.5,.5,.5,-.5,.5],2));
  g.setIndex([0,1,2,0,2,3]);
  g.setAttribute('seed',new T.InstancedBufferAttribute(seeds(capacity,kind.length*977),4));
  g.instanceCount=0;
  const uniforms={
    time:{value:0},speed:{value:k.speed},drift:{value:k.drift},flutter:{value:k.flutter},streak:{value:k.streak},
    additive:{value:k.additive},windStrength:{value:0},gust:{value:0},size:{value:new T.Vector2(...k.size)},
    wind:{value:new T.Vector2(1,0)},focus:{value:new T.Vector3()},box:{value:new T.Vector3(26,9,20)},
    color:{value:new T.Color(...k.color)},alpha:{value:k.alpha}
  };
  const mesh=new T.Mesh(g,new T.ShaderMaterial({
    uniforms,vertexShader:vertex,fragmentShader:fragment,transparent:true,depthWrite:false,fog:false,
    blending:k.additive?T.AdditiveBlending:T.NormalBlending,toneMapped:true
  }));
  mesh.frustumCulled=false;
  mesh.renderOrder=5;
  return {mesh,uniforms,geometry:g,capacity};
}

// Rain splashes: flat rings on the ground, one per seed, each opening and
// fading on its own short cycle. Like the drops they hold no state.
const splashVertex=`
attribute vec2 corner;attribute vec4 seed;
uniform float time,ground;uniform vec3 focus,box;
varying vec2 vCorner;varying float vAge,vFade;
void main(){
  float cycle=.45+.35*seed.z;
  float age=fract(time/cycle+seed.w);
  // Each cycle lands somewhere new in the box around the fight.
  float n=floor(time/cycle+seed.w);
  vec2 jitter=fract(vec2(sin(n*12.9898+seed.x*78.2),sin(n*39.346+seed.y*11.1))*43758.5453);
  vec2 xz=focus.xz+(fract(seed.xy+jitter)-.5)*box.xz;
  float r=.05+.16*age;
  vec3 p=vec3(xz.x+corner.x*r*2.0,ground,xz.y+corner.y*r*2.0);
  vCorner=corner;vAge=age;
  vFade=smoothstep(2.0,5.0,distance(p,cameraPosition));
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.0);
}`;
const splashFragment=`
uniform float alpha;varying vec2 vCorner;varying float vAge,vFade;
void main(){
  float d=length(vCorner*2.0);
  float ring=1.0-smoothstep(.0,.16,abs(d-.82));
  float a=ring*(1.0-vAge)*(1.0-vAge)*alpha*vFade;
  if(a<.004)discard;
  gl_FragColor=vec4(vec3(.82,.88,.95),a);
}`;
export const splashShare=.22;
function splashes(capacity){
  const g=new T.InstancedBufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(new Array(12).fill(0),3));
  g.setAttribute('corner',new T.Float32BufferAttribute([-.5,-.5,.5,-.5,.5,.5,-.5,.5],2));
  g.setIndex([0,1,2,0,2,3]);
  g.setAttribute('seed',new T.InstancedBufferAttribute(seeds(capacity,4421),4));
  g.instanceCount=0;
  const uniforms={time:{value:0},ground:{value:.005},focus:{value:new T.Vector3()},box:{value:new T.Vector3(26,9,20)},alpha:{value:.5}};
  const mesh=new T.Mesh(g,new T.ShaderMaterial({uniforms,vertexShader:splashVertex,fragmentShader:splashFragment,
    transparent:true,depthWrite:false,fog:false}));
  mesh.frustumCulled=false;mesh.renderOrder=4;
  return {mesh,uniforms,geometry:g,capacity};
}

export function createWeather(maxParticles=60000){
  const layers=Object.fromEntries(Object.keys(kinds).map(k=>[k,layer(k,maxParticles)]));
  const splash=splashes(Math.round(maxParticles*splashShare));
  const root=new T.Group();
  for(const l of Object.values(layers))root.add(l.mesh);
  root.add(splash.mesh);
  return {
    root,layers,
    // Particle count for each kind = tier budget × share × intensity.
    apply(weather,tier){
      for(const [kind,l] of Object.entries(layers)){
        const w=weather.find(x=>x.kind===kind);
        l.geometry.instanceCount=w?Math.min(l.capacity,Math.round(tier.particles*weatherShare[kind]*w.intensity)):0;
        l.mesh.visible=l.geometry.instanceCount>0;
      }
      splash.geometry.instanceCount=Math.min(splash.capacity,Math.round(layers.rain.geometry.instanceCount*splashShare*4));
      splash.mesh.visible=splash.geometry.instanceCount>0;
    },
    splash,
    update(t,wind,focus){
      for(const l of Object.values(layers)){
        if(!l.mesh.visible)continue;
        l.uniforms.time.value=t;
        l.uniforms.wind.value.set(wind.x,wind.z);
        l.uniforms.windStrength.value=wind.strength;
        l.uniforms.gust.value=wind.gust;
        l.uniforms.focus.value.set(focus.x,4.2,focus.z);
      }
      if(splash.mesh.visible){splash.uniforms.time.value=t;splash.uniforms.focus.value.set(focus.x,0,focus.z);}
    }
  };
}
