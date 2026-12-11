from pathlib import Path
import sys,json,hashlib,numpy as np,bpy,math
from mathutils import Quaternion,Vector
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1];out=w/'polished-renders'/actor;model=out/(actor.replace('_','-')+'-authored.glb');bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups]
labels=[]
for o in meshes:
 for v in o.data.vertices:labels.append(o.vertex_groups[max(v.groups,key=lambda z:z.weight).group].name)
labels=np.array(labels)
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (s.evaluated_get(dg) for s in meshes)])
def pose(n,axis,angle):
 b=rig.pose.bones[n];u=(rig.matrix_world@b.bone.matrix_local).to_3x3().inverted()@Vector(axis);b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(u,angle)
report={'sha256':hashlib.sha256(model.read_bytes()).hexdigest()};rest=coords()
if actor=='house_that_cares':
 palms=sorted(n for n in set(labels) if n.startswith('palm.'));assert len(palms)==204
 count=0;lifts=[];worst=0
 for phase in range(4):
  lifted=palms[phase::4];still=palms[(phase+1)%4::4]
  for p in lifted:pose(p,[1,0,0],.82)
  moved=np.linalg.norm(coords()-rest,axis=1)*220
  for n in lifted:
   fingers=n.replace('palm.','curl.');q=np.median(moved[labels==fingers]);assert q>10,(n,q);lifts.append(float(q));count+=1
  for n in still:worst=max(worst,float(moved[labels==n.replace('palm.','curl.')].max()))
  assert moved[labels=='house'].max()<.001
  for n in lifted:pose(n,[1,0,0],0)
 assert worst<.001
 def door():
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();surfaces=[]
  for u in [.17,.20,.225]:
   for h in [35,72]:
    x=310+269*u;y=337+27*u-h;hit,p,nn,i,o,_=bpy.context.scene.ray_cast(dg,Vector(((x-380)/220,-3,(507*.96-y)/220)),Vector((0,1,0)));assert hit;surfaces.append(o.material_slots[o.data.polygons[i].material_index].material.name)
  return surfaces
 opened=door();pose('door',[0,0,1],-1.17);shut=door();assert all('Black inner ward' in a for a in opened) and all('Blackened oak' in a for a in shut),(opened,shut)
 report.update(independentHandsInFourPhases=count,medianFingertipTravelRange=[min(lifts),max(lifts)],stationaryHandsMaxMotion=worst,doorOpenSixSightlines=opened,doorShutSixSightlines=shut)
else:
 names=[f'bed.{side}.{i}' for side in 'LR' for i in range(6)];motion=[]
 for n in names:
  pose(n,[0,1,0],.49);shift=np.linalg.norm(coords()-rest,axis=1)*220;own=float(np.median(shift[labels==n+'.pillow']));others=np.logical_and(labels!=n,labels!=n+'.pillow');still=float(shift[others].max());assert own>11 and still<.001,(n,own,still);motion.append(own);pose(n,[0,1,0],0)
 report.update(independentFoldCount=12,pillowTravelRange=[min(motion),max(motion)],otherBedsMaxMotionBelowSourceUnits=.001)
(out/'encounter-pose-review.json').write_text(json.dumps(report,indent=2));print(report)
