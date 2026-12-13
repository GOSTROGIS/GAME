"""Osric Pair • Keeper of unclaimed shoes. Blender 4.3 -- model.glb."""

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
    "Osric Pair", bpy.data.armatures.new("Grave Tithe")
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
rng = random.Random(4218)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.928))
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
    shoulder = V((s * 0.261, 0, 1.654))
    elbow = V((s * 0.349, -0.044, 1.281))
    wrist = V((-0.199, -0.345, 1.265)) if s < 0 else V((0.199, -0.345, 1.265))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", chest + 0.19 * s * X, chest + 0.239 * s * X - 0.876 * Z, "Root")
    joint(f"Fringe.{s}", head + 0.082 * s * X, head + s * 0.114 * X - 0.132 * Z, "Head")
tie = head + V((-0.076, 0.131, -0.073))
joint("Queue", tie, tie + V((-0.068, 0.056, -0.18)), "Head")
joint("Tippet", V((-0.281, -0.184, 1.522)), V((-0.34, -0.193, 1.178)), "Chest")
clogs = {}
for s, name in [(-1, "Ash"), (1, "Elm")]:
    c = V((s * 0.119, -0.409, 1.364))
    clogs[s] = c, name
    joint(name, c, c + 0.127 * Z, f"Hand.{s}")
    a = c + V((0, -0.031, 0.038))
    joint(f"Sprig.{s}", a, a + 0.136 * Z, name)

mesh.sculpt()
panel = mesh.front = paint(
    "Weathered linen",
    Path(__file__).resolve().parents[3] / "site/infirmary/osric_pair.webp",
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
eye = finish("Milk tea", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.431, 0.327, 0.239))
leather = finish("Saddle hide", (0.087, 0.043, 0.026))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.319, 0.191, 0.091), 0.74, 0.333)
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


skin = finish("Weathered skin", (0.226, 0.117, 0.079))
blush = finish("Warm ochre", (0.154, 0.092, 0.073))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.259, 0.183, 0.137))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Worsted thread", (0.318, 0.236, 0.167), 0.18, 0.5)
sclera = finish("Ivory", (0.104, 0.095, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000524


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 104, -98, 112),
    (-207, 145, -67, 149),
    (-173, 156, -39, 175),
    (-121, 169, -18, 195),
    (-79, 179, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the shoekeeper’s square chin and hooded eyes.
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
    x = abs(x)
    f = -17 * g(x - 113, z + 62, 56, 42) + 14 * g(x - 132, z + 129, 39, 46)
    f += 22 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 33 * g(x, z + 38, 32, 55)
        + 34 * g(x, z + 85, 41, 37)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 14 * g(x, z + 104, 18, 14)
    f += 3.7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 2.56 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 1 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 1.72 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 2.2 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.87 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 11 * g(x - 37, z + 80, 31, 21) + 7 * g(x, z + 85, 47, 39)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Osric. Fine pores and liver spots wrap
# around the face, with a narrow warm ridge along the bridge and hooded orbit.
import numpy as np

W, D = 640, 420
a = np.arange(W)[None, :] * tau / W
a -= 0.68 * np.sin(a)
z = np.arange(D)[:, None] * 564 / D - 281
x = np.sin(a) * np.array([section(v)[0] for v in z[:, 0]])[:, None]


def dapple(x0, z0, w, h):
    return np.exp(-((abs(x) - x0) ** 2 / w**2 + (z - z0) ** 2 / h**2)) * np.clip(
        np.cos(a), 0, 1
    )


tone = np.random.default_rng(4092).normal(0.892, 0.076, (D, W))
tone -= 0.212 * dapple(61, -229, 149, 51) + 0.164 * dapple(35, -135, 49, 21)
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.369 * dapple(80, 2, 61, 39)
)
tone -= 0.127 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.107
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(419):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.651, 0.483, 0.391]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Freckled complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Osric • weathered cheeks", width=W, height=D)
im.pixels.foreach_set(pix.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])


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


grid(138, 146, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.186 * Z, 0.088 * X, 0.088 * Y, 0.149 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (36 + 86 * u),
            -6 + 7 * u + sin(pi * u) * (-10.2 + 23.5 * v),
            1.8 + 8.8 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.47 + s * 0.002, 0.489)
    for r, d, m in [(0.00865, 0.0025, eye), (0.0048, 0.0036, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00135, H, pearl)
    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0026 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00124 if k else 0.00059,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 31 + 8 * sin(i * pi / 23) + s * 1 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00163 * (1.1 - t),
            H,
            rng.choice([wood, wood, blush]),
            5,
            4,
        )
    tube(
        lambda t: facepos(s * (36 + 88 * t), 4 + 21 * sin(pi * t), 1.6),
        lambda t: 0.00092 * sin(pi * t),
        H,
        fold,
        25,
        5,
    )
    for i in [0, 1]:
        tube(
            lambda t: facepos(s * (39 + 82 * t), -12 - i * 11 - 23 * sin(pi * t), 1),
            lambda t: 0.0006 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 29, -102, 3), 0.005 * X, 0.002 * F, 0.00197 * Z, umber, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    oval(ear + s * 0.019 * X, 0.002 * X, 0.01 * Y, 0.018 * Z, blush, H)


