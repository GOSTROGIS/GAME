"""Brammel Bow • Keeper of rejected goods. Blender 4.3 -- model.glb."""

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
    "Brammel Bow", bpy.data.armatures.new("The Vigil of Cold Ash")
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
rng = random.Random(83463)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.117, 1.889))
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
    shoulder = V((s * 0.339, 0, 1.668))
    elbow = V((s * 0.532, -0.064, 1.348))
    wrist = V((-0.579, -0.354, 1.683)) if s < 0 else V((0.314, -0.472, 1.336))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.059 * Z, f"Hand.{s}")
    joint(
        f"Cord.{s}",
        V((s * 0.173, -0.339, 1.127)),
        V((s * 0.178, -0.394, 0.881)),
        "Root",
    )
grip = {s: arms[s][2] + 0.074 * F for s in sides}
joint("Tags", grip[-1], grip[-1] - 0.193 * Z, "Hand.-1")
for j in range(3):
    q = grip[-1] - 0.308 * Z + 0.048 * (j - 1) * X
    joint(f"Garland.{j}", q, q - 0.261 * Z, "Tags")
bundle = grip[1] + 0.161 * X + 0.129 * Y + 0.033 * Z
joint("Blanket", grip[1], bundle, "Hand.1")
joint("Drape", bundle - 0.181 * Z, bundle - 0.482 * Z, "Blanket")

mesh.sculpt()
panel = mesh.front = paint(
    "Ash quilt",
    Path(__file__).resolve().parents[3] / "site/factions/cinder_vigil/brammel_bow.png",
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


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Unlit eye", (0.092, 0.063, 0.03), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.041, 0.026, 0.017))
leather = finish("Saddle hide", (0.041, 0.027, 0.019))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.439, 0.198, 0.037), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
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


