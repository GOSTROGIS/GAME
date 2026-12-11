"""Test independent movement on the reimported Gardener GLB, including the root clusters."""
import json,sys
from pathlib import Path
import bpy,numpy as np
w=Path(__file__).resolve().parent;d=w/'polished-renders/nerve_gardener'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(d/'nerve-gardener-authored.glb'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups]
def positions():
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();coords=[]
    for ob in objects:
        o=ob.evaluated_get(dg); p=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',p);m=np.asarray(o.matrix_world);coords.append(p.reshape(-1,3)@m[:3,:3].T+m[:3,3])
    return np.vstack(coords)
labels=np.array([o.vertex_groups[max(v.groups,key=lambda a:a.weight).group].name for o in objects for v in o.data.vertices])
rest=positions();height=np.ptp(rest[:,2]);receipts={}
tests=[('crown','crown','brush.R'),('chest','crown','brush.R')]
for side,opposite in [('L','R'),('R','L')]:
    tests.extend([(joint+'.'+side,'palm.'+side,'palm.'+opposite) for joint in ['arm','forearm','palm']])
    tests.extend([(joint+'.'+side,'brush.'+side,'brush.'+opposite) for joint in ['hip','brush']])
for i in range(5):
    tests.extend([(f'{part}.{i}',f'tip.{i}',f'tip.{(i+1)%5}') for part in ['root','tip']])
for joint,distal,stationary in tests:
    b=rig.pose.bones[joint];b.rotation_mode='XYZ';b.rotation_euler.x=.34
    travel=np.linalg.norm(positions()-rest,axis=1)/height
    moved=float(np.quantile(travel[labels==distal],.85));drift=float(np.median(travel[labels==stationary]))
    assert moved>.006 and drift<.0008,(joint,moved,drift)
    receipts[joint]={'distal':distal,'movingDistance':moved,'stationary':stationary,'medianDrift':drift}
    b.rotation_euler.x=0
(d/'root-pose-review.json').write_text(json.dumps(receipts,indent=2));print(len(receipts),'independent controls verified')
