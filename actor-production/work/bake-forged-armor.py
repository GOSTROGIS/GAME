"""Bake relief and emissive coal from the original Kilnforged plate."""
from pathlib import Path
import json,sys,numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
w=Path(__file__).resolve().parent;s=sys.argv[1];out=w/'polished-renders'/s;out.mkdir(exist_ok=True,parents=True)
r=next(v for v in json.load(open(w/'GAME/assets/3d/actors/roster.json')) if v['key']=='bestiary/'+s)
rgb=np.array(Image.open(w/'GAME'/r['concept']).convert('RGB').resize((640,960),Image.Resampling.LANCZOS))/255
light=rgb@np.array([.27,.63,.10]);relief=gaussian_filter(light,.7)-gaussian_filter(light,4)
y,x=np.gradient(relief);n=np.stack([-x*2,y*2,np.ones_like(x)],axis=2);n/=np.linalg.norm(n,axis=2,keepdims=True)
Image.fromarray((127.5*(n+1)).astype('uint8')).save(out/'forged-normal.jpg',quality=94)
fire=np.clip((rgb[:,:,0]-1.32*rgb[:,:,1]-.045)*3.8,0,1)
Image.fromarray((np.clip(rgb*fire[:,:,None]*1.8,0,1)*255).astype('uint8')).save(out/'furnace-glow.jpg',quality=95)
