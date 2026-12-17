import { legacyProfiles } from './legacy-opponents.mjs';
// Shared by the yard simulation and the two character sheets. No save or UI state.
import march from '../../packages/content/src/march-roster.json' with {type:'json'};
import order from '../../packages/content/src/saint-procession.json' with {type:'json'};

export const attributes = Object.freeze(['vigor', 'endurance', 'strength', 'dexterity', 'resolve', 'focus']);
export const baseRank = 10;
export const maxRank = 9999;
// Dungeon foes deep in a descent reach twice the player's cap, so there is
// always a fight left at the bottom.
export const foeCap = 19998;
const forms = new Map([...march.enemies, ...order.beasts].map(({id,form})=>[id,form]));

// Earlier catalogs include animals in humanoid families, and humanoids in
// beast families. Resolve the actual body from the individual field notes.
const fieldForms = {
  crab:'knell_crab knucklelatch hinge_widow heel_crab',
  stag:'lanternhind gantry_elk writ_stag glasswood_hart splinter_doe cathedral_stag',
  ram:'tallow_kid chimney_ram', cairnRam:'warm_cairn_ram',
  spider:'gutter_shuttle spoutback widow_in_the_glass',
  bird:'noon_shrike gallows_peacock notchbill rain_gable ridgecock tick_wren plaster_finch shade_kite reflection_finch ribcage_screecher tooth_rook',
  heron:'folio_heron candlewake_crane',
  marten:'dripping_marten',
  pike:'ferry_pike',
  ferret:'rime_ferret', stonejaw:'stonejaw_vixen',
  boar:'tithe_sow sleet_tusker lintel_sow oathstone_boar',
  cicada:'choir_cicada',
  beetle:'yardling clasp_burr pew_auger shard_tick mirror_beetle furnace_louse charm_mite',
  ironroot:'ironroot_auroch', bison:'pace_ox lichen_back sump_ox', courser:'falsewater_camel',
  // The riderless shadow gallops at the same pace as a courser, but
  // the suspended bells carry its summons beyond the hoof strike.
  spectralCourser:'last_outrider',
  golem:'eastmost_penitent pikeflower crucible_pear ladle_bough antlered_cairn',
  hare:'bootlace_leveret satchel_jack mist_hare',
  ray:'castfin plummet_ray', toad:'weir_mother counterpoise_frog',
  mantis:'pollen_skater gloam_cricket', tortoise:'anther_barge vellum_tortoise pail_newt',
  // The carved faces on the Cantor's wings sustain a second voice.
  choirMantis:'cantor_in_oak',
  eel:'seam_eel vowel_eel knotjaw hymn_eel', lizard:'mortar_lung shuttleback',
  moth:'quench_dancer vitrifier razorwing_moth urn_moth',
  snail:'rasp_snail grainshell keelseed compass_slug', nautilus:'escapement_nautilus',
  badger:'snuffcap halo_mole', octopus:'capstan_octopus silhouette_press',
  rat:'warp_shrew marrow_mouse finger_mice', fox:'graft_fox barrow_listener',
  hound:'recess_hound cairn_hound graveheat_matron flint_pelt',
  cat:'flue_lynx', glassLynx:'sapmirror_lynx', worm:'cairn_maggot rope_larva', prism:'prism_larva',
  leech:'pearl_lamprey', centipede:'reliquary_millipede draft_taster',
  // The early bestiary's silhouette tags describe whole families. Use the
  // painted body and notes to distinguish a transformed creature from a
  // humanoid who shares the same family, e.g. Netling and Harpooner.
  // Webbed feet and a flexible spine favour turns over heavy impacts.
  amphibian:'moonless_netling brackish_mimic',
  crawler:'ledger_crawler sheet_orderly drawerling keel_crawler command_leech',
  colony:'the_borrowed_saint parish_that_walks crypt_assembler grave_cap communion_walker orchard_below',
  creeper:'root_fingerling hawser_hand sleeve_crawler',
  wraith:'needle_pilgrim captain_under_keel upstream_widow culvert_bishop keeper_beneath_grate direction_eater gutter_double urn_whisper choirmaster_without_lungs breathless_note interval_thief aisle_floater puddle_face river_remembers_backward exhale_rag',
  relic:'salt_compass meridian_widow buoy_corpse ropewalker ninth_breath_collector bog_charm_tender wall_canticle stone_soprano cantor_oss resonance_beadle nave_resonator folded_registrar coral_reeve',
  bell:'bell_without_tower vesper_engine',
  carapace:'crucible_centurion pelvis_paladin',
  // The upright shell carries enough glass for a second reflective
  // surface on each shoulder. The paired mirrors focus the light.
  mirrorGolem:'saint_of_closed_mirrors',
  // The prism array channels the names from the drawers through the lamp.
  archiveGolem:'warehouse_one_body',
  // The arch carries the city on two pillars. The tolls cast in sequence.
  cityGolem:'destination_without_land',
  chain:'borrowed_spine marrow_factor empty_caravan',
  // The Tenant carries a masonry kiln between its ribs. Bracing it slows the turn.
  bastion:'ash_tenant drowned_nave house_that_cares lung_tax_office destination_erased',
  wheel:'curtain_listener wheel_porter',
  vessel:'fleet_one_shadow',
  // Two envoys share one coat and a knotted spine. Their combined weight
  // resists stagger and their opposing strides slow each change of direction.
  paired:'armistice_giant',
  cocoon:'maw_behind_mercy',
  // The six feet carry an ox-sized grub. Its tiled belly absorbs blows,
  // while a full roll hits harder than an unarmoured worm.
  grub:'hearthworm',
  // Six hooves brace a narrow torso. The cope adds no armour.
  hexapod:'vathriel',
  // Six hooves brace the ewe as she swings the bell. Frozen fleece
  // takes the edge off a blow but slows her turn.
  bellwether:'snow_bellwether',
  // The thin body carries square brass scales. Hinged toes keep
  // the lizard nimble, but its flat tail has little weight.
  brassLizard:'jamb_lizard',
  // Broad shoulders drive the head upward. Powerful digging arms
  // give it a strong burst, but velvet offers no armour.
  mole:'pall_mole',
  // Salt pillars put weight behind a shoulder charge and slow
  // the turn. Their brittle crust shields only the back.
  camel:'brine_camel',
  // Heavy forequarters strengthen the bite. The high shoulders
  // let it pivot quickly, even on the second pass.
  hyena:'rut_hyena',
  // Rooted hooves brace the horns. The mountain goat keeps its
  // balance on a turn but the briars add weight to its brow.
  ibex:'briar_ibex',
  // Folded paper keeps the wolf light. Wax pads grip the floor,
  // while the bellows in its throat drive a stronger blast.
  vellum:'vellum_wolf',
  // The stone font fused to her hips resists stagger but slows each step.
  font:'mother_ossua',
  // Marsh reeds replace every bone. They flex under a blow, but the
  // lighter frame gives up some health and striking force.
  reeds:'mother_of_reeds',
  // Two sliding elbow supports steady the Father but resist quick turns.
  braced:'the_long_father',
  // Long arms and padded palms lend weight to a landing without a hard shell.
  ape:'hush_ape',
  // A loop of rope has little mass or armour and turns without a rigid torso.
  rope:'abbot_of_exact_words'
};
for (const [form,ids] of Object.entries(fieldForms)) {
  for (const id of ids.split(' ')) forms.set(id,form);
}

