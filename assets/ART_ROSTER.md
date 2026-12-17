# Art roster and completion ledger

Audited on 2026-12-11 with Git LFS payloads hydrated.

This ledger turns the hand-off into countable deliverables. Canonical IDs, names, regions, factions, ranks, and ordering stay in the game-data modules; this file records art coverage without duplicating those sources. The founding raster collection uses `art-index.json`. Expansion creature illustrations use `bestiary/frontier-art.json`.

## Founding raster collection

| Subject group | Canonical source | Subjects | Concept masters | Transparent cutouts | Status |
|---|---|---:|---:|---:|---|
| Playable origins | `src/data/character.js` (`ORIGINS`) | 8 | 8 / 8 | 8 / 8 | Complete |
| Named NPCs and special-region characters | `src/data/characters.js` (`CHARACTERS`) | 42 | 42 / 42 | 42 / 42 | Concept roster complete |
| Individual bestiary forms | `packages/content/src/bestiary.data.js` (`BESTIARY`) | 178 | 178 / 178 | 11 / 178 | Cutouts in progress |
| **Total** | Canonical modules above | **228** | **228 / 228** | **61 / 228** | **167 creature cutouts remain** |

## Supplementary family coverage

| Deliverable | Canonical source | Complete | Pending | Total |
|---|---|---:|---:|---:|
| Bestiary family concept plates | `packages/content/src/bestiary.data.js` (`ENEMY_FAMILIES`) | 21 | 0 | 21 |

Family plates establish visual grammar for groups; they do not replace the 178 individual bestiary masters or cutouts.

## Illustrated gallery and Blender rigs

| Collection | Actors | Blender views |
|---|---:|---:|
| Playable origins | 8 | 32 |
| Named cast | 42 | 168 |
| Additional cast with distinct profiles | 70 | 280 |
| Founding creatures in 21 families | 178 | 712 |
| Expansion creatures in 29 new families | 58 | 232 |
| Last Infirmary recruits | 10 | 40 |
| Saints of the Last Bed | 20 | 80 |
| Saint beasts | 20 | 80 |
| Factionless individuals | 100 | 400 |
| Generic enemies | 100 | 400 |
| The Washhouse Kin | 20 | 80 |
| New faction registers | 262 | 1,048 |
| **Total** | **888** | **3,552** |

Each modeled profile pairs flat artwork with a Blender prototype and offers the front, side, rear and combat-camera views. The 58 expansion creatures have individual concept PNGs, subcategories, encounter notes and links to 29 existing quests. The gallery covers 356 creatures across 50 families.

The [expansion field guide](../packages/content/src/frontier-bestiary.json) owns the new records. The [model catalog](../site/model-catalog/catalog.json) pins each GLB by revision and SHA-256 on the `actor-production` branch. The [Sill Yard](../docs/SILL-YARD.md) has 887 opponents. Play as any of them or the Bell Warden. Each fighter has independent earned and practice builds. Knucklelatch and Vesper Cant are bundled. The [March action index](../site/fight/march-clips.json) adds one hundred factionless people, one hundred generic enemies and twenty Washhouse Kin mutants. Another 668 fighters come from the [catalog and faction registers](../site/model-catalog/action-reviews.json). Each fighter has idle, movement, attack, hit, victory and yield clips. Bell Warden also has a dodge. The yard supports [stat growth](../docs/YARD-STATS.md), [27 outfits apiece for the Warden, Alma, Joss, Perrin, Kell, Mavis and Halric](../docs/WARDEN-GEAR.md) and [22 regional coats with four tiers](../docs/BEAST-VARIANTS.md). The gallery viewer can play, pause and scrub embedded animations. Sister Sile and Orrin Wake attend Vesper in the yard. The character log contains 262 characters. The Order has 20 saints and 20 associated beasts. The original three saints retain their concept portraits. The other 37 profiles pair original concept paintings with studio views. The [illustration records](../site/infirmary/procession-art.json) preserve the prompts and source and output hashes. These 37 are poseable models with browser-verified joints. Vesper, Deacon Halix and Canoness Vael have combat clips. Membership, ward offices and keeper relationships are recorded in [the procession roster](../packages/content/src/saint-procession.json).

The [March roster](../packages/content/src/march-roster.json) records the residents, common enemies and plague-mutant faction. Each published profile has its own illustration, four Blender views, a downloadable game model and recorded pose checks. The [art index](../site/march-roster/art.json) identifies the painted folio and quadrant used by each entry.

## Acceptance rules

- A concept master counts only when its approved PNG, exact prompt or generation direction, hash or lineage, dimensions, rights declaration, and maturity flags are committed.
- A cutout counts only when it has genuine alpha, transparent corners, a non-empty opaque silhouette, source-master lineage, and no baked checkerboard.
- Concept art and prototype cutouts do not imply runtime integration, animation, collision, rigging, LODs, or production readiness.
- Game-data modules are the authority for roster membership. This ledger and `art-index.json` must be updated in the same commit whenever an art batch changes a completion count.

## Next production order

1. Produce the remaining 167 individual bestiary transparent cutouts family by family.
2. Use the reviewed GLBs for animation, performance testing and combat integration.
3. Continue strict provenance and rights review before larger art batches.

## The seventh hand

Both portraits are original 1024 × 1536 PNGs generated with OpenAI image generation using this project's Blender renders as design references. The directions below document the approved paintings. Neither painting supplies animation or geometry. Use the [register art ledger](../tools/gallery/register-art.mjs) for placement and the table above for model status.

- [Dravik Soot](../site/factions/brass_ward/dravik_soot.png) stands among the Cinderward furnaces. Keep the smaller cracked turquoise lens on the viewer’s left, the orange lens on the right, the patched scalp, strapped jaw, chest grate, wrench and mismatched piston fist. Use a worn oil surface and amber furnace light. SHA-256 `7025d4eef70da61076e55a206bf2cb489f01c0e4c696d566a06b745f5c20900d`.
- [Nyx Vey](../site/factions/black_signal/nyx_vey.png) conducts from the salt plain beneath a ruined cathedral. Preserve the split visor and exposed teeth, the thirteen spiked nerve vanes, the dark rib plates and the divided light blade. Keep cyan and fuchsia distinct against the grey ash. SHA-256 `fbc6654d03301fd7d650e615774f6e3bdaa2a6771215d128da86a7912fcdd699`.

## Witnesses of the stolen discharge roll

Original portraits generated with OpenAI image generation from the project’s Blender studies. The figures and their motion are authored separately in Blender. Preserve the following details in the painted register.

- [Mirla Seton](../site/factions/ash_porters/mirla_seton.png) — Mirla shoulders an ash pannier at the burning gate. Her padded red shoulder and high twists stand out against the soot. SHA-256 `48ed80d296c91707cf7ad8ecf0842e6bf809e4b9d799573cf5c5b72b0a3af9c2`.
- [Stellan Kay](../site/factions/glass_witnesses/stellan_kay.png) — Three cracked mirrors frame Stellan on the salt flats. Silver stitches mark his brow above a teal stole embroidered with gold eyes. SHA-256 `0354db19687fb0810d37ba9b4e30376b5b1f282d853cade7a830bb56ca114509`.
- [Luthra Sift](../site/factions/cinder_vigil/luthra_sift.png) — Luthra draws a glowing thread between a bronze hoop and bobbin. A soot ring marks her forehead above a quilt of wedding stars. SHA-256 `14730cf3776598215ea059d06df329a2c2ed7d84372058f16b97376189e5ef13`.
- [Ursella Finch](../site/factions/pale_assize/ursella_finch.png) — Ursella weighs a mouse against a wax paw seal as she holds a bitten loaf. Gold wheat rises from her black court cap. SHA-256 `ba4b7640d904a964c51f1ffc898084aee3365e2d2cf58e108ebd62d68077fecd`.

## Salt and sounding lines

Original portraits generated with OpenAI image generation from the project’s Blender studies. The figures and their motion are authored separately in Blender. Preserve the following details in the painted register.

- [Garth Mora](../site/factions/brine_caravan/garth_mora.png) — Garth wears hammered brass over his eyes. A hollow gourd hangs from his crook above the salt flats. SHA-256 `96a9a3946afb7631d8afccfa33741264a21dde40a6655124d5c8f69f553b5393`.
- [Vesta Sill](../site/factions/white_wells/vesta_sill.png) — Vesta carries a copper pail and graduated measuring rod beside a flooded cloister. River glass edges her veil. SHA-256 `0471c942c29c2351bd61515922d21843549c883a504ee9588c27608b6535a4ff`.
- [Calder Vestry](../site/factions/bitter_guard/calder_vestry.png) — Calder measures salt under a bent felt peak. His scarred eye catches the light beneath the watchtower badge. SHA-256 `2dd47d3c36cd34c4032a5765daab21659d51b862f12174bc29b7a90b1aee8269`.
- [Istel Hake](../site/factions/chain_divers/istel_hake.png) — Istel lifts a luminous pane beside a drowned church. Corroded copper frames her face above a suit of green canvas. SHA-256 `591ca4dfdf1d3b675bde311b7dede032821e97a97269be13a4a8feb3fd718fd9`.

