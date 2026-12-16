// Point the published rig manifest at the catalog copies in LFS.
//   node tools/gallery/publish-rig-manifest.mjs PAGE_MANIFEST [COMMIT]
// PAGE_MANIFEST is the manifest the dungeon page fetches (fight/rigs/
// manifest.json in the published site). Its own copies, the ones that sit
// next to it, are kept as they are. Every copy in web-rigs/manifest.json is
// added with a url pinned to COMMIT (default HEAD), which must already be on
// GitHub, because the files are served from there and a pinned url never
// changes under the page's hash check.
import {execFileSync} from 'node:child_process';
import {readFile,writeFile} from 'node:fs/promises';
import {join,resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';

const root=resolve(dirname(fileURLToPath(import.meta.url)),'../..');
const [pagePath,ref='HEAD']=process.argv.slice(2);
if(!pagePath)throw Error('Usage: publish-rig-manifest.mjs PAGE_MANIFEST [COMMIT]');
const git=(...args)=>execFileSync('git',['-C',root,...args],{encoding:'utf8'}).trim();
const commit=git('rev-parse',ref);
if(!git('branch','-r','--contains',commit))throw Error(commit+' is not on GitHub yet: push it first');

const catalog=JSON.parse(await readFile(join(root,'web-rigs/manifest.json'),'utf8'));
const page=JSON.parse(await readFile(pagePath,'utf8').catch(()=>'{"rigs":{}}'));
page.rigs??={};
for(const [key,entry] of Object.entries(page.rigs))if(entry.url)delete page.rigs[key];
const base='https://media.githubusercontent.com/media/GOSTROGIS/HOLLOW-MARCH/'+commit+'/web-rigs/';
// Only what the page reads, since every visit fetches this list.
for(const [key,{file,sha256}] of Object.entries(catalog.rigs))page.rigs[key]={file,sha256,url:base+file};
page.note='Lossless meshopt copies of rigs, keyed by the SHA-256 of the source rig. "local" maps a page rig name to its source hash. Catalog copies carry a url into LFS. Built by tools/gallery/web-rigs.mjs and catalog-rigs.mjs, published by publish-rig-manifest.mjs.';
await writeFile(pagePath,JSON.stringify(page)+'\n');
console.log(Object.keys(catalog.rigs).length,'catalog copies pinned to',commit.slice(0,7));
