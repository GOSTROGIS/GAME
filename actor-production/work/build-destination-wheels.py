"""Replace the fused undercarriage on Destination Erased with independent spoked wheels."""
from pathlib import Path
from math import sin,cos,pi
import json
import bpy,bmesh,numpy as np
from mathutils import Vector,Quaternion
work=Path(__file__).resolve().parent
folder=work/'actor-drafts/bestiary/destination_erased'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(folder/'metal-textured.glb'))
body=next(o for o in bpy.context.scene.objects if o.type=='MESH');body.name='Processional gate'
p=np.array([tuple(body.matrix_world@v.co) for v in body.data.vertices])
lo,hi=p.min(0),p.max(0);span=hi-lo
image=bpy.data.images.load(str(folder/'metal-reference.png'));a=np.empty(image.size[0]*image.size[1]*4,np.float32)
image.pixels.foreach_get(a);yy,xx=np.where(a.reshape(image.size[1],image.size[0],4)[::-1,:,3]>.5)
xmin,xmax=xx.min()*600/image.size[0],xx.max()*600/image.size[0]
ymin,ymax=yy.min()*400/image.size[1],yy.max()*400/image.size[1]
sx=span[0]/(xmax-xmin);sz=span[2]/(ymax-ymin)
u=xmin+(p[:,0]-lo[0])/sx;v=ymin+(hi[2]-p[:,2])/sz
def point(x,y,depth=None):
    if depth is None:
        error=((u-x)*sx)**2+((v-y)*sz)**2
        depth=float(np.median(p[np.argpartition(error,80)[:80],1]))
    return Vector((lo[0]+(x-xmin)*sx,depth,hi[2]-(y-ymin)*sz))
def material(name,col,metal,rough):
    m=bpy.data.materials.new(name);m.use_nodes=True
    s=m.node_tree.nodes.get('Principled BSDF')
    s.inputs['Base Color'].default_value=(*col,1);s.inputs['Metallic'].default_value=metal
    s.inputs['Roughness'].default_value=rough
    return m
iron=material('Pitted tire iron',(.048,.040,.034),.71,.71)
brass=material('Worn spoke bosses',(.155,.094,.043),.67,.54)
wood=material('Tarred oak',(.065,.046,.031),.13,.85)
# Wheel centres and crown-to-tire radii read on the 600 x 400 reference plane.
wheels=[(50,322,23,77,254),(113,332,24,139,265),(164,322,13,168,269),
 (193,337,22,203,267),(230,333,20,234,267),(246,305,14,246,260),
 (289,345,27,315,248),(311,332,14,323,272),(353,313,20,354,263),
 (400,343,22,403,276),(409,284,27,408,262),(450,292,29,451,266),
 (477,322,23,476,268),(512,316,14,510,276),(551,337,20,529,271)]
rig=bpy.data.objects.new('Destination Erased',bpy.data.armatures.new('Wheel axles'))
bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
base=rig.data.edit_bones.new('chassis');base.head=point(280,280);base.tail=point(281,175)
horizontal=Vector((.57,.82,0)).normalized()
up=Vector((.12,-.085,1)).normalized();axis=horizontal.cross(up).normalized()
groups=[]
# The old wheel fragments extend behind the visible side of the cart.
# Cut across the entire undercarriage at deck level before fitting the axles.
remove=v>(255+np.clip((u-210)/300,0,1)*17)
bells=[]
for i,(x,y,r,h) in enumerate([(151,120,11,22),(151,171,10,22),(416,79,13,25),(484,162,9,22)]):
    lip=point(x,y+h);c=point(x,y,lip.y)
    label=f'arrival.bell.{i+1}'
    b=rig.data.edit_bones.new(label);b.head=c;b.tail=lip;b.parent=base
    remove|=(abs(u-x)<r+2)&(v>y)&(v<y+h+3)&(abs(p[:,1]-lip.y)<sz*r*2)
    bells.append((label,c,float(r*sx),float(h*sz)))
for i,(x,y,r,mx,my) in enumerate(wheels):
    center=point(x,y)
    # Expose each wheel's hub slightly toward the reference camera.
    center.y-=sz*3
    label=f'axle.{i+1:02d}'
    bone=rig.data.edit_bones.new(label);bone.head=center;bone.tail=center+axis*r*sz*.8;bone.parent=base
    ell=((u-x)/(r*.73+3))**2+((v-y)/(r+2))**2
    remove|=(ell<1)&(abs(p[:,1]-center.y)<r*sz*1.65)
    groups.append((label,center,float(r*sz),point(mx,my),i))
