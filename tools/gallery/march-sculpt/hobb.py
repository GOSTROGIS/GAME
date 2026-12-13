"""Hobb Marr, Driver of the Stationary Office. Blender 4.3, -- model.glb.

The wheel is free of the cart. Two grips remain locked to the iron tyre
while his elbows solve against its changing tilt, yaw and height.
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
rig = bpy.data.objects.new("Hobb", bpy.data.armatures.new("Office"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Hobb", bpy.data.meshes.new("Driver"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Ward", "ARMATURE").object = rig
brush = portrait(rig)
rng = random.Random(62473)
toward = -Y
right = X
front = paint(
    "Shade",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/remaining-hands/hobb-marr-shade-driver-v1.png",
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
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / (2000 / 3),
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 1000,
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
iris = pigment("Topaz", (0.073, 0.041, 0.019), 0.214)
shine = pigment("Tear", (0.962, 0.853, 0.664), 0.211)
shine.use_nodes = True
node = shine.node_tree.nodes["Principled BSDF"]
node.inputs["Emission Color"].default_value = (0.89, 0.831, 0.691, 1)
node.inputs["Emission Strength"].default_value = 0.24
gold = pigment("Filigree", (0.219, 0.146, 0.089), 0.411, 0.608)
brass = pigment("Lacquer", (0.082, 0.054, 0.037), 0.426, 0.616)
cloth = pigment("Habit", (0.007, 0.006, 0.009))
thread = pigment("Orphrey", (0.106, 0.067, 0.042))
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


skin = pigment("Ash", (0.226, 0.121, 0.069), 0.598)
lips = pigment("Bruise", (0.161, 0.056, 0.036))
crease = pigment("Umber", (0.081, 0.037, 0.024))
eye_white = pigment("Mist", (0.276, 0.231, 0.167), 0.524)
marrow = pigment("Bone", (0.224, 0.169, 0.129))
shadow = pigment("Hollow", (0.027, 0.014, 0.012))

dark_iron = pigment("Oxide", (0.044, 0.041, 0.047), 0.467, 0.731)


hair = [
    pigment("Pewter " + str(j), (0.086 * k, 0.069 * k, 0.056 * k))
    for j, k in enumerate([0.115, 0.241, 0.493, 0.871, 1.47, 2.37])
]
hip = pt(0, 0, 0.958)
neck = pt(0, 0.274, 1.525)
skull = pt(0, 0.373, 1.646)
hub = pt(0, 0.841, 0.624)
radius = 0.566
place("Root", hip - Z * 0.121, hip)
place("Spine", hip, neck, "Root")
place("Head", neck, skull, "Spine")
place("Jaw", skull + pt(0, 0.029, -0.037), skull + pt(0, 0.081, -0.088), "Head")
place("Wheel", hub, hub + Z * radius, "Root")
place("Hub", hub + toward * 0.111, hub + toward * 0.16, "Wheel")
place("Pouch", pt(-0.196, 0, 0.987), pt(-0.244, -0.016, 0.76), "Root")
legs = {}
arms = {}
for i in (-1, 1):
    s = str(i)
    b = hip + X * i * 0.105
    k = pt(0.163 * i, 0.036 if i < 0 else 0.307, 0.528)
    f = pt(0.206 * i, -0.198 if i < 0 else 0.167, 0.105)
    legs[s] = b, k, f
    place("Thigh." + s, b, k, "Root")
    place("Shin." + s, k, f, "Thigh." + s)
    place("Boot." + s, f, f + toward * 0.156 - 0.091 * Z, "Shin." + s)
    a = pt(0.208 * i, 0.219, 1.436)
    e = pt(0.377 * i, 0.448, 1.211)
    h = hub + pt(i * 0.202, -0.082, 0.56)
    arms[s] = a, e, h
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, h, "Arm." + s)
    place("Hand." + s, h, h + toward * 0.109, "Wheel")
    p = skull + pt(i * 0.033, 0.073, 0.017)
    place("Lid." + s, p, p - Z * 0.023, "Head")
    p = skull + pt(i * 0.026, 0.081, 0.026)
    place("Brow." + s, p, p + X * i * 0.033, "Head")
for j in range(7):
    a = 0.57 + (tau - 1.14) * (j + 0.5) / 7
    p = pt(0.192 * sin(a), 0.166 * cos(a), 1.033)
    place(f"Tail.{j}", p, p - Z * 0.528, "Root")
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


# Heavy malar planes, a bony bridge and a blunt, working jaw.
# Sweep one continuous surface from the squared chin to the crown.
brush.bone = "Head"


def bump(x, z, c, h, w, d):
    return exp(-(((x - c) / w) ** 2) - ((z - h) / d) ** 2)


def relief(x, z):
    a = abs(x)
    return (
        0.0066 * bump(a, z, 0.042, -0.017, 0.019, 0.011)
        - 0.0021 * bump(a, z, 0.043, -0.047, 0.017, 0.021)
        - 0.0032 * bump(a, z, 0.031, -0.012, 0.017, 0.008)
        - 0.0054 * bump(a, z, 0.032, 0.002, 0.018, 0.009)
        + 0.0119 * bump(a, z, 0.028, 0.017 + 0.157 * a, 0.026, 0.009)
        + 0.004 * bump(a, z, 0.009, 0.026, 0.005, 0.016)
        + 0.022 * bump(a, z, 0.001, -0.006, 0.0094, 0.027)
        + 0.025 * bump(x, z, 0, -0.026, 0.011, 0.012)
        + 0.011 * bump(a, z, 0.012, -0.03, 0.006, 0.007)
        + 0.006 * bump(a, z, 0.019, -0.043, 0.01, 0.013)
        + 0.002 * bump(a, z, 0.006, -0.045, 0.004, 0.008)
        - 0.0021 * bump(a, z, 0.026 - 0.61 * (z + 0.051), -0.046, 0.004, 0.014)
        + 0.008 * bump(a, z, 0.005, -0.057, 0.023, 0.013)
        - 0.005 * bump(a, z, 0.002, -0.068, 0.016, 0.006)
        + 0.014 * bump(a, z, 0.001, -0.086, 0.029, 0.014)
        - 0.003 * bump(a, z, 0.002, -0.085, 0.004, 0.011)
        - 0.004 * bump(a, z, 0.009, 0.029, 0.002, 0.014)
        + 0.00048 * sin(282 * x + cos(77 * z)) * cos(227 * z + 8 * x)
    )


def skull_profile(z):
    return at(
        (z + 0.109) / 0.218,
        [
            (0.002, 0.006, 0.049),
            (0.048, 0.054, 0.031),
            (0.066, 0.068, 0.012),
            (0.069, 0.075, 0.006),
            (0.071, 0.081, 0.003),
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
        362 + 3.1 * cos(tau * 7 * u + v * 19) + 1.4 * sin(v * 41),
        189 + 2.1 * sin(tau * 5 * u + v * 17) + 1.4 * cos(v * 24),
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
            + (0.0042 + 0.0092 * v) * sin(a) * (1 - 0.43 * cos(a) ** 2)
            + 0.00148 * cos(a)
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
        lambda u, v: (363 + 2.41 * cos(tau * u), 188 + 3.2 * v),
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
    q = eye + pt(-0.0017 - side * 0.00048, 0.0082, -0.00103)
    oval(q, axis * 0.356, Y * 0.0028, Z * 0.00468, iris, 19)
    oval(q + toward * 0.0017, axis * 0.217, Y * 0.00163, Z * 0.00284, deep, 16)
    bead(q + pt(-0.00109, 0.00363, 0.00117), 0.00091, shine)
    ridge(lambda t: socket(0.51 + 0.48 * t, 0), 0.00029, skin, 26)
    ridge(lambda t: socket(0.516 + 0.483 * t, 0.211), 0.00027, crease)
    for j in range(3):
        ridge(
            lambda t: socket(0.527 + 0.391 * t, 0.427 + 0.207 * j), 0.00023, crease, 18
        )
        ridge(
            lambda t: skinpoint(
                side * (0.048 + 0.014 * t), 0.004 - 0.003 * j - 0.003 * j * t
            ),
            0.00037,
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
        lambda u, v: (360 + 3 * sin(u * pi), 187 + 3.5 * v),
    )
    ridge(lambda t: socket(0.007 + 0.486 * t, 0.026) + toward * 0.0011, 0.00071, crease)
    brush.bone = "Brow." + s

    def brow(t):
        return skinpoint(
            side * (0.006 + 0.053 * t), 0.011 + 0.012 * sin(2.39 * t) - 0.001 * t
        )

    ridge(brow, 0.0053, crease, 23)
    for j in range(51):
        u = rng.uniform(0.012, 0.892)
        taper(
            lambda t: brow(u + 0.119 * t)
            + pt(0, 0.002, 0.002 * sin(t * pi) + 0.002 * cos(j)),
            0.00127,
            rng.choice(hair[2:]),
            5,
        )
    brush.bone = "Head"
    # Alar crease, a narrow lip fold and the gaunt planes beside it.
    p = skinpoint(0.011 * side, -0.031) - toward * 0.0011

    oval(
        p + pt(-0.001 * side, 0.0016, -0.0034),
        X * 0.0033,
        Y * 0.0018,
        Z * 0.00191,
        shadow,
        16,
    )
    ridge(
        lambda t: skinpoint(
            side * (0.015 + 0.011 * t + 0.002 * sin(t * pi)), -0.029 - 0.034 * t
        ),
        0.00039,
        crease,
        21,
    )
    ridge(
        lambda t: skinpoint(
            side * (0.042 + 0.009 * t - 0.001 * sin(4 * t)), -0.026 - 0.018 * t
        ),
        0.00034,
        skin,
        17,
    )
    ridge(
        lambda t: skinpoint(side * (0.004 + 0.006 * sin(t * pi)), 0.009 + 0.033 * t),
        0.00061,
        crease,
    )
    for j in range(22):
        x = side * rng.uniform(0.036, 0.051)
        z = rng.uniform(-0.059, -0.023)
        bead(
            skinpoint(x, z),
            rng.uniform(0.00031, 0.00082),
            rng.choice([skin, crease, crease]),
        )
    # Pinched helix, bifurcating antihelix and tragus lean forward.
    base = skull + pt(side * 0.074, 0.014, -0.011)
    across = pt(side * 0.51, -0.86, 0)
    normal = pt(side * 0.86, 0.51, 0)

    def ear(x, y, z):
        return base + across * x + normal * y + Z * z

    oval(base, across * 0.014, normal * 0.009, Z * 0.026, skin, 22)
    oval(
        ear(0.001, 0.007, 0.002), across * 0.011, normal * 0.0036, Z * 0.019, crease, 19
    )
    oval(
        ear(-0.003, 0.011, -0.003),
        across * 0.005,
        normal * 0.0016,
        Z * 0.007,
        shadow,
        15,
    )
    helix = [
        ear(-0.008, 0.011, 0.006),
        ear(-0.012, 0.009, 0.019),
        ear(-0.006, 0.007, 0.025),
        ear(0.007, 0.006, 0.023),
        ear(0.014, 0.006, 0.013),
        ear(0.012, 0.007, -0.002),
        ear(0.008, 0.008, -0.014),
        ear(0.001, 0.007, -0.023),
        ear(-0.006, 0.004, -0.019),
    ]
    tube(lambda t: wave(helix, t), lambda t: 0.0027 + 0.0009 * sin(t * 9), skin, 34)
    inner = [
        ear(-0.003, 0.01, -0.017),
        ear(0.004, 0.011, -0.009),
        ear(0.005, 0.012, 0.001),
        ear(-0.001, 0.011, 0.009),
        ear(-0.007, 0.009, 0.013),
    ]
    ridge(lambda t: wave(inner, t), 0.0028, skin, 21)
    ridge(
        lambda t: ear(0.003 + 0.003 * sin(pi * t), 0.011, 0.004 + 0.016 * t),
        0.0023,
        skin,
        11,
    )
    oval(ear(-0.009, 0.011, -0.003), across * 0.004, normal * 0.0036, Z * 0.0065, skin)
    oval(ear(-0.001, 0.006, -0.021), across * 0.0066, normal * 0.006, Z * 0.0074, skin)
for j in range(3):

    def furrow(t):
        x = 0.086 * t - 0.043
        return skinpoint(x, 0.037 + 0.008 * j + 2.3 * x * x + 0.0012 * sin(t * 11 + j))

    ridge(furrow, 0.00046, crease, 29)
    ridge(lambda t: furrow(t) + Z * 0.0012, 0.00031, skin, 29)


def mouth(t):
    x = 0.058 * t - 0.029
    return skinpoint(
        x, -0.056 - 0.008 * (2 * t - 1) ** 2 + 0.0013 * sin(3 * t * pi) ** 2
    )


ridge(lambda t: mouth(t) + pt(0, 0.001, 0.002), 0.0034, lips, 29)
ridge(lambda t: mouth(t) + pt(0, 0.0024, -0.001), 0.0017, shadow, 29)
brush.bone = "Jaw"
ridge(lambda t: mouth(t) + pt(0, 0.0012, -0.0041), 0.0032, crease, 29)
ridge(lambda t: mouth(t) + pt(0, 0.0043, -0.0037), 0.00079, skin, 21)
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        neck - 0.102 * Z - toward * 0.072,
        skull + 0.009 * Z,
        lambda u, v: 0.054 + 0.003 * cos(8 * v * tau + 2 * u) + 0.005 * sin(6 * u),
    ),
    35,
    38,
    front,
    lambda u, v: (363 + 3 * sin(v * tau), 202 - 5 * u),
)
brush.bone = "Head"
# Short, mixed grey stubble. The chin is denser than his cheeks.
for j in range(1462):
    z = rng.uniform(-0.099, -0.023)
    x = rng.uniform(-0.066, 0.066)
    if (
        abs(x) > 0.954 * skull_profile(z)[0]
        or z > -0.067
        and abs(x) < 0.029
        or z > -0.077 + abs(x) * 0.532
    ):
        continue
    p = skinpoint(x, z)
    length = rng.uniform(0.004, 0.013) * (1 if z < -0.071 else 0.644)
    taper(
        lambda t: p
        + pt(
            -0.32 * x * length * 17 * t + 0.0011 * sin(3 * t + j) * t,
            length * (0.35 * sin(t * 2) + 0.11 * t),
            -t * length,
        ),
        rng.uniform(0.00075, 0.00164),
        rng.choice(hair[:5]),
        4,
    )
for side in (-1, 1):
    for j in range(72):
        x = rng.uniform(0.002, 0.026) * side
        z = rng.uniform(-0.051, -0.041) - 0.009 * (x / 0.026) ** 2
        p = skinpoint(x, z)
        taper(
            lambda t: p + pt(0.006 * side * t, 0.0038 * sin(2 * t), -0.009 * t),
            0.00114,
            rng.choice(hair[:5]),
            4,
        )


# Ears exposed below the grey temples. The cap has a raised welt,
# a flattened, sagging crown, stitched peak and twin strap anchors.
def crop(u, v):
    a = 1.071 + (tau - 2.142) * u
    low = 0.031 - 0.098 * abs(sin(pi * u)) ** 0.374
    z = 0.061 + (low - 0.061) * v
    w, d, y = skull_profile(z)
    return skull + pt((w + 0.005) * sin(a), y + (d + 0.006) * cos(a), z)


brush.grid("Crop", crop, 65, 27, hair[1])
for j in range(132):
    u = j / 132
    taper(
        lambda t: crop(u + 0.009 * sin(t * 3), t)
        + pt(
            0.003 * sin(1 + 4 * u),
            0.003 * cos(1 + 4 * u),
            -(0.009 + 0.009 * sin(j * 67)) * t * t,
        ),
        0.00291,
        rng.choice(hair[:5]),
        7,
    )
for side in (-1, 1):
    for j in range(34):
        p = skull + pt(side * 0.066, rng.uniform(0.027, 0.046), 0.041)
        taper(
            lambda t: p + pt(0.009 * side * sin(2.4 * t), -0.006 * t, -0.044 * t),
            0.0019,
            rng.choice(hair),
            8,
        )


def crown(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.079, 0.092, 0.042),
            (0.085, 0.098, 0.047),
            (0.086, 0.097, 0.072),
            (0.095, 0.108, 0.083),
            (0.099, 0.109, 0.094),
            (0.094, 0.103, 0.111),
            (0.081, 0.097, 0.121),
            (0.054, 0.067, 0.126),
            (0.0003, 0.0003, 0.129),
        ],
    )
    f = 0.0019 * cos(16 * a + 5 * v) * sin(pi * v)
    return skull + pt(
        (w + f) * sin(a),
        -0.006 + (d + f) * cos(a),
        z
        + (0.007 * cos(a) - 0.006 * sin(a) + 0.0016 * sin(8 * a + 8 * v)) * (1 - v**3),
    )


patch(
    "Road cap",
    crown,
    84,
    37,
    front,
    lambda u, v: (382 + 31 * sin(tau * u), 151 - 34 * v),
)
for v in (0.021, 0.067, 0.242, 0.378, 0.673):
    tube(lambda t: crown(t, v), 0.0025 if v in (0.021, 0.242) else 0.0014, leather, 68)
for i in range(8):
    ridge(lambda t: crown(i / 8, 0.371 + 0.619 * t), 0.00137, thread, 17)


def peak(u, v):
    a = (u - 0.5) * 2.69
    return crown(a / tau, 0.049) + pt(
        0.009 * v * sin(a),
        0.063 * v * cos(a) ** 1.5,
        -0.021 * v - 0.006 * sin(a) ** 2 + 0.006 * sin(pi * v),
    )


patch("Sunshade", peak, 47, 13, front, lambda u, v: (350 + 66 * u, 142 - 7 * v))
for v in (0.86, 1):
    tube(lambda t: peak(t, v), 0.0019, leather if v == 1 else brass, 48)
for side in (-1, 1):
    p = crown(side * 0.191, 0.142)
    oval(p, X * 0.005, Y * 0.008, Z * 0.009, brass, 17)
    ring(p + X * side * 0.004, Y * 0.006, Z * 0.006, 0.0014, gold)


def seam(fn, n, material=thread):
    tube(fn, 0.0019, material, n)
    for j in range(n // 2):
        ridge(lambda t: fn((2 * j + t) / n), 0.0024, gold, 4)


for s, (a, k, f) in legs.items():
    side = int(s)
    brush.bone = "Thigh." + s

    def hose(u, v):
        return (
            0.103
            - 0.031 * u
            + 0.003 * sin(17 * u + 5 * v)
            + 0.004 * cos(13 * tau * u + 11 * v) * u * u
        )

    patch(
        "Trousers",
        arc(a + Z * 0.06, k, hose),
        39,
        27,
        front,
        lambda u, v: (168 + 9 * sin(tau * v), 490 + 66 * u),
    )
    oval(k, X * 0.061, Y * 0.063, Z * 0.067, leather, 19)
    brush.bone = "Shin." + s

    def folds(u, v):
        r = at(
            u, [(0.062,), (0.063,), (0.067,), (0.061,), (0.049,), (0.044,), (0.047,)]
        )[0]
        return (
            r
            + 0.004 * sin(14 * tau * u + 7 * cos(tau * v))
            + 0.003 * cos(12 * tau * u + 6 * v)
        )

    calf = arc(k + Z * 0.013, f, folds)
    patch(
        "Gaiter",
        calf,
        62,
        29,
        front,
        lambda u, v: (334 + 14 * sin(tau * v), 579 + 71 * u),
    )
    for u in (0.013, 0.043, 0.81, 0.867):
        tube(lambda t: calf(u, t), 0.0031, leather, 28)
    seam(lambda t: calf(t, 0.5 + 0.25 * side), 43)
    for j in range(9):
        bead(calf(0.089 + j * 0.087, 0.5 + side * 0.232), 0.0038, dark_iron)
    brush.bone = "Boot." + s
    yaw = Q(Z, 0.279 * side - 0.041)

    def boot(u, v):
        a = tau * u
        w, d, y, z = at(
            v,
            [
                (0.002, 0.046, 0.039, 0),
                (0.055, 0.132, 0.057, 0),
                (0.056, 0.134, 0.058, 0.016),
                (0.049, 0.121, 0.059, 0.023),
                (0.048, 0.119, 0.057, 0.041),
                (0.046, 0.102, 0.048, 0.059),
                (0.044, 0.069, 0.023, 0.076),
                (0.043, 0.057, 0.008, 0.091),
                (0.044, 0.051, 0.003, 0.129),
            ],
        )
        return f + yaw @ pt(
            w * sin(a) * (1 + 0.111 * cos(a)),
            y + d * cos(a),
            z - f.z + 0.004 * sin(a) ** 2 * v,
        )

    patch(
        "Boot",
        boot,
        42,
        34,
        front,
        lambda u, v: (55 + 17 * sin(u * tau), 796 - 41 * v),
    )
    for v in (0.14, 0.236, 0.31, 0.921):
        tube(lambda t: boot(t, v), 0.0021, leather, 48)
    seam(lambda t: boot(t, 0.327), 58, leather)
    for j in range(4):
        ridge(
            lambda t: boot((t - 0.5) * 0.472, 0.657 - 0.036 * j + 0.069 * sin(pi * t)),
            0.0023,
            leather,
            16,
        )

    def strap(u, v):
        return boot(
            (u - 0.5) * 0.53, 0.829 - 0.126 * sin(u * pi) + 0.077 * v
        ) + yaw @ pt(
            0.005 * sin(tau * (u - 0.5) * 0.53),
            0.005 * cos(tau * (u - 0.5) * 0.53),
            0.003,
        )

    brush.grid("Strap", strap, 24, 7, leather)
    tube(lambda t: strap(t, 0.86), 0.0017, brass, 22)
    bead(strap(0.166, 0.551), 0.0069, dark_iron)
# Road coat, through-belt, falling back vent, and ticket purse.
brush.bone = "Root"
oval(hip, X * 0.179, Y * 0.143, Z * 0.132, leather, 32)
brush.bone = "Spine"


def coat(u, v):
    a = tau * u
    w, d, z, y = at(
        v,
        [
            (0.198, 0.164, 0.938, -0.014),
            (0.181, 0.151, 1.047, 0.013),
            (0.188, 0.159, 1.147, 0.054),
            (0.222, 0.168, 1.291, 0.128),
            (0.246, 0.151, 1.411, 0.202),
            (0.222, 0.113, 1.491, 0.243),
            (0.106, 0.098, 1.532, 0.267),
        ],
    )
    folds = (
        0.006 * sin(31 * v + 6 * cos(a) + 5 * sin(a))
        + 0.004 * sin(77 * v + 15 * sin(a) + v * cos(a) * 13)
        + 0.002 * sin(a * 13)
    )
    return pt(
        (w + folds) * sin(a), y + (d + folds) * cos(a), z - 0.035 * v**3 * sin(a) ** 2
    )


patch(
    "Oiled hide",
    coat,
    91,
    53,
    front,
    lambda u, v: (203 + 14 * sin(tau * u), 351 - 76 * v),
)
for u in (-0.33, -0.216, -0.044, 0.044, 0.216, 0.33, 0.5):
    seam(lambda t: coat(u, t), 48, leather)
for j in range(6):
    p = coat(0.029, 0.221 + 0.102 * j)
    oval(p, X * 0.009, Y * 0.006, Z * 0.01, brass, 11)
    bead(p + toward * 0.006, 0.0032, gold)
for side in (-1, 1):

    def lapel(u, v):
        return coat(
            side * (0.014 + (0.123 + 0.044 * cos(9 * v)) * v**2 * u + 0.059 * v),
            0.193 + 0.693 * v,
        ) + pt(side * 0.014 * u * v, 0.016 + 0.008 * sin(pi * u), 0.028 * v)

    patch("Lapel", lapel, 14, 36, front, lambda u, v: (317 + 11 * u, 266 - 72 * v))
    seam(lambda t: lapel(1, t), 34)
    seam(lambda t: lapel(t, 1), 16, leather)


def collar(u, v):
    a = tau * u
    w = 0.121 + 0.044 * v + 0.006 * sin(15 * a + v)
    return pt(
        w * sin(a),
        0.256 + w * cos(a),
        1.429 + (0.154 - 0.073 * cos(a)) * v + 0.012 * sin(a * 7) * v - 0.038 * cos(a),
    )


patch(
    "Raised collar",
    collar,
    73,
    28,
    front,
    lambda u, v: (310 + 12 * sin(u * tau), 224 - 47 * v),
)
seam(lambda t: collar(t, 1), 82)
oval(pt(0, 0.257, 1.484), X * 0.134, Y * 0.128, Z * 0.061, cloth, 29)
for i in range(6):

    def cowl(t):
        a = tau * t
        return pt(
            (0.136 - 0.006 * i) * sin(a),
            0.274 + (0.144 - 0.004 * i) * cos(a),
            1.439 + 0.024 * i - 0.061 * cos(a) + 0.012 * sin(a * 3 + i),
        )

    tube(cowl, 0.023, cloth if i % 2 else leather, 43)
ridge(
    lambda t: coat(0.284 + 0.432 * t, 0.724 - 0.113 * sin(pi * t)), 0.011, leather, 42
)
seam(lambda t: coat(0.284 + 0.432 * t, 0.748 - 0.113 * sin(pi * t)), 47)
brush.bone = "Root"


def belt(u, v):
    a = tau * u
    return pt(
        0.199 * sin(a),
        0.023 + 0.177 * cos(a),
        0.988 + 0.072 * v - 0.021 * cos(a) + 0.021 * sin(a),
    )


patch(
    "Girth", belt, 81, 12, front, lambda u, v: (178 + 17 * cos(tau * u), 341 + 13 * v)
)
for v in (0.021, 0.97):
    seam(lambda t: belt(t, v), 77, leather)
p = belt(0.01, 0.512) + toward * 0.009
for i in (-1, 1):
    tube(lambda t: p + pt(0.039 * i, 0, 0.029 * (2 * t - 1)), 0.005, brass, 4)
    tube(lambda t: p + pt(0.039 * (2 * t - 1), 0, 0.029 * i), 0.005, brass, 4)
tube(lambda t: p + pt(0.041 * t, 0.004, 0), 0.004, gold, 5)
for u in (0.116, 0.249, 0.448, 0.552, 0.751, 0.884):
    tube(lambda t: belt(u, t), 0.014, leather, 8)
    bead(
        belt(u, 0.61) + pt(0.014 * sin(u * tau), 0.014 * cos(u * tau), 0), 0.0048, brass
    )
for side in (-1, 1):

    def tail(u, v):
        a = side * (0.584 + 0.197 * v + (pi - 0.589 - 0.14 * v) * u)
        r = 0.006 * sin(a * 13 + v * 4) + 0.011 * sin(a * 9 + v * 3)
        return pt(
            (0.192 + 0.139 * v + r) * sin(a),
            0.013 - 0.135 * v + (0.168 + 0.098 * v + r) * cos(a),
            1.028 - (0.487 + 0.079 * sin(u * pi) + 0.011 * sin(a * 4)) * v,
        )

    def weighted(fn, n, m):
        o = patch(
            "Split skirt",
            fn,
            n,
            m,
            front,
            lambda u, v: (122 + 20 * sin(11 * u) + 43 * (1 - v), 604 - 196 * v),
        )
        weights = []
        for j in range(m + 1):
            for i in range(n + 1):
                u = i / n
                v = j / m
                f = max(0, min(6, (3 + side * (1 - u) * 3.345)))
                k = min(5, int(f))
                d = smooth(f - k)
                w = smooth(v * 2)
                weights.append(
                    (
                        [j * (n + 1) + i],
                        {"Root": 1 - w, f"Tail.{k}": w * (1 - d), f"Tail.{k+1}": w * d},
                    )
                )
        zone(o, weights)

    weighted(tail, 51, 37)
brush.bone = "Pouch"
p = pt(-0.224, 0.026, 0.887)
oval(p, 0.043 * X, 0.104 * Y, 0.131 * Z, leather, 23)


def case(u, v):
    a = tau * u
    return p + pt(
        0.046 * sin(a), 0.098 * cos(a), 0.104 - 0.211 * v + 0.009 * cos(5 * a + v)
    )


patch(
    "Ticket book",
    case,
    46,
    31,
    front,
    lambda u, v: (135 + 7 * cos(tau * u), 408 + 44 * v),
)
for v in (0.044, 0.313, 0.947):
    seam(lambda t: case(t, v), 43, leather)
for j in range(2):
    tube(lambda t: case(0.671 + 0.162 * j, t), 0.012, leather, 19)
    bead(case(0.671 + 0.162 * j, 0.36) - X * 0.011, 0.0079, brass)
# A detached, twelve-spoke municipal wheel with a tapered, hollow
# nave and alternating strakes. No axle goes through the opening.
brush.bone = "Wheel"


def radial(a):
    return X * sin(a) + Z * cos(a)


def tyre(r, depth, w, d, n=120):
    def profile(u, v):
        x, y = cos(tau * v), sin(tau * v)
        return (
            hub
            + radial(tau * u) * (r + w * x / max(0.001, abs(x)) ** 0.559)
            + toward * (depth + d * y / max(0.001, abs(y)) ** 0.581)
        )

    patch(
        "Tyre",
        profile,
        n,
        24,
        front,
        lambda u, v: (479 + 38 * cos(tau * u * 6), 391 + 7 * sin(tau * v)),
    )


tyre(0.566, 0, 0.036, 0.031)
for side in (-1, 1):
    for r in (0.531, 0.544, 0.591, 0.603):
        ring(
            hub + toward * 0.029 * side,
            X * r,
            Z * r,
            0.0028 if r < 0.59 else 0.0037,
            brass if r < 0.59 else dark_iron,
            146,
        )
    ring(hub + toward * 0.033 * side, X * 0.597, Z * 0.597, 0.00156, gold, 142)
    for j in range(24):
        a = tau * (j + 0.5) / 24
        bead(hub + radial(a) * 0.561 + toward * 0.031 * side, 0.0057, brass)
for j in range(12):
    a = tau * j / 12
    r = radial(a)

    def spoke(u, v):
        w = 0.019 + 0.009 * cos(pi * u) ** 4 + 0.002 * cos(8 * v * tau)
        return (
            hub
            + r * (0.103 + 0.439 * u)
            + w * (toward * sin(v * tau) + radial(a + pi / 2) * cos(v * tau))
        )

    patch(
        "Ash spoke",
        spoke,
        21,
        17,
        front,
        lambda u, v: (471 + 3 * sin(v * tau), 439 + 102 * u),
    )
    for u in (0.043, 0.109, 0.939, 0.968):
        tube(lambda t: spoke(u, t), 0.0031, brass, 19)
    if j % 3 == 0:
        for k in (-1, 1):
            ring(
                hub + 0.566 * radial(a + 0.047 * k),
                0.051 * r,
                0.046 * toward,
                0.005,
                dark_iron,
                21,
            )
        oval(
            hub + r * 0.566 + toward * 0.032,
            r * 0.041,
            toward * 0.007,
            radial(a + pi / 2) * 0.029,
            brass,
            15,
        )
        for f in (0.548, 0.59):
            bead(hub + r * f + toward * 0.037, 0.0061, gold)
tyre(0.092, 0, 0.047, 0.054, 66)
tyre(0.061, 0, 0.026, 0.106, 52)
for side in (-1, 1):
    for r, y, w in [
        (0.137, 0.051, 0.007),
        (0.128, 0.056, 0.003),
        (0.089, 0.059, 0.006),
        (0.08, 0.081, 0.007),
        (0.069, 0.105, 0.007),
        (0.037, 0.105, 0.003),
    ]:
        ring(hub + toward * side * y, X * r, Z * r, w, brass if r > 0.061 else gold, 47)
    for j in range(8):
        q = hub + toward * side * 0.056 + radial(tau * j / 8) * 0.109
        oval(q, X * 0.009, Y * 0.008, Z * 0.009, dark_iron, 12)
        bead(q + toward * side * 0.006, 0.0047, gold)
# Both wrists seat at the rear lip. Distinct knuckles, bent middle
# phalanges and tapered tips turn down over the front face of the tyre.
pink = pigment("Nail", (0.252, 0.144, 0.09))
for s, (a, e, h) in arms.items():
    side = int(s)
    for j in range(2):
        brush.bone = ("Arm." if not j else "Forearm.") + s
        b, c = (a, e) if not j else (e, h)

        def leatherfold(u, v):
            return (
                (0.089 - 0.018 * u if not j else 0.076 - 0.024 * u)
                + 0.0049 * sin(u * 43 + cos(tau * v) * 4)
                + 0.0032 * cos(76 * u + 9 * sin(v * tau))
            )

        sleeve = arc(b - (c - b) * 0.05, c, leatherfold)
        patch(
            "Sleeve",
            sleeve,
            56,
            34,
            front,
            lambda u, v: (
                (
                    251 + 20 * cos(tau * v) + 24 * u
                    if not j
                    else 283 + 18 * cos(tau * v) + 38 * u
                ),
                227 + 57 * u if not j else 298 + 49 * u,
            ),
        )
        (
            oval(b, X * 0.092, Y * 0.091, Z * 0.091, leather, 24)
            if not j
            else oval(b, X * 0.071, Y * 0.071, Z * 0.073, leather, 21)
        )
        seam(lambda t: sleeve(t, 0.738 if side > 0 else 0.261), 33, leather)
        if j:
            for u in (0.637, 0.727, 0.843, 0.953, 1):
                tube(lambda t: sleeve(u, t), 0.0054 if u > 0.8 else 0.0037, leather, 34)
            seam(lambda t: sleeve(0.757, t), 39)
            for i in range(3):
                bead(sleeve(0.916, 0.69 + i * 0.071), 0.0048, brass)
        else:

            def mend(u, v):
                return (
                    sleeve(
                        0.112 + 0.336 * u,
                        (0.745 if side > 0 else 0.245) + 0.171 * (v - 0.5),
                    )
                    + X * side * 0.004
                )

            patch(
                "Patch", mend, 21, 17, front, lambda u, v: (238 + 18 * v, 215 + 26 * u)
            )
            for k in (0, 1):
                seam(lambda t: mend(k, t), 14)
                seam(lambda t: mend(t, k), 18)
    brush.bone = "Hand." + s
    n = radial(side * 0.354)
    across = radial(side * 0.354 + pi / 2) * side
    center = hub + n * 0.566

    def grasp(x, y, z):
        return center + across * x + toward * y + n * z

    oval(h + toward * 0.024, X * 0.042, Y * 0.066, Z * 0.041, skin, 23)
    oval(grasp(0.002, -0.026, 0.037), across * 0.055, Y * 0.057, n * 0.031, skin, 22)
    for j in range(4):
        x = (j - 1.5) * 0.0235
        length = [0.032, 0.042, 0.031, 0.016][j]
        points = [
            grasp(0.91 * x, -0.053, 0.049),
            grasp(x, 0.008, 0.055 - 0.004 * abs(1 - j)),
            grasp(1.04 * x, 0.042, 0.033),
            grasp(x, 0.047, 0.007 - length * 0.36),
            grasp(0.962 * x, 0.04, -length),
        ]

        def digit(t):
            return wave(points, t)

        tube(
            digit,
            lambda t: (0.0143 - 0.0051 * t + 0.00081 * cos(t * tau * 4))
            * (1 - 0.443 * t**16),
            skin,
            32,
        )
        for k in (1, 2, 3):
            oval(
                points[k],
                across * (0.014 - 0.001 * k),
                Y * (0.016 - 0.0015 * k),
                n * (0.016 - 0.0016 * k),
                skin,
                14,
            )
            for m in (-1, 1):
                ridge(
                    lambda t: digit(k / 4 + 0.021 * m + 0.013 * sin(t * pi))
                    + across * 0.008 * (2 * t - 1)
                    + (n if k == 1 else toward) * (0.0149 - 0.0014 * k),
                    0.00061,
                    crease,
                    8,
                )
        oval(
            digit(0.904) + toward * 0.009,
            across * 0.0065,
            toward * 0.0024,
            n * 0.0083,
            pink,
            14,
        )
        ridge(lambda t: digit(0.051 + 0.247 * t) + n * 0.0131, 0.00173, marrow, 12)
    thumb = [
        grasp(-0.013, -0.068, 0.022),
        grasp(-0.044, -0.06, 0.011),
        grasp(-0.06, -0.041, -0.021),
        grasp(-0.054, -0.009, -0.045),
    ]
    tube(lambda t: wave(thumb, t), lambda t: 0.022 - 0.011 * t, skin, 18)
    bead(thumb[-1], 0.01, skin)
bpy.ops.object.select_all(action="DESELECT")
for obj in pieces + [body]:
    obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
finish(body, rig, None)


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

    walking = float(name == "Move")
    stride = walking * sin(p)
    idle = float(name == "Idle")
    breath = idle * sin(p * 2)
    # The driver checks the queue to each side, levers on the wheel
    # to feel the play in its hub and blinks the dust away.
    rightward = beat("Idle", 0.032, 0.137, 0.203, 0.336)
    leftward = beat("Idle", 0.237, 0.413, 0.488, 0.629)
    rock = beat("Idle", 0.509, 0.646, 0.682, 0.813)
    square = beat("Idle", 0.673, 0.805, 0.868, 0.974)
    wink = beat("Idle", 0.2, 0.223, 0.232, 0.261) + beat(
        "Idle", 0.612, 0.627, 0.636, 0.667
    )
    # Heels the rim back, slides the lead foot up, thrusts the
    # whole wheel forward, rocks over the front boot then recovers.
    cock = beat("Attack", 0.013, 0.147, 0.229, 0.337)
    pull = beat("Attack", 0.085, 0.287, 0.341, 0.492)
    preload = beat("Attack", 0.26, 0.421, 0.435, 0.534)
    stamp = beat("Attack", 0.239, 0.479, 0.657, 0.904)
    drive = beat("Attack", 0.352, 36 / 70, 0.519, 0.734)
    follow = beat("Attack", 0.519, 0.622, 0.678, 0.811)
    bounce = beat("Attack", 0.638, 0.782, 0.823, 0.954)
    # The outside edge takes the blow. The shorter elbow folds
    # first, and the weight of the wheel rights his stance.
    check = beat("Hit", 0.001, 0.152, 0.173, 0.453)
    recoil = beat("Hit", 0.046, 0.312, 0.397, 0.693)
    catch = beat("Hit", 0.332, 0.584, 0.648, 0.878)
    steady = beat("Hit", 0.621, 0.784, 0.831, 0.997)
    # Test the trueness of both sides. Raise the wheel in salute
    # and lower it, turning to the next stop on the route.
    hoist = beat("Victory", 0.031, 0.264, 0.578, 0.814)
    show = beat("Victory", 0.127, 0.261, 0.309, 0.472)
    tip = beat("Victory", 0.311, 0.457, 0.519, 0.653)
    cheer = beat("Victory", 0.433, 0.563, 0.623, 0.773)
    settle = beat("Victory", 0.692, 0.811, 0.876, 0.967)
    salute = beat("Victory", 0.794, 0.979)
    # He tries to arrest the slide, fails, and hangs from the rim
    # in a deep crouch, cheek almost against his knuckles.
    jar = beat("Yield", 0.013, 0.157, 0.216, 0.431)
    sink = beat("Yield", 0.118, 0.496)
    strain = beat("Yield", 0.331, 0.531, 0.612, 0.821)
    dip = beat("Yield", 0.547, 0.842)
    sag = beat("Yield", 0.733, 0.958)
    roll = (
        0.038 * breath
        + 0.064 * stride
        + 0.123 * rightward
        - 0.103 * leftward
        + 0.167 * rock
        - 0.194 * square
        + 0.238 * cock
        - 0.113 * pull
        + 0.098 * preload
        - 0.168 * follow
        + 0.136 * bounce
        + 0.249 * check
        - 0.211 * catch
        + 0.081 * steady
        + 0.262 * show
        - 0.294 * tip
        + 0.081 * cheer
        - 0.093 * settle
        + 0.241 * jar
        - 0.182 * strain
        + 0.101 * dip
    )
    lean = (
        0.051 * stride
        + 0.062 * rightward
        - 0.056 * leftward
        + 0.086 * rock
        - 0.073 * square
        + 0.114 * cock
        - 0.129 * pull
        + 0.089 * follow
        - 0.102 * bounce
        + 0.156 * check
        + 0.087 * recoil
        - 0.156 * catch
        + 0.134 * show
        - 0.151 * tip
        + 0.074 * settle
        + 0.121 * jar
        - 0.112 * strain
        - 0.124 * dip
    )
    pitch = (
        0.023 * breath
        + 0.039 * walking
        - 0.074 * rightward
        - 0.052 * leftward
        + 0.143 * rock
        - 0.091 * square
        - 0.103 * cock
        - 0.261 * pull
        + 0.183 * drive
        + 0.216 * follow
        - 0.156 * bounce
        - 0.129 * check
        - 0.172 * recoil
        + 0.183 * catch
        - 0.088 * steady
        - 0.316 * hoist
        - 0.176 * cheer
        + 0.129 * settle
        - 0.149 * salute
        - 0.098 * jar
        + 0.053 * sink
        - 0.133 * strain
        + 0.343 * dip
        + 0.136 * sag
    )
    twist = (
        -0.103 * stride
        + 0.158 * rightward
        - 0.144 * leftward
        + 0.097 * rock
        - 0.155 * square
        + 0.153 * cock
        - 0.223 * pull
        - 0.162 * follow
        + 0.13 * bounce
        + 0.204 * check
        + 0.123 * recoil
        - 0.167 * catch
        + 0.168 * show
        - 0.211 * tip
        + 0.163 * salute
        + 0.243 * jar
        - 0.181 * strain
        - 0.11 * sag
    )
    spine = Q(Z, twist) @ Q(Y, lean) @ Q(X, pitch)
    feet = {}
    for s, (_, _, f) in legs.items():
        side = int(s)
        plant = stamp if side > 0 else -sink * 0.216
        feet[s] = f + pt(
            side * (0.079 * sink + 0.063 * dip),
            stride * side * 0.199 + 0.289 * plant,
            (
                0.094 * max(0, side * cos(p)) ** 2 * walking + 0.091 * sin(pi * plant)
                if side > 0
                else 0.094 * max(0, -cos(p)) ** 2 * walking
            ),
        )
    shift = pt(
        0.044 * stride
        + 0.019 * rightward
        - 0.021 * leftward
        - 0.054 * pull
        + 0.079 * stamp
        - 0.065 * check
        + 0.088 * catch
        - 0.039 * hoist
        - 0.036 * jar
        + 0.073 * sink,
        0.033 * walking
        + 0.022 * rock
        - 0.063 * pull
        + 0.123 * stamp
        + 0.138 * drive
        + 0.071 * follow
        - 0.084 * recoil
        + 0.037 * catch
        - 0.039 * hoist
        - 0.062 * sink
        + 0.086 * dip,
        0.012 * breath
        - 0.038 * walking
        - 0.023 * walking * cos(2 * p)
        - 0.044 * rock
        - 0.108 * pull
        - 0.039 * stamp
        - 0.076 * drive
        - 0.084 * follow
        - 0.056 * recoil
        - 0.044 * catch
        - 0.031 * settle
        - 0.193 * sink
        - 0.073 * dip,
    )
    for s, (a, k, f) in legs.items():
        u = feet[s] - a - shift
        r = (k - a).length + (f - k).length - 0.003
        shift.z += min(0, u.z + sqrt(max(0.001, r * r - u.x**2 - u.y**2)))
    key("Root", Q(), shift)
    key("Spine", spine)
    turn = (
        0.421 * rightward
        - 0.453 * leftward
        + 0.139 * rock
        - 0.101 * pull
        - 0.157 * check
        + 0.131 * catch
        + 0.173 * show
        - 0.244 * tip
        + 0.334 * salute
        + 0.102 * jar
        + 0.177 * sag
    )
    nod = (
        0.071
        + 0.051 * breath
        + 0.086 * stride
        + 0.132 * leftward
        + 0.279 * rock
        - 0.13 * square
        + 0.127 * pull
        - 0.189 * drive
        + 0.143 * follow
        - 0.286 * check
        + 0.243 * catch
        - 0.138 * cheer
        + 0.258 * settle
        + 0.129 * jar
        + 0.187 * sink
        - 0.174 * strain
        + 0.329 * sag
    )
    key("Head", spine.inverted() @ Q(Z, turn) @ Q(Y, -lean * 0.71) @ Q(X, nod))
    key(
        "Jaw",
        Q(
            X,
            0.047 * breath
            + 0.103 * drive
            + 0.127 * check
            + 0.123 * cheer
            + 0.071 * sag,
        ),
    )
    # Both grips are children of a rigid wheel. Limit forward travel
    # to the seated reach of the nearer shoulder, at every sample.
    yaw = (
        0.193 * stride
        + 0.249 * rightward
        - 0.233 * leftward
        + 0.138 * rock
        - 0.141 * square
        + 0.214 * cock
        - 0.249 * pull
        + 0.183 * follow
        - 0.111 * bounce
        + 0.319 * check
        - 0.244 * catch
        + 0.248 * show
        - 0.298 * tip
        + 0.17 * salute
        + 0.289 * jar
        - 0.133 * strain
        + 0.139 * dip
    )
    tilt = (
        -0.017 * breath
        - 0.081 * walking
        + 0.057 * rock
        - 0.126 * square
        - 0.243 * cock
        - 0.122 * pull
        - 0.296 * drive
        - 0.169 * follow
        + 0.093 * bounce
        - 0.198 * check
        + 0.134 * catch
        - 0.151 * hoist
        - 0.184 * cheer
        - 0.196 * jar
        + 0.107 * strain
        + 0.216 * dip
    )
    spin = Q(Z, yaw) @ Q(X, tilt) @ Q(Y, roll)
    wheel = hub + pt(
        0.048 * stride
        + 0.081 * rightward
        - 0.077 * leftward
        + 0.087 * rock
        - 0.076 * square
        + 0.126 * cock
        - 0.144 * pull
        - 0.103 * follow
        + 0.063 * bounce
        + 0.133 * check
        - 0.111 * catch
        + 0.124 * show
        - 0.152 * tip
        + 0.134 * jar
        - 0.104 * strain
        + 0.161 * dip,
        0.046 * walking
        + 0.029 * breath
        + 0.077 * rock
        - 0.064 * square
        - 0.113 * cock
        - 0.205 * pull
        + 0.086 * stamp
        + 0.382 * drive
        + 0.061 * follow
        - 0.069 * bounce
        - 0.127 * check
        - 0.131 * recoil
        + 0.059 * catch
        - 0.137 * hoist
        - 0.061 * cheer
        - 0.114 * jar
        - 0.211 * sink
        + 0.007 * dip,
        0.092 * walking
        + 0.014 * walking * sin(2 * p)
        + 0.037 * rock
        + 0.073 * cock
        + 0.022 * pull
        + 0.086 * preload
        + 0.224 * drive
        + 0.064 * follow
        + 0.047 * bounce
        + 0.091 * check
        + 0.037 * recoil
        + 0.044 * catch
        + 0.267 * hoist
        + 0.146 * cheer
        + 0.051 * salute
        + 0.114 * jar
        + 0.069 * strain,
    )
    for s, (a, e, h) in arms.items():
        d = wheel + spin @ (h - hub) - (hip + shift + spine @ (a - hip))
        r = (e - a).length + (h - e).length - 0.006
        wheel.y += max(0, -d.y - sqrt(max(0.001, r * r - d.x**2 - d.z**2)))
    key("Wheel", spin, wheel - hub - shift)
    key("Hub")
    for s, (a, k, f) in legs.items():
        side = int(s)
        upper, lower, _ = solve(
            a,
            k,
            f,
            feet[s] - shift,
            toward + X * side * (0.203 + 0.421 * stamp + 0.827 * sink + 0.461 * dip),
        )
        key("Thigh." + s, upper)
        key("Shin." + s, upper.inverted() @ lower)
        key("Boot." + s, lower.inverted())
        key(
            "Brow." + s,
            Q(
                Y,
                side
                * (
                    0.117 * rightward
                    + 0.164 * pull
                    - 0.134 * drive
                    + 0.173 * check
                    - 0.123 * cheer
                    + 0.201 * strain
                ),
            ),
        )
        key("Lid." + s, Q(), -Z * (0.0057 * wink + 0.0043 * check + 0.0041 * sag))
        a, e, h = arms[s]
        target = hip + spine.inverted() @ (wheel + spin @ (h - hub) - hip - shift)
        upper, lower, wrist = solve(a, e, h, target, pt(side * 0.881, -0.526, -0.594))
        assert (wrist - target).length < 0.0004, (name, t, s, (wrist - target).length)
        key("Arm." + s, upper)
        key("Forearm." + s, upper.inverted() @ lower)
        key("Hand." + s)
    key(
        "Pouch",
        Q(
            X,
            0.061 * breath
            + 0.243 * stride
            - 0.183 * pull
            + 0.261 * drive
            - 0.214 * follow
            + 0.212 * check
            - 0.174 * catch
            + 0.141 * hoist
            - 0.132 * jar
            - 0.196 * sink,
        )
        @ Q(Y, 0.144 * sink),
    )
    for j in range(7):
        a = 0.57 + (tau - 1.14) * (j + 0.5) / 7
        flare = (
            0.071
            + 0.131 * walking
            + 0.196 * stamp
            + 0.167 * drive
            + 0.122 * recoil
            + 0.183 * show
            + 0.11 * tip
            + 0.294 * sink
            + 0.159 * dip
        )
        key(
            f"Tail.{j}",
            Q(
                X,
                -flare * cos(a)
                + 0.218 * stride * sin(a)
                + 0.137 * pull
                + 0.084 * follow
                - 0.131 * catch
                + 0.037 * breath,
            )
            @ Q(Y, -flare * sin(a) - 0.274 * lean)
            @ Q(Z, -0.16 * twist),
        )


bake(rig, (116, 40, 70, 22, 94, 78), pose)
