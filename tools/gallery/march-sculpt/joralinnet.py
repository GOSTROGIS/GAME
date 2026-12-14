"""Jora Linnet • South belfry captain. Blender 4.3 -- model.glb."""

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
    "Jora Linnet", bpy.data.armatures.new("Wardens of the Dusk Bell")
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
rng = random.Random(12733)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.017, 1.922))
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
    shoulder = V((s * 0.261, 0, 1.624))
    elbow = V((s * 0.351, -0.012, 1.296))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.493, -0.317, 1.237)) if s < 0 else V((0.535, -0.372, 1.576))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.071 * Z, f"Hand.{s}")
grip = {s: arms[s][2] - 0.056 * Z + 0.038 * F for s in sides}
bell = grip[-1] + 0.441 * Z
joint("Hammer", grip[-1], bell, "Hand.-1")
leash = grip[-1] - 0.241 * Z
joint("Line", leash, leash - 0.36 * Z, "Hammer")
perch = grip[1] + 0.059 * Z
joint("Rook", perch, perch + 0.199 * Z, "Hand.1")
bird = perch + 0.173 * Z
for s in sides:
    r = bird + 0.064 * s * F + 0.023 * Z
    joint(f"Pinion.{s}", r, r - 0.217 * Z + 0.091 * X, "Rook")
joint("Beak", bird + 0.041 * X + 0.109 * Z, bird + 0.161 * X + 0.103 * Z, "Rook")
dial = V((0.171, -0.373, 1.184))
joint("Dial", dial, dial - 0.217 * Z, "Root")
joint("Cloak", chest + 0.137 * Y, chest + 0.411 * Y - 0.958 * Z, "Chest")

mesh.sculpt()
panel = mesh.front = paint(
    "Dusk brocade",
    Path(__file__).resolve().parents[3] / "site/factions/bell_wardens/jora_linnet.png",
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
eye = finish("Honey", (0.048, 0.021, 0.009), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.101, 0.063, 0.045))
leather = finish("Saddle hide", (0.062, 0.024, 0.023))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.49, 0.263, 0.081), 0.74, 0.333)
copper = finish("Wire", (0.291, 0.113, 0.038), 0.61, 0.39)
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


skin = finish("Umber", (0.153, 0.079, 0.052))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Sloe curls", (0.014, 0.009, 0.012))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.353, 0.217, 0.106), 0.18, 0.5)
sclera = finish("Ivory", (0.162, 0.149, 0.118))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000569


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 91, -98, 112),
    (-207, 136, -67, 149),
    (-173, 158, -39, 175),
    (-121, 174, -18, 195),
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


# Adapt the Reed Sisters face loft to the captain’s long chin and cheeks.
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
    f = -21 * g(x - 113, z + 62, 56, 42) + 5 * g(x - 132, z + 129, 39, 46)
    f += 21 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 3 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 37 * g(x, z + 38, 32, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.84 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.1 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Jora. Fine pores and liver spots wrap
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
    - 0.339 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.013
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(135):
    i = rng.randrange(W)
    k = rng.randrange(122, 216) if j % 4 else rng.randrange(34, D - 19)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.417, 0.281, 0.211]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Belfry smoke", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Jora • weathered cheeks", width=W, height=D)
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


