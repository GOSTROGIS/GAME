// Web copies of rigs: the same model, smaller on the wire.
//   node tools/gallery/web-rigs.mjs OUT_DIR SOURCE.glb [SOURCE.glb ...]
// A source inside an assets/ folder is a page's own rig (bell-warden.glb):
// the manifest also lists it by name under "local", because the page loads
// it by name and does not know its hash. Rebuild the manifest whenever those
// files are published, so a name never points at a copy of an older rig.
// GLTF_TOOLS points at a folder with @gltf-transform/core, /extensions and
// meshoptimizer installed (they are not dependencies of this repository).
//
// Nothing here writes to a source rig. Each copy is named after the SHA-256
// of the source it came from, and OUT_DIR/manifest.json maps every source
// hash to its copy, so when Codex regenerates a rig its old copy simply stops
// matching and the page falls back to the source until this is run again.
//
// The copy is lossless. Vertex, skin and animation data go through the
// meshopt byte codec with no quantization and no filters, so they decode to
// the same bits. The index codec may reorder triangles and rotate their
// corners with winding kept. Images are carried over byte for byte. Node
// transforms are restored from the source JSON, because the writer rounds
// near-identity values (a scale of 1.0000001 becomes 1). glb-compare.mjs
// checks all of this on every copy before it is written, and a copy that
// differs, or is not at least 10% smaller, is not written.
import {createHash} from 'node:crypto';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {basename,join,resolve} from 'node:path';
import {createRequire} from 'node:module';
import {compareDocs} from './glb-compare.mjs';

const [out,...sources]=process.argv.slice(2);
if(!out||!sources.length)throw Error('Usage: web-rigs.mjs OUT_DIR SOURCE.glb ...');
const need=createRequire(resolve(process.env.GLTF_TOOLS??'.','package.json'));
const {NodeIO}=await import(need.resolve('@gltf-transform/core'));
const {ALL_EXTENSIONS,EXTMeshoptCompression}=await import(need.resolve('@gltf-transform/extensions'));
const {MeshoptEncoder,MeshoptDecoder}=await import(need.resolve('meshoptimizer'));
await MeshoptEncoder.ready;await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');

function chunks(glb){
  const view=Buffer.from(glb.buffer,glb.byteOffset,glb.byteLength);
  if(view.toString('ascii',0,4)!=='glTF')throw Error('Not a GLB');
  const jsonLength=view.readUInt32LE(12);
  return {json:JSON.parse(view.toString('utf8',20,20+jsonLength)),bin:view.subarray(20+jsonLength)};
}
function pack(json,bin){
  let text=Buffer.from(JSON.stringify(json));
  if(text.length%4)text=Buffer.concat([text,Buffer.alloc(4-text.length%4,0x20)]);
  const head=Buffer.alloc(20);
  head.write('glTF',0,'ascii');head.writeUInt32LE(2,4);head.writeUInt32LE(20+text.length+bin.length,8);
  head.writeUInt32LE(text.length,12);head.write('JSON',16,'ascii');
  return Buffer.concat([head,text,bin]);
}
// Put every node's own transform back exactly as the source wrote it.
function restoreTransforms(source,copy){
  const a=chunks(source).json,{json,bin}=chunks(copy);
  if((a.nodes?.length??0)!==(json.nodes?.length??0))throw Error('Node count changed');
  json.nodes?.forEach((node,i)=>{
    for(const key of ['translation','rotation','scale','matrix']){
      if(a.nodes[i][key])node[key]=a.nodes[i][key];else delete node[key];
    }
  });
  return pack(json,bin);
}

await mkdir(out,{recursive:true});
const manifestPath=join(out,'manifest.json');
const manifest=JSON.parse(await readFile(manifestPath,'utf8').catch(()=>'{"rigs":{}}'));
for(const file of sources){
  const raw=new Uint8Array(await readFile(file)),key=sha(raw);
  const local=/[\\/]assets[\\/][^\\/]+\.glb$/.test(resolve(file))?basename(file,'.glb'):null;
  manifest.local??={};
  if(local)delete manifest.local[local];
  if(manifest.rigs[key]){if(local)manifest.local[local]=key;console.log('kept',basename(file));continue;}
  const doc=await io.readBinary(raw);
  doc.createExtension(EXTMeshoptCompression).setRequired(true)
    .setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE});
  const copy=restoreTransforms(raw,await io.writeBinary(doc));
  const diffs=compareDocs(await io.readBinary(raw),await io.readBinary(new Uint8Array(copy)));
  if(diffs.length){console.error('NOT WRITTEN',basename(file),diffs.slice(0,5).join(' | '));process.exitCode=1;continue;}
  if(copy.length>raw.length*.9){console.log('skipped',basename(file),'(less than 10% smaller)');continue;}
  const name=key+'.glb';
  await writeFile(join(out,name),copy);
  manifest.rigs[key]={file:name,bytes:copy.length,sha256:sha(copy),sourceBytes:raw.length,source:basename(file)};
  if(local)manifest.local[local]=key;
  console.log('wrote',basename(file),(raw.length/1e6).toFixed(2),'->',(copy.length/1e6).toFixed(2),'MB');
}
manifest.note='Lossless meshopt copies of rigs, keyed by the SHA-256 of the source rig. "local" maps a page rig name to its source hash. Built by tools/gallery/web-rigs.mjs.';
await writeFile(manifestPath,JSON.stringify(manifest,null,1)+'\n');
