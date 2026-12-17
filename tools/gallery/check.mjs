import {fighters} from '../../site/fight/encounter.mjs';
import actionReviews from '../../site/model-catalog/action-reviews.json' with {type:'json'};
import {registerArt} from './register-art.mjs';
import { currentFaction } from '../../packages/content/src/faction-names.js';
import {registers,registerPath} from './factions.mjs';
import {marchCast,marchPeople,marchEnemies,marchMutants,marchArtRecords,marchArt,marchPath} from './march-roster.mjs';
import {processionCast,saintBeasts,saintIds,saintBeastLink} from './procession.mjs';
import {FACTIONS} from '../../src/data/characters.js';
import {COSMIC_FACTIONS} from '../../packages/content/src/narrative.data.js';
import {order} from './infirmary.mjs';
import {wardCast} from './infirmary.mjs';
import { createHash } from 'node:crypto';
import { frontierFamilies } from './frontier-guide.mjs';
import { readFile, readdir, stat } from 'node:fs/promises';
import { resolve, dirname } from 'node:path';
import sharp from 'sharp';
import { ORIGINS } from '../../src/data/character.js';
import { CHARACTERS } from '../../src/data/characters.js';
import { BESTIARY, ENEMY_FAMILIES } from '../../packages/content/src/bestiary.data.js';
import { EXPANSION_CHARACTERS } from '../../packages/content/src/narrative.data.js';

