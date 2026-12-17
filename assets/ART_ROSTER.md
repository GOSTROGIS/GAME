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

- [Dravik Soot](../site/factions/brass_ward/dravik_soot.png) stands among the Cinderward furnaces. Keep the smaller cracked turquoise lens on the viewer’s left, the orange lens on the right, the patched scalp, strapped jaw, chest grate, wrench and mismatched piston fist. Use a worn oil surface and amber furnace light. SHA-256 `0e8e39778b3f1ff3fb7e9cb37ac09681fb94f4fe6833907e5de1c4e0681c04b8`.
- [Nyx Vey](../site/factions/black_signal/nyx_vey.png) conducts from the salt plain beneath a ruined cathedral. Preserve the split visor and exposed teeth, the thirteen spiked nerve vanes, the dark rib plates and the divided light blade. Keep cyan and fuchsia distinct against the grey ash. SHA-256 `fd817f4aed66f990911486bed310b4abdca3bad450a9e328a2ba0920fdf474f3`.

## Witnesses of the stolen discharge roll

Original portraits generated with OpenAI image generation from the project’s Blender studies. The figures and their motion are authored separately in Blender. Preserve the following details in the painted register.

- [Mirla Seton](../site/factions/ash_porters/mirla_seton.png) — Mirla shoulders an ash pannier at the burning gate. Her padded red shoulder and high twists stand out against the soot. SHA-256 `48ed80d296c91707cf7ad8ecf0842e6bf809e4b9d799573cf5c5b72b0a3af9c2`.
- [Stellan Kay](../site/factions/glass_witnesses/stellan_kay.png) — Three cracked mirrors frame Stellan on the salt flats. Silver stitches mark his brow above a teal stole embroidered with gold eyes. SHA-256 `69056b671549012d77c8247a433c360a911b120c22dc0c824f2f4db70c991e83`.
- [Luthra Sift](../site/factions/cinder_vigil/luthra_sift.png) — Luthra draws a glowing thread between a bronze hoop and bobbin. A soot ring marks her forehead above a quilt of wedding stars. SHA-256 `0c1a33506299c0d875f6002cb84acb0f92ebd9a7926779a15e741b026bbb8752`.
- [Ursella Finch](../site/factions/pale_assize/ursella_finch.png) — Ursella weighs a mouse against a wax paw seal as she holds a bitten loaf. Gold wheat rises from her black court cap. SHA-256 `e4b08139a01531ee29af070466de1656e1eaac5d05d3b7f637df225676ffbf83`.

## Salt and sounding lines

Original portraits generated with OpenAI image generation from the project’s Blender studies. The figures and their motion are authored separately in Blender. Preserve the following details in the painted register.

- [Garth Mora](../site/factions/brine_caravan/garth_mora.png) — Garth wears hammered brass over his eyes. A hollow gourd hangs from his crook above the salt flats. SHA-256 `9aa363da2b7174ed1bd433149b4c277ea8d44aaf49b89889711de29df18b1f68`.
- [Vesta Sill](../site/factions/white_wells/vesta_sill.png) — Vesta carries a copper pail and graduated measuring rod beside a flooded cloister. River glass edges her veil. SHA-256 `e6d6ab937101a1555a4d653c4e1255055377b1c145545e205fbaca8c4b6b1074`.
- [Calder Vestry](../site/factions/bitter_guard/calder_vestry.png) — Calder measures salt under a bent felt peak. His scarred eye catches the light beneath the watchtower badge. SHA-256 `b6d36690ee043e053b2fb1dfdb063ac32de9d6fc91c6c7a3a5d5907c36ed28b2`.
- [Istel Hake](../site/factions/chain_divers/istel_hake.png) — Istel lifts a luminous pane beside a drowned church. Corroded copper frames her face above a suit of green canvas. SHA-256 `853e0df71cb276b608e5e485df11bd17e0df2e16ad08763096bfd68fb144cca9`.

## The four who keep the hour

Original portraits generated with OpenAI image generation from the project’s Blender studies. The figures and their motion are authored separately in Blender. Preserve the following details in the painted register.

- [Dorcas Wrenlow](../site/factions/fen_post/dorcas_wrenlow.png) — Dorcas clutches sealed letters against a blackberry coat. Ink runs down her cheek under a crown of tiny post lamps. SHA-256 `d60d371a36ca45639bc3da3d84f0295cbf8b1e833bd659eb7b0253a2cfb33f35`.
- [Anka Mire](../site/factions/lock_brethren/anka_mire.png) — Anka raises a tuning fork over a gilt hymnal beside the lock. Black organ pipes frame her braided hair. SHA-256 `19b11d6b120f3bed439913524a6705b0f73426f162cce1af6194298e4d7f4324`.
- [Belda Strake](../site/factions/penny_mourners/belda_strake.png) — Six pennies rise from Belda’s black veil as she counts a funeral procession on a brass abacus. SHA-256 `ec6924121eaf0646c040755591dd7184c2f263bae46a9cc1d4d537ae46d93d4c`.
- [Lida Parry](../site/factions/noon_exiles/lida_parry.png) — Lida carries a living shadow in a lantern under an eclipsed sun. Her amber eyes shine beneath the arch of a sundial. SHA-256 `505fefe4a2e0126e9c9c0a0ce759ca7ffe9bc113b1199c8fc93f440cb06ddef2`.

## Three hands and a stolen pulse

Original portraits generated with OpenAI image generation from the project’s Blender studies. The figures and their motion are authored separately in Blender. Preserve the following details in the painted register.

- [Avice Quoin](../site/factions/brass_ward/avice_quoin.png) — Avice Quoin raises three brass stamp palms above a belt of green admission tickets. A metal grille hinges below her mismatched goggles. SHA-256 `77f2716a9105aefc4353c9555fc83ba411564b85c643c02928da17a786298e18`.
- [Hesk Runnel](../site/factions/brass_ward/hesk_runnel.png) — Hesk Runnel holds a pressure dial between twin smoking stacks. A pincer hangs beside his bloodstained apron. SHA-256 `69fb5a87d0e22dd3e175ec2ccca0e6e4a8fe78f2ea12ebe9ae92b880a44fb7dd`.
- [Vexen Orris](../site/factions/black_signal/vexen_orris.png) — Seven glowing pink mouths ring the neck of Vexen Orris beneath his glass jaw. A tuning comb mirrors their arc. SHA-256 `2798680a70b0e836b0bf17340f9fe2cd08954ee3f0dc8d880284aebb3fb2b527`.
- [Sethra Flux](../site/factions/black_signal/sethra_flux.png) — Sethra Flux holds a beating heart in a pink vial. Two cyan bands circle her empty ribs beneath a horned steel mask. SHA-256 `dc9764e800e592b7be7ccfed673e7a7e20baad06ceeb9e3c43c66dec6fc3d9de`.

## Six trades on the other side of the mirror

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the Rivet Hospice and Black Signal character briefs. The Blender models and their motion are authored separately.

- [Linny Ternock](../site/factions/brass_ward/linny_ternock.png) — Linny Ternock holds an empty sleeve beside a copper thread spool. Seven carved chalk fingers hang across her apron beneath her mismatched lenses. SHA-256 `e0809b1ba3652b09d0172a7e76538ae34d48bb2f770cca60c41841bec4ccc827`.
- [Bardel Pith](../site/factions/brass_ward/bardel_pith.png) — Bardel Pith balances a pair of mechanical legs on a velvet hook against a boiler at the far end of a padded wooden yoke. SHA-256 `450d14e689282cabf8fe388d7f0a32853717809d04bf36138a90738f88b5001a`.
- [Marrit Anvil](../site/factions/brass_ward/marrit_anvil.png) — Marrit Anvil wears a stained green apron under a bank of exhaust pipes. Scarred upper arms end in brass hand moulds and rusted pincers. SHA-256 `9e9380a0e78b4acd4263b0e0083a283bc1ec5b61427cbfe601e17f6d01c4f9e0`.
- [Cyr Malvek](../site/factions/black_signal/cyr_malvek.png) — Three violet lines run down the polished jet face of Cyr Malvek. He holds a cracked glass cleaver and a salt mirror trapping a screaming figure. SHA-256 `dee677aaf29b218d969333b33308cd3c315e0788275f9b66e6cf97ce9564e44b`.
- [Vira Axil](../site/factions/black_signal/vira_axil.png) — Vira Axil conducts four porcelain hands on threads of pink light. A fan of black needles crowns her shaven head. SHA-256 `76312dc0cc005909999361c8f8801e23239450ebd96e34c4f353f130f9d61bac`.
- [Iven Coil](../site/factions/black_signal/iven_coil.png) — Iven Coil raises a hooked black staff and a smoking censer. His white clerical collar throws pink light across a cage of open mouths. SHA-256 `d688c2ee84bb6551b4a159bcd85a1cbdab9d358afa7ab2e541c30160533b3eb9`.

