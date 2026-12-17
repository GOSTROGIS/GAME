import test from 'node:test';
import assert from 'node:assert/strict';
import {saveKey,emptySave,parseSave,createStore,grandfather,move,bank,ownedSet,grantKit,stashOf,beltOf,stashStack,int32Max,saveBudget,migrate} from '../../site/fight/save.mjs';
import {packSize,stashSize} from '../../site/fight/sim/pack.mjs';
import {fittings} from '../../site/fight/gear.mjs';
import {gearItems,consumables} from '../../site/fight/sim/items.mjs';
import {opponents} from '../../site/fight/encounter.mjs';

// The Web Storage surface the store uses, kept in a Map.
function memory(entries={}){
  const map=new Map(Object.entries(entries));
  return {
    get length(){return map.size;},
    key:i=>[...map.keys()][i]??null,
    getItem:k=>map.has(k)?map.get(k):null,
    setItem:(k,v)=>{map.set(k,String(v));},
    removeItem:k=>{map.delete(k);},
    map
  };
}
const good=()=>({...emptySave(),stashes:{'bell-warden':[{id:'tincture',n:5},{id:'armour:mail',n:1}]},pack:[{id:'salts',n:2}],
  belts:{'bell-warden':{pry:2,lantern:1}},keyItems:['key:wax_seal'],owned:['armour:mail','gear:bell-warden:head:vigil']});

test('a save round-trips through storage',()=>{
  const storage=memory(),store=createStore(storage);
  assert.equal(store.write(good()),true);
  assert.deepEqual(createStore(storage).load(),good());
});

test('malformed saves are rejected with a reason',()=>{
  const cases={
    'not JSON':'{',
    'unknown version':{...good(),version:9},
    'more than 120':{...good(),stashes:{'bell-warden':Array.from({length:121},()=>({id:'armour:mail',n:1}))}},
    'unknown character':{...good(),stashes:{nobody:[]}},
    'bad count  ':{...good(),stashes:{'bell-warden':[{id:'tincture',n:stashStack+1}]}},
    'more than 12':{...good(),pack:Array.from({length:13},()=>({id:'armour:mail',n:1}))},
    'unknown item':{...good(),pack:[{id:'ash coin',n:1}]},
    'bad count':{...good(),pack:[{id:'tincture',n:6}]},
    'bad count ':{...good(),pack:[{id:'armour:silk',n:0}]},
    'malformed slot':{...good(),pack:[{id:'tincture',n:1,found:1}]},
    'bad tool':{...good(),belts:{'bell-warden':{axe:1}}},
    'bad tool ':{...good(),belts:{'bell-warden':{pry:5}}},
    'belt belongs to an unknown':{...good(),belts:{nobody:{}}},
    'unknown field':{...good(),belt:{}},
    'key slot':{...good(),keyItems:['tincture']},
    'owned list':{...good(),owned:['tincture']},
    'owned list ':{...good(),owned:['armour:mail','armour:mail']},
    'kit list':{...good(),kits:['nobody']},
    'kit list ':{...good(),kits:['bell-warden','bell-warden']},
    'not an object':[]
  };
  for(const [want,save] of Object.entries(cases)){
    const result=parseSave(typeof save==='string'?save:JSON.stringify(save));
    assert.equal(result.ok,false,want);
    assert.match(result.error,new RegExp(want.trim()),want);
  }
  assert.equal(parseSave(JSON.stringify(good())).ok,true);
});

test('a rejected save is set aside and the store starts fresh',()=>{
  const storage=memory({[saveKey]:'{"version":9}'});
  const save=createStore(storage).load();
  assert.deepEqual(save,emptySave());
  assert.equal(storage.getItem(saveKey+':rejected'),'{"version":9}');
  assert.deepEqual(JSON.parse(storage.getItem(saveKey)),emptySave());
  assert.throws(()=>createStore(storage).write({...emptySave(),owned:['tincture']}),/bad save/);
});

