// The first import of every game page. It opens the save slot being played,
// installs its store before any other module reads a save, and starts the
// shell. Importers wait for it: this module awaits at its top level.
//
// The slot is the one named by ?slot= in the address, else the last played,
// else progress saved before slots existed, else a new Bell Warden. The
// testing grounds always use their own slot.
import { sharedStore, useStorage, localJournal, journalKey, keys } from './storage.mjs';
import { fighters } from '../encounter.mjs';
import { openSlots, slotBackend, routedBackend, visibleClock } from './slots.mjs';
import { createShell } from './shell.mjs';

export const slots=openSlots();
// Codex's testing grounds, the old duel page, marks itself with a meta tag and
// plays only its own save, never a player's.
export const testing=Boolean(globalThis.document?.querySelector?.('meta[name="hollow-march-testing"]'));
const asked=new URLSearchParams(globalThis.location?.search??'').get('slot');
export const slotId=testing?await slots.testing(slots.settings)
  :asked&&await slots.db.read(asked)?asked:await slots.current(slots.settings);
if(!testing&&asked===slotId)await slots.choose(slotId);
const clock=visibleClock();
const slot=slotBackend(slots.db,slotId,{played:()=>clock.take()});
// Where the character was last: the page under fight/, or the yard itself.
slot.location=(globalThis.location?.pathname.match(/\/fight\/([a-z]+)\//)?.[1])??'yard';
export const storage=await sharedStore(routedBackend(slots.settings,slot),{journal:localJournal(journalKey(slotId))});
useStorage(storage);
// The character this save was made with. Every game page plays it. The body
// chosen on the title screen is the truth, then the save's player entry from
// before slots, then the Bell Warden.
const record=await slots.db.read(slotId);
export const character=[record?.meta?.body,storage.getItem(keys.player)].find(id=>id&&Object.hasOwn(fighters,id))??'bell-warden';
export const shell=createShell({storage});
// Hidden, closed or sent to the background: write everything first. The
// summary is brought up to date on arrival, every minute and on leaving.
const touch=()=>slot.touch().catch(()=>{});
shell.onSuspend(()=>{storage.stash();storage.flush();touch();});
touch();
setInterval(()=>{if(!shell.suspended)touch();},60000);
