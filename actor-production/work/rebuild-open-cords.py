"""Reconstruct rounded rope cross-sections along the individual, open silhouettes of Exact Word creatures."""
from pathlib import Path
from scipy import ndimage as ndi
from skimage.morphology import medial_axis,remove_small_objects,remove_small_holes
from skimage.measure import marching_cubes
from PIL import Image
import trimesh,numpy as np,json,sys
w=Path(__file__).resolve().parent
roster=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())
for slug in sys.argv[1:]:
    row=next(a for a in roster if a['key']=='bestiary/'+slug)
    d=w/'actor-drafts'/row['key']
    original=Image.open(w/'GAME'/row['concept']).convert('RGB')
    thumb=original.copy();thumb.thumbnail((345,462),Image.Resampling.LANCZOS)
    rgb=np.asarray(thumb)/255;lum=np.max(rgb,axis=2)
    # Hysteresis grows into dark rope fibres only from visible reference detail.
    mask=ndi.binary_propagation(lum>.101,mask=lum>.046)
    mask=remove_small_objects(mask,min_size=6);mask=remove_small_holes(mask,area_threshold=12)
    yy,xx=np.nonzero(mask);bounds=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]
    h,wid=mask.shape
    sk,dist=medial_axis(mask,return_distance=True,rng=17)
    near=ndi.distance_transform_edt(~sk,return_distances=False,return_indices=True)
    rad=ndi.gaussian_filter(np.maximum(dist[tuple(near)],dist),.75)
    gy,gx=np.indices(mask.shape);u=(gx-bounds[0])/(bounds[2]-bounds[0]);v=(gy-bounds[1])/(bounds[3]-bounds[1])
    # Each rope arm recedes toward its elbow and comes forward toward its hand.
    # The bottom cord passes behind the projecting feet; the crown sits over the hood interior.
    center=3+9*np.sin(v*2.4*np.pi)+5*(u-.5)*np.sin(v*5)+5*np.cos(u*np.pi)
    center+=np.where(v>.88,7*np.sin(np.clip((v-.88)/.12,0,1)*np.pi)*np.minimum(1,abs(u-.5)*3),0)
    thick=np.sqrt(np.maximum(0,dist*(2*rad-dist)))*.91
    # Woven surface relief appears on both sides of the curved volume.
    thick+=np.where(mask,np.clip((lum-ndi.gaussian_filter(lum,1.7))*2,-.7,.7),0)
    # The face opening is recessed; the upright cloth hood is deeper than the rope.
    thick*=1+.65*np.exp(-((v-.1)/.09)**2)*np.exp(-((u-.5)/.20)**2)
    reach=int(np.ceil(np.max(abs(center)+thick)))+4
    dz=1.45;depth=np.arange(-reach,reach+dz,dz,dtype='f4')
    field=np.minimum((thick[None]-abs(depth[:,None,None]-center[None])),np.where(mask,dist,-1)[None]).astype('f4')
    vert,faces,_,_=marching_cubes(field,level=.04,spacing=(dz,1.,1.),allow_degenerate=False)
    z,y,x=vert.T;z=z-reach
    # Extend nearest visible texels outwards to prevent black background leaking onto an edge.
    highmask=Image.fromarray(mask).resize(original.size,Image.Resampling.NEAREST);highmask=np.asarray(highmask)
    nearest=ndi.distance_transform_edt(~highmask,return_distances=False,return_indices=True)
    painting=np.asarray(original)[tuple(nearest)];texture=Image.fromarray(painting)
    scale=(bounds[3]-bounds[1])/2.0
    pos=np.column_stack(((x-(bounds[0]+bounds[2])/2)/scale,(bounds[3]-y)/scale,z/scale))
    # glTF uses +Z toward the front camera.
    texcoords=np.column_stack(((x+.5)/wid,1-(y+.5)/h))
    material=trimesh.visual.material.PBRMaterial(baseColorTexture=texture,roughnessFactor=.75,metallicFactor=.06)
    geometry=trimesh.Trimesh(pos,faces,process=False,visual=trimesh.visual.TextureVisuals(uv=texcoords,material=material))
    if geometry.volume<0:geometry.invert()
    geometry.export(d/'rope-volume.glb')
    Image.fromarray((mask*255).astype('uint8')).save(d/'rope-silhouette.png')
    (d/'rope-reference.json').write_text(json.dumps(dict(bounds=bounds,width=wid,height=h,triangles=len(faces),depthExtent=float(np.ptp(z)/scale)),indent=2))
    print(slug,len(faces),'triangles',flush=True)

