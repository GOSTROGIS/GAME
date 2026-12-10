"""Generate reviewable draft masks for roster entries with only a concept plate."""
import json
from pathlib import Path
import numpy as np
import onnxruntime as ort
from PIL import Image

work = Path(__file__).resolve().parent
repo = work/'GAME'
opts = ort.SessionOptions()
opts.intra_op_num_threads = 2
opts.inter_op_num_threads = 1
session = ort.InferenceSession(str(work/'u2net.onnx'),opts,providers=['CPUExecutionProvider'])
input_name=session.get_inputs()[0].name
output_name=session.get_outputs()[0].name
for row in json.loads((repo/'assets/3d/actors/roster.json').read_text()):
    if row['cutout']:
        continue
    folder=work/'actor-drafts'/row['key']
    plate=repo/row['concept'] if row['concept'] else folder/'concept-candidate.png'
    if not plate.is_file():
        continue
    folder.mkdir(parents=True,exist_ok=True)
    output=folder/'mask-draft.png'
    if output.exists():
        continue
    with Image.open(plate) as source:
        original_alpha=source.convert('RGBA').getchannel('A')
        image=source.convert('RGB')
    small=np.asarray(image.resize((320,320),Image.Resampling.LANCZOS),dtype=np.float32)
    small/=max(small.max(),1.0)
    small=(small-np.array([.485,.456,.406],dtype=np.float32))/np.array([.229,.224,.225],dtype=np.float32)
    mask=session.run([output_name],{input_name:small.transpose(2,0,1)[None]})[0].squeeze()
    mask=(mask-mask.min())/max(np.ptp(mask),1e-6)
    alpha=Image.fromarray(np.uint8(255*mask)).resize(image.size,Image.Resampling.BILINEAR)
    alpha=Image.fromarray(np.minimum(np.asarray(alpha),np.asarray(original_alpha)))
    image.thumbnail((1400,1400),Image.Resampling.LANCZOS)
    image.putalpha(alpha.resize(image.size,Image.Resampling.LANCZOS))
    tmp=output.with_suffix('.tmp')
    image.save(tmp,'PNG')
    tmp.replace(output)
    print(row['key'],flush=True)
