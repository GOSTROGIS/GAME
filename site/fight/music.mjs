// Music. The score is the one written for Hollow March Tactics, which keeps
// it in site/tactics/music with its index, score.json. This game reads it
// from there and never writes to it.
//
// A piece is either layered (bed, pulse, drive and peak, looping together,
// mixed by how hot the moment is) or a single file. A piece marked once is a
// short sting: it plays over the music, which dips under it, and does not loop.
// Which piece plays where is in data/music-cues.json, built by
// tools/music/build-cues.mjs.
import { keys } from './platform/storage.mjs';

const base=new URL('../tactics/music/',import.meta.url);
const cuesUrl=new URL('./data/music-cues.json',import.meta.url);

// The pieces each place plays.
export const scenes=Object.freeze({
  title:'hollow_march', yard:'the_company', map:'the_map', book:'told_again', rest:'the_road_at_rest',
  floorDone:'kept', routeDone:'kept_by_everyone', fallen:'taken', quest:'kept_for_supper'
});

let cuesFor=null;
export const cues=()=>cuesFor??=fetch(cuesUrl).then(r=>r.ok?r.json():null).catch(()=>null);
// The fighting piece for an opponent, or the region's own when it has none.
export async function fightPiece(opponent,region){
  const c=await cues();
  return c?.opponents[opponent]??c?.regionFights[region]??'fight_bell_wardens';
}
export async function regionPiece(region){return (await cues())?.regions[region]??scenes.yard;}

// How hot a fight is, from 0 to 1: foes still standing, how hurt the player
// is, and whether a guardian is in the room.
export function heatOf(fight,{boss=false}={}){
  if(!fight||fight.phase!=='playing')return boss?.2:.1;
  const share=a=>a.stats?.hp?Math.max(0,a.hp)/a.stats.hp:1;
  const me=fight.actors[0],foes=fight.actors.filter(a=>a.side==='foes');
  const foeLeft=foes.length?foes.reduce((s,a)=>s+(a.downed?0:share(a)),0)/foes.length:0;
  const hurt=1-share(me);
  return Math.max(0,Math.min(1,.22+.3*(1-foeLeft)+.45*hurt+(boss?.18:0)));
}

// Each layer's level at a heat. The bed carries the quiet, the pulse comes
// in early, the drive at the middle, and the peak only near the end.
const ramp=(x,a,b)=>Math.max(0,Math.min(1,(x-a)/(b-a)));
export function layerLevels(h){
  return {bed:1.5-.6*ramp(h,.2,.65),pulse:ramp(h,.1,.3)*(1.25-.3*ramp(h,.35,.65)),drive:ramp(h,.32,.58),peak:ramp(h,.64,.9)};
}

export function createMusic({storage}={}){
  let volume=Number(storage?.getItem?.(keys.music)??.8);
  if(!Number.isFinite(volume))volume=.8;
  let ctx=null,out=null,bus=null,stingBus=null,index=null,now=null,want=null,heat=0;
  const files=new Map();
  const Context=globalThis.AudioContext??globalThis.webkitAudioContext;

  function open(){
    if(ctx||!Context)return;
    try{ctx=new Context();}catch{return;}
    out=ctx.createGain();out.gain.value=volume;out.connect(ctx.destination);
    bus=ctx.createGain();bus.connect(out);
    stingBus=ctx.createGain();stingBus.connect(out);
    if(want)play(want,true);
  }
  // Browsers start sound only after the player touches the page.
  const wake=()=>{open();if(ctx?.state!=='running')ctx?.resume().catch(()=>{});};
  for(const e of ['pointerdown','keydown','touchend'])globalThis.addEventListener?.(e,wake,{capture:true,passive:true});
  globalThis.document?.addEventListener('visibilitychange',()=>{if(ctx)document.hidden?ctx.suspend():ctx.resume().catch(()=>{});});

  const score=()=>index??=fetch(new URL('score.json',base)).then(r=>r.ok?r.json():null).catch(()=>null);
  function file(name){
    if(!files.has(name))files.set(name,fetch(new URL(name+'.mp3',base)).then(r=>{if(!r.ok)throw Error(name);return r.arrayBuffer();})
      .then(b=>new Promise((ok,no)=>ctx.decodeAudioData(b,ok,no))).catch(()=>{files.delete(name);return null;}));
    return files.get(name);
  }
  function fadeOut(piece,seconds){
    if(!piece)return;
    const t=ctx.currentTime;
    piece.gain.gain.cancelScheduledValues(t);piece.gain.gain.setTargetAtTime(0,t,seconds/3);
    for(const s of piece.sources)s.stop(t+seconds*2);
  }
  function mix(instant){
    if(!now?.layers.bed)return;
    const t=ctx.currentTime;
    for(const [layer,level] of Object.entries(layerLevels(heat))){
      const g=now.layers[layer]?.gain;if(!g)continue;
      if(instant)g.setValueAtTime(level,t);
      else{g.cancelScheduledValues(t);g.setTargetAtTime(level,t,level>g.value?.6:1.6);}
    }
  }
  // Start a looping piece, unless it is already playing.
  async function play(name,force=false){
    if(!name||(want===name&&!force&&(now||!ctx)))return;
    want=name;
    if(!ctx||!volume)return;
    const about=(await score())?.[name];
    if(!about||want!==name||about.once)return;
    const layers=about.layers??['all'];
    const buffers=await Promise.all(layers.map(l=>file(name+'.'+l)));
    if(want!==name||buffers.some(b=>!b))return;
    for(const k of files.keys())if(!k.startsWith(name+'.'))files.delete(k);
    fadeOut(now,1.5);
    const gain=ctx.createGain(),start=ctx.currentTime+.1;
    gain.gain.setValueAtTime(1e-4,start);gain.gain.setTargetAtTime(1,start,.5);gain.connect(bus);
    now={name,gain,layers:{},sources:buffers.map((b,i)=>{
      const s=ctx.createBufferSource(),g=ctx.createGain();
      s.buffer=b;s.loop=true;s.loopStart=about.edge;s.loopEnd=about.edge+about.seconds;
      s.connect(g);g.connect(gain);s.start(start,about.edge);
      return Object.assign(s,{gain:g.gain});
    })};
    layers.forEach((l,i)=>now.layers[l]=now.sources[i]);
    mix(true);
  }
  // A short sting over the music, which dips while it sounds.
  async function sting(name){
    if(!ctx||ctx.state!=='running'||!volume)return;
    const about=(await score())?.[name];
    if(!about?.once)return;
    const b=await file(name);if(!b)return;
    const s=ctx.createBufferSource(),t=ctx.currentTime;
    s.buffer=b;s.connect(stingBus);s.start(t);
    bus.gain.cancelScheduledValues(t);bus.gain.setTargetAtTime(.25,t,.3);
    bus.gain.setTargetAtTime(1,t+Math.max(1,b.duration-2),1.2);
  }
  return {
    play,sting,
    get state(){return {context:ctx?.state??null,want,playing:now?.name??null,heat};},
    heat(h){heat=Math.max(0,Math.min(1,h));if(ctx&&now)mix(false);},
    stop(seconds=1.5){want=null;if(ctx&&now){fadeOut(now,seconds);now=null;}},
    get volume(){return volume;},
    get playing(){return now?.name??null;},
    setVolume(v){
      volume=Math.max(0,Math.min(1,v));storage?.setItem?.(keys.music,String(volume));
      if(out)out.gain.setTargetAtTime(volume,ctx.currentTime,.05);
      if(volume&&want&&!now)play(want,true);
    }
  };
}
