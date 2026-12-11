from pathlib import Path
import bpy,sys,json,hashlib,numpy as np,math
from mathutils import Vector,Quaternion
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1];out=w/'polished-renders'/actor;model=out/(actor.replace('_','-')+'-authored.glb');bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
report={'sha256':hashlib.sha256(model.read_bytes()).hexdigest()}
if actor=='marrow_factor':
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups];gs=[]
 for o in obs:
  for v in o.data.vertices:gs.append(o.vertex_groups[max(v.groups,key=lambda z:z.weight).group].name)
 gs=np.array(gs)
 def coords():
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (a.evaluated_get(dg) for a in obs)])
 rest=coords();names=['bead.%d.%d'%(j,k) for j in range(5) for k in range(3)]
 for name in names:
  b=rig.pose.bones[name];axis=(rig.matrix_world@b.bone.matrix_local).to_3x3().inverted()@Vector((116/220,0,3.6/220));b.location=axis
 new=coords();delta=(new-rest)*220;centroids=[315+220*float(np.median(new[gs==name,0])) for name in names];distances=[float(np.linalg.norm(np.median(delta[gs==name],axis=0))) for name in names];others=np.max(np.linalg.norm(delta[~np.isin(gs,names)],axis=1))
 assert min(distances)>115.9 and others<.001 and min(centroids)>340 and max(centroids)<433,(distances,others,centroids)
 dorsal=float(np.min(rest[np.isin(gs,['vertebra.1','vertebra.2']),1])*220);beadBack=float(np.max(rest[np.isin(gs,names),1])*220);assert dorsal-beadBack>1
 report.update(movedCounters=len(names),travelSourceUnits=distances,unchangedFrameMaxMotion=float(others),counterRightCenters=centroids,clearanceBehindCounters=dorsal-beadBack)
else:
 def test():
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();out=[]
  for x,y in [(176,216),(464,214)]:
   samples=[]
   for u in [-8,0,8]:
    for v in [-11,0,11]:
     p=Vector(((x+u-315)/220,-2,(420*.96-y-v)/220));hit=bpy.context.scene.ray_cast(dg,p,Vector((0,1,0)))[0];samples.append(hit)
   out.append(sum(samples))
  return out
 rest=test();assert rest==[0,0],rest
 for delta in [14,25,40,60,85,110]:
  for j in range(7):
   b=rig.pose.bones['girdle.'+str(j)];axis=(rig.matrix_world@b.bone.matrix_local).to_3x3().inverted()@Vector((0,1,0));b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(axis,math.radians(delta*(j+1)*.46*(-1)**j))
  closed=test()
  if min(closed)>=7:break
 assert min(closed)>=7,closed
 for j in range(7):rig.pose.bones['girdle.'+str(j)].rotation_quaternion.identity()
 assert test()==rest
 report.update(openRaysPerSocket=[9,9],blockedRaysInRollingStance=closed,independentGirdleTurnsDegrees=[delta*(j+1)*.46*(-1)**j for j in range(7)],restoredAfterRealignment=True)
(out/'encounter-pose-review.json').write_text(json.dumps(report,indent=2));print(report)
