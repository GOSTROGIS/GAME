"""Sivert Coil • Cabin boy. Blender 4.3 -- model.glb."""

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
    "Sivert Coil", bpy.data.armatures.new("The Rime Lanterns")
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
rng = random.Random(211793)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.031, 1.918))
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
    shoulder = V((s * 0.257, 0, 1.635))
    elbow = V(
        (
            s * 0.461 if s < 0 else 0.351,
            -0.086 if s < 0 else 0,
            1.567 if s < 0 else 1.297,
        )
    )
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.481, -0.346, 1.946)) if s < 0 else V((0.466, -0.274, 1.083))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.071 * Z, f"Hand.{s}")
grip = arms[-1][2] - 0.035 * Z + 0.051 * F
shaft = arms[1][2] + 0.054 * F
joint("Lantern", grip, grip - 0.433 * Z, "Hand.-1")
joint("Ice", grip - 0.146 * Z, grip - 0.316 * Z, "Lantern")
joint("Oar", shaft, shaft - 0.895 * Z, "Hand.1")
joint("Cap", head + 0.108 * Z, head + 0.201 * X + 0.118 * Z, "Head")
joint("Streamer", chest + 0.166 * Y + 0.293 * Z, chest + 0.591 * Y + 0.224 * Z, "Chest")
joint("Coil", V((-0.144, -0.196, 1.195)), V((-0.133, -0.234, 0.835)), "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Waxed storm cloth",
    Path(__file__).resolve().parents[3] / "site/factions/rime_watch/sivert_coil.png",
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
eye = finish("Unlit eye", (0.041, 0.087, 0.112), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.106, 0.067, 0.038))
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


