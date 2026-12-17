import { armourOptions, protection, outfit, readOutfit, saveOutfit, clampOwned, ownedPiece, ownedLayer } from './armour.mjs';
import { fittings, wardenId, originalRole, wardrobeKey } from './gear.mjs';
import { fit, pieces, preview, turntable } from './gear-view.mjs';
import { battleStats } from './stats.mjs';

// getOwned returns the set of gear the player owns, or null where everything
// is free. Opponent wardrobes are always free.
// Followers wear gear in roles f0, f1 and f2, one per muster slot. Their gear
// is kept as their own player outfit, from the gear the player owns, and their
// stats use their own growth: getGrowth(id, role).
export function createWardrobe({onChange,getGrowth=()=>({}),getCustom=()=>false,getTier=()=>1,getOwned=()=>null}){
  const live=new Map(), saved=new Map();
  const kept=role=>role==='enemy'?'enemy':'player';
  let selected='player',id,saveKey,draft,yaw,locked=false;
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
        <div class="gear-slots">
          <label>Armour<select name="armour" aria-describedby="armour-description"></select></label>
          <p id="armour-description"></p>
          <div class="gear-options"></div>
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
    try{render(canvas,live.get(selected).preview,draft,yaw);}
    catch(error){
      console.warn('Gear preview unavailable',error);
      render=null;
      get('.gear-preview').textContent='Preview unavailable';
    }
  }
  const observer=new ResizeObserver(draw);
  observer.observe(canvas);
  function choose(next){
    selected=next;
    id=live.get(selected).key;
    saveKey=wardrobeKey(id,kept(selected));
    const {slots,name}=fittings.get(id);
    wearer.value=optionValue(selected);
    canvas.setAttribute('aria-label',name+' wearing selected gear');
    const owned=kept(selected)==='player'?getOwned():null;
    const layers=armourOptions(id).map(a=>{
      const option=new Option(a.name,a.id);
      if(owned&&!ownedLayer(owned,a.id)){option.disabled=true;option.text+=' · found in dungeons';}
      return option;
    });
    get('[name=armour]').replaceChildren(...layers);
    const label=(key,item)=>owned&&!ownedPiece(owned,id,key,item.id)?' disabled>'+item.name+' · found in dungeons':'>'+item.name;
    get('.gear-options').innerHTML=slots.map(({key,label:name,items})=>`
          <label>${name}<select name="${key}">${items.map(item=>`<option value="${item.id}"${label(key,item)}</option>`).join('')}</select></label>`).join('');
    draft=owned?clampOwned(saved.get(saveKey),id,owned):{...saved.get(saveKey)};
    yaw=-.27;
    show();
  }
  function show(){
    const {slots}=fittings.get(id);
    for(const {key} of slots) get('[name='+key+']').value=draft[key];
    get('[name=armour]').value=draft.armour;
    get('#armour-description').textContent=armourOptions(id).find(a=>a.id===draft.armour).description;
    const growth=kept(selected)==='player'?getGrowth(id,selected):{};
    const stats=set=>{
      const gear=protection(set,id);
      return {...battleStats(id,{gear,growth,controlled:kept(selected)==='player',custom:selected==='player'&&getCustom(),
          tier:kept(selected)==='player'?1:getTier(),opponentPreset:selected==='enemy'}),
        physical:Math.round(gear.physicalResist*100),magic:Math.round(gear.magicResist*100)};
    };
    const before=stats(saved.get(saveKey)),after=stats(draft);
    get('.gear-stats').innerHTML=[['hp','Health'],['damage','Damage'],['speed','Speed'],['weight','Load'],
      ['stamina','Stamina'],['poise','Poise'],['physical','Physical resist'],['magic','Magic resist']].map(([key,label])=>{
      const suffix=['physical','magic'].includes(key)?'%':'';
      const value=after[key]+suffix+(key==='weight'?' / '+after.loadLimit:'');
      const changed=before[key]!==after[key];
      const higher=before[key]<after[key];
      return `<div>${label}<strong>${changed?before[key]+suffix+' → ':''}<span class="${!changed?'':higher===(key!=='weight')?'gain':'cost'}">${value}</span></strong></div>`;
    }).join('');
    get('.gear-bottom p').textContent=after.weight>after.loadLimit?'Over the load limit. Movement speed reduced.':'Changes apply to your next fight.';
    draw();
  }
  const roles=['player','f0','f1','f2','enemy'];
  function optionValue(role){
    const {key}=live.get(role);
    return live.get('player')?.key===live.get('enemy')?.key?role+':'+key:key;
  }
  function refresh(){
    opener.disabled=locked||!live.size;
    if(live.size&&opener.textContent==='Gear unavailable')opener.textContent='Gear';
    wearer.replaceChildren();
    for(const role of roles){
      if(!live.has(role))continue;
      const name=fittings.get(live.get(role).key).name;
      wearer.append(new Option(name+(role==='player'?' · You':role==='enemy'?' · Opponent':' · Follower'),optionValue(role)));
    }
    wearer.disabled=live.size<2;
    if(sheet.open)wearer.value=optionValue(selected);
  }
  opener.onclick=()=>{
    if(!live.size||locked) return;
    choose(live.has(selected)?selected:roles.find(role=>live.has(role)));
    sheet.showModal();
    draw();
  };
  sheet.onchange=e=>{
    if(e.target===wearer)return choose(roles.find(role=>live.has(role)&&optionValue(role)===wearer.value));
    const owned=kept(selected)==='player'?getOwned():null;
    draft=outfit({...draft,[e.target.name]:e.target.value},id);
    if(owned)draft=clampOwned(draft,id,owned);
    show();
  };
  for(const button of sheet.querySelectorAll('[data-turn]')){
    button.onclick=()=>{yaw+=Number(button.dataset.turn)*Math.PI/4; draw();};
  }
  get('.original').onclick=()=>{draft=outfit(null,id);show();};
  get('.equip').onclick=()=>{
    if(locked || !sheet.open) return;
    saved.set(saveKey,draft);
    live.get(selected).apply(draft);
    opener.textContent=saveOutfit(id,draft,kept(selected))?'Gear':'Gear · session only';
    sheet.close();
    onChange();
  };
  return {
    get open(){return sheet.open;},
    // Open the sheet on one wearer, such as a follower from the muster board.
    openFor(role){
      if(locked||!live.has(role))return false;
      choose(role);sheet.showModal();draw();return true;
    },
    has(role){return live.has(role);},
    bonuses(key=wardenId,role=originalRole(key)){
      if(live.get(role)?.key===key)return protection(saved.get(wardrobeKey(key,kept(role))),key);
    },
    detach(key,model){
      const role=roles.find(role=>live.get(role)?.model===model&&live.get(role)?.key===key);
      if(!role)return;
      if(selected===role && sheet.open)sheet.close();
      live.get(role).apply.dispose();
      live.get(role).preview.dispose();
      live.delete(role);
      refresh();
    },
    async attach(model,key=wardenId,digest,signal,role=originalRole(key)){
      const fitting=fittings.get(key);
      if(!fitting||signal?.aborted||live.get(role)?.model===model)return;
      try {
        // Load per model so releasing one mirror cannot dispose the other's meshes.
        const parts=await pieces(fitting,key===wardenId?undefined:digest);
        if(signal?.aborted)return;
        const slot=wardrobeKey(key,kept(role));
        if(!saved.has(slot))saved.set(slot,readOutfit(key,kept(role),kept(role)==='player'?getOwned():null));
        const portrait=preview(model,parts,fitting);
        const apply=fit(model,parts,fitting);
        apply(saved.get(slot));
        live.set(role,{key,model,apply,preview:portrait});
        refresh();
        onChange();
      } catch(error) {
        if(signal?.aborted)return;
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
