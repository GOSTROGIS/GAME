"""Build calibrated three-dimensional heel-bone shells and reusable enamel grain from source art."""
from pathlib import Path
import sys,json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent;slug=sys.argv[1];out=w/'polished-renders'/slug;out.mkdir(parents=True,exist_ok=True)
r=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/'+slug)
W,H=(480,320) if slug=='heel_crab' else (320,480)
im=Image.open(w/'GAME'/r['concept']).convert('RGB').resize((W*2,H*2),Image.Resampling.LANCZOS)
rgb=np.asarray(im)
if slug=='heel_crab':
    polys={'heel.right':[(170,159),(177,136),(190,124),(208,119),(224,126),(241,133),(256,148),(261,165),(268,183),(277,198),(282,211),(273,225),(256,231),(227,225),(202,212),(184,196),(170,177)],
           'heel.left':[(237,132),(255,127),(270,118),(278,118),(290,134),(311,145),(325,155),(334,173),(330,193),(316,213),(305,222),(290,214),(281,195),(269,183),(262,161),(249,145)]}
    for name,poly in polys.items():
        mask=Image.new('L',(W*2,H*2));ImageDraw.Draw(mask).polygon([(x*2,y*2) for x,y in poly],fill=1)
        m=(np.asarray(mask)>0)&(rgb.max(2)>11);m=ndimage.binary_closing(m,iterations=3);m=ndimage.binary_fill_holes(m)
        d=(ndimage.distance_transform_edt(m)-ndimage.distance_transform_edt(~m))/2
        yy,xx=np.where(m);xs=np.arange(xx.min()/2-2,xx.max()/2+3,.89);ys=np.arange(yy.min()/2-2,yy.max()/2+3,.89)
        y,x=np.meshgrid(ys,xs,indexing='ij');sd=ndimage.map_coordinates(d,[y*2,x*2],order=1)
        ridge=-9-4*np.cos(y/20)+(.13 if name.endswith('right') else -.13)*(x-255)
        bump=1.1+4.5*np.sqrt(np.maximum(sd,0))
        zs=np.arange(-46,35,1.10);field=np.minimum(sd[:,:,None],bump[:,:,None]-abs(ridge[:,:,None]-zs))
        v,f,_,_=marching_cubes(field.astype('float32'),0,allow_degenerate=False)
        np.savez_compressed(out/(name+'.npz'),v=np.column_stack([xs[0]+v[:,1]*.89,ys[0]+v[:,0]*.89,zs[0]+v[:,2]*1.1]),f=f[:,::-1])
# Bake a small tonal enamel swatch showing the illustration's weathering without lighting the mesh from one view.
Y,X=np.mgrid[:256,:256];rng=np.random.default_rng(21);noise=rng.normal(size=X.shape)
coarse=ndimage.gaussian_filter(noise,7,mode='wrap');coarse/=coarse.std()
fine=ndimage.gaussian_filter(noise,1,mode='wrap');fine/=fine.std()
if slug=='heel_crab':cx,cy=219,163
else:cx,cy=154,76
u=(cx+2.5*np.sin(X*2*np.pi/256)+2.*np.cos(Y*4*np.pi/256)+coarse*.65)*2
v=(cy+2.7*np.cos(Y*2*np.pi/256)+1.1*np.sin(X*6*np.pi/256)+fine*.30)*2
swatch=np.stack([ndimage.map_coordinates(rgb[:,:,i].astype(float),[v,u],order=1) for i in range(3)],axis=2)
s=np.clip(swatch*.65+np.array([34,30,23])+(fine*4+coarse*5)[:,:,None],24,200)
Image.fromarray(s.astype('uint8')).save(out/'enamel-grain.png')
