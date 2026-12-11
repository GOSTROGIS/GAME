"""Measure the Drawerling's slide and the Butcher's change of gravity on the exported GLBs."""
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
if slug=='drawerling':
    n='drawer';p=rig.pose.bones[n];out=(rig.matrix_world.to_3x3()@(p.tail-p.head)).normalized()*.23
    apply(n,Matrix.Translation(out));opened=capture()
    contents=['drawer',*[f'label.{i}' for i in range(3)]]
    slip=max(np.max(np.linalg.norm(opened[k]-before[k]-np.array(out),axis=1)) for k in contents)
    fixed=drift(before,opened,set(before)-set(contents))
    assert slip<1e-5 and fixed<1e-5
    for n in ['axis.'+str(i) for i in range(4)]:rig.pose.bones[n].scale.y=8
    cue=capture()
    extend=min(drift(opened,cue,[k]) for k in cue if k.startswith('axis.'))
    assert extend>.055,extend
    x=Vector((.16,0,0));y=Vector((0,.21,0));apply('cabinet',Matrix.Translation(x));one=capture();apply('cabinet',Matrix.Translation(y));two=capture()
    grid=max(np.max(np.linalg.norm(one[k]-cue[k]-np.array(x),axis=1)) for k in groups)
    grid=max(grid,max(np.max(np.linalg.norm(two[k]-one[k]-np.array(y),axis=1)) for k in groups))
    assert grid<1e-5
    for i in range(4):
        p=rig.pose.bones[f'wheel.{i}'];p.rotation_mode='XYZ';p.rotation_euler.y=.7
    rolled=capture();wheel=min(drift(two,rolled,[f'wheel.{i}']) for i in range(4))
    assert wheel>.025 and drift(two,rolled,['cabinet'])<1e-6
    proof=dict(drawerStroke=.23,threeLabelSlip=float(slip),caseMotionDuringDrawerStroke=fixed,minChalkExtension=extend,maxDeviationFromTwoAxisGrid=float(grid),minimumRollerMotion=wheel)
else:
    turn('plumb','Y',math.pi/2);wall=capture()
    fixed=drift(before,wall,set(before)-{'plumb','weight'})
    change=np.mean(wall['weight']-before['weight'],axis=0)
    assert abs(change[0])>1.3 and change[2]>1.3 and fixed<1e-5,(change,fixed)
    hold=rig.pose.bones['plumb'].matrix.copy()
    rig.pose.bones['weight'].rotation_mode='XYZ';rig.pose.bones['weight'].rotation_euler.x=.31
    tap=capture();travel=drift(wall,tap,['weight']);rope=drift(wall,tap,['plumb'])
    assert travel>.025 and rope<1e-6
    proof=dict(gravityTurnDegrees=90,weightedBobDisplacement=change.tolist(),maxOriginalFrameMotion=fixed,isolatedBobTapTravel=travel,ropeMotionDuringTap=rope)
proof['sha256']=hashlib.sha256(model.read_bytes()).hexdigest();(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2));print(proof)
