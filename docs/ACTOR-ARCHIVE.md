# Working with the actor archive

[Current game](https://github.com/GOSTROGIS/HOLLOW-MARCH/tree/main) · [Playable Yard](https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/) · [Archive files](https://github.com/GOSTROGIS/HOLLOW-MARCH/tree/actor-production/actor-production) · [Release handoff](https://github.com/GOSTROGIS/HOLLOW-MARCH/blob/main/docs/ASTRA-HANDOFF.md)

Use `main` for gameplay, Blender recipes, approved previews and the review build. The `actor-production` branch stores large files and their review evidence. Its older game sources and captured studio instructions describe the environment at acquisition. Follow the [current Blender guide](https://github.com/GOSTROGIS/HOLLOW-MARCH/blob/main/tools/gallery/march-sculpt/README.md) for new submissions.

## Find the version in a fight

From the root of the game checkout, run `node tools/assets/audit-yard.mjs --csv` to find a fighter's canonical ID and release status. For a downloaded model, look up its pinned URL and digest in the runtime registry. This example prints the values used for Pikeflower.

```sh
node --input-type=module -e 'import { fighters } from "./site/fight/encounter.mjs"; const {url, sha256} = fighters.pikeflower; console.log(url, sha256)'
```

Use the revision from that URL to reproduce an earlier release. The latest archive can already contain candidates for the next one. Paths in `actor-production/manifest.json` are relative to the directory containing the manifest. Compare both the file length and SHA-256 after Git LFS hydration. An LFS pointer alone cannot be imported in Blender.

## Inspect a catalog repair

A repaired catalog actor keeps the original study alongside a `courtyard/` directory. For Pikeflower, start at `actor-production/work/actor-drafts/bestiary/pikeflower/courtyard/`. The submission contains the following evidence.

| Files | Review |
| --- | --- |
| `model.glb`, `clips.json`, `webgl.json` | Inspect the exported animation and browser playback for two separate moving joints. |
| `front.webp`, `side.webp`, `rear.webp`, `combat.webp` | Check face, silhouette, rear closures, contact pose and ground clearance. |
| `review.json`, `submission.json` | Compare the original portrait, review notes and the hashes of the model and views. |

## Publish in order

1. Review the GLB and all its clips. Repeat the Blender and browser checks whenever the binary changes. Verify gear sockets or creature coats on the same export.
2. For catalog repairs, run the Blender guide's `archive-action.py stage` step in a separate archive checkout. Review the manifest diff and commit the chosen directories and manifest together. Push the archive and verify the remote bytes.
3. Run `archive-action.py integrate` against that published revision. Keep the archive checkout at that revision until integration finishes. Follow the guide for the Yard index, profile, contact frame, animation previews and gallery checks.
4. Commit the game changes on `main`. Confirm both GitHub workflows. Publish the tested changes to HOLLOW-MARCH-WEB main, load the deployed duel and verify that the move connects. Record the revision, selected fighters and HP change.

For historical reconstruction, keep the snapshot's `work` and `outputs` directories under a common parent. The captured tools expected the game under `work/GAME`. Blender, Python environments and inference weights were managed separately.
