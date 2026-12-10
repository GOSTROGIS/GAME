"""Free the Clinker Page's furnace fork from its boot; keep the recovered boiler texture."""
import bpy,bmesh,numpy as np,json,math
from pathlib import Path
from mathutils import Vector
from mathutils import Matrix
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/clinker_page'
src=d/json.loads((d/'traced-trial-review.json').read_text())['selected']
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis'))
def points(o):return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
p=points(mesh);lo=p.min(0);span=np.ptp(p,axis=0)
def project(pt):return 116+(pt[0]-lo[0])/span[0]*247,449-(pt[2]-lo[2])/span[2]*419
def world(x,y,depth):return Vector((lo[0]+(x-116)*span[0]/247,depth,lo[2]+(449-y)*span[2]/419))
# Reuse the undamaged boot geometry, UVs and joint weights on the fused side.
other=mesh.copy();other.data=mesh.data.copy();other.name='Rebuilt left greave';bpy.context.collection.objects.link(other)
def remove(obj,test):
    bm=bmesh.new();bm.from_mesh(obj.data)
    cut=[v for v in bm.verts if test(*project(obj.matrix_world@v.co))]
    bmesh.ops.delete(bm,geom=cut,context='VERTS');bm.to_mesh(obj.data);bm.free()
remove(other,lambda x,y: not (y>=317 and 141<=x<=245))
bm=bmesh.new();bm.from_mesh(other.data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=span[2]*1e-6)
remaining=set(bm.verts);islands=[]
while remaining:
    seed=remaining.pop();component=[seed]
    for v in component:
        for edge in v.link_edges:
            u=edge.other_vert(v)
            if u in remaining:remaining.remove(u);component.append(u)
    islands.append(component)
keep=max(islands,key=len)
bmesh.ops.delete(bm,geom=[v for group in islands if group is not keep for v in group],context='VERTS');bm.to_mesh(other.data);bm.free()
remove(mesh,lambda x,y: (x>=248 and y>=320) or (x>307 and y>276) or (x<155 and y>301))
axis_x=world(246,320,0).x
inv=other.matrix_world.inverted()
for v in other.data.vertices:
    pt=other.matrix_world@v.co;pt.x=2*axis_x-pt.x;v.co=inv@pt
bm=bmesh.new();bm.from_mesh(other.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(other.data);bm.free()
# Mirror the bone assignments by exchanging labels on the duplicate.
pairs=[(g.name[:-2]+'.L',g.name) for g in other.vertex_groups if g.name.endswith('.R')]
for left,right in pairs:
    other.vertex_groups[left].name='_swap'
    other.vertex_groups[right].name=left
    other.vertex_groups['_swap'].name=right
# The recovered greave is hollow cast iron. Only the leg joints carry its weight.
for v in other.data.vertices:
    old=[(g.group,g.weight) for g in v.groups]
    allowed=[(gid,wt) for gid,wt in old if other.vertex_groups[gid].name in ('pelvis','thigh.L','shin.L','foot.L')]
    if not allowed:allowed=[(other.vertex_groups['shin.L'].index,1)]
    for gid,_ in old:other.vertex_groups[gid].remove([v.index])
    total=sum(wt for _,wt in allowed)
    for gid,wt in allowed:other.vertex_groups[gid].add([v.index],wt/total,'REPLACE')
material=bpy.data.materials.new('Soot-dark cast iron');material.use_nodes=True
bs=material.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.059,.043,.031,1);bs.inputs['Metallic'].default_value=.61;bs.inputs['Roughness'].default_value=.56
fork=[];wrist=world(339,272,0)
ix=np.argpartition(np.linalg.norm((p-wrist)[..., [0,2]],axis=1),70)[:70]
root_depth=np.median(p[ix,1])
legvertices=points(other);front=float(legvertices[:,1].min())-.035*span[2]
def node(x,y,t):
    return world(x,y,(1-t)*root_depth+t*front)
def bar(name,a,b,r1,r2):
    axis=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=10,radius1=r1*span[2]/419,radius2=r2*span[2]/419,depth=axis.length,location=(a+b)/2)
    ob=bpy.context.object;ob.name=name;ob.rotation_euler=axis.to_track_quat('Z','Y').to_euler();ob.data.materials.append(material);fork.append(ob)
