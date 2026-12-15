"""Cantor Spite • Wedding singer. Blender 4.3 -- model.glb."""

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
    "Cantor Spite", bpy.data.armatures.new("The refrain")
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
rng = random.Random(919190)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 2.136))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.227, 0, 1.063))
    knee = V((s * 0.263, -0.049, 0.578))
    ankle = V((s * 0.319, 0.007 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.409, 0, 1.709))
    elbow = V((s * 0.696, -0.027, 1.418))
    wrist = V((-0.769, -0.407, 1.756)) if s < 0 else V((0.761, -0.377, 1.577))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.247 * s * X, root + 0.498 * s * X - 0.626 * Z, "Root")
    t = wrist + 0.091 * F + 0.013 * Z
    joint("Baton" if s > 0 else "Glass", t, t + 0.107 * Z, f"Hand.{s}")
    q = V((s * 0.377, 0.031, 1.723))
    joint(f"Cord.{s}", q, q - 0.471 * Z, "Chest")
for j, x in enumerate([-0.416, 0.416, 0]):
    p = V((x, -2.173, 0.046))
    joint(f"Vow.{j}", p, p + 0.313 * Z, "Root")
jaw = head - 0.107 * Z + 0.131 * F
joint("Chins", jaw, jaw - 0.267 * Z, "Head")
joint("Banns", V((0, -0.433, 1.318)), V((0, -0.501, 1.126)), "Chest")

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
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/cantor_spite.png"
)
panel = mesh.front = paint(
    "Wedding mass", painting if painting.is_file() else Path("cantor_spite.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.389, 0.226, 0.243), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sloe", (0.013, 0.009, 0.012), rough=0.631)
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
nail = finish("Shell", (0.117, 0.039, 0.016), rough=0.611)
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
plum = finish("Oxblood", (0.127, 0.006, 0.014), rough=0.896)
wine = finish("Pomegranate", (0.219, 0.014, 0.027), rough=0.638)
warm = finish("First promise", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Second promise", (0.921, 0.019, 0.003), 0.017, 0.501, 2.281)
bright = finish("Unblemished", (0.817, 0.796, 0.714), 0.819, 0.174, 0.229)
horn = finish("Ram", (0.031, 0.017, 0.014), 0.116, 0.311)
copper = finish("Winding copper", (0.469, 0.129, 0.048), 0.713, 0.281)
blood = finish("Made wine", (0.266, 0.004, 0.009), 0.031, 0.317)
black = finish("Burnt hymn", (0.007, 0.001, 0.002), rough=0.914)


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
mm = 0.000739


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -119, 0.1),
    (-266, 127, -129, 56),
    (-244, 161, -119, 96),
    (-211, 186, -62, 139),
    (-172, 211, -31, 171),
    (-127, 214, -12, 191),
    (-78, 179, -4, 211),
    (-41, 203, 3, 216),
    (0, 192, 6, 217),
    (57, 183, 7, 217),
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
    f -= 46 * g(x - 111, z + 66, 58, 44) + 13 * g(x - 76, z + 57, 41, 38)
    f += 19 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 49 * g(x + s * 3, z + 44, 26, 51)
        + 48 * g(x, z + 66, 41, 26)
    )
    f -= 47 * g(x - 48, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 5 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 9 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 5.1 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 41 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    f -= 17 * g(x - 116, z + 129, 59, 56)
    f += 8 * g(x - 54 + (z + 108) * 0.613, z + 161, 7, 49)
    return f + -21 * g(x - 149, z + 131, 37, 51)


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


tone = np.random.default_rng(961184).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.509 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.288 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.684, 0.501, 0.526]
pix[:, :, 0] += 0.062 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Smoked gums", (0.399, 0.218, 0.249), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Cantor • Hunger", width=W, height=D)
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
oval(head - 0.207 * Z, 0.073 * X, 0.084 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(t, v):
        return facepos(
            s * (43 + 86 * t), -13 + 24 * t + (v - 0.5) * 28 * sin(pi * t) ** 0.76, 12
        )

    grid(
        16,
        26,
        lambda t, v: (
            facepos(
                s * (37 + 109 * t),
                -13 + 24 * t + (v - 0.5) * 55 * sin(pi * t) ** 0.65,
                3.2,
            ),
            H,
            (t, v),
        ),
        fold,
    )
    grid(11, 24, lambda t, v: (aperture(t, v), H, (t, v)), warm)
    oval(
        aperture(0.513, 0.544) + 0.001 * F,
        0.0023 * X,
        0.002 * Y,
        0.008 * Z,
        horn,
        H,
        11,
        6,
    )
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (47 + 84 * t), -34 - j * 9 + 19 * t - 9 * sin(pi * t), 3
            ),
            lambda t: 0.0013 * sin(pi * t),
            H,
            blush,
        )
    tube(
        lambda t: facepos(s * (11 + 43 * t), -93 + 17 * sin(pi * t), 9),
        lambda t: 0.005 * sin(pi * t) ** 0.71,
        H,
        black,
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
        z = 47 + 22 * sin(i * pi / 23) + s * 2 - 0.78 * i + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.002 * (1.1 - t),
            H,
            rng.choice([hair, hair, fold]),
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


# The mouth opens into a dark vault with the lower lip riding the wired chins.
def vault(t, v):
    return (2 * t - 1) * 113, -148 + 36 * (2 * t - 1) ** 2 + (v - 0.5) * 87 * sin(
        pi * t
    ) ** 0.53


grid(23, 61, lambda t, v: (facepos(*vault(t, v), 12), H, (t, v)), black)
jawbone = group("Chins")
for s in sides:
    w = jawbone if s < 0 else H
    tube(
        lambda t: facepos(*vault(t, (s + 1) / 2), 19),
        lambda t: 0.0074 * sin(pi * t) ** 0.46,
        w,
        blood,
        53,
        9,
    )
    for j in range(11):
        t = 0.087 + 0.826 * j / 10
        x, z = vault(t, 0.5 + 0.396 * s)
        q = facepos(x, z, 17)
        arc(
            [q, q - rand(0.007, 0.021) * s * Z],
            lambda u: 0.0051 * (1.04 - u) ** 0.67,
            w,
            scour,
            7,
            7,
        )
oval(facepos(0, -173, 21), 0.037 * X, 0.006 * Y, 0.007 * Z, blood, jawbone, 23, 10)
for i in range(3):
    p = head - (0.194 + 0.069 * i) * Z + (0.036 + 0.019 * i) * F
    rx = 0.201 - i * 0.008
    ry = 0.169 + 0.008 * i
    oval(p, rx * X, ry * Y, 0.089 * Z, skin, jawbone, 39, 22)

    def wire(t):
        a = t * tau
        return (
            p
            + rx * sin(a) * X
            + ry * cos(a) * F
            + (0.021 * sin(a * 3 + i * 2) + 0.007) * Z
        )

    tube(wire, 0.0051, jawbone, copper, 63, 8)
    bead(wire(0.204), 0.009, jawbone, copper)
for s in sides:
    for j in range(2):
        p = head + 0.107 * s * X + (0.076 - 0.123 * j) * Z
        reach = 0.24 - 0.047 * j

        def ram(t):
            return (
                p
                + reach * (sin(t * 1.836) + 0.019 * t) * s * X
                + (0.148 - 0.057 * j) * sin(4.24 * t) * Z
                + 0.036 * t * Y
                + 0.083 * sin(t * tau) * F
            )

        tube(
            ram,
            lambda t: (0.066 - 0.013 * j)
            * (1 - t) ** 0.73
            * (1 + 0.046 * sin(t * 175)),
            H,
            horn,
            97,
            13,
        )
        for i in range(19):
            a = 0.077 + i * 0.043
            arc(
                [ram(a), ram(a + 0.016)],
                (0.068 - 0.013 * j) * (1 - a) ** 0.73,
                H,
                horn if i < 15 else brass,
                3,
                11,
            )
        tube(
            lambda t: ram(0.853 + 0.147 * t),
            lambda t: 0.014 * (1.011 - t),
            H,
            gilt,
            15,
            9,
        )
# Downward points over his crown. Nine church coals.
p = head + 0.171 * Y + 0.164 * Z


def halo(a):
    return p + 0.439 * sin(a) * X + 0.227 * cos(a) * Z


tube(lambda t: halo(t * tau), 0.029, H, charcoal, 81, 9)
for k in [-1, 1]:
    tube(lambda t: halo(t * tau) + k * 0.027 * Z, 0.006, H, copper, 81, 7)
for i in range(9):
    a = (i - 4) * 0.393
    q = halo(a)
    ring(q + 0.024 * F, 0.028 * X, 0.029 * Z, 0.005, H, brass, 17, 6)
    bead(q + 0.031 * F, 0.021, H, cold)
    arc(
        [q, q - (0.079 + 0.049 * cos(3 * a)) * Z],
        lambda t: 0.019 * (1.01 - t),
        H,
        charcoal,
        9,
        8,
    )


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.637, 0.483, 0.313),
            (0.638, 0.481, 0.527),
            (0.606, 0.476, 0.831),
            (0.591, 0.478, 1.089),
            (0.519, 0.439, 1.318),
            (0.501, 0.394, 1.567),
            (0.431, 0.308, 1.734),
            (0.206, 0.219, 1.878),
        ],
        t,
    )
    r = (0.011 * sin(21 * a + 2 * t) + 0.007 * cos(19 * a + t * 5)) * (
        1 - 0.82 * t
    ) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + (z + 0.004 * sin(11 * a)) * Z


