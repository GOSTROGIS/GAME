import { attributes, battleStats, baseRank, maxRank } from './stats.mjs';

const saveKey='hollow-march:yard-growth:v1';
const hints={
  vigor:'Health',
  endurance:'Stamina and load',
  strength:'Damage and load',
  dexterity:'Speed and damage',
  resolve:'Poise and health',
  focus:'Stamina and damage',
};
const label=key=>key[0].toUpperCase()+key.slice(1);
const maxPoints=(maxRank-baseRank)*attributes.length;

// Spend the same total for a given level regardless of the path taken.
// Keeping the earned amount also makes refunding a rank exact.
export function cost(points){
  return points*100+5*points*(points-1)/2;
}

export function progression(saved){
  const empty={earned:0,growth:{}};
  if(!Number.isSafeInteger(saved?.earned)||saved.earned<0||!saved.growth) return empty;
  const growth={};
  let points=0;
  for(const key of attributes){
    const value=saved.growth[key]??0;
    if(!Number.isInteger(value)||value<0||value>maxRank-baseRank) return empty;
    if(value) growth[key]=value;
    points+=value;
  }
  if(cost(points)>saved.earned) return empty;
  return {earned:Math.min(saved.earned,cost(maxPoints)),growth};
}

export function allocate(state,key,delta){
  if(!attributes.includes(key)||![1,-1].includes(delta)) return state;
  const value=(state.growth[key]??0)+delta;
  if(value<0||value>maxRank-baseRank) return state;
  const next={...state.growth,[key]:value};
  if(cost(Object.values(next).reduce((a,b)=>a+b,0))>state.earned) return state;
  if(!value) delete next[key];
  return {...state,growth:next};
}

function read(){
  try {return progression(JSON.parse(localStorage.getItem(saveKey)));}
  catch {return progression();}
}

export function createGrowth({onChange}){
  const button=document.getElementById('growth');
  button.setAttribute('aria-haspopup','dialog');
  const sheet=document.createElement('dialog');
  sheet.id='yard-growth';
  sheet.setAttribute('aria-labelledby','growth-title');
  sheet.innerHTML=`
    <form method="dialog"><button type="submit" autofocus>Close</button></form>
    <div class="kicker">BELL WARDEN</div>
    <h2 id="growth-title">Growth</h2>
    <p id="balance" role="status"></p>
    <div class="ranks">${attributes.map(key=>`
      <div><div>${label(key)}<small>${hints[key]}</small></div>
        <button data-down="${key}" aria-label="Refund ${key}">−</button>
        <span data-rank="${key}"></span>
        <button data-up="${key}" aria-label="Raise ${key}">+</button>
      </div>`).join('')}
    </div>
    <p class="note">Win fights to earn marks. Each rank costs 5 more marks than the last. Refund freely between fights. Gains slow after ranks 20 and 40, with a limit of 60.</p>
    <div class="comparison"></div>
    <p class="note" id="trait"></p>
    <p class="note" id="unsaved" hidden>Storage unavailable. This session’s ranks will be lost on reload.</p>`;
  document.body.append(sheet);
  let state=read(),locked=false;
  let player=battleStats('bell-warden',{growth:state.growth}), enemy;
  const get=selector=>sheet.querySelector(selector);
  function show(){
    const points=Object.values(state.growth).reduce((a,b)=>a+b,0);
    const wallet=state.earned-cost(points);
    const next=points===maxPoints?'All ranks full':(cost(points+1)-cost(points))+' for next rank';
    button.textContent='Growth'+(wallet>=cost(points+1)-cost(points)?' +':'');
    get('#balance').textContent='Level '+(points+1)+' · '+wallet+' marks · '+next;
    for(const key of attributes){
      get('[data-rank='+key+']').textContent=player.attributes[key];
      get('[data-down='+key+']').disabled=locked||allocate(state,key,-1)===state;
      get('[data-up='+key+']').disabled=locked||allocate(state,key,1)===state;
    }
    const comparison=get('.comparison');
    comparison.replaceChildren();
    for(const stats of [player,enemy]){
      if(!stats) continue;
      const section=document.createElement('section');
      const title=document.createElement('h3');
      title.textContent=stats===player?'Bell Warden':stats.name;
      section.append(title);
      for(const key of ['hp','damage','stamina','poise','speed']){
        const row=document.createElement('div');
        row.textContent=key==='hp'?'Health':label(key);
        const figure=document.createElement('strong');
        figure.textContent=stats[key];
        row.append(figure);
        section.append(row);
      }
      comparison.append(section);
    }
    const body=enemy?.anatomy;
    get('#trait').textContent=body
      ? [label(body.form),'Tier '+enemy.tier,...['mass','plating','agility','impact'].map(k=>label(k)+' '+(body[k]>0?'+':'')+body[k])].join(' · ')
      : enemy?.group==='bosses'
        ? 'Tier '+enemy.tier+' · Level '+enemy.level+' · '+attributes.map(key=>label(key)+' '+enemy.attributes[key]).join(' · ')
        : '';
  }
  function save(next){
    state=next;
    try { localStorage.setItem(saveKey,JSON.stringify(state)); }
    catch { get('#unsaved').hidden=false; }
  }
  button.addEventListener('click',()=>{
    if(locked) return;
    show();
    sheet.showModal();
  });
  sheet.addEventListener('click',event=>{
    const {up,down}=event.target.dataset;
    if(locked||!(up||down)) return;
    const next=allocate(state,up??down,up?1:-1);
    if(state===next) return;
    save(next);
    onChange();
    show();
  });
  show();
  return {
    get growth(){return {...state.growth};},
    update(playerStats,enemyStats){
      player=playerStats;
      enemy=enemyStats;
      if(sheet.open) show();
    },
    setPhase(phase){
      const busy=phase==='playing'||phase==='paused';
      if(busy===locked) return;
      button.disabled=locked=busy;
      if(locked&&sheet.open) sheet.close();
    },
    award(opponent){
      const reward=(opponent==='vesper-cant'?160:120)+30*((enemy?.tier??1)-1);
      const earned=Math.min(cost(maxPoints),state.earned+reward);
      const gain=earned-state.earned;
      save({...state,earned});
      show();
      return gain;
    }
  };
}
