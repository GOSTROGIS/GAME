import test from 'node:test';
import assert from 'node:assert/strict';
import {tiers,tierOrder,createGovernor} from '../../site/fight/world/quality.mjs';

// Feed a constant frame time from t0 to t1 in 1/60 s steps.
function feed(gov,ms,t0,t1){let tier;for(let t=t0;t<t1;t+=1/60)tier=gov.sample(ms,t);return tier;}

test('the tier table matches the spec',()=>{
  assert.deepEqual(tierOrder,['ultra','high','medium','low']);
  assert.deepEqual(tierOrder.map(t=>tiers[t].particles),[60000,25000,8000,2000]);
  assert.deepEqual(tierOrder.map(t=>tiers[t].pixelRatio),[2,1.65,1.25,1]);
  assert.deepEqual(tierOrder.map(t=>tiers[t].shadowMap),[4096,2048,1024,1024]);
  assert.deepEqual(tierOrder.map(t=>tiers[t].reflection),['full','half','sky','tint']);
  assert.deepEqual(tierOrder.map(t=>tiers[t].shafts),['raymarch','reduced','fake','off']);
  assert.deepEqual(tierOrder.map(t=>tiers[t].bloom),[true,true,true,false]);
  assert.deepEqual(tierOrder.map(t=>tiers[t].smaa),[true,true,false,false]);
  // Measured 2026-12-16 on Intel UHD Graphics 730 at 1912x948: Low ran 30 fps with full-size
  // post passes and 60 fps with them at 70%, the colour grade intact.
  assert.deepEqual(tierOrder.map(t=>tiers[t].postScale),[1,1,1,.7]);
});

test('the first decision after four seconds follows median frame time',()=>{
  for(const [ms,want] of [[8,'ultra'],[15,'high'],[25,'medium'],[45,'low']]){
    const gov=createGovernor();
    assert.equal(feed(gov,ms,0,3.9),'high','provisional tier before four seconds');
    assert.equal(feed(gov,ms,3.9,4.1),want);
  }
});

test('the governor steps one tier at a time on ten-second windows',()=>{
  const gov=createGovernor();
  feed(gov,8,0,4.1);
  assert.equal(gov.tier,'ultra');
  assert.equal(feed(gov,22,4.1,13.9),'ultra','no change before the window closes');
  assert.equal(feed(gov,22,13.9,14.2),'high');
  assert.equal(feed(gov,22,14.2,24.2),'medium');
  assert.equal(feed(gov,10,24.2,34.2),'high','steps back up under 12 ms');
  assert.equal(feed(gov,15,34.2,60),'high','holds between 12 and 18.5 ms');
});

test('a lost graphics context lowers the tier and keeps it down',()=>{
  const gov=createGovernor();
  feed(gov,8,0,4.1);
  assert.equal(gov.tier,'ultra');
  assert.equal(gov.lower(),'high');
  assert.equal(feed(gov,5,4.1,40),'high','fast frames do not climb back above the new ceiling');
  assert.equal(gov.lower(),'medium');
  const locked=createGovernor({locked:'low'});
  assert.equal(locked.lower(),'low','a locked tier stays locked');
});

test('hysteresis blocks a second change within two seconds',()=>{
  const gov=createGovernor();
  feed(gov,8,0,4.1);
  gov.windowStart=-100;
  assert.equal(gov.sample(30,4.5),'ultra','the first decision also starts the hold');
  gov.windowStart=-100;
  assert.equal(gov.sample(30,6.3),'high');
  gov.windowStart=-100;
  assert.equal(gov.sample(30,7),'high','blocked inside two seconds');
  gov.windowStart=-100;
  assert.equal(gov.sample(30,8.5),'medium');
});

test('a locked tier never changes and an unknown lock is refused',()=>{
  const gov=createGovernor({locked:'low'});
  assert.equal(feed(gov,5,0,40),'low');
  assert.throws(()=>createGovernor({locked:'extreme'}),/Unknown tier/);
});

