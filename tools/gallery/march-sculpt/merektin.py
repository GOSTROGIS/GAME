"""Merek Tin • Maker of ration cups. Blender 4.3 -- model.glb."""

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
    "Merek Tin", bpy.data.armatures.new("Keepers of the White Wells")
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
rng = random.Random(214721)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.018, 1.961))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.109, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.191, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.237, 0, 1.665))
    elbow = V((s * 0.382, -0.014, 1.367))
    wrist = V((-0.454, -0.281, 1.622)) if s < 0 else V((0.536, -0.264, 1.443))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.056 * Z, f"Hand.{s}")
    joint(f"Pleat.{s}", arms[s][1], arms[s][1] - 0.307 * Z, f"Arm.{s}")
grip = arms[-1][2] + 0.048 * F
cup = arms[1][2] + 0.056 * F + 0.073 * Z
joint("Hammer", grip, grip + 0.302 * Z, "Hand.-1")
joint("Tankard", cup, cup + 0.178 * Z, "Hand.1")
joint("Tassel", grip - 0.372 * Z, grip - 0.572 * Z, "Hammer")
for i in range(4):
    p = V((-0.009 + 0.093 * i, -0.246 + 0.023 * i, 1.123))
    joint(f"Ration.{i}", p, p - 0.229 * Z, "Root")
joint(
    "Pouch",
    root - 0.296 * X - 0.084 * Y,
    root - 0.339 * X - 0.088 * Y - 0.267 * Z,
    "Root",
)

mesh.sculpt()
panel = mesh.front = paint(
    "White well brocade",
    Path(__file__).resolve().parents[3] / "site/factions/white_wells/merek_tin.png",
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
whisker = finish("Guard hair", (0.021, 0.013, 0.009))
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
hair = finish("Black ash", (0.012, 0.008, 0.005))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000529


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 43, -95, 69),
    (-242, 103, -94, 112),
    (-207, 128, -54, 149),
    (-173, 132, -29, 175),
    (-121, 158, -14, 195),
    (-79, 176, -6, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 123, 24, 151),
    (271, 66, 24, 81),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the maker’s broad flat nose and pocked cheeks.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 11 * g(x - 128, z + 133, 39, 46)
    f += 19 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 22 * g(x, z + 38, 37, 52)
        + 31 * g(x, z + 85, 49, 34)
    )
    f -= 26 * g(x - 41, z + 99, 19, 21) + 19 * g(x, z + 104, 18, 14)
    f += 1.3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 5.49 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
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