grid(109, 127, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.181 * Z, 0.076 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-10.7 + 25.9 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.489 - s * 0.006, 0.501)
    for r, d, m in [(0.0095, 0.0033, eye), (0.0052, 0.0042, sable)]:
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
        z = 20 + 22 * sin(i * pi / 23) + s * 3 + 0.82 * i + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0029 * (1.1 - t),
            H,
            pearl if s == 1 and 4 <= i <= 12 else rng.choice([hair, sable]),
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
    x = 145 * (u - 0.5)
    z = (
        -168
        - 4 * abs(2 * u - 1) ** 2
        + ((6 if k else -8) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (6.8 + 4.6 * sin(pi * v) - 7.6 * v**3))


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
rgba[:, :, :3] = np.array([0.328, 0.196, 0.149]) + grad * np.array(
    [-0.023, -0.124, -0.081]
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
tar = finish("Sealed soot", (0.019, 0.016, 0.014))
ruby = finish("Red wax", (0.176, 0.019, 0.012), rough=0.321)
twine = finish("Gut fibre", (0.271, 0.133, 0.039), rough=0.873)
wool = finish("Bell green", (0.013, 0.034, 0.026), rough=0.829)
pelt = finish("Fox fur", (0.116, 0.057, 0.026), rough=0.926)
tip = finish("Windblown", (0.054, 0.036, 0.028), 0.116, 0.473)
rootHair = finish("Raven black", (0.021, 0.015, 0.012), rough=0.754)
halite = finish("Halite", (0.517, 0.468, 0.401), 0.101, 0.457)
silver = finish("Tasting silver", (0.397, 0.374, 0.346), 0.814, 0.29)


def dome(a, t, r=0):
    z0 = 122 * cos(a) + 34 * cos(2 * a) + 28
    z = z0 + (283 - z0) * t
    w, y, d = section(z)
    p = pt(w * sin(a), y - d * cos(a) * max(0.0001, abs(cos(a))) ** (-0.214), z)
    return p + (p - head).normalized() * (0.009 + r)


grid(24, 72, lambda t, v: (dome(tau * v, t), H, (t, v)), hair)
for s in sides:
    for i in range(38):
        a = s * (0.073 + i * 0.071)

        def sweep(t):
            return dome(
                a + 0.428 * s * t,
                1 - t + 0.081 * t * sin(t * 6 + i),
                0.008 + 0.007 * sin(7 * t + i) + 0.005 * sin(21 * t + i),
            )

        streak = s > 0 and 1 <= i <= 5
        tube(
            sweep,
            lambda t: 0.013 * (1 - 0.471 * t),
            H,
            pearl if streak else rng.choice([hair, hair, rootHair]),
            21,
            6,
        )
        tube(
            lambda t: sweep(t) + 0.011 * Z, 0.00146, H, pearl if streak else tip, 21, 5
        )
    bun = head + 0.113 * Y + s * 0.069 * X - 0.008 * Z
    for j in range(13):
        ring(
            bun + (0.058 - 0.009 * j) * X,
            (0.043 + 0.016 * sin(pi * j / 12)) * Y,
            (0.052 + 0.017 * sin(pi * j / 12)) * Z,
            0.019,
            H,
            hair,
            21,
            6,
        )
    for j in range(3):
        tube(
            lambda t: bun
            + 0.062 * cos(tau * t) * X
            + 0.077 * sin(tau * t) * Z
            + (0.058 + 0.011 * cos(44 * t + j * 2.094)) * Y
            + 0.009 * sin(44 * t + j * 2.094) * Z,
            0.011,
            H,
            sable,
            53,
            6,
        )
    ring(head + 0.114 * s * X - 0.054 * Z, 0.011 * X, 0.027 * Z, 0.0027, H, brass)
for s in sides:
    for i in range(9):
        a = s * (0.016 + i * 0.054)

        def tuft(t):
            return dome(
                a - 0.41 * t * a,
                t,
                0.003 + 0.007 * sin(pi * t) + 0.0019 * sin(9 * t + i),
            )

        tube(
            tuft,
            lambda t: 0.006 + 0.002 * sin(pi * t),
            H,
            hair if i % 2 else rootHair,
            21,
            6,
        )
        tube(lambda t: tuft(t) + 0.005 * F, 0.00084, H, tip, 21, 4)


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
        uv(542 + 37 * sin(tau * v), 471 - 192 * u),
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


# Three layers share a waist seam. Split sleeves of the tabard
# follow the shin on take-off. Brass branches curl around sewn bells.
def skirt(t, v, r=0):
    a = tau * v
    k = (
        0.249
        + 0.199 * t
        + 0.012 * sin(17 * a + t * 4)
        + 0.007 * cos(33 * a - t * 7)
        + r
    )
    return V(
        (
            k * sin(a),
            -(k + 0.012) * cos(a) + 0.037 * t,
            1.242 - 0.784 * t + 0.017 * t * cos(9 * a) + 0.011 * t * sin(27 * a),
        )
    )


def hemWeight(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v<.5 else -1}",
        ease(t / 0.513) * ease(3.5 * abs(sin(tau * v))),
    )


grid(
    33,
    83,
    lambda t, v: (
        skirt(t, v),
        hemWeight(t, v),
        uv(581 + 21 * sin(tau * v), 738 + 366 * t),
    ),
    panel,
)
for s in sides:

    def tab(t, v, d=0):
        a = s * (0.012 + 0.277 * v + 0.014 * t * t)
        return skirt(0.897 * t, a, 0.036 + 0.006 * sin(26 * v) + d)

    w = lambda t: hemWeight(t, 0.116 if s == 1 else 0.884)
    grid(
        35,
        43,
        lambda t, v: (tab(t, v), w(t), uv(504 + s * (0.9 + 159 * v), 513 + 526 * t)),
        panel,
    )
    for j in [0.015, 0.61, 0.99]:
        tube(lambda t: tab(t, j, 0.003), 0.004, w, brass, 31)
    for j in [0.97, 0.997]:
        tube(lambda v: tab(j, v, 0.003), 0.004, w(j), brass, 31)

    def vine(t, d=0):
        return tab(t, 0.233 + 0.048 * sin(31 * t) + d, 0.004)

    tube(vine, 0.004, w, brass, 59)
    for i in range(17):
        t = 0.306 + 0.036 * i
        for k in [-1, 1]:
            tube(
                lambda u: vine(t + 0.046 * u, 0.094 * u * k),
                lambda u: 0.007 * sin(pi * u),
                w(t),
                thread,
                7,
                5,
            )
    for j in range(4):
        a = 0.819 + 0.116 * j
        grid(
            9,
            17,
            lambda t, v: (
                tab(
                    0.125 + 0.108 * j + 0.166 * t + 0.037 * sin(pi * v),
                    0.272 + 0.564 * v,
                    0.064 - 0.011 * j + 0.018 * t,
                ),
                w(0.202 + 0.11 * j),
                (v, t),
            ),
            iron,
        )
        tube(
            lambda v: tab(
                0.291 + 0.108 * j + 0.037 * sin(pi * v),
                0.272 + 0.564 * v,
                0.081 - 0.011 * j,
            ),
            0.005,
            w(0.256 + 0.108 * j),
            brass,
            18,
        )
    tube(lambda t: jerkin(0.824 + 0.100 * t, s * pi, 0.018), 0.013, torso, iron, 8)
    tube(lambda t: jerkin(0.919, s * t * pi, 0.021), 0.014, torso, brass, 31)


def strap(t, d):
    return jerkin(0.299 - 0.044 * cos(t * tau) + d, t * tau, 0.072)


leather_band(strap, lambda t: waist, 0.091)
buckle(strap(0.029, 0) + 0.027 * F, 0.134, waist, 0.044)
# A bell sits between embroidered spires.
c = jerkin(0.619, 0, 0.024)
for s in sides:
    arc(
        [c + 0.067 * s * X - 0.066 * Z, c + 0.058 * s * X + 0.059 * Z, c + 0.117 * Z],
        0.0066,
        torso,
        brass,
    )
    for j in range(8):
        d = c + (0.079 + 0.009 * sin(j)) * s * X + (0.018 * j - 0.064) * Z
        arc(
            [d, d + 0.029 * s * X + 0.026 * Z],
            lambda t: 0.008 * sin(pi * t),
            torso,
            thread,
            7,
        )
tube(
    lambda t: c + 0.054 * Z - 0.091 * t * Z,
    lambda t: 0.026 + 0.021 * t * t,
    torso,
    brass,
    17,
    18,
)
bead(c - 0.052 * Z, 0.012, torso, edge)
# Vintner-red cape, pierced and singed at the scalloped hem.
wine = finish("Vesper red", (0.097, 0.008, 0.022), rough=0.788)


def shawl(t, v):
    a = (v - 0.5) * (4.873 - 1.198 * t)
    k = 0.246 + 0.341 * t + 0.033 * sin(81 * v + t * 3) + 0.013 * sin(121 * v)
    return V(
        (
            k * sin(a),
            k * cos(a) + 0.092 * t,
            1.714
            - 1.422 * t
            + 0.026 * sin(19 * v)
            + 0.063 * sin(81 * v) * t**5
            + 0.051 * sin(273 * v) * t**8,
        )
    )


cw = lambda t: mix("Chest", "Cloak", ease((t - 0.141) * 2.432))
grid(
    39,
    141,
    lambda t, v: (shawl(t, v), cw(t), uv(352 + 27 * cos(26 * v), 227 + 111 * t)),
    panel,
)
for i in [0.001, 0.999]:
    tube(lambda t: shawl(t, i), 0.013, cw, brass, 58, 6)
for j in [0.872, 0.901, 0.975]:
    tube(lambda v: shawl(j, v), 0.006, cw(j), copper, 119, 5)
for j in range(2):
    tube(
        lambda t: shawl(0, 0.997).lerp(shawl(0, 0.003), t)
        + sin(pi * t) * (0.11 * F - (0.033 + 0.033 * j) * Z),
        0.0067,
        torso,
        brass,
        38,
    )
w = group("Dial")
arc([strap(0.105, 0), dial], 0.012, waist, brass)
c = dial - 0.176 * Z
for i in range(6):
    ring(dial - 0.016 * i * Z, 0.014 * X, 0.018 * Z, 0.004, w, brass, 12, 5)
oval(c, 0.098 * X, 0.017 * Y, 0.099 * Z, brass, w, 29, 12)
ring(c, 0.098 * X, 0.099 * Z, 0.007, w, edge)
for i in range(24):
    a = tau * i / 24
    u = cos(a) * X + sin(a) * Z
    arc(
        [c + (0.052 + 0.019 * (i % 2)) * u + 0.016 * F, c + 0.093 * u + 0.009 * F],
        0.0028,
        w,
        iron,
        3,
        5,
    )
arc(
    [c + 0.017 * F, c + 0.092 * F + 0.038 * Z], lambda t: 0.024 * (1 - t), w, iron, 8, 6
)
# The bell captain's high brass gorget and charcoal neck wrap.
grid(
    9,
    35,
    lambda t, v: (
        V((0.119 * sin(tau * v), -0.011 - 0.13 * cos(tau * v), 1.667 + 0.088 * t)),
        torso,
        (t, v),
    ),
    iron,
)
for j in range(3):
    ring(V((0, -0.011, 1.68 + 0.031 * j)), 0.118 * X, 0.132 * Y, 0.007, torso, brass)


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
            351 + 21 * sin(tau * v),
            284 + 118 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (364, 277))
    oval(a, 0.134 * X, 0.138 * Y, 0.12 * Z, iron, group(upper), 25, 15)
    ring(a, 0.132 * X, 0.141 * Y, 0.007, group(upper), brass, 37)
    for i in range(7):
        t = 0.016 + i * 0.12

        def flange(v, u):
            return (
                sleeve(t + 0.182 * u, v)
                + (0.028 - 0.013 * t + 0.014 * u)
                * (
                    sleeve(t + 0.182 * u, v) - path([a, k, h], t + 0.182 * u)
                ).normalized()
            )

        grid(8, 27, lambda u, v: (flange(v, u), sw(t + 0.099), (u, v)), iron)
        tube(lambda v: flange(v, 1), 0.005, sw(t + 0.099), brass, 27, 6)
        for j in range(7):
            bead(flange(j / 7, 0.68), 0.0058, sw(t + 0.099), edge)
    for i in range(3):
        tube(
            lambda v: sleeve(0.919 + i * 0.027, v), 0.017, group(lower), leather, 26, 6
        )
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
        arc(seq, lambda t: 0.0137 - 0.004 * t, w, leather, 15, 8)
        for q in seq[1:-1]:
            oval(q, 0.011 * X, 0.011 * Y, 0.0123 * Z, leather, w, 9, 5)
        oval(seq[-1] - 0.01 * s * X, 0.004 * X, 0.009 * Y, 0.008 * Z, iron, w)
    arc(
        [
            h,
            h - 0.041 * s * X + 0.012 * F,
            c - 0.042 * s * X + 0.026 * F + 0.039 * Z,
            c - 0.023 * s * X + 0.043 * F + 0.021 * Z,
        ],
        lambda t: 0.021 - 0.008 * t,
        group(f"Thumb.{s}"),
        leather,
        13,
        8,
    )
