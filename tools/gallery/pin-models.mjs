// Run after promotion. A studio can replace an existing path on actor-production
// while its new views and combat review are still waiting for publication.
import {execFileSync} from 'node:child_process';
import {readFile,writeFile,mkdtemp,rm,symlink,mkdir,access} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join,resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';

const repo=process.argv[2];
if(!repo)throw Error('Pass the actor-production checkout.');
const file=new URL('../../site/model-catalog/catalog.json',import.meta.url);
const catalog=JSON.parse(await readFile(file,'utf8'));
const manifests=new Map();
function matches(revision,actor){
  if(!/^[a-f0-9]{40}$/.test(revision))throw Error('Invalid archive revision');
  if(!manifests.has(revision)){
    const data=execFileSync('git',['-C',repo,'show',revision+':actor-production/manifest.json'],{maxBuffer:32*1024*1024});
    manifests.set(revision,JSON.parse(data).files);
  }
  const row=manifests.get(revision)[actor.model];
  return row?.sha256===actor.sha256 && row.bytes===actor.bytes;
}
for(const [key,actor] of Object.entries(catalog.actors)){
  if(matches(catalog.revision,actor)){
    delete actor.archiveRevision;
    continue;
  }
  const approved=actor.studio?.commit;
  if(!approved || !matches(approved,actor))throw Error('No matching archive for '+key);
  actor.archiveRevision=approved;
  console.log('Keeping reviewed export for '+key+' at '+approved);
}
await writeFile(file,JSON.stringify(catalog,null,2)+'\n');

// In a busy studio the production worktree can already contain a later
// candidate. Never check out an earlier revision over an artist's changes.
if(process.argv.includes('--index')){
  const cache=execFileSync('git',['-C',repo,'rev-parse','--path-format=absolute','--git-common-dir'],{encoding:'utf8'}).trim();
  const scratch=await mkdtemp(join(tmpdir(),'march-reviewed-'));
  try{
    for(const actor of Object.values(catalog.actors)){
      const sha=actor.sha256;
      if(!/^[0-9a-f]{64}$/.test(sha)||!/^work\/[a-z0-9_.\/-]+$/.test(actor.model)||actor.model.includes('..'))
        throw Error('Invalid model path or hash');
      const link=join(scratch,actor.model);
      const object=join(cache,'lfs','objects',sha.slice(0,2),sha.slice(2,4),sha);
      let source=resolve(repo,'actor-production',actor.model);
      try{await access(object);source=object;}
      catch(err){if(err.code!=='ENOENT')throw err;}
      await mkdir(dirname(link),{recursive:true});
      await symlink(source,link);
    }
    for(const tool of ['index-yard.mjs','fit-road-gear.mjs']){
      execFileSync(process.execPath,[fileURLToPath(new URL(tool,import.meta.url)),scratch,
        ...(tool==='index-yard.mjs' ? [resolve(repo,'actor-production'),...process.argv.slice(3)] : [])],{stdio:'inherit'});
    }
  }finally{
    await rm(scratch,{recursive:true,force:true});
  }
}
