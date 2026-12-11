from pathlib import Path
import bpy,numpy as np,json,hashlib
w=Path(__file__).resolve().parent;p=w/'polished-renders/orchard_below';model=p/'orchard-below-authored.glb';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups and o.visible_get()]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();pp=[]
 for src in obs:
  o=src.evaluated_get(dg);vv=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',vv);M=np.array(o.matrix_world);pp.append(vv.reshape(-1,3)@M[:3,:3].T+M[:3,3])
 return np.vstack(pp)
gs=np.array([o.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for o in obs for v in o.data.vertices]);rest=coords();report={}
for i in range(1,4):
 n=f'graft.{i}';b=rig.pose.bones[n];b.scale=(.002,.002,.002);pp=coords();sel=gs==n;span0=np.linalg.norm(np.ptp(rest[sel],axis=0));span1=np.linalg.norm(np.ptp(pp[sel],axis=0));ratio=span1/span0;oth=np.linalg.norm(rest[~sel]-pp[~sel],axis=1).max();assert ratio<.0021 and oth<1e-5;report[n]=dict(remainingSpan=ratio,unrelatedDrift=oth);b.scale=(1,1,1)
f=p/'encounter-pose-review.json';r=json.loads(f.read_text());assert r['sha256']==hashlib.sha256(model.read_bytes()).hexdigest();r['severedGrafts']=report;f.write_text(json.dumps(r,indent=2));print(report)