bpy.ops.object.mode_set(mode='OBJECT')
bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.flatnonzero(remove)],context='VERTS')
bm.to_mesh(body.data);bm.free();body.data.update()
# Keep the high-resolution textured source on disk, simplify the rigged scene's static shell.
bpy.context.view_layer.objects.active=body
mod=body.modifiers.new('Simplify stonework','DECIMATE');mod.ratio=.47
bpy.ops.object.modifier_apply(modifier=mod.name)
def bind(ob,joint):
    matrix=ob.matrix_world.copy();ob.parent=rig;ob.matrix_world=matrix
    ob.vertex_groups.new(name=joint).add([v.index for v in ob.data.vertices],1,'REPLACE')
    ob.modifiers.new('Axle motion','ARMATURE').object=rig
bind(body,'chassis')
# Derive a glTF emissive map from the original ivory portal pixels in the baked atlas.
material=body.data.materials[0];tree=material.node_tree
bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
source=bs.inputs['Base Color'].links[0].from_node.image
pixels=np.empty(source.size[0]*source.size[1]*4,np.float32);source.pixels.foreach_get(pixels)
rgb=pixels.reshape(-1,4)[:,:3]
luminance=rgb@np.array([.2126,.7152,.0722])
strength=np.clip((luminance-.29)/.42,0,1)**1.5
light=np.ones((len(rgb),4),np.float32);light[:,:3]=strength[:,None]*[1,.91,.74]
emission=bpy.data.images.new('Blank road light',width=source.size[0],height=source.size[1],alpha=False)
emission.pixels.foreach_set(light.ravel());emission.pack()
node=tree.nodes.new('ShaderNodeTexImage');node.image=emission
tree.links.new(node.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1
# Build each complete wheel as one mesh with iron, brass and timber material slots.
def rod(verts,faces,mats,start,end,r1,r2,mat,steps=8):
    tangent=(end-start).normalized();s=tangent.cross(Vector((0,0,1)) if abs(tangent.z)<.9 else Vector((0,1,0))).normalized();t=tangent.cross(s)
    k=len(verts)
    for pos,radius in [(start,r1),(end,r2)]:
        for j in range(steps):
            ang=j*2*pi/steps;verts.append(pos+radius*(cos(ang)*s+sin(ang)*t))
    for j in range(steps):
        faces.append((k+j,k+(j+1)%steps,k+steps+(j+1)%steps,k+steps+j));mats.append(mat)
    faces.extend([tuple(k+j for j in reversed(range(steps))),tuple(k+steps+j for j in range(steps))]);mats.extend([mat,mat])
def ring(verts,faces,mats,center,radius,profile,material):
    first=len(verts);sides=36
    for radial,along in profile:
        for j in range(sides):
            t=2*pi*j/sides;verts.append(center+radius*((horizontal*cos(t)+up*sin(t))*radial+axis*along))
    for k in range(len(profile)):
        for j in range(sides):
            faces.append(tuple(first+n*sides+i for n,i in [(k,j),(k,(j+1)%sides),((k+1)%len(profile),(j+1)%sides),((k+1)%len(profile),j)]))
            mats.append(material)
def finish(name,data,joint):
    verts,faces,mats=data;m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
    o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
    for mat in [iron,brass,wood]:m.materials.append(mat)
    for f,idx in zip(m.polygons,mats):f.material_index=idx
    bind(o,joint)
mounts=([],[],[])
for side in [-1,1]:
    beam=[]
    for x,y in [(73,253),(142,253),(218,254),(313,248),(404,258),(487,267),(527,271)]:
        pos=point(x,y);pos.y+=side*span[1]*.14
        beam.append(pos)
    for a,b in zip(beam,beam[1:]):
        rod(*mounts,a,b,float(sz)*6,float(sz)*6,2,8)
for label,c,r,anchor,i in groups:
    data=([],[],[]);spokes=8 if i%3 else 10
    ring(*data,c,r,[(.80,-.10),(.98,-.10),(1,-.075),(1,.075),(.98,.10),(.80,.10)],0)
    ring(*data,c,r,[(.79,-.075),(.89,-.075),(.89,.085),(.79,.085)],2)
    rod(*data,c-axis*r*.19,c+axis*r*.20,r*.20,r*.17,1,14)
    for j in range(spokes):
        ang=2*pi*j/spokes;radial=horizontal*cos(ang)+up*sin(ang)
        rod(*data,c+radial*r*.14,c+radial*r*.87,r*.06,r*.042,2)
    finish('Road wheel '+label,data,label)
    socket=c-axis*r*.22
    rod(*mounts,socket,c+axis*r*.20,r*.11,r*.10,0)
    rod(*mounts,anchor,socket,r*.27,r*.21,2)
    rod(*mounts,socket+(anchor-socket)*.09,socket+(anchor-socket)*.19,r*.28,r*.26,1)
finish('Axle carriers',mounts,'chassis')
for label,c,r,h in bells:
    verts=[];faces=[];mats=[];steps=40
    profile=[(.01,.15),(.06,.31),(.19,.44),(.66,.55),(.84,.66),(.96,.94),
             (1,1),(1.02,.96),(1,.84),(.82,.58),(.65,.47),(.18,.33)]
    for down,rad in profile:
        for j in range(steps):
            t=2*pi*j/steps;verts.append(c+Vector((r*rad*cos(t),r*rad*sin(t),-h*down)))
    for k in range(len(profile)-1):
        for j in range(steps):
            faces.append(tuple(n*steps+i for n,i in [(k,j),(k,(j+1)%steps),(k+1,(j+1)%steps),(k+1,j)]))
            mats.append(1 if k in (0,4,5,6) else 0)
    rod(verts,faces,mats,c,c-Vector((0,0,h*1.03)),r*.10,r*.12,0)
    rod(verts,faces,mats,c-Vector((0,0,h*.94)),c-Vector((0,0,h*1.1)),r*.21,r*.10,1)
    finish('Arrival bell '+label,(verts,faces,mats),label)
dest=folder/'destination-erased-authored.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def coords(name):
    bpy.context.view_layer.update();ob=bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    return np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices])
