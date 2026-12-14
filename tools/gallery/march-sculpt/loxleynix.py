"""Loxley Nix • Cage singer. Blender 4.3 -- model.glb."""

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
    "Loxley Nix", bpy.data.armatures.new("Caged voices")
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
rng = random.Random(766941)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 2.263))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.129, 0, 1.05))
    knee = V((s * 0.161, -0.079, 0.578))
    ankle = V((s * 0.179, 0.006 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.247, 0, 1.647))
    elbow = V((s * 0.526, -0.029, 1.451))
    wrist = V((-0.648, -0.339, 1.649)) if s < 0 else V((0.667, -0.238, 1.817))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.197 * s * X, root + 0.347 * s * X - 0.614 * Z, "Root")
    p = V((s * 0.331, -2.282, 0.043))
    joint(f"Echo.{s}", p, p + 0.269 * Z, "Root")
    p = shoulder + 0.114 * F
    joint(f"Mask.{s}", p, p - 0.153 * Z, f"Arm.{s}")
handle = arms[-1][2] + 0.079 * F
joint("Fork", handle, handle + 0.424 * Z, "Hand.-1")
for s in sides:
    p = handle + 0.207 * Z + 0.087 * s * X
    joint(f"Note.{s}", p, p + 0.467 * Z, "Fork")
joint("Throat", 1.706 * Z, 2.207 * Z, "Chest")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


