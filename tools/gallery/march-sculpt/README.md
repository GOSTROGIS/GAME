# March sculpt passes

## Choose a source before sculpting

Start with the [handoff](../../../docs/ASTRA-HANDOFF.md), the actor's stable ID,
the [catalog](../../../site/model-catalog/catalog.json) and the review ledger
for that collection. Compare the portrait with all four views and an attack
before deciding which part needs repair.

| Source | How to reproduce it | Where review lives |
| --- | --- | --- |
| Restored March candidate | Reopen the original studio blend in Blender 4.3.2. Topology-dependent scripts expect its original vertex order. Run each pass once. | [March reviews](../../../site/march-roster/model-reviews.json) and the corresponding studio |
| Earlier archived GLB | Use the authored input specified by the recipe. The Aisle Floater example below shows the two-path invocation. | [Action reviews](../../../site/model-catalog/action-reviews.json) |
| Portrait-led recipe | Check the source path and invocation in the recipe. For example, `kettle.py` reads a [ward portrait](../../../site/infirmary/bram_kettle.webp) and takes only the destination GLB after `--`. | The same action ledger, with the canonical `cast/` or `register/` key |

## Coordinate the handoff

1. **Identity and story.** Match the [register](../../../packages/content/src/faction-registers.json), [ward cast](../../../packages/content/src/last-infirmary.data.js) or [field guide](../../../assets/bestiary/README.md). For leaders, check [testimony](../leadership.mjs) and linked offices. Keep the same ID in the painting, script, rig and encounter.
2. **Portrait and Blender.** Share the source path, actor ID and intended anatomy. Before export, inspect the eye line, lid coverage, cheek and jaw transitions, grip and back. Check foot contact and silhouettes during motion. For beasts, inspect both flanks and every moving appendage.
3. **Combat and equipment.** Hand the integrator the GLB hash, named joints, measured contact frame, facing, reach and warning. Fit humanoid gear across poses. Check creature [variants](../../../docs/BEAST-VARIANTS.md) and [skill access](../../../docs/YARD-STATS.md) before adding regional encounters.
4. **Review and publication.** Keep one writer for shared manifests during each promotion. Give that writer the recipe, pose checks, camera settings, model, review notes, four views, motion proof and both receipts from the same export. Recheck the hash after any geometry or animation change.

For a GIF proof, give the rendered frames fixed-width names such as `010.webp`, `012.webp` and `100.webp`. Check the file order before encoding. With two-digit padding, a filename glob puts frame 100 between frames 10 and 12.

## Restored studio recipes

| Actor | Studio | Script | Joint tested |
| --- | --- | --- | --- |
| Romi Hay | factionless | hay.py | Head and Bucket |
| Galen Sedge | factionless | sedge.py | Head and Note.0 |
| Yetta Crowl | factionless | crowl.py | Head and Light.0 |
| Soren Rooke | factionless | rooke.py | Head and Roller |
| Cartshade Harrier | enemy | harrier.py | Head and Hem.3.1 |
| Saddleburr Clinger | enemy | clinger.py | Head and Burr |
| Gravel Fan Moth | enemy | fan.py | Head and Antenna.1 |
| Wayside Shoveller | enemy | shoveller.py | Head and Leg.-1.0.Claw |
| Dilan Mire | factionless | mire.py | Head and Clapper |
| Mera Glade | factionless | glade.py | Head and Cascade |
| Tollin Fern | factionless | fern.py | Head and Tuft.0 |
| Milepost Mimic | enemy | mimic.py | Head and Marker |
| Thistle Charger | enemy | thistle.py | Head and Burr.0.1 |
| Road Ribbon Serpent | enemy | ribbon.py | Head and Warp.18 |
| Asha Burr | factionless | burr.py | Head and Braid |
| Borin Dace | factionless | dace.py | Head and Wheel |
| Clara Tuff | factionless | tuff.py | Head and Towel.3 |
| Rut Antler | enemy | rut.py | Head and Tine |
| Wheelcap Weevil | enemy | weevil.py | Head and Wheel |
| Axle Crook | enemy | crook.py | Head and Fore.1.Foot |
| Lissi Dell | factionless | dell.py | Head and Lamp |
| Rolm Thaw | factionless | thaw.py | Head and Block.1 |
| Evan Truss | factionless | truss.py | Head and Light |
| Neve Wren | factionless | wren.py | Head and Ribbon.1.4 |
| Slate Vein Skitter | enemy | slate.py | Head and Gular |
| Understep Flitter | enemy | flitter.py | Head and Thumb.1 |
| Brick Dust Borer | enemy | borer.py | Head and Spiral |
| Floodchain Haunt | enemy | floodchain.py | Head and Link.20 |
| Juna Hem | factionless | hem.py | Head and Pail |
| Fira Clove | factionless | clove.py | Head and Calico |
| Otto Lint | factionless | lint.py | Head and Loop |
| Sump Jaw | enemy | sump.py | Head and Jaw |
| Mildew Lantern | enemy | mildew.py | Head and Phosphor |
| Threadbare Mouser | enemy | mouser.py | Head and Ear.1 |
| Damar Root | factionless | root.py | Head and Train |
| Pia Loam | factionless | loam.py | Head and Lid |
| Elior Thimble | factionless | thimble.py | Head and Selvedge |
| Grate Shadow | enemy | grate.py | Head and Fan.1 |
| Copper Pipe Crawler | enemy | copper.py | Head and Ring.0 |
| Mortar Slug | enemy | mortar.py | Head and Wetline |
| Iris Jut | factionless | jut.py | Head and Sheet.2 |
| Viko Plank | factionless | plank.py | Head and Return |
| Enna Hake | factionless | hake.py | Head and Satchel |
| Solvi Reel | factionless | reel.py | Head and Eye |
| Slipway Gull | enemy | slipway.py | Head and Leg.1.Foot |
| Pulley Widow | enemy | widow.py | Head and Reel |
| Foghorn Wailer | enemy | wailer.py | Head and Breath.0 |
| Hull Rasp | enemy | hullrasp.py | Head and Rasp.1 |
| Faron Lusk | factionless | lusk.py | Head and Jaw |
| Wenna Slip | factionless | slip.py | Head and Implement |
| Gerrit Pool | factionless | pool.py | Head and Press |
| Chainclaw Lobster | enemy | lobster.py | Head and Chela.-1.Thumb |
| Coil Sail Adder | enemy | adder.py | Head and Sail.2.1 |
| Bilge Glutton | enemy | bilge.py | Head and Throat |
| Ludo Quay | factionless | quay.py | Head and Key.2 |
| Tess Drail | factionless | drail.py | Head and Loop.1 |
| Sana Blot | factionless | blot.py | Head and Flag.3 |
| Rope Rat Kinglet | enemy | kinglet.py | Head and Hawser.8 |
| Ballast Brawler | enemy | brawler.py | Head and Span.10 |
| Docklamp Mosquito | enemy | mosquito.py | Head and Lantern.4 |
| Aden Gull | factionless | gull.py | Head and Sheave |
| Marnie Bale | factionless | bale.py | Head and Float |
| Kito Varn | factionless | varn.py | Head and Phial |
| Vaila Dray | factionless | dray.py | Head and Implement |
| Shingle Snatcher | enemy | snatcher.py | Head and Pebble |
| Rip Current Eel | enemy | eel.py | Head and Current.12 |
| Brineglass Limpet | enemy | limpet.py | Head and Shell |
| Surf Scraper | enemy | scraper.py | Head and Wing.1.2 |
| Orrel Lash | factionless | lash.py | Head and Creel |
| Hetty Greyfin | factionless | greyfin.py | Head and Flour knot |
| Faye Lorn | factionless | lorn.py | Head and Compass |
| Shoreline Auger | enemy | auger.py | Head and Ring.2 |
| Paddlejaw Diver | enemy | diver.py | Head and Brush.3 |
| Kelp Cloak Crane | enemy | crane.py | Head and Kelp.0.1 |
| Brina Shoal | factionless | shoal.py | Head and Spindle |
| Tomis Reef | factionless | reef.py | Head and Screen |
| Sae Dune | factionless | dune.py | Head and Lantern |
| Spur Shell Hound | enemy | hound.py | Head and Fore.1.Lower |
| Tide Tassel | enemy | tassel.py | Head and Tassel.0.4 |
| Keel Cat | enemy | keelcat.py | Head and Train.3 |
| Pavo Silt | factionless | silt.py | Head and Plumb |
| Yara Speargrass | factionless | speargrass.py | Head and Implement |
| Dov Hearn | factionless | hearn.py | Head and Dial |
| Uma Serr | factionless | serr.py | Head and Violet pennon |
| Thirst Wicker | enemy | wicker.py | Head and Cup.0 |
| Gnomon Stalker | enemy | gnomon.py | Head and Gnomon |
| Salt Lather Jackal | enemy | jackal.py | Head and Jaw |
| Oasis Blister | enemy | blister.py | Head and Cistern.1 |
| Esme Clast | factionless | clast.py | Head and Journal |
| Rik Vial | factionless | vial.py | Head and Bottle |
| Nara Shale | factionless | shale.py | Head and Chime.0 |
| Sunsplit Glider | enemy | sunsplit.py | Head and Tail.3 |
| Drywell Skink | enemy | skink.py | Head and Frill.4.1 |
| Rattle Husk | enemy | rattle.py | Head and Seeds |
| Tarin Foss | factionless | foss.py | Head and Lantern |
| Ola Kern | factionless | kern.py | Head and Hat tie |
| Brami Dove | factionless | dove.py | Head and Flask |
| Whitepan Viper | enemy | whitepan.py | Head and Jaw |
| Crust Stepper | enemy | stepper.py | Head and Fore.-1.Foot |
| Dune Flask Beetle | enemy | flask.py | Head and Tide.1 |
| Taney Bell | factionless | bell.py | Head and Hoop |
| Rem Vell | factionless | vell.py | Head and Implement |
| Ysol Knot | factionless | knot.py | Head and Implement |
| Dara Quin | factionless | quin.py | Head and Rubbing |
| Bell Dust Bat | enemy | bellbat.py | Head and Wing.1 |
| Folio Stalker | enemy | stalker.py | Head and Hook.1 |
| Pew Rail Ram | enemy | pewram.py | Head and Neck |
| Chantry Threadworm | enemy | threadworm.py | Head and Ring.5 |
| Gwena Moss | factionless | moss.py | Head and Implement |
| Pal Aster | factionless | aster.py | Head and Implement |
| Sel Ard | factionless | ard.py | Head and Stack |
| Vault Waxwing | enemy | waxwing.py | Head and Wing.1 |
| Vellum Spinner | enemy | spinner.py | Head and Book |
| Cloister Burrower | enemy | burrower.py | Head and Tile |
| Dell Oriel | factionless | oriel.py | Head and Implement |
| Runa Folden | factionless | folden.py | Head and Tray |
| Ivo Nesset | factionless | nesset.py | Head and Implement |
| Margin Nibbler | enemy | nibbler.py | Head and Tail.3 |
| Chapel Echo | enemy | echo.py | Head and Rib.3 |
| Organ Pipe Viper | enemy | viper.py | Head and Segment.9 |
| Zera Wicklow | factionless | wicklow.py | Head and Implement |
| Hett Sorn | factionless | sorn.py | Head and Wedge |
| Nima Cinder | factionless | nima.py | Head and Case |
| Keir Cobb | factionless | cobb.py | Head and Hand.-1 |
| Ash Ladle Golem | enemy | ladle.py | Head and Ladle |
| Crucible Scuttler | enemy | crucible.py | Head and Leg0.1.Foot |
| Cinder Sieve Worm | enemy | sieve.py | Head and Segment.4 |
| Ventwing Rook | enemy | rook.py | Head and Wrist.1 |
| Inder Clay | factionless | clay.py | Head and Implement |
| Anis Bask | factionless | bask.py | Head and Swallow |
| Odo Spur | factionless | spur.py | Head and Rag |
| Kilnwhistle Runner | enemy | kilnwhistle.py | Head and Pipe.1.0 |
| Glaze Needle | enemy | needle.py | Head and Sting |
| Frit Skimmer | enemy | skimmer.py | Head and Scale.2 |
| Eska Rill | factionless | rill.py | Head and Visor |
| Cor Rindle | factionless | rindle.py | Head and Implement |
| Tova Lye | factionless | lye.py | Head and Implement |
| Scoria Mauler | enemy | mauler.py | Head and Jaw |
| Flue Siphon | enemy | siphon.py | Head and Lip.1 |
| Slag Tapper | enemy | tapper.py | Head and Mallet.1 |
| Pol Dew | factionless | dew.py | Head and Bail |
| Iona Ness | factionless | ness.py | Head and Implement |
| Jori Wale | factionless | wale.py | Head and Implement |
| Maud Weir | factionless | weir.py | Head and Strap.1 |
| Sedge Hook Heron | enemy | heron.py | Head and Bill |
| Blackwater Slink | enemy | slink.py | Head and Fin.1 |
| Peatback Groundling | enemy | peatback.py | Head and Neck |
| Drownlight Drifter | enemy | drifter.py | Head and Wick.1 |
| Deni Hush | factionless | hush.py | Head and Lid |
| Vera Hull | factionless | hull.py | Head and Implement |
| Las Marr | factionless | marr.py | Head and Implement |
| Eelgrass Strangler | enemy | strangler.py | Head and Lariat |
| Mudbell Toad | enemy | toad.py | Head and Throat |
| Rush Loom Spider | enemy | loom.py | Head and Loom |
| Etta Gorse | factionless | gorse.py | Head and Implement |
| Lev Mote | factionless | mote.py | Head and Hand.1 |
| Orsa Glint | factionless | glint.py | Head and Implement |
| Reedjaw Skulker | enemy | skulker.py | Head and Jaw |
| Bog Lantern Fly | enemy | lanternfly.py | Head and Lantern |
| Mire Bucket Crab | enemy | bucket.py | Head and Paddle |
| Tilla Dane | factionless | dane.py | Head and Implement |
| Amos Bracken | factionless | bracken.py | Head and Square hinge |
| Jana Vetch | factionless | vetch.py | Head and Implement |
| Kell Oren | factionless | oren.py | Head and Implement |
| Coffin Clicker | enemy | clicker.py | Head and Elytron.1 |
| Ditchfold Creeper | enemy | creeper.py | Head and Probe.1 |
| Standing Stone Walker | enemy | walker.py | Head and Hand.-1 |
| Iben Rusk | factionless | rusk.py | Head and Implement |
| Rhea Oat | factionless | oat.py | Head and Implement |
| Noll Brace | factionless | brace.py | Head and Implement |
| Shale Pincer | enemy | pincer.py | Head and Palp.1.Palm |
| Wreath Sifter | enemy | sifter.py | Head and Wreath |
| Fence Runner | enemy | runner.py | Head and Brush |
| Eris Holt | factionless | holt.py | Head and Implement |
| Perrin Lark | factionless | lark.py | Head and Mallet |
| Siv Harrow | factionless | harrow.py | Head and Implement |
| Mound Knocker | enemy | knocker.py | Head and Ear.1 |
| Barrow Breaker | enemy | breaker.py | Head and Fore.1.Foot |
| Rutted Ripper | enemy | ripper.py | Head and Jaw |
| Alma Tern | factionless | hearthmere.py | Head and Bread peel |
| Hesta Moor | afterward | moor.py | Head and Speaking sister |
| Irin Baleen | afterward | baleen.py | Head and Pail.-1 |
| Davo Keel | afterward | keel.py | Head and Shutter.1 |
| Fara Winn | afterward | winn.py | Head and Sensing filament0.4 |
| Cella Under | afterward | under.py | Head and Bearing arm 1.Foot |
| Mila Thrum | afterward | thrum.py | Head and Central spindle |
| Jeth Bow | afterward | bow.py | Head and Spout |
| Darr Woad | afterward | woad.py | Head and Sealed purse.-1 |
| Sera Tillow | afterward | tillow.py | Head and Bell |
| Uma Sallow | afterward | sallow.py | Head and Press 0 |
| Orven Tack | afterward | tack.py | Head and Sounding skin.-1 |
| Ebin Yoke | afterward | yoke.py | Head and Scapular cradle |
| Nett Ower | afterward | ower.py | Head and Closing eyelid.-1.1 |
| Illa Rung | afterward | rung.py | Head and Finger rung 2 |
| Dorra Clack | afterward | clack.py | Head and Counting hand 2 |
| Carris Vane | afterward | vane.py | Head and Grown elbow membrane.1 |
| Owey Rasp | afterward | rasp.py | Head and Vertical jaw 0 |
| Harl Tench | afterward | tench.py | Head and Ear fin.1 |
| Cato Cress | factionless | cress.py | Head and Scale |
| Bess Arn | factionless | pump.py | Head and Implement |
| Leda Pike | factionless | pike.py | Head and Chickadee |
| Noam Flint | factionless | flint.py | Head and Implement |
| Mira Croft | factionless | seed_and_soot.py | Head and Hand.-1 |
| Una Dorr | factionless | market.py | Head and Implement |
| Halric Penn | factionless | market.py | Head and Mailbag |
| Fenn Kiver | factionless | kiver.py | Head and Sweep brush |
| Joss Ell | factionless | hearthmere.py | Head and Glazier sash |
| Mavis Latch | afterward | latch.py | Head and Shutter.1 |
| Bodil Knell | afterward | knell.py | Head and Clapper |
| Hearth Draft | enemy | hearth.py | Head and Grate |
| Tinder Prowler | enemy | prowler.py | Head and Jaw |
| Sootpot Brute | enemy | sootpot.py | Head and Grate |
| Pump Leech | enemy | leech.py | Head and Segment.15 |
| Cinder Snout | enemy | cinder.py | Head and Fore.1.Foot |
| Cairn Rack | enemy | cairn.py | Head and Neck |
| Bread Mite Swarm | enemy | mites.py | Nymph_4 and Head |
| Shutter Gnawer | enemy | gnawer.py | Head and Tail curl |
| Rooftile Lurker | enemy | lurker.py | Alarm.1 and Hook |
| Chimney Kite | enemy | kite.py | Fork.1 and Wing.1 |
| Tallow Flutter | enemy | tallow.py | Hindwing.1 and Wax.4 |

For dane.py, bracken.py, vetch.py, oren.py, oat.py, lark.py, rusk.py, brace.py, under.py, thrum.py, tillow.py, bow.py, sallow.py, rung.py, ower.py, vane.py, rasp.py, clack.py, pike.py, tench.py, cress.py, trades.py, pump.py, seed_and_soot.py and market.py, also restore Alma Tern and run edit_actor.py on her original candidate to create alma_tern.blend alongside the target blend. The traders share the facial mesh topology and use their own painted landmarks and texture.

Run from HOLLOW-MARCH with its dependencies installed and the Git LFS studio checkouts beside it. This example writes to a fresh local review directory. Tallow Flutter uses the rear painting relative to the restored blend.

```sh
studio=../HOLLOW-MARCH-ENEMIES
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
blender -b --python-exit-code 1 -P tools/gallery/march-sculpt/check-actions.py -- "$out/model.glb"
ACTOR_REVIEW_BROWSER=$(command -v chromium) node tools/gallery/march-sculpt/check-playback.mjs \
  --joints Head "$joint" "$out"
```

For interactive editing, open the restored blend and run the sculpt script without the output argument. Save the result as a separate blend. The review renderer reimports the GLB and renders the front, profile, rear and arena angle. The arena angle shows a static silhouette. Check joint travel separately with the game loader. Compare all sides with the paintings and review the seams before using the studio submission and promotion steps.

## The Afterward

Use the individually sculpted model at `afterward-studio/<id>/model.glb` for the actors below. Leave its measurements and both March paintings beside the corresponding folders when opening the restored scene.

| Actor | What to check when scrubbing Attack |
| --- | --- |
| [Hesta Moor](../../../docs/animation/hesta-moor.gif) | The elder’s mouth is sealed. The other sister speaks as their single arm reaches the center line at 26. |
| [Irin Baleen](../../../docs/animation/irin-baleen.gif) | Each pail turns about the grip. At 37 the water reaches 1.41 m forward from the origin. |
| [Davo Keel](../../../docs/animation/davo-keel.gif) | Both shell leaves open before 34. Watch the eyelids through the gap and follow the staggered wave down the mantle. |
| [Fara Winn](../../../docs/animation/fara-winn.gif) | The mantle fans out to 2.82 m. Both feelers reach out together at 30–31. |
| [Cella Under](../../../docs/animation/cella-under.gif) | The front feet lift before 32. Inspect the inverted neck and the gathered cloth at floor level. |
| [Mila Thrum](../../../docs/animation/mila-thrum.gif) | Follow the thread from jaw to elbow and wrist. The spindle reverses as the wrists meet at 32. |
| [Jeth Bow](../../../docs/animation/jeth-bow.gif) | The ladle stays in his grip while the cauldron tips and vents at 36. Check clearance between the steam and his cheek. |
| [Darr Woad](../../../docs/animation/darr-woad.gif) | Read the swing at 22. Look for the 19 impressions traveling under each purse skin through recovery. |
| [Sera Tillow](../../../docs/animation/sera-tillow.gif) | Check the front root at 34. Inspect the fingers at floor level, then follow the bell and its clapper through the rebound. |
| [Uma Sallow](../../../docs/animation/uma-sallow.gif) | Four faces rise under the veil in sequence. Hands push against it at 29 and 33. Some details are easiest to see at a glancing angle. |
| [Orven Tack](../../../docs/animation/orven-tack.gif) | The wrists tap at 13 and 23. At 38 both membranes flex 26 mm and send a shock around the body. |
| [Ebin Yoke](../../../docs/animation/ebin-yoke.gif) | At frame 24 both grips should stay on the pole as the empty cradle rocks. Inspect the loops from behind. |
| [Nett Ower](../../../docs/animation/nett-ower.gif) | The lamp reaches forward at 34. In Idle each of the six shoulder lids has a matching rear lid on the same beat. |
| [Illa Rung](../../../docs/animation/illa-rung.gif) | The seven pairs of fingers flex from the collar upward. At 31 the rails lean forward and the wrists open. Inspect the hem from below on Move. |
| [Dorra Clack](../../../docs/animation/dorra-clack.gif) | Six knuckled hands take the weight of the folded body. The front pair rise together before the strike at 32. |
| [Carris Vane](../../../docs/animation/carris-vane.gif) | The elbow membranes pull taut at 24. Follow the pennants and weighted storm glass through recovery. The partly hidden cheek uses the visible one as a reference. |
| [Owey Rasp](../../../docs/animation/owey-rasp.gif) | The four throats open in succession from 9 to 18, then the bellow lands at 32. The marshal lantern should stay in the left grip. |

## Graven March

Keep the restored Alma Tern blend in the factionless folder for the portrait topology. Keep the paired rear studies alongside the concepts for the new pigment passes.

