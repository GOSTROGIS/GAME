"""Gailen Fitz • Retired court prisoner. Blender 4.3 -- model.glb."""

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
    "Gailen Fitz", bpy.data.armatures.new("East light")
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
rng = random.Random(716914)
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
    hip = V((s * 0.125, 0, 1.051))
    knee = V((s * 0.161, -0.079, 0.578))
    ankle = V((s * 0.173, 0.034 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.261, 0, 1.639))
    elbow = V((s * 0.433, -0.073, 1.357 if s < 0 else 1.712))
    wrist = V((-0.471, -0.243, 0.999)) if s < 0 else V((0.347, -0.416, 1.846))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.191 * s * X, root + 0.299 * s * X - 0.414 * Z, "Root")
    grip = wrist + 0.068 * s * X + 0.014 * Z
    joint(f"Chain.{s}", grip, grip - 0.318 * Z, f"Hand.{s}")
dial = V((0, -0.226, 1.492))
joint("Pane", dial, dial + 0.133 * Z, "Chest")
c = V((0, -2.116, 0.044))
joint("East", c, c + 0.314 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


painting = (
    Path(__file__).resolve().parents[3]
    / "site/factions/glass_witnesses/gailen_fitz.png"
)
panel = mesh.front = paint(
    "Prison linen", painting if painting.is_file() else Path("gailen_fitz.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.326, 0.149, 0.081), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Snow", (0.57, 0.453, 0.307), rough=0.631)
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
fire = finish("Ember light", (1, 0.581, 0.081), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Pitch cloth", (0.024, 0.016, 0.013), rough=0.896)
wine = finish("Marsh teal", (0.017, 0.053, 0.066), rough=0.638)
warm = finish("East", (0.369, 0.769, 1), 0.017, 0.571, 2.281)
cold = finish("Dusk", (0.847, 0.147, 0.025), 0.017, 0.501, 2.281)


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
mm = 0.000564


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -119, 0.1),
    (-266, 64, -124, 56),
    (-244, 94, -117, 96),
    (-211, 129, -67, 139),
    (-172, 142, -32, 171),
    (-127, 156, -12, 191),
    (-78, 179, -4, 211),
    (-41, 186, 3, 216),
    (0, 177, 6, 217),
    (57, 171, 7, 217),
    (113, 164, 15, 213),
    (166, 145, 21, 194),
    (212, 121, 27, 161),
    (264, 68, 32, 91),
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
    s = 1 if x > 0 else -1
    f = 0.039 * x * g(x, z + 111, 93, 62)
    x = abs(x)
    f -= 41 * g(x - 111, z + 66, 58, 44) + 5 * g(x - 76, z + 57, 41, 38)
    f += 10 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 59 * g(x + s * 3, z + 44, 26, 51)
        + 48 * g(x, z + 84, 29, 26)
    )
    f -= 29 * g(x - 37, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 14 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 7 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 5.4 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 24 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    return f + 42 * g(x - 149, z + 131, 37, 51)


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


tone = np.random.default_rng(716914).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.303 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.211 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.576, 0.384, 0.258]
pix[:, :, 0] += 0.048 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(151):
    u = rng.choice([1, -1]) * rng.randrange(22, 111)
    v = rng.randrange(83, 116)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.439, 0.771)
