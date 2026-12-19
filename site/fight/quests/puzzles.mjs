// Puzzles: the quiet work of the march, solved at the puzzle table in the
// quest book. Pure data and rules. A side quest names a puzzle by id in a
// {do:'puzzle', puzzle} step, and solving it reports {type:'puzzle', puzzle}.
//
// Three kinds:
//   bells   ring the bells in the right order. Each clue is written for the
//           player and also stated as a rule, so the tests can prove that
//           exactly one order fits every clue.
//   ledger  a column with one figure missing. Fill it so the column comes
//           to the stated total.
//   dial    turn each ring of a lock or a shutter until the rings read true.

// Rules a bell order can be held to. Each one is [kind, ...bell ids].
const rules={
  first:(o,a)=>o[0]===a,
  last:(o,a)=>o[o.length-1]===a,
  before:(o,a,b)=>o.indexOf(a)<o.indexOf(b),
  next:(o,a,b)=>o.indexOf(b)===o.indexOf(a)+1,
  apart:(o,a,b)=>Math.abs(o.indexOf(a)-o.indexOf(b))>1,
  at:(o,a,n)=>o.indexOf(a)===n,
};
export const ruleKinds=Object.freeze(Object.keys(rules));
export const fitsRules=(p,order)=>p.clues.every(c=>rules[c.rule[0]](order,...c.rule.slice(1)));

export const puzzles=Object.freeze([
  {id:'morning-rounds',kind:'bells',title:'The Morning Rounds',region:'Hollow Abbey',
    lore:'Elian Toll rings the hospice awake each morning in one fixed order, so the sick know the hour by ear. His apprentice has the order on a slip, and the slip got wet.',
    bells:[{id:'gate',label:'Gate bell',pitch:392},{id:'treble',label:'Treble',pitch:523},{id:'tenor',label:'Tenor',pitch:262},{id:'sick',label:'Sick-bell',pitch:330}],
    clues:[{text:'The gate bell rings first, so the porters wake before anyone else.',rule:['first','gate']},
      {text:'The sick-bell rings last, and muffled.',rule:['last','sick']},
      {text:'The treble never follows the tenor.',rule:['before','treble','tenor']}],
    order:['gate','treble','tenor','sick']},
  {id:'change-of-watch',kind:'bells',title:'The Change of Watch',region:'Smothered Kiln',
    lore:'At the Vigil of Cold Ash every watcher has a handbell, and the watch changes in one order so the song never misses a line. The order is never written down. Tonight the newest watcher has to ring it from what the others tell her.',
    bells:[{id:'hesta',label:'Hesta’s bell',pitch:440},{id:'dissy',label:'Dissy’s bell',pitch:494},{id:'brammel',label:'Brammel’s bell',pitch:392},{id:'luthra',label:'Luthra’s bell',pitch:349},{id:'keir',label:'Keir’s bell',pitch:587}],
    clues:[{text:'Hesta rings first, before any line of the song.',rule:['first','hesta']},
      {text:'Keir rings last. He never sleeps anyway.',rule:['last','keir']},
      {text:'Dissy rings straight after Hesta, to fail the warm blankets.',rule:['next','hesta','dissy']},
      {text:'Brammel rings before Luthra, so the sleepers are folded away before she kneels on the crack.',rule:['before','brammel','luthra']}],
    order:['hesta','dissy','brammel','luthra','keir']},
  {id:'drowned-peal',kind:'bells',title:'The Drowned Peal',region:'Dunmire',
    lore:'The drowned parish rang six bells before the foundations failed. Ysra Pell has heard them all knock back from under the mire, one at a time, and wants them rung once in the old order so they can rest.',
    bells:[{id:'nave',label:'Nave bell',pitch:262},{id:'font',label:'Font bell',pitch:294},{id:'choir',label:'Choir bell',pitch:330},{id:'vestry',label:'Vestry bell',pitch:349},{id:'lych',label:'Lych bell',pitch:392},{id:'sanctus',label:'Sanctus bell',pitch:440}],
    clues:[{text:'The lych bell, at the gate, opened every peal.',rule:['first','lych']},
      {text:'The sanctus closed it.',rule:['last','sanctus']},
      {text:'The font bell rang straight after the nave bell, the way the people walked.',rule:['next','nave','font']},
      {text:'The choir bell rang third.',rule:['at','choir',2]},
      {text:'The vestry bell answered the lych bell straight away, because the sexton stood between the two ropes.',rule:['next','lych','vestry']}],
    order:['lych','vestry','choir','nave','font','sanctus']},
  {id:'roll-rations',kind:'ledger',title:'The Ration Column',region:'Hearthmere',
    lore:'Avren Doss audits the Ember Ledger’s rations. One line of the bread column has been scraped off the slate, and the bakers will not bake again until the column agrees with what they sent.',
    rows:[{label:'Washhouse Kin',value:14},{label:'The Underways book',value:9},{label:'Kiln Rows',value:null},{label:'Pump Lane',value:11}],
    total:{label:'Loaves the bakers sent',value:47},unit:'loaves',
    clue:'Every loaf the bakers sent went to one of these four households.',answer:13},
  {id:'weigh-house-balance',kind:'ledger',title:'The Assize Balance',region:'Pale Measure',
    lore:'At the Weigh House testimony goes in one pan and the speaker’s seal in the other. Merrin Dale has hidden one weight in the testimony pan, and the clerk wants to know what it weighs before the court sits.',
    rows:[{label:'A word sworn at the door',value:4},{label:'A word sworn at the bench',value:7},{label:'The hidden weight',value:null}],
    total:{label:'The seal pan, which stands level with it',value:20},unit:'ounces',
    clue:'The balance stands level, so the testimony pan weighs what the seal pan weighs.',answer:9},
  {id:'twentieth-tower',kind:'ledger',title:'The Salt Watch Count',region:'Salt Watch',
    lore:'The Salt Watch keeps a count of the men on each tower so the relief boat brings enough bread. The count for one tower has worn off the board.',
    rows:[{label:'The first five towers',value:31},{label:'The middle ten towers',value:58},{label:'The last four towers',value:22},{label:'The twentieth tower',value:null}],
    total:{label:'Men on the Watch, by the relief roll',value:117},unit:'men',
    clue:'Every man on the relief roll stands on one of the twenty towers.',answer:6},
  {id:'abbey-shutter',kind:'dial',title:'The Shutter Clause',region:'Hollow Abbey',
    lore:'The monks copy the binding sentence on the insides of the shutters. One shutter has three carved rings, and it only closes when the rings read the rule the Abbey keeps.',
    rings:[{label:'The first ring',faces:['Read','Close','Keep']},{label:'The second ring',faces:['the light','the door','the sentence']},{label:'The third ring',faces:['aloud','at dawn','in the dark']}],
    clue:'Nothing in the Abbey is ever read aloud. The monks keep what they copy, and what they copy is the binding sentence. It is only ever finished in the dark.',
    answer:[2,2,2]},
  {id:'kiln-lock',kind:'dial',title:'The Kiln Gate Lock',region:'Smothered Kiln',
    lore:'The old gate into the Smothered Kiln has a three-ring number lock. The Vigil set it from things every watcher knows, so that no stranger could open it.',
    rings:[{label:'The first ring',faces:['0','1','2','3','4','5','6','7','8','9']},{label:'The second ring',faces:['0','1','2','3','4','5','6','7','8','9']},{label:'The third ring',faces:['0','1','2','3','4','5','6','7','8','9']}],
    clue:'The first ring is the stroke the Pit is named for. The second ring is the number of masks Veksa wears. The third ring is the number of demons kneeling under the kiln, divided by ten.',
    answer:[9,9,2]},
  {id:'ferry-dial',kind:'dial',title:'The Ferry Dial',region:'Dunmire',
    lore:'The lower crossing has a painted dial on the jetty post that tells the ferryman where to land. Iolan Reed set it for the child with the acorn and wants it set back.',
    rings:[{label:'Bank',faces:['the reed bank','the causeway','the chapel steps','the bog lantern']},{label:'Hour',faces:['dawn','noon','dusk','the ninth hour']}],
    clue:'He makes the crossing each dusk, in case she wants her fare back. She always waited where the one unlit lamp stands at the end of the causeway.',
    answer:[3,2]},
]);

