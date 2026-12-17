// The parts kit every procedural artifact is built from. Each list is an axis:
// an artifact takes one entry from each, so the number of distinct artifacts is
// the product of the list lengths (capacity() in artifact.mjs reports it).
//
// Forms carry the build recipe the 3D view assembles: a body primitive, its
// proportions and the fittings set on it. Materials carry the surface the view
// paints (colours as 0xRRGGBB, the form three.js takes) and the colour of any
// glow. Handmade artifacts in the art kit replace these recipes with authored
// models and keep the same description grammar.

export const forms = Object.freeze([
  ['ring', 'ring', 'torus', [0.5, 0.12], ['setting']],
  ['signet', 'signet', 'torus', [0.5, 0.16], ['face']],
  ['torc', 'torc', 'torus', [1.2, 0.1], ['terminals']],
  ['bracer', 'bracer', 'cylinder', [0.5, 0.9], ['straps']],
  ['amulet', 'amulet', 'disc', [0.6, 0.08], ['chain', 'setting']],
  ['locket', 'locket', 'disc', [0.5, 0.18], ['chain', 'hinge']],
  ['reliquary', 'reliquary', 'box', [0.8, 1.1], ['window', 'feet']],
  ['censer', 'censer', 'sphere', [0.6, 0.6], ['chain', 'vents']],
  ['lantern', 'lantern', 'box', [0.6, 1.2], ['handle', 'window']],
  ['bell', 'bell', 'cone', [0.8, 0.9], ['clapper', 'loop']],
  ['key', 'key', 'shaft', [0.15, 1.4], ['bow', 'bit']],
  ['seal', 'seal', 'cylinder', [0.35, 0.7], ['face', 'knob']],
  ['die', 'die', 'box', [0.4, 0.4], ['pips']],
  ['compass', 'compass', 'disc', [0.7, 0.15], ['needle', 'lid']],
  ['hourglass', 'hourglass', 'twin-cone', [0.5, 1.1], ['frame']],
  ['mirror', 'hand mirror', 'disc', [0.7, 0.05], ['handle']],
  ['circlet', 'circlet', 'torus', [1.0, 0.08], ['points']],
  ['mask', 'half mask', 'shell', [0.9, 0.7], ['eyes', 'ties']],
  ['idol', 'idol', 'figure', [0.4, 1.0], ['base']],
  ['skull', 'skull', 'sphere', [0.6, 0.7], ['jaw', 'inlay']],
  ['horn', 'horn', 'curved-cone', [0.3, 1.3], ['mouth', 'band']],
  ['flask', 'flask', 'bottle', [0.45, 0.9], ['stopper']],
  ['vial', 'vial', 'bottle', [0.2, 0.7], ['stopper', 'cradle']],
  ['chalice', 'chalice', 'cup', [0.6, 1.0], ['stem', 'foot']],
  ['orb', 'orb', 'sphere', [0.6, 0.6], ['cradle']],
  ['shard', 'shard', 'crystal', [0.3, 1.2], ['wrap']],
  ['tablet', 'tablet', 'slab', [0.8, 1.1], ['script']],
  ['scroll-case', 'scroll case', 'cylinder', [0.25, 1.2], ['caps']],
  ['book', 'book', 'slab', [0.8, 1.0], ['clasp', 'corners']],
  ['quill', 'quill', 'feather', [0.15, 1.3], ['nib']],
  ['needle', 'needle', 'shaft', [0.05, 1.2], ['eye']],
  ['spindle', 'spindle', 'shaft', [0.2, 1.2], ['whorl']],
  ['nail', 'coffin nail', 'shaft', [0.08, 0.9], ['head']],
  ['chain', 'chain', 'links', [0.15, 1.5], ['clasp']],
  ['buckle', 'buckle', 'frame', [0.6, 0.5], ['tongue']],
  ['brooch', 'brooch', 'disc', [0.5, 0.1], ['pin', 'setting']],
  ['coin', 'coin', 'disc', [0.4, 0.05], ['face']],
  ['token', 'token', 'disc', [0.45, 0.08], ['hole']],
  ['whistle', 'whistle', 'cylinder', [0.15, 0.6], ['mouth', 'loop']],
  ['candle', 'candle', 'cylinder', [0.2, 0.9], ['wick', 'holder']],
  ['effigy', 'effigy', 'figure', [0.35, 0.9], ['binding']],
  ['tooth', 'tooth', 'crystal', [0.2, 0.6], ['cord']],
  ['feather', 'feather', 'feather', [0.25, 1.1], ['band']],
  ['stone', 'standing stone', 'slab', [0.5, 1.0], ['carving']],
  ['spur', 'spur', 'frame', [0.6, 0.4], ['rowel']],
  ['gauntlet', 'gauntlet', 'shell', [0.6, 0.9], ['plates']],
  ['thimble', 'thimble', 'cup', [0.25, 0.3], ['dimples']],
  ['astrolabe', 'astrolabe', 'disc', [0.8, 0.08], ['rete', 'ring']]
].map(([id, noun, body, size, fittings]) => Object.freeze({id, noun, body, size, fittings})));

