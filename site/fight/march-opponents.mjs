import { legacyProfiles } from './legacy-opponents.mjs';
import actionReviews from '../model-catalog/action-reviews.json' with {type:'json'};
import clips from './march-clips.json' with {type:'json'};
import catalog from '../model-catalog/catalog.json' with {type:'json'};
import reviews from '../march-roster/model-reviews.json' with {type:'json'};
import roster from '../../packages/content/src/march-roster.json' with {type:'json'};

// Impact frame, reach, facing in Blender (degrees clockwise from -Y), body
// height in the yard, warning, and optional half-width of a locked lane.
// The optional final value sets a camera radius for long bodies and tails.
// A ring hits in all directions. Unmarked attacks sweep forward.
const moves = {
  romi_hay: [37, 2.42, 0, 2.17, 'The bucket swings back. Move clear of the indigo spray.', .72],
  galen_sedge: [35, 2.39, 0, 2.21, 'A flute slips out of the case. Cross the path of its note.', .58],
  yetta_crowl: [33, 2.27, 0, 2.14, 'The cushion gathers light. Sidestep the burst of colour.', .75],
  soren_rooke: [40, 2.18, 0, 2.21, 'The star stencil starts to turn. Leave the painted line.', .66],
  cartshade_harrier: [37, 2.93, 0, 2.07, 'The wings fold. Follow the bright beak and sidestep.', .55],
  saddleburr_clinger: [34, 1.66, -22, 1.21, 'The burrs rock. Step back before the bite.', .62],
  gravel_fan_moth: [41, 2.72, 0, 1.55, 'Two pale antennae rise from the gravel. Circle the pile.', .82],
  wayside_shoveller: [41, 2.54, 41, 1.54, 'One broad paw plants. Pass it to avoid the gravel.', .87],
  dilan_mire: [41, 2.47, 0, 2.19, 'Two pack bells rise together. Sidestep the bronze rings.', .74],
  mera_glade: [42, 2.44, 0, 2.17, 'The measure fills. Step out of the stream of cold tea.', .73],
  tollin_fern: [31, 2.07, 0, 2.2, 'Tollin pulls a tuft free. Move past the flying wool.', .61],
  milepost_mimic: [47, 2.99, 32, 3.14, 'Chalk flakes off the stone. Retreat before the legs unfold.', 1.06],
  thistle_charger: [34, 2.73, 0, 1.92, 'The purple burrs shiver. Cross the hoofprints before the charge.', .67],
  road_ribbon_serpent: [39, 2.43, 0, 1.69, 'The ribbon pulls straight. Sidestep the spring.', .54],
  asha_burr: [31, 2.5, 0, 2.15, 'Asha lifts the cobbler’s stick. Back out of the sweep.', .83],
  borin_dace: [38, 2.59, 0, 2.22, 'The spare wheel turns. Cross its path.', .56],
  clara_tuff: [28, 1.67, 0, 2.18, 'The stone comes to the shoulder. Sidestep the shove.', .76],
  rut_antler: [39, 2.59, 0, 2.26, 'An antler scrapes the bank. Leave the outside lane clear.', 1.18],
  wheelcap_weevil: [44, 2.49, -48, 1.15, 'The hub spins. Step across the rut before the roll.', .6],
  axle_crook: [36, 2.96, 0, 1.74, 'It rocks over the low hip. Move toward the longer stride.', 1.17],
  lissi_dell: [34, 2.35, 0, 2.15, 'The lantern panes turn. Dodge the golden stairs.', .59],
  rolm_thaw: [44, 2.05, 0, 2.23, 'The block tilts in the tongs. Sidestep the ice.', .74],
  evan_truss: [29, 2.05, 0, 2.22, 'Two taps overhead. Back away from the diagonal sweep.', .7],
  neve_wren: [34, 2.48, 0, 2.16, 'Five ribbons spread. Retreat before they snap taut.', .75],
  slate_vein_skitter: [33, 2.73, 0, 1.34, 'The throat stripe shines. Move off the slate.', .51],
  understep_flitter: [36, 1.68, 37, 1.85, 'One wing taps the ceiling. Clear the next step.', .63],
  brick_dust_borer: [45, 2.67, 0, 1.395, 'Brick dust falls in a circle. Get outside the rim.', {radius:.60,engage:2.16}],
  floodchain_haunt: [47, 2.90, 27, 2.34, 'The chain pulls taut through the water. Cross the line.', .6],
  juna_hem: [39, 2.53, 0, 2.16, 'The chalk marks line up. Sidestep the surge.', .62],
  fira_clove: [41, 2.21, 0, 2.15, 'Fira tips the basket. Sidestep the lunging calico.', .8],
  otto_lint: [34, 1.72, 0, 2.16, 'Otto lifts the cup to listen. Sidestep the push.', .65],
  sump_jaw: [44, 3.41, 50, 1.36, 'One jaw pins the floor. Keep clear of the free side.', 1.18],
  mildew_lantern: [44, 2.58, 0, 2.06, 'Two green pulses. Move when the feelers draw in.', .77],
  threadbare_mouser: [39, 2.62, 0, 1.24, 'The button eyes disappear. Dodge when the tail twitches.', .56],
  damar_root: [37, 2.41, 0, 2.21, 'Damar lifts the ceramic fork. Sidestep the flying tiles.', .61],
  pia_loam: [39, 2.27, 0, 2.18, 'The skillet lid rises. Back away from the steam.', .78],
  elior_thimble: [27, 1.65, 0, 2.13, 'Elior checks the lens. Sidestep the loose grate pin.', .76],
  grate_shadow: [36, 2.22, 0, 1.15, 'The shadow slips through the bars. Follow the whiskers.', .61],
  copper_pipe_crawler: [42, 2.82, -28, .71, 'Count the clicks. Step aside when the last joint locks.', .66],
  mortar_slug: [40, 2.54, 0, 1.61, 'Wet mortar darkens under the belly. Cross the seam.', .72],
  iris_jut: [34, 2.29, 0, 2.15, 'The printed anchor lifts off the page. Sidestep the charcoal.', .59],
  viko_plank: [41, 2.26, 0, 2.24, 'The measure opens. Sidestep the last fold.', .65],
  enna_hake: [29, 2.09, 0, 2.18, 'She lifts the satchel. Back out of the swing.', .57],
  solvi_reel: [38, 2.2, 0, 2.21, 'The shoulder reel spins. Sidestep the brass loop.', .81],
  slipway_gull: [35, 2.2, 0, 1.71, 'The broad foot drags. Watch the narrow foot for the turn.', .83],
  pulley_widow: [46, 2.26, 37, 2.08, 'The pulley turns. Keep clear of the falling rope.', .58],
  foghorn_wailer: [48, 2.59, 0, 2.7, 'A cone of fog forms. Leave it before the low note sounds.', .85],
  hull_rasp: [38, 2.13, 32, 1.27, 'A pale stripe appears. Cross it before the slide.', .69],
  faron_lusk: [41, 2.45, 0, 2.22, 'The book opens. Cross the path of the first brass note.', .67],
  wenna_slip: [37, 2.26, 0, 2.2, 'Watch the shoulder roll. Back away from the checked curtain.', .78],
  gerrit_pool: [32, 2.26, 0, 2.22, 'He tests the scent on paper. Leave the cloud of perfume.', .75],
  chainclaw_lobster: [43, 2.38, 29, 1.58, 'The claws lock together. Back out of the chain loop.', .97],
  coil_sail_adder: [37, 2.85, 0, 1.86, 'Wind fills the hood. Step across the path of the strike.', .5],
  bilge_glutton: [44, 2.42, 0, 1.62, 'Tar bubbles on its throat. Get beyond the landing ripple.', .89],
  ludo_quay: [37, 2.39, 0, 2.18, 'The key turns. Sidestep the letters from the drowned locker.', .62],
  tess_drail: [33, 1.87, 0, 2.2, 'A quiet tap tests the hull. Back away before the full swing.', .69],
  sana_blot: [35, 2.59, 0, 2.176, 'She wrings out the flag. Back away as it unfolds.', .8],
  rope_rat_kinglet: [39, 2.39, 0, 1.2, 'The rope tail goes taut. Step aside before the leap.', .5],
  ballast_brawler: [47, 2.55, 25, 3.36, 'The chain goes taut. Back away until the stones part.', 1.34],
  docklamp_mosquito: [33, 2.50, 0, 1.68, 'The abdomen brightens. Sidestep the glowing wick.', .43],
  aden_gull: [35, 2.40, 0, 2.2, 'Watch the waxed wheel. Sidestep when the pulley spins.', .55],
  marnie_bale: [39, 2.36, 0, 2.2, 'The glass float swings back. Cross the line before it returns.', .65],
  kito_varn: [26, 1.86, 0, 2.21, 'Glass swings from one hand. Step back as the bottle rises.', .74],
  vaila_dray: [31, 1.93, 0, 2.17, 'She rocks the sieve. Pull clear before the glass spills.', .83],
  shingle_snatcher: [42, 2.50, 23, 1.38, 'One pebble slides uphill. Stop short of the opening claw.', .69],
  rip_current_eel: [40, 2.51, 0, .67, 'The fins turn edge on. Cross the dark streak in the water.', .48],
  brineglass_limpet: [39, 2.58, 0, 1.32, 'The shell rocks once. Move across the slope before it slides.', .75],
  surf_scraper: [37, 2.85, 8, .8, 'Sand flies sideways. Move off the bare patch before the sweep.', 1.33],
  orrel_lash: [38, 2.47, 0, 2.2, 'The seam stretches open. Back away before the net unfurls.', .82],
  hetty_greyfin: [28, 2.25, 0, 2.22, 'The pan rises to her shoulder. Step back before the sweep.', .78],
  faye_lorn: [38, 2.35, 0, 2.2, 'The charts turn toward you. Sidestep the three compass roses.', .61],
  shoreline_auger: [36, 2.52, 0, 1.0, 'Bubbles trace a spiral. Cross behind the trail.', .58],
  paddlejaw_diver: [49, 2.28, 54, 1.34, 'The tail throws up spray. Watch the wake for a second dive.', .63],
  kelp_cloak_crane: [36, 2.63, 0, 2.12, 'The mantle rises. Cross the path of the lowered bill.', .43],
  brina_shoal: [31, 1.65, 0, 2.16, 'The spindle winds up. Move as she swings the bow.', .66],
  tomis_reef: [37, 2.35, 0, 2.2, 'The square screen rises. Step aside before the wet paper flies.', .68],
  sae_dune: [40, 2.27, 0, 2.22, 'The trumpet dips toward the shingle. Cross the rolling stones.', .79],
  spur_shell_hound: [43, 2.33, 49, 1.94, 'One shell spur drops. Circle toward the raised shoulder.', .83],
  tide_tassel: [40, 2.71, 0, 2.01, 'White tassels bunch together. Back out before they spread.', 1.31],
  keel_cat: [40, 1.70, 7.9, 1.57, 'The fin folds flat. Sidestep as the kelp tail snaps right.', .56],
  pavo_silt: [35, 2.21, 0, 2.21, 'The line goes slack. Step aside as the weight swings free.', .55],
  yara_speargrass: [37, 2.24, 0, 2.2, 'The cactus blooms. Back away from the spiral of pollen.', .68],
  dov_hearn: [41, 2.54, 0, 2.23, 'The dial catches sunlight. Cross the beam before it flares.', .64],
  uma_serr: [35, 2.23, 0, 2.32, 'She lifts the bundle and points. Dodge before she bows.', .74],
  thirst_wicker: [39, 2.74, 0, 2.74, 'The cups knock together. Circle the opposite shoulder.', .87],
  gnomon_stalker: [38, 2.95, 0, 2.13, 'The spine tilts toward the sun. Step across the shadow.', .54],
  salt_lather_jackal: [44, 1.98, 51.22, 2.17, 'Salt hackles rise. Wait for the feint before you dodge.', .57],
  oasis_blister: [35, 2.68, 36.8, 1.54, 'One sac drains. Move away from the darker blue flank.', .75],
  esme_clast: [39, 2.51, 0, 2.19, 'She sketches twice. Step aside when the pencil points at you.', .58],
  rik_vial: [38, 2.20, 0, 2.3, 'Dew gathers on the coils. Back away from the crescent.', .66],
  nara_shale: [32, 1.71, 0, 2.17, 'She studies the slab. Back away as the four bells swing.', .56],
  sunsplit_glider: [39, 2.41, 42.51, 1.52, 'Mica glitters on the banking fins. Leave the sunlit path.', .84],
  drywell_skink: [35, 2.47, 0, 1.48, 'The neck frill rattles. Back out before the fan opens.', .56],
  rattle_husk: [43, 2.44, 0, 2.11, 'The claws go still. Evade the tail when the seedpod rattles.', .62],
  tarin_foss: [30, 1.95, 0, 2.19, 'She raises the sample vial. Step back as the lantern swings low.', .75],
  ola_kern: [34, 1.84, 0, 2.32, 'The knee rises under the apron. Step clear of the salt spray.', .81],
  brami_dove: [35, 2.35, 0, 2.07, 'He pours shade into his palm. Dodge as his hand opens.', .64],
  whitepan_viper: [38, 2.78, 0, 1.77, 'Salt falls from the crown. Cross the shadow before the strike.', .51],
  crust_stepper: [47, 3.15, 58.61, 2.93, 'The forehoof hangs in the air. Step out of the fresh cracks.', .38],
  dune_flask_beetle: [42, 2.74, 0, 1.155, 'The flask tips. Move past the empty side before the roll.', .91],
  taney_bell: [36, 2.42, 0, 2.12, 'She stretches the red thread across the hoop. Dodge the snap.', .52],
  rem_vell: [33, 1.86, 0, 2.28, 'He tucks in the book. Step clear of the brass star.', .56],
  ysol_knot: [36, 2.44, 0, 2.20, 'The tassel swings low. Sidestep the whip of the rope.', .68],
  dara_quin: [37, 2.46, 0, 2.18, 'She pulls the rubbing taut. Step aside as the chalk marks lift.', .69],
  bell_dust_bat: [34, 2.49, 0, 1.55, 'Dust gathers on its ears. Move against the drift.', .54],
  folio_stalker: [42, 2.56, 61.36, 2.29, 'The pages part. Step outside the hooked forelegs.', .73],
  pew_rail_ram: [34, 2.77, 0, 2.00, 'One hoof folds under its chest. Cross the aisle.', .76],
  chantry_threadworm: [41, 2.50, 0, 1.12, 'Red threads stretch low. Sidestep before they tighten.', .65],
  gwena_moss: [30, 1.93, 0, 2.16, 'She lifts the basket to her left. Back away from the lavender sweep.', .82],
  pal_aster: [32, 1.76, 0, 2.29, 'He braces the board. Step aside as his free hand leaves his hip.', .52],
  sel_ard: [34, 2.51, 0, 2.17, 'The stack tips back. Step out of the ringing slates.', .68],
  vault_waxwing: [48, 2.9, 59.30, 1.61, 'The seals knock together. Clear the space beneath its wings.', .64],
  vellum_spinner: [33, 2.74, 0, 1.42, 'The ink flickers. Cross the thread before it tightens.', .47],
  cloister_burrower: [38, 2.39, 0, 1.13, 'A green tile rises. Step clear of the broken grout.', .64],
  dell_oriel: [32, 1.71, 0, 2.28, 'The press rises over one shoulder. Keep clear of its broad edge.', .71],
  runa_folden: [39, 2.52, 0, 2.07, 'She crouches behind the wicker tray. Step out of the wax spray.', .78],
  ivo_nesset: [37, 2.16, 0, 2.24, 'He taps the short pipe. Move aside as the brass rings unfold.', .67],
  margin_nibbler: [34, 2.56, 0, 1.28, 'The paper fringe lifts in a wave. Sidestep the leap.', .51],
  chapel_echo: [45, 2.09, 42.23, 2.68, 'Two footfalls, two ripples. Keep moving until the echo fades.', .93],
  organ_pipe_viper: [34, 2.77, 0, 1.92, 'The long pipe sounds first. Sidestep when the short pipe answers.', .47],
  zera_wicklow: [35, 2.23, 0, 2.22, 'The ink-stained fingers rise. Step clear of the black arc.', .67],
  hett_sorn: [34, 2.44, 0, 2.27, 'He rocks the wedge back. Step clear of the wood chips.', .69],
  nima_cinder: [33, 2.58, 0, 2.18, 'The brass case swings. Step out of the frost plume.', .65],
  keir_cobb: [25, 1.72, 0, 2.26, 'A red glove slips behind the strap. Dodge the lunge.', .52],
  ash_ladle_golem: [45, 2.42, 18.68, 3.22, 'The scoop digs in. Pass behind the planted shoulder.'],
  crucible_scuttler: [42, 2.06, -15.24, 1.43, 'The claws rap the bowl three times. Back off before they fall.', .86],
  cinder_sieve_worm: [42, 2.33, 0, 2.60, 'The mouth contracts. Sidestep the flare.', .72],
  ventwing_rook: [39, 2.21, -7.95, 1.21, 'One wing shades the eyes. Move toward the shaded side.', .52],
  inder_clay: [28, 1.92, 0, 2.27, 'The pot tilts in his left arm. Get clear of the heavy sweep.'],
  anis_bask: [39, 2.16, 0, 2.24, 'The brush lifts high. Sidestep the cobalt swallow.', .54],
  odo_spur: [37, 2.53, 0, 2.22, 'He twists the rag. Dodge the spray of amber oil.', .75],
  kilnwhistle_runner: [38, 3.4, 0, 2.02, 'The porcelain ribs flare in sequence. Cross the lane as the head dips.', .66],
  glaze_needle: [34, 2.56, -47.61, 1.27, 'Six legs tuck in. Sidestep the sting.', .43],
  frit_skimmer: [40, 2.32, 0, 1.22, 'It turns broadside. Leave the path of the skidding fins.', .78],
  eska_rill: [35, 2.55, 0, 2.24, 'His green visor drops. Dodge the fan of glaze.', .79],
  cor_rindle: [36, 2.18, 0, 2.25, 'The rake swings low. Retreat before the glass scatters.'],
  tova_lye: [26, 1.71, 0, 2.13, 'She braces the mould against her chest. Step out of its path.', .54],
  scoria_mauler: [34, 3.42, 0, 2.05, 'Steam jets from one nostril. Step toward the cooler side.', .81],
  flue_siphon: [40, 2.24, 26.13, 1.48, 'The ears open. Leave the rising dust before the talons land.', .8],
  slag_tapper: [55, 1.87, 0, 1.36, 'Two taps test the sides. The third strikes the middle.', .56],
  pol_dew: [36, 2.44, 0, 2.24, 'The lantern swings back. Dodge the fan of bog lights.', .7],
  iona_ness: [35, 2.49, 0, 2.2, 'The spade dips left. Back away from the low sweep.'],
  jori_wale: [32, 1.96, 0, 2.3, 'His hand rises. Roll past the spread of bone combs.'],
  maud_weir: [36, 1.69, 0, 2.18, 'She braces the frame. Step clear of the yellow boot.', .58],
  sedge_hook_heron: [36, 2.66, 64, 2.49, 'The bill drops to the water. Sidestep the thrust.', .38],
  blackwater_slink: [38, 2.34, 46.81, 1.06, 'The forked fin dips. Clear the broad sweep.', 1.08],
  peatback_groundling: [40, 2.10, 0, 1.69, 'The head withdraws. Sidestep the falling shell.', .86],
  drownlight_drifter: [44, 2.03, 0, 2.34, 'The low lamp darkens. Leave the pool before all three sink.', 'ring'],
  deni_hush: [36, 2.5, 0, 2.14, 'The jar lifts. Sidestep the leech before it springs.', .49],
  vera_hull: [33, 2.19, 0, 2.16, 'The net lifts. Step clear before it opens.', .74],
  las_marr: [38, 2.16, 0, 2.11, 'The first tap tests the ground. Step aside on the second.', .61],
  eelgrass_strangler: [39, 2.87, 48.13, 1.88, 'One reed loop tightens. Cross behind the knot.', .58],
  mudbell_toad: [40, 2.00, 0, 1.16, 'The throat touches the water. Roll past the ripple.', .79],
  rush_loom_spider: [39, 2.34, 0, 1.57, 'The sail folds left. Sidestep the splinters.', .44],
  etta_gorse: [33, 2.69, 0, 2.19, 'She draws the fork back. Step aside before the sparks fly.', .57],
  orsa_glint: [29, 2.05, 0, 2.14, 'The mat crosses her chest. Sidestep the fringe.', .69],
  lev_mote: [34, 2.17, 0, 2.36, 'He draws a hand low. Sidestep the rising spray.', .61],
  reedjaw_skulker: [36, 3.13, 33.8, .93, 'The straw splits. Step clear of the open jaws.', .64, 3.9],
  bog_lantern_fly: [38, 1.64, 0, 1.5, 'The lantern dims. Dodge the dive when it lights again.', .61],
  mire_bucket_crab: [32, 1.81, 0, 1.36, 'The handle tips left. Roll past the paddle claw.'],
  tilla_dane: [34, 2.34, 0, 2.19, 'The turnip swings by its leaves. Sidestep the throw.', .5],
  amos_bracken: [28, 1.79, 0, 2.2, 'The square flicks open. Dodge the long arm.', .52],
  jana_vetch: [32, 2.35, 0, 2.18, 'The whistle touches her lips. Sidestep the golden pulse.', .63],
  kell_oren: [37, 1.8, 0, 2.26, 'He tests the distance. Dodge the second reach.', .54],
  coffin_clicker: [43, 2.54, 0, .87, 'The shell clicks shut. Step out of its path.', .62],
  ditchfold_creeper: [41, 2.64, 22.35, .74, 'The front legs fold up. Sidestep the moving wall.', .89],
  standing_stone_walker: [46, 2.95, 0, 3, 'Both hands plant. Sidestep the line of thorns.', .72],
  iben_rusk: [39, 2.16, 0, 2.23, 'A hand dips into the horn. Sidestep the spray of beans.', .67],
  rhea_oat: [24, 1.73, 0, 2.16, 'She draws a comb under her cape. Roll past the sweep.'],
  noll_brace: [34, 1.74, 0, 2.23, 'He stops to listen. Step aside as the mallet rises.', .54],
  shale_pincer: [34, 2.08, 30.94, 1.51, 'The white tail shields one claw. Circle to the open side.', .64],
  wreath_sifter: [36, 1.56, 0, 1.23, 'The wreath shakes. Follow the ribbon and dodge the dive.', .5],
  fence_runner: [30, 2.32, 0, 1.15, 'The fox dips its head. Sidestep the five barbs.', .56],
  eris_holt: [31, 1.82, 0, 2.18, 'The survey staff rises. Step away from the boundary.'],
  perrin_lark: [36, 2.16, 0, 2.27, 'The mallet lifts. Sidestep the stone chips.', .64],
  siv_harrow: [23, 2.26, 0, 2.17, 'The free hand leaves the belt. Sidestep the rising spade.', .51],
  mound_knocker: [39, 1.29, 0, 1.18, 'A hollow stamp. Stay clear of both heels.'],
  barrow_breaker: [37, 2.7, -33.23, 1.63, 'The claws dig in. Step off the gravel crest.', .83],
  rutted_ripper: [34, 1.82, 0, 1.33, 'The wolf sinks into a rut. Cross its path.', .49],
  hesta_moor: [26, 1.88, 0, 2.19, 'The sisters lean apart. Sidestep the long arm.', .55],
  davo_keel: [34, 2.39, 0, 2.31, 'The shutters open. Sidestep the salt spray.', .65],
  fara_winn: [31, 1.89, 0, 2.4, 'The mantle opens. Evade the twin lashes.'],
  irin_baleen: [37, 2.09, 0, 2.28, 'The pails rise. Step aside before the spill.', .7],
  cella_under: [32, 1.68, 2.86, 1.62, 'The arch bows. Step clear of both feet.', .94],
  darr_woad: [22, 1.73, 25, 2.2, 'The purses part. Evade the swing.'],
  jeth_bow: [36, 2.52, 0, 2.28, 'The ladle rises. Step aside as the kettle exhales.', .61],
  sera_tillow: [34, 1.95, 63.6, 2.32, 'The front root spreads. Sidestep the stamp.', .6],
  uma_sallow: [29, 1.74, 0, 2.36, 'Both bells lift. Back away from the veil.'],
  orven_tack: [38, 2.22, 0, 2.48, 'Two taps. The third beat shakes the ground.', 'ring'],
  mila_thrum: [32, 1.51, 0, 2.41, 'Arms spread. Evade as the threads cross.'],
  ebin_yoke: [24, 1.95, 45, 2, 'The cradle rocks back. Sidestep the pole.', .58],
  nett_ower: [34, 1.55, -8, 2.53, 'The eyes close in turn. Evade the lantern flare.'],
  dorra_clack: [32, 1.5, 8.6, 1.32, 'Two taps. Step aside as both hands rise.', .46],
  illa_rung: [31, 1.51, 0, 2.43, 'The arms open. Sidestep the low lunge.', .53],
  carris_vane: [24, 2.38, 0, 2.23, 'The sails stretch taut. Sidestep the gust.', .72],
  owey_rasp: [32, 2.14, 0, 1.94, 'The jaws spread. Leave the path of the bellow.', .64],
  cato_cress: [30, 1.83, 0, 2.17, 'Watch the scale pan. Sidestep the upswing.', .59],
  leda_pike: [28, 2.47, 0, 2.15, 'The glove opens. Cross the bird’s path.', .48],
  noam_flint: [25, 2.53, 30, 2.21, 'Watch the staff tip. Evade the swing.'],
  tinder_prowler: [44, 1.65, -53.13, 1.25, 'The mane sparks. Leave the circle.', 'ring'],
  harl_tench: [34, 1.51, 0, 2.38, 'The fins spread. Sidestep the lunge.', .51],
  sootpot_brute: [39, 2.1, 0, 2.82, 'Two rattles. Back away from the slam.'],
  bess_arn: [22, 1.65, 0, 2.2, 'Step away as the pump key rises.'],
  mira_croft: [31, 2.12, 0, 2.14, 'An open hand. Sidestep the seeds.', .55],
  fenn_kiver: [21, 1.96, 0, 2.26, 'Step past the rising brush.'],
  pump_leech: [33, 1.96, 0, .9, 'The collar tightens. Sidestep the jaws.', .325],
  alma_tern: [22, 2.24, 0, 2.18, 'The peel rises. Evade the sweep.'],
  joss_ell: [15, 1.73, 0, 2.26, 'The frame tilts. Sidestep the brace.', .63],
  halric_penn: [18, 1.72, 0, 2.25, 'Watch the swing of the satchel.'],
  una_dorr: [20, 2.12, 0, 2.2, 'Step back from the crescent.'],
  bodil_knell: [30, 1.77, 0, 2.56, 'The clapper swings. Leave the arc.'],
  mavis_latch: [24, 1.76, 0, 2.02, 'Two knocks. Evade as the shutters open.'],
  bread_mite_swarm: [17, 1.75, 90, .82, 'The mites gather. Leave the swarm.'],
  cairn_rack: [28, 2.39, 90, 3.06, 'The crown dips. Evade the long tine.'],
  chimney_kite: [28, 1.87, -90, 1.85, 'The tail folds. Cross the dive path.', .54],
  cinder_snout: [38, 1.83, 43, 1.68, 'Two scrapes. Cross the charge.', .66],
  hearth_draft: [34, 2.88, 53, 2.17, 'The ash gathers. Leave the gust.', .59],
  rooftile_lurker: [25, 1.63, -74, .94, 'The tiles rise. Dodge the slide.', .53],
  shutter_gnawer: [14, 1.59, 52, 1.08, 'The forefeet lift. Avoid the bite.'],
  tallow_flutter: [37, 1.47, 0, 1.06, 'Wax falls. Leave the pool.', 'ring']
};