def gw(t, a):
    if t < 0.427:
        leaf = "Hem" if cos(a) > 0.516 else "Skirt." + str(1 if sin(a) > 0 else -1)
        return mix(leaf, "Root", ease((t - 0.179) / 0.236))
    return mix("Root", "Chest", ease((t - 0.451) / 0.182))


grid(
    41,
    84,
    lambda t, v: (
        gown(t, tau * v),
        gw(t, tau * v),
        uv(417 + 56 * sin(tau * v), 891 - 396 * t),
    ),
    panel,
)
grid(
    6,
    33,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.159 * Z, t), torso, (t, v)),
    blue,
)
tube(lambda v: gown(0.999, tau * v), 0.014, torso, linen, 46, 7)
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


def stole(t, v):
    a = (v - 0.5) * 0.494
    u = 0.079 + 0.693 * t + 0.034 * abs(v - 0.5)
    return gown(u, a, 0.036), gw(u, a)


grid(43, 23, lambda t, v: (*stole(t, v), uv(523 + 151 * v, 1218 - 406 * t)), panel)
for j in range(31):
    p, w = stole(0, j / 30)
    arc([p, p + 0.019 * F - 0.081 * Z], 0.004, w, gilt)
for s in sides:
    tube(
        lambda t: stole(t, (s + 1) / 2)[0],
        0.008,
        lambda t: stole(t, (s + 1) / 2)[1],
        gilt,
        34,
        6,
    )
    for j in range(3):
        u = 0.159 + 0.267 * j
        tube(
            lambda t: gown(u + 0.024 * sin(tau * t * 4), tau * t, 0.011),
            0.009,
            gw(u, 0),
            brass,
            69,
            6,
        )
    for j in range(18):
        t = j / 17
        p = gown(0.863 - 0.296 * t, s * (1 - t) * 1.171, 0.049)
        ring(
            p, 0.018 * X + 0.013 * (-1) ** j * Y, 0.026 * Z, 0.006, torso, brass, 12, 6
        )
    ring(
        V((0.053 * s, -0.499, 1.241 + 0.029 * s)),
        0.083 * X,
        0.079 * Z,
        0.013,
        group("Banns"),
        gilt,
        26,
        8,
    )
    for j in range(3):

        def cord(t, v):
            return (
                V(
                    (
                        s * (0.373 + 0.32 * t + 0.059 * sin(9 * t + j)),
                        0.069 - 0.323 * sin(pi * t),
                        1.687 - (1.213 + 0.067 * j) * t,
                    )
                )
                + (0.017 + 0.011 * j) * (v - 0.5) * X
                + 0.036 * t * cos(19 * t + j) * F
            )

        grid(
            29,
            5,
            lambda t, v: (cord(t, v), group(f"Cord.{s}"), (t, v)),
            wine if j % 2 else horn,
        )
    if s < 0:
        continue
    for j in range(3):
        tube(
            lambda v: gown(
                0.918 + 0.019 * j, tau * v, 0.018 + 0.014 * sin(41 * tau * v)
            ),
            0.018,
            torso,
            scour,
            117,
            6,
        )
