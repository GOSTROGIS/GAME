// Verify the staged tree, including files omitted by a sparse checkout.
import {execFileSync} from 'node:child_process';
import {readFileSync,existsSync} from 'node:fs';
import {resolve} from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const root = resolve(import.meta.dirname,'../../..');
const cwd = resolve(process.argv[2]);
const git = (...args) => execFileSync('git',args,{cwd,encoding:'utf8',maxBuffer:16*1024*1024});
const tree = new Map(git('ls-files','-s').trim().split('\n').map(line => {
  const [meta,file] = line.split('\t');
  return [file,meta.split(' ')[1]];
}));
function verify(path,source) {
  const data = readFileSync(resolve(root,source));
  const hash = createHash('sha1').update('blob '+data.length+'\0').update(data).digest('hex');
  assert.equal(tree.get(path),hash,path);
}
for(const file of ['index.html','forms.js','forms.css','viewer.js']) verify('models/'+file,'dist/forms/models/'+file);
verify('models/catalog.json','site/model-catalog/catalog.json');
const {actors} = JSON.parse(git('show',':models/catalog.json'));
const html = git('show',':models/index.html');
const cards = html.split('<article ').slice(1);
assert.equal(cards.length,Object.keys(actors).length);
const keys = new Set();
for(const card of cards){
  const key = card.match(/data-key="([^"]+)"/)[1];
  assert(!keys.has(key) && actors[key],key);
  keys.add(key);
  const file = key.replace('/','-')+'.webp';
  for(const dir of ['thumbs','views']){
    const path = dir+'/'+file;
    assert(card.includes('"'+path+'"'),path);
    verify('models/'+path,'site/model-catalog/'+path);
  }
  const art = card.match(/<img [^>]*src="([^"]+)"/)[1];
  if(art.startsWith('../march-roster/')){
    verify(art.slice(3),'site/'+art.slice(3));
  }else{
    assert.equal(art,'portraits/'+file);
    const original = 'site/model-catalog/'+art;
    verify('models/'+art,existsSync(resolve(root,original)) ? original : 'dist/forms/models/'+art);
  }
  assert(card.includes('data-sha256="'+actors[key].sha256+'"'));
}
console.log('Verified artwork, model hashes, thumbnails and view sheets for',keys.size,'forms');
