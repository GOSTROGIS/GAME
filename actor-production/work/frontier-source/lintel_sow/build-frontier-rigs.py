"""Fit joints to the actual textured frontier animal in its original illustration pose."""
import bpy, sys, json, hashlib, numpy as np, math
from pathlib import Path
from mathutils import Vector
w=Path(__file__).resolve().parent;slug=sys.argv[-1]
exec((w/'frontier-joint-maps.py').read_text(encoding='utf-8-sig'))
spec=forms[slug];folder=w/'polished-renders'/slug;folder.mkdir(exist_ok=True,parents=True)
draft=w/'actor-drafts/bestiary'/slug;src=draft/'textured.glb'
if not src.exists():src=w/'prioritized-drafts'/slug/'textured.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src))
mesh=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
world=mesh.matrix_world.copy();p=np.array([tuple(world@v.co) for v in mesh.data.vertices])
lo=p.min(0);span=np.ptp(p,axis=0);size=max(span);q=(p-lo)/span
uv=np.c_[q[:,0]*10,(1-q[:,2])*10];depth=1-q[:,1]
def surface_depth(x,y,expected,near=False):
    delta=(uv[:,0]-x)**2+(uv[:,1]-y)**2
    ix=np.argpartition(delta,64)[:64];ds=depth[ix]
    if near:return float(np.quantile(ds,.88))
    loD,hiD=np.percentile(ds,[12,88])
    return float(np.clip(expected,loD,hiD))
def point(q,fit=.0):
    x,y,z=q;d=z/10
    d=d*(1-fit)+fit*surface_depth(x,y,d)
    return lo+span*np.array([x/10,1-d,1-y/10])
arm=bpy.data.armatures.new('Anatomical controls')
rig=bpy.data.objects.new(slug+' skeleton',arm);bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
parts=[];extra=[]
def add(k,a,b,parent=None,is_feature=False):
    if np.linalg.norm(b-a)<.001:b=b+np.array((0,0,.01))
    bone=arm.edit_bones.new(k);bone.head=a;bone.tail=b
    if parent:bone.parent=arm.edit_bones[parent]
    (extra if is_feature else parts).append((k,a,b))
axis=spec['axis']
for i,k in enumerate(['pelvis','spine','chest','skull']):
    add(k,point(axis[i],.18),point(axis[i+1],.18),None if i==0 else ['pelvis','spine','chest'][i-1])
if len(axis)>5:
    add('tail.base',point(axis[0],.18),point(axis[5],.60),'pelvis');add('tail.tip',point(axis[5],.60),point(axis[6],.95),'tail.base')
chain_ends=[]
for i,limb in enumerate(spec['legs']):
    root=('chest' if i<2 else 'pelvis') if len(limb)==4 else ('chest' if i%3==2 else 'pelvis')
    weights=(.37,.69,.90,.99) if len(limb)==4 else (.40,.78,.99)
    pts=[point(v,f) for v,f in zip(limb,weights)]
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        name=f'leg.{i+1}.{j+1}';add(name,a,b,root);root=name
    chain_ends.append(root)
for name,a,b,parent,region in spec['features']:
    add(name,point(a,.85),point(b,.9),parent,True)
bpy.ops.object.mode_set(mode='OBJECT')
names=[k for k,a,b in parts+extra];groups=[mesh.vertex_groups.new(name=k) for k in names]
d=[]
for k,a,b in parts:
    v=b-a;t=np.clip((p-a)@v/(v@v),.13,.87);d.append(np.linalg.norm(p-a-t[:,None]*v,axis=1))
ds=np.stack(d,axis=1);ns=np.argsort(ds,axis=1)[:,:4];wt=(np.take_along_axis(ds,ns,axis=1)**2+(.014*size)**2)**-3.6;wt/=wt.sum(1,keepdims=True)
influences=[]
for name,a,b,parent,(cx,cy,rx,ry) in spec['features']:
    R=np.sqrt(((uv[:,0]-cx)/rx)**2+((uv[:,1]-cy)/ry)**2)
    u=np.clip((1.12-R)/.35,0,1);influences.append(u*u*(3-2*u))
