from pathlib import Path
import sys,json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent;actor=sys.argv[1];g=w/'GAME';row=next(x for x in json.loads((g/'assets/3d/actors/roster.json').read_text()) if x['key']=='bestiary/'+actor);out=w/'polished-renders'/actor;out.mkdir(exist_ok=True,parents=True)
moth=actor=='razorwing_moth';W,H=(399,600) if moth else (660,440);native=Image.open(g/row['concept']).convert('RGB');im=np.asarray(native.resize((W,H),Image.Resampling.LANCZOS));lum=im.max(2);bg=np.percentile(lum,5,axis=1);sig=lum.astype('f')-bg[:,None];Y,X=np.mgrid[:H,:W]
def poly(pts):
 m=Image.new('L',(W,H));ImageDraw.Draw(m).polygon(pts,fill=255);return np.asarray(m)>0
def form(n,region,cfn,scale,step=1.25):
 cc,_=nd.label(region);sizes=np.bincount(cc.ravel());region=np.isin(cc,np.flatnonzero(sizes[1:]>4)+1);cc,_=nd.label(~region);sizes=np.bincount(cc.ravel());region|=sizes[cc]<5
 yy,xx=np.where(region);assert len(xx)>60,n;d=nd.distance_transform_edt(region)-nd.distance_transform_edt(~region);xs=np.arange(xx.min()-3,xx.max()+4,step);ys=np.arange(yy.min()-3,yy.max()+4,step);y,x=np.meshgrid(ys,xs,indexing='ij');D=nd.map_coordinates(d,[y,x],order=1);c=cfn(x,y);th=.70+np.sqrt(np.maximum(D,0))*scale;zs=np.arange(np.floor((c-th).min()-3),np.ceil((c+th).max()+3),1.25)
 f=np.minimum(D[:,:,None],(th[:,:,None]-abs(zs[None,None,:]-c[:,:,None]))*.83);v,t,_,_=marching_cubes(f.astype('f'),0,allow_degenerate=False);np.savez_compressed(out/(n+'.npz'),v=np.column_stack((xs[0]+v[:,1]*step,ys[0]+v[:,0]*step,zs[0]+v[:,2]*1.25)),t=t)
if moth:
 wings={'L':[(145,18),(185,53),(185,62),(174,91),(159,141),(153,181),(154,212),(159,250),(171,275),(168,312),(149,347),(131,371),(114,343),(94,309),(84,263),(84,219),(91,177),(104,144),(120,108),(140,67),(152,43)],'R':[(186,57),(230,15),(224,44),(239,76),(261,108),(277,135),(288,163),(298,194),(305,240),(299,281),(287,311),(259,335),(228,355),(203,368),(188,348),(183,313),(188,272),(198,236),(210,193),(214,154),(211,121),(203,91)]}
 for side,p in wings.items():
  sg=1 if side=='R' else -1;region=poly(p)&((sig>5.5)|nd.binary_erosion(poly(p),iterations=3))
  form('sail.'+side,region,lambda x,y:sg*.25*(x-182)+.055*(343-y)+7*np.sin((y-19)/67)+sg*5+3*np.sin(x/25),.60,1.13)
 body=poly([(125,361),(132,349),(144,335),(151,325),(165,314),(183,306),(191,313),(194,337),(201,350),(215,354),(231,362),(266,370),(287,384),(309,406),(311,422),(286,419),(266,410),(245,399),(231,392),(210,391),(187,401),(178,412),(154,419),(138,407),(128,391)])
 form('thorax',body&((sig>6)|nd.binary_erosion(body,iterations=3)),lambda x,y:-14+.27*(x-154)+.10*(y-355)-5*np.exp(-((x-154)/18)**2-((y-381)/20)**2),3.5)
 alpha=np.clip(.22+.76*(sig.astype('f')-7)/82,.20,.97);a=Image.fromarray(np.uint8(alpha*255)).resize(native.size,Image.Resampling.LANCZOS);color=native.copy();color.putalpha(a);color.save(out/'sail.png')
else:
 parts={'ribcage':[(199,237),(209,203),(225,175),(240,163),(247,148),(275,147),(305,158),(336,173),(368,189),(388,190),(398,198),(406,220),(404,242),(388,267),(363,284),(324,296),(293,297),(266,283),(237,267)],'skull':[(146,166),(165,163),(182,162),(201,174),(207,195),(199,214),(187,228),(175,253),(164,247),(155,225),(146,207),(139,188)],'croup':[(362,193),(379,186),(399,191),(412,187),(428,197),(447,208),(458,228),(473,249),(492,258),(510,262),(533,264),(544,274),(541,293),(525,296),(504,280),(480,280),(457,278),(432,264),(409,251),(392,239)]}
 for n,p in parts.items():
  region=poly(p)&(sig>8)
  if n=='ribcage':
   # Preserve the intentional empty passages between the amber-sap vessel ribs.
   for pp in [[(255,185),(265,185),(252,211),(245,233),(242,221)],[(279,195),(288,186),(279,216),(272,248),(267,250)],[(316,204),(322,196),(315,225),(308,253),(301,252)],[(350,205),(356,207),(351,232),(344,254),(340,252)]]:region&=~poly(pp)
  form(n,region,lambda x,y:10+.06*(x-278)+7*np.sin((x-100)/60)+8*np.sin(y/34),3.32)
if not moth:
 fans={
 'antler.left':[(168,208),(146,190),(123,166),(105,131),(97,103),(92,74),(100,38),(111,30),(109,99),(116,125),(129,149),(130,127),(119,90),(128,85),(144,134),(143,115),(134,61),(137,43),(155,79),(159,61),(149,16),(155,6),(172,35),(180,12),(186,10),(185,36),(208,7),(213,16),(196,48),(216,39),(217,48),(195,76),(222,60),(221,70),(194,98),(188,126),(177,158),(180,178)],
 'antler.right':[(168,207),(173,165),(184,132),(202,97),(221,73),(248,51),(274,38),(309,34),(329,42),(304,54),(278,65),(257,78),(245,96),(266,81),(291,72),(332,54),(337,63),(307,80),(281,97),(270,107),(296,101),(328,92),(338,98),(320,110),(291,117),(268,128),(287,126),(303,135),(299,143),(271,141),(250,151),(234,155),(217,157),(204,168),(185,194),(178,209)]}
 for n,p in fans.items():
  form(n,poly(p)&(sig>6),lambda x,y:(15 if n.endswith('left') else -9)+.21*(x-170)+8*np.sin((198-y)/55)+4*np.sin(x/22),2.55,1.05)
print(actor,'geometry prepared')

