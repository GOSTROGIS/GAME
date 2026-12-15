import {encounter} from '../../site/fight/encounter.mjs';
import {legacyProfiles,ranksPerTier} from '../../site/fight/legacy-opponents.mjs';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {execFileSync} from 'node:child_process';
import roster from '../../packages/content/src/march-roster.json' with {type:'json'};
import order from '../../packages/content/src/saint-procession.json' with {type:'json'};
import frontier from '../../packages/content/src/frontier-bestiary.json' with {type:'json'};
import catalog from '../../site/model-catalog/catalog.json' with {type:'json'};
import {EXPANSION_CHARACTERS} from '../../packages/content/src/narrative.data.js';
import {INFIRMARY_CAST} from '../../packages/content/src/last-infirmary.data.js';
import {BESTIARY} from '../../packages/content/src/bestiary.data.js';
import {attributes, baseRank, maxRank, battleStats, hasBeastVariants} from '../../site/fight/stats.mjs';
import {disciplines} from '../../site/fight/disciplines.mjs';
import {progression, allocate, cost} from '../../site/fight/growth.mjs';

function checkOpponentPresets(ids){
  const builds=new Set();
  for(const id of ids){
    const {opponentTraining}=legacyProfiles[id];
    assert.deepEqual(disciplines(id),['melee','ranged','magic']);
    assert.equal(battleStats(id).anatomy,null);
    assert(!hasBeastVariants(id));
    const points=attributes.map(a=>opponentTraining[a]??0);
    assert.equal(points.reduce((sum,n)=>sum+n,0),ranksPerTier);
    builds.add(points.join(','));
    for(let tier=1;tier<=4;tier++){
      const growth=Object.fromEntries(attributes.map((a,i)=>[a,points[i]*(tier-1)]));
      assert.deepEqual(battleStats(id,{tier,opponentPreset:true}),{...battleStats('alma_tern',{growth}),tier});
      assert.deepEqual(battleStats(id,{tier,growth,controlled:true,opponentPreset:true}),
        battleStats('alma_tern',{growth,controlled:true}));
    }
  }
  assert.equal(builds.size,ids.length);
}

test('Rivet Hospice and Black Signal leaders use distinct training without changing player growth',()=>{
  const leaders={dravik_soot:'brass_ward',nyx_vey:'black_signal'};
  for(const [id,house] of Object.entries(leaders)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(leaders));
});

test('Infirmary recruits spend the same ten ranks per challenge tier and share player growth',()=>{
  const recruits=INFIRMARY_CAST.filter(actor=>actor.factionId!=='order_of_the_last_bed');
  assert.equal(recruits.length,10);
  for(const {id,name} of recruits){
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].name,name);
  }
  checkOpponentPresets(recruits.map(actor=>actor.id));
});

