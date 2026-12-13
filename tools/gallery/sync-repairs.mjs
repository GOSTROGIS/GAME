// Keep the original findings intact. Only count a changed export with matching
// review evidence and a full playable action set as a replacement.
import {access, readFile, writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import catalog from '../../site/model-catalog/catalog.json' with {type:'json'};
import reviews from '../../site/model-catalog/action-reviews.json' with {type:'json'};
import clips from '../../site/fight/march-clips.json' with {type:'json'};

const audits = ['BEAST-AUDIT-A','BEAST-AUDIT-B','NON-MARCH-CAST-AUDIT'];
const seen = new Set();
const updates = [];
for (const audit of audits) {
  const path = new URL('../../docs/'+audit+'.md',import.meta.url);
  const text = await readFile(path,'utf8');
  const marker = '## Reviewed replacements';
  const baseline = text.split(marker)[0].trimEnd();
  const changes = [];
  let flagged = 0;
  for (const row of baseline.split('\n')) {
    const match = row.match(/^\| `([\w/]+)` \| (P[0-3]|OK) \|/);
    if (!match) continue;
    const [,id,grade] = match;
    const key = id.includes('/') ? id : 'bestiary/'+id;
    if (!catalog.actors[key] || seen.has(key)) throw Error('Check audit entry '+key);
    seen.add(key);
    if (grade==='P3' || grade==='OK') continue;
    flagged++;
    const old = row.match(/`([a-f0-9]{8,12})`/)?.[1];
    if (!old || old===id) throw Error('Missing original hash for '+key);
    const {sha256} = catalog.actors[key];
    if (sha256.startsWith(old)) continue;
    const review = reviews[key];
    let clip = clips[sha256];
    // The local starter has its own seven-action file outside the opponent ledger.
    if (key==='origins/bell_warden') {
      const glb = await readFile(new URL('../../site/fight/assets/bell-warden.glb',import.meta.url));
      if (createHash('sha256').update(glb).digest('hex')!==sha256) throw Error('Stale Bell Warden');
      const {animations} = JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)));
      clip = {key,frames:Object.fromEntries(animations.map(a=>[a.name,a.channels.length]))};
      if (!clip.frames.Dodge) throw Error('Missing Dodge');
    }
    if (review?.sha256!==sha256 || clip?.key!==key ||
        !['Idle','Move','Attack','Hit','Victory','Yield'].every(n=>clip.frames[n]>0))
      throw Error('Missing replacement evidence for '+key);
    const slug = key.split('/')[1].replaceAll('_','-');
    const motion = slug==='bell-warden' ? 'BELL-WARDEN.md' : 'animation/'+slug+'.gif';
    const views = '../site/model-catalog/views/'+key.replace('/','-')+'.webp';
    for (const link of [motion,views]) await access(new URL(link,path));
    changes.push(`| [${id}](${views}) | ${grade} | [\`${sha256.slice(0,10)}\`](${motion}) | ${review.silhouette} ${review.rear} |`);
  }
  const section = [
    marker, '',
    `Original findings ${flagged} · Reviewed replacements ${changes.length} · Still open ${flagged-changes.length}. Select a name for the current views or a hash for motion evidence.`, '',
    '| Model | Original priority | Replacement | Review notes |',
    '| --- | --- | --- | --- |', ...changes, '',
  ].join('\n');
  const next = baseline+'\n\n'+section;
  if (text!==next) updates.push([path,next]);
}
if (seen.size!==396) throw Error('Expected 396 original catalog entries');
if (process.argv.includes('--check') && updates.length) throw Error('Run node tools/gallery/sync-repairs.mjs');
for (const [path,text] of updates) await writeFile(path,text);
