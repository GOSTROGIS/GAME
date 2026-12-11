"""Separate the inverted Captain's body, barbed keel spars and translucent wake from the master painting."""
from pathlib import Path
import json,numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent;d=w/'polished-renders/captain_under_keel';d.mkdir(parents=True,exist_ok=True)
rows=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text());row=next(r for r in rows if r['key']=='bestiary/captain_under_keel')
raw=Image.open(w/'GAME'/row['concept']).convert('RGB')
def canvas(im,sz):
    im=im.copy();im.thumbnail((sz,sz));bg=Image.new('RGB',(sz,sz));bg.paste(im,((sz-im.width)//2,(sz-im.height)//2));return np.asarray(bg)
native=canvas(raw,1536);ref=canvas(raw,480);Y,X=np.mgrid[:480,:480];lum=ref.max(2)
def center(name,x,y):
    if name=='wake':return 18+8*np.sin((y-351)/27)+.14*(x-164)
    if name.startswith('keel'):return 7+.22*abs(x-227)+5*np.cos((x-210)/42)
    return 4*np.sin(y/35)-10*np.exp(-((x-218)/18)**2-((y-306)/35)**2)+.07*(x-240)+9*np.exp(-((x-248)/11)**2-((y-80)/56)**2)
body=(X>=np.interp(Y,[0,125,210,252,279,300,354,374],[204,193,190,184,172,166,168,184]))&(X<=np.interp(Y,[0,125,210,252,279,300,354,374],[270,265,271,275,283,291,299,285]))&(Y<377)
wakes=(Y>332)&(X<np.interp(Y,[332,359,374,420,470],[168,171,194,231,237]))
areas={'captain':body&~wakes,'keel.R':(X<200)&(Y>230)&(Y<333)&~body,'keel.L':(X>256)&(Y>225)&(Y<331)&~body,'wake':wakes}
for role,area in areas.items():
    mask=area&(lum>(5 if role=='wake' else 10));labels,n=nd.label(mask);sizes=np.bincount(labels.ravel());mask&=sizes[labels]>3
    dist=nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask)
    ys,xs=np.where(mask);step=.95;x0=xs.min()-3;y0=ys.min()-3
    yy,xx=np.mgrid[y0:ys.max()+4:step,x0:xs.max()+4:step];D=nd.map_coordinates(dist,[yy,xx],order=1);C=center(role,xx,yy)
    factor=(4.2 if role=='captain' else (2.6 if role=='wake' else 2.15))
    thick=.52+np.sqrt(np.maximum(D,0))*factor
    if role=='captain':thick+=4*np.exp(-((yy-220)/65)**2)*np.clip(D/8,0,1)
    zz=np.arange(np.floor((C-thick).min())-2,np.ceil((C+thick).max())+3,1.35)
    field=np.minimum(D[:,:,None],thick[:,:,None]-abs(zz[None,None,:]-C[:,:,None]))
    v,f,_,_=marching_cubes(field.astype('f'),level=.03,allow_degenerate=False)
    np.savez_compressed(d/(role+'.npz'),points=np.column_stack([x0+v[:,1]*step,y0+v[:,0]*step,zz[0]+v[:,2]*1.35]),faces=f)
nearest=nd.distance_transform_edt(native.max(2)<9,return_distances=False,return_indices=True)
rgb=np.uint8(np.minimum(255,native[tuple(nearest)].astype(float)*1.38))
Image.fromarray(rgb).save(d/'paint.jpg',quality=94)
Image.fromarray(np.uint8(255*np.clip((native.max(2).astype(float)-2)/48,.12,.93))).save(d/'wake-alpha.png')
