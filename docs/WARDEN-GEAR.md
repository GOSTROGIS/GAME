# Changing gear in the Sill Yard

Open **Gear** before entering the yard or after a bout. Choose a headpiece, shoulder covering and wrist pieces. Turn the preview to see the back. The comparison shows your current and proposed health, damage, movement speed and load, including permanent growth. **Equip** saves the choice in this browser. **Cancel** or Escape closes the preview without applying it. Choose **Restore original outfit** and then **Equip** for the unmodified Warden. Storage failures leave the outfit active for this session.

![Blender fittings for the two outfits in front, side, rear and combat views](warden-gear.webp)

The Bell Warden has 27 combinations. All six new pieces are freely available for practice. They attach over the base costume and follow the animated bones in combat. Equipment cannot change during a fight or pause.

| Piece | Health | Damage | Speed | Load |
| --- | ---: | ---: | ---: | ---: |
| Ferryman’s hood | +8 | 0 | +0.10 | 5 |
| Vigil coronet | −6 | +4 | 0 | 8 |
| Alder stole | −5 | 0 | +0.31 | 8 |
| Vestry pauldrons | +24 | 0 | −0.24 | 24 |
| Oath wraps | −4 | +3 | 0 | 3 |
| Tide cuffs | 0 | +5 | −0.17 | 14 |

The three original choices add zero. These load figures measure extra weight over the Warden’s existing outfit. The coronet, pauldrons and cuffs total 46, which exceeds a new Warden’s limit of 40. Three ranks of endurance bring the limit to 46 and remove the extra speed penalty. Each item’s individual speed adjustment still applies.

## Outfit an opponent

Select [Alma Tern](https://gostrogis.github.io/GAME/fight/?opponent=alma_tern) and let her model load. In **Gear**, switch **Wearer** to **Alma Tern · Opponent**. Choose her equipment and press **Equip**. The Warden and Alma each keep their own 27 combinations and saved selection. Alma’s equipment affects her combat stats. If you switch opponents and return, she keeps the outfit. Restore her original outfit for an unmodified encounter.

![Alma Tern in kiln tiles and quilted leather during fittings and movement checks](alma-gear.jpg)

| Piece | Health | Damage | Speed | Load |
| --- | ---: | ---: | ---: | ---: |
| Woad baker’s cap | +4 | 0 | +0.12 | 3 |
| Keystone circlet | −5 | +3 | 0 | 8 |
| Quilted leather | +8 | 0 | +0.08 | 9 |
| Kiln tiles | +26 | 0 | −0.18 | 22 |
| Sifter’s wraps | 0 | +2 | +0.04 | 4 |
| Stoker’s cuffs | 0 | +6 | −0.12 | 13 |

## Fitting another character

The current gallery player is the Bell Warden. Alma is the first opponent with custom fittings. Other bodies need their own fitted meshes. The [generator](../tools/gallery/warden-gear.py) uses a character’s Blender rest pose and local body coordinates. It preserves the original rig and clips. Each separate mesh carries glTF extras named `item` and `bone`. The [runtime](../site/fight/gear-view.mjs) applies the inverse bind and original scene placement once, then attaches the piece to its joint. A paired piece has one mesh per side.

1. Inspect the character’s actual neutral head, shoulders, forearms and cuffs in Blender. Measure cross sections in mesh coordinates, including drapes or raised hair. Use each rig’s bone names. Check that the model has one shared skin and that its first skinned mesh and fitted pieces use the same coordinate space.
2. Refit the rings and lofts to those sections. Follow [Alma’s generator](../tools/gallery/alma-gear.py) to bind the gear to the reviewed actor hash. Register the actor ID, attachment file, camera framing and choices in [fittings](../site/fight/gear.mjs). Keep the default costume available.
3. Inspect front, profile, rear and elevated views, then check movement, attack and outcome poses on the exported GLB. Watch the edge of the hood, sleeve seams, shoulder clearance and grip throughout. The current rigid accessories do not simulate cloth.

## Rebuild and verify

Use Blender 4.3.2 with hydrated LFS files. From the repository root run the following commands. The final check takes a running gallery base URL ending in a slash.

```sh
blender -b --python-exit-code 1 -P tools/gallery/warden-gear.py
node tools/gallery/check-gear.mjs
CHROME_PATH=/usr/bin/chromium node tools/gallery/check-gear-browser.mjs http://127.0.0.1:4186/GAME/
```

Build Alma’s gear against her current approved model. The generator verifies the catalog digest.

```sh
blender -b -t 1 --python-exit-code 1 -P tools/gallery/alma-gear.py -- ../GAME-factionless-studio/submissions/alma_tern/model.glb
CHROME_PATH=$(command -v chromium) node tools/gallery/check-opponent-gear-browser.mjs http://localhost:4174/GAME/
```
