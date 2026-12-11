"""Recover Ilar's continuous concave silhouette, particularly the split below the hips."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.interpolate import splprep,splev
from scipy import ndimage as nd
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent;d=w/'polished-renders/ilar_rook_unhoused_shadow';d.mkdir(exist_ok=True)
# The figure is separate from the door. Fingers and toes have their own tapered solids.
outline=[(237,52),(246,54),(252,65),(254,79),(250,94),(244,106),(243,116),(248,124),(259,129),(271,132),(277,137),(285,163),(299,196),(317,224),(332,248),(335,259),(331,263),(325,250),(310,232),(292,211),(282,196),(271,169),(267,157),(266,186),(265,219),(264,252),(264,299),(265,342),(265,390),(266,424),(267,435),(259,437),(254,432),(253,417),(253,373),(251,338),(250,304),(247,281),(243,265),(238,258),(234,259),(230,269),(226,288),(222,323),(218,369),(215,415),(214,435),(206,438),(203,434),(205,421),(206,379),(206,332),(206,291),(206,250),(204,214),(203,175),(201,153),(190,177),(178,207),(161,230),(147,252),(142,259),(139,255),(142,245),(155,225),(171,201),(182,171),(192,143),(197,132),(208,129),(222,124),(229,118),(231,108),(227,97),(222,85),(221,72),(223,61),(229,54)]
a=np.array(outline);spline,t=splprep(a.T,s=1.1,per=1);boundary=np.array(splev(np.linspace(0,1,900),spline)).T
canvas=Image.new('L',(480,480));ImageDraw.Draw(canvas).polygon([tuple(v) for v in boundary],fill=255);mask=np.asarray(canvas)>0
dist=nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask);Y,X=np.mgrid[47:443:1.35,132:341:1.35];D=nd.map_coordinates(dist,[Y,X],order=1)
center=1.7*np.sin((Y-130)/72)+.9*np.cos((X-237)/30)-3*np.exp(-((Y-76)/40)**2)
thickness=.5+np.sqrt(np.maximum(D,0))*(1.36+.8*np.exp(-((Y-87)/38)**2))
Z=np.arange(-18,19,.97);vol=np.minimum(D[:,:,None],thickness[:,:,None]-abs(Z[None,None,:]-center[:,:,None]))
v,f,_,_=marching_cubes(vol.astype('f'),level=.04,allow_degenerate=False)
np.savez_compressed(d/'continuous-body.npz',points=np.column_stack((132+v[:,1]*1.35,47+v[:,0]*1.35,Z[0]+.97*v[:,2])),faces=f)
