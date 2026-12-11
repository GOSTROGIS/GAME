from pathlib import Path
import bpy,sys,json,hashlib
import numpy as np
from mathutils import Vector
p=Path(__file__).resolve().parent/'polished-renders/folded_registrar';model=p/'folded-registrar-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');models=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get() and o.vertex_groups]
def verts():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (m.evaluated_get(dg) for m in models)])
groups=np.array([o.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for o in models for v in o.data.vertices])
rest=verts();metrics={}
for name in ('left','right','ceiling','floor','rear','door'):
 b=rig.pose.bones['panel.'+name];ax=(rig.matrix_world@b.tail)-(rig.matrix_world@b.head);ax=np.array(ax.normalized());origin=np.array(rig.matrix_world@b.head)
 sel=groups==b.name;before=rest[sel]-origin;rad=np.linalg.norm(np.cross(before,ax),axis=1);b.rotation_mode='XYZ';b.rotation_euler.y=.75;after=verts();drift=float(np.max(np.abs(np.linalg.norm(np.cross(after[sel]-origin,ax),axis=1)-rad)));travel=float(np.quantile(np.linalg.norm(after[sel]-rest[sel],axis=1),.9));still=float(np.max(np.linalg.norm(after[groups=='cage']-rest[groups=='cage'],axis=1)));assert drift<1e-5 and travel>.08 and still<1e-5
 metrics[name]=dict(hingeTravel=travel,radialError=drift,frameDrift=still);b.rotation_euler.y=0
receipt=p/'encounter-pose-review.json';r=json.loads(receipt.read_text());assert r['sha256']==hashlib.sha256(model.read_bytes()).hexdigest();r['roomFoldHingesAt43Degrees']=metrics;receipt.write_text(json.dumps(r,indent=2));print('Passed six rigid hinges',json.dumps(metrics))

