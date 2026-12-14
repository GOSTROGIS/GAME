"""Bolette Venn • Salt Watch examiner’s taster. Blender 4.3 -- model.glb."""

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
    "Bolette Venn", bpy.data.armatures.new("False sample")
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
rng = random.Random(490462)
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
    elbow = V((s * 0.447, 0.016, 1.319))
    wrist = V((-0.501, -0.376, 1.374)) if s < 0 else V((0.531, -0.203, 1.691))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.211 * s * X, root + 0.233 * s * X - 0.571 * Z, "Root")
    joint(
        f"Flask.{s}",
        root + 0.218 * s * X + 0.117 * F,
        root + 0.218 * s * X + 0.117 * F - 0.187 * Z,
        "Root",
    )
    joint(f"Grip.{s}", wrist + 0.063 * F, wrist + 0.146 * F, f"Hand.{s}")
knuckle = 0.091 * F + 0.029 * Z
sample = {s: arms[s][2] + knuckle for s in sides}
for s in sides:
    c = sample[s]
    joint("Sample" if s < 0 else "Clove", c, c + 0.097 * Z, "Root")
mark = V((0, -2.194, 0.116))
joint("Tears", mark, mark + 0.189 * Z, "Root")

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
    Path(__file__).resolve().parents[3] / "site/factions/bitter_guard/bolette_venn.png"
)
panel = mesh.front = paint(
    "Clove velvet", painting if painting.is_file() else Path("bolette_venn.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Salt Watch", (0.122, 0.056, 0.031), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Ink curls", (0.024, 0.017, 0.015), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.071, 0.069, 0.061), rough=0.784)
pearl = finish("Opal", (0.803, 0.729, 0.596), 0.121, 0.129)
brass = finish("Cast brass", (0.388, 0.201, 0.071), 0.774, 0.327)
tar = finish("Oiled leather", (0.067, 0.029, 0.013), 0.051, 0.551)
gilt = finish("Filed edges", (0.636, 0.386, 0.164), 0.689, 0.394)
charcoal = finish("Blackened brass", (0.073, 0.046, 0.026), 0.781, 0.359)
glass = finish("Bubbled glass", (0.224, 0.267, 0.213), 0.334, 0.217)
iron = finish("Thorn iron", (0.127, 0.088, 0.069), 0.731, 0.311)
scar = finish("Scar edge", (0.391, 0.074, 0.057), 0.029, 0.602)
dried = finish("Vintage wine", (0.059, 0.012, 0.021), 0.037, 0.671)
glow = finish("Calder sample", (0.776, 0.301, 0.053), 0.081, 0.426, 1.403)
glow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.776,
    0.301,
    0.053,
    1,
)
salt = finish("False tears", (0.427, 0.857, 0.791), 0.081, 0.363, 1.108)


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
    (-281, 0.1, -93, 0.1),
    (-263, 61, -103, 79),
    (-236, 113, -89, 107),
    (-189, 149, -51, 157),
    (-144, 177, -31, 183),
    (-104, 192, -11, 201),
    (-73, 194, -1, 203),
    (-34, 189, 3, 207),
    (0, 181, 7, 207),
    (61, 177, 19, 226),
    (111, 168, 22, 219),
    (169, 149, 23, 181),
    (215, 111, 31, 148),
    (247, 71, 36, 83),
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
    f = 0.041 * x * g(x, z + 77, 114, 53)
    x = abs(x)
    f -= 29 * g(x - 114, z + 76, 57, 59) + 18 * g(x - 73, z + 43, 58, 42)
    f += 13 * g(x - 79, z, 52, 26) - 14 * g(x - 78, z - 37, 71, 27)
    f -= (
        21 * g(x, z - 17, 31, 47)
        + 32 * g(x, z + 37, 44, 58)
        + 39 * g(x, z + 76, 47, 31)
    )
    f -= 31 * g(x - 41, z + 83, 23, 23) + 16 * g(x, z + 94, 18, 19)
    f += 11 * g(x - (49 - (z + 96) * 0.423), z + 145, 9, 41)
    f -= 23 * g(x, z + 141, 79, 44) + 5 * g(x - 15, z + 119, 9, 22)
    f += 11 * g(x, z + 186, 58, 17) - 12 * g(x, z + 217, 47, 35)
    f += 4 * g(x - 121, z + 27 + 0.004 * (x - 81) ** 2, 41, 6)
    f += 17 * g(x - 39, z + 92, 13, 7) + 8 * g(x - 61, z + 84, 8, 13)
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


tone = np.random.default_rng(81289).normal(0.935, 0.067, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.319 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.141 * dapple(42, -91, 32, 18)
    + 0.201 * dapple(0, -104, 39, 9)
    + 0.091 * dapple(122, -147, 31, 42)
)
tone += 0.129 * dapple(0, -49, 29, 48) + 0.103 * dapple(103, -72, 32, 29)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.392, 0.249, 0.186]
pix[:, :, 0] += 0.049 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(67):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Taster", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Bolette • Clove freckles", width=W, height=D)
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


