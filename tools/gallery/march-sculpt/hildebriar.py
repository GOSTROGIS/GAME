"""Hilde Briar • Fever house sister. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Hilde Briar", bpy.data.armatures.new("Dry land"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(751983)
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
    hip = V((s * 0.129, 0, 1.05))
    knee = V((s * 0.161, -0.079, 0.578))
    ankle = V((s * 0.179, 0.006 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.247, 0, 1.647))
    elbow = V((s * 0.463, -0.049, 1.394))
    wrist = V((-0.461, -0.364, 1.621)) if s < 0 else V((0.416, -0.356, 1.308))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.197 * s * X, root + 0.347 * s * X - 0.614 * Z, "Root")
    t = wrist + 0.083 * F + 0.036 * Z
    joint("Bowl" if s > 0 else "Reed", t, t + 0.127 * Z, f"Hand.{s}")
    c = V((0, -2.046, 0.046))
    joint(f"Memory.{s}", c, c + 0.361 * Z, "Root")
waistHook = V((-0.164, -0.209, 1.224))
joint("Keys", waistHook, waistHook - 0.238 * Z, "Root")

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
    Path(__file__).resolve().parents[3] / "site/factions/reed_sisters/hilde_briar.png"
)
panel = mesh.front = paint(
    "Nettle silk", painting if painting.is_file() else Path("hilde_briar.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.331, 0.167, 0.087), rough=0.797)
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
plum = finish("Marsh green", (0.037, 0.046, 0.017), rough=0.896)
wine = finish("New nettle", (0.169, 0.222, 0.031), rough=0.638)
warm = finish("Reed song", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Fever bloom", (0.649, 0.991, 0.119), 0.017, 0.501, 2.281)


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
mm = 0.000517


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -119, 0.1),
    (-266, 41, -127, 56),
    (-244, 98, -123, 96),
    (-211, 142, -67, 139),
    (-172, 157, -32, 171),
    (-127, 156, -12, 191),
    (-78, 179, -4, 211),
    (-41, 191, 3, 216),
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
    f -= 39 * g(x - 111, z + 66, 58, 44) + 13 * g(x - 76, z + 57, 41, 38)
    f += 19 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 45 * g(x + s * 3, z + 44, 26, 51)
        + 47 * g(x, z + 78, 29, 26)
    )
    f -= 29 * g(x - 37, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 5 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 6 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 2.4 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 12 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    return f + 19 * g(x - 149, z + 131, 37, 51)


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


tone = np.random.default_rng(781126).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.476 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.295 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.541, 0.388, 0.234]
pix[:, :, 0] += 0.039 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Smoked cheeks", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Hilde • Dry reeds", width=W, height=D)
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

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (38 + 83 * u),
            -4 + 13 * u + f * (-17 + 29 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Olive " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Hilde iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.47) * 82
            dz = (v - 0.478) * 26 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.029, 0.021, 0.028)
                if r < 8.02
                else (
                    (0.109, 0.108, 0.142)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.193 + tint, 0.264 + tint, 0.079 + tint)
                        if r <= 16
                        else (0.483, 0.426, 0.377)
                    )
                )
            )
            pixel[row, col, :3] = (
                np.array(value) * (0.67 + 0.33 * sin(pi * u)) * (1 - 0.44 * v**4)
            )
    eye_image.pixels.foreach_set(pixel.ravel())
    eye_image.pack()
    node = layer.nodes.new("ShaderNodeTexImage")
    node.image = eye_image
    layer.links.new(
        node.outputs[0], layer.nodes["Principled BSDF"].inputs["Base Color"]
    )
    grid(15, 44, lambda u, v: (aperture(u, v), H, (u, v)), colour)
    bead(aperture(0.49 - 0.047 * s, 0.731) + F * 0.00047, 0.00131, H, pearl)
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
    for j in range(3):
        tube(
            lambda t: facepos(s * (108 + 49 * t), -3 + (j - 2) * (2 + 8 * t), 1.9),
            lambda t: 0.00067 * sin(t * pi),
            H,
            fold,
            12,
            5,
        )
    tube(
        lambda t: facepos(s * (53 + 49 * t), -84 - 56 * t, 2.9),
        lambda t: 0.00094 * sin(pi * t),
        H,
        fold,
        19,
        5,
    )
    for j in range(2):
        tube(
            lambda t: facepos(s * (1 + 93 * t), 79 + j * 19 + 9 * cos(t * 5), 1.1),
            lambda t: 0.00041 * sin(t * pi),
            H,
            blush,
            19,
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
        z = 52 + 14 * sin(i * pi / 23) + s * 5 - 1.441 * i + rand(-3, 3)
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


def mouth(u, v, k):
    x = 153 * (u - 0.5)
    z = (
        -154
        - 3 * (2 * u - 1) ** 2
        + 5 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((1 if k else -2) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((17 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.384, 0.201, 0.166]) + grad * np.array(
    [-0.253, -0.175, -0.041]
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
for s in sides:
    tube(
        lambda t: facepos(s * (51 + 47 * t), -14 - 3 * sin(t * pi), 3),
        lambda t: 0.00059 * sin(pi * t),
        H,
        glass,
        14,
        4,
    )
    bead(pt(s * 195, 17, -163), 0.009, H, pearl)
oval(head + 0.041 * Y + 0.062 * Z, 0.108 * X, 0.111 * Y, 0.105 * Z, hair, H, 24, 18)
oval(head + 0.104 * Y - 0.013 * Z, 0.094 * X, 0.073 * Y, 0.101 * Z, hair, H, 19, 15)
for s in sides:
    for i in range(22):
        p = head + V((s * rand(0.014, 0.078), rand(-0.084, -0.061), rand(0.127, 0.156)))
        q = head + V((s * rand(0.076, 0.121), rand(-0.073, -0.032), rand(0.019, 0.064)))
        end = head + V(
            (s * rand(0.079, 0.128), rand(-0.174, -0.021), rand(-0.309, -0.143))
        )

        def lock(t):
            b = (17 + i * 0.51) * t + i
            return path([p, q, end], t) + 0.009 * sin(b) * X + 0.013 * cos(b) * Y

        tube(lock, lambda t: 0.012 * (1.016 - t), H, hair if i % 5 else fold, 36, 6)


def veil(t, v):
    a = (v - 0.5) * (4.946 - 1.472 * t)
    r, z = profile(
        [
            (0.003, 0.166),
            (0.153, 0.153),
            (0.199, 0.051),
            (0.216, -0.134),
            (0.249, -0.309),
            (0.263, -0.415),
        ],
        t,
    )
    w = 0.014 * t * sin(18 * a + t)
    return (
        head + (r + w) * (sin(a) * X + cos(a) * Y) + (z + 0.017 * t * cos(12 * a)) * Z
    )


grid(
    27,
    91,
    lambda t, v: (
        veil(t, v),
        mix("Head", "Chest", ease((t - 0.44) / 0.51)),
        uv(374 + 81 * v, 317 - 52 * t),
    ),
    panel,
)
for v in [0, 1]:
    tube(
        lambda t: veil(t, v),
        0.007,
        lambda t: mix("Head", "Chest", ease((t - 0.44) / 0.51)),
        linen,
        25,
        6,
    )


def nettle(p, d, e, w, m):
    def blade(t, v):
        r = (
            sin(pi * t) ** 0.71
            * (1 - 0.66 * t)
            * (1 if v == 0.5 else 0.79 + 0.21 * cos(17 * t * pi))
        )
        return (
            p
            + t * d
            + e * r * (2 * v - 1)
            + 0.114 * d.length * sin(t * pi) * (1 - 1.76 * abs(v - 0.5)) * Z
        )

    grid(18, 4, lambda t, v: (blade(t, v), w, (t, v)), m)
    tube(lambda t: blade(t, 0.5) + 0.0008 * Z, 0.0011, w, scour, 12, 4)


for i in range(3):
    tube(
        lambda t: head
        + (0.166 + 0.013 * i) * (sin(tau * t) * X + cos(tau * t) * Y)
        + (0.114 + 0.011 * i + 0.019 * sin(tau * 4 * t + i * 2)) * Z,
        0.008,
        H,
        reed,
        64,
        6,
    )
for i in range(32):
    a = i * tau / 32
    d = sin(a) * X + cos(a) * Y
    e = cos(a) * X - sin(a) * Y
    p = head + d * rand(0.132, 0.188) + Z * rand(0.105, 0.176)
    nettle(
        p,
        rand(0.041, 0.107) * d + 0.063 * e + rand(-0.086, 0.064) * Z,
        0.044 * (e - 0.372 * d),
        H,
        wine if i % 3 else plum,
    )
    if i % 3 == 1 or cos(a) < -0.748:
        continue

    def cluster(t):
        return p + 0.082 * d * sin(2.4 * t) + 0.023 * t * e - 0.186 * t * Z

    tube(cluster, 0.002, H, wine, 14, 4)
    for j in range(13):
        bead(
            cluster(0.2 + 0.061 * j) + 0.004 * (-1) ** j * e,
            rand(0.003, 0.006),
            H,
            scour,
        )


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.451, 0.374, 0.218),
            (0.408, 0.361, 0.42),
            (0.389, 0.336, 0.742),
            (0.321, 0.274, 1.036),
            (0.242, 0.193, 1.281),
            (0.289, 0.223, 1.483),
            (0.284, 0.187, 1.623),
            (0.101, 0.107, 1.764),
        ],
        t,
    )
    r = (0.011 * sin(21 * a + 2 * t) + 0.007 * cos(19 * a + t * 5)) * (
        1 - 0.82 * t
    ) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + (z + 0.004 * sin(11 * a)) * Z


def gw(t, a):
    if t < 0.557:
        leaf = "Hem" if cos(a) > 0.516 else "Skirt." + str(1 if sin(a) > 0 else -1)
        return mix(leaf, "Root", ease((t - 0.179) / 0.339))
    return mix("Root", "Chest", ease((t - 0.552) / 0.182))


grid(
    41,
    84,
    lambda t, v: (
        gown(t, tau * v),
        gw(t, tau * v),
        uv(381 + 19 * sin(tau * v), 1057 - 188 * t),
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


def apron(t, v):
    a = (v - 0.5) * (0.786 + 0.119 * sin(pi * t))
    u = 0.298 + 0.262 * t + 0.009 * (1 - t) * sin(v * 19)
    return gown(u, a, 0.021 + 0.008 * sin(5 * v + 17 * t)), gw(u, a)


grid(31, 33, lambda t, v: (*apron(t, v), uv(476 + 138 * v, 891 - 298 * t)), panel)
for i in range(43):
    p, w = apron(0, i / 43)
    arc([p, p + 0.017 * F - rand(0.016, 0.073) * Z], 0.0021, w, scour)
for s in sides:

    def trim(t):
        return s * (0.593 + 0.089 * sin(13 * t) + 0.087 * t)

    tube(
        lambda t: gown(0.062 + t * 0.495, trim(t), 0.015),
        0.003,
        lambda t: gw(0.062 + t * 0.495, trim(t)),
        reed,
        41,
        5,
    )
    for j in range(12):
        t = j / 12
        a = trim(t)
        u = 0.062 + t * 0.495
        d = sin(a) * X + cos(a) * F
        e = cos(a) * X - sin(a) * F
        p = gown(u, a, 0.017)
        oval(
            p,
            0.014 * (e - 0.492 * (-1) ** j * Z),
            0.003 * d,
            0.036 * (Z + 0.484 * (-1) ** j * e),
            scour,
            gw(u, a),
            9,
            5,
        )
for j in range(4):
    tube(lambda t: gown(0.541 + 0.009 * j, tau * t, 0.041), 0.014, waist, tar, 49, 7)
ring(gown(0.556, 0, 0.052), 0.048 * X, 0.041 * Z, 0.008, waist, brass, 13, 6)
for j in range(2):
    p = waistHook + 0.093 * F + 0.028 * j * X
    arc([waistHook, p, p - 0.036 * Z], 0.011, group("Keys"), tar)
    ring(p - (0.074 + 0.056 * j) * Z, 0.042 * X, 0.047 * Z, 0.009, group("Keys"), brass)


def bib(t, v):
    u = 0.637 + 0.345 * t + 0.014 * cos((v - 0.5) * pi)
    a = (v - 0.5) * 1.129
    return gown(u, a, 0.033 + 0.013 * cos(29 * pi * v)), gw(u, a)


grid(21, 64, lambda t, v: (*bib(t, v), uv(489 + 94 * v, 456 - 115 * t)), panel)
for s in sides:

    def collar(t, v):
        a = s * (0.391 + 0.342 * t + (2.716 - 0.317 * t) * v)
        return gown(0.747 + 0.241 * t, a, 0.067 + 0.006 * cos(v * 51))

    grid(
        12,
        39,
        lambda t, v: (collar(t, v), torso, uv(379 + 54 * v, 342 - 39 * t)),
        panel,
    )
    tube(lambda t: collar(0, t), 0.0054, torso, linen, 37, 5)
bead(gown(0.947, 0, 0.065), 0.024, torso, gilt)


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
        lambda u, v: uv(327 + 27 * sin(tau * v), 1212 + 131 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(447 + 21 * sin(tau * v), 1471 - u * 89)),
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
        [0.094, 0.097, 0.101, 0.087, 0.079, 0.069, 0.059, 0.046, 0.039],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.103 * X, 0.103 * Y, 0.097 * Z, group(upper), (342, 713))
    for j in range(9):
        u = 0.394 + j * 0.061
        tube(
            lambda v: sleeve(u + 0.024 * sin(v * tau * 3 + j), v),
            0.017,
            sw(u),
            plum if j < 7 else linen,
            31,
            6,
        )
    w = group(f"Hand.{s}")
    c = h + 0.083 * F + 0.036 * Z
    if s < 0:
        oval(
            h + 0.034 * F + 0.028 * Z, 0.039 * X, 0.047 * Y, 0.059 * Z, skin, w, 18, 11
        )
        for j in range(4):
            p = c + 0.024 * (j - 1.5) * Z
            pts = [
                p - 0.047 * X + 0.044 * Y,
                p - 0.051 * X,
                p - 0.024 * X + 0.031 * F + 0.014 * Z,
                p + 0.014 * X + 0.026 * F + 0.009 * Z,
                p + 0.027 * X + 0.009 * F,
            ]
            arc(pts, lambda t: 0.0133 - 0.005 * t, w, skin, 17, 7)
            bead(pts[3] + 0.008 * F, 0.006, w, nail)
        arc(
            [h + 0.021 * X, c + 0.029 * X + 0.047 * Y, c + 0.024 * X + 0.011 * Z],
            0.015,
            w,
            skin,
        )
        fl = group("Reed")
        arc([c - 0.126 * Z, c + 0.184 * Z], 0.014, fl, brass, 9, 15)
        for z in [-0.126, -0.112, 0.143, 0.184]:
            ring(c + z * Z, 0.0145 * X, 0.0145 * Y, 0.002, fl, gilt)
        for z in [-0.082, 0.068, 0.087, 0.106, 0.125]:
            bead(c + 0.012 * F + z * Z, 0.005, fl, hair)
    else:
        oval(h + 0.043 * F, 0.054 * X, 0.081 * Y, 0.029 * Z, skin, w, 19, 10)
        for j in range(4):
            p = c + 0.024 * (j - 1.5) * X
            pts = [
                p - 0.036 * Z + 0.037 * Y,
                p - 0.041 * Z + 0.056 * F,
                p - 0.029 * Z + 0.085 * F,
                p - 0.026 * X + 0.106 * F,
            ]
            arc(pts, lambda t: 0.0137 - 0.004 * t, w, skin, 16, 7)
            bead(pts[3] + 0.008 * F, 0.007, w, nail)
        arc(
            [
                h + 0.043 * X,
                c + 0.101 * X + 0.017 * Z,
                c + 0.112 * X + 0.046 * F + 0.063 * Z,
            ],
            0.016,
            w,
            skin,
        )
        bw = group("Bowl")
        grid(
            15,
            38,
            lambda t, v: (
                c
                + (0.073 + 0.072 * sin(t * 1.448))
                * (sin(tau * v) * X + cos(tau * v) * Y)
                + 0.101 * t * Z,
                bw,
                (t, v),
            ),
            brass,
        )
        for z, r in [(0, 0.076), (0.072, 0.139), (0.101, 0.146)]:
            ring(c + z * Z, r * X, r * Y, 0.007, bw, gilt, 33, 6)
        oval(c + 0.094 * Z, 0.143 * X, 0.143 * Y, 0.073 * Z, cedar, bw, 23, 11)
        for i in range(67):
            a = i * 2.399
            r = rand(0.013, 0.127)
            bead(
                c + r * (X * sin(a) + Y * cos(a)) + Z * (0.157 - 0.373 * r),
                rand(0.012, 0.028),
                bw,
                cedar if i % 4 else reed,
            )
        arc([c + 0.159 * Z, c + 0.259 * Z], 0.003, bw, wine)
        for side in sides:
            nettle(c + 0.246 * Z, 0.051 * side * X + 0.024 * Z, 0.031 * Y, bw, wine)

for s in sides:
    w = group(f"Memory.{s}")
    o = V((0, -2.046, 0.046))
    light = warm if s < 0 else cold
    for i in range(2):
        r = 0.449 - i * 0.046
        ring(o + i * 0.019 * Z, r * X, r * Y, 0.006, w, light, 37, 6)
    for i in range(11):
        a = tau * i / 11
        d = sin(a) * X + cos(a) * Y
        e = cos(a) * X - sin(a) * Y
        if s < 0:
            p = o + 0.349 * d
            tube(
                lambda t: p
                + t * (0.288 + 0.133 * sin(3 * a)) * Z
                + 0.039 * sin(4 * t) * e,
                0.007,
                w,
                light,
                11,
                6,
            )
            bead(p + (0.296 + 0.133 * sin(3 * a)) * Z - 0.029 * e, 0.021, w, light)
        else:
            tube(
                lambda t: o
                + 0.043 * d
                + 0.346 * t * d
                + (0.132 + 0.431 * t + 0.139 * sin(pi * t)) * Z,
                0.007,
                w,
                light,
                14,
                5,
            )
            nettle(
                o + 0.335 * d + 0.513 * Z, 0.104 * d + 0.267 * Z, 0.099 * e, w, light
            )

mesh.finish("Dry land")
counts = dict(Idle=119, Move=53, Attack=96, Hit=28, Victory=111, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    walk = float(name == "Move")
    trace = beat("Idle", 0.071, 0.238, 0.304, 0.637)
    press = beat("Idle", 0.329, 0.627, 0.712, 0.933)
    listen = cue(1, 13, 16, 27)
    rise = cue(12, 24, 27, 37)
    draw = cue(17, 33, 36, 47)
    close = cue(42, 55, 58, 71)
    stagger = cue(56, 69, 74, 94)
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
            - 0.239 * close
            + 0.073 * stagger
            + 0.116 * knock
            - 0.077 * fall,
            -0.019
            + 0.009 * sin(p)
            - 0.033 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.037 * listen
            - 0.069 * draw
            - 0.072 * close
            - 0.079 * knock
            - 0.033 * catch
            - 0.088 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.183 * cos(phase) * Y + 0.151 * max(0, sin(phase)) ** 2 * Z)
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
        + 0.311 * draw
        - 0.364 * close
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
        + 0.191 * draw
        + 0.161 * close
        - 0.194 * knock
        + 0.167 * catch
        - 0.107 * recognise
        + 0.353 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.044 * cos(p)
            - 0.119 * walk * cos(p)
            - 0.499 * trace
            + 0.503 * press
            - 0.131 * listen
            + 0.307 * rise
            - 0.248 * draw
            + 0.217 * close
            + 0.413 * knock
            - 0.25 * recognise
            + 0.37 * lift
            - 0.173 * fall,
        )
        @ Q(
            X,
            0.044 * sin(p)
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
            + 0.364 * fall,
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
        "Keys",
        Q(
            Y,
            0.071 * cos(2 * p)
            + 0.166 * walk * sin(p)
            + 0.231 * draw
            - 0.153 * close
            + 0.261 * knock,
        )
        @ Q(
            X,
            0.349
            + 0.054 * sin(p)
            + 0.111 * walk
            + 0.121 * draw
            + 0.11 * close
            + 0.126 * fall,
        ),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        low = s > 0
        lead = close if low else draw
        back = draw if low else close
        tip = press if low else trace
        # Bring the reed to her lips, thrust it out, then show the earth.
        goal = h + V(
            (
                s
                * (
                    0.027 * cos(p)
                    + 0.051 * walk
                    - (0.139 if low else 0.214) * tip
                    + (0.108 if low else -0.287) * listen
                    + 0.073 * rise
                    - 0.393 * lead
                    + 0.149 * back
                    + 0.064 * stagger
                    + 0.113 * knock
                    - 0.057 * recognise
                    + (0.039 if low else -0.227) * lift
                    + 0.032 * fall
                ),
                0.082 * s * walk * cos(p)
                - 0.087 * tip
                + 0.053 * listen
                + 0.124 * rise
                - 0.376 * lead
                + 0.062 * back
                - 0.095 * stagger
                + 0.069 * knock
                - 0.091 * catch
                - 0.133 * recognise
                - 0.165 * lift
                + 0.066 * fall,
                0.022 * sin(p + s)
                + 0.058 * s * walk
                + (0.187 if low else 0.041) * tip
                + (0.029 if low else 0.048) * listen
                + (0.053 if low else 0.207) * rise
                + (0.231 if low else -0.176) * lead
                + (0.094 if low else 0.154) * back
                - 0.103 * stagger
                + 0.098 * s * knock
                + 0.147 * catch
                + (0.477 if low else 0.111) * recognise
                + 0.165 * lift
                - (0.122 if low else 0.431) * grieve
                - 0.065 * fall,
            )
        )
        rot = Q(
            Y,
            s
            * (
                0.067 * sin(p)
                - 0.201 * tip
                + 0.193 * lead
                - 0.129 * back
                + 0.226 * knock
            ),
        ) @ Q(
            X,
            0.049 * cos(p)
            + 0.136 * walk
            + 0.054 * listen
            - 0.219 * rise
            + 0.238 * lead
            - 0.193 * recognise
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
        pendulum = (
            Q(
                X,
                0.041 * cos(p + s)
                + 0.079 * s * walk * sin(p)
                + 0.054 * tip
                - 0.056 * listen
                + 0.043 * rise
                + 0.042 * lead
                + 0.113 * knock
                - 0.057 * catch
                - 0.039 * recognise
                - 0.061 * fall,
            )
            if low
            else Q(
                Y,
                0.062 * cos(p)
                + 0.341 * tip
                + 0.274 * listen
                - 0.171 * rise
                - 0.162 * knock
                + 0.146 * lift,
            )
            @ Q(
                X,
                0.141 * sin(p)
                - 0.536 * listen
                + 1.081 * lead
                + 0.282 * knock
                + 0.782 * fall,
            )
        )
        key("Bowl" if low else "Reed", rot.inverted() @ pendulum)
        n = f"Memory.{s}"
        key(n, Q(), -shift)
        b = rig.pose.bones[n]
        f = 56 if low else 34
        b.scale = (0.0002 + 0.9998 * cue(f - 7, f, f + 4, f + 17),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
