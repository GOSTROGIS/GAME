"""Mort Tagley • Carver of the joint. Blender 4.3 -- model.glb."""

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
    "Mort Tagley", bpy.data.armatures.new("The Widows of the Ninth Mile")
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
rng = random.Random(519644)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.047, 1.928))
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
    shoulder = V((s * 0.253, 0, 1.643))
    elbow = V((s * 0.351, -0.012, 1.296))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.483, -0.407, 1.539)) if s < 0 else V((0.279, -0.339, 1.016))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.066 * Z, f"Hand.{s}")
    p = head + 0.059 * s * X + 0.141 * F - 0.081 * Z
    joint(f"Whisker.{s}", p, p - 0.163 * Z, "Head")
grip = arms[-1][2] + 0.053 * F + 0.029 * Z
joint("Fork", grip, grip + 0.349 * Z, "Hand.-1")
board = arms[1][2] - 0.051 * X + 0.031 * F - 0.091 * Z
joint("Board", board, board + 0.687 * Z, "Hand.1")
joint("Cloak", chest + 0.307 * X + 0.391 * Z, chest + 0.364 * X - 0.263 * Z, "Chest")
for j in range(6):
    p = chest + V((-0.221 + 0.021 * j, -0.217, -0.171))
    joint(f"Tag.{j}", p, p - 0.171 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Ninth mile brocade",
    Path(__file__).resolve().parents[3] / "site/factions/mile_widows/mort_tagley.png",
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
eye = finish("Unlit eye", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.106, 0.067, 0.038))
leather = finish("Saddle hide", (0.041, 0.027, 0.019))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.257, 0.154, 0.076), 0.74, 0.333)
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
mm = 0.000552


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 121, -103, 112),
    (-207, 137, -78, 149),
    (-173, 144, -42, 175),
    (-121, 157, -23, 195),
    (-79, 174, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the innkeeper’s dry smile and dimple.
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
    f += 27 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 41 * g(x, z + 43, 26, 52)
        + 42 * g(x, z + 88, 37, 34)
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


# Fit a separate complexion atlas to Mort. Fine pores and liver spots wrap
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
tone *= 1 - 0.484 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.506, 0.358, 0.274]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Mort • cheeks", width=W, height=D)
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
            -8 + 11 * u + sin(pi * u) * (-9.8 + 23 * v),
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
        + (24 - 9 * (2 * u - 1)) * abs(2 * u - 1) ** 2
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
penny = finish("Amber sap", (0.603, 0.193, 0.026), 0.211, 0.219, 0.207)
chestnut = finish("September chestnut", (0.086, 0.031, 0.009), 0.039, 0.699)
mahogany = finish("Woodsmoke", (0.027, 0.01, 0.007), rough=0.811)
silk = finish("Bittersweet", (0.259, 0.052, 0.013), 0.027, 0.693)
rag = finish("Ash velvet", (0.021, 0.016, 0.014), rough=0.867)
alloy = finish("Milestone pin", (0.364, 0.344, 0.279), 0.761, 0.318)
# Cheek-length waves are swept behind one ear. The moustache is a
# separate pair of bones, so the two long ends can trail the chin.
for s in sides:
    for i in range(28):
        a = 1.044 + 2.035 * (i / 28)
        p = head + 0.091 * sin(a) * s * X + 0.121 * cos(a) * F + 0.083 * Z
        c = head + 0.132 * sin(a) * s * X + 0.161 * cos(a) * F + 0.018 * Z
        q = head + 0.14 * sin(a) * s * X + 0.157 * cos(a) * F - rand(0.125, 0.166) * Z
        for j in range(4):

            def strand(t):
                return path([p, c, q], t) + V(
                    (
                        sin(11 * t + 3 * a + j * 0.27) * 0.014,
                        0.012 * cos(13 * t + a + j * 0.441),
                        0.008 * sin(9 * t + j * 0.46),
                    )
                )

            tube(
                strand,
                lambda t: (0.015 if j == 0 else 0.0051) * (1 - t**2.38),
                H,
                mahogany if j % 2 else chestnut,
                17,
                5,
            )
    for i in range(62):
        z = rand(-259, -231)
        x = s * rand(4, 74)
        p = facepos(x, z, 1)
        d = rand(0.004, 0.026)
        arc(
            [p, p + 0.006 * F - 0.006 * Z, p + 0.007 * F - d * Z],
            lambda t: 0.0012 * (1 - 0.97 * t),
            H,
            chestnut if i % 3 else whisker,
            5,
            4,
        )
    for i in range(6):
        p = rand(-3, 6)
        tube(
            lambda t: facepos(
                s * (39 + 62 * t + 2 * i),
                -109 - t * (57 - 3 * i) - p * sin(pi * t),
                0.93,
            ),
            lambda t: 0.00097 * sin(pi * t),
            H,
            blush if i % 2 else skin,
            14,
            4,
        )
    m = [
        facepos(s * x, z, r)
        for x, z, r in [(1, -131, 4), (37, -132, 18), (77, -133, 21), (101, -156, 33)]
    ]
    m += [
        m[-1] + V((s * 0.013, -0.046, -0.091)),
        m[-1] + V((s * 0.024, -0.091, -0.227)),
    ]

    def mw(t):
        return mix("Head", f"Whisker.{s}", ease((t - 0.36) / 0.413))

    arc(m, lambda t: 0.0116 * (1 - t**4), mw, chestnut, 25, 8)
    for j in range(16):
        a = tau * j / 16
        tube(
            lambda t: path(m, t)
            + (0.011 - 0.009 * t * t)
            * (F * cos(a + t * 3.9) + sin(a + t * 3.9) * (Z * (1 - t) + t * X)),
            lambda t: 0.0029 * (1 - t**2),
            mw,
            whisker if j % 3 else wood,
            21,
            4,
        )