// Signed anatomy ratings. Weight helps absorb a blow but costs ground speed.
// Armour protects the body. Agility benefits movement and stamina. Impact
// reflects how much force this silhouette can bring to one committed attack.
const ratings = new Map();
function rate(names,mass,plating,agility,impact){
  for(const form of names.split(' ')) ratings.set(form,{form,mass,plating,agility,impact});
}
rate('golem mirrorGolem archiveGolem cityGolem',5,3,-1,6);
rate('tortoise snail nautilus',1,4,-2,-2);
rate('crab',1,2,0,1);
rate('beetle',-2,3,0,-3);
// Light wings, little armour and a resonating pair of air sacs.
rate('cicada',-3,0,3,1);
rate('centipede scorpion',-1,2,2,0);
rate('boar ram bison',3,1,2,5);
// Stone scutes stiffen the ram’s back. The auroch runs on iron roots
// that carry a heavier blow but resist every change in direction.
rate('cairnRam',3,2,1,5);
rate('ironroot',5,3,0,6);
// Amber shields the flanks without taking the spring out of the hind legs.
rate('glassLynx',0,1,4,2);
// Seven interlocked arms and a rigid shell make the Maw hard to stagger.
rate('cocoon',4,3,-2,3);
rate('stag courser spectralCourser',2,0,4,4);
rate('badger',1,1,1,1);
rate('hound wolf cat',0,0,4,2);
rate('fox otter marten',-1,0,4,-1);
// A low spine of blue bone protects the ferret without slowing its rush.
// The vixen carries most of her weight in a plated, stone-cracking jaw.
rate('ferret',-2,1,5,-2);
rate('stonejaw',0,1,3,2);
rate('rat hare',-3,0,5,-4);
rate('bird crow bat',-3,0,4,-2);
rate('heron crane',-1,0,3,1);
rate('wasp moth',-4,0,4,-3);
rate('spider mantis choirMantis',-2,1,3,0);
rate('leech lamprey worm',-2,0,-1,-1);
rate('snake adder eel pike',-2,0,3,2);
// Thin glass rings protect the seven shadows, but their weight slows the crawl.
rate('prism',-1,2,-1,1);
rate('toad lizard',0,1,2,0);
rate('crocodile',3,2,1,4);
rate('jellyfish wraith',-3,0,0,3);
rate('ray octopus',1,0,2,2);
rate('amphibian',-2,0,3,-1);
rate('crawler',0,2,1,0);
rate('colony',3,0,0,2);
rate('creeper',-2,0,3,-2);
rate('relic',0,2,-1,3);
rate('bell carapace',2,3,0,4);
rate('chain',1,1,2,1);
rate('bastion',6,4,-2,6);
rate('wheel',1,1,3,0);
rate('vessel',4,1,1,3);
rate('paired',4,2,-1,5);
rate('grub',3,3,-1,5);
rate('hexapod',3,0,2,3);
rate('bellwether',3,1,1,4);
rate('brassLizard',-2,3,2,-1);
rate('mole',1,0,1,3);
rate('camel',4,1,-1,5);
rate('hyena',1,0,3,3);
rate('ibex',2,1,2,4);
rate('vellum',-2,0,4,2);
rate('font',4,2,-2,3);
rate('reeds',-1,2,1,-1);
rate('braced',4,2,-1,3);
rate('ape',2,0,2,4);
rate('rope',-2,0,3,1);

