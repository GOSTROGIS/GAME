"""Exercise exported rigs without storing any animation on the actors."""
from pathlib import Path
import json
import bpy
import numpy as np

work=Path(__file__).resolve().parent
summary={}
for subject in ['hush_monk','dust_novice']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    folder=work/'actor-drafts'/'bestiary'/subject
    model=folder/(subject.replace('_','-')+'-authored.glb')
    bpy.ops.import_scene.gltf(filepath=str(model))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    def sample():
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        points=[]
        for ob in meshes:
            obj=ob.evaluated_get(graph)
            buf=np.empty(3*len(obj.data.vertices),np.float32)
            obj.data.vertices.foreach_get('co',buf)
            matrix=np.array(obj.matrix_world)
            points.append(buf.reshape(-1,3)@matrix[:3,:3].T+matrix[:3,3])
        return np.vstack(points)
    def selected(joint):
        ids=[]; offset=0
        for ob in meshes:
            group=ob.vertex_groups.get(joint)
            if group and ob.name.startswith(joint+' '):
                ids.extend(offset+v.index for v in ob.data.vertices if any(g.group==group.index and g.weight>.99 for g in v.groups))
            offset+=len(ob.data.vertices)
        return ids
    rest=sample();height=np.ptp(rest[:,2])
    results={}
    for joint,end,other in [('arm.L','hand.L','hand.R'),('arm.R','hand.R','hand.L'),
                            ('thigh.L','foot.L','foot.R'),('thigh.R','foot.R','foot.L')]:
        pivot=rig.pose.bones[joint]
        pivot.rotation_mode='XYZ'
        pivot.rotation_euler.x=.55
        travel=np.linalg.norm(sample()-rest,axis=1)/height
        tip=selected(end);opposite=selected(other)
        assert len(tip)>50 and len(opposite)>50
        motion=float(np.median(travel[tip]))
        stationary=float(travel[opposite].max())
        assert motion>.025 and stationary<1e-4,(subject,joint,motion,stationary)
        results[joint]=dict(medianTipTravelInBodyHeights=round(motion,4),maximumOppositeTravel=round(stationary,7))
        pivot.rotation_euler.x=0
    summary[subject]=results
print(json.dumps(summary))
(work.parent/'outputs/hush-order-mobility.json').write_text(json.dumps(summary,indent=2))