# The head of the hammer carries seven bronze belfries.
w = group("Hammer")
c = grip[-1]
arc([c - 0.704 * Z, c + 0.593 * Z], 0.026, w, wood, 12, 13)
for i in range(3):
    tube(
        lambda t: c
        + (0.316 - 1.017 * t) * Z
        + 0.026 * (X * cos(39 * t + i * 2.094) + Y * sin(39 * t + i * 2.094)),
        0.006,
        w,
        brass,
        84,
        6,
    )
for i in [-0.671, -0.62, -0.243, 0.228, 0.266, 0.551]:
    ring(c + i * Z, 0.032 * X, 0.032 * Y, 0.006, w, edge, 17, 6)
bead(c - 0.703 * Z, 0.037, w, brass)
bead(c + 0.593 * Z, 0.028, w, brass)
arc(
    [bell - 0.196 * X, bell + 0.196 * X],
    lambda t: 0.107 + 0.011 * cos(7 * tau * t),
    w,
    iron,
    67,
    21,
)
for i in range(8):
    p = bell + (-0.196 + 0.056 * i) * X
    ring(p, 0.12 * Y, 0.12 * Z, 0.007, w, brass)
    if i == 7:
        break
    for j in range(6):
        q = Q(X, tau * j / 6) @ F
        z = Q(X, tau * j / 6) @ Z
        arc(
            [
                p + 0.117 * q,
                p + 0.016 * X + 0.121 * q + 0.062 * z,
                p + 0.046 * X + 0.121 * q,
            ],
            0.0034,
            w,
            brass,
            9,
            5,
        )
        bead(p + 0.029 * X + 0.116 * q, 0.007, w, edge)
