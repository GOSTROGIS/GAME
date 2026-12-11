from pathlib import Path
import bpy,sys,json,hashlib,numpy as np
from mathutils import Vector,Quaternion
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1];out=w/'polished-renders'/actor;model=out/(actor.replace('_','-')+'-authored.glb')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups];labels=[];tethers=[0]*4
for o in obs:
 for v in o.data.vertices:
  gs={o.vertex_groups[z.group].name:z.weight for z in v.groups if z.weight>1e-5};peak=max(gs,key=gs.get);labels.append(peak if gs[peak]>.85 else '')
  if actor=='ironroot_auroch':
   for i in range(4):tethers[i]+=int('root.'+str(i) in gs and 'hoof.'+str(i) in gs)
labels=np.array(labels)
def feet():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();xyz=np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (ob.evaluated_get(dg) for ob in obs)])
 return np.array([np.median(xyz[labels=='hoof.'+str(i)],axis=0) for i in range(4)])
def pose(n,angle):
 b=rig.pose.bones[n];axis=(rig.matrix_world@b.bone.matrix_local).to_3x3().inverted()@Vector((0,1,0));b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(axis,angle)
rest=feet();results=[]
for pair in [(0,3),(1,2)]:
 for i in pair:
  pose('leg.%d.0'%i,-.12);pose('leg.%d.1'%i,.78)
 posed=feet();lifts=(posed[:,2]-rest[:,2])*220;fixed=np.max(np.linalg.norm((posed-rest)[[i for i in range(4) if i not in pair]],axis=1));assert min(lifts[list(pair)])>3 and fixed<1e-5,(pair,lifts,fixed)
 results.append({'raisedDiagonal':pair,'hoofRiseReferenceUnits':lifts.tolist(),'plantedMaxTravel':float(fixed)})
 for i in pair:pose('leg.%d.0'%i,0);pose('leg.%d.1'%i,0)
report={'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'diagonalGait':results}
if actor=='ironroot_auroch':
 assert min(tethers)>60,tethers;report['weightedHoofToRootSpanVertices']=tethers
else:
 def pick(x,y):
  bpy.context.view_layer.update();return bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(((x-320)/220,-2,(427*.96-y)/220)),Vector((0,1,0)))[0]
 xs=[239,274,308,345,381,416];before=[pick(x,157) for x in xs];rig.pose.bones['pane.1'].scale=(.001,.001,.001);after=[pick(x,157) for x in xs];assert before==[True,True,False,True,True,True] and after==[True,False,False,True,True,True],(before,after)
 report['paneStationsBeforeBreak']=before;report['paneStationsAfterBreak']=after
(out/'gait-review.json').write_text(json.dumps(report,indent=2));print(report)
