import * as T from 'three';

// Perspective three-quarter follow camera. It eases towards the centre of the
// fighters it is given and pulls back far enough to keep all of them in frame.
export const fieldOfView=42;
// Gameplay looks down at 40°: warnings stay readable and the horizon shows.
// Room entrances and boss reveals swing down to 32° for a wider view.
export const pitch=40;
export const cinematicPitch=32;
export const shotSeconds=2.4;
export const smoothing=.18;
export const portraitLimit=72;

export function createFollowCamera({near=1.5,minDistance=11,margin=1.25,tiltDegrees=pitch}={}){
  let base=tiltDegrees,shot=0,shotLeft=0;
  const camera=new T.PerspectiveCamera(fieldOfView,1,.1,220);
  const focus=new T.Vector3();
  let distance=minDistance,first=true;
  function place(){
    const degrees=base+(cinematicPitch-base)*shot;
    const tilt=T.MathUtils.degToRad(degrees);
    focus.y=1.4-.6*Math.min(1,Math.max(0,(degrees-32)/20));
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
      const fit=(spread+near)*margin/Math.tan(T.MathUtils.degToRad(camera.fov/2))/Math.max(.6,Math.min(camera.aspect,1.8));
      const wantDistance=Math.max(minDistance,fit);
      const k=first?1:1-Math.exp(-dt/smoothing);
      focus.x+=(x-focus.x)*k;focus.z+=(z-focus.z)*k;
      // A reveal eases down to the cinematic angle, holds, then eases back.
      shotLeft=Math.max(0,shotLeft-dt);
      const want=shotLeft>0?1:0;
      shot+=(want-shot)*(first?1:1-Math.exp(-dt/.6));
      distance+=(wantDistance-distance)*k;
      first=false;
      place();
    },
    // Play a room-entrance or boss-reveal shot.
    reveal(seconds=shotSeconds){shotLeft=seconds;},
    get pitch(){return base+(cinematicPitch-base)*shot;},
    // A tall screen (a phone held upright) keeps the side-to-side view of a
    // square one, so the fighter and the room around it stay in frame.
    resize(width,height){
      camera.aspect=width/Math.max(1,height);
      camera.fov=camera.aspect>=1?fieldOfView:Math.min(portraitLimit,2*T.MathUtils.radToDeg(Math.atan(Math.tan(T.MathUtils.degToRad(fieldOfView/2))/camera.aspect)));
      camera.updateProjectionMatrix();
    }
  };
}
