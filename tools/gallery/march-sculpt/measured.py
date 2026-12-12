"""Portrait geometry fitted to the studio landmark and painting pair."""

import bpy, json
from mathutils import Vector, Matrix
from math import sin, cos, pi
from portrait import material


def paint(name, path):
    mat = material(name, (0.2, 0.2, 0.2))
    mat.use_nodes = True
    tree = mat.node_tree
    texture = tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(path))
    texture.image.pack()
    tree.links.new(
        texture.outputs[0], tree.nodes.get("Principled BSDF").inputs["Base Color"]
    )
    return mat


def uv(obj, fn):
    mesh = obj.data
    layer = mesh.uv_layers.new()
    for l in mesh.loops:
        layer.data[l.index].uv = fn(l.vertex_index)


def fit_face(
    folder,
    actor,
    rig,
    brush,
    concept,
    pivot,
    yaw,
    tilt,
    scale,
    mirror,
    gaze,
    opening,
    landmarks=None,
):
    with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
        dst.objects = ["Measured portrait facial musculature"]
    template = dst.objects[0]
    faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
    assert len(faces) == 898
    bpy.data.objects.remove(template, do_unlink=True)
    if landmarks is None:
        landmarks = folder / "march-source-final" / actor / "face-landmarks.json"
    lm = json.loads(landmarks.read_text())[:468]
    right = Vector((cos(yaw), sin(yaw), 0))
    forward = Vector((sin(yaw), -cos(yaw), 0))
    up = Vector((0, 0, 1))
    turn = Matrix.Rotation(tilt, 3, right)

    def local(x, y, z):
        return pivot + right * x + forward * y + up * z

    mid = (Vector(lm[33]) + Vector(lm[263])) / 2

    verts = []
    for u, v, d in lm:
        delta = Vector((u - mid.x, 0.83 * (d - mid.z), mid.y - v)) * scale
        verts.append(local(0, 0.076, 0.023) + turn @ delta)
    mesh = bpy.data.meshes.new("Measured cheek and brow")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(concept)
    head = bpy.data.objects.new("Measured portrait", mesh)
    bpy.context.collection.objects.link(head)
    head.parent = rig
    head.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
    head.modifiers.new("Pose", "ARMATURE").object = rig
    for p in mesh.polygons:
        p.use_smooth = True
    uv(head, lambda i: (lm[i][0], 1 - lm[i][1]))
    if mirror:
        # Use the visible cheek to supply the occluded half of the turned face.
        for f in mesh.polygons:
            if (f.center - local(0, 0.076, 0.023)).dot(right) < 0.003:
                continue
            for li in f.loop_indices:
                co = verts[mesh.loops[li].vertex_index]
                p = turn.inverted() @ (co - local(0, 0.076, 0.023))
                p -= right * 2 * p.dot(right)
                mesh.uv_layers.active.data[li].uv = (
                    mid.x + p.x / scale,
                    1 - mid.y + p.z / scale,
                )
    brush.eyes(mesh, gaze=gaze, opening=opening)
    skin = material("Shadowed sienna", (0.151, 0.069, 0.047))
    # Blend the jaw ring back into the nape with tapered planes under the chin.
    jaw = [
        127,
        234,
        93,
        132,
        58,
        172,
        136,
        150,
        149,
        176,
        148,
        152,
        377,
        400,
        378,
        379,
        365,
        397,
        288,
        361,
        323,
        454,
        356,
    ]

    def jawline(t, v):
        p = verts[jaw[round(t * (len(jaw) - 1))]]
        a = (t - 0.5) * pi
        end = local(
            0.063 * sin(a), -0.029 + 0.05 * cos(a), -0.093 + 0.032 * abs(sin(a))
        )
        return p.lerp(end, v) + up * (-0.009 * sin(pi * v))

    brush.grid("Mandible return", jawline, len(jaw) - 1, 9, skin)

    return local, right, forward, up, verts, skin
