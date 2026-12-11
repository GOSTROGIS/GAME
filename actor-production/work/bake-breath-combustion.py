from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image
w=Path(__file__).resolve().parent
out=w/'polished-renders/hollow_smelter';out.mkdir(exist_ok=True,parents=True)
rng=np.random.default_rng(81)
H,W=512,128
y,x=np.mgrid[:H,:W];v=y/(H-1);u=(x/(W-1)-.5)*2
n=gaussian_filter(rng.normal(size=(H,W)),(11,3));n/=n.std()
s=gaussian_filter(rng.normal(size=(H,W)),(3,1.7));s/=s.std()
curl=u+.20*np.sin(v*19+1.3*np.sin(v*10))+.08*n
envelope=np.maximum(0,1-abs(u)**1.6)*np.sin(v*np.pi)**.55
wisps=.57*np.exp(-(curl/.61)**2)+.32*np.exp(-((curl-.30-.09*n)/.11)**2)+.29*np.exp(-((curl+.27+.08*s)/.095)**2)
a=np.clip(wisps*envelope*np.clip(.68+.18*n+.09*s,.12,1.3),0,1)
color=np.stack([35+102*a,91+115*a,146+102*a,205*a],axis=-1).astype('uint8')
Image.fromarray(color,'RGBA').save(out/'blue-combustion.png')