grid(115, 127, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.207 * Z, 0.071 * X, 0.076 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 82 * u),
            -5 + 9 * u + f * (-13 + 26 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Clove brown " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Bolette iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.474) * 82
            dz = (v - 0.624) * 24 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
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
                        (0.207 + tint, 0.097 + tint, 0.051 + tint)
                        if r <= 16
                        else (0.446, 0.399, 0.368)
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
    bead(aperture(0.469 - 0.021 * s, 0.751) + F * 0.00047, 0.00131, H, pearl)
    tube(
        lambda t: facepos(s * (17 + 36 * t), -97 + 4 * t + 6 * sin(pi * t), 3),
        lambda t: 0.0032 * sin(pi * t) ** 0.61,
        H,
        fold,
        19,
        7,
    )
    tube(
        lambda t: facepos(s * (44 + 17 * sin(pi * t)), -68 - 32 * t, 1),
        lambda t: 0.00157 * sin(pi * t) ** 0.63,
        H,
        blush,
        15,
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
        z = 27 + 27 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.002 * (1.1 - t),
            H,
            rng.choice([hair, ash, fold]),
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
    oval(facepos(s * 41, -92, 4.7), 0.006 * X, 0.002 * F, 0.0021 * Z, fold, H)
    ear = pt(s * 179, -2, -67)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    ring(ear + s * 0.016 * X - 0.042 * Z, X * 0.013, Z * 0.019, 0.003, H, brass)


def mouth(u, v, k):
    x = 175 * (u - 0.5)
    z = (
        -151
        + 5 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((1 if k else -2) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((22 if k else -25) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (11.1 + 8.1 * sin(pi * v) - 13.1 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.105, 0.042, 0.032), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**3.1))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.343, 0.219, 0.165]) + grad * np.array(
    [-0.057, -0.119, -0.074]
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
# The examiner presses a pinch of clove into the bridge of her nose.
for i in range(63):
    x = rand(-51, 52)
    z = rand(-83, -39) - 0.23 * abs(x)
    bead(facepos(x, z, 1), rand(0.00043, 0.00131), H, rng.choice([gilt, tar, brass]))
for s in sides:
    for j in range(3):
        arc(
            [
                facepos(s * (117 + k * 7), -7 + 4 * j + k * (j - 1.4) * 1.93, 1)
                for k in range(6)
            ],
            lambda t: 0.00065 * (1.1 - t),
            H,
            blush,
        )
oval(head + 0.029 * Y + 0.048 * Z, 0.119 * X, 0.118 * Y, 0.114 * Z, hair, H, 27, 16)
for j in range(44):
    a = rand(-1.67, 1.67)
    center = (
        head
        + 0.122 * sin(a) * X
        + 0.103 * cos(a) * F
        + (0.121 - 0.163 * (abs(a) / 1.67) ** 1.83 + rand(-0.014, 0.014)) * Z
    )
    d = cos(a) * X + sin(a) * Y
    n = sin(a) * X + cos(a) * F
    oval(center, d * 0.022, n * 0.022, Z * 0.022, hair, H, 11, 7)
    for k in range(3):

        def curl(t):
            u = t * 8.4 + k
            return (
                center
                + 0.021 * cos(u) * d
                + 0.021 * sin(u) * Z
                + n * (0.012 * t + 0.005 * k)
            )

        tube(
            curl,
            0.004 - 0.00096 * k,
            H,
            rng.choice([hair, ash]) if k == 2 else hair,
            15,
            5,
        )


# Folded linen over a stiff square cornette, iron thorn combs.
def cap(t, v):
    a = tau * v

    def corner(x):
        return (1 if x >= 0 else -1) * abs(x) ** (0.91 - 0.52 * t)

    r = 0.143 + 0.062 * t + 0.009 * sin(13 * a + t * 6)
    front = max(0, cos(a)) ** 2
    return (
        head
        + X * r * corner(sin(a))
        + (r * corner(cos(a)) - 0.067 - 0.151 * t) * F
        + Z
        * (
            -0.149
            + 0.307 * front
            + t * (0.414 - 0.307 * front)
            + 0.058 * t * sin(3 * a + 0.1)
            + 0.019 * sin(t * 15) * cos(a)
        )
    )


grid(
    22,
    68,
    lambda t, v: (cap(t, v), H, uv(222 + 19 * cos(tau * v), 146 - t * 99)),
    panel,
)
for i in [0, 0.129, 0.963, 1]:
    tube(lambda v: cap(i, v), 0.008, H, panel, 69, 7, sampled(251, 63, 13, 11))
grid(
    6,
    68,
    lambda t, v: (
        cap(1, v).lerp(head + 0.211 * Y + 0.242 * Z, t),
        H,
        uv(211 + 7 * t, 68 + 18 * v),
    ),
    panel,
)
for s in sides:

    def thorn(t):
        return (
            cap(0.119 + 0.713 * t, s * (0.187 - 0.099 * t)) + 0.013 * s * X + 0.009 * Z
        )

    tube(thorn, 0.0053, H, iron, 18, 7)
    for j in range(7):
        p = thorn((j + 1) / 9)
        q = p + 0.061 * Z + 0.048 * s * (-1) ** j * X + 0.029 * F
        arc(
            [p, p.lerp(q, 0.571) - 0.014 * Z, q],
            lambda t: 0.007 * (1.021 - t),
            H,
            iron,
            7,
            5,
        )


# Heavy wool dalmatic lined in scales with hammered and rolled lower lips.
def gown(t, a, r=0):
    h = t * 1.336 + 0.399
    w = mesh.smooth(
        [0.423, 0.413, 0.357, 0.304, 0.289, 0.278, 0.261, 0.277, 0.285, 0.149], 9 * t
    )
    d = mesh.smooth(
        [0.361, 0.354, 0.303, 0.261, 0.223, 0.201, 0.202, 0.221, 0.172, 0.114], 9 * t
    )
    pleat = (sin(27 * a + t * 4) * 0.013 + 0.007 * sin(57 * a)) * (1 - t) + r
    return (
        (w + pleat) * sin(a) * X
        + (d + pleat) * cos(a) * F
        + (h + 0.011 * cos(19 * a) * (1 - t) ** 2) * Z
    )


def cloth(t, a):
    if t < 0.437:
        return mix(
            "Hem" if cos(a) > 0.521 else "Skirt." + str(1 if sin(a) > 0 else -1),
            "Root",
            ease(t / 0.449),
        )
    return mix("Root", "Chest", ease((t - 0.469) / 0.231))


grid(
    33,
    88,
    lambda t, v: (
        gown(t, tau * v),
        cloth(t, tau * v),
        uv(208 + 22 * sin(7 * tau * v), 571 - 368 * t),
    ),
    panel,
)
for j in range(4):
    for i in range(28):
        mid = (i + 0.5 + j % 2 * 0.5) * tau / 28
        if cos(mid) > 0.91:
            continue

        def scale(t, v):
            a = mid + (v - 0.5) * 0.242 * (1 - 0.192 * t**7)
            f = 0.417 - j * 0.081 - 0.094 * t + 0.014 * (2 * v - 1) ** 4 * t
            return gown(f, a, 0.011 + 0.042 * t), cloth(f, a)

        grid(
            5,
            6,
            lambda t, v: (*scale(t, v), (t, v)),
            brass if (j + i) % 3 else iron,
            True,
        )
        tube(lambda v: scale(1, v)[0], 0.0031, scale(1, 0.5)[1], gilt, 7, 4)
        c, w = scale(0.516, 0.5)
        bead(c + 0.004 * (sin(mid) * X + cos(mid) * F), 0.009, w, charcoal)


def panelcloth(t, v):
    a = (v - 0.5) * (0.863 + 0.141 * t)
    f = 0.999 - t * (1.063 - 0.033 * cos(5 * v))
    c = gown(max(0.009, f), a, 0.046 + 0.027 * t)
    return c + min(0, f - 0.009) * 1.336 * Z, cloth(f, a)


grid(
    49,
    36,
    lambda t, v: (*panelcloth(t, v), uv(242 + 76 * v, 161 + 414 * t)),
    panel,
    True,
)
for v in [0, 1]:
    tube(
        lambda t: panelcloth(t, v)[0], 0.0061, lambda t: panelcloth(t, v)[1], brass, 47
    )
    stitch(
        lambda t: panelcloth(t, 0.035 + 0.93 * v)[0] + 0.0031 * F,
        lambda t: panelcloth(t, v)[1],
        gilt,
        63,
        0.0017,
    )
for t in [0.112, 0.489, 0.741]:
    for s in sides:

        def clove(u):
            return (
                panelcloth(t + 0.064 * u, 0.5 + s * 0.241 * (1 - u) ** 2)[0] + 0.011 * F
            )

        tube(clove, 0.004, lambda u: panelcloth(t + 0.064 * u, 0.5)[1], brass, 12)
        q = clove(0)
        for v in [-1, 0, 1]:
            bead(
                q + 0.009 * v * X - 0.003 * abs(v) * Z,
                0.0081,
                panelcloth(t, 0.5)[1],
                gilt,
            )
# Two wrapped folds below her jaw.
for j in range(3):

    def neck(t):
        a = tau * t
        return (
            0.124 * sin(a) * X
            + 0.123 * cos(a) * F
            + (1.715 + j * 0.025 + 0.024 * (-1) ** j * sin(a) - 0.031 * cos(a)) * Z
        )

    tube(neck, 0.029, torso, panel, 37, 10, sampled(251, 133, 28, 15))
for h in [0.446, 0.486]:
    tube(
        lambda t: gown(h, tau * t, 0.031 + 0.053 * max(0, cos(t * tau)) ** 14),
        0.021,
        waist,
        tar,
        49,
        8,
    )
# The bandolier carries stoppered samples on individual ferrules.
for sign in sides:

    def strap(t, v=0.5):
        a = sign * (1.028 - 2.116 * t + (v - 0.5) * 0.479) + (pi if sign < 0 else 0)
        f = 0.993 - 0.536 * t
        return gown(f, a, 0.069 + 0.019 * max(0, cos(a)))

    def belt(t):
        return cloth(0.993 - 0.536 * t, 0)

    grid(
        28,
        9,
        lambda t, v: (strap(t, v), belt(t), uv(319 + 12 * v, 159 + 55 * t)),
        panel,
        sign > 0,
    )
    for v in [0, 1]:
        tube(lambda t: strap(t, v), 0.0069, belt, tar, 29)
        stitch(
            lambda t: strap(t, 0.064 + 0.872 * v) + 0.003 * sign * F,
            belt,
            brass,
            44,
            0.0018,
        )
    for i in range(10):
        t = 0.184 + 0.084 * i
        w = belt(t)
        c = strap(t) + 0.024 * sign * F
        ring(c, 0.026 * X, 0.027 * Z, 0.005, w, brass, 12, 5)
        if sign < 0:
            tube(lambda u: c + X * 0.052 * (u - 0.5), 0.003, w, gilt, 4)
        else:
            arc(
                [c + 0.032 * Z, c - 0.048 * Z],
                lambda u: 0.009 + 0.011 * ease(u * 2),
                w,
                glass,
                9,
                9,
            )
            oval(
                c - 0.043 * Z,
                0.019 * X,
                0.021 * Y,
                0.021 * Z,
                glow if i % 3 == 1 else dried,
                w,
                11,
                7,
            )
            ring(c + 0.016 * Z, 0.013 * X, 0.013 * Y, 0.005, w, gilt, 10, 5)
            bead(c + 0.031 * Z, 0.012, w, tar)
for s in sides:
    w = group(f"Flask.{s}")
    c = root + 0.261 * s * X + 0.159 * F - 0.137 * Z
    textile(c, 0.098 * X, 0.071 * Y, 0.117 * Z, w, (155, 409), 21, 13)
    ring(c + 0.023 * Z, 0.094 * X, 0.068 * Y, 0.011, w, tar)
    for j in range(3):
        p = c + 0.076 * F + (j - 1) * 0.033 * X
        arc([p + 0.026 * Y + 0.083 * Z, p, p - 0.098 * Z], 0.006, w, brass)
        ring(p - 0.106 * Z, 0.016 * X, 0.021 * Z, 0.004, w, gilt, 13, 6)
grid(
    8,
    37,
    lambda t, v: (
        neck(v).lerp(head - 0.159 * Z, t),
        torso,
        uv(259 + 14 * v, 139 + 9 * t),
    ),
    panel,
)
# Frayed wine-coloured half cape tucked behind the armour panels.
for s in sides:

    def cape(t, v):
        a = s * (1.977 + 1.319 * v)
        r = 0.191 + 0.197 * t + 0.033 * t * sin(29 * v) + 0.019 * cos(14 * v + t)
        h = 1.681 - t * (
            1.15 + 0.081 * sin(11 * v + s) + 0.067 * cos(6 * v) + 0.021 * sin(37 * v)
        )
        return X * sin(a) * r + F * cos(a) * (r + 0.117 * t) + h * Z

    def wr(t):
        return mix("Chest", f"Skirt.{s}", ease((t - 0.166) / 0.586))

    grid(
        21,
        33,
        lambda t, v: (cape(t, v), wr(t), uv(247 + 61 * v, 439 + 121 * t)),
        panel,
        s > 0,
    )
    tube(lambda t: cape(t, 0.011), 0.007, wr, dried, 21)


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
        [0.133, 0.139, 0.141, 0.131, 0.129, 0.111, 0.084, 0.091, 0.079],
        lambda u, v: uv(174 + 19 * sin(tau * v), 513 + 152 * u),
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
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (155, 704))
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
        [0.128, 0.136, 0.118, 0.124, 0.147, 0.131, 0.119, 0.085, 0.057],
        lambda u, v: uv(
            194 + 15 * sin(tau * v),
            202 + 59 * u,
        ),
    )
    textile(a, 0.101 * X, 0.104 * Y, 0.117 * Z, group(upper), (201, 217))
    # Padded sleeves are cross-quilted. A twisted strand borders each cuff.
    for j in range(7):
        for sign in sides:
            tube(
                lambda u: sleeve(0.089 + 0.715 * u, j / 7 + sign * u * 0.781),
                0.0034,
                lambda u: sw(0.089 + 0.715 * u),
                panel,
                34,
                4,
                sampled(186, 214, 19, 19),
            )
    for t in [0.117, 0.819, 0.852, 0.946, 0.979]:
        tube(lambda v: sleeve(t, v), 0.011, sw(t), tar if t > 0.91 else brass, 32, 6)
    grid(
        7,
        27,
        lambda u, v: (
            sleeve(0.816 + 0.171 * u, v)
            + 0.009
            * (
                sleeve(0.816 + 0.171 * u, v) - path([a, k, h], 0.816 + 0.171 * u)
            ).normalized(),
            sw(0.816 + 0.171 * u),
            (u, v),
        ),
        tar,
    )
    w = group(f"Hand.{s}")
    g = group(f"Grip.{s}")
    oval(h + 0.036 * F, 0.045 * X, 0.069 * Y, 0.036 * Z, skin, w, 14, 11)
    c = sample[s]
    for j in range(4):
        p = c + s * (j - 1.5) * 0.022 * X
        pts = [
            p - 0.036 * F - 0.041 * Z,
            p + 0.011 * F - 0.059 * Z,
            p + 0.039 * F - 0.037 * Z,
            p + 0.044 * F + 0.003 * Z,
            p + 0.033 * F + 0.019 * Z,
        ]
        arc(pts, lambda t: 0.0134 - 0.004 * t, g, skin, 16, 8)
        oval(pts[-1] + 0.007 * F - 0.008 * Z, 0.007 * X, 0.003 * Y, 0.009 * Z, ash, g)
    arc(
        [
            h + 0.029 * F + 0.017 * Z,
            c - 0.047 * s * X - 0.019 * F + 0.031 * Z,
            c - 0.043 * s * X + 0.019 * F + 0.036 * Z,
        ],
        lambda t: 0.019 - 0.007 * t,
        w,
        skin,
    )