# The brim rolls to one side in broad scallops. His flat pin bears a
# single road milestone with a barred top and a line at ground level.
def beret(t, v):
    a = v * tau
    r, z = profile(
        [
            (0.091, 0.047),
            (0.116, 0.061),
            (0.189, 0.053),
            (0.203, 0.094),
            (0.166, 0.147),
            (0.091, 0.174),
            (0.003, 0.168),
        ],
        t,
    )
    r += 0.009 * sin(pi * t) * cos(13 * a + t * 5)
    return head + V(
        (
            r * sin(a) - 0.049 * t,
            0.013 - (r + 0.023 * (1 - t)) * cos(a),
            z + 0.036 + 0.041 * sin(a) * sin(pi * t) + 0.009 * sin(a * 7 + t * 9),
        )
    )


grid(
    26,
    68,
    lambda t, v: (beret(t, v), H, uv(358 + 44 * sin(tau * v), 109 - 54 * t)),
    panel,
)
for t in [0.043, 0.129, 0.19]:
    tube(lambda v: beret(t, v), 0.006, H, rag, 54)
p = beret(0.571, 0.022) + 0.004 * F
arc([p, p + 0.041 * Z], 0.017, H, alloy, 6, 8)
bead(p + 0.041 * Z, 0.017, H, alloy)
for h in [0.002, 0.035]:
    arc(
        [p + 0.019 * F - 0.024 * X + h * Z, p + 0.019 * F + 0.024 * X + h * Z],
        0.004,
        H,
        brass,
    )
