// Run from the GAME root. See docs/ASTRA-HANDOFF.md.
import { readFileSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
const load = (file) => import(resolve(file));
const json = (file) => JSON.parse(readFileSync(file, 'utf8'));
const fileOK = (file) => file && statSync(file, { throwIfNoEntry: false })?.size > 200;
const { actors } = json('site/model-catalog/catalog.json');
const { registerArt, registerSource } = await load('tools/gallery/register-art.mjs');
const houses = json('packages/content/src/faction-registers.json');
const { fighters, opponents } = await load('site/fight/encounter.mjs');
const { marchOpponents } = await load('site/fight/march-opponents.mjs');
const ledger = json('site/fight/march-clips.json');
const reviews = {
  ...json('site/model-catalog/action-reviews.json'),
  ...json('site/march-roster/model-reviews.json'),
};
const legacy = new Map(),
  members = new Map(),
  beasts = new Map();
const { playableOrigins, namedCharacters, individualBestiaryForms } = json('assets/art-index.json');
const { CHARACTERS } = await load('src/data/characters.js');
const { EXPANSION_CHARACTERS } = await load('packages/content/src/narrative.data.js');
const { wardCast } = await load('tools/gallery/infirmary.mjs');
const { processionCast, saintBeasts } = await load('tools/gallery/procession.mjs');
const { marchArt, marchEnemies, marchCast } = await load('tools/gallery/march-roster.mjs');
for (const a of playableOrigins) legacy.set('origins/' + a.id, a.conceptMaster);
for (const a of [...EXPANSION_CHARACTERS, ...CHARACTERS, ...wardCast, ...processionCast, ...marchCast]) {
  const k = 'cast/' + a.id;
  legacy.set(
    k,
    actors[k]?.candidatePortrait
      ? 'site/model-catalog/portraits/cast-' + a.id + '.webp'
      : a.march
        ? marchArt(a.id)
        : a.emblem
          ? 'site/infirmary/procession/' + a.id + '.webp'
          : a.trustedId
            ? 'site/infirmary/' + a.id + '.webp'
            : namedCharacters.find((c) => c.id === a.id)?.conceptMaster || a.pipeline?.conceptMaster,
  );
}
for (const a of individualBestiaryForms) legacy.set('bestiary/' + a.id, a.conceptMaster);
for (const f of json('packages/content/src/frontier-bestiary.json'))
  for (const a of f.forms)
    legacy.set(
      'bestiary/' + a.id,
      'assets/bestiary/forms/' + f.id + '/' + a.id.replaceAll('_', '-') + '-v1.png',
    );
for (const a of saintBeasts) legacy.set('bestiary/' + a.id, 'site/infirmary/procession/' + a.id + '.webp');
for (const a of marchEnemies) legacy.set('bestiary/' + a.id, marchArt(a.id));
for (const h of houses)
  for (const m of h.members)
    for (const a of [m, m.beast].filter(Boolean))
      (a === m ? members : beasts).set(
        'register/' + a.id,
        registerArt.get(a.id)?.house === h.id ? registerSource(a.id, h.id) : null,
      );
const all = new Map([...legacy, ...members, ...beasts]);
const actions = ['Idle', 'Move', 'Attack', 'Hit', 'Victory', 'Yield'];
function checkGLB(b) {
  if (!b || b.toString('ascii', 0, 4) !== 'glTF') return false;
  const { animations = [] } = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)));
  return actions.every((name) => animations.some((a) => a.name === name && a.channels.length));
}
const bundle = {
  'cast/vesper_cant': 'vesper-cant',
  'bestiary/knucklelatch': 'knucklelatch',
  'origins/bell_warden': 'bell-warden',
};
const unchecked = [],
  pending = [];
