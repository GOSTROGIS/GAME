import {readLeadership} from './leadership.mjs';
import {registerIllustrations} from './register-art.mjs';
import directory from '../../packages/content/src/faction-registers.json' with {type:'json'};
import {beastRegions} from '../../site/fight/beast-variants.mjs';
import {saintIds,saintBeasts} from './procession.mjs';
import assert from 'node:assert/strict';

const houses=new Map(directory.map(x=>[x.id,x]));
const pit=houses.get('ninth_hour');
const court=houses.get('pelt_court');
const adversaries=new Map(pit.members.filter(x=>x.saintId).map(x=>[x.saintId,x]));
export const registerPath=id=>'factions/'+id+'/register/';
export const registers=directory;
export function registerLink(person,{link,e}){
  if(!person.factionId)return '';
  const faction=houses.get(person.factionId);
  const foe=adversaries.get(person.id);
  return '<p><a href="'+link(registerPath(faction.id)+'#'+person.id)+'">'+e(faction.name)+' · Register →</a></p>'+
    (foe?'<p>Opposed by <a href="'+link(registerPath(pit.id)+'#'+foe.id)+'">'+e(foe.name)+'</a> and the '+e(foe.beast.name)+'.</p>':'');
}

// Keep historical affiliations and additional names separate from model availability.
export function verifyRegisters(cast,factions,otherIds=[]){
  readLeadership(directory,cast);
  const existing=new Map(cast.map(x=>[x.id,x]));
  const taken=new Set([...existing.keys(),...otherIds]);
  const names=new Set(cast.map(x=>x.name.toLowerCase()));
  const regions=new Set(beastRegions.filter(x=>x.id!=='original').map(x=>x.id));
  assert.equal(houses.size,directory.length);
  assert.equal(new Set(directory.map(x=>x.name)).size,directory.length);
  assert.deepEqual(new Set(directory.map(x=>x.region)),regions);
  assert.deepEqual(new Set(directory.filter(x=>x.formerly).map(x=>x.id)),new Set(factions.map(x=>x.id)));
  for(const f of factions) assert.equal(houses.get(f.id).name,f.name);
  assert.equal(cast.filter(x=>x.factionId&&!houses.has(x.factionId)).length,0);
  assert.deepEqual(new Set(adversaries.keys()),new Set(saintIds));
  assert.equal(pit.members.filter(x=>x.beast).length,saintBeasts.length);
  assert.equal(court.members.length,54);
  assert(court.members.every(x=>x.kind&&regions.has(x.region)));
  function reserve(person){
    assert.match(person.id,/^[a-z][a-z0-9_]*$/);
    assert(!taken.has(person.id),'Duplicate ID '+person.id);
    assert(!names.has(person.name.toLowerCase()),'Duplicate name '+person.name);
    taken.add(person.id);
    names.add(person.name.toLowerCase());
    for(const field of ['name','look','story'])assert(person[field]?.trim(),person.id+' missing '+field);
  }
  for(const house of directory){
    assert(houses.has(house.thread)&&house.thread!==house.id,house.id);
    const cohort=cast.filter(x=>x.factionId===house.id);
    assert.equal(cohort.length+house.members.length,54,house.name);
    for(const person of house.members){
      reserve(person);
      assert(person.role?.trim(),person.id);
      if(person.saintId||person.beast){
        assert(house===pit&&saintIds.includes(person.saintId)&&person.beast.encounter,person.id);
        reserve(person.beast);
      }
    }
  }
}