## The four who keep the hour

Original portraits generated with OpenAI image generation from the project’s Blender studies. The figures and their motion are authored separately in Blender. Preserve the following details in the painted register.

- [Dorcas Wrenlow](../site/factions/fen_post/dorcas_wrenlow.png) — Dorcas clutches sealed letters against a blackberry coat. Ink runs down her cheek under a crown of tiny post lamps. SHA-256 `e51252414c9bc37d8e400bb7fdbf6689bc4c661f72539791197bfd7b1093a464`.
- [Anka Mire](../site/factions/lock_brethren/anka_mire.png) — Anka raises a tuning fork over a gilt hymnal beside the lock. Black organ pipes frame her braided hair. SHA-256 `b005b8584df67693702d3517709b6c2638e0efa79aa6101d5885bd235704e953`.
- [Belda Strake](../site/factions/penny_mourners/belda_strake.png) — Six pennies rise from Belda’s black veil as she counts a funeral procession on a brass abacus. SHA-256 `375e35e403ace78236c1e4e344060002f48119ad6e52ff4e924c92c75d3f976c`.
- [Lida Parry](../site/factions/noon_exiles/lida_parry.png) — Lida carries a living shadow in a lantern under an eclipsed sun. Her amber eyes shine beneath the arch of a sundial. SHA-256 `824dc16dbcdb2fcbe461a76d390b76c7820d7c8b4acdadb8f6485452de216bcf`.

## Three hands and a stolen pulse

Original portraits generated with OpenAI image generation from the project’s Blender studies. The figures and their motion are authored separately in Blender. Preserve the following details in the painted register.

- [Avice Quoin](../site/factions/brass_ward/avice_quoin.png) — Avice Quoin raises three brass stamp palms above a belt of green admission tickets. A metal grille hinges below her mismatched goggles. SHA-256 `6c946c998f54ae45387cc0cf04881b2f91b8275fa7a4fb33881290070873bfee`.
- [Hesk Runnel](../site/factions/brass_ward/hesk_runnel.png) — Hesk Runnel holds a pressure dial between twin smoking stacks. A pincer hangs beside his bloodstained apron. SHA-256 `10ca08577cdf28ac323abb3c8421d1f3645fb8237ee0097ce105592dc084f503`.
- [Vexen Orris](../site/factions/black_signal/vexen_orris.png) — Seven glowing pink mouths ring the neck of Vexen Orris beneath his glass jaw. A tuning comb mirrors their arc. SHA-256 `528908e8dda8267783b53f50c9af5df896580bd9256efeebe7a6179c8e46a0f7`.
- [Sethra Flux](../site/factions/black_signal/sethra_flux.png) — Sethra Flux holds a beating heart in a pink vial. Two cyan bands circle her empty ribs beneath a horned steel mask. SHA-256 `5f0fcef95d5a809b089ffa0b19ab02332949ffd44f19d9af5354bed07f8a33b6`.

## Six trades on the other side of the mirror

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the Rivet Hospice and Black Signal character briefs. The Blender models and their motion are authored separately.

- [Linny Ternock](../site/factions/brass_ward/linny_ternock.png) — Linny Ternock holds an empty sleeve beside a copper thread spool. Seven carved chalk fingers hang across her apron beneath her mismatched lenses. SHA-256 `59dbcd6487065ecbee7605059d0e260efefec4e352e1c4e3e7e42e169d0a216b`.
- [Bardel Pith](../site/factions/brass_ward/bardel_pith.png) — Bardel Pith balances a pair of mechanical legs on a velvet hook against a boiler at the far end of a padded wooden yoke. SHA-256 `ba8ca09d5901c75c77e91bd71f17f5df3888aed20bff39f334cd992e4da0fdb9`.
- [Marrit Anvil](../site/factions/brass_ward/marrit_anvil.png) — Marrit Anvil wears a stained green apron under a bank of exhaust pipes. Scarred upper arms end in brass hand moulds and rusted pincers. SHA-256 `6bd7796b7ab8265f84098cb25a29905eec3ae7da4f40425cc4bedf08d45a6eb9`.
- [Cyr Malvek](../site/factions/black_signal/cyr_malvek.png) — Three violet lines run down the polished jet face of Cyr Malvek. He holds a cracked glass cleaver and a salt mirror trapping a screaming figure. SHA-256 `3592d64c97575fe434ea86c392e346a5be685adc3d2a3fc153084a59c09708d6`.
- [Vira Axil](../site/factions/black_signal/vira_axil.png) — Vira Axil conducts four porcelain hands on threads of pink light. A fan of black needles crowns her shaven head. SHA-256 `76b66a8b47c518b36b0dd63fe781d61f41432ff3556e6874d16e8ffeb04999e5`.
- [Iven Coil](../site/factions/black_signal/iven_coil.png) — Iven Coil raises a hooked black staff and a smoking censer. His white clerical collar throws pink light across a cage of open mouths. SHA-256 `d2987f2917aae827c116a07c4cca82e59ac1f26f206f20d1f5a56f5ab93414b2`.

## Six ways to find the shore

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six coastal and frontier registers. The Blender models and their motion are authored separately.

- [Arthur Pennel](../site/factions/drowned_pilots/arthur_pennel.png) — Arthur Pennel braces a seven-ringed brass horn at the quay. His red watch cap and torn yellow cape catch the light of the harbour lamps. SHA-256 `96057985b889f9c63b226e097991bc640799a2bfca8cb635c1821b0149c0908d`.
- [Minda Lap](../site/factions/rime_watch/minda_lap.png) — Ice pearls and tusk guards catch the glow of the beacon Minda Lap carries up the steps. A second pair of boots hangs from her left hand. SHA-256 `de00d30746c74b06dab2ef656a9f3553c20df96ad5791a5d81f1a59f612c9f3e`.
- [Berm Collet](../site/factions/white_wells/berm_collet.png) — Berm Collet balances his long forked rod beside a salt well. A bandage binds his missing thumb and cedar splints fill his satchel. SHA-256 `0af1137bdf4ad07e8ddb47c8419f90c2974cb9275cdbff3e25c791e711461a48`.
- [Willow Quay](../site/factions/tide_mothers/willow_quay.png) — Willow Quay holds a whalebone comb in the sea spray. Her hair floats up into a ladder of knotted kelp above her head. SHA-256 `340cafc3a464402174bb407a1bad9ee1feba22da7458abec112976dff31922f9`.
- [Polly Ven](../site/factions/brine_caravan/polly_ven.png) — Polly Ven holds a great brass tuning fork above her turban. A cobalt sash streams across the salt below her compass. SHA-256 `65668ca7c5d0f6f224f54549d22ed3e8ee70d99b750a40ef6eac814d8929f58e`.
- [Elsa Mink](../site/factions/glass_witnesses/elsa_mink.png) — Elsa Mink raises two fingers before a gallery of mirrors. Tiny polished squares hang from her mouth and encircle both wrists. SHA-256 `93a84e712100226bc2691b395f8bbee739e6c4921dda30dfaed3ef2a15bdf6d3`.

## The letter and the locked door

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six market and gate workers. The Blender models and their motion are authored separately.

- [Matty Wickes](../site/factions/fen_post/matty_wickes.png) — Three drops hang above the blue cup Matty Wickes holds in the marsh. Letters fill his pockets below a basket of four burning lamps. SHA-256 `f352a4605a5f2f83282e7b9842e84b98ffdcffb4df019ededbe0515855e48830`.
- [Orlo Fenwick](../site/factions/penny_mourners/orlo_fenwick.png) — Orlo Fenwick carries a stool marked by a wet paw print. A caged candle lights his coin sash and paper collar. SHA-256 `e226b0ffc7c273845466dabaca2b730ecc47d1379cfeddd9222dc90a83202e81`.
- [Bolette Venn](../site/factions/bitter_guard/bolette_venn.png) — Bolette Venn raises a flask over a row of graduated spoon bowls. Clove dust flecks her nose under a white hood pinned with thorns. SHA-256 `a89a3d9947d546fcce425d6bfd6d60867679c3e6a72870d4f2f3606dd96141a9`.
- [Pello March](../site/factions/ash_porters/pello_march.png) — Pello March clutches a birthday card against his chest. More painted cards rise through the ash in his wicker basket. SHA-256 `59501c12aced73d81a6e8343dbb145a9a7d37fe5f76bec3e946e7a8ab63df05f`.
- [Len Hodges](../site/factions/lock_brethren/len_hodges.png) — Len Hodges carries an oilcan with a long curved spout. Brass bells hang at his waist beside a green chapel door with iron hinges. SHA-256 `3bbc71cde7f1df04d1f7ca656b8a8be5c9e02604d65dc536976d9ebdbb861acb`.
- [Bel Crowfoot](../site/factions/pale_assize/bel_crowfoot.png) — Bel Crowfoot holds a scored loaf on an oven paddle. Crumbs spill from her sleeves under a headdress pinned with the scales of the court. SHA-256 `b69262f595a961b697f1d9c5acad8e3fd57a6834a44190a47e2ae70fa2929cd2`.

