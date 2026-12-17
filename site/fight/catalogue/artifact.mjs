// Artifacts are numbered, not stored. Artifact n of the procedural catalogue is
// rebuilt from n alone, the same on every machine, so a save holds only the
// numbers it owns and a million artifacts cost no disk.
//
// Uniqueness is by construction: n is scrambled by a bijection over the space
// of visual combinations, then decoded into one form, material, motif, wear
// and effect. Two different numbers can never share a look, and because the
// description names those same parts, never share a description either.
import {createRng} from './rng.mjs';
import {forms, materials, motifs, wear, regions, makers, deeds} from './parts.mjs';

export const catalogueSize = 1_000_000;
export const procedurePrefix = 'P';
export const handmadePrefix = 'H';

// What an equipped artifact may do to its wearer, partners or party.
export const targets = Object.freeze(['self', 'partners', 'party']);
export const effects = Object.freeze([
  {id: 'glow', kind: 'glow', words: 'gives off a low glow'},
  {id: 'embers', kind: 'particles', words: 'sheds embers'},
  {id: 'motes', kind: 'particles', words: 'trails slow motes of light'},
  {id: 'ash', kind: 'particles', words: 'drifts ash when still'},
  {id: 'frost', kind: 'particles', words: 'breathes a thin frost'},
  {id: 'sparks', kind: 'particles', words: 'spits sparks when struck'},
  {id: 'moths', kind: 'particles', words: 'draws pale moths'},
  {id: 'smoke', kind: 'particles', words: 'leaks a thread of smoke'},
  {id: 'shadow', kind: 'shadow', words: 'casts a shadow longer than it should'},
  {id: 'halo', kind: 'glow', words: 'rings its bearer in a faint halo'},
  {id: 'echo', kind: 'shadow', words: 'leaves an after-image of its bearer'},
  {id: 'still', kind: 'none', words: 'does nothing anyone can see'}
]);

export const rarities = Object.freeze([
  {id: 'common', name: 'Common', weight: 600, ranks: [1, 6], perks: 1},
  {id: 'uncommon', name: 'Uncommon', weight: 260, ranks: [6, 30], perks: 1},
  {id: 'rare', name: 'Rare', weight: 100, ranks: [30, 150], perks: 2},
  {id: 'epic', name: 'Epic', weight: 32, ranks: [150, 600], perks: 2},
  {id: 'mythic', name: 'Mythic', weight: 8, ranks: [600, 2400], perks: 3}
]);
// Handmade artifacts are authored, never rolled: they sit above Mythic.
export const relic = Object.freeze({id: 'relic', name: 'Relic', ranks: [1200, 4800], perks: 3});

export const attributes = Object.freeze(['vigor', 'endurance', 'strength', 'dexterity', 'resolve', 'focus']);
// The six ranks an artifact may add, all equipped artifacts together. Ranks
// from artifacts are the only ranks that pass the 9,999 cap, and they stop
// at 9,999 more, so a fully kitted bearer meets the deepest foes (19,998).
export const artifactRankCap = 9999;
export const slots = 3;

const axes = [forms.length, materials.length, motifs.length, wear.length, effects.length];
export const visualSpace = axes.reduce((a, b) => a * b, 1);
if (visualSpace < catalogueSize) throw Error('The parts kit cannot give ' + catalogueSize + ' distinct looks');

// A balanced Feistel network over the next power of four, walked until it
// lands inside the visual space: a bijection on [0, visualSpace).
const halfBits = Math.ceil(Math.log2(visualSpace) / 2);
const halfMask = (1 << halfBits) - 1;
const keys = [0x9e3779b1, 0x85ebca77, 0xc2b2ae3d, 0x27d4eb2f, 0x165667b1, 0xd3a2646c];
function round(x, key) {
  let h = Math.imul(x ^ key, 0x5bd1e995);
  h ^= h >>> 15;
  h = Math.imul(h, 0x27d4eb2d);
  return (h ^ (h >>> 13)) & halfMask;
}
function feistel(x) {
  let left = x >>> halfBits, right = x & halfMask;
  for (const key of keys) [left, right] = [right, left ^ round(right, key)];
  return left * (halfMask + 1) + right;
}
export function scramble(n) {
  let x = n;
  do x = feistel(x); while (x >= visualSpace);
  return x;
}

function feistelInverse(x) {
  let left = x >>> halfBits, right = x & halfMask;
  for (const key of [...keys].reverse()) [left, right] = [right ^ round(left, key), left];
  return left * (halfMask + 1) + right;
}
// The inverse of scramble: the number whose look is x, inside or outside the
// procedural catalogue.
export function unscramble(x) {
  if (!Number.isInteger(x) || x < 0 || x >= visualSpace) throw RangeError('No look ' + x);
  do x = feistelInverse(x); while (x >= visualSpace);
  return x;
}

function encode(parts) {
  let x = 0;
  for (let i = axes.length - 1; i >= 0; i--) x = x * axes[i] + parts[i];
  return x;
}

