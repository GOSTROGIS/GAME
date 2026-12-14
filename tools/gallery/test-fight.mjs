import frontier from '../../packages/content/src/frontier-bestiary.json' with {type:'json'};
import procession from '../../packages/content/src/saint-procession.json' with {type:'json'};
import {ORIGINS} from '../../src/data/character.js';
import {BESTIARY} from '../../packages/content/src/bestiary.data.js';
import {legacyProfiles} from '../../site/fight/legacy-opponents.mjs';
import assert from 'node:assert/strict';
import {encounter,step} from '../../site/fight/encounter.mjs';
const neutral={x:0,z:0,attack:false,dodge:false};
const advance=(w,frames,input=neutral)=>{for(let i=0;i<frames;i++)step(w,input,1/60);};
const begin=()=>Object.assign(encounter(),{phase:'playing'});
// Quick enemies can move out of a stationary mark before it erupts. A projectile
// fired from the same opening position should catch their approach.
for(const [playerId,enemy] of [['redaction_warden','urn_moth'],['tally_corpse','ridgecock']]){
  for(const art of ['magic','ranged']){
    const duel=Object.assign(encounter(enemy,{playerId}),{phase:'playing'});
    const initial=duel.enemy.hp;
    advance(duel,1,{...neutral,[art]:true});
    if(art==='magic'){
      advance(duel,30);
      const [seal]=duel.sigils;
      assert(seal && !seal.hostile);
      const {x,z,radius}=seal;
      for(let i=0;i<60 && duel.sigils.includes(seal);i++)advance(duel,1);
      assert(!duel.sigils.includes(seal));
      assert.equal(seal.x,x);
      assert.equal(seal.z,z);
      assert(Math.hypot(duel.enemy.x-x,duel.enemy.z-z)>radius);
      assert.equal(duel.enemy.hp,initial);
    }else{
      advance(duel,90);
      assert(duel.enemy.hp<initial);
    }
  }
}
const movement=begin();advance(movement,10,{...neutral,x:1});assert(movement.player.x>-2.4);assert.equal(movement.player.clip,'Move');
movement.phase='paused';const frozen=JSON.stringify(movement);advance(movement,120);assert.equal(JSON.stringify(movement),frozen);
const miss=begin();advance(miss,1,{...neutral,attack:true});advance(miss,36);assert.equal(miss.enemy.hp,115);
const hit=begin();hit.enemy.x=-.55;hit.enemy.z=hit.player.z;hit.enemy.cooldown=1.5;
advance(hit,1,{...neutral,attack:true});advance(hit,30);assert.equal(hit.enemy.hp,115);
advance(hit,4);assert.equal(hit.enemy.hp,92);assert.equal(hit.enemy.clip,'Hit');advance(hit,8);assert.equal(hit.enemy.hp,92);
const dodge=begin();dodge.enemy.x=-.95;dodge.enemy.z=dodge.player.z;advance(dodge,20);assert.equal(dodge.enemy.clip,'Attack');
advance(dodge,1,{...neutral,z:1,dodge:true});assert.equal(dodge.player.clip,'Dodge');advance(dodge,12);assert.equal(dodge.player.hp,100);
advance(dodge,4);assert.equal(dodge.player.clip,'Idle');
const defeat=begin();advance(defeat,1300);assert.equal(defeat.phase,'lost');
assert.deepEqual([defeat.player.clip,defeat.enemy.clip],['Yield','Victory']);
const win=begin();for(let i=0;i<5000&&win.phase==='playing';i++){
  const d=Math.hypot(win.player.x-win.enemy.x,win.player.z-win.enemy.z);
  step(win,{...neutral,attack:d<2.6},1/60);
}assert.equal(win.phase,'won');
assert.deepEqual([win.player.clip,win.enemy.clip],['Victory','Yield']);
console.log('Fight simulation passed movement, pause, whiff, timed impact, single damage, hit reaction, evasion, victory and defeat.');
const setVesper=()=>{
  const w=Object.assign(encounter('vesper-cant'),{phase:'playing'});
  w.player.x=0;w.player.z=0;w.enemy.x=0;w.enemy.z=2.5;
  advance(w,1);assert.equal(w.enemy.clip,'Attack');return w;
};
const still=setVesper();advance(still,59);assert.equal(still.player.hp,100);
advance(still,4);assert.equal(still.player.hp,68);advance(still,20);assert.equal(still.player.hp,68);
const escape=setVesper(),locked=escape.enemy.angle;advance(escape,39,{...neutral,x:1});
assert.equal(escape.enemy.angle,locked);advance(escape,30);assert.equal(escape.player.hp,100);
const roll=setVesper();advance(roll,54);advance(roll,1,{...neutral,dodge:true});advance(roll,9);assert.equal(roll.player.hp,100);
console.log('Last Absolution passed locked aim, one-second warning, single impact, sidestep and evade.');

import {marchOpponents,yardEntry} from '../../site/fight/march-opponents.mjs';
const roster=Object.keys(marchOpponents);
for(const key of ['alma_tern','joss_ell','mavis_latch','bodil_knell','cinder_snout','hearth_draft'])
  assert(roster.includes(key),key+' missing from the yard');
const sample=marchOpponents.alma_tern;
const entry=(hash,frames)=>yardEntry({id:'alma_tern'},'people',{webgl:true,sha256:sample.sha256},
  {sha256:hash},{key:sample.key,frames},'test');
