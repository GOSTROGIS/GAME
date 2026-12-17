// Quality tiers and the governor that picks one from measured frame time.
// Warnings, hit flashes and the player ring are never part of a tier.
// postScale draws the post passes at a fraction of the canvas: on integrated
// graphics (Intel UHD 730, 1912x948) Low went from 30 to 60 fps at 0.7.
export const tierOrder=Object.freeze(['ultra','high','medium','low']);
export const tiers=Object.freeze({
  ultra:{postScale:1,particles:60000,shafts:'raymarch',shaftSteps:48,reflection:'full',bloom:true,grade:true,smaa:true,shadowMap:4096,cascades:2,softShadows:true,pixelRatio:2,life:1},
  high:{postScale:1,particles:25000,shafts:'reduced',shaftSteps:20,reflection:'half',bloom:true,grade:true,smaa:true,shadowMap:2048,cascades:1,softShadows:true,pixelRatio:1.65,life:.7},
  medium:{postScale:1,particles:8000,shafts:'fake',shaftSteps:0,reflection:'sky',bloom:true,grade:true,smaa:false,shadowMap:1024,cascades:1,softShadows:true,pixelRatio:1.25,life:.45},
  low:{postScale:.7,particles:2000,shafts:'off',shaftSteps:0,reflection:'tint',bloom:false,grade:true,smaa:false,shadowMap:1024,cascades:1,softShadows:false,pixelRatio:1,life:.25}
});
export const probeSeconds=4;
export const windowSeconds=10;
export const hysteresisSeconds=2;
export const stepDownMs=18.5;
export const stepUpMs=12;
const mediumCeilingMs=33;

const median=list=>{
  const s=[...list].sort((a,b)=>a-b),m=s.length>>1;
  return s.length%2?s[m]:(s[m-1]+s[m])/2;
};
function firstTier(ms){
  if(ms<stepUpMs)return 'ultra';
  if(ms<stepDownMs)return 'high';
  if(ms<mediumCeilingMs)return 'medium';
  return 'low';
}
const atMost=(tier,ceiling)=>tierOrder.indexOf(tier)<tierOrder.indexOf(ceiling)?ceiling:tier;
const shift=(tier,by)=>tierOrder[Math.max(0,Math.min(tierOrder.length-1,tierOrder.indexOf(tier)+by))];

// sample(ms, now) takes one frame time in milliseconds at time now in seconds
// and returns the tier to render with.
export function createGovernor({locked=null}={}){
  if(locked!=null&&!tierOrder.includes(locked))throw Error('Unknown tier '+locked);
  const gov={
    tier:locked??'high',locked,decided:!!locked,windowStart:0,lastChange:-Infinity,samples:[],
    // The best tier allowed. A lost graphics context lowers it for the session.
    ceiling:'ultra',
    // One tier down, and never back above it. A locked tier stays locked.
    lower(){
      if(gov.locked)return gov.tier;
      gov.ceiling=shift(gov.tier,1);gov.tier=gov.ceiling;gov.decided=true;gov.samples=[];
      return gov.tier;
    },
    sample(ms,now){
      if(gov.locked)return gov.tier;
      gov.samples.push(ms);
      if(!gov.decided){
        if(now<probeSeconds)return gov.tier;
        gov.tier=atMost(firstTier(median(gov.samples)),gov.ceiling);
        gov.decided=true;gov.lastChange=now;gov.windowStart=now;gov.samples=[];
        return gov.tier;
      }
      if(now-gov.windowStart<windowSeconds)return gov.tier;
      const typical=median(gov.samples);
      gov.samples=[];gov.windowStart=now;
      if(now-gov.lastChange<hysteresisSeconds)return gov.tier;
      const next=atMost(typical>stepDownMs?shift(gov.tier,1):typical<stepUpMs?shift(gov.tier,-1):gov.tier,gov.ceiling);
      if(next!==gov.tier){gov.tier=next;gov.lastChange=now;}
      return gov.tier;
    }
  };
  return gov;
}
