// The first import of every game page. It loads the save store and installs
// it before any other module reads a save, and starts the shell. Importers
// wait for it: this module awaits at its top level.
import { sharedStore, useStorage } from './storage.mjs';
import { createShell } from './shell.mjs';

export const storage=await sharedStore();
useStorage(storage);
export const shell=createShell({storage});
// Hidden, closed or sent to the background: write everything first.
shell.onSuspend(()=>{storage.flush();});
