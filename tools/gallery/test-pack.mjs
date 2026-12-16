import test from 'node:test';
import assert from 'node:assert/strict';
import {stow,take,dropFound,settle,addTool,toolGrade,packSize} from '../../site/fight/sim/pack.mjs';

const holder=()=>({slots:[],belt:{},keyItems:[]});

test('consumables stack to five, then open a new slot',()=>{
  const h=holder();
  for(let i=0;i<7;i++)assert.equal(stow(h,'tincture'),'slot');
  assert.deepEqual(h.slots,[{id:'tincture',n:5},{id:'tincture',n:2}]);
});

test('the pack holds twelve slots and refuses a thirteenth',()=>{
  const h=holder();
  for(let i=0;i<packSize;i++)assert.equal(stow(h,'armour:mail'),'slot');
  assert.equal(stow(h,'armour:mail'),'full');
  assert.equal(stow(h,'tincture'),'full');
  assert.equal(h.slots.length,12);
});

test('tools go on the belt, keep the higher grade and never take a slot',()=>{
  const h=holder();
  assert.equal(stow(h,'tool:pry:3'),'belt');
  assert.equal(stow(h,'tool:pry:1'),'belt');
  assert.equal(toolGrade(h.belt,'pry'),3);
  stow(h,'tool:pry:4');
  assert.equal(toolGrade(h.belt,'pry'),4);
  assert.equal(toolGrade(h.belt,'lantern'),0);
  assert.equal(h.slots.length,0);
  assert.throws(()=>addTool(h.belt,'tincture'));
});

test('key items go in the key slot once',()=>{
  const h=holder();
  for(const id of ['key:wax_seal','key:wax_seal'])assert.equal(stow(h,id),'key');
  assert.deepEqual(h.keyItems,['key:wax_seal']);
  assert.equal(h.slots.length,0);
});

test('unknown ids are refused',()=>{
  const h=holder();
  for(const id of ['ash coin','tool:pry:9','gear:nobody:head:x',7])assert.equal(stow(h,id),'unknown');
});

test('taking spends found units first and a death drops exactly the found units',()=>{
  const h=holder();
  stow(h,'tincture');stow(h,'tincture');
  stow(h,'tincture',{found:true});stow(h,'tincture',{found:true});
  stow(h,'armour:silk',{found:true});
  assert.deepEqual(h.slots,[{id:'tincture',n:4,found:2},{id:'armour:silk',n:1,found:1}]);
  take(h.slots,'tincture');
  assert.deepEqual(h.slots[0],{id:'tincture',n:3,found:1});
  assert.deepEqual(dropFound(h.slots),[{id:'tincture',n:1},{id:'armour:silk',n:1}]);
  assert.deepEqual(h.slots,[{id:'tincture',n:2}]);
  assert.equal(take(h.slots,'salts'),null);
  take(h.slots,'tincture');take(h.slots,'tincture');
  assert.deepEqual(h.slots,[]);
});

test('settling a floor keeps every unit and forgets what was found',()=>{
  const h=holder();
  stow(h,'salts',{found:true});stow(h,'salts');
  settle(h.slots);
  assert.deepEqual(h.slots,[{id:'salts',n:2}]);
  assert.deepEqual(dropFound(h.slots),[]);
});