def mouth(u, v, k):
    x = 156 * (u - 0.5)
    z = (
        -168
        - 4 * abs(2 * u - 1) ** 2
        + ((3 if k else -4) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (6.8 + 4.6 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.105, 0.042, 0.032), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.534, 0.381, 0.318]) + grad * np.array(
    [-0.067, -0.132, -0.106]
)
gradient.pixels.foreach_set(rgba.ravel())
gradient.pack()
liptex.image = gradient
t.links.new(liptex.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
for k in [0, 1]:
    grid(42, 12, lambda u, v: (mouth(u, v, k), H, (u, v)), lip)
grid(
    36,
    4,
    lambda u, v: (mouth(u, 0, 0).lerp(mouth(u, 0, 1), v) - 0.0008 * F, H, (u, v)),
    fold,
)
tar = finish("Soot", (0.021, 0.016, 0.012))
hemp = finish("Hemp dye", (0.19, 0.112, 0.069))
pale = finish("Bleached flax", (0.477, 0.368, 0.298))
ash = finish("Deep flax", (0.108, 0.071, 0.057))
bone = finish("Bone", (0.499, 0.403, 0.332))
umberthread = finish("Alder stitch", (0.098, 0.043, 0.027))
luminous = finish("Candlewick", (0.679, 0.348, 0.084), glow=1.226)
# Fine grey stubble on cheeks and chin. Light follows individual ridges of
# the brow, the bridge of the nose and the skin behind each earlobe.
for i in range(965):
    z = rand(-263, -109)
    x = rand(-0.925, 0.925) * section(z)[0]
    if -194 < z < -142 and abs(x) < 83 or z > -138 and abs(x) < 82:
        continue
    p = facepos(x, z, 1.3)
    tube(
        lambda t: p + t * V((-0.002 * x / 100, -0.00087, -0.0026)),
        lambda t: 0.000395 * (1 - 0.71 * t),
        H,
        rng.choice([wood, ash, ash, whisker]),
        2,
        3,
    )
for s in sides:
    ear = pt(193 * s, -5, -69)
    arc(
        [
            ear + 0.022 * X * s + 0.013 * Z,
            ear + 0.021 * X * s - 0.004 * Y,
            ear + 0.022 * X * s - 0.014 * Z,
        ],
        0.0031,
        H,
        skin,
    )
    arc(
        [
            head + V((0.078 * s, 0.017, -0.073)),
            head + V((0.066 * s, -0.048, -0.163)),
            V((0.028 * s, -0.115, 1.718)),
        ],
        lambda t: 0.013 * (1 - 0.79 * t),
        torso,
        skin,
    )
    for i in range(13):
        tube(
            lambda t: facepos(
                s * (94 + 3 * i + 17 * t), 11 + 8 * sin(i * pi / 12) - 6 * t, 1.6
            ),
            lambda t: 0.00066 * (1 - t),
            H,
            wood,
            4,
            3,
        )


# Silver hair follows an off-centre part. Undulating fine highlights stretch
# the length of each lock. Shorter tendrils fall loose around the ears.
def scalp(t, a):
    line = 11 + 112 * cos(a) + 21 * cos(2 * a) - 21 * exp(-((sin(a) / 0.14) ** 2))
    z = line + (282 - line) * t
    w, y, d = section(z)
    x = w * sin(a)
    p = pt(
        x,
        y
        - d * cos(a) * max(0.00001, abs(cos(a))) ** (-0.214)
        + feature(x, z) * ease((cos(a) - 0.18) / 0.58),
        z,
    )
    return p + (p - head).normalized() * (0.006 + 0.004 * t)


grid(37, 96, lambda t, v: (scalp(t, tau * v), H, (t, v)), ash)
# Comb from the nape up and around the back of the skull. Vary the
# direction of the furrows to break the outline over the occiput.
for s in sides:
    for j in range(55):
        u = (j + 0.5) / 55
        b = rand(-0.7, 0.7)

        def layer(t):
            a = (
                0.14
                + pi * s * (0.32 + 0.68 * u + 0.214 * t * (1 - u))
                + 0.057 * sin(7 * t + b)
            )
            h = 0.947 - 0.881 * t
            x = scalp(h, a)
            x += 0.011 * (x - head).normalized() + V(
                (
                    0.003 * sin(22 * t + 7 * u),
                    0.003 * cos(14 * t + 9 * u),
                    -0.054 * t * t,
                )
            )
            return x.lerp(tie, ease((t - 0.568) / 0.432))

        tube(
            layer,
            lambda t: 0.004 + 0.006 * sin(pi * t),
            H,
            rng.choice([hair, hair, ash, whisker]),
            20,
            4,
        )
        tube(
            lambda t: layer(t) + 0.008 * (layer(t) - head).normalized(),
            0.0016,
            H,
            rng.choice([hair, pale, ash]),
            19,
            3,
        )
    for j in range(29):
        u = j / 28
        b = rand(0, tau)
        rootlock = scalp(rand(0.045, 0.239), s * rand(0.017, 0.286))

        def fringe(t):
            p = path(
                [
                    rootlock,
                    head
                    + V(
                        (s * (0.026 + 0.026 * u), -0.122 + 0.026 * u, 0.106 + 0.006 * u)
                    ),
                    head + V((s * (0.057 + 0.031 * u), -0.113 + 0.041 * u, 0.054)),
                    head + V((s * (0.087 + 0.021 * u), -0.076 + 0.054 * u, -0.012)),
                    head
                    + V(
                        (
                            s * (0.073 + 0.037 * u),
                            -0.086 + 0.069 * u,
                            -0.084 + 0.034 * sin(16 * u),
                        )
                    ),
                ],
                t,
            )
            return p + V(
                (
                    0.004 * sin(21 * t + b),
                    0.007 * sin(13 * t + b),
                    0.007 * cos(18 * t + b),
                )
            ) * sin(pi * t)

        tube(
            fringe,
            lambda t: (0.0033 if j % 3 else 0.0016) * (1 - t * t),
            lambda t: mix("Head", f"Fringe.{s}", ease((t - 0.41) / 0.43)),
            rng.choice([whisker, hair, hair, pale]),
            21,
            4,
        )
for s in sides:
    for i in range(51):
        u = i / 50
        phase = rand(-pi, pi)

        def flow(t):
            a = 0.063 + s * (0.016 + (2.84 - 0.35 * u) * ease(t))
            h = (0.018 + 0.944 * u) * (1 - t) + (0.633 - 0.351 * u) * sin(t * pi)
            x = scalp(min(0.996, h), a)
            y = (x - head).normalized()
            return (
                x
                + y * (0.012 + 0.007 * sin(19 * t + phase) + 0.002 * cos(29 * t))
                - 0.022 * t * Z
            ).lerp(tie, ease((t - 0.74) / 0.26))

        tube(
            flow,
            lambda t: 0.003 + 0.006 * sin(t * pi) ** 0.48,
            H,
            rng.choice([hair, ash, hair, whisker]),
            22,
            5,
        )
        tube(
            lambda t: flow(t) + 0.007 * (flow(t) - head).normalized(),
            lambda t: 0.0014 * (1 - 0.76 * t),
            H,
            bone if i % 8 == 0 else hair,
            19,
            3,
        )
    for j in range(26):
        u = j / 25
        start = head + V((0.009 + s * (0.007 + 0.031 * u), -0.081, 0.112 - 0.009 * u))
        crest = head + V((s * (0.059 + 0.035 * u), -0.113, 0.091 + 0.019 * u))
        mid = head + V((s * (0.082 + 0.046 * u), -0.082 + 0.091 * u, 0.037 + 0.014 * u))
        tip = head + V(
            (s * (0.108 + 0.021 * u), -0.062 + 0.113 * u, -0.071 - 0.034 * u)
        )
        end = head + V(
            (s * (0.081 + 0.046 * u), -0.044 + 0.174 * u, -0.131 + 0.057 * u)
        )

        def loose(t):
            return path([start, crest, mid, tip, end], t) + V(
                (
                    0.013 * sin(19 * t + 0.62 * j),
                    0.013 * cos(17 * t + 0.7 * j),
                    0.005 * sin(12 * t + 2 * u),
                )
            ) * sin(pi * t)

        tube(
            loose,
            lambda t: (0.0057 if j % 3 == 0 else 0.0023) * (1 - 0.948 * t * t),
            lambda t: mix("Head", f"Fringe.{s}", ease((t - 0.42) / 0.45)),
            rng.choice([hair, whisker, ash, whisker]),
            22,
            5,
        )
# A few loose twists tucked in by the ears and the weathered collar.
for s in sides:
    for i in range(33):
        u = i / 32
        a = rand(0, tau)

        def twist(t):
            start = head + V((s * 0.039, -0.043 + 0.103 * u, 0.132))
            high = head + V((s * 0.109, -0.039 + 0.119 * u, 0.024 + 0.034 * u))
            low = head + V(
                (s * 0.112 - 0.004 * u, 0.011 + 0.097 * u, -0.047 + 0.021 * u)
            )
            tuck = head + V((s * 0.061, 0.126, -0.099 + 0.049 * u))
            p = path([start, high, low, tuck, tie], t)
            return p + (
                0.006 * sin(19 * t + a) * X
                + 0.009 * cos(16 * t + a) * Y
                + 0.009 * sin(13 * t + 2 * a) * Z
            ) * sin(pi * t)

        tube(
            twist,
            lambda t: 0.0041 + 0.0037 * sin(pi * t),
            H,
            rng.choice([hair, hair, whisker, ash]),
            19,
            4,
        )
        tube(
            lambda t: twist(t) + 0.006 * (twist(t) - head).normalized(),
            0.0014,
            H,
            rng.choice([pale, ash, hair]),
            19,
            3,
        )
for i in range(35):
    a = tau * i / 35

    def sweep(t):
        p = scalp(0.958 - 0.538 * t, pi + 0.536 * cos(a) * (1 - t * 0.6))
        return (p + 0.007 * (p - head).normalized() + 0.006 * sin(a * 5) * X).lerp(
            tie, ease((t - 0.4) / 0.6)
        )

    tube(sweep, 0.0045, H, hair if i % 3 else whisker, 20, 4)
w = group("Queue")
for i in range(36):
    a = tau * i / 36

    def pony(t):
        c = path(
            [
                tie,
                tie + V((-0.067, 0.044, -0.036)),
                tie + V((-0.096, 0.038, -0.132)),
                tie + V((-0.138, 0.048, -0.177)),
            ],
            t,
        )
        r = 0.018 + 0.026 * sin(t * pi) - 0.011 * t
        return c + r * V((sin(a + 6 * t), cos(a + 8 * t), 0.41 * cos(4 * t + a)))

    tube(
        pony,
        lambda t: 0.011 * (1 - 0.899 * t**3),
        w,
        rng.choice([hair, whisker, ash]),
        21,
        4,
    )
for i in range(4):
    ring(tie - 0.006 * i * X, 0.026 * Z, 0.029 * Y, 0.0031, w, leather)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.282, 0.229, 0.882),
            (0.249, 0.197, 1.087),
            (0.226, 0.183, 1.279),
            (0.228, 0.172, 1.411),
            (0.274, 0.204, 1.519),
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
        uv(117 + 34 * sin(tau * v), 528 - 135 * u),
    ),
    panel,
)
for j in range(7):
    t = 0.176 + j * 0.091
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(147 + 23 * t, 567 + 14 * v)),
        panel,
    )
    for k in [-1, 1]:
        tube(lambda t: fn(t, k * width * 0.5), 0.0028, w, wood, 36, 5)
        stitch(lambda t: fn(t, k * width * 0.37) + 0.003 * F, w, straw, 32)


