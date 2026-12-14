"""Odinel Vossik • Attendant of the still hour. Blender 4.3 -- model.glb."""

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
    "Odinel Vossik", bpy.data.armatures.new("The still hour")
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
rng = random.Random(1237116)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 2.107))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.134, 0, 1.113))
    knee = V((s * 0.161, -0.079, 0.578))
    ankle = V((s * 0.209, 0.006 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.288, 0, 1.788))
    elbow = V((s * 0.462, -0.044, 1.391))
    wrist = V((-0.551, -0.392, 1.594)) if s < 0 else V((0.461, -0.393, 1.349))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.219 * s * X, root + 0.389 * s * X - 0.591 * Z, "Root")
    t = V((s * 0.243, -0.144, 1.793))
    joint(f"Ribbon.{s}", t, t - 0.49 * Z, "Chest")
    c = V((s * 0.163, 0.051, 1.687))
    joint(f"Mantle.{s}", c, c - 0.67 * Z, "Chest")
grip = arms[-1][2] + 0.083 * F + 0.036 * Z
joint("Pendulum", grip, grip - 0.682 * Z, "Hand.-1")
dial = V((0, -0.301, 1.547))
joint("Hour", dial, dial + 0.236 * Z, "Chest")
for j, x in enumerate([0.39, 0, -0.39, 0]):
    c = V((x, -2.258, 0.046))
    joint(f"Beat.{j}", c, c + 0.311 * Z, "Root")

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
    Path(__file__).resolve().parents[3] / "site/factions/black_signal/odinel_vossik.png"
)
panel = mesh.front = paint(
    "Orchestra", painting if painting.is_file() else Path("odinel_vossik.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.429, 0.351, 0.371), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sloe", (0.013, 0.007, 0.009), rough=0.631)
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
nail = finish("Shell", (0.069, 0.029, 0.187), rough=0.611)
sock = finish("Lost wool", (0.326, 0.013, 0.008), rough=0.911)
rib = finish("Spun wool", (0.493, 0.024, 0.009), rough=0.867)
blue = finish("Night teal", (0.008, 0.031, 0.046), rough=0.914)
linen = finish("Clean linen", (0.691, 0.578, 0.454), rough=0.857)
velvet = finish("Old rust", (0.173, 0.046, 0.011), rough=0.793)
white = finish("Ash dust", (0.216, 0.194, 0.171), rough=0.957)
stone = finish("Vesicular rock", (0.036, 0.026, 0.019), rough=0.851)
fire = finish("Ember light", (1, 0.003, 0.314), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Storm plate", (0.024, 0.019, 0.048), rough=0.896)
wine = finish("Wound velvet", (0.353, 0.014, 0.101), rough=0.638)
warm = finish("Inspection", (0.996, 0.002, 0.277), 0.017, 0.571, 2.281)
cold = finish("Appeal", (0.003, 0.706, 1), 0.017, 0.501, 2.281)
black = finish("Deep theatre", (0.002, 0.001, 0.004), 0.087, 0.549)
plate = finish("Dusk enamel", (0.024, 0.013, 0.151), 0.574, 0.211)
mirror = finish("Smoked silver", (0.054, 0.043, 0.091), 0.813, 0.291)
lens = finish("Magenta tourmaline", (0.407, 0.001, 0.212), 0.532, 0.132, 0.633)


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
mm = 0.000588


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -119, 0.1),
    (-266, 79, -139, 56),
    (-244, 117, -131, 96),
    (-211, 134, -67, 139),
    (-172, 137, -32, 171),
    (-127, 141, -12, 191),
    (-78, 179, -4, 211),
    (-41, 171, 3, 216),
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
    f -= 33 * g(x - 111, z + 66, 58, 44) + 13 * g(x - 76, z + 57, 41, 38)
    f += 41 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 19 * g(x + s * 3, z + 44, 26, 51)
        + 11 * g(x, z + 78, 22, 26)
    )
    f -= 12 * g(x - 37, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 5 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 16 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 1.7 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 21 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    return f + 29 * g(x - 149, z + 131, 37, 51)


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


tone = np.random.default_rng(83976).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.881 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.713 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.761, 0.716, 0.827]
pix[:, :, 0] += 0.091 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Bisque", (0.469, 0.394, 0.417), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Odinel • Cracked enamel", width=W, height=D)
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
            s * (39 + 76 * t), -8 + 17 * t + (v - 0.5) * 31 * sin(pi * t) ** 0.81, 19
        )

    grid(
        16,
        26,
        lambda t, v: (
            facepos(
                s * (19 + 114 * t),
                -13 + 21 * t + (v - 0.5) * 77 * sin(pi * t) ** 0.65,
                3.2,
            ),
            H,
            (t, v),
        ),
        black,
    )
    grid(11, 24, lambda t, v: (aperture(t, v), H, (t, v)), cold)
    bead(aperture(0.46, 0.57) + 0.001 * F, 0.0043, H, pearl)
    for j in range(4):
        tube(
            lambda t: facepos(
                s * (44 + j * 23 + 4 * sin(9 * t + j)),
                -6 - (47 + 21 * ((j + 1) % 3)) * t,
                6,
            ),
            lambda t: 0.0032 * (1 - t) ** 0.77,
            H,
            black,
            19,
            6,
        )
    tube(
        lambda t: facepos(s * (8 + 19 * t), -64 - 23 * t, 6),
        lambda t: 0.007 * sin(pi * t) ** 0.61,
        H,
        black,
        13,
        7,
    )
    tube(
        lambda t: facepos(s * (115 + 21 * t), -94 + 61 * t, 4),
        lambda t: 0.0026 * (1 - t),
        H,
        fold,
    )

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0017 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), black)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00124 if k else 0.00031,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 24 + 26 * sin(i * pi / 23) + 2 * s + 1.294 * i + rand(-3, 3)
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