test('pieces the player already wears are owned from the start, opponents are not',()=>{
  const storage=memory({
    'hollow-march:wardrobe:v1:bell-warden':JSON.stringify({head:'vigil',shoulders:'mantle',wrists:'tide'}),
    'hollow-march:armour:v1:bell-warden':'plate',
    'hollow-march:wardrobe:v1:player:oathless_scion':JSON.stringify({head:'exile'}),
    'hollow-march:wardrobe:v1:oathless_scion':JSON.stringify({head:'vowband'}),
    'hollow-march:armour:v1:enemy:bell-warden':'mail',
    'hollow-march:wardrobe:v1:player:nobody':JSON.stringify({head:'x'}),
    'hollow-march:wardrobe:v1:player:broken':'{'
  });
  assert.deepEqual(grandfather(storage),['armour:plate','gear:bell-warden:head:vigil','gear:bell-warden:wrists:tide','gear:oathless_scion:head:exile']);
  assert.deepEqual(createStore(storage).load().owned,grandfather(storage));
});

test('moving between stash and pack respects stacks and limits',()=>{
  const W='bell-warden';
  const save={...emptySave(),stashes:{[W]:[{id:'tincture',n:4},{id:'armour:mail',n:1}]},pack:[{id:'tincture',n:3}]};
  assert.equal(move(save,'stash','pack',0,W),true);
  assert.deepEqual(save.pack,[{id:'tincture',n:5},{id:'tincture',n:2}]);
  save.pack=Array.from({length:12},()=>({id:'armour:silk',n:1}));
  assert.equal(move(save,'stash','pack',0,W),false);
  assert.equal(move(save,'stash','pack',9,W),false);
  assert.equal(move(save,'pack','pack',0,W),false);
  assert.equal(move(save,'stash','pack',0),false,'a stash move needs its character');
  save.pack[11]={id:'tincture',n:3};
  save.stashes[W]=[{id:'tincture',n:4}];
  assert.equal(move(save,'stash','pack',0,W),true,'a partial top-up still counts');
  assert.deepEqual(save.stashes[W],[{id:'tincture',n:2}]);
  assert.deepEqual(save.pack[11],{id:'tincture',n:5});
});

test('banking a floor keeps the pack and makes its gear owned',()=>{
  const save={...emptySave(),owned:['armour:silk']};
  bank(save,{pack:[{id:'tincture',n:2},{id:'armour:plate',n:1},{id:'gear:bell-warden:head:reed',n:1}],belt:{pry:1},keyItems:[]},'bell-warden');
  assert.deepEqual(save.belts,{'bell-warden':{pry:1}});
  assert.deepEqual(save.pack,[{id:'tincture',n:2},{id:'armour:plate',n:1},{id:'gear:bell-warden:head:reed',n:1}]);
  assert.deepEqual([...ownedSet(save)],['armour:plate','armour:silk','gear:bell-warden:head:reed']);
  assert.equal(parseSave(JSON.stringify(save)).ok,true);
});

test('each fighter gets its starting kit once, and older saves without a kit list still load',()=>{
  const save=emptySave();
  assert.equal(grantKit(save,'bell-warden'),true);
  assert.deepEqual(save.pack,[{id:'tincture',n:3}]);
  assert.deepEqual(save.belts,{'bell-warden':{lantern:1}});
  assert.equal(grantKit(save,'bell-warden'),false);
  assert.deepEqual(save.pack,[{id:'tincture',n:3}]);
  assert.equal(grantKit(save,'oathless_scion'),true);
  assert.deepEqual(save.pack,[{id:'tincture',n:5},{id:'tincture',n:1}]);
  assert.deepEqual(save.kits,['bell-warden','oathless_scion']);
  assert.equal(parseSave(JSON.stringify(save)).ok,true);
  const old={...good()};delete old.kits;
  assert.equal(parseSave(JSON.stringify(old)).ok,true);
  assert.equal(grantKit(old,'bell-warden'),true);
  const full={...emptySave(),pack:Array.from({length:12},()=>({id:'armour:silk',n:1}))};
  grantKit(full,'bell-warden');
  assert.deepEqual(full.stashes['bell-warden'],[{id:'tincture',n:3}],'a full pack sends the kit to that character\'s stash');
});

