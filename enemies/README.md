# HOLLOW-MARCH-ENEMIES

A cloud Blender studio for 100 actors in [The Hollow March](https://gostrogis.github.io/HOLLOW-MARCH/). Each actor package contains its painted concept, baseline GLB, latest poseable candidate, four rendered views, sculpt inputs and pose evidence. Some packages also contain a separate custom Afterward sculpt. The roster records publication status at handoff. The live review ledger is in [HOLLOW-MARCH](https://github.com/GOSTROGIS/HOLLOW-MARCH/blob/main/site/march-roster/model-reviews.json).

## Start on a cloud machine

Use Python 3.10+, Git LFS and Blender. All actor assets are in this repository. From an ordinary Linux shell:

```sh
git lfs install --local
git lfs pull
python3 studio.py verify
python3 studio.py restore cinder_snout restored
blender -b --python-exit-code 1 -P edit_actor.py -- restored/march-painted-candidates/cinder_snout.glb restored/cinder_snout.blend
```

Open the saved blend to continue sculpting. Compare the front, profile and rear against the original painting and available reverse painting. Check head and hand volume, foot placement, clothing construction and prop attachment while posing. The ZIPs preserve historical generators as source material. Their original Windows paths are unnecessary for this restore-and-edit workflow.

## Submit a sculpt

Use a branch or pull request here. Place the approved GLB and four distinct square WebP renders of at least 480 px in `submissions/<id>/`, named `model.glb`, `front.webp`, `side.webp`, `rear.webp` and `combat.webp`. Add a `review.json` containing `decision: "publish"`, the original `portraitSha256`, and specific `silhouette` and `rear` observations. Use the actual game loader to create the pose evidence. Clone HOLLOW-MARCH as a sibling, install its pinned pnpm dependencies and Chromium, then run this from the studio:

```sh
node pose-check.mjs ../HOLLOW-MARCH submissions/cinder_snout/model.glb Head submissions/cinder_snout/webgl.json
python3 studio.py submit cinder_snout
python3 studio.py verify
```

Use a named joint from that actor's Blender rig. Set `ACTOR_REVIEW_BROWSER` if using an existing Chromium installation. An approved example is available in [the enemy studio](https://github.com/GOSTROGIS/HOLLOW-MARCH-ENEMIES/tree/main/submissions/cinder_snout).

## Promote to HOLLOW-MARCH

Make two sibling checkouts of GOSTROGIS/HOLLOW-MARCH, one for main (`../HOLLOW-MARCH`) and one for actor-production (`../HOLLOW-MARCH-production`). Install Pillow for the integration step. Authenticate a GitHub account with write access when publishing. Credentials belong to the cloud session.

1. Merge or check out the reviewed studio submission. Run `python3 promote.py stage cinder_snout ../HOLLOW-MARCH-production ../HOLLOW-MARCH`. Review the staged files in the production checkout, commit and push them to actor-production.
2. Create a branch from up-to-date HOLLOW-MARCH main. Run `python3 promote.py integrate cinder_snout ../HOLLOW-MARCH-production ../HOLLOW-MARCH`. The command verifies the pushed archive revision and generates the concept, thumbnail, four-view sheet, art index, review ledger and model pin. Update the counts in `assets/ART_ROSTER.md` if this is a new public profile.
3. In HOLLOW-MARCH run `pnpm build:gallery` and `pnpm test:gallery`. Commit the gallery changes and open a HOLLOW-MARCH pull request. After merge, publish the approved pairs using the [Forms guide](https://github.com/GOSTROGIS/HOLLOW-MARCH/blob/main/tools/gallery/forms/README.md). Every push to main publishes the site at [gostrogis.github.io/HOLLOW-MARCH](https://gostrogis.github.io/HOLLOW-MARCH/).

The complete historical source bundle is [archived on GitHub](https://github.com/GOSTROGIS/HOLLOW-MARCH/tree/019342f50121f48b47579ab2a8773a0ef85976b6/actor-production/work/march-handoff).
