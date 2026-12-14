import { AnimationClip, Quaternion, QuaternionKeyframeTrack, VectorKeyframeTrack, Vector3 } from 'three';
import { fighters } from './encounter.mjs';
import { beastAnatomy } from './stats.mjs';
import { disciplines } from './disciplines.mjs';

// Angles are in the animal’s frame. Positive pitch bows the head, positive
// roll raises the right wing. GLTFLoader strips Blender's dots from bone names.
const fliers=new Set(['bird','crow','heron','crane','moth','cicada','wasp','bat','ray']);
const horns=new Set(['stag','ram','ibex','bellwether','cairnRam','ironroot','bison','boar']);
const coils=new Set(['eel','prism','snake','adder','worm','lamprey','leech','centipede']);
const claws=new Set(['crab','mantis','choirMantis','scorpion','spider']);
const casters=new Set(['wraith','hexapod','font','reeds','rope','bastion','relic','golem','paired']);
// Measured on low-slung skins. The jamb lizard’s tail alone spans
// several body heights, so even a small turn at its base travels far.
const clearance={
  puddle_face:.51,
  jamb_lizard:.38,rip_current_eel:.28,razorwing_moth:.29,copper_pipe_crawler:.3,
  surf_scraper:.35,shale_pincer:.45,grainshell:.45,choir_cicada:.46,
  rattle_husk:.48,oathstone_boar:.5
};
const up=new Vector3(0,1,0);
const rad=Math.PI/180;

