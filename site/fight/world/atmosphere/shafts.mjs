import * as T from 'three';

// Light shafts. Ultra and High raymarch the air between the camera and each
// pixel: every step asks the sun's shadow map whether that point of air is lit,
// so beams start where light passes a column, a chimney or a fighter and stop
// where it is blocked. Lanterns add a glow of lit air around themselves.
// Medium draws soft beam meshes instead, and Low has none.

const maxLamps=8;
const MarchShader={
  uniforms:{
    tDiffuse:{value:null},tDepth:{value:null},shadowMap:{value:null},shadowMatrix:{value:new T.Matrix4()},
    projInv:{value:new T.Matrix4()},camWorld:{value:new T.Matrix4()},camPos:{value:new T.Vector3()},
    sunColor:{value:new T.Color()},sunDir:{value:new T.Vector3(0,1,0)},strength:{value:0},steps:{value:48},fogHeight:{value:2},maxDist:{value:20},time:{value:0},
    lamps:{value:Array.from({length:maxLamps},()=>new T.Vector3())},lampColor:{value:new T.Color()},lampCount:{value:0},lampStrength:{value:0}
  },
  vertexShader:`varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}`,
  fragmentShader:`
#include <packing>
uniform sampler2D tDiffuse,tDepth,shadowMap;
uniform mat4 shadowMatrix,projInv,camWorld;
uniform vec3 camPos,sunColor,sunDir,lampColor,lamps[${maxLamps}];
uniform float strength,steps,fogHeight,maxDist,time,lampStrength;
uniform int lampCount;
varying vec2 vUv;
float lit(vec3 p){
  vec4 s=shadowMatrix*vec4(p,1.0);s.xyz/=s.w;
  if(s.x<0.0||s.x>1.0||s.y<0.0||s.y>1.0||s.z>1.0)return 1.0;
  return step(s.z-.002,unpackRGBAToDepth(texture2D(shadowMap,s.xy)));
}
void main(){
  vec4 base=texture2D(tDiffuse,vUv);
  float d=unpackRGBAToDepth(texture2D(tDepth,vUv));
  vec4 v=projInv*vec4(vUv*2.0-1.0,d*2.0-1.0,1.0);v/=v.w;
  vec3 end=(camWorld*v).xyz,ray=end-camPos;
  float len=min(length(ray),maxDist);ray=normalize(ray);
  float n=steps,dt=len/n;
  // Per-pixel jitter hides the banding between steps.
  float j=fract(sin(dot(gl_FragCoord.xy+time,vec2(12.9898,78.233)))*43758.5453);
  float sun=0.0;vec3 lamp=vec3(0.0);
  for(int i=0;i<64;i++){
    if(float(i)>=n)break;
    vec3 p=camPos+ray*(float(i)+j)*dt;
    // Air is thicker low down, as the height fog is.
    float dens=exp(-max(p.y,0.0)/max(fogHeight,.2));
    sun+=lit(p)*dens;
    for(int k=0;k<${maxLamps};k++){
      if(k>=lampCount)break;
      vec3 q=p-lamps[k];
      lamp+=lampColor*dens/(1.0+dot(q,q)*6.0);
    }
  }
  sun*=dt;lamp*=dt;
  // Forward scattering: lit air glows when looking towards the sun and barely
  // at all looking away, so open daylight does not become a veil.
  float g=.62,c=dot(ray,normalize(sunDir));
  sun*=(1.0-g*g)/pow(1.0+g*g-2.0*g*c,1.5);
  gl_FragColor=vec4(base.rgb+sunColor*sun*strength+lamp*lampStrength,base.a);
}`
};

