# World-content validation

## Pick the gate for the changed files

Run commands from the repository root.

| Changed files | First check | Follow-up |
| --- | --- | --- |
| Repository READMEs | `node tools/assets/check-readmes.mjs` | Check local links, direct script paths, root and filtered package scripts, Yard IDs and model links. Exercise the commands and check external destinations separately. |
| Hearthmere recipes, delivery and rights | `node tools/assets/validate.mjs` | `node tests/assets3d.mjs` and the release gate below |
| Indexed founding character and creature PNGs | `pnpm test:raster-art:metadata` | Hydrate the PNGs and run `pnpm test:raster-art` for full byte checks. |
| World plates, spatial packets and quest projections | [World guide](../../assets/world/README.md) | `pnpm test:world-spatial` |
| Slipcurve seeds and derived scenery | [Bridge guide](slipcurve-bridge/README.md) | `pnpm test:bridge:metadata` or the hydrated `pnpm test:bridge` |
| Gallery portraits, rigs and fight clips | [Review and publication](../gallery/march-sculpt/README.md) | `pnpm build:gallery` followed by `pnpm test:gallery` |

The [art roster](../../assets/ART_ROSTER.md) distinguishes the founding index from later gallery collections. Choose the gate that owns the changed path. A passing manifest check alone cannot confirm pose quality or playability.

## World contracts


The world-content validator has no third-party runtime dependencies and is safe to run before
the client/server workspaces are installed.

```powershell
node tools/assets/validate.mjs
node tools/assets/summary.mjs
node tests/assets3d.mjs
```

Use `--json` on either tool for CI output. `validate.mjs` also accepts `--root`,
`--assets`, `--licenses`, and `--scene`; override paths are resolved from the
selected workspace root.

The normal gate permits assets explicitly marked `prototype_geometry`, emits a
warning with their count, and still enforces their generator, provenance,
budgets, LODs, targets, scene references, navigation, and phases. The final art
gate is deliberately stricter:

```powershell
node tools/assets/validate.mjs --strict-production
```

That command fails until every catalogue record is `production_ready`, uses file
delivery, has a workspace-confined runtime path and SHA-256 hash, and the file is
present. It prevents a graybox count or screenshot from being used as evidence
that production assets exist.

The historical LFS repair catalogue is independently checked without contacting
the remote store:

```powershell
node tools/assets/validate-lfs-forward-repair.mjs
node tools/assets/validate-lfs-forward-repair.mjs --require-resolved
```

The normal command proves that every tracked historical pointer has an exact OID,
byte count, recovery state, and forward action in the manifest. The release form
also fails on every unresolved payload. A rebuilt file may replace an active
catalogue reference only under a new version and OID; it must never be relabeled
as one of the historical hashes.

Validation failure codes are stable enough for CI filtering: `duplicate_id`,
`triangle_budget`, `texture_budget`, `missing_provenance`,
`incomplete_external_provenance`, `missing_asset`, `unknown_phase`,
`exclusive_phase_conflict`, `legacy_mapping`, `disconnected_navigation`, and
`production_gate` cover the primary adversarial gates.

## Character and bestiary raster validation

The generated character and bestiary PNGs have a separate path-specific gate:

```powershell
node tools/assets/validate-raster-art.mjs
node tools/assets/validate-raster-art.mjs --strict-provenance
node tools/assets/validate-raster-art.mjs --metadata-only --strict-provenance
node tools/assets/validate-raster-art.mjs --strict-provenance --changed-since HEAD~1
node tools/assets/validate-concept-art-privacy.mjs
node tests/raster-art-validator.mjs
```

The normal gate enforces safe canonical paths, PNG structure and chunk CRCs, raster budgets, genuine cutout alpha, opaque masters, transparent corners, index coverage, hash mismatches, and stale/orphan records. Text, compressed-text, international-text, EXIF, and C2PA/JUMBF content-credential (`caBX`) chunks are rejected so published PNGs cannot carry hidden free-form provenance or provider-scoped identifiers. Published provenance JSON rejects execution IDs, external URLs, email addresses, and workstation paths.

Incomplete metadata from recovered legacy batches is reported as a warning. Use `--strict-provenance` before increasing any completion count; it upgrades missing hash, byte, dimension, color-space, alpha-policy, rights, content-hash lineage, prompt-direction, and maturity evidence to errors. `--metadata-only` checks the complete index and provenance catalog without opening PNG payloads. `--changed-since` accepts a Git base ref (or `RASTER_ART_BASE_SHA`) and opens only PNGs added or modified since that ref. Hash or dimension mismatches always fail when a payload is inspected. The example uses the previous commit. Substitute the actual comparison base for a longer change set.

The concept-art privacy command also scans the published prompt and design-review
surfaces for provider execution IDs, Drive links, signed URL material, email
addresses, and workstation paths. Content hashes and repository-relative paths
remain the only accepted public lineage identifiers.
