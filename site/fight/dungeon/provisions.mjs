import {item,gradeNames,toolKinds} from '../sim/items.mjs';
import {packSize,stashSize} from '../sim/pack.mjs';

// The stand-in for the hub until step 5: the pack and the stash side by
// side. Clicking a slot moves it across. Shown before a floor and after it.
const short={consumable:'',gear:'Gear',armour:'Armour'};
// A stash stack can run to two billion, so counts are shortened to fit a slot.
const count=n=>n<10000?String(n):new Intl.NumberFormat('en',{notation:'compact',maximumFractionDigits:1}).format(n);
function slotButton(slot,onClick){
  const it=item(slot.id),b=document.createElement('button');
  b.type='button';b.className='slot';b.dataset.rarity=it.rarity;
  b.title=it.name+(slot.n>1?' × '+slot.n.toLocaleString('en'):'')+(it.restore?' · restores '+Object.entries(it.restore).map(([k,v])=>Math.round(v*100)+'% '+(k==='hp'?'health':k)).join(', '):'');
  b.innerHTML=`<span class="kind">${short[it.kind]}</span><span class="name"></span>${slot.n>1?`<span class="n">${count(slot.n)}</span>`:''}`;
  b.querySelector('.name').textContent=it.name;
  b.onclick=onClick;
  return b;
}
function grid(slots,limit,onClick){
  const g=document.createElement('div');g.className='grid';
  slots.forEach((slot,i)=>g.append(slotButton(slot,()=>onClick(i))));
  for(let i=slots.length;i<limit;i++){const e=document.createElement('span');e.className='slot empty';g.append(e);}
  return g;
}

export function beltText(belt){
  const held=toolKinds.filter(t=>belt[t.kind]);
  return held.length?held.map(t=>gradeNames[belt[t.kind]-1]+' '+t.name).join(' · '):'Empty';
}

// labels names the two sides, packLimit sizes the left one, and extra adds
// a second button, for panels that are not the player's own pack and stash.
export function openProvisions(dialog,{save,stash:stashSlots,belt,title,note,found=[],doneLabel,onMove,onDone,labels=['Pack','Stash'],packLimit=packSize,extra=null}){
  function draw(){
    dialog.innerHTML=`<div class="kicker">THE SILL YARD</div><h2></h2><p class="note"></p>
      <section class="found" hidden><h3>Found on this floor</h3><ul></ul></section>
      <div class="sides"><section><h3><span></span> <small>${save.pack.length} / ${packLimit}</small></h3></section>
      <section><h3><span></span> <small>${stashSlots.length} / ${stashSize}</small></h3></section></div>
      <p class="belt"></p><p class="hint"></p>
      <button type="button" class="extra" hidden></button><button type="button" class="done"></button>`;
    const [left,right]=dialog.querySelectorAll('.sides h3 span');
    left.textContent=labels[0];right.textContent=labels[1];
    dialog.querySelector('.hint').textContent='Click an item to move it between '+labels[0].toLowerCase()+' and '+labels[1].toLowerCase()+'.';
    if(extra){const b=dialog.querySelector('.extra');b.hidden=false;b.textContent=extra.label;b.onclick=extra.onClick;}
    dialog.querySelector('h2').textContent=title;
    dialog.querySelector('.note').textContent=note;
    if(found.length){
      dialog.querySelector('.found').hidden=false;
      dialog.querySelector('.found ul').append(...found.map(({id,n})=>{const li=document.createElement('li');li.textContent=item(id).name+(n>1?' × '+n:'');li.dataset.rarity=item(id).rarity;return li;}));
    }
    const [pack,stash]=dialog.querySelectorAll('.sides section');
    pack.append(grid(save.pack,packLimit,i=>{onMove('pack','stash',i);draw();}));
    stash.append(grid(stashSlots,stashSize,i=>{onMove('stash','pack',i);draw();}));
    const belted=Object.keys(belt).length||labels[0]==='Pack';
    dialog.querySelector('.belt').hidden=!belted;
    dialog.querySelector('.belt').textContent='Tool belt: '+beltText(belt)+(save.keyItems.length?' · Key slot: '+save.keyItems.map(id=>item(id).name).join(', '):'');
    const done=dialog.querySelector('.done');
    done.textContent=doneLabel;
    done.onclick=()=>{dialog.close();onDone();};
  }
  draw();
  // The panel has one way out. Escape, or B on a controller, takes it too,
  // instead of closing the dialog and leaving the floor paused behind it.
  dialog.oncancel=e=>{e.preventDefault();dialog.close();onDone();};
  dialog.showModal();
  // Open at the top, with the floor's name and what was found in view.
  dialog.scrollTop=0;
  dialog.querySelector('.done').focus({preventScroll:true});
}
