# The Hollow March

[Enter the Sill Yard](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/) · [Browse the models](https://gostrogis.github.io/HOLLOW-MARCH-WEB/models/) · [Read the faction registers](https://gostrogis.github.io/HOLLOW-MARCH-WEB/factions/) · [Open the gallery](https://gostrogis.github.io/HOLLOW-MARCH-WEB/)

The Hollow March is an original dark fantasy action RPG. The **Sill Yard** on GitHub Pages is the playable combat roster. The separate **Hearthmere client** runs the shared-world prototype with a Colyseus server, WebGL2 renderer and a retained Canvas slice. The two builds have different controls, save stores and progression rules.

## Where each change belongs

| Repository | Responsibility |
| --- | --- |
| [HOLLOW-MARCH](https://github.com/GOSTROGIS/HOLLOW-MARCH) | Canon, game code, Blender recipes and review records on main. Approved models and pose evidence live on [actor-production](https://github.com/GOSTROGIS/HOLLOW-MARCH/tree/actor-production/actor-production). |
| [HOLLOW-MARCH-WEB](https://github.com/GOSTROGIS/HOLLOW-MARCH-WEB) | Published pages. Keep the existing homepage, map, peoples, model and Yard routes. [The forms](tools/gallery/forms/README.md) pairs each illustration with the reviewed model. |
| [HOLLOW-MARCH-PEOPLE](https://github.com/GOSTROGIS/HOLLOW-MARCH-PEOPLE) · [HOLLOW-MARCH-ENEMIES](https://github.com/GOSTROGIS/HOLLOW-MARCH-ENEMIES) · [HOLLOW-MARCH-MUTANTS](https://github.com/GOSTROGIS/HOLLOW-MARCH-MUTANTS) | Editable character studios. The source checkout includes the corresponding [people](people/README.md), [enemies](enemies/README.md) and [mutants](mutants/README.md) guides. |
| [HOLLOW-MARCH-OVERWORLD](https://github.com/GOSTROGIS/HOLLOW-MARCH-OVERWORLD) | Atlas and world map. Preserve the current map client when updating fighters. |
| [HOLLOW-MARCH-UTILITIES](https://github.com/GOSTROGIS/HOLLOW-MARCH-UTILITIES) | Regional networks and source licences, keyed by the atlas region slug. |

## Fight in the Yard

Pick a player and an opponent, or open [Tavi Spool versus Bram Kettle](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?player=tavi_spool&opponent=bram_kettle). Try a practice build before committing to a route. The field journal connects locations, their rulers and the evidence they give about one another. Choose **Next unbeaten leader** in the [field journal](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/journal/) to find a duel. Wins in Earned mode count separately for each fighter.

| Input | Action |
| --- | --- |
| WASD or arrows | Move |
| Space / Shift / F | Signature attack / dodge / guard |
| Q / E / R | Melee / ranged / magic |
| P | Pause or resume |

Humanoids share the same growth potential and can use all three disciplines. A creature's anatomy determines its available attacks. Equip gear on humanoids and select regional coats and tiers for creatures. Earned levels come from lifetime XP up to **999**. Practice overrides leave earned XP intact. A first victory over a guardian records progress for that floor. Keep route IDs and floor order stable when editing expeditions.

- [All 33 leader duels](docs/LEADER-DUELS.md) · [Dravik versus Nyx](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?player=dravik_soot&opponent=nyx_vey) · [The Borrowed Pulse](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?dungeon=borrowed-pulse) · [The Wax Chart](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?dungeon=wax-chart) · [The Missing Rest](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?dungeon=missing-rest)
- [Combat and encounters](docs/SILL-YARD.md) · [Progression](docs/YARD-STATS.md) · [Equipment](docs/WARDEN-GEAR.md) · [Coats](docs/BEAST-VARIANTS.md)
- [Fighter registry](site/fight/encounter.mjs) · [XP curve](site/fight/mastery.mjs) · [Dungeon routes](site/fight/expeditions.mjs) · [Leadership accounts](tools/gallery/leadership.mjs)

## Build and verify the gallery

Use Node 22, pnpm 11.19.0 and Git LFS. From the repository root, hydrate the same files as [Gallery Pages](.github/workflows/gallery-pages.yml). The gallery includes local gear and bundled actors alongside revision-pinned downloads from the production archive.

```sh
git lfs pull --include="assets/characters/**,assets/bestiary/**,site/fight/assets/**,site/infirmary/saints/**" --exclude=""
pnpm install --frozen-lockfile
node tools/assets/check-readmes.mjs
pnpm build:gallery
pnpm test:gallery
pnpm preview:gallery
```

Open [the local Yard](http://127.0.0.1:4174/HOLLOW-MARCH-WEB/fight/) or [the local gallery](http://127.0.0.1:4174/HOLLOW-MARCH-WEB/). The source workflow saves `dist/gallery` as a review artifact. Public Pages serves the root of [HOLLOW-MARCH-WEB main](https://github.com/GOSTROGIS/HOLLOW-MARCH-WEB/tree/main). Preserve its homepage, world, faction and Yard routes when publishing a gallery change. A gallery preview needs network access for remote actor downloads.

## Take an actor from the register to a fight

1. Run `node tools/assets/audit-yard.mjs` to see current counts. Add `--csv` to get each actor's status. Written members, illustrated profiles, reviewed models and selectable fighters are separate milestones.
2. Read the [production handoff](docs/ASTRA-HANDOFF.md) and [art ledger](assets/ART_ROSTER.md). Preserve IDs and lineage. In the [Blender workshop](tools/gallery/march-sculpt/README.md), inspect the face, profile, rear, gear and contact pose. Review idle, movement, attack, hit, victory and yield in the exported model.
3. Publish approved binaries to the [actor archive](docs/ACTOR-ARCHIVE.md). Bind each gallery record to the exact revision and SHA-256. Keep the Yard profile, animation receipts and equipment sockets in step with that binary. Update illustration counts with `node tools/gallery/sync-art.mjs` and check them with `node tools/gallery/sync-art.mjs --check`.
4. Rebuild and test the gallery. Follow [The forms publication guide](tools/gallery/forms/README.md) to pair each approved painting with its model on WEB. Verify a real duel on Pages after deployment. A rendered catalog entry alone does not establish that an actor can fight.

For documentation changes, run `node tools/assets/check-readmes.mjs` from the repository root. It checks local Markdown links against tracked paths, direct Node, Python and Blender commands against tracked scripts, workspace scripts against `package.json`, and linked fighters and dungeons against the game registries. The [Acceptance workflow](.github/workflows/acceptance.yml) runs the check on pull requests to main and all pushes to main, including documentation changes. The [Pages build](.github/workflows/gallery-pages.yml) repeats it before publishing.

### Coordinate parallel actor reviews

Give each artist a separate draft directory. Use one integrator for the shared manifests, combat profiles, catalog and release notes. Share the immutable actor ID, source art path and rig names early so equipment and creature coats can be fitted while the final views render.

On a four-core host running software WebGL, queue the [playback checks](tools/gallery/march-sculpt/check-playback.mjs) and [coat checks](tools/gallery/check-beast-variants.mjs) together. Start with two browser jobs total, with the earliest release first. Leave CPU time for the live fight. If its frames stall, reduce simultaneous Blender renders before rerunning the browser checks.

- **Joint checks** should move visible parts independently. A head that carries the entire model cannot prove local motion. On a floating relic, try its sliding carriage and one hinged arc.
- **Contact checks** should measure the exported pose against the damage frame, including floor clearance during defeat and the full weapon or casting reach. Verify every animation again after changing a rig.
- **Release checks** should use the same GLB hash for the playback receipts, final views and archive. Stage the new previews before running the README check. Record the deployed duel, starting and ending HP and any browser errors alongside the tested revision.

## Run the Hearthmere prototype


Install workspace dependencies with `pnpm install`. On Windows, use `start-game-3d.ps1` for the Vite/WebGL slice or `start-game.ps1` for the retained Canvas baseline.

To run Vite directly, use the following command.

```powershell
pnpm dev:client
```

Open `http://127.0.0.1:4173/?renderer=webgl`. Add `&network=1` to connect to a local authoritative server at port 2567. Opening `index.html` directly is not supported.

For server-backed development, copy `infra/.env.example` to an appropriate local environment file and run `pnpm dev:server`. PostgreSQL, Redis and the server are also described by `docker-compose.yml`; development defaults permit guest joins and in-memory persistence when the external services are absent.

## 3D and shared-world foundation

- Three.js WebGL2 renderer with a 42° orbit camera, WASD/click travel bridge, occluder fading, fog, rain, lighting, named NPCs, enemies, and explicit Canvas fallback diagnostics.
- One original procedural neutral humanoid rig used to prove all 16 creator morph channels in live geometry/material state, with modular hair, markings, clothing, weapon, age, scar, and plague-related appearance inputs. It is a prototype contract rig, not final character art.
- Nine 32×32-meter Hearthmere chunks driven from a shared scene manifest, including navigation cells/links, colliders, occluders, lights, VFX/audio zones, interactions, spawns, and exact four-meter legacy coordinate migration.
- Authoritative 30 Hz `HearthmereRoom`, 50-client limit, sequenced movement/travel/action messages, server-side range/cooldown/impact validation, reconnect leases, personal phase masks, and Redis-backed multi-process presence/room discovery when configured.
- PostgreSQL migrations and repositories for accounts, characters, appearances, skills, inventory, quests, event ledgers, and guarded one-time v3 save import. Passwordless links are hashed, expiring, and single-use.
- Asset validation fails undeclared assets, missing provenance, scale/pivot/socket/morph/clip faults, broken navigation, duplicate IDs, and budget violations. The strict-production gate currently fails by design because the first 59 runtime assets remain labeled prototypes pending original Blender/GLB/KTX2 production work.
- The fictional `veyl_local_grid_v1` engineering CRS drives a 2048×1536-cell, eight-meter DTM, separately conditioned hydrology, D8/MFD derivatives, six exclusive territories, 768 hashed macro cells, Dijkstra routes, modeled bridges, habitats, placements, and the nested 96-meter Hearthmere site. It deliberately has no EPSG code or surveyed-accuracy claim.
- Seven distinct ecology-proof location arenas expose one server-authoritative representative encounter from every one of the 21 families. Their 21 creature and seven location assets are hashed project-original procedural prototypes, not production models or finished seamless world spaces.
- Protocol-v2 simultaneous-plan combat contracts, a pure deterministic two-beat kernel, server-save v6 migration, and PostgreSQL idempotency/outcome ledgers are present as a tested foundation. The shared client and server handle encounter starts and submitted turn plans. Active turns live in room memory and are lost on a crash.
- The normalized Claude reference library contains 60 JSX reference primitives in 12 groups, with matching type and accessibility specifications. It is development reference material only: React and the fallback shim are not imported by the production client.

## Hearthmere controls

| Input | Action |
| --- | --- |
| `WASD` / arrows | Move |
| Click | WebGL: request a travel destination. Canvas: pathfind, approach, target, or interact |
| `E` | Use the nearest NPC, resource, or landmark |
| `1` / `F` | Light attack |
| `2` / `R` | Heavy attack |
| `Space` | Dodge; network mode validates the action/timing server-side, while the Canvas slice retains its local invulnerability rule |
| `4` / `Q` | Drink from the vigil flask in the Canvas compatibility slice; authoritative flask transactions remain open |
| `I`, `K`, `J`, `M`, `B`, `L`, `C` | Pack, skills, journal, world atlas, bestiary, lore, character |
| `Esc` | Close the active overlay |

## Hearthmere and Canvas systems

- Six-stage creator: identity, 8 origins, body/face/hair palettes, 16 morphs, 8 attributes, 8 vows, validation, four high-polish gaunt origin keyframes, and a labelled deterministic live-morph profile.
- 18 independent level-1–99 disciplines using a RuneScape-shaped cumulative XP curve (13,034,431 XP at level 99), with 216 authored technique nodes exposed through purchasable trees, 144 action specifications, 20 cross-skill synergies, 72 milestone challenges, and 18 mastery trials. Threshold points, prerequisites, exclusions, level gates, mastery gates, persistence, a canonical anti-grind action-XP reducer, and six representative technique effects are live; the broader hooks remain design specifications.
- 71 economy items, 24 resource definitions, 38 general recipes, and 2 integrated story recipes.
- A retained 32×24 isometric compatibility map plus the continuous Sable Reach atlas: six exclusive territories, nested sites, 14 stable landmarks, 42 explicitly atlas-placed characters, seven quests, seven gathering nodes, 24 legacy encounter spawns, and 21 routed ecology showcases.
- A canonical bestiary of 178 enemies in 21 ecological families: 68 regulars, 37 specialists, 31 elites, 21 minibosses, and 21 bosses. Every entry has a complete V3 anatomy, pathology, locomotion, senses, horror language, lifecycle, behavior/mechanic contract, production brief, codex reveals, habitat profile, and GIS-reachable placement.
- 42 named characters, seven factions, and 48 relationship hooks, exposed through the in-game lore codex; Canvas places six NPCs. The WebGL site places Maela, Torren and Ysra.
- Seven structured quests: a four-part main chain and three side stories.
- Click-to-move pathfinding, keyboard movement, stamina/focus/health, light and heavy attacks, dodging, healing, role-aware enemy ranges, move-specific telegraphs, health phases, status buildup, damage affinities, structured drops, death/respawn, and wayshrines.
- Named-coordinate-space save schema v6 on the server, byte-exact v4/v5 Hearthmere transform migration, guarded one-time v3 import/replay protection, retained local-v4 compatibility saves, recursive transient-combat removal, and a world-event ledger that prevents retroactive quest softlocks.
- Thirteen approved environment concepts plus production manifests for five regional material, structure, prop, VFX, audio, lighting, and performance kits. The playable canvas layers those keyframes beneath upgraded terrain materials, roofs, trees, light pools, fog, and rain.
- Responsive full-screen title, creator, HUD, technique trees, inventory/crafting, journal, world atlas, bestiary, lore codex, character sheet, dialogue, quest tracker, notifications, and accessibility focus states.

## Project map

```text
GAME/
├── assets/concept/            Original generated title art
├── apps/client/               Vite/Three.js WebGL client and network adapter
├── site/fight/                Yard combat, dungeon routes, gear and progression
├── site/model-catalog/        Reviewed models and animation receipts
├── tools/gallery/             Blender recipes, gallery build and combat tests
├── apps/server/               Colyseus room, auth, persistence and telemetry
├── packages/shared/           Protocol, appearance, authority and save contracts
├── packages/content/          Canonical bestiary, atlas, habitat, placement and scene data
├── design-system/             60 reference-only JSX/type/accessibility component triplets
├── tools/worldgen/            Pinned deterministic GIS generation and committed derivatives
├── tools/assets/              Asset validation and production summaries
├── infra/                     PostgreSQL migration and server container
├── assets/characters/         Original gaunt origin renders and provenance
├── assets/world/              Four final world keyframes and source manifest
├── scripts/repair_checker_alpha.py Conservative alpha export repair
├── src/core/combat.js         Enemy phases, move runtime and affinities
├── src/core/loot.js           Structured chance/quantity loot resolution
├── src/core/saveMigrations.js Versioned save migration and persistent state
├── src/core/skillActions.js   Anti-grind action XP and mastery accounting
├── src/core/techniqueProgression.js Shared purchase eligibility and mutation
├── src/core/worldProgression.js Quest ledger, gates and ending outcomes
├── src/data/bestiary.js       Thin compatibility adapter for 178 canonical creatures
├── src/data/characters.js     42 characters, factions and relationships
├── src/data/character.js      Creator choices, origins, vows, attributes
├── src/data/contentGraph.js   Whole-project cross-reference validator
├── src/data/encounters.js     Authored runtime spawn placements
├── src/data/registries.js     Canonical enemy, NPC, item and region adapters
├── src/data/skillTrees.js     Techniques, actions, synergies and trials
├── src/data/skills.js         Skills, items, resources, recipes, XP curve
├── src/data/world.js          Map, regions, landmarks, NPCs, enemies, nodes
├── src/data/worldAssets.js    Regional production asset kits and provenance
├── src/data/quests.js         Quest graphs, objectives, rewards, dialogue
├── src/main.js                Runtime, renderer, UI, combat, persistence
├── tests/smoke.mjs            Real-browser integration smoke test
├── GAP_ANALYSIS.md            Closed risks and next production priorities
├── index.html                 App shell
├── styles.css                 Complete visual system
└── serve.mjs                  Dependency-free local server
```

## Design boundary

The mechanical inspirations are broad genre patterns: use-based leveling, gathering/crafting loops, readable stamina commitments, dodge timing, dangerous exploration, and environmental storytelling. All setting names, lore, map data, quests, characters, interface work, code, and generated art in this project are original; the project contains no RuneScape or Dark Souls assets, characters, locations, text, or trademarks.

## Verification

Create the pinned project-local GIS authoring environment once with `pnpm worldgen:setup`. It installs the exact versions in `tools/worldgen/requirements-gis.txt` beneath `tools/worldgen/.venv`; set `SABLE_REACH_BOOTSTRAP_PYTHON` when Python 3.12+ is not discoverable on `PATH`.

Run `pnpm test:all`. It covers type checks, deterministic GIS regeneration, asset/provenance validation, bestiary/atlas/placement/showcase content, shared save contracts, server authority, two-client networking, real-browser networking, legacy regression, and WebGL visual smoke. The WebGL gate requires explicit `webgl3d` readiness, verifies live frames and all 16 morph observables, rotates the camera, inspects the framebuffer, and separately proves forced Canvas fallback.

The capability matrix intentionally distinguishes authored, validated, habitat-valid, integrated, prototype, production, and playtested states. All 178 creatures are canon-authored and habitat-valid; 21 family encounters are prototype-playable; the full atlas is GIS-valid. The separate Yard tracks production models and combat coverage. Seamless traversal across the Reach, performance approval and broader playtesting remain open.

## GitHub integration

Git LFS holds large GIS and 3D binaries. [Acceptance](.github/workflows/acceptance.yml) runs the Windows checks with Node 24 and `pnpm test:ci` for pushes and pull requests to main. The [full asset workflow](.github/workflows/full-slipcurve-asset-audit.yml) runs `pnpm test:all` including WebGL. [Gallery Pages](.github/workflows/gallery-pages.yml) has a separate Node 22 build, combat checks and deployment. Check each relevant workflow for the revision under review.

## Local coding assistant

Run [Open Ollama Tools.cmd](Open%20Ollama%20Tools.cmd) from a Windows checkout to open a developer chat with this repository selected. The launcher looks for the shared Ollama Tools installation alongside your repository collection. For a different location, set `OLLAMA_TOOLS_DIR` to the folder containing `Start Ollama Tools.cmd`.

The companion runs with the [Ollama](https://ollama.com/) model runtime on your computer.

### Assistant model

The [assistant profile](assistant/profile.json) defines GAME Guide. To create and run its local model from this checkout, use

```powershell
ollama create guide-app-game:v1 -f assistant/Modelfile
ollama run guide-app-game:v1
```

For source lookup and available app tools, open the shared developer assistant from this checkout.
