import * as T from 'three';

// Water with moving procedural ripples, a fresnel blend from deep water to the
// sky, a sharp sun glint, shoreline foam along the room's edge and expanding
// rings from footsteps and impacts. Planar reflection is added on Ultra and
// High; Medium reflects the sky colours only and Low uses a flat tint.
export const maxRipples=12;

const vertex=`
#include <fog_pars_vertex>
varying vec3 vWorld;
void main(){
  vec4 w=modelMatrix*vec4(position,1.0);
  vWorld=w.xyz;
  vec4 mvPosition=viewMatrix*w;
  gl_Position=projectionMatrix*mvPosition;
  #include <fog_vertex>
}`;
const fragment=`
uniform vec3 deep,zenith,horizon,sunColor,sunDir;
uniform float time,mode,shore;
uniform vec2 halfSize,wind;
uniform vec4 ripples[${maxRipples}];
uniform sampler2D reflection;
uniform mat4 reflectionMatrix;
#include <fog_pars_fragment>
varying vec3 vWorld;
vec2 wave(vec2 p,vec2 dir,float k,float s,float a){float ph=dot(p,dir)*k+time*s;return dir*cos(ph)*a*k;}
void main(){
  vec2 p=vWorld.xz;
  vec2 g=wave(p,normalize(vec2(1.0,.3)+wind*.3),1.3,1.1,.06)+wave(p,normalize(vec2(-.4,1.0)),2.1,1.7,.04)
        +wave(p,normalize(vec2(.7,-.6)),4.3,2.6,.018)+wave(p,normalize(vec2(-.9,-.2)),7.9,3.9,.009);
  float ring=0.0;
  for(int i=0;i<${maxRipples};i++){
    vec4 r=ripples[i];
    float age=time-r.z;
    if(r.w<=0.0||age<0.0||age>2.2)continue;
    vec2 d=p-r.xy;float dist=length(d);
    float front=age*2.2;
    float env=exp(-abs(dist-front)*9.0)*(1.0-age/2.2)*r.w;
    g+=normalize(d+1e-4)*cos((dist-front)*22.0)*env*.35;
    ring+=env;
  }
  vec3 n=normalize(vec3(-g.x,1.0,-g.y));
  vec3 v=normalize(cameraPosition-vWorld);
  float fres=.04+.96*pow(1.0-max(dot(n,v),0.0),5.0);
  vec3 r=reflect(-v,n);
  vec3 sky=mix(horizon,zenith,pow(clamp(r.y,0.0,1.0),.55));
  if(mode>2.5){
    vec4 c=reflectionMatrix*vec4(vWorld+vec3(n.x,0.0,n.z)*.35,1.0);
    vec3 refl=texture2D(reflection,c.xy/c.w).rgb;
    sky=mix(sky,refl,.85);
  }
  vec3 col=mix(deep,sky,mode<.5?.25:fres);
  float spec=pow(max(dot(r,sunDir),0.0),220.0)*2.6+pow(max(dot(r,sunDir),0.0),24.0)*.18;
  col+=sunColor*spec*step(.5,mode);
  vec2 edge=abs(p)-halfSize;
  float e=max(edge.x,edge.y);
  float foam=shore*smoothstep(1.1,0.0,abs(e-.15))*(.55+.45*sin(dot(p,vec2(3.1,2.3))+time*1.7));
  col=mix(col,vec3(.9,.95,1.0),clamp(foam*.55+ring*.25,0.0,.8));
  gl_FragColor=vec4(col,1.0);
  #include <fog_fragment>
}`;

