import test from 'node:test';
import assert from 'node:assert/strict';
import {levels,readMastery,skillCap,skillLevel,threshold,victory} from '../../site/fight/mastery.mjs';
import {progression} from '../../site/fight/growth.mjs';
import {disciplines} from '../../site/fight/disciplines.mjs';

const keys=disciplines('bell-warden');
const base=readMastery(keys);
const duel={opponent:'knucklelatch',region:'The Graven Road',enemy:{tier:1,level:1},usage:{melee:50,ranged:25,magic:25}};

test('every level has a distinct, increasing cost and exact boundaries',()=>{
  assert.equal(skillCap,9999);
  let previous=0;
  for(let i=2;i<=skillCap;i++){
    assert.equal(skillLevel(threshold(i)-1),i-1);
    assert.equal(skillLevel(threshold(i)),i);
    const cost=threshold(i)-threshold(i-1);
    assert(cost>previous);
    previous=cost;
  }
});

test('retain legacy marks and ranks and independently repair corrupt XP',()=>{
  const legacy={earned:120,growth:{strength:1}};
  assert.deepEqual(progression(legacy),legacy);
  assert.deepEqual(levels(readMastery(keys,legacy.mastery)),{melee:1,ranged:1,magic:1});
  const saved={xp:{melee:100,ranged:NaN,magic:-5,stealth:11},victories:-1,foes:['a','a',false]};
  assert.deepEqual(readMastery(keys,saved),{...base,xp:{melee:100,ranged:0,magic:0},foes:['a']});
  assert.deepEqual(levels(base,{melee:9999,ranged:10000,magic:0}),{melee:9999,ranged:1,magic:1});
});

test('one proportional pool per win, discovery bonuses once and no cross-skill overflow',()=>{
  assert.deepEqual(victory(base,{...duel,region:'original'}).next.regions,[]);
  const win=victory(base,duel);
  assert.equal(win.marks,120);
  assert.deepEqual(win.next.xp,{melee:87,ranged:44,magic:44});
  const repeat=victory(readMastery(keys,JSON.parse(JSON.stringify(win.next))),duel);
  assert.deepEqual(repeat.next.xp,{melee:137,ranged:69,magic:69});
  assert.equal(repeat.next.victories,2);
  assert.match(repeat.summary,/Melee \+50 XP → 2/);
  assert(!repeat.summary.includes('First clear'));
  const maxed=readMastery(keys,{xp:{melee:threshold(9999)-1}});
  const capped=victory(maxed,duel);
  assert.deepEqual(capped.next.xp,{melee:threshold(9999),ranged:44,magic:44});
  assert.deepEqual(base.xp,{melee:0,ranged:0,magic:0});
});

test('anatomy limits XP and training, damage cannot inflate a pool',()=>{
  const crab=readMastery(disciplines('knucklelatch'));
  const win=victory(crab,{...duel,usage:{melee:1e100,ranged:4}});
  assert.deepEqual(win.next.xp,{melee:175});
  assert.deepEqual(levels(win.next,{magic:9999}),{melee:2});
  assert.deepEqual(victory(crab,{...duel,usage:{melee:Infinity}}).next.xp,{melee:0});
});

test('boss, tier, region and floor rewards account for distinct first clears',()=>{
  const high={...duel,enemy:{tier:4,level:41,group:'bosses'},dungeon:'kiln',depth:6};
  const ordinary=victory(base,{...high,enemy:{tier:1}});
  assert.deepEqual(ordinary.next.floors,[]);
  const first=victory(base,high);
  const second=victory(first.next,high);
  assert(first.marks>second.marks&&second.marks>ordinary.marks);
  assert.deepEqual(second.next.floors,['kiln/6']);
  assert(!second.summary.includes('Floor cleared'));
  const deeper=victory(second.next,{...high,region:'frost',depth:7});
  assert.deepEqual(deeper.next.floors,['kiln/6','kiln/7']);
  assert.deepEqual(deeper.next.regions,['The Graven Road','frost']);
});