# Fit a separate complexion atlas to Merek. Fine pores and liver spots wrap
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
tone *= 1 - 0.133 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.422, 0.293, 0.202]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Merek • cheeks", width=W, height=D)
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
oval(head - 0.176 * Z, 0.069 * X, 0.071 * Y, 0.152 * Z, skin, torso, 26, 17)
sun = finish("Shop lamp", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Coal", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -11 + 18 * u + sin(pi * u) * (-12.2 + 24.6 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.009, 0.504)
    for r, d, m in [
        (0.0069, 0.00195, eye),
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
        z = 36 - 6 * i / 25 + 15 * sin(pi * i / 27) + s * 4 + rand(-3, 3)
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


tar = finish("Soft boot", (0.025, 0.013, 0.01))
gilt = finish("Ornamental wire", (0.397, 0.24, 0.091), 0.76, 0.341)
jade = finish("Lacquer", (0.013, 0.043, 0.033), 0.348, 0.211)
ochre = finish("Toasted silk", (0.284, 0.139, 0.041))
silver = finish("Hammered tin", (0.509, 0.444, 0.377), 0.884, 0.249)
linenLight = finish("Shell silk", (0.516, 0.444, 0.381))
stoneMat = finish("White pebble", (0.686, 0.619, 0.567), 0.192, 0.337)
pearlwork = finish("Nacre", (0.583, 0.484, 0.416), 0.37, 0.27)
peach = finish("Blossom", (0.426, 0.188, 0.139), 0.366, 0.29)
for s in sides:
    for j in range(36):
        x = rand(58, 138)
        z = rand(-121, -39)
        if j % 5 == 0:
            gem(facepos(x * s, z, 0.5), rand(0.001, 0.0024), H, fold, 7, 5)
        else:
            tube(
                lambda t: facepos(x * s + t * 6, z + 9 * t, 1.7),
                0.00047,
                H,
                blush,
                4,
                4,
            )
    for j in range(5):
        tube(
            lambda t: facepos(s * (103 + t * 47), -19 + 21 * t - j * 9, 1.4),
            0.00063,
            H,
            fold,
            11,
            4,
        )
oval(head + 0.051 * Y + 0.064 * Z, 0.112 * X, 0.128 * Y, 0.114 * Z, hair, H, 25, 21)
top = head + 0.062 * Y + 0.17 * Z
oval(top + 0.03 * Y, 0.113 * X, 0.11 * Y, 0.104 * Z, hair, H, 27, 29)
for s in sides:
    for i in range(32):
        q = facepos(s * (137 - 0.093 * i * i), 42 + 4.12 * i, 2)
        arc(
            [
                q,
                q + 0.029 * s * X + 0.041 * Y + 0.036 * Z,
                top + 0.122 * s * X - 0.071 * Z,
                top + 0.064 * s * X + 0.059 * Y,
                top + 0.103 * Z,
                top + 0.093 * Y + 0.011 * s * X,
            ],
            lambda t: 0.009 * (1.028 - t),
            H,
            hair if i % 9 else whisker,
            25,
            5,
        )
for i in range(14):
    a = tau * i / 14
    gem(top - 0.032 * Z + 0.116 * (sin(a) * X + cos(a) * F), 0.024, H, stoneMat, 11, 8)
# The well seal rests against a high fluted collar.
base = head - 0.259 * Z


def throat(u, v):
    a = tau * v
    return (
        base
        + (0.103 - 0.024 * u + 0.0024 * cos(24 * a)) * (sin(a) * X + cos(a) * F)
        + (0.093 - 0.021 * cos(a)) * u * Z
    )


grid(9, 96, lambda u, v: (throat(u, v), torso, (u, v)), jade)
for u in [0.84, 1]:
    tube(lambda t: throat(u, t), 0.0032, torso, gilt, 72, 6)
for j in range(13):
    gem(throat(0.56, (j - 6) / 24), 0.0056, torso, stoneMat, 9, 6)
ring(throat(0.39, 0) + 0.006 * F, 0.013 * X, 0.018 * Z, 0.003, torso, gilt, 24, 6)
gem(throat(0.39, 0) + 0.008 * F, 0.009, torso, pearlwork, 12, 8)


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
            (x * 0.941 + fold) * sin(a),
            -(y * 0.923 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(483 + 76 * sin(tau * v), 467 - 216 * u),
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


def skirt(t, v):
    a = tau * (0.017 + 0.041 * t * t + v * (0.966 - 0.082 * t * t))
    k = 0.252 + 0.196 * t + 0.017 * cos(a * 17 + t * 4) + 0.013 * sin(29 * a)
    return V(
        (
            k * sin(a),
            -(k - 0.04) * cos(a) + 0.04 * t,
            1.211 - 0.951 * t + 0.026 * t * sin(6 * a),
        )
    )


def hw(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v<.5 else -1}",
        ease(t / 0.43) * ease(abs(sin(tau * (0.017 + 0.966 * v))) * 4.7),
    )


grid(
    34,
    97,
    lambda t, v: (
        skirt(t, v),
        hw(t, v),
        uv(384 + 48 * sin(tau * 6 * v), 756 + 458 * t),
    ),
    panel,
)
for i in range(87):
    t = rand(0.837, 0.99)
    v = rand(0.005, 0.992)
    gem(
        skirt(t, v),
        rand(0.001, 0.009),
        hw(t, v),
        pearlwork if i % 2 else linenLight,
        7,
        4,
    )
for j in [0, 1]:
    tube(lambda t: skirt(t, j), 0.007, lambda t: hw(t, j), gilt, 46)


def band(t, d):
    return jerkin(0.247 + d + 0.036 * cos(t * tau), tau * t, 0.046)


leather_band(band, lambda t: waist, 0.086)
buckle(band(0.076, 0) + 0.014 * F, -0.123, waist, 0.039)
for i in range(4):
    p = V((-0.009 + 0.093 * i, -0.246 + 0.023 * i, 1.123))
    w = group(f"Ration.{i}")
    q = p - (0.137 + 0.073 * i) * Z - 0.092 * Y
    d = 1 - 0.117 * i
    arc([band(0.043 * i, 0), p, p + 0.017 * X - 0.066 * Z], 0.005, w, brass)
    ring(p, 0.017 * X, 0.018 * Z, 0.005, w, brass)
    for s in sides:
        arc([p, q + 0.067 * s * d * X], 0.003, w, gilt)

    def tin(t, v):
        return q + 0.061 * d * (cos(v * tau) * X + sin(v * tau) * Y) - 0.118 * d * t * Z

    grid(11, 22, lambda t, v: (tin(t, v), w, (t, v)), silver)
    for j in [0, 1]:
        tube(lambda v: tin(j, v), 0.006, w, gilt, 24)
    oval(q - 0.112 * d * Z, 0.061 * d * X, 0.061 * d * Y, 0.011 * d * Z, silver, w)
w = group("Pouch")
c = root - 0.341 * X - 0.124 * Y - 0.129 * Z
arc([band(0.825, 0), c + 0.089 * Z], 0.021, w, wood, 13)
oval(c, 0.117 * X, 0.107 * Y, 0.131 * Z, leather, w)
ring(c + 0.081 * Z, 0.119 * X, 0.116 * Y, 0.016, w, wood, 32)
for i in range(17):
    p = c + rand(0.092, 0.144) * Z + rand(-0.079, 0.072) * X + rand(-0.068, 0.072) * Y
    gem(p, rand(0.019, 0.036), w, stoneMat, 11, 8)
for i in range(3):
    p = c - 0.117 * Y - 0.081 * i * Z
    arc([p, p - 0.083 * Z], 0.004, w, straw, 6)
    oval(p - 0.08 * Z, 0.017 * X, 0.016 * Y, 0.027 * Z, stoneMat, w)
for j in [0.347, 0.391, 0.893, 0.963]:
    tube(lambda v: jerkin(j, tau * v, 0.015), 0.009, jw(j), gilt, 63)
for s in sides:
    tube(lambda t: jerkin(0.352 + 0.581 * t, 0.071 * s, 0.012), 0.012, torso, jade, 37)
    for i in range(3):
        t = 0.417 + 0.174 * i
        c = jerkin(t, 0.203 * s, 0.019)
        d = jerkin(t, -0.203 * s, 0.019)
        arc([c, c + 0.013 * F, d + 0.013 * F, d], 0.004, torso, gilt)
        ring(c, 0.012 * X, 0.012 * Z, 0.004, torso, gilt, 13)
    for q in [0, pi]:
        for j in range(3):
            t = 0.463 + 0.133 * j
            v = q + s * (0.379 + 0.401 * (j % 2))
            p = jerkin(t, v, 0.012)
            u = Q(Z, v) @ X
            n = Q(Z, v) @ F
            arc(
                [
                    p,
                    jerkin(t - 0.043, v - 0.153 * s, 0.022),
                    jerkin(t - 0.087, v - 0.081 * s, 0.019),
                ],
                0.0023,
                torso,
                gilt,
                13,
            )
            for a in range(5):
                d = Q(n, tau * a / 5)
                oval(
                    p + d @ (0.018 * Z),
                    d @ (0.011 * u),
                    0.004 * n,
                    d @ (0.022 * Z),
                    pearlwork if a % 2 else peach,
                    torso,
                    9,
                    6,
                )
            bead(p + 0.006 * n, 0.009, torso, gilt)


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
        [0.074, 0.091, 0.078, 0.069, 0.077, 0.061, 0.059, 0.052, 0.031],
        lambda t, v: uv(321 + 53 * sin(v * tau * 3), 312 + 101 * t),
    )
    for i in range(24):
        tube(
            lambda t: sleeve(0.041 + 0.404 * t, i / 24),
            0.008,
            lambda t: sw(0.041 + 0.404 * t),
            linenLight,
            18,
            5,
        )
    w = group(f"Pleat.{s}")

    def pleat(t, v):
        r = 0.063 + 0.114 * sin(pi * t) ** 0.561 + 0.023 * cos(27 * tau * v)
        return k + V(
            (
                r * sin(tau * v),
                r * cos(tau * v) - 0.061 * t,
                0.084 - 0.354 * t + 0.022 * cos(v * tau * 3),
            )
        )

    grid(
        29,
        111,
        lambda t, v: (pleat(t, v), w, uv(207 + 63 * sin(v * tau * 6), 382 + 189 * t)),
        panel,
    )
    for i in range(27):
        tube(lambda t: pleat(t, i / 27), 0.004, w, linenLight, 26, 5)
    for j in range(5):
        tube(
            lambda v: sleeve(0.866 + 0.024 * j, v),
            0.008,
            group(lower),
            linenLight if j % 3 else gilt,
            32,
            6,
        )
    c = h + 0.041 * F
    w = group(f"Hand.{s}")
    oval(h, 0.048 * X, 0.047 * F, 0.052 * Z, skin, w)
    for j in range(4):
        if s < 0:
            p = grip + (0.037 - 0.026 * j) * Z
            seq = [
                p - 0.04 * X - 0.019 * F,
                p - 0.037 * X + 0.021 * F,
                p - 0.013 * X + 0.041 * F,
                p + 0.021 * X + 0.039 * F,
                p + 0.033 * X + 0.02 * F,
            ]
        else:
            p = cup + (0.033 * j - 0.043) * Y + 0.073 * X
            seq = [
                h,
                h + 0.049 * Z + 0.053 * X,
                p - 0.053 * Z,
                p + 0.01 * X,
                p + 0.012 * Z,
            ]
        arc(seq, lambda t: 0.014 - 0.006 * t, w, skin, 14, 7)
        oval(seq[-1] + 0.006 * F, 0.006 * X, 0.007 * F, 0.009 * Z, blush, w)
    pts = (
        [
            h,
            h + 0.038 * X + 0.027 * Z,
            grip + 0.029 * X + 0.054 * Z,
            grip + 0.053 * Z + 0.019 * F,
        ]
        if s < 0
        else [
            h,
            h - 0.033 * X + 0.034 * Z,
            cup - 0.087 * X,
            cup - 0.076 * X + 0.032 * Z,
        ]
    )
    arc(pts, lambda t: 0.019 - 0.007 * t, group(f"Thumb.{s}"), skin)
    ring(h, 0.047 * X, 0.049 * Y, 0.006, w, brass)
w = group("Hammer")
arc(
    [grip - 0.37 * Z, grip + 0.281 * Z],
    lambda t: 0.021 + 0.004 * cos(31 * t),
    w,
    copper,
    34,
    14,
)
for i in range(8):
    ring(grip + (0.231 - 0.083 * i) * Z, 0.025 * X, 0.026 * Y, 0.005, w, brass)
top = grip + 0.274 * Z
arc(
    [top - 0.149 * X, top + 0.149 * X],
    lambda t: 0.052 + 0.011 * cos(tau * t),
    w,
    copper,
    29,
    21,
)
for s in sides:
    for j in [0.071, 0.12, 0.144]:
        ring(top + s * j * X, 0.061 * Z, 0.061 * Y, 0.005, w, gilt)
    oval(top + 0.148 * s * X, 0.006 * X, 0.063 * Y, 0.063 * Z, edge, w)
w = group("Tassel")
q = grip - 0.37 * Z
arc([q, q - 0.088 * Z], 0.006, w, thread)
bead(q - 0.081 * Z, 0.019, w, pearlwork)
for i in range(24):
    arc(
        [
            q - 0.094 * Z,
            q - 0.122 * Z,
            q + rand(-0.026, 0.026) * X + rand(-0.027, 0.026) * Y - 0.204 * Z,
        ],
        0.0036,
        w,
        linenLight,
        8,
    )
w = group("Tankard")


def tank(t, v):
    r = 0.097 + 0.004 * cos(6 * pi * t) + 0.002 * cos(27 * tau * v) * sin(33 * t)
    return cup + V((r * sin(tau * v), r * cos(tau * v), 0.214 * t))


grid(31, 39, lambda t, v: (tank(t, v), w, (t, v)), silver)
for j in [0, 0.302, 0.38, 0.943, 0.988]:
    tube(lambda v: tank(j, v), 0.008, w, edge, 38, 6)
for j in [0, 0.067, 0.217]:
    oval(cup + j * Z, 0.103 * X, 0.103 * Y, 0.013 * Z, silver, w, 21, 7)
bead(cup + 0.249 * Z, 0.024, w, silver)
for j in [0.04, 0.167]:
    arc([cup + 0.082 * X + j * Z, cup + 0.194 * X + j * Z], 0.009, w, silver)
p = cup + 0.193 * X + 0.012 * Z
for r, m in [(0.023, silver), (0.018, iron)]:
    grid(
        7,
        23,
        lambda t, v: (
            p + 0.181 * t * Z + r * (sin(v * tau) * X + cos(v * tau) * Y),
            w,
            (t, v),
        ),
        m,
    )
for j in [0, 0.18]:
    ring(p + j * Z, 0.024 * X, 0.024 * Y, 0.005, w, silver)

mesh.finish("The cistern under the second bottom")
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
        0.012
        + 0.039 * breath
        + 0.088 * step * cos(p)
        - 0.271 * inhale
        + 0.263 * vent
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
            + 0.168 * inhale
            - 0.24 * vent
            + 0.211 * hit
            + 0.362 * trace,
        )
        @ Q(X, -0.203 + 0.023 * cos(p) - 0.047 * inhale - 0.183 * trace + 0.359 * bow),
    )
    key(
        "Tassel",
        Q(
            X,
            0.101
            + 0.113 * breath
            - 0.361 * step * cos(p)
            + 0.349 * inhale
            - 0.29 * vent
            + 0.387 * hit
            - 0.781 * trace
            - 0.197 * kneel,
        ),
    )
    key(
        "Hammer",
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
        "Tankard",
        Q(
            Y,
            0.056 * breath
            + 0.044 * step
            - 0.023 * inhale
            + 0.036 * vent
            + 0.251 * hit
            - 0.406 * trace,
        ),
    )
    key(
        "Pouch",
        Q(
            X,
            0.067 * sin(p - 0.413)
            - 0.147 * step * cos(p - 0.36)
            - 0.237 * inhale
            + 0.309 * vent
            + 0.196 * hit
            - 0.197 * trace,
        ),
    )
    for j in range(4):
        key(
            f"Ration.{j}",
            Q(
                X,
                -0.093
                + 0.086 * sin(2 * p - j * 0.173)
                - 0.314 * step * cos(p - 0.31 * j)
                - 0.237 * inhale
                - 0.217 * vent
                + 0.241 * hit
                - 0.223 * trace
                - 0.177 * kneel,
            ),
        )
    for s in sides:
        key(
            f"Pleat.{s}",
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
                - 0.146 * step * max(0, cos(p) * s)
                - 0.111 * vent
                - 0.068 * hit
                - 0.071 * trace
                - 0.071 * kneel,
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
                + 0.041 * vent
                + 0.094 * hit
                - 0.061 * trace,
            ) @ Q(
                X,
                0.037
                + 0.027 * breath
                + 0.163 * step * cos(p)
                - 0.638 * inhale
                + 1.739 * vent
                - 0.342 * hit
                + 0.118 * trace
                - 0.047 * kneel,
            )
            target = h + V(
                (
                    -0.028 * breath
                    - 0.043 * step
                    - 0.167 * inhale
                    + 0.379 * vent
                    - 0.063 * hit
                    - 0.071 * trace,
                    -0.024 * breath
                    - 0.183 * step * cos(p)
                    + 0.069 * inhale
                    - 0.716 * vent
                    + 0.129 * hit
                    - 0.099 * trace
                    - 0.174 * bow,
                    0.042
                    + 0.024 * cos(p)
                    + 0.119 * step
                    + 0.171 * inhale
                    - 0.187 * vent
                    + 0.097 * hit
                    + 0.076 * trace
                    + 0.029 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                0.071
                + 0.026 * breath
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
                    + 0.176 * vent
                    + 0.128 * hit
                    + 0.197 * trace,
                    -0.027 * breath
                    + 0.091 * step * cos(p)
                    - 0.229 * inhale
                    + 0.309 * vent
                    + 0.039 * hit
                    - 0.164 * trace
                    - 0.158 * bow,
                    0.031
                    + 0.026 * breath
                    + 0.051 * step
                    + 0.186 * inhale
                    + 0.074 * vent
                    + 0.097 * hit
                    + 0.324 * trace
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
