# Bell Warden

The [original study](warden-before.webp) shows why the Warden was first in the [cast audit](NON-MARCH-CAST-AUDIT.md). The striped skull and the bell merged into the silhouette in profile. Compare the [new four angles](../site/model-catalog/views/origins-bell_warden.webp) with the [portrait](../assets/characters/bell-warden-v2.png).

[Warden’s sculpt](../tools/gallery/march-sculpt/warden.py) uses the original atlas and hand socket. The receding silver hair continues around the ears. Eyelids and jaw move separately. The bell hangs from the opposite glove on a braided bail, with an open mouth and an independent clapper. Three wax seals cross the gorget. The rear mantle carries a gold bell picked out over its folds.

## Yard contract

The default player travels in the local build. The catalog and the Yard use identical bytes. Keep the Warden out of the downloadable opponents ledger. The original five gear pivots, including lowercase `head`, keep saved loadouts in place. The Alder stole follows the sloped shoulder plates. Equipment remains rigid at each mount, so review poses with a raised arm as well as the neutral pose.

The seven actions run at 24 frames per second. Idle lasts 48 frames, Move 18, Attack 24, Hit 11, Dodge 6, Victory 36 and Yield 30. Attack aligns the carried staff with the target at frame 13. Keep the clapper free to lag behind its shell. The existing Yard expects a separate Dodge clip. The general six-action release procedure applies to the other catalog actors.

## Rebuild

Start from the hydrated production checkout and run these commands at the repository root with Blender 4.3.2. Keep the folder name for the camera and motion checks. Use an empty output folder.

```sh
out=/tmp/warden-review/bell_warden
mkdir -p "$out"
prod=../GAME-production
src="$prod/actor-production/work/actor-drafts/origins/bell_warden"
tools=tools/gallery/march-sculpt
blender -t 1 -b --python-exit-code 1 -P "$tools/warden.py" -- "$src/bell-warden-authored.glb" "$out/model.glb"
blender -t 1 -b --python-exit-code 1 -P "$tools/check-actions.py" -- "$out/model.glb"
blender -t 1 -b --python-exit-code 1 -P "$tools/review-views.py" -- "$out"
export ACTOR_REVIEW_BROWSER=/usr/bin/chromium
node ../GAME-afterward-studio/pose-check.mjs . "$out/model.glb" head "$out/webgl.json"
node ../GAME-afterward-studio/pose-check.mjs . "$out/model.glb" Bell "$out/clips.json"
node "$tools/check-playback.mjs" --warden --receipt "$out/clips.json" "$out/model.glb"
```

Review the four renders, the hand contact and the swing. Write `review.json` in the output folder with key `origins/bell_warden`, portrait `assets/characters/bell-warden-v2.png` and notes in `silhouette` and `rear`. Stage the model, views and receipts with the archive tool. Keep the original authored GLB beside the new courtyard folder. The earlier Yard bundle stays available through main history.

```sh
python "$tools/archive-action.py" stage "$prod" "$out"
```

Commit and push the staged manifest and courtyard folder on the production branch. Check the remote LFS payload before releasing the gallery. Integration checks the production revision and manifest, generates the sheet and thumbnail and copies the exact GLB to the local Yard. All seven actions come directly from Blender. No additional animation bake is needed.

```sh
python "$tools/archive-action.py" integrate "$prod" "$out"
node tools/gallery/index-yard.mjs "$prod/actor-production"
blender -t 1 -b --python-exit-code 1 -P tools/gallery/warden-gear.py
node tools/gallery/check-gear.mjs
node tools/gallery/test-fight.mjs
node tools/gallery/build.mjs
node tools/gallery/check.mjs
```

Serve that build and run the [gear checks](WARDEN-GEAR.md). Verify the catalog orbit view on the published revision and the default player in [the Yard](SILL-YARD.md).
