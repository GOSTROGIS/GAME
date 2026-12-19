// Run with ACTOR_REVIEW_BROWSER=/usr/bin/chromium node tools/gallery/check-beast-variants.mjs [model.glb ...]
// Set BEAST_PROOF to a directory to save contact sheets from the WebGL frames.
import { readFile, mkdir } from 'node:fs/promises';
import { basename, dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
import sharp from 'sharp';
import { chromium } from 'playwright';
import { createServer } from 'vite';
import { beastRegions } from '../../site/fight/beast-variants.mjs';

const root = fileURLToPath(new URL('../../', import.meta.url));
const data = async path => JSON.parse(await readFile(resolve(root,'packages/content',path),'utf8'));
const atlas = await data('manifests/sable-reach.atlas-runtime.json');
const march = await data('src/march-roster.json');
const frontier = await data('src/frontier-bestiary.json');
const ids = new Set(beastRegions.map(x => x.id));
assert.equal(ids.size,beastRegions.length);
for (const region of [...atlas.territories,...atlas.sites].map(x=>x.name)
  .concat([...march.enemies,...frontier].map(x=>x.region))) {
  assert.ok(ids.has(region),'Missing coat for '+region);
}

const files = process.argv.slice(2);
if (!files.length) files.push(resolve(root,'site/fight/assets/knucklelatch.glb'));
const proof = process.env.BEAST_PROOF;
if (proof) await mkdir(proof,{recursive:true});
const source = await readFile(resolve(root,'site/fight/beast-variants.mjs'));
let model;
const server = await createServer({
  root:resolve(root,'apps/client'),configFile:false,logLevel:'error',
  server:{ host:'127.0.0.1',port:0,hmr:false },
  plugins:[{
    name:'beast-proof',
    configureServer(vite) {
      vite.middlewares.use((req,res,next) => {
        if (req.url==='/proof.html') {
          res.setHeader('Content-Type','text/html');
          res.end('<!doctype html><link rel="icon" href="data:,"><canvas></canvas>');
        } else if (req.url==='/coat.mjs') {
          res.setHeader('Content-Type','text/javascript');
          res.end(source);
        } else if (req.url==='/model.glb') {
          res.setHeader('Content-Type','model/gltf-binary');
          res.setHeader('Cache-Control','no-store');
          res.end(model);
        } else next();
      });
    },
  }],
});
let browser;
try {
  await server.listen();
  browser = await chromium.launch({
    executablePath:process.env.ACTOR_REVIEW_BROWSER||undefined,
    args:['--use-angle=swiftshader','--enable-unsafe-swiftshader'],
  });
  const page = await browser.newPage();
  const errors = [];
  page.on('console',m=>{if(m.type()==='error') errors.push(m.text());});
  page.on('pageerror',e=>errors.push(e.message));
  for (const file of files) {
    model = await readFile(file);
    await page.goto(new URL('proof.html',server.resolvedUrls.local[0]).href);
    const name = basename(file)==='model.glb' ? basename(dirname(file)) : basename(file,'.glb');
    const result = await page.evaluate(async ({save,name}) => {
      const T = await import('/node_modules/three/build/three.module.js');
      const { GLTFLoader } = await import('/node_modules/three/examples/jsm/loaders/GLTFLoader.js');
      const { applyBeastVariant: apply, beastRegions, beastTiers } = await import('/coat.mjs');
      const { scene:model, animations } = await new GLTFLoader().loadAsync('/model.glb');
      const renderer = new T.WebGLRenderer({canvas:document.querySelector('canvas'),antialias:true});
      renderer.toneMapping = T.ACESFilmicToneMapping;
      const size = save ? 320 : 168;
      renderer.setSize(size,size);
      const gl = renderer.getContext();
      const studio = new T.Scene();
      studio.background = new T.Color(0x161d21);
      studio.add(model,new T.HemisphereLight(0xe0ebff,0x51443a,1.1));
      for (const [rgb,power,x,y,z] of [[0xffdfb7,2.7,-2,3,4],[0xa6caed,1.8,3,2,-2],[0xeab291,.65,-2,.2,-3]]) {
        const light = new T.DirectionalLight(rgb,power);
        light.position.set(x,y,z);
        studio.add(light);
      }
      const box = new T.Box3().setFromObject(model,true);
      const center = box.getCenter(new T.Vector3());
      const dims = box.getSize(new T.Vector3());
      const r = Math.max(dims.x,dims.y,dims.z)*.58;
      const camera = new T.OrthographicCamera(-r,r,r,-r,r*.01,r*10);
      camera.position.copy(center).add(new T.Vector3(.4,.4,1).multiplyScalar(r*3));
      camera.lookAt(center);
      const originals = new Map();
      model.traverse(o=>{if(o.isMesh) originals.set(o,o.material);});
      const cues = {
        armistice_giant:['Dead gold','Faded armistice linen','Gilt thread','Untwisted flax','Red binding'],
        heel_crab:['Oldest step','Chalk','Tarsal pit','Marrow','Black socket','Lashing'],
        hymn_eel:['Tarnished aureole','Mother of pearl','Gullet','Psallite','Plainsong'],
        stonejaw_vixen:['Basalt iris','Inlaid quartz','Flint tooth','Coal socket','Damp nose','Stone dust'],
        rime_ferret:['Meltwater','Snowsky','Ice edge','Marrow core','Glacial bone','Cornea','Quartz','Nostril','Gorge','Brown iris'],
        prism_larva:['Prism shadow','Prism glint','Prism pane 0','Prism pane 1','Prism pane 2','Prism pane 3','Prism pane 4','Prism pane 5','Prism pane 6','Prism bloom 0','Prism bloom 1','Prism bloom 2','Prism bloom 3','Prism bloom 4','Prism bloom 5','Prism bloom 6'],
        sapmirror_lynx:['Living amber','Candle eye','Sap pearl','Obsidian centre','Gold thread'],
        ironroot_auroch:['Furnace','Hot sap','Black glass','Furrow'],
        warm_cairn_ram:['Pilgrim road','Gold fault','Basalt kerb','Wayside ember','Amber iris','Eye glint','Obsidian','Eyeline'],
        bog_charm_tender:['Bog glass','Burnished rim','Mire glint','Wick eyes','Sedge knot','Old brass'],
        choirmaster_without_lungs:['Hood lining','Verger bronze','Clapper','Violet breath','Singing rim','Marrow chime'],
        crypt_assembler:['Ivory','Bone letter','Socket','Ossuary fire'],
        the_borrowed_saint:['Hollow socket','Flecks of brass','Missing names','Mourning cord','Candlelight'],
        saint_of_closed_mirrors:['Smoked glass','White glint','Tarnished mounts','Dark backing','Lost horizon'],
        moonless_netling:['Shadow knot','Blue chest light','Fish glass','Pupil','Flax'],
        coral_reeve:['Dissenter','Verdict','Ocean glass','Conch','Throat'],
        urn_moth:['Bronze wire','Soot depth','Milk glass','Trail light'],
        last_outrider:['Night coat','Cannon smoke','Spent hoof','Chime brass','Bell wire','Time scale'],
        nave_resonator:['Bronze threads','Deep liner','Amethyst arc','Live filaments'],
        root_fingerling:['Amber sap','Field mushrooms','Heartwood'],
        gutter_double:['Rain silver','Drain water','Mouth of air','Basin film'],
        warehouse_one_body:['Ironwood','Tarnished fittings','Cobalt prisms','Drawer depths','Witchlight'],
        upstream_widow:['Silver skull','The mouth','Backwash','Blue air'],
        culvert_bishop:['Skyless water','Cold scar','Falling bead','Pipe scales','Hollow'],
        keeper_beneath_grate:['Lost brass','Key glow','Sluice bolts','Grate'],
        direction_eater:['Brine drops','Eroded dentine','Lodestone'],
        destination_without_land:['Ague veins','Sunk silver','Great toll','Hollow salt'],
        captain_under_keel:['Green keel','Rimed edge','Sea glass','Fogged eye','Tooth','Wreck skin'],
        fleet_one_shadow:['Black caulking','Deadlights','Scoured iron','Ghostwake','Hawser'],
        gantry_elk:['Glass eye','Pitch','Gleam','Wrack fruit'],
        silhouette_press:['Sea mist','Wrought bronze','Gilt relief','Nacre','Iris'],
        shuttleback:['Glass shuttle','Weft','Flax','Walnut','Bridle','Ember iris','Pupil','Jet','Spark','Pegs','Oil','Talons','Red stitch','Blue stitch'],
        sleet_tusker:['Hollow ice','Blue brine','Opal','Deep pupil','Rime','Frost glaze'],
        yardling:['Emery','Optic','Witness brass','Sash'],
        pikeflower:['Heartwood','Pike red','Muster pollen','Petal shadow','Briar thorn'],
        satchel_jack:['Dispatch paper','Red cord','Postal hide','Binding wool','Amber iris','Pupil'],
        knotjaw:['River pearl','Milk teeth','Throat','Spark'],
        recess_hound:['Clock brass','Ash iron','Ribbon','Harness','Blank tooth','Amber','Pupil','Spark','Lip','Silver','Claws','Copper','Dusk'],
        tallow_kid:['Tallow','Burning wick','Wax glow','Iris','Soot.001','Pupil'],
        rain_gable:['Gold iris','Pupil','Hanging drop','Dawn glint','Bargeboard'],
        ridgecock:['Verdigris','Slag','Brass vanes','Scar','Cloud spark'],
        cantor_in_oak:['Candle eyes','Choir faces','Red brocade','Brass leaf','Tarnish'],
        snuffcap:['Copper','Verdigris','Rivet','Twine','Ribbon','Fray','Horn','Ash','Lip','Rose','Claw','Whisker'],
        reliquary_beetle:['Lost crown','Roots','Gilt','Cambric','Bead','Jet'],
        vigil_stag:['Gilt','Vellum','Candle eye','Vigil word bell'],
        votive_hound:['Living flame','Clock pearl','Wick','Wax','Oar gold','Harness','Acorn','Ash','Rose','Claw','Whisker'],
        processional_ram:['Chapel brass','Mother of pearl','Glass bead','Pupil','Copper iris','Goldwork'],
        testament_crane:['Red ink','Pen nib','Sepia','Guild gilt','Testament leaf'],
        wick_fox:['Pearls','Stolen flame','Hot core','Oil wick','Amber eye','Thread gold'],
        suture_scorpion:['Bedside silk','Orel gold','Pearls','Candle eyes'],
        shrine_bison:['Amber pearl','Ritual red','Faded note','Rain stain','Petition gold','Ox horn'],
        linen_moth:['Lamp eyes','Ciborium','Aureole','Glow','Tarnished wire'],
        basin_skate:['Ocellus','Reflection.001','Lamp iris','Verdigris lace','White opal','Water bead'],
        chalice_adder:['Nacre','Cup gold','Copper iris','Wakewater','Dark pupil','Fang','Rose mouth','Fork tongue','Flange','Fissure'],
        cradle_spider:['Sleeper gold','Wick','Pinhole','Seed pearl'],
        mercy_heron:['Liquid amber','Cornea','Guild gilt'],
        ledger_crawler:['Oiled chain','Broken brass','Paper edges','Clasp','Glyph'],
        cairn_hound:['Ash','Claw','Rose','Clock pearl','Whisker','Living fissure','Lichen','Crown slate','Fog quartz','Slate shade'],
        parish_that_walks:['Handbells','Gilt ribs','Rainstone','Cathedral bronze','Bell rope','Spray'],
        shard_tick:['Pine amber','Window light','Pitch','Fire seeds'],
        glasswood_hart:['Ossuary bronze','Violet pane','Thorns','Core amber','Living sap','Dark garnet'],
        urn_whisper:['Abbey brass','Gilt seam','Violet coal','Aubergine','Overtone','Echo web','Black reliquary','Broken edge','Lip patina'],
        wall_canticle:['Gilt lips','Iris','Pupil','Dentine','Throat'],
        resonance_beadle:['Bronze bore','Votive gold','Sung silver','Waking note','Pitch'],
        stone_soprano:['Void','Moon brass','Pitch','Crazing'],
        cantor_oss:['Violet core','Choir flame','Litany','Ink'],
        finger_mice:['Bone soot','Old ivory','Ossuary brass','Tarnish','Tooth tip','Silver down'],
        furnace_louse:['Soot.001','Copper rim','Pit tooth','Ember gap','White heat','Carbon','Rust welt'],
        breathless_note:['Gilded breath','Choir pearl','Undertone','Echostone'],
        interval_thief:['Ink','Afterimage','Silence','Bronze lid'],
        tooth_rook:['Root dentin','Tarnished band','Suture','Black pulp','Crown stain'],
        marrow_factor:['Pits','Teeth','Marrow pearls','Counting wire'],
        pelvis_paladin:['Cord','Patina','Pore','Chalk spur'],
        rope_larva:['Pitch','Frayed flax','Salt vein','Old chain','Bell pewter','Low brass','Clapper'],
        vesper_engine:['Toll brass','Choir wire','Triune bells','Keyway'],
        needle_pilgrim:['Compass steel','Pale edge','Compass star','Falling salt','Twisted gold','Pupil'],
        compass_slug:['Pearl scute','Salt rime','Route brass','Blind slate','Oxide','Glint','Chain'],
        keel_crawler:['Beacon','Sea glass','Tar','Red coral'],
        sheet_orderly:['Tin','Leather','Old flame','Lamp glass','Wick','Nail'],
        house_that_cares:['Oak frame','Lamplight','Staff hands','Ward brass'],
        drawerling:['Label','Bone rail','Furniture brass','Seal','Polished knob','Chalk','Tar','Finger'],
        folded_registrar:['Parian dust','Struck bronze','Hinge pin','Bitumen','Witness chalk'],
        puddle_face:['Well water','Pearl','Sight','Iris','Glint','Drain gold'],
        river_remembers_backward:['Black water','Faces','Whitecaps','Last reflection'],
        empty_caravan:['Manifest','Cancelled','Cart brass','Lamp oil','Axle iron'],
        destination_erased:['Worn iron','Funeral brass','Curb wear','Ebon oak','Empty refuge','Lost mile'],
        sleeve_crawler:['Sedge stitch','Seam','Worn copper','Etched copper','Rust inlay','Condensation','Vapour'],
        ninth_breath_collector:['Bore','Last breath','Smoke','Bellows','Tithe silver','Restitution'],
        lung_tax_office:['Soot.001','Breath','Ledger','Blue fire'],
        eastmost_penitent:['Violet seam','Rim alloy','Parched tendon'],
        grave_cap:['Root bark','Agaric ivory','Pale gill','Night soil','Spore pearl','Fungal vein'],
        communion_walker:['Void','Spore','Chalk','Russet','Resin'],
        orchard_below:['Tombstone','Silt','Names','Falling leaf','Saffron vein','Keeper light'],
        hawser_hand:['Pitch','Copper wire','Signal','Glass'],
        hinge_widow:['Seven keys','Serrations','Escutcheon','Rust hinge'],
        lanternhind:['Throat white','Deer velvet','Cleft horn','Wet iris','Deep lashes','Inner shell','Bound rush','Tarnish','Tallow flame'],
        folio_heron:['Damson ink','Quill.001','Bill brass','Bone edge','Wax seal','Stamp','Glass eye','Celadon'],
        bootlace_leveret:['Copper','Aglet','Beech','Pupil','Glint','Velvet'],
        castfin:['Cast net','Drawstring','Reed knots','Amber','Wet pupil','Gleam'],
        weir_mother:['Black pupil','Wicker','Reflections','Iris'],
        anther_barge:['Pollen','Reed ties','Tortoise eye','River claws'],
        vowel_eel:['Oilskin','Silver fin','Writ pearl','Eel blood','Throat milk','Lost word','Flood pupil'],
        ladle_bough:['Scab','Dross metal','Burnish','Russet','Rind','Sepal','Blossom','Nectar'],
        mortar_lung:['Mortar','Amber','Pupil','Glint','Talon'],
        chimney_ram:['Coal eye','Split hoof','Twisted horn','Firebrick','Coals','Smoke'],
        quench_dancer:['Amber','Ice blue','Amber vein','Blue vein','Glass eye'],
        vitrifier:['Hot eye','Brood glass','Brood core','Clasp iron'],
        pew_auger:['Burnished horn','Borer black','Pale shavings','Bench grain','Pew wax'],
        escapement_nautilus:['Sand','Hour brass','Glazed copper','Aperture','Glass','Mantle','Tentacle','Iris'],
        candlewake_crane:['Carmine','Taper','Gold','Glint','Pupil','Beeswax'],
        gloam_cricket:['Seed','Veined glass','Spurs','Obsidian','Glow','Eye'],
        halo_mole:['Dawn','Star','Claw','Ink'],
        warp_shrew:['Red warp','Spindle','Rat eye','Halite'],
        keelseed:['Hull seam','Tarred oak','Ship nail','Silk root','Pearl seed'],
        plummet_ray:['Belly','Gill','Lip','Chain brass','Lead','Eye','Amber eye','Pennant','Coral'],
        capstan_octopus:['Salt','Amber','Pupil','Glint','Iron'],
        graft_fox:['Pear','Bark seam','Bud','Petal','Hazel','Pupil'],
        counterpoise_frog:['Iris','Black slit','Lichen','Wet hemp'],
        marrow_mouse:['Bone key','Paper rose','Rat eye','Wallpaper'],
        lintel_sow:['Tusk ivory','Gate iron','Coal hoof','Piglet down','Sow eye','Pin brass'],
        lichen_back:['Horn basalt','Slate cap','Living moss','Warm pore','Grazer eye','Thorn claw'],
        graveheat_matron:['Bedrock','Cinder','Nursery','Claw','Umber fur','Ember eye','Snout'],
        antlered_cairn:['New fracture','Flint heart'],
        widow_in_the_glass:['Fissure','Coiled web','Mirror backing','Lead rim','Wick eyes','Orange throat'],
        ribcage_screecher:['Screech arc','Carrion eyes','Carrion plume','Carrion beak'],
        borrowed_spine:['Vertebral ivory','Socket ink','Nerve rust','Nacre tooth','Spinal cord'],
        reliquary_millipede:['Chitin','Edge gilt','Native nacre','Ligament','Ivory point'],
        ropewalker:['Bell bronze','Hammered lip','Iron tongue'],
        bell_without_tower:['Charcoal cast interior','Worn golden edges','Verdigris seams','Dawn'],
        flint_pelt:['Fire flake','Glassy edge','Soot pelt','Burnt iris','Deep claw'],
        barrow_listener:['Listening plate','Rings','Dark stone','Nose','Bark fur','Claw','Dust'],
        command_leech:['Folding writ','Order wax','Command thread'],
        charm_mite:['Reed','Frayed tip','Hemp cord','Charm face','Charm edge','Pinhole'],
        draft_taster:['Orange banked fire','Copper oxide','Polished iron wear','Ignition'],
        crucible_centurion:['Melt','Sun rim','Copper seam'],
        splinter_doe:['Bark','Sap gold','Glass iris','Dark grain','Cut wood'],
        reflection_finch:['Gilt edge','Quill.001','Reflected finch','Ink feather','Spark'],
        curtain_listener:['Ear canal','Pinna','Seam','Bell spoke','Cast iron','Gold rush'],
        wheel_porter:['Dark iron','Unlit lining','Wake','Engraved, tarnished fittings'],
        exhale_rag:['Exhalation','Cold smoke','Unlit weave'],
        salt_compass:['Frosted ivory','White vein','Rift','Brine','Trail'],
        meridian_widow:['Midnight arc','Incision','Rose quartz'],
        buoy_corpse:['Signal red','Flaked paint','Frosted brass','Plumb','Rivets','Fog light'],
        gutter_shuttle:['Silver dripping thread','Clear rain on silken sheets','Dew','Copper oxide'],
        spoutback:['Fired clay','Dark joint','Waxed cord','Rain pool','Wet enamel'],
        notchbill:['Speckled flank','Cream wing','Ink bib','Dark eye','Iris','Worn brass.001','Black talon','Mark'],
        clasp_burr:['Tyrian silk','Burr violet','Dew tips'],
        pollen_skater:['Vein','Gossamer','Pollen','Amber','Eye','Lash'],
        crucible_pear:['Core','Soot.001','Fire','Leaf tip'],
        brackish_mimic:['False shore','Undertow','Spindrift','Black pearl','Tarnished coral','Beacon'],
        ash_tenant:['Hearth','Dying coal','Cinder bronze','Match','Fissure'],
        cairn_maggot:['Coal vein','Quartz','Beak','Crevice'],
        censer_bat:['Repousse','Embers','Benzoin','Myrrh','Ormolu','Moonstone','Cornea','Reflection'],
        vellum_wolf:['Court silk','Woven edge','Seal wax','Hot print','Throat pleats','Bellows light','Vellum mask','Amber'],
        briar_ibex:['Cleft hoof','Root bark','Splintered wood','Ibex velvet','Sable lids','Maw','Goat iris','Struck brass','Eye glint','Bitumen','Horn ridge','Horn growth','Crown wear','Briar red','Dark thorn','Dulled bronze','Fresh shoot'],
        rut_hyena:['Hackle tips','White hackles','Ridge','Nose pad','Snarling cheeks','Angry brow','Maw','Threat','Eye glint','Bitumen','Throat','Gum','Yellow enamel','Dulled bronze','Rim iron','Struck brass','Spoke wheel'],
        noon_shrike:['Red shadow','Unstruck noon','Breast feathers','Feather spine','Soft down','Eye stripe','Cream tips','Blood iris','Maw','Eye glint','Bitumen','Brass beak','Cutting edge','Dulled bronze','Struck brass','Flight barbs','Scaly toes'],
        brine_camel:['Dry hide','Mink','Horn','Velvet muzzle','Eye socket','Maw','Camel iris','Cinnamon','Eye glint','Bitumen','Tooth pouch','Braided cords','Bone','Quill','Carmine rope','Burnt glass','Last dose','Struck brass','Brine pillars','Salt edge','White crust'],
        pall_mole:['Muzzle skin','Eye fold','Coffin lettering','Maw','Eye glint','Nose rays','Sensitive ridges','Velvet gloves','Dark guard hairs','Digging claws','Horn lamellae','Worn ivory','Funeral linen','Linen weft'],
        jamb_lizard:['Brass hinges','Gilt pin','Dark seams','Umber','Jet','Topaz','Catchlight'],
        snow_bellwether:['Frost','Clear ice','Frost wool','Clouded ice','Wet fur','Blind pearl','Maw','Rose hide','Ear','Snout','Eye glint','Black horn','Dulled bronze','Struck brass','Bell metal','Melted gold','Bitumen','Shed snow'],
        gallows_peacock:['Dulled bronze','Struck brass','Hollow crown','Witness','Mercury','Glass flare','First peck','Last light','Iria sleeve','Bleached bone','Chalk','Horn','Bitumen','Cardinal eye','Jet','Eye glint','Old blood'],
        flue_lynx:['Hollow','Coals','Burnt ribs','Whisker','Clean air','White tile','Nose','Blind blue','Moonlit eye','Dogtooth','Horn claw','Paw pad','Smoke','Smoke edge','Black smoke','Maw','Tongue','Eye glint'],
        seam_eel:['Cochineal','Garnet','Gold stitch','Lash','Eye white','Honey iris','Dulled bronze','Reflected red','Jet','Eye glint','Tear','Thread','Silver needle','Needle shadow','Struck brass','Taut loop'],
        pearl_lamprey:['Socket','Oxide teeth','Enamel points','Nacre.001','Foam','Tide','Receding water','Gothic fret','Thin water','Meniscus','Drain'],
        pearl_nautilus:['Patina','Struck brass','Dulled bronze','Seal wax','Opal','Inner light','Living flame','Crystal','Rim enamel','Dark well','Amber eye','Jet','Eye glint'],
        tithe_sow:['Cleft','Raw lip','Saliva','Gullet','Palate','Tooth','Clouded eye','Iris','Eye glint','Pore','Stubble','Pewter','Gilded edge','Muzzle','Ivory dish','Soup spoons','Dulled bronze'],
        pail_newt:['Lacquer eye','Lip','Iris','Brass','Pupil','Glint','Mouth','Pail','Heartwood','Stave ends','Hoop','Rivet','Rust','Handle','Key'],
        pall_courser:['Rib','Nasal bone','Rift','Wine eye','Dulled bronze','Jet','Eye glint','Maw','Ivory hoof','Umber','Struck brass','Vigil light','Gauze','Chased gold','Smoke'],
        knell_crab:['Old copper','Fire under ash','Ash vents','Dulled bronze','Struck brass','Maw','Cardinal eye','Jet','Eye glint','Cast bell','Bitumen','Gold thread','Ochre','Black velvet','Velour'],
        oathstone_boar:['Dark socket','Amber eye','Jet','Eye glint','Inscribed tusk','Amber seam','Furrow light'],
        pace_ox:['Flax','Twine','Warm nose','Fold','Hazel','Jet','Eye glint','Mile marker','Marker stripe','Milestone numerals','Yellow lichen','Madder cloth','Madder','Oiled hide','Dulled bronze','Struck brass','Worn felt','Travellers lamp','Wick','Hoofprint','Measure'],
        choir_cicada:['Jet','Eye glint','Scarlet tymbal','Veins','Wet red','Shutter frame','Struck brass','Wrought iron','Choir motes','Choir dust','Exhalation','Husk'],
        drowned_nave:['Marbled skin','Fissure','Faded brass','Calcite','Air in water','Compline','Dripping rain','Runoff','Gilt thread','Procession rain','Bay shade','Bay reflection'],
        rasp_snail:['Dulled bronze','Amber eye','Jet','Eye glint','Laid paper','Vermilion edge','Scorched oak','Struck brass','Bitumen','Carmine seal','Pewter','Radula','Aged silver'],
        ferry_pike:['Jet','Maw','Blood gill','Inner lips','Bone','Fare','Dulled bronze','Struck brass','Tarred chine','Wet oars','Coin light','Reflected toll','Brackish water','Spray','Bubble','Eye glint'],
        dripping_marten:['Blue flame','Candle flame','Candle heart','Chandler reflection','Beeswax','Cooling wax','Liquid wax'],
        grainshell:['Midnight grain','Hourglass','Inner chamber','Amber lip','Reflection.001','Gold sand','Sunlit sand','Old gold'],
        falsewater_camel:['Mineral glass','Mirage','Brine','Turquoise','Opaline','Spray','Sun glare','Calcite'],
        gilt_lamprey:['Hammered chalice','Gilded edge','Old solder','Gold pool','Conch enamel','Rosette','Pilgrim shell','Vermilion cross','Sanctuary linen','Seal pits','Seal rays','Wet folds','Cavity'],
        hush_ape:['Hide','Vitreous','Warded key'],
        writ_stag:['Copper bloom','Heartwood','Rim light','Boundary','Patinated brass','Gorge','Dew','Bottle rim','Apple blossoms','Stamens','Cider'],
        shade_kite:['Mirage sky','Mirror rim','Auburn iris','Kohl','Dark pupil','Light in eyes','Obsidian bill','Suncloth','Madder','Sun gold','High sun','Sun halo'],
        paten_tortoise:['Torn crust','Soft bread','Crust light','Bread steam','White vapour','Worn edge','Cup','Old christening linen','Twine','Dark plait','Pearl','Worn beak','Eye light','Outer iris'],
        vellum_tortoise:['Tarnished brass','Vitreous','Illuminated petition'],
        mist_hare:['Second shadow','Silver lining','Outline eye','Salt paper','Fold reverse','Faded size','Tarnished edge','Leather','Moonstone','Evening paper'],
        winding_hare:['Gilt','Vitreous','Mother of pearl'],
        sump_ox:['Cloister glass','Bottle rim','Window light','Deep green','Waterline','Rolled linen','Sleeve','Cataract','Patinated brass'],
        plaster_finch:['Chalk','Steel trowel','Mason stripe','Mason tabard','Mottled parchment','Seal wax','Seal pattern','Sealing tape','Gilt edge','Worn gold'],
        tick_wren:['Fire copper','Vitreous'],
        hearthworm:['Fever','Toll','Hob','Cinders','A cold grate'],
        mirror_beetle:['Elsewhere','Eastward ray','Old gold','Burnished lip','Tarnished filigree'],
        lacquer_centipede:['Gorge','Cornea','Reflection','Opal','Worn brass'],
        cartshade_harrier:['Striped awning','Needle edge','Wagon red','Quill','Iris'],
        saddleburr_clinger:['Chaff','Red leaf','Amber'],
        gravel_fan_moth:['Smoked glass','Ivory comb','Chalk'],
        wayside_shoveller:['Black mask','Orange keratin','Quartz','Winter white'],
        milepost_mimic:['Chalk','White oak','Ochre lichen'],
        thistle_charger:['Damson horn','Horn rim','Horn furrow','Amber iris','Thorn','Burr','Pollen','Thistle down'],
        road_ribbon_serpent:['Pitch stripe','Pulled thread','Saffron warp','Mulberry','Mulberry.001'],
        rut_antler:['Polished tine','Old hoof','Autumn iris'],
        wheelcap_weevil:['Bare metal','Iron oxide','Shell','Wet iron'],
        axle_crook:['Ochre ruff','Hooked horn','Claw edge','Golden iris'],
        slate_vein_skitter:['White veins','Phosphor root'],
        understep_flitter:['Clouded iris','Lock','Claw','Vessel'],
        brick_dust_borer:['Crushed tile','Dry grout','Old threads'],
        floodchain_haunt:['Ripple','Foam','Floodwater','Undertow','Reflected torch','Wet iron'],
        sump_jaw:['Wet tooth','Amber','Hinge','Mouth'],
        mildew_lantern:['Lantern roe','Luciferin','Sporelight','Luminous beads','Luminous threads'],
        threadbare_mouser:['Button brass','Black stitch','Frayed madder'],
        grate_shadow:['Lamp iris','Nose leather','Fugitive shadow','Cornea','Reflection'],
        copper_pipe_crawler:['Rolled edge','Malachite','Chrysocolla','Worn brass'],
        mortar_slug:['Wet seam','Mucus','Kiln brick','Old lime'],
        slipway_gull:['Dun web','Lacquer bill','Bill ridge','Sea scar'],
        pulley_widow:['Tarred hemp','Cold iron','Fresh rust','Smoked brass'],
        foghorn_wailer:['Cold breath','Edges','Membrane','Baleen','Void'],
        hull_rasp:['Tin','Tooth root','Red shell'],
        bilge_glutton:['Tar bubbles','Oil flash','Pitch spots','Wake','Iris spark'],
        chainclaw_lobster:['Night enamel','Cray red','Wet iron'],
        coil_sail_adder:['Navy sailcloth','Bleached hemp','Twine','Oxidized eyelet'],
        rope_rat_kinglet:['Hemp','Rawhide','Grommet','Ear tag','Incisor'],
        ballast_brawler:['Wet iron','Pitted rust','Worn brass'],
        docklamp_mosquito:['Brass ribs','Braided wick','Lamp soot','Veined silk','Hot amber','Wick light'],
        surf_scraper:['Pale shell','Wet sand','Sea foam','Tooth root'],
        brineglass_limpet:['Orange feeler','Feeler tip','Stalk stripe'],
        rip_current_eel:['Deep ink','Rays','Silver ring','Milk pearl','Veil membrane'],
        shingle_snatcher:['Blue white','Bone china','Quill','Cobalt glaze'],
        shoreline_auger:['Limestone','Broken tips','Foam','Nacre'],
        kelp_cloak_crane:['Chalk bill','Bill seam','Amber float','Ochre edge','Storm wrack','Fronds'],
        paddlejaw_diver:['Canine','Water','Quill','Dark gum','Hazel','Reflection'],
        thirst_wicker:['Cracked porcelain','Chips','Tea stains'],
        oasis_blister:['Cistern reflection water','Cistern reflection deep','Throat lens'],
        salt_lather_jackal:['Lather','Canine','Sunset'],
        gnomon_stalker:['Rust vanes','Gnomon line','Tarnished copper'],
        tide_tassel:['Frill lining','Organza','Pearly ruffle','Violet hem'],
        spur_shell_hound:['Dog whelk','Calcite','Iridescence'],
        keel_cat:['Sea olive','Pneumatocyst','Nose'],
        rattle_husk:['Parchment','Rattle seed','Salt crystals'],
        sunsplit_glider:['Noon','Dune silver','Nacre'],
        drywell_skink:['Vermilion','Ochre'],
        dune_flask_beetle:['Glint','Meniscus','Rolled gold'],
        whitepan_viper:['Salt crust','Chalk edge','Flint'],
        crust_stepper:['Rime','Soot','Prism'],
        margin_nibbler:['Deckle','Manuscript ink'],
        chapel_echo:['Empty chapel','Harmonic','Broken wave'],
        organ_pipe_viper:['Brass flute','Bass stop','Reply'],
        cloister_burrower:['Oxidised green glaze','Celadon'],
        vault_waxwing:['Red wax','Stamp'],
        chantry_threadworm:['Red cord','Twine','Dyed silk'],
        bell_dust_bat:['Silver dust','Powder'],
        vellum_spinner:['Silk'],
      }[name] ?? [];
      const protectedParts=[];
      for (const cue of cues) {
        const start=protectedParts.length;
        for (const [mesh,original] of originals) {
          [original].flat().forEach((material,i)=>{
            if(material.name===cue) protectedParts.push({mesh,material,i});
          });
        }
        if (protectedParts.length===start) throw Error('Missing warning material '+cue);
      }
      function checkCues() {
        for(const {mesh,material,i} of protectedParts) {
          if([mesh.material].flat()[i]!==material) throw Error('Recolored warning '+material.name);
        }
      }
      const sheet = document.createElement('canvas');
      sheet.width = size*5;
      sheet.height = (size+28)*Math.ceil((beastRegions.length+7)/5);
      const ctx = sheet.getContext('2d');
      ctx.fillStyle='#10171a';
      ctx.fillRect(0,0,sheet.width,sheet.height);
      ctx.fillStyle='#f7e5bc';
      ctx.font='15px sans-serif';
      ctx.fillStyle='#e4c785';
      ctx.font='14px sans-serif';
      ctx.fillText('THE HOLLOW MARCH',18,108);
      ctx.font='bold 29px serif';
      ctx.fillStyle='#f8e9cc';
      ctx.fillText(name.replace(/[-_]/g,' ').replace(/\b\w/g,c=>c.toUpperCase()),18,152,size-34);
      ctx.font='16px sans-serif';
      ctx.fillText('22 regional coats',18,194);
      ctx.fillText('Copper, silver and gold ranks',18,221);
      ctx.font='15px sans-serif';
      let index=1;
      function render(label) {
        checkCues();
        renderer.render(studio,camera);
        if(label && save) {
          const x=(index%5)*size,y=Math.floor(index/5)*(size+28);
          ctx.drawImage(renderer.domElement,x,y);
          ctx.fillText(label,x+10,y+size+18,size-20);
          index++;
        }
        const pixels = new Uint8Array(size*size*4);
        gl.readPixels(0,0,size,size,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
        if(gl.getError()!==gl.NO_ERROR) throw Error('WebGL error on '+label);
        return pixels;
      }
      function difference(a,b) {
        let count = 0;
        for(let i=0;i<a.length;i+=4) {
          if(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>18) count++;
        }
        return count;
      }
      const baseline = render('Original');
      const samples = [];
      let minDiff = Infinity;
      for(const {id,label} of beastTiers.slice(1)) {
        apply(model,'original',id);
        if(difference(baseline,render(label))<20) throw Error('No original tier '+label);
      }
      for(const {id,label} of beastRegions.slice(1)) {
        apply(model,id,1);
        const pixels = render(label);
        for (const prev of [baseline,...samples]) minDiff=Math.min(minDiff,difference(prev,pixels));
        if(minDiff<50) throw Error('Missing or duplicate coat at '+label+' ('+minDiff+')');
        samples.push(pixels);
      }
      // A few isolated hairs once passed the generic threshold while the coat stayed blue.
      if(name==="mist_hare" && minDiff<2000) throw Error("Mist Hare lost its regional fur");
      if(name==="grainshell" && minDiff<2000) throw Error("Grainshell lost its regional mantle");
      const ranks = [samples[0]];
      for(const {id,label} of beastTiers.slice(1)) {
        apply(model,beastRegions[1].id,id);
        const pixels = render('Hearthmere · '+label);
        for(const prev of ranks) if(difference(prev,pixels)<20) throw Error('Missing rank '+label);
        ranks.push(pixels);
      }
      const attack = animations.find(x=>x.name==='Attack');
      if (attack) {
        const mixer=new T.AnimationMixer(model);
        const action=mixer.clipAction(attack).play();
        mixer.setTime(.55*attack.duration);
        if(difference(ranks.at(-1),render())<20) throw Error('Frozen animation');
        action.stop();
      }
      const materials = new Set();
      for(const [mesh,original] of originals) {
        for(const m of [mesh.material].flat()) if(![original].flat().includes(m)) materials.add(m);
      }
      let disposed=0;
      for(const m of materials) m.addEventListener('dispose',()=>disposed++);
      apply(model);
      if(disposed!==materials.size || !disposed) throw Error('Material leak');
      for(const [mesh,original] of originals) if(mesh.material!==original) throw Error('Failed to restore original');
      const reset = render();
      if(baseline.some((byte,i)=>byte!==reset[i])) throw Error('Original image changed');
      renderer.dispose();
      renderer.forceContextLoss();
      return {minDiff,disposed,sheet:save?sheet.toDataURL():null};
    },{save:Boolean(proof),name});
    assert.deepEqual(errors,[]);
    if(proof) await sharp(Buffer.from(result.sheet.split(',')[1],'base64'))
      .webp({quality:90}).toFile(resolve(proof,name+'.webp'));
    console.log(file,ids.size-1,'regions, 4 ranks, minimum changed pixels',result.minDiff,'materials released',result.disposed);
  }
} finally {
  await browser?.close();
  await server.close();
}
