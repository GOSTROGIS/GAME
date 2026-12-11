from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import json,numpy as np
from scipy import ndimage
w=Path(__file__).resolve().parent;q=next(x for x in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if x['key']=='bestiary/tagless_stalker');img=Image.open(w/'GAME'/q['concept']).convert('RGB').resize((866,1300));rgb=np.array(img).astype(float);mask=Image.new('L',img.size);ImageDraw.Draw(mask).polygon([(x*2,y*2) for x,y in [(177,553),(205,455),(217,354),(212,314),(200,292),(211,248),(232,202),(241,172),(269,128),(311,94),(371,66),(406,57),(415,142),(393,173),(419,186),(390,228),(359,266),(353,324),(379,347),(356,419),(295,461),(259,490),(220,541),(183,575)]],fill=255);ms=np.asarray(mask.filter(ImageFilter.GaussianBlur(4)))/255
base=11;delta=np.max(np.abs(rgb-base),axis=2);hi=np.clip((delta-1)/16,0,1);smooth=ndimage.gaussian_filter(hi,6);alpha=(hi*.79+smooth*.32)*ms
rgba=np.zeros((*alpha.shape,4),dtype='uint8');rgba[:,:,:3]=np.clip(27+(rgb-10)*1.75,0,120).astype('uint8');rgba[:,:,3]=(np.clip(alpha,0,.91)*255).astype('uint8');Image.fromarray(rgba).save(w/'stalker-shadow.png')
