"""Measure the actual feather outline and prepare the Widow's six glass negatives."""
from pathlib import Path
import json,sys
import numpy as np
from scipy import ndimage
from PIL import Image,ImageDraw
w=Path(__file__).resolve().parent
slug=sys.argv[1];out=w/'polished-renders'/slug;out.mkdir(parents=True,exist_ok=True)
r=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/'+slug)
im=Image.open(w/'GAME'/r['concept']).convert('RGB').resize((960,640),Image.Resampling.LANCZOS)
if slug=='reflection_finch':
    gray=np.array(im).max(2);mask=ndimage.binary_closing(gray>12,iterations=3)
    labs,_=ndimage.label(mask);sizes=np.bincount(labs.ravel());mask=ndimage.binary_fill_holes(labs==np.argmax(sizes[1:])+1)
    y,x=np.where(mask);coords=np.column_stack((x,y))*.5
    p=np.array([37.,292.]);u=np.array([416.,-233.]);length=np.linalg.norm(u);u/=length;v=np.array([-u[1],u[0]])
    along=(coords-p)@u;side=(coords-p)@v;ts=np.linspace(.005,.995,138)
    edges=[]
    for t in ts:
        pick=abs(along-t*length)<2.1
        if pick.any():edges.append((side[pick].min(),side[pick].max()))
        else:edges.append((0.,0.))
    np.savez_compressed(out/'feather-outline.npz',ts=ts,edges=edges)
elif slug=='widow_in_the_glass':
    # The opaque back is rough smoked glass. The illuminated front reflection is
    # mapped separately so its location can change with the hidden spider.
    rgb=np.asarray(im);Y,X=np.mgrid[:640,:960]
    m=np.zeros((640,960),bool)
    shapes=[(124,67,28,30),(349,59,35,27),(418,149,28,32),(333,243,26,34),(161,258,25,28),(76,149,31,27)]
    for x,y,rx,ry in shapes:m|=(((X*.5-x)/rx)**2+((Y*.5-y)/ry)**2)<1.15
    soft=ndimage.gaussian_filter(m.astype(float),4)
    # Preserve edge chips surrounding the creature in each mirrored face.
    smooth=ndimage.median_filter(rgb,size=(17,17,1))
    vals=rgb.astype(float)*(1-soft[:,:,None])+smooth.astype(float)*soft[:,:,None]*.67
    Image.fromarray(vals.clip(0,255).astype('uint8')).save(out/'smoked-mirror-atlas.png')
    for i,(cx,cy,rx,ry) in enumerate(shapes):
        # Trace the warm reflected arthropod inside each plate, retaining the
        # distinct leg arrangements and fine highlights painted for that mirror.
        z=rgb.astype(float)
        warm=(z[:,:,0]>18)&(z[:,:,0]>z[:,:,2]*1.05)
        region=warm&((((X*.5-cx)/rx)**2+((Y*.5-cy)/ry)**2)<1)
        mask=ndimage.binary_closing(region,iterations=2)
        labels,_=ndimage.label(mask);sizes=np.bincount(labels.ravel())
        mask=np.isin(labels,np.flatnonzero(sizes[1:]>12)+1)
        ys,xs=np.where(mask);assert len(xs)>100
        dist=ndimage.distance_transform_edt(mask)
        px,py=np.meshgrid(np.arange(xs.min()-2,xs.max()+3,1.6),np.arange(ys.min()-2,ys.max()+3,1.6))
        h=ndimage.map_coordinates(dist,[py,px],order=1)
        signed=ndimage.map_coordinates(dist-ndimage.distance_transform_edt(~mask),[py,px],order=1)
        zz=np.arange(-4,4,.56)
        field=np.minimum(signed[:,:,None],(.28+np.sqrt(h)*.40)[:,:,None]-abs(zz[None,None,:]))
        from skimage.measure import marching_cubes
        v,f,_,_=marching_cubes(field.astype('float32'),0,allow_degenerate=False)
        np.savez_compressed(out/(f'reflection-{i}.npz'),v=np.column_stack(((xs.min()-2+v[:,1]*1.6)*.5,(ys.min()-2+v[:,0]*1.6)*.5,zz[0]+v[:,2]*.56)),f=f[:,::-1])
