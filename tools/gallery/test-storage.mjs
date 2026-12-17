import test from 'node:test';
import assert from 'node:assert/strict';
import {createSaveStore,memoryBackend,localBackend,localJournal,keys} from '../../site/fight/platform/storage.mjs';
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

// A page closed before its write lands keeps that write. The unconfirmed
// changes are copied to a synchronous journal when the page hides, and the
// next store built on the same journal replays them.
function fakeLocal(){
  const m=new Map();
  return {getItem:k=>m.has(k)?m.get(k):null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),get size(){return m.size;}};
}
test('changes not yet written survive a closed page through the journal',async()=>{
  const ls=fakeLocal(),backend=memoryBackend();
  backend.writeMany=()=>new Promise(()=>{});
  const first=await createSaveStore(backend,{flushMs:0,journal:localJournal('hm-journal:v1:a',ls)});
  first.setItem(keys.player,'oathless_scion');
  first.flush();
  first.setItem(keys.whistle,'on');
  first.stash();
  const fresh=memoryBackend();
  const second=await createSaveStore(fresh,{flushMs:0,journal:localJournal('hm-journal:v1:a',ls)});
  assert.equal(second.getItem(keys.player),'oathless_scion');
  assert.equal(second.getItem(keys.whistle),'on');
  await second.flush();
  const stored=await fresh.readAll();
  assert.equal(stored.get(keys.player),'oathless_scion');
  assert.equal(ls.getItem('hm-journal:v1:a'),null,'the journal clears once the backend has the changes');
});
test('a journal of a removed key replays the removal',async()=>{
  const ls=fakeLocal();
  const backend=memoryBackend(new Map([[keys.whistle,'on']]));
  const first=await createSaveStore(backend,{flushMs:0,journal:localJournal('j',ls)});
  first.removeItem(keys.whistle);first.stash();
  const second=await createSaveStore(memoryBackend(new Map([[keys.whistle,'on']])),{flushMs:0,journal:localJournal('j',ls)});
  assert.equal(second.getItem(keys.whistle),null);
});
test('nothing pending writes no journal',async()=>{
  const ls=fakeLocal();
  const store=await createSaveStore(memoryBackend(),{flushMs:0,journal:localJournal('j',ls)});
  store.setItem(keys.whistle,'on');await store.flush();store.stash();
  assert.equal(ls.size,0);
});