def grin(t, v):
    return (2 * t - 1) * 127, -153 + 73 * (2 * t - 1) ** 2 + (v - 0.5) * 81 * sin(
        pi * t
    ) ** 0.53


grid(25, 63, lambda t, v: (facepos(*grin(t, v), 6), H, (t, v)), black)
for s in sides:
    tube(
        lambda t: facepos(*grin(t, (s + 1) / 2), 9),
        lambda t: 0.0053 * sin(pi * t) ** 0.48,
        H,
        blush,
        59,
        6,
    )
    for j in range(15):
        t = 0.077 + 0.846 * j / 14
        x, z = grin(t, 0.5 + 0.293 * s)
        dz = 0.011 * sin(pi * t) ** 0.59
        q = facepos(x, z, 13)
        oval(
            q, 0.0044 * X - (2 * t - 1) * 0.004 * Y, 0.0045 * Y, dz * Z, linen, H, 11, 7
        )
    for i in range(4):
        tube(
            lambda t: facepos(s * (76 + 13 * i + 7 * t), -203 - 11 * t + 6 * i, 3),
            0.0008,
            H,
            fold,
        )
p = head + 0.144 * Y
ring(p, 0.271 * X, 0.269 * Z, 0.004, H, brass, 61, 6)
for j in range(-10, 11):
    a = 0.184 * j
    d = sin(a) * X + cos(a) * Z
    e = cos(a) * X - sin(a) * Z
    q = p + 0.268 * d
    arc(
        [p + 0.062 * d, p + d * (0.409 if j % 2 == 0 else 0.317)],
        lambda t: 0.007 * (1 - t) ** 0.63,
        H,
        gilt,
        11,
        7,
    )
    if j % 2 == 0:
        ring(q, 0.036 * e, 0.039 * d, 0.006, H, brass, 18, 6)
        oval(q, 0.031 * e, 0.024 * Y, 0.036 * d, lens, H, 17, 11)
        bead(q + 0.022 * F + 0.009 * Z, 0.007, H, warm)


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.391, 0.349, 0.451),
            (0.325, 0.287, 0.751),
            (0.279, 0.217, 1.033),
            (0.201, 0.169, 1.276),
            (0.261, 0.216, 1.491),
            (0.316, 0.251, 1.722),
            (0.313, 0.196, 1.811),
            (0.116, 0.107, 1.967),
        ],
        t,
    )
    r = 0.009 * cos(18 * a + 3 * t) * max(0, 1 - 2 * t) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + z * Z