for s in sides:
    p = bell + 0.193 * s * X
    oval(p, 0.017 * X, 0.123 * Y, 0.123 * Z, copper, w, 24, 14)
    ring(p + 0.014 * s * X, 0.091 * Y, 0.091 * Z, 0.008, w, brass)
    for i in range(7):
        bead(p + 0.016 * s * X + Q(X, i * tau / 7) @ (0.059 * Y), 0.013, w, brass)
w = group("Line")
for i in range(3):
    tube(
        lambda t: leash
        - 0.434 * t * Z
        - 0.061 * sin(t * pi) * X
        + 0.016 * (cos(57 * t + i * 2.094) * X + sin(57 * t + i * 2.094) * Y),
        0.014,
        w,
        wine,
        72,
        6,
    )
for j in range(15):
    arc(
        [
            leash - 0.43 * Z,
            leash - 0.464 * Z,
            leash + V((rand(-0.049, 0.039), rand(-0.046, 0.042), -0.531)),
        ],
        0.006,
        w,
        wine,
        7,
    )
ring(leash - 0.459 * Z, 0.024 * X, 0.024 * Y, 0.007, w, brass)
# A tame corvid balances on the raised fist with independent primary
# feathers, ankle bands and a lower jaw hinge.
w = group("Rook")
rook = finish("Oiled plumage", (0.009, 0.009, 0.021), 0.097, 0.344)
jet = finish("Iridescent pinion", (0.018, 0.023, 0.046), 0.319, 0.419)
bill = finish("Horn", (0.201, 0.196, 0.182), 0.243, 0.428)
b = bird
for s in sides:
    toe = perch + s * 0.023 * Y
    arc([toe, toe + 0.064 * Z - 0.021 * X, b], 0.008, w, iron, 9, 6)
    ring(toe - 0.018 * X + 0.059 * Z, 0.011 * X, 0.011 * Y, 0.003, w, brass)
    for i in range(3):
        d = 0.046 * X + 0.018 * (i - 1) * Y
        arc(
            [toe - 0.024 * X, toe + 0.017 * Z, toe + d, toe + d - 0.024 * Z],
            lambda t: 0.007 - 0.005 * t,
            w,
            sable,
        )
