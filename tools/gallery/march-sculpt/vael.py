"""Canoness Vael. Blender 4.3, pass the authored GLB then output/model.glb."""

import sys, bpy, bmesh
from pathlib import Path
from math import cos, sin, pi, tau, exp, sqrt
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, finish, material
from measured import uv
from performance import X, Y, Z, Q, V, bake

source = Path(sys.argv[-2]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
body = bpy.data.objects["plate"]
rig = body.find_armature()
assert rig.name == "Canoness Vael" and len(body.data.vertices) == 61848
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)


# Preserve all six authored window leaves and their filigree. Re-space the
# hinges on a staggered rear arbor to clear articulated shoulder plates.
def side(s):
    return ".L" if s < 0 else ".R"


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


hinges = {}
for s in (-1, 1):
    for i in range(3):
        stem = "wing" + side(s) + "." + str(i + 1)
        old = rig.data.bones[stem + ".leaf"].head_local.copy()
        seat = V((s * (0.11 + 0.009 * i), 0.149, 1.791 - 0.121 * i))
        pivot = V((s * (0.311 + 0.083 * i), 0.589 - 0.162 * i, old.z))
        hinges[stem] = (old, seat, pivot)
m = bmesh.new()
m.from_mesh(body.data)
weights = m.verts.layers.deform.active
dead = []
for v in m.verts:
    name = body.vertex_groups[max(v[weights].keys(), key=v[weights].get)].name
    if not name.endswith(".leaf"):
        dead.append(v)
        continue
    old, seat, pivot = hinges[name[:-5]]
    p = v.co - old
    v.co = pivot + V((p.x * 1.071, p.y * 1.33, p.z))
bmesh.ops.delete(m, geom=dead, context="VERTS")
m.to_mesh(body.data)
m.free()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
bones["helm"].name = "Head"


def joint(name, a, b, parent):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent] if parent else None


hip = V((0, 0, 1.161))
neck = V((0, -0.018, 1.948))
head = V((0, -0.043, 2.124))
joint("pelvis", hip - Z * 0.161, hip, None)
joint("spine", hip, V((0, 0, 1.567)), "pelvis")
joint("chest", V((0, 0, 1.567)), neck, "spine")
joint("Head", neck, head + Z * 0.131, "chest")
joint("Veil", head, head - Z * 0.332, "Head")
joint("Orphrey", V((0, -0.132, 1.31)), V((0, -0.208, 0.342)), "pelvis")
legs = {}
arms = {}
for s in (-1, 1):
    end = side(s)
    ankle = V((s * 0.098, s * 0.051, 0.169))
    top = V((s * 0.131, 0.002, 1.161))
    knee = top.lerp(ankle, 0.524) - Y * 0.136
    legs[end] = (top, knee, ankle)
    joint("thigh" + end, top, knee, "pelvis")
    joint("shin" + end, knee, ankle, "thigh" + end)
    joint("foot" + end, ankle, ankle - Y * 0.181 - Z * 0.09, "shin" + end)
    a = V((s * 0.222, 0, 1.811))
    e = V((s * 0.294, -0.019, 1.52))
    w = V((s * 0.367, -0.117, 1.216))
    hand = w + V((s * 0.022, -0.015, -0.092))
    arms[end] = (a, e, w, hand)
    joint("upper" + end, a, e, "chest")
    joint("forearm" + end, e, w, "upper" + end)
    joint("hand" + end, w, hand, "forearm" + end)
    joint("Fingers" + end, hand, hand - Z * 0.104, "hand" + end)
    joint("Tasset" + end, top + Z * 0.109, top - Z * 0.284, "pelvis")
for name, (old, a, p) in hinges.items():
    joint(name + ".hinge", a, p, "chest")
    joint(name + ".leaf", p, p + Z * 0.231, name + ".hinge")
for i in range(6):
    a = arms[".L"][3]
    joint("Memory." + str(i), a, a + Z * 0.052, "hand.L")
bpy.ops.object.mode_set(mode="OBJECT")

art, black, steel, ivory, glass, gold, trim = list(body.data.materials)
gold.metallic = 0.84
gold.roughness = 0.31
ivory.roughness = 0.297
steel.metallic = 0.8
glass.roughness = 0.17
enamel = material("Fired nacre", (0.659, 0.583, 0.481))
enamel.roughness = 0.27
leaf = material("Leaf gold", (0.603, 0.367, 0.119))
leaf.roughness = 0.26
leaf.metallic = 0.821

pearl = material("Confession", (0.948, 0.662, 0.334))
pearl.use_nodes = True
bsdf = pearl.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Emission Color"].default_value = (1, 0.656, 0.211, 1)
bsdf.inputs["Emission Strength"].default_value = 2.52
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