painting = (
    Path(__file__).resolve().parents[3] / "site/factions/black_signal/loxley_nix.png"
)
panel = mesh.front = paint(
    "Opera satin", painting if painting.is_file() else Path("loxley_nix.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Violet skin", (0.246, 0.098, 0.166), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Black ink", (0.009, 0.002, 0.006), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.194, 0.161, 0.126), rough=0.784)
pearl = finish("Opal", (0.803, 0.729, 0.596), 0.121, 0.129)
brass = finish("Cast brass", (0.388, 0.201, 0.071), 0.774, 0.327)
tar = finish("Oiled leather", (0.067, 0.029, 0.013), 0.051, 0.551)
gilt = finish("Filed edges", (0.636, 0.386, 0.164), 0.689, 0.394)
charcoal = finish("Blackened brass", (0.073, 0.046, 0.026), 0.781, 0.359)
iron = finish("White steel", (0.512, 0.531, 0.581), 0.89, 0.231)
chalk = finish("Chalk", (0.692, 0.557, 0.443), 0.028, 0.686)
cedar = finish("Cedar cut", (0.351, 0.138, 0.033), 0.037, 0.648)
reed = finish("Split rush", (0.142, 0.078, 0.031), 0.017, 0.837)
scour = finish("Cedar stain", (0.436, 0.332, 0.203), rough=0.711)
blush = finish("Soft crease", (0.113, 0.034, 0.021), rough=0.914)
nail = finish("Shell", (0.349, 0.171, 0.113), rough=0.611)
sock = finish("Lost wool", (0.326, 0.013, 0.008), rough=0.911)
rib = finish("Spun wool", (0.493, 0.024, 0.009), rough=0.867)
blue = finish("Night teal", (0.008, 0.031, 0.046), rough=0.914)
linen = finish("Clean linen", (0.691, 0.578, 0.454), rough=0.857)
velvet = finish("Old rust", (0.173, 0.046, 0.011), rough=0.793)
white = finish("Ash dust", (0.216, 0.194, 0.171), rough=0.957)
stone = finish("Vesicular rock", (0.036, 0.026, 0.019), rough=0.851)
fire = finish("Ember light", (0.991, 0.141, 0.016), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Mulberry", (0.077, 0.011, 0.019), rough=0.896)
wine = finish("Wine ribbon", (0.155, 0.023, 0.042), rough=0.638)
warm = finish("Vesper", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Matins", (0.151, 0.607, 1), 0.017, 0.501, 2.281)
ivory = finish("Rib", (0.659, 0.491, 0.361), rough=0.411)
char = finish("Pitch", (0.011, 0.004, 0.009), rough=0.587)
satin = finish("Fuchsia", (0.339, 0.009, 0.071), 0.183, 0.421)
foil = finish("Obsidian", (0.028, 0.019, 0.036), 0.631, 0.261)
ink = finish("Stain", (0.029, 0.003, 0.017), rough=0.769)
azure = finish("Audience", (0.011, 0.617, 0.991), 0.157, 0.223, 3.212)
magenta = finish("Command", (0.997, 0.009, 0.349), 0.113, 0.217, 3.061)
violet = finish("Caged throat", (0.278, 0.013, 0.437), 0.213, 0.391, 0.423)
wisp = finish("Soprano", (0.627, 0.063, 0.936), 0.151, 0.277, 0.817)
lip = finish("Arsenic", (0.147, 0.016, 0.029), rough=0.419)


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


H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000558


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -101, 0.1),
    (-269, 48, -103, 68),
    (-251, 82, -88, 97),
    (-219, 138, -51, 141),
    (-172, 147, -38, 167),
    (-118, 151, -14, 192),
    (-79, 171, -6, 211),
    (-41, 181, 3, 217),
    (0, 176, 9, 217),
    (57, 173, 13, 215),
    (113, 156, 19, 213),
    (166, 139, 24, 189),
    (212, 117, 28, 156),
    (264, 63, 32, 94),
    (283, 1, 39, 1),
]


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
    f = 39 * g(x - 129, z + 119, 37, 54) - 43 * g(x - 127, z + 52, 43, 24)
    f += 33 * g(x - 79, z + 1, 48, 31) - 37 * g(x - 83, z - 31, 53, 23)
    f -= (
        26 * g(x, z - 11, 22, 49)
        + 46 * g(x, z + 39, 23, 51)
        + 49 * g(x, z + 71, 24, 26)
    )
    f -= 21 * g(x - 37, z + 83, 19, 17) + 13 * g(x, z + 94, 14, 19)
    f += 19 * g(x - 26, z + 91, 11, 9) + 9 * g(x - 52, z + 79, 8, 16)
    f += 17 * g(x - 58 + (z + 89) * 1.1, z + 111, 8, 33)
    f -= 26 * g(x, z + 144, 94, 39)
    f += 13 * g(x, z + 203, 57, 11) - 32 * g(x, z + 236, 43, 37)
    f += 11 * g(x - 81, z + 31 + 0.003 * (x - 85) ** 2, 41, 9)
    f += 4 * sin(0.281 * z - 0.0009 * x * x) * g(x, z - 91, 57, 37)
    f -= 23 * g(x - 27, z - 31, 27, 21)
    f += 13 * g(x - 16 - 0.171 * z, z - 49, 8, 41)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


import numpy as np

W, D = 416, 264
a = np.arange(W)[None, :] * tau / W
a -= 0.68 * np.sin(a)
z = np.arange(D)[:, None] * 564 / D - 281
x = np.sin(a) * np.array([section(v)[0] for v in z[:, 0]])[:, None]


def dapple(x0, z0, w, h):
    return np.exp(-((abs(x) - x0) ** 2 / w**2 + (z - z0) ** 2 / h**2)) * np.clip(
        np.cos(a), 0, 1
    )


tone = np.random.default_rng(7565).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.573 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.157 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.559, 0.356, 0.411]
pix[:, :, 0] += 0.059 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(73):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Smoked cheeks", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Loxley • Stage blood", width=W, height=D)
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


