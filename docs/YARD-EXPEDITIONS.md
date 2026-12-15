# The missing discharge page

A patient vanished at a sluice, but the ferryman still takes his fare. Sile follows the money. Vesper follows his voice.

Choose any fighter and a route above the Yard. Each route has four fights. Your fighter resumes at their next uncleared floor, even after defeat. Winning a fight in Earned mode advances the checkpoint and grants skill XP and marks. Completing a circuit opens the first floor again and increments the clear count. Only the first defeat of that floor’s guardian grants the first-clear bonus. Practice preserves earned checkpoints and pays no rewards.

| Route | Hazard | Guardian |
| --- | --- | --- |
| [The Reed Tithe](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?dungeon=reed-tithe) | Gas pools lock onto the ground under your feet. Cross the rim before the burst. | Mother of Reeds |
| [The Silent Index](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?dungeon=silent-index) | The second bell reaches further. Wait for both rings to disappear before returning. | Abbot of Exact Words |
| [The Second Fever](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?dungeon=second-fever) | Furnace grates alternate across and along the floor. Cross the line at right angles. | Vathriel |
| [The Third Knot](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?dungeon=third-knot) | Three knots close in sequence along the shore. Move towards the blue lamps. | Liria Whelp |
| [The Borrowed Pulse](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?dungeon=borrowed-pulse) | The Black Signal reverses the pulse. Hold the centre until pink fades, then leave the cyan disc. | Sethra Flux |
| [The Wax Chart](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?dungeon=wax-chart) | Four candles flare just before the centre. Slip between two marks. The next cross turns an eighth of a circle. | Mother Tallow |
| [The Missing Rest](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?dungeon=missing-rest) | Leave the cyan disc, then step inside the pink ring or clear its outer edge. | Nyx Vey |

Dolly Warmwell’s empty place leads to the Brackish Mimic in the Veil Coast, Commodore Bessie Surl in Gloamharbor and Harlowe Nitt on the Veil Coast Frontier. Back on the coast, Liria guards the cord. Below two thirds health, she ties two marks along the line between you. Stay in the gap until both ends tighten. At one third, the middle knot follows shortly afterwards. Her free duel keeps the usual training and rewards.

These are arena encounters. The routes share the Yard’s movement bounds. Each region has its own scenery, lighting and hazardous ground. Opponent, enemy tier and region follow the floor. Return to **Free duel** to restore your previous opponent. The browser saves checkpoints per route and fighter. If storage is unavailable the checkpoint lasts only for the current session.

## Combat motion

* Run `blender -b -t 4 --python-exit-code 1 -P tools/gallery/bake-arts.py` at the repository root to rebake [Bell Warden’s motions](../site/fight/warden-arts.json). The Blender script reads the shipped rig. Keep its GLB and original clips unchanged.
* [Humanoid motion](../site/fight/human-arts.mjs) transfers joint rotations into each rig’s local axes. Height and elbow position influence the reach. Where a prop controls both grips, sampling the original animation as a unit keeps the hands attached. These rigs use different time paths through the native take, including a held brace for Guard.
* [Beast motion](../site/fight/beast-arts.mjs) layers gestures onto the animal’s own skeleton. Support limbs follow the source motion. Available attacks depend on the body plan.
* The simulation maps each special attack’s contact to the middle of its playback clip. The ordinary strike keeps its original sequence of contact frames. A stationary guard loops, while moving under guard preserves the walking animation.

## Verify a release

Run `node --test tools/gallery/test-expeditions.mjs` for all 20 fights, hazard timing, checkpoint isolation and unlocks. The two rig checks need the production worktree with its GLB files present.

```sh
node tools/gallery/test-human-arts.mjs ../GAME-production/actor-production
node tools/gallery/test-beast-arts.mjs ../GAME-production/actor-production
```

After building and serving the gallery, run `CHROME_PATH=/usr/bin/chromium node tools/gallery/check-expeditions-browser.mjs http://127.0.0.1:8344/HOLLOW-MARCH-WEB/` with your server address. The test creates an isolated save, wins with Dart, enters the second floor, reloads and returns to free selection.

## Field journal

The locally built gallery includes a field journal. Run `pnpm build:gallery`, serve `dist/gallery` under `/HOLLOW-MARCH-WEB/` and open `fight/journal/` there. For public duels by region, use [the leaders and their witnesses](LEADER-DUELS.md).

The journal lists a sighting for each of the 22 regions, with links to every local leader. Choose **Next unvisited** to find a discovery for your current fighter. Each illustration shows the original coat. **Face** opens a free duel with the listed regional coat and threat tier. The return link preserves an expedition if you opened the journal during one. Only victories in Earned mode count towards regional discovery.

When adding a region, choose a distinct reviewed beast in [field-journal.mjs](../tools/gallery/field-journal.mjs). Run `CHROME_PATH=/usr/bin/chromium node tools/gallery/check-journal-browser.mjs http://127.0.0.1:8344/HOLLOW-MARCH-WEB/` against a served gallery to check portrait loading, regional links, discovery state and mobile fit.
