"""Glasswood's Razorwing. Run Blender with -- <original.glb> <model.glb>."""

import bpy, bmesh, sys, random
from math import pi, tau, cos, sin, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, X, Y, Z, Q, bake
from portrait import portrait, material
from measured import uv

src, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
rig = bpy.data.objects["Razorwing Moth"]
body = bpy.data.objects["thorax"]
assert len(body.data.vertices) == 47479
nacre = body.data.materials["Native nacre"]
coat = nacre.node_tree.nodes.get("Principled BSDF")
coat.inputs["Roughness"].default_value = 0.523
coat.inputs["Metallic"].default_value = 0.213
coat.inputs["Specular IOR Level"].default_value = 0.243
violet = body.data.materials["Bruised violet glass"]
edge = body.data.materials["Worn shell edge"]
obsidian = body.data.materials["Chipped obsidian"]
sap = body.data.materials["Cooling amber sap"]
iron = body.data.materials["Ironwood fibers"]
ink = material("Onyx", (0.009, 0.005, 0.004))
ink.roughness = 0.197
bronze = material("Tawny patina", (0.161, 0.072, 0.021))
bronze.metallic = 0.57
bronze.roughness = 0.434
soot = material("Cinder pile", (0.026, 0.017, 0.014))
spec = material("Eye glint", (0.967, 0.886, 0.661))
for m, color, strength in (
    (spec, (1, 0.771, 0.442, 1), 1.36),
    (sap, (0.471, 0.106, 0.018, 1), 0.31),
):
    m.use_nodes = True
    n = m.node_tree.nodes.get("Principled BSDF")
    n.inputs["Emission Color"].default_value = color
    n.inputs["Emission Strength"].default_value = strength
b = portrait(rig)
rng = random.Random(1420)


def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def tube(fn, r, m, n=18):
    b.tube("Cord", fn, r if callable(r) else lambda t: r, m, n)


def rod(a, c, r, m, n=7):
    tube(lambda u: a.lerp(c, u), r, m, n)


def ring(p, x, y, r, m, n=32):
    tube(lambda u: p + x * cos(tau * u) + y * sin(tau * u), r, m, n)


def orb(p, r, m, n=16, axes=(X, Y, Z)):
    x, y, z = axes
    return b.grid(
        "Volume",
        lambda t, u: p
        + sin(pi * u) * (x * r[0] * cos(tau * t) + y * r[1] * sin(tau * t))
        + z * r[2] * cos(pi * u),
        n,
        n // 2,
        m,
    )


