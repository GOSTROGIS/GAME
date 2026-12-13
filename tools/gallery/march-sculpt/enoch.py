"""Enoch Vale • The Last Lamplighter. Blender 4.3 -- model.glb."""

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
    "Enoch Vale", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(701)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.876))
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
    shoulder = V((s * 0.237, 0, 1.656))
    elbow = V((s * 0.366, -0.031, 1.299))
    wrist = V((-0.445, -0.354, 1.426)) if s < 0 else V((0.447, -0.192, 1.057))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
bag = V((0.228, -0.221, 1.218))
joint("Satchel", bag, bag - 0.21 * Z, "Root")
rail = arms[-1][2] + 0.087 * F
bail = arms[1][2] + 0.086 * F - 0.017 * Z
lamp = bail - 0.322 * Z
joint("Ladder", rail, rail + 0.297 * Z, "Hand.-1")
joint("Lantern", bail, bail - 0.244 * Z, "Hand.1")
for i in range(6):
    a = lamp + V((-0.068 + 0.027 * i, 0.003, -0.137))
    joint(f"Oracle.{i}", a, a + 0.154 * Z, "Lantern")
    a = lamp + V((0, -0.087, 0.104 - 0.041 * i))
    joint(f"Shutter.{i}", a, a + 0.034 * F, "Lantern")

mesh.sculpt()
panel = mesh.front = paint(
    "Street light",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/remaining-hands/enoch-last-lamplighter-v1.png",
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
eye = finish("Flint grey", (0.054, 0.108, 0.119), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.049, 0.028, 0.016))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.285, 0.177, 0.085), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 635, 1 - y / 953)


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


skin = finish("Windburn", (0.237, 0.146, 0.096))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.038, 0.029, 0.021))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Button thread", (0.192, 0.138, 0.096), 0.18, 0.5)
sclera = finish("Ivory", (0.213, 0.192, 0.155))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000509


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 112, -98, 112),
    (-207, 148, -67, 149),
    (-173, 159, -39, 175),
    (-121, 162, -18, 195),
    (-79, 179, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 182, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the keeper’s square jaw and furrowed brow.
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
    f = -32 * g(x - 113, z + 62, 56, 42) + 25 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        28 * g(x, z - 16, 22, 69)
        + 49 * g(x, z + 38, 27, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 81, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 5.3 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.1 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Enoch. Fine pores and liver spots wrap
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


tone = np.random.default_rng(4092).normal(0.87, 0.065, (D, W))
tone -= 0.27 * dapple(68, -218, 136, 60) + 0.19 * dapple(22, -142, 58, 18)
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.507 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.083
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(314):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.62, 0.484, 0.401]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Lamplight", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Enoch • weathered cheeks", width=W, height=D)
im.pixels.foreach_set(pix.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])


def skull(u, v):
    z = u * 564 - 281
    a = tau * v - 0.68 * sin(tau * v)
    w, y, d = section(z)
    # Keep the nape and crown inside the cap even at its lowest rear panel.
    fit = ease((z - 74) / 101)
    w *= 1 - 0.11 * fit
    d *= 1 - 0.18 * fit
    z -= 61 * ease((z - 68) / 210)
    x = w * sin(a)
    return pt(
        x,
        y
        - d * cos(a) * max(0.00001, abs(cos(a))) ** (-0.214)
        + feature(x, z) * ease((cos(a) - 0.18) / 0.58),
        z,
    )