## Six ways to find the shore

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six coastal and frontier registers. The Blender models and their motion are authored separately.

- [Arthur Pennel](../site/factions/drowned_pilots/arthur_pennel.png) — Arthur Pennel braces a seven-ringed brass horn at the quay. His red watch cap and torn yellow cape catch the light of the harbour lamps. SHA-256 `31926c020847b24065037733b8ebdf7d69094b05e494e3b44919b85d677408fe`.
- [Minda Lap](../site/factions/rime_watch/minda_lap.png) — Ice pearls and tusk guards catch the glow of the beacon Minda Lap carries up the steps. A second pair of boots hangs from her left hand. SHA-256 `cbeabdbc0e4604fda62838aec45a30329842da58fecc17f74891a979159c6b57`.
- [Berm Collet](../site/factions/white_wells/berm_collet.png) — Berm Collet balances his long forked rod beside a salt well. A bandage binds his missing thumb and cedar splints fill his satchel. SHA-256 `1ab516ece6b49767ef1b7eb710aebd0b4b7f958c84331da7a82dfbec8fb8f537`.
- [Willow Quay](../site/factions/tide_mothers/willow_quay.png) — Willow Quay holds a whalebone comb in the sea spray. Her hair floats up into a ladder of knotted kelp above her head. SHA-256 `c58ad1b57d8412637bb52ef54c6f691954df6d563e5cdf84a63df78d16a25353`.
- [Polly Ven](../site/factions/brine_caravan/polly_ven.png) — Polly Ven holds a great brass tuning fork above her turban. A cobalt sash streams across the salt below her compass. SHA-256 `1ab54f80fbc6bbe07a994a7f50433cf53f33cd0f3c384474038731a492286208`.
- [Elsa Mink](../site/factions/glass_witnesses/elsa_mink.png) — Elsa Mink raises two fingers before a gallery of mirrors. Tiny polished squares hang from her mouth and encircle both wrists. SHA-256 `af90a302666856d7e10629f6e957455859c3410116ec0b39686921f8533a1666`.

## The letter and the locked door

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six market and gate workers. The Blender models and their motion are authored separately.

- [Matty Wickes](../site/factions/fen_post/matty_wickes.png) — Three drops hang above the blue cup Matty Wickes holds in the marsh. Letters fill his pockets below a basket of four burning lamps. SHA-256 `65b6bcdf2bbaae4e64d99eab65a65b75ba3f1c9262194cd52a66fa9b90d3db9a`.
- [Orlo Fenwick](../site/factions/penny_mourners/orlo_fenwick.png) — Orlo Fenwick carries a stool marked by a wet paw print. A caged candle lights his coin sash and paper collar. SHA-256 `de1deac5b8924085b042dd9ee5c8b9a092def57c0b6f970e5166e53f6d01da77`.
- [Bolette Venn](../site/factions/bitter_guard/bolette_venn.png) — Bolette Venn raises a flask over a row of graduated spoon bowls. Clove dust flecks her nose under a white hood pinned with thorns. SHA-256 `8069dc6377aff9195b3d6a698e4d7b9ba0cc1feca12906d50e48d6cf39c8fc54`.
- [Pello March](../site/factions/ash_porters/pello_march.png) — Pello March clutches a birthday card against his chest. More painted cards rise through the ash in his wicker basket. SHA-256 `9cbf9dc68989918108a5ed822830b8218f317276a44464c8567aad3397a022c5`.
- [Len Hodges](../site/factions/lock_brethren/len_hodges.png) — Len Hodges carries an oilcan with a long curved spout. Brass bells hang at his waist beside a green chapel door with iron hinges. SHA-256 `1b49385919651874d674322402e710ababc2674aaf187c533975109762992f4c`.
- [Bel Crowfoot](../site/factions/pale_assize/bel_crowfoot.png) — Bel Crowfoot holds a scored loaf on an oven paddle. Crumbs spill from her sleeves under a headdress pinned with the scales of the court. SHA-256 `d6d592b720b74398bf28369ed046d83db8f2e1f72459d3512e4b3a9a2510c0bb`.

## The last place at the table

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six registers of the roads and underways. The Blender models and their motion are authored separately.

- [Burnie Vell](../site/factions/chain_divers/burnie_vell.png) — Burnie steadies his steaming copper pot in the anchor field, a long ladle held high over a patchwork apron. SHA-256 `d4f006fed512a98617481a6fde674d78b0053f28b1a3d0d96bb9ddd94c49e29d`.
- [Amon Pleat](../site/factions/cinder_vigil/amon_pleat.png) — Amon Pleat raises a striped palm above a ram fleece and carries a carding brush full of grave wool. SHA-256 `309e38b9f745e4ff26ecf638243735041d86a5873d66d4c58753f7e35b1d5364`.
- [Altan Beech](../site/factions/noon_exiles/altan_beech.png) — Altan raises a sundial on a striped pole, yellow eyes shining from beneath his immense flat hat. SHA-256 `8638f2b7c91feb96595f9806a74872d63f4b2270c339ad488ccd0b63575dc94c`.
- [Jonquil Berrin](../site/factions/root_choir/jonquil_berrin.png) — Jonquil cradles a thorn tree bearing six golden singing pears beneath the vaults of Hearthmere. SHA-256 `790151ae3e422c5868e84486aa4372549774b27e6db9fc35ad061af3c1b8da95`.
- [Selda Ditch](../site/factions/mile_widows/selda_ditch.png) — Selda Ditch carries a chipped blue and white tureen, ringing a bronze bell above her mourning skirts. SHA-256 `7000f85a5d2e1f6d381d7506ea57e8b5fea25045c3d77375184d44949a436b00`.
- [Gwen Skerry](../site/factions/drowned_pilots/gwen_skerry.png) — Gwen Skerry holds a pearl aside from the counters at her waist as lanterns light the harbour behind her. SHA-256 `48babb9b22ee2b7e95e45ab4c3ca98e3226f731ad27e0a2fd539f464997067af`.

## The song across the shoals

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six witnesses on the coast and the salt roads. The Blender models and their motion are authored separately.

- [Petrel Wick](../site/factions/rime_watch/petrel_wick.png) — Petrel Wick sings over a wreck, bracing a silver lyre against her sash as she lifts a knotted sounding line. SHA-256 `31d9dcf1bea4ea0e278737f020234fef49eff67f29116b56b3630f61154857c8`.
- [Ronnet Try](../site/factions/white_wells/ronnet_try.png) — Freckled Ronnet Try wears an inverted brass cup and offers a white stone as his empty cart settles into the salt orchard road. SHA-256 `ba8796061731c9d5f8dd6853308b1a64825fad2f3e0b504330ba632fc3aabd8c`.
- [Osse Bellam](../site/factions/tide_mothers/osse_bellam.png) — Laughing in the surf, grey-bearded Osse lifts a pink palm and carries a list of callers beneath two blood-red knots. SHA-256 `112b7d163e50e419fa4b25a1917651fbbf0f3533ee4ee2efbb131fbd86cbc29c`.
- [Yule Appen](../site/factions/brine_caravan/yule_appen.png) — On the moonlit salt flats, Yule Appen raises one beater over his brass-bound drum, sunbursts of henna marking his arms. SHA-256 `21880d2cc07103e5bc82a1f7cf72b7347c0630b648bd50afae455563c0517d8f`.
- [Pavel Keat](../site/factions/glass_witnesses/pavel_keat.png) — Pavel Keat watches a raised hand through a hinged lens. A striped quill rests behind his knee and tiny gestures fill an open ledger beside two slabs of salt. SHA-256 `08bb9ba4826cee32a6950436dc6d57f7f36c257c9fed9868fcc63a509a7d2d5b`.
- [Petra Doff](../site/factions/fen_post/petra_doff.png) — Petra Doff watches a golden strand of oil fall from a copper sieve, one hand resting on her belly beneath a loop of braided reed. SHA-256 `58cfd32b9e9b5a91232feaf49dd407f88d07e37f61fa8c29595f8bbf18e3c2cc`.

