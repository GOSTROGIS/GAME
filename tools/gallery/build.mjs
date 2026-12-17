import {publishJournal} from './field-journal.mjs';
import { currentFaction, currentFactionProse } from '../../packages/content/src/faction-names.js';
import {publishRegisters,verifyRegisters,registerLink,registers,registerPath} from './factions.mjs';
import { fighters } from '../../site/fight/encounter.mjs';
import {marchModelCaption,verifyMarchReviewImages} from './march-model-review.mjs';
import {after,marchCast,marchPeople,marchEnemies,marchMutants,marchArt,marchPath,marchGroup,publishMarch} from './march-roster.mjs';
import {processionCast,saintBeasts,saintIds,saintBeastLink} from './procession.mjs';
import {publishFight} from './fight.mjs';
import {publishPeoples} from './peoples.mjs';
import {wardCast,order,story,wardConnections,publishOrder} from './infirmary.mjs';
import { buildFrontierGuide, frontierFamilies } from './frontier-guide.mjs';
import { cp, readFile, writeFile, mkdir, copyFile, stat } from 'node:fs/promises';
import { resolve, dirname, extname } from 'node:path';
import { createHash } from 'node:crypto';
import {renderWebp,saveImageLedger} from './derived-webp.mjs';
import { loadModelCatalog, publishModelCatalog } from './model-catalog.mjs';
import { ORIGINS } from '../../src/data/character.js';
import { CHARACTERS, FACTIONS, CHARACTER_RELATIONSHIPS } from '../../src/data/characters.js';
import { QUESTS } from '../../src/data/quests.js';
import { BESTIARY, ENEMY_FAMILIES } from '../../packages/content/src/bestiary.data.js';
import { EXPANSION_CHARACTERS, EXPANSION_QUESTS, WORLD_PREMISE, COSMIC_FACTIONS } from '../../packages/content/src/narrative.data.js';

