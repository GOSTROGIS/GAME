"""Flag dark-background creature concepts whose draft cutout loses substantial visible detail."""
from pathlib import Path
from PIL import Image,ImageDraw
from scipy import ndimage as nd
import csv,json,numpy as np
w=Path(__file__).resolve().parent;repo=w/'GAME';out=w.parent/'outputs';entries=[]
for row in json.loads((repo/'assets/3d/actors/roster.json').read_text()):
    if not row['family'] or row['cutout']:continue
    d=w/'actor-drafts'/row['key'];mask=d/'mask-draft.png'
    if (d/'full-reference-mask.png').exists():mask=d/'full-reference-mask.png'
    if not mask.exists():continue
    art=Image.open(repo/row['concept']).convert('RGB');art.thumbnail((280,280))
    x=np.asarray(art).astype(float);lum=x.max(axis=2)
    edges=np.r_[lum[0,:],lum[-1,:],lum[:,0],lum[:,-1]]
    if np.percentile(edges,95)>7:continue
    silhouette=np.asarray(Image.open(mask).convert('RGBA').getchannel('A').resize(art.size,Image.Resampling.LANCZOS))>96
    visible=nd.median_filter(lum,size=3)>23
    lab,_=nd.label(visible);sizes=np.bincount(lab.ravel())
    visible&=sizes[lab]>=8
    missed=visible&~nd.binary_dilation(silhouette,iterations=1)
    ratio=missed.sum()/max(1,visible.sum())
    entries.append((ratio,row['name'],row['key'],art,missed))
entries.sort(key=lambda r:r[0],reverse=True)
with (out/'creature-cutout-review.csv').open('w',newline='',encoding='utf-8') as f:
    writer=csv.writer(f);writer.writerow(['visible_detail_outside_cutout_fraction','name','actor'])
    for ratio,name,key,*_ in entries:writer.writerow([round(ratio,4),name,key])
sheet=Image.new('RGB',(900,660),'#252528');draw=ImageDraw.Draw(sheet)
for i,(ratio,name,key,art,missed) in enumerate(entries[:12]):
    pix=np.asarray(art).copy();pix[missed]=[248,132,49];img=Image.fromarray(pix);img.thumbnail((218,185))
    x=i%4*225;y=i//4*220
    sheet.paste(img,(x+(225-img.width)//2,y+3));draw.text((x+4,y+192),f'{name}  {ratio:.0%}',fill='white')
sheet.save(out/'creature-cutout-review.png')
print(len(entries),'black-background references checked;',[(r[1],round(r[0],2)) for r in entries[:4]])
