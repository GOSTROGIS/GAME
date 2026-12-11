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
            if g.weight>.999999:ids.setdefault(ob.vertex_groups[g.group].name,[]).append(v.index)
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
size=max(np.ptp(np.concatenate(list(before.values())),axis=0))
curr=before;proof={}
def move(k,xyz):
    apply(k,Matrix.Translation(Vector(xyz)*size));return capture()
def spin(k,axis,angle):
    turn(k,axis,angle);return capture()
def travel(a,b,k):
    d=drift(a,b,[k])/size;assert d>.002,(k,d);return d
def fixed(a,b,names):
    d=drift(a,b,names)/size;assert d<2e-5,(names,d);return d
if slug=='eastward_witness':
    gaze=spin('mirage','Z',.23);proof['oneSidedFaceTurns']=travel(curr,gaze,'mirage')
    fixed(curr,gaze,['skull','crescent','boot.L','boot.R'])
    cres=spin('crescent','Z',-.31);proof['crescentSwivel']=travel(gaze,cres,'crescent')
    fixed(gaze,cres,['mirage','skull','boot.L','boot.R'])
    turnHead=spin('skull','Z',.38);proof['headAndCrescentTravel']=travel(cres,turnHead,'crescent')
    fixed(cres,turnHead,['chest','pelvis','boot.L','boot.R'])
elif slug=='needle_pilgrim':
    tilted=spin('needle','Y',.25);proof['throughNeedleTilt']=travel(curr,tilted,'needle')
    fixed(curr,tilted,[n for n in groups if n!='needle'])
    east=spin('veil.6','X',.52);proof['raisedEasternEdge']=travel(tilted,east,'veil.6')
    fixed(tilted,east,[n for n in groups if n!='veil.6'])
    a=before['needle'];extent=float(np.ptp(a[:,2]))/size
    assert extent>.82,extent
    proof['continuousNeedleHeight']=extent
elif slug=='sealed_mirror_bearer':
    changes=[]
    for i in range(4):
        n='seal.'+str(i);lift=spin(n,'X',.82);changes.append(travel(curr,lift,n))
        fixed(curr,lift,[g for g in groups if g!=n]);curr=lift
    proof['fourIndependentSeals']=changes
    edge=spin('mirror','Z',.95);proof['mirrorEdgeTurn']=travel(curr,edge,'mirror')
    fixed(curr,edge,['chest','skull','sleeve.R','boot.L','boot.R'])
elif slug=='salt_veil_strider':
    a=move('horizon.0',(-.04,0,0));b=move('horizon.1',(.04,0,0))
    proof['twoSideSpread']=[travel(curr,a,'horizon.0'),travel(a,b,'horizon.1')]
    fixed(curr,b,['chest','pelvis','skull','boot.R','boot.L'])
    proof['originalTorsoDepth']=float(np.ptp(before['chest'][:,1]))/size
    assert proof['originalTorsoDepth']>.06
elif slug=='brine_oracle':
    posed=spin('pelvis','Z',.4)
    fixed(curr,posed,[g for g in groups if g.startswith('foretelling.')]+['ground'])
    proof['oracleTurnsIndependently']=travel(curr,posed,'chest');curr=posed
    motion=[]
    for i,offset in enumerate([(-.055,0,.023),(.026,-.041,.033),(.032,.045,-.02)]):
        n='foretelling.'+str(i);step=move(n,offset);motion.append(travel(curr,step,n))
        fixed(curr,step,[g for g in groups if g!=n]);curr=step
    proof['threeApparitionPreviewOffsets']=motion
elif slug=='caravan_of_one':
    swings={}
    for i in range(7):
        n='pack.'+str(i);step=spin(n,'Y',(-1)**i*.24)
        swings[n]=travel(curr,step,n);fixed(curr,step,[g for g in groups if g!=n]);curr=step
    proof['sevenIndependentLoads']=swings
elif slug=='latitude_abductor':
    depths=[]
    for i,v in enumerate([.064,-.053,.075,-.087]):
        n='parallel.'+str(i);step=move(n,(0,v,0));depths.append(travel(curr,step,n))
        fixed(curr,step,['pelvis']+['parallel.'+str(j) for j in range(4) if j!=i]);curr=step
        # Selected extreme vertices belong to the bar tips. They must translate together.
        q=before[n];left=np.argmin(q[:,0]);right=np.argmax(q[:,0])
        assert (q[right,0]-q[left,0])/size>.45
        err=np.linalg.norm((q[right]-q[left])-(step[n][right]-step[n][left]))/size
        assert err<1e-5,err
    proof['fourIndependentDepths']=depths
elif slug=='saint_of_closed_mirrors':
    mirrors=[n for n in groups if n.startswith('mirror.')];assert len(mirrors)==24
    # Probe the front-facing empty center before and after all 24 hinged panes open.
    def void():
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();clear=0
        for x in np.linspace(154,171,5):
            for y in np.linspace(117,200,9):
                hit,*_=bpy.context.scene.ray_cast(dg,Vector(((x-240)/200,-3,1+(240-y)/200)),Vector((0,1,0)))
                clear+=not hit
        assert clear==45,clear
        return clear
    proof['openVoidSamplesAtRest']=void();dist=[]
    for n in mirrors:
        theta=int(n.split('.')[1])*math.tau/24
        # Rotate about each mirror's tangential hinge towards the inner chamber.
        axis=Vector((math.sin(theta),0,math.cos(theta)))
        step=spin(n,axis,.16);dist.append(travel(curr,step,n))
        fixed(curr,step,[q for q in mirrors if q!=n]+['pelvis','vault']);curr=step
    proof['independentHinges']=len(dist);proof['openVoidSamplesAfterFolding']=void()
else:raise ValueError(slug)
proof['sha256']=hashlib.sha256(model.read_bytes()).hexdigest()
(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2));print(proof)