grid(127, 144, lambda u, v: (skull(u, v), H, (v, u)), complexion)
for s in sides:
    p = facepos(s * 79, 0, 3)
    oval(p, 0.022 * X, 0.009 * F, 0.011 * Z, char, H, 21, 9)
    oval(p + 0.009 * F, 0.0061 * X, 0.003 * F, 0.007 * Z, magenta, H, 17, 11)
    bead(p + 0.012 * F + 0.002 * Z, 0.0021, H, pearl)
    for j in sides:
        tube(
            lambda t: facepos(
                s * (33 + 93 * t), -13 + 19 * t + 19 * j * sin(pi * t), 7
            ),
            lambda t: 0.0027 * sin(pi * t),
            H,
            ink,
            21,
            5,
        )
    for k in range(4):
        tube(
            lambda t: facepos(
                s * (43 + 101 * t), -25 - k * 9 + 18 * t - 9 * sin(pi * t), 4
            ),
            lambda t: 0.00091 * sin(pi * t),
            H,
            blush,
            21,
            5,
        )
    arc(
        [facepos(s * 16, -33, 7), facepos(s * 32, -86, 6), facepos(s * 39, -83, 3)],
        lambda t: 0.0041 * sin(t * pi),
        H,
        ink,
        13,
        6,
    )
    for j in range(3):

        def tattoo(t):
            a = 5 * t + j
            return facepos(
                s * (57 + 27 * j + 29 * sin(a) + 21 * t),
                57 + 39 * j + 27 * cos(a) + 26 * t,
                5,
            )

        tube(tattoo, lambda t: 0.0046 * sin(t * pi), H, ink, 27, 7)
    tube(
        lambda t: facepos(s * (12 + 114 * t), 41 + 34 * sin(t * pi) - 6 * t, 6),
        lambda t: 0.004 * sin(pi * t),
        H,
        ink,
        21,
        6,
    )
    for i in range(4):
        tube(
            lambda t: facepos(
                s * (8 + 19 * i + 39 * t), 233 - 11 * i - 46 * sin(pi * t) - 67 * t, 4
            ),
            lambda t: 0.0023 * sin(pi * t),
            H,
            ink,
            23,
            6,
        )

    def ear(t, v):
        return head + V(
            (
                s * (0.079 + 0.097 * t),
                -0.019 * cos(v * pi) - 0.016 * sin(pi * t),
                -0.081 + 0.089 * t + 0.087 * (v - 0.5) * (1 - t) ** 0.721,
            )
        )

    grid(21, 13, lambda t, v: (ear(t, v), H, (t, v)), skin)
    for i in [0, 1]:
        tube(lambda t: ear(t, i), lambda t: 0.009 * (1 - t), H, skin, 23, 6)
    tube(
        lambda t: ear(t, 0.449) + 0.014 * F,
        lambda t: 0.007 * sin(pi * t),
        H,
        lip,
        17,
        6,
    )


# A high grin cut into each cheek. Individually spaced incisors beneath the lips.
def smile(t, v):
    x = 222 * (t - 0.5)
    z = -153 + 49 * (2 * t - 1) ** 2 + (v - 0.5) * 49 * sin(pi * t) ** 0.563
    return facepos(x, z, 8)


grid(41, 9, lambda t, v: (smile(t, v), H, (t, v)), char)
for v in [0, 1]:
    tube(lambda t: smile(t, v), lambda t: 0.005 * sin(pi * t) ** 0.479, H, lip, 37, 7)
    for j in range(13):
        t = 0.066 + j * 0.072
        a = smile(t, v) + 0.001 * F
        b = smile(t, 0.384 if v == 0 else 0.602)
        arc(
            [a, b + 0.0007 * F],
            lambda u: 0.0039 * (1 - 0.513 * u) * sin(pi * t) ** 0.53,
            H,
            ivory,
            6,
            7,
        )


# An exposed voice box beats against nine pairs of open ribs.
def sing(t):
    return mix("Throat", "Head", ease((t - 0.79) / 0.179))


def lumen(t, v):
    z = 1.573 + 0.646 * t
    r = (
        0.069
        + 0.038 * (1 - t) ** 3
        - 0.012 * t**4
        - 0.041 * t**21
        + 0.004 * sin(v * 12 * tau + 3 * t)
    )
    return z * Z + r * sin(v * tau) * X + (0.005 + r * cos(v * tau)) * F


grid(31, 56, lambda t, v: (lumen(t, v), sing(t), (t, v)), violet)
for i in range(13):
    tube(
        lambda t: lumen(t, i / 13 + 0.031 * sin(t * 7 + i)),
        lambda t: 0.003 * sin(pi * t),
        sing,
        wisp if i % 2 else wine,
        21,
        6,
    )
for j in range(9):
    u = j / 8
    z = 1.598 + 0.531 * u
    r = 0.192 - 0.083 * u
    for s in sides:

        def rib(t):
            a = pi * (0.034 + 0.963 * t)
            return V(
                (s * r * sin(a), -0.009 + r * cos(a), z - 0.114 * t + 0.019 * sin(a))
            )

        tube(
            rib,
            lambda t: (0.017 - 0.011 * t) * (1 - 0.976 * t**17),
            torso,
            ivory,
            31,
            8,
        )
        for i in [0.37, 0.72]:
            bead(rib(i), 0.017 - 0.006 * i, torso, ivory)
    oval(0.115 * Y + z * Z, 0.039 * X, 0.034 * Y, 0.036 * Z, ivory, torso, 17, 11)
    arc([0.118 * Y + z * Z, 0.189 * Y + z * Z], lambda t: 0.023 * (1 - t), torso, ivory)