export async function publishRegisters({registerStudy,image,link,e,section,shell,para,tools,file,detail},cast,factions){
  const plate=await registerIllustrations(houses,image,e,registerStudy);
  const people=new Map(cast.map(x=>[x.id,x]));
  const profile=id=>link('characters/cast/'+id+'/');
  const href=id=>link(registerPath(id));
  const go=id=>'<a href="'+href(id)+'">'+e(houses.get(id).name)+' →</a>';
  const sigil=h=>'<svg class="seal" viewBox="0 0 64 72" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M4 4H60V36Q60 55 32 69Q4 55 4 36Z"/><path d="'+e(h.mark)+'"/></svg>';
  const searchable=(values,group)=>'data-card data-group="'+e(group)+'" data-search="'+e(values.join(' ').toLowerCase())+'"';
  const leaders=readLeadership(directory,cast);
  const leaderLink=id=>'<a href="'+href(id)+'#leadership">'+e(leaders.get(id).member.name)+'</a>';
  const tiles=[];
  for(const h of directory){
    const old=factions.find(f=>f.id===h.id);
    const members=cast.filter(x=>x.factionId===h.id);
    const indexed=[...members,...h.members];
    const {member,office,parts,witnesses}=leaders.get(h.id);
    const account=parts.map((part,i)=>i%2?leaderLink(part):e(part)).join('');
    // Vesper's bundled fight predates the catalog's underscore IDs.
    const fighter=encodeURIComponent(member.id==='vesper_cant'?'vesper-cant':member.id);
    const matches='<p><a href="'+e(link('fight/title/?body='+fighter))+'">Play as '+e(member.name)+'</a> · '+
      '<a href="'+e(link('fight/courtyard/?duel='+fighter))+'">Challenge '+e(member.name)+'</a></p>';
    const leadership='<div class="chapter" id="leadership"><div><span class="eyebrow">Faction leader · '+e(office)+'</span>'+
      '<h2><a href="#'+member.id+'">'+e(member.name)+'</a></h2><p>'+account+'</p>'+matches+'</div>'+
      '<div><span class="eyebrow">Named in the accounts of</span>'+witnesses.map(id=>
        '<p>'+leaderLink(id)+' · '+e(houses.get(id).name)+'</p>').join('')+'</div></div>';
    const words=[h.name,office,h.region,h.formerly,h.opening,...indexed.flatMap(x=>[x.name,x.role,x.kind,x.beast?.name])];
    tiles.push('<a class="house" '+searchable(words,h.region)+' href="'+href(h.id)+'">'+sigil(h)+'<div><span class="eyebrow">'+e(h.region)+'</span><h3>'+e(h.name)+'</h3>'+para(h.opening)+para(member.name+' · '+office)+'<span class="read">54 members →</span></div></a>');
    const rows=indexed.map(x=>{
      const illustrated=people.has(x.id);
      const foe=adversaries.get(x.id);
      const beast=x.beast;
      const title=illustrated?'<a href="'+profile(x.id)+'">'+e(x.name)+'</a>':e(x.name);
      const category=beast?'Tormentors':foe?'Saints':illustrated?'Illustrated cast':'Other members';
      const badge=x===member?'<p><a href="#leadership">Leader · '+e(office)+'</a></p>':'';
      const tags=[x.name,x===member?'leader '+office:'',x.role,x.kind,x.region,x.look,x.story,x.epithet,foe?.name,beast?.name,people.get(x.saintId)?.name];
      const saint=people.get(x.saintId);
      const ward=saintBeasts.find(y=>y.keeper===x.saintId);
      const paired=beast?'<p>Opposes <a href="'+profile(saint.id)+'">'+e(saint.name)+'</a> and <a href="'+link('bestiary/forms/'+ward.id+'/')+'">'+e(ward.name)+'</a>.</p><aside id="'+e(beast.id)+'"><span class="eyebrow">Bound beast</span><h4>'+e(beast.name)+'</h4>'+plate(beast.id)+para(beast.look)+para(beast.story)+detail('Encounter',para(beast.encounter))+'</aside>':'';
      const opposition=foe?'<p>Opposed by <a href="'+href(pit.id)+'#'+foe.id+'">'+e(foe.name)+' →</a></p>':'';
      const copy=illustrated?para(x.desire||x.story||x.motivations?.[0])+opposition:'<p class="traits">'+e(x.look)+'</p>'+para(x.story)+paired;
      return '<article id="'+x.id+'" class="folio" '+searchable(tags,category)+'><span class="eyebrow">'+e(x.role||x.epithet||category)+'</span><h3>'+title+'</h3>'+badge+plate(x.id)+(x.kind?para(x.kind+' · '+x.region):'')+copy+'</article>';
    });
    const archive=['the_afterward','order_of_the_last_bed'].includes(h.id)?'<p><a href="'+link('factions/'+h.id+'/')+'">Illustrated chapter →</a></p>':'';
    const lineage=h.formerly?'<p class="traits">Recorded in older accounts as '+e(h.formerly)+'.</p>':'';
    const preface='<section class="shell section"><p><a href="'+link('factions/')+'">← All factions</a></p><div class="blazon">'+sigil(h)+'<div><span class="eyebrow">'+e(h.region)+'</span><h1>'+e(h.name)+'</h1>'+lineage+'</div></div><div class="chapter"><div>'+para(h.opening)+para(old?.ethos||old?.publicDoctrine)+para(old?.publicGoal||old?.indispensableTruth)+archive+'</div><div>'+detail('What the witnesses saw',para(h.secret)+para(old?.hiddenConflict||old?.unforgivableMethod))+'<p>Follow the trail · '+go(h.thread)+'</p></div></div>'+leadership+'</section>';
    await file(registerPath(h.id)+'index.html',shell(h.name,preface+section('The register',tools()+'<div class="register">'+rows.join('')+'</div>','54 members'+(h===pit||h.id==='order_of_the_last_bed'?' and 20 companion beasts':'')),'Factions',h.opening));
  }
  return section('The missing roll',para('At the ninth stroke, a patient in the pearl ward heard his own funeral through the headboard. By morning the discharge roll was gone. A print in yellow wax survived on the copy. Justice Maud Trefoil took the print into evidence. On the back of the seal she found six narrow hoofprints, each smaller than a grain of rye. Miles below the court, a paper wolf was licking yellow wax from its paw.')+'<p class="trails">'+[
      '<a href="'+href(pit.id)+'#vathriel">The stolen book →</a>',
      '<a href="'+profile('vesper_cant')+'">Vesper Cant’s testimony →</a>',
      '<a href="'+href(court.id)+'#maud_trefoil">The circuit justice →</a>',
      '<a href="'+href('brass_ward')+'#dravik_soot">The seventh hand →</a>',
      '<a href="'+href('black_signal')+'#nyx_vey">The theatre behind the glass →</a>',
    ].join(' ')+'</p>')+
    section('Factions of the Reach',tools([...new Set(directory.map(x=>x.region))].sort())+'<div class="register">'+tiles.join('')+'</div>','Find a faction, a leader by office, a member or a companion beast across 22 regions.');
}
