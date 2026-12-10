"""Fit four-section reed legs and two suspended balance pans to the Knot-Leg Magus."""
from pathlib import Path
from math import sin,cos,pi
import json
import bpy,bmesh,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/knot_leg_magus'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(d/'metal-textured.glb'))
body=next(o for o in bpy.context.scene.objects if o.type=='MESH');body.name='Diviner in reeds'
def points(o):return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
p=points(body);lo,hi=p.min(0),p.max(0);span=hi-lo
im=bpy.data.images.load(str(d/'metal-reference.png'));pix=np.empty(im.size[0]*im.size[1]*4,np.float32);im.pixels.foreach_get(pix)
alpha=pix.reshape(im.size[1],im.size[0],4)[::-1,:,3];yy,xx=np.where(alpha>.5)
xmin,xmax=xx.min()*230/im.size[0],xx.max()*230/im.size[0];ymin,ymax=yy.min()*345/im.size[1],yy.max()*345/im.size[1]
sx=span[0]/(xmax-xmin);sz=span[2]/(ymax-ymin)
u=xmin+(p[:,0]-lo[0])/sx;v=ymin+(hi[2]-p[:,2])/sz
def at(x,y,depth=None):
    if depth is None:
        residual=((u-x)*sx)**2+((v-y)*sz)**2
        depth=float(np.median(p[np.argpartition(residual,60)[:60],1]))
    return Vector((lo[0]+(x-xmin)*sx,depth,hi[2]-(y-ymin)*sz))
# The concept shows a forward-folding left knee and a more extended right knee.
legs={'port':[(91,154),(59,195),(79,224),(67,258),(45,322)],
      'starboard':[(144,155),(163,200),(174,217),(185,260),(185,333)]}
pans={'port':((45,102),(42,164)),'starboard':((183,95),(188,169))}
rig=bpy.data.objects.new('Knot-Leg Magus',bpy.data.armatures.new('Knotted reed stride'))
bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
    g=rig.data.edit_bones.new(name);g.head=a;g.tail=b
    if parent:g.parent=rig.data.edit_bones[parent]
bone('root',at(112,155),at(114,96))
bone('hood',at(119,69),at(112,18),'root')
chains={}
for side,coords in legs.items():
    xyz=[at(*xy) for xy in coords]
    parent='root'
    for label,a,b in zip(['thigh','return','shin','foot'],xyz,xyz[1:]):
        name=side+'.'+label;bone(name,a,b,parent);chains[name]=(a,b);parent=name
panpoints={}
arms={}
for side,(hand,pan) in pans.items():
    a=at(*hand);b=at(*pan,a.y+span[1]*.015);panpoints[side]=(a,b)
    shoulder,elbow=((101,65),(82,87)) if side=='port' else ((133,64),(156,79))
    s=at(*shoulder);e=at(*elbow,(s.y+a.y)*.5)
    arms[side]=(s,e,a)
    bone('arm.'+side,s,e,'root');bone('wrist.'+side,e,a,'arm.'+side)
    bone('balance.'+side,a,b,'wrist.'+side)
bpy.ops.object.mode_set(mode='OBJECT')
# Remove the reconstructed leg and pan fragments but retain the distinctive waist knot.
remove=(v>175)|((v>154)&(u<75))|((v>155)&(u>155))|((v>163)&((u<100)|(u>131)))
remove|=((u<58)&(v>106))|((u>172)&(v>101))
remove|=((u<82)&(v>77)&(v<115))|((u>164)&(v>72)&(v<113))
xs=np.clip(np.rint(u/230*im.size[0]).astype(int),0,im.size[0]-1)
ys=np.clip(np.rint(v/345*im.size[1]).astype(int),0,im.size[1]-1)
remove|=(alpha[ys,xs]<.08)&(v>86)&(v<153)&((u<82)|(u>156))
bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.flatnonzero(remove)],context='VERTS')
bm.to_mesh(body.data);bm.free();body.data.update()
def bind(o):
    matrix=o.matrix_world.copy();o.parent=rig;o.matrix_world=matrix;o.modifiers.new('Joints','ARMATURE').object=rig
