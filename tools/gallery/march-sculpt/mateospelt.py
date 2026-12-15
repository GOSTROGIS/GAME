"""Mateo Spelt • Drain mason. Blender 4.3 -- model.glb."""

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
    "Mateo Spelt", bpy.data.armatures.new("The Abbey of the Last Clause")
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
rng = random.Random(86412)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.064, 1.936))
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
    shoulder = V((s * 0.298, 0, 1.652))
    elbow = V((s * 0.442, -0.039, 1.307))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.478, -0.299, 1.036)) if s < 0 else V((0.312, -0.359, 1.246))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.065 * Z, f"Hand.{s}")
    joint(
        f"Chisel.{s}",
        V((s * 0.176, -0.289, 1.118)),
        V((s * 0.183, -0.327, 0.911)),
        "Root",
    )
for i in [-1, 0, 1]:
    p = head + 0.059 * i * X - 0.139 * Z + 0.153 * F
    joint(f"Plait.{i}", p, p - 0.322 * Z + 0.216 * F, "Chest")
grip = {s: arms[s][2] - 0.041 * Z + 0.042 * F for s in sides}
joint("Mallet", grip[-1], grip[-1] - 0.332 * Z, "Hand.-1")
stone = grip[1] + 0.187 * Z + 0.067 * X
joint("Spout", grip[1], stone, "Hand.1")
source = stone + 0.236 * F - 0.047 * Z
joint("Water", source, source - 0.447 * Z, "Spout")
joint("Bob", V((0.119, -0.313, 1.193)), V((0.119, -0.317, 0.761)), "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Blue slate",
    Path(__file__).resolve().parents[3] / "site/factions/exact_word/mateo_spelt.png",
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
whisker = finish("Guard hair", (0.386, 0.306, 0.21))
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
hair = finish("Black ash", (0.469, 0.398, 0.282))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000587


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 126, -104, 112),
    (-207, 173, -78, 149),
    (-173, 167, -52, 175),
    (-121, 171, -24, 195),
    (-79, 182, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 162, 17, 203),
    (234, 123, 24, 151),
    (271, 66, 24, 81),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the drain mason’s hanging nose and careworn eyes.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 16 * g(x - 128, z + 133, 39, 46)
    f += 27 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 51 * g(x, z + 38, 34, 52)
        + 51 * g(x, z + 85, 47, 34)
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
        f += 4.19 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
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


# Fit a separate complexion atlas to Mateo. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.489, 0.337, 0.254]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Mateo • cheeks", width=W, height=D)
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
        z = 41 - 16 * i / 25 + 11 * sin(pi * i / 27) + s * 4 + rand(-3, 3)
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
tar = finish("Salted suede", (0.038, 0.018, 0.013))
gilt = finish("Golden west", (0.474, 0.283, 0.071), 0.75, 0.317)
moss = finish("Wet moss", (0.051, 0.069, 0.007), rough=0.628)
ochre = finish("Ochre thread", (0.284, 0.113, 0.014))
silver = finish("Cloud", (0.523, 0.449, 0.327))
linenLight = finish("Barley", (0.309, 0.269, 0.19))
alga = finish("Stream algae", (0.147, 0.169, 0.028))
stoneMat = finish("Old lime", (0.221, 0.183, 0.119), rough=0.839)
water = finish("Chapel water", (0.037, 0.258, 0.311), 0.39, 0.179)
froth = finish("Rain", (0.193, 0.543, 0.543), 0.23, 0.113)
for s in sides:
    for i in range(25):
        p = facepos(s * rand(119, 155), rand(15, 121), -1)
        d = rand(0.03, 0.076)
        arc(
            [
                p,
                p + 0.022 * s * X + 0.047 * Y + rand(-0.013, 0.048) * Z,
                p + 0.012 * s * X + 0.133 * Y + 0.022 * Z,
                p + 0.196 * Y - d * Z,
            ],
            lambda t: 0.009 * (1.045 - t),
            H,
            silver if i % 3 else linenLight,
            16,
            5,
        )
    for i in range(42):
        p = facepos(s * rand(1, 22), rand(-132, -106), 3)
        arc(
            [
                p,
                facepos(s * 44, -114, 14),
                facepos(s * 87, -157, 29),
                facepos(s * 107, -179, 53),
            ],
            lambda t: 0.007 * (1.05 - t),
            H,
            rng.choice([silver, linenLight, hair]),
            16,
            6,
        )
    for j in range(45):
        x = rand(1, 148)
        p = facepos(s * x, -187 + 0.005 * x * x, 3)
        d = rand(0.209, 0.324)
        a = rand(0.01, tau)

        def strand(t):
            q = head + 0.339 * F + 0.083 * s * X - d * Z
            return (
                p.lerp(q, t)
                + 0.016 * sin(17 * t + a) * X
                + 0.03 * sin(t * pi) * F
                - 0.035 * t * Z
            )

        w = lambda t: mix("Head", f"Plait.{s}", ease(t / 0.811))
        tube(
            strand,
            lambda t: 0.012 * (1.07 - t * t),
            w,
            rng.choice([hair, silver, linenLight]),
            21,
            6,
        )
        tube(
            lambda t: strand(0.681 + 0.319 * t),
            lambda t: 0.007 * (1 - t),
            lambda t: w(0.681 + 0.319 * t),
            alga,
            9,
            5,
        )
