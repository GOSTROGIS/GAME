"""Rig the reed mask, three jointed stilts and six independent charms of the Charm Mite."""
from pathlib import Path
from math import sin,cos,pi
import bpy,bmesh,json,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/charm_mite'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(d/'metal-textured.glb'))
body=next(o for o in bpy.context.scene.objects if o.type=='MESH');body.name='Reed mask and stilts'
def positions(obj):
    return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])
p=positions(body);lo,hi=p.min(0),p.max(0);span=hi-lo
im=bpy.data.images.load(str(d/'metal-reference.png'));pixels=np.empty(im.size[0]*im.size[1]*4,np.float32);im.pixels.foreach_get(pixels)
ys,xs=np.where(pixels.reshape(im.size[1],im.size[0],4)[::-1,:,3]>.5)
xmin,xmax=xs.min()*200/im.size[0],xs.max()*200/im.size[0];ymin,ymax=ys.min()*300/im.size[1],ys.max()*300/im.size[1]
sx,sz=span[0]/(xmax-xmin),span[2]/(ymax-ymin)
def world(x,h,z):
    return Vector((lo[0]+x*span[0],lo[1]+(1-z)*span[1],lo[2]+h*span[2]))
def art(x,y,depth):
    return Vector((lo[0]+(x-xmin)*sx,hi[1]-depth*span[1],hi[2]-(y-ymin)*sz))
q=(p-lo)/span;q[:,1]=1-q[:,1]
u=xmin+q[:,0]*(xmax-xmin);v=ymin+(1-q[:,2])*(ymax-ymin)
rig=bpy.data.objects.new('Charm Mite',bpy.data.armatures.new('Stilts and charm pivots'));bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(label,a,b,parent=None):
    ob=rig.data.edit_bones.new(label);ob.head=a;ob.tail=b
    if parent:ob.parent=rig.data.edit_bones[parent]
bone('seed',world(.45,.49,.54),world(.44,.63,.54))
bone('mask',art(118,123,.54),art(124,26,.53),'seed')
legs={'port':[(.40,.51,.56),(.34,.35,.67),(.23,.007,.96)],
      'rear':[(.46,.50,.46),(.47,.32,.43),(.49,.050,.37)],
      'starboard':[(.53,.51,.54),(.60,.35,.67),(.73,.005,.99)]}
for name,(a,b,c) in legs.items():
    bone(name+'.thigh',world(*a),world(*b),'seed');bone(name+'.stilt',world(*b),world(*c),name+'.thigh')
charms=[('port.outer',29,114,155,.89,-.4),('port.mid',42,113,172,.85,.19),('port.inner',56,112,168,.79,.46),
        ('starboard.inner',143,123,170,.53,-.22),('starboard.mid',155,126,176,.43,.38),('starboard.outer',166,129,165,.34,.65)]
for name,x,y,cy,depth,angle in charms:bone('charm.'+name,art(x,y,depth),art(x,cy,depth),'seed')
bpy.ops.object.mode_set(mode='OBJECT')
# Replace the fused pendant geometry, keeping the supporting yoke.
remove=((u<66)&(v>118))|((u>134)&(v>124+.29*(u-138)))
# Do not clip the right stilt where it approaches the edge of the charm rack.
remove &= v<203
bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.flatnonzero(remove)],context='VERTS')
bm.to_mesh(body.data);bm.free();body.data.update()
p=positions(body);q=(p-lo)/span;q[:,1]=1-q[:,1]
u=xmin+q[:,0]*(xmax-xmin);v=ymin+(1-q[:,2])*(ymax-ymin)
groups={b.name:body.vertex_groups.new(name=b.name) for b in rig.data.bones}
def fade(v):
    t=np.clip(v,0,1);return t*t*(3-2*t)
for i,(x,depth,h) in enumerate(q):
    if h<.52:
        choices=[]
        for name,(hip,knee,toe) in legs.items():
            levels=[toe[1],knee[1],hip[1]]
            cx=np.interp(h,levels,[toe[0],knee[0],hip[0]])
            cz=np.interp(h,levels,[toe[2],knee[2],hip[2]])
            choices.append((np.hypot(x-cx,(depth-cz)*span[1]/span[0]),name,knee[1]))
        dist,name,knee=min(choices)
        limb=fade((.52-h)/.075)*fade((.16-dist)/.07)
        lower=fade((knee+.028-h)/.056)
        weights={'seed':1-limb,name+'.thigh':limb*(1-lower),name+'.stilt':limb*lower}
    else:
        # The rack stays on the seed while the mask rises above it.
        mask=max(fade((109-v[i])/10),fade((u[i]-106)/11)*fade((131-v[i])/13)*fade((154-u[i])/12))
        weights={'mask':mask,'seed':1-mask}
    for key,value in weights.items():
        if value>0:groups[key].add([i],float(value),'REPLACE')
def bind(obj):
    mat=obj.matrix_world.copy();obj.parent=rig;obj.matrix_world=mat
    obj.modifiers.new('Reed articulation','ARMATURE').object=rig
