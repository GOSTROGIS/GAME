from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector,Quaternion
p=Path(__file__).resolve().parent/'polished-renders/lung_tax_office';model=p/'lung-tax-office-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups and o.visible_get()]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (m.evaluated_get(dg) for m in obs)])
gs=np.array([o.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for o in obs for v in o.data.vertices]);rs=coords();test={}
for i in range(3):
 key='vent.'+str(i);b=rig.pose.bones[key];b.rotation_mode='QUATERNION';local=b.bone.matrix_local.to_3x3().inverted()@Vector((0,1,0));b.rotation_quaternion=Quaternion(local,1.0);pp=coords()
 other=np.isin(gs,['vent.'+str((i+1)%3),'vent.'+str((i+2)%3),'foundation']);drift=float(np.max(np.linalg.norm(pp[other]-rs[other],axis=1)));travel=float(np.quantile(np.linalg.norm(pp[gs==key]-rs[gs==key],axis=1),.9));assert drift<1e-5 and travel>.1,(drift,travel);test[key]=[travel,drift];b.rotation_quaternion=Quaternion()
rack={s: int(np.count_nonzero(gs==s)) for s in set(gs) if s.startswith('coat.')};assert len(rack)==48 and min(rack.values())>1000
receipt=p/'encounter-pose-review.json';r=json.loads(receipt.read_text());assert r['sha256']==hashlib.sha256(model.read_bytes()).hexdigest();r['threeIndependentDamperPoses']=test;r['verifiedRackVertexCounts']=rack;receipt.write_text(json.dumps(r,indent=2));print('Verified three vent reversals, zero unrelated drift, 48 populated coat racks',test)