function bind(model,yaw,form,id){
  model.updateMatrixWorld(true);
  const facing=new Quaternion().setFromAxisAngle(up,yaw*rad);
  const bones=[], supports=new Set(), bindings=new Map();
  model.traverse(b=>{
    if(!b.isBone)return;
    bones.push(b);
    // Some chest and shoulder joints also carry the forelegs.
    if(/foot|hoof|leg|thigh|shin|tarsus|walk|paw|pad/i.test(b.name))
      for(let p=b;p?.isBone;p=p.parent)supports.add(p);
  });
  for(const bone of bones){
    if(supports.has(bone))continue;
    const n=bone.name.toLowerCase();
    const pos=bone.getWorldPosition(new Vector3()).applyQuaternion(facing.clone().invert());
    let side=Math.sign(pos.x)||1;
    let part,band;
    if(id==='snuffcap'&&n==='head')part='muzzle';
    else if(id==='ledger_crawler'&&n==='ledger')part='ledger';
    else if(id==='cairn_hound'&&n==='ear1')part='cairnEar';
    else if(id==='shard_tick'&&/^hinges-?1$/.test(n))part='palp';
    else if(id==='glasswood_hart'&&/^crown-?1$/.test(n))part='prism';
    else if(id==='parish_that_walks'&&n==='bell')part='parishBell';
    else if(id==='urn_whisper'&&n==='lid')part='urnLid';
    else if(id==='wall_canticle'&&/^stone-?1$/.test(n)){
      part='choirStone';
      side=n.endsWith('-1')?-1:1;
    }
    else if((id==='resonance_beadle'&&/^crescent-?1$/.test(n))||
            (id==='stone_soprano'&&/^hinge-?1$/.test(n)))part='choirShell';
    else if(id==='cantor_oss'&&n==='eye')part='bellEye';
    else if(id==='finger_mice'&&n==='tail')part='leadMouse';
    else if(id==='furnace_louse'&&n==='mandible1')part='coolingJaw';
    else if(id==='breathless_note'&&n==='curl')part='turnbreathlessnote';
    else if(id==='interval_thief'&&/^iris-?1$/.test(n))part='turnintervalthief';
    else if(id==='tooth_rook'&&/^wing-?1$/.test(n))part='turntoothrook';
    else if(id==='marrow_factor'&&/^jaw-?1$/.test(n))part='turnmarrowfactor';
    else if(id==='pelvis_paladin'&&/^girdle[0-3]$/.test(n))part=/[02]$/.test(n)?'turnpelvispaladin':'innerRing';
    else if(id==='needle_pilgrim'&&/^vane-?1$/.test(n))part='turnneedlepilgrim';
    else if(id==='rope_larva'&&n==='tail')part='turnropelarva';
    else if(id==='vesper_engine'&&n==='wheel')part='turnvesperengine';
    else if(id==='compass_slug'&&n==='tail')part='turncompassslug';
    else if(id==='keel_crawler'&&/^mandible-?1$/.test(n))part='turnkeelcrawler';
    else if(id==='sheet_orderly'&&n==='lamp0')part='turnsheetorderly';
    else if(id==='house_that_cares'&&n==='porch')part='turnhousethatcares';
    else if(id==='drawerling'&&n==='pull')part='turndrawerling';
    else if(id==='folded_registrar'&&n==='leaf3')part='turnfoldedregistrar';
    else if(id==='puddle_face'&&/^eye-?1$/.test(n))part='turnpuddleface';
    else if(id==='river_remembers_backward'&&/^ebb-?1$/.test(n))part='turnriverremembersbackward';
    else if(id==='empty_caravan'&&n==='cart1')part='turnemptycaravan';
    else if(id==='sleeve_crawler'&&n==='breath1')part='turnsleevecrawler';
    else if(id==='ninth_breath_collector'&&/^mask-?1$/.test(n))part='turnninthbreathcollector';
    else if(id==='destination_erased'&&n==='knell10')part='turndestinationerased';
    else if(id==='lung_tax_office'&&/^stack[0-3]$/.test(n))part='turnlungtaxoffice';
    else if(id==='eastmost_penitent'&&n==='point')part='turneastmostpenitent';
    else if(id==='communion_walker'&&/^singer[0-7]$/.test(n))part='turncommunionwalker';
    else if(id==='grave_cap'&&/^lid-?1$/.test(n))part='turngravecap';
    else if(id==='hawser_hand'&&n==='hub')part='turnhawserhand';
    else if(id==='orchard_below'&&/^arbor-?1$/.test(n))part='turnorchardbelow';
    else if(id==='hinge_widow'&&n==='gate')part='turnhingewidow';
    else if(id==='bootlace_leveret'&&/^ear-?1$/.test(n))part='turnbootlaceleveret';
    else if(id==='castfin'&&/^wing-?1$/.test(n))part='turncastfin';
    else if(id==='folio_heron'&&n==='wing1')part='turnfolioheron';
    else if(id==='lanternhind'&&/^ear-?1$/.test(n))part='turnlanternhind';
    else if(id==='anther_barge'&&n==='anther')part='turnantherbarge';
    else if(id==='weir_mother'&&/^fan-?1$/.test(n))part='turnweirmother';
    else if(id==='mortar_lung'&&n==='jaw')part='turnmortarlung';
    else if(id==='chimney_ram'&&/^stack-?1$/.test(n))part='turnchimneyram';
    else if(id==='ladle_bough'&&n==='cup1')part='turnladlebough';
    else if(id==='vowel_eel'&&n==='ray3')part='turnvoweleel';
    else if(id==='vitrifier'&&/^wing-?1$/.test(n))part='turnvitrifier';
    else if(id==='quench_dancer'&&/^wing-?1$/.test(n))part='turnquenchdancer';
    else if(id==='pew_auger'&&/^antenna-?1$/.test(n))part='turnpewauger';
    else if(id==='escapement_nautilus'&&n==='pendulum')part='turnescapementnautilus';
    else if(id==='candlewake_crane'&&/^wing-?1$/.test(n))part='turncandlewakecrane';
    else if(id==='gloam_cricket'&&/^wing-?1$/.test(n))part='turngloamcricket';
    else if(id==='halo_mole'&&n==='halo')part='turnhalomole';
    else if(id==='warp_shrew'&&n==='spindle1')part='turnwarpshrew';
    else if(id==='keelseed'&&/^valve-?1$/.test(n))part='turnkeelseed';
    else if(id==='plummet_ray'&&n==='tail')part='turnplummetray';
    else if(id==='capstan_octopus'&&n==='winch')part='turncapstanoctopus';
    else if(id==='graft_fox'&&/^ear-?1$/.test(n))part='turngraftfox';
    else if(id==='counterpoise_frog'&&n==='stone')part='turncounterpoisefrog';
    else if(id==='marrow_mouse'&&n==='key')part='turnmarrowmouse';
    else if(id==='lintel_sow'&&/^hinge-?1$/.test(n))part='turnlintelsow';
    else if(id==='lichen_back'&&n==='cap0')part='turnlichenback';
    else if(id==='graveheat_matron'&&n==='lid2')part='turngraveheatmatron';
    else if(id==='antlered_cairn'&&/^antler-?1$/.test(n))part='turnantleredcairn';
    else if(id==='widow_in_the_glass'&&/^mirror-?1$/.test(n))part='turnwidowintheglass';
    else if(id==='ribcage_screecher'&&n==='resonance')part='turnribcagescreecher';
    else if(id==='borrowed_spine'&&n==='vertebra5')part='turnborrowedspine';
    else if(id==='ropewalker'&&n==='clapper')part='turnropewalker';
    else if(id==='bell_without_tower'&&n==='crown')part='turnbellwithouttower';
    else if(id==='flint_pelt'&&n==='lid1')part='turnflintpelt';
    else if(id==='barrow_listener'&&n==='pinna')part='turnbarrowlistener';
    else if(id==='command_leech'&&n==='helm')part='turncommandleech';
    else if(id==='charm_mite'&&/^yoke-?1$/.test(n))part='turncharmmite';
    else if(id==='draft_taster'&&n==='valve')part='turndrafttaster';
    else if(id==='crucible_centurion'&&n==='slag')part='turncruciblecenturion';
    else if(id==='splinter_doe'&&n==='ear1')part='turnsplinterdoe';
    else if(id==='reflection_finch'&&n==='tail')part='turnreflectionfinch';
    else if(id==='curtain_listener'&&/^ear-?1$/.test(n))part='turncurtainlistener';
    else if(id==='wheel_porter'&&n==='toll')part='turnwheelporter';
    else if(id==='exhale_rag'&&n==='wisp')part='turnexhalerag';
    else if(id==='salt_compass'&&n==='palm1')part='turnsaltcompass';
    else if(id==='meridian_widow'&&/^arc-?1$/.test(n))part='turnmeridianwidow';
    else if(id==='buoy_corpse'&&/^chain-?1$/.test(n))part='turnbuoycorpse';
    else if(id==='gutter_shuttle'&&n==='drop')part='turnguttershuttle';
    else if(id==='spoutback'&&n==='drop')part='turnspoutback';
    else if(id==='notchbill'&&n==='jaw')part='turnnotchbill';
    else if(id==='clasp_burr'&&n==='burr')part='turnclaspburr';
    else if(id==='pollen_skater'&&/^wing-?1$/.test(n))part='turnpollenskater';
    else if(id==='crucible_pear'&&n==='stalk')part='turncruciblepear';
    else if(n==='head')part='head';
    else if(/^(neck|neck0|nape)$/.test(n))part='neck';
    else if(/^(jaw|lowerbeak|maw|mandible)$/.test(n))part='jaw';
    else if(/^(ear|fang|mandible|jaw|gill|hook)-?1$/.test(n))part='flap';
    else if(fliers.has(form)&&(/^(forewing|wing)(-?1[0]?|l|r)$/.test(n)||
      (form==='ray'&&/^shoulder-?1$/.test(n))||
      (form==='moth'&&/^fan-?10$/.test(n))))part='wing';
    else if(id==='chalice_adder'&&n==='cup')part='chalice';
    else if(id==='cradle_spider'&&n==='sac')part='cradle';
    else if(id==='vigil_stag'&&/^tag([0-9]|1[0-5])$/.test(n)){
      part='tag';
      band=Number(n.slice(3));
    }
    else if(id==='processional_ram'&&/^mantle-?1$/.test(n))part='mantle';
    else if(id==='votive_hound'&&n==='locket')part='locket';
    else if(id==='suture_scorpion'&&/^pincer-?1$/.test(n))part='needle';
    else if(id==='wick_fox'&&/^tail-?1$/.test(n)){
      part='wick';
      side=n.endsWith('-1')?-1:1;
    }
    else if(claws.has(form)&&/^(hingearm|fararm|pincer|(palp|arm|palm)-?1)$/.test(n))part='claw';
    else if(casters.has(form)&&/^(arm|arm[01]0|(arm|shoulder)-?1)$/.test(n))part='arm';
    else if(id==='coral_reeve'&&/^polyp[0-7]$/.test(n)){
      part='polyp';
      band=Number(n.at(-1));
    }
    else if((id==='coral_reeve'||id==='warehouse_one_body')&&n==='lamp')part='focus';
    else if(id==='moonless_netling'&&n==='net3')part='web';
    else if(id==='cantor_in_oak'&&/^wing-?1$/.test(n))part='choir';
    else if(id==='reliquary_beetle'&&/^wing-?1$/.test(n))part='hinge';
    else if(id==='snuffcap'&&n==='bell')part='snuffer';
    else if(id==='knotjaw'&&/^head-?1$/.test(n)){
      part='lateral';
      side=n.endsWith('-1')?-1:1;
    }
    else if(id==='yardling'&&n==='pin')part='pin';
    else if(id==='recess_hound'&&n==='whistle')part='whistle';
    else if(id==='gantry_elk'&&/^antler-?1$/.test(n))part='fork';
    else if(id==='silhouette_press'&&/^feeler-?1$/.test(n))part='feeler';
    else if(id==='shuttleback'&&n==='shuttle')part='spool';
    else if(id==='destination_without_land'&&/^token[0-3]$/.test(n)){
      part='toll';
      band=Number(n.at(-1));
    }
    else if(id==='root_fingerling'&&/^finger[0-4]$/.test(n)){
      part='digit';
      band=Number(n.at(-1));
    }
    else if(id==='urn_moth'&&/^wake-?1$/.test(n))part='plume';
    else if(id==='the_borrowed_saint'&&/^arm-?[1-4]$/.test(n)){
      part='votive';
      band=Number(n.at(-1));
      side=n.startsWith('arm-')?-1:1;
    }
    else if(id==='crypt_assembler'&&/^boom-?1$/.test(n))part='balance';
    else if(id==='choirmaster_without_lungs'&&n==='baton')part='baton';
    else if(form==='prism'&&/^shadow[0-6]$/.test(n)){
      part='shadow';
      band=Number(n.at(-1));
    }
    else if(form==='cocoon'&&/^(arm|brace[234])-?1$/.test(n)){
      // Upper pair, central pair, lower pair, single clasp.
      part='clasp';
      side=n.endsWith('-1')?-1:1;
      band=n.startsWith('arm')?1:({2:0,3:2,4:3})[n[5]];
    }
    else if(form==='mirrorGolem'&&/^mirror-?1$/.test(n)){
      part='shutter';
      side=n.endsWith('-1')?-1:1;
    }
    else if(form==='glassLynx'&&/^mirror-?1$/.test(n))part='mirror';
    else if(/^(halo|bell|chimes|grate|lantern|clapper|spindle|loom|sting|crown)$/.test(n))part='focus';
    else if(/^(tail|tail0|abdomen|gaster)$/.test(n))part='tail';
    else if(/^(tendril|veil|pipe)-?\d+$/.test(n))part='fringe';
    else continue;
    // Conjugate the authored pitch/yaw/roll into the joint's parent space.
    // This keeps a mirrored wing and a forwards-pointing neck independent of
    // Blender bone roll and the mesh’s original angle on the turntable.
    const basis=bone.parent.getWorldQuaternion(new Quaternion()).invert().multiply(facing);
    bindings.set(bone.name+'.quaternion',{part,side,band,rest:bone.quaternion,basis,inverse:basis.clone().invert()});
  }
  return bindings;
}

