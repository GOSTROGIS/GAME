# Saint character studio

## Choose the actor workflow

Use this studio for the original twenty Saint studies. A ward resident with
a file under `site/infirmary/` can belong to another faction. Check the
[cast data](../../../packages/content/src/last-infirmary.data.js) for identity
and the [catalog](../../../site/model-catalog/catalog.json) for the active rig.
For a newer ward recruit, a register member or an upgraded combat rig, go to
[March sculpt passes](../march-sculpt/README.md). Keep the reviewed six-action
revision when rebuilding an earlier study.

The four original Vesper clips mentioned below describe the historical
studio check. For Yard publication, reimport the exported fighter, check
all six actions and run the two-joint WebGL test. Review the warning and
contact frame against [Sill Yard](../../../docs/SILL-YARD.md).

## Reproduce the original studies


These scripts reproduce the twenty rigged Infirmary characters and the four gallery angles. The sixteen standing procession members and the seated mask maker use their own landmark records in `landmarks.json`. Vesper Cant, Sister Sile and Orrin Wake retain their encounter armatures.

Use the Blender 4.5 LTS executable, including the portable Windows distribution. Pass an output directory and the character IDs to build. Run the geometry check against that same directory.

```powershell
& $blender -b -t 3 --python-exit-code 1 -P tools/gallery/saint-studio/build.py -- C:/work/saints nerin_veil vesper_cant
& $blender -b -t 2 --python-exit-code 1 -P tools/gallery/saint-studio/verify.py -- C:/work/saints nerin_veil vesper_cant
```

Each actor directory receives a self-contained `model.glb`, plus `front.webp`, `side.webp`, `rear.webp` and `combat.webp` rendered after importing the exported GLB. Verification moves the named joints in Blender and measures the displacement of the controlled part and a stationary reference. Vesper’s check also measures her independent wings, the four original clip durations, loop return, attack windup and release. The resulting `review.json` records both painting hashes, all four rendered image hashes, the model hash, mesh vertex count and pose measurements.

The canonical front artwork lives in `site/infirmary` and `site/infirmary/procession`. The twenty individual rear studies in `references` guide the construction and texturing of otherwise unseen surfaces. `procession.py` fits the head, arms and clothing to each painting. `wings_props.py`, `mantles.py` and `tailoring.py` construct the pinions, handheld implements, back and garment structure. The three principal characters reuse the checked-in encounter skeleton and animation source in `tools/gallery/saints` and receive their own vestments, cranial and wing structures and hands through `principal.py`, `vestments.py`, `reliquaries.py` and `surface.py`.
