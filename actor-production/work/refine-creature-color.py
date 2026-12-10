"""Transfer visible markings from the registered concept onto a draft mesh."""
import sys
from pathlib import Path
import trimesh
import numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter

source, reference, dest = map(Path,sys.argv[1:])
scene=trimesh.load(source)
mesh=next(iter(scene.geometry.values()))
with Image.open(reference) as plate:
    image=np.asarray(plate.convert('RGBA'))
ys,xs=np.where(image[:,:,3]>127)
p=mesh.vertices
xy=(p[:,:2]-p[:,:2].min(0))/np.ptp(p[:,:2],axis=0)
x=np.rint(xs.min()+xy[:,0]*np.ptp(xs)).astype(int)
y=np.rint(ys.max()-xy[:,1]*np.ptp(ys)).astype(int)
# Retain reconstructed colour on the back, inside folds and past the silhouette.
cell=np.rint(xy*255).astype(int)
depth=np.full((256,256),-np.inf)
np.maximum.at(depth,(cell[:,1],cell[:,0]),p[:,2])
near=maximum_filter(depth,size=3)[cell[:,1],cell[:,0]]-p[:,2]
visibility=np.clip(1-near/(.09*np.ptp(p[:,2])),0,1)
weight=(np.clip(mesh.vertex_normals[:,2]*2,0,1)*visibility*image[y,x,3]/255)[:,None]
rgb=(1-weight)*mesh.visual.vertex_colors[:,:3]/255+weight*image[y,x,:3]/255
# glTF COLOR_0 is linear. Both the reconstruction and the plate supply sRGB.
linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
mesh.visual.vertex_colors=np.c_[np.rint(linear*255),np.full(len(p),255)].astype(np.uint8)
scene.export(dest)
