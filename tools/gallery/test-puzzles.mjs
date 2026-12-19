import test from 'node:test';
import assert from 'node:assert/strict';
import {puzzles,puzzleById,checkAnswer,checkPuzzles,bellOrders,puzzleKinds} from '../../site/fight/quests/puzzles.mjs';
import {indexCatalogue,emptyRecord,record,stepOf,isDone} from '../../site/fight/quests/engine.mjs';
import {storyQuests} from '../../site/fight/quests/story.mjs';
import {sideQuests,regionsOrder} from '../../site/fight/quests/side.mjs';

test('every puzzle is sound: ids, regions, and one answer each',()=>{
  assert.ok(checkPuzzles());
  for(const k of puzzleKinds)assert.ok(puzzles.some(p=>p.kind===k),'no puzzle of kind '+k);
  for(const p of puzzles)assert.ok(regionsOrder.includes(p.region),p.id+' is in an unknown region');
});

test('the clues of every bell puzzle allow exactly the stored order',()=>{
  for(const p of puzzles.filter(p=>p.kind==='bells')){
    assert.deepEqual(bellOrders(p),[p.order],p.id);
    assert.ok(checkAnswer(p,p.order));
    assert.ok(!checkAnswer(p,[...p.order].reverse()));
    assert.ok(!checkAnswer(p,p.order.slice(1)));
    assert.ok(!checkAnswer(p,[p.order[0],...p.order.slice(0,-1)]),'a repeated bell must not pass');
  }
});

test('ledgers and dials take the right answer and only it',()=>{
  for(const p of puzzles.filter(p=>p.kind==='ledger')){
    assert.ok(checkAnswer(p,p.answer));
    assert.ok(checkAnswer(p,' '+p.answer+' '),'typed figures are trimmed');
    assert.ok(!checkAnswer(p,p.answer+1));
    assert.ok(!checkAnswer(p,''));
    assert.ok(!checkAnswer(p,String(p.answer)+'.5'));
  }
  for(const p of puzzles.filter(p=>p.kind==='dial')){
    assert.ok(checkAnswer(p,p.answer));
    assert.ok(!checkAnswer(p,p.rings.map(()=>0)));
    assert.ok(!checkAnswer(p,p.answer.slice(1)));
  }
  assert.equal(checkAnswer(null,[]),false);
  assert.equal(puzzleById('no-such-puzzle'),null);
});

test('a bad puzzle is caught',()=>{
  const p=puzzleById('morning-rounds');
  assert.throws(()=>checkPuzzles([{...p,clues:p.clues.slice(0,2)}]),/orders that fit/);
  const l=puzzleById('roll-rations');
  assert.throws(()=>checkPuzzles([{...l,answer:l.answer+1}]),/does not balance/);
  const d=puzzleById('kiln-lock');
  assert.throws(()=>checkPuzzles([{...d,answer:[0,0,0]}]),/without turning/);
});

test('a puzzle step completes on solving and records progress',()=>{
  const q=[
    {id:'ask',kind:'side',title:'The wet slip',region:'Hollow Abbey',steps:[{do:'puzzle',puzzle:'morning-rounds'},{do:'visit',region:'Dunmire'}],reward:{marks:50}},
    {id:'after',kind:'side',title:'Then',region:'Hollow Abbey',requires:['ask'],steps:[{do:'puzzle',puzzle:'abbey-shutter'}]},
  ];
  const book=indexCatalogue(q),rec=emptyRecord();
  assert.deepEqual(record(book,rec,{type:'puzzle',puzzle:'abbey-shutter',at:1}),[],'the wrong puzzle does nothing');
  assert.equal(stepOf(rec,book.get('ask')).index,0);
  assert.deepEqual(record(book,rec,{type:'puzzle',puzzle:'morning-rounds',at:2}),[]);
  assert.equal(stepOf(rec,book.get('ask')).index,1,'solving moves the quest on to its next step');
  assert.deepEqual(record(book,rec,{type:'puzzle',puzzle:'morning-rounds',at:3}),[],'solving again does not skip the next step');
  assert.deepEqual(record(book,rec,{type:'visit',region:'Dunmire',at:4}),['ask']);
  assert.ok(isDone(rec,'ask'));
  assert.deepEqual(record(book,rec,{type:'puzzle',puzzle:'abbey-shutter',at:5}),['after'],'a puzzle can finish a quest outright');
});

test('every puzzle step in the catalogue names a real puzzle',()=>{
  const book=indexCatalogue([...storyQuests(),...sideQuests()]);
  for(const q of book.values())for(const s of q.steps)if(s.do==='puzzle')assert.ok(puzzleById(s.puzzle),q.id+' asks for an unknown puzzle '+s.puzzle);
});
