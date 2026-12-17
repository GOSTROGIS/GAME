# World keyframe manifest

## Environment handoff

Use these paintings to guide silhouette, lighting and material choices. For the open world, match territory and site IDs in the [content package](../../packages/content/README.md). Check atlas placement separately from site-local drawings. For dungeon entries, routes and encounters in the Yard, consult [expeditions](../../docs/YARD-EXPEDITIONS.md). Keep a region's faction, leader and creature variants consistent with its [register](../../packages/content/src/faction-registers.json) and [bestiary](../bestiary/README.md).

Run `pnpm test:world-spatial` from the repository root for spatial and quest projection changes. Use the [bridge asset workflow](../3d/README.md) for generated scenery. A keyframe can establish the art direction while collision, navigation, placement and combat still require their own checks.


These images are owner-authorized original project environment references. The public record is intentionally limited to repository-relative paths, content hashes, dimensions, prompt hashes when available, generic tool/mode, rights, approval, and maturity. Runtime metadata, hashes, regional kit IDs, and approval states live in `src/data/worldAssets.js`.

## Technical topology references

`technical/veil-coast-gloamharbor-tide-refuge-blueprint-v14.png` and its exact source contract, `technical/veil-coast-gloamharbor-tide-refuge-topology-v14.json`, are an independently reviewed two-dimensional blockout reference for Gloamharbor's tide-refuge precinct. The reference fixes five-cell adjacency, four internal openings, two exterior doors, a continuous step-free bell route, a separate right boardwalk, roof/canopy coverage, and two distinct utility chains.

This technical reference is not an environment keyframe, mood reference, surveyed/GIS plan, CAD or structural drawing, construction specification, accessibility-code certification, runtime layout, collision/navmesh source, gameplay authority, 3D model, or production-ready asset. Every JSON x/y value is a diagram pixel, never a world meter. Its atlas coordinate and final construction dimensions remain unresolved. The generated atmospheric Veil image and all Mirror-Salt candidates remain outside the accepted public set.

## Reviewed machine spatial references

`spatial/world-spatial-wave-02-v9.annex.json` is an independently reviewed, noncanonical six-site blockout reference for Claude Design. The published privacy-redacted derivative is 49,416,945 bytes with SHA-256 `4ddba07f2e7c74700d021421cbc20dd0ee27e9ccef730e9258fb6cfaebb3ffe4`; its review, source-to-public hash binding, 39-field locator-only redaction delta, and maturity record are in `spatial/world-spatial-wave-02-v9.provenance.json`.

The packet deepens Gloamharbor, Sluice Chapel, Pale Measure, Anchor Field, Smothered Kiln, and White Meridian with nine site-local frames, 12 structures, 67 rooms, 28 habitat placements, 24 localized hazards, 64 utility networks, 69 service profiles, 62 safe cells, 36 vertical-access systems, 36 independent emergency stairs, and three quest crosswalks. A reviewed surgical repair closes all 144 station contacts; it changes 24 allowlisted polygon roots across 12 transitions and introduces no atlas coordinates.

Coordinates inside this packet are fictional site-local meters. They are not canonical atlas placement, and they must never be scaled or aligned to the Gloamharbor topology JSON, whose coordinates are diagram pixels. The packet is not an environment keyframe, accepted concept art, production geometry, runtime navigation/collision/streaming evidence, or final structural, accessibility, fire, geotechnical, code, or construction engineering.

`spatial/wave-03a/warden-reed.site.json` is the first Wave 03A machine-readable site-local candidate. It binds `site.warden-reed`, `warden_reed_four_bank_visibility`, and `regional_the_fog_came_to_collect_our_outlines` to the accepted atlas and Wave 04 contracts by repository ID and content hash rather than copying or mutating their authority. The candidate defines two structures, 12 rooms, 15 thresholds, two independent egress paths, six utility systems, five hazards, four habitat placements, eight activity routes, four daily phases, and four quest-objective crosswalks. The exchange and service-house concepts below give visual identity to the same subject without becoming geometric proof.