def painted(fn, n, k, coords):
    # Source painting coordinates in a 700 by 1050 reference frame.
    o = b.grid("Devotional plate", fn, n, k, art)

    def xy(i):
        x, y = coords((i % (n + 1)) / n, (i // (n + 1)) / k)
        return x / 700, 1 - y / 1050

    uv(o, xy)


def lerp(rows, v):
    x = min(1, max(0, v)) * (len(rows) - 1)
    i = min(len(rows) - 2, int(x))
    return tuple(a + (c - a) * (x - i) for a, c in zip(rows[i], rows[i + 1]))


# A second inlaid lancet traces the actual reverse of each authored leaf.
# Sample the curved shell, not a projection through the opposite window.
mesh = body.data
for name, (old, a, p) in hinges.items():
    s = 1 if p.x > 0 else -1
    b.bone = name + ".hinge"
    d = (p - a).normalized()
    x = d.cross(Z).normalized()
    y = x.cross(d)
    tube(lambda t: a.lerp(p, t), 0.031, black)
    for h in [0, 0.22, 0.46, 0.76, 0.903]:
        ring(a.lerp(p, h), x * 0.034, y * 0.034, 0.0067, leaf, 22)
    orb(a, X * 0.061, Y * 0.052, Z * 0.058, steel)
    ring(a + Y * 0.038, X * 0.047, Z * 0.047, 0.008, leaf)
    b.bone = name + ".leaf"
    idx = body.vertex_groups[b.bone].index
    ids = {v.index for v in mesh.vertices if any(g.group == idx for g in v.groups)}
    faces = [
        tuple(f.vertices)
        for f in mesh.polygons
        if f.material_index == 1 and f.vertices[0] in ids
    ]
    cloud = [mesh.vertices[k].co.copy() for f in faces for k in f]
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices], faces)
    for direction in (1, -1):
        length = max((q.z - p.z) * direction for q in cloud)
        # Fit each half individually. The lower tips are much longer.
        path = []
        for j in range(29):
            t = j / 28
            z = p.z + direction * (0.094 + (length - 0.181) * t)
            band = [q.x for q in cloud if abs(q.z - z) < 0.036]
            if not band:
                continue
            mid = (min(band) + max(band)) * 0.5
            width = (max(band) - min(band)) * 0.306 * (0.35 + 0.65 * sin(pi * t) ** 0.4)

            def cast(x):
                hit = tree.ray_cast(V((x, 1, z)), -Y)[0]
                return hit + Y * 0.003 if hit is not None else None

            pts = [cast(mid + width * (k / 4 - 1)) for k in range(9)]
            if all(pt is not None for pt in pts):
                path.append(pts)
        if len(path) < 3:
            continue

        def pane(u, v):
            w = v * (len(path) - 1)
            i = min(int(w), len(path) - 2)
            k = round(u * 8)
            return path[i][k].lerp(path[i + 1][k], w - i)

        b.grid("Votive glass", pane, 8, len(path) - 1, glass)
        for edge in (0, 1):
            tube(lambda t: pane(edge, t), 0.0043, leaf, len(path) - 1)
        for end in (0, 1):
            tube(lambda t: pane(t, end), 0.0038, gold, 8)
        tube(lambda t: pane(0.5, t), 0.0019, trim, len(path) - 1)
        for t in [0.048, 0.949]:
            center = pane(0.5, t)
            orb(center, X * 0.011, Y * 0.009, Z * 0.03, gold, 10)
            bead(center + Y * 0.009, 0.006, pearl)
    orb(p + Y * 0.031, X * 0.057, Y * 0.035, Z * 0.057, gold)
    ring(p + Y * 0.062, X * 0.036, Z * 0.036, 0.007, leaf)
    bead(p + Y * 0.067, 0.019, black)
    bead(p + Y * 0.083, 0.008, pearl)
# Fluted cuirass from hips to collar. Map the breastplate onto the forward
# arc only, with its own articulated spine and enamel inlays behind.
b.bone = "spine"
profile = [
    (1.064, 0.046, 0.057),
    (1.132, 0.144, 0.129),
    (1.219, 0.18, 0.14),
    (1.286, 0.154, 0.126),
    (1.378, 0.124, 0.113),
    (1.473, 0.119, 0.113),
    (1.548, 0.146, 0.136),
    (1.659, 0.187, 0.162),
    (1.738, 0.199, 0.157),
    (1.79, 0.201, 0.132),
    (1.843, 0.171, 0.108),
    (1.885, 0.113, 0.082),
    (1.917, 0.072, 0.069),
]


def corset(a, v):
    z, w, r = lerp(profile, v)
    q = 0.008 * cos(12 * a) * sin(pi * v) ** 2
    swell = (
        0.028
        * exp(-(((z - 1.694) / 0.064) ** 2))
        * exp(-(((abs(a) - 0.469) / 0.32) ** 2))
    )
    return V(((w + q) * sin(a), -(r + q + swell) * cos(a), z))


def bodice(u, v):
    return corset(pi * (u - 0.5), v)


def map_plate(u, v):
    p = bodice(u, v)
    return 356 + 139 * p.x, 1008 - 369 * p.z


