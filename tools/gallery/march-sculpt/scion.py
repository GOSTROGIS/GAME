"""Oathless Scion. Blender 4.3, -- model.glb.

A broken oath hangs from his dispatch case. He casts its seal, and
the impressed wax returns to the parchment as his mantle settles.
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
rig = bpy.data.objects.new("Scion", bpy.data.armatures.new("Last oath"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Scion", bpy.data.meshes.new("Heir"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Ward", "ARMATURE").object = rig
brush = portrait(rig)
rng = random.Random(47531)
toward = -Y
right = X
front = paint(
    "Ashen",
    Path(__file__).resolve().parents[3] / "assets/characters/oathless-scion-v2.png",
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
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 485,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 970,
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


ivory = pigment("Old ivory", (0.314, 0.209, 0.128))
deep = pigment("Abyss", (0.0017, 0.0011, 0.0007))
iris = pigment("Topaz", (0.058, 0.024, 0.007), 0.214)
shine = pigment("Tear", (0.536, 0.437, 0.301), 0.211)
gold = pigment("Filigree", (0.219, 0.146, 0.089), 0.411, 0.608)
brass = pigment("Lacquer", (0.082, 0.054, 0.037), 0.426, 0.616)
cloth = pigment("Habit", (0.007, 0.006, 0.009))
red = pigment("Carmine", (0.091, 0.014, 0.013))
scarlet = pigment("Cord", (0.041, 0.006, 0.006))
copper = pigment("Blood", (0.128, 0.087, 0.059))
brocade = pigment("Chasuble", (0.073, 0.012, 0.006))
thread = pigment("Orphrey", (0.106, 0.067, 0.042))
leather = pigment("Hide", (0.018, 0.012, 0.012))
fur = [
    pigment("Seal brown " + str(i), (0.039 * k, 0.021 * k, 0.012 * k))
    for i, k in enumerate([0.146, 0.237, 0.453, 0.781, 1.137, 1.779])
]
beard = [
    pigment("Tobacco " + str(i), (0.121 * k, 0.068 * k, 0.041 * k))
    for i, k in enumerate([0.213, 0.419, 0.721, 1, 1.55, 2.39])
]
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


skin = pigment("Ash", (0.127, 0.097, 0.078), 0.598)
lips = pigment("Bruise", (0.066, 0.028, 0.024))
crease = pigment("Umber", (0.052, 0.036, 0.028))
eye_white = pigment("Mist", (0.131, 0.104, 0.078), 0.524)
marrow = pigment("Bone", (0.224, 0.169, 0.129))
shadow = pigment("Hollow", (0.027, 0.014, 0.012))
metal = pigment("Cold silver", (0.161, 0.157, 0.165), 0.317, 0.783)
dark_iron = pigment("Oxide", (0.044, 0.041, 0.047), 0.467, 0.731)
linen = pigment("Cambric", (0.169, 0.128, 0.097))
silk = pigment("Mulberry", (0.026, 0.014, 0.027))
hair = [
    pigment("Raven " + str(j), (0.008 * k, 0.007 * k, 0.009 * k), 0.573)
    for j, k in enumerate([0.117, 0.271, 0.493, 0.744, 1.13, 1.7])
]
hip = pt(0, 0, 0.994)
neck = pt(0, 0.019, 1.631)
skull = pt(0, 0.042, 1.795)
letter = pt(0.125, 0.247, 1.014)
seal = letter + pt(0.034, 0.029, -0.131)
grip = pt(-0.254, 0.094, 0.979)
tip = pt(-0.476, 0.238, 0.118)
place("Root", hip - Z * 0.121, hip)
place("Spine", hip, neck, "Root")
place("Head", neck, skull, "Spine")
place("Jaw", skull + pt(0, 0.029, -0.037), skull + pt(0, 0.081, -0.088), "Head")
place("Cravat", pt(0.013, 0.144, 1.557), pt(0.013, 0.174, 1.399), "Spine")
place("Sash", pt(-0.014, 0.16, 1.186), pt(-0.071, 0.241, 0.608), "Spine")
legs = {}
arms = {}
for i in (-1, 1):
    s = str(i)
    b = hip + X * i * 0.097
    k = pt(0.127 * i, 0.059 if i < 0 else 0.179, 0.554)
    f = pt(0.136 * i, -0.054 if i < 0 else 0.103, 0.105)
    legs[s] = b, k, f
    place("Thigh." + s, b, k, "Root")
    place("Shin." + s, k, f, "Thigh." + s)
    place("Boot." + s, f, f + toward * 0.156 - 0.091 * Z, "Shin." + s)
    a = pt(0.184 * i, 0, 1.552)
    e = pt(-0.239, 0.011, 1.248) if i < 0 else pt(0.25, -0.027, 1.255)
    h = pt(-0.25, 0.083, 1.052) if i < 0 else pt(0.178, 0.208, 1.173)
    arms[s] = a, e, h
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, h, "Arm." + s)
    place("Hand." + s, h, h + pt(-0.034, 0.04, -0.093), "Forearm." + s)
    p = skull + pt(i * 0.033, 0.073, 0.017)
    place("Lid." + s, p, p - Z * 0.023, "Head")
    p = skull + pt(i * 0.026, 0.081, 0.026)
    place("Brow." + s, p, p + X * i * 0.033, "Head")
    p = skull + pt(i * 0.069, 0, 0.043)
    place("Lock." + s, p, p + pt(i * 0.034, -0.041, -0.211), "Head")
    p = pt(0.213 * i, 0.019, 1.544)
    place("Chain." + s, p, p - Z * 0.269, "Spine")
for j in range(7):
    a = 0.374 + (tau - 0.748) * (j + 0.5) / 7
    p = pt(0.17 * sin(a), 0.161 * cos(a), 1.182)
    place(f"Train.{j}", p, p - Z * 0.901, "Root")
for j in range(5):
    a = 1.153 + (tau - 2.306) * (j + 0.5) / 5
    p = pt(0.234 * sin(a), 0.194 * cos(a), 1.519)
    place(f"Cape.{j}", p, p - Z * 0.816, "Spine")
place("Insignia", grip, tip, "Hand.-1")
place("Dispatches", letter, letter - Z * 0.191, "Hand.1")
place("Signet", seal, seal + toward * 0.045, "Root")
for j in range(8):
    p = seal + pt(0.029 * sin(tau * j / 8), 0.003, 0.029 * cos(tau * j / 8))
    place(f"Fleck.{j}", p, p + toward * 0.009, "Signet")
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


# A high, knotted brow over hollow sockets and a pinched lower face.
# Sweep one continuous surface from the squared chin to the crown.
brush.bone = "Head"


def bump(x, z, c, h, w, d):
    return exp(-(((x - c) / w) ** 2) - ((z - h) / d) ** 2)


def relief(x, z):
    a = abs(x)
    return (
        0.0094 * bump(a, z, 0.042, -0.017, 0.019, 0.011)
        - 0.0097 * bump(a, z, 0.043, -0.047, 0.017, 0.021)
        - 0.0061 * bump(a, z, 0.031, -0.012, 0.017, 0.008)
        - 0.0089 * bump(a, z, 0.032, 0.002, 0.018, 0.009)
        + 0.0119 * bump(a, z, 0.028, 0.017 + 0.157 * a, 0.026, 0.009)
        + 0.004 * bump(a, z, 0.009, 0.026, 0.005, 0.016)
        + 0.017 * bump(a, z, 0.001, -0.005, 0.008, 0.027)
        + 0.017 * bump(x, z, 0, -0.026, 0.009, 0.011)
        + 0.009 * bump(a, z, 0.011, -0.03, 0.006, 0.007)
        + 0.006 * bump(a, z, 0.019, -0.043, 0.01, 0.013)
        + 0.002 * bump(a, z, 0.006, -0.045, 0.004, 0.008)
        - 0.0034 * bump(a, z, 0.026 - 0.61 * (z + 0.051), -0.046, 0.004, 0.014)
        + 0.008 * bump(a, z, 0.005, -0.057, 0.023, 0.013)
        - 0.005 * bump(a, z, 0.002, -0.068, 0.016, 0.006)
        + 0.011 * bump(a, z, 0.001, -0.086, 0.029, 0.014)
        - 0.003 * bump(a, z, 0.002, -0.085, 0.004, 0.011)
        - 0.004 * bump(a, z, 0.009, 0.029, 0.002, 0.014)
        + 0.0007 * sin(282 * x + cos(77 * z)) * cos(227 * z + 8 * x)
    )


def skull_profile(z):
    return at(
        (z + 0.109) / 0.218,
        [
            (0.002, 0.006, 0.049),
            (0.046, 0.049, 0.031),
            (0.058, 0.065, 0.012),
            (0.061, 0.075, 0.006),
            (0.068, 0.079, 0.003),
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
    "Patrician",
    section,
    143,
    109,
    front,
    lambda u, v: (
        240 + 2.8 * cos(tau * 7 * u + v * 19) + 1.4 * sin(v * 41),
        86 + 1.7 * sin(tau * 5 * u + v * 17) + 1.4 * cos(v * 24),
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
            + (0.00318 + 0.0096 * v) * sin(a) * (1 - 0.43 * cos(a) ** 2)
            + 0.00148 * cos(a)
        )
        lift = (1 - v) * (
            0.0071 - 0.0021 * cos(a) + 0.0029 * max(0, sin(a))
        ) + 0.0017 * sin(pi * v)
        return skinpoint(x, z) + toward * lift

    patch(
        "Socket",
        socket,
        54,
        13,
        front,
        lambda u, v: (238 + 4 * cos(tau * u), 77 + 9 * v),
    )
    axis = pt(side * 0.0132, -0.0049, 0.00144)
    oval(
        eye + toward * 0.0052 - Z * 0.0007, axis, Y * 0.0041, Z * 0.00341, eye_white, 24
    )
    q = eye + pt(0.0011, 0.0079, -0.00009)
    oval(q, axis * 0.362, Y * 0.0024, Z * 0.0036, iris, 19)
    oval(q + toward * 0.0017, axis * 0.229, Y * 0.00163, Z * 0.00284, deep, 16)
    bead(q + pt(-0.00089, 0.00322, 0.00071), 0.00071, shine)
    ridge(lambda t: socket(0.51 + 0.48 * t, 0), 0.00062, crease, 26)
    ridge(lambda t: socket(0.516 + 0.483 * t, 0.211), 0.00049, skin)
    for j in range(3):
        ridge(
            lambda t: socket(0.527 + 0.391 * t, 0.427 + 0.207 * j), 0.00037, crease, 18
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
        + toward * (0.0007 + 0.002 * sin(v * pi)),
        33,
        8,
        front,
        lambda u, v: (236 + 3 * sin(u * pi), 80 + 4 * v),
    )
    ridge(lambda t: socket(0.007 + 0.486 * t, 0.026) + toward * 0.0011, 0.00127, shadow)
    brush.bone = "Brow." + s

    def brow(t):
        return skinpoint(
            side * (0.006 + 0.053 * t), 0.014 + 0.009 * sin(2.39 * t) - 0.001 * t
        )

    ridge(brow, 0.0039, crease, 23)
    for j in range(51):
        u = rng.uniform(0.012, 0.892)
        taper(
            lambda t: brow(u + 0.119 * t)
            + pt(0, 0.002, 0.002 * sin(t * pi) + 0.002 * cos(j)),
            0.00093,
            rng.choice(hair[2:]),
            5,
        )
    brush.bone = "Head"
    # Alar crease, a narrow lip fold and the gaunt planes beside it.
    p = skinpoint(0.009 * side, -0.031) + toward * 0.002
    oval(p, X * 0.0059, Y * 0.0047, Z * 0.0047, skin, 16)
    oval(
        p + pt(-0.001 * side, 0.0046, -0.0023),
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
    # Helix and lobe are both visible from behind his swept hair.
    base = skull + pt(side * 0.071, 0.003, -0.009)
    across = pt(side * 0.56, -0.829, 0)
    oval(base, across * 0.018, Y * 0.009, Z * 0.028, skin, 22)
    oval(
        base + pt(0.006 * side, 0.006, 0.003),
        across * 0.012,
        Y * 0.006,
        Z * 0.019,
        crease,
        19,
    )
    tube(
        lambda t: base
        + across * ((0.014 + 0.003 * sin(tau * t)) * cos(tau * t))
        + pt(side * 0.003, 0.004, 0.024 * sin(tau * t)),
        0.0033,
        skin,
        32,
    )
    ridge(
        lambda t: base
        + across * 0.008 * sin(t * pi)
        + pt(0.004 * side, 0.007, 0.019 - 0.023 * t),
        0.002,
        skin,
    )
for j in range(3):

    def furrow(t):
        x = 0.086 * t - 0.043
        return skinpoint(x, 0.037 + 0.008 * j + 2.3 * x * x + 0.0012 * sin(t * 11 + j))

    ridge(furrow, 0.00046, crease, 29)
    ridge(lambda t: furrow(t) + Z * 0.0012, 0.00031, skin, 29)


def mouth(t):
    x = 0.052 * t - 0.026
    return skinpoint(
        x, -0.056 - 0.006 * (2 * t - 1) ** 2 + 0.0013 * sin(3 * t * pi) ** 2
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
        neck - 0.132 * Z,
        skull - 0.029 * Z,
        lambda u, v: 0.061 + 0.007 * cos(8 * v * tau + 2 * u) + 0.005 * sin(6 * u),
    ),
    35,
    38,
    front,
    lambda u, v: (238 + 3 * sin(v * tau), 88 - 5 * u),
)
brush.bone = "Head"


def crown_shape(u, v):
    a = tau * u
    top = 0.109
    bottom = 0.082 - 0.132 * smooth((1 - cos(a)) * 0.981)
    z = bottom + (top - bottom) * sin(v * pi / 2)
    r, d, y = skull_profile(z)
    return skull + pt((r + 0.005) * sin(a), y + (d + 0.007) * cos(a), z + 0.003 * v)


brush.grid("Parting", crown_shape, 83, 32, hair[1])
# Centre part, pulled back over the ears. The longer layers sweep
# across the nape with some spring away from the high collar.
for side in (-1, 1):
    s = str(side)
    brush.bone = "Head"
    for j in range(133):
        u = (j + rng.uniform(-0.17, 0.17)) / 133
        depth = 0.077 - 0.142 * u
        points = [
            pt(
                side * 0.001 + 0.003 * cos(17 * u),
                depth,
                0.073 + 0.031 * sin(pi * u) + 0.003 * cos(j),
            ),
            pt(
                0.039 * side,
                depth + 0.003,
                0.089 + 0.024 * sin(pi * u) - 0.026 * u + 0.005 * sin(j),
            ),
            pt(0.072 * side, depth * 0.714, 0.061 + 0.011 * sin(j) - 0.019 * u),
            pt(0.079 * side, depth * 0.514 - 0.035 * min(1, u * 5), 0.017 - 0.021 * u),
            pt(0.085 * side, depth * 0.51 - 0.067 * min(1, u * 5), -0.039 - 0.019 * u),
        ]
        fly = rng.uniform(-0.013, 0.018)

        def lock(t):
            return (
                skull
                + wave(points, t)
                + pt(
                    side * fly * sin(t * pi),
                    0.004 * sin(9 * t + j),
                    0.004 * cos(11 * t + j),
                )
            )

        taper(lock, rng.uniform(0.00076, 0.0037), rng.choice(hair[:5]), 17)
        if j % 3 == 0:
            ridge(lambda t: lock(t) + pt(0.002 * side, 0, 0.001), 0.00048, hair[5], 18)
    brush.bone = "Lock." + s
    for j in range(124):
        u = j / 123
        a = 0.754 + 2.496 * u
        d = 0.164 + rng.uniform(0.003, 0.109)
        x = side * (0.076 * sin(a) + 0.011 * cos(j))
        y = 0.084 * cos(a)

        def tress(t):
            return skull + pt(
                x * (1 + 0.531 * t) + side * (0.007 * sin(11 * t + j) + 0.015 * t * t),
                y - 0.039 * t - 0.056 * t * t + 0.009 * cos(j + 8 * t),
                0.041 - d * t,
            )

        taper(tress, rng.uniform(0.00072, 0.00398), rng.choice(hair[:5]), 18)
        if j % 6 == 0:
            ridge(lambda t: tress(t) + Y * 0.004, 0.00096, hair[5], 18)
    for j in range(7):
        pts = [
            pt(0.024 * side, 0.073, 0.089),
            pt(0.061 * side, 0.064, 0.061),
            pt(0.079 * side, 0.043, 0.004),
            pt(0.089 * side, 0.057, -0.041),
            pt(0.083 * side, 0.05, -0.07 - 0.011 * j),
        ]
        taper(
            lambda t: skull
            + wave(pts, t)
            + pt(0.005 * cos(6 * t + j), 0.005 * sin(j + 7 * t), 0),
            0.0017,
            hair[j % 5],
            21,
        )

# Sweep fine strands over the back of the crown into the nape.
brush.bone = "Head"
for j in range(122):
    u = 0.196 + 0.608 * j / 122

    def strand(t):
        p = crown_shape(u + 0.007 * sin(5 * t + j), 0.013 + 0.969 * t)
        a = tau * u
        return p + pt(0.003 * sin(a), 0.004 * cos(a), 0.004) * sin(pi * t)

    tube(
        strand,
        lambda t: (0.002 + 0.0007 * sin(j)) * (1 - 0.82 * t),
        rng.choice(hair[1:]),
        17,
    )


def seam(fn, n, material=thread):
    tube(fn, 0.0019, material, n)
    for j in range(n // 2):
        ridge(lambda t: fn((2 * j + t) / n), 0.0024, gold, 4)


for s, (a, k, f) in legs.items():
    side = int(s)
    brush.bone = "Thigh." + s

    def hose(u, v):
        return (
            0.096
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
        lambda u, v: (225 + 8 * sin(tau * v), 589 + 102 * u),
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
        lambda u, v: (269 + 11 * sin(tau * v), 694 + 149 * u),
    )
    for u in (0.013, 0.043, 0.81, 0.867):
        tube(lambda t: calf(u, t), 0.0031, leather, 28)
    seam(lambda t: calf(t, 0.5 + 0.25 * side), 43)
    for j in range(9):
        bead(calf(0.089 + j * 0.087, 0.5 + side * 0.232), 0.0038, dark_iron)
    brush.bone = "Boot." + s
    yaw = Q(Z, 0.327 * side - 0.196)

    def boot(u, v):
        a = tau * u
        w, d, y, z = at(
            v,
            [
                (0.002, 0.046, 0.039, 0),
                (0.049, 0.119, 0.057, 0),
                (0.051, 0.125, 0.058, 0.016),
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
        lambda u, v: (254 + 19 * sin(u * tau), 941 - 68 * v),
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
brush.bone = "Spine"


def court(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.163, 0.126, 0.941),
            (0.151, 0.117, 1.081),
            (0.146, 0.114, 1.167),
            (0.148, 0.116, 1.218),
            (0.156, 0.128, 1.311),
            (0.18, 0.133, 1.399),
            (0.211, 0.136, 1.511),
            (0.187, 0.117, 1.578),
            (0.088, 0.082, 1.651),
        ],
    )
    fold = 0.0041 * cos(28 * v + 4 * sin(11 * a)) + 0.0027 * sin(39 * v + 7 * a)
    return pt((w + fold) * sin(a), (d + fold) * cos(a), z)


patch(
    "Doublet", court, 101, 54, front, lambda u, v: (231 + 6 * sin(7 * u), 343 - 68 * v)
)


def star(p, r):
    ring(p, X * r, Z * r, 0.0023, brass, 23)
    ring(p + toward * 0.002, X * r * 0.74, Z * r * 0.74, 0.0015, metal, 20)
    oval(p + toward * 0.002, X * r * 0.533, Y * 0.005, Z * r * 0.533, dark_iron, 15)
    for j in range(8):
        a = j * tau / 8
        taper(
            lambda t: p
            + (X * sin(a) + Z * cos(a)) * r * (0.291 + 1.236 * t)
            + toward * (0.005 + 0.002 * t),
            r * 0.181,
            gold,
            8,
        )
    bead(p + toward * 0.008, r * 0.296, red)


for j in range(6):
    mark = 0.411 + 0.041 * j
    p = court(0.0, mark) + toward * 0.008
    for side in (-1, 1):
        q = p + pt(side * 0.026, -0.004, 0.003 * side)
        tube(lambda t: p.lerp(q, t) + Z * 0.003 * sin(t * pi), 0.0032, brass, 9)
        ring(q, X * 0.007, Z * 0.007, 0.0017, gold, 13)
        bead(q, 0.0041, dark_iron)
        ridge(
            lambda t: q + pt(side * 0.02 * t, -0.007 * t, 0.011 * sin(4 * t)),
            0.0026,
            brass,
        )


# The pale neck is seated in a gathered velvet stock, turned up
# toward the high points of the stiff collar.
def stock(u, v):
    a = tau * u
    r = 0.109 - 0.016 * v + 0.0021 * cos(24 * v + 4 * a)
    return pt(
        r * sin(a),
        0.019 + r * cos(a),
        1.558 + 0.113 * v - 0.027 * cos(a) + 0.005 * sin(3 * a),
    )


patch(
    "Stock", stock, 69, 21, front, lambda u, v: (233 + 4 * cos(tau * u), 309 - 38 * v)
)
for v in (0.748, 0.821, 0.963):
    tube(lambda t: stock(t, v), 0.00171, brass, 63)
patch(
    "Shirt",
    lambda u, v: pt(
        (u - 0.5) * (0.024 + 0.193 * v),
        0.142 - 0.047 * v**3 + 0.008 * cos(19 * u + 4 * v),
        1.401 + 0.22 * v,
    ),
    37,
    23,
    front,
    lambda u, v: (209 + 12 * u, 210 - 27 * v),
)
for side in (-1, 1):

    def wrap(u, v):
        a = side * 0.083 * (1 - v) + side * 0.076 * v
        return pt(
            a * (0.1 + u) * (0.27 + v),
            0.147 - 0.027 * u - 0.048 * v**4 + 0.004 * cos(33 * v + 5 * u),
            1.354 + 0.234 * v - 0.018 * u,
        )

    patch("Revers", wrap, 24, 31, front, lambda u, v: (226 + 8 * u, 317 - 40 * v))
    seam(lambda t: wrap(0.053, t), 28)

    def collar(u, v):
        a = side * (0.197 + u * 2.974)
        return pt(
            (0.124 - 0.031 * v) * sin(a),
            (0.149 - 0.028 * v) * cos(a) + 0.019,
            1.502 + 0.181 * v - 0.042 * cos(a) + 0.022 * cos(4 * a) * v,
        )

    patch(
        "Standing collar",
        collar,
        49,
        27,
        front,
        lambda u, v: (274 + 11 * sin(tau * u), 176 - 33 * v),
    )
    seam(lambda t: collar(t, 0.991), 51)
    seam(lambda t: collar(0.017, t), 23)

    def lapel(u, v):
        path = [
            pt(0.124, 0.081, 1.034),
            pt(0.113, 0.117, 1.201),
            pt(0.104, 0.162, 1.381),
            pt(0.113, 0.177, 1.469),
            pt(0.099, 0.163, 1.537),
            pt(0.074, 0.129, 1.626),
        ]
        p = wave(path, v)
        width = at(
            v,
            [
                (0.041,),
                (0.061,),
                (0.044,),
                (0.048,),
                (0.097,),
                (0.043,),
                (0.074,),
                (0.044,),
                (0.009,),
            ],
        )[0]
        p += pt(width * u, -0.043 * u * u + 0.005 * sin(17 * v + 4 * u), 0.019 * u)
        p.x *= side
        return p

    patch("Lapel", lapel, 23, 49, front, lambda u, v: (282 + 7 * u, 227 - 34 * v))
    for u in (0.031, 0.888, 0.971):
        seam(lambda t: lapel(u, t), 52, brass)
    star(lapel(0.37, 0.748) + toward * 0.002, 0.017)

    # Pointed shoulder mantle with two turned-back corners.
    def mantle(u, v):
        a = (0.611 + 2.603 * u) * side
        w, d, z = at(
            v,
            [
                (0.113, 0.126, 1.614),
                (0.214, 0.137, 1.587),
                (0.261, 0.161, 1.556),
                (0.289, 0.19, 1.483),
                (0.311, 0.211, 1.354),
            ],
        )
        fold = 0.007 * sin(7 * a + 3 * v) + 0.005 * sin(13 * a - v)
        return pt(
            (w + fold) * sin(a),
            (d + fold) * cos(a),
            z - 0.036 * cos(a) + v**3 * (0.074 * sin(3 * a * side) - 0.079 * cos(a)),
        )

    patch(
        "Mantle",
        mantle,
        67,
        37,
        front,
        lambda u, v: (323 + 14 * cos(5 * u), 193 + 58 * v),
    )
    for v in (0.43, 0.46, 0.964, 0.989):
        seam(lambda t: mantle(t, v), 71)
    seam(lambda t: mantle(0.003, t), 34)
    for j in range(12):
        p = mantle(0.061 + 0.077 * j, 0.437)
        bead(p, 0.0034, brass)
brush.bone = "Cravat"
star(pt(0, 0.139, 1.566), 0.025)
for j in range(4):
    bead(pt(0, 0.147, 1.534 - 0.011 * j), 0.005, brass)
for side in (-1, 1):
    s = str(side)
    brush.bone = "Chain." + s
    q = pt(0.183 * side, 0.172, 1.369)
    for j in range(18):
        p = q + pt(side * 0.011 * sin(j * 0.339), 0.014 * sin(0.227 * j), -0.011 * j)
        ring(
            p,
            X * 0.0051 if j % 2 else Y * 0.0047,
            Z * 0.0081,
            0.00151,
            gold if j % 2 else brass,
            11,
        )
    oval(p - 0.019 * Z, X * 0.012, Y * 0.011, Z * 0.024, brass, 19)
# Broad slant belt and pierced buckle.
brush.bone = "Spine"


def belt(u, v):
    return pt(
        0.164 * sin(u * tau),
        0.132 * cos(u * tau),
        1.126 + 0.046 * sin(u * tau) + 0.049 * v,
    )


patch("Belt", belt, 78, 8, front, lambda u, v: (237 + 8 * sin(tau * u), 358 + 6 * v))
for v in (0.061, 0.946):
    seam(lambda t: belt(t, v), 83)
for j in range(24):
    bead(belt(j / 24, 0.443), 0.0047, dark_iron)
star(pt(-0.024, 0.139, 1.142), 0.039)
brush.bone = "Sash"


def fall(u, v):
    return pt(
        -0.119 + 0.112 * u + 0.043 * v,
        0.154 + 0.049 * (1 - v) + 0.013 * cos(17 * u + 7 * v),
        0.472 + 0.645 * v + 0.118 * u * (1 - v) + 0.019 * sin(13 * u),
    )


patch("Sash", fall, 27, 39, front, lambda u, v: (170 + 12 * u, 597 - 116 * v))
for u in (0.027, 0.929):
    seam(lambda t: fall(u, t), 62, brass)
# Feather-cut skirts and a separate rain cape. Blend neighbouring
# stations so dark lining remains continuous through the cast.
for label, n in (("Train", 7), ("Cape", 5)):
    cape = label == "Cape"
    start = 1.153 if cape else 0.374
    angle = (tau - 2 * start) / n
    for j in range(n):
        brush.bone = f"{label}.{j}"

        def panel(u, v):
            a = start + angle * (j + u)
            if cape:
                w = 0.254 + 0.174 * v
                d = 0.196 + 0.123 * v
                z = 1.594 - v * (0.886 - 0.067 * cos(3 * a))
                y = -0.191 * v
            else:
                w = 0.163 + 0.157 * v
                d = 0.139 + 0.217 * v
                z = 1.208 - v * (0.974 - 0.091 * cos(5 * a) + 0.047 * sin(a))
                y = -0.049 * v
            fold = (
                (0.011 + 0.008 * v) * sin(14 * a + 2 * v)
                + 0.007 * sin(23 * a - 5 * v)
                + 0.003 * sin(41 * a - 2 * v)
            )
            return pt(
                (w + fold) * sin(a),
                y + (d + fold) * cos(a),
                z + v**5 * (0.027 * sin(41 * a) + 0.015 * cos(67 * a)),
            )

        patch(
            label,
            panel,
            27,
            48,
            front,
            lambda u, v: (
                (381 + 12 * sin(u * 4), 337 + 177 * v)
                if cape
                else (296 + 10 * sin(2 * u + j), 665 + 79 * v)
            ),
        )
        if cape:
            for k in range(4):

                def bough(t):
                    return panel(
                        (k + 0.5 + 0.353 * sin(6 * t)) / 4,
                        0.871 + 0.067 * t - 0.021 * sin(4 * t),
                    )

                ridge(bough, 0.0022, brass, 18)
                bead(bough(0.27), 0.0039, brass)
        if j in (0, n - 1):
            edge = 0 if not j else 1
            for k in range(2):
                seam(lambda t: panel(abs(edge - 0.027 * k), t), 67, brass)
        seam(lambda t: panel(t, 0.962), 28, brass)
        for k in range(26):
            u = k / 26
            p = panel(u, 1)
            taper(
                lambda t: p
                + pt(
                    0.004 * sin(t * 7 + k) * t,
                    0.007 * t,
                    -(0.016 + 0.018 * sin(4 * k)) * t,
                ),
                0.0024,
                rng.choice([cloth, leather, thread]),
                6,
            )
    for obj in list(scene.objects):
        if (
            obj.type != "MESH"
            or len(obj.vertex_groups) != 1
            or not obj.vertex_groups[0].name.startswith(label + ".")
        ):
            continue
        j = int(obj.vertex_groups[0].name.split(".")[1])

        def blend(v):
            pos = v.co
            off = (pos.z - 1.594) * 0.216 if cape else (pos.z - 1.208) * 0.049
            a = atan2(pos.x, -pos.y - off) % tau
            r = (a - start) / angle - j
            other = j + (-1 if r < 0.5 else 1)
            w = min(1, abs(r - 0.5)) if 0 <= other < n else 0
            return {f"{label}.{j}": 1 - w, f"{label}.{other}": w}

        zone(obj, [([v.index], blend(v)) for v in obj.data.vertices])
for s, (a, e, h) in arms.items():
    side = int(s)
    brush.bone = "Arm." + s
    sleeve = arc(
        a,
        e,
        lambda u, v: 0.067
        - 0.018 * u
        + 0.005 * sin(11 * tau * u + 8 * v)
        + 0.004 * cos(7 * tau * v + 9 * u),
    )
    patch(
        "Sleeve",
        sleeve,
        42,
        27,
        front,
        lambda u, v: (344 + 7 * sin(tau * v), 262 + 57 * u),
    )
    oval(e, X * 0.048, Y * 0.048, Z * 0.048, cloth, 19)
    brush.bone = "Forearm." + s
    cuff = arc(
        e,
        h,
        lambda u, v: 0.046
        - 0.016 * u
        + 0.004 * cos(5 * tau * v + 9 * u)
        + 0.0041 * sin(7 * tau * u + 17 * v),
    )
    patch(
        "Wrinkles",
        cuff,
        36,
        34,
        front,
        lambda u, v: (342 + 8 * sin(tau * v), 294 + 35 * u),
    )
    brocade = arc(
        e.lerp(h, 0.517),
        h.lerp(e, 0.071),
        lambda u, v: 0.05 + 0.011 * u + 0.004 * sin(8 * tau * v + 2 * u),
    )
    patch(
        "Turnback",
        brocade,
        21,
        41,
        front,
        lambda u, v: (319 + 14 * sin(tau * v), 342 + 28 * u),
    )
    for u in (0.043, 0.114, 0.881, 0.971):
        seam(lambda t: brocade(u, t), 41, brass)
    for j in range(4):
        bead(brocade(0.241 + 0.18 * j, 0.464), 0.0048, brass)
    ruff = arc(
        e.lerp(h, 0.79),
        h + (h - e).normalized() * 0.032,
        lambda u, v: 0.039
        + 0.013 * u
        + 0.009 * sin(13 * tau * v + 2 * u)
        + 0.006 * cos(21 * tau * v - 4 * u),
    )
    patch(
        "Frill",
        ruff,
        16,
        84,
        front,
        lambda u, v: (275 + 6 * sin(tau * v), 363 + 11 * u),
    )
    for u in (0.77, 0.94):
        tube(lambda t: ruff(u, t), 0.0023, linen, 84)
    brush.bone = "Hand." + s
    p = grip if side < 0 else letter + pt(0.001, 0, 0.096)
    center = p + pt(side * 0.026, -0.003, 0.009)
    patch(
        "Glove",
        arc(
            h + (h - p).normalized() * 0.021,
            center - Z * 0.021,
            lambda u, v: 0.036 + 0.004 * cos(11 * u + 23 * v),
        ),
        24,
        34,
        front,
        lambda u, v: (241 + 7 * sin(tau * v), 393 + 18 * u),
    )
    oval(center, X * 0.032, Y * 0.039, Z * 0.044, leather, 18)
    for j in range(4):
        base = p + pt(0.003 * side * sin(j * 3), 0.002 * cos(j), 0.031 - j * 0.0185)
        path = [
            base + pt(0.047 * side, -0.001, 0.009),
            base + pt(0.042 * side, 0.026 - 0.002 * j, 0.003 - 0.001 * j),
            base + pt(0.019 * side, 0.036 - 0.002 * j, 0.004 - 0.002 * j),
            base + pt(-0.011 * side, 0.027, -0.002 - 0.001 * j),
            base + pt(-0.021 * side, 0.007, -0.005 - 0.001 * j),
        ]

        def finger(t):
            return wave(path, t) + pt(
                0.007 * side * (0.5 - j / 3), 0, -0.008 * t * t * j / 3
            )

        tube(finger, lambda t: 0.0111 - 0.0044 * t + 0.0015 * cos(17 * t), leather, 19)
        for u in (0.231, 0.492, 0.752):
            bead(finger(u), 0.0113 - 0.002 * u, leather)
            ridge(
                lambda t: finger(u + 0.029 * t)
                + pt(0.009 * side * cos(t * pi), 0.0094, 0.009 * sin(t * pi)),
                0.0011,
                crease,
                7,
            )
        ridge(
            lambda t: finger(t * 0.73) + pt(0.008 * side * (1 - t), 0.009 * t, 0),
            0.0011,
            crease,
            9,
        )
    thumb = [
        center + pt(0, -0.016, 0.031),
        p + pt(0.016 * side, -0.026, 0.042),
        p + pt(-0.013 * side, -0.017, 0.046),
        p + pt(-0.026 * side, 0.011, 0.028),
    ]
    tube(lambda t: wave(thumb, t), lambda t: 0.015 - 0.006 * t, leather, 17)
    for j in range(3):
        ridge(
            lambda t: h.lerp(center, t)
            + pt(0.031 * side, 0.011 * (j - 1), 0.009 * sin(t * pi)),
            0.00128,
            brass,
        )
# Court regalia and a double loop in tarnished silver.
brush.bone = "Insignia"
rod = arc(
    grip + Z * 0.061, tip, lambda u, v: 0.0127 - 0.0086 * u + 0.00071 * cos(6 * v * tau)
)
brush.grid("Silver insignia", rod, 31, 12, metal)
for u in (0.01, 0.027, 0.117, 0.129, 0.179, 0.186, 0.966, 0.997):
    tube(lambda t: rod(u, t), 0.0039, dark_iron, 17)
bead(tip, 0.0058, brass)
bead(grip + Z * 0.061, 0.021, dark_iron)
for side in (-1, 1):
    p = grip + pt(side * 0.031, 0.011, -0.075 + 0.011 * side)
    ring(p, pt(0.044, 0, 0.019 * side), pt(0, 0.036, 0.013), 0.0042, metal)
    ring(p, pt(0.038, 0, 0.016 * side), pt(0, 0.03, 0.009), 0.0027, dark_iron)
ring(grip + pt(-0.011, 0.019, -0.108), 0.031 * X, 0.03 * Y, 0.008, dark_iron)
# The writs share a leather ribbon. A loose signet gleams, flies
# out to leave its impression, then draws back into the knot.
brush.bone = "Dispatches"
for side in (-1, 1):
    p = letter + pt(side * 0.017, 0.003 * side, 0.039 * side)
    rot = Q(Y, side * 0.411)

    def note(u, v):
        return p + rot @ pt(
            0.187 * (u - 0.5),
            0.003 * sin(5 * u) + 0.011 * (1 - v) ** 4,
            0.148 * (v - 0.5) + 0.002 * cos(38 * u),
        )

    patch("Forfeit", note, 31, 21, front, lambda u, v: (293 + 9 * u, 463 + 16 * v))
    for v in (0.021, 0.99):
        tube(lambda t: note(t, v), 0.0012, brass, 23)
    for j in range(6):
        ridge(lambda t: note(0.153 + 0.632 * t, 0.551 + 0.051 * j), 0.00066, crease, 9)
    p0 = note(0.284, 0.344) + toward * 0.006
    oval(p0, X * 0.022, Y * 0.005, Z * 0.021, red, 21)
    ring(p0 + toward * 0.004, X * 0.017, Z * 0.016, 0.0023, scarlet, 23)
    tube(
        lambda t: p0.lerp(seal, t)
        + pt(side * 0.014 * sin(t * pi), 0.009 * sin(t * pi), 0),
        0.0034,
        red,
        13,
    )
p = letter + Z * 0.096
ring(p - Z * 0.039, X * 0.063, Z * 0.048, 0.0064, dark_iron, 39)
ring(p - Z * 0.039, X * 0.058, Z * 0.041, 0.0022, gold, 38)
bead(p + Z * 0.053, 0.015, metal)
tube(lambda t: (p + Z * 0.056).lerp(seal - Z * 0.039, t), 0.0134, leather, 19)
for j in range(3):
    taper(
        lambda t: seal
        + pt(
            0.008 * j + 0.006 * sin(t * 6 + j),
            -0.007,
            0.008 - (0.116 + 0.016 * sin(j)) * t,
        ),
        0.0052,
        brass,
    )
brush.bone = "Signet"


def wax(u, v):
    a = tau * u
    r, d = at(
        v,
        [
            (0.001, -0.007),
            (0.033, -0.007),
            (0.036, 0.004),
            (0.031, 0.009),
            (0.026, 0.008),
            (0.021, 0.005),
            (0, 0.005),
        ],
    )
    return seal + pt(r * sin(a), d, r * cos(a)) * (1 + 0.049 * sin(11 * a))


brush.grid("Seal", wax, 46, 24, red)
star(seal + toward * 0.007, 0.018)
for j in range(3):

    def strand(t):
        a = tau * j / 3 + t * 1.691
        return seal + pt(0.024 * cos(a), -0.074 * t, 0.024 * sin(a))

    taper(strand, 0.0037, scarlet, 19)
# Eight red flakes peel off the edge of the seal and wheel in
# its wake. At rest they close up into the scalloped wax border.
ruby = pigment("Crushed carmine", (0.367, 0.029, 0.009), 0.274)
for j in range(8):
    brush.bone = f"Fleck.{j}"
    p = rig.data.bones[brush.bone].head_local
    q = Q(Y, tau * j / 8)
    oval(p, q @ X * 0.011, Y * 0.009, q @ Z * 0.009, ruby, 13)
    ridge(
        lambda t: p + q @ pt(0.004 * sin(t * pi), 0.009, 0.006 - 0.012 * t),
        0.0015,
        gold,
    )
bpy.ops.object.select_all(action="DESELECT")
for obj in pieces + [body]:
    obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
finish(body, rig, None)
low = {f"Train.{j}": [] for j in range(7)}
for v in body.data.vertices:
    if v.co.z > 0.426:
        continue
    for w in v.groups:
        n = body.vertex_groups[w.group].name
        if n in low:
            low[n].append(v.co.copy() - rig.data.bones[n].head_local)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    breath = float(name == "Idle") * sin(2 * p)
    # He listens, tests the weight of the writ, then turns his
    # good eye toward the door without moving either foot.
    study = beat("Idle", 0.021, 0.196, 0.302, 0.447)
    listen = beat("Idle", 0.234, 0.411, 0.509, 0.603)
    turn = beat("Idle", 0.472, 0.636, 0.739, 0.873)
    disdain = beat("Idle", 0.719, 0.841, 0.911, 0.982)
    blink = beat("Idle", 0.263, 0.281, 0.297, 0.326) + beat(
        "Idle", 0.742, 0.767, 0.773, 0.801
    )
    # A flash of sealing wax against the heart, one long stride,
    # the stamp flies out flat. His arm catches up on the return.
    show = beat("Attack", 0.011, 0.143, 0.193, 0.297)
    gather = beat("Attack", 0.131, 0.273, 0.341, 0.476)
    plant = beat("Attack", 0.254, 0.463, 0.659, 0.911)
    send = beat("Attack", 0.329, 0.489, 0.549, 0.731)
    mark = beat("Attack", 0.372, 34 / 66, 0.516, 0.712)
    catch = beat("Attack", 0.547, 0.697, 0.751, 0.891)
    conceal = beat("Attack", 0.762, 0.856, 0.902, 0.993)
    # Recoil shoulder first; the clasp and locks pull forward.
    flinch = beat("Hit", 0, 0.15, 0.187, 0.37)
    guard = beat("Hit", 0.131, 0.336, 0.463, 0.676)
    mend = beat("Hit", 0.389, 0.646, 0.757, 0.98)
    # The broken oath. Lift it for inspection, draw the writ
    # across his body and sweep out into a curt, formal bow.
    salute = beat("Victory", 0.017, 0.221, 0.357, 0.527)
    parade = beat("Victory", 0.193, 0.386, 0.491, 0.663)
    sweep = beat("Victory", 0.397, 0.563, 0.674, 0.817)
    bow = beat("Victory", 0.553, 0.76, 0.837, 0.968)
    rise = beat("Victory", 0.819, 0.969)
    # A failed bow. The seal goes dark behind his arm. He sinks
    # onto bent legs, holding the dispatches over the slate.
    slip = beat("Yield", 0.014, 0.141, 0.197, 0.396)
    sink = beat("Yield", 0.146, 0.491)
    stagger = beat("Yield", 0.316, 0.514, 0.576, 0.739)
    kneel = beat("Yield", 0.487, 0.779)
    slump = beat("Yield", 0.649, 0.937)
    lean = (
        0.027 * breath
        - 0.133 * stride
        + 0.077 * study
        - 0.109 * listen
        + 0.141 * turn
        - 0.109 * disdain
        + 0.161 * show
        - 0.223 * gather
        + 0.112 * plant
        + 0.103 * send
        - 0.148 * catch
        + 0.109 * conceal
        + 0.23 * flinch
        - 0.263 * guard
        + 0.154 * mend
        + 0.117 * salute
        - 0.13 * parade
        + 0.218 * sweep
        - 0.111 * bow
        + 0.069 * rise
        - 0.26 * slip
        + 0.153 * sink
        - 0.208 * stagger
        + 0.219 * kneel
        - 0.114 * slump
    )
    yaw = (
        -0.106
        + 0.034 * breath
        + 0.186 * stride
        + 0.167 * study
        - 0.169 * listen
        + 0.193 * turn
        - 0.074 * disdain
        + 0.206 * show
        + 0.424 * gather
        - 0.173 * plant
        - 0.391 * send
        + 0.213 * catch
        + 0.161 * conceal
        - 0.311 * flinch
        + 0.373 * guard
        - 0.239 * mend
        + 0.244 * salute
        - 0.191 * parade
        - 0.513 * sweep
        + 0.314 * bow
        - 0.184 * rise
        - 0.381 * slip
        + 0.213 * sink
        - 0.217 * stagger
        + 0.112 * kneel
        + 0.179 * slump
    )
    pitch = (
        0.013
        + 0.019 * breath
        + 0.066 * walk
        + 0.071 * study
        - 0.089 * listen
        + 0.073 * turn
        - 0.042 * disdain
        + 0.056 * show
        - 0.119 * gather
        + 0.067 * plant
        + 0.173 * send
        - 0.143 * catch
        + 0.107 * conceal
        - 0.196 * flinch
        + 0.146 * guard
        + 0.114 * mend
        - 0.113 * salute
        + 0.072 * parade
        + 0.163 * sweep
        + 0.293 * bow
        - 0.124 * rise
        + 0.171 * slip
        + 0.147 * sink
        - 0.171 * stagger
        + 0.179 * kneel
        + 0.234 * slump
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, 0.337 * lean)
    shift = pt(
        0.319 * lean,
        0.027 * stride**2
        + 0.033 * study
        - 0.017 * listen
        + 0.021 * turn
        - 0.031 * disdain
        + 0.037 * show
        - 0.064 * gather
        + 0.154 * plant
        + 0.096 * send
        - 0.077 * catch
        + 0.026 * conceal
        - 0.063 * flinch
        + 0.059 * guard
        + 0.047 * mend
        - 0.047 * salute
        + 0.043 * parade
        + 0.071 * sweep
        + 0.064 * bow
        - 0.069 * rise
        + 0.113 * slip
        - 0.046 * sink
        + 0.031 * stagger
        + 0.041 * kneel
        + 0.016 * slump,
        -0.037 * walk
        + 0.031 * stride**2
        + 0.009 * breath
        - 0.014 * study
        - 0.017 * listen
        - 0.022 * turn
        - 0.011 * disdain
        - 0.026 * show
        - 0.037 * gather
        - 0.051 * plant
        - 0.039 * send
        - 0.036 * catch
        - 0.028 * conceal
        - 0.032 * flinch
        - 0.079 * guard
        - 0.061 * mend
        - 0.029 * salute
        - 0.014 * parade
        - 0.077 * sweep
        - 0.032 * bow
        - 0.024 * rise
        - 0.097 * slip
        - 0.193 * sink
        - 0.047 * stagger
        - 0.171 * kneel
        - 0.086 * slump,
    )
    feet = {}
    for s, (a, k, f) in legs.items():
        side = int(s)
        phase = p + pi * (side < 0)
        lift = walk * max(0, sin(phase)) ** 2
        step = beat("Attack", 0.254, 0.329, 0.367, 0.463) + beat(
            "Attack", 0.659, 0.727, 0.803, 0.911
        )
        dest = f + pt(
            side * (0.023 * lift + 0.051 * plant * (side > 0)),
            -0.194 * walk * cos(phase) + 0.274 * plant * (side > 0),
            0.099 * lift + 0.092 * step * (side > 0),
        )
        feet[s] = dest
        radius = (k - a).length + (f - k).length - 0.001
        limit = (
            dest.z
            - a.z
            + sqrt(max(0.001, radius**2 - (dest - a - shift).xy.length_squared))
        )
        shift.z = min(shift.z, limit)
    key("Root", Q(), shift)
    key("Spine", spine)
    head = (
        Q(
            Z,
            0.236
            - 0.601 * yaw
            - 0.177 * walk
            - 0.186 * study
            - 0.473 * listen
            + 0.419 * turn
            - 0.317 * disdain
            - 0.276 * show
            + 0.177 * gather
            - 0.163 * send
            + 0.334 * catch
            - 0.22 * conceal
            + 0.392 * flinch
            - 0.417 * guard
            + 0.281 * mend
            + 0.106 * salute
            - 0.411 * parade
            + 0.217 * sweep
            - 0.329 * bow
            + 0.273 * rise
            + 0.433 * slip
            - 0.314 * sink
            + 0.383 * stagger
            - 0.244 * kneel
            + 0.237 * slump,
        )
        @ Q(
            X,
            -0.491 * pitch
            + 0.087 * stride
            + 0.317 * study
            - 0.147 * listen
            - 0.113 * turn
            + 0.13 * disdain
            + 0.264 * show
            - 0.216 * gather
            + 0.164 * send
            + 0.233 * catch
            - 0.191 * conceal
            - 0.214 * flinch
            + 0.321 * guard
            + 0.179 * mend
            - 0.143 * salute
            + 0.173 * parade
            + 0.131 * sweep
            + 0.294 * bow
            - 0.163 * rise
            - 0.256 * slip
            + 0.262 * sink
            - 0.181 * stagger
            + 0.313 * kneel
            + 0.177 * slump,
        )
        @ Q(
            Y,
            -0.667 * lean
            + 0.103 * study
            - 0.149 * listen
            + 0.097 * turn
            + 0.111 * show
            - 0.196 * catch
            + 0.097 * mend
            - 0.131 * bow
            + 0.267 * slump,
        )
    )
    key("Head", head)
    key(
        "Jaw",
        Q(
            X,
            0.031 * study
            + 0.063 * show
            + 0.089 * send
            + 0.12 * flinch
            + 0.061 * guard
            + 0.043 * salute
            + 0.127 * slip
            + 0.046 * stagger,
        ),
    )
    trail = (
        0.071 * breath
        + 0.273 * stride
        + 0.107 * study
        - 0.117 * listen
        + 0.146 * turn
        - 0.113 * disdain
        + 0.246 * show
        - 0.317 * gather
        + 0.386 * send
        - 0.271 * catch
        + 0.193 * conceal
        - 0.323 * flinch
        + 0.317 * guard
        - 0.247 * mend
        + 0.191 * salute
        - 0.171 * parade
        + 0.37 * sweep
        - 0.242 * bow
        + 0.193 * rise
        + 0.294 * slip
        - 0.116 * sink
        + 0.236 * stagger
        - 0.153 * kneel
        + 0.211 * slump
    )
    key("Cravat", Q(X, -0.097 * trail) @ Q(Y, -0.193 * lean))
    key(
        "Sash",
        Q(
            X,
            -0.171
            - 0.157 * walk
            - 0.19 * trail
            - 0.213 * plant
            - 0.153 * sweep
            - 0.36 * sink
            - 0.562 * kneel
            - 0.271 * slump,
        )
        @ Q(Y, -0.297 * lean - 0.144 * stride),
    )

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

    for s, (a, k, f) in legs.items():
        side = int(s)
        upper, lower, dest = solve(
            a,
            k,
            f,
            feet[s] - shift,
            toward + X * side * (0.123 + 0.357 * plant + 0.791 * sink + 0.637 * kneel),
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
                    0.119 * study
                    - 0.154 * listen
                    + 0.117 * send
                    + 0.114 * guard
                    - 0.187 * slip
                    + 0.14 * kneel
                ),
            ),
            Z * (0.003 * listen - 0.002 * send - 0.003 * guard + 0.004 * slip),
        )
        key(
            "Lid." + s,
            Q(X, -0.17 * (blink + flinch + slump)),
            pt(0, 0.002, -0.007) * (blink + flinch + slump),
        )
        key(
            "Chain." + s,
            Q(X, -0.127 - 0.27 * trail - 0.136 * walk)
            @ Q(Y, side * 0.119 * trail - 0.136 * lean),
        )
        key(
            "Lock." + s,
            Q(X, -0.53 * trail - 0.172 * slump)
            @ Q(
                Y,
                -0.261 * lean
                + side * (-0.126 * walk - 0.13 * send - 0.217 * sweep - 0.216 * slump),
            ),
        )
        a, e, h = arms[s]
        if side < 0:
            dest = h + pt(
                -0.029
                - 0.037 * walk
                - 0.013 * turn
                - 0.033 * gather
                - 0.141 * send
                - 0.063 * catch
                - 0.113 * guard
                - 0.061 * salute
                - 0.134 * sweep
                - 0.073 * bow
                - 0.077 * slip
                - 0.19 * sink
                - 0.051 * kneel,
                0.027 * breath
                - 0.176 * stride
                + 0.027 * study
                - 0.037 * listen
                + 0.041 * turn
                - 0.071 * show
                + 0.109 * gather
                - 0.238 * send
                + 0.113 * catch
                + 0.031 * conceal
                + 0.146 * flinch
                + 0.187 * guard
                - 0.084 * mend
                + 0.168 * salute
                - 0.096 * parade
                - 0.113 * sweep
                + 0.096 * bow
                - 0.073 * rise
                + 0.169 * slip
                - 0.073 * sink
                + 0.203 * stagger
                + 0.113 * kneel,
                0.041 * walk
                + 0.028 * stride
                + 0.019 * study
                + 0.071 * listen
                + 0.026 * turn
                + 0.067 * show
                + 0.153 * gather
                + 0.083 * send
                + 0.117 * catch
                + 0.046 * conceal
                + 0.181 * flinch
                + 0.181 * guard
                + 0.084 * mend
                + 0.191 * salute
                + 0.091 * parade
                + 0.157 * sweep
                + 0.076 * bow
                + 0.101 * slip
                + 0.077 * sink
                + 0.174 * stagger
                + 0.077 * kneel,
            )
            angle = (
                0.092
                + 0.16 * walk
                + 0.173 * study
                + 0.261 * listen
                + 0.166 * turn
                + 0.214 * show
                + 0.39 * gather
                + 0.747 * send
                + 0.276 * catch
                + 0.109 * conceal
                + 0.491 * flinch
                + 0.576 * guard
                + 0.198 * mend
                + 0.519 * salute
                + 0.244 * parade
                + 0.647 * sweep
                + 0.311 * bow
                + 0.431 * slip
                + 0.39 * sink
                + 0.309 * stagger
                + 0.373 * kneel
                + 0.189 * slump
            )
            orient = Q(Y, angle) @ Q(
                X,
                -0.216 * trail
                - 0.137 * walk
                + 0.367 * send
                - 0.219 * guard
                + 0.443 * sweep
                - 0.219 * kneel,
            )
        else:
            dest = h + pt(
                0.027 * walk
                - 0.041 * study
                + 0.061 * listen
                + 0.041 * turn
                - 0.126 * show
                - 0.093 * gather
                + 0.019 * send
                - 0.043 * catch
                + 0.096 * conceal
                + 0.063 * flinch
                - 0.113 * guard
                + 0.049 * mend
                - 0.046 * salute
                - 0.106 * parade
                + 0.341 * sweep
                + 0.049 * bow
                + 0.089 * rise
                + 0.104 * slip
                + 0.041 * sink
                - 0.079 * stagger
                + 0.064 * kneel,
                0.027 * breath
                + 0.136 * stride
                + 0.091 * study
                - 0.039 * listen
                + 0.041 * turn
                + 0.099 * show
                + 0.044 * gather
                + 0.263 * send
                + 0.107 * catch
                - 0.059 * conceal
                + 0.117 * flinch
                + 0.081 * guard
                + 0.116 * mend
                + 0.069 * salute
                + 0.073 * parade
                + 0.094 * sweep
                - 0.09 * bow
                + 0.083 * rise
                + 0.077 * slip
                + 0.093 * sink
                - 0.086 * stagger
                + 0.107 * kneel,
                0.039 * walk
                + 0.057 * stride
                + 0.171 * study
                - 0.041 * listen
                + 0.091 * turn
                + 0.284 * show
                + 0.17 * gather
                + 0.201 * send
                + 0.128 * catch
                - 0.087 * conceal
                + 0.036 * flinch
                + 0.161 * guard
                + 0.074 * mend
                + 0.247 * salute
                + 0.199 * parade
                + 0.148 * sweep
                + 0.119 * bow
                + 0.083 * rise
                + 0.217 * slip
                - 0.039 * sink
                + 0.177 * stagger
                + 0.039 * kneel
                + 0.087 * slump,
            )
            orient = (
                spine
                @ Q(
                    Y,
                    -0.077
                    + 0.38 * trail
                    + 0.171 * study
                    - 0.276 * show
                    + 0.316 * send
                    + 0.196 * guard
                    - 0.169 * parade
                    - 0.317 * sweep
                    + 0.173 * bow
                    - 0.371 * slump,
                )
                @ Q(
                    X,
                    -0.187 * study
                    - 0.213 * show
                    - 0.793 * send
                    - 0.287 * catch
                    - 0.373 * salute
                    - 0.176 * sweep
                    - 0.223 * bow
                    - 0.211 * kneel,
                )
            )
        up, lower, actual = solve(a, e, h, dest, pt(0.617 * side, -0.794, -0.329))
        key("Arm." + s, up)
        key("Forearm." + s, up.inverted() @ lower)
        hand = hip + shift + spine @ (actual - hip)
        key("Hand." + s, (spine @ lower).inverted() @ orient)
        if side > 0:
            anchor = hand + orient @ (seal - h)
            point = anchor.lerp(pt(0, 1.893, 1.224), mark) + X * 0.151 * sin(mark * pi)
            signet = orient.slerp(Q(), mark) @ Q(Y, mark * tau)
            key("Signet", signet, point - shift - seal)
    for j in range(8):
        a = tau * (j / 8 + mark * 0.413)
        ring = 0.133 + 0.051 * sin(5 * j + mark * pi)
        delta = pt(
            ring * sin(a), -0.117 - 0.074 * sin(3 * j + mark * pi), ring * cos(a)
        )
        key(f"Fleck.{j}", Q(X, mark * (j + 2)) @ Q(Z, mark * 4), delta * mark)
    key("Insignia")
    key("Dispatches")
    for j in range(7):
        n = f"Train.{j}"
        a = 0.374 + (tau - 0.748) * (j + 0.5) / 7
        flare = (
            0.067
            + 0.114 * walk
            + 0.177 * plant
            + 0.127 * send
            + 0.071 * guard
            + 0.151 * sweep
            + 0.177 * sink
            + 0.251 * kneel
            + 0.201 * slump
        )
        q = Q(X, -flare * cos(a) + 0.113 * trail + 0.144 * stride * sin(a)) @ Q(
            Y, -flare * sin(a) - 0.197 * lean
        )
        low_z = (
            rig.data.bones[n].head_local.z + shift.z + min((q @ v).z for v in low[n])
        )
        key(n, q, Z * max(0, 0.012 - low_z))
    for j in range(5):
        a = 1.153 + (tau - 2.306) * (j + 0.5) / 5
        flare = (
            0.063
            + 0.102 * walk
            + 0.138 * plant
            + 0.193 * send
            + 0.127 * guard
            + 0.286 * sweep
            + 0.093 * sink
            + 0.149 * kneel
        )
        q = (
            Q(
                X,
                0.239 * pitch
                - flare * cos(a)
                + 0.18 * trail
                - 0.221 * kneel
                - 0.127 * slump,
            )
            @ Q(Y, -flare * sin(a) - 0.169 * lean)
            @ Q(Z, -0.327 * yaw)
        )
        key(f"Cape.{j}", q)


bake(rig, (114, 38, 66, 20, 92, 74), pose)