shaft=node(339,269,0);throat=node(338,326,.8)
bar('Fork shaft',shaft,throat,5.1,3.6)
bar('Fork ferrule',node(338,313,.62),node(338,324,.78),5,4.8)
ends=[node(316,345,1),node(353,345,1)]
for end in ends:bar('Iron shoulder',throat,end,3.9,3.2)
bar('Tine brace',ends[0],ends[1],3.5,3.5)
for x,y in [(317,389),(334,393),(350,386)]:
    mid=node(x-2,375,1)
    bar('Tine',node(x+1,345,1),mid,3.9,3.1)
    bar('Worn tine tip',mid,node(x-3,y,1),3.1,.85)
bpy.ops.object.select_all(action='DESELECT')
for obj in fork:obj.select_set(True)
bpy.context.view_layer.objects.active=fork[0];bpy.ops.object.join();fork=bpy.context.object;fork.name='Three-tined furnace fork'
mat=fork.matrix_world.copy();fork.parent=rig;fork.matrix_world=mat
fork.vertex_groups.new(name='hand.L').add(list(range(len(fork.data.vertices))),1,'REPLACE');fork.modifiers.new('Fixed grip','ARMATURE').object=rig
fork=[]
wrist=world(146,289,0)
ids=np.argpartition(np.linalg.norm((p-wrist)[:,[0,2]],axis=1),65)[:65]
depth=float(np.median(p[ids,1]))
def tongpt(x,y,dz=0):return world(x,y,depth+dz*span[2]/419)
pivot=tongpt(138,311,-2)
bar('Tong stem',tongpt(147,290),pivot,4.8,4.3)
for path in [[(138,311,-2),(126,325,-4),(118,341,-5),(117,356,-5),(121,365,-4)],
             [(139,311,-2),(143,326,-3),(141,343,-5),(134,355,-5),(128,360,-5)]]:
    for j,(u,v) in enumerate(zip(path,path[1:])):bar('Curved iron jaw',tongpt(*u),tongpt(*v),4.4-j*.65,4.2-j*1.12)
bpy.ops.object.select_all(action='DESELECT')
for o in fork:o.select_set(True)
bpy.context.view_layer.objects.active=fork[0];bpy.ops.object.join();tongs=bpy.context.object;tongs.name='Iron tongs'
mat=tongs.matrix_world.copy();tongs.parent=rig;tongs.matrix_world=mat
tongs.vertex_groups.new(name='hand.R').add(list(range(len(tongs.data.vertices))),1,'REPLACE');tongs.modifiers.new('Tong grip','ARMATURE').object=rig
dest=d/'clinker-page-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def positions(n):
    bpy.context.view_layer.update();o=bpy.data.objects[n].evaluated_get(bpy.context.evaluated_depsgraph_get());return points(o)
a=positions('Three-tined furnace fork');b=positions('Rebuilt left greave')
report={}
for n in ['upper_arm.L','forearm.L','hand.L','thigh.L','shin.L']:
    joint=rig.pose.bones[n];joint.rotation_mode='XYZ';joint.rotation_euler.x=.38
    f=positions('Three-tined furnace fork');g=positions('Rebuilt left greave')
    x=a-a.mean(0);y=f-f.mean(0);u,_,vh=np.linalg.svd(x.T@y)
    error=float(np.linalg.norm(x@u@vh-y,axis=1).max()/span[2])
    ft=float(np.linalg.norm(f-a,axis=1).max()/span[2]);gt=float(np.linalg.norm(g-b,axis=1).max()/span[2])
    assert error<.0001 and (ft>.012 and gt<.015 if n in ('upper_arm.L','forearm.L','hand.L') else ft<.001 and gt>.02),(n,error,ft,gt)
    report[n]=dict(forkRigidError=error,forkTravel=ft,greaveTravel=gt);joint.rotation_euler.x=0
(d/'fork-pose-review.json').write_text(json.dumps(report,indent=2))
print('Five independent fork and boot movement tests passed')


