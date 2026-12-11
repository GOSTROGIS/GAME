from PIL import Image,ImageOps
import numpy as np,sys
from pathlib import Path
w=Path(__file__).resolve().parent;slug=sys.argv[1]
centers={'cairn_hound':(166,134),'barrow_listener':(172,191),'flint_pelt':(174,169),'graveheat_matron':(218,128),'lichen_back':(173,209),'antlered_cairn':(199,239),'warm_cairn_ram':(207,121)}
x,y=centers[slug]
im=Image.open(w/'studio-queue/bestiary'/slug/'front.png').convert('RGB').crop((x-19,y-16,x+19,y+16)).resize((96,96),Image.Resampling.LANCZOS)
tile=Image.new('RGB',(192,192));tile.paste(im);tile.paste(ImageOps.mirror(im),(96,0));tile.paste(ImageOps.flip(im),(0,96));tile.paste(ImageOps.flip(ImageOps.mirror(im)),(96,96))
folder=w/'polished-renders'/slug;folder.mkdir(exist_ok=True,parents=True)
v=np.asarray(tile).astype(float)/255
h=v.mean(2);gradx=np.roll(h,-1,axis=1)-np.roll(h,1,axis=1);grady=np.roll(h,-1,axis=0)-np.roll(h,1,axis=0)
normal=np.stack((-3.2*gradx,3.2*grady,np.ones_like(h)),axis=2);normal/=np.linalg.norm(normal,axis=2,keepdims=True)
Image.fromarray(np.uint8(255*(normal*.5+.5))).save(folder/'shale-relief.png')
Image.fromarray(np.uint8(np.clip(v*np.array([.73,.76,.79]),0,1)*255)).save(folder/'shale-color.png')
