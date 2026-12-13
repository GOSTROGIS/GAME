# Sable Reach Bestiary Art

This directory contains the complete set of 21 canonical bestiary-family concept plates, plus one archived Glasswood alternate.

## Founding families

- Ashbound
- Cairn Beasts
- March Deserters
- Drowned Parish
- Reed Coven
- Kilnforged
- Glasswood Brood
- Hush Order
- Echo Choir
- Ossuary Vermin
- Bell Revenants
- Salt-Waste Pilgrims
- Veil-Coast Kin
- Shuttered Ward
- Charnel Measures
- Black Sluice
- Last Pest Cart
- Breath Tithe
- White Ague
- Pallid Root Communion
- Anchored Quarantine

## From art to a fight

The [founding art index](../art-index.json) records 178 individual masters and 11 transparent cutouts for these 21 families. The remaining 167 cutouts are separate work. The index marks runtime integration true and production assets false. Family plates guide visual development. They do not establish playability, physical GPU performance or production readiness.

The [frontier field guide](../../packages/content/src/frontier-bestiary.json) adds 58 creatures in 29 families. Their paintings use [frontier-art.json](frontier-art.json). The founding and frontier records have separate scopes. Check the [art roster](../ART_ROSTER.md) for the wider gallery.

1. Match the stable ID to the approved painting, provenance and encounter note. Batch 04 records the accepted White Ague repair. Use the [raster checks](../../tools/assets/README.md) for changes to the founding PNG collection.
2. Compare the painted anatomy with the front, rear, profile and combat views. Start with the [first](../../docs/BEAST-AUDIT-A.md) and [second](../../docs/BEAST-AUDIT-B.md) audit reports, then check the current [model revision](../../site/model-catalog/catalog.json) before repeating an older repair.
3. Follow the [sculpt and playback guide](../../tools/gallery/march-sculpt/README.md) for custom geometry, rigging and all six clips. Keep the face, paws, fins and attack cues readable from both sides.
4. Check the creature's anatomy in [stats](../../site/fight/stats.mjs), available skills in [disciplines](../../site/fight/disciplines.mjs) and protected details in [regional variants](../../docs/BEAST-VARIANTS.md). Test each side of the encounter in [Sill Yard](../../docs/SILL-YARD.md).
