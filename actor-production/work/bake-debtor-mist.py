"""Soft mottled layer behind the individual silhouettes in the Fog Loaner's cage."""
from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np
w=Path(__file__).resolve().parent
rng=np.random.default_rng(3217);n=192
f=np.zeros((n,n))
for step,wt in [(5,.34),(12,.28),(29,.21),(71,.11),(192,.06)]:
    tiny=Image.fromarray(rng.integers(0,256,(step,step),dtype=np.uint8))
    f+=wt*np.asarray(tiny.resize((n,n),Image.Resampling.BICUBIC))/255
y,x=np.mgrid[-1:1:complex(n),-1:1:complex(n)];v=np.clip((1-x*x-y*y)*2.7,0,1)
f=np.clip((f-.38)*2.7,0,1)
rgb=np.stack([44+86*f,60+108*f,58+96*f,255*v*(.3+.65*f)],axis=-1).astype('uint8')
dest=w/'polished-renders/fog_loaner/fog-bank.png';Image.fromarray(rgb).save(dest)
