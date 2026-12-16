// One input layer for keyboard, gamepad and touch. Pages ask for actions
// (confirm, back, menu, and the four directions), never for keys or buttons,
// so a desktop or console shell can swap the backend without touching them.
// poll() is called once a frame. It returns the stick or arrow direction as
// move, the actions pressed since the last poll, and the device used last so
// prompts can show matching glyphs.

export const actions=Object.freeze(['confirm','back','menu','left','right','up','down']);

const keyMap={
  ArrowLeft:'left',KeyA:'left',ArrowRight:'right',KeyD:'right',
  ArrowUp:'up',KeyW:'up',ArrowDown:'down',KeyS:'down',
  Enter:'confirm',Space:'confirm',NumpadEnter:'confirm',
  Escape:'back',Backspace:'back',Tab:'menu',
};
// Standard gamepad mapping: A, B, Start and the d-pad.
const padMap={0:'confirm',1:'back',9:'menu',12:'up',13:'down',14:'left',15:'right'};
const deadZone=.35;

export function createInput({target=globalThis.window,keys=keyMap}={}){
  const held=new Set(),pressed=new Set(),padHeld=new Set();
  let device='keyboard',stickDir=null;

  const onDown=e=>{
    const action=keys[e.code];
    if(!action)return;
    // Leave typing in fields alone, and let Tab move focus inside dialogs.
    if(e.target?.closest?.('input,textarea,select'))return;
    if(action==='menu'&&e.target?.closest?.('dialog'))return;
    e.preventDefault();
    device='keyboard';
    if(!e.repeat)pressed.add(action);
    held.add(action);
  };
  const onUp=e=>{const action=keys[e.code];if(action)held.delete(action);};
  const onBlur=()=>held.clear();
  target?.addEventListener('keydown',onDown);
  target?.addEventListener('keyup',onUp);
  target?.addEventListener('blur',onBlur);

  function readPads(){
    const pads=globalThis.navigator?.getGamepads?.()??[];
    let x=0,y=0;
    const now=new Set();
    for(const pad of pads){
      if(!pad||!pad.connected)continue;
      for(const [i,action] of Object.entries(padMap))if(pad.buttons[i]?.pressed)now.add(action);
      const [ax=0,ay=0]=pad.axes;
      if(Math.hypot(ax,ay)>deadZone){x=ax;y=ay;}
    }
    // The stick acts as a d-pad too: one step each time it leaves the centre
    // or changes direction, like a held key would on its first press.
    let dir=null;
    if(Math.hypot(x,y)>deadZone)dir=Math.abs(x)>Math.abs(y)?(x<0?'left':'right'):(y<0?'up':'down');
    if(dir&&dir!==stickDir){pressed.add(dir);device='gamepad';}
    stickDir=dir;
    for(const action of now)if(!padHeld.has(action)){pressed.add(action);device='gamepad';}
    padHeld.clear();for(const action of now)padHeld.add(action);
    return {x,y};
  }

  return {
    poll(){
      const stick=readPads();
      let x=stick.x,y=stick.y;
      if(!x&&!y){
        x=(held.has('right')||padHeld.has('right')?1:0)-(held.has('left')||padHeld.has('left')?1:0);
        y=(held.has('down')||padHeld.has('down')?1:0)-(held.has('up')||padHeld.has('up')?1:0);
      }
      const out={move:{x,y},pressed:new Set(pressed),device};
      pressed.clear();
      return out;
    },
    // The page does its own hit testing for taps and clicks, then reports the
    // action here so it reaches the same code as a key or button.
    tap(action){
      if(!actions.includes(action))throw Error('Unknown action: '+action);
      pressed.add(action);device='touch';
    },
    get device(){return device;},
    dispose(){
      target?.removeEventListener('keydown',onDown);
      target?.removeEventListener('keyup',onUp);
      target?.removeEventListener('blur',onBlur);
    },
  };
}

// Button prompts come from here and nowhere else, so "Enter" on a keyboard
// reads "A" on a controller and "Tap" on a touch screen.
const glyphs={
  keyboard:{confirm:'Enter',back:'Esc',menu:'Tab',move:'Arrows'},
  gamepad:{confirm:'A',back:'B',menu:'Menu',move:'Stick'},
  touch:{confirm:'Tap',back:'Back',menu:'Menu',move:'Tap'},
};
export const prompt=(device,action)=>(glyphs[device]??glyphs.keyboard)[action]??action;