| Attack study | Contact and recovery |
| --- | --- |
| [Romi Hay](../../../docs/animation/romi-hay.gif) | The rack folds on 16. Nine drops lift on 28 and the first indigo stain reaches the mark on 37. |
| [Galen Sedge](../../../docs/animation/galen-sedge.gif) | The first note reaches the mark on 35. |
| [Yetta Crowl](../../../docs/animation/yetta-crowl.gif) | The pincushion tips, releasing a burst of color on 33. |
| [Soren Rooke](../../../docs/animation/soren-rooke.gif) | The stencil rolls out a trail of stars on 40. |
| [Cartshade Harrier](../../../docs/animation/cartshade-harrier.gif) | The ragged awning folds over the back as the neck straightens on 37. |
| [Saddleburr Clinger](../../../docs/animation/saddleburr-clinger.gif) | The forefeet plant together before the bite on 34. |
| [Gravel Fan Moth](../../../docs/animation/gravel-fan-moth.gif) | The antennae emerge from the gravel before the dive on 41. |
| [Wayside Shoveller](../../../docs/animation/wayside-shoveller.gif) | One paw rakes the gravel from 16 through 28. The stones reach the lane on 41. |
| [Dilan Mire](../../../docs/animation/dilan-mire.gif) | The second bell joins the first. The downbeat on 33 sends a note across the lane on 41. |
| [Mera Glade](../../../docs/animation/mera-glade.gif) | The urn pours into a second measure before the cascade on 42. |
| [Tollin Fern](../../../docs/animation/tollin-fern.gif) | A loose tuft of wool sails into the lane on 31. |
| [Milepost Mimic](../../../docs/animation/milepost-mimic.gif) | Fourteen chips of chalk scatter as the marker unfolds. One knuckle meets the road on 47. |
| [Thistle Charger](../../../docs/animation/thistle-charger.gif) | The burrs shiver as the horns lower for the charge on 34. |
| [Road Ribbon Serpent](../../../docs/animation/road-ribbon-serpent.gif) | The cloth pulls taut. Its head reaches the center on 39 without stretching the raised coil. |
| [Asha Burr](../../../docs/animation/asha-burr.gif) | She sweeps the cobbler’s stick out and touches the lane with its ferrule on 31. |
| [Borin Dace](../../../docs/animation/borin-dace.gif) | The spare wheel drops out of its harness and rolls toward the mark on 38. |
| [Clara Tuff](../../../docs/animation/clara-tuff.gif) | She brings the scrubbing stone to one shoulder before the push on 28. |
| [Rut Antler](../../../docs/animation/rut-antler.gif) | The stag banks its head and steps into the sweep. The long tine crosses the center on 39. |
| [Wheelcap Weevil](../../../docs/animation/wheelcap-weevil.gif) | The hub winds up before the roll on 44. |
| [Axle Crook](../../../docs/animation/axle-crook.gif) | The low hip drops before the long stride on 36. |
| [Lissi Dell](../../../docs/animation/lissi-dell.gif) | Six golden steps spill from the lantern. The first arrives on 34. |
| [Rolm Thaw](../../../docs/animation/rolm-thaw.gif) | The block of ice tilts in the grips and swings out on 44. |
| [Evan Truss](../../../docs/animation/evan-truss.gif) | Two overhead taps precede the sweep on 29. |
| [Neve Wren](../../../docs/animation/neve-wren.gif) | Coloured ribbons fan apart before the snap on 34. |
| [Slate Vein Skitter](../../../docs/animation/slate-vein-skitter.gif) | The pale throat stripe lights up on both sides. The jaws snap forward on 33. |
| [Understep Flitter](../../../docs/animation/understep-flitter.gif) | A tap against the ceiling on 12 precedes the dip on 36. |
| [Brick Dust Borer](../../../docs/animation/brick-dust-borer.gif) | Dust lands in a circle. The spiral rises through the middle on 45. |
| [Floodchain Haunt](../../../docs/animation/floodchain-haunt.gif) | Twenty-one links unreel from still water and pull taut on 47. |
| [Juna Hem](../../../docs/animation/juna-hem.gif) | Chalk marks become three flood lines. The first reaches the lane on 39. |
| [Fira Clove](../../../docs/animation/fira-clove.gif) | The calico springs at a signal from the basket on 41. |
| [Otto Lint](../../../docs/animation/otto-lint.gif) | He lifts the cup to listen before the push on 34. |
| [Sump Jaw](../../../docs/animation/sump-jaw.gif) | The jaw rests on the ground for seven frames before the pivot carries it across the lane on 44. |
| [Mildew Lantern](../../../docs/animation/mildew-lantern.gif) | Two flashes on 11 and 28 precede the lash on 44. |
| [Threadbare Mouser](../../../docs/animation/threadbare-mouser.gif) | The buttons vanish and the tail twitches. The pounce reaches the lane on 39. |
| [Damar Root](../../../docs/animation/damar-root.gif) | The first of seven glazed tiles reaches the far side on 37. |
| [Pia Loam](../../../docs/animation/pia-loam.gif) | The skillet opens and the first curl of steam reaches the lane on 39. |
| [Elior Thimble](../../../docs/animation/elior-thimble.gif) | He holds the eye of a grate pin to the light before the turn on 27. |
| [Grate Shadow](../../../docs/animation/grate-shadow.gif) | The shadow moves first. The paws lift on 28 for the pounce on 36. |
| [Copper Pipe Crawler](../../../docs/animation/copper-pipe-crawler.gif) | The plates rise from tail to head before the fangs drop on 42. |
| [Mortar Slug](../../../docs/animation/mortar-slug.gif) | The wet line retreats along the foot before the slide on 40. |
| [Iris Jut](../../../docs/animation/iris-jut.gif) | A charcoal anchor peels away from the page and crosses the lane on 34. |
| [Viko Plank](../../../docs/animation/viko-plank.gif) | The end of the boxwood measure opens on 41. |
| [Enna Hake](../../../docs/animation/enna-hake.gif) | The satchel swings through the lane on 29. |
| [Solvi Reel](../../../docs/animation/solvi-reel.gif) | The brass loop reaches the end of its cable on 38. |
| [Slipway Gull](../../../docs/animation/slipway-gull.gif) | The narrow foot plants on 31. The crossed bill follows on 35. |
| [Pulley Widow](../../../docs/animation/pulley-widow.gif) | The weighted knot drops from the turning reel on 46. |
| [Foghorn Wailer](../../../docs/animation/foghorn-wailer.gif) | Three throats open in sequence. The cone of mist reaches its full extent on 48. |
| [Hull Rasp](../../../docs/animation/hull-rasp.gif) | A short scrape marks the line of the slide on 38. |
| [Faron Lusk](../../../docs/animation/faron-lusk.gif) | His jaw drops. The quay call arrives on 41 with two fading echoes on 47 and 53. |
| [Wenna Slip](../../../docs/animation/wenna-slip.gif) | The roll of the shoulder sends a checked curtain across the lane on 37. |
| [Gerrit Pool](../../../docs/animation/gerrit-pool.gif) | He tests a strip of paper. The scent reaches the far side on 32. |
| [Chainclaw Lobster](../../../docs/animation/chainclaw-lobster.gif) | The hinged claws close the loop of chain on 43. |
| [Coil Sail Adder](../../../docs/animation/coil-sail-adder.gif) | The four panels fill with wind before the fangs dart forward on 37. |
| [Bilge Glutton](../../../docs/animation/bilge-glutton.gif) | Tar bubbles swell on the throat. The landing starts a ripple on 44. |
| [Ludo Quay](../../../docs/animation/ludo-quay.gif) | Ludo turns the key. Six letters spill out and the first arrives on 37. |
| [Tess Drail](../../../docs/animation/tess-drail.gif) | A short sounding tap precedes the underarm knock on 33. |
| [Sana Blot](../../../docs/animation/sana-blot.gif) | The signal flag unwinds and snaps across the lane on 35. |
| [Rope Rat Kinglet](../../../docs/animation/rope-rat-kinglet.gif) | The rope pulls straight before the leap. The jaws close on 39. |
| [Ballast Brawler](../../../docs/animation/ballast-brawler.gif) | Slack runs out between the fists. The middle link arrives on 47. |
| [Docklamp Mosquito](../../../docs/animation/docklamp-mosquito.gif) | Six lantern chambers brighten before the wick darts out on 33. |
| [Aden Gull](../../../docs/animation/aden-gull.gif) | The wheel turns. Amber wax flies from the rim on 27 and crosses the lane on 35. |
| [Marnie Bale](../../../docs/animation/marnie-bale.gif) | The glass float trails the lean and swings underhand on 39. |
| [Kito Varn](../../../docs/animation/kito-varn.gif) | Watch the oil move inside the flask. The swing lands on 26. |
| [Vaila Dray](../../../docs/animation/vaila-dray.gif) | Both hands roll the sieve before the rim crosses the lane on 31. |
| [Shingle Snatcher](../../../docs/animation/shingle-snatcher.gif) | The pale stone slides uphill before the claw snaps on 42. |
| [Rip Current Eel](../../../docs/animation/rip-current-eel.gif) | The fins turn edge on before the jaws close on 40. |
| [Brineglass Limpet](../../../docs/animation/brineglass-limpet.gif) | The rim rocks over the foot. The rush arrives on 39. |
| [Surf Scraper](../../../docs/animation/surf-scraper.gif) | Sand scatters off the wing. The broad sweep arrives on 37. |
| [Orrel Lash](../../../docs/animation/orrel-lash.gif) | Both hands spread the net. The far seam reaches the lane on 38. |
| [Hetty Greyfin](../../../docs/animation/hetty-greyfin.gif) | The pan rises to her shoulder and sweeps across on 28. |
| [Faye Lorn](../../../docs/animation/faye-lorn.gif) | Three compass roses fan out. The middle one crosses the lane on 38. |
| [Shoreline Auger](../../../docs/animation/shoreline-auger.gif) | The spiral of bubbles dies away before the limestone teeth arrive on 36. |
| [Paddlejaw Diver](../../../docs/animation/paddlejaw-diver.gif) | A tail slap on 30 precedes the low bite on 49. |
| [Kelp Cloak Crane](../../../docs/animation/kelp-cloak-crane.gif) | Twenty strands of kelp lift before the low bill strike on 36. |
| [Brina Shoal](../../../docs/animation/brina-shoal.gif) | The cord spins the drill above the shell as Brina steps forward on 31. |
| [Tomis Reef](../../../docs/animation/tomis-reef.gif) | Six wet slips fly off the screen. The first reaches the lane on 37. |
| [Sae Dune](../../../docs/animation/sae-dune.gif) | The trumpet dips on 31 and a crest of shingle breaks on 40. |
| [Spur Shell Hound](../../../docs/animation/spur-shell-hound.gif) | Watch the lower shoulder. A spur swings out on 43. |
| [Tide Tassel](../../../docs/animation/tide-tassel.gif) | Eighteen chains contract into a narrow bundle and fan out on 40. |
| [Keel Cat](../../../docs/animation/keel-cat.gif) | Driftwood fins fold flat and the tail sweeps across before the pounce on 40. |
| [Pavo Silt](../../../docs/animation/pavo-silt.gif) | Watch for slack in the line before the weight swings forward on 35. |
| [Yara Speargrass](../../../docs/animation/yara-speargrass.gif) | The cactus opens into a coral bloom. The pollen reaches the lane on 37. |
| [Dov Hearn](../../../docs/animation/dov-hearn.gif) | Both hands tip the dial to catch light on 41. |
| [Uma Serr](../../../docs/animation/uma-serr.gif) | Follow the guide’s hand as she signals with the crook on 35. |
| [Thirst Wicker](../../../docs/animation/thirst-wicker.gif) | Fifteen cups swing as the cage twists. The long fingers rake across the center on 39. |
| [Gnomon Stalker](../../../docs/animation/gnomon-stalker.gif) | The spine tips forward and the charge lands on 38. |
| [Salt Lather Jackal](../../../docs/animation/salt-lather-jackal.gif) | Salt foam stands up along the neck. The feint leads into a bite on 44. |
| [Oasis Blister](../../../docs/animation/oasis-blister.gif) | One sac fills at the expense of the other. Watch the takeoff on 26 and the landing on 35. |
| [Esme Clast](../../../docs/animation/esme-clast.gif) | The pencil traces two suns. The first reaches the lane at 39 and the reflection follows a frame later. |
| [Rik Vial](../../../docs/animation/rik-vial.gif) | A sweep of the coiled forearm sends a crescent of water out on 38. |
| [Nara Shale](../../../docs/animation/nara-shale.gif) | Four bells pivot as the board reaches forward on 32. |
| [Sunsplit Glider](../../../docs/animation/sunsplit-glider.gif) | Mica flashes across the two fins in sixteen steps. The glide reaches its lowest pass through the lane on 39. |
| [Drywell Skink](../../../docs/animation/drywell-skink.gif) | Watch the fan rattle between 8 and 20. It spreads on 26 and the skink lunges through the lane on 35. |
| [Rattle Husk](../../../docs/animation/rattle-husk.gif) | The pincers freeze on 10. The seeds rattle inside the capsule and the tail swings down on 43. |
| [Tarin Foss](../../../docs/animation/tarin-foss.gif) | The vial lifts as the lantern swings through the lane on 30. |
| [Ola Kern](../../../docs/animation/ola-kern.gif) | Watch for the raised knee. The sandal kick sends salt ahead on 34. |
| [Brami Dove](../../../docs/animation/brami-dove.gif) | The hand opens and the first drop of shade reaches the lane at 35. |
| [Whitepan Viper](../../../docs/animation/whitepan-viper.gif) | The crown sheds salt and the head uncoils to full reach on 38. |
| [Crust Stepper](../../../docs/animation/crust-stepper.gif) | The forehoof hangs in the air. The crack travels out from the hoof to land on 47. |
| [Dune Flask Beetle](../../../docs/animation/dune-flask-beetle.gif) | The empty side rises first. Six legs tuck along the rim and open again as the roll lands on 42. |
| [Taney Bell](../../../docs/animation/taney-bell.gif) | Both ends of the thread stay joined through the snap at 36. |
| [Rem Vell](../../../docs/animation/rem-vell.gif) | The book stays tucked in as the brass star advances at 33. |
| [Ysol Knot](../../../docs/animation/ysol-knot.gif) | The falling rope reaches the lane at 36. |
| [Dara Quin](../../../docs/animation/dara-quin.gif) | Seven chalk marks rise from the rubbing. The first one lands at 37. |
| [Bell Dust Bat](../../../docs/animation/bell-dust-bat.gif) | The wing membranes fold inward and the jaw reaches forward at 34. |
| [Folio Stalker](../../../docs/animation/folio-stalker.gif) | Twelve hinged pages lift as the forelegs close at 42. |
| [Pew Rail Ram](../../../docs/animation/pew-rail-ram.gif) | The bent hoof signals the charge. Contact is at 34. |
| [Chantry Threadworm](../../../docs/animation/chantry-threadworm.gif) | Watch the red cord draw tight. The mouth surges forward and the middle of the cord rises on 41. |
| [Gwena Moss](../../../docs/animation/gwena-moss.gif) | The willow basket rises as Gwena sweeps a bunch of lavender through the lane at 30. |
| [Pal Aster](../../../docs/animation/pal-aster.gif) | He braces the board and drives the free palm forward at 32. |
| [Sel Ard](../../../docs/animation/sel-ard.gif) | Both hands tip seven slates. The first ring arrives at 34. The two echoes at 37 and 40 do no additional damage. |
| [Vault Waxwing](../../../docs/animation/vault-waxwing.gif) | Watch the ten hanging seals turn under the wings. Both feet reach forward as the beak lands at 48. |
| [Vellum Spinner](../../../docs/animation/vellum-spinner.gif) | The thread lifts at both ends at 20. The center snaps forward at 33. |
| [Cloister Burrower](../../../docs/animation/cloister-burrower.gif) | The green tile lifts at 17. The forepaws scrape twice and the badger lands through loose grout on frame 38. |
| [Dell Oriel](../../../docs/animation/dell-oriel.gif) | Both palms hold the press as it rises to the shoulder and drives forward at 32. |
| [Runa Folden](../../../docs/animation/runa-folden.gif) | Wax flies over the tray rim. Follow the first drop to the target at 39. The taper lights in Victory. |
| [Ivo Nesset](../../../docs/animation/ivo-nesset.gif) | Ivo taps the short pipe and the expanding resonance crosses the target at 37. |
| [Margin Nibbler](../../../docs/animation/margin-nibbler.gif) | The collar lifts in a wave before takeoff at 26. The bite lands at 34 and the backward hop starts at 46. |
| [Chapel Echo](../../../docs/animation/chapel-echo.gif) | The two rings touch down at 26 and 45 on opposite sides of center. |
| [Organ Pipe Viper](../../../docs/animation/organ-pipe-viper.gif) | The tallest pipe sounds at 7 and a shorter pipe answers at 20, before the strike at 34. |
| [Zera Wicklow](../../../docs/animation/zera-wicklow.gif) | Follow the arc of ink as it crosses the target at 35. |
| [Hett Sorn](../../../docs/animation/hett-sorn.gif) | The wedge passes behind him at 22 and scatters twelve chips on the downswing at 34. |
| [Nima Cinder](../../../docs/animation/nima-cinder.gif) | The brass case swings and a plume of frost reaches the target at 33. |
| [Keir Cobb](../../../docs/animation/keir-cobb.gif) | The red glove leaves the pack strap. Watch the shoulder drive forward at 25. |
| [Ash Ladle Golem](../../../docs/animation/ash-ladle-golem.gif) | The scoop digs into the ground at 23. Follow the broad sweep at 45. |
| [Crucible Scuttler](../../../docs/animation/crucible-scuttler.gif) | The claws lift higher with each rap at 14, 25 and 36. Both strike the floor at 42 and stay planted through 47. |
| [Cinder Sieve Worm](../../../docs/animation/cinder-sieve-worm.gif) | The furnace mouth rises at 21 and snaps down at 42. The tail curls away from the teeth. |
| [Ventwing Rook](../../../docs/animation/ventwing-rook.gif) | One wing covers the eye before takeoff at 19. The beak crosses the target at 39 and the feet land at 54. |
| [Inder Clay](../../../docs/animation/inder-clay.gif) | Follow the palm under the wire-bound pot through the sweep at frame 28. |
| [Anis Bask](../../../docs/animation/anis-bask.gif) | The cobalt swallow leaves the brush at 31 and spreads its wings as it crosses the target at 39. |
| [Odo Spur](../../../docs/animation/odo-spur.gif) | The two hands twist in opposite directions. Follow the middle oil drop at 37. |
| [Kilnwhistle Runner](../../../docs/animation/kilnwhistle-runner.gif) | The rib pipes flare at 7, 13, 18 and 22. Watch the head drop and drive through at 38. |
| [Glaze Needle](../../../docs/animation/glaze-needle.gif) | Six legs tuck beneath the body. Follow the sting to the center at 34. |
| [Frit Skimmer](../../../docs/animation/frit-skimmer.gif) | The glass fins light in sequence. The body swings broadside at 40 and the tail curls through the recovery. |
| [Eska Rill](../../../docs/animation/eska-rill.gif) | The fingertip stays on the latch through frames 7–15 and 44–51. Watch the central glaze drop at 35. |
| [Cor Rindle](../../../docs/animation/cor-rindle.gif) | Both hands carry the rake low through the glass at 36. The shards skip forward and bounce. |
| [Tova Lye](../../../docs/animation/tova-lye.gif) | Watch both hands stay on the mould through the lunge at 26. |
| [Scoria Mauler](../../../docs/animation/scoria-mauler.gif) | Steam escapes the right nostril at 4–22. The head dips and drives up at 34. |
| [Flue Siphon](../../../docs/animation/flue-siphon.gif) | The pipe ears open, then the wings spread. The feet land at 40, hold through 48 and touch down again at 62. |
| [Slag Tapper](../../../docs/animation/slag-tapper.gif) | Compare both hammer tips against the floor. Left at 18, right at 35 and both together at 55. |
| [Pol Dew](../../../docs/animation/pol-dew.gif) | The lamp swings and seven wisps strike at 36. The planted ferrule should stay still in Idle. |
| [Iona Ness](../../../docs/animation/iona-ness.gif) | Watch the spade rise and drop to a low sweep at 35. |
| [Jori Wale](../../../docs/animation/jori-wale.gif) | The six combs open and turn horizontal at 32. Follow the earrings through recovery. |
| [Maud Weir](../../../docs/animation/maud-weir.gif) | The lifted knee peaks at 27, then the boot touches down at 36 before the wake spreads. |
| [Sedge Hook Heron](../../../docs/animation/sedge-hook-heron.gif) | The hooked bill dips at 22. The bird holds its supporting foot still as the neck unfolds to 36. |
| [Blackwater Slink](../../../docs/animation/blackwater-slink.gif) | The fin dips at 15 and sweeps past at 38. Inspect the alternating paw plants during the turn. |
| [Peatback Groundling](../../../docs/animation/peatback-groundling.gif) | The head withdraws into its shell. Check the transfer of weight between diagonal pairs before impact at 40. |
| [Drownlight Drifter](../../../docs/animation/drownlight-drifter.gif) | The low wick goes dark by 21. Watch the first ring reach the edge of the pool at 44. |
| [Deni Hush](../../../docs/animation/deni-hush.gif) | The jar opens. Check the spacing of the nineteen leech segments as the tip reaches the target at 36. |
| [Vera Hull](../../../docs/animation/vera-hull.gif) | The teal mesh spreads over twenty net panels. Check the outer knots at 33. |
| [Las Marr](../../../docs/animation/las-marr.gif) | The cane tests the ground at 19. Only the bell strike at 38 expands the rings. |
| [Eelgrass Strangler](../../../docs/animation/eelgrass-strangler.gif) | The loop tightens at 23 and the neck straightens into a bite at 39. |
| [Mudbell Toad](../../../docs/animation/mudbell-toad.gif) | A low bell touches the water at 34. The pressure wave reaches the Warden at 40. |
| [Rush Loom Spider](../../../docs/animation/rush-loom-spider.gif) | The woven fan folds left at 23, opens fully and releases three slivers across the lane at 39. |
| [Etta Gorse](../../../docs/animation/etta-gorse.gif) | Watch the fork stay planted in Idle. The heel reaches chest level at 33 and scatters embers. |
| [Lev Mote](../../../docs/animation/lev-mote.gif) | The rising palm is centered at 34. The spray follows the fingers while the bailer stays on his back. |
| [Orsa Glint](../../../docs/animation/orsa-glint.gif) | The two grips retain the mat and shuttle. The five fringe chains lead the attack at 29. |
| [Reedjaw Skulker](../../../docs/animation/reedjaw-skulker.gif) | Check the reed crown as the jaws open and the tail counterbalances the lunge to 36. |
| [Bog Lantern Fly](../../../docs/animation/bog-lantern-fly.gif) | The emitting cells shrink from 12 to 25 and expand before the swoop reaches the Warden at 38. |
| [Mire Bucket Crab](../../../docs/animation/mire-bucket-crab.gif) | The raised arm opens to the outside. The paddle sweeps across the center at 32 while the handle tips back. |
| [Tilla Dane](../../../docs/animation/tilla-dane.gif) | Follow the grip through 26, then the throw at 34. The root just touches the ground at 40 before it skips. |
| [Amos Bracken](../../../docs/animation/amos-bracken.gif) | The folding square opens and holds its tip at the same point from 28 through 31. |
| [Jana Vetch](../../../docs/animation/jana-vetch.gif) | Check the whistle against the lips on frames 18–36 and the leading pulse at 32. |
| [Kell Oren](../../../docs/animation/kell-oren.gif) | The first short measure at 19 ends with a visible withdrawal. Only the longer reach at 37 scores. |
| [Coffin Clicker](../../../docs/animation/coffin-clicker.gif) | The shell clicks shut at 18. Track the weight transfer from claws to head and shell studs on the roll to frame 43. |
| [Ditchfold Creeper](../../../docs/animation/ditchfold-creeper.gif) | The hooked feeler leads the wave. At 41 check the jaws against the ends of the moving rows of legs. |
| [Standing Stone Walker](../../../docs/animation/standing-stone-walker.gif) | Both sets of fingertips plant by 38. The thorns rise in pairs and reach the player at 46. |
| [Iben Rusk](../../../docs/animation/iben-rusk.gif) | Seeds leave the raised hand at 29. Check their position at 39 and match the six shoots to the landing spots. |
| [Rhea Oat](../../../docs/animation/rhea-oat.gif) | The lower comb sweeps forward at 24. Watch the higher one clear the fleece as she bows. |
| [Noll Brace](../../../docs/animation/noll-brace.gif) | Both hands follow the shaft as the mallet strikes at 34 and rebounds at 35. |
| [Shale Pincer](../../../docs/animation/shale-pincer.gif) | Check the gravel tail above the shoulder as the wide claw closes at 34. |
| [Wreath Sifter](../../../docs/animation/wreath-sifter.gif) | The ribbon shakes before takeoff. The bird dives at 36 and takes its weight again at 48. |
| [Fence Runner](../../../docs/animation/fence-runner.gif) | Follow the dip of the head and the turn of five barbs. At 30 they cross the lane in a staggered row. |
| [Eris Holt](../../../docs/animation/eris-holt.gif) | At 31 the longer survey point plants. It stays fixed as the short point touches at 33. |
| [Perrin Lark](../../../docs/animation/perrin-lark.gif) | The mallet meets the stone at 30. Check the trajectory of the chips six frames later. |
| [Siv Harrow](../../../docs/animation/siv-harrow.gif) | The free hand leaves the belt as the narrow blade rises through the center at 23. |
| [Mound Knocker](../../../docs/animation/mound-knocker.gif) | The forefeet stamp at 13. Compare the split kicks at 33 and 39. Only the second costs HP. |
| [Barrow Breaker](../../../docs/animation/barrow-breaker.gif) | The long claws scoop at 32. Track the seventeen gravel clods through frame 37. |
| [Rutted Ripper](../../../docs/animation/rutted-ripper.gif) | Follow the open jaw into the rush and check the closing bite at 34 against the center line. |

