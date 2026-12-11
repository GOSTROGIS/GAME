"""Recover each illustrated garment's torn outline and model its folded volume."""
import json,runpy,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.measure import marching_cubes
from PIL import Image
w=Path(__file__).resolve().parent
forms=runpy.run_path(str(w/'parish-anatomy.py'))['forms']
rows={r['key'].split('/')[-1]:r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['family']=='drowned_parish'}
def make(slug):
    f=forms[slug];out=w/'polished-renders'/slug;out.mkdir(exist_ok=True,parents=True)
    im=np.asarray(Image.open(w/'GAME'/rows[slug]['concept']).convert('RGB').resize((420,630),Image.Resampling.LANCZOS))
    lum=im.max(2).astype(float)
    borders=np.concatenate([lum[:,:6],lum[:,-6:]],axis=1)
    bg=ndi.median_filter(np.quantile(borders,.65,axis=1),size=7)
    mask=lum>np.maximum(6,bg[:,None]+4.5)
    Y,X=np.indices(mask.shape)*.5
    hx,hy,rx,ry=f['head'];cx,top,shoulder,bot,waist=f['chest']
    mask&=(Y>hy+14)&(((X-hx)/24)**2+((Y-hy)/25)**2>1)
    extent=np.interp(Y,[top-18,top-4,top+8,bot-8,bot+6],[4,shoulder*.86,shoulder*.94,waist,waist*.7])
    mask&=~((abs(X-cx)<extent)&(Y<bot+6))
    for typ,chains in [('arm',f['arms']),('leg',f['legs'])]:
        for path in chains:
            for i,(a,b) in enumerate(zip(path,path[1:])):
                a=np.array(a[:2]);b=np.array(b[:2]);v=b-a;t=np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1])/(v@v),0,1)
                radius=([5.4,5.2,7.1] if typ=='arm' else [6.2,4.8,4.7])[i]
                mask&=((X-a[0]-t*v[0])**2+(Y-a[1]-t*v[1])**2>radius**2)
            if typ=='arm':
                wrist=np.array(path[-2][:2]);palm=np.array(path[-1][:2])
                tip=palm+(palm-wrist)*.55
                mask&=~((((X-tip[0])/12)**2+((Y-tip[1])/15)**2)<1)
    if slug=='vestry_drifter':
        wake=np.interp(Y,[118,292],[99,1])
        mask&=~((Y>119)&(np.abs(np.abs(X-100)-wake)<4.8))
    if slug=='font_bearer':
        mask&=~((Y<83)&(Y>33)&(X>43)&(X<165))
    for l,t,r,b in f['extra_masks']:mask&=~((X>l)&(X<r)&(Y>t)&(Y<b))
    labels,_=ndi.label(mask);size=np.bincount(labels.ravel());mask=np.isin(labels,np.flatnonzero(size[1:]>=94)+1)
    # Smooth only subpixel gaps in the recovered garment.
    mask=ndi.binary_closing(mask,iterations=2)
    cavities,count=ndi.label(~mask);areas=np.bincount(cavities.ravel())
    mask|=(cavities!=0)&(areas[cavities]<60)
    d=(ndi.distance_transform_edt(mask)-ndi.distance_transform_edt(~mask))*.5
    xs=np.arange(-1,211,1.16);ys=np.arange(-1,316,1.16)
    yy,xx=np.meshgrid(ys,xs,indexing='ij')
    sd=ndi.map_coordinates(d,[yy*2,xx*2],order=1,mode='constant',cval=-3)
    local=(xx-cx)/(shoulder+4);drop=np.clip((yy-top)/(300-top),0,1)
    center=9+4*np.cos(local*2.4)+drop*(10*np.sin(local*2.8+drop*2.1)+14*np.sin((xx-cx)/25-drop*3.2))
    center+=9*np.clip((xx-cx)/50,-1.4,1.4)+6*np.sin(yy/47+(xx-cx)/17)
    thickness=.8+.65*np.sqrt(np.maximum(0,sd))
    zs=np.arange(-35,58,1.35)
    field=np.minimum(sd[:,:,None],thickness[:,:,None]-abs(zs-center[:,:,None])).astype('float32')
    v,t,_,_=marching_cubes(field,0,allow_degenerate=False)
    # Sampling a very thin painted edge can detach small facsimiles of fingers or toes.
    edges=coo_matrix((np.ones(2*len(t)),(t[:,[0,1]].ravel(),t[:,[1,2]].ravel())),shape=(len(v),len(v)))
    _,groups=connected_components(edges,directed=False)
    keep=np.bincount(groups)[groups]>=560
    remap=np.cumsum(keep)-1
    t=remap[t[keep[t[:,0]]]];v=v[keep]
    pts=np.column_stack((xs[0]+v[:,1]*1.16,ys[0]+v[:,0]*1.16,zs[0]+v[:,2]*1.35))
    np.savez_compressed(out/'woven-vestment.npz',v=pts,t=t)
    print(slug,len(t),'garment triangles',flush=True)
for slug in sys.argv[1:] or forms:make(slug)
