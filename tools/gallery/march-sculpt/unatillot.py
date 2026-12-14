"""Una Tillot • Cold ward sister, Rivet Hospice. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Una Tillot", bpy.data.armatures.new("Cold ward"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(87461)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.928))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.122, 0, 1.05))
    knee = V((s * 0.143, -0.049, 0.578))
    ankle = V((s * 0.176, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.242, 0, 1.662))
    elbow = V((s * 0.39, 0.011, 1.273))
    wrist = V((-0.448, -0.147, 0.902)) if s < 0 else V((0.53, -0.331, 1.597))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.216 * s * X, root + 0.241 * s * X - 0.586 * Z, "Root")
    c = head + 0.067 * s * X + 0.076 * Y
    joint(f"Veil.{s}", c, c - 0.221 * Z, "Head")
for j in range(5):
    p = arms[-1][2] + (
        0.059 * X - 0.057 * Z if j == 4 else 0.026 * (j - 1.5) * X - 0.081 * Z
    )
    joint(f"Tine.{j}", p, p - 0.116 * Z, "Hand.-1")
cup = arms[1][2] + 0.081 * F
joint("Seventh", cup, cup + 0.093 * Z, "Hand.1")
joint("Steam", cup + 0.061 * Z, cup + 0.29 * Z, "Seventh")
joint("Thimble", head + 0.11 * F - 0.202 * Z, head + 0.11 * F - 0.263 * Z, "Chest")
drinks = []
centres = [-0.39, -0.26, -0.13, 0.13, 0.26, 0.39, 0.0]
for j in range(7):
    markpt = V((centres[j], -2.093, 0.049))
    joint(f"Pulse.{j}", markpt, markpt + 0.129 * Z, "Root")
    if j < 6:
        a = 0.387 * (j - 2.5)
        c = 0.324 * sin(a) * X + 0.298 * cos(a) * F + 1.139 * Z
        drinks.append(c)
        joint(f"Cold.{j}", c, c - 0.167 * Z, "Root")

mesh.sculpt()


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


painting = (
    Path(__file__).resolve().parents[3] / "site/factions/brass_ward/una_tillot.png"
)
panel = mesh.front = paint(
    "Surgical wool", painting if painting.is_file() else Path("una_tillot.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
skin = finish("Sallow skin", (0.251, 0.163, 0.127), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Soot hair", (0.014, 0.011, 0.009), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.094, 0.073, 0.061), rough=0.784)
pearl = finish("Opal", (0.803, 0.729, 0.596), 0.121, 0.129)
brass = finish("Cast brass", (0.388, 0.201, 0.071), 0.774, 0.327)
tar = finish("Oiled leather", (0.067, 0.029, 0.013), 0.051, 0.551)
gilt = finish("Filed edges", (0.636, 0.386, 0.164), 0.689, 0.394)
charcoal = finish("Blackened brass", (0.073, 0.046, 0.026), 0.781, 0.359)
glass = finish("Bubbled glass", (0.224, 0.267, 0.213), 0.334, 0.217)
iron = finish("Furnace iron", (0.127, 0.088, 0.069), 0.731, 0.311)
scar = finish("Scar edge", (0.391, 0.074, 0.057), 0.029, 0.602)
dried = finish("Healing band", (0.176, 0.023, 0.014), 0.037, 0.671)
glow = finish("Fever", (0.776, 0.301, 0.053), 0.081, 0.426, 1.403)
glow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.776,
    0.301,
    0.053,
    1,
)
enamel = finish("Crooked ivory", (0.506, 0.381, 0.211), rough=0.631)
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
wool = finish("Old gauze", (0.123, 0.106, 0.091), rough=0.929)
rust = finish("Oxide", (0.241, 0.078, 0.019), 0.53, 0.769)
salt = finish("Rime", (0.591, 0.623, 0.649), rough=0.887)
tin = finish("Ward pewter", (0.306, 0.267, 0.236), 0.738, 0.294)
bright = finish("Thimble silver", (0.644, 0.656, 0.683), 0.757, 0.227)
water = finish("Cold cup", (0.149, 0.493, 0.773), 0.173, 0.261, 0.513)
vapor = finish("Milk steam", (0.659, 0.783, 0.881), 0.031, 0.551, 0.369)
blue = finish("Cobalt enamel", (0.019, 0.076, 0.19), 0.413, 0.271)
ceramic = finish("Bone china", (0.491, 0.479, 0.443), 0.119, 0.364)
lens = finish("Right lens", (0.018, 0.033, 0.081), 0.664, 0.163)
mark = finish("Dried spill", (0.164, 0.014, 0.006), 0.122, 0.474)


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
mm = 0.000531


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -121, 0.1),
    (-266, 43, -136, 74),
    (-241, 89, -89, 121),
    (-202, 132, -51, 161),
    (-157, 149, -31, 177),
    (-112, 156, -19, 184),
    (-74, 172, -5, 214),
    (-37, 171, 3, 213),
    (0, 163, 6, 219),
    (56, 169, 19, 217),
    (113, 163, 24, 206),
    (165, 151, 29, 189),
    (223, 117, 29, 151),
    (262, 69, 37, 91),
    (283, 1, 32, 1),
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
    f = 0.074 * x * g(x, z + 101, 88, 51)
    x = abs(x)
    f -= 32 * g(x - 116, z + 63, 54, 36) + 17 * g(x - 78, z - 59, 54, 25)
    f += 34 * g(x - 119, z + 137, 34, 44) + 16 * g(x - 81, z - 6, 53, 31)
    f -= (
        24 * g(x, z - 17, 26, 61)
        + 49 * g(x, z + 44, 28, 57)
        + 58 * g(x, z + 78, 24, 29)
    )
    f -= 39 * g(x - 33, z + 88, 19, 21) + 28 * g(x, z + 101, 16, 22)
    f += 21 * g(x - 28, z + 96, 12, 9) + 7 * g(x - 55, z + 84, 7, 17)
    f -= 31 * g(x, z + 147, 59, 46) + 6 * g(x - 13, z + 122, 7, 22)
    f += 17 * g(x - 43 + (z + 86) * 0.594, z + 126, 7, 48)
    f -= 11 * g(x - 59 + (z + 81) * 0.569, z + 122, 13, 42)
    f += 18 * g(x, z + 183, 41, 16) - 19 * g(x, z + 231, 54, 32)
    f += 6 * cos(0.24 * x - 0.13 * z) * g(x - 96, z + 147, 59, 58)
    f += 4 * sin(0.288 * z + 0.0027 * x**2) * g(x - 41, z - 97, 107, 41)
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


tone = np.random.default_rng(26715).normal(0.917, 0.091, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.319 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.194 * dapple(58, -93, 22, 21)
    + 0.238 * dapple(0, -102, 41, 12)
    + 0.119 * dapple(119, -144, 25, 47)
    + 0.168 * dapple(20, 81, 14, 24)
)
tone += 0.112 * dapple(0, -49, 16, 44) + 0.134 * dapple(101, -81, 23, 19)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.509, 0.384, 0.321]
pix[:, :, 0] += 0.059 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
pix[:, :, 0] += 0.053 * dapple(0, -69, 51, 35) + 0.037 * dapple(81, -41, 59, 54)
complexion = finish("Cold sister", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Una • Run of soot", width=W, height=D)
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
oval(head - 0.207 * Z, 0.066 * X, 0.073 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Thick clouded lenses sit in the orbital scar, with interrupted sutures.
    ear = pt(s * 184, -17, -68)
    oval(ear, 0.019 * X, 0.018 * Y, 0.035 * Z, skin, H, 15, 10)
    ring(ear + s * 0.014 * X, 0.016 * Y + 0.004 * Z, 0.029 * Z, 0.004, H, skin)
    oval(ear + s * 0.016 * X, 0.007 * X, 0.009 * Y, 0.016 * Z, blush, H)
    # Flared nostrils and compressed skin at the edge of the left lens.
    tube(
        lambda t: facepos(s * (14 + 27 * t), -95 + 9 * t + 6 * sin(pi * t), 4),
        lambda t: 0.0033 * sin(pi * t) ** 0.57,
        H,
        fold,
        19,
        7,
    )
    tube(
        lambda t: facepos(s * (12 + 33 * t), -99 + 9 * t + 5 * sin(pi * t), 3),
        lambda t: 0.00194 * sin(pi * t) ** 0.67,
        H,
        blush,
        19,
        7,
    )
    tube(
        lambda t: facepos(s * (41 + 13 * sin(t * pi)), -69 - 32 * t, 1.6),
        lambda t: 0.00141 * sin(pi * t) ** 0.59,
        H,
        blush,
        15,
        5,
    )
    for k in range(2):
        tube(
            lambda t: facepos(s * (47 + 49 * t + k * 7), -89 - 74 * t, 1.7),
            lambda t: 0.00121 * sin(pi * t) ** 0.53,
            H,
            blush,
            27,
            5,
        )
    for k in range(3):
        tube(
            lambda t: facepos(s * (11 + 23 * t + 8 * k), 57 + 51 * t - 5 * k, 1.4),
            lambda t: 0.0011 * sin(pi * t) ** 0.53,
            H,
            blush,
            18,
            5,
        )
    for k in range(2):
        tube(
            lambda t: facepos(
                s * (1 + 87 * t), 104 + k * 18 + 15 * t**2 + 5 * sin(6 * t), 1
            ),
            lambda t: 0.00092 * sin(pi * t),
            H,
            blush,
            17,
            5,
        )
    # The clouded lens rides low and the telescoping lens pulls high on
    # shortened sutures. Blood has dried on the knotted ends of the wire.
    o = facepos(91 * s, 4 + 12 * s, 18)
    d = (F + 0.366 * s * X).normalized()
    v = Z.cross(d)
    r = 0.054 if s < 0 else 0.038
    oval(o, (r + 0.006) * v, 0.014 * d, (r + 0.008) * Z, dried, H, 26, 13)
    for j in range(18):
        a = tau * j / 18
        e = cos(a) * v + sin(a) * Z
        p = o + 0.011 * d + r * e
        q = p + rand(0.011, 0.021) * e - 0.016 * d
        arc([p - 0.005 * e, p + 0.009 * e + 0.003 * d, q], 0.00167, H, fold, 8, 5)
        bead(q, 0.00289, H, mark)
        if j in [9, 11, 13, 14, 15]:
            x, y, z = (q - head) / mm
            tube(
                lambda t: facepos(x + s * t * 11, z - t * (47 + 11 * (j % 3)), 2.1),
                lambda t: 0.0021 * (1.021 - t),
                H,
                mark,
                13,
                4,
            )
    oval(o + 0.015 * d, r * v, 0.019 * d, r * Z, brass, H, 29, 14)
    ring(o + 0.013 * d, r * v, r * Z, 0.004, H, charcoal, 31, 6)
    if s < 0:
        oval(o + 0.023 * d, 0.044 * v, 0.015 * d, 0.044 * Z, glass, H, 31, 15)
        ring(o + 0.024 * d, 0.045 * v, 0.045 * Z, 0.0036, H, gilt, 32, 6)
        arc(
            [
                o + 0.037 * d - 0.019 * v + 0.017 * Z,
                o + 0.039 * d - 0.009 * v + 0.023 * Z,
                o + 0.036 * d + 0.003 * v + 0.021 * Z,
            ],
            0.00166,
            H,
            pearl,
            9,
            4,
        )
        for j in range(39):
            a = rand(0, tau)
            q = rand(0.003, 0.039)
            bead(
                o
                + (0.022 + 0.016 * sqrt(1 - (q / 0.044) ** 2)) * d
                + q * (cos(a) * v + sin(a) * Z),
                rand(0.0006, 0.0019),
                H,
                silver,
            )
    else:
        for j in range(4):
            c = o + (0.023 + 0.009 * j) * d
            radius = 0.035 - 0.0039 * j
            oval(c, v * radius, d * 0.011, Z * radius, charcoal, H, 17, 8)
            ring(c, v * radius, Z * radius, 0.003, H, brass, 21, 5)
        oval(c + 0.009 * d, 0.019 * v, 0.011 * d, 0.019 * Z, lens, H, 19, 11)
        ring(c + 0.013 * d, 0.019 * v, 0.019 * Z, 0.002, H, gilt, 21, 5)
        bead(c + 0.019 * d - 0.006 * v + 0.009 * Z, 0.0027, H, water)
arc(
    [facepos(-36, -3, 33), facepos(0, 23, 34), facepos(51, 17, 39)],
    0.0046,
    H,
    brass,
    16,
    7,
)


def mouth(u, v, k):
    x = 144 * (u - 0.5)
    h = sin(pi * u) ** 0.617
    z = -149 - 21 * (2 * u - 1) ** 2 + 7 * (u - 0.5)
    z += h * ((1.5 if k else -3) + v * (13 + 4 * cos(6 * pi * u) if k else -19))
    return facepos(x, z, h * (13 + 7.1 * sin(pi * v) - 16 * v**2))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.105, 0.042, 0.032), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**3.21))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.489, 0.361, 0.296]) + grad * np.array(
    [-0.208, -0.234, -0.172]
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
    lambda u, v: (mouth(u, 0, 0).lerp(mouth(u, 0, 1), v) - 0.0036 * F, H, (u, v)),
    fold,
)


# Frost collects in the raised seam of the linen coif.
def veil(t, v):
    a = tau * v
    r = 0.132 + 0.009 * sin(a * 17 + t * 3)
    h = -0.028 + 0.116 * max(0, cos(a)) ** 1.13
    return (
        head
        + cos(t * pi / 2) ** 0.537 * (X * r * sin(a) + F * (r + 0.031) * cos(a))
        + (h + (0.177 - h) * t) * Z
        + Y * (0.013 + 0.017 * t)
    )


grid(
    24,
    56,
    lambda t, v: (veil(t, v), H, uv(336 + 32 * cos(tau * v), 194 - 82 * t)),
    panel,
)
for i in [0, 0.067, 0.163]:
    tube(lambda t: veil(i, t), 0.008, H, ash if i == 0 else wool, 47, 6)
for j in range(71):
    bead(veil(0.161, j / 71) + 0.006 * Z, rand(0.001, 0.005), H, salt)
for s in sides:
    w = group(f"Veil.{s}")

    def tail(t, v):
        x = 0.007 + (0.102 + 0.055 * t) * v + 0.019 * sin(v * 21 + t)
        z = (
            0.119
            - 0.097 * v**2
            - t * (0.513 + 0.036 * cos(16 * v) + 0.041 * sin(29 * v))
        )
        return head + V(
            (
                s * (x + 0.011 * sin(t * 9)),
                0.086 + 0.113 * t + 0.053 * cos(9 * v + 3 * t),
                z,
            )
        )

    grid(
        17,
        21,
        lambda t, v: (tail(t, v), w, uv(326 + 39 * v, 159 + 129 * t)),
        panel,
        s > 0,
    )
    tube(lambda t: tail(t, 1), 0.006, w, wool, 19)
    for j in range(36):
        a = rand(1.046, 2.773)
        p = head + 0.105 * s * sin(a) * X + 0.137 * cos(a) * F + 0.082 * Z
        e = p + V((rand(0.021, 0.071) * s, rand(-0.113, 0.111), rand(-0.271, -0.497)))

        def lock(t):
            return (
                p.lerp(e, t)
                + 0.014 * X * cos(13 * t + j)
                + 0.016 * Y * sin(18 * t + j)
                + 0.041 * t * t * F
            )

        tube(lock, lambda t: 0.0063 * (1.041 - t), w, hair if j % 9 else ash, 18, 5)
    for j in range(4):
        arc(
            [
                head + 0.059 * s * X - 0.083 * Z,
                head + (0.043 + 0.006 * j) * s * X + 0.059 * F - 0.163 * Z,
                head + 0.017 * s * X + 0.083 * F - 0.246 * Z,
            ],
            lambda t: 0.004 * sin(pi * t),
            torso,
            skin if j else blush,
        )
# The dimpled thimble hangs inverted below her throat.
for s in sides:
    arc(
        [
            head + 0.074 * s * X - 0.144 * Z,
            head + 0.047 * s * X + 0.079 * F - 0.176 * Z,
            head + 0.106 * F - 0.202 * Z,
        ],
        0.0017,
        torso,
        silver,
        19,
        5,
    )
W = group("Thimble")
centre = head + 0.11 * F - 0.202 * Z
ring(centre, 0.009 * X, 0.012 * Z, 0.0021, W, bright, 13, 5)


def thimble(t, a):
    return (
        centre
        + (0.014 + t * 0.007) * (sin(a) * X + cos(a) * F)
        - (0.011 + 0.041 * t) * Z
    )


grid(8, 23, lambda t, v: (thimble(t, tau * v), W, (t, v)), bright, True)
oval(centre - 0.014 * Z, 0.014 * X, 0.014 * Y, 0.009 * Z, bright, W, 13, 7)
for j in range(5):
    for i in range(13):
        bead(
            thimble(0.174 + 0.131 * j, (i + 0.5 * (j % 2)) * tau / 13), 0.00144, W, tin
        )
tube(lambda v: thimble(0.951, tau * v), 0.003, W, bright, 17)


# Four hems with a deliberate high break above the iron shin.
def drape(t, a, k):
    r = (
        0.377
        + 0.019 * k
        - 0.139 * t
        + 0.018 * cos(21 * a + t * 4)
        + 0.009 * sin(33 * a)
    )
    h = (
        0.311
        + 0.057 * sin(4 * a + k)
        + 0.029 * sin(19 * a + k)
        + 0.216 * max(0, sin(a + 0.219 * k)) ** 3
        + 0.103 * k
    )
    return r * (sin(a) * X + cos(a) * F) + (h + (1.177 - h) * t) * Z


def cw(t, a):
    return mix(
        "Hem" if cos(a) > 0.634 else "Skirt." + str(1 if sin(a) > 0 else -1),
        "Root",
        ease((t - 0.459) / 0.451),
    )


for j in range(3):
    grid(
        17,
        83,
        lambda t, v: (
            drape(t, tau * v, j),
            cw(t, tau * v),
            uv(498 + 39 * sin(tau * v), 1204 - 117 * j - 311 * t),
        ),
        panel,
    )
    for i in range(58):
        a = tau * i / 58
        p = drape(0, a, j)
        arc(
            [p, p - 0.021 * Z + 0.009 * F, p - rand(0.029, 0.061) * Z],
            lambda t: 0.007 * (1.011 - t),
            cw(0, a),
            ash if i % 5 else wool,
            6,
            4,
        )


def coat(t, a):
    x, y, z = profile(
        [
            (0.241, 0.189, 1.048),
            (0.204, 0.141, 1.243),
            (0.226, 0.174, 1.417),
            (0.251, 0.189, 1.517),
            (0.217, 0.121, 1.667),
            (0.078, 0.087, 1.711),
        ],
        t,
    )
    r = 0.009 * sin(19 * a + t * 6) + 0.006 * cos(27 * a - t * 8)
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + z * Z


def bw(t):
    return mix("Root", "Chest", ease((t - 0.114) / 0.429))


grid(
    24,
    52,
    lambda t, v: (coat(t, tau * v), bw(t), uv(446 + 16 * cos(tau * v), 444 - 81 * t)),
    panel,
)
grid(
    7,
    36,
    lambda t, v: (coat(1, tau * v).lerp(head - 0.181 * Z, t), torso, (t, v)),
    wool,
)
for s in sides:
    arc(
        [
            V((0.194 * s, 0.066, 1.719)),
            V((0.147 * s, -0.117, 1.643)),
            V((0.036 * s, -0.182, 1.568)),
            V((-0.147 * s, -0.176, 1.429)),
        ],
        0.024,
        torso,
        panel,
        18,
        7,
        sampled(482, 336, 41, 24),
    )
for i in range(3):
    t = 0.059 + 0.099 * i

    def belt(v):
        a = tau * v
        return coat(t, a) + (0.056 - i * 0.009) * (sin(a) * X + cos(a) * F)

    tube(belt, 0.044, bw(t), tar, 37, 7)
    for j in range(17):
        a = tau * j / 17
        bead(belt(j / 17) + 0.042 * (sin(a) * X + cos(a) * F), 0.008, bw(t), silver)
    p = belt(0.051) + 0.039 * F
    for s in sides:
        arc(
            [p + 0.041 * s * X - 0.027 * Z, p + 0.041 * s * X + 0.027 * Z],
            0.006,
            bw(t),
            brass,
        )
        arc(
            [p + 0.027 * s * Z - 0.041 * X, p + 0.027 * s * Z + 0.041 * X],
            0.006,
            bw(t),
            brass,
        )


# Narrow raw edges keep the join between metal and flesh visible.
def shell(a, k, h, r, seg):
    n = (h - a).normalized()
    d = n.cross(X).normalized()
    tangent = n.cross(d)

    def pipe(t, v):
        return a + (h - a) * t + r * (d * cos(tau * v) + tangent * sin(tau * v))

    for j in range(4):
        arc(
            [pipe(0.096, 0.25 * j), pipe(0.926, 0.25 * j)],
            0.011,
            seg,
            silver if j % 2 else brass,
            6,
            7,
        )
    for t in [0.041, 0.176, 0.793, 0.958]:
        tube(lambda v: pipe(t, v), 0.012, seg, rust if t == 0.793 else brass, 22, 5)
    arc([a, h], 0.017, seg, charcoal, 14, 6)
    oval(h, (r + 0.009) * X, (r + 0.009) * Y, (r + 0.009) * Z, iron, seg, 14, 9)
    for i in range(2):
        u = 0.134 + 0.493 * i

        def plate(t, v):
            return pipe(u + 0.227 * t, (v - 0.5) * 0.862 - 0.127 * i) + 0.013 * (
                d * cos(tau * ((v - 0.5) * 0.862 - 0.127 * i))
                + tangent * sin(tau * ((v - 0.5) * 0.862 - 0.127 * i))
            )

        grid(8, 13, lambda t, v: (plate(t, v), seg, (t, v)), brass if i else iron)
        for x in [0.079, 0.921]:
            tube(lambda v: plate(x, v), 0.004, seg, gilt, 17, 4)
        tube(
            lambda t: plate(t, 0.763 - 0.041 * sin(11 * t)),
            lambda t: 0.005 * (1.017 - t),
            seg,
            mark,
            9,
            4,
        )


# Porcelain hospital badge. The cracked blue snowflake was the last
# intact piece of a cold-ward service.
p = V((-0.167, -0.169, 1.574))
d = V((-0.61, -0.86, 0)).normalized()
u = Z.cross(d)
oval(p, 0.061 * u, 0.021 * d, 0.079 * Z, ceramic, torso, 11, 7)
ring(p, 0.061 * u, 0.079 * Z, 0.004, torso, brass, 14, 5)
for j in range(6):
    a = tau * j / 6
    q = cos(a) * u + sin(a) * Z
    v = -sin(a) * u + cos(a) * Z
    arc(
        [p + 0.024 * d, p + 0.031 * q + 0.021 * d, p + 0.046 * q + 0.016 * d],
        0.0028,
        torso,
        blue,
    )
    for s in sides:
        arc(
            [p + 0.019 * d + 0.022 * q, p + 0.019 * d + 0.036 * q + 0.011 * s * v],
            0.0018,
            torso,
            blue,
        )
for j in range(8):
    a = 0.211 + 0.076 * j
    c = coat(a, 0.823 - 0.317 * a) + 0.011 * X + 0.017 * F
    arc([c, c + 0.013 * X - 0.013 * Z], 0.002, bw(a), silver, 4, 4)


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
        33,
        24,
        lambda u, v: (point(u, v), weights(u), patch(u, v)),
        skin if upper.startswith("Arm.") else panel,
    )
    return point, weights


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    if s > 0:
        arc([a, k], 0.089, group(f"Thigh.{s}"), ash, 8, 8)
        shell(k, None, h, 0.038, group(f"Shin.{s}"))
        ring(k, 0.069 * X, 0.062 * Z, 0.013, group(f"Shin.{s}"), rust, 17, 6)
    else:
        leg, lw = limb(
            a,
            k,
            h,
            f"Thigh.{s}",
            f"Shin.{s}",
            [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
            lambda u, v: uv(361 + 19 * sin(tau * v), 967 + 287 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(339 + 29 * sin(tau * v), 1457 - u * 96)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (355, 1387))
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
    u = group(f"Arm.{s}")
    f = group(f"Forearm.{s}")
    w = group(f"Hand.{s}")
    textile(a, 0.104 * X, 0.111 * Y, 0.101 * Z, u, (336, 326))
    if s < 0:
        shell(a, None, k, 0.068, u)
        shell(k, None, h, 0.043, f)
        ring(k, 0.066 * X, 0.067 * Z, 0.018, f, charcoal, 21, 7)
        ring(k + 0.063 * F, 0.034 * X, 0.041 * Z, 0.008, f, brass, 17, 6)
        oval(h - 0.046 * Z, 0.063 * X, 0.039 * Y, 0.066 * Z, brass, w, 17, 11)
        for i in range(5):
            b = group(f"Tine.{i}")
            p = h + (
                0.059 * X - 0.057 * Z if i == 4 else 0.026 * (i - 1.5) * X - 0.081 * Z
            )
            q = p + (
                0.051 * X - 0.091 * Z if i == 4 else -0.135 * Z + (i - 1.51) * 0.011 * X
            )
            pts = [
                p,
                p.lerp(q, 0.46) + 0.007 * F,
                q - 0.021 * F,
                q - 0.039 * F + 0.031 * Z,
            ]
            for j in range(3):
                arc(
                    pts[j : j + 2],
                    0.011 - 0.001 * j,
                    b,
                    charcoal if j == 1 else brass,
                    6,
                    6,
                )
                bead(pts[j] + 0.011 * F, 0.008, b, gilt)
            arc([pts[2], pts[3]], lambda t: 0.009 * (1.022 - t), b, rust)
    else:
        sleeve, sw = limb(
            a,
            k,
            h,
            "Arm.1",
            "Forearm.1",
            [0.084, 0.087, 0.091, 0.083, 0.071, 0.059, 0.069, 0.051, 0.041],
            lambda t, v: uv(616 + 14 * v, 377 + 51 * t),
        )

        def cloth(t, v):
            c = path([a, k, h], 0.626 * t)
            p = sleeve(0.626 * t, v)
            return (
                p
                + (0.047 + 0.061 * t * t + 0.017 * sin(32 * v + 7 * t))
                * (p - c).normalized()
                - 0.231 * t**4 * Z
            )

        grid(
            19,
            33,
            lambda t, v: (
                cloth(t, v),
                sw(t * 0.626),
                uv(636 + 29 * sin(v * tau), 387 + 127 * t),
            ),
            panel,
        )
        for i in range(21):
            p = cloth(1, i / 21)
            arc(
                [p, p + 0.01 * X - 0.063 * Z, p - 0.021 * X - rand(0.13, 0.243) * Z],
                lambda t: 0.016 * (1.011 - t),
                sw(0.626),
                ash if i % 3 else wool,
                8,
                5,
            )
        oval(h + 0.039 * F, 0.057 * X, 0.062 * Y, 0.071 * Z, skin, w, 19, 12)
        for i in range(4):
            p = cup + (0.047 - 0.029 * i) * Z
            pts = [
                p + 0.039 * X + 0.057 * Y,
                p + 0.067 * X,
                p + 0.041 * X + 0.052 * F,
                p - 0.013 * X + 0.067 * F,
                p - 0.039 * X + 0.051 * F,
            ]
            arc(pts, lambda t: 0.015 - 0.004 * t, w, skin, 16, 8)
            oval(pts[-1] + 0.011 * F, 0.009 * X, 0.002 * Y, 0.009 * Z, ash, w)
        arc(
            [
                h - 0.039 * X + 0.013 * Z,
                cup - 0.047 * X - 0.017 * F + 0.059 * Z,
                cup - 0.059 * X + 0.031 * F + 0.047 * Z,
            ],
            0.016,
            w,
            skin,
        )
    # Cracked porcelain plates from the first set of drinking cups.
    for i in range(2):

        def shellplate(t, v):
            z = (
                0.093
                - 0.129 * t
                - 0.059 * i
                - 0.027 * abs(2 * v - 1) ** 2
                + 0.009 * sin(29 * v) * t
            )
            return (
                a
                + s * (0.018 + 0.124 * t + 0.026 * i) * X
                + (0.195 * (v - 0.5) - 0.034) * Y
                + (z + 0.037 * cos(3 * v - 1.5)) * Z
            )

        grid(7, 13, lambda t, v: (shellplate(t, v), u, (t, v)), ceramic, s < 0)
        tube(lambda v: shellplate(1, v), 0.006, u, rust, 13, 5)
        tube(lambda t: shellplate(t, 0.211 + 0.078 * cos(9 * t)), 0.002, u, fold, 13, 4)
        arc([shellplate(0.137, 0.573), shellplate(0.899, 0.677)], 0.004, u, blue)
        arc([shellplate(0.468, 0.41), shellplate(0.484, 0.87)], 0.004, u, blue)
        bead(shellplate(0.137, 0.574), 0.011, u, brass)
    if s < 0:
        for j in range(5):
            p = a + V((0.037 * (j - 2), -0.101, -0.037 - 0.015 * abs(j - 2)))
            arc(
                [p, p + 0.027 * F - 0.017 * Z, p + 0.007 * F - 0.047 * Z],
                0.0034,
                u,
                mark,
                8,
                4,
            )
            bead(p, 0.0043, u, rust)
        ring(k + 0.067 * s * X, 0.046 * Y, 0.053 * Z, 0.009, f, rust, 21)
        for i in range(6):
            p = h + 0.047 * F + 0.016 * (i - 2.5) * X
            tube(
                lambda t: p - 0.067 * t * Z + 0.004 * sin(6 * t) * F,
                0.0024,
                w,
                gilt,
                11,
                4,
            )


def beaker(c, w, k, hot=False):
    def side(t, a):
        r = 0.041 + 0.012 * t
        return c + k * (r * (sin(a) * X + cos(a) * F) + (0.137 * t - 0.063) * Z)

    grid(7, 21, lambda t, v: (side(t, tau * v), w, (t, v)), tin)
    for j in [0.041, 0.12, 0.931, 1]:
        tube(lambda v: side(j, tau * v), 0.0047 * k, w, bright, 19, 5)
    oval(c - 0.061 * k * Z, 0.043 * k * X, 0.043 * k * Y, 0.006 * Z, tin, w, 16, 7)
    oval(
        c + 0.071 * k * Z,
        0.052 * k * X,
        0.052 * k * Y,
        0.007 * Z,
        water if hot else salt,
        w,
        17,
        7,
    )
    for j in range(17):
        a = j * tau / 17
        p = side(1, a)
        bead(p + 0.004 * Z, rand(0.002, 0.007), w, bright if hot else salt)


w = group("Seventh")
beaker(cup, w, 1.193, True)
for i, c in enumerate(drinks):
    w = group(f"Cold.{i}")
    arc([c + 0.017 * Z, c + 0.049 * Y + 0.043 * Z], 0.012, waist, tar)
    ring(c, 0.029 * X, 0.033 * Z, 0.006, w, brass, 17, 5)
    beaker(c - 0.096 * Z, w, 0.937)
W = group("Steam")
for j in range(4):

    def mist(t):
        a = t * 11 + 1.57 * j
        return (
            cup
            + 0.093 * Z
            + (0.311 - 0.041 * j) * t * Z
            + 0.019 * sin(a) * X
            + 0.02 * cos(a) * Y
            + 0.061 * t * t * X
        )

    tube(
        mist,
        lambda t: (0.007 - 0.001 * j) * (1.032 - t),
        W,
        vapor if j != 3 else water,
        19,
        5,
    )
for i in range(7):
    # The six cold rings have the same rhythm as the belt cups.
    w = group(f"Pulse.{i}")
    c = V((centres[i], -2.093, 0.049))
    r = 0.214 if i < 6 else 0.427
    mat = water if i < 6 else glow
    for v in [0.311, 0.759, 1]:
        ring(c - 0.021 * Z, r * v * X, r * v * Y, 0.008, w, mat, 28, 5)
    for j in range(14 if i < 6 else 33):
        a = j * 2.397
        d = X * sin(a) + Y * cos(a)
        p = c + r * rand(0.147, 0.649) * d - 0.029 * Z
        h = rand(0.141, 0.329) if i < 6 else rand(0.367, 0.844)
        q = p + h * Z + 0.117 * d
        arc(
            [p, p + 0.041 * d + 0.601 * h * Z, q],
            lambda t: 0.019 * (1.014 - t),
            w,
            mat,
            7,
            4,
        )
        bead(q + 0.063 * Z, 0.016, w, salt if i < 6 else vapor)

mesh.finish("Cold ward")
counts = dict(Idle=141, Move=54, Attack=107, Hit=31, Victory=117, Yield=93)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 107, b / 107, c / 107, d / 107)

    walk = float(name == "Move")
    inspect = beat("Idle", 0.067, 0.229, 0.417, 0.731)
    taste = beat("Idle", 0.227, 0.38, 0.496, 0.659)
    count = cue(2, 15, 21, 31)
    raise_arm = cue(11, 28, 59, 76)
    chime = sum(cue(21 + 7 * j, 28 + 7 * j, 29 + 7 * j, 32 + 7 * j) for j in range(6))
    arc = cue(26, 57, 62, 79)
    pour = cue(56, 71, 74, 87)
    cool = cue(69, 84, 88, 105)
    hit = beat("Hit", 0.031, 0.169, 0.246, 0.571)
    reel = beat("Hit", 0.216, 0.471, 0.629, 0.957)
    pride = beat("Victory", 0.061, 0.291, 0.811, 0.957)
    toast = beat("Victory", 0.193, 0.407, 0.594, 0.841)
    bend = beat("Yield", 0.071, 0.626)
    kneel = beat("Yield", 0.347, 0.966)
    shift = V(
        (
            0.011 * sin(p)
            + walk * (0.068 * cos(p) - 0.027)
            - 0.089 * count
            + 0.081 * arc
            - 0.136 * pour
            + 0.092 * hit
            - 0.087 * bend,
            0.013 * cos(p)
            + 0.069 * count
            + 0.043 * raise_arm
            - 0.091 * arc
            - 0.183 * pour
            + 0.136 * cool
            + 0.086 * hit
            - 0.084 * kneel,
            -0.019
            + 0.013 * sin(p)
            - 0.039 * walk
            - 0.022 * walk * cos(2 * p)
            - 0.036 * count
            - 0.026 * chime
            - 0.083 * pour
            - 0.064 * hit
            - 0.077 * reel
            - 0.09 * bend,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.194 * cos(phase) * Y + (0.163 - 0.011 * s) * max(0, sin(phase)) ** 2 * Z
        )
        u, v, slide = solve(a, k, h, a + shift, target, F + 0.241 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.05
                    + 0.029 * cos(p)
                    + 0.121 * walk
                    + 0.079 * raise_arm
                    + 0.081 * arc
                    + 0.137 * pour
                    + 0.123 * hit
                    + 0.136 * bend
                ),
            )
            @ Q(X, -0.029 - 0.191 * walk * cos(phase) - 0.081 * pour - 0.131 * bend),
        )
        key(
            f"Veil.{s}",
            Q(
                Y,
                -s
                * (
                    0.049
                    + 0.023 * sin(p)
                    + 0.091 * walk
                    + 0.107 * count
                    + 0.161 * pour
                    + 0.137 * hit
                ),
            )
            @ Q(
                X,
                0.039 * sin(p + s)
                + 0.114 * walk
                + 0.073 * chime
                + 0.227 * pour
                + 0.13 * pride,
            ),
        )
    key(
        "Hem",
        Q(
            X,
            -0.017
            - 0.241 * walk
            - 0.081 * count
            - 0.053 * chime
            - 0.161 * pour
            - 0.147 * hit
            - 0.29 * bend,
        ),
    )
    turn = Q(
        Z,
        0.049 * sin(p)
        + 0.117 * walk * cos(p)
        + 0.216 * inspect
        - 0.279 * count
        + 0.213 * raise_arm
        - 0.327 * arc
        - 0.26 * pour
        + 0.217 * hit
        - 0.141 * pride,
    ) @ Q(
        X,
        0.019 * cos(p)
        + 0.029 * walk
        - 0.091 * inspect
        + 0.183 * count
        - 0.139 * raise_arm
        + 0.097 * chime
        + 0.159 * arc
        + 0.194 * pour
        - 0.236 * hit
        + 0.127 * reel
        - 0.12 * toast
        + 0.341 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.084 * sin(p)
            - 0.217 * walk * cos(p)
            + 0.271 * inspect
            - 0.219 * count
            - 0.243 * raise_arm
            + 0.271 * arc
            + 0.217 * pour
            + 0.171 * cool
            - 0.311 * hit
            + 0.174 * pride,
        )
        @ Q(
            X,
            -0.151
            + 0.041 * cos(p)
            + 0.193 * inspect
            - 0.156 * taste
            + 0.391 * count
            + 0.171 * raise_arm
            + 0.087 * chime
            + 0.117 * arc
            - 0.069 * pour
            + 0.194 * cool
            - 0.103 * hit
            + 0.317 * reel
            - 0.211 * toast
            + 0.317 * bend,
        )
        @ Q(
            Y,
            -0.131
            + 0.081 * cos(p)
            + 0.163 * inspect
            + 0.213 * count
            - 0.163 * arc
            + 0.206 * pour
            + 0.341 * hit
            + 0.253 * kneel,
        ),
    )
    key(
        "Thimble",
        Q(
            X,
            -0.127
            + 0.091 * sin(2 * p)
            + 0.103 * walk
            - 0.161 * chime
            - 0.199 * pour
            - 0.116 * hit
            - 0.231 * bend,
        )
        @ Q(Y, 0.063 * cos(p) - 0.177 * inspect + 0.197 * pour),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.019 * sin(p)
                    - 0.087 * walk
                    + 0.094 * inspect
                    + 0.172 * count
                    - 0.086 * raise_arm
                    + 0.549 * arc
                    - 0.227 * pour
                    - 0.131 * hit
                    + 0.153 * pride,
                    0.184 * walk * cos(p)
                    - 0.169 * inspect
                    - 0.249 * count
                    - 0.161 * raise_arm
                    - 0.343 * arc
                    - 0.071 * chime
                    + 0.317 * pour
                    + 0.169 * hit
                    - 0.086 * reel
                    - 0.237 * pride
                    - 0.084 * kneel,
                    0.021 * cos(p)
                    + 0.119 * inspect
                    + 0.349 * count
                    + 0.263 * raise_arm
                    + 0.164 * arc
                    - 0.113 * chime
                    + 0.143 * pour
                    + 0.071 * cool
                    + 0.241 * hit
                    + 0.081 * reel
                    + 0.409 * pride
                    + 0.067 * kneel,
                )
            )
            rot = Q(
                Y,
                0.073 * cos(p)
                - 0.147 * inspect
                - 0.481 * count
                - 0.181 * raise_arm
                - 0.237 * arc
                + 0.317 * pour
                + 0.341 * hit
                + 0.136 * kneel,
            ) @ Q(
                X,
                -0.207
                + 0.096 * sin(p)
                - 0.371 * count
                - 0.521 * raise_arm
                - 0.391 * arc
                - 0.259 * chime
                + 0.511 * pour
                - 0.231 * hit
                - 0.611 * pride,
            )
        else:
            goal = h + V(
                (
                    0.023 * cos(p)
                    - 0.247 * inspect
                    - 0.173 * taste
                    + 0.131 * count
                    - 0.093 * raise_arm
                    + 0.163 * arc
                    - 0.579 * pour
                    + 0.117 * cool
                    - 0.119 * hit
                    + 0.137 * pride
                    - 0.241 * kneel,
                    -0.113 * walk * cos(p)
                    + 0.092 * inspect
                    + 0.064 * taste
                    + 0.173 * count
                    - 0.119 * raise_arm
                    - 0.101 * arc
                    - 0.407 * pour
                    + 0.079 * cool
                    + 0.183 * hit
                    - 0.163 * reel
                    - 0.217 * toast
                    - 0.171 * bend,
                    0.014 * sin(p)
                    - 0.093 * walk
                    + 0.081 * inspect
                    + 0.023 * taste
                    - 0.209 * count
                    + 0.329 * raise_arm
                    + 0.041 * chime
                    - 0.137 * arc
                    - 0.291 * pour
                    + 0.119 * cool
                    - 0.144 * hit
                    + 0.186 * reel
                    + 0.347 * pride
                    + 0.129 * toast
                    - 0.251 * bend
                    - 0.193 * kneel,
                )
            )
            rot = Q(
                Y,
                0.039 * cos(p)
                - 0.093 * inspect
                - 0.347 * taste
                + 0.127 * count
                + 0.067 * raise_arm
                - 0.17 * pour
                + 0.241 * hit
                + 0.027 * pride,
            ) @ Q(
                X,
                0.037 * sin(p)
                + 0.079 * walk
                - 0.191 * inspect
                - 0.443 * taste
                - 0.073 * count
                + 0.084 * raise_arm
                + 0.037 * chime
                + 1.617 * pour
                - 0.317 * cool
                + 0.371 * hit
                - 0.211 * toast
                + 0.561 * kneel,
            )
        delta = goal - shoulder
        goal = shoulder + delta.normalized() * min(
            delta.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.637 * s * X + 0.219 * Y - 0.747 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
    key("Seventh")
    key("Steam", rot.inverted() @ Q(Z, 2 * p) @ Q(X, 0.127 * sin(4 * p)))
    for j in range(5):
        key(
            f"Tine.{j}",
            Q(
                X,
                0.193
                + 0.116 * sin(2 * p + j)
                + 0.397 * count
                + 0.841 * chime
                + 0.341 * pour
                + 0.671 * hit
                + 0.293 * toast
                + 0.371 * bend,
            )
            @ Q(Y, (j - 2) * (0.041 + 0.116 * raise_arm - 0.083 * arc)),
        )
    for i in range(7):
        f = 31 + i * 7
        flash = cue(f - 5, f, f + 2, f + 13)
        if i < 6:
            key(
                f"Cold.{i}",
                Q(
                    X,
                    -0.311
                    + 0.089 * cos(2 * p + i)
                    + 0.134 * walk * sin(p)
                    - 0.797 * cue(f - 9, f - 2, f, f + 6)
                    - 0.164 * pour
                    - 0.234 * hit
                    - 0.321 * bend,
                )
                @ Q(Y, 0.091 * sin(2 * p + i) + 0.174 * arc - 0.267 * cool),
            )
        n = f"Pulse.{i}"
        key(n, Q(Z, 0.447 * sin(2 * p + i)), -shift)
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * flash,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
