"""Reimport Nima's complete rig and check that the screen swings independently."""
import bpy,json
import numpy as np
from pathlib import Path
w=Path(__file__).resolve().parent
d=w/'actor-drafts/cast/nima_sorn_keeper_of_one_shadow'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(d/'nima-sorn-keeper-of-one-shadow-authored.glb'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def sample(ob):
    bpy.context.view_layer.update()
    obj=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])
screen=bpy.data.objects['Single shadow screen']
bar=bpy.data.objects['Upper hanging rail']
body=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
panel,rail,person=map(sample,[screen,bar,body]);height=np.ptp(person[:,2])
bone=rig.pose.bones['screen.hinge'];bone.rotation_mode='XYZ';bone.rotation_euler.y=.42
motion=np.linalg.norm(sample(screen)-panel,axis=1)/height
fixed=max(np.linalg.norm(sample(bar)-rail,axis=1).max(),np.linalg.norm(sample(body)-person,axis=1).max())/height
assert motion.max()>.11 and fixed<.0001,(motion.max(),fixed)
assert not bpy.data.actions
report={'maximumScreenTravelInBodyHeights':float(motion.max()),'maximumBodyOrUpperRailTravel':float(fixed),'animationClips':0}
(d/'screen-pose-review.json').write_text(json.dumps(report,indent=2))
print(report)
