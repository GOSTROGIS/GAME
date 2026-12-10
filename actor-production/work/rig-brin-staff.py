"""Bind Brin's carried staff to the grip and verify rigidity through the exported skin."""
from pathlib import Path
import bpy, numpy as np,json
w=Path(__file__).resolve().parent
d=w/'actor-drafts/cast/brin_oss_return_water_carrier'
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    return (next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis')),
            next(o for o in bpy.context.scene.objects if o.type=='ARMATURE'))
def positions(obj):
    bpy.context.view_layer.update()
    ob=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices])
def projection(points):
    q=(points-points.min(0))/np.ptp(points,axis=0)
    return 105+268*q[:,0],447-417*q[:,2]
mesh,rig=load(d/'landmark-torso-inset-rig.glb')
rest=positions(mesh)
x,y=projection(rest)
wrist=max(('hand.L','hand.R'),key=lambda n:(rig.matrix_world@rig.data.bones[n].head_local).x)
side=wrist[-1]
# The shaft and head lie beyond the sleeve silhouette. Blend only in the grip.
border=np.interp(y,[30,150,177,184,205,218,447],[281,283,290,305,303,293,291])
influence=np.clip((x-border)/7,0,1)
influence=influence**2*(3-2*influence)
hand=mesh.vertex_groups[wrist]
for idx in np.flatnonzero(influence):
    v=mesh.data.vertices[idx];wgt=influence[idx]
    current={g.group:g.weight for g in v.groups}
    for gid,old in current.items():
        mesh.vertex_groups[gid].remove([int(idx)])
    # glTF supports four weights on this runtime.
    next_weights={gid:old*(1-wgt) for gid,old in current.items()}
    next_weights[hand.index]=next_weights.get(hand.index,0)+wgt
    weights=sorted(next_weights.items(),key=lambda item:-item[1])[:4]
    total=sum(v for _,v in weights)
    for gid,value in weights:
        if value>0:mesh.vertex_groups[gid].add([int(idx)],value/total,'REPLACE')
dest=d/'brin-oss-return-water-carrier-authored.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
mesh,rig=load(dest)
rest=positions(mesh);height=np.ptp(rest[:,2]);x,y=projection(rest)
shaft=(y>220)&(x>307)
head=(y<178)&(x>300)
ids=np.flatnonzero(shaft|head)[::5]
assert shaft.sum()>50 and head.sum()>50
report={}
for joint in ['upper_arm.'+side,'forearm.'+side,'hand.'+side]:
    bone=rig.pose.bones[joint];bone.rotation_mode='XYZ';bone.rotation_euler.x=.4
    moved=positions(mesh)
    # Kabsch fit against the whole staff catches bowing and offsets at either end.
    a=rest[ids];b=moved[ids];ac=a-a.mean(0);bc=b-b.mean(0)
    u,_,vh=np.linalg.svd(ac.T@bc);rotation=u@vh
    residual=np.linalg.norm(ac@rotation-bc,axis=1)/height
    travel=np.linalg.norm(b-a,axis=1)/height
    report[joint]={'staffSamples':len(ids),'maxRigidFitError':float(residual.max()),'peakTravel':float(travel.max())}
    worst=ids[np.argmax(residual)];print('Worst point',x[worst],y[worst],[(mesh.vertex_groups[g.group].name,g.weight) for g in mesh.data.vertices[int(worst)].groups])
    assert residual.max()<.001 and travel.max()>.03,(joint,report[joint])
    bone.rotation_euler.x=0
(d/'staff-grip-review.json').write_text(json.dumps(report,indent=2))
print(report)