## The last place at the table

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six registers of the roads and underways. The Blender models and their motion are authored separately.

- [Burnie Vell](../site/factions/chain_divers/burnie_vell.png) — Burnie steadies his steaming copper pot in the anchor field, a long ladle held high over a patchwork apron. SHA-256 `ee4fc74710eab3f92495f6a46acf52d2af99367caf78739d0df1aa402ed94718`.
- [Amon Pleat](../site/factions/cinder_vigil/amon_pleat.png) — Amon Pleat raises a striped palm above a ram fleece and carries a carding brush full of grave wool. SHA-256 `ca864d1928d153cebe1b264e14af3995cd50d2059a96436f230a790796315bc4`.
- [Altan Beech](../site/factions/noon_exiles/altan_beech.png) — Altan raises a sundial on a striped pole, yellow eyes shining from beneath his immense flat hat. SHA-256 `c560ca19f2741df9555be7b6b941955242ed5cc1ab89c71977bc07f590babb61`.
- [Jonquil Berrin](../site/factions/root_choir/jonquil_berrin.png) — Jonquil cradles a thorn tree bearing six golden singing pears beneath the vaults of Hearthmere. SHA-256 `e044a87128f964d6aaecb77b4a17ca4d3ade3c166b129d1a93c03c4b184025e3`.
- [Selda Ditch](../site/factions/mile_widows/selda_ditch.png) — Selda Ditch carries a chipped blue and white tureen, ringing a bronze bell above her mourning skirts. SHA-256 `2eac7fcc4bb1e08e69734822f524ed74397be7fce5376b3532bb36f36a478745`.
- [Gwen Skerry](../site/factions/drowned_pilots/gwen_skerry.png) — Gwen Skerry holds a pearl aside from the counters at her waist as lanterns light the harbour behind her. SHA-256 `9cf57a9e53c87de6728dcbbcd6fb2dcececa21e9a264b8aab085b1f1e2f07273`.

## The song across the shoals

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six witnesses on the coast and the salt roads. The Blender models and their motion are authored separately.

- [Petrel Wick](../site/factions/rime_watch/petrel_wick.png) — Petrel Wick sings over a wreck, bracing a silver lyre against her sash as she lifts a knotted sounding line. SHA-256 `dd74f8d6628f99a15fcd897271f08779cfc3285f2ce8daedf2abbf86a2c6653a`.
- [Ronnet Try](../site/factions/white_wells/ronnet_try.png) — Freckled Ronnet Try wears an inverted brass cup and offers a white stone as his empty cart settles into the salt orchard road. SHA-256 `e7b10b779f571da00ca50304da13ccaeb78b9c480e98217fa22c35eab84da0cc`.
- [Osse Bellam](../site/factions/tide_mothers/osse_bellam.png) — Laughing in the surf, grey-bearded Osse lifts a pink palm and carries a list of callers beneath two blood-red knots. SHA-256 `a0f4eeb3100976a838bbee6ab02b1a666a084b5db58706096e9fedf3d9f7d64e`.
- [Yule Appen](../site/factions/brine_caravan/yule_appen.png) — On the moonlit salt flats, Yule Appen raises one beater over his brass-bound drum, sunbursts of henna marking his arms. SHA-256 `62aaf7c84d358688a6d99661328dffa14ac98b9159d97eefb42d2e148f617471`.
- [Pavel Keat](../site/factions/glass_witnesses/pavel_keat.png) — Pavel Keat watches a raised hand through a hinged lens. A striped quill rests behind his knee and tiny gestures fill an open ledger beside two slabs of salt. SHA-256 `de46cae25f926d09ae289faae6bec9d58e887aa3fd3c84b7401faad14e4f0386`.
- [Petra Doff](../site/factions/fen_post/petra_doff.png) — Petra Doff watches a golden strand of oil fall from a copper sieve, one hand resting on her belly beneath a loop of braided reed. SHA-256 `b396fa9cae3418a5045eeb999b063bc3a1e4cce654bae0ef2251cbeac11c11b9`.

## Six places at the bench

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the six trades at the hearing. The Blender models and their motion are authored separately.

- [Sidra Weft](../site/factions/penny_mourners/sidra_weft.png) — A face appears inside Sidra Weft’s caned chair seat as she lifts it above the candle lantern. SHA-256 `b2b6a5159b2e51c921dca0e77c9d6922cf273b4a33bcf47a2ea3c3ce23b190d8`.
- [Neris Cade](../site/factions/bitter_guard/neris_cade.png) — Neris Cade raises her salt-crusted skimmer beside boiling vats. A copper braid, five silver spoons and a sealed appeal hang over her oxblood apron. SHA-256 `9f934ceb9713d87e0e2cbe19d8d57c9811633937d76463828010c19d8ee1a4e5`.
- [Lysa Odd](../site/factions/ash_porters/lysa_odd.png) — Lysa Odd stands at Ember Gate in a spotless white apron, her dimples deepening as she holds up a tiny red bootie and leans on a walking stick. SHA-256 `7fb71cf980421b1299b029d65cf0f75f4b21001811e0c3ce78640962b1142d21`.
- [Kiva Meade](../site/factions/lock_brethren/kiva_meade.png) — Kiva Meade holds three organ pipes above the flood and curls her plum-stained fingers toward the chapel door. SHA-256 `abbe8e0026c215da0ba0fa6350c33b8ffe909984d0e1b5a45ccf6b11570d25ff`.
- [Linnet Gowe](../site/factions/pale_assize/linnet_gowe.png) — Linnet Gowe raises his silver brush. Two brown mice peer over a crumb box and a white mouse rides his gold cape. SHA-256 `1617ef1700392adb4a713ea2550d2f166b0dd16b7fd5c58395460edbf5fd9f8e`.
- [Damra Kite](../site/factions/chain_divers/damra_kite.png) — Damra grips the ring chain in one hand and holds the cabin’s dry bread in the other, a tarnished lantern hanging below her crossed harness. SHA-256 `f5fe642c8488a17f30bfb8b50288d3ee99bbac4044d393d848e632c2f84e75f1`.

## The ninth stroke

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the late watch at the Rivet Hospice and the Black Signal. The Blender models and their motion are authored separately.

- [Tove Brail](../site/factions/brass_ward/tove_brail.png) — Tove raises her blue saucer to the voices, the bellows at her back trailing steam over an iron hand. SHA-256 `7a5517400ac829d174d29b1b904f5c720cf89e25f4518b020943d43eb78d74cd`.
- [Iskar Fettle](../site/factions/brass_ward/iskar_fettle.png) — Iskar Fettle grips a double-ended wrench beside a vacant cradle. A red leather sling crosses his patched apron beneath unequal glass eyes. SHA-256 `30a7214f6908b7a31f8859b4b4ca0fd84ab719e7b700f8cb647243fbb31ab978`.
- [Una Tillot](../site/factions/brass_ward/una_tillot.png) — A silver thimble rests at Una Tillot’s throat beneath two unequal brass lenses. Her seventh cup steams above six frosted cups. SHA-256 `7423e43300b1d1269e3e9ff5b9cf8d2eafedcfeda86e48f38d5ff8bbda2e5dc8`.
- [Sable Trine](../site/factions/black_signal/sable_trine.png) — Rain hangs over Sable Trine’s claw beneath three cyan arcs, a star pupil fixed on the audience beside her fuchsia scepter. SHA-256 `cd006d543087f28fcd102782a1401bc9734d57e9e63b4c7f257112ac5ac7ecf9`.
- [Orxa Null](../site/factions/black_signal/orxa_null.png) — Orxa laughs below sweeping horns, a bright bead poised in the blue fork while her long, black fingers conduct an unheard song. SHA-256 `1742c8990a71f2e37afd972cb9b55a533a8ad5a6260fe62f2a9de72077c640b1`.
- [Brenz Gloam](../site/factions/black_signal/brenz_gloam.png) — Brenz holds a ninth clapper still with a thread of blue light. A smoked glass crescent rises behind his ear opposite the suspended bell. SHA-256 `1d9686f31ded255ce73dfbb78bbb96992aa611bb82aa1ffd3a608e7bb1abab78`.

## Eleven clean pillowcases

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the orderlies and kiln porters. The Blender models and their motion are authored separately.