arc(
    [0.153 * Y + 1.324 * Z, 0.142 * Y + 1.599 * Z, 0.114 * Y + 2.144 * Z],
    0.026,
    torso,
    ivory,
    23,
)


def jacket(t, v, r=0):
    a = v * tau
    x, y, z = profile(
        [
            (0.266, 0.191, 1.048),
            (0.171, 0.156, 1.273),
            (0.193, 0.17, 1.413),
            (0.267, 0.203, 1.575),
            (0.304, 0.169, 1.664),
            (0.181, 0.154, 1.714),
        ],
        t,
    )
    d = 0.004 * sin(38 * t + 2 * a) + r
    return V(
        (
            (x + d) * sin(a),
            -(y + d) * cos(a),
            z + 0.011 * sin(6 * a) * (1 - t) - 0.181 * max(0, cos(a)) ** 3 * t**3,
        )
    )


def jw(t):
    return mix("Root", "Chest", ease((t - 0.134) / 0.301))


grid(41, 69, lambda t, v: (jacket(t, v), jw(t), uv(471 + 58 * v, 575 - 133 * t)), panel)
grid(9, 43, lambda t, v: (jacket(1, v).lerp(1.647 * Z, t), torso, (t, v)), foil)
for s in sides:
    for j in range(9):
        u = 0.09 + 0.083 * j
        tube(
            lambda t: jacket(u + 0.034 * sin(t * pi), s * (0.041 + 0.411 * t), 0.013),
            0.014,
            jw(u),
            foil,
            27,
            7,
        )
        bead(jacket(u, s * 0.041, 0.031), 0.011, jw(u), brass)

    def cowl(t, v):
        p = jacket(0.728 + 0.259 * t, s * (0.129 + 0.323 * v), 0.011)
        return p + 0.173 * t * t * Z + 0.069 * t**3 * s * X + 0.093 * t * Y

    grid(17, 24, lambda t, v: (cowl(t, v), torso, (t, v)), foil)
    tube(lambda v: cowl(1, v), 0.006, torso, satin, 24, 6)

    def train(t, v):
        a = 0.473 + 0.661 * t + v * (2.66 - 0.671 * t)
        r = 0.219 + 0.196 * t + 0.049 * t * sin(v * 16 + t * 5)
        return V(
            (
                s * (r + 0.026) * sin(a),
                -r * cos(a) + t * 0.169,
                1.206 - 0.877 * t + 0.097 * t * cos(a * 3),
            )
        )

    sw = group(f"Skirt.{s}")
    grid(26, 36, lambda t, v: (train(t, v), sw, uv(267 + 37 * v, 918 + 91 * t)), panel)
    for k in [0, 1]:
        tube(lambda t: train(t, k), 0.011, sw, foil, 24, 6)
    for j in range(6):
        v = j / 6
        tube(lambda t: train(t, v), 0.0061, sw, satin if j % 2 else foil, 24, 5)
    for j in range(2):
        p = train(0.056, 0.061 + 0.057 * j) + 0.037 * F
        for k in range(7):
            ring(p - 0.023 * k * Z, 0.011 * X, 0.016 * Z, 0.0027, sw, brass, 10, 4)
        a = p - 0.151 * Z
        ring(a, 0.017 * X, 0.019 * Z, 0.004, sw, gilt, 13, 5)
        arc([a - 0.019 * Z, a - 0.087 * Z], 0.005, sw, brass)
        arc([a - 0.081 * Z, a - 0.081 * Z + 0.022 * s * X], 0.007, sw, brass)
