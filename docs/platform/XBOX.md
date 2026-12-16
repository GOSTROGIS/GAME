# The Hollow March on Xbox

Research date: 16 December 2026. Sources are listed at the end. Claims marked "secondary" come from press or third-party write-ups that quote Microsoft, not from Microsoft directly. Anything Microsoft keeps behind the NDA (exact Series S memory budget, dev kit price for your account, royalty terms) is marked as an open question.

## Summary

**Verdict on the JavaScript and WebGL path: not viable for a retail Xbox Series X|S release.** There is no officially supported way in 2026 to ship the current three.js build as a console game.

- Console games must be built with the Microsoft GDK, render through Direct3D 12.x (D3D11.x is not supported on console), and run without a JIT compiler. A browser engine, WebGL and a JIT JavaScript engine are all missing from that environment.
- WebView2 (Chromium) does exist on Xbox, but only inside UWP apps. Microsoft's Xbox docs state that UWP based games are no longer accepted in the Xbox Store and point games to ID@Xbox. UWP titles also get far smaller budgets (apps: 1 GB of memory and a shared slice of up to 45 percent of the GPU).
- Babylon Native, the closest "same JavaScript, native renderer" runtime, lists no Xbox target. Its maintainers said in 2024 that they did not know of anyone who had even compiled it for Xbox.
- The well-known precedent points the same way. Vampire Survivors started as a Phaser (JavaScript) browser game and was rebuilt in Unity to ship on Xbox and Game Pass in November 2022.

**Recommended route:**

1. **Now:** ship on Steam with the web build in a desktop wrapper. Keep the game rules in the pure `site/fight/sim/` modules and make the design changes in this document, so the game is controller-first, 10-foot readable, save-agnostic and asset-packaged from day one.
2. **Apply to ID@Xbox early** (free) with a Steam trailer and a playable build. This starts the NDA, concept review and agreements, which take weeks.
3. **Port the client to an engine with an official Xbox route.** The best fit for a solo developer is **Godot 4**: the Godot Foundation took over the W4 Games console ports in December 2026 and plans to give them free to licensed developers in 2027, and Microsoft already publishes an Xbox Godot sample for Xbox on PC. **Unity** is the lower-risk, fully proven alternative (official Microsoft GDK packages for PC, Series X|S and Xbox One today), at the cost of a Unity licence and C#.
4. **Use Xbox on PC (Microsoft Store, GDK) as the stepping stone** to prove Xbox services, saves and certification habits on hardware you already own before any dev kit arrives.

Honest feasibility: a console release is realistic for a solo developer only as a port to an engine, scheduled after the Steam launch. Budget roughly a year of part-time work for the client port, plus the dev kit and certification passes. The deterministic sim, the content data and the rigs carry over. The renderer, the HTML UI and the browser plumbing do not.

## ID@Xbox application steps and costs

### Who qualifies

- Any independent developer or publisher, including a solo developer. Microsoft says "Whether you're a solo developer or a large publishing studio". Canada is not excluded.
- The application asks for a **registered business number (such as a tax ID)**, the legal business name, whether you act as developer, publisher or both, and studio presence (website, public trailers). A DUNS number speeds up verification but is optional.
- Every game needs **concept approval** before it can ship on Xbox console or Xbox on PC with Xbox services.

### Steps

1. Create a **new personal Microsoft account** used only for publishing (Microsoft asks for a fresh one, with two-factor turned on).
2. Register as an Xbox partner in the Xbox Onboarding Hub, choose ID@Xbox, enter contact and studio details, submit. The mutual **NDA** arrives by email, usually within 20 minutes, up to 3 business days.
3. Enroll in **Microsoft Partner Center** (accept the App Developer Agreement) and pass account verification.
4. Fill in the **Game Information Form** (the concept submission: pitch, genre, platforms, target date, team, links, trailer). Concepts are reviewed each business day, typically 10 to 15 business days, up to about three weeks (secondary, quoting Microsoft).
5. Sign the **Title Licensing Agreement** and the **GDK License Agreement** (up to 10 business days if flagged for policy review, secondary).
6. Complete supplier setup and open the **Entertainment Developer Store (EDS)** account to order dev kits (about a week, secondary).
7. Build, configure the product in Partner Center (Title ID, Store ID, services, age rating), submit to certification.

