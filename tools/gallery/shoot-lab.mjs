// Screenshots of the atmosphere lab for every requested region and tier.
// node tools/gallery/shoot-lab.mjs OUT_DIR [region,...] [tier,...]
// CHROME_PATH sets the browser. THREE_DIR points at a local three@0.160.0
// package so the page's CDN import map can be served offline.
import http from 'node:http';
import {readFile,mkdir} from 'node:fs/promises';
import {extname,join,resolve} from 'node:path';
import {createRequire} from 'node:module';

const [out='lab-shots',regionList='coast',tierList='ultra,low',pitch='40']=process.argv.slice(2);
// SITE_ROOT points the lab at another tree, such as a WEB checkout, to verify a publish.
const root=resolve(process.env.SITE_ROOT??new URL('../../site',import.meta.url).pathname);
const three=resolve(process.env.THREE_DIR??'node_modules/three');
const puppeteer=(await import(process.env.PUPPETEER??'puppeteer-core')).default;
const types={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.glb':'model/gltf-binary','.webp':'image/webp','.png':'image/png'};
const server=http.createServer(async(req,res)=>{
  try{
    const path=decodeURIComponent(new URL(req.url,'http://x').pathname);
    const file=join(root,path.endsWith('/')?path+'index.html':path);
    if(!file.startsWith(root))throw Error('outside');
    const body=await readFile(file);
    res.writeHead(200,{'content-type':types[extname(file)]??'application/octet-stream'});
    res.end(body);
  }catch{res.writeHead(404);res.end();}
}).listen(0);
const port=server.address().port;
await mkdir(out,{recursive:true});
const browser=await puppeteer.launch({executablePath:process.env.CHROME_PATH??'/usr/bin/google-chrome',headless:'new',
  args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const page=await browser.newPage();
await page.setViewport({width:1280,height:720,deviceScaleFactor:1});
await page.setRequestInterception(true);
page.on('request',async r=>{
  const u=r.url(),cdn='https://cdn.jsdelivr.net/npm/three@0.160.0/';
  if(!u.startsWith(cdn))return r.continue();
  try{r.respond({status:200,contentType:'text/javascript',headers:{'access-control-allow-origin':'*'},body:await readFile(join(three,u.slice(cdn.length)))});}
  catch{r.respond({status:404});}
});
page.on('pageerror',e=>console.error('page error:',e.message));
page.on('console',m=>{if(m.type()==='error'||m.type()==='warning')console.error('console:',m.text());});
for(const region of regionList.split(','))for(const tier of tierList.split(',')){
  await page.goto(`http://127.0.0.1:${port}/fight/lab/?shot=1&region=${encodeURIComponent(region)}&tier=${tier}&pitch=${pitch}${process.env.BENCH?'&fighters=4':''}`);
  await page.waitForFunction('window.lab?.ready',{timeout:240000});
  // SHOT_EVAL runs in the page before the frames, for side-by-side diagnosis; SHOT_SUFFIX names the variant.
  if(process.env.SHOT_EVAL)await page.evaluate(process.env.SHOT_EVAL);
  // BENCH=n times n frames with four fighters instead of taking a screenshot.
  if(process.env.BENCH){
    const r=await page.evaluate(n=>window.lab.bench(n),Number(process.env.BENCH));
    console.log(`bench ${region} ${tier}: median ${r.median.toFixed(1)} ms, p90 ${r.p90.toFixed(1)} ms`);continue;
  }
  for(const t of [3.8,3.85,3.9,4])await page.evaluate(t=>window.lab.frame(t),t);
  const name=`${region.replace(/\W+/g,'-').toLowerCase()}-${tier}${pitch==='40'?'':'-pitch'+pitch}${process.env.SHOT_SUFFIX??''}.png`;
  await page.screenshot({path:join(out,name)});
  console.log('wrote',name);
}
await browser.close();server.close();