painted(bodice, 58, 47, map_plate)
b.grid("Cruciform back", lambda u, v: corset(pi * (0.5 + u), v), 52, 46, ivory)
orb(hip, X * 0.181, Y * 0.142, Z * 0.124, steel)
for s in [-1, 1]:
    for k in range(4):

        def groove(t):
            a = 0.144 + 0.241 * k + (0.48 - 0.088 * k) * sin(pi * t)
            return corset(s * a, 0.097 + 0.794 * t) - Y * 0.002

        tube(groove, 0.0036 if k % 2 else 0.0023, gold if k % 2 else leaf, 38)
    for k in range(6):

        def rib(t, v):
            a = pi + s * (0.114 + 0.948 * t)
            return corset(a, 0.272 + k * 0.097 + 0.079 * v - 0.061 * sin(pi * t)) + V(
                (sin(a), -cos(a), 0)
            ) * (0.009 + 0.023 * sin(pi * v))

        b.grid("Overlapping rib", rib, 21, 8, enamel)
        tube(lambda t: rib(t, 0.035), 0.005, gold, 23)
        bead(rib(0.17, 0.5), 0.008, leaf)
    for k in range(3):
        tube(
            lambda t: corset(s * (1.237 + 0.17 * k), 0.268 + 0.509 * t) + s * X * 0.006,
            0.0061,
            black if k == 1 else gold,
            28,
        )
tube(lambda t: corset(0, t) - Y * 0.003, 0.004, leaf, 39)
tube(lambda t: corset(pi, t) + Y * 0.021, 0.034, black, 37)
for k in range(12):
    p = corset(pi, 0.128 + 0.066 * k) + Y * 0.043
    orb(p, X * 0.038, Y * 0.024, Z * 0.022, gold if k % 3 else leaf)
    bead(p + Y * 0.019, 0.009, glass)
b.bone = "chest"
orb(neck - Z * 0.024, X * 0.094, Y * 0.092, Z * 0.104, black)
for h in [-0.064, -0.032, 0, 0.032]:
    ring(neck + Z * h, X * 0.096, Y * 0.092, 0.009, gold)
for s in (-1, 1):
    for i in range(3):
        start = V((0, 0.181, 1.636 + 0.074 * i))
        end = hinges["wing" + side(s) + "." + str(i + 1)][1]
        tube(lambda t: start.lerp(end, t) + Y * 0.035 * sin(pi * t), 0.019, steel)
        tube(
            lambda t: start.lerp(end, t) + Y * (0.035 * sin(pi * t) + 0.019),
            0.0057,
            leaf,
        )

# Closed porcelain veil. The under-mask relief is deliberately faint in
# keeping with the blind, smooth front of the original concept.
b.bone = "Head"
orb(head, X * 0.092, Y * 0.096, Z * 0.124, ivory, 30)


def veil(u, v):
    a = tau * u
    z, w, r = lerp(
        [
            (2.26, 0.003, 0.004),
            (2.238, 0.055, 0.058),
            (2.196, 0.087, 0.091),
            (2.118, 0.098, 0.107),
            (2.019, 0.109, 0.125),
            (1.939, 0.132, 0.136),
            (1.835, 0.165, 0.164),
            (1.762, 0.181, 0.185),
        ],
        v,
    )
    d = min(a, tau - a)
    flutes = (0.003 + 0.012 * v**4) * cos(14 * a + 0.41 * sin(5 * v)) * ease(v / 0.39)
    brow = 0.009 * exp(
        -(((d - 0.384) / 0.27) ** 2) - ((z - 2.161) / 0.014) ** 2
    ) - 0.008 * exp(-(((d - 0.384) / 0.22) ** 2) - ((z - 2.143) / 0.011) ** 2)
    nose = 0.019 * exp(-((d / 0.191) ** 2) - ((z - 2.118) / 0.034) ** 2) + 0.003 * exp(
        -((d / 0.227) ** 2) - ((z - 2.081) / 0.007) ** 2
    )
    return V(
        (
            (w + flutes) * sin(a),
            -0.042
            - (r + flutes + nose + brow + 0.012 * v**5 * max(0, cos(a)) ** 4) * cos(a),
            z
            + 0.013 * v**4 * cos(8 * a)
            + 0.044 * v**5 * sin(a) ** 2
            - 0.061 * v**5 * max(0, cos(a)) ** 3,
        )
    )


b.bone = "Veil"
b.grid("Folded veil", veil, 111, 51, enamel)
for k in [0.143, 0.257, 0.341, 0.5, 0.659, 0.743, 0.857]:
    tube(
        lambda t: veil(k, t),
        0.0036 if k not in (0, 0.5) else 0.0021,
        leaf if k in (0.143, 0.857) else gold,
        44,
    )
for v in (0.988, 0.959):
    tube(lambda t: veil(t, v), 0.004 if v > 0.97 else 0.002, gold, 104)
