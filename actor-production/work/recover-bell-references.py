"""Recover dark bronze and fine chains photographed against the bell family's black ground."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
w=Path(__file__).resolve().parent
rows=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())
for r in rows:
    selected=set(sys.argv[1:] or ['verdigris_ringer','dusk_toll_collector'])
    if r['key'].split('/')[-1] not in selected:continue
    d=w/'actor-drafts'/r['key']
    im=Image.open(w/'GAME'/r['concept']).convert('RGBA')
    rgb=np.asarray(im)[:,:,:3].astype(float)
    value=nd.median_filter(rgb.max(2),size=3)
    mask=nd.binary_closing(value>8,iterations=2)
    labels,n=nd.label(mask)
    areas=np.bincount(labels.ravel())
    mask &= areas[labels]>60
    # Keep the hollow chest openings, filling only small gaps in the dark metal.
    inner,n=nd.label(~mask); sizes=np.bincount(inner.ravel())
    mask|=(inner!=0)&(sizes[inner]<450)
    a=np.uint8(255*nd.gaussian_filter(mask.astype(float),.65))
    im.putalpha(Image.fromarray(a))
    im.save(d/'metal-reference.png')
    print(r['name'],im.getbbox(),flush=True)