## Six places at the bench

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the six trades at the hearing. The Blender models and their motion are authored separately.

- [Sidra Weft](../site/factions/penny_mourners/sidra_weft.png) — A face appears inside Sidra Weft’s caned chair seat as she lifts it above the candle lantern. SHA-256 `1809896b5e4b3434d91362bba225853534e60ce3767afbeccc008ca479e67c30`.
- [Neris Cade](../site/factions/bitter_guard/neris_cade.png) — Neris Cade raises her salt-crusted skimmer beside boiling vats. A copper braid, five silver spoons and a sealed appeal hang over her oxblood apron. SHA-256 `6730c7080d47d8d10f9781b1063d5103175e415a4b475f859151c529ff46183f`.
- [Lysa Odd](../site/factions/ash_porters/lysa_odd.png) — Lysa Odd stands at Ember Gate in a spotless white apron, her dimples deepening as she holds up a tiny red bootie and leans on a walking stick. SHA-256 `7fb71cf980421b1299b029d65cf0f75f4b21001811e0c3ce78640962b1142d21`.
- [Kiva Meade](../site/factions/lock_brethren/kiva_meade.png) — Kiva Meade holds three organ pipes above the flood and curls her plum-stained fingers toward the chapel door. SHA-256 `90d83b096416c3ad9339404bbc96e17d1d1d807d54e4088f154c6522722f0eb9`.
- [Linnet Gowe](../site/factions/pale_assize/linnet_gowe.png) — Linnet Gowe raises his silver brush. Two brown mice peer over a crumb box and a white mouse rides his gold cape. SHA-256 `44e85bc237656d85d8a3a0dc0e1975cbb0b7ee2b0a51e20a49559c12129171a1`.
- [Damra Kite](../site/factions/chain_divers/damra_kite.png) — Damra grips the ring chain in one hand and holds the cabin’s dry bread in the other, a tarnished lantern hanging below her crossed harness. SHA-256 `1dc4544b707ad4414faea201df0f1fd2b0c3d0c0e59860b54fe928ee2c52f7d3`.

## The ninth stroke

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the late watch at the Rivet Hospice and the Black Signal. The Blender models and their motion are authored separately.

- [Tove Brail](../site/factions/brass_ward/tove_brail.png) — Tove raises her blue saucer to the voices, the bellows at her back trailing steam over an iron hand. SHA-256 `e31e373e96ff07014988528646854eb87ee54e42bddefac4fd7f228064207676`.
- [Iskar Fettle](../site/factions/brass_ward/iskar_fettle.png) — Iskar Fettle grips a double-ended wrench beside a vacant cradle. A red leather sling crosses his patched apron beneath unequal glass eyes. SHA-256 `c60e747cdad22bf0981f32f828401b1d55f66bb30b7eb419e0e660a9ec7058ce`.
- [Una Tillot](../site/factions/brass_ward/una_tillot.png) — A silver thimble rests at Una Tillot’s throat beneath two unequal brass lenses. Her seventh cup steams above six frosted cups. SHA-256 `7f2f4aff78251f4ae82366dcc54b92cd05dabfdb5fc3cd3369c4259bd201353e`.
- [Sable Trine](../site/factions/black_signal/sable_trine.png) — Rain hangs over Sable Trine’s claw beneath three cyan arcs, a star pupil fixed on the audience beside her fuchsia scepter. SHA-256 `1e147d1916faba7edb3703193cc2c9a1eaa7d9cf9f9045a1f392e3ebb32ae605`.
- [Orxa Null](../site/factions/black_signal/orxa_null.png) — Orxa laughs below sweeping horns, a bright bead poised in the blue fork while her long, black fingers conduct an unheard song. SHA-256 `66033912602bb88718a6d49362e7704749a1b53177e9e72e4a714952048246ef`.
- [Brenz Gloam](../site/factions/black_signal/brenz_gloam.png) — Brenz holds a ninth clapper still with a thread of blue light. A smoked glass crescent rises behind his ear opposite the suspended bell. SHA-256 `ff2bb13eed8d90e1b09639ec840544c3315f4f832ed63c27ba30de828ed2df16`.

## Eleven clean pillowcases

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the orderlies and kiln porters. The Blender models and their motion are authored separately.

- [Maisy Kepp](../site/factions/order_of_the_last_bed/maisy_kepp.png) — Maisy carries eleven white pillowcases through the empty ward, one glowing warmly beneath her broken halo. SHA-256 `1e67edb745fe80619f0f87c36bd928452300715866519b45d9783045e5cb943e`.
- [Fenn Docket](../site/factions/order_of_the_last_bed/fenn_docket.png) — Fenn Docket holds a quill and a violet ledger with two keys. His smiling violet moustache curls up beneath a thin gold halo. SHA-256 `57e52e9d3fe834efc291ce81de4bce91212e70c81e460cd97135b028b53abd69`.
- [Avice Carrow](../site/factions/order_of_the_last_bed/avice_carrow.png) — Avice Carrow holds an amber lantern high and a blue one low between two beds in the pearl ward. SHA-256 `00cb8974699f8c71db9b30f2fa3dcb5b4c8fcce4e6677af8190055fd85af3851`.
- [Sut the Underclerk](../site/factions/ninth_hour/sut_the_underclerk.png) — Black ink drips from the feather growing out of Sut’s chin as he presents three wax seals beneath nine iron spikes. SHA-256 `14acd2d5d26e7a93082116b05ec74ef04c3df6a01c1ce5542c1a0fff0bf0f8f5`.
- [Hobbis Wax](../site/factions/ninth_hour/hobbis_wax.png) — Hobbis raises a dripping scarlet hand with two bright eyes. A wolf stamp hangs below her blind smile and rusted halo. SHA-256 `80ec3a21d62128d58cba6b09e730cc355639506a58e23d991a4fc42a96e5a8d8`.
- [Old Varkel](../site/factions/ninth_hour/old_varkel.png) — Black hooves split Old Varkel’s carpet slippers as he dangles an embroidered blue shoe and a single heavy work boot from the same lace. SHA-256 `0fafa5ffdd4f1dbb0babc28f8b2c2210ab3566b17e4b1121d7d2abed647ab814`.

## The last bowl

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the Court of Hide and Horn. The Blender models and their motion are authored separately.

- [Tavia Rindle](../site/factions/pelt_court/tavia_rindle.png) — A grey raccoon in a violet smock holds mismatched shoes in a tub of luminous water. A rag doll hangs beside a worn brush. SHA-256 `9d00edcc59c4fef3f1189b8a89d9924ac658334de271c75dd37d20b9f1cce66f`.
- [Dorn Crofter](../site/factions/pelt_court/dorn_crofter.png) — Dorn Crofter lifts a silver ladle above his extra green bowl. A knotted olive net holds back his white and brown hedgehog quills. SHA-256 `ef75c1f1577084db62b9d301a00ff56346558c88fcea6550798dc3f7beccd7b3`.
- [Sylva Churn](../site/factions/pelt_court/sylva_churn.png) — A woodpecker in a leather apron turns from a loose headboard, holding a mallet and a nail. A boxwood ruler folds across her breast. SHA-256 `e2e3e2547c891a40de81257824496d9b27632ed20cafd5148c76246cfcd50d64`.
- [Eckel Tyne](../site/factions/pelt_court/eckel_tyne.png) — Eckel Tyne opens his leathery wings in a stranger’s room, holding a tiny moth in balance against blue grains of sleep. SHA-256 `f4fddb6d69cf969917a16fc766b3f044c6b3a7a96380fd412e7c0caefec50418`.
- [Polly Chimewell](../site/factions/pelt_court/polly_chimewell.png) — White plumes crown a singing yellow canary with a cracked bill. A black songbook is chained to her scarlet stole. SHA-256 `9d8aaaff08233a5a55e6fff947201118f80ec4f681da102ca58ad70aa352f262`.
- [Venna Sallow](../site/factions/pelt_court/venna_sallow.png) — Venna Sallow, a white-lashed Bactrian camel in a torn crimson veil, carries a pair of empty boots beside a bronze scale piled with salt. SHA-256 `35cc6539699fae0164714e0310ce74bfd1f6749c6ae4bd1f9dbd8086c6268a9f`.