textile(1.033 * Z, 0.229 * X, 0.19 * Y, 0.189 * Z, waist, (427, 826), 21, 13)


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

    grid(
        38,
        27,
        lambda u, v: (point(u, v), weights(u), patch(u, v)),
        plum if upper.startswith("Arm.") else panel,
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
        [0.119, 0.113, 0.111, 0.108, 0.097, 0.091, 0.081, 0.071, 0.058],
        lambda u, v: uv(423 + 19 * sin(tau * v), 792 + 264 * u),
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
                0.087 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(353 + 19 * sin(tau * v), 1428 - u * 77)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.087 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (369, 1324))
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
        [0.094, 0.097, 0.101, 0.087, 0.079, 0.069, 0.059, 0.046, 0.039],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.103 * X, 0.103 * Y, 0.097 * Z, group(upper), (343, 451))
    tube(lambda v: leg(0.601, v), 0.021, lw(0.601), foil, 37, 7)
    tube(lambda v: leg(0.648, v), 0.012, lw(0.648), satin, 37, 7)
    spur = legs[s][2] + 0.126 * Y
    arc([spur, legs[s][2]], 0.013, shoe, ivory)
    ring(spur, 0.038 * Z, 0.038 * Y, 0.004, shoe, ivory)
    for j in range(12):
        d = sin(tau * j / 12) * Z + cos(tau * j / 12) * Y
        arc(
            [spur + 0.019 * d, spur + 0.052 * d], lambda u: 0.006 * (1 - u), shoe, ivory
        )
    grid(
        27,
        24,
        lambda t, v: (
            sleeve(t, v) + 0.013 * (sleeve(t, v) - path([a, k, h], t)).normalized(),
            sw(t),
            uv(334 + 34 * sin(v * tau), 412 + 93 * t),
        ),
        panel,
    )
    for j in range(7):
        t = 0.409 + j * 0.079
        tube(
            lambda v: sleeve(t + 0.023 * sin(v * tau * 4), v), 0.017, sw(t), foil, 29, 6
        )
    tube(lambda v: sleeve(0.977, v), 0.023, sw(0.977), ivory, 32, 7)
    # The two communion masks face the house even with the arms raised.
    m = group(f"Mask.{s}")
    c = a + 0.123 * F + 0.036 * Z + 0.047 * s * X
    b = 0.906 * s * X + 0.423 * F
    d = 0.906 * F - 0.423 * s * X
    oval(c, 0.093 * b, 0.073 * d, 0.114 * Z, ivory, m, 23, 18)
    oval(c + 0.067 * d - 0.063 * Z, 0.037 * b, 0.011 * d, 0.044 * Z, char, m, 19, 11)
    ring(c + 0.064 * d - 0.063 * Z, 0.041 * b, 0.047 * Z, 0.005, m, ash, 21, 6)
    oval(c + 0.073 * d, 0.012 * b, 0.023 * d, 0.031 * Z, ivory, m, 14, 9)
    for k1 in sides:
        p = c + 0.037 * k1 * b + 0.031 * Z + 0.064 * d
        oval(p, 0.028 * b, 0.012 * d, 0.017 * Z, ink, m, 14, 9)
        arc(
            [p - 0.027 * b + 0.017 * Z, p + 0.023 * Z, p + 0.027 * b + 0.009 * Z],
            0.007,
            m,
            ivory,
        )
        arc(
            [
                c + 0.082 * b * k1,
                c + 0.107 * b * k1 + 0.071 * Z,
                c + 0.071 * b * k1 + 0.166 * Z,
            ],
            lambda u: 0.014 * (1 - u),
            m,
            brass,
            16,
        )
    w = group(f"Hand.{s}")
    oval(h + 0.038 * F, 0.043 * X, 0.051 * Y, 0.041 * Z, skin, w, 14, 11)
    if s < 0:
        for j in range(4):
            q = handle + (0.047 - 0.031 * j) * Z
            pts = [
                q + 0.03 * Y - 0.018 * X,
                q - 0.047 * X,
                q - 0.016 * X + 0.041 * F,
                q + 0.033 * X + 0.033 * F,
            ]
            arc(pts, lambda u: 0.016 - 0.007 * u, w, skin, 16, 7)
            ring(pts[2], 0.014 * Y, 0.014 * Z, 0.004, w, ivory, 14, 5)
            arc(
                [pts[-1], pts[-1] + 0.014 * X - 0.027 * Z],
                lambda u: 0.008 * (1 - u),
                w,
                char,
            )
        arc(
            [
                h + 0.026 * X,
                handle + 0.044 * X + 0.017 * Z,
                handle + 0.021 * F + 0.063 * Z,
            ],
            0.014,
            w,
            skin,
        )
    else:
        p = h + 0.047 * F + 0.034 * Z
        oval(p, 0.047 * X, 0.029 * Y, 0.063 * Z, skin, w, 16, 11)
        for j in range(5):
            d = (0.514 * (j - 2) * X + (0.933 if j else 0.179) * Z).normalized()
            q = p + 0.117 * d + 0.032 * F
            end = q + 0.043 * d - 0.051 * X + 0.031 * F
            arc([p, p + 0.063 * d, q, end], lambda t: 0.016 - 0.008 * t, w, skin, 17, 8)
            ring(
                p + 0.074 * d + 0.006 * F,
                0.017 * d.cross(Y),
                0.016 * Y,
                0.005,
                w,
                ivory,
                14,
                6,
            )
            arc([end, end - 0.039 * X - 0.008 * Z], lambda t: 0.009 * (1 - t), w, ink)

