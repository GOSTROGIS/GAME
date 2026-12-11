from pathlib import Path
import bpy,numpy as np,math,json,hashlib
from mathutils import Quaternion,Vector
w=Path(__file__).resolve().parent;out=w/'polished-renders/reliquary_millipede';model=out/'reliquary-millipede-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups]
names=['step.'+s+'.'+str(i) for i in range(1,25) for s in ['near','far']];samples={};bases={}
for o in objs:
 for v in o.data.vertices:
  g=max(v.groups,key=lambda g:g.weight);n=o.vertex_groups[g.group].name
  if n.endswith('.toe') and g.weight>.99:
   key=n[:-4];point=o.matrix_world@v.co
   if key not in samples or point.z<samples[key][2]:samples[key]=(o,v.index,point.z)
assert set(samples)==set(names)
for n in names:
 b=rig.pose.bones[n+'.socket'];bases[n]=(rig.matrix_world@b.bone.matrix_local).to_quaternion();b.rotation_mode='QUATERNION'
def zs():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ob={o:o.evaluated_get(dg) for o in objs}
 return np.array([(ob[samples[n][0]].matrix_world@ob[samples[n][0]].data.vertices[samples[n][1]].co).z for n in names])
rest=zs();data=[]
for center in range(1,25):
 for n in names:
  row=int(n.split('.')[-1]);amplitude=math.exp(-.5*((row-center)/1.40)**2);side=-1 if '.near.' in n else 1
  b=rig.pose.bones[n+'.socket'];b.rotation_quaternion=bases[n].inverted()@Quaternion(Vector((1,0,0)),side*.59*amplitude)@bases[n]
 data.append((zs()-rest)*220)
wave=np.array(data);peaks=wave.argmax(0)+1;expected=np.repeat(np.arange(1,25),2);assert np.array_equal(peaks,expected),(peaks,expected)
height=wave.max(0);assert height.min()>4.0,height
(out/'march-wave-review.json').write_text(json.dumps({'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'pairedRows':24,'posesEvaluated':24,'verifiedPeakRows':peaks[::2].tolist(),'minimumToeLiftPixels':float(height.min()),'maximumToeLiftPixels':float(height.max()),'simulatedFramesOnly':True},indent=2));print('All 48 tips peak in paired sequence 1 through 24. Lift range:',height.min(),height.max())
