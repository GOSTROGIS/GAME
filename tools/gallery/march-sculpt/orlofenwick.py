"""Orlo Fenwick • Wake usher. Blender 4.3 -- model.glb."""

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
    "Orlo Fenwick", bpy.data.armatures.new("The Penny Mourners")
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
rng = random.Random(71115)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.044, 1.936))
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
    shoulder = V((s * 0.203, 0, 1.594))
    elbow = V((s * 0.289, -0.019, 1.236))
    wrist = V((s * 0.329, -0.224 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((0.359 * s, -0.341 - 0.061 * s, 1.463 + 0.028 * s))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.066 * Z, f"Hand.{s}")
grip = {s: arms[s][2] - 0.063 * Z + 0.036 * F for s in sides}
seat = grip[1] - 0.227 * Z + 0.021 * F
joint("Stool", grip[1], seat, "Hand.1")
joint("Taper", grip[-1], grip[-1] + 0.331 * Z, "Hand.-1")
joint("Flame", grip[-1] + 0.376 * Z, grip[-1] + 0.449 * Z, "Taper")
joint(
    "Sash",
    chest - 0.167 * X - 0.173 * Y,
    chest - 0.196 * X - 0.201 * Y - 0.513 * Z,
    "Root",
)
joint("Paw", seat + 0.037 * F, seat + 0.118 * F, "Stool")

mesh.sculpt()
panel = mesh.front = paint(
    "Usher’s cloth",
    Path(__file__).resolve().parents[3]
    / "site/factions/penny_mourners/orlo_fenwick.png",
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
    return (x / 420, 1 - y / 630)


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
mm = 0.000556


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 86, -107, 112),
    (-207, 117, -64, 149),
    (-173, 129, -39, 175),
    (-121, 141, -18, 195),
    (-79, 157, -3, 213),
    (-41, 169, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the usher’s long chin and sunken cheeks.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 14 * g(x - 107, z + 136, 39, 46)
    f += 24 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 57 * g(x, z + 41, 22, 52)
        + 42 * g(x, z + 97, 33, 34)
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


# Fit a separate complexion atlas to Orlo. Fine pores and liver spots wrap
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
    - 0.394 * dapple(80, 2, 61, 39)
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
tone *= 1 - 0.67 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.574, 0.421, 0.347]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Orlo • cheeks", width=W, height=D)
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
oval(head - 0.176 * Z, 0.083 * X, 0.081 * Y, 0.152 * Z, skin, torso, 26, 17)
sun = finish("Coal flame", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Taper", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-10.2 + 25 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.479 - s * 0.019, 0.512)
    for r, d, m in [
        (0.0096, 0.00206, eye),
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
        - 11 * abs(2 * u - 1) ** 2
        + ((11 if k else -12) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((19 if k else -24) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.476, 0.327, 0.279]) + grad * np.array(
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


# A dark underlayer wraps the occiput and temples. Lay curls in offset
# rows with different twist, radius, length and highlights.
def dome(a, t, r=0):
    bottom = 147 * cos(a) + 19 * cos(2 * a) + 49
    z = bottom + (282 - bottom) * t
    w, y, d = section(z)
    p = pt(w * sin(a), y - d * cos(a) * abs(cos(a) + 1e-8) ** (-0.214), z)
    return p + (p - head).normalized() * (0.003 + r)


grid(27, 78, lambda t, v: (dome(tau * v, t), H, (t, v)), hair)
warm = finish("Umber glints", (0.064, 0.057, 0.054), rough=0.88)
hair.roughness = 0.872
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
# Thin swept-back silver at the temples and a weary, unshaven jaw.
silver = finish("Temple grey", (0.123, 0.112, 0.097), rough=0.903)
velvet = finish("Claret", (0.058, 0.003, 0.004), rough=0.944)
jetblack = finish("Wet print", (0.012, 0.007, 0.004), 0.234, 0.178)
paper = finish("Order of service", (0.381, 0.267, 0.183), rough=0.961)
for i in range(287):
    a = tau * i / 287
    t = rand(0, 0.38) ** 1.51
    q = rand(0.39, 0.86)
    tube(
        lambda u: dome(
            a + 0.197 * u + sin(u * 7 + a) * 0.016,
            t + q * u,
            0.002 + 0.004 * sin(pi * u),
        ),
        lambda u: 0.0017 * (1.11 - u),
        H,
        rng.choice([silver, silver, hair, warm]),
        14,
        4,
    )
for s in sides:
    for i in range(166):
        z = rand(-259, -116)
        r = rand(0.33, 0.979)
        if z > -187 and r < 0.734:
            continue
        x = s * section(z)[0] * r
        q = facepos(x, z, 1.141)
        arc(
            [
                q,
                q + 0.0016 * F - 0.003 * Z,
                q + rand(0.001, 0.004) * s * X - rand(0.004, 0.009) * Z,
            ],
            lambda t: 0.00094 * (1.017 - t),
            H,
            rng.choice([whisker, warm, silver]),
            4,
            4,
        )
    for j in range(3):
        tube(
            lambda t: facepos(s * (44 + 85 * t), -32 - 8 * j - 9 * sin(pi * t), 0.92),
            lambda t: 0.00073 * sin(pi * t),
            H,
            blush if j else fold,
            21,
            5,
        )
    tube(
        lambda t: facepos(s * (39 + 51 * t + 9 * sin(pi * t)), -99 - 95 * t, 1.14),
        lambda t: 0.00049 * sin(pi * t),
        H,
        blush,
        19,
        4,
    )
    tube(
        lambda t: facepos(s * (56 + 39 * t + 13 * sin(pi * t)), -91 - 92 * t, 1.74),
        lambda t: 0.00104 * sin(pi * t),
        H,
        skin,
        19,
        4,
    )
    for i in range(7):
        arc(
            [
                pt(s * 148, 3, -78),
                pt(s * (96 - 3 * i), -77, -237),
                pt(s * (41 + 9 * i), -143, -446),
            ],
            lambda t: 0.004 * sin(pi * t),
            mix("Head", "Chest", 0.333),
            blush if i == 0 else skin,
            15,
            5,
        )
for j in range(5):
    tube(
        lambda t: facepos(183 * (t - 0.5), 78 + 19 * j + 3.1 * sin(11 * t), 1.07),
        lambda t: 0.00057 * sin(pi * t),
        H,
        blush,
        25,
        4,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.209, 0.178, 0.904),
            (0.187, 0.161, 1.087),
            (0.176, 0.149, 1.279),
            (0.169, 0.144, 1.411),
            (0.194, 0.161, 1.519),
            (0.193, 0.141, 1.608),
            (0.172, 0.118, 1.683),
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
        uv(245 + 17 * sin(tau * v), 317 - 129 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(235 + 26 * t, 383 + 14 * v)),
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


# Dovetailed paper collar. Little printed rules face out like miniature broadsides.
for i in range(19):
    a = (i - 9) * tau / 19
    d = Q(Z, a) @ F
    e = Q(Z, a) @ X

    def flier(t, v):
        return (
            V((0, -0.041, 1.736))
            + (0.079 + 0.136 * t) * d
            + (v - 0.5) * (0.082 + 0.063 * t) * e
            + Z * (0.017 - 0.156 * cos(a) * t + 0.017 * sin(t * 12 + i) + 0.002 * i)
        )

    grid(13, 5, lambda t, v: (flier(t, v), torso, uv(143 + 18 * v, 84 + 34 * t)), panel)
    for j in (0, 1):
        tube(lambda t: flier(t, j), 0.0029, torso, paper, 15, 4)
    tube(lambda v: flier(1, v), 0.0031, torso, paper, 7, 4)
    for j in range(5):
        tube(
            lambda v: flier(0.478 + 0.094 * j, 0.168 + v * 0.658) + d * 0.002,
            0.0014,
            torso,
            wood,
            7,
            4,
        )
# Long split coat tightened down the back.
for s in sides:

    def gore(t, v):
        a = s * (0.391 + 0.279 * t + v * (pi - 0.391 - 0.271 * t))
        u = 0.811 - 0.713 * min(1, t / 0.518)
        q = jerkin(u, a, 0.022 + 0.013 * sin(v * 41 + t * 7))
        return q + max(0, (t - 0.518) / 0.482) * V(
            (
                0.166 * sin(a),
                -0.149 * cos(a),
                -0.541 - 0.124 * v + 0.047 * sin(19 * v) + 0.023 * sin(53 * v),
            )
        )

    def liner(t):
        return mix("Chest", f"Apron.{s}", ease((t - 0.163) / 0.26))

    grid(
        43,
        64,
        lambda t, v: (gore(t, v), liner(t), uv(119 + 29 * v, 131 + 331 * t)),
        panel,
    )
    tube(lambda t: gore(t, 0), 0.006, liner, wood, 47, 6)
    for i in range(14):
        t = 0.11 + 0.043 * i
        p = gore(t, 0.041)
        oval(p, 0.012 * X, 0.006 * F, 0.012 * Z, brass, liner(t), 11, 6)
    for j in range(43):
        p = gore(1, rand(0.009, 0.991))
        arc(
            [p, p - 0.021 * Z, p + rand(-0.017, 0.017) * X - rand(0.027, 0.056) * Z],
            lambda t: 0.0041 * (1 - t),
            liner(1),
            tar,
            5,
            4,
        )
    p = gore(0.547, 0.069)
    textile(p, 0.081 * X, 0.033 * Y, 0.079 * Z, liner(0.547), (151, 244))
    buckle(p + 0.036 * F, 0.083 * s, liner(0.547), 0.019)


# Faded velvet sash. Twenty pennies linked by four small rings per coin.
def sash(t, v):
    p = path(
        [
            V((0.171, 0.044, 1.643)),
            V((0.183, -0.112, 1.601)),
            V((0.126, -0.256, 1.417)),
            V((0.044, -0.271, 1.191)),
            V((-0.099, -0.286, 1.002)),
            V((-0.226, -0.241, 0.836)),
            V((-0.244, -0.261, 0.624)),
        ],
        t,
    )
    return (
        p
        + 0.119 * X * (v - 0.5)
        + 0.018 * Z * (v - 0.5)
        + 0.006 * sin(21 * v + t * 11) * F
    )


def belt(t):
    return mix("Chest", "Sash", ease((t - 0.291) / 0.497))


grid(77, 16, lambda t, v: (sash(t, v), belt(t), uv(211 + 23 * v, 126 + 54 * t)), panel)
for i in range(2):
    tube(lambda t: sash(t, i), 0.009, belt, velvet, 54, 6)
for i in range(20):
    t = 0.109 + i * 0.044
    p = sash(t, 0.5) + 0.019 * F
    r = 0.032 if i % 2 else 0.027
    w = belt(t)
    oval(p, r * X, 0.005 * F, r * Z, brass, w, 14, 6)
    ring(p + 0.006 * F, 0.89 * r * X, 0.89 * r * Z, 0.0019, w, copper, 15, 4)
    oval(p + 0.006 * F, 0.010 * X, 0.003 * F, 0.015 * Z, patina, w, 10, 6)
    for s in sides:
        for j in range(2):
            ring(
                p + 0.041 * s * X + 0.017 * j * Z,
                0.008 * X,
                0.011 * Z,
                0.002,
                w,
                brass,
                9,
                4,
            )
for j in range(27):
    p = sash(1, j / 26)
    arc(
        [p, p + 0.007 * F - 0.043 * Z, p + 0.012 * F - rand(0.071, 0.119) * Z],
        lambda t: 0.0029 * (1.05 - t),
        belt(1),
        velvet if j % 3 else hemp,
        7,
        4,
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
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(231 + 16 * sin(tau * v), 379 + 133 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 592 - 51 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (133, 566))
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
        [0.071, 0.077, 0.071, 0.059, 0.064, 0.063, 0.061, 0.055, 0.039],
        lambda u, v: uv(
            104 + 15 * sin(tau * v),
            182 + 99 * u,
        ),
    )
    textile(a, 0.084 * X, 0.091 * Y, 0.096 * Z, group(upper), (118, 156))
    for i in [0.223, 0.314, 0.637, 0.675]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(107, 191 if i < 0.55 else 273, 14, 17),
        )

    for i in range(13):
        t = 0.531 + 0.033 * i
        tube(
            lambda v: sleeve(t + 0.036 * v, v),
            0.006,
            sw(t),
            leather if i % 3 else iron,
            32,
            7,
        )
        for v in [0.311, 0.369]:
            bead(sleeve(t + 0.036 * v, v), 0.0057, sw(t), brass)
    for t in [0.147, 0.372, 0.96]:
        for j in [0, 1]:
            tube(
                lambda v: sleeve(t + 0.018 * j, v),
                0.008,
                sw(t),
                iron if j == 0 else brass,
                33,
            )
        buckle(sleeve(t, 0.43) + 0.012 * F, 0.187 * s, sw(t), 0.019)
    for i in range(12):
        t = 0.57 + i * 0.031
        tube(
            lambda v: leg(t - 0.031 * v, v),
            0.006,
            lw(t),
            leather if i % 3 else iron,
            32,
        )
    buckle(leg(0.847, 0.5) + 0.019 * F, 0, lw(0.847), 0.042)
    for i in range(4):
        bead(leg(0.689 + 0.039 * i, 0.492), 0.006, lw(0.813), brass)
# Four fingers close around the grip or the carrying loop.
for s in sides:
    c = grip[s]
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h, 0.042 * X, 0.049 * Y, 0.045 * Z, skin, w, 17, 11)
    oval(h - 0.033 * Z, 0.043 * X, 0.051 * Y, 0.067 * Z, skin, w, 15, 13)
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
# Empty stool turned toward the visitor. The paw mark stays wet.
w = group("Stool")
c = seat


def top(t, u):
    a = tau * u
    x, z = cos(a), sin(a)
    r = 0.213 * t * (1 + 0.011 * sin(23 * a))
    return (
        c
        + r * (x * X + z * Z)
        + F * (0.039 + 0.003 * sin(53 * x * t) + 0.001 * sin(139 * z * t)),
        w,
        uv(281 + x * t * 61, 222 - z * t * 66),
    )


grid(23, 69, top, panel)
oval(c, 0.214 * X, 0.036 * Y, 0.214 * Z, wood, w, 39, 16)
for i in range(3):
    ring(
        c + (0.041 - 0.024 * i) * F,
        0.213 * X,
        0.213 * Z,
        0.008,
        w,
        wood if i != 1 else iron,
        49,
    )
for i in range(14):
    a = tau * (i + 0.5) / 14
    bead(c + (0.193 * (X * cos(a) + Z * sin(a))) + 0.043 * F, 0.0051, w, brass)
for i in range(3):
    a = tau * i / 3 + 0.181
    n = X * cos(a) + Z * sin(a)
    p = c + 0.131 * n + 0.022 * Y
    q = c + 0.189 * n + 0.271 * Y
    arc([p, q], lambda t: 0.024 + 0.004 * cos(t * 19), w, wood, 14, 9)
    for j in [0.13, 0.21, 0.89]:
        ring(p.lerp(q, j), 0.031 * X, 0.031 * Z, 0.004, w, iron, 14, 5)
p = c + 0.047 * F
for i in range(4):
    x = (i - 1.5) * 0.057
    q = p + x * X + (0.121 - 0.034 * abs(i - 1.5)) * Z
    oval(q, 0.023 * X, 0.006 * F, 0.042 * Z, jetblack, w, 14, 8)
    bead(q + 0.006 * F + 0.014 * Z, 0.002, w, edge)
    arc(
        [q + 0.025 * Z, q + 0.044 * Z, q + 0.081 * Z + 0.007 * X],
        lambda t: 0.003 * (1 - t),
        w,
        jetblack,
        7,
        4,
    )
oval(p - 0.054 * Z, 0.082 * X, 0.004 * F, 0.049 * Z, jetblack, w)
for i in range(3):
    q = p + 0.061 * (i - 1) * X + (-0.031 - 0.034 * abs(i - 1)) * Z
    oval(q, 0.037 * X, 0.007 * F, 0.062 * Z, jetblack, w)
    arc(
        [q, q - 0.074 * Z, q - 0.127 * Z + 0.004 * X],
        lambda t: 0.003 * (1 - 0.96 * t),
        w,
        jetblack,
        7,
        4,
    )
    bead(q - 0.121 * Z, 0.004, w, jetblack)
# Taper and snuffer in a small open cage.
w = group("Taper")
p = grip[-1]
arc([p - 1.117 * Z, p + 0.344 * Z], 0.017, w, wood, 26, 11)
for j in [0, 1, 2, 10, 11, 12, 13]:
    q = p + (0.217 - 0.094 * j) * Z
    arc([q, q + 0.051 * Z], lambda t: 0.023 - 0.007 * sin(t * pi), w, iron, 9, 8)
    ring(q, 0.024 * X, 0.024 * Y, 0.004, w, brass, 13, 5)
c = p + 0.398 * Z
arc([c - 0.13 * Z, c - 0.019 * Z], 0.028, w, paper, 6)
arc([c - 0.139 * Z, c - 0.089 * Z], lambda t: 0.037 + 0.03 * t, w, brass, 5, 13)
for i in [-1, 0, 1]:
    ring(c + 0.093 * i * Z, 0.074 * X, 0.074 * Y, 0.004, w, brass, 24)
for i in range(8):
    n = X * cos(i * tau / 8) + Y * sin(i * tau / 8)
    arc(
        [
            c - 0.101 * Z + 0.062 * n,
            c + 0.068 * n,
            c + 0.069 * n + 0.079 * Z,
            c + 0.151 * Z,
        ],
        0.004,
        w,
        brass,
        16,
        5,
    )
arc([c + 0.136 * Z, c + 0.202 * Z], lambda t: 0.023 * (1.046 - t), w, iron)
arc(
    [c - 0.026 * Z, c + 0.044 * Z, c + 0.017 * F + 0.066 * Z],
    lambda t: 0.021 * sin(pi * t) ** 0.656,
    group("Flame"),
    sun,
    15,
    8,
)
oval(c + 0.003 * F, 0.014 * X, 0.014 * Y, 0.021 * Z, spark, group("Flame"))
# The three-dimensional print leaves the wood, preceded by a ring of drops.
w = group("Paw")
c = seat + 0.041 * F + 1.13 * F
for i in range(4):
    n = c + (i - 1.5) * 0.091 * X + (0.136 - 0.034 * abs(i - 1.5)) * Z
    oval(n, 0.033 * X, 0.014 * F, 0.063 * Z, jetblack, w, 14, 9)
    arc(
        [n, n + 0.074 * Z, n + 0.112 * Z + 0.034 * F],
        lambda t: 0.013 * (1 - t),
        w,
        copper,
    )
    arc(
        [seat + 0.049 * F + 0.041 * i * X, n + 0.196 * Y, n],
        lambda t: 0.008 * sin(pi * t),
        w,
        jetblack,
        12,
        5,
    )
oval(c - 0.069 * Z, 0.127 * X, 0.019 * F, 0.08 * Z, jetblack, w)
for i in range(36):
    a = tau * i / 36
    p = c + 0.243 * (X * cos(a) + Z * sin(a)) + Y * rand(0.016, 0.319)
    oval(p, 0.006 * X, 0.032 * Y, 0.008 * Z, jetblack, w, 8, 4)

mesh.finish("Keep the seat empty")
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
        0.011
        + 0.044 * breath
        + 0.096 * step * cos(p)
        + 0.226 * inhale
        - 0.299 * vent
        - 0.174 * hit
        + 0.139 * trace,
    ) @ Q(
        X,
        0.061
        + 0.026 * cos(p)
        + 0.077 * step
        - 0.093 * inhale
        + 0.201 * vent
        - 0.196 * hit
        + 0.114 * back
        + 0.241 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.136
            + 0.189 * breath
            - 0.484 * inhale
            + 0.249 * vent
            + 0.237 * hit
            + 0.317 * trace,
        )
        @ Q(X, -0.161 + 0.059 * cos(p) + 0.091 * inhale + 0.263 * trace + 0.279 * bow),
    )
    key(
        "Sash",
        Q(
            X,
            -0.027
            + 0.032 * breath
            - 0.311 * step * max(0, -cos(p))
            - 0.073 * inhale
            - 0.237 * vent
            - 0.076 * hit
            - 0.181 * trace
            - 0.317 * kneel,
        )
        @ Q(
            Y,
            0.054 * sin(2 * p)
            + 0.139 * step
            + 0.157 * inhale
            - 0.129 * vent
            + 0.131 * hit,
        ),
    )
    for s in sides:
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.021
                + 0.019 * breath
                - 0.279 * step * max(0, cos(p) * s)
                - 0.133 * vent
                - 0.093 * hit
                - 0.071 * trace
                - 0.162 * kneel,
            )
            @ Q(Y, -s * (0.017 + 0.031 * step + 0.059 * inhale + 0.061 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.016 * breath
                + 0.019 * step * cos(p)
                + 0.043 * inhale
                - 0.037 * vent
                + 0.053 * hit
                - 0.087 * listen
                + 0.015 * kneel,
            ),
        )
    key(
        "Stool",
        Q(
            X,
            0.049 * sin(p)
            + 0.119 * step * cos(p)
            + 0.161 * inhale
            - 0.031 * vent
            + 0.157 * hit
            - 0.109 * trace,
        ),
    )
    key(
        "Taper",
        Q(
            X,
            0.037 * sin(p)
            - 0.115 * step * cos(p)
            - 0.136 * inhale
            + 0.119 * vent
            - 0.059 * hit
            + 0.163 * trace,
        ),
    )
    key(
        "Flame",
        Q(
            X,
            0.197 * sin(5 * p)
            + 0.196 * step
            - 0.419 * inhale
            + 0.553 * vent
            + 0.277 * hit
            - 0.337 * trace,
        ),
    )
    key("Paw")
    paw = rig.pose.bones["Paw"]
    paw.scale = V((1, 1, 1)) * (0.0001 + cue(33, 49, 49.01, 62))
    paw.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                -0.074
                + 0.026 * breath
                - 0.067 * step
                - 0.118 * inhale
                + 0.063 * vent
                + 0.054 * hit
                - 0.016 * trace,
            ) @ Q(
                X,
                0.027
                + 0.037 * breath
                + 0.091 * step * cos(p)
                - 0.219 * inhale
                + 0.163 * vent
                - 0.064 * hit
                + 0.146 * trace
                - 0.069 * kneel,
            )
            target = h + V(
                (
                    -0.024 * breath
                    - 0.037 * step
                    - 0.116 * inhale
                    - 0.081 * vent
                    + 0.027 * hit
                    - 0.036 * trace,
                    -0.044 * breath
                    - 0.119 * step * cos(p)
                    - 0.196 * inhale
                    + 0.173 * vent
                    + 0.047 * hit
                    - 0.223 * trace
                    - 0.096 * bow,
                    0.023 * cos(p)
                    - 0.081 * step
                    + 0.147 * inhale
                    - 0.043 * vent
                    + 0.159 * hit
                    + 0.293 * trace
                    - 0.061 * kneel,
                )
            )
        else:
            hand = Q(
                Z,
                -0.093
                + 0.069 * breath
                - 0.112 * step * cos(p)
                + 0.596 * inhale
                + 0.093 * vent
                - 0.283 * hit
                - 0.371 * listen,
            ) @ Q(
                X,
                -0.029
                + 0.037 * breath
                - 0.116 * step * cos(p)
                - 0.157 * inhale
                + 0.144 * vent
                + 0.077 * hit
                + 0.076 * listen
                - 0.034 * kneel,
            )
            target = h + V(
                (
                    0.028 * breath
                    + 0.046 * step
                    + 0.243 * inhale
                    - 0.379 * vent
                    - 0.081 * hit
                    - 0.108 * trace,
                    -0.031 * breath
                    + 0.129 * step * cos(p)
                    + 0.171 * inhale
                    - 0.441 * vent
                    + 0.096 * hit
                    - 0.056 * trace
                    - 0.099 * bow,
                    0.021 * cos(p)
                    - 0.146 * step
                    + 0.234 * inhale
                    + 0.133 * vent
                    + 0.143 * hit
                    - 0.127 * trace
                    - 0.139 * bow,
                )
            )
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.006
        )
        top, bottom, slide = solve(
            a, k, h, start, target, 0.436 * s * X + 0.571 * Y - 0.77 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)


bake(rig, tuple(counts.values()), pose)
