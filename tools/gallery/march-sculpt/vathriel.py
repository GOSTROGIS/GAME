"""Vathriel, Prince of the Second Fever. Blender 4.3, -- model.glb.

The little face sings independently of the upper jaw. Both hands, the
iron halo, register, six cloven legs, and the split cope move on one rig.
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
rig = bpy.data.objects.new("Vathriel", bpy.data.armatures.new("The Ninth Dimming"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Prince", bpy.data.meshes.new("Prince of the Second Fever"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Absolution", "ARMATURE").object = rig
brush = portrait(rig)
rng = random.Random(91119)
toward = -Y
right = X
front = paint(
    "Smothered Kiln",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/vathriel.png",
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
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 720,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 900,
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


pallor = material("Corpse grey", (0.108, 0.073, 0.061))
mottle = material("Necrosis", (0.048, 0.026, 0.019))
hot = material("Sweat", (0.233, 0.167, 0.145))
inner = material("Palate", (0.031, 0.007, 0.005))
blood = material("Tongue", (0.119, 0.028, 0.018))
enamel = material("Enamel", (0.433, 0.296, 0.19))
deep = material("Unlit throat", (0.003, 0.0013, 0.0011))
deep.roughness = 1
horn = material("Hoof", (0.042, 0.025, 0.017))
iron = material("Halo", (0.02, 0.019, 0.021))
iron.metallic = 0.796
iron.roughness = 0.307
brass = material("Tarnish", (0.243, 0.124, 0.049))
brass.metallic = 0.687
gold = material("Orphrey thread", (0.39, 0.196, 0.063))
gold.metallic = 0.427
red = material("Madder", (0.081, 0.009, 0.006))
dark = material("Torn velvet", (0.026, 0.004, 0.003))
rim = material("Cope piping", (0.152, 0.049, 0.021))
black = material("Cassock", (0.018, 0.012, 0.01))
cream = material("Ruff", (0.219, 0.151, 0.103))
vellum = material("Fever chart", (0.402, 0.274, 0.171))
leather = material("Book calf", (0.059, 0.028, 0.015))
ink = material("Blood ink", (0.032, 0.009, 0.006))
wiry = [
    material("Bristles " + str(i), (0.033 * k, 0.021 * k, 0.016 * k))
    for i, k in enumerate([0.306, 0.583, 1, 1.513, 2.12])
]
glow = material("Last breath", (0.801, 0.164, 0.04))
glow.use_nodes = True
bsdf = glow.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.683, 0.131, 0.027, 1)
bsdf.inputs["Emission Color"].default_value = (0.81, 0.171, 0.023, 1)
bsdf.inputs["Emission Strength"].default_value = 2.311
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


hip = pt(0, 0, 1.721)
neck = pt(-0.029, 0.019, 2.934)
child = pt(0.017, 0.193, 3.161)
place("Root", hip - 0.134 * Z, hip)
place("Spine", hip, neck, "Root")
place("Head", neck, neck + Z * 0.539, "Spine")
place("Patient", child - Z * 0.118, child + Z * 0.107, "Head")
place("Chin", child + pt(0, 0.018, -0.041), child + pt(0, 0.074, -0.102), "Patient")
place("Halo", child + pt(0, 0.092, 0.067), child + pt(0, 0.142, -0.239), "Patient")
place("Ruff", neck, neck - Z * 0.174, "Spine")
seal = pt(0.003, 0.346, 2.363)
for j in range(9):
    place(f"Toll.{j}", seal, seal + toward * 0.124, "Spine")
arms = {
    "-1": (
        pt(-0.359, 0, 2.831),
        pt(-0.614, 0.164, 2.571),
        pt(-0.469, 0.321, 3.081),
        pt(-0.448, 0.336, 3.176),
    ),
    "1": (
        pt(0.342, 0.014, 2.787),
        pt(0.581, 0.13, 2.373),
        pt(0.41, 0.523, 2.309),
        pt(0.296, 0.621, 2.341),
    ),
}
digits = ["Index", "Middle", "Ring", "Little"]
for s, (a, e, w, h) in arms.items():
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, h, "Forearm." + s)
    place("Sleeve." + s, e + Z * 0.061, e - Z * 0.529, "Arm." + s)
    for j, d in enumerate(digits):
        p = (
            h + pt(-0.055 + j * 0.034, 0.004, 0.056)
            if s == "-1"
            else h + pt(-0.032, 0.002, 0.043 - 0.031 * j)
        )
        place(d + "." + s, p, p + (Z * 0.112 if s == "-1" else -X * 0.115), "Hand." + s)
    place("Thumb." + s, h, h + X * 0.091, "Hand." + s)
book = pt(0.234, 0.524, 2.396)
place("Register", book, book + Z * 0.209, "Hand.1")
place("Leaves", book + Z * 0.156, book + Z * 0.31, "Register")
for j in range(2):
    n = "Stole." + str(j)
    p = seal + pt((j * 2 - 1) * 0.183, -0.056, 0.421)
    place(n, p, p - Z * 0.656, "Spine")
    place(n + ".end", p - Z * 0.656, p - Z * 1.613, n)
legs = {}
for j in range(6):
    a = (j + 0.5) * tau / 6
    ray = pt(sin(a), cos(a), 0)
    base = hip + ray * 0.361
    knee = ray * (0.941 + 0.064 * sin(a * 3)) + Z * (1.196 + 0.031 * cos(3 * a))
    foot = ray * (1.31 + 0.051 * sin(3 * a)) + Z * 0.151
    legs[j] = base, knee, foot, ray
    place(f"Thigh.{j}", base, knee, "Root")
    place(f"Shin.{j}", knee, foot, f"Thigh.{j}")
    place(f"Foot.{j}", foot, foot + toward * 0.104 - Z * 0.135, f"Shin.{j}")
    place(f"Split.{j}", base + Z * 0.226, knee + Z * 0.106, "Root")
    panel = hip + pt(0.381 * sin(j * tau / 6), 0.381 * cos(j * tau / 6), 0.269)
    place(f"Train.{j}", panel, panel - Z * 1.312, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# Outer skull. The nearest eyebrow and the ridge of the wide open jaw
# are part of one surface. The throat has its own recessed lining.
brush.bone = "Head"


def bump(x, z, c, h, w, d):
    return exp(-(((x - c) / w) ** 2) - ((z - h) / d) ** 2)


def skull(u, v):
    w, r, c, y, z = at(
        v,
        [
            (0.196, 0.157, -0.046, -0.041, 2.932),
            (0.182, 0.171, -0.071, -0.037, 3.086),
            (0.172, 0.173, -0.098, -0.051, 3.286),
            (0.144, 0.174, -0.106, -0.034, 3.407),
            (0.166, 0.173, -0.097, -0.033, 3.473),
            (0.161, 0.154, -0.092, -0.038, 3.541),
            (0.139, 0.144, -0.091, -0.044, 3.586),
            (0.091, 0.091, -0.089, -0.037, 3.631),
            (0, 0, -0.081, -0.043, 3.648),
        ],
    )
    gap = 1.22 * sqrt(max(0, 1 - smooth((v - 0.281) / 0.169)))
    a = gap + (tau - 2 * gap) * u
    x = w * sin(a)
    f = max(0, cos(a))
    z += 0.047 * f * (1 - smooth((v - 0.317) / 0.572))
    d = r * cos(a) + f**2 * (
        0.047 * bump(abs(x), z, 0.076, 3.565, 0.057, 0.023)
        - 0.034 * bump(abs(x), z, 0.081, 3.526, 0.039, 0.023)
        + 0.026 * bump(abs(x), z, 0.109, 3.467, 0.039, 0.021)
    )
    return pt(c + x + 0.021 * f, y + d + 0.064 * f * max(0, 0.431 - v) * 3.7, z)


patch(
    "Fevered cranium",
    skull,
    84,
    71,
    front,
    lambda u, v: (291 + 7 * sin(tau * u) + 2 * cos(v * 7), 47 - 32 * v),
)


def lip(a):
    t = abs(a)
    w = 0.138 * sin(min(1, t * 2.21) * pi / 2)
    return pt(
        -0.071 + 0.104 * t + w * (-1 if a < 0 else 1),
        0.171 + 0.151 * t + 0.017 * sin(t * 3.41),
        3.441 - 0.506 * t**1.387,
    )


# Inflamed orbital recesses. A sliver of reflected light sits at the
# very bottom of each otherwise black eye.
for side in (-1, 1):
    p = pt(-0.072 + 0.077 * side, 0.111, 3.526)

    # Under each lifted brow the orbital rim folds into the skull.
    def orbit(u, v):
        a = tau * u
        q = cos(a)
        width = 0.028 + 0.042 * v
        height = 0.012 + 0.038 * v
        x = q * width
        z = sin(a) * height + 0.011 * q
        depth = (
            0.012 + 0.028 * sin(pi * v) - 0.012 * v - 0.067 * q * v - 0.071 * q * q * v
        )
        return p + pt(x * side, depth, z - 0.014 * q)

    patch(
        "Orbital fold",
        orbit,
        43,
        19,
        front,
        lambda u, v: (308 + 3 * cos(tau * u), 29 + 6 * sin(tau * u) - 11 * v),
    )
    oval(p + pt(0, 0.004, -0.002), X * 0.033, Y * 0.021, Z * 0.019, deep, 22)
    oval(p + pt(0, 0.018, -0.001), X * 0.013, Y * 0.011, Z * 0.012, mottle, 17)
    oval(p + pt(0, 0.027, -0.001), X * 0.009, Y * 0.004, Z * 0.01, deep, 17)
    bead(p + pt(0.002, 0.031, 0.003), 0.0021, hot)
    for j in range(4):

        def brow(t):
            return p + pt(
                side * (0.119 * t - 0.061),
                0.041 - 0.086 * t * t - 0.006 * j,
                0.021 + 0.026 * sin(pi * t) - 0.022 * t + 0.007 * j,
            )

        tube(
            brow,
            lambda t: 0.002 + (0.011 - 0.002 * j) * sin(pi * t),
            pallor if j % 2 == 0 else mottle,
            24,
        )
        tube(
            lambda t: orbit(0.537 + 0.429 * t, 0.291 + 0.163 * j),
            lambda t: 0.0013 + 0.0021 * sin(pi * t),
            mottle,
            17,
        )
    for j in range(8):
        rows = [
            p + pt(0.051 * side, -0.063, 0.017),
            p + pt(0.066 * side, -0.029, -0.024),
            p + pt(0.056 * side, 0.019, -0.058),
            p + pt(0.037 * side, 0.051, -0.081),
            lip(0.427 * side) + pt(0.011 * side, -0.034, -0.013),
        ]

        def malar(t):
            return wave(rows, t) + pt(
                (0.016 - 0.004 * j) * side, 0.003 * j, 0.006 * cos(4 * t + j)
            )

        tube(
            malar,
            lambda t: 0.0032 + 0.0087 * sin(pi * t),
            pallor if j % 2 else mottle,
            24,
        )
    ear = pt(-0.096 + 0.167 * side, -0.046, 3.391)
    oval(ear, 0.027 * X, 0.032 * Y, 0.056 * Z, mottle, 18)
    ring(ear + X * 0.019 * side, 0.028 * Y, 0.042 * Z, 0.0081, pallor)
    for j in range(2):
        tube(
            lambda t: ear
            + pt(
                0.026 * side,
                (0.019 - 0.006 * j) * cos(4.9 * t),
                (0.034 - 0.011 * j) * sin(4.9 * t),
            ),
            0.0046,
            pallor,
            17,
        )
    for j in range(4):
        tube(
            lambda t: ear
            + pt(
                -0.044 * side * t,
                -0.027 - 0.046 * t - 0.009 * j,
                0.028 + 0.067 * t + 0.006 * cos(6 * t + j),
            ),
            lambda t: 0.0012 + 0.0021 * sin(pi * t),
            mottle,
            21,
        )


# Long, pinched nasal bridge and two hollow nostrils.
def bridge(u, v):
    w, d, y, z = at(
        v,
        [
            (0.008, 0.009, 0.147, 3.441),
            (0.031, 0.024, 0.143, 3.46),
            (0.026, 0.032, 0.158, 3.485),
            (0.016, 0.022, 0.145, 3.531),
            (0.018, 0.027, 0.132, 3.568),
        ],
    )
    return pt(-0.073 + w * cos(tau * u), y + d * sin(tau * u), z)


patch("Nose", bridge, 35, 21, front, lambda u, v: (319 + 3 * cos(tau * u), 39 - 17 * v))
for i in (-1, 1):
    p = pt(-0.073 + i * 0.027, 0.163, 3.462)
    oval(p, X * 0.021, Y * 0.018, Z * 0.017, pallor, 17)
    oval(p + pt(0, 0.015, -0.005), X * 0.011, Y * 0.004, Z * 0.009, deep, 17)


# Three layered arches. The lower tooth row projects over the
# patient's brow and the second set retreats into the throat.
def palate(u, v):
    a = u * 2 - 1
    return lip(a) + pt(-0.064 * v, -0.231 * v, 0.034 * sin(pi * v) - 0.018 * v)


patch(
    "Palate", palate, 96, 21, front, lambda u, v: (342 + 8 * cos(tau * u), 75 + 11 * v)
)
for side in (-1, 1):

    def sinew(u, v):
        q = lip(u * side)
        return q.lerp(skull(0.927 if side < 0 else 0.073, 0.459 * (1 - u)), v) + pt(
            side * (0.032 + 0.006 * sin(41 * v + u)) * sin(v * pi),
            0.016 * sin(v * pi),
            0.023 * sin(v * pi),
        )

    patch(
        "Masseter",
        sinew,
        51,
        35,
        front,
        lambda u, v: (307 + 11 * v + 3 * sin(u * 9), 55 + 23 * u),
    )
    for j in range(7):

        def wrinkle(t):
            return sinew(
                0.111 + 0.562 * t, 0.017 + 0.017 * j + 0.011 * sin(tau * t + j)
            )

        tube(
            wrinkle,
            lambda t: 0.0007 + 0.0018 * sin(pi * t),
            pallor if j % 3 else mottle,
            21,
        )
    for j in range(8):
        tube(
            lambda t: sinew(
                0.31 + 0.673 * t, 0.059 + 0.053 * j + 0.036 * sin(4 * t + j)
            ),
            lambda t: 0.0012 + 0.0017 * sin(pi * t),
            mottle if j % 3 else pallor,
            26,
        )
    tube(lambda t: lip(t * side), lambda t: 0.011 + 0.006 * sin(pi * t), mottle, 51)
    tube(lambda t: lip(t * side) + pt(-0.007, -0.012, 0), 0.0057, blood, 48)
# Three-dimensional oral recess closes behind the patient.
for j in range(2):

    def vault(u, v):
        return palate(0.5 * u, 0.56 + 0.41 * j).lerp(
            palate(1 - 0.5 * u, 0.56 + 0.41 * j), v
        ) - toward * 0.097 * sin(pi * v)

    brush.grid("Soft palate", vault, 51, 31, inner if j == 0 else deep)
for row in range(2):
    for j in range(-13, 14):
        u = j / 27
        p = lip(u) + pt(0.021 * row, -0.001 - 0.012 * row, -0.074 * row)
        length = 0.022 + 0.006 * cos(11 * u) + 0.019 * (abs(j) == 8)
        q = p + pt(-0.014 * sin(4 * u), 0.003, -length + 0.018 * abs(u))
        tooth = arc(
            p,
            q,
            lambda t, v: (0.0043 + 0.0032 * abs(cos(4 * u)))
            * (1 - 0.97 * t ** (3 if abs(j) != 8 else 1)),
        )
        brush.grid("Ivory", tooth, 8, 9, enamel if j % 4 else cream)
        bead(p, 0.0082, mottle)
# Horned second portrait. The angular jaw, gaunt temples, jutting
# cheekbones and tense lower lids are modelled in local coordinates.
brush.bone = "Patient"


def patient(a, z):
    w, d, b = at(
        max(0, min(1, (z + 0.119) / 0.253)),
        [
            (0.017, 0.038, 0.029),
            (0.056, 0.064, 0.017),
            (0.066, 0.067, 0.004),
            (0.079, 0.072, 0),
            (0.077, 0.079, 0),
            (0.083, 0.084, -0.004),
            (0.065, 0.069, -0.009),
            (0, 0, -0.014),
        ],
    )
    x = w * sin(a)
    f = max(0, cos(a))
    relief = 0.02 * bump(
        abs(x), z, 0.034, 0.039 + 0.156 * abs(x), 0.024, 0.016
    ) - 0.016 * bump(abs(x), z, 0.034, 0.019, 0.023, 0.011)
    relief += 0.011 * bump(abs(x), z, 0.048, -0.013, 0.024, 0.013) - 0.011 * bump(
        abs(x), z, 0.049, -0.039, 0.018, 0.026
    )
    relief += 0.027 * bump(x, z, 0, -0.011, 0.011, 0.049) + 0.017 * bump(
        x, z, 0, -0.027, 0.014, 0.014
    )
    relief += 0.01 * bump(x, z, 0, -0.053, 0.033, 0.011) + 0.013 * bump(
        x, z, 0, -0.096, 0.027, 0.015
    )
    return child + pt(x, b + d * cos(a) + relief * f, z)


def mask(u, v):
    return patient((u - 0.5) * tau, -0.119 + 0.253 * v)


patch(
    "The supplicant",
    mask,
    82,
    64,
    front,
    lambda u, v: (355 + 15 * sin((u - 0.5) * tau), 137 - 51 * v),
)
for side in (-1, 1):
    p = patient(0.436 * side, 0.018)
    oval(p + 0.007 * toward, 0.018 * X, 0.012 * Y, 0.009 * Z, deep, 19)
    oval(p + 0.017 * toward, 0.005 * X, 0.003 * Y, 0.006 * Z, mottle)
    bead(p + pt(-0.001, 0.021, 0.003), 0.0017, hot)
    for j in range(3):
        tube(
            lambda t: patient(
                side * (0.168 + 0.581 * t), 0.043 + 0.012 * sin(2.63 * t) + 0.0041 * j
            )
            + toward * 0.0014,
            lambda t: 0.0011 + 0.0027 * sin(t * pi),
            mottle if j else pallor,
            19,
        )
        tube(
            lambda t: patient(
                side * (0.236 + 0.421 * t), 0.016 - (0.008 + 0.004 * j) * sin(pi * t)
            )
            + toward * 0.005,
            lambda t: 0.001 + 0.0014 * sin(pi * t),
            mottle if j else pallor,
            16,
        )
        tube(
            lambda t: patient(
                side * (0.062 + 0.014 * cos(4 * t + j)), 0.042 + 0.023 * t
            )
            + toward * 0.002,
            0.0016,
            mottle,
            13,
        )
    for j in range(3):
        tube(
            lambda t: patient(
                side * (0.024 + 0.527 * t), 0.069 + j * 0.008 + 0.002 * sin(4 * t + j)
            )
            + 0.0006 * toward,
            0.0011,
            mottle,
            17,
        )
    p = patient(0.159 * side, -0.026)
    oval(p, 0.009 * X, 0.007 * Y, 0.007 * Z, pallor)
    oval(p + pt(0, 0.006, -0.004), 0.005 * X, 0.002 * Y, 0.003 * Z, deep)
    tube(
        lambda t: patient(side * (0.264 + 0.242 * t), -0.024 - 0.053 * t)
        + 0.001 * toward,
        lambda t: 0.0007 + 0.0011 * sin(pi * t),
        mottle,
        18,
    )
    for j in range(3):
        p = patient((0.741 + 0.126 * j) * side, 0.051 - 0.031 * j) + 0.001 * toward
        oval(p, X * 0.0019, Y * 0.002, Z * 0.0033, hot)

    def hornpath(t):
        return child + pt(
            (0.054 + 0.041 * sin(2.617 * t)) * side,
            0.034 + 0.064 * t,
            0.081 + 0.097 * t + 0.011 * sin(4 * t),
        )

    tube(hornpath, lambda t: 0.023 * (1 - t) + 0.002 + 0.0015 * sin(63 * t), brass, 47)
    for j in range(11):
        t = 0.03 + 0.074 * j
        axis = (hornpath(t + 0.001) - hornpath(t - 0.001)).normalized()
        x = axis.cross(Y).normalized() * (0.025 - 0.022 * t)
        ring(hornpath(t), x, axis.cross(x), 0.0019, horn, 13)
for i in (-1, 1):

    def lipline(t):
        return (
            patient(
                0.989 * (t - 0.5),
                -0.057 + 0.004 * sin(pi * t) + i * 0.0038 * sin(pi * t),
            )
            + 0.003 * toward
        )

    tube(
        lipline,
        lambda t: 0.0011 + 0.0021 * sin(pi * t),
        mottle if i < 0 else pallor,
        29,
    )
brush.bone = "Chin"
tube(
    lambda t: patient(0.983 * (t - 0.5), -0.057 + 0.004 * sin(pi * t)) + 0.006 * toward,
    lambda t: 0.0007 + 0.0027 * sin(pi * t),
    deep,
    28,
)
for j in range(3):
    tube(
        lambda t: patient(0.566 * (t - 0.5), -0.071 - 0.006 * j) + 0.001 * toward,
        0.0011,
        mottle,
        11,
    )
brush.bone = "Patient"


def throat(u, v):
    a = tau * u
    r = 0.059 + 0.017 * v + 0.004 * cos(16 * a + v * 5)
    return child + pt(r * cos(a), r * sin(a) - 0.037 * v, -0.061 - 0.149 * v)


patch(
    "Patient throat",
    throat,
    49,
    23,
    front,
    lambda u, v: (345 + 8 * cos(tau * u), 129 + 12 * v),
)
for i in (-1, 1):
    tube(
        lambda t: child
        + pt(i * (0.059 - 0.043 * t), 0.02 - 0.008 * t, -0.063 - 0.127 * t),
        lambda t: 0.0067 - 0.005 * t,
        mottle,
        18,
    )
brush.bone = "Halo"


def halo(t):
    a = (t - 0.5) * pi
    return child + pt(0.131 * sin(a), 0.133 + 0.019 * cos(a), -0.044 - 0.197 * cos(a))


for side in (-1, 1):
    p = child + pt(side * 0.091, 0.082, 0.14)
    ring(p, X * 0.019, Z * 0.023, 0.0048, iron)
    tube(
        lambda t: wave(
            [p, p + pt(0.038 * side, 0.042, -0.063), halo(0.5 + 0.5 * side)], t
        ),
        0.0061,
        iron,
        23,
    )
    for j in range(8):
        ring(
            p + pt(0.002 * side * j, 0.003 * j, -0.014 * j),
            X * 0.007,
            Z * 0.011,
            0.0024,
            brass,
            11,
        )
tube(halo, 0.0097, iron, 57)
tube(lambda t: halo(t) + toward * 0.009, 0.0016, brass, 56)
for j in range(9):
    t = 0.173 + 0.0817 * j
    tube(
        lambda u: halo(t)
        + pt(0.024 * (t - 0.5) * u, 0, -(0.032 + 0.021 * (j == 4)) * u),
        lambda u: 0.007 * (1 - u) + 0.0007,
        iron,
        11,
    )
# The six shanks are separately skinned. Narrow edges of short hair
# run down the tibiae and break into long locks over the pasterns.
for j, (a, k, h, ray) in legs.items():
    side = Z.cross(ray)
    for upper in (True, False):
        brush.bone = ("Thigh." if upper else "Shin.") + str(j)
        start, end = (a, k) if upper else (k, h)
        axis = (end - start).normalized()
        normal = axis.cross(side)

        def leg(u, v):
            b = tau * u
            radius, heel = at(
                v,
                (
                    [
                        (0.149, 0),
                        (0.149, 0.004),
                        (0.127, 0.016),
                        (0.112, 0.011),
                        (0.103, 0),
                    ]
                    if upper
                    else [
                        (0.096, 0),
                        (0.076, -0.012),
                        (0.071, -0.021),
                        (0.066, -0.012),
                        (0.081, -0.007),
                        (0.058, 0),
                        (0.056, 0),
                        (0.071, 0),
                    ]
                ),
            )
            ripple = 0.0037 * sin(13 * b + 7 * v) + 0.0024 * cos(19 * b + 9 * v)
            return (
                start.lerp(end, v)
                + side * (0.944 * radius + ripple) * cos(b)
                + normal * ((radius + ripple) * sin(b) + heel)
            )

        patch(
            "Raw fleece",
            leg,
            39,
            31,
            front,
            lambda u, v: (606 + 6 * cos(tau * u) + 21 * v, 567 + 88 * v),
        )
        if not upper:
            oval(k, 0.107 * X, 0.103 * Y, 0.119 * Z, wiry[1], 18)
        for i in range(83 if upper else 119):
            u = rng.random()
            v = rng.uniform(0.021, 0.864)
            p = leg(u, v)
            hair = rng.uniform(0.071, 0.171)
            outward = (p - start.lerp(end, v)).normalized()

            def bristle(t):
                return (
                    p
                    + hair * t * axis
                    + outward * (0.022 * sin(pi * t) + 0.004 * cos(9 * t + i))
                    + side * 0.007 * sin(4 * t + i)
                )

            tube(bristle, lambda t: 0.0039 - 0.0036 * t, rng.choice(wiry), 7)
    brush.bone = f"Foot.{j}"
    toe = (toward * 0.9 + ray * 0.31).normalized()
    span = Z.cross(toe)
    oval(h, X * 0.068, Y * 0.063, Z * 0.056, wiry[1], 16)
    for sign in (-1, 1):
        # Leave a narrow, dark cleft and bevel both bearing surfaces.
        def clove(u, v):
            angle = tau * u
            w, d, x, y, z = at(
                v,
                [
                    (0.002, 0.003, 0.046, 0.038, 0),
                    (0.041, 0.098, 0.051, 0.039, 0),
                    (0.041, 0.101, 0.051, 0.039, 0.012),
                    (0.041, 0.094, 0.047, 0.032, 0.043),
                    (0.03, 0.068, 0.032, 0.022, 0.087),
                    (0.027, 0.044, 0.023, 0.006, 0.126),
                    (0.021, 0.031, 0.02, 0, 0.142),
                ],
            )
            return (
                h
                - Z * h.z
                + span * (sign * x + w * cos(angle))
                + toe * (y + d * sin(angle))
                + Z * z
            )

        patch(
            "Horn sheath",
            clove,
            27,
            19,
            front,
            lambda u, v: (325 + 5 * cos(tau * u), 864 - 29 * v),
        )
        tube(lambda t: clove(t, 0.318), 0.0027, horn, 27)
        for m in range(6):
            u = 0.11 + 0.051 * m
            tube(
                lambda t: clove(u + 0.011 * sin(4 * t), 0.32 + 0.527 * t),
                0.0018,
                rng.choice(wiry[1:]),
                11,
            )
        p = h + span * (0.043 * sign) - toe * 0.041
        tube(
            lambda t: p - toe * 0.051 * t - Z * 0.071 * t,
            lambda t: 0.024 - 0.022 * t,
            horn,
            11,
        )
    for j2 in range(28):
        a = tau * j2 / 28
        p = h + pt(0.061 * sin(a), 0.052 * cos(a), 0.019)
        length = rng.uniform(0.039, 0.091)
        tube(
            lambda t: p
            + pt(0.019 * t * sin(a), (0.017 + 0.021 * t) * t * cos(a), -length * t),
            lambda t: 0.0061 - 0.0053 * t,
            rng.choice(wiry),
            9,
        )
brush.bone = "Spine"


def torso(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.456, 0.342, 1.611),
            (0.368, 0.314, 1.892),
            (0.277, 0.248, 2.297),
            (0.323, 0.299, 2.483),
            (0.391, 0.303, 2.681),
            (0.417, 0.247, 2.791),
            (0.336, 0.196, 2.879),
            (0.129, 0.121, 2.946),
        ],
    )
    ripple = 0.009 * sin(21 * a + 4 * v) + 0.009 * cos(32 * a - 9 * v)
    return pt((w + ripple) * sin(a), (d + ripple) * cos(a), z)


patch(
    "Cassock",
    torso,
    81,
    39,
    front,
    lambda u, v: (366 + 13 * sin(tau * u), 433 - 184 * v),
)
for k in range(3):

    def sash(u, v):
        return torso(u, 0.271 + 0.043 * k + 0.061 * v) + pt(
            0.029 * sin(tau * u), 0.028 * cos(tau * u), 0.028 * sin(13 * u + 2 * k)
        )

    patch(
        "Wound silk",
        sash,
        76,
        9,
        front,
        lambda u, v: (356 + 17 * sin(tau * u), 278 + 9 * v),
    )
    tube(lambda t: sash(t, 0.91), 0.0046, wiry[1], 68)
for k in range(12):
    p = torso(0.006, 0.426 + 0.03 * k) + toward * 0.014
    bead(p, 0.013, brass)
    ring(p, 0.014 * X, 0.014 * Z, 0.0027, black, 13)
for side in (-1, 1):

    def cincture(t):
        return seal + pt(
            0.011 + 0.037 * t * side + 0.009 * sin(12 * t),
            0.071 * t + 0.013 * sin(8 * t),
            -0.374 * t,
        )

    tube(cincture, 0.016, leather, 32)
    for j in range(4):
        tube(
            lambda t: cincture(t)
            + pt(0.014 * sin(t * 33 + j), 0.013 * cos(t * 33 + j), 0),
            0.0034,
            brass,
            58,
        )
    p = cincture(1)
    for j in range(11):
        tube(
            lambda t: p
            + pt(
                0.021 * sin(j) * t, 0.009 * cos(j) * t, -0.151 * t + 0.021 * t * sin(j)
            ),
            0.0027,
            brass,
            9,
        )
    bead(p, 0.02, gold)
oval(seal, 0.043 * X, 0.031 * Y, 0.042 * Z, brass, 19)


def fray(fn, count, size):
    for i in range(count):
        u = rng.uniform(0.01, 0.99)
        p = fn(u)
        length = size * rng.uniform(0.21, 1.183)
        tube(
            lambda t: p
            + pt(0.009 * sin(9 * t + i), 0.009 * cos(7 * t + i), -length * t),
            lambda t: 0.0038 - 0.0033 * t,
            rng.choice([dark, rim, red, black, brass]),
            7,
        )


def orphrey(fn, n, reverse=False):
    # Gilt stem, repeated lily buds and the long inverted cross.
    for s in (-1, 1):
        tube(lambda t: fn(0.5 + 0.423 * s, t), 0.0046, brass, 49)
        tube(lambda t: fn(0.5 + 0.464 * s, t), 0.0029, rim, 48)
    for j in range(n):

        def b(x, y):
            return fn(x, (j + y) / n)

        if j % 2 == int(reverse):
            tube(lambda t: b(0.5, 0.09 + 0.837 * t), 0.0084, gold, 19)
            tube(lambda t: b(0.21 + 0.58 * t, 0.641), 0.0082, gold, 14)
            for x, y in ((0.5, 0.113), (0.232, 0.641), (0.768, 0.641), (0.5, 0.904)):
                bead(b(x, y), 0.0121, brass)
        else:
            tube(
                lambda t: b(0.5 + 0.036 * sin(6 * t), 0.119 + 0.803 * t),
                0.0034,
                brass,
                19,
            )
            for s in (-1, 1):
                for i in range(3):

                    def leaf(t):
                        return b(
                            0.5 + s * (0.287 * sin(t * 2.13)),
                            0.35 + 0.244 * i - 0.227 * t + 0.041 * sin(6 * t),
                        )

                    tube(leaf, lambda t: 0.0033 + 0.0071 * sin(pi * t), brass, 14)
                    bead(leaf(1), 0.0062, gold)
            bead(b(0.5, 0.129), 0.0134, iron)


# The two hanging fronts are hinged below the sash. Each lining
# continues past its neighbour, concealing the seam on the bend.
for j in range(2):
    side = 2 * j - 1

    def band(u, v):
        w = 0.188 + 0.097 * v
        return pt(
            side * (0.164 + 0.281 * v + 0.024 * sin(5 * v)) + (u - 0.5) * w,
            0.271 + 0.429 * v + 0.049 * sin(pi * v) + 0.016 * cos(11 * u + 6 * v),
            2.815 - (1.736 + 0.054 * j + 0.023 * sin(7 * u) + 0.011 * cos(23 * u)) * v,
        )

    for i in (0, 1):
        brush.bone = f"Stole.{j}" + (".end" if i else "")

        def strip(u, v):
            return band(u, (0.361 if i else 0) + (0.639 if i else 0.404) * v)

        patch("Stole", strip, 23, 31, front, lambda u, v: (273 + 47 * u, 498 + 114 * v))
        orphrey(strip, 3 if i else 2, bool(i))
        if i:
            fray(lambda t: strip(t, 1), 39, 0.132)
    brush.bone = "Spine"

    def lapel(u, v):
        return pt(
            side * (0.086 + 0.314 * u + 0.096 * v),
            0.336 - 0.273 * u + 0.027 * sin(pi * u) + 0.038 * v,
            2.931 - 0.141 * u - 0.37 * v + 0.192 * u * v,
        )

    patch("Orphrey", lapel, 24, 24, front, lambda u, v: (245 + 37 * u, 159 + 31 * v))
    orphrey(lapel, 2)


# Rear cope, deep gathered box pleats and a frayed hood point.
def backwards(u, v):
    a = (u - 0.5) * (3.891 - 0.287 * v)
    r = 0.216 + 0.277 * v + 0.016 * cos(24 * a + 5 * v) + 0.024 * cos(12 * a - 4 * v)
    return pt(
        (r + 0.228 * sin(3.09 * v)) * sin(a),
        -r * cos(a),
        2.957
        - v * (1.316 + 0.139 * cos(a) + 0.024 * sin(13 * a))
        - 0.112 * sin(a) ** 2,
    )


patch(
    "Back of cope", backwards, 93, 51, front, lambda u, v: (243 + 31 * u, 193 + 177 * v)
)
for k in (0.03, 0.083, 0.923, 0.963):
    tube(lambda t: backwards(k, t), 0.0054, brass, 42)


def shield(u, v):
    a = (u - 0.5) * 2.639 * (1 - 0.934 * v * v)
    r = 0.323 + 0.227 * v + 0.009 * cos(13 * a + v * 3)
    return pt(r * sin(a), -r * cos(a), 2.907 - 0.621 * v - 0.047 * sin(a) ** 2)


patch("Hood", shield, 51, 37, front, lambda u, v: (278 + 36 * u, 455 + 121 * v))
orphrey(shield, 3, True)
for i in range(23):
    p = shield(0.519, 0.974)
    tube(
        lambda t: p
        + pt(
            0.037 * sin(i) * t, 0.033 * cos(i) * t, -0.189 * t + 0.021 * t * cos(4 * i)
        ),
        0.0046,
        brass if i % 3 else red,
        11,
    )
# Six splits open over the bent knees. The long sections between
# them carry the velvet train, leaving each hoof free to plant.
brush.bone = "Root"
oval(hip, 0.493 * X, 0.493 * Y, 0.291 * Z, black, 27)
for j, (a, k, h, ray) in legs.items():
    brush.bone = f"Split.{j}"

    def cap(u, v):
        angle = (j + 0.5) * tau / 6 + (u - 0.5) * (1.329 - 0.481 * v)
        r = (
            0.333
            + (0.724 + 0.063 * sin(3 * (j + 0.5) * tau / 6)) * v
            + 0.018 * sin(21 * u + v * 4)
        )
        return pt(
            r * sin(angle),
            r * cos(angle),
            2.074
            - (0.664 + 0.137 * (1 - cos((j + 0.5) * tau / 6))) * v
            - 0.439 * (2 * u - 1) ** 2 * v
            + 0.027 * cos(15 * u + 5 * v)
            + 0.077 * sin(pi * v),
        )

    patch(
        "Vented skirt", cap, 41, 38, front, lambda u, v: (221 + 42 * u, 266 + 119 * v)
    )
    tube(lambda t: cap(t, 0.965), 0.0064, rim, 34)
    fray(lambda t: cap(t, 1), 32, 0.064)
    brush.bone = f"Train.{j}"
    for k in range(2):

        def panel(u, v):
            angle = j * tau / 6 + (u - 0.5) * (1.112 - 0.47 * v)
            r = (
                0.391
                + 0.404 * v
                + 0.046 * k
                + 0.023 * cos(18 * u - 3 * v)
                + 0.024 * sin(13 * u + 5 * v)
            )
            length = (
                1.546
                - 0.306 * k
                + 0.177 * cos(j * 2.4)
                + 0.067 * sin(14 * u + j)
                + 0.036 * sin(37 * u)
            )
            return pt(r * sin(angle), r * cos(angle), 2.014 - length * v)

        patch(
            "Pall",
            panel,
            34,
            33,
            front,
            lambda u, v: (
                (228 + 33 * u, 315 + 119 * v) if k else (366 + 23 * u, 384 + 77 * v)
            ),
        )
        tube(lambda t: panel(t, 0.962), 0.0051, red if k else black, 41)
        fray(lambda t: panel(t, 1), 31, 0.113)
# Accordion linen collar with a continuous rolled rim.
brush.bone = "Ruff"


def ruff(u, v):
    a = tau * u
    r = 0.189 + 0.153 * v + 0.01 * cos(28 * a)
    return pt(
        r * sin(a) - 0.024,
        r * cos(a) + 0.031,
        3.061 - 0.167 * v - 0.094 * cos(a) + 0.029 * cos(27 * a + 0.714 * v),
    )


patch(
    "Starched collar",
    ruff,
    281,
    21,
    front,
    lambda u, v: (317 + 7 * sin(tau * u * 2), 134 + 21 * v),
)
tube(lambda t: ruff(t, 0.983), 0.0065, cream, 311)
for j in range(27):
    tube(lambda t: ruff(j / 27, t), 0.0031, cream, 16)
    p = ruff((j + 0.5) / 27, 1)
    a = (j + 0.5) * tau / 27
    ring(p, pt(0.026 * cos(a), -0.026 * sin(a), 0), 0.012 * Z, 0.0051, cream, 15)
for s, (a, e, w, h) in arms.items():
    sign = int(s)
    brush.bone = "Arm." + s

    def sleeve(u, v):
        return arc(
            a,
            e,
            lambda t, b: 0.151
            + 0.024 * cos(12 * t + 19 * b)
            + 0.027 * sin(34 * b - 5 * t),
            Y,
        )(v, u)

    patch(
        "Brocade",
        sleeve,
        44,
        27,
        front,
        lambda u, v: (223 + 15 * cos(tau * u), 201 + 101 * v),
    )
    oval(a, 0.156 * X, 0.149 * Y, 0.131 * Z, red, 21)
    brush.bone = "Sleeve." + s

    def fall(u, v):
        b = tau * u
        r = 0.167 + 0.072 * v + 0.014 * cos(14 * b + v)
        return e + pt(
            sign * (r * sin(b) + 0.049 * v),
            0.743 * r * cos(b) - 0.034 * v,
            0.139 - v * (0.821 + 0.116 * cos(3 * b) + 0.029 * sin(17 * b)),
        )

    patch(
        "Hanging sleeve",
        fall,
        63,
        39,
        front,
        lambda u, v: (157 + 26 * sin(tau * u), 198 + 151 * v),
    )
    tube(lambda t: fall(t, 0.957), 0.0084, brass, 51)
    fray(lambda t: fall(t, 1), 61, 0.096)

    def braid(u, v):
        return fall(0.028 + 0.217 * u, 0.069 + 0.831 * v) + toward * 0.007

    patch("Cuff braid", braid, 16, 29, front, lambda u, v: (145 + 39 * u, 207 + 96 * v))
    orphrey(braid, 3)
    brush.bone = "Forearm." + s
    arm = arc(
        e,
        w,
        lambda t, b: 0.084
        - 0.039 * t
        + 0.014 * sin(pi * t)
        + 0.003 * cos(7 * t + 38 * b),
        X,
    )
    patch(
        "Tendon",
        arm,
        41,
        38,
        front,
        lambda u, v: (236 + 14 * u + 2 * cos(tau * v), 143 - 26 * u),
    )
    cuff = arc(
        e,
        w,
        lambda t, b: 0.139
        - 0.046 * t
        + 0.019 * cos(14 * t + 57 * b)
        + 0.011 * sin(71 * b - 6 * t),
        X,
    )
    end = 0.523 if sign < 0 else 0.821
    patch(
        "Turned sleeve",
        lambda u, v: cuff(u * end, v),
        26,
        71,
        front,
        lambda u, v: (197 + 17 * cos(tau * v), 286 - 71 * u),
    )
    for i in range(3):
        tube(lambda t: cuff(end + 0.037 * i, t), 0.0081, cream if i else brass, 71)
    for j in range(6):
        tube(
            lambda t: arm(
                0.521 + 0.464 * t, 0.128 + 0.051 * j + 0.009 * sin(9 * t + j)
            ),
            lambda t: 0.002 + 0.0016 * sin(pi * t),
            pallor,
            17,
        )
    for j in range(6):
        tube(
            lambda t: arm(0.891 + 0.019 * j, t),
            0.0042,
            brass if j in (0, 2, 5) else leather,
            33,
        )
    for j in range(9):
        bead(arm(0.941, j / 9), 0.0063, gold)
    brush.bone = "Hand." + s
    tube(lambda t: w.lerp(h, t), lambda t: 0.042 + 0.009 * sin(pi * t), pallor, 19)
    oval(w, 0.046 * X, 0.047 * Y, 0.047 * Z, pallor, 18)
    if sign < 0:
        oval(h, 0.074 * X, 0.038 * Y, 0.091 * Z, pallor, 21)
        for j in range(4):

            def crease(t):
                return h + pt(
                    -0.049 + 0.103 * t,
                    0.031 + 0.009 * sin(pi * t),
                    -0.027 + 0.019 * j + 0.007 * sin(4 * t + j),
                )

            tube(crease, 0.00096, mottle, 14)
    else:
        oval(h, 0.082 * X, 0.033 * Y, 0.061 * Z, pallor, 21)
        oval(h + pt(0.019, 0.014, 0.026), 0.046 * X, 0.017 * Y, 0.034 * Z, pallor, 19)
        for j in range(4):
            tube(
                lambda t: h
                + pt(
                    -0.051 + 0.112 * t,
                    0.028 + 0.006 * sin(4 * t),
                    (0.046 - 0.03 * j) * (1 - 0.651 * t),
                ),
                lambda t: 0.0023 + 0.0025 * sin(pi * t),
                pallor,
                17,
            )
    for j, d in enumerate(digits):
        brush.bone = d + "." + s
        if sign < 0:
            path = [
                pt(-0.051 + 0.032 * j, 0, 0.039),
                pt(-0.068 + 0.037 * j, 0.021, 0.092),
                pt(-0.079 + 0.042 * j, 0.041, 0.146 - 0.009 * j),
                pt(-0.073 + 0.047 * j, 0.063, 0.192 - 0.012 * j),
                pt(-0.063 + 0.047 * j, 0.092, 0.223 - 0.013 * j),
            ]
        else:
            path = [
                pt(-0.019, 0.007, 0.046 - 0.028 * j),
                pt(-0.067, 0.017, 0.054 - 0.031 * j),
                pt(-0.113, 0.019, 0.056 - 0.031 * j),
                pt(-0.139, 0.007, 0.054 - 0.031 * j),
                pt(-0.149, -0.009, 0.052 - 0.031 * j),
            ]

        def finger(t):
            return h + wave(path, t)

        tube(
            finger, lambda t: 0.0168 - 0.0078 * t + 0.0017 * cos(8 * pi * t), pallor, 24
        )
        for jnt in (0.236, 0.508, 0.742):
            p = finger(jnt)
            bead(p, 0.018 - 0.007 * jnt, pallor)
            axis = (finger(jnt + 0.018) - finger(jnt - 0.018)).normalized()
            x = axis.cross(Y).normalized() * (0.018 - 0.007 * jnt)
            ring(p, x, axis.cross(x), 0.0011, mottle, 13)
        p = finger(1)
        tube(
            lambda t: p
            + (pt(0.007, 0.026, 0.034) if sign < 0 else pt(-0.017, -0.026, 0)) * t
            - Z * 0.009 * t * t,
            lambda t: 0.0103 - 0.0099 * t,
            cream,
            11,
        )
        if j in ([0, 1, 2] if sign < 0 else [2]):
            t = 0.341
            axis = (finger(t + 0.023) - finger(t - 0.023)).normalized()
            x = axis.cross(Y).normalized() * 0.017
            for f in (-1, 0, 1):
                ring(
                    finger(t) + axis * 0.006 * f,
                    x,
                    axis.cross(x),
                    0.0048,
                    brass if f else gold,
                    16,
                )
            bead(finger(t) + toward * 0.02, 0.0082, rim)
    brush.bone = "Thumb." + s
    path = (
        [
            pt(0.032, 0, -0.041),
            pt(0.069, 0.017, -0.023),
            pt(0.091, 0.023, 0.009),
            pt(0.106, 0.038, 0.043),
            pt(0.107, 0.061, 0.086),
        ]
        if sign < 0
        else [
            pt(0.019, 0.009, 0.017),
            pt(-0.013, 0.016, 0.047),
            pt(-0.057, 0.017, 0.063),
            pt(-0.081, 0.011, 0.093),
        ]
    )
    tube(lambda t: h + wave(path, t), lambda t: 0.031 - 0.019 * t, pallor, 23)
    bead(h + path[-1], 0.013, pallor)
    oval(h + path[-1] + toward * 0.011, 0.008 * X, 0.002 * Y, 0.012 * Z, enamel)
brush.bone = "Register"


def page(x, y, z):
    return book + Q(Y, -0.241) @ pt(x, y, z)


for i in range(17):
    y = -0.061 + i * 0.0079
    patch(
        "Paper",
        lambda u, v: page(0.251 * (u - 0.5), y, 0.329 * (v - 0.5)),
        5,
        5,
        front,
        lambda u, v: (405 + 12 * u, 224 - 11 * v),
    )
    for side in (-1, 1):
        tube(
            lambda t: page(side * 0.126, y, 0.333 * (t - 0.5)),
            0.0043,
            cream if i % 2 else vellum,
            8,
        )
    tube(lambda t: page(0.251 * (t - 0.5), y, 0.166), 0.0044, cream, 8)
for sign in (-1, 1):

    def board(u, v):
        return page(0.291 * (u - 0.5), sign * 0.074, 0.367 * (v - 0.5))

    patch(
        "Discharge book",
        board,
        13,
        17,
        front,
        lambda u, v: (412 + 26 * u, 239 + 12 * v),
    )
    for k in (0, 1):
        tube(lambda t: board(k, t), 0.0091, leather, 16)
        tube(lambda t: board(t, k), 0.0091, leather, 16)
        tube(lambda t: board(0.033 + 0.934 * k, t), 0.0026, gold, 14)
        tube(lambda t: board(t, 0.027 + 0.946 * k), 0.0026, gold, 14)
    for x in (0.067, 0.933):
        for z in (0.064, 0.936):
            bead(board(x, z), 0.0078, brass)
tube(lambda t: page(-0.124, 0, 0.342 * (t - 0.5)), 0.072, leather, 23)
for i in range(5):
    ring(page(-0.124, 0, -0.149 + 0.074 * i), 0.071 * X, 0.073 * Y, 0.0071, brass)
brush.bone = "Leaves"
for j in range(3):

    def slip(u, v):
        return page(
            -0.103 + 0.049 * j + 0.061 * u,
            -0.047 + 0.027 * j + 0.021 * sin(4 * v + j),
            0.147 + (0.047 + 0.031 * j + 0.007 * sin(11 * u)) * v,
        )

    patch("Names", slip, 13, 14, front, lambda u, v: (402 + 11 * u, 224 - 12 * v))
    for k in range(6):
        tube(
            lambda t: slip(
                0.117 + 0.716 * t, 0.241 + k * 0.119 + 0.021 * sin(38 * t + j)
            ),
            0.00096,
            ink,
            17,
        )
# Nine answering strokes. Each jot is a broken fragment of a name,
# moving from the belt seal through the open hand in a closing ring.
for j in range(9):
    brush.bone = f"Toll.{j}"

    def glyph(t):
        return seal + pt(
            0.041 * sin(8 * t + j), 0, 0.047 * cos(7 * t + j) + 0.033 * (t - 0.5)
        )

    tube(glyph, 0.0049, glow, 26)
    tube(
        lambda t: seal + pt(0.062 * t - 0.031, 0.002, 0.024 * sin(pi * t) - 0.011),
        0.0039,
        gold,
        12,
    )
    bead(seal, 0.0081, glow)
finish(body, rig, None)

# Sweep the old skull up and back from the patient's forehead.
# Preserve the base of the masseters where they enter the ruff.
head_group = body.vertex_groups["Head"].index
for v in body.data.vertices:
    if not v.groups or v.groups[0].group != head_group:
        continue
    x, y, z = v.co
    amount = smooth((z - 3.147) / 0.449)
    v.co.x -= 0.047 * amount
    v.co.y += 0.132 * amount
    v.co.z += 0.164 * amount * (-y - 0.026)
hem = {f"Train.{j}": [] for j in range(6)}
hem.update({f"Stole.{j}.end": [] for j in range(2)})
for v in body.data.vertices:
    if v.co.z > 1.619 or not v.groups:
        continue
    n = body.vertex_groups[v.groups[0].group].name
    if n in hem and (n.startswith("Stole") or v.co.z < 0.871):
        hem[n].append(v.co.copy() - rig.data.bones[n].head_local)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    breath = float(name == "Idle") * sin(3 * p)
    # One face listens through the skull while the other whispers
    # the answer back. Catch an involuntary shiver in the fingertips.
    listen = beat("Idle", 0.031, 0.157, 0.294, 0.439)
    turn = beat("Idle", 0.213, 0.396, 0.528, 0.667)
    whisper = beat("Idle", 0.482, 0.639, 0.776, 0.914)
    tremor = whisper * sin(18 * p)
    look = beat("Idle", 0.698, 0.814, 0.857, 0.99)
    # Index the ledger. Listen for the floorboard. The little jaw
    # opens before the call, and the ninth stroke rings last.
    read = beat("Attack", 0.013, 0.124, 0.167, 0.273)
    hear = beat("Attack", 0.117, 0.259, 0.309, 0.443)
    kneel = beat("Attack", 0.187, 0.354, 0.392, 0.504)
    toll = beat("Attack", 0.319, 0.446, 0.491, 0.671)
    drive = beat("Attack", 0.381, 46 / 88, 0.551, 0.729)
    echo = beat("Attack", 0.517, 0.631, 0.69, 0.803)
    drag = beat("Attack", 0.673, 0.799, 0.857, 0.983)
    jolt = beat("Hit", 0, 0.148, 0.21, 0.431)
    protect = beat("Hit", 0.079, 0.347, 0.471, 0.717)
    hiss = beat("Hit", 0.366, 0.624, 0.719, 0.984)
    # Raise the register and conduct two answering verses.
    offer = beat("Victory", 0.023, 0.321)
    conduct = beat("Victory", 0.223, 0.446, 0.517, 0.64) + beat(
        "Victory", 0.512, 0.719, 0.799, 0.918
    )
    counter = beat("Victory", 0.359, 0.537, 0.599, 0.781)
    sing = beat("Victory", 0.412, 0.786)
    final = beat("Victory", 0.715, 0.948)
    # Fold the legs outwards in opposing pairs, shield the smaller
    # face and surrender the ledger to the ground.
    sway = beat("Yield", 0.017, 0.234, 0.324, 0.516)
    fall = beat("Yield", 0.196, 0.692)
    bow = beat("Yield", 0.438, 0.934)
    shudder = beat("Yield", 0.619, 0.737, 0.829, 0.976) * sin(8 * p)
    shift = pt(
        0.057 * stride
        - 0.071 * listen
        + 0.079 * turn
        - 0.084 * whisper
        + 0.006 * tremor
        + 0.097 * look
        + 0.068 * read
        - 0.114 * hear
        + 0.137 * kneel
        - 0.14 * toll
        + 0.09 * drive
        + 0.14 * echo
        - 0.113 * drag
        + 0.121 * jolt
        - 0.147 * protect
        + 0.091 * hiss
        + 0.084 * offer
        - 0.179 * conduct
        + 0.094 * counter
        - 0.069 * sing
        + 0.129 * final
        - 0.149 * sway
        + 0.137 * fall
        - 0.143 * bow
        + 0.016 * shudder,
        0.027 * stride**2
        + 0.043 * listen
        - 0.073 * turn
        + 0.079 * whisper
        + 0.037 * look
        + 0.063 * read
        - 0.127 * hear
        - 0.109 * kneel
        + 0.134 * toll
        + 0.187 * drive
        + 0.073 * echo
        - 0.137 * drag
        - 0.143 * jolt
        + 0.097 * protect
        + 0.139 * hiss
        - 0.109 * offer
        + 0.103 * conduct
        - 0.078 * counter
        + 0.037 * sing
        + 0.131 * final
        + 0.086 * sway
        - 0.113 * fall
        + 0.194 * bow,
        -0.114 * walk
        + 0.041 * stride**2
        + 0.014 * breath
        - 0.054 * listen
        - 0.037 * turn
        - 0.048 * whisper
        - 0.041 * look
        - 0.061 * read
        - 0.066 * hear
        - 0.267 * kneel
        - 0.017 * toll
        - 0.223 * drive
        - 0.077 * echo
        - 0.093 * drag
        - 0.081 * jolt
        - 0.143 * protect
        - 0.084 * hiss
        - 0.078 * offer
        - 0.077 * conduct
        - 0.031 * counter
        + 0.034 * sing
        - 0.061 * final
        - 0.147 * sway
        - 0.513 * fall
        - 0.153 * bow
        - 0.031 * shudder,
    )
    # Take up excess reach in the hips rather than stretching a
    # planted joint. Smooth the limit over the last 4 cm of travel.
    contacts = []
    for j, (a, k, h, ray) in legs.items():
        # Alternating tripods sustain three points of contact. Solve
        # the knee in its radial plane and let the hoof flatten again
        # while the opposite tripod remains planted.
        phase = p + (j % 2) * pi
        step = walk * max(0, sin(phase)) ** 2
        enter = beat("Attack", 0.165, 0.282, 0.664, 0.817) if j in (0, 5) else 0
        lift = (
            (
                beat("Attack", 0.165, 0.201, 0.243, 0.282)
                + beat("Attack", 0.664, 0.711, 0.759, 0.817)
            )
            if j in (0, 5)
            else 0
        )
        yieldstep = beat("Yield", 0.082 + 0.057 * j, 0.273 + 0.057 * j)
        end = (
            h
            + toward * (-0.226 * walk * cos(phase) + 0.291 * enter)
            + ray * (0.047 * step + 0.167 * yieldstep)
            + Z * (0.157 * step + 0.111 * lift)
        )
        contacts.append(end)
        horizontal = (end - shift - a).xy.length
        reach = (k - a).length + (h - k).length - 0.002
        limit = end.z - a.z + sqrt(max(0.0001, reach**2 - horizontal**2))
        difference = shift.z - limit
        if difference >= 0.04:
            shift.z = limit
        elif difference > -0.04:
            shift.z -= (difference + 0.04) ** 2 / 0.16
    key("Root", Q(), shift)
    yaw = (
        0.094 * stride
        - 0.236 * listen
        + 0.371 * turn
        - 0.146 * whisper
        + 0.281 * look
        + 0.216 * read
        - 0.412 * hear
        + 0.121 * kneel
        - 0.526 * toll
        - 0.267 * drive
        + 0.677 * echo
        - 0.164 * drag
        + 0.43 * jolt
        - 0.363 * protect
        + 0.317 * hiss
        + 0.261 * offer
        - 0.341 * conduct
        + 0.294 * counter
        - 0.146 * sing
        + 0.331 * final
        - 0.44 * sway
        + 0.273 * fall
        - 0.119 * bow
    )
    pitch = (
        0.041 * breath
        + 0.086 * walk
        + 0.179 * listen
        - 0.083 * turn
        + 0.176 * whisper
        - 0.121 * look
        + 0.243 * read
        + 0.143 * hear
        - 0.279 * kneel
        + 0.151 * toll
        + 0.264 * drive
        + 0.167 * echo
        - 0.194 * drag
        - 0.313 * jolt
        + 0.266 * protect
        + 0.183 * hiss
        - 0.21 * offer
        + 0.183 * conduct
        - 0.119 * counter
        - 0.177 * sing
        + 0.27 * final
        + 0.19 * sway
        + 0.283 * fall
        + 0.281 * bow
        + 0.031 * shudder
    )
    lean = (
        0.043 * stride
        - 0.166 * listen
        + 0.137 * turn
        - 0.143 * whisper
        + 0.146 * look
        + 0.131 * read
        - 0.197 * hear
        + 0.184 * kneel
        - 0.164 * toll
        + 0.114 * drive
        + 0.19 * echo
        - 0.163 * drag
        + 0.263 * jolt
        - 0.216 * protect
        + 0.106 * hiss
        + 0.124 * offer
        - 0.181 * conduct
        + 0.141 * counter
        - 0.147 * sing
        + 0.169 * final
        - 0.241 * sway
        + 0.211 * fall
        - 0.133 * bow
        + 0.046 * shudder
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Spine", spine)
    head = (
        Q(
            Z,
            -0.43 * yaw
            - 0.146 * stride
            - 0.473 * listen
            + 0.361 * turn
            + 0.267 * whisper
            + 0.314 * look
            + 0.374 * read
            - 0.464 * hear
            + 0.291 * kneel
            + 0.246 * toll
            + 0.393 * drive
            - 0.361 * echo
            - 0.279 * drag
            + 0.216 * jolt
            - 0.27 * protect
            + 0.376 * hiss
            + 0.261 * offer
            - 0.311 * conduct
            + 0.296 * counter
            - 0.186 * sing
            + 0.281 * final
            - 0.346 * sway
            + 0.347 * fall
            - 0.231 * bow,
        )
        @ Q(
            X,
            -0.21 * pitch
            + 0.137 * walk
            + 0.229 * listen
            - 0.174 * turn
            + 0.236 * whisper
            + 0.136 * look
            + 0.417 * read
            + 0.139 * hear
            - 0.326 * kneel
            + 0.296 * toll
            + 0.147 * drive
            + 0.217 * echo
            - 0.191 * drag
            - 0.274 * jolt
            + 0.35 * protect
            - 0.171 * hiss
            + 0.259 * offer
            - 0.237 * conduct
            + 0.139 * counter
            - 0.183 * sing
            + 0.14 * final
            + 0.233 * sway
            + 0.176 * fall
            + 0.364 * bow
            + 0.067 * shudder,
        )
        @ Q(
            Y,
            -0.36 * lean
            - 0.184 * listen
            + 0.173 * turn
            - 0.093 * read
            - 0.217 * hear
            + 0.176 * drive
            - 0.214 * jolt
            + 0.116 * sing
            - 0.133 * bow,
        )
    )
    key("Head", head)
    drift = (
        0.137 * stride
        + 0.061 * breath
        - 0.214 * listen
        + 0.241 * turn
        - 0.121 * whisper
        + 0.219 * look
        + 0.173 * read
        - 0.297 * hear
        + 0.21 * kneel
        - 0.31 * toll
        + 0.219 * drive
        + 0.331 * echo
        - 0.207 * drag
        + 0.314 * jolt
        - 0.263 * protect
        + 0.179 * hiss
        + 0.147 * offer
        - 0.193 * conduct
        + 0.157 * counter
        - 0.193 * sing
        + 0.241 * final
        - 0.317 * sway
        + 0.19 * fall
        - 0.159 * bow
        + 0.143 * shudder
    )
    key(
        "Patient",
        Q(
            Z,
            -0.244 * drift
            - 0.174 * turn
            + 0.191 * whisper
            - 0.17 * read
            + 0.243 * hear
            - 0.171 * drive
            + 0.163 * hiss
            - 0.111 * offer
            + 0.213 * sing
            - 0.183 * bow,
        )
        @ Q(
            X,
            0.041 * breath
            + 0.191 * listen
            - 0.136 * whisper
            - 0.121 * toll
            + 0.144 * echo
            + 0.157 * jolt
            - 0.181 * hiss
            - 0.174 * sing
            + 0.161 * fall
            - 0.134 * bow,
        ),
    )
    voice = (
        0.047 * breath
        + 0.117 * whisper
        + 0.074 * tremor
        + 0.117 * hear
        + 0.39 * toll
        + 0.173 * drive
        + 0.343 * hiss
        + 0.219 * sing
        + 0.171 * conduct
        + 0.227 * bow
        + 0.119 * shudder
    )
    key("Chin", Q(X, voice), Z * (-0.009 * voice))
    key(
        "Halo",
        Q(
            X,
            -0.097
            - 0.363 * drift
            - 0.194 * toll
            - 0.17 * hiss
            + 0.116 * offer
            - 0.169 * bow,
        )
        @ Q(Y, 0.491 * drift),
    )
    key("Ruff", Q(Z, -0.391 * yaw) @ Q(Y, -0.194 * lean))
    for j in range(2):
        side = 2 * j - 1
        q = Q(
            X,
            -0.011
            + 0.149 * drift
            - 0.127 * walk
            - 0.214 * drive
            - 0.151 * protect
            - 0.293 * fall,
        ) @ Q(
            Y,
            -side
            * (0.124 + 0.127 * walk + 0.104 * kneel + 0.137 * drive + 0.241 * fall),
        )
        n = f"Stole.{j}"
        key(n, q)
        # Lift any tassels that gather at the floor on the final bow.
        lower = Q(X, 0.084 + 0.318 * drift - 0.134 * drive - 0.361 * bow) @ Q(
            Y, 0.197 * yaw
        )
        base = rig.data.bones[n].head_local
        end = rig.data.bones[n + ".end"].head_local
        frame = spine @ q
        pivot = hip + shift + spine @ (base - hip) + frame @ (end - base)
        vertical = (frame @ lower).inverted() @ Z
        height = pivot.z + min(vertical.dot(v) for v in hem[n + ".end"])
        key(n + ".end", lower, frame.inverted() @ Z * max(0, 0.021 - height))
    for j, (a, k, h, ray) in legs.items():
        end = contacts[j]
        dest = end - shift
        axis = (dest - a).normalized()
        pole = ray + 0.164 * Z
        perpendicular = (pole - axis * pole.dot(axis)).normalized()
        reach = (dest - a).length
        proj = ((k - a).length_squared - (h - k).length_squared + reach**2) / (
            2 * reach
        )
        knee = (
            a
            + axis * proj
            + perpendicular * sqrt(max(0.0001, (k - a).length_squared - proj**2))
        )
        up = (k - a).rotation_difference(knee - a)
        low = (h - k).rotation_difference(dest - knee)
        key(f"Thigh.{j}", up)
        key(f"Shin.{j}", up.inverted() @ low, up.inverted() @ (knee - a) - (k - a))
        key(f"Foot.{j}", low.inverted(), low.inverted() @ (dest - knee) - (h - k))
        key(f"Split.{j}", Q().slerp(up, 0.86), 0.161 * (knee - k))
        panel = f"Train.{j}"
        angle = tau * j / 6
        wave_angle = (
            0.074
            + 0.173 * walk
            + 0.146 * kneel
            + 0.21 * drive
            + 0.157 * protect
            + 0.317 * fall
            + 0.116 * bow
        )
        q = Q(
            X, -wave_angle * cos(angle) + 0.249 * drift + 0.119 * stride * sin(angle)
        ) @ Q(Y, -wave_angle * sin(angle) - 0.081 * stride)
        height = (
            rig.data.bones[panel].head_local.z
            + shift.z
            + min((q @ v).z for v in hem[panel])
        )
        key(panel, q, Z * max(0, 0.019 - height))
    for s, (a, e, w, h) in arms.items():
        side = int(s)
        if side < 0:
            goal = h + pt(
                -0.137 * walk
                + 0.067 * stride
                + 0.226 * listen
                - 0.177 * turn
                + 0.113 * whisper
                + 0.031 * tremor
                - 0.067 * look
                + 0.257 * read
                + 0.219 * hear
                - 0.24 * kneel
                - 0.21 * toll
                + 0.374 * drive
                + 0.53 * echo
                - 0.191 * drag
                - 0.281 * jolt
                + 0.207 * protect
                - 0.117 * hiss
                - 0.239 * offer
                - 0.191 * conduct
                + 0.344 * counter
                + 0.269 * sing
                - 0.24 * final
                + 0.214 * sway
                - 0.074 * fall
                + 0.296 * bow,
                0.127 * stride
                + 0.086 * walk
                - 0.171 * listen
                + 0.147 * turn
                + 0.136 * whisper
                + 0.077 * look
                + 0.151 * read
                - 0.271 * hear
                + 0.127 * kneel
                + 0.37 * toll
                + 0.434 * drive
                + 0.339 * echo
                + 0.247 * drag
                + 0.221 * jolt
                + 0.241 * protect
                + 0.262 * hiss
                + 0.153 * offer
                + 0.267 * conduct
                + 0.164 * counter
                + 0.214 * sing
                + 0.097 * final
                + 0.119 * sway
                + 0.231 * fall
                + 0.136 * bow,
                0.023 * breath
                - 0.181 * walk
                + 0.081 * stride
                - 0.074 * listen
                + 0.059 * turn
                - 0.167 * whisper
                + 0.014 * tremor
                + 0.119 * look
                - 0.416 * read
                - 0.033 * hear
                + 0.163 * kneel
                - 0.127 * toll
                - 0.283 * drive
                - 0.431 * echo
                - 0.186 * drag
                + 0.114 * jolt
                - 0.24 * protect
                - 0.149 * hiss
                - 0.213 * offer
                + 0.364 * conduct
                - 0.331 * counter
                + 0.174 * sing
                - 0.343 * final
                - 0.291 * sway
                - 0.311 * fall
                + 0.241 * bow,
            )
            wrist = (
                Q(
                    Z,
                    0.161 * stride
                    + 0.867 * listen
                    - 0.44 * turn
                    + 0.371 * whisper
                    + 0.394 * read
                    + 0.956 * hear
                    - 0.679 * kneel
                    + 0.311 * toll
                    + 0.144 * drive
                    + 0.681 * echo
                    - 0.311 * drag
                    - 0.547 * jolt
                    + 0.686 * protect
                    - 0.314 * hiss
                    - 0.427 * offer
                    + 0.834 * conduct
                    - 0.373 * counter
                    + 0.714 * sing
                    - 0.491 * final
                    + 0.379 * sway
                    - 0.378 * fall
                    + 0.691 * bow,
                )
                @ Q(
                    X,
                    0.146 * walk
                    + 0.227 * listen
                    + 0.321 * turn
                    + 0.317 * whisper
                    + 0.156 * look
                    + 0.974 * read
                    + 0.124 * hear
                    - 0.291 * kneel
                    + 0.587 * toll
                    + 0.216 * drive
                    + 0.968 * echo
                    + 0.747 * drag
                    - 0.473 * jolt
                    + 0.613 * protect
                    + 0.49 * hiss
                    + 0.246 * offer
                    - 0.381 * conduct
                    + 0.59 * counter
                    + 0.074 * sing
                    + 0.114 * final
                    + 0.6 * sway
                    + 0.649 * fall
                    - 0.317 * bow,
                )
                @ Q(
                    Y,
                    0.211 * stride
                    + 0.391 * listen
                    - 0.367 * turn
                    + 0.281 * whisper
                    + 0.596 * read
                    + 0.287 * hear
                    - 0.311 * kneel
                    - 0.417 * toll
                    + 0.221 * drive
                    + 0.711 * echo
                    - 0.714 * drag
                    - 0.517 * jolt
                    + 0.671 * protect
                    - 0.193 * hiss
                    - 0.581 * offer
                    + 0.611 * conduct
                    + 0.673 * counter
                    + 0.174 * sing
                    - 0.311 * final
                    + 0.673 * sway
                    - 0.419 * fall
                    + 0.671 * bow,
                )
            )
        else:
            goal = h + pt(
                0.068 * stride
                - 0.073 * listen
                + 0.084 * turn
                - 0.117 * whisper
                + 0.137 * look
                - 0.189 * read
                + 0.093 * hear
                - 0.091 * kneel
                + 0.173 * toll
                + 0.283 * drive
                - 0.063 * echo
                + 0.227 * drag
                + 0.243 * jolt
                - 0.217 * protect
                + 0.131 * hiss
                - 0.091 * offer
                + 0.147 * conduct
                - 0.043 * counter
                + 0.113 * sing
                - 0.14 * final
                - 0.143 * sway
                + 0.241 * fall
                + 0.146 * bow,
                0.023 * walk
                - 0.081 * stride
                + 0.059 * listen
                + 0.091 * turn
                + 0.119 * whisper
                + 0.036 * look
                + 0.167 * read
                - 0.036 * hear
                + 0.143 * kneel
                + 0.064 * toll
                + 0.03 * drive
                + 0.107 * echo
                + 0.191 * drag
                + 0.171 * jolt
                - 0.039 * protect
                + 0.031 * hiss
                + 0.167 * offer
                + 0.141 * conduct
                + 0.134 * counter
                + 0.091 * sing
                + 0.149 * final
                + 0.139 * sway
                + 0.141 * fall
                + 0.118 * bow,
                0.014 * breath
                + 0.063 * stride
                + 0.087 * listen
                + 0.03 * turn
                + 0.139 * whisper
                - 0.033 * look
                + 0.267 * read
                + 0.167 * hear
                - 0.077 * kneel
                - 0.11 * toll
                - 0.091 * drive
                + 0.183 * echo
                + 0.141 * drag
                + 0.167 * jolt
                + 0.146 * protect
                - 0.134 * hiss
                + 0.617 * offer
                + 0.129 * conduct
                + 0.121 * counter
                + 0.316 * sing
                - 0.451 * final
                + 0.169 * sway
                - 0.168 * fall
                - 0.319 * bow,
            )
            wrist = (
                Q(
                    Z,
                    -0.071 * stride
                    + 0.194 * listen
                    - 0.179 * turn
                    - 0.213 * whisper
                    + 0.361 * read
                    - 0.219 * hear
                    + 0.253 * kneel
                    - 0.316 * drive
                    + 0.264 * echo
                    - 0.314 * jolt
                    + 0.291 * protect
                    - 0.391 * offer
                    + 0.193 * conduct
                    + 0.347 * sing
                    + 0.416 * bow,
                )
                @ Q(
                    X,
                    0.167 * drift
                    - 0.433 * read
                    - 0.114 * hear
                    + 0.261 * toll
                    + 0.261 * echo
                    - 0.341 * offer
                    + 0.219 * sing
                    - 0.413 * bow,
                )
                @ Q(
                    Y,
                    0.183 * stride
                    + 0.16 * listen
                    - 0.131 * turn
                    + 0.226 * whisper
                    + 0.247 * read
                    + 0.117 * hear
                    - 0.34 * kneel
                    - 0.273 * drive
                    + 0.141 * echo
                    - 0.367 * drag
                    + 0.37 * jolt
                    + 0.217 * protect
                    + 0.371 * offer
                    - 0.147 * conduct
                    + 0.296 * sing
                    + 0.113 * final
                    + 0.237 * sway
                    - 0.417 * fall
                    - 0.314 * bow,
                )
            )
        target = goal - wrist @ (h - w)
        guide = e - a + pt(0.081 * side, -0.114, -0.073)
        axis = (target - a).normalized()
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.0005)
        target = a + distance * axis
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        pole_axis = (guide - axis * axis.dot(guide)).normalized()
        joint = (
            a
            + length * axis
            + pole_axis * sqrt(max(0.00009, (e - a).length_squared - length**2))
        )
        upper = (e - a).rotation_difference(joint - a)
        lower = (w - e).rotation_difference(target - joint)
        key("Arm." + s, upper)
        key(
            "Forearm." + s,
            upper.inverted() @ lower,
            upper.inverted() @ (joint - a) - (e - a),
        )
        key(
            "Hand." + s,
            lower.inverted() @ wrist,
            lower.inverted() @ (target - joint) - (w - e),
        )
        # Counter-rotate the hanging copes against the arm raise so
        # gravity still pulls the torn sleeve edges towards the floor.
        key(
            "Sleeve." + s,
            (spine @ upper).inverted()
            @ Q(X, 0.437 * drift + 0.134 * walk - 0.219 * drive)
            @ Q(Y, -side * (0.137 + 0.219 * walk + 0.271 * kneel + 0.264 * fall)),
        )
        for j, d in enumerate(digits):
            curl = (
                0.171 * drift
                + 0.216 * listen
                + 0.274 * whisper
                + 0.147 * tremor
                + 0.267 * hear
                + 0.446 * kneel
                - 0.251 * drive
                + 0.641 * echo
                + 0.479 * protect
                - 0.217 * hiss
                + 0.613 * counter
                + 0.716 * fall
                + 0.067 * shudder
            )
            key(
                d + "." + s,
                (
                    Q(X, curl * (0.614 + 0.161 * j))
                    @ Q(Y, (j - 1.5) * (0.071 * drive + 0.107 * offer + 0.127 * hiss))
                    if side < 0
                    else Q(Z, 0.117 * drift + 0.076 * offer)
                ),
            )
        key(
            "Thumb." + s,
            Q(
                Y,
                (
                    -0.417 * drift + 0.311 * listen + 0.413 * echo + 0.397 * fall
                    if side < 0
                    else 0.143 * drift
                ),
            ),
        )
    key("Register")
    key(
        "Leaves",
        Q(
            X,
            0.351 * drift
            - 0.191 * read
            - 0.163 * drive
            + 0.313 * conduct
            - 0.14 * fall,
        ),
    )
    origin = hip + shift + spine @ (seal - hip)
    # The nine fragments rise through the halo then rush out in
    # staggered arcs. The leading stroke reaches the centre on f46.
    for j in range(9):
        angle = j * tau / 9
        gather = beat(
            "Attack",
            0.124 + 0.009 * j,
            0.293 + 0.004 * j,
            0.59 + 0.007 * j,
            0.856 + 0.006 * j,
        )
        release = beat(
            "Attack",
            0.334 + 0.006 * j,
            46 / 88 + 0.003 * j,
            0.529 + 0.006 * j,
            0.749 + 0.004 * j,
        )
        mass = beat(
            "Victory",
            0.24 + 0.027 * j,
            0.486 + 0.029 * j,
            0.71 + 0.021 * j,
            0.899 + 0.012 * j,
        )
        r = 0 if j == 0 else 0.29 + 0.09 * cos(3 * angle)
        end = pt(r * cos(angle), 3.023 - 0.041 * j, 1.277 + r * sin(angle))
        chant = neck + head @ (
            child - neck + pt(0.213 * cos(angle), 0.163, -0.057 + 0.176 * sin(angle))
        )
        target = pt(0, -0.086, 0).lerp(chant - seal, gather)
        target = target.lerp(
            spine.inverted() @ (end - origin), release
        ) + Z * 0.176 * sin(pi * release)
        target += mass * pt(0.714 * cos(angle), 0.167, 0.627 + 0.741 * sin(angle))
        key(f"Toll.{j}", Q(Y, angle + tau * (release + mass)), target)


bake(rig, (128, 48, 88, 21, 104, 84), pose)
