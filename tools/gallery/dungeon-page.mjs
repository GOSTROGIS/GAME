// Drives the dungeon floor page in headless Chrome.
//   node tools/gallery/dungeon-page.mjs test
//   node tools/gallery/dungeon-page.mjs shots OUT_DIR [quality,...]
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

const [mode='test',out='dungeon-shots',qualities='ultra,low']=process.argv.slice(2);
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

async function media(url){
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
page.on('request',async r=>{
  const u=r.url(),cdn='https://cdn.jsdelivr.net/npm/three@0.160.0/';
  fetched.push(u);
  try{
    if(u.startsWith(cdn))return r.respond({status:200,contentType:'text/javascript',headers:{'access-control-allow-origin':'*'},body:await readFile(join(three,u.slice(cdn.length)))});
    if(u.startsWith('https://media.githubusercontent.com/'))return r.respond({status:200,contentType:'model/gltf-binary',headers:{'access-control-allow-origin':'*'},body:await media(u)});
    r.continue();
  }catch(e){errors.push('request '+u+': '+e.message);r.respond({status:404});}
});
// A tree without built rig copies has no manifest: the page falls back, so that 404 is expected.
let missingManifest=0;
page.on('response',r=>{if(r.status()===404&&r.url().endsWith('/fight/rigs/manifest.json'))missingManifest++;else if(r.status()>=400)console.error('HTTP',r.status(),r.url());});
page.on('pageerror',e=>{errors.push('page: '+e.message);console.error('page:',e.message);});
page.on('console',m=>{if(m.type()==='error')errors.push('console: '+m.text());if(process.env.VERBOSE)console.error('console:',m.type(),m.text());});

async function open(query){
  await page.goto(`http://127.0.0.1:${port}/fight/dungeon/?shot=1&${query}`);
  await page.waitForFunction('window.dungeon?.ready',{timeout:Number(process.env.READY_MS??300000)});
}
async function draw(t=4){for(const s of [t-.2,t-.15,t-.1,t])await page.evaluate(s=>window.dungeon.frame(s),s);}

if(mode==='diag'){
  await open('region=Dunmire&tier=1&seed=1&quality=low');await draw();
  console.log(JSON.stringify(await (await import(process.argv[3])).default(page),null,1));
}else if(mode==='test'){
  await open('region=Dunmire&tier=1&seed=1&quality=low');
  await draw();
  const start=await page.evaluate(()=>({room:dungeon.run.room,phase:dungeon.run.phase,rooms:dungeon.floor.rooms.length,title:document.getElementById('title').textContent}));
  assert.deepEqual(start,{room:0,phase:'exploring',rooms:8,title:'Dunmire'});
  // The descent from the Sill Yard crosses regions by depth: the Underways
  // first, then the fire of Cinderward, then the snow of the frontier.
  for(const [depth,region] of [[1,'Hearthmere Underways'],[4,'Cinderward'],[7,'Veil Coast Frontier']]){
    await open(`from=courtyard&tier=1&seed=1&descent=${depth}&quality=low&provision=0`);
    assert.equal(await page.evaluate(()=>document.getElementById('title').textContent),region,'descent depth '+depth);
  }
  await open('region=Dunmire&tier=1&seed=1&quality=low');
  await draw();
  // Walk into the first open neighbour: its foes wake and the fight starts.
  const next=await page.evaluate(()=>dungeon.floor.links.find(l=>l.a===0&&!l.lock)?.b??dungeon.floor.links.find(l=>l.b===0&&!l.lock).a);
  await page.evaluate(id=>dungeon.goto(id),next);
  await draw(5);
  const fighting=await page.evaluate(()=>({phase:dungeon.run.phase,foes:dungeon.fight?.actors.filter(a=>a.side==='foes').length,fightPhase:dungeon.fight?.phase}));
  assert.equal(fighting.phase,'fighting');
  assert(fighting.foes>=1);
  assert.equal(fighting.fightPhase,'playing');
  // A few real frames of combat run without error.
  for(let i=0;i<30;i++)await page.evaluate(t=>dungeon.frame(t),5+i/60);
  // The Warden keeps the yard's arts: Q crushes, E throws a dart, R casts a sigil.
  const arts={};
  for(const [key,style] of [['KeyQ','melee'],['KeyE','ranged'],['KeyR','magic']]){
    await page.evaluate(()=>{const me=dungeon.fight.actors[0];Object.assign(me,{cooldown:0,stamina:me.stats.stamina,focus:me.maxFocus,hp:me.stats.hp});me.clip='Idle';});
    await page.keyboard.down(key);
    let seen=null;
    for(let i=0;i<40&&!seen;i++){
      await page.evaluate(t=>dungeon.frame(t),6+i/60);
      seen=await page.evaluate(()=>{const me=dungeon.fight.actors[0];return me.clip==='Attack'?me.style:null;});
    }
    await page.keyboard.up(key);
    arts[key]=seen;
    for(let i=0;i<90;i++)await page.evaluate(t=>dungeon.frame(t),8+i/60);
  }
  assert.deepEqual(arts,{KeyQ:'melee',KeyE:'ranged',KeyR:'magic'},'the Warden\'s arts');
  assert(await page.evaluate(()=>dungeon.clear()));
  await draw(6);
  const after=await page.evaluate(id=>({phase:dungeon.run.phase,cleared:dungeon.run.cleared.includes(id)}),next);
  assert.deepEqual(after,{phase:'exploring',cleared:true});
  // The map shows something: count lit pixels.
  const lit=await page.evaluate(()=>{const c=document.getElementById('map'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i])n++;return n;});
  assert(lit>500,'the minimap is empty');
  // Walking back and forth between two cleared rooms must not grow GPU memory.
  const memory=async()=>page.evaluate(()=>dungeon.memory);
  await page.evaluate(()=>dungeon.goto(0));await draw(7);
  await page.evaluate(id=>dungeon.goto(id),next);await draw(7.1);
  const memBefore=await memory();
  for(let i=0;i<10;i++){
    await page.evaluate(()=>dungeon.goto(0));await draw(8+i);
    await page.evaluate(id=>dungeon.goto(id),next);await draw(8.5+i);
  }
  const memAfter=await memory();
  assert(memAfter.geometries<=memBefore.geometries,`geometries grew from ${memBefore.geometries} to ${memAfter.geometries} over 20 rooms`);
  assert(memAfter.textures<=memBefore.textures,`textures grew from ${memBefore.textures} to ${memAfter.textures} over 20 rooms`);
  // Step 4: loot on the floor is picked up by walking over it, tools go on
  // the belt and are saved at once, a found item stays in the pack.
  await page.evaluate(()=>{const e=dungeon.explorer;for(const id of ['tincture','tool:lantern:2','armour:mail'])dungeon.drop(id,e.x,e.z);});
  for(let i=0;i<5;i++)await page.evaluate(t=>dungeon.frame(t),20+i/60);
  // Saves are batched: flush, then read what reached storage.
  await page.evaluate(()=>dungeon.saves.flush());
  const loot=await page.evaluate(()=>({pack:dungeon.run.pack,belt:dungeon.run.belt,saved:JSON.parse(dungeon.saves.getItem('hollow-march:dungeon:v1')).belts['bell-warden'],
    // Only the three dropped here: a foe cleared in this room may have left its own loot further off.
    ground:(dungeon.ground.get(dungeon.run.room)??[]).filter(g=>['tincture','tool:lantern:2','armour:mail'].includes(g.id)).length,strip:document.querySelectorAll('#pack .slot').length}));
  // A fresh save carries the starting kit: three tinctures and a tin lantern.
  assert.deepEqual(loot.pack,[{id:'tincture',n:4,found:1},{id:'armour:mail',n:1,found:1}]);
  assert.deepEqual(loot.belt,{lantern:2});
  assert.deepEqual(loot.saved,{lantern:2},'a tool is saved as soon as it is taken, by the next flush');
  assert.equal(loot.ground,0);
  assert.equal(loot.strip,12);
  assert.equal(await page.evaluate(()=>dungeon.drink('tincture')),false,'nothing to mend outside a fight');
  // Experience was paid for the room cleared earlier.
  assert(await page.evaluate(async()=>{await dungeon.saves.flush();return JSON.parse(dungeon.saves.getItem('hollow-march:yard-growth:v1'))?.earned>0;}),'no experience was saved');
  // In a fight a tincture mends, and a death leaves the found mail on the stain.
  const fightRoom=await page.evaluate(()=>dungeon.floor.rooms.find(r=>r.foes?.length&&!dungeon.run.cleared.includes(r.id)&&r.kind==='room').id);
  await page.evaluate(id=>dungeon.goto(id),fightRoom);await draw(30);
  await page.evaluate(()=>{const me=dungeon.fight.actors[0];me.hp=me.stats.hp*.3;});
  assert.equal(await page.evaluate(()=>dungeon.drink('tincture')),true);
  const mended=await page.evaluate(()=>{const me=dungeon.fight.actors[0];return {hp:me.hp/me.stats.hp,pack:dungeon.run.pack};});
  assert(Math.abs(mended.hp-.65)<.01,'a tincture restores 35% health');
  assert.deepEqual(mended.pack,[{id:'tincture',n:3},{id:'armour:mail',n:1,found:1}]);
  await page.evaluate(()=>{const me=dungeon.fight.actors[0];me.downed=true;me.hp=0;dungeon.fight.phase='lost';});
  await draw(31);
  const fell=await page.evaluate(()=>({stain:dungeon.run.bloodstain,pack:dungeon.run.pack,belt:dungeon.run.belt}));
  assert.deepEqual(fell.stain.items,[{id:'armour:mail',n:1}]);
  assert.deepEqual(fell.pack,[{id:'tincture',n:3}]);
  assert.deepEqual(fell.belt,{lantern:2},'the belt is never lost');
  // The provisioning panel moves a slot between pack and stash.
  await page.evaluate(()=>{(dungeon.save.stashes['bell-warden']??=[]).push({id:'salts',n:3});dungeon.provisions('Test','Note',[],'Done');});
  const panel=await page.evaluate(()=>{const d=document.getElementById('provisions');return {open:d.open,slots:d.querySelectorAll('.slot').length};});
  assert.deepEqual(panel,{open:true,slots:12+120});
  await page.evaluate(()=>document.querySelector('#provisions .sides section:last-child button.slot').click());
  assert.deepEqual(await page.evaluate(()=>dungeon.save.pack),[{id:'tincture',n:3},{id:'salts',n:3}]);
  await page.evaluate(()=>document.querySelector('#provisions .done').click());
  assert.equal(await page.evaluate(()=>document.getElementById('provisions').open),false);
  console.log('Step 4: pickup, belt save, experience, tincture, bloodstain and provisions checked.');
  // With compressed copies published, the Warden comes from its copy.
  const copies=await readFile(join(root,'fight/rigs/manifest.json'),'utf8').then(JSON.parse).catch(()=>null);
  const usedCopy=fetched.some(u=>/\/fight\/rigs\/[0-9a-f]{64}\.glb$/.test(u));
  const usedSource=fetched.some(u=>u.endsWith('/fight/assets/bell-warden.glb'));
  if(copies?.local?.['bell-warden'])assert(usedCopy&&!usedSource,'the Warden did not load from its compressed copy');
  else assert(usedSource,'the Warden did not load from its source');
  assert.deepEqual(errors.filter(e=>!(missingManifest&&/404/.test(e))),[]);
  console.log(`Warden loaded from its ${usedCopy?'compressed copy':'source'}.`);
  // Phones: a thumb on the left half walks the Warden, the keyboard help is
  // hidden, and the fight buttons show only in a fight.
  await page.emulate({viewport:{width:412,height:915,deviceScaleFactor:1,isMobile:true,hasTouch:true},
    userAgent:'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36'});
  await open('region=Dunmire&tier=1&seed=1&quality=low&provision=0');await draw();
  const cdp=await page.target().createCDPSession();
  const finger=(type,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x:100,y,id:1}]});
  const phone=await page.evaluate(()=>({shown:document.querySelector('.touch-ui').classList.contains('shown'),
    help:getComputedStyle(document.getElementById('help')).display,strike:document.querySelector('[data-touch=attack]').hidden,z:dungeon.explorer.z}));
  assert.deepEqual(phone,{shown:true,help:'none',strike:true,z:0});
  await finger('touchStart',760);for(let i=1;i<=8;i++)await finger('touchMove',760-i*8);
  for(let i=0;i<60;i++)await page.evaluate(t=>dungeon.frame(t),40+i/60);
  const walked=await page.evaluate(()=>dungeon.explorer.z);
  await finger('touchEnd');
  assert(walked<-2,'a thumb drag walked the Warden '+walked.toFixed(2)+' units, not forward');
  // In a fight the phone shows every art beside the strike.
  const phoneFight=await page.evaluate(()=>dungeon.floor.rooms.find(r=>r.foes?.length&&!dungeon.run.cleared.includes(r.id)&&r.kind==='room').id);
  await page.evaluate(id=>dungeon.goto(id),phoneFight);
  for(let i=0;i<10;i++)await page.evaluate(t=>dungeon.frame(t),50+i/60);
  const shownArts=await page.evaluate(()=>['attack','melee','ranged','magic','dodge','guard'].filter(a=>!document.querySelector(`[data-touch=${a}]`).hidden));
  assert.deepEqual(shownArts,['attack','melee','ranged','magic','dodge','guard'],'phone fight buttons');
  console.log(`Phone: the thumb stick walked the Warden ${(-walked).toFixed(2)} units in one second, help hidden, and a fight shows strike, crush, dart, sigil, dodge and guard.`);
  // Followers: the save's slots come down, walk behind out of a fight, fight
  // beside the player on their own, grow on their own, and a beaten fighter
  // joins on a lucky roll.
  await page.emulate({viewport:{width:1280,height:800,deviceScaleFactor:1},userAgent:await browser.userAgent()});
  await open('region=Dunmire&tier=1&seed=1&quality=low&provision=0');
  await page.evaluate(()=>{const s=dungeon.save;s.followers={recruited:['alma_tern','joss_ell'],slots:[{who:'alma_tern',pack:[{id:'tincture',n:2}],stash:[]},{who:'joss_ell',pack:[],stash:[]},{who:null,pack:[],stash:[]}]};dungeon.store.write(s);return dungeon.saves.flush();});
  await open('region=Dunmire&tier=1&seed=1&quality=low&provision=0');await draw();
  const walkers=await page.evaluate(()=>dungeon.escort.walkers.map(w=>({id:w.id,loaded:Boolean(w.view)})));
  assert.deepEqual(walkers,[{id:'alma_tern',loaded:true},{id:'joss_ell',loaded:true}]);
  const trailed=await page.evaluate(()=>{dungeon.explorer.x=0;dungeon.explorer.z=0;for(let i=0;i<120;i++)dungeon.frame(60+i/60);
    return dungeon.escort.walkers.map(w=>Math.hypot(w.x-dungeon.explorer.x,w.z-dungeon.explorer.z));});
  assert(trailed.every(d=>d<3.5),'followers stand near the player out of a fight: '+trailed.map(d=>d.toFixed(2)));
  assert.equal(await page.evaluate(()=>document.querySelectorAll('#party .follower').length),2,'each follower has a bar');
  const followFight=await page.evaluate(()=>dungeon.floor.rooms.find(r=>r.foes?.length&&!dungeon.run.cleared.includes(r.id)&&r.kind==='room').id);
  await page.evaluate(id=>dungeon.goto(id),followFight);
  const fought=await page.evaluate(()=>{
    const f=dungeon.fight;const party=f.actors.filter(a=>a.side==='party').map(a=>a.id+':'+a.control);
    const foes=f.actors.filter(a=>a.side==='foes');const before=foes.reduce((n,a)=>n+a.hp,0);
    for(const a of f.actors)if(a.side==='party'&&a.id==='warden'){a.hp=a.stats.hp*50;a.stats={...a.stats,hp:a.stats.hp*50};}
    const alma=f.actors.find(a=>a.id==='f0');alma.hp=Math.round(alma.stats.hp*.2);const low=alma.hp;
    dungeon.frame(69.9);
    const drank={hp:alma.hp>low,left:dungeon.save.followers.slots[0].pack.find(x=>x.id==='tincture')?.n??0};
    for(let i=0;i<60*40&&dungeon.fight;i++)dungeon.frame(70+i/60);
    return {drank,party,before,after:dungeon.fight?dungeon.fight.actors.filter(a=>a.side==='foes').reduce((n,a)=>n+a.hp,0):0,over:!dungeon.fight};
  });
  assert.deepEqual(fought.party,['warden:player','f0:ai','f1:ai']);
  assert.deepEqual(fought.drank,{hp:true,left:1},'a hurt follower drank a tincture from its slot pack');
  assert(fought.after<fought.before,'the followers struck the foes with the player standing idle');
  const grew=await page.evaluate(()=>JSON.parse(dungeon.saves.getItem('hollow-march:yard-growth:v1:alma_tern')??'null')?.earned??0);
  if(fought.over)assert(grew>0,'a follower earns its own marks');
  const recruitRoom=await page.evaluate(()=>dungeon.floor.rooms.find(r=>r.foes?.length&&!dungeon.run.cleared.includes(r.id)&&r.kind==='room')?.id);
  if(recruitRoom!=null){
    await page.evaluate(async id=>{dungeon.recruitRoll=()=>0;await dungeon.goto(id);dungeon.clear();},recruitRoom);
    const recruited=await page.evaluate(()=>dungeon.save.followers.recruited);
    assert(recruited.length>2,'a beaten fighter joined on a lucky roll: '+recruited.join(', '));
  }
  console.log('Followers: two came down, trailed the player, fought on their own'+(fought.over?', won the room and grew':'')+(recruitRoom!=null?', and a beaten fighter joined on a lucky roll.':'.'));
  console.log(`Dungeon page: start room, fight, clear, minimap and 20 room changes passed (geometries ${memBefore.geometries} to ${memAfter.geometries}, textures ${memBefore.textures} to ${memAfter.textures}).`);
}else{
  await mkdir(out,{recursive:true});
  const scenes=[
    ['dunmire-room','region=Dunmire&tier=2&seed=4',async()=>{
      const id=await page.evaluate(()=>dungeon.floor.links.find(l=>l.a===0&&!l.lock)?.b??dungeon.floor.links.find(l=>l.b===0).a);
      await page.evaluate(id=>dungeon.goto(id),id);
    }],
    ['cinderward-boss','region=Cinderward&tier=3&seed=2',async()=>page.evaluate(()=>dungeon.goto(dungeon.floor.boss))],
    ['dunmire-start','region=Dunmire&tier=4&seed=9',async()=>{}],
    // Step 4: a rusted grate and an unlit passage, the lantern on the belt,
    // and loot lying where the foes fell.
    ['skill-doors','region=Dunmire&tier=2&seed=4',async()=>{
      await page.evaluate(async()=>{
        dungeon.run.belt.lantern=1;
        const l=dungeon.floor.links.find(l=>l.obstacle?.kind==='pry');
        await dungeon.goto(l.a);
        if(dungeon.fight)dungeon.clear();
        dungeon.ground.get(dungeon.run.room)?.length;
        const e=dungeon.explorer;
        [['armour:plate',2.2,1.4],['gear:bell-warden:head:vigil',-2.4,1.8],['tool:pry:2',1.2,-2.2],['tincture',-1,-1.5]].forEach(([id,x,z])=>dungeon.drop(id,e.x+x,e.z+z));
      });
    }]
  ];
  for(const quality of qualities.split(','))for(const [name,query,setup] of scenes){
    await open(query+'&quality='+quality);
    await setup();
    await draw(4);
    for(let i=0;i<20;i++)await page.evaluate(t=>dungeon.frame(t),4+i/60);
    await page.screenshot({path:join(out,`${name}-${quality}.png`)});
    console.log('wrote',name,quality);
  }
  if(errors.length)console.error(errors.join('\n'));
}
await browser.close();server.close();
