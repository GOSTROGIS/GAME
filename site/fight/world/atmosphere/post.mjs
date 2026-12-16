import * as T from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js';

// Display-space grade after tone mapping: saturation, contrast, gamma and a
// tint, then a soft vignette and fine animated grain. Contrast and gamma lean
// darker in the shadows to keep the image punchy rather than washed out.
const GradeShader={
  uniforms:{tDiffuse:{value:null},saturation:{value:1},contrast:{value:1},gamma:{value:1},
    tint:{value:new T.Color(1,1,1)},shadow:{value:new T.Color(0x2a1830)},low:{value:new T.Color(0x4a1c1e)},vignette:{value:.32},grain:{value:.035},time:{value:0}},
  vertexShader:`varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}`,
  fragmentShader:`
uniform sampler2D tDiffuse;uniform float saturation,contrast,gamma,vignette,grain,time;uniform vec3 tint,shadow,low;varying vec2 vUv;
float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){
  vec4 c=texture2D(tDiffuse,vUv);
  vec3 col=c.rgb;
  float l=dot(col,vec3(.2126,.7152,.0722));
  col=mix(vec3(l),col,saturation);
  col=(col-.5)*contrast+.5;
  col=pow(max(col,0.0),vec3(1.0/gamma));
  col*=mix(vec3(1.0),tint,.35);
  // The Hollow March grade: the deepest shadows bruise violet, the low mids lean to old blood.
  float lum=dot(col,vec3(.2126,.7152,.0722));
  col=mix(col,shadow,(1.0-smoothstep(0.0,.18,lum))*.32);
  col=mix(col,col*.55+low*.9,smoothstep(.08,.22,lum)*(1.0-smoothstep(.22,.42,lum))*.16);
  vec2 q=vUv-.5;
  col*=1.0-vignette*smoothstep(.25,.85,dot(q,q)*2.2);
  col+=(hash(vUv*vec2(1931.0,1291.0)+fract(time*7.0))-.5)*grain;
  gl_FragColor=vec4(clamp(col,0.0,1.0),c.a);
}`
};

export function createPost(renderer,scene,camera){
  const size=renderer.getDrawingBufferSize(new T.Vector2());
  const target=new T.WebGLRenderTarget(size.x,size.y,{type:T.HalfFloatType,samples:4});
  const composer=new EffectComposer(renderer,target);
  const render=new RenderPass(scene,camera);
  const bloom=new UnrealBloomPass(new T.Vector2(size.x,size.y),.6,.55,.86);
  const output=new OutputPass();
  const grade=new ShaderPass(GradeShader);
  const smaa=new SMAAPass(size.x,size.y);
  for(const pass of [render,bloom,output,grade,smaa])composer.addPass(pass);
  return {
    composer,bloom,grade,
    apply(preset,tier){
      const g=preset.grade;
      grade.uniforms.saturation.value=g.saturation;
      grade.uniforms.contrast.value=g.contrast;
      grade.uniforms.gamma.value=g.gamma;
      grade.uniforms.tint.value.set(g.tint);
      grade.uniforms.shadow.value.set(g.shadow);grade.uniforms.low.value.set(g.low);
      bloom.enabled=tier.bloom;
      smaa.enabled=tier.smaa;
      // Hardware multisampling on the scene target removes stair-stepping on
      // every tier above Low before the post passes run.
      const samples=tier.smaa?4:tier.bloom?2:0;
      for(const rt of [composer.renderTarget1,composer.renderTarget2])if(rt.samples!==samples){rt.samples=samples;rt.dispose();}
    },
    setSize(w,h){composer.setSize(w,h);},
    render(t){grade.uniforms.time.value=t;composer.render();}
  };
}
