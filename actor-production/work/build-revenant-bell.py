"""Turn a hollow bronze bell with an independently pivoted iron clapper."""
from pathlib import Path
from math import sin,cos,pi
import sys,json
import bpy,bmesh,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;name=sys.argv[sys.argv.index('--')+1]
d=w/'actor-drafts/bestiary'/name;collector=name=='dusk_toll_collector'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(d/'bell-base-rig.glb'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=next(o for o in bpy.context.scene.objects if o.type=='MESH')
pts=np.array([tuple(body.matrix_world@v.co) for v in body.data.vertices])
lo,hi=pts.min(0),pts.max(0);span=hi-lo;height=span[2]
# Project into the same source-art plane used to fit the skeleton.
im=bpy.data.images.load(str(d/'metal-reference.png'));a=np.empty(im.size[0]*im.size[1]*4,np.float32)
im.pixels.foreach_get(a);alpha=a.reshape(im.size[1],im.size[0],4)[::-1,:,3]
yy,xx=np.where(alpha>.5);xmin,xmax=xx.min()*200/im.size[0],xx.max()*200/im.size[0]
ymin,ymax=yy.min()*300/im.size[1],yy.max()*300/im.size[1]
u=xmin+(pts[:,0]-lo[0])/span[0]*(xmax-xmin)
v=ymin+(hi[2]-pts[:,2])/height*(ymax-ymin)
if collector:
    take=(u>152)&(v>179);cx,top,base,radius=169.5,179,217,14.
else:
    take=(abs(u-91)<10)&(v>111)&(v<133);cx,top,base,radius=91,113,129,7.7
assert take.sum()>15
depth=float(np.median(pts[take,1]))
if not collector:
    # Open the arch all the way through. Reconstruction had bridged the void
    # from one upright to the other behind the small suspended bell.
    arch=(v>83)&(v<142)&(abs(u-91.5)<np.minimum(12,4+.85*(v-83)))
    take|=arch
def at(x,y):
    return Vector((lo[0]+(x-xmin)*span[0]/(xmax-xmin),depth,hi[2]-(y-ymin)*height/(ymax-ymin)))
center=at(cx,top);h=center.z-at(cx,base).z;r=radius*span[0]/(xmax-xmin)
bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.flatnonzero(take)],context='VERTS')
bm.to_mesh(body.data);bm.free();body.data.update()
def material(name,col,metallic,roughness):
    m=bpy.data.materials.new(name);m.use_nodes=True
    s=m.node_tree.nodes.get('Principled BSDF')
    s.inputs['Base Color'].default_value=(*col,1);s.inputs['Metallic'].default_value=metallic
    s.inputs['Roughness'].default_value=roughness
    return m
metal=material('Patinated cast bronze',(.092,.078,.041) if collector else (.056,.098,.070),.73,.58)
edge=material('Worn bronze rim',(.23,.15,.065),.72,.47)
iron=material('Forged clapper',(.058,.05,.041),.71,.62)
def bind(obj,joint,mat):
    matrix=obj.matrix_world.copy();obj.parent=rig;obj.matrix_world=matrix
    obj.vertex_groups.new(name=joint).add([v.index for v in obj.data.vertices],1,'REPLACE')
    obj.modifiers.new('Moving fitting','ARMATURE').object=rig
    obj.data.materials.append(mat)
    for f in obj.data.polygons:f.use_smooth=True
if not collector:
    start=at(cx,84);stop=at(cx,top+1)
    for i in range(8):
        pos=start.lerp(stop,i/7)
        bpy.ops.mesh.primitive_torus_add(major_segments=24,minor_segments=8,
            major_radius=(start-stop).length/11,minor_radius=height*.0015,
            location=pos,rotation=(pi/2,0,pi/2*(i%2)+.2))
        ob=bpy.context.object;ob.name='Chest suspension link'
        ob.scale=(.56,1,1);bpy.context.view_layer.update();bind(ob,'toll.bell',edge)
def turn(label,profile,mat,joint):
    verts=[];faces=[];count=64
    for j,(down,rad) in enumerate(profile):
        for k in range(count):
            t=2*pi*k/count
            verts.append((center.x+r*rad*cos(t),center.y+r*rad*sin(t),center.z-down*h))
            if j:
                i=j*count+k;after=j*count+(k+1)%count;faces.append((i-count,after-count,after,i))
    mesh=bpy.data.meshes.new(label);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(label,mesh);bpy.context.collection.objects.link(obj);bind(obj,joint,mat)
turn('Hollow toll bell',[(.005,.05),(.01,.32),(.09,.43),(.23,.53),(.61,.57),(.83,.69),(.95,.94),
                         (1,1),(1.02,.98),(1.02,.88),(.93,.80),(.78,.60),(.22,.41),(.13,.05)],metal,'toll.bell')
for down,rad in [(1,.99),(.86,.74),(.23,.54),(.13,.48)]:
    turn('Cast moulding',[(down-.009,rad-.012),(down-.005,rad+.012),(down+.005,rad+.013),(down+.011,rad-.012)],edge,'toll.bell')
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
bone=rig.data.edit_bones.new('clapper');inv=rig.matrix_world.inverted()
bone.head=inv@(center+Vector((0,0,-h*.12)));bone.tail=inv@(center+Vector((0,0,-h*1.11)))
bone.parent=rig.data.edit_bones['toll.bell']
bpy.ops.object.mode_set(mode='OBJECT')
turn('Iron clapper',[(.12,.06),(.89,.07),(.96,.17),(1.055,.21),(1.15,.12),(1.18,.01)],iron,'clapper')
dest=d/(name.replace('_','-')+'-authored.glb')
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def evaluated(name):
    bpy.context.view_layer.update();o=bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    return np.asarray([tuple(o.matrix_world@v.co) for v in o.data.vertices])
shell=evaluated('Hollow toll bell');hammer=evaluated('Iron clapper')
b=rig.pose.bones['clapper'];b.rotation_mode='XYZ';b.rotation_euler.x=.4
travel=np.linalg.norm(evaluated('Iron clapper')-hammer,axis=1).max()/h
fixed=np.linalg.norm(evaluated('Hollow toll bell')-shell,axis=1).max()/h
assert travel>.3 and fixed<.0001 and not bpy.data.actions
(d/'clapper-pose-review.json').write_text(json.dumps({'clapperTravelInBellHeights':float(travel),'shellTravel':float(fixed),'clips':0},indent=2))
print(name,travel,fixed)
