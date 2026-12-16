// Compressed copies of the catalog rigs, for the dungeon page.
//   node tools/gallery/catalog-rigs.mjs [LIMIT]
// Reads every catalog fighter from site/fight/encounter.mjs, skips the ones
// whose source hash already has a copy in web-rigs/manifest.json, downloads
// the rest from the pinned LFS revision the page uses, checks each download
// against the fighter's sha256, and runs web-rigs.mjs on it. Copies land in
// web-rigs/ at the repository root, which is stored in LFS. Sources are
// deleted after use, so the run needs little disk.
//
// LIMIT caps how many new copies one run makes, so a large backlog can be
// pushed in batches. A download refused for any reason other than a missing
// file stops the run, because that usually means the LFS quota is spent and
// more requests would only add to it.
//
// Run it again whenever Codex adds or regenerates fighters: a regenerated rig
// has a new hash, so it gets a new copy and its old one is no longer used.
// After pushing, publish the manifest with publish-rig-manifest.mjs.
import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile,writeFile,mkdir,rm,rename} from 'node:fs/promises';
import {join,resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {fighters} from '../../site/fight/encounter.mjs';

const root=resolve(dirname(fileURLToPath(import.meta.url)),'../..');
const out=join(root,'web-rigs'),work=join(root,'.web-rigs-work');
const limit=Number(process.argv[2]??Infinity);
const manifestPath=join(out,'manifest.json');
await mkdir(out,{recursive:true});
const manifest=JSON.parse(await readFile(manifestPath,'utf8').catch(()=>'{"rigs":{}}'));
manifest.rigs??={};
// A copy that came out less than 10% smaller is not kept, but is remembered
// here so it is not downloaded again on the next run.
manifest.skipped??={};
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const save=()=>writeFile(manifestPath,JSON.stringify(manifest,null,1)+'\n');

const todo=[...new Map(Object.values(fighters).filter(f=>f.key&&f.url&&f.sha256)
  .map(f=>[f.sha256,f])).values()]
  .filter(f=>!manifest.rigs[f.sha256]&&!manifest.skipped[f.sha256]);
console.log(todo.length,'catalog rigs without a copy');

function run(args){
  return new Promise((ok,fail)=>{
    const child=spawn(process.execPath,args,{stdio:['ignore','pipe','inherit']});
    let text='';child.stdout.on('data',d=>text+=d);
    child.on('close',code=>code?fail(Error('web-rigs exited '+code)):ok(text));
  });
}
async function copy(f){
  const response=await fetch(f.url);
  if(response.status===404){console.warn('missing',f.key);return 'missing';}
  if(!response.ok)throw Error('Download refused ('+response.status+') for '+f.key+': '+(await response.text()).slice(0,200));
  const raw=new Uint8Array(await response.arrayBuffer());
  if(sha(raw)!==f.sha256){console.warn('hash mismatch, skipped',f.key);return 'mismatch';}
  const dir=join(work,f.sha256),src=join(dir,'source.glb');
  await mkdir(dir,{recursive:true});await writeFile(src,raw);
  const log=await run([join(root,'tools/gallery/web-rigs.mjs'),dir,src]);
  const entry=JSON.parse(await readFile(join(dir,'manifest.json'),'utf8')).rigs[f.sha256];
  if(entry){
    await rename(join(dir,entry.file),join(out,entry.file));
    manifest.rigs[f.sha256]={...entry,source:f.key};
  }else manifest.skipped[f.sha256]=f.key;
  await rm(dir,{recursive:true,force:true});
  process.stdout.write(log.replace('source.glb',f.key));
  return entry?'wrote':'skipped';
}

// Two at a time: one downloads while the other compresses.
// A rig in hand counts toward LIMIT until it turns out to be skipped.
let next=0,made=0,busy=0,stop=null;
async function worker(){
  while(!stop&&next<todo.length&&made+busy<limit){
    const f=todo[next++];busy++;
    try{if(await copy(f)==='wrote')made++;}
    catch(error){stop=error;}
    busy--;
    await save();
  }
}
await Promise.all([worker(),worker()]);
manifest.note='Lossless meshopt copies of catalog rigs, keyed by the SHA-256 of the source rig. Built by tools/gallery/catalog-rigs.mjs.';
await save();
await rm(work,{recursive:true,force:true});
console.log('made',made,'copies,',Object.keys(manifest.rigs).length,'in all');
if(stop){console.error('Stopped: '+stop.message);process.exitCode=1;}
