from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt,gaussian_filter
w=Path(__file__).resolve().parent;im=np.array(Image.open(next((w/'GAME/assets/characters/npcs/charnel-households').glob('ilyen-doorborn-outer*.png'))).convert('RGB'))/255.
v=im@np.array([.21,.72,.07]);Y,X=np.indices(v.shape);x=X*320/v.shape[1];y=Y*480/v.shape[0]
mask=(v>.028)&(y>69)&(y<447)&(x>69)&(x<229)&~((x>151)&(x<169)&(y>106)&(y<130));coords=distance_transform_edt(~mask,return_distances=False,return_indices=True);filled=v[tuple(coords)];rng=np.random.default_rng(819)
# Retain the coat's actual wear pattern and creased cloth without baked specular reflections.
minor=filled-gaussian_filter(filled,1.5);weave=.005*np.sin(.85*X+1.15*Y)+.0029*np.sin(1.2*X-.68*Y);val=.044+.62*np.clip(gaussian_filter(filled,.65),.005,.40)**.83+.29*np.clip(minor,-.09,.09)+weave+rng.normal(0,.003,x.shape)
rgb=np.stack((val*.98,val*.99,val*1.055),axis=2);Image.fromarray(np.uint8(np.clip(rgb,0,1)*255)).save(w/'ilyen-wool-albedo.png')