## Under the waterline

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the fruit buyers and the callers. The Blender models and their motion are authored separately.

- [Prent Lowes](../site/factions/root_choir/prent_lowes.png) — Prent Lowes holds a candlelit pear beside his smoky spectacles, with a brass horn at his ear and a basket of singing fruit beneath his scales. SHA-256 `d492266f75d0e2dcd942a4d0347ce555a204fb33478beac0af72ffd0c4260ef2`.
- [Mort Tagley](../site/factions/mile_widows/mort_tagley.png) — Mort Tagley holds his carving fork and a board dripping amber sap. His long moustache hangs over teal brocade beneath a milestone pin. SHA-256 `6de588b6e2499084ef98648baaf6a33d572050733244418324b52d899c11a311`.
- [Roderick Guile](../site/factions/drowned_pilots/roderick_guile.png) — Roderick Guile sprinkles salt beside a pan of hot sand while his passengers wait in the moonlit fog. SHA-256 `cd08c8b75ecbd01f8c00e3484019fed608153583b3703d28b486a0858d9585dc`.
- [Nel Hartwood](../site/factions/rime_watch/nel_hartwood.png) — Nel Hartwood raises the ice lantern into a squall while a second flame shines green below her copper pipe. SHA-256 `d6ed54757c582cdbc1d209a9b9e572042e769749bfac6a1c4242f5777a82ce82`.
- [Alwynn Rusk](../site/factions/white_wells/alwynn_rusk.png) — Alwynn, his white moustache curled into twin spirals, offers a split fig from a wicker basket thick with wet moss. SHA-256 `f74a5460d1fda86451346319b3d0b8d68f06814fc2897a00e073a55ca02c7fd2`.
- [Renna Vale](../site/factions/tide_mothers/renna_vale.png) — Renna Vale raises a hand bound in red cord. Below a cloak of three layers of lace she carries a ring of keys, turned away from a stormy sea. SHA-256 `036afa305271886644cdde08d2282c9295422b0104424a0d8c7546bc322a0acf`.

## The seventh horizon

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six travellers from the salt roads and the Ember Gate. The Blender models and their motion are authored separately.

- [Saela Ryne](../site/factions/brine_caravan/saela_ryne.png) — Saela Ryne holds six brass mule bells and a seventh crystal bell suspended inside a wagon wheel. Salt has cracked her blue goggles. SHA-256 `47485a0eb1c4c817d287e4755d96fd7f943342727e8ebaf23889bb0786665001`.
- [Idra Keat](../site/factions/glass_witnesses/idra_keat.png) — Ivory-eyed Idra Keat smiles under her crystal-studded braids, holding a cracked silver mirror and reading beads of raised ink by touch. SHA-256 `0470e7efb0ce425ad17e64c25fdc488a9f3c10d99ba3a7fdbc0de0d086d0cd16`.
- [Wendell Vick](../site/factions/fen_post/wendell_vick.png) — Wendell Vick inspects a fan of six letters by the chapel canal, red sealing wax still clinging to his fingernails. SHA-256 `a0373ccde12d72587745b5ddb1da50cdbdf8731233eec1123f4f6d22a68ef9f5`.
- [Iva Suttle](../site/factions/penny_mourners/iva_suttle.png) — One cup of blue ice rests on Iva Suttle’s tray, five others at her waist. A green cord secures her cracked spectacles. SHA-256 `dde282875fd4654bae805296a22b2ab8762606d7a15ad0f3ff018857b386e8ad`.
- [Olo Bestwick](../site/factions/bitter_guard/olo_bestwick.png) — Olo grips the shoulder strap of his sack of waxed petitions and raises one scroll over his bandaged feet. SHA-256 `fee93713dbfd2f2b8d0791757d104abd42c72473f08866328349146155325c12`.
- [Orvis Cole](../site/factions/ash_porters/orvis_cole.png) — Orvis Cole looks up from a blank ledger through a wide slit in his slate visor. Ink hangs from the nib of his red quill. SHA-256 `55b775c7149e039955a3182b6235391ebcc66cd3e9f950dd593dce119f9be910`.

## A door in the sky

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six more workers from the Black Signal and Rivet Hospice. The Blender models and their motion are authored separately.

- [Zella Krait](../site/factions/black_signal/zella_krait.png) — Zella Krait balances on black salt slippers, long magenta joints and hooked crescent lights reflected in the mirrors hanging from her skirt. SHA-256 `f9165b9471f3b468827199895a9eb5f76fabc39ff897f1927e2c2a4a292deff0`.
- [Drex Vanta](../site/factions/black_signal/drex_vanta.png) — The lacquered mask of Drex Vanta rises like a black spire above his violet robes. He holds a fuchsia crescent and dangling cyan tally beads. SHA-256 `6c61db75dcc71c7c4855f002a9015182e864b299798d37c4c3aa086144cd88cb`.
- [Loxley Nix](../site/factions/black_signal/loxley_nix.png) — A cage of ivory ribs surrounds Loxley’s violet throat. Two pale masks wail beneath glowing cyan and fuchsia prongs. SHA-256 `c40270581df986e5e018123de5b9d6106bcaed1a19be31356e9218856c3b6b20`.
- [Clem Arbour](../site/factions/brass_ward/clem_arbour.png) — Oak curls hang from Clem Arbour’s patched cheek. Beside the long brass fingers a tiny blue doorway opens in a carved bedpost. SHA-256 `589fde67abd4db45676db5ad1592103e67bac75e5bda82ddd5847b15a760ccfd`.
- [Rozel Hook](../site/factions/brass_ward/rozel_hook.png) — Rozel wears frosted goggles on a chain of ivory teeth. Her mechanical fingers hold a whistle and her other arm cradles a red blanket. SHA-256 `c423f52d028e18bc2b9f1ea7cb8c2fcafcb505eeea398a591274a8e7ed7b2567`.
- [Gann Orlop](../site/factions/brass_ward/gann_orlop.png) — Gann Orlop peers through green goggles as he pushes his empty wheelchair on sailcloth tyres. A tricorn rests on the seat. SHA-256 `956dd6fbf42d71f49d0cf20cf1e54e2ebf5c7aaaeec1ea531f4cf6739048baea`.

## A place to sleep

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of quiet houses. The Blender models and their motion are authored separately.

- [Mott Sumner](../site/factions/noon_exiles/mott_sumner.png) — Mott Sumner stares skyward as a wooden wheel turns around a burning hub between the folds of his indigo cloak. SHA-256 `0bf2e15f090a88c137e70fd1092cad7efef3cf46a088f94e7d26282183fe3d0c`.
- [Orin Wakefield](../site/factions/lock_brethren/orin_wakefield.png) — Orin Wakefield holds a long brass pipe and a lace handkerchief. His scarlet shoes show beneath his blue robe and gold wave trim. SHA-256 `b3447c6db513a9fe1082dc52362d1bdae4a873b142f688c8e1991cbe89bcd833`.
- [Merrin Dale](../site/factions/pale_assize/merrin_dale.png) — Merrin Dale raises a brass flower between burnished fingers. Its pastry mould rests in her other hand beside a bundle of cinnamon. SHA-256 `d2f79080915b13d6055c4a24262a4e24549211665a965e1cca3f3f5a149486f4`.
- [Gill Yander](../site/factions/chain_divers/gill_yander.png) — Gill Yander stands in the flooded hold, brass hoops around his ankles and the tiny blue cabin of the Fallow alight in his palm. SHA-256 `9654dbd0a2499d760d4af0ebff5ce2327c6686c2621ec1e7b3bd2ad0cb75843c`.
- [Dissy Elder](../site/factions/cinder_vigil/dissy_elder.png) — Dissy carries three rejected blankets and a cross stamp. Pink cheeks and tear tracks show through a mask of soot. SHA-256 `6cf91beb28d62e15af0c353d624b4d0088056d4ae51c3c059737fb3c5496c033`.
- [Kessa Dulm](../site/factions/root_choir/kessa_dulm.png) — Kessa Dulm raises her hand to listen in the cellar orchard. Rows of iron keys are sewn into her green skirt below a golden sash. SHA-256 `0adc4c2113dbae2dfaea149506d1a42ef229af42f88e0eb49c8dc2cf78b8eac5`.