// Light contacts before the main strike. Frame, damage share and lateral
// displacement in local yard units. Turning either actor rotates the lanes.
const flurries = {
  slag_tapper: {grazes:[[18,.2,-.52],[35,.2,.52]]},
  chapel_echo: {
    grazes:[[26,.3,-.18]], finalOffset:.18,
    response:'Change direction. The second ripple lands on the other side.'
  }
};

function catalogKey(id,group){
  // A field guide boss still owns a bestiary model and profile.
  const catalog=legacyProfiles[id]?.catalog ?? (group==='enemies'||group==='bestiary'?'bestiary':'cast');
  return catalog+'/'+id;
}

export function yardEntry(row, group, model, review, ledger, revision) {
  const key = catalogKey(row.id,group);
  revision=model?.archiveRevision??revision;
  if (!model?.webgl || review?.sha256 !== model.sha256 || ledger?.key !== key) return null;
  const legacy=legacyProfiles[row.id];
  if(legacy ? legacy.group!==group : ['bosses','bestiary','cast','register','origins'].includes(group))return null;
  const frames = ledger.frames;
  if (!['Idle','Move','Attack','Hit','Victory','Yield'].every(n => Number.isInteger(frames?.[n]) && frames[n]>0))
    return null;
  const [contact,reach,yaw,height,cue,shape,viewRadius] = legacy?.move ?? moves[row.id] ??
    [Math.round(frames.Attack*.55),1.8,0,2.16,'Step clear of the amber sweep.'];
  if (contact<1 || contact>=frames.Attack) throw Error('Review impact frame for '+key);
  let previous=0,remaining=1;
  const series=legacy??flurries[row.id];
  const finalOffset=series?.finalOffset??0;
  if(!Number.isFinite(finalOffset)||(finalOffset!==0&&!(typeof shape==='number'&&shape>0)))
    throw Error('Offset contact requires a lane for '+key);
  const grazes=series?.grazes?.map(([frame,share,offset=0])=>{
    if(!Number.isInteger(frame)||frame<=previous||frame>=contact||!(share>0&&share<remaining))
      throw Error('Review flurry for '+key);
    if(!Number.isFinite(offset)||(offset!==0&&!(typeof shape==='number'&&shape>0)))
      throw Error('Offset contact requires a lane for '+key);
    previous=frame;
    remaining-=share;
    return {time:frame/24,share,offset};
  });
  const pool = shape === 'ring';
  const halfWidth = typeof shape==='number' ? shape : undefined;
  // {radius, engage} fixes a circle ahead of the actor. Reach is its far edge.
  const circle = shape && typeof shape==='object' ? shape : undefined;
  if(circle && !(Number.isFinite(circle.radius) && Number.isFinite(circle.engage) && circle.radius>0 &&
    reach>2*circle.radius && circle.engage>reach-2*circle.radius && circle.engage<reach))
    throw Error('Invalid landing circle for '+key);
  if(circle?.lockAt!=null && !(circle.listenFrom>=0 && circle.listenFrom<circle.lockAt && circle.lockAt<contact/24))
    throw Error('Invalid listening window for '+key);
  if(circle?.centers){
    const {centers,radius}=circle;
    if(circle.lockAt!=null||!Array.isArray(centers)||centers.length!==(grazes?.length??0)+1||
      !centers.every(point=>Array.isArray(point)&&point.length===2&&point.every(Number.isFinite)&&
        point[1]>radius&&point[1]+radius<=reach+.0001))
      throw Error('Review landing sequence for '+key);
  }
  const cone=legacy?.cone;
  if(cone && !(cone.start>=0 && cone.start<cone.engage && cone.engage<reach &&
    cone.halfWidth>0 && cone.halfWidth<halfWidth))
    throw Error('Invalid cone for '+key);
  const splitOffset=legacy?.splitOffset;
  if(splitOffset!=null && !(Number.isFinite(splitOffset)&&halfWidth>0&&splitOffset>halfWidth&&splitOffset<reach*.82))
    throw Error('Split lanes must leave an open center for '+key);
  const brief = cue+' '+(cone?(legacy.coneCue??'The dust spreads out from the hood.'):splitOffset?(legacy.splitCue??'Both bands lock when the candles rise.'):grazes?.some(hit=>hit.offset) ? 'Watch the gold lane shift after each strike.' : halfWidth ? 'The gold lane locks when the attack begins.' :
    circle?.centers ? 'A new circle marks each impact.' : circle?.lockAt ? 'When the ears fold, leave the circle before the leap lands.' : circle ? 'The amber circle locks when the attack begins.' : pool ? 'Move beyond the amber ring before impact.' : 'Close in during recovery.');
  return {
    key, group, recovery:legacy?.recovery, name:row.name, region:row.region, cue, brief, yaw, height, reach, halfWidth, pool,
    viewRadius,grazes,finalOffset,splitOffset,response:series?.response,
    circle, cone, engage:circle?.engage??cone?.engage??reach*.82, attack:frames.Attack/24, impact:contact/24, hit:frames.Hit/24,
    frames, sha256:model.sha256,
    url:'https://media.githubusercontent.com/media/GOSTROGIS/HOLLOW-MARCH-WEB/'+revision+'/actor-production/'+model.model
  };
}

export const marchOpponents = {};
for (const group of ['people','enemies','mutants']) {
  for (const row of roster[group]) {
    const key = catalogKey(row.id,group);
    const model = catalog.actors[key];
    const entry = yardEntry(row,group,model,reviews[key],clips[model?.sha256],catalog.revision);
    if (entry) marchOpponents[row.id] = entry;
  }
}

for(const [id,profile] of Object.entries(legacyProfiles)){
  const key=catalogKey(id,profile.group);
  const model=catalog.actors[key];
  const entry=yardEntry({id,...profile},profile.group,model,actionReviews[key],clips[model?.sha256],catalog.revision);
  if(entry)marchOpponents[id]=entry;
}
