import * as T from 'three';

// Perspective three-quarter follow camera. It eases towards the centre of the
// fighters it is given and pulls back far enough to keep all of them in frame.
export const fieldOfView=42;
export const pitch=52;
export const smoothing=.18;

export function createFollowCamera({near=1.5,minDistance=11,margin=1.25,tiltDegrees=pitch}={}){
  const camera=new T.PerspectiveCamera(fieldOfView,1,.1,220);
  const focus=new T.Vector3();
  let distance=minDistance,first=true;
  const tilt=T.MathUtils.degToRad(tiltDegrees);
  function place(){
    camera.position.set(focus.x,focus.y+Math.sin(tilt)*distance,focus.z+Math.cos(tilt)*distance);
    camera.lookAt(focus);
  }
  return {
    camera,
    // points: [{x, z}] in ground space. dt in seconds.
    update(points,dt){
      if(!points.length)return;
      let x=0,z=0;
      for(const p of points){x+=p.x;z+=p.z;}
      x/=points.length;z/=points.length;
      let spread=0;
      for(const p of points)spread=Math.max(spread,Math.hypot(p.x-x,p.z-z));
      const fit=(spread+near)*margin/Math.tan(T.MathUtils.degToRad(fieldOfView/2))/Math.max(.6,Math.min(camera.aspect,1.8));
      const wantDistance=Math.max(minDistance,fit);
      const k=first?1:1-Math.exp(-dt/smoothing);
      focus.x+=(x-focus.x)*k;focus.z+=(z-focus.z)*k;focus.y=tiltDegrees<45?1.4:.8;
      distance+=(wantDistance-distance)*k;
      first=false;
      place();
    },
    resize(width,height){camera.aspect=width/Math.max(1,height);camera.updateProjectionMatrix();}
  };
}
