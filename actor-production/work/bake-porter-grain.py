from pathlib import Path
import json, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
w=Path(__file__).resolve().parent;s='wheel_porter';out=w/'polished-renders'/s
r=next(x for x in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if x['key']=='bestiary/'+s)
rgb=np.asarray(Image.open(w/'GAME'/r['concept']).convert('RGB').resize((640,960))).astype(float)
y,x=np.mgrid[:80,:768];t=(x+.5)*2*np.pi/768;rad=.86+.13*y/80
X=178+rad*(77*np.cos(t)-39*np.sin(t));Y=325+rad*(77*np.cos(t)+39*np.sin(t))
sample=lambda a,z:np.stack([map_coordinates(rgb[:,:,i],[z*2,a*2],order=1,mode='nearest') for i in range(3)],axis=2)
color=sample(X,Y)
rng=np.random.default_rng(31);grain=gaussian_filter(rng.normal(size=(80,768)),(.9,6),mode='wrap');grain/=grain.std()
bad=np.clip((29-np.max(color,axis=2))/20,0,1)
col=color*(1-bad[:,:,None])+bad[:,:,None]*(np.array([54,44,31])+grain[:,:,None]*6)
Image.fromarray(np.clip(col*.73+np.array([7,5,3]),0,255).astype('uint8')).save(out/'wheel-grain.jpg',quality=94)
