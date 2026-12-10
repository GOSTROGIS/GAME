import { readFile, writeFile, mkdir, stat } from 'node:fs/promises';
import { resolve } from 'node:path';
import { ORIGINS } from '../../src/data/character.js';
import { CHARACTERS } from '../../src/data/characters.js';
import { EXPANSION_CHARACTERS } from '../../packages/content/src/narrative.data.js';
import { BESTIARY } from '../../packages/content/src/bestiary.data.js';

const root = resolve(import.meta.dirname, '../..');
const art = JSON.parse(await readFile(resolve(root, 'assets/art-index.json'), 'utf8'));
const rows = [];
const keys = new Set();
for (const [group, subjects, images] of [
  ['origins', ORIGINS, art.playableOrigins],
  ['cast', [...CHARACTERS, ...EXPANSION_CHARACTERS], art.namedCharacters],
  ['bestiary', BESTIARY, art.individualBestiaryForms],
]) {
  const byId = new Map(images.map(image => [image.id, image]));
  for (const subject of subjects) {
    const key = group + '/' + subject.id;
    if (keys.has(key)) continue;
    keys.add(key);
    const image = byId.get(subject.id);
    const concept = image?.conceptMaster ?? subject.pipeline?.conceptMaster ?? null;
    const cutout = image?.transparentCutout ?? null;
    for (const path of [concept, cutout].filter(Boolean)) {
      if ((await stat(resolve(root, path))).size < 200) throw Error('Unresolved image ' + path);
    }
    rows.push({ key, name: subject.name ?? subject.label, family: subject.familyId ?? null, concept, cutout });
  }
}
const output = resolve(root, 'assets/3d/actors');
await mkdir(output, {recursive: true});
await writeFile(resolve(output, 'roster.json'), JSON.stringify(rows, null, 2) + '\n');
console.log(rows.length, 'subjects,', rows.filter(row => row.concept).length, 'concepts,', rows.filter(row => row.cutout).length, 'cutouts');