- [Maisy Kepp](../site/factions/order_of_the_last_bed/maisy_kepp.png) — Maisy carries eleven white pillowcases through the empty ward, one glowing warmly beneath her broken halo. SHA-256 `17387ce01569c76734bfc3c80d441ab50394c839193774681b4f07d3af2729fe`.
- [Fenn Docket](../site/factions/order_of_the_last_bed/fenn_docket.png) — Fenn Docket holds a quill and a violet ledger with two keys. His smiling violet moustache curls up beneath a thin gold halo. SHA-256 `065259ca1d0980773a19f9563dc4ce09295cb95d98e2f7668b030c6ca0027dc2`.
- [Avice Carrow](../site/factions/order_of_the_last_bed/avice_carrow.png) — Avice Carrow holds an amber lantern high and a blue one low between two beds in the pearl ward. SHA-256 `76c65e6cf9896dab80807f8eb75d344c483b4438cd9441eee0b862d85819d61c`.
- [Sut the Underclerk](../site/factions/ninth_hour/sut_the_underclerk.png) — Black ink drips from the feather growing out of Sut’s chin as he presents three wax seals beneath nine iron spikes. SHA-256 `e356931713081296e9a1a7f6a37e0897950b7f64e2d331148bc32b6285abeb7b`.
- [Hobbis Wax](../site/factions/ninth_hour/hobbis_wax.png) — Hobbis raises a dripping scarlet hand with two bright eyes. A wolf stamp hangs below her blind smile and rusted halo. SHA-256 `44f4257f9c6d545034ee3a16576fa32a11e9720981a125bacf819e851225a634`.
- [Old Varkel](../site/factions/ninth_hour/old_varkel.png) — Black hooves split Old Varkel’s carpet slippers as he dangles an embroidered blue shoe and a single heavy work boot from the same lace. SHA-256 `2da44e017df8f03b03bfbdf0a54e3f9d6a68e0230407c9d7f1dd79dadeee6a80`.

## The last bowl

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the Court of Hide and Horn. The Blender models and their motion are authored separately.

- [Tavia Rindle](../site/factions/pelt_court/tavia_rindle.png) — A grey raccoon in a violet smock holds mismatched shoes in a tub of luminous water. A rag doll hangs beside a worn brush. SHA-256 `82de2139f0dccaf55bb9fa5e4c788d3ed6bf09c55bbf020e89dc2b974859fb35`.
- [Dorn Crofter](../site/factions/pelt_court/dorn_crofter.png) — Dorn Crofter lifts a silver ladle above his extra green bowl. A knotted olive net holds back his white and brown hedgehog quills. SHA-256 `771fcbf724fe41a5c6c0d39a30269c57c3ce523c606172d4f240871a1f097df0`.
- [Sylva Churn](../site/factions/pelt_court/sylva_churn.png) — A woodpecker in a leather apron turns from a loose headboard, holding a mallet and a nail. A boxwood ruler folds across her breast. SHA-256 `77ba12bce8969d13a10d057a7297e1741a1f2da85deb6ad98e7221c8927b9655`.
- [Eckel Tyne](../site/factions/pelt_court/eckel_tyne.png) — Eckel Tyne opens his leathery wings in a stranger’s room, holding a tiny moth in balance against blue grains of sleep. SHA-256 `815910fc67b43e36adec6dffd74e62d0c69621567623258919f2d6573053c0b3`.
- [Polly Chimewell](../site/factions/pelt_court/polly_chimewell.png) — White plumes crown a singing yellow canary with a cracked bill. A black songbook is chained to her scarlet stole. SHA-256 `0d51ccd11b5482be277c70e1a61265c95354144c0a40c08cac7043f26e5cf525`.
- [Venna Sallow](../site/factions/pelt_court/venna_sallow.png) — Venna Sallow, a white-lashed Bactrian camel in a torn crimson veil, carries a pair of empty boots beside a bronze scale piled with salt. SHA-256 `f7a70439b9fae9c7bed818d9380212a12b3d7993d4438f2f3c1651accd605e67`.

## Under the waterline

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the fruit buyers and the callers. The Blender models and their motion are authored separately.

- [Prent Lowes](../site/factions/root_choir/prent_lowes.png) — Prent Lowes holds a candlelit pear beside his smoky spectacles, with a brass horn at his ear and a basket of singing fruit beneath his scales. SHA-256 `dafc87399907cd408ae790a9da58adfb87fb25d1c3eb13752a3f0821c10e024e`.
- [Mort Tagley](../site/factions/mile_widows/mort_tagley.png) — Mort Tagley holds his carving fork and a board dripping amber sap. His long moustache hangs over teal brocade beneath a milestone pin. SHA-256 `1f16e60fadfaa49bccf5519a863d95456bde707429040bfb18b0978ae39bdba7`.
- [Roderick Guile](../site/factions/drowned_pilots/roderick_guile.png) — Roderick Guile sprinkles salt beside a pan of hot sand while his passengers wait in the moonlit fog. SHA-256 `4a1196dd46dae08fae2bd498c0f69e92d9b273cd2c5ecd39bd0ef5f43cf84508`.
- [Nel Hartwood](../site/factions/rime_watch/nel_hartwood.png) — Nel Hartwood raises the ice lantern into a squall while a second flame shines green below her copper pipe. SHA-256 `863a020b261d96c8280b04b1a83c2ee743a4cd1e6224b070942adfa3526d2613`.
- [Alwynn Rusk](../site/factions/white_wells/alwynn_rusk.png) — Alwynn, his white moustache curled into twin spirals, offers a split fig from a wicker basket thick with wet moss. SHA-256 `59e94bf53bfa05b98943b4e3aa5405040c9710b54a05469f94c84263b06711cb`.
- [Renna Vale](../site/factions/tide_mothers/renna_vale.png) — Renna Vale raises a hand bound in red cord. Below a cloak of three layers of lace she carries a ring of keys, turned away from a stormy sea. SHA-256 `29334257babbeedd977188be92bc6d89cf7e472b89e26d25b39de0008226fad3`.

## The seventh horizon

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six travellers from the salt roads and the Ember Gate. The Blender models and their motion are authored separately.

- [Saela Ryne](../site/factions/brine_caravan/saela_ryne.png) — Saela Ryne holds six brass mule bells and a seventh crystal bell suspended inside a wagon wheel. Salt has cracked her blue goggles. SHA-256 `b5391048ff35a2f9d8efbd5b52f0e4eff77a676c698fbe0ceb8efc3889c917b9`.
- [Idra Keat](../site/factions/glass_witnesses/idra_keat.png) — Ivory-eyed Idra Keat smiles under her crystal-studded braids, holding a cracked silver mirror and reading beads of raised ink by touch. SHA-256 `f06ab8f2803e6667c8e332f38b25ef3b6fe3163c3bfb225c85a7c077f7aac222`.
- [Wendell Vick](../site/factions/fen_post/wendell_vick.png) — Wendell Vick inspects a fan of six letters by the chapel canal, red sealing wax still clinging to his fingernails. SHA-256 `6fe77c7c07b27cd3a811b4529b0672fa8636750f302a557a06d502173173f08d`.
- [Iva Suttle](../site/factions/penny_mourners/iva_suttle.png) — One cup of blue ice rests on Iva Suttle’s tray, five others at her waist. A green cord secures her cracked spectacles. SHA-256 `ec2db963300b72404b2d43dfe97381efab4c2b79ba8c3bece0fd44b93445c7bf`.
- [Olo Bestwick](../site/factions/bitter_guard/olo_bestwick.png) — Olo grips the shoulder strap of his sack of waxed petitions and raises one scroll over his bandaged feet. SHA-256 `d94bd5bfbd6b179b4baf1cfdcfa351451b72d60a741eea854748544bede28d14`.
- [Orvis Cole](../site/factions/ash_porters/orvis_cole.png) — Orvis Cole looks up from a blank ledger through a wide slit in his slate visor. Ink hangs from the nib of his red quill. SHA-256 `23bc68c072fb9f8db58e998306a7676f6a7da7d2a53edf95920291421f5d2679`.

## A door in the sky

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six more workers from the Black Signal and Rivet Hospice. The Blender models and their motion are authored separately.

- [Zella Krait](../site/factions/black_signal/zella_krait.png) — Zella Krait balances on black salt slippers, long magenta joints and hooked crescent lights reflected in the mirrors hanging from her skirt. SHA-256 `c36da9c304f07ec731e305dc51cfab05318f20e6a58bf0409ece4ab951e90c7a`.
- [Drex Vanta](../site/factions/black_signal/drex_vanta.png) — The lacquered mask of Drex Vanta rises like a black spire above his violet robes. He holds a fuchsia crescent and dangling cyan tally beads. SHA-256 `be7eac7b55d876252b6770da8a0baaf1c066289d9494d3eb0a39f4c875a388ff`.
- [Loxley Nix](../site/factions/black_signal/loxley_nix.png) — A cage of ivory ribs surrounds Loxley’s violet throat. Two pale masks wail beneath glowing cyan and fuchsia prongs. SHA-256 `11c13d7911fc58ae58e702e531950acca84039b048bdb5124835d3b4a5798972`.
- [Clem Arbour](../site/factions/brass_ward/clem_arbour.png) — Oak curls hang from Clem Arbour’s patched cheek. Beside the long brass fingers a tiny blue doorway opens in a carved bedpost. SHA-256 `63cb971fb7e6c3e13e36714d15f2e19e3460e7c78ca867d278f864e60aa5ffd1`.
- [Rozel Hook](../site/factions/brass_ward/rozel_hook.png) — Rozel wears frosted goggles on a chain of ivory teeth. Her mechanical fingers hold a whistle and her other arm cradles a red blanket. SHA-256 `bfd0ca2101c8db172e5ae0d047401b0d4526b452689b5f8dbf3fb2af83ffcfe0`.
- [Gann Orlop](../site/factions/brass_ward/gann_orlop.png) — Gann Orlop peers through green goggles as he pushes his empty wheelchair on sailcloth tyres. A tricorn rests on the seat. SHA-256 `b46090a59e86f36da43a396e88d287d240370d9b0b75a72718502bd08fc2b176`.