Wave 03A is an independently reviewed noncanonical machine reference. Its site-local fictional meters are relocatable and are not atlas coordinates. Independent review verified its exact source-anchor bindings, route orientation, phase-aware utility maintenance, phase-aware hazard escape, objective-route availability, dual 2.2-meter egress claims, publication hashes, and adversarial rejection gates; it did not convert the reference into accepted GIS placement, a surveyed plan, construction or engineering guidance, accessibility- or fire-code certification, runtime navigation/collision/streaming evidence, production geometry, a release authorization, or permission to alter upstream quest and atlas contracts.

`spatial/wave-03b/hollow-abbey.site.json` is the independently reviewed Wave 03B site-local reference for `site.hollow-abbey`. Its three zones contain 45 spaces, 48 nodes (47 traversable and one external-overlay proxy), 60 bidirectional links and 120 derived directed arcs, six safe cells, six state machines, four activity phases, five hydrology systems, seven habitat placements, 13 actor slots, three encounter slots, 15 route programs, two overlay bindings (one local stateful cell and one accepted external-graph reference), three quest bindings with 15 objectives, and 15 source bindings. The external-graph reference preserves accepted cause-frame authority without copying it into the candidate geometry.

`spatial/wave-03c/hearthmere.site.json` is the independently reviewed Wave 03C site-local reference for `site.hearthmere` and `environment.hearthmere-hold-civic-spring-spine`. Its four zones contain 32 spaces, 37 nodes (35 traversable and two external-overlay proxies), 41 bidirectional links and 82 derived directed arcs, six safe cells, 11 state machines, five activity phases, six hydrology systems, 11 habitat placements, 26 actor slots, four encounter slots, 21 route programs, ten overlay bindings (eight local stateful cells and two accepted external-graph references), ten quest bindings with 35 objectives, and 28 source bindings. It connects the inhabited civic spine to clean-water and runoff systems, resident schedules, habitat exclusions, encounter envelopes, and quest routes while leaving the accepted environment concept as visual direction rather than geometric proof.

Waves 03B and 03C use relocatable site-local fictional meters and remain subordinate to canonical identities, route order, quest state, and atlas anchors. Their review status does not make them canonical or surveyed placement, atlas exports, runtime navigation/collision/streaming sources, construction or engineering guidance, production geometry, static or animated models, production assets, integration authorization, or release-ready content.

## Generation mode

- Generic mode: new image generation for Hearthmere, Dunmire, and Hollow Abbey.
- Generic revision mode: precise reference edit for the accepted Cinderward, Graven March, and Cathedral images.
- Generic reference-guided mode: new image generation for the Warden Reed four-bank exterior and occupied stilt-service-house interior, using accepted repository images only for same-world material and identity continuity.
- Generic reference-guided revision mode: targeted revisions for the Hollow Abbey west arrival, player-height Mute Nave route read, Rain Court work nexus, Foundry operational chain, Cairnmarket grave-root orchard, and Bellwater mobile-service corridor, with accepted repository art or private superseded revisions as tightly bounded visual inputs.
- Shared art direction: production environment concept, readable third-person action-RPG traversal and combat routes, grounded dark fantasy materials, cold desaturated atmosphere with restrained warm accents, no logos, captions, UI, or watermarks.

All fifteen accepted world concepts are direction and blockout references. The five regional references are also used as legacy 2D runtime backdrops; the Cathedral, both Warden Reed concepts, the Hearthmere Civic Spring Spine, the Cairnmarket Grave-Root Orchard, the Bellwater Mobile-Service Corridor, and all four supplemental Hollow Abbey concepts remain direction-only. The separate Veil technical reference is topology-only, and the Wave 03 machine references remain independently reviewed and noncanonical. None claims final coordinates, collision, navigation, meshes, animation, LOD, construction validity, or production readiness.

Public art provenance is split by release scope: `world-environments.current.batch-01.provenance.json` covers Graven March and the Cathedral; `world-environments.current.batch-02.provenance.json` binds the four legacy keyframes and both Warden Reed concepts; `world-environments.current.batch-03.provenance.json` binds the first two supplemental Hollow Abbey concepts; `world-environments.current.batch-04a.provenance.json` binds the Rain Court work nexus; `world-environments.current.batch-04b.provenance.json` binds the Foundry operational chain; `world-environments.current.batch-05.provenance.json` binds the inhabited Hearthmere Civic Spring Spine; `world-environments.current.batch-06.provenance.json` binds the Cairnmarket Grave-Root Orchard; and `world-environments.current.batch-07.provenance.json` binds the Bellwater Mobile-Service Corridor Four-Corner Transfer. Exact accepted prompt bodies are content-addressed in their matching prompt packets; no execution locator, superseded private input locator, or private session metadata is published.

