"""Iolan Reed, Ferryman of the ward. Blender 4.3, -- model.glb.

The acorn never leaves his palm. Oak leaves unwind from its cap and
take the fare across the water in his stead. A lamp swings from the
sash and the little bell answers it at the shoulder of the oar.
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, cos, sin, sqrt, exp, atan2

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new("Iolan", bpy.data.armatures.new("Dusk"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Iolan", bpy.data.meshes.new("Crossing"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Ward", "ARMATURE").object = rig
brush = portrait(rig)
rng = random.Random(37519)
toward = -Y
right = X
front = paint(
    "Shade",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/iolan_reed.webp",
)
shader = front.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.846
shader.inputs["Specular IOR Level"].default_value = 0.149


def pt(x, y, z):
    return x * right + y * toward + z * Z


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def at(t, rows):
    i = min(len(rows) - 2, int(t * (len(rows) - 1)))
    f = t * (len(rows) - 1) - i
    return tuple(x + (y - x) * f for x, y in zip(rows[i], rows[i + 1]))


def patch(name, fn, n, m, mat, texture):
    obj = brush.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 864,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 864,
        ),
    )
    return obj


def tube(fn, r, mat, n=16):
    radius = r if callable(r) else lambda t: r
    if max(radius(0), radius(0.5), radius(1)) > 0.0043:
        brush.tube("Binding", fn, radius, mat, n)
        return
    # Four facets suffice for the coarse hair and fine goldwork threads.
    frames = []
    for i in range(n + 1):
        t = i / n
        d = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        x = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ x
        frames.append((x, x.cross(d)))
        prev = d

    def binding(u, v):
        x, y = frames[round(u * n)]
        return fn(u) + radius(u) * (x * cos(tau * v) + y * sin(tau * v))

    brush.grid("Thread", binding, n, 4, mat)


def oval(p, x, y, z, mat, n=12):
    return brush.grid(
        "Form",
        lambda u, v: p
        + sin(pi * v) * (x * cos(tau * u) + y * sin(tau * u))
        + z * cos(pi * v),
        n,
        n // 2,
        mat,
    )


def bead(p, r, mat):
    oval(p, r * X, r * Y, r * Z, mat, 8)


def ring(p, x, y, r, mat, n=30):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, mat, n)


def arc(a, b, r, direction=right):
    axis = (b - a).normalized()
    x = axis.cross(direction).normalized()
    y = x.cross(axis)

    def shape(u, v):
        q = v * tau
        return a.lerp(b, u) + (x * cos(q) + y * sin(q)) * r(u, v)

    return shape


def wave(rows, t):
    f = min(len(rows) - 2, max(0, int(t * (len(rows) - 1))))
    u = t * (len(rows) - 1) - f
    a, b, c, d = [rows[min(len(rows) - 1, max(0, i))] for i in range(f - 1, f + 3)]
    return b.lerp(c, smooth(u)) + 0.5 * u * (1 - u) * ((c - a) * (1 - u) - (d - b) * u)


def pigment(name, color, rough=0.63, metal=0):
    mat = material(name, color)
    mat.metallic = metal
    mat.roughness = rough
    return mat


deep = pigment("Abyss", (0.0017, 0.0011, 0.0007))
iris = pigment("Topaz", (0.093, 0.041, 0.009), 0.214)
shine = pigment("Tear", (0.962, 0.853, 0.664), 0.211)
shine.use_nodes = True
node = shine.node_tree.nodes["Principled BSDF"]
node.inputs["Emission Color"].default_value = (0.89, 0.831, 0.691, 1)
node.inputs["Emission Strength"].default_value = 0.24
gold = pigment("Filigree", (0.551, 0.248, 0.069), 0.411, 0.608)
brass = pigment("Lacquer", (0.296, 0.114, 0.029), 0.426, 0.616)
cloth = pigment("Habit", (0.222, 0.143, 0.093))
thread = pigment("Orphrey", (0.529, 0.369, 0.184))
leather = pigment("Hide", (0.018, 0.012, 0.012))
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def place(name, a, b, parent=None):
    bone = bones.new(name)
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


skin = pigment("Ash", (0.277, 0.149, 0.083), 0.598)
lips = pigment("Bruise", (0.217, 0.067, 0.039))
crease = pigment("Umber", (0.156, 0.052, 0.021))
eye_white = pigment("Mist", (0.276, 0.231, 0.167), 0.524)
marrow = pigment("Bone", (0.224, 0.169, 0.129))
shadow = pigment("Hollow", (0.027, 0.014, 0.012))

dark_iron = pigment("Oxide", (0.044, 0.041, 0.047), 0.467, 0.731)


hair = [
    pigment("Sable " + str(j), (0.029 * k, 0.018 * k, 0.011 * k), 0.484)
    for j, k in enumerate([0.193, 0.287, 0.501, 0.843, 1.43, 2.072])
]
oyster = pigment("Oyster", (0.514, 0.342, 0.249), 0.297, 0.177)
bone = pigment("Bone", (0.396, 0.212, 0.102))
reed = pigment("Reed", (0.148, 0.061, 0.024))
goldleaf = pigment("Leaf gold", (0.757, 0.444, 0.129), 0.323, 0.674)
tarnish = pigment("Tarnish", (0.098, 0.048, 0.022), 0.417, 0.622)
wine = pigment("Wine", (0.079, 0.014, 0.007))
rose = pigment("Rouge", (0.173, 0.046, 0.033))
amber = pigment("Gleam", (0.871, 0.247, 0.051))
amber.use_nodes = True
node = amber.node_tree.nodes["Principled BSDF"]
node.inputs["Emission Color"].default_value = (1, 0.366, 0.077, 1)
node.inputs["Emission Strength"].default_value = 1.389
hip = pt(0, 0, 1.017)
neck = pt(0, 0.014, 1.629)
skull = pt(0, 0.041, 1.793)
lamp = pt(-0.056, 0.232, 1.126)
grip = pt(0.406, 0.243, 1.364)
offer = pt(-0.389, 0.479, 1.266)
acorn = offer + pt(-0.012, 0.089, 0.048)
bottom = pt(0.248, 0.141, 0.006)
shaft = (grip - bottom).normalized()
shoulder = grip + shaft * 0.128
blade = grip + shaft * 0.599
bell = shoulder + pt(0.116, 0.011, 0.071)
place("Root", hip - Z * 0.121, hip)
place("Spine", hip, neck, "Root")
place("Head", neck, skull, "Spine")
place("Jaw", skull + pt(0, 0.029, -0.037), skull + pt(0, 0.081, -0.088), "Head")
place("Halo", skull - Y * (-0.16), skull - Y * (-0.16) + Z * 0.233, "Head")
place("Lamp", lamp, lamp - Z * 0.319, "Root")
place("Braid", pt(-0.084, 0.106, 1.692), pt(-0.121, 0.211, 1.202), "Spine")
arms = {}
legs = {}
wings = {}
for side in (-1, 1):
    s = str(side)
    b = hip + X * 0.093 * side
    k = pt(0.112 * side, 0.011 if side < 0 else 0.173, 0.548)
    f = pt(0.118 * side, -0.146 if side < 0 else 0.104, 0.091)
    legs[s] = b, k, f
    place("Thigh." + s, b, k, "Root")
    place("Shin." + s, k, f, "Thigh." + s)
    place("Foot." + s, f, f + toward * 0.166 - Z * 0.071, "Shin." + s)
    a = pt(0.195 * side, 0.012, 1.552)
    e = pt(-0.303, 0.203, 1.313) if side < 0 else pt(0.317, -0.081, 1.237)
    h = offer if side < 0 else grip + pt(-0.013, -0.074, -0.031)
    arms[s] = a, e, h
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, h, "Arm." + s)
    place("Hand." + s, h, h + toward * 0.112, "Forearm." + s)
    place("Drape." + s, h - Z * 0.017, h - Z * 0.627, "Hand." + s)
    p = skull + pt(side * 0.032, 0.068, 0.014)
    place("Lid." + s, p, p - Z * 0.024, "Head")
    p = skull + pt(side * 0.028, 0.081, 0.026)
    place("Brow." + s, p, p + X * side * 0.033, "Head")
    a = pt(side * 0.118, -0.092, 1.495)
    e = pt(side * 0.356, -0.269, 1.684 if side < 0 else 1.621)
    tip = (
        pt(side * 0.541, -0.196, 1.874) if side < 0 else pt(side * 0.743, -0.332, 1.48)
    )
    wings[s] = a, e, tip
    place("Wing." + s, a, e, "Spine")
    place("Elbow." + s, e, tip, "Wing." + s)
    place("Fan." + s, tip, tip + pt(side * 0.251, -0.133, -0.413), "Elbow." + s)
    for k in range(3):
        p = tip + pt(side * 0.069 * k, 0, -0.111 * k)
        place(f"Pinion.{s}.{k}", p, p + pt(side * 0.136, -0.177, -0.48), "Fan." + s)
for j in range(9):
    a = 0.274 + (tau - 0.548) * (j + 0.5) / 9
    p = pt(0.149 * sin(a), 0.139 * cos(a), 1.217)
    place(f"Hem.{j}", p, p - Z * 1.109, "Root")
place("Oar", grip, blade, "Hand.1")
place("Bell", bell, bell - Z * 0.123, "Oar")
place("Acorn", acorn, acorn + Z * 0.05, "Hand.-1")
place("Sprout", acorn, acorn + Z * 0.051, "Root")
for j in range(8):
    p = acorn + pt(0.013 * cos(tau * j / 8), 0.013 * sin(tau * j / 8), 0.019)
    place(f"Leaf.{j}", p, p + Z * 0.014, "Root")
bpy.ops.object.mode_set(mode="OBJECT")


def ridge(fn, r, mat, n=13):
    tube(fn, lambda t: r * (0.127 + 0.873 * sin(pi * t)), mat, n)


def taper(fn, r, mat, n=13):
    tube(fn, lambda t: r * (1 - 0.963 * t), mat, n)


pieces = []


def zone(o, weights):
    for j, g in enumerate(o.vertex_groups):
        if j == 0:
            g.remove(list(range(len(o.data.vertices))))
    groups = {g.name: g for g in o.vertex_groups}
    for row, mix in weights:
        for name, value in mix.items():
            if value <= 0.000001:
                continue
            if name not in groups:
                groups[name] = o.vertex_groups.new(name=name)
            groups[name].add(row, value, "REPLACE")
    pieces.append(o)


# A straight brow, high cheekbones and nearly parted lips.
# Sweep one continuous surface from the narrow chin to the crown.
brush.bone = "Head"


def bump(x, z, c, h, w, d):
    return exp(-(((x - c) / w) ** 2) - ((z - h) / d) ** 2)


def relief(x, z):
    a = abs(x)
    return (
        0.0091 * bump(a, z, 0.042, -0.017, 0.019, 0.011)
        - 0.0011 * bump(a, z, 0.043, -0.047, 0.017, 0.021)
        - 0.0032 * bump(a, z, 0.031, -0.012, 0.017, 0.008)
        - 0.0054 * bump(a, z, 0.032, 0.002, 0.018, 0.009)
        + 0.0096 * bump(a, z, 0.028, 0.017 + 0.157 * a, 0.026, 0.009)
        + 0.001 * bump(a, z, 0.009, 0.026, 0.005, 0.016)
        + 0.021 * bump(a, z, 0.001, -0.006, 0.0094, 0.027)
        + 0.0227 * bump(x, z, 0, -0.026, 0.0102, 0.0101)
        + 0.0112 * bump(a, z, 0.011, -0.029, 0.0055, 0.0061)
        + 0.006 * bump(a, z, 0.019, -0.043, 0.01, 0.013)
        + 0.002 * bump(a, z, 0.006, -0.045, 0.004, 0.008)
        - 0.0011 * bump(a, z, 0.026 - 0.61 * (z + 0.051), -0.046, 0.004, 0.014)
        + 0.008 * bump(a, z, 0.005, -0.057, 0.023, 0.013)
        - 0.005 * bump(a, z, 0.002, -0.068, 0.016, 0.006)
        + 0.009 * bump(a, z, 0.001, -0.086, 0.029, 0.014)
        - 0.003 * bump(a, z, 0.002, -0.085, 0.004, 0.011)
        - 0.001 * bump(a, z, 0.009, 0.029, 0.002, 0.014)
        + 0.00022 * sin(282 * x + cos(77 * z)) * cos(227 * z + 8 * x)
    )


def skull_profile(z):
    return at(
        (z + 0.109) / 0.218,
        [
            (0.002, 0.006, 0.049),
            (0.038, 0.047, 0.031),
            (0.053, 0.064, 0.012),
            (0.061, 0.073, 0.006),
            (0.067, 0.078, 0.003),
            (0.072, 0.082, 0),
            (0.074, 0.084, 0),
            (0.073, 0.086, 0),
            (0.075, 0.087, -0.003),
            (0.077, 0.088, -0.005),
            (0.079, 0.089, -0.006),
            (0.078, 0.088, -0.007),
            (0.074, 0.086, -0.009),
            (0.064, 0.076, -0.011),
            (0.044, 0.058, -0.013),
            (0.001, 0.002, -0.014),
        ],
    )


def skinpoint(x, z):
    w, d, y = skull_profile(z)
    c = sqrt(max(0.000001, 1 - (x / w) ** 2))
    return skull + pt(x, y + c**0.81 * (d + relief(x, z)), z)


def section(u, v):
    z = 0.109 * sin(pi * (v - 0.5))
    w, d, y = skull_profile(z)
    a = tau * u
    x = w * sin(a)
    return skinpoint(x, z) if cos(a) >= 0 else skull + pt(x, y + d * cos(a), z)


patch(
    "Weathering",
    section,
    143,
    109,
    front,
    lambda u, v: (
        410 + 2.2 * cos(tau * 7 * u + v * 19) + 1.4 * sin(v * 41),
        70 + 1.6 * sin(tau * 5 * u + v * 17) + 1.4 * cos(v * 24),
    ),
)
for side in (-1, 1):
    s = str(side)
    brush.bone = "Head"
    eye = skinpoint(side * 0.031, 0.001)

    def socket(u, v):
        a = tau * u
        x = side * (0.031 + (0.014 + 0.009 * v) * cos(a))
        z = (
            0.0002
            + (0.0043 + 0.0095 * v) * sin(a) * (1 - 0.43 * cos(a) ** 2)
            + 0.00108 * cos(a)
        )
        lift = (1 - v) * (
            0.0062 - 0.0018 * cos(a) + 0.0017 * max(0, sin(a))
        ) + 0.0017 * sin(pi * v)
        return skinpoint(x, z) + toward * lift

    patch(
        "Socket",
        socket,
        54,
        13,
        front,
        lambda u, v: (408 + 2.1 * cos(tau * u), 68 + 2.4 * v),
    )
    axis = pt(side * 0.0132, -0.0049, 0.00144)
    oval(
        eye + toward * 0.0053 - Z * 0.00102,
        axis,
        Y * 0.0041,
        Z * 0.00422,
        eye_white,
        24,
    )
    q = eye + pt(-0.00057 - side * 0.00032, 0.0081, 0.00054)
    oval(q, axis * 0.356, Y * 0.0028, Z * 0.00468, iris, 19)
    oval(q + toward * 0.0017, axis * 0.217, Y * 0.00163, Z * 0.00284, deep, 16)
    bead(q + pt(-0.00109, 0.00363, 0.00117), 0.00091, shine)
    ridge(lambda t: socket(0.51 + 0.48 * t, 0), 0.00029, skin, 26)
    ridge(lambda t: socket(0.516 + 0.483 * t, 0.211), 0.00027, crease)
    for j in range(1):
        ridge(
            lambda t: socket(0.527 + 0.391 * t, 0.427 + 0.207 * j), 0.00023, crease, 18
        )
        ridge(
            lambda t: skinpoint(
                side * (0.048 + 0.014 * t), 0.004 - 0.003 * j - 0.003 * j * t
            ),
            0.00017,
            crease,
        )
    brush.bone = "Lid." + s
    patch(
        "Eyelid",
        lambda u, v: socket(0.009 + 0.481 * u, 0.02 + 0.509 * v)
        + toward * (0.00037 + 0.001 * sin(v * pi)),
        33,
        8,
        front,
        lambda u, v: (410 + 3 * sin(u * pi), 69 + 3.1 * v),
    )
    ridge(lambda t: socket(0.007 + 0.486 * t, 0.026) + toward * 0.0011, 0.00093, shadow)
    brush.bone = "Brow." + s

    def brow(t):
        return skinpoint(
            side * (0.006 + 0.053 * t), 0.017 + 0.007 * sin(3.28 * t) - 0.003 * t
        )

    ridge(brow, 0.0026, crease, 23)
    for j in range(39):
        u = rng.uniform(0.012, 0.892)
        taper(
            lambda t: brow(u + 0.119 * t)
            + pt(0, 0.002, 0.002 * sin(t * pi) + 0.001 * cos(j)),
            0.00082,
            rng.choice(hair[2:]),
            5,
        )
    brush.bone = "Head"
    # Alar crease, a narrow lip fold and the gaunt planes beside it.
    p = skinpoint(0.0098 * side, -0.031)

    oval(
        p + pt(-0.001 * side, 0.0004, -0.002),
        X * 0.0033,
        Y * 0.0018,
        Z * 0.00159,
        shadow,
        16,
    )
    for j in range(7):
        x = side * rng.uniform(0.036, 0.051)
        z = rng.uniform(-0.059, -0.023)
        bead(
            skinpoint(x, z),
            rng.uniform(0.00031, 0.00082),
            rng.choice([skin, crease, crease]),
        )


def mouth(t):
    x = 0.049 * t - 0.0245
    return skinpoint(
        x, -0.056 - 0.001 * (2 * t - 1) ** 2 + 0.00127 * sin(3 * t * pi) ** 2
    )


ridge(lambda t: mouth(t) + pt(0, 0.001, 0.002), 0.0036, lips, 29)
ridge(lambda t: mouth(t) + pt(0, 0.0024, -0.001), 0.0017, shadow, 29)
brush.bone = "Jaw"
ridge(lambda t: mouth(t) + pt(0, 0.0027, -0.0047), 0.004, lips, 29)
ridge(lambda t: mouth(t) + pt(0, 0.0051, -0.0047), 0.00063, skin, 21)
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        neck - 0.124 * Z,
        skull + 0.009 * Z,
        lambda u, v: 0.054 + 0.003 * cos(8 * v * tau + 2 * u) + 0.005 * sin(6 * u),
    ),
    35,
    38,
    front,
    lambda u, v: (412 + 6 * sin(v * tau), 145 - 8 * u),
)
# One side carries the river's curse. A split, fluted horn and a
# second swept spur rise above the long pierced ear.
brush.bone = "Head"


def ear(t):
    return skull + pt(0.068 + 0.095 * t, -0.004 - 0.052 * t, -0.007 + 0.056 * t**1.33)


def cartilage(u, v):
    a = tau * v
    return (
        ear(u) + pt(-0.003 * cos(a), 0.016 * cos(a), 0.028 * sin(a)) * (1 - u) ** 0.777
    )


brush.grid("River ear", cartilage, 26, 22, skin)
ridge(lambda t: cartilage(0.021 + 0.83 * t, 0.044), 0.0052, crease)
ridge(lambda t: cartilage(0.025 + 0.87 * t, 0.132), 0.0037, skin)
ridge(lambda t: cartilage(0.021 + 0.691 * t, 0.859), 0.0028, bone)
q = cartilage(0.179, 0.829)
ring(q - Z * 0.012, X * 0.009, Z * 0.018, 0.0021, gold)
bead(q - Z * 0.035, 0.0042, amber)
taper(lambda t: q - Z * (0.033 + 0.041 * t), 0.0022, goldleaf)
for j in range(13):
    x = rng.uniform(0.042, 0.063)
    z = rng.uniform(-0.028, 0.037)
    bead(skinpoint(x, z), rng.uniform(0.0014, 0.0034), rng.choice([oyster, bone, gold]))
for k, points in enumerate(
    [
        [
            (0.052, 0.038, 0.048),
            (0.104, 0.053, 0.077),
            (0.132, 0.021, 0.127),
            (0.101, 0.011, 0.178),
            (0.113, 0.022, 0.218),
        ],
        [
            (0.088, 0.031, 0.062),
            (0.153, 0.017, 0.083),
            (0.193, -0.013, 0.077),
            (0.219, -0.033, 0.041),
            (0.213, -0.042, 0.014),
        ],
    ]
):
    path = [skull + pt(*p) for p in points]

    def horn(t):
        return wave(path, t)

    def width(t):
        return (0.034 if k == 0 else 0.026) * max(0, 1 - t) ** 0.85 * (
            1 + 0.064 * sin(t * 111)
        ) + 0.00026

    tube(horn, width, reed, 74)
    for j in range(18):
        t = 0.045 + 0.05 * j
        d = (horn(t + 0.003) - horn(t - 0.003)).normalized()
        x = d.cross(toward).normalized()
        y = x.cross(d)
        ring(
            horn(t),
            x * width(t),
            y * width(t),
            0.00193 * (1 - t) + 0.00054,
            gold if j in (2, 3, 8) else tarnish,
            17,
        )
# Looped hair held over the right shoulder with lost fare tokens.
oval(skull + pt(-0.007, -0.036, 0.027), X * 0.091, Y * 0.082, Z * 0.096, hair[1], 30)
for j in range(43):
    a = tau * j / 43
    x = cos(a)
    y = sin(a)
    points = [
        pt(0.041, -0.039, 0.103),
        pt(0.076 * x, 0.054 * y - 0.022, 0.109),
        pt(0.091 * x, 0.077 * y - 0.016, 0.067),
        pt(0.102 * x, 0.077 * y - 0.021, 0.014),
        pt(0.102 * x, 0.076 * y - 0.054, -0.072),
        pt(0.098 * x, 0.094 * y - 0.071, -0.15),
        pt(0.063 * x, 0.098 * y - 0.12, -0.209),
    ]
    if y > 0.51:
        points = [
            pt(0.028, 0.003, 0.09),
            pt(0.008, 0.041, 0.114),
            pt(-0.039, 0.059, 0.09),
            pt(-0.081, 0.036, 0.054),
            pt(-0.084, 0.046, 0.019),
            pt(-0.089, 0.042, -0.043),
            pt(-0.123, 0.008, -0.138),
        ]
        points = [p + pt(0.011 * x, 0.018 * x, 0.015 * x) for p in points]
    if x > 0.22 and y > 0:
        continue

    def curl(t):
        return (
            skull
            + wave(points, t)
            + sin(pi * t)
            * pt(
                0.011 * sin(t * 17 + j),
                0.015 * cos(t * 21 + j),
                0.008 * sin(19 * t - j),
            )
        )

    tube(curl, lambda t: 0.0134 * (1 - t**3) + 0.0009, rng.choice(hair[:4]), 31)
    for k in range(5):
        ridge(
            lambda t: curl(t)
            + pt(
                0.016 * cos(j + k + t * 4),
                0.017 * sin(j + k + t * 4),
                0.014 * sin(21 * t + k),
            )
            * (1 - t**2),
            0.00193,
            rng.choice(hair[2:]),
            27,
        )
brush.bone = "Braid"


def braid(t):
    return wave(
        [
            pt(-0.091, 0.044, 1.683),
            pt(-0.123, 0.112, 1.579),
            pt(-0.099, 0.183, 1.431),
            pt(-0.081, 0.203, 1.281),
            pt(-0.104, 0.19, 1.157),
        ],
        t,
    )


for j in range(3):

    def plait(t):
        a = tau * (j / 3 + 5.281 * t)
        return braid(t) + pt(0.016 * sin(a), 0.012 * cos(2 * a), 0.005 * sin(a))

    tube(plait, lambda t: 0.014 * (1 - 0.611 * t), hair[j + 1], 81)
    ridge(lambda t: plait(t) + toward * 0.009, 0.0021, hair[5], 81)
for j in range(5):
    t = 0.163 + 0.192 * j
    ring(braid(t), X * (0.032 - 0.01 * t), Y * (0.029 - 0.007 * t), 0.0036, gold)
    bead(braid(t) + toward * 0.027, 0.0058, goldleaf)
for j in range(9):
    taper(
        lambda t: braid(1) + pt(0.017 * cos(j + t * 2), 0.011 * sin(j + t), -0.097 * t),
        0.0042,
        hair[j % 5],
        12,
    )
# Repoussé halo. Its rays alternate long and short like ferry stops.
brush.bone = "Halo"
hc = skull + pt(0, -0.16, 0.026)


def dial(a):
    return X * cos(a) + Z * sin(a)


def halo(u, v):
    a = tau * u
    return (
        hc + dial(a) * (0.218 * v) + toward * (0.012 * v**2 + 0.002 * sin(37 * a) * v)
    )


patch(
    "Gilding",
    halo,
    128,
    29,
    front,
    lambda u, v: (
        (417 + 91 * v * cos(tau * u), 76 - 91 * v * sin(tau * u) * 0.74)
        if v > 0.904 and sin(tau * u) < 0.269
        else (331 + 9 * sin(6 * tau * u), 63 + 18 * cos(21 * v))
    ),
)
for r in (0.097, 0.158, 0.181, 0.208, 0.22):
    ring(hc + toward * 0.013, X * r, Z * r, 0.0027, gold if r != 0.181 else brass, 86)
for i in range(30):
    a = tau * i / 30
    q = hc + dial(a) * 0.186 + toward * 0.012
    taper(lambda t: q + dial(a) * t * (0.116 if i % 2 else 0.068), 0.0041, gold, 9)
    bead(q, 0.0061, goldleaf)
    bead(q + dial(a) * 0.037, 0.0036, brass)
    if i % 3 == 1:
        ring(q - dial(a) * 0.021, X * 0.012, Z * 0.012, 0.00177, brass, 13)
# Bare heels and five staggered toes settle flush with the stone.
for s, (a, k, f) in legs.items():
    side = int(s)
    brush.bone = "Thigh." + s
    brush.grid(
        "Leg", arc(a + Z * 0.048, k, lambda u, v: 0.086 - 0.034 * u), 24, 18, skin
    )
    oval(k, 0.054 * X, 0.059 * Y, 0.061 * Z, skin, 17)
    brush.bone = "Shin." + s
    brush.grid(
        "Calf",
        arc(k, f, lambda u, v: 0.051 + 0.017 * sin(u * tau) - 0.012 * u),
        34,
        21,
        skin,
    )
    brush.bone = "Foot." + s
    turn = Q(Z, side * 0.276)

    def foot(u, v):
        a = tau * u
        w, d, y, z = at(
            v,
            [
                (0.001, 0.041, 0.035, 0),
                (0.043, 0.103, 0.052, 0),
                (0.046, 0.112, 0.055, 0.014),
                (0.047, 0.114, 0.062, 0.029),
                (0.038, 0.101, 0.054, 0.046),
                (0.034, 0.067, 0.031, 0.062),
                (0.033, 0.042, 0.006, 0.098),
                (0.032, 0.034, 0.002, 0.121),
            ],
        )
        return f + turn @ pt(
            w * sin(a) * (1 + 0.144 * cos(a)),
            y + d * cos(a),
            z - 0.091 + 0.012 * max(0, -side * sin(a)) * sin(a) ** 2 * v,
        )

    patch(
        "Heel",
        foot,
        51,
        24,
        front,
        lambda u, v: (429 + 15 * sin(u * tau), 827 - 39 * v),
    )
    for j in range(5):
        x = side * (j * 0.019 - 0.037)
        y = 0.181 - 0.003 * j * j
        z = 0.018 - 0.00149 * j
        q = f + turn @ pt(x, y, z - 0.091)
        oval(
            q,
            turn @ X * z * 0.664,
            turn @ toward * (0.037 - 0.003 * j),
            Z * z,
            skin,
            14,
        )
        oval(
            q + turn @ pt(0, 0.021 - 0.001 * j, z * 0.744),
            turn @ X * z * 0.441,
            turn @ toward * z * 0.551,
            Z * 0.002,
            marrow,
        )
        ridge(
            lambda t: q.lerp(f + turn @ pt(0.317 * x, 0.019, -0.012), t)
            + Z * 0.016 * sin(pi * t),
            0.00241,
            bone,
        )
brush.bone = "Spine"


def bodyform(u, v):
    a = tau * u
    w, d = at(
        v,
        [
            (0.131, 0.121),
            (0.146, 0.132),
            (0.151, 0.117),
            (0.167, 0.123),
            (0.195, 0.137),
            (0.206, 0.129),
            (0.193, 0.102),
            (0.059, 0.078),
        ],
    )
    r = (
        0.014 * exp(-(((v - 0.696) / 0.089) ** 2)) * sin(2 * a) ** 2
        + 0.007 * cos(37 * v) * exp(-(((v - 0.431) / 0.217) ** 2)) * max(0, cos(a)) ** 3
    )
    return pt(
        (w + r) * sin(a),
        0.014 * v + (d + r) * cos(a),
        0.982 + 0.659 * v - 0.029 * v * sin(a) ** 2,
    )


patch(
    "Crossing",
    bodyform,
    81,
    61,
    front,
    lambda u, v: (465 + 17 * sin(tau * u), 239 - 63 * v),
)
# Raised fissures trail down his bare shoulder.
for k in range(9):
    u = 0.033 + 0.021 * k
    ridge(
        lambda t: bodyform(
            u + 0.004 * sin(27 * t + 7 * k), 0.919 - 0.387 * t + 0.02 * sin(k)
        ),
        0.0018,
        crease,
        21,
    )
    for j in range(4):
        ridge(
            lambda t: bodyform(u + 0.019 * t, 0.898 - 0.081 * j - 0.061 * t),
            0.0015,
            gold if (j + k) % 4 == 0 else skin,
            9,
        )


def sash(u, v):
    a = tau * u
    f = 0.012 * sin(27 * v + 6 * cos(a)) + 0.004 * cos(61 * v + 2 * sin(7 * a)) + 0.008
    return bodyform(u, 0.171 + 0.517 * v - 0.223 * sin(a) * v) + pt(
        f * sin(a), f * cos(a), 0.047 * v
    )


patch(
    "One shoulder",
    sash,
    83,
    51,
    front,
    lambda u, v: (437 + 16 * sin(tau * u * 4), 275 - 38 * v),
)
for v in (0.9, 0.976, 1):
    tube(lambda t: sash(t, v), 0.0048, cloth if v < 1 else thread, 68)
brush.bone = "Root"
oval(hip, 0.169 * X, 0.147 * Y, 0.123 * Z, cloth, 29)
for i in range(6):

    def belt(t):
        a = tau * t
        return pt(
            0.176 * sin(a),
            0.158 * cos(a),
            1.142 + 0.018 * i + 0.023 * sin(a + 0.91 * i) + 0.006 * sin(7 * a),
        )

    tube(belt, 0.018, wine if i < 5 else reed, 58)
    ridge(lambda t: belt(t) + toward * 0.016, 0.0021, gold, 48)
for j in range(18):
    a = -1.411 + 0.157 * j
    q = pt(0.194 * sin(a), 0.174 * cos(a), 1.153 - 0.073 * cos(a + 1.06))
    ring(q, dial(0) * 0.023, Z * 0.027, 0.0038, gold)
    if j % 2:
        bead(q + Z * 0.027, 0.0055, goldleaf)
# Two biased layers. The linen has a split over the leading foot;
# its wine lining opens later as the train follows his step.
for layer in (0, 1):

    def linen(u, v):
        split = 0.033 + 0.274 * v**2
        a = split + (tau - 2 * split) * u + 0.071 * v
        low = (
            0.094
            + 0.231 * exp(-(((u - 0.034) / 0.137) ** 2))
            + 0.028 * cos(21 * a)
            + 0.023 * sin(a * 9)
            + 0.009 * sin(a * 57)
        )
        if layer:
            low += 0.091 + 0.398 * (1 - u) + 0.068 * sin(4 * a + v)
        r = (
            0.024 * sin(19 * a + v * 3)
            + 0.013 * cos(31 * a - 4 * v)
            + 0.004 * sin(43 * v + 17 * a)
            + 0.039 * layer
        )
        return pt(
            (0.153 + v * 0.154 + r) * sin(a),
            (0.143 + 0.203 * v + r) * cos(a) - 0.147 * v**2,
            1.205 - (1.205 - low) * v,
        )

    def train(fn, n, m, tex):
        obj = patch("Tide", fn, n, m, front, tex)
        weights = []
        for j in range(m + 1):
            for i in range(n + 1):
                f = 8 * i / n
                k = min(7, int(f))
                d = smooth(f - k)
                w = smooth(2 * j / m) if m > 3 else 1.0
                weights.append(
                    (
                        [j * (n + 1) + i],
                        {"Root": 1 - w, f"Hem.{k}": w * (1 - d), f"Hem.{k+1}": w * d},
                    )
                )
        zone(obj, weights)

    train(
        linen,
        153,
        46,
        lambda u, v: (
            (384 + 20 * sin(tau * 7 * u) + 31 * v, 583 + 99 * v)
            if not layer or u < 0.768
            else (308 + 9 * sin(tau * 8 * u), 667 + 74 * v)
        ),
    )
    train(
        lambda u, v: linen(u, 0.981 + 0.014 * v)
        + pt(0.003 * sin(u * tau), 0.003 * cos(u * tau), 0),
        137,
        3,
        lambda u, v: (372 + 4 * sin(13 * u), 543 + 13 * v),
    )


# Sockets above the shoulder blades. A complete feathered wing behind
# the offering and a tattered, webbed wing behind the oar.
def plume(a, b, w, sweep, rich=False):
    d = (b - a).normalized()
    x = d.cross(toward).normalized()

    def vane(u, v):
        h = tau * u
        thickness = sin(pi * v**0.67) ** 0.679
        p = a.lerp(b, v) + sweep * sin(pi * v)
        f = sin(h) * w * thickness * (1 + 0.049 * cos(39 * v + h))
        return p + x * f + toward * (w * 0.227 * cos(h) * thickness - 0.291 * abs(f))

    patch(
        "Vane",
        vane,
        9,
        15,
        front,
        lambda u, v: (
            (131 + 11 * sin(u * tau), 206 + 42 * v)
            if rich
            else (171 + 13 * sin(u * tau), 116 + 81 * v)
        ),
    )
    if rich:
        taper(
            lambda t: a.lerp(b, t) + sweep * sin(pi * t) + toward * w * 0.171,
            0.0036,
            gold,
            18,
        )
        for j in range(5):
            ridge(
                lambda t: vane(0.006 + 0.213 * t, 0.288 + 0.091 * j + 0.142 * t),
                0.0019,
                oyster,
                7,
            )


for s, (a, e, w) in wings.items():
    side = int(s)
    brush.bone = "Wing." + s
    oval(a, X * 0.079, Y * 0.09, Z * 0.093, skin, 16)
    tube(
        lambda t: a.lerp(e, t),
        lambda t: 0.071 - 0.017 * t + 0.0041 * sin(21 * t),
        reed,
        21,
    )
    brush.bone = "Elbow." + s
    oval(e, X * 0.067, Y * 0.067, Z * 0.069, reed, 14)
    tube(
        lambda t: e.lerp(w, t) + Z * 0.031 * sin(pi * t),
        lambda t: 0.052 - 0.012 * t,
        reed,
        21,
    )
    brush.bone = "Fan." + s
    oval(w, X * 0.038, Y * 0.048, Z * 0.046, reed, 16)
    if side < 0:
        for j in range(14):
            t = j / 13
            brush.bone = ("Wing." if t < 0.5 else "Elbow.") + s
            q = a.lerp(e, 2 * t) if t < 0.5 else e.lerp(w, 2 * t - 1)
            for k in range(2):
                plume(
                    q + toward * 0.037 * k,
                    q
                    + pt(
                        -0.092 - 0.158 * t,
                        -0.079 + 0.113 * k,
                        -(0.477 - 0.117 * k) * (0.823 + 0.18 * sin(11 * t)),
                    ),
                    0.075,
                    X * 0.047,
                    False,
                )
        # Three finger groups carry the long flight feathers, and the
        # coverts trail the opening of the palm on the near side.
        for j in range(13):
            t = j / 12
            brush.bone = f"Pinion.{s}.{min(2,j//5)}"
            base = w + pt(-0.251 * t, 0.079 * t, -0.336 * t)
            end = pt(-0.539 - 0.417 * t, -0.285 + 0.204 * t, 0.978 - 0.627 * t)
            plume(base, end, 0.083, pt(-0.095, 0.124, -0.057), j % 2 == 0)
            plume(
                base + Y * 0.043,
                end.lerp(base, 0.328) + Y * 0.048,
                0.081,
                pt(-0.117, 0.064, 0.061),
                False,
            )
            plume(
                base - Y * 0.05,
                end.lerp(base, 0.367) - Y * 0.057,
                0.084,
                pt(-0.107, 0.105, -0.021),
                True,
            )
            plume(
                base - Y * 0.081,
                end.lerp(base, 0.611) - Y * 0.091,
                0.067,
                pt(-0.068, 0.093, 0.012),
                False,
            )
        brush.bone = "Fan." + s
        for j in range(14):
            t = j / 13
            base = w + pt(-0.213 * t, 0.009, -0.197 * t)
            plume(
                base + Z * 0.016,
                base + pt(-0.103, 0.041, -0.196),
                0.061,
                pt(-0.029, 0.036, 0),
                False,
            )
        for sideband in (-1, 1):
            tube(
                lambda t: w
                + pt(
                    -0.334 * t + 0.042 * sideband * sin(t * 10),
                    0.069 + 0.026 * sin(9 * t),
                    -0.739 * t,
                ),
                0.005,
                gold,
                39,
            )
    else:

        def finger(j, t):
            start = e.lerp(w, (j + 1) / 5) + Z * 0.018 * sin(pi * (j + 1) / 5)
            dest = pt(
                0.334 + 0.134 * j,
                -0.258 - 0.091 * sin(j),
                0.934 - 0.166 * sin(2.64 * j) - 0.029 * j,
            )
            return start.lerp(dest, t) + pt(
                0.167 * sin(t * pi), 0.067 * sin(t * tau), 0.079 * sin(pi * t)
            )

        def weight(obj, col, n, m):
            def parent(i):
                return f"Pinion.1.{min(2,i//2)}"

            rows = []
            for v in range(m + 1):
                f = v / m
                d = smooth(f * 3.43)
                for i in range(n + 1):
                    t = smooth(i / n)
                    mix = {"Elbow.1": 1 - d, parent(col): d}
                    if parent(col) != parent(col + 1):
                        mix[parent(col)] = d * (1 - t)
                        mix[parent(col + 1)] = d * t
                    rows.append(([v * (n + 1) + i], mix))
            zone(obj, rows)

        for j in range(5):
            brush.bone = "Elbow.1"

            def rib(u, v):
                t = v
                r = 0.018 * (1 - t) ** 1.2 + 0.001
                return finger(j, t) + r * (X * sin(tau * u) + Y * cos(tau * u))

            (
                weight(brush.grid("Rib", rib, 8, 24, reed), j, 8, 24)
                if j % 2 == 0
                else weight(brush.grid("Rib", rib, 8, 24, reed), j - 1, 8, 24)
            )
            if j == 4:
                break

            def web(u, v):
                t = v * (
                    1
                    - 0.386 * sin(pi * u) ** 0.473
                    - 0.024 * sin(33 * u) ** 2
                    - 0.033 * sin(13 * u) ** 2
                )
                return finger(j, t).lerp(finger(j + 1, t), u) - toward * (
                    0.056 * sin(pi * u) + 0.008 * sin(4 * t + 21 * u)
                ) * sin(pi * t)

            weight(
                patch(
                    "Membrane",
                    web,
                    33,
                    27,
                    front,
                    lambda u, v: (557 + 11 * sin(12 * u), 197 + 48 * v),
                ),
                j,
                33,
                27,
            )
        brush.bone = "Elbow.1"
        for j in range(13):
            t = rng.random()
            q = e.lerp(w, t)
            taper(
                lambda v: q + pt(0.078 * v, -0.026 * t, 0.054 * sin(pi * v)),
                0.011,
                bone,
                11,
            )
        for k in range(9):
            q = e.lerp(w, k / 9) + Z * 0.028 * sin(pi * k / 9)
            ring(q, Y * 0.047, Z * 0.048, 0.0039, brass, 16)
# Caught-up sleeves. The hanging corners travel freely under each wrist.
for s, (a, e, h) in arms.items():
    side = int(s)
    for j in (0, 1):
        brush.bone = ("Arm." if not j else "Forearm.") + s
        b, c = (a, e) if not j else (e, h)
        oval(b, X * 0.076, Y * 0.078, Z * 0.073, skin if side > 0 else cloth, 16)
        brush.grid(
            "Arm",
            arc(b, c, lambda u, v: 0.067 - 0.026 * u if not j else 0.057 - 0.017 * u),
            23,
            17,
            skin,
        )
        if j or side < 0:

            def fold(u, v):
                return (
                    0.081
                    + 0.009 * sin(14 * v * tau + 4 * u)
                    + 0.011 * cos(31 * u + 4 * cos(tau * v))
                    + 0.016 * u
                )

            def robe(u, v):
                return arc(b, c, fold)(u, v) - Z * 0.047

            patch(
                "Muslin",
                robe,
                37,
                33,
                front,
                lambda u, v: (277 + 23 * sin(tau * v), 234 + 61 * u),
            )
            for u in (0.837, 0.971, 1):
                tube(lambda t: robe(u, t), 0.0037, thread, 31)
    brush.bone = "Drape." + s

    def drape(u, v):
        a = tau * u
        d = 0.027 * cos(14 * a + 7 * v) + 0.007 * sin(37 * v + 6 * sin(7 * a))
        return h + pt(
            side * (0.078 + d) * sin(a) - side * 0.048 * v,
            -0.089 + (0.122 + d) * cos(a) - 0.084 * v,
            -0.039
            - v
            * (0.526 + 0.103 * sin(3 * a) + 0.057 * cos(4 * a) + 0.011 * sin(31 * a)),
        )

    patch(
        "Gauze",
        drape,
        72,
        33,
        front,
        lambda u, v: (262 + 17 * sin(tau * u), 324 + 133 * v),
    )
    for v in (0.913, 0.986):
        tube(lambda u: drape(u, v), 0.0036, thread, 91)
    brush.bone = "Hand." + s
    oval(h, X * 0.042, Y * 0.046, Z * 0.044, skin, 18)
    if side < 0:
        oval(h + toward * 0.057, X * 0.059, Y * 0.066, Z * 0.026, skin, 20)
        for j in range(4):
            x = (j - 1.5) * 0.025
            path = [
                h + pt(x, 0.071, 0.002),
                h + pt(1.16 * x, 0.109, 0.008),
                h + pt(x * 1.273, 0.145 - 0.005 * j, 0.019),
                h + pt(x * 1.312, 0.179 - 0.013 * abs(1 - j), 0.027 + 0.003 * j),
            ]
            tube(lambda t: wave(path, t), lambda t: 0.014 - 0.0056 * t, skin, 14)
            oval(path[-1], X * 0.008, Y * 0.008, Z * 0.008, skin)
            oval(path[-1] - Z * 0.006, X * 0.0051, Y * 0.006, Z * 0.002, marrow)
        tube(
            lambda t: h + pt(-0.076 * sin(1.677 * t), 0.099 * t, 0.051 * t * t),
            lambda t: 0.022 - 0.012 * t,
            skin,
            13,
        )
        bead(h + pt(-0.076, 0.099, 0.051), 0.0099, skin)
    else:
        oval(
            grip + pt(0.016, -0.046, -0.011), X * 0.054, Y * 0.029, Z * 0.053, skin, 19
        )
        for j in range(4):
            z = (j - 1.5) * 0.023

            def wrap(t):
                a = (4.533 - 0.072 * j) * t - 0.73
                return (
                    grip
                    + shaft * z
                    + pt(
                        0.039 * cos(a),
                        0.037 * sin(a),
                        -0.009 * t + 0.006 * sin(t * 4.81 + j * 0.9),
                    )
                )

            tube(wrap, lambda t: 0.0148 - 0.005 * t, skin, 21)
            oval(wrap(0.947), X * 0.011, Y * 0.009, Z * 0.008, skin)
            for t in (0.23, 0.478):
                oval(wrap(t), X * 0.0134, Y * 0.0132, Z * 0.0134, skin, 14)
                for k in (-1, 1):
                    ridge(
                        lambda v: wrap(t + 0.014 * k)
                        + pt(0.004, 0.011 * sin(t * 4.683 - 0.79), 0.017 * (v - 0.5)),
                        0.00059,
                        crease,
                        7,
                    )
            oval(
                wrap(0.784) + pt(-0.004, 0.009, 0),
                X * 0.007,
                Y * 0.003,
                Z * 0.0065,
                marrow,
                12,
            )
        tube(
            lambda t: grip
            + pt(-0.047 + 0.018 * t, -0.056 + 0.084 * t, -0.031 + 0.077 * t),
            lambda t: 0.019 - 0.007 * t,
            skin,
            14,
        )
        bead(grip + pt(-0.029, 0.028, 0.046), 0.0124, skin)
# The acorn sits in his palm even when its reflection crosses the water.
brush.bone = "Acorn"
oval(acorn, X * 0.026, Y * 0.026, Z * 0.031, reed, 28)
oval(acorn + Z * 0.019, X * 0.028, Y * 0.028, Z * 0.017, brass, 23)
for j in range(3):
    for i in range(15):
        a = tau * (i + 0.5 * (j % 2)) / 15
        bead(acorn + pt(0.026 * cos(a), 0.026 * sin(a), 0.012 + 0.006 * j), 0.004, gold)
taper(lambda t: acorn + pt(0.008 * sin(2 * t), 0, 0.027 + 0.029 * t), 0.006, brass)
brush.bone = "Sprout"
oval(acorn, X * 0.014, Y * 0.015, Z * 0.023, amber, 16)
ring(acorn, X * 0.019, Z * 0.021, 0.002, goldleaf)
for i in range(4):
    a = tau * i / 4
    ridge(
        lambda t: acorn
        + pt(
            0.018 * cos(a + t * 4) * sin(pi * t),
            0.018 * sin(a + t * 4) * sin(pi * t),
            0.048 * (t - 0.5),
        ),
        0.0019,
        gold,
        14,
    )
for j in range(8):
    brush.bone = f"Leaf.{j}"
    p = acorn + pt(0.013 * cos(tau * j / 8), 0.013 * sin(tau * j / 8), 0.019)

    def oak(u, v):
        a = tau * u
        w = 0.0056 * (1 - 0.207 * cos(v * 7 * pi)) * sin(pi * v) ** 0.72
        return p + pt(w * sin(a), 0.0016 * cos(a) * sin(pi * v), 0.028 * (v - 0.5))

    brush.grid("Oak", oak, 9, 18, goldleaf if j % 2 else amber)
    ridge(lambda t: p + pt(0, 0.0013, 0.028 * (t - 0.5)), 0.00087, amber, 6)
# Ferryman's oar. Backbone, pearl vanes, twined wire and hanging bell.
brush.bone = "Oar"
tube(
    lambda t: bottom.lerp(shoulder, t),
    lambda t: 0.017 + 0.006 * sin(t * pi) + 0.006 * t,
    reed,
    21,
)
for j in range(2):
    tube(
        lambda t: bottom.lerp(shoulder, t)
        + pt(0.022 * cos(29 * t + j * pi), 0.022 * sin(29 * t + j * pi), 0),
        0.0032,
        gold,
        91,
    )
for t in (0.017, 0.056, 0.816, 0.859, 0.983):
    ring(bottom.lerp(shoulder, t), X * 0.023, Y * 0.024, 0.0037, goldleaf)


def bladeform(u, v):
    a = tau * u
    r = at(
        v, [(0.142,), (0.531,), (0.849,), (0.962,), (1,), (0.976,), (0.879,), (0.079,)]
    )[0]
    return shoulder.lerp(blade, v) + pt(
        0.113 * sin(a) * r, 0.024 * cos(a) * r, 0.054 * sin(a) * r
    )


patch(
    "Plume oar",
    bladeform,
    43,
    27,
    front,
    lambda u, v: (637 + 16 * sin(tau * u), 191 - 127 * v),
)
tube(lambda t: shoulder.lerp(blade, t) + toward * 0.019, 0.0069, goldleaf, 19)
for side in (-1, 1):
    tube(lambda t: bladeform(0.25 * side, t), 0.0051, gold, 34)
    for j in range(8):
        ridge(
            lambda t: bladeform(t * side * 0.248, 0.103 + 0.091 * j + 0.166 * t),
            0.0041,
            oyster,
            12,
        )
        ridge(
            lambda t: bladeform(0.5 + t * side * 0.248, 0.103 + 0.091 * j + 0.166 * t),
            0.0031,
            oyster,
            12,
        )
for j in range(2):
    tube(lambda t: bladeform(j * 0.5 + t * 1.51, t), 0.0043, gold, 78)
tube(lambda t: bladeform(0.25, 0.226).lerp(bell, t), 0.005, brass, 11)
brush.bone = "Bell"
ring(bell - Z * 0.019, X * 0.021, Z * 0.026, 0.0032, gold)


def dome(u, v):
    a = tau * u
    r = at(v, [(0.001,), (0.024,), (0.027,), (0.03,), (0.043,)])[0]
    return bell + pt(r * sin(a), r * cos(a), -0.047 - 0.061 * v)


brush.grid("Bell", dome, 31, 14, brass)
for v in (0.11, 0.849, 1):
    tube(lambda t: dome(t, v), 0.0031, gold, 28)
bead(bell - Z * 0.111, 0.011, goldleaf)
for j in range(6):
    taper(
        lambda t: bell
        + pt(
            0.012 * sin(7 * t + j),
            0.011 * cos(j + 3 * t),
            -0.093 - t * (0.204 + 0.071 * cos(j)),
        ),
        0.0051,
        thread,
    )
brush.bone = "Lamp"
for j in range(4):
    ring(
        lamp - Z * (0.031 + 0.044 * j),
        X * 0.023 if j % 2 else Y * 0.023,
        Z * 0.031,
        0.0037,
        gold,
    )
p = lamp - Z * 0.274
oval(p, X * 0.042, Y * 0.042, Z * 0.061, amber, 18)
for i in (-1, 1):
    oval(p + Z * 0.061 * i, 0.047 * X, 0.047 * Y, 0.023 * Z, brass, 18)
    ring(p + Z * 0.059 * i, X * 0.049, Y * 0.049, 0.0041, gold)
for j in range(8):
    d = pt(0.052 * sin(j * tau / 8), 0.052 * cos(j * tau / 8), 0)
    tube(
        lambda t: p + d * (0.842 + 0.179 * sin(t * pi)) + Z * 0.063 * (2 * t - 1),
        0.0036,
        brass,
        13,
    )
# The far wing sprouts directly from the shoulder. A low mantle of
# quills on the other side fills the bridge to the first flight row.
brush.bone = "Wing.-1"
for k in range(8):
    q = wings["-1"][0].lerp(wings["-1"][1], k / 7)
    plume(
        q + toward * 0.061,
        q + pt(-0.117, 0.036, 0.103 + 0.049 * cos(k)),
        0.044,
        pt(0.009, 0.041, 0.045),
    )
    plume(
        q - toward * 0.074,
        q + pt(-0.095, -0.107, -0.168 + 0.054 * cos(k)),
        0.041,
        pt(-0.031, -0.029, 0.027),
    )
brush.bone = "Spine"
for j in range(9):
    q = pt(-0.169 - 0.024 * cos(j), 0.044 + 0.009 * j, 1.608 - 0.046 * j)
    plume(q, q + pt(-0.03, 0.089, -0.157), 0.038, pt(-0.019, 0.009, 0.012), True)
for j in range(10):
    a = pt(0.17 - 0.007 * j, 0.074 + 0.006 * j, 1.592 - 0.034 * j)
    taper(lambda t: a + pt(0.046 * sin(t * pi), 0.004, 0.078 * t), 0.007, bone, 9)
for j in range(2):
    tube(
        lambda t: pt(
            -0.161 + 0.147 * j,
            0.175 + 0.054 * t,
            1.152 - 0.083 * t - 0.026 * sin(t * pi),
        ),
        0.0043,
        brass,
    )
bpy.ops.object.select_all(action="DESELECT")
for obj in pieces + [body]:
    obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
finish(body, rig, None)
# Under the robe the feet articulate independently. Correct the
# lowest weighted vertex per panel to avoid losing its torn hem.
low = {f"Hem.{j}": [] for j in range(9)}
for v in body.data.vertices:
    if v.co.z > 0.476:
        continue
    for w in v.groups:
        n = body.vertex_groups[w.group].name
        if n in low:
            low[n].append(v.co.copy() - rig.data.bones[n].head_local)


def pose(name, t, p, key, beat):
    def solve(a, b, c, dest, pole):
        radius = (b - a).length + (c - b).length - 0.0002
        axis = (dest - a).normalized()
        span = max(
            abs((b - a).length - (c - b).length) + 0.001, min(radius, (dest - a).length)
        )
        dest = a + span * axis
        edge = (pole - axis * axis.dot(pole)).normalized()
        along = ((b - a).length_squared - (c - b).length_squared + span**2) / (2 * span)
        joint = (
            a
            + axis * along
            + edge * sqrt(max(0.000001, (b - a).length_squared - along * along))
        )
        return (
            (b - a).rotation_difference(joint - a),
            (c - b).rotation_difference(dest - joint),
            dest,
        )

    walk = float(name == "Move")
    stride = walk * sin(p)
    lift = walk * cos(p)
    breath = float(name == "Idle") * sin(p * 2)
    # Wait for the child. First study the acorn, then check the
    # empty bank and turn away from the voice of Nabroth.
    wonder = beat("Idle", 0.021, 0.184, 0.277, 0.441)
    listen = beat("Idle", 0.219, 0.386, 0.478, 0.611)
    deny = beat("Idle", 0.467, 0.604, 0.712, 0.827)
    sigh = beat("Idle", 0.678, 0.803, 0.864, 0.981)
    blink = beat("Idle", 0.203, 0.219, 0.236, 0.267) + beat(
        "Idle", 0.664, 0.687, 0.694, 0.727
    )
    # Draw the payment to the heart. The pale wing closes around
    # it and then unfurls. A phantom shoot crosses to the other bank.
    hide = beat("Attack", 0.026, 0.197, 0.283, 0.421)
    fold = beat("Attack", 0.104, 0.267, 0.324, 0.479)
    plant = beat("Attack", 0.211, 0.462, 0.614, 0.941)
    fan = beat("Attack", 0.261, 0.416, 0.489, 0.642)
    openhand = beat("Attack", 0.328, 0.479, 0.59, 0.763)
    cast = beat("Attack", 0.371, 44 / 84, 0.531, 0.794)
    returnwing = beat("Attack", 0.491, 0.625, 0.694, 0.829)
    gather = beat("Attack", 0.679, 0.811, 0.878, 0.976)
    # The oar braces against a blow from the right; one wing
    # recoils first and the bell swings past the stem.
    shock = beat("Hit", 0.003, 0.147, 0.191, 0.412)
    shelter = beat("Hit", 0.086, 0.332, 0.463, 0.758)
    righting = beat("Hit", 0.35, 0.579, 0.692, 0.947)
    # Raise the bell. Turn to the boat and hold out the first fare.
    chime = beat("Victory", 0.019, 0.179, 0.231, 0.394)
    swing = beat("Victory", 0.143, 0.308, 0.391, 0.563)
    welcome = beat("Victory", 0.329, 0.53, 0.652, 0.809)
    keep = beat("Victory", 0.511, 0.687, 0.749, 0.921)
    shore = beat("Victory", 0.733, 0.954)
    # The bank recedes. One leg buckles, he steadies the lamp with
    # his wrist, then bows his head under the folded white pinions.
    fail = beat("Yield", 0.009, 0.143, 0.176, 0.322)
    sag = beat("Yield", 0.137, 0.397)
    appeal = beat("Yield", 0.249, 0.4, 0.482, 0.66)
    kneel = beat("Yield", 0.469, 0.769)
    cover = beat("Yield", 0.572, 0.921)
    lean = (
        0.083 * stride
        - 0.047 * wonder
        + 0.076 * listen
        - 0.086 * deny
        - 0.041 * sigh
        + 0.105 * hide
        - 0.162 * openhand
        + 0.071 * returnwing
        - 0.117 * shock
        + 0.192 * shelter
        - 0.137 * righting
        + 0.156 * chime
        - 0.061 * swing
        - 0.122 * welcome
        + 0.076 * keep
        - 0.052 * shore
        - 0.181 * fail
        + 0.089 * appeal
        - 0.162 * cover
    )
    pitch = (
        0.023 * breath
        + 0.093 * walk
        + 0.098 * wonder
        - 0.071 * listen
        + 0.051 * deny
        + 0.117 * sigh
        - 0.12 * hide
        + 0.177 * fold
        + 0.301 * openhand
        + 0.101 * returnwing
        - 0.073 * gather
        - 0.256 * shock
        + 0.147 * shelter
        + 0.073 * righting
        - 0.168 * chime
        - 0.107 * swing
        - 0.093 * welcome
        + 0.127 * keep
        - 0.051 * shore
        + 0.124 * fail
        + 0.087 * sag
        - 0.203 * appeal
        + 0.286 * kneel
        + 0.181 * cover
    )
    twist = (
        -0.134 * stride
        - 0.073 * wonder
        + 0.216 * listen
        - 0.233 * deny
        - 0.19 * hide
        - 0.139 * fold
        + 0.231 * openhand
        + 0.133 * returnwing
        - 0.114 * gather
        + 0.197 * shock
        + 0.209 * shelter
        - 0.148 * righting
        + 0.191 * chime
        + 0.141 * swing
        - 0.287 * welcome
        - 0.11 * keep
        - 0.165 * shore
        - 0.282 * fail
        + 0.193 * appeal
        - 0.21 * cover
    )
    spine = Q(Z, twist) @ Q(Y, lean) @ Q(X, pitch)
    feet = {}
    for s, (a, k, f) in legs.items():
        side = int(s)
        step = plant if side > 0 else sag
        feet[s] = f + pt(
            side * (0.042 * kneel + 0.054 * step),
            side * 0.219 * step + side * 0.201 * stride,
            0.094 * sin(pi * step) ** 2 + 0.122 * max(0, side * lift) ** 2,
        )
    shift = pt(
        -0.044 * stride
        + 0.016 * listen
        - 0.033 * deny
        + 0.056 * hide
        - 0.036 * plant
        + 0.074 * shelter
        - 0.059 * righting
        + 0.043 * chime
        - 0.069 * welcome
        - 0.054 * sag
        - 0.047 * kneel,
        0.034 * walk
        + 0.031 * wonder
        - 0.053 * fold
        + 0.173 * plant
        + 0.044 * openhand
        - 0.091 * shock
        + 0.063 * righting
        - 0.045 * chime
        + 0.051 * keep
        - 0.091 * sag,
        0.012 * breath
        - 0.024 * walk
        - 0.021 * walk * cos(p * 2)
        - 0.032 * deny
        - 0.029 * sigh
        - 0.073 * fold
        - 0.053 * plant
        - 0.042 * openhand
        - 0.101 * shelter
        - 0.055 * righting
        - 0.033 * keep
        - 0.067 * fail
        - 0.163 * sag
        - 0.187 * kneel,
    )
    for s, (a, k, f) in legs.items():
        u = feet[s] - a - shift
        r = (k - a).length + (f - k).length - 0.002
        shift.z += min(0, u.z + sqrt(max(0.001, r * r - u.x**2 - u.y**2)))
    key("Root", Q(), shift)
    key("Spine", spine)
    nod = (
        -0.122
        + 0.034 * breath
        + 0.099 * walk
        + 0.327 * wonder
        - 0.061 * listen
        + 0.134 * deny
        + 0.234 * sigh
        + 0.171 * hide
        + 0.084 * fold
        + 0.104 * openhand
        + 0.063 * returnwing
        + 0.297 * gather
        - 0.32 * shock
        + 0.195 * shelter
        + 0.093 * righting
        - 0.087 * chime
        + 0.107 * swing
        - 0.101 * welcome
        + 0.328 * keep
        - 0.047 * shore
        + 0.181 * fail
        + 0.169 * sag
        - 0.253 * appeal
        + 0.173 * kneel
        + 0.212 * cover
    )
    turn = (
        -0.189
        - 0.143 * stride
        - 0.137 * wonder
        + 0.594 * listen
        - 0.173 * deny
        + 0.092 * sigh
        + 0.211 * hide
        + 0.196 * openhand
        + 0.271 * shock
        - 0.161 * shelter
        + 0.273 * chime
        + 0.492 * swing
        - 0.23 * welcome
        - 0.076 * keep
        - 0.213 * shore
        - 0.147 * fail
        + 0.324 * appeal
        - 0.046 * cover
    )
    head = Q(Z, turn) @ Q(Y, -0.068 - 0.341 * lean) @ Q(X, nod)
    key("Head", spine.inverted() @ head)
    key(
        "Jaw",
        Q(
            X,
            0.017 * breath
            + 0.043 * wonder
            + 0.056 * listen
            + 0.114 * cast
            + 0.077 * shock
            + 0.061 * welcome
            + 0.121 * appeal,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            0.102 * breath
            + 0.119 * stride
            + 0.193 * listen
            - 0.151 * deny
            - 0.139 * hide
            + 0.811 * cast
            - 0.241 * returnwing
            + 0.157 * shock
            - 0.179 * righting
            + 0.351 * welcome
            - 0.131 * keep
            + 0.313 * appeal
            - 0.14 * cover,
        )
        @ Q(X, -nod * 0.46),
    )
    key(
        "Braid",
        Q(
            X,
            0.117 * stride
            + 0.052 * breath
            + 0.083 * deny
            - 0.086 * hide
            - 0.153 * openhand
            + 0.049 * gather
            + 0.143 * shock
            - 0.197 * righting
            + 0.146 * swing
            - 0.104 * welcome
            - 0.107 * fail
            - 0.261 * cover,
        )
        @ Q(Y, lean * 0.347),
    )
    key(
        "Lamp",
        Q(
            X,
            -0.297
            - 0.223 * lift
            - 0.073 * breath
            - 0.123 * deny
            - 0.31 * fold
            - 0.367 * plant
            + 0.14 * cast
            - 0.164 * returnwing
            - 0.239 * shock
            + 0.13 * righting
            - 0.173 * chime
            - 0.156 * keep
            - 0.176 * fail
            - 0.277 * kneel,
        )
        @ Q(Y, -0.716 * twist),
    )
    for s, (a, k, f) in legs.items():
        side = int(s)
        up, lower, _ = solve(
            a,
            k,
            f,
            feet[s] - shift,
            toward + X * side * (0.103 + 0.233 * plant + 0.543 * sag + 0.61 * kneel),
        )
        key("Thigh." + s, up)
        key("Shin." + s, up.inverted() @ lower)
        key("Foot." + s, lower.inverted())
        key(
            "Brow." + s,
            Q(
                Y,
                side
                * (
                    0.093 * wonder
                    + 0.071 * listen
                    - 0.098 * deny
                    + 0.171 * cast
                    + 0.14 * shock
                    - 0.121 * welcome
                    + 0.119 * appeal
                ),
            ),
        )
        key("Lid." + s, Q(), -Z * (0.0067 * blink + 0.0047 * shock + 0.0057 * cover))
        a, e, h = arms[s]
        if side < 0:
            dest = h + pt(
                0.053 * stride
                + 0.166 * wonder
                - 0.059 * listen
                + 0.09 * deny
                + 0.284 * hide
                + 0.122 * fold
                + 0.317 * openhand
                + 0.079 * gather
                + 0.116 * shock
                + 0.244 * shelter
                - 0.09 * righting
                + 0.138 * chime
                - 0.196 * welcome
                + 0.036 * keep
                - 0.121 * shore
                - 0.074 * fail
                + 0.114 * appeal
                + 0.276 * cover,
                0.117 * stride
                - 0.103 * wonder
                + 0.066 * listen
                - 0.116 * deny
                - 0.173 * hide
                + 0.083 * plant
                + 0.445 * openhand
                + 0.197 * returnwing
                - 0.173 * shock
                - 0.196 * shelter
                + 0.059 * righting
                - 0.079 * chime
                - 0.041 * welcome
                + 0.119 * keep
                + 0.167 * appeal
                - 0.216 * cover,
                0.032 * breath
                - 0.074 * walk
                + 0.121 * wonder
                + 0.067 * listen
                + 0.077 * deny
                - 0.062 * sigh
                + 0.149 * hide
                + 0.168 * fold
                + 0.041 * openhand
                - 0.089 * returnwing
                + 0.113 * gather
                + 0.193 * shock
                + 0.061 * shelter
                - 0.108 * righting
                + 0.114 * chime
                + 0.241 * welcome
                + 0.189 * keep
                + 0.064 * shore
                - 0.167 * fail
                - 0.134 * sag
                + 0.231 * appeal
                - 0.194 * kneel
                + 0.104 * cover,
            )
            orient = Q(
                Z,
                -0.254
                + 0.233 * stride
                + 0.489 * hide
                + 0.31 * openhand
                + 0.133 * shelter
                - 0.17 * welcome
                + 0.174 * cover,
            ) @ Q(
                X,
                -0.031 * breath
                - 0.14 * wonder
                + 0.143 * deny
                - 0.186 * hide
                + 0.26 * cast
                + 0.173 * shock
                - 0.271 * welcome
                + 0.193 * fail
                - 0.119 * cover,
            )
        else:
            orient = (
                Q(Z, 0.106 * stride - 0.19 * chime + 0.17 * welcome)
                @ Q(
                    X,
                    -0.151 * stride
                    - 0.124 * deny
                    + 0.139 * hide
                    - 0.221 * openhand
                    + 0.131 * returnwing
                    + 0.298 * shock
                    - 0.219 * righting
                    + 0.372 * chime
                    - 0.212 * swing
                    - 0.152 * welcome
                    + 0.127 * keep
                    - 0.161 * fail
                    + 0.204 * appeal
                    - 0.491 * kneel,
                )
                @ Q(
                    Y,
                    0.079 * breath
                    + 0.117 * stride
                    + 0.128 * listen
                    + 0.144 * fold
                    + 0.198 * cast
                    - 0.171 * shock
                    + 0.214 * shelter
                    + 0.211 * chime
                    - 0.163 * swing
                    + 0.247 * welcome
                    + 0.341 * fail
                    + 0.461 * kneel,
                )
            )
            dest = h + pt(
                0.046 * stride
                + 0.067 * listen
                + 0.049 * hide
                + 0.103 * openhand
                + 0.071 * returnwing
                - 0.063 * shock
                + 0.063 * righting
                + 0.089 * chime
                - 0.051 * welcome
                + 0.071 * fail
                + 0.146 * kneel,
                0.103 * stride
                + 0.089 * deny
                + 0.127 * hide
                - 0.133 * openhand
                + 0.224 * shock
                + 0.131 * shelter
                + 0.041 * righting
                + 0.177 * chime
                - 0.183 * swing
                + 0.146 * welcome
                + 0.097 * appeal
                - 0.107 * kneel,
                0.068 * walk
                + 0.021 * breath
                + 0.033 * wonder
                + 0.086 * listen
                + 0.068 * hide
                + 0.099 * openhand
                + 0.103 * shock
                + 0.071 * righting
                + 0.263 * chime
                + 0.137 * swing
                + 0.066 * welcome
                - 0.092 * fail
                - 0.131 * sag
                + 0.134 * appeal
                - 0.191 * kneel,
            )
            dest.z = max(dest.z, 0.014 - (orient @ (bottom - h)).z)
        target = hip + spine.inverted() @ (dest - hip - shift)
        u, l, w = solve(a, e, h, target, pt(side * 0.563, -0.971, -0.594))
        key("Arm." + s, u)
        key("Forearm." + s, u.inverted() @ l)
        key("Hand." + s, (spine @ l).inverted() @ orient)
        actual = hip + shift + spine @ (w - hip)
        key(
            "Drape." + s,
            orient.inverted()
            @ Q(
                X,
                0.189 * stride
                + 0.056 * breath
                + 0.271 * fold
                + 0.312 * openhand
                - 0.123 * returnwing
                + 0.194 * shelter
                - 0.141 * righting
                + 0.174 * chime
                + 0.174 * welcome
                + 0.314 * fail
                + 0.537 * kneel,
            )
            @ Q(
                Y,
                side
                * (
                    -0.177 * stride
                    - 0.101 * deny
                    - 0.143 * openhand
                    - 0.191 * chime
                    - 0.143 * welcome
                    - 0.286 * sag
                ),
            ),
        )
        if side > 0:
            key("Oar")
            key(
                "Bell",
                orient.inverted()
                @ Q(
                    X,
                    0.167 * lift
                    - 0.071 * breath
                    - 0.134 * listen
                    + 0.233 * deny
                    + 0.431 * hide
                    - 0.411 * cast
                    + 0.319 * returnwing
                    - 0.543 * shock
                    + 0.316 * righting
                    - 0.71 * chime
                    + 0.747 * swing
                    - 0.314 * keep
                    + 0.53 * fail
                    - 0.116 * cover,
                ),
            )
        else:
            key("Acorn")
            seed = actual + orient @ (acorn - h)
            end = seed.lerp(pt(0, 2.036, 1.066), cast) + Z * 0.167 * sin(cast * pi)
            key("Sprout", orient @ Q(Y, cast * 4.361), end - shift - acorn)

            def grow(n, size):
                bone = rig.pose.bones[n]
                bone.scale = V((size,) * 3)
                bone.keyframe_insert("scale", frame=round(t * 84))

            if name == "Attack":
                grow("Sprout", 1 + 2.71 * cast)
            for j in range(8):
                if name == "Attack":
                    grow(f"Leaf.{j}", 1 + (2.98 - 0.124 * j) * cast)
                a = tau * j / 8
                center = acorn + pt(0.013 * cos(a), 0.013 * sin(a), 0.019)
                angle = a + cast * 4.287
                offset = pt(0.109 * cos(angle), -0.091 * (j + 1), 0.109 * sin(angle))
                leaf = seed + orient @ (center - acorn)
                point = leaf.lerp(end + offset, cast)
                key(
                    f"Leaf.{j}",
                    orient @ Q(Y, angle * cast) @ Q(X, cast * 2.813),
                    point - center - shift,
                )
        flap = (
            0.096 * breath
            + 0.133 * lift
            + 0.109 * wonder
            - 0.219 * listen
            + 0.106 * deny
            + 0.117 * hide
            - 0.31 * fold
            + 0.284 * fan
            + 0.162 * openhand
            - 0.297 * returnwing
            + 0.089 * gather
            + 0.141 * shock
            - 0.324 * shelter
            + 0.194 * righting
            + 0.298 * chime
            - 0.173 * swing
            + 0.416 * welcome
            - 0.091 * keep
            + 0.122 * shore
            - 0.173 * fail
            + 0.094 * sag
            + 0.307 * appeal
            + 0.162 * cover
        )
        close = (
            0.106 * stride
            + 0.101 * wonder
            - 0.064 * listen
            + 0.168 * deny
            + 0.186 * hide
            + 0.303 * fold
            - 0.194 * fan
            - 0.081 * openhand
            + 0.181 * returnwing
            + 0.241 * shock
            + 0.126 * shelter
            - 0.166 * righting
            + 0.179 * swing
            - 0.274 * welcome
            + 0.233 * fail
            - 0.226 * appeal
            + 0.112 * sag
            + 0.175 * cover
        )
        key("Wing." + s, Q(Y, -side * flap) @ Q(Z, -side * close))
        key(
            "Elbow." + s,
            Q(Y, -side * (0.371 * flap + 0.16 * stride + 0.154 * cast))
            @ Q(Z, -side * (0.426 * close + 0.147 * returnwing + 0.16 * cover)),
        )
        key(
            "Fan." + s,
            Q(
                Y,
                -side
                * (
                    0.41 * flap
                    + 0.111 * stride
                    + 0.158 * fold
                    + 0.101 * openhand
                    + 0.132 * chime
                    + 0.383 * kneel
                ),
            )
            @ Q(X, 0.237 * close - 0.641 * pitch),
        )
        for k in range(3):
            key(
                f"Pinion.{s}.{k}",
                Q(
                    Y,
                    -side
                    * (
                        0.17 * flap
                        + 0.099 * stride
                        + 0.119 * cast
                        + 0.073 * chime
                        + 0.191 * kneel
                    )
                    * (k + 1)
                    / 3,
                )
                @ Q(X, 0.076 * (k - 1) * close),
            )
    for j in range(9):
        n = f"Hem.{j}"
        a = 0.274 + (tau - 0.548) * (j + 0.5) / 9
        flare = (
            0.027
            + 0.093 * walk
            + 0.067 * deny
            + 0.129 * plant
            + 0.131 * cast
            + 0.113 * shock
            + 0.079 * chime
            + 0.149 * welcome
            + 0.216 * sag
            + 0.33 * kneel
        )
        q = (
            Q(
                X,
                -flare * cos(a)
                + 0.111 * stride * sin(a)
                + 0.057 * hide
                + 0.074 * openhand
                - 0.089 * returnwing
                + 0.058 * breath,
            )
            @ Q(Y, -flare * sin(a) - 0.194 * lean)
            @ Q(Z, -0.147 * twist)
        )
        z = rig.data.bones[n].head_local.z + shift.z + min((q @ v).z for v in low[n])
        key(n, q, Z * max(0, 0.011 - z))


bake(rig, (118, 44, 84, 23, 99, 82), pose)
