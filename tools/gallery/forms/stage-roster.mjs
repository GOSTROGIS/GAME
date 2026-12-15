// Stage a register expansion after export.mjs. Do not replace WEB's adapted fight client.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {readFileSync, mkdirSync, copyFileSync, existsSync} from 'node:fs';
import {dirname, resolve} from 'node:path';

const root = resolve(import.meta.dirname, '../../..');
const web = resolve(process.argv[2] ?? '../HOLLOW-MARCH-WEB');
const git = (...args) => execFileSync('git',args,{cwd:web,encoding:'utf8',maxBuffer:16*1024*1024}).trim();
assert.match(git('remote','get-url','origin'),/github\.com[:/]GOSTROGIS\/HOLLOW-MARCH-WEB(?:\.git)?$/i);
assert.equal(git('branch','--show-current'),'main');
assert.equal(git('status','--porcelain'),'','Start with a clean WEB checkout');
assert.equal(git('rev-parse','HEAD'),git('ls-remote','origin','refs/heads/main').split(/\s/)[0]);
const previous=JSON.parse(git('show','HEAD:models/catalog.json')).actors;
const next=JSON.parse(readFileSync(resolve(root,'site/model-catalog/catalog.json'))).actors;
for(const [key,actor] of Object.entries(previous)) assert.equal(next[key]?.sha256,actor.sha256,key);
const added=Object.keys(next).filter(key=>!previous[key]);
assert(added.length && added.every(key=>/^register\/[a-z0-9_]+$/.test(key)));
const files=new Map();
for(const name of ['legacy-opponents.mjs','march-clips.json','road-sockets.json']){
  files.set('fight/'+name,'site/fight/'+name);
}
for(const name of ['index.html','viewer.js','forms.css','forms.js']){
  files.set('models/'+name,'dist/forms/models/'+name);
}
for(const dir of ['models','model-catalog']){
  for(const name of ['catalog.json','action-reviews.json']) files.set(dir+'/'+name,'site/model-catalog/'+name);
  for(const key of added){
    const name=key.replace('/','-')+'.webp';
    for(const kind of ['thumbs','views']) files.set(dir+'/'+kind+'/'+name,'site/model-catalog/'+kind+'/'+name);
    files.set('models/portraits/'+name,'dist/forms/models/portraits/'+name);
  }
}
for(const src of files.values()) assert(existsSync(resolve(root,src)),src);
for(const [dest,src] of files){
  const target=resolve(web,dest);
  mkdirSync(dirname(target),{recursive:true});
  copyFileSync(resolve(root,src),target);
}
git('add','--',...files.keys());
execFileSync(process.execPath,[resolve(import.meta.dirname,'check.mjs'),web],{stdio:'inherit'});
console.log('Staged',added.length,'new fighters. Review the staged WEB diff before publishing.');