grid(138, 146, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.181 * Z, 0.076 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 6 * u + sin(pi * u) * (-13 + 32 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.494 + s * 0.035, 0.565)
    for r, d, m in [(0.0083, 0.0017, eye), (0.0047, 0.0028, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00176, H, pearl)
    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0026 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F, 0.0015 if k else 0.0007, H, fold, 25
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 24 + 19 * sin(i * pi / 23) + s * 4 + rand(-8, 6)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00255 * (1.1 - t),
            H,
            rng.choice([wood, hair, sable]),
            5,
            4,
        )
    tube(
        lambda t: facepos(s * (36 + 88 * t), 4 + 21 * sin(pi * t), 1.6),
        lambda t: 0.0012 * sin(pi * t),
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
    oval(facepos(s * 27, -104, 3), 0.0054 * X, 0.0025 * F, 0.0026 * Z, umber, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    oval(ear + s * 0.020 * X, 0.002 * X, 0.009 * Y, 0.018 * Z, blush, H)


def mouth(u, v, k):
    x = 157 * (u - 0.5)
    z = (
        -168
        - 9 * abs(2 * u - 1) ** 2
        + ((6 if k else -8) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (5.8 + 3.5 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.158, 0.047, 0.027), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.492, 0.365, 0.297]) + grad * np.array(
    [-0.094, -0.102, -0.085]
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
tar = finish("Soot black", (0.016, 0.014, 0.013), 0.33, 0.5)
ash = finish("Stubble", (0.082, 0.061, 0.047))
hemp = finish("Waxed cotton", (0.157, 0.111, 0.078))
for i in range(792):
    z = rand(-265, -120)
    x = rand(-0.903, 0.903) * section(z)[0]
    if z > -188 and (abs(x) < 78 and -190 < z < -147 or abs(x) > 72 and z > -145):
        continue
    a = facepos(x, z, 1.4)
    tube(
        lambda t: a + t * V((-0.001 * x / 100, -0.0008, -0.0027)),
        lambda t: 0.00072 * (1 - 0.74 * t),
        H,
        rng.choice([hair, ash, whisker]),
        2,
        3,
    )
# Swept curls underneath the cap, with salt at the temples.
for i in range(116):
    a = 1.124 + i / 115 * (tau - 2.248)
    length = rand(0.082, 0.127)

    def curl(t):
        b = a + 0.053 * sin(6 * t + i) + 0.092 * t
        return head + V(
            (
                (0.094 + 0.009 * sin(t * pi)) * sin(b),
                -0.115 * cos(b) + 0.009 * t,
                0.058 - length * t + 0.004 * cos(i),
            )
        )

    tube(curl, lambda t: 0.009 * (1 - 0.8 * t**3), H, hair, 12, 6)
    tube(
        lambda t: curl(t) + 0.007 * V((sin(a), -cos(a), 0)),
        lambda t: 0.0016 * (1 - t * t),
        H,
        whisker if i % 8 == 1 else ash,
        10,
        4,
    )


def crown(t, v):
    a = tau * v
    w, d, h = profile(
        [
            (0.101, 0.121, 0.026),
            (0.103, 0.123, 0.048),
            (0.113, 0.139, 0.051),
            (0.121, 0.142, 0.076),
            (0.106, 0.121, 0.107),
            (0.081, 0.092, 0.128),
            (0.033, 0.045, 0.137),
            (0.001, 0.001, 0.141),
        ],
        t,
    )
    return head + V(
        (
            w * sin(a) - 0.016 * t,
            -d * cos(a) - 0.008 * t,
            h + 0.012 * cos(a) + 0.004 * sin(8 * a + 3 * t) * (1 - t),
        )
    )


grid(
    37,
    86,
    lambda t, v: (crown(t, v), H, uv(307 + 19 * sin(v * tau), 130 - 32 * t)),
    panel,
)
for t in [0, 0.16, 0.26]:
    tube(lambda v: crown(t, v), 0.0031, H, tar, 82)
for i in range(8):
    tube(lambda t: crown(0.21 + 0.78 * t, i / 8) + 0.001 * Z, 0.0015, H, ash, 22)


def brim(t, v):
    a = 1.338 * (2 * v - 1)
    return head + V(
        (
            (0.107 + 0.004 * t) * sin(a),
            -(0.117 + 0.049 * t) * cos(a),
            0.054 - 0.012 * t - 0.026 * sin(a) ** 2,
        )
    )


grid(10, 54, lambda t, v: (brim(t, v), H, uv(291 + 41 * v, 119 - 9 * t)), panel)
tube(lambda v: brim(1, v), 0.0033, H, tar, 54)
stitch(lambda v: brim(0.87, v) + 0.001 * Z, H, hemp, 45)
for s in sides:
    bead(brim(0.12, 0.5 + 0.486 * s), 0.006, H, brass)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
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
        uv(315 + 26 * sin(tau * v), 468 - 173 * u),
    ),
    panel,
)
for j in range(7):
    t = 0.176 + j * 0.091
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)
for j in range(3):
    tube(
        lambda t: jerkin(0.933 + 0.032 * j, t * tau, 0.017),
        0.022,
        torso,
        panel,
        54,
        9,
        sampled(302, 214, 26, 49),
    )


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(268 + 21 * t, 404 + 14 * v)),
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


