"""Restore the Warehouse of One Body's caged lantern, crooked staff and articulated iron frame."""
from pathlib import Path
from math import sin,cos,pi
import json,bpy,bmesh,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent
d=w/'actor-drafts/bestiary/warehouse_one_body'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(d/'textured.glb'))
m=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
pts=np.array([tuple(m.matrix_world@v.co) for v in m.data.vertices])
lo=pts.min(0);span=np.ptp(pts,axis=0);unit=span[2]/414
def pos(x,y,depth=0):return Vector((lo[0]+(x-105)*span[0]/269,lo[1]+span[1]*.39+depth*unit,lo[2]+(447-y)*unit))
def xy(p):return np.array([105+(p[0]-lo[0])*269/span[0],447-(p[2]-lo[2])/unit])
bm=bmesh.new();bm.from_mesh(m.data)
cut=[v for v in bm.verts if (lambda a: a[0]>355 and a[1]<155)(xy(m.matrix_world@v.co))]
bmesh.ops.delete(bm,geom=cut,context='VERTS');bm.to_mesh(m.data);bm.free()
rig=bpy.data.objects.new('Warehouse walking frame',bpy.data.armatures.new('Iron frame and grips'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT');segments={}
def bone(n,a,b,parent=None):
    item=rig.data.edit_bones.new(n);item.head=pos(*a);item.tail=pos(*b)
    if parent:item.parent=rig.data.edit_bones[parent]
    segments[n]=(np.asarray(a[:2]),np.asarray(b[:2]))
bone('chassis',(235,291),(235,146));bone('tower',(235,146),(243,39),'chassis')
for suffix,s,e,g,h,k,f in [('R',(183,121),(163,190),(119,209),(204,264),(202,324),(177,434)),('L',(300,122),(317,176),(351,207),(273,262),(281,333),(279,435))]:
    bone('arm.'+suffix,s,e,'chassis');bone('forearm.'+suffix,e,g,'arm.'+suffix)
    bone('grip.'+suffix,g,(g[0]+(-10 if suffix=='R' else 10),g[1]+8),'forearm.'+suffix)
    bone('thigh.'+suffix,h,k,'chassis');bone('shin.'+suffix,k,f,'thigh.'+suffix)
bone('lantern.swing',(119,215),(119,309),'grip.R');bone('staff',(350,209),(367,100),'grip.L')
bpy.ops.object.mode_set(mode='OBJECT');groups={n:m.vertex_groups.new(name=n) for n in segments}
for v in m.data.vertices:
    p=xy(m.matrix_world@v.co)
    side='R' if p[0]<236 else 'L'
    if p[1]>284: choices=['thigh.'+side,'shin.'+side,'chassis'] if p[1]<313 else ['thigh.'+side,'shin.'+side]
    elif p[1]<110:choices=['tower','chassis']
    elif (p[0]<187 or p[0]>296) and p[1]<238:choices=['arm.'+side,'forearm.'+side,'grip.'+side]
    else:choices=['chassis','tower'] if p[1]<155 else ['chassis']
    weights=[]
    for n in choices:
        a,b=segments[n];u=np.clip(np.dot(p-a,b-a)/np.dot(b-a,b-a),0,1);weights.append((1+np.linalg.norm(p-a-u*(b-a))/9)**-5)
    for n,wt in zip(choices,weights):groups[n].add([v.index],wt/sum(weights),'REPLACE')
mod=m.modifiers.new('Iron joints','ARMATURE');mod.object=rig
def material(name,color,metal,rough):
    v=bpy.data.materials.new(name);v.use_nodes=True;s=v.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*color,1);s.inputs['Metallic'].default_value=metal;s.inputs['Roughness'].default_value=rough;return v
iron=material('Blackened iron',(.057,.041,.032),.76,.47);gold=material('Worn bronze edges',(.28,.18,.087),.75,.38);stone=material('Indigo lamp glass',(.034,.026,.090),.38,.22)
def rod(name,a,b,r1,r2,mat,joint):
    delta=b-a;bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=r1*unit,radius2=r2*unit,depth=delta.length,location=(a+b)/2)
    o=bpy.context.object;o.name=name;o.rotation_euler=delta.to_track_quat('Z','Y').to_euler();bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.data.materials.append(mat)
    vg=o.vertex_groups.new(name=joint);vg.add(list(range(len(o.data.vertices))),1,'REPLACE');md=o.modifiers.new('Grip attachment','ARMATURE');md.object=rig
def lamp(cx,cy,joint,lean=0):
    def at(h):return pos(cx+lean*h,cy+h,-4)
    rod('Indigo lamp',at(16),at(-16),6,6,stone,joint)
    for y,ra,rb in [(-28,0,8),(-19,8,10),(-16,10,8),(14,8,10),(17,10,8),(20,8,0)]:
        rod('Lantern collar',at(y),at(y+(9 if y in [-28,20] else 3)),ra,rb,gold,joint)
    for i in range(6):
        of=Vector((cos(i*pi/3)*8*unit,sin(i*pi/3)*8*unit,0))
        rod('Lantern cage',at(-18)+of,at(18)+of,1,1,iron,joint)
def staff_point(y):return pos(350+(209-y)*.12,y,-4)
for a,b,r1,r2 in [(444,430,0,3.2),(430,115,3.2,3.7),(75,37,3.8,.3)]:
    rod('Pilgrim staff',staff_point(a),staff_point(b),r1,r2,iron,'staff')
for y in [424,345,282,225,192,136,79]:rod('Bronze binding',staff_point(y+3),staff_point(y-3),4.2,4.2,gold,'staff')
lamp(363,104,'staff',-.12)
lamp(118,302,'lantern.swing')
for dx in [-3,3]:rod('Lantern hanger',pos(119,217,-4),pos(118+dx,276,-4),.65,.65,gold,'lantern.swing')
out=d/'warehouse-one-body-authored.glb';bpy.ops.export_scene.gltf(filepath=str(out),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(out))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');dg=bpy.context.evaluated_depsgraph_get()
def point(o):return o.evaluated_get(dg).matrix_world@o.evaluated_get(dg).data.vertices[0].co
receipts={}
for name,other in [('lantern.swing','staff'),('staff','lantern.swing')]:
    src=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(('Lantern','Pilgrim','Indigo','Bronze')) and any(o.vertex_groups[g.group].name==name and g.weight>.99 for g in o.data.vertices[0].groups)]
    assert src
    for j in [name,other]:
        base=[point(o) for o in src];b=rig.pose.bones[j];b.rotation_mode='XYZ';b.rotation_euler.x=.36;bpy.context.view_layer.update()
        delta=max((point(o)-p).length for o,p in zip(src,base))/span[2]
        assert delta>.015 if j==name else delta<.0001,(name,j,delta)
        receipts[name+' via '+j]=delta;b.rotation_euler.x=0;bpy.context.view_layer.update()
(d/'warehouse-pose-review.json').write_text(json.dumps(receipts,indent=2))

