import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {dirname,resolve} from 'node:path';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const root=resolve(import.meta.dirname,'../..');
const req=createRequire(resolve(root,'apps/client/package.json'));
const {GLTFLoader}=await import(pathToFileURL(req.resolve('three/addons/loaders/GLTFLoader.js')));
async function geometry(file,sha256){
 const bytes=await readFile(file);
 const hash=createHash('sha256').update(bytes).digest('hex');
 if(sha256&&sha256!==hash)throw Error('Stale '+file);
 const n=bytes.readUInt32LE(12),doc=JSON.parse(bytes.toString('utf8',20,20+n));
 // No texture decoders needed for socket placement or deformation tests.
 doc.materials=[];doc.textures=[];doc.images=[];
 for(const m of doc.meshes)for(const p of m.primitives)delete p.material;
 const json=Buffer.from(JSON.stringify(doc)),pad=Buffer.alloc((-json.length)&3,32);
 const raw=Buffer.concat([bytes.subarray(0,20),json,pad,bytes.subarray(20+n)]);
 raw.writeUInt32LE(raw.length,8);raw.writeUInt32LE(json.length+pad.length,12);
 const gltf=await new GLTFLoader().parseAsync(new Uint8Array(raw).buffer,'');
 gltf.scene.updateMatrixWorld(true);
 return {...gltf,hash};
}
export async function accessories(){
 const bytes=await readFile(new URL('../../site/fight/assets/road-gear.glb',import.meta.url));
 return new GLTFLoader().parseAsync(new Uint8Array(bytes).buffer,'');
}
export async function readActor(id,spec,production){
 const file=spec.key?resolve(production,spec.url.split('/actor-production/')[1]):resolve(root,'site/fight/assets',id+'.glb');
 return geometry(file,spec.sha256);
}
export const three=pathToFileURL(resolve(dirname(req.resolve('three')),'three.module.js'));
export const T=await import(three);