// The soft beams used on Medium: open cones along the sun, brighter where
// they face the camera, fading towards the ground and the sky.
function beamMaterial(){
  return new T.ShaderMaterial({
    uniforms:{color:{value:new T.Color()},strength:{value:0},time:{value:0},axis:{value:new T.Vector3(0,1,0)}},
    vertexShader:`varying vec3 vN,vV;varying float vY;
void main(){vY=uv.y;vec4 w=modelMatrix*vec4(position,1.0);vN=normalize(mat3(modelMatrix)*normal);vV=normalize(cameraPosition-w.xyz);gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader:`uniform vec3 color,axis;uniform float strength,time;varying vec3 vN,vV;varying float vY;
void main(){float f=pow(abs(dot(vN,vV)),3.0);float a=f*smoothstep(0.0,.25,vY)*(1.0-smoothstep(.55,1.0,vY))*strength;
a*=.75+.25*sin(vY*14.0-time*.6);float e=1.0-abs(dot(normalize(axis),vV));a*=e*e;if(a<.003)discard;gl_FragColor=vec4(color*a,a);}`,
    transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.DoubleSide,fog:false
  });
}

export function createShafts(){
  const pass={uniforms:T.UniformsUtils.clone(MarchShader.uniforms),material:null};
  const depthMat=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});
  let depthTarget=null;
  const beams=new T.Group(),beamMat=beamMaterial();
  let mode='off';
  return {
    MarchShader,beams,uniforms:pass.uniforms,
    get mode(){return mode;},
    // How strong the shafts are follows the air: fog makes them, rain washes them out, night dims them.
    apply(preset,tier,sunDir,lamps,half){
      mode=tier.shafts;
      const rain=preset.weather.find(w=>w.kind==='rain')?.intensity??0;
      const air=Math.min(1,preset.fog.density*18)*(1-.5*rain)*(preset.sky.night?.25:1);
      const u=pass.uniforms;
      u.sunColor.value.set(preset.light.color);u.sunDir.value.copy(sunDir);u.strength.value=.01*air;
      u.steps.value=tier.shaftSteps||1;u.fogHeight.value=preset.fog.height;
      u.lampColor.value.set(preset.light.lamp);u.lampStrength.value=.18*Math.min(1,preset.fog.density*14+.3);
      u.lampCount.value=Math.min(maxLamps,lamps.length);
      lamps.slice(0,maxLamps).forEach((p,i)=>u.lamps.value[i].copy(p));
      beams.clear();
      // A beam mesh only reads as a shaft from a sun at least 25 degrees up.
      if(mode==='fake'&&sunDir.clone().normalize().y>.42){
        beamMat.uniforms.color.value.set(preset.light.color);beamMat.uniforms.strength.value=.35*air;beamMat.uniforms.axis.value.copy(sunDir).normalize();
        const up=sunDir.clone().normalize(),q=new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),up);
        const spots=[[-half.x-1,-half.z-.5],[half.x*.2,-half.z-1.4],[half.x+1,-half.z*.3],[-half.x*.5,-half.z*.4]];
        for(const [x,z] of spots){
          const g=new T.CylinderGeometry(.9,.5,14,24,1,true);g.translate(0,7,0);
          const m=new T.Mesh(g,beamMat);m.quaternion.copy(q);m.position.set(x,0,z);m.renderOrder=3;beams.add(m);
        }
      }
    },
    // Depth of the visible scene at half resolution, for the march.
    prepare(renderer,scene,camera,sun,hide){
      if(mode!=='raymarch'&&mode!=='reduced')return false;
      const size=renderer.getDrawingBufferSize(new T.Vector2()).multiplyScalar(mode==='raymarch'?.5:.35).floor();
      if(!depthTarget||depthTarget.width!==size.x||depthTarget.height!==size.y){
        depthTarget?.dispose();depthTarget=new T.WebGLRenderTarget(size.x,size.y);
      }
      for(const o of hide)o.visible=false;
      const prev=scene.overrideMaterial,bg=scene.background;
      scene.overrideMaterial=depthMat;scene.background=null;
      renderer.setRenderTarget(depthTarget);renderer.setClearColor(0xffffff,1);renderer.clear();
      renderer.render(scene,camera);
      renderer.setRenderTarget(null);scene.overrideMaterial=prev;scene.background=bg;
      for(const o of hide)o.visible=true;
      const u=pass.uniforms;
      u.tDepth.value=depthTarget.texture;u.shadowMap.value=sun.shadow.map?.texture??null;
      u.shadowMatrix.value.copy(sun.shadow.matrix);
      u.projInv.value.copy(camera.projectionMatrixInverse);u.camWorld.value.copy(camera.matrixWorld);
      u.camPos.value.setFromMatrixPosition(camera.matrixWorld);
      return !!u.shadowMap.value;
    },
    update(t){pass.uniforms.time.value=t;beamMat.uniforms.time.value=t;}
  };
}
