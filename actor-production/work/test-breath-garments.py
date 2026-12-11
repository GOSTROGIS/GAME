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
if slug=='exhale_rag':
    p=rig.pose.bones['belly'];p.scale=(.66,1,.66);compressed=capture()
    width=lambda data: np.linalg.norm(np.ptp(data['belly'],axis=0))
    def transverse(data):
        a=data['belly'];axis=rig.matrix_world.to_3x3()@(p.tail_local-p.head_local) if hasattr(p,'tail_local') else rig.matrix_world.to_3x3()@(p.tail-p.head)
        axis=np.array(axis.normalized());a=a-a.mean(0);return np.mean(np.linalg.norm(a-np.outer(a@axis,axis),axis=1))
    ratio=transverse(compressed)/transverse(before)
    fixed=drift(before,compressed,['cuff','chain','plummet'])
    assert abs(ratio-.66)<.02 and fixed<1e-5,(ratio,fixed)
    p.scale=(1,1,1);turn('cuff','Y',math.pi);reversedPose=capture()
    original=before['tip'].mean(0)-before['cuff'].mean(0);reverse=reversedPose['tip'].mean(0)-reversedPose['cuff'].mean(0)
    dot=np.dot(original[[0,2]],reverse[[0,2]])/(np.linalg.norm(original[[0,2]])*np.linalg.norm(reverse[[0,2]]))
    assert dot<-.999
    proof=dict(inflatedToTautRadiusRatio=ratio,cuffAndPlummetDrift=fixed,reversalBearingCosine=dot)
elif slug=='voice_assessor':
    records=[]
    for i in range(6):
        key='reed.'+str(i);p=rig.pose.bones[key]
        # The bright material has only the enamel disk; sample its center independently of the lever.
        def enamel():
            bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
            keep=[(ob,ix) for ob,ix in groups[key] if 'Pale blue flame' in ob.data.materials[0].name]
            assert len(keep)==1
            ob,ix=keep[0];e=ob.evaluated_get(dg)
            return np.array([tuple(e.matrix_world@e.data.vertices[k].co) for k in ix]).mean(0)
        head=np.array(rig.matrix_world@p.head);base=enamel()-head
        p.rotation_mode='XYZ';p.rotation_euler.y=math.pi;now=capture();flipped=enamel()-head
        axis=np.array((rig.matrix_world.to_3x3()@(p.tail-p.head)).normalized())
        a=base-axis*(base@axis);q=flipped-axis*(flipped@axis)
        cosine=a@q/(np.linalg.norm(a)*np.linalg.norm(q));fixed=drift(before,now,set(groups)-{key})
        assert cosine<-.996 and fixed<1e-5,(i,cosine,fixed)
        records.append({'reed':key,'flipCosine':cosine,'otherGeometryMotion':fixed});p.rotation_euler.y=0;bpy.context.view_layer.update()
    turn('thigh.L','X',.31);step=capture();walk=drift(before,step,['foot.L']);planted=drift(before,step,['foot.R','hips'])
    assert walk>.12 and planted<1e-5
    proof=dict(independentlyReversedEnamelIndicators=records,stepTravel=walk,plantedSideTravel=planted)
else:
    # Direct the plume out of the apron. Keep all cloth, boots, and the exhaust casting fixed.
    p=rig.pose.bones['draft'];about=rig.matrix_world@p.head
    lateral=np.array((rig.matrix_world.to_3x3() @ p.matrix.to_3x3() @ Vector((1,0,0))).normalized())
    p.scale=(.53,1,.85);bpy.context.view_layer.update();turn('jet','Y',-.60);flow=capture()
    span=lambda ar:np.ptp(ar@lateral)
    ratio=span(flow['draft'])/span(before['draft'])
    fixed=drift(before,flow,set(groups)-{'draft','jet'});jet=drift(before,flow,['jet'])
    assert abs(ratio-.53)<.002 and fixed<1e-5 and jet>.12,(ratio,fixed,jet)
    proof=dict(draftWidthRatio=ratio,redirectedJetTravel=jet,costumeAndOutletTravel=fixed)
proof['sha256']=hashlib.sha256(model.read_bytes()).hexdigest();(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2));print(proof)
