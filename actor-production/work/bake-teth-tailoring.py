"""Rear cloth color and surface weave sampled from the inside of Teth's illustrated coat."""
from pathlib import Path
from PIL import Image
import numpy as np
w=Path(__file__).resolve().parent
src=Image.open(w/'GAME/assets/characters/npcs/exact-word/teth-varo-v1.png').convert('RGB')
unit=src.width/320
swatch=src.crop(tuple(round(v*unit) for v in (119,276,129,305))).resize((96,128))
p=np.asarray(swatch,dtype=float);tile=np.concatenate([p,p[:,::-1]],axis=1)
tile=np.concatenate([tile,tile[::-1]],axis=0)
y,x=np.indices(tile.shape[:2]);twill=np.sin((2*x+y)*1.12)*2+np.sin(y*2.1)*.9
tile=np.clip(tile*.91+twill[:,:,None],2,255).astype('uint8')
Image.fromarray(tile).save(w/'polished-renders/teth_varo/coat-weave.jpg',quality=95)