def gw(t, a):
    if t < 0.378:
        return mix("Skirt." + str(1 if sin(a) > 0 else -1), "Root", ease(t / 0.311))
    return mix("Root", "Chest", ease((t - 0.386) / 0.061))


grid(
    28,
    71,
    lambda t, v: (
        gown(0.37 + 0.63 * t, tau * v),
        gw(0.37 + 0.63 * t, tau * v),
        uv(299 + 21 * sin(tau * v), 559 - 162 * t),
    ),
    panel,
)
grid(
    6,
    36,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.081 * Z, t), torso, (t, v)),
    skin,
)
oval(head - 0.159 * Z, 0.081 * X, 0.087 * Y, 0.137 * Z, skin, torso, 21, 13)
for s in sides:

    def skirt(t, v):
        a = s * (0.41 + 2.75 * v)
        return gown(0.403 * t, a), gw(0.403 * t, a)

    grid(36, 44, lambda t, v: (*skirt(t, v), uv(269 + 71 * v, 1111 - 147 * t)), panel)
    tube(
        lambda t: skirt(t, 0.071 + 0.024 * sin(19 * t))[0] + 0.011 * F,
        0.006,
        lambda t: skirt(t, 0.071)[1],
        cold,
        47,
        6,
    )
    for j in range(6):
        p, w = skirt(j / 6, 0.071 + 0.024 * sin(19 * j / 6))
        bead(p + 0.011 * F, 0.017, w, brass)

    def mantle(t, v):
        return (
            (0.001 + 0.327 * v + t * 0.279 * v) * s * X
            + (0.138 + 0.151 * cos(2 * v) + 0.321 * t + 0.041 * t * sin(19 * v + 4 * t))
            * Y
            + (1.816 - 1.331 * t - 0.081 * t * sin(7 * v)) * Z
        )

    def mw(t):
        return mix("Chest", f"Mantle.{s}", ease((t - 0.046) / 0.376))

    grid(
        41,
        38,
        lambda t, v: (mantle(t, v), mw(t), uv(141 + 33 * v, 886 - 433 * t)),
        panel,
    )
    tube(lambda t: mantle(t, 1), 0.007, mw, lens, 34, 6)
    grid(
        9,
        33,
        lambda t, v: (
            gown(0.814 + 0.125 * t, s * (0.611 + 2.53 * v), 0.019 + 0.021 * t)
            + 0.079 * t * Z,
            torso,
            (t, v),
        ),
        mirror,
    )
    tube(
        lambda v: gown(0.939, s * (0.611 + 2.53 * v), 0.04) + 0.079 * Z,
        0.004,
        torso,
        cold,
        33,
        6,
    )
    p = V((s * 0.243, -0.144, 1.793))
    bead(p, 0.041, torso, brass)
    bead(p + 0.031 * F, 0.026, torso, lens)
    for j in range(2):

        def ribbon(t, v):
            return (
                p
                + (0.391 * t + 0.061 * sin(t * 16 + j) * t) * s * X
                + (0.093 * t + 0.023 * sin(13 * t)) * F
                + (0.081 * t * sin(9 * t + j) - (0.471 + 0.257 * j) * t) * Z
                + (v - 0.5) * 0.039 * (cos(t * 17) * X + sin(t * 17) * Y)
            )

        grid(37, 4, lambda t, v: (ribbon(t, v), group(f"Ribbon.{s}"), (t, v)), lens)
for i in range(5):
    u = 0.361 + 0.024 * i
    tube(lambda t: gown(u, t * tau, 0.014), 0.024, waist, mirror, 47, 7)
oval(dial - 0.043 * F, 0.259 * X, 0.059 * Y, 0.259 * Z, black, torso, 61, 19)
for r in [0.251, 0.27]:
    ring(dial, r * X, r * Z, 0.009, torso, gilt, 72, 7)
