// Save slots. One slot holds one built character and everything it owns. The
// game still reads and writes one Storage-shaped store per page: slotBackend()
// gives createSaveStore() the slot's keys, and routedBackend() keeps settings,
// which every slot shares, in a separate backend.
//
// A slot database stores one record per slot:
//   {id, meta:{id,name,body,createdAt,updatedAt,playtimeMs,location,bytes}, entries:{key:value}}
// IndexedDB on the web, files on desktop, a Map in tests.
import { keys, localBackend, memoryBackend, localJournal, journalKey } from './storage.mjs';

const MB = 1024 * 1024;
// The most one slot may hold, as UTF-8 bytes of its entries. A write that
// would pass it is refused, so this is also the largest possible save.
export const slotBudget = 8 * MB;
// Kept free on every platform for settings and the slot index.
export const headroom = 1 * MB;
// Xbox XGameSaveFiles: 256 MB per user per title, 64 MB per file.
export const xboxQuota = 256 * MB;
export const xboxFileLimit = 64 * MB;

// Keys every slot shares. Everything else under hollow-march: belongs to the
// slot being played.
export const settingsKeys = new Set([keys.textSize, keys.whistle, keys.music, 'hollow-march:last-slot:v1']);
const lastSlotKey = 'hollow-march:last-slot:v1';
const ours = k => k.startsWith('hollow-march:');
const bytesOf = entries => new TextEncoder().encode(JSON.stringify(entries)).length;

// How many slots a platform can hold safely. Web and Steam pass their quota
// in bytes; Xbox uses its fixed per-user quota.
export function slotCap({ platform = 'web', quota = null } = {}) {
  if (platform === 'xbox') return Math.floor((xboxQuota - headroom) / slotBudget);
  if (!Number.isFinite(quota) || quota <= 0) return Infinity;
  return Math.max(0, Math.floor((quota * 0.8 - headroom) / slotBudget));
}

// Slot databases. Each has list(), read(id), write(record) and remove(id).
export function memorySlots(seed = []) {
  const data = new Map(seed.map(r => [r.id, structuredClone(r)]));
  return {
    name: 'memory', quota: null, data,
    async list() { return [...data.values()].map(r => structuredClone(r.meta)); },
    async read(id) { return data.has(id) ? structuredClone(data.get(id)) : null; },
    async write(record) { data.set(record.id, structuredClone(record)); },
    async remove(id) { data.delete(id); },
  };
}

