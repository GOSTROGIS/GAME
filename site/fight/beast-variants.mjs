// Shared by the yard and gallery. Positions come from the unposed surface, so
// markings cross UV seams and move with the skin instead of sliding over it.
// Place, local name, motif, shadow, body, highlight, pattern scale, luminous fraction.
const places = [
  ['Hearthmere', 'Bell bronze', 1, 0x38201f, 0xae5026, 0xffcd74, 1, .05],
  ['Hearthmere Underways', 'Jungle stripes', 2, 0x10282b, 0x159469, 0xffbb3d, 1, .06],
  ['Graven March', 'Mossy hide', 3, 0x29271a, 0x77812e, 0xcddd75, 1, .03],
  ['The Graven Road', 'Iron dust', 4, 0x351824, 0x95413b, 0xd9a06b, 1, 0],
  ['Dunmire', 'Noxious green', 5, 0x13271e, 0x57a226, 0xc2ff35, 1, .48],
  ['Gloamharbor', 'Black coral', 6, 0x17122c, 0x532951, 0xff715d, 1, .27],
  ['Cinderward', 'Volcanic seams', 7, 0x1f1923, 0x622324, 0xff631a, 1, 1.35],
  ['Hollow Abbey', 'Dilapidated ruins', 8, 0x332e29, 0xa28d70, 0xeee1b9, 1, .01],
  ['Veil Coast Frontier', 'Frost shards', 9, 0x173760, 0x58b8de, 0xe4fcff, 1, .25],
  ['Salt Waste Frontier', 'Brine scales', 10, 0x392740, 0xb290bd, 0xf8e5f6, 1, .08],
  ['Veil Coast', 'Foam crests', 4, 0x112344, 0x21868c, 0xa7f7ee, 1.35, .24],
  ['Salt Waste', 'Sun salt', 9, 0x4c211b, 0xc58345, 0xffebb2, 1.45, .13],
  ['Mirror-Salt Waste', 'Mirror facets', 10, 0x182244, 0x5974be, 0xfff8db, .72, .27],
  ['Warden Reed', 'Lamp oil', 5, 0x20212f, 0x477759, 0xffdc42, 1.4, .64],
  ['Cairnmarket', 'Grave lichen', 3, 0x272d31, 0x527166, 0xf0af61, 1.7, .07],
  ['Salt Watch', 'Gypsum flecks', 1, 0x433d4a, 0xbbad93, 0xfffdf2, 1.5, .04],
  ['Ember Gate', 'Kiln glass', 9, 0x2b1b39, 0xab295f, 0xffa34c, .75, .38],
  ['Sluice Chapel', 'Flood marks', 4, 0x181c2c, 0x2d504c, 0x72cfb3, .68, .09],
  ['Pale Measure', 'Vellum cracks', 8, 0x3c2431, 0xd0ae9c, 0xfff4e5, 1.65, .03],
  ['Anchor Field', 'Barnacle rings', 5, 0x092035, 0x23526a, 0xa5eeee, .8, .11],
  ['Smothered Kiln', 'Cooled lava', 7, 0x111628, 0x3e4154, 0xbf3236, 1.43, .65],
  ['White Meridian', 'Sunless gold', 6, 0x3b2854, 0x865773, 0xffdf8c, .72, .4],
];

export const beastRegions = [
  { id: 'original', label: 'Original' },
  ...places.map(([id, name]) => ({ id, label: id + ' · ' + name })),
];
export const beastTiers = [
  { id: 1, label: 'I · Unmarked' },
  { id: 2, label: 'II · Copper' },
  { id: 3, label: 'III · Silver' },
  { id: 4, label: 'IV · Gold' },
];

