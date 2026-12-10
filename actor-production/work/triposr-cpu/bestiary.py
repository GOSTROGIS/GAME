"""Resume concept-based draft meshes, loading the CPU model once per batch."""
import json
import argparse
from pathlib import Path
import numpy as np
import torch
from PIL import Image
from tsr.system import TSR
from tsr.models.tokenizers import image as tokenizer
from tsr.utils import resize_foreground

here = Path(__file__).resolve().parent
work = here.parent
repo = work / 'GAME'
tokenizer.hf_hub_download = lambda **kwargs: str(here / 'dino.json')
torch.set_num_threads(4)
model = TSR.from_pretrained(str(work), 'triposr-config.yaml', 'triposr.ckpt').eval()
model.renderer.set_chunk_size(32768)
rows = json.loads((repo/'assets/3d/actors/roster.json').read_text())
parser=argparse.ArgumentParser()
parser.add_argument('--group',choices=['bestiary','cast','origins','all'],default='bestiary')
parser.add_argument('--draft-masks',action='store_true')
args=parser.parse_args()
for row in rows:
    if args.group!='all' and row['key'].split('/')[0]!=args.group:
        continue
    output = work/'actor-drafts'/row['key']
    if row['key']=='origins/bell_warden' and (work/'bell-warden-rig-draft.glb').exists():
        continue
    source_path=repo/row['cutout'] if row['cutout'] else output/'mask-draft.png'
    if not source_path.exists() or (not row['cutout'] and not args.draft_masks):
        continue
    output.mkdir(parents=True, exist_ok=True)
    target = output/'mesh.glb'
    if target.exists():
        continue
    with Image.open(source_path) as image:
        fg = np.asarray(resize_foreground(image.convert('RGBA'), .88))/255
    alpha = fg[:,:,3:]
    rgb = Image.fromarray(np.uint8(255*(fg[:,:,:3]*alpha+.5*(1-alpha))))
    with torch.inference_mode():
        code = model([rgb], 'cpu')
        mesh = model.extract_mesh(code, True, resolution=192)[0]
    mesh.fix_normals()
    mesh.apply_transform([[0,1,0,0],[0,0,1,0],[1,0,0,0],[0,0,0,1]])
    temporary = output/'partial.glb'
    mesh.export(temporary)
    temporary.replace(target)
    print(row['key'], len(mesh.faces), 'triangles', flush=True)
