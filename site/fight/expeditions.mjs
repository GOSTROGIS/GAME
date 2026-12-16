import { gameStorage } from './platform/storage.mjs';
// Every floor is a full Yard encounter. Floor numbers double as mastery depths,
// so preserve route IDs and order across content updates.
function route(id,name,region,lore,hazard,stages){
  const floors=stages.map(([opponent,name,lore,place=region],i)=>({
    opponent,name,lore,region:place,tier:i+1,hazard
  }));
  return {id,name,region,lore,floors};
}

export const dungeons=[
  route('reed-tithe','The Reed Tithe','Dunmire',
    'Sister Sile lost a patient at the sluice. The ferryman still collects a fare for the empty seat.',
    'Bog gas blooms underfoot. Leave the red pool before it bursts.',[
      ['ferry_pike','The Empty Seat','A coin in the pike’s cheek bears the date of tomorrow’s crossing.'],
      ['rush_loom_spider','The Sail Loft','A strand of wet silk runs through the holes left by a stolen page.'],
      ['drowned_deacon','Choir Below Water','Each fish in the halo carries one letter from the discharge book.'],
      ['mother_of_reeds','The First Bundle','The Mother keeps the page rolled inside her oldest rib. It bears the seal of Hollow Abbey.']
    ]),
  route('silent-index','The Silent Index','Hollow Abbey',
    'The page arrived blank. Hold it to a bell and the names come back, one peal at a time.',
    'Two bells strike the same spot. Stay clear for the wider echo.',[
      ['lacquer_centipede','Binding Room','A hundred lacquer feet have walked the missing line into the wax.'],
      ['pew_rail_ram','Aisle of Witnesses','The pews are cut from the ferry that brought the first fever upriver.'],
      ['gatewarden_nhal','The Unlit Door','Nhal’s key casts a shadow of its own. It points beneath the travelling ward.'],
      ['abbot_of_exact_words','The Last Clause','Between the Abbot’s teeth lies the order to send every discharged name to the Kiln.']
    ]),
  route('second-fever','The Second Fever','Smothered Kiln',
    'Vesper hears a patient calling from a cold hearth. His name is the last on the Abbey’s list.',
    'A line of grates flares. Cross the red row before ignition.',[
      ['hearthworm','The Empty Chair','Under the chair a child has drawn the house as it stood before the fever.'],
      ['sump_ox','The Glass Drain','A strip of Sile’s sleeve floats in the horn. The patient has stitched his name into its hem.'],
      ['hush_ape','Listening Gallery','Each footfall wakes the voice beneath the floorboards. Vesper knows the voice now.'],
      ['vathriel','The Answering Bell','The prince opens his second mouth. The patient asks Vesper to strike his name from the book.']
    ]),
  route('third-knot','The Third Knot','Veil Coast',
    'Dolly set one bowl aside for the lost traveller. Come morning, three wet spoons lay beside it.',
    'Three tide marks burst in turn. Move towards the blue lamps to escape.',[
      ['brackish_mimic','A Harbour in Miniature','Three little boats knock against the quay on its back. One carries a reel of line.'],
      ['bessie_surl','The Seventh Tide','Bessie unwinds her line. Each arm’s length gives her another breath and puts out a light on the winter shore.','Gloamharbor'],
      ['harlowe_nitt','The Inland Light','Harlowe lifts his lantern. The wrecks spell his son’s name three times. Only the oldest hull still has a keel.','Veil Coast Frontier'],
      ['liria_whelp','The Birth Cord','Liria ties a third knot. Three voices call her Mother. The middle one remembers what Dolly put in the broth.']
    ]),
  route('borrowed-pulse','The Borrowed Pulse','Cinderward',
    'Three patients signed the same hand into the Hospice. The admission book lists three names and one heartbeat.',
    'Wait inside the pink ring. Cross its rim as it fades, before the cyan heart bursts.',[
      ['avice_quoin','Admission by Proxy','Avice opens her brass jaw. Three green ribbons unroll from it, each bearing the same pulse in a different hand.'],
      ['hesk_runnel','The Sleeping Boiler','Hesk hears the sigh before the gauge moves. The pressure line runs all the way to the salt flats.'],
      ['vexen_orris','Choir of One','Vexen sings the names in seven voices. In the glass three patients mouth the words. A fourth holds her breath.','Mirror-Salt Waste'],
      ['sethra_flux','The Pulse Vault','The empty ribs turn. Behind them a woman in a green ribbon taps a beat on the pane. The city answers before the vial can.','Mirror-Salt Waste']
    ]),
  route('wax-chart','The Wax Chart','Hollow Abbey',
    'The seventh patient asked for a way home. Ada copied the streets from his palm onto a page still warm from the press.',
    'Four candle marks surround your feet. Leave through a gap before the centre flares.',[
      ['ada_quill','The Palm Reader','Ada wrote an address in the margin. The ink is dry, but a tiny door opens when the bell sounds.'],
      ['elian_toll','One Peal Short','Elian holds the clapper still on the seventh stroke. Through the open door you can hear someone setting a table.'],
      ['tomas_vane','The Paper Bridge','A river runs off the map onto the floor. A trail of warm drops leads upstream to the infirmary kitchen.'],
      ['mother_tallow','Supper for Seven','Tallow has set seven places. She lifts the spoon to her lips. Six candles go out. The seventh burns in a house you can now find without the map.']
    ]),
  route('missing-rest','The Missing Rest','Cinderward',
    'Dolly’s middle voice asks for Bram’s stew. In the hearth of the old ward, six spoons start tapping in time.',
    'Leave the cyan disc. Once it fades, step back into the hollow or clear the pink ring.',[
      ['bram_kettle','Supper for Seven','Bram serves six furnace hands. A seventh spoon taps against the gold tooth in his crucible.'],
      ['orik_senn','The Cold Crucible','Orik pries the tooth free. Every new hand at the Rivet Hospice writes the same name in the ash. Vathriel.'],
      ['dravik_soot','The Fitting Room','Dravik plays the tune he wrote for Eira. The brass fingers play it back without the pause where he leans in to kiss her.'],
      ['nyx_vey','The Cracked Pane','Nyx is one stroke from copying the last saint’s name. Eira kisses Dravik in the missing rest. Six workers lift their own hands and close the shutter.','Mirror-Salt Waste']
    ])
];

