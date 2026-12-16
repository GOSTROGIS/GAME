import test from 'node:test';
import assert from 'node:assert/strict';
import {createRng} from '../../site/fight/sim/rng.mjs';

test('a seed gives the same stream every time',()=>{
  const a=createRng('run:42'),b=createRng('run:42');
  const xs=Array.from({length:64},()=>a.next()),ys=Array.from({length:64},()=>b.next());
  assert.deepEqual(xs,ys);
  assert(xs.every(x=>x>=0&&x<1));
  assert.notDeepEqual(xs,Array.from({length:64},createRng('run:43').next));
});

test('numeric and string seeds name the same stream',()=>{
  assert.equal(createRng(7).next(),createRng('7').next());
});

test('split streams do not shift each other',()=>{
  const a=createRng('floor'),b=createRng('floor');
  const left=a.split('layout');
  a.split('spawns').next();
  const right=b.split('layout');
  assert.deepEqual(Array.from({length:16},left.next),Array.from({length:16},right.next));
  assert.notEqual(createRng('floor').split('layout').next(),createRng('floor').split('spawns').next());
});

test('helpers stay in range and shuffle keeps every item',()=>{
  const r=createRng('helpers');
  const counts=[0,0,0,0];
  for(let i=0;i<40000;i++)counts[r.int(4)]++;
  for(const c of counts)assert(Math.abs(c-10000)<500,'int(4) is uneven: '+counts);
  const list=[1,2,3,4,5,6,7,8];
  const s=r.shuffle(list);
  assert.deepEqual([...s].sort((x,y)=>x-y),list);
  assert.deepEqual(list,[1,2,3,4,5,6,7,8]);
  assert(list.includes(r.pick(list)));
  assert.throws(()=>r.int(0),/positive/);
  assert.throws(()=>r.pick([]),/empty/);
});

test('the stream is pinned so saved runs replay after code changes',()=>{
  const r=createRng('pin');
  assert.deepEqual(Array.from({length:3},()=>Math.floor(r.next()*1e6)),PIN);
});
const PIN=[925243,886691,289713];

import {generateFloor,solve,roomCounts,lockCounts,restCounts,colours,shapes,neighbours,skillKinds} from '../../site/fight/sim/floor.mjs';
import regions from '../../site/fight/data/regions.json' with {type:'json'};

const regionNames=Object.keys(regions.regions);

function depths(floor){
  const out=new Map([[floor.start,0]]),queue=[floor.start];
  while(queue.length){
    const id=queue.shift();
    for(const n of neighbours(floor,id))if(!out.has(n)){out.set(n,out.get(id)+1);queue.push(n);}
  }
  return out;
}

test('a floor has the tier room count, one start, one boss and grid-adjacent links',()=>{
  for(const tier of [1,2,3,4]){
    const f=generateFloor({seed:1,region:'Dunmire',tier});
    assert.equal(f.rooms.length,roomCounts[tier]);
    assert.equal(f.rooms.filter(r=>r.kind==='start').length,1);
    assert.equal(f.rooms.filter(r=>r.kind==='boss').length,1);
    assert.equal(new Set(f.rooms.map(r=>r.x+','+r.y)).size,f.rooms.length);
    for(const {a,b} of f.links){
      const ra=f.rooms[a],rb=f.rooms[b];
      assert.equal(Math.abs(ra.x-rb.x)+Math.abs(ra.y-rb.y),1);
    }
    assert.equal(f.rooms[f.boss].size,'boss');
  }
  assert.deepEqual(roomCounts,{1:8,2:11,3:14,4:16});
});

test('the same seed, region and tier rebuild the same floor',()=>{
  const a=generateFloor({seed:77,region:'Hollow Abbey',tier:3});
  assert.deepEqual(generateFloor({seed:77,region:'Hollow Abbey',tier:3}),a);
  assert.notDeepEqual(generateFloor({seed:78,region:'Hollow Abbey',tier:3}).rooms,a.rooms);
  assert.notDeepEqual(generateFloor({seed:77,region:'Cinderward',tier:3}).rooms,a.rooms);
  assert.throws(()=>generateFloor({seed:1,region:'Dunmire',tier:5}),/tier/);
});

test('locks, keys and rest points follow the floor rules',()=>{
  const f=generateFloor({seed:9,region:'Dunmire',tier:4});
  const locks=f.links.filter(l=>l.lock);
  assert.equal(locks.length,lockCounts[4]);
  const keys=f.rooms.filter(r=>r.key);
  assert.equal(keys.length,locks.length);
  assert.deepEqual(new Set(keys.map(r=>r.key.colour+' '+r.key.shape)),new Set(locks.map(l=>l.lock.colour+' '+l.lock.shape)));
  for(const l of locks){assert(colours.includes(l.lock.colour));assert(shapes.includes(l.lock.shape));}
  const rests=f.rooms.filter(r=>r.rest);
  assert.equal(rests.length,1+restCounts[4]);
  assert(f.rooms[f.start].rest);
});

test('every floor for seeds 1 to 10,000 at every tier in every region is completable',()=>{
  let floors=0,skillDoors=0;
  const allTools=Object.fromEntries(skillKinds.map(k=>[k,4]));
  for(const region of regionNames)for(const tier of [1,2,3,4])for(let seed=1;seed<=10000;seed++){
    const f=generateFloor({seed,region,tier});
    const {reached,keys}=solve(f);
    if(reached.size!==f.rooms.length||keys.size!==f.links.filter(l=>l.lock).length)
      assert.fail(`${region} tier ${tier} seed ${seed} leaves rooms or keys out of reach`);
    const d=depths(f),boss=f.rooms[f.boss];
    if(neighbours(f,f.boss).length!==1)assert.fail(`${region} tier ${tier} seed ${seed}: the boss room is not a leaf`);
    if(d.get(f.boss)!==Math.max(...d.values()))assert.fail(`${region} tier ${tier} seed ${seed}: the boss room is not at maximum depth`);
    for(const r of f.rooms)if(r.rest&&(r.id===f.boss||neighbours(f,f.boss).includes(r.id)))
      assert.fail(`${region} tier ${tier} seed ${seed}: a rest point touches the boss room`);
    if(boss.key)assert.fail(`${region} tier ${tier} seed ${seed}: a key sits in the boss room`);
    // Skill doors never stand between the party and a key or the boss.
    const bare=solve(f,{tools:{}}),full=solve(f,{tools:allTools});
    if(!bare.reached.has(f.boss)||bare.keys.size!==keys.size)
      assert.fail(`${region} tier ${tier} seed ${seed}: a skill door blocks a key or the boss`);
    if(full.reached.size!==f.rooms.length)assert.fail(`${region} tier ${tier} seed ${seed}: a room is out of reach with every tool`);
    for(const l of f.links)if(l.obstacle){
      skillDoors++;
      if(l.lock||!l.a||!l.b||!skillKinds.includes(l.obstacle.kind)||l.obstacle.grade<1||l.obstacle.grade>tier)
        assert.fail(`${region} tier ${tier} seed ${seed}: bad skill door ${JSON.stringify(l)}`);
    }
    floors++;
  }
  assert.equal(floors,regionNames.length*4*10000);
  // Nearly every floor has at least one, at one per six rooms.
  assert.ok(skillDoors>floors,'only '+skillDoors+' skill doors on '+floors+' floors');
});
