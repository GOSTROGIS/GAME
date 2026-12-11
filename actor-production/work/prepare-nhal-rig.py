"""Prepare a traced body and replacement helmet from Nhal's original published textured mesh."""
import bpy,bmesh,json,sys,hashlib
import numpy as np
from pathlib import Path
w=Path(__file__).resolve().parent;src=w/'actor-drafts/cast/gatewarden_nhal/textured.glb';out=w/'polished-renders/gatewarden_nhal';stage=out/'rig-source';stage.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='9f3347e846d69a7eeb80f2574da9291916654a3e362aac9732d17e67425ca34d'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src));obj=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
p=np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices]);lo=p.min(0);hi=p.max(0);center=(lo+hi)/2;unit=float(max((hi-lo)[[0,2]])*1.16/480)
(stage/'original-frame.json').write_text(json.dumps([center.tolist(),unit]))
def xy(v):
 p=obj.matrix_world@v.co;return (240+(p.x-center[0])/unit,240-(p.z-center[2])/unit)
bm=bmesh.new();bm.from_mesh(obj.data)
def remove(x,y):
 # Preserve both gloves and the robe; the independent upper staff is recreated downstream.
 if y<114:return True
 if y<163 and x<np.interp(y,[114,130,142,153,163],[217,214,209,203,200]):return True
 return False
bmesh.ops.delete(bm,geom=[v for v in bm.verts if remove(*xy(v))],context='VERTS');bm.to_mesh(obj.data);bm.free()
p=np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices]);lo=p.min(0);hi=p.max(0)
data={}
for offset,side in [(0,[(250,99),(279,131),(290,182),(235,200),(219,205),(267,250),(277,328),(285,411),(295,439)]),(1,[(234,99),(212,132),(183,193),(203,173),(215,168),(234,250),(220,325),(215,411),(194,435)])]:
 for idx,(sx,sy) in zip((7,11,13,15,19,23,25,27,31),side):
  x=center[0]+(sx-240)*unit;z=center[2]-(sy-240)*unit
  data[str(idx+offset)]=[(x-lo[0])/(hi[0]-lo[0]),(hi[2]-z)/(hi[2]-lo[2])]
(stage/'traced-joints.json').write_text(json.dumps({'points':data}))
bpy.ops.export_scene.gltf(filepath=str(stage/'textured.glb'),export_animations=False)
