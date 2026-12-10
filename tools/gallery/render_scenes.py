"""Render three reproducible concept-stage dioramas from hydrated project GLBs.

Usage: blender -b -t 4 --python tools/gallery/render_scenes.py -- --scene hearthmere
"""
import argparse
import math
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
SCENES = {
    "hearthmere": {
        "pieces": [
            ("banked-ember-court", (0, 0, 0), 4.6),
            ("broken-name-arch", (-3.4, 1.5, 0), 3.0),
            ("oathless-well", (2.7, 1.3, 0), 2.5),
            ("chainless-lantern-perch", (-2.7, -2.3, 0), 2.2),
            ("travellers-splint-bench", (2.3, -2.6, 0), 2.2),
            ("ridge-heather-fan", (-4.0, -1.7, 0), 1.8),
        ],
        "accent": (1.0, 0.42, 0.13), "ambient": (0.035, 0.06, 0.07),
    },
    "hollow-abbey": {
        "pieces": [
            ("hollow-rootbound-arch", (0, 1.2, 0), 4.5),
            ("hollow-ossuary-column", (-3.2, 0.3, 0), 3.0),
            ("hollow-ossuary-column", (3.2, 0.3, 0), 3.0),
            ("hollow-root-signal-basin", (0, -1.6, 0), 2.8),
            ("hollow-gravewax-stand", (-2.5, -2.7, 0), 2.0),
            ("hollow-pallid-root-mat", (3, -2.5, 0), 2.7),
        ],
        "accent": (0.46, 0.70, 0.58), "ambient": (0.035, 0.055, 0.055),
    },
    "gloamharbor": {
        "pieces": [
            ("gloam-quarantine-pier", (0, 0.5, 0), 5.2),
            ("gloam-anchor-shadow-post", (-3.0, 1.4, 0), 2.8),
            ("gloam-bell-rope-davit", (2.8, 1.0, 0), 3.0),
            ("gloam-brine-censer", (-2.4, -2.5, 0), 2.0),
            ("gloam-sealed-cargo-cradle", (2.3, -2.2, 0), 2.5),
            ("gloam-kelp-rope-tangle", (3.6, -3.0, 0), 1.8),
        ],
        "accent": (0.25, 0.65, 0.78), "ambient": (0.025, 0.045, 0.075),
    },
}

def material(name, color, roughness=0.85, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat

def add_prop(site, name, position, target_span):
    source = ROOT / "assets" / "3d" / "runtime" / "bridge" / site / f"{name}.glb"
    if not source.exists() or source.stat().st_size < 200:
        raise RuntimeError(f"Missing hydrated GLB: {source}")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(source))
    added = list(set(bpy.data.objects) - before)
    meshes = [o for o in added if o.type == "MESH"]
    if not meshes:
        raise RuntimeError(f"No mesh in {source}")
    bpy.context.view_layer.update()
    corners = [o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
    lo = Vector([min(v[i] for v in corners) for i in range(3)])
    hi = Vector([max(v[i] for v in corners) for i in range(3)])
    span = max(hi.x-lo.x, hi.y-lo.y, hi.z-lo.z, 0.001)
    scale = target_span / span
    centre = Vector(((lo.x+hi.x)/2, (lo.y+hi.y)/2, lo.z))
    root = bpy.data.objects.new(f"Stage · {name}", None)
    bpy.context.collection.objects.link(root)
    for o in added:
        if o.parent not in added:
            o.parent = root
            o.matrix_parent_inverse = root.matrix_world.inverted()
    root.scale = (scale,)*3
    root.location = Vector(position) - centre*scale
    return root

def aim(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

def light(name, location, color, energy, size):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.color = color
    data.shape = 'DISK'
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    aim(obj, (0, 0, 0))

def render(site):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    spec = SCENES[site]
    ground = material('Weathered slate', (0.065, 0.075, 0.071))
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.name = 'Diorama ground'
    bpy.context.object.data.materials.append(ground)
    for name, position, span in spec['pieces']:
        add_prop(site, name, position, span)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=5.8, depth=0.28, location=(0, 0, -0.17))
    bpy.context.object.name = 'Raised stage'
    bpy.context.object.data.materials.append(material('Stage edge', (0.09, 0.105, 0.10), metallic=0.1))
    light('Warm practical', (-4, -3, 7), spec['accent'], 950, 5)
    light('Cool rim', (5, 3, 6), (0.45, 0.66, 1.0), 1100, 6)
    light('Soft front', (0, -7, 6), (1.0, 0.86, 0.69), 800, 8)
    world = bpy.data.worlds.new('Twilight atmosphere')
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (*spec['ambient'], 1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.7
    bpy.ops.object.camera_add(location=(10, -12, 8))
    camera = bpy.context.object
    aim(camera, (0, 0, 1.0))
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 15.5
    bpy.context.scene.camera = camera
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 810
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    output = ROOT / 'assets' / '3d' / 'renders' / f'{site}.png'
    output.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)
    print(f'RENDERED {output}')

if __name__ == '__main__':
    import sys
    parser = argparse.ArgumentParser()
    parser.add_argument('--scene', choices=list(SCENES), required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    render(args.scene)
