"""Prioritize frontal mismatches for visual review using explicit per-actor reference mattes."""
import csv,json
from pathlib import Path
from PIL import Image
from scipy import ndimage
import numpy as np
w=Path(__file__).resolve().parent;roster=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())
def silhouette(mask):
    im=Image.fromarray(mask)
    box=im.getbbox()
    if not box:raise ValueError('Empty silhouette')
    im=im.crop(box);im.thumbnail((320,320),Image.Resampling.NEAREST)
    tile=Image.new('1',(320,320));tile.paste(im,((320-im.width)//2,(320-im.height)//2))
    return np.asarray(tile)
def components(mask):
    labels,n=ndimage.label(mask)
    return int((np.bincount(labels.ravel())[1:]>mask.sum()*.012).sum())
results=[]
for r in roster:
    d=w/'actor-drafts'/r['key']
    choices=[d/'full-reference-mask.png',d/'lynx-recovered-cutout.png',d/'recovered-cutout.png',w/'GAME'/r['cutout'] if r['cutout'] else d/'mask-draft.png']
    ref=next((p for p in choices if p.is_file()),None)
    if ref is None:
        ref=w/'GAME'/r['concept'] if r['concept'] else d/'concept-candidate.png'
    with Image.open(ref) as im:
        im.thumbnail((700,700),Image.Resampling.LANCZOS);rgba=np.array(im.convert('RGBA'));mask=rgba[:,:,3]>90
        opaque=mask.mean()>.985
        if opaque:
            rgb=rgba[:,:,:3].astype('int16')
            mask=np.max(abs(rgb-np.median(rgb[0],axis=0)),axis=2)>13
    with Image.open(d/'individual-design-views/front.png') as im:
        rgb=np.asarray(im.convert('RGB'),dtype=np.int16);rend=np.max(abs(rgb-rgb[0,0]),axis=2)>11
    a,b=silhouette(mask),silhouette(rend);iou=(a&b).sum()/(a|b).sum()
    results.append([r['key'],round(float(iou),3),components(a),components(b),ref.relative_to(w).as_posix(),'background estimate' if opaque else 'alpha matte'])
results.sort(key=lambda x:x[1])
out=w.parent/'outputs/actor-frontal-review.csv'
with out.open('w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['actor','normalizedSilhouetteIoU','referenceLargeIslands','frontLargeIslands','matteSource','matteMethod']);writer.writerows(results)
print(len(results),'frontal comparisons;',[(r[0],r[1]) for r in results[:8]])

