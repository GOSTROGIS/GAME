// Local, opt-in cache for the actor-production checkout. A normal run reads
// every GLB. Never send these receipts to the gallery or commit them.
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile, rename, writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import catalog from '../../site/model-catalog/catalog.json' with {type:'json'};

const digest = x => createHash('sha256').update(x).digest('hex');
const full = {has:()=>false, commit:async()=>{}};
export async function receipts(tool, production, inputs) {
  const reuse=process.argv.includes('--changed-only');
  if (!reuse && !process.argv.includes('--record-verified')) return full;
  if (reuse && process.argv.includes('--record-verified')) throw Error('Choose one receipt mode');
  const git=(...args)=>execFileSync('git',['-C',resolve(production,'..'),...args],
    {encoding:'utf8',maxBuffer:32*1024*1024}).trim();
  if (resolve(production)!==resolve(git('rev-parse','--show-toplevel'),'actor-production') ||
      git('branch','--show-current')!=='actor-production' ||
      git('rev-parse','HEAD')!==catalog.revision || git('status','--porcelain','--','actor-production'))
    throw Error('Receipt mode requires a clean actor-production checkout at the catalog revision');
  const manifest=JSON.parse(git('show','HEAD:actor-production/manifest.json')).files;
  // Match the exact canonical LFS pointer blob without fetching missing blobs
  // from a partial clone. ls-tree alone returns Git object IDs, not LFS hashes.
  const format=git('rev-parse','--show-object-format');
  const tree=new Map();
  for(const line of git('ls-tree','-r','HEAD','--','actor-production/work').split('\n')) {
    const match=/^100644 blob ([a-f0-9]+)\tactor-production\/(work\/.*\.glb)$/.exec(line);
    if(match) tree.set(match[2],match[1]);
  }
  const file=resolve(git('rev-parse','--absolute-git-dir'),'yard-'+tool+'.json');
  const dependencies=[tool+'.mjs','production-receipts.mjs','../../pnpm-lock.yaml',...inputs];
  const fingerprint=[process.version,...await Promise.all(dependencies.map(async f =>
    digest(await readFile(new URL(f,import.meta.url)))))];
  let prior={};
  if (reuse) prior=JSON.parse(await readFile(file,'utf8'));
  const next=Object.create(null);
  let skipped=0;
  return {
    has(key, data, verified=false) {
      // Keep bundled models and pins to older studio revisions on the full path.
      const actor=catalog.actors[key];
      if (!actor || actor.archiveRevision) return false;
      const row=manifest[actor.model];
      if (row?.sha256!==actor.sha256 || row.bytes!==actor.bytes)
        throw Error('Receipt does not match the production manifest for '+key);
      const pointer='version https://git-lfs.github.com/spec/v1\noid sha256:'+actor.sha256+'\nsize '+actor.bytes+'\n';
      const blob=createHash(format).update('blob '+Buffer.byteLength(pointer)+'\0'+pointer).digest('hex');
      if(tree.get(actor.model)!==blob) throw Error('Wrong LFS pointer in HEAD for '+key);
      const signature=digest(JSON.stringify([fingerprint,key,actor.model,actor.sha256,actor.bytes,data]));
      next[key]=signature;
      if (verified || prior[key]!==signature) return false;
      skipped++;
      return true;
    },
    async commit() {
      const temp=file+'.'+process.pid;
      await writeFile(temp,JSON.stringify(next)+'\n',{flag:'wx',mode:0o600});
      await rename(temp,file);
      console.log(tool+': '+skipped+' prior production checks reused, '+
        (Object.keys(next).length-skipped)+' recorded');
    }
  };
}