## Harl Tench

Open the separate `afterward-studio/harl_tench/model.glb` with the studio editor. Keep the neighboring face-points.json with its 468 landmarks and the original front and back paintings in the restored tree. [Watch the lunge](../../../docs/animation/harl-tench.gif). Follow the two throat joints as the fins open and fold at different speeds. Check the neck against the collar at frame 34. The cloak has weighted panels and a retained net. The net follows the shoulders and can pass into the outer folds.

## Tinder Prowler

[Watch the wheel](../../../docs/animation/tinder-prowler.gif). The left and right pairs of paws take turns supporting the spin. The mane casts seventeen separate sprays of sparks as the hips turn through 360 degrees. Check the snarl and the curve of the tail at frame 44. The courtyard uses a circular warning and one impact.

## Sootpot Brute

[Watch the double rattle and slam](../../../docs/animation/sootpot-brute.gif). The flue tilts separately from the iron firebox. Check the grate against its housing at frames 15 and 28, then both fists at 39. The pointed boot trim must stay clear of the floor through the crouch.

## Pump Leech

[Watch the pressure wave](../../../docs/animation/pump-leech.gif). Follow the swelling past the broken collar and up the loop. It reaches segments 7, 15 and 22 in order, then the mouth extends at frame 33. Both openings have depth. The collar stays anchored and the lower coil keeps its floor contact. Inspect the vents along the inside of the arch and the brass ring under the cuff.

## Cinder Snout

[Watch the two rooting scrapes and rush](../../../docs/animation/cinder-snout.gif). The restored candidate stands diagonally to the camera. Check the four ankle pivots from below, particularly the far forefoot that had no weights. The second dip ends around frame 30. All four feet leave the ground on frames 32–35, then the front hooves catch the weight. The return uses alternating diagonal pairs. Inspect the ember eyes under the bristled brows and the enamel ridges on the two curved tusks at full extension.

## Cairn Rack

[Watch the crown sweep](../../../docs/animation/cairn-rack.gif) rendered from the exported GLB at half the source frame rate. The model carries six Blender actions at 24 fps. Attack takes 42 frames, including the counterturn through frame 16 and the low sweep around frames 26–31. Idle and Move loop in place. Hit, Yield and Victory play once. The short beam faces the opening described in the encounter text. The bestiary links to its Sill Yard encounter.

## Bread Mite Swarm

[Watch the swarm move](../../../docs/animation/bread-mite-swarm.gif) rendered from the exported GLB. The adult plants alternating groups of three legs. Eleven smaller animals have separate controls and converge in four waves. Each juvenile plants alternating sets of three feet. The 30-frame Attack draws the group in before the adult lunges and the juveniles follow. The other clips are Idle, Move, Hit, Victory and Yield. These actions ship in the gallery download.

## Shutter Gnawer

[Watch the crouch and bite](../../../docs/animation/shutter-gnawer.gif) rendered from the exported GLB. The studio candidate already has the slats. Keep those pieces and their rig when restoring the scene. The head snaps after the front feet lift. The tail follows the body in three sections. Check the tip against the floor when changing the crouch.

## Rooftile Lurker

[Watch the tile warning](../../../docs/animation/rooftile-lurker.gif). Two rows of plates rise before the slide. Check the forefeet on landing and the spurs along the hooked tail. Both this model and Shutter Gnawer use stride.py for leg placement.

## Tallow Flutter

[Watch the wax drop](../../../docs/animation/tallow-flutter.gif). The hindwings fold after the upper wings. Eight beads follow the moving scalloped edges until release, then retain their launch velocity and fall under gravity. Check frame 40 for the flattened pools. The drops are visual only and have no assigned gameplay collision.

## Chimney Kite

[Watch the fork close before the dive](../../../docs/animation/chimney-kite.gif). The painting shows the bird looking over its shoulder. The head turns into flight in Attack, then returns to its watch pose after the flare. The talons sit above the two streaming feathers. Allow space beneath the feet when placing the bird on a chimney.

## Hearth Draft

Both hearth.py and cinder.py call reverse_paint.py to resample their rear paintings in bind space. Preserve the original UV charts and keep the restored march-back-paintings folder next to each blend. Recheck the hood and the crest from behind before export.

[Watch the ash gust](../../../docs/animation/hearth-draft.gif). Sixteen groups of ash spiral up from below the face. The head dips as the gust fans out, followed by the suspended grate. The ash travels independently of the smoke body and carries no damage volume. Check the turn around frames 19–28 in the 52-frame attack.

## Bodil Knell

[Watch the bell swing](../../../docs/animation/bodil-knell.gif). Restore the studio archive as above and pass `$out/restored/afterward-studio/bodil_knell/model.glb` to edit_actor.py for the bell keeper. Run knell.py on that blend. Watch the delayed clapper as the inverted head reverses. Check that the sleeves follow the wrists and the bells return to rest after two swings in Victory.

## Mavis Latch

[Watch the double knock and opening](../../../docs/animation/mavis-latch.gif). Run latch.py on the restored studio blend. It runs studio-heads.py first, then binds the brass pulls to the shutter hinges and the pleated bib between the inner face and the chest. Check both hands on frames 18–26 of Attack. The gallery model carries all six actions.

## Hearthmere trades

[Leda Pike](../../../docs/animation/leda-pike.gif) releases the chickadee from her glove. At frame 28 it crosses the lane in front of her. Check the cheek beneath the fringe in profile, the individual wingbeats and the return to the glove. The bird is small enough that its toes disappear from the yard camera.

[Noam Flint](../../../docs/animation/noam-flint.gif) carries a load of charcoal in a woven hod. The source lacked usable face landmarks, so flint.py builds the portrait directly from measured cross sections. Check the hand on the strap, the staff grip and the delay in the basket as he plants his feet.

[Cato Cress](../../../docs/animation/cato-cress.gif) lifts the wicker basket and swings its scale out. His pan reaches full extension at frame 30. Check the chain length at both extremes. The grip pivots at the wrist to keep the basket level.

[Bess Arn](../../../docs/animation/bess-arn.gif) braces her copper elbow against her hip as the other hand brings the forked pump key forward. Check the rolled cuff and hand contact at frame 22. Use pump.py on the original candidate.

Run seed_and_soot.py on the restored scene of [Mira Croft](../../../docs/animation/mira-croft.gif) or use kiver.py for [Fenn Kiver](../../../docs/animation/fenn-kiver.gif). It runs trades.py before binding the props. Mira’s seventeen kernels leave her open palm in a fan and reach the ground between frames 38 and 45. The individual grains are visual details. Fenn’s three straps swing from the brush grip and settle at different times. Check the tips at full extension.

Run hearthmere.py on each restored studio scene. It builds on alma.py and studio-heads.py. [Alma’s sweep](../../../docs/animation/alma-tern.gif) takes 38 frames. Inspect her cuff at the high point and the heel of the peel during recovery. [Joss’s brace](../../../docs/animation/joss-ell.gif) takes 32 frames. Check the grip along the sloping rail, the turned coat edge behind the window and the rear calf beneath the hem.


[Una Dorr](https://gostrogis.github.io/HOLLOW-MARCH-WEB/models/?entry=cast%2Funa_dorr) carries the crescent peel in her hand. [Halric Penn](https://gostrogis.github.io/HOLLOW-MARCH-WEB/models/?entry=cast%2Fhalric_penn) carries a folded letter and a case that swings from a separate control. Select View in 3D and use the animation selector and scrubber to check the grips and follow-through. Both have Sill Yard encounters.

## Check exported actions

Run this on the studio submission directory for each animated actor, or pass the archived GLB directly. The test checks the six action durations at 24 fps, finite pose matrices, motion on the head and each juvenile, and matching endpoints on loops, attacks and hits. The Lurker, Kite, Draft and Flutter are checked for floor penetration. Each wax bead must spread on the floor, with separate landing times across the group. The tradespeople, Pump Leech, Tinder Prowler, Sootpot Brute, Cinder Snout, all reviewed Afterward mutants have a one-millimetre floor contact check on every frame across all skinned meshes, except for the four airborne frames in Cinder Snout’s rush. The test also checks that Alma’s peel, Joss’s frame and Mavis’s shutters stay fixed relative to their respective hands. Victory and Yield intentionally hold their last pose.

```sh
for actor in mavis_latch bodil_knell harl_tench ebin_yoke nett_ower illa_rung dorra_clack carris_vane owey_rasp mila_thrum jeth_bow darr_woad sera_tillow uma_sallow orven_tack hesta_moor irin_baleen davo_keel fara_winn cella_under; do
  blender -b --python-exit-code 1 -P tools/gallery/march-sculpt/check-actions.py -- \
    "../HOLLOW-MARCH-MUTANTS/submissions/$actor/model.glb" || exit 1
done
for actor in romi_hay galen_sedge yetta_crowl soren_rooke dilan_mire mera_glade tollin_fern asha_burr borin_dace clara_tuff lissi_dell rolm_thaw evan_truss neve_wren juna_hem fira_clove otto_lint damar_root pia_loam elior_thimble iris_jut viko_plank enna_hake solvi_reel faron_lusk wenna_slip gerrit_pool ludo_quay tess_drail sana_blot aden_gull marnie_bale kito_varn vaila_dray orrel_lash hetty_greyfin faye_lorn brina_shoal tomis_reef sae_dune pavo_silt yara_speargrass dov_hearn uma_serr esme_clast rik_vial nara_shale tarin_foss ola_kern brami_dove taney_bell rem_vell ysol_knot dara_quin gwena_moss pal_aster sel_ard dell_oriel runa_folden ivo_nesset zera_wicklow hett_sorn nima_cinder keir_cobb inder_clay anis_bask odo_spur eska_rill cor_rindle tova_lye pol_dew iona_ness jori_wale maud_weir deni_hush vera_hull las_marr etta_gorse lev_mote orsa_glint tilla_dane amos_bracken jana_vetch kell_oren iben_rusk rhea_oat noll_brace eris_holt perrin_lark siv_harrow cato_cress leda_pike noam_flint bess_arn mira_croft fenn_kiver alma_tern joss_ell una_dorr halric_penn; do
  blender -b --python-exit-code 1 -P tools/gallery/march-sculpt/check-actions.py -- \
    "../HOLLOW-MARCH-PEOPLE/submissions/$actor/model.glb" || exit 1
done
for actor in cartshade_harrier saddleburr_clinger gravel_fan_moth wayside_shoveller milepost_mimic thistle_charger road_ribbon_serpent rut_antler wheelcap_weevil axle_crook slate_vein_skitter understep_flitter brick_dust_borer floodchain_haunt sump_jaw mildew_lantern threadbare_mouser grate_shadow copper_pipe_crawler mortar_slug slipway_gull pulley_widow foghorn_wailer hull_rasp chainclaw_lobster coil_sail_adder bilge_glutton rope_rat_kinglet ballast_brawler docklamp_mosquito shingle_snatcher rip_current_eel brineglass_limpet surf_scraper shoreline_auger paddlejaw_diver kelp_cloak_crane spur_shell_hound tide_tassel keel_cat thirst_wicker gnomon_stalker salt_lather_jackal oasis_blister sunsplit_glider drywell_skink rattle_husk whitepan_viper crust_stepper dune_flask_beetle bell_dust_bat folio_stalker pew_rail_ram chantry_threadworm vault_waxwing vellum_spinner cloister_burrower margin_nibbler chapel_echo organ_pipe_viper ash_ladle_golem crucible_scuttler cinder_sieve_worm ventwing_rook kilnwhistle_runner glaze_needle frit_skimmer scoria_mauler flue_siphon slag_tapper sedge_hook_heron blackwater_slink peatback_groundling drownlight_drifter eelgrass_strangler mudbell_toad rush_loom_spider reedjaw_skulker bog_lantern_fly mire_bucket_crab coffin_clicker ditchfold_creeper standing_stone_walker fence_runner shale_pincer wreath_sifter mound_knocker barrow_breaker rutted_ripper tinder_prowler sootpot_brute pump_leech cinder_snout hearth_draft cairn_rack bread_mite_swarm shutter_gnawer rooftile_lurker chimney_kite tallow_flutter; do
  blender -b --python-exit-code 1 -P tools/gallery/march-sculpt/check-actions.py -- \
    "../HOLLOW-MARCH-ENEMIES/submissions/$actor/model.glb" || exit 1
done
```

For a WebGL check, run the game loader against the same exports. Each of the six clips must change the rendered image from its own opening pose. The numbers are peak changed pixel counts at four sample times. Inspect the motion separately for foot contact, clipping and timing.

```sh
ACTOR_REVIEW_BROWSER=$(command -v chromium) node tools/gallery/march-sculpt/check-playback.mjs \
  ../HOLLOW-MARCH-ENEMIES/submissions/chimney_kite/model.glb \
  ../HOLLOW-MARCH-PEOPLE/submissions/una_dorr/model.glb
```

## Add a reviewed opponent

After promotion, run `node tools/gallery/pin-models.mjs ../HOLLOW-MARCH-production --index`
with the production checkout and matching LFS objects available. This reconciles
archive revisions, refreshes the clip index and fits travelling gear. Review the
resulting [clip ledger](../../../site/fight/march-clips.json), [sockets](../../../site/fight/road-sockets.json)
and the appropriate [March](../../../site/fight/march-opponents.mjs) or
[catalog](../../../site/fight/legacy-opponents.mjs) profile.

Build with `pnpm build:gallery`, then run `pnpm test:gallery`. In the
[yard](../../../docs/SILL-YARD.md), choose the fighter as player and opponent,
check the selected equipment through the full action and compare the warning
with visible contact. A catalog portrait alone does not unlock combat.

### Repeat a production check after adding more actors

The default commands above still read every reviewed model. If you have a clean
`actor-production` checkout at the exact catalog revision, you can save local
receipts for three costly checks. Start with a full run and hydrated GLBs.

```sh
node tools/gallery/pin-models.mjs ../HOLLOW-MARCH-production --index --record-verified
node tools/gallery/test-human-arts.mjs ../HOLLOW-MARCH-production/actor-production --record-verified
node tools/gallery/test-beast-arts.mjs ../HOLLOW-MARCH-production/actor-production --record-verified
```

On a later promotion, pass `--changed-only` in place of `--record-verified`
to each command. The production checkout stores the three `yard-*.json` files
locally in its Git directory. Keep those files private to the checkout where
the checks succeeded. Each command checks the pinned manifest and the Git
blob ID of the exact LFS pointer in HEAD. It can reuse a result only when
the model digest, byte count, relevant inputs and validator versions match.
New or changed actors still need their GLBs. Keep bundled actors, older
revision pins and any actors needing new equipment fits available too.

If the checker or runtime changes, hydrate the affected models before retrying.
If you lose a receipt, run the full commands above to recreate it. Omit both
flags to read the original files without relying on receipts. Continue the
gallery, equipment, visual review and combat checks on every release.

## Compare the catalog

After building the gallery, run `python3 tools/gallery/march-sculpt/catalog-sheets.py /tmp/catalog-review` with Pillow installed. Each row has the design painting, front, side, rear and combat angle. Use a fresh output folder per run. Add `--blockouts` to isolate public March GLBs whose bytes still match the original studies. That filter misses poor sculpts outside March and any model that changed without a visual improvement. Use the full sheets for the broader review and verify suspect silhouettes in Blender.

On the December 12 pass the first repairs outside the original handoff priorities include Mira Croft, Fenn Kiver and Bread Mite Swarm. Sootpot Brute now carries a different crust of cooled slag on each arm. Compare Tinder Prowler next. Check the custom Afterward stages before starting from any mutant blockout.

Outside March, inspect Orderless Pikeman, Deacon Halix, Canoness Vael, Cathedral Stag and Mother Nacre in profile. Their sampled skinned mesh depths in the Blender rest pose were 9.5%, 11.9%, 12.6%, 14.8% and 15.5% of height respectively. A narrow bounding box can reflect orientation, props or the painted design. Compare the anatomy under motion before changing these assets.

## Earlier catalog actors

The twelve restored originals are kept alongside their animated successors in the production archive. Use the static authored GLB as input. The original study and the action set share a directory, with the action set in the courtyard subdirectory. Blender 4.3.2 and the helper files in this directory are required.

| Study | Script | Second joint | Motion review |
| --- | --- | --- | --- |
| [Cathedral Stag](../../../docs/animation/cathedral-stag.gif) | cathedral.py | neck | The opposite hoof pairs rise at 8 and 24 in Move. The cracked pane and empty station are intentional. |
| [Aisle Floater](../../../docs/animation/aisle-floater.gif) | aisle.py | halo | The two waterlines advance with the torso. Inspect the hem on the lunge and during Yield. |
| [Orderless Pikeman](../../../docs/animation/orderless-pikeman.gif) | orderless.py | banner.cloth | The linen bridge follows both ankles and the wrist loop bends toward the knee. |
| [Deacon Halix](../../../docs/animation/deacon-halix-bell-of-noon.gif) | halix.py | wing.L | Both feet stay airborne while the ribs open and the rings spread. |
| [Mother Nacre](../../../docs/animation/mother-nacre-open-rib.gif) | nacre.py | rib.L | The three pairs of arms surround a deep hollow. Inspect the pearl seam and the lower hands from behind. |
| [Canoness Vael](../../../docs/animation/canoness-vael-kindly-knife.gif) | vael.py | Veil | Check the separation of the leaves through Attack and Yield. All six lights should return to the hand by 59. |
| [Armistice Giant](../../../docs/animation/armistice-giant.gif) | armistice.py | mask.1 | The two envoys cant in opposite directions. The truce border reaches 1.5 m at 46. |
| [Razorwing Moth](../../../docs/animation/razorwing-moth.gif) | razorwing.py | wing.L | The wings meet at 21. The fan leaves the body at 31 and strikes at 37. |
| [Marshlight Midwife](../../../docs/animation/marshlight-midwife.gif) | midwife.py | mask.left | The mask parts and the lights drift beyond the palms to meet the Warden at 40. |
| [Ash Husk](../../../docs/animation/ash-husk.gif) | husk.py | Jaw | Check the two grazes at 25 and 32 and the committed reach at 41. |
| [The Unentered](../../../docs/animation/the-unentered.gif) | unentered.py | tablet.2 | Seven tablets turn edge on at 31. Watch the ash at 44. |
| [Teth Varo](../../../docs/animation/teth-varo.gif) | varo.py | lid | The gloved hands retain the case and staff as the seal expands at 36 and disappears by 56. |

For example, use a sparse checkout of actor-production with the relevant draft and manifest in ../HOLLOW-MARCH-production. Restore the LFS files before opening them.

```sh
dir=../HOLLOW-MARCH-production/actor-production/work/actor-drafts/bestiary/aisle_floater
out=$(mktemp -d)/aisle_floater
mkdir -p "$out"
scripts=tools/gallery/march-sculpt
blender -b --python-exit-code 1 -P "$scripts/aisle.py" -- "$dir/aisle-floater-authored.glb" "$out/model.glb"
blender -b --python-exit-code 1 -P "$scripts/check-actions.py" -- "$out/model.glb"
blender -b --python-exit-code 1 -P "$scripts/review-views.py" -- "$out"
export ACTOR_REVIEW_BROWSER=$(command -v chromium)

node "$scripts/check-playback.mjs" --joints Head halo "$out"
```

Use the exact joint names in the Blender rig. The first joint writes
`webgl.json` and the second writes `clips.json`. Both receipts measure a
partial deformation of the same GLB and include all six clip checks.
Review the original painting, full motion and four distinct square views
of at least 480 pixels per side. In the output directory, write `review.json`
with `key`, `portrait`, `silhouette` and `rear` using the repository-relative
portrait path and observations from this revision.

For non-March actors, run the following from HOLLOW-MARCH after review.

```sh
python3 "$scripts/archive-action.py" stage ../HOLLOW-MARCH-production "$out"
```

Review the production diff, then commit and push the manifest and courtyard
directory on `actor-production`. The integration step checks the remote
revision before it writes catalog data to the main workspace.

```sh
python3 "$scripts/archive-action.py" integrate ../HOLLOW-MARCH-production "$out"
```

Finish with [the opponent checks](#add-a-reviewed-opponent).
For actors listed in the March studio ledgers, use the matching studio's
submission and promotion tools instead of `archive-action.py`.

### Glass and lacquer

Keep the original static GLBs in their respective catalog folders. For these studies, give the Blender script the path to the original GLB followed by the new output path. Use the same archive procedure as above. Keep the reflection and the brass edging visible through the regional color changes.

| Actor | Blender source | Loader joints | Motion |
| --- | --- | --- | --- |
| Mirror Beetle | mirrorbeetle.py | Head and Reflection | [Warning in the glass](../../../docs/animation/mirror-beetle.gif) |
| Lacquer Centipede | lacquer.py | Head and Jaw.L | [Wave and bite](../../../docs/animation/lacquer-centipede.gif) |

### The stolen discharge book

These Blender scripts take an output GLB path after `--`.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Hearthworm](../../../docs/animation/hearthworm.gif) | hearthworm.py | Heat.4 and Tip |
| [Maud Trefoil](../../../docs/animation/maud-trefoil.gif) | trefoil.py | Head and Pan |
| [Vathriel](../../../docs/animation/vathriel.gif) | vathriel.py | Head and Halo |

### Kiln hands and clock birds

See each script for the source study and output arguments.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Kiln Thrall](../../../docs/animation/kiln-thrall.gif) | kilnthrall.py | Head and Hammer |
| [Plaster Finch](../../../docs/animation/plaster-finch.gif) | plasterfinch.py | Head and Jaw |
| [Tick Wren](../../../docs/animation/tick-wren.gif) | tickwren.py | Head and Key |