# Two weatherproof tails sewn together across the back.
def tails(t, v):
    a = 0.24 + (tau - 0.48) * v
    r = 0.251 + 0.111 * (1 - t) ** 2 + 0.011 * sin(a * 19 + 3 * t)
    return V(
        (
            r * sin(a),
            -(r - 0.022) * cos(a) - 0.01,
            0.625 + 0.631 * t + 0.034 * sin(4 * a) * (1 - t),
        )
    )


def tw(t, v):
    return mix(
        "Root",
        "Tail." + str(-1 if v > 0.5 else 1),
        ease((1 - t) * 2) * ease(abs(v - 0.5) * 10),
    )


grid(
    30,
    94,
    lambda t, v: (tails(t, v), tw(t, v), uv(347 + 18 * sin(v * 23), 598 - 169 * t)),
    panel,
)
for v in [0, 1]:
    tube(lambda t: tails(t, v), 0.006, lambda t: tw(t, v), leather, 33)
tube(lambda t: tails(0, t), 0.005, lambda v: tw(0, v), tar, 99)


# Short rain cape and gathered scarf.
def mantle(t, v):
    a = 0.44 + (tau - 0.88) * v
    r = 0.125 + 0.293 * sin(t * 1.55) ** 0.75 + 0.014 * sin(17 * a + t)
    return V(
        (
            r * sin(a),
            -(0.125 + 0.143 * t) * cos(a) - 0.014,
            1.754 - 0.232 * t**1.8 + 0.014 * cos(7 * a),
        )
    )


grid(
    24,
    92,
    lambda t, v: (mantle(t, v), torso, uv(406 + 21 * sin(14 * v), 238 + 76 * t)),
    panel,
)
tube(lambda v: mantle(1, v), 0.005, torso, leather, 104)
stitch(lambda v: mantle(0.965, v) + 0.005 * Z, torso, hemp, 112)
for j in range(4):
    tube(
        lambda t: V(
            (
                0.103 * sin(t * tau),
                -0.113 * cos(t * tau) - 0.026,
                1.681 + 0.022 * j - 0.034 * cos(t * tau) + 0.012 * sin(3 * t * tau + j),
            )
        ),
        0.022,
        torso,
        panel,
        52,
        9,
        sampled(303, 229, 22, 21),
    )
for s in sides:
    arc(
        [
            V((0.038 * s, -0.229, 1.522)),
            V((0.119 * s, -0.17, 1.723)),
            V((0.139 * s, -0.054, 1.789)),
            V((0.092 * s, 0.099, 1.764)),
            V((0, 0.115, 1.769)),
        ],
        0.034,
        torso,
        panel,
        29,
        11,
        sampled(352, 242, 23, 57),
    )


def belt(t, d):
    return V((0.26 * sin(tau * t), -0.244 * cos(tau * t) - 0.019, 1.232 + d))


leather_band(belt, lambda t: waist, 0.072)
buckle(belt(0.984, 0), 0.01, waist, 0.036)


def strap(t, d):
    return path(
        [
            bag + V((-0.024, -0.037, 0)),
            V((0.01, -0.261, 1.458)),
            V((-0.161, -0.206, 1.692)),
            V((-0.173, 0.021, 1.765)),
            V((-0.143, 0.221, 1.627)),
            V((0.161, 0.185, 1.239)),
        ],
        t,
    ) + d * (X + 0.47 * Z)


