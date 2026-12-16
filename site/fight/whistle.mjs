import { gameStorage } from './platform/storage.mjs';
// Follow the authored attack frames, so slow rendering cannot outrun the warning.
// Each note gives its onset at 24 fps, pitch in Hz and duration in seconds.
const warnings = new Map([
  ['kilnwhistle_runner', {
    label:'Runner charge sound', title:'Play a rising whistle before the Runner charges',
    notes:[[7,440,.28],[13,523.25,.28],[18,659.25,.28],[22,783.99,.42]]
  }],
  ['organ_pipe_viper', {
    label:'Viper pipe sound', title:'Sidestep when the short pipe answers the long one',
    pipe:true, notes:[[7,196,10/24],[20,293.665,7/24]]
  }]
]);
const preference = 'hollow-march:yard-whistle:v1';

export function createWhistle(button, getWorld, Context=globalThis.AudioContext??globalThis.webkitAudioContext){
  let warning, context, enabled=false, version=-1, next=0;
  const voices=new Set();
  try{enabled=gameStorage().getItem(preference)==='on';}catch{}

  function label(){
    button.disabled=!Context;
    button.textContent=Context?(enabled?'Sound on':'Sound off'):'No audio';
    button.setAttribute('aria-pressed',String(!!Context&&enabled));
  }
  function stop(){
    version=-1;
    for(const {osc,gain} of voices){
      const now=context.currentTime;
      const level=gain.value;
      gain.cancelScheduledValues(now);
      gain.setValueAtTime(level,now);
      gain.linearRampToValueAtTime(0,now+.012);
      osc.stop(now+.015);
    }
    voices.clear();
  }
  function select(opponent){
    stop();
    warning=warnings.get(opponent);
    button.hidden=!warning;
    if(warning){
      button.setAttribute('aria-label',warning.label);
      button.title=warning.title;
    }
  }
  function unavailable(){
    stop();
    Context=null;
    label();
  }
  // Start or resume only from a play or sound-button gesture. Skip past
  // notes when unmuting or resuming partway through a charge.
  function start(){
    stop();
    const {phase,enemy}=getWorld();
    if(!warning||!enabled||!Context||button.hidden||phase!=='playing')return;
    try{
      context??=new Context();
      if(context.state!=='running')context.resume().catch(unavailable);
      if(enemy.clip==='Attack'){
        version=enemy.version;
        next=warning.notes.filter(([frame])=>frame/24<=enemy.age).length;
      }
    }catch{unavailable();}
  }
  function breath(hz,duration){
    const now=context.currentTime;
    // A steady organ tone with a soft third harmonic distinguishes the
    // Viper from the Runner's airy, bending whistle.
    const partials=warning.pipe?[[1,.043],[2,.009],[3,.004]]:[[1,.043],[2.016,.0045]];
    for(const [ratio,level] of partials){
      const osc=context.createOscillator(),amp=context.createGain();
      const voice={osc,gain:amp.gain};
      osc.frequency.setValueAtTime(hz*ratio*(warning.pipe?1:.945),now);
      if(!warning.pipe)osc.frequency.exponentialRampToValueAtTime(hz*ratio*1.04,now+duration);
      amp.gain.setValueAtTime(0,now);
      amp.gain.linearRampToValueAtTime(level,now+.035);
      if(warning.pipe)amp.gain.linearRampToValueAtTime(level*.72,now+duration-.09);
      amp.gain.exponentialRampToValueAtTime(.0001,now+duration);
      osc.connect(amp);
      amp.connect(context.destination);
      osc.onended=()=>{voices.delete(voice);osc.disconnect();amp.disconnect();};
      osc.start(now);
      voices.add(voice);
      osc.stop(now+duration+.01);
    }
  }
  function update(){
    if(!warning||!enabled||button.hidden||context?.state!=='running')return;
    const {enemy,phase}=getWorld();
    if(phase!=='playing'||enemy.clip!=='Attack'){
      if(version!==-1)stop();
      return;
    }
    if(enemy.version!==version){version=enemy.version;next=0;}
    const {notes}=warning;
    while(next<notes.length&&enemy.age>=notes[next][0]/24){
      const [frame,hz,duration]=notes[next++];
      if(enemy.age-frame/24<.1){
        try{breath(hz,duration);}catch{unavailable();return;}
      }
    }
  }
  label();
  button.onclick=()=>{
    enabled=!enabled;
    try{gameStorage().setItem(preference,enabled?'on':'off');}catch{}
    label();
    start();
  };
  return {select,start,stop,update};
}
