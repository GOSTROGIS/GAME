// Seeds a fresh browser context for the yard checks. A new save owns only
// each fighter's starting outfit, and the rest is found in dungeons. Checks
// that preview every outfit seed a save that already owns all of it. A fresh
// context has no save slots, so the game adopts these keys on first boot.
import {emptySave,saveKey} from '../../site/fight/save.mjs';
import {gearItems} from '../../site/fight/sim/items.mjs';

export async function ownAllGear(page,fighterIds=['bell-warden']){
  const save={...emptySave(),owned:[...new Set(fighterIds.flatMap(id=>gearItems(id).map(i=>i.id)))].sort()};
  await page.addInitScript(([key,value])=>{
    if(!localStorage.getItem(key))localStorage.setItem(key,value);
  },[saveKey,JSON.stringify(save)]);
  return save.owned;
}