# A dark underlayer sits between the ears and the waved tips.
for s in sides:

    def nape(t, v):
        a = 1.054 + (pi - 1.054) * v
        z = 0.078 - 0.192 * t - 0.018 * sin(31 * v) * t
        return head + V(
            (s * (0.111 + 0.007 * sin(49 * v + 5 * t)) * sin(a), -0.14 * cos(a), z)
        )

    grid(21, 59, lambda t, v: (nape(t, v), H, (t, v)), mahogany)
    for j in range(21):
        tube(
            lambda t: nape(t, j / 21) + 0.006 * X * s * sin(8 * t + j * 0.33),
            lambda t: 0.006 * (1 - t * t),
            H,
            chestnut,
            13,
            5,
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
        uv(395 + 44 * sin(tau * v), 487 - 165 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(397 + 55 * t, 291 + 15 * v)),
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


# Knife-scored apron. Each half follows its own knee beneath the belt.
def apron(t, v):
    a = 1.376 * (v - 0.5)
    r = 0.279 + 0.066 * t + 0.027 * t * cos(27 * v + t * 7)
    return V(
        (
            0.019 + r * sin(a),
            -0.019 - r * cos(a),
            1.187
            - 0.767 * t
            + 0.183 * v * t
            + 0.011 * sin(61 * v) * t
            + 0.009 * cos(113 * v) * t,
        )
    )


def apw(t, v):
    return mix(
        "Root", f"Apron.{1 if v>.5 else -1}", ease(t / 0.419) * ease(11 * abs(v - 0.5))
    )


grid(
    37,
    68,
    lambda t, v: (apron(t, v), apw(t, v), uv(401 + 157 * v, 601 + 463 * t)),
    panel,
)
for i in range(83):
    v = rand(0.04, 0.97)
    arc(
        [apron(0.994, v), apron(1, v) - Z * rand(0.009, 0.061)],
        0.0013,
        apw(1, v),
        linen,
        4,
        4,
    )
for i in range(3):
    t = 0.221 + 0.026 * i
    tube(lambda v: jerkin(t, tau * v, 0.023), 0.024, jw(t), leather, 63)
buckle(jerkin(0.246, -0.349, 0.067), 0.036, waist, 0.038)
for j in range(4):
    tube(
        lambda v: jerkin(
            0.935 + 0.018 * j, tau * v, 0.013 + 0.017 * sin(26 * tau * v + j * 0.047)
        )
        + 0.007 * j * Z,
        0.009,
        torso,
        linen if j else dark,
        147,
        7,
    )
p = V((-0.168, -0.213, 1.058))
ring(p, 0.071 * X, 0.071 * Z, 0.009, waist, edge, 32)
arc([p + 0.067 * Z, p + 0.148 * Z], 0.016, waist, leather)
for j in range(6):
    w = group(f"Tag.{j}")
    a = (j - 2.5) * 0.212
    q = p + 0.061 * (sin(a * 2.7) * X - cos(a * 2.7) * Z)
    d = sin(a) * X - cos(a) * Z
    ring(q + 0.009 * F, 0.013 * X, 0.031 * Z, 0.004, w, copper, 16)
    arc([q + 0.016 * d, q + 0.181 * d], 0.017, w, floss, 6, 5)
    for i in range(j + 1):
        u = q + (0.083 + 0.016 * i) * d + 0.017 * F
        arc([u - 0.008 * X, u + 0.009 * X + 0.006 * Z], 0.0019, w, wood, 3, 4)
# Dark one-shoulder mantle, tethered at a single brooch.
w = group("Cloak")


def cape(t, v):
    a = v * pi
    return V(
        (
            0.228
            + 0.136 * sin(a)
            - 0.111 * v
            + 0.021 * sin(21 * v + 3 * t)
            - 0.338 * t * v
            + 0.213 * t,
            0.008 - 0.211 * cos(a) + 0.421 * t + 0.024 * cos(31 * v + t * 4),
            1.688
            - 0.051 * v
            - 1.362 * t
            + 0.041 * sin(24 * v + 2 * t)
            + 0.016 * t * sin(113 * v),
        )
    )


grid(
    42,
    77,
    lambda t, v: (cape(t, v), w, uv(148 + 43 * sin(pi * v), 721 + t * 488)),
    panel,
)
for j in range(8):
    v = j * 0.127
    tube(lambda t: cape(t, v), 0.005, w, rag, 31)
for j in range(73):
    v = rand(0.017, 0.986)
    arc([cape(0.986, v), cape(1, v) - rand(0.003, 0.086) * Z], 0.002, w, hair, 4, 3)
oval(cape(0.027, 0.031), 0.051 * X, 0.013 * Y, 0.047 * Z, iron, w, 17, 8)
ring(cape(0.027, 0.031) + 0.009 * F, 0.046 * X, 0.044 * Z, 0.005, w, brass)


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
        [0.103, 0.136, 0.154, 0.139, 0.092, 0.129, 0.114, 0.087, 0.039],
        lambda u, v: uv(311 + 21 * sin(v * tau), 432 - 134 * u),
    )
    textile(a, 0.121 * X, 0.127 * Y, 0.117 * Z, group(upper), (341, 356))
    for j in range(8):
        for x, y in [(0.031, 0.411), (0.543, 0.31)]:

            def fold(t, v):
                u = x + t * y
                b = (j + 0.609 * v + 0.181 * sin(t * pi)) / 8
                c = path([a, k, h], u)
                return c.lerp(
                    sleeve(u, b), 1.02 + sin(t * pi) * (0.086 + 0.126 * sin(pi * v))
                )

            grid(
                11,
                6,
                lambda t, v: (
                    fold(t, v),
                    sw(x + t * y),
                    uv(193 + 21 * v, 344 + t * 64),
                ),
                panel,
            )
            tube(
                lambda t: fold(t, 0.51),
                lambda t: 0.0033 * sin(pi * t),
                lambda t: sw(x + t * y),
                silk,
                11,
                5,
            )
    for j in range(3):
        u = 0.899 + 0.038 * j
        tube(lambda v: sleeve(u + 0.019 * sin(41 * v), v), 0.011, sw(u), linen, 42, 6)
    w = group(f"Hand.{s}")
    oval(h, 0.059 * X, 0.053 * F, 0.067 * Z, skin, w)
    for j in range(4):
        if s < 0:
            p = grip + (0.024 - 0.026 * j) * Z
            u = [
                p - 0.046 * X - 0.034 * F,
                p - 0.043 * X + 0.011 * F,
                p - 0.021 * X + 0.037 * F,
                p + 0.014 * X + 0.031 * F,
                p + 0.023 * X + 0.013 * F,
            ]
        else:
            p = h + 0.023 * (j - 1.5) * Z
            u = [
                p,
                p + 0.063 * F + 0.016 * X,
                p + 0.096 * F - 0.011 * X,
                p + 0.101 * F - 0.044 * X,
                p + 0.097 * F - 0.063 * X,
            ]
        arc(u, lambda t: 0.0141 - 0.0046 * t, w, skin, 14, 7)
        for q in u[1:-1]:
            bead(q, 0.014, w, skin)
        oval(u[-1] + 0.009 * F, 0.009 * X, 0.004 * F, 0.008 * Z, blush, w, 9, 6)
    if s < 0:
        arc(
            [
                h + 0.038 * X,
                h + 0.053 * X + 0.051 * Z,
                grip + 0.029 * X + 0.046 * Z,
                grip + 0.007 * X + 0.048 * Z + 0.021 * F,
            ],
            0.015,
            group("Thumb.-1"),
            skin,
        )
    else:
        arc(
            [
                h + 0.023 * X,
                h + 0.022 * X + 0.071 * Z + 0.054 * F,
                h - 0.039 * X + 0.077 * Z + 0.086 * F,
            ],
            0.017,
            group("Thumb.1"),
            skin,
        )
