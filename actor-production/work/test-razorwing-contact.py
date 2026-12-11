from pathlib import Path
import bpy,math,json,hashlib
from mathutils import Vector
w=Path(__file__).resolve().parent;out=w/'polished-renders/razorwing_moth';dest=out/'razorwing-moth-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups]
def sample(o,k):
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);return e.matrix_world@e.data.vertices[k].co
ends=[];joints=[];bases=[]
for s,x,y in [('L',150,22),('R',228,20)]:
 bone=rig.pose.bones['wing.'+s];bases.append(rig.matrix_world@bone.head);ls=[]
 for ob in objs:
  grp=ob.vertex_groups.get('wing.'+s)
  if grp:
   for v in ob.data.vertices:
    if any(g.group==grp.index and g.weight>.99 for g in v.groups):
     p=ob.matrix_world@v.co;ls.append(((399/2+p.x*220-x)**2+(600*.96-p.z*220-y)**2,ob,v.index))
 _,o,k=min(ls,key=lambda v:v[0]);ends.append((o,k));joints.append(sample(o,k))
a,b=bases;e=(b-a).normalized();d=(b-a).length;ra=(joints[0]-a).length;rb=(joints[1]-b).length;x=(ra*ra-rb*rb+d*d)/(2*d);center=a+x*e;raw=(joints[0]+joints[1])*.5-center;rad=(raw-e*raw.dot(e)).normalized();target=center+rad*math.sqrt(ra*ra-x*x)
angles=[]
for s,p,base in zip(['L','R'],joints,bases):
 bone=rig.pose.bones['wing.'+s];q=(p-base).rotation_difference(target-base);basis=(rig.matrix_world@bone.bone.matrix_local).to_quaternion();bone.rotation_mode='QUATERNION';bone.rotation_quaternion=basis.inverted()@q@basis;angles.append(math.degrees(q.angle))
bpy.context.view_layer.update();tips=[sample(o,k) for o,k in ends];gap=(tips[0]-tips[1]).length*220;assert gap<1,(gap,angles)
(out/'overhead-contact-review.json').write_text(json.dumps({'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'restTipGapPx':(joints[0]-joints[1]).length*220,'posedTipGapPx':gap,'independentRotationDegrees':angles},indent=2));print('Two independently rotated wing tips meet at',gap,'reference pixels')