export function actorId(actor){
  const key = typeof actor==='string' ? actor : actor?.id ?? actor?.key;
  if(typeof key !== 'string' || !key) throw TypeError('Expected an actor id or roster entry');
  return key.split('/').at(-1).replaceAll('-','_');
}

export function beastAnatomy(actor){
  const form=forms.get(actorId(actor)) ?? (actor?.familyId && actor.form);
  if(!form) return null;
  if(!ratings.has(form)) throw RangeError('Unrated beast form '+form);
  return {...ratings.get(form)};
}

// Named bosses retain their anatomy but use training instead of beast tiers.
export function hasBeastVariants(actor){
  // The Borrowed Saint takes the bones of each region, even while its
  // combat bonuses still come entirely from the boss training budget.
  const profile=legacyProfiles[actorId(actor)];
  return (!profile?.training||profile.regionalCoats===true) && !!beastAnatomy(actor);
}

// The first ten investments pay in full, the next twenty at half value,
// then twenty at a quarter. Beyond rank 50 each rank keeps paying on a power
// curve, between straight and logarithmic, so the climb to 9,999 still shows:
// every stat at 200 is worth 75 points, at 989 about 195, at 9,999 about 1,020.
function investment(rank){
  return Math.min(rank,10) + Math.min(20,Math.max(0,rank-10))*.5 + Math.min(20,Math.max(0,rank-30))*.25 + Math.max(0,rank-50)**.75;
}
// Movement keeps the old logarithmic squeeze so it stays inside the arena.
function stride(rank){
  return Math.min(rank,10) + Math.min(20,Math.max(0,rank-10))*.5 + Math.min(20,Math.max(0,rank-30))*.25 + 15*Math.log1p(Math.max(0,rank-50)/60);
}