assert.equal(entry('old review',sample.frames),null);
assert.equal(entry(sample.sha256,{...sample.frames,Victory:0}),null);
assert.throws(()=>encounter('unreviewed'));
for(const [id,profile] of Object.entries(legacyProfiles)){
  const beast=BESTIARY.some(row=>row.id===id)||procession.beasts.some(row=>row.id===id)||
    frontier.some(family=>family.forms.some(row=>row.id===id));
  const origin=ORIGINS.find(row=>row.id===id);
  if(origin){
    assert.equal(profile.group,'origins');
    assert.equal(profile.name,origin.label);
  }
  const key=(origin?'origins/':profile.register?'register/':beast?'bestiary/':'cast/')+id;
  const model={sha256:'revision',webgl:true,model:'fixture.glb'};
  const frames={...sample.frames,Attack:profile.move[0]+12};
  const trial=(review,ledger)=>yardEntry({id,...profile},profile.group,model,review,ledger,'test');
  assert.equal(trial(undefined,{key,frames}),null);
  assert.equal(trial({sha256:'old'},{key,frames}),null);
  assert.equal(trial(model,{key:sample.key,frames}),null);
  const other=(key.startsWith('cast/')?'bestiary/':'cast/')+id;
  assert.equal(trial(model,{key:other,frames}),null);
  assert.equal(yardEntry({id,...profile},'people',model,model,{key,frames},'test'),null);
  assert.equal(trial(model,{key,frames:{...frames,Victory:0}}),null);
  assert.equal(trial(model,{key,frames}).impact,profile.move[0]/24);
  assert.ok(trial(model,{key,frames}).url.endsWith("/test/actor-production/fixture.glb"));
  model.archiveRevision="a".repeat(40);
  assert.ok(trial(model,{key,frames}).url.endsWith("/"+model.archiveRevision+"/actor-production/fixture.glb"));
  if(marchOpponents[id])assert.equal(marchOpponents[id].key,key);
}
const pairedStrikes={
  sleet_tusker:{frames:[32,57],share:.369,centers:[[-.042,2.228],[.185,2.238]],radius:.7},
  redaction_warden:{frames:[36,54],share:.32,offsets:[-.596,-.035]},
  wax_driver:{frames:[32,51],share:.29,offsets:[.391,-.16]},
  sister_orra:{frames:[39,59],share:.4},
  knell_crab:{frames:[34,52],share:.4},
  gorath_of_the_glove:{frames:[41,54],share:.4},
  king_ash_without_country:{frames:[53,57],share:.27},
};
const markedStrikes={
  drom_hesh_boundary_host:{
    frames:[39,47,55,63],shares:[.18,.21,.24],radius:.475,
    centers:[[-.29,1.872],[.29,1.872],[.29,2.291],[-.29,2.291]],
  },
  bessa_vein_weather_bailiff:{
    frames:[39,48,57],shares:[.25,.30],radius:.53,
    centers:[[.377,2.172],[0,2.172],[-.377,2.172]],
  },
  pella_vein_keeper_of_last_failure:{
    frames:[36,43,50,57,64],shares:[.12,.14,.17,.21],radius:.495,
    centers:[[-.44,1.995],[-.22,1.995],[0,1.995],[.22,1.995],[.44,1.995]],
  },
  yardling:{frames:[44,52,60],shares:[.25,.30],centers:[[-.415,2.089],[-.004,2.11],[.414,2.11]],radius:.535},
  brine_oracle:{frames:[34,53,72],shares:[.23,.29],centers:[[-.529,1.762],[.529,1.762],[0,1.762]],radius:.601},
  reed_witch:{frames:[28,43,61],shares:[.19,.28],centers:[[.398,1.114],[.314,1.318],[.277,1.396]],radius:.532},
  avice_quoin:{frames:[42,50,58],shares:[.26,.33],gap:.396,depth:1.689,radius:.45},
  wax_seal_archer:{frames:[37,50,63],shares:[.25,.30],gap:.375,depth:2.137,radius:.41},
  furnace_shield_guard:{frames:[47,58,69],shares:[.25,.30],gap:.392,depth:2.171,radius:.48},
};
for(const id of roster){
  const move=marchOpponents[id];
  function opening(){
    const w=Object.assign(encounter(id),{phase:'playing'});
    w.player.x=0;w.player.z=0;w.enemy.x=0;w.enemy.z=move.engage;
    advance(w,1);assert.equal(w.enemy.clip,'Attack',id);
    return w;
  }
  if(markedStrikes[id]){
    // All marks lock at windup. Missing a circle never carries its
    // damage into the next one, even where their edges overlap.
    const {frames,shares,gap,depth,centers,radius}=markedStrikes[id];
    for(const controlled of [false,true])for(let mask=0;mask<2**frames.length;mask++){
      const w=controlled?encounter(id,{playerId:id}):opening();
      const [a,b]=controlled?[w.player,w.enemy]:[w.enemy,w.player];
      if(controlled){
        w.phase='playing';b.stats.speed=0;b.cooldown=10;
        b.x=a.x+move.engage;b.z=a.z;
        advance(w,1,{...neutral,attack:true});
      }
      assert.deepEqual(a.strikes.map(s=>s.time),frames.map(frame=>frame/24));
      const grazes=shares.map(share=>Math.round(a.stats.damage*share));
      const remainder=a.stats.damage-grazes.reduce((sum,damage)=>sum+damage,0);
      assert.deepEqual(a.strikes.map(s=>s.damage),[...grazes,remainder]);
      let hp=b.hp;
      for(const [i,strike] of a.strikes.entries()){
        const [side,forward]=centers?.[i]??[(i-1)*gap,depth],hit=mask&(1<<i);
        assert(Math.abs(a.landing.x-a.x-(controlled?forward:-side))<1e-6);
        assert(Math.abs(a.landing.z-a.z-(controlled?-side:-forward))<1e-6);
        assert.equal(a.landing.radius,radius);
        const edge=radius+(hit ? -.01 : .01);
        b.x=a.landing.x+(controlled?edge:0);
        b.z=a.landing.z-(controlled?0:edge);
        while(a.age+1/60<strike.time)advance(w,1);
        assert.equal(b.hp,hp);
        advance(w,1);
        if(hit)hp-=strike.damage;
        assert.equal(b.hp,hp);
        assert.equal(a.hitDone,i===frames.length-1);
      }
    }
  }
  if(id==='arden_pike_orchard_sexton'){
    // The spade lands off the centre line. Mirror its local X coordinate
    // when rotating between the two opening stances.
    assert.equal(move.impact,50/24);
    for(const controlled of [false,true])for(const side of [-.93,-.92,.24,.25]){
      const w=controlled?encounter(id,{playerId:id}):opening();
      const [a,b]=controlled?[w.player,w.enemy]:[w.enemy,w.player];
      if(controlled){
        w.phase='playing';b.stats.speed=0;b.cooldown=10;
        b.x=a.x+move.engage;b.z=a.z;
        advance(w,1,{...neutral,attack:true});
      }
      const mark={...a.landing};
      assert(Math.abs(mark.x-a.x-(controlled?1.659:.341))<1e-6);
      assert(Math.abs(mark.z-a.z-(controlled?.341:-1.659))<1e-6);
      assert.equal(mark.radius,.586);
      if(controlled)b.z=a.z-side;else b.x=a.x-side;
      const hp=b.hp;
      while(a.age+1/60<move.impact)advance(w,1);
      assert.deepEqual(a.landing,mark);
      assert.equal(b.hp,hp);
      advance(w,2);
      assert.equal(b.hp,hp-(Math.abs(side+.341)<=.586?a.stats.damage:0));
    }
  }
  if(id==='brick_dust_borer'){
    assert.deepEqual(move.circle,{radius:.60,engage:2.16});
    assert.equal(move.impact,45/24);
    // Test a disk, including the safe near side and corners of its bounding
    // square. The player faces east and the AI faces south.
    for(const controlled of [false,true]){
      for(const [forward,side,inside] of [
        [2.07,0,true],[2.66,0,true],[1.48,0,true],[2.07,-.59,true],
        [2.68,0,false],[1.46,0,false],[2.07,.61,false],[2.55,-.48,false],
        [-1.1,0,false]
      ]){
        const w=controlled?encounter(id,{playerId:id}):opening();
        const a=controlled?w.player:w.enemy,b=controlled?w.enemy:w.player;
        if(controlled){
          w.phase='playing';b.stats.speed=0;b.cooldown=10;
          b.x=a.x+move.engage;b.z=a.z;
          advance(w,1,{...neutral,attack:true});
        }
        const spot={...a.landing};
        assert(Math.abs(spot.x-a.x-(controlled?2.07:0))<1e-8);
        assert(Math.abs(spot.z-a.z+(controlled?0:2.07))<1e-8);
        const hp=b.hp;
        b.x=a.x+(controlled?forward:side);
        b.z=a.z+(controlled?side:-forward);
        a.x+=.15; // collision displacement must not drag the marker
        w.phase='paused';const frozen=JSON.stringify(w);
        advance(w,30);assert.equal(JSON.stringify(w),frozen);
        w.phase='playing';advance(w,112);
        assert.deepEqual(a.landing,spot);assert.equal(b.hp,hp);
        advance(w,1);assert.equal(b.hp,hp-(inside?a.stats.damage:0));
        advance(w,18);assert.equal(b.hp,hp-(inside?a.stats.damage:0));
      }
    }
    for(const [x,z,dx,dz] of [[0,0,1,0],[4.6,0,-1,0],[4.6,2.8,-.7,-.7],[4.6,1.44,-1.29,-.53]]){
      const close=encounter(id);
      close.phase='playing';close.enemy.x=x;close.enemy.z=z;
      close.player.x=x+dx;close.player.z=z+dz;
        advance(close,1);assert.equal(close.enemy.clip,'Move');
      advance(close,210);assert.equal(close.player.hp,100-close.enemy.stats.damage);
    }
  }
  if(id==='rut_hyena'){
    // A missed pass cannot add its share of damage to the other pass.
    for(const controlled of [false,true])for(let mask=0;mask<4;mask++){
      const w=controlled?encounter(id,{playerId:id}):opening();
      const a=controlled?w.player:w.enemy,b=controlled?w.enemy:w.player;
      if(controlled){
        w.phase='playing';b.stats.speed=0;b.cooldown=10;
        b.x=a.x+move.engage;b.z=a.z;
        advance(w,1,{...neutral,attack:true});
      }
      const first=Math.round(a.stats.damage*.4);
      assert.deepEqual(a.strikes.map(s=>s.time*24),[34,71]);
      assert.deepEqual(a.strikes.map(s=>s.damage),[first,a.stats.damage-first]);
      let hp=b.hp;
      for(const [i,strike] of a.strikes.entries()){
        const hit=mask&(1<<i),side=hit?0:move.halfWidth+.15;
        b.x=a.x+(controlled?move.engage:side);
        b.z=a.z+(controlled?side:-move.engage);
        while(a.age+1/60<strike.time){
          advance(w,1);
          assert.equal(b.hp,hp);
        }
        advance(w,1);
        if(hit)hp-=strike.damage;
        assert.equal(b.hp,hp);
      }
      advance(w,15);assert.equal(b.hp,hp);
    }
  }
  if(id==='slag_tapper'||id==='latitude_abductor'){
    const lines=id==='latitude_abductor';
    // The enemy faces -Z, the player +X. A graze's local +X therefore
    // maps to world -X or -Z respectively. Check every hit/miss sequence.
    for(const controlled of [false,true])for(let mask=0;mask<8;mask++){
      const w=controlled?encounter(id,{playerId:id}):opening();
      const a=controlled?w.player:w.enemy,b=controlled?w.enemy:w.player;
      if(controlled){
        w.phase='playing';
        b.cooldown=10;b.stats.speed=0;
        b.x=a.x+move.engage;b.z=a.z;
        advance(w,1,{...neutral,attack:true});
      }
      const timing=lines?[29,48,67]:[18,35,55];
      const offsets=lines?[-.408,.402,-.035]:[-.52,.52,0];
      assert.deepEqual(a.strikes.map(s=>s.time),timing.map(f=>f/24));
      assert.deepEqual(a.strikes.map(s=>s.offset),offsets);
      const first=Math.round(a.stats.damage*.23),second=Math.round(a.stats.damage*.29);
      assert.deepEqual(a.strikes.map(s=>s.damage),lines?[first,second,a.stats.damage-first-second]:[4,4,12]);
      let hp=b.hp;
      for(const [i,side] of offsets.entries()){
        const connects=mask&(1<<i);
        const outside=side+Math.sign(side||1)*(move.halfWidth+.1);
        const displacement=lines
          ? (connects ? side : outside)
          : (connects ? side : side===0 ? .52 : -side)*1.5;
        if(controlled)b.z=a.z-displacement;
        else b.x=a.x-displacement;
        while(a.age+1/60<a.strikes[i].time){
          advance(w,1);
          assert.equal(b.hp,hp,id+' early tap');
        }
        advance(w,1);
        if(connects)hp-=a.strikes[i].damage;
        assert.equal(b.hp,hp,id+' contact '+i+' mask '+mask);
      }
      advance(w,15);
      assert.equal(b.hp,hp,id+' duplicate tap');
    }
  }
  if(id==='briar_ibex'||id==='slag_foreman'){
    const forge=id==='slag_foreman';
    assert.equal(move.splitOffset,forge ? .662 : .78);
    assert.equal(move.halfWidth,forge ? .356 : .48);
    if(forge){
      assert.equal(move.impact,54/24);
      assert.match(move.brief,/cold tile/);
    }else{
      assert.match(move.brief,/shoots/);
      assert.doesNotMatch(move.brief,/candles/);
    }
    // Opposite horns or tongs leave a strip of safe ground in the middle.
    const forwardTest=forge?1.51:1.92;
    const edges=forge?[.30,.31,.662,1.01,1.02]:[.29,.31,.78,1.25,1.27];
    const probes=[0,...edges].map((x,i)=>[x,forwardTest,i>=2&&i<=4]);
    probes.push([move.splitOffset,move.reach+.1,false]);
    for(const controlled of [false,true])for(const sign of [-1,1]){
      for(const [side,forward,hit] of probes){
        const w=controlled?encounter(id,{playerId:id}):opening();
        const a=controlled?w.player:w.enemy,b=controlled?w.enemy:w.player;
        if(controlled){
          w.phase='playing';b.stats.speed=0;b.cooldown=10;
          b.x=a.x+move.engage;b.z=a.z;
          advance(w,1,{...neutral,attack:true});
        }
        const {angle}=a,hp=b.hp;
        b.x=a.x+forward*Math.sin(angle)+sign*side*Math.cos(angle);
        b.z=a.z+forward*Math.cos(angle)-sign*side*Math.sin(angle);
        while(a.age+1/60<move.impact)advance(w,1);
        assert.equal(b.hp,hp);
        advance(w,2);
        assert.equal(a.angle,angle);
        assert.equal(b.hp,hp-(hit?a.stats.damage:0));
      }
    }
  }
  if(id==='mara_wick'){
    assert.equal(move.splitOffset,.93);
    assert.equal(move.halfWidth,.49);
    // All points are relative to the locked cast, including the lit path.
    for(const controlled of [false,true])for(const side of [-1,1]){
      for(const [x,z,hits] of [[0,2,false],[.43,2,false],[.45,2,true],[.93,2,true],[1.41,2,true],[1.43,2,false],[.93,3,false],[.93,-2,false]]){
        const w=controlled?encounter(id,{playerId:id}):opening();
        const a=controlled?w.player:w.enemy,b=controlled?w.enemy:w.player;
        if(controlled){
          w.phase='playing';b.stats.speed=0;b.cooldown=10;
          b.x=a.x+move.engage;b.z=a.z;
          advance(w,1,{...neutral,attack:true});
        }
        const {angle}=a,hp=b.hp;
        b.x=a.x+z*Math.sin(angle)+side*x*Math.cos(angle);
        b.z=a.z+z*Math.cos(angle)-side*x*Math.sin(angle);
        advance(w,134);assert.equal(b.hp,hp);
        w.phase='paused';const frozen=JSON.stringify(w);
        advance(w,6);assert.equal(JSON.stringify(w),frozen);
        w.phase='playing';advance(w,2);
        assert.equal(a.angle,angle);
        assert.equal(b.hp,hp-(hits?a.stats.damage:0));
        advance(w,7);assert.equal(b.hp,hp-(hits?a.stats.damage:0));
      }
    }
    // Wait a second, then walk (no evade) into the pale path.
    const w=opening(),a=w.enemy,b=w.player;
    advance(w,60);
    const ticks=Math.round(60*.93/b.stats.speed);
    advance(w,ticks,{...neutral,x:Math.cos(a.angle),z:-Math.sin(a.angle)});
    advance(w,90);
    assert(a.hitDone);assert.equal(b.hp,b.stats.hp);
    // A simultaneous cast still uses the opponent's own geometry.
    if(marchOpponents.iolan_reed)for(const own of [true,false]){
      const ally='iolan_reed',e=encounter(own?ally:id,{playerId:own?id:ally});
      e.phase='playing';e.player.x=e.enemy.x=e.player.z=0;e.enemy.z=2.2;
      advance(e,1,{...neutral,attack:true});
      assert([e.player,e.enemy].every(actor=>actor.clip==='Attack'));
      const wick=own?e.player:e.enemy,reed=own?e.enemy:e.player;
      assert.equal(wick.stats.splitOffset,.93);
      assert.equal(reed.stats.splitOffset,undefined);
      advance(e,111);
      assert.equal(wick.hp,wick.stats.hp-reed.stats.damage);
    }
  }
  if(id==='choir_cicada'||id==='exact_word_adept'){
    const adept=id==='exact_word_adept';
    assert.deepEqual(move.cone,adept
      ? {start:.568,engage:1.847,halfWidth:.381}
      : {start:.93,halfWidth:.30,engage:2.21});
    // Probe inside and outside the widening cone in both directions.
    const samples=adept?[
      [.95,.53,true],[.95,-.56,false],
      [1.489,-.77,true],[1.489,.79,false],
      [2.40,1.16,true],[2.40,-1.19,false],[2.42,0,false]
    ]:[
      [.92,0,false],[.94,.29,true],[.94,-.32,false],
      [1.615,-.64,true],[1.615,.66,false],
      [2.29,.98,true],[2.29,-1.01,false],[2.31,0,false]
    ];
    for(const controlled of [false,true])for(const [forward,side,hit] of samples){
      const w=controlled?encounter(id,{playerId:id}):opening();
      const [a,b]=controlled?[w.player,w.enemy]:[w.enemy,w.player];
      if(controlled){
        w.phase='playing';b.stats.speed=0;b.cooldown=10;
        b.x=a.x+move.engage;b.z=a.z;
        advance(w,1,{...neutral,attack:true});
      }
      b.x=a.x+(controlled?forward:side);
      b.z=a.z+(controlled?side:-forward);
      const hp=b.hp;
      while(a.age+1/60<move.impact)advance(w,1);
      assert.equal(b.hp,hp);
      advance(w,1);assert.equal(b.hp,hp-(hit?a.stats.damage:0));
    }
    if(!adept){
      const close=opening();
      close.enemy.clip='Idle';close.enemy.z=.75;
      advance(close,1);
      assert.equal(close.enemy.clip,'Move');
      assert(close.enemy.z>.75);
      advance(close,180);assert(close.player.hp<100);
    }
  }
  const pair=pairedStrikes[id];
  if(pair){
    const {frames,share}=pair;
    for(const controlled of [false,true])for(let mask=0;mask<4;mask++){
      const w=controlled?encounter(id,{playerId:id}):opening();
      const [a,b]=controlled?[w.player,w.enemy]:[w.enemy,w.player];
      if(controlled){
        w.phase='playing';b.stats.speed=0;b.cooldown=10;
        b.x=a.x+move.engage;b.z=a.z;
        advance(w,1,{...neutral,attack:true});
      }
      let hp=b.hp;
      const first=Math.round(share*a.stats.damage);
      assert.deepEqual(a.strikes.map(s=>[s.time*24,s.damage]),[[frames[0],first],[frames[1],a.stats.damage-first]]);
      for(const [i,strike] of a.strikes.entries()){
        const contact=mask&(1<<i);
        if(pair.centers){
          const [side,depth]=pair.centers[i];
          assert(Math.abs(a.landing.x-a.x-(controlled?depth:-side))<1e-6);
          assert(Math.abs(a.landing.z-a.z-(controlled?-side:-depth))<1e-6);
          assert.equal(a.landing.radius,pair.radius);
          b.x=a.landing.x;
          b.z=a.landing.z+pair.radius+(contact?-.02:.02);
        }else if(pair.offsets){
          // Move across the outer edge of each lane, then mirror the
          // crossing in the opposite stance. A miss forfeits that share.
          const offset=pair.offsets[i];
          assert.equal(strike.offset,offset);
          const side=offset+Math.sign(offset)*(move.halfWidth+(contact?-.02:.02));
          if(controlled)b.z=a.z-side;
          else b.x=a.x-side;
        }else if(id==='knell_crab'){
          const [side,depth]=[[-.25,2.19],[.37,2.10]][i];
          assert(Math.abs(a.landing.x-a.x-(controlled?depth:-side))<1e-6);
          assert(Math.abs(a.landing.z-a.z-(controlled?-side:-depth))<1e-6);
          assert.equal(a.landing.radius,.67);
          b.z=a.landing.z;
          b.x=a.landing.x+(contact ? .66 : .68);
        }else if(controlled)b.z=a.z+(contact?0:1);
        else b.x=a.x+(contact?0:1);
        while(a.age+1/60<strike.time)advance(w,1);
        assert.equal(b.hp,hp);
        advance(w,1);
        if(contact)hp-=strike.damage;
        assert.equal(b.hp,hp);
        assert.equal(a.hitDone,i===1);
      }
      if(id==='king_ash_without_country'){
        if(controlled)b.z=a.z;else b.x=a.x;
        advance(w,Math.floor((move.attack-a.age)*60)-1);
        assert.equal(a.strike,2);
        assert.equal(b.hp,hp,'the chairs cannot deal damage on the return');
      }
    }
    const w=opening();
    // Dodge between the strikes even when the votes are only four frames apart.
    advance(w,Math.max(Math.ceil(frames[0]*60/24)+1,Math.floor(frames[1]*60/24)-10));
    advance(w,1,{...neutral,dodge:true,x:1});
    advance(w,32);
    assert.equal(w.enemy.strike,2);
    assert.equal(w.player.hp,100-w.enemy.strikes[0].damage);
  }
  if(id==='ferry_pike'){
    // Either side can miss either contact independently. The player can
    // also dodge between the bite and the second splash.
    for(const controlled of [false,true])for(let mask=0;mask<4;mask++){
      const w=controlled?encounter(id,{playerId:id}):opening();
      const a=controlled?w.player:w.enemy,b=controlled?w.enemy:w.player;
      if(controlled){
        w.phase='playing';b.cooldown=10;b.stats.speed=0;
        b.x=a.x+move.engage;b.z=a.z;
        advance(w,1,{...neutral,attack:true});
      }
      const bite=Math.round(a.stats.damage*.55);
      assert.deepEqual(a.strikes.map(s=>[s.time*24,s.damage]),[[39,bite],[52,a.stats.damage-bite]]);
      let hp=b.hp;
      for(const [i,strike] of a.strikes.entries()){
        const contact=mask&(1<<i);
        if(controlled)b.z=a.z+(contact?0:1);
        else b.x=a.x+(contact?0:1);
        while(a.age+1/60<strike.time)advance(w,1);
        assert.equal(b.hp,hp);
        w.phase='paused';const frozen=JSON.stringify(w);
        advance(w,40);assert.equal(JSON.stringify(w),frozen);
        w.phase='playing';advance(w,1);
        if(contact)hp-=strike.damage;
        assert.equal(b.hp,hp);
        assert.equal(a.hitDone,i===1);
        advance(w,4);assert.equal(b.hp,hp);
      }
    }
    const w=opening(),a=w.enemy;
    advance(w,100);
    assert.equal(w.player.hp,100-a.strikes[0].damage);
    assert.equal(w.player.clip,'Idle');
    advance(w,27);
    advance(w,1,{...neutral,dodge:true,x:1});
    advance(w,12);
    assert.equal(a.strike,2);
    assert.equal(w.player.hp,100-a.strikes[0].damage);
    // Crossing OR interrupts the Abbot alone, never the pike's own attack.
    if(marchOpponents.abbot_of_exact_words){
      const match=encounter('abbot_of_exact_words',{playerId:id});
      match.phase='playing';
      const p=match.player,e=match.enemy;
      p.x=p.z=e.x=0;e.z=2;
      advance(match,1,{...neutral,attack:true});
      assert(e.sentence&&!p.sentence);
      const mark=e.sentence;
      p.x=mark.x;p.z=mark.z;advance(match,1);
      assert(mark.broken&&e.hitDone&&!p.hitDone);
      p.x=p.z=0;advance(match,135);
      assert.equal(p.hp,p.stats.hp);
      assert.equal(e.hp,e.stats.hp-p.stats.damage);
    }
  }
  if(id==='chapel_echo'){
    // Each footfall has its own lane. Cross its outer edge to miss just
    // that pulse, or change sides to escape both. Pause before each beat.
    for(const controlled of [false,true])for(let mask=0;mask<4;mask++){
      const w=controlled?encounter(id,{playerId:id}):opening();
      const a=controlled?w.player:w.enemy,b=controlled?w.enemy:w.player;
      if(controlled){
        w.phase='playing';b.cooldown=10;b.stats.speed=0;
        b.x=a.x+move.engage;b.z=a.z;
        advance(w,1,{...neutral,attack:true});
      }
      assert.deepEqual(a.strikes.map(s=>[s.time*24,s.offset]),[[26,-.18],[45,.18]]);
      const first=Math.round(a.stats.damage*.3);
      assert.deepEqual(a.strikes.map(s=>s.damage),[first,a.stats.damage-first]);
      let hp=b.hp;
      for(const [i,strike] of a.strikes.entries()){
        const contact=mask&(1<<i);
        const side=Math.sign(strike.offset)*move.halfWidth*(contact?1:-1);
        if(controlled)b.z=a.z-side;
        else b.x=a.x-side;
        while(a.age+1/60<strike.time)advance(w,1);
        assert.equal(b.hp,hp);
        w.phase='paused';
        const frozen=JSON.stringify(w);advance(w,60);
        assert.equal(JSON.stringify(w),frozen);
        w.phase='playing';advance(w,1);
        if(contact)hp-=strike.damage;
        assert.equal(b.hp,hp);
        assert.equal(a.hitDone,i===1);
        advance(w,5);assert.equal(b.hp,hp);
      }
    }
    for(const i of [0,1]){
      const w=opening(),strike=w.enemy.strikes[i];
      while(w.enemy.age+2/60<strike.time)advance(w,1);
      const hp=w.player.hp;
      advance(w,1,{...neutral,dodge:true,x:1});
      advance(w,4);
      assert.equal(w.enemy.strike,i+1);
      assert.equal(w.player.hp,hp);
    }
  }
  if(id==='ash_husk'){
    // Step through all eight hit/whiff patterns on the 60 Hz simulation.
    // A premature contact, duplicated tap or shifted final share must fail.
    const frames=[25,32,41],damage=[5,5,13];
    assert.deepEqual(opening().enemy.strikes.map(s=>s.time*24),frames);
    for(let mask=0;mask<8;mask++){
      const w=opening();
      let hp=100;
      for(let i=0;i<3;i++){
        w.player.z=mask&(1<<i)?0:-2;
        while(w.enemy.age+1/60<frames[i]/24){
          advance(w,1);
          assert.equal(w.player.hp,hp,id+' early contact');
        }
        advance(w,1);
        if(mask&(1<<i))hp-=damage[i];
        assert.equal(w.player.hp,hp,id+' hit mask '+mask);
        assert.equal(w.enemy.hitDone,i===2);
        if(i<2)assert.equal(w.player.clip,'Idle');
      }
      advance(w,15);
      assert.equal(w.player.hp,hp);
    }
    const roll=opening();advance(roll,64);
    advance(roll,1,{...neutral,dodge:true,z:-1});
    assert.equal(roll.player.clip,'Dodge');
    advance(roll,45);assert.equal(roll.player.hp,95);
    const counter=opening();advance(counter,64);
    advance(counter,1,{...neutral,attack:true});
    advance(counter,40);
    assert.equal(counter.enemy.clip,'Hit');
    assert.equal(counter.player.hp,90);
    assert.equal(counter.enemy.strike,0);
    const fatal=opening();fatal.player.hp=5;advance(fatal,64);
    assert.equal(fatal.phase,'lost');assert.equal(fatal.enemy.clip,'Victory');
    const geared=encounter(id,{enemyGear:{damage:4}});
    assert.equal(geared.enemy.strikes.reduce((sum,s)=>sum+s.damage,0),geared.enemy.stats.damage);
  }
  const hit=opening(),pre=Math.ceil(move.impact*60)-1;
  advance(hit,pre);assert.equal(hit.player.hp,100-hit.enemy.stats.damage+hit.enemy.strikes.at(-1).damage,id+' early');
  advance(hit,2);assert.equal(hit.player.hp,100-hit.enemy.stats.damage,id+' missed');
  advance(hit,8);assert.equal(hit.player.hp,100-hit.enemy.stats.damage,id+' double damage');
  const escape=opening();
  advance(escape,Math.ceil(escape.enemy.strikes[0].time*60)-5);
  advance(escape,1,{...neutral,dodge:true,z:-1});
  advance(escape,Math.ceil((move.impact-escape.enemy.strikes[0].time)*60)+8);assert.equal(escape.player.hp,100,id+' unavoidable');
  if(legacyProfiles[id]){
    if(id==='the_long_father'){
      const w=encounter(id,{playerId:id});
      w.phase='playing';w.enemy.z=2;w.enemy.angle=w.player.angle=0;
      step(w,{x:1,z:0},1/60);
      assert(Math.abs(w.player.angle-Math.PI/60)<1e-6);
      assert(Math.abs(w.enemy.angle+Math.PI/60)<1e-6);
    }
    if(id==='abbot_of_exact_words'){
      // The wrong word is marked immediately. Wait 600ms, then walk to
      // the tile with no dodge, cancel the attack and leave it cancelled.
      const w=opening(),a=w.enemy,b=w.player;
      assert(a.sentence&&!a.sentence.broken);
      assert(a.sentence.z<0);
      w.phase='paused';const saved=JSON.stringify(w);
      advance(w,60,{...neutral,z:-1});assert.equal(JSON.stringify(w),saved);
      w.phase='playing';advance(w,36);
      advance(w,42,{...neutral,z:-1});assert(a.sentence.broken&&a.hitDone);
      advance(w,42,{...neutral,z:1});assert.equal(b.hp,100);
      // A correct word does nothing. Walk off OR once broken, or place the
      // defender back in the lane after touching another word.
      for(const controlled of [false,true])for(const correct of [false,true]){
        const m=controlled?encounter('knucklelatch',{playerId:id}):encounter(id);
        const [cast,target]=controlled?[m.player,m.enemy]:[m.enemy,m.player];
        m.phase='playing';cast.x=target.x=target.z=0;cast.z=move.engage;
        target.cooldown=2;
        advance(m,1,{...neutral,attack:controlled});
        const hp=target.hp,mark=cast.sentence;
        target.x=mark.x+(correct?-1:0);target.z=mark.z;
        advance(m,1);assert.equal(mark.broken,!correct);
        target.x=target.z=0;advance(m,120);
        assert.equal(target.hp,hp-(correct?cast.stats.damage:0));
      }
      // Keep all four inscriptions inside the rails at both extremes.
      for(const x of [-4.6,0,4.6])for(const z of [-2.8,0,2.8]){
        const edge=encounter(id);edge.phase='playing';
        edge.player.x=x;edge.player.z=edge.enemy.z=z;
        edge.enemy.x=x+(x>0?-2:2);advance(edge,2);
        const tile=edge.enemy.sentence;
        assert(tile&&!tile.broken&&tile.x>=-2.5&&tile.x<=3.5);
        assert(Math.hypot(tile.x-x,tile.z-z)<3.4);
      }
    }
    if(id==='hush_ape'){
      const a=opening(),circle=a.enemy.stats.circle;
      const footprint={...a.enemy.landing};
      advance(a,4,{...neutral,x:1});
      assert.deepEqual(a.enemy.landing,footprint);
      advance(a,Math.ceil(circle.listenFrom*60));
      advance(a,8,{...neutral,x:1});
      assert(a.enemy.landing.x>footprint.x+.4,'footsteps move the mark');
      const locked={...a.enemy.landing};
      a.phase='paused';const age=a.enemy.age;
      advance(a,12,{...neutral,x:1});assert.equal(a.enemy.age,age);
      a.phase='playing';
      advance(a,Math.ceil((circle.lockAt-age)*60)+1);
      advance(a,18,{...neutral,x:-1});
      assert.deepEqual(a.enemy.landing,locked);
      advance(a,Math.ceil((move.impact-a.enemy.age)*60)+3);
      assert.equal(a.player.hp,100,'left the last footfall before landing');
      // A player ape also tracks movement while listening and locks its aim.
      const mirror=encounter('knucklelatch',{playerId:id});
      mirror.phase='playing';mirror.enemy.cooldown=8;
      step(mirror,{...neutral,attack:true},1/60);
      advance(mirror,Math.ceil(circle.listenFrom*60)-2);
      const first=mirror.player.angle;
      mirror.enemy.z+=1;
      advance(mirror,4);
      assert.notEqual(mirror.player.angle,first);
      advance(mirror,Math.ceil((circle.lockAt-mirror.player.age)*60)+1);
      const last=mirror.player.angle;
      mirror.enemy.z-=1;advance(mirror,8);
      assert.equal(mirror.player.angle,last);
    }
    if(id==='sump_ox'){
      // The player faces +X and the enemy faces −Z. Test the same
      // lateral positions relative to each actor's own right side.
      for(const controlled of [false,true])for(const [offset,connects] of [[-.65,false],[.65,true],[1.2,false]]){
        const w=controlled?encounter('knucklelatch',{playerId:id}):opening();
        const a=controlled?w.player:w.enemy,b=controlled?w.enemy:w.player;
        if(controlled){
          w.phase='playing';a.x=a.z=b.z=0;b.x=move.engage;b.cooldown=8;b.stats.speed=0;
          step(w,{...neutral,attack:true},1/60);
          b.z=-offset;
        }else b.x=-offset;
        const before=b.hp;
        advance(w,Math.ceil(move.impact*60)+10);
        assert.equal(b.hp,before-(connects?a.stats.damage:0));
      }
    }
    if(id==='ironroot_auroch'){
      // The first horn sweeps the player's right, the second hooks left.
      // Check both edges of each pass in the striker's local coordinates.
      for(const controlled of [false,true]){
        for(const [side,first,last] of [[-1.68,0,0],[-1.58,1,0],[-.44,1,0],[-.34,1,1],
          [.02,1,1],[.12,0,1],[1.26,0,1],[1.36,0,0]]){
          const w=controlled?encounter('knucklelatch',{playerId:id}):opening();
          const [a,b]=controlled?[w.player,w.enemy]:[w.enemy,w.player];
          if(controlled){
            w.phase='playing';a.x=a.z=b.z=0;b.x=move.engage;b.cooldown=8;b.stats.speed=0;
            step(w,{...neutral,attack:true},1/60);
            b.z=-side;
          }else b.x=-side;
          assert.deepEqual(a.strikes.map(s=>[s.time*24,s.offset]),[[35,-.78],[46,.46]]);
          const hp=b.hp-first*a.strikes[0].damage;
          advance(w,pre);
          assert.equal(b.hp,hp,'first horn at '+side);
          advance(w,2);
          assert.equal(b.hp,hp-last*a.strikes[1].damage,'second horn at '+side);
        }
      }
    }
    const flank=opening();
    // The flank is outside every offset lane, including earlier grazes.
    const rightEdge=-Math.min(0,...flank.enemy.strikes.map(s=>s.offset));
    flank.player.x=move.halfWidth?rightEdge+move.halfWidth+.05:0;
    if(!move.halfWidth)flank.player.z=move.engage+move.reach*.8;
    advance(flank,pre+2);
    assert.equal(flank.player.hp,move.pool?100-flank.enemy.stats.damage:100,id+' flank');
    const trained=encounter(id,{tier:4});
    assert.deepEqual(trained.player.stats,opening().player.stats);
    if(move.group==='bosses'){
      assert.equal(trained.enemy.stats.level,41);
      assert(trained.enemy.hp>hit.enemy.hp);
    }
  }
  const loss=opening();advance(loss,2400);
  assert.deepEqual([loss.phase,loss.enemy.clip,loss.player.clip],['lost','Victory','Yield'],id);
  const win=Object.assign(encounter(id),{phase:'playing'});
  for(let i=0;i<2400&&win.phase==='playing';i++){
    const x=win.enemy.x-win.player.x,z=win.enemy.z-win.player.z;
    // Open against bosses with a seal while they approach. Returning to
    // melee restores focus and allows a further cast during escalation.
    if(win.enemy.bossPhase&&win.player.focus>=36){step(win,{...neutral,magic:true},1/60);continue;}
    step(win,Math.hypot(x,z)>1.47?{...neutral,x,z}:{...neutral,attack:true},1/60);
  }
  assert.deepEqual([win.phase,win.enemy.clip,win.player.clip],['won','Yield','Victory'],id);
}
const trained=encounter('cinder_snout',{growth:{vigor:2,endurance:1},gear:{damage:3},tier:4});
assert.equal(trained.player.hp,108);assert.equal(trained.player.stats.damage,26);
assert.equal(trained.player.stamina,104);
assert(trained.enemy.hp>encounter('cinder_snout').enemy.hp);
const tired=begin();tired.player.stamina=0;
advance(tired,1,{...neutral,attack:true,dodge:true});assert.equal(tired.player.clip,'Idle');
advance(tired,61);advance(tired,1,{...neutral,dodge:true});assert.equal(tired.player.clip,'Dodge');
assert(tired.player.stamina<2);
console.log(roster.length+' catalog opponents passed impact, evasion and both outcomes. Growth, gear, stamina and tier modifiers passed.');

