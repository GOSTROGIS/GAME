from pathlib import Path
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline
from skimage.measure import marching_cubes
import numpy as np
w=Path(__file__).resolve().parent;out=w/'polished-renders/breathless_note';out.mkdir(exist_ok=True,parents=True)
source=w/'GAME/assets/bestiary/forms/echo-choir/breathless-note-v2.png';native=Image.open(source).convert('RGB')
img=np.asarray(native.resize((427,640),Image.Resampling.LANCZOS),dtype=float);Y,X=np.mgrid[:640,:427]
bg=np.median(np.concatenate([img[:,:82],img[:,365:]],1),axis=1);signal=(img-bg[:,None,:]).max(2)
left=[(166,239),(171,254),(171,269),(167,287),(168,304),(173,324),(174,342),(173,358),(175,381),(179,400),(183,418),(189,434)]
right=[(166,239),(181,257),(199,273),(210,288),(216,306),(220,322),(226,337),(224,355),(218,374),(214,388),(207,399),(199,409),(189,434)]
def curve(path):
 p=np.asarray(path);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CubicSpline(s,p)(np.linspace(0,s[-1],90))
paths=[curve(p) for p in [left,right]]
def shape(path,fill=False,width=1):
 a=Image.new('L',(427,640));d=ImageDraw.Draw(a);p=[tuple(z) for z in path];d.polygon(p,fill=255) if fill else d.line(p,fill=255,width=width);return np.asarray(a)>0
lip=shape(np.vstack((paths[0],paths[1][::-1])),True)
reserve=shape(paths[0],width=8)|shape(paths[1],width=9)
highgap=shape([(190,123),(202,108),(219,112),(231,127),(235,147),(226,167),(219,181),(213,203),(211,225),(218,248),(228,260),(221,265),(205,259),(185,240),(173,217),(172,198),(178,176),(187,154)],True)
mask=(signal>8.2)&~lip&~reserve&~highgap
cc,_=nd.label(mask);sizes=np.bincount(cc.ravel());mask=np.isin(cc,np.flatnonzero(sizes[1:]>5)+1)
cc,_=nd.label(~mask);sizes=np.bincount(cc.ravel());mask|=sizes[cc]<6
def center(x,y):
 return 7*np.sin((y-20)/66)+.25*(x-190)+10*np.sin((x-152)/31)*np.sin((y-20)/75)-12*np.exp(-((x-289)/35)**2-((y-291)/44)**2)+12*np.exp(-((x-232)/35)**2-((y-562)/47)**2)
d=nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask);step=1.28;xs=np.arange(85,349,step);ys=np.arange(23,614,step);y,x=np.meshgrid(ys,xs,indexing='ij');D=nd.map_coordinates(d,[y,x],order=1);c=center(x,y)
th=.72+np.sqrt(np.maximum(D,0))*(1.7+2.2*np.sum([np.exp(-((x-px)/16)**2-((y-py)/20)**2) for px,py in [(105,185),(240,99),(288,288),(312,425),(145,409),(130,271),(242,484),(172,518),(159,66)]],axis=0))
zs=np.arange(np.floor((c-th).min()-4),np.ceil((c+th).max()+3),1.4);f=np.minimum(D[:,:,None],(th[:,:,None]-abs(zs[None,None,:]-c[:,:,None]))*.82);v,t,_,_=marching_cubes(f.astype('f'),0,allow_degenerate=False);np.savez_compressed(out/'body.npz',v=np.column_stack((xs[0]+v[:,1]*step,ys[0]+v[:,0]*step,zs[0]+v[:,2]*1.4)),t=t,left=paths[0],right=paths[1])
rgba=np.asarray(native,dtype=float);outimg=Image.fromarray(np.uint8(np.clip((rgba-5)*1.22+np.array([4,2,6]),0,255)));alpha=np.clip(.41+(signal-8)/60,.36,1);outimg.putalpha(Image.fromarray(np.uint8(255*alpha)).resize(native.size,Image.Resampling.LANCZOS));outimg.save(out/'membrane.png');print('Perforated spectral mantle and separate lip contours',len(v),len(t))
