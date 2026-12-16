import * as T from 'three';

// A dome with a zenith-to-horizon gradient, a soft sun or moon, a warm or cold
// horizon glow and, at night, a faint star field. It never takes fog, so the
// sky stays visible above the low fog instead of turning into a grey wall.
const vertex=`
varying vec3 vDir;
void main(){
  vDir=normalize(position);
  vec4 p=modelViewMatrix*vec4(position,1.0);
  gl_Position=projectionMatrix*p;
  gl_Position.z=gl_Position.w*.9999;
}`;
const fragment=`
uniform vec3 zenith,horizon,sunColor,ground;
uniform vec3 sunDir;
uniform float night,time;
varying vec3 vDir;
float hash(vec3 p){p=fract(p*.3183099+.1);p*=17.0;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
void main(){
  vec3 d=normalize(vDir);
  float h=d.y;
  vec3 col=mix(horizon,zenith,pow(clamp(h,0.0,1.0),.55));
  col=mix(col,ground,smoothstep(.0,-.18,h));
  float s=max(dot(d,sunDir),0.0);
  float disc=smoothstep(mix(.9994,.99965,night),.99985,s);
  float halo=pow(s,mix(10.0,24.0,night))*mix(.55,.35,night)+pow(s,180.0)*.8;
  float band=exp(-abs(h)*7.0)*pow(max(dot(normalize(vec3(d.x,0.0,d.z)),normalize(vec3(sunDir.x,0.0,sunDir.z))),0.0),3.0);
  col+=sunColor*(disc*mix(6.0,2.2,night)+halo+band*.35);
  if(night>.5&&h>0.0){
    vec3 cell=floor(d*260.0);
    float star=step(.9975,hash(cell));
    float twinkle=.6+.4*sin(time*2.0+hash(cell+3.1)*40.0);
    col+=vec3(.85,.9,1.0)*star*twinkle*smoothstep(.05,.35,h)*.9;
  }
  gl_FragColor=vec4(col,1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export function createSky(){
  const uniforms={
    zenith:{value:new T.Color()},horizon:{value:new T.Color()},sunColor:{value:new T.Color()},
    ground:{value:new T.Color()},sunDir:{value:new T.Vector3(0,1,0)},night:{value:0},time:{value:0}
  };
  const mesh=new T.Mesh(new T.SphereGeometry(90,48,24),new T.ShaderMaterial({
    uniforms,vertexShader:vertex,fragmentShader:fragment,side:T.BackSide,depthWrite:false,fog:false
  }));
  mesh.renderOrder=-10;
  mesh.frustumCulled=false;
  return {
    mesh,
    // Returns the unit vector towards the sun or moon for the key light.
    apply({sky,ground}){
      uniforms.zenith.value.set(sky.zenith);
      uniforms.horizon.value.set(sky.horizon);
      uniforms.sunColor.value.set(sky.sun);
      uniforms.ground.value.set(ground.color).multiplyScalar(.35);
      uniforms.night.value=sky.night?1:0;
      const e=T.MathUtils.degToRad(sky.elevation),a=T.MathUtils.degToRad(sky.azimuth);
      uniforms.sunDir.value.set(Math.cos(e)*Math.cos(a),Math.sin(e),Math.cos(e)*Math.sin(a)).normalize();
      return uniforms.sunDir.value.clone();
    },
    update(t,camera){uniforms.time.value=t;mesh.position.copy(camera.position);}
  };
}