q = Q(Y, 0.334)
oval(b, q @ (0.089 * X), 0.081 * Y, q @ (0.127 * Z), rook, w, 22, 15)
c = b + 0.044 * X + 0.123 * Z
oval(c, 0.079 * X, 0.067 * Y, 0.071 * Z, rook, w, 21, 14)
for s in sides:
    eyeP = c + 0.041 * X + 0.051 * s * Y + 0.011 * Z
    oval(eyeP, 0.012 * X, 0.012 * Y, 0.012 * Z, tear, w, 12, 8)
    bead(eyeP + 0.012 * s * Y + 0.005 * Z, 0.0026, w, pearl)
    arc(
        [
            eyeP - 0.036 * X + 0.009 * Z,
            eyeP - 0.007 * X + 0.014 * Z,
            eyeP + 0.019 * X + 0.006 * Z,
        ],
        0.007,
        w,
        jet,
    )
for i in range(2):
    tip = c + 0.153 * X - (0.017 + i * 0.004) * Z
    m = w if i == 0 else group("Beak")
    arc(
        [c + 0.056 * X - 0.021 * i * Z, c + 0.101 * X + (0.003 - 0.021 * i) * Z, tip],
        lambda t: (0.021 if i == 0 else 0.012) * (1 - 0.926 * t),
        m,
        bill,
        12,
        9,
    )
