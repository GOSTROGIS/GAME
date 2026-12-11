"""Bake visible reference markings and reconstructed hidden surfaces into a UV atlas."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, maximum_filter
import trimesh
import xatlas

def bake(source, concept, target, project=None):
    mesh=next(iter(trimesh.load(source).geometry.values()))
    positions=np.asarray(mesh.vertices,dtype=np.float32)
    normals=np.array(mesh.vertex_normals,dtype=np.float32,copy=True)
    invalid=~np.isfinite(normals).all(axis=1)|(np.linalg.norm(normals,axis=1)<1.e-7)
    if invalid.any():
        # Opposite incident faces can cancel at a thin two-sided feature.
        # Use the largest incident face's normal for those vertices.
        incident=np.flatnonzero(invalid[mesh.faces].any(axis=1))
        for face in incident[np.argsort(mesh.area_faces[incident])]:
            if mesh.area_faces[face]>0:
                ids=mesh.faces[face]
                normals[ids[invalid[ids]]]=mesh.face_normals[face]
        invalid=~np.isfinite(normals).all(axis=1)|(np.linalg.norm(normals,axis=1)<1.e-7)
        if invalid.any():
            from scipy.spatial import cKDTree
            valid=np.flatnonzero(~invalid)
            if len(valid):
                nearest=cKDTree(positions[valid]).query(positions[invalid])[1]
                normals[invalid]=normals[valid[nearest]]
    if not np.isfinite(normals).all() or np.min(np.linalg.norm(normals,axis=1))<1.e-7:
        raise ValueError('Mesh contains an unresolved vertex normal')
    colors=mesh.visual.vertex_colors[:,:3].astype(np.float32)
    with Image.open(concept) as artwork:
        reference=np.asarray(artwork.convert('RGBA'))
    rows,cols=np.where(reference[:,:,3]>127)
    xy=(positions[:,:2]-positions[:,:2].min(0))/np.ptp(positions[:,:2],axis=0)
    xy[:,1]=1-xy[:,1]
    screen=np.rint(xy*511).astype(int)
    depth=np.full((512,512),-np.inf,dtype=np.float32)
    np.maximum.at(depth,(screen[:,1],screen[:,0]),positions[:,2])
    depth=maximum_filter(depth,size=5)
    uv_source=xy*[np.ptp(cols),np.ptp(rows)]+[cols.min(),rows.min()]
    if project is not None:
        uv_source=project(xy,reference.shape[:2])
        uv_source=np.clip(uv_source,[0,0],[reference.shape[1]-1,reference.shape[0]-1])
    atlas=xatlas.Atlas()
    atlas.add_mesh(positions,mesh.faces.astype(np.uint32))
    pack=xatlas.PackOptions()
    pack.resolution=1536
    pack.padding=3
    atlas.generate(pack_options=pack)
    mapping,faces,uv=atlas[0]
    size=1536
    pixel=uv*np.array([size,-size])+[0,size]
    ids=Image.new('I',(size,size),-1)
    draw=ImageDraw.Draw(ids)
    for index,t in enumerate(pixel[faces]):
        draw.polygon(t.ravel().tolist(),fill=index)
    labels=np.asarray(ids)
    result=np.zeros((size,size,3),dtype=np.uint8)
    y,x=np.where(labels>=0)
    for begin in range(0,len(x),65536):
        yy,xx=y[begin:begin+65536],x[begin:begin+65536]
        corners=faces[labels[yy,xx]]
        a,b,c=pixel[corners].transpose(1,0,2)
        u,v,d=b-a,c-a,np.stack([xx+.5,yy+.5],axis=1)-a
        det=u[:,0]*v[:,1]-v[:,0]*u[:,1]
        det[np.abs(det)<1e-10]=1
        wb=(d[:,0]*v[:,1]-v[:,0]*d[:,1])/det
        wc=(u[:,0]*d[:,1]-d[:,0]*u[:,1])/det
        weights=np.clip(np.stack([1-wb-wc,wb,wc],axis=1),0,1)
        weights/=weights.sum(1,keepdims=True)
        vert=mapping[corners]
        def interp(values):
            return np.einsum('ij,ijk->ik',weights,values[vert])
        sx,sy=np.rint(interp(uv_source)).astype(int).T
        dx,dy=np.rint(interp(xy)*511).astype(int).T
        dz=depth[dy,dx]-interp(positions)[:,2]
        mask=np.clip(1-dz/(.07*np.ptp(positions[:,2])),0,1)
        sample=reference[sy,sx]
        blend=(mask*np.clip(interp(normals)[:,2]*2,0,1)*sample[:,3]/255)[:,None]
        result[yy,xx]=np.rint(blend*sample[:,:3]+(1-blend)*interp(colors)).astype(np.uint8)
    # Extend island borders to guard against seams under texture filtering.
    indices=distance_transform_edt(labels<0,return_distances=False,return_indices=True)
    texture=Image.fromarray(result[tuple(indices)])
    material=trimesh.visual.material.PBRMaterial(baseColorTexture=texture,roughnessFactor=.88,metallicFactor=0)
    visual=trimesh.visual.TextureVisuals(uv=uv,material=material)
    model=trimesh.Trimesh(vertices=positions[mapping],faces=faces,vertex_normals=normals[mapping],visual=visual,process=False)
    model.export(target)
    print(target,len(faces),'triangles;',size,'pixel texture')

if __name__=='__main__':
    bake(*map(Path,sys.argv[1:]))
