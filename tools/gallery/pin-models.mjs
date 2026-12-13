// Run after promotion. A studio can replace an existing path on actor-production
// while its new views and combat review are still waiting for publication.
import {execFileSync} from 'node:child_process';
import {readFile,writeFile} from 'node:fs/promises';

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
