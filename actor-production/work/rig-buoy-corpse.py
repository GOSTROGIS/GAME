"""Fit the Buoy Corpse's articulated tripod and hanging ballast to its iron shell."""
import bpy
import json
import numpy as np
from pathlib import Path

folder=Path(__file__).resolve().parent/'actor-drafts/bestiary/buoy_corpse'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(folder/'textured.glb'))
def coords(obj):
    return np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
p=coords(mesh)
local=p[:,[0,2,1]].copy()
local[:,2]*=-1
low,span=local.min(0),np.ptp(local,axis=0)
q=(local-low)/span
def point(v):
    x,z,back=low+np.array(v)*span
    return (x,-back,z)
rig=bpy.data.objects.new('Buoy Corpse',bpy.data.armatures.new('Ballast and tripod'))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,start,end,parent=None):
    b=rig.data.edit_bones.new(name)
    b.head,b.tail=point(start),point(end)
    if parent:b.parent=rig.data.edit_bones[parent]
bone('shell',(.5,.29,.55),(.52,.98,.47))
legs=[
 ('port',(.32,.37,.78),(.23,.19,.92),(.23,.075,.96)),
 ('aft',(.48,.36,.26),(.49,.18,.22),(.51,.01,.23)),
 ('starboard',(.66,.35,.7),(.81,.18,.78),(.85,.08,.83))]
ballasts=[
 ('ballast.port',(.20,.58,.43),(.09,.375,.40)),
 ('ballast.starboard',(.84,.55,.51),(.92,.35,.55))]
for name,hip,knee,toe in legs:
    bone(name+'.strut',hip,knee,'shell')
    bone(name+'.spike',knee,toe,name+'.strut')
for name,hinge,weight in ballasts:bone(name,hinge,weight,'shell')
bpy.ops.object.mode_set(mode='OBJECT')
groups={b.name:mesh.vertex_groups.new(name=b.name) for b in rig.data.bones}
def fade(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def weights(x,h,z):
    for name,hinge,weight in ballasts:
        # Each ballast swings outside the hull. The hinge fades into the shell.
        axis=np.clip((h-weight[1])/(hinge[1]-weight[1]),0,1)
        cx=weight[0]+axis*(hinge[0]-weight[0])
        if h>.31 and h<hinge[1] and abs(x-cx)<.095:
            amount=fade((hinge[1]-h)/.08)
            return {'shell':1-amount,name:amount}
    if h<.38:
        # The central iron keel lies between the three spikes.
        nearest=None
        for name,hip,knee,toe in legs:
            cx=np.interp(h,[toe[1],knee[1],hip[1]],[toe[0],knee[0],hip[0]])
            cz=np.interp(h,[toe[1],knee[1],hip[1]],[toe[2],knee[2],hip[2]])
            lateral=np.hypot(x-cx,(z-cz)*span[2]/span[0])
            if nearest is None or lateral<nearest[0]:nearest=(lateral,name,hip,knee)
        dist,name,hip,knee=nearest
        attach=fade((hip[1]+.012-h)/.055)*fade((.16-dist)/.06)
        tip=fade((knee[1]+.032-h)/.064)
        return {'shell':1-attach,name+'.strut':attach*(1-tip),name+'.spike':attach*tip}
    return {'shell':1.0}
for i,v in enumerate(q):
    for name,w in weights(*v).items():
        if w>0:groups[name].add([i],float(w),'REPLACE')
matrix=mesh.matrix_world.copy()
mesh.parent=rig
mesh.matrix_world=matrix
mesh.modifiers.new('Articulated ironwork','ARMATURE').object=rig
# The reference's lifting eye has a clear aperture which the reconstruction filled.
# Mount a real iron ring on the crown, just above the reconstructed socket.
crown=p[p[:,2]>p[:,2].max()-.012*span[1]].mean(axis=0)
radius=.021*span[1]
bpy.ops.mesh.primitive_torus_add(major_segments=40,minor_segments=10,
    major_radius=radius,minor_radius=.0048*span[1],
    location=(crown[0],crown[1],p[:,2].max()+radius*.69),
    rotation=(np.pi/2,.05,.27))
ring=bpy.context.object
ring.name='Crown lifting eye'
iron=bpy.data.materials.new('Weathered bronze ironwork')
iron.use_nodes=True
shader=iron.node_tree.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value=(.17,.105,.054,1)
shader.inputs['Metallic'].default_value=.77
shader.inputs['Roughness'].default_value=.55
ring.data.materials.append(iron)
for face in ring.data.polygons:face.use_smooth=True
world=ring.matrix_world.copy()
ring.parent=rig
ring.matrix_world=world
ring.vertex_groups.new(name='shell').add(list(range(len(ring.data.vertices))),1.,'REPLACE')
ring.modifiers.new('Shell attachment','ARMATURE').object=rig
dest=folder/'buoy-corpse-authored.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
mesh=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
def evaluated():
    bpy.context.view_layer.update()
    return coords(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=evaluated()
def strong(name):
    idx=mesh.vertex_groups[name].index
    return [v.index for v in mesh.data.vertices if any(g.group==idx and g.weight>.99 for g in v.groups)]
shell=strong('shell')
tests=[(name+'.strut',name+'.spike') for name,*_ in legs]+[(name,name) for name,*_ in ballasts]
report={}
for joint,tip in tests:
    b=rig.pose.bones[joint]
    b.rotation_mode='XYZ'
    b.rotation_euler.x=.4
    travel=np.linalg.norm(evaluated()-rest,axis=1)/span[1]
    ids=strong(tip)
    peak=float(max(travel[shell]))
    moved=float(np.median(travel[ids]))
    assert len(ids)>15 and moved>.018 and peak<.002,(joint,len(ids),moved,peak)
    report[joint]=dict(tipVertices=len(ids),medianTravel=moved,maximumShellTravel=peak)
    b.rotation_euler.x=0
(folder/'tripod-pose-review.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
