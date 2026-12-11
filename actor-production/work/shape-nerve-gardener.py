"""Recover the Gardener's bark body and root brushes from the canonical portrait."""
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent
r=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/nerve_gardener')
out=w/'polished-renders/nerve_gardener';out.mkdir(exist_ok=True,parents=True)
source=Image.open(w/'GAME'/r['concept']).convert('RGB')
ref=np.asarray(source.resize((400,600),Image.Resampling.LANCZOS));lum=ref.max(2)
polygons=[
 [(146,80),(226,77),(235,119),(216,131),(221,146),(241,169),(246,195),(251,220),(268,242),(290,258),(302,278),(295,289),(276,273),(265,266),(277,298),(272,309),(263,279),(255,271),(255,304),(249,312),(251,267),(226,280),(222,274),(244,249),(239,221),(224,198),(226,239),(242,278),(247,322),(236,359),(212,391),(199,391),(176,348),(164,327),(169,265),(168,221),(161,224),(151,245),(145,255),(161,267),(160,276),(145,264),(141,286),(135,293),(136,264),(119,290),(113,288),(125,264),(103,280),(100,273),(124,249),(138,235),(152,203),(165,181),(168,160),(167,132),(154,112)],
 [(163,370),(177,385),(166,405),(142,425),(110,445),(87,478),(63,510),(45,508),(63,455),(87,429),(115,412),(145,400)],
 [(207,403),(221,396),(236,410),(267,447),(294,469),(316,519),(304,540),(273,510),(250,475),(221,444),(212,426)]]
select=Image.new('L',(400,600));draw=ImageDraw.Draw(select)
for poly in polygons:draw.polygon(poly,fill=255)
mask=(np.array(select)>0)&(lum>9)
labels,n=nd.label(mask);sizes=np.bincount(labels.ravel());mask&=sizes[labels]>4
Y,X=np.mgrid[:600,:400];dist=nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask)
# Extend edge texels around the volume and bevel rather than baking a dark outline.
orig=np.array(source);near=nd.distance_transform_edt(orig.max(2)<11,return_distances=False,return_indices=True)
Image.fromarray(orig[tuple(near)]).save(out/'bark-paint.png')
y,x=np.mgrid[72:543:1.25,40:320:1.25];D=nd.map_coordinates(dist,[y,x],order=1)
center=7*np.sin((y-102)/56)+7*np.sin((x-183)/30)-17*np.exp(-((y-258)/32)**2)-9*np.exp(-((y-120)/25)**2)+np.where(y>390,8*np.sin((x-185)/42),0)
thick=.6+np.sqrt(np.maximum(D,0))*(3.0+1.4*np.exp(-((y-212)/94)**2))
z=np.arange(-50,51,1.8);field=np.minimum(D[:,:,None],thick[:,:,None]-abs(z[None,None,:]-center[:,:,None]))
v,f,_,_=marching_cubes(field.astype('f'),level=.03,allow_degenerate=False)
np.savez_compressed(out/'body.npz',points=np.column_stack([40+v[:,1]*1.25,72+v[:,0]*1.25,-50+v[:,2]*1.8]),faces=f)
