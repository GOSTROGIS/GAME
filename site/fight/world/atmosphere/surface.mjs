// Weather on standard materials. Wetness darkens albedo and lowers roughness,
// with puddles collecting in noise hollows. Frost creeps in as pale crystalline
// patches. Snow settles only on surfaces that face up and grows over time.
const shared={wetness:{value:0},frost:{value:0},snow:{value:0},settle:{value:1}};
export const surfaceUniforms=shared;

const noise=`
float sHash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float sNoise(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.0-2.0*f);
  return mix(mix(sHash(i),sHash(i+vec2(1,0)),u.x),mix(sHash(i+vec2(0,1)),sHash(i+vec2(1,1)),u.x),u.y);}
float sFbm(vec2 p){float v=0.0,a=.5;for(int i=0;i<4;i++){v+=a*sNoise(p);p*=2.03;a*=.5;}return v;}`;

// Patch a MeshStandardMaterial in place. Returns the material.
export function weatherize(material,{exposed=1}={}){
  material.onBeforeCompile=shader=>{
    Object.assign(shader.uniforms,shared);
    shader.uniforms.exposed={value:exposed};
    shader.vertexShader=shader.vertexShader
      .replace('#include <common>','#include <common>\nvarying vec3 vSurfWorld;varying vec3 vSurfNormal;')
      .replace('#include <project_vertex>','#include <project_vertex>\nvSurfWorld=(modelMatrix*vec4(transformed,1.0)).xyz;vSurfNormal=normalize(mat3(modelMatrix)*objectNormal);');
    shader.fragmentShader=shader.fragmentShader
      .replace('#include <common>','#include <common>\nuniform float wetness,frost,snow,settle,exposed;varying vec3 vSurfWorld;varying vec3 vSurfNormal;'+noise+'\nfloat sPuddle=0.0;float sSnow=0.0;float sFrost=0.0;')
      .replace('#include <map_fragment>',`#include <map_fragment>
  {
    vec2 q=vSurfWorld.xz;
    float up=clamp(normalize(vSurfNormal).y,0.0,1.0);
    float n=sFbm(q*.55);
    sPuddle=smoothstep(.5,.66,sFbm(q*.32+3.7))*wetness*up*exposed;
    float wet=clamp(wetness*exposed*.75+sPuddle,0.0,1.0);
    diffuseColor.rgb*=mix(1.0,.48,wet);
    sFrost=smoothstep(.5,.72,sFbm(q*1.7+11.0)+frost*.4-.3)*frost*exposed;
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.78,.86,.94),sFrost*.65);
    float cover=snow*settle*exposed;
    float drift=sFbm(q*1.9+5.0)*.65+sFbm(q*6.0)*.35;
    sSnow=smoothstep(.55,.95,up)*smoothstep(.38,.78,drift+cover*.5-.22)*min(1.0,cover*1.5);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.93,.95,.98),sSnow);
  }`)
      .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
  roughnessFactor=mix(roughnessFactor,.08,sPuddle);
  roughnessFactor=mix(roughnessFactor,roughnessFactor*.55,clamp(wetness*exposed,0.0,1.0));
  roughnessFactor=mix(roughnessFactor,.35,sFrost*.6);
  roughnessFactor=mix(roughnessFactor,.85,sSnow);`);
  };
  material.customProgramCacheKey=()=>'weatherized';
  return material;
}
// Set the room's weather on every patched material at once.
export function applySurface(ground){
  shared.wetness.value=ground.wetness;
  shared.frost.value=ground.frost;
  shared.snow.value=ground.snow;
}
