"""Render the character and optional two-shadow effect together at combat angle."""
from pathlib import Path
import bpy
from mathutils import Vector

work=Path(__file__).resolve().parent
folder=work/'actor-drafts/cast/solenne_marrow_child_of_both_skies'
bpy.ops.wm.read_factory_settings(use_empty=True)
for path in ['landmark-rig.glb','two-shadows-rest-effect.glb']:
    bpy.ops.import_scene.gltf(filepath=str(folder/path))
body=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
points=[body.matrix_world@Vector(p) for p in body.bound_box]
low=Vector([min(p[i] for p in points) for i in range(3)])
high=Vector([max(p[i] for p in points) for i in range(3)])
center=(low+high)/2
h=high.z-low.z
bpy.ops.mesh.primitive_plane_add(size=h*200,location=(center.x,center.y,low.z-h*.002))
floor=bpy.context.object
mat=bpy.data.materials.new('Stone display floor')
mat.diffuse_color=(.21,.21,.22,1)
floor.data.materials.append(mat)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.cycles.use_denoising=True
scene.world=bpy.data.worlds.new('Ambient fill')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.62,.62,.62,1)
bpy.ops.object.light_add(type='AREA',location=center+Vector((-1,-2,3))*h)
light=bpy.context.object
light.data.energy=65*h*h
light.data.size=2*h
light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
center.z-=h*.05
bpy.ops.object.camera_add(location=center+Vector((.16,-1,.51)).normalized()*h*3)
scene.camera=bpy.context.object
scene.camera.rotation_euler=(center-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=h*2.15
scene.render.resolution_x=960
scene.render.resolution_y=620
scene.render.resolution_percentage=100
scene.render.filepath=str(work.parent/'outputs/solenne-marrow-shadow-study.png')
bpy.ops.render.render(write_still=True)
