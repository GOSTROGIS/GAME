// The artifact kit: a local page for authoring handmade artifacts.
//   node tools/artifact-kit/serve.mjs [port]
// then open http://localhost:PORT/tools/artifact-kit/
// It is never published: the live site does not show how artifacts are made.
// "Add to the list" checks the entry against every handmade artifact and the
// whole procedural catalogue, then writes it into
// site/fight/catalogue/handmade-list.mjs.
import http from 'node:http';
import {readFile,writeFile} from 'node:fs/promises';
import {extname,join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const repo=resolve(new URL('../..',import.meta.url).pathname);
const listFile=join(repo,'site/fight/catalogue/handmade-list.mjs');
const types={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.css':'text/css'};

async function currentList(){
  const url=pathToFileURL(listFile).href+'?t='+Date.now();
  return (await import(url)).default;
}

// The entry is written as plain JSON inside the array, last.
async function addEntry(entry){
  const {checkHandmadeList}=await import(pathToFileURL(join(repo,'site/fight/catalogue/handmade.mjs')).href+'?t='+Date.now());
  const list=await currentList();
  const problems=checkHandmadeList([...list,entry]);
  if(problems.length)return {ok:false,problems};
  const text=await readFile(listFile,'utf8');
  const end=text.lastIndexOf('];');
  if(end<0)return {ok:false,problems:['handmade-list.mjs has no closing ];']};
  const body=text.slice(0,end).replace(/\s*$/,'');
  const sep=body.endsWith('[')?'\n':',\n';
  await writeFile(listFile,body+sep+'  '+JSON.stringify(entry)+'\n];\n');
  return {ok:true,count:list.length+1};
}

const server=http.createServer(async(req,res)=>{
  try{
    const path=decodeURIComponent(new URL(req.url,'http://x').pathname);
    if(req.method==='POST'&&path==='/kit/add'){
      let raw='';for await(const c of req)raw+=c;
      const out=await addEntry(JSON.parse(raw));
      res.writeHead(out.ok?200:400,{'content-type':'application/json'});return res.end(JSON.stringify(out));
    }
    if(path==='/kit/list'){res.writeHead(200,{'content-type':'application/json'});return res.end(JSON.stringify(await currentList()));}
    const file=join(repo,path.endsWith('/')?path+'index.html':path);
    if(!file.startsWith(repo+'/tools/artifact-kit/')&&!file.startsWith(repo+'/site/'))throw Error('outside');
    const body=await readFile(file);
    res.writeHead(200,{'content-type':types[extname(file)]??'application/octet-stream','cache-control':'no-store'});
    res.end(body);
  }catch(e){res.writeHead(404);res.end(String(e.message));}
}).listen(Number(process.argv[2]??43120),'127.0.0.1');
server.on('listening',()=>console.log('Artifact kit: http://localhost:'+server.address().port+'/tools/artifact-kit/'));
