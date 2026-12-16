import * as T from 'three';

// Exponential height fog. Density falls off with height, so fog fills hollows
// and lies along the ground but thins to nothing above head height. The optical
// depth is integrated along each view ray, and the result is capped so fog can
// never become an opaque wall.
//
// three.js only refreshes fogColor, fogNear and fogFar for a linear Fog, so a
// HeightFog stores its density in `near` and its falloff height in `far`.
export class HeightFog extends T.Fog{
  constructor(color,density,height){super(color,density,height);this.isHeightFog=true;}
  get density(){return this.near;}
  set density(v){this.near=v;}
  get height(){return this.far;}
  set height(v){this.far=v;}
}
export const maxFog=.88;

let installed=false;
// Replace the fog shader chunks once, before any material compiles.
export function installHeightFog(){
  if(installed)return;
  installed=true;
  const C=T.ShaderChunk;
  C.fog_pars_vertex=`#ifdef USE_FOG
  varying float vFogDepth;
  varying vec3 vFogWorld;
#endif`;
  // View space back to world space: the view rotation is orthonormal.
  C.fog_vertex=`#ifdef USE_FOG
  vFogDepth=-mvPosition.z;
  vFogWorld=transpose(mat3(viewMatrix))*(mvPosition.xyz-viewMatrix[3].xyz);
#endif`;
  C.fog_pars_fragment=`#ifdef USE_FOG
  uniform vec3 fogColor;
  varying float vFogDepth;
  varying vec3 vFogWorld;
  #ifdef FOG_EXP2
    uniform float fogDensity;
  #else
    uniform float fogNear;
    uniform float fogFar;
  #endif
#endif`;
  C.fog_fragment=`#ifdef USE_FOG
  #ifdef FOG_EXP2
    float fogFactor=1.0-exp(-fogDensity*fogDensity*vFogDepth*vFogDepth);
  #else
    float fogH=max(fogFar,.05);
    float fogY=vFogWorld.y;
    float camY=cameraPosition.y;
    float fogDy=camY-fogY;
    float fogBase=exp(-max(fogY,-2.0)/fogH);
    float fogOd=abs(fogDy)>1e-3
      ? fogNear*vFogDepth*fogH*(fogBase-exp(-camY/fogH))/fogDy
      : fogNear*vFogDepth*fogBase;
    float fogFactor=min(1.0-exp(-max(fogOd,0.0)),${maxFog.toFixed(2)});
  #endif
  gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor,fogFactor);
#endif`;
}
