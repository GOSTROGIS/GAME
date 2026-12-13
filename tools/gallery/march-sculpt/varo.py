"""Teth Varo, Keeper of royal prohibitions. Pass the authored GLB and output GLB."""

import bpy, sys, random
from pathlib import Path
from math import cos, sin, tau, pi, exp, sqrt, atan2
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import material, portrait, finish
from measured import uv

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = bpy.data.objects["teth_varo"]
body = bpy.data.objects["Fitted high-collared doublet"]
face = bpy.data.objects["Teth Varo sculpted portrait"]
assert len(face.data.vertices) == 3648 and len(rig.data.bones) == 30
rig.data.bones["head"].name = "Head"


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def lerp(rows, x):
    i = 0
    while i < len(rows) - 2 and x > rows[i + 1][0]:
        i += 1
    a, b = rows[i : i + 2]
    v = min(1, max(0, (x - a[0]) / (b[0] - a[0])))
    return [p * (1 - v) + q * v for p, q in zip(a[1:], b[1:])]


hip = V((0, 0, 1.078))
head = V((0, -0.048, 1.913))
grip = V((0.427, -0.314, 1.236))
folio = V((-0.421, -0.143, 0.974))


# Re-space the actual authored panels and brass fittings around the
# central axis of the actor. Front and back need different easing at the
# hip to keep the prohibition cylinders outside the coat.
def reform(group, p):
    x, y, z = p
    x += 0.416
    if group == "Head":
        # Keep the combed hair tight to the temple and above the ear.
        temple = ease((abs(x) - 0.066) / 0.027)
        x *= 1 - 0.081 * temple
        return V((x, 1.322 * y - 0.046, z + 0.007 * temple))
    if group == "neck":
        return V((x - 0.004, 1.472 * y - 0.028, z))
    if group in ("R.glove", "staff"):
        if group == "staff":
            z += 0.039 * ease((0.774 - z) / 0.493)
        return V((x + 0.026, y - 0.229, z + 0.006 * ease((z - 0.897) / 0.178)))
    if group in ("case", "lid", "L.glove"):
        return V((x - 0.077, y - 0.088, z + 0.049))
    if group.startswith("tube."):
        return V((x, y - 0.114, z - 0.102))
    if group.startswith("coat.") or group == "hips" and z < 1.314:
        upper = ease((z - 1.176) / 0.14)
        extra = 1 + 0.17 * ease((1.195 - z) / 0.325)
        x *= 0.973
        return V(
            (
                x,
                y * extra * (2.06 if y < 0 else 1.239) - 0.044 + 0.024 * upper,
                z - 0.103 * ease((z - 0.32) / 0.803),
            )
        )
    if group.startswith(("L.", "R.")):
        side = 1 if group[0] == "R" else -1
        if group.endswith(("foot", "shin", "knee", "thigh")):
            low = ease((1.103 - z) / 0.641)
            x += side * (0.053 + 0.021 * low)
            y += side * 0.051 * low - 0.123 * ease((0.313 - abs(z - 0.547)) / 0.279)
            if group.endswith("foot"):
                y += (y - 0.04 * side) * 0.424
                if side < 0:
                    z += 0.065 * ease((0.177 - z) / 0.215)
            return V((x, y, z))
        if group.endswith("shoulder"):
            # Round off the high outside corner without moving the arm pivot.
            crown = ease((z - 1.518) / 0.16)
            out = ease((abs(x) - 0.183) / 0.108)
            x -= side * crown * out * 0.018
            z -= crown * (0.007 + 0.026 * out)
        if side > 0:
            t = ease((1.456 - z) / 0.204)
            y += -0.226 * t + 0.018 * (1 - t)
            x += 0.026 * t
        else:
            x -= 0.077 * ease((1.559 - z) / 0.531)
            y -= 0.088 * ease((1.501 - z) / 0.465)
        return V((x, y, z))
    return V(
        (
            x,
            y * (2.21 if y < 0 else 1.264) - 0.034,
            z - 0.104 * ease((1.603 - z) / 0.281),
        )
    )


for obj in list(bpy.context.scene.objects):
    if obj.type != "MESH" or obj == face:
        continue
    if not obj.find_armature():
        bpy.data.objects.remove(obj, do_unlink=True)
        continue
    for v in obj.data.vertices:
        group = obj.vertex_groups[max(v.groups, key=lambda i: i.weight).group].name
        v.co = reform(group, v.co)