### The drowned hand

These Blender scripts take an output GLB path after `--`.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Sump Ox](../../../docs/animation/sump-ox.gif) | sumpox.py | Head and Flood.1 |
| [Mother Ossua](../../../docs/animation/mother-ossua.gif) | ossua.py | Head and Lock.4 |

### A shadow and a clock

See each script for the source study and output arguments.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Mist Hare](../../../docs/animation/mist-hare.gif) | misthare.py | Head and Outline |
| [Winding Hare](../../../docs/animation/winding-hare.gif) | windinghare.py | Head and Ear.1 |

### Bread and petitions

See each script for the source study and output arguments.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Paten Tortoise](../../../docs/animation/paten-tortoise.gif) | patentortoise.py | Head and Jaw |
| [Vellum Tortoise](../../../docs/animation/vellum-tortoise.gif) | vellumtortoise.py | Head and Plaque.1.0 |

### The Reed Coven

See each script for the source study and output arguments.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Veksa Nine Masks](../../../docs/animation/veksa-nine-masks.gif) | veksa.py | Head and Jaw.4 |
| [Mother Of Reeds](../../../docs/animation/mother-of-reeds.gif) | reeds.py | Head and Living mask |

### The orchard and the mirror

See each script for the source study and output arguments.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Writ Stag](../../../docs/animation/writ-stag.gif) | writstag.py | Head and Harvest |
| [Shade Kite](../../../docs/animation/shade-kite.gif) | shadekite.py | Head and Talons.1 |

### The empty ward

These Blender scripts take an output GLB path after `--`.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Hush Ape](../../../docs/animation/hush-ape.gif) | hushape.py | Head and Ear.-1 |
| [The Long Father](../../../docs/animation/the-long-father.gif) | father.py | Head and Muzzle.1 |

### A cup in the desert

See each script for the source study and output arguments.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Falsewater Camel](../../../docs/animation/falsewater-camel.gif) | camel.py | Head and Pool |
| [Gilt Lamprey](../../../docs/animation/gilt-lamprey.gif) | giltlamprey.py | Head and Sucker |

### The passing of the hour

See each script for the source study and output arguments.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Grainshell](../../../docs/animation/grainshell.gif) | grainshell.py | Head and Midnight |
| [Drowned Deacon](../../../docs/animation/drowned-deacon.gif) | deacon.py | Head and Shoal.0 |

### The court at the ford

These Blender scripts take an output GLB path after `--`.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Halon Breck](../../../docs/animation/halon-breck.gif) | breck.py | Head and Wax |
| [Vessa Spurway](../../../docs/animation/vessa-spurway.gif) | spurway.py | Head and Horn |

### The wrong conjunction

See each script for the source study and output arguments.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Abbot Of Exact Words](../../../docs/animation/abbot-of-exact-words.gif) | abbot.py | Head and Stop |

### The signet and the eclipse

See each script for the source study and output arguments.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Oathless Scion](../../../docs/animation/oathless-scion.gif) | scion.py | Head and Signet |
| [Starved Seer](../../../docs/animation/starved-seer.gif) | seer.py | Head and Lens |

### The glazier and the surveyor

See each script for the source study and output arguments.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Pritch Glass](../../../docs/animation/pritch-glass.gif) | pritch.py | Head and Implement |
| [Vellin The Unwritten](../../../docs/animation/vellin-the-unwritten.gif) | vellin.py | Head and Line |

### Candles at the burnt door

These Blender scripts take an output GLB path after `--`.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Dripping Marten](../../../docs/animation/dripping-marten.gif) | marten.py | Head and Wick |
| [Bel Surn](../../../docs/animation/bel-surn.gif) | bel.py | Head and Spark |

### The wheel and the road

See each script for the source study and output arguments.

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Hobb Marr](../../../docs/animation/hobb-marr-shade-driver.gif) | hobb.py | Head and Wheel |
| [Minn Ash](../../../docs/animation/minn-ash-public-route-witness.gif) | minn.py | Head and Cord.6 |

### The lower crossing

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Ferry Pike](../../../docs/animation/ferry-pike.gif) | ferrypike.py | Head and Oar.0.1 |
| [Nabroth](../../../docs/animation/nabroth.gif) | nabroth.py | Head and Prow |

### The promise and the fare

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Mara Wick](../../../docs/animation/mara-wick.gif) | marawick.py | Head and Wing.1 |
| [Iolan Reed](../../../docs/animation/iolan-reed.gif) | iolan.py | Head and Wing.1 |

### The clapper and the rose

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Torren Vale](../../../docs/animation/torren-vale.gif) | torren.py | Head and Implement |
| [Arch-Lumen Seraphel Orr](../../../docs/animation/arch-lumen-seraphel-orr.gif) | seraphel.py | Head and Rose |

### The stitch and the shadow

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Nerin Veil](../../../docs/animation/nerin-veil.gif) | nerin.py | Head and Wing.1 |
| [Saint Vespera Second Shadow](../../../docs/animation/saint-vespera-second-shadow.gif) | vespera.py | Head and Echo.Hand |

### The blank inch

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Rasp Snail](../../../docs/animation/rasp-snail.gif) | raspsnail.py | Head and Spindle |
| [Sahr the Red](../../../docs/animation/sahr-the-red.gif) | sahr.py | Head and Halo |

### Rain inside the chapel

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Drowned Nave](../../../docs/animation/drowned-nave.gif) | nave.py | Head and Halo |
| [Sunken Font-Bearer](../../../docs/animation/font-bearer.gif) | font.py | Head and Font |

### The ledger and the weight

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Maela Voss](../../../docs/animation/maela-voss.gif) | voss.py | Head and Ledger |
| [Dessa Mirel](../../../docs/animation/dessa-mirel.gif) | dessa.py | Head and Measure |

### A voice in the choir loft

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Choir Cicada](../../../docs/animation/choir-cicada.gif) | choircicada.py | Head and Sac.1 |
| [Sister Orra](../../../docs/animation/sister-orra.gif) | orra.py | Head and Prow |

### A signal through the fog

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Alda Rime](../../../docs/animation/alda-rime.gif) | rime.py | Head and Mallet |
| [Edda Quill](../../../docs/animation/edda-quill.gif) | quill.py | Head and Shell |

### The weight of a promise

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Oathstone Boar](../../../docs/animation/oathstone-boar.gif) | oathstone.py | Head and Jaw.1 |
| [Pace Ox](../../../docs/animation/pace-ox.gif) | paceox.py | Head and Mile.1 |

### A hearing for the dead

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Oris Clegg](../../../docs/animation/oris-clegg.gif) | oris.py | Head and Bight |
| [Dilla Crimp](../../../docs/animation/dilla-crimp.gif) | dilla.py | Head and Brush.7 |

### An answer from below

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Knell Crab](../../../docs/animation/knell-crab.gif) | knellcrab.py | Head and Bell |
| [Gorath Of The Glove](../../../docs/animation/gorath-of-the-glove.gif) | gorath.py | Head and Glove |

### The survey of the graves

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Bram Caul](../../../docs/animation/bram-caul.gif) | caul.py | Head and Staff |
| [Olan Vey](../../../docs/animation/olan-vey.gif) | olan.py | Head and Plumb |

### The well at the hospice

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Pail Newt](../../../docs/animation/pail-newt.gif) | pailnewt.py | Head and Key |
| [Pall Courser](../../../docs/animation/pall-courser.gif) | pall.py | Head and Thurible |

### A place at the table

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Tithe Sow](../../../docs/animation/tithe-sow.gif) | tithesow.py | Head and Tray |
| [Grandmother Grell](../../../docs/animation/grandmother-grell.gif) | grell.py | Head and Bowl |

### The weight of the tithe

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Avren Doss](../../../docs/animation/avren-doss.gif) | avren.py | Head and Weight |
| [Bera Claymother](../../../docs/animation/bera-claymother.gif) | bera.py | Head and Slab |

### A lamp in the rushes

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Gloamfarer](../../../docs/animation/gloamfarer.gif) | gloamfarer.py | Head and Hilt |
| [Mire Physicker](../../../docs/animation/mire-physicker.gif) | physicker.py | Head and Carrier |

### A seal in the ash

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Grave Tithe Runner](../../../docs/animation/grave-tithe-runner.gif) | titherunner.py | Head and Seal |
| [Cinder Mason](../../../docs/animation/cinder-mason.gif) | mason.py | Head and Mallet |

### Two pearls of the Veil Coast

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Pearl Lamprey](../../../docs/animation/pearl-lamprey.gif) | pearl.py | Head and Pearl |
| [Pearl Nautilus](../../../docs/animation/pearl-nautilus.gif) | pearlnautilus.py | Head and Shell |

### The thread in the witness coat

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Seam Eel](../../../docs/animation/seam-eel.gif) | seameel.py | Head and Needle |
| [Heth Ninefingers](../../../docs/animation/heth-ninefingers.gif) | heth.py | Head and Wheel |

### A key in the briars

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Thorn Poacher](../../../docs/animation/thorn-poacher.gif) | thornpoacher.py | Head and Seed |
| [Fenn Joryn](../../../docs/animation/fenn-joryn.gif) | joryn.py | Head and Key |

### The price of clean air

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Flue Lynx](../../../docs/animation/flue-lynx.gif) | flue.py | Head and Bib |
| [Avar Smoke](../../../docs/animation/avar-smoke.gif) | avar.py | Head and Bob |

### Two lights at the crossing

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Kett Sable](../../../docs/animation/kett-sable.gif) | kett.py | Head and Spark |
| [Neris Thorn](../../../docs/animation/neris-thorn.gif) | thorn.py | Head and Lantern |

### A witness at the well

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Gallows Peacock](../../../docs/animation/gallows-peacock.gif) | gallows.py | Head and Fan.1 |
| [Dol Veyra](../../../docs/animation/dol-veyra.gif) | dol.py | Head and Halo |

### The price of passage

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Ysra Pell](../../../docs/animation/ysra-pell.gif) | ysra.py | Head and Sedge.5 |
| [Nima Reed](../../../docs/animation/nima-reed.gif) | nimareed.py | Head and Wren |

### Lost sheep

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Snow Bellwether](../../../docs/animation/snow-bellwether.gif) | bellwether.py | Head and Bell |
| [Orrabas](../../../docs/animation/orrabas.gif) | orrabas.py | Head and Halo |

### An ivory knot

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Cal Harrow](../../../docs/animation/cal-harrow.gif) | calharrow.py | Head and Sieve |
| [Iva Pell](../../../docs/animation/iva-pell.gif) | ivapell.py | Head and Knot |

### The homeward door

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Jamb Lizard](../../../docs/animation/jamb-lizard.gif) | jamb.py | Head and Tail.15 |
| [The Lodger in Brass](../../../docs/animation/the-lodger-in-brass.gif) | lodger.py | Head and Post.1 |

### A handspan of linen

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Pall Mole](../../../docs/animation/pall-mole.gif) | pallmole.py | Head and Selvedge.1.5 |
| [Vesca Shortcloth](../../../docs/animation/vesca-shortcloth.gif) | vesca.py | Head and Tip |

### The listening bank

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Tess Fen](../../../docs/animation/tess-fen.gif) | tessfen.py | Head and Spade |
| [Roan Drel](../../../docs/animation/roan-drel.gif) | roandrel.py | Head and Conch |

### The bitter road

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Brine Camel](../../../docs/animation/brine-camel.gif) | brinecamel.py | Head and Medicine |
| [Mardek Twice Paid](../../../docs/animation/mardek-twice-paid.gif) | mardek.py | Head and Scale.1 |

### A furnace in the rain

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Orik Senn](../../../docs/animation/orik-senn.gif) | oriksenn.py | Head and Caliper |
| [Sava Quench](../../../docs/animation/sava-quench.gif) | savaquench.py | Head and Basket |

### The missing stroke

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Noon Shrike](../../../docs/animation/noon-shrike.gif) | noonshrike.py | Head and Wing.1 |
| [The Lord of the Minute](../../../docs/animation/the-lord-of-the-minute.gif) | minute.py | Head and Minute |

### The lock works

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Tarn Widow](../../../docs/animation/tarn-widow.gif) | tarnwidow.py | Head and Wheel |
| [Mera Bolt](../../../docs/animation/mera-bolt.gif) | merabolt.py | Head and Jack |

### The cart that never stopped

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Rut Hyena](../../../docs/animation/rut-hyena.gif) | ruthyena.py | Head and Wheel.1 |
| [Kethran](../../../docs/animation/kethran.gif) | kethran.py | Head and Wheel |

### The gate in the rain

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Dain Coal](../../../docs/animation/dain-coal.gif) | daincoal.py | Head and Filter |
| [Nhal Without Shadow](../../../docs/animation/gatewarden-nhal.gif) | nhal.py | Head and Key |

### The grafting room

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Briar Ibex](../../../docs/animation/briar-ibex.gif) | briaribex.py | Head and Beard |
| [Zaroth the Gardener](../../../docs/animation/zaroth-the-gardener.gif) | zaroth.py | Head and Ring |

### Under seal

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Moira Quiet](../../../docs/animation/moira-quiet.gif) | moiraquiet.py | Head and Dividers |
| [Seln Clause](../../../docs/animation/seln-clause.gif) | selnclause.py | Head and Bracket |

### The last name on the roll

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Vellum Wolf](../../../docs/animation/vellum-wolf.gif) | vellumwolf.py | Head and Jaw |
| [Esh of the Last Amen](../../../docs/animation/esh-of-the-last-amen.gif) | esh.py | Head and Scroll |

### A marriage on the road

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Ferran Wheal](../../../docs/animation/ferran-wheal.gif) | ferran.py | Head and Grip.-1 |
| [Nelle Latchford](../../../docs/animation/nelle-latchford.gif) | nelle.py | Head and Kettle |

### Vows at Hollow Abbey

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Brother Iven](../../../docs/animation/brother-iven.gif) | brotheriven.py | Head and Coffer |
| [Aven Tongueless](../../../docs/animation/aven-tongueless.gif) | aventongueless.py | Head and Coffer |

### An oven and a linen chest

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Batty Latchford](../../../docs/animation/batty-latchford.gif) | batty.py | Head and Peel |
| [Winna Chett](../../../docs/animation/winna-chett.gif) | winna.py | Head and Linen |

### Two witnesses in Hearthmere

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Joric Loam](../../../docs/animation/joric-loam.gif) | joric.py | Head and Brush.2 |
| [Alma Fenning](../../../docs/animation/alma-fenning.gif) | almafenning.py | Head and Purse |

### Measures of debt

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Griff Thatcham](../../../docs/animation/griff-thatcham.gif) | griff.py | Head and Yoke |
| [Arda Ducket](../../../docs/animation/arda-ducket.gif) | arda.py | Head and Rule |

### A vote for the river

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Noll Ducket](../../../docs/animation/noll-ducket.gif) | noll.py | Head and Beam |
| [Sarette Plash](../../../docs/animation/sarette-plash.gif) | sarette.py | Head and Tablet |

### Beyond the sluice

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Hobb Yarroway](../../../docs/animation/hobb-yarroway.gif) | yarroway.py | Head and Hose |
| [Isca Peat](../../../docs/animation/isca-peat.gif) | isca.py | Head and Cord |

### Cairns on the high road

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Kora Path](../../../docs/animation/kora-path.gif) | korapath.py | Head and Staff |
| [Marn Upland](../../../docs/animation/marn-upland.gif) | marnupland.py | Head and Stone |

### The glass accounts

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Perris Hake](../../../docs/animation/perris-hake.gif) | perris.py | Head and Book |
| [Etty Glasswick](../../../docs/animation/etty-glasswick.gif) | etty.py | Head and Pipe |

### Glass and stone

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Brant Glasswick](../../../docs/animation/brant-glasswick.gif) | brant.py | Head and Box |
| [Kaia Whet](../../../docs/animation/kaia-whet.gif) | kaia.py | Head and Mitt.-1 |

### The cairn and the censer

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Cairn Maggot](../../../docs/animation/cairn-maggot.gif) | cairnmaggot.py | Head and Fang.1 |
| [Censer Bat](../../../docs/animation/censer-bat.gif) | censerbat.py | Head and Censer |

### The unwritten road and the tithe

| Actor | Blender source | Loader joints |
| --- | --- | --- |
| [Iri North](../../../docs/animation/iri-north.gif) | irinorth.py | Head and Mirror |
| [Netta Aster](../../../docs/animation/netta-aster.gif) | nettaaster.py | Head and Case |

### Vacant Threshold

[Ash Tenant](../../../docs/animation/ash-tenant.gif) uses `ashtenant.py`. Run Blender with the original study and a separate output path after `--`. Check Head and Door through the client loader. The action check follows the hinge relative to the kiln and the grip of each hand through frame 42, with both feet fixed.

### Reversed Shore

[Brackish Mimic](../../../docs/animation/brackish-mimic.gif) uses `brackishmimic.py`. Reimport the GLB with `check-actions.py` and inspect the forked shadow on attack frame 42. Run `check-beast-variants.mjs` against the export to verify that the false coast and its rising foam remain visible under all 22 regional coats and four ranks.

### The Second Ten

[Gorse Waylan](../../../docs/animation/gorse-waylan.gif) uses `waylan.py`. Pass the destination GLB after `--` in Blender. Reimport with `check-actions.py` to check that both ends of the bead strand stay in his hands, both feet stay planted and the middle bead reaches its greatest extension at frame 37 of Attack.

### A Furnace Cough

[Merrit Knoxall](../../../docs/animation/merrit-knoxall.gif) uses `knoxall.py`. Pass the destination GLB after `--` in Blender. Reimport it with `check-actions.py` and compare frame 41 of Attack with the Yard warning before pinning the export.

### The Warm Brick

[Sime Brockden](../../../docs/animation/sime-brockden.gif) uses `sime.py`. Pass the destination GLB after `--` in Blender. Reimport it with `check-actions.py` and compare frame 38 of Attack with the Yard warning before pinning the export.

### The Ninth Cup

[Reva Sinter](../../../docs/animation/reva-sinter.gif) uses `revasinter.py`. Pass the destination GLB after `--` in Blender. Reimport it with `check-actions.py` and compare frame 42 of Attack with the Yard warning before pinning the export.

### The Empty Place

[Dolly Warmwell](../../../docs/animation/dolly-warmwell.gif) uses `dolly.py`. Pass the destination GLB after `--` in Blender. Reimport it with `check-actions.py` and compare frame 45 of Attack with the Yard warning before pinning the export.

### The Buried Pear

[Ulla Spadeley](../../../docs/animation/ulla-spadeley.gif) uses `ulla.py`. Pass the destination GLB after `--` in Blender. Reimport it with `check-actions.py` and compare frame 38 of Attack with the Yard warning before pinning the export.

### Three coastal leaders

Use Blender with the destination GLB after `--` for each of the three studies. Check the exported clips with `check-actions.py` before rendering the four views. Compare each warning to the contact frame in `site/fight/legacy-opponents.mjs`.

* [Bessie Surl](../../../docs/animation/bessie-surl.gif) · `bessie.py` · Check the bell and its tongue against the ring.
* [Harlowe Nitt](../../../docs/animation/harlowe-nitt.gif) · `harlowe.py` · Check the lantern’s grip and the forward limit of the wick.
* [Liria Whelp](../../../docs/animation/liria-whelp.gif) · `liria.py` · Check both grips on the cord and the knot nearest its centre.

### Restoring the local pair

[Knucklelatch](../../../docs/animation/knucklelatch.gif) and [Vesper Cant](../../../docs/animation/vesper-cant.gif) have local copies for the opening duel. Reproduce their repairs from the preceding rigged masters in `ac76753` using Blender 4.3.2. The recipe verifies the animation samplers and inverse bind matrices against the source before it writes the result.

```sh
work=$(mktemp -d)
for id in knucklelatch vesper-cant; do
  git show "ac76753:site/fight/assets/$id.glb" | git lfs smudge > "$work/$id.glb"
  blender -b -t 4 --python-exit-code 1 -P tools/gallery/march-sculpt/restore.py -- "$work/$id.glb" "$work/$id/model.glb"
  cmp "$work/$id/model.glb" "site/fight/assets/$id.glb"
done
```

Promote a new revision through `archive-action.py`. The integration step also writes the local GLB. Update its pointer claim in the LFS repair manifest and remeasure the travelling wardrobe before building the gallery. Vesper’s attack uses 30 samples per second and reaches contact at one second.

### The seventh lamp

In Blender, pass the destination GLB after `--`. Three scripts need a source path before the destination. Give `heelcrab.py` the archived `work/actor-drafts/bestiary/heel_crab/heel-crab-authored.glb` from `actor-production`. Give `hymn.py` and `prism.py` their original paintings, `assets/bestiary/forms/drowned-parish/hymn-eel-v1.png` and `assets/bestiary/forms/glasswood/prism-larva-v7.png` respectively.

Run `check-actions.py` on the exported model before `review-views.py`. Test the five creatures with `check-beast-variants.mjs` to check the cues on every regional coat. Use `check-road-gear.mjs` for Enoch’s fittings.

* [Enoch Vale](../../../docs/animation/enoch-last-lamplighter.gif) · `enoch.py` · Contact on frame 39.
* [Heel Crab](../../../docs/animation/heel-crab.gif) · `heelcrab.py` · Contact on frame 46.
* [Hymn Eel](../../../docs/animation/hymn-eel.gif) · `hymn.py` · Contact on frame 43.
* [Stonejaw Vixen](../../../docs/animation/stonejaw-vixen.gif) · `stonejaw.py` · Contact on frame 41.
* [Rime Ferret](../../../docs/animation/rime-ferret.gif) · `rimeferret.py` · Contact on frame 40.
* [Prism Larva](../../../docs/animation/prism-larva.gif) · `prism.py` · Contact on frame 42.

