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
def front_material(x,y):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    hit,_,_,idx,obj,_=bpy.context.scene.ray_cast(dg,Vector(((x-240)/200,-3,1+(240-y)/200)),Vector((0,1,0)),distance=6)
    return obj.data.materials[obj.data.polygons[idx].material_index].name if hit else None
samples=[(x,y) for x in [76,81,86] for y in [286,294,314,323]]
closed=[front_material(x,y) for x,y in samples];assert all(m and not m.startswith('Folded parchment') for m in closed),closed
turn('lid','X',math.radians(-112));opened=capture()
unsealed=[front_material(x,y) for x,y in samples]
visible=sum(bool(m and m.startswith('Folded parchment')) for m in unsealed);assert visible==len(samples),unsealed
sealDrift=drift(before,opened,set(groups)-{'lid'});assert sealDrift<1e-5
turn('L.knee','X',-.38);stride=capture();planted=drift(opened,stride,['R.foot','staff','case','lid'])
boot=drift(opened,stride,['L.foot']);assert planted<1e-5 and boot>.09
turn('staff','Y',.36);thrust=capture();handle=drift(stride,thrust,['staff']);other=drift(stride,thrust,set(groups)-{'staff'});assert handle>.25 and other<1e-5
scrolls=[]
for i in range(4):
    k=f'tube.{i}';apply(k,Matrix.Translation(Vector((0,-.06,.11))));drawn=capture()
    err=drift(thrust,drawn,set(groups)-{k});assert err<1e-5 and drift(thrust,drawn,[k])>.12
    scrolls.append(err);thrust=drawn
proof=dict(sha256=hashlib.sha256(model.read_bytes()).hexdigest(),sealedCaseSamples=len(samples),parchmentSamplesAfterOpening=visible,caseOpeningOtherMotion=sealDrift,independentStepTravel=boot,staffAndOtherFootMotionDuringStep=planted,staffArcTravel=handle,maxOtherMotionWhenScrollDrawn=max(scrolls))
(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2));print(proof)