# Refit all 48 horizontal rings of the portrait. In the old mesh the
# nose sat over the right orbit. Follow the eye line, bridge, gaunt cheek,
# recessed lip seam and cleft chin measured on the original painting.
rows = [
    (1.788, 0.019, 0.049, 0.035, 526, 376),
    (1.801, 0.044, 0.084, 0.048, 503, 377),
    (1.817, 0.061, 0.096, 0.062, 475, 375),
    (1.837, 0.067, 0.093, 0.076, 438, 373),
    (1.853, 0.071, 0.096, 0.087, 404, 373),
    (1.875, 0.077, 0.092, 0.097, 362, 372),
    (1.893, 0.084, 0.091, 0.101, 323, 369),
    (1.915, 0.085, 0.091, 0.104, 281, 368),
    (1.941, 0.084, 0.098, 0.101, 229, 364),
    (1.964, 0.082, 0.096, 0.094, 182, 359),
    (1.986, 0.076, 0.085, 0.083, 146, 350),
    (2.009, 0.063, 0.072, 0.073, 107, 339),
    (2.034, 0.035, 0.038, 0.048, 64, 331),
    (2.046, 0.003, 0.005, 0.006, 39, 326),
]
turn = Q(Z, 0.152)


def local(x, d, z):
    return head + turn @ V((x, -d, z - head.z))


def relief(x, z):
    u = abs(x)

    def lobe(h, s, t, w=0):
        return exp(-(((z - h) / s) ** 2) - ((u - w) / t) ** 2)

    return (
        0.018 * lobe(1.891, 0.017, 0.014)
        + 0.014 * lobe(1.911, 0.032, 0.012)
        + 0.009 * lobe(1.879, 0.007, 0.009, 0.014)
        - 0.008 * lobe(1.917, 0.012, 0.019, 0.033)
        + 0.008 * lobe(1.934, 0.009, 0.025, 0.034)
        + 0.009 * lobe(1.894, 0.014, 0.014, 0.051)
        - 0.009 * lobe(1.861, 0.025, 0.017, 0.051)
        - 0.004 * lobe(1.852, 0.003, 0.026)
        + 0.003 * lobe(1.846, 0.004, 0.02)
        - 0.003 * lobe(1.816, 0.008, 0.003)
    )


def surface(x, z):
    width, depth, *_ = lerp(rows, z)
    return local(x, depth * sqrt(max(0, 1 - (x / width) ** 2)) + relief(x, z), z)


mesh = face.data
coords = {}
for v in mesh.vertices:
    x, y, z = v.co
    width, depth, back, py, px = lerp(rows, z)
    # The original mesh is a sequence of 76 samples per ring.
    angle = tau * (v.index % 76) / 76
    x = width * cos(angle)
    d = -(back if sin(angle) > 0 else depth) * sin(angle)
    d += relief(x, z) * ease(-sin(angle) / 0.58)
    v.co = local(x, d, z)
    # Use the lit cheek to recover the far temple lost in projection.
    # Its wrinkles should follow the skull instead of stretching backwards.
    px -= abs(x) * 1850 + 634 * (depth - d)
    if sin(angle) > -0.38:
        px = max(146, px)
    if sin(angle) > 0:
        px = 145 + 38 * cos(angle)
    coords[v.index] = (
        (406 + max(117, min(px, 458)) / 3) / 1024,
        1 - (84 + py / 3) / 1536,
    )
for l in mesh.loops:
    mesh.uv_layers.active.data[l.index].uv = coords[l.vertex_index]
for f in mesh.polygons:
    f.use_smooth = True
mesh.update()
graphite = material("Graphite", (0.049, 0.046, 0.044))
mesh.materials.append(graphite)
for polygon in mesh.polygons:
    pos = turn.inverted() @ (polygon.center - head)
    if pos.y > 0.013 + max(0, 1.857 - polygon.center.z) * 0.88:
        polygon.material_index = len(mesh.materials) - 1
for obj in bpy.context.scene.objects:
    if obj.type != "MESH" or obj == face:
        continue
    if not obj.name.startswith("Weathered illustrated"):
        continue
    obj.data.materials.append(graphite)
    headgroup = obj.vertex_groups["Head"].index
    for f in obj.data.polygons:
        v = obj.data.vertices[f.vertices[0]]
        if any(g.group == headgroup and g.weight > 0.55 for g in v.groups):
            f.material_index = len(obj.data.materials) - 1
