"""Reconstruct reviewed black-background concept plates whose first masks dropped anatomy."""
import json,sys,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
w=Path(__file__).resolve().parent
roster={r['key'].split('/')[-1]:r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())}
bl=next((w/'portable-blender').glob('*/blender.exe'))
for slug in sys.argv[1:]:
    row=roster[slug]
    d=w/'actor-drafts'/row['key']
    im=Image.open(w/'GAME'/row['concept']).convert('RGB')
    a=np.array(im);signal=a.max(2)
    edge=np.concatenate([a[0],a[-1],a[:,0],a[:,-1]])
    assert np.quantile(edge,.95)<12,slug
    fg=ndi.binary_closing(signal>6,iterations=3)
    fg=ndi.binary_propagation(signal>18,mask=fg)
    labels,_=ndi.label(fg);sizes=np.bincount(labels.ravel());sizes[0]=0
    fg=ndi.binary_fill_holes(ndi.binary_closing(sizes[labels]>70,iterations=3))
    alpha=Image.fromarray((fg*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8))
    im.putalpha(alpha);cut=d/'recovered-cutout.png';im.save(cut)
    guide=Image.fromarray(np.uint8(np.clip((a/255.)**.68*255,0,255)))
    guide.putalpha(alpha);gp=d/'recovered-depth-guide.png';guide.save(gp)
    mesh=d/'recovered-mesh.glb';paint=d/'recovered-paint.glb';views=d/'recovered-views'
    with (d/'recovery-build.log').open('w') as log:
        for args in [[sys.executable,w/'triposr-cpu/pilot.py',gp,mesh,'256','4'],[sys.executable,w/'bake-actor-concept.py',mesh,cut,paint],[bl,'-b','-t','2','--python-exit-code','1','-P',w/'review-actor.py','--',paint,views]]:
            subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,check=True)
    print(slug,'candidate and four views ready for comparison',flush=True)
