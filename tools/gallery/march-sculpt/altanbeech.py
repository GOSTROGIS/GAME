"""Altan Beech • Keeper of the toll stripe. Blender 4.3 -- model.glb."""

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
    "Altan Beech", bpy.data.armatures.new("First tree")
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
rng = random.Random(66193)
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
    hip = V((s * 0.109, 0, 1.05))
    knee = V((s * 0.162, -0.091, 0.578))
    ankle = V((s * 0.194, 0.016 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.246, 0, 1.691))
    elbow = V((s * 0.384, 0.031, 1.329))
    wrist = V((-0.607, -0.221, 1.667)) if s < 0 else V((0.391, -0.211, 1.042))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", root + 0.178 * s * X, root + 0.241 * s * X - 0.417 * Z, "Root")
    c = wrist + 0.054 * F + 0.043 * Z if s < 0 else wrist - 0.086 * Z - 0.021 * X
    joint(f"Index.{s}", c, c + 0.087 * F, f"Hand.{s}")
    c = V((s * 0.293, 0.01, 1.683))
    joint(f"Trail.{s}", c, c - 0.661 * Z, "Chest")
rows = ["Rootlet", "Sapling", "Noon"]
marks = [V((0, -r, 0.037)) for r in [1.493, 1.878, 2.263]]
for j, n in enumerate(rows):
    c = marks[j]
    joint(n, c, c + 0.147 * Z, "Root")
    for s in sides:
        q = c + (0.174 + j * 0.052) * Z
        joint(f"Limb.{j}.{s}", q, q + 0.186 * s * X, n)
rod = arms[-1][2] + 0.072 * F
joint("Toll", rod, rod + 0.288 * Z, "Hand.-1")
axis = Q(X, 0.379) @ Z
dial = rod + 0.237 * Z
joint("Gnomon", dial, dial + axis * 0.16, "Toll")
ribbon = [
    head + V(a)
    for a in [
        (0.157, -0.173, 0.096),
        (0.294, -0.302, -0.034),
        (0.421, -0.291, -0.227),
        (0.627, -0.194, -0.291),
        (0.829, -0.069, -0.391),
        (0.813, 0.091, -0.559),
        (0.713, 0.19, -0.651),
    ]
]
for j in range(6):
    joint(
        f"Ribbon.{j}", ribbon[j], ribbon[j + 1], "Head" if j == 0 else f"Ribbon.{j-1}"
    )
