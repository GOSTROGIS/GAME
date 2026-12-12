// Refresh the illustrated register counts after indexing new Yard releases.
import {readFile, writeFile} from 'node:fs/promises';
import {registerArt} from './register-art.mjs';
import catalog from '../../site/model-catalog/catalog.json' with {type:'json'};
import rolls from '../../packages/content/src/faction-registers.json' with {type:'json'};

const beastIds = new Set(rolls.flatMap(h=>h.members.flatMap(m=>m.beast?[m.beast.id]:[])));
const illustrated = [...registerArt.keys()];
const beasts = illustrated.filter(id=>beastIds.has(id)).length;
const modeled = Object.keys(catalog.actors).filter(key=>key.startsWith('register/')).length;
const total = Object.keys(catalog.actors).length;
const views = n => (n*4).toLocaleString('en-US');
const roster = new URL('../../assets/ART_ROSTER.md',import.meta.url);
const handoff = new URL('../../docs/ASTRA-HANDOFF.md',import.meta.url);
const original = await readFile(roster,'utf8');
const table = original.replace(/^(?:\| New faction registers .*\n)?\| \*\*Total\*\* \| \*\*\d+\*\* \| \*\*[\d,]+\*\* \|$/m,
  `| New faction registers | ${modeled} | ${views(modeled)} |\n| **Total** | **${total}** | **${views(total)}** |`);
if (!table.includes('| New faction registers |')) throw Error('Missing illustration totals');
const status = `The registers record stories and appearance directions. The [concept ledger](../tools/gallery/register-art.mjs) lists ${illustrated.length-beasts} new members and ${beasts} infernal beasts with paintings. Of those, ${modeled} have four reviewed Blender views, six animations and playable Yard encounters. Each illustrated register entry links to the original painting. Add its fight and model links only after the reviewed export is indexed.`;
const text = await readFile(handoff,'utf8');
const updated = text.replace(/^The registers record stories and appearance directions\..*$/m,status);
if (!updated.includes(status)) throw Error('Missing register checkpoint');
if(process.argv.includes('--check')){
  if(table!==original || updated!==text) throw Error('Refresh coverage with node tools/gallery/sync-art.mjs');
}else{
  await writeFile(roster,table);
  await writeFile(handoff,updated);
}
