"""Measure triangle-edge stretch on the final exported bell creatures in a combined step."""
import bpy,json,numpy as np
from pathlib import Path
w=Path(__file__).resolve().parent
for name in ['dusk_toll_collector','verdigris_ringer']:
    d=w/'actor-drafts/bestiary'/name
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(d/(name.replace('_','-')+'-authored.glb')))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    mesh=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
    def points():
        bpy.context.view_layer.update()
        ob=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        return np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices])
    edges=np.array([e.vertices[:] for e in mesh.data.edges])
    def lengths(p):return np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)
    rest=lengths(points())
    for b,angle in [('arm.port.upper',.26),('arm.starboard.upper',-.22),('leg.port.upper',-.24),('leg.starboard.upper',.28),('toll.bell',.38)]:
        joint=rig.pose.bones[b];joint.rotation_mode='XYZ';joint.rotation_euler.x=angle
    valid=rest>1.e-5;ratio=lengths(points())[valid]/rest[valid]
    result={'edges':len(ratio),'overDouble':int((ratio>2).sum()),'maxStretch':float(ratio.max()),'p99':float(np.quantile(ratio,.99))}
    assert np.all(np.isfinite(ratio))
    (d/'step-strain-review.json').write_text(json.dumps(result,indent=2))
    print(name,result)
