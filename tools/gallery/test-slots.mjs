import test from 'node:test';
import assert from 'node:assert/strict';
import {createSaveStore,memoryBackend,keys} from '../../site/fight/platform/storage.mjs';
import {slotBudget,headroom,xboxQuota,xboxFileLimit,slotCap,memorySlots,slotBackend,routedBackend,openSlots,settingsKeys} from '../../site/fight/platform/slots.mjs';
import {fighters} from '../../site/fight/encounter.mjs';
import {fittings,loadout} from '../../site/fight/gear.mjs';
import {gearItems,consumables} from '../../site/fight/sim/items.mjs';
import {packSize,stashSize} from '../../site/fight/sim/pack.mjs';
import {armourOptions} from '../../site/fight/armour.mjs';
import {emptySave,stashStack,saveKey} from '../../site/fight/save.mjs';
import {dungeons} from '../../site/fight/expeditions.mjs';
import {beastRegions} from '../../site/fight/beast-variants.mjs';
import {disciplines} from '../../site/fight/disciplines.mjs';
import {threshold,skillCap} from '../../site/fight/mastery.mjs';
import {attributes,baseRank,maxRank} from '../../site/fight/stats.mjs';
import {cost} from '../../site/fight/growth.mjs';
import {walletKey} from '../../site/fight/growth-store.mjs';

const bytes=entries=>new TextEncoder().encode(JSON.stringify(entries)).length;
const clockAt=t=>()=>t;

test('each platform caps its slots by the slot budget',()=>{
  assert.ok(slotBudget<=xboxFileLimit,'a slot must fit in one Xbox save file');
  assert.equal(slotCap({platform:'xbox'}),Math.floor((xboxQuota-headroom)/slotBudget));
  assert.equal(slotCap({platform:'xbox'}),31);
  assert.equal(slotCap({platform:'web',quota:1e9}),Math.floor((0.8e9-headroom)/slotBudget));
  assert.equal(slotCap({platform:'steam',quota:100*1024*1024}),9);
  assert.equal(slotCap({platform:'web',quota:null}),Infinity);
  assert.equal(slotCap({platform:'web',quota:headroom}),0);
});

test('a slot store merges writes, keeps its summary current and refuses to pass the budget',async()=>{
  const db=memorySlots();
  await db.write({id:'a',meta:{id:'a',name:null,body:'bell-warden',createdAt:1,updatedAt:1,playtimeMs:0,location:'yard',bytes:2},entries:{'hollow-march:x':'1'}});
  let played=1500;
  const backend=slotBackend(db,'a',{played:()=>{const p=played;played=0;return p;},now:clockAt(50)});
  backend.location='dungeon';
  await backend.writeMany(new Map([['hollow-march:y','2'],['hollow-march:x',null]]));
  const record=await db.read('a');
  assert.deepEqual(record.entries,{'hollow-march:y':'2'});
  assert.equal(record.meta.updatedAt,50);
  assert.equal(record.meta.playtimeMs,1500);
  assert.equal(record.meta.location,'dungeon');
  assert.equal(record.meta.bytes,bytes(record.entries));
  await assert.rejects(backend.writeMany(new Map([['hollow-march:big','x'.repeat(slotBudget)]])),/This save is full/);
  assert.deepEqual((await db.read('a')).entries,{'hollow-march:y':'2'},'a refused write changes nothing');
});

test('a full slot keeps the change pending and reports it, so nothing is lost silently',async()=>{
  const db=memorySlots();
  await db.write({id:'a',meta:{id:'a',body:'bell-warden',createdAt:1,updatedAt:1,playtimeMs:0,location:'yard',bytes:2},entries:{}});
  const store=await createSaveStore(slotBackend(db,'a'),{flushMs:0});
  const errors=[];store.onError(e=>errors.push(e.message));
  store.setItem('hollow-march:big','x'.repeat(slotBudget));
  const result=await store.flush();
  assert.equal(result.ok,false);
  assert.match(errors[0],/This save is full/);
  assert.equal(store.dirty,true);
  assert.equal(store.getItem('hollow-march:big').length,slotBudget,'the game keeps playing from memory');
});

