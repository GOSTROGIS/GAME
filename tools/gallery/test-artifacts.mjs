import test from 'node:test';
import assert from 'node:assert/strict';
import {emptySave,checkSave} from '../../site/fight/save.mjs';
import {awardRun,equip,unequip,wornRanks,artifactsOf,slots,passArtifact,takeBack,partyArtifacts,checkArtifacts} from '../../site/fight/artifacts.mjs';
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

test('a follower can be handed an artifact, wear it and give it back', ()=>{
  const save={};
  const me='bell-warden',kell='kell_oren';
  const ids=['P0000004','P0000001','P0000049','P0000002'];
  for(const id of ids)artifactsOf(save,me).owned.push(id);
  equip(save,me,ids[0]);
  passArtifact(save,me,kell,ids[0]);
  assert.deepEqual(artifactsOf(save,me).equipped,[]);
  assert.deepEqual(artifactsOf(save,kell),{owned:[ids[0]],equipped:[ids[0]]});
  assert.equal(checkArtifacts(save.artifacts,new Set([me,kell])),null);
  assert.ok(wornRanks(save,kell)&&Object.values(wornRanks(save,kell)).some(r=>r>0));
  for(const id of ids.slice(1,3))passArtifact(save,me,kell,id);
  assert.throws(()=>passArtifact(save,me,kell,ids[3]),RangeError);
  assert.ok(artifactsOf(save,me).owned.includes(ids[3]),'a refused hand-over moves nothing');
  takeBack(save,kell,me,ids[0]);
  assert.ok(artifactsOf(save,me).owned.includes(ids[0])&&!artifactsOf(save,kell).owned.includes(ids[0]));
  assert.equal(partyArtifacts(save).length,4,'nothing is lost on the way');
  assert.equal(checkArtifacts(save.artifacts,new Set([me,kell])),null);
});