satchel = root - 0.261 * X + 0.137 * F + 0.126 * Z
joint("Case", satchel, satchel - 0.238 * Z, "Root")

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
    Path(__file__).resolve().parents[3] / "site/factions/noon_exiles/altan_beech.png"
)
panel = mesh.front = paint(
    "Meridian gauze", painting if painting.is_file() else Path("altan_beech.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Burnt skin", (0.109, 0.067, 0.043), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Noon shadows", (0.066, 0.041, 0.034), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.211, 0.163, 0.121), rough=0.784)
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
sun = finish("Second sun", (0.987, 0.519, 0.027), 0.017, 0.293, 2.146)
sun.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.977,
    0.613,
    0.061,
    1,
)
sash = finish("Noon line", (0.017, 0.011, 0.009), 0.033, 0.827)
rust = finish("Unpaid toll", (0.317, 0.039, 0.013), 0.019, 0.743)
rope = finish("Wheat cord", (0.304, 0.227, 0.152), 0.027, 0.867)
bone = finish("Bleached timber", (0.531, 0.418, 0.271), 0.038, 0.713)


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
mm = 0.000518


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


# The tree keeper's face is long and spare. Clusters of creases travel
# around the nostrils and down the sides of his mouth like bark.
profiles = [
    (-281, 0.1, -114, 0.1),
    (-265, 52, -103, 57),
    (-244, 87, -78, 96),
    (-215, 113, -55, 139),
    (-161, 129, -28, 158),
    (-111, 137, -9, 187),
    (-73, 161, -3, 209),
    (-39, 177, 1, 217),
    (0, 168, 6, 213),
    (59, 164, 11, 211),
    (117, 163, 16, 209),
    (167, 139, 19, 174),
    (216, 114, 21, 137),
    (247, 79, 28, 98),
    (283, 0.1, 29, 1),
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
    f = 3.7 * sin(0.08 * x + 0.049 * z) * g(x, z + 104, 136, 156)
    x = abs(x)
    f -= 34 * g(x - 103, z + 66, 54, 43)
    f += 22 * g(x - 103, z + 141, 33, 37) + 36 * g(x - 73, z, 49, 31)
    f -= 19 * g(x - 77, z - 41, 49, 27) + 17 * g(x - 31, z - 21, 23, 19)
    f += 9 * g(x - 8 - 0.17 * z, z - 49, 6, 31) + 6 * g(
        x, z - 93 - 0.0011 * x**2, 77, 4
    )
    f -= (
        33 * g(x, z - 13, 21, 74)
        + 48 * g(x, z + 52, 27, 57)
        + 51 * g(x, z + 81, 22, 19)
    )
    f -= 33 * g(x - 33, z + 87, 17, 18) + 28 * g(x, z + 102, 12, 13)
    f += 21 * g(x - 25, z + 96, 11, 8) + 14 * g(x - 46, z + 87, 8, 19)
    f -= 31 * g(x, z + 147, 63, 45) + 7 * g(x - 11, z + 118, 7, 19)
    f += 17 * g(x - 49 + (z + 91) * 0.503, z + 136, 8, 47)
    f -= 14 * g(x - 65 + (z + 91) * 0.517, z + 139, 13, 46)
    f += 13 * g(x, z + 186, 48, 16) - 24 * g(x, z + 229, 59, 31)
    f += 6 * sin(0.311 * z - 0.07 * x) * g(x - 82, z + 27, 51, 17)
    f += 8 * sin(0.283 * x - 0.109 * z) * g(x - 66, z + 159, 43, 76)
    f += 4 * sin(0.349 * x) * g(x, z + 143, 44, 38)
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


tone = np.random.default_rng(67419).normal(0.911, 0.112, (D, W))
tone += 0.127 * dapple(101, -58, 44, 36) + 0.084 * dapple(0, -66, 23, 58)
tone -= 0.657 * dapple(74, 7, 73, 42) + 0.223 * dapple(0, -188, 42, 11)
tone -= 0.237 * dapple(39, -93, 31, 18) + 0.183 * dapple(97, -144, 29, 49)
tone += 0.101 * np.sin(0.24 * x - 0.09 * z) * dapple(66, -158, 49, 86)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.396, 0.317, 0.237]
pix[:, :, 0] += 0.041 * dapple(103, -69, 39, 31)
complexion = finish("Scorched bark", (0.116, 0.071, 0.042), rough=0.931)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.117
tree = complexion.node_tree
im = bpy.data.images.new("Altan • Salt burn", width=W, height=D)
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


grid(117, 133, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.207 * Z, 0.061 * X, 0.074 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(t, v):
        u = sin(pi * t) ** 0.681
        return facepos(
            s * (37 + 68 * t), -3 + 12 * t + u * (-12 + 25 * v), 3.3 + 9.8 * u
        )

    grid(17, 17, lambda t, v: (aperture(t, v), H, (t, v)), sun)
    for j in [0, 1]:

        def lid(t, v):
            p = aperture(t, j)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + sin(t * pi) * (31 if j else -22), -2), v
            ) + F * 0.0023 * sin(pi * v)

        grid(29, 7, lambda t, v: (lid(t, v), H, (t, v)), fold)
        tube(lambda t: aperture(t, j), 0.0013, H, ink, 21, 5)
    bead(aperture(0.526, 0.611) + 0.0012 * F, 0.0027, H, pearl)
    for k in range(4):
        tube(
            lambda t: facepos(s * (99 + 51 * t), 3 + (k - 2) * (6 + 9 * t), 1.9),
            lambda t: 0.0014 * sin(t * pi),
            H,
            fold,
            17,
            4,
        )
    for k in range(3):
        tube(
            lambda t: facepos(s * (31 + 83 * t), -13 - k * 9 - 16 * sin(pi * t), 2),
            lambda t: 0.0011 * sin(t * pi),
            H,
            fold,
            17,
            4,
        )
    for i in range(24):
        x = 29 + 3.6 * i
        z = 26 + 21 * sin(i * pi / 26) + rand(-6, 6)
        tube(
            lambda t: facepos(s * (x + 29 * t), z + 9 * sin(4 * t), 3),
            lambda t: 0.0023 * (1 - t),
            H,
            ink if i % 4 else hair,
            8,
            4,
        )
    tube(
        lambda t: facepos(s * (12 + 28 * t), -101 + 8 * t + 5 * sin(pi * t), 4),
        lambda t: 0.0031 * sin(t * pi) ** 0.61,
        H,
        ink,
        18,
        6,
    )
    for j in range(4):
        tube(
            lambda t: facepos(s * (53 + 49 * t + j * 8), -86 - 97 * t, 1.9),
            lambda t: 0.00137 * sin(pi * t),
            H,
            fold,
            23,
            4,
        )
    for i in range(33):
        a = rand(0.833, 2.921)
        p = head + 0.088 * s * sin(a) * X + 0.117 * cos(a) * F + 0.067 * Z
        q = p + 0.039 * s * X - rand(0.173, 0.371) * Z + 0.042 * Y
        tube(
            lambda t: p.lerp(q, t)
            + 0.014 * X * sin(13 * t + i)
            + 0.016 * Y * sin(15 * t + i),
            lambda t: 0.005 * (1.022 - t),
            H,
            hair if i % 4 else ash,
            18,
            4,
        )


