# Hearthmere 3D assets

The [runtime bridge](runtime/bridge/) contains 96 prototype GLBs for seven proof sites. Hearthmere uses 24 derivatives and the other six sites use 12 each. The [seed snapshot](seeds/slipcurve/) contains 24 representative GLBs. Each derivative has its own lineage, dimensions and geometry. The [bridge guide](../../tools/assets/slipcurve-bridge/README.md) explains capture and regeneration.

## Choose the right delivery path

| Work | Authoritative records | Check from the repository root |
| --- | --- | --- |
| World asset recipes and production targets | [Hearthmere manifest](../../packages/content/manifests/hearthmere.assets.json) and [licenses](../../packages/content/manifests/hearthmere.licenses.json) | `node tools/assets/validate.mjs` |
| Prototype scenery and site dependencies | [Bridge runtime](../../packages/content/manifests/sable-reach.bridge-runtime.json) and [lineage](../../packages/content/manifests/sable-reach.bridge-lineage.json) | `pnpm bridge:runtime:check` with hydrated GLBs |
| Character and creature rigs | [Pinned catalog](../../site/model-catalog/catalog.json) and the corresponding model archive on `actor-production` | [Blender, animation and publication checks](../../tools/gallery/march-sculpt/README.md) |

Run `node tools/assets/validate.mjs --strict-production` to test release readiness. The gate fails while records remain at `prototype_geometry`. Inspect runtime bytes, hashes, source rights, LODs, sockets, morphs, clips and budgets before promoting a record. A playable Sill Yard clip has its own review and does not change a world recipe's production status.

Identity-defining characters, architecture, symbols, equipment and narrative props must remain original. Record the creator, license, URL, retrieval date, hash and modifications of any new CC0 foundation in the appropriate source record.
