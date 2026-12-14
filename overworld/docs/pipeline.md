# Production Pipeline — SlipCurve GIS → Digital Twin → Blender → Web

> Honest-state document: a step is only claimed working when checked in code
> or run end-to-end. Verified 2026-12-13 against SLIPCURVE main @ `3da8681`
> (read as plain text; SlipCurve code is not edited from this lane).

## Headline

There is **no "extract 3D basemap" button in SlipCurve GIS**. The eight 3D
basemaps render (I3S scene layers, fill-extrusion) but never export, and Esri
content is licence-bound reference material — never publishable game
geometry. The proven real-place → game-world route already in the connected
repos is the **format-4 world**: a producer script builds 1 km tiles
(101×101 terrain grid @ 10 m, int16-decimetre locals, 10×10 packs, 14
sections — buildings with heights/flags, roads, rail, water, landuse,
waterways, landcover, trees, places, …) with a `world.json` carrying
attribution/tables/counts; SlipCurve's digital twin already streams those
tiles and builds vertex-coloured Three.js meshes (terrain, extruded
buildings, road ribbons; East +X, north −Z, Y up). This overworld
**generalizes that format** instead of inventing a new one.

## Verified routes

1. **Format-4 producer** (private CONSULTING, Metro-Vancouver-specific):
   `scripts/ca/bc/metro-vancouver/build-game-world.py` + independent decoder
   `check-game-world.py`. Inputs: Overture/OSM, LiDAR DSM−DTM heights,
   CanElevation DTM, ABMS, ParcelMap BC, municipal data. EPSG:3157.
   Its existing pack must **not** be republished here without a licence
   audit — inputs include private/restricted captures.
2. **Digital-twin web runtime** (private SLIPCURVE):
   `modules/digital-twin/digital-twin-world.js` (reader),
   `digital-twin-game-geometry.js` (`tileMesh` → Three.js buffers),
   `digital-twin-streaming.js` (1 km tile streaming). Caveat: the reader
   decodes only sections 1,2,3,4,5,9,13 — trees/places/furniture/barriers
   are skipped today; forest rendering needs a section-11 decoder +
   instancing.
3. **3D basemaps render, never extract**: `modules/gis/gis-basemaps.js`,
   `gis-scene.js`, `gis-scene-i3s.js` (only 3DObject/Point I3S layers
   render; Building/IntegratedMesh/PointCloud have no renderer).
4. **Scene terrain = user GeoTIFF only** (`gis-scene-terrain.mjs`, ≤64 MiB);
   no built-in DEM service in the 3D view.
5. **Funnel = discovery + GeoJSON delivery**:
   `modules/gis/originals/originals-funnel.js` reads the slipcurve-samples
   catalogue (`catalog-map.json.gz`), kinds geojson/csv-points/
   arcgis-feature/arcgis-map/wms/geojson-shards, caps 64 MB/layer +
   250 k features, full per-source licence/attribution/provenance fields.
   `distributionRestricted` entries are never mirrored publicly. GIS export
   ceiling is GeoJSON/CSV; glTF exists only in Drawings asset export — no
   GIS→glTF/OBJ/Blender bridge.
6. **GAME anchors**: SlipCurve seed catalogue in GAME
   (`packages/content/manifests/slipcurve-seeds/`, 1,087 records, 214
   accepted, Z-up→Y-up contract); Sable Reach atlas is fictional modeled
   geography, not a real extraction.

## Exact gaps

- **Blender is not installed on this VM** and nothing integrates with it.
  Adopting it is a visible decision (disk, no cost); interchange would be
  glTF per landmark/settlement kit against the tile-local metre frame.
  Until then procedural massing (footprints + heights) is the ceiling —
  sufficient for the proof region.
- No basemap extraction; no built-in DEM; format-4 producer is
  single-region with EPSG:3157 hardcoded in reader validation.
- Web twin skips tree/place sections; no LOD/navmesh export.
- Funnel caps make it a discovery/small-extract front end, not a
  region-scale geometry pipe — region builds read sources directly.

## Integration contract

```
Funnel catalogue (discovery + provenance; reject distributionRestricted)
  └─ normalized interchange: GeoJSON (EPSG:4326) + GeoTIFF heightfield
       + region.json manifest (per-layer source/licence/attribution/sha256)
       └─ generalized format-4/5 tile packs (any UTM CRS; sections ≥15 for
          forest stands / dungeon mouths / faction territory; public packs
          exclude utilities, parcels, restricted data)
            └─ optional Blender refinement via glTF (needs install decision)
                 └─ Three.js runtime streaming packs, on-map attribution
```

Rules: heights carry source flags (measured / published / floors-derived /
estimated / unknown — never silently guessed); a pack without attribution
does not publish; atlas and 3D region read the same `region.json` + world
graph so faction data and GIS skeleton cannot drift apart.

**Proof region:** built from public sources only (OSM/Overture +
CanElevation/SRTM), packed generalized-format — Metro Vancouver remains the
reference implementation and QA comparison, not the published proof.