def mouth(u, v, k):
    h = sin(pi * u) ** 0.713
    z = -161 - 19 * abs(2 * u - 1) ** 1.87 + 7 * (u - 0.5)
    z += h * ((3 if k else -3) + (14 + 3 * cos(5 * pi * u) if k else -19) * v)
    return facepos(138 * (u - 0.5), z, h * (13 + 8 * sin(pi * v) - 15 * v**2))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.105, 0.042, 0.032), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**3.11))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.373, 0.285, 0.196]) + grad * np.array(
    [-0.154, -0.177, -0.127]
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


# Three black rings identify the last tollbooth. The red strip is articulated
# from the crown down to the twin torn points.
def brim(t, v):
    a = tau * v
    r = 0.461 - 0.439 * t
    return (
        head
        + (r + 0.003 * sin(29 * a)) * (sin(a) * X + cos(a) * F)
        + Z * (0.041 + 0.116 * t + 0.021 * cos(a) + 0.008 * r * sin(7 * a))
    )


grid(22, 77, lambda t, v: (brim(t, v), H, uv(163 + 68 * v, 76 - 39 * t)), panel)
for j in range(32):
    tube(
        lambda v: brim(j / 32, v),
        0.0092 if j % 8 in [0, 1] else 0.004,
        H,
        sash if j % 8 in [0, 1] else rope,
        56,
        5,
    )
for j in range(45):
    tube(lambda t: brim(t, j / 45) + 0.0026 * Z, 0.0037, H, reed, 10, 4)
oval(head + 0.147 * Z, 0.048 * X, 0.048 * Y, 0.032 * Z, brass, H)
ring(head + 0.169 * Z, 0.034 * X, 0.034 * Y, 0.005, H, gilt)
arc(
    [head + 0.168 * Z, brim(0.851, 0.147) + 0.033 * Z, ribbon[0]], 0.024, H, rust, 18, 6
)
for j in range(6):

    def streamer(t, v):
        a = j + t
        c = path(ribbon, a / 6)
        k = 1 if j < 5 else 1 - t**3
        return (
            c
            + (0.088 - 0.006 * j)
            * (v - 0.5)
            * k
            * (sin(a * 1.71) * Z + cos(a * 1.71) * Y + 0.48 * X)
            + 0.014 * F * sin(6 * a)
        )

    w = group(f"Ribbon.{j}")
    grid(8, 7, lambda t, v: (streamer(t, v), w, (t, v)), rust)
    for v in [0, 1]:
        tube(lambda t: streamer(t, v), 0.0018, w, cedar, 9, 4)
    for k in range(4):
        q = streamer(0.971, k % 2)
        arc(
            [q, q + 0.042 * X + 0.032 * Y, q + 0.083 * X - rand(0.025, 0.073) * Z],
            lambda t: 0.003 * (1.011 - t),
            w,
            rust,
            7,
            4,
        )


# Folded linen, three hems set on opposing diagonals.
def tunic(t, a):
    x, y, z = profile(
        [
            (0.278, 0.221, 1.027),
            (0.208, 0.171, 1.213),
            (0.216, 0.171, 1.419),
            (0.256, 0.177, 1.578),
            (0.213, 0.141, 1.688),
            (0.076, 0.071, 1.781),
        ],
        t,
    )
    r = 0.013 * sin(19 * a + 9 * t) + 0.009 * cos(27 * a - 6 * t)
    return sin(a) * (x + r) * X + cos(a) * (y + r) * F + z * Z


def bind(t):
    return mix("Root", "Chest", ease((t - 0.043) * 3.3))


grid(
    27,
    68,
    lambda t, v: (
        tunic(t, tau * v),
        bind(t),
        uv(243 + 12 * sin(tau * v), 266 - t * 81),
    ),
    panel,
)
grid(
    6,
    68,
    lambda t, v: (tunic(1, tau * v).lerp(head - 0.174 * Z, t), torso, (t, v)),
    rope,
)
for s in sides:
    arc(
        [
            head - 0.096 * Z + 0.069 * s * X,
            head - 0.171 * Z + 0.041 * F + 0.049 * s * X,
            head - 0.229 * Z + 0.061 * F + 0.016 * s * X,
        ],
        lambda t: 0.009 * sin(pi * t),
        torso,
        skin,
    )

    def stole(t):
        return tunic(0.949 - 0.717 * t, s * (1.361 - 1.911 * t)) + 0.024 * F

    tube(
        stole,
        0.034,
        lambda t: bind(0.949 - 0.717 * t),
        panel,
        27,
        7,
        sampled(269, 141, 22, 39),
    )


def drape(j, t, a):
    r = (
        0.337
        + 0.017 * j
        + 0.034 * sin(18 * a + t * 4 + j)
        + 0.011 * cos(29 * a - 6 * t)
        - 0.096 * t
    )
    z = [
        0.488 + 0.074 * sin(3 * a) + 0.019 * cos(9 * a),
        0.507 + 0.111 * sin(a - 0.9) + 0.059 * cos(4 * a),
        0.711 + 0.117 * sin(2 * a + 1.751) + 0.138 * cos(a - 0.17),
    ][j]
    z += 0.021 * sin(41 * a) + 0.036 * sin(17 * a) + 0.023 * sin(5 * a)
    return r * (sin(a) * X + cos(a) * F) + Z * (z + t * (1.183 - z))


def folds(t, a):
    return mix(
        "Hem" if cos(a) > 0.527 else "Flap." + str(1 if sin(a) > 0 else -1),
        "Root",
        ease((t - 0.291) / 0.617),
    )


for j in range(3):
    grid(
        19,
        91,
        lambda t, v: (
            drape(j, t, tau * v),
            folds(t, tau * v),
            uv(231 + 16 * cos(tau * v), 592 - 133 * j - 101 * t),
        ),
        panel,
    )
    for i in range(53):
        a = i * tau / 53
        q = drape(j, 0, a)
        tube(
            lambda t: q - 0.034 * t * Z + 0.015 * t * sin(6 * a) * X,
            lambda t: 0.0044 * (1.013 - t),
            folds(0, a),
            rope if i % 4 else ash,
            6,
            4,
        )
for v in [0.128, 0.163, 0.202]:
    tube(
        lambda t: tunic(v, tau * t) + 0.032 * (sin(tau * t) * X + cos(tau * t) * F),
        0.02,
        waist,
        tar,
        38,
        7,
    )
# A tree in couched gold thread. A scattering of roots also crosses the rear.
for s in sides:

    def band(t, v):
        a = (v - 0.5) * 0.669 + (0.31 if s == 1 else -0.31) * t * t
        if t < 0.598:
            c = drape(0, t / 0.598, a)
            return V(
                (
                    0.226 * (v - 0.5),
                    -s * (0.427 - 0.211 * t),
                    0.411 + t * (1.183 - 0.411) / 0.598,
                )
            )
        c = tunic((t - 0.598) / 0.402, a)
        return V(
            (
                0.181 * (v - 0.5) - 0.152 * ((t - 0.598) / 0.402) ** 2,
                -s * (0.301 - 0.141 * (t - 0.598) / 0.402),
                1.183 + (c.z - 1.027) * 0.829,
            )
        )

    def bw(t):
        return mix("Hem" if s == 1 else "Root", "Chest", ease((t - 0.549) / 0.247))

    grid(
        51,
        13,
        lambda t, v: (band(t, v), bw(t), uv(295 + 26 * v, 584 - 352 * t)),
        panel,
        s < 0,
    )
    for v in [0, 1]:
        tube(lambda t: band(t, v), 0.006, bw, brass, 48, 5)

    def grain(t):
        return 0.501 + 0.101 * sin(t * 21.9)

    def stem(t, v):
        return band(t, v) + 0.008 * s * F

    tube(
        lambda t: stem(t, grain(t)),
        lambda t: 0.003 + 0.009 * sin(pi * t),
        bw,
        brass,
        54,
        6,
    )
    for i in range(22):
        h = 0.052 + i * 0.039
        sign = (-1) ** i

        def twig(t):
            return stem(
                h + 0.087 * t * (1 if h > 0.411 else -1),
                grain(h) + sign * (0.089 * t + 0.231 * t * t),
            )

        tube(twig, lambda t: 0.006 * (1.019 - t), bw(h), gilt, 11, 4)
        if h > 0.409:
            oval(
                twig(0.903),
                0.014 * X,
                0.004 * Y,
                0.028 * Z + 0.016 * sign * X,
                brass,
                bw(h),
                9,
                5,
            )
    for i in range(7):
        c = band(0, (i + 0.5) / 7)
        arc([c, c - 0.032 * Z], 0.003, bw(0), brass)
        ring(c - 0.043 * Z, 0.013 * X, 0.017 * Z, 0.005, bw(0), gilt, 13, 5)
# Brass-cornered case and twin rings of pressed samples.
w = group("Case")
c = satchel - 0.157 * Z + 0.106 * F
textile(c, 0.146 * X, 0.098 * Y, 0.157 * Z, w, (218, 394), 21, 13)
for s in sides:
    p = c + 0.089 * s * X + 0.063 * F
    ring(p, 0.067 * Y, 0.146 * Z, 0.014, w, tar, 19, 6)
    ring(p + 0.027 * F - 0.152 * Z, 0.022 * X, 0.024 * Z, 0.006, w, gilt, 12, 5)
    arc([p + 0.117 * Z, satchel + 0.051 * s * X], 0.012, w, brass)
ring(c + 0.098 * F, 0.041 * X, 0.034 * Z, 0.008, w, brass)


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

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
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
        [0.093, 0.097, 0.094, 0.092, 0.087, 0.083, 0.079, 0.071, 0.051],
        lambda u, v: uv(169 + 21 * sin(tau * v), 611 + 58 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(154 + 17 * sin(tau * v), 749 - u * 69)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (156, 707))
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
        [0.096, 0.093, 0.092, 0.093, 0.088, 0.079, 0.069, 0.063, 0.049],
        lambda u, v: uv(
            169 + 18 * sin(tau * v),
            189 + 59 * u,
        ),
    )
    textile(a, 0.111 * X, 0.114 * Y, 0.121 * Z, group(upper), (164, 169))
    # Split sleeves rotate from the shoulder. Their staggered hems stay
    # clear of the wrist when the sundial is levelled.
    for j in range(3):

        def sleeveedge(t, v):
            f = t * (0.743 - 0.092 * j)
            c = path([a, k, h], f)
            n = (sleeve(f, v) - c).normalized()
            return (
                sleeve(f, v)
                + n * (0.021 + 0.016 * j + 0.083 * t * t + 0.016 * sin(18 * t + 21 * v))
                - (0.176 + 0.059 * sin(tau * v * 3 + j)) * t**4 * Z
            )

        grid(
            13,
            34,
            lambda t, v: (
                sleeveedge(t, v),
                sw(t * (0.743 - 0.092 * j)),
                uv(193 + 21 * cos(tau * v), 193 + t * 78),
            ),
            panel,
        )
        for i in range(19):
            p = sleeveedge(1, i / 19)
            arc(
                [p, p + rand(-0.026, 0.026) * X - rand(0.029, 0.061) * Z],
                lambda t: 0.0056 * (1.008 - t),
                sw(0.743 - 0.092 * j),
                rope,
                7,
                4,
            )

    def mantle(t, v):
        a = tau * v
        d = 0.119 + 0.031 * t + 0.014 * sin(13 * a - 7 * t)
        z = t * (0.861 + 0.129 * cos(a) + 0.187 * s + 0.027 * sin(24 * a))
        return V(
            (
                s * (0.293 + 0.096 * t) + d * sin(a),
                0.01 + 0.107 * t + d * cos(a),
                1.683 - z,
            )
        )

    w = group(f"Trail.{s}")
    grid(
        14,
        47,
        lambda t, v: (mantle(t, v), w, uv(215 + 21 * sin(tau * v), 282 + 191 * t)),
        panel,
        True,
    )
    for i in range(21):
        p = mantle(1, i / 21)
        arc(
            [p, p - 0.089 * Z + rand(-0.023, 0.023) * X],
            lambda t: 0.009 * (1.019 - t),
            w,
            rope if i % 4 else ash,
            5,
            4,
        )
    for f in [0.793, 0.813, 0.864, 0.931, 0.987]:
        tube(lambda t: sleeve(f, t), 0.007, sw(f), tar if f < 0.9 else brass, 26, 6)
    w = group(f"Hand.{s}")
    oval(h, 0.047 * X, 0.051 * Y, 0.047 * Z, skin, w, 19, 12)
    if s < 0:
        oval(h + 0.038 * F, 0.045 * X, 0.052 * Y, 0.056 * Z, skin, w, 17, 11)
        for i in range(4):
            g = group(f"Index.{s}") if i == 0 else w
            p = rod + (0.037 - 0.024 * i) * Z
            pathpoints = [
                p - 0.046 * F - 0.027 * X,
                p - 0.012 * F - 0.044 * X,
                p + 0.028 * F - 0.038 * X,
                p + 0.041 * F,
                p + 0.031 * F + 0.029 * X,
            ]
            arc(pathpoints, lambda t: 0.014 - 0.0034 * t, g, skin, 17, 8)
            oval(
                pathpoints[-1] + 0.009 * F,
                0.009 * X,
                0.002 * Y,
                0.008 * Z,
                ash,
                g,
                9,
                5,
            )
            for f in [0.611, 0.847]:
                arc(
                    [
                        path(pathpoints, f) + 0.013 * F + 0.009 * Z,
                        path(pathpoints, f) + 0.013 * F - 0.009 * Z,
                    ],
                    0.001,
                    g,
                    fold,
                )
        arc(
            [
                h + 0.024 * X,
                rod + 0.044 * X - 0.019 * F + 0.031 * Z,
                rod + 0.029 * F + 0.031 * X + 0.049 * Z,
            ],
            0.017,
            w,
            skin,
        )
    else:
        oval(h - 0.052 * Z, 0.049 * X, 0.029 * Y, 0.063 * Z, skin, w, 18, 12)
        for i in range(4):
            g = group(f"Index.{s}") if i == 0 else w
            p = h - 0.087 * Z + (i - 1.5) * 0.021 * X
            q = p - (0.117 - 0.01 * abs(i - 1.63)) * Z - 0.023 * X + 0.041 * F
            arc(
                [
                    p,
                    p.lerp(q, 0.461) - 0.014 * X,
                    q - 0.007 * Z + 0.003 * Y,
                    q + 0.013 * X,
                ],
                lambda t: 0.013 - 0.0051 * t,
                g,
                skin,
                14,
                7,
            )
            oval(q + 0.011 * X, 0.009 * X, 0.009 * Y, 0.009 * Z, skin, g, 9, 6)
            oval(
                q + 0.011 * X + 0.008 * F, 0.006 * X, 0.002 * Y, 0.008 * Z, ash, g, 9, 5
            )
        arc(
            [
                h - 0.021 * X - 0.021 * Z,
                h - 0.057 * X - 0.051 * Z,
                h - 0.067 * X - 0.11 * Z + 0.039 * F,
            ],
            lambda t: 0.019 - 0.008 * t,
            w,
            skin,
            12,
            7,
        )