# The assay spoon rests in the crook between the thumb and forefinger.
w = group("Hand.-1")
p = sample[-1] + 0.049 * F - 0.017 * Z
arc([p - 0.238 * X, p, p + 0.416 * X], 0.009, w, silver, 12, 8)
for j in range(9):
    c = p - (0.061 + 0.017 * j) * X
    ring(c, 0.016 * Y, 0.017 * Z, 0.004, w, brass, 10, 5)
for j in range(6):
    r = 0.019 + 0.006 * j
    c = p + (0.069 + j * 0.039 + 0.006 * j * j) * X

    def bowl(t, v):
        a = tau * v
        return (
            c + r * t * (sin(a) * X + cos(a) * Y) + r * t**2 * (0.523 * Z + 0.304 * Y)
        )

    grid(6, 21, lambda t, v: (bowl(t, v), w, (t, v)), silver)
    tube(lambda v: bowl(1, v), 0.0031, w, gilt, 22, 5)
for s in sides:
    w = group("Sample" if s < 0 else "Clove")
    c = sample[s]

    def vessel(t, v):
        a = tau * v
        r = mesh.smooth(
            [0.009, 0.029, 0.037, 0.039, 0.038, 0.027, 0.013, 0.011, 0.012], t * 8
        )
        return c + (0.117 * t - 0.044) * Z + r * (sin(a) * X + cos(a) * F)

    grid(
        18, 19, lambda t, v: (vessel(t * 0.613, v), w, (t, v)), salt if s < 0 else glow
    )
    grid(12, 19, lambda t, v: (vessel(0.613 + t * 0.387, v), w, (t, v)), glass)
    for f in [0.141, 0.627, 0.947]:
        tube(lambda v: vessel(f, v), 0.003, w, brass, 19, 5)
    bead(c + 0.076 * Z, 0.018, w, tar)
    bead(c + 0.087 * Z, 0.011, w, gilt)
