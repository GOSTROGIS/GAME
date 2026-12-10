"""Articulate the Hawser Hand's four mooring pads and the free end of its hawser."""
import json
from pathlib import Path
import bpy
import numpy as np

folder=Path(__file__).resolve().parent/'actor-drafts/bestiary/hawser_hand'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(folder/'textured.glb'))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
def positions(obj):
    return np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])
p=positions(mesh)
local=p[:,[0,2,1]].copy()
local[:,2]*=-1
lo,span=local.min(0),np.ptp(local,axis=0)
q=(local-lo)/span
def world(v):
    x,z,depth=lo+span*np.asarray(v)
    return np.array([x,-depth,z])
rig=bpy.data.objects.new('Hawser Hand',bpy.data.armatures.new('Mooring digits and hawser'))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
groups=[]
def add(name,start,end,parent=None):
    b=rig.data.edit_bones.new(name)
    b.head,b.tail=world(start),world(end)
    if parent:b.parent=rig.data.edit_bones[parent]
    groups.append(name)
add('palm',(.41,.39,.57),(.41,.94,.48))
digits=[
 ('outer.port',[(.27,.64,.59),(.14,.46,.63),(.08,.24,.65),(.065,.18,.70)]),
 ('inner.port',[(.42,.64,.72),(.39,.44,.84),(.36,.14,.92),(.35,.065,.94)]),
 ('inner.starboard',[(.47,.64,.69),(.52,.44,.78),(.60,.14,.90),(.62,.065,.93)]),
 ('outer.starboard',[(.54,.60,.61),(.67,.51,.67),(.75,.29,.68),(.79,.19,.71)])]
cable=[(.53,.81,.43),(.61,.93,.38),(.72,.92,.4),(.87,.87,.45),
       (.96,.77,.55),(.98,.66,.62),(.94,.55,.68),(.88,.42,.73),
       (.90,.32,.79),(.955,.28,.81)]
segments=[]
def chain(prefix,points,names):
    parent='palm'
    for label,a,b in zip(names,points,points[1:]):
        name=prefix+'.'+label
        add(name,a,b,parent)
        segments.append((name,world(a),world(b)))
        parent=name
for name,points in digits:chain(name,points,['knuckle','shaft','pad'])
chain('hawser',cable,[str(i+1) for i in range(len(cable)-1)])
bpy.ops.object.mode_set(mode='OBJECT')
vg=[mesh.vertex_groups.new(name=name) for name in groups]
dist=[]
for name,a,b in segments:
    axis=b-a
    t=np.clip((p-a)@axis/(axis@axis),0,1)
    dist.append(np.linalg.norm(p-a-t[:,None]*axis,axis=1))
dist=np.array(dist).T
rank=np.argsort(dist,axis=1)[:,:3]
nearest=np.take_along_axis(dist,rank,axis=1)
def fade(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
for i,(x,h,depth) in enumerate(q):
    indices=rank[i]
    values=(nearest[i]**2+(.024*span[0])**2)**-3
    values/=values.sum()
    if indices[0]>=12:
        blend=fade((x-.53)/.17)
    else:
        blend=fade((.67-h)/.19)
    blend*=fade((.13*span[0]-nearest[i,0])/(.054*span[0]))
    vg[0].add([i],float(1-blend),'REPLACE')
    for index,weight in zip(indices,values):vg[index+1].add([i],float(blend*weight),'REPLACE')
matrix=mesh.matrix_world.copy()
mesh.parent=rig
mesh.matrix_world=matrix
mesh.modifiers.new('Hand articulation','ARMATURE').object=rig
bronze=bpy.data.materials.new('Oxidized bronze pad rims')
bronze.use_nodes=True
surface=bronze.node_tree.nodes.get('Principled BSDF')
surface.inputs['Base Color'].default_value=(.14,.088,.04,1)
surface.inputs['Metallic'].default_value=.72
surface.inputs['Roughness'].default_value=.56
for name,points in digits:
    # Fit the hardware to the actual pad's horizontal extent.
    tip=world(points[-1])
    vertices=p[(np.linalg.norm((p-tip)[:,:2],axis=1)<.085*span[0]) &
               (np.abs(p[:,2]-tip[2])<.07*span[1])]
    center=np.median(vertices,axis=0)
    radius=np.percentile(np.linalg.norm((vertices-center)[:,:2],axis=1),84)
    center[2]=np.percentile(vertices[:,2],67)
    bpy.ops.mesh.primitive_torus_add(major_segments=36,minor_segments=8,
        major_radius=float(radius),minor_radius=.0038*span[0],location=center)
    rim=bpy.context.object
    rim.name=name+' bronze ferrule'
    rim.data.materials.append(bronze)
    for face in rim.data.polygons:face.use_smooth=True
    matrix=rim.matrix_world.copy()
    rim.parent=rig
    rim.matrix_world=matrix
    rim.vertex_groups.new(name=name+'.pad').add(list(range(len(rim.data.vertices))),1,'REPLACE')
    rim.modifiers.new('Pad attachment','ARMATURE').object=rig
dest=folder/'hawser-hand-authored.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
mesh=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
def evaluated():
    bpy.context.view_layer.update()
    return positions(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
def attached(name):
    index=mesh.vertex_groups[name].index
    return [v.index for v in mesh.data.vertices if any(g.group==index and g.weight>.85 for g in v.groups)]
rest=evaluated()
tests=[(name+'.knuckle',name+'.pad') for name,_ in digits]+[('hawser.4','hawser.9')]
report={}
for name,tip in tests:
    bone=rig.pose.bones[name]
    bone.rotation_mode='XYZ'
    bone.rotation_euler.x=.35
    travel=np.linalg.norm(evaluated()-rest,axis=1)/span[0]
    ids=attached(tip)
    moved=float(np.median(travel[ids])) if ids else 0
    palm=float(np.median(travel[attached('palm')]))
    other=max(float(np.median(travel[attached(t)])) for _,t in tests if t!=tip)
    assert len(ids)>8 and moved>.025 and palm<.001 and other<.005,(name,len(ids),moved,palm,other)
    report[name]=dict(tipVertices=len(ids),medianTipTravel=moved,medianPalmTravel=palm,otherTipsMaxMedian=other)
    bone.rotation_euler.x=0
(folder/'mooring-pose-review.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
