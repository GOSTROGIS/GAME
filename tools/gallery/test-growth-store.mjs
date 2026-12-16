import test from 'node:test';
import assert from 'node:assert/strict';
import {awardVictory,walletKey} from '../../site/fight/growth-store.mjs';
import {victory,readMastery} from '../../site/fight/mastery.mjs';
import {disciplines} from '../../site/fight/disciplines.mjs';
import {battleStats} from '../../site/fight/stats.mjs';
import {fighters} from '../../site/fight/encounter.mjs';

const memory=()=>{const m=new Map();return {getItem:k=>m.has(k)?m.get(k):null,setItem:(k,v)=>m.set(k,String(v)),m};};

test('a floor foe pays exactly what victory() gives and is saved to the same wallet',()=>{
  const storage=memory(),foe=Object.keys(fighters).find(id=>fighters[id].group==='bestiary');
  const ctx={enemy:battleStats(foe,{tier:2}),usage:{melee:300,ranged:0,magic:40},region:'Dunmire',dungeon:'dungeon:Dunmire:2',depth:2};
  const want=victory(readMastery(disciplines('bell-warden')),{opponent:foe,...ctx});
  const got=awardVictory(storage,'bell-warden',foe,ctx);
  assert.equal(got.gain,want.marks);
  assert.equal(got.summary,want.summary);
  const saved=JSON.parse(storage.getItem(walletKey('bell-warden')));
  assert.equal(saved.earned,want.marks);
  assert.deepEqual(saved.mastery,want.next);
  const again=awardVictory(storage,'bell-warden',foe,ctx);
  assert.ok(again.gain>0&&!/First clear/.test(again.summary),'a second win is not a first clear');
  assert.equal(JSON.parse(storage.getItem(walletKey('bell-warden'))).earned,want.marks+again.gain);
});

test('practice mode pays nothing and other fighters keep their own wallet',()=>{
  const storage=memory();
  storage.setItem('hollow-march:yard-growth:v1:practice:oathless_scion',JSON.stringify({active:true}));
  assert.equal(awardVictory(storage,'oathless_scion','knucklelatch').gain,0);
  assert.equal(storage.getItem(walletKey('oathless_scion')),null);
  assert.equal(walletKey('oathless_scion'),'hollow-march:yard-growth:v1:oathless_scion');
});