const prefix='hollow-march:expeditions:v1:';

// A checkpoint identifies the next floor. Completing a route opens a new
// circuit, while mastery retains first-clear records across all circuits.
export function createExpeditions(storage){
  const records=new Map();
  const attempts=new WeakMap();
  function status(playerId,id){
    const dungeon=dungeons.find(route=>route.id===id);
    if(!dungeon)return null;
    const key=prefix+playerId+':'+id;
    if(!records.has(key)){
      let data,saved=true;
      try{
        data=JSON.parse((storage??gameStorage()).getItem(key));
      }catch{saved=false;}
      const depth=Number.isInteger(data?.depth)&&data.depth>=1&&data.depth<=dungeon.floors.length?data.depth:1;
      const clears=Number.isSafeInteger(data?.clears)&&data.clears>=0?data.clears:0;
      records.set(key,{depth,clears,saved});
    }
    const record=records.get(key);
    return {...record,dungeon,floor:dungeon.floors[record.depth-1]};
  }

  function prepare(world,id,custom){
    const state=status(world.playerId,id);
    if(!state||attempts.has(world))return world;
    const {depth,floor,clears}=state;
    // A changed selector or stale load must never credit a different encounter.
    if(world.opponent!==floor.opponent||world.enemy.stats.tier!==floor.tier)return world;
    // Named fighters guard the last floor only on their own routes.
    // Copying the boss role onto this encounter keeps free duels unchanged.
    if((id==='third-knot'||id==='missing-rest'||id==='wax-chart'||id==='borrowed-pulse')&&depth===state.dungeon.floors.length){
      world.enemy.bossPhase=1;
      world.enemy.stats.group='bosses';
    }
    world.region=floor.region;
    world.dungeon=id;
    world.depth=depth;
    attempts.set(world,{playerId:world.playerId,id,depth,clears,custom,timer:4.5-.45*depth,wave:0});
    return world;
  }

  function finish(world){
    const attempt=attempts.get(world);
    if(!attempt||world.phase!=='won')return '';
    attempts.delete(world);
    const {playerId,id,depth,clears,custom}=attempt;
    if(custom)return 'Practice · Checkpoint unchanged';
    const state=status(playerId,id);
    if(state.depth!==depth||state.clears!==clears||world.playerId!==playerId||
      world.opponent!==state.floor.opponent||world.dungeon!==id||world.depth!==depth)return '';
    const final=depth===state.dungeon.floors.length;
    const next={depth:final?1:depth+1,clears:final?Math.min(Number.MAX_SAFE_INTEGER,clears+1):clears};
    const key=prefix+playerId+':'+id;
    let saved=true;
    try{
      (storage??gameStorage()).setItem(key,JSON.stringify(next));
    }catch{saved=false;}
    records.set(key,{...next,saved});
    const result=final?state.dungeon.name+' cleared ×'+next.clears:'Next · '+state.dungeon.floors[depth].name;
    return result+(saved?'':' · Session only');
  }

  // Use the same red seals, hit checks, resistances, guard and dodge windows
  // as boss rites. The target is recorded once, including for delayed echoes.
  function tick(world,dt){
    const attempt=attempts.get(world);
    if(!attempt||world.phase!=='playing')return;
    attempt.timer-=dt;
    if(attempt.timer>0)return;
    const {depth,id}=attempt;
    attempt.timer+=7-.65*depth;
    const {x,z}=world.player;
    const damage=6+depth*2;
    function seal(x,z,radius,duration){
      world.sigils.push({x,z,radius,duration,remaining:duration,damage,hostile:true});
    }
    if(id==='reed-tithe'){
      seal(x,z,1.1+.21*depth,1.9-.1*depth);
    }else if(id==='borrowed-pulse'){
      // The outer command lands first. The centre stays safe through
      // that strike, then bursts one walking interval later.
      const beat=1.42-.065*depth;
      const radius=1.04+.075*depth;
      world.sigils.push(
        {x,z,inner:radius,radius:radius*2.9,duration:beat,remaining:beat,damage,hostile:true,signal:'command',delay:0},
        {x,z,radius,duration:beat+1.13,remaining:beat+1.13,damage,hostile:true,signal:'record',delay:beat}
      );
    }else if(id==='wax-chart'){
      // Anchor the candle cross to one footprint. The next cross rotates
      // by half a gap. Separate the discs so one step costs at most one hit.
      const angle=(attempt.wave++%2)*Math.PI/4;
      const fuse=1.72-.12*depth;
      seal(x,z,.84,fuse+.41);
      for(let i=0;i<4;i++){
        const a=angle+i*Math.PI/2;
        seal(x+1.61*Math.cos(a),z+1.61*Math.sin(a),.55+.041*depth,fuse);
      }
    }else if(id==='missing-rest'){
      // Nyx records a position in cyan, then commands the ring around it.
      // The second mark is visible from the outset. The rest is long enough
      // for an overloaded fighter to walk one radius back to the centre.
      const beat=1.42-.08*depth;
      const radius=.87+.07*depth;
      world.sigils.push(
        {x,z,radius,duration:beat,remaining:beat,damage,hostile:true,signal:'record'},
        {x,z,radius:radius*8/3,inner:radius,duration:beat+1.14,remaining:beat+1.14,
          damage,hostile:true,signal:'command',delay:beat}
      );
    }else if(id==='third-knot'){
      // Start where the traveller stands, then pull towards open ground.
      // Space the three circles a little over one diameter apart.
      const side=x>0?-1:1;
      for(let i=0;i<3;i++)seal(x+side*1.52*i,z,.74,1.18+i*.58);
    }else if(id==='silent-index'){
      seal(x,z,.86,1.3);
      seal(x,z,1.32+.16*depth,2.3);
    }else{
      // Alternate rows with columns. Keep the centres one diameter apart
      // so touching two neighbouring grates cannot double the burn.
      const vertical=attempt.wave++%2===0;
      const radius=.76+.045*depth;
      const span=vertical?2.8:4.6;
      const count=Math.ceil(span/radius);
      for(let i=0;i<count;i++){
        const offset=(i-(count-1)/2)*(2*radius+.02);
        seal(vertical?x:offset,vertical?offset:z,radius,1.8-.08*depth);
      }
    }
  }
  return {status,prepare,finish,tick};
}
