"""Build Nima Sorn's brass field canopy and hanging shadow screen from the concept."""
from pathlib import Path
import json,math
import bpy
from mathutils import Vector
work=Path(__file__).resolve().parent
folder=work/'actor-drafts/cast/nima_sorn_keeper_of_one_shadow'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(folder/'landmark-body-rig.glb'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=next(o for o in bpy.context.scene.objects if o.type=='MESH')
pts=[body.matrix_world@v.co for v in body.data.vertices]
lo,hi=[Vector([f(p[i] for p in pts) for i in range(3)]) for f in [min,max]]
box=json.loads((folder/'body-reference-bounds.json').read_text())
left,top,right,bottom=box['body'];w,h=box['size'];height=hi.z-lo.z
def pt(x,y,depth):
    return Vector((lo.x+(x*w/240-left)/(right-left)*(hi.x-lo.x),
                   (lo.y+hi.y)/2+height*depth,
                   hi.z-(y*h/360-top)/(bottom-top)*height))
def mat(name,color,metal=0,rough=.7):
    m=bpy.data.materials.new(name);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    return m
brass=mat('Antique brass',(.24,.145,.058),.70,.53)
linen=mat('Black weathercloth',(.027,.025,.024))
cord=mat('Leather lashings',(.095,.055,.031))
screen=mat('Painted shadow on linen',(.07,.06,.05))
tex=screen.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(str(folder/'shadow-screen.png'));tex.image.pack()
screen.node_tree.links.new(tex.outputs['Color'],screen.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
def attach(obj,joint,material):
    world=obj.matrix_world.copy();obj.parent=rig;obj.matrix_world=world
    obj.data.materials.append(material)
    obj.vertex_groups.new(name=joint).add([v.index for v in obj.data.vertices],1,'REPLACE')
    obj.modifiers.new('Mount','ARMATURE').object=rig
def rod(name,a,b,r,material=brass,joint='chest'):
    axis=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r*height,depth=axis.length,location=(a+b)/2)
    ob=bpy.context.object;ob.name=name;ob.rotation_euler=axis.to_track_quat('Z','Y').to_euler()
    bpy.context.view_layer.update();attach(ob,joint,material)
def surface(name,verts,faces,material,joint,uv=None):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    if uv:
        layer=mesh.uv_layers.new()
        for face in mesh.polygons:
            for k in face.loop_indices:layer.data[k].uv=uv[mesh.loops[k].vertex_index]
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);attach(ob,joint,material)
# Reference-plane coordinates plus depth measured in body heights.
corners=[pt(42,43,-.07),pt(96,9,.22),pt(222,32,.21),pt(165,66,-.08)]
hub=pt(108,10,.015)
for i,a in enumerate(corners):
    b=corners[(i+1)%4]
    mid=(a+b)*.5;mid.z-=.009*height
    verts=[hub];faces=[]
    for row in range(1,15):
        t=row/14
        for col in range(row+1):
            s=col/row
            v=hub.lerp(a.lerp(b,s),t)
            v.z-=height*(.019*math.sin(math.pi*s)*t+
                         .009*math.sin(math.pi*s)*math.sin(math.pi*t)+
                         .0028*math.sin(7*math.pi*s)*math.sin(math.pi*t))
            verts.append(v)
            k=len(verts)-1
            if col:faces.append((k-row-1,k,k-1))
            if 0<col<row:faces.append((k-row-1,k-row,k))
    surface('Waxed canvas gore '+str(i),verts,faces,linen,'chest')
    rod('Eave binding',a,mid,.0035,cord);rod('Eave binding',mid,b,.0035,cord)
    rod('Canopy rib',hub,a,.003)
base=pt(58,141,.08);fork=pt(60,88,.085)
rod('Backpack upright',base,fork,.009)
rod('Folding canopy spar',fork,corners[0],.006)
rod('Rear canopy spar',fork,corners[1],.006)
rod('Cross stay',fork,hub,.003,cord)
railA,railB=pt(119,89,.14),pt(181,88,.14)
rod('Upper hanging rail',railA,railB,.005)
rod('Left hanger',pt(124,42,.14),railA,.003)
rod('Right hanger',pt(177,59,.14),railB,.003)
rod('Pack crossarm',fork,railB,.0045)
# Let the screen swing independently of the frame in future clips.
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bone=rig.data.edit_bones.new('screen.hinge')
inv=rig.matrix_world.inverted();bone.head=inv@railA;bone.tail=inv@railB
bone.parent=rig.data.edit_bones['chest']
bpy.ops.object.mode_set(mode='OBJECT')
verts=[];uv=[];faces=[]
for j in range(13):
    t=j/12
    for i in range(11):
        s=i/10
        x=(125+12*t)*(1-s)+(179+5*t)*s
        verts.append(pt(x,92+103*t,.14+.011*math.sin(s*13+t)*(.25+.75*t)))
        uv.append((s,1-t))
        k=len(verts)-1
        if i and j:faces.append((k-12,k-1,k,k-11))
surface('Single shadow screen',verts,faces,screen,'screen.hinge',uv)
rod('Weighted lower rail',pt(133,198,.14),pt(188,198,.14),.0055,joint='screen.hinge')
for x in [129,140,152,165,176]:
    rod('Screen tie',pt(x,88,.14),pt(x,94,.14),.0025,cord,'screen.hinge')
for x in [139,154,170,182]:
    rod('Hem tie',pt(x,194,.14),pt(x,199,.14),.0025,cord,'screen.hinge')
dest=folder/'nima-sorn-keeper-of-one-shadow-authored.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