// Each wave eases into and out of its extremum. Peaks fall on frame 12 of
// 24, with an earlier draw and a delayed rebound for the trailing joints.
function wave(t,start,peak,end){
  if(t<=start||t>=end)return 0;
  const u=t<=peak?(t-start)/(peak-start):(end-t)/(end-peak);
  return u*u*(3-2*u);
}
function motion(name,body,t,{part,side:s,band}){
  const {form,mass}=body;
  const wind=wave(t,0,1/3,.5),hit=wave(t,1/3,.5,2/3);
  const echo=wave(t,.5,2/3,1),breath=.5-.5*Math.cos(2*Math.PI*t);
  let pitch,turn,spread,bite,reach;
  switch(name){
    case 'Guard':
      pitch=(horns.has(form)?18:coils.has(form)?-12:12)+3*breath;
      turn=3*breath;
      spread=-18+4*breath;
      bite=0;
      reach=18+4*breath;
      break;
    case 'Crush':
      // The native lunge supplies travel, footfalls and any leaps. More
      // massive animals put their weight behind a shorter recovery arc.
      pitch=(-10*wind+8*hit-4*echo)*(1+mass*.05);
      turn=(horns.has(form)?3:8)*(wind-hit);
      spread=15*wind-9*hit+5*echo;
      bite=8*wind+3*echo;
      reach=-9*wind+13*hit-4*echo;
      break;
    case 'Dart':
      pitch=(coils.has(form)?1.25:1)*(-16*wind+13*hit-9*echo);
      turn=9*wind-4*echo;
      spread=23*wind-12*hit+8*echo;
      bite=6*wind+22*hit;
      reach=-14*wind+21*hit-7*echo;
      break;
    case 'Sigil':
      pitch=9*wind-24*hit+6*echo;
      turn=-14*wind+10*echo;
      spread=-12*wind+30*hit-5*echo;
      bite=14*hit;
      reach=16*wind+41*hit+14*echo;
      break;
  }
  // A long muzzle cannot bow as far as a raised neck. These animals
  // guard sideways and spit upwards to clear the stone under the jaw.
  if(['crocodile','brassLizard','otter','ferret','stonejaw','lizard','beetle'].includes(form)){
    if(name==='Guard'){turn+=pitch*.72;pitch=-pitch*.3;}
    if(name==='Dart'){pitch-=hit*26;bite*=.6;}
  }
  switch(part){
    case 'muzzle':return [Math.max(-5,Math.min(5,pitch)),turn*.4,0];
    case 'head':return [pitch,turn,turn*.24];
    case 'neck':return [pitch*.48,turn*.5,0];
    case 'jaw':return [bite,0,0];
    case 'flap':return [0,s*(bite*.6+spread*.35),s*spread*.4];
    case 'wing':return [pitch*.25,-s*spread*.5,s*(form==='ray'?Math.abs(spread):spread)];
    case 'claw':return [-reach*.7,-s*reach*.75,s*turn];
    case 'arm':return [-reach,s*turn,s*spread*.65];
    // A downbeat for the choir, a tipping balance in the crypt,
    // then the Saint lifts the eight burial tags in pairs.
    case 'web':return name==='Guard'?[0,3*breath,0]:[0,0,0];
    case 'polyp':{
      if(name!=='Sigil')return [0,0,0];
      // Draw each pair into the central sphere before the pulse.
      const peak=(7+band)/24;
      return [0,0,(band%2?-1:1)*11*wave(t,peak-.20,peak,peak+.20)];
    }
    case 'plume':return [0,s*(name==='Sigil'?12*hit-5*wind:0),0];
    case 'baton':return [name==='Sigil'?28*wave(t,.18,.5,.72):0,0,0];
    case 'balance':return [0,0,name==='Sigil'?14*wave(t,.24,.5,.8):0];
    case 'votive':{
      if(name==='Guard')return [0,0,s*breath*2];
      if(name==='Crush')return [0,0,0];
      const peak=(7+band*2)/24;
      return [0,0,s*12*wave(t,peak-.26,peak,peak+.26)];
    }
    case 'clasp':{
      // The native attack closes the hands around the eclipse. The spell
      // opens each successive pair, leaving the seventh hand to let go last.
      if(name==='Crush')return [0,0,0];
      if(name==='Guard')return [0,-s*breath*3,0];
      const peak=(9+band*2)/24;
      return [0,s*10*wave(t,peak-.25,peak,peak+.25),0];
    }
    case 'shutter':{
      if(name==='Crush')return [0,0,0];
      // Fold across the opening to ward, then focus inwards to cast.
      if(name==='Guard')return [0,-s*(6+breath*2),0];
      return [0,s*(14*hit-5*wind-3*echo),0];
    }
    case 'cradle':return [name==='Dart'?-6*hit:0,0,0];
    case 'chalice':return [name==='Dart'?9*hit:0,0,0];
    case 'tag':{
      if(name!=='Sigil')return [0,0,0];
      const peak=(4+band)/24;
      return [0,0,8*wave(t,peak-.16,peak,peak+.16)];
    }
    case 'mantle':return [0,0,name==='Guard'?s*3.5*breath:0];
    case 'locket':return [name==='Guard'?10*breath:0,0,0];
    case 'needle':return [0,0,name==='Dart'?s*8*hit:0];
    case 'wick':return name==='Sigil'?[8*hit,-s*12*hit,0]:[0,0,0];
    case 'choir':return [0,0,name==='Sigil'?s*8*hit:0];
    case 'hinge':return [0,0,name==='Guard'?s*5*breath:0];
    case 'snuffer':return [0,0,name==='Guard'?4*breath:0];
    case 'lateral':return [0,name==='Sigil'?s*8*hit:0,0];
    case 'pin':return [0,0,name==='Guard'?2*breath:0];
    case 'ledger':return [0,name==='Guard'?4*breath:0,0];
    case 'cairnEar':return [0,0,name==='Guard'?-s*6*breath:0];
    case 'palp':return [0,name==='Guard'?s*5*breath:0,0];
    case 'prism':return [0,0,name==='Sigil'?-s*8*hit:0];
    case 'parishBell':return [name==='Sigil'?8*hit:0,0,0];
    case 'urnLid':return [name==='Sigil'?-8*hit:0,0,0];
    case 'choirStone':return [name==='Sigil'?-s*8*hit:0,0,0];
    case 'choirShell':return [0,0,name==='Sigil'?-s*8*hit:0];
    case 'bellEye':return [0,name==='Sigil'?8*hit:0,0];
    case 'leadMouse':return [0,name==='Guard'?5*breath:0,0];
    case 'coolingJaw':return [0,name==='Guard'?5*breath:0,0];
    case 'turnbreathlessnote':return [name==='Sigil'?8*hit:0,0,0];
    case 'turnintervalthief':return [0,name==='Sigil'?s*8*hit:0,0];
    case 'turntoothrook':return [0,0,name==='Dart'?s*8*hit:0];
    case 'turnmarrowfactor':return [name==='Guard'?s*5*breath:0,0,0];
    case 'innerRing':return [0,name==='Guard'?-6*breath:0,0];
    case 'turnpelvispaladin':return [0,name==='Guard'?6*breath:0,0];
    case 'turnneedlepilgrim':return [0,0,name==='Sigil'?s*8*hit:0];
    case 'turnropelarva':return [0,name==='Guard'?8*breath:0,0];
    case 'turnvesperengine':return [name==='Sigil'?8*hit:0,0,0];
    case 'turncompassslug':return [0,name==='Guard'?8*breath:0,0];
    case 'turnkeelcrawler':return [0,name==='Guard'?s*7*breath:0,0];
    case 'turnsheetorderly':return [0,name==='Guard'?9*breath:0,0];
    case 'turnhousethatcares':return [name==='Sigil'?7*hit:0,0,0];
    case 'turndrawerling':return [0,0,name==='Guard'?8*breath:0];
    case 'turnfoldedregistrar':return [0,name==='Sigil'?(.24/rad)*hit:0,0];
    case 'turnpuddleface':return [0,name==='Sigil'?s*5*hit:0,0];
    case 'turnriverremembersbackward':return [0,name==='Sigil'?s*7*hit:0,0];
    case 'turnemptycaravan':return [0,name==='Guard'?4*breath:0,0];
    case 'turnsleevecrawler':return [0,name==='Dart'?11*hit:0,0];
    case 'turnninthbreathcollector':return [0,name==='Sigil'?s*6*hit:0,0];
    case 'turndestinationerased':return [name==='Sigil'?6*hit:0,0,0];
    case 'turnlungtaxoffice':return [name==='Sigil'?7*hit:0,0,0];
    case 'turneastmostpenitent':return [name==='Guard'?5*breath:0,0,0];
    case 'turncommunionwalker':return [0,name==='Sigil'?7*hit:0,0];
    case 'turngravecap':return [name==='Sigil'?s*6*hit:0,0,0];
    case 'turnhawserhand':return [0,name==='Dart'?15*hit:0,0];
    case 'turnorchardbelow':return [0,name==='Sigil'?s*6*hit:0,0];
    case 'turnhingewidow':return [0,name==='Guard'?6*breath:0,0];
    case 'turnbootlaceleveret':return [0,name==='Guard'?s*5*breath:0,0];
    case 'turncastfin':return [name==='Dart'?s*5*hit:0,0,0];
    case 'turnfolioheron':return [0,name==='Dart'?7*hit:0,0];
    case 'turnlanternhind':return [0,name==='Sigil'?s*7*hit:0,0];
    case 'turnantherbarge':return [name==='Guard'?6*breath:0,0,0];
    case 'turnweirmother':return [0,name==='Dart'?s*6*hit:0,0];
    case 'turnmortarlung':return [name==='Dart'?8*hit:0,0,0];
    case 'turnchimneyram':return [0,name==='Guard'?s*4*breath:0,0];
    case 'turnladlebough':return [0,name==='Guard'?8*breath:0,0];
    case 'turnvoweleel':return [name==='Sigil'?6*hit:0,0,0];
    case 'turnvitrifier':return [0,0,name==='Sigil'?s*7*hit:0];
    case 'turnquenchdancer':return [0,0,name==='Sigil'?s*5*hit:0];
    case 'turnpewauger':return [0,name==='Guard'?s*6*breath:0,0];
    case 'turnescapementnautilus':return [name==='Guard'?8*breath:0,0,0];
    case 'turncandlewakecrane':return [0,0,name==='Dart'?s*6*hit:0];
    case 'turngloamcricket':return [0,0,name==='Guard'?s*4*breath:0];
    case 'turnhalomole':return [0,name==='Guard'?6*breath:0,0];
    case 'turnwarpshrew':return [name==='Guard'?5*breath:0,0,0];
    case 'turnkeelseed':return [0,name==='Guard'?s*6*breath:0,0];
    case 'turnplummetray':return [0,name==='Dart'?9*hit:0,0];
    case 'turncapstanoctopus':return [0,name==='Dart'?8*hit:0,0];
    case 'turngraftfox':return [0,name==='Guard'?s*7*breath:0,0];
    case 'turncounterpoisefrog':return [0,name==='Dart'?5*hit:0,0];
    case 'turnmarrowmouse':return [name==='Guard'?5*breath:0,0,0];
    case 'turnlintelsow':return [0,name==='Guard'?s*6*breath:0,0];
    case 'turnlichenback':return [name==='Dart'?6*hit:0,0,0];
    case 'turngraveheatmatron':return [name==='Guard'?8*breath:0,0,0];
    case 'turnantleredcairn':return [name==='Guard'?s*5*breath:0,0,0];
    case 'turnwidowintheglass':return [0,name==='Dart'?s*9*hit:0,0];
    case 'turnribcagescreecher':return [name==='Dart'?5*hit:0,0,0];
    case 'turnborrowedspine':return [0,name==='Guard'?5*breath:0,0];
    case 'turnropewalker':return [0,0,name==='Sigil'?12*hit:0];
    case 'turnbellwithouttower':return [0,name==='Sigil'?6*hit:0,0];
    case 'turnflintpelt':return [name==='Guard'?5*breath:0,0,0];
    case 'turnbarrowlistener':return [0,name==='Guard'?6*breath:0,0];
    case 'turncommandleech':return [0,name==='Guard'?3*breath:0,0];
    case 'turncharmmite':return [0,name==='Guard'?s*6*breath:0,0];
    case 'turndrafttaster':return [0,name==='Guard'?5*breath:0,0];
    case 'turncruciblecenturion':return [0,0,name==='Guard'?6*breath:0];
    case 'turnsplinterdoe':return [0,name==='Sigil'?6*hit:0,0];
    case 'turnreflectionfinch':return [0,name==='Dart'?6*hit:0,0];
    case 'turncurtainlistener':return [0,name==='Guard'?s*8*breath:0,0];
    case 'turnwheelporter':return [0,name==='Guard'?5*breath:0,0];
    case 'turnexhalerag':return [0,0,name==='Sigil'?7*hit:0];
    case 'turnsaltcompass':return [0,name==='Sigil'?5*hit:0,0];
    case 'turnmeridianwidow':return [0,0,name==='Sigil'?s*8*hit:0];
    case 'turnbuoycorpse':return [0,name==='Sigil'?s*7*hit:0,0];
    case 'turnguttershuttle':return [0,name==='Dart'?5*hit:0,0];
    case 'turnspoutback':return [0,name==='Dart'?5*hit:0,0];
    case 'turnnotchbill':return [name==='Dart'?9*hit:0,0,0];
    case 'turnclaspburr':return [0,0,name==='Guard'?8*breath:0];
    case 'turnpollenskater':return [0,name==='Guard'?s*8*breath:0,0];
    case 'turncruciblepear':return [0,name==='Guard'?6*breath:0,0];
    case 'whistle':return [0,0,name==='Guard'?8*breath:0];
    case 'fork':return [0,0,name==='Sigil'?s*7*hit:0];
    // The four support arms and the two grips stay planted while the
    // feelers fold over the mouth. The shuttle rotates around its axle.
    case 'feeler':return [0,0,name==='Dart'?s*8*hit:0];
    case 'spool':return [name==='Dart'?9*hit:0,0,0];
    case 'toll':{
      if(name!=='Sigil')return [0,0,0];
      // Quarter-second envelopes keep the four pendants inside the arch.
      const peak=(9+2*band)/24;
      return [0,8*wave(t,peak-.25,peak,peak+.25),0];
    }
    case 'digit':{
      if(name!=='Dart')return [0,0,0];
      const peak=(8+2*band)/24;
      return [8*wave(t,peak-.25,peak,peak+.25),0,0];
    }
    case 'mirror':return [0,0,name==='Sigil'?s*(9*hit-4*wind):0];
    case 'shadow':{
      // Keep the original lunge intact. For Sigil a ripple travels from
      // the first window to the last, crossing the centre at contact.
      if(name==='Crush')return [0,0,0];
      if(name==='Guard')return [0,0,breath*(band%2?-3:3)];
      const peak=.25+band/12;
      return [0,0,(band%2?-1:1)*36*wave(t,peak-.23,peak,peak+.23)];
    }
    case 'focus':return [-pitch*.6,spread,turn];
    case 'tail':return [0,turn*.6,0];
    case 'fringe':return [pitch*.3,turn,-s*spread*.5];
  }
}

