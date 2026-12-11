from pathlib import Path
import bpy,math,json,hashlib,numpy as np
from mathutils import Vector,Quaternion
w=Path(__file__).resolve().parent;out=w/'polished-renders/river_remembers_backward';model=out/'river-remembers-backward-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def sample():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();results=[]
 for dx,dy in [(0,0),(-2,0),(2,0),(0,-2),(0,2),(-4,-3),(4,-3),(4,3),(-4,3)]:
  p=Vector(((69+dx-300)/220,-3,(400*.96-344-dy)/220));hit,pt,normal,index,obj,_=bpy.context.scene.ray_cast(dg,p,Vector((0,1,0)));results.append(obj.material_slots[obj.data.polygons[index].material_index].material.name if hit else None)
 return results
closed=sample()
for i in range(9):
 k=rig.pose.bones['iris.'+str(i)];axis=(rig.matrix_world@k.bone.matrix_local).to_3x3().inverted()@Vector((0,1,0));k.rotation_mode='QUATERNION';k.rotation_quaternion=Quaternion(axis,1.55)
opened=sample();print('closed',closed,'open',opened);assert not closed.count(None) and opened.count(None)>=7
(out/'outlet-review.json').write_text(json.dumps({'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'closedSampleSurfaces':closed,'clearSamplesWhenOpen':opened.count(None),'testedRays':len(opened)},indent=2))

