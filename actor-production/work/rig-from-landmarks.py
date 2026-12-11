"""Fit a draft skeleton to a humanoid and assess the exported skin in Blender."""
import bpy
import json
import sys
from pathlib import Path
import numpy as np

work=Path(__file__).resolve().parent
folder=work/'actor-drafts'/sys.argv[sys.argv.index('--')+1]
if '--traced' in sys.argv:
    traced=json.loads((folder/'traced-joints.json').read_text())['points']
    landmarks=np.array([traced.get(str(i),[np.nan,np.nan]) for i in range(33)])
else:
    landmarks=np.array(json.loads((folder/'landmarks.json').read_text()))
src=folder/('mantle-draft.glb' if (folder/'mantle-draft.glb').exists() else 'textured.glb')
if '--registered' in sys.argv:
    src=folder/'registered.glb'
if '--rebuilt-body' in sys.argv:
    src=folder/'body-textured.glb'
    boxes=json.loads((folder/'body-reference-bounds.json').read_text())
    old,new=np.asarray(boxes['original']),np.asarray(boxes['body'])
    landmarks[:,:2]=(old[:2]+landmarks[:,:2]*(old[2:]-old[:2])-new[:2])/(new[2:]-new[:2])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
mesh=max(objects,key=lambda o:len(o.data.vertices))
def coords(obj):
    return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])
p=coords(mesh)
lo,hi=p.min(0),p.max(0)
height=hi[2]-lo[2]
def joint(i):
    u,v=landmarks[i,:2]
    x=lo[0]+u*(hi[0]-lo[0])
    z=hi[2]-v*height
    error=(p[:,0]-x)**2+(p[:,2]-z)**2
    near=p[np.argpartition(error,96)[:96],1]
    return np.array([x,np.median(near),z])
hip=(joint(23)+joint(24))/2
shoulder=(joint(11)+joint(12))/2
ear=(joint(7)+joint(8))/2
neck=ear*.40+shoulder*.60
axis=(ear-shoulder)/np.linalg.norm(ear-shoulder)
rig=bpy.data.objects.new(folder.name+' skeleton',bpy.data.armatures.new('Humanoid joints'))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
parts=[]
def bone(name,a,b,parent=None):
    part=rig.data.edit_bones.new(name)
    part.head=a
    part.tail=b
    if parent: part.parent=rig.data.edit_bones[parent]
    parts.append((name,a,b))
mid=hip+(shoulder-hip)*.27
chest=hip+(shoulder-hip)*.62
bone('pelvis',hip,mid)
bone('spine',mid,chest,'pelvis')
bone('chest',chest,shoulder,'spine')
bone('neck',shoulder,neck,'chest')
bone('head',neck,ear+axis*height*.065,'neck')
for side,offset in [('L',0),('R',1)]:
    def j(i):return joint(i+offset)
    bone('clavicle.'+side,shoulder,j(11),'chest')
    bone('upper_arm.'+side,j(11),j(13),'clavicle.'+side)
    bone('forearm.'+side,j(13),j(15),'upper_arm.'+side)
    bone('hand.'+side,j(15),j(19),'forearm.'+side)
    bone('thigh.'+side,j(23),j(25),'pelvis')
    bone('shin.'+side,j(25),j(27),'thigh.'+side)
    bone('foot.'+side,j(27),j(31),'shin.'+side)
bpy.ops.object.mode_set(mode='OBJECT')
groups=[]
distances=[]
for name,a,b in parts:
    d=b-a
    # Interior samples keep adjoining bones distinguishable at a shared hinge.
    inset=.22 if '--inset' in sys.argv else 0
    frac=np.clip((p-a)@d/max(d@d,1e-9),inset,1-inset)
    distances.append(np.linalg.norm(p-a-frac[:,None]*d,axis=1))
    groups.append(mesh.vertex_groups.new(name=name))
distances=np.array(distances).T
if '--surface' in sys.argv:
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        source=Path(scratch)/'bones.npz'
        output=Path(scratch)/'distances.npy'
        np.savez(source,positions=p,edges=np.array([e.vertices[:] for e in mesh.data.edges]),
                 bones=np.array([(a,b) for _,a,b in parts]))
        subprocess.run([str(work/'reconstruction-env/Scripts/python.exe'),
                        str(work/'surface-bone-distances.py'),str(source),str(output)],check=True)
        surface=np.load(output)
        # Small detached components may have no bone sample.
        connected=np.isfinite(surface).any(axis=1)
        updated=np.minimum(surface[connected],3*height)
        if '--tunic' in sys.argv:
            # Retain the leg fit below the tunic, with a smooth transition at the hips.
            mix=np.clip((p[connected,2]-hip[2]+height*.08)/(height*.14),0,1)
            mix=(mix*mix*(3-2*mix))[:,None]
            updated=(1-mix)*distances[connected]+mix*updated
        distances[connected]=updated
