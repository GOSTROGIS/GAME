from pathlib import Path
import numpy as np,bpy,json
from mathutils import Vector,Quaternion
w=Path(__file__).resolve().parent;actor='destination_erased';pre=w/'actor-drafts/bestiary'/actor;out=w/'polished-renders'/actor;out.mkdir(exist_ok=True);name='destination-erased-authored.glb';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(pre/name))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');hardware=bpy.data.objects['Carriage hardware'];body=bpy.data.objects['Processional gate']
def pivot(n):return rig.matrix_world@rig.data.bones[n].head_local
pa=pivot('axle.01');pb=pivot('axle.15');pc=pivot('axle.11');sx=(pb.x-pa.x)/(551-50);sz=(pc.z-pa.z)/(322-284)
def screen(p):return np.array([50+(p[0]-pa.x)/sx,322-(p[2]-pa.z)/sz])
def pnt(x,y,dep):return Vector((pa.x+(x-50)*sx,dep,pa.z+(322-y)*sz))
def ray(x,y):
 bb=pnt(x,y,-5);hit,p,_,_,ob,_=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),bb,Vector((0,1,0)));return round(p.y,3) if hit else None
if __name__=='__main__':
 print('coords',pa,pb,pc,sx,sz);print('objects',[(s.name,len(s.data.vertices)) for s in (body,hardware)]);print('depth field')
 for y in [72,110,145,174,210,232,250,280,310]:print(y,[ray(x,y) for x in [135,190,210,230,248,255,265,275,285,295,305,315,325,345,365,400,451,480]])