// Optional training belongs only to the opponent, including mirror duels.
import {opponents} from '../../site/fight/encounter.mjs';
for(const id of Object.keys(opponents)){
  const base=encounter(id,{playerId:id});
  if(base.enemy.stats.anatomy||base.enemy.stats.group==='bosses')continue;
  for(let tier=1;tier<=4;tier++){
    const w=encounter(id,{tier,playerId:id,playerTier:4});
    assert.deepEqual(w.player.stats,base.player.stats,id);
    assert.equal(w.enemy.stats.level,base.enemy.stats.level+10*(tier-1),id);
    assert.equal(w.enemy.stats.tier,tier,id);
    assert.equal(w.enemy.stats.hp>base.enemy.stats.hp,tier>1,id);
  }
}

// Every released body can take the controls, including mirrors. Disable
// retaliation here to isolate each authored strike and its recovery.
import {fighters} from '../../site/fight/encounter.mjs';
assert.throws(()=>encounter('knucklelatch',{playerId:'toString'}),/Unknown player/);
for(const [playerId,kit] of Object.entries(fighters)){
  const mirror=playerId==='bell-warden'?'knucklelatch':playerId;
  const w=encounter(mirror,{playerId,playerTier:3,custom:true,growth:{vigor:50}});
  const {player:p,enemy:e}=w;
  assert.equal(p.stats.attributes.vigor,60,playerId);
  assert.equal(p.stats.attributes.strength,10,playerId);
  const regional=kit.group!=='bosses'||legacyProfiles[playerId]?.regionalCoats===true;
  assert.equal(p.stats.tier,p.stats.anatomy&&regional?3:1,playerId);
  assert.equal(e.stats.tier,1);
  assert.notEqual(p.stats.attributes,e.stats.attributes);
  assert.equal(p.stats.name,kit.name);
  assert.equal(p.stats.reach,kit.reach);
  w.phase='playing';
  e.cooldown=100;
  e.stats.poise=999;
  e.x=p.x+(kit.circle?kit.engage:1);e.z=p.z;
  advance(w,1,{...neutral,attack:true});
  assert.equal(p.clip,'Attack',playerId);
  advance(w,Math.ceil(kit.attack*60)+1);
  assert.equal(e.stats.hp-e.hp,p.stats.damage,playerId);
  assert.equal(p.clip,'Idle',playerId);
  advance(w,1,{...neutral,dodge:true,z:1});
  assert.equal(p.clip,'Dodge',playerId);
  advance(w,18);
  assert.equal(p.clip,'Idle',playerId);
  e.x=p.x+(kit.circle?kit.engage:1);e.z=p.z;e.hp=1;
  e.cooldown=100;
  e.stats.poise=999;
  advance(w,1,{...neutral,attack:true});
  advance(w,Math.ceil(kit.attack*60)+1);
  assert.deepEqual([w.phase,p.clip,e.clip],['won','Victory','Yield'],playerId);
}
console.log('Verified player builds, authored strikes, evasion and victory on '+Object.keys(fighters).length+' playable rigs.');

