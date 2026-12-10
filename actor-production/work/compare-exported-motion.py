"""Compare an exported trial on the exact hand, foot and head points of its predecessor."""
import bpy,json,sys
import numpy as np
from pathlib import Path
from mathutils.kdtree import KDTree
base,candidate,report=sys.argv[sys.argv.index('--')+1:]
segments=[('upper_arm.L','hand.L'),('upper_arm.R','hand.R'),('thigh.L','foot.L'),('thigh.R','foot.R'),('chest','head')]
targets={};metrics={}
for stage,path in [('previous',base),('trial',candidate)]:
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(Path(path).resolve()))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis'))
    def vertices():
        bpy.context.view_layer.update()
        ob=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        return np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices])
    rest=vertices();height=np.ptp(rest[:,2])
    if stage=='trial':
        tree=KDTree(len(rest))
        for i,point in enumerate(rest):tree.insert(point,i)
        tree.balance()
    for joint,distal in segments:
        if stage=='previous':
            group=mesh.vertex_groups[distal].index
            ids=[v.index for v in mesh.data.vertices if any(g.group==group and g.weight>.65 for g in v.groups)]
            targets[distal]=rest[ids][::max(1,len(ids)//200)]
        anchors=targets[distal]
        if len(anchors)<8:
            metrics.setdefault(distal,{})[stage]=None;continue
        if stage=='trial':
            nearby=[tree.find(x) for x in anchors]
            assert max(x[2] for x in nearby)<height*.001,(path,distal)
            indices=[x[1] for x in nearby]
        else:indices=ids[::max(1,len(ids)//200)]
        bone=rig.pose.bones[joint];bone.rotation_mode='XYZ';bone.rotation_euler.x=.4
        posed=vertices()
        travel=np.linalg.norm(posed[indices]-rest[indices],axis=1)/height
        metrics.setdefault(distal,{})[stage]=float(np.median(travel))
        bone.rotation_euler.x=0
ok=all(m['previous'] is not None and m['trial'] is not None and m['trial']>=max(.02,.8*m['previous']) for m in metrics.values())
Path(report).write_text(json.dumps({'preserved':ok,'regions':metrics},indent=2))
print('Matched region movement:',ok,metrics)
