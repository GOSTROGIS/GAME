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

## Followers

The character finds every artifact. In the reliquary any of them can be given to a follower in an active slot, three to each bearer, and taken back. A follower's worn artifacts add their ranks in fights and on its growth panel, and its effects reach it, its partners or the party the same way as the character's. An artifact held by a follower who leaves the slots stays listed in the reliquary and can be taken back.

## Drops

`dropFor(runKey)` picks the artifact for a finished run from the run's seed and depth. The same seed gives the same artifact. Two runs rarely share one.

## Looks

`look` carries a build recipe: a body primitive (torus, disc, box, figure, crystal and others), its proportions, its fittings, the material's colour, roughness and metalness, the motif, and wear as grime and chips. The renderer assembles a three.js model from it with blended edges and strong contrast. Handmade artifacts replace the recipe with an authored model and keep the same grammar.

## Shop

Decided by Gabriel on 17 December 2026: the catalogue totals 1,000,000 artifacts. Prices in USD are set later. The shop is in the game, reached from the Sill Yard. Armour, upgrades and weapons join it later.

Direct purchase only. The shop lists named artifacts with a fixed price. The buyer sees the artifact, its look and its perks before paying, and receives exactly that artifact. This keeps the shop clear of loot box law (Belgium, the Netherlands) and of the odds disclosure rules on Steam, Xbox, Apple and Google. Payment runs through each platform's own store (Steam Microtransactions, the Xbox store). No payment code lives in this repo.

## How a purchase will work

Checked against the Steamworks and Microsoft Game Development Kit documentation on 17 December 2026. No payment code exists yet, and none runs on the web.

Both stores need a purchasing service of ours, a small server that holds the store keys, records each order and writes the artifact into the buyer's save only after the store confirms payment. The game never grants a bought artifact by itself.

### Steam

Steam Microtransactions let our service name the item and price on each order, so one listing can cover any of the million artifacts.

1. The player picks an artifact at the stall and presses Buy.
2. The game sends our service the artifact id and the player's Steam ID.
3. Our service calls ISteamMicroTxn/InitTxn with a new 64-bit order id, the artifact's id, description and price, using a Steamworks publisher key with Microtransaction permission.
4. Steam shows the player its own approval overlay. The game receives MicroTxnAuthorizationResponse_t and tells our service.
5. Our service calls ISteamMicroTxn/FinalizeTxn. Only a successful answer means the money is captured, and only then is the artifact added to the save. After a timeout it checks with QueryTxn before trying again.

### Xbox and the Microsoft Store

Microsoft Store add-ons are set up one by one in Partner Center, so a listing for each of a million artifacts is not workable. The plan is a single Store-managed consumable, an Artifact Writ, bought through XStoreShowPurchaseUIAsync.

1. The player picks an artifact at the stall and presses Buy.
2. If they hold no Writ, the Store purchase overlay sells one.
3. Our service consumes one Writ through the Collections service, with a tracking id so a lost answer can be retried without charging twice, and then adds the chosen artifact to the save.

The player still chooses the exact artifact before paying, so the shop stays direct purchase with no chance involved. Refunds of a used Writ arrive through the Clawback service, and the matching artifact is then taken back.

### Still to decide

- Prices, by artifact or by rarity.
- Where the purchasing service runs, and how a save that holds bought artifacts is kept on the player's account rather than only in the browser.

## Handmade artifacts

Handmade artifacts live in `site/fight/catalogue/handmade-list.mjs`, one entry each: an `H` id, a name, a description, a rarity (Relic or any rolled rarity), perks within that rarity's band, an effect and what it reaches, and a look. A look is either four parts from the kit (form, material, motif, wear) or an authored model with the sha256 of its file.

Every entry is checked before the game loads and in `tools/gallery/test-handmade.mjs`. Its id, name and description are its own. A kit-built look must not be one that any of the million procedural artifacts wears: the scramble is run backwards on the chosen parts, and if it lands on a number below 1,000,000 the look is taken. Two handmade artifacts cannot share a kit-built look either.

Each handmade artifact belongs to one region of the march and is found only on that region's floors. A finished floor gives one about once in twenty, and the last floor of a story route always gives one while the region still holds one the character lacks. Rarer ones turn up less often (weights: Common 40, Uncommon 26, Rare 16, Epic 9, Mythic 6, Relic 3), and a character never finds the same one twice. Ids are given in the order entries were written, so an entry is never moved or removed once shipped: saves hold its id.

The first 10016 are written: 472 relics and 9544 smaller pieces, at least three in each of the 22 regions, each tied to a named maker, a place and an event.

Entries are made in the artifact kit, a local page that is never published:

    node tools/artifact-kit/serve.mjs

It shows the artifact in 3D as it is built, lists every problem with it, finds a free combination of parts on request, and adds the finished entry to the list.

## Repos

| Repo | Holds |
| --- | --- |
| HOLLOW-MARCH-ARTIFACTS | this generator, the parts kit, the rules and the tests |
| art kit (later) | handmade models and textures, in Git LFS |
| shop and catalogue service (later) | listings and prices, and entitlement checks against each store |


## Where the code lives

The catalogue is in `site/fight/catalogue/` so the site publishes it with the game. `tools/gallery/test-catalogue.mjs` walks all million artifacts. The same files are kept in the HOLLOW-MARCH-ARTIFACTS repo for the 3D world game, once that repo exists.
