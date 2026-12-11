from pathlib import Path
import bpy,sys,json,hashlib,numpy as np
from mathutils import Vector,Quaternion
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1];out=w/'polished-renders'/actor;model=out/(actor.replace('_','-')+'-authored.glb')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups];groups=[];cordmask=[];wm=[]
for o in meshes:
 cord_ids=set();
 for face in o.data.polygons:
  m=o.data.materials[face.material_index]
  if m and ('examination cord' in m.name or 'red cord twist' in m.name):cord_ids.update(face.vertices)
 for v in o.data.vertices:
  gs={o.vertex_groups[z.group].name:z.weight for z in v.groups};groups.append(max(gs,key=gs.get));wm.append(gs.get('cord.draw',0))
  cordmask.append(v.index in cord_ids)
groups=np.array(groups);wm=np.array(wm);cordmask=np.array(cordmask)
def xyz():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();p=np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (m.evaluated_get(dg) for m in meshes)])
 return np.column_stack((220+p[:,0]*220,660*.96-p[:,2]*220,p[:,1]*220))
def turn(n,axis,t):
 b=rig.pose.bones[n];axis=(rig.matrix_world@b.bone.matrix_local).to_3x3().inverted()@Vector(axis);b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(axis,t)
rest=xyz();report={'sha256':hashlib.sha256(model.read_bytes()).hexdigest()}
if actor=='wax_nurse':
 mask=np.isin(groups,['candle','flame']);turn('candle',(0,1,0),.14);turn('flame',(0,1,0),-.30);new=xyz();d=np.linalg.norm(new-rest,axis=1)
 wax=new[(groups=='candle')&(new[:,1]>169)];flame=new[groups=='flame'];assert d[groups=='apron'].max()<.0001 and d[groups=='flame'].max()>5 and min(wax[:,0])>171 and max(wax[:,0])<232 and flame[:,0].min()>168 and flame[:,0].max()<227
 assert min(wax[:,2])>-25 and max(wax[:,2])<17 and max(flame[:,2])<17
 report.update(flamePeakMotion=d[groups=='flame'].max(),fixedApronMaxTravel=d[groups=='apron'].max(),swingWaxBounds=[wax.min(axis=0).tolist(),wax.max(axis=0).tolist()],swingFlameBounds=[flame.min(axis=0).tolist(),flame.max(axis=0).tolist()])
else:
 b=rig.pose.bones['cord.draw'];b.location=(rig.matrix_world@b.bone.matrix_local).to_3x3().inverted()@Vector((0,0,46/220));new=xyz();d=np.linalg.norm(new-rest,axis=1)
 core=wm>.03;ends=(wm<.0001)&cordmask
 def polyline(p):
  pts=[]
  for x in np.linspace(145,277,24):
   line=p[cordmask&(abs(p[:,0]-x)<3)]
   assert len(line);pts.append(np.mean(line,axis=0))
  return float(np.sum(np.linalg.norm(np.diff(pts,axis=0),axis=1)))
 start=polyline(rest);finish=polyline(new);mid=cordmask&(abs(rest[:,0]-211)<3);oldmid=np.mean(rest[mid,1]);newmid=np.mean(new[mid,1]);fixed=d[~cordmask].max();pins=d[ends].max()
 assert start-finish>24 and oldmid-newmid>44 and fixed<.001 and pins<.001,(start,finish,oldmid,newmid,fixed,pins)
 report.update(slackCenterlineLength=start,tightCenterlineLength=finish,middleLift=oldmid-newmid,endpointMaxTravel=pins,coatAndArmsMaxTravel=fixed)
(out/'encounter-pose-review.json').write_text(json.dumps(report,indent=2));print(report)