for mat in bpy.data.materials:
    if mat.use_nodes:
        shader = mat.node_tree.nodes.get("Principled BSDF")
        if shader:
            shader.inputs["Roughness"].default_value = 0.817
# The original objects use identical armature space. Joining preserves
# named materials, UVs and weighted transition rings at all sleeve seams.
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH":
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, a, c, parent):
    j = bones.get(name) or bones.new(name)
    j.use_connect = False
    j.head = a
    j.tail = c
    j.parent = bones[parent] if parent else None


joint("hips", hip, hip + Z * 0.193, None)
joint("back", hip, V((0, 0, 1.658)), "hips")
joint("neck", V((0, 0, 1.658)), head - Z * 0.116, "back")
joint("Head", head - Z * 0.116, head + Z * 0.093, "neck")
legs = {}
arms = {}
for side, s in [(-1, "L."), (1, "R.")]:
    a = V((0.098 * side, 0.018 * side, 1.042))
    ankle = V((0.148 * side, 0.104 * side, 0.119))
    knee = a.lerp(ankle, 0.523) - Y * 0.157
    legs[s] = a, knee, ankle
    joint(s + "thigh", a, knee, "hips")
    joint(s + "knee", knee, knee.lerp(ankle, 0.443), s + "thigh")
    joint(s + "shin", knee.lerp(ankle, 0.443), ankle, s + "knee")
    joint(s + "foot", ankle, ankle - Y * 0.138 - Z * 0.047, s + "shin")
    start = V((0.216 * side, 0.023, 1.633))
    elbow = V((-0.368, -0.018, 1.323)) if side < 0 else V((0.303, 0.042, 1.364))
    wrist = V((-0.403, -0.113, 1.081)) if side < 0 else V((0.393, -0.276, 1.273))
    contact = folio if side < 0 else grip
    arms[s] = start, elbow, wrist, contact
    joint(s + "shoulder", start, start.lerp(elbow, 0.546), "back")
    joint(s + "upper", start.lerp(elbow, 0.546), elbow, s + "shoulder")
    joint(s + "forearm", elbow, wrist, s + "upper")
    joint(s + "glove", wrist, contact, s + "forearm")
joint("case", folio, folio - Z * 0.153, "L.glove")
joint("lid", V((-0.529, -0.166, 0.885)), V((-0.529, -0.166, 0.544)), "case")
joint("staff", grip, grip + Z * 0.321, "R.glove")
for i, x in enumerate((-0.119, -0.074, 0.116, 0.171)):
    a = V((x, -0.189, 1.258))
    joint("tube." + str(i), a, a - Z * 0.092, "back")
for s, x, y in [("L", -0.149, -0.056), ("R", 0.149, -0.061), ("rear", 0, 0.127)]:
    a = V((x, y, 1.099))
    joint("coat." + s, a, a - Z * 0.435, "hips")
joint("Prohibition", V((0, -0.36, 1.44)), V((0, -0.36, 1.576)), "hips")
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)


def tube(fn, r, mat, n=18):
    b.tube(
        "Moulding",
        lambda t: fn(min(1, max(0, t))),
        r if callable(r) else lambda t: r,
        mat,
        n,
    )


def ring(p, x, y, r, mat, n=26):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, mat, n)


def orb(p, x, y, z, mat, n=16):
    b.grid(
        "Boss",
        lambda t, v: p
        + (x * cos(t * tau) + y * sin(t * tau)) * sin(v * pi)
        + z * cos(v * pi),
        n,
        n // 2,
        mat,
    )


def bead(p, r, mat):
    orb(p, X * r, Y * r, Z * r, mat, 10)


old = material("Old ivory", (0.279, 0.199, 0.151))
foldmat = material("Crease", (0.102, 0.058, 0.041))
shadow = material("Soft charcoal", (0.036, 0.03, 0.026))
metal = material("Old brass", (0.267, 0.146, 0.062))
metal.metallic = 0.69
iron = material("Oxidised iron", (0.047, 0.042, 0.037))
iron.metallic = 0.42
port = material("Burgundy", (0.094, 0.015, 0.014))
b.bone = "Head"
b.bone = "neck"
orb(V((0, -0.033, 1.773)), X * 0.071, Y * 0.072, Z * 0.082, foldmat)