test('settings are shared by every slot and the rest belongs to the slot being played',async()=>{
  const settings=memoryBackend(new Map([[keys.textSize,'1.2'],['hollow-march:dungeon:v1','{"old":true}']]));
  const db=memorySlots([{id:'a',meta:{id:'a',body:'bell-warden',createdAt:1,updatedAt:1,playtimeMs:0,location:'yard',bytes:0},entries:{[keys.dungeon]:'{"slot":true}'}}]);
  const store=await createSaveStore(routedBackend(settings,slotBackend(db,'a')),{flushMs:0});
  assert.equal(store.getItem(keys.textSize),'1.2');
  assert.equal(store.getItem(keys.dungeon),'{"slot":true}','the slot wins for game keys');
  store.setItem(keys.textSize,'1.4');
  store.setItem(keys.player,'oathless_scion');
  await store.flush();
  assert.equal(settings.data.get(keys.textSize),'1.4');
  assert.equal(settings.data.has(keys.player),false);
  assert.equal((await db.read('a')).entries[keys.player],'oathless_scion');
  assert.equal((await db.read('a')).entries[keys.textSize],undefined);
  for(const k of settingsKeys)assert.ok(k.startsWith('hollow-march:'));
});

test('progress saved before slots becomes the first slot, and the old copy stays',async()=>{
  const legacy=memoryBackend(new Map([[keys.player,'oathless_scion'],[keys.dungeon,'{"v":3}'],[keys.textSize,'1.1'],['other-site','x']]));
  const slots=openSlots({db:memorySlots(),settings:legacy,quota:1e9,now:clockAt(7)});
  const id=await slots.current(legacy);
  const record=await slots.db.read(id);
  assert.equal(record.meta.body,'oathless_scion');
  assert.deepEqual(record.entries,{[keys.player]:'oathless_scion',[keys.dungeon]:'{"v":3}'});
  assert.equal(legacy.data.get(keys.dungeon),'{"v":3}','the old copy is untouched');
  assert.equal(legacy.data.get(keys.lastSlot),id);
  assert.equal(await slots.current(legacy),id,'the same slot opens next time');
  assert.equal(await slots.adoptLegacy(legacy),null,'adopted only once');
});

test('a player with no progress starts as a new Bell Warden',async()=>{
  const settings=memoryBackend();
  const slots=openSlots({db:memorySlots(),settings,quota:1e9});
  const id=await slots.current(settings);
  assert.equal((await slots.db.read(id)).meta.body,'bell-warden');
  assert.deepEqual((await slots.db.read(id)).entries,{});
});

test('a new character is refused in plain words when the platform is full',async()=>{
  const settings=memoryBackend();
  const slots=openSlots({db:memorySlots(),settings,platform:'steam',quota:2*slotBudget/0.8+headroom/0.8});
  assert.equal(await slots.cap(),2);
  assert.equal((await slots.create({body:'bell-warden'})).ok,true);
  assert.equal((await slots.create({body:'oathless_scion'})).ok,true);
  const third=await slots.create({body:'vesper-cant'});
  assert.equal(third.ok,false);
  assert.match(third.reason,/^There is room for 2 saves on this system, and all of them are in use\./);
  const [newest]=await slots.list();
  await slots.remove(newest.id);
  assert.equal((await slots.create({body:'vesper-cant'})).ok,true,'deleting a save makes room');
});

