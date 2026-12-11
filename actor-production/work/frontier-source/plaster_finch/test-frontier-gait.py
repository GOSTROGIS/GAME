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
            if g.weight>.85:ids.setdefault(ob.vertex_groups[g.group].name,[]).append(v.index)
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
exec((w/'frontier-joint-maps.py').read_text(encoding='utf-8-sig'))
spec=forms[slug]
feet=[f'leg.{i+1}.{len(chain)-1}' for i,chain in enumerate(spec['legs'])]
size=max(np.ptp(np.concatenate(list(before.values())),axis=0))
proof={}
def check(n,target,stationary,slide=False):
    if slide:apply(n,Matrix.Translation(Vector((0,0,-.045*size))))
    else:turn(n,'Y',.39)
    after=capture()
    movement=drift(before,after,[target])/size
    fixed=drift(before,after,stationary)/size
    assert movement>.0025 and fixed<.004,(n,target,movement,fixed)
    proof[n]={'distalMovement':movement,'otherFootDrift':fixed}
    rig.pose.bones[n].matrix_basis=Matrix.Identity(4);bpy.context.view_layer.update()
for i,n in enumerate(feet):
    check(n.rsplit('.',1)[0]+'.1',n,[v for v in feet if v!=n])
for n,*_ in spec['features']:check(n,n,feet,n=='meltwater')
(d/'encounter-pose-review.json').write_text(json.dumps({'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'poseChecks':proof},indent=2))
print(slug,'passed',len(proof),'independent pose checks')