for j in range(12):
    d = sin(tau * j / 12) * X + cos(tau * j / 12) * Z
    arc([dial + 0.197 * d, dial + 0.239 * d], 0.0063, torso, cold)
    bead(dial + 0.263 * d, 0.012, torso, silver)
w = group("Hour")
p = dial + 0.034 * F
bead(p, 0.024, w, lens)
for s in sides:
    arc([p, p + 0.129 * Z + 0.006 * s * X], 0.004, w, warm)
oval(p + 0.141 * Z, 0.017 * X, 0.009 * Y, 0.031 * Z, warm, w, 15, 9)
for j in range(5):
    q = p + 0.149 * Z + 0.008 * (j - 2) * X
    arc(
        [q, q + 0.023 * Z, q + (0.064 if j == 1 else 0.034) * Z + 0.004 * (j - 2) * X],
        0.003,
        w,
        warm,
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
        [0.103, 0.113, 0.099, 0.096, 0.093, 0.091, 0.072, 0.068, 0.061],
        lambda u, v: uv(459 + 18 * sin(tau * v), 989 + 171 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(428 + 19 * sin(tau * v), 1417 - u * 59)),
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
        [0.111, 0.107, 0.101, 0.091, 0.089, 0.081, 0.071, 0.061, 0.051],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.103 * X, 0.103 * Y, 0.097 * Z, group(upper), (358, 423))
    for i in range(7):
        u = 0.227 + 0.116 * i
        tube(lambda t: sleeve(u, t), 0.008, sw(u), gilt if i % 2 else mirror, 24, 6)
    p = a + 0.037 * Z
    arc(
        [p, p + 0.163 * s * X + 0.087 * Z],
        lambda t: 0.121 * (1 - t) ** 0.731,
        group(f"Arm.{s}"),
        mirror,
        13,
        11,
    )
    w = group(f"Hand.{s}")
    if s < 0:
        oval(
            h + 0.034 * F + 0.028 * Z, 0.054 * X, 0.054 * Y, 0.074 * Z, plate, w, 18, 11
        )
        for j in range(4):
            p = grip + 0.024 * (j - 1.5) * X
            arc(
                [
                    p + 0.041 * Y + 0.017 * Z,
                    p + 0.034 * Z,
                    p + 0.027 * F + 0.026 * Z,
                    p + 0.029 * F - 0.006 * Z,
                    p + 0.009 * F - 0.027 * Z,
                ],
                0.013,
                w,
                plate,
            )
            bead(p + 0.027 * F + 0.023 * Z, 0.013, w, mirror)
        arc(
            [
                h + 0.019 * X,
                grip + 0.054 * X + 0.019 * Z,
                grip + 0.013 * X + 0.026 * F + 0.021 * Z,
            ],
            0.017,
            w,
            plate,
        )
        pw = group("Pendulum")
        for i in range(19):
            ring(
                grip - (0.042 + 0.026 * i) * Z,
                0.011 * (X if i % 2 else Y),
                0.017 * Z,
                0.003,
                pw,
                silver,
                11,
                5,
            )
        p = grip - 0.534 * Z
        grid(
            7,
            6,
            lambda t, v: (
                p
                + (0.002 + 0.081 * min(t * 3, (1 - t) * 1.5))
                * (sin(tau * v) * X + cos(tau * v) * Y)
                - 0.243 * t * Z,
                pw,
                (t, v),
            ),
            lens,
        )
        for i in range(6):
            d = sin(i * tau / 6) * X + cos(i * tau / 6) * Y
            arc([p, p + 0.084 * d - 0.081 * Z, p - 0.243 * Z], 0.0029, pw, warm, 9, 5)
        bead(p, 0.022, pw, gilt)
    else:
        oval(
            h + 0.023 * F + 0.053 * Z, 0.068 * X, 0.029 * Y, 0.081 * Z, plate, w, 18, 11
        )
        for j in range(4):
            p = h + 0.023 * F + 0.103 * Z + 0.032 * (j - 1.5) * X
            d = Z + 0.143 * (j - 1.5) * X
            for k in range(3):
                q = p + 0.047 * k * d
                arc([q, q + 0.046 * d], 0.014, w, plate)
                ring(q, 0.0134 * X, 0.014 * Y, 0.003, w, brass, 13, 5)
            bead(q + 0.046 * d, 0.013, w, plate)
        arc(
            [
                h + 0.047 * Z - 0.026 * X,
                h + 0.078 * Z - 0.079 * X + 0.041 * F,
                h + 0.102 * Z - 0.117 * X + 0.064 * F,
            ],
            0.018,
            w,
            plate,
        )