### The absent queue

Pass the output GLB after `--` in Blender. Two scripts also take an input before the destination. Use the archive’s `work/actor-drafts/bestiary/ironroot_auroch/ironroot-auroch-authored.glb` with `ironroot.py` and `assets/characters/npcs/charnel-princes/maw-behind-mercy-v1.png` with `maw.py`.

Run `check-actions.py` and `review-views.py` before indexing. Check Kessa’s and Edris’s sockets with `check-road-gear.mjs` and the three regional creatures with `check-beast-variants.mjs`. The Maw uses boss training and keeps its black shell. Verify its seven arm pivots with `test-beast-arts.mjs`.

* [Kessa Pale](../../../docs/animation/kessa-pale-absence-clerk.gif) · `kessa.py` · Contact on frame 37.
* [Sap-Mirror Lynx](../../../docs/animation/sapmirror-lynx.gif) · `sapmirror.py` · Contact on frame 38.
* [Ironroot Auroch](../../../docs/animation/ironroot-auroch.gif) · `ironroot.py` · Contact on frame 46.
* [Warm-Cairn Ram](../../../docs/animation/warm-cairn-ram.gif) · `warmcairn.py` · Contact on frame 46.
* [The Maw Behind Mercy](../../../docs/animation/maw-behind-mercy.gif) · `maw.py` · Contact on frame 51.
* [Edris Fold](../../../docs/animation/edris-fold.gif) · `edris.py` · Contact on frame 40.

### The second beat

Use Blender with the destination GLB after `--`. The cast recipes read the corresponding paintings in `site/infirmary/`. Check the six actions on the exported GLB and render all four views. The two joint receipts must reference the same SHA-256 digest.

* [Iven Slack](../../../docs/animation/iven-slack.gif) · `iven.py` · Contact on frame 36.
* [Sella Fen](../../../docs/animation/sella-fen.gif) · `sella.py` · Contact on frame 46.
* [Bram Kettle](../../../docs/animation/bram-kettle.gif) · `kettle.py` · Contact on frame 42.
* [Ren Venn](../../../docs/animation/ren-venn.gif) · `renvenn.py` · Contact on frame 43.
* [Tavi Spool](../../../docs/animation/tavi-spool.gif) · `tavi.py` · Contact on frame 43.

### Two cups in the square

Use Blender with the destination GLB after `--`. The four ward recruits use their portraits in `site/infirmary/`. The Prince uses the existing Charnel Court portrait at `assets/characters/npcs/charnel-princes/prince-thirteen-throats-v1.png`. Fit head gear to the first silver tick clockwise from the opening at the top of his halo. Check the six actions on the exported GLB and render all four views. The two joint receipts must reference the same SHA-256 digest.

* [Osric Pair](../../../docs/animation/osric-pair.gif) · `osric.py` · Contact on frame 45.
* [Elva Lehr](../../../docs/animation/elva-lehr.gif) · `elva.py` · Contact on frame 48.
* [Ruun Mallow](../../../docs/animation/ruun-mallow.gif) · `mallow.py` · Contact on frame 42.
* [Pellin Tin](../../../docs/animation/pellin-tin.gif) · `pellintin.py` · Contact on frame 48.
* [The Prince of Thirteen Throats](../../../docs/animation/prince-thirteen-throats.gif) · `prince.py` · Contact on frame 55.

### The Rivet Hospice and the Black Signal

Export each leader with Blender and a destination GLB after `--`. Review both beats of the piston and wrench at 24 fps. Check the colour change on the return signal in WebGL.

* [Dravik Soot](../../../docs/animation/dravik-soot.gif) · `dravik.py` · The piston strikes on frame 28. The wrench lands on frame 57.
* [Nyx Vey](../../../docs/animation/nyx-vey.gif) · `nyx.py` · Contact falls on frame 43.

### The empty chair

Use the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md) to compare each study with its original portrait. The first chair in the King’s aisle deals 27% of the displayed damage. Test both votes separately, then step back into the aisle during recovery. The returning chairs should pass harmlessly.

* [The King of Ash Without a Country](../../../docs/animation/king-ash-without-country.gif) · `king.py` · The chairs strike on frames 53 and 57 at 24 fps.
* [Sava Quiet](../../../docs/animation/sava-quiet-thirteenth-auditor.gif) · `savaquiet.py` · Contact falls on frame 48 at 24 fps.
* [Eri Cinderglass](../../../docs/animation/eri-cinderglass-descendant-in-dispute.gif) · `eri.py` · Contact falls on frame 53 at 24 fps.
* [Ilyen Doorborn](../../../docs/animation/ilyen-doorborn-outer-age.gif) · `ilyen.py` · Contact falls on frame 34 at 24 fps.
* [Orra Rain-in-Ribs](../../../docs/animation/orra-rain-in-ribs.gif) · `orrarain.py` · Contact falls on frame 47 at 24 fps.

### The shadow at the hearing

Check the five [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md) findings against the new silhouettes. Track Arden’s spade tip against the off-centre mark 0.341 m left of the attack axis. Check Cail’s lowest vertex at frame 67 of Yield and confirm the hem stays above the floor.

* [Arden Pike](../../../docs/animation/arden-pike-orchard-sexton.gif) · `arden.py` · Contact falls on frame 50 at 24 fps.
* [Tesse Amble](../../../docs/animation/tesse-amble-shadow-midwife.gif) · `tesse.py` · Contact falls on frame 46 at 24 fps.
* [Della Quorum](../../../docs/animation/della-quorum-unseated-cost.gif) · `della.py` · Contact falls on frame 49 at 24 fps.
* [Cail Orren](../../../docs/animation/cail-orren-executor-face-without-body.gif) · `cail.py` · Contact falls on frame 43 at 24 fps.
* [Subcanon Liora](../../../docs/animation/subcanon-liora-seventh-apology.gif) · `liora.py` · Contact falls on frame 50 at 24 fps.

### The paper ring

Compare Sera Dusk with the original letter-cart painting in the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md). Confirm Stellan’s head gear sits above the brow. Check that Mirla’s basket follows the shoulder pad, Luthra holds both ends of the thread, and Ursella’s pan falls as the print appears.

* [Sera Dusk](../../../docs/animation/sera-dusk.gif) · `sera.py` · Contact falls on frame 44 at 24 fps.
* [Mirla Seton](../../../docs/animation/mirla-seton.gif) · `mirla.py` · Contact falls on frame 48 at 24 fps.
* [Luthra Sift](../../../docs/animation/luthra-sift.gif) · `luthra.py` · Contact falls on frame 49 at 24 fps.
* [Stellan Kay](../../../docs/animation/stellan-kay.gif) · `stellan.py` · Contact falls on frame 55 at 24 fps.
* [Ursella Finch](../../../docs/animation/ursella-finch.gif) · `ursella.py` · Contact falls on frame 49 at 24 fps.

### The axle under the well

Check the bucket rim and spoon from the combat camera, then follow the last gourd from behind Garth. Istel’s head gear attaches to the copper shell on the `Hood` joint. Keep that joint on the upper flange when measuring sockets so the opening stays clear.

* [Garth Mora](../../../docs/animation/garth-mora.gif) · `garth.py` · Contact falls on frame 47 at 24 fps.
* [Vesta Sill](../../../docs/animation/vesta-sill.gif) · `vesta.py` · Contact falls on frame 39 at 24 fps.
* [Calder Vestry](../../../docs/animation/calder-vestry.gif) · `calder.py` · Contact falls on frame 55 at 24 fps.
* [Istel Hake](../../../docs/animation/istel-hake.gif) · `istel.py` · Contact falls on frame 42 at 24 fps.

### The bed at the floodgate

Check the bellows of Anka’s pipes and the pages of the hymn book. Belda’s coins should meet at the centre of the marked circle. After publishing, open each leader’s account and test both Yard links on a narrow screen.

* [Dorcas Wrenlow](../../../docs/animation/dorcas-wrenlow.gif) · `dorcas.py` · Contact falls on frame 50 at 24 fps.
* [Anka Mire](../../../docs/animation/anka-mire.gif) · `anka.py` · Contact falls on frame 49 at 24 fps.
* [Belda Strake](../../../docs/animation/belda-strake.gif) · `belda.py` · Contact falls on frame 49 at 24 fps.
* [Lida Parry](../../../docs/animation/lida-parry.gif) · `lida.py` · Contact falls on frame 47 at 24 fps.

### The empty coat

Compare each new study with the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md). Check the silhouette of Kell’s second coat from the rear and count Orrin’s hands from the combat camera. The wings at his elbows must fold independently.

* [Kell Argo](../../../docs/animation/kell-argo-steward-shared-exhale.gif) · `kellargo.py` · Contact falls on frame 54 at 24 fps.
* [Tava Orr](../../../docs/animation/tava-orr-weight-clerk.gif) · `tavaorr.py` · Contact falls on frame 50 at 24 fps.
* [Tesk Marrow](../../../docs/animation/tesk-marrow-ebb-counter.gif) · `tesk_marrow.py` · Contact falls on frame 40 at 24 fps.
* [Orrin Wake](../../../docs/animation/orrin-wake.gif) · `orrinwake.py` · Contact falls on frame 53 at 24 fps.

### The seventh sheet

Watch Ada’s writing hand and the cloth at Elian’s bell. Check the bowl at Tallow’s elbow, Cera’s thread and the open folds of Tomas’s map against the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md).

* [Ada Quill](../../../docs/animation/ada-quill.gif) · `adaquill.py` · Contact falls on frame 54 at 24 fps.
* [Elian Toll](../../../docs/animation/elian-toll.gif) · `eliantoll.py` · Contact falls on frame 50 at 24 fps.
* [Mother Tallow](../../../docs/animation/mother-tallow.gif) · `mother_tallow.py` · Contact falls on frame 43 at 24 fps.
* [Cera Loom](../../../docs/animation/cera-loom.gif) · `ceraloom.py` · Contact falls on frame 45 at 24 fps.
* [Tomas Vane](../../../docs/animation/tomas-vane.gif) · `tomasvane.py` · Contact falls on frame 52 at 24 fps.

### The spare handspan

Check Iria’s eye through the glass, the suspended bell on Dane’s crook, Edda’s waist chain and Aurel’s grip on the cloth against the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md).

* [Iria Lens](../../../docs/animation/iria-lens.gif) · `irialens.py` · Contact falls on frame 54 at 24 fps.
* [Dane Crook](../../../docs/animation/dane-crook.gif) · `danecrook.py` · Contact falls on frame 52 at 24 fps.
* [Edda Key](../../../docs/animation/edda-key.gif) · `edda_key.py` · Contact falls on frame 37 at 24 fps.
* [Aurel Seam](../../../docs/animation/aurel-seam.gif) · `aurelseam.py` · Contact falls on frame 47 at 24 fps.

### The village at noon

Check the balance arm, the dial, the bedstead wheel, the wrist graft and the folded leaves of Ansa’s fan against the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md).

* [Pella Salt](../../../docs/animation/pella-salt.gif) · `pellasalt.py` · Contact falls on frame 54 at 24 fps.
* [Cyr Dial](../../../docs/animation/cyr-dial.gif) · `cyrdial.py` · Contact falls on frame 54 at 24 fps.
* [Linn Spoke](../../../docs/animation/linn-spoke.gif) · `linn_spoke.py` · Contact falls on frame 45 at 24 fps.
* [Orel Thorn](../../../docs/animation/orel-thorn.gif) · `orelthorn.py` · Contact falls on frame 49 at 24 fps.
* [Ansa Fan](../../../docs/animation/ansa-fan.gif) · `ansafan.py` · Contact falls on frame 47 at 24 fps.
* [Sister Sile](../../../docs/animation/sister-sile.gif) · `sistersile.py` · Contact falls on frame 56 at 24 fps.

### The shared hand

Check the ribbons on Avice’s wrists and the moving parts on Hesk’s collar. Keep the mouths under Vexen’s chin and the light inside Sethra’s chest visible from the combat angle.

* [Avice Quoin](../../../docs/animation/avice-quoin.gif) · `avicequoin.py` · The three signatures land on frames 42, 50 and 58 at 24 fps. Each hand keeps its own share of damage even when an earlier mark misses.
* [Hesk Runnel](../../../docs/animation/hesk-runnel.gif) · `heskrunnel.py` · Contact falls on frame 50 at 24 fps.
* [Vexen Orris](../../../docs/animation/vexen-orris.gif) · `vexen_orris.py` · Contact falls on frame 42 at 24 fps.
* [Sethra Flux](../../../docs/animation/sethra-flux.gif) · `sethraflux.py` · Contact falls on frame 49 at 24 fps.

### The winter levy

The [first](../../../docs/BEAST-AUDIT-A.md) and [second](../../../docs/BEAST-AUDIT-B.md) bestiary audits cover the six soldiers and officials. They use human armour sockets and all three skills. Check the seals from the rear, then inspect the hands from the combat camera.

* [Pyre Bailiff](../../../docs/animation/pyre-bailiff.gif) · `pyrebailiff.py` · Contact falls on frame 50 at 24 fps.
* [Wax-Seal Archer](../../../docs/animation/wax-seal-archer.gif) · `wax_seal_archer.py` · The three wax seals land on frames 37, 50 and 63 at 24 fps. Each leaves its mark in the lane fixed at windup.
* [Bannerless Scout](../../../docs/animation/bannerless-scout.gif) · `bannerlessscout.py` · Contact falls on frame 42 at 24 fps.
* [Sealed Sapper](../../../docs/animation/sealed-sapper.gif) · `sealedsapper.py` · Contact falls on frame 49 at 24 fps.
* [Captain of the Ninth Blank](../../../docs/animation/captain-ninth-blank.gif) · `captainninthblank.py` · Contact falls on frame 48 at 24 fps.
* [Marshal Vesk, Unreported](../../../docs/animation/marshal-vesk-unreported.gif) · `marshalveskunreported.py` · Contact falls on frame 52 at 24 fps.

### The voice in the furnace

Check the five fitted wardrobes with `check-road-gear.mjs`. Run `check-beast-variants.mjs` on the Tender and inspect the glass, eyes and weighted chains in every region.

* [Reed Witch](../../../docs/animation/reed-witch.gif) · `reedwitch.py` · The rings strike on frames 28, 43 and 61 at 24 fps.
* [Bog-Charm Tender](../../../docs/animation/bog-charm-tender.gif) · `bogcharmtender.py` · Contact falls on frame 50 at 24 fps.
* [Pale-Salt Diviner](../../../docs/animation/pale-salt-diviner.gif) · `palesaltdiviner.py` · Contact falls on frame 52 at 24 fps.
* [Chain Stoker](../../../docs/animation/chain-stoker.gif) · `chainstoker.py` · Contact falls on frame 49 at 24 fps.
* [Furnace-Shield Guard](../../../docs/animation/furnace-shield-guard.gif) · `furnace_shield_guard.py` · The three embers land on frames 47, 58 and 69 at 24 fps.
* [Slag Foreman](../../../docs/animation/slag-foreman.gif) · `slagforeman.py` · Contact falls on frame 54 at 24 fps.

### The service under the floor

Fit three wardrobes with `check-road-gear.mjs` and inspect the three creatures in every region with `check-beast-variants.mjs`. Check the baton, pans and eight moving arms during magic casts.

* [Hush Monk](../../../docs/animation/hush-monk.gif) · `hushmonk.py` · Contact falls on frame 50 at 24 fps.
* [Exact-Word Adept](../../../docs/animation/exact-word-adept.gif) · `exactwordadept.py` · Contact falls on frame 46 at 24 fps.
* [Inkless Lector](../../../docs/animation/inkless-lector.gif) · `inklesslector.py` · Contact falls on frame 46 at 24 fps.
* [Choirmaster Without Lungs](../../../docs/animation/choirmaster-without-lungs.gif) · `choirmasterwithoutlungs.py` · Contact falls on frame 49 at 24 fps.
* [Crypt Assembler](../../../docs/animation/crypt-assembler.gif) · `crypt_assembler.py` · Contact falls on frame 59 at 24 fps.
* [The Borrowed Saint](../../../docs/animation/the-borrowed-saint.gif) · `theborrowedsaint.py` · Contact falls on frame 54 at 24 fps.

### The toll on the salt road

Fit five wardrobes with `check-road-gear.mjs` and inspect the Saint’s salt crust in every region with `check-beast-variants.mjs`. Confirm the moving side mirrors turn without shifting the planted legs.

* [Salt-Veil Strider](../../../docs/animation/salt-veil-strider.gif) · `saltveilstrider.py` · Contact falls on frame 50 at 24 fps.
* [Sealed Mirror-Bearer](../../../docs/animation/sealed-mirror-bearer.gif) · `sealedmirrorbearer.py` · Contact falls on frame 43 at 24 fps.
* [Brine Oracle](../../../docs/animation/brine-oracle.gif) · `brineoracle.py` · The three futures strike on frames 34, 53 and 72 at 24 fps.
* [The Caravan of One](../../../docs/animation/caravan-of-one.gif) · `caravanofone.py` · Contact falls on frame 49 at 24 fps.
* [Eastward Witness](../../../docs/animation/eastward-witness.gif) · `eastward_witness.py` · Contact falls on frame 54 at 24 fps.
* [Saint of Closed Mirrors](../../../docs/animation/saint-of-closed-mirrors.gif) · `saintofclosedmirrors.py` · Contact falls on frame 54 at 24 fps.

### The toll at low water

Fit four wardrobes with `check-road-gear.mjs`. On the Reeve and Netling, run `check-beast-variants.mjs` with WebGL and verify the colours of the exposed organs in each region.

* [Latitude Abductor](../../../docs/animation/latitude-abductor.gif) · `latitudeabductor.py` · The three lines strike on frames 29, 48 and 67 at 24 fps.
* [Moonless Netling](../../../docs/animation/moonless-netling.gif) · `moonlessnetling.py` · Contact falls on frame 49 at 24 fps.
* [Lantern-Gilled Raider](../../../docs/animation/lantern-gilled-raider.gif) · `lanterngilledraider.py` · Contact falls on frame 39 at 24 fps.
* [Undertow Harpooner](../../../docs/animation/undertow-harpooner.gif) · `undertowharpooner.py` · Contact falls on frame 50 at 24 fps.
* [Reefwife Karra](../../../docs/animation/reefwife-karra.gif) · `reefwifekarra.py` · Contact falls on frame 54 at 24 fps.
* [Coral Reeve](../../../docs/animation/coral-reeve.gif) · `coral_reeve.py` · Contact falls on frame 68 at 24 fps.

### The borrowed morning

Fit five wardrobes with `check-road-gear.mjs`. On the Urn Moth, run `check-beast-variants.mjs` with WebGL and verify the colours of the bronze wire and plumes in each region.

* [Redaction Warden](../../../docs/animation/redaction-warden.gif) · `redactionwarden.py` · The brackets hit on frames 36 and 54 at 24 fps.
* [Receipt Soldier](../../../docs/animation/receipt-soldier.gif) · `receiptsoldier.py` · Contact falls on frame 50 at 24 fps.
* [Fog Loaner](../../../docs/animation/fog-loaner.gif) · `fogloaner.py` · Contact falls on frame 49 at 24 fps.
* [Dust Novice](../../../docs/animation/dust-novice.gif) · `dust_novice.py` · Contact falls on frame 56 at 24 fps.
* [Comma-Blade Ascetic](../../../docs/animation/comma-blade.gif) · `commablade.py` · Contact falls on frame 42 at 24 fps.
* [Urn Moth](../../../docs/animation/urn-moth.gif) · `urnmoth.py` · Contact falls on frame 53 at 24 fps.

### The last hour on the road

Fit four wardrobes with `check-road-gear.mjs`. On the Outrider and Resonator, run `check-beast-variants.mjs` with WebGL and verify the colours of their brass chimes and suspended filaments in each region.

* [Night Physician](../../../docs/animation/night-physician.gif) · `night_physician.py` · Contact falls on frame 57 at 24 fps.
* [Wax Driver](../../../docs/animation/wax-driver.gif) · `waxdriver.py` · The sign grazes on frame 32 and returns on frame 51 at 24 fps.
* [Route Surgeon](../../../docs/animation/route-surgeon.gif) · `routesurgeon.py` · Contact falls on frame 49 at 24 fps.
* [Last Outrider](../../../docs/animation/last-outrider.gif) · `lastoutrider.py` · Contact falls on frame 50 at 24 fps.
* [Voice Assessor](../../../docs/animation/voice-assessor.gif) · `voiceassessor.py` · Contact falls on frame 48 at 24 fps.
* [Nave Resonator](../../../docs/animation/nave-resonator.gif) · `naveresonator.py` · Contact falls on frame 52 at 24 fps.

### The missing hand

Fit three wardrobes with `check-road-gear.mjs`. On the three creatures, run `check-beast-variants.mjs` with WebGL and verify the colours of the roots, film and drawers in each region.

* [Tally Corpse](../../../docs/animation/tally-corpse.gif) · `tallycorpse.py` · Contact falls on frame 76 at 24 fps.
* [Plumb-Line Butcher](../../../docs/animation/plumb-line-butcher.gif) · `plumb_line_butcher.py` · Contact falls on frame 58 at 24 fps.
* [Pallid Sexton](../../../docs/animation/pallid-sexton.gif) · `pallidsexton.py` · Contact falls on frame 49 at 24 fps.
* [Root Fingerling](../../../docs/animation/root-fingerling.gif) · `rootfingerling.py` · Contact falls on frame 46 at 24 fps.
* [Gutter Double](../../../docs/animation/gutter-double.gif) · `gutterdouble.py` · Contact falls on frame 50 at 24 fps.
* [Warehouse of One Body](../../../docs/animation/warehouse-one-body.gif) · `warehouseonebody.py` · Contact falls on frame 56 at 24 fps.

### A berth for a city

Fit the Signal Mate wardrobe with `check-road-gear.mjs`. On the five creatures, run `check-beast-variants.mjs` with WebGL and verify the colours of the silk, shale, grate, scales and shingles in each region.

* [Upstream Widow](../../../docs/animation/upstream-widow.gif) · `upstream_widow.py` · Contact falls on frame 63 at 24 fps.
* [Culvert Bishop](../../../docs/animation/culvert-bishop.gif) · `culvertbishop.py` · Contact falls on frame 50 at 24 fps.
* [Keeper Beneath the Grate](../../../docs/animation/keeper-beneath-grate.gif) · `keeperbeneathgrate.py` · Contact falls on frame 60 at 24 fps.
* [Direction Eater](../../../docs/animation/direction-eater.gif) · `directioneater.py` · Contact falls on frame 44 at 24 fps.
* [Destination Without Land](../../../docs/animation/destination-without-land.gif) · `destinationwithoutland.py` · Contact falls on frame 54 at 24 fps.
* [Signal Mate](../../../docs/animation/signal-mate.gif) · `signalmate.py` · Contact falls on frame 49 at 24 fps.