## A place to sleep

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of quiet houses. The Blender models and their motion are authored separately.

- [Mott Sumner](../site/factions/noon_exiles/mott_sumner.png) — Mott Sumner stares skyward as a wooden wheel turns around a burning hub between the folds of his indigo cloak. SHA-256 `aee3f7c84a985ea37a1229070e9bc199e16ce85b141ae7fb978b4ee4936f3fba`.
- [Orin Wakefield](../site/factions/lock_brethren/orin_wakefield.png) — Orin Wakefield holds a long brass pipe and a lace handkerchief. His scarlet shoes show beneath his blue robe and gold wave trim. SHA-256 `63ee16527d601914a0328de4b113f9c686108e1868f7343adffca0259ffd164e`.
- [Merrin Dale](../site/factions/pale_assize/merrin_dale.png) — Merrin Dale raises a brass flower between burnished fingers. Its pastry mould rests in her other hand beside a bundle of cinnamon. SHA-256 `33c263ae66e5593aeb2d93a48aa08ed6194ffffcf6ac3dace683d22a166d59d6`.
- [Gill Yander](../site/factions/chain_divers/gill_yander.png) — Gill Yander stands in the flooded hold, brass hoops around his ankles and the tiny blue cabin of the Fallow alight in his palm. SHA-256 `9ce3b7655c0ca5a031cb5d18879c909ccb7482ef567d221f141ec5214b3ffa0f`.
- [Dissy Elder](../site/factions/cinder_vigil/dissy_elder.png) — Dissy carries three rejected blankets and a cross stamp. Pink cheeks and tear tracks show through a mask of soot. SHA-256 `8a6f1b92230020097e9f6986368131311270057e182fece05a6fc97814348500`.
- [Kessa Dulm](../site/factions/root_choir/kessa_dulm.png) — Kessa Dulm raises her hand to listen in the cellar orchard. Rows of iron keys are sewn into her green skirt below a golden sash. SHA-256 `5694096af30c03cfaee489f4cf0843e549f4fe69d6bd252a9744517713c5c6ef`.

## Names read aloud

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the Ninth Hour and the Order of the Last Bed. The Blender models and their motion are authored separately.

- [Missus Dread](../site/factions/ninth_hour/missus_dread.png) — The three-eyed keeper of court silk holds a screaming length of crimson cloth beneath a blue glass throat full of captive voices. SHA-256 `e1c2ec9cc066177e6cedc47dd2aeb9fc1f59c2d9f3a06e541a250f22566c66c8`.
- [Pith Adder](../site/factions/ninth_hour/pith_adder.png) — Pith Adder grins under a forked nose and an inverted iron halo. His errand bag bulges with scrolls above a lantern shaped like a cage. SHA-256 `dd10d693dd3beab80d4fc4256afdb45db661af739161fb47300bad0e40be7a6b`.
- [Garn of the Quench](../site/factions/ninth_hour/garn_of_the_quench.png) — Garn of the Quench carries a steaming bucket below a nail-studded iron halo. A white eye boils beside a black socket. SHA-256 `56f5dc700c888ad322da5e11473d633f24a47de5f2aa19004ac886f8ccd0055d`.
- [Hewin Cot](../site/factions/order_of_the_last_bed/hewin_cot.png) — Hewin Cot holds a tiny bunk bed beside his cone-laden pine beard. A glow shines through the lower bunk into his green glass eye. SHA-256 `380ccf4c8407ed4032524b8eb844219155f0bdc663002cf3f1a60567699e2d96`.
- [Talla Skep](../site/factions/order_of_the_last_bed/talla_skep.png) — Wool wraps Talla’s wind-burnt cheeks as she hurries through the arch with glowing bricks in iron baskets. SHA-256 `4e595b1c26beb0890591a6a44270e16e2ceafc2d8e337a06c4719d2718878a26`.
- [Brig Malvern](../site/factions/order_of_the_last_bed/brig_malvern.png) — Brig Malvern reads a stack of missing person notices by the steaming copper, his free hand resting on a slotted oak paddle. SHA-256 `cf5bac6bee39df8826c7a30e36e05f94727fa03342d4b9d918cdb061ffde71c3`.

## The absent husband

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six witnesses to a wedding beyond the harbour chain. The Blender models and their motion are authored separately.

- [Hira Talc](../site/factions/pelt_court/hira_talc.png) — Hira holds up a penny above the pair of occupied boots in her breast mirror. A blue polishing cloth falls from her other paw. SHA-256 `013cfad63db4eefba64f94e599cbfc1d59b1a9b24d95eb3920bb4749b380e141`.
- [Orren Rooke](../site/factions/pelt_court/orren_rooke.png) — Orren Rooke holds two entwined rings on his baton. Folded papers with red seals line the hood around the African grey parrot’s black bill. SHA-256 `dd1ed28ea8280766d4cf78166475719ce9269ed35648c0db4d9d6a63d099fc5e`.
- [Bera Driftwick](../site/factions/pelt_court/bera_driftwick.png) — A spotted harbour seal holds a gold wedding band on a red cord above the quay. Six brass keys hang from her short navy jacket. SHA-256 `4c252cd1d8a6937227e50374a1adb22029d94086685f61b6c36b448b83b29a8b`.
- [Pippa Valeglass](../site/factions/pelt_court/pippa_valeglass.png) — Pippa Valeglass, a pale fennec fox seamstress with a rose eye patch, carries a blue parasol embroidered with a map of the wells. SHA-256 `1c072f49707420f2355aea7c28ae8ae51078f90b3f2df11fbcc3d6c768b8426a`.
- [Gannet Olvey](../site/factions/pelt_court/gannet_olvey.png) — A pale oryx in embroidered teal studies a tiny gilt buckle and the worn leather boot in his other hand. SHA-256 `584dc30a84500606f2597a9b780454d7dc07ccadbe85d96276b9da8e09dca52c`.
- [Jannic Bore](../site/factions/pelt_court/jannic_bore.png) — Jannic Bore holds a pierced water share above his striped robe as widows queue at the well with their empty jars. SHA-256 `17ec54b0d0d43b85efbdcbf28e44e839488b46813e8cf87f416f8f1ce80725d0`.

## The measure of a day

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of time and measure. The Blender models and their motion are authored separately.

- [Marda Fennel](../site/factions/ember_ledger/marda_fennel.png) — Marda holds up a brass balance. A wedding band rests on one pan and a mound of flour fills the other. SHA-256 `7a0611a4018e6a6d0b051258c504779d8fb80fff7aac5d34062859a0f5c88f6b`.
- [Jora Linnet](../site/factions/bell_wardens/jora_linnet.png) — Jora Linnet balances a black rook above a brass sundial. A white streak crosses one brow, and red rope coils around her bell hammer. SHA-256 `fff2a9c6c29ee083b243754be5a54edfa52a9dda1d4e36c612eb1099f1d1df7c`.
- [Hilde Briar](../site/factions/reed_sisters/hilde_briar.png) — Hilde wears a crown of nettles above purple lips and carries a single golden reed beside a seedling in a bowl of dry clay. SHA-256 `5a88cb8eed054c5f723d38b18526b1fee5db534903506688bdeba99687e909fa`.
- [Theron Clout](../site/factions/cinder_compact/theron_clout.png) — Theron Clout wears two rings on a cord and a coat of sealed commissions. A red quill trails a long floating order while flame licks at an open cupboard. SHA-256 `1a13e63dd9fdf4ec4486e7130400dce1a1c0e05a6a344e56fc96e0ccf4ca4e0c`.
- [Rinna Cowl](../site/factions/exact_word/rinna_cowl.png) — Rinna listens to one suspended raindrop under a copper gutter while holding her book against an indigo robe. SHA-256 `5145d48ddb42ef7a09672bdb4eb6532e4232119b017bcdac9e04bac656052f15`.
- [Tallis Grebe](../site/factions/unwritten_roads/tallis_grebe.png) — Tallis Grebe raises a small carved house in ink-stained fingers. Her other hand grips a silver ruler beside the long survey table. SHA-256 `cbae9123120d766544d7c8018d2f611cd709449ce9090c2313f619d995cf3e4c`.