## Names read aloud

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the Ninth Hour and the Order of the Last Bed. The Blender models and their motion are authored separately.

- [Missus Dread](../site/factions/ninth_hour/missus_dread.png) — The three-eyed keeper of court silk holds a screaming length of crimson cloth beneath a blue glass throat full of captive voices. SHA-256 `8ab1a9b29cc2ff17804f47f7a5e47e31ecf6b03b9310b7329638adda24594de1`.
- [Pith Adder](../site/factions/ninth_hour/pith_adder.png) — Pith Adder grins under a forked nose and an inverted iron halo. His errand bag bulges with scrolls above a lantern shaped like a cage. SHA-256 `9552e53648bfca70dec074a88c3992259e28ccf169ff5ef7de5c18994347cc94`.
- [Garn of the Quench](../site/factions/ninth_hour/garn_of_the_quench.png) — Garn of the Quench carries a steaming bucket below a nail-studded iron halo. A white eye boils beside a black socket. SHA-256 `bb265a73e4199550a3c7840d5eb069889df38e38fee978567c2f19aefdcc0ce3`.
- [Hewin Cot](../site/factions/order_of_the_last_bed/hewin_cot.png) — Hewin Cot holds a tiny bunk bed beside his cone-laden pine beard. A glow shines through the lower bunk into his green glass eye. SHA-256 `89cc3d991277c2dac6f7af199b5a42ab8bb7a10ac51fbb5de3d6bf956151ea92`.
- [Talla Skep](../site/factions/order_of_the_last_bed/talla_skep.png) — Wool wraps Talla’s wind-burnt cheeks as she hurries through the arch with glowing bricks in iron baskets. SHA-256 `ab74d6792a867c5dbfe20a4dfc3f98db2784ac4a392e5b0c4a9395671e290720`.
- [Brig Malvern](../site/factions/order_of_the_last_bed/brig_malvern.png) — Brig Malvern reads a stack of missing person notices by the steaming copper, his free hand resting on a slotted oak paddle. SHA-256 `0d3b8364e7e6298dbdfbc5b0a81071ad871a639c66c603688abd7c92720d1367`.

## The absent husband

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six witnesses to a wedding beyond the harbour chain. The Blender models and their motion are authored separately.

- [Hira Talc](../site/factions/pelt_court/hira_talc.png) — Hira holds up a penny above the pair of occupied boots in her breast mirror. A blue polishing cloth falls from her other paw. SHA-256 `230893ed9919f2aedeead87d5a8f98a29cb87608b45ceadd721b695f819beb16`.
- [Orren Rooke](../site/factions/pelt_court/orren_rooke.png) — Orren Rooke holds two entwined rings on his baton. Folded papers with red seals line the hood around the African grey parrot’s black bill. SHA-256 `072f81caaeb15959564efe031224e476c0431f8eb3618b6192b1e01a3a14743c`.
- [Bera Driftwick](../site/factions/pelt_court/bera_driftwick.png) — A spotted harbour seal holds a gold wedding band on a red cord above the quay. Six brass keys hang from her short navy jacket. SHA-256 `0b54a90b975a35a8ca1c0895f3d23f3f9e5ac5ab2b79ecf2b028f38a67ac44d8`.
- [Pippa Valeglass](../site/factions/pelt_court/pippa_valeglass.png) — Pippa Valeglass, a pale fennec fox seamstress with a rose eye patch, carries a blue parasol embroidered with a map of the wells. SHA-256 `b4d51587a3731efea5ce2a81d1efa46bb5cc33da8738a7af30a8b9587a6eac17`.
- [Gannet Olvey](../site/factions/pelt_court/gannet_olvey.png) — A pale oryx in embroidered teal studies a tiny gilt buckle and the worn leather boot in his other hand. SHA-256 `c260c8007f2c3985b7e86b8e5bf1528439cb3c1ff8365443b863c856d75c99f2`.
- [Jannic Bore](../site/factions/pelt_court/jannic_bore.png) — Jannic Bore holds a pierced water share above his striped robe as widows queue at the well with their empty jars. SHA-256 `a32fc596a2142cee67a25067f1cb7315e7795f988e39a783e9db330690de7382`.

## The measure of a day

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of time and measure. The Blender models and their motion are authored separately.

- [Marda Fennel](../site/factions/ember_ledger/marda_fennel.png) — Marda holds up a brass balance. A wedding band rests on one pan and a mound of flour fills the other. SHA-256 `f002c24a9657536654e1cdc4039d9abd30ea127c0d3965d1a8a18f9a2865193e`.
- [Jora Linnet](../site/factions/bell_wardens/jora_linnet.png) — Jora Linnet balances a black rook above a brass sundial. A white streak crosses one brow, and red rope coils around her bell hammer. SHA-256 `0f3b6b3430d20275c7d9816d6bb14fa49920969828d6edafddce5b7117412c8e`.
- [Hilde Briar](../site/factions/reed_sisters/hilde_briar.png) — Hilde wears a crown of nettles above purple lips and carries a single golden reed beside a seedling in a bowl of dry clay. SHA-256 `9e28d34d4822c942197d8e910ea9105f6415af9c68f311dba4ac3a338f27a36b`.
- [Theron Clout](../site/factions/cinder_compact/theron_clout.png) — Theron Clout wears two rings on a cord and a coat of sealed commissions. A red quill trails a long floating order while flame licks at an open cupboard. SHA-256 `a39750b4002505662f1ff3f6d66eb8000bcc8a9a385386db90e04bc8abfa6f9d`.
- [Rinna Cowl](../site/factions/exact_word/rinna_cowl.png) — Rinna listens to one suspended raindrop under a copper gutter while holding her book against an indigo robe. SHA-256 `6e331f703a512234452d100fb493c6da874b9a9b92e81c5d48704965d2f91cbf`.
- [Tallis Grebe](../site/factions/unwritten_roads/tallis_grebe.png) — Tallis Grebe raises a small carved house in ink-stained fingers. Her other hand grips a silver ruler beside the long survey table. SHA-256 `be7ec983f83faaf8c9fdab3df4554fbb16780a0c2f6e96f4341d554fcf8d788e`.

## Forty suppers

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of beds and ovens. The Blender models and their motion are authored separately.

- [Vesta Shore](../site/factions/grave_tithe/vesta_shore.png) — Vesta balances a roll of shrouds on one shoulder and holds a fan of unsent letters. The company cart waits in the firelight. SHA-256 `b450042193ecf08529551b5b1c38027d201f17f21e4b0b1a2cc7a900eebfa25f`.
- [Aurelian Ness](../site/factions/lucent_synod/aurelian_ness.png) — Aurelian Ness cradles a tiny sun before the Synod furnace. A gilt mask frames his blistered nose, and rows of smoked copper pipes rise above his mantle. SHA-256 `dfef522fadc8271eee621edd78c0b49d2f8872d0976b1dfe5d8cc33eb2e537db`.
- [Vassu Pearl](../site/factions/charnel_night/vassu_pearl.png) — Vassu Pearl bears a village behind a doorway of wet black teeth and moonlit pearls. His other hand holds a mason’s trowel. SHA-256 `16192010ab8b10ab56994e38071040df8f5eb375395cdf77e7576ac4bddbe839`.
- [Elske Fray](../site/factions/the_afterward/elske_fray.png) — Elske Fray cups her ear in the wet washhouse. A second hand presses out of a fan of pink pleats behind her. SHA-256 `641c9e8d897210d65a8544d516394ad22837285bea1452a6c81a274ef37975f2`.
- [Davy Ettle](../site/factions/root_choir/davy_ettle.png) — Davy raises a finger to his split lip and offers a bitten pear with rows of teeth in its golden flesh. SHA-256 `6b6fbcde0281f24451469cc63b8ebf07d94b9beae7c8e9449edf6e4f5c9d5f3e`.
- [Horace Gild](../site/factions/mile_widows/horace_gild.png) — Horace Gild holds a bowl of broth in his black riding coat, turning from his silver eagle cane to watch a woman in the rain. SHA-256 `07e1134366eab89fb474116ed63c22b061320190160856e1129fbb4f1421f73d`.

