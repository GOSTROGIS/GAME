// Drives the March map page in headless Chrome.
//   node tools/gallery/map-page.mjs test
//   node tools/gallery/map-page.mjs shots OUT_DIR
// CHROME_PATH sets the browser, PUPPETEER the puppeteer-core module.
import http from 'node:http';
import assert from 'node:assert/strict';
import {readFile,mkdir} from 'node:fs/promises';
import {extname,join,resolve} from 'node:path';

const [mode='test',out='map-shots']=process.argv.slice(2);
const root=resolve(process.env.SITE_ROOT??new URL('../../site',import.meta.url).pathname);
const repo=resolve(new URL('../..',import.meta.url).pathname);
const three=resolve(process.env.THREE_DIR??'node_modules/three');
const puppeteer=(await import(process.env.PUPPETEER??'puppeteer-core')).default;
const types={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.css':'text/css','.webp':'image/webp','.png':'image/png'};

const server=http.createServer(async(req,res)=>{
  try{
    const path=decodeURIComponent(new URL(req.url,'http://x').pathname);
    if(path==='/favicon.ico'){res.writeHead(204);return res.end();}
    // In the source tree the gear catalog reads its rosters from packages/, beside site/.
    const base=path.startsWith('/packages/')?repo:root;
    const file=join(base,path.endsWith('/')?path+'index.html':path);
    if(!file.startsWith(base))throw Error('outside');
    const body=await readFile(file);
    res.writeHead(200,{'content-type':types[extname(file)]??'application/octet-stream'});
    res.end(body);
  }catch{res.writeHead(404);res.end();}
}).listen(0);
const base=`http://127.0.0.1:${server.address().port}/fight/hub/`;

const browser=await puppeteer.launch({executablePath:process.env.CHROME_PATH??'/usr/bin/google-chrome',headless:'new',
  args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const page=await browser.newPage();
await page.setViewport({width:1920,height:1080,deviceScaleFactor:1});
await page.setRequestInterception(true);
const errors=[];
page.on('pageerror',e=>errors.push(e.message));
page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url());});
page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
// Headless Chrome does not use the agent proxy, so web fonts are skipped.
// The dungeon page's three.js import map points at the CDN, served from THREE_DIR.
page.on('request',async r=>{
  const u=r.url(),cdn='https://cdn.jsdelivr.net/npm/three@0.160.0/';
  if(u.startsWith('http://127.0.0.1'))return r.continue();
  if(u.startsWith(cdn))return r.respond({status:200,contentType:'text/javascript',headers:{'access-control-allow-origin':'*'},body:await readFile(join(three,u.slice(cdn.length)))});
  r.respond({status:200,contentType:'text/css',body:''});
});

async function open(query='shot=1'){
  await page.goto(base+'?'+query,{waitUntil:'networkidle0'});
  await page.waitForFunction(()=>window.march,{timeout:15000}).catch(e=>{throw Error('map page never started: '+errors.join(' / '));});
  await page.evaluate(()=>window.march.frame(0));
}
// Clears nodes straight through the save, as a finished floor would.
async function clear(ids){
  await page.evaluate(async ids=>{
    const {createStore,progressFor}=await import('../save.mjs');
    const {clearNode}=await import('../sim/map.mjs');
    const map=await fetch('../data/map.json').then(r=>r.json());
    const store=createStore(localStorage),save=store.load();
    for(const id of ids)clearNode(map,progressFor(save,'bell-warden'),id);
    store.write(save);
  },ids);
}
async function press(key){
  await page.keyboard.press(key);
  await page.evaluate(()=>window.march.step(0));
}

await page.goto(base+'?shot=1');
await page.evaluate(()=>localStorage.clear());

if(mode==='test'){
  await open();
  const fresh=await page.evaluate(()=>[...window.march.open]);
  assert.deepEqual(fresh,['Hearthmere'],'a fresh save opens only Hearthmere');

  await press('Enter');
  assert.ok(await page.evaluate(()=>window.march.panelOpen()),'Enter opens the region panel');
  const actions=await page.$$eval('#node-actions button',b=>b.map(x=>x.textContent));
  assert.ok(actions[0].startsWith('Enter at tier I'),actions.join(' | '));
  await press('Escape');
  assert.ok(!await page.evaluate(()=>window.march.panelOpen()),'Escape closes the panel');

  await clear(['Hearthmere']);
  await open();
  const {open:opened,neighbours}=await page.evaluate(async()=>{
    const {neighboursOf}=await import('../sim/map.mjs');
    return {open:[...window.march.open].sort(),neighbours:neighboursOf(window.march.map,'Hearthmere')};
  });
  assert.deepEqual(opened,['Hearthmere',...neighbours].sort(),'clearing Hearthmere opens exactly its neighbours');

  let moved=null;
  for(const key of ['ArrowDown','ArrowLeft','ArrowRight','ArrowUp']){
    await press(key);
    const at=await page.evaluate(()=>window.march.selected);
    if(at!=='Hearthmere'){moved=at;break;}
  }
  assert.ok(neighbours.includes(moved),'an arrow key walks to an open neighbour, got '+moved);

  const tap=await page.evaluate(()=>{
    const {map}=window.march,n=map.nodes.find(x=>x.id==='Hearthmere');
    return n;
  });
  assert.ok(tap);
  // A finished floor reports back: a tier I Hearthmere floor entered from
  // the map clears Hearthmere. The dungeon page is opened without rigs or
  // the provisions panel, and asked to record directly.
  await page.evaluate(()=>localStorage.clear());
  await page.goto(base.replace('/hub/','/dungeon/')+'?region=Hearthmere&tier=1&seed=3&from=map&shot=1&provision=0');
  await page.waitForFunction(()=>window.dungeon?.recordMarch,{timeout:60000});
  const reported=await page.evaluate(()=>window.dungeon.recordMarch());
  assert.deepEqual([...reported].sort(),[...neighbours].sort(),'a cleared floor opens the node\'s neighbours');
  await open();
  assert.ok(await page.evaluate(()=>window.march.cleared.has('Hearthmere')),'the map shows Hearthmere cleared');
  const real=errors.filter(e=>!/^(404|Failed to load resource)|WebGL|GPU|three/i.test(e));
  assert.deepEqual(real,[],real.join('\n'));
  console.log('Map page: fresh save, panel by keyboard, unlock on clear, walking and the floor report checked.');
}else{
  await mkdir(out,{recursive:true});
  await open();
  await page.screenshot({path:join(out,'map-fresh.png')});
  await clear(['Hearthmere','Hearthmere Underways']);
  await open('shot=1&at=Hearthmere%20Underways');
  await page.screenshot({path:join(out,'map-two-cleared.png')});
  await page.evaluate(()=>window.march.openPanel());
  await page.evaluate(()=>window.march.frame(0));
  await page.screenshot({path:join(out,'map-panel.png')});
  await page.setViewport({width:1280,height:800,deviceScaleFactor:1});
  await open('shot=1&at=Hearthmere%20Underways');
  await page.screenshot({path:join(out,'map-deck.png')});
  if(errors.length)console.log(errors.join('\n'));
}
await browser.close();server.close();