export const materials = Object.freeze([
  ['tarnished-silver', 'tarnished silver', 0xa8a9a4, 0.35, 1, 0xcfe3f0],
  ['black-iron', 'black iron', 0x2b2c2d, 0.6, 1, 0xc0402e],
  ['bog-bronze', 'bog bronze', 0x6e5a32, 0.5, 1, 0x9bd08a],
  ['red-gold', 'red gold', 0xb9774a, 0.25, 1, 0xffb46b],
  ['pale-gold', 'pale gold', 0xd8c17e, 0.22, 1, 0xfff1b8],
  ['pewter', 'pewter', 0x7b7d7a, 0.45, 1, 0xb8c4d4],
  ['verdigris-copper', 'verdigris copper', 0x5f8a76, 0.55, 0.8, 0x7ff0c8],
  ['old-bone', 'old bone', 0xd6cdb4, 0.7, 0, 0xf4e9c8],
  ['ivory', 'yellowed ivory', 0xe3d6ad, 0.5, 0, 0xfff3cf],
  ['jet', 'jet', 0x141416, 0.15, 0, 0x8d6cff],
  ['amber', 'amber', 0xc27a1c, 0.2, 0, 0xffae3d],
  ['salt-glass', 'salt glass', 0xcfd8d6, 0.1, 0, 0xe8ffff],
  ['bog-oak', 'bog oak', 0x2d2219, 0.8, 0, 0xc98a4a],
  ['ash-wood', 'ash wood', 0xa5947a, 0.75, 0, 0xf0d6a0],
  ['black-wax', 'black wax', 0x1d1a1a, 0.4, 0, 0xff6a3a],
  ['tallow', 'tallow', 0xd9cfa8, 0.6, 0, 0xffe7a0],
  ['slate', 'slate', 0x3d4448, 0.85, 0, 0x7ab4ff],
  ['chalk', 'chalk', 0xe6e2d6, 0.95, 0, 0xfffaf0],
  ['obsidian', 'obsidian', 0x121015, 0.05, 0, 0xff3a6e],
  ['garnet', 'garnet', 0x6e1a22, 0.15, 0, 0xff4b5c],
  ['moonstone', 'moonstone', 0xc9d3df, 0.2, 0, 0xbcd7ff],
  ['lead', 'lead', 0x5a5c62, 0.7, 1, 0x9aa0ff],
  ['quicksilver', 'sealed quicksilver', 0xc7cbcf, 0.02, 1, 0xe8f2ff],
  ['horn', 'polished horn', 0x4a3a2a, 0.35, 0, 0xffcf8a],
  ['pearl', 'river pearl', 0xe8e0d8, 0.15, 0, 0xfff0f6],
  ['cinder-iron', 'cinder iron', 0x3a2a22, 0.9, 0.9, 0xff7a2a],
  ['drowned-tin', 'drowned tin', 0x6c7a78, 0.6, 0.9, 0x5fe0d0],
  ['grave-clay', 'grave clay', 0x6a5242, 0.95, 0, 0xd9a46a],
  ['linen', 'starched linen', 0xd8d2c0, 0.9, 0, 0xf6ecd0],
  ['rust', 'red rust', 0x7a3a1e, 0.95, 0.6, 0xff5a2a]
].map(([id, name, colour, rough, metal, glow]) => Object.freeze({id, name, colour, rough, metal, glow})));