### A ship beside each ship

Fit the Bosun with `check-road-gear.mjs`. Test all five creature coats in every region with `check-beast-variants.mjs`. Check that the bell, sail and glass shuttle keep their colours.

* [Quarantine Bosun](../../../docs/animation/quarantine-bosun.gif) · `quarantinebosun.py` · Contact falls on frame 59 at 24 fps.
* [Captain Under the Keel](../../../docs/animation/captain-under-keel.gif) · `captainunderkeel.py` · Contact falls on frame 50 at 24 fps.
* [The Fleet in One Shadow](../../../docs/animation/fleet-one-shadow.gif) · `fleetoneshadow.py` · Contact falls on frame 52 at 24 fps.
* [Gantry Elk](../../../docs/animation/gantry-elk.gif) · `gantry_elk.py` · Contact falls on frame 59 at 24 fps.
* [Silhouette Press](../../../docs/animation/silhouette-press.gif) · `silhouettepress.py` · Contact falls on frame 51 at 24 fps.
* [Shuttleback](../../../docs/animation/shuttleback.gif) · `shuttleback.py` · Contact falls on frame 49 at 24 fps.

### The parcel of rushlights

Test six creature coats and the moving attack cues with `check-beast-variants.mjs`. Keep the survey pin clear through the roll and check the courier’s tube at full stride.

* [Sleet Tusker](../../../docs/animation/sleet-tusker.gif) · `sleettusker.py` · The two tusk tips strike at frames 32 and 57 at 24 fps.
* [Yardling](../../../docs/animation/yardling.gif) · `yardling.py` · The survey pin strikes at frames 44, 52 and 60 at 24 fps.
* [Pikeflower](../../../docs/animation/pikeflower.gif) · `pikeflower.py` · Contact falls on frame 46 at 24 fps.
* [Satchel Jack](../../../docs/animation/satchel-jack.gif) · `satcheljack.py` · Contact falls on frame 50 at 24 fps.
* [Knotjaw](../../../docs/animation/knotjaw.gif) · `knotjaw.py` · Contact falls on frame 47 at 24 fps.
* [Recess Hound](../../../docs/animation/recess-hound.gif) · `recesshound.py` · Contact falls on frame 49 at 24 fps.

### The chipped crown

Run `check-beast-variants.mjs` on the five frontier creatures and the Order beetle. Verify each native coat and the separate brass, stone and pearl finishes.

* [Tallow Kid](../../../docs/animation/tallow-kid.gif) · `tallowkid.py` · Contact falls on frame 48 at 24 fps.
* [Rain Gable](../../../docs/animation/rain-gable.gif) · `raingable.py` · Contact falls on frame 50 at 24 fps.
* [Ridgecock](../../../docs/animation/ridgecock.gif) · `ridgecock.py` · Contact falls on frame 46 at 24 fps.
* [Cantor in Oak](../../../docs/animation/cantor-in-oak.gif) · `cantorinoak.py` · Contact falls on frame 48 at 24 fps.
* [Snuffcap](../../../docs/animation/snuffcap.gif) · `snuffcap.py` · Contact falls on frame 49 at 24 fps.
* [Reliquary Beetle](../../../docs/animation/reliquary-beetle.gif) · `reliquary_beetle.py` · Contact falls on frame 51 at 24 fps.

### The petition for an open gate

Test each of the seven Order beasts in `check-beast-variants.mjs`. Match the keeper names against the procession register before publishing.

* [Vigil Stag](../../../docs/animation/vigil-stag.gif) · `vigil_stag.py` · Contact falls on frame 64 at 24 fps.
* [Votive Hound](../../../docs/animation/votive-hound.gif) · `votivehound.py` · Contact falls on frame 49 at 24 fps.
* [Processional Ram](../../../docs/animation/processional-ram.gif) · `processionalram.py` · Contact falls on frame 54 at 24 fps.
* [Testament Crane](../../../docs/animation/testament-crane.gif) · `testamentcrane.py` · Contact falls on frame 48 at 24 fps.
* [Wick Fox](../../../docs/animation/wick-fox.gif) · `wickfox.py` · Contact falls on frame 50 at 24 fps.
* [Suture Scorpion](../../../docs/animation/suture-scorpion.gif) · `suturescorpion.py` · Contact falls on frame 47 at 24 fps.
* [Shrine Bison](../../../docs/animation/shrine-bison.gif) · `shrinebison.py` · Contact falls on frame 51 at 24 fps.

### The seventh name

Compare the original review notes in the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md) with each portrait. Review the new silhouettes from the rear as well as from the combat camera, then check that the last frame of each warning agrees with the contact in the Yard.

* [Sister Calve](../../../docs/animation/sister-calve-unlit-hospice.gif) · `sistercalve.py` · Contact falls on frame 45 at 24 fps.
* [Tor Vannic](../../../docs/animation/tor-vannic-defector-of-dawn.gif) · `torvannic.py` · Contact falls on frame 49 at 24 fps.
* [Nima Sorn](../../../docs/animation/nima-sorn-keeper-of-one-shadow.gif) · `nimasorn.py` · Contact falls on frame 50 at 24 fps.
* [Oren Lusk](../../../docs/animation/oren-lusk-last-calendarer.gif) · `orenlusk.py` · Contact falls on frame 51 at 24 fps.
* [Mira Drel](../../../docs/animation/mira-drel-bearer-of-margin-four.gif) · `miradrel.py` · Contact falls on frame 54 at 24 fps.
* [Fenn Vargo](../../../docs/animation/fenn-vargo-counter-of-teeth.gif) · `fennvargo.py` · Contact falls on frame 47 at 24 fps.

### Three hands at the well

Compare the original review notes in the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md) with each portrait. Review the new silhouettes from the rear as well as from the combat camera, then check that the last frame of each warning agrees with the contact in the Yard.

* [Pella Vein](../../../docs/animation/pella-vein-keeper-of-last-failure.gif) · `pellavein.py` · Contact falls on frame 64 at 24 fps.
* [Solenne Marrow](../../../docs/animation/solenne-marrow-child-of-both-skies.gif) · `solennemarrow.py` · Contact falls on frame 50 at 24 fps.
* [Roa Nullstreet](../../../docs/animation/roa-nullstreet-seventh-tenant.gif) · `roanullstreet.py` · Contact falls on frame 50 at 24 fps.
* [Bek Tallow](../../../docs/animation/bek-tallow-patient-zero-of-policy.gif) · `bektallow.py` · Contact falls on frame 49 at 24 fps.
* [Pell Nacreyear](../../../docs/animation/pell-nacreyear-road-witness.gif) · `pellnacreyear.py` · Contact falls on frame 49 at 24 fps.
* [Gannet Triune](../../../docs/animation/gannet-triune-veto-clerk.gif) · `gannettriune.py` · Contact falls on frame 45 at 24 fps.

### The missing half hour

Compare the original review notes in the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md) with each portrait. Review the new silhouettes from the rear as well as from the combat camera, then check that the last frame of each warning agrees with the contact in the Yard.

* [Roen Fitch](../../../docs/animation/roen-fitch-dusk-gardener.gif) · `roenfitch.py` · Contact falls on frame 53 at 24 fps.
* [Tima Vale Twice-Born](../../../docs/animation/tima-vale-twice-born.gif) · `timavale.py` · Contact falls on frame 50 at 24 fps.
* [Parn Exit-Law](../../../docs/animation/parn-exit-law.gif) · `parnexit.py` · Contact falls on frame 49 at 24 fps.
* [Meret Spall](../../../docs/animation/meret-spall-night-engineer.gif) · `meretspall.py` · Contact falls on frame 49 at 24 fps.
* [Bessa Vein](../../../docs/animation/bessa-vein-weather-bailiff.gif) · `bessavein.py` · Contact falls on frame 57 at 24 fps.
* [Nell Orrery](../../../docs/animation/nell-orrery-minute-widow.gif) · `nellorrery.py` · Contact falls on frame 51 at 24 fps.

### An address on the water

Compare the original review notes in the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md) with each portrait. Review the new silhouettes from the rear as well as from the combat camera, then check that the last frame of each warning agrees with the contact in the Yard.

* [Vekh Tallowmouth](../../../docs/animation/vekh-tallowmouth-appetite-assessor.gif) · `vekhtallowmouth.py` · Contact falls on frame 54 at 24 fps.
* [Cera Invi](../../../docs/animation/cera-invi-probate-advocate.gif) · `cerainvi.py` · Contact falls on frame 50 at 24 fps.
* [Iro](../../../docs/animation/iro-pennant-without-wind.gif) · `iropennant.py` · Contact falls on frame 52 at 24 fps.
* [Dara Kest](../../../docs/animation/dara-kest-heat-mourner.gif) · `darakest.py` · Contact falls on frame 49 at 24 fps.
* [Moth Winn](../../../docs/animation/moth-winn-surname-ferryman.gif) · `mothwinn.py` · Contact falls on frame 44 at 24 fps.
* [Mayor Sile Rusk](../../../docs/animation/mayor-sile-rusk-chimney-elected.gif) · `silerusk.py` · Contact falls on frame 51 at 24 fps.

### A thread through the ward

Compare each keeper with the [procession register](../../../packages/content/src/last-infirmary.data.js). Run the regional WebGL check on the same export you reviewed in Blender. Inspect the Skate’s eye reflections, the Adder’s cup and the Spider’s grip in the victory pose. In the Yard, the [keeper tests](../test-yard-stats.mjs) load all 20 pairs from both sides of the encounter.

* [Linen Moth](../../../docs/animation/linen-moth.gif) · `linenmoth.py` · Contact falls on frame 47 at 24 fps.
* [Basin Skate](../../../docs/animation/basin-skate.gif) · `basinskate.py` · Contact falls on frame 50 at 24 fps.
* [Chalice Adder](../../../docs/animation/chalice-adder.gif) · `chaliceadder.py` · Contact falls on frame 49 at 24 fps.
* [Cradle Spider](../../../docs/animation/cradle-spider.gif) · `cradlespider.py` · Contact falls on frame 51 at 24 fps.
* [Mercy Heron](../../../docs/animation/mercy-heron.gif) · `mercyheron.py` · Contact falls on frame 48 at 24 fps.

### The second knock

Compare Ader’s veil and Elian’s frame against their [portrait records](../../../docs/NON-MARCH-CAST-AUDIT.md). Check Drom’s four corners in order at frames 39, 47, 55 and 63. The [combat test](../test-fight.mjs) steps through every combination of hits and misses.

* [Ader Coil](../../../docs/animation/ader-coil-deaf-bellwright.gif) · `adercoil.py` · Contact falls on frame 55 at 24 fps.
* [Elian Brine](../../../docs/animation/elian-brine-mirror-husband.gif) · `elianbrine.py` · Contact falls on frame 50 at 24 fps.
* [Latch Vey](../../../docs/animation/latch-vey-counterfactual-lamplighter.gif) · `latchvey.py` · Contact falls on frame 46 at 24 fps.
* [Leto Fain](../../../docs/animation/leto-fain-custodian-unclaimed-symptoms.gif) · `letofain.py` · Contact falls on frame 49 at 24 fps.
* [Drom Hesh](../../../docs/animation/drom-hesh-boundary-host.gif) · `dromhesh.py` · Contact falls on frame 63 at 24 fps.
* [Sorel Vane](../../../docs/animation/sorel-vane-pilot-dry-anchors.gif) · `sorelvane.py` · Contact falls on frame 50 at 24 fps.

### The return of the ringer

Use the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md) to trace each portrait to its model. Check how Vela’s belt moves as she turns, compare both forearm pins with the sleeve edges and check the fingers in each hand-held pose.

* [Mera Wold](../../../docs/animation/mera-wold-keeper-borrowed-sight.gif) · `merawold.py` · Contact falls on frame 61 at 24 fps.
* [Pera Knell](../../../docs/animation/pera-knell-architect-word-before.gif) · `peraknell.py` · Contact falls on frame 50 at 24 fps.
* [Nerin Quay](../../../docs/animation/nerin-quay-diver-missing-toll.gif) · `nerinquay.py` · Contact falls on frame 48 at 24 fps.
* [Vela Shale](../../../docs/animation/vela-shale-surveyor-owns-no-ground.gif) · `velashale.py` · Contact falls on frame 49 at 24 fps.
* [Vara Oss](../../../docs/animation/vara-oss-stiller-last-returns.gif) · `varaoss.py` · Contact falls on frame 53 at 24 fps.
* [Senn Avir](../../../docs/animation/senn-avir-residue-orderly.gif) · `sennavir.py` · Contact falls on frame 51 at 24 fps.

### The empty berth

Match each keeper to the [original character entry](../../../packages/content/src/narrative.data.js). Use the side view to check the length of each reach, then compare the projected impact with the Yard warning while standing just inside the edge.

* [Orra Dell](../../../docs/animation/orra-dell-night-invitations.gif) · `orradell.py` · Contact falls on frame 49 at 24 fps.
* [Pel Reed](../../../docs/animation/pel-reed-safe-cell-keeper.gif) · `pelreed.py` · Contact falls on frame 50 at 24 fps.
* [Iress Pike](../../../docs/animation/iress-pike-thaw-witness.gif) · `iresspike.py` · Contact falls on frame 49 at 24 fps.
* [Mora Quay](../../../docs/animation/mora-quay-dry-berth-steward.gif) · `moraquay.py` · Contact falls on frame 48 at 24 fps.
* [Brin Oss](../../../docs/animation/brin-oss-return-water-carrier.gif) · `brinoss.py` · Contact falls on frame 52 at 24 fps.

### The farther bank

This group completes the 68 P1 entries for the cast. The [roster test](../test-yard-stats.mjs) reads the [audit](../../../docs/NON-MARCH-CAST-AUDIT.md) through `audit-yard.mjs --csv` and verifies both the review status and the Yard link for each actor. Rin and Elo come from the Unwritten Roads paintings. Ilse, Garran and Orris come from Grave Tithe.

* [Rin Waymark](../../../docs/animation/rin-waymark.gif) · `rinwaymark.py` · Contact falls on frame 49 at 24 fps.
* [Elo Veer](../../../docs/animation/elo-veer.gif) · `eloveer.py` · Contact falls on frame 50 at 24 fps.
* [Ilse Crow](../../../docs/animation/ilse-crow.gif) · `ilsecrow.py` · Contact falls on frame 44 at 24 fps.
* [Garran Low](../../../docs/animation/garran-low.gif) · `garranlow.py` · Contact falls on frame 48 at 24 fps.
* [Orris Pale](../../../docs/animation/orris-pale.gif) · `orrispale.py` · Contact falls on frame 50 at 24 fps.

### The empty line

Check the original [cairn and ash portraits](../../../docs/BEAST-AUDIT-A.md) and [parish and stalker studies](../../../docs/BEAST-AUDIT-B.md). Four of these six bestiary entries use humanoid gear. Fit them with `check-road-gear.mjs`. Use `check-beast-variants.mjs` on the Crawler and Hound, then check the Ledger hinge and the right ear during Guard.

* [Ledger Crawler](../../../docs/animation/ledger-crawler.gif) · `ledgercrawler.py` · Contact falls on frame 43 at 24 fps.
* [Cinder Mourner](../../../docs/animation/cinder-mourner.gif) · `cindermourner.py` · Contact falls on frame 50 at 24 fps.
* [Tagless Stalker](../../../docs/animation/tagless-stalker.gif) · `taglessstalker.py` · Contact falls on frame 46 at 24 fps.
* [Cairn Hound](../../../docs/animation/cairn-hound.gif) · `cairnhound.py` · Contact falls on frame 49 at 24 fps.
* [Mirebound Parishioner](../../../docs/animation/mirebound.gif) · `mirebound.py` · Contact falls on frame 48 at 24 fps.
* [Vestry Drifter](../../../docs/animation/vestry-drifter.gif) · `vestrydrifter.py` · Contact falls on frame 51 at 24 fps.

### A bell beyond the water

Match the six new studies to the [first](../../../docs/BEAST-AUDIT-A.md) and [second](../../../docs/BEAST-AUDIT-B.md) bestiary audits. Check the Sexton, Smith and Rusk with `check-road-gear.mjs`. Test each regional coat. Confirm that the Parish and the Hart can cast Sigil, and that the Tick closes its guard without disturbing its feet.

* [The Sexton Below](../../../docs/animation/sexton-below.gif) · `sextonbelow.py` · Contact falls on frame 51 at 24 fps.
* [The Parish That Walks](../../../docs/animation/parish-that-walks.gif) · `parishthatwalks.py` · Contact falls on frame 68 at 24 fps.
* [Quenchless Smith](../../../docs/animation/quenchless-smith.gif) · `quenchlesssmith.py` · Contact falls on frame 50 at 24 fps.
* [Rusk, the Kiln Knight](../../../docs/animation/kiln-knight-rusk.gif) · `kilnknightrusk.py` · Contact falls on frame 61 at 24 fps.
* [Shard Tick](../../../docs/animation/shard-tick.gif) · `shardtick.py` · Contact falls on frame 48 at 24 fps.
* [Glasswood Hart](../../../docs/animation/glasswood-hart.gif) · `glasswoodhart.py` · Contact falls on frame 49 at 24 fps.

### The name in the bell

Fit the Vow Sweeper with `check-road-gear.mjs`. Check the five [Echo Choir models](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during Sigil, then compare each warning with the released strike.

* [Vow Sweeper](../../../docs/animation/vow-sweeper.gif) · `vowsweeper.py` · Contact falls on frame 51 at 24 fps.
* [Urn Whisper](../../../docs/animation/urn-whisper.gif) · `urnwhisper.py` · Contact falls on frame 49 at 24 fps.
* [Wall Canticle](../../../docs/animation/wall-canticle.gif) · `wallcanticle.py` · Contact falls on frame 61 at 24 fps.
* [Resonance Beadle](../../../docs/animation/resonance-beadle.gif) · `resonancebeadle.py` · Contact falls on frame 50 at 24 fps.
* [Stone Soprano](../../../docs/animation/stone-soprano.gif) · `stonesoprano.py` · Contact falls on frame 45 at 24 fps.
* [Cantor Oss, Voice Beneath Stone](../../../docs/animation/cantor-oss.gif) · `cantoross.py` · Contact falls on frame 48 at 24 fps.

### The toll at dusk

Check all five humanoid fittings with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during Guard, then compare each warning with the released strike.

* [Finger-Mice Colony](../../../docs/animation/finger-mice.gif) · `fingermice.py` · Contact falls on frame 49 at 24 fps.
* [Verdigris Ringer](../../../docs/animation/verdigris-ringer.gif) · `verdigrisringer.py` · Contact falls on frame 50 at 24 fps.
* [Memory Carillonneur](../../../docs/animation/memory-carillonneur.gif) · `memorycarillonneur.py` · Contact falls on frame 51 at 24 fps.
* [Dusk-Toll Collector](../../../docs/animation/dusk-toll-collector.gif) · `dusktollcollector.py` · Contact falls on frame 47 at 24 fps.
* [Admiral of the Inland Tide](../../../docs/animation/admiral-of-the-inland-tide.gif) · `inlandadmiral.py` · Contact falls on frame 48 at 24 fps.
* [Wicket Eater](../../../docs/animation/wicket-eater.gif) · `wicketeater.py` · Contact falls on frame 54 at 24 fps.

### The ticket home

Check all five humanoid fittings with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during Guard, then compare each warning with the released strike.

* [Smoke Notary](../../../docs/animation/smoke-notary.gif) · `smokenotary.py` · Contact falls on frame 51 at 24 fps.
* [Trench Waif](../../../docs/animation/trench-waif.gif) · `trenchwaif.py` · Contact falls on frame 51 at 24 fps.
* [Tide Sacristan](../../../docs/animation/tide-sacristan.gif) · `tidesacristan.py` · Contact falls on frame 50 at 24 fps.
* [Wicker Child](../../../docs/animation/wicker-child.gif) · `wickerchild.py` · Contact falls on frame 69 at 24 fps.
* [Knot-Leg Magus](../../../docs/animation/knot-leg-magus.gif) · `knotlegmagus.py` · Contact falls on frame 48 at 24 fps.
* [Furnace Louse](../../../docs/animation/furnace-louse.gif) · `furnacelouse.py` · Contact falls on frame 49 at 24 fps.

### A space in the music

Verify each human rig with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Clinker Page](../../../docs/animation/clinker-page.gif) · `clinkerpage.py` · Contact falls on frame 52 at 24 fps.
* [Mute Porter](../../../docs/animation/mute-porter.gif) · `muteporter.py` · Contact falls on frame 50 at 24 fps.
* [Pause Inquisitor](../../../docs/animation/pause-inquisitor.gif) · `pauseinquisitor.py` · Contact falls on frame 51 at 24 fps.
* [Breathless Note](../../../docs/animation/breathless-note.gif) · `breathlessnote.py` · Contact falls on frame 49 at 24 fps.
* [Interval Thief](../../../docs/animation/interval-thief.gif) · `intervalthief.py` · Contact falls on frame 48 at 24 fps.
* [Tooth Rook](../../../docs/animation/tooth-rook.gif) · `toothrook.py` · Contact falls on frame 49 at 24 fps.

### The price of an echo

Verify each human rig with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Marrow Factor](../../../docs/animation/marrow-factor.gif) · `marrowfactor.py` · Contact falls on frame 48 at 24 fps.
* [Pelvis Paladin](../../../docs/animation/pelvis-paladin.gif) · `pelvispaladin.py` · Contact falls on frame 47 at 24 fps.
* [Rope Larva](../../../docs/animation/rope-larva.gif) · `ropelarva.py` · Contact falls on frame 49 at 24 fps.
* [Echo Sutler](../../../docs/animation/echo-sutler.gif) · `echosutler.py` · Contact falls on frame 51 at 24 fps.
* [Vesper Engine](../../../docs/animation/vesper-engine.gif) · `vesperengine.py` · Contact falls on frame 86 at 24 fps.
* [Needle Pilgrim](../../../docs/animation/needle-pilgrim.gif) · `needlepilgrim.py` · Contact falls on frame 50 at 24 fps.

### A bed by the window

Verify each human rig with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Compass Slug](../../../docs/animation/compass-slug.gif) · `compassslug.py` · Contact falls on frame 49 at 24 fps.
* [Keel Crawler](../../../docs/animation/keel-crawler.gif) · `keelcrawler.py` · Contact falls on frame 48 at 24 fps.
* [Sheet Orderly](../../../docs/animation/sheet-orderly.gif) · `sheetorderly.py` · Contact falls on frame 48 at 24 fps.
* [Wax Nurse](../../../docs/animation/wax-nurse.gif) · `waxnurse.py` · Contact falls on frame 50 at 24 fps.
* [Matron of Empty Beds](../../../docs/animation/matron-empty-beds.gif) · `matronemptybeds.py` · Contact falls on frame 51 at 24 fps.
* [The House That Cares](../../../docs/animation/house-that-cares.gif) · `housethatcares.py` · Contact falls on frame 78 at 24 fps.

