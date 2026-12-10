"""Reshape the Gloamfarer's rear mantle and repaint its hidden cloth surface."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

folder=Path(__file__).resolve().parent/'actor-drafts/origins/gloamfarer'
scene=trimesh.load(folder/'textured.glb',process=False)
mesh=next(iter(scene.geometry.values()))
p=np.asarray(mesh.vertices).copy()
lo,span=p.min(0),np.ptp(p,axis=0)
x,y,z=((p-lo)/span).T
def smooth(lo,hi,t):
    k=np.clip((t-lo)/(hi-lo),0,1)
    return k*k*(3-2*k)
levels=[.12,.22,.4,.57,.73,.82,.87]
center=np.interp(y,levels,[.53,.53,.53,.51,.48,.47,.45])
radius=np.interp(y,levels,[.41,.45,.47,.43,.35,.28,.15])
t=(x-center)/radius
fold=np.cos(6.3*np.pi*t+1.3*np.sin(3*y+t)+.4*np.sin(5*t))
coverage=(1-smooth(.88,1.05,abs(t)))*smooth(.135,.21,y)*(1-smooth(.795,.865,y))
coverage*=1-smooth(.22,.51,z)
target=.46-(.39+.024*np.sin(y*4))*np.sqrt(np.maximum(0,1-np.clip(t,-1,1)**2))
target+=.036*fold*(1-.6*smooth(.62,.86,y))
p[:,2]+=coverage*(target-z)*span[2]
original_normals=mesh.vertex_normals.copy()
mesh.vertices=p
updated=mesh.vertex_normals.copy()
invalid=~np.isfinite(updated).all(1)|(np.linalg.norm(updated,axis=1)<.1)
updated[invalid]=original_normals[invalid]
mesh.vertex_normals=updated
image=np.asarray(mesh.visual.material.baseColorTexture.convert('RGB')).copy()
h,w=image.shape[:2]
uv=mesh.visual.uv*np.array([w,-h])+[0,h]
labels=Image.new('I',(w,h),-1)
draw=ImageDraw.Draw(labels)
for i,f in enumerate(mesh.faces):
    if coverage[f].max()>.001:
        draw.polygon(uv[f].ravel().tolist(),fill=i)
ids=np.asarray(labels)
ys,xs=np.where(ids>=0)
rng=np.random.default_rng(17)
for k in range(0,len(xs),65536):
    xx,yy=xs[k:k+65536],ys[k:k+65536]
    f=mesh.faces[ids[yy,xx]]
    a,b,c=uv[f].transpose(1,0,2)
    u,v,d=b-a,c-a,np.column_stack([xx+.5,yy+.5])-a
    det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    det[abs(det)<1e-8]=1
    wb=(d[:,0]*v[:,1]-d[:,1]*v[:,0])/det
    wc=(u[:,0]*d[:,1]-u[:,1]*d[:,0])/det
    weights=np.clip(np.column_stack([1-wb-wc,wb,wc]),0,1)
    weights/=weights.sum(1,keepdims=True)
    def interp(data): return np.sum(weights*data[f],axis=1)
    amount=interp(coverage)[:,None]
    fx,fy=interp(x),interp(y)
    thread=np.sin(fx*1900+fy*110)*np.cos(fy*1750)
    dust=(1-smooth(.16,.31,fy))*(4+3*np.sin(fx*31))
    base=30+4*interp(fold)+2*thread+dust+rng.normal(0,1.35,len(fx))
    cloth=np.column_stack([base*1.03,base,base*.97])
    image[yy,xx]=np.uint8(np.clip(image[yy,xx]*(1-amount)+cloth*amount,0,255))
mesh.visual.material.baseColorTexture=Image.fromarray(image)
# UV seams duplicate vertices. Identify geometric islands by position before
# retiring the specks disconnected from the coat and the torn pendant cord.
_,shared=np.unique(p.round(6),axis=0,return_inverse=True)
edges=shared[mesh.edges]
graph=coo_matrix((np.ones(len(edges)),edges.T),shape=(shared.max()+1,)*2)
_,island=connected_components(graph,directed=False)
labels=island[shared]
body=np.bincount(labels).argmax()
mesh.update_faces(labels[mesh.faces[:,0]]==body)
mesh.remove_unreferenced_vertices()
# The concept shows a small token suspended from a crosspiece behind the hood.
def point(x,y,z): return lo+span*np.array([x,y,z])
def rod(name,start,end,radius,color):
    piece=trimesh.creation.cylinder(radius=radius,segment=[start,end],sections=8)
    piece.visual.face_colors=color
    scene.add_geometry(piece,geom_name=name,node_name=name)
rod('Pack crosspiece',point(.24,.83,.40),point(.091,.94,.39),.0031,[66,46,32,255])
rod('Worn cord',point(.091,.94,.39),point(.083,.912,.39),.0014,[54,40,30,255])
rod('Hanging token',point(.083,.912,.39),point(.08,.879,.391),.004,[102,76,46,255])
scene.export(folder/'mantle-draft.glb')
