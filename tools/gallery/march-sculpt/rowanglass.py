"""Rowan Glass • Keeper of north. Blender 4.3 -- model.glb."""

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
    "Rowan Glass", bpy.data.armatures.new("True north")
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
rng = random.Random(351663)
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
    hip = V((s * 0.146, 0, 1.067))
    knee = V((s * 0.161, -0.079, 0.578))
    ankle = V((s * 0.211, 0.016 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.261, 0, 1.639))
    elbow = V((s * 0.464, -0.062, 1.353))
    wrist = V((-0.469, -0.417, 1.786)) if s < 0 else V((0.493, -0.342, 1.383))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.191 * s * X, root + 0.299 * s * X - 0.414 * Z, "Root")
    t = wrist + 0.083 * F + 0.036 * Z
    joint("Rod" if s > 0 else "Strap", t, t + 0.127 * Z, f"Hand.{s}")
    c = V((s * 0.197, 0.024, 1.586))
    joint(f"Mantle.{s}", c, c - 0.52 * Z, "Chest")
dial = arms[-1][2] + 0.083 * F - 0.312 * Z
joint("Needle", dial, dial + 0.133 * Z, "Strap")
c = V((0, -2.116, 0.044))
joint("North", c, c + 0.314 * Z, "Root")
joint("Case", V((0.263, -0.181, 1.174)), V((0.263, -0.181, 0.746)), "Root")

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
    / "site/factions/unwritten_roads/rowan_glass.png"
)
panel = mesh.front = paint(
    "Survey velvet", painting if painting.is_file() else Path("rowan_glass.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.199, 0.078, 0.032), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sloe", (0.018, 0.009, 0.004), rough=0.631)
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
plum = finish("Plum", (0.079, 0.024, 0.047), rough=0.896)
wine = finish("Marsh teal", (0.017, 0.053, 0.066), rough=0.638)
warm = finish("Northern star", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Needle", (0.847, 0.011, 0.003), 0.017, 0.501, 2.281)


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
    (-244, 117, -117, 96),
    (-211, 139, -67, 139),
    (-172, 163, -32, 171),
    (-127, 168, -12, 191),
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
    f -= 34 * g(x - 111, z + 66, 58, 44) + 5 * g(x - 76, z + 57, 41, 38)
    f += 19 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 51 * g(x + s * 3, z + 44, 26, 51)
        + 48 * g(x, z + 84, 29, 26)
    )
    f -= 29 * g(x - 37, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 5 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 7 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 3.6 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 24 * g(x - 34, z - 49, 29, 17)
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


tone = np.random.default_rng(337125).normal(0.969, 0.048, (D, W))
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
pix[:, :, :3] = tone[:, :, None] * [0.438, 0.267, 0.167]
pix[:, :, 0] += 0.048 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(91):
    u = rng.choice([1, -1]) * rng.randrange(22, 111)
    v = rng.randrange(83, 116)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.439, 0.771)
complexion = finish("Weathered", (0.196, 0.077, 0.032), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Rowan • Old sun", width=W, height=D)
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
            1 + 7 * u + f * (-16 + 29 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Amethyst " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Rowan iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.47) * 82
            dz = (v - 0.511) * 26 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.029, 0.021, 0.028)
                if (r < 9.45 if s < 0 else (abs(dx) - 7.34) ** 2 + dz**2 < 36)
                else (
                    (0.109, 0.108, 0.142)
                    if 18 < r < 20
                    else (
                        (0.386 + tint, 0.287 + tint, 0.468 + tint)
                        if r <= 18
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
    bead(aperture(0.57 - 0.047 * s, 0.731) + F * 0.00047, 0.00131, H, pearl)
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
        z = 38 + 33 * sin(i * pi / 23) + s * 3 - 0.42 * i + rand(-3, 3)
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
    x = 159 * (u - 0.5)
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
rgba[:, :, :3] = np.array([0.251, 0.162, 0.093]) + grad * np.array(
    [-0.119, -0.129, -0.121]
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
oval(head + 0.041 * Y + 0.051 * Z, 0.111 * X, 0.118 * Y, 0.123 * Z, hair, H, 24, 15)
oval(head + 0.097 * Y - 0.019 * Z, 0.109 * X, 0.083 * Y, 0.146 * Z, hair, H, 21, 14)
for s in sides:
    for i in range(41):
        p = head + V((s * rand(0.006, 0.043), rand(-0.028, 0.041), rand(0.127, 0.157)))
        q = head + V((s * rand(0.079, 0.119), rand(-0.079, 0.089), rand(0.093, 0.159)))
        end = head + V(
            (s * rand(0.107, 0.147), rand(-0.053, 0.094), rand(-0.169, -0.023))
        )

        def lock(t):
            b = (11 + i * 0.13) * t + i * 0.714
            return (
                path([p, q, end], t)
                + 0.029 * sin(b) * X
                + 0.019 * cos(b) * Y
                + 0.021 * sin(b + 0.77) * Z
            )

        tint = ash if s > 0 and i % 3 and q.y < 0.02 else hair
        tube(lock, lambda t: 0.016 * (1.03 - t) ** 0.72 * ease(t * 9), H, tint, 29, 6)
        tube(
            lambda t: lock(t) + 0.009 * F + 0.006 * X,
            0.0011,
            H,
            scour if tint == ash else tar,
            26,
            4,
        )
    for i in range(27):
        z = rand(-119, -106)
        length = rand(71, 89)
        tube(
            lambda t: facepos(s * (2 + length * t), z - 39 * t**1.6, 9),
            lambda t: 0.003 * (1.031 - t) * ease(14 * t),
            H,
            hair if i % 5 else fold,
            16,
            5,
        )
    for i in range(23):
        a = i * 0.055

        def curl(t):
            r = 0.109 + 0.009 * sin(i + t * 13)
            return (
                head
                + s * r * sin(a + 0.146 * sin(t * 7 + i * 0.32)) * X
                + (0.077 + r * cos(a)) * Y
                + (0.119 - 0.256 * t - 0.038 * a) * Z
            )

        tube(
            curl,
            lambda t: 0.011 * sin(pi * t) ** 0.62,
            H,
            hair if i % 4 else fold,
            24,
            5,
        )
for i in range(86):
    x = rand(-61, 61)
    z = rand(-242, -192)
    p = facepos(x, z, -9)
    q = facepos(x * 0.84, z - 19, 14)
    a = facepos(x * 0.51, z - 27, 26) - rand(0.016, 0.037) * (1 - 0.004 * abs(x)) * Z
    arc([p, q, a], lambda t: 0.0042 * (1.04 - t), H, hair if i % 5 else fold, 13, 6)


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.349, 0.281, 0.904),
            (0.337, 0.267, 1.013),
            (0.287, 0.244, 1.116),
            (0.241, 0.198, 1.196),
            (0.236, 0.191, 1.314),
            (0.273, 0.188, 1.467),
            (0.269, 0.151, 1.632),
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
        uv(514 + 71 * sin(tau * v), 712 - 293 * t),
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
for i in range(8):
    bead(gown(0.136 + 0.094 * i, 0, 0.007), 0.009, gw(0.136 + 0.094 * i, 0), brass)
for j in range(3):
    tube(
        lambda t: gown(0.429 + 0.012 * j - 0.02 * cos(tau * t), tau * t, 0.026),
        0.016,
        waist,
        tar,
        51,
        6,
    )
ring(gown(0.419, 0, 0.048), 0.047 * X, 0.039 * Z, 0.007, waist, gilt, 8, 5)
tube(
    lambda t: gown(0.32 + 0.53 * t, -1.021 + 1.308 * t, 0.049),
    0.027,
    lambda t: gw(0.32 + 0.53 * t, 0),
    tar,
    29,
    8,
)
p = V((0.263, -0.181, 1.174))
w = group("Case")
arc([p, p - 0.467 * Z], 0.057, w, tar, 9, 14)
for z in [0.021, 0.197, 0.449]:
    ring(p - z * Z, 0.057 * X, 0.057 * Y, 0.007, w, brass)
oval(p, 0.057 * X, 0.057 * Y, 0.023 * Z, tar, w, 21, 9)
p = V((-0.169, -0.281, 1.054))
arc([p - 0.149 * X, p + 0.113 * X], 0.047, waist, scour, 11, 14)
ring(p, 0.048 * Y, 0.048 * Z, 0.008, waist, tar)
for s in sides:
    tube(
        lambda t: p
        + 0.114 * s * X
        + (0.011 + 0.033 * t) * (sin(tau * 3 * t) * Z + cos(tau * 3 * t) * Y),
        0.0043,
        waist,
        linen,
        51,
        5,
    )

    def cape(u, v):
        a = pi * v
        w = 0.019 * sin(a * 14 + u) + 0.009 * cos(a * 8 + 3 * u)
        x, y, z = profile(
            [
                (0.096, 0.105, 1.751),
                (0.227, 0.197, 1.669),
                (0.312, 0.237, 1.537),
                (0.347, 0.241, 1.432),
            ],
            u,
        )
        return (
            (x + w) * s * sin(a) * X
            + (y + w) * cos(a) * F
            + (0.031 * u + z - 0.083 * u * sin(a * 3 + 0.721)) * Z
        )

    grid(
        21, 58, lambda t, v: (cape(t, v), torso, uv(419 + 38 * v, 278 + 57 * t)), panel
    )
    for j in range(3):
        tube(
            lambda v: cape(0.729 + j * 0.099 + 0.021 * cos(v * 49), v),
            0.003,
            torso,
            scour if j == 2 else brass,
            68,
            5,
        )

    def mantle(t, v):
        x = 0.001 + 0.323 * v + 0.122 * t * v
        y = 0.109 + 0.074 * cos(3 * v) + 0.287 * t + 0.031 * t * sin(17 * v + 4 * t)
        return x * s * X + y * Y + (1.684 - 0.934 * t - 0.081 * t * sin(7 * v)) * Z

    def mw(t):
        return mix("Chest", f"Mantle.{s}", ease((t - 0.091) / 0.486))

    grid(
        31,
        31,
        lambda t, v: (mantle(t, v), mw(t), uv(389 + 24 * v, 451 + 123 * t)),
        panel,
    )
    tube(lambda v: mantle(0.961, v), 0.008, mw(0.961), scour, 28, 5)
    tube(lambda t: mantle(t, 1), 0.007, mw, reed, 34, 6)
    for j in range(6):
        tube(
            lambda t: cape(0.421 - t * 0.317, 0.047 + 0.936 * t)
            + (0.012 + 0.015 * j) * Z,
            lambda t: 0.024 * ease(t * 17) * ease((1 - t) * 17),
            torso,
            wine if j % 2 else blue,
            46,
            9,
        )
bead(cape(0.38, 0.011) + 0.026 * F, 0.026, torso, brass)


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
        [0.131, 0.139, 0.128, 0.113, 0.102, 0.096, 0.091, 0.088, 0.066],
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
        lambda u, v: (boot(u, v), shoe, uv(339 + 27 * sin(tau * v), 1396 - u * 66)),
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
    for j in range(9):
        u = 0.394 + j * 0.061
        tube(
            lambda v: sleeve(u + 0.024 * sin(v * tau * 3 + j), v),
            0.012,
            sw(u),
            plum if j < 8 else linen,
            31,
            6,
        )
    w = group(f"Hand.{s}")
    c = h + 0.083 * F + 0.036 * Z
    oval(h + 0.034 * F + 0.028 * Z, 0.047 * X, 0.051 * Y, 0.061 * Z, skin, w, 18, 11)
    for j in range(4):
        p = c + 0.024 * (j - 1.5) * Z
        pts = [
            p + 0.047 * s * X + 0.047 * Y,
            p + 0.047 * s * X + 0.006 * F,
            p + 0.024 * s * X + 0.033 * F + 0.014 * Z,
            p - 0.014 * s * X + 0.031 * F + 0.009 * Z,
            p - 0.03 * s * X + 0.009 * F,
        ]
        arc(pts, lambda t: 0.0137 - 0.004 * t, w, skin, 17, 7)
        bead(pts[3] + 0.008 * F, 0.006, w, nail)
    arc(
        [
            h - 0.021 * s * X,
            c - 0.034 * s * X + 0.043 * Y,
            c - 0.029 * s * X + 0.012 * Z,
        ],
        0.015,
        w,
        skin,
    )
    if s < 0:
        cw = group("Strap")
        arc([c + 0.074 * Z, c - 0.169 * Z], 0.021, cw, tar)
        bead(c - 0.129 * Z + 0.021 * F, 0.011, cw, gilt)
        ring(c - 0.171 * Z, 0.031 * X, 0.036 * Z, 0.006, cw, brass)
        oval(dial, 0.151 * X, 0.031 * Y, 0.151 * Z, brass, cw, 43, 13)
        oval(dial + 0.023 * F, 0.141 * X, 0.018 * Y, 0.141 * Z, linen, cw, 41, 15)
        for r in [0.117, 0.136, 0.153]:
            ring(dial + 0.039 * F, r * X, r * Z, 0.004, cw, gilt)
        for j in range(48):
            a = tau * j / 48
            d = cos(a) * X + sin(a) * Z
            e = cos(a) * Z - sin(a) * X
            p = dial + 0.044 * F
            arc(
                [p + 0.13 * d, p + (0.109 if j % 4 == 0 else 0.124) * d],
                0.0014,
                cw,
                fold,
                3,
                4,
            )
            if j % 6 == 0:
                grid(
                    4,
                    6,
                    lambda t, v: (
                        p
                        + (0.094 if j % 12 == 0 else 0.057) * t * d
                        + 0.017 * (1 - t) * (cos(tau * v) * e + sin(tau * v) * F),
                        cw,
                        (t, v),
                    ),
                    brass,
                )
        p = dial + 0.061 * F
        needle = group("Needle")
        for sign in [-1, 1]:
            grid(
                11,
                6,
                lambda t, v: (
                    p
                    + 0.124 * t * sign * Z
                    + 0.019 * (1 - t) * (X * sin(tau * v) + F * cos(tau * v)),
                    needle,
                    (t, v),
                ),
                cold if sign > 0 else pearl,
            )
        bead(p + 0.006 * F, 0.027, needle, brass)
        bead(p + 0.021 * F, 0.014, needle, gilt)
    else:
        rw = group("Rod")
        tube(
            lambda t: c + (-1.355 + 1.608 * t) * Z + 0.013 * sin(9 * t) * X,
            lambda t: 0.022 + 0.003 * sin(6 * t),
            rw,
            reed,
            36,
            11,
        )
        for j in [-1, 1]:
            p = c + 0.234 * Z
            arc(
                [p, p + 0.041 * Z + 0.017 * j * X, p + 0.129 * Z + 0.087 * j * X],
                lambda t: 0.026 - 0.008 * t,
                rw,
                reed,
            )
            oval(
                p + 0.129 * Z + 0.087 * j * X,
                0.018 * X,
                0.018 * Y,
                0.007 * Z,
                scour,
                rw,
                16,
                7,
            )
        for i in range(13):
            a = rand(-1.166, 0.169)
            bead(
                c + a * Z + 0.013 * sin(9 * (a + 1.355) / 1.608) * X + 0.019 * F,
                rand(0.004, 0.009),
                rw,
                scour,
            )

m = group("North")
p = V((0, -2.116, 0.044))
for r in [0.599, 0.541]:
    ring(p, r * X, r * Y, 0.008, m, warm, 53, 6)
for j in range(16):
    d = cos(tau * j / 16) * X + sin(tau * j / 16) * Y
    q = p + (0.569 if j % 4 == 0 else 0.397 if j % 2 == 0 else 0.25) * d
    arc([p, q], 0.009, m, warm)
    tube(
        lambda t: q.lerp(p + 0.793 * Z, t) + 0.161 * sin(pi * t) * Z,
        0.006,
        m,
        cold if j == 12 else warm,
        16,
        5,
    )
bead(p + 0.793 * Z, 0.051, m, cold)

mesh.finish("True north")
counts = dict(Idle=139, Move=61, Attack=104, Hit=32, Victory=130, Yield=96)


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
            - 0.131 * close
            + 0.073 * stagger
            + 0.116 * knock
            - 0.077 * fall,
            -0.019
            + 0.009 * sin(p)
            - 0.033 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.037 * listen
            - 0.057 * draw
            - 0.041 * close
            - 0.079 * knock
            - 0.033 * catch
            - 0.088 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.167 * cos(phase) * Y + 0.163 * max(0, sin(phase)) ** 2 * Z)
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
        + 0.341 * draw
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
        + +0.131 * draw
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
            0.044 * cos(p)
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
        "Case",
        Q(Y, -0.146 + 0.063 * sin(p) + 0.147 * draw - 0.149 * close)
        @ Q(X, 0.194 + 0.124 * walk + 0.111 * draw + 0.064 * fall),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s > 0:
            goal = h + V(
                (
                    0.027 * cos(p)
                    + 0.073 * walk
                    - 0.051 * press
                    + 0.123 * listen
                    + 0.053 * rise
                    + 0.051 * draw
                    + 0.142 * close
                    + 0.173 * knock
                    - 0.051 * recognise
                    + 0.093 * lift
                    + 0.157 * fall,
                    -0.147 * walk * cos(p)
                    - 0.087 * press
                    + 0.059 * rise
                    - 0.074 * draw
                    - 0.099 * close
                    + 0.117 * knock
                    - 0.104 * catch
                    - 0.135 * recognise
                    - 0.048 * fall,
                    0.017 * sin(p)
                    + 0.147 * walk
                    + 0.024 * press
                    + 0.066 * listen
                    + 0.173 * rise
                    + 0.119 * draw
                    + 0.112 * close
                    + 0.124 * knock
                    + 0.186 * catch
                    + 0.093 * recognise
                    + 0.237 * lift
                    + 0.144 * grieve,
                )
            )
        else:
            goal = h + V(
                (
                    -0.081 * walk
                    + 0.247 * trace
                    - 0.173 * press
                    + 0.163 * listen
                    - 0.067 * rise
                    + 0.389 * draw
                    - 0.181 * close
                    - 0.097 * knock
                    + 0.112 * recognise
                    + 0.127 * lift
                    - 0.073 * fall,
                    0.111 * walk * cos(p)
                    - 0.133 * trace
                    - 0.126 * listen
                    + 0.137 * rise
                    - 0.316 * draw
                    - 0.187 * close
                    + 0.118 * knock
                    - 0.152 * recognise
                    - 0.037 * lift
                    + 0.026 * grieve,
                    0.041 * cos(p)
                    - 0.267 * walk
                    + 0.031 * trace
                    - 0.214 * listen
                    + 0.227 * rise
                    + 0.181 * draw
                    - 0.377 * close
                    - 0.096 * stagger
                    + 0.114 * knock
                    + 0.129 * recognise
                    + 0.167 * lift
                    - 0.429 * grieve,
                )
            )
        rot = Q(
            Y, s * (0.051 * sin(p) - 0.187 * press + 0.153 * knock - 0.132 * draw)
        ) @ Q(
            X,
            0.054 * cos(p)
            + 0.141 * walk
            + 0.113 * listen
            - 0.266 * rise
            + 0.141 * draw
            - 0.131 * recognise
            + 0.163 * fall,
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
        if s > 0:
            tilt = Q(
                Y,
                0.051 * cos(p)
                + 0.137 * walk
                + 0.089 * press
                - 0.186 * rise
                + 0.113 * draw
                + 0.218 * knock
                - 0.143 * recognise
                - 0.171 * fall,
            ) @ Q(
                X,
                0.077 * sin(p)
                + 0.267 * walk
                + 0.117 * press
                + 0.151 * listen
                + 0.278 * rise
                + 0.128 * draw
                - 0.231 * knock
                + 0.286 * lift
                + 0.164 * fall,
            )
            key("Rod", rot.inverted() @ tilt)
        else:
            tilt = Q(
                Y,
                0.097 * cos(p)
                + 0.214 * walk * sin(p)
                - 0.183 * trace
                + 0.189 * listen
                - 0.267 * rise
                + 0.039 * draw
                + 0.261 * close
                + 0.344 * knock
                - 0.191 * lift,
            ) @ Q(
                X,
                -0.071
                + 0.059 * sin(p)
                - 0.183 * walk
                - 0.243 * rise
                - 0.141 * close
                - 0.113 * fall,
            )
            key("Strap", rot.inverted() @ tilt)
            key(
                "Needle",
                tilt.inverted()
                @ Q(
                    Y,
                    0.386 * sin(3 * p) * (1 - draw)
                    + 0.647 * trace
                    + 1.166 * listen
                    - 1.763 * rise
                    + 0.718 * close
                    + 1.641 * knock
                    - pi * fall,
                ),
            )
        key(
            f"Mantle.{s}",
            Q(
                X,
                0.023
                + 0.057 * sin(p)
                + 0.211 * walk
                + 0.172 * draw
                + 0.248 * close
                + 0.183 * knock
                + 0.146 * lift,
            )
            @ Q(Y, -0.117 * s + 0.101 * cos(p) + 0.117 * draw - 0.157 * close),
        )
    key("North", Q(), -shift)
    b = rig.pose.bones["North"]
    b.scale = (0.0002 + 0.9998 * cue(46, 54, 58, 73),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
