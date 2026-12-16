import test from 'node:test';
import assert from 'node:assert/strict';
import {createSaveStore,memoryBackend,localBackend,keys} from '../../site/fight/platform/storage.mjs';
import {createStore,stashOf} from '../../site/fight/save.mjs';

test('the store hydrates from its backend and reads synchronously',async()=>{
  const backend=memoryBackend(new Map([[keys.player,'oathless_scion']]));
  const store=await createSaveStore(backend,{flushMs:0});
  assert.equal(store.getItem(keys.player),'oathless_scion');
  assert.equal(store.length,1);
  assert.equal(store.key(0),keys.player);
  assert.equal(store.getItem('missing'),null);
});

test('writes stay in memory until a flush, then reach the backend in one batch',async()=>{
  const writes=[];
  const backend=memoryBackend();
  const inner=backend.writeMany;
  backend.writeMany=async entries=>{writes.push(new Map(entries));return inner(entries);};
  const store=await createSaveStore(backend,{flushMs:0});
  store.setItem('hollow-march:a','1');store.setItem('hollow-march:a','2');store.setItem('hollow-march:b','3');
  store.removeItem('hollow-march:b');
  assert.equal(store.getItem('hollow-march:a'),'2');
  assert.equal(store.dirty,true);
  assert.equal(backend.data.size,0);
  assert.deepEqual(await store.flush(),{ok:true});
  assert.equal(writes.length,1);
  assert.deepEqual([...writes[0]],[['hollow-march:a','2'],['hollow-march:b',null]]);
  assert.deepEqual([...backend.data],[['hollow-march:a','2']]);
  assert.equal(store.dirty,false);
});

test('a failed flush keeps the changes and reports the error',async()=>{
  const backend=memoryBackend();
  let fail=true;
  const inner=backend.writeMany;
  backend.writeMany=async e=>{if(fail)throw Error('quota');return inner(e);};
  const store=await createSaveStore(backend,{flushMs:0});
  const errors=[];store.onError(e=>errors.push(e.message));
  store.setItem('hollow-march:a','1');
  const result=await store.flush();
  assert.equal(result.ok,false);
  assert.deepEqual(errors,['quota']);
  assert.equal(store.dirty,true);
  fail=false;
  assert.deepEqual(await store.flush(),{ok:true});
  assert.equal(backend.data.get('hollow-march:a'),'1');
});

test('the dungeon save works on the store unchanged',async()=>{
  const store=await createSaveStore(memoryBackend(),{flushMs:0});
  const saves=createStore(store);
  const save=saves.load();
  stashOf(save,'bell-warden').push({id:'tincture',n:2});
  saves.write(save);
  await store.flush();
  const again=createStore(await createSaveStore(memoryBackend(new Map([[keys.dungeon,store.getItem(keys.dungeon)]])),{flushMs:0}));
  assert.deepEqual(again.load().stashes['bell-warden'],[{id:'tincture',n:2}]);
});

test('the local backend reads only the game\'s own keys',async()=>{
  const m=new Map([['hollow-march:x','1'],['someone-else','2']]);
  const fake={get length(){return m.size;},key:i=>[...m.keys()][i],getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};
  const store=await createSaveStore(localBackend(fake),{flushMs:0});
  assert.equal(store.length,1);
  store.setItem('hollow-march:y','2');await store.flush();
  assert.equal(m.get('hollow-march:y'),'2');
  assert.equal(m.get('someone-else'),'2');
});

test('the key table matches the names already in saves',async()=>{
  const {wardrobeKey}=await import('../../site/fight/gear.mjs');
  assert.equal(keys.growth('bell-warden'),'hollow-march:yard-growth:v1');
  assert.equal(keys.growth('oathless_scion'),'hollow-march:yard-growth:v1:oathless_scion');
  for(const id of ['bell-warden','oathless_scion'])for(const role of [undefined,'player','enemy']){
    assert.equal(keys.wardrobe(id,role),'hollow-march:wardrobe:v1:'+wardrobeKey(id,role));
    assert.equal(keys.armour(id,role),'hollow-march:armour:v1:'+wardrobeKey(id,role));
  }
});
