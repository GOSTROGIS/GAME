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
# Open the two veil lids separately, then drive a rooted compression and release.
opened=before;travel=[]
for k in ['lid.left','lid.right']:
    apply(k,Matrix.Translation(Vector((0,0,.009))))
    moved=capture();distance=drift(opened,moved,[k]);still=drift(opened,moved,set(groups)-{k})
    assert .0089<distance<.0091 and still<1.e-5,(k,distance,still)
    opened=moved;travel.append(distance)
turn('stalk','X',.18);crouch=capture()
capTravel=drift(opened,crouch,['pileus'])
feet=drift(opened,crouch,[g for g in groups if g.startswith('root.')])
assert capTravel>.09 and feet<1.e-6
apply('corm',Matrix.Translation(Vector((0,-.12,.18))));hop=capture()
expected=np.array((0,-.12,.18))
err=max(float(np.max(np.linalg.norm(hop[n]-crouch[n]-expected,axis=1))) for n in groups)
assert err<1.e-5,err
proof=dict(sha256=hashlib.sha256(model.read_bytes()).hexdigest(),independentEyeLidTravel=travel,capCompressionTravel=capTravel,plantedFootMotion=feet,wholeBodyHopOffset=expected.tolist(),maxHopError=err)
(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2));print(proof)