leather_band(strap, lambda t: mix("Root", "Chest", ease(min(t, 1 - t) * 7)), 0.063)
buckle(strap(0.26, 0) + 0.006 * F, -0.55, torso, 0.032)
w = group("Satchel")
textile(bag - 0.107 * Z, 0.103 * X, 0.063 * Y, 0.156 * Z, w, (384, 453))
textile(bag - 0.067 * Z + 0.049 * F, 0.096 * X, 0.022 * Y, 0.078 * Z, w, (379, 436))
for i in range(7):
    bead(bag + V(((i - 3) * 0.019, -0.067, -0.088)), 0.005, w, brass)
arc([bag + 0.088 * F + 0.031 * Z, bag + 0.088 * F - 0.227 * Z], 0.009, w, brass)
# The seven lights of his round on the back seam, with one unpolished stud.
for j in range(7):
    v = 0.5 + (j - 3) * 0.014
    c = mantle(0.887, v) + 0.007 * Y
    bead(c, 0.007, torso, brass if j < 6 else tar)
tube(lambda v: mantle(0.931, 0.44 + 0.12 * v) + 0.004 * Y, 0.002, torso, hemp, 25)
for j in range(3):
    t = 0.267 + j * 0.143
    for side in sides:
        bead(jerkin(t, 0.398 * side, 0.009), 0.011, jw(t), brass)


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
        lambda u, v: uv(385 + 14 * sin(tau * v), 527 + 276 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(390 + 15 * sin(tau * v), 882 - u * 53)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (387, 840))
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
        [0.098, 0.104, 0.106, 0.095, 0.099, 0.087, 0.091, 0.087, 0.044],
        lambda u, v: uv(
            453 + 16 * sin(tau * v),
            327 + 132 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (441, 327))
    for i in [0.223, 0.314, 0.637, 0.728, 0.806, 0.868]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(441, 329 if i < 0.55 else 421, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)
    w = group(f"Hand.{s}")
    c = rail if s < 0 else bail
    lateral = Z if s < 0 else X
    back = -X if s < 0 else Z
    oval(h + 0.046 * F + 0.014 * back, 0.052 * X, 0.069 * Y, 0.052 * Z, skin, w)
    for j in range(4):
        q = c + (j - 1.5) * 0.025 * lateral
        pts = [
            q - 0.036 * F + 0.028 * back,
            q + 0.012 * F + 0.036 * back,
            q + 0.038 * F + 0.017 * back,
            q + 0.032 * F - 0.018 * back,
            q + 0.007 * F - 0.031 * back,
        ]
        arc(pts, lambda t: 0.0145 - 0.004 * t, w, skin, 15, 9)
        oval(pts[2] + 0.009 * F, 0.007 * lateral, 0.003 * F, 0.008 * back, blush, w)
        arc(
            [
                pts[2] - 0.009 * lateral + 0.012 * F,
                pts[2] + 0.009 * lateral + 0.012 * F,
            ],
            0.0009,
            w,
            blush,
        )
    arc(
        [
            c - 0.061 * F + 0.031 * lateral,
            c - 0.039 * F + 0.057 * lateral,
            c + 0.014 * F + 0.053 * lateral + 0.022 * back,
        ],
        0.016,
        w,
        skin,
    )

# Ladder, brass ferrules and hook.
w = group("Ladder")
up = (Z - 0.103 * X).normalized()
across = V((-0.159, 0.043, -0.0164))
for i in [0, 1]:
    c = rail + i * across
    arc(
        [c - 1.292 * up, c + 0.723 * up],
        0.021,
        w,
        panel,
        36,
        14,
        sampled(154, 335, 11, 53),
    )
    for z in [-1.278, -0.94, -0.331, 0.262, 0.681]:
        arc([c + (z - 0.013) * up, c + (z + 0.013) * up], 0.024, w, brass, 4, 14)
        bead(c + z * up + 0.023 * F, 0.005, w, tar)
    for z in [-1.292, 0.723]:
        bead(c + z * up, 0.022, w, tar)
