// Copies three.js and the addons the game imports, with everything those
// addons import in turn, into site/fight/vendor/three, so no page loads
// three.js from a CDN.
//   node tools/gallery/vendor-three.mjs [path to node_modules/three]
import {readFileSync,mkdirSync,copyFileSync,existsSync} from 'node:fs';
import {dirname,join,resolve,relative} from 'node:path';
import {execFileSync} from 'node:child_process';

const repo=resolve(new URL('../..',import.meta.url).pathname);
const three=resolve(process.argv[2]??process.env.THREE_DIR??'node_modules/three');
const version=JSON.parse(readFileSync(join(three,'package.json'))).version;
if(version!=='0.160.0')throw Error('The game is built against three 0.160.0, found '+version);
const out=join(repo,'site/fight/vendor/three');

// Every addon the site imports, read from the source so a new import is picked up.
const used=execFileSync('git',['grep','-h','-o','three/addons/[A-Za-z0-9_/.-]*\\.js','--','site/fight'],{cwd:repo,encoding:'utf8'})
  .split('\n').filter(Boolean).map(s=>s.replace('three/addons/','examples/jsm/'));
const todo=['build/three.module.js',...new Set(used)],done=new Set();
while(todo.length){
  const file=todo.pop();
  if(done.has(file))continue;
  done.add(file);
  const src=join(three,file);
  if(!existsSync(src))throw Error('Missing in three '+version+': '+file);
  mkdirSync(dirname(join(out,file)),{recursive:true});
  copyFileSync(src,join(out,file));
  for(const [,spec] of readFileSync(src,'utf8').matchAll(/(?:from|import)\s*['"](\.{1,2}\/[^'"]+)['"]/g))
    todo.push(relative(three,resolve(dirname(src),spec)));
}
copyFileSync(join(three,'LICENSE'),join(out,'LICENSE'));
console.log('Vendored three',version,'with',done.size,'files.');
