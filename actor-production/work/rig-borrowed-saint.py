"""Give the Borrowed Saint's eight reliquaries separate pivots and hanging tokens."""
import bpy,json,numpy as np
from pathlib import Path
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/the_borrowed_saint'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(d/'recovered-paint.glb'))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
def points(obj):return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])
p=points(mesh);lo=p.min(0);span=np.ptp(p,axis=0)
def uv(p):return np.column_stack((98+285*(p[:,0]-lo[0])/span[0],449-419*(p[:,2]-lo[2])/span[2]))
xy=uv(p);x,y=xy.T
def locate(point):
    near=np.argpartition(np.linalg.norm(xy-point,axis=1),32)[:32]
    u,v=point
    return (lo[0]+(u-98)*span[0]/285,np.median(p[near,1]),lo[2]+(449-v)*span[2]/419)
rig=bpy.data.objects.new('Borrowed Saint',bpy.data.armatures.new('Eight suspended reliquaries'));bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
names=[]
def add(n,a,b,parent=None):
    j=rig.data.edit_bones.new(n);j.head=locate(a);j.tail=locate(b)
    if parent:j.parent=rig.data.edit_bones[parent]
    names.append(n)
add('spine',(233,421),(228,108));add('head',(228,95),(233,36),'spine')
arms=[
 ('west.crown',(209,123),(146,86),(117,87),(114,128)),
 ('west.shield',(213,217),(147,185),(112,181),(111,227)),
 ('west.seal',(212,291),(149,286),(116,280),(116,319)),
 ('west.coin',(213,365),(153,377),(124,376),(121,411)),
 ('east.crown',(256,143),(303,137),(336,147),(333,195)),
 ('east.tablet',(250,214),(300,232),(341,227),(340,263)),
 ('east.stone',(252,286),(305,307),(345,303),(344,340)),
 ('east.bell',(252,365),(298,382),(332,379),(333,417))]
for name,a,b,c,e in arms:
    add(name+'.arm',a,b,'spine');add(name+'.hook',b,c,name+'.arm');add(name+'.token',c,e,name+'.hook')
bpy.ops.object.mode_set(mode='OBJECT')
def ease(v):t=np.clip(v,0,1);return t*t*(3-2*t)
weight=np.zeros((len(p),len(names)));weight[:,0]=1
head=ease((99-y)/20)*ease((x-191)/15)*ease((279-x)/18);weight[:,0]-=head;weight[:,1]=head
for sign,side in [(-1,arms[:4]),(1,arms[4:])]:
    # Boundaries follow the sloping arms; the east crown's shield hangs below its joint.
    yy=np.column_stack([a[1]+np.clip((x-a[0])/(b[0]-a[0]),0,1)*(b[1]-a[1])+np.clip((x-b[0])/(c[0]-b[0]),0,1)*.5*(e[1]-c[1]) for _,a,b,c,e in side])
    rank=np.argmin(abs(y[:,None]-yy),axis=1)
    for i,(name,a,b,c,e) in enumerate(side):
        active=(rank==i);reach=ease((sign*(x-a[0])+6)/22)*active
        hook=ease((sign*(x-b[0])+5)/16)
        token=ease((sign*(x-c[0])+23)/10)
        if name=='east.crown':token=np.maximum(token,ease((y-145)/14)*ease((x-304)/10))
        weight*=1-reach[:,None]
        j=names.index(name+'.arm')
        weight[:,j:j+3]+=reach[:,None]*np.column_stack((1-hook,hook*(1-token),hook*token))
groups=[mesh.vertex_groups.new(name=n) for n in names]
for i,row in enumerate(weight):
    for j in np.flatnonzero(row>0):groups[j].add([i],float(row[j]),'REPLACE')
mat=mesh.matrix_world.copy();mesh.parent=rig;mesh.matrix_world=mat;mesh.modifiers.new('Reliquary articulation','ARMATURE').object=rig
dest=d/'the-borrowed-saint-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('spine'))
def coords():
    bpy.context.view_layer.update();return points(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=coords();screen=uv(rest)
samples={n:np.linalg.norm(screen-np.array([e[0],e[1]-7]),axis=1)<7 for n,a,b,c,e in arms}
report={}
for n,*_ in arms:
    for suffix in ['arm','token']:
        joint=rig.pose.bones[n+'.'+suffix];joint.rotation_mode='XYZ';joint.rotation_euler.x=.36
        posed=coords();travel=np.linalg.norm(posed-rest,axis=1)/span[2];ids=samples[n];other=max(float(np.median(travel[s])) for k,s in samples.items() if k!=n)
        a,b=rest[ids],posed[ids];a=a-a.mean(0);b=b-b.mean(0);u,_,vh=np.linalg.svd(a.T@b)
        err=float(np.max(np.linalg.norm(a@u@vh-b,axis=1))/span[2]);move=float(np.median(travel[ids]))
        assert ids.sum()>10 and err<.002 and move>.005 and other<.001,(n,suffix,ids.sum(),err,move,other)
        report[n+'.'+suffix]=dict(vertices=int(ids.sum()),rigidError=err,medianTravel=move,otherTokenTravel=other);joint.rotation_euler.x=0
(d/'reliquary-review.json').write_text(json.dumps(report,indent=2))
print(len(report),'independently posed arm and token tests passed')

