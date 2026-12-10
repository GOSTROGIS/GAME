from pathlib import Path
import bpy
import numpy as np

work=Path(__file__).resolve().parent
folder=work/'actor-drafts/bestiary/cairn_maggot'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(folder/'paint.glb'))
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
p=np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])
lo,span=p.min(0),np.ptp(p,axis=0)
q=(p-lo)/span
rig=bpy.data.objects.new('Cairn Maggot',bpy.data.armatures.new('Cairn Maggot joints'))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
def add(name,a,b,parent=None):
    bone=rig.data.edit_bones.new(name)
    bone.head=a
    bone.tail=b
    if parent:
        bone.parent=rig.data.edit_bones[parent]
def centre(x):
    near=p[np.abs(q[:,0]-x)<.025]
    return (np.min(near,0)+np.max(near,0))/2
add('shell',centre(.21),centre(.53))
knots=[.53,.64,.75,.86,.97]
tail=[]
for i,(a,b) in enumerate(zip(knots,knots[1:])):
    name='tail.'+str(i+1)
    add(name,centre(a),centre(b),tail[-1] if tail else 'shell')
    tail.append(name)
# Detect distinct contact patches below the shell and extend each joint to its hip.
low=set(np.where(q[:,2]<.105)[0].tolist())
links={i:[] for i in low}
for edge in obj.data.edges:
    a,b=edge.vertices
    if a in low and b in low:
        links[a].append(b)
        links[b].append(a)
legs=[]
while low:
    seed=low.pop()
    group=[seed]
    for i in group:
        for j in links[i]:
            if j in low:
                low.remove(j)
                group.append(j)
    if len(group)<60 or q[group,0].mean()>.83: continue
    foot=p[group].mean(0)
    hip=foot+np.array([0,(centre(.4)[1]-foot[1])*.25,.18*span[2]])
    name='leg.'+str(len(legs)+1)
    add(name,hip,foot,'shell' if q[group,0].mean()<.58 else tail[0])
    legs.append((name,foot))
bpy.ops.object.mode_set(mode='OBJECT')
names=['shell']+tail+[name for name,_ in legs]
groups=[obj.vertex_groups.new(name=n) for n in names]
anchors=np.array([.48,.585,.695,.805,.915])
for i,(x,y,z) in enumerate(q):
    index=np.interp(x,anchors,np.arange(5))
    a=int(index)
    weights={a:1-(index-a)}
    if a<4: weights[a+1]=index-a
    if legs and z<.24:
        d=np.array([np.linalg.norm((p[i,:2]-foot[:2])/span[:2]) for _,foot in legs])
        j=d.argmin()
        w=np.clip(1-d[j]/.11,0,1)*np.clip((.24-z)/.12,0,1)
        weights={k:v*(1-w) for k,v in weights.items()}
        weights[j+5]=w
    for j,w in weights.items():
        if w>0: groups[j].add([i],float(w),'REPLACE')
world=obj.matrix_world.copy()
obj.parent=rig
obj.matrix_world=world
obj.modifiers.new('Segmented movement','ARMATURE').object=rig
bpy.ops.export_scene.gltf(filepath=str(folder/'rig-draft.glb'),export_animations=False)
print('shell,',len(tail),'tail bones,',len(legs),'contact limbs')
