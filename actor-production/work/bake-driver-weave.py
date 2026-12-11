from pathlib import Path
import numpy as np,json
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
w=Path(__file__).resolve().parent;out=w/'polished-renders/wax_driver'
rng=np.random.default_rng(53);n=256
q=rng.normal(size=(n,n));blur=lambda sy,sx:gaussian_filter(q,(sy,sx),mode='wrap')
y,x=np.mgrid[:n,:n];base=blur(4.3,1.3);base/=base.std();fine=blur(.85,.51);fine/=fine.std()
r=next(a for a in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if a['key']=='bestiary/wax_driver')
im=np.asarray(Image.open(w/'GAME'/r['concept']).convert('RGB')).astype(float);H,W=im.shape[:2]
u=(210+6.1*np.sin(x*np.pi*2/n)+1.3*np.sin(y*4*np.pi/n))*W/320
v=(266+13.4*np.sin(y*2*np.pi/n)+3.1*np.sin(x*4*np.pi/n))*H/480
sample=np.stack([map_coordinates(im[:,:,i],[v,u],order=1) for i in range(3)],axis=-1)
weave=np.sin(x*2*np.pi/4+y*.049)*2+np.cos(y*2*np.pi/6)*1.7
rgb=np.array([39,32,26])+sample*.37+(base*3.3+fine*2.5+weave)[:,:,None]
Image.fromarray(np.clip(rgb,17,110).astype('uint8')).save(out/'driver-weave.jpg',quality=94)
