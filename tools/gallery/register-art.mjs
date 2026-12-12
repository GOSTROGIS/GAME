// Keep the concept ledger independent of eligibility for the Yard.
export const registerArt = new Map([
  ['bel_surn', {
    house: 'ninth_hour',
    alt: 'Lit candles grow from the red scalp of a chandler. Her face runs down one side in yellow folds. A blue flame burns above the ruined doorway.',
  }],
  ['dripping_marten', {
    house: 'ninth_hour',
    alt: 'A russet marten raises one paw by a sickbed. Honey-coloured wax coats its flanks and a blue flame bends from its tail.',
  }],
  ['vathriel', {
    house: 'ninth_hour',
    alt: 'A horned face inside the open jaw of a six-legged bishop. His left hand clasps the stolen discharge book.',
  }],
  ['hearthworm', {
    house: 'ninth_hour',
    alt: 'A furnace grub beside an empty chair. Heat shows between the white tiles on its belly.',
  }],
  ['mother_ossua', {
    house: 'ninth_hour',
    alt: 'A horned abbess holds a white towel above a stone font. Wet braids hang through an iron halo beneath it.',
  }],
  ['sump_ox', {
    house: 'ninth_hour',
    alt: 'Black water runs from a brass drain in the chest of a blind ox. A torn white sleeve floats in a green glass horn.',
  }],
  ['halon_breck', {
    house: 'pelt_court',
    alt: 'A pine marten holds up a red wax impression under a ruined arch. Three copper thimbles hang from each turned cuff.',
  }],
  ['vessa_spurway', {
    house: 'pelt_court',
    alt: 'A hind in a mourning coat holds up a wagon nail at the ford. A brass trumpet hangs against her skirt.',
  }],
  ['the_long_father', {
    house: 'ninth_hour',
    alt: 'A smile shows inside a split goat muzzle. Scarlet cords suspend an iron halo between thorny arms. A covered cart waits beyond the arch.',
  }],
  ['hush_ape', {
    house: 'ninth_hour',
    alt: 'A white-maned ape holds up two palms beside the ward door. A little red ear grows from each palm.',
  }],
  ['maud_trefoil', {
    house: 'pelt_court',
    alt: 'A silver badger in an oxblood gown carries sealed petitions and a brass pan dripping red wax.',
  }],
]);

export const registerSource = (id, house) => 'site/factions/' + house + '/' + id + '.png';

export async function registerIllustrations(houses, image, escape) {
  const plates = new Map();
  for (const [id, {house, alt}] of registerArt) {
    const members = houses.get(house)?.members ?? [];
    const subject = members.flatMap(x => x.beast ? [x, x.beast] : [x]).find(x => x.id === id);
    if (!subject || !alt.trim()) throw Error('Unmatched register artwork for ' + id);
    const src = escape(await image(registerSource(id, house), true));
    plates.set(id, '<a class="register-art" href="' + src + '" aria-label="Enlarge concept painting of ' +
      escape(subject.name) + '"><img loading="lazy" width="1000" src="' + src + '" alt="' +
      escape(alt) + '"><span>Concept painting ↗</span></a>');
  }
  return id => plates.get(id) ?? '';
}
