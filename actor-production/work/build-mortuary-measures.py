"""Hard-surface construction in calibrated illustration coordinates for two mortuary mechanisms."""
from pathlib import Path
import math, sys, json, runpy, bpy, numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;slug=sys.argv[sys.argv.index('--')+1]
b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,slug)
r=next(a for a in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if a['key']=='bestiary/'+slug)
W,H=(480,320) if slug=='drawerling' else (320,480)
paint=b.mat('Source-matched worn material',(.15,.11,.065),.22,.68)
node=paint.node_tree.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(b.out/'cabinet-surface.jpg' if slug=='drawerling' else w/'GAME'/r['concept']));node.image.pack()
paint.node_tree.links.new(node.outputs[0],paint.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
oak=b.mat('Pitch stained oak',(.035,.022,.013),.05,.82);iron=b.mat('Deep burnished iron',(.073,.052,.032),.62,.49)
bonewhite=b.mat('Weathered finger joint',(.29,.21,.146),.11,.62);chalk=b.mat('Worn chalk',(.36,.34,.28),.05,.78)
bones=[];tests=[]
def bone(n,p,q,par=None):
    bones.append((n,p,q,par))
    if par:tests.append((n,n,'cabinet' if slug=='drawerling' else 'pelvis',0))
def uv(ob,patch=None):
    xyz=b.coords(ob);xy=b.xy(xyz)
    if patch:
        cx,cy,rx,ry=patch;q=xyz-xyz.mean(0);x=q[:,0]+q[:,1]*.77;y=q[:,2]-.43*q[:,1]
        xy=np.column_stack([cx+rx*x/max(np.max(abs(x)),.0001),cy-ry*y/max(np.max(abs(y)),.0001)])
    layer=ob.data.uv_layers.new(name='Illustration');ids=np.empty(len(ob.data.loops),np.int32);ob.data.loops.foreach_get('vertex_index',ids)
    vals=xy/[W,H];vals[:,1]=1-vals[:,1];layer.data.foreach_set('uv',vals[ids].astype('f').ravel())
def solid(n,pts,faces,m,group,patch=None,smooth=False):
    ob=b.mesh(n,[b.at(*p) for p in pts],faces,m,group)
    if m==paint:uv(ob,patch)
    for f in ob.data.polygons:f.use_smooth=smooth
    return ob
def rod(n,pts,rs,m,k,patch=None,N=10):
    ob=b.tube(n,pts,rs,m,k,sides=N)
    if m==paint:uv(ob,patch)
    return ob
def ball(n,c,rr,m,k,patch=None):
    c=np.array(c);pts=[];fs=[];N=14
    for a in np.linspace(.012,math.pi-.012,11):
        for v in np.arange(N)*math.tau/N:pts.append(c+np.array(rr)*[np.sin(a)*np.cos(v),np.cos(a),np.sin(a)*np.sin(v)])
    for h in range(10):
        for j in range(N):fs.append((h*N+j,h*N+(j+1)%N,(h+1)*N+(j+1)%N,(h+1)*N+j))
    fs.extend([tuple(reversed(range(N))),tuple(range(10*N,11*N))])
    return solid(n,pts,fs,m,k,patch,True)
exec(compile((w/(slug+'-measure.py')).read_text(),'Mortuary specimen','exec'))
b.combine_fittings();b.export(tests)
