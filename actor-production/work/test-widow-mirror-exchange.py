"""Swap two reflected spiders in the exported GLB while their host glass stays fixed."""
import bpy,numpy as np,json,hashlib
from mathutils import Vector,Matrix
from pathlib import Path
w=Path(__file__).resolve().parent;folder=w/'polished-renders/widow_in_the_glass';model=folder/'widow-in-the-glass-authored.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
meshes=[m for m in bpy.context.scene.objects if m.type=='MESH' and m.vertex_groups]
def sample():
    bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();groups={}
    for obj in meshes:
        ev=obj.evaluated_get(deps);xyz=np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices])
        for group in obj.vertex_groups:
            if not group.name.startswith(('image.','mirror.')):continue
            ix=[v.index for v in obj.data.vertices if any(g.group==group.index and g.weight>.98 for g in v.groups)]
            if ix:groups.setdefault(group.name,[]).append(xyz[ix])
    return {k:np.vstack(v) for k,v in groups.items()}
a=sample();ready={}
for old,new,normal0,normal1 in [(0,4,(.16,-1,.21),(-.18,-1,-.19)),(4,0,(-.18,-1,-.19),(.16,-1,.21))]:
    src='image.'+str(old);other='image.'+str(new)
    rot=Vector(normal0).normalized().rotation_difference(Vector(normal1).normalized()).to_matrix().to_4x4()
    p=Vector(a[src].mean(axis=0));q=Vector(a[other].mean(axis=0));shift=Matrix.Translation(q)@rot@Matrix.Translation(-p)
    bone=rig.pose.bones[src];world=rig.matrix_world;ready[src]=world.inverted()@shift@world@bone.matrix
for name,M in ready.items():rig.pose.bones[name].matrix=M
b=sample();peaks={}
for src,dest in [('image.0','image.4'),('image.4','image.0')]:
    err=float(np.linalg.norm(b[src].mean(axis=0)-a[dest].mean(axis=0)));assert err<1e-5
    peaks[src]={'destination':dest,'centroidError':err,'vertices':len(b[src])}
still=max(np.linalg.norm(b[k]-v,axis=1).max() for k,v in a.items() if k not in ready)
assert still<1e-5
(folder/'mirror-exchange-review.json').write_text(json.dumps({'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'exchange':peaks,'maxOtherMirrorOrImageMotion':float(still)},indent=2))
print('Two reflected images traded locations while all six shards stayed fixed',float(still))
