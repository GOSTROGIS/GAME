# UI kit — The Hollow March game client

This kit demonstrates the visual states of the legacy browser interface.
It uses React and Babel in the browser and fetches JSX by relative URL.

## Preview

Serve the repository root on loopback, for example with
`python3 -m http.server 8080 --bind 127.0.0.1`. Visit
`http://127.0.0.1:8080/design-system/ui_kits/game-client/`.
Open the title, choose an origin, advance to the world HUD, then check
the panels, dialogue and defeat overlay. Run `pnpm test:design-system`
from the repository root to validate asset references and component contracts.

For playable actor selection, armour, disciplines and expeditions, follow
[the Yard guide](../../../docs/SILL-YARD.md). For live room state and plans,
see [the server guide](../../../infra/README.md).

## Deliberate omissions

| Omitted | Why |
| --- | --- |
| Canvas / WebGL2 world | A region keyframe stands in. The real client renders nine 32x32m chunks. |
| Origin art for 4 of 8 origins | The kit binds four images. All eight [origin masters and cutouts](../../../assets/characters/README.md) exist in the full collection. |
| Morph sliders driving geometry | The live morph profile is a prototype rig; the kit shows the controls only. |
| Real-time combat | The kit displays an action bar shell. The gallery runs real-time fights and the network room accepts turn plans. |
| Inventory, journal, atlas panel bodies | Same GamePanel shell as Skills and Bestiary; not duplicated here. |

## Screens

- `TitleScreen.jsx`
- `CreatorScreen.jsx`
- `WorldHud.jsx` — also hosts the panel, dialogue and defeat states
- `App.jsx` — the click-through state machine
