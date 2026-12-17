import test from 'node:test';
import assert from 'node:assert/strict';
import {emptySave,checkSave} from '../../site/fight/save.mjs';
import {awardRun,equip,unequip,wornRanks,artifactsOf,slots} from '../../site/fight/artifacts.mjs';
import {battleStats} from '../../site/fight/stats.mjs';

test('a finished run gives its artifact once, and the save stays valid',()=>{
  const save=emptySave();
  const first=awardRun(save,'bell-warden','descent:7:Dunmire:1:1');
  assert.equal(first.isNew,true);
  assert.match(first.artifact.id,/^P\d{7}$/);
  const again=awardRun(save,'bell-warden','descent:7:Dunmire:1:1');
  assert.equal(again.isNew,false);
  assert.equal(artifactsOf(save,'bell-warden').owned.length,1);
  assert.equal(checkSave(save),null);
});

test('worn artifacts add ranks past the cap and the save refuses bad wear',()=>{
  const save=emptySave();
  const ids=Array.from({length:slots+1},(_,i)=>awardRun(save,'bell-warden','k'+i).artifact.id);
  for(const id of ids.slice(0,slots))equip(save,'bell-warden',id);
  assert.throws(()=>equip(save,'bell-warden',ids[slots]),/slots are full/);
  const ranks=wornRanks(save,'bell-warden');
  assert(Object.values(ranks).some(r=>r>0));
  const capped={vigor:9989,endurance:9989,strength:9989,dexterity:9989,resolve:9989,focus:9989};
  const bare=battleStats('bell_warden',{growth:capped,controlled:true});
  const worn=battleStats('bell_warden',{growth:capped,controlled:true,artifacts:ranks});
  assert(worn.level>bare.level,'artifacts raise the level past the cap');
  assert.equal(checkSave(save),null);
  unequip(save,'bell-warden',ids[0]);
  assert.equal(artifactsOf(save,'bell-warden').equipped.length,slots-1);
  artifactsOf(save,'bell-warden').equipped.push('P9999999');
  assert.match(checkSave(save),/malformed/);
});
