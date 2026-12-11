from pathlib import Path
import bpy,math,json,hashlib
from mathutils import Vector,Quaternion
w=Path(__file__).resolve().parent;out=w/'polished-renders/puddle_face';model=out/'puddle-face-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def surfaces():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();result=[]
 for x,y in [(382,129),(224,111)]:
  pos=Vector(((x-300)/220,-2,(400*.96-y)/220));hit,p,normal,index,obj,_=bpy.context.scene.ray_cast(dg,pos,Vector((0,1,0)));assert hit
  result.append(obj.material_slots[obj.data.polygons[index].material_index].material.name)
 return result
rest=surfaces()
for i,angle in enumerate((1.48,-1.48)):
 bone=rig.pose.bones['lid.'+str(i)];axis=(rig.matrix_world@bone.bone.matrix_local).to_3x3().inverted()@Vector((1,0,0));bone.rotation_mode='QUATERNION';bone.rotation_quaternion=Quaternion(axis,angle)
changed=surfaces();print(rest,changed);assert rest[0]!=rest[1] and rest==list(reversed(changed)),(rest,changed)
(out/'blink-review.json').write_text(json.dumps({'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'pupilSurfacesAtRest':rest,'pupilSurfacesAfterBlink':changed},indent=2))
