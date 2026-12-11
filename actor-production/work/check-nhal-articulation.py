"""Verify the exported ward key seats against both gloves at rest and can follow the wielding arm."""
import json,bpy,numpy as np
from pathlib import Path
w=Path(__file__).resolve().parent;d=w/'polished-renders/gatewarden_nhal'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(d/'gatewarden-nhal-authored.glb'));bpy.context.view_layer.update()
body=max((o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis')),key=lambda o:len(o.data.vertices))
prop=bpy.data.objects['Nhal Without Shadow ward key'];helmet=bpy.data.objects['Nhal barred helmet'];rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
c,unit=json.loads((d/'rig-source/original-frame.json').read_text());c=np.array(c)
def coords(obj):
 bpy.context.view_layer.update();o=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
def xy(p):return np.column_stack((240+(p[:,0]-c[0])/unit,240-(p[:,2]-c[2])/unit))
rest=coords(body);staff=coords(prop);head=coords(helmet);h=np.ptp(rest[:,2]);body2=xy(rest);staff2=xy(staff);report={}
for name,point in [('upper grip',[211,169]),('lower grip',[217,205])]:
 # Compare actual exported surface vertices within each glove, in full XYZ.
 radius=np.linalg.norm(body2-point,axis=1)<7;sh=np.linalg.norm(staff2-point,axis=1)<5
 sep=np.linalg.norm(rest[radius][:,None,:]-staff[sh][None,:,:],axis=2).min(axis=1)/unit
 report[name]=dict(minimumInReferencePixels=float(sep.min()),verticesTouching=int((sep<2.4).sum()))
 assert sep.min()<2.5 and (sep<2.4).sum()>=2,(name,report[name])
for name,target in [('thigh.R','foot.R'),('thigh.L','foot.L'),('upper_arm.L','hand.L'),('upper_arm.R','hand.R'),('head','head')]:
 b=rig.pose.bones[name];b.rotation_mode='XYZ';b.rotation_euler.x=.3
 ids=[v.index for v in body.data.vertices if any(g.group==body.vertex_groups[target].index and g.weight>.55 for g in v.groups)]
 moving=np.linalg.norm(coords(helmet)-head,axis=1) if name=='head' else np.linalg.norm(coords(body)[ids]-rest[ids],axis=1)
 st=np.linalg.norm(coords(prop)-staff,axis=1)
 assert len(moving)>8 and np.median(moving)/h>.005 and ((np.max(st)/h>.02) if name=='upper_arm.R' else (np.max(st)/h<.001)),(name,len(moving),np.median(moving)/h,np.max(st)/h)
 report[name]={'targetVertices':len(moving),'targetTravelInBodyHeights':float(np.median(moving)/h),'staffMaxTravel':float(np.max(st)/h)};b.rotation_euler.x=0
(d/'ward-armor-pose-review.json').write_text(json.dumps(report,indent=2));print(report)
