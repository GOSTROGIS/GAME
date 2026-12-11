from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent;out=w/'polished-renders/gutter_double';out.mkdir(exist_ok=True,parents=True)
ref=np.array(Image.open(w/'gutter-ref.png').convert('RGB'));H,W=ref.shape[:2];Y,X=np.mgrid[:H,:W];lum=ref.max(2)
line=75+(X-20)*74/385
mask=(lum>20)&(Y>line+6)&(Y<557)
cc,n=nd.label(nd.binary_closing(mask,iterations=1));counts=np.bincount(cc.ravel());mask=np.isin(cc,np.flatnonzero(counts[1:]>65)+1)
cc,n=nd.label(~mask);sizes=np.bincount(cc.ravel());mask|=sizes[cc]<11
def center(x,y):
 return 6*np.sin((y-100)/75)+.09*(x-212)-8*np.exp(-((x-210)/30)**2-((y-518)/38)**2)
d=nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask);ys,xs=np.where(mask)
step=1.35;xx=np.arange(xs.min()-3,xs.max()+4,step);yy=np.arange(ys.min()-3,ys.max()+4,step);y,x=np.meshgrid(yy,xx,indexing='ij')
sd=nd.map_coordinates(d,[y,x],order=1);mid=center(x,y)
thick=.8+np.sqrt(np.maximum(sd,0))*(3.95+1.8*np.exp(-((x-210)/32)**2-((y-520)/38)**2));zs=np.arange(np.floor((mid-thick).min()-3),np.ceil((mid+thick).max()+4),1.4)
f=np.minimum(sd[:,:,None],(thick[:,:,None]-np.abs(zs[None,None,:]-mid[:,:,None]))*.81)
v,t,_,_=marching_cubes(f.astype('f'),0,allow_degenerate=False);np.savez_compressed(out/'body.npz',v=np.column_stack((xx[0]+v[:,1]*step,yy[0]+v[:,0]*step,zs[0]+v[:,2]*1.4)),t=t)
print('Native suspended figure reconstructed',len(v),len(t),W,H)
