import test from 'node:test';
import assert from 'node:assert/strict';
import {saveKey,emptySave,parseSave,createStore,grandfather,move,bank,ownedSet,grantKit} from '../../site/fight/save.mjs';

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
const good=()=>({...emptySave(),stash:[{id:'tincture',n:5},{id:'armour:mail',n:1}],pack:[{id:'salts',n:2}],
  belt:{pry:2,lantern:1},keyItems:['key:wax_seal'],owned:['armour:mail','gear:bell-warden:head:vigil']});

test('a save round-trips through storage',()=>{
  const storage=memory(),store=createStore(storage);
  assert.equal(store.write(good()),true);
  assert.deepEqual(createStore(storage).load(),good());
});

test('malformed saves are rejected with a reason',()=>{
  const cases={
    'not JSON':'{',
    'unknown version':{...good(),version:2},
    'more than 120':{...good(),stash:Array.from({length:121},()=>({id:'armour:mail',n:1}))},
    'more than 12':{...good(),pack:Array.from({length:13},()=>({id:'armour:mail',n:1}))},
    'unknown item':{...good(),pack:[{id:'ash coin',n:1}]},
    'bad count':{...good(),pack:[{id:'tincture',n:6}]},
    'bad count ':{...good(),pack:[{id:'armour:silk',n:0}]},
    'malformed slot':{...good(),pack:[{id:'tincture',n:1,found:1}]},
    'bad tool':{...good(),belt:{axe:1}},
    'bad tool ':{...good(),belt:{pry:5}},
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
  const save={...emptySave(),stash:[{id:'tincture',n:4},{id:'armour:mail',n:1}],pack:[{id:'tincture',n:3}]};
  assert.equal(move(save,'stash','pack',0),true);
  assert.deepEqual(save.pack,[{id:'tincture',n:5},{id:'tincture',n:2}]);
  save.pack=Array.from({length:12},()=>({id:'armour:silk',n:1}));
  assert.equal(move(save,'stash','pack',0),false);
  assert.equal(move(save,'stash','pack',9),false);
  assert.equal(move(save,'pack','pack',0),false);
  save.pack[11]={id:'tincture',n:3};
  save.stash=[{id:'tincture',n:4}];
  assert.equal(move(save,'stash','pack',0),true,'a partial top-up still counts');
  assert.deepEqual(save.stash,[{id:'tincture',n:2}]);
  assert.deepEqual(save.pack[11],{id:'tincture',n:5});
});

test('banking a floor keeps the pack and makes its gear owned',()=>{
  const save={...emptySave(),owned:['armour:silk']};
  bank(save,{pack:[{id:'tincture',n:2},{id:'armour:plate',n:1},{id:'gear:bell-warden:head:reed',n:1}],belt:{pry:1},keyItems:[]});
  assert.deepEqual(save.pack,[{id:'tincture',n:2},{id:'armour:plate',n:1},{id:'gear:bell-warden:head:reed',n:1}]);
  assert.deepEqual([...ownedSet(save)],['armour:plate','armour:silk','gear:bell-warden:head:reed']);
  assert.equal(parseSave(JSON.stringify(save)).ok,true);
});

test('each fighter gets its starting kit once, and older saves without a kit list still load',()=>{
  const save=emptySave();
  assert.equal(grantKit(save,'bell-warden'),true);
  assert.deepEqual(save.pack,[{id:'tincture',n:3}]);
  assert.deepEqual(save.belt,{lantern:1});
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
  assert.deepEqual(full.stash,[{id:'tincture',n:3}],'a full pack sends the kit to the stash');
});
