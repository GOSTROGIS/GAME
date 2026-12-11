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
def translate(k,xyz):
    apply(k,Matrix.Translation(Vector(xyz)))
    return capture()
def stationary(a,b,names):
    delta=drift(a,b,names)
    assert delta<1e-5,(names,delta)
    return delta
proof={}
if slug=='brackish_mimic':
    approach=translate('hips',(.16,-.08,0))
    proof['bodyAdvance']=drift(before,approach,['back'])
    assert proof['bodyAdvance']>.17
    proof['stationaryShoreAndShadow']=stationary(before,approach,['true.shadow','false.shore'])
    decoy=translate('false.shore',(-.13,.04,0))
    proof['decoyTravel']=drift(approach,decoy,['false.shore'])
    assert proof['decoyTravel']>.13
    stationary(approach,decoy,set(groups)-{'false.shore'})
    crest=translate('skin.tide',(0,0,.042))
    proof['independentSkinTide']=drift(decoy,crest,['skin.tide'])
    assert proof['independentSkinTide']>.041
    stationary(decoy,crest,set(groups)-{'skin.tide'})
else:
    def midpoint():
        result=[]
        dg=bpy.context.evaluated_depsgraph_get()
        for ob in bpy.context.scene.objects:
            if ob.type!='MESH' or not ob.vertex_groups.get('tether.cut'):continue
            group=ob.vertex_groups['tether.cut'].index
            ev=ob.evaluated_get(dg)
            for v in ob.data.vertices:
                if any(g.group==group and abs(g.weight-.5)<.002 for g in v.groups):
                    result.append(tuple(ev.matrix_world@ev.data.vertices[v.index].co))
        assert len(result)>=7,len(result)
        return np.array(result)
    middle=midpoint()
    move=np.array((.12,-.06,.04))
    flow=translate('current',move)
    proof['movingCurrent']=drift(before,flow,['current'])
    proof['stationarySpearAndBody']=stationary(before,flow,['harpoon','hips','waterbed'])
    mid=midpoint()
    proof['cableMidpointError']=float(np.linalg.norm(mid-middle-.5*move,axis=1).max())
    assert proof['cableMidpointError']<.0005
    turn('harpoon','Y',.25)
    aim=capture()
    proof['spearTipTravel']=drift(flow,aim,['harpoon'])
    assert proof['spearTipTravel']>.09
    stationary(flow,aim,['current','hips','waterbed'])
    released=translate('tether.cut',(0,0,-.14))
    stationary(aim,released,['current','hips','waterbed'])
    proof['releasedCableEndTravel']=drift(aim,released,['tether.cut'])
    assert proof['releasedCableEndTravel']>.138
proof['sha256']=hashlib.sha256(model.read_bytes()).hexdigest()
(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2))
print(proof)