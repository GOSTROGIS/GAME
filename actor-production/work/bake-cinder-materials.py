"""Create a target-specific rear material atlas using the Mason's own painted steel and hide."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,json
w=Path(__file__).resolve().parent
r=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='origins/cinder_mason')
src=Image.open(w/'GAME'/r['concept']).convert('RGB').resize((906,1360),Image.Resampling.LANCZOS)
out=w/'polished-renders/cinder_mason';out.mkdir(exist_ok=True,parents=True)
N=1024
rng=np.random.default_rng(12)
def donor(box,factor=1):
 tile=src.crop(tuple(int(x*2) for x in box));tile=np.array(tile,dtype='f');tile=np.concatenate([tile,tile[:,::-1]],axis=1);tile=np.concatenate([tile,tile[::-1]],axis=0)
 yy,xx=np.mgrid[:N,:N];tx=(xx+6*np.sin(yy/33)+.085*yy).astype(int)%tile.shape[1];ty=(yy+9*np.sin(xx/49)-.08*xx).astype(int)%tile.shape[0]
 return np.clip((tile[ty,tx]*factor+2)+rng.normal(0,1.4,(N,N,1)),0,255).astype('uint8')
# The shader uses this atlas solely for side/reverse faces; the original paint stays on the front.
a=donor((196,173,244,210),.92)
def layer(box,factor,mask):
 global a
 b=donor(box,factor);a[mask]=b[mask]
yy,xx=np.mgrid[:N,:N];x=xx*480/N;y=yy*480/N
head=y<83
leather=(y>=185)&(y<294)
arm=((x<206)|(x>300))&(y>=108)&(y<251)
legs=(y>=294)&(y<395)
boot=y>=395
layer((223,68,235,80),.94,head)
hairline=65.0-4.0*np.abs((x-256)/18)+.8*np.sin(x*1.8)
hair=(head & (y<hairline))
rng=np.random.default_rng(9)
stubble=rng.normal(0,5.6,(N,N,1));hairshade=38+2.8*np.sin(x/8)+1.8*np.sin(y/7)+stubble[:,:,0]
a[hair]=np.clip(hairshade[hair,None]+np.array([4,3,2]),0,255).astype('uint8')
layer((161,313,199,372),.91,leather);layer((128,231,149,260),.9,arm)
layer((158,504,182,542),1,legs);layer((123,608,149,629),1,boot)
layer((207,287,224,307),.73,(y>185)&(y<202)&(x>205)&(x<307))
layer((111,336,124,351),.71,arm&(y>186))
layer((212,122,236,138),.86,(y>77)&(y<105))
# A split leather skirt, stitched apron panels, crisscross greave wraps and hand-rubbed edges.
im=Image.fromarray(a);dr=ImageDraw.Draw(im)
def path(coords,color,width):
 dr.line([(round(i*N/480),round(j*N/480)) for i,j in coords],fill=color,width=max(1,round(width*N/480)),joint='curve')
def seam(coords,wear=True):
 path(coords,(29,24,20),2.5)
 path([(x+1.25,y) for x,y in coords],(85,67,49),.63)
 if not wear:return
 for (x,y),(x1,y1) in zip(coords,coords[1:]):
  L=np.hypot(x1-x,y1-y)
  for t in np.arange(0,max(.01,1-2/max(L,1)),3.5/max(L,1)):
   t1=min(1,t+1.35/max(L,1));path([(x+(x1-x)*t+2.5,y+(y1-y)*t),(x+(x1-x)*t1+2.5,y+(y1-y)*t1)],(105,81,53),.46)
for x0,dx in [(218,-5),(242,-6),(266,1),(287,6),(301,8)]:
 seam([(x0,201),(x0+dx*.15,222),(x0+dx*.6,254),(x0+dx,287)])
for y0 in [194,199,284]:seam([(200,y0-2),(234,y0),(267,y0+1),(308,y0-2)])
for cx,width in [(222,16),(294,19)]:
 for k in range(6):
  yy0=328+k*11
  seam([(cx-width,yy0+4),(cx,yy0),(cx+width,yy0-7)],False)
for (x0,x1,start) in [(170,198,180),(308,339,178)]:
 for k in range(6):
  y0=start+k*8
  seam([(x0,y0+4),(x1,y0-6)],False)
im.save(out/'backplate-atlas.png')