## Forty suppers

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of beds and ovens. The Blender models and their motion are authored separately.

- [Vesta Shore](../site/factions/grave_tithe/vesta_shore.png) — Vesta balances a roll of shrouds on one shoulder and holds a fan of unsent letters. The company cart waits in the firelight. SHA-256 `428a31508a835b388517a5632799c3b23afce44e38cb74570695560da11f4693`.
- [Aurelian Ness](../site/factions/lucent_synod/aurelian_ness.png) — Aurelian Ness cradles a tiny sun before the Synod furnace. A gilt mask frames his blistered nose, and rows of smoked copper pipes rise above his mantle. SHA-256 `9fbb783bcbca36886c1980119076ca86ae176c0c02a9cd28bd2eab5199370d25`.
- [Vassu Pearl](../site/factions/charnel_night/vassu_pearl.png) — Vassu Pearl bears a village behind a doorway of wet black teeth and moonlit pearls. His other hand holds a mason’s trowel. SHA-256 `8b52c971be8467a1f7160cdc2f003b0eb512d14643f0d5d83e4355a800190665`.
- [Elske Fray](../site/factions/the_afterward/elske_fray.png) — Elske Fray cups her ear in the wet washhouse. A second hand presses out of a fan of pink pleats behind her. SHA-256 `09bd6222cfc700747ea8fa9dbd06d1297990302461f6b741949956327e078f37`.
- [Davy Ettle](../site/factions/root_choir/davy_ettle.png) — Davy raises a finger to his split lip and offers a bitten pear with rows of teeth in its golden flesh. SHA-256 `a590b0e01b8b4fe0c224bfbb998409f37f618f1a7a57514fa67cc9a7a0ccace3`.
- [Horace Gild](../site/factions/mile_widows/horace_gild.png) — Horace Gild holds a bowl of broth in his black riding coat, turning from his silver eagle cane to watch a woman in the rain. SHA-256 `3b600ad4ef019267393614b30c855e0ca204543c3031ee4e1f4cb3d6db8d4d94`.

## The waterline

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six witnesses on the coast and in the wastes. The Blender models and their motion are authored separately.

- [Ida Swanne](../site/factions/drowned_pilots/ida_swanne.png) — Ida holds out empty hands in lace gloves while a gull balances on her wrist. Her traveling case hangs at her hip. SHA-256 `4c5d4ca911d751f59d2722f7313834ea3ecd7c850868f7b2a6f73159259546a9`.
- [Sivert Coil](../site/factions/rime_watch/sivert_coil.png) — Sivert Coil bares a chipped tooth under a red wool cap, with a blue ice lamp and splintered oar held against his oversized ochre oilskins. SHA-256 `7d80576e4e83e50495b88228f24e49aa187a2e1cca0d4e82e4bb113f00e87204`.
- [Kilda Merren](../site/factions/white_wells/kilda_merren.png) — Kilda peers over her mother’s round spectacles, chalk in hand, between the falling water marks and her cedar rod. SHA-256 `e0ff342ec2504633df883be1dee6f0d119f159e9a389229a3d5d01e04766fd18`.
- [Tammie Bolt](../site/factions/tide_mothers/tammie_bolt.png) — Tammie Bolt of the Mothers of the Ebb wears fine gold rings and carries an ember iron as wet shadows creep across the white sheets. SHA-256 `3174dc9d199dd3c301ed58348ac76d40be047cf8ca8ae230435e9e508a968388`.
- [Innis Dove](../site/factions/brine_caravan/innis_dove.png) — Innis bows under a broken wagon wheel, one hand gripping a turquoise bottle and the other a crook strung with gourds. SHA-256 `30301e291fe8ebd5c75a95ae77b677ae790f1bf8cae5d0dbaf812824dbdfeac8`.
- [Ulan Wroth](../site/factions/glass_witnesses/ulan_wroth.png) — Ulan Wroth lifts a cracked mirror between long gray fingers. A bell hangs in the glass above his rolled leather apron and salt-dusted shoulder. SHA-256 `a341615b9bd22811a643c305da4c7ad19829ab5c7009aa251704085f3500845c`.

## The keeping of small accounts

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of letters and measures. The Blender models and their motion are authored separately.

- [Cissy Creel](../site/factions/fen_post/cissy_creel.png) — Cissy grins between two lit rushes. A face rises from each flame and quarrels with its twin above her straw hood. SHA-256 `15c3d72078ece66ccb5c12f73037c6793773826ff9f5c1e8c75b722b97ae226c`.
- [Ewan Prell](../site/factions/penny_mourners/ewan_prell.png) — Ewan Prell raises a bent penny in white gloves. A black tear crosses his cheek above a linen ruff, and his other hand steadies a seven-wire counting frame. SHA-256 `2afbe22b705d3ca2f3c42bc197845cfc7bea07757a72e15c3262b8d8cf3634e8`.
- [Wilma Gale](../site/factions/bitter_guard/wilma_gale.png) — Wilma Gale raises a spotless ladle above bloodshot eyes while keeping the captain’s covered meal steady on her palm. SHA-256 `aa1cdf6c9999f5ce6ea392c27fc52045c7c34c5c4ba1bb4015871fc119a5c1ca`.
- [Githa Sway](../site/factions/ash_porters/githa_sway.png) — Githa Sway, the red-nosed cane lender, carries seven carved walking sticks on her back and cups a green cutting in a cracked pot. SHA-256 `3293feefcd139f38cb3c763eeb9d7308c3599134b36ec123bb437d2deadc4486`.
- [Tella Pave](../site/factions/lock_brethren/tella_pave.png) — Wearing a yellow rain cloak and glass bangles, Tella smiles through the gap in her teeth and lifts a brass water clock. SHA-256 `9c5dfaf4839fb01cd77d2c8fbb9ef56262c60e614537fb3fe1e30db6040a65a1`.
- [Taro Glen](../site/factions/pale_assize/taro_glen.png) — Taro Glen holds a tiny white mouse on his palm beside a gold assay weight. Two more mice peer from his many-pocketed coat. SHA-256 `e4234b765ec566d15f2a981311bb24453e6076c7c1a861addb81f1642c40b991`.

## The violet line

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the Black Signal and the Rivet Hospice. The Blender models and their motion are authored separately.

- [Asta Splice](../site/factions/black_signal/asta_splice.png) — Asta stands on the salt with a black bouquet and a cyan crescent. A veil of charged filaments pours through her shoulders. SHA-256 `5f0d4cb23df670bbe81c31e5ea1a032d0d2d41c5e546a58105ca20d3e83b5066`.
- [Yevra Glass](../site/factions/black_signal/yevra_glass.png) — A silver fracture crosses Yevra Glass’s eyes as she raises her pink-bangled wrist. Cyan and fuchsia ribbons wind around a serrated crescent and skirts of violet glass. SHA-256 `0a80ff7e28beaa06ba7662299d6dc57ce34d98e6adc9cfe39c558a3cafeaab12`.
- [Odinel Vossik](../site/factions/black_signal/odinel_vossik.png) — Odinel holds up his palm as a single pink hand circles the unnumbered black dial in his chest. A crystal hangs from his other fist. SHA-256 `a2dc61d131dcb6821eb7fc187a25996fa47d6465278cd094d51b1e0f753b7b4a`.
- [Adra Pinch](../site/factions/brass_ward/adra_pinch.png) — Adra Pinch holds a dripping brush in one brass claw. A pressure gauge in the other points to a violet line beyond the final mark. SHA-256 `f66e1f5dd9856d54efcaf3bddf4d745879c4f6554d6d97c036abe0fda16d29a5`.
- [Yorn Brisk](../site/factions/brass_ward/yorn_brisk.png) — Amber goggles catch firelight as Yorn presses letters to his chest and balances hot coals in a scoop replacing his left palm. SHA-256 `fa93b35a5c8278a8059acc2cc62c6d26e063d7a217f48b80c36d3f0d796a9d45`.
- [Pella Lusk](../site/factions/brass_ward/pella_lusk.png) — Pella Lusk rests pale nails tipped with soot over six signets pressed in ash. A piston arm grips the sieve under mismatched glowing goggles. SHA-256 `bca0754dd0a88cadfbef0215b9d406d07d42b11f70038f8599be64846a3f5352`.

## The road back

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six assessors and shepherds along the road. The Blender models and their motion are authored separately.

