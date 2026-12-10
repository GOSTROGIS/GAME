"""Separate the arms from the mantle and line the interior of each cut."""
from pathlib import Path
import bpy
import bmesh
import numpy as np

folder=Path(__file__).resolve().parent/'actor-drafts/origins/gloamfarer'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(folder/'landmark-rig.glb'))
body=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis'))
rig=body.find_armature()
lining=bpy.data.materials.new('Sleeve lining')
lining.use_nodes=True
shader=lining.node_tree.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value=(.026,.022,.018,1)
shader.inputs['Roughness'].default_value=.96
body.data.materials.append(lining)
bm=bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
label=bm.faces.layers.int.new('anatomical_section')
faces=list(bm.faces)
pos=np.array([tuple(body.matrix_world@f.calc_center_median()) for f in faces])
height=np.ptp(pos[:,2])
def dist(name):
    bone=rig.data.bones[name]
    a=np.array(rig.matrix_world@bone.head_local)
    d=np.array(rig.matrix_world@bone.tail_local)-a
    t=np.clip((pos-a)@d/(d@d),0,1)
    return np.linalg.norm(pos-a-t[:,None]*d,axis=1)/height
arm=[]
for side in ['L','R']:
    # The cut follows the upper sleeve, narrows at the wrist and encloses the hand.
    arm.append(np.minimum.reduce([dist('upper_arm.'+side)/.055,dist('forearm.'+side)/.042,dist('hand.'+side)/.041]))
region=np.where(np.min(arm,axis=0)<1,1+np.argmin(arm,axis=0),0)
for f,i in zip(faces,region): f[label]=int(i)
for i,title in enumerate(['Torso and mantle','Left sleeve','Right sleeve']):
    piece=bm.copy()
    layer=piece.faces.layers.int['anatomical_section']
    seam=piece.edges.layers.int.new('cut')
    for e in piece.edges:
        labels={f[layer] for f in e.link_faces}
        e[seam]=int(i in labels and len(labels)>1)
    bmesh.ops.delete(piece,geom=[f for f in piece.faces if f[layer]!=i],context='FACES')
    borders=[e for e in piece.edges if e[seam] and e.is_boundary]
    filled=bmesh.ops.holes_fill(piece,edges=borders,sides=0)['faces']
    for f in filled: f.material_index=len(body.data.materials)-1
    bmesh.ops.triangulate(piece,faces=filled)
    part=body.copy()
    part.name=title
    part.data=body.data.copy()
    piece.to_mesh(part.data)
    piece.free()
    bpy.context.collection.objects.link(part)
    for v in part.data.vertices:
        active=[]
        for g in list(v.groups):
            group=part.vertex_groups[g.group]
            name=group.name
            is_arm=name.startswith(('upper_arm.','forearm.','hand.'))
            allowed=(not is_arm if i==0 else (is_arm or name.startswith('clavicle.')) and name.endswith('.L' if i==1 else '.R'))
            if allowed: active.append((group,g.weight))
            else: group.remove([v.index])
        if not active:
            active=[(part.vertex_groups[['chest','upper_arm.L','upper_arm.R'][i]],1.)]
        total=sum(w for _,w in active)
        for group,w in active:group.add([v.index],w/max(total,1e-10),'REPLACE')
bm.free()
bpy.data.objects.remove(body,do_unlink=True)
bpy.ops.export_scene.gltf(filepath=str(folder/'articulated-draft.glb'),export_animations=False)
