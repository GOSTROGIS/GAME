import * as T from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { createSky } from './atmosphere/sky.mjs';
import { HeightFog, installHeightFog } from './atmosphere/fog.mjs';
import { createWeather } from './atmosphere/weather.mjs';
import { createWater } from './atmosphere/water.mjs';
import { applySurface, surfaceUniforms } from './atmosphere/surface.mjs';
import { createPost } from './atmosphere/post.mjs';
import { buildRoom, propUniforms } from './rooms.mjs';
import { createLife } from './atmosphere/life.mjs';
import { createShafts } from './atmosphere/shafts.mjs';
import { windAt } from './wind.mjs';
import { tiers } from './quality.mjs';
import { disposeTree } from './dispose.mjs';

installHeightFog();

// One room's world: sky, light, fog, water, weather, surfaces and post.
// apply(preset, tierName) rebuilds what depends on either; update(t, dt, focus)
// animates; render(t) draws through the post stack.
export function createAtmosphere(renderer){
  renderer.shadowMap.enabled=true;
  renderer.toneMapping=T.ACESFilmicToneMapping;
  renderer.toneMappingExposure=.92;
  const scene=new T.Scene();
  const pm=new T.PMREMGenerator(renderer),env=pm.fromScene(new RoomEnvironment(),.04);
  scene.environment=env.texture;scene.environmentIntensity=.35;pm.dispose();
  const sky=createSky();scene.add(sky.mesh);
  const sun=new T.DirectionalLight(0xffffff,2);sun.castShadow=true;
  sun.shadow.normalBias=.03;sun.shadow.bias=-.0004;
  Object.assign(sun.shadow.camera,{left:-15,right:15,top:12,bottom:-12,near:1,far:60});
  scene.add(sun,sun.target);
  const hemi=new T.HemisphereLight(0xffffff,0x333333,1);scene.add(hemi);
  const weather=createWeather(tiers.ultra.particles);scene.add(weather.root);
  const water=createWater();scene.add(water.mesh);
  const life=createLife();scene.add(life.root);
  const shafts=createShafts();scene.add(shafts.beams);
  let room=null,preset=null,tier=null,roomShape='null';
  const state={settle:0};
  const api={
    scene,sun,water,weather,shafts,life,direct:false,
    get preset(){return preset;},get tier(){return tier;},get room(){return room;},
    // layout: {half, openings} for a dungeon room of another size, with gaps
    // in the boulder ring where its doors are. The lab passes none.
    apply(nextPreset,tierName,camera,layout){
      const shape=JSON.stringify(layout??null);
      const changed=nextPreset!==preset||shape!==roomShape;
      preset=nextPreset;tier=tiers[tierName];roomShape=shape;
      if(changed){
        // Rooms are rebuilt on every door in a dungeon, so free the old one.
        if(room){scene.remove(room.root);disposeTree(room.root);}
        room=buildRoom(preset.style,preset,layout?.half,layout?.openings);
        scene.add(room.root);
        state.settle=0;
      }
      const dir=sky.apply(preset);
      sun.color.set(preset.light.color);sun.intensity=preset.light.key;
      sun.position.copy(dir).multiplyScalar(30);
      hemi.color.set(preset.sky.zenith).lerp(new T.Color(0xffffff),.55);
      hemi.groundColor.set(preset.ground.color).multiplyScalar(.45);
      hemi.intensity=preset.sky.night?.55:.85;
      scene.fog=new HeightFog(preset.fog.color,preset.fog.density,preset.fog.height);
      applySurface(preset.ground);
      water.apply(preset,tier,room.halfSize);water.setSun(dir);
      weather.apply(preset.weather,tier);
      life.apply(preset.life,tier,{lamps:room.lights.map(l=>l.position),half:room.halfSize});
      sun.shadow.mapSize.set(tier.shadowMap,tier.shadowMap);
      sun.shadow.map?.dispose();sun.shadow.map=null;
      renderer.shadowMap.type=tier.softShadows?T.PCFSoftShadowMap:T.PCFShadowMap;
      renderer.setPixelRatio(Math.min(globalThis.devicePixelRatio??1,tier.pixelRatio));
      shafts.apply(preset,tier,dir,room.lights.map(l=>l.position),room.halfSize);
      for(const l of room.lights)l.userData.base??=l.intensity;
      if(!api.post)api.post=createPost(renderer,scene,camera,shafts);
      api.post.apply(preset,tier);
      return api;
    },
    update(t,dt,focus,camera,player){
      const wind=windAt(preset.wind,t);
      propUniforms.windTime.value=t;propUniforms.windDir.value.set(wind.x,wind.z);propUniforms.windStrength.value=wind.strength;
      life.update(t,player);
      // Snow settles over the first minute in a room.
      state.settle=Math.min(1,state.settle+dt/60);
      surfaceUniforms.settle.value=.35+.65*state.settle;
      sky.update(t,camera);
      weather.update(t,wind,focus);
      water.update(t,wind);
      sun.target.position.set(focus.x,0,focus.z);
      sun.position.set(focus.x,0,focus.z).addScaledVector(sky.mesh.material.uniforms.sunDir.value,30);
      for(const l of room.lights)l.intensity=l.userData.base*(.85+.15*Math.sin(t*9+l.position.x*3)*Math.sin(t*5.3+l.position.z));
      shafts.update(t);
      return wind;
    },
    render(t,camera){
      water.reflect(renderer,scene,camera);
      api.post.march.enabled=shafts.prepare(renderer,scene,camera,sun,[weather.root,life.root,sky.mesh,shafts.beams,water.mesh]);
      // direct: skip the post chain and let the renderer tone-map straight to the screen.
      if(api.direct){renderer.setRenderTarget(null);renderer.render(scene,camera);}
      else api.post.render(t);
    },
    // Jump the snow and frost build-up, 0 to 1, for previews and screenshots.
    settle(v){state.settle=v;},
    setSize(w,h){api.post?.setSize(w,h);}
  };
  return api;
}