groot=body.vertex_groups.new(name='root');ghood=body.vertex_groups.new(name='hood')
for i,pt in enumerate(points(body)):
    x=xmin+(pt[0]-lo[0])/sx;y=ymin+(hi[2]-pt[2])/sz
    t=float(np.clip((83-y)/21,0,1)*np.clip((37-abs(x-114))/12,0,1));t=t*t*(3-2*t)
    if t:ghood.add([i],t,'REPLACE')
    if t<1:groot.add([i],1-t,'REPLACE')
bind(body)
mats=[]
for name,color,metal in [('Split reed',(.14,.091,.042),.06),('Dry reed edge',(.22,.153,.071),.08),('Dark rush',(.073,.053,.031),.05),('Waxed binding',(.10,.078,.041),.09),('Tarnished brass',(.119,.081,.042),.59)]:
    m=bpy.data.materials.new(name);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF')
    s.inputs['Base Color'].default_value=(*color,1);s.inputs['Roughness'].default_value=.73;s.inputs['Metallic'].default_value=metal;mats.append(m)
verts=[];faces=[];slots=[];owners=[];uvs=[]
def tube(path,radii,group,material,n=7):
    path=list(map(Vector,path));start=len(verts)
    for k,a in enumerate(path):
        direction=(path[min(k+1,len(path)-1)]-path[max(0,k-1)]).normalized()
        if k==0:
            axis=direction.cross(Vector((0,1,0)) if abs(direction.y)<.88 else Vector((1,0,0))).normalized()
        else:axis=(axis-direction*axis.dot(direction)).normalized()
        other=direction.cross(axis).normalized()
        r=radii if isinstance(radii,float) else radii[k]
        for j in range(n):
            angle=2*pi*j/n;verts.append(a+r*(cos(angle)*axis+sin(angle)*other));owners.append(group)
            uvs.append((j/n,k/(len(path)-1)))
        if k:
            for j in range(n):
                b=start+k*n;faces.append((b-n+j,b-n+(j+1)%n,b+(j+1)%n,b+j));slots.append(material)
    faces.extend([tuple(start+j for j in reversed(range(n))),tuple(len(verts)-n+j for j in range(n))]);slots.extend([material,material])
def basis(direction):
    side=direction.cross(Vector((0,1,0)) if abs(direction.y)<.88 else Vector((1,0,0))).normalized()
    return side,direction.cross(side).normalized()