## Prompt records

### `hearthmere-hold.png`

SHA-256 `7f17a219ef090f7d3c20e22ab24275a9c39483c4d3c89a8297ef4ef006258b3c`; 1672×941; approved regional direction.

Stylized production environment reference for Hearthmere Hold: the last warm-spring refuge, wet slate streets, banked braziers, clay name tablets, a repaired palisade and bell tower, with layered routes readable for level design. Cold rainy blue dusk contrasted by ember warmth; 16:9; no text, labels, interface, or watermark.

### `hearthmere-civic-spring-spine-v1.png`

SHA-256 `d8f74db7b7bb138475b15d64d0ee86f779804bafa6b6054afbc0adb46e310a79`; 1536×1024; prompt SHA-256 `ea8266cdf3984dee3a11da727515d69ae1f5287575780243f46ea17a791c639e`; two independent visual passes plus coordinator verification; approved supplemental site-civic direction.

Player-height inhabited baseline for `site.hearthmere`: exactly eight ordinary residents work around one open timber bell tower, one public square, and one masonry spring arch. A broad civic spine, a spring-side handcart path, and a threshold shortcut reconnect visibly; the working spring remains separate from roof runoff, while the ledger desk, clay-name rack, brazier, rain chains, barrels, awning, bench, herb frame, polearm rest, chained vessel, repairs, and wet slate establish daily civic use and scale. Approval covers composition, counts, route roles, working-artifact readability, material continuity, framing, and forbidden-content direction only. Exact atlas or GIS placement, boundaries, dimensions, topology, hydrology capacity, structure, construction, accessibility, fire code, collision, navigation, streaming, runtime integration, static or animated scene readiness, and production geometry remain illustrative and unapproved.

### `dunmire-causeway.png`

SHA-256 `f5f7d5c22da1cb175bfc9da6777ba05c9092f60d6c813b92c4c46b6633f99702`; 1672×941; approved regional direction.

Stylized production environment reference for the Dunmire Causeway over a drowned parish: broken raised road, submerged rooftops and vestry, blackwater, reeds, salt shelves, guide lanterns, ambush pockets, gathering routes, and a clear distant landmark. Teal-gray marsh atmosphere; 16:9; no text, labels, interface, or watermark.

### `cinderward-foundry.png`

SHA-256 `37de3ab742e5368998d6a215ebaa4b96fccfe1d15aeb73e02e5a8b4936c077fa`; 1672×941; approved regional direction.

Stylized production environment reference for a breathing royal bell-metal foundry overtaken by glasswood: furnace arena, slag canals, chain lifts, gantries, cisterns, mining routes, and readable shortcut loops. Ash blue and furnace orange; 16:9; no text, labels, interface, or watermark. Final edit removed every overlay, inset diagram, label, arrow, border, and text while preserving the environment.

### `hollow-abbey-nave.png`

SHA-256 `d79488872142049443b55ef98532470d632dba9bd9ae5e90ba02bd8403e7bc3b`; 1672×941; approved regional direction.

Stylized production environment reference for Hollow Abbey's Mute Nave: tongueless saint carvings, rain falling through the roof, resonant burial urns, side aisles, upper traversal, a crypt route, and eclipse light. Readable encounter lanes; 16:9; no text, labels, interface, or watermark.

### `graven-march-black-pine-occlusion-basin-v5.png`

SHA-256 `8b756803451bbd6893c445a36303c9a7b0b4c0736b98c0d64e4204f777ab9b76`; 1536×1024; prompt SHA-256 `f25da864676be53b357135c8b9fc2ecd153352244745c97ced067d32c04fbb0a`; two independent passes; approved regional quest-location direction.

Black-pine winter basin for `regional_cairns_keep_winter`: twelve dormant cairn bodies in four groups, three failed dens, five occlusion bands, one closed public road, and a readable trade detour. It directs basin topology, ecological absence, winter access, and Cairn Beast habitat without fixing an atlas coordinate, and it is the Graven March's legacy 2D runtime backdrop.

