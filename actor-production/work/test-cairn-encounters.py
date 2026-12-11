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
feet=[n for n in groups if n.endswith('.foot')]
assert len(feet)==4,groups.keys()
size=max(np.ptp(np.concatenate(list(before.values())),axis=0))
def still(a,b,keys,tol=.004):
    d=drift(a,b,keys)/size
    assert d<tol,(keys,d)
    return d
def travel(a,b,n):
    value=drift(a,b,[n])/size
    assert value>.003,(n,value)
    return value
def translated(n,delta):
    apply(n,Matrix.Translation(Vector(delta)*size));return capture()
def turned(n,axis,theta):
    turn(n,axis,theta);return capture()
def seen(material):
    # Project the bright geometry itself into frontal view and count visible hits.
    dg=bpy.context.evaluated_depsgraph_get();hits=0;attempts=0
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or not any(m and m.name.startswith(material) for m in ob.data.materials):continue
        ev=ob.evaluated_get(dg)
        for poly in list(ev.data.polygons)[::3]:
            if not ev.data.materials[poly.material_index].name.startswith(material):continue
            q=ev.matrix_world@poly.center;q.y-=size*3
            hit,_,_,idx,obj,_=bpy.context.scene.ray_cast(dg,q,Vector((0,1,0)))
            attempts+=1
            if hit and obj.data.materials[obj.data.polygons[idx].material_index].name.startswith(material):hits+=1
    assert attempts
    return hits
proof={};curr=before
if slug=='cairn_hound':
    after=turned('jaw','Y',.35);proof['lowerJawTravel']=travel(curr,after,'jaw')
    proof['plantedPawDriftDuringBite']=still(curr,after,feet)
    for i in range(4):
        n='scute.'+str(i);opened=turned(n,'X',.25)
        travel(after,opened,n);still(after,opened,[g for g in groups if g.startswith('scute.') and g!=n]);after=opened
    curr=after
elif slug=='barrow_listener':
    after=turned('pinna','Z',.39);proof['earRotationTravel']=travel(curr,after,'pinna')
    proof['pinnedFeetDuringListening']=still(curr,after,feet)
    count=sum(len(ix) for ob,ix in groups['pinna'] if 'geometry' in ob.name.lower())
    assert count>100,count
    proof['sampledOriginalEarVertices']=count;curr=after
elif slug=='antlered_cairn':
    bound={}
    for name in ['satellite.0','satellite.1']:
        bound[name]=sum(len(ix) for o,ix in groups[name] if 'geometry' in o.name.lower())
    assert min(bound.values())>8,bound
    proof['sampledOriginalRockVertices']=bound
    head=turned('skull','Z',.36);proof['headTurn']=travel(curr,head,'skull')
    proof['stationarySatellitesDuringTurn']=still(curr,head,['satellite.0','satellite.1'])
    curr=head
    for i in range(2):
        n='satellite.'+str(i);after=translated(n,(-.029,0,-.017))
        travel(curr,after,n);still(curr,after,['skull','satellite.'+str(1-i)]);curr=after
elif slug=='warm_cairn_ram':
    after=turned('skull','Y',-.32);proof['headDrop']=travel(curr,after,'skull')
    proof['feetUnderLoweredHead']=still(curr,after,feet);curr=after
    proof['leftAndRightFaults']=[]
    for i in range(2):
        n='fault.'+str(i);after=translated(n,(0,.024,0))
        proof['leftAndRightFaults'].append(travel(curr,after,n))
        still(curr,after,['skull','fault.'+str(1-i)]);curr=after
else:
    prefix={'graveheat_matron':'lid.','lichen_back':'cap.','flint_pelt':'flint.'}[slug]
    names=sorted(n for n in groups if n.startswith(prefix));proof['separateSequence']=names
    assert len(names)==(5 if slug=='graveheat_matron' else 7)
    if slug=='graveheat_matron':proof['visibleEyeSamplesClosed']=seen('Amber fault light')
    for i,n in enumerate(names):
        if slug=='graveheat_matron':after=translated(n,(0,0,.048))
        elif slug=='lichen_back':after=turned(n,'Y',.69)
        else:after=turned(n,'X',-.44 if i==6 else .44)
        travel(curr,after,n);still(curr,after,[k for k in names if k!=n]);curr=after
    if slug=='graveheat_matron':
        proof['visibleEyeSamplesOpen']=seen('Amber fault light')
        assert proof['visibleEyeSamplesOpen']>proof['visibleEyeSamplesClosed']+12,proof
gait={}
for foot in feet:
    after=turned(foot.replace('foot','shin'),'Y',.22)
    gait[foot]=travel(curr,after,foot)
    still(curr,after,[f for f in feet if f!=foot]);curr=after
proof['independentFootTravelByBodyLength']=gait
proof['sha256']=hashlib.sha256(model.read_bytes()).hexdigest()
(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2));print(proof)