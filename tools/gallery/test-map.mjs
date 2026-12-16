import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {neighboursOf,openNodes,clearNode,openRoutes,finishRoute} from '../../site/fight/sim/map.mjs';
import {emptySave,checkSave,progressFor} from '../../site/fight/save.mjs';

const map=JSON.parse(readFileSync(new URL('../../site/fight/data/map.json',import.meta.url)));
const fresh=()=>({cleared:[],routes:[]});

test('the map holds all 22 regions, each reachable from Hearthmere',()=>{
  assert.equal(map.nodes.length,22);
  assert.equal(map.start,'Hearthmere');
  for(const [a,b] of map.paths)for(const id of [a,b])assert.ok(map.nodes.some(n=>n.id===id),id);
});

test('a fresh save opens only Hearthmere',()=>{
  assert.deepEqual([...openNodes(map,fresh())],['Hearthmere']);
});

test('clearing a node opens exactly its neighbours',()=>{
  const p=fresh();
  const opened=clearNode(map,p,'Hearthmere');
  assert.deepEqual(opened.sort(),neighboursOf(map,'Hearthmere').sort());
  assert.deepEqual([...openNodes(map,p)].sort(),['Hearthmere',...neighboursOf(map,'Hearthmere')].sort());
});

test('a locked node cannot be cleared',()=>{
  assert.throws(()=>clearNode(map,fresh(),'White Meridian'),/locked/);
});

test('clearing a node twice opens nothing new',()=>{
  const p=fresh();
  clearNode(map,p,'Hearthmere');
  assert.deepEqual(clearNode(map,p,'Hearthmere'),[]);
  assert.deepEqual(p.cleared,['Hearthmere']);
});

test('a second story route opens only after the first is finished',()=>{
  const p=fresh();
  assert.deepEqual(openRoutes(map,p,'Hollow Abbey'),[]);
  clearNode(map,p,'Hearthmere');
  const toAbbey=['Hollow Abbey'].filter(id=>openNodes(map,p).has(id));
  if(!toAbbey.length)clearNode(map,p,neighboursOf(map,'Hearthmere').find(id=>neighboursOf(map,id).includes('Hollow Abbey')));
  assert.deepEqual(openRoutes(map,p,'Hollow Abbey'),['silent-index']);
  finishRoute(map,p,'silent-index');
  assert.deepEqual(openRoutes(map,p,'Hollow Abbey'),['silent-index','wax-chart']);
  assert.throws(()=>finishRoute(map,fresh(),'wax-chart'),/locked/);
});

test('progress is kept per fighter and checked with the save',()=>{
  const save=emptySave();
  delete save.map;
  assert.equal(checkSave(save),null);
  const p=progressFor(save,'bell-warden');
  clearNode(map,p,'Hearthmere');
  assert.deepEqual(progressFor(save,'bell-warden').cleared,['Hearthmere']);
  assert.deepEqual(progressFor(save,'oathless_scion').cleared,[]);
  assert.equal(checkSave(save),null);
  save.map['bell-warden'].cleared=['Hearthmere','Hearthmere'];
  assert.match(checkSave(save),/map/);
  save.map={nobody:{cleared:[],routes:[]}};
  assert.match(checkSave(save),/map/);
});

test('a direction press walks to the open neighbour that way, or nowhere',async()=>{
  const {stepToward}=await import('../../site/fight/hub/map-view.mjs');
  const p=fresh();clearNode(map,p,'Hearthmere');
  const open=openNodes(map,p);
  const here=map.nodes.find(n=>n.id==='Hearthmere');
  for(const dir of ['up','down','left','right']){
    const to=stepToward(map,open,'Hearthmere',dir);
    if(!to)continue;
    assert.ok(neighboursOf(map,'Hearthmere').includes(to),dir+' went off the paths');
    const n=map.nodes.find(x=>x.id===to);
    const dx=(n.x-here.x)*map.size[0],dy=(n.y-here.y)*map.size[1];
    if(dir==='up')assert.ok(dy<0);if(dir==='down')assert.ok(dy>0);
    if(dir==='left')assert.ok(dx<0);if(dir==='right')assert.ok(dx>0);
  }
  assert.equal(stepToward(map,new Set(['Hearthmere']),'Hearthmere','down'),null);
});