export const puzzleById=id=>puzzles.find(p=>p.id===id)??null;
export const puzzleKinds=Object.freeze(['bells','ledger','dial']);

// Is this answer right? bells: an array of bell ids. ledger: a number.
// dial: an array of face indices, one per ring.
export function checkAnswer(p,answer){
  if(!p)return false;
  switch(p.kind){
    case 'bells':return Array.isArray(answer)&&answer.length===p.bells.length
      &&new Set(answer).size===answer.length&&answer.every(b=>p.bells.some(x=>x.id===b))&&fitsRules(p,answer);
    case 'ledger':{const n=typeof answer==='string'?Number(answer.trim()):answer;return Number.isInteger(n)&&n===p.answer;}
    case 'dial':return Array.isArray(answer)&&answer.length===p.rings.length&&answer.every((v,i)=>v===p.answer[i]);
    default:return false;
  }
}

// What the clues prove about a bell puzzle: every order that fits them.
export function bellOrders(p){
  const out=[],ids=p.bells.map(b=>b.id);
  const walk=(left,acc)=>{
    if(!left.length){if(fitsRules(p,acc))out.push(acc);return;}
    for(const id of left)walk(left.filter(x=>x!==id),[...acc,id]);
  };
  walk(ids,[]);
  return out;
}

// A content check, run by the tests: throws on the first bad puzzle.
export function checkPuzzles(list=puzzles){
  const ids=new Set();
  for(const p of list){
    if(!p.id||ids.has(p.id))throw Error('Puzzle id missing or repeated: '+p.id);
    ids.add(p.id);
    if(!puzzleKinds.includes(p.kind))throw Error(p.id+' has an unknown kind');
    if(!p.title||!p.region||!p.lore)throw Error(p.id+' needs a title, region and lore');
    if(p.kind==='bells'){
      for(const c of p.clues)if(!ruleKinds.includes(c.rule[0])||!c.text)throw Error(p.id+' has a bad clue');
      const fits=bellOrders(p);
      if(fits.length!==1)throw Error(p.id+' has '+fits.length+' orders that fit its clues');
      if(fits[0].join()!==p.order.join())throw Error(p.id+' stores the wrong order');
    }
    if(p.kind==='ledger'){
      if(p.rows.filter(r=>r.value===null).length!==1)throw Error(p.id+' must hide exactly one figure');
      const sum=p.rows.reduce((s,r)=>s+(r.value??0),0);
      if(sum+p.answer!==p.total.value||!(p.answer>0))throw Error(p.id+' does not balance');
    }
    if(p.kind==='dial'){
      if(p.answer.length!==p.rings.length||p.answer.some((v,i)=>!(v>=0&&v<p.rings[i].faces.length)))throw Error(p.id+' has an answer off its rings');
      if(p.answer.every(v=>v===0))throw Error(p.id+' opens without turning a ring');
    }
  }
  return true;
}