complexion = finish("Weathered", (0.196, 0.077, 0.032), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Gailen • Old sun", width=W, height=D)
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


grid(121, 143, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.207 * Z, 0.067 * X, 0.084 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(s * (34 + 89 * u), -9 + 9 * u + 2 * v - 7 * sin(pi * u), 3.7)

    for i in range(5):
        tube(
            lambda t: facepos(
                s * (107 + 44 * t),
                i * 4 - 15 + t * (i - 2) * 17 + 2 * sin(11 * t + i),
                1.4,
            ),
            lambda t: 0.00087 * sin(pi * t) ** 0.61,
            H,
            blush,
            16,
            5,
        )
    for i in range(2):
        tube(
            lambda t: facepos(s * (48 + 47 * t + 8 * i), -87 - 85 * t - 4 * i, 1),
            lambda t: 0.001 * sin(pi * t),
            H,
            blush,
            19,
            5,
        )
    tube(
        lambda t: facepos(s * (14 + 26 * t), -101 + 5 * t + 7 * sin(pi * t), 3),
        lambda t: 0.0027 * sin(pi * t) ** 0.67,
        H,
        fold,
        19,
        7,
    )
    tube(
        lambda t: facepos(s * (39 + 18 * sin(t * pi)), -75 - 29 * t, 1),
        lambda t: 0.00142 * sin(pi * t) ** 0.59,
        H,
        blush,
        16,
        5,
    )

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0017 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00124 if k else 0.00031,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 21 + 36 * sin(i * pi / 23) + s * 3 - 0.42 * i + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.002 * (1.1 - t),
            H,
            rng.choice([ash, ash, hair]),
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
    oval(facepos(s * 31, -98, 4.1), 0.006 * X, 0.002 * F, 0.0021 * Z, fold, H)
    ear = pt(s * 183, 5, -67)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    ring(ear + s * 0.016 * X - 0.042 * Z, X * 0.013, Z * 0.019, 0.003, H, brass)


def mouth(u, v, k):
    x = 159 * (u - 0.5)
    z = (
        -146
        - 16 * (2 * u - 1) ** 2
        + 5 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((1 if k else -2) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((12 if k else -16) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (11.1 + 6.7 * sin(pi * v) - 12.9 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.105, 0.042, 0.032), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**3.2))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.369, 0.209, 0.151]) + grad * np.array(
    [-0.079, -0.106, -0.087]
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
    lambda u, v: (mouth(u, 0, 0).lerp(mouth(u, 0, 1), v) - 0.0025 * F, H, (u, v)),
    fold,
)
oval(head + 0.065 * Y + 0.043 * Z, 0.096 * X, 0.106 * Y, 0.119 * Z, ash, H, 24, 15)
for s in sides:
    for i in range(54):
        a = i * 0.038
        p = head + V(
            (s * 0.067 * sin(a), -0.037 + 0.014 * sin(i * 3), 0.154 - 0.028 * sin(a))
        )
        q = head + V(
            (
                s * (0.08 + 0.022 * sin(i)),
                0.009 + 0.034 * cos(i),
                0.154 - 0.098 * sin(a),
            )
        )
        end = head + V(
            (s * rand(0.071, 0.144), rand(0.109, 0.279), rand(-0.161, 0.013))
        )

        def lock(t):
            b = (11 + i * 0.13) * t + i * 0.714
            return (
                path([p, q, end], t)
                + 0.008 * sin(b) * X
                + 0.016 * cos(b) * Y
                + 0.023 * sin(b + 0.77) * Z
                - 0.122 * t**2 * X
            )

        tube(
            lock,
            lambda t: 0.0145 * (1.03 - t) ** 0.72 * ease(t * 11),
            H,
            ash if i % 3 else hair,
            21,
            6,
        )
        tube(
            lambda t: lock(t) + 0.009 * F + 0.006 * X,
            0.0011,
            H,
            hair if i % 3 else chalk,
            26,
            4,
        )
    for i in range(87):
        z = rand(-194, -97)
        x = rand(98, 134)
        tube(
            lambda t: facepos(s * (x - 5 * t), z - 15 * t, 4 * t),
            lambda t: 0.00097 * (1.031 - t),
            H,
            hair if i % 3 else ash,
            5,
            4,
        )
for i in range(197):
    x = rand(-78, 78)
    z = rand(-244, -198)
    arc(
        [
            facepos(x, z, -4),
            facepos(x * 0.93, z - 13, 9),
            facepos(x * 0.87, z - 19, 16) - rand(0.001, 0.007) * Z,
        ],
        lambda t: 0.00169 * (1.04 - t),
        H,
        hair if i % 3 else ash,
        7,
        4,
    )


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.296, 0.256, 0.591),
            (0.283, 0.235, 0.799),
            (0.221, 0.201, 1.051),
            (0.197, 0.171, 1.196),
            (0.208, 0.166, 1.314),
            (0.234, 0.164, 1.467),
            (0.248, 0.133, 1.632),
            (0.101, 0.107, 1.764),
        ],
        t,
    )
    r = (0.011 * sin(21 * a + 2 * t) + 0.007 * cos(19 * a + t * 5)) * (
        1 - 0.82 * t
    ) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + (z + 0.004 * sin(11 * a)) * Z


def gw(t, a):
    if t < 0.379:
        leaf = "Hem" if cos(a) > 0.516 else "Skirt." + str(1 if sin(a) > 0 else -1)
        return mix(leaf, "Root", ease((t - 0.179) / 0.203))
    return mix("Root", "Chest", ease((t - 0.381) / 0.182))


