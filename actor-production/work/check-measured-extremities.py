"""Check extremity movement and cross-body isolation on a reimported cast export."""
from pathlib import Path
import bpy,numpy as np,sys,json
w=Path(__file__).resolve().parent;s=sys.argv[-1];d=w/'polished-renders'/s
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(d/(s.replace('_','-')+'-cast-rig.glb')))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups]
def points():
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();v=[]
    for src in objects:
        o=src.evaluated_get(dg);p=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',p);m=np.array(o.matrix_world);v.append(p.reshape(-1,3)@m[:3,:3].T+m[:3,3])
    return np.vstack(v)
labels=[]
for o in objects:
    for v in o.data.vertices:
        best=max(v.groups,key=lambda g:g.weight)
        labels.append(o.vertex_groups[best.group].name if best.weight>.70 else '')
labels=np.array(labels);rest=points();h=np.ptp(rest[:,2]);tested={}
for side,opp in [('R','L'),('L','R')]:
    for driver,target,other in [('upper_arm','hand','hand'),('hand','hand','hand'),('thigh','foot','foot'),('shin','foot','foot')]:
        joint=driver+'.'+side;group=target+'.'+side;ids=labels==group;still=labels==other+'.'+opp
        b=rig.pose.bones[joint];b.rotation_mode='XYZ';b.rotation_euler.x=.36;delta=np.linalg.norm(points()-rest,axis=1)/h
        travel=float(np.quantile(delta[ids],.85)) if ids.any() else 0
        drift=float(np.quantile(delta[still],.85)) if still.any() else 1
        assert ids.sum()>8 and travel>(.0015 if driver=='hand' else .012) and drift<.004,(s,joint,int(ids.sum()),travel,drift)
        tested[joint]={'distal':group,'vertices':int(ids.sum()),'travel':travel,'oppositeDrift':drift}
        b.rotation_euler.x=0
(d/'cast-pose-review.json').write_text(json.dumps(tested,indent=2));print(len(tested),'isolated controls')
