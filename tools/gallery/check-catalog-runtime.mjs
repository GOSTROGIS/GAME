/** Draw each catalog export twice through the client loader and record its observed runtime cost. */
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {resolve,relative,sep} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createServer} from 'vite';
import {chromium} from 'playwright';

const [catalogPath,assetRoot,reportPath]=process.argv.slice(2);
if(!reportPath)throw Error('Expected catalog.json, actor-production root, and output CSV');
const catalog=JSON.parse(await readFile(catalogPath,'utf8'));
const base=resolve(assetRoot);
const client=fileURLToPath(new URL('../../apps/client/',import.meta.url));
const byRoute=new Map();
for(const [key,record] of Object.entries(catalog.actors)){
  const local=resolve(base,record.model);
  if(relative(base,local).split(sep)[0]==='..')throw Error('Path outside production root');
  byRoute.set('/assets/3d/runtime/bridge/review/'+key+'.glb',{key,record,local});
}
const server=await createServer({root:client,configFile:false,logLevel:'error',server:{host:'127.0.0.1',port:0,hmr:false},
  plugins:[{name:'model-review-files',configureServer(vite){
    vite.middlewares.use(async(req,res,next)=>{
      if(req.url==='/review.html'){res.setHeader('Content-Type','text/html');res.end('<!doctype html><canvas></canvas>');return}
      const actor=byRoute.get(req.url);
      if(!actor){next();return}
      try{
        const bytes=await readFile(actor.local);
        if(bytes.length!==actor.record.bytes || createHash('sha256').update(bytes).digest('hex')!==actor.record.sha256)throw Error('Catalog digest mismatch');
        res.setHeader('Content-Type','model/gltf-binary');res.setHeader('Cache-Control','no-store');res.end(bytes);
      }catch(error){next(error)}
    });
  }}]});
const rows=['actor,sha256,triangles,drawCalls,bones,frontPixels,combatPixels,changedPixels'];
let browser;
try{
  await server.listen();
  browser=await chromium.launch({executablePath:process.env.ACTOR_REVIEW_BROWSER||undefined,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const page=await browser.newPage();
  await page.goto(new URL('review.html',server.resolvedUrls.local[0]).href);
  await page.evaluate(async()=>{
    const T=await import('/node_modules/three/build/three.module.js');
    const {createGltfDependencyLoader}=await import('/src/world/AssetResidencyManager.ts');
    const load=createGltfDependencyLoader();
    const renderer=new T.WebGLRenderer({canvas:document.querySelector('canvas'),preserveDrawingBuffer:true});
    const size=192;renderer.setSize(size,size);
    window.checkActor=async dep=>{
      const asset=await load(dep,new AbortController().signal);
      const scene=new T.Scene();scene.background=new T.Color(0x343137);
      scene.add(asset.scene,new T.HemisphereLight(0xfff1dc,0x858190,2.3));
      const light=new T.DirectionalLight(0xffebcc,2.4);light.position.set(-2,3,4);scene.add(light);
      const bounds=new T.Box3().setFromObject(asset.scene,true);
      const center=bounds.getCenter(new T.Vector3()),span=bounds.getSize(new T.Vector3()).length();
      if(!Number.isFinite(span)||span<=0||asset.animations.length)throw Error('Invalid bounds or unexpected clips');
      const camera=new T.OrthographicCamera(-span*.55,span*.55,span*.55,-span*.55,span*.001,span*8);
      const gl=renderer.getContext();
      function view(direction){
        camera.position.copy(center).addScaledVector(direction.normalize(),2*span);camera.lookAt(center);renderer.render(scene,camera);
        const pixels=new Uint8Array(size*size*4);gl.readPixels(0,0,size,size,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
        return pixels;
      }
      const front=view(new T.Vector3(0,0,1)),combat=view(new T.Vector3(.64,.38,1));
      let f=0,c=0,delta=0,bones=0;
      for(let i=0;i<front.length;i+=4){
        const diff=(a,b,offset)=>Math.max(...[0,1,2].map(k=>Math.abs(a[i+k]-b[offset+k])));
        if(diff(front,front,0)>10)f++;
        if(diff(combat,combat,0)>10)c++;
        if(diff(front,combat,i)>8)delta++;
      }
      const {triangles,calls}=renderer.info.render;
      const geometry=new Set(),materials=new Set(),textures=new Set(),skeletons=new Set();
      asset.scene.traverse(o=>{
        if(o.isBone)bones++;
        if(o.geometry)geometry.add(o.geometry);
        if(o.skeleton)skeletons.add(o.skeleton);
        for(const m of (Array.isArray(o.material)?o.material:[o.material]).filter(Boolean))materials.add(m);
      });
      for(const m of materials){for(const tex of Object.values(m))if(tex?.isTexture)textures.add(tex);m.dispose()}
      for(const tex of textures){tex.dispose();tex.image?.close?.()}
      for(const g of geometry)g.dispose();for(const s of skeletons)s.dispose();
      renderer.renderLists.dispose();
      if(Math.min(f,c,delta)<25||triangles<1||calls<1)throw Error(JSON.stringify({f,c,delta,triangles,calls}));
      return [triangles,calls,bones,f,c,delta];
    };
  });
  for(const [route,{key,record}] of byRoute){
    try{
      const dep={id:key.replace('/','-'),path:route.slice(1),kind:'glb',encodedBytes:record.bytes,sha256:record.sha256};
      const result=await page.evaluate(d=>window.checkActor(d),dep);
      rows.push([key,record.sha256,...result].join(','));
    }catch(error){throw Error('WebGL failed for '+key,{cause:error})}
  }
  await writeFile(reportPath,rows.join('\n')+'\n');
  console.log(rows.length-1,'exports loaded, hash-checked and drawn from two angles');
}finally{await browser?.close();await server.close()}
