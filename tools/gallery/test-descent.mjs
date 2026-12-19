import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { descentOrder, descentBand, regionForDescent } from '../../site/fight/sim/descent.mjs';

const data=JSON.parse(readFileSync(new URL('../../site/fight/data/regions.json',import.meta.url)));
const styleOf=r=>data.regions[r].style;

test('the descent passes through every region exactly once per round',()=>{
  assert.deepEqual([...descentOrder].sort(),Object.keys(data.regions).sort());
});

test('the descent starts in the Underways below the Sill Yard',()=>{
  assert.equal(regionForDescent(1),'Hearthmere Underways');
});

test('each region holds for one band of floors, then the next begins',()=>{
  for(let d=1;d<=descentBand;d++)assert.equal(regionForDescent(d),descentOrder[0]);
  assert.equal(regionForDescent(descentBand+1),descentOrder[1]);
});

test('no two bands in a row look alike, the wrap included',()=>{
  for(let i=0;i<descentOrder.length;i++){
    const a=descentOrder[i],b=descentOrder[(i+1)%descentOrder.length];
    assert.notEqual(styleOf(a),styleOf(b),`${a} and ${b} share the ${styleOf(a)} style`);
  }
});

test('fire comes early: a kiln region is the second band',()=>{
  assert.equal(styleOf(descentOrder[1]),'kiln');
});

test('the order wraps and never runs out',()=>{
  const round=descentBand*descentOrder.length;
  assert.equal(regionForDescent(round+1),descentOrder[0]);
  assert.equal(regionForDescent(999),descentOrder[Math.floor(998/descentBand)%descentOrder.length]);
});

test('bad depths fall back to the first floor',()=>{
  for(const d of [0,-4,NaN,undefined])assert.equal(regionForDescent(d),descentOrder[0]);
});