# Fill the two narrow tines separately so the silhouette stays open.
w = group("Fork")
arc(
    [grip - 0.163 * Z, grip + 0.175 * Z],
    lambda t: 0.018 + 0.004 * cos(9 * pi * t),
    w,
    edge,
    26,
    11,
)
for t in [-0.136, -0.093, 0.066, 0.106, 0.144]:
    bead(grip + t * Z, 0.026, w, alloy)
    ring(grip + t * Z, 0.027 * X, 0.026 * F, 0.004, w, brass, 17)
for s in sides:
    arc(
        [
            grip + 0.161 * Z,
            grip + 0.182 * Z + 0.037 * s * X,
            grip + 0.219 * Z + 0.034 * s * X,
            grip + 0.367 * Z + 0.023 * s * X,
        ],
        lambda t: 0.013 * (1 - t**2.51),
        w,
        alloy,
        21,
        7,
    )
# A damp amber line creeps back across the last score. The angular
# handle is pierced, with the two shoulders tapering into the wood.
w = group("Board")


def plank(x, t, y):
    r = mesh.smooth(
        [0.079, 0.111, 0.114, 0.113, 0.113, 0.111, 0.103, 0.052, 0.051], 8 * t
    )
    return board + Q(Y, 0.177) @ V((x * r, -y, 0.709 * t))


