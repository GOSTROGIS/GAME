import sockets from './road-sockets.json' with {type:'json'};
import { gameStorage } from './platform/storage.mjs';
// Gear is held separately from earned growth. Switching pieces never spends a level.
export const slots = [
  {key:'head', label:'Head', items:[
    {id:'bare', name:'Uncovered'},
    {id:'reed', name:'Ferryman’s hood', hp:8, speed:.1, weight:5},
    {id:'vigil', name:'Vigil coronet', damage:4, hp:-6, weight:8},
  ]},
  {key:'shoulders', label:'Shoulders', items:[
    {id:'mantle', name:'Warden’s mantle'},
    {id:'alder', name:'Alder stole', speed:.31, hp:-5, weight:8},
    {id:'vestry', name:'Vestry pauldrons', hp:24, speed:-.24, weight:24},
  ]},
  {key:'wrists', label:'Wrists', items:[
    {id:'linen', name:'Plain sleeves'},
    {id:'thread', name:'Oath wraps', damage:3, hp:-4, weight:3},
    {id:'tide', name:'Tide cuffs', damage:5, speed:-.17, weight:14},
  ]}
];

// A fit names the asset, the upper-body preview framing in unscaled glTF
// coordinates, and the choices this build of that character can actually wear.
export const wardenId='bell-warden';
export const fittings=new Map([
  [wardenId,{name:'Bell Warden',file:'gear.glb',center:[-.05,.735,0],span:.7,slots}],
  ['oathless_scion',{name:'Oathless Scion',file:'scion-gear.glb',center:[0,1.461,.018],span:1.207,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Loose hair'},
      {id:'vowband',name:'Mourning ribbon',hp:6,speed:0.12,weight:4},
      {id:'exile',name:'Exile’s crown',hp:9,damage:3,speed:-0.07,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Court cloak'},
      {id:'braids',name:'Processional braid',hp:9,speed:0.14,weight:6},
      {id:'eclipse',name:'Eclipse plates',hp:22,speed:-0.18,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Lace cuffs'},
      {id:'relic',name:'Reliquary cuffs',damage:3,speed:0.03,weight:3},
      {id:'crest',name:'Herald’s vambraces',hp:5,damage:5,speed:-0.13,weight:12}
    ]}
  ]}],
  ['starved_seer',{name:'Starved Seer',file:'seer-gear.glb',center:[0,1.766,.087],span:1.642,yaw:Math.PI/18,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Loose hair'},
      {id:'vesper',name:'Vesper circlet',hp:4,damage:1,speed:0.09,weight:4},
      {id:'oracle',name:'Oracle halo',hp:8,damage:4,speed:-0.07,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Ashen cloak'},
      {id:'fringe',name:'Pearl fringe',hp:11,speed:0.13,weight:8},
      {id:'zodiac',name:'Zodiac orreries',hp:24,speed:-0.21,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Plain bindings'},
      {id:'beads',name:'Counting beads',hp:2,damage:2,speed:0.06,weight:3},
      {id:'glass',name:'Hourglass cuffs',hp:3,damage:5,speed:-0.16,weight:13}
    ]}
  ]}],
  ['pritch_glass',{name:'Pritch Glass',file:'pritch-gear.glb',center:[0,1.466,.073],span:1.267,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Goggles'},
      {id:'visor',name:'Furnace shade',hp:6,speed:0.1,weight:4},
      {id:'miner',name:'Smelter’s helm',hp:10,damage:2,speed:-0.04,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Leather mantle'},
      {id:'flasks',name:'Sample rack',hp:7,damage:1,speed:0.12,weight:7},
      {id:'crucible',name:'Crucible guards',hp:23,speed:-0.23,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Working gloves'},
      {id:'tape',name:'Gauge tapes',damage:3,speed:0.04,weight:3},
      {id:'tongs',name:'Caliper cuffs',hp:3,damage:6,speed:-0.12,weight:12}
    ]}
  ]}],
  ['vellin_the_unwritten',{name:'Vellin the Unwritten',file:'vellin-gear.glb',center:[.048,1.551,.069],span:1.234,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Loose hair'},
      {id:'quill',name:'Surveyor’s plume',hp:4,damage:1,speed:0.12,weight:4},
      {id:'atlas',name:'Meridian arch',hp:11,damage:2,speed:-0.06,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Linen sleeves'},
      {id:'charts',name:'Map rolls',hp:8,speed:0.16,weight:6},
      {id:'horizon',name:'Horizon dials',hp:21,damage:1,speed:-0.18,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Plain sleeves'},
      {id:'rule',name:'Folding rules',hp:1,damage:2,speed:0.05,weight:4},
      {id:'plumb',name:'Plumb cuffs',hp:3,damage:5,speed:-0.11,weight:12}
    ]}
  ]}],
  ['hobb_marr_shade_driver',{name:'Hobb Marr',file:'hobb-gear.glb',center:[0,1.329,.462],span:1.476,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Road cap'},
      {id:'badge',name:'Driver’s badge',hp:5,speed:0.114,weight:4},
      {id:'hood',name:'Storm hood',hp:11,damage:2,speed:-0.069,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Patched coat'},
      {id:'route',name:'Route fringe',hp:7,speed:0.137,weight:7},
      {id:'axle',name:'Axle guards',hp:19,damage:2,speed:-0.193,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Leather cuffs'},
      {id:'tickets',name:'Fare sleeves',hp:1,damage:3,speed:0.042,weight:3},
      {id:'clamp',name:'Wheel clamps',hp:6,damage:4,speed:-0.113,weight:12}
    ]}
  ]}],
  ['minn_ash_public_route_witness',{name:'Minn Ash',file:'minn-gear.glb',center:[0,1.776,.039],span:1.811,yaw:Math.PI*17/180,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Loose hair'},
      {id:'lantern',name:'Ferry light',hp:4,damage:1,speed:0.089,weight:3},
      {id:'canopy',name:'Witness canopy',hp:10,damage:3,speed:-0.077,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Frayed cape'},
      {id:'hours',name:'Hour ribbons',hp:9,speed:0.147,weight:7},
      {id:'lamps',name:'Way lamps',hp:23,speed:-0.19,weight:24}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bound gloves'},
      {id:'cord',name:'Bell pulls',damage:3,speed:0.056,weight:4},
      {id:'lens',name:'Beacon cuffs',hp:4,damage:5,speed:-0.121,weight:12}
    ]}
  ]}],
  ['iolan_reed',{name:'Iolan Reed',file:'iolan-gear.glb',center:[0,1.537,.088],span:1.463,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'The ferryman’s curls'},
      {id:'bough',name:'Oak bough',hp:6,speed:0.119,weight:4},
      {id:'payment',name:'Nabroth’s offer',hp:12,damage:2,speed:-0.108,weight:12}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Linen'},
      {id:'shell',name:'Pearl scales',hp:8,damage:1,speed:0.137,weight:7},
      {id:'portage',name:'Portage guards',hp:21,speed:-0.181,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Free hems'},
      {id:'current',name:'River cuffs',hp:1,damage:3,speed:0.038,weight:3},
      {id:'fare',name:'Fare cups',hp:3,damage:6,speed:-0.101,weight:11}
    ]}
  ]}],
  ['mara_wick',{name:'Mara Wick',file:'mara-gear.glb',center:[0,1.948,.086],span:1.612,yaw:Math.PI*19/180,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Loose curls'},
      {id:'halolet',name:'Vigil pearls',hp:5,damage:1,speed:0.09,weight:3},
      {id:'winter',name:'Nineteen winters',hp:9,damage:3,speed:-0.067,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Winged robe'},
      {id:'petals',name:'Wax petals',hp:11,speed:0.104,weight:8},
      {id:'tapers',name:'Ward lights',hp:23,speed:-0.197,weight:24}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Plain cloth'},
      {id:'vow',name:'Promise knots',damage:3,speed:0.051,weight:3},
      {id:'ember',name:'Ember seals',hp:4,damage:5,speed:-0.136,weight:13}
    ]}
  ]}],
  ['torren_vale',{name:'Torren Vale',file:'torren-gear.glb',center:[0,1.451,.081],span:1.486,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Close crop'},
      {id:'knot',name:'Ringer’s knot',hp:6,speed:0.128,weight:4},
      {id:'watch',name:'Watch helm',hp:11,damage:3,speed:-0.089,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Black plate'},
      {id:'braid',name:'Braided guards',hp:8,speed:0.143,weight:7},
      {id:'bells',name:'Twin bells',hp:24,speed:-0.218,weight:24}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bindings'},
      {id:'lay',name:'Rope cuffs',hp:1,damage:3,speed:0.044,weight:4},
      {id:'links',name:'Chain cuffs',hp:2,damage:6,speed:-0.117,weight:12}
    ]}
  ]}],
  ['arch_lumen_seraphel_orr',{name:'Arch-Lumen Seraphel Orr',file:'seraphel-gear.glb',center:[0,1.929,.042],span:2.066,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Funerary veil'},
      {id:'rose',name:'Rose chaplet',hp:4,damage:2,speed:0.087,weight:4},
      {id:'solar',name:'Corona',hp:9,damage:4,speed:-0.071,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Ivory plate'},
      {id:'window',name:'Choir windows',hp:12,speed:0.119,weight:8},
      {id:'dawn',name:'First dawn',hp:22,speed:-0.211,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Gauntlets'},
      {id:'orbit',name:'Orbit bracelets',damage:3,speed:0.081,weight:3},
      {id:'eclipse',name:'Eclipse flanges',hp:4,damage:5,speed:-0.127,weight:13}
    ]}
  ]}],
  ['nerin_veil',{name:'Nerin Veil',file:'nerin-gear.glb',center:[0,1.81,.136],span:1.845,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Loose curls'},
      {id:'loom',name:'Threaded silk',hp:6,speed:0.087,weight:4},
      {id:'mask',name:'Mother’s mask',hp:10,damage:2,speed:-0.063,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Linen drapes'},
      {id:'loops',name:'Open stitches',hp:9,damage:1,speed:0.125,weight:7},
      {id:'spool',name:'Spool guards',hp:21,speed:-0.177,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bare wrists'},
      {id:'hems',name:'Rolled hems',hp:2,damage:3,speed:0.039,weight:3},
      {id:'needle',name:'Needle cases',hp:5,damage:6,speed:-0.111,weight:12}
    ]}
  ]}],
  ['saint_vespera_second_shadow',{name:'Saint Vespera',file:'vespera-gear.glb',center:[0,1.955,.073],span:1.848,yaw:-Math.PI*21/180,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Pale hood'},
      {id:'crescent',name:'Divided moon',hp:5,damage:1,speed:0.112,weight:4},
      {id:'doors',name:'Thirteen doors',hp:9,damage:3,speed:-0.084,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Ivory plate'},
      {id:'twilight',name:'Evening veil',hp:8,speed:0.138,weight:7},
      {id:'chapel',name:'Chapel guards',hp:24,damage:1,speed:-0.209,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Gold bindings'},
      {id:'dusk',name:'Dusk bracelets',hp:1,damage:3,speed:0.054,weight:3},
      {id:'lock',name:'Warded locks',hp:4,damage:5,speed:-0.119,weight:13}
    ]}
  ]}],
  ['sahr_the_red',{name:'Sahr the Red',file:'sahr-gear.glb',center:[.056,1.488,.221],span:1.621,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Antlers'},
      {id:'scribe',name:'Scrivener’s quills',hp:6,damage:1,speed:0.081,weight:4},
      {id:'press',name:'Printing crown',hp:11,damage:2,speed:-0.078,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Red cope'},
      {id:'wax',name:'Wax seals',hp:10,speed:0.115,weight:7},
      {id:'edict',name:'Roll guards',hp:22,damage:1,speed:-0.207,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bare wrists'},
      {id:'ink',name:'Ink bands',hp:1,damage:3,speed:0.058,weight:4},
      {id:'scar',name:'Scar clasps',hp:5,damage:6,speed:-0.147,weight:14}
    ]}
  ]}],
  ['font_bearer',{name:'Sunken Font-Bearer',file:'font-gear.glb',center:[0,1.853,.164],span:2.033,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Bare iron'},
      {id:'rain',name:'Rain gauge',hp:6,damage:1,speed:0.068,weight:4},
      {id:'flood',name:'Floodgate',hp:13,damage:2,speed:-0.105,weight:12}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Stone lip'},
      {id:'shell',name:'Limpet collars',hp:9,damage:1,speed:0.115,weight:7},
      {id:'sluice',name:'Sluice arches',hp:24,damage:1,speed:-0.202,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Wet linen'},
      {id:'foam',name:'Tide lines',hp:1,damage:3,speed:0.041,weight:4},
      {id:'drain',name:'Drain grilles',hp:4,damage:6,speed:-0.097,weight:13}
    ]}
  ]}],
  ['maela_voss',{name:'Maela Voss',file:'maela-gear.glb',center:[0,1.593,.047],span:1.629,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Pinned hair'},
      {id:'carbon',name:'Carbon braid',hp:5,damage:1,speed:0.109,weight:4},
      {id:'quarto',name:'Ledger crown',hp:12,damage:2,speed:-0.069,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Black mantle'},
      {id:'ribbon',name:'Bookmarks',hp:9,damage:1,speed:0.119,weight:7},
      {id:'folio',name:'Folio guards',hp:23,speed:-0.212,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Black leather'},
      {id:'nib',name:'Nib holders',hp:1,damage:3,speed:0.056,weight:3},
      {id:'register',name:'Register plates',hp:3,damage:6,speed:-0.128,weight:13}
    ]}
  ]}],
  ['dessa_mirel',{name:'Dessa Mirel',file:'dessa-gear.glb',center:[0,1.68,.081],span:1.672,yaw:-Math.PI*19/180,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Loose hair'},
      {id:'chain',name:'Keeper’s chain',hp:6,speed:0.116,weight:4},
      {id:'vault',name:'Vault diadem',hp:11,damage:2,speed:-0.078,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Brown cape'},
      {id:'keys',name:'Spare keys',hp:9,damage:1,speed:0.129,weight:7},
      {id:'bolt',name:'Sliding bolts',hp:22,damage:1,speed:-0.209,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Leather cuffs'},
      {id:'ward',name:'Lock wards',hp:1,damage:3,speed:0.064,weight:4},
      {id:'hinge',name:'Hinge guards',hp:4,damage:6,speed:-0.126,weight:13}
    ]}
  ]}],
  ['sister_orra',{name:'Sister Orra',file:'orra-gear.glb',center:[0,1.501,.098],span:1.506,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Black habit'},
      {id:'breath',name:'Breath veil',hp:7,damage:1,speed:0.081,weight:4},
      {id:'loft',name:'Choir loft',hp:12,damage:2,speed:-0.063,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Black drapes'},
      {id:'choral',name:'Choir tabs',hp:8,speed:0.136,weight:7},
      {id:'pipes',name:'Organ guards',hp:24,damage:1,speed:-0.201,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bare wrists'},
      {id:'reeds',name:'Reed cuffs',hp:1,damage:3,speed:0.064,weight:3},
      {id:'wind',name:'Wind chests',hp:5,damage:6,speed:-0.133,weight:13}
    ]}
  ]}],
  ['alda_rime',{name:'Alda Rime',file:'alda-gear.glb',center:[0,1.676,.065],span:1.714,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Grey braid'},
      {id:'treble',name:'Treble fillet',hp:6,speed:0.097,weight:4},
      {id:'belfry',name:'Belfry crown',hp:11,damage:2,speed:-0.072,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Black pauldrons'},
      {id:'lark',name:'Lark feathers',hp:9,damage:1,speed:0.128,weight:7},
      {id:'bars',name:'Hanging bars',hp:23,damage:1,speed:-0.179,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Iron cuffs'},
      {id:'echo',name:'Echo bands',hp:2,damage:3,speed:0.053,weight:4},
      {id:'chord',name:'Chord braces',hp:4,damage:6,speed:-0.129,weight:12}
    ]}
  ]}],
  ['edda_quill',{name:'Edda Quill',file:'edda-gear.glb',center:[0,1.695,.092],span:1.693,yaw:-Math.PI*29/180,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Silver hair'},
      {id:'wire',name:'Bell wire',hp:6,speed:0.108,weight:4},
      {id:'foundry',name:'Founder’s crest',hp:12,damage:2,speed:-0.076,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Iron plates'},
      {id:'patina',name:'Patina scales',hp:10,damage:1,speed:0.123,weight:7},
      {id:'mould',name:'Casting moulds',hp:24,damage:1,speed:-0.193,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Worn gloves'},
      {id:'stamp',name:'Maker’s marks',hp:1,damage:3,speed:0.056,weight:4},
      {id:'anvil',name:'Riveted plates',hp:4,damage:6,speed:-0.123,weight:13}
    ]}
  ]}],
  ['oris_clegg',{name:'Oris Clegg',file:'oris-gear.glb',center:[0,1.74,.091],span:1.996,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Brindled ears'},
      {id:'coil',name:'Rope fillet',hp:5,damage:1,speed:0.109,weight:4},
      {id:'cairn',name:'Stone circlet',hp:12,damage:2,speed:-0.081,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Waistcoat'},
      {id:'braid',name:'Spliced cord',hp:9,damage:1,speed:0.116,weight:7},
      {id:'marker',name:'Grave markers',hp:24,damage:1,speed:-0.192,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Shirt sleeves'},
      {id:'fob',name:'Knot cuffs',hp:2,damage:3,speed:0.041,weight:4},
      {id:'hub',name:'Wagon hubs',hp:4,damage:6,speed:-0.121,weight:13}
    ]}
  ]}],
  ['dilla_crimp',{name:'Dilla Crimp',file:'dilla-gear.glb',center:[.081,1.681,.077],span:1.852,yaw:Math.PI*18/180,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Tipped ears'},
      {id:'pip',name:'Apple pips',hp:6,damage:1,speed:0.117,weight:4},
      {id:'stove',name:'Stove crown',hp:10,damage:2,speed:-0.067,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Quilted sleeves'},
      {id:'leaf',name:'Orchard leaves',hp:9,speed:0.121,weight:7},
      {id:'tile',name:'Enamel tiles',hp:22,damage:1,speed:-0.171,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Mittens'},
      {id:'twig',name:'Charcoal ties',hp:2,damage:3,speed:0.057,weight:4},
      {id:'grate',name:'Damper guards',hp:6,damage:6,speed:-0.143,weight:13}
    ]}
  ]}],
  ['gorath_of_the_glove',{name:'Gorath of the Glove',file:'gorath-gear.glb',center:[0,1.063,.145],span:1.957,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Bare stump'},
      {id:'loop',name:'Mourner’s loop',hp:6,speed:0.111,weight:4},
      {id:'tower',name:'Second belfry',hp:13,damage:2,speed:-0.086,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Frayed cope'},
      {id:'sash',name:'Funeral ribbons',hp:8,damage:1,speed:0.12,weight:7},
      {id:'peal',name:'Peal guards',hp:23,damage:1,speed:-0.184,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Torn sleeves'},
      {id:'vow',name:'Vow cords',hp:2,damage:3,speed:0.047,weight:4},
      {id:'toll',name:'Toll bracelets',hp:5,damage:6,speed:-0.149,weight:13}
    ]}
  ]}],
  ['bram_caul',{name:'Bram Caul',file:'bram-gear.glb',center:[0,1.69,.09],span:1.72,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Close crop'},
      {id:'guard',name:'Watch braid',hp:5,speed:0.113,weight:4},
      {id:'crest',name:'Brass comb',hp:11,damage:2,speed:-0.089,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Mail'},
      {id:'flap',name:'Guard tabs',hp:8,damage:1,speed:0.123,weight:7},
      {id:'ridge',name:'Fluted guards',hp:23,damage:1,speed:-0.189,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Leather sleeves'},
      {id:'stud',name:'Studded cuffs',hp:2,damage:3,speed:0.054,weight:3},
      {id:'scale',name:'Scale guards',hp:5,damage:6,speed:-0.126,weight:12}
    ]}
  ]}],
  ['olan_vey',{name:'Olan Vey',file:'olan-gear.glb',center:[0,1.682,.079],span:1.745,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Grey hair'},
      {id:'plumb',name:'Measure chain',hp:6,speed:0.106,weight:4},
      {id:'assay',name:'Assay crown',hp:12,damage:2,speed:-0.073,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Mantle'},
      {id:'strings',name:'Balance cords',hp:9,damage:1,speed:0.137,weight:7},
      {id:'pans',name:'Brass pans',hp:23,damage:1,speed:-0.201,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Black cuffs'},
      {id:'scruple',name:'Scruple weights',hp:1,damage:3,speed:0.057,weight:4},
      {id:'stone',name:'Stone weights',hp:4,damage:6,speed:-0.116,weight:13}
    ]}
  ]}],
  ['grandmother_grell',{name:'Grandmother Grell',file:'grell-gear.glb',center:[0,1.358,.469],span:1.721,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Spoon crown'},
      {id:'crust',name:'Crust braid',hp:6,speed:0.119,weight:4},
      {id:'banquet',name:'Banquet circlet',hp:14,damage:1,speed:-0.082,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Threadbare wrap'},
      {id:'napkin',name:'Folded napkins',hp:7,damage:1,speed:0.112,weight:6},
      {id:'dish',name:'Banquet plates',hp:23,damage:2,speed:-0.176,weight:24}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Black sleeves'},
      {id:'corn',name:'Wheat ties',hp:2,damage:3,speed:0.043,weight:4},
      {id:'candle',name:'Supper lights',hp:5,damage:6,speed:-0.144,weight:12}
    ]}
  ]}],
  ['avren_doss',{name:'Avren Doss',file:'avren-gear.glb',center:[0,1.633,.099],span:1.69,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Combed hair'},
      {id:'night',name:'Midnight cord',hp:4,damage:1,speed:0.109,weight:4},
      {id:'bank',name:'Counting crown',hp:12,damage:2,speed:-0.087,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Oilskin cape'},
      {id:'purse',name:'Purse knots',hp:9,speed:0.114,weight:7},
      {id:'chest',name:'Treasury guards',hp:22,damage:1,speed:-0.17,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Leather cuffs'},
      {id:'rent',name:'Rent tokens',hp:1,damage:3,speed:0.057,weight:4},
      {id:'vault',name:'Vault locks',hp:5,damage:6,speed:-0.118,weight:13}
    ]}
  ]}],
  ['bera_claymother',{name:'Bera Claymother',file:'bera-gear.glb',center:[0,1.637,.082],span:1.76,yaw:-Math.PI*17/180,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Pinned hair'},
      {id:'tile',name:'Clay braid',hp:5,speed:0.111,weight:4},
      {id:'kiln',name:'Kiln crown',hp:11,damage:2,speed:-0.092,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Work shawl'},
      {id:'coil',name:'Clay coils',hp:9,damage:1,speed:0.13,weight:7},
      {id:'shard',name:'Glazed guards',hp:24,damage:1,speed:-0.192,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Gloves'},
      {id:'slip',name:'Slip cuffs',hp:2,damage:3,speed:0.051,weight:4},
      {id:'stamp',name:'Pottery stamps',hp:4,damage:6,speed:-0.125,weight:12}
    ]}
  ]}],
  ['gloamfarer',{name:'Gloamfarer',file:'gloam-gear.glb',center:[0,1.644,.146],span:1.73,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Bare hood'},
      {id:'twilight',name:'Dusk stitching',hp:5,speed:0.123,weight:4},
      {id:'zenith',name:'Eclipse crown',hp:12,damage:2,speed:-0.078,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Travel cloak'},
      {id:'map',name:'Star charts',hp:8,damage:1,speed:0.134,weight:7},
      {id:'dome',name:'Night domes',hp:22,damage:1,speed:-0.166,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Wraps'},
      {id:'bearings',name:'Needles',hp:2,damage:3,speed:0.053,weight:4},
      {id:'astrolabe',name:'Astrolabes',hp:5,damage:6,speed:-0.124,weight:12}
    ]}
  ]}],
  ['mire_physicker',{name:'Mire Physicker',file:'physicker-gear.glb',center:[0,1.678,.117],span:1.66,yaw:Math.PI*14/180,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Loose hair'},
      {id:'bud',name:'Leechwort garland',hp:6,speed:0.115,weight:4},
      {id:'still',name:'Copper condenser',hp:13,damage:2,speed:-0.079,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Apron'},
      {id:'bunch',name:'Tied herbs',hp:9,damage:1,speed:0.126,weight:7},
      {id:'flask',name:'Green flasks',hp:23,damage:1,speed:-0.182,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bare sleeves'},
      {id:'draught',name:'Doses',hp:2,damage:3,speed:0.051,weight:3},
      {id:'dial',name:'Pressure dials',hp:5,damage:6,speed:-0.13,weight:12}
    ]}
  ]}],
  ['grave_tithe_runner',{name:'Grave-Tithe Runner',file:'runner-gear.glb',center:[0,1.628,.099],span:1.67,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Short hair'},
      {id:'wax',name:'Seal braid',hp:4,damage:1,speed:0.137,weight:4},
      {id:'writ',name:'Red crown',hp:11,damage:2,speed:-0.083,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Travelling coat'},
      {id:'passes',name:'Grave passes',hp:9,speed:0.117,weight:7},
      {id:'press',name:'Seal presses',hp:22,damage:1,speed:-0.187,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Sleeves'},
      {id:'letters',name:'Tiny letters',hp:2,damage:3,speed:0.062,weight:3},
      {id:'urn',name:'Reliquaries',hp:5,damage:6,speed:-0.119,weight:13}
    ]}
  ]}],
  ['cinder_mason',{name:'Cinder Mason',file:'mason-gear.glb',center:[0,1.637,.084],span:1.737,yaw:-Math.PI*14/180,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Shaved head'},
      {id:'slag',name:'Coal studs',hp:6,speed:0.102,weight:4},
      {id:'brick',name:'Arch crown',hp:12,damage:2,speed:-0.092,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Work coat'},
      {id:'shingle',name:'Slate strips',hp:9,damage:1,speed:0.121,weight:7},
      {id:'vault',name:'Brick vaults',hp:24,damage:1,speed:-0.19,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bare cuffs'},
      {id:'pit',name:'Marking chalk',hp:2,damage:3,speed:0.048,weight:3},
      {id:'brazier',name:'Braziers',hp:5,damage:6,speed:-0.128,weight:12}
    ]}
  ]}],
  ['heth_ninefingers',{name:'Heth Ninefingers',file:'heth-gear.glb',center:[0,1.431,.415],span:1.674,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Bare head'},
      {id:'silk',name:'Choir braid',hp:5,damage:1,speed:0.102,weight:4},
      {id:'spindle',name:'Spindle crown',hp:12,damage:2,speed:-0.093,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Tailor’s smock'},
      {id:'tassel',name:'Silk tassels',hp:9,speed:0.131,weight:7},
      {id:'loom',name:'Pocket looms',hp:24,damage:1,speed:-0.176,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bare cuffs'},
      {id:'thimble',name:'Thimbles',hp:1,damage:3,speed:0.054,weight:4},
      {id:'spool',name:'Bobbins',hp:5,damage:6,speed:-0.123,weight:13}
    ]}
  ]}],
  ['thorn_poacher',{name:'Thorn Poacher',file:'thorn-gear.glb',center:[0,1.667,.083],span:1.77,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Long hair'},
      {id:'ivy',name:'Thorn ivy',hp:4,damage:1,speed:0.136,weight:4},
      {id:'briar',name:'Briar crown',hp:12,damage:2,speed:-0.072,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Woodland cloak'},
      {id:'leaves',name:'Gilt leaves',hp:8,speed:0.133,weight:6},
      {id:'thorn',name:'Thorn guards',hp:22,damage:1,speed:-0.167,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Worn wraps'},
      {id:'berry',name:'Winter berries',hp:2,damage:3,speed:0.067,weight:4},
      {id:'pine',name:'Pine cones',hp:5,damage:6,speed:-0.129,weight:13}
    ]}
  ]}],
  ['fenn_joryn',{name:'Fenn Joryn',file:'joryn-gear.glb',center:[0,1.655,.089],span:1.73,yaw:Math.PI*15/180,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Windblown hair'},
      {id:'rope',name:'Ship’s rope',hp:5,speed:0.113,weight:4},
      {id:'helm',name:'Wheel crown',hp:12,damage:2,speed:-0.082,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Cropped cape'},
      {id:'hook',name:'Rope loops',hp:9,damage:1,speed:0.128,weight:7},
      {id:'pulley',name:'Pulley guards',hp:23,damage:1,speed:-0.176,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Open cuffs'},
      {id:'tag',name:'Key tags',hp:1,damage:3,speed:0.047,weight:3},
      {id:'ring',name:'Keeper’s keys',hp:5,damage:6,speed:-0.126,weight:12}
    ]}
  ]}],
  ['avar_smoke',{name:'Avar Smoke',file:'avar-gear.glb',center:[0,1.326,.213],span:1.715,slots:[
    {key:'head',label:'Throat',items:[
      {id:'bare',name:'Open collar'},
      {id:'rent',name:'Rent pin',hp:6,speed:0.118,weight:4},
      {id:'breath',name:'Air reliquary',hp:12,damage:2,speed:-0.092,weight:10}
    ]},
    {key:'shoulders',label:'Flues',items:[
      {id:'mantle',name:'Bare flues'},
      {id:'tile',name:'Gilt cornices',hp:7,damage:1,speed:0.114,weight:7},
      {id:'vent',name:'Copper vents',hp:23,damage:1,speed:-0.188,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Lace cuffs'},
      {id:'chain',name:'Watch chains',hp:2,damage:3,speed:0.043,weight:3},
      {id:'plumb',name:'Plumb bobs',hp:5,damage:6,speed:-0.145,weight:13}
    ]}
  ]}],
  ['kett_sable',{name:'Kett Sable',file:'kett-gear.glb',center:[0,1.655,.098],span:1.73,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Loose hair'},
      {id:'cord',name:'Distance cord',hp:5,damage:1,speed:0.099,weight:4},
      {id:'timer',name:'Timer band',hp:11,damage:2,speed:-0.089,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Courier mantle'},
      {id:'fold',name:'Rain folds',hp:8,damage:1,speed:0.139,weight:7},
      {id:'pouch',name:'Tablet cases',hp:23,damage:1,speed:-0.169,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Wrapped sleeves'},
      {id:'tally',name:'Route knots',hp:2,damage:2,speed:0.053,weight:3},
      {id:'seal',name:'Clay passes',hp:5,damage:6,speed:-0.127,weight:13}
    ]}
  ]}],
  ['neris_thorn',{name:'Neris Thorn',file:'neris-gear.glb',center:[0,1.655,.098],span:1.73,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Short hair'},
      {id:'reed',name:'Reed circlet',hp:4,speed:0.118,weight:4},
      {id:'lens',name:'Watch lens',hp:13,damage:2,speed:-0.084,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Iron plates'},
      {id:'rush',name:'Rush fringe',hp:8,damage:1,speed:0.117,weight:7},
      {id:'pier',name:'Pier caps',hp:22,damage:1,speed:-0.197,weight:24}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Wool cuffs'},
      {id:'peg',name:'Depth pegs',hp:2,damage:3,speed:0.043,weight:4},
      {id:'buoy',name:'Brass floats',hp:5,damage:6,speed:-0.119,weight:12}
    ]}
  ]}],
  ['dol_veyra',{name:'Dol Veyra',file:'dol-gear.glb',center:[0,1.347,.108],span:1.63,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Polished horn'},
      {id:'drops',name:'Glass tears',hp:5,speed:0.12,weight:4},
      {id:'pendants',name:'Witness pendants',hp:11,damage:2,speed:-0.079,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Silk sleeves'},
      {id:'veil',name:'Pearl veils',hp:9,damage:1,speed:0.125,weight:7},
      {id:'well',name:'Well arcades',hp:24,damage:1,speed:-0.178,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Lace cuffs'},
      {id:'ripple',name:'Ripple cuffs',hp:2,damage:3,speed:0.057,weight:4},
      {id:'watch',name:'Watchful eyes',hp:5,damage:6,speed:-0.14,weight:12}
    ]}
  ]}],
  ['ysra_pell',{name:'Ysra Pell',file:'ysra-gear.glb',center:[0,1.636,.10],span:1.65,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Linen wrap'},
      {id:'bloom',name:'Marsh rose',hp:4,speed:0.134,weight:3},
      {id:'herb',name:'Physic wreath',hp:11,damage:2,speed:-0.071,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Gathered linen'},
      {id:'petals',name:'Waterlilies',hp:9,damage:1,speed:0.122,weight:8},
      {id:'balm',name:'Balm jars',hp:23,damage:1,speed:-0.181,weight:24}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Open sleeves'},
      {id:'sprig',name:'Stitchwort',hp:2,damage:3,speed:0.069,weight:3},
      {id:'lens',name:'Root lens',hp:6,damage:6,speed:-0.146,weight:12}
    ]}
  ]}],
  ['nima_reed',{name:'Nima Reed',file:'nimar-gear.glb',center:[0,1.625,.107],span:1.69,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Dark curls'},
      {id:'twist',name:'Twined rush',hp:5,damage:1,speed:0.127,weight:4},
      {id:'flight',name:'Wren circlet',hp:12,damage:2,speed:-0.091,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Reed mantle'},
      {id:'ribbon',name:'Woven streamers',hp:7,speed:0.131,weight:7},
      {id:'roost',name:'Gilded roosts',hp:22,damage:1,speed:-0.185,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Tied sleeves'},
      {id:'knot',name:'Loose ends',hp:2,damage:3,speed:0.058,weight:3},
      {id:'cage',name:'Voice jars',hp:5,damage:6,speed:-0.118,weight:12}
    ]}
  ]}],
  ['nabroth',{name:'Nabroth',file:'nabroth-gear.glb',center:[0,1.92,.246],span:2.26,slots:[
    {key:'head',label:'Head',items:[
      {id:'plain',name:'Tarred brow'},
      {id:'plumes',name:'Oak leaves',hp:6,speed:0.12,weight:4},
      {id:'daywheel',name:'Fare crown',hp:-4,damage:5,speed:-0.06,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'unfastened',name:'Salt cloak'},
      {id:'silkmoth',name:'Oar blades',hp:-6,speed:0.27,weight:7},
      {id:'pavise',name:'Ferry rails',hp:23,speed:-0.21,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'unsealed',name:'Sleeves'},
      {id:'waxseal',name:'Acorn seals',damage:2,speed:0.05,weight:4},
      {id:'tideclock',name:'Toll purses',damage:6,speed:-0.12,weight:12}
    ]}
  ]}],
  ['orrabas',{name:'Orrabas',file:'orrabas-gear.glb',center:[0,1.51,.336],span:2.44,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Ram horns'},
      {id:'cord',name:'Shepherd cords',hp:5,damage:1,speed:0.123,weight:4},
      {id:'crook',name:'Horn crooks',hp:13,damage:2,speed:-0.104,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Matted fleece'},
      {id:'frost',name:'Ice combs',hp:8,speed:0.114,weight:7},
      {id:'knell',name:'Fold bells',hp:22,damage:1,speed:-0.174,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bare wrists'},
      {id:'knot',name:'Wool knots',hp:2,damage:3,speed:0.064,weight:4},
      {id:'name',name:'Name plates',hp:5,damage:6,speed:-0.139,weight:12}
    ]}
  ]}],
  ['cal_harrow',{name:'Cal Harrow',file:'cal-gear.glb',center:[0,1.635,.10],span:1.72,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Parted hair'},
      {id:'brine',name:'Brine rope',hp:4,speed:0.124,weight:4},
      {id:'salt',name:'Halite chaplet',hp:11,damage:2,speed:-0.093,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Salt coat'},
      {id:'sieve',name:'Reed sieves',hp:8,damage:1,speed:0.121,weight:7},
      {id:'pan',name:'Drying pans',hp:23,damage:1,speed:-0.182,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Rolled linen'},
      {id:'bag',name:'Salt sachets',hp:2,damage:3,speed:0.048,weight:3},
      {id:'scale',name:'Assay balances',hp:6,damage:6,speed:-0.128,weight:12}
    ]}
  ]}],
  ['iva_pell',{name:'Iva Pell',file:'iva-gear.glb',center:[0,1.64,.10],span:1.68,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Swept hair'},
      {id:'pin',name:'Ivory comb',hp:4,damage:1,speed:0.119,weight:4},
      {id:'seal',name:'Seal coronet',hp:12,damage:2,speed:-0.082,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Wool cape'},
      {id:'lace',name:'Swaddling lace',hp:9,speed:0.133,weight:7},
      {id:'names',name:'Six names',hp:22,damage:1,speed:-0.196,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Wool sleeves'},
      {id:'knot',name:'Cradle knots',hp:2,damage:3,speed:0.05,weight:3},
      {id:'copy',name:'Petition scrolls',hp:6,damage:6,speed:-0.113,weight:12}
    ]}
  ]}],
  ['the_lodger_in_brass',{name:'The Lodger in Brass',file:'lodger-gear.glb',center:[0,1.773,.188],span:1.75,slots:[
    {key:'head',label:'Horns',items:[
      {id:'bare',name:'Forked horns'},
      {id:'bolts',name:'Escutcheons',hp:5,speed:0.11,weight:4},
      {id:'latches',name:'Latch keys',hp:11,damage:2,speed:-0.073,weight:10}
    ]},
    {key:'shoulders',label:'Doorposts',items:[
      {id:'mantle',name:'Bare finials'},
      {id:'sill',name:'Peepholes',hp:8,damage:1,speed:0.138,weight:7},
      {id:'home',name:'House reliquaries',hp:23,damage:1,speed:-0.177,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bare wrists'},
      {id:'hook',name:'Hinge bolts',hp:2,damage:3,speed:0.049,weight:4},
      {id:'shut',name:'Deadbolts',hp:6,damage:6,speed:-0.143,weight:13}
    ]}
  ]}],
  ['vesca_shortcloth',{name:'Vesca Shortcloth',file:'vesca-gear.glb',center:[0,1.55,.14],span:1.79,slots:[
    {key:'head',label:'Halo',items:[
      {id:'bare',name:'Iron comb'},
      {id:'bobbin',name:'Shroud bobbin',hp:4,speed:0.134,weight:3},
      {id:'hours',name:'Hourglass finial',hp:11,damage:2,speed:-0.086,weight:10}
    ]},
    {key:'shoulders',label:'Knees',items:[
      {id:'mantle',name:'Mourning veils'},
      {id:'roses',name:'Blackwork roses',hp:9,damage:1,speed:0.122,weight:8},
      {id:'frame',name:'Grave frames',hp:24,damage:1,speed:-0.169,weight:24}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Frayed sleeves'},
      {id:'thread',name:'Linen winding',hp:2,damage:3,speed:0.061,weight:3},
      {id:'measure',name:'Folding rules',hp:5,damage:6,speed:-0.129,weight:12}
    ]}
  ]}],
  ['tess_fen',{name:'Tess Fen',file:'tess-gear.glb',center:[0,1.61,.122],span:1.69,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Gathered hair'},
      {id:'lace',name:'Grave ribbon',hp:4,speed:0.125,weight:3},
      {id:'bell',name:'Warning bells',hp:11,damage:2,speed:-0.079,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Black mantle'},
      {id:'moth',name:'Night moths',hp:8,damage:1,speed:0.123,weight:7},
      {id:'lid',name:'Willow lids',hp:24,damage:1,speed:-0.17,weight:24}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Gloves'},
      {id:'cord',name:'Name cords',hp:2,damage:3,speed:0.049,weight:4},
      {id:'lock',name:'Burial clasps',hp:5,damage:6,speed:-0.145,weight:12}
    ]}
  ]}],
  ['roan_drel',{name:'Roan Drel',file:'roan-gear.glb',center:[0,1.622,.102],span:1.72,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Wet hair'},
      {id:'shell',name:'River shell',hp:5,damage:1,speed:0.122,weight:4},
      {id:'echo',name:'Echo band',hp:11,damage:2,speed:-0.079,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Rush mantle'},
      {id:'float',name:'Listening floats',hp:8,speed:0.135,weight:7},
      {id:'spiral',name:'Silt shells',hp:23,damage:1,speed:-0.181,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Wet sleeves'},
      {id:'drops',name:'Dew beads',hp:2,damage:3,speed:0.053,weight:3},
      {id:'glass',name:'Ripple glass',hp:6,damage:6,speed:-0.135,weight:13}
    ]}
  ]}],
  ['mardek_twice_paid',{name:'Mardek Twice Paid',file:'mardek-gear.glb',center:[0,1.582,.156],span:2.078,slots:[
    {key:'head',label:'Horns',items:[
      {id:'bare',name:'Three horns'},
      {id:'clink',name:'Salt road bands',hp:4,speed:0.113,weight:3},
      {id:'toll',name:'Tooth crowns',hp:11,damage:2,speed:-0.092,weight:11}
    ]},
    {key:'shoulders',label:'Scales',items:[
      {id:'mantle',name:'Chipped teeth'},
      {id:'grain',name:'Salt counterweights',hp:8,damage:1,speed:0.135,weight:7},
      {id:'tooth',name:'Molar weights',hp:24,damage:1,speed:-0.192,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Folded cuffs'},
      {id:'coin',name:'Toll rings',hp:2,damage:3,speed:0.054,weight:4},
      {id:'phial',name:'Fever phials',hp:5,damage:6,speed:-0.122,weight:12}
    ]}
  ]}],
  ['orik_senn',{name:'Orik Senn',file:'orik-gear.glb',center:[0,1.611,.092],span:1.68,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Forge hair'},
      {id:'span',name:'Span gauge',hp:4,speed:0.126,weight:3},
      {id:'loupe',name:'Smith’s loupes',hp:12,damage:1,speed:-0.087,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Charcoal wool'},
      {id:'scale',name:'Graduated plates',hp:8,damage:1,speed:0.132,weight:7},
      {id:'square',name:'Folding squares',hp:23,damage:2,speed:-0.188,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Leather guards'},
      {id:'pins',name:'Pattern studs',hp:2,damage:3,speed:0.055,weight:4},
      {id:'bow',name:'Bow calipers',hp:5,damage:6,speed:-0.139,weight:12}
    ]}
  ]}],
  ['sava_quench',{name:'Sava Quench',file:'sava-gear.glb',center:[0,1.637,.118],span:1.66,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Swept hair'},
      {id:'steam',name:'Mist veil',hp:5,damage:1,speed:0.122,weight:4},
      {id:'salt',name:'Blue salt crown',hp:11,damage:2,speed:-0.079,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Waxed wool'},
      {id:'dish',name:'Copper basins',hp:8,speed:0.135,weight:7},
      {id:'basket',name:'Quench baskets',hp:23,damage:1,speed:-0.181,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Heat cloth'},
      {id:'tile',name:'Glaze tests',hp:2,damage:3,speed:0.053,weight:3},
      {id:'flask',name:'Cooling flasks',hp:6,damage:6,speed:-0.135,weight:13}
    ]}
  ]}],
  ['the_lord_of_the_minute',{name:'The Lord of the Minute',file:'minute-gear.glb',center:[0,1.555,.114],span:2.015,slots:[
    {key:'head',label:'Dial',items:[
      {id:'bare',name:'Sixty mouths'},
      {id:'noon',name:'Noon markers',hp:4,speed:0.113,weight:3},
      {id:'cage',name:'Bird cages',hp:11,damage:2,speed:-0.092,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Scarlet robe'},
      {id:'feather',name:'Flight feathers',hp:8,damage:1,speed:0.135,weight:7},
      {id:'bird',name:'Last swallows',hp:24,damage:1,speed:-0.192,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Sleeves'},
      {id:'chain',name:'Watch chains',hp:2,damage:3,speed:0.054,weight:4},
      {id:'clock',name:'Borrowed hours',hp:5,damage:6,speed:-0.122,weight:12}
    ]}
  ]}],
  ['tarn_widow',{name:'Tarn Widow',file:'tarn-gear.glb',center:[0,1.609,.091],span:1.72,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Forge hair'},
      {id:'duty',name:'Duty band',hp:4,speed:0.126,weight:3},
      {id:'keeper',name:'Keeper’s wreath',hp:12,damage:1,speed:-0.087,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Split mantle'},
      {id:'token',name:'Duty tokens',hp:8,damage:1,speed:0.132,weight:7},
      {id:'grate',name:'Grate shutters',hp:23,damage:2,speed:-0.188,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Gloves'},
      {id:'key',name:'Valve keys',hp:2,damage:3,speed:0.055,weight:4},
      {id:'wheel',name:'Widow wheels',hp:5,damage:6,speed:-0.139,weight:12}
    ]}
  ]}],
  ['mera_bolt',{name:'Mera Bolt',file:'merab-gear.glb',center:[0,1.637,.121],span:1.73,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Forge hair'},
      {id:'clasp',name:'Clamp band',hp:5,damage:1,speed:0.122,weight:4},
      {id:'plumb',name:'Plumb pendants',hp:11,damage:2,speed:-0.079,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Charcoal coat'},
      {id:'lines',name:'Measure chains',hp:8,speed:0.135,weight:7},
      {id:'block',name:'Pulley blocks',hp:23,damage:1,speed:-0.181,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Work cuffs'},
      {id:'nuts',name:'Brass fasteners',hp:2,damage:3,speed:0.053,weight:3},
      {id:'pawl',name:'Ratchet plates',hp:6,damage:6,speed:-0.135,weight:13}
    ]}
  ]}],
  ['kethran',{name:'Kethran',file:'kethran-gear.glb',center:[0,1.54,.092],span:2.074,slots:[
    {key:'head',label:'Yoke',items:[
      {id:'bare',name:'Passing yoke'},
      {id:'fare',name:'Toll seals',hp:4,speed:0.113,weight:3},
      {id:'gate',name:'Cart doors',hp:11,damage:2,speed:-0.092,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Bent shoulders'},
      {id:'wood',name:'Felloe guards',hp:8,damage:1,speed:0.135,weight:7},
      {id:'spoke',name:'Spoked wheels',hp:24,damage:1,speed:-0.192,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Reins'},
      {id:'cord',name:'Trace knots',hp:2,damage:3,speed:0.054,weight:4},
      {id:'knock',name:'Door knockers',hp:5,damage:6,speed:-0.122,weight:12}
    ]}
  ]}],
  ['dain_coal',{name:'Dain Coal',file:'dain-gear.glb',center:[0,1.612,.098],span:1.709,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Ash hair'},
      {id:'filter',name:'Mesh band',hp:4,speed:0.126,weight:3},
      {id:'hood',name:'Chimney cap',hp:12,damage:1,speed:-0.087,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Wool cape'},
      {id:'sieve',name:'Sifter plates',hp:8,damage:1,speed:0.132,weight:7},
      {id:'flue',name:'Flue guards',hp:23,damage:2,speed:-0.188,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Canvas wraps'},
      {id:'dust',name:'Filter pads',hp:2,damage:3,speed:0.055,weight:4},
      {id:'jar',name:'Dust jars',hp:5,damage:6,speed:-0.139,weight:12}
    ]}
  ]}],
  ['gatewarden_nhal',{name:'Nhal Without Shadow',file:'nhal-gear.glb',center:[0,1.664,.106],span:1.79,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Empty helm'},
      {id:'rain',name:'Rain channels',hp:5,damage:1,speed:0.122,weight:4},
      {id:'gate',name:'Mercy arch',hp:11,damage:2,speed:-0.079,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Verdigris plate'},
      {id:'tear',name:'Catch basins',hp:8,speed:0.135,weight:7},
      {id:'roof',name:'Gate roofs',hp:23,damage:1,speed:-0.181,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bracers'},
      {id:'link',name:'Token chains',hp:2,damage:3,speed:0.053,weight:3},
      {id:'ward',name:'Word locks',hp:6,damage:6,speed:-0.135,weight:13}
    ]}
  ]}],
  ['zaroth_the_gardener',{name:'Zaroth the Gardener',file:'zaroth-gear.glb',center:[0,1.558,.118],span:2.161,slots:[
    {key:'head',label:'Orchard',items:[
      {id:'bare',name:'Orchard'},
      {id:'bloom',name:'Thorn flowers',hp:4,speed:0.113,weight:3},
      {id:'fruit',name:'Iron fruit',hp:11,damage:2,speed:-0.092,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Garden mantle'},
      {id:'twig',name:'Graft bands',hp:8,damage:1,speed:0.135,weight:7},
      {id:'tree',name:'Quarry trees',hp:24,damage:1,speed:-0.192,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Joined palms'},
      {id:'seed',name:'Seed cuffs',hp:2,damage:3,speed:0.054,weight:4},
      {id:'stone',name:'Root stones',hp:5,damage:6,speed:-0.122,weight:12}
    ]}
  ]}],
  ['moira_quiet',{name:'Moira Quiet',file:'moira-gear.glb',center:[0,1.611,.09],span:1.642,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Archival braid'},
      {id:'ink',name:'Ink ribbon',hp:4,speed:0.126,weight:3},
      {id:'vow',name:'Three vows',hp:12,damage:1,speed:-0.087,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Wool mantle'},
      {id:'leaf',name:'Book leaves',hp:8,damage:1,speed:0.132,weight:7},
      {id:'stack',name:'Vow ledgers',hp:23,damage:2,speed:-0.188,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Gloves'},
      {id:'tip',name:'Pen nibs',hp:2,damage:3,speed:0.055,weight:4},
      {id:'seal',name:'Dry seals',hp:5,damage:6,speed:-0.139,weight:12}
    ]}
  ]}],
  ['seln_clause',{name:'Seln Clause',file:'seln-gear.glb',center:[0,1.628,.115],span:1.71,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Close hair'},
      {id:'blank',name:'Blank clause',hp:5,damage:1,speed:0.122,weight:4},
      {id:'bind',name:'Binding frame',hp:11,damage:2,speed:-0.079,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Court coat'},
      {id:'line',name:'Ledger cords',hp:8,speed:0.135,weight:7},
      {id:'rack',name:'Record racks',hp:23,damage:1,speed:-0.181,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Gloves'},
      {id:'rub',name:'Rubbing pads',hp:2,damage:3,speed:0.053,weight:3},
      {id:'case',name:'Archive cases',hp:6,damage:6,speed:-0.135,weight:13}
    ]}
  ]}],
  ['esh_of_the_last_amen',{name:'Esh of the Last Amen',file:'esh-gear.glb',center:[0,1.561,.122],span:2.134,slots:[
    {key:'head',label:'Fan',items:[
      {id:'bare',name:'Court fan'},
      {id:'reed',name:'Reed tips',hp:4,speed:0.113,weight:3},
      {id:'red',name:'Witness seals',hp:11,damage:2,speed:-0.092,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Gown'},
      {id:'fold',name:'Loose folds',hp:8,damage:1,speed:0.135,weight:7},
      {id:'script',name:'Writ fans',hp:24,damage:1,speed:-0.192,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Sleeves'},
      {id:'wax',name:'Wax buttons',hp:2,damage:3,speed:0.054,weight:4},
      {id:'plea',name:'Closed pleas',hp:5,damage:6,speed:-0.122,weight:12}
    ]}
  ]}],
  ['ferran_wheal',{name:'Ferran Wheal',file:'ferran-gear.glb',center:[0,1.569,.151],span:2.101,slots:[
    {key:'head',label:'Horns',items:[
      {id:'bare',name:'Horn boss'},
      {id:'brass',name:'Axle collars',hp:4,speed:0.126,weight:3},
      {id:'leaf',name:'Marriage leaves',hp:12,damage:1,speed:-0.087,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Smith’s apron'},
      {id:'oak',name:'Wheel rims',hp:8,damage:1,speed:0.132,weight:7},
      {id:'hub',name:'Hollow hubs',hp:23,damage:2,speed:-0.188,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Leather cuffs'},
      {id:'pin',name:'Axle pins',hp:2,damage:3,speed:0.055,weight:4},
      {id:'oil',name:'Oil squares',hp:5,damage:6,speed:-0.139,weight:12}
    ]}
  ]}],
  ['nelle_latchford',{name:'Nelle Latchford',file:'nelle-gear.glb',center:[0,1.632,.097],span:2.009,slots:[
    {key:'head',label:'Ears',items:[
      {id:'bare',name:'Pale ears'},
      {id:'ribbon',name:'Rose ribbons',hp:5,damage:1,speed:0.122,weight:4},
      {id:'ring',name:'Wedding rings',hp:11,damage:2,speed:-0.079,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Rose dress'},
      {id:'cup',name:'Tea cups',hp:8,speed:0.135,weight:7},
      {id:'stove',name:'Stove tiles',hp:23,damage:1,speed:-0.181,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'lace',name:'Kitchen lace',hp:2,damage:3,speed:0.053,weight:3},
      {id:'kettle',name:'Kettle charms',hp:6,damage:6,speed:-0.135,weight:13}
    ]}
  ]}],
  ['brother_iven',{name:'Brother Iven',file:'iven-gear.glb',center:[0,1.619,.122],span:1.685,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Infirmary dress'},
      {id:'linen',name:'Linen band',hp:4,speed:0.126,weight:3},
      {id:'chime',name:'Listening bells',hp:12,damage:1,speed:-0.087,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Wool cape'},
      {id:'roll',name:'Dressing rolls',hp:8,damage:1,speed:0.132,weight:7},
      {id:'bowl',name:'Wash bowls',hp:23,damage:2,speed:-0.188,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'pin',name:'Brass clips',hp:2,damage:3,speed:0.055,weight:4},
      {id:'case',name:'Medicine cases',hp:5,damage:6,speed:-0.139,weight:12}
    ]}
  ]}],
  ['aven_tongueless',{name:'Aven Tongueless',file:'aven-gear.glb',center:[0,1.632,.117],span:1.722,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Hood'},
      {id:'echo',name:'Echo cord',hp:5,damage:1,speed:0.122,weight:4},
      {id:'shut',name:'Closed arches',hp:11,damage:2,speed:-0.079,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Road coat'},
      {id:'mark',name:'Sign tabs',hp:8,speed:0.135,weight:7},
      {id:'slate',name:'Writing slates',hp:23,damage:1,speed:-0.181,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'loop',name:'Finger cords',hp:2,damage:3,speed:0.053,weight:3},
      {id:'stylus',name:'Stylus cases',hp:6,damage:6,speed:-0.135,weight:13}
    ]}
  ]}],
  ['batty_latchford',{name:'Batty Latchford',file:'batty-gear.glb',center:[0,1.575,.097],span:2.002,slots:[
    {key:'head',label:'Ears',items:[
      {id:'bare',name:'Baker’s cap'},
      {id:'flour',name:'Flour ties',hp:4,damage:1,speed:0.126,weight:3},
      {id:'seal',name:'Date seals',hp:12,damage:1,speed:-0.087,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Dust coat'},
      {id:'crust',name:'Wedding loaves',hp:8,speed:0.132,weight:7},
      {id:'oven',name:'Oven doors',hp:23,damage:2,speed:-0.188,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Oven mitts'},
      {id:'knot',name:'Apron knots',hp:2,damage:3,speed:0.055,weight:4},
      {id:'block',name:'Letter blocks',hp:5,damage:6,speed:-0.139,weight:12}
    ]}
  ]}],
  ['winna_chett',{name:'Winna Chett',file:'winna-gear.glb',center:[0,1.435,.107],span:1.911,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Linen hood'},
      {id:'bird',name:'Bone aigrette',hp:5,speed:0.122,weight:4},
      {id:'vow',name:'Bridal comb',hp:11,damage:2,speed:-0.079,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Grey mantle'},
      {id:'hem',name:'Hem rolls',hp:8,damage:1,speed:0.135,weight:7},
      {id:'seam',name:'Pillow seams',hp:23,damage:1,speed:-0.181,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Sleeves'},
      {id:'spool',name:'Spool pins',hp:2,damage:3,speed:0.053,weight:3},
      {id:'shear',name:'Sewing cases',hp:6,damage:6,speed:-0.135,weight:13}
    ]}
  ]}],
  ['joric_loam',{name:'Joric Loam',file:'joric-gear.glb',center:[0,1.532,.082],span:1.793,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Feather hood'},
      {id:'ash',name:'Soot comb',hp:3,damage:1,speed:0.133,weight:3},
      {id:'spark',name:'Spark guard',hp:10,damage:2,speed:-0.081,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Yellow sash'},
      {id:'tile',name:'Slate shingles',hp:7,damage:1,speed:0.144,weight:6},
      {id:'flue',name:'Chimney cowls',hp:23,damage:1,speed:-0.189,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'quill',name:'Witness quills',hp:3,damage:3,speed:0.053,weight:4},
      {id:'scrape',name:'Sweep brushes',hp:5,damage:6,speed:-0.129,weight:12}
    ]}
  ]}],
  ['alma_fenning',{name:'Alma Fenning',file:'fenning-gear.glb',center:[0,1.51,.101],span:1.827,slots:[
    {key:'head',label:'Ears',items:[
      {id:'bare',name:'Bare ears'},
      {id:'coin',name:'Board pennies',hp:5,speed:0.116,weight:4},
      {id:'crown',name:'Six streets',hp:12,damage:2,speed:-0.092,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Velvet collar'},
      {id:'purse',name:'Tally purses',hp:9,damage:1,speed:0.134,weight:7},
      {id:'bowl',name:'Shared bowls',hp:24,damage:1,speed:-0.184,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'dues',name:'Receipt rolls',hp:2,damage:3,speed:0.061,weight:3},
      {id:'spoon',name:'Silver spoons',hp:4,damage:6,speed:-0.14,weight:13}
    ]}
  ]}],
  ['griff_thatcham',{name:'Griff Thatcham',file:'griff-gear.glb',center:[0,1.457,.118],span:1.969,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Bare brow'},
      {id:'blue',name:'Guild knot',hp:5,damage:1,speed:0.107,weight:4},
      {id:'scale',name:'Bread balance',hp:13,damage:1,speed:-0.091,weight:12}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Silk stock'},
      {id:'lead',name:'Half weights',hp:8,speed:0.124,weight:7},
      {id:'pan',name:'Scales of office',hp:24,damage:1,speed:-0.188,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'twine',name:'Parcel cord',hp:2,damage:3,speed:0.057,weight:3},
      {id:'loaf',name:'Loaf stamps',hp:5,damage:6,speed:-0.134,weight:12}
    ]}
  ]}],
  ['arda_ducket',{name:'Arda Ducket',file:'arda-gear.glb',center:[0,1.416,.097],span:1.954,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Bare brow'},
      {id:'rush',name:'Bound rushes',hp:4,speed:0.121,weight:3},
      {id:'sluice',name:'Lower gates',hp:11,damage:2,speed:-0.086,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Mill smock'},
      {id:'sack',name:'Meal sacks',hp:9,damage:1,speed:0.127,weight:8},
      {id:'wheel',name:'Water wheels',hp:23,damage:1,speed:-0.193,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'rule',name:'Flood rules',hp:2,damage:3,speed:0.06,weight:3},
      {id:'cog',name:'Pawl wheels',hp:5,damage:6,speed:-0.137,weight:12}
    ]}
  ]}],
  ['noll_ducket',{name:'Noll Ducket',file:'ducket-gear.glb',center:[0,1.467,.112],span:1.884,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Damp curls'},
      {id:'splint',name:'Wood splints',hp:3,damage:1,speed:0.129,weight:3},
      {id:'jig',name:'Spoke jig',hp:10,damage:1,speed:-0.075,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Scarlet braces'},
      {id:'hook',name:'Timber hooks',hp:8,damage:1,speed:0.134,weight:7},
      {id:'beam',name:'Notched beams',hp:23,damage:2,speed:-0.192,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'ring',name:'Setting rings',hp:2,damage:3,speed:0.057,weight:3},
      {id:'gauge',name:'Spoke gauges',hp:5,damage:6,speed:-0.14,weight:13}
    ]}
  ]}],
  ['sarette_plash',{name:'Sarette Plash',file:'sarette-gear.glb',center:[0,1.412,.094],span:1.748,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Bare brow'},
      {id:'reed',name:'Barley braid',hp:5,speed:0.126,weight:3},
      {id:'vote',name:'River ballot',hp:12,damage:1,speed:-0.092,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Barley sack'},
      {id:'rush',name:'Reed sheaves',hp:8,speed:0.138,weight:7},
      {id:'deed',name:'Clay deeds',hp:23,damage:2,speed:-0.182,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'grain',name:'Grain tassels',hp:2,damage:4,speed:0.061,weight:4},
      {id:'seal',name:'Swan seals',hp:5,damage:6,speed:-0.139,weight:12}
    ]}
  ]}],
  ['hobb_yarroway',{name:'Hobb Yarroway',file:'yarroway-gear.glb',center:[0,1.562,.148],span:1.886,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Crest'},
      {id:'rust',name:'Ruff ties',hp:4,damage:1,speed:0.127,weight:4},
      {id:'duct',name:'Air manifold',hp:12,damage:2,speed:-0.085,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Oilskin'},
      {id:'hose',name:'Hose coils',hp:7,damage:1,speed:0.142,weight:6},
      {id:'stone',name:'Boundary stones',hp:23,damage:1,speed:-0.181,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'mark',name:'Tide marks',hp:3,damage:3,speed:0.053,weight:4},
      {id:'valve',name:'Brass valves',hp:5,damage:6,speed:-0.144,weight:12}
    ]}
  ]}],
  ['isca_peat',{name:'Isca Peat',file:'isca-gear.glb',center:[0,1.503,.108],span:1.811,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Bare brow'},
      {id:'rush',name:'Survey cord',hp:3,damage:1,speed:0.144,weight:3},
      {id:'arc',name:'Measuring arc',hp:11,damage:2,speed:-0.078,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Green coat'},
      {id:'map',name:'Summer charts',hp:8,speed:0.138,weight:7},
      {id:'bank',name:'Folding banks',hp:22,damage:2,speed:-0.179,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'knot',name:'Pace knots',hp:3,damage:3,speed:0.067,weight:3},
      {id:'line',name:'Line reels',hp:5,damage:6,speed:-0.135,weight:13}
    ]}
  ]}],
  ['kora_path',{name:'Kora Path',file:'kora-gear.glb',center:[0,1.528,.111],span:1.842,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Pinned hair'},
      {id:'whistle',name:'Road whistle',hp:4,damage:1,speed:0.132,weight:3},
      {id:'turn',name:'Wayside forks',hp:11,damage:2,speed:-0.084,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Road coat'},
      {id:'mark',name:'Trail stripes',hp:7,damage:1,speed:0.147,weight:7},
      {id:'sign',name:'Folding signs',hp:23,damage:1,speed:-0.189,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'lead',name:'Taming cords',hp:2,damage:3,speed:0.066,weight:3},
      {id:'heel',name:'Heel plates',hp:5,damage:6,speed:-0.134,weight:12}
    ]}
  ]}],
  ['marn_upland',{name:'Marn Upland',file:'marn-gear.glb',center:[0,1.531,.103],span:1.862,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Loose curls'},
      {id:'coal',name:'Warm stones',hp:5,damage:1,speed:0.116,weight:4},
      {id:'stack',name:'Cairn crown',hp:12,damage:2,speed:-0.094,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Cairn coat'},
      {id:'flake',name:'Shale scales',hp:8,speed:0.124,weight:7},
      {id:'grave',name:'Borrowed stones',hp:24,damage:1,speed:-0.194,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'name',name:'Name cords',hp:2,damage:3,speed:0.054,weight:3},
      {id:'heat',name:'Hearth cages',hp:5,damage:6,speed:-0.143,weight:13}
    ]}
  ]}],
  ['perris_hake',{name:'Perris Hake',file:'perris-gear.glb',center:[0,1.615,.166],span:1.926,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Black crest'},
      {id:'pen',name:'Crest pen',hp:4,damage:1,speed:0.124,weight:3},
      {id:'writ',name:'Brass writ',hp:12,damage:2,speed:-0.09,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Bailiff’s coat'},
      {id:'coin',name:'Water pennies',hp:8,damage:1,speed:0.133,weight:7},
      {id:'roll',name:'Rent books',hp:23,damage:1,speed:-0.188,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'rule',name:'Waterlines',hp:2,damage:3,speed:0.051,weight:4},
      {id:'lens',name:'Reading lenses',hp:5,damage:6,speed:-0.134,weight:12}
    ]}
  ]}],
  ['etty_glasswick',{name:'Etty Glasswick',file:'etty-gear.glb',center:[0,1.502,.112],span:1.873,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'White star'},
      {id:'coal',name:'Ember pins',hp:4,damage:1,speed:0.127,weight:3},
      {id:'fire',name:'Fire screen',hp:11,damage:1,speed:-0.085,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Hide bib'},
      {id:'bubbles',name:'Glass bubbles',hp:8,damage:1,speed:0.138,weight:7},
      {id:'voice',name:'Voice bottles',hp:23,damage:2,speed:-0.189,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'rod',name:'Glass canes',hp:2,damage:3,speed:0.059,weight:4},
      {id:'stamp',name:'Maker’s stamps',hp:5,damage:6,speed:-0.137,weight:13}
    ]}
  ]}],
  ['brant_glasswick',{name:'Brant Glasswick',file:'brant-gear.glb',center:[0,1.516,.118],span:1.898,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Summer coat'},
      {id:'drop',name:'Glass tears',hp:4,speed:0.123,weight:3},
      {id:'cut',name:'Cutter’s crown',hp:12,damage:2,speed:-0.091,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Fur mantle'},
      {id:'wool',name:'Padded cases',hp:8,damage:1,speed:0.132,weight:7},
      {id:'dozen',name:'First dozen',hp:23,damage:1,speed:-0.186,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'felt',name:'Felt slips',hp:2,damage:3,speed:0.057,weight:4},
      {id:'wheel',name:'Diamond wheels',hp:5,damage:6,speed:-0.136,weight:12}
    ]}
  ]}],
  ['kaia_whet',{name:'Kaia Whet',file:'kaia-gear.glb',center:[0,1.505,.142],span:1.949,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Bare crown'},
      {id:'wick',name:'Wet felt',hp:5,damage:1,speed:0.12,weight:4},
      {id:'arch',name:'Cooling arch',hp:12,damage:1,speed:-0.086,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Steam robe'},
      {id:'tile',name:'Hearth tiles',hp:8,speed:0.127,weight:7},
      {id:'cot',name:'Stone cradles',hp:24,damage:2,speed:-0.191,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Stone mitts'},
      {id:'ash',name:'Ash knots',hp:2,damage:3,speed:0.058,weight:3},
      {id:'glow',name:'Annealing hoops',hp:5,damage:6,speed:-0.14,weight:13}
    ]}
  ]}],
  ['iri_north',{name:'Iri North',file:'iri-gear.glb',center:[0,1.592,.096],span:1.722,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Swept hair'},
      {id:'glint',name:'Glasswood thread',hp:4,damage:1,speed:0.127,weight:3},
      {id:'arc',name:'Horizon quadrant',hp:11,damage:2,speed:-0.083,weight:11}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Travel coat'},
      {id:'atlas',name:'Folded routes',hp:8,speed:0.135,weight:7},
      {id:'meridian',name:'Mirror fans',hp:24,damage:1,speed:-0.197,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Gloves'},
      {id:'star',name:'Polar roses',hp:2,damage:3,speed:0.059,weight:4},
      {id:'orbit',name:'Twin orreries',hp:5,damage:6,speed:-0.133,weight:12}
    ]}
  ]}],
  ['netta_aster',{name:'Netta Aster',file:'netta-gear.glb',center:[0,1.614,.085],span:1.709,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Bound hair'},
      {id:'mute',name:'Quiet braid',hp:5,speed:0.118,weight:4},
      {id:'chime',name:'Bone bells',hp:12,damage:1,speed:-0.091,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'mantle',name:'Red scarf'},
      {id:'dust',name:'Intake tags',hp:7,damage:1,speed:0.143,weight:6},
      {id:'ark',name:'Votive cases',hp:23,damage:2,speed:-0.188,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Cuffs'},
      {id:'vent',name:'Vent covers',hp:3,damage:3,speed:0.064,weight:3},
      {id:'hush',name:'Bell mufflers',hp:5,damage:6,speed:-0.138,weight:13}
    ]}
  ]}],
  ['kell_oren',{name:'Kell Oren',file:'kell-gear.glb',center:[.01,1.407,.033],span:1.218,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Uncovered'},
      {id:'harvest',name:'Harvest hat',hp:5,speed:.09,weight:4},
      {id:'crown',name:'Gilt ear circlet',damage:3,hp:7,speed:-.03,weight:9}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'shirt',name:'Linen shirt'},
      {id:'sheaf',name:'Sheaf caps',hp:8,speed:.14,weight:6},
      {id:'granary',name:'Granary scales',hp:22,speed:-.19,weight:24}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bare wrists'},
      {id:'haycord',name:'Haycord wraps',damage:2,speed:.06,weight:3},
      {id:'tally',name:'Tally cuffs',damage:5,hp:5,speed:-.12,weight:13}
    ]}
  ]}],
  ['perrin_lark',{name:'Perrin Lark',file:'perrin-gear.glb',center:[0,1.378,.044],span:1.19,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Uncovered'},
      {id:'chalk',name:'Letterer’s cap',hp:3,speed:.11,weight:3},
      {id:'epitaph',name:'Epitaph band',hp:13,speed:-.04,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'shirt',name:'Rolled shirt'},
      {id:'tracing',name:'Tracing cloth',hp:6,speed:.19,weight:7},
      {id:'pediment',name:'Pediment plates',hp:19,damage:2,speed:-.21,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Bare wrists'},
      {id:'rule',name:'Measuring bands',damage:3,speed:.03,weight:4},
      {id:'type',name:'Type guards',damage:6,speed:-.13,weight:13}
    ]}
  ]}],
  ['joss_ell',{name:'Joss Ell',file:'joss-gear.glb',center:[0,1.298,-.018],span:1.157,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Uncovered'},
      {id:'oculus',name:'Glazier’s lenses',damage:2,speed:.07,weight:4},
      {id:'tracery',name:'Tracery crown',hp:11,damage:1,weight:9}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'scarf',name:'Folded scarf'},
      {id:'estuary',name:'Sea-glass scales',hp:7,speed:.16,weight:9},
      {id:'chapel',name:'Chapel lights',hp:22,speed:-.19,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'leather',name:'Work sleeves'},
      {id:'ripple',name:'Ripple cuffs',damage:3,hp:-3,weight:5},
      {id:'rosette',name:'Rose window guards',damage:6,speed:-.14,weight:12}
    ]}
  ]}],
  ['mavis_latch',{name:'Mavis Latch',file:'mavis-gear.glb',center:[.079,1.163,.034],span:.982,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Uncovered'},
      {id:'porter',name:'Porter’s cap',hp:7,speed:.08,weight:4},
      {id:'wardkey',name:'Master key circlet',hp:9,damage:3,speed:-.04,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'cloak',name:'Weathered cloak'},
      {id:'valance',name:'Fringed valances',hp:6,speed:.17,weight:6},
      {id:'keep',name:'Gatehouse plates',hp:23,speed:-.21,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Plain sleeves'},
      {id:'guest',name:'Guest ribbons',damage:2,hp:3,speed:.06,weight:3},
      {id:'knock',name:'Knocker cuffs',damage:6,hp:4,speed:-.14,weight:14}
    ]}
  ]}],
  ['halric_penn',{name:'Halric Penn',file:'halric-gear.glb',center:[.232,1.41,.077],span:1.115,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Uncovered'},
      {id:'courier',name:'Kingfisher cap',hp:4,speed:.09,weight:4},
      {id:'lockbox',name:'Lockbox helm',hp:11,damage:2,speed:-.04,weight:10}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'jacket',name:'Weathered jacket'},
      {id:'waxcloth',name:'Waxcloth capelets',hp:8,speed:.15,weight:7},
      {id:'letterplate',name:'Letter plates',hp:23,speed:-.22,weight:23}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'plain',name:'Plain sleeves'},
      {id:'dispatch',name:'Dispatch bands',damage:3,speed:.03,weight:4},
      {id:'sealpress',name:'Seal press cuffs',damage:6,speed:-.12,weight:12}
    ]}
  ]}],
  ['alma_tern',{name:'Alma Tern',file:'alma-gear.glb',center:[.05,1.36,0],span:1.08,slots:[
    {key:'head',label:'Head',items:[
      {id:'bare',name:'Uncovered'},
      {id:'prove',name:'Woad baker’s cap',hp:4,speed:.12,weight:3},
      {id:'lintel',name:'Keystone circlet',damage:3,hp:-5,weight:8}
    ]},
    {key:'shoulders',label:'Shoulders',items:[
      {id:'shirt',name:'Gathered shirt'},
      {id:'quilt',name:'Quilted leather',hp:8,speed:.08,weight:9},
      {id:'kiln',name:'Kiln tiles',hp:26,speed:-.18,weight:22}
    ]},
    {key:'wrists',label:'Wrists',items:[
      {id:'linen',name:'Rolled sleeves'},
      {id:'sift',name:'Sifter’s wraps',damage:2,speed:.04,weight:4},
      {id:'stoke',name:'Stoker’s cuffs',damage:6,speed:-.12,weight:13}
    ]}
  ]}]
]);

