import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {scenes,layerLevels,heatOf} from '../../site/fight/music.mjs';
import {allRoutes} from '../../site/fight/quests/story.mjs';

const root=new URL('../../',import.meta.url);
const score=JSON.parse(readFileSync(new URL('site/tactics/music/score.json',root)));
const cues=JSON.parse(readFileSync(new URL('site/fight/data/music-cues.json',root)));
const map=JSON.parse(readFileSync(new URL('site/fight/data/map.json',root)));
const files=p=>p.once?[null]:p.layers;
const exists=(name,layer)=>existsSync(new URL(`site/tactics/music/${layer?name+'.'+layer:name}.mp3`,root));

test('every piece this game asks for is in the Tactics score, with its files',()=>{
  const loops=[...Object.values(cues.regions),...Object.values(cues.regionFights),...Object.values(cues.opponents),
    scenes.title,scenes.yard,scenes.map,scenes.book,scenes.rest];
  for(const name of new Set(loops)){
    const p=score[name];assert.ok(p&&!p.once,name+' should be a looping piece');
    for(const l of files(p))assert.ok(exists(name,l),name+' '+l);
  }
  for(const name of [scenes.floorDone,scenes.routeDone,scenes.fallen,scenes.quest,'taken_for_now']){
    assert.ok(score[name]?.once,name+' should be a sting');assert.ok(exists(name),name);
  }
});

test('every region and every story guardian has music',()=>{
  for(const n of map.nodes){assert.ok(cues.regions[n.id],n.id);assert.ok(cues.regionFights[n.id],n.id);}
  for(const r of allRoutes)for(const f of r.floors)
    assert.ok(cues.opponents[f.opponent]??cues.regionFights[f.region],r.id+' '+f.opponent);
});

test('the layers build with the heat, and heat stays between 0 and 1',()=>{
  const cold=layerLevels(0),hot=layerLevels(1);
  assert.equal(cold.peak,0);assert.equal(cold.drive,0);assert.ok(hot.peak===1&&hot.drive===1);
  assert.ok(cold.bed>hot.bed);
  const actor=(side,hp,max)=>({side,hp,stats:{hp:max},downed:hp<=0});
  const calm={phase:'playing',actors:[actor('party',100,100),actor('foes',100,100)]};
  const dire={phase:'playing',actors:[actor('party',5,100),actor('foes',10,100)]};
  assert.ok(heatOf(calm)<heatOf(dire));
  for(const f of [calm,dire,null])for(const boss of [false,true]){const h=heatOf(f,{boss});assert.ok(h>=0&&h<=1);}
});
