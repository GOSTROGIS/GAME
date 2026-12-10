from pathlib import Path
import bpy
import numpy as np

work=Path(__file__).resolve().parent
model=work/'actor-drafts/bestiary/cairn_maggot/rig-draft.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(model))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def coords():
    bpy.context.view_layer.update()
    evaluated=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return np.array([tuple(evaluated.matrix_world @ v.co) for v in evaluated.data.vertices])
def ids(name):
    index=mesh.vertex_groups[name].index
    return [v.index for v in mesh.data.vertices if any(g.group==index and g.weight>.75 for g in v.groups)]
rest=coords()
span=np.ptp(rest,axis=0).max()
for joint,tip,axis in [('tail.1','tail.4',2),('leg.1','leg.1',0)]:
    bone=rig.pose.bones[joint]
    bone.rotation_mode='XYZ'
    bone.rotation_euler[axis]=.38
    travel=np.linalg.norm(coords()-rest,axis=1)/span
    target=ids(tip)
    assert len(target)>10 and np.median(travel[target])>.012
    assert np.median(travel[ids('shell')])<1e-5
    print(joint,len(target),'vertices median displacement',round(np.median(travel[target]),4),'body lengths')
    bone.rotation_euler[axis]=0
