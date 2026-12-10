import {readFile, readdir, mkdir, stat} from 'node:fs/promises';
import {resolve, join} from 'node:path';
import {execFileSync} from 'node:child_process';
import sharp from 'sharp';

const [blender, script, drafts, output] = process.argv.slice(2,6).map(x => resolve(x));
const group = process.argv[6] ?? 'bestiary';
const model = process.argv[7] ?? 'mesh';
if (!['bestiary','origins','cast'].includes(group) || !['mesh','textured','rig-draft'].includes(model)) throw Error('Unknown roster group or model stage');
const repo = resolve(import.meta.dirname, '../..');
const roster = JSON.parse(await readFile(join(repo, 'assets/3d/actors/roster.json')));
await mkdir(output, {recursive:true});
for (const row of roster.filter(r => r.key.startsWith(group+'/'))) {
  const dir = join(drafts, row.key);
  const files = await readdir(dir).catch(() => []);
  const modelFile = join(dir,model+'.glb');
  if (!files.includes(model+'.glb')) continue;
  const id = row.key.split('/')[1];
  const renderDir = join(dir, model==='mesh'?'views':model+'-views');
  const views = ['front','side','rear','combat'].map(v => join(renderDir,v+'.png'));
  const times = await Promise.all(views.map(v=>stat(v).then(s=>s.mtimeMs).catch(()=>0)));
  if (Math.min(...times) < (await stat(modelFile)).mtimeMs) {
    execFileSync(blender, ['-b','-t','3','--python-exit-code','1','-P',script,'--',modelFile,renderDir], {stdio:'ignore'});
  }
  const inputs = [row.concept ? join(repo,row.concept) : join(dir,'concept-candidate.png'), ...views];
  const tiles = await Promise.all(inputs.map(async (path, i) => ({
    input: await sharp(path).trim().resize(240,256,{fit:'contain',background:'#999999'}).flatten({background:'#999999'}).png().toBuffer(),
    left: i*240, top: 0,
  })));
  await sharp({create:{width:1200,height:256,channels:3,background:'#999999'}}).composite(tiles).png().toFile(join(output,id+'.png'));
  console.log(id);
}
