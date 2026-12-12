import { bonuses, loadout, readGear, saveGear, slots } from './gear.mjs';
import { fit, pieces, preview } from './gear-view.mjs';
import { battleStats } from './stats.mjs';

export function createWardrobe({onChange,getGrowth=()=>({})}){
  const id='bell-warden';
  const opener=document.createElement('button');
  opener.textContent='Gear';
  opener.disabled=true;
  opener.setAttribute('aria-haspopup','dialog');
  document.getElementById('wardrobe').append(opener);
  const sheet=document.createElement('dialog');
  sheet.id='yard-gear';
  sheet.setAttribute('aria-labelledby','gear-title');
  sheet.innerHTML=`
    <form method="dialog">
      <button class="subtle cancel" autofocus>Cancel</button>
      <div class="kicker">BELL WARDEN</div>
      <h2 id="gear-title">Change gear</h2>
      <div class="gear-body">
        <div class="gear-preview">
          <canvas aria-label="Bell Warden wearing selected gear"></canvas>
          <button type="button" class="subtle" data-turn="-1" aria-label="Turn left">↶</button>
          <button type="button" class="subtle" data-turn="1" aria-label="Turn right">↷</button>
        </div>
        <div class="gear-slots">${slots.map(({key,label,items})=>`
          <label>${label}<select name="${key}">${items.map(item=>`<option value="${item.id}">${item.name}</option>`).join('')}</select></label>`).join('')}
          <button type="button" class="original">Restore original outfit</button>
        </div>
      </div>
      <div class="gear-stats" aria-live="polite"></div>
      <div class="gear-bottom"><p></p><button type="button" class="equip">Equip</button></div>
    </form>`;
  document.body.append(sheet);
  let equipped=readGear(id),draft,yaw,apply,render,locked=false;
  const get=query=>sheet.querySelector(query);
  const canvas=get('canvas');
  function draw(){
    if(!sheet.open || !render) return;
    try{render(canvas,draft,yaw);}
    catch(error){
      console.warn('Gear preview unavailable',error);
      render=null;
      get('.gear-preview').textContent='Preview unavailable';
    }
  }
  const observer=new ResizeObserver(draw);
  observer.observe(canvas);
  function show(){
    for(const {key} of slots) get('[name='+key+']').value=draft[key];
    const growth=getGrowth();
    const stats=gear=>battleStats(id,{gear:bonuses(gear),growth});
    const before=stats(equipped),after=stats(draft);
    get('.gear-stats').innerHTML=[['hp','Health'],['damage','Damage'],['speed','Speed'],['weight','Load']].map(([key,label])=>{
      const value=after[key]+(key==='weight'?' / '+after.loadLimit:'');
      const changed=before[key]!==after[key];
      const higher=before[key]<after[key];
      return `<div>${label}<strong>${changed?before[key]+' → ':''}<span class="${!changed?'':higher===(key!=='weight')?'gain':'cost'}">${value}</span></strong></div>`;
    }).join('');
    get('.gear-bottom p').textContent=after.weight>after.loadLimit?'Over the load limit. Movement speed reduced.':'Changes apply to your next fight.';
    draw();
  }
  opener.onclick=()=>{
    if(!apply||locked) return;
    draft={...equipped};
    yaw=-.27;
    sheet.showModal();
    show();
  };
  sheet.onchange=e=>{
    draft=loadout({...draft,[e.target.name]:e.target.value});
    show();
  };
  for(const button of sheet.querySelectorAll('[data-turn]')){
    button.onclick=()=>{yaw+=Number(button.dataset.turn)*Math.PI/4; draw();};
  }
  get('.original').onclick=()=>{draft=loadout();show();};
  get('.equip').onclick=()=>{
    if(locked || !sheet.open) return;
    equipped=draft;
    apply(equipped);
    opener.textContent=saveGear(id,equipped)?'Gear':'Gear · session only';
    sheet.close();
    onChange();
  };
  return {
    get bonuses(){return bonuses(equipped);},
    async attach(model){
      try {
        const parts=await pieces();
        render=preview(model,parts);
        apply=fit(model,parts);
        apply(equipped);
        opener.disabled=locked;
      } catch(error) {
        console.warn('Gear unavailable',error);
        opener.textContent='Gear unavailable';
        equipped=loadout();
        apply=null;
        onChange();
      }
    },
    setPhase(phase){
      const next=phase==='playing'||phase==='paused';
      if(locked===next) return;
      locked=next;
      opener.disabled=locked||!apply;
      if(locked && sheet.open) sheet.close();
    }
  };
}
