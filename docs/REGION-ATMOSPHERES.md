# Region atmospheres (canon)

Set 2026-12-16. These are the canon looks of the 22 regions as Sill Yard dungeons. The data lives in
`site/fight/data/regions.json`. This page explains where each look comes from.

## Where a look comes from

1. **The real skeleton.** Every region stands on a real place recorded in
   `HOLLOW-MARCH-OVERWORLD/data/world.json`. Climate, water and ground follow that place. Cache Creek and Bodie
   are dry plateau, so the Graven March has dust and cairns, not bog. Dawson City is subarctic, so Cairnmarket
   has snow. Only the Juneau icefield fjord freezes its sea.
2. **The lore.** The field journal, the expedition routes and the beast coats fix colour and mood. Warden Reed
   carries thirty lamps going east, so it holds the most lantern flies. The Smothered Kiln hearth has lain cold
   since the procession, so its lava runs at 0.15 heat and its furnace mouths are dark.
3. **The overworld design bible.** Every region shares its style rules. The deepest shadows bruise violet
   (`#2a1830`), the low mids lean to old blood (`#4a1c1e`), the sky stays pale, and nothing floats unless it
   glows. Crows and gulls fly, and every other airborne thing is a light. Road shrines hang an iron halo upside
   down from a bracket, with a votive candle at the foot.

## Camera

Gameplay is pitched 40 degrees down. Room entrances and boss reveals ease to 32 degrees for 2.4 seconds, so
the horizon, the weather and the far props come into view, then return.

## Styles

| Style | Room props |
| --- | --- |
| bog | Swaying reed beds, iron-banded piles |
| abbey | Arcade of columns and arches, lit rose window, votive candles |
| kiln | Brick stacks, furnace mouths and a slag channel, both governed by lava heat |
| coast | Wreck ribs and keel, sea ice where the region freezes |
| salt | Distant mesas, salt pillars |
| city | Houses with lit and dark windows, drain grates, road shrines |
| plateau | Hand-stacked cairns, leaning standing stones, dry grass, road shrines |

## Regions

| Region | Real place | Skeleton | Style | Weather | Life | Features |
| --- | --- | --- | --- | --- | --- | --- |
| Hearthmere | Squamish, BC | river delta, fjord shore, rainforest slopes | city | rain 35% | moths 40, crows 6 | standing water, road shrines |
| Hearthmere Underways | Ioco and Brackendale, BC | washhouse drains to blackwater, cellar vaults | city | spores 30%, rain 15% | lanternflies 40 | standing water, road shrines, night |
| Graven March | Cache Creek, BC and Bodie, California | dry plateau, sagebrush, cemetery hill | plateau | dust 35% | crows 9 | road shrines |
| The Graven Road | Yale and 100 Mile House, BC | river canyon milestone road, plateau common | plateau | rain 20%, dust 12% | moths 25, crows 4 | road shrines |
| Dunmire | South Bend and Forks, Washington | estuary reed beds, rainforest blackwater | bog | rain 50%, spores 50% | lanternflies 50, crows 3 | standing water |
| Gloamharbor | Astoria, Oregon | river bar, tidal harbour, mud berths | coast | rain 45% | wisps 6 | standing water, night |
| Cinderward | Trail, BC | smelter terraces above a river gorge | kiln | embers 70% | crows 4 | lava heat 1, night |
| Hollow Abbey | Mount Angel, Oregon | walled abbey hill above valley farmland | abbey | rain 25% | moths 35, crows 7 | night |
| Veil Coast Frontier | Juneau, Alaska | fjord under an icefield, cliff ladders, lantern line | coast | snow 90% | wisps 10 | standing water, sea ice |
| Salt Waste Frontier | Beatty, Nevada | desert spring line, cistern courts | salt | dust 35% | crows 3 | none |
| Veil Coast | Homer, Alaska | shingle spit, tide stairs, sail lofts | coast | rain 50%, snow 30% | crows 5, wisps 6 | standing water |
| Salt Waste | Gerlach, Nevada | Black Rock playa, salt flats | salt | dust 55% | none | none |
| Mirror-Salt Waste | Wendover, Utah | Bonneville salt pan, mirror arrays, glare courts | salt | dust 15% | wisps 6 | standing water |
| Warden Reed | Ladner, BC | Fraser delta reed channels, stilt houses, duckboards | bog | rain 20% | lanternflies 120, moths 15 | standing water |
| Cairnmarket | Dawson City, Yukon | river confluence, market steps, burial fields | city | snow 55% | crows 8 | road shrines |
| Salt Watch | Jackpot, Nevada | border pass on a salt road, watch gate | salt | dust 50%, snow 15% | crows 3 | none |
| Ember Gate | Britannia Beach, BC | mine terraces under a forest wall, fjord shore | kiln | rain 30%, embers 35% | crows 4 | lava heat 0.45, night |
| Sluice Chapel | Ballard Locks, Seattle | lock staircase, barge basins | abbey | rain 45% | wisps 6, crows 4 | standing water, night |
| Pale Measure | Salt Lake City, Utah | basin floor under a mountain wall, cathedral terraces | salt | snow 30% | crows 5 | none |
| Anchor Field | Tacoma, Washington | tideflat berths, silt flats, chain towers | coast | rain 40% | crows 6 | standing water |
| Smothered Kiln | Anyox, BC | fjord smelter ghost town, cold kiln, ash terraces | kiln | snow 45%, embers 8% | wisps 5, crows 3 | lava heat 0.15, night |
| White Meridian | Tonopah, Nevada | high desert dial field, noon plaza | salt | dust 15% | crows 4 | none |

## Changing a region

Edit the region in `regions.json`, keeping its `source`. Run `npm run test:gallery`, which checks every
preset and the canon facts above. Then shoot it with
`node tools/gallery/shoot-lab.mjs OUT "Region Name" ultra,low` and look at the frame before committing.