### The measure of a river

Verify each human rig with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Drawerling](../../../docs/animation/drawerling.gif) · `drawerling.py` · Contact falls on frame 49 at 24 fps.
* [Folded Registrar](../../../docs/animation/folded-registrar.gif) · `foldedregistrar.py` · Contact falls on frame 51 at 24 fps.
* [Master Cubit](../../../docs/animation/master-cubit.gif) · `mastercubit.py` · Contact falls on frame 55 at 24 fps.
* [Puddle Face](../../../docs/animation/puddle-face.gif) · `puddleface.py` · Contact falls on frame 50 at 24 fps.
* [The River That Remembers Backward](../../../docs/animation/river-remembers-backward.gif) · `riverremembersbackward.py` · Contact falls on frame 48 at 24 fps.
* [The Empty Caravan](../../../docs/animation/empty-caravan.gif) · `emptycaravan.py` · Contact falls on frame 69 at 24 fps.

### The last breath east

Verify each human rig with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Destination Erased](../../../docs/animation/destination-erased.gif) · `destinationerased.py` · Contact falls on frame 54 at 24 fps.
* [Sleeve Crawler](../../../docs/animation/sleeve-crawler.gif) · `sleevecrawler.py` · Contact falls on frame 49 at 24 fps.
* [Hollow Smelter](../../../docs/animation/hollow-smelter.gif) · `hollowsmelter.py` · Contact falls on frame 46 at 24 fps.
* [Collector of the Ninth Breath](../../../docs/animation/ninth-breath-collector.gif) · `ninthbreathcollector.py` · Contact falls on frame 50 at 24 fps.
* [The Lung-Tax Office](../../../docs/animation/lung-tax-office.gif) · `lungtaxoffice.py` · Contact falls on frame 48 at 24 fps.
* [Eastmost Penitent](../../../docs/animation/eastmost-penitent.gif) · `eastmostpenitent.py` · Contact falls on frame 58 at 24 fps.

### A guest from below

Verify each human rig with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Grave Cap](../../../docs/animation/grave-cap.gif) · `gravecap.py` · Contact falls on frame 52 at 24 fps.
* [Nerve Gardener](../../../docs/animation/nerve-gardener.gif) · `nervegardener.py` · Contact falls on frame 49 at 24 fps.
* [Communion Walker](../../../docs/animation/communion-walker.gif) · `communionwalker.py` · Contact falls on frame 49 at 24 fps.
* [The Orchard Below](../../../docs/animation/orchard-below.gif) · `orchardbelow.py` · Contact falls on frame 50 at 24 fps.
* [Hawser Hand](../../../docs/animation/hawser-hand.gif) · `hawserhand.py` · Contact falls on frame 48 at 24 fps.
* [Hinge Widow](../../../docs/animation/hinge-widow.gif) · `hingewidow.py` · Contact falls on frame 57 at 24 fps.

### The night ferry

Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Lanternhind](../../../docs/animation/lanternhind.gif) · `lanternhind.py` · Contact falls on frame 51 at 24 fps.
* [Folio Heron](../../../docs/animation/folio-heron.gif) · `folioheron.py` · Contact falls on frame 49 at 24 fps.
* [Bootlace Leveret](../../../docs/animation/bootlace-leveret.gif) · `bootlaceleveret.py` · Contact falls on frame 42 at 24 fps.
* [Castfin](../../../docs/animation/castfin.gif) · `castfin.py` · Contact falls on frame 50 at 24 fps.
* [Weir Mother](../../../docs/animation/weir-mother.gif) · `weirmother.py` · Contact falls on frame 48 at 24 fps.
* [Anther Barge](../../../docs/animation/anther-barge.gif) · `antherbarge.py` · Contact falls on frame 61 at 24 fps.

### A voice in the glass

Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Vowel Eel](../../../docs/animation/vowel-eel.gif) · `voweleel.py` · Contact falls on frame 49 at 24 fps.
* [Ladle Bough](../../../docs/animation/ladle-bough.gif) · `ladlebough.py` · Contact falls on frame 49 at 24 fps.
* [Mortar Lung](../../../docs/animation/mortar-lung.gif) · `mortarlung.py` · Contact falls on frame 48 at 24 fps.
* [Chimney Ram](../../../docs/animation/chimney-ram.gif) · `chimneyram.py` · Contact falls on frame 50 at 24 fps.
* [Quench Dancer](../../../docs/animation/quench-dancer.gif) · `quenchdancer.py` · Contact falls on frame 48 at 24 fps.
* [Vitrifier](../../../docs/animation/vitrifier.gif) · `vitrifier.py` · Contact falls on frame 64 at 24 fps.

### The hour under the floor

Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Pew Auger](../../../docs/animation/pew-auger.gif) · `pewauger.py` · Contact falls on frame 50 at 24 fps.
* [Escapement Nautilus](../../../docs/animation/escapement-nautilus.gif) · `escapementnautilus.py` · Contact falls on frame 49 at 24 fps.
* [Candlewake Crane](../../../docs/animation/candlewake-crane.gif) · `candlewakecrane.py` · Contact falls on frame 53 at 24 fps.
* [Gloam Cricket](../../../docs/animation/gloam-cricket.gif) · `gloamcricket.py` · Contact falls on frame 50 at 24 fps.
* [Halo Mole](../../../docs/animation/halo-mole.gif) · `halomole.py` · Contact falls on frame 48 at 24 fps.
* [Warp Shrew](../../../docs/animation/warp-shrew.gif) · `warpshrew.py` · Contact falls on frame 46 at 24 fps.

### A door on the far bank

Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Keelseed](../../../docs/animation/keelseed.gif) · `keelseed.py` · Contact falls on frame 50 at 24 fps.
* [Plummet Ray](../../../docs/animation/plummet-ray.gif) · `plummetray.py` · Contact falls on frame 50 at 24 fps.
* [Capstan Octopus](../../../docs/animation/capstan-octopus.gif) · `capstanoctopus.py` · Contact falls on frame 54 at 24 fps.
* [Graft Fox](../../../docs/animation/graft-fox.gif) · `graftfox.py` · Contact falls on frame 50 at 24 fps.
* [Counterpoise Frog](../../../docs/animation/counterpoise-frog.gif) · `counterpoisefrog.py` · Contact falls on frame 48 at 24 fps.
* [Marrow Mouse](../../../docs/animation/marrow-mouse.gif) · `marrowmouse.py` · Contact falls on frame 55 at 24 fps.
* [Lintel Sow](../../../docs/animation/lintel-sow.gif) · `lintelsow.py` · Contact falls on frame 50 at 24 fps.

### Names kept in trust

Compare the original review notes in the [cast audit](../../../docs/NON-MARCH-CAST-AUDIT.md) with each portrait. Review the new silhouettes from the rear as well as from the combat camera, then check that the last frame of each warning agrees with the contact in the Yard.

* [Mott Vane](../../../docs/animation/mott-vane.gif) · `mottvane.py` · Contact falls on frame 50 at 24 fps.
* [Wound-Scribe Keth](../../../docs/animation/wound-scribe-keth.gif) · `woundscribeketh.py` · Contact falls on frame 49 at 24 fps.
* [Ilar Rook](../../../docs/animation/ilar-rook-unhoused-shadow.gif) · `ilarrook.py` · Contact falls on frame 51 at 24 fps.
* [Davren Holt](../../../docs/animation/davren-holt-widower-of-unrecorded-wife.gif) · `davrenholt.py` · Contact falls on frame 50 at 24 fps.
* [Mara Quoin](../../../docs/animation/mara-quoin-counter-deed.gif) · `maraquoin.py` · Contact falls on frame 48 at 24 fps.
* [Jorem Mortality-Bearer](../../../docs/animation/jorem-mortality-bearer.gif) · `joremmortality.py` · Contact falls on frame 60 at 24 fps.

### Restoring Mott and Ilar

Mott Vane and Ilar Rook retain parts of their original rigs. Use the models from archive commit `28bf54a041f7daa2223973e466582b076bcd4e12` as the first input. These Git LFS pointers are relative to the archive checkout.

| Recipe | Original archive path | SHA-256 of the model |
|---|---|---|
| `mottvane.py` | `actor-production/work/actor-drafts/cast/mott_vane/landmark-distal-torso-inset-rig.glb` | `6b26a0cd1a2cd1b3f883686de1bcee9a41152c89149af8e5ec2824797d778e73` |
| `ilarrook.py` | `actor-production/work/actor-drafts/cast/ilar_rook_unhoused_shadow/ilar-rook-unhoused-shadow-authored.glb` | `497325c1d48e70603a20141f89658f827c7542f9fcec0e425a65235087db8504` |

In a separate archive checkout at that commit, run `git lfs pull` with `--include` set to the original archive path. Verify the downloaded bytes against the table. Pass that file as `ORIGINAL.glb` in the command at the top of the recipe and save the result to a separate output directory.

### The cairn at daybreak

Verify each human rig with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Lichen-Back Grazer](../../../docs/animation/lichen-back.gif) · `lichenback.py` · Contact falls on frame 52 at 24 fps.
* [Graveheat Matron](../../../docs/animation/graveheat-matron.gif) · `graveheatmatron.py` · Contact falls on frame 49 at 24 fps.
* [The Antlered Cairn](../../../docs/animation/antlered-cairn.gif) · `antleredcairn.py` · Contact falls on frame 58 at 24 fps.
* [Widow in the Glass](../../../docs/animation/widow-in-the-glass.gif) · `widowintheglass.py` · Contact falls on frame 50 at 24 fps.
* [Prior Cord](../../../docs/animation/prior-cord.gif) · `priorcord.py` · Contact falls on frame 48 at 24 fps.
* [Ribcage Screecher](../../../docs/animation/ribcage-screecher.gif) · `ribcagescreecher.py` · Contact falls on frame 53 at 24 fps.

These recipes use the original GLBs from archive revision `28bf54a041f7daa2223973e466582b076bcd4e12`. Check out that revision in a separate archive checkout with Git LFS, verify the model bytes and pass the listed file as `ORIGINAL.glb`.

| Recipe | Original archive path | SHA-256 of the model |
|---|---|---|
| `lichenback.py` | `actor-production/work/actor-drafts/bestiary/lichen_back/lichen-back-authored.glb` | `78bcfcdf09012ada51d751204e627963a16fe0464c50140060d9572d2af3ad0f` |

### The bell at low tide

Verify each human rig with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Borrowed Spine](../../../docs/animation/borrowed-spine.gif) · `borrowedspine.py` · Contact falls on frame 53 at 24 fps.
* [Reliquary Millipede](../../../docs/animation/reliquary-millipede.gif) · `reliquarymillipede.py` · Contact falls on frame 49 at 24 fps.
* [Ropewalker Revenant](../../../docs/animation/ropewalker.gif) · `ropewalker.py` · Contact falls on frame 46 at 24 fps.
* [Clapper Squire](../../../docs/animation/clapper-squire.gif) · `clappersquire.py` · Contact falls on frame 50 at 24 fps.
* [The Bell Without a Tower](../../../docs/animation/bell-without-tower.gif) · `bellwithouttower.py` · Contact falls on frame 48 at 24 fps.
* [Coral Knuckle](../../../docs/animation/coral-knuckle.gif) · `coralknuckle.py` · Contact falls on frame 59 at 24 fps.

These recipes use the original GLBs from archive revision `28bf54a041f7daa2223973e466582b076bcd4e12`. Check out that revision in a separate archive checkout with Git LFS, verify the model bytes and pass the listed file as `ORIGINAL.glb`.

| Recipe | Original archive path | SHA-256 of the model |
|---|---|---|
| `borrowedspine.py` | `actor-production/work/actor-drafts/bestiary/borrowed_spine/borrowed-spine-authored.glb` | `4314ea15a2190954c19c1a9741c7bdb32994b084644e03e54acf40e5292217f8` |
| `bellwithouttower.py` | `actor-production/work/actor-drafts/bestiary/bell_without_tower/bell-without-tower-authored.glb` | `c398bbe7838e200af68fd56aa653ea4ee1bcf7a1f0946255821907beecf9e0e5` |

Run `clappersquire.py` from the HOLLOW-MARCH root. Keep the original [portrait](../../../assets/bestiary/forms/bell-revenants/clapper-squire-v1.png) available as the source texture.

### What the fire left

Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Flint-Pelt Prowler](../../../docs/animation/flint-pelt.gif) · `flintpelt.py` · Contact falls on frame 49 at 24 fps.
* [Barrow Listener](../../../docs/animation/barrow-listener.gif) · `barrowlistener.py` · Contact falls on frame 49 at 24 fps.
* [Command Leech](../../../docs/animation/command-leech.gif) · `commandleech.py` · Contact falls on frame 43 at 24 fps.
* [Charm Mite](../../../docs/animation/charm-mite.gif) · `charmmite.py` · Contact falls on frame 50 at 24 fps.
* [Draft Taster](../../../docs/animation/draft-taster.gif) · `drafttaster.py` · Contact falls on frame 48 at 24 fps.
* [Crucible Centurion](../../../docs/animation/crucible-centurion.gif) · `cruciblecenturion.py` · Contact falls on frame 66 at 24 fps.

These recipes use the original GLBs from archive revision `28bf54a041f7daa2223973e466582b076bcd4e12`. Check out that revision in a separate archive checkout with Git LFS, verify the model bytes and pass the listed file as `ORIGINAL.glb`.

| Recipe | Original archive path | SHA-256 of the model |
|---|---|---|
| `flintpelt.py` | `actor-production/work/actor-drafts/bestiary/flint_pelt/flint-pelt-authored.glb` | `ae146db2a5453aeabac4242c794402135a0699fc76fc62e07e32b3ca49dc21ee` |
| `drafttaster.py` | `actor-production/work/actor-drafts/bestiary/draft_taster/draft-taster-authored.glb` | `d0303ce6b04e7c567656f0be762bd2f2ac51c2331fd8e61e97e70eb8b4efec53` |

### A cart of broken glass

Verify each human rig with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Splinter Doe](../../../docs/animation/splinter-doe.gif) · `splinterdoe.py` · Contact falls on frame 50 at 24 fps.
* [Reflection Finch](../../../docs/animation/reflection-finch.gif) · `reflectionfinch.py` · Contact falls on frame 49 at 24 fps.
* [Cracked Acolyte](../../../docs/animation/cracked-acolyte.gif) · `crackedacolyte.py` · Contact falls on frame 51 at 24 fps.
* [Curtain Listener](../../../docs/animation/curtain-listener.gif) · `curtainlistener.py` · Contact falls on frame 50 at 24 fps.
* [Wheel Porter](../../../docs/animation/wheel-porter.gif) · `wheelporter.py` · Contact falls on frame 48 at 24 fps.
* [Exhale Rag](../../../docs/animation/exhale-rag.gif) · `exhalerag.py` · Contact falls on frame 57 at 24 fps.

These recipes use the original GLBs from archive revision `28bf54a041f7daa2223973e466582b076bcd4e12`. Check out that revision in a separate archive checkout with Git LFS, verify the model bytes and pass the listed file as `ORIGINAL.glb`.

| Recipe | Original archive path | SHA-256 of the model |
|---|---|---|
| `splinterdoe.py` | `actor-production/work/actor-drafts/bestiary/splinter_doe/splinter-doe-authored.glb` | `a79940855bf9b661ca25f03e395453f8b456e9f74f069d1c630309cc7e450434` |
| `wheelporter.py` | `actor-production/work/actor-drafts/bestiary/wheel_porter/wheel-porter-authored.glb` | `9628f947a8eb7d8b631325598405309d8e0b987f184782dd2bb3bd3476e9849d` |

Run `reflectionfinch.py` from the HOLLOW-MARCH root. Keep the original [portrait](../../../assets/bestiary/forms/glasswood/reflection-finch-v3.png) available as the source texture.

### The road to the tide line

Verify each human rig with `check-road-gear.mjs`. Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Salt Compass](../../../docs/animation/salt-compass.gif) · `saltcompass.py` · Contact falls on frame 49 at 24 fps.
* [Horizon Kneeler](../../../docs/animation/horizon-kneeler.gif) · `horizonkneeler.py` · Contact falls on frame 49 at 24 fps.
* [Meridian Widow](../../../docs/animation/meridian-widow.gif) · `meridianwidow.py` · Contact falls on frame 52 at 24 fps.
* [Buoy Corpse](../../../docs/animation/buoy-corpse.gif) · `buoycorpse.py` · Contact falls on frame 50 at 24 fps.
* [Gutter Shuttle](../../../docs/animation/gutter-shuttle.gif) · `guttershuttle.py` · Contact falls on frame 48 at 24 fps.

These recipes use the original GLBs from archive revision `28bf54a041f7daa2223973e466582b076bcd4e12`. Check out that revision in a separate archive checkout with Git LFS, verify the model bytes and pass the listed file as `ORIGINAL.glb`.

| Recipe | Original archive path | SHA-256 of the model |
|---|---|---|
| `saltcompass.py` | `actor-production/work/actor-drafts/bestiary/salt_compass/salt-compass-authored.glb` | `c5033d8bc007076bcf48e17450d4b31ec83c18c328aea6ecc43a11169eff24bf` |
| `guttershuttle.py` | `actor-production/work/actor-drafts/bestiary/gutter_shuttle/gutter-shuttle-authored.glb` | `dc11a8b32e4387dd6d3944cb6c0b87e87da1cdaedfe5360d8229e804af189d3a` |

### Seeds of the next crossing

Check the [regional coats](../../../assets/bestiary/README.md) with `check-beast-variants.mjs`. Inspect the moving joints during each derived art, then compare each warning with the released strike.

* [Spoutback](../../../docs/animation/spoutback.gif) · `spoutback.py` · Contact falls on frame 48 at 24 fps.
* [Notchbill](../../../docs/animation/notchbill.gif) · `notchbill.py` · Contact falls on frame 49 at 24 fps.
* [Clasp Burr](../../../docs/animation/clasp-burr.gif) · `claspburr.py` · Contact falls on frame 42 at 24 fps.
* [Pollen Skater](../../../docs/animation/pollen-skater.gif) · `pollenskater.py` · Contact falls on frame 50 at 24 fps.
* [Crucible Pear](../../../docs/animation/crucible-pear.gif) · `cruciblepear.py` · Contact falls on frame 48 at 24 fps.

These recipes use the original GLBs from archive revision `28bf54a041f7daa2223973e466582b076bcd4e12`. Check out that revision in a separate archive checkout with Git LFS, verify the model bytes and pass the listed file as `ORIGINAL.glb`.

| Recipe | Original archive path | SHA-256 of the model |
|---|---|---|
| `spoutback.py` | `actor-production/work/actor-drafts/bestiary/spoutback/spoutback-authored.glb` | `beebe6df07efe3fc7008b81ab25632e5eda009ea5ef74ede15351405517b6668` |

### Six trades on the other side of the mirror

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#six-trades-on-the-other-side-of-the-mirror). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Linny Ternock](../../../docs/animation/linny-ternock.gif) · `linny.py` · Contact falls on frame 49 at 24 fps.
* [Bardel Pith](../../../docs/animation/bardel-pith.gif) · `bardel.py` · Contact falls on frame 49 at 24 fps.
* [Marrit Anvil](../../../docs/animation/marrit-anvil.gif) · `marrit.py` · Contact falls on frame 49 at 24 fps.
* [Cyr Malvek](../../../docs/animation/cyr-malvek.gif) · `cyr.py` · Contact falls on frame 50 at 24 fps.
* [Vira Axil](../../../docs/animation/vira-axil.gif) · `vira.py` · Contact falls on frame 48 at 24 fps.
* [Iven Coil](../../../docs/animation/iven-coil.gif) · `ivencoil.py` · Contact falls on frame 63 at 24 fps.

### Six ways to find the shore

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#six-ways-to-find-the-shore). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Arthur Pennel](../../../docs/animation/arthur-pennel.gif) · `arthur.py` · Contact falls on frame 49 at 24 fps.
* [Minda Lap](../../../docs/animation/minda-lap.gif) · `minda.py` · Contact falls on frame 49 at 24 fps.
* [Berm Collet](../../../docs/animation/berm-collet.gif) · `berm.py` · Contact falls on frame 45 at 24 fps.
* [Willow Quay](../../../docs/animation/willow-quay.gif) · `willow.py` · Contact falls on frame 50 at 24 fps.
* [Polly Ven](../../../docs/animation/polly-ven.gif) · `polly.py` · Contact falls on frame 48 at 24 fps.
* [Elsa Mink](../../../docs/animation/elsa-mink.gif) · `elsa.py` · Contact falls on frame 63 at 24 fps.

### The letter and the locked door

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-letter-and-the-locked-door). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Matty Wickes](../../../docs/animation/matty-wickes.gif) · `mattywickes.py` · Contact falls on frame 47 at 24 fps.
* [Orlo Fenwick](../../../docs/animation/orlo-fenwick.gif) · `orlofenwick.py` · Contact falls on frame 49 at 24 fps.
* [Bolette Venn](../../../docs/animation/bolette-venn.gif) · `bolettevenn.py` · Contact falls on frame 54 at 24 fps.
* [Pello March](../../../docs/animation/pello-march.gif) · `pellomarch.py` · Contact falls on frame 50 at 24 fps.
* [Len Hodges](../../../docs/animation/len-hodges.gif) · `lenhodges.py` · Contact falls on frame 48 at 24 fps.
* [Bel Crowfoot](../../../docs/animation/bel-crowfoot.gif) · `belcrowfoot.py` · Contact falls on frame 67 at 24 fps.

### The last place at the table

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-last-place-at-the-table). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Burnie Vell](../../../docs/animation/burnie-vell.gif) · `burnievell.py` · Contact falls on frame 48 at 24 fps.
* [Amon Pleat](../../../docs/animation/amon-pleat.gif) · `amonpleat.py` · Contact falls on frame 49 at 24 fps.
* [Altan Beech](../../../docs/animation/altan-beech.gif) · `altanbeech.py` · Contacts fall on frames 31, 39 and 47 at 24 fps.
* [Jonquil Berrin](../../../docs/animation/jonquil-berrin.gif) · `jonquilberrin.py` · Contact falls on frame 50 at 24 fps.
* [Selda Ditch](../../../docs/animation/selda-ditch.gif) · `seldaditch.py` · Contact falls on frame 48 at 24 fps.
* [Gwen Skerry](../../../docs/animation/gwen-skerry.gif) · `gwenskerry.py` · Contact falls on frame 69 at 24 fps.

### The song across the shoals

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-song-across-the-shoals). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Petrel Wick](../../../docs/animation/petrel-wick.gif) · `petrelwick.py` · Contact falls on frame 46 at 24 fps. The next two notes echo on frames 52 and 57.
* [Ronnet Try](../../../docs/animation/ronnet-try.gif) · `ronnettry.py` · Contact falls on frame 49 at 24 fps.
* [Osse Bellam](../../../docs/animation/osse-bellam.gif) · `ossebellam.py` · Contacts fall on frames 41 and 53 at 24 fps.
* [Yule Appen](../../../docs/animation/yule-appen.gif) · `yuleappen.py` · Contact falls on frame 50 at 24 fps.
* [Pavel Keat](../../../docs/animation/pavel-keat.gif) · `pavelkeat.py` · Contact falls on frame 48 at 24 fps.
* [Petra Doff](../../../docs/animation/petra-doff.gif) · `petradoff.py` · Contact falls on frame 72 at 24 fps.