spread=float(sys.argv[sys.argv.index('--spread')+1]) if '--spread' in sys.argv else .047
field=(distances**2+(height*spread)**2)**-1.65
indices=np.argsort(-field,axis=1)[:,:5]
ordered=np.take_along_axis(field,indices,axis=1)
weights=np.maximum(ordered[:,:4]-ordered[:,4:],1e-9)
indices=indices[:,:4]
weights/=weights.sum(1,keepdims=True)
if '--root-residual' in sys.argv:
    # Near equidistant groups, carry discarded influence on the root so
    # normalizing tiny differences cannot send adjacent vertices apart.
    scores=field/field.sum(1,keepdims=True)
    rank=np.argsort(-scores[:,1:],axis=1)[:,:4]+1
    top=np.take_along_axis(scores,rank,axis=1)
    kept=top[:,:3]-top[:,3:4]
    indices=np.column_stack([np.zeros(len(p),dtype=int),rank[:,:3]])
    weights=np.column_stack([1-kept.sum(1),kept])
if '--torso-residual' in sys.argv:
    # Use chest support above the shoulders and pelvis support below the belt.
    # Keep both anchors through the transition so neighboring faces stay continuous.
    scores=field/field.sum(1,keepdims=True)
    if '--distal-emphasis' in sys.argv:
        scores=scores**1.5
        scores/=scores.sum(1,keepdims=True)
    allowed=np.array([j for j in range(scores.shape[1]) if j not in (0,2)])
    rank=allowed[np.argsort(-scores[:,allowed],axis=1)[:,:3]]
    top=np.take_along_axis(scores,rank,axis=1)
    kept=top[:,:2]-top[:,2:3]
    support=1-kept.sum(1)
    chest_share=np.clip((p[:,2]-hip[2])/(shoulder[2]-hip[2]),0,1)
    chest_share=chest_share*chest_share*(3-2*chest_share)
    indices=np.column_stack([np.zeros(len(p),dtype=int),np.full(len(p),2),rank[:,:2]])
    weights=np.column_stack([support*(1-chest_share),support*chest_share,kept])
if '--diffuse' in sys.argv:
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        inputs=Path(scratch)/'source.npz'
        result=Path(scratch)/'solution.npz'
        mesh.data.calc_loop_triangles()
        triangles=np.array([t.vertices[:] for t in mesh.data.loop_triangles])
        np.savez(inputs,positions=p,weights=field/field.sum(1,keepdims=True),triangles=triangles)
        radius=sys.argv[sys.argv.index('--diffuse')+1]
        subprocess.run([str(work/'reconstruction-env/Scripts/python.exe'),str(work/'smooth-actor-skin.py'),str(inputs),str(result),radius],check=True)
        with np.load(result) as data:
            indices,weights=data['indices'],data['weights']
for i in range(len(p)):
    for n,w in zip(indices[i],weights[i]):groups[n].add([i],float(w),'REPLACE')
for obj in objects:
    mat=obj.matrix_world.copy()
    obj.parent=rig
    if obj!=mesh:
        obj.parent_type='BONE'
        obj.parent_bone='chest'
    obj.matrix_world=mat
mesh.modifiers.new('Skin','ARMATURE').object=rig
variant='diffused-'+radius if '--diffuse' in sys.argv else 'landmark'
if '--traced' in sys.argv:variant+='-traced'
if '--distal-emphasis' in sys.argv:variant+='-distal'
if '--torso-residual' in sys.argv:variant+='-torso'
if '--root-residual' in sys.argv:variant+='-residual'
if '--inset' in sys.argv:variant+='-inset'
if '--rebuilt-body' in sys.argv:
    variant+='-body'
if '--surface' in sys.argv:
    variant+='-surface'
if '--tunic' in sys.argv:
    variant+='-tunic'
if '--spread' in sys.argv:
    variant+='-spread-'+str(spread)
dest=folder/(variant+'-rig.glb')
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis'))
def evaluated():
    bpy.context.view_layer.update()
    return coords(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=evaluated()
edges=np.array([e.vertices[:] for e in mesh.data.edges])
def lengths(p):return np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)
initial=lengths(rest)
stats={}
for name,distal in [('upper_arm.L','hand.L'),('upper_arm.R','hand.R'),('thigh.L','foot.L'),('thigh.R','foot.R')]:
    part=rig.pose.bones[name]
    part.rotation_mode='XYZ'
    part.rotation_euler.x=.40
    posed=evaluated()
    group=mesh.vertex_groups[distal].index
    ids=[v.index for v in mesh.data.vertices if any(g.group==group and g.weight>.65 for g in v.groups)]
    ratios=lengths(posed)[initial>1e-5]/initial[initial>1e-5]
    travel=np.linalg.norm(posed-rest,axis=1)/height
    stats[name]=dict(distalVertices=len(ids),medianTravel=float(np.median(travel[ids])) if ids else None,
                     edgesStretchedDouble=int(np.sum(ratios>2)),maxStretch=float(ratios.max()))
    if '--map' in sys.argv:
        eligible=edges[initial>1e-5]
        # Use the same frontal projection as the landmark fitter.
        centers=rest[eligible].mean(axis=1)
        uv=(centers[:,[0,2]]-lo[[0,2]])/(hi-lo)[[0,2]]
        uv[:,1]=1-uv[:,1]
        affected=np.flatnonzero(ratios>2)
        stats[name]['stretchedEdgesUV']=[
            [round(float(uv[i,0]),4),round(float(uv[i,1]),4),round(float(ratios[i]),2)]
            for i in affected]
    part.rotation_euler.x=0
(folder/(variant+'-strain-map.json' if '--map' in sys.argv else
         'deformation-review.json' if variant=='landmark' else variant+'-deformation.json')).write_text(json.dumps(stats,indent=2))
print({name:record['maxStretch'] for name,record in stats.items()})