def cloth(name, fn, n, k, m, pixel):
    obj = b.grid(name, fn, n, k, m)

    def tex(i):
        x, y = pixel((i % (n + 1)) / n, (i // (n + 1)) / k)
        return (x / 539, 1 - y / 810)

    uv(obj, tex)
    return obj


def section(rows, t):
    n = len(rows) - 1
    i = max(0, min(n - 1, int(t * n)))
    a, p, q, c = [rows[max(0, min(n, h))] for h in (i - 1, i, i + 1, i + 2)]
    w = t * n - i
    return [
        y
        + 0.5
        * w
        * (z - x + w * (2 * x - 5 * y + 4 * z - h + w * (3 * y - x - 3 * z + h)))
        for x, y, z, h in zip(a, p, q, c)
    ]


def shaped(rows, u, v):
    y, z, width, height = section(rows, v)
    a = u * tau
    return V((sin(a) * width, y, cos(a) * height + z))


def lathe(p, d, rows, m, n=12):
    d = d.normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def surface(u, v):
        z, r = section(rows, v)
        return p + d * z + r * (x * cos(u * tau) + y * sin(u * tau))

    b.grid("Turned", surface, n, (len(rows) - 1) * 2, m)


def bristle(p, d, r=0.002, m=soot):
    drift = V(tuple(rng.uniform(-0.012, 0.012) for _ in range(3)))
    tube(
        lambda t: p + d * t + drift * sin(t * pi), lambda t: r * (1 - t) + 0.00011, m, 4
    )


def spike(p, d, r, m):
    lathe(
        p,
        d,
        [
            (0, r),
            (0.183 * d.length, r * 0.752),
            (0.677 * d.length, r * 0.242),
            (d.length, 0.00028),
        ],
        m,
        8,
    )


# Keep the glass lattice, both asymmetric sails and all ten finlets.
# Recurve them fore to aft and give the tips inertia beyond the wrist.
sides = (-1, 1)


def wing(s):
    return "wing.L" if s < 0 else "wing.R"


def sweep(p, s):
    x, y, z = p
    v = (z - 0.931) / 1.61
    x += 0.073 + s * (0.027 + 0.036 * v)
    y = 1.36 * (y - s * 0.031) + 0.368 * v + 0.401 * abs(x) - 0.071
    return V((x, y, 1.072 + 1.534 * v - 0.076 * v * v))


m = bmesh.new()
m.from_mesh(body.data)
layer = m.verts.layers.deform.active
discard = []
for s in sides:
    body.vertex_groups.new(name=wing(s) + ".Tip")
for v in m.verts:
    k = max(v[layer].keys(), key=v[layer].get)
    label = body.vertex_groups[k].name
    if label not in ("wing.L", "wing.R"):
        discard.append(v)
        continue
    s = -1 if label == "wing.L" else 1
    v.co = sweep(v.co, s)
    flex = smooth((v.co.z - 1.611) / 0.524)
    v[layer][k] = 1 - flex
    v[layer][body.vertex_groups[label + ".Tip"].index] = flex
bmesh.ops.delete(m, geom=discard, context="VERTS")
m.to_mesh(body.data)
m.free()
root = V((0, 0, 1.114))
head = V((0, -0.214, 1.078))
rump = V((0, 0.182, 1.064))
filaments = {}
legs = {}
bursts = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
bones["head"].name = "Head"


def joint(name, p, q, parent=None):
    j = bones.get(name) or bones.new(name)
    j.use_connect = False
    j.head = p
    j.tail = q
    if parent:
        j.parent = bones[parent]


joint("thorax", root, root + Z * 0.121)
joint("Head", head, head - Y * 0.207 - Z * 0.078, "thorax")
joint("abdomen", rump, rump + Y * 0.271 - Z * 0.072, "thorax")
joint("Pygidium", V((0, 0.453, 0.992)), V((0, 0.864, 0.864)), "abdomen")
for s in sides:
    anchor = V((0.134 * s, -0.044, 1.107))
    spar = V((s * 0.323, 0.393, 1.874))
    joint(wing(s), anchor, spar, "thorax")
    joint(wing(s) + ".Tip", spar, V((s * 0.217, 0.481, 2.438)), wing(s))
    for i in range(3):
        name = f"leg.{i+1+(3 if s>0 else 0)}"
        c = V((s * 0.118, -0.143 + 0.136 * i, 1.031))
        e = V((s * (0.307 + 0.089 * i), [-0.366, -0.032, 0.318][i], 1.012 - 0.034 * i))
        w = V((s * (0.451 + 0.103 * i), [-0.614, -0.17, 0.626][i], 0.678 - 0.068 * i))
        q = V((w.x + s * 0.038, w.y + [-0.024, -0.143, 0.151][i], w.z - 0.239))
        legs[name] = (c, e, w, q, s, i)
        joint(name + ".coxa", c, e, "thorax")
        joint(name + ".tibia", e, w, name + ".coxa")
        joint(name + ".claw", w, q, name + ".tibia")
for i in range(4):
    name = f"filament.{i+1}"

    def curve(t, i=i):
        return V(
            (
                (i - 1.5) * (0.029 + 0.087 * abs(t) ** 1.7)
                - 0.016 * t
                + 0.019 * sin(t * pi + i) * t,
                -0.464 - 0.472 * t + 0.074 * sin(t * 3.84) + 0.041 * cos(i * 7) * t,
                0.951
                - [0.582, 0.719, 0.653, 0.771][i] * t
                + 0.044 * sin(5 * t + i) * t,
            )
        )

    filaments[name] = curve
    joint(name + ".base", curve(0), curve(0.493), "Head")
    joint(name + ".tip", curve(0.493), curve(1), name + ".base")
for i in range(-4, 5):
    name = f"Chip.{i}"
    p = V((i * 0.011, -0.023, 1.218))
    bursts[name] = (i, p)
    joint(name, p, p - Y * 0.091, "thorax")
bpy.ops.object.mode_set(mode="OBJECT")
# The thorax now carries a separate, segmented abdomen instead of
# sharing the frontal plane of the legs.
b.bone = "thorax"
rows = [
    (-0.343, 1.082, 0.036, 0.027),
    (-0.251, 1.092, 0.134, 0.146),
    (-0.118, 1.111, 0.176, 0.211),
    (0.028, 1.127, 0.202, 0.221),
    (0.172, 1.108, 0.194, 0.18),
    (0.249, 1.066, 0.131, 0.127),
    (0.283, 1.054, 0.027, 0.029),
]


def chest(u, v):
    return shaped(rows, u, v)


cloth(
    "Ironwood cuirass",
    chest,
    49,
    31,
    nacre,
    lambda u, v: (233 + 19 * sin(u * tau), 493 - 32 * v - 9 * cos(tau * u)),
)
for s in sides:
    for j in range(5):
        u = (0.033 + j * 0.084) * s
        tube(
            lambda t: chest(u + 0.023 * sin(pi * t) * s, t),
            lambda t: 0.002 + 0.006 * sin(pi * t),
            bronze if j == 1 else iron,
            27,
        )
        for k in range(7):
            p = chest(u + 0.016 * s, 0.24 + 0.084 * k)
            spike(
                p,
                V((s * 0.018, 0.051, 0.046 * cos(u * tau))),
                0.012,
                edge if k % 4 == 0 else iron,
            )

    def socket(u, v):
        p = V((s * 0.131, -0.036, 1.117))
        return p + V(
            (
                s * 0.081 * cos(pi * v / 2),
                0.118 * cos(tau * u) * sin(pi * v / 2),
                0.124 * sin(tau * u) * sin(pi * v / 2),
            )
        )

    cloth(
        "Ribbed wing joint",
        socket,
        28,
        13,
        nacre,
        lambda u, v: (219 + 15 * cos(tau * u), 507 - 21 * v + 12 * sin(tau * u)),
    )
    for k in range(12):
        tube(
            lambda t: socket(k / 12 + 0.074 * t, 0.146 + 0.747 * t),
            lambda t: 0.005 * (1 - t) + 0.0012,
            bronze if k % 3 == 0 else iron,
            11,
        )
    for k in range(5):
        p = socket(0.347 + 0.057 * k, 0.492)
        spike(p, V((s * 0.047, 0.083, 0.077 - k * 0.016)), 0.018, obsidian)
for i in range(167):
    u = i * 0.61803 % 1
    p = chest(u, rng.uniform(0.092, 0.89))
    along = V((sin(u * tau), 0, cos(u * tau)))
    bristle(
        p,
        along * 0.027 + Y * rng.uniform(0.025, 0.082),
        0.0036,
        bronze if i % 9 == 0 else soot,
    )
for i in range(8):
    b.bone = "abdomen" if i < 3 else "Pygidium"
    center = rump + V((0, 0.059 + i * 0.078, -0.018 * i - 0.016 * (i / 7) ** 2))
    r = 0.163 - 0.081 * (i / 7) ** 2

    def segment(u, t):
        a = tau * u
        rad = r * (0.719 + 0.304 * sin(t * pi) ** 0.7 - 0.12 * t)
        return center + V(
            (
                rad * sin(a),
                -0.073 + 0.154 * t + 0.036 * cos(a) ** 2 * t,
                0.894 * rad * cos(a) - 0.017 * t,
            )
        )

    cloth(
        "Fluted tergite",
        segment,
        34,
        13,
        nacre,
        lambda u, v: (
            252 + 15 * sin(tau * u),
            468 + 18 * v + 9 * cos(tau * u) + i % 2 * 7,
        ),
    )
    tube(lambda t: segment(t, 0.651), 0.0047, bronze if i < 3 else iron, 29)
    for s in sides:
        p = segment(0.247 * s, 0.426)
        orb(p, (0.007, 0.019, 0.011), ink, 10)
        ring(p + X * 0.004 * s, Y * 0.021, Z * 0.013, 0.0023, edge, 15)
        for j in range(8):
            u = s * (0.081 + 0.052 * j)
            d = V((sin(tau * u) * 0.029, 0.078, 0.036 * cos(tau * u)))
            spike(segment(u, 0.473), d, 0.014, iron if j % 3 else bronze)
            bristle(segment(u, 0.552), d * 1.45, 0.0028)
orb(center + Y * 0.059, (0.067, 0.078, 0.062), iron)
for i in range(7):
    a = tau * i / 7
    p = center + Y * 0.096 + 0.042 * (X * sin(a) + Z * cos(a))
    spike(p, V((0.021 * sin(a), 0.097, -0.036 + 0.026 * cos(a))), 0.018, obsidian)
# Bordered compound eyes. Each ommatidium stands proud of its dark
# corneal bed, with a reflection following the direction of the facet.
b.bone = "Head"
skull = [
    (-0.496, 0.964, 0, 0),
    (-0.457, 0.994, 0.087, 0.076),
    (-0.381, 1.042, 0.141, 0.136),
    (-0.303, 1.065, 0.137, 0.146),
    (-0.237, 1.073, 0.109, 0.104),
    (-0.195, 1.072, 0.029, 0.036),
]


def face(u, v):
    p = shaped(skull, u, v)
    p.x *= 1 - 0.077 * exp(
        -(((p.y + 0.395) / 0.043) ** 2) - ((p.z - 1.048) / 0.04) ** 2
    )
    p.z += 0.021 * max(0, cos(tau * u)) ** 25 * sin(pi * v)
    return p


cloth(
    "Crown",
    face,
    56,
    26,
    nacre,
    lambda u, v: (201 + 19 * sin(tau * u), 532 - 37 * v - 8 * cos(tau * u)),
)
for s in sides:
    for i in range(5):
        tube(
            lambda t: face(
                (0.014 + 0.084 * i + 0.03 * sin(t * 5)) * s, 0.018 + 0.89 * t
            ),
            lambda t: 0.003 + 0.003 * sin(pi * t),
            bronze if i % 2 == 0 else iron,
            29,
        )
    c = V((s * 0.103, -0.399, 1.042))
    n = V((s * 0.642, -0.766, 0.074)).normalized()
    x = Z.cross(n).normalized()
    y = n.cross(x)
    axes = (x, y, n)
    orb(c, (0.07, 0.081, 0.037), obsidian, 26, axes)
    ring(c + n * 0.023, x * 0.061, y * 0.071, 0.007, bronze)
    orb(c + n * 0.022, (0.059, 0.068, 0.036), ink, 26, axes)
    for j in range(73):
        a = j * 0.618033 * tau
        r = ((j + 0.23) / 73) ** 0.5 * 0.967
        h = (1 - r * r) ** 0.5
        v = n * h + (x * cos(a) + y * sin(a)) * r
        p = c + n * (0.023 + 0.035 * h) + r * (x * 0.058 * cos(a) + y * 0.066 * sin(a))
        d = v.cross(y).normalized()
        orb(
            p,
            (0.007, 0.007, 0.0038),
            bronze if j % 12 == 1 else (violet if j % 7 == 5 else ink),
            6,
            (d, v.cross(d), v),
        )
    orb(c + n * 0.059 + y * 0.024 - x * 0.014, (0.007, 0.005, 0.004), spec, 10, axes)
    orb(c + n * 0.061 + y * 0.012 - x * 0.002, (0.0025, 0.0025, 0.002), edge, 9, axes)
    for i in range(24):
        p = face(s * (0.07 + 0.216 * i / 23), 0.648 + 0.146 * rng.random())
        bristle(
            p,
            V((0.027 * s, 0.041, 0.084 - i * 0.0024)),
            0.0044,
            bronze if i % 4 == 0 else soot,
        )
    for i in range(9):
        p = face(s * (0.071 + 0.038 * i), 0.172)
        bristle(p, V((0.012 * s, -0.051, -0.058)), 0.0026, iron)

    def prong(t):
        return V(
            (
                s * (0.057 + 0.044 * t),
                -0.361 + 0.18 * t,
                1.147 + 0.203 * t + 0.018 * sin(pi * t),
            )
        )

    tube(prong, lambda t: 0.019 * (1 - t) + 0.0003, obsidian)
    tube(
        lambda t: prong(t) - Y * 0.015 * (1 - t),
        lambda t: 0.0026 * (1 - t) + 0.0002,
        bronze,
    )
for name, curve in filaments.items():
    for j, (lo, hi) in enumerate(((0, 0.493), (0.493, 1))):
        b.bone = name + (".base" if j == 0 else ".tip")

        def line(t):
            return curve(lo + (hi - lo) * t)

        r = 0.012 if j == 0 else 0.009
        tube(line, lambda t: r - 0.003 * t, obsidian, 24)
        tube(lambda t: line(t) - Y * (r - 0.003 * t), 0.0016, bronze, 24)
        orb(line(0), (r, r, r), iron, 10)
    lathe(
        curve(1),
        (curve(1) - curve(0.959)),
        [
            (-0.032, 0.004),
            (0, 0.013),
            (0.018, 0.024),
            (0.04, 0.022),
            (0.052, 0.012),
            (0.058, 0),
        ],
        sap,
        14,
    )
    orb(curve(1) + V((-0.009, -0.017, -0.019)), (0.0029, 0.0027, 0.0056), spec, 9)
# The three pairs of hooked feet bracket the thorax both fore and aft.
for name, (a, e, w, q, s, i) in legs.items():
    for j, (p, end, r) in enumerate(((a, e, 0.034), (e, w, 0.022), (w, q, 0.015))):
        b.bone = name + (".coxa", ".tibia", ".claw")[j]
        d = (end - p).normalized()
        x = d.cross(Z).normalized()
        y = x.cross(d)

        def path(t):
            return (
                p.lerp(end, t) + Y * 0.024 * sin(t * pi) + X * 0.017 * s * sin(pi * t)
            )

        def limb(u, t):
            h = r * (0.816 + 0.167 * sin(pi * t) - 0.321 * t)
            return path(t) + h * (x * cos(tau * u) + y * sin(tau * u))

        cloth(
            "Barbed chitin",
            limb,
            15,
            18,
            nacre,
            lambda u, t: (287 + 7 * cos(u * tau) + 35 * t, 508 + 57 * t),
        )
        orb(p, (r, r, r), iron, 13)
        tube(lambda t: limb(0.021, t), 0.0026, bronze, 16)
        for k in range(6):
            t = 0.072 + 0.137 * k
            side = 1 if k % 2 else -1
            spike(
                limb(0.165 * side, t),
                x * 0.019 * side + y * 0.016 + d * 0.027,
                0.008,
                edge if k % 3 == 1 else iron,
            )
            if j == 2 or k % 3 == 0:
                tube(lambda u: limb(u, t), 0.0029, iron, 13)
    tube(
        lambda t: q + V((-s * 0.053 * t * t, -0.056 * t, -0.107 * t)),
        lambda t: 0.011 * (1 - t) + 0.00024,
        obsidian,
        16,
    )
# Nine distinct pieces of cooling glass. Their controls shrink inside
# the thorax outside the cast, leaving the other five actions clear.
gleam = material("Shard light", (0.641, 0.416, 0.221))
gleam.use_nodes = True
m = gleam.node_tree.nodes.get("Principled BSDF")
m.inputs["Emission Color"].default_value = (1, 0.372, 0.086, 1)
m.inputs["Emission Strength"].default_value = 2.1
for name, (i, p) in bursts.items():
    b.bone = name
    d = V((0.084 * i, -1, -0.18)).normalized()
    tri = [
        p + d * 0.113,
        p - X * 0.024 - d * 0.096,
        p + Z * 0.024 - d * 0.031,
        p + X * 0.036 - d * 0.089,
        p - Z * 0.019 - d * 0.056,
    ]
    mesh = bpy.data.meshes.new("Spall")
    mesh.from_pydata(
        tri, [], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (4, 3, 2, 1)]
    )
    mesh.materials.append(violet)
    obj = bpy.data.objects.new("Spall", mesh)
    bpy.context.collection.objects.link(obj)
    obj.vertex_groups.new(name=name).add(list(range(5)), 1, "REPLACE")
    obj.parent = rig
    obj.modifiers.new("Shard", "ARMATURE").object = rig
    for poly in obj.data.polygons:
        poly.use_smooth = False
    for j in [1, 3]:
        rod(tri[0], tri[j], 0.0026, gleam)
    rod(tri[1], tri[2], 0.0027, edge)
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.name = "Cinder sail"
counts = dict(Idle=72, Move=24, Attack=64, Hit=18, Victory=60, Yield=48)


def pose(name, t, p, key, beat):
    def atk(a, b, c, d):
        return beat("Attack", a / 64, b / 64, c / 64, d / 64)

    idle = name == "Idle"
    walk = name == "Move"
    hover = sin(p) * idle
    glide = sin(p) * walk
    ring = atk(7, 21, 24, 31)
    wind = atk(0, 7, 10, 20)
    cast = atk(24, 31, 34, 43)
    recoil = atk(33, 39, 42, 55)
    settle = atk(42, 50, 52, 64)
    hit = beat("Hit", 0, 0.172, 0.202, 0.569)
    stun = beat("Hit", 0.167, 0.56, 0.631, 1)
    show = beat("Victory", 0.039, 0.536)
    thrill = sin(4 * p) * beat("Victory", 0.318, 0.523, 0.812, 1)
    tired = beat("Yield", 0.04, 0.628)
    droop = beat("Yield", 0.379, 0.997)
    phase = 3 * p if walk else 5 * p
    active = idle or walk
    flap = (1 - cos(phase)) * 0.5 * active
    shift = V(
        (
            0.035 * hover
            + 0.033 * glide
            - 0.063 * hit
            + 0.092 * stun
            - 0.043 * show
            + 0.069 * droop,
            0.044 * hover
            + 0.022 * glide
            + 0.068 * ring
            - 0.196 * cast
            + 0.114 * recoil
            + 0.116 * hit
            + 0.067 * tired,
            0.062 * hover
            + 0.041 * sin(phase) * active
            + 0.096 * walk * sin(p * 0.5) ** 2
            + 0.117 * ring
            + 0.127 * cast
            - 0.011 * recoil
            + 0.068 * hit
            - 0.073 * stun
            + 0.189 * show
            + 0.031 * thrill
            - 0.046 * tired,
        )
    )
    angle = (
        0.041 * hover
        + 0.031 * glide
        + 0.112 * walk * sin(0.5 * p) ** 2
        - 0.096 * ring
        + 0.079 * cast
        - 0.153 * recoil
        - 0.183 * hit
        + 0.077 * stun
        - 0.111 * show
        + 0.179 * tired
    )
    yaw = (
        0.111 * hover
        - 0.089 * glide
        + 0.091 * wind
        - 0.228 * hit
        + 0.326 * stun
        - 0.292 * show
        + 0.131 * thrill
        + 0.259 * droop
    )
    bank = (
        0.059 * hover
        + 0.118 * glide
        - 0.127 * wind
        + 0.137 * recoil
        + 0.41 * hit
        - 0.193 * stun
        + 0.096 * show
        + 0.166 * tired
    )
    spin = Q(Z, yaw) @ Q(X, angle) @ Q(Y, bank)
    key("thorax", spin, shift)
    look = Q(
        Z,
        0.172 * hover
        + 0.068 * glide
        - 0.094 * ring
        + 0.155 * wind
        + 0.226 * hit
        - 0.146 * show
        - 0.153 * tired,
    ) @ Q(
        X,
        0.052 * hover
        - 0.078 * glide
        - 0.222 * ring
        + 0.041 * cast
        + 0.112 * recoil
        + 0.189 * hit
        - 0.101 * show
        + 0.123 * thrill
        + 0.196 * droop,
    )
    key("Head", look)
    key(
        "abdomen",
        Q(
            X,
            0.109 * hover
            + 0.16 * glide
            - 0.162 * wind
            - 0.211 * ring
            + 0.338 * cast
            - 0.316 * recoil
            - 0.213 * hit
            + 0.183 * show
            - 0.147 * tired,
        )
        @ Q(Z, 0.121 * hover - 0.119 * glide + 0.167 * stun + 0.212 * tired),
    )
    key(
        "Pygidium",
        Q(
            X,
            0.118 * sin(p - 0.712) * active
            - 0.161 * ring
            + 0.315 * cast
            - 0.152 * stun
            + 0.163 * thrill
            - 0.321 * droop,
        ),
    )
    for s in sides:
        # The inner ridges touch before the wrists roll apart. Elastic
        # lag reverses direction at each end of the flight stroke.
        spread = (
            (1.143 + 0.274 * walk) * flap
            + 0.876 * wind
            - 0.053 * ring
            + 1.359 * cast
            + 0.463 * recoil
            + 0.881 * settle
            + (0.901 + s * 0.242) * hit
            + 0.237 * stun
            + 0.873 * show
            + 0.336 * thrill
            + 0.634 * tired
            + 0.274 * droop
        )
        rake = (
            0.158 * sin(phase) * active
            + 0.112 * walk * flap
            + 0.119 * wind
            - 0.061 * ring
            + 0.304 * cast
            - 0.139 * recoil
            + 0.245 * hit
            + 0.171 * show
            - 0.147 * tired
        )
        key(
            wing(s),
            Q(Y, s * spread)
            @ Q(X, rake)
            @ Q(Z, s * (0.115 * flap + 0.244 * cast - 0.135 * recoil + 0.327 * droop)),
        )
        key(
            wing(s) + ".Tip",
            Q(
                Y,
                s
                * (
                    -0.118 * sin(phase) * active
                    + 0.081 * flap
                    - 0.129 * wind
                    - 0.165 * cast
                    + 0.231 * recoil
                    + 0.239 * hit
                    + 0.149 * thrill
                    - 0.16 * tired
                ),
            )
            @ Q(
                X,
                -0.089 * flap
                + 0.169 * wind
                - 0.261 * cast
                + 0.276 * stun
                + 0.129 * show
                - 0.275 * droop,
            ),
        )
    for label, (a, e, w, q, s, i) in legs.items():
        wave = sin(p + 0.81 * i + s * 0.46) * active
        key(
            label + ".coxa",
            Q(
                Z,
                s
                * (
                    0.116 * wave
                    - 0.164 * ring
                    + 0.167 * cast
                    + 0.217 * hit
                    + 0.208 * show
                    - 0.203 * tired
                ),
            )
            @ Q(
                X,
                0.114 * wave
                + 0.055 * flap
                + 0.216 * ring
                - 0.236 * cast
                + 0.157 * recoil
                + 0.189 * hit
                - 0.147 * show
                + 0.172 * droop,
            ),
        )
        key(
            label + ".tibia",
            Q(
                Y,
                s
                * (
                    0.146 * wave
                    + 0.352 * ring
                    - 0.347 * cast
                    + 0.388 * hit
                    - 0.245 * show
                    + 0.472 * tired
                ),
            ),
        )
        key(
            label + ".claw",
            Q(
                X,
                0.216 * wave
                - 0.214 * ring
                + 0.334 * cast
                + 0.439 * hit
                - 0.224 * thrill
                + 0.531 * droop,
            ),
        )
    for i, label in enumerate(filaments):
        s = i - 1.5
        wave = sin(p - 0.417 * i) * active
        key(
            label + ".base",
            Q(
                X,
                0.092 * wave
                + 0.128 * flap
                + 0.514 * ring
                + 0.173 * cast
                - 0.274 * recoil
                + 0.115 * hit
                + 0.172 * show
                - 0.652 * tired,
            )
            @ Q(Y, 0.081 * wave + 0.036 * s * ring - 0.14 * stun + 0.077 * s * droop),
        )
        key(
            label + ".tip",
            Q(
                X,
                0.134 * sin(p - 0.47 * i - 0.82) * active
                - 0.283 * ring
                + 0.342 * cast
                - 0.113 * recoil
                + 0.31 * hit
                + 0.193 * show
                - 0.324 * droop,
            )
            @ Q(
                Z,
                0.242 * wave
                + 0.119 * s * ring
                - 0.168 * s * cast
                + 0.481 * stun
                + 0.168 * thrill,
            ),
        )
    for label, (i, origin) in bursts.items():
        frame = t * 64
        u = (
            min(1, max(0, (frame - 30) / (7 + 0.181 * abs(i))))
            if name == "Attack"
            else 0
        )
        visible = atk(25, 31, 37 + 0.148 * abs(i), 40 + 0.148 * abs(i))
        pos = V(
            (
                i * (0.036 + 0.171 * u),
                -0.231 - 1.219 * u + 0.046 * abs(i) * u,
                1.662 - 0.534 * u + 0.104 * sin(i * 4.371) * u,
            )
        )
        delta = spin.inverted() @ (pos - shift - root) + root - origin
        # Keep the chips travelling out as they fade. Return their hidden
        # controls only after all nine have disappeared.
        detached = atk(25, 31, 42, 43)
        key(
            label,
            spin.inverted() @ Q(Y, 5.072 * u * detached + i * 0.714),
            detached * delta,
        )
        c = rig.pose.bones[label]
        c.scale = V((1, 1, 1)) * max(0.0001, visible)
        c.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