// All 24 arches carry legs. As the rear reliquary swivels, undo that turn
// at both hip sockets so the last pair of feet stays planted.
function millipedeGuard(model){
  const tail=model.getObjectByName('Tail');
  const hips=tail.children.filter(b=>b.isBone);
  const localUp=up.clone().applyQuaternion(tail.getWorldQuaternion(new Quaternion()).invert());
  const times=Array.from({length:49},(_,i)=>i/48);
  const turns=times.map(t=>new Quaternion().setFromAxisAngle(localUp,3*rad*(1-Math.cos(2*Math.PI*t))));
  const rotations=turns.flatMap(q=>tail.quaternion.clone().multiply(q).toArray());
  const tracks=[new QuaternionKeyframeTrack('Tail.quaternion',times,rotations)];
  for(const hip of hips){
    const positions=[],poses=[];
    for(const turn of turns){
      const undo=turn.clone().invert();
      positions.push(...hip.position.clone().applyQuaternion(undo).toArray());
      poses.push(...undo.multiply(hip.quaternion).toArray());
    }
    tracks.push(new VectorKeyframeTrack(hip.name+'.position',times,positions),
      new QuaternionKeyframeTrack(hip.name+'.quaternion',times,poses));
  }
  return new AnimationClip('Guard',1,tracks);
}

