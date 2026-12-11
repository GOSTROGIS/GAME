"""Fit the Scion's narrow thrusting sword and paired swept guard to the traced sword hand."""
from pathlib import Path
import bpy,math,numpy as np,json
from mathutils import Vector
w=Path(__file__).resolve().parent;d=w/'actor-drafts/origins/oathless_scion'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(d/'landmark-traced-distal-torso-inset-spread-0.1-rig.glb'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
m=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis'))
p=np.array([tuple(m.matrix_world@v.co) for v in m.data.vertices]);h=float(np.ptp(p[:,2]))
b=rig.data.bones['hand.R']
hand=rig.matrix_world@b.tail_local
# Keep glove vertices at the grip fixed to the same pivot as the weapon.
palm=m.vertex_groups['hand.R']
for v,world in zip(m.data.vertices,p):
    distance=np.linalg.norm(world-np.array(hand))/h
    if distance>=.042:continue
    blend=float(np.clip((.042-distance)/.025,0,1));blend=blend*blend*(3-2*blend)
    original={g.group:g.weight for g in v.groups}
    adjusted={i:val*(1-blend) for i,val in original.items()}
    adjusted[palm.index]=adjusted.get(palm.index,0)+blend
    kept=sorted(adjusted,key=adjusted.get,reverse=True)[:4];total=sum(adjusted[i] for i in kept)
    for i in original:m.vertex_groups[i].remove([v.index])
    for i in kept:
        if adjusted[i]>0:m.vertex_groups[i].add([v.index],adjusted[i]/total,'REPLACE')
axis=Vector((-.26,-.045,-1)).normalized();right=Vector((1,0,-.26)).normalized();depth=axis.cross(right).normalized()
def xyz(u,v,z):return hand+h*(right*u+depth*v+axis*z)
def mat(name,color,rough,metal):
    a=bpy.data.materials.new(name);a.use_nodes=True
    bs=a.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;return a
materials=[mat('Tempered blade',(.34,.37,.39),.26,.82),mat('Ground edge',(.61,.63,.62),.20,.87),mat('Patinated bronze',(.23,.14,.071),.34,.72),mat('Bound leather',(.047,.028,.021),.66,.05)]
verts=[];faces=[];slots=[]
def rings(rings,slot,facets=12,diamond=False):
    start=len(verts)
    for j,(u,v,z,rx,ry) in enumerate(rings):
        for i in range(facets):
            t=i*math.tau/facets
            verts.append(tuple(xyz(u+rx*math.cos(t),v+ry*math.sin(t),z)))
            if j:
                a=start+(j-1)*facets+i;b=start+(j-1)*facets+(i+1)%facets
                faces.append((a,b,b+facets,a+facets));slots.append(i%2 if diamond else slot)
rings([(0,0,z,r,r*.8) for z,r in [(-.049,.002),(-.046,.0065),(-.039,.0075),(-.033,.004),(0,.0048),(.029,.0045),(.035,.007)]],3)
for z in [-.038,-.032,-.022,-.013,-.003,.007,.018,.029,.035]:
    rings([(0,0,z-.0014,.0056,.0048),(0,0,z,.0061,.005),(0,0,z+.0014,.0056,.0048)],2)
rings([(0,0,z,r,t) for z,r,t in [(.035,.009,.0032),(.055,.0085,.0031),(.095,.0054,.0026),(.34,.003,.0019),(.455,.0017,.0011),(.485,.0001,.00012)]],0,4,True)
def rail(coords):
    start=len(verts);pts=[xyz(*a) for a in coords]
    for j,pt in enumerate(pts):
        tangent=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
        normal=tangent.cross(depth).normalized();side=tangent.cross(normal).normalized()
        for k in range(8):
            angle=k*math.tau/8;verts.append(tuple(pt+h*.0017*(normal*math.cos(angle)+side*math.sin(angle))))
            if j:
                a=start+8*(j-1)+k;b=start+8*(j-1)+(k+1)%8
                faces.append((a,b,b+8,a+8));slots.append(2)
for sign in [-1,1]:
    rail([(sign*.029*math.sin(t),sign*.013*(1-math.cos(t))*.5,.037-.017*(1-math.cos(t))*.5+.005*math.sin(t)) for t in np.linspace(0,math.tau,48)])
rail([(-.036,-.002,.030),(-.026,0,.034),(0,0,.035),(.027,0,.034),(.036,.002,.029)])
data=bpy.data.meshes.new('Swept hilt and diamond-section blade');data.from_pydata(verts,[],faces);data.update()
sword=bpy.data.objects.new('Oathless Scion rapier',data);bpy.context.collection.objects.link(sword)
for mt in materials:data.materials.append(mt)
for poly,index in zip(data.polygons,slots):poly.material_index=index;poly.use_smooth=index>=2
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
weapon=rig.data.edit_bones.new('rapier');inv=rig.matrix_world.inverted();weapon.head=inv@xyz(0,0,0);weapon.tail=inv@xyz(0,0,.485);weapon.parent=rig.data.edit_bones['hand.R']
bpy.ops.object.mode_set(mode='OBJECT');sword.parent=rig;sword.matrix_parent_inverse=rig.matrix_world.inverted()
vg=sword.vertex_groups.new(name='rapier');vg.add(list(range(len(verts))),1,'REPLACE')
sword.modifiers.new('Sword grip','ARMATURE').object=rig
dest=d/'oathless-scion-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
sword=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('rapier') and 'rapier' in o.name.lower())
def positions():
    bpy.context.view_layer.update();ob=sword.evaluated_get(bpy.context.evaluated_depsgraph_get());return np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices])
rest=positions();report={}
for joint,angle in [('hand.R',.4),('hand.L',.4),('thigh.L',.4)]:
    b=rig.pose.bones[joint];b.rotation_mode='XYZ';b.rotation_euler.x=angle
    posed=positions();moved=float(np.max(np.linalg.norm(posed-rest,axis=1))/h)
    if joint=='hand.R':assert moved>.08,moved
    else:assert moved<.00001,moved
    assert np.max(abs(np.linalg.norm(rest-rest[0],axis=1)-np.linalg.norm(posed-posed[0],axis=1)))<h*.00001
    report[joint]=moved;b.rotation_euler.x=0
(d/'sword-pose-review.json').write_text(json.dumps(report,indent=2));print(report)

