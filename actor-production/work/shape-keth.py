from pathlib import Path
import numpy as np,json
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent;g=w/'GAME';out=w/'polished-renders/wound_scribe_keth';out.mkdir(exist_ok=True,parents=True);src=g/'assets/characters/npcs/charnel-princes/wound-scribe-keth-v1.png';im=np.array(Image.open(src).convert('RGB').resize((550,367),Image.Resampling.LANCZOS));lum=im.max(2);Y,X=np.mgrid[:367,:550]
lobes=[
 [(152,66),(159,55),(170,49),(187,47),(207,54),(227,66),(242,77),(250,92),(252,108),(247,124),(237,133),(223,136),(205,133),(187,123),(172,111),(160,97),(153,82)],
 [(286,162),(296,142),(309,121),(325,99),(338,86),(350,91),(360,108),(373,127),(389,145),(400,162),(387,165),(367,169),(344,178),(321,185),(298,190),(279,191),(280,179)],
 [(122,224),(128,208),(139,196),(155,186),(171,181),(191,184),(212,193),(233,204),(244,214),(229,232),(215,249),(195,271),(179,261),(164,249),(145,240),(128,234)],
 [(329,249),(334,235),(348,212),(361,199),(372,201),(387,208),(404,216),(424,225),(435,234),(424,244),(412,258),(407,272),(405,287),(397,296),(381,290),(362,279),(345,269),(333,261)]]
def poly(pts):
 m=Image.new('L',(550,367));ImageDraw.Draw(m).polygon(pts,fill=255);return np.asarray(m)>0
def depth(x,y):return 8+14*np.sin((x-63)/76)+.15*(y-147)+9*np.sin((x-43)/48+(y-97)/55)
mask=lum>9
for p in lobes:mask&=~nd.binary_erosion(poly(p),iterations=1)
# Preserve windows already black in the canonical photo; thin disconnected quills are retained where visible.
cc,_=nd.label(mask);sizes=np.bincount(cc.ravel());mask=np.isin(cc,np.flatnonzero(sizes[1:]>4)+1);cc,_=nd.label(~mask);sizes=np.bincount(cc.ravel());mask|=sizes[cc]<6
def surface(n,mask,cfunc,thickfn,step):
 d=nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask);iy,ix=np.where(mask);xs=np.arange(ix.min()-3,ix.max()+4,step);ys=np.arange(iy.min()-3,iy.max()+4,step);y,x=np.meshgrid(ys,xs,indexing='ij');D=nd.map_coordinates(d,[y,x],order=1);c=cfunc(x,y);th=thickfn(D,x,y);zs=np.arange(np.floor((c-th).min()-3),np.ceil((c+th).max()+4),1.35)
 f=np.minimum(D[:,:,None],(th[:,:,None]-abs(zs[None,None,:]-c[:,:,None]))*.83);v,t,_,_=marching_cubes(f.astype('f'),0,allow_degenerate=False)
 np.savez_compressed(out/(n+'.npz'),v=np.column_stack((xs[0]+v[:,1]*step,ys[0]+v[:,0]*step,zs[0]+v[:,2]*1.35)),t=t)
surface('lattice',mask,depth,lambda d,x,y:.9+np.sqrt(np.maximum(d,0))*3.65,1.30)
for i,p in enumerate(lobes):
 m=poly(p);iy,ix=np.where(m);cx=ix.mean();cy=iy.mean();wx=ix.max()-ix.min();wy=iy.max()-iy.min()
 # Native bas-relief in the living margin displaces actual surface depth.
 detail=nd.gaussian_filter(lum.astype(float),.8)-nd.gaussian_filter(lum.astype(float),3.7);srcd=lambda x,y:nd.map_coordinates(detail,[y,x],order=1)*.075
 surface('flap'+str(i+1),m,lambda x,y:depth(x,y)-9-9*(1-np.minimum(1,((x-cx)/(wx*.56))**2+((y-cy)/(wy*.58))**2))+srcd(x,y),lambda d,x,y:.68+np.sqrt(np.maximum(d,0))*.57,.82)
print('Open reference scaffold and four sculpted flaps generated')