for j in range(4):
    tube(
        lambda t: facepos((t - 0.5) * 191, 103 + 17 * j + 3 * sin(t * 22 + j), 0.7),
        lambda t: 0.0011 * sin(pi * t),
        H,
        blush,
        27,
        4,
    )
for i in [-1, 0, 1]:
    p = head + 0.091 * i * X + 0.283 * F - 0.224 * Z
    w = group(f"Plait.{i}")
    for j in range(3):
        a = j * tau / 3

        def plait(t):
            return p + V(
                (
                    0.024 * sin(37 * t + a),
                    -0.091 * t - 0.023 * cos(37 * t + a),
                    -(0.329 - 0.079 * abs(i)) * t,
                )
            )

        tube(plait, 0.019, w, linenLight, 43, 7)
        tube(
            lambda t: plait(0.339 + 0.661 * t),
            0.0197,
            w,
            moss if j % 2 else alga,
            31,
            6,
        )
        q = plait(1)
        for k in range(9):
            arc(
                [
                    q,
                    q - 0.034 * Z,
                    q
                    + V(
                        (rand(-0.033, 0.033), rand(-0.023, 0.023), rand(-0.127, -0.044))
                    ),
                ],
                lambda t: 0.009 * (1 - t),
                w,
                alga if k % 2 else moss,
                7,
            )
    ring(q, 0.044 * X, 0.043 * Y, 0.007, w, gilt, 21)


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
            (x * 1.174 + fold) * sin(a),
            -(y * 1.153 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(273 + 33 * sin(tau * v), 456 - 121 * u),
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


def habit(t, v, d=0):
    a = tau * v
    k = (
        0.293
        + 0.113 * t
        + 0.017 * sin(17 * a + 4 * t)
        + 0.013 * cos(23 * a - 2 * t)
        + d
    )
    return V(
        (
            k * sin(a),
            -(k - 0.019) * cos(a) + 0.025 * t,
            1.187 - 0.826 * t + 0.034 * t * sin(7 * a) + 0.027 * t * cos(16 * a),
        )
    )


def hw(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.479) * ease(abs(sin(tau * v)) * 3.61),
    )


grid(
    32,
    90,
    lambda t, v: (
        habit(t, v),
        hw(t, v),
        uv(473 + 38 * sin(tau * v * 7), 1129 + 109 * t),
    ),
    panel,
)


def bib(t, v, d=0):
    return habit(0.829 * t, (v - 0.5) * 0.342, 0.028 + d + 0.009 * sin(17 * v))


def aw(t, v):
    return hw(0.829 * t, (v - 0.5) * 0.342)


grid(
    27, 53, lambda t, v: (bib(t, v), aw(t, v), uv(313 + 361 * v, 511 + 577 * t)), panel
)
for j in [0, 1]:
    tube(lambda t: bib(t, j), 0.006, lambda t: aw(t, j), leather, 32, 5)
    stitch(
        lambda t: bib(t, 0.009 + j * 0.982, 0.003),
        lambda t: aw(t, j),
        thread,
        43,
        0.0017,
    )


def belt(t, d):
    return jerkin(0.289 + d, t * tau, 0.056)