def rim(t, v):
    a = t * tau
    return V(
        (
            0.108 * sin(a),
            -0.029 - 0.104 * cos(a),
            1.727 + 0.091 * v - 0.028 * cos(a) + 0.009 * sin(a * 2),
        )
    )


b.grid("Cowl lining", rim, 48, 8, iron)
for v in (0.94, 1):
    tube(lambda t: rim(t, v), 0.003, metal if v == 1 else port, 46)
b.bone = "Head"
eye = {}
for sign, left, right in [(-1, 33, 133), (1, 362, 263)]:
    for idx, dx in [(left, -0.0152), (right, 0.0152)]:
        eye[idx] = SimpleNamespace(
            co=surface(0.033 * sign + dx, 1.918 - 0.0005 * sign)
            + turn @ V((0, -0.0036, 0))
        )
    tube(
        lambda t: surface(sign * (0.012 + 0.043 * t), 1.933 + 0.006 * sin(pi * t))
        + turn @ V((0, -0.002, 0)),
        lambda t: 0.001 + 0.003 * sin(pi * t),
        shadow,
        18,
    )
    tube(
        lambda t: surface(sign * (0.014 + 0.038 * t), 1.911 - 0.004 * sin(pi * t)),
        lambda t: 0.001 * sin(pi * t),
        foldmat,
        15,
    )
    ear = local(sign * 0.081, 0.002, 1.887)
    ear_x = turn @ V((sign, -0.28, 0))
    ear_y = turn @ V((sign * 0.28, 1, 0))
    orb(ear, ear_x * 0.014, ear_y * 0.017, Z * 0.031 + ear_y * 0.004, old, 24)
    orb(ear + 0.013 * ear_x, ear_x * 0.002, ear_y * 0.010, Z * 0.018, foldmat)

    ring(ear + ear_x * 0.010, ear_y * 0.014, Z * 0.025 + ear_y * 0.004, 0.003, old)
    tube(
        lambda t: ear
        + ear_x * 0.015
        + ear_y * (0.007 * cos(pi * t))
        + 0.026 * Z * (t - 0.5),
        0.0032,
        old,
    )
    orb(surface(sign * 0.012, 1.878), X * 0.005, Y * 0.003, Z * 0.002, foldmat, 12)
for idx in (159, 145, 386, 374):
    eye[idx] = eye[33]
b.eyes(SimpleNamespace(vertices=eye), gaze=0.531, opening=0.00351)
tube(
    lambda t: surface(0.054 * (t - 0.5), 1.853 - 0.006 * (2 * t - 1) ** 2)
    + turn @ V((0, -0.003, 0)),
    lambda t: 0.0011 * sin(pi * t),
    foldmat,
    22,
)
# Short iron-grey sideburns and the swept-back hair over the temples.
ash = material("Ash streak", (0.119, 0.112, 0.104))
for i in range(49):
    angle = 0.235 + 2.67 * i / 48

    def nape(t):
        z = 1.931 - 0.091 * t - 0.012 * sin(angle) + 0.003 * sin(23 * angle)
        width, d, back, *_ = lerp(rows, z)
        return local(
            (width + 0.001) * cos(angle + 0.012 * tau * sin(3 * t)),
            -(back + 0.001) * sin(angle + 0.012 * tau * sin(3 * t)),
            z,
        )

    tube(nape, lambda t: 0.0037 * (1 - t**4), ash if i % 6 == 0 else graphite, 18)
for side in (-1, 1):
    for i in range(16):
        h = i / 15
        tube(
            lambda t: local(
                side * (0.078 + 0.004 * sin(pi * t) + 0.002 * sin(t * 9 + i)),
                0.01 + 0.026 * h + 0.016 * (1 - t),
                1.958 - (0.089 - 0.014 * h) * t,
            ),
            lambda t: 0.0031 * (1 - 0.9 * t),
            ash if i % 4 == 0 else graphite,
            17,
        )
    for i in range(19):
        h = i / 18
        tube(
            lambda t: local(
                side * (0.077 - 0.016 * h + 0.009 * sin(t * pi)),
                0.047 - 0.115 * t,
                1.942 + 0.041 * h + 0.016 * sin(4 * t) - 0.025 * t,
            ),
            lambda t: 0.0019 * sin(pi * t),
            ash if i % 3 == 0 else graphite,
            18,
        )
