# Travelling regalia in Sill Yard

Open **Gear** while choosing a fight. Pick the wearer, turn their portrait and try each piece. **Equip** saves that outfit for that actor on that side. A mirror match can show both sets at once. **Restore original outfit** removes all three additions. Gear does not consume training marks.

The outfit builds on the actor's own clothes, posture and tools. The Swift plumes, Silkmoth clasp and Courier seal form a light set. The Wheel of noon, Procession scales and Tide clock trade movement for protection or damage. Mix these with the three original slots for 27 combinations. The head ornament, shoulder fasteners and wrist pieces carry regional enamel.

The Bell Warden, Alma Tern, Joss Ell, Mavis Latch, Kell Oren, Perrin Lark and Halric Penn retain their individual outfits. Bespoke fittings always take precedence. Beasts keep their own appearance system. The gear check follows the actual anatomy flag, so a trained beast boss still counts as a beast and an upright citizen can use ordinary gear.

## Add a fighter or replace a body

Once the reviewed body, its action record and the Yard index are current, run from the repository root with Node 24 and the client packages installed.

```sh
production=../GAME-production/actor-production
node tools/gallery/fit-road-gear.mjs "$production"
node tools/gallery/check-gear.mjs
```

Keep the regenerated `site/fight/road-sockets.json` with the same release. Only new or changed shared fits need production GLBs. The fitter reads Vesper Cant locally and removes retired or superseded records. It verifies SHA-256 before measuring. To revise a fitting without changing the body, append one or more actor IDs to the fit command. Pass `--all` to remeasure the entire roster.

The gallery test checks roster coverage, the reviewed model hashes, the shared GLB, all combinations on both sides, role saves and the original outfits. Existing gallery asset hydration suffices. The author check below needs the actual body files for the requested IDs. Omit the IDs to check every shared fit.

```sh
node tools/gallery/check-road-gear.mjs "$production" uma_sallow dorra_clack
```

The author check mounts the actual Three.js pieces on the rig and a separate preview. It tests every loadout and follows the fastening at rest, at all animation key times and at attack contact under a rotated, scaled scene. This detects floating pins. Inspect portraits and attacks visually too. Hands, props and veils can still cover a correctly attached piece.

## Fit a different silhouette

The standard rig has Head, paired upper arms and forearms. Add exceptional joint names to `rigging` in `tools/gallery/fit-road-gear.mjs` using Three.js names after punctuation removal. Choose visible rigid cloth or skin. One exposed sleeve may carry the only clasp. Dorra's first two *visible* arms wear the pair. Uma's veil supports and gripping gloves carry the fittings above her concealed sleeves.

The fitter looks for forward-facing exposed vertices with full weight on one bone. For tight clearances use `seams`, a local target in the bounding box of that bone's rest vertices. Coordinates run from −0.5 to 0.5 around the box center in unturned model space. Refit and inspect after changes.

Each socket stores the joint, model-space point, radius, yaw and pitch in radians, then skinned primitive and vertex indices for the author check. The runtime transforms that point by the inverse bind matrix and attaches the mesh to the moving bone. The preview uses the same placement and its own copy of the skeleton. Regional colors tint the enamel and velvet without modifying the actor.

To rebuild the shared accessory library with Blender, keep the mesh origins on the stud and preserve the slot, item and material names.

```sh
blender -b -t 1 --python-exit-code 1 -P tools/gallery/road-gear.py -- site/fight/assets/road-gear.glb
```