### Six places at the bench

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#six-places-at-the-bench). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Sidra Weft](../../../docs/animation/sidra-weft.gif) · `sidraweft.py` · Contact falls on frame 55 at 24 fps.
* [Neris Cade](../../../docs/animation/neris-cade.gif) · `neriscade.py` · Contact falls on frame 49 at 24 fps.
* [Lysa Odd](../../../docs/animation/lysa-odd.gif) · `lysaodd.py` · Contact falls on frame 46 at 24 fps.
* [Kiva Meade](../../../docs/animation/kiva-meade.gif) · `kivameade.py` · Contact falls on frame 50 at 24 fps.
* [Linnet Gowe](../../../docs/animation/linnet-gowe.gif) · `linnetgowe.py` · Contact falls on frame 48 at 24 fps.
* [Damra Kite](../../../docs/animation/damra-kite.gif) · `damrakite.py` · Contact falls on frame 67 at 24 fps.

### The ninth stroke

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-ninth-stroke). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Tove Brail](../../../docs/animation/tove-brail.gif) · `tovebrail.py` · Contacts fall on frames 47, 52 and 57 at 24 fps.
* [Iskar Fettle](../../../docs/animation/iskar-fettle.gif) · `iskarfettle.py` · Contact falls on frame 49 at 24 fps.
* [Una Tillot](../../../docs/animation/una-tillot.gif) · `unatillot.py` · Contacts fall on frames 31, 38, 45, 52, 59, 66 and 73 at 24 fps.
* [Sable Trine](../../../docs/animation/sable-trine.gif) · `sabletrine.py` · Contact falls on frame 50 at 24 fps.
* [Orxa Null](../../../docs/animation/orxa-null.gif) · `orxanull.py` · Contact falls on frame 48 at 24 fps.
* [Brenz Gloam](../../../docs/animation/brenz-gloam.gif) · `brenzgloam.py` · Contact falls on frame 92 at 24 fps.

### Eleven clean pillowcases

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#eleven-clean-pillowcases). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Maisy Kepp](../../../docs/animation/maisy-kepp.gif) · `maisykepp.py` · Contact falls on frame 52 at 24 fps.
* [Fenn Docket](../../../docs/animation/fenn-docket.gif) · `fenndocket.py` · Contact falls on frame 49 at 24 fps.
* [Avice Carrow](../../../docs/animation/avice-carrow.gif) · `avicecarrow.py` · Contacts fall on frames 39 and 52 at 24 fps.
* [Sut the Underclerk](../../../docs/animation/sut-the-underclerk.gif) · `sutunderclerk.py` · Contact falls on frame 50 at 24 fps.
* [Hobbis Wax](../../../docs/animation/hobbis-wax.gif) · `hobbiswax.py` · Contact falls on frame 48 at 24 fps.
* [Old Varkel](../../../docs/animation/old-varkel.gif) · `oldvarkel.py` · Contact falls on frame 73 at 24 fps.

### The last bowl

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-last-bowl). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Tavia Rindle](../../../docs/animation/tavia-rindle.gif) · `taviarindle.py` · Contacts fall on frames 46, 49 and 52 at 24 fps.
* [Dorn Crofter](../../../docs/animation/dorn-crofter.gif) · `dorncrofter.py` · Contact falls on frame 49 at 24 fps.
* [Sylva Churn](../../../docs/animation/sylva-churn.gif) · `sylvachurn.py` · Contacts fall on frames 31, 42 and 53 at 24 fps.
* [Eckel Tyne](../../../docs/animation/eckel-tyne.gif) · `eckeltyne.py` · Contact falls on frame 50 at 24 fps.
* [Polly Chimewell](../../../docs/animation/polly-chimewell.gif) · `pollychimewell.py` · Contact falls on frame 48 at 24 fps.
* [Venna Sallow](../../../docs/animation/venna-sallow.gif) · `vennasallow.py` · Contact falls on frame 84 at 24 fps.

### Under the waterline

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#under-the-waterline). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Prent Lowes](../../../docs/animation/prent-lowes.gif) · `prentlowes.py` · Contacts fall on frames 46, 51 and 57 at 24 fps.
* [Mort Tagley](../../../docs/animation/mort-tagley.gif) · `morttagley.py` · Contact falls on frame 49 at 24 fps.
* [Roderick Guile](../../../docs/animation/roderick-guile.gif) · `roderickguile.py` · Contacts fall on frames 37 and 57 at 24 fps.
* [Nel Hartwood](../../../docs/animation/nel-hartwood.gif) · `nelhartwood.py` · Contact falls on frame 50 at 24 fps.
* [Alwynn Rusk](../../../docs/animation/alwynn-rusk.gif) · `alwynnrusk.py` · Contact falls on frame 48 at 24 fps.
* [Renna Vale](../../../docs/animation/renna-vale.gif) · `rennavale.py` · Contact falls on frame 74 at 24 fps.

### The seventh horizon

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-seventh-horizon). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Saela Ryne](../../../docs/animation/saela-ryne.gif) · `saelaryne.py` · Contact falls on frame 56 at 24 fps.
* [Idra Keat](../../../docs/animation/idra-keat.gif) · `idrakeat.py` · Contact falls on frame 49 at 24 fps.
* [Wendell Vick](../../../docs/animation/wendell-vick.gif) · `wendellvick.py` · Contacts fall on frames 31, 38, 45, 52, 59 and 66 at 24 fps.
* [Iva Suttle](../../../docs/animation/iva-suttle.gif) · `ivasuttle.py` · Contact falls on frame 50 at 24 fps.
* [Olo Bestwick](../../../docs/animation/olo-bestwick.gif) · `olobestwick.py` · Contact falls on frame 48 at 24 fps.
* [Orvis Cole](../../../docs/animation/orvis-cole.gif) · `orviscole.py` · Contact falls on frame 80 at 24 fps.

### A door in the sky

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#a-door-in-the-sky). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Zella Krait](../../../docs/animation/zella-krait.gif) · `zellakrait.py` · Contacts fall on frames 54 and 59 at 24 fps.
* [Drex Vanta](../../../docs/animation/drex-vanta.gif) · `drexvanta.py` · Contact falls on frame 49 at 24 fps.
* [Loxley Nix](../../../docs/animation/loxley-nix.gif) · `loxleynix.py` · Contacts fall on frames 39 and 59 at 24 fps.
* [Clem Arbour](../../../docs/animation/clem-arbour.gif) · `clemarbour.py` · Contact falls on frame 50 at 24 fps.
* [Rozel Hook](../../../docs/animation/rozel-hook.gif) · `rozelhook.py` · Contact falls on frame 48 at 24 fps.
* [Gann Orlop](../../../docs/animation/gann-orlop.gif) · `gannorlop.py` · Contact falls on frame 74 at 24 fps.

### A place to sleep

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#a-place-to-sleep). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Mott Sumner](../../../docs/animation/mott-sumner.gif) · `mottsumner.py` · Contact falls on frame 55 at 24 fps.
* [Orin Wakefield](../../../docs/animation/orin-wakefield.gif) · `orinwakefield.py` · Contact falls on frame 49 at 24 fps.
* [Merrin Dale](../../../docs/animation/merrin-dale.gif) · `merrindale.py` · Contact falls on frame 54 at 24 fps.
* [Gill Yander](../../../docs/animation/gill-yander.gif) · `gillyander.py` · Contact falls on frame 50 at 24 fps.
* [Dissy Elder](../../../docs/animation/dissy-elder.gif) · `dissyelder.py` · Contact falls on frame 48 at 24 fps.
* [Kessa Dulm](../../../docs/animation/kessa-dulm.gif) · `kessadulm.py` · Contact falls on frame 82 at 24 fps.

### Names read aloud

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#names-read-aloud). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Missus Dread](../../../docs/animation/missus-dread.gif) · `missusdread.py` · Contacts fall on frames 44, 50 and 57 at 24 fps.
* [Pith Adder](../../../docs/animation/pith-adder.gif) · `pithadder.py` · Contact falls on frame 49 at 24 fps.
* [Garn of the Quench](../../../docs/animation/garn-of-the-quench.gif) · `garnofthequench.py` · Contact falls on frame 67 at 24 fps.
* [Hewin Cot](../../../docs/animation/hewin-cot.gif) · `hewincot.py` · Contact falls on frame 50 at 24 fps.
* [Talla Skep](../../../docs/animation/talla-skep.gif) · `tallaskep.py` · Contact falls on frame 48 at 24 fps.
* [Brig Malvern](../../../docs/animation/brig-malvern.gif) · `brigmalvern.py` · Contact falls on frame 84 at 24 fps.

### The absent husband

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-absent-husband). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Hira Talc](../../../docs/animation/hira-talc.gif) · `hiratalc.py` · Contacts fall on frames 44 and 56 at 24 fps.
* [Orren Rooke](../../../docs/animation/orren-rooke.gif) · `orrenrooke.py` · Contact falls on frame 49 at 24 fps.
* [Bera Driftwick](../../../docs/animation/bera-driftwick.gif) · `beradriftwick.py` · Contacts fall on frames 41 and 61 at 24 fps.
* [Pippa Valeglass](../../../docs/animation/pippa-valeglass.gif) · `pippavaleglass.py` · Contact falls on frame 50 at 24 fps.
* [Gannet Olvey](../../../docs/animation/gannet-olvey.gif) · `gannetolvey.py` · Contact falls on frame 48 at 24 fps.
* [Jannic Bore](../../../docs/animation/jannic-bore.gif) · `jannicbore.py` · Contact falls on frame 84 at 24 fps.

### The measure of a day

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-measure-of-a-day). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Marda Fennel](../../../docs/animation/marda-fennel.gif) · `mardafennel.py` · Contact falls on frame 51 at 24 fps.
* [Jora Linnet](../../../docs/animation/jora-linnet.gif) · `joralinnet.py` · Contact falls on frame 49 at 24 fps.
* [Hilde Briar](../../../docs/animation/hilde-briar.gif) · `hildebriar.py` · Contacts fall on frames 34 and 56 at 24 fps.
* [Theron Clout](../../../docs/animation/theron-clout.gif) · `theronclout.py` · Contact falls on frame 50 at 24 fps.
* [Rinna Cowl](../../../docs/animation/rinna-cowl.gif) · `rinnacowl.py` · Contact falls on frame 48 at 24 fps.
* [Tallis Grebe](../../../docs/animation/tallis-grebe.gif) · `tallisgrebe.py` · Contact falls on frame 74 at 24 fps.

### Forty suppers

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#forty-suppers). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Vesta Shore](../../../docs/animation/vesta-shore.gif) · `vestashore.py` · Contacts fall on frames 44, 50 and 55 at 24 fps.
* [Aurelian Ness](../../../docs/animation/aurelian-ness.gif) · `aurelianness.py` · Contact falls on frame 49 at 24 fps.
* [Vassu Pearl](../../../docs/animation/vassu-pearl.gif) · `vassupearl.py` · Contacts fall on frames 37, 53 and 69 at 24 fps.
* [Elske Fray](../../../docs/animation/elske-fray.gif) · `elskefray.py` · Contact falls on frame 50 at 24 fps.
* [Davy Ettle](../../../docs/animation/davy-ettle.gif) · `davyettle.py` · Contact falls on frame 48 at 24 fps.
* [Horace Gild](../../../docs/animation/horace-gild.gif) · `horacegild.py` · Contact falls on frame 64 at 24 fps.

### The waterline

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-waterline). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Ida Swanne](../../../docs/animation/ida-swanne.gif) · `idaswanne.py` · Contact falls on frame 51 at 24 fps.
* [Sivert Coil](../../../docs/animation/sivert-coil.gif) · `sivertcoil.py` · Contact falls on frame 49 at 24 fps.
* [Kilda Merren](../../../docs/animation/kilda-merren.gif) · `kildamerren.py` · Contacts fall on frames 35, 44, 53, 62 and 71 at 24 fps.
* [Tammie Bolt](../../../docs/animation/tammie-bolt.gif) · `tammiebolt.py` · Contact falls on frame 50 at 24 fps.
* [Innis Dove](../../../docs/animation/innis-dove.gif) · `innisdove.py` · Contact falls on frame 48 at 24 fps.
* [Ulan Wroth](../../../docs/animation/ulan-wroth.gif) · `ulanwroth.py` · Contact falls on frame 70 at 24 fps.

### The keeping of small accounts

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-keeping-of-small-accounts). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Cissy Creel](../../../docs/animation/cissy-creel.gif) · `cissycreel.py` · Contacts fall on frames 44 and 56 at 24 fps.
* [Ewan Prell](../../../docs/animation/ewan-prell.gif) · `ewanprell.py` · Contact falls on frame 49 at 24 fps.
* [Wilma Gale](../../../docs/animation/wilma-gale.gif) · `wilmagale.py` · Contact falls on frame 48 at 24 fps.
* [Githa Sway](../../../docs/animation/githa-sway.gif) · `githasway.py` · Contact falls on frame 50 at 24 fps.
* [Tella Pave](../../../docs/animation/tella-pave.gif) · `tellapave.py` · Contact falls on frame 48 at 24 fps.
* [Taro Glen](../../../docs/animation/taro-glen.gif) · `taroglen.py` · Contact falls on frame 54 at 24 fps.

### The violet line

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-violet-line). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Asta Splice](../../../docs/animation/asta-splice.gif) · `astasplice.py` · Contacts fall on frames 41, 50 and 59 at 24 fps.
* [Yevra Glass](../../../docs/animation/yevra-glass.gif) · `yevraglass.py` · Contact falls on frame 49 at 24 fps.
* [Odinel Vossik](../../../docs/animation/odinel-vossik.gif) · `odinelvossik.py` · Contacts fall on frames 42, 54, 66 and 78 at 24 fps.
* [Adra Pinch](../../../docs/animation/adra-pinch.gif) · `adrapinch.py` · Contact falls on frame 50 at 24 fps.
* [Yorn Brisk](../../../docs/animation/yorn-brisk.gif) · `yornbrisk.py` · Contact falls on frame 48 at 24 fps.
* [Pella Lusk](../../../docs/animation/pella-lusk.gif) · `pellalusk.py` · Contact falls on frame 76 at 24 fps.

### The road back

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-road-back). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Numa Stile](../../../docs/animation/numa-stile.gif) · `numastile.py` · Contact falls on frame 48 at 24 fps.
* [Tolla Rusk](../../../docs/animation/tolla-rusk.gif) · `tollarusk.py` · Contact falls on frame 49 at 24 fps.
* [Janna Gooden](../../../docs/animation/janna-gooden.gif) · `jannagooden.py` · Contacts fall on frames 39 and 61 at 24 fps.
* [Lewin Spall](../../../docs/animation/lewin-spall.gif) · `lewinspall.py` · Contact falls on frame 50 at 24 fps.
* [Merrick Gull](../../../docs/animation/merrick-gull.gif) · `merrickgull.py` · Contact falls on frame 48 at 24 fps.
* [Osa Kemp](../../../docs/animation/osa-kemp.gif) · `osakemp.py` · Contact falls on frame 72 at 24 fps.

### The garden beyond the seal

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-garden-beyond-the-seal). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Alma Grieve](../../../docs/animation/alma-grieve.gif) · `almagrieve.py` · Contacts fall on frames 52 and 55 at 24 fps.
* [Mateo Spelt](../../../docs/animation/mateo-spelt.gif) · `mateospelt.py` · Contact falls on frame 49 at 24 fps.
* [Rowan Glass](../../../docs/animation/rowan-glass.gif) · `rowanglass.py` · Contact falls on frame 54 at 24 fps.
* [Ansel Pry](../../../docs/animation/ansel-pry.gif) · `anselpry.py` · Contact falls on frame 50 at 24 fps.
* [Lysanne Chip](../../../docs/animation/lysanne-chip.gif) · `lysannechip.py` · Contact falls on frame 48 at 24 fps.
* [Harra Twelve](../../../docs/animation/harra-twelve.gif) · `harratwelve.py` · Contact falls on frame 64 at 24 fps.

### One shoe from every pair

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#one-shoe-from-every-pair). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Verret the Slim](../../../docs/animation/verret-the-slim.gif) · `verrettheslim.py` · Contacts fall on frames 47, 55 and 64 at 24 fps.
* [Malda Knock](../../../docs/animation/malda-knock.gif) · `maldaknock.py` · Contact falls on frame 49 at 24 fps.
* [Cantor Spite](../../../docs/animation/cantor-spite.gif) · `cantorspite.py` · Contacts fall on frames 40, 55 and 70 at 24 fps.
* [Lys Buckle](../../../docs/animation/lys-buckle.gif) · `lysbuckle.py` · Contact falls on frame 50 at 24 fps.
* [Cale Pinner](../../../docs/animation/cale-pinner.gif) · `calepinner.py` · Contact falls on frame 48 at 24 fps.
* [Enid Cosh](../../../docs/animation/enid-cosh.gif) · `enidcosh.py` · Contact falls on frame 52 at 24 fps.

### The third hand

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-third-hand). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Nim Tremain](../../../docs/animation/nim-tremain.gif) · `nimtremain.py` · Contacts fall on frames 52 and 64 at 24 fps.
* [Ruth Sandlace](../../../docs/animation/ruth-sandlace.gif) · `ruthsandlace.py` · Contact falls on frame 49 at 24 fps.
* [Cormac Muirfin](../../../docs/animation/cormac-muirfin.gif) · `cormacmuirfin.py` · Contact falls on frame 56 at 24 fps.
* [Dessa Cawl](../../../docs/animation/dessa-cawl.gif) · `dessacawl.py` · Contact falls on frame 50 at 24 fps.
* [Balin Fluke](../../../docs/animation/balin-fluke.gif) · `balinfluke.py` · Contact falls on frame 48 at 24 fps.
* [Elsin Cresset](../../../docs/animation/elsin-cresset.gif) · `elsincresset.py` · Contact falls on frame 78 at 24 fps.

### The number in the spoon

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-number-in-the-spoon). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Burt Flet](../../../docs/animation/burt-flet.gif) · `burtflet.py` · Contacts fall on frames 36 and 62 at 24 fps.
* [Hester Morrel](../../../docs/animation/hester-morrel.gif) · `hestermorrel.py` · Contact falls on frame 49 at 24 fps.
* [Emmie Hobnail](../../../docs/animation/emmie-hobnail.gif) · `emmiehobnail.py` · Contacts fall on frames 44, 56 and 68 at 24 fps.
* [Trema Vail](../../../docs/animation/trema-vail.gif) · `tremavail.py` · Contact falls on frame 50 at 24 fps.
* [Jackel Vint](../../../docs/animation/jackel-vint.gif) · `jackelvint.py` · Contact falls on frame 48 at 24 fps.
* [Junie Hasp](../../../docs/animation/junie-hasp.gif) · `juniehasp.py` · Contact falls on frame 58 at 24 fps.

### The ninth wagon

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-ninth-wagon). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Skalt Bolt](../../../docs/animation/skalt-bolt.gif) · `skaltbolt.py` · Contact falls on frame 53 at 24 fps.
* [Coryn Flint](../../../docs/animation/coryn-flint.gif) · `corynflint.py` · Contact falls on frame 49 at 24 fps.
* [Gailen Fitz](../../../docs/animation/gailen-fitz.gif) · `gailenfitz.py` · Contact falls on frame 54 at 24 fps.
* [Ross Farthing](../../../docs/animation/ross-farthing.gif) · `rossfarthing.py` · Contact falls on frame 50 at 24 fps.
* [Marn Bodkin](../../../docs/animation/marn-bodkin.gif) · `marnbodkin.py` · Contact falls on frame 48 at 24 fps.
* [Ilva Garth](../../../docs/animation/ilva-garth.gif) · `ilvagarth.py` · Contact falls on frame 66 at 24 fps.

### Breakfast at low tide

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#breakfast-at-low-tide). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Ferris Noon](../../../docs/animation/ferris-noon.gif) · `ferrisnoon.py` · Contacts fall on frames 50, 55 and 60 at 24 fps.
* [Derrick Bale](../../../docs/animation/derrick-bale.gif) · `derrickbale.py` · Contact falls on frame 49 at 24 fps.
* [Odo Thresher](../../../docs/animation/odo-thresher.gif) · `odothresher.py` · Contacts fall on frames 41 and 66 at 24 fps.
* [Tris Cleary](../../../docs/animation/tris-cleary.gif) · `triscleary.py` · Contact falls on frame 50 at 24 fps.
* [Keir Tingle](../../../docs/animation/keir-tingle.gif) · `keirtingle.py` · Contact falls on frame 48 at 24 fps.
* [Bree Aspen](../../../docs/animation/bree-aspen.gif) · `breeaspen.py` · Contact falls on frame 68 at 24 fps.

### Beds for the road

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#beds-for-the-road). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Aster Coldbed](../../../docs/animation/aster-coldbed.gif) · `astercoldbed.py` · Contacts fall on frames 48, 54 and 60 at 24 fps.
* [Brammel Bow](../../../docs/animation/brammel-bow.gif) · `brammelbow.py` · Contact falls on frame 49 at 24 fps.
* [Corin Wyre](../../../docs/animation/corin-wyre.gif) · `corinwyre.py` · Contact falls on frame 52 at 24 fps.
* [Porla Jenk](../../../docs/animation/porla-jenk.gif) · `porlajenk.py` · Contact falls on frame 50 at 24 fps.
* [Yvette Knot](../../../docs/animation/yvette-knot.gif) · `yvetteknot.py` · Contact falls on frame 48 at 24 fps.
* [Paul Dornay](../../../docs/animation/paul-dornay.gif) · `pauldornay.py` · Contact falls on frame 70 at 24 fps.

### The missing rungs

Match each model to the [six register portraits](../../../assets/ART_ROSTER.md#the-missing-rungs). Inspect the hands against both light and dark backgrounds. Keep the carried objects close to the palms as the arms turn.

* [Unna Rend](../../../docs/animation/unna-rend.gif) · `unnarend.py` · Contacts fall on frames 45, 56 and 63 at 24 fps.
* [Merek Tin](../../../docs/animation/merek-tin.gif) · `merektin.py` · Contact falls on frame 49 at 24 fps.
* [Elspie Mull](../../../docs/animation/elspie-mull.gif) · `elspiemull.py` · Contact falls on frame 63 at 24 fps.
* [Dovet Clove](../../../docs/animation/dovet-clove.gif) · `dovetclove.py` · Contact falls on frame 50 at 24 fps.
* [Suvi Brant](../../../docs/animation/suvi-brant.gif) · `suvibrant.py` · Contact falls on frame 48 at 24 fps.
* [Bran Lowrush](../../../docs/animation/bran-lowrush.gif) · `branlowrush.py` · Contact falls on frame 48 at 24 fps.