for i in range(43):
    p = V((rand(0.29, 0.431), rand(-0.236, 0.149), rand(1.694, 1.814)))
    d = V((rand(0.141, 0.309), rand(-0.126, 0.071), rand(-0.26, 0.151)))

    def feather(t, v):
        e = sin(t * pi) ** 0.58 * (v - 0.5)
        return p + t * d + (0.073 * e + 0.07 * sin(pi * t)) * Z + 0.049 * e * F

    grid(14, 4, lambda t, v: (feather(t, v), torso, (t, v)), hair)
    tube(lambda t: feather(t, 0.5), 0.0027, torso, horn, 13, 4)
bead(V((0.327, -0.251, 1.756)), 0.046, torso, brass)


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
        [0.141, 0.151, 0.136, 0.123, 0.112, 0.097, 0.078, 0.069, 0.059],
        lambda u, v: uv(446 + 26 * sin(tau * v), 1176 + 118 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), tar, 32)
    for i in [0.712, 0.877]:
        ring(leg(i, 0.5), X * 0.021, Z * 0.013, 0.004, lw(i), brass, 16, 5)

    oval(h + 0.021 * Y + 0.027 * Z, 0.081 * X, 0.088 * Y, 0.119 * Z, skin, shoe, 21, 11)
    for k in sides:

        def hoof(t, v):
            return (
                h
                + (0.056 * k + 0.046 * cos(tau * v)) * (1 - 0.449 * t) * X
                + (0.081 * sin(tau * v) + 0.124 - 0.106 * t) * F
                + (-0.111 + 0.166 * t) * Z
            )

        grid(13, 27, lambda t, v: (hoof(t, v), shoe, (t, v)), horn)
        grid(
            1,
            27,
            lambda t, v: (
                hoof(0, v).lerp(h + 0.056 * k * X + 0.124 * F - 0.111 * Z, t),
                shoe,
                (t, v),
            ),
            horn,
        )
        tube(lambda v: hoof(0.631, v), 0.004, shoe, brass, 21, 5)

    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.171, 0.178, 0.184, 0.192, 0.169, 0.152, 0.139, 0.104, 0.076],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.138 * X, 0.137 * Y, 0.121 * Z, group(upper), (419, 534))
    for i in range(8):
        t = 0.217 + 0.093 * i
        tube(lambda v: sleeve(t, v), 0.019, sw(t), brass if i % 3 == 0 else plum, 38, 7)
    w = group(f"Hand.{s}")
    c = h + 0.091 * F + 0.013 * Z
    oval(h + 0.029 * F, 0.064 * X, 0.071 * Y, 0.076 * Z, skin, w, 19, 11)
    if s < 0:
        for i in range(4):
            p = c + 0.031 * (i - 1.5) * X
            arc(
                [
                    p + 0.043 * Y + 0.021 * Z,
                    p + 0.042 * Z,
                    p + 0.036 * F + 0.021 * Z,
                    p + 0.039 * F - 0.027 * Z,
                    p - 0.032 * Z,
                ],
                lambda t: 0.018 - 0.004 * t,
                w,
                skin,
            )
            bead(p + 0.046 * F - 0.009 * Z, 0.011, w, nail)
        arc(
            [h + 0.051 * X, c + 0.069 * X + 0.011 * Z, c + 0.039 * X + 0.041 * F],
            0.021,
            w,
            skin,
        )
        ring(c + 0.003 * F + 0.047 * Z, 0.017 * X, 0.017 * Z, 0.007, w, brass)
        bw = group("Glass")
        ring(c - 0.071 * Z, 0.079 * X, 0.083 * Z, 0.011, bw, gilt)
        mid = c - 0.442 * Z
        ring(c - 0.161 * Z, 0.019 * X, 0.024 * Z, 0.007, bw, brass)
        for side in sides:
            p = mid + 0.231 * side * Z
            oval(p, 0.137 * X, 0.137 * Y, 0.033 * Z, brass, bw, 27, 12)
            ring(p, 0.138 * X, 0.138 * Y, 0.008, bw, gilt, 31, 6)

            def cone(t, v):
                return (
                    mid
                    + (0.011 + 0.084 * sin(0.594 * pi * t))
                    * (sin(tau * v) * X + cos(tau * v) * Y)
                    + 0.211 * t * side * Z
                )

            grid(
                18,
                26,
                lambda t, v: (cone(t, v), bw, (t, v)),
                warm if side < 0 else cold,
            )
            for j in range(7):
                tube(lambda t: cone(t, j / 7), 0.0037, bw, brass, 18, 5)
        for j in range(5):
            d = cos(tau * j / 5) * X + sin(tau * j / 5) * Y
            arc(
                [mid + 0.126 * d - 0.231 * Z, mid + 0.126 * d + 0.231 * Z],
                0.009,
                bw,
                brass,
            )
            bead(mid + 0.126 * d, 0.014, bw, gilt)
    else:
        for i in range(4):
            p = c + 0.027 * (i - 1.5) * Z
            arc(
                [
                    p + 0.051 * X + 0.036 * Y,
                    p + 0.064 * X,
                    p + 0.041 * X + 0.032 * F,
                    p + 0.036 * F,
                    p - 0.031 * X + 0.021 * F,
                ],
                lambda t: 0.018 - 0.004 * t,
                w,
                skin,
            )
            bead(p + 0.043 * F, 0.011, w, nail)
        arc(
            [h - 0.036 * X, c - 0.052 * X + 0.033 * Z, c + 0.019 * F + 0.046 * Z],
            0.021,
            w,
            skin,
        )
        bw = group("Baton")
        arc([c - 0.101 * Z, c + 0.284 * Z], lambda t: 0.017 - 0.006 * t, bw, linen)
        for k in sides:
            bead(c + 0.284 * Z + 0.009 * k * X, 0.013, bw, linen)