### `cairnmarket-grave-root-orchard-civic-system-v1.png`

SHA-256 `6f73cc5e847b9b67be7ae7eea2407fed48b9192d81b87a786447497cf4d54667`; 1536×1024; prompt SHA-256 `c67a7666a6f491e7efee890fa7b9d738a39b7c453aa0d346abd718a1543ce849`; two independent visual passes plus coordinator verification; approved supplemental site-quest interior direction.

Maintained subterranean civic system for `regional_the_graves_grew_upward`: four suspended root-route bays and four rigid memorial-cloth Funeral Kites carry the recognition grammar, while one heavy inward fold stops only its paired bay. Three bays continue operating around a separate food wash, mortuary work area, maintained memorial fallow, two manual hoists, two collapse refuges, and two exterior egresses. Approval covers visual composition, exact creature and route-state counts, civic separation, material continuity, framing, and forbidden-content direction only. It does not establish atlas or GIS placement, dimensions, topology, drainage or sanitation capacity, structure, construction, collision, navigation, runtime integration, creature concept acceptance, static or animated scene readiness, production geometry, or production-asset status.

### `bellwater-mobile-service-corridor-four-corner-transfer-v2.png`

SHA-256 `2f2fa3d2248bf12f673d3929894b7f544792d8ff805cbf99909d189272838871`; 1536×1024; prompt SHA-256 `567b100d8611e5aaeb9b7c5c17501dc20a4a2622fd5c147b6b4a53517fa5f010`; two independent visual passes plus coordinator verification; approved supplemental site-quest exterior direction.

Mobile-service corridor for `relic_the_acre_crossed_a_border`: one isolated exhausted-soil Acre stands on exactly four separated corner supports while a wheeled manual gantry raises only its right-front support above one dry-stone seed pad. Five distinct service lines remain countable on the protected rack; only the school rope is visibly disconnected, slack, and capped, matching a reduced but operating school station while water, fire, burial, and tax service remain active and separate. Readable left and right road egress, convoy and pack movement, sparse black-pine enclosure, and cold wet slate-and-pine materials establish the Bellwater exterior. Approval covers visual direction only; exact atlas or GIS placement, dimensions, topology, utility routing or capacity, structure, construction, collision, navigation, streaming, runtime or simulation behavior, models, rigs, animation, VFX, static or animated scene readiness, production geometry, and production-asset status remain illustrative and unapproved.

### `cathedral-six-rehearsed-dawns-v2.png`

SHA-256 `5c2ab84059a4e62234f5c63fdfaffa9eb226ebe1d3ea11d53a2dea26cd11221c`; 1536×1024; prompt SHA-256 `14ff3a3f05e2a2963e48ce7ecc4e5acb8a718dcb7606b7646884df9221a32913`; two independent passes; approved quest-location direction.

Lucent doctrinal interior for `faction_heresy_gentle_horizon`: six materially different refusal bays, Liora's central pressure vessel, a canopy of hands arrested one finger-width above it, restrained ivory/gold material law, and a dark service-release route. It does not replace the Hollow Abbey regional keyframe.

### `warden-reed-four-bank-visibility-exterior-v1.png`

SHA-256 `52d94e5252c7f4935772daaa970b58668ea82746491a969d0cad616403eaf17e`; 1536×1024; two independent visual passes; approved site quest-location exterior direction.

Fog-fall exterior for `regional_the_fog_came_to_collect_our_outlines`: four inhabited banks around blackwater channels, an oak-and-reed causeway, separate cable-ferry and boat return, a raised clear refuge, occupied wetland utilities, high-rope signals, and a low civic escrow frame standing on exactly four structural legs. The image fixes art language and landmark hierarchy, not GIS placement or blockout geometry.

### `warden-reed-stilt-service-house-interior-v1.png`

SHA-256 `5494c36be429b7a76b2f2857059cce8a28a495fa23bc27a2e405adf950037089`; 1536×1024; two independent visual passes; approved site service-house interior direction.

Occupied Warden Reed service-house interior for `regional_the_fog_came_to_collect_our_outlines`: wet mud entry, family room, raised cistern loft, independent causeway and boat exits, reed-work balcony, screened ledger work, accountable water/heat/waste/light systems, and ordinary residents continuing work through fog-fall. It directs materials, occupancy, route legibility, and utility storytelling without certifying dimensions, egress, construction, runtime systems, or production geometry.