for j, x in enumerate([0.39, 0, -0.39, 0]):
    w = group(f"Beat.{j}")
    p = V((x, -2.258, 0.046))
    r = 0.503
    ring(p, r * X, r * Y, 0.009, w, cold, 53, 7)
    for i in range(12):
        d = sin(i * tau / 12) * X + cos(i * tau / 12) * F
        arc([p + 0.411 * d, p + 0.489 * d], 0.009, w, cold)
        if i == 3 * (j + 1) % 12:
            arc([p, p + 0.383 * d], 0.021, w, warm)
            bead(p + 0.373 * d, 0.034, w, warm)
        tube(
            lambda t: p + (0.439 - 0.136 * t) * d + 0.619 * t * Z,
            lambda t: 0.011 * (1.01 - t),
            w,
            warm,
            9,
            5,
        )
    ring(p + 0.353 * Z, 0.36 * X, 0.36 * Y, 0.006, w, lens, 35, 6)

mesh.finish("The still hour")
counts = dict(Idle=144, Move=60, Attack=120, Hit=36, Victory=144, Yield=116)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 120, b / 120, c / 120, d / 120)

    walk = float(name == "Move")
    trace = beat("Idle", 0.071, 0.238, 0.304, 0.637)
    press = beat("Idle", 0.329, 0.627, 0.712, 0.933)
    listen = cue(4, 18, 23, 36)
    rise = cue(14, 31, 34, 42)
    draw = cue(33, 42, 79, 96)
    close = cue(68, 79, 83, 96)
    stagger = cue(79, 92, 94, 117)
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
            - 0.069 * close
            + 0.073 * stagger
            + 0.116 * knock
            - 0.077 * fall,
            -0.019
            + 0.009 * sin(p)
            - 0.033 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.037 * listen
            - 0.037 * draw
            - 0.051 * close
            - 0.079 * knock
            - 0.033 * catch
            - 0.088 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.213 * cos(phase) * Y + 0.164 * max(0, sin(phase)) ** 2 * Z)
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
        + -0.214 * draw
        + 0.193 * close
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
        + 0.077 * draw
        + 0.061 * close
        - 0.194 * knock
        + 0.167 * catch
        - 0.107 * recognise
        + 0.201 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.044 * cos(p)
            - 0.119 * walk * cos(p)
            - 0.346 * trace
            + 0.241 * press
            - 0.131 * listen
            + 0.307 * rise
            - 0.053 * draw
            + 0.137 * close
            + 0.413 * knock
            - 0.25 * recognise
            + 0.37 * lift
            - 0.173 * fall,
        )
        @ Q(
            X,
            -0.113
            + 0.081 * sin(p)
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
            + 0.217 * fall,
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
    toll = sum(cue(f - 7, f, f + 2, f + 9) for f in [42, 54, 66, 78])
    if name == "Attack":
        hour = 0.716 * (1 - cue(5, 31, 85, 117))
        for f in [42, 54, 66, 78]:
            hour += pi / 2 * beat(name, (f - 7) / 120, f / 120)
    elif name == "Idle":
        hour = 0.716 + p
    else:
        hour = (
            0.716
            + 0.44 * sin(p)
            + 0.794 * walk
            + 2.426 * knock
            + tau * recognise
            - 1.622 * fall
        )
    key("Hour", Q(Y, hour))
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s > 0:
            goal = h + V(
                (
                    0.03 * cos(p)
                    + 0.133 * walk
                    + 0.071 * trace
                    - 0.089 * press
                    - 0.129 * listen
                    + 0.276 * rise
                    - 0.213 * draw
                    - 0.144 * toll
                    + 0.107 * knock
                    - 0.174 * recognise
                    + 0.108 * lift
                    + 0.063 * fall,
                    -0.119 * walk * cos(p)
                    - 0.126 * press
                    - 0.097 * listen
                    + 0.111 * rise
                    - 0.293 * draw
                    - 0.111 * toll
                    + 0.126 * knock
                    - 0.126 * catch
                    - 0.171 * recognise
                    - 0.146 * fall,
                    0.027 * sin(p)
                    + 0.051 * walk
                    + 0.207 * press
                    + 0.126 * listen
                    + 0.328 * rise
                    + 0.247 * draw
                    - 0.164 * toll
                    + 0.136 * knock
                    + 0.112 * catch
                    + 0.398 * recognise
                    + 0.304 * lift
                    - 0.214 * grieve,
                )
            )
        else:
            goal = h + V(
                (
                    -0.069 * walk
                    + 0.151 * trace
                    - 0.071 * press
                    + 0.101 * listen
                    - 0.139 * rise
                    - 0.211 * draw
                    + 0.118 * toll
                    - 0.121 * knock
                    + 0.061 * recognise
                    - 0.146 * lift
                    + 0.039 * fall,
                    0.122 * walk * cos(p)
                    - 0.126 * trace
                    - 0.113 * listen
                    + 0.114 * rise
                    - 0.121 * draw
                    - 0.147 * toll
                    + 0.043 * knock
                    - 0.211 * recognise
                    - 0.162 * lift
                    + 0.043 * grieve,
                    0.039 * cos(p)
                    - 0.081 * walk
                    + 0.171 * trace
                    - 0.237 * listen
                    + 0.263 * rise
                    + 0.242 * draw
                    - 0.114 * toll
                    + 0.152 * knock
                    + 0.264 * recognise
                    - 0.163 * lift
                    - 0.189 * grieve,
                )
            )
        rot = Q(
            Y, s * (0.138 * sin(p) - 0.279 * press + 0.136 * knock - 0.171 * draw)
        ) @ Q(
            X,
            0.096 * cos(p)
            + 0.104 * walk
            + 0.061 * listen
            - 0.398 * rise
            + 0.203 * draw
            + 0.396 * toll
            - 0.217 * recognise
            + 0.416 * fall,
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
        key(
            f"Mantle.{s}",
            Q(
                X,
                0.049
                + 0.033 * sin(p + s)
                + 0.179 * walk
                + 0.061 * trace
                + 0.102 * rise
                + 0.206 * draw
                + 0.113 * knock
                + 0.166 * lift
                + 0.086 * fall,
            )
            @ Q(
                Y,
                -s
                * (0.097 + 0.069 * walk + 0.144 * draw + 0.071 * close + 0.121 * lift),
            ),
        )
        key(
            f"Ribbon.{s}",
            Q(
                X,
                -0.089
                + 0.133 * cos(p + s)
                - 0.159 * walk
                - 0.123 * trace
                - 0.226 * close
                - 0.136 * catch
                - 0.196 * fall,
            )
            @ Q(
                Y,
                -s
                * (
                    0.086
                    + 0.074 * sin(p)
                    + 0.134 * walk
                    + 0.107 * toll
                    + 0.167 * knock
                    - 0.069 * recognise
                ),
            ),
        )
        if s < 0:
            angle = (
                0.164 * sin(p * 2)
                + 0.313 * walk * sin(p)
                - 0.198 * trace
                + 0.279 * listen
                - 0.216 * rise
                + 0.359 * draw
                - 0.753 * toll
                - 0.297 * knock
                + 0.211 * recognise
                - 0.133 * fall
            )
            key(
                "Pendulum",
                rot.inverted()
                @ Q(Y, angle)
                @ Q(
                    X,
                    -0.141
                    + 0.073 * cos(3 * p)
                    - 0.211 * walk
                    - 0.147 * draw
                    - 0.349 * toll
                    - 0.211 * knock
                    - 0.313 * lift,
                ),
            )
    for j, f in enumerate(range(42, 79, 12)):
        n = f"Beat.{j}"
        key(n, Q(), -shift)
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * cue(f - 5, f, f + 2, f + 11),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
