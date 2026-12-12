import { bonuses, loadout, readGear, saveGear, fittings, wardenId } from './gear.mjs';
import { fit, pieces, preview, turntable } from './gear-view.mjs';
import { battleStats } from './stats.mjs';

export function createWardrobe({onChange,getGrowth=()=>({})}){
  const live=new Map(), saved=new Map();
  let id=wardenId,draft,yaw,locked=false;
  let render=turntable();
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
      <div class="kicker">SILL YARD</div>
      <h2 id="gear-title">Change gear</h2>
      <label class="gear-actor">Wearer<select name="wearer"></select></label>
      <div class="gear-body">
        <div class="gear-preview">
          <canvas aria-label="Bell Warden wearing selected gear"></canvas>
          <button type="button" class="subtle" data-turn="-1" aria-label="Turn left">↶</button>
          <button type="button" class="subtle" data-turn="1" aria-label="Turn right">↷</button>
        </div>
        <div class="gear-slots"><div class="gear-options"></div>
          <button type="button" class="original">Restore original outfit</button>
        </div>
      </div>
      <div class="gear-stats" aria-live="polite"></div>
      <div class="gear-bottom"><p></p><button type="button" class="equip">Equip</button></div>
    </form>`;
  document.body.append(sheet);
  const get=query=>sheet.querySelector(query);
  const canvas=get('canvas'),wearer=get('[name=wearer]');
  function draw(){
    if(!sheet.open || !render) return;
    try{render(canvas,live.get(id).preview,draft,yaw);}
    catch(error){
      console.warn('Gear preview unavailable',error);
      render=null;
      get('.gear-preview').textContent='Preview unavailable';
    }
  }
  const observer=new ResizeObserver(draw);
  observer.observe(canvas);
  function choose(next){
    id=next;
    const {slots,name}=fittings.get(id);
    wearer.value=id;
    canvas.setAttribute('aria-label',name+' wearing selected gear');
    get('.gear-options').innerHTML=slots.map(({key,label,items})=>`
          <label>${label}<select name="${key}">${items.map(item=>`<option value="${item.id}">${item.name}</option>`).join('')}</select></label>`).join('');
    draft={...saved.get(id)};
    yaw=-.27;
    show();
  }
  function show(){
    const {slots}=fittings.get(id);
    for(const {key} of slots) get('[name='+key+']').value=draft[key];
    const growth=id===wardenId?getGrowth():{};
    const stats=gear=>battleStats(id,{gear:bonuses(gear,id),growth});
    const before=stats(saved.get(id)),after=stats(draft);
    get('.gear-stats').innerHTML=[['hp','Health'],['damage','Damage'],['speed','Speed'],['weight','Load']].map(([key,label])=>{
      const value=after[key]+(key==='weight'?' / '+after.loadLimit:'');
      const changed=before[key]!==after[key];
      const higher=before[key]<after[key];
      return `<div>${label}<strong>${changed?before[key]+' → ':''}<span class="${!changed?'':higher===(key!=='weight')?'gain':'cost'}">${value}</span></strong></div>`;
    }).join('');
    get('.gear-bottom p').textContent=after.weight>after.loadLimit?'Over the load limit. Movement speed reduced.':'Changes apply to your next fight.';
    draw();
  }
  function refresh(){
    opener.disabled=locked||!live.size;
    if(live.size&&opener.textContent==='Gear unavailable')opener.textContent='Gear';
    wearer.replaceChildren();
    for(const key of live.keys()){
      const role=key===wardenId?'You':'Opponent';
      wearer.append(new Option(fittings.get(key).name+' · '+role,key));
    }
    wearer.disabled=live.size<2;
    if(sheet.open)wearer.value=id;
  }
  opener.onclick=()=>{
    if(!live.size||locked) return;
    choose(live.has(id)?id:live.keys().next().value);
    sheet.showModal();
    draw();
  };
  sheet.onchange=e=>{
    if(e.target===wearer)return choose(wearer.value);
    draft=loadout({...draft,[e.target.name]:e.target.value},id);
    show();
  };
  for(const button of sheet.querySelectorAll('[data-turn]')){
    button.onclick=()=>{yaw+=Number(button.dataset.turn)*Math.PI/4; draw();};
  }
  get('.original').onclick=()=>{draft=loadout(null,id);show();};
  get('.equip').onclick=()=>{
    if(locked || !sheet.open) return;
    saved.set(id,draft);
    live.get(id).apply(draft);
    opener.textContent=saveGear(id,draft)?'Gear':'Gear · session only';
    sheet.close();
    onChange();
  };
  return {
    get open(){return sheet.open;},
    bonuses(key=wardenId){
      return live.has(key)?bonuses(saved.get(key),key):undefined;
    },
    detach(key,model){
      if(live.get(key)?.model!==model)return;
      if(id===key && sheet.open)sheet.close();
      live.get(key).preview.dispose();
      live.delete(key);
      refresh();
    },
    async attach(model,key=wardenId,digest,signal){
      const fitting=fittings.get(key);
      if(!fitting)return;
      try {
        const parts=await pieces(fitting,digest);
        if(signal?.aborted)return;
        if(!saved.has(key))saved.set(key,readGear(key));
        const portrait=preview(model,parts,fitting);
        const apply=fit(model,parts,fitting);
        apply(saved.get(key));
        live.set(key,{model,apply,preview:portrait});
        refresh();
        onChange();
      } catch(error) {
        console.warn('Gear unavailable for '+key,error);
        if(!live.size)opener.textContent='Gear unavailable';
      }
    },
    setPhase(phase){
      const next=phase==='playing'||phase==='paused';
      if(locked===next) return;
      locked=next;
      opener.disabled=locked||!live.size;
      if(locked && sheet.open) sheet.close();
    }
  };
}
