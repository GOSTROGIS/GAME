"""Alpha-textured spray for the Undertow Harpooner's curved current ribbons."""
from pathlib import Path
import numpy as np
from PIL import Image
w=Path(__file__).resolve().parent;out=w/'polished-renders/undertow_harpooner';out.mkdir(exist_ok=True,parents=True)
y,x=np.mgrid[-1:1:96j,0:1:384j]
edge=np.clip(1-abs(y)**1.2,0,1);n=.5+.5*np.sin(21*y+4*np.sin(x*10)+2*np.sin(y*5+x*12))
v=np.clip(.20+.73*n**3+.09*np.cos(y*43+x*21),0,1)
rgba=np.stack([18+78*v,54+105*v,75+122*v,255*edge**1.1*(.26+.65*v)*np.sin(x*np.pi)**.58],axis=-1)
Image.fromarray(rgba.astype('uint8')).save(out/'undertow-wisps.png')