test('each character keeps its own stash, and stash stacks run to the safe cap',()=>{
  const save=emptySave();
  stashOf(save,'bell-warden').push({id:'tincture',n:stashStack});
  assert.deepEqual(stashOf(save,'oathless_scion'),[],'another character starts with an empty stash');
  assert.equal(parseSave(JSON.stringify(save)).ok,true);
  // A whole pack of the same item still fits on top without passing a C# int.
  assert.ok(stashStack+packSize*5<=int32Max);
  save.pack=[{id:'tincture',n:5}];
  stashOf(save,'bell-warden')[0].n=stashStack-5;
  assert.equal(move(save,'pack','stash',0,'bell-warden'),true);
  assert.deepEqual(stashOf(save,'bell-warden'),[{id:'tincture',n:stashStack}]);
  save.pack=[{id:'tincture',n:1}];
  assert.equal(move(save,'pack','stash',0,'bell-warden'),true,'a full stack starts a new one');
  assert.deepEqual(stashOf(save,'bell-warden')[1],{id:'tincture',n:1});
});

test('an old shared stash goes whole to the first character that opens one',()=>{
  const old={version:1,stash:[{id:'tincture',n:5},{id:'tincture',n:2},{id:'armour:mail',n:1}],pack:[],belt:{},keyItems:[],owned:[],kits:[],map:{}};
  const parsed=parseSave(JSON.stringify(old));
  assert.equal(parsed.ok,true);
  const save=parsed.save;
  assert.equal(save.version,3);
  assert.deepEqual(stashOf(save,'oathless_scion'),[{id:'tincture',n:7},{id:'armour:mail',n:1}]);
  assert.equal(save.unclaimed,undefined);
  assert.deepEqual(stashOf(save,'bell-warden'),[],'nothing is copied to a second character');
  assert.equal(migrate({version:3}).version,3);
});

test('the largest possible save stays inside the save budget',()=>{
  // Every character with fittings holds every item it can own at the stack
  // cap, the pack and belt are full and every map node is cleared.
  const save=emptySave();
  for(const id of fittings.keys()){
    const ids=[...consumables.map(c=>c.id),...gearItems(id).map(i=>i.id)];
    assert.ok(ids.length<=stashSize,id+' can own more kinds of item than a stash has slots');
    save.stashes[id]=ids.map(x=>({id:x,n:stashStack}));
    save.map[id]={cleared:Array.from({length:22},(_,i)=>'Region '+i),routes:Array.from({length:8},(_,i)=>'Route '+i)};
  }
  save.pack=Array.from({length:packSize},()=>({id:'tincture',n:5}));
  for(const id of fittings.keys())save.belts[id]={pry:4,cutters:4,lantern:4,spade:4};
  save.kits=[...fittings.keys()];
  save.owned=[...new Set([...fittings.keys()].flatMap(id=>gearItems(id).map(i=>i.id)))].sort();
  // Every opponent recruited, and each follower slot's pack and stash full
  // of the longest item ids there are.
  const longest=[...save.owned].sort((a,b)=>b.length-a.length).slice(0,stashSize);
  save.followers={recruited:Object.keys(opponents),slots:Object.keys(opponents).slice(0,3).map(who=>({who,
    pack:longest.slice(0,packSize).map(id=>({id,n:1})),stash:longest.map(id=>({id,n:stashStack}))}))};
  assert.equal(parseSave(JSON.stringify(save)).ok,true);
  const size=JSON.stringify(save).length;
  assert.ok(size<=saveBudget,'the largest save is '+size+' characters, over the budget of '+saveBudget);
  console.log('# largest possible save: '+size+' characters for '+fittings.size+' characters');
});

test('each character keeps its own tool belt, and an old shared belt goes whole to the first',()=>{
  const save=emptySave();
  grantKit(save,'bell-warden');
  assert.deepEqual(beltOf(save,'bell-warden'),{lantern:1});
  assert.deepEqual(beltOf(save,'oathless_scion'),{},'a second character starts with an empty belt');
  bank(save,{pack:[],belt:{lantern:1,pry:2},keyItems:[]},'bell-warden');
  assert.deepEqual(save.belts['oathless_scion'],{});
  const old={version:2,stashes:{},pack:[],belt:{pry:3,lantern:1},keyItems:[],owned:[],kits:[],map:{}};
  const parsed=parseSave(JSON.stringify(old));
  assert.equal(parsed.ok,true);
  assert.deepEqual(beltOf(parsed.save,'oathless_scion'),{pry:3,lantern:1});
  assert.deepEqual(beltOf(parsed.save,'bell-warden'),{},'nothing is copied to a second character');
});
