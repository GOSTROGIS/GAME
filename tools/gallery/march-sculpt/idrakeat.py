"""Idra Keat • Reader of raised ink. Blender 4.3 -- model.glb."""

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
    "Idra Keat", bpy.data.armatures.new("The Glass Witnesses")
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
rng = random.Random(71331)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.019, 1.938))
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
    shoulder = V((s * 0.243, 0, 1.629))
    elbow = V((s * 0.351, -0.012, 1.296))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.584, -0.349, 1.473)) if s < 0 else V((0.432, -0.388, 1.303))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.066 * Z, f"Hand.{s}")
    e = head + V((0.102 * s, -0.003, -0.069))
    joint(f"Drop.{s}", e, e - 0.074 * Z, "Head")
    train = V((s * 0.298, 0.172, 1.534))
    joint(f"Train.{s}", train, train - 0.832 * Z, "Chest")
pane = arms[-1][2] + 0.157 * X + 0.047 * F + 0.159 * Z
joint("Mirror", pane, pane + 0.226 * Z, "Hand.-1")
scroll = arms[1][2] + 0.087 * X + 0.031 * F + 0.016 * Z
joint("Recipe", scroll, scroll + 0.303 * Z, "Hand.1")
joint("Reflection", pane + 0.063 * F, pane + 0.212 * F, "Mirror")

mesh.sculpt()
panel = mesh.front = paint(
    "Peacock velvet",
    Path(__file__).resolve().parents[3] / "site/factions/glass_witnesses/idra_keat.png",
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
eye = finish("Lime glass", (0.054, 0.108, 0.119), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.066, 0.023, 0.019))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.269, 0.191, 0.119), 0.74, 0.333)
copper = finish("Wire", (0.319, 0.177, 0.089), 0.61, 0.39)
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