w = group("Fork")
arc([handle - 0.936 * Z, handle + 0.209 * Z], 0.019, w, silver, 23, 12)
for j in [-0.936, -0.876, -0.168, 0.103, 0.147]:
    ring(handle + j * Z, 0.026 * X, 0.026 * Y, 0.007, w, brass, 14, 6)
arc([handle - 0.91 * Z, handle - 1.107 * Z], lambda t: 0.034 * (1 - t), w, iron)
for s in sides:
    c = handle + 0.207 * Z + 0.087 * s * X
    mat = azure if s < 0 else magenta
    arc([handle + 0.13 * Z, c - 0.038 * Z, c + 0.031 * Z], 0.021, w, silver, 16, 8)
    u = group(f"Note.{s}")
    arc([c, c + 0.469 * Z], lambda t: 0.019 - 0.014 * t, u, iron, 21, 8)
    arc(
        [c + 0.017 * F, c + 0.468 * Z + 0.009 * F],
        lambda t: 0.009 - 0.003 * t,
        u,
        mat,
        21,
        6,
    )
    bead(c + 0.469 * Z, 0.014, u, mat)
    for j in range(2):
        tube(
            lambda t: c
            + 0.469 * Z
            - 0.087 * t * s * X
            + 0.039 * sin(t * pi * 0.5) * Z
            + 0.009 * sin(t * 9 + j * 3) * F,
            0.002,
            u,
            mat,
            21,
            5,
        )
    w2 = group(f"Echo.{s}")
    p = V((s * 0.331, -2.282, 0.043))
    for r in [0.311, 0.399, 0.457]:
        ring(p, r * X, r * Y, 0.0067, w2, mat, 41, 5)
    for i in range(14):
        a = i * tau / 14

        def song(t):
            r = 0.419 - 0.231 * t + 0.071 * sin(8 * t)
            b = a + t * 2 * s
            return (
                p + r * (sin(b) * X + cos(b) * Y) + (0.717 + 0.324 * cos(a * 3)) * t * Z
            )

        tube(song, lambda t: 0.009 * (1.011 - t), w2, mat, 27, 5)
        for j in range(4):
            bead(song(rand(0.113, 1)) + 0.047 * Z, rand(0.004, 0.013), w2, mat)

