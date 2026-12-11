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
# Each cue traverses the actual plane of its stone and leaves the other carvings still.
import hashlib,json
planes=[-.125,-.155,-.175,-.195,-.215]
state=before;reveals=[]
for i,plane in enumerate(planes):
    n=f'memory.{i}';rest=state[n][:,1];assert rest.min()>plane+.002
    apply(n,Matrix.Translation(Vector((0,-.011,0))));visible=capture()
    assert visible[n][:,1].max()<plane-.002
    other=drift(state,visible,set(groups)-{n});assert other<1.e-5
    reveals.append({'order':i+1,'hiddenClearance':float(rest.min()-plane),'visibleClearance':float(plane-visible[n][:,1].max()),'otherDrift':other})
    state=visible
turn('coffin.1.1','Y',.24);dig=capture()
fold=drift(state,dig,['coffin.1.2','coffin.1.3'])
setRoots=drift(state,dig,['coffin.2.2','coffin.3.2','arbor'])
assert fold>.065 and setRoots<1e-5
# Descend until every vertex lies below the previous sole plane, then surface one grave away.
floor=min(p[:,2].min() for p in dig.values());top=max(p[:,2].max() for p in dig.values())
depth=top-floor+.10
apply('corm',Matrix.Translation(Vector((0,0,-depth))));buried=capture()
assert max(p[:,2].max() for p in buried.values())<floor-.09
step=np.array((.52,-.22,0));apply('corm',Matrix.Translation(Vector((step[0],step[1],depth))));emerged=capture()
err=max(np.linalg.norm(emerged[n]-dig[n]-step,axis=1).max() for n in groups)
assert err<1e-5
report=dict(sha256=hashlib.sha256(model.read_bytes()).hexdigest(),orderedMemoryCues=reveals,foldingRootTravel=fold,plantedRootDrift=setRoots,burialDepth=depth,graveToGraveTravel=step.tolist(),maximumResurfacingError=float(err))
(d/'encounter-pose-review.json').write_text(json.dumps(report,indent=2));print(report)