skin = finish("Salt skin", (0.141, 0.051, 0.026))
blush = finish("Warm ochre", (0.139, 0.041, 0.016))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Braid silk", (0.008, 0.006, 0.009))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.351, 0.237, 0.133), 0.18, 0.5)
sclera = finish("Ivory", (0.66, 0.601, 0.489))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000535


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 114, -98, 112),
    (-207, 139, -67, 149),
    (-173, 151, -39, 175),
    (-121, 164, -18, 195),
    (-79, 184, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the reader’s lifted cheeks and squared jaw.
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
    f += 19 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 29 * g(x, z + 38, 37, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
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


# Fit a separate complexion atlas to Idra. Fine pores and liver spots wrap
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


tone = np.random.default_rng(23171).normal(0.911, 0.038, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.187 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.012
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(123):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.408, 0.231, 0.163]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Umber skin", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Idra • weathered cheeks", width=W, height=D)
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


grid(121, 127, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.181 * Z, 0.076 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-12.7 + 29.9 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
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
        z = 27 + 27 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.002 * (1.1 - t),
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
    x = 178 * (u - 0.5)
    z = (
        -168
        + 41 * abs(2 * u - 1) ** 2
        + ((16 if k else -22) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((32 if k else -37) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (13.6 + 5.6 * sin(pi * v) - 14.6 * v**3))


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
rgba[:, :, :3] = np.array([0.352, 0.186, 0.132]) + grad * np.array(
    [+0.027, -0.083, -0.04]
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
    lambda u, v: (mouth(u, 0, 0).lerp(mouth(u, 0, 1), v) - 0.00051 * F, H, (u, v)),
    sable,
)
tar = finish("Pitch", (0.018, 0.014, 0.012))
hemp = finish("Hemp", (0.222, 0.142, 0.076))
pale = finish("Hemp fibre", (0.328, 0.236, 0.142))
soot = finish("Charcoal", (0.014, 0.011, 0.009))
patina = finish("Copper loop", (0.469, 0.216, 0.083), 0.69, 0.294)
scar = finish("Spar cut", (0.328, 0.13, 0.088))
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
mirror = finish("Salt silver", (0.389, 0.361, 0.311), 0.831, 0.233)
chip = finish("Broken glass", (0.633, 0.643, 0.669), 0.692, 0.171)
moon = finish("Indigo gleam", (0.052, 0.179, 0.831), 0.528, 0.187, 1.41)
velvet = finish("Storm velvet", (0.009, 0.038, 0.043), rough=0.726)
ink = finish("Raised ink", (0.006, 0.004, 0.009), 0.424, 0.091)
paper = finish("Recipe vellum", (0.511, 0.337, 0.207), rough=0.819)
silk = finish("Garnet sleeve", (0.117, 0.008, 0.009), 0.081, 0.359)
# The smile rises at the corners. Fit the enamel to the ellipse of the
# upper lip, with a darker crescent behind the lower edge.
for i in range(8):
    u = (i + 0.5) / 8

    def enamel(t, v):
        a = 0.109 + 0.782 * (i + 0.896 * v) / 8
        p = mouth(a, 0, 1)
        q = mouth(a, 0, 0)
        return (
            p.lerp(q, 0.034 + 0.534 * t)
            + (0.00074 + 0.0006 * sin(pi * v) * sin(pi * t)) * F
            - 0.00122 * ((2 * v - 1) ** 6) * Z
        )

    grid(6, 6, lambda t, v: (enamel(t, v), H, (t, v)), pearl)
for s in sides:
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (47 + 58 * t + 4 * j),
                -92 - t * (44 + 5 * j) + 2 * sin(pi * t),
                0.98,
            ),
            lambda t: 0.0013 * sin(pi * t),
            H,
            skin if j else fold,
            12,
            4,
        )
    e = head + V((0.102 * s, -0.003, -0.069))
    w = group(f"Drop.{s}")
    bead(e, 0.009, H, brass)
    arc([e, e - 0.031 * Z], 0.0023, w, brass)
    oval(e - 0.042 * Z, 0.011 * X, 0.01 * Y, 0.02 * Z, chip, w, 7, 5)
    ring(e - 0.043 * Z, 0.013 * X, 0.021 * Z, 0.0022, w, mirror)
# Build coiled plaits outwards from the cap, overlapping the ends
# between levels. A separate silver chain crosses the braided crown.
c = head + 0.123 * Z + 0.036 * Y + 0.018 * X
oval(c, 0.114 * X, 0.122 * Y, 0.143 * Z, hair, H, 28, 18)
for j in range(8):
    h = 0.033 * j
    r = 0.152 - 0.076 * (j / 7) ** 2.87
    for i in range(3):

        def plait(t):
            a = tau * t
            phase = i * tau / 3 + a * 16 + j
            n = 0.011 * cos(phase)
            return head + V(
                (
                    (r + n) * sin(a) + 0.004 * j,
                    0.013 + 0.009 * j - (r + 0.016 + n) * cos(a),
                    0.017
                    + h
                    + 0.059 * cos(a)
                    + 0.011 * sin(phase)
                    - 0.019 * sin(a + j * 0.319),
                )
            )

        tube(plait, 0.0181, H, hair if i else ink, 147, 6)
for j in range(3):

    def strand(t):
        a = tau * t
        r = 0.204 - 0.018 * j
        return c + V(
            (
                r * sin(a) + 0.021,
                0.007 - r * cos(a),
                -0.061 + 0.075 * j + 0.053 * cos(a + 0.817 * j) + 0.022 * sin(2 * a),
            )
        )

    tube(strand, 0.0027, H, brass, 77, 5)
    for i in range(23):
        bead(strand(i / 23), 0.0083 if not i % 4 else 0.0117, H, chip)
oval(
    head + 0.228 * Z + 0.041 * Y + 0.031 * X,
    0.094 * X,
    0.114 * Y,
    0.053 * Z,
    hair,
    H,
    23,
    12,
)
for i in range(4):

    def circlet(t):
        a = tau * t
        r = 0.079 - 0.016 * i + 0.006 * cos(17 * a)
        return (
            head
            + 0.04 * Y
            + 0.031 * X
            + (0.242 + 0.011 * i + 0.014 * cos(a) + 0.004 * sin(17 * a)) * Z
            + r * (cos(a) * F + sin(a) * X)
        )

    tube(circlet, 0.013, H, hair, 93, 6)
    for j in range(7):
        bead(circlet(j / 7) + 0.009 * Z, 0.006, H, chip)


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
            (0.9 * x + fold) * sin(a),
            -(0.91 * y + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(548 + 22 * sin(tau * v), 517 - 132 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(472 + 14 * t, 716 + 27 * v)),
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


# Deep garnet gore flanked by gold stitchwork, opening into a full
# velvet skirt weighted to either knee.
def dress(t, v, r=0):
    a = tau * v
    size = (
        0.224
        + 0.342 * t**1.321
        + 0.017 * sin(21 * a + 4 * t)
        + 0.021 * sin(9 * a - 4 * t)
        + r
    )
    return V(
        (
            size * sin(a),
            -size * cos(a) + 0.083 * t - 0.026,
            1.173 - 0.941 * t + 0.023 * t * sin(11 * a) + 0.017 * t * cos(37 * a),
        )
    )


def dw(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.578) * ease(4 * abs(sin(tau * v))),
    )


grid(
    39,
    109,
    lambda t, v: (dress(t, v), dw(t, v), uv(299 + 31 * sin(v * tau), 705 + t * 572)),
    panel,
)
grid(
    31,
    42,
    lambda t, v: (
        dress(t, 0.188 * (v - 0.5), 0.029),
        dw(t, 0.188 * (v - 0.5)),
        uv(488 + 89 * v, 591 + t * 754),
    ),
    panel,
)
for s in sides:
    grid(
        38,
        11,
        lambda t, v: (
            dress(t, s * (0.083 + 0.029 * v), 0.044),
            dw(t, s * 0.096),
            uv(446 + 31 * v - 99 * t, 718 + t * 562),
        ),
        panel,
    )
    for i in [0.086, 0.111]:
        tube(
            lambda t: dress(t, s * i, 0.044),
            0.0043,
            lambda t: dw(t, s * i),
            brass,
            46,
            6,
        )

    def train(t, v):
        return V(
            (
                s * (0.182 + 0.148 * sin(pi * v) + 0.134 * t + 0.034 * cos(33 * v + t)),
                0.016 + 0.224 * v + 0.481 * t + 0.026 * cos(17 * v + t * 4),
                1.623 - 1.151 * t - 0.056 * v + 0.037 * sin(21 * v),
            )
        )

    w = group(f"Train.{s}")
    grid(36, 48, lambda t, v: (train(t, v), w, uv(304 + 41 * v, 727 + 502 * t)), panel)
    for v in [0, 0.998]:
        tube(lambda t: train(t, v), 0.004, w, copper, 37)
    for side in [0, 1]:
        grid(
            29,
            13,
            lambda t, v: (
                jerkin(0.254 + t * 0.609, s * (0.249 + 1.32 * v) + side * pi, 0.018),
                jw(0.254 + t * 0.609),
                uv(441 + 27 * v, 466 - 56 * t),
            ),
            panel,
        )
    for j in range(4):
        tube(
            lambda t: jerkin(0.277, 0.06 * s + 1.241 * s * t, 0.019) + 0.044 * t * Z,
            0.004,
            waist,
            brass,
            19,
        )
for j in range(3):
    p = jerkin(0.231, 0.017, 0.039) - 0.037 * j * Z
    bead(p, 0.009, waist, chip)
    arc([p, p - 0.039 * Z], 0.0021, waist, brass)


def ruff(t, v):
    a = v * tau
    r = 0.096 + 0.039 * t + 0.019 * cos(27 * a + t * 3)
    return head + V(
        (
            r * sin(a),
            -r * cos(a) + 0.019,
            -0.286 + 0.108 * t - 0.027 * cos(a) + 0.009 * sin(18 * a),
        )
    )


grid(14, 168, lambda t, v: (ruff(t, v), torso, (t, v)), iron)
tube(lambda v: ruff(1, v), 0.0032, torso, chip, 169, 5)
for j in range(27):
    tube(lambda t: ruff(t, j / 27 - t * 0.0177), 0.0033, torso, mirror, 11, 5)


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
        lambda u, v: (boot(u, v), shoe, uv(462 + 17 * sin(tau * v), 1492 - 33 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (466, 1483))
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
        [0.082, 0.083, 0.092, 0.079, 0.063, 0.061, 0.056, 0.047, 0.034],
        lambda u, v: uv(542 + 19 * sin(tau * v), 766 + 274 * u),
    )
    oval(a, 0.118 * X, 0.126 * Y, 0.122 * Z, velvet, group(upper))
    for j in range(12):
        t = 0.543 + 0.034 * j
        bead(sleeve(t, 0.211), 0.0057, sw(t), mirror)
    # Individual mirror scales over the shoulders. Each ridge has its
    # own bevel to break the light on the turn of the arm.
    w = group(upper)
    for i in range(4):
        for j in range(11):
            p = (j + 0.419 * (i % 2)) / 11 * tau
            d = s * cos(p) * X + sin(p) * F
            b = d.cross(Z)
            c = (
                a
                + 0.141 * Z
                + 0.031 * s * X
                + 0.079 * d
                - 0.054 * i * Z
                + 0.029 * i * d
            )

            def scale(t, v):
                return (
                    c
                    + 0.084 * t * d
                    - 0.117 * t * Z
                    + 0.043 * (2 * v - 1) * (1 - t**5) * b
                    + 0.011 * (1 - abs(v * 2 - 1)) * Z
                )

            grid(
                5,
                4,
                lambda t, v: (scale(t, v), w, (v, t)),
                [iron, mirror, edge, chip][(j + j // 3 + i) % 4],
            )
            tube(lambda v: scale(v, 1), 0.0017, w, edge, 6, 4)
    w = group(f"Hand.{s}")
    oval(h, 0.043 * X, 0.041 * F, 0.057 * Z, skin, w)
    for j in range(4):
        p = h + (0.038 - 0.022 * j) * Z
        if s < 0:
            u = [
                p,
                p - 0.024 * X + 0.039 * F,
                p - 0.006 * X + 0.087 * F,
                p + 0.044 * X + 0.091 * F,
                p + 0.067 * X + 0.079 * F,
            ]
        else:
            u = [
                p,
                p + 0.036 * X + 0.049 * F,
                p + 0.071 * X + 0.066 * F,
                p + 0.104 * X + 0.071 * F,
                p + 0.13 * X + 0.054 * F,
            ]
        arc(u, lambda t: 0.0114 - 0.0047 * t, w, skin, 13, 7)
        for b in u[1:3]:
            bead(b, 0.011, w, skin)
        oval(u[-1] + 0.005 * F, 0.008 * X, 0.003 * F, 0.005 * Z, blush, w, 8, 5)
        if j == 1:
            ring(u[2], 0.012 * F, 0.012 * Z, 0.0022, w, chip)
    arc(
        [h, h + 0.021 * X + 0.039 * Z, h + 0.044 * X + 0.066 * Z],
        0.013,
        group(f"Thumb.{s}"),
        skin,
    )
# The octagonal mirror samples the blue central reflection only. The
# advancing diagonal line continues into nine independently cut facets.
w = group("Mirror")


def frame(t, v):
    z = 0.533 * (t - 0.5)
    width = 0.146 - 0.064 * max(0, (abs(t - 0.5) - 0.348) / 0.152)
    return pane + z * Z + width * (2 * v - 1) * X


for s in sides:
    grid(
        36,
        27,
        lambda t, v: (frame(t, v) + s * 0.018 * F, w, uv(144 + 115 * v, 323 - 215 * t)),
        panel if s > 0 else iron,
    )
    for i in [0, 1]:
        tube(lambda t: frame(t, i) + s * 0.018 * F, 0.014, w, mirror, 41, 7)
        tube(lambda v: frame(i, v) + s * 0.018 * F, 0.014, w, mirror, 11, 7)
        for k in range(14):
            bead(frame((k + 0.5) / 14, i) + s * 0.026 * F, 0.008, w, chip)
    for i in [0, 1]:
        p = frame(i, 0.5)
        ring(p, 0.037 * X, 0.036 * Z, 0.006, w, edge, 31)
        bead(p, 0.021, w, mirror)
        arc(
            [
                p + 0.039 * s * X,
                p + 0.051 * s * X + 0.051 * (2 * i - 1) * Z,
                p + 0.014 * s * X + 0.053 * (2 * i - 1) * Z,
                p + 0.023 * s * X + 0.037 * (2 * i - 1) * Z,
            ],
            0.006,
            w,
            mirror,
            15,
        )
crack = [
    frame(t, v) + 0.024 * F
    for t, v in [
        (0.193, 0),
        (0.332, 0.19),
        (0.367, 0.326),
        (0.546, 0.468),
        (0.597, 0.597),
        (0.741, 0.664),
        (0.835, 0.891),
        (0.914, 0.928),
        (0.994, 0.836),
    ]
]
arc(crack, 0.0034, w, ink, 34, 5)
w = group("Reflection")
for i in range(8):
    p = crack[i] + 0.039 * F
    q = crack[i + 1] + 0.039 * F
    z = p.lerp(q, 0.46) + (-1) ** i * 0.021 * X
    grid(
        4,
        3,
        lambda t, v: (p.lerp(q, v).lerp(z, t), w, (t, v)),
        mirror if i % 2 else moon,
    )
    tube(lambda t: p.lerp(q, t), 0.0029, w, moon, 8, 4)
# Paired curls and individually raised drops tactile against the scroll.
w = group("Recipe")


def parchment(t, v):
    return scroll + Q(Y, 0.493) @ V(
        (
            0.237 * (v - 0.5),
            -0.017 * sin(pi * t) - 0.004 * sin(8 * v + 3 * t),
            0.481 * (t - 0.5) + 0.006 * sin(23 * v) * t * t,
        )
    )


grid(
    39,
    27,
    lambda t, v: (parchment(t, v), w, uv(724 + 74 * v + 64 * t, 501 - 169 * t)),
    panel,
)
for s in sides:

    def curl(t, v):
        return parchment(0.5 + 0.5 * s, v) + Q(Y, 0.493) @ (
            (0.044 - 0.025 * t) * (sin(t * 9) * s * Z + cos(t * 9) * F) - 0.044 * F
        )

    grid(28, 22, lambda t, v: (curl(t, v), w, (v, t)), paper)
    tube(lambda v: curl(1, v), 0.0033, w, pale, 19, 5)
for i in range(6):
    for j in range(14):
        if rng.random() < 0.29:
            continue
        p = parchment(0.051 + 0.067 * j, 0.108 + i * 0.158) + 0.004 * F
        bead(p, rand(0.0048, 0.0088), w, ink)

mesh.finish("The advancing crack")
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
        - 0.244 * inhale
        + 0.276 * vent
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
        + 0.171 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Y,
            -0.136
            + 0.049 * breath
            - 0.124 * inhale
            + 0.081 * vent
            + 0.112 * hit
            - 0.136 * trace,
        )
        @ Q(
            X,
            -0.153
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
                - 0.139 * step * max(0, cos(p) * s)
                - 0.079 * vent
                - 0.079 * hit
                - 0.089 * trace
                - 0.093 * kneel,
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
            f"Train.{s}",
            Q(
                X,
                0.063
                + 0.037 * breath
                + 0.161 * step * cos(p + 0.371 * s)
                + 0.184 * inhale
                - 0.121 * vent
                + 0.174 * hit
                + 0.131 * trace
                - 0.231 * bow,
            ),
        )
        key(
            f"Drop.{s}",
            Q(
                X,
                0.126 * breath
                + 0.437 * step * cos(p + 0.512 * s)
                - 0.416 * inhale
                + 0.376 * vent
                + 0.347 * hit
                + 0.216 * trace
                - 0.271 * bow,
            ),
        )
    key(
        "Mirror",
        Q(
            Y,
            0.031 * breath
            + 0.044 * step
            - 0.093 * inhale
            + 0.037 * vent
            + 0.039 * hit
            + 0.141 * trace,
        ),
    )
    key(
        "Recipe",
        Q(
            Y,
            -0.038 * breath
            + 0.041 * step * cos(p)
            + 0.153 * inhale
            - 0.117 * vent
            + 0.064 * hit
            - 0.104 * trace,
        ),
    )
    flight = cue(34, 49, 49.01, 62)
    key(
        "Reflection",
        Q(
            Z,
            0.036 * breath
            + 0.069 * step
            + 0.124 * inhale
            + 0.277 * vent
            + 0.151 * hit
            - 0.241 * trace,
        )
        @ Q(Y, 3.121 * flight),
        flight * (1.471 * F - 0.146 * Z + 0.012 * X),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = (
                Q(
                    Z,
                    0.091
                    - 0.063 * breath
                    + 0.063 * step * cos(p)
                    - 0.368 * inhale
                    - 0.049 * vent
                    + 0.094 * hit
                    + 0.314 * trace,
                )
                @ Q(
                    Y,
                    -0.129
                    + 0.049 * breath
                    + 0.041 * step
                    - 0.123 * inhale
                    + 0.232 * vent
                    + 0.178 * hit
                    - 0.167 * trace
                    + 0.151 * bow,
                )
                @ Q(
                    X,
                    0.042
                    + 0.033 * cos(p)
                    + 0.139 * step * cos(p)
                    - 0.247 * inhale
                    - 0.017 * vent
                    + 0.221 * recover
                    - 0.267 * hit
                    + 0.097 * listen
                    - 0.148 * trace
                    + 0.273 * kneel,
                )
            )
            target = h + V(
                (
                    -0.042 * breath
                    - 0.041 * step
                    - 0.164 * inhale
                    + 0.221 * vent
                    - 0.054 * hit
                    + 0.069 * trace
                    - 0.033 * kneel,
                    -0.043 * breath
                    - 0.129 * step * cos(p)
                    + 0.206 * inhale
                    - 0.373 * vent
                    - 0.071 * hit
                    - 0.152 * trace
                    - 0.041 * bow,
                    0.046
                    + 0.026 * cos(p)
                    - 0.137 * step
                    + 0.196 * inhale
                    - 0.157 * vent
                    + 0.069 * hit
                    + 0.101 * trace
                    - 0.216 * kneel,
                )
            )
        else:
            hand = Q(
                Z,
                -0.071
                + 0.068 * breath
                - 0.047 * step * cos(p)
                - 0.253 * inhale
                + 0.139 * vent
                - 0.134 * hit
                - 0.358 * listen,
            ) @ Q(
                X,
                0.038
                + 0.041 * breath
                - 0.079 * step * cos(p)
                - 0.171 * inhale
                + 0.189 * vent
                + 0.221 * hit
                + 0.181 * trace
                - 0.06 * kneel,
            )
            target = h + V(
                (
                    0.019 * breath
                    + 0.024 * step
                    - 0.341 * inhale
                    + 0.176 * vent
                    + 0.051 * hit
                    - 0.381 * trace
                    + 0.068 * bow,
                    -0.041 * breath
                    - 0.063 * step * cos(p)
                    - 0.168 * inhale
                    + 0.101 * vent
                    - 0.044 * hit
                    - 0.178 * trace
                    - 0.027 * bow,
                    0.016
                    + 0.054 * cos(p)
                    + 0.027 * step
                    + 0.21 * inhale
                    + 0.114 * vent
                    + 0.131 * hit
                    + 0.21 * trace
                    - 0.109 * bow,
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
