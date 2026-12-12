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

const total=growth=>Object.values(growth).reduce((a,b)=>a+b,0);
const warden='bell-warden';

function practiceRanks(ranks){
  return Object.fromEntries(attributes.filter(key=>ranks[key]>baseRank)
    .map(key=>[key,ranks[key]-baseRank]));
}

function traits(stats){
  const body=stats.anatomy;
  if(body) return [
    label(body.form),stats.group==='bosses'?'Level '+stats.level:'Tier '+stats.tier,
    ...['mass','plating','agility','impact'].map(k=>label(k)+' '+(body[k]>0?'+':'')+body[k])
  ].join(' · ');
  if(stats.group==='bosses') return [
    'Tier '+stats.tier,'Level '+stats.level,
    ...attributes.map(key=>label(key)+' '+stats.attributes[key])
  ].join(' · ');
  return '';
}

export function createGrowth({onChange}){
  const button=document.getElementById('growth');
  button.setAttribute('aria-haspopup','dialog');
  const sheet=document.createElement('dialog');
  sheet.id='yard-growth';
  sheet.setAttribute('aria-labelledby','growth-title growth-actor');
  sheet.innerHTML=`
    <form method="dialog"><button type="submit" autofocus>Close</button></form>
    <div class="kicker" id="growth-actor"></div>
    <h2 id="growth-title">Growth</h2>
    <div class="rank-mode" role="group" aria-label="Rank mode">
      <button id="earned-mode">Earned</button>
      <button id="practice-mode">Practice</button>
    </div>
    <p id="balance" role="status"></p>
    <p id="player-trait" class="note"></p>
    <div class="ranks">${attributes.map(key=>`
      <div><div>${label(key)}<small>${hints[key]}</small></div>
        <input hidden type="range" data-practice="${key}" aria-label="Practice ${key}" min="${baseRank}" max="${maxRank}">
        <button data-down="${key}" aria-label="Refund ${key}">−</button>
        <span data-rank="${key}"></span>
        <button data-up="${key}" aria-label="Raise ${key}">+</button>
      </div>`).join('')}
    </div>
    <button id="practice-reset" hidden>Copy earned ranks</button>
    <p class="note" id="rank-help"></p>
    <div class="comparison"></div>
    <p class="note" id="trait"></p>
    <p class="note" id="unsaved" hidden>Storage unavailable. This session’s ranks will be lost on reload.</p>`;
  document.body.append(sheet);
  const get=selector=>sheet.querySelector(selector);
  const builds=new Map();
  let build,player,enemy,locked=false;

  function read(key){
    try {return JSON.parse(localStorage.getItem(key));}
    catch {return null;}
  }
  function write(key,value){
    try {localStorage.setItem(key,JSON.stringify(value));}
    catch {get('#unsaved').hidden=false;}
  }
  function select(id){
    if(id===build?.id) return;
    // Keep the Warden's original key and payload. A separate practice
    // record cannot grant marks, overwrite an earned build or refund training.
    if(!builds.has(id)){
      const walletKey=id===warden?saveKey:saveKey+':'+id;
      const practiceKey=saveKey+':practice:'+id;
      const baseline=battleStats(id);
      const wallet=progression(read(walletKey));
      const practice=read(practiceKey);
      for(const key of attributes){
        if(wallet.growth[key]>maxRank-baseline.attributes[key])
          wallet.growth[key]=maxRank-baseline.attributes[key];
      }
      builds.set(id,{
        id,walletKey,practiceKey,wallet,
        base:baseline.attributes,
        cap:attributes.reduce((sum,key)=>sum+maxRank-baseline.attributes[key],0),
        custom:practice?.active===true,
        practice:practice?.growth?progression({earned:cost(maxPoints),growth:practice.growth}).growth:null
      });
    }
    build=builds.get(id);
    if(build.custom&&!build.practice) build.practice=copyEarned();
    player=battleStats(id,{growth:current(),custom:build.custom});
    show();
  }
  function copyEarned(){
    return practiceRanks(battleStats(build.id,{growth:build.wallet.growth}).attributes);
  }
  function current(){return build.custom?build.practice:build.wallet.growth;}
  function savePractice(){
    write(build.practiceKey,{active:build.custom,growth:build.practice});
  }
  function saveWallet(next){
    build.wallet=next;
    write(build.walletKey,next);
  }
  function show(){
    const {custom,wallet,cap}=build;
    const points=total(wallet.growth);
    const balance=wallet.earned-cost(points);
    const price=cost(points+1)-cost(points);
    const next=points===cap?'All ranks full':price+' for next rank';
    button.textContent=custom?'Stats · Practice':'Stats · Growth'+(points<cap&&balance>=price?' +':'');
    get('#growth-actor').textContent=player.name||(build.id===warden?'Bell Warden':label(build.id.replaceAll(/[-_]/g,' ')));
    get('#earned-mode').setAttribute('aria-pressed',String(!custom));
    get('#practice-mode').setAttribute('aria-pressed',String(custom));
    get('#practice-reset').hidden=!custom;
    get('.ranks').classList.toggle('practice',custom);
    get('#balance').textContent='Level '+player.level+' · '+(custom
      ? 'Free ranks · No marks earned'
      : balance+' marks · '+next);
    get('#player-trait').textContent=player.anatomy?traits(player):'';
    get('#rank-help').textContent=(custom
      ? 'Set any rank from '+baseRank+' to '+maxRank+'. Switch to Earned to resume this fighter’s progress.'
      : 'Win fights to earn marks for this fighter. Each rank costs 5 more marks. Refund purchases freely between fights. Rank limit '+maxRank+'.')
      +' Gains slow after ranks 20 and 40.';
    for(const key of attributes){
      const value=player.attributes[key];
      const range=get('[data-practice='+key+']');
      range.hidden=!custom;
      range.value=value;
      range.disabled=locked;
      get('[data-rank='+key+']').textContent=value;
      const down=get('[data-down='+key+']');
      down.setAttribute('aria-label',(custom?'Lower ':'Refund ')+key);
      down.disabled=locked||value<=(custom?baseRank:build.base[key]);
      get('[data-up='+key+']').disabled=locked||value>=maxRank||(!custom&&balance<price);
    }
    const comparison=get('.comparison');
    comparison.replaceChildren();
    for(const stats of [player,enemy]){
      if(!stats) continue;
      const section=document.createElement('section');
      const title=document.createElement('h3');
      title.textContent=stats===player?get('#growth-actor').textContent:stats.name;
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
    get('#trait').textContent=enemy?traits(enemy):'';
  }
  function changePractice(key,value){
    if(value===player.attributes[key]) return;
    build.practice=practiceRanks({...player.attributes,[key]:value});
    savePractice();
    onChange();
  }
  button.addEventListener('click',()=>{
    if(locked) return;
    show();
    sheet.showModal();
  });
  sheet.addEventListener('input',event=>{
    const key=event.target.dataset.practice;
    if(locked||!build.custom||!attributes.includes(key)) return;
    changePractice(key,event.target.valueAsNumber);
  });
  sheet.addEventListener('click',event=>{
    if(locked) return;
    const {id,dataset:{up,down}}=event.target;
    if(id==='practice-mode'||id==='earned-mode'||id==='practice-reset'){
      const custom=id!=='earned-mode';
      if(custom===build.custom&&id!=='practice-reset') return;
      if(custom&&(!build.practice||id==='practice-reset')) build.practice=copyEarned();
      build.custom=custom;
      savePractice();
      onChange();
      return;
    }
    const key=up??down;
    if(!key||event.target.disabled) return;
    const delta=up?1:-1;
    if(build.custom){
      changePractice(key,player.attributes[key]+delta);
      return;
    }
    const next=allocate(build.wallet,key,delta);
    if(build.wallet===next) return;
    saveWallet(next);
    onChange();
  });
  select(warden);
  return {
    select,
    get growth(){return {...current()};},
    get custom(){return build.custom;},
    get open(){return sheet.open;},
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
      if(build.custom) return 0;
      const reward=(opponent==='vesper-cant'?160:120)+30*((enemy?.tier??1)-1);
      const {wallet,cap}=build;
      const gain=Math.max(0,Math.min(cost(cap)-wallet.earned,reward));
      saveWallet({...wallet,earned:wallet.earned+gain});
      show();
      return gain;
    }
  };
}