leather_band(belt, lambda t: waist, 0.081)
buckle(belt(0.02, 0) + 0.019 * F, 0.097, waist, 0.042)
for s in sides:
    w = group(f"Chisel.{s}")
    p = V((s * 0.176, -0.289, 1.118))

    def pocket(t, v):
        return p + V((0.176 * (v - 0.5), -0.084 - 0.037 * sin(pi * v), -0.216 * t))

    grid(
        19, 24, lambda t, v: (pocket(t, v), w, uv(302 + 115 * v, 705 + 114 * t)), panel
    )
    for v in [0, 1]:
        arc([pocket(0, v), pocket(1, v), pocket(1, v) + 0.137 * Y], 0.007, w, leather)
        grid(9, 4, lambda t, u: (pocket(t, v) + 0.147 * u * Y, w, (t, u)), leather)
    for j in range(3):
        c = p + V((0.051 * (j - 1), -0.066, 0.073 + 0.039 * sin(j * 4 + s)))
        arc([c - 0.128 * Z, c], 0.013, w, iron if s < 0 else thread, 7, 7)
        arc(
            [c, c + 0.047 * Z],
            lambda t: 0.013 * (1 + t),
            w,
            edge if s < 0 else brass,
            5,
            4,
        )
w = group("Bob")
p = V((0.119, -0.313, 1.193))
arc([belt(0.06, 0), p], 0.009, waist, iron)
for j in range(9):
    ring(
        p - 0.032 * j * Z + 0.067 * F * ease(j / 7),
        0.017 * X if j % 2 else 0.018 * Y,
        0.034 * Z,
        0.006,
        w,
        edge,
        17,
        6,
    )
p += 0.067 * F - 0.294 * Z
arc([p, p - 0.107 * Z], lambda t: 0.046 * (1.03 - t), w, brass, 13, 16)
bead(p, 0.041, w, iron)


# Ochre capelet. Folds gather into an iron key.
def stole(t, v):
    a = tau * v
    k = 0.167 + 0.351 * t + 0.017 * cos(19 * a + t * 5)
    return V(
        (
            k * sin(a),
            -0.067 - 0.66 * k * cos(a),
            1.784 - 0.359 * t + 0.173 * t * sin(a) ** 2 + 0.026 * cos(8 * a + t),
        )
    )


grid(
    28,
    93,
    lambda t, v: (stole(t, v), torso, uv(351 + 41 * sin(tau * v), 173 + 116 * t)),
    panel,
)
for i in range(3):
    tube(lambda v: stole(0.056 + i * 0.097, v), 0.032, torso, ochre, 69, 7)
stitch(lambda t: stole(0.959, t), lambda t: torso, thread, 147, 0.0024)
c = stole(0.574, -0.091) + 0.014 * F
for i in range(4):
    ring(
        c + Q(Y, i * pi / 2) @ (0.028 * X),
        0.023 * X,
        0.023 * Z,
        0.0058,
        torso,
        edge,
        15,
    )
arc([c, c - 0.123 * Z], 0.008, torso, edge)
for i in range(3):
    arc(
        [c - (0.084 + 0.017 * i) * Z, c - (0.084 + 0.017 * i) * Z + 0.021 * X],
        0.006,
        torso,
        edge,
    )


# The unfastened hood folds back into a dark half-lining.
def pouch(t, v):
    a = tau * v
    x, y, z, r = profile(
        [
            (0.157, 0.103, 1.697, 0.19),
            (0.262, 0.156, 1.504, 0.211),
            (0.241, 0.182, 1.334, 0.204),
            (0.077, 0.136, 1.198, 0.081),
            (0.009, 0.139, 1.215, 0.023),
        ],
        t,
    )
    w = (
        0.026 * cos(14 * a + 5 * t)
        + 0.016 * sin(7 * a - 15 * t)
        + 0.019 * sin(7 * a + 14 * t)
    )
    return V(
        (
            (x + w) * sin(a),
            y - (r + w) * cos(a),
            z + 0.079 * cos(a) - 0.046 * sin(3 * a + t) * sin(pi * t),
        )
    )


grid(
    32,
    81,
    lambda t, v: (pouch(t, v), torso, uv(273 + 36 * sin(tau * 5 * v), 227 + 83 * t)),
    panel,
)
for i in range(4):
    tube(
        lambda t: pouch(0.306 + i * 0.083 - 0.077 * cos(tau * t), t),
        0.012,
        torso,
        ochre,
        78,
        7,
    )
    stitch(
        lambda t: pouch(0.274 + i * 0.083 - 0.077 * cos(tau * t), t),
        torso,
        thread,
        96,
        0.002,
    )
for s in sides:
    tube(
        lambda t: pouch(0.042 + 0.949 * t, 0.5 + s * (0.091 + 0.033 * sin(5 * t))),
        0.009,
        torso,
        leather,
        37,
    )
