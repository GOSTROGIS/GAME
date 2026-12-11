"""Verify the separate threshold, painted window hinges, and divided register after export."""
from pathlib import Path
import bpy,sys,numpy as np,json,hashlib
from mathutils import Vector
w=Path(__file__).resolve().parent;s=sys.argv[-1];d=w/'polished-renders'/s
model=d/(s.replace('_','-')+('-authored.glb' if s.startswith('ilar_') else '-cast-rig.glb'))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups]
labels=[]
for ob in objs:
    for v in ob.data.vertices:
        g=max(v.groups,key=lambda x:x.weight);labels.append(ob.vertex_groups[g.group].name if g.weight>.73 else '')
labels=np.array(labels)
def points():
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();allp=[]
    for src in objs:
        ob=src.evaluated_get(dg);p=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',p);m=np.asarray(ob.matrix_world);allp.append(p.reshape(-1,3)@m[:3,:3].T+m[:3,3])
    return np.vstack(allp)
rest=points();H=np.ptp(rest[:,2]);report={}
if s.startswith('ilar_'):
    tests=[('threshold','threshold','head'),('head','head','threshold'),('seal','seal','threshold')]
    for side,op in [('L','R'),('R','L')]:
        tests.extend([(a+'.'+side,b+'.'+side,b+'.'+op) for a,b in [('upper','fingers'),('fore','fingers'),('fingers','fingers'),('thigh','toes'),('shin','toes'),('toes','toes')]])
    dg=bpy.context.evaluated_depsgraph_get()
    for x,y in [(180,100),(284,104),(187,308),(280,321),(234,381),(239,411)]:
        pos=Vector(((x-239)/205,-1,(460-y)/205));hit=bpy.context.scene.ray_cast(dg,pos,Vector((0,1,0)),distance=2)
        assert not hit[0],(x,y,hit[4].name if hit[0] else None)
    report['clearThresholdAndLegRays']=6
elif s.startswith('subcanon'):
    tests=[(level+'.'+side,level+'.'+side,level+'.'+op) for side,op in [('L','R'),('R','L')] for level in ['upper','mid','lower']]
else:tests=[('scroll.top','scroll.fold','hand.R'),('scroll.fold','scroll.fold','scroll.top')]
for name,target,still in tests:
    b=rig.pose.bones[name];b.rotation_mode='XYZ';b.rotation_euler.x=.4;travel=np.linalg.norm(points()-rest,axis=1)/H
    ids=labels==target;motion=float(np.quantile(travel[ids],.85));drift=float(np.median(travel[labels==still]))
    assert motion>.003 and drift<.001,(name,motion,drift)
    report[name]=dict(moved=motion,stationary=drift,vertices=int(ids.sum()));b.rotation_euler.x=0
report['sha256']=hashlib.sha256(model.read_bytes()).hexdigest();(d/'attachments-pose-review.json').write_text(json.dumps(report,indent=2));print(s,len(tests),'isolated controls')
