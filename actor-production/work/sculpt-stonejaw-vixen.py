"""Articulate the textured Vixen sculpture with a separate lower stone jaw."""
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent
slug='stonejaw_vixen';folder=w/'polished-renders'/slug
folder.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(w/'actor-drafts/bestiary'/slug/'textured.glb'))
mesh=max((ob for ob in bpy.context.scene.objects if ob.type=='MESH'),key=lambda ob:len(ob.data.vertices))
p=np.array([tuple(mesh.matrix_world@v.co) for v in mesh.data.vertices])
lo=p.min(0);span=np.ptp(p,axis=0)
def pos(q):
    x,y,d=q
    return lo+span*np.array([(x-33)/414,1-d,(389-y)/299])
rig=bpy.data.objects.new('Stonejaw Vixen skeleton',bpy.data.armatures.new('Feint and stride joints'))
bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
parts=[]
def bone(k,a,b,parent=None):
    a,b=pos(a),pos(b);part=rig.data.edit_bones.new(k);part.head=a;part.tail=b
    if parent:part.parent=rig.data.edit_bones[parent]
    parts.append((k,a,b))
bone('pelvis',(311,151,.31),(270,132,.35))
bone('spine',(270,132,.35),(194,150,.48),'pelvis')
bone('chest',(194,150,.48),(155,172,.56),'spine')
bone('neck',(155,172,.56),(113,180,.69),'chest')
bone('skull',(113,180,.69),(53,231,.86),'neck')
bone('jaw',(111,210,.75),(54,252,.87),'skull')
bone('brush.base',(317,166,.28),(350,211,.29),'pelvis')
bone('brush.tip',(350,211,.29),(435,248,.34),'brush.base')
limbs=[('fore.L','chest',(132,191,.7),(110,251,.74),(69,345,.79),(40,381,.82)),
       ('fore.R','chest',(172,192,.48),(204,250,.53),(181,321,.61),(159,350,.64)),
       ('hind.L','pelvis',(301,156,.41),(298,226,.40),(341,284,.33),(324,343,.36)),
       ('hind.R','pelvis',(266,152,.12),(254,220,.09),(290,261,.08),(251,322,.06))]
for key,parent,a,b,c,d in limbs:
    for suffix,start,end in [('upper',a,b),('shin',b,c),('foot',c,d)]:
        name=key+'.'+suffix;bone(name,start,end,parent);parent=name
bpy.ops.object.mode_set(mode='OBJECT')
# Crop the mineral jaw along the underside of the actual muzzle. Duplicate
# seam vertices as needed so the opening separates two real surfaces.
world=mesh.matrix_world.copy()
x=33+(p[:,0]-lo[0])/span[0]*414;y=389-(p[:,2]-lo[2])/span[2]*299
jaw=(x<113)&(y>249-.56*(x-52))&(y<277-.48*(x-50))
import bmesh
bm=bmesh.new();bm.from_mesh(mesh.data);bm.verts.ensure_lookup_table()
face_ids={f.index for f in bm.faces if sum(jaw[v.index] for v in f.verts)>=2}
assert len(face_ids)>10
edges=[e for e in bm.edges if len(e.link_faces)==2 and sum(f.index in face_ids for f in e.link_faces)==1]
seam_verts={v for e in edges for v in e.verts}
seam_locs={tuple(v.co) for v in seam_verts}
bmesh.ops.split_edges(bm,edges=edges)
jset={v for f in bm.faces if f.index in face_ids for v in f.verts}
inner=bpy.data.materials.new('Weathered dark stone inside the mouth')
inner.diffuse_color=(.052,.039,.036,1)
mesh.data.materials.append(inner)
seams=[e for e in bm.edges if e.is_boundary and all(tuple(v.co) in seam_locs for v in e.verts)]
assert len(seams)>8,len(seams)
for lower in (True,False):
    border=[e for e in seams if all(v in jset for v in e.verts)==lower]
    assert border
    vertices=list({v for e in border for v in e.verts})
    center=sum((v.co for v in vertices),Vector())/len(vertices)
    center+=world.inverted().to_3x3()@Vector((0,.003,.004 if not lower else -.004))
    inside=bm.verts.new(center)
    if lower:jset.add(inside)
    for e in border:
        f=bm.faces.new((e.verts[1],e.verts[0],inside));f.material_index=len(mesh.data.materials)-1
bm.verts.index_update();jaw_ix={v.index for v in jset};bm.to_mesh(mesh.data);bm.free()
p=np.array([tuple(world@v.co) for v in mesh.data.vertices])
groups=[mesh.vertex_groups.new(name=k) for k,a,b in parts]
dist=[]
for k,a,b in parts:
    axis=b-a;t=np.clip((p-a)@axis/(axis@axis),.12,.88);d=np.linalg.norm(p-a-t[:,None]*axis,axis=1)
    if k=='jaw':d[:]=np.inf
    dist.append(d)