grid(
    41,
    84,
    lambda t, v: (
        gown(t, tau * v),
        gw(t, tau * v),
        uv(411 + 46 * sin(tau * v), 916 - 554 * t),
    ),
    panel,
)
grid(
    6,
    33,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.159 * Z, t), torso, (t, v)),
    blue,
)
tube(lambda v: gown(0.999, tau * v), 0.012, torso, tar, 46, 7)
for s in sides:
    arc(
        [
            head - 0.091 * Z + 0.071 * s * X,
            head - 0.177 * Z + 0.061 * F + 0.061 * s * X,
            head - 0.249 * Z + 0.079 * F + 0.019 * s * X,
        ],
        lambda t: 0.017 * sin(pi * t),
        torso,
        skin,
    )
for s in sides:

    def shroud(t, v):
        a = 0.59 + v * (pi - 0.59) + (0.21 * t + 0.139 * sin(t * 7 + 0.3 * v)) * (1 - v)
        x, y, z = profile(
            [
                (0.113, 0.112, 1.771),
                (0.322, 0.197, 1.632),
                (0.277, 0.228, 1.318),
                (0.279, 0.214, 1.079),
                (0.362, 0.313, 0.659),
                (0.49, 0.426, 0.398),
            ],
            t,
        )
        r = 0.019 * sin(23 * a + t * 4) + 0.017 * sin(13 * a + 2 * t)
        return (
            X * (s * (x + r) * sin(a) + 0.107 * t * t)
            + F * ((y + r) * cos(a) - 0.034 * t)
            + Z * (z + t**4 * (0.052 * sin(29 * a) + 0.108 * s + 0.063 * cos(11 * a)))
        )

    def lining(t):
        return mix("Chest", f"Skirt.{s}", ease((t - 0.221) / 0.478))

    grid(
        42,
        53,
        lambda t, v: (shroud(t, v), lining(t), uv(218 + 32 * v, 815 + 214 * t)),
        panel,
    )
    for j in range(4):
        tube(
            lambda t: shroud(t, 0.009 * j + 0.009 * sin(16 * t)),
            lambda t: (0.007 + 0.003 * sin(44 * t)) * ease((1 - t) * 21),
            lining,
            cedar if j != 2 else reed,
            48,
            5,
        )
    for j in range(17):
        a = rand(0.051, 0.941)
        p = shroud(a, 0)
        q = rand(0.023, 0.121)
        arc(
            [p, p + 0.034 * s * X - 0.043 * Z, p + q * s * X - 0.079 * Z + 0.029 * Y],
            lambda t: 0.004 * (1 - t),
            lining(a),
            cedar,
            8,
            5,
        )
    arc(
        [
            head + 0.074 * s * X - 0.153 * Z,
            gown(0.837, 0.531 * s, 0.029),
            dial + 0.061 * s * X + 0.066 * Z,
        ],
        0.005,
        torso,
        tar,
    )
    ring(dial + 0.061 * s * X + 0.066 * Z, 0.013 * Y, 0.016 * Z, 0.004, torso, brass)