// These ceremonial fastenings come from the same travelling makers. Each
// wearer has separate socket measurements and retains their original attire.
const travellingSlots=[
  {key:'head',label:'Head',items:[
    {id:'plain',name:'Original headdress'},
    {id:'plumes',name:'Swift plumes',hp:6,speed:.12,weight:4},
    {id:'daywheel',name:'Wheel of noon',damage:5,hp:-4,speed:-.06,weight:10}
  ]},
  {key:'shoulders',label:'Shoulders',items:[
    {id:'unfastened',name:'Original shoulders'},
    {id:'silkmoth',name:'Silkmoth clasp',speed:.27,hp:-6,weight:7},
    {id:'pavise',name:'Procession scales',hp:23,speed:-.21,weight:22}
  ]},
  {key:'wrists',label:'Wrists',items:[
    {id:'unsealed',name:'Original sleeves'},
    {id:'waxseal',name:'Courier seal',damage:2,speed:.05,weight:4},
    {id:'tideclock',name:'Tide clock',damage:6,speed:-.12,weight:12}
  ]}
];
const enamels={
  'The Graven Road':0x438581,Hearthmere:0x348d79,Dunmire:0x88934a,Cinderward:0xc95732,'Hollow Abbey':0x8170ab,
  'Salt Waste Frontier':0x469ab7,'Veil Coast Frontier':0x3870a8,Gloamharbor:0x267677,
  'Hearthmere Underways':0xb16a45,'Graven March':0x984960
};
for(const [id,row] of Object.entries(sockets)){
  if(fittings.has(id))continue;
  fittings.set(id,{...row,local:id==='vesper-cant',file:'road-gear.glb',slots:travellingSlots,enamel:enamels[row.region]??0x357f80});
}

