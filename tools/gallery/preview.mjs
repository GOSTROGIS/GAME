import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import { resolve, extname, sep } from 'node:path';

const root = resolve(import.meta.dirname, '../../dist/gallery');
const base = '/HOLLOW-MARCH-WEB/';
const types = {'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.webp':'image/webp','.png':'image/png','.json':'application/json'};
createServer(async(req,res)=>{
  const pathname = new URL(req.url,'http://localhost').pathname;
  if(!pathname.startsWith(base)){res.writeHead(404).end();return}
  const relative = decodeURIComponent(pathname.slice(base.length));
  const path = resolve(root,relative,relative.endsWith('/')||!extname(relative)?'index.html':'');
  if(path!==root && !path.startsWith(root+sep)){res.writeHead(403).end();return}
  try{
    const bytes=await readFile(path);
    res.writeHead(200,{'content-type':types[extname(path)]||'application/octet-stream','content-length':bytes.length});
    res.end(req.method==='HEAD'?undefined:bytes);
  }catch{res.writeHead(404).end()}
}).listen(Number(process.env.PORT||4174),'127.0.0.1',()=>console.log(`Gallery preview: http://127.0.0.1:${process.env.PORT||4174}${base}`));