export const motifs = Object.freeze([
  ['knots', 'worked with nine-fold knots'], ['eyes', 'set with a ring of closed eyes'],
  ['keys', 'chased with crossed keys'], ['bells', 'hung with seed bells'],
  ['moths', 'engraved with moths in flight'], ['tallies', 'scored with tally marks'],
  ['waves', 'cut with a drowned tide'], ['thorns', 'wound with a thorn border'],
  ['hands', 'pressed with open hands'], ['ledger', 'lettered with a ledger line'],
  ['stars', 'pricked with a fallen constellation'], ['teeth', 'edged with a row of teeth'],
  ['roots', 'netted with roots'], ['flames', 'licked with low flames'],
  ['ravens', 'perched with ravens'], ['lattice', 'pierced in a lattice'],
  ['spirals', 'turned in a slow spiral'], ['bones', 'laid with finger bones'],
  ['lamps', 'ringed with little lamps'], ['salt', 'crusted with salt flowers'],
  ['doors', 'carved with shut doors'], ['clocks', 'faced with stopped clocks'],
  ['ropes', 'bound in a rope pattern'], ['feathers', 'feathered at the rim'],
  ['wheels', 'set with a turning wheel'], ['crowns', 'crowned with a broken crown'],
  ['fish', 'scaled like a river fish'], ['ladders', 'climbed by a carved ladder'],
  ['candles', 'drip-marked as if by candles'], ['nails', 'studded with nail heads'],
  ['stitches', 'stitched along every seam'], ['coins', 'inlaid with worn coins'],
  ['masks', 'faced with small masks'], ['rain', 'streaked with etched rain'],
  ['grain', 'banded with sheaves of grain'], ['wings', 'winged on either side']
].map(([id, clause]) => Object.freeze({id, clause})));

export const wear = Object.freeze([
  ['unworn', 'unworn', 0, 0], ['polished', 'hand-polished', 0.05, 0],
  ['worn', 'thumb-worn', 0.2, 0.1], ['scorched', 'scorched', 0.5, 0.2],
  ['drowned', 'river-drowned', 0.6, 0.15], ['buried', 'grave-dug', 0.7, 0.3],
  ['mended', 'twice-mended', 0.3, 0.4], ['salted', 'salt-bitten', 0.45, 0.25],
  ['frosted', 'frost-cracked', 0.25, 0.5], ['gilded', 're-gilded', 0.1, 0.05]
].map(([id, word, grime, chips]) => Object.freeze({id, word, grime, chips})));

// The March's own regions, as named on the map (site/fight/data/map.json).
export const regions = Object.freeze(['Anchor Field', 'Cairnmarket', 'Cinderward', 'Dunmire', 'Ember Gate',
  'Gloamharbor', 'Graven March', 'Hearthmere', 'Hearthmere Underways', 'Hollow Abbey', 'Mirror-Salt Waste',
  'Pale Measure', 'Salt Waste', 'Salt Waste Frontier', 'Salt Watch', 'Sluice Chapel', 'Smothered Kiln',
  'The Graven Road', 'Veil Coast', 'Veil Coast Frontier', 'Warden Reed', 'White Meridian']);

export const makers = Object.freeze(['a bell-founder', 'a lamplighter', 'a ferry warden', 'a salt priest',
  'a gravedigger', 'a clockmaker', 'a widow of the kilns', 'a drowned pilot', 'a chain diver', 'a hospice sister',
  'a road surveyor', 'a ledger clerk', 'a reed mother', 'a debt collector', 'a choir child', 'a deserter',
  'a tithe taker', 'a candle chandler', 'a glass blower', 'a sluice keeper', 'a coffin maker', 'a cartographer',
  'a pilgrim', 'a hangman']);

export const deeds = Object.freeze([
  'It was carried out of {region} the night the bells stopped.',
  'It was found in the hand of someone who had not been buried yet.',
  'It was pawned three times and redeemed four.',
  'It kept a door shut in {region} for a hundred winters.',
  'It was sworn upon before a duel that no one won.',
  'It was dropped in a well in {region} and came back up.',
  'It was counted in every tithe and never taken.',
  'It warmed in the hand whenever a stranger lied.',
  'It was the last thing sold before {region} fell quiet.',
  'It was buried with its maker and dug up by their child.',
  'It was hung over a cradle and outlived the cradle.',
  'It was taken from a guardian who would not yield.',
  'It answered once, in {region}, when its name was spoken.',
  'It crossed the salt on a pilgrim who did not return.',
  'It was blessed in {region} and cursed in the next town.',
  'It was traded for a winter of bread and never missed.'
]);
