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
def shift(k,v):
    apply(k,Matrix.Translation(Vector(v)));bpy.context.view_layer.update()
def span(a,k):
    return np.ptp(a[k],axis=0)
if slug=='reed_witch':
    radii=[];after=before;errors=[]
    for j in range(3):
        k='silence.'+str(j);bone=rig.pose.bones[k];bone.scale=(.31,.31,.31);closed=capture()
        scale=span(closed,k)/span(after,k);other=drift(after,closed,set(groups)-{k})
        assert np.max(abs(scale-.31))<.0001 and other<1e-5
        radii.append(scale.tolist());errors.append(other);after=closed
    proof=dict(independentClosureRatios=radii,maximumMotionOfOtherRingsAndMouth=max(errors))
elif slug=='wicker_child':
    after=before;shadows=[]
    for i in range(8):
        k='shadow.'+str(i);turn(k,'Y',.14);lean=capture()
        other=drift(after,lean,set(groups)-{k});swing=drift(after,lean,[k]);assert other<1e-5 and swing>.025
        after=lean;shadows.append(swing)
    # On the ninth beat the basket skips, leaving the eight planted shadows and mud knot behind.
    shift('shell',(.28,-.06,.22));skip=capture()
    err=drift(after,skip,['ninth.shadow',*['shadow.'+str(i) for i in range(8)]])
    assert err<1.e-5 and drift(after,skip,['shell'])>.30
    shift('handle',(0,-.12,.13));cut=capture();cutMotion=drift(skip,cut,['handle'])
    other=drift(skip,cut,set(groups)-{'handle','keepsake'});assert other<1e-5 and cutMotion>.13
    proof=dict(eightSeparateLeans=shadows,ninthSkipStationaryShadowError=err,removedHandleTravel=cutMotion,otherMotionDuringCut=other)
elif slug=='fog_loaner':
    # Stage one borrowed shape in distant fog, then exchange it with the Loaner in a single pose.
    A=np.array([.73,.06,0]);shift('borrower.1',A);remote=capture()
    assert drift(before,remote,set(groups)-{'borrower.1'})<1e-5
    shift('hips',A);shift('borrower.1',-2*A);swapped=capture()
    target=np.max(np.linalg.norm(swapped['borrower.1']-before['borrower.1'],axis=1))
    err=max(np.max(np.linalg.norm(swapped[n]-before[n]-A,axis=1)) for n in set(groups)-{'borrower.1'})
    assert target<1e-5 and err<1e-5
    shift('borrower.2',(-.18,0,0));revealed=capture()
    unaffected=drift(swapped,revealed,set(groups)-{'borrower.2'});assert unaffected<1e-5
    proof=dict(exchangeDistance=float(np.linalg.norm(A)),returnedBorrowerError=float(target),bodyAndCageTranslationError=float(err),secondBorrowerRevealOtherMotion=unaffected)
else:
    # Recover actual exported strand midpoints and both endpoints through vertex weights.
    def span_samples():
        out={};dg=bpy.context.evaluated_depsgraph_get()
        for ob in bpy.context.scene.objects:
            if ob.type!='MESH':continue
            ev=ob.evaluated_get(dg)
            for v in ob.data.vertices:
                weights={ob.vertex_groups[g.group].name:g.weight for g in v.groups}
                for name,weight in weights.items():
                    if name.startswith('salt.line.') and .50<weight<.60:
                        out[(ob.name,v.index)]=tuple(ev.matrix_world@ev.data.vertices[v.index].co)
        assert len(out)>=30
        return np.array([out[k] for k in sorted(out)])
    original=span_samples();dodge=np.array([.48,0,.015]);shift('prediction',dodge);predicted=capture()
    midpoint=np.max(np.linalg.norm(span_samples()-original-.45*dodge,axis=1))
    tether=drift(before,predicted,set(groups)-{'prediction'})
    assert midpoint<.00002 and tether<1e-5
    shift('prediction',-2*dodge);reverse=capture();r=np.max(np.linalg.norm(reverse['prediction']-before['prediction']+dodge,axis=1))
    assert r<1e-5
    proof=dict(predictionOffset=dodge.tolist(),fixedMaskAndCasterError=tether,exportedFilamentMidpointError=float(midpoint),reversedDirectionMaxError=float(r))
proof['sha256']=hashlib.sha256(model.read_bytes()).hexdigest()
(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2));print(proof)