bind(body)
def make_material(label,color,metal,rough):
    m=bpy.data.materials.new(label);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF')
    for key,value in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough)]:bs.inputs[key].default_value=value
    return m
mats=[make_material('Waxed reed cord',(.12,.085,.041),.12,.8),
      make_material('Dark beaten brass',(.107,.076,.035),.62,.57),
      make_material('Worn edge of charm',(.22,.145,.061),.65,.54)]
verts=[];faces=[];slots=[];owner=[]
def rings(profile,steps,joint,material):
    start=len(verts)
    for center,unitx,unity in profile:
        for j in range(steps):
            a=j*2*pi/steps;verts.append(center+unitx*cos(a)+unity*sin(a));owner.append(joint)
    for k in range(len(profile)-1):
        for j in range(steps):
            faces.append(tuple(start+n*steps+t for n,t in [(k,j),(k,(j+1)%steps),(k+1,(j+1)%steps),(k+1,j)]));slots.append(material)
def rod(a,b,r,joint,material):
    axis=(b-a).normalized();s=axis.cross(Vector((0,0,1)) if abs(axis.z)<.92 else Vector((1,0,0))).normalized()
    t=axis.cross(s).normalized()
    rings([(a,s*r,t*r),(b,s*r,t*r)],10,joint,material)
for number,(name,x,y,cy,depth,angle) in enumerate(charms):
    label='charm.'+name;anchor=art(x,y,depth);c=art(x,cy,depth)
    dx=Vector((cos(angle),sin(angle),0));dz=Vector((0,0,1));normal=dx.cross(dz)
    rx=float(sx*(6.25 if number in (1,4) else 5.6));rz=float(sz*(14.9 if number in (1,4) else 13.6))
    rod(anchor,c+dz*rz*.91,float(sx*.52),label,0)
    for t in [.19,.47,.74]:
        bead=anchor.lerp(c+dz*rz,t);rod(bead,bead+dz*float(sz*1.5),float(sx*.9),label,2)
    rings([(c+normal*(rx*offset),dx*rx*size,dz*rz*size) for offset,size in [(-.19,.01),(-.15,.69),(-.07,.96),(0,1),(.07,.96),(.15,.69),(.19,.01)]],32,label,1)
    rings([(c+normal*(rx*offset),dx*rx*size,dz*rz*size) for offset,size in [(.089,.92),(.105,.915),(.11,.89)]],32,label,2)
    # A narrow reed-vein mark distinguishes the face as the charm turns.
    face=c+normal*rx*.20;rod(face-dz*rz*.52,face+dz*rz*.56,float(sx*.29),label,2)
    for s in [-1,1]:rod(face,face+dx*s*rx*.48+dz*rz*.26,float(sx*.23),label,2)
mesh=bpy.data.meshes.new('Six hinged reed charms');mesh.from_pydata(verts,[],faces);mesh.update()
rack=bpy.data.objects.new('Six hinged reed charms',mesh);bpy.context.collection.objects.link(rack)
for m in mats:mesh.materials.append(m)
for poly,m in zip(mesh.polygons,slots):poly.material_index=m;poly.use_smooth=True
for name,*_ in charms:
    label='charm.'+name;rack.vertex_groups.new(name=label).add([i for i,s in enumerate(owner) if s==label],1,'REPLACE')
bind(rack)
dest=d/'charm-mite-authored.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=bpy.data.objects['Reed mask and stilts'];rack=bpy.data.objects['Six hinged reed charms']
def evaluated(o):
    bpy.context.view_layer.update();return positions(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
def attached(o,joint):
    g=o.vertex_groups[joint].index
    return [v.index for v in o.data.vertices if any(s.group==g and s.weight>.90 for s in v.groups)]
rest={o.name:evaluated(o) for o in [body,rack]}
report={}
for pivot,tip,o,axis in [(n+'.thigh',n+'.stilt',body,'x') for n in legs]+[('mask','mask',body,'x')]+[('charm.'+n,'charm.'+n,rack,'y') for n,*_ in charms]:
    b=rig.pose.bones[pivot];b.rotation_mode='XYZ';setattr(b.rotation_euler,axis,.67 if o==rack else .32)
    delta=np.linalg.norm(evaluated(o)-rest[o.name],axis=1)/span[2]
    ids=attached(o,tip);peak=float(delta[ids].max())
    still=np.linalg.norm(evaluated(body)-rest[body.name],axis=1)/span[2]
    stationary=float(np.median(still[attached(body,'seed')]))
    assert len(ids)>16 and peak>(.006 if o==rack else .02) and stationary<.001,(pivot,len(ids),peak,stationary)
    report[pivot]=dict(weightedVertices=len(ids),maximumTravelInBodyHeights=peak,medianSeedTravel=stationary)
    setattr(b.rotation_euler,axis,0)
assert len(report)==10 and not bpy.data.actions
(d/'reed-pose-review.json').write_text(json.dumps(report,indent=2))
print('Reimported Charm Mite and verified three stilts, mask and six charms')
