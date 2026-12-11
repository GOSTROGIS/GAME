"""Digitized portrait relief for Ilyen. Coordinates refer to the local 340 x 374 head study made from the native 1024 px illustration."""
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
from scipy.interpolate import RBFInterpolator
from PIL import ImageDraw
class Mask:
 def __init__(self,polygon):self.polygon=polygon
 def contains_points(self,points,radius=0):
  x,y=np.asarray(points).T;inside=np.zeros(len(x),bool)
  for a,b in zip(self.polygon,np.roll(self.polygon,-1,axis=0)):
   if a[1]!=b[1]:inside^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
  return inside
from PIL import Image
w=Path(__file__).resolve().parent
# Ordered boundary from near temple around the forehead, cheek, pointed chin and left jaw. Negative depth projects toward the camera.
rim=[(138,157,8),(148,130,0),(168,111,-8),(186,97,-14),(207,90,-17),(228,89,-15),(245,96,-10),(258,110,-7),(266,132,-8),(274,146,-8),(276,167,-7),(279,183,-10),(278,199,-8),(271,219,-8),(266,237,-9),(259,255,-12),(247,271,-16),(227,282,-19),(205,281,-18),(186,273,-13),(167,259,-4),(154,243,3),(146,225,8),(141,205,11),(138,184,12)]
anchors=[(153,170,3),(162,145,-9),(188,116,-23),(208,110,-27),(237,107,-24),(251,119,-19),
 (176,148,-22),(183,137,-29),(194,131,-34),(207,130,-35),(218,137,-32),(223,145,-28),(183,159,-24),(191,153,-30),(202,152,-33),(214,155,-30),(220,160,-27),(192,163,-28),(202,165,-29),(214,164,-28),
 (247,142,-31),(254,137,-30),(263,139,-25),(272,148,-18),(247,160,-26),(252,155,-30),(260,156,-29),(269,161,-22),(264,165,-23),(254,166,-26),
 (230,145,-30),(233,154,-34),(237,165,-40),(240,177,-47),(246,187,-56),(251,191,-54),(244,196,-49),(238,200,-43),(230,193,-44),(224,194,-40),(231,199,-42),(254,195,-46),(261,195,-40),(258,200,-39),
 (173,174,-18),(185,184,-31),(198,182,-33),(210,178,-34),(216,193,-32),(206,200,-28),(187,202,-24),(175,217,-14),(199,217,-25),(214,211,-30),(233,209,-36),(246,211,-39),(257,209,-33),(266,203,-27),
 (218,231,-30),(225,226,-36),(232,224,-39),(239,225,-39),(245,222,-40),(251,223,-38),(259,227,-32),(262,230,-28),(255,231,-34),(246,231,-36),(237,231,-37),(226,232,-33),(222,234,-32),(233,238,-38),(244,239,-39),(253,237,-36),(259,233,-32),
 (224,247,-30),(238,249,-34),(249,247,-31),(240,258,-39),(228,263,-37),(211,258,-29),(195,249,-20),(182,235,-17),(156,211,1)]
land=np.array(rim+anchors,float);interp=RBFInterpolator(land[:,:2],land[:,2],kernel='thin_plate_spline',smoothing=.15)
gx,gy=np.meshgrid(np.arange(139,280,3.5),np.arange(89,282,3.5));q=np.column_stack((gx.ravel(),gy.ravel()));mask=Mask(np.array(rim)[:,:2]);p=np.unique(np.vstack((land[:,:2],q[mask.contains_points(q)])),axis=0);tri=Delaunay(p).simplices;tri=tri[mask.contains_points(p[tri].mean(axis=1),radius=.01)]
from scipy.ndimage import gaussian_filter,map_coordinates
yyg,xxg=np.indices((374,340));cz=interp(np.column_stack((xxg.ravel(),yyg.ravel()))).reshape(374,340);cz=gaussian_filter(cz,3.6)
# Soften solver overshoot across the orbit and nasolabial hollow, while retaining the measured nose-tip projection.
z=map_coordinates(cz,[p[:,1],p[:,0]],order=1);np.savez(w/'ilyen-likeness.npz',xy=p,z=z,tri=tri,rim=np.array(rim),depth_map=cz)
# A matte, warm-brown diffuse study retains facial blush, brows and lips while compressing the hard silver highlights of the original render.
raw=Image.open(next((w/'GAME/assets/characters/npcs/charnel-households').glob('ilyen-doorborn-outer*.png')));sw,sh=raw.size
raw.crop((int(106*sw/320),0,int(185*sw/320),int(87*sh/480))).resize((340,374)).convert('RGB').save(w/'ilyen-face-study.jpg')
src=Image.open(w/'ilyen-face-study.jpg').convert('RGB');arr=np.array(src)/255.;v=arr@np.array([.2126,.7152,.0722]);from scipy.ndimage import gaussian_filter
micro=v-gaussian_filter(v,2.1);illum=np.clip(gaussian_filter(v,3.6),0,.49);base=.18+.37*illum+.12*np.tanh(micro*3)
rgb=np.stack((base*1.05,base*.69,base*.51),axis=2)
# Quiet dark-brown brows and mouth line, without baking a metallic reflection across cheeks or forehead.
for xa,ya,xb,yb,amount in [(178,127,225,146,.28),(246,132,274,150,.25),(218,223,262,237,.14)]:
 yy,xx=np.indices(v.shape);env=np.exp(-((xx-(xa+xb)*.5)/((xb-xa)*.55))**4-((yy-(ya+yb)*.5)/((yb-ya)*.45))**4);rgb*=1-(amount*env*(1-np.clip(v*2,0,.9)))[:,:,None]
yy,xx=np.indices(v.shape)
# Preserve the delegate's exact eyelid shape, iris size, nostrils and closed-mouth expression from the portrait.
# Suppress baked chrome highlights over skin; the studio supplies the light on the sculpted cheeks and brow.
base=.185+.21*np.minimum(.42,gaussian_filter(v,6))+.065*np.tanh(micro*2.4)
rgb=np.stack((base*1.12,base*.77,base*.63),axis=2)
for xc,yc,rx,ry,kind in [(201,157,22,10,'eye'),(261,160,14,8.3,'eye'),(201,137,25,8,'brow'),(259,141,17,8,'brow'),(239,232,23,10,'mouth'),(246,195,19,7,'nose')]:
 env=np.exp(-((xx-xc)/rx)**4-((yy-yc)/ry)**4)[:,:,None];detail=np.clip(v,0,.57)
 if kind=='eye':local=np.stack((.055+.90*detail,.042+.77*detail,.041+.69*detail),axis=2)
 elif kind=='mouth':local=np.stack((.135+.68*detail,.071+.50*detail,.076+.45*detail),axis=2)
 elif kind=='brow':local=np.stack((.070+.38*detail,.053+.29*detail,.044+.25*detail),axis=2)
 else:local=np.stack((.105+.49*detail,.071+.36*detail,.059+.30*detail),axis=2)
 rgb=(1-env)*rgb+env*local
Image.fromarray(np.uint8(np.clip(rgb,0,1)*255)).save(w/'ilyen-skin-albedo.png')
print('Fitted',len(p),'portrait vertices,',len(tri),'facial triangles')



