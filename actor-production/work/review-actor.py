import bpy
import sys
from mathutils import Vector
from pathlib import Path

model, folder, *options = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(model).resolve()))
scene = bpy.context.scene
bpy.context.view_layer.update()
points = [ob.matrix_world @ Vector(p) for source in scene.objects if source.type == 'MESH' and source.visible_get() and not source.hide_render for ob in [source.evaluated_get(bpy.context.evaluated_depsgraph_get())] for p in ob.bound_box]
low = Vector([min(p[i] for p in points) for i in range(3)])
high = Vector([max(p[i] for p in points) for i in range(3)])
center = (low + high) / 2
span = max(high - low)
if any(v in options for v in ['--step','--tripod-step','--mooring-step','--bell-step','--reed-step','--knot-step','--carapace-step']):
    armature = next(ob for ob in scene.objects if ob.type == 'ARMATURE')
    rotations=[('upper_arm.L',.4),('upper_arm.R',-.4),('thigh.L',-.4),('thigh.R',.4)]
    if '--carapace-step' in options:
        rotations=[]
        for i,hip in enumerate(b for b in armature.pose.bones if b.name.endswith('.hip')):
            sign=1 if i%2==0 else -1
            rotations.extend([(hip.name,.27*sign),(hip.name[:-3]+'knee',-.19*sign)])
    if '--tripod-step' in options:
        rotations=[('port.strut',.36),('port.spike',-.22),('aft.strut',-.28),
                   ('starboard.strut',.12),('ballast.port',-.30),('ballast.starboard',.25)]
    if '--mooring-step' in options:
        rotations=[('outer.port.knuckle',.35),('outer.port.shaft',-.20),
                   ('inner.port.knuckle',-.16),('inner.starboard.knuckle',.31),
                   ('outer.starboard.knuckle',-.15),('hawser.4',.31),('hawser.7',-.24)]
    if '--bell-step' in options:
        rotations=[('arm.port.upper',.26),('arm.starboard.upper',-.22),
                   ('leg.port.upper',-.24),('leg.starboard.upper',.28),('toll.bell',.38)]
    if '--reed-step' in options:
        rotations=[]
    if '--knot-step' in options:
        rotations=[('port.thigh',.23),('port.return',-.31),('port.shin',.19),
                   ('starboard.thigh',-.22),('starboard.return',.23),
                   ('balance.port',.23),('balance.starboard',-.19)]
    for name,angle in rotations:
        bone = armature.pose.bones[name]
        bone.rotation_mode = 'XYZ'
        bone.rotation_euler.x = angle
    if '--reed-step' in options:
        for label,angle in [('port.thigh',.25),('rear.thigh',-.25),('starboard.thigh',.13),('mask',-.12)]:
            bone=armature.pose.bones[label];bone.rotation_mode='XYZ';bone.rotation_euler.x=angle
        for side,sign in [('port',-1),('starboard',1)]:
            for which in ['inner','mid','outer']:
                bone=armature.pose.bones['charm.'+side+'.'+which]
                bone.rotation_mode='XYZ';bone.rotation_euler.y=sign*.90
    bpy.context.view_layer.update()
scene.render.engine = 'CYCLES'
scene.cycles.samples = 4
scene.world = bpy.data.worlds.new('Studio')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.45,.45,1)
for direction,power in [((-1,-2,3),65),((2,1,2),40)]:
    bpy.ops.object.light_add(type='AREA',location=center+Vector(direction)*span)
    light=bpy.context.object
    light.data.energy=power*span**2
    light.data.size=span*2
    light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
scene.display.shading.color_type = 'VERTEX'
scene.display.shading.light = 'STUDIO'
scene.display.shading.background_type = 'WORLD'
scene.render.resolution_x = scene.render.resolution_y = 480
scene.render.resolution_percentage = 100
bpy.ops.object.camera_add()
camera = bpy.context.object
scene.camera = camera
camera.data.type = 'ORTHO'
camera.data.ortho_scale = span * 1.14
Path(folder).mkdir(exist_ok=True, parents=True)
for view, direction in [('front',(0,-1,0)), ('side',(1,0,0)), ('rear',(0,1,0)), ('combat',(0.6,-1,0.62))]:
    camera.location = center + Vector(direction).normalized() * span * 3
    camera.rotation_euler = (center-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath = str((Path(folder) / (view + '.png')).resolve())
    bpy.ops.render.render(write_still=True)