# Leather bracers broaden the wrist bend, and enclosed sleeves bridge
# the long, originally flattened reach between shoulder and glove.
for s, (a, e, w, g) in arms.items():
    b.bone = s + "shoulder"
    sign = 1 if a.x > 0 else -1
    orb(
        a - X * sign * 0.011 - Z * 0.005,
        X * 0.076 - sign * Z * 0.014,
        Y * 0.076,
        Z * 0.055,
        iron,
        28,
    )
    for bone, start, end, r0, r1 in [
        (s + "shoulder", a, e, 0.071, 0.057),
        (s + "forearm", e, w, 0.055, 0.04),
    ]:
        b.bone = bone
        axis = (end - start).normalized()
        cross = axis.cross(X).normalized()
        lateral = cross.cross(axis)

        def sleeve(t, v):
            r = r0 * (1 - v) + r1 * v + 0.005 * sin(32 * v + 2 * sin(t * tau))
            if bone.endswith("shoulder"):
                # Tuck the open sleeve end inside its padded crown.
                r -= 0.024 * (1 - ease(v / 0.18))
            return start.lerp(end, v) + r * (
                cross * cos(t * tau) + lateral * sin(t * tau)
            )

        o = b.grid(
            "Worn sleeve",
            sleeve,
            34,
            24,
            bpy.data.materials["Weathered illustrated leather"],
        )
        uv(
            o,
            lambda i: (
                (0.321 + 0.016 * sin(tau * (i % 35) / 34)),
                0.761 - 0.119 * (i // 35) / 24,
            ),
        )
        for v in (
            (0.207, 0.244, 0.917)
            if bone.endswith("shoulder")
            else (0.099, 0.522, 0.967)
        ):
            tube(lambda t: sleeve(t, v), 0.006, port if v > 0.4 else iron, 29)
        if bone.endswith("forearm"):
            for v in (0.596, 0.915):
                tube(lambda t: sleeve(t, v), 0.004, metal, 26)
            orb(e, X * 0.057, Y * 0.059, Z * 0.057, iron)
    b.bone = s + "glove"
    orb(w, X * 0.048, Y * 0.046, Z * 0.046, iron)
    # Low ridges along the finger seams on the weathered glove.
    for i in range(4):
        if s == "R.":
            tube(
                lambda t: g
                + V(
                    (
                        0.038 * cos(3.16 * t),
                        -0.037 * sin(3.16 * t),
                        0.033 - 0.021 * i + 0.004 * sin(pi * t),
                    )
                ),
                0.011,
                shadow,
                11,
            )
        else:
            tube(
                lambda t: g
                + V(
                    (
                        -0.022 + 0.016 * i,
                        -0.022 - 0.022 * sin(pi * t),
                        0.029 - 0.061 * t,
                    )
                ),
                0.011,
                shadow,
                11,
            )
# Follow the curved coat surface with the bindings and a broken seal
# across the shoulder blades. Sample each panel to avoid floating trim.
from mathutils.bvhtree import BVHTree


def cast_panel(name, front=False):
    group = body.vertex_groups[name].index
    mesh = body.data
    ids = {
        v.index
        for v in mesh.vertices
        if any(g.group == group and g.weight > 0.35 for g in v.groups)
    }
    faces = [
        list(p.vertices) for p in mesh.polygons if all(i in ids for i in p.vertices)
    ]
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices], faces)

    if front:
        return tree

    def point(x, z):
        p = tree.ray_cast(V((x, 0.551, z)), -Y)[0]
        if p is None:
            p = tree.find_nearest(V((x, 0.201, z)))[0]
        return p + Y * 0.003

    return point


# Turn the silk facing over the two independent leading edges.  Measure
# on each leaf because the two skirts fall differently over the boots.
wine = material("Madder lining", (0.181, 0.024, 0.028))
for sign, panel in [(-1, "coat.L"), (1, "coat.R")]:
    b.bone = panel
    tree = cast_panel(panel, front=True)
    edge = []
    for i in range(97):
        z = 0.232 + 0.898 * i / 96
        low, high = 0, 0.122
        for j in range(11):
            x = (low + high) / 2
            if tree.ray_cast(V((sign * x, -0.66, z)), Y)[0] is None:
                low = x
            else:
                high = x
        edge.append((z, high))

    def facing(u, t):
        z = 0.232 + 0.898 * t
        w = (0.052 - 0.024 * t) * (0.22 + 0.78 * ease(t / 0.061))
        x = sign * (lerp(edge, z)[0] + 0.002 + w * u)
        p = tree.ray_cast(V((x, -0.66, z)), Y)[0]
        assert p is not None, (panel, u, t)
        return p - Y * (0.004 + 0.003 * sin(u * pi) ** 2 + 0.001 * sin(47 * t + 3 * u))

    b.grid(
        "Turned facing", lambda u, t: facing(u if sign > 0 else 1 - u, t), 9, 96, wine
    )
    tube(lambda t: facing(0, t), 0.0032, port, 96)
    tube(lambda t: facing(1, t), 0.0024, shadow, 96)
    tube(lambda t: facing(0.88, t), 0.0013, metal, 96)
    for j in range(16):
        tube(
            lambda u: facing(0.13 + u * 0.14, 0.06 + 0.057 * j + 0.005 * u),
            0.0011,
            metal,
            3,
        )