for j in range(10):
    c = rail + (-1.199 + j * 0.185) * up
    arc([c, c + across], 0.012, w, wood, 5, 10)
    for i in [0, 1]:
        bead(c + across * i + 0.019 * F, 0.004, w, brass)
c = rail + across + 0.722 * up
arc(
    [c, c + 0.044 * Z, c + 0.064 * Z + 0.036 * X, c + 0.036 * Z + 0.068 * X],
    0.014,
    w,
    brass,
)
# Open hanging bail, bevelled frame, ventilated crown, slats and six fingers.
w = group("Lantern")
steel = finish("Charred tin", (0.035, 0.031, 0.026), 0.61, 0.46)
ember = finish("Synod glow", (0.96, 0.52, 0.204), glow=0.92)
tube(
    lambda t: bail + 0.109 * sin(pi * (t - 0.5)) * X + 0.142 * (sin(pi * t) - 1) * Z,
    0.008,
    w,
    steel,
    36,
    9,
)
for z in [-0.142, -0.129, 0.139, 0.151]:
    for i in range(4):
        q = Q(Z, i * pi / 2)
        arc(
            [lamp + q @ V((s * 0.108, -0.101, z)) for s in sides], 0.011, w, steel, 6, 6
        )
        if z == 0.139:
            arc(
                [lamp + q @ V((0.095, -0.095, k * 0.137)) for k in sides],
                0.012,
                w,
                steel,
            )
            arc(
                [
                    lamp + q @ V((0.094, -0.094, 0.143)),
                    lamp + q @ V((0.041, -0.041, 0.178)),
                ],
                0.008,
                w,
                brass,
            )
for i in range(1, 4):
    q = Q(Z, i * pi / 2)
    for j in range(10):
        arc(
            [lamp + q @ V((s * 0.089, -0.096, 0.118 - 0.026 * j)) for s in sides],
            0.014,
            w,
            steel,
            5,
            6,
        )
for z, r in [(0.151, 0.091), (0.169, 0.065), (0.192, 0.046), (0.211, 0.034)]:
    ring(lamp + z * Z, r * X, r * Y, 0.013, w, steel)
for i in range(6):
    c = lamp + V((-0.068 + 0.027 * i, 0.003, -0.137))
    arc(
        [
            c,
            c + 0.094 * Z + 0.039 * F,
            c + (0.183 + 0.024 * sin(i)) * Z + 0.042 * F,
            c + (0.243 - 0.015 * abs(i - 2)) * Z + 0.019 * F,
        ],
        0.010,
        group(f"Oracle.{i}"),
        ember,
        15,
        8,
    )
    c = lamp + V((0, -0.087, 0.104 - 0.041 * i))
    grid(
        4,
        6,
        lambda t, v: (
            c + V(((v - 0.5) * 0.182, -0.023 * t, -0.032 * t)),
            group(f"Shutter.{i}"),
            (t, v),
        ),
        steel,
    )
    arc(
        [c - 0.032 * Z + 0.023 * F + s * 0.092 * X for s in sides],
        0.004,
        group(f"Shutter.{i}"),
        tar,
        4,
    )
