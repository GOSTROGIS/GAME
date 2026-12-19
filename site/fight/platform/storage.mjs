// One save boundary for every platform. The game reads and writes a
// Storage-shaped object in memory, synchronously, as it always has. A backend
// moves whole documents underneath: localStorage on the web, files synced by
// Steam Auto-Cloud on desktop, connected storage on a console, a Map in tests.
// Writes are batched and flushed on a timer, on suspend and before quitting,
// so a cloud backend sees a handful of writes, not one per pickup.

// Every key the game uses, in one place.
export const keys=Object.freeze({
  player:'hollow-march:yard-player:v1',
  growth:id=>id==='bell-warden'?'hollow-march:yard-growth:v1':'hollow-march:yard-growth:v1:'+id,
  practice:id=>'hollow-march:yard-growth:v1:practice:'+id,
  // The Warden as player and everyone else as an opponent keep their bare id,
  // as saves did before roles existed. Same rule as wardrobeKey in gear.mjs.
  wardrobe:(id,role)=>'hollow-march:wardrobe:v1:'+roleSlot(id,role),
  armour:(id,role)=>'hollow-march:armour:v1:'+roleSlot(id,role),
  expedition:(player,route)=>`hollow-march:expeditions:v1:${player}:${route}`,
  quests:player=>'hollow-march:quests:v1:'+player,
  whistle:'hollow-march:yard-whistle:v1',
  music:'hollow-march:music:v1',
  textSize:'hollow-march:text-size:v1',
  dungeon:'hollow-march:dungeon:v1',
  lastSlot:'hollow-march:last-slot:v1',
});
const ours=k=>k.startsWith('hollow-march:');
function roleSlot(id,role){
  const original=id==='bell-warden'?'player':'enemy';
  return (role??original)===original?id:role+':'+id;
}

// The store the running game uses. A page installs it once at boot, through
// platform/boot.mjs. Before that, and in tools that never boot, modules fall
// back to the browser's own localStorage, which is what they used before.
let current=null;
export function useStorage(store){current=store;}
export function gameStorage(){
  if(current)return current;
  try{return globalThis.localStorage??null;}catch{return null;}
}

// Backends. Each reads everything once and writes a batch: a Map of key to
// string, with null meaning remove.
export function localBackend(storage=globalThis.localStorage){
  return {
    name:'local',quota:null,
    async readAll(){
      const out=new Map();
      for(let i=0;i<storage.length;i++){const k=storage.key(i);if(ours(k))out.set(k,storage.getItem(k));}
      return out;
    },
    async writeMany(entries){
      for(const [k,v] of entries)v==null?storage.removeItem(k):storage.setItem(k,v);
    },
  };
}
export function memoryBackend(seed=new Map()){
  const data=new Map(seed);
  return {name:'memory',quota:null,data,
    async readAll(){return new Map(data);},
    async writeMany(entries){for(const [k,v] of entries)v==null?data.delete(k):data.set(k,v);}};
}
// A desktop shell's preload script provides bridge.readAll() and
// bridge.writeMany(entries). It writes each key family to its own file under
// the user's save folder, through a temporary file and a rename, and Steam
// Auto-Cloud syncs that folder.
export function fileBackend(bridge){
  return {name:'file',quota:bridge.quota??null,
    async readAll(){return new Map(Object.entries(await bridge.readAll()));},
    async writeMany(entries){await bridge.writeMany(Object.fromEntries(entries));}};
}

// Picks the backend for where the game is running. Falls back to memory when
// the browser refuses storage (private mode, blocked cookies), so the game
// still plays and simply forgets when the page closes.
export function defaultBackend(){
  const host=globalThis.hollowMarchHost;
  if(host?.saves)return fileBackend(host.saves);
  try{
    const probe='hollow-march:probe';
    localStorage.setItem(probe,'1');localStorage.removeItem(probe);
    return localBackend(localStorage);
  }catch{return memoryBackend();}
}

// A synchronous copy of the changes a backend has not confirmed yet. An
// asynchronous backend such as IndexedDB cannot finish a write once a page is
// closing, so the store copies what is pending here when the page hides, and
// the next store on the same journal replays it. The name has no hollow-march
// prefix, so the journal is never mistaken for an old save.
export const journalKey=slotId=>'hm-journal:v1:'+slotId;
export function localJournal(name,ls=globalThis.localStorage){
  return {
    take(){try{const raw=ls?.getItem(name);return raw?new Map(JSON.parse(raw)):null;}catch{return null;}},
    write(entries){try{ls?.setItem(name,JSON.stringify([...entries]));}catch{}},
    clear(){try{ls?.removeItem(name);}catch{}},
  };
}

export async function createSaveStore(backend=defaultBackend(),{flushMs=2000,journal=null}={}){
  const data=await backend.readAll();
  const dirty=new Map();
  const errorFns=new Set();
  let timer=null,flushing=null,inflight=null;

  function schedule(){
    if(timer||flushMs<=0)return;
    timer=setTimeout(()=>{timer=null;store.flush();},flushMs);
  }
  function change(k,v){
    k=String(k);
    if(v==null)data.delete(k);else data.set(k,String(v));
    dirty.set(k,v==null?null:String(v));
    schedule();
  }

  const store={
    backend:backend.name,
    get length(){return data.size;},
    key(i){return [...data.keys()][i]??null;},
    getItem(k){return data.has(String(k))?data.get(String(k)):null;},
    setItem(k,v){change(k,v);},
    removeItem(k){change(k,null);},
    readJSON(k,fallback=null){
      try{const raw=store.getItem(k);return raw==null?fallback:JSON.parse(raw);}catch{return fallback;}
    },
    writeJSON(k,value){store.setItem(k,JSON.stringify(value));},
    get dirty(){return dirty.size>0;},
    // Copies every change the backend has not confirmed into the journal,
    // synchronously. Called when the page hides or closes.
    stash(){
      const pending=new Map(inflight??[]);
      for(const [k,v] of dirty)pending.set(k,v);
      if(pending.size)journal?.write(pending);
    },
    onError(fn){errorFns.add(fn);return()=>errorFns.delete(fn);},
    // Writes every pending change now. A failed batch stays pending, unless a
    // newer change to the same key has arrived since, and is reported.
    async flush(){
      if(timer){clearTimeout(timer);timer=null;}
      if(flushing)await flushing;
      if(!dirty.size)return {ok:true};
      const batch=new Map(dirty);dirty.clear();inflight=batch;
      flushing=(async()=>{
        try{await backend.writeMany(batch);inflight=null;if(!dirty.size)journal?.clear();return {ok:true};}
        catch(error){
          inflight=null;
          for(const [k,v] of batch)if(!dirty.has(k))dirty.set(k,v);
          for(const fn of errorFns)fn(error);
          schedule();
          return {ok:false,error};
        }
      })();
      const result=await flushing;flushing=null;
      return result;
    },
  };
  // A page that closed with changes pending left them in the journal.
  const recovered=journal?.take();
  if(recovered)for(const [k,v] of recovered)change(k,v);
  return store;
}

// The store most pages share: created once per page and flushed when the
// page is hidden or closed, so nothing is lost between flushes.
let shared=null;
export function sharedStore(backend,{journal=null}={}){
  if(!shared){
    shared=createSaveStore(backend,{journal}).then(store=>{
      const flush=()=>{store.stash();store.flush();};
      globalThis.document?.addEventListener('visibilitychange',()=>{if(document.hidden)flush();});
      globalThis.addEventListener?.('pagehide',flush);
      return store;
    });
  }
  return shared;
}
