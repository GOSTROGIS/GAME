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
def ends(n):
    p=rig.pose.bones[n];return (rig.matrix_world@p.head,rig.matrix_world@p.tail)
if slug=='wheel_porter':
    p=rig.pose.bones['wheel'];origin,tip=ends('wheel');axis=(tip-origin).normalized();turn('wheel',axis,math.pi/3);rolled=capture()
    unchanged=drift(before,rolled,set(groups)-{'wheel'});travel=drift(before,rolled,['wheel'])
    def radial(points):
        q=points-np.array(origin);return np.linalg.norm(q-np.outer(q@np.array(axis),axis),axis=1)
    runout=float(np.max(abs(radial(before['wheel'])-radial(rolled['wheel']))))
    assert travel>.35 and unchanged<1e-6 and runout<1e-5
    turn('camber','X',.18);banked=capture();tilt=drift(rolled,banked,['wheel']);assert tilt>.08 and drift(rolled,banked,['case','shoe.L','shoe.R'])<1e-5
    turn('thigh.L','X',.49);step=capture();shoe=drift(banked,step,['shoe.L']);lock=drift(banked,step,['shoe.R','wheel'])
    assert shoe>.12 and lock<1e-6
    proof=dict(wheelRotationDegrees=60,radiusRunout=runout,movingRimTravel=travel,caseAndFeetTravel=unchanged,bankedWheelTravel=tilt,stoppedWheelAndOtherFootMotion=lock,freeStepTravel=shoe)
elif slug=='wax_driver':
    # Read the sign: pull the sealed driver toward it, preserving both lower rope-end positions.
    joints=[f'rein.{s}.{i}' for s in ['L','R'] for i in range(5)]
    world=rig.matrix_world.copy()
    base={n:world@rig.pose.bones[n].matrix.copy() for n in [*joints,'seal.L','seal.R']}
    pts={n:(base[n].translation.copy(),base[(f'rein.{side}.{i+1}' if i<4 else 'seal.'+side)].translation.copy()) for side in ['L','R'] for i in range(5) for n in [f'rein.{side}.{i}']}
    delta=Vector((-.070,-.055,-.012));apply('hips',Matrix.Translation(delta));bpy.context.view_layer.update()
    err=[];real=[]
    for side in ['L','R']:
        keys=[f'rein.{side}.{i}' for i in range(5)]
        start=pts[keys[0]][0]+delta;end=pts[keys[-1]][1]
        L=np.array([(pts[k][1]-pts[k][0]).length for k in keys]);frac=np.r_[0,np.cumsum(L)/L.sum()]
        for i,n in enumerate(keys):
            a,c=pts[n];u=start+(end-start)*frac[i];v=start+(end-start)*frac[i+1]
            orig=(c-a).normalized();new=(v-u).normalized()
            rot=orig.rotation_difference(new).to_matrix().to_4x4()
            P=base[n].copy();local=Matrix.Scale((v-u).length/(c-a).length,4)
            transformed=Matrix.Translation(u)@rot@Matrix.Translation(-a)@P@local
            rig.pose.bones[n].matrix=world.inverted()@transformed;bpy.context.view_layer.update()
            actual=world@rig.pose.bones[n].matrix@base[n].inverted();aa,cc=actual@a,actual@c;err.extend([(aa-u).length,(cc-v).length])
        rig.pose.bones['seal.'+side].matrix=world.inverted()@base['seal.'+side];bpy.context.view_layer.update()
        # The rendered segment centers must follow the new line, not just the armature.
        pulled=capture();direction=np.array((end-start).normalized())
        for k in keys:
            center=pulled[k].mean(0)-np.array(start)
            real.append(float(np.linalg.norm(center-np.dot(center,direction)*direction)))
    pulled=capture();stationary=drift(before,pulled,['signpost','letter','seal.L','seal.R'])
    motion=drift(before,pulled,['headWax']);assert max(err)<1e-4 and max(real)<.025 and stationary<1e-5 and motion>.07,(max(err),max(real),stationary,motion)
    apply('letter',Matrix.Translation(Vector((.05,0,.05))));scraped=capture();still=drift(pulled,scraped,set(groups)-{'letter'});assert still<1e-5
    proof=dict(driverTravel=motion,signAndSuspensionTravel=stationary,maxReinEndpointError=max(err),maximumWaxCenterDeviation=max(real),otherMotionWhenLetterRemoved=still)
else:
    A='blade.A';B='blade.B'
    pivot=np.array(ends(A)[0])
    def tips(a,k):
        v=a[k];return v[np.argmax(np.linalg.norm(v-pivot,axis=1))]
    av,bv=tips(before,A),tips(before,B)
    direction=lambda p:(p-pivot)[[0,2]]
    va=direction(av);vb=direction(bv);ang=math.atan2(va[0]*vb[1]-va[1]*vb[0],va@vb)
    # In Blender a world-Y rotation is clockwise on the frontal X/Z plane.
    turn(A,'Y',-ang*.5);turn(B,'Y',ang*.5);cut=capture()
    aa=direction(tips(cut,A));bb=direction(tips(cut,B));angle=math.acos(np.clip((aa@bb)/(np.linalg.norm(aa)*np.linalg.norm(bb)),-1,1))
    fixed=drift(before,cut,set(groups)-{A,B});assert angle<.015 and abs(ang)>.075 and fixed<1e-5,(angle,ang,fixed)
    errors=[]
    for side in ['L','R']:
        k='route.'+side;p=rig.pose.bones[k];p.scale.y=.32;short=capture()
        disp=drift(cut,short,[k]);err=drift(cut,short,[f'stake.{side}','route.'+('R' if side=='L' else 'L'),A,B])
        assert disp>.27 and err<1e-5,(disp,err)
        errors.append(err);p.scale.y=1;bpy.context.view_layer.update()
    proof=dict(openBladeAngleDegrees=math.degrees(abs(ang)),closedBladeAngleDegrees=math.degrees(angle),bodyMotionDuringCut=fixed,maxOtherRouteAndTagDrift=max(errors))
proof['sha256']=hashlib.sha256(model.read_bytes()).hexdigest();(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2));print(proof)
