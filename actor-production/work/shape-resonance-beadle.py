"""Extract the Beadle's individual sickle-shaped voices and dark resonators from its concept."""
from pathlib import Path
import numpy as np,json
from scipy import ndimage as nd
from skimage.measure import marching_cubes
from PIL import Image
w=Path(__file__).resolve().parent;g=w/'GAME';out=w/'polished-renders/resonance_beadle';out.mkdir(parents=True,exist_ok=True)
r=next(r for r in json.loads((g/'assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/resonance_beadle');src=g/r['concept']
im=Image.open(src).convert('RGB');ref=np.array(im.resize((493,740),Image.Resampling.LANCZOS));lumin=ref.max(2);Y,X=np.mgrid[:740,:493];mask=lumin>18
lines=[
 [(177,148,5),(181,119,10),(195,93,12),(218,77,13),(246,73,12),(273,80,13),(294,94,12),(307,118,10),(314,148,5)],
 [(112,166,3),(139,158,8),(163,164,12),(183,181,13),(191,202,13),(186,224,12),(168,252,7)],
 [(108,219,2),(80,225,10),(58,243,12),(42,268,10),(38,291,9),(44,324,5)],
 [(378,142,3),(397,151,8),(408,168,10),(417,190,9),(415,212,8),(404,236,8),(393,250,3)],
 [(352,297,5),(375,300,9),(394,316,17),(424,336,19),(450,356,10),(457,381,12),(451,406,11),(435,431,10),(405,447,5)],
 [(379,444,5),(386,467,10),(389,489,9),(383,511,9),(371,537,11),(357,558,4)],
 [(285,493,5),(303,497,11),(317,511,12),(322,530,12),(312,549,12),(293,564,12),(270,571,10),(250,564,9),(246,548,4)],
 [(277,629,4),(293,627,7),(306,622,8),(318,605,4)],
 [(162,615,4),(180,622,7),(203,626,8),(222,619,9),(242,606,9),(254,586,10),(259,561,7)],
 [(91,523,3),(88,544,7),(93,567,9),(109,584,11),(135,596,5)],
 [(63,362,5),(43,377,9),(29,398,10),(27,425,12),(37,450,13),(56,473,13),(81,488,8),(98,493,2)],
 [(341,180,4),(352,202,8),(353,233,10),(344,260,12),(327,282,12),(304,293,10),(285,290,5)]]
# Hollow bell-like voices mounted behind the key barrel.
ovals=[(247,183,37,29),(194,264,30,26),(305,246,31,32),(167,439,31,29),(286,429,32,26)]
infos=[]
def emit(region,key,depth,tiltX,tiltY):
 cleaned=nd.binary_closing(region,iterations=1)
 labels,count=nd.label(cleaned);sizes=np.bincount(labels.ravel());cleaned=np.isin(labels,np.flatnonzero(sizes[1:]>4)+1)
 bg,_=nd.label(~cleaned);sizes=np.bincount(bg.ravel());cleaned|=(sizes[bg]<10)
 yy,xx=np.where(cleaned);assert len(xx)>70,key
 cx=xx.mean();cy=yy.mean();dst=nd.distance_transform_edt(cleaned)-nd.distance_transform_edt(~cleaned)
 step=1.45;x0=xx.min()-3;y0=yy.min()-3;ys=np.arange(y0,yy.max()+4,step);xs=np.arange(x0,xx.max()+4,step);y,x=np.meshgrid(ys,xs,indexing='ij')
 d=nd.map_coordinates(dst,[y,x],order=1,mode='nearest');c=depth+tiltX*(x-cx)+tiltY*(y-cy)+2.8*np.sin((y-cy)/27)
 thick=.85+np.sqrt(np.maximum(d,0))*2.8;zg=np.arange(np.floor((c-thick).min()-3),np.ceil((c+thick).max()+3),1.5)
 f=np.minimum(d[:,:,None],(thick[:,:,None]-np.abs(zg[None,None,:]-c[:,:,None]))*.83)
 v,tri,_,_=marching_cubes(f.astype('f'),0,allow_degenerate=False);pts=np.column_stack((x0+v[:,1]*step,y0+v[:,0]*step,zg[0]+v[:,2]*1.5))
 np.savez_compressed(out/(key+'.npz'),points=pts,faces=tri.astype('int32'));infos.append(dict(name=key,center=[cx,cy,depth]))
for index,line in enumerate(lines):
 region=np.zeros(mask.shape,bool)
 for a,b in zip(line,line[1:]):
  x,y,ra=a;xb,yb,rb=b;dx=xb-x;dy=yb-y;t=np.clip(((X-x)*dx+(Y-y)*dy)/(dx*dx+dy*dy),0,1)
  region|=(X-x-t*dx)**2+(Y-y-t*dy)**2<(ra+(rb-ra)*t)**2
 if index==4:region&=~((X<408)&(Y<340)&(lumin<80) | (X>300)&(abs(Y-(365-(X-296)*62/135))<9))
 emit(region&mask,'moon.'+str(index+1),[3,11,30,-18,26,-15,10,-12,30,3,-20,6][index],.12*(-1)**index,.21*np.cos(index))
for i,(cx,cy,rx,ry) in enumerate(ovals):
 rr=np.sqrt(((X-cx)/rx)**2+((Y-cy)/ry)**2)
 emit((rr>.72)&(rr<1.27)&mask,'bell.'+str(i+1),[2,11,8,8,6][i],-.16,.13)
(out/'beadle-forms.json').write_text(json.dumps(infos))
print('Twelve independent crescents and five hollow resonators reconstructed')