dist=np.stack(dist,axis=1);ids=np.argsort(dist,axis=1)[:,:4]
values=(np.take_along_axis(dist,ids,axis=1)**2+(.018*span.max())**2)**-3.3
values/=values.sum(axis=1,keepdims=True)
for i,(indices,weights) in enumerate(zip(ids,values)):
    if i in jaw_ix:groups[5].add([i],1,'REPLACE');continue
    for j,f in zip(indices,weights):groups[j].add([i],float(f),'REPLACE')
mesh.parent=rig;mesh.matrix_world=world;mesh.modifiers.new('Stonejaw articulated hide','ARMATURE').object=rig
# Small flint teeth project into the recessed opening.
def material(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    sh=m.node_tree.nodes.get('Principled BSDF');sh.inputs['Base Color'].default_value=(*color,1);sh.inputs['Roughness'].default_value=.66;return m
flint=material('Worn flint teeth',(.33,.28,.20))
def bind(o,name,mat,key):
    o.name=name;o.data.materials.append(mat);matworld=o.matrix_world.copy();o.parent=rig;o.matrix_world=matworld
    g=o.vertex_groups.new(name=key);g.add(list(range(len(o.data.vertices))),1,'REPLACE');o.modifiers.new('Jaw attachment','ARMATURE').object=rig
for side in [-1,1]:
    for j in range(6):
        t=j/5;x=59+39*t;y=246-20*t;d=.86-.10*t+side*(.025+.03*t)
        h=(.018+.009*(j%3==0))*span.max()
        bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=.001,radius2=.0055*span.max(),depth=h,location=pos((x,y,d)))
        bind(bpy.context.object,'Flint tooth',flint,'skull')
# Trace the swept guard hairs on the crown, shoulders and brush. Seat each
# clump on the reconstructed surface so the roots follow the posed skin.
rng=np.random.default_rng(708)
pelt=material('Blue-black mineral guard hairs',(.051,.047,.043))
lichen=material('Lichen clustered in the coat',(.146,.136,.079))
def surface(x,y):
    target=pos((x,y,.5));dist=(p[:,0]-target[0])**2+(p[:,2]-target[2])**2
    subset=np.argpartition(dist,16)[:16];return p[subset[np.argmin(p[subset,1])]].copy()
def tuft_field(name,key,points,mat):
    verts=[];faces=[]
    for x,y,dx,dy,width in points:
        root=surface(x,y)
        tip=root+pos((x+dx,y+dy,.5))-pos((x,y,.5))
        tip[1]-=rng.uniform(.002,.013)
        axis=tip-root;side=np.array([-axis[2],0,axis[0]])
        side*=width*span.max()/np.linalg.norm(side)
        base=len(verts)
        verts.extend([root-side,root+side,root+.35*axis+[0,-.003,0],tip])
        faces.extend([(base,base+2,base+3),(base+2,base+1,base+3)])
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
    ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);bind(ob,name,mat,key)
for key,x0,y0,x1,y1,dx,dy,count in [
    ('skull',57,184,96,144,17,-23,56),('neck',113,154,146,136,22,-21,34),
    ('chest',158,128,181,110,24,-13,37),('spine',196,108,245,106,24,-12,41),
    ('brush.base',338,210,353,230,17,16,40),('brush.tip',362,238,430,252,18,2,95)]:
    points=[]
    for j in range(count):
        f=rng.random();points.append((x0+f*(x1-x0),y0+f*(y1-y0)+rng.uniform(-4,5),dx*rng.uniform(.5,1.3),dy*rng.uniform(.7,1.25),rng.uniform(.0009,.0024)))
    tuft_field('Layered guard hairs',key,points,pelt)
for key,x,y in [('fore.R.upper',188,205),('hind.L.upper',302,176)]:
    tuft_field('Lichen lodged in a shoulder plate',key,[(x+rng.normal(0,3),y+rng.normal(0,3),rng.uniform(-4,4),rng.uniform(-5,4),.0015) for j in range(25)],lichen)
for mat in mesh.data.materials:
    if mat==inner or not mat.use_nodes:continue
    sh=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if sh and sh.inputs['Base Color'].links:
        src=sh.inputs['Base Color'].links[0].from_socket
        shade=mat.node_tree.nodes.new('ShaderNodeMixRGB');shade.blend_type='MULTIPLY';shade.inputs[0].default_value=1;shade.inputs[2].default_value=(.63,.65,.66,1)
        mat.node_tree.links.new(src,shade.inputs[1]);mat.node_tree.links.new(shade.outputs[0],sh.inputs['Base Color'])
bpy.ops.export_scene.gltf(filepath=str(folder/'stonejaw-vixen-authored.glb'),export_animations=False)
print(len(face_ids),'articulated lower-jaw faces;',len(parts),'controls')