for i,(ids,ws) in enumerate(zip(ns,wt)):
    dominant=names[ids[0]]
    if dominant.startswith('leg.') and not dominant.endswith('.1'):
        same=dominant.rsplit('.',1)[0]+'.';ws=ws*np.array([names[j].startswith(same) for j in ids]);ws/=ws.sum()
    feat=int(np.argmax([f[i] for f in influences]));alpha=influences[feat][i]
    if dominant.startswith('leg.') and not dominant.endswith('.1') and slug in ('pail_newt','marrow_mouse'):alpha=0
    weights={int(n):float(v*(1-alpha)) for n,v in zip(ids,ws) if v>1e-5}
    if alpha>1e-5:weights[len(parts)+feat]=float(alpha)
    top=sorted(weights.items(),key=lambda item:-item[1])[:4];total=sum(v for _,v in top)
    for n,v in top:
        if v:groups[n].add([i],v/total,'REPLACE')
mesh.parent=rig;mesh.matrix_world=world;mesh.modifiers.new('Illustration-fitted skin','ARMATURE').object=rig
def mat(n,rgb,metal=0,rough=.45,light=0):
    m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);m.use_nodes=True
    sh=m.node_tree.nodes.get('Principled BSDF');sh.inputs['Base Color'].default_value=(*rgb,1);sh.inputs['Metallic'].default_value=metal;sh.inputs['Roughness'].default_value=rough
    if light:sh.inputs['Emission Color'].default_value=(*rgb,1);sh.inputs['Emission Strength'].default_value=light
    return m
def origin(x,y,front=.002):
    return point((x,y,surface_depth(x,y,.7,True)*10)) + [0,-front*size,0]
def fixture(o,n,k,m):
    o.name=n;o.data.materials.append(m);mw=o.matrix_world.copy();o.parent=rig;o.matrix_world=mw
    g=o.vertex_groups.new(name=k);g.add(list(range(len(o.data.vertices))),1,'REPLACE');o.modifiers.new('Independent fixture','ARMATURE').object=rig
def bead(n,c,r,k,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=1,location=c);o=bpy.context.object
    for v in o.data.vertices:v.co.x*=size*r[0];v.co.y*=size*r[1];v.co.z*=size*r[2]
    for f in o.data.polygons:f.use_smooth=True
    fixture(o,n,k,m)
def wire(n,pts,rs,k,m):
    pts=np.array(pts);V=[];F=[];N=8
    for i,(a,r) in enumerate(zip(pts,rs)):
        d=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)];d/=max(1e-8,np.linalg.norm(d))
        side=np.cross(d,[0,1,0]);side/=max(1.e-8,np.linalg.norm(side));normal=np.cross(d,side)
        for j in range(N):
            V.append(a+size*r*(math.cos(j*math.tau/N)*side+math.sin(j*math.tau/N)*normal))
            if i:h=(i-1)*N;F.append((h+j,h+(j+1)%N,h+N+(j+1)%N,h+N+j))
    F.extend([tuple(reversed(range(N))),tuple(range(len(V)-N,len(V)))])
    m0=bpy.data.meshes.new(n);m0.from_pydata(V,[],F);m0.update();o=bpy.data.objects.new(n,m0);bpy.context.collection.objects.link(o);fixture(o,n,k,m)
exec((w/'frontier-creature-fittings.py').read_text(encoding='utf-8-sig'))
target=folder/(slug.replace('_','-')+'-authored.glb')
bpy.ops.export_scene.gltf(filepath=str(target),export_animations=False)
print(slug,len(arm.bones),'fitted joints',hashlib.sha256(target.read_bytes()).hexdigest())


