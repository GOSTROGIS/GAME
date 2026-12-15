"""Malda Knock • Bridal usher. Blender 4.3 -- model.glb."""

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
    "Malda Knock", bpy.data.armatures.new("The Pit of the Ninth Hour")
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
rng = random.Random(198433)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.043, 1.966))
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
    shoulder = V((s * 0.259, 0, 1.639))
    elbow = V((s * 0.351, -0.012, 1.296))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.533, -0.286, 1.619)) if s < 0 else V((0.472, -0.239, 1.43))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.059 * Z, f"Hand.{s}")
    joint(f"Veil.{s}", head + 0.102 * Y, head + 0.369 * Y - 1.055 * Z, "Chest")
    joint(f"Train.{s}", arms[s][1], arms[s][1] - 0.378 * Z, f"Arm.{s}")
grip = {s: arms[s][2] - 0.051 * Z + 0.038 * F for s in sides}
joint("Arch", grip[-1], grip[-1] + 0.642 * Z, "Hand.-1")
chain = grip[-1] + 0.513 * Z
joint("Keystone", chain, chain - 0.239 * Z, "Arch")
joint("Bouquet", grip[1], grip[1] + 0.187 * Z, "Hand.1")
joint("Ribbon", grip[1] - 0.052 * Z, grip[1] - 0.659 * Z, "Bouquet")
halo = head + 0.258 * Z
joint("Ninth", halo, halo + 0.166 * Z, "Head")

