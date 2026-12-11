from pathlib import Path
import bpy,numpy as np,json,hashlib
w=Path(__file__).resolve().parent;out=w/'polished-renders/keeper_beneath_grate';model=out/'keeper-beneath-grate-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in [src.evaluated_get(dg) for src in objs]])
labels=[];is_key=[]
for o in objs:
 keyverts=set()
 for f in o.data.polygons:
  if o.data.materials[f.material_index].name.startswith('Brass key reflection'):keyverts.update(f.vertices)
 for vert in o.data.vertices:
  group=max(vert.groups,key=lambda g:g.weight);labels.append(o.vertex_groups[group.group].name if group.weight>.99 else '');is_key.append(vert.index in keyverts)
labels=np.array(labels);is_key=np.array(is_key);first='cell.1.2.2';second='cell.1.3.3';assert is_key.any() and set(labels[is_key])=={first}
a,b=[rig.pose.bones[n] for n in (first,second)];delta=b.head-a.head;rest=coords()
for k,shift in [(a,delta),(b,-delta)]:k.location=k.bone.matrix_local.to_3x3().inverted()@shift
posed=coords();move=posed-rest;expected=np.array(rig.matrix_world.to_3x3()@delta)
errors=[float(np.max(np.linalg.norm(move[labels==first]-expected,axis=1))),float(np.max(np.linalg.norm(move[labels==second]+expected,axis=1))),float(np.max(np.linalg.norm(move[(labels!=first)&(labels!=second)],axis=1)))]
assert max(errors)<.0001,errors
(out/'key-exchange-review.json').write_text(json.dumps({'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'swappedCells':[first,second],'keyVertices':int(is_key.sum()),'keyOwnerCell':first,'translationWorldUnits':float(np.linalg.norm(expected)),'maximumErrors':errors},indent=2));print('Keyed square traded places with a second square:',int(is_key.sum()),'key vertices, maximum deviation',max(errors))
