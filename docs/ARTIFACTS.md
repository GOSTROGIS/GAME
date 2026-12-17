# Hollow March artifacts

Decided with Gabriel, 17 December 2026:

- At least 1,000,000 unique artifacts, gained at random for finishing a dungeon run.
- Each has its own 3D look and its own description.
- An artifact may grant passive buffs, or a glow, particle or shadow effect, on its bearer, the bearer's partners or the whole party.
- Equipped artifacts take stats past the cap.
- Several thousand handmade artifacts first, then the procedural catalogue.
- Sold by direct purchase only. A buyer always sees exactly which artifact they get. No paid random boxes.
- Descriptions come from a lore grammar of parts.
- The same artifacts are built into the 3D world game.

## Ids

| Kind | Id | Count |
| --- | --- | --- |
| Procedural | `P0000000` to `P0999999` | 1,000,000 |
| Handmade | `H00001` upward | several thousand, authored in the art kit |

An artifact is never stored. `artifact(n)` rebuilds number `n` the same way on every machine, so a save holds only the ids it owns.

## Why every artifact is unique

The parts kit has 48 forms, 30 materials, 36 motifs, 10 kinds of wear and 12 effects: 6,220,800 looks. A Feistel network maps each number below 1,000,000 to a different look (a bijection, so no two numbers can meet). The description names those same parts, so no two descriptions can match either. `test/catalogue.mjs` walks all million and checks it.

## Rarity

| Rarity | Share of drops | Ranks per perk | Perks |
| --- | --- | --- | --- |
| Common | 60% | 1 to 6 | 1 |
| Uncommon | 26% | 6 to 30 | 1 |
| Rare | 10% | 30 to 150 | 2 |
| Epic | 3.2% | 150 to 600 | 2 |
| Mythic | 0.8% | 600 to 2,400 | 3 |
| Relic (handmade only) | authored | 1,200 to 4,800 | 3 |

Rolls lean to the low end of each band, so the top of a band is rare.

## Stats

A perk adds ranks to one of the six attributes. Ranks from artifacts are the only ranks that pass the 9,999 cap. A bearer may equip 3 artifacts. Together they add at most 9,999 to any one attribute, so a fully kitted bearer reaches 19,998, the rank of the deepest descent foes.

Decided by Gabriel on 17 December 2026: a bought artifact follows the same rules as a found one, including ranks past the cap.

## Effects

| Effect | Kind |
| --- | --- |
| glow, halo | glow |
| embers, motes, ash, frost, sparks, moths, smoke | particles |
| shadow, echo | shadow |
| still | none |

Each visible effect reaches its bearer, the bearer's partners or the whole party. The glow colour comes from the material.

## Drops

`dropFor(runKey)` picks the artifact for a finished run from the run's seed and depth. The same seed gives the same artifact. Two runs rarely share one.

## Looks

`look` carries a build recipe: a body primitive (torus, disc, box, figure, crystal and others), its proportions, its fittings, the material's colour, roughness and metalness, the motif, and wear as grime and chips. The renderer assembles a three.js model from it with blended edges and strong contrast. Handmade artifacts replace the recipe with an authored model and keep the same grammar.

## Shop

Decided by Gabriel on 17 December 2026: the catalogue totals 1,000,000 artifacts. Prices in USD are set later. The shop is in the game, reached from the Sill Yard. Armour, upgrades and weapons join it later.

Direct purchase only. The shop lists named artifacts with a fixed price. The buyer sees the artifact, its look and its perks before paying, and receives exactly that artifact. This keeps the shop clear of loot box law (Belgium, the Netherlands) and of the odds disclosure rules on Steam, Xbox, Apple and Google. Payment runs through each platform's own store (Steam Microtransactions, the Xbox store). No payment code lives in this repo.

## Repos

| Repo | Holds |
| --- | --- |
| HOLLOW-MARCH-ARTIFACTS | this generator, the parts kit, the rules and the tests |
| art kit (later) | handmade models and textures, in Git LFS |
| shop and catalogue service (later) | listings and prices, and entitlement checks against each store |


## Where the code lives

The catalogue is in `site/fight/catalogue/` so the site publishes it with the game. `tools/gallery/test-catalogue.mjs` walks all million artifacts. The same files are kept in the HOLLOW-MARCH-ARTIFACTS repo for the 3D world game, once that repo exists.
