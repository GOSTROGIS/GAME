"""Measure the eight exported feet taking successive steps without disturbing the other seven."""
import bpy,json,hashlib,math
import numpy as np
from pathlib import Path
w=Path(__file__).resolve().parent
folder=w/'polished-renders/parish_that_walks'
model=folder/'parish-that-walks-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(model))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups]
indices=[]
for i in range(8):
    selections=[]
    for ob in meshes:
        group=ob.vertex_groups.get(f'leg.{i}.2')
        if group:
            ix=[v.index for v in ob.data.vertices if any(g.group==group.index and g.weight>.90 for g in v.groups)]
            if ix:selections.append((ob,np.array(ix)))
    assert selections,i
    indices.append(selections)
def positions():
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get();world={}
    for ob in meshes:
        ev=ob.evaluated_get(dg);p=np.empty(len(ev.data.vertices)*3,np.float32);ev.data.vertices.foreach_get('co',p)
        transform=np.array(ev.matrix_world);world[ob.name]=p.reshape(-1,3)@transform[:3,:3].T+transform[:3,3]
    return [np.concatenate([world[ob.name][ix] for ob,ix in selection]) for selection in indices]
rest=positions();report=[]
for i in range(8):
    hip=rig.pose.bones[f'leg.{i}.0'];knee=rig.pose.bones[f'leg.{i}.1']
    hip.rotation_mode=knee.rotation_mode='XYZ';hip.rotation_euler.x=.26;knee.rotation_euler.x=-.49
    posed=positions();distances=[float(np.quantile(np.linalg.norm(a-c,axis=1),.85)) for a,c in zip(rest,posed)]
    stationary=max(distances[:i]+distances[i+1:]);assert distances[i]>.015 and stationary<.0001,(i,distances)
    report.append(dict(foot=i,moved=distances[i],stationarySevenMax=stationary,vertices=len(rest[i])))
    hip.rotation_euler.x=knee.rotation_euler.x=0
(folder/'processional-gait-review.json').write_text(json.dumps({'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'eightStepSequence':report},indent=2))
print('All eight feet stepped individually; maximum stationary drift',max(p['stationarySevenMax'] for p in report))