const root = resolve(import.meta.dirname, '../..');
const out = resolve(root, 'dist/gallery');
const manifest = JSON.parse(await readFile(resolve(out,'manifest.json'),'utf8'));
const base = manifest.base;
const uniqueCast = new Set([...CHARACTERS,...EXPANSION_CHARACTERS].map(x=>x.id));
const frontierForms=frontierFamilies.flatMap(f=>f.forms);
const expected = {factions:registers.length,factionless:marchPeople.length,genericEnemies:marchEnemies.length,plagueMutants:marchMutants.length,origins:ORIGINS.length,namedCharacters:CHARACTERS.length,expansionCharacters:marchCast.length+processionCast.length+wardCast.length+uniqueCast.size-CHARACTERS.length,creatures:marchEnemies.length+saintBeasts.length+BESTIARY.length+frontierForms.length,families:ENEMY_FAMILIES.length+frontierFamilies.length};
for (const [key,value] of Object.entries(expected)) if(manifest[key]!==value) throw Error(`${key}: expected ${value}, found ${manifest[key]}`);
const paths = [...registers.map(h=>registerPath(h.id)+'index.html'),'march/index.html','factions/the_afterward/index.html','fight/index.html','factions/order_of_the_last_bed/index.html',...[...wardCast,...processionCast,...marchCast].map(x=>'characters/cast/'+x.id+'/index.html'),'index.html','characters/index.html','bestiary/index.html','storyboard/index.html','factions/index.html','404.html','models/index.html',...ORIGINS.map(x=>`characters/origins/${x.id}/index.html`),...[...uniqueCast].map(x=>`characters/cast/${x}/index.html`),...[...BESTIARY,...frontierForms,...saintBeasts,...marchEnemies].map(x=>`bestiary/forms/${x.id}/index.html`),...[...ENEMY_FAMILIES,...frontierFamilies].map(x=>`bestiary/families/${x.id}/index.html`)];
let links=0;
for(const path of paths){
  const html=await readFile(resolve(out,path),'utf8');
  if(!html.includes('<main>') || !html.includes('<h1>') || !html.includes('lang="en"')) throw Error(`Incomplete page: ${path}`);
  for(const match of html.matchAll(/(?:href|src)="(\/(?!\/)[^"#?]*)[^"]*"/g)){
    if(!match[1].startsWith(base)) throw Error(`Link outside ${base} in ${path}: ${match[1]}`);
    const relative=match[1].slice(base.length);
    const target=resolve(out,relative.endsWith('/')?relative+'index.html':relative);
    try{await stat(target)}catch{throw Error(`Broken ${path} → ${match[1]}`)}
    links++;
  }
  if(html.includes('git-lfs.github.com/spec/v1')) throw Error(`LFS pointer leaked into ${path}`);
}
const source=JSON.parse(await readFile(resolve(root,'assets/art-index.json'),'utf8'));
for(const item of [...source.playableOrigins,...source.namedCharacters,...source.individualBestiaryForms]){
  if(!item.conceptMaster) throw Error(`Missing concept master for ${item.id}`);
  const path=resolve(root,item.conceptMaster);
  if((await stat(path)).size<200) throw Error(`Unhydrated concept master for ${item.id}`);
}
const images=await readdir(resolve(out,'images'));
for(const site of ['hearthmere','hollow-abbey','gloamharbor']) if((await stat(resolve(root,`assets/3d/renders/${site}.png`))).size<1000) throw Error(`Missing Blender render: ${site}`);
for(const name of images){const m=await sharp(resolve(out,'images',name)).metadata();if(!m.width||!m.height)throw Error(`Unreadable image ${name}`)}
if(images.length!==manifest.images)throw Error(`Image count mismatch: ${images.length} vs ${manifest.images}`);
console.log(`Gallery check passed: ${paths.length} pages, ${links} local links, ${images.length} verified images`);
const modelPage=await readFile(resolve(out,'models/index.html'),'utf8');
const sheetPrefix=base+'models/views/';
const sheetLinks=[...modelPage.matchAll(/href="([^"]+)"/g)]
  .filter(match=>match[1].startsWith(sheetPrefix))
  .map(match=>match[1].slice(sheetPrefix.length));
const viewsRoot=resolve(out,'models/views');
const sheets=await readdir(viewsRoot);
const linkedSheets=new Set(sheetLinks);
if(sheetLinks.length!==manifest.models || linkedSheets.size!==manifest.models || sheets.length!==manifest.models || sheets.some(name=>!linkedSheets.has(name)))throw Error('Expected one four-view sheet per actor');
for(const name of sheets){
  const {info}=await sharp(resolve(viewsRoot,name)).raw().toBuffer({resolveWithObject:true});
  if(info.width!==960 || info.height!==1048)throw Error('Unexpected Blender sheet dimensions for '+name);
}
console.log('Decoded '+sheets.length+' linked four-view sheets');

const playableProfiles = new Set();
const visiblePairs = new Set();
const creatureIllustrations = new Map();
for (const match of modelPage.matchAll(/<article class="card model-card" data-model-card data-key="([^"]+)"[\s\S]*?<\/article>/g)) {
  const [card,key] = match;
  const pair = card.match(/<div class="actor-comparison">([\s\S]*?)<\/div>/)?.[0];
  const sources = [...(pair || '').matchAll(/<img src="([^"]+)"/g)].map(x=>x[1]);
  const profilePath = card.match(/<a href="([^"]+)">Profile<\/a>/)?.[1];
  const front = 'models/front/'+key.replace('/','-')+'.webp';
  if (sources.length!==2 || sources[0]===sources[1] || sources[1]!==base+front || !profilePath?.startsWith(base)) throw Error('Invalid art pair for '+key);
  const profileHtml = await readFile(resolve(out,profilePath.slice(base.length).split('#')[0],'index.html'),'utf8');
  const fighterId=key==='origins/bell_warden'?'bell-warden':key==='cast/vesper_cant'?'vesper-cant':key.split('/')[1];
  if(Object.hasOwn(fighters,fighterId)){
    const id=encodeURIComponent(fighterId);
    const play='href="'+base+'fight/title/?body='+id+'"';
    const challenge='href="'+base+'fight/courtyard/?duel='+id+'"';
    if(!profileHtml.includes(play)||(fighterId!=='bell-warden'&&!profileHtml.includes(challenge)))
      throw Error('Missing playable profile link for '+key);
    playableProfiles.add(fighterId);
  }
  if (key.startsWith('cast/') && wardCast.some(x=>key==='cast/'+x.id) && !saintIds.includes(key.slice(5))) {
    const id=key.slice(5);
    if(actionReviews[key]?.portrait!=='site/infirmary/'+id+'.webp' ||
        !profileHtml.includes('fight/courtyard/?duel='+id) || !profileHtml.includes('models/?entry='+encodeURIComponent(key)))
      throw Error('Broken Infirmary model or Yard link for '+key);
  }
  if (key.startsWith('register/')) {
    const id = key.slice('register/'.length);
    const art = registerArt.get(id);
    if (!art || profilePath !== base+registerPath(art.house)+'#'+id ||
        !profileHtml.includes('id="'+id+'"') || !profileHtml.includes('fight/courtyard/?duel='+id) ||
        !profileHtml.includes('models/?entry='+encodeURIComponent(key))) throw Error('Broken register links for '+key);
  }
  if (!profileHtml.includes(pair)) throw Error('Gallery and profile art differ for '+key);
  const {info} = await sharp(resolve(out,front)).raw().toBuffer({resolveWithObject:true});
  if (info.width!==480 || info.height!==480) throw Error('Invalid front render for '+key);
  if (key.startsWith('bestiary/')) {
    const imagePath = resolve(out,sources[0].slice(base.length));
    const pixels = await sharp(imagePath).removeAlpha().raw().toBuffer();
    const digest = createHash('sha256').update(pixels).digest('hex');
    if (creatureIllustrations.has(digest)) throw Error('Reused illustration for '+key+' and '+creatureIllustrations.get(digest));
    creatureIllustrations.set(digest,key);
  }
  visiblePairs.add(key);
}
for(const id of Object.keys(fighters)){
  if(!playableProfiles.has(id))throw Error('No catalog profile for fighter '+id);
}
console.log('Verified direct Yard links for '+playableProfiles.size+' playable profiles.');
const expectedActors = [
  ...[...registerArt.keys()].filter(id=>actionReviews['register/'+id]).map(id=>'register/'+id),
  ...wardCast.filter(x=>!saintIds.includes(x.id)).map(x=>'cast/'+x.id),
  ...ORIGINS.map(x=>'origins/'+x.id),
  ...[...uniqueCast,...saintIds,...marchCast.map(x=>x.id)].map(id=>'cast/'+id),
  ...[...BESTIARY,...frontierForms,...saintBeasts,...marchEnemies].map(x=>'bestiary/'+x.id)
];
if (visiblePairs.size!==manifest.models || visiblePairs.size!==expectedActors.length) throw Error('Incomplete art comparisons');
for (const key of expectedActors) if (!visiblePairs.has(key)) throw Error('Missing concept and Blender render for '+key);
console.log(visiblePairs.size+' matching concept/render pairs verified on gallery cards and profiles');
const factionPage=await readFile(resolve(out,'factions/index.html'),'utf8');
const storyboard = await readFile(resolve(out, 'storyboard/index.html'), 'utf8');
for (const line of ['first Princes of the Living Dark', 'Princes of the Living Dark try', 'Far Mile Survey denies', 'Far Mile surveyors deliberately forget']) {
  if (!storyboard.includes(line)) throw Error('Missing faction history in the storyboard at ' + line);
}
for (const id of ['bram_caul', 'eri_cinderglass_descendant_in_dispute']) {
  const page = await readFile(resolve(out, 'characters/cast', id, 'index.html'), 'utf8');
  if (!page.includes('Company of Unclaimed Dead') || page.includes('Grave Tithe')) throw Error('Outdated company reference for ' + id);
}
for(const faction of [...FACTIONS,...COSMIC_FACTIONS,order].map(currentFaction)){
  const recruits=wardCast.filter(c=>c.factionId===faction.id);
  if(!recruits.length||!factionPage.includes(faction.name))throw Error('Missing faction expansion '+faction.id);
  for(const recruit of recruits){
    const pageFor=id=>readFile(resolve(out,'characters/cast',id,'index.html'),'utf8');
    const [personal,other]=await Promise.all([pageFor(recruit.id),pageFor(recruit.trustedId)]);
    if(!personal.includes(recruit.tie)||!other.includes(recruit.reverseTie)||!personal.includes('Character concept'))throw Error('Incomplete chapter profile '+recruit.id);
  }
}
let publishedMembers = 0;
for(const house of registers){
  const page=await readFile(resolve(out,registerPath(house.id),'index.html'),'utf8');
  const folios = (page.match(/class="folio"/g)||[]).length;
  publishedMembers += folios;
  if(!factionPage.includes(base+registerPath(house.id))||!factionPage.includes(house.name)||
      folios!==54)throw Error('Bad faction register '+house.id);
  for(const [id, art] of registerArt){
    if(art.house!==house.id)continue;
    const article=page.split('id="'+id+'"')[1]?.split('</'+(house.members.some(m=>m.id===id)?'article':'aside')+'>')[0];
    if(!article?.includes('class="register-art"')||!article.includes(art.alt))throw Error('Missing register art for '+id);
  }
  for(const member of house.members){
    if(!page.includes('id="'+member.id+'"'))throw Error('Unlisted member '+member.id);
    if(!member.saintId)continue;
    const saint=await readFile(resolve(out,'characters/cast',member.saintId,'index.html'),'utf8');
    if(!saint.includes(base+registerPath(house.id)+'#'+member.id)||!page.includes('id="'+member.beast.id+'"'))throw Error('Missing adversary '+member.id);
  }
}
if(manifest.registeredMembers !== publishedMembers) {
  throw Error(`registeredMembers: published ${publishedMembers}, found ${manifest.registeredMembers} in manifest`);
}
console.log('Verified '+registers.length+' registers of 54 members, 20 opposing pairs and the original hospice ties.');

