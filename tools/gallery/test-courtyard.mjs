import test from 'node:test';
import assert from 'node:assert/strict';
import { courtyard, stationAt, stationIds } from '../../site/fight/sim/courtyard.mjs';
import { room } from '../../site/fight/sim/party.mjs';

test('the courtyard has the ten stations',()=>{
  assert.deepEqual([...stationIds].sort(),['duel','dungeon','gate','gear','growth','muster','quests','relics','rest','shop','stash']);
});
test('every station sits inside the room with clear walking space',()=>{
  const half=room[courtyard.size];
  for(const s of courtyard.stations){
    assert.ok(Math.abs(s.x)<half.x-1&&Math.abs(s.z)<half.z-1,s.id+' is inside the walls');
  }
});
test('reach circles do not overlap, so one press opens one station',()=>{
  const st=courtyard.stations;
  for(let i=0;i<st.length;i++)for(let j=i+1;j<st.length;j++){
    assert.ok(Math.hypot(st[i].x-st[j].x,st[i].z-st[j].z)>st[i].reach+st[j].reach,st[i].id+' and '+st[j].id);
  }
});
test('stationAt finds the station in reach and nothing where the walk starts',()=>{
  for(const s of courtyard.stations)assert.equal(stationAt(s.x,s.z)?.id,s.id);
  assert.equal(stationAt(courtyard.start.x,courtyard.start.z),null);
});
