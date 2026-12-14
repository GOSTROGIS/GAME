// Refresh the illustrated register counts after indexing new Yard releases.
import {readFile, writeFile} from 'node:fs/promises';
import {fighters, opponents} from '../../site/fight/encounter.mjs';
import {disciplines} from '../../site/fight/disciplines.mjs';
import reviews from '../../site/model-catalog/action-reviews.json' with {type:'json'};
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
let table = original.replace(/^(?:\| New faction registers .*\n)?\| \*\*Total\*\* \| \*\*\d+\*\* \| \*\*[\d,]+\*\* \|$/m,
  `| New faction registers | ${modeled} | ${views(modeled)} |\n| **Total** | **${total}** | **${views(total)}** |`);
if (!table.includes('| New faction registers |')) throw Error('Missing illustration totals');
const status = `The registers record stories and appearance directions. The [concept ledger](../tools/gallery/register-art.mjs) lists ${illustrated.length-beasts} new members and ${beasts} infernal beasts with paintings. Of those, ${modeled} have four reviewed Blender views, six animations and playable Yard encounters. Each illustrated register entry links to the original painting. Add its fight and model links only after the reviewed export is indexed.`;
const text = await readFile(handoff,'utf8');
let updated = text.replace(/^The registers record stories and appearance directions\..*$/m,status);
if (!updated.includes(status)) throw Error('Missing register checkpoint');
// Count members once, even when the same name appears in a second register.
const members = new Set(rolls.flatMap(h=>h.members.map(m=>m.id)));
const missing = members.size + beastIds.size - illustrated.length;
const available = Object.keys(fighters);
const humanoids = available.filter(id=>disciplines(id).length===3).length;
const released = Object.keys(reviews).length.toLocaleString('en-US');
const number = n => n.toLocaleString('en-US');
if (modeled!==illustrated.length || illustrated.some(id=>!catalog.actors['register/'+id]))
  throw Error('Register illustrations and models must be published together');
if (available.length!==total || Object.keys(opponents).length!==total-1)
  throw Error('Check every illustrated entry in the Yard before refreshing the register totals');
function update(source, pattern, replacement) {
  if (!pattern.test(source)) throw Error('Missing coverage statement: '+pattern.source);
  return source.replace(pattern,replacement);
}
table = update(table,/has [\d,]+ opponents/,'has '+number(total-1)+' opponents');
table = update(table,/(?:Four hundred and ninety-one further fighters|Another [\d,]+ fighters) come from the/,
  'Another '+released+' fighters come from the');
updated = update(updated,/(?:Four hundred and ninety-one more|Another [\d,]+) catalog actors have their own/,
  'Another '+released+' catalog actors have their own');
updated = update(updated,/The Yard now has .*? illustrated actors are playable,/,
  'The Yard now has '+number(total)+' of '+number(total+missing)+' actors playable. That includes '+
  number(humanoids)+' humanoids with three disciplines and '+number(total-humanoids)+
  ' creatures with one or two. All '+number(total)+' illustrated actors are playable,');
updated = update(updated,/The remaining [\d,]+ actors need portraits and sculpts\./,
  'The remaining '+number(missing)+' actors need portraits and sculpts.');
if(process.argv.includes('--check')){
  if(table!==original || updated!==text) throw Error('Refresh coverage with node tools/gallery/sync-art.mjs');
}else{
  await writeFile(roster,table);
  await writeFile(handoff,updated);
}