def buckle(p, angle, w, r):
    a = Q(Y, angle) @ X
    b = Q(Y, angle) @ Z
    corners = [p + r * (a * i + b * k) for i, k in [(-1, 1), (1, 1), (1, -1), (-1, -1)]]
    for i in range(4):
        arc([corners[i], corners[(i + 1) % 4]], 0.005, w, brass, 3, 7)
        bead(corners[i], 0.006, w, copper)
    arc([p - r * b, p + r * b], 0.003, w, copper, 3)
    arc([p, p + a * r * 1.27 + 0.004 * F], 0.003, w, brass, 4)


# Faded hemp drill. A broad yarn changes the linen tone across the folds
# while the raw ends at shoulder and cuff catch the light independently.
def weave(name, rgb):
    tex = finish(name, (0.373, 0.305, 0.227), rough=0.901)
    tex.use_nodes = True
    t = tex.node_tree
    img = bpy.data.images.new(name, width=512, height=512)
    pix = np.ones((512, 512, 4), np.float32)
    dy, dx = np.mgrid[:512, :512]
    tone = np.random.default_rng(819).normal(0.915, 0.054, (512, 512))
    tone += 0.047 * np.sin(tau * dx / 4) * np.cos(tau * dy / 4) + 0.053 * np.sin(
        5 * tau * dx / 512
    ) * np.cos(7 * tau * dy / 512)
    tone += 0.047 * np.sin(13 * tau * dy / 512) * np.cos(2 * tau * dx / 512)
    if "grain" in name:
        # Fibre across the cut end, lengthwise splits, and a few rounded
        # blind knots. Blemishes are locked to the same UVs as the repairs.
        u, v = dx / 512, dy / 512

        def wound(x, y):
            return np.sqrt(((u - x) * 2.9) ** 2 + ((v - y) * 1.25) ** 2)

        knots = wound(0.124, 0.302) + wound(0.577, 0.821)
        grain = (
            u
            + 0.008 * np.cos(12 * tau * u + 2 * np.sin(tau * v))
            + 0.007 * np.sin(tau * (7 * u + v))
            + 0.026 * np.sin(3 * knots)
        )
        cuts = np.cos(tau * grain * 34) + 0.7 * np.sin(tau * grain * 71)
        pits = np.minimum(wound(0.124, 0.302), wound(0.577, 0.821))
        tone += 0.047 * cuts - 0.157 * np.maximum(0, cuts - 1.044) ** 0.32
        tone += 0.081 * np.sin(tau * 39 * pits) * np.exp(
            -((pits / 0.249) ** 2)
        ) - 0.256 * np.exp(-((pits / 0.048) ** 2))
        tone += np.random.default_rng(182).normal(0.031, 0.062, (512, 512))
    pix[:, :, :3] = tone[:, :, None] * rgb
    img.pixels.foreach_set(pix.ravel())
    img.pack()
    tex1 = t.nodes.new("ShaderNodeTexImage")
    tex1.image = img
    t.links.new(tex1.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
    return tex


calfskin = weave("Tanned calf", (0.317, 0.229, 0.169))
flax = weave("Winding sheet", (0.629, 0.549, 0.476))
drill = weave("Undyed backing", (0.407, 0.339, 0.267))


def belt(t, d):
    a = tau * t
    return V((0.252 * sin(a), -0.232 * cos(a) - 0.018, 1.194 + d - 0.022 * sin(a)))


leather_band(belt, lambda t: waist, 0.074)
buckle(belt(0.01, 0) + 0.007 * F, 0.066, waist, 0.036)


# Open shroud and a short double layer of heavy woven cloth.
def robe(t, v):
    a = 0.687 + (tau - 1.374) * v
    w, d, z = profile(
        [
            (0.402, 0.363, 0.269),
            (0.372, 0.332, 0.736),
            (0.289, 0.249, 1.112),
            (0.242, 0.203, 1.335),
            (0.286, 0.182, 1.542),
            (0.154, 0.104, 1.676),
        ],
        t,
    )
    folds = (
        0.016 * sin(17 * a - 2 * t)
        + 0.012 * cos(27 * a + 1.4 * t)
        + 0.004 * sin(54 * a)
    ) * (1.14 - 0.42 * t)
    return V(
        (
            (w + folds) * sin(a),
            -(d + folds) * cos(a)
            + 0.054 * (1 - t)
            - 0.043 * t
            - 0.072 * exp(-(((t - 0.228) / 0.16) ** 2)) * max(0, cos(a)) ** 0.5,
            z + 0.037 * sin(4 * a) * (1 - t) ** 2,
        )
    )


def rw(t, v):
    s = 1 if v < 0.5 else -1
    upper = ease((t - 0.497) * 3.7)
    skirt = ease((0.594 - t) * 2.38) * ease(12 * abs(v - 0.5)) * (1 - upper)
    return (("Chest", upper), ("Root", 1 - skirt - upper), (f"Skirt.{s}", skirt))


grid(53, 122, lambda t, v: (robe(t, v), rw(t, v), (v * 5, 2 * t)), drill)
for s in sides:
    v = 0 if s > 0 else 1

    def facing(t, u):
        return robe(t, v + s * 0.049 * u) + V((s * 0.003, -0.008, 0))

    grid(
        44,
        8,
        lambda t, u: (facing(t, u), rw(t, v + s * 0.049 * u), (u * 0.42, 4 * t)),
        flax,
    )
    tube(lambda t: facing(t, 0), 0.004, lambda t: rw(t, v), hemp, 55)
    stitch(lambda t: facing(t, 0.16) + 0.003 * F, lambda t: rw(t, v), pale, 86)
for i in [0.018, 0.039]:
    tube(lambda v: robe(i, v), 0.004, lambda v: rw(i, v), hemp, 117)


# Sunrise stitches on a half-circle shoulder stole.
def wrap(t, v):
    a = 0.261 + (tau - 0.522) * v
    swell = 0.105 + 0.323 * sin(t * 1.56) ** 0.85
    fold = 0.009 * sin(15 * a + 1.14 * t) + 0.012 * cos(a * 9 - 2 * t)
    return V(
        (
            (swell + fold) * sin(a),
            -(0.126 + 0.141 * t + fold) * cos(a) - 0.025,
            1.761 - 0.273 * t**1.62 + 0.024 * sin(3 * a + 0.14 * t),
        )
    )


grid(32, 119, lambda t, v: (wrap(t, v), torso, (v * 4.2, t)), flax)
for i in [0.913, 0.977]:
    tube(lambda v: wrap(i, v), 0.0031, torso, hemp, 121)
for j in range(116):
    v = (j + rand(-0.4, 0.4)) / 116
    p = wrap(1, v)
    arc(
        [
            p,
            p + V((0.003 * sin(j), 0.005 * cos(j), -0.013)),
            p + V((0.011 * sin(j), 0.003 * cos(j), rand(-0.039, -0.017))),
        ],
        lambda u: 0.0026 * (1 - 0.751 * u),
        torso,
        rng.choice([hemp, pale, bone]),
        5,
        4,
    )


def fold(t, v):
    a = tau * v
    r = 0.129 + 0.071 * t + 0.017 * sin(9 * t - 3 * a) + 0.007 * cos(3 * a + 17 * t)
    return head + V(
        (
            r * sin(a),
            -(r + 0.006) * cos(a) - 0.012,
            -0.126 - 0.133 * t - 0.032 * cos(a) + 0.023 * sin(a * 2 + t * 2),
        )
    )


grid(39, 94, lambda t, v: (fold(t, v), torso, (v * 2, 0.61 * t)), flax)
for t in (0.033, 0.337, 0.644, 0.957):
    tube(lambda v: fold(t, v), 0.0047, torso, thread, 67, 7)


# A looped swath with embroidered shoots, hanging over his right elbow.
def woven(t, v):
    return V(
        (
            -0.272 - 0.069 * t + 0.165 * (v - 0.5),
            -0.072 - 0.278 * t**0.654 - 0.011 * cos(11 * v + t),
            1.675 - 0.327 * t + 0.027 * cos(4 * v),
        )
    )


def ww(t):
    return mix("Chest", "Tippet", ease((t - 0.348) * 1.63))


grid(32, 34, lambda t, v: (woven(t, v), ww(t), (v * 0.57, t)), flax)
for u in [0, 1]:
    tube(lambda t: woven(t, u), 0.0029, ww, hemp, 28)
for i in range(23):
    p = woven(1, i / 23)
    arc(
        [p, p + rand(0.012, 0.047) * (-Z) + rand(-0.008, 0.004) * X],
        0.0019,
        ww(1),
        pale,
        3,
        4,
    )


def twig(fn, w, scale=1):
    tube(lambda t: fn(t, 0.5), 0.0024 * scale, w, umberthread, 24, 5)
    for j in range(8):
        h = 0.099 + 0.094 * j
        direction = 1 if j % 2 else -1
        u = rand(0.14, 0.33) * direction
        tube(
            lambda t: fn(h + 0.103 * t, 0.5 + u * t),
            lambda t: scale * 0.0021 * (1 - 0.62 * t),
            w(h) if callable(w) else w,
            umberthread,
            7,
            5,
        )
        tube(
            lambda t: fn(h + 0.088 + 0.079 * t, 0.5 + u * (0.863 + 0.26 * t)),
            lambda t: scale * 0.0056 * sin(t * pi),
            w(h) if callable(w) else w,
            hemp if j % 3 else brass,
            8,
            6,
        )
    bead(fn(1, 0.5), 0.0047 * scale, w(1) if callable(w) else w, brass)


twig(
    lambda t, v: woven(0.933 - 0.502 * t, v) + 0.004 * F,
    lambda t: ww(0.933 - 0.502 * t),
)
# A second sprig below the scarf on the reverse.
twig(lambda t, v: wrap(0.884 - 0.526 * t, 0.5 + 0.062 * (v - 0.5)) + 0.005 * Y, torso)
for s in sides:
    # Hand-whipped lining where the coat opens over his trousers.
    for i in range(4):
        d = 0.031 + 0.073 * i

        def sprig_at(t, v):
            return (
                robe(d + 0.049 * t, (0 if s > 0 else 1) + s * 0.038 * v)
                + 0.011 * F
                + 0.006 * s * X
            )

        twig(sprig_at, lambda t: rw(d + 0.049 * t, 0 if s > 0 else 1), 0.62)
for i in [0.017, 0.043]:
    tube(lambda v: jerkin(i, tau * v, 0.004), 0.0033, lambda t: jw(i), hemp, 84)
stitch(lambda v: jerkin(0.026, tau * v, 0.008), jw(0.026), pale, 117)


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

    grid(
        38,
        27,
        lambda u, v: (
            point(u, v),
            weights(u),
            (v, u * 2) if upper.startswith("Thigh") else patch(u, v),
        ),
        drill if upper.startswith("Thigh") else panel,
    )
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
        lambda u, v: uv(99 + 22 * sin(tau * v), 429 + 76 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.68]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), tar, 32)

    # Worn pilgrim gaiters, tongue and buckles. The straps follow the
    # shin during flexion and remain below the two liturgical knee bands.
    def outer(t, v, a=a, k=k, h=h):
        u = 0.647 + 0.347 * t + 0.014 * sin(tau * v) * (1 - t)
        p = leg(u, v)
        d = (p - path([a, k, h], u)).normalized()
        return p + d * (0.007 + 0.003 * cos(29 * t + v * 7))

    grid(
        18,
        32,
        lambda t, v: (outer(t, v), lw(0.647 + 0.347 * t), (v, 0.67 * t)),
        calfskin,
    )
    for t in [0.022, 0.087, 0.544, 0.844]:
        tube(lambda v: outer(t, v), 0.0052, lw(0.647 + 0.347 * t), leather, 28, 5)
    for i in [0.19, 0.68]:

        def strap(t, v):
            u = i + 0.104 * (t - 0.5)
            p = outer(u, v)
            d = (p - path([a, k, h], 0.647 + 0.347 * u)).normalized()
            return p + 0.006 * d

        w = lw(0.647 + 0.347 * i)
        grid(4, 33, lambda t, v: (strap(t, v), w, (t, v)), tar)
        p = strap(0.5, 0.5) + 0.006 * F
        ring(p, X * 0.019, Z * 0.015, 0.003, w, brass, 17, 5)
        arc([p + 0.021 * X, p - 0.003 * X + 0.004 * F], 0.0021, w, brass, 4, 4)
        for j in sides:
            arc(
                [p - 0.011 * Z, p + 0.012 * Z * j + 0.011 * X * j, p + 0.022 * Z * j],
                0.002,
                w,
                hemp,
                6,
                4,
            )
            bead(strap(0.5, 0.5 + j * 0.078), 0.004, w, brass)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.55 * t * t
        return h + V(
            (
                0.085 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, (v, u * 0.5)),
        calfskin,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (189, 615))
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
        [0.096, 0.122, 0.106, 0.095, 0.099, 0.087, 0.091, 0.087, 0.044],
        lambda u, v: uv(
            47 + 25 * sin(tau * v),
            401 + 93 * u,
        ),
    )
    textile(a, 0.113 * X, 0.121 * Y, 0.081 * Z, group(upper), (65, 421))
    for i in [0.223, 0.314, 0.637, 0.728, 0.806, 0.868]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(46, 423 if i < 0.55 else 499, 14, 17),
        )
    # Gather the linen tightly at the cuff and lace the low boot.
    for j in [0.828, 0.883, 0.936]:
        tube(
            lambda v: sleeve(j + 0.012 * sin(v * tau), v),
            0.0092,
            sw(j),
            panel,
            34,
            6,
            sampled(21, 416, 24, 52),
        )
    for i in range(19):
        p = sleeve(0.94, i / 19)
        d = (h - k).normalized()
        arc(
            [p, p + d * 0.017, p + d * rand(0.021, 0.048) + 0.006 * sin(i) * X],
            lambda t: 0.0037 * (1 - 0.77 * t),
            sw(0.94),
            pale,
            4,
            4,
        )
    for i in range(3):
        t = 0.326 + 0.091 * i
        for j in sides:
            p = outer(t, 0.5 + 0.064 * j) + 0.004 * F
            q = outer(t + 0.089, 0.5 - 0.064 * j) + 0.004 * F
            bead(p, 0.005, lw(0.868), brass)
            arc(
                [p, outer(t + 0.048, 0.5) + 0.009 * F, q], 0.0033, lw(0.864), leather, 6
            )
    w = group(f"Hand.{s}")
    palm = h + V((0.012 * s, -0.057, -0.023))
    oval(palm, 0.044 * X, 0.077 * Y, 0.055 * Z, skin, w, 22, 16)
    oval(h, 0.043 * X, 0.043 * Y, 0.046 * Z, skin, w, 17, 11)
    # Cup each toe. The knuckles step down into the hollow of his palm.
    for j in range(4):
        q = palm + V((0.004 * s, -0.045, -0.002 - j * 0.017))
        tip = V(
            (
                (0.079 + 0.017 * j) * s,
                -0.521 + 0.017 * j,
                1.213 - j * 0.013 - (0.017 if s > 0 else 0),
            )
        )
        pts = [
            palm + 0.019 * s * X,
            q + 0.021 * X * s,
            q + V((-0.016 * s, -0.046, -0.019)),
            q.lerp(tip, 0.651) + 0.023 * F - 0.012 * Z,
            tip,
        ]
        arc(
            pts,
            lambda t: 0.0143 - 0.0043 * t + 0.0017 * cos(6 * pi * t),
            w,
            skin,
            21,
            9,
        )
        bead(tip, 0.0098, w, skin)
        oval(tip + 0.009 * F, 0.008 * X, 0.002 * F, 0.0058 * Z, blush, w, 11, 7)
        for u in [pts[2], pts[3]]:
            arc([u + 0.011 * F + 0.005 * Z * k for k in sides], 0.0007, w, blush, 3)
    q = palm + V((0.014 * s, -0.061, 0.034))
    tip = q + V((-0.051 * s, -0.058, 0.049))
    arc(
        [palm, q + 0.021 * X * s, q, q + V((-0.026 * s, -0.044, 0.031)), tip],
        lambda t: 0.021 - 0.008 * t,
        w,
        skin,
        18,
        10,
    )
    bead(tip, 0.0127, w, skin)
    oval(tip + 0.011 * F, 0.009 * X, 0.003 * F, 0.009 * Z, blush, w, 11, 7)