test('the five letter-cart leaders keep their house assignments and separate training',()=>{
  const leaders={mirla_seton:'ash_porters',stellan_kay:'glass_witnesses',
    luthra_sift:'cinder_vigil',ursella_finch:'pale_assize'};
  for(const [id,house] of Object.entries(leaders)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  assert.equal(legacyProfiles.sera_dusk.group,'cast');
  checkOpponentPresets(['sera_dusk',...Object.keys(leaders)]);
});

test('the leaders at the well plan distinct builds at equal training cost',()=>{
  const leaders={"garth_mora": "brine_caravan", "vesta_sill": "white_wells", "calder_vestry": "bitter_guard", "istel_hake": "chain_divers"};
  for(const [id,house] of Object.entries(leaders)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(leaders));
});

test('the leaders at the floodgate plan distinct builds at equal training cost',()=>{
  const leaders={"dorcas_wrenlow": "fen_post", "anka_mire": "lock_brethren", "belda_strake": "penny_mourners", "lida_parry": "noon_exiles"};
  for(const [id,house] of Object.entries(leaders)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(leaders));
});

test('the four witnesses to the shared hand plan distinct builds at equal training cost',()=>{
  const witnesses={"avice_quoin": "brass_ward", "hesk_runnel": "brass_ward", "vexen_orris": "black_signal", "sethra_flux": "black_signal"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the six trades across the mirror train distinct builds at equal cost',()=>{
  const witnesses={"linny_ternock": "brass_ward", "bardel_pith": "brass_ward", "marrit_anvil": "brass_ward", "cyr_malvek": "black_signal", "vira_axil": "black_signal", "iven_coil": "black_signal"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in six ways to find the shore train distinct builds at equal cost',()=>{
  const witnesses={"arthur_pennel": "drowned_pilots", "minda_lap": "rime_watch", "berm_collet": "white_wells", "willow_quay": "tide_mothers", "polly_ven": "brine_caravan", "elsa_mink": "glass_witnesses"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the letter and the locked door train distinct builds at equal cost',()=>{
  const witnesses={"matty_wickes": "fen_post", "orlo_fenwick": "penny_mourners", "bolette_venn": "bitter_guard", "pello_march": "ash_porters", "len_hodges": "lock_brethren", "bel_crowfoot": "pale_assize"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the last place at the table train distinct builds at equal cost',()=>{
  const witnesses={"burnie_vell": "chain_divers", "amon_pleat": "cinder_vigil", "altan_beech": "noon_exiles", "jonquil_berrin": "root_choir", "selda_ditch": "mile_widows", "gwen_skerry": "drowned_pilots"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the song across the shoals train distinct builds at equal cost',()=>{
  const witnesses={"petrel_wick": "rime_watch", "ronnet_try": "white_wells", "osse_bellam": "tide_mothers", "yule_appen": "brine_caravan", "pavel_keat": "glass_witnesses", "petra_doff": "fen_post"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in six places at the bench train distinct builds at equal cost',()=>{
  const witnesses={"sidra_weft": "penny_mourners", "neris_cade": "bitter_guard", "lysa_odd": "ash_porters", "kiva_meade": "lock_brethren", "linnet_gowe": "pale_assize", "damra_kite": "chain_divers"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the ninth stroke train distinct builds at equal cost',()=>{
  const witnesses={"tove_brail": "brass_ward", "iskar_fettle": "brass_ward", "una_tillot": "brass_ward", "sable_trine": "black_signal", "orxa_null": "black_signal", "brenz_gloam": "black_signal"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in eleven clean pillowcases train distinct builds at equal cost',()=>{
  const witnesses={"maisy_kepp": "order_of_the_last_bed", "fenn_docket": "order_of_the_last_bed", "avice_carrow": "order_of_the_last_bed", "sut_the_underclerk": "ninth_hour", "hobbis_wax": "ninth_hour", "old_varkel": "ninth_hour"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the last bowl train distinct builds at equal cost',()=>{
  const witnesses={"tavia_rindle": "pelt_court", "dorn_crofter": "pelt_court", "sylva_churn": "pelt_court", "eckel_tyne": "pelt_court", "polly_chimewell": "pelt_court", "venna_sallow": "pelt_court"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in under the waterline train distinct builds at equal cost',()=>{
  const witnesses={"prent_lowes": "root_choir", "mort_tagley": "mile_widows", "roderick_guile": "drowned_pilots", "nel_hartwood": "rime_watch", "alwynn_rusk": "white_wells", "renna_vale": "tide_mothers"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the seventh horizon train distinct builds at equal cost',()=>{
  const witnesses={"saela_ryne": "brine_caravan", "idra_keat": "glass_witnesses", "wendell_vick": "fen_post", "iva_suttle": "penny_mourners", "olo_bestwick": "bitter_guard", "orvis_cole": "ash_porters"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in a door in the sky train distinct builds at equal cost',()=>{
  const witnesses={"zella_krait": "black_signal", "drex_vanta": "black_signal", "loxley_nix": "black_signal", "clem_arbour": "brass_ward", "rozel_hook": "brass_ward", "gann_orlop": "brass_ward"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in a place to sleep train distinct builds at equal cost',()=>{
  const witnesses={"mott_sumner": "noon_exiles", "orin_wakefield": "lock_brethren", "merrin_dale": "pale_assize", "gill_yander": "chain_divers", "dissy_elder": "cinder_vigil", "kessa_dulm": "root_choir"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in names read aloud train distinct builds at equal cost',()=>{
  const witnesses={"missus_dread": "ninth_hour", "pith_adder": "ninth_hour", "garn_of_the_quench": "ninth_hour", "hewin_cot": "order_of_the_last_bed", "talla_skep": "order_of_the_last_bed", "brig_malvern": "order_of_the_last_bed"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the absent husband train distinct builds at equal cost',()=>{
  const witnesses={"hira_talc": "pelt_court", "orren_rooke": "pelt_court", "bera_driftwick": "pelt_court", "pippa_valeglass": "pelt_court", "gannet_olvey": "pelt_court", "jannic_bore": "pelt_court"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the measure of a day train distinct builds at equal cost',()=>{
  const witnesses={"marda_fennel": "ember_ledger", "jora_linnet": "bell_wardens", "hilde_briar": "reed_sisters", "theron_clout": "cinder_compact", "rinna_cowl": "exact_word", "tallis_grebe": "unwritten_roads"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in forty suppers train distinct builds at equal cost',()=>{
  const witnesses={"vesta_shore": "grave_tithe", "aurelian_ness": "lucent_synod", "vassu_pearl": "charnel_night", "elske_fray": "the_afterward", "davy_ettle": "root_choir", "horace_gild": "mile_widows"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the waterline train distinct builds at equal cost',()=>{
  const witnesses={"ida_swanne": "drowned_pilots", "sivert_coil": "rime_watch", "kilda_merren": "white_wells", "tammie_bolt": "tide_mothers", "innis_dove": "brine_caravan", "ulan_wroth": "glass_witnesses"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the keeping of small accounts train distinct builds at equal cost',()=>{
  const witnesses={"cissy_creel": "fen_post", "ewan_prell": "penny_mourners", "wilma_gale": "bitter_guard", "githa_sway": "ash_porters", "tella_pave": "lock_brethren", "taro_glen": "pale_assize"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the violet line train distinct builds at equal cost',()=>{
  const witnesses={"asta_splice": "black_signal", "yevra_glass": "black_signal", "odinel_vossik": "black_signal", "adra_pinch": "brass_ward", "yorn_brisk": "brass_ward", "pella_lusk": "brass_ward"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the road back train distinct builds at equal cost',()=>{
  const witnesses={"numa_stile": "chain_divers", "tolla_rusk": "cinder_vigil", "janna_gooden": "noon_exiles", "lewin_spall": "ember_ledger", "merrick_gull": "bell_wardens", "osa_kemp": "reed_sisters"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the garden beyond the seal train distinct builds at equal cost',()=>{
  const witnesses={"alma_grieve": "cinder_compact", "mateo_spelt": "exact_word", "rowan_glass": "unwritten_roads", "ansel_pry": "grave_tithe", "lysanne_chip": "lucent_synod", "harra_twelve": "charnel_night"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in one shoe from every pair train distinct builds at equal cost',()=>{
  const witnesses={"verret_the_slim": "ninth_hour", "malda_knock": "ninth_hour", "cantor_spite": "ninth_hour", "lys_buckle": "order_of_the_last_bed", "cale_pinner": "order_of_the_last_bed", "enid_cosh": "order_of_the_last_bed"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the third hand train distinct builds at equal cost',()=>{
  const witnesses={"nim_tremain": "pelt_court", "ruth_sandlace": "pelt_court", "cormac_muirfin": "pelt_court", "dessa_cawl": "pelt_court", "balin_fluke": "pelt_court", "elsin_cresset": "pelt_court"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the number in the spoon train distinct builds at equal cost',()=>{
  const witnesses={"burt_flet": "the_afterward", "hester_morrel": "root_choir", "emmie_hobnail": "mile_widows", "trema_vail": "drowned_pilots", "jackel_vint": "rime_watch", "junie_hasp": "white_wells"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the ninth wagon train distinct builds at equal cost',()=>{
  const witnesses={"skalt_bolt": "tide_mothers", "coryn_flint": "brine_caravan", "gailen_fitz": "glass_witnesses", "ross_farthing": "fen_post", "marn_bodkin": "penny_mourners", "ilva_garth": "bitter_guard"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in breakfast at low tide train distinct builds at equal cost',()=>{
  const witnesses={"ferris_noon": "ash_porters", "derrick_bale": "lock_brethren", "odo_thresher": "pale_assize", "tris_cleary": "chain_divers", "keir_tingle": "cinder_vigil", "bree_aspen": "noon_exiles"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in beds for the road train distinct builds at equal cost',()=>{
  const witnesses={"aster_coldbed": "mile_widows", "brammel_bow": "cinder_vigil", "corin_wyre": "noon_exiles", "porla_jenk": "root_choir", "yvette_knot": "mile_widows", "paul_dornay": "drowned_pilots"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('six fighters in the missing rungs train distinct builds at equal cost',()=>{
  const witnesses={"unna_rend": "rime_watch", "merek_tin": "white_wells", "elspie_mull": "tide_mothers", "dovet_clove": "brine_caravan", "suvi_brant": "glass_witnesses", "bran_lowrush": "fen_post"};
  for(const [id,house] of Object.entries(witnesses)){
    const {group,catalog,register}=legacyProfiles[id];
    assert.equal(group,'register');
    assert.equal(catalog,'register');
    assert.equal(register,house);
    assert(!hasBeastVariants('register/'+id));
  }
  checkOpponentPresets(Object.keys(witnesses));
});

test('the five petitioners keep the same growth rules across their different callings',()=>{
  const ids=['della_quorum_unseated_cost','subcanon_liora_seventh_apology','tesse_amble_shadow_midwife',
    'arden_pike_orchard_sexton','cail_orren_executor_face_without_body'];
  for(const id of ids){
    assert.equal(legacyProfiles[id].name,EXPANSION_CHARACTERS.find(person=>person.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
  }
  checkOpponentPresets(ids);
});

test('the two clerks, the steward and the warden keep their canonical roles and growth',()=>{
  const people=[...INFIRMARY_CAST,...EXPANSION_CHARACTERS];
  const ids=['kell_argo_steward_shared_exhale','tava_orr_weight_clerk','tesk_marrow_ebb_counter','orrin_wake'];
  for(const id of ids){
    assert.equal(legacyProfiles[id].name,people.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
  }
  checkOpponentPresets(ids);
});

test('The seventh sheet keeps the Saints’ names and individual builds',()=>{
  const people=order.saints;
  const ids=['ada_quill','elian_toll','mother_tallow','cera_loom','tomas_vane'];
  for(const id of ids){
    assert.equal(legacyProfiles[id].name,people.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,'Hollow Abbey');
  }
  checkOpponentPresets(ids);
});

test('The spare handspan keeps the Saints’ names and individual builds',()=>{
  const people=order.saints;
  const ids=['iria_lens','dane_crook','edda_key','aurel_seam'];
  for(const id of ids){
    assert.equal(legacyProfiles[id].name,people.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,'Hollow Abbey');
  }
  checkOpponentPresets(ids);
});

test('The village at noon keeps the Saints’ names and individual builds',()=>{
  const people=[...order.saints,...INFIRMARY_CAST];
  const ids=['pella_salt','cyr_dial','linn_spoke','orel_thorn','ansa_fan','sister_sile'];
  for(const id of ids){
    assert.equal(legacyProfiles[id].name,people.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,'Hollow Abbey');
  }
  checkOpponentPresets(ids);
});

test('all twenty Order beasts can challenge their own keepers and face them in return',()=>{
  assert.equal(new Set(order.beasts.map(beast=>beast.id)).size,20);
  for(const {id,keeper,name,form} of order.beasts){
    const master=keeper==='vesper_cant'?'vesper-cant':keeper;
    assert.equal(legacyProfiles[id].name,name);
    assert.equal(battleStats(id).anatomy.form,form);
    assert(hasBeastVariants('bestiary/'+id));
    for(const [playerId,enemy] of [[id,master],[master,id]]){
      const duel=encounter(enemy,{playerId});
      assert.equal(duel.playerId,playerId);
      assert.equal(duel.opponent,enemy);
      assert.equal((playerId===id?duel.player:duel.enemy).stats.name,name);
      assert.deepEqual(Object.keys(duel.player.skills),disciplines(playerId));
    }
  }
});

test('all twenty Saint keepers can be challenged and played with three independent skill ranks',()=>{
  const keepers=[...order.saints,...INFIRMARY_CAST.filter(actor=>actor.factionId==='order_of_the_last_bed')];
  const ids=new Set(keepers.map(actor=>actor.id));
  assert.equal(ids.size,20);
  assert.deepEqual(ids,new Set(order.beasts.map(beast=>beast.keeper)));
  for(const {id,name} of keepers){
    const fighter=id==='vesper_cant'?'vesper-cant':id;
    const skills={melee:999,ranged:237,magic:61};
    const duel=encounter(fighter,{playerId:fighter,skills});
    assert.equal(duel.playerId,fighter);
    assert.equal(duel.opponent,fighter);
    assert.equal(duel.player.stats.name,name);
    assert.equal(duel.enemy.stats.name,name);
    assert.deepEqual(duel.player.skills,skills);
    assert.equal(duel.player.stats.hp,duel.enemy.stats.hp);
  }
});

test('the winter levy keeps human skills and gear across regular, specialist and boss encounters',()=>{
  const people=BESTIARY;
  const ids=['pyre_bailiff','wax_seal_archer','bannerless_scout','sealed_sapper','captain_ninth_blank','marshal_vesk_unreported'];
  for(const id of ids){
    assert.equal(legacyProfiles[id].name,people.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].group,people.find(a=>a.id===id).rank==='boss'?'bosses':'bestiary');
    assert.deepEqual(disciplines(id),['melee','ranged','magic']);
    assert(!hasBeastVariants('bestiary/'+id));
  }
  const marshal=ids.pop();
  assert.equal(legacyProfiles[marshal].catalog,'bestiary');
  assert.equal(battleStats(marshal,{tier:4}).level,41);
  assert.deepEqual(battleStats(marshal,{controlled:true,custom:true}),battleStats('bell-warden',{controlled:true,custom:true}));
  checkOpponentPresets(ids);
});

test('the reed coven and the foundry have five humanoids and a suspended relic',()=>{
  const ids=['reed_witch','pale_salt_diviner','chain_stoker','furnace_shield_guard','slag_foreman'];
  checkOpponentPresets(ids);
  const relic='bog_charm_tender';
  for(const id of [...ids,relic]){
    assert.equal(legacyProfiles[id].name,BESTIARY.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].group,'bestiary');
    assert.equal(hasBeastVariants('bestiary/'+id),id===relic);
  }
  assert.deepEqual(disciplines(relic),['melee','magic']);
  assert.equal(battleStats(relic).anatomy.form,'relic');
});

test('the Hush Order can wear armour while the choir and ossuary cast in their own bodies',()=>{
  const monks=['hush_monk','exact_word_adept','inkless_lector'];
  checkOpponentPresets(monks);
  for(const id of monks)assert.equal(hasBeastVariants('bestiary/'+id),false);
  for(const id of ['choirmaster_without_lungs','crypt_assembler','the_borrowed_saint']){
    assert.equal(legacyProfiles[id].group,id==='the_borrowed_saint'?'bosses':'bestiary');
    assert.equal(legacyProfiles[id].name,BESTIARY.find(a=>a.id===id).name);
    assert.equal(hasBeastVariants('bestiary/'+id),true);
    assert.deepEqual(disciplines(id),['melee','magic']);
    assert.equal(battleStats(id).anatomy.form,id==='choirmaster_without_lungs'?'wraith':'colony');
  }
});

test('the salt road has five gear sets and a glass-bearing golem',()=>{
  const pilgrims=['salt_veil_strider','sealed_mirror_bearer','brine_oracle','caravan_of_one','eastward_witness'];
  checkOpponentPresets(pilgrims);
  const saint='saint_of_closed_mirrors';
  for(const id of [...pilgrims,saint]){
    assert.equal(legacyProfiles[id].name,BESTIARY.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].region,'Salt Waste Frontier');
    assert.equal(hasBeastVariants('bestiary/'+id),id===saint);
  }
  assert.equal(legacyProfiles[saint].group,'bosses');
  assert.equal(battleStats(saint,{tier:4}).level,41);
  assert.deepEqual(disciplines(saint),['melee','magic']);
  assert.equal(battleStats(saint).anatomy.form,'mirrorGolem');
  assert.deepEqual(disciplines('antlered_cairn'),['melee']);
});

test('Karra and the coastal patrol outfit independently of the Netling and Reeve',()=>{
  const crew=['latitude_abductor','lantern_gilled_raider','undertow_harpooner','reefwife_karra'];
  checkOpponentPresets(crew);
  const net='moonless_netling',reef='coral_reeve';
  for(const id of [...crew,net,reef]){
    assert.equal(legacyProfiles[id].name,BESTIARY.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].region,id==='latitude_abductor'?'Salt Waste Frontier':'Veil Coast Frontier');
    assert.equal(hasBeastVariants('bestiary/'+id),!crew.includes(id));
  }
  assert.equal(battleStats(net).anatomy.form,'amphibian');
  assert.deepEqual(disciplines(net),['melee']);
  assert.equal(battleStats(reef).anatomy.form,'relic');
  assert.deepEqual(disciplines(reef),['melee','magic']);
});

test('the borrowed morning has five humanoid builds and a flying urn',()=>{
  const guests=['redaction_warden','receipt_soldier','fog_loaner','dust_novice','comma_blade'];
  checkOpponentPresets(guests);
  for(const id of [...guests,'urn_moth']){
    assert.equal(legacyProfiles[id].name,BESTIARY.find(a=>a.id===id).name);
    assert.equal(hasBeastVariants('bestiary/'+id),id==='urn_moth');
  }
  assert.equal(battleStats('urn_moth').anatomy.form,'moth');
  assert.deepEqual(disciplines('urn_moth'),['melee','magic']);
});

test('the road party fits four wardrobes and the spectral courser rings a sigil',()=>{
  const ward=['night_physician','wax_driver','route_surgeon','voice_assessor'];
  checkOpponentPresets(ward);
  const horse='last_outrider',vault='nave_resonator';
  for(const id of [...ward,horse,vault]){
    assert.equal(legacyProfiles[id].name,BESTIARY.find(a=>a.id===id).name);
    assert.equal(hasBeastVariants('bestiary/'+id),!ward.includes(id));
  }
  assert.equal(battleStats(horse).anatomy.form,'spectralCourser');
  assert.equal(battleStats(vault).anatomy.form,'relic');
  for(const id of [horse,vault])assert.deepEqual(disciplines(id),['melee','magic']);
  assert.deepEqual(disciplines('falsewater_camel'),['melee']);
});

test('the warehouse unlocks three gear sets, a reaching hand, a reflection and a golem',()=>{
  const staff=['tally_corpse','plumb_line_butcher','pallid_sexton'];
  checkOpponentPresets(staff);
  const seed='root_fingerling',shade='gutter_double',store='warehouse_one_body';
  for(const id of [...staff,seed,shade,store]){
    assert.equal(legacyProfiles[id].name,BESTIARY.find(a=>a.id===id).name);
    assert.equal(hasBeastVariants('bestiary/'+id),!staff.includes(id));
  }
  assert.equal(battleStats(seed).anatomy.form,'creeper');
  assert.equal(battleStats(shade).anatomy.form,'wraith');
  assert.equal(battleStats(store).anatomy.form,'archiveGolem');
  assert.equal(legacyProfiles[store].group,'bosses');
  assert.equal(battleStats(store,{tier:4}).level,41);
  assert.deepEqual(disciplines(seed),['melee','ranged']);
  for(const id of [shade,store])assert.deepEqual(disciplines(id),['melee','magic']);
});

test('the sluice carries four wraiths to a walking city and a single signaler',()=>{
  checkOpponentPresets(['signal_mate']);
  const shades=['upstream_widow','culvert_bishop','keeper_beneath_grate','direction_eater'];
  const city='destination_without_land';
  for(const id of [...shades,city,'signal_mate']){
    assert.equal(legacyProfiles[id].name,BESTIARY.find(a=>a.id===id).name);
    assert.equal(hasBeastVariants('bestiary/'+id),id!=='signal_mate');
  }
  for(const id of shades)assert.equal(battleStats(id).anatomy.form,'wraith');
  assert.equal(battleStats(city).anatomy.form,'cityGolem');
  assert.equal(legacyProfiles[city].group,'bosses');
  assert.equal(battleStats(city,{tier:4}).level,41);
  for(const id of [...shades,city])assert.deepEqual(disciplines(id),['melee','magic']);
});

test('the fleet carries a ranged boss, a walking captain and three coastal beasts',()=>{
  checkOpponentPresets(['quarantine_bosun']);
  const shore=frontier.flatMap(f=>f.forms);
  const marine=['captain_under_keel','fleet_one_shadow','gantry_elk','silhouette_press','shuttleback'];
  for(const id of [...marine,'quarantine_bosun']){
    const source=BESTIARY.find(a=>a.id===id)??shore.find(a=>a.id===id);
    assert.equal(legacyProfiles[id].name,source.name);
    assert.equal(hasBeastVariants('bestiary/'+id),id!=='quarantine_bosun');
  }
  assert.deepEqual(marine.map(id=>battleStats(id).anatomy.form),['wraith','vessel','stag','octopus','lizard']);
  assert.equal(legacyProfiles.fleet_one_shadow.group,'bosses');
  assert.equal(battleStats('fleet_one_shadow',{tier:4}).level,41);
  for(const id of marine){
    const casts=id==='captain_under_keel'||id==='gantry_elk';
    assert.deepEqual(disciplines(id),['melee',casts?'magic':'ranged']);
  }
});

test('the six inland couriers retain their field anatomy, native habitat and disciplines',()=>{
  const caravan=['sleet_tusker','yardling','pikeflower','satchel_jack','knotjaw','recess_hound'];
  for(const id of caravan){
    const family=frontier.find(f=>f.forms.some(a=>a.id===id));
    assert.equal(legacyProfiles[id].name,family.forms.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].region,family.region);
    assert(hasBeastVariants('bestiary/'+id));
    assert.deepEqual(disciplines(id),id==='knotjaw'?['melee','magic']:['melee']);
  }
  assert.deepEqual(caravan.map(id=>battleStats(id).anatomy.form),['boar','beetle','golem','hare','eel','hound']);
});

test('the roof birds can shoot while the oak choir can sing',()=>{
  const forms=['tallow_kid','rain_gable','ridgecock','cantor_in_oak','snuffcap','reliquary_beetle'];
  for(const id of forms){
    const family=frontier.find(f=>f.forms.some(a=>a.id===id));
    const entry=family?.forms.find(a=>a.id===id)??order.beasts.find(a=>a.id===id);
    assert.equal(legacyProfiles[id].name,entry.name);
    assert.equal(legacyProfiles[id].region,family?.region??legacyProfiles[entry.keeper].region);
    assert(hasBeastVariants('bestiary/'+id));
    assert.deepEqual(disciplines(id),id==='cantor_in_oak'?['melee','magic']:
      ['rain_gable','ridgecock'].includes(id)?['melee','ranged']:['melee']);
  }
  assert.deepEqual(forms.map(id=>battleStats(id).anatomy.form),['ram','bird','bird','choirMantis','badger','beetle']);
  assert.deepEqual(disciplines('pollen_skater'),['melee']);
});

test('all 344 original P0 and P1 sculpts have reviewed replacements in the Yard',()=>{
  // Reuse the audit so bundled actors, archive pins and the original
  // review hashes are checked by the same rules as the studio ledger.
  const csv=execFileSync(process.execPath,['tools/assets/audit-yard.mjs','--csv'],{
    cwd:new URL('../../',import.meta.url),encoding:'utf8',maxBuffer:4*1024*1024,
  });
  const [header,...lines]=csv.trimEnd().split('\n').map(line=>line.split(','));
  const field=name=>{
    const index=header.indexOf(name);
    assert.notEqual(index,-1,name);
    return index;
  };
  const grade=field('Original grade'),status=field('Sculpt review'),yard=field('Yard');
  const modeled=lines.filter(row=>row[field('Catalog model')]==='Yes');
  assert.equal(modeled.length,Object.keys(catalog.actors).length);
  assert(modeled.length>=714);
  for(const row of modeled){
    assert.equal(row[yard],'Yes',row[0]);
    assert.notEqual(row[status],'Open',row[0]);
  }
  const critical=lines.filter(row=>row[grade]==='P0');
  assert.equal(critical.length,170);
  const castRows=lines.filter(row=>row[0].startsWith('cast/'));
  assert.equal(castRows.length,262);
  for(const row of castRows){
    assert.equal(row[yard],'Yes',row[0]);
    assert.notEqual(row[status],'Open',row[0]);
  }
  const cast=castRows.filter(row=>row[grade]==='P1');
  assert.equal(cast.length,68);
  const priority=lines.filter(row=>row[grade]==='P1');
  assert.equal(priority.length,174);
  for(const row of [...critical,...priority]){
    assert.equal(row[status],'Reviewed replacement',row[0]);
    assert.equal(row[yard],'Yes',row[0]);
  }
});

test('the eight recovered Order beasts and their keepers can face each other from either side',()=>{
  const ids=['vigil_stag','votive_hound','reliquary_beetle','processional_ram',
    'testament_crane','wick_fox','suture_scorpion','shrine_bison'];
  assert.deepEqual(disciplines('bestiary/wick_fox'),['melee','magic']);
  assert.deepEqual(disciplines('graft_fox'),['melee']);
  for(const id of ids){
    const {name,keeper,form}=order.beasts.find(a=>a.id===id);
    assert.equal(legacyProfiles[id].name,name);
    assert.equal(legacyProfiles[id].region,legacyProfiles[keeper].region);
    assert.equal(battleStats(id).anatomy.form,form);
    assert(hasBeastVariants('bestiary/'+id));
    for(const [playerId,enemy] of [[id,keeper],[keeper,id]]){
      const duel=encounter(enemy,{playerId});
      assert.equal(duel.playerId,playerId);
      assert.equal(duel.opponent,enemy);
      assert.equal(duel.player.stats.name,legacyProfiles[playerId].name);
      assert.equal(duel.enemy.stats.name,legacyProfiles[enemy].name);
    }
  }
});

test('the six League witnesses keep the same growth rules across their different callings',()=>{
  const ids=['sister_calve_unlit_hospice', 'tor_vannic_defector_of_dawn', 'nima_sorn_keeper_of_one_shadow', 'oren_lusk_last_calendarer', 'mira_drel_bearer_of_margin_four', 'fenn_vargo_counter_of_teeth'];
  for(const id of ids){
    assert.equal(legacyProfiles[id].name,EXPANSION_CHARACTERS.find(person=>person.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,'Hearthmere');
  }
  checkOpponentPresets(ids);
});

test('the six petitioners at the well keep the same growth rules across their different callings',()=>{
  const ids=['pella_vein_keeper_of_last_failure', 'solenne_marrow_child_of_both_skies', 'roa_nullstreet_seventh_tenant', 'bek_tallow_patient_zero_of_policy', 'pell_nacreyear_road_witness', 'gannet_triune_veto_clerk'];
  for(const id of ids){
    assert.equal(legacyProfiles[id].name,EXPANSION_CHARACTERS.find(person=>person.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,'Hearthmere');
  }
  checkOpponentPresets(ids);
});

test('the six witnesses of the missing half hour keep the same growth rules across their different callings',()=>{
  const ids=['roen_fitch_dusk_gardener', 'tima_vale_twice_born', 'parn_exit_law', 'meret_spall_night_engineer', 'bessa_vein_weather_bailiff', 'nell_orrery_minute_widow'];
  const regions=['Hollow Abbey', 'Graven March', 'Graven March', 'Hearthmere', 'Hearthmere', 'Hearthmere'];
  for(const [i,id] of ids.entries()){
    assert.equal(legacyProfiles[id].name,EXPANSION_CHARACTERS.find(person=>person.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,regions[i]);
  }
  checkOpponentPresets(ids);
});

test('the six witnesses of the river crossing keep the same growth rules across their different callings',()=>{
  const ids=['vekh_tallowmouth_appetite_assessor', 'cera_invi_probate_advocate', 'iro_pennant_without_wind', 'dara_kest_heat_mourner', 'moth_winn_surname_ferryman', 'mayor_sile_rusk_chimney_elected'];
  const regions=['Graven March', 'Hearthmere', 'Hearthmere', 'Graven March', 'Dunmire', 'Cinderward'];
  for(const [i,id] of ids.entries()){
    assert.equal(legacyProfiles[id].name,EXPANSION_CHARACTERS.find(person=>person.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,regions[i]);
  }
  checkOpponentPresets(ids);
});

test('the six witnesses of the second knock keep the same growth rules across their different callings',()=>{
  const ids=['ader_coil_deaf_bellwright', 'elian_brine_mirror_husband', 'latch_vey_counterfactual_lamplighter', 'leto_fain_custodian_unclaimed_symptoms', 'drom_hesh_boundary_host', 'sorel_vane_pilot_dry_anchors'];
  const regions=['Hollow Abbey', 'Mirror-Salt Waste', 'Hearthmere', 'Hearthmere', 'Hearthmere', 'Anchor Field'];
  for(const [i,id] of ids.entries()){
    assert.equal(legacyProfiles[id].name,EXPANSION_CHARACTERS.find(person=>person.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,regions[i]);
  }
  checkOpponentPresets(ids);
});

test('the six witnesses of the return keep the same growth rules across their different callings',()=>{
  const ids=['mera_wold_keeper_borrowed_sight', 'pera_knell_architect_word_before', 'nerin_quay_diver_missing_toll', 'vela_shale_surveyor_owns_no_ground', 'vara_oss_stiller_last_returns', 'senn_avir_residue_orderly'];
  const regions=['Warden Reed', 'Hollow Abbey', 'Gloamharbor', 'The Graven Road', 'Salt Watch', 'Hollow Abbey'];
  for(const [i,id] of ids.entries()){
    assert.equal(legacyProfiles[id].name,EXPANSION_CHARACTERS.find(person=>person.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,regions[i]);
  }
  checkOpponentPresets(ids);
});

test('the five witnesses of the dry berth keep the same growth rules across their different callings',()=>{
  const ids=['orra_dell_night_invitations', 'pel_reed_safe_cell_keeper', 'iress_pike_thaw_witness', 'mora_quay_dry_berth_steward', 'brin_oss_return_water_carrier'];
  const regions=['Hearthmere', 'Warden Reed', 'Cairnmarket', 'Gloamharbor', 'Salt Watch'];
  for(const [i,id] of ids.entries()){
    assert.equal(legacyProfiles[id].name,EXPANSION_CHARACTERS.find(person=>person.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,regions[i]);
  }
  checkOpponentPresets(ids);
});

test('the five travelers at the farther bank keep the same growth rules across their different callings',()=>{
  const ids=['rin_waymark', 'elo_veer', 'ilse_crow', 'garran_low', 'orris_pale'];
  const regions=['Dunmire', 'Hollow Abbey', 'Hearthmere', 'Graven March', 'Cinderward'];
  for(const [i,id] of ids.entries()){
    assert.equal(legacyProfiles[id].name,id.split('_').map(part=>part[0].toUpperCase()+part.slice(1)).join(' '));
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,regions[i]);
  }
  checkOpponentPresets(ids);
});

test('the ledger and hound retain their own anatomy beside four equipped parish fighters',()=>{
  const people=['cinder_mourner','tagless_stalker','mirebound','vestry_drifter'];
  checkOpponentPresets(people);
  for(const [id,form] of [['ledger_crawler','crawler'],['cairn_hound','hound']]){
    assert.equal(battleStats(id).anatomy.form,form);
    assert(hasBeastVariants('bestiary/'+id));
    assert.deepEqual(disciplines(id),['melee']);
  }
  for(const id of [...people,'ledger_crawler','cairn_hound']){
    assert.equal(legacyProfiles[id].group,'bestiary');
  }
});

test('the two bosses carry their ranks across the parish and Glasswood road',()=>{
  checkOpponentPresets(['sexton_below','quenchless_smith']);
  for(const id of ['parish_that_walks','kiln_knight_rusk']){
    assert.equal(legacyProfiles[id].group,'bosses');
    assert.equal(legacyProfiles[id].catalog,'bestiary');
    assert.equal(Object.values(legacyProfiles[id].training).reduce((sum,n)=>sum+n,0),ranksPerTier);
  }
  assert.equal(battleStats('kiln_knight_rusk').anatomy,null);
  for(const [id,form] of [['parish_that_walks','colony'],['shard_tick','beetle'],['glasswood_hart','stag']]){
    assert.equal(battleStats(id).anatomy.form,form);
    assert(hasBeastVariants('bestiary/'+id));
    assert.deepEqual(disciplines(id),id==='shard_tick'?['melee']:['melee','magic']);
  }
});

test('the five voices of the Echo Choir have regional coats and a magic art',()=>{
  checkOpponentPresets(['vow_sweeper']);
  const choir=['urn_whisper','wall_canticle','resonance_beadle','stone_soprano','cantor_oss'];
  for(const id of choir){
    assert.equal(legacyProfiles[id].region,'Hollow Abbey');
    assert.equal(legacyProfiles[id].name,BESTIARY.find(row=>row.id===id).name);
    assert.equal(battleStats(id).anatomy.form,id==='urn_whisper'?'wraith':'relic');
    assert(hasBeastVariants('bestiary/'+id));
    assert.deepEqual(disciplines(id),['melee','magic']);
  }
  assert.equal(legacyProfiles.cantor_oss.group,'bosses');
});

test('the five mice and four toll keepers follow the inland tide',()=>{
  checkOpponentPresets(['verdigris_ringer', 'memory_carillonneur', 'dusk_toll_collector', 'wicket_eater']);
  assert.equal(battleStats('finger_mice').anatomy.form,'rat');
  assert(hasBeastVariants('bestiary/finger_mice'));
  assert.deepEqual(disciplines('finger_mice'),['melee']);
  const admiral=legacyProfiles.admiral_of_the_inland_tide;
  assert.equal(admiral.group,'bosses');
  assert.equal(admiral.catalog,'bestiary');
  assert.equal(Object.values(admiral.training).reduce((sum,n)=>sum+n,0),ranksPerTier);
});

test('five crossed roads lead to the furnace',()=>{
  checkOpponentPresets(['smoke_notary', 'trench_waif', 'tide_sacristan', 'wicker_child', 'knot_leg_magus']);
  assert.equal(battleStats('furnace_louse').anatomy.form,'beetle');
  assert(hasBeastVariants('bestiary/furnace_louse'));
  assert.deepEqual(disciplines('furnace_louse'),['melee']);
});

test('the silent road opens to three voices at Hollow Abbey',()=>{
  checkOpponentPresets(['clinker_page', 'mute_porter', 'pause_inquisitor']);
  assert.equal(battleStats('breathless_note').anatomy.form,'wraith');
  assert(hasBeastVariants('bestiary/breathless_note'));
  assert.deepEqual(disciplines('breathless_note'),['melee', 'magic']);
  assert.equal(battleStats('interval_thief').anatomy.form,'wraith');
  assert(hasBeastVariants('bestiary/interval_thief'));
  assert.deepEqual(disciplines('interval_thief'),['melee', 'magic']);
  assert.equal(battleStats('tooth_rook').anatomy.form,'bird');
  assert(hasBeastVariants('bestiary/tooth_rook'));
  assert.deepEqual(disciplines('tooth_rook'),['melee', 'ranged']);
});

test('the evening bells and salt road keep their distinct rites',()=>{
  checkOpponentPresets(['echo_sutler']);
  assert.equal(battleStats('marrow_factor').anatomy.form,'chain');
  assert(hasBeastVariants('bestiary/marrow_factor'));
  assert.deepEqual(disciplines('marrow_factor'),['melee']);
  assert.equal(battleStats('pelvis_paladin').anatomy.form,'carapace');
  assert(hasBeastVariants('bestiary/pelvis_paladin'));
  assert.deepEqual(disciplines('pelvis_paladin'),['melee']);
  assert.equal(battleStats('needle_pilgrim').anatomy.form,'wraith');
  assert(hasBeastVariants('bestiary/needle_pilgrim'));
  assert.deepEqual(disciplines('needle_pilgrim'),['melee', 'magic']);
  assert.equal(battleStats('rope_larva').anatomy.form,'worm');
  assert(hasBeastVariants('bestiary/rope_larva'));
  assert.deepEqual(disciplines('rope_larva'),['melee']);
  assert.equal(battleStats('vesper_engine').anatomy.form,'bell');
  assert(hasBeastVariants('bestiary/vesper_engine'));
  assert.deepEqual(disciplines('vesper_engine'),['melee', 'magic']);
});

test('the crossing from salt to the hospital retains its ward bosses',()=>{
  const boss=legacyProfiles.house_that_cares;
  assert.equal(boss.group,'bosses');
  assert.equal(boss.catalog,'bestiary');
  assert.equal(Object.values(boss.training).reduce((sum,n)=>sum+n,0),ranksPerTier);
  checkOpponentPresets(['wax_nurse', 'matron_empty_beds']);
  assert.equal(battleStats('compass_slug').anatomy.form,'snail');
  assert(hasBeastVariants('bestiary/compass_slug'));
  assert.deepEqual(disciplines('compass_slug'),['melee']);
  assert.equal(battleStats('keel_crawler').anatomy.form,'crawler');
  assert(hasBeastVariants('bestiary/keel_crawler'));
  assert.deepEqual(disciplines('keel_crawler'),['melee']);
  assert.equal(battleStats('sheet_orderly').anatomy.form,'crawler');
  assert(hasBeastVariants('bestiary/sheet_orderly'));
  assert.deepEqual(disciplines('sheet_orderly'),['melee']);
  assert.equal(battleStats('house_that_cares').anatomy.form,'bastion');
  assert(hasBeastVariants('bestiary/house_that_cares'));
  assert.deepEqual(disciplines('house_that_cares'),['melee', 'magic']);
});

test('the measure of the river reaches the march',()=>{
  const boss=legacyProfiles.river_remembers_backward;
  assert.equal(boss.group,'bosses');
  assert.equal(boss.catalog,'bestiary');
  assert.equal(Object.values(boss.training).reduce((sum,n)=>sum+n,0),ranksPerTier);
  checkOpponentPresets(['master_cubit']);
  assert.equal(battleStats('drawerling').anatomy.form,'crawler');
  assert(hasBeastVariants('bestiary/drawerling'));
  assert.deepEqual(disciplines('drawerling'),['melee']);
  assert.equal(battleStats('folded_registrar').anatomy.form,'relic');
  assert(hasBeastVariants('bestiary/folded_registrar'));
  assert.deepEqual(disciplines('folded_registrar'),['melee', 'magic']);
  assert.equal(battleStats('puddle_face').anatomy.form,'wraith');
  assert(hasBeastVariants('bestiary/puddle_face'));
  assert.deepEqual(disciplines('puddle_face'),['melee', 'magic']);
  assert.equal(battleStats('river_remembers_backward').anatomy.form,'wraith');
  assert(hasBeastVariants('bestiary/river_remembers_backward'));
  assert.deepEqual(disciplines('river_remembers_backward'),['melee', 'magic']);
  assert.equal(battleStats('empty_caravan').anatomy.form,'chain');
  assert(hasBeastVariants('bestiary/empty_caravan'));
  assert.deepEqual(disciplines('empty_caravan'),['melee']);
});

test('two bosses and the last pilgrim carry the eastern road',()=>{
  for(const id of ['destination_erased', 'lung_tax_office']){
    const boss=legacyProfiles[id];
    assert.equal(boss.group,'bosses');
    assert.equal(boss.catalog,'bestiary');
    assert.equal(Object.values(boss.training).reduce((sum,n)=>sum+n,0),ranksPerTier);
    assert(hasBeastVariants('bestiary/'+id));
    assert.deepEqual(disciplines(id),['melee','magic']);
  }
  checkOpponentPresets(['hollow_smelter']);
  assert.equal(battleStats('sleeve_crawler').anatomy.form,'creeper');
  assert(hasBeastVariants('bestiary/sleeve_crawler'));
  assert.deepEqual(disciplines('sleeve_crawler'),['melee', 'ranged']);
  assert.equal(battleStats('ninth_breath_collector').anatomy.form,'relic');
  assert(hasBeastVariants('bestiary/ninth_breath_collector'));
  assert.deepEqual(disciplines('ninth_breath_collector'),['melee', 'magic']);
  assert.equal(battleStats('destination_erased').anatomy.form,'bastion');
  assert(hasBeastVariants('bestiary/destination_erased'));
  assert.deepEqual(disciplines('destination_erased'),['melee', 'magic']);
  assert.equal(battleStats('lung_tax_office').anatomy.form,'bastion');
  assert(hasBeastVariants('bestiary/lung_tax_office'));
  assert.deepEqual(disciplines('lung_tax_office'),['melee', 'magic']);
  assert.equal(battleStats('eastmost_penitent').anatomy.form,'golem');
  assert(hasBeastVariants('bestiary/eastmost_penitent'));
  assert.deepEqual(disciplines('eastmost_penitent'),['melee']);
});

test('a choir of roots wakes on the march',()=>{
  for(const id of ['orchard_below']){
    const boss=legacyProfiles[id];
    assert.equal(boss.group,'bosses');
    assert.equal(boss.catalog,'bestiary');
    assert.equal(Object.values(boss.training).reduce((sum,n)=>sum+n,0),ranksPerTier);
    assert(hasBeastVariants('bestiary/'+id));
    assert.deepEqual(disciplines(id),['melee','magic']);
  }
  checkOpponentPresets(['nerve_gardener']);
  assert.equal(battleStats('communion_walker').anatomy.form,'colony');
  assert(hasBeastVariants('bestiary/communion_walker'));
  assert.deepEqual(disciplines('communion_walker'),['melee', 'magic']);
  assert.equal(battleStats('grave_cap').anatomy.form,'colony');
  assert(hasBeastVariants('bestiary/grave_cap'));
  assert.deepEqual(disciplines('grave_cap'),['melee', 'magic']);
  assert.equal(battleStats('hawser_hand').anatomy.form,'creeper');
  assert(hasBeastVariants('bestiary/hawser_hand'));
  assert.deepEqual(disciplines('hawser_hand'),['melee', 'ranged']);
  assert.equal(battleStats('orchard_below').anatomy.form,'colony');
  assert(hasBeastVariants('bestiary/orchard_below'));
  assert.deepEqual(disciplines('orchard_below'),['melee', 'magic']);
  assert.equal(battleStats('hinge_widow').anatomy.form,'crab');
  assert(hasBeastVariants('bestiary/hinge_widow'));
  assert.deepEqual(disciplines('hinge_widow'),['melee']);
});

test('the ferry road keeps its frontier names and regional coats',()=>{
  for(const id of ['lanternhind', 'folio_heron', 'bootlace_leveret', 'castfin', 'weir_mother', 'anther_barge']){
    const family=frontier.find(f=>f.forms.some(a=>a.id===id));
    assert.equal(legacyProfiles[id].name,family.forms.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].region,family.region);
  }
  assert.equal(battleStats('bootlace_leveret').anatomy.form,'hare');
  assert(hasBeastVariants('bestiary/bootlace_leveret'));
  assert.deepEqual(disciplines('bootlace_leveret'),['melee']);
  assert.equal(battleStats('castfin').anatomy.form,'ray');
  assert(hasBeastVariants('bestiary/castfin'));
  assert.deepEqual(disciplines('castfin'),['melee', 'ranged']);
  assert.equal(battleStats('folio_heron').anatomy.form,'heron');
  assert(hasBeastVariants('bestiary/folio_heron'));
  assert.deepEqual(disciplines('folio_heron'),['melee', 'ranged']);
  assert.equal(battleStats('lanternhind').anatomy.form,'stag');
  assert(hasBeastVariants('bestiary/lanternhind'));
  assert.deepEqual(disciplines('lanternhind'),['melee', 'magic']);
  assert.equal(battleStats('anther_barge').anatomy.form,'tortoise');
  assert(hasBeastVariants('bestiary/anther_barge'));
  assert.deepEqual(disciplines('anther_barge'),['melee']);
  assert.equal(battleStats('weir_mother').anatomy.form,'toad');
  assert(hasBeastVariants('bestiary/weir_mother'));
  assert.deepEqual(disciplines('weir_mother'),['melee', 'ranged']);
});

test('the glassworks keep the river and furnace families distinct',()=>{
  for(const id of ['vowel_eel', 'ladle_bough', 'mortar_lung', 'chimney_ram', 'quench_dancer', 'vitrifier']){
    const family=frontier.find(f=>f.forms.some(a=>a.id===id));
    assert.equal(legacyProfiles[id].name,family.forms.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].region,family.region);
  }
  assert.equal(battleStats('mortar_lung').anatomy.form,'lizard');
  assert(hasBeastVariants('bestiary/mortar_lung'));
  assert.deepEqual(disciplines('mortar_lung'),['melee', 'ranged']);
  assert.equal(battleStats('chimney_ram').anatomy.form,'ram');
  assert(hasBeastVariants('bestiary/chimney_ram'));
  assert.deepEqual(disciplines('chimney_ram'),['melee']);
  assert.equal(battleStats('ladle_bough').anatomy.form,'golem');
  assert(hasBeastVariants('bestiary/ladle_bough'));
  assert.deepEqual(disciplines('ladle_bough'),['melee']);
  assert.equal(battleStats('vowel_eel').anatomy.form,'eel');
  assert(hasBeastVariants('bestiary/vowel_eel'));
  assert.deepEqual(disciplines('vowel_eel'),['melee', 'magic']);
  assert.equal(battleStats('vitrifier').anatomy.form,'moth');
  assert(hasBeastVariants('bestiary/vitrifier'));
  assert.deepEqual(disciplines('vitrifier'),['melee', 'magic']);
  assert.equal(battleStats('quench_dancer').anatomy.form,'moth');
  assert(hasBeastVariants('bestiary/quench_dancer'));
  assert.deepEqual(disciplines('quench_dancer'),['melee', 'magic']);
});

test('the abbey clock and salt loom follow the records of their six families',()=>{
  for(const id of ['pew_auger', 'escapement_nautilus', 'candlewake_crane', 'gloam_cricket', 'halo_mole', 'warp_shrew']){
    const family=frontier.find(f=>f.forms.some(a=>a.id===id));
    assert.equal(legacyProfiles[id].name,family.forms.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].region,family.region);
  }
  assert.equal(battleStats('pew_auger').anatomy.form,'beetle');
  assert(hasBeastVariants('bestiary/pew_auger'));
  assert.deepEqual(disciplines('pew_auger'),['melee']);
  assert.equal(battleStats('escapement_nautilus').anatomy.form,'nautilus');
  assert(hasBeastVariants('bestiary/escapement_nautilus'));
  assert.deepEqual(disciplines('escapement_nautilus'),['melee']);
  assert.equal(battleStats('candlewake_crane').anatomy.form,'heron');
  assert(hasBeastVariants('bestiary/candlewake_crane'));
  assert.deepEqual(disciplines('candlewake_crane'),['melee', 'ranged']);
  assert.equal(battleStats('gloam_cricket').anatomy.form,'mantis');
  assert(hasBeastVariants('bestiary/gloam_cricket'));
  assert.deepEqual(disciplines('gloam_cricket'),['melee']);
  assert.equal(battleStats('halo_mole').anatomy.form,'badger');
  assert(hasBeastVariants('bestiary/halo_mole'));
  assert.deepEqual(disciplines('halo_mole'),['melee']);
  assert.equal(battleStats('warp_shrew').anatomy.form,'rat');
  assert(hasBeastVariants('bestiary/warp_shrew'));
  assert.deepEqual(disciplines('warp_shrew'),['melee']);
});

test('the last seven replacements come from the coast and inland crossings',()=>{
  for(const id of ['keelseed', 'plummet_ray', 'capstan_octopus', 'graft_fox', 'counterpoise_frog', 'marrow_mouse', 'lintel_sow']){
    const family=frontier.find(f=>f.forms.some(a=>a.id===id));
    assert.equal(legacyProfiles[id].name,family.forms.find(a=>a.id===id).name);
    assert.equal(legacyProfiles[id].region,family.region);
  }
  assert.equal(battleStats('keelseed').anatomy.form,'snail');
  assert(hasBeastVariants('bestiary/keelseed'));
  assert.deepEqual(disciplines('keelseed'),['melee']);
  assert.equal(battleStats('plummet_ray').anatomy.form,'ray');
  assert(hasBeastVariants('bestiary/plummet_ray'));
  assert.deepEqual(disciplines('plummet_ray'),['melee', 'ranged']);
  assert.equal(battleStats('capstan_octopus').anatomy.form,'octopus');
  assert(hasBeastVariants('bestiary/capstan_octopus'));
  assert.deepEqual(disciplines('capstan_octopus'),['melee', 'ranged']);
  assert.equal(battleStats('graft_fox').anatomy.form,'fox');
  assert(hasBeastVariants('bestiary/graft_fox'));
  assert.deepEqual(disciplines('graft_fox'),['melee']);
  assert.equal(battleStats('counterpoise_frog').anatomy.form,'toad');
  assert(hasBeastVariants('bestiary/counterpoise_frog'));
  assert.deepEqual(disciplines('counterpoise_frog'),['melee', 'ranged']);
  assert.equal(battleStats('marrow_mouse').anatomy.form,'rat');
  assert(hasBeastVariants('bestiary/marrow_mouse'));
  assert.deepEqual(disciplines('marrow_mouse'),['melee']);
  assert.equal(battleStats('lintel_sow').anatomy.form,'boar');
  assert(hasBeastVariants('bestiary/lintel_sow'));
  assert.deepEqual(disciplines('lintel_sow'),['melee']);
});

test('the six remaining witnesses keep the same growth rules across their different callings',()=>{
  const ids=['mott_vane', 'wound_scribe_keth', 'ilar_rook_unhoused_shadow', 'davren_holt_widower_of_unrecorded_wife', 'mara_quoin_counter_deed', 'jorem_mortality_bearer'];
  const regions=['Hollow Abbey', 'Dunmire', 'Dunmire', 'Hearthmere', 'Hearthmere', 'Hearthmere'];
  for(const [i,id] of ids.entries()){
    assert.equal(legacyProfiles[id].name,id==='mott_vane'?'Mott Vane':EXPANSION_CHARACTERS.find(person=>person.id===id).name);
    assert.equal(legacyProfiles[id].group,'cast');
    assert.equal(legacyProfiles[id].region,regions[i]);
  }
  checkOpponentPresets(ids);
});

test('the lichen road ties the old cairns to the abbey',()=>{
  checkOpponentPresets(['prior_cord']);
  assert.equal(battleStats('lichen_back').anatomy.form,'bison');
  assert(hasBeastVariants('bestiary/lichen_back'));
  assert.deepEqual(disciplines('lichen_back'),['melee', 'ranged']);
  assert.equal(battleStats('graveheat_matron').anatomy.form,'hound');
  assert(hasBeastVariants('bestiary/graveheat_matron'));
  assert.deepEqual(disciplines('graveheat_matron'),['melee']);
  for (const id of ["antlered_cairn", "widow_in_the_glass"]) {
    assert.equal(legacyProfiles[id].group,"bosses");
    assert.equal(Object.values(legacyProfiles[id].training).reduce((sum,n)=>sum+n,0),10);
    assert.equal(legacyProfiles[id].regionalCoats,true);
  }
  assert.equal(battleStats('antlered_cairn').anatomy.form,'golem');
  assert(hasBeastVariants('bestiary/antlered_cairn'));
  assert.deepEqual(disciplines('antlered_cairn'),['melee']);
  assert.equal(battleStats('widow_in_the_glass').anatomy.form,'spider');
  assert(hasBeastVariants('bestiary/widow_in_the_glass'));
  assert.deepEqual(disciplines('widow_in_the_glass'),['melee', 'ranged']);
  assert.equal(battleStats('ribcage_screecher').anatomy.form,'bird');
  assert(hasBeastVariants('bestiary/ribcage_screecher'));
  assert.deepEqual(disciplines('ribcage_screecher'),['melee', 'ranged']);
});

test('the bell road keeps each pair of shoulders distinct from the suspended ropes',()=>{
  checkOpponentPresets(['clapper_squire', 'coral_knuckle']);
  assert.equal(battleStats('borrowed_spine').anatomy.form,'chain');
  assert(hasBeastVariants('bestiary/borrowed_spine'));
  assert.deepEqual(disciplines('borrowed_spine'),['melee']);
  assert.equal(battleStats('reliquary_millipede').anatomy.form,'centipede');
  assert(hasBeastVariants('bestiary/reliquary_millipede'));
  assert.deepEqual(disciplines('reliquary_millipede'),['melee']);
  assert.equal(battleStats('ropewalker').anatomy.form,'relic');
  assert(hasBeastVariants('bestiary/ropewalker'));
  assert.deepEqual(disciplines('ropewalker'),['melee', 'magic']);
  assert.equal(battleStats('bell_without_tower').anatomy.form,'bell');
  assert(hasBeastVariants('bestiary/bell_without_tower'));
  assert.deepEqual(disciplines('bell_without_tower'),['melee', 'magic']);
});

test('the last march to the forge keeps all six forms grounded',()=>{
  assert.equal(battleStats('flint_pelt').anatomy.form,'hound');
  assert(hasBeastVariants('bestiary/flint_pelt'));
  assert.deepEqual(disciplines('flint_pelt'),['melee']);
  assert.equal(battleStats('barrow_listener').anatomy.form,'fox');
  assert(hasBeastVariants('bestiary/barrow_listener'));
  assert.deepEqual(disciplines('barrow_listener'),['melee']);
  assert.equal(battleStats('command_leech').anatomy.form,'crawler');
  assert(hasBeastVariants('bestiary/command_leech'));
  assert.deepEqual(disciplines('command_leech'),['melee']);
  assert.equal(battleStats('charm_mite').anatomy.form,'beetle');
  assert(hasBeastVariants('bestiary/charm_mite'));
  assert.deepEqual(disciplines('charm_mite'),['melee']);
  assert.equal(battleStats('draft_taster').anatomy.form,'centipede');
  assert(hasBeastVariants('bestiary/draft_taster'));
  assert.deepEqual(disciplines('draft_taster'),['melee']);
  assert.equal(battleStats('crucible_centurion').anatomy.form,'carapace');
  assert(hasBeastVariants('bestiary/crucible_centurion'));
  assert.deepEqual(disciplines('crucible_centurion'),['melee']);
});

test('the glass road gives each reflected body its own abilities',()=>{
  checkOpponentPresets(['cracked_acolyte']);
  assert.equal(battleStats('splinter_doe').anatomy.form,'stag');
  assert(hasBeastVariants('bestiary/splinter_doe'));
  assert.deepEqual(disciplines('splinter_doe'),['melee', 'magic']);
  assert.equal(battleStats('reflection_finch').anatomy.form,'bird');
  assert(hasBeastVariants('bestiary/reflection_finch'));
  assert.deepEqual(disciplines('reflection_finch'),['melee', 'ranged']);
  assert.equal(battleStats('curtain_listener').anatomy.form,'wheel');
  assert(hasBeastVariants('bestiary/curtain_listener'));
  assert.deepEqual(disciplines('curtain_listener'),['melee']);
  assert.equal(battleStats('wheel_porter').anatomy.form,'wheel');
  assert(hasBeastVariants('bestiary/wheel_porter'));
  assert.deepEqual(disciplines('wheel_porter'),['melee']);
  assert.equal(battleStats('exhale_rag').anatomy.form,'wraith');
  assert(hasBeastVariants('bestiary/exhale_rag'));
  assert.deepEqual(disciplines('exhale_rag'),['melee', 'magic']);
});

test('the salt road separates the kneeling pilgrim from floating relics',()=>{
  checkOpponentPresets(['horizon_kneeler']);
  assert.equal(battleStats('salt_compass').anatomy.form,'relic');
  assert(hasBeastVariants('bestiary/salt_compass'));
  assert.deepEqual(disciplines('salt_compass'),['melee', 'magic']);
  assert.equal(battleStats('meridian_widow').anatomy.form,'relic');
  assert(hasBeastVariants('bestiary/meridian_widow'));
  assert.deepEqual(disciplines('meridian_widow'),['melee', 'magic']);
  assert.equal(battleStats('buoy_corpse').anatomy.form,'relic');
  assert(hasBeastVariants('bestiary/buoy_corpse'));
  assert.deepEqual(disciplines('buoy_corpse'),['melee', 'magic']);
  assert.equal(battleStats('gutter_shuttle').anatomy.form,'spider');
  assert(hasBeastVariants('bestiary/gutter_shuttle'));
  assert.deepEqual(disciplines('gutter_shuttle'),['melee', 'ranged']);
});

test('the last five illustrated forms carry the abilities of their bodies',()=>{
  assert.equal(battleStats('spoutback').anatomy.form,'spider');
  assert(hasBeastVariants('bestiary/spoutback'));
  assert.deepEqual(disciplines('spoutback'),['melee', 'ranged']);
  assert.equal(battleStats('notchbill').anatomy.form,'bird');
  assert(hasBeastVariants('bestiary/notchbill'));
  assert.deepEqual(disciplines('notchbill'),['melee', 'ranged']);
  assert.equal(battleStats('clasp_burr').anatomy.form,'beetle');
  assert(hasBeastVariants('bestiary/clasp_burr'));
  assert.deepEqual(disciplines('clasp_burr'),['melee']);
  assert.equal(battleStats('pollen_skater').anatomy.form,'mantis');
  assert(hasBeastVariants('bestiary/pollen_skater'));
  assert.deepEqual(disciplines('pollen_skater'),['melee']);
  assert.equal(battleStats('crucible_pear').anatomy.form,'golem');
  assert(hasBeastVariants('bestiary/crucible_pear'));
  assert.deepEqual(disciplines('crucible_pear'),['melee']);
});

test('the King of Ash and the four witnesses share player growth across challenge tiers',()=>{
  const king='king_ash_without_country';
  const witnesses=['eri_cinderglass_descendant_in_dispute','sava_quiet_thirteenth_auditor',
    'ilyen_doorborn_outer_age','orra_rain_in_ribs'];
  for(const id of [king,...witnesses]){
    const actor=EXPANSION_CHARACTERS.find(person=>person.id===id);
    assert.equal(legacyProfiles[id].name,actor.name);
    assert.equal(legacyProfiles[id].group,id===king?'bosses':'cast');
    const options={custom:true,controlled:true,growth:{resolve:28,dexterity:51}};
    assert.deepEqual(battleStats(id,options),battleStats('bell-warden',options));
  }
  checkOpponentPresets(witnesses);
  assert.equal(battleStats(king).anatomy,null);
  assert.deepEqual(disciplines(king),['melee','ranged','magic']);
  assert.equal(battleStats(king,{tier:4}).level,41);
});

test('the Prince keeps humanoid skills and equipment beneath the halo',()=>{
  const id='prince_thirteen_throats';
  assert.equal(legacyProfiles[id].group,'bosses');
  assert.equal(battleStats(id).anatomy,null);
  assert.deepEqual(disciplines(id),['melee','ranged','magic']);
  assert(!hasBeastVariants(id));
  assert.equal(battleStats(id,{tier:4}).level,41);
  const options={custom:true,controlled:true,growth:{strength:31,focus:42}};
  assert.deepEqual(battleStats(id,options),battleStats('bell-warden',options));
});

test('the absent queue separates armour, regional hides and the trained Maw',()=>{
  const clerk='kessa_pale_absence_clerk',maw='maw_behind_mercy';
  assert.equal(legacyProfiles.edris_fold.group,'cast');
  assert.equal(battleStats('edris_fold').anatomy,null);
  assert.deepEqual(disciplines('edris_fold'),['melee','ranged','magic']);
  assert.equal(legacyProfiles[clerk].group,'cast');
  assert.equal(battleStats(clerk).anatomy,null);
  assert.deepEqual(disciplines(clerk),['melee','ranged','magic']);
  assert.equal(legacyProfiles[maw].group,'bosses');
  assert.equal(battleStats(maw).anatomy.form,'cocoon');
  assert.deepEqual(disciplines(maw),['melee','magic']);
  assert(!hasBeastVariants(maw));
  assert.equal(battleStats(maw,{tier:4}).level,41);
  for(const [id,form,skills] of [
    ['sapmirror_lynx','glassLynx',['melee','magic']],
    ['warm_cairn_ram','cairnRam',['melee']],
    ['ironroot_auroch','ironroot',['melee']]
  ]){
    assert.equal(battleStats(id).anatomy.form,form);
    assert.deepEqual(disciplines(id),skills);
    assert(hasBeastVariants(id));
  }
  const bull=battleStats('ironroot_auroch'),ram=battleStats('warm_cairn_ram'),cat=battleStats('sapmirror_lynx');
  assert(bull.poise>ram.poise&&ram.poise>cat.poise);
  assert(bull.speed<ram.speed&&ram.speed<cat.speed);
});

test('the seventh lamp encounters keep their own anatomy, disciplines and coat rules',()=>{
  const enoch='enoch_last_lamplighter';
  assert.equal(legacyProfiles[enoch].group,'cast');
  assert.deepEqual(disciplines(enoch),['melee','ranged','magic']);
  assert(!hasBeastVariants(enoch));
  for(const [id,form,skills] of [
    ['prism_larva','prism',['melee','magic']],
    ['heel_crab','crab',['melee']],
    ['hymn_eel','eel',['melee','magic']],
    ['stonejaw_vixen','stonejaw',['melee']],
    ['rime_ferret','ferret',['melee']]
  ]){
    assert.equal(legacyProfiles[id].group,'bestiary');
    assert.equal(battleStats(id).anatomy.form,form);
    assert.deepEqual(disciplines(id),skills);
    assert(hasBeastVariants(id));
  }
  const fox=battleStats('stonejaw_vixen').anatomy;
  const ferret=battleStats('rime_ferret').anatomy;
  assert(fox.impact>ferret.impact&&fox.agility<ferret.agility);
});

test('unspecialized legacy yard values are exact',()=>{
  for(const [id,hp,damage,speed] of [
    ['bell-warden',100,23,3.45],['knucklelatch',115,24,1.65],['vesper-cant',138,32,1.45]
  ]){
    const stats=battleStats(id);
    assert.deepEqual([stats.hp,stats.damage,stats.speed],[hp,damage,speed]);
    assert.deepEqual(stats,battleStats(id.replaceAll('-','_')));
  }
});

test('the catalog and complete March roster accept the same battle API',()=>{
  for(const key of Object.keys(catalog.actors)){
    const stats=battleStats(key);
    assert.deepEqual(stats,battleStats(key.split('/')[1]));
    for(const name of ['level','stamina','hp','damage','speed','loadLimit','poise']){
      assert(Number.isFinite(stats[name])&&stats[name]>0,key+' '+name);
    }
  }
  for(const group of [roster.people,roster.enemies,roster.mutants,order.saints,order.beasts,BESTIARY]){
    for(const actor of group) assert.deepEqual(battleStats(actor),battleStats(actor.id));
  }
});

test('every humanoid can buy an identical build, including a trained saint',()=>{
  const final=battleStats('bell_warden',{growth:Object.fromEntries(attributes.map(k=>[k,maxRank-baseRank]))});
  for(const actor of [...roster.people,...roster.mutants,...order.saints,'vesper_cant','orderless_pikeman','teth_varo','ash_husk','marshlight_midwife']){
    const initial=battleStats(actor);
    assert.equal(initial.anatomy,null);
    const growth=Object.fromEntries(attributes.map(k=>[k,maxRank-initial.attributes[k]]));
    const stats=battleStats(actor,{growth,tier:4});
    // The Yard assigns pursuit and player movement different base speeds.
    assert.deepEqual({...stats,speed:final.speed},final);
    assert.equal((stats.speed-initial.speed).toFixed(2),'2.02');
    assert.throws(()=>battleStats(actor,{growth:{...growth,strength:growth.strength+1}}),RangeError);
  }
});

test('beast tiers preserve mobility unless the boss trains dexterity',()=>{
  for(const beast of [
    ...roster.enemies,...order.beasts,...frontier.flatMap(family=>family.forms),
    ...BESTIARY.filter(b=>b.silhouette.shape==='beast')
  ]){
    let prev=battleStats(beast);
    assert(prev.anatomy,beast.id);
    if(beast.form) assert.equal(prev.anatomy.form,beast.form);
    for(const tier of [2,3,4]){
      const stats=battleStats(beast,{tier});
      assert.equal(stats.tier,tier);
      assert(stats.hp>prev.hp && stats.poise>prev.poise && stats.damage>prev.damage);
      // Three dexterity ranks per tier reach the first soft cap at tier four.
      if(beast.id==='widow_in_the_glass'){
        assert.equal(stats.attributes.dexterity,baseRank+3*tier);
        assert.equal(stats.speed,[2.34,2.43,2.52,2.58][tier-1]);
      }else assert.equal(stats.speed,prev.speed,beast.id);
      prev=stats;
    }
  }
  const boar=battleStats('cinder_snout'),kite=battleStats('chimney_kite');
  assert(boar.damage>kite.damage && boar.poise>kite.poise && boar.speed<kite.speed);
  assert.throws(()=>battleStats('knucklelatch',{tier:5}),RangeError);
});

test('field notes and body plan take precedence over broad family tags',()=>{
  const expected={
    moonless_netling:'amphibian', ledger_crawler:'crawler', keel_crawler:'crawler',
    crypt_assembler:'colony', draft_taster:'centipede', hawser_hand:'creeper',
    crucible_centurion:'carapace', house_that_cares:'bastion', urn_whisper:'wraith',
    root_fingerling:'creeper', marrow_factor:'chain', fleet_one_shadow:'vessel',
    armistice_giant:'paired', razorwing_moth:'moth',
  };
  for(const [id,form] of Object.entries(expected)){
    const row=BESTIARY.find(a=>a.id===id);
    const stats=battleStats(row,{tier:2});
    assert.equal(stats.anatomy.form,form);
    assert.equal(stats.tier,2);
  }
  for(const id of ['undertow_harpooner','lantern_gilled_raider','quenchless_smith','wax_nurse','pallid_sexton']){
    assert.deepEqual(battleStats(id,{tier:4,growth:{focus:2}}),battleStats('alma_tern',{growth:{focus:2}}));
  }
  const paired=battleStats('armistice_giant'),soldier=battleStats('orderless_pikeman');
  assert(paired.poise>soldier.poise && paired.speed<soldier.speed && paired.damage>soldier.damage);
  const house=battleStats('house_that_cares'),netling=battleStats('moonless_netling');
  assert(house.poise>netling.poise && house.speed<netling.speed);
});

test('soft caps taper at 20 and 40, growth never changes equipped gear',()=>{
  const gear=Object.freeze({weight:46,hp:18,damage:3,speed:-.2});
  const base=battleStats('bell_warden',{gear});
  const fit=battleStats('bell_warden',{gear,growth:{endurance:3}});
  assert.equal(base.hp,118);
  assert.equal(base.damage,26);
  assert.equal(fit.loadLimit,46);
  assert(fit.speed>base.speed);
  assert.equal(fit.speed,3.25);
  const hp=vigor=>battleStats('bell_warden',{growth:{vigor}}).hp;
  assert.deepEqual([hp(10)-hp(9),hp(11)-hp(10),hp(31)-hp(30)],[4,2,1]);
  for(const v of [NaN,1.5,-1,'1'])assert.throws(()=>hp(v),RangeError);
});

test('rank costs are reversible, bounded and cannot overspend the victory balance',()=>{
  const empty=progression();
  for(const invalid of [null,{}, {earned:99,growth:{focus:1}},{earned:99999,growth:{vigor:maxRank-baseRank+1}}]){
    assert.deepEqual(progression(invalid),empty);
  }
  let wallet=progression({earned:205,growth:{}});
  assert.equal(cost(2),205);
  wallet=allocate(allocate(wallet,'focus',1),'vigor',1);
  assert.equal(allocate(wallet,'endurance',1),wallet);
  wallet=allocate(wallet,'focus',-1);
  assert.equal(allocate(wallet,'focus',-1),wallet);
  assert.deepEqual(allocate(wallet,'endurance',1),{earned:205,growth:{vigor:1,endurance:1}});
  let full=progression({earned:cost(attributes.length*(maxRank-baseRank)),growth:{}});
  for(const key of attributes){
    for(let i=baseRank;i<maxRank;i++) full=allocate(full,key,1);
    assert.equal(full.growth[key],maxRank-baseRank);
    assert.equal(allocate(full,key,1),full);
  }
  assert.deepEqual(progression(full),full);
});

test('register citizens, rolling companions and trained bosses use separate growth rules',()=>{
  for(const growth of [{},{vigor:14,dexterity:8},{strength:50,endurance:50}]){
    for(const key of ['register/maud_trefoil','origins/oathless_scion','origins/starved_seer']){
      assert.deepEqual(battleStats(key,{growth,tier:4}),battleStats('alma_tern',{growth}));
    }
  }
  assert(!hasBeastVariants('maud_trefoil'));
  assert(hasBeastVariants('register/hearthworm'));
  assert(hasBeastVariants('register/sump_ox'));
  assert(hasBeastVariants('register/hush_ape'));
  for(const saint of ['mara_wick','iolan_reed','torren_vale','arch_lumen_seraphel_orr']){
    for(let tier=1;tier<=4;tier++){
      const preset=legacyProfiles[saint].opponentTraining;
      const growth=Object.fromEntries(attributes.map(k=>[k,(preset[k]??0)*(tier-1)]));
      assert.deepEqual(battleStats(saint,{tier,opponentPreset:true}),{...battleStats('alma_tern',{growth}),tier});
      assert.deepEqual(battleStats(saint,{tier,controlled:true,opponentPreset:true}),battleStats('alma_tern',{controlled:true}));
    }
  }
  assert(hasBeastVariants('register/ferry_pike'));
  assert(!hasBeastVariants('register/merrit_knoxall'));
  assert(!hasBeastVariants('register/sime_brockden'));
  assert(!hasBeastVariants('register/reva_sinter'));
  assert(!hasBeastVariants('register/dolly_warmwell'));
  assert(!hasBeastVariants('register/ulla_spadeley'));
  for(const id of ['bessie_surl','harlowe_nitt','liria_whelp']){
    assert(!hasBeastVariants('register/'+id));
    assert.equal(legacyProfiles[id].group,'register');
    assert.equal(legacyProfiles[id].catalog,'register');
  }
  assert(!hasBeastVariants('register/gorse_waylan'));
  assert(!hasBeastVariants('register/brant_glasswick'));
  assert(!hasBeastVariants('register/kaia_whet'));
  assert(!hasBeastVariants('register/perris_hake'));
  assert(!hasBeastVariants('register/etty_glasswick'));
  assert(!hasBeastVariants('register/hobb_yarroway'));
  assert(!hasBeastVariants('register/isca_peat'));
  assert(!hasBeastVariants('register/noll_ducket'));
  assert(!hasBeastVariants('register/sarette_plash'));
  assert(!hasBeastVariants('register/griff_thatcham'));
  assert(!hasBeastVariants('register/arda_ducket'));
  assert(!hasBeastVariants('register/joric_loam'));
  assert(!hasBeastVariants('register/alma_fenning'));
  assert(!hasBeastVariants('register/batty_latchford'));
  assert(!hasBeastVariants('register/winna_chett'));
  assert(!hasBeastVariants('register/ferran_wheal'));
  assert(!hasBeastVariants('register/nelle_latchford'));
  assert.equal(battleStats('register/vellum_wolf').anatomy.form,'vellum');
  assert(hasBeastVariants('register/vellum_wolf'));
  assert.equal(battleStats('register/esh_of_the_last_amen',{tier:4}).level,41);
  assert(!hasBeastVariants('register/esh_of_the_last_amen'));
  assert.equal(battleStats('register/briar_ibex').anatomy.form,'ibex');
  assert(hasBeastVariants('register/briar_ibex'));
  assert.equal(battleStats('register/zaroth_the_gardener',{tier:4}).level,41);
  assert(!hasBeastVariants('register/zaroth_the_gardener'));
  assert.equal(battleStats('register/rut_hyena').anatomy.form,'hyena');
  assert(hasBeastVariants('register/rut_hyena'));
  assert.equal(battleStats('register/kethran',{tier:4}).level,41);
  assert(!hasBeastVariants('register/kethran'));
  assert.equal(battleStats('register/noon_shrike').anatomy.form,'bird');
  assert(hasBeastVariants('register/noon_shrike'));
  assert.equal(battleStats('register/the_lord_of_the_minute',{tier:4}).level,41);
  assert(!hasBeastVariants('register/the_lord_of_the_minute'));
  assert.equal(battleStats('register/brine_camel').anatomy.form,'camel');
  assert(hasBeastVariants('register/brine_camel'));
  assert.equal(battleStats('register/mardek_twice_paid',{tier:4}).level,41);
  assert(!hasBeastVariants('register/mardek_twice_paid'));
  assert.equal(battleStats('register/pall_mole').anatomy.form,'mole');
  assert(hasBeastVariants('register/pall_mole'));
  assert.equal(battleStats('register/vesca_shortcloth',{tier:4}).level,41);
  assert(!hasBeastVariants('register/vesca_shortcloth'));
  assert.equal(battleStats('register/jamb_lizard').anatomy.form,'brassLizard');
  assert(hasBeastVariants('register/jamb_lizard'));
  assert.equal(battleStats('register/the_lodger_in_brass',{tier:4}).level,41);
  assert(!hasBeastVariants('register/the_lodger_in_brass'));
  assert.equal(battleStats('register/snow_bellwether').anatomy.form,'bellwether');
  assert(hasBeastVariants('register/snow_bellwether'));
  assert.equal(battleStats('register/orrabas',{tier:4}).level,41);
  assert(!hasBeastVariants('register/orrabas'));
  assert.equal(battleStats('register/gallows_peacock').anatomy.form,'bird');
  assert(hasBeastVariants('register/gallows_peacock'));
  assert.equal(battleStats('register/dol_veyra',{tier:4}).level,41);
  assert(!hasBeastVariants('register/dol_veyra'));
  assert.equal(battleStats('register/flue_lynx').anatomy.form,'cat');
  assert(hasBeastVariants('register/flue_lynx'));
  assert.equal(battleStats('register/avar_smoke',{tier:4}).level,41);
  assert(!hasBeastVariants('register/avar_smoke'));
  assert.equal(battleStats('register/seam_eel').anatomy.form,'eel');
  assert(hasBeastVariants('register/seam_eel'));
  assert.equal(battleStats('register/heth_ninefingers',{tier:4}).level,41);
  assert(!hasBeastVariants('register/heth_ninefingers'));
  assert.equal(battleStats('register/tithe_sow').anatomy.form,'boar');
  assert(hasBeastVariants('register/tithe_sow'));
  assert.equal(battleStats('register/grandmother_grell',{tier:4}).level,41);
  assert(!hasBeastVariants('register/grandmother_grell'));
  assert.equal(battleStats('register/knell_crab').anatomy.form,'crab');
  assert(hasBeastVariants('register/knell_crab'));
  assert.equal(battleStats('register/gorath_of_the_glove',{tier:4}).level,41);
  assert(!hasBeastVariants('register/gorath_of_the_glove'));
  const singer=battleStats('register/choir_cicada');
  assert.equal(singer.anatomy.form,'cicada');
  assert(singer.poise<battleStats('mirror_beetle').poise);
  assert(hasBeastVariants('register/choir_cicada'));
  assert.equal(battleStats('register/sister_orra',{tier:4}).level,41);
  assert(!hasBeastVariants('register/sister_orra'));
  assert.equal(battleStats('bestiary/brackish_mimic').anatomy.form,'amphibian');
  assert(hasBeastVariants('bestiary/brackish_mimic'));
  assert.equal(battleStats('bestiary/ash_tenant').anatomy.form,'bastion');
  assert(hasBeastVariants('bestiary/ash_tenant'));
  assert.equal(battleStats('bestiary/drowned_nave').anatomy.form,'bastion');
  assert(hasBeastVariants('bestiary/drowned_nave'));
  assert(!hasBeastVariants('bestiary/font_bearer'));
  assert.equal(battleStats('register/rasp_snail').anatomy.form,'snail');
  assert(hasBeastVariants('register/rasp_snail'));
  assert.equal(battleStats('register/sahr_the_red',{tier:4}).level,41);
  assert(!hasBeastVariants('register/sahr_the_red'));
  assert.equal(battleStats('register/ferry_pike').anatomy.form,'pike');
  const ferryman=battleStats('register/nabroth',{tier:4});
  assert.equal(ferryman.level,41);
  assert.equal(ferryman.anatomy,null);
  assert(!hasBeastVariants('register/nabroth'));
  assert(hasBeastVariants('register/dripping_marten'));
  assert.equal(battleStats('register/dripping_marten').anatomy.form,'marten');
  const bel=battleStats('register/bel_surn',{tier:4});
  assert.equal(bel.level,41);
  assert.equal(bel.anatomy,null);
  assert(!hasBeastVariants('register/bel_surn'));
  assert(!hasBeastVariants('register/the_long_father'));
  const father=battleStats('the_long_father');
  assert(father.poise>battleStats('bell-warden').poise);
  assert.equal(father.turnRate,Math.PI);
  assert(!hasBeastVariants('register/mother_ossua'));
  for(const boss of ['veksa_nine_masks','mother_of_reeds']){
    assert(!hasBeastVariants('bestiary/'+boss));
    assert.equal(battleStats(boss,{tier:4}).level,41);
  }
  assert.equal(battleStats('mother_of_reeds').anatomy.form,'reeds');
  const options={custom:true,controlled:true,growth:{vigor:12,dexterity:5,focus:19}};
  const queen=battleStats('veksa_nine_masks',options),warden=battleStats('bell-warden',options);
  for(const key of ['hp','damage','poise','speed','attributes','level','loadLimit','stamina'])assert.deepEqual(queen[key],warden[key]);
  const font=battleStats('mother_ossua');
  assert.equal(font.anatomy.form,'font');
  assert(font.poise>battleStats('vathriel').poise);
  assert(font.speed<battleStats('vathriel').speed);
  assert(!hasBeastVariants('register/vathriel'));
  const grub=battleStats('hearthworm'),prince=battleStats('vathriel');
  assert.equal(grub.anatomy.form,'grub');
  assert(battleStats('hearthworm',{tier:4}).hp>grub.hp);
  assert.equal(prince.anatomy.form,'hexapod');
  assert.equal(prince.level,11);
  assert.equal(battleStats('vathriel',{tier:4}).level,41);
});

test('boss training purchases ordinary growth and preserves the humanoid cap',()=>{
  for(const [id,profile] of Object.entries(legacyProfiles)){
    if(!profile.training)continue;
    const ranks=Object.values(profile.training).reduce((total,value)=>total+value,0);
    assert.equal(ranks,ranksPerTier);
    for(let tier=1;tier<=4;tier++){
      const growth=Object.fromEntries(attributes.map(key=>[key,(profile.training[key]??0)*tier]));
      const actual=battleStats(id,{tier});
      assert.equal(actual.level,1+ranks*tier);
      const base=actual.anatomy?id:'alma_tern';
      assert.deepEqual(actual,{...battleStats(base,{growth,custom:true}),tier});
      const cap=Object.fromEntries(attributes.map(key=>[key,maxRank-actual.attributes[key]]));
      const full=battleStats(id,{tier,growth:cap});
      assert(attributes.every(key=>full.attributes[key]===maxRank));
      assert.throws(()=>battleStats(id,{tier,growth:{...cap,focus:cap.focus+1}}),RangeError);
    }
  }
});