## The waterline

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six witnesses on the coast and in the wastes. The Blender models and their motion are authored separately.

- [Ida Swanne](../site/factions/drowned_pilots/ida_swanne.png) — Ida holds out empty hands in lace gloves while a gull balances on her wrist. Her traveling case hangs at her hip. SHA-256 `0940a701dc4d7be4955e2c239dee8ba85588aef46fed07755a95e92f7ced1163`.
- [Sivert Coil](../site/factions/rime_watch/sivert_coil.png) — Sivert Coil bares a chipped tooth under a red wool cap, with a blue ice lamp and splintered oar held against his oversized ochre oilskins. SHA-256 `b901d2eea208cc45c63f88dab8644fe5b956acf00c3bd852740678061dbf63fa`.
- [Kilda Merren](../site/factions/white_wells/kilda_merren.png) — Kilda peers over her mother’s round spectacles, chalk in hand, between the falling water marks and her cedar rod. SHA-256 `a8d4dedaa0a3fe606fe65894dde20dd161a29f32989de39067fe12d7fcb9812a`.
- [Tammie Bolt](../site/factions/tide_mothers/tammie_bolt.png) — Tammie Bolt of the Mothers of the Ebb wears fine gold rings and carries an ember iron as wet shadows creep across the white sheets. SHA-256 `70867e0c04225360f0c1f739d69e72337005a1c175eccb5207ce0697c2dad6ad`.
- [Innis Dove](../site/factions/brine_caravan/innis_dove.png) — Innis bows under a broken wagon wheel, one hand gripping a turquoise bottle and the other a crook strung with gourds. SHA-256 `45f3c0d52969a40a21cd41bb04c02d54ae6823685e6429326d86b5b5cf804d5c`.
- [Ulan Wroth](../site/factions/glass_witnesses/ulan_wroth.png) — Ulan Wroth lifts a cracked mirror between long gray fingers. A bell hangs in the glass above his rolled leather apron and salt-dusted shoulder. SHA-256 `c176bb9b3f77cf717cf0d2c444985e8c153ae701077823d1d23a175c77004d16`.

## The keeping of small accounts

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of letters and measures. The Blender models and their motion are authored separately.

- [Cissy Creel](../site/factions/fen_post/cissy_creel.png) — Cissy grins between two lit rushes. A face rises from each flame and quarrels with its twin above her straw hood. SHA-256 `461fd3852af40159867988acdc21305256ff1c396f51bf0ee60761534b051721`.
- [Ewan Prell](../site/factions/penny_mourners/ewan_prell.png) — Ewan Prell raises a bent penny in white gloves. A black tear crosses his cheek above a linen ruff, and his other hand steadies a seven-wire counting frame. SHA-256 `05083e00618b9703b3780be9331b1368ffaf31178131e2d39bff356493091104`.
- [Wilma Gale](../site/factions/bitter_guard/wilma_gale.png) — Wilma Gale raises a spotless ladle above bloodshot eyes while keeping the captain’s covered meal steady on her palm. SHA-256 `0082f9be31585b450b96b7a4c0e457cb82323412c135f8e712e88660ca9c3f74`.
- [Githa Sway](../site/factions/ash_porters/githa_sway.png) — Githa Sway, the red-nosed cane lender, carries seven carved walking sticks on her back and cups a green cutting in a cracked pot. SHA-256 `3293feefcd139f38cb3c763eeb9d7308c3599134b36ec123bb437d2deadc4486`.
- [Tella Pave](../site/factions/lock_brethren/tella_pave.png) — Wearing a yellow rain cloak and glass bangles, Tella smiles through the gap in her teeth and lifts a brass water clock. SHA-256 `8b9a25d44d6209272059bb76a43ef0fba30c5b48235f6a1240382fb3e933757d`.
- [Taro Glen](../site/factions/pale_assize/taro_glen.png) — Taro Glen holds a tiny white mouse on his palm beside a gold assay weight. Two more mice peer from his many-pocketed coat. SHA-256 `4a198bce4c583d959b6628010bf3ecee9e25ee2d8bdf6e4d6ccc027a4221a6f1`.

## The violet line

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the Black Signal and the Rivet Hospice. The Blender models and their motion are authored separately.

- [Asta Splice](../site/factions/black_signal/asta_splice.png) — Asta stands on the salt with a black bouquet and a cyan crescent. A veil of charged filaments pours through her shoulders. SHA-256 `0376e07cb1ef7fa42f96acf4172abaff3d13056539c9f9a008abb50cfb37246b`.
- [Yevra Glass](../site/factions/black_signal/yevra_glass.png) — A silver fracture crosses Yevra Glass’s eyes as she raises her pink-bangled wrist. Cyan and fuchsia ribbons wind around a serrated crescent and skirts of violet glass. SHA-256 `544dfe45dd430ad8a90787d2d3add1883495d58fd28529f1d36cec39680da06d`.
- [Odinel Vossik](../site/factions/black_signal/odinel_vossik.png) — Odinel holds up his palm as a single pink hand circles the unnumbered black dial in his chest. A crystal hangs from his other fist. SHA-256 `583e8d2ea141e20e9607258bc7dcbc27a1f748a0d1829dce6da9e994ced63727`.
- [Adra Pinch](../site/factions/brass_ward/adra_pinch.png) — Adra Pinch holds a dripping brush in one brass claw. A pressure gauge in the other points to a violet line beyond the final mark. SHA-256 `ef405511184dc79997ab87d9a6d01bdbde4c5fdf916e80d8c1d30e01aca25ef7`.
- [Yorn Brisk](../site/factions/brass_ward/yorn_brisk.png) — Amber goggles catch firelight as Yorn presses letters to his chest and balances hot coals in a scoop replacing his left palm. SHA-256 `779f24424beb8ba34172be489f31fa58ae05dadac3098d4a4c6e86697971a741`.
- [Pella Lusk](../site/factions/brass_ward/pella_lusk.png) — Pella Lusk rests pale nails tipped with soot over six signets pressed in ash. A piston arm grips the sieve under mismatched glowing goggles. SHA-256 `da1ad21b5a590c24a931313212f5aaec4bd74f6e14ae707d9c80984d02054a94`.

## The road back

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six assessors and shepherds along the road. The Blender models and their motion are authored separately.

- [Numa Stile](../site/factions/chain_divers/numa_stile.png) — Numa wears a red glass lens and a heavy brass diving helmet on her back. Four baggage tags hang opposite the plumb line. SHA-256 `b2c6527a593404bf604046953e50200505a19448e4ea1a5fee9a28c6840a620a`.
- [Tolla Rusk](../site/factions/cinder_vigil/tolla_rusk.png) — Soot rings mark Tolla Rusk’s brow. The veiled grave shepherd carries a horn crook, a bundle of fresh parsley and a scorched green coat. SHA-256 `d54c3536fd116cf617b8d9fb65645efb3047744fa233d826db58fe59dca1eeea`.
- [Janna Gooden](../site/factions/noon_exiles/janna_gooden.png) — A shadow under the rush hat of Janna Gooden holds five bright red fingertips toward the sun. Her sign points away from the closed gate. SHA-256 `f58ea076290f66c51e767d117da2e4a19e83d57c6664c88875a9af91d3e239af`.
- [Lewin Spall](../site/factions/ember_ledger/lewin_spall.png) — Lewin Spall, a wiry miller with long teeth and a drooping violet cap, hugs a tally wheel. A loaf hangs from his belt. SHA-256 `48590f4d459ca947359a63bcb4b95aa95423dd1fc14a9db13790147f031abdf8`.
- [Merrick Gull](../site/factions/bell_wardens/merrick_gull.png) — A crowned rook feeder whistles over his pointed chin and flying yellow scarf as the black bird eats from his glove. SHA-256 `3e29a44cdf3ed2c6d3a93802a550c03ac368b59f39e9bceb026325b2cf1071aa`.
- [Osa Kemp](../site/factions/reed_sisters/osa_kemp.png) — Osa Kemp raises a leech bearing a drowned tooth above the scalloped scars on her wrist. Two glass jars hang at her side. SHA-256 `7469c19d33defc418170ad5023abfc1bc686f0a707704a1edd223bf5096bf72c`.

