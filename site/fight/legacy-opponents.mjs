// Authored encounters from the original cast and field guide. Only the reviewed
// model revision with a matching six-clip ledger can enter the opponent list.
// Each boss tier buys ten ordinary ranks, without drawing on the player's marks.
export const ranksPerTier=10;
export const legacyProfiles={
  the_long_father:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'The Long Father',region:'Smothered Kiln',
    training:{vigor:2,endurance:2,strength:3,resolve:3},viewHeight:3.9,
    move:[47, 2.89, 0, 3.88, 'The supports scrape together. Step aside as the muzzle splits.', .84],
    recovery:1.16
  },
  hush_ape:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Hush Ape',region:'Smothered Kiln',
    response:'Ears folded. Move out of the circle now!',
    move:[64, 2.92, 0, 2.32, 'Hold still. The ears track footsteps.', {radius:.72,engage:2.2,listenFrom:22/24,lockAt:45/24}],
    recovery:.95
  },
  sump_ox:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Sump Ox',region:'Smothered Kiln',
    finalOffset:.33,
    move:[53, 2.78, 29, 2.54, 'One glass horn fills and dips. Dodge toward the empty horn.', .84],
    recovery:.86
  },
  mother_ossua:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Mother Ossua',region:'Smothered Kiln',
    training:{vigor:2,endurance:1,resolve:3,focus:4},
    move:[43, 3.02, 0, 2.67, 'The water rises. Cross the line of the hand when the towel snaps.', .74],
    recovery:1.02
  },
  hearthworm:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Hearthworm',region:'Smothered Kiln',
    viewHeight:3.9, // The tapering tail rises over the head during the roll.
    move:[54, 3.08, -49, 1.708, 'Rows of white tiles glow in turn. Sidestep before the last lights.', .82],
    recovery:.87
  },
  maud_trefoil:{
    group:'register',catalog:'register',register:'pelt_court',name:'Maud Trefoil',region:'The Graven Road',
    move:[38, 2.19, 0, 2.04, 'A raised cuff draws the chain back. Dodge the swing of the wax pan.', .86],
    recovery:.73
  },
  vathriel:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Vathriel',region:'Smothered Kiln',
    training:{vigor:3,endurance:1,resolve:2,focus:4},
    viewHeight:4.06, // Keep the iron halo clear of the health bars.
    move:[46, 3.9, 0, 3.84, 'The raised palm cups an ear. Evade the burning script.', .59],
    recovery:.95
  },
  mirror_beetle:{
    group:'bestiary',name:'Mirror Beetle',region:'Salt Waste Frontier',
    move:[35, 2.59, 0, 1.39, 'The reflection dives first. Sidestep before the shell follows.', .62],
    recovery:.75
  },
  lacquer_centipede:{
    group:'bestiary',name:'Lacquer Centipede',region:'Hollow Abbey',
    move:[43, 2.88, -38, .488, 'The back arches and the feelers part. Step across the bite.', .5],
    recovery:.68
  },
  kiln_thrall:{
    group:'bestiary',name:'Kiln Thrall',region:'Cinderward',
    move:[49, 2.54, -22, 2.68, 'Slag glows overhead. Step aside and close in while the hammer sticks.', .56],
    recovery:1.1
  },
  plaster_finch:{
    group:'bestiary',name:'Plaster Finch',region:'Hearthmere',
    move:[43, 2.69, 0, 1.59, 'A white line appears beneath the beak. Move beyond the far end.', .6],
    recovery:.7
  },
  tick_wren:{
    group:'bestiary',name:'Tick Wren',region:'Cinderward',
    move:[27, 2.06, 0, 1.33, 'The key turns three times. Sidestep on the pause before the dive.', .58],
    recovery:.64
  },
  mist_hare:{
    group:'bestiary',name:'Mist Hare',region:'Veil Coast',
    move:[31, 2.56, 0, 1.63, 'The shadow lands first. Sidestep its outline and cross through the pale body.', .51],
    recovery:.71
  },
  winding_hare:{
    group:'bestiary',name:'Winding Hare',region:'Salt Waste Frontier',
    move:[34, 1.96, 0, 2.16, 'The clock hands meet. Step aside before the raised paw lands.', .63],
    recovery:.67
  },
  paten_tortoise:{
    group:'bestiary',name:'Paten Tortoise',region:'Veil Coast Frontier',
    move:[47, 2.97, 0, 1.94, 'The dishes tilt and the neck coils. Step clear before the snap.', .64],
    recovery:1.04
  },
  vellum_tortoise:{
    group:'bestiary',name:'Vellum Tortoise',region:'Hearthmere',
    move:[44, 2.177, 0, 1.43, 'The front plaque rattles. Circle toward the quiet plates.', .91],
    recovery:.93
  },
  veksa_nine_masks:{
    group:'bosses',catalog:'bestiary',name:'Veksa of the Nine Masks',region:'Dunmire',
    training:{vigor:2,dexterity:2,resolve:1,focus:5},
    move:[44, 3.58, 0, 3.22, 'The sceptre rises. Cross the gaze of the silent mask before the shards arrive.', .71],
    recovery:.96
  },
  mother_of_reeds:{
    group:'bosses',catalog:'bestiary',name:'Mother of Reeds',region:'Dunmire',
    training:{vigor:2,endurance:1,resolve:4,focus:3},
    move:[56, 2.87, -18, 2.86, 'The staff rises and roots circle your shadow. Step beyond the knot.', {radius:.76,engage:2.11}],
    recovery:1.12
  },
  writ_stag:{
    group:'bestiary',name:'Writ Stag',region:'Graven March',
    viewHeight:3.4,
    move:[56, 3.33, 44, 3.38, 'A bough drops one leaf. Cross behind it before the antlers sweep.', 1.14],
    recovery:1.01
  },
  shade_kite:{
    group:'bestiary',name:'Shade Kite',region:'Salt Waste',
    viewHeight:3.9,
    move:[48, 2.83, 0, 2, 'Light flashes on the ground. Walk out of the reflection before the dive.', {radius:.63,engage:2.2}],
    recovery:.94
  },
  falsewater_camel:{
    group:'bestiary',name:'Falsewater Camel',region:'Salt Waste',
    viewHeight:3.42, move:[57, 2.88, 16, 3.12, 'The pool starts to tip. Circle around the dry flank.', {radius:.66,engage:2.22}],
    recovery:1.08
  },
  gilt_lamprey:{
    group:'bestiary',name:'Gilt Lamprey',region:'Dunmire',
    move:[41, 2.74, 0, 1.96, 'The lamprey tugs at the cup. Sidestep the opening jaws.', .54],
    recovery:.86
  },
  grainshell:{
    group:'bestiary',name:'Grainshell',region:'Hollow Abbey',
    move:[39, 1.87, 55, .63, 'The dark grain drops into the neck. Cross behind the empty chamber.', .39],
    recovery:.69
  },
  drowned_deacon:{
    group:'bestiary',name:'Drowned Deacon',region:'Dunmire',
    move:[44, 2.75, 0, 2.36, 'The fish turn as one. Step aside before the halo breaks.', .51],
    recovery:1.04
  },
  halon_breck:{
    group:'register',catalog:'register',register:'pelt_court',name:'Halon Breck',region:'The Graven Road',
    move:[26, 1.57, 0, 1.86, 'The thimbles drop. Sidestep before the seal presses flat.', .48],
    recovery:.64
  },
  vessa_spurway:{
    group:'register',catalog:'register',register:'pelt_court',name:'Vessa Spurway',region:'The Graven Road',
    move:[54, 2.88, -11, 2.68, 'She lifts a nail. Cross the golden call when the trumpet touches her muzzle.', .52],
    recovery:.98
  },
  abbot_of_exact_words:{
    group:'bosses',catalog:'bestiary',name:'Abbot of Exact Words',region:'Hollow Abbey',
    training:{vigor:2,endurance:1,resolve:3,focus:4},
    move:[43, 2.73, 0, 2.36, 'Step on the amber OR to break the sentence, or dodge the last tile.', .56],
    recovery:1.02
  },
  oathless_scion:{
    group:'origins',catalog:'origins',name:'Oathless Scion',
    move:[34, 2.66, 0, 2.26, 'Sealed letters rise. Sidestep the red signet.', .59],
    recovery:.76
  },
  starved_seer:{
    group:'origins',catalog:'origins',name:'Starved Seer',
    move:[49, 2.58, 10, 2.33, 'Black glass covers one eye. Step beyond the violet eclipse.', .41],
    recovery:.97
  },
  pritch_glass:{
    group:'cast',name:'Pritch Glass',region:'Cinderward',
    move:[36, 2.32, 0, 1.92, 'The basket tilts. Sidestep the hook as it sweeps down.', .68],
    recovery:.85
  },
  vellin_the_unwritten:{
    group:'cast',name:'Vellin the Unwritten',region:'Graven March',
    move:[39, 2.51, 0, 2.22, 'A dotted line curls around the compass. Sidestep before it straightens.', .47],
    recovery:.92
  },
  dripping_marten:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Dripping Marten',region:'Smothered Kiln',
    move:[38, 2.30, -68, .94, 'The blue flame bends against the wind. Cross behind the burning tail.', .43],
    recovery:.66
  },
  bel_surn:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Bel Surn',region:'Smothered Kiln',
    training:{vigor:2,endurance:1,strength:1,resolve:3,focus:3},
    move:[51, 2.68, 0, 2.48, 'A blue taper rises over the bowl. Step away from the doorway before it fills.', .77],
    recovery:1.08
  },
  hobb_marr_shade_driver:{
    group:'cast',name:'Hobb Marr',region:'Hearthmere',
    move:[36, 2.07, 0, 2.12, 'The wheel rocks back. Sidestep before the axle comes forward.', .68],
    recovery:.85
  },
  minn_ash_public_route_witness:{
    group:'cast',name:'Minn Ash',region:'Nullstreet',
    move:[46, 2.21, 17, 2.24, 'The lantern lights. Step clear as the cord unwinds.', .51],
    recovery:.92
  },
  ferry_pike:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Ferry Pike',region:'Dunmire',
    move:[52, 2.83, 0, .989, 'Coins flash. Sidestep the bite and stay clear for the second splash.', .55],
    recovery:.66,grazes:[[39,.55]]
  },
  nabroth:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Nabroth',region:'Dunmire',
    training:{vigor:2,endurance:1,strength:1,resolve:3,focus:3},
    move:[47, 2.34, 0, 2.67, 'The toll hand closes. Sidestep before the prow drives forward.', .71],
    recovery:1.08
  },
  mara_wick:{
    group:'cast',name:'Mara Wick',region:'Hearthmere',
    opponentTraining:{vigor:2,resolve:3,endurance:1,focus:4},
    splitOffset:.93,
    move:[54, 2.88, 19, 3.04, 'The candles part. Walk between the amber bands into the bright path.', .49],
    recovery:1.06
  },
  iolan_reed:{
    group:'cast',name:'Iolan Reed',region:'Hearthmere',
    opponentTraining:{vigor:3,endurance:2,strength:2,resolve:3},
    move:[44, 3.15, 0, 2.68, 'The white wing folds over the acorn. Sidestep as his palm opens.', .52],
    recovery:1.06
  },
  torren_vale:{
    group:'cast',name:'Torren Vale',region:'Hearthmere',
    opponentTraining:{vigor:3,endurance:2,strength:2,resolve:3},
    move:[39, 2.55, 0, 1.90, 'Two short taps. Sidestep as the clapper rises overhead.', .58],
    recovery:1.06
  },
  arch_lumen_seraphel_orr:{
    group:'cast',name:'Arch-Lumen Seraphel Orr',region:'Hearthmere',
    opponentTraining:{vigor:2,resolve:3,endurance:1,focus:4},
    move:[44, 2.66, 0, 2.84, 'The rose turns. Sidestep as the palms close around the sun.', .54],
    recovery:1.06
  },
  nerin_veil:{
    group:'cast',name:'Nerin Veil',region:'Hearthmere',
    move:[41, 2.37, 0, 2.05, 'The wings open. Sidestep the golden stitch as the mask cries out.', .5],
    recovery:1.06
  },
  saint_vespera_second_shadow:{
    group:'cast',name:'Saint Vespera',region:'Hearthmere',
    grazes:[[38,.4]],
    move:[51, 2.73, -21, 3.18, 'The shadow opens the doors. Stay clear until the light follows.', .55],
    recovery:1.06
  },
  rasp_snail:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Rasp Snail',region:'Hearthmere',
    move:[41, 2.83, 0, 1.53, 'The spool winds tight. Step aside as the paper tears.', .42],
    recovery:.66
  },
  sahr_the_red:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Sahr the Red',region:'Hearthmere',
    training:{vigor:2,endurance:1,strength:1,resolve:3,focus:3},
    move:[53, 2.79, 0, 2.86, 'The quill meets the seal. Step aside before the paper unfolds.', .54],
    recovery:1.08
  },
  drowned_nave:{
    group:'bestiary',name:'Drowned Nave',region:'Dunmire',
    move:[45, 2.72, 0, 2.96, 'A buttress rises. Leave the dark bay before the roof lands.', {radius:.68, engage:2.04}],
    recovery:.98
  },
  font_bearer:{
    group:'bestiary',name:'Sunken Font-Bearer',region:'Dunmire',
    move:[49, 2.52, 0, 2.54, 'Clouds race across the basin. Step under the rim to avoid the downpour.', {radius:.67, engage:1.85}],
    recovery:.88
  },
  maela_voss:{
    group:'cast',name:'Maela Voss',region:'Hearthmere',
    move:[34, 2.30, 0, 2.25, 'The ledger opens. Sidestep before the burning signature appears.', .53],
    recovery:1.06
  },
  dessa_mirel:{
    group:'cast',name:'Dessa Mirel',region:'Hearthmere',
    move:[48, 2.50, -19, 2.23, 'The iron weight rises. Leave the mark before its imprint falls.', {radius:.54, engage:1.96}],
    recovery:1.06
  },
  choir_cicada:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Choir Cicada',region:'Hearthmere',
    cone:{start:.93,halfWidth:.30,engage:2.21},
    move:[43, 2.30, 0, 1.58, 'Two sacs swell in turn. Circle out of the dust when the first goes flat.', 1],
    recovery:.66
  },
  sister_orra:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Sister Orra',region:'Hearthmere',
    training:{vigor:1,endurance:2,strength:1,resolve:2,focus:4},
    grazes:[[39,.4]], response:'Keep clear until the second note fades.',
    move:[59, 2.85, 0, 3.22, 'The bellows open. Leave the lane for both notes.', .61],
    recovery:1.08
  },
  alda_rime:{
    group:'cast',name:'Alda Rime',region:'Hearthmere',
    move:[38, 2.2, 0, 2.27, 'Sidestep as the mallet rises to sound the hanging bars.', .53],
    recovery:1.06
  },
  edda_quill:{
    group:'cast',name:'Edda Quill',region:'Cinderward',
    cone:{start:.93,halfWidth:.3,engage:2.14},
    move:[52, 2.22, -29, 2.24, 'The dented shell swings forward. Move out of the spreading wave.', .97],
    recovery:1.06
  },
  oathstone_boar:{
    group:'bestiary',name:'Oathstone Boar',region:'Graven March',
    move:[39, 3.06, 0, 1.748, 'An oath glows under the tusks. Cross the line before the jaws close.', .55],
    recovery:1.06
  },
  pace_ox:{
    group:'bestiary',name:'Pace Ox',region:'Hearthmere Frontier',
    move:[47, 3.12, 0, 2.26, 'Four stones click. Step off the track between the second and third prints.', .74],
    recovery:1.06
  },
  oris_clegg:{
    group:'register',catalog:'register',register:'pelt_court',name:'Oris Clegg',region:'Graven March',
    move:[37, 2.4, 0, 2.38, 'His fists lift. Sidestep the loop of black rope.', .54],
    recovery:.88
  },
  dilla_crimp:{
    group:'register',catalog:'register',register:'pelt_court',name:'Dilla Crimp',region:'The Graven Road',
    move:[47, 2.52, 18, 1.76, 'Her tail curls overhead. Leave the circle before the embers land.', {radius:.55, engage:1.97}],
    recovery:.88
  },
  knell_crab:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Knell Crab',region:'Hearthmere',
    grazes:[[34,.4]], response:'Watch the second circle. Keep moving past the bronze claw.',
    move:[52, 2.86, 0, 1.284, 'The velvet claw taps. Leave the first circle before the bronze claw lands.', {radius:.67,engage:2.15,centers:[[-.25,2.19],[.37,2.10]]}],
    recovery:.66
  },
  gorath_of_the_glove:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Gorath of the Glove',region:'Hearthmere',
    training:{vigor:2,endurance:1,strength:1,resolve:3,focus:3},
    grazes:[[41,.4]], response:'The belfry answers. Keep clear of the lane.',
    move:[54, 2.72, 0, 3.15, 'His palm rises. Step out of the lane for two tolls.', .61],
    recovery:1.08
  },
  bram_caul:{
    group:'cast',name:'Bram Caul',region:'Graven March',
    move:[36, 2.46, 0, 2.33, 'The writs swing out. Sidestep the watch haft as the cloth lifts.', .55],
    recovery:1.06
  },
  olan_vey:{
    group:'cast',name:'Olan Vey',region:'Graven March',
    move:[50, 2.22, 0, 2.29, 'The plumb bob drops. Cross the line before the staff darts forward.', .4],
    recovery:1.06
  },
  pail_newt:{
    group:'bestiary',name:'Pail Newt',region:'Dunmire Frontier',
    move:[38, 2.34, 0, 2.02, 'The handle creaks. Move inside the swing to avoid the key.', {radius:.65,engage:1.69}],
    recovery:1.06
  },
  pall_courser:{
    group:'bestiary',name:'Pall Courser',region:'Hearthmere',
    move:[42, 2.76, 0, 2.767, 'The censer swings high. Step out of the ivory hoofprint.', {radius:.62,engage:2.14}],
    recovery:1.06
  },
  tithe_sow:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Tithe Sow',region:'Hearthmere',
    move:[39, 2.88, 0, 1.48, 'The mouths close from tail to snout. Dodge the rising ivory dish.', .55],
    recovery:.66
  },
  grandmother_grell:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Grandmother Grell',region:'Hearthmere',
    training:{vigor:3,endurance:2,strength:2,resolve:2,focus:1},
    move:[51, 2.38, 0, 3.13, 'The tray turns under her chin. Step aside before she offers the platter.', .54],
    recovery:1.08
  },
  avren_doss:{
    group:'cast',name:'Avren Doss',region:'Hearthmere',
    move:[40, 2.18, 0, 2.29, 'The scale tips. Sidestep the swinging counterweight.', .47],
    recovery:1.06
  },
  bera_claymother:{
    group:'cast',name:'Bera Claymother',region:'Hearthmere',
    move:[54, 2.77, -17, 2.12, 'She presses the clay level. Leave the marked circle before the earth rises.', {radius:.66,engage:2.11}],
    recovery:1.06
  },
  gloamfarer:{
    group:'origins',catalog:'origins',name:'Gloamfarer',
    move:[39, 2.79, 0, 2.31, 'The cloak flares. Sidestep the silver arc when the hand at the collar opens.', .42],
    recovery:.91
  },
  mire_physicker:{
    group:'origins',catalog:'origins',name:'Mire Physicker',
    move:[48, 2.83, 14, 2.33, 'The copper pack rises. Leave the circle before the green drop bursts.', {radius:.64,engage:2.19}],
    recovery:.91
  },
  grave_tithe_runner:{
    group:'origins',catalog:'origins',name:'Grave-Tithe Runner',
    move:[33, 1.99, 0, 2.21, 'The red seal lifts. Sidestep the hooked writ.', .47],
    recovery:.78
  },
  cinder_mason:{
    group:'origins',catalog:'origins',name:'Cinder Mason',
    move:[43, 2.01, -14, 2.31, 'A short tap sounds overhead. Step aside before the next blow.', .41],
    recovery:.78
  },
  pearl_lamprey:{
    group:'bestiary',name:'Pearl Lamprey',region:'Veil Coast',
    move:[34, 2.51, 0, 1.68, 'The reflection drains into one pearl. Leave the puddle before the mouth dives.', {radius:.57,engage:1.94}],
    recovery:.88
  },
  pearl_nautilus:{
    group:'bestiary',name:'Pearl Nautilus',region:'Veil Coast',
    move:[44, 2.68, 0, 2.244, 'The newest chamber flashes three times. Sidestep the paired lashes.', .50],
    recovery:.88
  },
  seam_eel:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Seam Eel',region:'Hearthmere',
    move:[41, 2.92, 0, 1.245, 'The eyes close in a wave. Cross out of the loop before the last eye shuts.', {radius:.76,engage:2.16}],
    recovery:.66
  },
  heth_ninefingers:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Heth Ninefingers',region:'Hearthmere',
    training:{vigor:1,endurance:1,dexterity:3,resolve:2,focus:3},
    move:[46, 2.67, 0, 2.97, 'The wheel turns. Sidestep the sweep of red thread.', .67],
    recovery:1.08
  },
  thorn_poacher:{
    group:'origins',catalog:'origins',name:'Thorn Poacher',
    move:[42, 2.83, 0, 2.28, 'The bow sweeps aside. Dodge the bramble when the amber seed flashes.', .49],
    recovery:.91
  },
  fenn_joryn:{
    group:'cast',region:'Hearthmere',name:'Fenn Joryn',
    move:[49, 2.11, 15, 2.24, 'He bows with the key held out. Step aside as he turns it.', .39],
    recovery:.91
  },
  flue_lynx:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Flue Lynx',region:'Hearthmere',
    finalOffset:.30,
    move:[39, 2.73, 0, 1.88, 'Follow the white square as it rolls through the smoke. The lynx springs to the other side.', .51],
    recovery:.66
  },
  avar_smoke:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Avar Smoke',region:'Hearthmere',
    training:{vigor:2,endurance:2,dexterity:1,resolve:2,focus:3},
    move:[49, 2.78, 0, 3.06, 'The brass weight rises between his flues. Sidestep before the soot rolls out.', .652],
    recovery:1.08
  },
  kett_sable:{
    group:'cast',name:'Kett Sable',region:'Hearthmere',
    move:[43, 2.58, 0, 2.18, 'The lantern dips across the account book. Sidestep the gold spark as it skids along the stones.', .57],
    recovery:1.06
  },
  neris_thorn:{
    group:'cast',name:'Neris Thorn',region:'Dunmire',
    move:[51, 2.56, 0, 2.29, 'The crook plants and the lantern rises. Move to one side of the four rings of light.', .89],
    recovery:1.06
  },
  gallows_peacock:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Gallows Peacock',region:'Hearthmere',
    move:[46, 2.54, 0, 2.82, 'The mirrors show the peck a heartbeat early. Step out of the reflected path.', .55],
    recovery:.66
  },
  dol_veyra:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Dol Veyra',region:'Hearthmere',
    training:{vigor:1,endurance:1,dexterity:2,resolve:2,focus:4},
    move:[52, 2.10, 0, 3.08, 'When the last eye closes, step out of the line of the glass.', .60],
    recovery:1.08
  },
  ysra_pell:{
    group:'cast',name:'Ysra Pell',region:'Dunmire',
    move:[46, 2.22, 0, 2.14, 'Watch the hand at the satchel. Step aside when the seeds fall to the stones.', .61],
    recovery:1.06
  },
  nima_reed:{
    group:'cast',name:'Nima Reed',region:'Dunmire',
    move:[38, 2.73, 0, 2.14, 'The loom tilts and the warp pulls tight. Dodge the woven bird as it leaves the star.', .46],
    recovery:1.06
  },
  snow_bellwether:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Snow Bellwether',region:'Hearthmere',
    move:[49, 3.40, 0, 2.18, 'Watch the middle legs kneel. Move behind the hind pair before the bell sheds its ice.', .63],
    recovery:.66
  },
  orrabas:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Orrabas',region:'Hearthmere',
    training:{vigor:2,endurance:2,strength:3,resolve:2,focus:1},
    move:[57, 2.68, 0, 3.42, 'Both knuckles plant. Leave the path of the ring as his skull dips.', .80],
    recovery:1.08
  },
  cal_harrow:{
    group:'cast',name:'Cal Harrow',region:'Dunmire',
    move:[42, 2.26, 0, 2.21, 'Cal rakes the sieve once. Get behind him before the pale salt fans out.', .83],
    recovery:1.06
  },
  iva_pell:{
    group:'cast',name:'Iva Pell',region:'Hearthmere',
    move:[56, 2.68, 0, 2.14, 'She traces the ivory knot with one hand. Step wide of the six paper leaves.', .68],
    recovery:1.06
  },
  jamb_lizard:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Jamb Lizard',region:'Hearthmere',
    move:[41, 2.28, 0, 0.37174, 'The toes turn out one after another. Back away before the tail sweeps the threshold.', .89],
    recovery:.66
  },
  the_lodger_in_brass:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'The Lodger in Brass',region:'Hearthmere',
    training:{vigor:1,endurance:1,dexterity:3,resolve:2,focus:3},
    move:[51, 2.39, 0, 3.28, 'He draws the finials to his chest. Dodge to either side as the doorposts swing up.', .62],
    recovery:1.08
  },
  pall_mole:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Pall Mole',region:'Hearthmere',
    move:[44, 2.98, 0, 1.30, 'Watch the ridge of linen. When it stops moving, slip sideways before the head breaks through.', .56],
    recovery:.66
  },
  vesca_shortcloth:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Vesca Shortcloth',region:'Hearthmere',
    training:{vigor:2,endurance:2,dexterity:2,resolve:1,focus:3},
    move:[54, 2.57, 0, 3.20, 'She gathers the cloth in her lap. Step aside when both hands rise.', .50],
    recovery:1.08
  },
  tess_fen:{
    group:'cast',name:'Tess Fen',region:'Dunmire',
    move:[44, 2.38, 0, 2.17, 'Tess lowers the case and raises her spade. Step aside before the burial stones rise.', .64],
    recovery:1.06
  },
  roan_drel:{
    group:'cast',name:'Roan Drel',region:'Dunmire',
    move:[52, 2.72, 0, 2.18, 'Watch the bowl while Roan listens to the shell. Dodge the current when he tips it.', .74],
    recovery:1.06
  },
  brine_camel:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Brine Camel',region:'Hearthmere',
    finalOffset:.41,
    move:[46, 2.54, 0, 2.62, 'A pillar sheds its salt. Circle away from the falling crust and the shoulder beneath it.', .72],
    recovery:.66
  },
  mardek_twice_paid:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Mardek Twice Paid',region:'Hearthmere',
    training:{vigor:2,endurance:2,strength:1,dexterity:2,resolve:1,focus:2},
    move:[53, 3.07, 0, 3.18, 'Watch the scales tilt. As his head goes back, step off the path of the gold tooth.', .46],
    recovery:1.08
  },
  orik_senn:{
    group:'cast',name:'Orik Senn',region:'Cinderward',
    move:[42, 2.62, 0, 2.22, 'The calipers open. Move behind Orik before the hammer fans sparks across the stones.', .77],
    recovery:1.06
  },
  sava_quench:{
    group:'cast',name:'Sava Quench',region:'Cinderward',
    move:[50, 2.89, 0, 2.18, 'Watch the basket rise. Step wide when Sava tips it and the steam rolls out.', .85],
    recovery:1.06
  },
  noon_shrike:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Noon Shrike',region:'Hearthmere',
    move:[39, 2.54, 0, 2.42, 'The red shadow shrinks to a point. Leave it when the tail feathers spread.', .45],
    recovery:.66
  },
  the_lord_of_the_minute:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'The Lord of the Minute',region:'Hearthmere',
    training:{vigor:1,endurance:1,dexterity:2,resolve:2,focus:4},
    move:[57, 2.90, 0, 3.21, 'He twists the clock hand. Step aside when the mouths open above him.', .49],
    recovery:1.08
  },
  tarn_widow:{
    group:'cast',name:'Tarn Widow',region:'Cinderward',
    move:[54, 3.02, 0, 2.20, 'The valve turns. Step wide of the furnace gates before Tarn pulls the lever.', .87],
    recovery:1.06
  },
  mera_bolt:{
    group:'cast',name:'Mera Bolt',region:'Cinderward',
    move:[38, 2.35, 0, 2.14, 'The jack comes loose. Step out of the path of the red scrap as the spanner falls.', .56],
    recovery:1.06
  },
  rut_hyena:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Rut Hyena',region:'Hearthmere',
    grazes:[[34,.4]], response:'Keep clear of the crossing. It doubles back.',
    move:[71, 2.20, 0, 1.56, 'Both ears spin. Leave the wheel rut and wait for the return pass before crossing.', .54],
    recovery:.66
  },
  kethran:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Kethran',region:'Hearthmere',
    training:{vigor:2,endurance:2,strength:2,dexterity:2,resolve:1,focus:1},
    move:[48, 2.68, 0, 3.15, 'The little devils crouch as the wheel rolls back. Step clear of the spokes.', .58],
    recovery:1.08
  },
  dain_coal:{
    group:'cast',name:'Dain Coal',region:'Cinderward',
    move:[46, 2.61, 0, 2.23, 'The mesh fills with embers. Move aside when the rod sweeps ash through the sieve.', .69],
    recovery:1.06
  },
  gatewarden_nhal:{
    group:'cast',name:'Nhal Without Shadow',region:'Hollow Abbey',
    move:[56, 3.13, 0, 2.33, 'Nhal raises the key. Step wide of the rain as it turns in the lock.', .79],
    recovery:1.06
  },
  briar_ibex:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Briar Ibex',region:'Hearthmere',
    splitOffset:.78, splitCue:'Both thorn lanes lock as the shoots appear.',
    move:[42, 2.53, 0, 2.48574, 'Red shoots run from the hooves. Stand between them as the horns sweep down.', .48],
    recovery:.66
  },
  zaroth_the_gardener:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Zaroth the Gardener',region:'Hearthmere',
    training:{vigor:1,endurance:1,dexterity:2,resolve:2,focus:4},
    move:[52, 2.57, 0, 3.24, 'He plants the ring in both palms. Step clear when his face blooms.', .63],
    recovery:1.08
  },
  moira_quiet:{
    group:'cast',name:'Moira Quiet',region:'Hollow Abbey',
    move:[50, 2.70, 0, 2.17, 'Moira opens the ledger. Sidestep the flight of seals when the dividers flick.', .66],
    recovery:1.06
  },
  seln_clause:{
    group:'cast',name:'Seln Clause',region:'Hollow Abbey',
    move:[48, 2.95, 0, 2.25, 'The staff stands upright. Clear the iron brackets before Seln snaps the case shut.', .74],
    recovery:1.06
  },
  vellum_wolf:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Vellum Wolf',region:'Smothered Kiln',
    move:[45, 2.75, 0, 1.94, 'The paper throat swells. Move off the line of the red tongue before the wolf exhales.', .52],
    recovery:.66
  },
  esh_of_the_last_amen:{
    group:'bosses',catalog:'register',register:'ninth_hour',name:'Esh of the Last Word',region:'Smothered Kiln',
    training:{vigor:1,endurance:1,dexterity:2,resolve:2,focus:4},
    move:[43, 2.44, 0, 3.22, 'Watch the scroll. Step aside as the paper unrolls toward you.', .56],
    recovery:1.08
  },
  ferran_wheal:{
    group:'register',catalog:'register',register:'pelt_court',name:'Ferran Wheal',region:'The Graven Road',
    move:[44, 2.53, 0, 2.19, 'Ferran tips the oil bottle. Leave the splash before the marriage leaves rise in a ring.', .53],
    recovery:1.04
  },
  nelle_latchford:{
    group:'register',catalog:'register',register:'pelt_court',name:'Nelle Latchford',region:'Hearthmere',
    move:[47, 1.70, 0, 2.16, 'Watch the kettle swing back. Step out of reach as the handle turns.', .57],
    recovery:1.04
  },
  brother_iven:{
    group:'cast',name:'Brother Iven',region:'Hollow Abbey',
    move:[52, 2.61, 0, 2.16, 'Iven opens his palm. Slip to one side before the bandages spiral out.', .64],
    recovery:1.06
  },
  aven_tongueless:{
    group:'cast',name:'Aven Tongueless',region:'Hollow Abbey',
    move:[44, 3.01, 0, 2.19, 'Aven turns his palm outward. Move wide when five dark echoes break from the fingers.', .73],
    recovery:1.06
  },
  batty_latchford:{
    group:'register',catalog:'register',register:'pelt_court',name:'Batty Latchford',region:'Hearthmere',
    move:[50, 1.95, 0, 2.16, 'Watch the broad end of the bread peel. Step aside as Batty tips it forward.', .57],
    recovery:1.04
  },
  winna_chett:{
    group:'register',catalog:'register',register:'pelt_court',name:'Winna Chett',region:'Hearthmere',
    move:[47, 2.96, 0, 1.96, 'Threads slip from the pillow seams. Move wide before the veil closes.', .47],
    recovery:1.04
  },
  joric_loam:{
    group:'register',catalog:'register',register:'pelt_court',name:'Joric Loam',region:'Hearthmere',
    move:[49, 2.61, 0, 1.948, 'The chimney brush opens twice. Get behind Joric before the soot sweeps across the yard.', .69],
    recovery:1.04
  },
  alma_fenning:{
    group:'register',catalog:'register',register:'pelt_court',name:'Alma Fenning',region:'Hearthmere',
    move:[49, 1.63, 0, 2.14, 'The purse swings out. Step away before the sling snaps forward.', .51],
    recovery:1.04
  },
  griff_thatcham:{
    group:'register',catalog:'register',register:'pelt_court',name:'Griff Thatcham',region:'Hearthmere',
    move:[43, 2.55, 0, 1.89, 'Griff lifts the scales. Step aside before the bronze pans clash.', .53],
    recovery:1.04
  },
  arda_ducket:{
    group:'register',catalog:'register',register:'pelt_court',name:'Arda Ducket',region:'Sluice Chapel',
    move:[44, 1.78, 0, 2.14, 'Arda levels the mill rule. Step off its line as she reaches forward.', .54],
    recovery:1.04
  },
  noll_ducket:{
    group:'register',catalog:'register',register:'pelt_court',name:'Noll Ducket',region:'Sluice Chapel',
    move:[42, 2.16, 0, 2.14, 'Watch the tail rise. Move wide of the shavings when it hits the water.', .61],
    recovery:1.04
  },
  sarette_plash:{
    group:'register',catalog:'register',register:'pelt_court',name:'Sarette Plash',region:'Dunmire',
    move:[42, 1.85, 0, 2.20, 'The clay tablet tilts upright. Step back before Sarette shoves it forward.', .62],
    recovery:1.04
  },
  hobb_yarroway:{
    group:'register',catalog:'register',register:'pelt_court',name:'Hobb Yarroway',region:'Sluice Chapel',
    move:[46, 3.07, 0, 2.14, 'The hose straightens under its weight. Step aside before the foam rushes out.', .51],
    recovery:1.04
  },
  isca_peat:{
    group:'register',catalog:'register',register:'pelt_court',name:'Isca Peat',region:'Dunmire',
    move:[46, 2.14, 0, 2.14, 'Isca draws the measuring cord taut. Slip past the loose end when it snaps forward.', .48],
    recovery:1.04
  },
  kora_path:{
    group:'cast',name:'Kora Path',region:'Graven March',
    move:[44, 2.28, 0, 2.14, 'The staff touches down. Move off the path taking shape at your feet.', .61],
    recovery:1.06
  },
  marn_upland:{
    group:'cast',name:'Marn Upland',region:'Graven March',
    move:[52, 2.18, 0, 2.17, 'Heat gathers in the stone. Step clear before the shimmer reaches you.', .56],
    recovery:1.06
  },
  perris_hake:{
    group:'register',catalog:'register',register:'pelt_court',name:'Perris Hake',region:'Sluice Chapel',
    move:[51, 2.75, 0, 2.23, 'The rent book opens. Step wide of the rising water as the pages fan out.', .69],
    recovery:1.04
  },
  etty_glasswick:{
    group:'register',catalog:'register',register:'pelt_court',name:'Etty Glasswick',region:'Ember Gate',
    move:[43, 2.55, 0, 2.22, 'Etty sights along the blowpipe. Move aside as the tip comes forward.', .46],
    recovery:1.04
  },
  merrit_knoxall:{
    group:'register',catalog:'register',register:'pelt_court',name:'Merrit Knoxall',region:'Smothered Kiln',
    move:[41, 2.68, 0, 2.22, 'His throat swells blue as the boards open. Slip to the side when the nozzle dips.', .44],
    recovery:1.18
  },
  sime_brockden:{
    group:'register',catalog:'register',register:'pelt_court',name:'Sime Brockden',region:'Hollow Abbey',
    move:[38, 1.99, 0, 2.12, 'Sime hugs the parcel close. Sidestep the thrust before the paper lifts.', .53],
    recovery:1.04
  },
  reva_sinter:{
    group:'register',catalog:'register',register:'pelt_court',name:'Reva Sinter',region:'Cinderward',
    move:[42,2.57,0,2.08,'Sparks rise from the cup. Cross the stream before the milk strikes.',.51],
    recovery:.94
  },
  dolly_warmwell:{
    group:'register',catalog:'register',register:'mile_widows',name:'Dolly Warmwell',region:'The Graven Road',
    move:[45, 1.94, 0, 2.24, 'Dolly draws the broth to her heart. Step aside before she presses the hot bowl forward.', .59],
    recovery:.98
  },
  ulla_spadeley:{
    group:'register',catalog:'register',register:'root_choir',name:'Ulla Spadeley',region:'Hearthmere Underways',
    move:[38, 2.30, 0, 2.12, 'Ulla lifts her pear and draws the horn spade back. Step across the amber furrow before it strikes.', .56],
    recovery:1.04
  },
  avice_quoin:{
    group:'register',catalog:'register',register:'brass_ward',name:'Avice Quoin',region:'Cinderward',
    grazes:[[42,.26],[50,.33]],
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:2,focus:1},
    move:[58,2.139,0,2.566,'She raises a finger. Sidestep the three signing hands.',{radius:.45,engage:1.689,centers:[[-.396,1.689],[0,1.689],[.396,1.689]]}],
    recovery:1.125
  },
  hesk_runnel:{
    group:'register',catalog:'register',register:'brass_ward',name:'Hesk Runnel',region:'Cinderward',
    opponentTraining:{vigor:3,endurance:3,strength:2,resolve:2},
    move:[50,1.72,0,2.275,'The pumps sigh before the needle jumps. Follow the gauge hand away from the clamp.',.56],
    recovery:1.07
  },
  vexen_orris:{
    group:'register',catalog:'register',register:'black_signal',name:'Vexen Orris',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:1,endurance:1,dexterity:2,resolve:2,focus:4},
    move:[42,2.013,0,2.359,'Seven mouths open in sequence. Break sideways as the last voice joins the chord.',.58],
    recovery:1.05
  },
  sethra_flux:{
    group:'register',catalog:'register',register:'black_signal',name:'Sethra Flux',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:1,endurance:2,dexterity:3,resolve:1,focus:3},
    move:[49,3.439,0,2.606,'Sethra raises the vial. Leave the line of her open palm before the pulse escapes.',.57],
    recovery:1.09
  },
  linny_ternock:{
    group:'register',catalog:'register',register:'brass_ward',name:'Linny Ternock',region:'Cinderward',
    opponentTraining:{vigor:1,endurance:2,dexterity:4,resolve:2,focus:1},
    move:[49,1.91,0,1.732,'The spool turns backwards as Linny lifts her hook. Slip past the empty sleeve on the downswing.',.8167],
    recovery:1.14
  },
  bardel_pith:{
    group:'register',catalog:'register',register:'brass_ward',name:'Bardel Pith',region:'Cinderward',
    opponentTraining:{vigor:2,endurance:4,strength:3,resolve:1},
    move:[49,1.968,0,2.084,'The bell swings back when the brass knees fold. Step aside before the block sweeps level.',.58],
    recovery:1.23
  },
  marrit_anvil:{
    group:'register',catalog:'register',register:'brass_ward',name:'Marrit Anvil',region:'Cinderward',
    opponentTraining:{vigor:2,endurance:1,strength:4,dexterity:2,resolve:1},
    move:[49,2.51,0,2.151,'When both pincers open, step clear of the rising hand.',{radius:0.442,engage:2.068}],
    recovery:1.28
  },
  cyr_malvek:{
    group:'register',catalog:'register',register:'black_signal',name:'Cyr Malvek',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:3,endurance:1,strength:1,resolve:3,focus:2},
    move:[50,1.623,0,2.082,'Follow the face in the salt pane.',.411],
    recovery:1.23
  },
  vira_axil:{
    group:'register',catalog:'register',register:'black_signal',name:'Vira Axil',region:'Mirror-Salt Waste',
    opponentTraining:{endurance:1,dexterity:4,resolve:2,focus:3},
    move:[48,2.59,0,2.108,'Six fingers rise. Circle beyond the last string before the pale hands close.',.53],
    recovery:1.21
  },
  iven_coil:{
    group:'register',catalog:'register',register:'black_signal',name:'Iven Coil',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:1,endurance:1,dexterity:1,resolve:3,focus:4},
    move:[63,2.463,0,2.278,'The mouths open in chorus. Circle toward the high crozier as the blue censer swings out.',{radius:0.706,engage:1.757,centers:[[0.014,1.757]]}],
    recovery:1.799
  },
  arthur_pennel:{
    group:'register',catalog:'register',register:'drowned_pilots',name:'Arthur Pennel',region:'Gloamharbor',
    opponentTraining:{vigor:1,endurance:3,strength:2,dexterity:2,resolve:2},
    move:[49,2.81,0,1.651,'The first mate takes one breath. Step off the line of the bell before the call reaches you.',.817],
    recovery:1.25
  },
  minda_lap:{
    group:'register',catalog:'register',register:'rime_watch',name:'Minda Lap',region:'Veil Coast Frontier',
    opponentTraining:{vigor:3,endurance:2,strength:1,resolve:2,focus:2},
    move:[49,2.204,0,2.124,'Her light rises as the boots swing out. Leave the beam before she turns it inland.',.58],
    recovery:1.23
  },
  berm_collet:{
    group:'register',catalog:'register',register:'white_wells',name:'Berm Collet',region:'Salt Waste Frontier',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:3,focus:4},
    move:[45,2.438,0,2.188,'When he sights along the rod, step off the line.',{radius:0.341,engage:2.097}],
    recovery:1.24
  },
  willow_quay:{
    group:'register',catalog:'register',register:'tide_mothers',name:'Willow Quay',region:'Veil Coast',
    opponentTraining:{vigor:1,endurance:2,dexterity:4,resolve:1,focus:2},
    move:[50,1.529,0,2.393,'Watch the comb pull the wake forward.',.411],
    recovery:1.23
  },
  polly_ven:{
    group:'register',catalog:'register',register:'brine_caravan',name:'Polly Ven',region:'Salt Waste',
    opponentTraining:{endurance:2,dexterity:2,resolve:3,focus:3},
    move:[48,2.63,0,2.031,'Polly takes a breath and lifts her chin. Step across the bright note before it rings.',.53],
    recovery:1.16
  },
  elsa_mink:{
    group:'register',catalog:'register',register:'glass_witnesses',name:'Elsa Mink',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:2,strength:1,dexterity:1,resolve:4,focus:2},
    move:[63,1.834,0,2.117,'Look for her thumb to lock over the last finger and slip past the open palm.',{radius:0.643,engage:1.191,centers:[[-0.189,1.191]]}],
    recovery:1.677
  },
  matty_wickes:{
    group:'register',catalog:'register',register:'fen_post',name:'Matty Wickes',region:'Warden Reed',
    opponentTraining:{vigor:2,endurance:2,dexterity:2,resolve:1,focus:3},
    move:[47,2.81,0,1.994,'Matty counts three drops into the cup. Step sideways as his wrist tips the first one out.',.7833],
    recovery:1.22
  },
  orlo_fenwick:{
    group:'register',catalog:'register',register:'penny_mourners',name:'Orlo Fenwick',region:'Cairnmarket',
    opponentTraining:{vigor:2,endurance:1,strength:2,dexterity:3,resolve:2},
    move:[49,2.264,0,2.109,'The usher raises the empty seat. Dodge the wet paw mark when the candle bends.',.58],
    recovery:1.23
  },
  bolette_venn:{
    group:'register',catalog:'register',register:'bitter_guard',name:'Bolette Venn',region:'Salt Watch',
    opponentTraining:{vigor:2,endurance:1,dexterity:1,resolve:4,focus:2},
    move:[54,2.573,0,2.269,'Follow the pale sample and leave its landing point.',{radius:0.379,engage:2.194}],
    recovery:1.19
  },
  pello_march:{
    group:'register',catalog:'register',register:'ash_porters',name:'Pello March',region:'Ember Gate',
    opponentTraining:{vigor:1,endurance:4,strength:3,dexterity:1,focus:1},
    move:[50,2.096,0,2.421,'Watch his eyes leave the birthday card.',.411],
    recovery:1.23
  },
  len_hodges:{
    group:'register',catalog:'register',register:'lock_brethren',name:'Len Hodges',region:'Sluice Chapel',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:4,resolve:1,focus:1},
    move:[48,2.55,0,1.974,'The hinges sing as the door turns. Slip past the open edge before the ring falls.',.55],
    recovery:1.23
  },
  bel_crowfoot:{
    group:'register',catalog:'register',register:'pale_assize',name:'Bel Crowfoot',region:'Pale Measure',
    opponentTraining:{vigor:3,endurance:1,strength:4,resolve:2},
    move:[67,2.418,0,2.396,'Slip past the swinging purse when the heel of the loaf rises above her shoulder.',{radius:0.702,engage:1.716,centers:[[-0.073,1.716]]}],
    recovery:1.677
  },
  burnie_vell:{
    group:'register',catalog:'register',register:'chain_divers',name:'Burnie Vell',region:'Anchor Field',
    opponentTraining:{vigor:3,endurance:2,strength:3,dexterity:1,focus:1},
    move:[48,2.81,0,1.955,'The cook draws his ladle past his shoulder. Step outside the fan of boiling broth.',.8],
    recovery:1.26
  },
  amon_pleat:{
    group:'register',catalog:'register',register:'cinder_vigil',name:'Amon Pleat',region:'Smothered Kiln',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:4,resolve:1,focus:1},
    move:[49,2.124,0,2.081,'The tattooed hand closes as the card crosses his chest. Leave the line when his fingers spread.',.58],
    recovery:1.23
  },
  altan_beech:{
    group:'register',catalog:'register',register:'noon_exiles',name:'Altan Beech',region:'White Meridian',
    grazes:[[31,.26],[39,.33]],
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:2,resolve:4},
    move:[47,2.72,0,2.14,'Step across the toll line before the last branch rises.',{radius:0.457,engage:1.878,centers:[[0,1.493],[0,1.878],[0,2.263]]}],
    recovery:1.33
  },
  jonquil_berrin:{
    group:'register',catalog:'register',register:'root_choir',name:'Jonquil Berrin',region:'Hearthmere Underways',
    opponentTraining:{vigor:2,endurance:2,dexterity:1,resolve:2,focus:3},
    move:[50,1.649,0,2.372,'Count the six voices before the tree bows down.',.411],
    recovery:1.23
  },
  selda_ditch:{
    group:'register',catalog:'register',register:'mile_widows',name:'Selda Ditch',region:'The Graven Road',
    opponentTraining:{vigor:1,endurance:1,dexterity:2,resolve:3,focus:3},
    move:[48,2.47,0,2.145,'Selda calls a name over the tureen. Pass the broken rim before the steam answers.',.56],
    recovery:1.29
  },
  gwen_skerry:{
    group:'register',catalog:'register',register:'drowned_pilots',name:'Gwen Skerry',region:'Gloamharbor',
    opponentTraining:{endurance:3,strength:1,dexterity:3,resolve:1,focus:2},
    move:[69,2.400,0,2.191,'Count the four rows. When the last slides across, slip behind the hanging bell.',{radius:0.637,engage:1.763,centers:[[-0.346,1.763]]}],
    recovery:1.677
  },
  petrel_wick:{
    group:'register',catalog:'register',register:'rime_watch',name:'Petrel Wick',region:'Veil Coast Frontier',
    opponentTraining:{vigor:1,endurance:1,dexterity:1,resolve:3,focus:4},
    move:[46,2.81,0,1.968,'The sounding line swings out and three notes travel down the shoal. Step across her line of sight on the first note.',.767],
    recovery:1.24
  },
  ronnet_try:{
    group:'register',catalog:'register',register:'white_wells',name:'Ronnet Try',region:'Salt Waste Frontier',
    opponentTraining:{vigor:3,endurance:2,strength:4,dexterity:1},
    move:[49,2.211,0,2.144,'The bucket rocks away from the road. Dodge the white stone when the carter opens his palm.',.58],
    recovery:1.23
  },
  osse_bellam:{
    group:'register',catalog:'register',register:'tide_mothers',name:'Osse Bellam',region:'Veil Coast',
    grazes:[[41,.39]],
    opponentTraining:{vigor:2,endurance:3,strength:1,dexterity:1,resolve:2,focus:1},
    move:[53,2.374,0,2.118,'When his scroll unrolls, slip past both open palms.',{radius:0.426,engage:1.948,centers:[[-.302,1.948],[.302,1.948]]}],
    recovery:1.271
  },
  yule_appen:{
    group:'register',catalog:'register',register:'brine_caravan',name:'Yule Appen',region:'Salt Waste',
    opponentTraining:{vigor:1,endurance:2,strength:3,dexterity:3,resolve:1},
    move:[50,1.280,0,2.072,'Follow the higher stick on the third beat.',.411],
    recovery:1.23
  },
  pavel_keat:{
    group:'register',catalog:'register',register:'glass_witnesses',name:'Pavel Keat',region:'Mirror-Salt Waste',
    opponentTraining:{endurance:1,dexterity:4,resolve:2,focus:3},
    move:[48,2.42,0,1.546,'Pavel copies a gesture in the air. Step aside before the ink dries on the raised hand.',.45],
    recovery:1.03
  },
  petra_doff:{
    group:'register',catalog:'register',register:'fen_post',name:'Petra Doff',region:'Warden Reed',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:2,resolve:2,focus:3},
    move:[72,2.823,0,2.176,'Watch the dipping rim. Leave the path of the amber thread before it snaps forward.',{radius:0.771,engage:2.052,centers:[[0.042,2.052]]}],
    recovery:1.677
  },
  sidra_weft:{
    group:'register',catalog:'register',register:'penny_mourners',name:'Sidra Weft',region:'Cairnmarket',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:4,resolve:2},
    move:[55,2.84,0,1.979,'Sidra draws her lamp behind the woven seat. Slip to the side when a face appears in the cane.',.917],
    recovery:1.32
  },
  neris_cade:{
    group:'register',catalog:'register',register:'bitter_guard',name:'Neris Cade',region:'Salt Watch',
    opponentTraining:{vigor:2,endurance:2,strength:3,resolve:2,focus:1},
    move:[49,2.137,0,2.127,'The chain goes slack and the skimmer tilts back. Sidestep the spray before the brine turns cloudy.',.58],
    recovery:1.23
  },
  lysa_odd:{
    group:'register',catalog:'register',register:'ash_porters',name:'Lysa Odd',region:'Ember Gate',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:2,resolve:3,focus:1},
    move:[46,2.59,0,2.176,'The cane draws an arch. Leave its threshold before it closes.',{radius:0.473,engage:2.117}],
    recovery:1.237
  },
  kiva_meade:{
    group:'register',catalog:'register',register:'lock_brethren',name:'Kiva Meade',region:'Sluice Chapel',
    opponentTraining:{vigor:1,endurance:2,dexterity:3,resolve:1,focus:3},
    move:[50,1.581,0,2.173,'Slip between the second and third notes.',.411],
    recovery:1.23
  },
  linnet_gowe:{
    group:'register',catalog:'register',register:'pale_assize',name:'Linnet Gowe',region:'Pale Measure',
    opponentTraining:{endurance:1,dexterity:4,resolve:2,focus:3},
    move:[48,2.54,0,2.037,'The white mouse sits up. Cross behind Linnet before he sweeps the crumbs into the air.',.57],
    recovery:1.18
  },
  damra_kite:{
    group:'register',catalog:'register',register:'chain_divers',name:'Damra Kite',region:'Anchor Field',
    opponentTraining:{vigor:3,endurance:3,strength:2,dexterity:1,resolve:1},
    move:[67,2.612,0,2.116,'When the ring swings behind her lantern, wait for the last link to straighten and step aside.',{radius:0.769,engage:1.843,centers:[[0.224,1.843]]}],
    recovery:1.677
  },
  tove_brail:{
    group:'register',catalog:'register',register:'brass_ward',name:'Tove Brail',region:'Cinderward',
    opponentTraining:{vigor:1,endurance:2,dexterity:1,resolve:3,focus:3},
    move:[57,2.81,0,2.041,'Tove listens at the saucer. Dodge across the three furnace notes as the metal fingers uncurl.',.52],
    grazes:[[47,.25],[52,.3]],
    recovery:1.24
  },
  iskar_fettle:{
    group:'register',catalog:'register',register:'brass_ward',name:'Iskar Fettle',region:'Cinderward',
    opponentTraining:{vigor:2,endurance:3,strength:4,dexterity:1},
    move:[49,2.398,0,2.102,'The little brass cradle tips back. Dodge sideways as the lower jaw swings up from the ground.',.58],
    recovery:1.23
  },
  una_tillot:{
    group:'register',catalog:'register',register:'brass_ward',name:'Una Tillot',region:'Cinderward',
    grazes:[[31,.08],[38,.09],[45,.10],[52,.11],[59,.12],[66,.13]],
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:2,focus:1},
    move:[73,2.532,0,2.105,'Leave the line of cold cups before the seventh boils.',{radius:0.439,engage:2.093,centers:[[-.39,2.093],[-.26,2.093],[-.13,2.093],[.13,2.093],[.26,2.093],[.39,2.093],[0,2.093]]}],
    recovery:1.507
  },
  sable_trine:{
    group:'register',catalog:'register',register:'black_signal',name:'Sable Trine',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:1,endurance:1,dexterity:2,resolve:2,focus:4},
    move:[50,2.003,0,2.233,'Step aside when the rain runs upward.',.411],
    recovery:1.23
  },
  orxa_null:{
    group:'register',catalog:'register',register:'black_signal',name:'Orxa Null',region:'Mirror-Salt Waste',
    opponentTraining:{endurance:1,dexterity:4,resolve:3,focus:2},
    move:[48,2.72,0,2.200,'Orxa opens her mouth. Move sideways when the bead in the blue fork answers her.',.54],
    recovery:1.28
  },
  brenz_gloam:{
    group:'register',catalog:'register',register:'black_signal',name:'Brenz Gloam',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:2,resolve:1,focus:3},
    move:[92,2.659,0,2.288,'Let the eighth bell pass. When the blue wire slips, move behind the fork.',{radius:0.736,engage:1.923,centers:[[0.183,1.923]]}],
    recovery:2.016
  },
  maisy_kepp:{
    group:'register',catalog:'register',register:'order_of_the_last_bed',name:'Maisy Kepp',region:'Hollow Abbey',
    opponentTraining:{vigor:3,endurance:2,strength:2,dexterity:2,focus:1},
    move:[52,2.574,0,1.992,'Wait for the top two pillowcases to lift. Step off the seam before the sun breaks through.',.867],
    recovery:1.27
  },
  fenn_docket:{
    group:'register',catalog:'register',register:'order_of_the_last_bed',name:'Fenn Docket',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:1,dexterity:2,resolve:2,focus:4},
    move:[49,2.405,0,2.266,'The clerk raises his quill and lifts both wings. Sidestep the inkblot as the nib comes down.',.58],
    recovery:1.23
  },
  avice_carrow:{
    group:'register',catalog:'register',register:'order_of_the_last_bed',name:'Avice Carrow',region:'Hollow Abbey',
    grazes:[[39,.37]],
    opponentTraining:{vigor:2,endurance:3,strength:1,dexterity:1,resolve:2,focus:1},
    move:[52,2.506,0,2.215,'Leave the lantern pools before blue follows gold.',{radius:0.46,engage:2.046,centers:[[-.325,2.046],[.325,2.046]]}],
    recovery:1.21
  },
  sut_the_underclerk:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Sut the Underclerk',region:'Smothered Kiln',
    opponentTraining:{vigor:1,endurance:1,dexterity:4,resolve:1,focus:3},
    move:[50,1.429,0,2.200,'Wait for the second drop of ink.',.411],
    recovery:1.23
  },
  hobbis_wax:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Hobbis Wax',region:'Smothered Kiln',
    opponentTraining:{vigor:2,endurance:1,strength:2,dexterity:1,resolve:3,focus:1},
    move:[48,2.46,0,2.312,'Hobbis turns the wolf stamp. Leave the line of her palm when its lower eye opens.',.49],
    recovery:1.26
  },
  old_varkel:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Old Varkel',region:'Smothered Kiln',
    opponentTraining:{vigor:2,endurance:3,strength:3,resolve:1,focus:1},
    move:[73,2.756,0,2.310,'When he lifts the rack, slip inside the swinging blue slipper before the boot comes round.',{radius:0.759,engage:1.997,centers:[[0.119,1.997]]}],
    recovery:1.677
  },
  tavia_rindle:{
    group:'register',catalog:'register',register:'pelt_court',name:'Tavia Rindle',region:'Hearthmere Underways',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:2,focus:1},
    move:[52,2.904,0,1.888,'When the little red shoe rises, cross behind the tub. The fifth splash travels farthest.',.625],
    grazes:[[46,.23],[49,.24]],
    recovery:1.24
  },
  dorn_crofter:{
    group:'register',catalog:'register',register:'pelt_court',name:'Dorn Crofter',region:'Hollow Abbey',
    opponentTraining:{vigor:3,endurance:2,strength:2,dexterity:1,resolve:1,focus:1},
    move:[49,1.493,0,1.793,'He steadies the green bowl and raises the ladle. Step outside the short downward swing.',.58],
    recovery:1.23
  },
  sylva_churn:{
    group:'register',catalog:'register',register:'pelt_court',name:'Sylva Churn',region:'Hollow Abbey',
    grazes:[[31,.24],[42,.32]],
    opponentTraining:{vigor:2,endurance:2,strength:3,dexterity:2,resolve:1},
    move:[53,2.471,0,2.156,'Clear the loose joint before the third knock.',{radius:0.452,engage:2.019}],
    recovery:1.17
  },
  eckel_tyne:{
    group:'register',catalog:'register',register:'pelt_court',name:'Eckel Tyne',region:'Pale Measure',
    opponentTraining:{vigor:1,endurance:1,dexterity:2,resolve:2,focus:4},
    move:[50,1.259,0,2.211,'Count the beat of the moth against the glass.',.411],
    recovery:1.23
  },
  polly_chimewell:{
    group:'register',catalog:'register',register:'pelt_court',name:'Polly Chimewell',region:'Hollow Abbey',
    opponentTraining:{endurance:2,dexterity:2,resolve:3,focus:3},
    move:[48,2.48,0,2.031,'The gilded page lifts. Move across the aisle before Polly sings the missing line.',.5],
    recovery:1.16
  },
  venna_sallow:{
    group:'register',catalog:'register',register:'pelt_court',name:'Venna Sallow',region:'Salt Waste',
    opponentTraining:{vigor:3,endurance:3,strength:1,dexterity:1,resolve:2},
    move:[84,2.749,0,2.628,'Wait for her to weigh the boots. Dodge across the staff as the salt swings back.',{radius:0.816,engage:1.933,centers:[[-0.097,1.933]]}],
    recovery:1.677
  },
  prent_lowes:{
    group:'register',catalog:'register',register:'root_choir',name:'Prent Lowes',region:'Hearthmere Underways',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:2,resolve:1,focus:3},
    move:[57,3.136,0,2.138,'The horn turns as he raises the pear. Leave the line of the first two notes before the third carries his name.',.53],
    grazes:[[46,.26],[51,.3]],
    recovery:1.31
  },
  mort_tagley:{
    group:'register',catalog:'register',register:'mile_widows',name:'Mort Tagley',region:'The Graven Road',
    opponentTraining:{vigor:1,endurance:2,strength:3,dexterity:3,focus:1},
    move:[49,1.443,0,2.167,'He lifts the tally board as his fork goes back. Leave the centre before the fork drops.',.58],
    recovery:1.23
  },
  roderick_guile:{
    group:'register',catalog:'register',register:'drowned_pilots',name:'Roderick Guile',region:'Gloamharbor',
    grazes:[[37,.31]],
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:2,focus:1},
    move:[57,2.647,0,2.126,'Step off the salt before the hot sand follows.',{radius:0.496,engage:2.151}],
    recovery:1.34
  },
  nel_hartwood:{
    group:'register',catalog:'register',register:'rime_watch',name:'Nel Hartwood',region:'Veil Coast Frontier',
    opponentTraining:{vigor:2,endurance:2,strength:2,dexterity:3,resolve:1},
    move:[50,1.739,0,2.156,'Step behind the lamp when the green flame rises.',.411],
    recovery:1.23
  },
  alwynn_rusk:{
    group:'register',catalog:'register',register:'white_wells',name:'Alwynn Rusk',region:'Salt Waste Frontier',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:1,resolve:3,focus:1},
    move:[48,2.31,0,1.945,'Sap hangs in a long strand beneath the fig. Step out of its shadow before the seeds scatter.',.51],
    recovery:1.12
  },
  renna_vale:{
    group:'register',catalog:'register',register:'tide_mothers',name:'Renna Vale',region:'Veil Coast',
    opponentTraining:{vigor:1,endurance:2,dexterity:2,resolve:3,focus:2},
    move:[74,2.166,0,2.102,'Wait for the keys to vanish behind her shoulder. Step out under the raised hand.',{radius:0.682,engage:1.484,centers:[[0.184,1.484]]}],
    recovery:1.677
  },
  saela_ryne:{
    group:'register',catalog:'register',register:'brine_caravan',name:'Saela Ryne',region:'Salt Waste',
    opponentTraining:{vigor:2,endurance:3,strength:1,dexterity:3,resolve:1},
    move:[56,2.89,0,1.914,'Watch the crystal bell inside the wheel. When it catches the light, step across the ruts.',.933],
    recovery:1.31
  },
  idra_keat:{
    group:'register',catalog:'register',register:'glass_witnesses',name:'Idra Keat',region:'Mirror-Salt Waste',
    opponentTraining:{endurance:1,strength:1,dexterity:3,resolve:2,focus:3},
    move:[49,2.505,0,2.260,'She lifts the vellum and turns the cracked glass. Leave the line as the silver peels away.',.58],
    recovery:1.23
  },
  wendell_vick:{
    group:'register',catalog:'register',register:'fen_post',name:'Wendell Vick',region:'Warden Reed',
    grazes:[[31,.09],[38,.11],[45,.13],[52,.16],[59,.18]],
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:2,resolve:2,focus:2},
    move:[66,2.54,0,2.103,'Slip away before the six seals close in.',{radius:0.499,engage:2.041,centers:[[-.29,2.041],[.29,2.041],[-.18,2.041],[.18,2.041],[-.08,2.041],[.08,2.041]]}],
    recovery:1.307
  },
  iva_suttle:{
    group:'register',catalog:'register',register:'penny_mourners',name:'Iva Suttle',region:'Cairnmarket',
    opponentTraining:{vigor:1,endurance:2,dexterity:3,resolve:3,focus:1},
    move:[50,1.368,0,2.093,'Watch for the sixth cup to frost over.',.411],
    recovery:1.23
  },
  olo_bestwick:{
    group:'register',catalog:'register',register:'bitter_guard',name:'Olo Bestwick',region:'Salt Watch',
    opponentTraining:{vigor:3,endurance:3,strength:2,resolve:2},
    move:[48,2.54,0,2.041,'The dinner bell swings and a scroll comes loose. Dodge the red seal before it finds its reader.',.58],
    recovery:1.29
  },
  orvis_cole:{
    group:'register',catalog:'register',register:'ash_porters',name:'Orvis Cole',region:'Ember Gate',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:2,resolve:1,focus:4},
    move:[80,2.460,0,2.119,'Watch the quill. When the drop lifts away, clear the path of the book.',{radius:0.781,engage:1.679,centers:[[-0.221,1.679]]}],
    recovery:1.677
  },
  zella_krait:{
    group:'register',catalog:'register',register:'black_signal',name:'Zella Krait',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:1,endurance:2,dexterity:4,resolve:1,focus:2},
    move:[59,2.944,0,2.431,'She rises on one foot and turns. Cross the first crescent as her heel comes down and keep moving through the second.',.451],
    grazes:[[54,.39]],
    recovery:1.37
  },
  drex_vanta:{
    group:'register',catalog:'register',register:'black_signal',name:'Drex Vanta',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:3,endurance:1,strength:2,resolve:2,focus:2},
    move:[49,1.868,0,2.623,'Watch the cyan beads rise. Roll sideways as the crescent tips forward and the two ribbons reverse.',.58],
    recovery:1.23
  },
  loxley_nix:{
    group:'register',catalog:'register',register:'black_signal',name:'Loxley Nix',region:'Mirror-Salt Waste',
    grazes:[[39,.37]],
    opponentTraining:{vigor:1,endurance:1,dexterity:2,resolve:3,focus:3},
    move:[59,2.747,0,2.421,'Back away from the fork before the second voice answers.',{radius:0.465,engage:2.282,centers:[[-.331,2.282],[.331,2.282]]}],
    recovery:1.41
  },
  clem_arbour:{
    group:'register',catalog:'register',register:'brass_ward',name:'Clem Arbour',region:'Cinderward',
    opponentTraining:{vigor:2,endurance:2,strength:3,dexterity:2,resolve:1},
    move:[50,1.545,0,2.156,'Watch the sky door open on the oak.',.411],
    recovery:1.23
  },
  rozel_hook:{
    group:'register',catalog:'register',register:'brass_ward',name:'Rozel Hook',region:'Cinderward',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:2,resolve:3,focus:1},
    move:[48,2.66,0,1.985,'The whistle rises to her cheek. Cross the line of frost before the second breath.',.5],
    recovery:1.23
  },
  gann_orlop:{
    group:'register',catalog:'register',register:'brass_ward',name:'Gann Orlop',region:'Cinderward',
    opponentTraining:{vigor:3,endurance:3,strength:1,dexterity:2,resolve:1},
    move:[74,2.923,0,2.121,'Wait for both wheels to reverse. Step clear of the chair before the bell swings.',{radius:0.741,engage:2.182,centers:[[0.0,2.182]]}],
    recovery:1.677
  },
  mott_sumner:{
    group:'register',catalog:'register',register:'noon_exiles',name:'Mott Sumner',region:'White Meridian',
    opponentTraining:{vigor:3,endurance:2,strength:1,resolve:3,focus:1},
    move:[55,2.817,0,2.267,'Mott raises both broken shafts. Step across the rut as the hub turns white.',.48],
    recovery:1.37
  },
  orin_wakefield:{
    group:'register',catalog:'register',register:'lock_brethren',name:'Orin Wakefield',region:'Sluice Chapel',
    opponentTraining:{vigor:2,endurance:2,dexterity:1,resolve:2,focus:3},
    move:[49,2.326,0,2.106,'He raises the handkerchief and takes a breath. Step clear of the three rings as the pipe turns.',.58],
    recovery:1.23
  },
  merrin_dale:{
    group:'register',catalog:'register',register:'pale_assize',name:'Merrin Dale',region:'Pale Measure',
    opponentTraining:{endurance:1,strength:1,dexterity:4,resolve:1,focus:3},
    move:[54,2.639,0,2.122,'Clear the rosette when she raises the pastry mould.',{radius:0.514,engage:2.125}],
    recovery:1.273
  },
  gill_yander:{
    group:'register',catalog:'register',register:'chain_divers',name:'Gill Yander',region:'Anchor Field',
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:2,resolve:1},
    move:[50,1.769,0,2.047,'The sail fills as Gill hauls up the chain.',.411],
    recovery:1.23
  },
  dissy_elder:{
    group:'register',catalog:'register',register:'cinder_vigil',name:'Dissy Elder',region:'Smothered Kiln',
    opponentTraining:{vigor:3,endurance:2,strength:2,resolve:2,focus:1},
    move:[48,2.37,0,1.812,'Dissy turns the rejection stamp toward you. Slip across the floor before she presses it down.',.51],
    recovery:1.14
  },
  kessa_dulm:{
    group:'register',catalog:'register',register:'root_choir',name:'Kessa Dulm',region:'Hearthmere Underways',
    opponentTraining:{vigor:1,endurance:2,strength:3,dexterity:1,resolve:3},
    move:[82,2.586,0,2.193,'Let the first swing pass. When the roots tighten over the light, step behind her.',{radius:0.774,engage:1.812,centers:[[0.03,1.812]]}],
    recovery:1.677
  },
  missus_dread:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Missus Dread',region:'Smothered Kiln',
    opponentTraining:{vigor:1,endurance:1,strength:2,dexterity:3,resolve:1,focus:2},
    move:[57,2.872,0,2.467,'Watch the faces as she draws the silk tight. Keep moving through all three voices.',.52],
    grazes:[[44,.24],[50,.30]],
    recovery:1.38
  },
  pith_adder:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Pith Adder',region:'Smothered Kiln',
    opponentTraining:{vigor:1,endurance:3,dexterity:4,resolve:2},
    move:[49,1.412,0,2.195,'The lantern swings towards you as the tuning fork rises. Sidestep the fork as he draws the lantern back.',.58],
    recovery:1.23
  },
  garn_of_the_quench:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Garn of the Quench',region:'Smothered Kiln',
    opponentTraining:{vigor:3,endurance:1,strength:3,resolve:2,focus:1},
    move:[67,2.886,0,2.564,'Move off the boil as the bucket tips.',{radius:0.622,engage:2.264}],
    recovery:1.624
  },
  hewin_cot:{
    group:'register',catalog:'register',register:'order_of_the_last_bed',name:'Hewin Cot',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:1,resolve:2},
    move:[50,1.848,0,2.136,'The pine boughs lift as Hewin draws the mallet back.',.411],
    recovery:1.23
  },
  talla_skep:{
    group:'register',catalog:'register',register:'order_of_the_last_bed',name:'Talla Skep',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:3,dexterity:3,resolve:1,focus:1},
    move:[48,2.28,0,1.977,'The second brick rises to her ear. Step across the aisle before the coals flare.',.46],
    recovery:1.17
  },
  brig_malvern:{
    group:'register',catalog:'register',register:'order_of_the_last_bed',name:'Brig Malvern',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:2,strength:3,resolve:3},
    move:[84,3.684,0,2.188,'Watch him raise the notices. Step to the side as the paddle lifts from the stones.',{radius:0.711,engage:2.973,centers:[[0.211,2.973]]}],
    recovery:1.677
  },
  hira_talc:{
    group:'register',catalog:'register',register:'pelt_court',name:'Hira Talc',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:1,focus:2},
    move:[56,3.033,0,1.868,'When the penny touches the glass, move across her gaze. The second step reaches farther.',.49],
    grazes:[[44,.34]],
    recovery:1.29
  },
  orren_rooke:{
    group:'register',catalog:'register',register:'pelt_court',name:'Orren Rooke',region:'Salt Waste',
    opponentTraining:{vigor:2,endurance:1,dexterity:3,resolve:2,focus:2},
    move:[49,1.530,0,2.139,'Two voices sound from the bill. Step clear of the rings when the wax seal swings back.',.58],
    recovery:1.23
  },
  bera_driftwick:{
    group:'register',catalog:'register',register:'pelt_court',name:'Bera Driftwick',region:'Gloamharbor',
    grazes:[[41,.39]],
    opponentTraining:{vigor:3,endurance:2,strength:2,dexterity:1,resolve:1,focus:1},
    move:[61,2.641,0,2.091,'Back past the chain before the second vow.',{radius:0.477,engage:2.164}],
    recovery:1.403
  },
  pippa_valeglass:{
    group:'register',catalog:'register',register:'pelt_court',name:'Pippa Valeglass',region:'Salt Waste Frontier',
    opponentTraining:{endurance:2,dexterity:4,resolve:1,focus:3},
    move:[50,2.285,0,2.783,'The blue wells turn inside the silk.',.411],
    recovery:1.23
  },
  gannet_olvey:{
    group:'register',catalog:'register',register:'pelt_court',name:'Gannet Olvey',region:'Salt Waste',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:3,resolve:2},
    move:[48,1.97,0,2.268,'Gannet checks the buckle against the boot. Slip aside as his ears fold back.',.43],
    recovery:1.16
  },
  jannic_bore:{
    group:'register',catalog:'register',register:'pelt_court',name:'Jannic Bore',region:'Salt Watch',
    opponentTraining:{vigor:3,endurance:3,strength:1,resolve:2,focus:1},
    move:[84,3.543,0,2.335,'He opens his mouth before the lunge. Roll past the empty cup as the coin turns.',{radius:0.728,engage:2.815,centers:[[0.117,2.815]]}],
    recovery:1.842
  },
  marda_fennel:{
    group:'register',catalog:'register',register:'ember_ledger',name:'Marda Fennel',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:2,strength:2,dexterity:1,resolve:3,focus:1},
    move:[51,2.927,0,1.968,'She dips the scales before the flour flies. Slip sideways as the pans swing up.',.653],
    recovery:1.31
  },
  jora_linnet:{
    group:'register',catalog:'register',register:'bell_wardens',name:'Jora Linnet',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:3,focus:2},
    move:[49,1.565,0,2.124,'When the rook spreads its wings, sidestep the falling bell hammer.',.58],
    recovery:1.23
  },
  hilde_briar:{
    group:'register',catalog:'register',register:'reed_sisters',name:'Hilde Briar',region:'Dunmire',
    grazes:[[34,.36]],
    opponentTraining:{vigor:1,endurance:2,dexterity:2,resolve:2,focus:3},
    move:[56,2.506,0,2.156,'Leave the patch of clay before the seedling flowers.',{radius:0.46,engage:2.046}],
    recovery:1.21
  },
  theron_clout:{
    group:'register',catalog:'register',register:'cinder_compact',name:'Theron Clout',region:'Cinderward',
    opponentTraining:{vigor:2,endurance:1,strength:3,dexterity:1,resolve:2,focus:1},
    move:[50,1.596,0,2.095,'Watch for a red seal on the floating order.',.411],
    recovery:1.23
  },
  rinna_cowl:{
    group:'register',catalog:'register',register:'exact_word',name:'Rinna Cowl',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:2,dexterity:1,resolve:1,focus:4},
    move:[48,2.23,0,2.088,'She raises a drop to her ear. Step to the side as her fingers open.',.47],
    recovery:1.16
  },
  tallis_grebe:{
    group:'register',catalog:'register',register:'unwritten_roads',name:'Tallis Grebe',region:'Graven March',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:3,resolve:3,focus:1},
    move:[74,3.539,0,2.177,'She measures across the map before cutting in. Step past the ruler while she watches the house.',{radius:0.652,engage:2.887,centers:[[0.116,2.887]]}],
    recovery:1.447
  },
  vesta_shore:{
    group:'register',catalog:'register',register:'grave_tithe',name:'Vesta Shore',region:'Graven March',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:1,resolve:4,focus:1},
    move:[55,2.965,0,2.036,'When she lifts the mail, sidestep the fan of red seals. The fourth letter goes farthest.',.619],
    grazes:[[44,.19],[50,.59]],
    recovery:1.33
  },
  aurelian_ness:{
    group:'register',catalog:'register',register:'lucent_synod',name:'Aurelian Ness',region:'Pale Measure',
    opponentTraining:{vigor:2,endurance:3,dexterity:2,resolve:1,focus:2},
    move:[49,2.208,0,2.211,'The sun rises from his palm. Slip aside as he thrusts his hand forward.',.58],
    recovery:1.23
  },
  vassu_pearl:{
    group:'register',catalog:'register',register:'charnel_night',name:'Vassu Pearl',region:'Dunmire',
    grazes:[[37,.24],[53,.32]],
    opponentTraining:{vigor:3,endurance:3,strength:2,resolve:2},
    move:[69,2.797,0,2.360,'Watch the light in the window and dodge all three echoes.',{radius:0.527,engage:2.27,centers:[[-.348,2.27],[.348,2.27],[0,2.27]]}],
    recovery:1.43
  },
  elske_fray:{
    group:'register',catalog:'register',register:'the_afterward',name:'Elske Fray',region:'Hearthmere Underways',
    opponentTraining:{vigor:1,endurance:2,dexterity:3,resolve:1,focus:3},
    move:[50,1.576,0,2.269,'The second knock opens the folds.',.411],
    recovery:1.23
  },
  davy_ettle:{
    group:'register',catalog:'register',register:'root_choir',name:'Davy Ettle',region:'Hearthmere Underways',
    opponentTraining:{vigor:1,endurance:2,strength:2,dexterity:4,focus:1},
    move:[48,2.27,0,2.020,'The pear whispers to Davy. Dodge sideways before the teeth part again.',.48],
    recovery:1.19
  },
  horace_gild:{
    group:'register',catalog:'register',register:'mile_widows',name:'Horace Gild',region:'The Graven Road',
    opponentTraining:{vigor:2,endurance:2,strength:1,resolve:3,focus:2},
    move:[64,2.820,0,2.196,'He keeps the broth level. Step past the silver eagle when his cane starts to rise.',{radius:0.571,engage:2.249,centers:[[0.277,2.249]]}],
    recovery:1.383
  },
  ida_swanne:{
    group:'register',catalog:'register',register:'drowned_pilots',name:'Ida Swanne',region:'Gloamharbor',
    opponentTraining:{vigor:2,endurance:1,dexterity:3,resolve:1,focus:3},
    move:[51,2.859,0,2.011,'Watch the gull lift from her wrist. Step across its path as it folds its wings to dive.',.519],
    recovery:1.23
  },
  sivert_coil:{
    group:'register',catalog:'register',register:'rime_watch',name:'Sivert Coil',region:'Veil Coast Frontier',
    opponentTraining:{vigor:2,endurance:3,strength:1,dexterity:3,focus:1},
    move:[49,2.000,0,2.160,'Watch the oar behind his back. Step left when the blue lamp swings out.',.58],
    recovery:1.23
  },
  kilda_merren:{
    group:'register',catalog:'register',register:'white_wells',name:'Kilda Merren',region:'Salt Waste Frontier',
    grazes:[[35,.14],[44,.15],[53,.18],[62,.22]],
    opponentTraining:{endurance:2,strength:1,dexterity:2,resolve:3,focus:2},
    move:[71,2.539,0,2.158,'Step out of the well as the five chalk lines descend.',{radius:0.497,engage:2.042}],
    recovery:1.287
  },
  tammie_bolt:{
    group:'register',catalog:'register',register:'tide_mothers',name:'Tammie Bolt',region:'Veil Coast',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:2,resolve:1,focus:2},
    move:[50,1.411,0,2.212,'The iron swings as the six shadows stir.',.411],
    recovery:1.23
  },
  innis_dove:{
    group:'register',catalog:'register',register:'brine_caravan',name:'Innis Dove',region:'Salt Waste',
    opponentTraining:{vigor:3,endurance:3,strength:2,resolve:2},
    move:[48,2.12,0,2.055,'The gourds rattle as he lifts the stopper. Step aside before the blue light escapes.',.48],
    recovery:1.22
  },
  ulan_wroth:{
    group:'register',catalog:'register',register:'glass_witnesses',name:'Ulan Wroth',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:4,resolve:1,focus:2},
    move:[70,2.385,0,2.259,'Step behind the scraper as the bell catches the light. The open arm gives away his turn.',{radius:0.547,engage:1.838,centers:[[0.106,1.838]]}],
    recovery:1.497
  },
  cissy_creel:{
    group:'register',catalog:'register',register:'fen_post',name:'Cissy Creel',region:'Warden Reed',
    opponentTraining:{vigor:1,endurance:2,dexterity:3,resolve:2,focus:2},
    move:[56,2.979,0,1.993,'Two voices rise from the rushes. Circle until the second has finished arguing.',.514],
    grazes:[[44,.38]],
    recovery:1.25
  },
  ewan_prell:{
    group:'register',catalog:'register',register:'penny_mourners',name:'Ewan Prell',region:'Cairnmarket',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:4,focus:2},
    move:[49,1.893,0,2.280,'Watch the counting frame. Dodge its forward sweep as the bent penny drops.',.58],
    recovery:1.23
  },
  wilma_gale:{
    group:'register',catalog:'register',register:'bitter_guard',name:'Wilma Gale',region:'Salt Watch',
    opponentTraining:{vigor:3,endurance:2,strength:3,resolve:1,focus:1},
    move:[48,2.667,0,2.189,'When the ladle dips, clear the boiling circle.',{radius:0.579,engage:2.088}],
    recovery:1.477
  },
  githa_sway:{
    group:'register',catalog:'register',register:'ash_porters',name:'Githa Sway',region:'Ember Gate',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:1,resolve:3,focus:1},
    move:[50,2.192,0,2.343,'The seven walking sticks lean as Githa pivots.',.411],
    recovery:1.23
  },
  tella_pave:{
    group:'register',catalog:'register',register:'lock_brethren',name:'Tella Pave',region:'Sluice Chapel',
    opponentTraining:{vigor:1,endurance:1,dexterity:3,resolve:2,focus:3},
    move:[48,2.19,0,2.031,'Tella lifts the clock to her ear. Move across the chimes before the dial falls.',.48],
    recovery:1.21
  },
  taro_glen:{
    group:'register',catalog:'register',register:'pale_assize',name:'Taro Glen',region:'Pale Measure',
    opponentTraining:{endurance:2,strength:1,dexterity:3,resolve:1,focus:3},
    move:[54,2.876,0,1.691,'He raises his mouse to the weight. Duck away from the end of the stick as it dips.',{radius:0.559,engage:2.317,centers:[[0.308,2.317]]}],
    recovery:1.372
  },
  asta_splice:{
    group:'register',catalog:'register',register:'black_signal',name:'Asta Splice',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:1,endurance:1,dexterity:3,resolve:2,focus:3},
    move:[59,3.019,0,2.239,'Watch the three hearts under her ribs. Move across the salt until the last pulse fades.',.568],
    grazes:[[41,.21],[50,.31]],
    recovery:1.21
  },
  yevra_glass:{
    group:'register',catalog:'register',register:'black_signal',name:'Yevra Glass',region:'Mirror-Salt Waste',
    opponentTraining:{endurance:2,strength:1,dexterity:4,resolve:1,focus:2},
    move:[49,1.663,0,2.455,'Her fingers tap out a plea for help. Dodge the cyan crescent on the fourth beat.',.58],
    recovery:1.23
  },
  odinel_vossik:{
    group:'register',catalog:'register',register:'black_signal',name:'Odinel Vossik',region:'Mirror-Salt Waste',
    grazes:[[42,.18],[54,.21],[66,.25]],
    opponentTraining:{vigor:3,endurance:1,strength:2,resolve:3,focus:1},
    move:[78,2.769,0,2.516,'Break away from the dial before the fourth quarter.',{radius:0.511,engage:2.258,centers:[[.39,2.258],[0,2.258],[-.39,2.258],[0,2.258]]}],
    recovery:1.313
  },
  adra_pinch:{
    group:'register',catalog:'register',register:'brass_ward',name:'Adra Pinch',region:'Cinderward',
    opponentTraining:{vigor:1,endurance:2,dexterity:3,resolve:1,focus:3},
    move:[50,1.781,0,2.139,'The needle climbs past the final mark.',.411],
    recovery:1.23
  },
  yorn_brisk:{
    group:'register',catalog:'register',register:'brass_ward',name:'Yorn Brisk',region:'Cinderward',
    opponentTraining:{vigor:3,endurance:3,strength:2,resolve:1,focus:1},
    move:[48,2.38,0,2.053,'Yorn hugs the letters tight. Step wide as the first coal leaves his iron palm.',.49],
    recovery:1.14
  },
  pella_lusk:{
    group:'register',catalog:'register',register:'brass_ward',name:'Pella Lusk',region:'Cinderward',
    opponentTraining:{vigor:2,endurance:3,strength:1,dexterity:2,resolve:2},
    move:[76,3.432,0,2.136,'She counts six marks in the ash. Circle outside the piston as her sieve turns over.',{radius:0.711,engage:2.721,centers:[[0.511,2.721]]}],
    recovery:1.527
  },
  numa_stile:{
    group:'register',catalog:'register',register:'chain_divers',name:'Numa Stile',region:'Anchor Field',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:1,resolve:2,focus:3},
    move:[48,2.485,0,1.799,'When the ruby lens drops, sidestep the swinging plumb line.',.49],
    recovery:1.32
  },
  tolla_rusk:{
    group:'register',catalog:'register',register:'cinder_vigil',name:'Tolla Rusk',region:'Smothered Kiln',
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:1,resolve:2},
    move:[49,1.608,0,2.177,'The small bell swings inside the horn. Dodge as she levels the crook.',.58],
    recovery:1.23
  },
  janna_gooden:{
    group:'register',catalog:'register',register:'noon_exiles',name:'Janna Gooden',region:'White Meridian',
    grazes:[[39,.41]],
    opponentTraining:{endurance:1,strength:2,dexterity:3,resolve:1,focus:3},
    move:[61,2.666,0,2.313,'Cross the arrow before the brush sweeps back.',{radius:0.533,engage:2.133,centers:[[-.327,2.133],[.327,2.133]]}],
    recovery:1.411
  },
  lewin_spall:{
    group:'register',catalog:'register',register:'ember_ledger',name:'Lewin Spall',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:4,resolve:1,focus:1},
    move:[50,2.060,0,2.156,'The tally skips a tooth as the flour falls.',.411],
    recovery:1.23
  },
  merrick_gull:{
    group:'register',catalog:'register',register:'bell_wardens',name:'Merrick Gull',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:3,dexterity:2,resolve:3,focus:1},
    move:[48,1.98,0,2.108,'The rook lifts its head. Move aside before Merrick sounds the forbidden note.',.46],
    recovery:1.19
  },
  osa_kemp:{
    group:'register',catalog:'register',register:'reed_sisters',name:'Osa Kemp',region:'Dunmire',
    opponentTraining:{vigor:3,endurance:2,strength:1,dexterity:1,resolve:1,focus:2},
    move:[72,3.307,0,2.130,'The leech rears up first. Slip toward the jars when the rushes swing over her head.',{radius:0.631,engage:2.676,centers:[[0.362,2.676]]}],
    recovery:1.418
  },
  alma_grieve:{
    group:'register',catalog:'register',register:'cinder_compact',name:'Alma Grieve',region:'Cinderward',
    opponentTraining:{vigor:1,endurance:1,strength:2,dexterity:3,resolve:1,focus:2},
    move:[55,2.72,0,1.926,'When the little door shuts, move sideways. Keep moving until all six hinges land.',.593],
    grazes:[[52,.26]],
    recovery:1.25
  },
  mateo_spelt:{
    group:'register',catalog:'register',register:'exact_word',name:'Mateo Spelt',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:1,resolve:2},
    move:[49,1.552,0,2.102,'The stone toad tips forward as he draws the mallet back. Sidestep its rising swing.',.58],
    recovery:1.23
  },
  rowan_glass:{
    group:'register',catalog:'register',register:'unwritten_roads',name:'Rowan Glass',region:'Graven March',
    opponentTraining:{vigor:2,endurance:1,dexterity:2,resolve:2,focus:3},
    move:[54,2.717,0,2.133,'Leave the star when the needle swings north.',{radius:0.601,engage:2.116}],
    recovery:1.316
  },
  ansel_pry:{
    group:'register',catalog:'register',register:'grave_tithe',name:'Ansel Pry',region:'Graven March',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:4,focus:1},
    move:[50,1.635,0,2.254,'The mismatched shoes swing apart.',.411],
    recovery:1.23
  },
  lysanne_chip:{
    group:'register',catalog:'register',register:'lucent_synod',name:'Lysanne Chip',region:'Pale Measure',
    opponentTraining:{endurance:1,strength:1,dexterity:2,resolve:3,focus:3},
    move:[48,2.02,0,2.146,'The beads fall still. Step wide as Lysanne raises the starving sun.',.46],
    recovery:1.19
  },
  harra_twelve:{
    group:'register',catalog:'register',register:'charnel_night',name:'Harra Twelve',region:'Dunmire',
    opponentTraining:{vigor:3,endurance:2,strength:1,dexterity:1,resolve:2,focus:1},
    move:[64,3.140,0,2.299,'When the moth climbs and her wings open, circle the casket before the staff drops.',{radius:0.634,engage:2.506,centers:[[0.158,2.506]]}],
    recovery:1.419
  },
  verret_the_slim:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Verret the Slim',region:'Smothered Kiln',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:4,focus:1},
    move:[64,2.936,0,2.148,'As the tower tips, move across the fall line. Count three stones before turning back.',.454],
    grazes:[[47,.245],[55,.331]],
    recovery:1.33
  },
  malda_knock:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Malda Knock',region:'Smothered Kiln',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:2,resolve:3,focus:1},
    move:[49,1.713,0,2.373,'The halo tips as the stone swings back. Dodge across the path of the falling arch.',.58],
    recovery:1.23
  },
  cantor_spite:{
    group:'register',catalog:'register',register:'ninth_hour',name:'Cantor Spite',region:'Smothered Kiln',
    grazes:[[40,.25],[55,.31]],
    opponentTraining:{vigor:3,endurance:2,dexterity:1,resolve:1,focus:3},
    move:[70,2.763,0,2.561,'Pass the paired rings before the refrain starts again.',{radius:0.59,engage:2.173,centers:[[-.416,2.173],[.416,2.173],[0,2.173]]}],
    recovery:1.272
  },
  lys_buckle:{
    group:'register',catalog:'register',register:'order_of_the_last_bed',name:'Lys Buckle',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:3,strength:1,dexterity:2,resolve:2},
    move:[50,1.556,0,2.279,'The empty sleeves open under the hanger.',.411],
    recovery:1.23
  },
  cale_pinner:{
    group:'register',catalog:'register',register:'order_of_the_last_bed',name:'Cale Pinner',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:1,strength:2,dexterity:4,resolve:1,focus:1},
    move:[48,2.25,0,1.891,'Cale reads the wards on the sole. Slip sideways before he turns the heel.',.46],
    recovery:1.17
  },
  enid_cosh:{
    group:'register',catalog:'register',register:'order_of_the_last_bed',name:'Enid Cosh',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:1,resolve:3,focus:3},
    move:[52,2.471,0,2.188,'The red cord tightens. Pass the packet as she turns her purple hand.',{radius:0.571,engage:1.9,centers:[[0.129,1.9]]}],
    recovery:1.157
  },
  nim_tremain:{
    group:'register',catalog:'register',register:'pelt_court',name:'Nim Tremain',region:'Gloamharbor',
    opponentTraining:{vigor:2,endurance:2,dexterity:3,resolve:1,focus:2},
    move:[64,3.14,0,1.993,'Cross the first ring of light and keep moving. The second ship always answers.',.555],
    grazes:[[52,.378]],
    recovery:1.24
  },
  ruth_sandlace:{
    group:'register',catalog:'register',register:'pelt_court',name:'Ruth Sandlace',region:'Veil Coast',
    opponentTraining:{vigor:2,endurance:3,strength:1,dexterity:1,resolve:2,focus:1},
    move:[49,1.644,0,2.04,'The shells rise as Ruth draws the nautilus back. Dodge the driftwood sweep.',.58],
    recovery:1.23
  },
  cormac_muirfin:{
    group:'register',catalog:'register',register:'pelt_court',name:'Cormac Muirfin',region:'Anchor Field',
    opponentTraining:{vigor:2,endurance:1,strength:3,dexterity:2,resolve:1,focus:1},
    move:[56,2.639,0,2.297,'Step back as the diver thrusts the bright ring forward.',{radius:0.567,engage:2.072}],
    recovery:1.379
  },
  dessa_cawl:{
    group:'register',catalog:'register',register:'pelt_court',name:'Dessa Cawl',region:'Gloamharbor',
    opponentTraining:{endurance:1,strength:1,dexterity:3,resolve:2,focus:3},
    move:[50,1.529,0,2.393,'A third hand lifts the quill from the margin.',.411],
    recovery:1.23
  },
  balin_fluke:{
    group:'register',catalog:'register',register:'pelt_court',name:'Balin Fluke',region:'Anchor Field',
    opponentTraining:{vigor:3,endurance:3,strength:2,resolve:1,focus:1},
    move:[48,2.133,0,2.298,'Balin turns the ring to the light. Step wide before the last link snaps taut.',.49],
    recovery:1.31
  },
  elsin_cresset:{
    group:'register',catalog:'register',register:'pelt_court',name:'Elsin Cresset',region:'Veil Coast Frontier',
    opponentTraining:{vigor:3,endurance:2,strength:2,resolve:2,focus:1},
    move:[78,3.678,0,2.388,'When the coal lantern swings outward and the bear roars, cross under the three hooks.',{radius:0.718,engage:2.96,centers:[[0.073,2.96]]}],
    recovery:1.659
  },
  burt_flet:{
    group:'register',catalog:'register',register:'the_afterward',name:'Burt Flet',region:'Hearthmere Underways',
    opponentTraining:{vigor:3,endurance:2,strength:2,resolve:2,focus:1},
    move:[62,1.851,0,1.868,'The lion knocks twice. Step back again when the loose bowl tips.',.496],
    grazes:[[36,.36]],
    recovery:1.18
  },
  hester_morrel:{
    group:'register',catalog:'register',register:'root_choir',name:'Hester Morrel',region:'Hearthmere Underways',
    opponentTraining:{vigor:1,endurance:1,strength:2,dexterity:2,resolve:3,focus:1},
    move:[49,1.181,0,2.395,'She raises the fruit for judgment. Evade the silver saw as she pulls the apple back.',.58],
    recovery:1.23
  },
  emmie_hobnail:{
    group:'register',catalog:'register',register:'mile_widows',name:'Emmie Hobnail',region:'The Graven Road',
    grazes:[[44,.23],[56,.32]],
    opponentTraining:{vigor:2,endurance:3,strength:1,dexterity:3,resolve:1},
    move:[68,2.719,0,2.135,'Step away when the three forks begin to chime.',{radius:0.566,engage:2.153}],
    recovery:1.388
  },
  trema_vail:{
    group:'register',catalog:'register',register:'drowned_pilots',name:'Trema Vail',region:'Gloamharbor',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:2,resolve:1,focus:2},
    move:[50,1.532,0,2.107,'The wreck wheels inside the blue glass as Trema lifts her sounding pole.',.411],
    recovery:1.23
  },
  jackel_vint:{
    group:'register',catalog:'register',register:'rime_watch',name:'Jackel Vint',region:'Veil Coast Frontier',
    opponentTraining:{vigor:1,endurance:1,dexterity:2,resolve:3,focus:3},
    move:[48,2.336,0,1.948,'Jackel counts the hulls by lantern light. Give the three bows a wide berth.',.59],
    recovery:1.24
  },
  junie_hasp:{
    group:'register',catalog:'register',register:'white_wells',name:'Junie Hasp',region:'Salt Waste Frontier',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:4,focus:2},
    move:[58,2.767,0,2.161,'Junie draws the pot to her hip. Step sideways as the white branch levels.',.512],
    recovery:1.347
  },
  skalt_bolt:{
    group:'register',catalog:'register',register:'tide_mothers',name:'Skalt Bolt',region:'Veil Coast',
    opponentTraining:{vigor:2,endurance:2,strength:3,dexterity:1,resolve:2},
    move:[53,2.725,0,2.287,'When the seventh bunk rises, cross the aisle before the white sheet drops.',.667],
    recovery:1.41
  },
  coryn_flint:{
    group:'register',catalog:'register',register:'brine_caravan',name:'Coryn Flint',region:'Salt Waste',
    opponentTraining:{vigor:1,endurance:3,strength:1,dexterity:2,resolve:1,focus:2},
    move:[49,2.224,0,2.032,'She lifts the heavy ewer clear of the cup. Sidestep as the spout sweeps down.',.58],
    recovery:1.23
  },
  gailen_fitz:{
    group:'register',catalog:'register',register:'glass_witnesses',name:'Gailen Fitz',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:2,endurance:1,dexterity:2,resolve:3,focus:2},
    move:[54,2.717,0,2.12,'Leave the fracture when his open hand turns away.',{radius:0.601,engage:2.116}],
    recovery:1.316
  },
  ross_farthing:{
    group:'register',catalog:'register',register:'fen_post',name:'Ross Farthing',region:'Warden Reed',
    opponentTraining:{vigor:1,endurance:1,strength:2,dexterity:4,focus:2},
    move:[50,1.530,0,2.084,'Black oil climbs the glass before Ross swings the crook.',.411],
    recovery:1.23
  },
  marn_bodkin:{
    group:'register',catalog:'register',register:'penny_mourners',name:'Marn Bodkin',region:'Cairnmarket',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:1,resolve:2,focus:3},
    move:[48,2.161,0,2.025,'Marn holds up the penny from his wake. Duck aside when he turns the face away.',.41],
    recovery:1.17
  },
  ilva_garth:{
    group:'register',catalog:'register',register:'bitter_guard',name:'Ilva Garth',region:'Salt Watch',
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:2,resolve:1},
    move:[66,3.284,0,2.129,'Watch the bloody spoke turn past the rim of her collar. Cross beside the gauge before the hook falls.',{radius:0.571,engage:2.713,centers:[[0.193,2.713]]}],
    recovery:1.296
  },
  ferris_noon:{
    group:'register',catalog:'register',register:'ash_porters',name:'Ferris Noon',region:'Ember Gate',
    opponentTraining:{vigor:2,endurance:3,strength:1,dexterity:2,resolve:2},
    move:[60,3.12,0,2.037,'Move as the flower opens. Keep clear until the last marigold has gone dark.',.552],
    grazes:[[50,.267],[55,.322]],
    recovery:1.23
  },
  derrick_bale:{
    group:'register',catalog:'register',register:'lock_brethren',name:'Derrick Bale',region:'Sluice Chapel',
    opponentTraining:{vigor:3,endurance:1,strength:3,resolve:2,focus:1},
    move:[49,1.637,0,2.468,'The checkered arm hoists the latch. Move to the boat side before the bolt slams down.',.58],
    recovery:1.23
  },
  odo_thresher:{
    group:'register',catalog:'register',register:'pale_assize',name:'Odo Thresher',region:'Pale Measure',
    grazes:[[41,.38]],
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:3,resolve:1,focus:3},
    move:[66,2.706,0,2.137,'Evade the sugar and leave the kettle room to pour.',{radius:0.557,engage:2.149,centers:[[-.397,2.149],[.397,2.149]]}],
    recovery:1.526
  },
  tris_cleary:{
    group:'register',catalog:'register',register:'chain_divers',name:'Tris Cleary',region:'Anchor Field',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:2,resolve:1,focus:2},
    move:[50,1.433,0,2.187,'A face climbs the steam as the ferryman draws back his oar.',.411],
    recovery:1.23
  },
  keir_tingle:{
    group:'register',catalog:'register',register:'cinder_vigil',name:'Keir Tingle',region:'Smothered Kiln',
    opponentTraining:{endurance:2,strength:1,dexterity:3,resolve:2,focus:2},
    move:[48,2.42,0,2.122,'Keir takes a breath and lifts the trumpet. Step clear before he corrects the vow.',.49],
    recovery:1.28
  },
  bree_aspen:{
    group:'register',catalog:'register',register:'noon_exiles',name:'Bree Aspen',region:'White Meridian',
    opponentTraining:{vigor:2,endurance:1,dexterity:1,resolve:4,focus:2},
    move:[68,3.280,0,2.872,'She folds the night into a point. Move past the shirt before the last star vanishes.',{radius:0.571,engage:2.709,centers:[[-0.038,2.709]]}],
    recovery:1.417
  },
  aster_coldbed:{
    group:'register',catalog:'register',register:'mile_widows',name:'Aster Coldbed',region:'The Graven Road',
    opponentTraining:{vigor:3,endurance:2,strength:2,resolve:2,focus:1},
    move:[60,2.942,0,1.983,'Watch the keys come together. Cross the violet trails before the third house arrives.',.49],
    grazes:[[48,.266],[54,.31]],
    recovery:1.257
  },
  brammel_bow:{
    group:'register',catalog:'register',register:'cinder_vigil',name:'Brammel Bow',region:'Smothered Kiln',
    opponentTraining:{vigor:2,endurance:3,strength:3,dexterity:1,resolve:1},
    move:[49,1.804,0,2.093,'The sleeper bundle draws close to his cheek. Dodge the spray of brass tags.',.58],
    recovery:1.23
  },
  corin_wyre:{
    group:'register',catalog:'register',register:'noon_exiles',name:'Corin Wyre',region:'White Meridian',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:3,resolve:2,focus:1},
    move:[52,2.682,0,2.14,'Leave the tip of his shadow when the dial strikes one.',{radius:0.552,engage:2.13}],
    recovery:1.283
  },
  porla_jenk:{
    group:'register',catalog:'register',register:'root_choir',name:'Porla Jenk',region:'Hearthmere Underways',
    opponentTraining:{vigor:1,endurance:2,dexterity:2,resolve:2,focus:3},
    move:[50,1.504,0,2.092,'The lower bowl falls silent. Porla hurls the answer.',.411],
    recovery:1.23
  },
  yvette_knot:{
    group:'register',catalog:'register',register:'mile_widows',name:'Yvette Knot',region:'The Graven Road',
    opponentTraining:{vigor:2,endurance:1,dexterity:3,resolve:2,focus:2},
    move:[48,2.20,0,1.979,'Yvette gathers the loose thread. Step wide as the gold knot flies home.',.43],
    recovery:1.21
  },
  paul_dornay:{
    group:'register',catalog:'register',register:'drowned_pilots',name:'Paul Dornay',region:'Gloamharbor',
    opponentTraining:{vigor:2,endurance:3,strength:2,resolve:1,focus:2},
    move:[70,3.130,0,2.142,'The bell rocks twice. Move past the bronze lip as the barnacles rise.',{radius:0.571,engage:2.559,centers:[[0.184,2.559]]}],
    recovery:1.417
  },
  unna_rend:{
    group:'register',catalog:'register',register:'rime_watch',name:'Unna Rend',region:'Veil Coast Frontier',
    opponentTraining:{vigor:2,endurance:2,strength:2,dexterity:3,resolve:1},
    move:[63,3.049,0,1.912,'Move across the path of the blue rungs. The sixth burns red and travels furthest.',.523],
    grazes:[[45,.19],[56,.274]],
    recovery:1.314
  },
  merek_tin:{
    group:'register',catalog:'register',register:'white_wells',name:'Merek Tin',region:'Salt Waste Frontier',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:2,resolve:2,focus:1},
    move:[49,1.29,0,2.236,'Watch the tassel flick up under his wrist. Sidestep the copper head as it descends.',.58],
    recovery:1.23
  },
  elspie_mull:{
    group:'register',catalog:'register',register:'tide_mothers',name:'Elspie Mull',region:'Veil Coast',
    opponentTraining:{vigor:2,endurance:1,dexterity:2,resolve:2,focus:3},
    move:[63,2.686,0,2.142,'Leave the last breath behind before the bubble bursts.',{radius:0.573,engage:2.113}],
    recovery:1.485
  },
  dovet_clove:{
    group:'register',catalog:'register',register:'brine_caravan',name:'Dovet Clove',region:'Salt Waste',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:1,focus:2},
    move:[50,1.622,0,2.146,'Watch for seven smoked lenses closing into one.',.411],
    recovery:1.23
  },
  suvi_brant:{
    group:'register',catalog:'register',register:'glass_witnesses',name:'Suvi Brant',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:1,resolve:2,focus:3},
    move:[48,2.24,0,2.163,'Suvi turns the glass inward. Step clear before the four bands leave the cushion.',.57],
    recovery:1.27
  },
  bran_lowrush:{
    group:'register',catalog:'register',register:'fen_post',name:'Bran Lowrush',region:'Warden Reed',
    opponentTraining:{vigor:2,endurance:3,strength:1,dexterity:3,resolve:1},
    move:[48,3.256,0,2.213,'Watch the reeds bow. Pass the torn order as he tips the staff into the wind.',{radius:0.571,engage:2.685,centers:[[0.304,2.685]]}],
    recovery:1.069
  },
  dravik_soot:{
    group:'register',catalog:'register',register:'brass_ward',name:'Dravik Soot',region:'Cinderward',
    grazes:[[28,.31,.452]],finalOffset:-.245,
    opponentTraining:{vigor:2,endurance:2,strength:4,resolve:2},
    move:[57,2.166,0,2.33,'The gauge spins. Sidestep the piston and cross back before the wrench falls.',.579,3.43],
    response:'Wait for the wrench to fall before you close in.',
    recovery:1.24
  },
  nyx_vey:{
    group:'register',catalog:'register',register:'black_signal',name:'Nyx Vey',region:'Mirror-Salt Waste',
    opponentTraining:{endurance:1,dexterity:3,resolve:1,focus:5},
    move:[43,2.26,0,2.45,'The fan folds and the two colours meet. Step across the signal before the crown opens.',.62],
    recovery:1.04
  },
  bessie_surl:{
    group:'register',catalog:'register',register:'drowned_pilots',name:'Bessie Surl',region:'Gloamharbor',
    move:[42, 2.47, 0, 2.16, 'Bessie winds in the line and catches her breath. Retreat beyond the ring before the bell sounds.', 'ring'],
    recovery:1.19
  },
  harlowe_nitt:{
    group:'register',catalog:'register',register:'rime_watch',name:'Harlowe Nitt',region:'Veil Coast Frontier',
    move:[42, 2.32, 0, 2.22, 'The keeper drops his shading hand. Step sideways as the ice lantern swings out.', .57],
    recovery:1.12
  },
  liria_whelp:{
    group:'register',catalog:'register',register:'tide_mothers',name:'Liria Whelp',region:'Veil Coast',
    move:[43, 2.16, 0, 2.13, 'Liria brings her fists together. Leave the amber lane before the two wet knots snap apart.', .76],
    recovery:.94
  },
  gorse_waylan:{
    group:'register',catalog:'register',register:'pelt_court',name:'Gorse Waylan',region:'Ember Gate',
    move:[37, 2.13, 0, 2.28, 'Gorse draws the cord back. Step aside before the two tens ring together.', .49],
    recovery:1.08
  },
  brant_glasswick:{
    group:'register',catalog:'register',register:'pelt_court',name:'Brant Glasswick',region:'Ember Gate',
    move:[39, 2.94, 0, 2.17, 'The padded box opens. Step out of the narrow reflection when the wheel turns.', .35],
    recovery:1.04
  },
  kaia_whet:{
    group:'register',catalog:'register',register:'pelt_court',name:'Kaia Whet',region:'Cinderward',
    move:[49, 1.64, 0, 2.15, 'Kaia raises the stone mitt. Back away before it drops.', .59],
    recovery:1.04
  },
  cairn_maggot:{
    group:'bestiary',name:'Cairn Maggot',region:'Graven March',
    move:[44, 2.56, 0, 1.88, 'The stone rings draw tight. Step aside as the inner coil springs open.', .52],
    recovery:.84
  },
  censer_bat:{
    group:'bestiary',name:'Censer Bat',region:'Hollow Abbey',
    viewHeight:3.45, move:[50, 2.84, 0, 2.11, 'The amber censer flares. Step clear of the frankincense trail before it swings back.', .62],
    recovery:.84
  },
  iri_north:{
    group:'cast',name:'Iri North',region:'Cinderward',
    move:[47, 2.61, 0, 2.14, 'Iri turns her mirror. Step wide before the bright horizon opens.', .62],
    recovery:1.06
  },
  netta_aster:{
    group:'cast',name:'Netta Aster',region:'Hollow Abbey',
    move:[47, 2.01, 0, 2.13, 'The little bells fall silent as Netta draws back her case. Slip past the brass corners.', .57],
    recovery:1.06
  },
  marshlight_midwife:{
    group:'bestiary',name:'Marshlight Midwife',region:'Dunmire',
    move:[40,3.41,0,2.68,'The reed mask opens. Sidestep the three lights.',.68],
    recovery:.78
  },
  enoch_last_lamplighter:{
    group:'cast',name:'Enoch Vale',region:'Hearthmere',
    move:[39,2.43,0,2.36,'Enoch raises the lamp. Step sideways before the six shutters open.',.62],
    recovery:.94
  },
  heel_crab:{
    group:'bestiary',name:'Heel Crab',region:'Graven March',
    move:[46,2.73,0,.808,'The oldest footprint fills with white dust. Leave the print before the claws close.',{radius:.62,engage:2.11}],
    recovery:.94
  },
  hymn_eel:{
    group:'bestiary',name:'Hymn Eel',region:'Dunmire',
    move:[43, 2.82, 0, 2.25, 'The hands spread and the chant rises. Sidestep as the silver threads sweep down.', .58],
    recovery:.94
  },
  stonejaw_vixen:{
    group:'bestiary',name:'Stonejaw Vixen',region:'Graven March',
    move:[41, 1.88, 0, 1.64, 'The vixen turns toward a borrowed voice. Dodge across the rising stone dust as her jaws open.', .57],
    recovery:1.03
  },
  rime_ferret:{
    group:'bestiary',name:'Rime Ferret',region:'Graven March',
    move:[40,2.36,0,.85,'The bead rattles as the ferret backs away. Sidestep when its ears flatten.',.43],
    recovery:.87
  },
  prism_larva:{
    group:'bestiary',name:'Prism Larva',region:'Cinderward',
    move:[42,2.41,0,1.24,'The dark band dips before the jaws surge. Step sideways across the line of light.',.54],
    recovery:.94
  },
  kessa_pale_absence_clerk:{
    group:'cast',name:'Kessa Pale',region:'Hearthmere',
    move:[37,2.41,0,2.32,'Ink spreads over the roll. Step out of line before Kessa points.',.53],
    recovery:.94
  },
  sapmirror_lynx:{
    group:'bestiary',name:'Sap-Mirror Lynx',region:'Cinderward',
    move:[38, 1.95, 0, 1.98, 'The figure under the amber runs half a second ahead. Dodge across the raised claw as the reflection stops.', .56],
    recovery:.86
  },
  ironroot_auroch:{
    group:'bestiary',name:'Ironroot Auroch',region:'Cinderward',
    grazes:[[35,.32,-.78]], finalOffset:.46,
    response:'The second horn hooks upward. Wait for the head to rise before you close in.',
    move:[46,3.07,0,2.547,'A forehoof scores the ground. Step clear of both horn sweeps.',.85],
    recovery:1.14
  },
  warm_cairn_ram:{
    group:'bestiary',name:'Warm-Cairn Ram',region:'Graven March',
    move:[46,3.19,0,1.98,'Gold roads run out along both horns. Cross the lane as the second hoof lands.',.62],
    recovery:1.14
  },
  maw_behind_mercy:{
    group:'bosses',name:'The Maw Behind Mercy',
    training:{vigor:2,endurance:1,strength:2,resolve:2,focus:3},
    move:[51, 2.60, 0, 3.54, 'The fingers part around a dark sun. Move sideways before the middle hands close.', .81],
    recovery:1.14
  },
  iven_slack:{
    group:'cast',name:'Iven Slack',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:3,strength:3,dexterity:1,resolve:1},
    move:[36,2.31,0,2.15,'Iven feels the line and opens his free hand. Clear the ring before the answering beat.', 'ring'],
    recovery:.94
  },
  sella_fen:{
    group:'cast',name:'Sella Fen',region:'Dunmire',
    opponentTraining:{vigor:2,endurance:2,dexterity:1,resolve:3,focus:2},
    move:[46,2.28,0,2.084,'The rushes bow as she lifts the cradle. Dodge sideways before the woven rim surges forward.',.57],
    recovery:1.02
  },
  bram_kettle:{
    group:'cast',name:'Bram Kettle',region:'Cinderward',
    opponentTraining:{vigor:3,endurance:2,strength:4,resolve:1},
    move:[42,1.80,0,2.14,'The copper lid rattles. Step aside as the steam clears and the ladle swings down.',.53],
    recovery:.94
  },
  ren_venn:{
    group:'cast',name:'Ren Venn',region:'Hollow Abbey',
    opponentTraining:{dexterity:2,resolve:4,focus:4},
    move:[43,2.77,0,2.117,'The stylus pauses. Leave the circle before the three marks arrive.',{radius:.602,engage:2.168}],
    recovery:1.02
  },
  tavi_spool:{
    group:'cast',name:'Tavi Spool',region:'Graven March',
    opponentTraining:{endurance:3,dexterity:4,resolve:1,focus:2},
    move:[43,2.29,0,2.19,'The brass wheel turns in reverse. Step across the cloth road before the hem snaps taut.',.49],
    recovery:1.04
  },
  osric_pair:{
    group:'cast',name:'Osric Pair',region:'Graven March',
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:2,resolve:1},
    move:[45,2.39,0,2.26,'Osric separates the pair. Step aside before both sprigs flare.',.65],
    recovery:1.03
  },
  elva_lehr:{
    group:'cast',name:'Elva Lehr',region:'Hearthmere',
    opponentTraining:{endurance:1,dexterity:3,resolve:2,focus:4},
    move:[48, 2.49, 0, 2.14, 'The flawed glass rises into the light. Sidestep as the sunburst forms.', .56],
    recovery:.98
  },
  ruun_mallow:{
    group:'cast',name:'Ruun Mallow',region:'Graven March',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:2,resolve:3,focus:1},
    move:[42,1.86,0,2.21,'The feathers open wide. Step across his path as the right hand sweeps inward.',.56],
    recovery:.97
  },
  pellin_tin:{
    group:'cast',name:'Pellin Tin',region:'Hearthmere',
    opponentTraining:{vigor:3,endurance:1,dexterity:1,resolve:4,focus:1},
    move:[48,2.85,0,2.13,'The cup tips forward. Leave the circle before the water hits the ground.',{radius:.673,engage:2.177}],
    recovery:1.09
  },
  arden_pike_orchard_sexton:{
    group:'cast',name:'Arden Pike',region:'Cairnmarket',
    opponentTraining:{vigor:2,endurance:3,strength:3,dexterity:1,resolve:1},
    move:[50,2.245,0,2.121,'Watch the tied roots. When they fan out above his veil, step past his free hand.',{radius:.586,engage:1.659,centers:[[-.341,1.659]]}],
    recovery:1.188
  },
  tesse_amble_shadow_midwife:{
    group:'cast',name:'Tesse Amble',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:2,dexterity:3,resolve:3,focus:1},
    move:[46,1.24,0,2.11,'Five shutters light in sequence. Step clear as both shadows turn to face you.',.59],
    recovery:1.04
  },
  garth_mora:{
    group:'register',catalog:'register',register:'brine_caravan',name:'Garth Mora',region:'Salt Waste',
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:2,resolve:1},
    move:[47,2.52,0,2.21,'He tilts his ear to the last gourd. Cross the train as the hook drops.',.53],
    recovery:1.01
  },
  vesta_sill:{
    group:'register',catalog:'register',register:'white_wells',name:'Vesta Sill',region:'Salt Waste Frontier',
    opponentTraining:{vigor:1,endurance:2,dexterity:1,resolve:3,focus:3},
    move:[39,2.043,0,2.286,'The bucket rises as she draws back the measure. Step past the copper rim before it falls.',.58],
    recovery:.99
  },
  calder_vestry:{
    group:'register',catalog:'register',register:'bitter_guard',name:'Calder Vestry',region:'Salt Watch',
    opponentTraining:{vigor:3,endurance:2,strength:3,resolve:2},
    move:[55,2.972,0,2.290,'He tips the spoon. Leave the ring before the five salt clusters fall.',{radius:.627,engage:2.345}],
    recovery:1.125
  },
  istel_hake:{
    group:'register',catalog:'register',register:'chain_divers',name:'Istel Hake',region:'Anchor Field',
    opponentTraining:{vigor:2,endurance:2,strength:3,dexterity:2,resolve:1},
    move:[42,2.617,0,2.136,'Istel raises the salt pane. Step clear of the chain before the bell sounds.',.55],
    recovery:1.07
  },
  dorcas_wrenlow:{
    group:'register',catalog:'register',register:'fen_post',name:'Dorcas Wrenlow',region:'Warden Reed',
    opponentTraining:{vigor:1,endurance:3,dexterity:3,resolve:1,focus:2},
    move:[50,2.42,0,2.23,'She reads the pardon by rushlight. Step outside the flare when the seal swings away.',.56],
    recovery:1.02
  },
  anka_mire:{
    group:'register',catalog:'register',register:'lock_brethren',name:'Anka Mire',region:'Sluice Chapel',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:1,resolve:3,focus:2},
    move:[49,1.769,0,2.201,'The pipes spread as the hymn book opens. Move across her path when the fork starts to ring.',.62],
    recovery:1.084
  },
  belda_strake:{
    group:'register',catalog:'register',register:'penny_mourners',name:'Belda Strake',region:'Cairnmarket',
    opponentTraining:{vigor:3,endurance:1,dexterity:1,resolve:3,focus:2},
    move:[49,2.864,0,2.289,'The last bead crosses the frame. Leave the circle before the pennies gather.',{radius:.662,engage:2.202}],
    recovery:1.167
  },
  lida_parry:{
    group:'register',catalog:'register',register:'noon_exiles',name:'Lida Parry',region:'White Meridian',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,focus:3},
    move:[47,3.357,0,2.402,'Lida lifts the lantern above her eyes. Leave the golden road before the shadow arrives.',.61],
    recovery:1.18
  },
  sera_dusk:{
    group:'cast',name:'Sera Dusk',region:'Graven March',
    opponentTraining:{vigor:1,endurance:2,strength:2,dexterity:2,resolve:3},
    move:[44,2.878,0,2.103,'She opens her palm. Step aside before the three summons arrive.',{radius:.586,engage:2.292}],
    recovery:1.0
  },
  mirla_seton:{
    group:'register',catalog:'register',register:'ash_porters',name:'Mirla Seton',region:'Ember Gate',
    opponentTraining:{vigor:3,endurance:3,strength:2,dexterity:1,resolve:1},
    move:[48,2.26,0,2.16,'She drops the red shoulder, then drives straight ahead. Clear the pad as she rises.',.49],
    recovery:1.07
  },
  luthra_sift:{
    group:'register',catalog:'register',register:'cinder_vigil',name:'Luthra Sift',region:'Smothered Kiln',
    opponentTraining:{vigor:2,endurance:1,dexterity:2,resolve:2,focus:3},
    move:[49,2.049,0,2.22,'The wedding thread rises between the hoop and bobbin. Sidestep as it snaps taut.',.58],
    recovery:1.05
  },
  stellan_kay:{
    group:'register',catalog:'register',register:'glass_witnesses',name:'Stellan Kay',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:1,endurance:1,dexterity:3,resolve:2,focus:3},
    move:[55,2.53,0,2.64,'The shutters close, then seven splinters rise over the glass. Move across the arc as they turn.',.57],
    recovery:1.17
  },
  ursella_finch:{
    group:'register',catalog:'register',register:'pale_assize',name:'Ursella Finch',region:'Pale Measure',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:1,resolve:4,focus:1},
    move:[49,3.192,0,2.09,'Ursella raises the bitten loaf. Sidestep the golden paw print when the wax pan drops.',.54],
    recovery:1.15
  },
  ada_quill:{
    group:'cast',name:'Ada Quill',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:1,dexterity:4,resolve:1,focus:3},
    move:[54,2.937,0,2.214,'She raises the quill and fans her wings. Sidestep the red seal.',{radius:.536,engage:2.401}],
    recovery:1.125
  },
  elian_toll:{
    group:'cast',name:'Elian Toll',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:2,strength:3,resolve:2,focus:1},
    move:[50,2.43,0,2.31,'His palm leaves the bell in his chest. Slip past the ribbons as the pinions open.',.57],
    recovery:1.08
  },
  mother_tallow:{
    group:'cast',name:'Mother Tallow',region:'Hollow Abbey',
    opponentTraining:{vigor:3,endurance:1,strength:1,resolve:2,focus:3},
    move:[43,1.58,0,2.261,'The wings rise over the halo. Slip past the cup as the quills fold.',.61],
    recovery:.98
  },
  cera_loom:{
    group:'cast',name:'Cera Loom',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:2,dexterity:3,resolve:2,focus:2},
    move:[45,3.428,0,2.324,'Cera draws a stitch from her throat. Step clear of the red cord before the gold loops tighten.',.49],
    recovery:1.07
  },
  tomas_vane:{
    group:'cast',name:'Tomas Vane',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:2,dexterity:2,resolve:1,focus:4},
    move:[52,2.17,0,2.54,'Tomas lifts the vane above his horn. Step across the pennant as he drives the standard down.',.51],
    recovery:1.19
  },
  iria_lens:{
    group:'cast',name:'Iria Lens',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:1,dexterity:3,resolve:1,focus:4},
    move:[54,3.157,0,2.29,'She turns her gaze from the glass. Roll across the blue rosette.',{radius:.553,engage:2.604}],
    recovery:1.125
  },
  dane_crook:{
    group:'cast',name:'Dane Crook',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:3,strength:3,resolve:1,focus:1},
    move:[52,2.51,0,2.39,'He closes the offering hand. Step inside the arc when the suspended bell swings back.',.55],
    recovery:1.09
  },
  edda_key:{
    group:'cast',name:'Edda Key',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:3,resolve:3,focus:1},
    move:[37,1.635,0,2.307,'The master key rises. Circle the shaft before she drives it home and turns the lock.',.58],
    recovery:.94
  },
  aurel_seam:{
    group:'cast',name:'Aurel Seam',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:3,resolve:1,focus:1},
    move:[47,3.395,0,2.576,'Aurel raises the corner of a shroud. Move outside the golden doorway when the linen unfolds.',.53],
    recovery:1.11
  },
  pella_salt:{
    group:'cast',name:'Pella Salt',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:1,resolve:3,focus:1},
    move:[54,2.707,0,2.314,'One pan rises as the staff tilts. Roll clear of the white disc.',{radius:.574,engage:2.133,centers:[[.098,2.133]]}],
    recovery:1.125
  },
  cyr_dial:{
    group:'cast',name:'Cyr Dial',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:2,dexterity:1,resolve:2,focus:4},
    move:[54,2.57,0,2.37,'He looks toward the missing hour. Move past the falling sand as the long hand reverses.',.54],
    recovery:1.11
  },
  linn_spoke:{
    group:'cast',name:'Linn Spoke',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:3,strength:3,dexterity:1,resolve:1},
    move:[45,1.812,0,2.302,'The beds turn backwards. Clear the rim as Linn tips the wheel towards you.',.64],
    recovery:1.03
  },
  orel_thorn:{
    group:'cast',name:'Orel Thorn',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:1,strength:2,dexterity:2,resolve:2,focus:1},
    move:[49,3.429,0,2.593,'Orel raises his graft and shows the ring under his cuff. Step aside as the thorn halo opens.',.59],
    recovery:1.14
  },
  ansa_fan:{
    group:'cast',name:'Ansa Fan',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:2,dexterity:3,resolve:1,focus:3},
    move:[47,1.64,0,2.32,'The red eye folds shut. Back away from the sweep as her fan opens.',.76],
    recovery:1.06
  },
  sister_sile:{
    group:'cast',name:'Sister Sile',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:2,dexterity:1,resolve:3,focus:2},
    move:[56,2.42,0,2.34,'Sile raises the basin. Cross the rising steam before five white drops fall.',.54],
    recovery:1.24
  },
  kell_argo_steward_shared_exhale:{
    group:'cast',name:'Kell Argo',region:'Ember Gate',
    opponentTraining:{vigor:2,endurance:3,strength:3,dexterity:1,resolve:1},
    move:[54,2.869,0,2.114,'Both dials spin. Step out before the rings meet.',{radius:.623,engage:2.246}],
    recovery:1.125
  },
  tava_orr_weight_clerk:{
    group:'cast',name:'Tava Orr',region:'Pale Measure',
    opponentTraining:{vigor:1,endurance:2,dexterity:3,resolve:2,focus:2},
    move:[50,2.48,0,2.11,'She lifts the frames to judge the distance. Pass the glass when the inner frame turns.',.54],
    recovery:1.06
  },
  tesk_marrow_ebb_counter:{
    group:'cast',name:'Tesk Marrow',region:'Anchor Field',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:1,resolve:3,focus:1},
    move:[40,1.779,0,2.12,'The weights rise as Tesk draws back the beam. Step past the pans when the slings swing forward.',.59],
    recovery:.96
  },
  orrin_wake:{
    group:'cast',name:'Orrin Wake',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:1,dexterity:2,resolve:3,focus:2},
    move:[53,3.184,0,2.313,'Orrin draws the little wings over the cot. Step outside the flight of moths as they open.',.83],
    recovery:1.23
  },
  della_quorum_unseated_cost:{
    group:'cast',name:'Della Quorum',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:1,resolve:3,focus:2},
    move:[49,2.47,0,2.13,'Della lifts the dated seals on her sleeve. Slip aside as the three lines straighten.',.58],
    recovery:1.08
  },
  cail_orren_executor_face_without_body:{
    group:'cast',name:'Cail Orren',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:2,resolve:2,focus:2},
    move:[43,2.858,0,2.11,'Cail opens the brass dividers and draws an arc. Move across the line before the last mark appears.',.84],
    recovery:1.14
  },
  subcanon_liora_seventh_apology:{
    group:'cast',name:'Subcanon Liora',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:1,dexterity:2,resolve:2,focus:4},
    move:[50,2.36,0,2.13,'The landscapes fold away, one pair at a time. Step aside as the glass opens and her palm rises.',.54],
    recovery:1.04
  },
  sister_calve_unlit_hospice:{
    group:'cast',name:'Sister Calve',region:'Hearthmere',
    opponentTraining:{vigor:3,endurance:2,dexterity:1,resolve:2,focus:2},
    move:[45,2.129,0,2.106,'Watch the pans rise. Slip inside the swing as the brass case comes down.',{radius:.594,engage:1.535,centers:[[-.139,1.535]]}],
    recovery:1.421
  },
  tor_vannic_defector_of_dawn:{
    group:'cast',name:'Tor Vannic',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:2,strength:2,dexterity:1,resolve:1,focus:3},
    move:[49,2.639,0,2.098,'The shutters open behind his shoulders. Leave the line of dawn as he turns his wrist.',.67],
    recovery:1.15
  },
  nima_sorn_keeper_of_one_shadow:{
    group:'cast',name:'Nima Sorn',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:3,resolve:2,focus:2},
    move:[50,1.32,0,2.479,'Watch the brass pointer wind back. Circle away before the gauge swings forward.',.391],
    recovery:1.23
  },
  oren_lusk_last_calendarer:{
    group:'cast',name:'Oren Lusk',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:1,resolve:3,focus:2},
    move:[51,2.55,0,2.00,'Oren checks the middle dial. Step aside as the loose pages snap together.',.49],
    recovery:.98
  },
  mira_drel_bearer_of_margin_four:{
    group:'cast',name:'Mira Drel',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:2,resolve:2,focus:2},
    move:[54,1.52,0,2.091,'Mira draws her bracer to her chest. Pass her open hand as the fourth band turns.',.82],
    recovery:.96
  },
  fenn_vargo_counter_of_teeth:{
    group:'cast',name:'Fenn Vargo',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:2,strength:3,dexterity:1,resolve:2},
    move:[47,2.65,0,2.079,'When the counters flare, step out before he names the eleventh ration.',{radius:.559,engage:2.091}],
    recovery:1.02
  },
  pella_vein_keeper_of_last_failure:{
    group:'cast',name:'Pella Vein',region:'Hearthmere',
    grazes:[[36,.12],[43,.14],[50,.17],[57,.21]],
    opponentTraining:{vigor:2,endurance:2,strength:3,dexterity:1,resolve:1,focus:1},
    move:[64,2.49,0,2.118,'She opens the hand one finger at a time. Pass behind the first spark.',{radius:.495,engage:1.995,centers:[[-.44,1.995],[-.22,1.995],[0,1.995],[.22,1.995],[.44,1.995]]}],
    recovery:1.16
  },
  solenne_marrow_child_of_both_skies:{
    group:'cast',name:'Solenne Marrow',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:1,dexterity:2,resolve:3,focus:2},
    move:[50,1.11,0,2.134,'The light gathers under her hand. Step across the bright ribs before her palm opens.',.361],
    recovery:1.23
  },
  roa_nullstreet_seventh_tenant:{
    group:'cast',name:'Roa Nullstreet',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:1,focus:2},
    move:[50,1.63,0,2.098,'Roa draws her bag aside. Slip past her reaching hand as the keys swing out.',.81],
    recovery:.99
  },
  bek_tallow_patient_zero_of_policy:{
    group:'cast',name:'Bek Tallow',region:'Hearthmere',
    opponentTraining:{vigor:3,endurance:2,strength:1,dexterity:1,resolve:2,focus:1},
    move:[49,1.683,0,2.101,'The clerk raises an empty hand. Slip past that shoulder as the tokens slide into place.',{radius:.651,engage:1.032,centers:[[.086,1.032]]}],
    recovery:1.412
  },
  pell_nacreyear_road_witness:{
    group:'cast',name:'Pell Nacreyear',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:2,resolve:2,focus:3},
    move:[49,2.378,0,1.460,'Watch the raised fingers. Step off the chalk road before the tenth turn.',.67],
    recovery:1.15
  },
  gannet_triune_veto_clerk:{
    group:'cast',name:'Gannet Triune',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:2,strength:2,dexterity:1,resolve:2,focus:1},
    move:[45,2.23,0,2.093,'Gannet raises one glove, then the other. Step wide as the third swings free.',.55],
    recovery:.95
  },
  roen_fitch_dusk_gardener:{
    group:'cast',name:'Roen Fitch',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:2,resolve:2,focus:2},
    move:[53,3.087,0,2.100,'When his palms part, the graft leaves the glass. Step across its path before the flower opens.',{radius:.614,engage:2.473,centers:[[-.273,2.473]]}],
    recovery:1.394
  },
  tima_vale_twice_born:{
    group:'cast',name:'Tima Vale Twice-Born',region:'Graven March',
    opponentTraining:{vigor:2,endurance:1,dexterity:2,resolve:3,focus:2},
    move:[50,1.12,0,2.134,'The cuffs draw together. Step aside when the hand rises to close the door.',.377],
    recovery:1.23
  },
  parn_exit_law:{
    group:'cast',name:'Parn Exit-Law',region:'Graven March',
    opponentTraining:{vigor:3,endurance:2,strength:1,dexterity:1,resolve:2,focus:1},
    move:[49,2.43,0,2.129,'The latch turns on Parn’s chest. Step sideways as the little door opens.',.64],
    recovery:1.02
  },
  meret_spall_night_engineer:{
    group:'cast',name:'Meret Spall',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:2,strength:3,dexterity:1,resolve:1,focus:1},
    move:[49,2.379,0,2.086,'The lamps open one by one. Move sideways before the seventh lights.',.67],
    recovery:1.15
  },
  bessa_vein_weather_bailiff:{
    group:'cast',name:'Bessa Vein',region:'Hearthmere',
    grazes:[[39,.25],[48,.30]],
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:1,focus:2},
    move:[57,2.702,0,2.094,'When the vane folds, move against the copper streamers. Three squalls land in succession.',{radius:.53,engage:2.172,centers:[[.377,2.172],[0,2.172],[-.377,2.172]]}],
    recovery:1.12
  },
  nell_orrery_minute_widow:{
    group:'cast',name:'Nell Orrery',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:1,resolve:2,focus:3},
    move:[51,1.72,0,2.087,'Nell lifts the little sun. Step past her brass cuff as the three rings cross.',.81],
    recovery:1.01
  },
  vekh_tallowmouth_appetite_assessor:{
    group:'cast',name:'Vekh Tallowmouth',region:'Graven March',
    opponentTraining:{vigor:2,endurance:2,strength:2,dexterity:1,resolve:1,focus:2},
    move:[54,1.844,0,2.078,'The rib counters slide and both palms open. Pass beneath either elbow before his hands meet.',{radius:.636,engage:1.208,centers:[[-.061,1.208]]}],
    recovery:1.411
  },
  cera_invi_probate_advocate:{
    group:'cast',name:'Cera Invi',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:2,resolve:2,focus:2},
    move:[50,1.31,0,2.125,'Watch the second ivory hinge. Step away as it unfolds.',.411],
    recovery:1.23
  },
  iro_pennant_without_wind:{
    group:'cast',name:'Iro',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:1,focus:2},
    move:[52,2.36,0,2.262,'The bells tilt as Iro lifts the pennant. Slip past the brass foot as it sweeps forward.',.48],
    recovery:1
  },
  dara_kest_heat_mourner:{
    group:'cast',name:'Dara Kest',region:'Graven March',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:1,resolve:3,focus:1},
    move:[49,2.580,0,2.093,'The pale heel lifts. Clear the frost line before the sixth pine breaks through.',.67],
    recovery:1.15
  },
  moth_winn_surname_ferryman:{
    group:'cast',name:'Moth Winn',region:'Dunmire',
    opponentTraining:{vigor:2,endurance:2,strength:2,dexterity:2,resolve:1,focus:1},
    move:[44,2.296,0,2.178,'When the lamp pitches back, leave the path of the dipping pole.',.327],
    recovery:1.21
  },
  mayor_sile_rusk_chimney_elected:{
    group:'cast',name:'Mayor Sile Rusk',region:'Cinderward',
    opponentTraining:{vigor:3,endurance:2,strength:1,dexterity:1,resolve:2,focus:1},
    move:[51,1.75,0,2.077,'Five ballots lift under the red plates. Step aside as Sile brings her palm down.',.81],
    recovery:1.04
  },
  ader_coil_deaf_bellwright:{
    group:'cast',name:'Ader Coil',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:1,strength:3,dexterity:1,resolve:2,focus:1},
    move:[55,2.182,0,2.148,'He raises the hand with the cracked mallet. Move past his free hand before the downswing.',{radius:0.647,engage:1.535,centers:[[-0.192,1.535]]}],
    recovery:1.499
  },
  elian_brine_mirror_husband:{
    group:'cast',name:'Elian Brine',region:'Mirror-Salt Waste',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:1,resolve:2,focus:2},
    move:[50,1.73,0,2.110,'Sidestep as he turns the empty mirror toward you.',.411],
    recovery:1.23
  },
  latch_vey_counterfactual_lamplighter:{
    group:'cast',name:'Latch Vey',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:1,focus:2},
    move:[46,2.47,0,1.957,'Latch shields the lamp. Step sideways as the wick flashes through the open fingers.',.48],
    recovery:1
  },
  leto_fain_custodian_unclaimed_symptoms:{
    group:'cast',name:'Leto Fain',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:2,resolve:2,focus:2},
    move:[49,2.203,0,2.092,'Watch the raised palm. Break the line before the sixth seal opens.',.67],
    recovery:1.15
  },
  drom_hesh_boundary_host:{
    group:'cast',name:'Drom Hesh',region:'Hearthmere',
    grazes:[[39,.18],[47,.21],[55,.24]],
    opponentTraining:{vigor:3,endurance:2,strength:1,dexterity:1,resolve:2,focus:1},
    move:[63,2.766,0,2.126,'When the rods lift, clear the four corners of his survey.',{radius:.475,engage:2.081,centers:[[-.29,1.872],[.29,1.872],[.29,2.291],[-.29,2.291]]}],
    recovery:1.24
  },
  sorel_vane_pilot_dry_anchors:{
    group:'cast',name:'Sorel Vane',region:'Anchor Field',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:2,resolve:1,focus:2},
    move:[50,1.64,0,2.082,'Sorel raises the chart. Cross behind her outstretched glove as the chains swing.',.84],
    recovery:1.04
  },
  mera_wold_keeper_borrowed_sight:{
    group:'cast',name:'Mera Wold',region:'Warden Reed',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:2,resolve:1,focus:2},
    move:[61,1.736,0,2.097,'Watch the reed fan. When the leaves part, cross behind the three mirrors.',{radius:0.618,engage:1.118,centers:[[0.182,1.118]]}],
    recovery:1.581
  },
  pera_knell_architect_word_before:{
    group:'cast',name:'Pera Knell',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:2,strength:2,dexterity:1,resolve:2,focus:1},
    move:[50,1.59,0,2.109,'Follow her lifted fingers. Move as she brings the vessel forward.',.411],
    recovery:1.23
  },
  nerin_quay_diver_missing_toll:{
    group:'cast',name:'Nerin Quay',region:'Gloamharbor',
    opponentTraining:{vigor:2,endurance:1,strength:2,dexterity:2,resolve:1,focus:2},
    move:[48,2.55,0,1.929,'Nerin listens to the three shells. Slip past the ring of foam when the bell answers.',.56],
    recovery:1
  },
  vela_shale_surveyor_owns_no_ground:{
    group:'cast',name:'Vela Shale',region:'The Graven Road',
    opponentTraining:{vigor:1,endurance:2,strength:2,dexterity:2,resolve:2,focus:1},
    move:[49,1.975,0,2.105,'Vela sights the boundary. Sidestep the first marker before the far corner closes.',.67],
    recovery:1.15
  },
  vara_oss_stiller_last_returns:{
    group:'cast',name:'Vara Oss',region:'Salt Watch',
    opponentTraining:{vigor:3,endurance:1,strength:1,dexterity:1,resolve:2,focus:2},
    move:[53,2.962,0,2.092,'When the cup turns over, leave the ring of white brine.',{radius:.65,engage:2.312}],
    recovery:1.23
  },
  senn_avir_residue_orderly:{
    group:'cast',name:'Senn Avir',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:1,resolve:3,focus:2},
    move:[51,1.62,0,2.099,'Senn covers the vial and raises a glove. Pass the red sleeve before the fingers open.',.83],
    recovery:1.03
  },
  orra_dell_night_invitations:{
    group:'cast',name:'Orra Dell',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:1,strength:2,dexterity:1,resolve:2,focus:2},
    move:[49,2.318,0,2.113,'Orra folds her hands at the hearth. Evade the outward line of coals before the fourth flare.',.67],
    recovery:1.15
  },
  pel_reed_safe_cell_keeper:{
    group:'cast',name:'Pel Reed',region:'Warden Reed',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:1,resolve:2,focus:2},
    move:[50,1.23,0,2.122,'Move aside as his raised hand sweeps past the cell tags.',.411],
    recovery:1.23
  },
  iress_pike_thaw_witness:{
    group:'cast',name:'Iress Pike',region:'Cairnmarket',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:3,resolve:1,focus:2},
    move:[49,2.805,0,2.108,'When the bell tilts, step outside the flowers before they open.',{radius:.592,engage:2.213}],
    recovery:1.19
  },
  mora_quay_dry_berth_steward:{
    group:'cast',name:'Mora Quay',region:'Gloamharbor',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:2,resolve:2,focus:1},
    move:[48,2.04,0,1.963,'Mora counts the four boat tags. Dodge when the bell swings back and the ferrule rises.',.51],
    recovery:1
  },
  brin_oss_return_water_carrier:{
    group:'cast',name:'Brin Oss',region:'Salt Watch',
    opponentTraining:{vigor:3,endurance:1,strength:2,dexterity:1,resolve:1,focus:2},
    move:[52,1.94,0,2.080,'The two weights fall together. Step to the side as Brin inclines the arch.',.82],
    recovery:1.06
  },
  rin_waymark:{
    group:'cast',name:'Rin Waymark',region:'Dunmire',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:2,resolve:2,focus:1},
    move:[49,2.213,0,2.178,'Rin lays the short measure across the road. Step outside the long sweep.',.67],
    recovery:1.15
  },
  elo_veer:{
    group:'cast',name:'Elo Veer',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:1,strength:2,dexterity:1,resolve:2,focus:2},
    move:[50,1.41,0,2.111,'Watch the cord tighten. Step out as the weight swings forward.',.411],
    recovery:1.23
  },
  ilse_crow:{
    group:'cast',name:'Ilse Crow',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:3,resolve:2,focus:1},
    move:[44,2.474,0,2.09,'When the wax opens, step aside as the folded crow takes flight.',.312],
    recovery:1.14
  },
  garran_low:{
    group:'cast',name:'Garran Low',region:'Graven March',
    opponentTraining:{vigor:3,endurance:2,strength:1,dexterity:1,resolve:2,focus:1},
    move:[48,2.66,0,2.147,'Garran checks the needle. Leave the line of the dial as the lid flips upright.',.62],
    recovery:1
  },
  orris_pale:{
    group:'cast',name:'Orris Pale',region:'Cinderward',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:2,resolve:2,focus:2},
    move:[50,1.69,0,2.072,'Orris lifts the vial to his eye. Slip past the bottle as the ash leaves the dish.',.84],
    recovery:1.06
  },
  mott_vane:{
    group:'cast',name:'Mott Vane',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:2,resolve:2,focus:1},
    move:[50,1.89,0,2.004,'Mott shifts his weight onto the back foot. Move past his empty hand as he swings the travelling case.',.88],
    recovery:1.08
  },
  wound_scribe_keth:{
    group:'cast',name:'Wound-Scribe Keth',region:'Dunmire',
    opponentTraining:{vigor:2,endurance:1,dexterity:3,resolve:1,focus:3},
    move:[49,1.377,0,1.844,'The margins turn one at a time. Slip behind the open page before both thorns reach forward.',.58],
    recovery:1.23
  },
  ilar_rook_unhoused_shadow:{
    group:'cast',name:'Ilar Rook',region:'Dunmire',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:2,focus:1},
    move:[51,2.619,0,2.133,'Slip aside when the bronze seal rises from his chest.',{radius:.427,engage:2.192}],
    recovery:1.23
  },
  davren_holt_widower_of_unrecorded_wife:{
    group:'cast',name:'Davren Holt',region:'Hearthmere',
    opponentTraining:{vigor:3,endurance:1,strength:1,dexterity:1,resolve:3,focus:1},
    move:[50,1.418,0,2.037,'Watch the wedding hand as he reaches for the empty sleeve.',.411],
    recovery:1.23
  },
  mara_quoin_counter_deed:{
    group:'cast',name:'Mara Quoin',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:3,resolve:2,focus:1},
    move:[48,2.37,0,1.941,'Mara turns the hinges of her glove. Step past the light that slips through her fingers.',.48],
    recovery:1.09
  },
  jorem_mortality_bearer:{
    group:'cast',name:'Jorem Mortality-Bearer',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:2,strength:2,dexterity:1,resolve:3,focus:1},
    move:[60,1.967,0,2.117,'He raises the cuff. Pass his empty hand before the jaws snap shut.',{radius:0.623,engage:1.344,centers:[[-0.196,1.344]]}],
    recovery:1.638
  },
  king_ash_without_country:{
    group:'bosses',name:'The King of Ash Without a Country',
    training:{vigor:3,endurance:2,strength:1,resolve:2,focus:2},
    grazes:[[53,.27]],
    move:[57,2.87,0,2.43,'The chairs turn for two successive votes. Leave the aisle before the first and stay clear through the second.',.68],
    recovery:1.19
  },
  sava_quiet_thirteenth_auditor:{
    group:'cast',name:'Sava Quiet',region:'Hearthmere',
    opponentTraining:{endurance:2,dexterity:3,resolve:1,focus:4},
    move:[48,2.22,0,2.12,'Her two counting fingers split apart. Step across the open palm as the last ballot rises.',.53],
    recovery:.96
  },
  eri_cinderglass_descendant_in_dispute:{
    group:'cast',name:'Eri Cinderglass',region:'Cinderward',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:3,resolve:2},
    move:[53,2.920,0,2.117,'Seven keys rise. Step aside before the oak leaves the glass.',{radius:.603,engage:2.317}],
    recovery:1.083
  },
  ilyen_doorborn_outer_age:{
    group:'cast',name:'Ilyen Doorborn',region:'Graven March',
    opponentTraining:{vigor:2,endurance:1,dexterity:1,resolve:4,focus:2},
    move:[34,1.42,0,2.096,'Light spills through the door in her coat. Sidestep the reaching hand.',.55],
    recovery:.95
  },
  orra_rain_in_ribs:{
    group:'cast',name:'Orra Rain-in-Ribs',region:'Graven March',
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:2,focus:1},
    move:[47,2.251,0,2.029,'The eaves lift as the lungs fill. Sidestep before Orra releases the rain.',.667],
    recovery:1.12
  },
  prince_thirteen_throats:{
    group:'bosses',name:'The Prince of Thirteen Throats',
    training:{vigor:2,endurance:1,strength:1,resolve:2,focus:4},
    move:[55,2.46,0,3.91,'Twelve silver mouths draw breath. Step out of the gold lane when the circle tips.',.69],
    recovery:1.12
  },
  edris_fold:{
    group:'cast',name:'Edris Fold',region:'Hearthmere',
    opponentTraining:{vigor:1,dexterity:2,resolve:3,focus:4},
    move:[40,2.53,0,2.12,'The ledger opens to eleven entries. Back away before the scorched pages fan out.',.57],
    recovery:1.02
  },
  brackish_mimic:{
    group:'bestiary',name:'Brackish Mimic',region:'Veil Coast',
    move:[42,2.84,0,2.66,'Foam climbs its back. Step out of the forked shadow.',.54],
    recovery:.93
  },
  ash_tenant:{
    group:'bestiary',name:'Ash Tenant',region:'Graven March',
    move:[42,2.08,0,2.68,'The kiln hatch swings wide. Sidestep the closing hands.',.58],
    recovery:1.08
  },
  linen_moth:{
    group:'bestiary',name:'Linen Moth',region:'Hollow Abbey',
    move:[47,2.306,0,2.397,'The upper wings draw back and the feelers lift. Pass beside the breast before the censer swings out.',{radius:.711,engage:1.595,centers:[[.147,1.595]]}],
    recovery:1.387
  },
  basin_skate:{
    group:'bestiary',name:'Basin Skate',region:'Hearthmere',
    move:[50,1.61,0, .508,'Dodge the bead as both opals tilt inward.',.554],
    recovery:1.16
  },
  chalice_adder:{
    group:'bestiary',name:'Chalice Adder',region:'Hollow Abbey',
    move:[49,1.795,0,1.644,'The flanges lift as the neck coils. Slip sideways before the rim tips forward.',.67],
    recovery:1.15
  },
  cradle_spider:{
    group:'bestiary',name:'Cradle Spider',region:'Hollow Abbey',
    move:[51,3.029,0,2.241,'When the hooks spread, move past the edge of the golden web.',{radius:.569,engage:2.46}],
    recovery:1.18
  },
  mercy_heron:{
    group:'bestiary',name:'Mercy Heron',region:'Hearthmere',
    move:[48,2.48,0,2.616,'The heron cups a bead of water in its bill. Cross the line of falling drops before the neck straightens.',.84],
    recovery:1.03
  },
  vigil_stag:{
    group:'bestiary',name:'Vigil Stag',region:'Hollow Abbey',
    move:[64,3.054,0,2.902,'When the tags stir, leave the ring before the last name sounds.',{radius:.673,engage:2.381}],
    recovery:1.22
  },
  votive_hound:{
    group:'bestiary',name:'Votive Hound',region:'Hearthmere',
    move:[49,3.048,0,1.838,'Its candles wink out one by one. Step off the wax path before the last flame falls.',.67],
    recovery:1.15
  },
  processional_ram:{
    group:'bestiary',name:'Processional Ram',region:'Hollow Abbey',
    move:[54,2.681,0,2.530,'The hospice bell sounds as the forehoof rises. Cross the lowered horns before the gate chimes back.',{radius:.733,engage:1.948,centers:[[-.096,1.948]]}],
    recovery:1.655
  },
  testament_crane:{
    group:'bestiary',name:'Testament Crane',region:'Hollow Abbey',
    move:[48,2.46,0,2.683,'A loose testament flutters below the lifted foot. Pass the gold nib as the neck bows.',.83],
    recovery:1.08
  },
  wick_fox:{
    group:'bestiary',name:'Wick Fox',region:'Hollow Abbey',
    move:[50,1.28,0,1.704,'Watch the stolen wick. Step across the muzzle as the three flames swell.',.418],
    recovery:1.05
  },
  suture_scorpion:{
    group:'bestiary',name:'Suture Scorpion',region:'Hollow Abbey',
    move:[47,2.29,0,1.711,'The pincers part and the threads lift. Step wide before the two needles meet.',.49],
    recovery:.93
  },
  shrine_bison:{
    group:'bestiary',name:'Shrine Bison',region:'Hollow Abbey',
    move:[51,2.35,0,2.445,'The sealed notes swing forward as the horns dip. Step across the charge before the pearl rolls.',.74],
    recovery:1.27
  },
  tallow_kid:{
    group:'bestiary',name:'Tallow Kid',region:'Hearthmere',
    move:[48,2.246,0,1.820,'Smoke draws inward from both wicks. Circle the trailing hoof before the flare.',{radius:.499,engage:1.747,centers:[[-.029,1.747]]}],
    recovery:1.291
  },
  rain_gable:{
    group:'bestiary',name:'Rain Gable',region:'Hearthmere',
    move:[50,1.41,0,1.721,'Step under the dry eave when the other side starts to drip.',.554],
    recovery:1.16
  },
  ridgecock:{
    group:'bestiary',name:'Ridgecock',region:'Hearthmere',
    move:[46,1.72,0,1.832,'The tail arrow settles. Step against its bearing before the comb sparks.',.84],
    recovery:.92
  },
  cantor_in_oak:{
    group:'bestiary',name:'Cantor in Oak',region:'Hollow Abbey',
    move:[48,3.05,0,2.318,'Watch the choir wings rise. Slip past the low arm as the other hook falls.',.62],
    recovery:1.07
  },
  snuffcap:{
    group:'bestiary',name:'Snuffcap',region:'Hollow Abbey',
    move:[49,1.899,0,.991,'Watch which side of the rim lifts. Dodge toward the low edge.',.67],
    recovery:1.15
  },
  reliquary_beetle:{
    group:'bestiary',name:'Reliquary Beetle',region:'Hollow Abbey',
    move:[51,1.953,0,1.674,'When the pearl case closes, sidestep the opening jaws.',.234],
    recovery:1.18
  },
  sleet_tusker:{
    group:'bestiary',name:'Sleet Tusker',region:'Graven March',
    grazes:[[32,.369]],
    move:[57,2.938,0,2.388,'Watch the water in each tusk. Step toward the flowing side, then cross again as the other channel freezes.',{radius:.7,engage:2.238,centers:[[-.042,2.228],[.185,2.238]]}],
    recovery:1.421
  },
  yardling:{
    group:'bestiary',name:'Yardling',region:'Graven March',
    grazes:[[44,.25],[52,.30]],
    move:[60,2.646,0,1.424,'When the brass survey pin tilts, cut inside the turn before the last roll.',{radius:.535,engage:2.11,centers:[[-.415,2.089],[-.004,2.11],[.414,2.11]]}],
    recovery:1.13
  },
  pikeflower:{
    group:'bestiary',name:'Pikeflower',region:'Graven March',
    move:[46,2.19,0,1.907,'The longest petal lifts first. Circle under an outer bloom as the center opens.',.74],
    recovery:1.01
  },
  satchel_jack:{
    group:'bestiary',name:'Satchel Jack',region:'Graven March',
    move:[50,1.28,0,1.685,'Follow the dispatch tube. Cross behind the forefeet when they lift.',.397],
    recovery:1.11
  },
  knotjaw:{
    group:'bestiary',name:'Knotjaw',region:'Dunmire',
    move:[47,2.21,0,1.591,'The side jaws open together. Step away from the pale ring as the middle neck uncoils.',.54],
    recovery:.93
  },
  recess_hound:{
    group:'bestiary',name:'Recess Hound',region:'Cinderward',
    move:[49,2.978,0,1.499,'The pointer passes the empty mark. Cross behind the blank tooth before the whistle blows.',.67],
    recovery:1.15
  },
  quarantine_bosun:{
    group:'bestiary',name:'Quarantine Bosun',region:'Veil Coast Frontier',
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:1,resolve:1,focus:1},
    move:[59,2.649,0,2.795,'Watch the capstan lock. Step inside the circle by the slack hand before the anchor falls.',{radius:.617,engage:2.032,centers:[[-.165,2.032]]}],
    recovery:1.374
  },
  captain_under_keel:{
    group:'bestiary',name:'Captain Under the Keel',region:'Veil Coast Frontier',
    move:[50,1.88,0,2.841,'Watch the captain’s mouth. Cross the keel as the two ends bank.',.585],
    recovery:1.32
  },
  fleet_one_shadow:{
    group:'bosses',catalog:'bestiary',name:'The Fleet in One Shadow',region:'Veil Coast Frontier',
    regionalCoats:true,training:{vigor:2,endurance:2,strength:1,dexterity:3,resolve:2},
    move:[52,3.04,0,2.696,'When the chain flashes, leave the center before the iron flukes fold together.',.71],
    recovery:1.27
  },
  gantry_elk:{
    group:'bestiary',name:'Gantry Elk',region:'Veil Coast',
    move:[59,2.89,0,2.702,'The skiff lists before the antlers rake. Pass along the high side.',{radius:.68,engage:2.21,centers:[[.11,2.21]]}],
    recovery:1.1
  },
  silhouette_press:{
    group:'bestiary',name:'Silhouette Press',region:'Veil Coast',
    move:[51,2.56,0,1.71,'Mist gathers between the bronze plates. Circle past the free arms before the plates snap shut.',.69],
    recovery:1.05
  },
  shuttleback:{
    group:'bestiary',name:'Shuttleback',region:'Salt Waste',
    move:[49,2.966,0,1.743,'The shuttle crosses its chest. Pass through the row it has just woven.',.67],
    recovery:1.15
  },
  upstream_widow:{
    group:'bestiary',name:'Upstream Widow',region:'Dunmire',
    move:[63,2.90,0,2.561,'When the sentence runs backward, leave the ring of bubbles before the first word closes it.',{radius:.689,engage:2.211}],
    recovery:1.17
  },
  culvert_bishop:{
    group:'bestiary',name:'Culvert Bishop',region:'Dunmire',
    move:[50,1.99,0,2.999,'Watch the arch. Move to the dry side when its crossing waters rush forward.',.624],
    recovery:1.22
  },
  keeper_beneath_grate:{
    group:'bestiary',name:'Keeper Beneath the Grate',region:'Dunmire',
    move:[60,3.299,0,3.116,'Close as the brass key shines. Slip across the grate when the key trades places.',{radius:.724,engage:2.575,centers:[[.318,2.575]]}],
    recovery:1.416
  },
  direction_eater:{
    group:'bestiary',name:'Direction Eater',region:'Salt Waste Frontier',
    move:[44,2.88,0,2.476,'The chest teeth fold back. Step aside when the dark point turns towards you.',.57],
    recovery:.98
  },
  destination_without_land:{
    group:'bosses',catalog:'bestiary',name:'Destination Without Land',region:'Salt Waste Frontier',
    regionalCoats:true,training:{vigor:2,endurance:1,strength:1,resolve:2,focus:4},
    move:[54,3.16,0,3.26,'Watch the four silver tolls. Leave the arch as the cords swing into line.',.66],
    recovery:1.18
  },
  signal_mate:{
    group:'bestiary',name:'Signal Mate',region:'Veil Coast Frontier',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:1,focus:2},
    move:[49,3.103,0,2.483,'The flags lift in turn. Interrupt a flag or leave the path of the answering shadows.',.67],
    recovery:1.15
  },
  tally_corpse:{
    group:'bestiary',name:'Tally Corpse',region:'Graven March',
    opponentTraining:{vigor:2,endurance:1,strength:2,dexterity:4,resolve:1},
    move:[76,2.451,0,2.383,'Count four marks on the breast. Slip sideways on the fifth as both points sweep forward.',{radius:.628,engage:1.823,centers:[[-.182,1.823]]}],
    recovery:1.125
  },
  plumb_line_butcher:{
    group:'bestiary',name:'Plumb-Line Butcher',region:'Graven March',
    opponentTraining:{vigor:2,endurance:2,strength:3,dexterity:1,resolve:1,focus:1},
    move:[58,2.819,0,2.926,'Move against the rising cord before the weight finds the floor.',{radius:.584,engage:2.235,centers:[[.181,2.235]]}],
    recovery:1.16
  },
  pallid_sexton:{
    group:'bestiary',name:'Pallid Sexton',region:'Graven March',
    opponentTraining:{vigor:3,endurance:2,strength:2,resolve:2,focus:1},
    move:[49,2.920,0,2.819,'Graves rise in age order. Interrupt the last ring or move out of its path.',.67],
    recovery:1.15
  },
  root_fingerling:{
    group:'bestiary',name:'Root Fingerling',region:'Graven March',
    move:[46,2.47,0,1.835,'The long roots spread apart. Move sideways when the amber gaps in the seed begin to close.',.51],
    recovery:.91
  },
  gutter_double:{
    group:'bestiary',name:'Gutter Double',region:'Dunmire',
    move:[50,1.65,0,2.311,'Watch the gutter pull uphill. Dodge the hand as the reflection swings out.',.482],
    recovery:1.09
  },
  warehouse_one_body:{
    group:'bosses',catalog:'bestiary',name:'Warehouse of One Body',region:'Graven March',
    regionalCoats:true,training:{vigor:3,endurance:1,strength:2,resolve:2,focus:2},
    move:[56,2.74,0,3.73,'Five drawers slide out in order. Dodge toward the staff before the chain snaps straight.',.78],
    recovery:1.26
  },
  night_physician:{
    group:'bestiary',name:'Night Physician',region:'Hearthmere',
    opponentTraining:{vigor:3,endurance:2,strength:2,dexterity:1,resolve:2},
    move:[57,2.789,0,2.287,'Leave the marked room before the red examination line closes.',{radius:.742,engage:2.047}],
    recovery:1.22
  },
  wax_driver:{
    group:'bestiary',name:'Wax Driver',region:'Hearthmere',
    grazes:[[32,.29,.391]],finalOffset:-.16,
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:3,resolve:1,focus:2},
    move:[51,2.431,0,2.277,'The sign rises on its chains. Change lanes as the yellow reins tighten.',.548],
    recovery:1.291
  },
  route_surgeon:{
    group:'bestiary',name:'Route Surgeon',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:2,resolve:2,focus:3},
    move:[49,3.004,0,2.703,'The two landmarks drift apart. Get clear of the red thread before the shears close.',.67],
    recovery:1.15
  },
  last_outrider:{
    group:'bestiary',name:'Last Outrider',region:'Hearthmere',
    move:[50,2.39,0,2.585,'Watch the four rings tighten. Step across the road before the raised hoof arrives.',.731],
    recovery:1.22
  },
  voice_assessor:{
    group:'bestiary',name:'Voice Assessor',region:'Cinderward',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,focus:3},
    move:[48,2.72,0,2.464,'The six pipes draw apart. Step across the blue tip before the note breaks loose.',.48],
    recovery:.93
  },
  nave_resonator:{
    group:'bestiary',name:'Nave Resonator',region:'Hollow Abbey',
    move:[52,3.48,0,2.49,'The bronze folds compress. Leave the center as the two side crescents turn inward.',.61],
    recovery:1.07
  },
  redaction_warden:{
    group:'bestiary',name:'Redaction Warden',region:'Hearthmere',
    grazes:[[36,.32,-.596]],finalOffset:-.035,
    opponentTraining:{vigor:3,endurance:2,strength:2,resolve:2,focus:1},
    move:[54,2.174,0,2.373,'The visor opens. Cross behind the seal before the brackets close.',.633],
    recovery:1.167
  },
  receipt_soldier:{
    group:'bestiary',name:'Receipt Soldier',region:'Graven March',
    opponentTraining:{vigor:3,endurance:2,strength:2,dexterity:1,resolve:2},
    move:[50,1.89,0,2.393,'Count the leaves on the case. Keep clear through the last numeral, then close in.',.452],
    recovery:1.23
  },
  fog_loaner:{
    group:'bestiary',name:'Fog Loaner',region:'Dunmire',
    opponentTraining:{vigor:1,endurance:2,dexterity:1,resolve:2,focus:4},
    move:[49,3.310,0,2.618,'The outline bulges from the cage. Step sideways as the glass seeds swing forward.',.67],
    recovery:1.15
  },
  dust_novice:{
    group:'bestiary',name:'Dust Novice',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:3,strength:1,dexterity:3,resolve:1,focus:1},
    move:[56,2.743,0,2.389,'When the dust rings contract, step clear of the stolen footprint.',{radius:.53,engage:2.213,centers:[[-.231,2.213]]}],
    recovery:1.09
  },
  comma_blade:{
    group:'bestiary',name:'Comma-Blade Ascetic',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:2,strength:2,dexterity:4,resolve:1},
    move:[42,2.01,0,2.31,'The palms close as the purple curve slips out of sight. Cross to the bare elbow before it sweeps back.',.54],
    recovery:.91
  },
  urn_moth:{
    group:'bestiary',name:'Urn Moth',region:'Hollow Abbey',
    move:[53,2.35,0,1.74,'The two urns tip back. Step outside the silver arcs when they fold together.',.86],
    recovery:.94
  },
  ledger_crawler:{
    group:'bestiary',name:'Ledger Crawler',region:'Hearthmere',
    move:[43,2.216,0,1.496,'Letters spill from the margin. Leave the line they trace before all eight boots plant.',{radius:0.71,engage:1.506,centers:[[-0.187,1.506]]}],
    recovery:1.312
  },
  cinder_mourner:{
    group:'bestiary',name:'Cinder Mourner',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:1,resolve:2,focus:2},
    move:[50,1.52,0,2.155,'Move as the palms part. A second voice follows the first.',.411],
    recovery:1.23
  },
  tagless_stalker:{
    group:'bestiary',name:'Tagless Stalker',region:'Graven March',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:4,resolve:1,focus:1},
    move:[46,1.91,0,2.363,'When the smoke folds behind the shoulder, leave the path of the cinders.',.332],
    recovery:1.17
  },
  cairn_hound:{
    group:'bestiary',name:'Cairn Hound',region:'Graven March',
    move:[49,1.609,0,1.455,'Its shoulder stones lift. Slip past the snapping muzzle as its brow drops.',.67],
    recovery:1.15
  },
  mirebound:{
    group:'bestiary',name:'Mirebound Parishioner',region:'Dunmire',
    opponentTraining:{vigor:3,endurance:2,strength:2,dexterity:1,resolve:1,focus:1},
    move:[48,2.79,0,2.52,'The ribs draw shut. Cross the path of the raised fist before the three circles meet.',.57],
    recovery:1.07
  },
  vestry_drifter:{
    group:'bestiary',name:'Vestry Drifter',region:'Dunmire',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:3,resolve:1,focus:1},
    move:[51,1.92,0,2.196,'Watch for the wake to fold inward. Step across the widening fork before it reaches you.',.84],
    recovery:1.10
  },
  sexton_below:{
    group:'bestiary',name:'The Sexton Below',region:'Dunmire',
    opponentTraining:{vigor:3,endurance:2,strength:2,dexterity:1,resolve:1,focus:1},
    move:[51,2.1,0,2.210,'The Sexton casts out a rectangle of grave soil. Leave the dry patch before the fingers close.',.92],
    recovery:1.2
  },
  parish_that_walks:{
    group:'bosses',catalog:'bestiary',name:'The Parish That Walks',region:'Dunmire',regionalCoats:true,
    training:{vigor:3,endurance:2,strength:2,resolve:1,focus:2},
    move:[68,3.051,0,3.615,'The two handbells answer in turn. Circle wide when the large bell tips back inside the ribs.',{radius:1.136,engage:1.915,centers:[[-0.047,1.915]]}],
    recovery:1.823
  },
  quenchless_smith:{
    group:'bestiary',name:'Quenchless Smith',region:'Cinderward',
    opponentTraining:{vigor:2,endurance:2,strength:3,dexterity:1,resolve:1,focus:1},
    move:[50,1.49,0,2.048,'Watch the furnace turn and the blue arm rise.',.411],
    recovery:1.23
  },
  kiln_knight_rusk:{
    group:'bosses',catalog:'bestiary',name:'Rusk, the Kiln Knight',region:'Cinderward',
    training:{vigor:3,endurance:1,strength:3,resolve:3},
    move:[61,2.961,0,4.078,'When the wheel reverses, step past the burning ring.',{radius:.78,engage:2.181}],
    recovery:1.43
  },
  shard_tick:{
    group:'bestiary',name:'Shard Tick',region:'Cinderward',
    move:[48,2.48,0,1.184,'Gold bubbles race under the shell. Roll clear of the splinters before the glass opens.',.89],
    recovery:.94
  },
  glasswood_hart:{
    group:'bestiary',name:'Glasswood Hart',region:'Cinderward',
    move:[49,2.210,0,2.546,'The two fans spread apart. Leave the centre before the crown folds forward.',.67],
    recovery:1.15
  },
  vow_sweeper:{
    group:'bestiary',name:'Vow Sweeper',region:'Hollow Abbey',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:1,resolve:3,focus:1},
    move:[51,1.84,0,2.082,'The broom lifts before the dust spirals outward. Cut inside its path as the bristles pass.',.85],
    recovery:1.10
  },
  urn_whisper:{
    group:'bestiary',name:'Urn Whisper',region:'Hollow Abbey',
    move:[49,2.89,0,2.250,'Listen for the long gap after three notes. Break the line before the final ring.',.58],
    recovery:1.23
  },
  wall_canticle:{
    group:'bestiary',name:'Wall Canticle',region:'Hollow Abbey',
    move:[61,1.913,0,2.763,'When the wall turns its face away, move past the chipped edge before the mouths open together.',{radius:0.771,engage:1.142,centers:[[-0.367,1.142]]}],
    recovery:1.712
  },
  resonance_beadle:{
    group:'bestiary',name:'Resonance Beadle',region:'Hollow Abbey',
    move:[50,1.77,0,2.131,'When the glowing key turns, move out of the note’s path.',.554],
    recovery:1.16
  },
  stone_soprano:{
    group:'bestiary',name:'Stone Soprano',region:'Hollow Abbey',
    move:[45,2.286,0,2.573,'When the arcs open, step clear of the singing pin.',.26],
    recovery:1.19
  },
  cantor_oss:{
    group:'bosses',catalog:'bestiary',name:'Cantor Oss, Voice Beneath Stone',region:'Hollow Abbey',
    regionalCoats:true,training:{vigor:3,endurance:1,strength:2,resolve:2,focus:2},
    move:[48,2.61,0,2.532,'The urns answer clockwise. Dodge past the outside voice as the bell pitches forward.',1.02],
    recovery:1.11
  },
  finger_mice:{
    group:'bestiary',name:'Finger-Mice Colony',region:'Hollow Abbey',
    move:[49,2.387,0,2.179,'Five trails draw back. Sidestep the closing fist before the knuckles meet.',.58],
    recovery:1.23
  },
  verdigris_ringer:{
    group:'bestiary',name:'Verdigris Ringer',region:'Dunmire',
    opponentTraining:{vigor:3,endurance:3,strength:1,dexterity:1,resolve:2},
    move:[50,1.56,0,2.148,'When the green flakes rise, interrupt the toll or step away.',.411],
    recovery:1.23
  },
  memory_carillonneur:{
    group:'bestiary',name:'Memory Carillonneur',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:2,resolve:2,focus:2},
    move:[51,1.91,0,2.163,'Count the brass tongues from the top left. Sidestep the forked shadow as the last bell leans forward.',.86],
    recovery:1.16
  },
  dusk_toll_collector:{
    group:'bestiary',name:'Dusk-Toll Collector',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:2,strength:2,dexterity:3,resolve:1},
    move:[47,2.535,0,3.24,'When the lit windows fade, step out of the bell’s path.',{radius:.417,engage:2.118}],
    recovery:1.21
  },
  admiral_of_the_inland_tide:{
    group:'bosses',catalog:'bestiary',name:'Admiral of the Inland Tide',region:'Veil Coast Frontier',
    training:{vigor:3,endurance:1,strength:3,resolve:3},
    move:[48,2.91,0,2.259,'A keel rises from dry ground. Step outside the bow as the hull swings across the current.',{radius:.79,engage:2.335}],
    recovery:1.34
  },
  wicket_eater:{
    group:'bestiary',name:'Wicket Eater',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:1,strength:3,dexterity:2,resolve:2},
    move:[54,2.261,0,2.426,'The shutter prints a number. Step behind the book before the empty glove reaches for you.',{radius:0.68,engage:1.581,centers:[[-0.068,1.581]]}],
    recovery:1.386
  },
  smoke_notary:{
    group:'bestiary',name:'Smoke Notary',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:1,strength:2,dexterity:2,resolve:2,focus:2},
    move:[51,1.77,0,2.154,'The seals turn inward as the chimney bows. Cross the edge of the red mark before it falls.',.81],
    recovery:1.08
  },
  trench_waif:{
    group:'bestiary',name:'Trench Waif',region:'Graven March',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:3,resolve:2},
    move:[51,2.529,0,2.055,'Sidestep the furrow when the spade bites the ground.',{radius:.397,engage:2.132}],
    recovery:1.23
  },
  tide_sacristan:{
    group:'bestiary',name:'Tide Sacristan',region:'Dunmire',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:2,resolve:3,focus:1},
    move:[50,1.66,0,2.202,'Count five blue flames. Move when both thumbs light.',.411],
    recovery:1.23
  },
  wicker_child:{
    group:'bestiary',name:'Wicker Child',region:'Dunmire',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:2,focus:1},
    move:[69,2.326,0,1.629,'Count the eight taps. Move under the arch on the ninth, away from the iron seed.',{radius:0.649,engage:1.677,centers:[[-0.097,1.677]]}],
    recovery:1.569
  },
  knot_leg_magus:{
    group:'bestiary',name:'Knot-Leg Magus',region:'Dunmire',
    opponentTraining:{vigor:2,endurance:1,strength:1,dexterity:1,resolve:2,focus:3},
    move:[48,2.56,0,2.487,'One scale tips as the green knot flares. Step outside its line before the pans level.',.52],
    recovery:1.02
  },
  furnace_louse:{
    group:'bestiary',name:'Furnace Louse',region:'Cinderward',
    move:[49,1.538,0,1.108,'Heat runs down the tooth fins. Dodge the jaws on the final flare and close in during recoil.',.58],
    recovery:1.23
  },
  clinker_page:{
    group:'bestiary',name:'Clinker Page',region:'Cinderward',
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:1,resolve:1,focus:1},
    move:[52,2.286,0,2.365,'Step aside as the shadow lowers its fork.',.288],
    recovery:1.26
  },
  mute_porter:{
    group:'bestiary',name:'Mute Porter',region:'Hollow Abbey',
    opponentTraining:{vigor:3,endurance:2,strength:3,resolve:2},
    move:[50,1.47,0,2.132,'Cross the frame as the second doorway appears.',.411],
    recovery:1.23
  },
  pause_inquisitor:{
    group:'bestiary',name:'Pause Inquisitor',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:2,resolve:2,focus:2},
    move:[51,1.81,0,2.127,'Watch the gap between the palms. Step aside when the split mark rises and the fingers close.',.91],
    recovery:1.12
  },
  breathless_note:{
    group:'bestiary',name:'Breathless Note',region:'Hollow Abbey',
    move:[49,2.321,0,2.100,'Leave the line of the glowing pearl as the gilt lips draw apart. Its trail comes back in reverse.',{radius:0.618,engage:1.703,centers:[[0.095,1.703]]}],
    recovery:1.819
  },
  interval_thief:{
    group:'bestiary',name:'Interval Thief',region:'Hollow Abbey',
    move:[48,2.56,0,1.433,'Both mouths close at once. Escape the shrinking gap before the bright ring snaps shut.',.51],
    recovery:.93
  },
  tooth_rook:{
    group:'bestiary',name:'Tooth Rook',region:'Hollow Abbey',
    move:[49,1.206,0,1.916,'Guard when the breast teeth part. Wait for the false bite to close.',.58],
    recovery:1.23
  },
  marrow_factor:{
    group:'bestiary',name:'Marrow Factor',region:'Hollow Abbey',
    move:[48,2.66,0,.822,'Five rows click across the spine. Circle the empty end before the heavier skull swings in.',.58],
    recovery:1.13
  },
  pelvis_paladin:{
    group:'bestiary',name:'Pelvis Paladin',region:'Hollow Abbey',
    move:[47,2.219,0,2.591,'Step aside when the four sockets line up.',.244],
    recovery:1.22
  },
  rope_larva:{
    group:'bestiary',name:'Rope Larva',region:'Hollow Abbey',
    move:[49,2.444,0,2.457,'The clapper kicks forward. Pass under the rising rings before the last toll.',.58],
    recovery:1.23
  },
  echo_sutler:{
    group:'bestiary',name:'Echo Sutler',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:3,resolve:2,focus:1},
    move:[51,1.61,0,2.180,'A gate opens on the middle shelf. Evade the offered memory as the last price bell rings.',.82],
    recovery:1.21
  },
  vesper_engine:{
    group:'bestiary',name:'Vesper Engine',region:'Hollow Abbey',
    move:[86,2.985,0,2.891,'The towers rise in order. Cross the third shadow before the great handbell swings down.',{radius:0.871,engage:2.114,centers:[[-0.067,2.114]]}],
    recovery:1.677
  },
  needle_pilgrim:{
    group:'bestiary',name:'Needle Pilgrim',region:'Salt Waste Frontier',
    move:[50,1.604,0,2.165,'Step west when the eastern robe edge lifts.',.554],
    recovery:1.16
  },
  compass_slug:{
    group:'bestiary',name:'Compass Slug',region:'Salt Waste Frontier',
    move:[49,1.923,0,1.758,'The blank dial dips forward. Move across the erased mark before the slide.',.58],
    recovery:1.23
  },
  keel_crawler:{
    group:'bestiary',name:'Keel Crawler',region:'Veil Coast Frontier',
    move:[48,2.48,0,1.303,'The shell parts around the keel. Cross the ridge as its bright crest starts to rise.',.75],
    recovery:1.08
  },
  sheet_orderly:{
    group:'bestiary',name:'Sheet Orderly',region:'Hearthmere',
    move:[48,2.334,0,1.812,'Slide out of the pale rectangle before the palms land.',.568],
    recovery:1.31
  },
  wax_nurse:{
    group:'bestiary',name:'Wax Nurse',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:2,resolve:3,focus:2},
    move:[50,1.746,0,2.100,'Watch the hanging candle bend toward its target.',.411],
    recovery:1.23
  },
  matron_empty_beds:{
    group:'bestiary',name:'Matron of Empty Beds',region:'Hearthmere',
    opponentTraining:{vigor:2,endurance:2,strength:2,dexterity:1,resolve:2,focus:1},
    move:[51,1.96,0,2.389,'Two pillows sink together. Leave the line between them before the Matron draws the thread tight.',.92],
    recovery:1.31
  },
  house_that_cares:{
    group:'bosses',catalog:'bestiary',name:'The House That Cares',region:'Hearthmere',regionalCoats:true,
    training:{vigor:3,endurance:2,strength:2,resolve:1,focus:2},
    move:[78,4.005,0,3.294,'The lamps swing in sequence. Leave the line of the numbered door before the admission step rushes out.',{radius:1.173,engage:2.832,centers:[[-0.388,2.832]]}],
    recovery:2.167
  },
  drawerling:{
    group:'bestiary',name:'Drawerling',region:'Graven March',
    move:[49,2.067,0,1.059,'Leave the chalk axes. Approach a corner after the drawer springs open.',.58],
    recovery:1.23
  },
  folded_registrar:{
    group:'bestiary',name:'Folded Registrar',region:'Graven March',
    move:[51,2.03,0,2.897,'The six panels unfold. Step past the empty chalk square before the front leaves snap shut.',.83],
    recovery:1.15
  },
  master_cubit:{
    group:'bestiary',name:'Master Cubit',region:'Graven March',
    opponentTraining:{vigor:2,endurance:3,strength:1,dexterity:2,resolve:1,focus:1},
    move:[55,2.764,0,3.478,'Leave the chalk scale as the blue towers dip.',{radius:.351,engage:2.413}],
    recovery:1.37
  },
  puddle_face:{
    group:'bestiary',name:'Puddle Face',region:'Dunmire',
    move:[50,1.645,0,.167,'Move away from the last eye still open.',.554],
    recovery:1.16
  },
  river_remembers_backward:{
    group:'bosses',catalog:'bestiary',name:'The River That Remembers Backward',region:'Dunmire',
    regionalCoats:true,training:{vigor:3,endurance:1,strength:2,resolve:2,focus:2},
    move:[48,2.69,0,2.395,'The foam pauses. Leave the path of the iris as the five faces turn upstream.',.77],
    recovery:1.17
  },
  empty_caravan:{
    group:'bestiary',name:'The Empty Caravan',region:'Dunmire',
    move:[69,3.450,0,1.182,'Watch for the red line under the rising canvas. Move clear of the lead wheel as the lantern swings.',{radius:0.924,engage:2.526,centers:[[0.267,2.526]]}],
    recovery:1.932
  },
  destination_erased:{
    group:'bosses',catalog:'bestiary',regionalCoats:true,name:'Destination Erased',region:'Hearthmere',
    training:{vigor:3,endurance:2,resolve:2,focus:3},
    move:[54,2.89,0,2.867,'The bells swing back as the road lifts. Leave the lane before the six markings stretch toward you.',.92],
    recovery:1.22
  },
  sleeve_crawler:{
    group:'bestiary',name:'Sleeve Crawler',region:'Cinderward',
    move:[49,2.771,0,1.310,'Smoke coils over the cuff. Cross the stream as the copper tilts.',.58],
    recovery:1.23
  },
  hollow_smelter:{
    group:'bestiary',name:'Hollow Smelter',region:'Cinderward',
    opponentTraining:{vigor:3,endurance:2,strength:2,resolve:2,focus:1},
    move:[46,2.398,0,2.924,'Sidestep when the pipe draws the blue flame tight.',.297],
    recovery:1.22
  },
  ninth_breath_collector:{
    group:'bestiary',regionalCoats:true,name:'Collector of the Ninth Breath',region:'Cinderward',
    move:[50,2.032,0,2.232,'Move behind cover before the ninth mask lights.',.554],
    recovery:1.16
  },
  lung_tax_office:{
    group:'bosses',catalog:'bestiary',name:'The Lung-Tax Office',region:'Cinderward',
    regionalCoats:true,training:{vigor:3,endurance:1,strength:2,resolve:2,focus:2},
    move:[48,2.98,0,2.696,'The stacks draw inward. Leave the blue windows as the counting house exhales.',.72],
    recovery:1.27
  },
  eastmost_penitent:{
    group:'bestiary',name:'Eastmost Penitent',region:'Salt Waste Frontier',
    move:[58,3.792,0,1.305,'Watch the purple collar. Leave the straight shadow of the taper as the shoulders draw back.',{radius:0.784,engage:3.008,centers:[[0.033,3.008]]}],
    recovery:1.863
  },
  grave_cap:{
    group:'bestiary',name:'Grave Cap',region:'Graven March',
    move:[52,2.16,0,2.373,'The upside-down face blinks. Step to one side as the roots spring free of the soil.',.79],
    recovery:1.07
  },
  nerve_gardener:{
    group:'bestiary',name:'Nerve Gardener',region:'Graven March',
    opponentTraining:{vigor:1,endurance:1,strength:2,dexterity:3,resolve:2,focus:1},
    move:[49,2.048,0,2.199,'Roots reach for each other. Cross the gap before the graft closes.',.58],
    recovery:1.23
  },
  communion_walker:{
    group:'bestiary',name:'Communion Walker',region:'Graven March',
    move:[49,2.592,0,3.304,'Sidestep the new root when the lead face looks down.',{radius:.394,engage:2.198}],
    recovery:1.27
  },
  orchard_below:{
    group:'bosses',catalog:'bestiary',regionalCoats:true,training:{vigor:3,endurance:1,strength:2,resolve:2,focus:2},name:'The Orchard Below',region:'Graven March',
    move:[50,2.674,0,2.574,'When the slabs rise, watch the three root grafts.',.554],
    recovery:1.16
  },
  hawser_hand:{
    group:'bestiary',name:'Hawser Hand',region:'Veil Coast Frontier',
    move:[48,2.51,0,.998,'The rope wrist lifts toward a shadow. Change sides before the fingers brace to pull.',.46],
    recovery:1.09
  },
  hinge_widow:{
    group:'bestiary',name:'Hinge Widow',region:'Hearthmere',
    move:[57,2.794,0,2.644,'Pass behind the rear arch when the braces lower and the seven keys drop.',{radius:0.814,engage:1.98,centers:[[0.14,1.98]]}],
    recovery:1.642
  },
  lanternhind:{
    group:'bestiary',name:'Lanternhind',region:'Hearthmere',
    move:[51,2.33,0,2.677,'Watch the ears turn before the lamps. Cross her sightline as the last cage swings wide.',.84],
    recovery:1.1
  },
  folio_heron:{
    group:'bestiary',name:'Folio Heron',region:'Hearthmere',
    move:[49,1.923,0,2.262,'The wings hide one lane at a time. Cross on the blind side of the bill.',.58],
    recovery:1.23
  },
  bootlace_leveret:{
    group:'bestiary',name:'Bootlace Leveret',region:'Graven March',
    move:[42,2.358,0,1.502,'Step toward the knot as the hare springs sideways.',{radius:.424,engage:1.934,centers:[[.314,1.934]]}],
    recovery:1.14
  },
  castfin:{
    group:'bestiary',name:'Castfin',region:'Dunmire',
    move:[50,1.787,0,.638,'Leave along the last ray to hit the mud.',.554],
    recovery:1.16
  },
  weir_mother:{
    group:'bestiary',name:'Weir Mother',region:'Dunmire',
    move:[48,2.68,0,1.807,'The whiskers turn inward. Step toward the slack one as the trap spills its lights.',.63],
    recovery:1.18
  },
  anther_barge:{
    group:'bestiary',name:'Anther Barge',region:'Dunmire',
    move:[61,2.811,0,1.632,'Stay level with the last open flower. Leave the prow when the paddles turn.',{radius:0.822,engage:1.989,centers:[[-0.057,1.989]]}],
    recovery:1.612
  },
  vowel_eel:{
    group:'bestiary',name:'Vowel Eel',region:'Dunmire',
    move:[49,2.89,0,1.956,'The silver bubbles dim in order. Cross behind the first dull pearl before the chain closes.',.87],
    recovery:1.19
  },
  ladle_bough:{
    group:'bestiary',name:'Ladle Bough',region:'Cinderward',
    move:[49,1.844,0,1.757,'Watch the cups pour in sequence. Step under the one that just emptied.',.58],
    recovery:1.23
  },
  mortar_lung:{
    group:'bestiary',name:'Mortar Lung',region:'Cinderward',
    move:[48,2.527,0,1.067,'Leave the center when the lime ribs collapse.',.316],
    recovery:1.21
  },
  chimney_ram:{
    group:'bestiary',name:'Chimney Ram',region:'Cinderward',
    move:[50,1.540,0,2.370,'Pass the flue that draws the soot inward.',.554],
    recovery:1.16
  },
  quench_dancer:{
    group:'bestiary',name:'Quench Dancer',region:'Cinderward',
    move:[48,2.54,0,1.864,'Cold blue veins stiffen. Dodge under the amber wing before the dancer dives.',.49],
    recovery:1.06
  },
  vitrifier:{
    group:'bestiary',name:'Vitrifier',region:'Cinderward',
    move:[64,2.088,0,2.184,'Leave the line of the glass brood when the fourth clasp lifts away from the cradle.',{radius:0.741,engage:1.347,centers:[[-0.052,1.347]]}],
    recovery:1.823
  },
  pew_auger:{
    group:'bestiary',name:'Pew Auger',region:'Hollow Abbey',
    move:[50,2.36,0,1.335,'The wing covers lift and the horn turns. Step off the line before the mandibles close.',.91],
    recovery:1.18
  },
  escapement_nautilus:{
    group:'bestiary',name:'Escapement Nautilus',region:'Hollow Abbey',
    move:[49,2.634,0,2.064,'When the last chamber fills, follow the pendulum away from the lunge.',.58],
    recovery:1.23
  },
  candlewake_crane:{
    group:'bestiary',name:'Candlewake Crane',region:'Hollow Abbey',
    move:[53,2.668,0,2.813,'Circle the candle as the crane lifts its beak.',{radius:.176,engage:2.492}],
    recovery:1.29
  },
  gloam_cricket:{
    group:'bestiary',name:'Gloam Cricket',region:'Hollow Abbey',
    move:[50,1.580,0,1.632,'Move toward the folded wing as the seed rolls forward.',.554],
    recovery:1.16
  },
  halo_mole:{
    group:'bestiary',name:'Halo Mole',region:'Hollow Abbey',
    move:[48,2.49,0,1.168,'The front paws dig in turn. Follow the raised end of the broken halo as the star drops.',.48],
    recovery:1.02
  },
  warp_shrew:{
    group:'bestiary',name:'Warp Shrew',region:'Salt Waste',
    move:[46,2.120,0,1.419,'Watch the red threads tighten. Cross between the spindles before the turn.',{radius:0.639,engage:1.481,centers:[[-0.104,1.481]]}],
    recovery:1.362
  },
  keelseed:{
    group:'bestiary',name:'Keelseed',region:'Veil Coast',
    move:[50,1.89,0,1.337,'The seed draws in its leaves. Step across the root tracks before the two hulls snap shut.',.84],
    recovery:1.07
  },
  plummet_ray:{
    group:'bestiary',name:'Plummet Ray',region:'Veil Coast',
    move:[50,2.539,0,1.472,'When the lead drops, cross above its swing before the pennant whips through.',.58],
    recovery:1.23
  },
  capstan_octopus:{
    group:'bestiary',name:'Capstan Octopus',region:'Veil Coast',
    move:[54,2.689,0,1.573,'Move between the uncoiling arms as the weight flies out.',{radius:.267,engage:2.422}],
    recovery:1.39
  },
  graft_fox:{
    group:'bestiary',name:'Graft Fox',region:'Graven March',
    move:[50,1.245,0,1.139,'Keep to the bark-white flank when the graft reddens.',.554],
    recovery:1.16
  },
  counterpoise_frog:{
    group:'bestiary',name:'Counterpoise Frog',region:'Dunmire',
    move:[48,2.85,0,1.474,'The stone rises as the frog crouches. Step away from the shadow of the rope.',.65],
    recovery:1.18
  },
  marrow_mouse:{
    group:'bestiary',name:'Marrow Mouse',region:'Graven March',
    move:[55,1.980,0,0.983,'The ivory key turns first. Follow the ear that stays upright to avoid the change of burrow.',{radius:0.598,engage:1.382,centers:[[-0.116,1.382]]}],
    recovery:1.37
  },
  lintel_sow:{
    group:'bestiary',name:'Lintel Sow',region:'Graven March',
    move:[50,2.06,0,1.373,'The shoulder pins rise before the litter runs. Sidestep the tusks as the last piglet clears the arch.',.85],
    recovery:1.18
  },
  lichen_back:{
    group:'bestiary',name:'Lichen-Back Grazer',region:'Graven March',
    move:[52,2.61,0,2.393,'Orange caps rise on the ridge. Dodge across the muzzle before the seven spores fan out.',.87],
    recovery:1.21
  },
  graveheat_matron:{
    group:'bestiary',name:'Graveheat Matron',region:'Graven March',
    move:[49,1.892,0,2.315,'Watch for eyes under the back stones. Retreat as the last lid lifts.',.58],
    recovery:1.23
  },
  antlered_cairn:{
    group:'bosses',catalog:'bestiary',regionalCoats:true,training:{vigor:3,endurance:2,strength:4,resolve:1},name:'The Antlered Cairn',region:'Graven March',
    move:[58,3.137,0,3.982,'Clear the gap when the loose stones lean inward.',{radius:0.754,engage:2.383}],
    recovery:1.53
  },
  widow_in_the_glass:{
    group:'bosses',catalog:'bestiary',regionalCoats:true,training:{vigor:2,endurance:1,dexterity:3,resolve:2,focus:2},name:'Widow in the Glass',region:'Cinderward',
    move:[50,2.413,0,3.161,'Find the reflection with no ember. Watch for the legs folding in.',.554],
    recovery:1.16
  },
  prior_cord:{
    group:'bestiary',name:'Prior Cord',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:2,resolve:2,focus:2},
    move:[48,2.48,0,2.007,'The pale shoulder knot loosens. Cross to the dark side of the cord as it whispers.',.49],
    recovery:1.18
  },
  ribcage_screecher:{
    group:'bestiary',name:'Ribcage Screecher',region:'Graven March',
    move:[53,2.822,0,1.765,'The long feathers part before the first pulse. Step past the hooked feet to escape the cone.',{radius:0.679,engage:2.143,centers:[[0.051,2.143]]}],
    recovery:1.582
  },
  borrowed_spine:{
    group:'bestiary',name:'Borrowed Spine',region:'Hollow Abbey',
    move:[53,2.59,0,2.189,'The clicking runs from skull to skull. Dodge toward the first skull before the tail lashes forward.',.91],
    recovery:1.24
  },
  reliquary_millipede:{
    group:'bestiary',name:'Reliquary Millipede',region:'Hollow Abbey',
    move:[49,2.290,0,1.410,'Gold feet lift in sequence. Back away when the middle of the arch rises.',.58],
    recovery:1.23
  },
  ropewalker:{
    group:'bestiary',name:'Ropewalker Revenant',region:'Hearthmere',
    move:[46,2.482,0,3.197,'Cut across the swing when the ceiling rope draws tight.',{radius:0.406,engage:2.076}],
    recovery:1.13
  },
  clapper_squire:{
    group:'bestiary',name:'Clapper Squire',region:'Cinderward',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:2,resolve:2,focus:2},
    move:[50,1.568,0,2.202,'Wait for the second toll before closing the distance.',.411],
    recovery:1.23
  },
  bell_without_tower:{
    group:'bosses',catalog:'bestiary',name:'The Bell Without a Tower',region:'Hearthmere',
    regionalCoats:true,training:{vigor:3,endurance:1,strength:2,resolve:2,focus:2},
    move:[48,2.46,0,1.697,'The arch rises between the hands. Cross its threshold before the bell sinks.',.64],
    recovery:1.31
  },
  coral_knuckle:{
    group:'bestiary',name:'Coral Knuckle',region:'Veil Coast Frontier',
    opponentTraining:{vigor:2,endurance:2,strength:2,dexterity:1,resolve:2,focus:1},
    move:[59,2.723,0,2.714,'Watch the upper chest light disappear behind the raised fist. Pass the opposite shoulder.',{radius:0.811,engage:1.912,centers:[[-0.16,1.912]]}],
    recovery:1.774
  },
  flint_pelt:{
    group:'bestiary',name:'Flint-Pelt Prowler',region:'Graven March',
    move:[49,2.76,0,1.726,'Sparks crawl up the spine. Roll sideways as the forepaws lift for the pounce.',.82],
    recovery:1.18
  },
  barrow_listener:{
    group:'bestiary',name:'Barrow Listener',region:'Graven March',
    move:[49,2.432,0,1.711,'The funnel turns toward the nearest sound. Leave the centre of the dust rings.',.58],
    recovery:1.23
  },
  command_leech:{
    group:'bestiary',name:'Command Leech',region:'Graven March',
    move:[43,2.544,0,2.006,'Move clear when the red thread draws tight.',{radius:0.332,engage:2.212}],
    recovery:1.22
  },
  charm_mite:{
    group:'bestiary',name:'Charm Mite',region:'Dunmire',
    move:[50,1.397,0,2.140,'Turn a charm inward before the mask rises.',.554],
    recovery:1.16
  },
  draft_taster:{
    group:'bestiary',name:'Draft Taster',region:'Cinderward',
    move:[48,2.76,0,1.106,'Three vents lift in sequence. Cross behind the open one before the tongue glows.',.51],
    recovery:1.08
  },
  crucible_centurion:{
    group:'bestiary',name:'Crucible Centurion',region:'Cinderward',
    move:[66,2.846,0,2.028,'The chain slackens at the glowing knee. Leave the mark before the heavy stamp.',{radius:0.844,engage:2.002,centers:[[-0.187,2.002]]}],
    recovery:1.879
  },
  splinter_doe:{
    group:'bestiary',name:'Splinter Doe',region:'Cinderward',
    move:[50,2.82,0,1.947,'The ears flatten and the tail unravels. Roll through the fan of splinters as the doe bounds forward.',.84],
    recovery:1.19
  },
  reflection_finch:{
    group:'bestiary',name:'Reflection Finch',region:'Cinderward',
    move:[49,2.326,0,1.327,'The rim glints from quill to tip. Step aside when the last edge catches the light.',.58],
    recovery:1.23
  },
  cracked_acolyte:{
    group:'bestiary',name:'Cracked Acolyte',region:'Hearthmere',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:2,resolve:2,focus:2},
    move:[51,2.414,0,2.422,'Leave the gap before the two castings toll together.',{radius:0.503,engage:1.911}],
    recovery:1.41
  },
  curtain_listener:{
    group:'bestiary',name:'Curtain Listener',region:'Hearthmere',
    move:[50,1.611,0,2.492,'Watch the largest ear turn to your voice.',.554],
    recovery:1.16
  },
  wheel_porter:{
    group:'bestiary',name:'Wheel Porter',region:'Hearthmere',
    move:[48,2.43,0,1.832,'The latches jump as the wheel lists. Stay upslope until the spokes bind.',.55],
    recovery:1.09
  },
  exhale_rag:{
    group:'bestiary',name:'Exhale Rag',region:'Cinderward',
    move:[57,2.633,0,2.422,'The weight swings straight out before the breath follows it. Break the line under the blue seams.',{radius:0.726,engage:1.907,centers:[[0.151,1.907]]}],
    recovery:1.683
  },
  salt_compass:{
    group:'bestiary',name:'Salt Compass',region:'Salt Waste Frontier',
    move:[49,2.63,0,1.955,'All four wrists fold against the turn. Dodge through the spokes when the needle splits.',.82],
    recovery:1.21
  },
  horizon_kneeler:{
    group:'bestiary',name:'Horizon Kneeler',region:'Salt Waste Frontier',
    opponentTraining:{vigor:1,endurance:2,strength:1,dexterity:2,resolve:2,focus:2},
    move:[49,2.048,0,1.883,'Sidestep the bright arc as the hanging weight drops. Strike after the bow.',.58],
    recovery:1.23
  },
  meridian_widow:{
    group:'bestiary',name:'Meridian Widow',region:'Salt Waste Frontier',
    move:[52,2.467,0,2.778,'Clear the shadow when both crescents turn inward.',{radius:0.481,engage:1.986}],
    recovery:1.36
  },
  buoy_corpse:{
    group:'bestiary',name:'Buoy Corpse',region:'Veil Coast Frontier',
    move:[50,2.257,0,2.493,'Move uphill before the third knock.',.554],
    recovery:1.16
  },
  gutter_shuttle:{
    group:'bestiary',name:'Gutter Shuttle',region:'Hearthmere',
    move:[48,2.51,0,1.586,'The front leg draws the web tight. Pass the anchor before the rain falls.',.54],
    recovery:1.03
  },
  spoutback:{
    group:'bestiary',name:'Spoutback',region:'Hearthmere',
    move:[48,2.64,0,1.559,'Watch for two pulses in the cistern. Move across the spout as the second drop falls.',.80],
    recovery:1.18
  },
  notchbill:{
    group:'bestiary',name:'Notchbill',region:'Hearthmere',
    move:[49,1.921,0,1.519,'Count the inky footprints. Leave the line after the second mark.',.58],
    recovery:1.23
  },
  clasp_burr:{
    group:'bestiary',name:'Clasp Burr',region:'Graven March',
    move:[42,2.407,0,1.859,'Step past the spring when the six buckles open.',{radius:0.479,engage:1.928}],
    recovery:1.17
  },
  pollen_skater:{
    group:'bestiary',name:'Pollen Skater',region:'Dunmire',
    move:[50,2.215,0,1.441,'Cross the wake on the sack side.',.554],
    recovery:1.16
  },
  crucible_pear:{
    group:'bestiary',name:'Crucible Pear',region:'Cinderward',
    move:[48,2.61,0,2.133,'The split draws shut. Circle the unbroken side before the hot seed escapes.',.53],
    recovery:1.11
  },
  latitude_abductor:{
    group:'bestiary',name:'Latitude Abductor',region:'Salt Waste Frontier',
    grazes:[[29,.23,-.408],[48,.29,.402]],finalOffset:-.035,
    opponentTraining:{vigor:1,endurance:1,strength:2,dexterity:3,resolve:2,focus:1},
    move:[67,2.187,0,2.342,'Follow the surveying lines. Cross the last one as the bronze mirror moves forward.',.481],
    recovery:1.208
  },
  moonless_netling:{
    group:'bestiary',name:'Moonless Netling',region:'Veil Coast Frontier',
    move:[49,3.366,0,1.770,'Watch the blue knot between its hands. Sidestep when the front row of knots rises.',.64],
    recovery:1.16
  },
  lantern_gilled_raider:{
    group:'bestiary',name:'Lantern-Gilled Raider',region:'Veil Coast Frontier',
    opponentTraining:{vigor:2,endurance:2,strength:1,dexterity:4,resolve:1},
    move:[39,2.08,0,2.29,'The gills open in a blue ripple. Slip under the high hand before the breaker curls.',.57],
    recovery:.88
  },
  undertow_harpooner:{
    group:'bestiary',name:'Undertow Harpooner',region:'Veil Coast Frontier',
    opponentTraining:{vigor:2,endurance:2,strength:3,dexterity:2,resolve:1},
    move:[50,2.53,0,2.795,'Follow the glass knot. Leave its path as the blue current turns forward.',.641],
    recovery:1.07
  },
  reefwife_karra:{
    group:'bestiary',name:'Reefwife Karra',region:'Veil Coast Frontier',
    opponentTraining:{vigor:3,endurance:2,strength:2,dexterity:1,resolve:2},
    move:[54,1.91,0,3.15,'Karra fans the coral on her elbows. Pass either shoulder before her webbed fingers close.',.65],
    recovery:1.04
  },
  coral_reeve:{
    group:'bestiary',name:'Coral Reeve',region:'Veil Coast Frontier',
    move:[68,2.986,0,3.243,'The reef votes clockwise. Move off the glowing mark when the last red mouth opens.',{radius:.61,engage:2.376}],
    recovery:1.16
  },
  salt_veil_strider:{
    group:'bestiary',name:'Salt-Veil Strider',region:'Salt Waste Frontier',
    opponentTraining:{vigor:1,endurance:3,strength:1,dexterity:3,resolve:1,focus:1},
    move:[50,1.24,0,2.31,'The two folds climb before they level. Move inside the white line as the veil spreads.',.89],
    recovery:.97
  },
  sealed_mirror_bearer:{
    group:'bestiary',name:'Sealed Mirror-Bearer',region:'Salt Waste Frontier',
    opponentTraining:{vigor:1,endurance:1,strength:2,dexterity:2,resolve:2,focus:2},
    move:[43,2.66,0,2.22,'The clay seals lift one by one. Step aside as a third hand leaves the glass.',.52],
    recovery:.92
  },
  brine_oracle:{
    group:'bestiary',name:'Brine Oracle',region:'Salt Waste Frontier',
    grazes:[[34,.23],[53,.29]],
    opponentTraining:{vigor:1,endurance:1,dexterity:2,resolve:2,focus:4},
    move:[72,2.363,0,2.316,'Watch the three salt futures take shape. Leave the middle clear for the third.',{radius:.601,engage:1.762,centers:[[-.529,1.762],[.529,1.762],[0,1.762]]}],
    recovery:1.19
  },
  caravan_of_one:{
    group:'bestiary',name:'The Caravan of One',region:'Salt Waste Frontier',
    opponentTraining:{vigor:3,endurance:3,strength:2,resolve:2},
    move:[49,3.318,0,2.694,'The packs knock in order. Leave the path of the staff before the lost pilgrims appear.',.67],
    recovery:1.18
  },
  eastward_witness:{
    group:'bestiary',name:'Eastward Witness',region:'Salt Waste Frontier',
    opponentTraining:{vigor:1,endurance:2,strength:2,dexterity:4,resolve:1},
    move:[54,2.721,0,2.271,'Cross east as the mirror turns. The false eye will follow the old testimony.',{radius:.50,engage:2.221,centers:[[.42,2.221]]}],
    recovery:1.22
  },
  saint_of_closed_mirrors:{
    group:'bosses',catalog:'bestiary',name:'Saint of Closed Mirrors',region:'Salt Waste Frontier',
    regionalCoats:true,training:{vigor:2,endurance:2,strength:1,resolve:2,focus:3},
    move:[54,4.37,0,3.74,'Three shutters show the lost horizon. Cross the line of blue glass before the light comes through.',.59],
    recovery:1.27
  },
  hush_monk:{
    group:'bestiary',name:'Hush Monk',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:3,strength:2,dexterity:3,resolve:1},
    move:[50,1.56,0,2.16,'The hands repeat two short beats. Step across the reaching palm on the third.',.46],
    recovery:.98
  },
  exact_word_adept:{
    group:'bestiary',name:'Exact-Word Adept',region:'Hollow Abbey',
    cone:{start:.568,engage:1.847,halfWidth:.381},
    coneCue:'The sound fans out from her tongue.',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:2,resolve:2,focus:3},
    move:[46,2.41,0,2.45,'Her veil opens on one breath. Circle behind her before she speaks.',1.179],
    recovery:1.292
  },
  inkless_lector:{
    group:'bestiary',name:'Inkless Lector',region:'Hollow Abbey',
    opponentTraining:{vigor:1,endurance:2,strength:2,dexterity:3,resolve:1,focus:1},
    move:[46,1.51,0,2.17,'Letters surface on the open palm. Step across to the blank hand before the final word.',.51],
    recovery:.97
  },
  choirmaster_without_lungs:{
    group:'bestiary',name:'Choirmaster Without Lungs',region:'Hollow Abbey',
    move:[49,3.898,0,2.568,'Watch the baton rise. Slip aside on the downbeat, then strike as the choir falls silent.',.58],
    recovery:1.23
  },
  crypt_assembler:{
    group:'bestiary',name:'Crypt Assembler',region:'Hollow Abbey',
    move:[59,2.871,0,2.08,'When the pans tip, leave the line of the skull rising from the lower basket.',{radius:.46,engage:2.411}],
    recovery:1.21
  },
  the_borrowed_saint:{
    group:'bosses',catalog:'bestiary',name:'The Borrowed Saint',region:'Hollow Abbey',
    regionalCoats:true,training:{vigor:3,endurance:1,strength:3,resolve:1,focus:2},
    move:[54,3.07,0,3.42,'The Saint lifts eight blank names. Cross the row when the top two turn edge on.',.72],
    recovery:1.13
  },
  reed_witch:{
    group:'bestiary',name:'Reed Witch',region:'Dunmire',
    grazes:[[28,.19],[43,.28]],
    opponentTraining:{vigor:1,endurance:2,dexterity:2,resolve:1,focus:4},
    move:[61,1.928,0,2.574,'Each rim spins shut in turn. Cross to her empty hand before the black bell tips.',{radius:.532,engage:1.396,centers:[[.398,1.114],[.314,1.318],[.277,1.396]]}],
    recovery:1.083
  },
  bog_charm_tender:{
    group:'bestiary',name:'Bog-Charm Tender',region:'Dunmire',
    move:[50,1.62,0,2.38,'When the charms turn their black faces outward, leave the triangle between the willow arms.',.68],
    recovery:.96
  },
  pale_salt_diviner:{
    group:'bestiary',name:'Pale-Salt Diviner',region:'Dunmire',
    opponentTraining:{vigor:1,endurance:1,strength:1,dexterity:4,resolve:1,focus:2},
    move:[52,2.55,0,2.31,'The salt double lifts its chin. Leave its outline before the threads draw tight.',.54],
    recovery:1.03
  },
  chain_stoker:{
    group:'bestiary',name:'Chain Stoker',region:'Cinderward',
    opponentTraining:{vigor:2,endurance:3,strength:2,dexterity:2,resolve:1},
    move:[49,2.567,0,2.527,'The chain rattles up the spine. Move across its path before the weight snaps down.',.61],
    recovery:1.11
  },
  furnace_shield_guard:{
    group:'bestiary',name:'Furnace-Shield Guard',region:'Cinderward',
    grazes:[[47,.25],[58,.30]],
    opponentTraining:{vigor:3,endurance:3,strength:2,resolve:2},
    move:[69,2.651,0,2.98,'The latches lift in order. Circle past the hinge before the first ember clears the grate.',{radius:.48,engage:2.171,centers:[[-.392,2.171],[0,2.171],[.392,2.171]]}],
    recovery:1.13
  },
  slag_foreman:{
    group:'bestiary',name:'Slag Foreman',region:'Cinderward',
    splitOffset:.662,splitCue:'The cold plate stops above the visor. Keep to the unlit path.',
    opponentTraining:{vigor:2,endurance:1,strength:3,resolve:3,focus:1},
    move:[54,1.79,0,2.74,'The cold tile turns over the visor. Hold the centre between the two hot lanes.',.356],
    recovery:1.21
  },
  pyre_bailiff:{
    group:'bestiary',name:'Pyre Bailiff',region:'Hearthmere',
    opponentTraining:{vigor:3,endurance:2,strength:3,resolve:2},
    move:[50,1.30,0,2.36,'The hot seal rises. Sidestep before its glowing face turns down.',.52],
    recovery:1.08
  },
  wax_seal_archer:{
    group:'bestiary',name:'Wax-Seal Archer',region:'Graven March',
    grazes:[[37,.25],[50,.30]],
    opponentTraining:{vigor:1,endurance:1,dexterity:4,resolve:1,focus:3},
    move:[63,2.547,0,2.601,'The three orders crack from high to low. Circle away from the last seal.',{radius:.41,engage:2.137,centers:[[-.375,2.137],[0,2.137],[.375,2.137]]}],
    recovery:1.05
  },
  bannerless_scout:{
    group:'bestiary',name:'Bannerless Scout',region:'Graven March',
    opponentTraining:{vigor:1,endurance:3,dexterity:3,resolve:2,focus:1},
    move:[42,2.352,0,2.973,'Watch the ash outline vanish behind the shield. Pass on the shield side as the pin darts out.',{radius:.503,engage:1.849,centers:[[-.502,1.849]]}],
    recovery:1.125
  },
  sealed_sapper:{
    group:'bestiary',name:'Sealed Sapper',region:'Graven March',
    opponentTraining:{vigor:2,endurance:1,strength:2,dexterity:2,resolve:2,focus:1},
    move:[49,2.401,0,2.53,'The long hand sets the writ down. Sidestep before the wax border ignites.',.68],
    recovery:1.24
  },
  captain_ninth_blank:{
    group:'bestiary',name:'Captain of the Ninth Blank',region:'Graven March',
    opponentTraining:{vigor:3,endurance:2,strength:2,dexterity:1,resolve:2},
    move:[48,2.31,0,2.53,'The captain raises his empty hand. Step aside before the nine marks form a line.',.51],
    recovery:1.09
  },
  marshal_vesk_unreported:{
    group:'bosses',catalog:'bestiary',name:'Marshal Vesk, Unreported',region:'Graven March',
    training:{vigor:3,endurance:2,strength:2,resolve:3},
    move:[52,1.70,0,2.63,'Vesk covers the empty ribs with a seal. Move across the march as the shield opens.',.49],
    recovery:1.14
  },
  ash_husk:{
    group:'bestiary',name:'Ash Husk',region:'Graven March',
    move:[41,1.8,0,2.58,'The arms spread. Two grazes precede the final blow.'],
    grazes:[[25,.2],[32,.2]],
    response:'Counter now or roll clear of the last blow.',
    recovery:1.14
  },
  razorwing_moth:{
    group:'bestiary',name:'Razorwing Moth',region:'Cinderward',
    move:[37,1.95,0,2.5,'The wings meet overhead. Sidestep the fan of glass.',.83],
    recovery:.64
  },
  the_unentered:{
    group:'bosses',catalog:'bestiary',name:'The Unentered',region:'Hearthmere',
    training:{vigor:3,endurance:1,resolve:2,focus:4},
    move:[44,3.9,0,3.29,'The tablets turn edge-on. Leave the marked lane.',.73],
    recovery:.95
  },
  armistice_giant:{
    group:'bestiary',name:'Armistice Giant',region:'Graven March',
    move:[46,2.13,0,3.28,'The envoys trade places. Cross the glowing line.',.46],
    recovery:1.05
  },
  teth_varo:{
    group:'cast',name:'Teth Varo',region:'Cinderward',
    move:[36,2.12,0,2.31,'The writ case opens. Sidestep the red seal.',.6],
    recovery:.75
  },
  deacon_halix_bell_of_noon:{
    group:'bosses',name:'Deacon Halix',
    training:{vigor:3,endurance:1,strength:1,dexterity:1,resolve:1,focus:3},
    move:[36,2.29,0,2.57,'The forked wings fan out. Sidestep the pulse.',.67],
    recovery:.83
  },
  mother_nacre_open_rib:{
    group:'bosses',name:'Mother Nacre',
    training:{vigor:4,endurance:1,strength:3,resolve:2},
    move:[38,1.65,0,3.28,'The lower hands open. Leave their grasp.',.87],
    recovery:1.05
  },
  canoness_vael_kindly_knife:{
    group:'bosses',name:'Canoness Vael',
    training:{vigor:2,endurance:1,strength:1,dexterity:3,resolve:1,focus:2},
    move:[41,1.99,0,2.58,'A palm opens. Evade as the wings spread.'],
    recovery:.52
  },
  cathedral_stag:{
    group:'bestiary',name:'Cathedral Stag',region:'Cinderward',
    move:[28,2.47,0,2.45,'The antlers dip. Sidestep the charge.',.72],
    recovery:.89
  },
  orderless_pikeman:{
    group:'bestiary',name:'Orderless Pikeman',region:'Graven March',
    move:[29,1.70,0,2.22,'The banner lifts. Sidestep the surge.',.6],
    recovery:.78
  },
  aisle_floater:{
    group:'bestiary',name:'Aisle Floater',region:'Dunmire',
    move:[36,2.04,0,1.63,'Parallel ripples form an aisle. Step outside.',.64],
    recovery:.72
  }
};
