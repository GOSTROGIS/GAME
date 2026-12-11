"""Build closed volumes from each illustrated contour, with anatomical depth and a separate shadow veil."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.morphology import medial_axis
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent
slug=sys.argv[1]
out=w/'polished-renders'/slug
out.mkdir(parents=True,exist_ok=True)
row=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/'+slug)
im=Image.open(w/'GAME'/row['concept']).convert('RGB').resize((320,480),Image.Resampling.LANCZOS)
rgb=np.asarray(im)
light=rgb.max(2)
Y,X=np.mgrid[:480,:320]
def silhouette(mask,minimum):
    mask=ndi.binary_closing(mask,iterations=1)
    labels,n=ndi.label(mask)
    counts=np.bincount(labels.ravel()); counts[0]=0
    return mask & (counts[labels]>=minimum)
def volume(name,m,depth,offset):
    yy,xx=np.where(m); y0,y1=max(yy.min()-3,0),min(yy.max()+4,480); x0,x1=max(xx.min()-3,0),min(xx.max()+4,320)
    sl=np.s_[y0:y1,x0:x1]; m=m[sl]
    dist=ndi.distance_transform_edt(m)
    axis=medial_axis(m,rng=57)
    _,indices=ndi.distance_transform_edt(~axis,return_indices=True)
    r=ndi.gaussian_filter(dist[tuple(indices)],1.2)
    thick=np.sqrt(np.maximum(0,2*r*dist-dist**2))*depth
    thick+=np.where(m,.6+.68*(light[sl]/255),0)
    off=offset[sl]
    zs=np.arange(np.floor(np.min(off-thick))-2,np.ceil(np.max(off+thick))+3,1.15)
    sdf=dist-ndi.distance_transform_edt(~m)
    field=np.minimum(sdf[:,:,None],thick[:,:,None]-np.abs(off[:,:,None]-zs))
    v,f,_,_=marching_cubes(field.astype('float32'),0,allow_degenerate=False)
    np.savez_compressed(out/(name+'.npz'),v=np.column_stack([x0+v[:,1],y0+v[:,0],zs[0]+v[:,2]*1.15]),f=f[:,::-1])
if slug=='salt_compass':
    borders=[[(147,66),(141,111),(146,165),(101,180),(68,169),(66,115),(99,78)],
             [(24,211),(83,219),(122,220),(136,246),(137,318),(90,329),(46,289)],
             [(166,287),(189,292),(254,328),(261,429),(207,423),(153,372),(163,341)]]
    black=Image.new('L',(320,480))
    for i,poly in enumerate(borders):
        part=Image.new('L',(320,480));ImageDraw.Draw(part).polygon(poly,fill=1)
        mask=(np.asarray(part)>0)&(light>7)&(light<104)
        volume('shadow'+str(i),silhouette(mask,3),.36,8+(X-160)*.10+3*np.sin(Y/20))
        ImageDraw.Draw(black).polygon(poly,fill=1)
    body=(light>16)&((np.asarray(black)==0)|(light>=104))
    central=((X-159)/27)**2+((Y-211)/29)**2<.90
    body|=central
    volume('anatomy',silhouette(body,8),1.04,3*np.sin(Y/30)+3*np.cos(X/27))
else:
    # Remove the sign wheel from the skin. Replace it with articulated individual sign teeth.
    radial=((X-149)/56)**2+((Y-165)/64)**2
    body=(light>11)&(radial>.96)
    depth=11*np.sin((Y-110)/60)+14*(X-150)/160
    # Stage the far leg and reaching arm behind their near counterparts in profile.
    tracks=[([(91,174,0),(49,245,-10),(38,332,-29),(42,393,-37)],'arm'),
            ([(246,153,0),(287,240,22),(258,349,37),(251,417,42)],'arm'),
            ([(131,232,0),(77,311,36),(115,387,46),(82,445,30)],'leg'),
            ([(198,226,0),(183,315,-23),(213,403,-28),(199,458,-47)],'leg')]
    nearest=np.full(X.shape,1e6);offsets=np.zeros(X.shape)
    for pts,kind in tracks:
        for (ax,ay,az),(cx,cy,cz) in zip(pts,pts[1:]):
            u=np.clip(((X-ax)*(cx-ax)+(Y-ay)*(cy-ay))/((cx-ax)**2+(cy-ay)**2),0,1)
            d=np.hypot(X-ax-u*(cx-ax),Y-ay-u*(cy-ay))
            choose=(d<nearest)&(d<36)
            offsets[choose]=(az+u*(cz-az))[choose];nearest[choose]=d[choose]
    depth+=ndi.gaussian_filter(offsets,3)
    depth-=12*np.exp(-((X-87)/33)**2-((Y-56)/50)**2)
    volume('anatomy',silhouette(body,8),1.12,depth)
