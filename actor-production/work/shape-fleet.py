from pathlib import Path
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import marching_cubes
import numpy as np
w=Path(__file__).resolve().parent;out=w/'polished-renders/fleet_one_shadow';out.mkdir(exist_ok=True,parents=True);native=Image.open(w/'GAME/assets/bestiary/forms/anchored-quarantine/fleet-one-shadow-v1.png').convert('RGB')
ref=np.array(native.resize((640,427),Image.Resampling.LANCZOS));Y,X=np.mgrid[:427,:640]
weights=[(270,86,6),(367,85,6),(235,165,9),(411,160,8),(436,213,7),(527,247,6),(479,269,6),(581,313,7),(529,362,6),(491,389,9),(80,340,8),(129,377,10),(145,273,6),(112,244,6),(259,149,4)]
def depth(x,y):
 side=(x-320)/300
 return 4+31*side**2+7*side+7*np.sin((y-35)/56)*np.minimum(abs(side)*1.6,1)-16*np.exp(-((x-320)/41)**2)
if __name__=='__main__':
 lum=ref.max(2);mask=lum>13
 # Keep the illustrated apertures open. The low threshold retains beaded edges and fine chain links.
 for x,y,r in weights:mask[((X-x)/(r+1.7))**2+((Y-y)/(r*1.8))**2<1]=False
 cc,n=nd.label(mask);sizes=np.bincount(cc.ravel());mask=np.isin(cc,np.flatnonzero(sizes[1:]>6)+1)
 cc,n=nd.label(~mask);sizes=np.bincount(cc.ravel());mask|=sizes[cc]<6
 dist=nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask);step=1.10;xs=np.arange(-2,644,step);ys=np.arange(-2,431,step);y,x=np.meshgrid(ys,xs,indexing='ij')
 D=nd.map_coordinates(dist,[y,x],order=1,mode='constant',cval=-3);c=depth(x,y)
 thick=.64+np.sqrt(np.maximum(D,0))*(2.27+.80*np.exp(-((x-320)/40)**2));zs=np.arange(np.floor((c-thick).min()-2),np.ceil((c+thick).max()+3),1.45)
 f=np.minimum(D[:,:,None],(thick[:,:,None]-abs(zs[None,None,:]-c[:,:,None]))*.87)
 v,t,_,_=marching_cubes(f.astype('f'),0,allow_degenerate=False);np.savez_compressed(out/'hulls.npz',points=np.column_stack((-2+v[:,1]*step,-2+v[:,0]*step,zs[0]+1.45*v[:,2])),faces=t);print('Fleet source-shaped hull, mast, spars and ornament geometry',len(v),len(t))