- [Numa Stile](../site/factions/chain_divers/numa_stile.png) — Numa wears a red glass lens and a heavy brass diving helmet on her back. Four baggage tags hang opposite the plumb line. SHA-256 `5e9cfd0bff7ab39eca5cf53bcb5687ddcd804bba0fd6db8ce730e16de881d119`.
- [Tolla Rusk](../site/factions/cinder_vigil/tolla_rusk.png) — Soot rings mark Tolla Rusk’s brow. The veiled grave shepherd carries a horn crook, a bundle of fresh parsley and a scorched green coat. SHA-256 `bb070368913215fd78d431e3a46e1f181c81a97c1f407ccac49a2b9d2df6c868`.
- [Janna Gooden](../site/factions/noon_exiles/janna_gooden.png) — A shadow under the rush hat of Janna Gooden holds five bright red fingertips toward the sun. Her sign points away from the closed gate. SHA-256 `46d9aabbc8d5a45c08fc3f5a560a259d38d6da2b0de920b4942ef5ddba79596c`.
- [Lewin Spall](../site/factions/ember_ledger/lewin_spall.png) — Lewin Spall, a wiry miller with long teeth and a drooping violet cap, hugs a tally wheel. A loaf hangs from his belt. SHA-256 `bf4249f13ceb7b50a970fcb86999ff22f17b6fafaf617ad23ce956b7535ec646`.
- [Merrick Gull](../site/factions/bell_wardens/merrick_gull.png) — A crowned rook feeder whistles over his pointed chin and flying yellow scarf as the black bird eats from his glove. SHA-256 `a79166d8014d94665136c069f39927735683f7345bc74c05c9044190af5d8893`.
- [Osa Kemp](../site/factions/reed_sisters/osa_kemp.png) — Osa Kemp raises a leech bearing a drowned tooth above the scalloped scars on her wrist. Two glass jars hang at her side. SHA-256 `3e082cadb6db653bd5dd1f1dc52b1d8e8ec2cf11efacf6af2d0c2d70177ec4a2`.

## The garden beyond the seal

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six witnesses from the foundry to the marsh. The Blender models and their motion are authored separately.

- [Alma Grieve](../site/factions/cinder_compact/alma_grieve.png) — Alma carries a jeweler’s hammer beside the brass door of a house lost inside the foundry. The little room is still lit. SHA-256 `6cdf474b31be1bbc65e2c2b36e3097250c7d650b2134a2f2fd4aaca577a49ceb`.
- [Mateo Spelt](../site/factions/exact_word/mateo_spelt.png) — Mateo Spelt wears a green-tipped white beard and a mason’s apron full of chisels. The stone toad in his arm lets water spill toward the lost garden. SHA-256 `3347705bae5543aada5d5694936031239442ea646bc56fffe9a71c05f1020ba7`.
- [Rowan Glass](../site/factions/unwritten_roads/rowan_glass.png) — Rowan holds a brass compass and a forked hazel stick in the dim northern light of the March. A long map case hangs beside his plum coat. SHA-256 `f1115cefcc6af5e192d3421d8b5f0ffd8f4077ce05b641b82ee8a9f1ae3cdde8`.
- [Ansel Pry](../site/factions/grave_tithe/ansel_pry.png) — Ansel Pry wears a string of dice. In the mist beyond the grave cart, a mismatched pair of shoes carries rolled-up letters. SHA-256 `6a728ff74bc337739588c90951a4b849f6b6d5f297f145d3eb0d1a6130e97f01`.
- [Lysanne Chip](../site/factions/lucent_synod/lysanne_chip.png) — Lysanne carries an abacus and the dying little sun in a brass cage. Black tally marks cover her high forehead. SHA-256 `44d027ac731815769c04a9fcba91f026a883c9831c724ba66543d488823e6c76`.
- [Harra Twelve](../site/factions/charnel_night/harra_twelve.png) — Harra Twelve holds a casket of ivory hands beneath her folded wings. A moth rests on her staff while fingers curl beneath her jaw. SHA-256 `34c44077901134e4c185b89291ca1c3479bca67787dfad253a5c6828a8424a52`.

## One shoe from every pair

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the Ninth Hour and the Order of the Last Bed. The Blender models and their motion are authored separately.

- [Verret the Slim](../site/factions/ninth_hour/verret_the_slim.png) — Verret stoops under a ruined tower full of glowing eyes. His horns pierce a white cap and his stone screams. SHA-256 `c4208171debce979bc6bab9cbb680c95785271b26eb97697d1bf6f8d9c545f70`.
- [Malda Knock](../site/factions/ninth_hour/malda_knock.png) — Nine candles burn on Malda Knock’s inverted halo. Black roses grow from the bridal usher’s mouth, and a stone swings in the broken arch of her staff. SHA-256 `f10d454ebaa323ecd5c44853a7bb139e404bbb1a7b2347c0d7fdb14b159a9cfc`.
- [Cantor Spite](../site/factions/ninth_hour/cantor_spite.png) — Copper wire binds the three chins of Cantor Spite. A bone baton and a burning hourglass flank his gold wedding rings. SHA-256 `2ecebe4eee91a6f376bf1424a0cf9dd70e9970c3a2a82cb92106b6ca8770c500`.
- [Lys Buckle](../site/factions/order_of_the_last_bed/lys_buckle.png) — Copper pins circle the white bun of Lys Buckle, who carries an empty robe and a red-ribboned white slipper with a letter inside. SHA-256 `2567d8dd02dabb9020dcf7e36c792674ad35661ffc68d1e8a820e0be5f33f847`.
- [Cale Pinner](../site/factions/order_of_the_last_bed/cale_pinner.png) — Smiling under a white linen cap, Cale shows the little gold ward map he has cut in the sole of a shoe. SHA-256 `8ba1be002077ba6c834e1bb486bd849c2ae602a9938f7f1a163556d7a8dfd630`.
- [Enid Cosh](../site/factions/order_of_the_last_bed/enid_cosh.png) — Enid Cosh holds a linen parcel marked with a crimson hand print. Purple knuckles draw the red thread from her spool beneath a halo of pearls. SHA-256 `23dca82e8c0864c8fd689cd2c055dfc6698efa2a5fbcc4308a821630399e5cab`.

## The third hand

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six members of the Court of Hide and Horn. The Blender models and their motion are authored separately.

- [Nim Tremain](../site/factions/pelt_court/nim_tremain.png) — Nim carries two matching name boards and a red bell buoy. Two tall ships sail by moonlight behind the puffin. SHA-256 `0c7de36f899cae7123113bf319f31fa7e7c8b39eec22fbf0a88cb6b2480c1ff8`.
- [Ruth Sandlace](../site/factions/pelt_court/ruth_sandlace.png) — Ruth Sandlace, an upright golden-faced sea otter, wears a sailor’s cap in a braided kelp sling and a tiny pink shell in her chin hair beside a wreck. SHA-256 `41d67a47fb9511f116941fdc188ee27c9742070a781c6264cbb54e961543db45`.
- [Cormac Muirfin](../site/factions/pelt_court/cormac_muirfin.png) — Cormac Muirfin turns a gold wedding band in the dawn light. More bands hang from the netted coat of the cormorant diver. SHA-256 `c8bf2820af3c67c3f8a3d43237cb351b4eb1b6516234e71a26610f73a4990d9a`.
- [Dessa Cawl](../site/factions/pelt_court/dessa_cawl.png) — Dessa Cawl, a furious herring gull in a tarred hat, carries two red marriage books. A sea-green hand writes in the first. SHA-256 `2c563c0e641d718f61dc5d2b55ad389036cdbd1cf32d31ab2e6952b365d5e775`.
- [Balin Fluke](../site/factions/pelt_court/balin_fluke.png) — Balin studies his wedding ring above a locked toll box, one long tusk resting against his sea-green scarf. SHA-256 `be0c31b14c7d61f1988181b78bfa8bbe6da7212f2f78dca8f719530b2595e4a5`.
- [Elsin Cresset](../site/factions/pelt_court/elsin_cresset.png) — A scarred ivory bear in a midnight sealskin mantle carries the coals of twelve lost homes under a triple-tined hearth rake. SHA-256 `1ff5fc09aace83a934aa8a0186c25587fa6371c8bc8cb94e99d186ee73c1ccb3`.

## The number in the spoon

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers on the road from Hearthmere to the wells. The Blender models and their motion are authored separately.

- [Burt Flet](../site/factions/the_afterward/burt_flet.png) — Burt holds two china bowls and a lion knocker. A row of knuckles shadows his eyes above a drooping moustache. SHA-256 `25adcd4e19114fc62d94e15f927019c9999665b12c044991d432d0428299cf42`.
- [Hester Morrel](../site/factions/root_choir/hester_morrel.png) — Hester Morrel, crowned with apple roots, displays a scored apple beside a tiny silver saw. Black juice runs down her wrist beneath coal-dark lips. SHA-256 `af1c1755b1f13e803367fe27c57873f3c14aebb54c17e2e8a29e55273e294840`.
- [Emmie Hobnail](../site/factions/mile_widows/emmie_hobnail.png) — Emmie lifts the silver spoon beneath a cloudy moon. Straw ties back her plum sleeves, and a ring of forks dangles below one fist. SHA-256 `9c80593ab3f6ca8bd145ebe3a858afad01e1910475004c13f9f38dfb184f3e85`.
- [Trema Vail](../site/factions/drowned_pilots/trema_vail.png) — Trema Vail looks out from under her ochre hood. A tiny ship shines blue in her lantern as her bare foot tests the mud. SHA-256 `74ca8dcadef477790aaac7637a6291efd08ef28cdf380039b3babb579ce9c6a7`.
- [Jackel Vint](../site/factions/rime_watch/jackel_vint.png) — The magistrate in tall cork pattens raises three golden hulls on his palm, one white sail above them. SHA-256 `b40f5da01b400b9f6b65fb7935b9f9689faf41712d7d771eb4d40d4c00537e2f`.
- [Junie Hasp](../site/factions/white_wells/junie_hasp.png) — Junie in black trellis gloves carries six fresh fig cuttings and a white grafting staff beneath a broken aqueduct. SHA-256 `980342bf20b97a2f028e2640607e296451df2e2668d4cbb71da65b1e571b191b`.

