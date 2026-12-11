from pathlib import Path
import bpy,numpy as np,math,json,hashlib
from mathutils import Vector,Quaternion
w=Path(__file__).resolve().parent;k='destination_erased';p=w/'polished-renders'/k;model=p/'destination-erased-authored.glb';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get() and o.vertex_groups]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();pts=[]
 for ob in obs:
  o=ob.evaluated_get(dg);v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v);mat=np.asarray(o.matrix_world);pts.append(v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3])
 return np.vstack(pts)
gs=np.array([o.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for o in obs for v in o.data.vertices]);rest=coords();report={};height=float(np.ptp(rest[:,2]));joints=[b.name for b in rig.pose.bones if b.name.startswith(('axle.','procession.','arrival.bell.'))]
for key in joints:
 b=rig.pose.bones[key];b.rotation_mode='QUATERNION';wheel=not key.startswith('arrival.');b.rotation_quaternion=Quaternion(Vector((0,1,0)) if wheel else Vector((1,0,0)),.67);pp=coords();sel=gs==key;other=~sel;diff=np.linalg.norm(pp-rest,axis=1);travel=float(np.quantile(diff[sel],.9));drift=float(np.max(diff[other]));assert travel>.01 and drift<2e-5,(key,travel,drift)
 rr=dict(travel=travel,travelAsFractionOfHeight=travel/height,otherControlsPeak=drift)
 if wheel:
  ax=np.array((rig.matrix_world.to_3x3()@(b.bone.tail_local-b.bone.head_local)).normalized());org=np.array(rig.matrix_world@b.bone.head_local);r0=np.linalg.norm(np.cross(rest[sel]-org,ax),axis=1);r1=np.linalg.norm(np.cross(pp[sel]-org,ax),axis=1);err=float(np.max(abs(r0-r1)));assert err<5e-5,(key,err);rr['peakAxialRadiusDrift']=err
 report[key]=rr;b.rotation_quaternion=Quaternion()
assert len(joints)==47 and len([n for n in joints if n.startswith('axle.')])==15;bpy.context.view_layer.update()
pa=rig.matrix_world@rig.data.bones['axle.01'].head_local;pb=rig.matrix_world@rig.data.bones['axle.15'].head_local;pc=rig.matrix_world@rig.data.bones['axle.11'].head_local;sx=(pb.x-pa.x)/(551-50);sz=(pc.z-pa.z)/(322-284)
dg=bpy.context.evaluated_depsgraph_get();sight={}
for lab,cam in [('front',(0,-1,0)),('combat',(.6,-1,.62))]:
 direct=Vector(cam).normalized();good=0;total=0
 for xx in (254,262,270,278,286):
  for yy in (138,153,168,183,198,213,228):
   end=Vector((pa.x+(xx-50)*sx,-.448+sx*.46*(xx-270)+.024,pa.z+(322-yy)*sz));hit,co,normal,face,o,_=bpy.context.scene.ray_cast(dg,end+direct*2,-direct);total+=1
   if hit and o.data.materials[o.data.polygons[face].material_index].name.startswith('Blank road beyond'):good+=1
 assert good>=24,(lab,good,total);sight[lab]=dict(unobstructed=good,sampled=total)
fp=hashlib.sha256(model.read_bytes()).hexdigest();extra=dict(originalAxles=15,originalBells=4,addedProcessionalAxles=28,roadSightlines=sight)
for f,dat in [('anatomy-pose-review.json',dict(controls=report,geometry=extra)),('encounter-pose-review.json',dict(articulation=report,geometry=extra))]:(p/f).write_text(json.dumps(dict(sha256=fp,**dat),indent=2))
print(fp,len(joints),'independent controls',sight)
