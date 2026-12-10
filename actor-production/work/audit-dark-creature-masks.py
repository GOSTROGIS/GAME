from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
w=Path('work');scores=[]
for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()):
 if not r['family'] or r['cutout']:continue
 d=w/'actor-drafts'/r['key']
 im=Image.open(w/'GAME'/r['concept']).convert('RGB');im.thumbnail((320,320));a=np.array(im);edge=np.concatenate([a[0],a[-1],a[:,0],a[:,-1]])
 if np.quantile(edge,.95)>12:continue
 active=a.max(2)>20
 if not active.any():continue
 mask=np.asarray(Image.open(d/'mask-draft.png').getchannel('A').resize(im.size))>100
 rate=np.sum(active & mask)/np.sum(active)
 scores.append((rate,r['key'],r['concept']))
scores.sort();sheet=Image.new('RGB',(1050,((min(len(scores),14)+1)//2)*128),'#333');draw=ImageDraw.Draw(sheet)
for j,(rate,k,ref) in enumerate(scores[:14]):
 x=j%2*525;y=j//2*128
 for i,p in enumerate([w/'GAME'/ref,w/'actor-drafts'/k/'mask-draft.png',w/'actor-drafts'/k/'individual-design-views/front.png']):
  im=Image.open(p).convert('RGBA');im.thumbnail((160,105));sheet.paste(im,(x+168*i,y),im)
 draw.text((x,y+106),k+' '+str(round(rate,2)))
print([(round(r,2),k) for r,k,_ in scores[:14]])
sheet.save(w/'mask-coverage-audit.jpg')
