"""Marrit Anvil • Socket maker, Brass Ward. Blender 4.3 -- model.glb."""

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
    "Marrit Anvil", bpy.data.armatures.new("The fiftieth hand")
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
rng = random.Random(61047)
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
    hip = V((s * 0.151, 0, 1.05))
    knee = V((s * 0.19, -0.059, 0.578))
    ankle = V((s * 0.226, 0.012 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.267, 0, 1.638))
    elbow = V((s * 0.439, 0.012, 1.313))
    wrist = V((s * 0.547, -0.303, 1.051))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", root + 0.184 * s * X, root + 0.286 * s * X - 0.474 * Z, "Root")
impact = V((0, -2.068, 0.054))
joint("Cast", impact, impact + 0.314 * Z, "Root")
for j in range(5):
    c = impact + (j - 2) * 0.073 * X + (0.341 if j else 0.216) * Z
    joint(f"CastFinger.{j}", c, c + 0.133 * Z, "Cast")
for s in sides:
    for j in range(2):
        c = V((s * (0.213 + 0.084 * j), 0.239, 1.294))
        joint(f"Stack.{s}.{j}", c, c + 0.398 * Z, "Chest")
    palm = arms[s][2] - 0.032 * Z + 0.026 * F
    boss = "Mould" if s < 0 else "Plug"
    joint(boss, palm, palm - 0.122 * Z, f"Hand.{s}")
    for i in sides:
        q = palm - 0.111 * Z + 0.023 * i * X
        joint("Lid" if s < 0 and i == 1 else f"Jaw.{s}.{i}", q, q - 0.169 * Z, boss)
