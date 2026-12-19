import { storage, character } from '../../platform/boot.mjs';
import { createStore } from '../../save.mjs';
import { fighters } from '../../encounter.mjs';
import { openQuests, stepOf } from '../engine.mjs';
import { catalogue, loadRecord, report } from '../book.mjs';
import { puzzles, puzzleById, checkAnswer } from '../puzzles.mjs';
import { regionsOrder } from '../side.mjs';
import { createMusic, scenes } from '../../music.mjs';

// The puzzle table. ?id= opens one puzzle and ?quest= names the quest that
// sent you here, so the way back leads to it. Solving reports
// {type:'puzzle', puzzle} to the quest book, which moves on any quest that
// is waiting on it and pays it.
const params=new URLSearchParams(location.search);
const $=id=>document.getElementById(id);
const el=(tag,props={},...kids)=>{const e=document.createElement(tag);Object.assign(e,props);e.append(...kids);return e;};
const store=createStore(storage);
const save=store.load();
const music=createMusic({storage});
music.play(scenes.book);
const fighter=character;
const book=catalogue();
let selected=puzzleById(params.get('id'))?params.get('id'):null;
const fromQuest=params.get('quest');
if(fromQuest&&book.has(fromQuest))$('to-book').href='../?quest='+encodeURIComponent(fromQuest);

// Which open quests are waiting on each puzzle right now.
function waiting(){
  const rec=loadRecord(storage,fighter),out=new Map();
  for(const id of openQuests(book,rec)){
    const q=book.get(id),at=stepOf(rec,q);
    if(at.step?.do==='puzzle')(out.get(at.step.puzzle)??out.set(at.step.puzzle,[]).get(at.step.puzzle)).push(q);
  }
  return out;
}

function list(){
  const wait=waiting();
  $('tally').textContent=`${fighters[fighter]?.name??'You'} · ${wait.size?wait.size+(wait.size===1?' puzzle is':' puzzles are')+' asked of you':'nobody is waiting on a puzzle'}`;
  const by=new Map();
  for(const p of puzzles)(by.get(p.region)??by.set(p.region,[]).get(p.region)).push(p);
  const regions=[...regionsOrder.filter(r=>by.has(r)),...[...by.keys()].filter(r=>!regionsOrder.includes(r))];
  $('list').replaceChildren(...regions.map(r=>{
    const g=el('div',{className:'group'},el('h2',{textContent:r}));
    for(const p of by.get(r)){
      const asked=wait.has(p.id);
      const b=el('button',{type:'button',className:'quest '+(asked?'open':'done')},
        el('span',{className:'mark',textContent:asked?'◆':'·'}),
        el('span',{textContent:p.title}),
        el('span',{className:'where',textContent:{bells:'Bells',ledger:'Ledger',dial:'Dial'}[p.kind]}));
      if(p.id===selected)b.setAttribute('aria-current','true');
      b.addEventListener('click',()=>{selected=p.id;history.replaceState(null,'','?'+new URLSearchParams({id:p.id,...(fromQuest?{quest:fromQuest}:{})}));render();$('detail').focus();});
      g.append(b);
    }
    return g;
  }));
}

// A struck bell: a short tone that dies away, at the music's own volume.
let ctx=null;
function strike(pitch){
  const v=music.volume;if(!v)return;
  try{
    ctx??=new AudioContext();
    const t=ctx.currentTime,o=ctx.createOscillator(),o2=ctx.createOscillator(),g=ctx.createGain();
    o.frequency.value=pitch;o2.frequency.value=pitch*2.76;o.type='sine';o2.type='sine';
    g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(.22*v,t+.01);g.gain.exponentialRampToValueAtTime(.0001,t+1.6);
    const g2=ctx.createGain();g2.gain.value=.25;o2.connect(g2).connect(g);o.connect(g).connect(ctx.destination);
    o.start(t);o2.start(t);o.stop(t+1.7);o2.stop(t+1.7);
  }catch{}
}

function solved(p){
  const done=report(storage,fighter,{type:'puzzle',puzzle:p.id},{save,store});
  music.sting?.(scenes.quest);
  const box=el('div',{className:'solved'},el('h3',{textContent:'Solved.'}));
  if(done.length)for(const {quest,paid} of done){
    box.append(el('p',{textContent:'Done: '+quest.title}));
    if(paid.length)box.append(el('p',{className:'reward',textContent:paid.join(' · ')}));
    const a=el('a',{href:'../?quest='+encodeURIComponent(quest.id),textContent:'Read it in the quest book'});box.append(a);
  }else{
    const moved=[...waitingBefore.get(p.id)??[]];
    box.append(el('p',{className:'lore',textContent:moved.length?'The quest has moved on. Read it in the quest book to see what comes next.':'Nobody on the march has asked this of you yet. When someone does, solve it again for them.'}));
  }
  return box;
}
let waitingBefore=new Map();

