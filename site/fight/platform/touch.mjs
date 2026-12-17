// Touch play for phones and tablets. A thumb stick appears wherever the left
// thumb lands on the left half of the screen, and the right side holds the
// action buttons. read() is called once per frame, like the gamepad, and
// gives the stick as x and z (z is forward-back, as the simulation uses),
// the actions held, and the actions pressed since the last read.
//
// The controls show on a coarse pointer (a phone, a tablet, a Deck's touch
// screen) and the first time a finger touches the page anywhere else.

export function createTouchControls({root=globalThis.document?.body,buttons=[],deadZone=.18}={}){
  const held=new Set(),pressed=new Set();
  let x=0,z=0,stickId=null,ox=0,oy=0;
  const ui=document.createElement('div');ui.className='touch-ui';ui.setAttribute('aria-hidden','true');
  const zone=document.createElement('div');zone.className='touch-zone';
  const ring=document.createElement('div');ring.className='touch-ring';
  const knob=document.createElement('div');knob.className='touch-knob';
  ring.append(knob);zone.append(ring);
  const pad=document.createElement('div');pad.className='touch-buttons';
  const byAction=new Map();
  for(const {action,label,size} of buttons){
    const b=document.createElement('button');b.type='button';b.className='touch-button'+(size?' '+size:'');
    b.dataset.touch=action;b.textContent=label;
    const down=e=>{e.preventDefault();b.setPointerCapture?.(e.pointerId);held.add(action);pressed.add(action);b.classList.add('on');};
    const up=e=>{e.preventDefault();held.delete(action);b.classList.remove('on');};
    b.addEventListener('pointerdown',down);
    for(const t of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(t,up);
    b.addEventListener('contextmenu',e=>e.preventDefault());
    byAction.set(action,b);pad.append(b);
  }
  ui.append(zone,pad);root?.append(ui);

  const radius=()=>ring.getBoundingClientRect().width/2||60;
  zone.addEventListener('pointerdown',e=>{
    if(stickId!==null)return;
    e.preventDefault();stickId=e.pointerId;zone.setPointerCapture?.(e.pointerId);
    ox=e.clientX;oy=e.clientY;
    const box=zone.getBoundingClientRect();
    ring.style.left=(ox-box.left)+'px';ring.style.top=(oy-box.top)+'px';
    ring.classList.add('on');move(e);
  });
  function move(e){
    if(e.pointerId!==stickId)return;
    e.preventDefault();
    const r=radius();
    let dx=(e.clientX-ox)/r,dy=(e.clientY-oy)/r;
    const m=Math.hypot(dx,dy);
    if(m>1){dx/=m;dy/=m;}
    knob.style.transform=`translate(${dx*r}px,${dy*r}px)`;
    // Past the dead zone the stick reaches full speed at its rim, like a pad.
    const mm=Math.min(1,m);
    const k=mm>deadZone?(mm-deadZone)/(1-deadZone)/mm:0;
    x=dx*k;z=dy*k;
  }
  function release(e){
    if(e.pointerId!==stickId)return;
    stickId=null;x=0;z=0;knob.style.transform='';ring.classList.remove('on');
  }
  zone.addEventListener('pointermove',move);
  for(const t of ['pointerup','pointercancel','lostpointercapture'])zone.addEventListener(t,release);
  zone.addEventListener('contextmenu',e=>e.preventDefault());

  const coarse=globalThis.matchMedia?.('(pointer: coarse)');
  const show=on=>ui.classList.toggle('shown',on);
  show(Boolean(coarse?.matches));
  globalThis.addEventListener?.('pointerdown',e=>{if(e.pointerType==='touch')show(true);},{capture:true});
  coarse?.addEventListener?.('change',()=>show(coarse.matches));

  return {
    read(){
      const out={x,z,held:new Set(held),pressed:new Set(pressed),active:stickId!==null||held.size>0};
      pressed.clear();
      return out;
    },
    // Fight buttons hide outside a fight, Rest shows only near a brazier.
    showButton(action,on){byAction.get(action)?.toggleAttribute('hidden',!on);},
    get shown(){return ui.classList.contains('shown');},
    // A panel over the play area takes the touches: drop what was held.
    reset(){held.clear();pressed.clear();x=0;z=0;stickId=null;knob.style.transform='';ring.classList.remove('on');for(const b of byAction.values())b.classList.remove('on');},
    element:ui,
  };
}
