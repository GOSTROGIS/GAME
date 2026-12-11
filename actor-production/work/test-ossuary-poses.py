"""Check encounter poses on the GLB exported for the website."""
from pathlib import Path
import hashlib, json, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

slug = sys.argv[sys.argv.index('--') + 1]
folder = Path(__file__).resolve().parent / 'polished-renders' / slug
model = next(folder.glob('*-authored.glb'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(model))
rig = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.vertex_groups]

def positions(names):
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    out = {name: [] for name in names}
    for obj in meshes:
        groups = {g.index:g.name for g in obj.vertex_groups if g.name in out}
        if not groups:
            continue
        evaluated = obj.evaluated_get(deps)
        for vertex in obj.data.vertices:
            for assignment in vertex.groups:
                if assignment.group in groups and assignment.weight > .98:
                    out[groups[assignment.group]].append(evaluated.matrix_world @ evaluated.data.vertices[vertex.index].co)
    return {name:np.array(points) for name,points in out.items()}

def shift(key, distance):
    bone = rig.pose.bones[key]
    transform = rig.matrix_world
    bone.matrix = transform.inverted() @ Matrix.Translation(Vector(distance)) @ transform @ bone.matrix

def displacement(before, after, key):
    return float(np.max(np.linalg.norm(after[key] - before[key], axis=1)))

if slug == 'heel_crab':
    toes = [bone.name for bone in rig.pose.bones if bone.name.startswith('toe.') and bone.name.endswith('.2')]
    tracks = [f'print.{i}' for i in range(4)]
    assert len(toes) == 24
    initial = positions(tracks + toes)
    shift('carapace', (0,.06,0))
    moved = positions(tracks + toes)
    fixed = max(displacement(initial,moved,key) for key in tracks)
    step = min(displacement(initial,moved,key) for key in toes)
    assert fixed < .00001 and step > .059
    data = dict(stationaryFootprintGroups=4, walkingLegs=len(toes), maxTrailMotion=fixed, minStepDistance=step)
    receipt = 'reverse-step-review.json'
else:
    upper,lower = 'bite.upper','bite.lower'
    names = [upper,lower,'beak','leg.L.2']
    before = positions(names)
    def gap(groups):
        tree = KDTree(len(groups[lower]))
        for i, xyz in enumerate(groups[lower]):
            tree.insert(Vector(xyz), i)
        tree.balance()
        return min(tree.find(Vector(xyz))[2] for xyz in groups[upper])
    opened = gap(before)
    unit = min(opened*.42,.022)
    shift(upper,(0,0,-unit))
    shift(lower,(0,0,unit))
    after = positions(names)
    closed = gap(after)
    fixed = max(displacement(before,after,k) for k in names[2:])
    assert closed < opened*.8 and fixed < .00001, (opened, closed, fixed)
    data = dict(openBiteGap=opened, closedBiteGap=closed, maxBeakAndFootMotion=fixed)
    receipt = 'borrow-bite-review.json'
data['sha256'] = hashlib.sha256(model.read_bytes()).hexdigest()
(folder / receipt).write_text(json.dumps(data, indent=2))
print(receipt, data)
