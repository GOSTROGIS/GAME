// Region atmosphere presets: a style plus per-region overrides. Objects merge,
// lists replace, so a region's weather list stands on its own.
import data from '../data/regions.json' with {type:'json'};

export const styles=Object.freeze(Object.keys(data.styles));
export const regions=Object.freeze(Object.keys(data.regions));
export const weatherKinds=Object.freeze(['rain','snow','embers','dust','spores']);
export const lifeKinds=Object.freeze(['moths','lanternflies','wisps','crows']);

function merge(base,over){
  if(Array.isArray(over)||typeof over!=='object'||over===null)return structuredClone(over);
  const out=structuredClone(base??{});
  for(const [k,v] of Object.entries(over))out[k]=merge(out[k],v);
  return out;
}
// The preset for a region name or a style name.
export function presetFor(name){
  const region=data.regions[name];
  if(region){
    const {style,...over}=region;
    return {...merge(data.styles[style],over),style,region:name};
  }
  if(data.styles[name])return {...structuredClone(data.styles[name]),style:name,region:null};
  throw Error('Unknown region or style '+name);
}

const hex=v=>typeof v==='string'&&/^#[0-9a-f]{6}$/i.test(v);
const within=(v,lo,hi)=>Number.isFinite(v)&&v>=lo&&v<=hi;
// Problems with one resolved preset. An empty list means it is usable.
export function problems(p){
  const out=[],need=(ok,what)=>{if(!ok)out.push(what);};
  need(hex(p.sky?.zenith)&&hex(p.sky?.horizon)&&hex(p.sky?.sun),'sky colours');
  need(within(p.sky?.elevation,-10,90)&&within(p.sky?.azimuth,0,360)&&typeof p.sky?.night==='boolean','sky angles');
  need(hex(p.fog?.color)&&within(p.fog?.density,0,.2)&&within(p.fog?.height,.1,6),'fog');
  need(within(p.wind?.direction,0,360)&&within(p.wind?.base,0,5)&&within(p.wind?.gust,0,8)&&within(p.wind?.gustPeriod,2,60),'wind');
  need(Array.isArray(p.weather)&&p.weather.every(w=>weatherKinds.includes(w.kind)&&within(w.intensity,0,1)),'weather');
  need(typeof p.water?.present==='boolean'&&hex(p.water?.color)&&within(p.water?.level,-.5,.5),'water');
  need(hex(p.ground?.color)&&['wetness','frost','snow'].every(k=>within(p.ground?.[k],0,1)),'ground');
  need(within(p.grade?.saturation,0,2)&&within(p.grade?.contrast,.5,2)&&within(p.grade?.gamma,.5,2)&&hex(p.grade?.tint)&&hex(p.grade?.shadow)&&hex(p.grade?.low),'grade');
  need(typeof p.features?.floes==='boolean'&&within(p.features?.lava,0,1)&&typeof p.features?.shrines==='boolean','features');
  need(within(p.light?.key,0,10)&&hex(p.light?.color)&&hex(p.light?.lamp),'light');
  need(Array.isArray(p.life)&&p.life.every(l=>lifeKinds.includes(l.kind)&&Number.isInteger(l.count)&&l.count>=0&&l.count<=500),'life');
  return out;
}
