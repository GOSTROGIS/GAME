import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {indexCatalogue,emptyRecord,checkRecord,record,choose,isOpen,openQuests,standing,stepOf,layers,dependents} from '../../site/fight/quests/engine.mjs';
import {allRoutes,storyQuests,withStory,floorQuest,routeQuest,acts} from '../../site/fight/quests/story.mjs';
import {sideQuests,regionsOrder} from '../../site/fight/quests/side.mjs';
import {openRoutes,clearNode,neighboursOf,openNodes} from '../../site/fight/sim/map.mjs';
import {marchOpponents} from '../../site/fight/march-opponents.mjs';
import {storyFloor} from '../../site/fight/sim/spawns.mjs';
import {isArtifactId} from '../../site/fight/artifacts.mjs';
import {dungeons} from '../../site/fight/expeditions.mjs';

const map=JSON.parse(readFileSync(new URL('../../site/fight/data/map.json',import.meta.url)));
const book=indexCatalogue([...storyQuests(),...sideQuests()]);

test('the catalogue builds: unique ids, known requirements, no cycles',()=>{
  assert.ok(book.size>0);
  const q=[{id:'a',kind:'side',steps:[{do:'visit',region:'Dunmire'}],requires:['b']},{id:'b',kind:'side',steps:[{do:'visit',region:'Dunmire'}],requires:['a']}];
  assert.throws(()=>indexCatalogue(q),/cycle/);
  assert.throws(()=>indexCatalogue([{id:'a',kind:'side',steps:[{do:'fly'}]}]),/unknown step/);
  assert.throws(()=>indexCatalogue([{id:'a',kind:'side',steps:[{do:'visit'}],requires:['nope']}]),/unknown quest/);
});

test('every story route keeps the seven original routes and their floors',()=>{
  for(const d of dungeons){
    const r=allRoutes.find(x=>x.id===d.id);
    assert.ok(r,d.id);
    assert.deepEqual(r.floors,d.floors);
  }
});

test('every story floor names a real fighter, a map region and a set floor',()=>{
  const regions=new Set(map.nodes.map(n=>n.id));
  for(const r of allRoutes){
    assert.ok(regions.has(r.region),r.id+' at '+r.region);
    assert.equal(r.floors.length,4,r.id);
    assert.ok(r.name&&r.lore&&r.hazard,r.id+' is missing words');
    r.floors.forEach((f,i)=>{
      assert.ok(Object.hasOwn(marchOpponents,f.opponent),r.id+' floor '+(i+1)+' '+f.opponent);
      assert.ok(f.name&&f.lore,r.id+' floor '+(i+1));
      assert.equal(storyFloor(r.id,i).story.route,r.id);
    });
  }
});

test('no guardian stands on two story floors, outside the original routes',()=>{
  const seen=new Map();
  for(const r of allRoutes)for(const f of r.floors){
    if(seen.has(f.opponent)&&!dungeons.some(d=>d.id===r.id))assert.fail(f.opponent+' guards '+seen.get(f.opponent)+' and '+r.id);
    seen.set(f.opponent,r.id);
  }
});

test('every route can be reached, and every act after the first opens from the one before',()=>{
  const ids=new Set(allRoutes.map(r=>r.id));
  for(const r of allRoutes)for(const x of [...r.requires,...r.any])assert.ok(ids.has(x));
  const roots=allRoutes.filter(r=>!r.requires.length&&!r.any.length).map(r=>r.id);
  assert.deepEqual(roots,['cold-ward']);
  assert.equal(acts[0].act.id,'act-1');
});