// A shared, balanced build for challengers without their own preset.
// Do not treat a creature's region tier as purchased ranks.
const standardTraining=Object.freeze({vigor:2,endurance:2,strength:2,dexterity:2,resolve:1,focus:1});
export function challengerTraining(actor){
  const id=actorId(actor);
  if(legacyProfiles[id]?.training||beastAnatomy(actor))return null;
  return legacyProfiles[id]?.opponentTraining??standardTraining;
}

// Worn artifacts add ranks after the cap is checked: they are the one way past
// 9,999, and stop at artifactCap more.
export const artifactCap=9999;
export function battleStats(actor,{growth={},gear={},tier=1,controlled=false,custom=false,opponentPreset=false,descent=false,artifacts={}}={}){
  // A descent foe may be built past the player's cap, up to foeCap.
  const cap=descent&&!controlled?foeCap:maxRank;
  const id=actorId(actor);
  const anatomy=beastAnatomy(actor);
  if(!Number.isInteger(tier)||tier<1||tier>4) throw RangeError('Tier must be 1–4');
  // Opponent presets never enter a player's build.
  const preset=opponentPreset&&!controlled&&!custom&&challengerTraining(id);
  const training=preset||legacyProfiles[id]?.training;
  if(!anatomy&&!training)tier=1;
  const ranks={}, points={};
  let level=1;
  for(const key of attributes){
    // All trained humanoids still stop at the Warden's cap.
    const initial=id==='vesper_cant' ? ({vigor:9,strength:9,resolve:1}[key]??0) : 0;
    const start=custom ? 0 : initial+(training?.[key]??0)*(preset?tier-1:tier);
    const spent=growth[key]??0;
    if(!Number.isInteger(spent)||spent<0||spent+start>cap-baseRank) throw RangeError('Invalid investment in '+key);
    const worn=artifacts[key]??0;
    if(!Number.isInteger(worn)||worn<0||worn>artifactCap) throw RangeError('Invalid artifact ranks in '+key);
    const total=start+spent+worn;
    ranks[key]=baseRank+total;
    points[key]=investment(total);
    if(key==='dexterity')points.stride=stride(total);
    level+=total;
  }
  const {vigor,endurance,strength,dexterity,resolve,focus}=points;
  const {mass=0,plating=0,agility=0,impact=0}=anatomy??{};
  // Trained bosses already gain stats from their allocated ranks.
  const rank=anatomy&&!training?tier-1:0;
  const bonus=key=>{
    const value=gear[key]??0;
    if(!Number.isFinite(value)) throw TypeError('Invalid gear bonus '+key);
    return value;
  };
  const weight=Math.max(0,bonus('weight'));
  const loadLimit=Math.round(40+endurance*2+strength);
  const mobility=weight>loadLimit ? Math.max(.6,loadLimit/weight) : 1;
  // Pursuit cadence belongs to the encounter. The stat curve is shared.
  const pace=(controlled||id==='bell_warden')?3.45:id==='vesper_cant'?1.45:1.75;
  const positive=n=>Math.max(1,Math.round(n));
  return {
    level,attributes:ranks,anatomy,tier,loadLimit,weight,
    physicalResist:Math.max(0,Math.min(.8,bonus("physicalResist"))),
    magicResist:Math.max(0,Math.min(.8,bonus("magicResist"))),
    ...(anatomy?.form==='braced'?{turnRate:Math.PI}:{}),
    hp:positive((100+4*vigor+2*resolve+5*(mass+plating))*(1+.12*rank)+bonus('hp')),
    damage:positive((23+strength+.5*dexterity+.5*focus+impact)*(1+.08*rank)+bonus('damage')),
    speed:Number(Math.max(.5,(pace+.03*points.stride+.1*(agility-mass)+bonus('speed'))*mobility).toFixed(2)),
    stamina:positive(100+4*endurance+2*focus+3*agility+bonus('stamina')),
    poise:positive(20+resolve+mass+plating+rank*2+bonus('poise')),
  };
}
