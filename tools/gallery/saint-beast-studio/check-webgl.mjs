/** Load a production draft via the game client loader and exercise a named joint in WebGL. */
import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const [repository, staged, ...requested] = process.argv.slice(2);
if (!repository || !staged) throw Error('Usage: node check-webgl.mjs REPO MODELS [ID ...]');
const scope=resolve(repository);
const { createServer }=await import(pathToFileURL(resolve(scope,'node_modules/vite/dist/node/index.js')));
const { chromium }=await import(pathToFileURL(resolve(scope,'node_modules/playwright/index.mjs')));
const source=JSON.parse(await readFile(resolve(scope,'packages/content/src/saint-procession.json'),'utf8'));
const files = new Map();
for (const {id} of source.beasts.filter(r=>!requested.length||requested.includes(r.id))) {
  const file=id;
  const bytes=await readFile(resolve(staged,id,'model.glb'));
  const path='assets/3d/runtime/bridge/review/'+id+'.glb';
  files.set('/'+path,{file,bytes,dependency:{id,path,kind:'glb',encodedBytes:bytes.length,sha256:createHash('sha256').update(bytes).digest('hex')}});
}
const root = resolve(scope,'apps/client');
const server = await createServer({ root, configFile: false, logLevel: 'error',
  server: { host: '127.0.0.1', port: 0, hmr: false },
  plugins: [{ name: 'serve-review-glb', configureServer(vite) {
    vite.middlewares.use((req, res, next) => {
      if (files.has(req.url)) {
        res.setHeader('Content-Type', 'model/gltf-binary');
        res.end(files.get(req.url).bytes);
      } else if (req.url === '/review.html') {
        res.setHeader('Content-Type', 'text/html');
        res.end('<!doctype html><style>*{margin:0}canvas{display:block}</style><canvas></canvas>');
      } else next();
    });
  } }] });
let browser;
try {
  await server.listen();
  browser = await chromium.launch({ executablePath: process.env.ACTOR_REVIEW_BROWSER || undefined,
    args: ['--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: {width:256,height:256} });
  await page.goto(new URL('review.html', server.resolvedUrls.local[0]).href);
  const receipts={};
  for (const {file,dependency} of files.values()){
  const result = await page.evaluate(async ({dependency}) => {
    const { createGltfDependencyLoader } = await import('/src/world/AssetResidencyManager.ts');
    const T = await import('/node_modules/three/build/three.module.js');
    const asset = await createGltfDependencyLoader()(dependency,new AbortController().signal);
    const root = asset.scene;
    const scene = new T.Scene();
    scene.background = new T.Color(0x302e30);
    scene.add(root,new T.HemisphereLight(0xfff4d9,0x747077,2.4));
    const key = new T.DirectionalLight(0xffe6c1,2.7);
    key.position.set(-2,3,4);
    scene.add(key);
    const bounds = new T.Box3().setFromObject(root,true);
    const center = bounds.getCenter(new T.Vector3());
    const span = bounds.getSize(new T.Vector3()).length();
    const cam = new T.OrthographicCamera(-span*.49,span*.49,span*.49,-span*.49,span*.01,span*8);
    cam.position.copy(center).add(new T.Vector3(.45,.35,1).normalize().multiplyScalar(span*2));
    cam.lookAt(center);
    const renderer = new T.WebGLRenderer({ canvas:document.createElement('canvas'),antialias:true,preserveDrawingBuffer:true });
    renderer.setSize(256,256);
    renderer.toneMapping = T.ACESFilmicToneMapping;
    const meshes=[], bones=[];
    root.traverse(o=>{ if(o.isSkinnedMesh)meshes.push(o); if(o.isBone)bones.push(o); });
    const candidates=bones.filter(b=>b.parent?.isBone && b.children.some(c=>c.isBone));
    const bone=bones.find(b=>b.name==='Ring10') || candidates[0] || bones.find(b=>b.parent?.isBone);
    if(!bone || !meshes.length)throw Error('No deforming skeleton');
    const joint=bone.name;
    function sample(){
      root.updateMatrixWorld(true);
      const samples=[];
      for(const mesh of meshes){

        mesh.skeleton.update();
        const count=mesh.geometry.attributes.position.count;
        for(let i=0;i<count;i+=Math.max(1,Math.floor(count/512))){
          samples.push(mesh.getVertexPosition(i,new T.Vector3()).applyMatrix4(mesh.matrixWorld));
        }
      }
      return samples;
    }
    function frame(){
      renderer.render(scene,cam);
      const gl=renderer.getContext();
      const pixels=new Uint8Array(256*256*4);
      gl.readPixels(0,0,256,256,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
      return pixels;
    }
    const rest=sample(), baseline=frame();
    bone.rotateY(.43);
    const posed=sample(), pixels=frame();
    let moved=0,peak=0,changedPixels=0,modelPixels=0;
    for(let i=0;i<posed.length;i++){
      const delta=posed[i].distanceTo(rest[i])/span;
      if(delta>.0001)moved++;
      peak=Math.max(delta,peak);
    }
    for(let i=0;i<pixels.length;i+=4){
      const change=Math.max(...[0,1,2].map(k=>Math.abs(pixels[i+k]-baseline[i+k])));
      if(change>3)changedPixels++;
      if(Math.max(...[0,1,2].map(k=>Math.abs(pixels[i+k]-pixels[k])))>12)modelPixels++;
    }
    if(!moved || moved===posed.length || !changedPixels || modelPixels<170 || asset.animations.length!==0)
      throw new Error(JSON.stringify({moved,changedPixels,modelPixels,clips:asset.animations.length}));
    renderer.dispose();renderer.forceContextLoss();asset.scene.traverse(o=>o.geometry?.dispose());
    return {joint,bones:bones.length,meshes:meshes.length,sampledVertices:posed.length,
      movedVertices:moved,peakTravelInModelDiagonals:peak,changedPixels,modelPixels,animationClips:asset.animations.length};
  }, {dependency});
  const reportFile=resolve(staged,file,'review.json');
  const report=JSON.parse(await readFile(reportFile,'utf8'));
  if(report.sha256!==dependency.sha256)throw Error('Imported model changed during check');
  report.webgl={sha256:dependency.sha256,...result};
  await writeFile(reportFile,JSON.stringify(report,null,2)+'\n');
  receipts[file]=report.webgl;console.log(file,result.changedPixels);
  }
  console.log(Object.keys(receipts).length+'/'+files.size+' WebGL poses passed');
} finally {
  await browser?.close();
  await server.close();
}
