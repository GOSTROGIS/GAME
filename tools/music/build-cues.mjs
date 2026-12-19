// Which piece of the Hollow March Tactics score plays for each fighter and
// region of this game. Reads the content registers and the Tactics score and
// writes site/fight/data/music-cues.json. Run: node tools/music/build-cues.mjs
// The score itself stays in site/tactics/music, where the Tactics game keeps
// it; this game only reads it.
import {readFileSync,writeFileSync} from 'node:fs';
import {marchOpponents} from '../../site/fight/march-opponents.mjs';

const root=new URL('../../',import.meta.url);
const src=f=>new URL('packages/content/src/'+f,root);
const json=f=>JSON.parse(readFileSync(src(f)));
const score=JSON.parse(readFileSync(new URL('site/tactics/music/score.json',root)));
const has=k=>Object.hasOwn(score,k);

// Each region's own piece: the faction that keeps the place.
export const regionPieces={
  'Hearthmere':'home_ember_ledger','Hearthmere Underways':'home_root_choir','Dunmire':'home_reed_sisters',
  'Warden Reed':'home_fen_post','The Graven Road':'home_mile_widows','Graven March':'home_grave_tithe',
  'Cairnmarket':'home_penny_mourners','Sluice Chapel':'home_lock_brethren','Hollow Abbey':'home_order_of_the_last_bed',
  'Gloamharbor':'home_drowned_pilots','Salt Waste':'home_brine_caravan','Salt Waste Frontier':'home_white_wells',
  'Veil Coast':'home_tide_mothers','Ember Gate':'home_ash_porters','Salt Watch':'home_bitter_guard',
  'Cinderward':'home_cinder_compact','Mirror-Salt Waste':'home_glass_witnesses','Anchor Field':'home_chain_divers',
  'Veil Coast Frontier':'home_rime_watch','Smothered Kiln':'home_cinder_vigil','Pale Measure':'home_pale_assize',
  'White Meridian':'home_noon_exiles'};
// A fight in a region with no faction of its own falls back to the region's
// fighting piece; Hearthmere's keepers fight with the Dusk Bell.
const regionFights=Object.fromEntries(Object.entries(regionPieces).map(([r,p])=>[r,r==='Hearthmere'?'fight_bell_wardens':p.replace(/^home_/,'fight_')]));

// The registers name factions in full; the score names them by key.
const registerFaction={
  'The Rushlight Post':'fen_post','The Choir Beneath the Roots':'root_choir','The Court of Hide and Horn':'hide_and_horn',
  'The Pit of the Ninth Hour':'ninth_hour','Sisters of the Drowned Parish':'reed_sisters','Princes of the Living Dark':'charnel_night',
  'Wardens of the Dusk Bell':'bell_wardens','The Hearthmere Roll':'bell_wardens','The Washhouse Kin':'root_choir',
  'Keepers of the White Wells':'white_wells','Abbey of the Last Clause':'exact_word','The Blind Caravan':'brine_caravan',
  'Company of Unclaimed Dead':'grave_tithe','The Drowned Pilots':'drowned_pilots','Far Mile Survey':'unwritten_roads',
  'The Lock Brethren':'lock_brethren','The Penny Mourners':'penny_mourners','Saints of the Last Bed':'order_of_the_last_bed',
  'Widows of the Ninth Mile':'mile_widows','Mothers of the Ebb':'tide_mothers','Porters of the Ember Gate':'ash_porters',
  'The Bitter Guard':'bitter_guard','Black Kiln Compact':'cinder_compact','The Black Signal':'black_signal',
  'Chain Divers':'chain_divers','The Glass Witnesses':'glass_witnesses','The Rime Lanterns':'rime_watch',
  'The Rivet Hospice':'brass_ward','Synod of the First Light':'lucent_synod','The Assize of Weights':'pale_assize',
  'Exiles of Noon':'noon_exiles','Vigil of Cold Ash':'cinder_vigil'};
const looseName=s=>s.toLowerCase().replace(/^the /,'');
const byLoose=new Map(Object.entries(registerFaction).map(([k,v])=>[looseName(k),v]));

// The great fights: the march's bosses, by what they are.
const greats={
  great_one_below:['the_long_father','mother_ossua','vathriel','bel_surn','nabroth','sahr_the_red','sister_orra','gorath_of_the_glove',
    'grandmother_grell','heth_ninefingers','avar_smoke','dol_veyra','orrabas','the_lodger_in_brass','vesca_shortcloth','mardek_twice_paid',
    'the_lord_of_the_minute','zaroth_the_gardener','esh_of_the_last_amen'],
  great_engine:['kiln_knight_rusk','lung_tax_office','destination_erased','warehouse_one_body'],
  great_crown:['king_ash_without_country','abbot_of_exact_words','the_borrowed_saint','marshal_vesk_unreported','canoness_vael_kindly_knife'],
  great_hunger:['prince_thirteen_throats','maw_behind_mercy','orchard_below','antlered_cairn','kethran'],
  great_tide:['river_remembers_backward','admiral_of_the_inland_tide','fleet_one_shadow','parish_that_walks','mother_of_reeds','veksa_nine_masks'],
  great_choir:['bell_without_tower','cantor_oss','mother_nacre_open_rib'],
  great_machine_dream:['house_that_cares','destination_without_land','saint_of_closed_mirrors','widow_in_the_glass'],
  great_reckoning:['the_unentered','deacon_halix_bell_of_noon']};

const faction={};
for(const f of json('faction-registers.json')){const k=byLoose.get(looseName(f.name));if(k)for(const m of f.members??[])faction[m.id]??=k;}
const roster=json('march-roster.json');
for(const g of ['people','enemies','mutants'])for(const m of roster[g]??[])if(m.factionId)faction[m.id]??=m.factionId;
const narrative=await import(src('narrative.data.js'));
for(const m of [...Object.values(narrative.EXPANSION_CHARACTERS),...Object.values(narrative.EXPANSION_PRINCIPALS),...Object.values(narrative.QUEST_SUPPORT_CHARACTERS)])
  if(m.factionId)faction[m.id]??=m.factionId;
const slice=await import(new URL('src/data/characters.js',root));
for(const m of slice.CHARACTERS)if(m.factionId)faction[m.id]??=m.factionId;

const opponents={};
for(const [id,o] of Object.entries(marchOpponents)){
  const great=Object.entries(greats).find(([,ids])=>ids.includes(id))?.[0];
  const f=faction[id];
  const piece=great??(f&&has('fight_'+f)?'fight_'+f:f&&has(f)&&score[f].layers?.length===4?f:null)
    ??(o.group==='bosses'?'great_one_below':null);
  if(piece)opponents[id]=piece;
}
for(const p of [...Object.values(regionPieces),...Object.values(regionFights),...Object.values(opponents)])
  if(!has(p))throw Error('The Tactics score has no piece '+p);
const out={note:'Built by tools/music/build-cues.mjs from the content registers and site/tactics/music/score.json.',
  regions:regionPieces,regionFights,opponents};
writeFileSync(new URL('site/fight/data/music-cues.json',root),JSON.stringify(out,null,1)+'\n');
const counts={};for(const p of Object.values(opponents))counts[p]=(counts[p]||0)+1;
console.log(Object.keys(opponents).length,'of',Object.keys(marchOpponents).length,'fighters have their own piece');
console.log(counts);
