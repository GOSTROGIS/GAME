"""Blender -b -t 3 --python-exit-code 1 -P build.py -- WORK STAGE IDS..."""
from pathlib import Path
import sys,json,hashlib,math
import bpy
import numpy as np
from mathutils import Matrix
src=Path(__file__).resolve().parent;checkout=src.parents[2]
args=sys.argv[sys.argv.index('--')+1:];w,stage=map(lambda p:Path(p).resolve(),args[:2]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for actor in args[2:]:
    dest=stage/actor;dest.mkdir(parents=True,exist_ok=True)
    internal=src/'understructure.py'
    ctx=dict(__name__='afterward',__file__=str(internal),source_root=w,checkout_root=checkout,stage_root=stage)
    def run(path,namespace):
        exec(compile(path.read_text(encoding='utf-8-sig'),str(path),'exec'),namespace)
    run(internal,ctx)
    record,group,source=ctx['setup'](actor)
    ctx.update(actor=actor,folder=dest,record=record)
    run(src/'tools.py',ctx)
    if actor not in ('owey_rasp','dorra_clack','harl_tench'):ctx['registered_face']()
    run(src/('dorra.py' if actor=='dorra_clack' else 'cast.py'),ctx)
    if actor in ('illa_rung','darr_woad','uma_sallow','harl_tench'):run(src/'late_cast.py',ctx)
    ctx['rig_bones']={name:(ctx['V'](a),ctx['V'](b),parent) for name,(a,b,parent) in ctx['rig_bones'].items()}
    ctx['register']()
    bpy.ops.object.select_all(action='DESELECT')
    details=ctx['parts']
    for obj in details:
        if obj.data.uv_layers.active:obj.data.uv_layers.active.name='Pigment'
        obj.select_set(True)
    bpy.context.view_layer.objects.active=details[0]
    bpy.ops.object.join()
    joined=bpy.context.view_layer.objects.active
    joined.name=actor+' · fitted organs, hands and dress'
    ctx['parts']=[joined]
    ctx['fit_and_export'](record,group,source)
    model=dest/'model.glb';run(src.parent/'saint-studio'/'studio.py',dict(out=model,folder=dest))
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model))
    scene=bpy.context.scene;rig=next(o for o in scene.objects if o.type=='ARMATURE');meshes=[o for o in scene.objects if o.type=='MESH']
    def sample():
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();a=[]
        for ob in meshes:
            obj=ob.evaluated_get(dg);v=np.empty(len(obj.data.vertices)*3,np.float32);obj.data.vertices.foreach_get('co',v)
            mat=np.array(obj.matrix_world);a.append(v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3])
        return np.concatenate(a)
    rest=sample();controls={}
    for name in ctx['checks']:
        bone=rig.pose.bones[name];bone.rotation_mode='XYZ';bone.rotation_euler.y=.47;delta=np.linalg.norm(sample()-rest,axis=1)
        moved=np.count_nonzero(delta>2e-4);fixed=np.count_nonzero(delta<2e-5)
        assert moved>8 and fixed>80 and delta.max()>.002,(actor,name,moved,fixed,delta.max())
        controls[name]=dict(movedVertices=int(moved),stationaryVertices=int(fixed),peakTravel=round(float(delta.max()),6))
        bone.matrix_basis=Matrix.Identity(4)
    error=float(np.abs(sample()-rest).max());assert error<.0001
    ref=w/'march-concepts'/(actor+'.webp');rear=w/'march-back-paintings'/(actor+'-rear.webp')
    result=dict(id=actor,sha256=sha(model),sourcePainting=sha(ref),referenceSha256=sha(ref),rearReferenceSha256=sha(rear),sourceMesh=sha(source/'surfaced.glb'),testedJoints=controls,pose=dict(vertices=len(rest),bones=len(rig.data.bones),controls=controls,restError=error),visualDecisions=ctx['notes'],views={v:sha(dest/(v+'.webp')) for v in ['front','side','rear','combat']})
    (dest/'review.json').write_text(json.dumps(result,indent=2))
    print('FROZEN',actor,result['sha256'],controls,flush=True)