b.bone = "back"
yoke = cast_panel("back")
for s in (-1, 1):
    tube(lambda t: yoke(s * (0.015 + 0.142 * t), 1.37 + 0.284 * t), 0.011, port, 32)
    tube(lambda t: yoke(s * (0.026 + 0.142 * t), 1.37 + 0.284 * t), 0.003, metal, 32)
    for i in range(6):
        bead(yoke(s * (0.028 + 0.024 * i), 1.405 + 0.048 * i) + Y * 0.009, 0.006, metal)
    tube(lambda t: yoke(s * (0.164 - 0.007 * t), 1.652 - 0.237 * t), 0.009, iron, 25)
for r in (0.049, 0.067):
    tube(
        lambda t: yoke(0.009 + r * cos(t * tau), 1.583 + r * sin(t * tau)),
        0.004,
        metal,
        39,
    )
for i in range(3):
    tube(lambda t: yoke(-0.026 + t * 0.072, 1.563 + 0.021 * i), 0.0037, metal, 9)
b.bone = "coat.rear"
reverse = cast_panel("coat.rear")
for s in (-1, 1):
    for i in range(3):
        tube(
            lambda t: reverse(
                s * (0.022 + i * 0.026 + t * (0.147 + 0.034 * i)), 1.12 - 0.808 * t
            ),
            0.006 if i == 0 else 0.003,
            port if i != 1 else metal,
            51,
        )
    for j in range(6):
        a = 0.21 + 0.034 * j
        tube(
            lambda t: reverse(s * (0.028 + 0.121 * t), a + 0.081 * t),
            0.0028,
            metal if j % 3 == 0 else port,
            24,
        )
# Rectangular warrants in the lid and the black reverse of the case.
b.bone = "case"
for x in (-0.525, -0.389):
    tube(lambda t: V((x, -0.087, 0.557 + 0.336 * t)), 0.004, metal, 4)
    for z in (0.557, 0.893):
        bead(V((x, -0.085, z)), 0.006, metal)
for z in (0.557, 0.711, 0.893):
    tube(lambda t: V((-0.525 + 0.136 * t, -0.087, z)), 0.004, metal, 4)
# The animated writ repeats the three horizontal bars on his chest.
# Ink travels from the opened case, expands to seal the way and fades.
ember = material("Cinderward seal", (0.662, 0.057, 0.011))
ember.use_nodes = True
shader = ember.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (1, 0.116, 0.018, 1)
shader.inputs["Emission Strength"].default_value = 2.3
b.bone = "Prohibition"
centre = V((0, -0.36, 1.44))
for radius in (0.213, 0.241):
    ring(centre, X * radius, Z * radius, 0.0048, ember, 46)
for j in range(3):
    z = 0.07 * (j - 1)
    w = 0.127 - j * 0.008
    for k in (-1, 1):
        tube(
            lambda t: centre + X * w * (2 * t - 1) + Z * (z + 0.018 * k),
            0.0047,
            ember,
            4,
        )
        tube(
            lambda t: centre + X * w * k + Z * (z + 0.018 * (2 * t - 1)),
            0.0047,
            ember,
            4,
        )
for i in range(24):
    axis = X * sin(tau * i / 24) + Z * cos(tau * i / 24)
    tube(lambda t: centre + axis * (0.216 + 0.023 * t), 0.0028, ember, 3)
finish(body, rig, None)
counts = dict(Idle=104, Move=38, Attack=68, Hit=18, Victory=84, Yield=56)


