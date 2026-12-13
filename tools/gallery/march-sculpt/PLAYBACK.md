# Checking the exported actor in the game loader

Run from GAME with a Chromium executable available to Playwright. Set
`ACTOR_REVIEW_BROWSER` to its path if you use a system installation.

```sh
node tools/gallery/march-sculpt/check-playback.mjs --joints Head Shadow.3 /tmp/prism_larva
```

The directory must contain the exported `model.glb`. Choose two distinct
bones that each move a visible part of the actor. For instance, the
Maw's head carries its entire body, so use `Fold.1` and `Arm.1` instead.
Use `--warden` before `--joints` only for the Bell Warden's seven takes.

The command loads the GLB once through the client, rotates each bone in
isolation and restores its local rotation before testing the next one.
The vertex sample and WebGL image must both change. Every action is
checked against its own opening frame at 22%, 46%, 66% and 85%.
On success it writes `webgl.json` and `clips.json` beside the GLB.
Both include the file digest, individual joint measurements and peak
pixel changes for each action. Recheck after every export.

To inspect motion without writing receipts, pass one or more GLB paths
without `--joints`. Inspect the four studio views and the full attack
cycle separately for gaps, clipping, contact and likeness.