# Counted strips and brass ferrules. The toothed gnomon can sweep
# independently, leaving the rod and its tilted plate in the same grip.
w = group("Toll")


def stripe(t):
    return rod + (t * 1.761 - 1.524) * Z


for j in range(19):
    arc(
        [stripe(j / 19), stripe((j + 1) / 19)], 0.025, w, bone if j % 2 else rust, 4, 12
    )
    ring(stripe(j / 19), 0.026 * X, 0.026 * Y, 0.0037, w, brass, 13, 5)
oval(stripe(0), 0.031 * X, 0.031 * Y, 0.036 * Z, brass, w)
for f in [0.874, 0.904, 0.957, 0.97, 0.981, 0.999]:
    ring(stripe(f), 0.033 * X, 0.033 * Y, 0.009, w, gilt, 18, 6)
A = X
B = axis.cross(A)
oval(dial, 0.137 * A, 0.137 * B, 0.027 * axis, brass, w, 31, 12)
for r in [0.057, 0.094, 0.137]:
    ring(dial + 0.022 * axis, r * A, r * B, 0.004, w, gilt, 31, 5)
for i in range(24):
    a = i * tau / 24
    n = A * sin(a) + B * cos(a)
    p = dial + 0.031 * axis
    arc(
        [p + (0.076 if i % 3 == 0 else 0.102) * n, p + 0.129 * n], 0.0024, w, sash, 4, 4
    )
    if i % 3 == 0:
        bead(p + 0.127 * n, 0.007, w, sun)
