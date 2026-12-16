# Atmosphere and camera implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A perspective follow camera and a region atmosphere system (sky, height fog, light shafts, water, wet and icy surfaces, weather, wind, ambient life, post-processing) with automatic quality tiers, proven on one sample room per region style.

**Architecture:** Rendering code lives in `site/fight/world/`. Logic that decides things (quality tier choice, wind, weather schedules) is kept in small pure functions with `node:test` coverage. Everything visual is built from three.js r160, the version the published Yard already loads. A lab page, `site/fight/lab/`, shows each region style with the Bell Warden and lets the quality tier be forced. Screenshots come from headless Chrome stepping the page clock.

**Tech stack:** three.js 0.160.0 (`three/addons` for EffectComposer, UnrealBloomPass, SMAAPass, OutputPass, Reflector, RoundedBoxGeometry, GLTFLoader), Node 22, `node:test`, headless Chrome.

**Spec:** `docs/superpowers/specs/2026-12-16-sill-yard-dungeons-design.md`, section 2 and the non-negotiable constraints.

## Global constraints

- No PS1/PS2 look, no jagged edges or blocky 90° geometry, blended edges, withered textures, strong contrast and gamma, no floating bits in the sky, no opaque background haze.
- Ground warnings render above weather and fog and are never reduced by quality tier. Hit flashes and the player ring are never reduced.
- Tier steps down when median frame time exceeds 18.5 ms and up when it stays below 12 ms, decided over the first 4 seconds and re-evaluated every 10 seconds with a 2-second hysteresis band. A locked tier is saved.
- Tier table: Ultra 60,000 particles, raymarched shafts, full-resolution planar reflection, 4096 two-cascade shadows, pixel ratio 2.0. High 25,000, reduced shafts, half-resolution reflection, 2048, 1.65. Medium 8,000, faked shafts, sky-only water, bloom and grade, 1024, 1.25. Low 2,000, no shafts, flat water tint, grade only, 1024 without soft filter, 1.0.
- Camera: perspective, 42° field of view, pitched 40° down for gameplay and 32° for entrances and boss reveals, 0.18 s follow smoothing.
- Existing duel and expedition tests stay green. Commit directly to `main`.

## File map

| File | Responsibility |
| --- | --- |
| `site/fight/world/quality.mjs` | Tier table and the frame-time governor. Pure. |
| `site/fight/world/wind.mjs` | Shared wind field: direction, strength, gust envelope at time t. Pure. |
| `site/fight/data/regions.json` | Region presets and the region-to-style map for all 22 regions. |
| `site/fight/world/presets.mjs` | Loads and validates presets, resolves a region to its style. |
| `site/fight/world/camera.mjs` | Perspective follow camera. |
| `site/fight/world/atmosphere/sky.mjs` | Gradient sky dome with sun or moon disc and horizon glow. |
| `site/fight/world/atmosphere/fog.mjs` | Height fog injected into three.js fog shader chunks. |
| `site/fight/world/atmosphere/weather.mjs` | GPU particles for rain, snow, blizzard, embers, salt dust, spores. |
| `site/fight/world/atmosphere/water.mjs` | Reflective water with procedural ripples, fresnel, foam, impact rings. |
| `site/fight/world/atmosphere/surface.mjs` | Wetness, frost and snow cover on standard materials. |
| `site/fight/world/atmosphere/life.mjs` | Moths, wisps, spores, crows as instanced glows and silhouettes. |
| `site/fight/world/atmosphere/post.mjs` | Composer: bloom, colour grade, vignette, grain, SMAA, light shafts. |
| `site/fight/world/rooms.mjs` | Soft-edged room shells and props per style, withered procedural textures. |
| `site/fight/world/atmosphere.mjs` | Builds a preset into a scene and applies a tier. |
| `site/fight/lab/index.html`, `lab.js` | Sample-room page with style and tier selectors. |
| `tools/gallery/test-world.mjs` | Tests for quality, wind and presets. |
| `tools/gallery/shoot-lab.mjs` | Headless Chrome screenshots of every style on Ultra and Low. |

## Tasks

### Task 1: Quality governor
- [x] Test: first decision after 4 s picks Ultra under 12 ms, High under 18.5 ms, Medium under 33 ms, Low above. Steps down one tier when a 10 s window median exceeds 18.5 ms, up one when below 12 ms, never twice inside the 2 s hysteresis band. A locked tier never changes.
- [x] Implement `tiers`, `createGovernor({locked})` with `sample(ms, now)` returning the current tier.
- [x] Commit.

### Task 2: Wind and presets
- [x] Test: `windAt(preset, t)` is deterministic, its strength stays within `[base, base + gust]`, and gusts recur every `gustPeriod`. Every region in the field journal resolves to a style. Every style preset has sky, fog, wind, weather, water, grade and life fields with numeric values in range.
- [x] Implement `wind.mjs`, `regions.json` (styles: bog, abbey, kiln, coast, salt, city), `presets.mjs`.
- [x] Commit.

### Task 3: Camera, sky, fog, post and the lab page
- [x] Lab page loads the Bell Warden, builds the coast room, follows it with the camera, runs the post stack and shows the chosen tier.
- [x] Screenshot Ultra and Low. Check: no jagged edges, fog thins with height, warnings visible.
- [x] Camera pitch decided: 40° gameplay, 32° reveals (owner delegated the choice).
- [x] Commit.

### Task 4: Weather and wind
- [x] Rain streaks with splashes, snow with accumulation, blizzard gust waves, embers with heat shimmer, salt dust and spores, all driven by the shared wind. Particle counts follow the tier table.
- [x] Screenshots per weather kind. Commit.

### Task 5: Water and surfaces
- [x] Reflective water by tier, ripple rings from footsteps and impacts, foam at the shore, wetness, frost and ice.
- [x] Screenshots. Commit.

### Task 6: Rooms, light shafts and ambient life for all six styles
- [x] Soft-edged shells and props per style, light shafts by tier, ambient life.
- [x] Screenshots of all six on Ultra and Low. Frame-time check: four fighters and heavy weather. Commit.
  Shafts: Ultra and High raymarch the sun's shadow map (48 and 20 steps) with a forward-scattering phase, lanterns add lit air; Medium draws beam meshes only for a sun above 25 degrees; Low has none.
  Frame-time check (2026-12-16, `BENCH=20 node tools/gallery/shoot-lab.mjs`, four fighters, Dunmire rain and Veil Coast Frontier snow) ran on the headless software renderer, so only the ratios mean anything: Ultra costs about 7 times Low, High about 5 times, Medium about 3 times. Absolute frame times need a check on a real GPU; the governor steps down when the median passes 18.5 ms.

### Task 6b: Canon region atmospheres
- [x] All 22 regions get a distinct look recorded in `docs/REGION-ATMOSPHERES.md`, which is canon.
- [x] Screenshot every region on Ultra and a sample on Low. Commit.

### Task 7: Publish
- [ ] Publish the lab page with the gallery so it is live on Pages. Commit.