You can start using the GDK with limited Xbox services in a sandbox before concept approval. Achievements and some services stay locked until approval.

### What to submit (pitch package)

- A 60 to 90 second gameplay trailer and a short pitch: seeded dungeon floors, real-time party combat, hub and node map, online co-op.
- Platform plan: Steam first, then Xbox on PC and Xbox Series X|S, with intended Xbox features (achievements, cloud saves, co-op).
- Team: solo developer, tools used, any collaborators or contractors.
- Release window and current build status. A Steam page with wishlists is useful evidence.

### Costs

| Item | Cost | Source |
|---|---|---|
| Xbox partner registration and ID@Xbox application | Free | Microsoft onboarding docs and FAQ |
| Certification, publishing, updates | Free ("no fees to apply, to submit a game to certification, publish, or update") | Xbox Developer Programs FAQ |
| Partner Center access | "very modest one-time cost" may apply | Xbox Developer Programs FAQ |
| Age rating (IARC, digital only) | Free, questionnaire inside Partner Center | Microsoft age ratings docs, IARC FAQ |
| Dev kit | Not published by Microsoft. Press reported the standard Xbox dev kit rose from 1,500 to 2,000 USD in October 2025. Kits are ordered through EDS after concept approval | Secondary (Engadget via trapster.gg) |
| Optional pre-certification | Paid service, per platform, optional | docs.xbox.com certification paid services |
| PlayFab | A PlayFab service tier is included at no extra cost for titles publishing to Xbox | Xbox Developer Programs page |
| Engine | Godot: free (console templates free from 2027 for licensed devs). Unity: console builds need a paid Unity plan (check current terms) | Godot Foundation, W4 Games |

### Xbox Developer Program, Creators Program and Partner Center

- **Xbox Developer Programs** is the umbrella site where you register and pick ID@Xbox.
- **Partner Center** is where the product lives: IDs, services configuration, age ratings, packages, certification submissions, store listing.
- The old **Xbox Live Creators Program** (self-published UWP games, no concept approval) is not a route for us. Microsoft's own pages now state UWP based games are no longer accepted in the Xbox Store. One developer on the WebView2 feedback tracker claimed in July 2026 to have released a UWP game, which conflicts with the official note. Treat the official statement as binding and do not plan around UWP.

## Technical paths compared

| Path | Officially supported for a retail Xbox Series game? | What it would take | Performance outlook | Shipped examples | Verdict |
|---|---|---|---|---|---|
| GDK title hosting WebView2 | No. WebView2 on Xbox is documented for WinUI 2 (UWP) apps only | Not available to GDK console titles | n/a | None | Not possible |
| UWP app with WebView2 (or old WinJS or hosted web app) | No for games. UWP games are no longer accepted | Would have to pass as an app | Apps: 1 GB memory, shared 2 to 4 CPU cores, up to 45 percent GPU share, D3D feature level 11.0 | Media apps (STARZ), MakeCode Arcade Kiosk | Not a game route |
| Edge browser on Xbox | Not a distribution channel | Players open a URL | Browser limits, no store page, no achievements | Web games played in Edge | Marketing demo only |
| Custom native shell (C++ host + JS engine + WebGL over D3D12) | Allowed in principle (it is a custom engine) but every piece is ours | Interpreter-only JS engine (consoles forbid JIT, so QuickJS or a jitless V8), a WebGL2 layer over D3D12.x (ANGLE targets D3D11, not D3D12.x), no DOM so all HTML UI rebuilt, NDA console porting work | Interpreted JS at a fraction of JIT speed for combat and animation | None known for three.js | Months of engine work with high risk. Not recommended |
| Babylon Native | No Xbox target listed. Preview, source only | Port bgfx and the JS host to the GDK, rewrite from three.js to Babylon.js | Unknown | None | Not recommended |
| Unity (rewrite client) | Yes. Official Microsoft GDK packages target Windows, Series X|S and Xbox One | Rewrite renderer, UI, input in C#. Port sim to C# | Proven on Series S | Vampire Survivors (from Phaser), thousands of indies | Lowest risk, licence cost |
| Godot 4 (rewrite client) | Console export templates: through the Godot Foundation (W4 donation), free to licensed developers, rollout in 2027. Before then, via W4 professional services or porting houses | Rewrite renderer, UI, input in GDScript or C# (C# console support was beta in W4 Consoles). Port sim | Good for this scale with care on Series S | Dozens of Godot console titles via W4 | Recommended for cost and fit |
| Unreal | Yes | Heavy for a solo dev, C++ or Blueprints | Proven | Many | Overkill |