b.bone = "Head"
for s in [-1, 1]:

    def coronet(t):
        a = 0.273 * t * s
        return veil(a, 0.016 + 0.292 * t) + Z * 0.002 - Y * 0.004 * cos(a * tau)

    tube(coronet, 0.0073, leaf, 34)
    for i in range(4):
        bead(coronet(0.679 + i * 0.096), 0.009, gold)
    p = head + s * X * 0.099 + Z * 0.026
    orb(p, X * 0.019, Y * 0.047, Z * 0.047, gold)
    ring(p + s * X * 0.017, Y * 0.027, Z * 0.027, 0.005, leaf)
    bead(p + s * X * 0.021, 0.014, glass)
    for i in range(3):
        tube(
            lambda t: veil(s * (0.197 + 0.032 * i), 0.263 + 0.341 * t) + s * X * 0.011,
            0.0033,
            leaf,
            18,
        )
bead(V((0, -0.046, 2.26)), 0.011, gold)

# The face is meant to stay unreadable. The lower pleat lengthens
# in front of the shoulders and carries a double row of couched thread.
b.bone = "Veil"
for s in (-1, 1):

    def edging(t):
        a = s * (0.109 - 0.037 * sin(pi * t))
        return veil(a, 0.26 + 0.713 * t) - Y * 0.0021

    tube(edging, lambda t: 0.0007 + 0.00094 * sin(pi * t), leaf, 61)
    for j in range(3):
        v = 0.91 + j * 0.014
        tube(
            lambda t: veil(s * (0.014 + 0.072 * t), v - 0.006 * sin(t * pi))
            - Y * 0.0017,
            0.00072,
            leaf,
            29,
        )
    bead(edging(0.937), 0.0037, leaf)

# A fitted ivory breast piece ends in a gold lancet. Only the lower
# point follows the orphrey, so the opening stays well inside the hips.
b.bone = "Votive"


def escutcheon(u, v):
    z, r, d = lerp(
        [
            (1.761, 0.079, 0.191),
            (1.694, 0.108, 0.202),
            (1.629, 0.096, 0.189),
            (1.548, 0.072, 0.159),
            (1.462, 0.055, 0.148),
            (1.368, 0.063, 0.191),
            (1.295, 0.074, 0.247),
            (1.216, 0.053, 0.274),
            (1.142, 0.022, 0.299),
            (1.071, 0.002, 0.307),
        ],
        v,
    )
    x = u * 2 - 1
    return V(
        (
            x * r,
            -d + 0.007 * x * x - 0.004 * cos(pi * x * 3) * sin(pi * v) ** 2,
            z + 0.033 * (x * x) * sin(pi * v),
        )
    )


b.grid("Votive", lambda u, v: escutcheon(1 - u, v), 52, 73, enamel)
for s in (-1, 1):
    for offset in (0.989, 0.859):
        tube(
            lambda t: escutcheon(0.5 + s * offset * 0.5, t) - Y * 0.002,
            0.0037 if offset > 0.9 else 0.00153,
            gold if offset > 0.9 else leaf,
            74,
        )
    for i in range(3):

        def petal(t):
            x = (0.16 + 0.121 * i) * sin(pi * t) ** 0.77
            return escutcheon(0.5 + s * x, 0.075 + 0.189 * t - 0.032 * i) - Y * 0.004

        tube(petal, lambda t: 0.0016 + 0.0017 * sin(t * pi), leaf, 24)
    for i in range(4):
        tube(
            lambda t: escutcheon(
                0.5 + s * 0.259 * sin(pi * t), 0.598 + 0.065 * i + 0.104 * t
            )
            - Y * 0.0037,
            0.00179,
            leaf,
            18,
        )
tube(lambda t: escutcheon(0.5, t) - Y * 0.004, 0.00278, gold, 71)
for v in (0.19, 0.267, 0.596, 0.823, 0.944):
    p = escutcheon(0.5, v) - Y * 0.008
    orb(p, 0.008 * X, 0.006 * Y, 0.014 * Z, leaf)
    bead(p - 0.006 * Y, 0.004, glass)

# Long ivory stole. Scalloped inlay tracks the changing width all the
# way down to the ankle point. Turn both long edges under on the reverse.
b.bone = "Orphrey"


def tabard(u, v):
    w = (0.081 - 0.038 * v) * (1 - ease((v - 0.821) / 0.179)) + 0.0014
    x = 2 * u - 1
    return V(
        (
            x * w,
            -0.215 - 0.091 * sin(pi * v * 0.831) + 0.006 * cos(4 * pi * u),
            1.292 - 1.077 * v + 0.017 * (1 - v) * abs(x),
        )
    )


b.grid("Long fall", lambda t, v: tabard(1 - t, v), 44, 78, enamel)
for s in (-1, 1):
    u = 0.5 + s * 0.5

    def turn(t, v):
        return tabard(u, t) + Y * 0.011 * v - X * 0.002 * s * v

    b.grid("Folded edge", turn, 58, 4, ivory)
    tube(lambda t: turn(t, 0.34), 0.0045, gold, 71)
    tube(lambda t: tabard(0.5 + 0.407 * s, t * 0.963) - Y * 0.002, 0.0021, leaf, 69)
    tube(lambda t: tabard(0.5 + 0.206 * s, t * 0.925) - Y * 0.002, 0.00149, leaf, 69)
    for j in range(12):

        def tendril(t):
            v = 0.59 + 0.024 * j + 0.034 * t
            return tabard(0.5 + s * (0.212 + 0.163 * sin(t * pi)), v) - Y * 0.0023

        tube(tendril, 0.00123, leaf, 13)
    for i in range(3):
        tube(
            lambda t: tabard(
                0.5 + s * (0.081 + 0.101 * i) * sin(t * pi),
                0.738 + 0.195 * t - 0.039 * i,
            )
            - Y * 0.004,
            lambda t: 0.00131 + 0.00141 * sin(pi * t),
            gold,
            31,
        )
