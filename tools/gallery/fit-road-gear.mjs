// Measure a stud on a fully weighted vertex. A costume piece can turn with
// a single bone only when the garment under its fastening does the same.
import {readFile,writeFile} from 'node:fs/promises';
import {readActor,T} from './socket-body.mjs';
import {fighters} from '../../site/fight/encounter.mjs';
import {beastAnatomy} from '../../site/fight/stats.mjs';
import {fittings} from '../../site/fight/gear.mjs';
const [production,...only]=process.argv.slice(2);
if(!production)throw Error('Pass the actor-production directory, optionally followed by actor IDs or --all');
const out=new URL('../../site/fight/road-sockets.json',import.meta.url);
const existing=JSON.parse(await readFile(out,'utf8'));
const pair=stem=>[-1,1].map(s=>stem.replace('#',s));
const arms=(a,b)=>[pair(a),pair(b)];
// Names here are the names after GLTFLoader sanitizes Blender punctuation.
// A vacant sleeve can carry a moth. It cannot wear a wrist seal.
const rigging={
  // The Sweeper's two shoulder knots share the chest. A single brooch
  // fastens the left braid, while both waxed gloves carry their own cuffs.
  pause_inquisitor:[['Chest'],pair('Hand#')],
  vow_sweeper:[['Chest'],pair('Hand#')],
  // The knots and listening shells swing independently over Nerin’s sleeves.
  nerin_quay_diver_missing_toll:[pair('Net#'),pair('Forearm#')],
  // Sethra's layered pauldrons move independently of both upper arms.
  sethra_flux:arms('Epaulette#','Forearm#'),
  halon_breck:arms('Arm#','Cuff#'),
  vessa_spurway:arms('Arm#','Sleeve#'),
  kiln_thrall:arms('Arm#','Arm#Lower'),
  drowned_deacon:arms('Arm#','Fore#'),
  mira_croft:[['Arm-1'],['Forearm-1']],
  fenn_kiver:[['Arm-1'],['Forearm-1']],
  una_dorr:[['Spine'],['Hand-1']],
  bess_arn:[['Arm1'],['Forearm1']],
  eris_holt:[['Arm1'],['Forearm1']],
  // Dorra bears the pair on her two leading hands. Nett's trained sleeves
  // have their own suspensions above the hidden upper arms.
  dorra_clack:[['Knuckled_limb_2','Knuckled_limb_4'],['Wrist_2','Wrist_4']],
  nett_ower:arms('Elevated_shoulder#','Forearm#'),
  // Uma's raised veil covers both sleeves. Its upper rails and her grasping
  // gloves are the outside surfaces. Wenna carries a bundle over one side.
  wenna_slip:[['Arm-1'],['Forearm-1']],
  uma_sallow:arms('Veil_spar#','Hand#'),
  jeth_bow:arms('Boiler_sleeve#proximal','Boiler_sleeve#distal'),
  sera_tillow:[['Shepherd_sleeve0','Shepherd_sleeve1'],['Shepherd_sleeve0Lower','Shepherd_sleeve1Lower']],
  orven_tack:arms('Wrist_drapery#proximal','Beating_arm#distal'),
  mila_thrum:arms('Loom_sleeve#proximal','Loom_sleeve#distal'),
  hesta_moor:[['Vacant_sleeve','Shared_sleeveproximal'],['Single_writing_armdistal']],
  bodil_knell:arms('Sleeve#','Forearm#'),
  davo_keel:arms('Saltwork_sleeve#proximal','Saltwork_sleeve#distal'),
  irin_baleen:arms('Carrier_sleeve#proximal','Bucket_wrist#proximal'),
  cella_under:arms('Bearing_arm_#','Bearing_arm_#Lower'),
  marshlight_midwife:[['arm00','arm10'],['arm02','arm12']],
  the_unentered:[['arm00','arm10'],['arm01','arm11']],
  teth_varo:[['Lshoulder','Rshoulder'],['Lforearm','Rforearm']],
  deacon_halix_bell_of_noon:[['upperL','upperR'],['forearmL','forearmR']],
  mother_nacre_open_rib:[['Lhighbase','Rhighbase'],['Lhighdistal','Rhighdistal']],
  canoness_vael_kindly_knife:[['upperL','upperR'],['forearmL','forearmR']],
  orderless_pikeman:[['upper_armL','upper_armR'],['forearmL','forearmR']],
  'vesper-cant':[['armL','armR'],['forearmL','forearmR']],
};
const seams={
  corin_wyre:{Head:[-.0083,.2513,.2899]},
  aster_coldbed:{Head:[-.0299,.3146,.2998]},
  hester_morrel:{Head:[.0306,-.0363,.4874]},
  emmie_hobnail:{Head:[.0452,.2213,.3378]},
  cormac_muirfin:{Head:[-.0082,.1546,.0231]},
  ruth_sandlace:{Head:[-.0009,.4445,.0131]},
  elsin_cresset:{Head:[.0057,.3073,.1192],Forearm1:[.1547,.1097,.3237],"Forearm-1":[-.0512,-.1141,.3464]},
  nim_tremain:{Head:[-.0098,.3797,.1002]},
  cantor_spite:{Head:[-.0002,-.0262,.3037]},
  enid_cosh:{Head:[-.025,.2666,.2114]},
  verret_the_slim:{Head:[.0005,.3293,.089]},
  ansel_pry:{Head:[.0002,.2576,.4002]},
  rowan_glass:{Head:[-.0284,.3388,.2433]},
  janna_gooden:{Head:[.0051,.1444,.1505]},
  yevra_glass:{Head:[-.0146,.1534,.4357]},
  asta_splice:{Head:[.1242,.345,.3694]},
  yorn_brisk:{Head:[-.0092,.3807,.1835],Forearm1:[.0126,.1436,-.0496]},
  odinel_vossik:{Head:[0,.0317,.3572]},
  tella_pave:{Head:[.0386,.1822,.2953],'Forearm-1':[.0928,.0213,.2858]},
  githa_sway:{Head:[.0558,.3773,.1843]},
  taro_glen:{Head:[.1416,.356,.299]},
  tammie_bolt:{Forearm1:[.389,.0409,.3544]},
  innis_dove:{Head:[.0197,.3642,.4078],'Forearm-1':[-.0889,-.0701,.2432],Forearm1:[.0823,-.0897,.1564]},
  davy_ettle:{Arm1:[.1199,.2034,.2041]},
  rinna_cowl:{Head:[-.0073,.3097,.2065]},
  hilde_briar:{Head:[.0162,.2878,.3161]},
  pippa_valeglass:{Head:[.0272,.322,.0947]},
  jannic_bore:{Head:[.0233,.3868,-.1045],Forearm1:[.0171,.2748,.4071],'Forearm-1':[-.1046,.2635,.396]},
  gannet_olvey:{Head:[.0021,-.063,.3308],Arm1:[.1395,.1408,.2446],'Arm-1':[-.0943,.1544,.2805],Forearm1:[-.032,-.0793,.4548],'Forearm-1':[-.0638,.0998,.319]},
  garn_of_the_quench:{Head:[-.0002,.1615,.3287]},
  dissy_elder:{Head:[.0175,.4136,.3413],Forearm1:[-.047,-.144,.4861]},
  rozel_hook:{Head:[0,.3889,.2828]},
  clem_arbour:{Head:[.0023,.3416,.1253]},
  drex_vanta:{Head:[.0005,.054,.3265]},
  zella_krait:{Head:[.0621,-.0987,.2168]},
  iva_suttle:{Head:[-.0467,.1517,.2153]},
  idra_keat:{Head:[.1386,.3306,.2275]},
  olo_bestwick:{Head:[-.0017,.4891,.0014]},
  alwynn_rusk:{Arm1:[.0951,.3155,.1415],'Arm-1':[-.1998,.1524,.337],'Forearm-1':[-.1682,-.1221,.4445]},
  roderick_guile:{Forearm1:[.3423,.005,.23]},
  // Pin the canary above the cracked bill and keep the seals on the lace cuffs.
  eckel_tyne:{Head:[.0269,.3285,.1432]},
  polly_chimewell:{
    Head:[.0357,.3082,.21],Arm1:[-.037,.2961,.2164],'Arm-1':[-.1144,.1485,.4422],
    Forearm1:[.2737,-.0931,.013],'Forearm-1':[.052,-.0604,.2896]
  },
  fenn_docket:{Head:[0,.1218,.3253]},
  hobbis_wax:{Head:[-.0031,.0402,.3271]},
  orxa_null:{Head:[.0963,.0756,.1935]},
  sable_trine:{Head:[-.0078,.2943,.2592]},
  iskar_fettle:{Head:[.001,.4723,.1489]},
  pavel_keat:{Head:[-.0443,.2647,.3609]},
  yule_appen:{Head:[.0153,.3708,.1379]},
  ronnet_try:{Head:[-.0022,.1546,.2834]},
  amon_pleat:{Head:[-.0004,.4094,.3427]},
  altan_beech:{Head:[.0022,.4322,-.0177]},
  len_hodges:{Head:[-.0091,.3619,.309]},
  bolette_venn:{Head:[-.002,.2748,.245]},
  willow_quay:{Head:[.0003,.0095,.3281]},
  // The cap sits between two silk pins that move above the brim.
  // Center the brooch on the hairline, above the goggles.
  // Use the bronze base of the forehead ornament.
  vira_axil:{Head:[.0044,.1285,.2354]},
  bardel_pith:{Head:[0,.4374,.1519]},
  linny_ternock:{Head:[-.0663,.3823,.3037]},
  // Keep the clasp on the top braid, above the glowing vows.
  prior_cord:{Arm1:[-.0582,.1775,.2418]},
  // Anchor under the loose tuft of lichen, on the ash rib.
  nerve_gardener:{Arm1:[.3423,.3474,-.0833]},
  // Pin the sleeve into the leather beside the cinder lining.
  hollow_smelter:{Forearm1:[.139,-.1041,.4823]},
  // Fasten the handle at the crown of the weave, above both drawstrings.
  wicker_child:{Head:[-.1582,.4167,-.0997]},
  // The brow fastening sits on the skull, clear of the Drifter’s bronze nimbus.
  vestry_drifter:{Head:[.3198,.1365,.3211]},
  nerin_quay_diver_missing_toll:{'Net-1':[.1133,.2409,.4108],Net1:[-.173,.1089,.4271]},
  // Seat the brow clip on the gilt upper rim, clear of both lenses.
  meret_spall_night_engineer:{Head:[.228,.434,.329]},
  // Use the central brow mount instead of a thin spur of coral.
  lantern_gilled_raider:{Head:[-.0286,.1341,.380]},
  // Clear all four clay seals as the mirror folds against the cowl.
  sealed_mirror_bearer:{Head:[0,.5,.27]},
  // Mount above the helmet rim so both wax eye seals remain visible.
  wax_seal_archer:{Head:[0,.5,-.05]},
  sethra_flux:{'Epaulette-1':[-.03,-.237,.476],Epaulette1:[.004,-.246,.446]},
  belda_strake:{Head:[.307,.155,.403]},
  stellan_kay:{Head:[.355,.427,.173]},
  nyx_vey:{Head:[.13,.313,.187]},
  // Fasten the stud to the first silver tick clockwise from the halo split.
  prince_thirteen_throats:{Head:[.176,.421,.48]},
  merrit_knoxall:{Head:[.34,.48,.08]},
  ludo_quay:{Head:[.081,.146,.325]},
  elior_thimble:{Head:[.173,.475,.135]},
  orven_tack:{Head:[.267,.47,.12]},
  nett_ower:{Head:[-.115,.427,.174]},
  pal_aster:{Head:[.136,.481,.118]},
  jeth_bow:{Head:[.126,.482,.123]},
  irin_baleen:{Head:[.176,.491,.066]},
  eska_rill:{Visor:[.161,.214,.485]},
  cor_rindle:{Head:[.219,.288,.249]},
 bel_surn:{Head:[-.19,.15,.15]},
  // Fasten the pin to the combed lock above Amos’s temple, clear of the outer flyaway.
  amos_bracken:{Head:[.181,.286,.239]},
  dilan_mire:{Arm1:[-.17,.39,.11],Forearm1:[.10,-.33,.01]},
  kiln_thrall:{'Arm-1Lower':[-.14,-.39,.49]},
  bodil_knell:{Head:[.214,-.248,.281],'Forearm-1':[-.12,.50,.41],Forearm1:[.25,.50,.47]},
  brami_dove:{Arm1:[-.18,.46,.01],'Forearm-1':[-.02,-.21,.12]},
  iben_rusk:{Forearm1:[-.02,-.33,.28]},
  jori_wale:{Head:[.107,.474,.172],Arm1:[-.20,.26,.23]},
  juna_hem:{Arm1:[-.32,.34,.15],Forearm1:[-.37,.35,.47]},
  pavo_silt:{Arm1:[-.37,.37,.02],Forearm1:[-.01,-.18,.17]},
  rik_vial:{'Forearm-1':[.40,.20,.45]},
  sera_tillow:{Shepherd_sleeve1:[.24,.18,.30],Shepherd_sleeve1Lower:[.33,-.07,.32]},
  solvi_reel:{'Arm-1':[.27,-.24,.47]}
};
const Y=new T.Vector3(0,1,0),round=x=>Number(x.toFixed(6));
function measure(id,spec,scene){
 const [shoulders,wrists]=rigging[id]??arms('Arm#','Forearm#');
 const head=({smoke_notary:'Flue',cracked_acolyte:'Hood1',istel_hake:'Hood',eska_rill:'Visor','vesper-cant':'head',drowned_deacon:'Halo',veksa_nine_masks:'Mask8',halon_breck:'Ear1',vessa_spurway:'Ear1'})[id]??'Head';
 const headings={head:[head],shoulders,wrists};
 const yaw=(spec.yaw??0)*Math.PI/180;
 let index=0;
 const byBone=new Map(Object.values(headings).flat().map(k=>[k,[]]));
 const bounds=new T.Box3(),screen=new Map();
 const coords=[];
 scene.traverseVisible(mesh=>{
  if(!mesh.isSkinnedMesh)return;
  const {position,skinWeight,skinIndex}=mesh.geometry.attributes;
  const v=new T.Vector3();
  for(let i=0;i<position.count;i++){
   v.fromBufferAttribute(position,i).applyMatrix4(mesh.matrixWorld).applyAxisAngle(Y,-yaw);
   bounds.expandByPoint(v);
   const point={x:v.x,y:v.y,z:v.z,i,index};
   coords.push(point);
   if(skinWeight.getX(i)>.99999)byBone.get(mesh.skeleton.bones[skinIndex.getX(i)].name)?.push(point);
  }
  index++;
 });
 const height=bounds.max.y-bounds.min.y;
 // A small depth buffer rejects pins buried behind a collar or a tray.
 const unit=height/128;
 for(const pt of coords){
  const tile=Math.round(pt.x/unit)*4096+Math.round(pt.y/unit);
  pt.tile=tile;
  if(!screen.has(tile)||screen.get(tile)<pt.z)screen.set(tile,pt.z);
 }
 const sockets={},used=[];
 for(const [slot,names] of Object.entries(headings)){
  const hat=slot==='head',arm=slot==='shoulders';
  sockets[slot]=names.map(name=>{
   const points=byBone.get(name);
   if(!points?.length)throw Error(id+' has no rigid surface on '+name);
   const box=new T.Box3();
   for(const v of points)box.expandByPoint(v);
   const span=box.getSize(new T.Vector3()),center=box.getCenter(new T.Vector3());
   const side=hat?1:Math.sign(center.x-bounds.getCenter(new T.Vector3()).x)||1;
   const radius=height*(hat ? .036:arm ? .045:.031)*(id==='cella_under'?1.35 : 1);
   const target=center.clone();
   target.x+=span.x*(hat ? .359:arm ? .265:.155)*side;
   target.y+=span.y*(hat ? .411:arm ? .232:-.076);
   const direction=(hat ? .52:arm ? .49:.33)*side;
   const slope=hat ? .545:arm ? .21:.095;
   // The draped forequarters, kettle and parcels need individual clearance.
   if(id==='dorra_clack'&&arm)target.y=center.y-span.y*.19;
   if(id==='deni_hush'&&name==='Forearm1')target.x=center.x+span.x*.55;
   if(['fara_winn','sera_tillow'].includes(id)&&hat)target.y=center.y+span.y*.61;
   // Curated as fractions of the rigid garment bounds so revised exports
   // can be measured without depending on Blender vertex or primitive order.
   const aim=seams[id]?.[name];
   if(aim){
    const raw=new T.Box3();
    for(const {x,y,z} of points)raw.expandByPoint(new T.Vector3(x,y,z).applyAxisAngle(Y,yaw));
    raw.getCenter(target).add(new T.Vector3(...aim).multiply(raw.getSize(new T.Vector3()))).applyAxisAngle(Y,-yaw);
   }
   let best=-Infinity,anchor;
   for(const v of points){
    const x=(v.x-target.x)/radius,y=(v.y-target.y)/radius,z=(v.z-target.z)/radius;
    const score=aim?-(x*x+y*y+z*z):z+direction*x+slope*y-.59*x*x-.77*y*y;
    if(score<=best)continue;
    if(aim){best=score;anchor=v;continue;}
    let penalty=0;
    for(const prior of used){
     const distance=Math.hypot(v.x-prior.x,v.y-prior.y);
     // Bent elbows often put a sleeve and a cuff on the same projected
     // point. Prefer a real gap even when the arm folds towards the camera.
     const distance3d=Math.hypot(v.x-prior.x,v.y-prior.y,v.z-prior.z);
     penalty+=Math.max(0,1.15-distance3d/(radius+prior.radius))*70;
     penalty+=Math.max(0,1.31-distance/(radius+prior.radius))*4;
    }
    for(const dx of [-2,0,2])for(const dy of [-2,0,2]){
     const cover=screen.get(v.tile+4096*dx+dy);
     if(cover!==undefined)penalty+=Math.min(.67,Math.max(0,(cover-v.z)/radius-.18));
    }
    if(score-penalty>best){best=score-penalty;anchor=v;}
   }
   const {x,y,z,index,i}=anchor;
   used.push({x,y,z,radius});
   const pos=new T.Vector3(x,y,z).applyAxisAngle(Y,yaw);
   return [name,...pos.toArray().map(round),round(radius),round(yaw+direction),slope,index,i];
  });
 }
 // The preview includes both badges even when one hand holds an extended prop.
 const box=new T.Box3();
 for(const {x,y,z} of used)box.expandByPoint(new T.Vector3(x,y,z));
 box.max.y+=height*(id==='veksa_nine_masks' ? .28 : .104);
 box.min.y-=height*.108;
 const size=box.getSize(new T.Vector3());
 const span=Math.max(size.y,size.x+height*.17,height*.512);
 const center=box.getCenter(new T.Vector3()).applyAxisAngle(Y,yaw);
 return {name:spec.name,region:spec.region??'Graven March',center:center.toArray().map(round),span:round(span),yaw:round(yaw),sockets};
}
const road={};
for(const [id,spec] of Object.entries(fighters).sort(([a],[b])=>a.localeCompare(b))){
 if(beastAnatomy(id)||(fittings.has(id)&&!fittings.get(id).sockets))continue;
 const prev=existing[id];
 const same=prev&&spec.sha256&&spec.sha256===prev.digest&&prev.name===spec.name&&
   prev.yaw===round((spec.yaw??0)*Math.PI/180)&&prev.region===(spec.region??'Graven March');
 if(same&&!only.includes('--all')&&!only.includes(id)){
  road[id]=existing[id];continue;
 }
 const {scene,hash}=await readActor(id,spec,production);
 road[id]={digest:hash,...measure(id,spec,scene)};
 console.log(id,road[id].span);
}
await writeFile(out,'{\n'+Object.entries(road).map(([k,v])=>'  '+JSON.stringify(k)+': '+JSON.stringify(v)).join(',\n')+'\n}\n');
console.log(Object.keys(road).length+' travelling wardrobes');