skin = finish("Salt skin", (0.254, 0.138, 0.091))
blush = finish("Warm ochre", (0.209, 0.115, 0.079))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Black ash", (0.014, 0.013, 0.014))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.151, 0.129, 0.118))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000554


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 77, -111, 98),
    (-242, 116, -94, 112),
    (-207, 147, -67, 149),
    (-173, 151, -41, 175),
    (-121, 154, -27, 195),
    (-79, 163, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the sailor’s crooked grin and cleft chin.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 8 * g(x - 128, z + 133, 39, 46)
    f += 27 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 44 * g(x, z + 41, 24, 52)
        + 38 * g(x, z + 87, 37, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 1.3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 14 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.18 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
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


# Fit a separate complexion atlas to Sivert. Fine pores and liver spots wrap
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
tone *= 1 - 0.471 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.506, 0.358, 0.274]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Sivert • cheeks", width=W, height=D)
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
            -8 + 11 * u + sin(pi * u) * (-10.8 + 27 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.495 + s * 0.012, 0.489)
    for r, d, m in [
        (0.0095, 0.0029, eye),
        (0.0054, 0.0042, sable),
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
        z = 26 + 21 * sin(i * pi / 23) + i * 0.47 + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0022 * (1.021 - t),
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
    x = 148 * (u - 0.5)
    z = (
        -168
        + (16 + 9 * (2 * u - 1)) * abs(2 * u - 1) ** 2
        + ((12 if k else -11) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((29 if k else -31) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (11.2 + 5.6 * sin(pi * v) - 12.5 * v**3))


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
penny = finish("Amber sap", (0.603, 0.193, 0.026), 0.211, 0.219, 0.207)
chestnut = finish("September chestnut", (0.086, 0.031, 0.009), 0.039, 0.699)
mahogany = finish("Woodsmoke", (0.027, 0.01, 0.007), rough=0.811)
silk = finish("Bittersweet", (0.259, 0.052, 0.013), 0.027, 0.693)
rag = finish("Ash velvet", (0.021, 0.016, 0.014), rough=0.867)
alloy = finish("Milestone pin", (0.364, 0.344, 0.279), 0.761, 0.318)
wool = finish("Brick red", (0.163, 0.016, 0.012), rough=0.871)
navy = finish("Sea wool", (0.012, 0.017, 0.026))
cotton = finish("Unbleached canvas", (0.268, 0.207, 0.132))
enamel = finish("Chipped ivory", (0.417, 0.339, 0.238))
rime = finish("Rime", (0.267, 0.319, 0.379), rough=0.439)
# Six individual incisors. The second front tooth has a clipped outer corner.
for j in range(6):

    def tooth(u, v):
        a = 0.183 + 0.108 * j + 0.096 * u
        f = 0.574 if j != 3 else 0.594 - 0.469 * max(0, 2 * u - 1)
        return mouth(a, 0, 1).lerp(mouth(a, 0, 0), v * f) + F * (
            0.00012 + 0.0012 * sin(pi * u)
        )

    grid(9, 7, lambda u, v: (tooth(u, v), H, (u, v)), enamel)
for j in range(3):
    x = 41 + j * 14
    tube(
        lambda t: facepos(x + t * 9, -172 + j * 6 - 28 * t, 4 * sin(pi * t)),
        0.00091,
        H,
        tar,
        7,
    )
# Fine black stubble around the chin and brine-darkened hair.
for s in sides:
    for j in range(175):
        x = rand(4, 89)
        z = rand(-247, -205)
        p = facepos(s * x, z, 0.6)
        tube(lambda t: p + 0.0017 * t * F - 0.0032 * t * Z, 0.00056, H, soot, 3, 3)
    for i in range(31):
        a = 0.813 + 2.299 * i / 31
        p = head + 0.098 * sin(a) * s * X + 0.129 * cos(a) * F + 0.094 * Z
        c = head + 0.119 * sin(a) * s * X + 0.142 * cos(a) * F + 0.023 * Z
        q = head + 0.124 * sin(a) * s * X + 0.136 * cos(a) * F - rand(0.033, 0.159) * Z
        for j in range(3):

            def strand(t):
                return path([p, c, q], t) + V(
                    (
                        sin(13 * t + 3 * a + j * 0.27) * 0.014,
                        0.011 * cos(13 * t + a + j * 0.641),
                        0.008 * sin(12 * t + j * 0.46),
                    )
                )

            tube(
                strand,
                lambda t: (0.011 if j == 0 else 0.003) * (1 - t**2.38),
                H,
                hair if j % 2 else tar,
                17,
                5,
            )
    for i in range(5):
        x = s * (12 + 22 * i)
        tube(
            lambda t: facepos(
                x + 17 * sin(t * 9 + i),
                155 - (74 + 21 * sin(i)) * t - 23 * sin(pi * t),
                11 + 7 * sin(7 * t),
            ),
            lambda t: 0.004 * (1 - t * t),
            H,
            hair,
            19,
            5,
        )
oval(head + 0.114 * Z, 0.139 * X, 0.157 * Y, 0.095 * Z, wool, H, 33, 17)
for j in range(7):

    def cuff(t):
        return head + V(
            (
                0.128 * sin(t * tau),
                -0.142 * cos(t * tau),
                0.069 + 0.006 * j + 0.019 * cos(t * tau) + 0.004 * sin(71 * t),
            )
        )

    tube(cuff, 0.013, H, wool, 91, 6)
    if j % 3 == 0:
        stitch(
            lambda t: cuff(t) + 0.013 * (X * sin(t * tau) + F * cos(t * tau)),
            H,
            scar,
            68,
            0.0017,
        )
arc(
    [
        head + 0.157 * Z,
        head + 0.117 * X + 0.165 * Z,
        head + 0.213 * X + 0.116 * Z,
        head + 0.256 * X - 0.018 * Z,
    ],
    lambda t: 0.076 * (1.122 - t),
    group("Cap"),
    wool,
    32,
    16,
)
bead(head + 0.256 * X - 0.018 * Z, 0.016, group("Cap"), wool)
for s in sides:
    for i in range(54):
        bead(
            facepos(s * rand(7, 127), rand(-79, -39), 0.7),
            rand(0.00059, 0.00115),
            H,
            fold,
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
            (x * 1.031 + fold) * sin(a),
            -(y * 1.034 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(536 + 24 * sin(tau * v), 763 - 402 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(442 + 75 * t, 519 + 15 * v)),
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


# The waxed right front overlaps the left until it parts at the knee.
def storm(t, v, d=0):
    a = v * tau
    r = (
        0.261
        + 0.173 * t
        + 0.017 * sin(17 * a + 4 * t)
        + 0.012 * sin(23 * a - 7 * t)
        + d
    )
    return V(
        (
            r * sin(a),
            -(r - 0.02) * cos(a) + 0.042 * t,
            1.139 - 0.889 * t + 0.043 * t * sin(7 * a) + 0.022 * sin(29 * a) * t**6,
        )
    )


def wstorm(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v<.5 else -1}",
        ease(t / 0.533) * ease(abs(sin(tau * v)) * 3.6),
    )


grid(
    32,
    117,
    lambda t, v: (
        storm(t, v),
        wstorm(t, v),
        uv(592 + 41 * sin(tau * v * 7), 708 + 526 * t),
    ),
    panel,
)
for s in sides:

    def flap(t, v, r=0):
        return (
            storm(t, (0.018 * t + 0.252 * v) * s, 0.044 - 0.016 * v + r)
            + Z * (0.039 + 0.081 * (s < 0)) * t**3
        )

    w = lambda t: mix("Root", f"Apron.{s}", ease(t / 0.533))
    grid(
        31,
        43,
        lambda t, v: (flap(t, v), w(t), uv(580 + s * (86 * v), 679 + 495 * t)),
        panel,
    )
    tube(lambda t: flap(t, 0), 0.005, w, wood, 41)
    stitch(lambda t: flap(t, 0.009, 0.003), w, pale, 68, 0.0018)
    for j in range(42):
        v = rand(0.013, 0.956)
        bead(flap(1, v), rand(0.002, 0.005), w(1), rime)

    def lapel(t, v):
        return jerkin(
            0.445 + t * 0.469,
            s * (0.068 + t * 0.587 + v * (0.119 + t * 0.633)),
            0.036 + 0.043 * v + 0.039 * sin(t * pi),
        ) + Z * (0.167 * t**4 - 0.097 * v * t)

    grid(
        25,
        24,
        lambda t, v: (lapel(t, v), torso, uv(541 + 29 * v, 704 - 279 * t)),
        panel,
    )
    for i in [0, 1]:
        tube(lambda t: lapel(t, i), 0.005, torso, pale, 27, 5)
    stitch(lambda t: lapel(0.991, t), torso, rime, 27, 0.0022)
for i in range(6):
    c = (
        jerkin(0.622 - i * 0.139, 0.033, 0.059)
        if i < 3
        else storm(0.22 + (i - 3) * 0.19, 0, 0.058)
    )
    w = torso if i < 2 else waist
    if i >= 3:
        w = wstorm(0.22 + (i - 3) * 0.19, 0.026)
    arc([c - 0.053 * X, c + 0.053 * X], 0.009, w, brass)
    for s in sides:
        p = c + 0.058 * s * X
        ring(p, 0.014 * X, 0.023 * Z, 0.004, w, copper, 15, 5)
        bead(p, 0.011, w, patina)


def strap(t, d):
    return jerkin(0.312 + d, tau * t, 0.077)


leather_band(strap, lambda t: waist, 0.103)
buckle(strap(0.019, 0) + 0.017 * F, 0.051, waist, 0.051)
for i in range(7):
    ring(
        head + (0.122 + 0.011 * i) * (-Z),
        (0.11 + 0.003 * i) * X,
        (0.121 + 0.006 * i) * Y,
        0.018,
        torso,
        wool,
        39,
    )


def scarf(t, v):
    return chest + V(
        (
            0.315 * t + 0.106 * sin(5 * t),
            0.117 + 0.519 * t + 0.023 * cos(14 * t + v * 5),
            0.317
            - 0.186 * t
            - 0.093 * v
            + 0.047 * sin(12 * t)
            + t**5 * 0.048 * sin(38 * v),
        )
    )


grid(28, 35, lambda t, v: (scarf(t, v), group("Streamer"), (t, v)), wool)
# A doubled hawser and separate bank of slack at the belt.
for j in range(5):

    def coil(t):
        a = tau * t
        return V(
            (
                -0.19 - 0.052 * sin(a) - 0.019 * j - 0.039 * cos(a),
                0.312 * sin(a) - 0.063 - 0.014 * j,
                1.489 + 0.309 * cos(a) - 0.031 * j,
            )
        )

    for i in range(3):
        tube(
            lambda t: coil(t)
            + 0.009
            * (
                cos(169 * t + i * 2.094) * X
                + sin(169 * t + i * 2.094) * (cos(tau * t) * Z + sin(tau * t) * Y)
            ),
            0.0092,
            torso,
            hemp if i else pale,
            163,
            5,
        )
for j in range(3):
    ring(
        V((-0.174 - j * 0.017, -0.274, 0.939 + 0.033 * j)),
        0.082 * X,
        0.237 * Z,
        0.017,
        group("Coil"),
        hemp,
        43,
        6,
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

    limit = 1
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
        lambda u, v: uv(231 + 16 * sin(tau * v), 834 + 435 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 1461 - 79 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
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
        [0.108, 0.129, 0.119, 0.098, 0.088, 0.091, 0.089, 0.067, 0.047],
        lambda u, v: uv(607 + 27 * sin(v * tau), 796 + 269 * u),
    )
    textile(a, 0.123 * X, 0.132 * Y, 0.121 * Z, group(upper), (586, 792))
    for j in range(3):

        def cape(t, v):
            u = 0.022 + 0.111 * j + 0.172 * t
            c = path([a, k, h], u)
            return c.lerp(sleeve(u, v), 1.064 + 0.462 * t + 0.091 * cos(12 * tau * v))

        grid(
            13,
            34,
            lambda t, v: (
                cape(t, v),
                sw(0.129 + 0.111 * j),
                uv(609 + 37 * cos(tau * v), 1034 - 111 * t),
            ),
            panel,
        )
        stitch(lambda t: cape(0.98, t), sw(0.129 + 0.111 * j), pale, 49, 0.0027)
    for j in range(12):
        t = 0.509 + 0.041 * j
        tube(lambda v: sleeve(t, v), 0.019, sw(t), navy if j % 3 else cotton, 32, 7)
    w = group(f"Hand.{s}")
    oval(h, 0.052 * X, 0.047 * F, 0.063 * Z, skin, w)
    for j in range(4):
        if s < 0:
            p = grip + (0.038 - 0.025 * j) * X
            u = [
                p - 0.041 * F,
                p + 0.024 * Z,
                p + 0.029 * F + 0.024 * Z,
                p + 0.032 * F - 0.016 * Z,
                p + 0.017 * F - 0.03 * Z,
            ]
        else:
            p = shaft + (0.026 - 0.026 * j) * Z
            u = [
                p + 0.046 * X - 0.034 * F,
                p + 0.046 * X + 0.011 * F,
                p + 0.021 * X + 0.044 * F,
                p - 0.014 * X + 0.032 * F,
                p - 0.022 * X + 0.013 * F,
            ]
        arc(u, lambda t: 0.0141 - 0.0046 * t, w, skin, 14, 7)
        for q in u[1:-1]:
            bead(q, 0.014, w, skin)
        oval(u[-1] + 0.009 * F, 0.009 * X, 0.004 * F, 0.008 * Z, blush, w, 9, 6)
    c = shaft if s > 0 else grip
    arc(
        [
            h,
            h - 0.056 * s * X + 0.034 * Z,
            c - 0.048 * s * X + 0.046 * Z,
            c - 0.009 * s * X + 0.048 * Z + 0.021 * F,
        ],
        0.015,
        group(f"Thumb.{s}"),
        skin,
    )
# Foreground oar with a genuine split in the trailing blade.
w = group("Oar")
arc([shaft + 0.373 * Z, shaft - 0.687 * Z], 0.026, w, wood, 23, 13)
bead(shaft + 0.367 * Z, 0.042, w, leather)
for j in range(6):
    ring(shaft + (0.318 - 0.127 * j) * Z, 0.026 * X, 0.026 * Y, 0.004, w, brass)
for s in sides:

    def plank(t, v):
        u = v * tau
        r = 0.024 + 0.029 * ease(t / 0.39)
        return (
            shaft
            - (0.332 + 0.548 * t + t**8 * (0.024 * sin(8 * u) + 0.007 * s)) * Z
            + s * (r + 0.001 + 0.012 * t * t) * X
            + 0.021 * Y * sin(u)
            + r * X * cos(u)
        )

    grid(
        24,
        32,
        lambda t, v: (
            plank(t, v),
            w,
            uv(827 + 43 * t + 39 * cos(v * tau), 1041 + 339 * t),
        ),
        panel,
    )
    for t in [0, 1]:
        grid(
            3,
            32,
            lambda u, v: (
                plank(t, v).lerp(shaft - (0.332 + 0.548 * t) * Z, u),
                w,
                (u, v),
            ),
            wood,
        )
for j in range(5):
    ring(shaft - (0.309 + 0.012 * j) * Z, 0.051 * X, 0.037 * Y, 0.009, w, hemp, 27, 6)
# Blue ice floats above the bronze spill-tray.
w = group("Lantern")
c = grip - 0.293 * Z
ring(grip - 0.059 * Z, 0.079 * X, 0.069 * Z, 0.011, w, iron, 31)
arc([c + 0.172 * Z, c + 0.114 * Z], lambda t: 0.046 + 0.072 * t, w, iron, 13, 17)
for s in sides:
    p = c + s * 0.116 * Z
    ring(p, 0.115 * X, 0.115 * Y, 0.012, w, patina, 28)
    ring(p + 0.015 * s * Z, 0.111 * X, 0.111 * Y, 0.018, w, iron, 28)
for i in range(7):
    a = tau * (i + 0.51) / 7
    d = sin(a) * X + cos(a) * F
    arc(
        [c + 0.098 * d + 0.141 * Z, c + 0.134 * d, c + 0.098 * d - 0.144 * Z],
        0.009,
        w,
        iron,
        19,
    )
    bead(c + 0.133 * d + 0.123 * Z, 0.012, w, brass)
    arc(
        [c + 0.114 * d - 0.117 * Z, c + 0.112 * d - rand(0.157, 0.237) * Z],
        lambda t: 0.012 * (1.02 - t),
        w,
        rime,
        8,
        6,
    )
glacier = finish("Ice lamp", (0.019, 0.317, 0.95), rough=0.284, glow=1.913)
core = finish("Whale oil", (0.168, 0.678, 0.99), rough=0.233, glow=2.334)
w = group("Ice")
for i in range(5):
    d = Q(Z, i * tau / 5) @ X
    p = c + 0.047 * d
    arc(
        [p + 0.032 * d - 0.114 * Z, p - 0.019 * Z, p + 0.024 * d + 0.093 * Z],
        lambda t: 0.042 * sin(pi * t),
        w,
        glacier,
        4,
        4,
    )
oval(c, 0.041 * X, 0.042 * Y, 0.116 * Z, core, w, 6, 5)

mesh.finish("Orders beneath the tongue")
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
        -0.028
        + 0.076 * breath
        + 0.087 * step * cos(p)
        + 0.355 * inhale
        - 0.421 * vent
        + 0.211 * hit
        - 0.272 * trace,
    ) @ Q(
        X,
        0.049
        + 0.022 * cos(p)
        + 0.107 * step
        - 0.157 * inhale
        + 0.236 * vent
        - 0.244 * hit
        + 0.183 * back
        + 0.412 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.183
            + 0.14 * breath
            + 0.287 * inhale
            + 0.278 * vent
            - 0.158 * hit
            - 0.427 * trace,
        )
        @ Q(X, -0.089 + 0.03 * cos(p) - 0.095 * inhale - 0.159 * trace + 0.251 * bow),
    )
    key(
        "Cap",
        Q(
            Y,
            0.039
            + 0.073 * breath
            + 0.128 * step * cos(p)
            - 0.332 * inhale
            + 0.217 * vent
            - 0.179 * hit
            - 0.203 * trace
            + 0.151 * bow,
        ),
    )
    key(
        "Coil",
        Q(
            X,
            -0.093
            + 0.094 * breath
            + 0.325 * step * cos(p)
            - 0.223 * inhale
            - 0.258 * vent
            + 0.164 * hit
            - 0.369 * trace
            - 0.172 * kneel,
        ),
    )
    key(
        "Streamer",
        Q(
            X,
            0.028
            + 0.087 * cos(p)
            - 0.173 * step
            + 0.198 * inhale
            + 0.317 * vent
            - 0.119 * hit
            - 0.167 * trace
            + 0.08 * kneel,
        )
        @ Q(
            Z,
            0.419
            + 0.181 * sin(2 * p)
            + 0.363 * step * cos(p)
            - 0.211 * inhale
            + 0.614 * vent
            + 0.312 * hit
            - 0.453 * trace
            - 0.093 * bow,
        ),
    )
    key(
        "Lantern",
        Q(
            X,
            0.027
            + 0.116 * breath
            + 0.317 * step * cos(p)
            - 0.314 * inhale
            + 0.329 * vent
            - 0.381 * hit
            - 0.217 * trace
            + 0.336 * listen
            - 0.091 * kneel,
        )
        @ Q(
            Y,
            0.127
            + 0.03 * breath
            - 0.053 * step
            + 0.076 * inhale
            + 0.135 * vent
            + 0.084 * hit
            + 0.134 * trace,
        ),
    )
    key(
        "Ice",
        Q(
            Z,
            0.519 * breath
            + 0.134 * step
            - 0.485 * inhale
            + 0.71 * vent
            + 0.398 * hit
            - 0.619 * trace
            + 0.266 * bow,
        ),
    )
    key(
        "Oar",
        Q(
            X,
            0.037 * breath
            + 0.043 * step * cos(p)
            - 0.041 * inhale
            - 0.049 * vent
            + 0.052 * hit
            - 0.087 * trace,
        ),
    )
    for s in sides:
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.023
                + 0.021 * breath
                - 0.337 * step * max(0, cos(p) * s)
                - 0.151 * vent
                - 0.104 * hit
                - 0.117 * trace
                - 0.17 * kneel,
            )
            @ Q(Y, -s * (0.017 + 0.037 * step + 0.031 * inhale + 0.066 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.028 * breath
                + 0.059 * step * cos(p)
                + 0.096 * inhale
                - 0.113 * vent
                + 0.049 * hit
                - 0.084 * listen
                + 0.051 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                -0.018
                + 0.036 * breath
                - 0.026 * step
                - 0.078 * inhale
                + 0.061 * vent
                + 0.068 * hit
                - 0.042 * trace,
            ) @ Q(
                X,
                0.021
                + 0.026 * breath
                + 0.092 * step * cos(p)
                - 0.141 * inhale
                + 0.123 * vent
                - 0.153 * hit
                + 0.115 * trace
                - 0.072 * kneel,
            )
            target = h + V(
                (
                    -0.031 * breath
                    - 0.059 * step
                    - 0.162 * inhale
                    - 0.112 * vent
                    + 0.058 * hit
                    + 0.076 * trace,
                    -0.036 * breath
                    - 0.153 * step * cos(p)
                    - 0.216 * inhale
                    + 0.372 * vent
                    + 0.113 * hit
                    - 0.097 * trace
                    - 0.109 * bow,
                    0.039 * cos(p)
                    - 0.086 * step
                    + 0.096 * inhale
                    - 0.181 * vent
                    - 0.164 * hit
                    + 0.213 * trace
                    - 0.421 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                -0.18
                + 0.037 * breath
                - 0.132 * step
                - 0.711 * inhale
                + 0.154 * vent
                + 0.036 * hit
                + 0.042 * trace,
            ) @ Q(
                X,
                0.053
                + 0.049 * breath
                + 0.146 * step * cos(p)
                + 0.913 * inhale
                - 1.471 * vent
                + 0.481 * hit
                - 0.227 * trace
                - 0.269 * kneel,
            )
            target = h + V(
                (
                    0.026 * breath
                    + 0.072 * step
                    + 0.196 * inhale
                    - 0.319 * vent
                    - 0.061 * hit
                    - 0.067 * trace,
                    -0.024 * breath
                    + 0.086 * step * cos(p)
                    + 0.283 * inhale
                    - 0.687 * vent
                    + 0.118 * hit
                    - 0.169 * trace
                    - 0.091 * bow,
                    0.066
                    + 0.036 * breath
                    + 0.152 * step
                    + 0.471 * inhale
                    + 0.341 * vent
                    + 0.167 * hit
                    + 0.179 * trace
                    + 0.082 * bow,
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
