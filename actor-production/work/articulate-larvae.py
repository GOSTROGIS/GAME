"""Fit a plate crawl or hanging-rope skeleton to the corresponding painted larva."""
import json
import sys
from pathlib import Path
import bpy
import numpy as np

slug=sys.argv[sys.argv.index('--')+1]
folder=Path(__file__).resolve().parent/'actor-drafts/bestiary'/slug
# Ordered along the silhouette from the weight-bearing root toward the free end.
if slug=='prism_larva':
    axis=0
    boundaries=[0,.165,.278,.398,.512,.646,.773,1]
    names=['violet.plate','indigo.plate','cyan.plate','ochre.plate','amber.plate','charcoal.plate','red.plate']
    blend=.042
elif slug=='rope_larva':
    axis=2
    boundaries=[0,.12,.22,.32,.415,.49,.565,1]
    names=['tether','twist.1','twist.2','twist.3','twist.4','neck','rib.cage']
    blend=.038
else:
    raise ValueError(slug)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(folder/'textured.glb'))
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert len(meshes)==1
mesh=meshes[0]
def points(obj):
    return np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])
p=points(mesh)
extent=np.ptp(p[:,axis])
t=(p[:,axis]-p[:,axis].min())/extent
if slug=='rope_larva':
    t=1-t
def center(u):
    near=p[np.abs(t-u)<=.021]
    return np.median(near,axis=0)
rig=bpy.data.objects.new(slug,bpy.data.armatures.new(slug+' joints'))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
for i,name in enumerate(names):
    bone=rig.data.edit_bones.new(name)
    bone.head=center(boundaries[i])
    bone.tail=center(boundaries[i+1])
    if i:
        bone.parent=rig.data.edit_bones[names[i-1]]
        bone.use_connect=True
feet=[]
if slug=='prism_larva':
    zspan=np.ptp(p[:,2])
    # Locate each claw tip inside its own silhouette interval. Fit the hinge
    # to the denser upper section so the claw can lift clear of the ground.
    for i,(guess,lean) in enumerate(zip([.03,.11,.21,.31,.45,.615,.76,.875],[.038,.044,.047,.035,.025,-.022,-.038,-.045])):
        patch=p[np.abs(t-guess)<.036]
        tip=patch[patch[:,2]<=np.quantile(patch[:,2],.025)].mean(0)
        hip=tip.copy()
        hip[0]+=lean*extent
        hip[2]+=.24*zspan
        name=f'claw.{i+1}'
        bone=rig.data.edit_bones.new(name)
        bone.head,bone.tail=hip,tip
        bone.parent=rig.data.edit_bones[names[np.searchsorted(boundaries[1:-1],guess+lean)]]
        feet.append((name,hip,tip))
bpy.ops.object.mode_set(mode='OBJECT')
groups=[mesh.vertex_groups.new(name=n) for n in names]
# Rigid centers retain the enamel plate faces and the rope larva's rib cage.
weights=np.ones((len(t),1))
for seam in boundaries[1:-1]:
    w=np.clip((t-seam+blend)/(2*blend),0,1)
    w=w*w*(3-2*w)
    weights=np.column_stack((weights[:,:-1],weights[:,-1]-w,w))
for name,hip,tip in feet:
    height=np.clip((hip[2]-p[:,2])/(hip[2]-tip[2]),0,1)
    axis_x=hip[0]+height*(tip[0]-hip[0])
    lateral=np.clip(1-(np.abs(p[:,0]-axis_x)/(.058*extent))**2,0,1)
    influence=np.minimum(1,height*1.9)*np.minimum(1,lateral*1.28)
    influence=influence*influence*(3-2*influence)
    weights=np.column_stack((weights*(1-influence[:,None]),influence))
    groups.append(mesh.vertex_groups.new(name=name))
for i,row in enumerate(weights):
    for j in np.flatnonzero(row>0):
        groups[j].add([i],float(row[j]),'REPLACE')
matrix=mesh.matrix_world.copy()
mesh.parent=rig
mesh.matrix_world=matrix
mesh.modifiers.new('Articulated silhouette','ARMATURE').object=rig
dest=folder/(slug.replace('_','-')+'-authored.glb')
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(dest))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def evaluated():
    bpy.context.view_layer.update()
    return points(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=evaluated()
edges=np.array([list(e.vertices) for e in mesh.data.edges])
def lengths(v):
    return np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1)
base=lengths(rest)
valid=base>extent*1e-5
def anchors(name,threshold=.98):
    idx=mesh.vertex_groups[name].index
    return [v.index for v in mesh.data.vertices if any(g.group==idx and g.weight>threshold for g in v.groups)]
root=anchors(names[0],.99999)
report={}
for name in names[1:]+[f[0] for f in feet]:
    bone=rig.pose.bones[name]
    bone.rotation_mode='XYZ'
    bone.rotation_euler.x=.25
    pose=evaluated()
    travel=np.linalg.norm(pose-rest,axis=1)/extent
    stretch=lengths(pose)[valid]/base[valid]
    attached=anchors(name,.8 if name.startswith('claw.') else .98)
    report[name]={'vertices':len(attached),'peakTravel':float(travel.max()),'fixedRootTravel':float(travel[root].max()),'stretch99':float(np.quantile(stretch,.99))}
    assert len(attached)>10 and travel.max()>(.003 if name.startswith('claw.') else .008) and travel[root].max()<.001 and report[name]['stretch99']<1.6,(name,report[name])
    bone.rotation_euler.x=0
(folder/'larva-pose-review.json').write_text(json.dumps(report,indent=2))
print(slug,len(report),'isolated hinge checks passed')