function bells(p,d){
  let rung=[];
  const slots=el('ol',{className:'peal','aria-label':'Bells rung so far'});
  const note=el('p',{className:'lore',role:'status'});
  const paint=()=>{slots.replaceChildren(...p.bells.map((_,i)=>el('li',{className:rung[i]?'rung':'',textContent:rung[i]?p.bells.find(b=>b.id===rung[i]).label:'·'})));};
  const ring=b=>{
    if(rung.includes(b.id)||rung.length>=p.bells.length)return;
    strike(b.pitch);rung.push(b.id);paint();note.textContent='';
    if(rung.length===p.bells.length){
      if(checkAnswer(p,rung)){d.append(solved(p));for(const x of row.querySelectorAll('button'))x.disabled=true;}
      else{note.textContent='That is not the order. The bells fall quiet. Start again from the first.';rung=[];setTimeout(paint,700);}
    }
  };
  const row=el('div',{className:'bells'},...p.bells.map((b,i)=>{
    const btn=el('button',{type:'button'},el('kbd',{textContent:String(i+1)}),b.label);
    btn.addEventListener('click',()=>ring(b));return btn;
  }));
  const reset=el('button',{type:'button',className:'plain',textContent:'Start the peal again'});
  reset.addEventListener('click',()=>{rung=[];note.textContent='';paint();});
  d.append(el('h3',{textContent:'What the ringers remember'}),el('ul',{className:'clues'},...p.clues.map(c=>el('li',{textContent:c.text}))),
    el('p',{className:'kicker',textContent:'Ring them in order. Number keys ring them too.'}),row,slots,note,reset);
  paint();
  keys=e=>{const n=Number(e.key);if(n>=1&&n<=p.bells.length&&!e.target.closest('input'))ring(p.bells[n-1]);};
}

function ledger(p,d){
  const input=el('input',{type:'text',inputMode:'numeric',autocomplete:'off',id:'ledger-figure'});
  input.setAttribute('aria-label','The missing figure, in '+p.unit);
  const table=el('table',{className:'ledger'},
    el('tbody',{},...p.rows.map(r=>el('tr',{},el('th',{scope:'row',textContent:r.label}),el('td',{},r.value===null?input:String(r.value))))),
    el('tfoot',{},el('tr',{},el('th',{scope:'row',textContent:p.total.label}),el('td',{textContent:String(p.total.value)}))));
  const note=el('p',{className:'lore',role:'status'});
  const go=el('button',{type:'submit',className:'primary',textContent:'Write it in'});
  const form=el('form',{},table,el('p',{className:'where',textContent:'All figures in '+p.unit+'.'}),go,note);
  form.addEventListener('submit',e=>{
    e.preventDefault();
    if(checkAnswer(p,input.value)){input.readOnly=true;go.disabled=true;d.append(solved(p));}
    else note.textContent=input.value.trim()?'The column does not come to the total. Count again.':'Write a figure first.';
  });
  d.append(el('p',{textContent:p.clue}),form);
  setTimeout(()=>input.focus(),0);
}

function dial(p,d){
  const at=p.rings.map(()=>0);
  const note=el('p',{className:'lore',role:'status'});
  const rings=p.rings.map((r,i)=>{
    const face=el('output',{textContent:r.faces[0]});
    const turn=n=>{at[i]=(at[i]+n+r.faces.length)%r.faces.length;face.textContent=r.faces[at[i]];box.setAttribute('aria-valuenow',String(at[i]));box.setAttribute('aria-valuetext',r.faces[at[i]]);note.textContent='';};
    const prev=el('button',{type:'button',textContent:'◀'}),next=el('button',{type:'button',textContent:'▶'});
    prev.setAttribute('aria-label','Turn '+r.label+' back');next.setAttribute('aria-label','Turn '+r.label+' on');
    prev.addEventListener('click',()=>turn(-1));next.addEventListener('click',()=>turn(1));
    const box=el('div',{className:'ring',tabIndex:0},el('span',{className:'kicker',textContent:r.label}),el('div',{},prev,face,next));
    box.setAttribute('role','spinbutton');box.setAttribute('aria-label',r.label);box.setAttribute('aria-valuemin','0');
    box.setAttribute('aria-valuemax',String(r.faces.length-1));box.setAttribute('aria-valuenow','0');box.setAttribute('aria-valuetext',r.faces[0]);
    box.addEventListener('keydown',e=>{
      if(e.key==='ArrowRight'||e.key==='ArrowUp'){e.preventDefault();turn(1);}
      if(e.key==='ArrowLeft'||e.key==='ArrowDown'){e.preventDefault();turn(-1);}
    });
    return box;
  });
  const go=el('button',{type:'button',className:'primary',textContent:'Try it'});
  go.addEventListener('click',()=>{
    if(checkAnswer(p,[...at])){go.disabled=true;for(const r of rings)r.querySelectorAll('button').forEach(b=>b.disabled=true);d.append(solved(p));}
    else note.textContent='It does not give. Read the clue again.';
  });
  d.append(el('p',{textContent:p.clue}),el('div',{className:'rings'},...rings),go,note);
}

let keys=null;
addEventListener('keydown',e=>keys?.(e));

function detail(){
  const d=$('detail');d.replaceChildren();keys=null;d.tabIndex=-1;
  const p=selected&&puzzleById(selected);
  if(!p){d.append(el('p',{className:'lore',textContent:'Choose a puzzle. The ones marked ◆ are asked of you by someone on the march.'}));return;}
  waitingBefore=waiting();
  const asked=waitingBefore.get(p.id)??[];
  d.append(el('p',{className:'kicker',textContent:{bells:'Bells',ledger:'Ledger',dial:'Dial'}[p.kind]+' · '+p.region}),
    el('h2',{textContent:p.title}),el('p',{className:'lore',textContent:p.lore}));
  if(asked.length)d.append(el('p',{className:'reward',textContent:'Asked of you for: '+asked.map(q=>q.title).join(', ')}));
  ({bells,ledger,dial})[p.kind](p,d);
}

function render(){list();detail();}
render();
window.puzzleTable={get selected(){return selected;},puzzles,render};
