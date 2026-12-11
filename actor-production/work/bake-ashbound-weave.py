from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
w=Path(__file__).resolve().parent;r=np.random.default_rng(871);n=512;v=r.normal(0,1,(n,n));y,x=np.mgrid[:n,:n]
tone=36+gaussian_filter(v,17)*205+gaussian_filter(v,3)*21+v*3 + 3*np.sin(x*np.pi/2+.65*np.sin(y/17))+2*np.cos(y*np.pi/2+.2*np.sin(x/11));img=np.stack([tone*1.09,tone*.95,tone*.84],axis=2).clip(0,255).astype('uint8');Image.fromarray(img).save(w/'ashbound-weave.png')