fiber=bpy.data.images.load(str(d/'reed-fiber.png'));fiber.pack()
for m in mats[:4]:
    node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=fiber
    m.node_tree.links.new(node.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
for side,(s,e,a) in arms.items():
    for group,start,end,radius in [('arm.'+side,s,e,3.1),('wrist.'+side,e,a,2.2)]:
        sidevec,frontvec=basis((end-start).normalized())
        for j in range(6):
            ang=j*pi/3
            path=[start.lerp(end,k/12)+float(sx*radius)*(sidevec*cos(ang+k*.055)+frontvec*sin(ang+k*.055)) for k in range(13)]
            tube(path,float(sx*radius*.37),group,j%3)
    for j in range(3):
        offset=(j-1)*sx*1.9
        tube([a,a+Vector((offset,-sx*3,-sz*3)),a+Vector((offset*1.3,-sx*1.4,-sz*7))],
             [float(sx*1.1),float(sx*.8),float(sx*.30)],'wrist.'+side,1)
    # Delicate strips of skirt reed conceal the reconstructed back at combat distance.
    for j in range(9):
        t=j/8;shoulder=s.lerp(at(116,57),t);sign=-1 if side=='port' else 1
        length=float(sz*(30+23*sin(pi*t)))
        path=[shoulder+Vector((sign*sx*(5+8*t)*sin(pi*k/16),sx*(4+5*t)*sin(pi*k/24),-length*k/12)) for k in range(13)]
        tube(path,[float(sx*(1.45-.94*k/12)) for k in range(13)],'root',j%3)
for idx,(joint,(a,b)) in enumerate(chains.items()):
    unit=(b-a).normalized();e,f=basis(unit);radius=float(sx*[6.3,5.5,4.6,3.6][idx%4])
    for j in range(9):
        path=[];width=[];ang=j*2*pi/9
        for k in range(13):
            t=k/12;phase=ang+.32*sin(pi*t+.2*j);spread=1+.14*cos(pi*t*2)
            if joint.endswith('.foot'):spread*=.72+1.0*t*t
            path.append(a.lerp(b,t)+radius*spread*(cos(phase)*e+sin(phase)*f))
            width.append(radius*(.27+.05*sin(pi*t))*(1-.42*t if joint.endswith('.foot') else 1))
        tube(path,width,joint,j%3)
    # Cross-lashed knots hold the splayed reeds at each pivot.
    for turn in range(2):
        path=[]
        for k in range(65):
            t=k/64;ang=t*4*pi+.9*turn
            path.append(a+unit*radius*(t*1.65-.4)+radius*1.37*(cos(ang)*e+sin(ang)*f))
        tube(path,radius*.22,joint,3)
for side,(a,c) in panpoints.items():
    joint='balance.'+side;r=float(sx*19)
    for j in range(3):
        ang=j*2*pi/3
        end=c+Vector((r*cos(ang),r*sin(ang),0))
        tube([a,a.lerp(end,.48)+Vector((r*.025,0,-r*.03)),end],float(sx*.63),joint,3)
    # A shallow open dish and the single wooden counterweight in the concept.
    start=len(verts);n=40
    profile=[(.03,-.40),(.46,-.32),(.90,-.13),(1,0),(.96,.035),(.84,-.085),(.43,-.24),(.03,-.31)]
    for rad,h in profile:
        for k in range(n):
            ang=2*pi*k/n;verts.append(c+Vector((r*rad*cos(ang),r*rad*sin(ang),r*h)));owners.append(joint);uvs.append((k/n,h))
    for k in range(len(profile)-1):
        for j in range(n):
            faces.append(tuple(start+a*n+b for a,b in [(k,j),(k,(j+1)%n),(k+1,(j+1)%n),(k+1,j)]));slots.append(4)
    tube([c-Vector((0,0,r*.24)),c+Vector((r*.07,0,r*.76))],[r*.18,r*.21],joint,0,9)
mesh=bpy.data.meshes.new('Lashed legs and balances');mesh.from_pydata(verts,[],faces);mesh.update()
layer=mesh.uv_layers.new()
for loop in mesh.loops:layer.data[loop.index].uv=uvs[loop.vertex_index]
parts=bpy.data.objects.new('Lashed legs and balances',mesh);bpy.context.collection.objects.link(parts)
for m in mats:mesh.materials.append(m)
for face,mat in zip(mesh.polygons,slots):face.material_index=mat;face.use_smooth=True
for name in set(owners):parts.vertex_groups.new(name=name).add([i for i,s in enumerate(owners) if s==name],1,'REPLACE')
bind(parts)
dest=d/'knot-leg-magus-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');parts=bpy.data.objects['Lashed legs and balances']
def evaluated(o):
    bpy.context.view_layer.update();return points(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=evaluated(parts)
def ids(row):
    idx=parts.vertex_groups[row].index
    return [v.index for v in parts.data.vertices if any(g.group==idx and g.weight>.99 for g in v.groups)]
report={}
for side,other in [('port','starboard'),('starboard','port')]:
    for segment in ['thigh','return','shin','balance']:
        pivot='balance.'+side if segment=='balance' else side+'.'+segment
        end=pivot if segment=='balance' else side+'.foot'
        b=rig.pose.bones[pivot];b.rotation_mode='XYZ';b.rotation_euler.x=.34
        travel=np.linalg.norm(evaluated(parts)-rest,axis=1)/span[2]
        moved=float(travel[ids(end)].max());still=float(travel[ids(other+'.foot')].max())
        assert moved>.03 and still<.0001,(pivot,moved,still)
        report[pivot]=dict(maximumTipTravel=moved,oppositeFootTravel=still);b.rotation_euler.x=0
assert not bpy.data.actions
(d/'knot-pose-review.json').write_text(json.dumps(report,indent=2));print('Verified',len(report),'independent stride and pan tests')
