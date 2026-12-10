from pathlib import Path
import csv,json,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageOps
w=Path('work');repo=w/'GAME'
base='b3cbf5ab5cb75eb8bebe85c22f55d1c0ccac5fab'
records=json.loads(subprocess.check_output(['git','-C',str(repo),'show',base+':actor-production/manifest.json']))['files']
lfs=Path(subprocess.check_output(['git','-C',str(repo),'rev-parse','--path-format=absolute','--git-common-dir'],text=True).strip())/'lfs/objects'
def previous(key):
 path='work/actor-drafts/bestiary/'+key+'/individual-design-views/front.png'
 sha=records[path]['sha256'];blob=lfs/sha[:2]/sha[2:4]/sha
 if blob.exists():return Image.open(blob).convert('RGB')
 import io
 return Image.open(io.BytesIO(subprocess.check_output(['git','-C',str(repo),'show',base+':actor-production/'+path]))).convert('RGB')
def silhouette(im,alpha=False):
 a=np.array(im.convert('RGBA'),dtype=np.int16);fg=a[:,:,3]>80 if alpha else np.max(abs(a[:,:,:3]-a[0,0,:3]),2)>11
 img=Image.fromarray(fg);img=img.crop(img.getbbox());img.thumbnail((480,480),Image.Resampling.NEAREST)
 pad=Image.new('1',(480,480));pad.paste(img,((480-img.width)//2,(480-img.height)//2));return np.array(pad)
keys=['sapmirror_lynx','crypt_assembler','splinter_doe','signal_mate','the_borrowed_saint','tally_corpse','dusk_toll_collector']
sheet=Image.new('RGB',(920,160*len(keys)),'#262a2b');draw=ImageDraw.Draw(sheet);rows=[]
for j,k in enumerate(keys):
 d=w/'actor-drafts/bestiary'/k
 ref=Image.open(d/('lynx-recovered-cutout.png' if k=='sapmirror_lynx' else 'recovered-cutout.png')).convert('RGBA')
 a=silhouette(ref,True);old=previous(k);new=Image.open(d/'individual-design-views/front.png').convert('RGB')
 iou=lambda m:float((a&m).sum()/(a|m).sum())
 rows.append([k,round(iou(silhouette(old)),3),round(iou(silhouette(new)),3)])
 for i,(im,caption) in enumerate([(ref,k.replace('_',' ').title()),(old,'Previous front'),(new,'Rebuilt front'),(Image.open(d/'individual-design-views/combat.png'),'Combat camera')]):
  im=ImageOps.contain(im.convert('RGBA'),(218,133))
  sheet.paste(im,(230*i+(230-im.width)//2,160*j),im);draw.text((230*i+6,160*j+137),caption,fill='#e4dfd1')
sheet.save('outputs/rebuilt-creature-comparisons.jpg',quality=95)
with open('outputs/rebuilt-creature-silhouettes.csv','w',newline='') as f:
 writer=csv.writer(f);writer.writerow(['actor','previousFrontIntersectionOverUnion','rebuiltFrontIntersectionOverUnion']);writer.writerows(rows)
print(rows)