# Unequal clogs: low ash shoe, worn through at the toe, and intact elm.
# Each is built from an internal footbed, outer sole, sides, and vamp.
inside = weave("Bark grain", (0.281, 0.175, 0.129))
chips = finish("Ash chips", (0.182, 0.102, 0.048))
woodgrain = weave("Ash grain", (0.338, 0.239, 0.177))
elmgrain = weave("Elm grain", (0.591, 0.431, 0.273))


def blank(s, u, v, d):
    length = 0.373 if s > 0 else 0.343
    w = 0.096 if s > 0 else 0.089
    angle = Q(X, -0.266) @ Q(Y, -s * 0.081)
    span = (
        w
        * (0.948 + 0.052 * cos(6 * u) - 0.183 * u**3)
        * max(0.003, 1 - (2 * u - 1) ** 8) ** 0.5
    )
    return clogs[s][0] + angle @ V((span * (2 * v - 1), -d, (u - 0.5) * length))


for s in sides:
    c, name = clogs[s]
    w = group(name)
    m = woodgrain if s < 0 else elmgrain

    def bed(u, v):
        return blank(
            s,
            u,
            v,
            -0.011 + 0.009 * cos(6 * u) + 0.011 * cos(6 * v) + 0.004 * cos(17 * v + u),
        )

    grid(42, 27, lambda u, v: (bed(u, v), w, (v * 0.63, u)), inside)
    for k in [0.041, 0.087]:
        tube(
            lambda t: bed(0.599 + (0.376 - k * 0.34) * t, k) + 0.002 * F,
            0.0038,
            w,
            leather,
            17,
        )
        tube(
            lambda t: bed(0.599 + (0.376 - k * 0.34) * t, 1 - k) + 0.002 * F,
            0.0038,
            w,
            leather,
            17,
        )
    grid(
        42,
        27,
        lambda u, v: (
            blank(s, u, v, -0.042 + 0.012 * cos(8 * u)),
            w,
            (u * 1.4, v * 0.6),
        ),
        m,
        True,
    )

    def height(u):
        return 0.011 + 0.036 * ease((u - 0.61) * 5) + 0.008 * cos(6 * u)

    for side in [0, 1]:

        def rim(u, t):
            return blank(
                s, u, side, (-0.042 + 0.012 * cos(8 * u)) * (1 - t) + height(u) * t
            )

        grid(55, 7, lambda u, t: (rim(u, t), w, (u * 1.3, t * 0.153)), m, side == 0)
        tube(lambda u: rim(u, 1), 0.0046, w, chips if s < 0 else hemp, 51)
        tube(lambda u: rim(u, 0), 0.0048, w, leather, 51)
        tube(lambda u: rim(u, 0.164), 0.002, w, hemp, 51)

    def vamp(t, v):
        u = t * (0.57 + 0.037 * sin(v * pi))
        return blank(
            s,
            u,
            v,
            height(u)
            + 0.086 * (max(0, sin(pi * v)) ** 0.594) * ease(t * 6)
            + 0.0014 * cos(21 * v + t),
        )

    start = len(mesh.faces)
    grid(54, 58, lambda t, v: (vamp(t, v), w, (0.69 * v, t * 1.1)), m)
    if s < 0:
        # Remove the broken patch and line its rim with irregular splinters.
        for i in range(53, -1, -1):
            for j in range(57, -1, -1):
                x, y = ((j + 0.5) / 58 - 0.501) / 0.203, (
                    (i + 0.5) / 54 - 0.289
                ) / 0.148
                if x * x + y * y < 1 + 0.072 * sin(15 * i + 17 * j):
                    k = start + 58 * i + j
                    del mesh.faces[k]
                    del mesh.indices[k]

        def hole(a):
            return vamp(0.289 + 0.148 * cos(tau * a), 0.501 + 0.203 * sin(tau * a))

        tube(hole, lambda a: 0.0041 + 0.0015 * sin(113 * a), w, leather, 53)
        for i in range(29):
            a = i / 29
            p = hole(a)
            q = vamp(0.289 + 0.113 * cos(tau * a), 0.501 + 0.165 * sin(tau * a))
            arc(
                [p + 0.004 * F, p.lerp(q, 0.49), q + rand(0.002, 0.011) * Y],
                lambda t: 0.0033 * (1 - 0.767 * t),
                w,
                rng.choice([wood, wood, hemp, chips]),
                6,
                5,
            )
        for i in range(7):
            a = i / 7
            p = hole(a)
            tube(
                lambda u: vamp(
                    0.289 + (0.148 + 0.086 * u) * cos(tau * a),
                    0.501 + (0.203 + 0.081 * u) * sin(tau * a) + 0.006 * sin(14 * u),
                )
                + 0.0017 * F,
                lambda t: 0.00182 * (1 - 0.924 * t),
                w,
                wood,
                9,
                4,
            )
        for j in range(17):
            p = hole(j / 17)
            arc(
                [p, p + rand(0.003, 0.013) * Y + rand(-0.005, 0.006) * X],
                lambda t: 0.003 * (1 - 0.901 * t),
                w,
                chips,
                4,
                4,
            )
    tube(lambda v: vamp(1, v), 0.004, w, hemp, 36)
    stitch(lambda v: vamp(0.96, v) + 0.003 * F, w, pale if s < 0 else chips, 18, 0.0016)
    if s > 0:
        twig(lambda t, v: vamp(0.201 + 0.675 * t, v) + 0.003 * F, w, 0.73)
        for k in [-1, 1]:
            twig(
                lambda t, v: vamp(
                    0.239 + 0.377 * t, 0.5 + k * (0.17 + 0.096 * t) + (v - 0.5) * 0.37
                )
                + 0.003 * F,
                w,
                0.54,
            )
    else:
        arc(
            [vamp(0.472, 0.5) + 0.004 * F, vamp(0.831, 0.5) + 0.004 * F],
            0.0017,
            w,
            pale,
            14,
            5,
        )
        for j in range(5):
            a = 0.511 + j * 0.056
            arc(
                [
                    vamp(a, 0.5) + 0.004 * F,
                    vamp(a + 0.086, 0.5 + 0.098 * (-1) ** j) + 0.004 * F,
                ],
                0.0013,
                w,
                pale,
                6,
            )
    # Bare shoots emerge from the hollows only while he takes attendance.
    p = c + V((0, -0.031, 0.038))
    w = group(f"Sprig.{s}")

    def stem(t):
        return p + V(
            (
                0.166 * s * t + 0.023 * s * sin(t * 5),
                -0.159 * t + 0.022 * sin(6 * t),
                0.412 * t,
            )
        )

    tube(stem, lambda t: 0.0096 * (1 - 0.8 * t), w, hemp, 24, 7)
    for i in range(7):
        a = 0.218 + i * 0.088
        start = stem(a)
        d = (-1) ** i
        stop = start + V((0.101 * d, -0.042, 0.107 + rand(-0.021, 0.023)))
        arc(
            [start, start.lerp(stop, 0.47) + 0.011 * X * d, stop],
            lambda t: 0.0047 * (1 - 0.59 * t),
            w,
            hemp,
            10,
        )
        oval(stop, 0.0088 * X, 0.0076 * Y, 0.016 * Z, luminous, w, 10, 7)
        oval(
            stop + V((-0.021 * d, 0, -0.013)),
            0.016 * X,
            0.006 * Y,
            0.009 * Z,
            brass,
            w,
            11,
            6,
        )