export function createWater({size=[80,60]}={}){
  const uniforms=T.UniformsUtils.merge([T.UniformsLib.fog,{
    deep:{value:new T.Color()},zenith:{value:new T.Color()},horizon:{value:new T.Color()},
    sunColor:{value:new T.Color()},sunDir:{value:new T.Vector3(0,1,0)},time:{value:0},mode:{value:2},
    shore:{value:1},halfSize:{value:new T.Vector2(8,5.5)},wind:{value:new T.Vector2()},
    ripples:{value:Array.from({length:maxRipples},()=>new T.Vector4())},
    reflection:{value:null},reflectionMatrix:{value:new T.Matrix4()}
  }]);
  const mesh=new T.Mesh(new T.PlaneGeometry(...size),new T.ShaderMaterial({uniforms,vertexShader:vertex,fragmentShader:fragment,fog:true}));
  mesh.rotation.x=-Math.PI/2;
  mesh.receiveShadow=true;
  let next=0;
  // Planar reflection camera, rebuilt at the tier's resolution.
  const mirror=new T.PerspectiveCamera();
  let target=null;
  const plane=new T.Plane(),scale=new T.Matrix4().set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);
  return {
    mesh,
    apply(preset,tier,halfSize){
      const w=preset.water;
      mesh.visible=w.present;
      mesh.position.y=w.level;
      uniforms.deep.value.set(w.color);
      uniforms.zenith.value.set(preset.sky.zenith);
      uniforms.horizon.value.set(preset.sky.horizon);
      uniforms.sunColor.value.set(preset.sky.sun);
      uniforms.halfSize.value.set(halfSize.x,halfSize.z);
      uniforms.mode.value={tint:0,sky:2,half:3,full:3}[tier.reflection];
      target?.dispose();target=null;
      if(tier.reflection==='full'||tier.reflection==='half'){
        const k=tier.reflection==='full'?1:.5;
        target=new T.WebGLRenderTarget(Math.round(1024*k),Math.round(1024*k),{type:T.HalfFloatType,samples:tier.reflection==='full'?4:0});
        uniforms.reflection.value=target.texture;
      }
    },
    setSun(dir){uniforms.sunDir.value.copy(dir);},
    // A ring at (x, z) with strength 0..1, at the current time.
    ripple(x,z,strength=1){uniforms.ripples.value[next].set(x,z,uniforms.time.value,strength);next=(next+1)%maxRipples;},
    update(t,wind){uniforms.time.value=t;uniforms.wind.value.set(wind.x*wind.strength,wind.z*wind.strength);},
    // Render the mirrored scene into the reflection target before the main pass.
    // Same construction as three's Reflector, sampled with world positions.
    reflect(renderer,scene,camera){
      if(!target||!mesh.visible)return;
      const normal=new T.Vector3(0,1,0),origin=new T.Vector3(0,mesh.position.y,0);
      const eye=new T.Vector3().setFromMatrixPosition(camera.matrixWorld);
      const view=origin.clone().sub(eye);
      if(view.dot(normal)>0)return;
      view.reflect(normal).negate().add(origin);
      const rotation=new T.Matrix4().extractRotation(camera.matrixWorld);
      const look=new T.Vector3(0,0,-1).applyMatrix4(rotation).add(eye);
      const aim=origin.clone().sub(look).reflect(normal).negate().add(origin);
      mirror.position.copy(view);
      mirror.up.set(0,1,0).applyMatrix4(rotation).reflect(normal);
      mirror.lookAt(aim);
      mirror.far=camera.far;
      mirror.updateMatrixWorld();
      mirror.projectionMatrix.copy(camera.projectionMatrix);
      uniforms.reflectionMatrix.value.copy(scale).multiply(mirror.projectionMatrix).multiply(mirror.matrixWorldInverse);
      plane.setFromNormalAndCoplanarPoint(normal,origin).applyMatrix4(mirror.matrixWorldInverse);
      const clip=new T.Vector4(plane.normal.x,plane.normal.y,plane.normal.z,plane.constant);
      const e=mirror.projectionMatrix.elements;
      const q=new T.Vector4((Math.sign(clip.x)+e[8])/e[0],(Math.sign(clip.y)+e[9])/e[5],-1,(1+e[10])/e[14]);
      clip.multiplyScalar(2/clip.dot(q));
      e[2]=clip.x;e[6]=clip.y;e[10]=clip.z+1-.003;e[14]=clip.w;
      mesh.visible=false;
      const old=renderer.getRenderTarget(),shadows=renderer.shadowMap.autoUpdate;
      renderer.shadowMap.autoUpdate=false;
      renderer.setRenderTarget(target);
      renderer.state.buffers.depth.setMask(true);
      renderer.clear();
      renderer.render(scene,mirror);
      renderer.setRenderTarget(old);
      renderer.shadowMap.autoUpdate=shadows;
      mesh.visible=true;
    }
  };
}
