"""Sella Fen • Tender of the Returning Cradle. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    path,
    profile,
    ease,
    joint,
    solve,
    material,
    bead,
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Sella Fen", bpy.data.armatures.new("Reed Sisters")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(53301)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.911))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.191, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.234, 0, 1.656))
    elbow = V((s * 0.323, -0.041, 1.285))
    wrist = V((s * 0.285, -0.391, 1.229))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
basket = V((0, -0.453, 1.257))
joint("Cradle", basket, basket + 0.116 * Z, "Root")
knot = basket + V((0, -0.163, 0.079))
joint("Knot", knot, knot - 0.139 * Z, "Cradle")
for s in sides:
    a = basket + V((s * 0.253, 0, 0.034))
    joint(f"Rush.{s}", a, a + 0.221 * Z, "Cradle")
    a = V((s * 0.144, 0.173, 1.661))
    joint(f"Cowl.{s}", a, a - 0.205 * Z, "Chest")

mesh.sculpt()
panel = mesh.front = paint(
    "Dunmire reeds",
    Path(__file__).resolve().parents[3] / "site/infirmary/sella_fen.webp",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.79
shader.inputs["Specular IOR Level"].default_value = 0.206


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Harbour ice", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 430, 1 - y / 724)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


skin = finish("Warm freckled skin", (0.262, 0.138, 0.086))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Chestnut curls", (0.037, 0.016, 0.006))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000531


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


# Eye line, jaw and temples measured from the cradle tender at 430 x 724.
profiles = [
    (-281, 1, -116, 0.4),
    (-272, 54, -116, 74),
    (-245, 88, -83, 125),
    (-209, 132, -47, 155),
    (-176, 151, -27, 174),
    (-113, 166, -10, 197),
    (-67, 175, 0, 211),
    (-42, 178, 3, 218),
    (0, 175, 9, 213),
    (51, 174, 12, 219),
    (106, 174, 14, 218),
    (163, 164, 21, 196),
    (212, 141, 25, 165),
    (257, 95, 26, 101),
    (283, 1, 26, 1),
]


def section(z):
    for i in range(len(profiles) - 1):
        if z <= profiles[i + 1][0]:
            u = (z - profiles[i][0]) / (profiles[i + 1][0] - profiles[i][0])
            return [
                spline(values, (i + u) / (len(profiles) - 1))
                for values in zip(*profiles)
            ][1:]
    return profiles[-1][1:]


def g(x, z, w, h):
    return exp(-((x / w) ** 2 + (z / h) ** 2))


def feature(x, z):
    side = 1 if x > 0 else -1
    x = abs(x)
    nose = (
        19 * g(x, z - 5, 21, 61) + 43 * g(x, z + 57, 29, 48) + 48 * g(x, z + 83, 26, 19)
    )
    nose += 23 * g(x - 28, z + 97, 16, 16) + 13 * g(x, z + 106, 13, 13)
    cheek = 27 * g(x - 113, z + 48, 59, 45) - 13 * g(x - 127, z + 118, 43, 38)
    eye = (
        -19 * g(x - 85, z, 47, 29)
        + 17 * g(x - 84, z - 46, 55, 25)
        + 4 * g(x - 16, z - 14, 21, 29)
    )
    eye += 9 * g(x - 83, z + 3, 26, 11) - 2 * g(
        x - 84, z + 23 + 0.002 * (x - 81) ** 2, 41, 4
    )
    lips = (
        14 * g(x, z + 158, 64, 47)
        + 8 * g(x - 14, z + 151, 37, 8)
        + 11 * g(x, z + 176, 40, 9)
    )
    lips += 4 * g(x - 10, z + 126, 6, 17) - 3.4 * g(
        x - 0.48 * (z + 207), z + 141, 7, 38
    )
    jaw = 16 * g(x, z + 239, 59, 29) + 5 * g(x - 114, z + 202, 34, 21)
    return -(jaw + lips + nose + cheek + eye) + 0.054 * x * side * sin(0.027 * z)


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


def skull(u, v):
    z = u * 564 - 281
    a = tau * v - 0.68 * sin(tau * v)
    w, y, d = section(z)
    x = w * sin(a)
    return pt(
        x,
        y
        - d * cos(a) * max(0.00001, abs(cos(a))) ** (-0.214)
        + feature(x, z) * ease((cos(a) - 0.18) / 0.58),
        z,
    )


# The front of the head is unwrapped to the actual freckles. Carry clean
# temple colour around behind the ears so no clothing enters the cheeks.
def map_face(x, z):
    return uv(217.2 + 0.481 * x, 163.4 - 0.479 * z)


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, map_face(x, z)


grid(136, 149, portrait, panel)


def neck(t, v):
    a = tau * v
    r = 0.068 + 0.016 * (1 - t) ** 2 - 0.007 * sin(pi * t) + 0.003 * cos(5 * a)
    return (
        head + V((r * sin(a), -0.994 * r * cos(a) + 0.003, 0.21 * t - 0.286)),
        torso,
        uv(215 + 42 * sin(a), 376 - 72 * t),
    )


grid(18, 44, neck, panel)
for s in sides:
    ear = pt(s * 176, -7, -57)
    oval(ear, 0.019 * X, 0.014 * Y, 0.033 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.026, 0.0046, H, skin)
    oval(ear + s * 0.015 * X - Y * 0.007, 0.004 * X, 0.005 * Y, 0.013 * Z, fold, H)
    for k in [-1, 1]:

        def lid(u):
            return facepos(
                s * (43 + 80 * u),
                -4 + 7 * u + k * (13 if k > 0 else 11) * sin(pi * u),
                1.4,
            )

        tube(
            lid,
            lambda u: (0.00071 if k > 0 else 0.00046) * sin(pi * u) ** 0.55,
            H,
            wood if k > 0 else blush,
            27,
            5,
        )
    for i in range(15):
        x = 38 + 5 * i
        z = 39 + 13 * sin(pi * i / 15) + rand(-4, 4)
        tube(
            lambda u: facepos(s * (x + 16 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00042 * (1 - u),
            H,
            wood,
            6,
            4,
        )
    bead(facepos(s * 86 - 4, 3, 2.12), 0.00094, H, pearl)

hair.roughness = 0.84
wood.roughness = 0.83
# A cropped wave turns against the part over her left brow. Repeated
# offset loops catch a little warmth along the crown and nape.
umberlock = finish("Chestnut shadow", (0.018, 0.009, 0.005), rough=0.87)
hazel = finish("Chestnut glint", (0.11, 0.052, 0.016), rough=0.75)


def crown(u, a, lift=0):
    theta = 0.01 + u * (
        1.924 - 0.771 * cos(a) + 0.089 * sin(4 * a) + 0.046 * sin(9 * a)
    )
    return head + V(
        (
            (0.112 + lift) * sin(theta) * sin(a),
            -(0.142 + lift) * sin(theta) * cos(a) + 0.011,
            (0.155 + lift) * cos(theta) + 0.015,
        )
    )


grid(
    29,
    67,
    lambda u, v: (crown(u, tau * v), H, uv(116 + 18 * sin(tau * v), 72 + 55 * u)),
    panel,
    True,
)
for j in range(81):
    a = tau * (j + 0.31) / 81
    origin = rand(0.116, 0.518)
    end = rand(0.89, 1.189)
    delta = rand(0.135, 0.393)
    depth = rand(0.004, 0.013)

    def lock(t):
        b = a + delta * cos(pi * t) + 0.089 * sin(10 * t + j)
        return crown(
            origin + (end - origin) * t,
            b,
            depth * sin(pi * t) + 0.0055 * sin(8 * t + j),
        ) + 0.006 * Z * sin(11 * t + j)

    tube(
        lock,
        lambda u: 0.0098 * sin(pi * u) ** 0.66,
        H,
        hair if j % 3 else umberlock,
        18,
        7,
    )
    for i in range(3):
        tube(
            lambda t: lock(t)
            + V(
                (
                    0.009 * sin(a + i * 0.41),
                    -0.009 * cos(a + i * 0.41),
                    0.004 * sin(7 * t + j + i),
                )
            ),
            lambda t: (0.00088 if i == 1 else 0.0018) * sin(pi * t) ** 0.56,
            H,
            [hair, hazel, umberlock][i],
            16,
            4,
        )
for j in range(10):
    s = -1 if j < 7 else 1
    x = (j - 5) * 0.0112

    def fringe(u):
        return path(
            [
                head + V((0.052, -0.067, 0.141)),
                head + V((x * 0.74 + 0.029, -0.111, 0.121)),
                head + V((x, -0.125, 0.083 + 0.013 * cos(j))),
                head + V((x + s * 0.017, -0.117, 0.061 + 0.014 * sin(j))),
                head + V((x + s * 0.038, -0.112, 0.052 + 0.01 * cos(j))),
            ],
            u,
        )

    tube(fringe, lambda u: 0.0072 * (1 - u**3), H, umberlock, 21, 7)
    for i in range(2):
        tube(
            lambda t: fringe(t) + F * 0.006 + X * 0.003 * i,
            lambda t: 0.00113 * (1 - t),
            H,
            hazel if j % 3 else hair,
            18,
            4,
        )
for j in range(110):
    a = rand(-pi, pi)
    start = rand(0.096, 0.853)
    d = rand(0.214, 0.344)
    tube(
        lambda t: crown(
            start + d * t,
            a + 0.136 * sin(6 * t + j),
            0.009 + 0.013 * sin(pi * t) + 0.009 * t**2,
        ),
        lambda t: 0.00081 * (1 - t**2),
        H,
        hazel if j % 3 else hair,
        14,
        4,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.211, 0.158, 1.279),
            (0.228, 0.172, 1.411),
            (0.261, 0.189, 1.519),
            (0.249, 0.145, 1.608),
            (0.196, 0.121, 1.683),
            (0.097, 0.098, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
    return V(
        (
            (x + fold) * sin(a),
            -(y + fold) * cos(a) - 0.017 - 0.018 * u,
            z + 0.044 * (1 - u) ** 7 * sin(3 * a),
        )
    )


def jw(t):
    return mix("Hem", "Chest", ease((t - 0.19) / 0.33))


grid(
    36,
    76,
    lambda u, v: (
        jerkin(u, tau * v),
        jw(u),
        uv(282 + 16 * sin(tau * v), 462 - 41 * u),
    ),
    panel,
)
for j in range(7):
    t = 0.176 + j * 0.091
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)
tar = finish("Bog tar", (0.022, 0.016, 0.01))
moss = finish("Fen wool", (0.101, 0.079, 0.037), rough=0.93)
reed = finish("Sedge", (0.193, 0.18, 0.056))
bark = finish("Wicker", (0.129, 0.071, 0.029))
fern = finish("Willow", (0.262, 0.165, 0.067))


# Wrapped skirt. Two weighted margins let the front panel drift around
# the knees while a longer ridge falls behind the boots.
def kirtle(t, v):
    a = 0.19 + v * (tau - 0.38)
    r = (
        0.226
        + 0.114 * (1 - t) ** 2
        + 0.014 * sin(17 * a + t * 5)
        + 0.008 * cos(21 * a - t)
    )
    return V(
        (
            r * sin(a),
            -(r + 0.008) * cos(a) - 0.006,
            0.408 + 0.797 * t + (0.132 * cos(a) + 0.032 * sin(5 * a)) * (1 - t),
        )
    )


def tw(t, v):
    return mix(
        "Root",
        "Tail." + str(-1 if v > 0.5 else 1),
        ease((1 - t) * 2) * ease(abs(v - 0.5) * 10),
    )


grid(
    33,
    101,
    lambda t, v: (kirtle(t, v), tw(t, v), uv(65 + 26 * sin(34 * v), 464 - 91 * t)),
    panel,
)
for t in [0.012, 0.036]:
    tube(lambda v: kirtle(t, v), 0.0048, lambda v: tw(t, v), bark, 102, 6)
for s in sides:

    def panelpos(t, v):
        p = kirtle(t, (0.12 * v if s == 1 else 1 - 0.12 * v))
        return p + F * (0.021 + 0.023 * sin(v * pi)) + Z * (0.092 * v - 0.047 * t)

    grid(
        29,
        18,
        lambda t, v: (
            panelpos(t, v),
            tw(t, (s + 1) / 2),
            uv(286 + 21 * v, 465 - 40 * t),
        ),
        panel,
        s < 0,
    )
    tube(lambda t: panelpos(t, 0), 0.006, lambda t: tw(t, (s + 1) / 2), bark, 28)


# Her hood is hanging loose. The mouth is double bound in rough hairy wool.
def drape(t, v):
    a = 0.225 + (tau - 0.45) * v
    r = 0.124 + 0.246 * sin(t * 1.48) ** 0.88 + 0.008 * cos(23 * a + 5 * t)
    return V(
        (
            r * sin(a),
            -(0.127 + 0.122 * t) * cos(a) - 0.026,
            1.738 - (0.199 + 0.121 * cos(a) ** 2) * t**1.8 + 0.019 * cos(5 * a),
        )
    )


grid(
    26,
    98,
    lambda t, v: (drape(t, v), torso, uv(96 + 31 * sin(v * 31), 341 + 91 * t)),
    panel,
)
for i in range(3):
    tube(lambda u: drape(1 - 0.031 * i, u), 0.006, torso, bark, 98)
stitch(lambda v: drape(0.944, v) + Z * 0.008, torso, fern, 88)
for s in sides:
    w = group(f"Cowl.{s}")

    def cape(u, v):
        return path(
            [
                V((s * 0.159, 0.096, 1.755)),
                V((s * 0.166, 0.185, 1.647)),
                V((s * 0.145, 0.252, 1.532)),
                V((s * 0.018, 0.244, 1.328)),
            ],
            u,
        ) + V(
            (
                -s * (0.151 - 0.044 * u) * v,
                0.043 * sin(v * pi) + 0.009 * sin(v * 19 + u),
                v * (0.086 - 0.067 * u),
            )
        )

    grid(
        24,
        19,
        lambda u, v: (cape(u, v), w, uv(83 + 34 * v, 333 + 109 * u)),
        panel,
        s > 0,
    )
    for i in range(4):
        arc(
            [
                V((s * (0.016 + 0.032 * i), -0.233 - 0.01 * i, 1.447 + 0.033 * i)),
                V((s * (0.106 + 0.022 * i), -0.193, 1.622 + 0.023 * i)),
                V((s * (0.134 + 0.018 * i), -0.043, 1.78 - 0.016 * i)),
                V((s * 0.139, 0.129, 1.753 - 0.023 * i)),
                V((0.002 * s, 0.173, 1.68 - 0.026 * i)),
            ],
            0.031,
            torso,
            panel,
            42,
            12,
            sampled(107, 378, 22, 31),
        )
    for i in range(110):
        v = i / 110 * 0.5 + (0.5 if s < 0 else 0)
        t = rand(0.1, 0.99)
        p = drape(t, v)
        tube(
            lambda u: p
            + V(
                (
                    s * 0.006 * cos(7 * u + i),
                    0.012 * sin(u * 4 + i),
                    0.007 * sin(6 * u + i),
                )
            ),
            0.00066,
            torso,
            moss if i % 2 else fern,
            6,
            4,
        )
for j in range(3):
    ring(
        V((0, -0.014, 1.133 + 0.018 * j)), X * 0.248, Y * 0.227, 0.012, waist, bark, 59
    )


# Folded under-collar joins breast panel to the neck. A running gather
# closes the canvas against the chest under the open hood.
def collar(t, v):
    a = tau * v
    q = sin(13 * a + 1.8 * t) * 0.006 + sin(7 * a) * 0.003
    r = 0.078 + 0.074 * t + q
    return V(
        (
            r * sin(a),
            -(0.086 + 0.089 * t + q) * cos(a) - 0.022,
            1.764 - 0.127 * t - 0.048 * max(0, cos(a)) ** 3 + 0.007 * sin(4 * a + t),
        )
    )


grid(
    16,
    78,
    lambda t, v: (collar(t, v), torso, uv(280 + 13 * sin(37 * v), 409 + 57 * t)),
    panel,
    True,
)
for i in range(3):
    tube(
        lambda v: collar(0.059 * i, v),
        0.0052,
        torso,
        panel,
        68,
        7,
        sampled(277, 439, 8, 17),
    )
for s in sides:
    arc(
        [
            V((s * 0.011, -0.238, 1.479)),
            V((s * 0.034, -0.208, 1.576)),
            V((s * 0.075, -0.132, 1.692)),
            V((s * 0.086, -0.068, 1.747)),
        ],
        0.009,
        torso,
        panel,
        18,
        7,
        sampled(281, 444, 13, 17),
    )


def limb(start, knee, end, upper, lower, radii, patch):
    def point(u, v):
        c = path([start, knee, end], u)
        d = (
            path([start, knee, end], min(1, u + 0.001))
            - path([start, knee, end], max(0, u - 0.001))
        ).normalized()
        a = X.cross(d).normalized()
        h = a * cos(tau * v) + d.cross(a) * sin(tau * v)
        r = mesh.smooth(radii, (len(radii) - 1) * u)
        return c + h * (
            r
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(71 + 18 * sin(tau * v), 397 + 59 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), tar, 32)
    for i in [0.712, 0.877]:
        ring(leg(i, 0.5), X * 0.021, Z * 0.013, 0.004, lw(i), brass, 16, 5)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.55 * t * t
        return h + V(
            (
                0.081 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(214 + 14 * sin(tau * v), 619 - 52 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (214, 612))
    for i in range(3):
        arc(
            [
                h
                + V(
                    (
                        0.059 * k,
                        -0.116 + 0.019 * i,
                        0.025 - 0.011 * i + 0.028 * (1 - k * k),
                    )
                )
                for k in [-1, 0, 1]
            ],
            0.005,
            shoe,
            tar,
            9,
        )
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.089, 0.097, 0.094, 0.095, 0.099, 0.087, 0.091, 0.087, 0.044],
        lambda u, v: uv(
            65 + 23 * sin(tau * v),
            337 + 143 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (63, 409))
    for i in [0.223, 0.314, 0.637, 0.728, 0.806, 0.868]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(99, 369 if i < 0.55 else 409, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)
    w = group(f"Hand.{s}")
    palm = h + V((s * 0.004, -0.068, 0.01))
    oval(palm, 0.047 * X, 0.091 * Y, 0.051 * Z, skin, w, 18, 11)
    for j in range(4):
        o = 0.023 * (j - 1.5)
        q = palm + o * Z
        line = [
            q + V((s * 0.024, 0.013, 0)),
            q + V((s * 0.006, -0.054, 0.002)),
            q + V((-s * 0.041, -0.084, 0.006)),
            q + V((-s * (0.081 + 0.006 * j), -0.097, 0.015)),
        ]
        arc(line, lambda t: 0.0146 - 0.003 * t, w, skin, 14, 8)
        oval(line[-1], X * 0.013, Y * 0.011, Z * 0.011, skin, w)
        oval(line[-1] + Y * (-0.01), X * 0.009, Y * 0.002, Z * 0.007, blush, w)
    arc(
        [
            palm + Y * 0.046,
            palm + V((s * 0.015, -0.001, 0.041)),
            palm + V((s * 0.004, -0.043, 0.072)),
            palm + V((-s * 0.043, -0.068, 0.081)),
        ],
        lambda t: 0.023 - 0.008 * t,
        w,
        skin,
        17,
        9,
    )

# Four interlaced rods per row. Each wrap alternates in front of or
# behind a stake. The handle on the port side has three tiny nicks.
carrier = group("Cradle")


def willow(t, a, d=0):
    r = 0.84 + 0.176 * sin(t * 1.49)
    return basket + V(
        (
            (0.269 * r + d) * sin(a),
            -(0.165 * r + d) * cos(a),
            -0.082 + 0.179 * t + 0.014 * sin(a) ** 2 * t,
        )
    )


grid(
    15,
    56,
    lambda u, v: (
        willow(u, tau * v, -0.006),
        carrier,
        uv(124 + 28 * cos(tau * v), 632 - 58 * u),
    ),
    panel,
)
for i in range(36):
    a = i * tau / 36
    tube(lambda u: willow(u, a, 0.003), 0.0082, carrier, bark, 11, 6)
for i in range(15):
    t0 = 0.039 + 0.065 * i
    tube(
        lambda u: willow(
            t0 + 0.006 * sin(u * tau * 12 + i),
            tau * u,
            0.007 * cos(u * tau * 18 + pi * i) + 0.004,
        ),
        0.0071,
        carrier,
        [bark, fern, wood, fern][i % 4],
        148,
        6,
    )
for i in range(3):
    tube(
        lambda u: willow(0.949 + 0.026 * i, tau * u, 0.006 * i),
        0.0073,
        carrier,
        wood if i == 1 else fern,
        92,
        7,
    )
oval(basket - Z * 0.079, 0.23 * X, 0.142 * Y, 0.014 * Z, bark, carrier)
for s in sides:
    p = willow(1, s * pi * 0.5)
    ring(p, 0.008 * X + 0.057 * Z, 0.078 * Y, 0.012, carrier, fern)
    for i in range(3):
        arc(
            [
                p + 0.048 * Z + Y * (i - 1) * 0.011,
                p + 0.068 * Z + Y * ((i - 1) * 0.011 - 0.004),
            ],
            0.0026,
            carrier,
            wood,
            4,
        )
    for j in range(3):
        a = (0.155 + 0.906 * j) * s
        for k in range(3):
            tube(
                lambda u: willow(
                    0.087 + 0.033 * k + 0.912 * u,
                    a + 0.026 * k + 0.023 * sin(4 * u + j),
                    0.021,
                ),
                0.0038,
                carrier,
                fern,
                15,
                5,
            )
    # New shoots under the carrying handles.
    for i in range(4):
        w = group(f"Rush.{s}")
        p = willow(0.626, s * (1.05 + 0.197 * i), 0.021)
        d = V((s * rand(-0.054, 0.065), rand(-0.038, 0.047), rand(0.146, 0.237)))

        def leaf(t, v):
            return (
                p
                + t * d
                + V(
                    (
                        s * 0.022 * sin(5 * t + i) * t
                        + 0.012 * sin(t * pi) * (2 * v - 1),
                        -0.049 * t * t + 0.003 * sin(v * pi),
                        0.041 * sin(t * pi),
                    )
                )
            )

        grid(18, 4, lambda t, v: (leaf(t, v), w, uv(69 + 5 * v, 512 - 35 * t)), reed)
        tube(lambda t: leaf(t, 0.43), lambda t: 0.0024 * (1 - t), w, fern, 18, 4)
# Empty folded linen inside. The loose end of the memory knot points out
# the waterline rather than obscuring the front weaving.
for i in range(6):
    x = -0.191 + 0.071 * i
    p = basket + X * x + Z * (0.077 + 0.013 * sin(i))
    textile(p, 0.083 * X, 0.124 * Y, 0.072 * Z, carrier, (164, 527), 24, 14)
    tube(
        lambda u: p
        + V((0.031 * sin(8 * u + i), 0.218 * (u - 0.5), 0.059 * sin(u * pi))),
        0.014,
        carrier,
        panel,
        23,
        8,
        sampled(161, 524, 18, 13),
    )
for i in range(4):
    p = knot + V((0.01 * (i - 1.5), -0.027, 0.003 * i))
    ring(p, 0.027 * Z, Y * 0.021, 0.0058, carrier, fern)
    arc(
        [
            p,
            p + F * 0.025 - Z * 0.046,
            p + F * 0.015 - Z * 0.134 + X * (i - 1.5) * 0.022,
        ],
        lambda u: 0.0053 - 0.0022 * u,
        group("Knot"),
        fern,
        12,
        6,
    )
mesh.finish("Sella and the cradle returned in spring")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    draw = cue(1, 21, 25, 41)
    lift = cue(18, 33, 36, 47)
    send = cue(33, 46, 46, 78)
    resist = cue(42, 56, 59, 84)
    step = float(name == "Move")
    hit = beat("Hit", 0, 0.28, 0.31, 0.91)
    back = beat("Hit", 0.231, 0.602, 0.661, 1)
    turn_to_child = beat("Victory", 0.026, 0.404, 0.722, 0.953)
    touch = beat("Victory", 0.351, 0.527, 0.591, 0.87)
    kneel = beat("Yield", 0.021, 0.936)
    bow = beat("Yield", 0.203, 0.981)
    breath = sin(p)
    offset = V(
        (
            0.013 * breath
            + 0.037 * step * cos(p)
            - 0.064 * draw
            + 0.038 * send
            - 0.096 * hit,
            -0.009 * breath + 0.066 * draw - 0.174 * send + 0.089 * hit,
            -0.018
            - 0.012 * breath
            - 0.059 * step
            - 0.022 * step * cos(p * 2)
            - 0.075 * draw
            - 0.075 * send
            - 0.069 * hit
            - 0.166 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        target = h + step * 0.174 * cos(phase) * F + 0.087 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, target, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 2.02)))
    turn = Q(
        Z,
        0.039 * breath
        + 0.073 * step * sin(p)
        + 0.239 * draw
        - 0.102 * send
        - 0.165 * hit
        + 0.156 * turn_to_child,
    ) @ Q(
        X,
        0.016 * breath
        + 0.085 * step
        - 0.129 * lift
        + 0.297 * send
        - 0.213 * hit
        + 0.079 * back
        + 0.288 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.078 * breath
            - 0.183 * draw
            + 0.159 * send
            + 0.261 * turn_to_child
            + 0.117 * hit,
        )
        @ Q(
            X,
            0.018
            + 0.029 * sin(p * 2)
            + 0.153 * draw
            - 0.257 * send
            + 0.156 * resist
            + 0.097 * back
            + 0.264 * turn_to_child
            + 0.243 * bow,
        ),
    )
    rot = (
        Q(
            Z,
            0.061 * breath
            + 0.149 * draw
            - 0.078 * send
            + 0.13 * hit
            + 0.145 * turn_to_child,
        )
        @ Q(
            X,
            0.017 * sin(2 * p)
            - 0.168 * lift
            + 0.248 * send
            - 0.153 * hit
            - 0.132 * turn_to_child
            + 0.111 * bow,
        )
        @ Q(Y, 0.017 * breath + 0.079 * draw - 0.125 * hit + 0.085 * touch)
    )
    drift = V(
        (
            0.025 * breath
            - 0.161 * draw
            + 0.016 * send
            - 0.071 * hit
            + 0.066 * turn_to_child,
            -0.017 * step * cos(p)
            - 0.036 * step
            + 0.039 * draw
            - 0.232 * send
            - 0.017 * hit
            - 0.199 * bow,
            0.022 * sin(p)
            + 0.076 * step
            + 0.096 * draw
            + 0.329 * lift
            + 0.162 * send
            + 0.063 * resist
            + 0.155 * hit
            + 0.252 * turn_to_child
            + 0.067 * touch
            - 0.162 * bow,
        )
    )
    key("Cradle", rot, drift)
    key(
        "Knot",
        Q(
            X,
            0.071 * sin(2 * p)
            + 0.292 * send
            - 0.282 * resist
            - 0.259 * turn_to_child
            + 0.126 * step,
        )
        @ Q(Y, 0.192 * breath + 0.517 * draw - 0.473 * hit),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.036
                    + 0.026 * sin(p + s)
                    + 0.137 * step
                    + 0.174 * kneel
                    + 0.057 * hit
                ),
            )
            @ Q(X, -0.022 + 0.029 * cos(p + s) - 0.118 * step - 0.129 * send),
        )
        key(
            f"Cowl.{s}",
            Q(X, 0.039 * sin(p + s) + 0.143 * step + 0.195 * send + 0.154 * bow),
        )
        key(
            f"Rush.{s}",
            Q(
                X,
                0.159 * sin(p + s)
                + 0.242 * draw
                - 0.338 * send
                + 0.43 * resist
                + 0.197 * hit
                - 0.15 * bow,
            )
            @ Q(Y, 0.106 * s * sin(2 * p + s) + 0.18 * turn_to_child),
        )
        start = chest + turn @ (a - chest)
        target = basket + drift + rot @ (h - basket)
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.837 + Y * 0.36 - Z)
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - h)


bake(rig, (116, 48, 88, 24, 102, 76), pose)