for s in sides:
    grid(
        34,
        22,
        lambda t, v: (
            plank(2 * v - 1, t, 0.039 * s),
            w,
            uv(567 + 39 * v + 47 * t, 583 - 251 * t),
        ),
        panel,
    )
    grid(34, 4, lambda t, v: (plank(s, t, 0.039 * (2 * v - 1)), w, (t, v)), wood)
    grid(
        16,
        4,
        lambda t, v: (plank(2 * t - 1, 0.5 + s * 0.5, 0.039 * (2 * v - 1)), w, (t, v)),
        wood,
    )
    tube(lambda t: plank(s, t, 0.039), 0.0031, w, wood, 24, 5)
p = plank(0, 0.931, 0.039)
oval(p, 0.021 * X, 0.003 * F, 0.021 * Z, sable, w)
ring(p, 0.021 * X, 0.022 * Z, 0.003, w, wood, 17)
for i in range(5):
    t = 0.293 + 0.109 * i
    for x in [0.114, 0.259, 0.404, 0.549]:
        arc([plank(x, t, 0.041), plank(x + 0.037, t + 0.044, 0.041)], 0.0026, w, tar, 4)
    arc(
        [plank(0.024, t + 0.008, 0.042), plank(0.646, t + 0.041, 0.042)],
        0.0024,
        w,
        tar,
        4,
    )
p = plank(0.36, 0.291, 0.046)
arc([p, p - 0.041 * Z + 0.009 * X, p - 0.094 * Z - 0.008 * X], 0.0036, w, penny)
oval(p - 0.094 * Z - 0.008 * X, 0.007 * X, 0.007 * Y, 0.014 * Z, penny, w)