for i in range(5):
    p = tabard(0.5, 0.77 + 0.036 * i) - Y * 0.005
    orb(p, X * 0.006, Y * 0.0041, Z * 0.011, leaf)
tube(lambda t: tabard(0.5, t) - Y * 0.003, 0.00225, leaf, 73)
# A folded gold selvage runs behind the top point. The thread loops
# project from the inner pair of rails like the tracery in the wings.
tube(lambda t: tabard(t, 0) - Y * 0.002, 0.00277, gold, 41)
b.bone = "Veil"
for s in (-1, 1):
    for j in range(8):

        def lace(t):
            u = s * (0.012 + (j + t) * 0.0093)
            return veil(u, 0.89 + 0.013 * sin(pi * t)) - Y * 0.002

        tube(lace, 0.0011, leaf, 12)


# Paired segments carry a black articulation, shaped ivory casing, and
# raised borders. All radial profiles have genuine inner and outer depth.
def shell(a, c, widths, bias=0):
    axis = (c - a).normalized()
    across = axis.cross(-Y).normalized()
    forward = axis.cross(across).normalized()

    def point(u, v):
        theta = u * tau
        r = lerp([(x,) for x in widths], v)[0]
        return (
            a.lerp(c, v)
            + (across * sin(theta) + forward * cos(theta))
            * (r + 0.0023 * cos(theta * 7))
            + axis * (bias * v**4 * cos(theta))
        )

    tube(lambda t: a.lerp(c, t), min(widths) * 0.83, black, 12)
    b.grid("Limb casing", point, 42, 25, enamel)
    for v in (0.019, 0.096, 0.932, 0.992):
        tube(lambda t: point(t, v), 0.004 if v in (0.019, 0.992) else 0.0027, gold, 42)
    for u in (0.083, 0.292, 0.5, 0.708, 0.917):
        tube(
            lambda t: point(u + 0.032 * sin(pi * t), t),
            0.0028,
            leaf if u == 0.5 else gold,
            22,
        )
    for v, p in ((0, a), (1, c)):
        b.grid("Rim return", lambda t, f: point(t, v).lerp(p, f), 42, 4, steel)
    return point


def coupling(p, r):
    bead(p, r, black)
    for s in (-1, 1):
        ring(
            p + s * X * (0.796 * r), Y * (0.643 * r), Z * (0.643 * r), 0.0052, leaf, 21
        )
        orb(
            p + s * X * (0.904 * r),
            X * (0.165 * r),
            Y * (0.39 * r),
            Z * (0.39 * r),
            steel,
        )
        bead(p + s * X * r, r * 0.173, gold)
    ring(p - Y * 0.81 * r, X * r * 0.582, Z * r * 0.582, 0.005, gold)