// Ordinary fights don't download either of Vesper's witnesses. A selection
// change while the files are loading must not duplicate the two models.
{
  const {procession,dressShadows}=await import('../../site/fight/procession.mjs');
  const requests=[];
  const summon=procession(async (name,index)=>{
    requests.push(name);
    if(index===1&&requests.length===2)throw Error('interrupted');
    return {name};
  });
  assert.deepEqual(await summon('knucklelatch'),[]);
  assert.deepEqual(requests,[]);
  await assert.rejects(summon('vesper-cant'),/interrupted/);
  const [first,next]=await Promise.all([summon('vesper-cant'),summon('vesper-cant')]);
  assert.deepEqual(requests,['sister-sile','orrin-wake','orrin-wake']);
  assert.equal(first[0],next[0]);
  assert.equal(first[1],next[1]);
  const nodes=[{isMesh:true},{isMesh:true,visible:false,castShadow:true},{isBone:true}];
  const model={traverse:visit=>nodes.forEach(visit)};
  dressShadows('kessa_pale_absence_clerk',model);
  assert.deepEqual(nodes.map(n=>n.castShadow),[false,false,undefined]);
  dressShadows('bell-warden',model);
  assert.deepEqual(nodes.map(n=>n.castShadow),[true,true,undefined]);
  dressShadows('solenne_marrow_child_of_both_skies',model);
  assert.deepEqual(nodes.map(n=>n.castShadow),[false,false,undefined]);
}
