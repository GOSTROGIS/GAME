from pathlib import Path
import json
import numpy as np
from PIL import Image
from scipy import ndimage
w=Path(__file__).resolve().parent
k='lantern_gilled_raider'
row=next(i for i in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if i['key']=='bestiary/'+k)
src=Image.open(w/'GAME'/row['concept']).convert('RGBA');a=np.array(src);v=a[:,:,:3].astype(float);h,wid=v.shape[:2]
x,y=np.meshgrid(np.arange(wid)*320/wid,np.arange(h)*480/h)
area=(y<211)&(y>34)&(x>106)&(x<180)&(a[:,:,3]>25)
cyan=(v[:,:,1]>1.22*v[:,:,0]+2)&(v[:,:,2]>1.15*v[:,:,0]+1)&(v[:,:,1]>29)
seeds=area&cyan;mask=ndimage.binary_dilation(seeds,iterations=max(2,round(wid/160)))&area
valid=(a[:,:,3]>140)&~mask&(v.max(2)>8)&(v.max(2)<145)
_,indices=ndimage.distance_transform_edt(~valid,return_indices=True);sample=v[indices[0],indices[1]]
replacement=sample.copy();gray=sample.mean(2);replacement[:,:,0]=gray*.68;replacement[:,:,1]=gray*.78;replacement[:,:,2]=gray*.77
v[mask]=replacement[mask];a[:,:,:3]=v.astype('uint8')
out=w/'polished-renders'/k/'raider-unlit-hide.png';Image.fromarray(a).save(out);assert np.sum(mask)>100
print('Removed illuminated hide pixels:',int(mask.sum()))