gate=coords('Axle carriers')
rests={label:coords('Road wheel '+label) for label,*_ in groups}
report={}
for label,c,r,anchor,i in groups:
    b=rig.pose.bones[label];b.rotation_mode='XYZ';b.rotation_euler.y=.65
    posed=coords('Road wheel '+label);rest=rests[label]
    moved=float(np.max(np.linalg.norm(posed-rest,axis=1))/r)
    radial_drift=float(np.max(np.abs(np.linalg.norm(posed-np.array(c),axis=1)-np.linalg.norm(rest-np.array(c),axis=1)))/r)
    neighbour=groups[(i+1)%len(groups)][0]
    fixed=max(np.abs(coords('Axle carriers')-gate).max(),np.abs(coords('Road wheel '+neighbour)-rests[neighbour]).max())
    assert moved>.60 and radial_drift<.001 and fixed<.0001,(label,moved,radial_drift,fixed)
    report[label]=dict(travelInRadii=moved,radiusDrift=radial_drift,adjacentAndCarrierTravel=float(fixed))
    b.rotation_euler.y=0
assert not bpy.data.actions
(folder/'wheel-pose-review.json').write_text(json.dumps(report,indent=2))
bell_report={}
for label,c,r,h in bells:
    ob='Arrival bell '+label;rest=coords(ob);bone=rig.pose.bones[label];bone.rotation_mode='XYZ';bone.rotation_euler.x=.40
    moved=np.linalg.norm(coords(ob)-rest,axis=1).max()/h
    fixed=np.abs(coords('Axle carriers')-gate).max()
    assert moved>.30 and fixed<.0001
    bell_report[label]=dict(travelInBellHeights=float(moved),carrierTravel=float(fixed))
    bone.rotation_euler.x=0
(folder/'arrival-bell-review.json').write_text(json.dumps(bell_report,indent=2))
print('Verified',len(report),'axles with fixed carriers and adjacent wheels')
# Batch the rigid hardware by material for the browser, retaining each joint's weights.
# Keep the separated Blender test above for independent axle and bell assertions.
bpy.ops.object.select_all(action='DESELECT')
hardware=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name!='Processional gate']
for o in hardware:o.select_set(True)
bpy.context.view_layer.objects.active=max(hardware,key=lambda o:len(o.data.vertices))
bpy.ops.object.join()
bpy.context.object.name='Carriage hardware'
for b in rig.pose.bones:b.matrix_basis.identity()
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
hardware=next(o for o in bpy.context.scene.objects if o.name=='Carriage hardware')
meshname=hardware.name
rest=coords(meshname)
def owned(label):
    idx=hardware.vertex_groups[label].index
    return [v.index for v in hardware.data.vertices if any(g.group==idx and g.weight>.99 for g in v.groups)]
after={}
for label,_,_,_,_ in groups:
    ids=owned(label);other=owned('chassis')
    bone=rig.pose.bones[label];bone.rotation_mode='XYZ';bone.rotation_euler.y=.65
    travel=np.linalg.norm(coords(meshname)-rest,axis=1)
    assert len(ids)>20 and travel[ids].max()>.005 and travel[other].max()<1.e-5
    after[label]=float(travel[ids].max())
    bone.rotation_euler.y=0
for label,*_ in bells:
    ids=owned(label);bone=rig.pose.bones[label];bone.rotation_mode='XYZ';bone.rotation_euler.x=.4
    travel=np.linalg.norm(coords(meshname)-rest,axis=1)
    assert len(ids)>20 and travel[ids].max()>.003 and travel[owned('chassis')].max()<1.e-5
    after[label]=float(travel[ids].max());bone.rotation_euler.x=0
(folder/'merged-hardware-pose-review.json').write_text(json.dumps(after,indent=2))
print('Reimported packed game model and verified',len(after),'moving hardware joints')