mesh.finish("Joint for the absent guest")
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
        0.019
        + 0.053 * breath
        + 0.117 * step * cos(p)
        - 0.289 * inhale
        + 0.315 * vent
        - 0.173 * hit
        + 0.181 * trace,
    ) @ Q(
        X,
        0.036
        + 0.029 * cos(p)
        + 0.047 * step
        - 0.126 * inhale
        + 0.168 * vent
        - 0.161 * hit
        + 0.116 * back
        + 0.331 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Y,
            0.152
            + 0.049 * breath
            - 0.124 * inhale
            + 0.081 * vent
            + 0.112 * hit
            - 0.136 * trace,
        )
        @ Q(
            X,
            -0.021
            + 0.031 * cos(p)
            + 0.147 * inhale
            - 0.161 * vent
            - 0.213 * trace
            + 0.23 * bow,
        ),
    )
    for s in sides:
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.021
                + 0.019 * breath
                - 0.231 * step * max(0, cos(p) * s)
                - 0.171 * vent
                - 0.079 * hit
                - 0.089 * trace
                - 0.164 * kneel,
            )
            @ Q(Y, -s * (0.017 + 0.031 * step + 0.059 * inhale + 0.061 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.013 * breath
                + 0.016 * step * cos(p)
                - 0.033 * inhale
                + 0.171 * vent * (s > 0)
                + 0.031 * hit
                - 0.054 * trace
                + 0.036 * bow,
            ),
        )
        key(
            f"Whisker.{s}",
            Q(
                X,
                0.073
                + 0.052 * breath
                - 0.135 * step * cos(p + 0.146 * s)
                - 0.213 * inhale
                - 0.426 * vent
                + 0.153 * hit
                - 0.167 * trace
                - 0.442 * bow,
            )
            @ Q(Y, s * (-0.057 - 0.037 * step + 0.051 * inhale - 0.063 * vent)),
        )
    for j in range(6):
        key(
            f"Tag.{j}",
            Q(
                X,
                -0.067
                + 0.048 * sin(p - 0.379 * j)
                - 0.21 * step * cos(p + 0.091 * j)
                + 0.094 * inhale
                - 0.258 * vent
                + 0.197 * hit
                - 0.153 * trace
                - 0.1 * bow,
            ),
        )
    key(
        "Fork",
        Q(
            Y,
            0.029 * breath
            + 0.031 * step
            - 0.066 * inhale
            + 0.027 * vent
            + 0.034 * hit
            + 0.067 * trace,
        ),
    )
    key(
        "Board",
        Q(
            Y,
            0.041 * breath
            + 0.036 * step * cos(p)
            - 0.049 * inhale
            + 0.109 * vent
            + 0.129 * hit
            - 0.207 * trace,
        ),
    )
    key(
        "Cloak",
        Q(
            X,
            0.091
            + 0.047 * breath
            + 0.154 * step * cos(p)
            + 0.207 * inhale
            + 0.113 * vent
            + 0.192 * hit
            + 0.267 * trace
            - 0.36 * kneel,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = (
                Q(
                    Z,
                    0.031
                    - 0.061 * breath
                    + 0.047 * step * cos(p)
                    - 0.196 * inhale
                    + 0.093 * vent
                    + 0.061 * hit
                    - 0.042 * trace,
                )
                @ Q(
                    Y,
                    -0.043
                    + 0.056 * breath
                    + 0.033 * step
                    - 0.234 * inhale
                    + 0.049 * vent
                    + 0.11 * hit
                    + 0.296 * trace
                    + 0.127 * bow,
                )
                @ Q(
                    X,
                    0.103
                    + 0.046 * cos(p)
                    + 0.147 * step * cos(p)
                    - 0.314 * inhale
                    + 1.673 * vent
                    + 0.276 * recover
                    - 0.261 * hit
                    + 0.468 * listen
                    + 0.879 * trace
                    + 0.414 * kneel,
                )
            )
            target = h + V(
                (
                    -0.036 * breath
                    - 0.039 * step
                    - 0.154 * inhale
                    + 0.302 * vent
                    - 0.036 * hit
                    + 0.167 * trace
                    - 0.068 * kneel,
                    -0.036 * breath
                    - 0.108 * step * cos(p)
                    + 0.234 * inhale
                    - 0.485 * vent
                    - 0.064 * hit
                    - 0.164 * trace
                    - 0.068 * bow,
                    0.012
                    + 0.029 * cos(p)
                    - 0.041 * step
                    + 0.216 * inhale
                    - 0.129 * vent
                    + 0.048 * hit
                    + 0.086 * trace
                    - 0.225 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                -0.039
                + 0.039 * breath
                - 0.031 * step * cos(p)
                - 0.109 * inhale
                + 0.262 * vent
                - 0.047 * hit
                - 0.091 * listen,
            ) @ Q(
                X,
                0.031
                + 0.039 * breath
                - 0.033 * step * cos(p)
                + 0.147 * inhale
                + 0.039 * vent
                + 0.116 * hit
                + 0.318 * trace
                + 0.317 * kneel,
            )
            target = h + V(
                (
                    0.019 * breath
                    + 0.037 * step
                    - 0.106 * inhale
                    + 0.213 * vent
                    + 0.041 * hit
                    - 0.123 * trace
                    + 0.051 * bow,
                    -0.017 * breath
                    - 0.043 * step * cos(p)
                    - 0.221 * inhale
                    + 0.116 * vent
                    - 0.041 * hit
                    - 0.221 * trace
                    - 0.084 * bow,
                    0.026
                    + 0.013 * cos(p)
                    + 0.017 * step
                    + 0.178 * inhale
                    + 0.021 * vent
                    + 0.071 * hit
                    + 0.145 * trace
                    - 0.047 * kneel,
                )
            )
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.006
        )
        top, bottom, slide = solve(
            a, k, h, start, target, 0.421 * s * X + 0.637 * Y - 0.781 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)


bake(rig, tuple(counts.values()), pose)