import {windAt,gustAt} from '../../site/fight/world/wind.mjs';
import {presetFor,problems,styles,regions} from '../../site/fight/world/presets.mjs';

test('wind is deterministic, bounded and gusts once per period',()=>{
  const wind={direction:20,base:1.2,gust:3.2,gustPeriod:8};
  assert.deepEqual(windAt(wind,13.37),windAt(wind,13.37));
  let peaks=0,last=0;
  for(let t=0;t<80;t+=.05){
    const w=windAt(wind,t);
    assert(w.strength>=wind.base-1e-9&&w.strength<=wind.base+wind.gust+1e-9);
    assert(Math.abs(Math.hypot(w.x,w.z)-1)<1e-9);
    if(last<.999&&w.gust>=.999)peaks++;
    last=w.gust;
  }
  assert.equal(peaks,10);
  assert.equal(gustAt(8,0),0);
  assert.equal(gustAt(8,2.4),1);
});

test('every field-journal region resolves to a valid atmosphere',()=>{
  const journal=['Hearthmere','Hearthmere Underways','Graven March','The Graven Road','Dunmire','Gloamharbor','Cinderward','Hollow Abbey','Veil Coast Frontier','Salt Waste Frontier','Veil Coast','Salt Waste','Mirror-Salt Waste','Warden Reed','Cairnmarket','Salt Watch','Ember Gate','Sluice Chapel','Pale Measure','Anchor Field','Smothered Kiln','White Meridian'];
  assert.deepEqual([...regions].sort(),[...journal].sort());
  assert.deepEqual([...styles].sort(),['abbey','bog','city','coast','kiln','plateau','salt']);
  for(const name of [...journal,...styles])assert.deepEqual(problems(presetFor(name)),[],name);
  assert.equal(presetFor('Veil Coast Frontier').ground.snow,.42,'overrides merge into the style');
  assert.equal(presetFor('Veil Coast Frontier').ground.color,presetFor('coast').ground.color);
  assert.deepEqual(presetFor('Gloamharbor').weather,[{kind:'rain',intensity:.45}],'lists replace');
  assert.throws(()=>presetFor('Narnia'),/Unknown/);
});

test('canon regions stand on their real skeletons',()=>{
  for(const name of regions)assert.match(presetFor(name).source??'',/^[^:]+, [^:]+: /,name+' names its real place');
  // Only the icefield fjord has a frozen sea; the temperate ports stay open water.
  assert.deepEqual(regions.filter(r=>presetFor(r).features.floes),['Veil Coast Frontier']);
  assert.equal(presetFor('Graven March').style,'plateau','Cache Creek and Bodie are dry plateau, not bog');
  assert.ok(presetFor('Cairnmarket').weather.some(w=>w.kind==='snow'),'Dawson City is subarctic');
  assert.ok(presetFor('White Meridian').sky.elevation>=75,'the noon plaza has a high sun');
  assert.ok(presetFor('Smothered Kiln').features.lava<presetFor('Cinderward').features.lava,'the Smothered Kiln has gone cold');
  for(const name of regions)assert.equal(presetFor(name).grade.shadow,'#2a1830','violet shadows everywhere');
  // Dry country stays dry: the playas, the plateau and the frozen river town hold no open water.
  for(const name of ['Graven March','The Graven Road','Salt Waste','Salt Waste Frontier','Salt Watch','Pale Measure','White Meridian','Cairnmarket'])
    assert.equal(presetFor(name).water.present,false,name);
  assert.equal(presetFor('Mirror-Salt Waste').water.present,true,'the flooded pan is the mirror');
});

test('a broken preset reports what is wrong',()=>{
  const p=presetFor('coast');
  p.fog.density=3;p.weather=[{kind:'hail',intensity:1}];
  assert.deepEqual(problems(p),['fog','weather']);
});
