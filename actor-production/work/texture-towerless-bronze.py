"""Bake an aged bronze swatch from the Towerless Bell illustration for its limb fittings."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
w=Path(__file__).resolve().parent
row=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/bell_without_tower')
picture=np.asarray(Image.open(w/'GAME'/row['concept']).convert('RGB').resize((921,1380)),float)
rng=np.random.default_rng(17813)
size=512
y,x=np.indices((size,size))
def field(s):
    base=gaussian_filter(rng.normal(size=(size,size)),s,mode='wrap')
    return (base-base.mean())/base.std()
u=151+6*np.sin(x*2*np.pi/size)+3*np.sin(x*14*np.pi/size)+2*field(10)
v=193+26*np.cos(y*2*np.pi/size)+8*np.sin(y*12*np.pi/size)+2*field(6)
swatch=np.stack([map_coordinates(picture[:,:,i],[v*3,u*3],order=1) for i in range(3)],axis=2)
swatch=np.clip(swatch*.82+np.array([23,19,12]),15,168)
wear=field(2)*4+field(19)*5
swatch+=wear[:,:,None]
Image.fromarray(swatch.clip(0,255).astype('uint8')).save(w/'polished-renders/bell_without_tower/arm-bronze-atlas.png')