Key constraints behind the table:

- GDK on console supports only D3D12.x and the WINAPI_FAMILY_GAMES API subset, and runs on a separate Game OS.
- Consoles do not permit JIT compilation (stated in Microsoft's GDK .NET docs, which require NativeAOT for console).
- WebView2 on Xbox exists, but a 2025 to 2026 bug report showed WebView2 inside UWP games crashing the OS on Xbox One and degrading on Series S. It was reported fixed in July 2026, which still shows how far outside the supported lane that setup is.

## Recommended path

**Phase A, now (Steam plus portability).** Ship the web build on Steam in a desktop wrapper (Electron or similar, decided in the Steam plan). Make every change in "Code and design changes needed now" so the web build already behaves like a console game. Treat `site/fight/sim/` as the reference implementation of the rules.

**Phase B, apply.** Register as an Xbox partner and apply to ID@Xbox once there is a trailer and a Steam page. Ask the ID@Xbox team, in writing, about the planned engine port and about Xbox on PC first.

**Phase C, port the client.** Pick Godot 4 (default) or Unity. Port in this order:

1. The sim (`floor`, `spawns`, `party`, `run`, `pack`, `loot`, `items`, `rng`). Generate golden fixtures from the JS sim (seed in, floor layout, spawn list, fight frames, drops out) and require the port to match them byte for byte. This keeps Steam (JS) and Xbox (engine) in lockstep, the same dual-engine method poncle used for Vampire Survivors.
2. Content data as JSON exported from the current modules, so one source feeds both clients.
3. Renderer, rigs (glTF imports natively in both engines), post-processing.
4. UI rebuilt controller-first, then platform services.

Long term, the engine build can replace the web build on Steam too, which removes the dual-client cost.

**Phase D, Xbox on PC, then console.** Ship the engine build to the Microsoft Store on PC with the GDK, then add Series X|S once kits arrive.

## Certification requirements that affect design now

Xbox Requirements (XRs) are revised often. The console list was at version 16.x in mid 2026. Check the live list before each submission.

| Area | Requirement | Design impact now |
|---|---|---|
| Controller | Games must support navigation by gamepad everywhere, with no compulsory keyboard or mouse scenario (XR-130 family, test 130-01 "Controller Input"). In July 2026 Microsoft retired test 130-01 while rescoping XR-130 to Series X and S parity, but certification still fails titles with dead ends or inaccessible menus under XR-003, and gamepad support is expected. Design for full controller play regardless | Every menu, dialog, slider and drag interaction must work with a d-pad and face buttons |
| Users and controllers | XR-112 (set up a user and controller at launch and on resume) and XR-115 (users or controllers added or removed during play) | A user and a "controller lost" pause screen are needed |
| Gamertag | XR-046: on console the gamertag is the primary display name, all 16 characters of modern gamertags and their Unicode ranges | Never hard-code the player's display name, reserve width for 16 wide characters |
| Saves | Game saves must use Connected Storage (Game Saves) on console. Persistent Local Storage is a cache only, never for saves. XR-052 save location and roaming. XR-133: no more than 1 GiB written to local storage per rolling 5 minutes | One save document per user, written at safe points, small and versioned |
| Suspend and Quick Resume | Titles must suspend and resume correctly and work after Quick Resume on Series X|S. Test 001-02 checks stability after suspend | Pause on suspend, flush the save, rebuild network state on resume |
| Connectivity | XR-074: handle loss of Xbox and partner services gracefully, never blame the Xbox network for a partner (Colyseus) outage, honour retry policies. XR-132 service rate limits | Co-op must degrade to a clear message and a safe exit |
| Privileges and privacy | XR-045 privileges (multiplayer, communication) with system UI for conflicts. XR-015 communication settings, including cross-network settings | Co-op join and chat must pass through a privilege check hook |
| Cross-network play | XR-007 (see Cross-play below) | Platform flag on every player in a session |
| Achievements | XR-055 and XR-057 (achievements and gamerscore, unlocking) | Keep an event log of milestones now so achievements can be mapped later |
| Terminology | XR-022: use Microsoft's terminology list for buttons and features ("Quick Resume", controller button names) | Prompts come from a glyph and string table, not hard-coded "press E" |
| Generation parity | XR-130: same modes on Series S and Series X, no player segmentation by console | Series S is the performance target, not a reduced mode |
| Quality | XR-001 stability, XR-003 integrity (no crashes, freezes, unplayable frame rates, dead ends) | Load times and memory spikes on room change matter |
| Text size (XAG 101) | Console default text at least 26 px at 1080p (52 px at 4K), scalable to 200 percent, at least one sans-serif option | Current HUD uses 8 to 11 px fonts, see changes below |
| Title-safe area | Keep critical UI in the inner 90 percent of the frame on HDTV (inner 85 percent for widest compatibility) | Current HUD sits 22 to 24 px from the edges |
| Hardware | Series S: 10 GB GDDR6 total (8 GB fast, 2 GB slow), 4 TFLOPS GPU. The share available to the title is in NDA docs | Plan the rig and texture budget well below the total |

## PC Store and Game Pass stepping stone

- **Microsoft Store on PC without Xbox services:** a self-service path now accepts Win32 PC games packaged with the GDK (MSIXVC), with no concept approval or ID@Xbox enrollment. This is open to a desktop-wrapped web build in principle, since the GDK does not restrict PC games to any API set. It gives store presence, nothing more.
- **Xbox on PC (PC with Xbox services):** needs ID@Xbox and concept approval, like console. It uses the same Partner Center product, `MicrosoftGame.config`, MSIXVC packaging, sandboxes and test accounts as a console title, and the same Xbox services (sign-in, achievements, Game Saves, PlayFab). Microsoft's Xbox Godot sample targets exactly this, and maps each XR it covers to code.
- **Why it is the right stepping stone:** you can learn the GDK, identity, Game Saves, achievements and certification on a normal Windows PC before you have a dev kit, and the engine port gets real certification feedback earlier.
- **Game Pass:** once in ID@Xbox you can pitch for strategic funding such as Game Pass and the Developer Acceleration Program. There is no application form that guarantees it. A strong Steam launch and a playable build are the evidence that matters.
- **Steam and GDK together:** a GDK PC build can also ship on Steam. Microsoft maps Steamworks features to GDK and PlayFab features in its Steam porting guide, and Unreal 5.8+ ships one executable that selects Store, Epic or Steam online services.

## Cross-play

What Xbox allows (XR-007, XR-015, XR-045, XR-013):

- **Cross-network play is allowed**, synchronous or asynchronous, between Xbox players and players on other networks such as Steam.
- On Xbox consoles you must: visually identify Xbox players when playing with off-network players, warn players when they enter a mode where cross-network players may be present, restrict communication by the player's Xbox safety settings (cross-network users and cross-network friends checks), offer muting of non-Xbox players for the session, and **not require cross-network play for every multiplayer mode** (keep an Xbox-only or friends-only option).
- **Cross-progression** and shared inventories across networks have been allowed since a November 2018 XR change, with store offer parity rules for purchasable items.
- **Account linking (XR-013):** if you use your own accounts, sign-in must accommodate all Xbox users (all ages and regions where the feature is offered), ask consent before reusing Microsoft account data, show terms in the title, and disclose the requirement on the store page. On Xbox you must offer to link your account to the Microsoft account. If a group of players cannot create your account, you cannot require it for gameplay.
- **Own servers (Colyseus):** allowed as partner-hosted services. Use TLS (wss), check privileges and privacy at session start and on each join, handle outages per XR-074, and respect rate limits.

Practical design for The Hollow March:

- Identity: a platform-neutral player ID issued by our backend, linked to a SteamID or an Xbox user (XUID). PlayFab, included at no extra cost for Xbox titles, can do this linking if we would rather not build it.
- Every Colyseus session member carries a `platform` field so the Xbox client can badge Xbox players and apply cross-network rules.
- Co-op matchmaking offers "same platform only" and "everyone" options. Text chat goes through a filter that the Xbox client can switch off per privacy result. Use emotes for most communication (emotes are exempt from XR-015).
- Progression lives in one versioned save document. On Xbox it goes to Game Saves, on Steam to Steam Cloud, and the server only stores what cross-progression needs.

## Code and design changes needed now

Ordered by how much they protect portability. None of these require leaving the browser.

1. **One input layer with actions, not keys.**
   - Files: new `site/fight/input.mjs`. Replace the key sets and handlers in `site/fight/dungeon/dungeon.js` (`steer()`, the `keydown` listener with `KeyE` and `Digit1` to `Digit3`) and `site/fight/fight.js` (`keys`, `held`, `queued`, pointer pad).
   - Read the Gamepad API every frame, map buttons and sticks to actions (move, strike, dodge, guard, interact, quick slots, pause, menu). Keyboard and mouse become just another binding. Add rebinding (XAG 107 input remapping) later.
2. **Controller-first menus and panels.**
   - Files: `site/fight/dungeon/provisions.mjs` (stash and pack swaps are click only), `site/fight/gear-ui.mjs` (wardrobe dialog, turn buttons), `site/fight/growth.mjs` (skill setting "by dragging or typing"), `site/fight/fight.js` (opponent and region selects, route buttons), `site/fight/journal.js`.
   - Give every panel a focus model (focus ring, d-pad moves between grid cells, A confirm, B back, bumpers switch tabs). Replace drag and free typing with step controls. No native `select` elements in game UI.
3. **Prompts and glyphs from one table.** Replace hard-coded "press E", "WASD move · J strike" (`dungeon.js` `hud()`, `site/fight/dungeon/index.html` `#help`) with an action-to-glyph lookup that shows keyboard keys or controller buttons by last device used, using Microsoft's terminology for Xbox buttons.
4. **10-foot text and scaling.**
   - Files: `site/fight/dungeon/dungeon.css` (pack slots at 9 px, slot kind at 8 px, belt, keys and help at 10 px, room label at 11 px), `site/fight/fight.css` (labels at .5 to .66 rem on small screens).
   - Introduce a root text scale variable with a minimum equivalent to 26 px at 1080p for "TV mode", a 100 to 200 percent setting, and a sans-serif option (the HUD mixes Cinzel and IM Fell English). Design new UI against a 1920 by 1080 canvas at that minimum.
5. **Safe-area padding.** Put all fixed HUD elements (`header`, `#status`, `#map`, `#help`, `#carry`, `#toast` in `dungeon.css`) inside a safe-area container inset 5 percent per edge (inner 90 percent), with a setting to adjust it.
6. **Save abstraction for Connected Storage.**
   - Files: `site/fight/save.mjs` already takes an injected storage object, which is the right shape. Extend the pattern to every other direct `localStorage` user: `fight.js` (`hollow-march:yard-player:v1`), `growth.mjs` and `growth-store.mjs` (`yard-growth`), `gear.mjs` (`wardrobe`), `armour.mjs` (`armour`), `whistle.mjs` (`yard-whistle`), `expeditions.mjs` (`expeditions`), `journal.js`.
   - Target: one versioned save document per user, with an async `load`, `save` and `flush` interface (Game Saves and Steam Cloud are both async and per user). Keep the existing validation and the ":rejected" quarantine. Retire `grandfather()` after a one-time migration, because it enumerates storage keys and has no equivalent in container storage.
   - Save at safe points (room clear, rest, floor end, suspend), not on every pickup, to stay far under the 1 GiB per 5 minutes write cap and to make writes atomic.
7. **Suspend and resume handling.** `dungeon.js` already stops the loop on `visibilitychange`, and `fight.js` stops on `blur`. Add an explicit `lifecycle` module with `suspend` and `resume` events that pause the sim, flush the save, close or mark the Colyseus connection, and on resume reconnect or show a "connection lost" message. The fixed-step sim with `maxSteps` is already resume-safe.
8. **Asset packaging instead of runtime fetches.**
   - Files: `dungeon.js` (`rigBytes`, `cached`, `copyOf`, Cache Storage `hollow-march-rigs-v1`), `fight.js` (`fetch(spec.url)`), `encounter.mjs` fighter specs with `url` and `sha256`.
   - Route every asset through one resolver that takes an asset ID and returns bytes, backed by "local package" on Steam and consoles and by "network plus cache" on the web. Keep the SHA-256 manifest (`site/fight/rigs/manifest.json`), it becomes the package manifest. Rigs ship inside the build, never from GitHub LFS at runtime.
9. **Rig memory budget for Series S.**
   - `dungeon.js` keeps every parsed rig in the `rigs` map for the whole run and prefetches neighbouring rooms. Add an LRU with a byte budget, evict rigs not used by the current or adjacent rooms, and dispose geometry and textures on eviction.
   - Move textures to KTX2 (Basis) so GPU memory stays compressed, set a per-room cap on distinct foe rigs, and add LOD or shared-skeleton variants for the catalogue. Measure with the existing `window.dungeon.memory` hook.
   - 885 rigs at about 4.5 GB compressed is fine on disk but must never be resident at once. Track the per-floor resident set as a budget number in tests.
10. **Keep the sim pure and portable.** `site/fight/sim/` has no DOM, three.js or storage imports today. Keep it that way, add a lint rule for it, move content tables to JSON, and write golden-fixture tests from it for the future engine port.
11. **Player identity hook.** Display names come from a platform identity module (Steam persona, Xbox gamertag, local name on web). Reserve UI width for 16-character gamertags.
12. **Online co-op hooks (before Colyseus work starts).** Session members carry `platform`. Join and chat pass through `canPlayWith` and `canChatWith` hooks (always true on web, privilege and privacy checks on Xbox). Use wss only. Add a visible cross-network warning and a same-platform matchmaking option. Write disconnect handling that never blames Xbox for our own server.
13. **Milestone events.** Log gameplay milestones (first floor cleared, guardian defeats, rare loot) through one events module now, so achievements on Steam and Xbox map to the same events.

## Open questions for Gabriel

1. Which legal entity applies to ID@Xbox and signs the agreements? ID@Xbox asks for a registered business number. If you already hold a CRA business number for another business you run, check whether you want The Hollow March under it or a separate entity.
2. Godot or Unity for the port? Godot is free and its console templates arrive in 2027. Unity is proven today but adds licence cost and C#.
3. Is Xbox One in scope, or Series X|S only? Series only is simpler and is what the GDK console paths emphasise.
4. What is the minimum co-op design for Xbox: online only through Colyseus, or local couch co-op too? Local co-op brings in the multi-user and multi-controller XRs.
5. Will there be any paid DLC or microtransactions? This decides store offer parity work for cross-progression.
6. Are any rigs or art licensed in ways that restrict console distribution? Console distribution needs clean rights for every one of the 885 rigs.
7. Content rating expectations: the IARC questionnaire must be accurate, so confirm violence, blood and horror levels now.
8. Ask ID@Xbox directly (after NDA): the dev kit price for your account, the Series S title memory budget, and whether they will review the concept before the engine port exists.

## Sources

ID@Xbox and onboarding
- Xbox Developer Programs, ID@Xbox FAQ (costs, dev kits, concept approval): https://developer.microsoft.com/en-US/games/publish
- Xbox partner onboarding overview (free registration, new MSA, business details): https://learn.microsoft.com/gaming/game-publishing/onboarding/overview
- Step 3: Join ID@XBOX (application fields, agreements, funding pitches): https://learn.microsoft.com/gaming/game-publishing/onboarding/onboarding-join-id-at-xbox
- Register for the ID@XBOX program (NDA timing): https://learn.microsoft.com/gaming/gdk/docs/gdk-dev/pc-dev/tutorials/pc-e2e-guide/e2e-register-id-at-xbox
- Xbox partner onboarding on docs.xbox.com: https://devdocs.xbox.com/home/onboarding
- Concept approval: https://learn.microsoft.com/windows/uwp/gaming/concept-approval
- Age ratings and IARC: https://learn.microsoft.com/gaming/game-publishing/concepts/age-ratings and https://globalratings.iarcservices.com/faq
- Certification paid services: https://docs.xbox.com/publishing/game-publishing/publishing-processes/managed-creators/publishing-processes-submitting-to-certification
- Secondary, timelines and dev kit price: https://www.trapster.gg/blog/publish-indie-game-on-consoles

Technical paths
- What is the Microsoft GDK (D3D12.x only on console, Game OS, PC freedom): https://learn.microsoft.com/gaming/gdk/docs/gdk-dev/intro/introduction
- GDK .NET (consoles do not permit JIT): https://learn.microsoft.com/gaming/gdk/docs/gdk-dev/pc-dev/tutorials/get-started-with-custom-engine/gc-get-started-dotnet
- NativeAOT for gaming (engine support table): https://learn.microsoft.com/gaming/gdk/docs/gdk-dev/pc-dev/tutorials/get-started-with-custom-engine/native-aot-for-gaming
- Use the GDK with Unity, Unreal and other engines: https://docs.xbox.com/build/gdk-and-engines/gdk-and-engines
- Godot for Xbox development: https://docs.xbox.com/build/gdk-and-engines/godot
- WebView2 introduction (Xbox listed): https://learn.microsoft.com/microsoft-edge/webview2/
- WebView2 for Xbox apps announcement: https://blogs.windows.com/msedgedev/2023/11/01/webview2-for-xbox-announcement/
- Remote debugging Xbox WebView2 WinUI 2 (UWP) apps: https://learn.microsoft.com/microsoft-edge/webview2/how-to/remote-debugging-xbox
- Xbox media app architecture (UWP games no longer accepted): https://learn.microsoft.com/windows/uwp/apps-for-xbox/application-architecture
- Getting started (UWP games no longer accepted): https://learn.microsoft.com/windows/uwp/gaming/getting-started
- System resources for UWP apps and games on Xbox: https://learn.microsoft.com/windows/uwp/xbox-apps/system-resource-allocation
- WebView2 in UWP games crash report: https://github.com/MicrosoftEdge/WebView2Feedback/issues/5404
- WebView2 JIT question on Xbox: https://github.com/MicrosoftEdge/WebView2Feedback/discussions/4120
- Babylon Native README: https://github.com/BabylonJS/BabylonNative
- Babylon.js forum, Xbox deploy: https://forum.babylonjs.com/t/xbox-deploy-is-possible-or-not/52596
- Godot Foundation receives W4 console ports: https://godotengine.org/article/godot-foundation-receives-donation-of-console-porting-technology-from-w4-games/
- W4 Games consoles FAQ: https://www.w4games.com/consoles
- Godot console support page: https://godotengine.org/consoles/
- Vampire Survivors rebuilt for Xbox (Xbox Wire): https://news.xbox.com/en-us/2023/04/13/vampire-survivors-dlc-2-launch/
- Vampire Survivors engine history: https://vampire.survivors.wiki/w/Vampire_survivors

Certification and design
- Xbox Requirements for console games: https://learn.microsoft.com/gaming/gdk/docs/store/policies/console/certification-requirements
- Certification tested XRs and test cases (change history, XR-074, XR-015): https://learn.microsoft.com/gaming/gdk/docs/store/policies/console/console-certification-requirements-and-tests
- XR-130 console families and generations: https://learn.microsoft.com/gaming/gdk/docs/store/policies/xr/xr130
- XR-007 cross-network play: https://learn.microsoft.com/gaming/gdk/docs/store/policies/xr/xr007
- XR-015 managing player communication: https://learn.microsoft.com/gaming/gdk/docs/store/policies/xr/xr015
- Local storage and XR-133: https://learn.microsoft.com/gaming/gdk/docs/features/console/storage/local-storage
- Hardware specifications: https://learn.microsoft.com/gaming/gdk/docs/gdk-dev/console-dev/hardware/console-comparison
- XAG 101 text display: https://learn.microsoft.com/xbox/accessibility/xbox-accessibility-guidelines/101
- 10-foot experience, title-safe region: https://learn.microsoft.com/windows/win32/dxtecharts/introduction-to-the-10-foot-experience-for-windows-game-developers
- Publish PC games to the Microsoft Store with the GDK: https://learn.microsoft.com/windows/apps/publish/whats-new-game-publishing
- Steam to Xbox services mapping: https://learn.microsoft.com/gaming/gdk/docs/gdk-dev/pc-dev/tutorials/pc-e2e-guide/e2e-services/e2e-porting-guide-toc
- GDK and Steamworks conceptual differences: https://learn.microsoft.com/gaming/gdk/docs/gdk-dev/pc-dev/tutorials/pc-e2e-guide/e2e-services/e2e-conceptual-differences