r = pouch(0.526, 0.5) + 0.011 * Y
arc([pouch(0.417, 0.389), r, pouch(0.417, 0.611)], 0.011, torso, leather)
ring(r, 0.041 * X, 0.041 * Z, 0.008, torso, brass)
for s in sides:
    arc([r + 0.034 * s * X, r + 0.022 * Z, r - 0.034 * s * X], 0.004, torso, brass)
arc([r, r - 0.133 * Z - 0.014 * Y], 0.009, torso, brass)
for i in range(3):
    p = r - 0.119 * Z + 0.02 * i * Z - 0.014 * Y
    arc([p, p + 0.032 * X], 0.006, torso, brass)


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
        [0.109, 0.156, 0.155, 0.141, 0.109, 0.094, 0.071, 0.052, 0.042],
        lambda t, v: uv(172 + 49 * sin(tau * v), 332 + 235 * t),
    )
    for i in range(2):

        def flare(t, v):
            u = 0.133 + 0.176 * i + 0.239 * t
            return path([a, k, h], u).lerp(
                sleeve(u, v), 1.103 + 0.224 * t + 0.051 * cos(9 * tau * v)
            )

        grid(
            13,
            43,
            lambda t, v: (
                flare(t, v),
                group(upper),
                uv(188 + 36 * sin(tau * v), 320 + t * 131),
            ),
            panel,
        )
        stitch(lambda v: flare(0.986, v), lambda t: group(upper), thread, 31, 0.0017)
    for i in range(47):
        t = rand(0.621, 0.929)
        bead(
            sleeve(t, rand(0.023, 0.973)), rand(0.001, 0.0036), group(lower), linenLight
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


def block(c, w, m, dx, dy, dz):
    for a, b, d in [(dx, dy, dz), (dy, dz, dx), (dz, dx, dy)]:
        for s in sides:
            grid(
                3,
                3,
                lambda u, v: (
                    c + s * d + (u * 2 - 1) * a + s * (v * 2 - 1) * b,
                    w,
                    (u, v),
                ),
                m,
            )


# The iron-bound mallet carries an echo of the key.
w = group("Mallet")
p = grip[-1]
arc([p + 0.117 * Z, p - 0.441 * Z], 0.024, w, wood, 15, 11)
for j in range(4):
    ring(p + (0.101 - 0.096 * j) * Z, 0.026 * X, 0.027 * Y, 0.006, w, brass)
p -= 0.337 * Z
block(p, w, wood, 0.193 * X, 0.091 * Y, 0.106 * Z)
for i in [-1, 0, 1]:
    block(p + i * 0.163 * X, w, iron, 0.019 * X, 0.096 * Y, 0.111 * Z)
    for j in [-1, 0, 1]:
        bead(p + 0.163 * i * X + 0.098 * F + j * 0.073 * Z, 0.011, w, edge)
block(p, w, iron, 0.196 * X, 0.097 * Y, 0.019 * Z)
for i in range(4):
    ring(
        p + 0.099 * F + Q(Y, i * pi / 2) @ (0.032 * X),
        0.021 * X,
        0.022 * Z,
        0.004,
        w,
        brass,
        15,
    )
# A carved toad wraps around a recessed round drain.
w = group("Spout")
c = stone
block(c, w, stoneMat, 0.181 * X, 0.087 * Y, 0.133 * Z)
p = c + 0.128 * F
oval(p, 0.163 * X, 0.076 * Y, 0.119 * Z, stoneMat, w, 23, 13)
oval(p + 0.068 * F - 0.017 * Z, 0.097 * X, 0.021 * Y, 0.087 * Z, tar, w, 23, 15)
ring(p + 0.077 * F - 0.017 * Z, 0.107 * X, 0.089 * Z, 0.024, w, stoneMat, 34, 8)
for s in sides:
    q = p + 0.087 * s * X + 0.037 * F + 0.089 * Z
    oval(q, 0.067 * X, 0.051 * F, 0.062 * Z, stoneMat, w, 13, 8)
    oval(q + 0.049 * F, 0.029 * X, 0.016 * F, 0.023 * Z, gilt, w, 14, 9)
    oval(q + 0.061 * F, 0.003 * X, 0.008 * F, 0.016 * Z, tar, w, 11, 8)
    arc(
        [
            q + 0.036 * F - 0.053 * s * X,
            q + 0.054 * F + 0.043 * Z,
            q + 0.041 * F + 0.053 * s * X,
        ],
        0.017,
        w,
        stoneMat,
        16,
    )
    arc(
        [
            c + 0.151 * s * X,
            c + 0.197 * s * X + 0.144 * F,
            c + 0.146 * s * X + 0.186 * F - 0.046 * Z,
        ],
        0.024,
        w,
        stoneMat,
    )
    for i in range(4):
        q = c + 0.146 * s * X + 0.186 * F - 0.046 * Z
        arc(
            [
                q,
                q + 0.061 * F - 0.031 * Z,
                q + 0.066 * F - 0.091 * Z + (0.024 * i - 0.038) * X,
            ],
            lambda t: 0.011 * (1 - 0.499 * t),
            w,
            stoneMat,
        )
    for i in range(24):
        bead(
            c + V((0.181 * s, rand(-0.076, 0.081), rand(-0.127, 0.128))),
            rand(0.004, 0.017),
            w,
            moss,
        )
# Break the last length of water into drops.
w = group("Water")
for i in range(7):
    p = source + 0.011 * (i - 3) * X
    d = rand(0.181, 0.426)
    arc(
        [p - 0.061 * F, p, p + 0.083 * F - 0.064 * Z, p + 0.117 * F - d * Z],
        lambda t: 0.009 * (1 - 0.974 * t * t),
        w,
        water if i % 3 else froth,
        24,
        6,
    )
    for j in range(4):
        q = p + 0.117 * F - (d + 0.056 * j) * Z
        oval(q, 0.003 * X, 0.003 * Y, 0.011 * Z, water, w, 7, 5)

mesh.finish("Garden beyond the seal")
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
            0.127
            + 0.103 * breath
            + 0.331 * inhale
            - 0.275 * vent
            + 0.177 * hit
            + 0.412 * trace,
        )
        @ Q(X, -0.161 + 0.051 * cos(p) - 0.098 * inhale - 0.082 * trace + 0.343 * bow),
    )
    key(
        "Bob",
        Q(
            X,
            -0.191
            + 0.072 * breath
            - 0.257 * step * cos(p)
            - 0.121 * inhale
            - 0.219 * vent
            + 0.193 * hit
            - 0.191 * trace
            - 0.143 * bow,
        ),
    )
    key(
        "Spout",
        Q(
            X,
            0.069 * breath
            + 0.121 * step * cos(p)
            + 0.156 * inhale
            - 0.092 * vent
            - 0.147 * hit
            + 0.341 * trace,
        ),
    )
    key(
        "Water",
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
        "Mallet",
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
    for j in [-1, 0, 1]:
        key(
            f"Plait.{j}",
            Q(
                X,
                -0.041
                + 0.076 * sin(2 * p + j * 0.466)
                - 0.109 * step * cos(p + 0.25 * j)
                - 0.141 * inhale
                - 0.274 * vent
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
            f"Chisel.{s}",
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
                0.189
                + 0.032 * breath
                - 0.034 * step
                + 0.927 * inhale
                - 0.134 * vent
                + 0.133 * hit
                + 0.087 * trace,
            ) @ Q(
                X,
                0.071
                + 0.061 * breath
                - 0.221 * step * cos(p)
                + 0.816 * inhale
                - 1.572 * vent
                + 0.293 * hit
                - 0.274 * trace
                - 0.081 * kneel,
            )
            target = h + V(
                (
                    -0.023 * breath
                    - 0.074 * step
                    - 0.212 * inhale
                    + 0.309 * vent
                    - 0.071 * hit
                    - 0.036 * trace,
                    -0.033 * breath
                    - 0.153 * step * cos(p)
                    + 0.34 * inhale
                    - 0.793 * vent
                    + 0.197 * hit
                    - 0.168 * trace
                    - 0.076 * bow,
                    0.018
                    + 0.018 * cos(p)
                    + 0.083 * step
                    + 0.587 * inhale
                    + 0.382 * vent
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
                    + 0.232 * vent
                    + 0.127 * hit
                    + 0.097 * trace,
                    -0.023 * breath
                    + 0.073 * step * cos(p)
                    - 0.136 * inhale
                    + 0.273 * vent
                    + 0.057 * hit
                    - 0.291 * trace
                    - 0.114 * bow,
                    0.033
                    + 0.022 * breath
                    + 0.087 * step
                    + 0.114 * inhale
                    + 0.098 * vent
                    + 0.136 * hit
                    + 0.349 * trace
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