pane = group("Pane")
glaze = finish("Window", (0.467, 0.643, 0.693), 0.18, 0.143)
glaze.use_nodes = True
bs = glaze.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.467, 0.643, 0.693, 1)
bs.inputs["Metallic"].default_value = 0.18
bs.inputs["Roughness"].default_value = 0.143
bs.inputs["Alpha"].default_value = 0.236
glaze.surface_render_method = "BLENDED"
for j in range(4):
    f = Q(Y, j * pi / 2)
    p = dial + f @ (-0.063 * X + 0.081 * Z)
    q = dial + f @ (0.063 * X + 0.081 * Z)
    r = dial + f @ (0.081 * X + 0.063 * Z)
    arc([p, q], 0.004, pane, iron, 7, 7)
    arc([q, r], 0.005, pane, pearl, 5, 6)
    grid(4, 3, lambda t, v: (dial.lerp(p.lerp(q, t), v), pane, (t, v)), glaze)
    grid(4, 3, lambda t, v: (dial.lerp(q.lerp(r, t), v), pane, (t, v)), glaze)
    arc([dial.lerp(p, 0.949), dial.lerp(q, 0.949)], 0.0012, pane, glass, 6, 5)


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
        [0.111, 0.117, 0.113, 0.097, 0.092, 0.076, 0.072, 0.051, 0.044],
        lambda u, v: uv(391 + 37 * sin(tau * v), 892 + 162 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(267 + 18 * sin(tau * v), 1131 - u * 91)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.087 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (422, 1387))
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
        [0.084, 0.082, 0.079, 0.076, 0.069, 0.071, 0.064, 0.053, 0.036],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.089 * X, 0.088 * Y, 0.087 * Z, group(upper), (388, 295))
    grid(
        22,
        29,
        lambda t, v: (
            sleeve(t * 0.613, v).lerp(path([a, k, h], t * 0.613), -0.232),
            sw(t * 0.613),
            uv(237 + 14 * cos(v * tau), 556 + 77 * t),
        ),
        panel,
    )
    for j in range(4):
        u = 0.473 + 0.039 * j
        tube(lambda v: sleeve(u + 0.023 * sin(21 * v), v), 0.027, sw(u), plum, 39, 7)
    w = group(f"Hand.{s}")
    u = (h - k).normalized()
    d = u.cross(Y).normalized()
    e = u.cross(d)
    oval(h, 0.067 * d, 0.066 * e, 0.038 * u, charcoal, w, 24, 13)
    for i in [-1, 1]:
        ring(h + 0.028 * i * u, 0.063 * d, 0.062 * e, 0.005, w, silver)
    for j in range(11):
        bead(
            h + 0.066 * (cos(tau * j / 11) * d + sin(tau * j / 11) * e), 0.007, w, brass
        )
    cw = group(f"Chain.{s}")
    p = h + 0.068 * s * X + 0.014 * Z
    for j in range(5):
        d = Y if j % 2 else X
        q = p - j * 0.061 * Z
        tube(
            lambda t: q + 0.024 * cos(t * tau) * d + 0.043 * sin(t * tau) * Z,
            0.009,
            cw,
            charcoal,
            19,
            7,
        )
    if s > 0:
        c = h + 0.056 * Z
        oval(c, 0.057 * X, 0.034 * Y, 0.081 * Z, skin, w, 24, 15)
        for j in range(4):
            x = (j - 1.5) * 0.024
            p = c + x * X + 0.049 * Z
            vv = x * 0.94 * X + [0.112, 0.127, 0.111, 0.087][j] * Z
            arc(
                [
                    p,
                    p + 0.39 * vv + 0.013 * F,
                    p + 0.68 * vv + 0.018 * F,
                    p + vv + 0.031 * F,
                ],
                lambda t: 0.014 - 0.004 * t,
                w,
                skin,
                14,
                7,
            )
            bead(p + vv + 0.031 * F, 0.01, w, skin)
            for t in [0.39, 0.68]:
                arc(
                    [
                        p + t * vv + 0.026 * F - 0.007 * X,
                        p + t * vv + 0.027 * F + 0.007 * X,
                    ],
                    0.0008,
                    w,
                    blush,
                    4,
                    4,
                )
        arc(
            [
                h,
                c - 0.039 * X + 0.023 * F,
                c - 0.074 * X + 0.049 * F,
                c - 0.11 * X + 0.051 * F + 0.017 * Z,
            ],
            lambda t: 0.025 - 0.012 * t,
            w,
            skin,
        )
        for i in range(3):
            tube(
                lambda t: c
                + (0.083 * t - 0.042) * X
                + 0.033 * sin(pi * t) ** 0.37 * F
                + (0.021 * i - 0.013 - 0.012 * sin(pi * t)) * Z,
                0.0008,
                w,
                blush,
                18,
                4,
            )
    else:
        c = h - 0.079 * Z
        oval(c, 0.046 * X, 0.038 * Y, 0.071 * Z, skin, w, 18, 13)
        for j in range(4):
            p = c + (j - 1.5) * 0.024 * Y - 0.014 * Z
            arc(
                [
                    p - 0.039 * X,
                    p - 0.029 * X - 0.052 * Z,
                    p + 0.012 * X - 0.061 * Z,
                    p + 0.032 * X - 0.026 * Z,
                ],
                0.015,
                w,
                skin,
            )
        arc(
            [h, c + 0.019 * X + 0.046 * F, c + 0.047 * X + 0.039 * F - 0.033 * Z],
            0.019,
            w,
            skin,
        )