## The garden beyond the seal

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six witnesses from the foundry to the marsh. The Blender models and their motion are authored separately.

- [Alma Grieve](../site/factions/cinder_compact/alma_grieve.png) — Alma carries a jeweler’s hammer beside the brass door of a house lost inside the foundry. The little room is still lit. SHA-256 `7ae29174e80bcdd50eadbb36803e1abb5297ab33fb0b86abf5bf53c05f0fd415`.
- [Mateo Spelt](../site/factions/exact_word/mateo_spelt.png) — Mateo Spelt wears a green-tipped white beard and a mason’s apron full of chisels. The stone toad in his arm lets water spill toward the lost garden. SHA-256 `fe97e159172d48d82feab34fc891fcdab28f9e8526405830be24b9e615a0977b`.
- [Rowan Glass](../site/factions/unwritten_roads/rowan_glass.png) — Rowan holds a brass compass and a forked hazel stick in the dim northern light of the March. A long map case hangs beside his plum coat. SHA-256 `dfcbd404f1b07f2af92321eb989a86559d45d9127c57a7f3154e215a6a0a95b4`.
- [Ansel Pry](../site/factions/grave_tithe/ansel_pry.png) — Ansel Pry wears a string of dice. In the mist beyond the grave cart, a mismatched pair of shoes carries rolled-up letters. SHA-256 `f9276c40bf5ae6971ce1ad0b8c5e417bdee182d56b972bfa9fbe9549cc3ad50f`.
- [Lysanne Chip](../site/factions/lucent_synod/lysanne_chip.png) — Lysanne carries an abacus and the dying little sun in a brass cage. Black tally marks cover her high forehead. SHA-256 `10cfde3d04d2a246ae97f7029068eee50c54e0f047e3be75cd2837fe2bf71c98`.
- [Harra Twelve](../site/factions/charnel_night/harra_twelve.png) — Harra Twelve holds a casket of ivory hands beneath her folded wings. A moth rests on her staff while fingers curl beneath her jaw. SHA-256 `7fda3b9d35bef3c4d4c451e25267be850e2563a59c89f15c3de79d210ad4be7c`.

## One shoe from every pair

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for the Ninth Hour and the Order of the Last Bed. The Blender models and their motion are authored separately.

- [Verret the Slim](../site/factions/ninth_hour/verret_the_slim.png) — Verret stoops under a ruined tower full of glowing eyes. His horns pierce a white cap and his stone screams. SHA-256 `d60b3cbbee39675b62863ebb4f13c29a65ebaebdcd48a5387e422e17bbe25329`.
- [Malda Knock](../site/factions/ninth_hour/malda_knock.png) — Nine candles burn on Malda Knock’s inverted halo. Black roses grow from the bridal usher’s mouth, and a stone swings in the broken arch of her staff. SHA-256 `dd2c57d06083722fa20c6ea27529067a5629c7f563c983a5486750b20e8470ca`.
- [Cantor Spite](../site/factions/ninth_hour/cantor_spite.png) — Copper wire binds the three chins of Cantor Spite. A bone baton and a burning hourglass flank his gold wedding rings. SHA-256 `93c4688ba8ecf7df5b6001eee529d0b837365dc53e2abf306974aa7a553db019`.
- [Lys Buckle](../site/factions/order_of_the_last_bed/lys_buckle.png) — Copper pins circle the white bun of Lys Buckle, who carries an empty robe and a red-ribboned white slipper with a letter inside. SHA-256 `c20c8276e120581fa6846d724c751205315fe5e1f680c1becd721b6a568d6e2c`.
- [Cale Pinner](../site/factions/order_of_the_last_bed/cale_pinner.png) — Smiling under a white linen cap, Cale shows the little gold ward map he has cut in the sole of a shoe. SHA-256 `0bb61088bcdbe1e1c1de729d340a68bb74ae89fe51da658a9b86f827db4443df`.
- [Enid Cosh](../site/factions/order_of_the_last_bed/enid_cosh.png) — Enid Cosh holds a linen parcel marked with a crimson hand print. Purple knuckles draw the red thread from her spool beneath a halo of pearls. SHA-256 `554d9db878c7663c8a04e7dd65428819be6a1cf3a794bda775f49b9a2dd9080e`.

## The third hand

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six members of the Court of Hide and Horn. The Blender models and their motion are authored separately.

- [Nim Tremain](../site/factions/pelt_court/nim_tremain.png) — Nim carries two matching name boards and a red bell buoy. Two tall ships sail by moonlight behind the puffin. SHA-256 `777bf307eb71ba57f4558bc2f063cff3332be81dbca43b9b127c4e83c542f667`.
- [Ruth Sandlace](../site/factions/pelt_court/ruth_sandlace.png) — Ruth Sandlace, an upright golden-faced sea otter, wears a sailor’s cap in a braided kelp sling and a tiny pink shell in her chin hair beside a wreck. SHA-256 `2e765d6ff026a206c2d90fff005552c51fa408999c4a279a95727d4e442794a6`.
- [Cormac Muirfin](../site/factions/pelt_court/cormac_muirfin.png) — Cormac Muirfin turns a gold wedding band in the dawn light. More bands hang from the netted coat of the cormorant diver. SHA-256 `cb1b02b2887c13f3bcfe3b06f1f48fa6aeb8d7cab372a2f8460335fbdbcb4735`.
- [Dessa Cawl](../site/factions/pelt_court/dessa_cawl.png) — Dessa Cawl, a furious herring gull in a tarred hat, carries two red marriage books. A sea-green hand writes in the first. SHA-256 `c5aa76bf19e3f47a86c649cd94fc879213d2f2b1812be5464e3289a58ba88949`.
- [Balin Fluke](../site/factions/pelt_court/balin_fluke.png) — Balin studies his wedding ring above a locked toll box, one long tusk resting against his sea-green scarf. SHA-256 `8699ac2143d1a4cc21ef10af96cb2ff33c47d5572aa7e2875d7cfd95ab90301c`.
- [Elsin Cresset](../site/factions/pelt_court/elsin_cresset.png) — A scarred ivory bear in a midnight sealskin mantle carries the coals of twelve lost homes under a triple-tined hearth rake. SHA-256 `53dfb144d48fa1bb788c40444305397cfc4420db49c458f70036516c66da9ade`.

## The number in the spoon

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers on the road from Hearthmere to the wells. The Blender models and their motion are authored separately.

- [Burt Flet](../site/factions/the_afterward/burt_flet.png) — Burt holds two china bowls and a lion knocker. A row of knuckles shadows his eyes above a drooping moustache. SHA-256 `74ce0ff1ddcbda3691e0c49e288ed2e74ead52d869b8476689eecc90ecb95c3e`.
- [Hester Morrel](../site/factions/root_choir/hester_morrel.png) — Hester Morrel, crowned with apple roots, displays a scored apple beside a tiny silver saw. Black juice runs down her wrist beneath coal-dark lips. SHA-256 `890089b3d566c2d7600da7e4a1544ee298dc31a5beb4ed6bcae95529bf297efe`.
- [Emmie Hobnail](../site/factions/mile_widows/emmie_hobnail.png) — Emmie lifts the silver spoon beneath a cloudy moon. Straw ties back her plum sleeves, and a ring of forks dangles below one fist. SHA-256 `3f70877f0bfef76fe9b3dba52c866b762a3adddf90f04249a46da9b8c8a5e1e2`.
- [Trema Vail](../site/factions/drowned_pilots/trema_vail.png) — Trema Vail looks out from under her ochre hood. A tiny ship shines blue in her lantern as her bare foot tests the mud. SHA-256 `773f8597efc0616008c83d0a42a67a38cfff87b46205f91ea754917116999ba5`.
- [Jackel Vint](../site/factions/rime_watch/jackel_vint.png) — The magistrate in tall cork pattens raises three golden hulls on his palm, one white sail above them. SHA-256 `03b9eef5aa9fcacb28853b09b7569637d42b7825f75a574541cba116bf2ff2d5`.
- [Junie Hasp](../site/factions/white_wells/junie_hasp.png) — Junie in black trellis gloves carries six fresh fig cuttings and a white grafting staff beneath a broken aqueduct. SHA-256 `a2bd1da0b72990fec9ed922e5ff9301e6b2c5d676e2dad2aa1e110c27463e134`.