const coats = new WeakMap();
const varyings = /* glsl */ `
varying vec3 vHide;
varying float vHeight;
`;
const pigment = /* glsl */ `
uniform int coatMotif;
uniform float coatScale;
uniform float coatGlow;
uniform vec3 coatShade;
uniform vec3 coatBody;
uniform vec3 coatLight;
uniform float coatBars;
uniform float coatCrest;
uniform vec3 coatMetal;

float hideHash(vec3 p) {
  p = fract(p * vec3(.1031,.11369,.13787));
  p += dot(p,p.yzx + 19.19);
  return fract((p.x+p.y)*p.z);
}

float hideNoise(vec3 p) {
  vec3 b = floor(p);
  vec3 f = fract(p);
  f = f*f*(3.-2.*f);
  vec3 d = vec3(1.,0.,0.);
  vec2 a = mix(vec2(hideHash(b),hideHash(b+d.yyx)),
               vec2(hideHash(b+d.xyy),hideHash(b+d.xyx)),f.x);
  vec2 c = mix(vec2(hideHash(b+d.yxy),hideHash(b+d.yxx)),
               vec2(hideHash(b+d.xxy),hideHash(b+d.xxx)),f.x);
  vec2 z = mix(a,c,f.y);
  return mix(z.x,z.y,f.z);
}

float hideLine(float distanceToEdge, float width) {
  float aa = clamp(fwidth(distanceToEdge)*.54,.002,width);
  return 1.-smoothstep(width-aa,width+aa,abs(distanceToEdge));
}

void applyHide(inout vec3 albedo, inout vec3 glow, inout float rough) {
  vec3 p = vHide*coatScale;
  float fine = hideNoise(p*83.);
  float micro = (fine-.5)*.09;
  if (coatMotif != 0) {
    float drift = hideNoise(p*5.+3.8);
    float spot = hideNoise(p*16.+drift);
    float mottling = .67*drift + .33*spot + micro;
    float mixColor = smoothstep(.25,.74,mottling);
    float trim = 0.;
    if (coatMotif == 1) {
      trim = smoothstep(.69,.78,fine)*smoothstep(.31,.65,drift);
    } else if (coatMotif == 2) {
      float vine = sin(53.*p.z+24.*abs(p.x)+11.*drift+spot);
      mixColor = smoothstep(-.25,.12,vine)*.8+.2*spot;
      trim = hideLine(vine-.53,.16)*smoothstep(.32,.61,spot);
    } else if (coatMotif == 3) {
      float tuft = mottling+.25*(vHeight-.5)+.19*(fine-.5);
      mixColor = smoothstep(.28,.49,tuft);
      trim = smoothstep(.55,.76,tuft)*(.35+.65*fine);
    } else if (coatMotif == 4) {
      float tide = fract(7.*p.y+.7*drift+.19*spot+micro);
      mixColor = .42*tide+.58*(1.-vHeight);
      trim = hideLine(tide-.71,.058)*(.4+.6*spot);
    } else if (coatMotif == 5) {
      float pool = hideNoise(10.*p+.28*spot)+micro;
      mixColor = smoothstep(.19,.74,pool);
      trim = max(hideLine(pool-.68,.045),smoothstep(.82,.9,pool));
    } else if (coatMotif == 6) {
      trim = max(hideLine(mottling-.54,.023),smoothstep(.72,.85,spot));
      mixColor *= .65;
    } else if (coatMotif == 7) {
      float seam = abs(drift+.25*spot+.35*micro-.6);
      mixColor = 1.-smoothstep(.02,.18,seam);
      trim = hideLine(seam,.018)*(.3+.7*spot);
    } else if (coatMotif == 8) {
      float row = p.y*9.+.16*spot+micro;
      float joint = (p.x+p.z)*6.+.5*floor(row)+.21*drift+micro;
      float grout = min(abs(fract(row)-.5),abs(fract(joint)-.5));
      mixColor = smoothstep(.018,.11,grout)*(.35+.65*spot);
      trim = hideLine(grout-.112,.035)*fine;
    } else if (coatMotif == 9) {
      vec3 shard = p*vec3(19.,7.,21.);
      shard.x += 9.*p.y;
      float ice = hideNoise(shard)+micro;
      mixColor = .12+.6*vHeight+.24*spot;
      trim = max(hideLine(ice-.54,.045),smoothstep(.62,.84,ice));
    } else if (coatMotif == 10) {
      float salt = spot+.48*(.6-vHeight)+micro;
      mixColor = floor(clamp(salt,0.,.99)*4.)/3.;
      trim = smoothstep(.66,.75,salt)*(.55+.45*fine);
    }

    // Retain the local painted shadows and relief, including dark fur detail.
    float value = dot(albedo,vec3(.213,.715,.072));
    vec3 stain = mix(coatShade,coatBody,mixColor);
    vec3 washed = stain * (.18 + 2.15*sqrt(value));
    albedo = mix(albedo,washed,.79);
    albedo = mix(albedo,coatLight*(.29+sqrt(value)),trim*.81);
    glow += coatLight*trim*coatGlow;
    rough = mix(rough,.43,trim*.68);
  }
  // Three nested markings grow along the coat. A single warp keeps the
  // count legible. Irregular breaks and tapered ends reveal the fur beneath.
  if (coatBars > .5) {
    float crest = hideNoise(vHide*5.2+.52);
    float streak = hideNoise(vHide*vec3(47.,9.,47.));
    float y = vHeight-.18*abs(vHide.x)+.053*sin(15.*vHide.z+3.*vHide.x)
              +.097*(crest-.5)+.055*(streak-.5)+.021*(fine-.5);
    float band = (y-coatCrest)/.089 + (coatBars-1.)*.5;
    float nearest = clamp(floor(band+.5),0.,coatBars-1.);
    float pigment = smoothstep(.21,.53,.63*streak+.37*fine);
    float width = .09 + .27*streak;
    float line = hideLine(band-nearest,width)*pigment;
    albedo *= 1.-.69*hideLine(band-nearest,width+.14)*pigment;
    float relief = sqrt(dot(albedo,vec3(.213,.715,.072)));
    albedo = mix(albedo,coatMetal*(.22 + .39*fine + relief),line);
    glow = mix(glow,coatMetal*(.10 + .22*fine),line);
    rough = mix(rough,.34,line);
  }
}
`;

// Some facial feathers and rib pipes share an atlas with the hide. Their
// vertices are rigidly weighted, so keep those islands by joint, leaving
// shared geometry untouched. GLTFLoader may strip dots from bone names.
function jointMask(mesh, pattern) {
  if (!pattern || !mesh.isSkinnedMesh) return '';
  return mesh.skeleton.bones.flatMap((bone,i) =>
    pattern.test(bone.name) ? [`skinIndex.x == ${i}.0`] : []
  ).join(' || ');
}

