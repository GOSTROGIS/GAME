// What the game needs from whatever runs it: a browser tab today, a desktop
// shell on Steam, possibly a console host later. Scenes ask the shell, never
// the window, for lifecycle, sizing, fullscreen and leaving. A desktop shell
// exposes globalThis.hollowMarchHost (from its preload script). Without one,
// the web behaviour below applies.

const host=globalThis.hollowMarchHost??null;

export function detectPlatform(){
  if(host?.platform)return host.platform;          // 'steam' | 'steamdeck' | 'xbox'
  return 'web';
}

// The values design-system/tokens/screen.css reads. --ui-scale follows the
// window height, 1 at 800 px tall, up to 2.25 for a 4K television.
// --text-scale is the player's text-size option.
export const textSizes=Object.freeze([1,1.25,1.5]);
export function uiScaleFor(height){return Math.min(2.25,Math.max(1,height/800));}

export function createShell({storage=null,root=globalThis.document?.documentElement}={}){
  const platform=detectPlatform();
  const textKey='hollow-march:text-size:v1';
  const suspendFns=new Set(),resumeFns=new Set(),blurFns=new Set(),scaleFns=new Set();
  // Consoles and the Deck are read from further away: start a size up there.
  const defaultText=platform==='xbox'?1.25:1;
  let textScale=Number(storage?.getItem(textKey))||defaultText;
  if(!textSizes.includes(textScale))textScale=defaultText;
  let uiScale=1;

  function applyScale(){
    uiScale=uiScaleFor(globalThis.innerHeight||800);
    root?.style.setProperty('--ui-scale',uiScale.toFixed(3));
    root?.style.setProperty('--text-scale',String(textScale));
    if(root)root.dataset.platform=platform;
    for(const fn of scaleFns)fn({uiScale,textScale});
  }

  // Suspend covers a hidden tab, a minimised window, a sleeping Deck and a
  // console putting the game in the background. Resume never unpauses play:
  // scenes resume into their pause state.
  let suspended=false;
  const suspend=()=>{if(suspended)return;suspended=true;for(const fn of suspendFns)fn();};
  const resume=()=>{if(!suspended)return;suspended=false;for(const fn of resumeFns)fn();};
  const onVisibility=()=>document.hidden?suspend():resume();
  const onBlur=()=>{for(const fn of blurFns)fn();};
  globalThis.addEventListener?.('resize',applyScale);
  globalThis.document?.addEventListener('visibilitychange',onVisibility);
  globalThis.addEventListener?.('pagehide',suspend);
  globalThis.addEventListener?.('blur',onBlur);
  host?.onSuspend?.(suspend);
  host?.onResume?.(resume);

  // Moving a window between monitors changes the pixel ratio. Listen for the
  // ratio in force now, and again after every change.
  const ratioFns=new Set();
  let ratioQuery=null;
  function watchRatio(){
    if(!globalThis.matchMedia)return;
    ratioQuery?.removeEventListener('change',onRatio);
    ratioQuery=matchMedia(`(resolution: ${globalThis.devicePixelRatio||1}dppx)`);
    ratioQuery.addEventListener('change',onRatio);
  }
  function onRatio(){watchRatio();for(const fn of ratioFns)fn(globalThis.devicePixelRatio||1);}
  watchRatio();

  // Alt and Enter toggles fullscreen on every platform that allows it.
  globalThis.addEventListener?.('keydown',e=>{
    if(e.code==='Enter'&&e.altKey&&!e.repeat){e.preventDefault();shell.setFullscreen(!shell.fullscreen);}
  });

  const shell={
    platform,
    features:Object.freeze({
      quit:Boolean(host?.quit),
      fullscreen:Boolean(host?.setFullscreen||globalThis.document?.documentElement?.requestFullscreen),
      cloud:Boolean(host?.cloud),
      achievements:Boolean(host?.achievement),
      textEntry:Boolean(host?.textInput),
      // Links that leave the game (model archive, profile pages) exist only on the web.
      webLinks:platform==='web',
    }),
    get uiScale(){return uiScale;},
    get textScale(){return textScale;},
    setTextScale(value){
      if(!textSizes.includes(value))throw RangeError('Text size must be one of '+textSizes.join(', '));
      textScale=value;storage?.setItem(textKey,String(value));applyScale();
    },
    onScale(fn){scaleFns.add(fn);return()=>scaleFns.delete(fn);},
    onSuspend(fn){suspendFns.add(fn);return()=>suspendFns.delete(fn);},
    onResume(fn){resumeFns.add(fn);return()=>resumeFns.delete(fn);},
    onBlur(fn){blurFns.add(fn);return()=>blurFns.delete(fn);},
    onPixelRatio(fn){ratioFns.add(fn);return()=>ratioFns.delete(fn);},
    get suspended(){return suspended;},
    get fullscreen(){return host?.fullscreen??Boolean(globalThis.document?.fullscreenElement);},
    async setFullscreen(on){
      if(host?.setFullscreen)return host.setFullscreen(on);
      try{
        if(on&&!document.fullscreenElement)await document.documentElement.requestFullscreen();
        else if(!on&&document.fullscreenElement)await document.exitFullscreen();
      }catch{}
    },
    // Scene changes. On the web each scene is its own page, so this navigates.
    go(scene,params={}){
      const pages={title:'fight/title/',courtyard:'fight/courtyard/',dungeon:'fight/dungeon/',map:'fight/hub/',journal:'fight/journal/'};
      if(!pages[scene])throw Error('Unknown scene '+scene);
      const base=new URL(pages[scene],siteRoot());
      for(const [k,v] of Object.entries(params))if(v!=null)base.searchParams.set(k,String(v));
      location.href=base.href;
    },
    // Leaving writes everything first. Only a desktop shell can actually quit.
    async quit(){
      suspend();
      await storage?.flush?.();
      host?.quit?.();
    },
    achievement(id){host?.achievement?.(id);},
    richPresence(text){host?.richPresence?.(text);},
  };
  applyScale();
  return shell;
}

// The site root, found from this module's own address so it works from any page.
function siteRoot(){return new URL('../../',import.meta.url);}

// A canvas's WebGL context can be lost when a Deck sleeps or a driver resets.
// The scene pauses, says so, and rebuilds when the context comes back.
export function guardContext(canvas,{onLost,onRestored}){
  const lost=e=>{e.preventDefault();onLost?.();};
  const restored=()=>onRestored?.();
  canvas.addEventListener('webglcontextlost',lost);
  canvas.addEventListener('webglcontextrestored',restored);
  return()=>{canvas.removeEventListener('webglcontextlost',lost);canvas.removeEventListener('webglcontextrestored',restored);};
}

// Keep a page's draw loop through a lost WebGL context. A phone under memory
// pressure or a driver reset takes the context away. The loop stops and a note
// says why. When the context comes back the governor steps down a tier, so the
// same load is less likely to lose it again, and the loop starts again.
export function keepDrawing(canvas,{stop,start,lower}){
  let note=null,lost=false;
  const say=on=>{
    note??=Object.assign(document.createElement('p'),{id:'nogl',role:'status',
      textContent:'The graphics were reset. The picture returns in a moment.'});
    if(on)document.body.append(note);else note.remove();
  };
  guardContext(canvas,{
    onLost(){lost=true;stop();say(true);},
    onRestored(){lost=false;lower();say(false);start();}
  });
  return {get lost(){return lost;}};
}