for i in range(8):
    d = Q(Z, (i - 3.5) * 0.082) @ (-0.278 * X - 0.262 * Z)
    oval(b + 0.57 * d, 0.026 * Y, 0.021 * (X - Z), 0.486 * d, rook, w, 9, 7)
for s in sides:
    w = group(f"Pinion.{s}")
    p = b + 0.064 * s * F + 0.023 * Z
    oval(p, 0.079 * X, 0.031 * Y, 0.089 * Z, jet, w, 18, 12)
    for j in range(3):
        for i in range(9):
            a = 0.241 + 0.121 * i
            tip = Q(Y, a) @ Z * (0.317 - 0.094 * j)
            v = p + (0.022 + j * 0.009) * s * F + (0.025 * j - 0.011) * Z
            oval(
                v - 0.419 * tip,
                0.017 * (Q(Y, a) @ X),
                0.011 * Y,
                0.561 * tip,
                jet if (i + j) % 3 == 0 else rook,
                w,
                9,
                6,
            )

mesh.finish("Hour of the rook")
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
        0.014
        + 0.067 * breath
        + 0.069 * step * cos(p)
        - 0.308 * inhale
        + 0.347 * vent
        - 0.119 * hit
        + 0.185 * trace,
    ) @ Q(
        X,
        0.037
        + 0.019 * cos(p)
        + 0.116 * step
        - 0.235 * inhale
        + 0.201 * vent
        - 0.222 * hit
        + 0.167 * back
        + 0.346 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.056
            + 0.131 * breath
            - 0.28 * inhale
            - 0.381 * vent
            + 0.213 * hit
            + 0.878 * trace,
        )
        @ Q(X, -0.113 + 0.031 * cos(p) - 0.065 * inhale - 0.176 * trace + 0.272 * bow),
    )
    key(
        "Dial",
        Q(
            X,
            -0.096
            + 0.057 * breath
            - 0.214 * step * cos(p)
            - 0.218 * inhale
            - 0.247 * vent
            + 0.165 * hit
            - 0.217 * trace
            - 0.113 * kneel,
        ),
    )
    key(
        "Cloak",
        Q(
            X,
            0.103
            + 0.076 * breath
            + 0.319 * step
            + 0.184 * inhale
            + 0.119 * vent
            + 0.189 * hit
            + 0.234 * trace
            + 0.061 * bow,
        ),
    )
    key(
        "Line",
        Q(
            X,
            0.027
            + 0.099 * breath
            - 0.326 * step * cos(p)
            + 0.237 * inhale
            - 0.981 * vent
            + 0.228 * hit
            - 0.372 * trace
            - 0.164 * bow,
        ),
    )
    key(
        "Hammer",
        Q(
            X,
            0.018 * sin(p)
            - 0.033 * step * cos(p)
            + 0.016 * inhale
            - 0.032 * vent
            - 0.059 * hit
            + 0.077 * trace,
        ),
    )
    key(
        "Rook",
        Q(
            Z,
            -0.361
            + 0.287 * sin(p)
            + 0.173 * step * cos(p)
            - 0.192 * inhale
            + 0.233 * vent
            + 0.348 * hit
            - 1.726 * trace,
        )
        @ Q(
            Y,
            0.021 * cos(p)
            + 0.079 * step
            - 0.181 * inhale
            + 0.173 * vent
            - 0.153 * hit
            + 0.155 * listen
            + 0.174 * bow,
        ),
    )
    key(
        "Beak",
        Q(
            Y,
            0.046
            + 0.029 * cos(3 * p)
            + 0.266 * inhale
            + 0.093 * vent
            + 0.089 * step
            + 0.261 * hit
            + 0.249 * listen
            + 0.06 * kneel,
        ),
    )
    for s in sides:
        key(
            f"Pinion.{s}",
            Q(
                X,
                -s
                * (
                    0.146
                    + 0.089 * breath
                    + 0.337 * step
                    + 0.579 * inhale
                    + 0.717 * vent
                    + 0.478 * hit
                    + 0.579 * trace
                    + 0.14 * bow
                    + (step + listen + sweep) * 0.416 * sin(4 * p)
                ),
            )
            @ Q(
                Y,
                -0.046 * breath
                + 0.073 * step
                - 0.33 * vent
                + 0.219 * hit
                - 0.283 * trace,
            ),
        )
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.024
                + 0.018 * breath
                - 0.329 * step * max(0, cos(p) * s)
                - 0.137 * vent
                - 0.091 * hit
                - 0.072 * trace
                - 0.183 * kneel,
            )
            @ Q(Y, -s * (0.018 + 0.029 * step + 0.068 * inhale + 0.081 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.021 * breath
                + 0.037 * step * cos(p)
                + 0.051 * inhale
                - 0.046 * vent
                + 0.087 * hit
                - 0.091 * listen
                + 0.024 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                -0.156
                + 0.037 * breath
                - 0.044 * step
                - 0.127 * inhale
                + 0.115 * vent
                + 0.065 * hit
                - 0.101 * trace,
            ) @ Q(
                X,
                0.065
                + 0.045 * breath
                + 0.123 * step * cos(p)
                - 0.618 * inhale
                + 1.527 * vent
                - 0.311 * hit
                + 0.371 * trace
                + 0.219 * kneel,
            )
            target = h + V(
                (
                    -0.016 * breath
                    - 0.041 * step
                    - 0.128 * inhale
                    + 0.357 * vent
                    + 0.084 * hit
                    - 0.036 * trace,
                    -0.018 * breath
                    - 0.104 * step * cos(p)
                    + 0.227 * inhale
                    - 0.644 * vent
                    + 0.049 * hit
                    - 0.146 * trace
                    - 0.128 * bow,
                    0.013 * cos(p)
                    + 0.151 * step
                    + 0.513 * inhale
                    + 0.194 * vent
                    + 0.139 * hit
                    + 0.115 * trace
                    - 0.076 * kneel,
                )
            )
        else:
            hand = Q(
                X,
                0.017
                + 0.034 * breath
                - 0.097 * step * cos(p)
                - 0.081 * inhale
                + 0.067 * vent
                + 0.063 * hit
                + 0.048 * listen
                + 0.057 * kneel,
            )
            target = h + V(
                (
                    0.031 * breath
                    + 0.042 * step
                    + 0.103 * inhale
                    + 0.125 * vent
                    - 0.046 * hit
                    - 0.107 * trace,
                    -0.025 * breath
                    + 0.123 * step * cos(p)
                    - 0.153 * inhale
                    + 0.315 * vent
                    + 0.073 * hit
                    - 0.047 * trace
                    - 0.097 * bow,
                    0.031 * cos(p)
                    + 0.076 * step
                    + 0.203 * inhale
                    - 0.238 * vent
                    + 0.167 * hit
                    + 0.244 * trace
                    - 0.269 * bow,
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
