// Walks the whole procedural catalogue: every number must give its own id,
// its own look and its own description, the same way twice.
import assert from 'node:assert/strict';
import {
  artifact, artifactId, numberOf, catalogueSize, scramble, visualSpace,
  artifactRanks, artifactRankCap, rarities, dropFor, slots
} from '../../site/fight/catalogue/artifact.mjs';

let passed = 0;
const check = (name, fn) => { fn(); passed++; console.log('ok', name); };

check('the scramble is a bijection on the first million numbers', () => {
  const seen = new Uint8Array(visualSpace);
  for (let n = 0; n < catalogueSize; n++) {
    const x = scramble(n);
    assert.ok(x >= 0 && x < visualSpace);
    assert.equal(seen[x], 0, 'look ' + x + ' reused at ' + n);
    seen[x] = 1;
  }
});

check('every artifact has a unique id, look and description', () => {
  const descriptions = new Set(), looks = new Set();
  const counts = Object.fromEntries(rarities.map(r => [r.id, 0]));
  for (let n = 0; n < catalogueSize; n++) {
    const a = artifact(n);
    const look = [a.look.form, a.look.material, a.look.motif, a.look.wear, a.effect.id].join('|');
    assert.ok(!looks.has(look), 'look repeated at ' + n);
    assert.ok(!descriptions.has(a.description), 'description repeated at ' + n);
    looks.add(look);
    descriptions.add(a.description);
    counts[a.rarity]++;
  }
  assert.equal(descriptions.size, catalogueSize);
  console.log('   rarity spread', JSON.stringify(counts));
  assert.ok(counts.mythic > 4000 && counts.mythic < 12000);
});

check('an artifact is rebuilt the same from its number', () => {
  for (const n of [0, 1, 4242, 999_999]) {
    assert.deepEqual(artifact(n), artifact(n));
    assert.equal(numberOf(artifactId(n)), n);
  }
  assert.throws(() => artifact(catalogueSize));
  assert.throws(() => numberOf('P10000000'));
});

check('equipped artifacts pass the 9,999 cap and stop 9,999 past it', () => {
  const heavy = {perks: [{attribute: 'strength', ranks: 4000}]};
  assert.equal(artifactRanks([heavy, heavy, heavy]).strength, artifactRankCap);
  assert.equal(artifactRanks([heavy]).strength, 4000);
  assert.throws(() => artifactRanks(Array(slots + 1).fill(heavy)));
});

check('a run key drops the same artifact every time', () => {
  assert.equal(dropFor('seed:42|depth:3').id, dropFor('seed:42|depth:3').id);
  const ids = new Set(Array.from({length: 2000}, (_, i) => dropFor('seed:' + i).id));
  assert.ok(ids.size > 1990);
});

check('descriptions read as sentences with no template left in them', () => {
  for (let n = 0; n < 5000; n++) {
    const {description, name} = artifact(n);
    assert.ok(!/[{}]|undefined|NaN/.test(description + name), description);
    assert.ok(/^(A|An) /.test(description));
    assert.ok(!/ A [aeiou]/i.test(' ' + description.slice(0, 3)));
  }
});

console.log(passed + ' checks passed');
console.log('sample', JSON.stringify(artifact(7), null, 1));
