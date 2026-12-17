// The muster board: who follows the player. Three slots, each with the
// follower in it and that slot's own pack and stash. A recruit is picked from
// the list of fighters who have joined; whoever takes a slot carries what
// the slot holds.
import { fighters } from '../encounter.mjs';
import { fittings } from '../gear.mjs';
import { battleStats } from '../stats.mjs';
import { followersOf, assign, moveInSlot, followerSlots, slotBelt, passTool } from '../followers.mjs';
import { toolKinds, gradeNames } from '../sim/items.mjs';
import { buildRoster, paintPortrait } from '../roster.mjs';
import { openProvisions } from '../dungeon/provisions.mjs';
import { readGrowth } from '../growth-store.mjs';
import { stashOf, stashStack, beltOf } from '../save.mjs';
import { stashSize } from '../sim/pack.mjs';

export function createMuster({dialog,save,store,storage,wearer,toast,onChange,onGrowth,onGear=()=>{}}){
  let chosen=0,built=false,mark=()=>{};
  const f=()=>followersOf(save);
  const $=sel=>dialog.querySelector(sel);
  const level=id=>battleStats(id,{growth:readGrowth(storage,id),controlled:true}).level;

  function slots(){
    const row=$('.muster-slots');row.replaceChildren();
    for(let i=0;i<followerSlots;i++){
      const s=f().slots[i],card=document.createElement('section');
      card.className='muster-slot';card.dataset.slot=String(i);
      card.setAttribute('aria-selected',String(i===chosen));
      const who=s.who&&fighters[s.who];
      card.innerHTML=`<p class="kicker">Slot ${i+1}</p><div class="portrait" aria-hidden="true"></div><h3></h3><p class="meta"></p>
        <div class="actions"><button type="button" data-act="pick"></button><button type="button" data-act="items">Pack and stash</button>
        <button type="button" data-act="gear">Gear</button><button type="button" data-act="growth">Stats · Growth</button><button type="button" data-act="clear">Leave empty</button></div>`;
      card.append(beltRow(i));
      card.querySelector('h3').textContent=who?who.name:'Empty';
      card.querySelector('.meta').textContent=(who?'Level '+level(s.who)+' · ':'')+s.pack.length+' in pack · '+s.stash.length+' in stash';
      card.querySelector('[data-act=pick]').textContent=i===chosen?'Choosing for this slot':'Choose for this slot';
      card.querySelector('[data-act=growth]').hidden=!who;
      card.querySelector('[data-act=gear]').hidden=!who||!fittings.has(s.who);
      card.querySelector('[data-act=clear]').hidden=!who;
      if(who)paintPortrait(card.querySelector('.portrait'),s.who,who,()=>f().slots[i].who===s.who);
      card.querySelector('[data-act=pick]').onclick=()=>{chosen=i;draw();};
      card.querySelector('[data-act=clear]').onclick=()=>{assign(save,i,null);commit();};
      card.querySelector('[data-act=items]').onclick=()=>items(i);
      card.querySelector('[data-act=gear]').onclick=()=>{dialog.close();onGear(i);};
      card.querySelector('[data-act=growth]').onclick=()=>{dialog.close();onGrowth(s.who);};
      row.append(card);
    }
  }
  // The slot's tool belt beside the player's: each tool can be handed over or
  // taken back. The party's best tool of a kind opens the way below.
  function beltRow(i){
    const row=document.createElement('div');row.className='muster-belt';
    const mine=beltOf(save,wearer),theirs=slotBelt(save,i);
    const label=document.createElement('p');label.className='meta';
    const held=toolKinds.filter(t=>theirs[t.kind]).map(t=>gradeNames[theirs[t.kind]-1]+' '+t.name);
    label.textContent='Belt: '+(held.length?held.join(' · '):'empty');
    row.append(label);
    for(const t of toolKinds){
      if(!mine[t.kind]&&!theirs[t.kind])continue;
      if(mine[t.kind]){
        const give=document.createElement('button');give.type='button';give.dataset.act='give-'+t.kind;
        give.textContent='Give '+gradeNames[mine[t.kind]-1]+' '+t.name;
        give.onclick=()=>{if(passTool(save,i,mine,t.kind,true))commit();};
        row.append(give);
      }
      if(theirs[t.kind]){
        const take=document.createElement('button');take.type='button';take.dataset.act='take-'+t.kind;
        take.textContent='Take back '+gradeNames[theirs[t.kind]-1]+' '+t.name;
        take.onclick=()=>{if(passTool(save,i,mine,t.kind,false))commit();};
        row.append(take);
      }
    }
    return row;
  }
  function list(){
    const recruited=f().recruited.filter(id=>Object.hasOwn(fighters,id));
    $('.muster-empty').hidden=recruited.length>0;
    $('.muster-roster').hidden=!recruited.length;
    if(!built&&recruited.length){
      mark=buildRoster($('#muster-list'),$('#muster-search'),Object.fromEntries(recruited.map(id=>[id,fighters[id]])),id=>{
        if(assign(save,chosen,id))commit();
      });
      built=true;
    }
    mark(f().slots[chosen].who);
    // A follower already in a slot says which.
    for(const row of dialog.querySelectorAll('#muster-list [role=option]')){
      const at=f().slots.findIndex(s=>s.who===row.dataset.body);
      row.lastChild.textContent=(at>=0?'Slot '+(at+1)+' · ':'')+(fighters[row.dataset.body].region??'');
    }
  }
  function draw(){slots();list();}
  function commit(){store.write(save);draw();onChange();}

  // A slot's pack and stash, or the trade between the slot's stash and the
  // player's own.
  function items(i,trade=false){
    const s=f().slots[i],name=s.who?fighters[s.who].name:'Slot '+(i+1);
    dialog.close();
    const panel=document.getElementById('provisions');
    const pack=trade?stashOf(save,wearer):s.pack;
    openProvisions(panel,{save:{pack,keyItems:[]},stash:s.stash,belt:{},labels:trade?['Your stash','Slot '+(i+1)+' stash']:['Slot '+(i+1)+' pack','Slot '+(i+1)+' stash'],
      packLimit:trade?stashSize:undefined,
      title:trade?'Trade with slot '+(i+1):'Slot '+(i+1)+(s.who?' · '+name:''),
      note:trade?'Move things between your stash and the slot\'s stash. They stay with the slot, whoever holds it.'
        :'What slot '+(i+1)+' carries. Whoever holds the slot takes its pack down and keeps its stash.',
      doneLabel:'Back to the muster board',
      extra:{label:trade?'Show the slot\'s pack':'Trade with your stash',onClick:()=>{panel.close();items(i,!trade);}},
      onMove(from,to,at){
        const ok=trade?moveTrade(i,from,to,at):moveInSlot(save,i,from,to,at);
        if(ok)store.write(save);else toast('No room there.');
      },
      onDone(){open();}});
  }
  // In a trade the left side is the player's stash and the right the slot's.
  function moveTrade(i,from,to,at){
    const s=f().slots[i],mine=stashOf(save,wearer);
    const source=from==='pack'?mine:s.stash,target=to==='pack'?mine:s.stash;
    const entry=source[at];
    if(!entry)return false;
    const same=target.find(x=>x.id===entry.id&&x.n+entry.n<=stashStack);
    if(same){same.n+=entry.n;source.splice(at,1);return true;}
    if(target.length>=stashSize)return false;
    target.push({id:entry.id,n:entry.n});source.splice(at,1);return true;
  }

  function open(){
    draw();
    dialog.showModal();
    dialog.querySelector('.muster-slot[aria-selected=true] [data-act=pick]')?.focus();
  }
  dialog.querySelector('.muster-done').addEventListener('click',()=>dialog.close());
  return {open,get chosen(){return chosen;},choose(i){chosen=i;draw();},items};
}