let verifiedDrafts = 0;
function audit(k) {
  const m = actors[k],
    id = bundle[k] || k.split('/')[1],
    c = ledger[m?.sha256];
  const indexed = !!m && c?.key === k && actions.every((name) => c.frames[name] > 0);
  const streamed = indexed && marchOpponents[id]?.key === k && marchOpponents[id]?.sha256 === m.sha256;
  const local = bundle[k] && checkGLB(readFileSync('site/fight/assets/' + bundle[k] + '.glb'));
  const yard = !!fighters[id] && !!(streamed || local);
  const portrait = !!fileOK(all.get(k));
  if (portrait && !yard) pending.push(k);
  if (m && !yard) {
    const file = resolve(process.env.PRODUCTION || '../GAME-production/actor-production', m.model);
    if (statSync(file, { throwIfNoEntry: false })?.size === m.bytes) {
      const bytes = readFileSync(file);
      if (createHash('sha256').update(bytes).digest('hex') === m.sha256) {
        verifiedDrafts++;
        if (checkGLB(bytes)) unchecked.push(k);
      }
    }
  }
  return {
    portrait,
    model: !!m,
    sheet: !!fileOK('site/model-catalog/views/' + k.replace('/', '-') + '.webp'),
    review: !!m && reviews[k]?.sha256 === m.sha256,
    indexed,
    yard,
    missingPortrait: !portrait,
    missingModel: !m,
    missingYard: !yard,
  };
}
const result = new Map([...all.keys()].map((k) => [k, audit(k)]));
// Compare the original sculpt reviews to the current catalog independently
// of fight eligibility. A playable bundle may still have an open finding.
const findings = new Map();
for (const name of ['NON-MARCH-CAST-AUDIT', 'BEAST-AUDIT-A', 'BEAST-AUDIT-B']) {
  const baseline = readFileSync('docs/' + name + '.md', 'utf8').split('## Reviewed replacements')[0];
  for (const [index, line] of baseline.split('\n').entries()) {
    const match = line.match(/^\| `([\w/]+)` \| (P[0-3]|OK) \|/);
    if (!match) continue;
    const [, id, grade] = match;
    const key = id.includes('/') ? id : 'bestiary/' + id;
    const original = line.match(/`([a-f0-9]{8,12})`/)?.[1];
    if (!original || !actors[key] || findings.has(key)) throw Error('Check sculpt finding for ' + key);
    const changed = !actors[key].sha256.startsWith(original);
    const { yard, review, sheet } = result.get(key);
    const status = ['OK', 'P3'].includes(grade)
      ? 'Retain'
      : changed && yard && review && sheet
        ? 'Reviewed replacement'
        : 'Open';
    findings.set(key, {
      grade,
      status,
      source: 'https://github.com/GOSTROGIS/GAME/blob/main/docs/' + name + '.md#L' + (index + 1),
    });
  }
}
if (findings.size !== 396) throw Error('Check original sculpt audit coverage');
const olderCatalog = new Map([...legacy].filter(([k]) => actors[k]));
const nonCatalogProfiles = new Map([...legacy].filter(([k]) => !actors[k]));
const summary = {};
for (const [name, group] of Object.entries({ olderCatalog, nonCatalogProfiles, members, beasts, all })) {
  const row = (summary[name] = { total: group.size });
  for (const k of group.keys())
    for (const [field, n] of Object.entries(result.get(k))) row[field] = (row[field] || 0) + Number(n);
}
if (!process.argv.includes('--csv')) {
  console.log(
    execFileSync('git', ['rev-parse', '--short', 'HEAD'], { encoding: 'utf8' }).trim(),
    'working tree',
  );
  console.table(summary);
  console.log({
    openSculptReviews: Object.fromEntries(
      ['P0', 'P1', 'P2'].map((grade) => [
        grade,
        [...findings.values()].filter((f) => f.grade === grade && f.status === 'Open').length,
      ]),
    ),
    playableWithOpenReviews: [...findings.keys()].filter(
      (k) => result.get(k).yard && findings.get(k).status === 'Open',
    ),
    fighters: Object.keys(fighters).length,
    opponents: Object.keys(opponents).length,
    extraCatalogKeys: Object.keys(actors).filter((k) => !all.has(k)),
    verifiedDrafts,
    verifiedSixClipsOutsideYard: unchecked,
    paintedRegisterOutsideYard: pending.filter((k) => k.startsWith('register/')),
    legacyPortraitExceptions: [...legacy.keys()].filter((k) => !result.get(k).portrait),
  });
}
const { disciplines } = await load('site/fight/disciplines.mjs');
const { armourOptions } = await load('site/fight/armour.mjs');
const csv = process.argv.includes('--csv');
const lines = [
  'Actor,Portrait,Catalog model,Four views,Yard,Combat skills in Yard,Armour choices including original,Next stage,Original grade,Sculpt review,Original review link',
];
const counts = {};
for (const [k, row] of result) {
  const id = bundle[k] || k.split('/')[1];
  const finding = findings.get(k);
  const skills = row.yard ? disciplines(id).join(' / ') : '';
  if (skills) counts[skills] = (counts[skills] || 0) + 1;
  lines.push(
    [
      k,
      ...[row.portrait, row.model, row.sheet, row.yard].map((x) => (x ? 'Yes' : 'No')),
      skills,
      row.yard ? armourOptions(id).length : '',
      !row.portrait
        ? 'Concept'
        : !row.model
          ? 'Sculpt'
          : !row.yard
            ? 'Sculpt review and animation'
            : finding?.status === 'Open'
              ? 'Playable with open sculpt review'
              : 'Playable',
      finding?.grade || '',
      finding?.status || '',
      finding?.source || '',
    ].join(','),
  );
}
if (!csv) console.log(counts);
else process.stdout.write(lines.join('\n') + '\n');
