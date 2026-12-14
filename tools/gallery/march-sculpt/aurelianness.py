"""Aurelian Ness • Orr’s furnace keeper. Blender 4.3 -- model.glb."""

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
    "Aurelian Ness", bpy.data.armatures.new("Synod of the First Light")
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
rng = random.Random(181625)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.086, 1.936))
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
    shoulder = V((s * 0.325, 0, 1.617))
    elbow = V((s * 0.486, -0.042, 1.298))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.529, -0.398, 1.452)) if s < 0 else V((0.526, -0.384, 1.501))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.071 * Z, f"Hand.{s}")
    joint(
        f"Beard.{s}",
        head + 0.143 * F - 0.094 * Z + 0.048 * s * X,
        head + 0.257 * F - 0.401 * Z + 0.119 * s * X,
        "Head",
    )
grip = arms[-1][2] + 0.047 * F
heart = arms[1][2] + 0.142 * Z + 0.102 * F
joint("Fork", grip, grip + 0.555 * Z, "Hand.-1")
joint("Sun", heart, heart + 0.053 * Z, "Hand.1")
joint("Flare", heart, heart + 0.089 * F, "Sun")
ash = V((0.319, -0.222, 1.143))
joint("Scuttle", ash, ash - 0.158 * Z, "Root")
joint("Tongs", V((-0.21, -0.313, 1.147)), V((-0.21, -0.313, 0.921)), "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Celestial velvet",
    Path(__file__).resolve().parents[3]
    / "site/factions/lucent_synod/aurelian_ness.png",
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
eye = finish("Unlit eye", (0.049, 0.021, 0.012), 0.13, 0.33)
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
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000603


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 153, -101, 112),
    (-207, 173, -78, 149),
    (-173, 187, -42, 175),
    (-121, 184, -23, 195),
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


# Adapt the Reed Sisters face loft to the keeper’s swollen nose and heavy eyelids.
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


