# March sculpt passes

These scripts use Blender 4.3.2 and the corresponding restored studio candidate. They depend on that candidate’s topology and vertex order. Reopen the original blend for each pass. Applying the script twice to one scene destroys the correspondence.

| Actor | Studio | Script | Joint tested |
| --- | --- | --- | --- |
| Alma Tern | factionless | alma.py | Head |
| Mira Croft | factionless | trades.py | Head and Hand.-1 |
| Fenn Kiver | factionless | trades.py | Head and Hand.-1 |
| Joss Ell | factionless | studio-heads.py | Head |
| Mavis Latch | afterward | studio-heads.py | Head |
| Hearth Draft | enemy | hearth.py | Grate |
| Cairn Rack | enemy | cairn.py | Head |
| Tallow Flutter | enemy | tallow.py | Hindwing.1 |

For trades.py, also restore Alma Tern and run edit_actor.py on her original candidate to create alma_tern.blend alongside the target blend. The two traders share the facial mesh topology and use their own painted landmarks and texture.

Run from GAME with its dependencies installed and the Git LFS studio checkouts beside it. This example writes to a fresh local review directory. Tallow Flutter uses the rear painting relative to the restored blend.

```sh
studio=../GAME-enemy-studio
actor=tallow_flutter
script=tallow.py
joint=Hindwing.1
out=$(mktemp -d)/$actor
mkdir -p "$out"
python3 "$studio/studio.py" restore "$actor" "$out/restored"
blender -b --python-exit-code 1 -P "$studio/edit_actor.py" -- \
  "$out/restored/march-painted-candidates/$actor.glb" "$out/restored/$actor.blend"
blender -b "$out/restored/$actor.blend" --python-exit-code 1 \
  -P "tools/gallery/march-sculpt/$script" -- "$out/model.glb"
blender -b --python-exit-code 1 -P tools/gallery/march-sculpt/review-views.py -- "$out"
ACTOR_REVIEW_BROWSER=$(command -v chromium) node "$studio/pose-check.mjs" . \
  "$out/model.glb" "$joint" "$out/webgl.json"
```

For interactive editing, open the restored blend and run the sculpt script without the output argument. Save the result as a separate blend. The review renderer reimports the GLB and renders the front, profile, rear and arena angle. The arena angle shows a static silhouette. Check joint travel separately with the game loader. Compare all sides with the paintings and review the seams before using the studio submission and promotion steps.

## Cairn Rack

[Watch the crown sweep](../../../docs/animation/cairn-rack.gif) rendered from the exported GLB at half the source frame rate. The model carries six Blender actions at 24 fps. Attack takes 42 frames, including the counterturn through frame 16 and the low sweep around frames 26–31. Idle and Move loop in place. Hit, Yield and Victory play once. The short beam faces the opening described in the encounter text. The model is available from the bestiary and has no Sill Yard encounter yet.