for s in (-1, 1):
    end = side(s)
    a, e, w, h = arms[end]
    b.bone = "upper" + end
    coupling(a, 0.093)
    shell(
        a.lerp(e, 0.078), a.lerp(e, 0.891), [0.077, 0.079, 0.067, 0.054, 0.049], 0.008
    )
    for k in range(2):

        def pauldron(u, v):
            t = tau * u
            r = (0.021 + 0.096 * sin(pi * v * 0.524)) * (1 - 0.096 * k)
            return a + V(
                (
                    s * (0.015 + 0.037 * v + r * sin(t)),
                    r * cos(t),
                    0.093 - 0.081 * k - 0.137 * v - 0.092 * v * v * sin(t),
                )
            )

        b.grid("Shoulder guard", pauldron, 52, 17, enamel if not k else ivory)
        for v in (0.075, 0.171, 0.933, 1):
            tube(lambda t: pauldron(t, v), 0.0048 if v == 1 else 0.0032, gold, 52)
        for j in range(5):
            tube(
                lambda t: pauldron(
                    0.071 + 0.083 * j + 0.037 * sin(4 * t + j), 0.139 + 0.803 * t
                ),
                0.003,
                gold,
            )
        bead(pauldron(0.372, 0.548), 0.012, leaf)
    b.bone = "forearm" + end
    coupling(e, 0.061)
    cap = shell(
        e.lerp(w, 0.102), e.lerp(w, 0.938), [0.063, 0.078, 0.059, 0.041, 0.038], -0.021
    )
    for k in range(2):
        tube(
            lambda t: cap(
                0.48 + (0.154 - 0.101 * t) * (1 if k else -1), 0.049 + 0.874 * t
            ),
            0.004,
            gold,
        )
    b.bone = "hand" + end
    coupling(w, 0.039)
    shell(w, h, [0.029, 0.04, 0.044, 0.042], 0.004)
    tube(
        lambda t: w.lerp(h, t) + V((-s * 0.041 * sin(t * 1.8), -0.019, -0.013 * t)),
        0.012,
        ivory,
    )
    b.bone = "Fingers" + end
    for j in range(4):
        base = h + X * (0.021 * (j - 1.5))

        def digit(t):
            return base + V(
                (
                    -s * 0.026 * t * t,
                    -0.014 * sin(pi * t) + 0.017 * t * t,
                    -(0.107 - 0.011 * abs(j - 1.23)) * t,
                )
            )

        for k in range(3):
            x0 = digit(k / 3)
            x1 = digit((k + 1) / 3)
            tube(
                lambda t: x0.lerp(x1, t),
                lambda t: (0.0091 - 0.0016 * k) * (1 + 0.11 * sin(pi * t)),
                enamel,
                7,
            )
            bead(x0, 0.0104 - 0.0013 * k, gold)
        bead(digit(1), 0.0066, trim)
    top, knee, ankle = legs[end]
    b.bone = "pelvis"
    for i in range(3):

        def line(t):
            return (
                top.lerp(hip + Z * 0.138, t)
                + Y * (0.081 + 0.026 * i)
                + Z * 0.037 * sin(t * pi)
            )

        tube(line, 0.014, gold if i == 1 else black, 15)
    b.bone = "thigh" + end
    coupling(top, 0.106)
    shell(
        top.lerp(knee, 0.068),
        top.lerp(knee, 0.93),
        [0.093, 0.107, 0.104, 0.089, 0.062],
        -0.026,
    )
    b.bone = "Tasset" + end

    def skirt(u, v):
        t = (u - 0.5) * 3.51
        r = 0.114 + 0.019 * sin(pi * v)
        return top + V(
            (
                s * (r * cos(t) + 0.022 * v),
                r * sin(t),
                0.121 - 0.293 * v - 0.078 * v**3 * cos(t),
            )
        )

    b.grid("Hip fin", skirt, 37, 15, ivory)
    for v in (0.067, 0.937, 1):
        tube(lambda t: skirt(t, v), 0.0051, gold, 36)
    for u in (0, 0.052, 0.5, 0.948, 1):
        tube(lambda t: skirt(u, t), 0.0044, leaf)
    for i in [0, 1]:

        def rim_curve(t):
            return skirt(0.5 + (0.23 + 0.094 * i) * sin(pi * t), t) + X * s * 0.003

        tube(rim_curve, 0.0038, gold, 20)

    # A second falling point bridges the hip fin to the upper leg.
    def point(u, v):
        return top + V(
            (
                s * (0.087 + 0.055 * v + 0.032 * sin(pi * v)),
                (0.127 - 0.113 * v) * (u - 0.5) - 0.079,
                -0.007 - 0.362 * v,
            )
        )

    b.grid("Falling plate", point, 13, 21, enamel)
    for u in [0, 1]:
        tube(lambda t: point(u, t), 0.0043, gold, 25)
    b.bone = "shin" + end
    coupling(knee, 0.074)
    shell(
        knee.lerp(ankle, 0.109),
        knee.lerp(ankle, 0.941),
        [0.066, 0.085, 0.079, 0.059, 0.047],
        -0.023,
    )
    # A tapered knee shield overlaps both ends of the dark flexure.
    for direction in [-1, 1]:

        def scroll(t):
            return (
                knee
                - Y * (0.073 + 0.031 * sin(pi * t))
                + X * direction * 0.039 * sin(t * pi)
                + Z * (0.086 - 0.181 * t)
            )

        tube(scroll, 0.0046, leaf, 17)
    orb(knee - Y * 0.061, X * 0.059, Y * 0.049, Z * 0.099, enamel)
    ring(knee - Y * 0.079, X * 0.054, Z * 0.095, 0.0053, gold)
    b.bone = "foot" + end
    coupling(ankle, 0.058)
    base = ankle - Z * 0.169

    def shoe(u, v):
        z, r, l, d = lerp(
            [
                (0, 0.061, 0.144, -0.073),
                (0.027, 0.066, 0.157, -0.077),
                (0.055, 0.065, 0.146, -0.074),
                (0.084, 0.059, 0.111, -0.05),
                (0.122, 0.052, 0.07, -0.011),
                (0.163, 0.042, 0.054, 0),
            ],
            v,
        )
        t = tau * u
        return base + V((r * sin(t) * (1 - 0.36 * cos(t)), d - l * cos(t), z))

    b.grid("Foot plate", shoe, 41, 18, enamel)
    b.grid("Sole", lambda u, v: shoe(u, 0).lerp(base, v), 41, 4, black)
    for v in (0.069, 0.22, 0.894):
        tube(lambda t: shoe(t, v), 0.0039, gold, 39)
    for u in [0.061, 0.939]:
        tube(lambda t: shoe(u, 0.062 + 0.928 * t), 0.0034, leaf)