function paint(material, uniforms, transform, mask) {
  const clone = material.clone();
  clone.customProgramCacheKey = () => 'march-beast-v2:' + mask;
  clone.onBeforeCompile = shader => {
    const maskVarying = mask ? 'varying float vKeepPaint;\n' : '';
    Object.assign(shader.uniforms, uniforms, { coatTransform: {value:transform} });
    shader.vertexShader = maskVarying + varyings + 'uniform mat4 coatTransform; uniform float coatAspect;\n' + shader.vertexShader.replace(
      '#include <begin_vertex>', `#include <begin_vertex>
      vHide = (coatTransform*vec4(position,1.)).xyz;
      vHeight = vHide.y*coatAspect+.5;
      ${mask ? `vKeepPaint = (${mask}) ? 1. : 0.;` : ''}`
    );
    shader.fragmentShader = maskVarying + varyings + pigment + shader.fragmentShader.replace(
      '#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      ${mask ? 'if (vKeepPaint < .5)' : ''}
      applyHide(diffuseColor.rgb, totalEmissiveRadiance, roughnessFactor);`
    );
  };
  return clone;
}

// Do not stain light sources, eyes, articulated mouths or ivory details.
const detail = /\b(eyes?|iris|pupil|cornea|reflection|socket|nostril|tongue|enamel|tusk|tooth|teeth|fang|furnace|brow)\b/i;
// These studio labels have no anatomical keywords. Preserve glass flashes,
// warning steam, eye highlights, and the original metals at the wing tips.
const accent = /^(Compound violet|Upper facet|Black lacquer|Droplet|Wet nose|Worn ivory|Sulphur vapour|Sea glass|Copper growth|Worn copper|Hammered copper|Copper rim|Unfired china|Bill|Mouth|Gullet|Lip)$/i;
const warningMaterials = {
  'Worn olive velvet': ['Dead gold','Faded armistice linen','Gilt thread','Untwisted flax','Red binding'],
  'Ossuary heel': ['Oldest step','Chalk','Tarsal pit','Marrow','Black socket','Lashing'],
  'Parish • drowned silk': ['Tarnished aureole','Mother of pearl','Gullet','Psallite','Plainsong'],
  'Cairn pelt': ['Basalt iris','Inlaid quartz','Flint tooth','Coal socket','Damp nose','Stone dust'],
  'Glacial bone': ['Meltwater','Snowsky','Ice edge','Marrow core','Glacial bone','Cornea','Quartz','Nostril','Gorge','Brown iris'],
  'Prism pane 0': ['Prism shadow','Prism glint','Prism pane 0','Prism pane 1','Prism pane 2','Prism pane 3','Prism pane 4','Prism pane 5','Prism pane 6','Prism bloom 0','Prism bloom 1','Prism bloom 2','Prism bloom 3','Prism bloom 4','Prism bloom 5','Prism bloom 6'],
  'Vitreous bark': ['Living amber','Candle eye','Sap pearl','Obsidian centre','Gold thread'],
  'Ironroot': ['Furnace','Hot sap','Black glass','Furrow'],
  'Pilgrim road': ['Pilgrim road','Gold fault','Basalt kerb','Wayside ember','Amber iris','Eye glint','Obsidian','Eyeline'],
  'Charred willow': ['Bog glass','Burnished rim','Mire glint','Wick eyes','Sedge knot','Old brass'],
  'Stolen Breath': ['Hood lining','Verger bronze','Clapper','Violet breath','Singing rim','Marrow chime'],
  'Aged brass': ['Ivory','Bone letter','Socket','Ossuary fire'],
  'Ossuary ivory': ['Hollow socket','Flecks of brass','Missing names','Mourning cord','Candlelight'],
  'Salt crust': ['Smoked glass','White glint','Tarnished mounts','Dark backing','Lost horizon'],
  'Tide skin': ['Shadow knot','Blue chest light','Fish glass','Pupil','Flax'],
  'Red reef': ['Dissenter','Verdict','Ocean glass','Conch','Throat'],
  'Violet stoneware': ['Bronze wire','Soot depth','Milk glass','Trail light'],
  'Pest hide': ['Night coat','Cannon smoke','Spent hoof','Chime brass','Bell wire','Time scale'],
  'Fluted slate': ['Bronze threads','Deep liner','Amethyst arc','Live filaments'],
  'Pallid bark': ['Amber sap','Field mushrooms','Heartwood'],
  'Gutter pitch': ['Rain silver','Drain water','Mouth of air','Basin film'],
  'Drawer ivory': ['Ironwood','Tarnished fittings','Cobalt prisms','Drawer depths','Witchlight'],
  'Sluice silk': ['Silver skull','The mouth','Backwash','Blue air'],
  'Consecrated shale': ['Skyless water','Cold scar','Falling bead','Pipe scales','Hollow'],
  'Black water': ['Lost brass','Key glow','Sluice bolts','Grate'],
  'Salt scales': ['Brine drops','Eroded dentine','Lodestone'],
  'Salt shingles': ['Ague veins','Sunk silver','Great toll','Hollow salt'],
  'Green keel': ['Green keel','Rimed edge','Sea glass','Fogged eye','Tooth','Wreck skin'],
  'Drowned links': ['Black caulking','Deadlights','Scoured iron','Ghostwake','Hawser'],
  'Stag hide': ['Glass eye','Pitch','Gleam','Wrack fruit'],
  'Mottled mantle': ['Sea mist','Wrought bronze','Gilt relief','Nacre','Iris'],
  'Glass shuttle': ['Glass shuttle','Weft','Flax','Walnut','Bridle','Ember iris','Pupil','Jet','Spark','Pegs','Oil','Talons','Red stitch','Blue stitch'],
  'Winter guard hair': ['Hollow ice','Blue brine','Opal','Deep pupil','Rime','Frost glaze'],
  'Witness brass': ['Emery','Optic','Witness brass','Sash'],
  'Thistle bark': ['Heartwood','Pike red','Muster pollen','Petal shadow','Briar thorn'],
  'Furlough fur': ['Dispatch paper','Red cord','Postal hide','Binding wool','Amber iris','Pupil'],
  'Braided hide': ['River pearl','Milk teeth','Throat','Spark'],
  'Breakroom fur': ['Clock brass','Ash iron','Ribbon','Harness','Blank tooth','Amber','Pupil','Spark','Lip','Silver','Claws','Copper','Dusk'],
  'Lampblack fleece': ['Tallow','Burning wick','Wax glow','Iris','Soot.001','Pupil'],
  'Rain slate': ['Gold iris','Pupil','Hanging drop','Dawn glint','Bargeboard'],
  'Storm copper': ['Verdigris','Slag','Brass vanes','Scar','Cloud spark'],
  'Antique oak': ['Candle eyes','Choir faces','Red brocade','Brass leaf','Tarnish'],
  'Burrow velvet': ['Copper','Verdigris','Rivet','Twine','Ribbon','Fray','Horn','Ash','Lip','Rose','Claw','Whisker'],
  'Votive pearl': ['Lost crown','Roots','Gilt','Cambric','Bead','Jet'],
  'Vigil hide': ['Gilt','Vellum','Candle eye','Vigil word bell'],
  'Votive silk': ['Living flame','Clock pearl','Wick','Wax','Oar gold','Harness','Acorn','Ash','Rose','Claw','Whisker'],
  'Pilgrim fleece': ['Chapel brass','Mother of pearl','Glass bead','Pupil','Copper iris','Goldwork'],
  'Vellum quills': ['Red ink','Pen nib','Sepia','Guild gilt','Testament leaf'],
  'Bedside down': ['Pearls','Stolen flame','Hot core','Oil wick','Amber eye','Thread gold'],
  'Pearl carapace': ['Bedside silk','Orel gold','Pearls','Candle eyes'],
  'Vigil word wool': ['Amber pearl','Ritual red','Faded note','Rain stain','Petition gold','Ox horn'],
  'Fringed chasuble': ['Lamp eyes','Ciborium','Aureole','Glow','Tarnished wire'],
  'Ablution pearl': ['Ocellus','Reflection.001','Lamp iris','Verdigris lace','White opal','Water bead'],
  'Ablution scale': ['Nacre','Cup gold','Copper iris','Wakewater','Dark pupil','Fang','Rose mouth','Fork tongue','Flange','Fissure'],
  'Cradle nacre': ['Sleeper gold','Wick','Pinhole','Seed pearl'],
  'Opal mantle': ['Liquid amber','Cornea','Guild gilt'],
  'Soot hide': ['Oiled chain','Broken brass','Paper edges','Clasp','Glyph'],
  'Cairn rough': ['Ash','Claw','Rose','Clock pearl','Whisker','Living fissure','Lichen','Crown slate','Fog quartz','Slate shade'],
  'Drowned brocade': ['Handbells','Gilt ribs','Rainstone','Cathedral bronze','Bell rope','Spray'],
  'Night chitin': ['Pine amber','Window light','Pitch','Fire seeds'],
  'Glasswood': ['Ossuary bronze','Violet pane','Thorns','Core amber','Living sap','Dark garnet'],
  'Funeral glaze': ['Abbey brass','Gilt seam','Violet coal','Aubergine','Overtone','Echo web','Black reliquary','Broken edge','Lip patina'],
  'Canticle basalt': ['Gilt lips','Iris','Pupil','Dentine','Throat'],
  'Violet tesserae': ['Bronze bore','Votive gold','Sung silver','Waking note','Pitch'],
  'Choir basalt': ['Void','Moon brass','Pitch','Crazing'],
  'Basilica bronze': ['Violet core','Choir flame','Litany','Ink'],
  'Knuckle': ['Bone soot','Old ivory','Ossuary brass','Tarnish','Tooth tip','Silver down'],
  'Fire iron': ['Soot.001','Copper rim','Pit tooth','Ember gap','White heat','Carbon','Rust welt'],
  'Silent nap': ['Gilded breath','Choir pearl','Undertone','Echostone'],
  'Veil weave': ['Ink','Afterimage','Silence','Bronze lid'],
  'Carrion enamel': ['Root dentin','Tarnished band','Suture','Black pulp','Crown stain'],
  'Ossuary bone': ['Pits','Teeth','Marrow pearls','Counting wire'],
  'Polished ilium': ['Cord','Patina','Pore','Chalk spur'],
  'Bell twill': ['Pitch','Frayed flax','Salt vein','Old chain','Bell pewter','Low brass','Clapper'],
  'Verdigris plate': ['Toll brass','Choir wire','Triune bells','Keyway'],
  'Frayed silt': ['Compass steel','Pale edge','Compass star','Falling salt','Twisted gold','Pupil'],
  'Brine skin': ['Pearl scute','Salt rime','Route brass','Blind slate','Oxide','Glint','Chain'],
  'Deep hull': ['Beacon','Sea glass','Tar','Red coral'],
  'Hospital linen': ['Tin','Leather','Old flame','Lamp glass','Wick','Nail'],
  'Ward plaster': ['Oak frame','Lamplight','Staff hands','Ward brass'],
  'Ledger ash': ['Label','Bone rail','Furniture brass','Seal','Polished knob','Chalk','Tar','Finger'],
  'Graven plaster': ['Parian dust','Struck bronze','Hinge pin','Bitumen','Witness chalk'],
  'Mercury': ['Well water','Pearl','Sight','Iris','Glint','Drain gold'],
  'Moonlit tide': ['Black water','Faces','Whitecaps','Last reflection'],
  'Mortuary tarp': ['Manifest','Cancelled','Cart brass','Lamp oil','Axle iron'],
  'Evacuation pall': ['Worn iron','Funeral brass','Curb wear','Ebon oak','Empty refuge','Lost mile'],
  'Foundry wool': ['Sedge stitch','Seam','Worn copper','Etched copper','Rust inlay','Condensation','Vapour'],
  'Ashen respirator': ['Bore','Last breath','Smoke','Bellows','Tithe silver','Restitution'],
  'Blue slate': ['Soot.001','Breath','Ledger','Blue fire'],
  'Salt scale': ['Violet seam','Rim alloy','Parched tendon'],
  'Cemetery loam': ['Root bark','Agaric ivory','Pale gill','Night soil','Spore pearl','Fungal vein'],
  'Barrow bark': ['Void','Spore','Chalk','Russet','Resin'],
  'Twisted willow': ['Tombstone','Silt','Names','Falling leaf','Saffron vein','Keeper light'],
  'Riveted iron': ['Pitch','Copper wire','Signal','Glass'],
  'Gate patina': ['Seven keys','Serrations','Escutcheon','Rust hinge'],
  'Rushlight hide': ['Throat white','Deer velvet','Cleft horn','Wet iris','Deep lashes','Inner shell','Bound rush','Tarnish','Tallow flame'],
  'Census vellum': ['Damson ink','Quill.001','Bill brass','Bone edge','Wax seal','Stamp','Glass eye','Celadon'],
  'Field hare': ['Copper','Aglet','Beech','Pupil','Glint','Velvet'],
  'Dappled mantle': ['Cast net','Drawstring','Reed knots','Amber','Wet pupil','Gleam'],
  'Tarn hide': ['Black pupil','Wicker','Reflections','Iris'],
  'Sedge shell': ['Pollen','Reed ties','Tortoise eye','River claws'],
  'Namesake blue': ['Oilskin','Silver fin','Writ pearl','Eel blood','Throat milk','Lost word','Flood pupil'],
  'Orchard wood': ['Scab','Dross metal','Burnish','Russet','Rind','Sepal','Blossom','Nectar'],
  'Fired clay': ['Mortar','Amber','Pupil','Glint','Talon'],
  'Soot fleece': ['Coal eye','Split hoof','Twisted horn','Firebrick','Coals','Smoke'],
  'Lacewing': ['Amber','Ice blue','Amber vein','Blue vein','Glass eye'],
  'Kiln panes': ['Hot eye','Brood glass','Brood core','Clasp iron'],
  'Pew oak': ['Burnished horn','Borer black','Pale shavings','Bench grain','Pew wax'],
  'Spiral pearl': ['Sand','Hour brass','Glazed copper','Aperture','Glass','Mantle','Tentacle','Iris'],
  'Plumage': ['Carmine','Taper','Gold','Glint','Pupil','Beeswax'],
  'Charcoal shell': ['Seed','Veined glass','Spurs','Obsidian','Glow','Eye'],
  'Velvet coat': ['Dawn','Star','Claw','Ink'],
  'Salt shrew': ['Red warp','Spindle','Rat eye','Halite'],
  'Clinker pine': ['Hull seam','Tarred oak','Ship nail','Silk root','Pearl seed'],
  'Sounding skin': ['Belly','Gill','Lip','Chain brass','Lead','Eye','Amber eye','Pennant','Coral'],
  'Sounding hide': ['Salt','Amber','Pupil','Glint','Iron'],
  'Bark fur': ['Pear','Bark seam','Bud','Petal','Hazel','Pupil'],
  'Sump hide': ['Iris','Black slit','Lichen','Wet hemp'],
  'Hearth down': ['Bone key','Paper rose','Rat eye','Wallpaper'],
  'Sow bristle': ['Tusk ivory','Gate iron','Coal hoof','Piglet down','Sow eye','Pin brass'],
  'Lichen mantle': ['Horn basalt','Slate cap','Living moss','Warm pore','Grazer eye','Thorn claw'],
  'Cairn mantle': ['Bedrock','Cinder','Nursery','Claw','Umber fur','Ember eye','Snout'],
  'Burial shale': ['New fracture','Flint heart'],
  'Obsidian velvet': ['Fissure','Coiled web','Mirror backing','Lead rim','Wick eyes','Orange throat'],
  'Ossuary nacre': ['Screech arc','Carrion eyes','Carrion plume','Carrion beak'],
  'Marrow shale': ['Vertebral ivory','Socket ink','Nerve rust','Nacre tooth','Spinal cord'],
  'Reliquary stone': ['Chitin','Edge gilt','Native nacre','Ligament','Ivory point'],
  'Tarred tow': ['Bell bronze','Hammered lip','Iron tongue'],
  'Illustrated weathered casting': ['Charcoal cast interior','Worn golden edges','Verdigris seams','Dawn'],
  'Flint mantle': ['Fire flake','Glassy edge','Soot pelt','Burnt iris','Deep claw'],
  'Barrow skin': ['Listening plate','Rings','Dark stone','Nose','Bark fur','Claw','Dust'],
  'Dispatch case': ['Folding writ','Order wax','Command thread'],
  'Tarnished seed': ['Reed','Frayed tip','Hemp cord','Charm face','Charm edge','Pinhole'],
  'Taster plate': ['Orange banked fire','Copper oxide','Polished iron wear','Ignition'],
  'Forge plate': ['Melt','Sun rim','Copper seam'],
  'Splinter oak': ['Bark','Sap gold','Glass iris','Dark grain','Cut wood'],
  'Vane glass': ['Gilt edge','Quill.001','Reflected finch','Ink feather','Spark'],
  'Ward linen': ['Ear canal','Pinna','Seam','Bell spoke','Cast iron','Gold rush'],
  'Weathered illustrated leather': ['Dark iron','Unlit lining','Wake','Engraved, tarnished fittings'],
  'Rag linen': ['Exhalation','Cold smoke','Unlit weave'],
  'Wind salt': ['Frosted ivory','White vein','Rift','Brine','Trail'],
  'Dead salt': ['Midnight arc','Incision','Rose quartz'],
  'Drowned iron': ['Signal red','Flaked paint','Frosted brass','Plumb','Rivets','Fog light'],
  'Shuttle plate': ['Silver dripping thread','Clear rain on silken sheets','Dew','Copper oxide'],
  'Cistern': ['Fired clay','Dark joint','Waxed cord','Rain pool','Wet enamel'],
  'Ration brown': ['Speckled flank','Cream wing','Ink bib','Dark eye','Iris','Worn brass.001','Black talon','Mark'],
  'Clasp case': ['Tyrian silk','Burr violet','Dew tips'],
  'Tarnished cuticle': ['Vein','Gossamer','Pollen','Amber','Eye','Lash'],
  'Kiln scale': ['Core','Soot.001','Fire','Leaf tip'],
  'Brackish scales': ['False shore','Undertow','Spindrift','Black pearl','Tarnished coral','Beacon'],
  'Ashbound clay': ['Hearth','Dying coal','Cinder bronze','Match','Fissure'],
  'Cairn shale': ['Coal vein', 'Quartz', 'Beak', 'Crevice'],
  'Vesper leather': ['Repousse', 'Embers', 'Benzoin', 'Myrrh', 'Ormolu', 'Moonstone', 'Cornea', 'Reflection'],
  'Reed paper': ['Court silk', 'Woven edge', 'Seal wax', 'Hot print', 'Throat pleats', 'Bellows light', 'Vellum mask', 'Amber'],
  'Orchard coat': ['Cleft hoof', 'Root bark', 'Splintered wood', 'Ibex velvet', 'Sable lids', 'Maw', 'Goat iris', 'Struck brass', 'Eye glint', 'Bitumen', 'Horn ridge', 'Horn growth', 'Crown wear', 'Briar red', 'Dark thorn', 'Dulled bronze', 'Fresh shoot'],
  'Cart brindle': ['Hackle tips', 'White hackles', 'Ridge', 'Nose pad', 'Snarling cheeks', 'Angry brow', 'Maw', 'Threat', 'Eye glint', 'Bitumen', 'Throat', 'Gum', 'Yellow enamel', 'Dulled bronze', 'Rim iron', 'Struck brass', 'Spoke wheel'],
  'Tawny mantle': ['Red shadow', 'Unstruck noon', 'Breast feathers', 'Feather spine', 'Soft down', 'Eye stripe', 'Cream tips', 'Blood iris', 'Maw', 'Eye glint', 'Bitumen', 'Brass beak', 'Cutting edge', 'Dulled bronze', 'Struck brass', 'Flight barbs', 'Scaly toes'],
  'Bitter Road coat': ['Dry hide', 'Mink', 'Horn', 'Velvet muzzle', 'Eye socket', 'Maw', 'Camel iris', 'Cinnamon', 'Eye glint', 'Bitumen', 'Tooth pouch', 'Braided cords', 'Bone', 'Quill', 'Carmine rope', 'Burnt glass', 'Last dose', 'Struck brass', 'Brine pillars', 'Salt edge', 'White crust'],
  'Tunnel fur': ['Muzzle skin', 'Eye fold', 'Coffin lettering', 'Maw', 'Eye glint', 'Nose rays', 'Sensitive ridges', 'Velvet gloves', 'Dark guard hairs', 'Digging claws', 'Horn lamellae', 'Worn ivory', 'Funeral linen', 'Linen weft'],
  'Ochre skin': ['Brass hinges', 'Gilt pin', 'Dark seams', 'Umber', 'Jet', 'Topaz', 'Catchlight'],
  'Black fleece': ['Frost', 'Clear ice', 'Frost wool', 'Clouded ice', 'Wet fur', 'Blind pearl', 'Maw', 'Rose hide', 'Ear', 'Snout', 'Eye glint', 'Black horn', 'Dulled bronze', 'Struck brass', 'Bell metal', 'Melted gold', 'Bitumen', 'Shed snow'],
  'Oil feathers': ['Dulled bronze', 'Struck brass', 'Hollow crown', 'Witness', 'Mercury', 'Glass flare', 'First peck', 'Last light', 'Iria sleeve', 'Bleached bone', 'Chalk', 'Horn', 'Bitumen', 'Cardinal eye', 'Jet', 'Eye glint', 'Old blood'],
  'Charcoal ruff': ['Hollow', 'Coals', 'Burnt ribs', 'Whisker', 'Clean air', 'White tile', 'Nose', 'Blind blue', 'Moonlit eye', 'Dogtooth', 'Horn claw', 'Paw pad', 'Smoke', 'Smoke edge', 'Black smoke', 'Maw', 'Tongue', 'Eye glint'],
  'Unlit silk': ['Cochineal', 'Garnet', 'Gold stitch', 'Lash', 'Eye white', 'Honey iris', 'Dulled bronze', 'Reflected red', 'Jet', 'Eye glint', 'Tear', 'Thread', 'Silver needle', 'Needle shadow', 'Struck brass', 'Taut loop'],
  'Coastal hide': ['Socket', 'Oxide teeth', 'Enamel points', 'Nacre.001', 'Foam', 'Tide', 'Receding water', 'Gothic fret', 'Thin water', 'Meniscus', 'Drain'],
  'Pearl shell': ['Patina', 'Struck brass', 'Dulled bronze', 'Seal wax', 'Opal', 'Inner light', 'Living flame', 'Crystal', 'Rim enamel', 'Dark well', 'Amber eye', 'Jet', 'Eye glint'],
  'Red sow': ['Cleft', 'Raw lip', 'Saliva', 'Gullet', 'Palate', 'Tooth', 'Clouded eye', 'Iris', 'Eye glint', 'Pore', 'Stubble', 'Pewter', 'Gilded edge', 'Muzzle', 'Ivory dish', 'Soup spoons', 'Dulled bronze'],
  'Riverstone': ['Lacquer eye', 'Lip', 'Iris', 'Brass', 'Pupil', 'Glint', 'Mouth', 'Pail', 'Heartwood', 'Stave ends', 'Hoop', 'Rivet', 'Rust', 'Handle', 'Key'],
  'Pearl coat': ['Rib', 'Nasal bone', 'Rift', 'Wine eye', 'Dulled bronze', 'Jet', 'Eye glint', 'Maw', 'Ivory hoof', 'Umber', 'Struck brass', 'Vigil light', 'Gauze', 'Chased gold', 'Smoke'],
  'Cloister shell': ['Old copper', 'Fire under ash', 'Ash vents', 'Dulled bronze', 'Struck brass', 'Maw', 'Cardinal eye', 'Jet', 'Eye glint', 'Cast bell', 'Bitumen', 'Gold thread', 'Ochre', 'Black velvet', 'Velour'],
  'Promise slabs': ['Dark socket', 'Amber eye', 'Jet', 'Eye glint', 'Inscribed tusk', 'Amber seam', 'Furrow light'],
  'Mile marker': ['Flax', 'Twine', 'Warm nose', 'Fold', 'Hazel', 'Jet', 'Eye glint', 'Mile marker', 'Marker stripe', 'Milestone numerals', 'Yellow lichen', 'Madder cloth', 'Madder', 'Oiled hide', 'Dulled bronze', 'Struck brass', 'Worn felt', 'Travellers lamp', 'Wick', 'Hoofprint', 'Measure'],
  'Ivory cicada': ['Jet', 'Eye glint', 'Scarlet tymbal', 'Veins', 'Wet red', 'Shutter frame', 'Struck brass', 'Wrought iron', 'Choir motes', 'Choir dust', 'Exhalation', 'Husk'],
  'Nave vestments': ['Marbled skin', 'Fissure', 'Faded brass', 'Calcite', 'Air in water', 'Compline', 'Dripping rain', 'Runoff', 'Gilt thread', 'Procession rain', 'Bay shade', 'Bay reflection'],
  'Slate mantle': ['Dulled bronze', 'Amber eye', 'Jet', 'Eye glint', 'Laid paper', 'Vermilion edge', 'Scorched oak', 'Struck brass', 'Bitumen', 'Carmine seal', 'Pewter', 'Radula', 'Aged silver'],
  'Leopard flanks': ['Jet', 'Maw', 'Blood gill', 'Inner lips', 'Bone', 'Fare', 'Dulled bronze', 'Struck brass', 'Tarred chine', 'Wet oars', 'Coin light', 'Reflected toll', 'Brackish water', 'Spray', 'Bubble', 'Eye glint'],
  'Blue flame': ['Blue flame', 'Candle flame', 'Candle heart', 'Chandler reflection', 'Beeswax', 'Cooling wax', 'Liquid wax'],
  'Midnight grain': ['Midnight grain', 'Hourglass', 'Inner chamber', 'Amber lip', 'Reflection.001', 'Gold sand', 'Sunlit sand', 'Old gold'],
  'Mineral glass': ['Mineral glass', 'Mirage', 'Brine', 'Turquoise', 'Opaline', 'Spray', 'Sun glare', 'Calcite'],
  'Hammered chalice': ['Hammered chalice', 'Gilded edge', 'Old solder', 'Gold pool', 'Conch enamel', 'Rosette', 'Pilgrim shell', 'Vermilion cross', 'Sanctuary linen', 'Seal pits', 'Seal rays', 'Wet folds', 'Cavity'],
  'Warded key': ['Hide', 'Vitreous', 'Warded key'],
  'Orchard sable': ['Copper bloom', 'Heartwood', 'Rim light', 'Boundary', 'Patinated brass', 'Gorge', 'Dew', 'Bottle rim', 'Apple blossoms', 'Stamens', 'Cider'],
  'Mirage sky': ['Mirage sky', 'Mirror rim', 'Auburn iris', 'Kohl', 'Dark pupil', 'Light in eyes', 'Obsidian bill', 'Suncloth', 'Madder', 'Sun gold', 'High sun', 'Sun halo'],
  'Amber shell': ['Torn crust', 'Soft bread', 'Crust light', 'Bread steam', 'White vapour', 'Worn edge', 'Cup', 'Old christening linen', 'Twine', 'Dark plait', 'Pearl', 'Worn beak', 'Eye light', 'Outer iris'],
  'Ochre': ['Tarnished brass', 'Vitreous', 'Illuminated petition'],
  'Veil haunch': ['Second shadow', 'Silver lining', 'Outline eye', 'Salt paper', 'Fold reverse', 'Faded size', 'Tarnished edge', 'Leather', 'Moonstone', 'Evening paper'],
  'March flax': ['Gilt', 'Vitreous', 'Mother of pearl'],
  'Brindled coat': ['Cloister glass', 'Bottle rim', 'Window light', 'Deep green', 'Waterline', 'Rolled linen', 'Sleeve', 'Cataract', 'Patinated brass'],
  'Lime plumage': ['Chalk', 'Steel trowel', 'Mason stripe', 'Mason tabard', 'Mottled parchment', 'Seal wax', 'Seal pattern', 'Sealing tape', 'Gilt edge', 'Worn gold'],
  'Blackthorn': ['Fire copper', 'Vitreous'],
  'Banked coals': ['Fever', 'Toll', 'Hob', 'Cinders', 'A cold grate'],
  'Salt carapace': ['Elsewhere', 'Eastward ray', 'Old gold', 'Burnished lip', 'Tarnished filigree'],
  'Hammered thimbles': ['Gorge', 'Cornea', 'Reflection', 'Opal', 'Worn brass'],
  'Road mantle': ['Striped awning', 'Needle edge', 'Wagon red', 'Quill', 'Iris'],
  'Brittle leaf': ['Chaff', 'Red leaf', 'Amber'],
  'Ivory comb': ['Smoked glass', 'Ivory comb', 'Chalk'],
  'Orange keratin': ['Black mask', 'Orange keratin', 'Quartz', 'Winter white'],
  'Ochre lichen': ['Chalk', 'White oak', 'Ochre lichen'],
  'Thistle fleece': ['Damson horn', 'Horn rim', 'Horn furrow', 'Amber iris', 'Thorn', 'Burr', 'Pollen', 'Thistle down'],
  'Tarnished weft': ['Pitch stripe', 'Pulled thread', 'Saffron warp', 'Mulberry', 'Mulberry.001'],
  'Ridge velvet': ['Polished tine', 'Old hoof', 'Autumn iris'],
  'Bare metal': ['Bare metal', 'Iron oxide', 'Shell', 'Wet iron'],
  'Road wolf': ['Ochre ruff', 'Hooked horn', 'Claw edge', 'Golden iris'],
  'Slate shale': ['White veins', 'Phosphor root'],
  'Clouded iris': ['Clouded iris', 'Lock', 'Claw', 'Vessel'],
  'Red kiln': ['Crushed tile', 'Dry grout', 'Old threads'],
  'Reflected torch': ['Ripple', 'Foam', 'Floodwater', 'Undertow', 'Reflected torch', 'Wet iron'],
  'Wet tooth': ['Wet tooth', 'Amber', 'Hinge', 'Mouth'],
  'Sclerotium': ['Lantern roe', 'Luciferin', 'Sporelight', 'Luminous beads', 'Luminous threads'],
  'Gutter flax': ['Button brass', 'Black stitch', 'Frayed madder'],
  'Lamp iris': ['Lamp iris', 'Nose leather', 'Fugitive shadow', 'Cornea', 'Reflection'],
  'Drawn copper': ['Rolled edge', 'Malachite', 'Chrysocolla', 'Worn brass'],
  'Wet mantle': ['Wet seam', 'Mucus', 'Kiln brick', 'Old lime'],
  'Slipway down': ['Dun web', 'Lacquer bill', 'Bill ridge', 'Sea scar'],
  'Shipwright oak': ['Tarred hemp', 'Cold iron', 'Fresh rust', 'Smoked brass'],
  'Sea fog': ['Cold breath', 'Edges', 'Membrane', 'Baleen', 'Void'],
  'Burnished ash': ['Tin', 'Tooth root', 'Red shell'],
  'Tar hide': ['Tar bubbles', 'Oil flash', 'Pitch spots', 'Wake', 'Iris spark'],
  'Cured blue': ['Night enamel', 'Cray red', 'Wet iron'],
  'Harbor scales': ['Navy sailcloth', 'Bleached hemp', 'Twine', 'Oxidized eyelet'],
  'Quayside brindle': ['Hemp', 'Rawhide', 'Grommet', 'Ear tag', 'Incisor'],
  'Yellow lichen': ['Wet iron', 'Pitted rust', 'Worn brass'],
  'Dock copper': ['Brass ribs', 'Braided wick', 'Lamp soot', 'Veined silk', 'Hot amber', 'Wick light'],
  'Storm skin': ['Pale shell', 'Wet sand', 'Sea foam', 'Tooth root'],
  'Bottle ribs': ['Orange feeler', 'Feeler tip', 'Stalk stripe'],
  'Herringbone': ['Deep ink', 'Rays', 'Silver ring', 'Milk pearl', 'Veil membrane'],
  'Cobalt glaze': ['Blue white', 'Bone china', 'Quill', 'Cobalt glaze'],
  'Sandcast': ['Limestone', 'Broken tips', 'Foam', 'Nacre'],
  'Veil pinions': ['Chalk bill', 'Bill seam', 'Amber float', 'Ochre edge', 'Storm wrack', 'Fronds'],
  'Wet seal': ['Canine', 'Water', 'Quill', 'Dark gum', 'Hazel', 'Reflection'],
  'Black satin': ['Frill lining', 'Organza', 'Pearly ruffle', 'Violet hem'],
  'Storm coat': ['Saltwater', 'Canine', 'Iridescence', 'Dog whelk', 'Calcite', 'Dark gum', 'Sunset'],
  'Tide stripes': ['Sea olive', 'Pneumatocyst', 'Nose', 'Ivory', 'Shell'],
  'Dry burs': ['Rust vanes', 'Gnomon line', 'Tarnished copper', 'Salt'],
  'Sun split willow': ['Cracked porcelain', 'Tea stains', 'Chips'],
  'Warty mantle': ['Throat lens', 'Salt'],
  'Rear brindle': ['Lather', 'Canine', 'Sunset', 'Salt', 'Dark gum', 'Halite'],
  'Dry capsules': ['Parchment', 'Rattle seed', 'Salt crystals'],
  'Flecked mantle': ['Noon', 'Dune silver', 'Nacre', 'Satin gold'],
  'Copper sails': ['Vermilion', 'Ochre'],
  'Brass carapace': ['Meniscus', 'Glint', 'Rolled gold', 'Salt'],
  'Bone scales': ['Salt crust', 'Chalk edge', 'Flint', 'Flint dark', 'Gum'],
  'Winter pelage': ['Soot', 'Casing', 'Prism', 'Rime', 'Halite', 'Salt'],
  'Celadon': ['Oxidised green glaze', 'Celadon', 'Earthenware', 'Worn brass'],
  'Rippled mantle': ['Red cord', 'Dyed silk', 'Twine', 'Deep throat', 'Gloss', 'Striae'],
  'Flight feathers': ['Red wax', 'Stamp', 'Burgundy', 'Old brass'],
  'Silver patagium': ['Silver dust', 'Powder'],
  'Abbey vellum': ['Silk'],
  'Deckle': ['Deckle', 'Manuscript ink'],
  'Abbey scales': ['Brass flute', 'Rolled brass', 'Pipe cavity', 'Bass stop', 'Reply'],
  'Pall': ['Empty chapel', 'Standing air', 'Refracted rim', 'Harmonic', 'Broken wave'],
};

function createCoat(model) {
  model.updateWorldMatrix(true,true);
  const inverse = model.matrixWorld.clone().invert();
  const parts = [];
  let box;
  model.traverse(mesh => {
    if (!mesh.isMesh || !mesh.geometry.attributes.position) return;
    const transform = inverse.clone().multiply(mesh.matrixWorld);
    if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
    const bounds = mesh.geometry.boundingBox.clone().applyMatrix4(transform);
    if (box) box.union(bounds);
    else box = bounds;
    parts.push({ mesh, original:mesh.material, transform });
  });
  if (!box || box.isEmpty()) return;
  const size = box.getSize(box.min.clone());
  const center = box.getCenter(box.min.clone());
  const scale = Math.max(size.x,size.y,size.z,1e-5);
  const names = new Set(parts.flatMap(({original})=>[original].flat().map(m=>m?.name)));
  const protect = new Map();
  const keep = new Set();
  if (names.has('Cinder crow')) {
    protect.set('Cinder crow', /^(Head|Jaw|Cheek[.]?-?1|Dorsal[ _]detail)$/);
    for (const name of ['Chipped slate','Ash','Quill','Wattle']) keep.add(name);
  }
  if (names.has('Smoke stained coat')) {
    keep.add('Glaze');
    for (const name of ['Smoke stained coat','Ash hock','Mottled horn','Cinder grey']) {
      protect.set(name, /^Pipe/);
    }
  }
  if (names.has('Cooling crust')) protect.set('Garnet', /^Head$/);
  // The attack cues use the original paint even on a ranked coat.
  // Scope common names such as Powder to the rig that uses them as a cue.
  for (const [signature,details] of Object.entries(warningMaterials)) {
    if (!names.has(signature)) continue;
    for (const name of details) keep.add(name);
  }
  // Measure rank height on the shell or torso, away from extended wings
  // and fins. Use the same rest-space position throughout each animation.
  // Only the cap can carry all three rank bars above the protected gills.
  // The nautilus carries rank on the spiral, above the brass aperture.
  const crest = names.has('Spiral pearl') ? .725 : names.has('Cemetery loam') ? .887 : names.has('Midnight grain') ? .402 : names.has('Black satin') ? .851 : names.has('Broken gray roofing slate') ? .795 :
    names.has('Compound violet') ? .35 : names.has('Sea glass') ? .446 : .59;
  const uniforms = {
    coatAspect: {value:scale/Math.max(size.y,1e-5)},
    coatCrest: {value:crest},
  };
  // Mist Hare uses dim emission for moonlight across the fur. Its bright
  // whiskers, luminous tips and separate shadow still keep their own light.
  const moonlitFur = names.has('Veil haunch') ? new Set([
    'Veil haunch','Marbled veil','Gossamer','Tidal blue','Guard hairs','Moonlit face',
  ]) : null;
  const clones = [];
  for (const {mesh,original,transform} of parts) {
    transform.setPosition(center.clone().setFromMatrixPosition(transform).sub(center));
    transform.multiplyScalar(1/scale);
    const dye = material => {
      // The rook's entire wing and body are made of enamel. Its roots,
      // sutures and stained crown are separate protected materials.
      if (!material?.isMeshStandardMaterial ||
          (detail.test(material.name) && material.name !== 'Carrion enamel') ||
          accent.test(material.name) || keep.has(material.name) ||
          (material.emissive.getHex() && !moonlitFur?.has(material.name)) || material.emissiveMap) return material;
      const clone = paint(material,uniforms,transform,jointMask(mesh,protect.get(material.name)));
      clones.push(clone);
      return clone;
    };
    if (Array.isArray(original)) {
      const dyed = original.map(dye);
      if (dyed.some((m,i) => m !== original[i])) mesh.material = dyed;
    } else mesh.material = dye(original);
  }
  if (!clones.length) return;
  return { parts, clones, uniforms };
}

/** Apply to a loaded GLTF.scene. Call with the model alone to restore and dispose. */
export function applyBeastVariant(model,region='original',tier=1) {
  const place = places.find(x=>x[0]===region);
  if (!place && region!=='original') throw RangeError('Unknown beast region '+region);
  tier = Number(tier);
  if (!beastTiers.some(x=>x.id===tier)) throw RangeError('Unknown beast tier '+tier);
  let coat = coats.get(model);
  if (!place && tier===1) {
    if (coat) {
      for (const {mesh,original} of coat.parts) mesh.material = original;
      for (const m of coat.clones) m.dispose();
      coats.delete(model);
    }
    return;
  }
  if (!coat) {
    coat = createCoat(model);
    if (!coat) return;
    coats.set(model,coat);
  }
  const {uniforms,clones} = coat;
  const color = hex => clones[0].color.clone().setHex(hex);
  const [, , motif, shade, body, light, scale, glow] = place || ['', '', 0, 0, 0, 0, 1, 0];
  const values = {
    coatMotif:motif, coatScale:scale, coatGlow:glow,
    coatShade:color(shade), coatBody:color(body), coatLight:color(light),
    coatBars:tier-1, coatMetal:color([0,0,0xd96a38,0xbde4ff,0xffc039][tier]),
  };
  // Three retains the compiled shader's uniform references across selections.
  for (const [key,value] of Object.entries(values)) {
    uniforms[key] ??= {};
    uniforms[key].value = value;
  }
}
