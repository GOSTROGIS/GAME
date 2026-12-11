"""Bind the two field origins' handheld tools to their traced gloves."""
import bpy, json, sys
import numpy as np
from pathlib import Path
from mathutils import Vector
w=Path(__file__).resolve().parent
slug=sys.argv[-1]
d=w/'actor-drafts/origins'/slug
grave=slug=='grave_tithe_runner'
bounds=(158,322) if grave else (140,340)
regions={'hand.R':[(158,146),(172,146),(190,190),(194,207),(193,231),(179,232),(171,211),(158,175)]} if grave else {
'hand.R':[(166,241),(184,241),(180,265),(156,306),(153,315),(170,332),(167,342),(141,332),(137,308),(150,279)],
'hand.L':[(307,242),(324,241),(336,273),(341,316),(297,320),(294,293),(301,275)]}
def inside(x,y,polygon):
    hits=0
    for (a,b),(c,e) in zip(polygon,polygon[1:]+polygon[:1]):
        if (b>y)!=(e>y) and x<(c-a)*(y-b)/(e-b)+a:hits+=1
    return hits%2
def load(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(file))
    return max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
def points(mesh):
    return np.array([tuple(mesh.matrix_world@v.co) for v in mesh.data.vertices])
mesh=load(d/'landmark-traced-distal-torso-inset-spread-0.085-rig.glb')
p=points(mesh);uv=(p-p.min(0))/np.ptp(p,axis=0)
for name,polygon in regions.items():
    ids=[i for i,(x,_,z) in enumerate(uv) if inside(bounds[0]+x*(bounds[1]-bounds[0]),446-413*z,polygon)]
    assert len(ids)>12,(name,len(ids))
    for group in mesh.vertex_groups:group.remove(ids)
    mesh.vertex_groups[name].add(ids,1,'REPLACE')
target=d/(slug.replace('_','-')+'-authored.glb')
bpy.ops.export_scene.gltf(filepath=str(target),export_animations=False)
mesh=load(target);rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
dep=bpy.context.evaluated_depsgraph_get()
rest=points(mesh.evaluated_get(dep));tests={}
for name in regions:
    gid=mesh.vertex_groups[name].index
    ids=[v.index for v in mesh.data.vertices if any(g.group==gid and g.weight>.999 for g in v.groups)]
    for joint in [name,'thigh.'+('L' if name.endswith('R') else 'R')]:
        b=rig.pose.bones[joint];b.rotation_mode='XYZ';b.rotation_euler.x=.4;bpy.context.view_layer.update()
        moved=np.linalg.norm(points(mesh.evaluated_get(dep))[ids]-rest[ids],axis=1)/np.ptp(rest[:,2])
        peak=moved.max()
        assert peak>.002 if joint==name else peak<.00001,(joint,peak)
        tests[name+' via '+joint]={'vertices':len(ids),'peakTravel':peak}
        b.rotation_euler.x=0;bpy.context.view_layer.update()
(d/'field-tools-pose-review.json').write_text(json.dumps(tests,indent=2))
print(tests)
