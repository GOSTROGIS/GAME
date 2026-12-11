from pathlib import Path
import bpy,json,sys,hashlib,numpy as np
from mathutils import Vector,Quaternion
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1];out=w/'polished-renders'/actor;model=out/(actor.replace('_','-')+'-authored.glb')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');groups=[];objects=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH' or not o.vertex_groups:continue
 objects.append(o)
 for v in o.data.vertices:
  g=max(v.groups,key=lambda x:x.weight);groups.append(o.vertex_groups[g.group].name if g.weight>.8 else '')
groups=np.array(groups)
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (obj.evaluated_get(dg) for obj in objects)])
rest=coords();report={'sha256':hashlib.sha256(model.read_bytes()).hexdigest()}
if actor=='aisle_floater':
 b=rig.pose.bones['body'];delta=Vector((.35,0,0));b.location=b.bone.matrix_local.to_3x3().inverted()@delta
 travel=coords()-rest;moving=[float(np.max(np.linalg.norm(travel[groups==n]-np.array(delta),axis=1))) for n in ['body','pew.0','pew.1','mask','talon.1.3']]
 fixed=[float(np.max(np.linalg.norm(travel[groups==n],axis=1))) for n in ['ripple.0','ripple.1']]
 assert max(moving)<1e-5 and max(fixed)<1e-5,(moving,fixed)
 report.update(aisleTravel=.35,attachedBoardBodyMaxError=max(moving),rippleBandPeakMotion=max(fixed))
else:
 peaks=[]
 # Exercise a transverse standing bend at each joint and verify the middle tail and head remain isolated.
 for phase in np.linspace(0,2*np.pi,9,endpoint=False):
  for i in range(9):
   b=rig.pose.bones['flank.'+str(i)];axis=b.bone.matrix_local.to_3x3().inverted()@Vector((0,0,1));b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(axis,.22*np.sin(phase-i*.68))
  shift=coords()-rest
  poles=shift[groups=='flank.8'];peaks.append(float(np.mean(poles[:,1])));assert np.max(np.linalg.norm(shift[groups=='mask'],axis=1))<1e-5
 assert min(peaks)<-.14 and max(peaks)>.14,peaks
 report.update(poses=len(peaks),distalSideTravel=peaks,peakToPeak=float(np.ptp(peaks)),stationaryMask=True)
(out/'locomotion-review.json').write_text(json.dumps(report,indent=2));print(report)

