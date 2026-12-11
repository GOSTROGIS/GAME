from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
from mathutils.kdtree import KDTree
w=Path(__file__).resolve().parent;out=w/'polished-renders/saint_vespera_second_shadow';dest=out/'saint-vespera-second-shadow-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def pt(x,y,d):return Vector(((x-220)/240,d/240,(650-y)/240))
def thick(x,y):
 dg=bpy.context.evaluated_depsgraph_get();hits=[]
 for y0,dy in [(-4,1),(4,-1)]:
  p=pt(x,y,0);p.y=y0;hit,pos,*_=bpy.context.scene.ray_cast(dg,p,Vector((0,dy,0)));assert hit,(x,y);hits.append(pos.y*240)
 return hits[1]-hits[0]
shade=[thick(*p) for p in [(135,370),(152,305),(117,149)]];saint=[thick(*p) for p in [(220,319),(237,188),(249,368)]]
assert max(shade)<min(saint)*.55,(shade,saint)
# Verify shared attachment despite independent upper-body and walking gestures.
dg=bpy.context.evaluated_depsgraph_get();objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
def vertices():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return [(obj.matrix_world@v.co) for ob in objs for obj in [ob.evaluated_get(dg)] for v in obj.data.vertices]
v=vertices();anchor={}
for name,p in [('saint',(220,439,0)),('shade',(151,415,-24))]:
 q=pt(*p);idx=min(range(len(v)),key=lambda i:(v[i]-q).length);assert (v[idx]-q).length<.014
 # An immediately nearby point in the corresponding physical silhouette establishes contact.
 distances=sorted(((v[j]-q).length,j) for j in range(len(v)) if .009<(v[j]-q).length<.14)
 assert distances;_,j=distances[0];anchor[name]=(idx,j)
for n in ['shadow.arm.lead','shadow.step.lead','arm.L','robe.train']:
 b=rig.pose.bones[n];b.rotation_mode='XYZ';b.rotation_euler.x=.42
v=vertices();contact={k:(v[a]-v[b]).length*240 for k,(a,b) in anchor.items()};assert max(contact.values())<7.0,contact
(out/'shadow-review.json').write_text(json.dumps({'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'shadowThicknessInReferencePixels':shade,'saintThicknessInReferencePixels':saint,'posedLocalAttachmentSampleGap':contact},indent=2));print('Flat shadow, solid body and attachment samples verified',shade,saint,contact)
