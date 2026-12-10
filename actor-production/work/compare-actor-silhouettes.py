"""Compare each completed front render with its source silhouette at equal maximum dimension."""
from pathlib import Path
import csv,json
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import label

work=Path(__file__).resolve().parent
repo=work/'GAME'
out=work.parent/'outputs'
rows=json.loads((repo/'assets/3d/actors/roster.json').read_text())
def cropped(image,mask):
    alpha=Image.fromarray(mask.astype('uint8')*255)
    bounds=alpha.getbbox()
    image=image.convert('RGBA')
    image.putalpha(alpha)
    return image.crop(bounds)
def frame(image):
    tile=Image.new('RGBA',(240,240))
    image=image.copy()
    scale=228/max(image.size)
    image=image.resize(tuple(max(1,round(n*scale)) for n in image.size),Image.Resampling.LANCZOS)
    tile.paste(image,((240-image.width)//2,(240-image.height)//2))
    return tile
records=[]
for row in rows:
    folder=work/'actor-drafts'/row['key']
    render=folder/'individual-design-views/front.png'
    marker=render.parent/'review-source.json'
    if not marker.exists() or not render.exists():continue
    source=repo/row['cutout'] if row['cutout'] else folder/'mask-draft.png'
    if (folder/'full-reference-mask.png').exists():source=folder/'full-reference-mask.png'
    if not source.exists():continue
    with Image.open(source) as im: a=frame(cropped(im,np.asarray(im.convert('RGBA'))[:,:,3]>127))
    with Image.open(render) as im:
        rgb=np.asarray(im.convert('RGB')).astype(float)
        mask=np.abs(rgb-rgb[0,0]).max(axis=2)>17
        labels,count=label(mask)
        sizes=np.bincount(labels.ravel())
        mask &= sizes[labels]>=5
        b=frame(cropped(im,mask))
    ma=np.asarray(a)[:,:,3]>127
    mb=np.asarray(b)[:,:,3]>127
    overlap=(ma&mb).sum()/(ma|mb).sum()
    records.append((overlap,row['name'],row['key'],json.loads(marker.read_text())[0],a,b))
records.sort(key=lambda r:r[0])
with (out/'actor-front-silhouettes.csv').open('w',encoding='utf-8',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['silhouette_iou','name','actor','model'])
    for overlap,name,key,model,_,_ in records:writer.writerow([round(overlap,4),name,key,model])
sheet=Image.new('RGB',(960,4*150),'#2c2b2e')
draw=ImageDraw.Draw(sheet)
for i,(overlap,name,key,model,a,b) in enumerate(records[:12]):
    x=i%3*320;y=i//3*150
    for j,img in enumerate([a,b]):
        img=img.resize((132,132),Image.Resampling.LANCZOS)
        sheet.paste(img,(x+20+140*j,y),img)
    draw.text((x+10,y+132),f'{name}  {overlap:.0%}',fill='white')
sheet.save(out/'actor-silhouette-review.png')
print('Completed',len(records),'front comparisons. Lowest overlaps:',[(r[1],round(r[0],2)) for r in records[:6]])