w = group("Gnomon")


def crescent(t):
    return dial + axis * (0.027 + 0.163 * t) + A * (0.113 * sin(t * pi * 0.831) - 0.087)


arc([dial + 0.027 * axis, dial + 0.203 * axis], 0.004, w, gilt)
for sign in sides:
    grid(
        16,
        6,
        lambda t, v: (
            crescent(t) + 0.031 * (1 - t) * sign * B + 0.113 * v * (1 - t) * A,
            w,
            (t, v),
        ),
        brass,
        sign < 0,
    )
    tube(lambda t: crescent(t) + 0.031 * (1 - t) * sign * B, 0.005, w, gilt, 14)
bead(dial + 0.203 * axis, 0.011, w, sun)

# Every root casts a shadow pointing straight down. Only the last is tall
# enough to carry the first tree's paired leaves.
for j, n in enumerate(rows):
    c = marks[j]
    w = group(n)
    for k in range(2):
        r = 0.089 + k * 0.059
        ring(c - 0.019 * Z, r * X, r * Y, 0.006, w, sun if k == 1 else ash, 29, 6)
    for i in range(12):
        a = i * tau / 12
        d = X * sin(a) + Y * cos(a)
        v = Z.cross(d)
        e = c + 0.143 * d
        arc(
            [
                c + 0.116 * Z,
                c + 0.074 * d,
                e - 0.023 * Z,
                e + 0.126 * d - 0.021 * Z + 0.027 * v,
            ],
            lambda t: 0.022 * (1.042 - t),
            w,
            ink,
            9,
            5,
        )
        arc([e - 0.022 * Z, e + 0.068 * d - 0.021 * Z], 0.005, w, sun, 4, 5)
    q = c + (0.174 + j * 0.052) * Z
    trunk = [
        c + 0.002 * Z,
        c + 0.056 * Z + 0.039 * X,
        q,
        q + 0.163 * Z - 0.051 * X,
        q + (0.277 + j * 0.127) * Z + 0.048 * X,
    ]
    arc(trunk, lambda t: 0.041 * (1.009 - t), w, ink, 21, 8)
    tube(lambda t: path(trunk, t) + 0.037 * (1 - t) * F, 0.0041, w, sun, 19, 5)
    for s in sides:
        branch = group(f"Limb.{j}.{s}")
        arm = [
            q,
            q + 0.122 * s * X + 0.139 * Z,
            q + 0.216 * s * X + 0.193 * Z,
            q + 0.317 * s * X + (0.329 + j * 0.077) * Z,
        ]
        arc(arm, lambda t: 0.031 * (1.031 - t), branch, ink, 15, 7)
        for k in range(4):
            p = path(arm, 0.316 + 0.139 * k)
            d = (
                s * 0.651 * (-1) ** k * X + 0.506 * cos(k * 2.1) * F + 0.734 * Z
            ).normalized()
            end = p + d * (0.177 + 0.046 * j)
            arc(
                [p, p.lerp(end, 0.63) + 0.047 * Z, end],
                lambda t: 0.012 * (1.014 - t),
                branch,
                ink,
                8,
                5,
            )
            for i in range(j + 1):
                a = sin(2.146 * i) * X + cos(2.146 * i) * Y
                oval(
                    end + 0.049 * a + 0.036 * Z,
                    0.013 * Z.cross(a),
                    0.007 * a - 0.008 * Z,
                    0.056 * a + 0.052 * Z,
                    sun if k % 2 else brass,
                    branch,
                    7,
                    5,
                )

