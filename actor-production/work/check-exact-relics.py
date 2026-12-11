from pathlib import Path
import bpy,sys,json,numpy as np
w=Path(__file__).resolve().parent
for slug,prop in [('abbot_of_exact_words','halo'),('pause_inquisitor','lacuna'),('comma_blade','comma'),('vow_sweeper','broom'),('mute_porter','reliquary'),('exact_word_adept','apron')]:
 d=w/'actor-drafts/bestiary'/slug;model=d/(slug.replace('_','-')+'-rope.glb')
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model))
 rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 ob=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get(prop))
 def coords():
    bpy.context.view_layer.update();m=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());return np.array([tuple(m.matrix_world@v.co) for v in m.data.vertices])
 def ids(name):
    i=ob.vertex_groups[name].index;return [v.index for v in ob.data.vertices if any(g.group==i and g.weight>.99 for g in v.groups)]
 before=coords();height=np.ptp(before[:,2]);b=rig.pose.bones[prop];b.rotation_mode='XYZ';b.rotation_euler.x=.36
 after=coords();moved=np.linalg.norm(after-before,axis=1)/height;rel=ids(prop);other=ids('foot.R')
 drift=np.linalg.norm(after[rel]-after[rel[0]],axis=1)-np.linalg.norm(before[rel]-before[rel[0]],axis=1)
 record=dict(vertices=len(rel),travel=float(np.quantile(moved[rel],.9)),footMax=float(moved[other].max()),rigidityError=float(max(abs(drift))/height))
 assert len(rel)>12 and record['travel']>.008 and record['footMax']<.0001 and record['rigidityError']<.0001,(slug,record)
 (d/'relic-pose-review.json').write_text(json.dumps(record,indent=2));print(slug,prop,record)