# Brine crystallises along five rings. The inner ring breaks into splinters.
w = group("Tears")
for j in range(5):
    r = 0.111 + j * 0.067
    ring(mark - 0.096 * Z, r * X, r * Y, 0.008 - 0.0009 * j, w, salt, 38, 5)
for i in range(46):
    a = i * 2.399
    h = rand(0.167, 0.718)
    r = 0.266 * (1 - h) + 0.033
    d = cos(a) * X + sin(a) * F
    c = mark - 0.088 * Z + r * 0.617 * d
    arc(
        [c, c + 0.341 * h * Z + 0.349 * r * d, c + h * Z + 0.591 * r * d],
        lambda t: 0.032 * (1.001 - t),
        w,
        salt if i % 3 else pearl,
        6,
        4,
    )
    bead(c + (h + 0.067) * Z + 0.596 * r * d, 0.014, w, salt)
mesh.finish("False sample")
counts = dict(Idle=112, Move=49, Attack=94, Hit=29, Victory=108, Yield=87)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    walk = float(name == "Move")
    inspect = beat("Idle", 0.041, 0.337, 0.643, 0.963)
    test = cue(2, 13, 14, 21)
    toss = cue(11, 21, 23, 34)
    catch = cue(27, 37, 38, 45)
    cast = cue(36, 47, 54, 68)
    count = cue(51, 68, 71, 92)
    hit = beat("Hit", 0.009, 0.183, 0.227, 0.624)
    recoil = beat("Hit", 0.257, 0.471, 0.571, 0.984)
    lift = beat("Victory", 0.081, 0.334, 0.621, 0.924)
    salute = beat("Victory", 0.211, 0.413, 0.526, 0.872)
    yield_arm = beat("Yield", 0.011, 0.693)
    fold = beat("Yield", 0.302, 0.925)
    shift = V(
        (
            0.017 * sin(p)
            + 0.053 * walk * cos(p)
            + 0.093 * test
            - 0.083 * cast
            - 0.122 * hit,
            0.012 * cos(p)
            + 0.052 * test
            - 0.183 * cast
            + 0.135 * hit
            - 0.061 * yield_arm,
            -0.032
            + 0.017 * sin(p)
            - 0.032 * walk
            - 0.026 * walk * cos(2 * p)
            - 0.139 * test
            + 0.011 * toss
            - 0.039 * catch
            - 0.087 * cast
            - 0.063 * hit
            - 0.126 * recoil
            - 0.247 * yield_arm,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.217 * cos(phase) * Y + 0.146 * max(0, sin(phase)) ** 2 * Z
        )
        u, v, slide = solve(a, k, h, a + shift, target, F + 0.229 * s * X)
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
                    + 0.019 * sin(p)
                    + 0.141 * walk
                    + 0.138 * test
                    + 0.096 * cast
                    + 0.143 * hit
                    + 0.211 * fold
                ),
            )
            @ Q(X, -0.011 - 0.147 * walk * cos(phase) - 0.064 * test - 0.097 * fold),
        )
        key(
            f"Flask.{s}",
            Q(
                Y,
                -s
                * (
                    0.133 + 0.071 * cos(p) + 0.194 * toss + 0.229 * hit + 0.131 * salute
                ),
            )
            @ Q(X, -0.271 + 0.125 * walk * sin(phase) + 0.179 * cast - 0.098 * fold),
        )
    key(
        "Hem",
        Q(
            X,
            -0.041
            - 0.273 * walk
            - 0.136 * test
            - 0.139 * cast
            - 0.131 * hit
            - 0.367 * yield_arm,
        ),
    )
    turn = Q(
        Z,
        0.039 * sin(p)
        + 0.129 * walk * cos(p)
        + 0.198 * inspect
        + 0.279 * test
        - 0.079 * toss
        + 0.411 * catch
        - 0.539 * cast
        + 0.221 * hit
        - 0.203 * recoil
        - 0.227 * salute,
    ) @ Q(
        X,
        0.043 * cos(p)
        + 0.075 * walk
        - 0.043 * inspect
        + 0.237 * test
        - 0.133 * toss
        + 0.293 * cast
        - 0.317 * hit
        + 0.248 * recoil
        - 0.116 * lift
        + 0.479 * yield_arm,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.102 * sin(p)
            - 0.184 * walk * cos(p)
            + 0.326 * inspect
            - 0.451 * test
            + 0.168 * toss
            + 0.145 * catch
            + 0.462 * cast
            - 0.211 * hit
            - 0.281 * recoil
            + 0.279 * salute,
        )
        @ Q(
            X,
            0.026 * cos(p)
            + 0.039 * inspect
            + 0.153 * test
            - 0.304 * toss
            + 0.116 * catch
            - 0.094 * cast
            + 0.364 * count
            + 0.137 * recoil
            - 0.211 * lift
            + 0.163 * salute
            + 0.369 * fold,
        )
        @ Q(
            Y,
            0.017 * sin(p)
            - 0.167 * inspect
            + 0.161 * catch
            + 0.239 * hit
            + 0.154 * fold,
        ),
    )
    hold = {}
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.021 * sin(p)
                    - 0.101 * inspect
                    + 0.159 * test
                    + 0.227 * toss
                    + 0.091 * catch
                    - 0.173 * cast
                    + 0.094 * hit
                    - 0.117 * lift,
                    -0.105 * walk * cos(p)
                    - 0.136 * test
                    - 0.163 * toss
                    - 0.151 * catch
                    - 0.139 * cast
                    - 0.076 * recoil
                    - 0.163 * salute,
                    0.023 * cos(p)
                    + 0.041 * walk
                    + 0.019 * inspect
                    - 0.188 * test
                    + 0.453 * toss
                    + 0.033 * catch
                    - 0.101 * cast
                    + 0.276 * hit
                    + 0.327 * lift
                    - 0.163 * fold,
                )
            )
            rot = Q(
                Y,
                0.076 * sin(p)
                + 0.112 * inspect
                + 0.174 * test
                - 0.259 * toss
                + 0.219 * hit
                - 0.163 * salute,
            ) @ Q(
                X,
                0.049 * cos(p)
                - 0.224 * test
                + 0.129 * toss
                + 0.137 * cast
                - 0.089 * lift
                + 0.281 * fold,
            )
        else:
            goal = h + V(
                (
                    0.018 * sin(p)
                    - 0.249 * inspect
                    - 0.117 * test
                    - 0.173 * toss
                    - 0.103 * catch
                    - 0.461 * cast
                    - 0.229 * count
                    + 0.079 * hit
                    - 0.217 * salute,
                    0.088 * walk * cos(p)
                    - 0.216 * inspect
                    - 0.161 * test
                    - 0.266 * toss
                    - 0.195 * catch
                    - 0.751 * cast
                    - 0.296 * count
                    - 0.188 * lift
                    - 0.229 * yield_arm,
                    0.028 * cos(p)
                    + 0.049 * walk
                    + 0.197 * inspect
                    - 0.291 * test
                    + 0.249 * toss
                    - 0.311 * catch
                    - 0.359 * cast
                    - 0.141 * count
                    - 0.277 * recoil
                    + 0.386 * lift
                    + 0.113 * salute
                    - 0.443 * fold,
                )
            )
            rot = Q(
                Y,
                0.064 * sin(p)
                - 0.324 * inspect
                + 0.144 * test
                - 0.139 * toss
                + 0.214 * recoil
                - 0.211 * salute,
            ) @ Q(
                X,
                0.076 * cos(p)
                - 0.197 * test
                + 0.167 * toss
                + 0.731 * cast
                + 0.273 * count
                - 0.271 * hit
                - 0.237 * salute
                + 0.533 * fold,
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
        key(
            f"Grip.{s}",
            Q(
                X,
                -0.042
                + 0.027 * sin(p)
                + 0.691 * cue(16, 22, 28, 34)
                + (0.586 * cue(40, 45, 57, 68) if s > 0 else 0),
            ),
        )
        hold[s] = (target + rot @ knuckle, rot)
    # The decoy leaves the right hand. Both land in the opposite palm.
    exchange = cue(18, 34, 65, 81)
    arc_height = sin(pi * exchange)
    release = cue(41, 54, 61, 65)
    for s, prop in [(-1, "Sample"), (1, "Clove")]:
        left, left_rot = hold[s]
        right, right_rot = hold[-s]
        pos = left.lerp(right, exchange) + arc_height * (
            (0.391 if s < 0 else 0.177) * Z - s * 0.169 * F
        )
        q = left_rot.slerp(right_rot, exchange) @ Q(Z, s * arc_height * 0.749)
        if s < 0:
            pos = pos.lerp(mark - shift, release) + 0.356 * sin(pi * release) * Z
            q = q.slerp(Q(X, 1.091), release)
        key(prop, q, pos - sample[s])
    key("Tears", Q(Z, 0.39 * sin(p)), -shift)
    for n, scale in [
        ("Tears", cue(51, 54, 59, 71)),
        ("Sample", 1 - cue(54, 58, 65, 71)),
    ]:
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * scale,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