# Fit a separate complexion atlas to Aurelian. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.506, 0.358, 0.274]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Aurelian • cheeks", width=W, height=D)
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
            -8 + 11 * u + sin(pi * u) * (-11 + 27 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.009, 0.504)
    for r, d, m in [
        (0.0082, 0.00196, eye),
        (0.0037, 0.0028, sable),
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
        z = 31 + 14 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
midnight = finish("Twilight velvet", (0.018, 0.012, 0.041), rough=0.871)
gilt = finish("Morning gold", (0.71, 0.376, 0.098), 0.742, 0.299)
rust = finish("Oxide", (0.189, 0.044, 0.021))
umbergrey = finish("Bark", (0.107, 0.031, 0.013))
copperhair = finish("Copper locks", (0.221, 0.071, 0.021))
silverhair = finish("Ash locks", (0.334, 0.268, 0.214))
satin = finish("Flushed skin", (0.317, 0.083, 0.047), rough=0.39)
glint = finish("Blister", (0.513, 0.137, 0.062), rough=0.237)
tar = finish("Clinker", (0.017, 0.009, 0.014))
for s in sides:
    # The spectacle field follows the bridge and leaves the nose exposed.
    def loop(t, u):
        a = t * tau
        x = 79 + u * 63 * cos(a)
        return facepos(
            s * x, 2 + 27 * u * sin(a) + 0.16 * (x - 79), 13 + 2 * cos(21 * a)
        )

    grid(62, 13, lambda t, v: (loop(t, 1 + 0.465 * v), H, (t, v)), brass)
    for u in [1, 1.464]:
        tube(lambda t: loop(t, u), 0.0028, H, gilt, 58)
    for j in range(23):
        t = j / 23
        if cos(t * tau) < -0.42:
            continue
        p = loop(t, 1.388)
        a = 0.019 + 0.016 * (j % 2)
        arc(
            [
                p,
                p + 0.48 * a * (s * X * cos(tau * t) + Z * sin(tau * t)),
                p + a * (s * X * cos(tau * t) + Z * sin(tau * t)) - 0.009 * Y,
            ],
            lambda u: 0.004 * (1.12 - u),
            H,
            gilt,
            6,
        )
        bead(p + 0.003 * F, 0.0028, H, gilt)
    for i in range(24):
        x = s * rand(1, 43)
        z = rand(-89, -46)
        bead(facepos(x, z, 0.8), rand(0.0015, 0.0053), H, satin if i % 3 else glint)
    for i in range(42):
        p = facepos(s * rand(128, 159), rand(42, 115), 2)
        arc(
            [
                p,
                p + 0.035 * s * X + 0.048 * Y + 0.026 * Z,
                p + 0.025 * s * X + 0.146 * Y + 0.017 * Z,
                p + 0.191 * Y - 0.106 * Z,
            ],
            lambda t: 0.0058 * (1.047 - t),
            H,
            rng.choice([silverhair, umbergrey, whisker]),
            17,
            5,
        )
    for i in range(35):
        p = facepos(s * rand(1, 24), rand(-123, -104), 3)
        arc(
            [
                p,
                facepos(s * 48, -129, 12),
                facepos(s * 77, -158, 21),
                facepos(s * 99, -189, 26),
            ],
            lambda t: 0.0049 * (1.04 - t),
            H,
            rng.choice([silverhair, umbergrey, copperhair]),
            13,
            5,
        )
    for j in range(69):
        x = rand(1, 151)
        z = -189 + 0.0061 * x * x
        c = facepos(s * x, z, 2)
        reach = rand(0.211, 0.337)
        amplitude = rand(0.008, 0.026)
        phase = rand(0, tau)

        def lock(t):
            return (
                c.lerp(head + 0.069 * s * X + 0.302 * F - (reach + 0.102) * Z, t)
                + sin(pi * t) * (0.049 * F + 0.024 * s * X)
                + amplitude * t * (sin(23 * t + phase) * X + cos(26 * t + phase) * Y)
            )

        w = lambda t: mix("Head", f"Beard.{s}", ease(t / 0.409))
        tube(
            lock,
            lambda t: 0.014 * (1.039 - t**1.9),
            w,
            rng.choice([umbergrey, copperhair, copperhair, silverhair, whisker]),
            21,
            6,
        )
        tube(
            lambda t: lock(t) + 0.011 * (1 - t * t) * F,
            lambda t: 0.0015 * (1 - t),
            w,
            rng.choice([silverhair, whisker, copperhair]),
            21,
            4,
        )
for j in range(4):
    tube(
        lambda t: facepos((t - 0.5) * 192, 108 + 18 * j + 3 * sin(t * 18 + j), 0.5),
        lambda t: 0.00081 * sin(pi * t),
        H,
        blush,
        37,
        4,
    )
for s in sides:
    for i in range(17):
        x = i * 5
        c = facepos(s * x, -202, 6)
        arc(
            [
                c,
                c + 0.051 * F - 0.052 * Z,
                head + (0.025 + 0.00049 * x) * s * X + 0.252 * F - 0.275 * Z,
                head + 0.071 * s * X + 0.276 * F - 0.344 * Z,
            ],
            lambda t: 0.012 * (1.02 - t),
            lambda t: mix("Head", f"Beard.{s}", ease(2.5 * t)),
            rng.choice([umbergrey, copperhair, whisker]),
            12,
            6,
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
            (x * 1.309 + fold) * sin(a),
            -(y * 1.32 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(276 + 47 * sin(tau * v), 671 - 337 * u),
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


def dress(t, v, extra=0):
    a = tau * v
    r = (
        0.337
        + 0.186 * t
        + 0.021 * cos(14 * a + t * 2)
        + 0.016 * sin(29 * a + t * 4)
        + extra
    )
    return V(
        (
            r * sin(a),
            -(r - 0.017) * cos(a) + 0.033 * t,
            1.176
            - 0.954 * t
            - 0.019 * t * sin(3 * a)
            - 0.011 * t * cos(23 * a)
            + 0.017 * t * sin(a * 17),
        )
    )


def apron(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.533) * ease(abs(sin(tau * v)) * 3.5),
    )


grid(
    39,
    104,
    lambda t, v: (
        dress(t, v),
        apron(t, v),
        uv(247 + 48 * sin(8 * tau * v), 823 + 498 * t),
    ),
    panel,
)
for i in range(4):

    def wave(v):
        return 0.801 + 0.106 * (i // 2) + 0.017 * (i % 2) + 0.014 * sin(24 * tau * v)

    tube(
        lambda v: dress(wave(v), v, 0.004),
        0.0051,
        lambda v: apron(wave(v), v),
        gilt,
        177,
        5,
    )


# Long leather breast apron, patched and hung over double indigo sleeves.
def bib(t, v, r=0):
    a = (v - 0.5) * 1.572
    if t < 0.309:
        return jerkin(0.664 - 0.414 * t / 0.309, a, 0.053 + r)
    return dress((t - 0.309) * 1.033, a / tau, 0.039 + r)


def aw(t, v):
    if t < 0.309:
        return mix("Chest", "Root", ease(t / 0.309))
    return apron((t - 0.309) * 1.033, (v - 0.5) * 0.25)


grid(
    45, 52, lambda t, v: (bib(t, v), aw(t, v), uv(409 + 216 * v, 453 + 622 * t)), panel
)
for edgeV in [0, 1]:
    tube(lambda t: bib(t, edgeV), 0.008, lambda t: aw(t, edgeV), rust, 41)
    stitch(
        lambda t: bib(t, 0.02 + edgeV * 0.96, 0.003),
        lambda t: aw(t, edgeV),
        thread,
        62,
        0.0021,
    )
    v = 0.173 + 0.513 * edgeV
    c = bib(0, v)
    arc(
        [c, c + 0.064 * Z, jerkin(0.875, (v - 0.5) * 2.78, 0.048)],
        0.023,
        torso,
        leather,
    )
for j in range(4):
    v = rand(0.07, 0.621)
    t0 = rand(0.423, 0.838)
    tube(
        lambda u: bib(t0 + 0.103 * u, v + 0.249 * u, 0.004),
        0.004,
        lambda u: aw(t0 + 0.103 * u, v + 0.249 * u),
        leather,
        15,
        5,
    )
    for i in range(8):
        t = t0 + 0.013 * i
        arc(
            [
                bib(t - 0.01, v + 0.032 * i, 0.009),
                bib(t + 0.013, v + 0.031 * i - 0.012, 0.009),
            ],
            0.0026,
            aw(t, v),
            thread,
            3,
            5,
        )
for i in [0, 1]:

    def sash(v):
        return dress(0.007 + 0.05 * i, v, 0.073)

    tube(sash, 0.036, waist, leather, 69)
    tube(lambda v: sash(v) + 0.028 * Z, 0.006, waist, copper, 69)
buckle(sash(0.054) + 0.035 * F, -0.031, waist, 0.061)


# Stepped collar and fourteen blackened, open pipe mouths.
def yoke(t, v):
    a = tau * v
    k = 0.139 + 0.389 * t
    return V(
        (
            k * sin(a),
            -0.051 - 0.668 * k * cos(a),
            1.814 - 0.271 * t + 0.191 * t * abs(sin(a)) ** 3 + 0.011 * cos(36 * a),
        )
    )


grid(27, 149, lambda t, v: (yoke(t, v), torso, (v, t)), brass)
for j in range(4):
    tube(lambda v: yoke(0.063 + 0.303 * j, v), 0.009, torso, gilt, 167, 6)
for j in range(36):
    v = j / 36
    tube(lambda t: yoke(t, v), 0.004, torso, copper, 18, 5)
    bead(yoke(0.828, v), 0.009, torso, gilt)
for s in sides:
    for i in range(7):
        p = V((s * (0.148 + 0.047 * i), 0.138 - 0.009 * i, 1.676))
        d = p + V((s * (0.039 + 0.007 * i), 0.041, 0.531 - 0.046 * i))
        arc([p, d], 0.026, torso, brass, 9, 13)
        for t in [0, 0.12, 0.168]:
            ring(
                d - t * Z, 0.028 * X, 0.028 * Y, 0.004, torso, gilt if t else copper, 13
            )
        oval(d, 0.022 * X, 0.022 * Y, 0.001 * Z, tar, torso, 15, 6)
        oval(
            d + 0.026 * F - 0.077 * Z,
            0.023 * X,
            0.009 * Y,
            0.039 * Z,
            tar,
            torso,
            12,
            8,
        )
    for i in range(5):
        v = s * (0.116 + i * 0.018)
        w = lambda t: apron(t, v)
        tube(lambda t: dress(t, v, 0.009), 0.003, w, gilt, 44, 5)
        for j in range(16):
            t = 0.029 + 0.049 * j
            for k in sides:
                tube(
                    lambda u: dress(t + 0.046 * u, v + 0.009 * k * u, 0.009),
                    lambda u: 0.006 * sin(pi * u),
                    w(t),
                    brass,
                    6,
                    4,
                )
w = group("Scuttle")
c = ash - 0.199 * Z
arc([sash(0.147), ash], 0.013, waist, copper)
tube(
    lambda t: c + cos(pi * t) * 0.104 * X + sin(pi * t) * 0.199 * Z, 0.012, w, brass, 26
)
arc([c - 0.148 * Z, c], lambda t: 0.069 + 0.034 * t, w, copper, 15, 19)
for t in [0, 0.03, 0.129]:
    ring(c - t * Z, (0.104 - 0.219 * t) * X, (0.104 - 0.219 * t) * Y, 0.008, w, gilt)
ember = finish("Coal bed", (0.871, 0.089, 0.009), glow=1.83)
for j in range(29):
    bead(
        c + Q(Z, j * 2.4) @ (rand(0.012, 0.081) * X) + rand(0, 0.032) * Z,
        0.019,
        w,
        tar if j % 4 else ember,
    )
w = group("Tongs")
p = V((-0.21, -0.313, 1.147))
for s in sides:
    arc(
        [p + 0.046 * s * X - 0.25 * Z, p - 0.092 * Z, p + 0.028 * s * X - 0.047 * Z, p],
        0.012,
        w,
        iron,
    )
bead(p - 0.092 * Z, 0.019, w, brass)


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
        [0.101, 0.112, 0.133, 0.14, 0.129, 0.123, 0.139, 0.091, 0.044],
        lambda u, v: uv(239 + 44 * sin(tau * v), 359 + u * 236),
    )
    textile(a, 0.111 * X, 0.126 * Y, 0.083 * Z, group(upper), (257, 378))
    for j in range(4):
        t = 0.636 + 0.027 * j
        tube(
            lambda v: sleeve(t + 0.017 * sin(8 * tau * v), v),
            0.006,
            sw(t),
            gilt if j % 2 else midnight,
            71,
            5,
        )
    w = group(f"Hand.{s}")
    oval(h, 0.068 * X, 0.071 * F, 0.069 * Z, leather, w)
    for j in range(4):
        if s < 0:
            p = grip + (0.043 - 0.031 * j) * Z
            u = [
                p - 0.061 * X - 0.041 * F,
                p - 0.061 * X + 0.031 * F,
                p - 0.026 * X + 0.059 * F,
                p + 0.029 * X + 0.061 * F,
                p + 0.048 * X + 0.049 * F,
            ]
        else:
            p = h + (0.042 - 0.026 * j) * X
            u = [
                p,
                p + 0.077 * F,
                p + 0.135 * F + 0.009 * Z,
                p + 0.161 * F + 0.026 * Z,
                p + 0.169 * F + 0.044 * Z,
            ]
        arc(u, lambda t: 0.0171 - 0.0041 * t, w, leather, 14, 7)
        for b in u[1:4]:
            bead(b, 0.016, w, leather)
        oval(u[-1] + 0.011 * F, 0.01 * X, 0.005 * F, 0.008 * Z, iron, w, 8, 4)
    arc(
        [
            h,
            h - 0.061 * s * X + 0.047 * Z,
            h - 0.046 * s * X + 0.068 * Z + 0.044 * F,
            h - 0.023 * s * X + 0.059 * Z + 0.081 * F,
        ],
        0.017,
        group(f"Thumb.{s}"),
        leather,
    )
w = group("Fork")
arc([grip - 1.198 * Z, grip + 0.214 * Z], 0.026, w, wood, 15, 13)
for i in [-1.196, -1.147, -0.887, -0.869, -0.117, -0.094, 0.081, 0.096, 0.191]:
    ring(grip + i * Z, 0.031 * X, 0.031 * Y, 0.007, w, gilt, 19, 6)
for j in range(3):
    tube(
        lambda t: grip
        - (0.133 + t * 0.699) * Z
        + 0.027 * (X * cos(t * 36 + 2.094 * j) + Y * sin(t * 36 + 2.094 * j)),
        0.004,
        w,
        brass,
        67,
        5,
    )
for s in sides:
    arc(
        [
            grip + 0.19 * Z,
            grip + 0.27 * Z + 0.019 * s * X,
            grip + 0.319 * Z + s * 0.082 * X,
            grip + 0.376 * Z + s * 0.074 * X,
            grip + 0.562 * Z + s * 0.068 * X,
        ],
        lambda t: 0.036 * (1.03 - t),
        w,
        iron,
        27,
        11,
    )
    bead(grip + 0.327 * Z + s * 0.08 * X, 0.021, w, brass)
oval(grip + 0.147 * Z, 0.046 * X, 0.039 * Y, 0.051 * Z, brass, w, 16, 12)
# The keeper's small sun lifts clear of his palm and flares, then
# returns. Both the corona and core have metallic-roughness values.
solar = finish("Plum sun", (0.992, 0.451, 0.071), rough=0.442, glow=4.42)
needle = finish("Dawn ray", (0.984, 0.236, 0.031), rough=0.551, glow=1.651)
w = group("Sun")
bead(heart, 0.039, w, solar)
for j in range(3):
    r = Q(X, 0.371 * j) @ Q(Z, 0.527 * j)
    ring(heart, r @ (0.049 * X), r @ (0.049 * Z), 0.002, w, needle)
w = group("Flare")
for j in range(28):
    u = Q(Y, tau * j / 28) @ Z
    length = rand(0.032, 0.078)
    tube(
        lambda t: heart + (0.044 + length * t) * u + 0.007 * sin(8 * t) * u.cross(Y),
        lambda t: 0.0017 * (1.1 - t),
        w,
        needle,
        12,
        4,
    )

mesh.finish("His own sunrise")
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
        -0.011
        + 0.049 * breath
        + 0.067 * step * cos(p)
        + 0.301 * inhale
        - 0.284 * vent
        + 0.216 * hit
        - 0.235 * trace,
    ) @ Q(
        X,
        0.036
        + 0.019 * cos(p)
        + 0.093 * step
        - 0.164 * inhale
        + 0.219 * vent
        - 0.276 * hit
        + 0.178 * back
        + 0.333 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.16
            + 0.173 * breath
            + 0.391 * inhale
            + 0.131 * vent
            - 0.277 * hit
            + 0.309 * trace,
        )
        @ Q(X, -0.119 + 0.037 * cos(p) - 0.097 * inhale - 0.227 * trace + 0.221 * bow),
    )
    key(
        "Scuttle",
        Q(
            X,
            -0.14
            + 0.104 * breath
            - 0.351 * step * cos(p)
            - 0.253 * inhale
            - 0.321 * vent
            + 0.188 * hit
            - 0.181 * trace
            - 0.136 * kneel,
        ),
    )
    key(
        "Tongs",
        Q(
            X,
            -0.126
            + 0.047 * breath
            + 0.241 * step * cos(p)
            - 0.167 * inhale
            - 0.191 * vent
            + 0.138 * hit
            - 0.177 * trace
            - 0.073 * kneel,
        ),
    )
    wave = cue(35, 49, 49.001, 72)
    key(
        "Sun",
        Q(
            Z,
            0.139 * breath
            - 0.379 * step * cos(p)
            + 0.379 * inhale
            - 0.265 * vent
            + 0.277 * hit
            + 0.411 * trace,
        ),
        (
            0.037
            + 0.026 * cos(2 * p)
            + 0.087 * inhale
            + 0.209 * trace
            + 0.029 * hit
            - 0.016 * bow
        )
        * Z
        + 0.956 * wave * F,
    )
    key(
        "Flare",
        Q(
            Y,
            0.643 * breath
            + 0.659 * step * cos(p)
            - 1.167 * inhale
            + 1.81 * vent
            + 0.789 * hit
            + 1.417 * trace
            - 0.397 * kneel,
        ),
    )
    key(
        "Fork",
        Q(
            X,
            0.023 * breath
            + 0.038 * step * cos(p)
            - 0.045 * inhale
            + 0.046 * vent
            + 0.034 * hit
            - 0.071 * trace,
        ),
    )
    for s in sides:
        key(
            f"Beard.{s}",
            Q(
                X,
                -0.067
                - 0.046 * breath
                + 0.069 * step * cos(p)
                - 0.076 * inhale
                - 0.107 * vent
                + 0.046 * hit
                - 0.031 * trace
                - 0.127 * bow,
            )
            @ Q(
                Y,
                0.033 * breath
                + 0.093 * step * cos(p)
                + 0.131 * inhale
                - 0.118 * vent
                + 0.091 * hit
                - 0.083 * trace,
            ),
        )
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.016
                + 0.011 * breath
                - 0.285 * step * max(0, cos(p) * s)
                - 0.107 * vent
                - 0.071 * hit
                - 0.091 * trace
                - 0.17 * kneel,
            )
            @ Q(Y, -s * (0.019 + 0.027 * step + 0.034 * inhale + 0.066 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.022 * breath
                + 0.067 * step * cos(p)
                + 0.113 * inhale
                - 0.118 * vent
                + 0.035 * hit
                - 0.07 * listen
                + 0.046 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                -0.061
                + 0.031 * breath
                - 0.052 * step
                - 0.117 * inhale
                + 0.183 * vent
                + 0.075 * hit
                - 0.016 * trace,
            ) @ Q(
                X,
                0.017
                + 0.021 * breath
                + 0.131 * step * cos(p)
                - 0.311 * inhale
                + 0.201 * vent
                - 0.231 * hit
                + 0.167 * trace
                - 0.044 * kneel,
            )
            target = h + V(
                (
                    -0.016 * breath
                    - 0.026 * step
                    - 0.146 * inhale
                    - 0.084 * vent
                    + 0.096 * hit
                    - 0.089 * trace,
                    -0.014 * breath
                    - 0.097 * step * cos(p)
                    - 0.132 * inhale
                    + 0.232 * vent
                    + 0.037 * hit
                    - 0.161 * trace
                    - 0.112 * bow,
                    0.023 * cos(p)
                    + 0.082 * step
                    + 0.153 * inhale
                    - 0.017 * vent
                    + 0.146 * hit
                    + 0.148 * trace
                    - 0.081 * kneel,
                )
            )
        else:
            hand = Q(
                X,
                0.018
                + 0.027 * breath
                - 0.059 * step * cos(p)
                - 0.076 * inhale
                + 0.165 * vent
                - 0.066 * hit
                - 0.134 * listen
                + 0.076 * kneel,
            )
            target = h + V(
                (
                    0.037 * breath
                    + 0.034 * step
                    + 0.087 * inhale
                    - 0.398 * vent
                    - 0.081 * hit
                    - 0.117 * trace,
                    -0.044 * breath
                    + 0.076 * step * cos(p)
                    + 0.181 * inhale
                    - 0.576 * vent
                    + 0.096 * hit
                    - 0.178 * trace
                    - 0.097 * bow,
                    0.049
                    + 0.017 * breath
                    + 0.064 * step
                    + 0.233 * inhale
                    - 0.079 * vent
                    + 0.171 * hit
                    + 0.238 * trace
                    - 0.304 * bow,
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
