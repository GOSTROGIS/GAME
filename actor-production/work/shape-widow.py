from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent;out=w/'polished-renders/upstream_widow';out.mkdir(exist_ok=True,parents=True)
native=Image.open(w/'GAME/assets/bestiary/forms/black-sluice/upstream-widow-v2.png').convert('RGB')
ref=np.array(native.resize((427,640),Image.Resampling.LANCZOS));lum=ref.max(2);Y,X=np.mgrid[:640,:427]
def poly(coords):
 a=Image.new('L',(427,640));ImageDraw.Draw(a).polygon(coords,fill=255);return np.array(a)>0
core=poly([(186,95),(199,88),(210,91),(216,108),(213,148),(230,171),(242,192),(237,223),(232,255),(246,305),(248,356),(268,415),(311,478),(334,531),(312,552),(270,513),(226,447),(210,409),(196,393),(179,475),(174,525),(146,558),(135,550),(150,500),(154,446),(155,397),(151,364),(151,337),(157,304),(164,273),(159,245),(160,214),(166,193),(180,166),(185,142)])
# The three strongest robe folds preserve their opaque inner shadow. The airborne veil is extracted by brightness.
mask=nd.binary_closing((lum>17)|core,iterations=1);cc,_=nd.label(mask);sizes=np.bincount(cc.ravel());mask=np.isin(cc,np.flatnonzero(sizes[1:]>5)+1)
cc,_=nd.label(~mask);sizes=np.bincount(cc.ravel());mask|=sizes[cc]<10
def center(x,y):
 return .09*(x-201)+8*np.sin((y-70)/85)+15*np.sin((x-155)/22)*np.clip((y-274)/95,0,1)-7*np.exp(-((x-201)/28)**2-((y-111)/32)**2)
d=nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask);ys,xs=np.where(mask);step=1.3;xx=np.arange(xs.min()-3,xs.max()+4,step);yy=np.arange(ys.min()-3,ys.max()+4,step);y,x=np.meshgrid(yy,xx,indexing='ij');sd=nd.map_coordinates(d,[y,x],order=1);mid=center(x,y)
thick=.76+np.sqrt(np.maximum(sd,0))*(2.80+1.5*np.exp(-((x-195)/43)**2-((y-139)/91)**2))
zs=np.arange(np.floor((mid-thick).min()-3),np.ceil((mid+thick).max()+4),1.6);f=np.minimum(sd[:,:,None],(thick[:,:,None]-np.abs(zs[None,None,:]-mid[:,:,None]))*.85)
v,t,_,_=marching_cubes(f.astype('f'),0,allow_degenerate=False);np.savez_compressed(out/'body.npz',v=np.column_stack((xx[0]+v[:,1]*step,yy[0]+v[:,0]*step,zs[0]+v[:,2]*1.6)),t=t)
b=np.asarray(native,dtype=np.float32);img=Image.fromarray(np.uint8(np.minimum(255,b*1.16+np.array([2,2,3]))));alpha=np.clip(.45+.55*(lum.astype(float)-8)/49,.42,1);alpha[core]=1
img.putalpha(Image.fromarray(np.uint8(255*alpha)).resize(native.size,Image.Resampling.BILINEAR));img.save(out/'veil-paint.png');print('Widow silhouette, native veil transparency, volumetric folds:',len(t),'triangles')