mesh.sculpt()
panel = mesh.front = paint(
    "Wedding velvet",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/malda_knock.png",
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
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


flame = finish("Votive", (0.987, 0.173, 0.003), 0.033, 0.641, 3.652)
sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Honey", (0.169, 0.093, 0.048), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.052, 0.031, 0.022))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.49, 0.263, 0.081), 0.74, 0.333)
copper = finish("Wire", (0.162, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


# Small UV islands use the portrait as a fabric atlas. Downsample once in
# Blender to keep the delivered texture in proportion to its screen coverage.
woven = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
woven.scale(672, 1008)
woven.pack()


def uv(x, y):
    return (x / 1024, 1 - y / 1536)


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


skin = finish("Grave silk", (0.263, 0.199, 0.167))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.049, 0.007, 0.003))
hair = finish("Ash curls", (0.009, 0.004, 0.003))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.353, 0.217, 0.106), 0.18, 0.5)
sclera = finish("Ivory", (0.009, 0.004, 0.003))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000539


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 109, -98, 112),
    (-207, 127, -67, 149),
    (-173, 139, -39, 175),
    (-121, 159, -18, 195),
    (-79, 191, -3, 213),
    (-41, 181, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the usher’s parted lips and high cheekbones.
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
    f += 21 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 37 * g(x, z + 38, 32, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 11 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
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


# Fit a separate complexion atlas to Malda. Fine pores and liver spots wrap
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


tone = np.random.default_rng(271).normal(0.913, 0.058, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.583 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.069
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(135):
    i = rng.randrange(W)
    k = rng.randrange(122, 216) if j % 4 else rng.randrange(34, D - 19)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.623, 0.546, 0.516]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Honeymoon", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Malda • weathered cheeks", width=W, height=D)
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


grid(123, 129, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.181 * Z, 0.076 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-9.8 + 24.6 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.011, 0.513)
    for r, d, m in [(0.0081, 0.0028, flame), (0.0038, 0.0039, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00131, H, pearl)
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
        z = 23 + 24 * sin(i * pi / 23) + 0.437 * i + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0014 * (1.1 - t),
            H,
            rng.choice([wood, hair, whisker]),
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
    oval(facepos(s * 28, -104, 1), 0.006 * X, 0.002 * F, 0.0026 * Z, fold, H)

    # One folded pinna per side, carved from rim to concha.
    def pinna(t, v):
        a = tau * v
        r = t * (1 + 0.091 * cos(3 * a))
        return pt(
            s * (178 + 33 * r * sin(a) + 13 * r * cos(a)),
            4 - 18 * r + 21 * r * sin(a) + 7 * sin(11 * t),
            -51 + 57 * r * cos(a),
        )

    grid(19, 33, lambda t, v: (pinna(t, v), H, (t, v)), skin)
    tube(lambda v: pinna(0.95, v), 0.0024, H, skin, 43, 6)
    tube(lambda v: pinna(0.6, v * 0.779) + 0.001 * F, 0.0016, H, blush, 23, 5)
    oval(pinna(0.22, 0.572), 0.004 * X, 0.002 * Y, 0.007 * Z, fold, H)


def mouth(u, v, k):
    x = 194 * (u - 0.5)
    z = (
        -168
        + 38 * abs(2 * u - 1) ** 2
        + ((24 if k else -29) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((34 if k else -42) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (11.2 + 4.6 * sin(pi * v) - 12.2 * v**3))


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
rgba[:, :, :3] = np.array([0.483, 0.391, 0.349]) + grad * np.array(
    [-0.269, -0.361, -0.333]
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
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
tar = finish("Cloven slate", (0.021, 0.011, 0.008))
rose = finish("Obsidian rose", (0.017, 0.004, 0.007), 0.271, 0.457)
thorn = finish("Blackthorn", (0.081, 0.032, 0.017), 0.263, 0.513)
red = finish("Vermilion", (0.249, 0.014, 0.006))
pall = finish("Bridal gauze", (0.419, 0.311, 0.197))
alloy = finish("Kiln brass", (0.333, 0.161, 0.063), 0.761, 0.354)


def flower(p, r, w):
    bead(p, r * 0.413, w, tar)
    for j in range(11):
        q = Q(Y, j * 2.399)
        f = 0.28 + 0.052 * j
        c = p + r * (q @ (X * f) + F * (0.679 - 0.047 * j))
        oval(
            c,
            r * 0.513 * (q @ Z),
            r * 0.191 * (q @ X),
            r * 0.331 * F,
            rose if j % 4 else thorn,
            w,
            9,
            5,
        )
    bead(p + r * 0.927 * F, r * 0.158, w, red)


for j in range(7):
    u = 0.094 + 0.133 * j
    p = mouth(u, 0.041, 1) + 0.004 * F - 0.006 * Z
    flower(p, 0.009 + 0.003 * (j % 2), H)
for s in sides:

    def tendril(t):
        return facepos(s * (76 + t * 86), -139 - 24 * sin(t * 3), 8 + t * 19)

    tube(tendril, 0.0023, H, thorn, 21, 5)
    for i in range(5):
        p = tendril(0.191 * i)
        arc(
            [p, p + 0.009 * X + 0.018 * (-1) ** i * Z],
            lambda t: 0.0028 * (1 - t),
            H,
            thorn,
            5,
        )
    for i in range(4):
        p = facepos(s * (39 + i * 27), 53 + 8 * i, 3)
        arc(
            [
                p,
                p + 0.009 * s * X + 0.011 * Z,
                p + 0.003 * X + 0.022 * Z,
                p + 0.014 * s * X + 0.032 * Z,
            ],
            0.00081,
            H,
            fold,
            7,
            4,
        )

    def horn(t):
        return path(
            [
                head + 0.094 * s * X + 0.078 * Z,
                head + 0.183 * s * X + 0.031 * Y + 0.137 * Z,
                head + 0.248 * s * X + 0.027 * Y + 0.086 * Z,
                head + 0.261 * s * X - 0.055 * Z,
                head + 0.218 * s * X - 0.132 * Z,
                head + 0.255 * s * X - 0.151 * Z,
                head + 0.292 * s * X - 0.126 * Z,
            ],
            t,
        )

    tube(
        horn,
        lambda t: 0.053 * (1.03 - t) * (1 + 0.093 * cos(31 * tau * t)),
        H,
        tar,
        103,
        12,
    )
    for i in range(28):
        t = i / 28
        d = (horn(t + 0.005) - horn(t)).normalized()
        u = d.cross(Y).normalized()
        ring(
            horn(t),
            0.054 * (1.03 - t) * u,
            0.054 * (1.03 - t) * d.cross(u),
            0.0025,
            H,
            thorn,
            14,
            5,
        )
    flower(head + 0.105 * s * X + 0.058 * F + 0.021 * Z, 0.031, H)
oval(head + 0.067 * Y + 0.041 * Z, 0.141 * X, 0.109 * Y, 0.134 * Z, tar, H, 23, 15)
for s in sides:

    def gauze(t, v):
        p = head + V(
            (
                0.124 * s * sin(pi * v / 2),
                0.179 * cos(pi * v / 2) - 0.076,
                0.141 - 0.139 * v,
            )
        )
        q = V(
            (
                s * (0.607 * sin(pi * v / 2) + 0.037 * cos(51 * v + t * 5)),
                0.59 * cos(pi * v / 2) + 0.146,
                0.329 + 0.136 * v + 0.056 * sin(37 * v) + 0.034 * sin(109 * v),
            )
        )
        return p.lerp(q, t) + sin(t * pi) * V((0.117 * s, 0.071, 0.046))

    def gw(t):
        return (
            mix("Head", "Chest", ease(t / 0.204))
            if t < 0.214
            else mix("Chest", f"Veil.{s}", ease((t - 0.214) / 0.483))
        )

    grid(
        32,
        59,
        lambda t, v: (gauze(t, v), gw(t), uv(241 + 31 * sin(12 * v), 938 + t * 311)),
        panel,
    )
    for i in [0, 0.978, 0.999]:
        tube(lambda t: gauze(t, i), 0.004, gw, pall, 38, 5)
w = group("Ninth")
for i in [0, 1]:
    ring(
        halo + 0.019 * i * Z,
        0.369 * X,
        0.369 * Y,
        0.013,
        w,
        alloy if i else iron,
        83,
        7,
    )
for i in range(9):
    p = halo + Q(Z, i * tau / 9) @ (0.374 * F)
    arc([p + 0.053 * Z, p, p - 0.158 * Z], lambda t: 0.022 * (1 - t**3), w, iron, 9, 8)
    ring(p + 0.056 * Z, 0.024 * X, 0.024 * Y, 0.003, w, alloy, 15)
    arc(
        [
            p + 0.049 * Z,
            p + 0.093 * Z,
            p + 0.009 * X + 0.121 * Z,
            p - 0.004 * X + 0.149 * Z,
        ],
        lambda t: 0.015 * sin(pi * t),
        w,
        flame,
        11,
        7,
    )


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
            (x * 0.974 + fold) * sin(a),
            -(y * 0.848 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(553 + 25 * sin(4 * tau * v), 824 - 176 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(532 + 71 * t, 422 + 11 * v)),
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


# Two torn bridal lengths and a central strip of gold foliage.
def skirt(t, v, d=0):
    a = v * tau
    k = (
        0.211
        + 0.329 * t
        + 0.027 * sin(21 * a + 4 * t)
        + 0.016 * cos(13 * a - 6 * t)
        + d
    )
    return V(
        (
            k * sin(a),
            -(k - 0.014) * cos(a) + 0.072 * t,
            1.227 - 0.958 * t + 0.036 * cos(7 * a) * t + 0.026 * sin(31 * a) * t**7,
        )
    )


def weight(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.596) * ease(3.6 * abs(sin(tau * v))),
    )


grid(
    36,
    128,
    lambda t, v: (
        skirt(t, v),
        weight(t, v),
        uv(329 + 47 * sin(4 * tau * v), 686 + 633 * t),
    ),
    panel,
)
for s in sides:

    def tab(t, v):
        return skirt(
            t,
            s * (0.026 + 0.122 * v + 0.017 * t + 0.021 * t * sin(pi * t * 2)),
            0.037 + 0.013 * sin(21 * v),
        )

    w = lambda t: weight(t, 0.124 * s)
    grid(
        35,
        36,
        lambda t, v: (tab(t, v), w(t), uv(474 - 86 * v - 24 * t, 682 + 629 * t)),
        panel,
    )
    for i in [0, 1]:
        tube(lambda t: tab(t, i), 0.006, w, brass, 47, 5)
    for i in range(8):
        t = 0.159 + 0.096 * i
        arc(
            [tab(t, 0.481), tab(t + 0.029, 0.646), tab(t + 0.094, 0.481)],
            0.004,
            w(t),
            alloy,
            12,
        )
# Lancet arches and narrow iron ribs follow the sternum.
for i in range(14):
    a = i * tau / 14

    def rib(t):
        return jerkin(0.294 + 0.556 * t, a, 0.027)

    tube(rib, 0.011, lambda t: jw(0.294 + 0.556 * t), iron, 19)
    tube(
        lambda t: jerkin(0.311 + 0.531 * t, a, 0.038),
        0.003,
        lambda t: jw(0.311 + 0.531 * t),
        alloy,
        19,
        5,
    )
    for j in range(2):
        pts = [
            jerkin(0.373 + 0.204 * j, a, 0.027),
            jerkin(0.487 + 0.193 * j, a + 0.037, 0.027),
            jerkin(0.519 + 0.213 * j, a + 0.223, 0.031),
            jerkin(0.487 + 0.193 * j, a + 0.408, 0.027),
            jerkin(0.373 + 0.204 * j, a + 0.448, 0.027),
        ]
        arc(pts, 0.008, torso, alloy, 24)
for i in [0.281, 0.299, 0.834, 0.891, 0.923]:
    tube(
        lambda t: jerkin(i, t * tau, 0.041),
        0.015,
        jw(i),
        iron if i == 0.281 else alloy,
        67,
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

    limit = 0.491 if upper.startswith("Arm") else 1
    grid(
        38,
        27,
        lambda u, v: (point(u * limit, v), weights(u * limit), patch(u * limit, v)),
        panel,
    )
    if limit < 1:
        grid(
            16,
            29,
            lambda u, v: (
                point(limit + u * (1 - limit), v),
                weights(limit + u * (1 - limit)),
                (u, v),
            ),
            skin,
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
        lambda u, v: uv(231 + 16 * sin(tau * v), 1024 + 314 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 1441 - 53 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (217, 1391))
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
        [0.103, 0.116, 0.114, 0.097, 0.079, 0.069, 0.063, 0.048, 0.037],
        lambda u, v: uv(
            333 + 14 * sin(tau * v),
            506 + 111 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (364, 277))
    oval(a, 0.131 * X, 0.140 * Y, 0.123 * Z, iron, group(upper), 22, 15)
    p = a + 0.14 * F
    w = group(upper)
    oval(p, 0.036 * X, 0.038 * Y, 0.046 * Z, pall, w)
    for j in sides:
        bead(p + 0.019 * j * X + 0.031 * F, 0.012, w, tar)
        for i in range(5):
            q = p - (0.047 + 0.016 * i) * Z
            arc(
                [q, q + 0.047 * j * X + 0.016 * Z, q + 0.062 * j * X - 0.005 * Z],
                0.004,
                w,
                brass,
            )
        arc(
            [
                p + 0.101 * j * X - 0.123 * Z,
                p + 0.098 * j * X + 0.033 * Z,
                p + 0.113 * Z,
            ],
            0.008,
            w,
            alloy,
        )
    arc([p, p - 0.137 * Z], 0.006, w, brass)

    def train(t, v):
        r = 0.109 + 0.057 * t + 0.023 * sin(9 * tau * v)
        return k + V(
            (
                r * sin(v * tau),
                r * cos(v * tau),
                -0.492 * t + 0.056 * sin(v * 7 * tau) * t,
            )
        )

    w = group(f"Train.{s}")
    grid(
        22,
        44,
        lambda t, v: (train(t, v), w, uv(303 + 36 * sin(tau * v), 543 + t * 246)),
        panel,
    )
    for j in [0.882, 0.969, 1]:
        tube(lambda v: train(j, v), 0.005, w, alloy, 58, 5)
    for j in range(4):
        u = 0.584 + j * 0.097
        tube(lambda v: sleeve(u, v), 0.017, group(lower), red, 23, 6)
# Four fingers close around the grip or the carrying loop.
for s in sides:
    c = grip[s]
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h, 0.042 * X, 0.049 * Y, 0.045 * Z, leather, w, 17, 11)
    oval(h - 0.033 * Z, 0.043 * X, 0.051 * Y, 0.067 * Z, leather, w, 15, 13)
    for i in range(4):
        p = c + (0.038 - 0.022 * i) * Z
        seq = [
            p - 0.031 * F + 0.024 * s * X,
            p + 0.021 * F + 0.039 * s * X,
            p + 0.043 * F + 0.021 * s * X,
            p + 0.038 * F - 0.021 * s * X,
            p + 0.017 * F - 0.026 * s * X,
        ]
        arc(seq, lambda t: 0.0137 - 0.004 * t, w, skin, 15, 8)
        for q in seq[1:-1]:
            oval(q, 0.011 * X, 0.011 * Y, 0.0123 * Z, skin, w, 9, 5)
        oval(seq[-1] - 0.01 * s * X, 0.004 * X, 0.009 * Y, 0.008 * Z, blush, w)
    arc(
        [
            h,
            h - 0.041 * s * X + 0.012 * F,
            c - 0.042 * s * X + 0.026 * F + 0.039 * Z,
            c - 0.023 * s * X + 0.043 * F + 0.021 * Z,
        ],
        lambda t: 0.021 - 0.008 * t,
        group(f"Thumb.{s}"),
        skin,
        13,
        8,
    )
w = group("Arch")
c = grip[-1]
arc([c - 1.362 * Z, c + 0.184 * Z], 0.024, w, iron, 16, 13)
for j in range(12):
    p = c + (0.132 - 0.128 * j) * Z
    arc([p, p + 0.026 * Z], lambda t: 0.03 + 0.011 * sin(pi * t), w, alloy, 9, 9)
    ring(p, 0.031 * X, 0.031 * Y, 0.004, w, edge, 21)
arc([c + 0.164 * Z - 0.187 * X, c + 0.164 * Z + 0.187 * X], 0.017, w, iron, 9)
for s in sides:
    for i in range(3):
        p = c + 0.164 * Z + (0.117 + 0.032 * i) * s * X
        arc([p, p + (0.324 - 0.039 * i) * Z], 0.014, w, iron, 7, 7)
        arc(
            [p + (0.324 - 0.039 * i) * Z, p + (0.417 - 0.039 * i) * Z],
            lambda t: 0.021 * (1 - t),
            w,
            brass,
            7,
            7,
        )
        arc(
            [
                p,
                p + 0.209 * Z,
                p + 0.318 * Z - 0.037 * s * X,
                c + (0.527 + 0.029 * i) * Z,
            ],
            0.013,
            w,
            alloy if i % 2 else iron,
            18,
            8,
        )
        bead(p + 0.196 * Z, 0.019, w, brass)
    for i in range(4):
        ring(
            c + 0.169 * Z + 0.039 * s * i * X, 0.021 * X, 0.013 * Z, 0.003, w, brass, 13
        )
arc([c + 0.581 * Z, c + 0.667 * Z], lambda t: 0.024 * (1 - t), w, brass, 9, 7)
w = group("Keystone")
for s in sides:
    for j in range(9):
        ring(
            chain - 0.022 * j * Z + 0.005 * j * s * X,
            0.009 * X,
            0.017 * Z,
            0.003,
            w,
            alloy,
            11,
            4,
        )
p = chain - 0.214 * Z
oval(p, 0.076 * X, 0.066 * Y, 0.082 * Z, edge, w, 4, 4)
for j in [-1, 1]:
    ring(p + 0.029 * j * X, 0.047 * Y, 0.069 * Z, 0.004, w, brass, 16)
w = group("Bouquet")
c = grip[1]
for j in range(15):
    d = Q(Z, j * 2.399) @ X
    p = c + 0.103 * d + 0.19 * Z + 0.047 * sin(3 * j) * Z
    arc([c - 0.148 * Z - 0.037 * d, c, p], 0.006, w, thorn, 11, 6)
    flower(p, 0.059, w)
    if j % 2:
        arc(
            [p, p + 0.073 * d, p + 0.147 * d + 0.018 * Z],
            lambda t: 0.005 * (1 - t),
            w,
            thorn,
        )
        for i in range(3):
            q = p + 0.045 * i * d
            arc([q, q + 0.039 * Z], lambda t: 0.006 * (1 - t), w, thorn, 5)
for i in range(3):

    def pennant(t, v):
        return (
            c
            - 0.052 * Z
            + V(
                (
                    0.047 * sin(14 * t + 2 * i) + 0.086 * t * (i - 1),
                    0.054 * v + 0.023 * i + 0.045 * cos(11 * t),
                    -(0.617 + 0.094 * sin(i * 3)) * t + 0.023 * v * t,
                )
            )
        )

    grid(28, 8, lambda t, v: (pennant(t, v), group("Ribbon"), (t, v)), red)

mesh.finish("The weakest arch")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.041 * step * cos(p)
            - 0.055 * inhale
            + 0.037 * vent
            + 0.041 * hit,
            -0.008 * breath
            + 0.089 * inhale
            - 0.171 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.093 * vent
            - 0.054 * back
            - 0.057 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.12 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        -0.067
        + 0.073 * breath
        + 0.088 * step * cos(p)
        - 0.343 * inhale
        + 0.379 * vent
        - 0.196 * hit
        + 0.134 * trace,
    ) @ Q(
        X,
        0.046
        + 0.021 * cos(p)
        + 0.071 * step
        - 0.132 * inhale
        + 0.097 * vent
        - 0.207 * hit
        + 0.119 * back
        + 0.371 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.079
            + 0.109 * breath
            + 0.331 * inhale
            - 0.301 * vent
            + 0.211 * hit
            + 0.362 * trace,
        )
        @ Q(X, -0.172 + 0.046 * cos(p) - 0.047 * inhale - 0.183 * trace + 0.359 * bow),
    )
    key(
        "Keystone",
        Q(
            X,
            0.167
            + 0.166 * breath
            - 0.499 * step * cos(p)
            + 0.349 * inhale
            - 1.207 * vent
            + 0.387 * hit
            - 0.781 * trace
            - 0.197 * kneel,
        ),
    )
    key(
        "Arch",
        Q(
            X,
            0.021 * sin(p)
            - 0.012 * step * cos(p)
            + 0.076 * inhale
            - 0.034 * vent
            - 0.071 * hit
            + 0.084 * trace,
        ),
    )
    key(
        "Bouquet",
        Q(
            X,
            0.067 * sin(p - 0.413)
            - 0.147 * step * cos(p - 0.36)
            - 0.237 * inhale
            + 0.249 * vent
            + 0.196 * hit
            - 0.197 * trace,
        ),
    )
    key(
        "Ribbon",
        Q(
            X,
            -0.123
            + 0.107 * sin(2 * p)
            - 0.341 * step * cos(p)
            - 0.287 * inhale
            - 0.294 * vent
            + 0.309 * hit
            - 0.221 * trace
            - 0.171 * kneel,
        ),
    )
    key(
        "Ninth",
        Q(
            Z,
            0.329 * sin(p)
            + 0.31 * step * cos(p)
            - 0.613 * inhale
            + 1.213 * vent
            + 0.563 * hit
            - 1.249 * trace
            - 0.221 * bow,
        )
        @ Q(
            Y,
            0.038 * sin(p)
            + 0.097 * step
            - 0.147 * inhale
            + 0.187 * vent
            + 0.241 * hit
            - 0.311 * trace,
        ),
    )
    for s in sides:
        key(
            f"Veil.{s}",
            Q(
                X,
                0.136
                + 0.041 * breath
                + 0.271 * step
                + 0.151 * inhale
                + 0.182 * vent
                + 0.156 * hit
                + 0.124 * trace
                + 0.014 * bow,
            ),
        )
        key(
            f"Train.{s}",
            Q(
                X,
                0.044
                + 0.142 * breath
                - 0.271 * step * cos(p)
                + 0.227 * inhale
                - 0.256 * vent
                + 0.209 * hit
                - 0.221 * trace
                + 0.122 * kneel,
            ),
        )
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.021
                + 0.019 * breath
                - 0.287 * step * max(0, cos(p) * s)
                - 0.111 * vent
                - 0.068 * hit
                - 0.071 * trace
                - 0.113 * kneel,
            )
            @ Q(Y, -s * (0.017 + 0.031 * step + 0.059 * inhale + 0.061 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.012 * breath
                + 0.024 * step * cos(p)
                + 0.057 * inhale
                - 0.051 * vent
                + 0.036 * hit
                - 0.072 * listen
                + 0.021 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                -0.044
                + 0.025 * breath
                - 0.037 * step
                - 0.124 * inhale
                + 0.057 * vent
                + 0.094 * hit
                - 0.061 * trace,
            ) @ Q(
                X,
                0.037
                + 0.027 * breath
                + 0.163 * step * cos(p)
                - 0.745 * inhale
                + 1.631 * vent
                - 0.342 * hit
                + 0.118 * trace
                - 0.047 * kneel,
            )
            target = h + V(
                (
                    -0.028 * breath
                    - 0.043 * step
                    - 0.167 * inhale
                    + 0.411 * vent
                    - 0.063 * hit
                    - 0.071 * trace,
                    -0.024 * breath
                    - 0.183 * step * cos(p)
                    + 0.069 * inhale
                    - 0.667 * vent
                    + 0.129 * hit
                    - 0.099 * trace
                    - 0.174 * bow,
                    0.042
                    + 0.024 * cos(p)
                    + 0.119 * step
                    + 0.357 * inhale
                    - 0.057 * vent
                    + 0.097 * hit
                    + 0.076 * trace
                    + 0.029 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                0.279
                + 0.037 * breath
                - 0.131 * step * cos(p)
                - 0.129 * inhale
                + 0.086 * vent
                + 0.118 * hit
                - 0.107 * listen
                - 0.037 * kneel,
            )
            target = h + V(
                (
                    0.033 * breath
                    + 0.113 * step
                    + 0.183 * inhale
                    + 0.217 * vent
                    + 0.128 * hit
                    + 0.197 * trace,
                    -0.027 * breath
                    + 0.091 * step * cos(p)
                    - 0.217 * inhale
                    + 0.249 * vent
                    + 0.039 * hit
                    - 0.164 * trace
                    - 0.158 * bow,
                    0.031
                    + 0.026 * breath
                    + 0.051 * step
                    + 0.147 * inhale
                    + 0.089 * vent
                    + 0.097 * hit
                    + 0.293 * trace
                    - 0.137 * bow,
                )
            )
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.006
        )
        top, bottom, slide = solve(
            a, k, h, start, target, 0.486 * s * X + 0.763 * Y - 0.542 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)


bake(rig, tuple(counts.values()), pose)
