// Handmade artifacts: authored, never rolled. They share the procedural
// artifacts' shape, so the reliquary, the stall, the renderer and the stats
// treat both the same. Ids run H00001 upward.
import {forms, materials, motifs, wear} from './parts.mjs';
import {effects, rarities, relic, attributes, targets, procedureNumberOfParts, handmadePrefix} from './artifact.mjs';
import list from './handmade-list.mjs';
import {createRng} from './rng.mjs';

export const handmadeId = /^H\d{5}$/;
const bands = Object.fromEntries([...rarities, relic].map(r => [r.id, r]));
const find = (kit, id) => kit.find(x => x.id === id);

// Every problem with one entry, given the entries checked before it. An empty
// list means the entry can ship.
export function checkHandmade(entry, before = []) {
  const problems = [];
  const say = text => problems.push((entry?.id ?? '?') + ': ' + text);
  if (!entry || typeof entry !== 'object') return ['an entry is not an object'];
  const {id, name, description, rarity, perks, effect, look, model} = entry;
  if (typeof id !== 'string' || !handmadeId.test(id)) say('the id is not ' + handmadePrefix + ' and five digits');
  if (typeof name !== 'string' || !name.trim()) say('it has no name');
  if (typeof description !== 'string' || description.trim().length < 20) say('the description is missing or too short');
  for (const other of before) {
    if (other.id === id) say('the id is used by another handmade artifact');
    if (other.name === name) say('the name is used by ' + other.id);
    if (other.description === description) say('the description is used by ' + other.id);
  }
  const band = bands[rarity];
  if (!band) say('the rarity ' + rarity + ' is not one of ' + Object.keys(bands).join(', '));
  if (!Array.isArray(perks)) say('it has no perks');
  else {
    if (band && perks.length !== band.perks) say(band.name + ' artifacts have ' + band.perks + ' perks, this has ' + perks.length);
    const seen = new Set();
    for (const p of perks) {
      if (!attributes.includes(p?.attribute)) say('a perk names an unknown attribute ' + p?.attribute);
      else if (seen.has(p.attribute)) say('two perks raise ' + p.attribute);
      seen.add(p?.attribute);
      if (band && !(Number.isInteger(p?.ranks) && p.ranks >= band.ranks[0] && p.ranks <= band.ranks[1]))
        say('a ' + band.name + ' perk gives ' + band.ranks[0] + ' to ' + band.ranks[1] + ' ranks, not ' + p?.ranks);
    }
  }
  const fx = find(effects, effect?.id);
  if (!fx) say('the effect ' + effect?.id + ' is not in the kit');
  else if (fx.kind === 'none' ? effect.target !== 'self' : !targets.includes(effect.target)) say('the effect reaches ' + effect?.target + ', which it cannot');
  const parts = {form: find(forms, look?.form), material: find(materials, look?.material), motif: find(motifs, look?.motif), wear: find(wear, look?.wear)};
  for (const [k, v] of Object.entries(parts)) if (!v) say('the ' + k + ' ' + look?.[k] + ' is not in the parts kit');
  if (model !== undefined && !(typeof model?.url === 'string' && /^[0-9a-f]{64}$/.test(model?.sha256 ?? '')))
    say('a model needs a url and the sha256 of its file');
  // A kit-built look must be its own. An authored model is its own look.
  if (!model && fx && Object.values(parts).every(Boolean)) {
    const taken = procedureNumberOfParts({...look, effect: fx.id});
    if (taken !== null) say('procedural artifact P' + String(taken).padStart(7, '0') + ' already wears these parts');
    const twin = before.find(o => !o.model && ['form', 'material', 'motif', 'wear'].every(k => o.look?.[k] === look[k]) && o.effect?.id === fx.id);
    if (twin) say(twin.id + ' already wears these parts');
  }
  return problems;
}

export function checkHandmadeList(entries) {
  const problems = [];
  entries.forEach((e, i) => problems.push(...checkHandmade(e, entries.slice(0, i))));
  return problems;
}

// One entry as an artifact, in the same shape as a procedural one.
export function fromEntry(entry) {
  const form = find(forms, entry.look.form), material = find(materials, entry.look.material);
  const fx = find(effects, entry.effect.id);
  return {
    id: entry.id, number: null, handmade: true, name: entry.name, description: entry.description,
    rarity: entry.rarity, perks: entry.perks.map(p => ({...p})),
    effect: {id: fx.id, kind: fx.kind, target: entry.effect.target},
    look: {
      form: form.id, body: form.body, size: form.size, fittings: form.fittings,
      material: material.id, colour: material.colour, rough: material.rough, metal: material.metal,
      glow: material.glow, motif: entry.look.motif, wear: entry.look.wear,
      grime: find(wear, entry.look.wear).grime, chips: find(wear, entry.look.wear).chips,
      ...(entry.model ? {model: {...entry.model}} : {})
    },
    lore: {...(entry.lore ?? {})}
  };
}

const problems = checkHandmadeList(list);
if (problems.length) throw Error('The handmade list has problems:\n' + problems.join('\n'));
const byId = new Map(list.map(e => [e.id, e]));
export const handmadeCount = list.length;
export const handmadeIds = Object.freeze(list.map(e => e.id));

export function handmadeArtifact(id) {
  const entry = byId.get(id);
  if (!entry) throw RangeError('Not a handmade artifact id: ' + id);
  return fromEntry(entry);
}

// How handmade artifacts are found. Each belongs to a region and is found on
// that region's floors: one finished floor in twenty gives one, and the last
// floor of a story route always does while the region still holds one the
// character lacks. Rarer ones turn up less often. A character never finds
// the same handmade artifact twice.
export const handmadeShare = 1 / 20;
const findWeight = {common: 40, uncommon: 26, rare: 16, epic: 9, mythic: 6, relic: 3};

export function handmadeFor(region) {
  return list.filter(e => e.lore?.region === region).map(e => e.id);
}

export function handmadeDrop(runKey, region, owned = [], {guaranteed = false} = {}) {
  const rng = createRng('handmade:' + runKey);
  if (!guaranteed && rng.next() >= handmadeShare) return null;
  const have = new Set(owned);
  const left = list.filter(e => e.lore?.region === region && !have.has(e.id));
  if (!left.length) return null;
  const total = left.reduce((n, e) => n + findWeight[e.rarity], 0);
  let roll = rng.next() * total;
  for (const e of left) if ((roll -= findWeight[e.rarity]) < 0) return fromEntry(e);
  return fromEntry(left[left.length - 1]);
}
