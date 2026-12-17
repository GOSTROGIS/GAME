import test from 'node:test';
import assert from 'node:assert/strict';
import {checkHandmade, checkHandmadeList, fromEntry, handmadeCount} from '../../site/fight/catalogue/handmade.mjs';
import {artifact, procedureNumberOfParts, scramble, unscramble, visualSpace, catalogueSize} from '../../site/fight/catalogue/artifact.mjs';
import {forms, materials, motifs, wear} from '../../site/fight/catalogue/parts.mjs';
import list from '../../site/fight/catalogue/handmade-list.mjs';
import {artifactById, isArtifactId} from '../../site/fight/artifacts.mjs';

// A kit look no procedural artifact wears, found by walking looks upward.
function freeLook(skip=0){
  for(let x=0;x<visualSpace;x++){
    if(unscramble(x)<catalogueSize)continue;
    if(skip--)continue;
    let r=x;const pick=kit=>{const v=kit[r%kit.length];r=Math.floor(r/kit.length);return v.id;};
    const look={form:pick(forms),material:pick(materials),motif:pick(motifs),wear:pick(wear)};
    return {look,effect:['glow','embers','motes','ash','frost','sparks','moths','smoke','shadow','halo','echo','still'][r]};
  }
}
const entry=(id,over={})=>{const {look,effect}=freeLook(Number(id.slice(1))-1);return {
  id,name:'Test Relic '+id,description:'A test relic made only to prove the handmade checks, number '+id+'.',
  rarity:'relic',perks:[{attribute:'vigor',ranks:1200},{attribute:'strength',ranks:2400},{attribute:'focus',ranks:4800}],
  effect:{id:effect,target:effect==='still'?'self':'party'},look,...over};};

test('the inverse scramble undoes the scramble',()=>{
  for(let n=0;n<catalogueSize;n+=9973)assert.equal(unscramble(scramble(n)),n);
});

test('a procedural look is found from its parts, and a free look is not',()=>{
  const a=artifact(4242);
  assert.equal(procedureNumberOfParts({...a.look,effect:a.effect.id}),4242);
  const {look,effect}=freeLook();
  assert.equal(procedureNumberOfParts({...look,effect}),null);
});

test('a well made handmade artifact passes and builds like a procedural one',()=>{
  const e=entry('H00001');
  assert.deepEqual(checkHandmade(e),[]);
  const a=fromEntry(e);
  assert.equal(a.handmade,true);
  assert.deepEqual(Object.keys(a.look).sort(),Object.keys(artifact(1).look).sort());
});

test('the checks catch copies, bad ranks and taken looks',()=>{
  const first=entry('H00001');
  const p=artifact(77);
  const cases=[
    [entry('H00002',{name:first.name}),'the name is used by H00001'],
    [entry('H00002',{description:first.description}),'the description is used by H00001'],
    [entry('H00001'),'the id is used'],
    [entry('H00002',{look:first.look,effect:first.effect}),'H00001 already wears these parts'],
    [entry('H00002',{look:{form:p.look.form,material:p.look.material,motif:p.look.motif,wear:p.look.wear},effect:{id:p.effect.id,target:p.effect.target}}),'procedural artifact P0000077'],
    [entry('H00002',{perks:[{attribute:'vigor',ranks:10},{attribute:'strength',ranks:2400},{attribute:'focus',ranks:4800}]}),'Relic perk gives 1200 to 4800'],
    [entry('H00002',{rarity:'legend'}),'not one of'],
    [entry('H00002',{id:'H2'}),'five digits'],
    [entry('H00002',{model:{url:'x.glb'}}),'sha256'],
  ];
  for(const [bad,want] of cases){
    const problems=checkHandmade(bad,[first]);
    assert(problems.some(t=>t.includes(want)),want+' not found in '+JSON.stringify(problems));
  }
  // An authored model is its own look, even on parts a procedural one wears.
  const modelled=entry('H00002',{look:{form:p.look.form,material:p.look.material,motif:p.look.motif,wear:p.look.wear},effect:{id:p.effect.id,target:p.effect.target},model:{url:'models/H00002.glb',sha256:'a'.repeat(64)}});
  assert.deepEqual(checkHandmade(modelled,[first]),[]);
});

test('the shipped handmade list passes and every entry loads by id',()=>{
  assert.deepEqual(checkHandmadeList(list),[]);
  assert.equal(handmadeCount,list.length);
  for(const e of list){assert(isArtifactId(e.id));assert.equal(artifactById(e.id).name,e.name);}
  assert.equal(isArtifactId('H99999'),false);
  assert.equal(artifactById('P0000005').id,'P0000005');
});

test('handmade artifacts are found in their own region, about one floor in twenty, never twice',async()=>{
  const {handmadeDrop,handmadeFor,handmadeShare}=await import('../../site/fight/catalogue/handmade.mjs');
  const {readFile}=await import('node:fs/promises');
  const map=JSON.parse(await readFile(new URL('../../site/fight/data/map.json',import.meta.url)));
  const nodes=new Set(map.nodes.map(n=>n.id));
  for(const e of list)assert(nodes.has(e.lore?.region),e.id+' belongs to '+e.lore?.region+', which no floor is in');
  if(!list.length)return;
  const region=list[0].lore.region;
  let hits=0;const runs=4000;
  for(let i=0;i<runs;i++){const a=handmadeDrop('descent:'+i+':'+region+':1:1',region);if(a){hits++;assert.equal(a.lore.region,region);}}
  assert(Math.abs(hits/runs-handmadeShare)<0.015,'share '+hits/runs);
  const owned=[];
  for(const id of handmadeFor(region)){
    const a=handmadeDrop('story:end:'+owned.length,region,owned,{guaranteed:true});
    assert(a&&!owned.includes(a.id));owned.push(a.id);
  }
  assert.equal(handmadeDrop('story:end:x',region,owned,{guaranteed:true}),null,'a region runs out');
});
