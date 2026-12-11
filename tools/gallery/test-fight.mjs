import assert from 'node:assert/strict';
import {encounter,step} from '../../site/fight/encounter.mjs';
const neutral={x:0,z:0,attack:false,dodge:false};
const advance=(w,frames,input=neutral)=>{for(let i=0;i<frames;i++)step(w,input,1/60);};
const begin=()=>Object.assign(encounter(),{phase:'playing'});
const movement=begin();advance(movement,10,{...neutral,x:1});assert(movement.player.x>-2.4);assert.equal(movement.player.clip,'Move');
movement.phase='paused';const frozen=JSON.stringify(movement);advance(movement,120);assert.equal(JSON.stringify(movement),frozen);
const miss=begin();advance(miss,1,{...neutral,attack:true});advance(miss,36);assert.equal(miss.enemy.hp,115);
const hit=begin();hit.enemy.x=-.55;hit.enemy.z=hit.player.z;hit.enemy.cooldown=1.5;
advance(hit,1,{...neutral,attack:true});advance(hit,30);assert.equal(hit.enemy.hp,115);
advance(hit,4);assert.equal(hit.enemy.hp,92);assert.equal(hit.enemy.clip,'Hit');advance(hit,8);assert.equal(hit.enemy.hp,92);
const dodge=begin();dodge.enemy.x=-.95;dodge.enemy.z=dodge.player.z;advance(dodge,20);assert.equal(dodge.enemy.clip,'Attack');
advance(dodge,1,{...neutral,z:1,dodge:true});advance(dodge,12);assert.equal(dodge.player.hp,100);
const defeat=begin();advance(defeat,1300);assert.equal(defeat.phase,'lost');
const win=begin();for(let i=0;i<5000&&win.phase==='playing';i++){
  const d=Math.hypot(win.player.x-win.enemy.x,win.player.z-win.enemy.z);
  step(win,{...neutral,attack:d<2.6},1/60);
}assert.equal(win.phase,'won');
console.log('Fight simulation passed movement, pause, whiff, timed impact, single damage, hit reaction, evasion, victory and defeat.');
