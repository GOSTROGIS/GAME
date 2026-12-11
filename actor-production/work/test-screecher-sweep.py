from pathlib import Path
import bpy,numpy as np,json,math,hashlib
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
w=Path(__file__).resolve().parent;out=w/'polished-renders/ribcage_screecher';dest=out/'ribcage-screecher-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
wing=[];surfaces=[]
for ob in bpy.context.scene.objects:
 if ob.type!='MESH' or not ob.vertex_groups:continue
 labels=[];verts=[]
 for v in ob.data.vertices:
  g=max(v.groups,key=lambda q:q.weight);name=ob.vertex_groups[g.group].name if g.weight>.99 else '';labels.append(name);p=ob.matrix_world@v.co;verts.append(p)
  if name in ['wing.play','primaries']:wing.append(p)
 for k in range(1,8):
  faces=[list(f.vertices) for f in ob.data.polygons if all(labels[j]=='rib.'+str(k) for j in f.vertices)]
  if faces:surfaces.append((k,BVHTree.FromPolygons(verts,faces,all_triangles=False)))
rest=list(wing)[::3];bone=rig.pose.bones['wing.play'];pivot=rig.matrix_world@bone.head;basis=(rig.matrix_world@bone.bone.matrix_local).to_quaternion()
best={}
for axis in [(0,0,1),(0,1,0),(.20,.55,.82)]:
 for direction in [1,-1]:
  contacts={}
  for ang in range(0,111,5):
   q=Quaternion(Vector(axis).normalized(),math.radians(ang*direction));bone.rotation_mode='QUATERNION';bone.rotation_quaternion=basis.inverted()@q@basis
   for k,bvh in surfaces:
    if str(k) in contacts:continue
    for p in rest:
     c=q@(p-pivot)+pivot;hit=bvh.find_nearest(c,.010)
     if hit[0] is not None:contacts[str(k)]={'rotationDegrees':ang*direction,'distanceReferencePx':float(hit[3]*220)};break
  if len(contacts)>len(best.get('ribs',{})):best={'rotationAxis':axis,'ribs':contacts}
assert len(best['ribs'])>=2,best
best['sha256']=hashlib.sha256(dest.read_bytes()).hexdigest();(out/'scraping-wing-review.json').write_text(json.dumps(best,indent=2));print('Single continuous playing-wing sweep contacts',len(best['ribs']),'distinct ribs',best)