# Six sparks of recalled memory. Return each to the outstretched glove
# as its corresponding shrine window folds shut.
for i in range(6):
    b.bone = "Memory." + str(i)
    p = arms[".L"][3]
    orb(p, X * 0.012, Y * 0.012, Z * 0.032, pearl, 10)
    for k in [-1, 1]:
        tube(
            lambda t: p + Z * (t - 0.5) * 0.127 + k * X * 0.024 * sin(t * pi),
            0.003,
            leaf,
            12,
        )
    bead(p + Z * 0.086, 0.006, pearl)
finish(body, rig, None)
# Join before painting weights so every border and gilded thread uses
# exactly the same falloff as the shell beneath it.
vg = body.vertex_groups
stitch = vg["Votive"]
for v in body.data.vertices:
    if not any(g.group == stitch.index for g in v.groups):
        continue
    q = ease((1.41 - v.co.z) / 0.103)
    if q < 1:
        vg["spine"].add([v.index], 1 - q, "REPLACE")
    if q > 0:
        vg["Orphrey"].add([v.index], q, "REPLACE")
vg.remove(stitch)


counts = dict(Idle=116, Move=40, Attack=72, Hit=20, Victory=82, Yield=58)


def solve(a, k, h, d):
    upper = k - a
    lower = h - k
    unit = d.normalized()
    extension = unit * max(0, d.length - upper.length - lower.length + 0.0001)
    d = d - extension
    plane = (upper - unit * upper.dot(unit)).normalized()
    along = (upper.length_squared - lower.length_squared + d.length_squared) / (
        2 * d.length
    )
    p = unit * along + plane * sqrt(max(0, upper.length_squared - along * along))
    return upper.rotation_difference(p), lower.rotation_difference(d - p), extension


