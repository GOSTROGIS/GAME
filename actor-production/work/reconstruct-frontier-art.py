"""Reconstruct stable incoming concept illustrations and bake each surface once."""
import hashlib, json, os, re, runpy, sys, time
from pathlib import Path
import numpy as np
from PIL import Image
import onnxruntime as ort
import torch
w=Path(__file__).resolve().parent
tsr=w/'triposr-cpu';sys.path.insert(0,str(tsr))
from tsr.system import TSR
from tsr.utils import resize_foreground
from tsr.models.tokenizers import image as tokenizer
tokenizer.hf_hub_download=lambda **kwargs:str(tsr/'dino.json')
torch.set_num_threads(3)
network=TSR.from_pretrained(str(w),'triposr-config.yaml','triposr.ckpt').eval();network.renderer.set_chunk_size(32768)
opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
session=ort.InferenceSession(str(w/'u2net.onnx'),opts,providers=['CPUExecutionProvider'])
bake=runpy.run_path(str(w/'bake-actor-concept.py'))['bake']
def reconstruct(source,d):
    sha=hashlib.sha256(source.read_bytes()).hexdigest();d.mkdir(exist_ok=True,parents=True);receipt=d/'reconstruction.json'
    if receipt.is_file() and (d/'textured.glb').is_file() and json.loads(receipt.read_text())['illustration']==sha:return
    with Image.open(source) as im:
        art=im.convert('RGB');small=np.asarray(art.resize((320,320),Image.Resampling.LANCZOS),np.float32)/255
    inp=((small-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)).transpose(2,0,1)[None]
    pred=session.run(None,{session.get_inputs()[0].name:inp})[0].squeeze()
    alpha=Image.fromarray(np.uint8(255*(pred-pred.min())/max(1e-6,np.ptp(pred)))).resize(art.size,Image.Resampling.BILINEAR)
    art.putalpha(alpha);art.thumbnail((1536,1536),Image.Resampling.LANCZOS)
    assert .045<float((np.asarray(art)[:,:,3]>127).mean())<.93,source
    art.save(d/'mask-draft.png')
    fg=np.asarray(resize_foreground(art,.88))/255;a=fg[:,:,3:]
    composite=Image.fromarray(np.uint8(255*(fg[:,:,:3]*a+.5*(1-a))))
    with torch.inference_mode():
        code=network([composite],'cpu');mesh=network.extract_mesh(code,True,resolution=192)[0]
    mesh.fix_normals();mesh.apply_transform([[0,1,0,0],[0,0,1,0],[1,0,0,0],[0,0,0,1]])
    mesh.export(d/'mesh.glb');bake(d/'mesh.glb',d/'mask-draft.png',d/'texture-in-progress.glb');(d/'texture-in-progress.glb').replace(d/'textured.glb')
    receipt.write_text(json.dumps(dict(illustration=sha,triangles=len(mesh.faces),texture=1536,sha256=hashlib.sha256((d/'textured.glb').read_bytes()).hexdigest()),indent=2))
    print(source.stem,len(mesh.faces),'triangles and baked original surface',flush=True)
def key(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
defs=json.loads((w/'field-guide/families.json').read_text(encoding='utf-8-sig'))
pending={key(row[i]):w/'expansion-art'/key(row[0])/(key(row[i])+'.png') for row in defs[1:] for i in (5,9)}
idle=time.monotonic()
while pending:
    progress=False
    for slug,src in list(pending.items()):
        if src.exists() and time.time()-src.stat().st_mtime>2:
            reconstruct(src,w/'actor-drafts/bestiary'/slug);del pending[slug];progress=True
    if progress:idle=time.monotonic()
    if not progress:
        if time.monotonic()-idle>1800:raise RuntimeError(f'Waiting for illustrations: {list(pending)}')
        time.sleep(8)