mesh.finish("Caged voices")
counts = dict(Idle=131, Move=56, Attack=101, Hit=35, Victory=124, Yield=95)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 101, b / 101, c / 101, d / 101)

    walk = float(name == "Move")
    trace = beat("Idle", 0.054, 0.219, 0.336, 0.68)
    press = beat("Idle", 0.39, 0.663, 0.74, 0.947)
    listen = cue(1, 13, 17, 27)
    rise = cue(9, 23, 29, 38)
    draw = cue(26, 38, 41, 49)
    close = cue(37, 48, 51, 59)
    sing = cue(49, 58, 61, 74)
    stagger = cue(61, 74, 77, 97)
    knock = beat("Hit", 0.009, 0.151, 0.249, 0.626)
    catch = beat("Hit", 0.216, 0.509, 0.581, 0.931)
    recognise = beat("Victory", 0.028, 0.244, 0.753, 0.957)
    lift = beat("Victory", 0.317, 0.523, 0.627, 0.876)
    grieve = beat("Yield", 0.039, 0.574)
    fall = beat("Yield", 0.239, 0.946)
    shift = V(
        (
            0.026 * sin(p)
            + 0.063 * walk * cos(p)
            - 0.071 * trace
            + 0.067 * press
            + 0.082 * listen
            - 0.051 * rise
            - 0.137 * draw
            + 0.13 * close
            + 0.042 * sing
            - 0.104 * stagger
            + 0.083 * knock
            - 0.066 * fall,
            0.011 * cos(p)
            + 0.041 * listen
            + 0.096 * rise
            - 0.231 * draw
            + 0.031 * close
            - 0.197 * sing
            + 0.047 * stagger
            + 0.141 * knock
            - 0.087 * fall,
            -0.017
            + 0.011 * sin(p)
            - 0.027 * walk
            - 0.019 * walk * cos(2 * p)
            - 0.052 * listen
            - 0.089 * draw
            - 0.048 * close
            - 0.073 * sing
            - 0.093 * knock
            - 0.031 * catch
            - 0.121 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.226 * cos(phase) * Y + 0.171 * max(0, sin(phase)) ** 2 * Z)
        u, v, slide = solve(a, k, h, a + shift, goal, F + 0.244 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.019
                    + 0.016 * sin(p)
                    + 0.107 * walk
                    + 0.111 * listen
                    + 0.097 * close
                    + 0.086 * knock
                    + 0.077 * grieve
                ),
            )
            @ Q(X, -0.027 - 0.149 * walk * cos(phase) - 0.063 * draw + 0.084 * grieve),
        )
    key(
        "Hem",
        Q(
            X,
            -0.039
            - 0.233 * walk
            - 0.061 * listen
            - 0.127 * close
            - 0.114 * knock
            - 0.206 * fall,
        ),
    )
    turn = Q(
        Z,
        0.031 * cos(p)
        + 0.183 * walk * cos(p)
        - 0.26 * trace
        + 0.171 * press
        + 0.197 * listen
        - 0.323 * rise
        + 0.312 * draw
        - 0.143 * close
        - 0.341 * sing
        + 0.209 * stagger
        - 0.263 * knock
        + 0.149 * recognise
        - 0.241 * lift
        - 0.107 * grieve,
    ) @ Q(
        X,
        0.022 * sin(p)
        + 0.084 * walk
        + 0.067 * trace
        + 0.096 * listen
        - 0.119 * rise
        + 0.217 * draw
        - 0.11 * close
        + 0.159 * sing
        - 0.247 * knock
        + 0.141 * catch
        - 0.137 * recognise
        + 0.149 * lift
        + 0.292 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.11
            + 0.114 * sin(p)
            - 0.127 * walk
            - 0.417 * trace
            + 0.526 * press
            + 0.246 * listen
            + 0.182 * rise
            - 0.18 * draw
            + 0.427 * close
            + 0.093 * sing
            - 0.317 * stagger
            + 0.357 * knock
            + 0.413 * recognise
            - 0.633 * lift
            + 0.113 * fall,
        )
        @ Q(
            X,
            -0.099
            + 0.049 * cos(p)
            + 0.146 * trace
            - 0.211 * press
            + 0.167 * listen
            - 0.16 * rise
            + 0.194 * draw
            - 0.113 * close
            + 0.134 * sing
            - 0.109 * stagger
            + 0.226 * catch
            - 0.213 * recognise
            + 0.201 * lift
            + 0.377 * fall,
        )
        @ Q(
            Y,
            0.139
            + 0.044 * sin(p)
            + 0.226 * trace
            - 0.233 * press
            - 0.128 * listen
            + 0.157 * rise
            - 0.187 * draw
            + 0.073 * close
            + 0.157 * sing
            - 0.104 * knock
            - 0.209 * recognise
            + 0.121 * fall,
        ),
    )
    key(
        "Throat",
        Q(
            Z,
            0.131 * sin(4 * p)
            + 0.327 * rise
            - 0.614 * draw
            + 0.373 * close
            - 0.717 * sing
            + 0.412 * recognise
            - 0.67 * lift,
        ),
    )
    voicebone = rig.pose.bones["Throat"]
    pulse = (
        0.997
        + 0.033 * sin(5 * p)
        + 0.097 * rise
        + 0.144 * draw
        + 0.197 * sing
        + 0.114 * lift
        - 0.087 * fall
    )
    voicebone.scale = (pulse, 1, pulse)
    voicebone.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.031 * sin(p)
                    - 0.067 * walk
                    + 0.114 * trace
                    + 0.071 * press
                    + 0.146 * listen
                    - 0.107 * rise
                    + 0.341 * draw
                    - 0.047 * close
                    - 0.131 * sing
                    + 0.139 * stagger
                    - 0.074 * knock
                    + 0.121 * recognise
                    - 0.09 * lift
                    + 0.064 * fall,
                    0.117 * walk * cos(p)
                    - 0.117 * trace
                    - 0.094 * press
                    - 0.126 * listen
                    + 0.134 * rise
                    - 0.399 * draw
                    + 0.136 * close
                    + 0.209 * sing
                    - 0.066 * stagger
                    + 0.134 * knock
                    - 0.099 * recognise
                    - 0.141 * lift
                    + 0.043 * fall,
                    0.033 * cos(p)
                    - 0.141 * walk
                    + 0.095 * trace
                    - 0.086 * press
                    - 0.191 * listen
                    + 0.336 * rise
                    - 0.297 * draw
                    + 0.144 * close
                    - 0.241 * sing
                    - 0.102 * stagger
                    - 0.184 * knock
                    + 0.171 * catch
                    + 0.157 * recognise
                    + 0.135 * lift
                    - 0.213 * grieve
                    - 0.157 * fall,
                )
            )
            rot = Q(
                Y,
                -0.043
                + 0.071 * sin(p)
                + 0.194 * trace
                - 0.131 * press
                + 0.18 * listen
                - 0.371 * rise
                + 0.131 * draw
                - 0.116 * close
                - 0.354 * sing
                + 0.183 * knock
                - 0.113 * recognise
                + 0.204 * lift,
            ) @ Q(
                X,
                0.039 * cos(p)
                + 0.124 * walk
                + 0.163 * trace
                - 0.293 * listen
                - 0.417 * rise
                + 1.091 * draw
                + 0.139 * close
                - 0.18 * sing
                + 0.117 * stagger
                - 0.317 * knock
                + 0.174 * recognise
                + 0.297 * lift
                + 0.083 * fall,
            )
        else:
            goal = h + V(
                (
                    0.043 * cos(p)
                    + 0.06 * walk
                    - 0.213 * trace
                    - 0.187 * press
                    - 0.296 * listen
                    + 0.117 * rise
                    + 0.071 * draw
                    - 0.229 * close
                    - 0.433 * sing
                    - 0.147 * stagger
                    - 0.174 * knock
                    - 0.121 * recognise
                    - 0.11 * lift
                    - 0.13 * fall,
                    -0.16 * walk * cos(p)
                    - 0.141 * trace
                    - 0.127 * press
                    - 0.181 * listen
                    + 0.107 * rise
                    + 0.249 * draw
                    - 0.131 * close
                    - 0.497 * sing
                    - 0.146 * stagger
                    - 0.079 * knock
                    - 0.156 * recognise
                    - 0.179 * lift
                    + 0.103 * fall,
                    0.021 * sin(p)
                    - 0.354 * walk
                    - 0.221 * trace
                    + 0.121 * press
                    - 0.377 * listen
                    + 0.094 * rise
                    - 0.106 * draw
                    + 0.264 * close
                    - 0.427 * sing
                    - 0.194 * stagger
                    - 0.317 * knock
                    + 0.079 * catch
                    + 0.131 * recognise
                    - 0.293 * lift
                    - 0.499 * grieve
                    - 0.191 * fall,
                )
            )
            rot = Q(
                Y,
                0.113 * sin(p)
                + 0.177 * walk
                + 0.22 * trace
                - 0.377 * press
                - 0.116 * listen
                + 0.113 * rise
                - 0.266 * draw
                - 0.131 * close
                + 0.277 * sing
                + 0.196 * knock
                - 0.319 * lift
                - 0.347 * fall,
            ) @ Q(
                X,
                0.071 * cos(p)
                + 0.471 * walk
                + 0.33 * trace
                - 0.151 * listen
                + 0.119 * rise
                + 0.211 * draw
                - 0.134 * close
                + 1.147 * sing
                + 0.181 * knock
                - 0.178 * recognise
                + 0.489 * fall,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.637 * s * X + 0.244 * Y - 0.731 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        key(
            f"Mask.{s}",
            Q(
                Y,
                s
                * (
                    0.183
                    + 0.041 * sin(3 * p)
                    + 0.163 * rise
                    - 0.217 * draw
                    + 0.118 * sing
                    + 0.114 * lift
                ),
            ),
        )
        key(
            f"Note.{s}",
            Q(Y, s * 0.017 * sin(p * 14) * (1 + 1.9 * rise + 2.7 * draw + 2.3 * sing)),
        )
        n = f"Echo.{s}"
        key(n, Q(), -shift)
        b = rig.pose.bones[n]
        f = 39 if s < 0 else 59
        b.scale = (0.0002 + 0.9998 * cue(f - 9, f, f + 4, f + 17),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    key("Fork")


bake(rig, tuple(counts.values()), pose)
