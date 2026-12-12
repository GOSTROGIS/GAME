// The Runner opens four ceramic flues in quick succession. Trigger each
// breath on animation time, so a slow render cannot outrun the warning.
const flares = [[7,440],[13,523.25],[18,659.25],[22,783.99]];
const preference = 'hollow-march:yard-whistle:v1';

export function createWhistle(button, getWorld, Context=globalThis.AudioContext??globalThis.webkitAudioContext){
  let context, enabled=false, version=-1, next=0;
  const voices=new Set();
  try{enabled=localStorage.getItem(preference)==='on';}catch{}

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
  function unavailable(){
    stop();
    Context=null;
    label();
  }
  // Start or resume only from a play or sound-button gesture. Skip past
  // flares when unmuting or resuming partway through a charge.
  function start(){
    stop();
    const {phase,enemy}=getWorld();
    if(!enabled||!Context||button.hidden||phase!=='playing')return;
    try{
      context??=new Context();
      if(context.state!=='running')context.resume().catch(unavailable);
      if(enemy.clip==='Attack'){
        version=enemy.version;
        next=flares.filter(([frame])=>frame/24<=enemy.age).length;
      }
    }catch{unavailable();}
  }
  function breath(hz,duration){
    const now=context.currentTime;
    // A rounded onset, a gentle pitch bend and a faint off-harmonic partial.
    for(const [ratio,level] of [[1,.043],[2.016,.0045]]){
      const osc=context.createOscillator(),amp=context.createGain();
      const voice={osc,gain:amp.gain};
      osc.frequency.setValueAtTime(hz*ratio*.945,now);
      osc.frequency.exponentialRampToValueAtTime(hz*ratio*1.04,now+duration);
      amp.gain.setValueAtTime(0,now);
      amp.gain.linearRampToValueAtTime(level,now+.035);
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
    if(!enabled||button.hidden||context?.state!=='running')return;
    const {enemy,phase}=getWorld();
    if(phase!=='playing'||enemy.clip!=='Attack'){
      if(version!==-1)stop();
      return;
    }
    if(enemy.version!==version){version=enemy.version;next=0;}
    while(next<flares.length&&enemy.age>=flares[next][0]/24){
      const [frame,hz]=flares[next++];
      if(enemy.age-frame/24<.1){
        try{breath(hz,next===flares.length?.42:.28);}catch{unavailable();return;}
      }
    }
  }
  label();
  button.onclick=()=>{
    enabled=!enabled;
    try{localStorage.setItem(preference,enabled?'on':'off');}catch{}
    label();
    start();
  };
  return {start,stop,update};
}