skin = finish("Salt skin", (0.187, 0.096, 0.057))
blush = finish("Warm ochre", (0.209, 0.115, 0.079))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Black ash", (0.017, 0.009, 0.005))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000626


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 91, -104, 91),
    (-242, 157, -96, 112),
    (-207, 184, -63, 149),
    (-173, 187, -38, 175),
    (-121, 193, -17, 195),
    (-79, 198, -6, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 169, 17, 197),
    (234, 123, 24, 151),
    (271, 66, 24, 81),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the keeper’s broken nose and broad double chin.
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
    x0 = x
    x_shift = 19 * g(0, z + 58, 45, 43) - 8 * g(0, z - 5, 22, 36)
    x = abs(x)
    f = -11 * g(x - 113, z + 62, 56, 42) + -3 * g(x - 128, z + 133, 39, 46)
    f += 27 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 51 * g(x0 + x_shift, z + 38, 33, 52)
        + 49 * g(x0 + x_shift, z + 85, 47, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 1.3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 1.84 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 1 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 0.7 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 0.04 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.22 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 7 * g(x - 37, z + 80, 31, 21) + 5 * g(x, z + 85, 47, 39)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Brammel. Fine pores and liver spots wrap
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


tone = np.random.default_rng(8811).normal(0.907, 0.061, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.313 * dapple(80, 2, 61, 39)
)
tone -= 0.07 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.009
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(156):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
edge = np.abs(x) / np.maximum(1, np.array([section(v)[0] for v in z[:, 0]])[:, None])
stubble = np.clip((-z - 209 + 168 * edge**1.81) / 32, 0, 1) * np.clip(
    1.62 * np.cos(a), 0, 1
)
tone *= 1 - 0.332 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.467, 0.311, 0.218]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Brammel • cheeks", width=W, height=D)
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
oval(head - 0.176 * Z, 0.083 * X, 0.081 * Y, 0.152 * Z, skin, torso, 26, 17)
sun = finish("Shop lamp", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Coal", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-11.9 + 27.3 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.009, 0.504)
    for r, d, m in [
        (0.0097, 0.0027, eye),
        (0.0051, 0.0038, sable),
    ]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00152, H, pearl)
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
    for i in range(33):
        x = 16 + i * 3.51
        z = 17 + 29 * i / 25 + 13 * sin(pi * i / 27) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0026 * (1.021 - t),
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
    for i in [0]:
        tube(
            lambda t: facepos(s * (39 + 82 * t), -12 - i * 11 - 23 * sin(pi * t), 1),
            lambda t: 0.0006 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 31, -102, 3), 0.005 * X, 0.002 * F, 0.0022 * Z, umber, H)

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
    x = 156 * (u - 0.5)
    z = (
        -168
        - (15 + 2 * (2 * u - 1)) * abs(2 * u - 1) ** 2
        + ((5 if k else -6) * sin(pi * u) * (1 - v))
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
rgba[:, :, :3] = np.array([0.437, 0.279, 0.213]) + grad * np.array(
    [-0.051, -0.093, -0.059]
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
tar = finish("Pitch", (0.018, 0.014, 0.012))
hemp = finish("Hemp", (0.222, 0.142, 0.076))
pale = finish("Hemp fibre", (0.328, 0.236, 0.142))
soot = finish("Charcoal", (0.014, 0.011, 0.009))
patina = finish("Copper loop", (0.469, 0.216, 0.083), 0.69, 0.294)
scar = finish("Spar cut", (0.328, 0.13, 0.088))
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)


def gem(c, r, w, m, n, k):
    oval(c, r * X, r * Y, r * Z, m, w, n, k)


tar = finish("Hollow", (0.018, 0.011, 0.009))
gilt = finish("Rejected", (0.482, 0.229, 0.049), 0.713, 0.391)
moss = finish("Speck", (0.057, 0.041, 0.019))
ochre = finish("Mustard", (0.304, 0.093, 0.014))
ash = finish("Hearth ash", (0.154, 0.126, 0.094))
verm = finish("Brick wadding", (0.136, 0.029, 0.006))
linenLight = finish("Tie", (0.372, 0.266, 0.147))
ink = finish("Midnight", (0.009, 0.011, 0.031))
oval(head + 0.063 * Y + 0.109 * Z, 0.134 * X, 0.146 * Y, 0.092 * Z, hair, H, 28, 17)
for i in range(181):
    a = rand(0, tau)
    u = rand(0.237, 1.517)
    d = X * sin(a) + F * cos(a)
    p = head + 0.052 * Y + 0.089 * Z + 0.146 * d * sin(u) + 0.091 * cos(u) * Z

    def curl(t):
        k = t * tau * 1.267 + a
        return p + 0.015 * Z * sin(k) + 0.018 * X * cos(k) + 0.014 * Y * sin(k + a)

    tube(curl, 0.012, H, rng.choice([hair, tar, sable]), 15, 5)
for s in sides:
    for i in range(32):
        p = (
            head
            + rand(0.109, 0.121) * s * X
            + rand(0.034, 0.076) * F
            + rand(-0.067, 0.093) * Z
        )
        q = p - 0.042 * Z + 0.017 * F
        arc(
            [
                p,
                p + 0.019 * s * X + 0.009 * F,
                q,
                q + 0.012 * s * X + 0.019 * F,
                q - 0.012 * Z,
            ],
            0.009,
            H,
            hair if i % 6 else ash,
            11,
            5,
        )
for i in range(132):
    a = rand(0, tau)
    r = rand(31, 47)
    gem(
        facepos(sin(a) * r, 99 + cos(a) * r, 1),
        rand(0.001, 0.0033),
        H,
        tar if i % 4 else moss,
        6,
        4,
    )
for i in range(11):
    arc(
        [
            facepos(-14 + i * 2, 21, 1.7),
            facepos(-9 + i * 2, 36, 3.1),
            facepos(-4 + i * 2, 41, 1.9),
        ],
        0.0016,
        H,
        hair,
        6,
        4,
    )
# Taper the curled hairline down the nape, blending into the sideburns.
oval(head + 0.069 * Y + 0.034 * Z, 0.129 * X, 0.128 * Y, 0.109 * Z, hair, H, 24, 16)
for j in range(6):
    for i in range(17):
        a = pi * 0.454 + (i + 0.34 * (j % 2)) * pi * 0.068
        n = X * sin(a) + F * cos(a)
        u = X * cos(a) - F * sin(a)
        p = head + 0.061 * Y + (0.105 - 0.027 * j) * Z + (0.141 - 0.002 * j) * n

        def nape(t):
            k = 8 * t + 1.32 * i + 0.63 * j
            return (
                p + 0.022 * cos(k) * u + 0.019 * sin(k) * Z + 0.014 * sin(2 * k + a) * n
            )

        tube(nape, 0.0115, H, hair if (i + j) % 4 else tar, 14, 5)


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
    fold = (
        0.033 * sin(pi * u)
        + 0.018 * sin(a * 12 + 0.4 * u) ** 2
        + 0.015 * sin(u * 6 * pi + 0.4 * cos(4 * a)) ** 2
        + extra
    )
    return V(
        (
            (x * 1.347 + fold) * sin(a),
            -(y * 1.459 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(454 + 114 * sin(tau * v * 2), 582 - 369 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(439 + 66 * t, 571 + 15 * v)),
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


def quilt(t, v, d=0):
    a = tau * v
    k = (
        0.369
        + 0.105 * t
        + 0.024 * sin(12 * a + 0.314 * t) ** 2
        + 0.013 * sin(6 * pi * t + 0.341 * sin(a * 5)) ** 2
        + d
    )
    return V(
        (
            k * sin(a),
            -(k - 0.044) * cos(a),
            1.187 - 0.657 * t + 0.031 * t * sin(7 * a) + 0.024 * t * cos(16 * a),
        )
    )


def hw(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.473) * ease(abs(sin(tau * v)) * 3.61),
    )


grid(
    42,
    102,
    lambda t, v: (
        quilt(t, v),
        hw(t, v),
        uv(378 + 121 * sin(tau * v * 4), 682 + 426 * t),
    ),
    panel,
)
for i in range(24):
    v = i / 24
    tube(lambda t: quilt(t, v), 0.004, lambda t: hw(t, v), verm, 28, 5)
    tube(
        lambda t: jerkin(0.227 + t * 0.674, v * tau, 0.002),
        0.004,
        lambda t: jw(0.227 + t * 0.674),
        verm,
        28,
        5,
    )
for i in range(6):
    t = 0.102 + i * 0.149
    stitch(lambda v: quilt(t, v, 0.002), lambda v: hw(t, v), ochre, 103, 0.0012)
    u = 0.233 + i * 0.115
    stitch(lambda v: jerkin(u, v * tau, 0.003), jw(u), ochre, 103, 0.0012)
    for s in sides:
        a = jerkin(u, s * 0.112, 0.026)
        b = jerkin(u, -s * 0.112, 0.026)
        arc(
            [a, a - 0.012 * Z + 0.011 * F, b + 0.009 * Z + 0.011 * F, b],
            0.006,
            jw(u),
            linenLight,
        )


def ruff(t, v):
    a = tau * v
    p = jerkin(
        0.899 - 0.128 * t - 0.160 * max(0, cos(a)) ** 4,
        a,
        0.026 + 0.056 * t + 0.005 * sin(32 * a),
    )
    return p + (0.061 * cos(t * 1.91) - 0.056 * max(0, cos(a))) * Z


grid(
    19,
    88,
    lambda t, v: (ruff(t, v), torso, uv(492 + 49 * sin(v * tau * 3), 201 + 65 * t)),
    panel,
)
for i in range(36):
    tube(lambda t: ruff(t, i / 36), 0.003, torso, verm)
tube(lambda t: ruff(0.963, t), 0.012, torso, verm, 91)


def belt(t, d):
    return jerkin(0.229 + d, t * tau, 0.056)


leather_band(belt, lambda t: waist, 0.109)
buckle(belt(0.019, 0) + 0.019 * F, 0.018, waist, 0.057)
for s in sides:
    w = group(f"Cord.{s}")
    for j in range(3):
        p = V((s * (0.111 + 0.067 * j), -0.394 + 0.031 * j, 1.127))
        q = p - (0.219 + 0.061 * cos(j * 2 + s)) * Z - 0.066 * Y
        arc(
            [
                belt(s * (0.043 + j * 0.026), 0),
                p,
                p + 0.012 * s * X - 0.072 * Z,
                q,
                q - 0.022 * X,
                p,
            ],
            0.009,
            w,
            linenLight if j % 2 else verm,
            21,
        )
        ring(p, 0.021 * X, 0.029 * Z, 0.006, w, gilt, 14)
        for k in range(3):
            ring(q + 0.009 * k * Z, 0.02 * X, 0.021 * Y, 0.006, w, thread, 11)
        if j == 1:
            oval(q - 0.056 * Z, 0.037 * X, 0.006 * Y, 0.061 * Z, brass, w, 11, 6)
        else:
            for k in range(11):
                arc(
                    [q, q + rand(-0.031, 0.031) * X - rand(0.051, 0.117) * Z],
                    0.004,
                    w,
                    linenLight if j else verm,
                    5,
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

    limit = 0.517 if upper.startswith("Arm") else 1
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
        [0.113, 0.145, 0.154, 0.138, 0.119, 0.092, 0.067, 0.066, 0.049],
        lambda u, v: uv(231 + 16 * sin(tau * v), 1131 + 159 * u),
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
                0.096 * sin(a) * q,
                -(0.171 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 1461 - 79 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.094 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (259, 1436))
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
        [0.133, 0.156, 0.143, 0.153, 0.127, 0.117, 0.076, 0.079, 0.058],
        lambda t, v: uv(132 + 55 * sin(v * tau * 3), 242 + 162 * t),
    )

    # Channeled padded shoulders continue the quilt over the armhole.
    def cap(t, v):
        d = (a - k).normalized()
        return sleeve(0.046, v).lerp(a, t) + d * (
            0.141 * sin(pi * t * 0.5) + 0.006 * cos(tau * 12 * v) * sin(t * pi)
        )

    grid(
        11,
        49,
        lambda t, v: (
            cap(t, v),
            group(upper),
            uv(447 + 78 * sin(2 * tau * v), 271 - 57 * t),
        ),
        panel,
    )
    tube(lambda v: cap(0.07, v), 0.011, group(upper), verm, 47)
    stitch(lambda v: cap(0.121, v), group(upper), linenLight, 47, 0.0016)
    for i in range(12):
        tube(lambda t: cap(t, i / 12), 0.004, group(upper), verm, 14, 5)
    for j in range(3):
        tube(
            lambda v: sleeve(0.374 + 0.056 * j, v),
            0.024,
            group(upper),
            panel,
            47,
            6,
            lambda t, v: uv(114 + 48 * sin(tau * t), 251 + 119 * v),
        )
    w = group(f"Hand.{s}")
    c = grip[s]
    oval(h + 0.022 * F, 0.062 * X, 0.064 * Y, 0.063 * Z, skin, w)
    for i in range(4):
        q = c + (0.047 - 0.031 * i) * Z
        if s < 0:
            arc(
                [
                    q - 0.031 * X - 0.061 * F,
                    q - 0.047 * X,
                    q - 0.018 * X + 0.031 * F,
                    q + 0.029 * X + 0.037 * F,
                    q + 0.036 * X + 0.021 * F,
                ],
                0.016,
                w,
                skin,
                17,
                8,
            )
        else:
            arc(
                [
                    q + 0.012 * X - 0.054 * F,
                    q + 0.046 * F,
                    q - 0.049 * X + 0.071 * F,
                    q - 0.079 * X + 0.041 * F,
                ],
                0.016,
                w,
                skin,
                17,
                8,
            )
    arc(
        [
            h,
            h + 0.052 * Z,
            c - 0.016 * s * X + 0.059 * Z,
            c - 0.041 * s * X + 0.018 * Z + 0.026 * F,
        ],
        lambda t: 0.022 - 0.007 * t,
        group(f"Thumb.{s}"),
        skin,
        12,
    )
w = group("Tags")
p = grip[-1]
arc([p + 0.066 * Z, p - 0.189 * Z], 0.024, w, leather, 15, 9)
q = p - 0.193 * Z
ring(q, 0.087 * X, 0.096 * Z, 0.012, w, gilt)
ring(q + 0.074 * Z, 0.027 * X, 0.026 * Y, 0.009, w, edge)
for j in range(3):
    w = group(f"Garland.{j}")
    for k in range(5):
        a = tau * k / 5
        d = cos(a) * F + sin(a) * X
        u = d.cross(Z)
        c = q + 0.051 * (j - 1) * X - 0.066 * Z
        n = 3 + (j + k) % 3
        for l in range(n):
            r = c - 0.069 * l * Z + 0.027 * l * d + 0.016 * sin(j * 4 + l) * X
            ring(r, 0.027 * (u if l % 2 else d), 0.049 * Z, 0.005, w, brass, 11, 5)
            if l > 0:
                t = r + 0.051 * d - 0.059 * Z
                oval(
                    t,
                    0.039 * u,
                    0.006 * d,
                    0.053 * Z,
                    gilt if k % 2 else brass,
                    w,
                    12,
                    6,
                )
                gem(t + 0.029 * Z, 0.01, w, edge, 7, 5)
                arc([r, t + 0.029 * Z], 0.005, w, gilt)


# Relief portraits sit inside the folds. Their eyes close toward the hems.
def cloth(t, v):
    a = tau * v
    k = (
        0.171
        + 0.049 * sin(pi * t * 3 + 0.8)
        + 0.021 * cos(a * 5 + t * 5)
        + 0.009 * cos(11 * a + t * 4)
    )
    return bundle + V(
        (
            k * sin(a) + 0.073 * t,
            -k * cos(a),
            0.327 - 0.944 * t + 0.044 * t * cos(a * 4),
        )
    )


def lw(t):
    return mix("Blanket", "Drape", ease((t - 0.444) / 0.172))


grid(
    55,
    56,
    lambda t, v: (cloth(t, v), lw(t), uv(791 + 94 * sin(v * tau * 3), 239 + 714 * t)),
    panel,
)
for j in [0, 1]:
    c = bundle + 0.073 * j * X + (0.327 - 0.944 * j) * Z

    def gather(t, v):
        lift = (0.073 + 0.017 * cos(5 * tau * v + t * 4)) * sin(
            (1 - t) * pi / 2
        ) + 0.008 * sin(t * 19 + tau * v)
        return c.lerp(cloth(j, v), t) + (1 - j * 2) * lift * t**0.339 * Z

    grid(
        19,
        56,
        lambda t, v: (
            gather(t, v),
            lw(j),
            uv(701 + 19 * sin(tau * v * 4), 819 + 63 * t),
        ),
        panel,
    )
    for i in [0, 1]:
        tube(
            lambda t: gather(0.801 - 0.413 * i + 0.051 * cos(tau * t * 4), t),
            0.005,
            lw(j),
            ink if i else thread,
            63,
            6,
        )
    stitch(lambda t: gather(0.971, t), lw(j), brass, 63, 0.0024)
for j in range(4):
    for k in range(16):
        t = 0.037 + k * 0.058
        p = cloth(t, 0.143 + j * 0.25 + 0.036 * sin(12 * t))
        q = cloth(t + 0.054, 0.143 + j * 0.25 + 0.036 * sin(12 * (t + 0.054)))
        arc([p, q], 0.002, lw(t), brass, 6)
        oval(p, 0.007 * X, 0.008 * Y, 0.019 * Z, gilt, lw(t), 7, 5)
for j in range(3):
    w = lw([0.136, 0.281, 0.711][j])
    p = cloth([0.136, 0.281, 0.711][j], [0.937, 0.034, 0.994][j]) + 0.008 * F
    a = [-0.376, 0.291, 0.148][j]

    def dream(t, v):
        x = 0.067 * sin(tau * v) * sin(pi * t)
        z = 0.083 * cos(pi * t)
        y = (
            0.041 * cos(tau * v) * sin(pi * t)
            + 0.028 * g(x, z + 0.011, 0.011, 0.029)
            + 0.007 * g(abs(x) - 0.026, z - 0.023, 0.022, 0.011)
        )
        return p + Q(Y, a) @ V((x, -y, z))

    grid(
        23,
        32,
        lambda t, v: (
            dream(t, v),
            w,
            uv(
                [804, 879, 722][j] + 337 * (dream(t, v).x - p.x),
                [301, 389, 654][j] - 487 * (dream(t, v).z - p.z),
            ),
        ),
        panel,
    )
    for s in sides:
        tube(
            lambda t: dream(0.469 + 0.012 * sin(pi * t), s * (0.026 + 0.079 * t))
            + 0.002 * F,
            0.0019,
            w,
            ink,
            12,
            4,
        )
    tube(
        lambda t: dream(0.631 + 0.009 * cos(pi * t * 2), 0.102 * (t - 0.5)) + 0.002 * F,
        0.0016,
        w,
        tar,
        12,
        4,
    )

mesh.finish("The three sleepers")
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
        -0.012
        + 0.052 * breath
        + 0.069 * step * cos(p)
        - 0.348 * inhale
        + 0.291 * vent
        - 0.221 * hit
        + 0.224 * trace,
    ) @ Q(
        X,
        0.029
        + 0.023 * cos(p)
        + 0.051 * step
        - 0.184 * inhale
        + 0.187 * vent
        - 0.215 * hit
        + 0.142 * back
        + 0.317 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.017
            + 0.069 * breath
            + 0.331 * inhale
            - 0.275 * vent
            + 0.177 * hit
            + 0.412 * trace,
        )
        @ Q(X, 0.093 + 0.043 * cos(p) - 0.098 * inhale - 0.082 * trace + 0.343 * bow),
    )
    key(
        "Blanket",
        Q(
            X,
            0.069 * breath
            + 0.121 * step * cos(p)
            + 0.156 * inhale
            - 0.092 * vent
            - 0.147 * hit
            - 0.293 * trace,
        ),
    )
    key(
        "Drape",
        Q(
            X,
            -0.033
            - 0.062 * breath
            - 0.184 * step * cos(p)
            - 0.177 * inhale
            + 0.121 * vent
            + 0.136 * hit
            - 0.416 * trace,
        )
        @ Q(
            Y,
            0.037 * sin(2 * p)
            + 0.071 * step
            - 0.142 * inhale
            + 0.076 * vent
            + 0.097 * hit
            - 0.067 * bow,
        ),
    )
    key(
        "Tags",
        Q(
            X,
            0.031 * breath
            - 0.044 * step * cos(p)
            + 0.038 * inhale
            - 0.042 * vent
            + 0.076 * hit
            - 0.057 * trace,
        ),
    )
    for j in range(3):
        key(
            f"Garland.{j}",
            Q(
                X,
                -0.044
                + 0.172 * sin(2 * p + j * 0.466)
                - 0.109 * step * cos(p + 0.25 * j)
                + 0.511 * inhale
                - 0.212 * vent
                + 0.081 * hit
                - 0.157 * trace
                - 0.125 * bow,
            )
            @ Q(
                Y,
                0.046 * breath
                + 0.081 * step * cos(p)
                + 0.134 * inhale
                - 0.161 * vent
                + 0.102 * hit
                - 0.113 * trace,
            ),
        )
    for s in sides:
        key(
            f"Cord.{s}",
            Q(
                X,
                -0.021
                + 0.054 * breath
                - 0.264 * s * step * cos(p)
                - 0.114 * inhale
                - 0.141 * vent
                + 0.159 * hit
                - 0.097 * trace
                - 0.126 * kneel,
            ),
        )
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.019
                + 0.012 * breath
                - 0.314 * step * max(0, cos(p) * s)
                - 0.143 * vent
                - 0.071 * hit
                - 0.093 * trace
                - 0.198 * kneel,
            )
            @ Q(Y, -s * (0.016 + 0.026 * step + 0.048 * inhale + 0.066 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.019 * breath
                + 0.037 * step * cos(p)
                + 0.059 * inhale
                - 0.061 * vent
                + 0.076 * hit
                - 0.091 * listen
                + 0.027 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                0.029
                + 0.051 * breath
                - 0.034 * step
                + 0.493 * inhale
                - 0.134 * vent
                + 0.133 * hit
                + 0.087 * trace,
            ) @ Q(
                X,
                0.071
                + 0.061 * breath
                - 0.221 * step * cos(p)
                + 0.635 * inhale
                - 1.603 * vent
                + 0.293 * hit
                - 0.274 * trace
                - 0.081 * kneel,
            )
            target = h + V(
                (
                    -0.023 * breath
                    - 0.074 * step
                    - 0.167 * inhale
                    + 0.418 * vent
                    - 0.071 * hit
                    - 0.036 * trace,
                    -0.033 * breath
                    - 0.153 * step * cos(p)
                    + 0.34 * inhale
                    - 0.641 * vent
                    + 0.197 * hit
                    - 0.168 * trace
                    - 0.076 * bow,
                    0.018
                    + 0.018 * cos(p)
                    + 0.083 * step
                    + 0.236 * inhale
                    - 0.239 * vent
                    + 0.132 * hit
                    + 0.118 * trace
                    - 0.083 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                0.082
                + 0.032 * breath
                - 0.053 * step * cos(p)
                - 0.171 * inhale
                + 0.172 * vent
                + 0.113 * hit
                - 0.141 * trace
                + 0.066 * kneel,
            )
            target = h + V(
                (
                    0.029 * breath
                    + 0.076 * step
                    + 0.091 * inhale
                    + 0.366 * vent
                    + 0.127 * hit
                    + 0.097 * trace,
                    -0.023 * breath
                    + 0.073 * step * cos(p)
                    + 0.109 * inhale
                    - 0.071 * vent
                    + 0.057 * hit
                    - 0.291 * trace
                    - 0.114 * bow,
                    0.033
                    + 0.022 * breath
                    + 0.087 * step
                    + 0.114 * inhale
                    + 0.098 * vent
                    + 0.136 * hit
                    + 0.225 * trace
                    - 0.073 * kneel,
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
