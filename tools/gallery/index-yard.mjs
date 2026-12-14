import {receipts} from './production-receipts.mjs';
import { bundle } from './bundled-fighters.mjs';
// Refresh the clip ledger on promotion, from the exact bytes released by the studio.
import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import catalog from '../../site/model-catalog/catalog.json' with {type:'json'};
import actionReviews from '../../site/model-catalog/action-reviews.json' with {type:'json'};
import reviews from '../../site/march-roster/model-reviews.json' with {type:'json'};
import { marchModelCaption, verifyMarchReviewImages } from './march-model-review.mjs';

const source = process.argv[2];
if (!source) throw Error('Pass the actor-production directory of the production checkout.');
await verifyMarchReviewImages(resolve(import.meta.dirname, '../..'));
const ledger = new URL('../../site/fight/march-clips.json',import.meta.url);
const previous = process.argv.includes('--changed-only') ? JSON.parse(await readFile(ledger,'utf8')) : {};
const checked = await receipts('index-yard',process.argv[3]??source,['bundled-fighters.mjs','march-model-review.mjs']);
const index = {};
for (const key of Object.keys({...reviews,...actionReviews}).sort()) {
  const actor = catalog.actors[key];
  marchModelCaption(key, actor);
  if (!bundle[key] && previous[actor.sha256]?.key===key && checked.has(key,previous[actor.sha256])) {
    index[actor.sha256]=previous[actor.sha256];
    continue;
  }
  const bytes = await readFile(resolve(source, actor.model));
  const hash = createHash('sha256').update(bytes).digest('hex');
  if (hash !== actor.sha256 || bytes.length !== actor.bytes || bytes.readUInt32LE(8) !== bytes.length ||
      bytes.toString('ascii', 0, 4) !== 'glTF') throw Error('Wrong or unresolved GLB for '+key);
  // Vesper has 30 Hz attack samples. The local rigs bypass the 24 Hz stream ledger.
  if (bundle[key]) {
    const local = await readFile(new URL('../../site/fight/assets/'+bundle[key]+'.glb',import.meta.url));
    if (!bytes.equals(local)) throw Error('Bundled fighter differs from the reviewed archive: '+key);
    continue;
  }
  const doc = JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
  const frames = {};
  for (const name of ['Idle','Move','Attack','Hit','Victory','Yield']) {
    const clip = doc.animations?.find(c => c.name === name);
    if (!clip?.channels.length) break;
    const end = Math.max(...clip.channels.map(c => {
      const input = doc.accessors[clip.samplers[c.sampler].input];
      return input.count > 1 && input.min[0] === 0 ? input.max[0] : 0;
    }));
    if (!Number.isFinite(end) || end <= 0 || Math.abs(end*24-Math.round(end*24)) > .001)
      throw Error('Expected an animated clip at 24 fps for '+key+' '+name);
    frames[name] = Math.round(end*24);
  }
  if (!doc.skins?.length || Object.keys(frames).length !== 6) {
    console.log('Waiting for six skinned actions:',key);
    continue;
  }
  index[hash] = {key,frames};
  checked.has(key,index[hash],true);
}
await writeFile(ledger,JSON.stringify(index,null,2)+'\n');
await checked.commit();
console.log(Object.keys(index).length+' reviewed courtyard fighters with six clips');