mesh.finish("First tree")
counts = dict(Idle=132, Move=51, Attack=88, Hit=28, Victory=116, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    read = beat("Idle", 0.057, 0.294, 0.461, 0.806)
    trace = beat("Idle", 0.231, 0.413, 0.513, 0.741)
    count = cue(3, 13, 17, 27)
    plant = cue(13, 23, 26, 32)
    cast = cue(24, 31, 47, 63)
    sweep = cue(27, 43, 50, 61)
    clear = cue(49, 66, 71, 87)
    knock = beat("Hit", 0.007, 0.123, 0.296, 0.711)
    recoil = beat("Hit", 0.293, 0.473, 0.581, 0.927)
    ascend = beat("Victory", 0.036, 0.327, 0.719, 0.963)
    eclipse = beat("Victory", 0.171, 0.449, 0.637, 0.813)
    drop = beat("Yield", 0.061, 0.693)
    bow = beat("Yield", 0.263, 0.959)
    shift = V(
        (
            0.018 * sin(p)
            + 0.043 * walk * cos(p)
            - 0.039 * read
            - 0.107 * count
            + 0.083 * cast
            + 0.051 * sweep
            + 0.096 * knock
            - 0.071 * drop,
            0.016 * cos(p)
            + 0.081 * count
            - 0.071 * plant
            - 0.179 * cast
            + 0.083 * clear
            + 0.117 * knock
            + 0.041 * eclipse
            - 0.077 * bow,
            -0.021
            + 0.009 * sin(p)
            - 0.041 * walk
            - 0.018 * walk * cos(2 * p)
            - 0.027 * count
            - 0.106 * plant
            - 0.051 * sweep
            - 0.117 * knock
            - 0.067 * recoil
            - 0.219 * drop,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.236 * cos(phase) * Y + 0.163 * max(0, sin(phase)) ** 2 * Z)
        u, v, slide = solve(a, k, h, a + shift, goal, F + 0.253 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Flap.{s}",
            Q(
                Y,
                -s
                * (
                    0.017
                    + 0.013 * cos(p)
                    + 0.139 * walk
                    + 0.156 * plant
                    + 0.093 * cast
                    + 0.117 * knock
                    + 0.176 * drop
                ),
            )
            @ Q(X, -0.018 - 0.177 * walk * cos(phase) - 0.093 * plant - 0.186 * drop),
        )
    key(
        "Hem",
        Q(
            X,
            -0.036
            - 0.291 * walk
            - 0.101 * plant
            - 0.137 * cast
            - 0.174 * knock
            - 0.303 * drop,
        ),
    )
    key(
        "Case",
        Q(Y, 0.127 + 0.076 * cos(p) + 0.141 * walk + 0.129 * knock + 0.297 * bow)
        @ Q(
            X,
            -0.23
            + 0.117 * sin(p)
            + 0.217 * walk * cos(p)
            + 0.189 * cast
            - 0.169 * plant,
        ),
    )
    turn = Q(
        Z,
        0.052 * sin(p)
        + 0.153 * walk * cos(p)
        - 0.199 * read
        + 0.149 * count
        + 0.363 * plant
        - 0.274 * cast
        - 0.174 * sweep
        + 0.277 * knock
        - 0.174 * eclipse,
    ) @ Q(
        X,
        0.013 * cos(p)
        + 0.049 * walk
        + 0.103 * read
        - 0.079 * count
        + 0.171 * plant
        + 0.106 * cast
        - 0.173 * knock
        + 0.138 * recoil
        - 0.117 * ascend
        + 0.287 * drop,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.087 * sin(p)
            - 0.204 * walk * cos(p)
            - 0.313 * read
            - 0.251 * count
            - 0.217 * plant
            + 0.217 * cast
            + 0.229 * sweep
            - 0.123 * knock
            - 0.197 * recoil
            + 0.167 * eclipse,
        )
        @ Q(
            X,
            -0.106
            + 0.031 * cos(p)
            + 0.046 * read
            - 0.146 * count
            + 0.172 * plant
            + 0.169 * cast
            + 0.117 * clear
            + 0.172 * recoil
            - 0.249 * ascend
            + 0.243 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.027 * cos(p)
                    - 0.083 * walk
                    - 0.103 * read
                    - 0.117 * count
                    - 0.133 * plant
                    - 0.123 * cast
                    - 0.129 * knock
                    - 0.047 * ascend
                    - 0.123 * drop,
                    0.033 * sin(p)
                    + 0.086 * walk * sin(p)
                    - 0.113 * read
                    + 0.141 * count
                    - 0.077 * plant
                    + 0.195 * cast
                    - 0.091 * knock
                    + 0.127 * ascend,
                    0.019 * cos(p)
                    + 0.119 * walk
                    + 0.083 * read
                    + 0.246 * count
                    + 0.023 * plant
                    + 0.153 * cast
                    + 0.083 * clear
                    + 0.227 * knock
                    + 0.341 * ascend
                    + 0.087 * drop,
                )
            )
            rot = Q(
                Y,
                0.091
                + 0.029 * cos(p)
                + 0.169 * walk
                + 0.106 * read
                - 0.266 * count
                + 0.169 * cast
                + 0.231 * knock
                - 0.079 * ascend
                + 0.274 * drop,
            ) @ Q(
                X,
                0.057
                + 0.036 * sin(p)
                + 0.053 * walk
                + 0.461 * read
                + 0.191 * count
                - 0.036 * plant
                - 0.179 * cast
                + 0.146 * clear
                + 0.247 * knock
                - 0.077 * eclipse
                + 0.741 * drop,
            )
        else:
            goal = h + V(
                (
                    0.017 * sin(p)
                    - 0.373 * read
                    - 0.259 * trace
                    - 0.213 * count
                    + 0.223 * plant
                    - 0.289 * cast
                    - 0.117 * sweep
                    + 0.191 * knock
                    + 0.213 * ascend
                    - 0.163 * eclipse,
                    -0.083 * walk * cos(p)
                    - 0.317 * read
                    - 0.137 * trace
                    - 0.148 * count
                    + 0.129 * plant
                    - 0.343 * cast
                    - 0.193 * sweep
                    + 0.158 * knock
                    - 0.093 * recoil
                    - 0.106 * ascend
                    - 0.253 * eclipse,
                    0.019 * cos(p)
                    + 0.079 * walk
                    + 0.573 * read
                    + 0.073 * trace
                    + 0.441 * count
                    + 0.121 * plant
                    + 0.379 * cast
                    + 0.287 * sweep
                    + 0.119 * clear
                    + 0.339 * knock
                    + 0.187 * recoil
                    + 0.793 * ascend
                    + 0.169 * eclipse
                    + 0.177 * drop,
                )
            )
            rot = Q(
                Y,
                0.074 * sin(p)
                + 0.326 * read
                + 0.614 * trace
                - 0.374 * plant
                + 0.117 * cast
                + 0.219 * sweep
                + 0.523 * knock
                - 0.496 * eclipse,
            ) @ Q(
                X,
                -0.087 * cos(p)
                - 1.537 * read
                - 0.517 * trace
                - 1.663 * count
                - 0.269 * plant
                - 1.311 * cast
                - 0.417 * sweep
                + 0.164 * clear
                - 0.481 * knock
                - 2.371 * ascend
                - 0.241 * bow,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.664 * s * X + 0.274 * Y - 0.691 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        key(
            f"Index.{s}",
            Q(
                X,
                0.047 * sin(p + s)
                + (
                    0.077 * trace + 0.096 * plant + 0.093 * knock
                    if s < 0
                    else 0.139
                    + 0.739 * trace
                    + 0.323 * cast
                    + 0.361 * knock
                    - 0.241 * ascend
                    + 0.611 * drop
                ),
            ),
        )
        key(
            f"Trail.{s}",
            Q(
                Y,
                -s
                * (
                    0.048
                    + 0.039 * sin(p)
                    + 0.147 * walk
                    + 0.157 * plant
                    + 0.193 * cast
                    + 0.154 * ascend
                    + 0.163 * knock
                ),
            )
            @ Q(
                X,
                0.073 * cos(p)
                + 0.187 * walk
                + 0.142 * cast
                + 0.109 * ascend
                - 0.143 * bow,
            ),
        )
    key("Toll")
    key(
        "Gnomon",
        Q(
            axis,
            0.123 * sin(p)
            + 1.713 * read
            + 0.614 * trace
            + 1.924 * count
            - 1.076 * plant
            - 2.133 * cast
            + 0.573 * sweep
            + 0.801 * knock
            + 2.394 * ascend
            - 0.709 * drop,
        ),
    )
    for j in range(6):
        key(
            f"Ribbon.{j}",
            Q(
                X,
                (0.104 + 0.013 * j) * sin(2 * p - 0.618 * j)
                + 0.086 * cast
                - 0.096 * walk
                + 0.113 * knock
                - 0.117 * drop,
            )
            @ Q(
                Y,
                0.059 * cos(2 * p - 0.649 * j)
                - 0.109 * plant
                - 0.121 * clear
                + 0.113 * ascend,
            ),
        )

    for j, n in enumerate(rows):
        start = [31, 39, 47][j]
        growth = cue(start - 6, start, start + 3, start + 15)
        key(n, Q(Z, (0.081 + 0.129 * j) * sin(p)), -shift)
        bone = rig.pose.bones[n]
        bone.scale = (0.0002 + 0.9998 * growth,) * 3
        bone.keyframe_insert("scale", frame=round(t * counts[name]))
        for s in sides:
            key(
                f"Limb.{j}.{s}",
                Q(
                    Y,
                    -s * (0.779 - 0.796 * cue(start - 5, start, start + 3, start + 11)),
                ),
            )


bake(rig, tuple(counts.values()), pose)
