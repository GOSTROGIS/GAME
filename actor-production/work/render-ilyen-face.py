"""Render four square comparison angles from an existing actor GLB with a photographic backdrop."""
from pathlib import Path
import json, hashlib, sys
import bpy
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
model, folder=map(Path,args[:2])
views={'front':(0,-1,0),'side':(1,0,0),'rear':(0,1,0),'combat':(.6,-1,.62)}
selected=args[2:] or list(views)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(model.resolve()))
scene=bpy.context.scene
meshes=[o for o in scene.objects if o.type=='MESH' and o.visible_get() and not o.hide_render]
bpy.context.view_layer.update()
depsgraph=bpy.context.evaluated_depsgraph_get()
posed=[o.evaluated_get(depsgraph) for o in meshes]
points=[]
for o in posed:
    ids={g.index for g in o.vertex_groups if g.name=='head'}
    points.extend(o.matrix_world @ v.co for v in o.data.vertices if any(g.group in ids and g.weight>.75 for g in v.groups))
if not points:raise RuntimeError('no weighted head sample')
def extents(axis):
    projected=[p.dot(axis) for p in points]
    return min(projected),max(projected)
ranges=[extents(Vector(a)) for a in ((1,0,0),(0,1,0),(0,0,1))]
central=Vector([(low+high)*.5 for low,high in ranges])
span=max(high-low for low,high in ranges)
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.cycles.transparent_max_bounces=12
scene.render.resolution_x=scene.render.resolution_y=480
scene.render.resolution_percentage=100
scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.55
scene.world=bpy.data.worlds.new('Studio ambient')
scene.world.use_nodes=True
ambient=scene.world.node_tree.nodes.get('Background')
ambient.inputs['Color'].default_value=(.30,.37,.44,1)
ambient.inputs['Strength'].default_value=.17
bpy.ops.object.camera_add()
cam=bpy.context.object
cam.data.type='ORTHO'
scene.camera=cam
bpy.ops.mesh.primitive_plane_add(size=1)
back=bpy.context.object
back.name='Studio sweep'
mat=bpy.data.materials.new('Charcoal paper')
mat.use_nodes=True
nodes=mat.node_tree.nodes
links=mat.node_tree.links
coords=nodes.new('ShaderNodeTexCoord')
distance=nodes.new('ShaderNodeVectorMath')
distance.operation='DISTANCE'
links.new(coords.outputs['UV'],distance.inputs[0])
distance.inputs[1].default_value=(.46,.55,0)
ramp=nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(.023,.027,.030,1)
ramp.color_ramp.elements[1].position=.25
ramp.color_ramp.elements[1].color=(.004,.005,.006,1)
links.new(distance.outputs['Value'],ramp.inputs['Fac'])
emission=nodes.new('ShaderNodeEmission')
links.new(ramp.outputs['Color'],emission.inputs['Color'])
links.new(emission.outputs[0],nodes.get('Material Output').inputs['Surface'])
back.data.materials.append(mat)
def area(name,color,relative_power,width,height):
    data=bpy.data.lights.new(name,type='AREA')
    data.color=color
    data.energy=span*span*relative_power
    data.shape='RECTANGLE'
    data.size=span*width
    data.size_y=span*height
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    return obj
# Large warm main source, broad cool fill and two grazing strips for silhouette separation.
fixtures=[
 (area('Softbox', (1,.83,.66),98,.87,.78),(-.85,.92,1.0)),
 (area('Fill bounce',(.58,.73,1),18,1.35,1.5),(.80,.05,1.1)),
 (area('Cold edge',(.58,.82,1),67,.28,.9),(.75,.62,-.23)),
 (area('Amber edge',(1,.65,.37),35,.30,.8),(-.85,-.22,-.12))]
folder.mkdir(parents=True,exist_ok=True)
for view in selected:
    facing=Vector(views[view]).normalized()
    rotation=(-facing).to_track_quat('-Z','Y')
    right=rotation@Vector((1,0,0))
    up=rotation@Vector((0,1,0))
    x=extents(right); z=extents(up); depth=extents(facing)
    center=right*(sum(x)/2)+up*(sum(z)/2)+facing*(sum(depth)/2)
    crop=max(x[1]-x[0],z[1]-z[0])*1.16
    cam.data.ortho_scale=crop
    cam.location=center+facing*span*3
    cam.rotation_euler=rotation.to_euler()
    # The backdrop stays just behind the entire silhouette, including the tail and side projections.
    back.location=center-facing*((depth[1]-depth[0])*.5+.16*span)
    back.rotation_euler=rotation.to_euler()
    back.scale=(crop*3,crop*3,1)
    for fixture,(sx,sy,sz) in fixtures:
        fixture.location=center+span*(right*sx+up*sy+facing*sz)
        fixture.rotation_euler=(center-fixture.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str((folder/(view+'.png')).resolve())
    bpy.ops.render.render(write_still=True)
(folder/'polish-source.json').write_text(json.dumps({'model':model.name,'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'blender':bpy.app.version_string,'size':480,'renderer':'render-actor-studio.py','views':selected},indent=2))

