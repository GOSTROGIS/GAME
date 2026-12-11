from pathlib import Path
import sys,hashlib,json,bpy,numpy as np
from mathutils import Vector,Quaternion
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1];out=w/'polished-renders'/actor;model=out/(actor.replace('_','-')+'-authored.glb');bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups];groups=[]
for o in obs:
 for v in o.data.vertices:groups.append(o.vertex_groups[max(v.groups,key=lambda z:z.weight).group].name)
groups=np.array(groups)
def xyz():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (m.evaluated_get(dg) for m in obs)])*220
def setpos(name,d):
 b=rig.pose.bones[name];b.location=(rig.matrix_world@b.bone.matrix_local).to_3x3().inverted()@(Vector(d)/220)
def turn(name,axis,t):
 b=rig.pose.bones[name];u=(rig.matrix_world@b.bone.matrix_local).to_3x3().inverted()@Vector(axis);b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(u,t)
rest=xyz();report={'sha256':hashlib.sha256(model.read_bytes()).hexdigest()}
if actor=='eastmost_penitent':
 for j in range(7):setpos('stratum.'+str(j),[-24,0,0])
 delta=xyz()-rest;moving=np.char.startswith(groups,'stratum.');assert np.max(abs(delta[moving]-[-24,0,0]))<.001 and np.max(abs(delta[~moving]))<.001
 for j in range(7):setpos('stratum.'+str(j),[0,0,0])
 setpos('index.0',[19,0,0]);delta=xyz()-rest;finger=np.char.startswith(groups,'index.');assert np.max(abs(delta[finger]-[19,0,0]))<.001 and np.max(abs(delta[~finger]))<.001
 report.update(westwardStratumMotion=24,fixedKneesAndShadowMaxTravel=float(np.max(abs(delta[~finger]))),severanceJointSeparation=19,verifiedDistalPhalanges=len(set(groups[finger])))
else:
 gains=[]
 for side,other in [('left','right'),('right','left')]:
  turn('channel.'+side+'.3',(1,0,0),.71);turn('channel.'+side+'.4',(1,0,0),-.26)
  d=xyz()-rest;toes=np.char.startswith(groups,'toe.'+side);opp=np.char.startswith(groups,'toe.'+other);lift=float(np.median(d[toes,2]));planted=float(np.max(abs(d[opp])));assert lift>4 and planted<.001,(side,lift,planted)
  gains.append({'side':side,'toeLift':lift,'otherFootPeak':planted});turn('channel.'+side+'.3',(1,0,0),0);turn('channel.'+side+'.4',(1,0,0),0)
 setpos('horizon',[25,0,0]);d=xyz()-rest;assert np.max(abs(d-[25,0,0]))<.001
 report.update(walkingChannels=gains,bodyTravelWithAllGateMarkers=25,relativeLandmarkDrift=float(np.max(abs(d-[25,0,0]))))
(out/'encounter-pose-review.json').write_text(json.dumps(report,indent=2));print(report)