### `hollow-abbey-processional-west-arrival-v1.png`

SHA-256 `e10cf6c4e1469d23f49f0fc38ebb49d0dad51f490b1f8bf23c1c2e82ced72e29`; 1536×1024; prompt SHA-256 `4229aa8e863a160b9bb4cfb871ddce757b7ff8ca55bfe4ab55a55deb21664298`; two independent visual passes; approved supplemental site-arrival direction.

West Processional Steps arrival for `main_a_litany_unspoken`: a central stair establishes the Gate of Exact Words as the primary threshold, an optional high-shelf route remains fully framed and visibly rejoins, and a lower limestone route continues toward Salt Watch. The image fixes route hierarchy, rain-wet karst material language, and landmark readability only. Facade massing, the circular rose ornament, tower count, stair geometry, lamp placement, dimensions, and proportions remain exploratory. Any visible water is rain sheen or local runoff; it is not `stream.abbey-sink`, and the off-site sink bridge is not depicted.

### `hollow-abbey-mute-nave-route-read-v1.png`

SHA-256 `2e5582779702fed33fef3ee092f109a0c39403431752f11c22bbad95b7288826`; 1536×1024; prompt SHA-256 `436ea290791c6001a7c2a709d3e0abf07e46bf7520ff0127ced7010a00b188fb`; two independent visual passes; approved supplemental site-interior direction.

Off-axis, player-height Mute Nave circulation study for `main_a_litany_unspoken`: a central quest spine, lateral aisle loops, an upper-cloister ascent and separated return, deliberate urn-field edge occlusion, combat recovery space, and a materially black crypt descent. It complements rather than replaces `hollow-abbey-nave.png`. The stairs, pits, radial inlay, exact room graph, proportions, and dimensions are illustrative; no visible sculpture establishes a named person or creature anatomy, and no hydraulic connection to Abbey Sink is implied.

### `hollow-abbey-rain-court-work-nexus-v1.png`

SHA-256 `a5e5ae1dfe2ec15a7f17f649356404f4f276ba8db89bcdd07bc2273cd555b074`; 1536×1024; prompt SHA-256 `2f5f5b0207448f1c253c5fa240094798fd0511233e06e695bb0638bdf5718c9c`; two independent visual passes; approved supplemental site-court direction.

Player-height Rain Court work nexus for `main_a_litany_unspoken`: a deep Gate of Exact Words volume, a clear party-regroup floor, four materially distinct destinations, one laterally staged Gatewarden Nhal with rain traversing the absence, shallow local karst drainage, and visible maintenance evidence. Approval covers composition, route hierarchy, Nhal staging and supernatural rain cue, local water language, and material continuity only. Architecture, measurements, GIS placement, drainage behavior, collision, final Nhal construction and VFX, runtime integration, and production geometry remain illustrative and unapproved.

### `hollow-abbey-foundry-operational-chain-v1.png`

SHA-256 `a4b6c7ee808befc1ac6b1adfefa1a801c4e5d5fe48e71e42e1820c789a48b1bc`; 1536×1024; prompt SHA-256 `edc49b7f065a5ef4ec45a9976e8120c3b6ba238f59e7d76f18ffa294cb121ec6`; three independent visual passes; approved supplemental site-foundry direction.

Player-height Foundry of Borrowed Quiet operational study for `profession_bell_paid_in_silence`: the F01–F08 work sequence, seven simultaneously legible non-musical silence rooms, deaf-worker blackwater ripple sightline, funeral route clear of the molten floor, worker carrying and egress clearance, and a rain-open casting lantern with exactly seven suspended acoustic baffles. Approval covers the documented operational read, silhouettes, material continuity, repair, weathering, framing, and forbidden-content direction only. Exact geometry or adjacency, measurements, GIS or atlas placement, hydrology behavior or capacity, furnace or quench safety, structure, construction, collision, navigation, lighting or VFX implementation, runtime integration, static or animated scene readiness, and production geometry remain illustrative and unapproved.

### `cinderward-foundry-draft.png`

Rejected source draft retained for provenance. It contains unwanted presentation overlays and is superseded by `cinderward-foundry.png`; do not ship or use as the art-direction source.