const root = resolve(import.meta.dirname, '../..');
const out = resolve(root, 'dist/gallery');
const base = process.env.GALLERY_BASE || '/HOLLOW-MARCH/';
if (!base.startsWith('/') || !base.endsWith('/')) throw Error('GALLERY_BASE must begin and end with /');
const art = JSON.parse(await readFile(resolve(root, 'assets/art-index.json'), 'utf8'));
const byId = (xs) => new Map(xs.map(x => [x.id, x]));
const originArt = byId(art.playableOrigins);
const characterArt = byId(art.namedCharacters);
const creatureArt = byId(art.individualBestiaryForms);
const familyArt = byId(art.bestiaryFamilies);
const families = byId(ENEMY_FAMILIES);
const modelCatalog = await loadModelCatalog(root);
await verifyMarchReviewImages(root);
const riggedCast = [...CHARACTERS, ...EXPANSION_CHARACTERS.filter(x => !CHARACTERS.some(y => y.id === x.id))];
const cast = [...riggedCast,...wardCast,...processionCast,...marchCast];
if(new Set(cast.map(c=>c.id)).size!==cast.length)throw Error("Duplicate character");
const factions = [after,order,...FACTIONS, ...COSMIC_FACTIONS.filter(x => !FACTIONS.some(y => y.id === x.id))].map(currentFaction);
if (ORIGINS.length !== 8 || CHARACTERS.length !== 42 || BESTIARY.length !== 178 || ENEMY_FAMILIES.length !== 21) throw Error('Canonical roster counts changed; review gallery coverage');
verifyRegisters(cast,factions,Object.keys(modelCatalog.actors).filter(k=>!k.startsWith("register/")).map(k=>k.split("/").at(-1)));
const e = x => String(x ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const link = path => base + path;
const tag = x => `<span class="tag">${e(x)}</span>`;
const para = x => x ? `<p>${e(x)}</p>` : '';
const detail = (title, content) => content ? `<details class="spoiler"><summary>${e(title)} · spoilers</summary>${content}</details>` : '';
const list = xs => (xs || []).length ? `<ul>${xs.map(x => `<li>${e(x)}</li>`).join('')}</ul>` : '';
const file = async (path, content) => { const dest = resolve(out, path); await mkdir(dirname(dest), {recursive:true}); await writeFile(dest, content); };
const images = new Map();
async function image(source, required = false) {
  if (!source) { if (required) throw Error('Missing required art path'); return null; }
  if (images.has(source)) return images.get(source);
  const input = resolve(root, source);
  let size;
  try { size = (await stat(input)).size; } catch { if (required) throw Error(`Missing art: ${source}`); return null; }
  if (size < 200) throw Error(`Unresolved Git LFS pointer: ${source}`);
  const name = createHash('sha256').update(source).digest('hex').slice(0,16) + '.webp';
  const path = `images/${name}`;
  await mkdir(resolve(out, 'images'), {recursive:true});
  await renderWebp(input, resolve(out,path), {resize:{width:1000, withoutEnlargement:true}}, {quality:79, effort:4});
  images.set(source, link(path));
  return images.get(source);
}
const picture = (src, alt, lazy=true) => src ? `<img src="${e(src)}" alt="${e(alt)}" ${lazy?'loading="lazy"':''} width="1000">` : `<div class="art-absent" role="img" aria-label="No accepted portrait available">Portrait pending</div>`;
const shell = (title, body, active='', description='The Hollow March.') => `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0a0d10"><meta name="description" content="${e(description)}"><title>${e(title)} · The Hollow March</title><link rel="stylesheet" href="${link('site.css')}"><script src="${link('site.js')}" defer></script></head><body><header class="top"><div class="shell"><a class="brand" href="${base}">THE HOLLOW MARCH</a><nav class="nav" aria-label="Main navigation">${[['characters/','Characters'],['bestiary/','Bestiary'],['storyboard/','Storyboard'],['factions/','Factions'],['peoples/','Peoples'],['models/','3D models'],['fight/title/','Play'],['overworld/','Overworld'],['overworld/world.html','World map'],['overworld/3d/','3D version']].map(([p,n])=>`<a href="${link(p)}" ${active===n?'aria-current="page"':''}>${n}</a>`).join('')}</nav></div></header><main>${body}</main><footer class="footer"><div class="shell">The Hollow March · A world living through an ending. <a href="https://github.com/GOSTROGIS/HOLLOW-MARCH">Source repository</a></div></footer></body></html>`;
const card = ({name, path, img, sub, group, search}) => `<a class="card" data-card data-group="${e(group||'all')}" data-search="${e((search||name+' '+sub).toLocaleLowerCase())}" href="${link(path)}">${img?picture(img,name):'<div class="field-note"><span>Field notes</span></div>'}<div class="card-body"><span class="eyebrow">${e(group||'Archive')}</span><h3>${e(name)}</h3><p>${e(sub||'')}</p></div></a>`;
const tools = (groups=[]) => `<div class="tools"><label><span class="sr-only">Search</span><input data-search type="search" placeholder="Search the archive…" aria-label="Search entries"></label>${groups.length?`<select data-filter aria-label="Filter entries"><option value="all">All</option>${groups.map(x=>`<option value="${e(x)}">${e(x)}</option>`).join('')}</select>`:''}<span data-result-count aria-live="polite"></span></div>`;
const section = (heading, content, intro='', eyebrow='The archive') => `<section class="section shell"><div class="section-head"><div><span class="eyebrow">${e(eyebrow)}</span><h2>${e(heading)}</h2></div>${intro?`<p>${e(intro)}</p>`:''}</div>${content}</section>`;
const facts = items => `<div class="facts">${items.filter(x=>x[1]).map(([k,v])=>`<div class="fact"><strong>${e(k)}</strong>${e(v)}</div>`).join('')}</div>`;
const comparisons = new Map();
function actorComparison(key, name, concept, label) {
  if (!concept || modelCatalog.actors[key]?.view !== 'render') throw Error('Missing concept or Blender render for '+key);
  const render = link('models/front/'+key.replace('/','-')+'.webp');
  const panel = (src, caption) => `<figure><figcaption>${e(caption)}</figcaption><img src="${e(src)}" alt="${e(name+' — '+caption)}" width="480" height="480" loading="lazy"></figure>`;
  const pair = `<div class="actor-comparison">${panel(concept,label)}${panel(render,marchModelCaption(key,modelCatalog.actors[key]) || 'Blender front view')}</div>`;
  comparisons.set(key,pair);
  return pair;
}
const profile = (name, subtitle, img, body, meta, pair) => `<div class="shell profile"><div>${pair || picture(img,`${name} concept art`,false)}${meta ? `<p class="meta">${e(meta)}</p>` : ''}</div><div class="profile-copy"><span class="eyebrow">The Hollow March archive</span><h1>${e(name)}</h1><p class="lead">${e(subtitle)}</p><div class="prose">${body}</div></div></div>`;

await mkdir(out,{recursive:true});
// The review build uses the same relative world routes as the published site.
await cp(resolve(root,'overworld'),resolve(out,'overworld'),{recursive:true});
await Promise.all(['site.css','site.js'].map(x=>copyFile(resolve(root,'site',x),resolve(out,x))));
// The token sheets and vendored fonts the game pages and site.css link to.
await cp(resolve(root,'site/design-system'),resolve(out,'design-system'),{recursive:true});
await cp(resolve(root,'site/assets'),resolve(out,'assets'),{recursive:true});
// Bundled fighters predate catalog keys and use their original route names.
const yardIds=new Map([
  ['origins/bell_warden','bell-warden'],
  ['bestiary/knucklelatch','knucklelatch'],
  ['cast/vesper_cant','vesper-cant'],
]);
for(const [id,fighter] of Object.entries(fighters)){
  if(fighter.key)yardIds.set(fighter.key,id);
}
function yardPath(key) {
  const id=yardIds.get(key);
  if(!id)return '';
  // The Bell Warden is a body, never a ring opponent, so its yard link
  // starts a new character instead of a duel.
  return link(id==='bell-warden'?'fight/title/?body='+encodeURIComponent(id):'fight/courtyard/?duel='+encodeURIComponent(id));
}
function fightLink(key) {
  const id=yardIds.get(key);
  if(!id)return '';
  const name=e(fighters[id].name);
  const play=e(link('fight/title/?body='+encodeURIComponent(id)));
  const challenge=id==='bell-warden'?'':' · <a href="'+e(yardPath(key))+'">Challenge '+name+'</a>';
  return '<p><a href="'+play+'">Play as '+name+'</a>'+challenge+'</p>';
}
const modelLink = key => fightLink(key)+'<p><a href="'+link('models/?entry='+encodeURIComponent(key))+'">Open 3D model study →</a></p>';
const originCards=[];
for(const item of ORIGINS){
  const a=originArt.get(item.id); if(!a) throw Error(`Origin missing in art index: ${item.id}`);
  const img=await image(a.conceptMaster,true);
  const path=`characters/origins/${item.id}/`;
  originCards.push(card({name:item.label,path,img,sub:item.epithet,group:'Origin'}));
  await file(path+'index.html',shell(item.label,profile(item.label,item.epithet,img,para(item.lore)+modelLink('origins/'+item.id)+facts([['Starting weapon',item.equipment?.weapon?.join(', ')],['Origin','Playable']]),null,actorComparison('origins/'+item.id,item.label,img,'Origin concept')),'Characters',item.lore));
}
const castCards=[];
for(const item of cast){
  const a=characterArt.get(item.id);
  const source=item.march ? marchArt(item.id) : item.emblem ? 'site/infirmary/procession/'+item.id+'.webp' : item.trustedId ? 'site/infirmary/'+item.id+'.webp' : a?.conceptMaster || item.pipeline?.conceptMaster;
  const candidate=modelCatalog.actors['cast/'+item.id]?.candidatePortrait;
  const img=candidate?link('models/portraits/cast-'+item.id+'.webp'):await image(source,!!a||!!item.trustedId||!!item.emblem||!!item.march);
  const faction=factions.find(x=>x.id===item.factionId)?.name || item.factionId || 'Unaffiliated';
  const group=item.march?marchGroup(item):a?'Named cast':'Expanded cast';
  const path=`characters/cast/${item.id}/`;
  castCards.push(card({name:item.name,path,img,sub:`${item.role||item.epithet||''} · ${faction}`,group,search:`${item.name} ${item.role||''} ${faction} ${item.region||''}`}));
  const connections=CHARACTER_RELATIONSHIPS.filter(x=>x.sourceId===item.id||x.targetId===item.id).map(x=>{const other=cast.find(c=>c.id===(x.sourceId===item.id?x.targetId:x.sourceId));return other?`<li><a href="${link(`characters/cast/${other.id}/`)}">${e(other.name)}</a> · ${e(x.summary)}</li>`:''}).join('');
  const open=para(item.desire||item.motivations?.[0])+facts([['Faction',faction],['Role',item.role],['Region',item.region||item.regionId],['Epithet',item.epithet]])+(connections?`<h2>Connections</h2><ul>${connections}</ul>`:'');
  const beast=saintBeasts.find(b=>b.keeper===item.id);
  const companion=beast?'<h2>Beast of the ward</h2><p>'+saintBeastLink(beast,link,e)+'</p>':'';
  const hasModel=!!modelCatalog.actors['cast/'+item.id];
  const marchBio=item.march?para(item.look.charAt(0).toUpperCase()+item.look.slice(1))+(item.factionId===after.id?'<p><a href="'+link('factions/the_afterward/')+'">Return to the washhouse →</a></p>':''):'';
  const hidden=wardConnections(item,cast,{link,e,para})+para(currentFactionProse(item.secret||item.secrets?.join(' ')||''))+para(item.contradiction)+para(item.fear)+list(item.questArcs?.map(x=>x.title));
  await file(path+'index.html',shell(item.name,profile(item.name,item.role||item.epithet||faction,img,open+registerLink(item,{link,e})+marchBio+companion+(hasModel?modelLink('cast/'+item.id):'')+detail('Character log',hidden),item.trustedId?'Character concept · The Last Infirmary':null,!hasModel?null:actorComparison('cast/'+item.id,item.name,img,item.march?'Field-guide illustration':item.emblem?'Saint concept painting':candidate?'Expansion concept study':'Character concept')),'Characters',item.role||item.epithet||''));
}
const familyCards=[];
const familyImages=new Map();
for(const f of ENEMY_FAMILIES){
  const a=familyArt.get(f.id); if(!a) throw Error(`Family missing in art index: ${f.id}`);
  const img=await image(a.conceptPlate,true); familyImages.set(f.id,img);
  const path=`bestiary/families/${f.id}/`;
  familyCards.push(card({name:f.name,path,img,sub:f.ecology,group:'Family'}));
  const forms=BESTIARY.filter(x=>x.familyId===f.id);
  const ranks = new Map();
  for (const form of forms) {
    if (!ranks.has(form.rank)) ranks.set(form.rank, []);
    ranks.get(form.rank).push(card({
      name:form.name, path:`bestiary/forms/${form.id}/`, img:await image(creatureArt.get(form.id).conceptMaster,true),
      sub:form.combatRole, group:form.rank
    }));
  }
  const offices=saintBeasts.filter(b=>b.familyId===f.id);
  if(offices.length)ranks.set('Saint beasts',offices.map(b=>card({name:b.name,path:'bestiary/forms/'+b.id+'/',img:null,sub:b.office})));
  const common=marchEnemies.filter(b=>b.familyId===f.id);
  if(common.length)ranks.set('Generic enemies',await Promise.all(common.map(async b=>card({name:b.name,path:marchPath(b),img:await image(marchArt(b.id),true),sub:b.region,group:'Generic enemy'}))));
  const members = Array.from(ranks, ([rank,cards]) => `<h3>${e(rank)}</h3><div class="grid">${cards.join('')}</div>`).join('');
  await file(path+'index.html',shell(f.name,profile(f.name,f.ecology,img,facts([['Habitats',f.regions?.join(', ')],['Known forms',String(forms.length+offices.length+common.length)]])+`<h2>Forms by encounter rank</h2>${members}`,'Family concept plate · not an individual creature model'),'Bestiary',f.ecology));
}
const creatureCards=[];
for(const item of BESTIARY){
  const a=creatureArt.get(item.id); if(!a) throw Error(`Creature missing in art index: ${item.id}`);
  const img=a.conceptMaster ? await image(a.conceptMaster,true) : familyImages.get(item.familyId);
  const family=families.get(item.familyId);
  const path=`bestiary/forms/${item.id}/`;
  creatureCards.push(card({name:item.name,path,img,sub:`${family?.name||item.familyId} · ${item.rank}`,group:item.rank,search:`${item.name} ${family?.name||''} ${item.rank} ${(item.regions||[]).join(' ')}`}));
  const body=para(item.lore)+modelLink('bestiary/'+item.id)+facts([['Family',family?.name],['Rank',item.rank],['Habitats',item.regions?.join(', ')],['Combat role',item.combatRole]])+`<p><a href="${link(`bestiary/families/${item.familyId}/`)}">Explore the ${e(family?.name||'family')} family →</a></p>`+detail('Encounter notes',`<h3>Moves</h3>${list(item.moves?.map(x=>`${x.name}: ${x.counterplay}`))}`);
  await file(path+'index.html',shell(item.name,profile(item.name,`${family?.name||'Unknown family'} · ${item.rank}`,img,body,null,actorComparison('bestiary/'+item.id,item.name,img,a.conceptMaster?'Creature concept':'Family concept plate')),'Bestiary',item.lore));
}
const saintModels=[];
for(const beast of saintBeasts){
  const path='bestiary/forms/'+beast.id+'/',key='bestiary/'+beast.id;
  const family=families.get(beast.familyId),keeper=cast.find(c=>c.id===beast.keeper);
  if(!family||!keeper||BESTIARY.some(b=>b.id===beast.id)||frontierFamilies.some(f=>f.forms.some(b=>b.id===beast.id)))throw Error('Invalid saint beast '+beast.id);
  const img=await image('site/infirmary/procession/'+beast.id+'.webp',true);
  const body=para(beast.story)+facts([['Ward office',beast.office]])+'<p>Keeper · <a href="'+link('characters/cast/'+keeper.id+'/')+'">'+e(keeper.name)+'</a></p><p>Family · <a href="'+link('bestiary/families/'+family.id+'/')+'">'+e(family.name)+'</a></p>'+modelLink(key);
  await file(path+'index.html',shell(beast.name,profile(beast.name,'Saint beast · '+family.name,img,body,null,actorComparison(key,beast.name,img,'Beast concept painting')),'Bestiary'));
  creatureCards.push(card({name:beast.name,path,img,sub:beast.office+' · '+family.name,group:'Saint beast'}));
  saintModels.push({key,name:beast.name,family:family.id,familyName:family.name,profile:path,spoiler:false});
}
const marchModels=[];
for(const item of marchEnemies){
  const family=families.get(item.familyId),path=marchPath(item),key='bestiary/'+item.id;
  if(!family||[...BESTIARY,...saintBeasts,...frontierFamilies.flatMap(f=>f.forms)].some(b=>b.id===item.id))throw Error('Invalid generic enemy '+item.id);
  const img=await image(marchArt(item.id),true);
  creatureCards.push(card({name:item.name,path,img,sub:item.region+' · '+item.form,group:'Generic enemy',search:[item.name,item.form,item.region,family.name].join(' ')}));
  const info=para(item.look.charAt(0).toUpperCase()+item.look.slice(1))+facts([['Habitat',item.region],['Form',item.form]])+'<h2>Encounter design</h2>'+para(item.encounter)+'<p><a href="'+link('bestiary/families/'+family.id+'/')+'">'+e(family.name)+'</a></p>'+modelLink(key);
  await file(path+'index.html',shell(item.name,profile(item.name,'Generic enemy · '+family.name,img,info,'Poseable game-model study',actorComparison(key,item.name,img,'Field-guide illustration')),'Bestiary'));
  marchModels.push({key,name:item.name,family:family.id,familyName:family.name,profile:path,spoiler:false});
}
const allQuests=[...QUESTS,...EXPANSION_QUESTS.filter(x=>!QUESTS.some(y=>y.id===x.id))];
const frontier = await buildFrontierGuide({root,quests:allQuests,foundingFamilies:ENEMY_FAMILIES,foundingForms:BESTIARY,catalog:modelCatalog,e,link,image,file,shell,profile,facts,card,detail,actorComparison,modelLink});
familyCards.push(...frontier.familyCards);
creatureCards.push(...frontier.creatureCards);
const creatureCount=BESTIARY.length+frontier.formCount+saintBeasts.length+marchEnemies.length;
const familyCount=ENEMY_FAMILIES.length+frontierFamilies.length;
const scenePaths=[['hearthmere','Hearthmere'],['hollow-abbey','Hollow Abbey'],['gloamharbor','Gloamharbor']];
const sceneCards=[];
const sceneCopy={hearthmere:'Rain on slate, smoke over the millpond, and a bell that should not ring.', 'hollow-abbey':'The last clause is still being read aloud in an empty choir.',gloamharbor:'Tide, tar, and lanterns lit against a harbour that keeps its dead.'};
for(const [id,name] of scenePaths){try{const img=await image(`assets/3d/renders/${id}.png`);if(img)sceneCards.push(`<div class="feature">${picture(img,name)}<div><span class="eyebrow">The Sable Reach</span><h2>${e(name)}</h2><p>${e(sceneCopy[id]||'')}</p></div></div>`)}catch{}}
await file('index.html',shell('The Sable Reach',`<section class="hero" style="--hero:url('${familyImages.get('bell_revenants')||[...familyImages.values()][0]}')"><div class="shell"><span class="eyebrow">A world living through an ending</span><h1>The Hollow March</h1><p class="lead">${e(WORLD_PREMISE.publicTruth)}</p><p>The factions hold their towns against the dark, and the roads between them are not safe.</p><p><a href="${link('characters/')}">Meet the people →</a> · <a href="${link('march/')}">Walk the March →</a> · <a href="${link('fight/title/')}">Play →</a></p></div></section>`+section('Faces of the March',`<div class="grid">${originCards.slice(0,4).join('')}${familyCards.slice(0,4).join('')}</div>`,'','The peoples')+section('Places on the road',sceneCards.join(''),'','The Sable Reach')+section('The question at its heart',`<p class="lead">${e(WORLD_PREMISE.centralQuestion)}</p><p><a href="${link('storyboard/')}">Read the storyboard →</a></p>`,'','The March')));
await file('characters/index.html',shell('Characters',`<section class="hero"><div class="shell"><span class="eyebrow">The character log</span><h1>Those who remain</h1><p class="lead">Origins, witnesses, rivals, and the people who bear the cost of every choice.</p></div></section><div class="shell">${tools(['Origin','Named cast','Expanded cast','Factionless individual','Plague mutant'])}</div>`+section('Playable origins',`<div class="grid">${originCards.join('')}</div>`)+section('The named cast',`<div class="grid">${castCards.slice(0,CHARACTERS.length).join('')}</div>`)+section('Expansion cast · story spoilers',detail('Reveal expanded cast',`<div class="grid">${castCards.slice(CHARACTERS.length,cast.length-marchCast.length).join('')}</div>`))+section('People along the road','<div class="grid">'+castCards.slice(cast.length-marchCast.length).join('')+'</div>'),'Characters'));
await file('bestiary/index.html',shell('Bestiary',`<section class="hero"><div class="shell"><span class="eyebrow">The Sable Reach</span><h1>Bestiary</h1><p class="lead">${creatureCount} individual forms across ${familyCount} ecological families.</p></div></section><div class="shell">${tools(['Family','Generic enemy','Saint beast','Frontier form',...new Set(BESTIARY.map(x=>x.rank))])}</div>`+section('The families',`<div class="grid">${familyCards.join('')}</div>`)+section('Every known form',`<div class="grid">${creatureCards.join('')}</div>`),'Bestiary'));

const questList=xs=>`<ol class="timeline">${xs.map(q=>`<li id="${e(q.id)}"><span class="eyebrow">${e(q.chain||q.chainId||q.type||'Quest')}</span><h3>${e(q.title)}</h3>${para(currentFactionProse(q.summary||q.premise||''))}${q.loreReveal?detail('Lore reveal',para(currentFactionProse(q.loreReveal))):''}${frontier.questNotes.get(q.id)?detail('New bestiary encounters',frontier.questNotes.get(q.id)):''}</li>`).join('')}</ol>`;
await file('storyboard/index.html',shell('Storyboard',`<section class="hero"><div class="shell"><span class="eyebrow">The story so far</span><h1>Storyboard</h1><p class="lead">${e(WORLD_PREMISE.publicTruth)}</p></div></section>`+section('The opening chapters',questList(QUESTS))+section('The returning light · spoilers',detail('Reveal the expansion storyboard',`<p>${e(WORLD_PREMISE.hiddenTruth)}</p>${questList(EXPANSION_QUESTS)}`))+`<section class="section shell" id="last-infirmary"><h2>${e(story.title)}</h2>${para(story.opening)}${detail('The ward door',para(story.choice)+para(story.consequence))}<h3>The second procession</h3><p>A watchman brings in a wrist tag caught on the <a href="${link('bestiary/forms/vigil_stag/')}">Vigil Stag</a>. Its owner is standing beside him. At the ferry, <a href="${link('characters/cast/iolan_reed/')}">Iolan Reed</a> agrees to carry both witnesses ahead of the hospice. The hospice sends its twenty Saints and their beasts to collect the tag before dawn.</p><p><a href="${link('factions/order_of_the_last_bed/')}">Meet the Saints of the Last Bed →</a></p><h3>The washhouse census</h3>${detail('The evening count',para(after.story))}<p><a href="${link('factions/the_afterward/')}">Visit the Washhouse Kin →</a></p><h3>The ninth hour</h3><p>The washhouse counted twenty voices at supper and heard a twenty-first calling from the drain. A copy of the missing discharge roll goes before <a href="${link(registerPath('pelt_court'))}">the Court of Hide and Horn</a>. Its seal bears a paw print in yellow wax. Far below the Smothered Kiln, a paper wolf limps home on three feet.</p><p><a href="${link(registerPath('ninth_hour'))}">Descend into the Pit of the Ninth Hour →</a></p></section>`,'Storyboard'));
await publishMarch({e,link,image,file,shell,section,card,tools,para,detail});
const orderPanel=await publishOrder({file,shell,image,link,e,para,detail,section,picture});
const registerModels=[];
function registerStudy(house, subject, src) {
  const key='register/'+subject.id;
  if (!modelCatalog.actors[key]) return '';
  if (!yardPath(key)) throw Error('Register actor missing Yard match for '+key);
  registerModels.push({
    key, name:subject.name, familyName:house.name,
    profile:registerPath(house.id)+'#'+subject.id, spoiler:!!subject.saintId
  });
  return actorComparison(key,subject.name,src,'Register painting')+modelLink(key);
}
const rolls=await publishRegisters({registerStudy,image,link,e,section,shell,para,tools,file,detail},cast,factions);
await file('factions/index.html',shell('Factions',`<section class="hero"><div class="shell"><span class="eyebrow">Allegiances and tensions</span><h1>Factions</h1></div></section>`+rolls+'<section class="section shell">'+orderPanel+'</section>','Factions'));
await file('404.html',shell('Page not found',`<section class="section shell"><h1>Road lost</h1><p>The road no longer leads here. <a href="${base}">Return to the archive</a>.</p></section>`));
await publishFight(root,out);
await publishJournal({file,e,cast});
const namedCastIds=new Set(CHARACTERS.map(item=>item.id));
await publishModelCatalog({root,out,base,yardPath,catalog:modelCatalog,comparisons,link,e,file,shell,entries:[
  ...ORIGINS.map(x=>({key:'origins/'+x.id,name:x.label,profile:'characters/origins/'+x.id+'/',spoiler:false})),
  ...cast.filter(x=>modelCatalog.actors['cast/'+x.id]).map(x=>({key:'cast/'+x.id,name:x.name,profile:'characters/cast/'+x.id+'/',spoiler:!x.march&&!namedCastIds.has(x.id)})),
  ...registerModels,...frontier.models,...saintModels,...marchModels,
  ...BESTIARY.map(x=>({key:'bestiary/'+x.id,name:x.name,family:x.familyId,familyName:families.get(x.familyId)?.name,profile:'bestiary/forms/'+x.id+'/',spoiler:x.rank==='boss'}))
]});
const peoples=await publishPeoples({root,out,base,comparisons});
console.log(`Peoples page: ${peoples.portraits} paintings, ${peoples.links} links verified`);
await file('.nojekyll','');
const registeredMembers = cast.filter(person => person.factionId).length +
  registers.reduce((total, house) => total + house.members.length, 0);
await file('manifest.json',JSON.stringify({factions:registers.length,registeredMembers,factionless:marchPeople.length,genericEnemies:marchEnemies.length,plagueMutants:marchMutants.length,origins:ORIGINS.length,namedCharacters:CHARACTERS.length,expansionCharacters:cast.length-CHARACTERS.length,creatures:creatureCount,families:familyCount,models:Object.keys(modelCatalog.actors).length,quests:allQuests.length,images:images.size,base},null,2));
await saveImageLedger();
console.log(`Gallery built: ${cast.length} characters, ${creatureCount} forms, ${images.size} optimized images`);