test('floor events walk a route quest by quest, and the route finishes with its last floor',()=>{
  const rec=emptyRecord();
  assert.ok(isOpen(book,rec,floorQuest('cold-ward',1)));
  assert.ok(!isOpen(book,rec,floorQuest('reed-tithe',1)));
  for(let i=0;i<4;i++)record(book,rec,{type:'floor',route:'cold-ward',floor:i,story:true,region:'Hearthmere'});
  assert.equal(standing(book,rec,floorQuest('cold-ward',4)),'done');
  assert.equal(standing(book,rec,routeQuest('cold-ward')),'open');
  record(book,rec,{type:'route',route:'cold-ward'});
  assert.equal(standing(book,rec,routeQuest('cold-ward')),'done');
  assert.ok(isOpen(book,rec,floorQuest('reed-tithe',1)));
  assert.equal(checkRecord(rec),null);
});

test('a floor out of order moves nothing',()=>{
  const rec=emptyRecord();
  assert.deepEqual(record(book,rec,{type:'floor',route:'cold-ward',floor:2,story:true}),[]);
  assert.equal(stepOf(rec,book.get(floorQuest('cold-ward',1))).count,0);
});

test('a route that ends in a choice waits for it',()=>{
  const last=allRoutes.find(r=>r.choice);
  assert.ok(last,'Act I ends in a choice');
  const rec=emptyRecord();
  // Everything before it, done by hand.
  for(const q of book.values())if(q.kind==='story'&&q.route!==last.id)rec.done[q.id]=0;
  for(let i=0;i<4;i++)record(book,rec,{type:'floor',route:last.id,floor:i,story:true});
  assert.equal(standing(book,rec,routeQuest(last.id)),'open');
  assert.throws(()=>choose(book,rec,routeQuest(last.id),'no-such'),/no option/);
  assert.deepEqual(choose(book,rec,routeQuest(last.id),last.choice.options[1].id),[routeQuest(last.id)]);
  assert.equal(rec.choices[routeQuest(last.id)],last.choice.options[1].id);
});

test('counted and matched steps',()=>{
  const b=indexCatalogue([
    {id:'w',kind:'side',steps:[{do:'win',count:2,opponent:'alma_tern'},{do:'timed',seconds:30},{do:'visit',region:'Dunmire'}]},
    {id:'n',kind:'side',any:['w','x'],need:2,steps:[{do:'recruit',count:1}]},
    {id:'x',kind:'side',steps:[{do:'descend',depth:5,region:'Dunmire'}]},
  ]);
  const rec=emptyRecord();
  record(b,rec,{type:'win',opponent:'joss_ell',earned:true});
  record(b,rec,{type:'win',opponent:'alma_tern',earned:false});
  assert.equal(stepOf(rec,b.get('w')).count,0);
  record(b,rec,{type:'win',opponent:'alma_tern',earned:true});
  record(b,rec,{type:'win',opponent:'alma_tern',earned:true});
  assert.equal(stepOf(rec,b.get('w')).index,1);
  record(b,rec,{type:'win',opponent:'alma_tern',earned:true,seconds:45});
  record(b,rec,{type:'win',opponent:'alma_tern',earned:true,seconds:20});
  record(b,rec,{type:'visit',region:'Dunmire'});
  assert.ok(Object.hasOwn(rec.done,'w'));
  assert.ok(!isOpen(b,rec,'n'),'needs both');
  record(b,rec,{type:'floor',story:false,region:'Dunmire',depth:3});
  assert.ok(!Object.hasOwn(rec.done,'x'));
  record(b,rec,{type:'floor',story:true,region:'Dunmire',depth:9});
  assert.ok(!Object.hasOwn(rec.done,'x'),'a story floor is not a descent');
  record(b,rec,{type:'floor',story:false,region:'Dunmire',depth:5});
  assert.ok(isOpen(b,rec,'n'));
  assert.throws(()=>indexCatalogue([{id:'z',kind:'side',any:['q'],need:2,steps:[{do:'visit'}]},{id:'q',kind:'side',steps:[{do:'visit'}]}]),/needs more/);
});

