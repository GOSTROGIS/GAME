from pathlib import Path
import bpy,json,hashlib,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;out=w/'polished-renders/vesper_engine';model=out/'vesper-engine-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
found=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 for v in o.data.vertices:
  weights={o.vertex_groups[z.group].name:z.weight for z in v.groups if z.weight>.001}
  if len(weights)==2 and all(n.startswith('shadow.') for n in weights):found.append((o,v.index,weights))
assert len(found)>350
def collect():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();cache={}
 for o,i,weights in found:
  if o.name not in cache:cache[o.name]=o.evaluated_get(dg)
 return np.array([tuple(cache[o.name].matrix_world@cache[o.name].data.vertices[i].co) for o,i,weights in found])
rest=collect();result=[]
for j in range(3):
 name='shadow.'+str(j);b=rig.pose.bones[name];b.location.x=.20;delta=collect()-rest;weight=np.array([weights.get(name,0) for o,i,weights in found]);length=np.linalg.norm(delta,axis=1);error=np.max(np.abs(length-.2*weight));assert error<.0001,(name,error);assert length[weight==0].max()<1e-5
 result.append({'marker':name,'adjacentMovingWireVertices':int((weight>0).sum()),'stationaryOppositeVertices':int((weight==0).sum()),'maxInterpolationError':float(error)});b.location.x=0
(out/'route-pose-review.json').write_text(json.dumps({'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'markerTranslation':.2,'results':result},indent=2))
print(result)
