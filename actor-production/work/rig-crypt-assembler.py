"""Articulate the Crypt Assembler's rebuilt side balances, forward tray and two probes."""
from pathlib import Path
import bpy,numpy as np,json
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/crypt_assembler'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(d/'recovered-paint.glb'))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
def pts(o):return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
p=pts(mesh);lo=p.min(0);span=np.ptp(p,axis=0)
def uv(p):return np.column_stack((30+(p[:,0]-lo[0])/span[0]*419,378-(p[:,2]-lo[2])/span[2]*277))
screen=uv(p);x,y=screen.T
def locate(u,v):
    r=np.linalg.norm(screen-[u,v],axis=1);near=np.argpartition(r,40)[:40]
    return [lo[0]+(u-30)*span[0]/419,np.median(p[near,1]),lo[2]+(378-v)*span[2]/277]
rig=bpy.data.objects.new('Crypt Assembler',bpy.data.armatures.new('Balance mechanism'));bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
names=[]
def bone(n,a,b,parent=None):
    j=rig.data.edit_bones.new(n);j.head=locate(*a);j.tail=locate(*b)
    if parent:j.parent=rig.data.edit_bones[parent]
    names.append(n)
bone('hub',(240,245),(239,143))
for side,h,pivot,tip in [('west',(183,206),(111,211),(56,245)),('east',(288,206),(373,211),(429,250))]:
    bone(side+'.link',h,pivot,'hub');bone(side+'.pan',pivot,tip,side+'.link')
bone('fore.link',(220,254),(222,308),'hub');bone('fore.pan',(222,308),(254,356),'fore.link')
bone('west.probe',(180,260),(44,331),'hub');bone('east.probe',(280,251),(436,338),'hub')
bpy.ops.object.mode_set(mode='OBJECT')
def smooth(a):t=np.clip(a,0,1);return t*t*(3-2*t)
influences=np.zeros((len(p),len(names)));influences[:,0]=1
def place(n,amount):
    global influences
    influences*=1-amount[:,None]
    influences[:,names.index(n)]+=amount
for side,direction,start in [('west',-1,181),('east',1,289)]:
    s=direction*(x-start)
    blend=smooth(s/27)*smooth((y-125)/26)
    place(side+'.link',blend)
    lateral=smooth((s-40)/23)
    place(side+'.pan',blend*lateral*smooth((y-198)/17))
place('fore.link',smooth((y-256)/32)*smooth((x-163)/27)*smooth((322-x)/30))
place('fore.pan',smooth((y-292)/22)*smooth((x-164)/22)*smooth((325-x)/28))
# Lower diagonal probes emerge from independent pivots below the shell.
for side,hinge,tip in [('west',(180,260),(42,332)),('east',(280,251),(436,338))]:
    h=np.array(hinge);axis=np.array(tip)-h;t=np.clip((screen-h)@axis/(axis@axis),0,1)
    distance=np.linalg.norm(screen-h-t[:,None]*axis,axis=1)
    amount=smooth((23-distance)/12)*smooth(t/.15)
    place(side+'.probe',amount)
groups=[mesh.vertex_groups.new(name=n) for n in names]
for i,row in enumerate(influences):
    idx=np.argsort(-row)[:4];v=row[idx];v/=v.sum()
    for j,wt in zip(idx,v):
        if wt>0:groups[j].add([i],float(wt),'REPLACE')
mat=mesh.matrix_world.copy();mesh.parent=rig;mesh.matrix_world=mat;mesh.modifiers.new('Balance apparatus','ARMATURE').object=rig
dest=d/'crypt-assembler-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('hub'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def world():
    bpy.context.view_layer.update();return pts(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=world();ax,ay=uv(rest).T
# Sample physical features by location rather than using the weights to identify their own test points.
samples={'west.pan':(ax<101)&(ay>225)&(ay<272),'east.pan':(ax>391)&(ay>228)&(ay<277),'fore.pan':(ax>200)&(ax<300)&(ay>322),'west.probe':(ax<100)&(ay>296),'east.probe':(ax>384)&(ay>303)}
report={}
for n in names[1:]:
    target=n.replace('link','pan');bone=rig.pose.bones[n];bone.rotation_mode='XYZ';bone.rotation_euler.x=.28
    posed=world();travel=np.linalg.norm(posed-rest,axis=1)/span[0];ids=samples[target]
    a=rest[ids]-rest[ids].mean(0);b=posed[ids]-posed[ids].mean(0);u,_,vh=np.linalg.svd(a.T@b)
    error=np.linalg.norm(a@u@vh-b,axis=1)/span[0]
    r={'samples':int(ids.sum()),'tipMedian':float(np.median(travel[ids])),'otherMaxMedian':max(float(np.median(travel[s])) for k,s in samples.items() if k!=target),'rigidError99':float(np.quantile(error,.99))}
    assert r['samples']>=20 and r['tipMedian']>.009 and r['otherMaxMedian']<.002 and r['rigidError99']<.004,(n,r)
    report[n]=r;bone.rotation_euler.x=0
(d/'balance-review.json').write_text(json.dumps(report,indent=2))
print('Eight independently posed mechanical assemblies checked')