test('the map opens story routes by their requirements',()=>{
  const m=withStory(map),p={cleared:[],routes:[]};
  assert.deepEqual(openRoutes(m,p,'Hearthmere'),['cold-ward']);
  // Walk the shortest way from Hearthmere to Dunmire, clearing as you go.
  const prev=new Map([['Hearthmere',null]]),queue=['Hearthmere'];
  while(queue.length){const id=queue.shift();for(const n of neighboursOf(m,id))if(!prev.has(n)){prev.set(n,id);queue.push(n);}}
  const path=[];for(let at=prev.get('Dunmire');at;at=prev.get(at))path.unshift(at);
  for(const id of path)clearNode(m,p,id);
  assert.deepEqual(openRoutes(m,p,'Dunmire'),[],'reed tithe waits on the cold ward');
  p.routes.push('cold-ward');
  assert.deepEqual(openRoutes(m,p,'Dunmire'),['reed-tithe']);
  // A route already walked stays open even if something new now comes first.
  const q={cleared:[...p.cleared],routes:['reed-tithe']};
  assert.ok(openRoutes(m,q,'Dunmire').includes('reed-tithe'));
  assert.ok(openNodes(m,p).has('Dunmire'));
});

test('quest columns follow their requirements, and dependents mirror them',()=>{
  const d=layers(book),deps=dependents(book);
  for(const q of book.values())for(const r of [...(q.requires??[]),...(q.any??[])]){
    assert.ok(d.get(q.id)>d.get(r),q.id+' after '+r);
    assert.ok(deps.get(r).includes(q.id));
  }
});

test('side quests are written in full: giver, region, words, real targets and rewards',()=>{
  const regions=new Set(regionsOrder);
  for(const q of sideQuests()){
    assert.ok(regions.has(q.region),q.id+' region');
    assert.ok(Object.hasOwn(marchOpponents,q.giver),q.id+' giver '+q.giver);
    assert.ok(q.title&&q.lore&&q.before.length&&q.after.length,q.id+' is missing words');
    for(const s of q.steps){
      for(const k of ['opponent','id'])if(s[k])assert.ok(Object.hasOwn(marchOpponents,s[k]),q.id+' '+k+' '+s[k]);
      if(s.region)assert.ok(regions.has(s.region),q.id+' step region');
      if(s.route)assert.ok(allRoutes.some(r=>r.id===s.route),q.id+' route');
    }
    if(q.reward.artifact)assert.ok(isArtifactId(q.reward.artifact),q.id+' artifact');
    if(q.reward.recruit)assert.ok(Object.hasOwn(marchOpponents,q.reward.recruit),q.id+' recruit');
    assert.ok(q.reward.marks||q.reward.artifact||q.reward.recruit,q.id+' pays nothing');
  }
  const titles=sideQuests().map(q=>q.title);
  assert.equal(new Set(titles).size,titles.length,'two side quests share a title');
});

// No missables: from an empty record, finishing whatever is open keeps
// opening the rest until every quest is done, whichever option each choice
// takes. Nothing asks for a particular character, and every follower a quest
// asks for is a fighter that can be beaten and recruited by anyone.
test('no missables: one character can finish every quest in one run, whatever they choose',()=>{
  const choosers=[q=>q.choice.options[0].id,q=>q.choice.options.at(-1).id];
  for(const pick of choosers){
    const rec=emptyRecord();
    for(let guard=0;guard<100000;guard++){
      const open=openQuests(book,rec);
      if(!open.length)break;
      for(const id of open){const q=book.get(id);if(q.choice)rec.choices[id]=pick(q);rec.done[id]=0;}
    }
    const left=[...book.keys()].filter(id=>!Object.hasOwn(rec.done,id));
    assert.deepEqual(left,[],'never opens: '+left.slice(0,5).join(', '));
  }
  for(const q of book.values()){
    assert.ok(!('fighter' in q)&&!('character' in q),q.id+' is tied to one character');
    for(const s of q.steps)if((s.do==='escort'||s.do==='recruit')&&s.id)
      assert.ok(Object.hasOwn(marchOpponents,s.id),q.id+' asks for an unknown follower '+s.id);
    if(q.choice)for(const o of q.choice.options)assert.ok(!o.requires&&!o.locks,q.id+' lets a choice lock content');
  }
});