export function loadout(input,id=wardenId) {
  const {slots}=fittings.get(id)??fittings.get(wardenId);
  return Object.fromEntries(slots.map(({key,items})=>[
    key,items.find(item=>item.id===input?.[key])?.id ?? items[0].id
  ]));
}

export function bonuses(input,id=wardenId) {
  // A fighter with no fitted gear, such as a beast, gains nothing from gear.
  if(!fittings.has(id))return {hp:0,damage:0,speed:0,weight:0};
  const {slots}=fittings.get(id);
  const equipped=loadout(input,id), total={hp:0,damage:0,speed:0,weight:0};
  for(const {key,items} of slots){
    const item=items.find(item=>item.id===equipped[key]);
    for(const stat of Object.keys(total)) total[stat]+=item[stat]??0;
  }
  total.speed=Number(total.speed.toFixed(2));
  return total;
}

// Preserve pre-role saves for the Warden as player and the cast as
// opponents. An actor's other role gets a separate slot, including mirrors.
export const originalRole=id=>id===wardenId?'player':'enemy';
export const wardrobeKey=(id,role=originalRole(id))=>role===originalRole(id)?id:role+':'+id;
const storageKey=(id,role)=>'hollow-march:wardrobe:v1:'+wardrobeKey(id,role);
export function readGear(id,role){
  try { return loadout(JSON.parse(gameStorage().getItem(storageKey(id,role))),id); }
  catch { return loadout(null,id); }
}
export function saveGear(id,input,role){
  try { gameStorage().setItem(storageKey(id,role), JSON.stringify(loadout(input,id))); return true; }
  catch { return false; }
}
