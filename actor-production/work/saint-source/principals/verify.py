"""Reimport a saint GLB, test independently weighted wings, and verify the wing sweep.
Usage: blender -b -P tools/gallery/saints/verify.py -- actor output-folder
"""
import bpy,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from mathutils import Matrix
here=Path(__file__).resolve().parent;repo=here.parents[2];actor,folder=sys.argv[sys.argv.index('--')+1:];d=Path(folder);d.mkdir(exist_ok=True,parents=True)
vesper=actor=='vesper_cant';model=repo/('site/fight/assets/vesper-cant.glb' if vesper else 'site/infirmary/saints/'+actor.replace('_','-')+'.glb')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(model));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');scene=bpy.context.scene;scene.render.fps=30;ad=rig.animation_data
tracks={t.name:t for t in ad.nla_tracks} if ad else {}
if ad:
    ad.action=None
    for tr in tracks.values():tr.mute=True
for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update();parts={}
for o in scene.objects:
    if o.type!='MESH' or o.hide_render or not o.visible_get():continue
    grouped={}
    for v in o.data.vertices:
        ws=[g for g in v.groups if g.weight>.99]
        if ws:grouped.setdefault(o.vertex_groups[ws[0].group].name,[]).append(v.index)
    for n,indices in grouped.items():parts.setdefault(n,[]).append((o,indices[::max(1,len(indices)//240)]))
def sample(n):
    dg=bpy.context.evaluated_depsgraph_get();data=[]
    for o,ids in parts[n]:
        e=o.evaluated_get(dg);data.extend([tuple(e.matrix_world@e.data.vertices[i].co) for i in ids])
    return np.asarray(data)
def mov(a,b):return float(np.max(np.linalg.norm(a-b,axis=1)))
controlNames=['wing.L','wing.R','wingtip.L','wingtip.R']+(['halo','hand.L','hand.R'] if vesper else ['vessel','hand.L','hand.R'])
record={}
for n in controlNames:
    fixed='wingtip.R' if n.endswith('.L') else ('wingtip.L' if n.endswith('.R') else 'head')
    b=rig.pose.bones[n];a=sample(n);ref=sample(fixed);b.rotation_mode='XYZ';b.rotation_euler.y=.45;bpy.context.view_layer.update();t=mov(a,sample(n));drift=mov(ref,sample(fixed));assert t>.003 and drift<.00005,(n,t,drift)
    record[n]={'travel':t,'fixed':fixed,'drift':drift};b.matrix_basis=Matrix.Identity(4);b.rotation_mode='QUATERNION';bpy.context.view_layer.update()
clipReport={};views={}
if vesper:
    assert set(tracks)=={'Idle','Move','Attack','Hit'}
    for n,nb in [('Idle',84),('Move',32),('Attack',54),('Hit',17)]:
        strip=tracks[n].strips[0];ad.action=strip.action;ad.action_slot=strip.action_slot;assert abs(ad.action.frame_range[1]-nb)<.1,(n,ad.action.frame_range[:])
        def coords(f):
            scene.frame_set(f);bpy.context.view_layer.update();return np.vstack([sample(k) for k in ['wingtip.L','wingtip.R','hand.L','head']])
        first=coords(0);middle=coords(30 if n=='Attack' else (3 if n=='Hit' else int(nb*.27)));last=coords(nb);dist=mov(first,middle);loop=mov(first,last);assert dist>.005 and loop<.0001,(n,dist,loop)
        clipReport[n]={'duration':nb/30,'sampleTravel':dist,'returnError':loop}
        if n=='Attack':
            for f in [0,18,30,54]:
                scene.frame_set(f);p=np.vstack([sample('wingtip.L'),sample('wingtip.R')]);views[str(f)]={'span':float(np.ptp(p[:,0])),'forwardTip':float(-np.min(p[:,1]))}
            assert views['30']['span']>1.10*views['18']['span'],views
    ad.action=None
r={'model':model.name,'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'independentControls':record,'clips':clipReport,'wingSweep':views}
(d/'encounter-pose-review.json').write_text(json.dumps(r,indent=2));print('VERIFIED',actor,r['sha256'],clipReport,views)


