# Cloud handoff for The Hollow March

## Prompt for Astra 6.3

Continue The Hollow March's Blender model production and GitHub Pages gallery entirely from GitHub. Start with [the live gallery](https://gostrogis.github.io/GAME/), [the Sill Yard](https://gostrogis.github.io/GAME/fight/?opponent=vesper-cant), and the three studio repositories below. Clone with Git LFS, run each studio's `python3 studio.py verify`, then restore one actor and open its editable Blender scene using the README. All source art, rigged candidates and review evidence needed for this workflow are downloadable. Use the cloud environment's own GitHub credentials for writes.

Prioritize Alma Tern, Joss Ell and Mavis Latch. Compare each candidate with its painted design, the earlier polished sculpts, and the best available custom stage. Correct the silhouette from the side and behind, facial structure and hair, fingers gripping props, and clothing deformation. Pose the actual exported GLB in the game loader. Publish each actor when its four rendered views and joint test pass and you have inspected its appearance. Continue through all 100 factionless people, 100 generic enemies, and 20 Afterward mutants. Give each beast a distinct anatomy within its family. Preserve all 20 saints, their 20 beasts, and both selectable Sill Yard opponents, including Vesper's animated wing tell and dodgeable attack.

Commit as you go. Use each studio's `studio.py submit` and `promote.py` to pass approved submissions into GAME's `actor-production` branch and prepare a pull request against GAME main. Synchronize with other contributors before updating shared manifests. Run the gallery and project checks, watch the Pages deployment, and open each published profile, art sheet and model at its public URL. Report commit IDs, tested behavior and remaining visual issues after each batch.

## GitHub workspaces

| Workspace | Responsibility |
| --- | --- |
| [Factionless studio](https://github.com/GOSTROGIS/GAME-factionless-studio) | 100 unaffiliated individuals, portraits, editable game models and costume studies |
| [Enemy studio](https://github.com/GOSTROGIS/GAME-enemy-studio) | 100 enemy types, distinct anatomy and rigs; Cinder Snout is a worked submission |
| [Afterward studio](https://github.com/GOSTROGIS/GAME-afterward-studio) | 20 named plague mutants, custom anatomy, Mavis's reconstruction and Bodil Knell's worked submission |
| [GAME main](https://github.com/GOSTROGIS/GAME) | Canon, playable game, gallery review ledger, Pages build and deployment |
| [Production archive](https://github.com/GOSTROGIS/GAME/tree/019342f50121f48b47579ab2a8773a0ef85976b6/actor-production/work/march-handoff) | 220 portable per-actor packages, historical production scripts, artwork and intermediate sculpts |

## Checkpoint

At gallery commit `1e00181c`, Pages contained 436 paired profiles. Within the new March roster, 10 factionless people, 10 enemies and all 20 mutants had public profiles. Cinder Snout and Bodil Knell had individually reviewed replacement sculpts. The other 38 public March models carried the initial-blockout label. A further 180 actors had studio packages awaiting public release. Every one of the 220 candidates had an individual painting, four rendered angles, a skinned GLB, and a hash-matched runtime pose test. Visual approval remains an individual decision documented in [the review ledger](../site/march-roster/model-reviews.json).

For a missing feature, inspect the actual meshes first. Prior review found that Hearth Draft lost its fire grate, Cairn Rack lost the branching antlers visible in its painting, and Tallow Flutter's wings fused in profile. For the plague mutants, check for a separate `afterward-studio/<id>/model.glb` in the restored package before reworking the earlier candidate. For newly published profiles update the art roster counts. GAME's Pages workflow uses `/GAME/` and its playable build has a separate entry point.

## December 12 courtyard checkpoint

The [review ledger](../site/march-roster/model-reviews.json) and [SHA-keyed clip index](../site/fight/march-clips.json) track separate stages. One hundred and twenty-six March actors have both records and individual Sill Yard attacks. Fifty-three are factionless, fifty-three are generic enemies and twenty belong to the Afterward. Twelve more catalog actors have their own [action reviews](../site/model-catalog/action-reviews.json) and courtyard clips. The original Knucklelatch and Vesper encounters remain bundled. See [Blender scripts and motion studies](../tools/gallery/march-sculpt/README.md) and the [courtyard release steps](SILL-YARD.md) for subsequent promotions. Refresh the clip index and check the attack against its warning whenever the GLB changes.

The original 41 March studies have reviewed Blender replacements. All 80 people and creatures of the Graven March, Dunmire, Cinderward and Hollow Abbey now have six actions and courtyard fights. Six Salt Waste Frontier fighters have also arrived. Out of 220 March roster entries, 94 studio candidates remain, split evenly between factionless people and enemies. Compare side views and animation on the rest of the catalog too. Cinder Snout and Hearth Draft now use their rear paintings through a second UV pass. Cinder’s flank remains softer than its face.

Choose **Play as** for any courtyard fighter. Open **Stats · Growth** and switch to **Practice** for free ranks. [Growth and anatomy](YARD-STATS.md) govern combat attributes. The [wardrobe](WARDEN-GEAR.md) fits Bell Warden, Alma Tern, Joss Ell, Perrin Lark, Kell Oren and Mavis Latch. Check new fittings against the actual recipient's rig. [Regional coats](BEAST-VARIANTS.md) change in the viewer and in combat. The character profile opens the base encounter. The model dialog carries a selected region and tier into the yard. Keep separate materials for eyes and other details that should retain their original color.