mesh.finish("Seven lamps for six streets")
counts = dict(Idle=114, Move=44, Attack=80, Hit=24, Victory=104, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 80, b / 80, c / 80, d / 80)

    step = float(name == "Move")
    brace = cue(1, 15, 22, 41)
    raise_lamp = cue(13, 32, 33, 47)
    show = cue(29, 40, 40.01, 67)
    settle = cue(43, 61, 65, 80)
    hit = beat("Hit", 0, 0.264, 0.281, 0.814)
    back = beat("Hit", 0.291, 0.619, 0.64, 1)
    salute = beat("Victory", 0.035, 0.387, 0.623, 0.943)
    search = beat("Victory", 0.303, 0.523, 0.725, 0.98)
    kneel = beat("Yield", 0.038, 0.894)
    bow = beat("Yield", 0.31, 0.96)
    breath = sin(p)
    offset = V(
        (
            0.01 * breath
            + 0.044 * step * cos(p)
            - 0.073 * brace
            + 0.047 * show
            - 0.083 * hit,
            -0.012 * breath + 0.053 * brace - 0.128 * show + 0.071 * hit,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.052 * show
            - 0.081 * hit
            - 0.179 * kneel,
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
        0.088 * breath
        + 0.126 * step * sin(p)
        + 0.317 * brace
        - 0.392 * show
        + 0.227 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * raise_lamp
        + 0.203 * show
        - 0.334 * hit
        + 0.163 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.191
            - 0.178 * breath
            - 0.233 * brace
            + 0.242 * show
            + 0.278 * raise_lamp
            - 0.531 * search
            + 0.195 * hit,
        )
        @ Q(
            X,
            -0.061
            + 0.054 * sin(p * 2)
            + 0.194 * brace
            - 0.135 * show
            + 0.219 * settle
            + 0.21 * back
            - 0.186 * salute
            + 0.429 * bow,
        ),
    )
    key(
        "Satchel",
        Q(X, -0.08 - 0.19 * step - 0.288 * show - 0.143 * hit - 0.23 * kneel)
        @ Q(Y, 0.081 * breath),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.037
                    + 0.034 * sin(p + s)
                    + 0.123 * step
                    + 0.16 * kneel
                    + 0.061 * hit
                ),
            )
            @ Q(X, -0.043 + 0.048 * cos(p + s) - 0.131 * step - 0.126 * show),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.031 * breath - 0.073 * brace - 0.113 * show - 0.102 * hit,
                    -0.086 * step * cos(p) - 0.151 * brace + 0.051 * show - 0.142 * bow,
                    0.018 * breath
                    + 0.112 * step
                    + 0.093 * raise_lamp
                    + 0.131 * hit
                    + 0.125 * kneel
                    + 0.043 * salute,
                )
            )
            rotation = Q(
                Y, 0.031 * breath - 0.143 * brace - 0.118 * hit - 0.102 * kneel
            ) @ Q(
                X,
                0.041 * cos(p)
                + 0.177 * step
                - 0.146 * show
                + 0.149 * salute
                + 0.32 * bow,
            )
        else:
            move = V(
                (
                    0.018 * breath
                    + 0.103 * raise_lamp
                    - 0.254 * show
                    - 0.079 * search
                    + 0.088 * hit
                    + 0.041 * kneel,
                    -0.058 * step * cos(p)
                    - 0.011 * breath
                    - 0.093 * raise_lamp
                    - 0.47 * show
                    - 0.159 * settle
                    - 0.22 * salute
                    - 0.223 * bow,
                    0.017 * breath
                    + 0.049 * step
                    + 0.197 * brace
                    + 0.341 * raise_lamp
                    + 0.511 * show
                    + 0.217 * settle
                    + 0.121 * hit
                    + 0.827 * salute
                    - 0.134 * kneel,
                )
            )
            rotation = Q(Y, 0.068 * breath - 0.094 * salute + 0.169 * hit) @ Q(
                X, 0.044 * step - 0.127 * raise_lamp + 0.065 * show + 0.174 * bow
            )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.76 + Y * 0.24 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key("Ladder", Q())
    key(
        "Lantern",
        Q(
            X,
            0.081 * sin(2 * p)
            + 0.283 * step * sin(p)
            - 0.195 * raise_lamp
            + 0.417 * show
            - 0.243 * settle
            + 0.414 * hit
            - 0.145 * back
            + 0.177 * salute,
        )
        @ Q(Z, 0.138 * breath + 0.199 * search),
    )
    for j in range(6):
        press = (
            0.065 * (1 + sin(p * 2 + j * 0.91))
            + 0.69 * cue(24 + j, 40, 44 + j, 61 + j)
            + 0.523 * search
            + 0.271 * hit
        )
        key(
            f"Oracle.{j}",
            Q(X, 0.243 * press) @ Q(Y, 0.042 * cos(p + j) + 0.046 * press),
        )
        key(f"Shutter.{j}", Q(X, -1.671 * press - 0.353 * show))


bake(rig, tuple(counts.values()), pose)
