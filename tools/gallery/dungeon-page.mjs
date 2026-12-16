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
import {readFile,mkdir,access} from 'node:fs/promises';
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
const port=server.address().port;

async function media(url){
  const file=join(cache,createHash('sha256').update(url).digest('hex')+'.glb');
  try{await access(file);}catch{await promisify(execFile)('curl',['-sfL','--max-time','180','-o',file,url]);}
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
  // With compressed copies published, the Warden comes from its copy.
  const copies=await readFile(join(root,'fight/rigs/manifest.json'),'utf8').then(JSON.parse).catch(()=>null);
  const usedCopy=fetched.some(u=>/\/fight\/rigs\/[0-9a-f]{64}\.glb$/.test(u));
  const usedSource=fetched.some(u=>u.endsWith('/fight/assets/bell-warden.glb'));
  if(copies?.local?.['bell-warden'])assert(usedCopy&&!usedSource,'the Warden did not load from its compressed copy');
  else assert(usedSource,'the Warden did not load from its source');
  assert.deepEqual(errors.filter(e=>!(missingManifest&&/404/.test(e))),[]);
  console.log(`Warden loaded from its ${usedCopy?'compressed copy':'source'}.`);
  console.log(`Dungeon page: start room, fight, clear, minimap and 20 room changes passed (geometries ${memBefore.geometries} to ${memAfter.geometries}, textures ${memBefore.textures} to ${memAfter.textures}).`);
}else{
  await mkdir(out,{recursive:true});
  const scenes=[
    ['dunmire-room','region=Dunmire&tier=2&seed=4',async()=>{
      const id=await page.evaluate(()=>dungeon.floor.links.find(l=>l.a===0&&!l.lock)?.b??dungeon.floor.links.find(l=>l.b===0).a);
      await page.evaluate(id=>dungeon.goto(id),id);
    }],
    ['cinderward-boss','region=Cinderward&tier=3&seed=2',async()=>page.evaluate(()=>dungeon.goto(dungeon.floor.boss))],
    ['dunmire-start','region=Dunmire&tier=4&seed=9',async()=>{}]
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
