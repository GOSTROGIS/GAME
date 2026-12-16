import test from 'node:test';
import assert from 'node:assert/strict';
import {createRng} from '../../site/fight/sim/rng.mjs';
import {item,gearItems,rarities} from '../../site/fight/sim/items.mjs';
import * as loot from '../../site/fight/sim/loot.mjs';
const {rarityWeights,rollRarity,roll,tableFor,dropsFor,dropChance}=loot;
import {fittings,loadout} from '../../site/fight/gear.mjs';

const rolls=100000;

test('every gear item a fighter can find resolves and fits that fighter',()=>{
  let count=0;
  for(const id of fittings.keys()){
    for(const it of gearItems(id)){
      assert.deepEqual(item(it.id),it);
      if(it.kind==='gear'){
        assert.equal(it.wearer,id);
        assert.equal(loadout({[it.slot]:it.piece},id)[it.slot],it.piece);
      }
      count++;
    }
  }
  assert.ok(count>1000,'expected gear for the whole catalog, got '+count);
});

test('unknown and malformed ids resolve to nothing',()=>{
  for(const id of ['','tincture ','tool:pry','tool:pry:0','tool:pry:5','tool:axe:1','armour:original',
    'gear:bell-warden:head:bare','gear:bell-warden:head:nope','key:Bad Id',null,{}])assert.equal(item(id),null,String(id));
});

test('rarity shares match the spec within half a point at every tier',()=>{
  for(const tier of [1,2,3,4]){
    const rng=createRng('rarity-'+tier),count={common:0,uncommon:0,rare:0,relic:0};
    for(let i=0;i<rolls;i++)count[rollRarity(rng,tier)]++;
    const total=Object.values(rarityWeights[tier]).reduce((a,b)=>a+b,0);
    for(const r of rarities){
      const share=100*count[r]/rolls,want=100*rarityWeights[tier][r]/total;
      assert.ok(Math.abs(share-want)<.5,`tier ${tier} ${r}: ${share.toFixed(2)} vs ${want}`);
    }
  }
  const rng=createRng('tier-one');
  for(let i=0;i<rolls;i++)assert.notEqual(rollRarity(rng,1),'relic');
});

test('a rarity missing from a table is left out, never rolled empty',()=>{
  const rng=createRng('missing'),table=tableFor({foeId:'x',tables:{x:['tincture','salts']}});
  for(let i=0;i<1000;i++)assert.ok(['tincture','salts'].includes(roll(rng,{tier:4,table})));
});

test('drop chance by group, cutters and bosses',()=>{
  const cases=[['bestiary',.4,{}],['mutants',.4,{}],['people',.5,{}],['cast',.5,{}],['bestiary',.5,{cutters:1}],['people',.6,{cutters:3}]];
  for(const [group,want,belt] of cases){
    const rng=createRng('chance-'+group+JSON.stringify(belt));
    let hits=0;
    for(let i=0;i<rolls;i++)hits+=dropsFor(rng,{tier:2,foeId:'f',group,wearer:'bell-warden',belt}).length;
    assert.ok(Math.abs(hits/rolls-want)<.005,`${group} ${JSON.stringify(belt)}: ${hits/rolls}`);
  }
  assert.equal(dropChance('bosses'),1);
  const rng=createRng('boss');
  for(let i=0;i<1000;i++)assert.equal(dropsFor(rng,{tier:1,foeId:'b',group:'bosses',wearer:'bell-warden'}).length,2);
});

test('default gear belongs to the wearer and a foe table replaces the default',()=>{
  const rng=createRng('wearer');
  for(let i=0;i<20000;i++)for(const id of dropsFor(rng,{tier:4,foeId:'f',group:'bosses',wearer:'bell-warden'})){
    const it=item(id);
    if(it.kind==='gear')assert.equal(it.wearer,'bell-warden');
  }
  const own={f:['gear:bell-warden:head:vigil']};
  for(let i=0;i<200;i++)assert.deepEqual(dropsFor(rng,{tier:1,foeId:'f',group:'bosses',wearer:'oathless_scion',tables:own}),
    ['gear:bell-warden:head:vigil','gear:bell-warden:head:vigil']);
  assert.throws(()=>tableFor({foeId:'f',tables:{f:['ash coin']}}),/Unknown item/);
});

test('the same seed gives the same drops',()=>{
  const run=seed=>{const rng=createRng(seed);return Array.from({length:500},()=>dropsFor(rng,{tier:3,foeId:'f',group:'people',wearer:'bell-warden'}));};
  assert.deepEqual(run('same'),run('same'));
  assert.notDeepEqual(run('same'),run('other'));
});

test('room spoils follow the pry bar, the spade and side rooms',()=>{
  const {clearSpoils,spadeChance}=loot;
  const rng=createRng('spoils');
  for(let i=0;i<500;i++)assert.deepEqual(clearSpoils(rng,{tier:2,belt:{},wearer:'bell-warden'}),[]);
  for(let i=0;i<500;i++)assert.equal(clearSpoils(rng,{tier:2,belt:{pry:1},wearer:'bell-warden'}).length,1);
  for(let i=0;i<500;i++)assert.equal(clearSpoils(rng,{tier:2,belt:{},wearer:'bell-warden',sideRoom:true}).length,1);
  let dug=0;
  for(let i=0;i<rolls;i++){
    const got=clearSpoils(rng,{tier:2,belt:{spade:2},wearer:'bell-warden'});
    for(const id of got)assert.equal(item(id).kind,'consumable');
    dug+=got.length;
  }
  assert.ok(Math.abs(dug/rolls-spadeChance)<.005,String(dug/rolls));
});
