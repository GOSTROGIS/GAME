"""Reconstruct Choirmaster geometry from its five disconnected painted forms and their open silhouettes."""
from pathlib import Path
import numpy as np,json
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent;g=w/'GAME';out=w/'polished-renders/choirmaster_without_lungs';out.mkdir(parents=True,exist_ok=True)
r=next(r for r in json.loads((g/'assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/choirmaster_without_lungs')
source=g/r['concept'];ref=np.asarray(Image.open(source).convert('RGB').resize((480,720),Image.Resampling.LANCZOS),dtype='f')
yy,xx=np.mgrid[:720,:480];lumin=ref.max(2)
mask=nd.binary_closing(lumin>10,iterations=1)
# Excise the airborne section of the baton and the exposed lower length in front of the mouth.
# The rebuilt brass baton overlaps the palm and extends above it.
mask[(xx>315)&(yy<149)&(yy<584-1.37*xx+9)]=False
mask[(yy<136)&(xx>306)]=False
label,num=nd.label(mask);counts=np.bincount(label.ravel());ids=sorted(np.flatnonzero(counts[1:]>500)+1,key=lambda j:-counts[j])
assert len(ids)==5,(len(ids),counts[ids])
ids=[ids[0],*sorted(ids[1:],key=lambda j:np.where(label==j)[0].mean())]
step=1.65
for k,idx in enumerate(ids):
 region=label==idx
 # Fill tiny speckles; the large central opening, mouths and spaces around each crescent remain open.
 bg,n=nd.label(~region);sizes=np.bincount(bg.ravel())
 region|=(sizes[bg]<15)
 dist=nd.distance_transform_edt(region)-nd.distance_transform_edt(~region)
 ys,xs=np.where(region);xmin,xmax=xs.min()-3,xs.max()+3;ymin,ymax=ys.min()-3,ys.max()+3
 x=np.arange(xmin,xmax+step,step);y=np.arange(ymin,ymax+step,step);Y,X=np.meshgrid(y,x,indexing='ij')
 D=nd.map_coordinates(dist,[Y,X],order=1,mode='nearest')
 if k:
  phase=k*1.3
  C=[0,-15,17,5,-24][k]+.27*(X-xs.mean())+.18*(Y-ys.mean())+5*np.sin((Y-ys.min())/28+phase)
  thick=np.sqrt(np.maximum(D,0))*2.7+.75
 else:
  # Twist the far tail away from the leaning voice and the raised front sleeve.
  C=8*np.sin((Y-150)/86)+9*np.sin((X+Y*.24)/52)+.20*(X-232)
  C+=27*np.exp(-((X-385)/63)**2-((Y-406)/180)**2)
  C-=27*np.exp(-((X-316)/56)**2-((Y-189)/110)**2)
  C-=13*np.exp(-((X-248)/53)**2-((Y-160)/83)**2)
  plate=np.exp(-((X-401)/45)**2-((Y-449)/148)**2)
  thick=.95+np.sqrt(np.maximum(D,0))*(2.48+1.15*plate)
 Z=np.arange(np.floor((C-thick).min()-4),np.ceil((C+thick).max()+4),1.8)
 field=np.minimum(D[:,:,None],(thick[:,:,None]-np.abs(Z[None,None,:]-C[:,:,None]))*.88)
 verts,tris,_,_=marching_cubes(np.ascontiguousarray(field.astype('f')),level=0,allow_degenerate=False)
 pts=np.array([xmin+verts[:,1]*step,ymin+verts[:,0]*step,Z[0]+verts[:,2]*1.8]).T
 np.savez_compressed(out/('form-'+str(k)+'.npz'),points=pts,faces=tris.astype(np.int32))
 print(k,len(pts),'vertices;',len(tris),'triangles')
# The image is a texture. It is applied to curved, two-sided volumes with distinct depth fields.
rgba=np.ones((720,480,4),dtype='uint8')*255
rgba[:,:,:3]=np.minimum(255,ref*1.28+np.array([4,2,5])).astype('uint8')
# The thin body is tattered cloth/smoke; keep bronze bosses, mouth openings and conductor hand opaque.
alpha=np.clip(.51+.49*(lumin-10)/42,.50,1)
hard=(xx>357)&(yy>290)&(yy<615) | ((yy<278)&(xx<295)&(xx>188)) | ((xx>293)&(yy<186)) | (xx<120)
alpha[hard]=np.maximum(alpha[hard],.84)
rgba[:,:,3]=(alpha*255).astype('uint8')
native=Image.open(source).convert('RGB')
full=np.asarray(native,dtype='f')
result=Image.fromarray(np.minimum(255,full*1.28+np.array([4,2,5])).astype('uint8'))
result.putalpha(Image.fromarray(rgba[:,:,3]).resize(native.size,Image.Resampling.LANCZOS))
result.save(out/'spectral-paint.png')