def solve(a, k, h, d):
    upper = k - a
    lower = h - k
    unit = d.normalized()
    extension = unit * max(0, d.length - upper.length - lower.length + 0.0001)
    d = d - extension
    delta = (h - a).rotation_difference(unit) @ upper
    plane = (delta - unit * delta.dot(unit)).normalized()
    along = (upper.length_squared - lower.length_squared + d.length_squared) / (
        2 * d.length
    )
    p = unit * along + plane * sqrt(max(0, upper.length_squared - along * along))
    return upper.rotation_difference(p), lower.rotation_difference(d - p), extension


def pose(name, t, p, key, beat):
    walk = name == "Move"
    pace = sin(p) * walk
    breath = sin(p) * (name == "Idle")
    watch = beat("Idle", 0.096, 0.353, 0.668, 0.985)
    present = beat("Attack", 0.067, 0.268, 0.593, 0.947)
    warn = beat("Attack", 0.221, 0.379, 0.397, 0.531)
    forbid = beat("Attack", 0.393, 36 / 68, 0.609, 0.836)
    seal = beat("Attack", 0.315, 0.526, 0.605, 0.798)
    recover = beat("Attack", 0.582, 0.715, 0.831, 0.982)
    struck = beat("Hit", 0.023, 0.143, 0.196, 0.69)
    stagger = beat("Hit", 0.196, 0.412, 0.489, 0.99)
    review = beat("Victory", 0.07, 0.317, 0.489, 0.733)
    signed = beat("Victory", 0.492, 0.824)
    confess = beat("Yield", 0.101, 0.688)
    bow = beat("Yield", 0.326, 0.957)
    shift = V(
        (
            0.032 * pace - 0.035 * present + 0.072 * forbid - 0.031 * struck,
            0.043 * warn
            - 0.123 * forbid
            + 0.067 * struck
            - 0.041 * review
            - 0.069 * bow,
            0.009 * breath
            - 0.017 * pace**2
            + 0.021 * warn
            - 0.091 * forbid
            - 0.07 * struck
            - 0.039 * review
            + 0.012 * signed
            - 0.141 * confess,
        )
    )
    yaw = (
        -0.087 * pace
        + 0.039 * breath
        + 0.277 * present
        - 0.399 * forbid
        + 0.234 * struck
        + 0.182 * review
        - 0.149 * signed
        + 0.136 * confess
    )
    lean = (
        0.067 * present
        - 0.139 * warn
        + 0.155 * forbid
        - 0.17 * struck
        + 0.146 * stagger
        + 0.096 * review
        - 0.055 * signed
        + 0.351 * bow
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, lean)
        @ Q(
            Y,
            0.047 * pace
            - 0.058 * warn
            + 0.069 * forbid
            + 0.126 * stagger
            - 0.046 * confess,
        )
    )
    key("hips", Q(), shift)
    key("back", spine)
    key("neck", Q(Z, -0.319 * yaw + 0.096 * watch) @ Q(X, 0.129 * review + 0.143 * bow))
    key(
        "Head",
        Q(
            Z,
            -0.513 * yaw
            + 0.208 * watch
            - 0.262 * present
            + 0.195 * forbid
            + 0.12 * struck
            - 0.27 * review
            + 0.16 * signed,
        )
        @ Q(
            X,
            -0.052 * watch
            + 0.036 * breath
            + 0.107 * present
            - 0.127 * warn
            - 0.115 * struck
            + 0.157 * stagger
            + 0.156 * review
            - 0.082 * signed
            + 0.238 * bow,
        ),
    )
    for s, (a, k, h) in legs.items():
        sign = 1 if s == "R." else -1
        step = beat("Attack", 0.211, 0.453, 0.685, 0.958) if sign < 0 else 0
        foot = (
            h
            + Y * (0.129 * sign * cos(p) * walk - 0.164 * step)
            + Z * (0.068 * max(0, sign * pace) ** 2 + 0.271 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, foot - shift - a)
        key(s + "thigh", upper, ext)
        key(s + "knee", upper.inverted() @ lower)
        key(s + "shin")
        key(s + "foot", lower.inverted())
        key(
            "coat." + s[0],
            Q(
                X,
                -0.123 * step
                + 0.086 * sign * walk * cos(p)
                + 0.047 * forbid
                - 0.099 * bow,
            )
            @ Q(
                Y,
                -sign
                * (0.034 * abs(pace) + 0.076 * forbid + 0.057 * struck + 0.106 * bow),
            ),
        )
    key(
        "coat.rear",
        Q(
            X,
            0.158 * abs(pace)
            + 0.065 * breath
            + 0.087 * present
            + 0.223 * forbid
            + 0.097 * recover
            - 0.047 * struck
            + 0.254 * bow,
        )
        @ Q(Z, 0.103 * pace - 0.157 * warn),
    )
    for i in range(4):
        key(
            "tube." + str(i),
            Q(
                X,
                -0.076 * lean
                + 0.079 * sin(p + 0.54 * i) * walk
                - 0.165 * forbid
                + 0.124 * recover
                + 0.124 * struck
                - 0.145 * bow,
            )
            @ Q(Y, 0.089 * pace + 0.044 * breath - 0.196 * present + 0.14 * forbid),
        )
    # Lift the case to read it. As the hinge opens, separate the case
    # from the torso and tilt the cage at the top of the staff.
    staff = Q(
        X,
        0.097 * pace
        - 0.031 * breath
        + 0.132 * warn
        + 0.397 * forbid
        - 0.198 * struck
        + 0.157 * review
        - 0.391 * bow,
    ) @ Q(
        Y,
        0.073 * pace
        - 0.083 * present
        - 0.257 * forbid
        + 0.127 * struck
        + 0.181 * signed
        - 0.145 * bow,
    )
    case = Q(
        X,
        -0.136 * pace
        - 0.412 * present
        + 0.083 * warn
        - 0.196 * forbid
        - 0.155 * struck
        - 0.618 * review
        - 0.423 * confess,
    ) @ Q(Z, 0.104 * breath + 0.317 * present + 0.183 * review)
    grant = grip + V(
        (
            0.033 * pace
            + 0.038 * warn
            - 0.136 * forbid
            + 0.064 * struck
            - 0.117 * review
            + 0.058 * signed
            - 0.146 * bow,
            0.083 * pace
            + 0.049 * warn
            - 0.373 * forbid
            + 0.078 * struck
            - 0.124 * review
            - 0.292 * bow,
            0.1 * walk
            + 0.277 * warn
            + 0.165 * present
            + 0.011 * forbid
            + 0.154 * struck
            + 0.109 * review
            + 0.067 * signed
            - 0.086 * bow,
        )
    )
    if name == "Idle":
        grant = V((grip.x, grip.y, 0)) + staff @ (Z * grip.z)
    grant.z = max(
        grant.z, (staff @ (Z * grip.z)).z + 0.112 * sqrt(max(0, 1 - (staff @ Z).z ** 2))
    )
    record = folio + V(
        (
            -0.033 * pace
            + 0.101 * present
            - 0.084 * forbid
            - 0.074 * struck
            + 0.202 * review
            - 0.043 * bow,
            0.102 * pace
            - 0.417 * present
            - 0.08 * forbid
            + 0.064 * struck
            - 0.448 * review
            - 0.246 * bow,
            0.046 * abs(pace)
            + 0.378 * present
            - 0.113 * forbid
            + 0.105 * struck
            + 0.459 * review
            + 0.039 * bow,
        )
    )
    for s, (a, e, w, g) in arms.items():
        orient, goal = (staff, grant) if s == "R." else (case, record)
        shoulder = hip + shift + spine @ (a - hip)
        target = goal + orient @ (w - g)
        top, lower, ext = solve(a, e, w, target - shoulder)
        key(s + "shoulder", spine.inverted() @ top, spine.inverted() @ ext)
        key(s + "upper")
        key(s + "forearm", top.inverted() @ lower)
        key(s + "glove", lower.inverted() @ orient)
    key("case")
    key("staff")
    key(
        "lid",
        Q(
            Z,
            -1.541 * beat("Attack", 0.177, 0.357, 0.548, 0.739)
            - 1.278 * review
            - 0.612 * confess,
        ),
    )
    # Scale is a separate glTF channel, held inside the stack when hidden.
    start = record + case @ V((-0.051, -0.037, -0.231))
    travel = beat("Attack", 0.351, 36 / 68, 0.697, 0.779)
    destination = V((0, -1.471, 1.29))
    pos = start.lerp(destination, travel)
    key("Prohibition", Q(Y, 0.092 * warn - 0.016 * forbid), pos - shift - centre)
    digit = rig.pose.bones["Prohibition"]
    digit.scale = V((1, 1, 1)) * max(0.0001, seal)
    digit.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