def pose(name, t, p, key, beat):
    tick = round(t * counts[name])
    walk = name == "Move"
    gait = sin(p) * walk
    breath = sin(p) * (name == "Idle")
    turn = beat("Idle", 0.156, 0.49, 0.547, 0.901)
    call = beat("Attack", 0.032, 0.31, 0.365, 0.531)
    offer = beat("Attack", 0.275, 0.549, 0.647, 0.936)
    stride = beat("Attack", 0.232, 0.443, 0.704, 0.951)
    take = beat("Attack", 0.552, 0.762, 0.805, 0.977)
    impact = beat("Hit", 0, 0.169, 0.234, 0.71)
    recover = beat("Hit", 0.196, 0.446, 0.586, 0.958)
    open_ = beat("Victory", 0.034, 0.418, 0.549, 0.861)
    prayer = beat("Victory", 0.413, 0.861)
    yield_ = beat("Yield", 0.056, 0.849)
    fold = beat("Yield", 0.242, 0.959)
    center = V((0, 0, 1.567))
    shift = V(
        (
            0.034 * gait - 0.036 * stride + 0.027 * impact,
            0.039 * call - 0.181 * offer + 0.086 * impact,
            0.009 * breath
            - 0.016 * gait**2
            - 0.041 * call
            - 0.051 * offer
            - 0.087 * impact
            - 0.192 * yield_
            + 0.017 * prayer,
        )
    )
    spine = Q(
        Z, 0.072 * gait - 0.162 * call + 0.19 * offer + 0.143 * impact + 0.054 * breath
    ) @ Q(
        X,
        0.012 * breath
        - 0.039 * call
        + 0.142 * offer
        - 0.151 * impact
        + 0.226 * yield_
        - 0.066 * prayer,
    )
    chest = Q(Z, -0.142 * call + 0.092 * offer - 0.13 * take + 0.139 * open_) @ Q(
        X, -0.029 * call + 0.024 * offer + 0.104 * recover + 0.104 * fold
    )
    torso = spine @ chest
    key("pelvis", Q(), shift)
    key("spine", spine)
    key("chest", chest)
    key(
        "Head",
        Q(Z, 0.243 * turn - 0.061 * gait + 0.181 * call - 0.199 * offer - 0.167 * open_)
        @ Q(
            X,
            0.029 * breath
            + 0.174 * call
            - 0.094 * offer
            + 0.155 * take
            - 0.143 * impact
            - 0.136 * open_
            + 0.273 * fold,
        ),
    )
    key(
        "Veil",
        Q(
            X,
            0.021 * breath + 0.03 * gait - 0.096 * offer + 0.074 * take - 0.154 * fold,
        ),
    )
    key(
        "Orphrey",
        Q(
            X,
            -0.029
            - 0.167 * gait * gait
            - 0.148 * stride
            - 0.276 * yield_
            - 0.108 * impact,
        )
        @ Q(Z, 0.082 * breath + 0.217 * offer - 0.231 * call),
    )
    for s in (-1, 1):
        suffix = side(s)
        a, e, w, h = arms[suffix]
        left = s < 0
        lift = offer if left else 0.16 * offer
        draw = take if left else 0.19 * take
        upper = (
            Q(Z, (0.392 * lift if left else 0.046 * lift) + s * 0.123 * prayer)
            @ Q(
                X,
                0.211 * gait * s
                - 0.136 * call
                - 0.783 * lift
                - 0.164 * draw
                + 0.173 * impact
                - 0.192 * open_
                - 0.243 * prayer
                - 0.13 * yield_,
            )
            @ Q(
                Y,
                s
                * (
                    -0.067
                    - 0.031 * breath
                    - 0.286 * call
                    - 0.379 * open_
                    - 0.11 * impact
                    + 0.083 * prayer
                    + 0.062 * fold
                )
                + (0.267 * lift if left else 0),
            )
        )
        fore = Q(
            X,
            -0.041
            - 0.06 * breath
            - 0.097 * gait * s
            - 0.872 * call
            - 0.723 * lift
            - 1.236 * draw
            - 0.349 * recover
            - 0.767 * open_
            - 1.46 * prayer
            - 0.467 * fold,
        ) @ Q(Z, s * (0.26 * call + 0.248 * prayer))
        palm = Q(
            X,
            0.134 * breath
            + 0.28 * call
            - 0.215 * lift
            + 0.627 * draw
            + 0.141 * recover
            + 0.231 * open_,
        ) @ Q(Z, s * (0.239 * lift + 0.334 * prayer))
        key("upper" + suffix, upper)
        key("forearm" + suffix, fore)
        key("hand" + suffix, palm)
        key(
            "Fingers" + suffix,
            Q(
                X,
                0.176
                + 0.579 * call
                - 0.208 * lift
                + 0.961 * draw
                + 0.15 * impact
                + 0.371 * fold,
            ),
        )
        key(
            "Tasset" + suffix,
            Q(
                X,
                0.164 * gait * s
                - 0.14 * stride * (1 if left else 0.056)
                - 0.127 * yield_,
            )
            @ Q(Y, -s * (0.051 + 0.061 * stride + 0.077 * yield_)),
        )
        for i in range(3):
            stem = "wing" + suffix + "." + str(i + 1)
            fan = beat(
                "Attack",
                0.096 + 0.059 * i,
                0.34 + 0.05 * i,
                0.509 + 0.035 * i,
                0.782 + 0.055 * i,
            )
            spread = (
                0.048 * breath
                + 0.086 * gait * s
                + 0.72 * fan
                + 0.447 * impact
                + 0.24 * recover
                + 0.871 * open_
                + 0.121 * prayer
                + 0.093 * yield_
            )
            hinge = Q(Z, -s * (0.024 + 0.225 * spread)) @ Q(
                X, 0.052 * yield_ - 0.064 * impact
            )
            leaf = Q(Y, -s * (0.033 + 0.036 * i + (0.089 + 0.379 * i) * spread)) @ Q(
                X,
                0.022 * gait
                + 0.068 * offer
                - 0.066 * take
                - 0.031 * yield_
                + 0.036 * recover,
            )
            key(stem + ".hinge", hinge)
            key(stem + ".leaf", hinge.inverted() @ leaf)
        start, knee, ankle = legs[suffix]
        advance = stride if left else 0
        foot = (
            ankle
            + Y * (s * 0.163 * cos(p) * walk - 0.234 * advance)
            + Z * (0.086 * max(0, s * gait) ** 2 + 0.306 * advance * (1 - advance))
        )
        top, shin, ext = solve(start, knee, ankle, foot - shift - start)
        key("thigh" + suffix, top, ext)
        key("shin" + suffix, top.inverted() @ shin)
        key("foot" + suffix, shin.inverted())
        if left:
            hand = torso @ upper @ fore @ palm
            origin = (
                hip
                + shift
                + spine @ (center - hip)
                + torso @ (a - center)
                + (torso @ upper) @ (e - a)
                + (torso @ upper @ fore) @ (w - e)
                + hand @ (h - w)
            )
            for i in range(6):
                bone = "Memory." + str(i)
                life = beat(
                    "Attack",
                    0.456 + 0.008 * i,
                    0.558 + 0.008 * i,
                    0.662 + 0.005 * i,
                    0.77 + 0.011 * i,
                )
                gather = beat(
                    "Attack", 0.565 + 0.007 * i, 0.765 + 0.011 * i, 0.88, 0.984
                )
                angle = tau * i / 6 + 3.7 * gather
                target = V(
                    (
                        0.127 * cos(angle),
                        -1.556 + 0.037 * sin(angle * 2),
                        1.393 + 0.166 * sin(angle),
                    )
                )
                delta = (
                    hand.inverted() @ (target - origin) * (1 - gather)
                    if life > 0
                    else V()
                )
                key(bone, hand.inverted() @ Q(X, 0.672 + gather) @ Q(Z, angle), delta)
                ctl = rig.pose.bones[bone]
                ctl.scale = V((1, 1, 1)) * max(0.001, life)
                ctl.keyframe_insert("scale", frame=tick)


bake(rig, tuple(counts.values()), pose)
