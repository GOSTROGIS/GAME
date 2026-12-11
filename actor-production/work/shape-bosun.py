from pathlib import Path
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from skimage.measure import marching_cubes
import numpy as np
w=Path(__file__).resolve().parent;out=w/'polished-renders/quarantine_bosun';out.mkdir(exist_ok=True,parents=True);native=Image.open(w/'GAME/assets/bestiary/forms/anchored-quarantine/quarantine-bosun-v1.png').convert('RGB');W,H=453,680;ref=native.resize((W,H),Image.Resampling.LANCZOS);Y,X=np.mgrid[:H,:W]
maskimg=Image.new('L',(W,H));dr=ImageDraw.Draw(maskimg)
def poly(points):dr.polygon(points,fill=255)
poly([(242,28),(249,48),(261,53),(277,100),(294,122),(307,142),(332,152),(350,178),(364,214),(372,242),(346,255),(333,230),(318,202),(302,195),(305,242),(299,275),(288,324),(303,357),(319,393),(314,433),(305,457),(308,492),(315,541),(299,557),(289,560),(284,582),(268,598),(247,600),(247,588),(259,562),(252,535),(245,507),(243,483),(239,465),(227,502),(218,521),(207,546),(193,565),(190,592),(177,629),(160,642),(129,644),(133,625),(150,599),(165,572),(173,555),(178,527),(180,504),(178,477),(168,447),(165,425),(170,399),(180,363),(192,331),(192,294),(185,272),(181,242),(182,218),(169,225),(153,243),(135,249),(117,247),(105,244),(93,244),(82,234),(83,214),(95,202),(108,201),(118,215),(134,218),(145,212),(155,193),(170,177),(190,159),(201,148),(205,126),(209,101),(211,83),(222,53),(238,48)])
poly([(346,234),(364,231),(377,250),(380,285),(384,314),(382,336),(374,353),(359,354),(351,347),(350,334),(359,316),(361,295),(356,269)])
poly([(285,336),(304,331),(316,356),(332,378),(337,400),(341,427),(344,449),(347,460),(342,481),(337,478),(337,458),(332,481),(329,478),(331,458),(324,477),(322,474),(325,455),(317,467),(315,462),(322,445),(324,428),(318,409),(313,397),(302,380),(291,370)])
mask=np.asarray(maskimg)>0;lum=np.asarray(ref).max(2);mask&=((lum>4)|((X>185)&(X<290)&(Y>198)&(Y<372)));cc,_=nd.label(~mask);sizes=np.bincount(cc.ravel());mask|=sizes[cc]<13
def center(x,y):return .09*(x-242)+4*np.sin((y-20)/90)+16*np.exp(-((x-275)/29)**2-((y-537)/70)**2)-12*np.exp(-((x-169)/34)**2-((y-604)/70)**2)
df=nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask);step=1.63;xs=np.arange(80,389,step);ys=np.arange(25,650,step);y,x=np.meshgrid(ys,xs,indexing='ij');D=nd.map_coordinates(df,[y,x],order=1);c=center(x,y);th=.9+np.sqrt(np.maximum(D,0))*(3.8+1.35*np.exp(-((y-263)/195)**2));zs=np.arange(np.floor((c-th).min()-3),np.ceil((c+th).max()+3),1.55)
f=np.minimum(D[:,:,None],(th[:,:,None]-np.abs(zs[None,None,:]-c[:,:,None]))*.85);v,t,_,_=marching_cubes(f.astype('f'),0,allow_degenerate=False);np.savez_compressed(out/'body.npz',v=np.column_stack((xs[0]+v[:,1]*step,ys[0]+v[:,0]*step,zs[0]+1.55*v[:,2])),t=t)
# Reconstruct the coat hidden underneath the wheel from the suited figure's own lower lames.
rgb=np.asarray(native,dtype=np.uint8);h,wid=rgb.shape[:2];yy,xx=np.mgrid[:h,:wid];y=(yy+.5)*H/h;x=(xx+.5)*W/wid
palette=np.array(native);sx=np.clip((202+(x-194)*.59+5*np.sin(y/19))*wid/W,0,wid-1).astype(int);sy=np.clip((374+np.mod(y-209,53))*h/H,0,h-1).astype(int);ell=(((x-245)/76)**2+((y-290)/84)**2)**.5
blend=np.clip((1.05-ell)/.15,0,1);blend*=np.clip((y-199)/21,0,1);blend*=np.clip((x-177)/14,0,1)*np.clip((310-x)/10,0,1)
rgb=np.uint8(rgb*(1-blend[:,:,None])+palette[sy,sx]*blend[:,:,None]);Image.fromarray(rgb).save(out/'suit.png');print(len(v),'body vertices prepared')