// The procedural artifact that already wears this combination of parts, or
// null when no procedural artifact does. A handmade artifact built from the
// parts kit must not share a look with any of the million.
export function procedureNumberOfParts({form, material, motif, wear: worn, effect}) {
  const parts = [forms.findIndex(f => f.id === form), materials.findIndex(m => m.id === material),
    motifs.findIndex(t => t.id === motif), wear.findIndex(w => w.id === worn), effects.findIndex(e => e.id === effect)];
  if (parts.includes(-1)) throw RangeError('Unknown part in ' + JSON.stringify({form, material, motif, wear: worn, effect}));
  const n = unscramble(encode(parts));
  return n < catalogueSize ? n : null;
}

function decode(x) {
  const out = [];
  for (const size of axes) {
    out.push(x % size);
    x = Math.floor(x / size);
  }
  return out;
}

export function artifactId(n) {
  if (!Number.isInteger(n) || n < 0 || n >= catalogueSize) throw RangeError('No artifact number ' + n);
  return procedurePrefix + String(n).padStart(7, '0');
}

export function numberOf(id) {
  const match = /^P(\d{7})$/.exec(id);
  const n = match ? Number(match[1]) : NaN;
  if (!(n < catalogueSize)) throw RangeError('Not a procedural artifact id: ' + id);
  return n;
}

function pickRarity(rng) {
  const total = rarities.reduce((sum, r) => sum + r.weight, 0);
  let roll = rng.next() * total;
  for (const rarity of rarities) if ((roll -= rarity.weight) < 0) return rarity;
  return rarities[0];
}

// A rank roll leans to the low end of its band, so the top of each band is rare.
function rollRanks(rng, [low, high]) {
  return Math.round(low + (high - low) * rng.next() ** 2.2);
}

const capital = s => s[0].toUpperCase() + s.slice(1);
const small = new Set(['of', 'the', 'a', 'an']);
const title = s => s.split(' ').map((word, i) => i && small.has(word) ? word : capital(word)).join(' ');
const article = s => (/^[aeiou]/i.test(s) ? 'An ' : 'A ') + s;

export function artifact(n) {
  const id = artifactId(n);
  const [f, m, t, w, e] = decode(scramble(n));
  const form = forms[f], material = materials[m], motif = motifs[t], worn = wear[w], effect = effects[e];
  const rng = createRng('artifact:' + id);
  const rarity = pickRarity(rng);
  const maker = rng.pick(makers), region = rng.pick(regions), deed = rng.pick(deeds).replace('{region}', region);
  const perks = [];
  const used = new Set();
  for (let i = 0; i < rarity.perks; i++) {
    let attribute;
    do attribute = rng.pick(attributes); while (used.has(attribute));
    used.add(attribute);
    perks.push({attribute, ranks: rollRanks(rng, rarity.ranks)});
  }
  const target = effect.kind === 'none' ? 'self' : rng.pick(targets);
  const reach = {self: 'its bearer', partners: 'the bearer\u2019s partners', party: 'the whole party'}[target];
  const makerName = maker.replace(/^an? /, '');
  const name = title(makerName) + '\u2019s ' + title(material.name + ' ' + form.noun);
  const description = [
    article(worn.word + ' ' + form.noun) + ' of ' + material.name + ', ' + motif.clause + '.',
    'Made by ' + maker + ' of ' + region + '.',
    deed,
    effect.kind === 'none' ? 'It ' + effect.words + '.' : 'It ' + effect.words + ' around ' + reach + '.'
  ].join(' ');
  return {
    id, number: n, name, description, rarity: rarity.id,
    perks, effect: {id: effect.id, kind: effect.kind, target},
    look: {
      form: form.id, body: form.body, size: form.size, fittings: form.fittings,
      material: material.id, colour: material.colour, rough: material.rough, metal: material.metal,
      glow: material.glow, motif: motif.id, wear: worn.id, grime: worn.grime, chips: worn.chips
    },
    lore: {maker, region}
  };
}

// The ranks a set of equipped artifacts adds to one bearer, past the cap,
// stopping each attribute at artifactRankCap. Partner and party perks also
// reach the bearer when the artifact is the bearer's own.
export function artifactRanks(equipped) {
  if (equipped.length > slots) throw RangeError('At most ' + slots + ' artifacts can be equipped');
  const total = Object.fromEntries(attributes.map(a => [a, 0]));
  for (const item of equipped) for (const {attribute, ranks} of item.perks) total[attribute] += ranks;
  for (const a of attributes) total[a] = Math.min(artifactRankCap, total[a]);
  return total;
}

// The artifact a finished dungeon run drops: the run's seed and depth choose
// it, so a replayed seed gives the same artifact and two runs rarely share one.
export function dropFor(runKey) {
  const rng = createRng('drop:' + runKey);
  return artifact(rng.int(catalogueSize));
}

// The shop's stock for one day: the same artifacts for every player, chosen
// by the date alone, so a buyer always sees exactly what they would get.
export function dailyStock(day, count = 12) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(day)) throw RangeError('A day is written YYYY-MM-DD');
  const rng = createRng('stock:' + day);
  const picked = new Set();
  while (picked.size < count) picked.add(rng.int(catalogueSize));
  return [...picked].map(artifact);
}