## The ninth wagon

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six passengers between the coast and Salt Watch. The Blender models and their motion are authored separately.

- [Skalt Bolt](../site/factions/tide_mothers/skalt_bolt.png) — A sealskin shelters Skalt and a tower of bunks. Two birth cords trail from the shell at his chest. SHA-256 `cb90cbb05625f8fddc5d6bd58603a95af47c261e157c3ec6409a120570b4b6b0`.
- [Coryn Flint](../site/factions/brine_caravan/coryn_flint.png) — Coryn Flint pours a copper ewer into a cracked blue cup beneath her dripping blanket. A path of other cups recedes across the salt flats. SHA-256 `a01f9eede7a5c8910a83708ba7348d4fcc7655d0c042a6d07a3ac6eeb21422f8`.
- [Gailen Fitz](../site/factions/glass_witnesses/gailen_fitz.png) — Gailen raises a shackled hand against the light from the east pane. A square of bare glass rests over his striped tunic. SHA-256 `b604c4f3a621b2ccbfaf57512d02fe0f2026b56f8106e587f26e91231b7f2d8d`.
- [Ross Farthing](../site/factions/fen_post/ross_farthing.png) — A bald seller in a yellow ruff carries a long glass siphon and a flask with a cottage reflected in its glowing oil. SHA-256 `b246f21674787009ce9ae2ba9d82f9a8d216b2f73abd5ed12d27028494971795`.
- [Marn Bodkin](../site/factions/penny_mourners/marn_bodkin.png) — A man in a neat plum coat argues through blue lips with a penny raised and a stool under his arm. SHA-256 `c0d94f5e9f5d471a9c0ec92be92f8d55666edf626fa7671621e52858edfddc60`.
- [Ilva Garth](../site/factions/bitter_guard/ilva_garth.png) — Ilva watches the salt caravan with a hooked pole in one hand and a bronze wheel with one blood-red spoke in the other. SHA-256 `685ffedf0682dced718c72ce1c7c44097105d5a0370d7f63c4fb8cc3a6175ce4`.

## Breakfast at low tide

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of the crossings. The Blender models and their motion are authored separately.

- [Ferris Noon](../site/factions/ash_porters/ferris_noon.png) — Ferris brings a string of painted cards through the Ember Gate. A marigold survives in his iron tongs. SHA-256 `5a0102ce1a5d8dedebd12997ac8be114cfe9373c1365f2b1bffaaee6cae9dcf7`.
- [Derrick Bale](../site/factions/lock_brethren/derrick_bale.png) — Derrick Bale grips a tarnished gate latch beneath his swollen checkered sleeve. A tiny oarless boat swings from his other hand under the sluice arch. SHA-256 `01e2d56b869fe0156d1b118d0a4f0552bd59ca2f66f32655b9a440b3576cffc1`.
- [Odo Thresher](../site/factions/pale_assize/odo_thresher.png) — A brown mouse perches on Odo’s velvet shoulder as he raises a cinnamon-dusted sugar scoop above his judicial teapot. SHA-256 `126b1d4e789ad48156c90112f0031069259d46dd6bbedf139631f10f0a588cac`.
- [Tris Cleary](../site/factions/chain_divers/tris_cleary.png) — Ghosts steam from a copper kettle in the hand of a ferryman in a diving helmet with frost on his black whiskers. SHA-256 `4e3f589df2d4f1903b917e085c6816f9e65760497d7c7abdb7787b4a31931eb1`.
- [Keir Tingle](../site/factions/cinder_vigil/keir_tingle.png) — Keir whispers into a trumpet, a moon quilt over one arm and gold clasps running down his wool coat. SHA-256 `0c89cfa74a65b7da06962a09590615fbbd8b6d083ced15dc972a239c9d929258`.
- [Bree Aspen](../site/factions/noon_exiles/bree_aspen.png) — Black lace replaces both cheeks of Bree Aspen under a starry parasol. She shelters a missing traveller’s neatly folded shirt. SHA-256 `1f4181966b33331ceebd7958c2c44fce7d30e8d6a652fa986abb5f71b19c4262`.

## Beds for the road

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of beds and bells. The Blender models and their motion are authored separately.

- [Aster Coldbed](../site/factions/mile_widows/aster_coldbed.png) — Lavender dust covers the matron’s hands. Small porcelain houses hang among the long keys of the halfway dormitory. SHA-256 `52e37949f077ac3de0ab08ad012591894af4f093263a740dbe0d6294988749bb`.
- [Brammel Bow](../site/factions/cinder_vigil/brammel_bow.png) — Brammel Bow raises a cluster of brass tags above the falling ash. Three faces sleep in the folds of the embroidered blanket under his arm. SHA-256 `e6da76ddadb3ab0859f221dbc04f514ce21a3524a305b1bd651d6f0d00bc4bf4`.
- [Corin Wyre](../site/factions/noon_exiles/corin_wyre.png) — Corin raises one finger in the shadow of the broken dial. His white wool coat frames a black wedge beneath his chin. SHA-256 `552583e687b2ef385b4d3599d102f8fac7d86a341156199c1ae7f942cfe42b82`.
- [Porla Jenk](../site/factions/root_choir/porla_jenk.png) — White clay on her nose, Porla tilts an ear to one of two bowls connected by blue whispers beneath a canopy of roots. SHA-256 `387e876bd740b0e36a40849b4c8fe7504dff8e2646a700df47660277cd2bb6e2`.
- [Yvette Knot](../site/factions/mile_widows/yvette_knot.png) — A stooped widow holds the gold ties of a rolled blanket, five silver needle eyes above her grey bun. SHA-256 `5b7c9bbf5c83921f658e8d3996dd0cfc46cab70d970b56fb7d89feedafa483ae`.
- [Paul Dornay](../site/factions/drowned_pilots/paul_dornay.png) — The bronze-bearded pilot lifts his barnacled oak clapper above a green bell as the tide reaches a drowned city. SHA-256 `7136851a19d997abc5860f916804cf0b979f38cb83e424429382371614a6c7ac`.

## The missing rungs

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six witnesses from the coast, salt and fen. The Blender models and their motion are authored separately.

- [Unna Rend](../site/factions/rime_watch/unna_rend.png) — Unna raises the one red lamp on the winter shelf. She carries a rope ladder above her bundle of broken rungs. SHA-256 `a5e30f5d8e55c4e9b7f9f85c6c2394b17e4fdb9d9c9595a76ccbabb654584d8b`.
- [Merek Tin](../site/factions/white_wells/merek_tin.png) — Merek Tin balances a double-bottomed ration cup on one palm and a burnishing hammer in the other hand. Stones spill from a belt pouch beneath his pleated sleeves. SHA-256 `c5513585abbe0542ca73814658bf6079ad28f2423cf8a57daa99a0df72717c79`.
- [Elspie Mull](../site/factions/tide_mothers/elspie_mull.png) — Blue dots encircle Elspie’s pursed lips as she cradles a pink conch. A single bubble hovers above her palm. SHA-256 `217d1a45fbeef96b37e7e594680e7943b6f3e92f3d637073fad14dd89d5cc983`.
- [Dovet Clove](../site/factions/brine_caravan/dovet_clove.png) — A merchant in a salt-crusted mantle presents a fan of smoked lenses below the twin burns under his blue eyes. SHA-256 `db8be837d124cee407254b74e0dfc84249bb626f539d3d02e4647abdaa3bfb99`.
- [Suvi Brant](../site/factions/glass_witnesses/suvi_brant.png) — Four eyes look out of the custodian’s mirror beneath a silver chain veil. She holds four wedding rings on a velvet cushion. SHA-256 `b2d9e544d295bb5b21d29de14f503447b195564a7f7634cbc1fd88b5c79ea8a5`.
- [Bran Lowrush](../site/factions/fen_post/bran_lowrush.png) — A rushlight above Bran’s brow catches the salt rain as he carries a lone paper scrap and a staff crowned with reeds. SHA-256 `bf36619cfee7ebd4984c2b37b197317af5fa4331172a5a0c777e41ddb08e597a`.
