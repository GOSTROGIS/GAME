# Regional coats and rank markings

Open a beast in the model viewer and select **Region** and **Tier**. The same controls appear on the Sill Yard setup screen for eligible fighters on either side. **Original** with tier I uses the published Blender materials. Changing the region keeps the selected rank. The downloaded GLB always contains the original art.

![Cinder Snout in all regional coats and ranks, rendered in WebGL](beast-variants.webp)

**Region** changes the coat. For example, Dunmire leaves yellow-green pools rimmed with venom, the Veil Coast Frontier grows blue frost, and glowing fissures break through the dark crust in Cinderward. Moss collects high on Graven March beasts. The Hearthmere Underways have jungle stripes. Hollow Abbey carries the cracked masonry of the ruined cloister. Each named site has its own palette and surface treatment.

**Tier** changes the number and color of markings, so the count remains useful when colors look similar. Tier I is unmarked, tier II has one copper stripe, tier III has two silver stripes, and tier IV has three gold stripes. The courtyard computes beast attributes separately from the visual effect.

## Cinderward

[Compare ten Cinderward creatures across the four ranks and in motion](cinderward-coats.webp). Look for the Rook’s white face, the Runner’s porcelain pipes and the Skimmer’s glass fins. They keep their original colors. The rank bands sit on the Skimmer’s body below its fins and on the Needle’s body below its wings.

The Rook’s face shares a texture with the body. The shader follows the head joint to preserve that part of the painting. It uses the Runner’s pipe joints to keep the rising warning visible through each coat.
[Close-up comparisons](cinderward-details.webp) show the iris, glowing pipe openings and furnace core under different coats. In the WebGL test those details retained their original pixels under both Cinderward IV and Dunmire III.

The [Hollow Abbey comparison](abbey-details.jpg) shows the earlier coats on the left and the revised coats on the right. In Dunmire, the Burrower’s hinged tile keeps its original glaze and brass edge. In Cinderward, the Waxwing’s red seals stand out against the lava seams. The WebGL check tracks the original materials on these parts and other attack cues during animation and coat changes.

## Checking a new model

The [material module](../site/fight/beast-variants.mjs) projects patterns from positions before skinning. They follow animation and work across texture seams. It keeps the painted contrast beneath the pigment. Separate eye, tooth and other detail materials can retain the original finish through their material names. Painted eyes that share a body texture receive the body pattern. Inspect the eyes and check rank visibility from the fight camera when approving a new animal.

Run this from the repository root after installing dependencies. Omit the model path to check Knucklelatch. Omit `BEAST_PROOF` for a smaller render without a contact sheet.

```sh
ACTOR_REVIEW_BROWSER=$(command -v chromium) BEAST_PROOF=/tmp/coat-proof \
  node tools/gallery/check-beast-variants.mjs \
  ../GAME-enemy-studio/submissions/cinder_snout/model.glb
```

The test checks atlas and roster coverage, compares rendered regions and tiers, samples Attack when present, and verifies that restoring the original releases the cloned materials and recovers the original frame.
