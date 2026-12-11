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
def shift(k,delta):
    apply(k,Matrix.Translation(Vector(delta)));bpy.context.view_layer.update()
def world(n):return rig.matrix_world@rig.pose.bones[n].matrix
def ray(x,y):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    hit,_,_,idx,obj,_=bpy.context.scene.ray_cast(dg,Vector(((x-240)/200,-3,1+(240-y)/200)),Vector((0,1,0)),distance=6)
    return obj.data.materials[obj.data.polygons[idx].material_index].name if hit else None
if slug=='chain_stoker':
    keys=sorted(n for n in groups if n.startswith('whip.'));allKeys=keys+['barb']
    base={k:world(k).copy() for k in allKeys}
    poses=[base[k].translation.copy() for k in allKeys]
    turn('whip.03','Y',.22);wave=capture()
    swing=drift(before,wave,['barb']);hold=drift(before,wave,['fork','boot.L','boot.R',*keys[:3]])
    assert swing>.12 and hold<1e-5
    for k in allKeys:rig.pose.bones[k].matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update();delta=Vector((.055,0,.035));shift('furnace',delta)
    start=poses[0]+delta;end=poses[-1];points=[p.copy() for p in poses]
    lengths=[(q-p).length for p,q in zip(poses,poses[1:])]
    for _ in range(70):
        points[-1]=end.copy()
        for i in range(len(keys)-1,-1,-1):points[i]=points[i+1]+(points[i]-points[i+1]).normalized()*lengths[i]
        points[0]=start.copy()
        for i,L in enumerate(lengths):points[i+1]=points[i]+(points[i+1]-points[i]).normalized()*L
        if (points[-1]-end).length<2e-6:break
    for i,k in enumerate(keys):
        a,c=poses[i:i+2];u,v=points[i:i+2];rot=(c-a).rotation_difference(v-u).to_matrix().to_4x4()
        desired=Matrix.Translation(u)@rot@Matrix.Translation(-a)@base[k]
        rig.pose.bones[k].matrix=rig.matrix_world.inverted()@desired;bpy.context.view_layer.update()
    endpoint=(world('barb').translation-end).length
    rig.pose.bones['barb'].matrix=rig.matrix_world.inverted()@base['barb'];pinned=capture()
    error=drift(before,pinned,['barb']);tension=drift(before,pinned,keys[:8]);assert endpoint<1e-5 and error<1e-5 and tension>.05,(endpoint,error,tension)
    proof=dict(articulatedChainSegments=len(keys),freeWhipTipTravel=swing,plantedFeetForkAndProximalLinksDrift=hold,maximumPinnedBarbDrift=error,pinnedChainEndpointError=endpoint,pullTravel=tension)
elif slug=='furnace_shield_guard':
    state=before;strokes=[]
    for i in range(3):
        k=f'latch.{i}';shift(k,(.117,0,0));moved=capture();flow=drift(state,moved,[k]);err=drift(state,moved,set(groups)-{k})
        assert flow>.115 and err<1e-5;strokes.append(flow);state=moved
    samples=[(214+j*8.3,y) for j in (1,2,3,4,5) for y in (208,285,360)]
    closed=[ray(x,y) for x,y in samples]
    turn('shield.door','Z',math.radians(86));opened=capture();clear=[ray(x,y) for x,y in samples]
    assert not any(m and m.startswith('Banked embers') for m in closed)
    count=sum(m is not None and m.startswith('Banked embers') for m in clear)
    e=drift(state,opened,set(groups)-{'shield.door'});assert count==len(samples) and e<1e-5,(count,clear)
    proof=dict(orderedLatchStrokes=strokes,blockedGrilleSamples=len(samples),clearFireboxSamples=count,hingeAngle=86,otherMotionOnDoorOpen=e)
elif slug=='slag_foreman':
    state=before;errors=[];keys=[f'mark.{j:02d}' for j in range(12)]
    materialSlots={}
    for k in keys:
        materialSlots[k]={ob.data.materials[0].name for ob,ix in groups[k] if len(ob.data.materials)==1}
    hot={k for k,v in materialSlots.items() if 'Coals behind the ironwork' in v}
    assert hot==set(keys)-{'mark.01'},hot
    for j,k in enumerate(keys):
        a=j*math.tau/12;P=world(k).translation.copy()
        target=Vector((-.4+.86*math.sin(a),.04+.86*math.cos(a),-.04))
        turn(k,'X',-math.pi/2);bpy.context.view_layer.update();shift(k,target-P);flat=capture()
        zSpan=float(np.ptp(flat[k][:,2]));other=drift(state,flat,set(groups)-{k})
        assert zSpan<.083 and other<1e-5,(k,zSpan,other)
        errors.append(other);state=flat
    proof=dict(deployableSectors=len(keys),hotSectors=len(hot),unlitBreak='mark.01',maxCollateralMotion=max(errors))
else:
    # Each blue aperture gets a physical, independently frozen shutter; the distant hammer clears the helmet.
    state=before;checks=[]
    for k,x in [('vent.L',109),('vent.R',188)]:
        samples=[(x+dx,214+dy) for dx in (-2,2) for dy in (-5,5)]
        opened=[ray(s,h) for s,h in samples]
        turn(k,'Z',math.pi/2);closed=capture();shut=[ray(s,h) for s,h in samples]
        a=sum(v=='Cold light at the vent' for v in opened);c=sum(v=='Cold light at the vent' for v in shut)
        err=drift(state,closed,set(groups)-{k});assert a==4 and c==0 and err<1e-5,(k,opened,shut,err)
        state=closed;checks.append([a,c])
    turn('hammer','Y',-.41);lift=capture()
    travel=drift(state,lift,['hammer']);fixed=drift(state,lift,['helmet','seal','boot.L','boot.R','vent.L','vent.R'])
    assert travel>.15 and fixed<1e-5
    shift('seal',(0,-.11,0));unsealed=capture();e=drift(lift,unsealed,set(groups)-{'seal'});assert e<1e-5
    proof=dict(eachVentBlueSamplesBeforeAndAfterClosing=checks,hammerWindupTravel=travel,headFeetVentsAndSealMotionDuringWindup=fixed,otherMotionOnTakingSeal=e)
proof['sha256']=hashlib.sha256(model.read_bytes()).hexdigest();(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2));print(proof)