mesh.finish("Shoes from the unclaimed cart")
counts = dict(Idle=117, Move=48, Attack=88, Hit=25, Victory=106, Yield=86)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    step = float(name == "Move")
    lift = cue(1, 17, 22, 39)
    open_pair = cue(9, 28, 38, 47)
    offer = cue(29, 43, 43.01, 65)
    after = cue(44, 55, 61, 88)
    hit = beat("Hit", 0, 0.193, 0.267, 0.704)
    back = beat("Hit", 0.249, 0.544, 0.691, 1)
    salute = beat("Victory", 0.036, 0.34, 0.595, 0.951)
    lower = beat("Victory", 0.317, 0.596, 0.687, 0.926)
    kneel = beat("Yield", 0.046, 0.844)
    bow = beat("Yield", 0.291, 0.969)
    breath = sin(p)
    offset = V(
        (
            0.013 * breath
            + 0.047 * step * cos(p)
            - 0.056 * lift
            + 0.025 * offer
            + 0.068 * hit,
            -0.009 * breath + 0.059 * lift - 0.119 * offer + 0.077 * hit,
            -0.015
            - 0.009 * breath
            - 0.046 * step
            - 0.021 * step * cos(p * 2)
            - 0.071 * open_pair
            - 0.029 * offer
            - 0.068 * back
            - 0.189 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.174 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 2.06)))
    turn = Q(
        Z,
        0.034 * breath
        + 0.138 * step * sin(p)
        + 0.221 * lift
        - 0.117 * offer
        + 0.231 * hit
        - 0.139 * lower,
    ) @ Q(
        X,
        0.016 * breath
        + 0.071 * step
        - 0.149 * lift
        + 0.201 * offer
        - 0.245 * hit
        + 0.157 * back
        - 0.118 * salute
        + 0.308 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.036
            - 0.087 * breath
            - 0.344 * lift
            + 0.302 * open_pair
            - 0.07 * offer
            - 0.107 * after
            - 0.23 * salute
            + 0.413 * lower
            - 0.221 * hit,
        )
        @ Q(
            X,
            -0.024
            + 0.041 * sin(2 * p)
            + 0.236 * lift
            - 0.198 * offer
            + 0.117 * after
            + 0.211 * back
            - 0.194 * salute
            + 0.397 * bow,
        ),
    )
    key(
        "Queue",
        Q(X, 0.092 * breath + 0.223 * step - 0.295 * offer + 0.273 * hit - 0.172 * bow)
        @ Q(Y, 0.083 * sin(2 * p) + 0.191 * after - 0.227 * lower),
    )
    key(
        "Tippet",
        Q(X, -0.127 - 0.172 * step - 0.211 * lift + 0.117 * offer - 0.347 * kneel)
        @ Q(Y, 0.089 * breath + 0.171 * hit - 0.197 * salute),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Fringe.{s}",
            Q(
                X,
                0.029 * breath
                + 0.134 * step
                + 0.144 * open_pair
                - 0.197 * offer
                + 0.251 * hit
                - 0.152 * salute,
            )
            @ Q(Y, -s * (0.043 * breath + 0.078 * after + 0.119 * bow)),
        )
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.053
                    + 0.024 * sin(p + s)
                    + 0.132 * step
                    + 0.279 * kneel
                    + 0.072 * hit
                    + 0.163 * open_pair
                    + 0.062 * back
                    + 0.178 * offer
                ),
            )
            @ Q(X, -0.035 + 0.044 * cos(2 * p + s) - 0.137 * step - 0.076 * offer),
        )
        start = chest + turn @ (a - chest)
        raise_high = lift * (1 if s < 0 else 0.456) + salute * (0.67 if s < 0 else 1)
        move = V(
            (
                s
                * (
                    0.023
                    + 0.017 * breath
                    + 0.067 * step
                    + 0.234 * open_pair
                    + 0.071 * offer
                    + 0.061 * hit
                    + 0.087 * salute
                    + 0.049 * kneel
                ),
                -0.013 * breath
                + 0.056 * step * s * cos(p)
                - 0.093 * raise_high
                + 0.061 * open_pair
                - 0.285 * offer
                - 0.036 * after
                - 0.098 * back
                - 0.176 * kneel,
                0.013 * breath
                + 0.039 * step * s * sin(p)
                + 0.19 * raise_high
                - 0.092 * open_pair
                + 0.105 * offer
                + 0.021 * after
                + 0.063 * hit
                - 0.071 * back
                - 0.133 * lower
                - 0.238 * kneel,
            )
        )
        rotation = Q(
            Y,
            s
            * (
                0.017 * breath
                + 0.132 * open_pair
                - 0.039 * offer
                + 0.138 * raise_high
                + 0.047 * step
            ),
        ) @ Q(
            X,
            -0.043 * breath
            - 0.193 * raise_high
            + 0.179 * offer
            - 0.139 * hit
            - 0.071 * bow,
        )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.86 + Y * 0.063 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        key(clogs[s][1], Q())
        sprig = f"Sprig.{s}"
        key(
            sprig,
            Q(Y, s * (0.057 * breath + 0.16 * lift + 0.192 * offer + 0.202 * salute))
            @ Q(X, 0.069 * sin(3 * p) + 0.081 * step - 0.096 * after),
        )
        spread = (
            0.0001 + cue(21 + (s + 1) * 2, 41 + (s + 1) * 0.5, 55, 74) + 0.779 * salute
        )
        b = rig.pose.bones[sprig]
        b.scale = V((spread, spread, spread))
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
