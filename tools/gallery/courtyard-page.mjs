// Drives the Sill Yard courtyard page in headless Chrome.
//   node tools/gallery/courtyard-page.mjs test
//   node tools/gallery/courtyard-page.mjs shots OUT_DIR
// CHROME_PATH sets the browser, THREE_DIR a local three@0.160.0 package for
// the CDN import map, PUPPETEER the puppeteer-core module. Catalog rigs on
// media.githubusercontent.com are fetched once with curl into GLB_CACHE and
// served from there, since headless Chrome does not use the agent proxy.
import http from 'node:http';
import assert from 'node:assert/strict';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
import {readFile,mkdir,access,rename} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {extname,join,resolve} from 'node:path';

const [mode='test',out='courtyard-shots']=process.argv.slice(2);
const root=resolve(process.env.SITE_ROOT??new URL('../../site',import.meta.url).pathname);
const repo=resolve(new URL('../..',import.meta.url).pathname);
const three=resolve(process.env.THREE_DIR??'node_modules/three');
const cache=resolve(process.env.GLB_CACHE??'/tmp/glb-cache');
const puppeteer=(await import(process.env.PUPPETEER??'puppeteer-core')).default;
const types={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.glb':'model/gltf-binary','.css':'text/css','.webp':'image/webp','.png':'image/png'};
await mkdir(cache,{recursive:true});

const server=http.createServer(async(req,res)=>{
  try{
    const path=decodeURIComponent(new URL(req.url,'http://x').pathname);
    if(path==='/favicon.ico'){res.writeHead(204);return res.end();}
    // In the source tree the catalog reads its rosters from packages/, beside site/.
    const base=path.startsWith('/packages/')?repo:root;
    const file=join(base,path.endsWith('/')?path+'index.html':path);
    if(!file.startsWith(base))throw Error('outside');
    const body=await readFile(file);
    res.writeHead(200,{'content-type':types[extname(file)]??'application/octet-stream'});
    res.end(body);
  }catch{res.writeHead(404);res.end();}
}).listen(0);
// Keep idle sockets open longer than Chromium does, so a reload never sends a
// request down a socket the server is closing at that moment.
server.keepAliveTimeout=120000;server.headersTimeout=121000;
const port=server.address().port;

const downloading=new Set();
async function media(url){
  downloading.add(url);
  try{return await download(url);}finally{downloading.delete(url);}
}
async function download(url){
  const file=join(cache,createHash('sha256').update(url).digest('hex')+'.glb');
  // The dungeon and courtyard tests share this cache and may run at once, so
  // a rig is written under a name of its own and renamed into place whole:
  // neither test ever reads the other's half-written download.
  try{await access(file);}catch{
    const part=file+'.'+process.pid+'.part';
    await promisify(execFile)('curl',['-sfL','--retry','3','--retry-all-errors','--max-time','180','-o',part,url]);
    await rename(part,file);
  }
  return readFile(file);
}

const browser=await puppeteer.launch({executablePath:process.env.CHROME_PATH??'/usr/bin/google-chrome',headless:'new',protocolTimeout:600000,
  args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const page=await browser.newPage();
await page.setViewport({width:1280,height:720,deviceScaleFactor:1});
await page.setRequestInterception(true);
const errors=[],fetched=[];
const pending=new Set();
page.on('requestfinished',r=>pending.delete(r.url()));
page.on('requestfailed',r=>pending.delete(r.url()));
page.on('request',async r=>{
  pending.add(r.url());
  const u=r.url(),cdn='https://cdn.jsdelivr.net/npm/three@0.160.0/';
  fetched.push(u);
  try{
    if(u.startsWith(cdn))return r.respond({status:200,contentType:'text/javascript',headers:{'access-control-allow-origin':'*'},body:await readFile(join(three,u.slice(cdn.length)))});
    if(u.startsWith('https://media.githubusercontent.com/'))return r.respond({status:200,contentType:'model/gltf-binary',headers:{'access-control-allow-origin':'*'},body:await media(u)});
    r.continue();
  }catch(e){errors.push('request '+u+': '+e.message);r.respond({status:404});}
});
// A tree without built rig copies has no manifest: the page falls back, so that 404 is expected.
let missingManifest=0,missingPortraits=0;
// A fighter without a painting is expected: the panel hides its portrait frame.
page.on('response',r=>{
  if(r.status()===404&&r.url().endsWith('/fight/rigs/manifest.json'))missingManifest++;
  else if(r.status()===404&&/\/portraits\/[^/]+\.webp$/.test(new URL(r.url()).pathname))missingPortraits++;
  else if(r.status()>=400)console.error('HTTP',r.status(),r.url());
});
const expected404=errors=>{let left=missingPortraits;return errors.filter(e=>{if(missingManifest&&/404/.test(e))return false;if(left>0&&/404/.test(e)){left--;return false;}return true;});};
page.on('pageerror',e=>{errors.push('page: '+e.message);console.error('page:',e.message);});
page.on('console',m=>{if(m.type()==='error')errors.push('console: '+m.text());if(process.env.VERBOSE)console.error('console:',m.type(),m.text());});


async function open(query='',viewport={width:1280,height:800,deviceScaleFactor:1}){
  await page.emulate({viewport:{...viewport,isMobile:Boolean(viewport.hasTouch)},userAgent:viewport.hasTouch?'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36':await browser.userAgent()});
  // Readiness is the courtyard's own flag below. The load event also waits
  // for every model, which in CI, with the real rigs, can pass 30 seconds.
  // In CI the page has now and then never become ready with nothing left to
  // download. Where it stopped is printed, and the page is loaded once more
  // before the test fails, so the cause shows in the log without holding up
  // every deploy behind it.
  for(let attempt=1;;attempt++){
    await page.goto(`http://127.0.0.1:${port}/fight/courtyard/?shot=1&quality=low&${query}`,{waitUntil:'domcontentloaded',timeout:120000});
    try{await page.waitForFunction('window.courtyard?.ready',{timeout:Number(process.env.READY_MS??(attempt===1?180000:300000))});return;}
    catch(error){
      const stage=await page.evaluate(()=>window.courtyard?window.courtyard.stage:'the page never set itself up').catch(e=>'unreadable: '+e.message);
      console.error('Courtyard not ready on load '+attempt+' ('+query+') at stage '+stage+'. Rig downloads still open: '+([...downloading].join(', ')||'none')+'. Requests still open: '+([...pending].join(', ')||'none'));
      if(attempt>=2)throw error;
    }
  }
}
async function draw(t=4){for(const s of [t-.2,t-.15,t-.1,t])await page.evaluate(s=>window.courtyard.frame(s),s);}
const phone={width:412,height:915,deviceScaleFactor:1,hasTouch:true};

if(mode==='test'){
  await open();await draw();
  const start=await page.evaluate(()=>({prompt:courtyard.prompt,wearer:courtyard.wearer,title:document.getElementById('title').textContent}));
  assert.deepEqual(start,{prompt:null,wearer:'bell-warden',title:'The Sill Yard'});
  // Every station names itself when the character stands at it.
  for(const id of ['stash','rest','dungeon','gear','growth','duel','gate','muster','relics','shop']){
    await page.evaluate(id=>courtyard.goto(id),id);await draw(5);
    const got=await page.evaluate(()=>({prompt:courtyard.prompt,at:courtyard.stationAt(courtyard.explorer.x,courtyard.explorer.z)?.id}));
    assert.equal(got.at,id,'standing at '+id);
    assert(got.prompt,'no prompt at '+id);
  }
  // The reliquary lists found artifacts, wears one and takes it off again.
  const relic=await page.evaluate(async()=>{
    const {awardRun}=await import('../artifacts.mjs');
    const found=awardRun(courtyard.save,courtyard.wearer,'courtyard-test').artifact;
    courtyard.goto('relics');courtyard.actions.relics();
    const d=document.getElementById('reliquary');
    const rows=d.querySelectorAll('[role=option]').length;
    d.querySelector('.reliquary-wear').click();
    const worn=d.querySelector('.reliquary-worn').textContent;
    d.querySelector('.reliquary-wear').click();
    d.close();
    return {open:true,rows,worn,id:found.id,left:courtyard.save.artifacts[courtyard.wearer].equipped.length};
  });
  assert(relic.rows>=1&&/^1 of 3 worn/.test(relic.worn)&&relic.left===0,JSON.stringify(relic));
  // The pedlar's stall shows the day's twelve and does not sell on the web.
  const stall=await page.evaluate(()=>{
    courtyard.goto('shop');courtyard.actions.shop();
    const d=document.getElementById('shop');
    const out={rows:d.querySelectorAll('[role=option]').length,buy:d.querySelector('.shop-buy').disabled,name:d.querySelector('.shop-name').textContent};
    d.close();return out;
  });
  assert(stall.rows===12&&stall.buy===true&&stall.name,JSON.stringify(stall));
  // The stash opens the pack and stash panel, and Escape closes it.
  await page.evaluate(()=>{courtyard.goto('stash');courtyard.actions.stash();});
  assert.equal(await page.evaluate(()=>document.getElementById('provisions').open),true);
  await page.keyboard.press('Escape');
  assert.equal(await page.evaluate(()=>document.getElementById('provisions').open),false);
  // The armour stand and the lectern open the yard's Gear and Growth panels
  // here, for the character in the courtyard, and walking waits meanwhile.
  await page.evaluate(()=>{courtyard.goto('growth');courtyard.actions.growth();});
  const growthPanel=await page.evaluate(()=>({open:document.getElementById('yard-growth').open,actor:document.getElementById('growth-actor').textContent,level:document.getElementById('balance').textContent}));
  assert.equal(growthPanel.open,true);
  assert.equal(growthPanel.actor,'Bell Warden');
  assert.match(growthPanel.level,/^Level \d+/);
  await page.evaluate(()=>document.getElementById('yard-growth').close());
  await page.evaluate(()=>{courtyard.goto('gear');courtyard.actions.gear();});
  assert.equal(await page.evaluate(()=>document.getElementById('yard-gear').open),true,'the Warden\'s gear panel did not open');
  await page.evaluate(()=>document.getElementById('yard-gear').close());
  // An archive page's Play as link opens New character with that body chosen.
  await page.goto(`http://127.0.0.1:${port}/fight/title/?body=alma_tern`,{waitUntil:'domcontentloaded',timeout:120000});
  await page.waitForFunction(()=>document.body.dataset.screen==='new'&&document.getElementById('body-name').textContent==='Alma Tern',{timeout:60000});
  assert.equal(await page.evaluate(()=>document.getElementById('name').value),'Alma Tern');
  await open();
  // The brazier saves.
  await page.evaluate(()=>courtyard.actions.rest());
  // The exits lead to the map and the dungeon. The ring opens its opponent panel first.
  const exits={};
  await open();await draw();
  for(const id of ['gate','dungeon']){
    await page.evaluate(()=>courtyard.paused=false);
    const href=await page.evaluate(id=>new Promise(done=>{courtyard.navigate=done;courtyard.actions[id]();}),id);
    exits[id]=new URL(href).pathname+new URL(href).search;
  }
  assert.match(exits.gate,/\/fight\/hub\/\?at=Hearthmere&fighter=bell-warden$/);
  assert.match(exits.dungeon,/\/fight\/dungeon\/\?region=Hearthmere\+Underways&tier=1&seed=\d+(?:&descent=\d+)?&from=courtyard$/);
  await page.evaluate(()=>courtyard.paused=false);
  const ring=await page.evaluate(async()=>{
    courtyard.actions.duel();
    const list=document.getElementById('ring-list'),search=document.getElementById('ring-search');
    const rows=list.querySelectorAll('[role=option]').length;
    const open=document.getElementById('ring').open,first=courtyard.foe;
    search.value='alma tern';search.dispatchEvent(new Event('input'));
    const found=[...list.querySelectorAll('[role=option]:not([hidden])')].map(r=>r.dataset.body);
    courtyard.pickFoe('alma_tern');
    const name=document.getElementById('ring-name').textContent;
    let left=null;courtyard.navigate=href=>{left=href;};
    document.getElementById('ring-fight').click();
    return {rows,open,first,found,name,left,closed:!document.getElementById('ring').open};
  });
  const {opponents}=await import('../../site/fight/encounter.mjs');
  assert.equal(ring.open,true,'the duel ring panel did not open');
  assert.equal(ring.rows,Object.keys(opponents).length,'the ring lists every opponent');
  assert(ring.first,'the ring starts with an opponent chosen');
  assert.deepEqual(ring.found,['alma_tern']);
  assert.equal(ring.name,'Alma Tern');
  assert.equal(ring.closed,true);
  assert.equal(ring.left,null,'the ring keeps the duel in the courtyard');
  // The duel is fought here on the dungeon's engine: the opponent arrives,
  // the Warden strikes, a win pays marks, and Escape yields.
  await page.waitForFunction(()=>courtyard.duel?.phase==='playing',{timeout:120000});
  const marks=()=>page.evaluate(()=>JSON.parse(courtyard.saves.getItem('hollow-march:yard-growth:v1')??'null')?.earned??0);
  const marksBefore=await marks();
  const bout=await page.evaluate(async()=>{
    const [mine,theirs]=courtyard.duel.actors;
    const hud=!document.getElementById('duel-hud').hidden&&document.getElementById('duel-foe').textContent;
    // Close the gap, then strike until the opponent falls.
    theirs.x=mine.x;theirs.z=mine.z-1.2;theirs.hp=1;
    let swung=false;
    dispatchEvent(new KeyboardEvent('keydown',{code:'Space'}));
    for(let i=0;i<600&&courtyard.duel;i++){courtyard.frame(10+i/60);if(mine.clip==='Attack')swung=true;}
    dispatchEvent(new KeyboardEvent('keyup',{code:'Space'}));
    return {hud,swung,over:!courtyard.duel,hudGone:document.getElementById('duel-hud').hidden,toast:document.getElementById('toast').textContent};
  });
  assert.equal(bout.hud,'Alma Tern');
  assert(bout.swung,'the character struck in the ring');
  assert(bout.over&&bout.hudGone,'the duel ended and the bars went away');
  assert.match(bout.toast,/Alma Tern yields/);
  assert((await marks())>marksBefore,'a win in the ring pays marks');
  // Each art shows as itself: Crush, Dart and Sigil play their own clips, a
  // dart flies and a sigil lands, instead of every art swinging like melee.
  const arts=await page.evaluate(async()=>{
    courtyard.startDuel('alma_tern');
    for(let i=0;i<600&&courtyard.duel?.phase!=='playing';i++)await new Promise(r=>setTimeout(r,50));
    const out={};
    for(const [code,art] of [['KeyQ','Crush'],['KeyE','Dart'],['KeyR','Sigil']]){
      const [mine,theirs]=courtyard.duel.actors;
      Object.assign(theirs,{x:mine.x+3.5,z:mine.z,hp:theirs.stats.hp,cooldown:9,clip:'Idle'});
      Object.assign(mine,{stamina:100,focus:100,cooldown:0,clip:'Idle',evade:0});
      let clip=null,shots=0,marks=0;
      dispatchEvent(new KeyboardEvent('keydown',{code}));
      for(let i=0;i<40;i++){courtyard.frame(30+i/60);if(courtyard.poseClip===art)clip=art;shots=Math.max(shots,courtyard.duel.projectiles.length);marks=Math.max(marks,courtyard.duel.sigils.length);}
      dispatchEvent(new KeyboardEvent('keyup',{code}));
      for(let i=0;i<60;i++)courtyard.frame(31+i/60);
      out[art]={clip,shots,marks};
    }
    courtyard.duel.phase='yielded';courtyard.endDuel();
    return out;
  });
  assert.equal(arts.Crush.clip,'Crush','Crush plays its own clip');
  assert.equal(arts.Dart.clip,'Dart','Dart plays its own clip');
  assert(arts.Dart.shots>0,'a dart flies');
  assert.equal(arts.Sigil.clip,'Sigil','Sigil plays its own clip');
  assert(arts.Sigil.marks>0,'a sigil lands');
  const yielded=await page.evaluate(async()=>{
    courtyard.startDuel('alma_tern');
    for(let i=0;i<600&&courtyard.duel?.phase!=='playing';i++)await new Promise(r=>setTimeout(r,50));
    dispatchEvent(new KeyboardEvent('keydown',{code:'Escape'}));
    return {over:!courtyard.duel,toast:document.getElementById('toast').textContent,stillHere:location.pathname};
  });
  assert.equal(yielded.over,true,'Escape yields the duel');
  assert.match(yielded.stillHere,/\/fight\/courtyard\/$/);
  exits.duel='courtyard';
  // Followers: the muster board fills the three slots from the recruits, a
  // slot's pack and stash stay with the slot, the followers walk behind the
  // character and fight beside it in the ring.
  const mustered=await page.evaluate(async()=>{
    const s=courtyard.save;
    s.followers={recruited:['alma_tern','joss_ell','kell_oren','perrin_lark'],slots:[{who:null,pack:[{id:'tincture',n:2}],stash:[{id:'salts',n:4}]},{who:null,pack:[],stash:[]},{who:null,pack:[],stash:[]}]};
    courtyard.store.write(s);
    courtyard.goto('muster');courtyard.actions.muster();
    const d=document.getElementById('muster');
    const pick=id=>d.querySelector(`#muster-list [data-body=${id}]`).click();
    pick('alma_tern');
    d.querySelector('.muster-slot[data-slot="1"] [data-act=pick]').click();pick('joss_ell');
    d.querySelector('.muster-slot[data-slot="0"] [data-act=pick]').click();pick('kell_oren');
    const slots=s.followers.slots.map(x=>x.who),kept=s.followers.slots[0].pack;
    const cards=[...d.querySelectorAll('.muster-slot h3')].map(h=>h.textContent);
    d.querySelector('.muster-slot[data-slot="0"] [data-act=items]').click();
    const items=document.getElementById('provisions');
    const panel={open:items.open,title:items.querySelector('h2').textContent,sides:[...items.querySelectorAll('.sides h3 span')].map(x=>x.textContent)};
    items.querySelector('.done').click();
    d.querySelector('.muster-done').click();
    for(let i=0;i<200&&courtyard.escort.walkers.some(w=>!w.view);i++)await new Promise(r=>setTimeout(r,100));
    courtyard.explorer.x=0;courtyard.explorer.z=0;
    for(let i=0;i<120;i++)courtyard.frame(20+i/60);
    const near=courtyard.escort.walkers.map(w=>Math.hypot(w.x-courtyard.explorer.x,w.z-courtyard.explorer.z));
    return {slots,kept,cards,panel,walkers:courtyard.escort.walkers.map(w=>w.id),near,open:d.open};
  });
  assert.deepEqual(mustered.slots,['kell_oren','joss_ell',null],'Kell Oren took slot 1 from Alma Tern');
  assert.deepEqual(mustered.kept,[{id:'tincture',n:2}],'slot 1 keeps its pack whoever holds it');
  assert.deepEqual(mustered.cards,['Kell Oren','Joss Ell','Empty']);
  assert.deepEqual(mustered.panel,{open:true,title:'Slot 1 · Kell Oren',sides:['Slot 1 pack','Slot 1 stash']});
  assert.deepEqual(mustered.walkers,['kell_oren','joss_ell']);
  assert(mustered.near.every(d=>d<3.5),'followers walk behind the character: '+mustered.near.map(d=>d.toFixed(2)));
  // The reliquary hands an artifact to a follower, who wears it in fights,
  // and takes it back again. Nothing is lost on the way.
  const lent=await page.evaluate(async()=>{
    courtyard.goto('relics');courtyard.actions.relics();
    const d=document.getElementById('reliquary');
    const bearers=[...d.querySelectorAll('.reliquary-bearers [role=radio]')].map(b=>b.dataset.bearer);
    d.querySelector('.reliquary-bearers [data-bearer="kell_oren"]').click();
    const give=d.querySelector('.reliquary-wear').textContent;
    d.querySelector('.reliquary-wear').click();
    const kell=JSON.parse(JSON.stringify(courtyard.save.artifacts.kell_oren));
    const meta=d.querySelector('[role=option][aria-selected=true] span:last-child').textContent;
    const auras=courtyard.auras.count;
    d.querySelector('.reliquary-wear').click();
    d.close();
    return {bearers,give,kell,meta,auras,back:courtyard.save.artifacts.kell_oren.owned.length,mine:courtyard.save.artifacts[courtyard.wearer].owned.length};
  });
  assert.deepEqual(lent.bearers,['bell-warden','kell_oren','joss_ell']);
  assert.equal(lent.give,'Give it to Kell Oren');
  assert(lent.kell.equipped.length===1&&lent.meta.endsWith('worn by Kell Oren'),JSON.stringify(lent));
  assert(lent.back===0&&lent.mine>=1,'the artifact came back: '+JSON.stringify(lent));
  // A follower's Gear on the muster board opens the wardrobe on that follower,
  // and what it equips is kept as that follower's own outfit.
  const dressed=await page.evaluate(async()=>{
    for(let i=0;i<200&&!document.querySelector('#yard-gear select[name=wearer] option[value="kell_oren"]');i++)await new Promise(r=>setTimeout(r,100));
    courtyard.goto('muster');courtyard.actions.muster();
    const d=document.getElementById('muster');
    const button=d.querySelector('.muster-slot[data-slot="0"] [data-act=gear]');
    const shown=!button.hidden;button.click();
    const sheet=document.getElementById('yard-gear'),wearer=sheet.querySelector('[name=wearer]');
    const label=wearer.selectedOptions[0]?.textContent;
    const slot=sheet.querySelector('.gear-options select'),choice=[...slot.options].find(o=>!o.disabled&&o.value!==slot.value);
    if(choice){slot.value=choice.value;slot.dispatchEvent(new Event('change',{bubbles:true}));}
    sheet.querySelector('.equip').click();
    return {shown,open:!sheet.open,label,changed:Boolean(choice),key:slot.name,value:choice?.value,
      stored:Object.keys(localStorage).filter(k=>k.includes('kell_oren')).length+Object.keys(sessionStorage).filter(k=>k.includes('kell_oren')).length};
  });
  assert(dressed.shown,'a follower with fittings has a Gear button');
  assert.equal(dressed.label,'Kell Oren · Follower');
  assert(dressed.open,'equipping closes the wardrobe');
  console.log('Follower gear: the muster board opened the wardrobe on '+dressed.label+(dressed.changed?' and equipped '+dressed.key+' '+dressed.value:'')+'.');
  const together=await page.evaluate(async()=>{
    courtyard.startDuel('alma_tern');
    for(let i=0;i<600&&courtyard.duel?.phase!=='playing';i++)await new Promise(r=>setTimeout(r,50));
    const party=courtyard.duel.actors.filter(a=>a.side==='party').map(a=>a.id+':'+a.fighterId+':'+a.control);
    const theirs=courtyard.duel.actors.find(a=>a.side==='foes'),before=theirs.hp;
    for(let i=0;i<60*20&&courtyard.duel;i++)courtyard.frame(60+i/60);
    const after=courtyard.duel?theirs.hp:0;
    if(courtyard.duel){courtyard.duel.phase='yielded';courtyard.endDuel();}
    return {party,before,after};
  });
  assert.deepEqual(together.party,['warden:bell-warden:player','f0:kell_oren:ai','f1:joss_ell:ai']);
  assert(together.after<together.before,'the followers fought in the ring with the character standing idle');
  await page.evaluate(()=>{courtyard.save.followers={recruited:[],slots:[0,1,2].map(()=>({who:null,pack:[],stash:[]}))};courtyard.store.write(courtyard.save);courtyard.muster();});
  // A save plays the body it was made with, even when its stored player was
  // changed elsewhere, as the old duel page used to do.
  const made=await page.evaluate(async()=>{
    const {openSlots}=await import('../platform/slots.mjs');
    const r=await openSlots().create({name:'Scion',body:'oathless_scion',entries:{'hollow-march:yard-player:v1':'aden_gull'}});
    return r.id;
  });
  await open('slot='+made);
  const who=await page.evaluate(()=>({wearer:courtyard.wearer,title:document.getElementById('subtitle').textContent}));
  assert.equal(who.wearer,'oathless_scion','the courtyard plays the save\'s own body');
  // A challenge from the field journal opens the courtyard straight into a duel.
  await open('slot='+made+'&duel=alma_tern&tier=2');
  await page.waitForFunction(()=>courtyard.duel?.phase==='playing',{timeout:120000});
  assert.equal(await page.evaluate(()=>courtyard.duel.foeId),'alma_tern');
  await page.evaluate(()=>courtyard.endDuel());
  // A phone: the thumb stick walks, and the Use button shows only at a station.
  await open('',phone);await draw();
  const cdp=await page.target().createCDPSession();
  const finger=(type,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x:100,y,id:1}]});
  const before=await page.evaluate(()=>({z:courtyard.explorer.z,shown:document.querySelector('.touch-ui').classList.contains('shown'),use:document.querySelector('[data-touch=interact]').hidden}));
  assert.deepEqual({shown:before.shown,use:before.use},{shown:true,use:true});
  await finger('touchStart',760);for(let i=1;i<=8;i++)await finger('touchMove',760-i*8);
  for(let i=0;i<60;i++)await page.evaluate(t=>courtyard.frame(t),10+i/60);
  await finger('touchEnd');
  const after=await page.evaluate(()=>courtyard.explorer.z);
  assert(after<before.z-2,'the thumb stick walked '+(before.z-after).toFixed(2)+' units');
  // In a duel the phone shows every art, and the Use button goes away.
  await page.evaluate(()=>courtyard.startDuel('knucklelatch'));
  await page.waitForFunction(()=>courtyard.duel?.phase==='playing',{timeout:120000});await draw(11);
  const duelButtons=await page.evaluate(()=>['attack','melee','ranged','magic','dodge','guard','interact'].filter(a=>!document.querySelector(`[data-touch=${a}]`).hidden));
  assert.deepEqual(duelButtons,['attack','melee','ranged','magic','dodge','guard'],'phone duel buttons');
  await page.evaluate(()=>courtyard.endDuel());
  await page.evaluate(()=>courtyard.goto('duel'));await draw(12);
  assert.equal(await page.evaluate(()=>document.querySelector('[data-touch=interact]').hidden),false);
  assert.deepEqual(expected404(errors),[]);
  console.log(`Courtyard: ten stations named, an artifact worn from the reliquary and lent to a follower, the stall showed its stock and sold nothing, followers mustered, walked and fought in the ring, a slot's pack and stash stayed with the slot, stash, gear and growth panels opened and closed, rest saved, a save played its own body, a journal challenge opened a duel, Play as opened New character with that body, gate and stair lead out, the ring chose from ${ring.rows} opponents and held a duel in the courtyard that was won and yielded, and a thumb walked ${(before.z-after).toFixed(2)} units on a phone.`);
}else{
  await mkdir(out,{recursive:true});
  for(const [name,viewport,at] of [['desktop',{width:1280,height:800,deviceScaleFactor:1},null],['desktop-ring',{width:1280,height:800,deviceScaleFactor:1},'duel'],['phone',phone,null],['phone-stash',phone,'stash'],['phone-ring',phone,'duel-open'],['phone-duel',phone,'duel-fight'],['desktop-duel',{width:1280,height:800,deviceScaleFactor:1},'duel-fight']]){
    await open('',viewport);
    if(at)await page.evaluate(id=>{courtyard.goto(id.replace(/-(open|fight)$/,''));if(id.endsWith('-open'))courtyard.actions.duel();if(id.endsWith('-fight'))courtyard.startDuel('alma_tern');},at);
    if(at?.endsWith('-fight'))await page.waitForFunction(()=>courtyard.duel?.phase==='playing',{timeout:120000});
    await draw(4);
    for(let i=0;i<30;i++)await page.evaluate(t=>courtyard.frame(t),4+i/60);
    await page.screenshot({path:join(out,name+'.png')});
    console.log('wrote',name);
  }
  if(errors.length)console.error(errors.join('\n'));
}
await browser.close();server.close();