## The ninth wagon

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six passengers between the coast and Salt Watch. The Blender models and their motion are authored separately.

- [Skalt Bolt](../site/factions/tide_mothers/skalt_bolt.png) — A sealskin shelters Skalt and a tower of bunks. Two birth cords trail from the shell at his chest. SHA-256 `974236aa373640eedcb50e1c59c8f0e368bf45a41fc1c12791eaeea9c9b7ed22`.
- [Coryn Flint](../site/factions/brine_caravan/coryn_flint.png) — Coryn Flint pours a copper ewer into a cracked blue cup beneath her dripping blanket. A path of other cups recedes across the salt flats. SHA-256 `08d87a9dbb375bc1e9dc80c6599fdbef532be15e112141ade340d00d080ac9bf`.
- [Gailen Fitz](../site/factions/glass_witnesses/gailen_fitz.png) — Gailen raises a shackled hand against the light from the east pane. A square of bare glass rests over his striped tunic. SHA-256 `6d2b5c5bac706b64d17787d9346cec037b919ddf117b220d76a45b967fa71834`.
- [Ross Farthing](../site/factions/fen_post/ross_farthing.png) — A bald seller in a yellow ruff carries a long glass siphon and a flask with a cottage reflected in its glowing oil. SHA-256 `029027fe4c74e43dd19604245a6b6ff6c14ae514647cffdee70155014a54d296`.
- [Marn Bodkin](../site/factions/penny_mourners/marn_bodkin.png) — A man in a neat plum coat argues through blue lips with a penny raised and a stool under his arm. SHA-256 `36a22d3af7579c38eccf9e29611406075047c1f53c59dbc728c90a4ae32bf1cf`.
- [Ilva Garth](../site/factions/bitter_guard/ilva_garth.png) — Ilva watches the salt caravan with a hooked pole in one hand and a bronze wheel with one blood-red spoke in the other. SHA-256 `c09e2c4f9f532a0a9b3f05d2ef4e97dc8ed5ee5a4084b80a4f05527d67a13e3f`.

## Breakfast at low tide

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of the crossings. The Blender models and their motion are authored separately.

- [Ferris Noon](../site/factions/ash_porters/ferris_noon.png) — Ferris brings a string of painted cards through the Ember Gate. A marigold survives in his iron tongs. SHA-256 `5a0102ce1a5d8dedebd12997ac8be114cfe9373c1365f2b1bffaaee6cae9dcf7`.
- [Derrick Bale](../site/factions/lock_brethren/derrick_bale.png) — Derrick Bale grips a tarnished gate latch beneath his swollen checkered sleeve. A tiny oarless boat swings from his other hand under the sluice arch. SHA-256 `b92c13d1e3775771827ac9e7cdb8d2c87b0f26cf0fce858dff908a03c42efe51`.
- [Odo Thresher](../site/factions/pale_assize/odo_thresher.png) — A brown mouse perches on Odo’s velvet shoulder as he raises a cinnamon-dusted sugar scoop above his judicial teapot. SHA-256 `696c7f9ed21c659c7eb6879729a333d2dc134d54c711bae0ca1780681c0dec9f`.
- [Tris Cleary](../site/factions/chain_divers/tris_cleary.png) — Ghosts steam from a copper kettle in the hand of a ferryman in a diving helmet with frost on his black whiskers. SHA-256 `c46ce2b25a9c97b5a809086b54ddc63a0a84926c443b38cb8fb3c311b186e07a`.
- [Keir Tingle](../site/factions/cinder_vigil/keir_tingle.png) — Keir whispers into a trumpet, a moon quilt over one arm and gold clasps running down his wool coat. SHA-256 `1363aac53061fe730f6630d9fcd365f03b57534514cb82ba7ff49d693bb6fe7a`.
- [Bree Aspen](../site/factions/noon_exiles/bree_aspen.png) — Black lace replaces both cheeks of Bree Aspen under a starry parasol. She shelters a missing traveller’s neatly folded shirt. SHA-256 `23595f41042893c0ee2adc772cc8d84e212eff2fa10bbb49d124b214df74f700`.

## Beds for the road

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six keepers of beds and bells. The Blender models and their motion are authored separately.

- [Aster Coldbed](../site/factions/mile_widows/aster_coldbed.png) — Lavender dust covers the matron’s hands. Small porcelain houses hang among the long keys of the halfway dormitory. SHA-256 `56f02102fc3bcb7d0eae8314d2fdcdad3e89c5f5e44959fcf1159b7723297d13`.
- [Brammel Bow](../site/factions/cinder_vigil/brammel_bow.png) — Brammel Bow raises a cluster of brass tags above the falling ash. Three faces sleep in the folds of the embroidered blanket under his arm. SHA-256 `695317dd9c74e305348695bdc51697c2cfc459ddc1093c0d9afc17622ce433b8`.
- [Corin Wyre](../site/factions/noon_exiles/corin_wyre.png) — Corin raises one finger in the shadow of the broken dial. His white wool coat frames a black wedge beneath his chin. SHA-256 `81f7adf6d3765c5203df601be1bfa833fc74cfd6c0542c860f963e1272924e8b`.
- [Porla Jenk](../site/factions/root_choir/porla_jenk.png) — White clay on her nose, Porla tilts an ear to one of two bowls connected by blue whispers beneath a canopy of roots. SHA-256 `9612eac29c55fdbcb8c1bb625b1471cb80422e736d035cfea000083f2a98d94e`.
- [Yvette Knot](../site/factions/mile_widows/yvette_knot.png) — A stooped widow holds the gold ties of a rolled blanket, five silver needle eyes above her grey bun. SHA-256 `8653b029029748581f0644192b8112ed4e23446020bd429371de0c794612bb20`.
- [Paul Dornay](../site/factions/drowned_pilots/paul_dornay.png) — The bronze-bearded pilot lifts his barnacled oak clapper above a green bell as the tide reaches a drowned city. SHA-256 `f6e12752c2ec753002a810f08b86b44b0f19150699dd0c80e1258400a9d76e8d`.

## The missing rungs

Original 1,024 × 1,536 portraits generated with OpenAI image generation from the character briefs for six witnesses from the coast, salt and fen. The Blender models and their motion are authored separately.

- [Unna Rend](../site/factions/rime_watch/unna_rend.png) — Unna raises the one red lamp on the winter shelf. She carries a rope ladder above her bundle of broken rungs. SHA-256 `fa8958ce61be3be7e09ddb9423677ec25e8de1c88e92d5b41dbc364ab2e15faa`.
- [Merek Tin](../site/factions/white_wells/merek_tin.png) — Merek Tin balances a double-bottomed ration cup on one palm and a burnishing hammer in the other hand. Stones spill from a belt pouch beneath his pleated sleeves. SHA-256 `c8f62759dc6dcff9bf6262bea6c386b5fedbd30d31b6970513c1801fa708460d`.
- [Elspie Mull](../site/factions/tide_mothers/elspie_mull.png) — Blue dots encircle Elspie’s pursed lips as she cradles a pink conch. A single bubble hovers above her palm. SHA-256 `c28852707499d422e4c5c8e85b2df235026d5af524897524c514fdd2216a7cd5`.
- [Dovet Clove](../site/factions/brine_caravan/dovet_clove.png) — A merchant in a salt-crusted mantle presents a fan of smoked lenses below the twin burns under his blue eyes. SHA-256 `edb165e5d0f3a44eebd9d9b8ccef500c8bfdb3fc2028151bf48a0cb7a2e46d8f`.
- [Suvi Brant](../site/factions/glass_witnesses/suvi_brant.png) — Four eyes look out of the custodian’s mirror beneath a silver chain veil. She holds four wedding rings on a velvet cushion. SHA-256 `cc9a4c97a840efa20a6191a53b79abf028f79102ef720d16386601264c7da427`.
- [Bran Lowrush](../site/factions/fen_post/bran_lowrush.png) — A rushlight above Bran’s brow catches the salt rain as he carries a lone paper scrap and a staff crowned with reeds. SHA-256 `95fdb5cafc1c52ecfbf5b4bdc8a8b16848fc078787aa564ea1d72c56109bbef4`.