export function idbSlots(dbName = 'hollow-march', idb = globalThis.indexedDB) {
  let opened = null;
  const open = () => opened ??= new Promise((resolve, reject) => {
    const request = idb.open(dbName, 1);
    request.onupgradeneeded = () => request.result.createObjectStore('slots', { keyPath: 'id' });
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
  const run = async (mode, act) => {
    const db = await open();
    return new Promise((resolve, reject) => {
      const tx = db.transaction('slots', mode);
      const request = act(tx.objectStore('slots'));
      let result;
      request.onsuccess = () => { result = request.result; };
      tx.oncomplete = () => resolve(result);
      tx.onerror = () => reject(tx.error);
      tx.onabort = () => reject(tx.error ?? Error('Save transaction aborted'));
    });
  };
  return {
    name: 'indexeddb', quota: null,
    async list() { return (await run('readonly', s => s.getAll())).map(r => r.meta); },
    async read(id) { return (await run('readonly', s => s.get(id))) ?? null; },
    async write(record) { await run('readwrite', s => s.put(record)); },
    async remove(id) { await run('readwrite', s => s.delete(id)); },
  };
}

// A desktop shell's preload script provides bridge.list/read/write/remove,
// one file per slot in the save folder that Steam Auto-Cloud syncs.
export function fileSlots(bridge) {
  return {
    name: 'file', quota: bridge.quota ?? null,
    list: () => bridge.list(), read: id => bridge.read(id),
    write: record => bridge.write(record), remove: id => bridge.remove(id),
  };
}

export function defaultSlotsDb() {
  const host = globalThis.hollowMarchHost;
  if (host?.slots) return fileSlots(host.slots);
  if (globalThis.indexedDB) return idbSlots();
  return memorySlots();
}

// The backend createSaveStore() uses for one slot. Each write merges into the
// slot's record, refuses to pass the budget, and brings the summary up to date.
export function slotBackend(db, id, { played = () => 0, now = () => Date.now() } = {}) {
  const backend = {
    name: 'slot:' + db.name, quota: db.quota, location: null,
    // Brings the summary up to date without changing the slot's keys, so
    // playtime and the last place count even when nothing else was saved.
    async touch() {
      const record = await db.read(id);
      if (!record) return;
      const meta = { ...record.meta, updatedAt: now(), playtimeMs: record.meta.playtimeMs + played() };
      if (backend.location) meta.location = backend.location;
      await db.write({ id, meta, entries: record.entries });
    },
    async readAll() {
      const record = await db.read(id);
      if (!record) throw Error('No save slot ' + id);
      return new Map(Object.entries(record.entries));
    },
    async writeMany(batch) {
      const record = await db.read(id);
      if (!record) throw Error('No save slot ' + id);
      const entries = { ...record.entries };
      for (const [k, v] of batch) v == null ? delete entries[k] : entries[k] = v;
      const bytes = bytesOf(entries);
      if (bytes > slotBudget) throw Error('This save is full: ' + bytes + ' bytes is over the ' + slotBudget + ' byte limit');
      const meta = { ...record.meta, updatedAt: now(), bytes, playtimeMs: record.meta.playtimeMs + played() };
      if (backend.location) meta.location = backend.location;
      await db.write({ id, meta, entries });
    },
  };
  return backend;
}

// Settings go to one backend and the slot's keys to the other.
export function routedBackend(settings, slot) {
  const isSetting = k => settingsKeys.has(k);
  return {
    name: slot.name, quota: slot.quota,
    async readAll() {
      const out = new Map();
      for (const [k, v] of await settings.readAll()) if (isSetting(k)) out.set(k, v);
      for (const [k, v] of await slot.readAll()) if (!isSetting(k)) out.set(k, v);
      return out;
    },
    async writeMany(batch) {
      const a = new Map(), b = new Map();
      for (const [k, v] of batch) (isSetting(k) ? a : b).set(k, v);
      if (b.size) await slot.writeMany(b);
      if (a.size) await settings.writeMany(a);
    },
  };
}

// Codex's testing grounds, the old duel page, keeps its own save. It never
// shows in the save list, never counts as the last played and never touches
// a player's character.
export const testingSlotId = 'codex-testing';
const visible = metas => metas.filter(m => !m.testing);

function newId(now) {
  const random = globalThis.crypto?.randomUUID?.() ?? Math.random().toString(36).slice(2);
  return 'slot-' + now.toString(36) + '-' + random.slice(0, 8);
}

// The slot list the title screen and boot use.
export function openSlots({ db = defaultSlotsDb(), settings = defaultSettings(), platform = globalThis.hollowMarchHost?.platform ?? 'web', quota = null, now = () => Date.now() } = {}) {
  const readSettings = async () => settings.readAll();
  const api = {
    db, settings, platform,
    async quota() {
      if (quota != null) return quota;
      if (db.quota != null) return db.quota;
      try { return (await globalThis.navigator?.storage?.estimate?.())?.quota ?? null; } catch { return null; }
    },
    async cap() { return slotCap({ platform, quota: await api.quota() }); },
    async list() { return visible(await db.list()).sort((a, b) => b.updatedAt - a.updatedAt); },
    // A new slot for a character built from a roster body. Refused in plain
    // words when the platform has no room for another.
    async create({ name = null, body, entries = {} }) {
      const existing = visible(await db.list()), cap = await api.cap();
      if (existing.length >= cap) {
        return { ok: false, reason: 'There is room for ' + cap + ' saves on this ' + (platform === 'web' ? 'browser' : 'system') + ', and all of them are in use. Delete a save to start a new character.' };
      }
      const bytes = bytesOf(entries);
      if (bytes > slotBudget) return { ok: false, reason: 'This character is too large to save.' };
      const t = now(), id = newId(t);
      const meta = { id, name, body, createdAt: t, updatedAt: t, playtimeMs: 0, location: 'yard', bytes };
      await db.write({ id, meta, entries });
      try { await globalThis.navigator?.storage?.persist?.(); } catch {}
      return { ok: true, id, meta };
    },
    async remove(id) {
      await db.remove(id);
      localJournal(journalKey(id)).clear();
      if ((await readSettings()).get(lastSlotKey) === id) await settings.writeMany(new Map([[lastSlotKey, null]]));
    },
    async last() {
      const id = (await readSettings()).get(lastSlotKey);
      return id && (await db.read(id)) ? id : null;
    },
    async choose(id) { await settings.writeMany(new Map([[lastSlotKey, id]])); },
    // The testing grounds' own slot, made on first visit from any progress
    // kept before slots existed, so a check can seed it the old way.
    async testing(legacy) {
      if (await db.read(testingSlotId)) return testingSlotId;
      const entries = {};
      if (legacy) for (const [k, v] of await legacy.readAll()) if (ours(k) && !settingsKeys.has(k)) entries[k] = v;
      const t = now();
      const meta = { id: testingSlotId, name: 'Codex testing grounds', body: entries[keys.player] ?? 'bell-warden', testing: true,
        createdAt: t, updatedAt: t, playtimeMs: 0, location: 'testing', bytes: bytesOf(entries) };
      await db.write({ id: testingSlotId, meta, entries });
      return testingSlotId;
    },
    // Before slots existed the game kept one set of keys in localStorage.
    // That progress becomes the first slot, and the old copy stays where it is.
    async adoptLegacy(legacy) {
      if ((await api.list()).length) return null;
      const entries = {};
      for (const [k, v] of await legacy.readAll()) if (ours(k) && !settingsKeys.has(k)) entries[k] = v;
      if (!Object.keys(entries).length) return null;
      const body = entries[keys.player] ?? 'bell-warden';
      const made = await api.create({ body, entries });
      return made.ok ? made.id : null;
    },
    // The slot a page plays when no title screen chose one: the last played,
    // else adopted progress, else a fresh Bell Warden.
    async current(legacy) {
      const last = await api.last();
      if (last) return last;
      const list = await api.list();
      let id = list[0]?.id ?? (legacy ? await api.adoptLegacy(legacy) : null);
      if (!id) {
        const made = await api.create({ body: 'bell-warden' });
        if (!made.ok) throw Error(made.reason);
        id = made.id;
      }
      await api.choose(id);
      return id;
    },
  };
  return api;
}

function defaultSettings() {
  try {
    const probe = 'hollow-march:probe';
    localStorage.setItem(probe, '1'); localStorage.removeItem(probe);
    return localBackend(localStorage);
  } catch { return memoryBackend(); }
}

// Counts play only while the page is on screen. take() returns the time since
// the last call.
export function visibleClock(doc = globalThis.document, now = () => performance.now()) {
  let since = doc && doc.hidden ? null : now(), banked = 0;
  doc?.addEventListener?.('visibilitychange', () => {
    if (doc.hidden) { if (since != null) banked += now() - since; since = null; }
    else since = now();
  });
  return {
    take() {
      let ms = banked; banked = 0;
      if (since != null) { const t = now(); ms += t - since; since = t; }
      return Math.round(ms);
    },
  };
}
