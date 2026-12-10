"""Fit independent bell, limb and crown controls to two distinct bronze revenants."""
import bpy,json,sys
from pathlib import Path
import numpy as np
w=Path(__file__).resolve().parent
name=sys.argv[sys.argv.index('--')+1];d=w/'actor-drafts/bestiary'/name
collector=name=='dusk_toll_collector'
assert collector or name=='verdigris_ringer'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(d/'metal-textured.glb'))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
def coords(obj):
    return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])
p=coords(mesh);lo,hi=p.min(0),p.max(0);height=hi[2]-lo[2]
ref=bpy.data.images.load(str(d/'metal-reference.png'))
rgba=np.empty(ref.size[0]*ref.size[1]*4,np.float32);ref.pixels.foreach_get(rgba)
alpha=rgba.reshape(ref.size[1],ref.size[0],4)[::-1,:,3]
yy,xx=np.where(alpha>.5)
left,right=xx.min()*200/ref.size[0],xx.max()*200/ref.size[0]
top,bottom=yy.min()*300/ref.size[1],yy.max()*300/ref.size[1]
def joint(pt):
    if len(pt)==3:
        x,h,depth=pt
        return np.array([lo[0]+x*(hi[0]-lo[0]),hi[1]-depth*(hi[1]-lo[1]),lo[2]+h*height])
    u,v=pt
    x=lo[0]+(hi[0]-lo[0])*(u-left)/(right-left)
    z=hi[2]-height*(v-top)/(bottom-top)
    residual=(p[:,0]-x)**2+(p[:,2]-z)**2
    near=np.argpartition(residual,48)[:48]
    return np.array([x,np.median(p[near,1]),z])
if collector:
    trunk=[(99,138),(101,67),(103,19)]
    chains={'arm.port':[(79,69),(52,109),(39,149),(32,178)],
            'arm.starboard':[(126,73),(147,116),(162,145),(167,160)],
            'leg.port':[(86,137),(78,201),(65,257),(57,282)],
            'leg.starboard':[(116,138),(118,201),(118,257),(138,273)]}
    bell=[(168,161),(170,209)]
else:
    trunk=[(93,151),(93,77),(90,17)]
    chains={'arm.port':[(76,79),(66,124),(40,151),(29,178)],
            'arm.starboard':[(115,80),(146,110),(151,147),(153,176)],
            'leg.port':[(.44,.47,.39),(.39,.31,.40),(.59,.12,.08),(.57,.035,.16)],
            'leg.starboard':[(.65,.47,.58),(.54,.33,.79),(.53,.13,.84),(.48,.034,.97)]}
    bell=[(91,85),(91,127)]
rig=bpy.data.objects.new(name,bpy.data.armatures.new('Bell revenant skeleton'))
bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT');parts=[]
def add(label,a,b,parent=None):
    a,b=joint(a),joint(b)
    bone=rig.data.edit_bones.new(label);bone.head=a;bone.tail=b
    if parent:bone.parent=rig.data.edit_bones[parent]
    parts.append((label,a,b))
add('casing',trunk[0],trunk[1]);add('crown',trunk[1],trunk[2],'casing')
for prefix,points in chains.items():
    parent='casing'
    for suffix,a,b in zip(['upper','lower','tip'],points,points[1:]):
        label=prefix+'.'+suffix;add(label,a,b,parent);parent=label
add('toll.bell',*bell,'arm.starboard.tip' if collector else 'casing')
bpy.ops.object.mode_set(mode='OBJECT')
groups=[];dist=[]
for label,a,b in parts:
    vec=b-a;t=np.clip((p-a)@vec/(vec@vec),0,1)
    dist.append(np.linalg.norm(p-a-t[:,None]*vec,axis=1))
    groups.append(mesh.vertex_groups.new(name=label))
dist=np.stack(dist,axis=1)
# The body is a wide casting. Prevent its outside walls following the bell inside it.
u=left+(p[:,0]-lo[0])/(hi[0]-lo[0])*(right-left)
v=top+(hi[2]-p[:,2])/height*(bottom-top)
bellzone=((u>154)&(v>167)) if collector else ((abs(u-91)<9)&(v>91)&(v<133))
dist[~bellzone,-1]=10*height
idx=np.argsort(dist,axis=1)[:,:4]
value=(np.take_along_axis(dist,idx,axis=1)**2+(.016*height)**2)**-2.5
value/=value.sum(1,keepdims=True)
for i in range(len(p)):
    if bellzone[i]:
        groups[-1].add([i],1,'REPLACE');continue
    for ind,wt in zip(idx[i],value[i]):groups[ind].add([i],float(wt),'REPLACE')
mat=mesh.matrix_world.copy();mesh.parent=rig;mesh.matrix_world=mat
mesh.modifiers.new('Fitted joints','ARMATURE').object=rig
dest=d/'bell-base-rig.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def evaluated():
    bpy.context.view_layer.update()
    return coords(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
def ids(group):
    n=mesh.vertex_groups[group].index
    return [v.index for v in mesh.data.vertices if any(g.group==n and g.weight>.8 for g in v.groups)]
rest=evaluated();report={}
for pivot,tip in [(s+'.upper',s+'.tip') for s in chains]+[('toll.bell','toll.bell')]:
    bone=rig.pose.bones[pivot];bone.rotation_mode='XYZ';bone.rotation_euler.x=.4
    travel=np.linalg.norm(evaluated()-rest,axis=1)/height
    vertices=ids(tip)
    median=float(np.median(travel[vertices])) if vertices else 0
    crown=float(np.median(travel[ids('crown')]))
    assert len(vertices)>=10 and median>.016 and crown<.001,(pivot,len(vertices),median,crown)
    report[pivot]=dict(tipVertices=len(vertices),medianTravel=median,medianCrownTravel=crown)
    bone.rotation_euler.x=0
(d/'bell-pose-review.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
