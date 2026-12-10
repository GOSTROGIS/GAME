"""Fit Bell Warden joints using landmarks measured on its front reference."""
from pathlib import Path
import bpy
import bmesh
import numpy as np
from math import sin, cos, tau
from mathutils import Vector

base = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(base / "bell-warden-refined.glb"))
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
def coordinates(obj):
    return np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])
cloud = np.concatenate([coordinates(o) for o in meshes])
lo, hi = cloud.min(0), cloud.max(0)
width, _, height = hi - lo
def joint(x, y):
    # Landmark coordinates use the cropped 174 x 320 reference.
    a, z = lo[0] + width*x/174, hi[2] - height*y/320
    d = (cloud[:,0]-a)**2 + (cloud[:,2]-z)**2
    return np.array([a, np.median(cloud[np.argpartition(d,90)[:90],1]), z])

armature = bpy.data.armatures.new("Bell Warden")
rig = bpy.data.objects.new("Bell Warden skeleton",armature)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
segments = {}
def bone(name, start, end, parent=None):
    a,b = joint(*start), joint(*end)
    part = armature.edit_bones.new(name)
    part.head, part.tail = a,b
    if parent:
        part.parent = armature.edit_bones[parent]
    segments[name]=(a,b)

bone("pelvis",(78,165),(78,137))
bone("spine",(78,137),(76,94),"pelvis")
bone("chest",(76,94),(76,47),"spine")
bone("neck",(76,47),(78,33),"chest")
bone("head",(78,33),(80,4),"neck")
for side, shoulder, elbow, wrist, hand, hip, knee, ankle, toe in [
    ("R",(47,57),(33,110),(22,151),(20,174),(63,157),(58,227),(52,283),(37,299)),
    ("L",(105,57),(120,106),(126,139),(129,158),(87,157),(101,223),(116,291),(122,308))]:
    for label,a,b,parent in [
        ("clavicle",(76,47),shoulder,"chest"),("upper_arm",shoulder,elbow,"clavicle."+side),
        ("forearm",elbow,wrist,"upper_arm."+side),("hand",wrist,hand,"forearm."+side),
        ("thigh",hip,knee,"pelvis"),("shin",knee,ankle,"thigh."+side),("foot",ankle,toe,"shin."+side)]:
        bone(label+"."+side,a,b,parent)
bpy.ops.object.mode_set(mode="OBJECT")
for obj in meshes:
    xyz=coordinates(obj)
    def prop_region(p):
        x=(p[0]-lo[0])/width*174
        y=(hi[2]-p[2])/height*320
        # Trace the reconstructed shaft along the visible gap beside the leg.
        if y>153 and x>np.interp(y,[153,200,240,270,292,320],[122,134,143,150,145,142]):
            return "hand.L"
        if y>171 and x<np.interp(y,[171,200,229,251],[27,24,24,20]):
            return "hand.R"
        return None
    regions=[prop_region(p) for p in xyz]
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bridging=[face for face in bm.faces if min((hi[2]-xyz[v.index,2])/height*320 for v in face.verts)>178
              and len({regions[v.index] for v in face.verts})>1]
    bridging.extend(face for face in bm.faces if all(regions[v.index]=="hand.L" for v in face.verts)
                    and min((hi[2]-xyz[v.index,2])/height*320 for v in face.verts)>161)
    bmesh.ops.delete(bm,geom=bridging,context='FACES_ONLY')
    bm.to_mesh(obj.data)
    bm.free()
    groups=[obj.vertex_groups.new(name=name) for name in segments]
    distances=[]
    for a,b in segments.values():
        delta=b-a
        t=np.clip(((xyz-a) @ delta)/(delta @ delta),0,1)
        distances.append(np.linalg.norm(xyz-a-t[:,None]*delta,axis=1))
    distances=np.array(distances).T
    for i,p in enumerate(xyz):
        x=(p[0]-lo[0])/width*174
        y=(hi[2]-p[2])/height*320
        # Keep the bell and mace rigidly attached to their respective hands.
        grip = regions[i]
        if grip:
            obj.vertex_groups[grip].add([i],1,"REPLACE")
            continue
        indices=np.argsort(distances[i])[:4]
        weights=(distances[i,indices]**2+(height*.014)**2)**-2.8
        for idx,weight in zip(indices,weights/weights.sum()):
            groups[idx].add([i],float(weight),"REPLACE")
    matrix=obj.matrix_world.copy()
    obj.parent=rig
    obj.matrix_world=matrix
    modifier=obj.modifiers.new("Skeleton","ARMATURE")
    modifier.object=rig

# Build the tapered haft, ferrules and studded iron head around the hand grip.
start=Vector(joint(130,153))
end=Vector(joint(162,297))
axis=(end-start).normalized()
radial=axis.cross(Vector((0,1,0))).normalized()
cross=axis.cross(radial)
iron=bpy.data.materials.new("Blackened iron")
iron.diffuse_color=(.085,.074,.063,1)
iron.use_nodes=True
shader=iron.node_tree.nodes.get("Principled BSDF")
shader.inputs["Base Color"].default_value=iron.diffuse_color
shader.inputs["Metallic"].default_value=.78
shader.inputs["Roughness"].default_value=.43
def attach(part):
    matrix=part.matrix_world.copy()
    part.parent=rig
    part.parent_type="BONE"
    part.parent_bone="hand.L"
    part.matrix_world=matrix
    part.data.materials.append(iron)
def cone(name,a,b,r1,r2,sides):
    direction=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=sides,radius1=r1*height,radius2=r2*height,
                                    depth=direction.length,location=(a+b)*.5)
    part=bpy.context.object
    part.name=name
    part.rotation_euler=direction.to_track_quat("Z","Y").to_euler()
    bpy.context.view_layer.update()
    attach(part)
cone("Mace shaft",start,end,.007,.009,12)
for t in [.09,.16,.69,.78,.86]:
    p=start.lerp(end,t)
    cone("Iron collar",p,p+axis*height*.012,.012,.012,12)
cone("Mace crown",end-axis*height*.052,end,.017,.038,10)
cone("Mace cap",end,end+axis*height*.034,.038,.012,10)
for i in range(8):
    outward=radial*cos(tau*i/8)+cross*sin(tau*i/8)
    p=end+outward*height*.027-axis*height*.013
    cone("Mace stud",p,p+outward*height*.023+axis*height*.008,.010,0,5)
dest=base/"bell-warden-rig-draft.glb"
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=="ARMATURE")
mesh=next(o for o in bpy.context.scene.objects if o.type=="MESH" and o.vertex_groups.get("pelvis"))
def evaluated():
    bpy.context.view_layer.update()
    return coordinates(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=evaluated()
for name, distal in [("upper_arm.L","hand.L"),("thigh.R","foot.R")]:
    group=mesh.vertex_groups[distal].index
    ids=[v.index for v in mesh.data.vertices if any(g.group==group and g.weight>.5 for g in v.groups)]
    part=rig.pose.bones[name]
    part.rotation_mode="XYZ"
    part.rotation_euler.x=.45
    displacement=np.linalg.norm(evaluated()[ids]-rest[ids],axis=1)
    assert len(ids)>10 and np.median(displacement)>height*.035
    print(name,len(ids),"distal vertices, median travel in body heights",round(np.median(displacement)/height,3))
    part.rotation_euler.x=0
