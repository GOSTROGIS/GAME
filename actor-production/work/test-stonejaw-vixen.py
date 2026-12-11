import bpy, hashlib, json, math, sys, numpy as np
from mathutils import Matrix, Vector
from pathlib import Path
w=Path(__file__).resolve().parent;slug=sys.argv[sys.argv.index('--')+1]
d=w/'polished-renders'/slug;model=next(d.glob('*-authored.glb'))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
groups={}
for ob in bpy.context.scene.objects:
    if ob.type!='MESH':continue
    ids={}
    for v in ob.data.vertices:
        for g in v.groups:
            if g.weight>.98:ids.setdefault(ob.vertex_groups[g.group].name,[]).append(v.index)
    for n,ix in ids.items():groups.setdefault(n,[]).append((ob,ix[::max(1,len(ix)//280)]))
def capture():
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();out={}
    for n,sets in groups.items():
        pts=[]
        for ob,ix in sets:
            e=ob.evaluated_get(dg);pts.extend([tuple(e.matrix_world@e.data.vertices[i].co) for i in ix])
        out[n]=np.array(pts)
    return out
def drift(a,b,keys):return max(float(np.max(np.linalg.norm(a[n]-b[n],axis=1))) for n in keys)
def apply(n,T):
    p=rig.pose.bones[n];rw=rig.matrix_world;p.matrix=rw.inverted()@T@rw@p.matrix
def turn(n,axis,radians):
    pivot=rig.matrix_world@rig.pose.bones[n].head;apply(n,Matrix.Translation(pivot)@Matrix.Rotation(radians,4,axis)@Matrix.Translation(-pivot))
before=capture()
turn('jaw','Y',.26)
bite=capture()
jaw=drift(before,bite,['jaw'])
assert jaw>.012 and drift(before,bite,['skull','brush.tip'])<1e-5,jaw
turn('neck','Z',.22)
feint=capture()
nose=drift(bite,feint,['skull'])
assert nose>.04,nose
turn('brush.base','Z',-.30)
swing=capture()
brush=drift(feint,swing,['brush.tip'])
assert brush>.055,brush
feet=[n for n in groups if n.endswith('.foot')]
assert len(feet)==4,groups.keys()
still=drift(before,swing,feet)
assert still<.003,still
legs={}
for n in feet:
    a=capture()
    turn(n.replace('foot','shin'),'Y',.19)
    b=capture()
    legs[n]=drift(a,b,[n])
    assert legs[n]>.012
proof=dict(sha256=hashlib.sha256(model.read_bytes()).hexdigest(),lowerJawGape=jaw,headFeint=nose,brushCounterSwing=brush,plantedFeetDrift=still,independentHockMotion=legs)
(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2));print(proof)