for j, x in enumerate([-0.416, 0.416, 0]):
    w = group(f"Vow.{j}")
    p = V((x, -2.173, 0.046))
    ring(p, 0.581 * X, 0.581 * Y, 0.009, w, cold, 51, 6)
    for s in sides:
        q = p + 0.144 * s * X + 0.427 * Z
        ring(q, 0.311 * X + 0.091 * s * Y, 0.309 * Z, 0.027, w, warm, 43, 8)
        for i in range(11):
            a = i * tau / 11
            bead(q + 0.311 * (sin(a) * X + cos(a) * Z), 0.021, w, cold)

mesh.finish("The refrain")
counts = dict(Idle=152, Move=68, Attack=112, Hit=39, Victory=126, Yield=109)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 112, b / 112, c / 112, d / 112)

    walk = float(name == "Move")
    trace = beat("Idle", 0.071, 0.238, 0.304, 0.637)
    press = beat("Idle", 0.329, 0.627, 0.712, 0.933)
    listen = cue(2, 14, 21, 33)
    rise = cue(12, 26, 29, 38)
    draw = cue(31, 39, 42, 51)
    close = cue(46, 54, 57, 67)
    stagger = cue(72, 85, 92, 110)
    ring = cue(61, 69, 74, 91)
    toll = draw + close + ring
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
            + 0.094 * listen
            - 0.061 * rise
            - 0.067 * draw
            + 0.083 * close
            + 0.07 * knock
            - 0.069 * fall,
            0.011 * cos(p)
            + 0.049 * listen
            + 0.059 * rise
            - 0.231 * draw
            - 0.043 * close
            - 0.073 * ring
            + 0.073 * stagger
            + 0.116 * knock
            - 0.077 * fall,
            -0.019
            + 0.009 * sin(p)
            - 0.033 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.037 * listen
            - 0.044 * draw
            - 0.043 * close
            - 0.073 * ring
            - 0.079 * knock
            - 0.033 * catch
            - 0.088 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.142 * cos(phase) * Y + 0.116 * max(0, sin(phase)) ** 2 * Z)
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
        + -0.197 * draw
        + 0.259 * close
        - 0.041 * ring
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
        + 0.082 * draw
        + 0.081 * close
        + 0.129 * ring
        - 0.194 * knock
        + 0.167 * catch
        - 0.107 * recognise
        + 0.213 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.044 * cos(p)
            - 0.119 * walk * cos(p)
            - 0.251 * trace
            + 0.269 * press
            - 0.131 * listen
            + 0.307 * rise
            - 0.179 * draw
            + 0.228 * close
            + 0.413 * knock
            - 0.25 * recognise
            + 0.37 * lift
            - 0.173 * fall,
        )
        @ Q(
            X,
            -0.219
            + 0.051 * sin(p)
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
            + 0.212 * fall,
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
        "Chins",
        Q(
            X,
            0.034 * sin(4 * p)
            + 0.097 * trace
            + 0.074 * press
            + 0.156 * toll
            + 0.061 * knock
            + 0.171 * recognise
            - 0.031 * fall,
        ),
        (0.004 * cos(3 * p) - 0.019 * toll - 0.011 * recognise) * Z,
    )
    key(
        "Banns",
        Q(
            X,
            0.176
            + 0.053 * cos(2 * p)
            + 0.146 * walk
            + 0.103 * toll
            + 0.17 * knock
            + 0.136 * fall,
        )
        @ Q(Y, 0.063 * sin(p) + 0.117 * draw - 0.167 * close + 0.231 * knock),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s > 0:
            goal = h + V(
                (
                    0.033 * cos(p)
                    + 0.071 * walk
                    - 0.121 * trace
                    - 0.116 * press
                    - 0.143 * listen
                    + 0.123 * rise
                    - 0.491 * draw
                    + 0.207 * close
                    - 0.268 * ring
                    + 0.097 * knock
                    - 0.163 * recognise
                    + 0.146 * lift
                    - 0.113 * fall,
                    -0.121 * walk * cos(p)
                    - 0.087 * press
                    - 0.093 * listen
                    + 0.116 * rise
                    - 0.419 * draw
                    - 0.249 * close
                    - 0.417 * ring
                    + 0.131 * knock
                    - 0.139 * catch
                    - 0.184 * recognise
                    - 0.157 * fall,
                    0.031 * sin(p)
                    - 0.116 * walk
                    + 0.181 * press
                    + 0.087 * listen
                    + 0.301 * rise
                    - 0.144 * draw
                    + 0.061 * close
                    - 0.133 * ring
                    + 0.134 * knock
                    + 0.083 * catch
                    + 0.301 * recognise
                    + 0.237 * lift
                    - 0.319 * grieve,
                )
            )
            tilt = Q(
                Y,
                0.193
                + 0.191 * sin(p)
                - 0.223 * press
                + 0.143 * rise
                - 0.411 * draw
                + 0.237 * close
                - 0.413 * ring
                + 0.191 * recognise,
            ) @ Q(
                X,
                0.181
                + 0.086 * cos(p)
                - 0.437 * rise
                + 1.276 * draw
                + 1.301 * close
                + 1.517 * ring
                + 0.281 * knock
                + 0.576 * fall,
            )
        else:
            goal = h + V(
                (
                    -0.086 * walk
                    + 0.101 * trace
                    - 0.131 * press
                    + 0.088 * listen
                    - 0.148 * rise
                    + 0.129 * draw
                    - 0.191 * close
                    + 0.151 * ring
                    - 0.107 * knock
                    + 0.131 * recognise
                    - 0.157 * lift
                    - 0.118 * fall,
                    0.131 * walk * cos(p)
                    - 0.116 * trace
                    + 0.117 * listen
                    + 0.099 * rise
                    - 0.241 * draw
                    + 0.029 * close
                    - 0.296 * ring
                    + 0.027 * knock
                    - 0.232 * recognise
                    - 0.131 * lift
                    - 0.073 * grieve,
                    0.033 * cos(p)
                    - 0.176 * walk
                    + 0.149 * trace
                    - 0.259 * listen
                    + 0.161 * rise
                    - 0.213 * draw
                    + 0.191 * close
                    - 0.179 * ring
                    + 0.171 * knock
                    + 0.259 * recognise
                    - 0.161 * lift
                    - 0.331 * grieve,
                )
            )
            tilt = Q(
                Y,
                0.069
                + 0.121 * sin(2 * p)
                + 0.163 * walk * sin(p)
                - 0.132 * listen
                + 0.119 * rise
                - 0.193 * draw
                + 0.246 * close
                - 0.269 * ring
                + 0.361 * knock,
            ) @ Q(
                X,
                -0.119
                - 0.083 * cos(p)
                - 0.218 * walk
                - 0.321 * draw
                - 0.107 * close
                - 0.363 * ring
                - 0.261 * catch
                - 0.161 * recognise,
            )
        rot = Q(
            Y, s * (0.063 * sin(p) - 0.181 * press + 0.147 * knock - 0.191 * draw)
        ) @ Q(
            X,
            0.077 * cos(p)
            + 0.134 * walk
            + 0.147 * listen
            - 0.166 * rise
            + (0.649 if s > 0 else -0.091) * toll
            - 0.129 * recognise
            + 0.216 * fall,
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
        key("Baton" if s > 0 else "Glass", rot.inverted() @ tilt)
        key(
            f"Cord.{s}",
            Q(
                X,
                -0.044
                + 0.038 * cos(p + s)
                - 0.127 * walk
                - 0.123 * trace
                - 0.161 * toll
                - 0.113 * fall,
            )
            @ Q(
                Y,
                -s
                * (
                    0.027 + 0.048 * sin(p) + 0.093 * walk + 0.076 * toll + 0.161 * knock
                ),
            ),
        )
    for j, f in enumerate(range(40, 71, 15)):
        n = f"Vow.{j}"
        key(n, Q(), -shift)
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * cue(f - 6, f, f + 3, f + 14),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