m = group("East")
p = V((0, -2.116, 0.044))
ring(p, 0.597 * X, 0.597 * Y, 0.006, m, cold, 59, 6)
for j in range(13):
    a = tau * j / 13
    d = cos(a) * X + sin(a) * Y
    q = p + 0.47 * d
    l = rand(0.32, 1.334)
    arc([p, q - 0.126 * d + 0.061 * Y, q], 0.009, m, cold)
    for s in sides:
        r = q + s * 0.093 * (cos(a) * Y - sin(a) * X)
        grid(
            6,
            4,
            lambda t, v: (
                r.lerp(q, t).lerp(q + l * Z - 0.136 * d + 0.069 * X, v),
                m,
                (t, v),
            ),
            warm if j % 3 == 0 else glass,
        )

mesh.finish("East light")
counts = dict(Idle=131, Move=63, Attack=104, Hit=29, Victory=127, Yield=94)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 104, b / 104, c / 104, d / 104)

    walk = float(name == "Move")
    trace = beat("Idle", 0.071, 0.238, 0.304, 0.637)
    press = beat("Idle", 0.329, 0.627, 0.712, 0.933)
    listen = cue(1, 13, 16, 27)
    rise = cue(12, 24, 27, 37)
    draw = cue(27, 51, 55, 73)
    close = cue(54, 63, 67, 81)
    stagger = cue(65, 78, 82, 102)
    knock = beat("Hit", 0.009, 0.193, 0.243, 0.689)
    catch = beat("Hit", 0.202, 0.419, 0.516, 0.951)
    recognise = beat("Victory", 0.037, 0.279, 0.683, 0.968)
    lift = beat("Victory", 0.261, 0.539, 0.67, 0.867)
    grieve = beat("Yield", 0.049, 0.601)
    fall = beat("Yield", 0.294, 0.953)
    shift = V(
        (
            0.017 * sin(p)
            + 0.047 * walk * cos(p)
            - 0.035 * trace
            + 0.055 * listen
            - 0.016 * rise
            - 0.102 * draw
            + 0.059 * close
            + 0.07 * knock
            - 0.069 * fall,
            0.011 * cos(p)
            + 0.049 * listen
            + 0.059 * rise
            - 0.231 * draw
            - 0.131 * close
            + 0.073 * stagger
            + 0.116 * knock
            - 0.077 * fall,
            -0.019
            + 0.009 * sin(p)
            - 0.033 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.018 * listen
            - 0.057 * draw
            - 0.041 * close
            - 0.079 * knock
            - 0.033 * catch
            - 0.053 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.135 * cos(phase) * Y + 0.144 * max(0, sin(phase)) ** 2 * Z)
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
                    0.024
                    + 0.016 * sin(p)
                    + 0.107 * walk
                    + 0.111 * listen
                    + 0.097 * close
                    + 0.086 * knock
                    + 0.077 * grieve
                ),
            )
            @ Q(X, -0.027 - 0.149 * walk * cos(phase) - 0.063 * draw - 0.116 * grieve),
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
        0.029 * sin(p)
        + 0.133 * walk * cos(p)
        + 0.143 * trace
        - 0.149 * press
        - 0.296 * listen
        - 0.407 * rise
        + -0.19 * draw
        - 0.231 * close
        + 0.127 * stagger
        - 0.323 * knock
        + 0.21 * recognise
        - 0.137 * grieve,
    ) @ Q(
        X,
        0.014 * cos(p)
        + 0.089 * walk
        + 0.067 * trace
        + 0.093 * listen
        - 0.126 * rise
        + 0.19 * draw
        + 0.159 * close
        - 0.194 * knock
        + 0.167 * catch
        - 0.107 * recognise
        + 0.261 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.243
            + 0.053 * cos(p)
            - 0.119 * walk * cos(p)
            - 0.216 * trace
            + 0.316 * press
            - 0.131 * listen
            + 0.307 * rise
            - 0.319 * draw
            + 0.197 * close
            + 0.413 * knock
            - 0.25 * recognise
            + 0.37 * lift
            - 0.173 * fall,
        )
        @ Q(
            X,
            -0.174
            + 0.035 * sin(p)
            + 0.129 * trace
            + 0.189 * press
            + 0.174 * listen
            - 0.029 * rise
            + 0.031 * draw
            - 0.068 * close
            + 0.137 * stagger
            + 0.203 * catch
            - 0.094 * recognise
            - 0.196 * lift
            + 0.289 * fall,
        )
        @ Q(
            Y,
            -0.074
            + 0.063 * sin(p)
            - 0.101 * trace
            + 0.204 * press
            + 0.161 * listen
            + 0.204 * draw
            - 0.173 * close
            - 0.209 * knock
            - 0.219 * recognise
            + 0.197 * fall,
        ),
    )
    key(
        "Pane",
        Q(X, 0.015 + 0.047 * sin(p) + 0.227 * draw + 0.347 * close + 0.081 * catch),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s > 0:
            goal = h + V(
                (
                    0.051 * cos(p)
                    - 0.179 * trace
                    + 0.13 * press
                    - 0.211 * listen
                    + 0.141 * rise
                    - 0.173 * draw
                    + 0.18 * close
                    + 0.152 * knock
                    - 0.146 * recognise
                    + 0.164 * lift
                    + 0.129 * fall,
                    -0.084 * walk * cos(p)
                    + 0.061 * trace
                    + 0.124 * rise
                    - 0.265 * draw
                    - 0.111 * close
                    + 0.137 * knock
                    + 0.051 * fall,
                    0.029 * sin(p)
                    - 0.138 * walk
                    + 0.029 * trace
                    - 0.19 * listen
                    + 0.22 * rise
                    - 0.242 * draw
                    - 0.352 * close
                    + 0.11 * knock
                    + 0.109 * recognise
                    + 0.114 * lift
                    - 0.591 * grieve,
                )
            )
            rot = Q(
                Z, 0.137 * sin(p) - 0.526 * rise + 0.271 * draw - 0.229 * knock
            ) @ Q(
                Y,
                -0.366
                + 0.114 * cos(p)
                - 0.424 * trace
                + 0.516 * press
                + 0.281 * walk
                - 0.923 * listen
                + 0.424 * rise
                + 0.166 * draw
                + 0.873 * close
                - 0.78 * catch
                + 0.271 * recognise
                + 0.914 * fall,
            )
        else:
            goal = h + V(
                (
                    -0.047 * walk
                    + 0.137 * press
                    + 0.067 * listen
                    - 0.121 * rise
                    + 0.285 * draw
                    - 0.146 * close
                    - 0.101 * knock
                    + 0.142 * recognise
                    + 0.137 * lift
                    - 0.038 * fall,
                    0.166 * walk * cos(p)
                    - 0.164 * press
                    - 0.192 * listen
                    + 0.141 * rise
                    - 0.274 * draw
                    - 0.035 * close
                    + 0.077 * knock
                    - 0.252 * recognise
                    - 0.081 * lift
                    + 0.027 * grieve,
                    0.041 * cos(p)
                    + 0.119 * walk
                    + 0.026 * trace
                    + 0.384 * press
                    + 0.466 * listen
                    + 0.029 * rise
                    + 0.681 * draw
                    + 0.181 * close
                    + 0.167 * stagger
                    + 0.139 * knock
                    + 0.481 * recognise
                    + 0.414 * lift
                    + 0.066 * grieve,
                )
            )
            rot = Q(
                Y, 0.119 * sin(p) + 0.583 * press - 0.173 * knock - 0.439 * draw
            ) @ Q(
                X,
                -0.171
                + 0.079 * cos(p)
                - 0.188 * walk
                - 0.911 * listen
                - 1.441 * draw
                - 1.072 * recognise
                + 0.127 * fall,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.721 * s * X + 0.197 * Y - 0.79 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        swing = Q(
            Y,
            -s
            * (
                0.186
                + 0.101 * cos(p)
                + 0.297 * walk
                + 0.27 * rise
                + 0.424 * close
                + 0.274 * knock
                + 0.189 * recognise
            ),
        ) @ Q(
            X,
            0.067 * sin(3 * p)
            + 0.432 * walk * cos(p)
            + 0.336 * trace
            - 0.381 * listen
            + 0.611 * rise
            - 0.293 * draw
            + 0.473 * close
            - 0.531 * knock
            + 0.275 * lift,
        )
        key(f"Chain.{s}", rot.inverted() @ swing)
    key("East", Q(), -shift)
    b = rig.pose.bones["East"]
    b.scale = (0.0002 + 0.9998 * cue(46, 54, 58, 73),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