export function beastArts(id,model,clips){
  const body=beastAnatomy(id);
  if(!body)return [];
  const spec=fighters[id];
  const idle=AnimationClip.findByName(clips,'Idle'),attack=AnimationClip.findByName(clips,'Attack');
  const bindings=bind(model,spec.yaw??0,body.form,id);
  const skills=disciplines(id),names=['Crush','Guard'];
  if(skills.includes('ranged'))names.push('Dart');
  if(skills.includes('magic'))names.push('Sigil');
  const x=new Vector3(1,0,0),z=new Vector3(0,0,1);
  const q=new Quaternion(),axis=new Quaternion();
  return names.map(name=>{
    if(id==='reliquary_millipede'&&name==='Guard')return millipedeGuard(model);
    const crush=name==='Crush',source=crush?attack:idle;
    const contact=spec.impact;
    const angle=rad*(clearance[id]??1);
    const tracks=[];
    const normalize=t=>t<=contact ? .5*t/contact : .5+.5*(t-contact)/(attack.duration-contact);
    for(const track of source.tracks){
      const b=bindings.get(track.name);
      if(!b&&!crush)continue;
      // Retain every source key, including discontinuities on visibility
      // controls. Only split the timeline around the actual contact frame.
      if(!b){
        const copy=track.clone();
        copy.times=track.times.map(normalize);
        tracks.push(copy);
        continue;
      }
      const times=new Set(Array.from({length:25},(_,i)=>Math.fround(i/24)));
      if(crush)for(const t of track.times)times.add(Math.fround(normalize(t)));
      const keys=Array.from(times).sort((a,b)=>a-b);
      const poses=[],sample=track.createInterpolant();
      for(const t of keys){
        const t0=crush?(t<=.5?t*2*contact:contact+(t-.5)*2*(attack.duration-contact)):0;
        let [pitch,turn,roll]=motion(name,body,t,b);
        // The flat mask sweeps across the water without dipping through it.
        if(id==='puddle_face'){turn+=pitch;pitch=roll=0;}
        q.setFromAxisAngle(up,turn*angle).multiply(axis.setFromAxisAngle(x,pitch*angle))
          .multiply(axis.setFromAxisAngle(z,roll*angle)).premultiply(b.basis).multiply(b.inverse)
          .multiply(crush?axis.fromArray(sample.evaluate(t0)):b.rest).normalize().toArray(poses,poses.length);
      }
      tracks.push(new QuaternionKeyframeTrack(track.name,keys,poses));
    }
    return new AnimationClip(name,1,tracks);
  });
}