test('a heavily played slot fits the budget with room to spare',()=>{
  // The largest dungeon save, as in test-save.mjs.
  const save=emptySave();
  for(const id of fittings.keys()){
    save.stashes[id]=[...consumables.map(c=>c.id),...gearItems(id).map(i=>i.id)].slice(0,stashSize).map(x=>({id:x,n:stashStack}));
    save.map[id]={cleared:Array.from({length:22},(_,i)=>'Region '+i),routes:Array.from({length:8},(_,i)=>'Route '+i)};
    save.belts[id]={pry:4,cutters:4,lantern:4,spade:4};
  }
  save.pack=Array.from({length:packSize},()=>({id:'tincture',n:5}));
  save.kits=[...fittings.keys()];
  save.owned=[...new Set([...fittings.keys()].flatMap(id=>gearItems(id).map(i=>i.id)))].sort();
  const entries={[saveKey]:JSON.stringify(save)};
  // Every fighter's gear, in both roles, with the longest item in every slot.
  for(const id of Object.keys(fighters)){
    const longest={};
    for(const {key,items} of fittings.get(id)?.slots??[])longest[key]=items.reduce((a,b)=>b.id.length>a.id.length?b:a).id;
    const armour=armourOptions(id).reduce((a,b)=>b.id.length>a.length?b.id:a,'');
    for(const role of ['player','enemy']){
      entries[keys.wardrobe(id,role)]=JSON.stringify(loadout(longest,id));
      if(armour)entries[keys.armour(id,role)]=armour;
    }
  }
  const everythingElse=bytes(entries);
  // One character played to every limit: every foe beaten, every region, all
  // 999 floors of every dungeon, every counter at its cap, every rank bought.
  const id='bell-warden';
  const ceiling=threshold(skillCap);
  const maxed={
    earned:cost((maxRank-baseRank)*attributes.length),
    growth:Object.fromEntries(attributes.map(k=>[k,maxRank-baseRank])),
    mastery:{
      xp:Object.fromEntries(disciplines(id).map(k=>[k,ceiling])),
      victories:Number.MAX_SAFE_INTEGER,
      foes:Object.keys(fighters),
      regions:beastRegions.map(r=>r.id).filter(r=>r!=='original'),
      floors:dungeons.flatMap(d=>Array.from({length:999},(_,i)=>d.id+'/'+(i+1))),
    },
  };
  const perCharacter=bytes({[walletKey(id)]:JSON.stringify(maxed)})-2;
  const fit=Math.floor((slotBudget-everythingElse)/perCharacter);
  console.log(`# slot budget ${slotBudget} bytes: roster gear and the largest dungeon save take ${everythingElse}, a fully maxed character ${perCharacter}, so ${fit} fully maxed characters fit beside them`);
  assert.ok(everythingElse<slotBudget/2,'the shared part of a slot uses under half the budget');
  assert.ok(fit>=1);
});

test('a visit counts playtime and the last place even when nothing is saved',async()=>{
  const db=memorySlots();
  await db.write({id:'a',meta:{id:'a',body:'bell-warden',createdAt:1,updatedAt:1,playtimeMs:500,location:'yard',bytes:2},entries:{'hollow-march:x':'1'}});
  const backend=slotBackend(db,'a',{played:()=>2500,now:clockAt(90)});
  backend.location='dungeon';
  await backend.touch();
  const record=await db.read('a');
  assert.deepEqual(record.entries,{'hollow-march:x':'1'});
  assert.deepEqual([record.meta.playtimeMs,record.meta.location,record.meta.updatedAt],[3000,'dungeon',90]);
});

test('the testing grounds keep their own slot out of the save list',async()=>{
  const {openSlots,memorySlots,testingSlotId}=await import('../../site/fight/platform/slots.mjs');
  const legacy=memoryBackend(new Map([[keys.player,'aden_gull'],['hollow-march:yard-growth:v1','{"earned":5}']]));
  const slots=openSlots({db:memorySlots(),settings:memoryBackend()});
  const mine=await slots.create({name:'Mine',body:'oathless_scion'});
  await slots.choose(mine.id);
  assert.equal(await slots.testing(legacy),testingSlotId);
  const record=await slots.db.read(testingSlotId);
  assert.equal(record.meta.body,'aden_gull');
  assert.equal(record.entries['hollow-march:yard-growth:v1'],'{"earned":5}');
  assert.deepEqual((await slots.list()).map(m=>m.id),[mine.id]);
  assert.equal(await slots.last(),mine.id);
  assert.equal(await slots.testing(legacy),testingSlotId,'the same slot is reused');
});