for j in range(3):
    c = V((-0.217 + 0.073 * j, -0.198 - 0.034 * j, 1.089))
    joint(f"Sample.{j}", c, c - 0.187 * Z, "Hem")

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
    Path(__file__).resolve().parents[3] / "site/factions/brass_ward/marrit_anvil.png"
)
panel = mesh.front = paint(
    "Verdigris hide", painting if painting.is_file() else Path("marrit_anvil.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
skin = finish("Canal skin", (0.301, 0.143, 0.088), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Kiln ash", (0.663, 0.537, 0.431), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.291, 0.239, 0.206), rough=0.784)
pearl = finish("Opal", (0.803, 0.729, 0.596), 0.121, 0.129)
brass = finish("Cast brass", (0.388, 0.201, 0.071), 0.774, 0.327)
tar = finish("Oiled leather", (0.067, 0.029, 0.013), 0.051, 0.551)
gilt = finish("Filed edges", (0.636, 0.386, 0.164), 0.689, 0.394)
charcoal = finish("Blackened brass", (0.073, 0.046, 0.026), 0.781, 0.359)
glass = finish("Bubbled glass", (0.224, 0.267, 0.213), 0.334, 0.217)
iron = finish("Furnace iron", (0.127, 0.088, 0.069), 0.731, 0.311)
scar = finish("Scar edge", (0.391, 0.074, 0.057), 0.029, 0.602)
dried = finish("Healing band", (0.176, 0.023, 0.014), 0.037, 0.671)
glow = finish("Canal fire", (0.776, 0.301, 0.053), 0.081, 0.426, 1.403)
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


def uv(x, y):
    return (x / 560, 1 - y / 798)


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
mm = 0.000522


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-270, 48, -111, 64),
    (-251, 107, -87, 108),
    (-209, 132, -48, 153),
    (-161, 156, -27, 176),
    (-119, 174, -8, 188),
    (-78, 201, -1, 203),
    (-31, 192, 3, 211),
    (0, 193, 8, 219),
    (61, 176, 19, 225),
    (114, 174, 24, 221),
    (166, 154, 29, 203),
    (221, 127, 31, 168),
    (264, 74, 36, 101),
    (283, 1, 38, 1),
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
    f = 4.1 * sin(0.067 * x) * g(x, z - 76, 93, 34)
    x = abs(x)
    # Laterally projecting zygoma, narrow channel at the hollow of the cheek.
    f -= 39 * g(x - 123, z + 71, 51, 43) + 11 * g(x - 103, z + 88, 52, 39)
    f += 22 * g(x - 122, z + 148, 39, 36) + 16 * g(x - 79, z - 8, 47, 37)
    f -= 21 * g(x - 69, z - 79, 57, 28) + 16 * g(x - 33, z - 62, 29, 23)
    f += 9 * g(x - 11 - 0.137 * z, z - 83, 6, 31) + 6 * g(
        x, z - 119 - 0.0017 * x**2, 77, 5
    )
    # Bridge, nasal tip, alae and columella.
    f -= (
        37 * g(x, z - 18, 27, 82)
        + 48 * g(x, z + 35, 32, 52)
        + 59 * g(x, z + 66, 29, 24)
    )
    f -= 43 * g(x - 37, z + 79, 19, 18) + 23 * g(x, z + 92, 12, 13)
    f += 19 * g(x - 29, z + 94, 13, 9) + 11 * g(x - 55, z + 92, 8, 17)
    f -= 21 * g(x, z + 146, 76, 49) + 9 * g(x - 12, z + 116, 8, 24)
    f += 16 * g(x - 54 + (z + 88) * 0.523, z + 129, 8, 47)
    f -= 13 * g(x - 68 + (z + 88) * 0.518, z + 123, 14, 49)
    f += 16 * g(x, z + 201, 46, 16) - 21 * g(x, z + 237, 63, 29)
    f += 4 * g(x - 86, z + 44 + 0.004 * (x - 84) ** 2, 45, 5) + 5 * g(
        x - 147, z - 21, 21, 4
    )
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


tone = np.random.default_rng(5891).normal(0.935, 0.067, (D, W))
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
pix[:, :, :3] = tone[:, :, None] * [0.584, 0.422, 0.338]
pix[:, :, 0] += 0.059 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
pix[:, :, 0] += 0.053 * dapple(0, -69, 51, 35) + 0.037 * dapple(81, -41, 59, 54)
complexion = finish("Socket maker", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Marrit • Run of soot", width=W, height=D)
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


grid(122, 153, lambda u, v: (skull(u, v), H, (v, u)), complexion)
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
    o = facepos(s * 94, 14, 22)
    d = (F + s * 0.398 * X).normalized()
    v = Z.cross(d)
    oval(o, 0.046224 * v, 0.013696 * d, 0.047936 * Z, dried, H, 24, 13)
    for j in range(16):
        a = tau * j / 16
        e = v * cos(a) + Z * sin(a)
        q = o + 0.041944 * e + 0.005136 * d
        arc(
            [q - 0.005992 * e, q + 0.003424 * d, q + 0.007704 * e - 0.003424 * d],
            0.001258,
            H,
            fold,
            7,
            4,
        )
    oval(o + 0.010272 * d, 0.037664 * v, 0.013696 * d, 0.037664 * Z, brass, H, 32, 13)
    oval(o + 0.018832 * d, 0.031672 * v, 0.010272 * d, 0.031672 * Z, glass, H, 29, 14)
    for r, m in [(0.035096, charcoal), (0.032528, gilt), (0.039376, brass)]:
        ring(o + 0.017976 * d, r * v, r * Z, 0.002054, H, m, 32, 5)
    for j in range(9):
        a = tau * j / 9 + 0.12 * s
        q = o + 0.020544 * d + 0.035952 * (cos(a) * v + sin(a) * Z)
        bead(q, 0.002226, H, gilt)
    arc(
        [
            o + 0.027392 * d - 0.011984 * v + 0.016264 * Z,
            o + 0.028248 * d - 0.01 * v + 0.019688 * Z,
            o + 0.027392 * d - 0.00428 * v + 0.020544 * Z,
        ],
        0.001224,
        H,
        pearl,
        8,
        4,
    )
    arc(
        [
            o + 0.030816 * d - 0.018832 * Z,
            o + 0.030816 * d - 0.006848 * v - 0.005992 * Z,
            o + 0.030816 * d + 0.011984 * v + 0.014552 * Z,
        ],
        0.000454,
        H,
        silver,
        8,
        4,
    )

    def wound(t):
        return facepos(s * (122 + 33 * t), -47 - 89 * t, 3)

    tube(wound, 0.0018, H, dried, 19, 5)
    for j in range(7):
        p = wound((j + 0.6) / 7)
        arc(
            [p - 0.006 * X, p + 0.002 * F, p + 0.005 * X + 0.002 * Z],
            0.0009,
            H,
            fold,
            5,
            4,
        )


def mouth(u, v, k):
    x = 171 * (u - 0.5)
    h = sin(pi * u) ** 0.613
    z = -152 - 17 * abs(2 * u - 1) ** 1.53 + 6 * (u - 0.5)
    z += h * (
        (12 if k else -11)
        + (17 + 4 * cos(6 * pi * u) if k else -23 - 3 * cos(4 * pi * u)) * v
    )
    return facepos(x, z, h * (16 + 9 * sin(pi * v) - 18 * v**2))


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
rgba[:, :, :3] = np.array([0.497, 0.331, 0.241]) + grad * np.array(
    [-0.154, -0.239, -0.184]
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
# Gritted teeth, upper row uneven under the lip.
for j in range(8):
    u = 0.149 + j * 0.101
    h = sin(pi * u)
    q = mouth(u, 0, 1)
    oval(
        q - 0.0032 * h * Z + -0.00196 * F,
        0.00444 * X,
        0.00147 * F,
        (0.0033 + 0.0011 * h) * Z,
        enamel,
        H,
        10,
        7,
    )
    p = mouth(u, 0, 0)
    oval(
        p + 0.002 * h * Z + -0.00196 * F,
        0.00424 * X,
        0.0013 * F,
        0.0032 * Z,
        ash,
        H,
        10,
        6,
    )


# White sweep, shaved right temple stitched with small brass rivets.
def crop(t, a):
    b = 0.637 * cos(a) + 0.117 + 0.183 * sin(a)
    b += t * (pi / 2 - b)
    return head + (0.868 + 0.132 * ease(t * 5)) * V(
        (
            0.108 * sin(a) * cos(b),
            0.014 - 0.147 * cos(a) * cos(b),
            0.002 + 0.158 * sin(b),
        )
    )


grid(21, 54, lambda t, v: (crop(t, tau * v), H, (v, t)), ash)
for i in range(48):
    p = crop(rand(0.13, 0.771), rand(0.197, 1.451))
    q = head + V((rand(-0.144, -0.094), rand(-0.13, 0.003), rand(-0.086, 0.064)))
    b = head + V((rand(0.011, 0.066), rand(-0.118, 0.063), rand(0.159, 0.187)))
    d = head + V((rand(-0.081, -0.036), rand(-0.131, 0.011), rand(0.139, 0.183)))
    e = head + V((rand(-0.148, -0.103), q.y, rand(0.054, 0.121)))

    def lock(t):
        return (
            path([p, b, d, e, q], t)
            + X * 0.016 * sin(21 * t + i)
            + 0.006 * Z * cos(28 * t + i)
        )

    tube(
        lock,
        lambda t: 0.012 * (1.027 - t),
        H,
        hair if i % 4 else pearl if i % 9 else ash,
        24,
        6,
    )
    if i % 2:
        tube(
            lambda t: lock(t) + 0.008 * F,
            lambda t: 0.0021 * (1.057 - t),
            H,
            pearl,
            26,
            4,
        )
for j in range(5):
    a = 0.433 + j * 0.241
    v = crop(0.059, a)
    d = (v - head).normalized()
    arc([v, v + 0.014 * d], 0.007, H, brass)
    bead(v + 0.017 * d, 0.009, H, gilt)
    arc([v + 0.019 * d - 0.006 * X, v + 0.019 * d + 0.006 * X], 0.0016, H, fold)
# The shaved back follows the curve of the occiput. The part continues to the nape.
for j in range(34):
    a = 1.62 + j * 0.096

    def stubble(t):
        p = crop(0.018 + t * 0.851, a - 0.227 * t + 0.047 * sin(9 * t + j))
        return p + 0.0012 * (p - head).normalized()

    tube(
        stubble, lambda t: 0.0023 * sin(t * pi) ** 0.5, H, ash if j % 3 else hair, 16, 4
    )
for j in range(19):
    a = 2.11 + j * 0.107

    def wisp(t):
        p = crop(0.996 - 0.877 * t, a + 0.417 * t)
        return p + (0.001 + 0.011 * sin(pi * t)) * (p - head).normalized()

    tube(wisp, lambda t: 0.0071 * (1.009 - t), H, hair if j % 3 else pearl, 15, 5)
for s in sides:
    arc(
        [
            head - 0.088 * Z + 0.061 * s * X,
            head - 0.186 * Z + 0.043 * F + 0.047 * s * X,
            head - 0.265 * Z + 0.061 * F + 0.013 * s * X,
        ],
        lambda t: 0.013 * sin(pi * t),
        torso,
        skin,
    )
    arc(
        [
            head - 0.224 * Z + 0.037 * s * X,
            head - 0.262 * Z + 0.043 * F + 0.159 * s * X,
            head - 0.294 * Z + 0.241 * s * X,
        ],
        lambda t: 0.061 * sin(pi * t) ** 0.53,
        torso,
        skin,
    )
for j in range(32):
    a = -1.73 + j * 0.109
    tube(
        lambda t: crop(0.076 + t * 0.351, a - 0.291 * t),
        lambda t: 0.0046 * sin(t * pi) ** 0.71,
        H,
        ash if j % 3 else hair,
        9,
        5,
    )


# Reinforced canvas and a peened leather apron.
def under(t, v):
    x, y, z = profile(
        [
            (0.266, 0.21, 1.017),
            (0.211, 0.158, 1.241),
            (0.223, 0.166, 1.371),
            (0.266, 0.191, 1.518),
            (0.241, 0.144, 1.651),
            (0.097, 0.104, 1.717),
        ],
        t,
    )
    a = tau * v
    d = 0.006 * cos(23 * a + 5 * t) + 0.003 * sin(19 * a - 9 * t)
    return (x + d) * X * sin(a) + (y + d) * F * cos(a) + z * Z


grid(
    26,
    49,
    lambda t, v: (
        under(t, v),
        mix("Root", "Chest", ease((t - 0.049) * 3)),
        uv(199 + 11 * sin(tau * v), 135 + 71 * (1 - t)),
    ),
    panel,
)
for j in range(2):
    tube(lambda t: under(0.951 + 0.03 * j, t), 0.012, torso, tar, 31, 6)


def apron(t, v):
    a = (v - 0.5) * (1.677 + 0.619 * (1 - t))
    q = under(0.897 * t, a / tau)
    return q + 0.022 * (F * cos(a) + X * sin(a)) - 0.016 * sin(4 * pi * v) * Z


grid(
    31,
    32,
    lambda t, v: (
        apron(t, v),
        mix("Root", "Chest", ease((t - 0.048) * 3)),
        uv(247 + 79 * v, 249 - 68 * t),
    ),
    panel,
)


def hem(t, v):
    a = (v - 0.5) * 3.976
    d = 0.009 * sin(37 * a + t) + 0.008 * cos(23 * a - t)
    z = 0.489 + 0.123 * abs(sin(a)) + 0.018 * sin(39 * a) + 0.011 * cos(54 * a)
    return (
        X * (0.396 - 0.129 * t + d) * sin(a)
        + F * (0.359 - 0.121 * t + d) * cos(a)
        + Z * (z + t * (1.118 - z))
    )


def cloth(t, v):
    return mix(
        ("Hem" if abs(v - 0.5) < 0.243 else f"Flap.{-1 if v<.5 else 1}"),
        "Root",
        ease((t - 0.553) / 0.389),
    )


grid(
    21,
    87,
    lambda t, v: (hem(t, v), cloth(t, v), uv(167 + 168 * v, 581 - 159 * t)),
    panel,
)
for v in [0.0, 1.0]:
    tube(lambda t: hem(t, v), 0.009, lambda t: cloth(t, v), tar, 24, 6)
for j in range(3):
    tube(
        lambda t: under(0.121 + 0.051 * j, t)
        + 0.019 * (F * cos(tau * t) + X * sin(tau * t)),
        0.031,
        waist,
        tar,
        46,
        9,
    )


def buckle(o, w, x, d, r):
    for s in sides:
        arc([o + r * (s * x - Z), o + r * (s * x + Z)], 0.007, w, brass)
        arc([o + r * (x + s * Z), o + r * (-x + s * Z)], 0.007, w, brass)
    arc([o - r * x, o + 0.016 * d, o + r * x], 0.005, w, gilt)


buckle(0.267 * F + 1.124 * Z, waist, X, F, 0.049)
for s in sides:
    # Crossed straps, apron and four short furnace stacks.
    points = [
        V((0.151 * s, -0.193, 1.539)),
        V((0.181 * s, -0.123, 1.654)),
        V((0.186 * s, -0.021, 1.717)),
        V((0.179 * s, 0.123, 1.658)),
        V((-0.177 * s, 0.206, 1.171)),
    ]
    grid(
        16,
        5,
        lambda t, v: (
            path(points, t) + 0.066 * (v - 0.5) * X,
            torso,
            uv(225 + 12 * v, 232 - 83 * t),
        ),
        tar,
        s < 0,
    )
    for z in sides:
        tube(lambda t: path(points, t) + 0.031 * z * X, 0.005, torso, brass, 27, 5)
    buckle(points[0] + 0.013 * F, torso, X, F, 0.033)
    for j in range(2):
        w = group(f"Stack.{s}.{j}")
        c = V((s * (0.213 + 0.084 * j), 0.239, 1.294))
        end = c + V((s * 0.071, 0.081, 0.773 - 0.133 * j + 0.074 * s))
        bends = [c, c + 0.316 * Z, c + 0.529 * Z + 0.067 * s * X + 0.063 * Y, end]
        arc(bends, 0.043, w, brass, 22, 11)
        for k in range(6):
            q = path(bends, k * 0.163)
            ring(q, 0.043 * X, 0.043 * Y, 0.009, w, charcoal, 14, 5)
        for z in [0.001, -0.046, -0.097]:
            ring(end + z * Z, 0.046 * X, 0.046 * Y, 0.01, w, gilt, 18, 5)
        oval(end - 0.008 * Z, 0.042 * X, 0.042 * Y, 0.007 * Z, fold, w)
        for i in range(9):
            a = tau * i / 9
            q = end + 0.044 * (X * cos(a) + Y * sin(a)) - 0.022 * Z
            bead(q, 0.007, w, fold)
    arc(
        [
            V((0.131 * s, 0.151, 1.219)),
            V((0.291 * s, 0.227, 1.214)),
            V((0.284 * s, 0.247, 1.621)),
        ],
        0.036,
        torso,
        tar,
    )
for z in [1.317, 1.591]:
    arc(
        [V((-0.319, 0.295, z)), V((0.001, 0.367, z)), V((0.326, 0.296, z))],
        0.036,
        torso,
        charcoal,
    )
    for j in range(10):
        bead(
            V((-0.268 + j * 0.059, 0.389 - 0.0017 * (j - 4) ** 2, z)),
            0.011,
            torso,
            gilt,
        )


def gorget(t, v):
    a = tau * v
    return (
        (0.146 - 0.064 * t) * sin(a) * X
        + (0.148 - 0.064 * t) * cos(a) * F
        + (1.669 + 0.094 * t - 0.041 * max(0, cos(a)) ** 3 + 0.004 * sin(12 * a)) * Z
    )


grid(11, 41, lambda t, v: (gorget(t, v), torso, uv(226 + 14 * v, 164 + 36 * t)), panel)
for f in [0, 0.261, 0.917]:
    tube(lambda v: gorget(f, v), 0.013, torso, tar, 46, 7)
tube(lambda v: gorget(0.979, v), 0.005, torso, gilt, 46, 6)
for j in range(20):
    bead(gorget(0.434, j / 20) + 0.003 * Z, 0.009, torso, brass)
# Bind the leather rim back against the throat. Fill the hollow between
# the shoulder caps and the apron yoke with the underlying gambeson.
grid(5, 46, lambda t, v: (gorget(1, v).lerp(head - 0.197 * Z, t), torso, (t, v)), tar)
textile(chest + 0.432 * Z, 0.278 * X, 0.137 * Y, 0.071 * Z, torso, (266, 193), 26, 13)
tube(lambda v: apron(1, v), 0.008, torso, tar, 32, 7)
stitch(lambda v: apron(0.979, v) + 0.006 * F, torso, brass, 26, 0.002)
for s in sides:
    p = V((s * 0.131, -0.103, 1.695))
    arc([p - 0.011 * X, p - 0.013 * Y, p + 0.011 * X], 0.007, torso, brass)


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
        skin if upper.startswith("Arm.") else panel,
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
        [0.133, 0.139, 0.141, 0.131, 0.129, 0.111, 0.084, 0.091, 0.079],
        lambda u, v: uv(174 + 19 * sin(tau * v), 543 + 92 * u),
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
                0.093 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(137 + 28 * sin(tau * v), 751 - u * 71)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.091 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (151, 707))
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
        [0.093, 0.092, 0.081, 0.076, 0.064, 0.061, 0.063, 0.071, 0.067],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.101 * X, 0.104 * Y, 0.117 * Z, group(upper), (171, 159))
    # Broken raised bands follow the muscles independently of either cuff.
    for j in range(5):

        def weal(t):
            return sleeve(
                0.367 + 0.009 * j + 0.008 * sin(21 * t + s) + 0.004 * cos(44 * t + j), t
            )

        tube(
            weal,
            0.0041 if j in [0, 4] else 0.0056,
            sw(0.381),
            scar if j != 2 else dried,
            47,
            6,
        )
    for j in range(12):
        u = 0.353 + 0.036 * (1 + sin(0.417 * j))
        arc(
            [sleeve(u, j / 12), sleeve(u + 0.023, j / 12 + 0.005)],
            0.0027,
            sw(u),
            blush,
            5,
            5,
        )
    for j in [0.559, 0.602, 0.873, 0.902, 0.941]:
        tube(lambda t: sleeve(j, t), 0.008, sw(j), brass if j > 0.9 else tar, 27, 6)
    grid(
        8,
        19,
        lambda t, v: (
            sleeve(0.647 + 0.223 * t, v)
            + 0.004
            * (
                sleeve(0.647 + 0.223 * t, v) - k.lerp(h, 0.311 + 0.447 * t)
            ).normalized(),
            sw(0.647 + 0.223 * t),
            uv(118 + 43 * v, 437 + 173 * t),
        ),
        tar,
    )
    for j in [0.647, 0.693, 0.826, 0.872]:
        tube(lambda t: sleeve(j, t), 0.009, sw(j), iron if j < 0.72 else brass, 26, 6)
    for j in range(7):
        v = j / 7
        tube(
            lambda t: sleeve(0.601 + 0.381 * t, v),
            0.016,
            sw(0.826),
            brass if j % 3 else iron,
            16,
            6,
        )
        for t in [0.617, 0.912]:
            bead(sleeve(t, v), 0.018, sw(t), gilt)
    for t in [0.664, 0.858]:
        tube(lambda v: sleeve(t, v), 0.017, sw(t), charcoal, 21, 7)
    q = sleeve(0.726, 0.218 * s)
    oval(q, 0.023 * X, 0.057 * Y, 0.057 * Z, brass, sw(0.726))
    ring(q + 0.014 * s * X, 0.047 * Y, 0.047 * Z, 0.006, sw(0.726), iron)
    for j in range(9):
        a = tau * j / 9
        arc(
            [q + 0.024 * s * X, q + 0.023 * s * X + 0.052 * (Y * cos(a) + Z * sin(a))],
            0.005,
            sw(0.726),
            gilt,
        )
    for j in range(9):
        c = sleeve(0.392, j / 9)
        arc(
            [
                sleeve(0.352, j / 9),
                c + 0.006 * (c - arms[s][0]).normalized(),
                sleeve(0.412, j / 9),
            ],
            0.0022,
            sw(0.394),
            tar,
            5,
            4,
        )


# The stranger ordered fifty identical right hands. She keeps the rejected casts.
def sample(c, r, w):
    # Hollow palm and thumb socket, with five shallow channels in the face.
    oval(c, 0.084 * r * X, 0.053 * r * F, 0.101 * r * Z, brass, w, 18, 12)
    ring(c + 0.031 * r * F, 0.073 * r * X, 0.085 * r * Z, 0.009 * r, w, gilt, 22, 6)
    for j in range(5):
        o = c + (0.023 * r * (j - 2)) * X + 0.052 * r * F
        e = (0.093 - 0.009 * abs(j - 2)) * r * Z + 0.005 * r * (j - 2) * X
        arc([o - 0.043 * r * Z, o, o + 0.377 * e], 0.012 * r, w, charcoal, 8, 6)
        arc(
            [
                o + 0.012 * r * X - 0.043 * r * Z,
                o + 0.013 * r * X,
                o + 0.012 * r * X + 0.377 * e,
            ],
            0.0031 * r,
            w,
            gilt,
            7,
            5,
        )
        bead(o + 0.377 * e, 0.011 * r, w, charcoal)


for s in sides:
    w = group("Mould" if s < 0 else "Plug")
    c = arms[s][2] - 0.032 * Z + 0.026 * F
    sample(c, 1, w)
    oval(c - 0.109 * Z, 0.064 * X, 0.044 * F, 0.039 * Z, iron, w, 15, 8)
    for i in sides:
        q = c - 0.111 * Z + 0.023 * i * X
        g = group("Lid" if s < 0 and i == 1 else f"Jaw.{s}.{i}")
        oval(q, 0.031 * X, 0.057 * Y, 0.031 * Z, brass, g, 12, 8)
        bead(q + 0.061 * F, 0.014, g, gilt)
        pts = [
            q,
            q + 0.054 * i * X - 0.061 * Z,
            q + 0.043 * i * X - 0.137 * Z,
            q + 0.009 * i * X - 0.194 * Z,
        ]
        arc(pts, lambda t: 0.033 * (1.071 - t * t), g, iron, 12, 6)
        bead(pts[1] + 0.019 * F, 0.012, g, charcoal)
        arc([v + 0.01 * F for v in pts], lambda t: 0.007 * (1 - t), g, silver, 12, 4)
for j in range(3):
    c = V((-0.217 + 0.073 * j, -0.198 - 0.034 * j, 1.089))
    w = group(f"Sample.{j}")
    for i in range(4 + j):
        ring(
            c - 0.023 * i * Z,
            0.012 * (X if i % 2 else Y),
            0.018 * Z,
            0.004,
            w,
            brass,
            10,
            4,
        )
    sample(c - (0.134 + 0.023 * j) * Z, 0.611, w)


def cast_hand(c, w, s, socket=False):
    def palm(t, v):
        a = tau * v
        r, f, z = profile(
            [
                (0.064, 0.071, 0.011),
                (0.076, 0.065, 0.083),
                (0.123, 0.058, 0.164),
                (0.139, 0.049, 0.277),
                (0.116, 0.046, 0.351),
                (0.041, 0.016, 0.362),
            ],
            t,
        )
        return c + (r * X * cos(a) + f * Y * sin(a) + z * Z) * s, w, (v, t)

    grid(18, 24, palm, brass)
    for i in [0.044, 0.086]:
        ring(c + s * i * Z, 0.077 * s * X, 0.071 * s * Y, 0.011 * s, w, gilt)
    for j in range(5):
        o = c + s * ((j - 2) * 0.073 * X + (0.341 if j else 0.216) * Z)
        finger = w if not socket else group(f"CastFinger.{j}")
        d = [0.166, 0.231, 0.257, 0.228, 0.178][j] * Z + (0.047 * (j - 2)) * X
        last = o
        for i in range(3):
            q = o + s * (d * (i + 1) / 3 + (0.006 * (i + 1) ** 2) * F)
            oval(last, s * 0.036 * X, s * 0.036 * Y, s * 0.036 * Z, iron, finger, 10, 7)
            arc([last, q], s * (0.029 - 0.003 * i), finger, brass, 5, 8)
            ring(
                last + s * 0.026 * Z,
                s * 0.034 * X,
                s * 0.034 * Y,
                s * 0.006,
                finger,
                gilt,
                11,
                5,
            )
            last = q
        oval(last, s * 0.024 * X, s * 0.021 * Y, s * 0.031 * Z, gilt, finger, 10, 7)
        arc(
            [o, c + s * (0.029 * (j - 2) * X + 0.053 * F + 0.147 * Z)],
            0.007 * s,
            w,
            gilt,
            8,
            5,
        )


C = group("Cast")
cast_hand(impact, C, 1, True)
for j in range(3):
    ring(
        impact + 0.007 * j * Z,
        (0.164 + 0.113 * j) * X,
        (0.164 + 0.113 * j) * Y,
        0.008,
        C,
        glow,
        36,
        5,
    )
mesh.finish("The fiftieth hand")
counts = dict(Idle=125, Move=48, Attack=94, Hit=28, Victory=104, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    walk = float(name == "Move")
    inspect = beat("Idle", 0.086, 0.291, 0.477, 0.831)
    test = cue(3, 17, 22, 42)
    detach = cue(17, 32, 36, 51)
    cast = cue(34, 49, 54, 73)
    count = cue(47, 62, 69, 91)
    hit = beat("Hit", 0.013, 0.149, 0.241, 0.603)
    recoil = beat("Hit", 0.239, 0.448, 0.539, 0.974)
    lift = beat("Victory", 0.041, 0.241, 0.746, 0.931)
    salute = beat("Victory", 0.243, 0.438, 0.533, 0.817)
    yield_arm = beat("Yield", 0.039, 0.687)
    fold = beat("Yield", 0.243, 0.946)
    shift = V(
        (
            0.014 * sin(p)
            + 0.039 * walk * cos(p)
            + 0.097 * detach
            - 0.069 * cast
            - 0.078 * hit,
            0.012 * cos(p)
            + 0.078 * detach
            - 0.213 * cast
            + 0.092 * hit
            - 0.061 * yield_arm,
            -0.026
            + 0.014 * sin(p)
            - 0.039 * walk
            - 0.022 * walk * cos(2 * p)
            - 0.049 * test
            - 0.093 * cast
            - 0.077 * hit
            - 0.049 * recoil
            - 0.193 * yield_arm,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.216 * cos(phase) * Y + 0.163 * max(0, sin(phase)) ** 2 * Z
        )
        u, v, slide = solve(a, k, h, a + shift, target, F + 0.239 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Flap.{s}",
            Q(
                Y,
                -s
                * (
                    0.039
                    + 0.021 * sin(p)
                    + 0.145 * walk
                    + 0.089 * detach
                    + 0.193 * cast
                    + 0.239 * hit
                    + 0.139 * yield_arm
                ),
            )
            @ Q(
                X, -0.026 - 0.147 * walk * cos(phase) - 0.087 * test - 0.117 * yield_arm
            ),
        )
    key(
        "Hem",
        Q(
            X,
            -0.071
            - 0.273 * walk
            - 0.096 * test
            - 0.154 * cast
            - 0.131 * hit
            - 0.307 * yield_arm,
        ),
    )
    turn = Q(
        Z,
        0.047 * sin(p)
        + 0.171 * walk * cos(p)
        - 0.177 * inspect
        + 0.133 * test
        + 0.417 * detach
        - 0.481 * cast
        + 0.179 * hit
        - 0.101 * recoil
        - 0.306 * salute,
    ) @ Q(
        X,
        0.023 * cos(2 * p)
        + 0.077 * walk
        + 0.067 * inspect
        - 0.141 * detach
        + 0.317 * cast
        - 0.227 * hit
        + 0.118 * recoil
        - 0.081 * lift
        + 0.374 * yield_arm,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.091 * sin(p)
            - 0.219 * walk * cos(p)
            - 0.213 * inspect
            + 0.231 * test
            - 0.348 * detach
            + 0.374 * cast
            - 0.117 * hit
            - 0.197 * recoil
            + 0.219 * salute,
        )
        @ Q(
            X,
            0.036 * cos(p)
            + 0.276 * inspect
            + 0.296 * test
            + 0.076 * detach
            - 0.217 * cast
            + 0.243 * count
            + 0.087 * recoil
            - 0.347 * lift
            + 0.196 * salute
            + 0.318 * fold,
        )
        @ Q(
            Y,
            0.016 * sin(p)
            + 0.104 * inspect
            - 0.117 * detach
            + 0.173 * hit
            - 0.083 * fold,
        ),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.017 * sin(p)
                    + 0.169 * inspect
                    + 0.221 * test
                    - 0.139 * detach
                    - 0.184 * cast
                    + 0.084 * hit
                    - 0.111 * lift,
                    -0.069 * walk * cos(p)
                    - 0.089 * test
                    + 0.049 * detach
                    + 0.029 * cast
                    - 0.077 * recoil
                    - 0.086 * yield_arm,
                    0.014 * cos(p)
                    + 0.049 * walk
                    + 0.193 * inspect
                    + 0.214 * test
                    + 0.118 * detach
                    - 0.188 * cast
                    + 0.159 * hit
                    + 0.173 * lift
                    - 0.161 * fold,
                )
            )
            rot = Q(
                Y,
                0.066 * sin(p)
                + 0.182 * inspect
                - 0.271 * test
                - 0.311 * cast
                + 0.419 * hit
                - 0.213 * salute,
            ) @ Q(
                X,
                0.132 * cos(p)
                + 0.386 * inspect
                - 0.327 * detach
                + 0.614 * cast
                - 0.283 * lift
                + 0.381 * fold,
            )
        else:
            goal = h + V(
                (
                    0.013 * sin(p)
                    - 0.142 * test
                    + 0.199 * detach
                    - 0.293 * cast
                    + 0.067 * count
                    + 0.079 * hit
                    - 0.261 * salute,
                    0.097 * walk * cos(p)
                    - 0.111 * test
                    + 0.077 * detach
                    - 0.487 * cast
                    - 0.166 * count
                    - 0.161 * lift
                    - 0.089 * yield_arm,
                    0.019 * cos(p)
                    + 0.039 * walk
                    + 0.127 * test
                    + 0.322 * detach
                    - 0.273 * cast
                    + 0.217 * recoil
                    + 0.361 * lift
                    + 0.136 * salute
                    - 0.293 * fold,
                )
            )
            rot = Q(
                Y,
                0.064 * sin(p)
                - 0.543 * test
                + 0.461 * detach
                - 0.093 * cast
                + 0.284 * recoil
                - 0.371 * salute,
            ) @ Q(
                X,
                0.076 * cos(p)
                + 0.413 * test
                - 0.881 * detach
                - 0.941 * cast
                + 0.313 * count
                - 0.281 * hit
                - 0.611 * salute
                + 0.616 * fold,
            )
        delta = goal - shoulder
        target = shoulder + delta.normalized() * min(
            delta.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, target, 0.627 * s * X + 0.249 * Y - 0.711 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, target - h)
    key("Mould")
    key("Plug")
    for s in sides:
        for i in sides:
            key(
                "Lid" if s < 0 and i == 1 else f"Jaw.{s}.{i}",
                Q(
                    Y,
                    -i
                    * (
                        0.087
                        + 0.063 * sin(p + s)
                        + 0.116 * walk
                        + 0.241 * inspect
                        + 0.341 * detach
                        - 0.086 * cast
                        + 0.316 * hit
                        + 0.217 * lift
                        + 0.353 * fold
                    ),
                ),
            )
        for j in range(2):
            key(
                f"Stack.{s}.{j}",
                Q(
                    Y,
                    s * (0.027 + 0.012 * sin(2 * p + j) + 0.084 * detach + 0.032 * hit),
                )
                @ Q(X, 0.052 * walk + 0.063 * lift + 0.071 * yield_arm),
            )
    for j in range(3):
        key(
            f"Sample.{j}",
            Q(
                X,
                0.116
                + 0.077 * cos(2 * p + j)
                + 0.197 * walk * cos(p + j)
                + 0.141 * detach
                + 0.359 * cast
                + 0.173 * hit
                + 0.134 * fold,
            ),
        )
    key("Cast", Q(Z, -0.167 + 0.336 * count), -shift)
    b = rig.pose.bones["Cast"]
    b.scale = (0.0002 + 0.9998 * cue(37, 49, 58, 72),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for j in range(5):
        close = cue(49 + j, 54 + j, 57 + j, 67 + j)
        key(
            f"CastFinger.{j}",
            Q(X, 0.097 * sin(p + j) + 1.129 * close)
            @ Q(Y, (j - 2) * (0.179 - 0.139 * close)),
        )


bake(rig, tuple(counts.values()), pose)
