"""Fit the boar's four legs, head, trunk and tail in reference-camera coordinates."""
import bpy
import numpy as np
from pathlib import Path

work=Path(__file__).resolve().parent
folder=work/'actor-drafts/bestiary/oathstone_boar'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(folder/'textured.glb'))
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
def coords(obj):
    return np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])
p=coords(obj)
gltf=p[:,[0,2,1]].copy()
gltf[:,2]*=-1
lo,span=gltf.min(0),np.ptp(gltf,axis=0)
def point(q):
    x,y,z=lo+span*np.array(q)
    return np.array([x,-z,y])
rig=bpy.data.objects.new('Oathstone Boar',bpy.data.armatures.new('Boar skeleton'))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
segments=[]
def add(name,a,b,parent=None):
    a,b=point(a),point(b)
    bone=rig.data.edit_bones.new(name)
    bone.head=a
    bone.tail=b
    if parent: bone.parent=rig.data.edit_bones[parent]
    segments.append((name,a,b))
add('hips',(.74,.53,.29),(.62,.59,.39))
add('spine',(.62,.59,.39),(.47,.66,.53),'hips')
add('chest',(.47,.66,.53),(.39,.67,.62),'spine')
add('skull',(.39,.67,.62),(.22,.24,.78),'chest')
add('tail',(.76,.56,.24),(.97,.44,.18),'hips')
limbs=[
    ('fore.near',(.53,.60,.71),(.58,.32,.74),(.52,.07,.84),'chest'),
    ('fore.far',(.30,.56,.43),(.20,.28,.44),(.07,.06,.54),'chest'),
    ('hind.near',(.74,.55,.42),(.83,.30,.35),(.88,.07,.42),'hips'),
    ('hind.far',(.54,.51,.16),(.45,.33,.09),(.35,.19,.10),'hips')]
for name,hip,knee,hoof,parent in limbs:
    add(name+'.upper',hip,knee,parent)
    add(name+'.lower',knee,hoof,name+'.upper')
bpy.ops.object.mode_set(mode='OBJECT')
groups=[]
distances=[]
for name,a,b in segments:
    groups.append(obj.vertex_groups.new(name=name))
    axis=b-a
    t=np.clip((p-a)@axis/(axis@axis),0,1)
    distances.append(np.linalg.norm(p-(a+t[:,None]*axis),axis=1))
d=np.stack(distances,axis=1)
nearest=np.argsort(d,axis=1)[:,:4]
values=(np.take_along_axis(d,nearest,axis=1)**2+(.025*span.max())**2)**-3
values/=values.sum(1,keepdims=True)
for i,(indexes,weights) in enumerate(zip(nearest,values)):
    for idx,weight in zip(indexes,weights):
        groups[idx].add([i],float(weight),'REPLACE')
matrix=obj.matrix_world.copy()
obj.parent=rig
obj.matrix_world=matrix
obj.modifiers.new('Boar joints','ARMATURE').object=rig
dest=folder/'rig-draft.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(dest))
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def evaluated():
    bpy.context.view_layer.update()
    return coords(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=evaluated()
def weighted(name):
    idx=obj.vertex_groups[name].index
    return [v.index for v in obj.data.vertices if any(g.group==idx and g.weight>.85 for g in v.groups)]
for name,*_ in limbs:
    bone=rig.pose.bones[name+'.upper']
    bone.rotation_mode='XYZ'
    bone.rotation_euler.x=.35
    travel=np.linalg.norm(evaluated()-rest,axis=1)/span.max()
    hoof=weighted(name+'.lower')
    assert len(hoof)>20 and np.median(travel[hoof])>.015
    assert np.median(travel[weighted('skull')])<.001
    print(name,len(hoof),'weighted vertices moved',round(np.median(travel[hoof]),4),'body lengths')
    bone.rotation_euler.x=0
