"""Verify independent forecast-lung expansion and a boot step with the supporting foot planted."""
from pathlib import Path
import bpy,json,hashlib,numpy as np
from mathutils import Matrix,Vector
w=Path(__file__).resolve().parent;d=w/'polished-renders/orra_rain_in_ribs';model=next(d.glob('*-authored.glb'))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
parts={}
for ob in bpy.context.scene.objects:
    if ob.type!='MESH':continue
    by={}
    for v in ob.data.vertices:
        for g in v.groups:
            if g.weight>.98:by.setdefault(ob.vertex_groups[g.group].name,[]).append(v.index)
    for key,ids in by.items():parts.setdefault(key,[]).append((ob,ids[::max(1,len(ids)//320)]))
def pose():
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();values={}
    for key,items in parts.items():
        points=[]
        for ob,ids in items:
            e=ob.evaluated_get(dg);points.extend(tuple(e.matrix_world @ e.data.vertices[i].co) for i in ids)
        values[key]=np.array(points)
    return values
def gap(a,b,keys):
    return max(np.linalg.norm(a[k]-b[k],axis=1).max() for k in keys)
rest=pose();p=rig.pose.bones['leftlung'];p.scale=(1.05,1.06,1.09);exhale=pose()
lung=gap(exhale,rest,['leftlung']);fixed=gap(exhale,rest,['rightlung','sash'] if 'sash' in rest else ['rightlung','hips','spine'])
assert lung>.005 and fixed<1e-6,(lung,fixed)
p.scale=(1,1,1);k=rig.pose.bones['thigh.L'];k.rotation_mode='XYZ';k.rotation_euler.x=.35
step=pose();shoe=gap(step,rest,['foot.L']);planted=gap(step,rest,['foot.R','shin.R','hips','rightlung'])
assert shoe>.12 and planted<1e-6,(shoe,planted)
r=dict(sha256=hashlib.sha256(model.read_bytes()).hexdigest(),leftLungExpansion=lung,oppositeLungAndTorsoDrift=fixed,stepTravel=shoe,plantedSideTravel=planted,bones=len(rig.pose.bones))
(d/'encounter-pose-review.json').write_text(json.dumps(r,indent=2));print(r)
