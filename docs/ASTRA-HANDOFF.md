# Cloud handoff for The Hollow March

## Current production queue

Check [the Yard](https://gostrogis.github.io/HOLLOW-MARCH/fight/) and [the public gallery](https://gostrogis.github.io/HOLLOW-MARCH/) against the coverage audit below. The original March assignment of 100 unaffiliated people, 100 generic enemies and 20 mutants is playable. Its studio workspaces and checkpoints below record earlier deliveries. New work covers the wider cast and faction registers.

The Rivet Hospice in Cinderward and the Black Signal in the Mirror-Salt Waste each have 54 members. Follow Dravik Soot and Nyx Vey through the seventh hand and the salt pane. Keep the colour language consistent. Cyan carries sensation from the Hospice and fuchsia transmits orders back.

Use [the Blender production notes](../tools/gallery/march-sculpt/README.md) for review. Compare each sculpt with its portrait and inspect all four views. Verify the exported animation, equipment and live encounter before counting the actor as playable. Keep main and the production archive in sync.

## GitHub workspaces

| Workspace | Responsibility |
| --- | --- |
| [Factionless studio](https://github.com/GOSTROGIS/HOLLOW-MARCH-PEOPLE) | 100 unaffiliated individuals, portraits, editable game models and costume studies |
| [Enemy studio](https://github.com/GOSTROGIS/HOLLOW-MARCH-ENEMIES) | 100 enemy types, distinct anatomy and rigs; Cinder Snout is a worked submission |
| [Afterward studio](https://github.com/GOSTROGIS/HOLLOW-MARCH-MUTANTS) | 20 named plague mutants, custom anatomy, Mavis's reconstruction and Bodil Knell's worked submission |
| [HOLLOW-MARCH main](https://github.com/GOSTROGIS/HOLLOW-MARCH) | Canon, playable game, gallery review ledger and preview build |
| [Public site](https://gostrogis.github.io/HOLLOW-MARCH/) | Every push to main builds and deploys the site through GitHub Actions. Keep the existing world, Yard, peoples and forms routes. |
| [Production archive](https://github.com/GOSTROGIS/HOLLOW-MARCH/tree/019342f50121f48b47579ab2a8773a0ef85976b6/actor-production/work/march-handoff) | 220 portable per-actor packages, historical production scripts, artwork and intermediate sculpts |

## Checkpoint

At gallery commit `1e00181c`, Pages contained 436 paired profiles. Within the new March roster, 10 factionless people, 10 enemies and all 20 mutants had public profiles. Cinder Snout and Bodil Knell had individually reviewed replacement sculpts. The other 38 public March models carried the initial-blockout label. A further 180 actors had studio packages awaiting public release. Every one of the 220 candidates had an individual painting, four rendered angles, a skinned GLB, and a hash-matched runtime pose test. Visual approval remains an individual decision documented in [the review ledger](../site/march-roster/model-reviews.json).

For a missing feature, inspect the actual meshes first. Prior review found that Hearth Draft lost its fire grate, Cairn Rack lost the branching antlers visible in its painting, and Tallow Flutter's wings fused in profile. For the plague mutants, check for a separate `afterward-studio/<id>/model.glb` in the restored package before reworking the earlier candidate. For newly published profiles update the art roster counts. The public Yard runs under `/HOLLOW-MARCH/fight/`.

## December 12 courtyard checkpoint

The [review ledger](../site/march-roster/model-reviews.json) and [SHA-keyed clip index](../site/fight/march-clips.json) track separate stages. Two hundred and twenty March actors have both records and individual Sill Yard attacks. One hundred are factionless, one hundred are generic enemies and twenty belong to the Washhouse Kin. Another 668 catalog actors have their own [action reviews](../site/model-catalog/action-reviews.json) and courtyard clips. The original Knucklelatch and Vesper encounters remain bundled. See [Blender scripts and motion studies](../tools/gallery/march-sculpt/README.md) and the [courtyard release steps](SILL-YARD.md) for subsequent promotions. Refresh the clip index and check the attack against its warning whenever the GLB changes.

The original 41 March studies have reviewed Blender replacements. All 180 people and creatures of the Graven March, Dunmire, Cinderward, Hollow Abbey, Salt Waste Frontier, Veil Coast Frontier, Gloamharbor, Hearthmere Underways and the Graven Road now have six actions and courtyard fights. All 220 March entries have individual Blender and Yard reviews. Compare side views and animation on the rest of the catalog too. Cinder Snout and Hearth Draft now use their rear paintings through a second UV pass. Cinder’s flank remains softer than its face.

[Combat skills and armour](YARD-STATS.md) cover melee, ranged and magic, with shared humanoid growth up to 999 and narrower beast skills. Use Q for Crush, E for Dart, R for Sigil and hold F to guard. Guard just before impact for a free counter. The [combat motion guide](YARD-EXPEDITIONS.md) covers the Blender gestures, linked grips and creature poses. Every faction register now opens with a leader whose account links to the other witnesses.

Choose **Play as** for any courtyard fighter. Open **Stats · Growth** and switch to **Practice** for free ranks. [Growth and anatomy](YARD-STATS.md) govern combat attributes. The [wardrobe](WARDEN-GEAR.md) fits Bell Warden, Alma Tern, Joss Ell, Perrin Lark, Kell Oren, Mavis Latch and Halric Penn. Other humanoids can equip [travelling regalia](TRAVELLING-GEAR.md). After indexing a new or revised model, run `node tools/gallery/fit-road-gear.mjs ../HOLLOW-MARCH-production/actor-production` to refresh its attachment points. Check the fit against the actual rig. [Regional coats](BEAST-VARIANTS.md) change in the viewer and in combat. The character profile opens the base encounter. The model dialog carries a selected region and tier into the yard. Keep separate materials for eyes and other details that should retain their original color.

## The stolen discharge roll

The [faction registers](../packages/content/src/faction-registers.json) add 1,620 written characters to the 162 members in the existing cast. Each of the 33 factions has 54 members. Each of the 22 Yard locations has a local faction. Keep the 100 factionless people independent. Former names in the registers connect older quest dialogue, art briefs and place names to current allegiances. Keep the IDs used by saves.

The Saints and the Pit each have 20 principals, 34 attendants and 20 separate beasts. Follow each demon’s `saintId` and the corresponding Saint’s keeper relationship to find the two opposing beasts. The Court of Hide and Horn has 54 upright beastfolk. Their anatomy should guide the faces, equipment and gait. Give them the same growth potential as other humanoids.

The registers record stories and appearance directions. The [concept ledger](../tools/gallery/register-art.mjs) lists 242 new members and 20 infernal beasts with paintings. Of those, 262 have four reviewed Blender views, six animations and playable Yard encounters. Each illustrated register entry links to the original painting. Add its fight and model links only after the reviewed export is indexed.

All 33 faction leaders can be played or challenged from their faction’s register. The [leadership check](../tools/gallery/test-leadership.mjs) verifies both links and starts a mirror duel for each leader, including Vesper Cant’s bundled encounter.

## Reconcile the whole roster

From the HOLLOW-MARCH root, run `node tools/assets/audit-yard.mjs` for totals or `node tools/assets/audit-yard.mjs --csv > yard-coverage.csv` for the actor queue. Count the three bundled fighters once. An indexed fighter must match the catalog digest and have six clip lengths and a Yard entry. A catalog record alone says nothing about animation quality.

The Yard now has 888 of 2,266 actors playable. That includes 585 humanoids with three disciplines and 303 creatures with one or two. All 888 illustrated actors are playable, including all 262 named cast members. Reviewers cleared all 344 original P0 and P1 findings (170 P0 and 174 P1) and all 39 P2 findings. The remaining 1,378 actors need portraits and sculpts. Use the register art briefs to plan those models and inspect every candidate before promotion.

Set `PRODUCTION` to the directory containing `work/actor-drafts` to inspect available off-roster GLBs. The audit checks size and SHA before reading actions. A sparse checkout can report zero verified drafts, which leaves their animation status unknown. To verify armour bindings separately, run `node tools/gallery/check-armour.mjs ../HOLLOW-MARCH-production/actor-production` with the production rigs present.