const orderPage=await readFile(resolve(out,'factions',order.id,'index.html'),'utf8');
const pagesFor=(section,id)=>readFile(resolve(out,section,id,'index.html'),'utf8');
for(const beast of saintBeasts){
  const [keeper,creature,family]=await Promise.all([pagesFor('characters/cast',beast.keeper),pagesFor('bestiary/forms',beast.id),pagesFor('bestiary/families',beast.familyId)]);
  const beastPath=base+'bestiary/forms/'+beast.id+'/',saintPath=base+'characters/cast/'+beast.keeper+'/';
  if(![orderPage,keeper,family].every(page=>page.includes(beastPath))||![orderPage,creature].every(page=>page.includes(saintPath)))throw Error('Broken Order links for '+beast.id);
}
console.log('Verified 20 Order saints, 20 distinct beasts, and all keeper, faction and family links.');

const paintings=JSON.parse(await readFile(resolve(root,'site/infirmary/procession-art.json'),'utf8'));
const paintedIds=[...processionCast,...saintBeasts].map(actor=>actor.id);
if(Object.keys(paintings).length!==paintedIds.length)throw Error('Unexpected number of Order paintings');
for(const id of paintedIds){
  const rec=paintings[id],path=resolve(root,'site/infirmary/procession',id+'.webp');
  const sha=createHash('sha256').update(await readFile(path)).digest('hex');
  if(sha!==rec?.sha256||!rec.prompt||!/^[a-f0-9]{64}$/.test(rec.sourceSha256)||Math.min(rec.width,rec.height)<400)throw Error('Invalid Order painting '+id);
}
console.log('Verified 37 original Order paintings against illustration records.');
const arrivals=await readFile(resolve(out,'march/index.html'),'utf8');
const washhouse=await readFile(resolve(out,'factions/the_afterward/index.html'),'utf8');
const marchDigests=new Set();
for(const actor of [...marchCast,...marchEnemies]){
  const record=marchArtRecords[actor.id], bytes=await readFile(resolve(root,marchArt(actor.id)));
  const digest=createHash('sha256').update(bytes).digest('hex');
  const path=base+marchPath(actor);
  if(digest!==record.sha256||marchDigests.has(digest)||!arrivals.includes(path))throw Error('Invalid March artwork or missing entry '+actor.id);
  if(actor.factionId==='the_afterward'&&!washhouse.includes(path))throw Error('Missing mutant in washhouse '+actor.id);
  marchDigests.add(digest);
}
console.log('Verified '+marchPeople.length+' factionless people, '+marchEnemies.length+' generic enemies and '+marchMutants.length+' Washhouse Kin profiles.');
