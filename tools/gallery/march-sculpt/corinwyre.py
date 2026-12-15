"""Corin Wyre • Blade of the sundial. Blender 4.3 -- model.glb."""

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
    "Corin Wyre", bpy.data.armatures.new("One o’clock")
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
rng = random.Random(169319)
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
    hip = V((s * 0.134, 0, 1.061))
    knee = V((s * 0.149, -0.067, 0.578))
    ankle = V((s * 0.211, 0.016 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.251, 0, 1.663))
    elbow = V((s * 0.476, -0.113, 1.326 if s < 0 else 1.411))
    wrist = V((-0.466, -0.211, 0.974)) if s < 0 else V((0.362, -0.492, 1.69))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + s * 0.176 * X, root + s * 0.329 * X - 0.456 * Z, "Root")
grip = arms[-1][2] + 0.083 * F + 0.036 * Z
joint("Gnomon", grip, grip - 0.723 * Z, "Hand.-1")
p = V((0.213, -0.194, 1.162))
joint("Dial", p, p - 0.219 * Z, "Root")
p = V((0, -2.13, 0.056))
joint("Sun", p, p + 0.396 * Z, "Root")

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
    Path(__file__).resolve().parents[3] / "site/factions/noon_exiles/corin_wyre.png"
)
panel = mesh.front = paint(
    "White wool", painting if painting.is_file() else Path("corin_wyre.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.163, 0.059, 0.019), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Blue black", (0.011, 0.007, 0.006), rough=0.631)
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
plum = finish("Charcoal", (0.009, 0.007, 0.013), rough=0.896)
wine = finish("Marsh teal", (0.017, 0.053, 0.066), rough=0.638)
warm = finish("Dial light", (0.994, 0.729, 0.293), 0.017, 0.571, 2.281)
cold = finish("Lost hour", (0.959, 0.419, 0.034), 0.017, 0.501, 2.281)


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
mm = 0.000563


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -119, 0.1),
    (-266, 77, -109, 73),
    (-244, 124, -101, 113),
    (-211, 149, -72, 138),
    (-172, 163, -33, 173),
    (-127, 162, -12, 191),
    (-78, 169, -4, 211),
    (-41, 183, 3, 216),
    (0, 169, 6, 217),
    (57, 173, 7, 217),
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
    f += 17 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 42 * g(x + s * 3, z + 44, 26, 51)
        + 48 * g(x, z + 84, 37, 29)
    )
    f -= 31 * g(x - 44, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 6 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 7 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 1.9 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 24 * g(x - 34, z - 49, 29, 17)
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


tone = np.random.default_rng(169319).normal(0.969, 0.048, (D, W))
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
pix[:, :, :3] = tone[:, :, None] * [0.389, 0.219, 0.107]
pix[:, :, 0] += 0.028 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.009 * dapple(116, -69, 49, 31)
for i in range(31):
    u = rng.choice([1, -1]) * rng.randrange(22, 111)
    v = rng.randrange(83, 116)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.439, 0.771)
complexion = finish("Weathered", (0.196, 0.077, 0.032), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Corin • Old sun", width=W, height=D)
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
oval(head - 0.207 * Z, 0.067 * X, 0.091 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (38 + 83 * u), -6 + 11 * u + f * (-17 + 31 * v), 2.1 + 7.6 * f
        )

    colour = finish("Burnt amber " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Corin iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.47 + 0.193 * s) * 82
            dz = (v - 0.643) * 26 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.029, 0.021, 0.028)
                if r < 10.224
                else (
                    (0.109, 0.108, 0.142)
                    if r < 11 or 18 < r < 20
                    else (
                        (0.481 + tint, 0.231 + tint, 0.073 + tint)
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
    bead(aperture(0.49 - 0.193 * s, 0.731) + F * 0.00047, 0.00131, H, pearl)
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
        if s > 0 and 11 <= i <= 14:
            continue
        x = 16 + i * 4.9
        z = 39 + 14 * sin(i * pi / 23) + s * 3 - 0.42 * i + rand(-3, 3)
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
        -156
        - 7 * (2 * u - 1) ** 2
        + 5 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((1 if k else -2) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((21 if k else -25) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.186, 0.092, 0.061]) + grad * np.array(
    [-0.053, -0.037, -0.021]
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
oval(head + 0.046 * Y + 0.07 * Z, 0.111 * X, 0.124 * Y, 0.122 * Z, hair, H, 26, 17)
oval(head + 0.089 * Y - 0.007 * Z, 0.103 * X, 0.089 * Y, 0.143 * Z, hair, H, 24, 15)
for s in sides:
    for i in range(99):
        a = rand(0.017, 3.054)
        b = rand(0.17, 1.519 + 0.39 * a)
        p = (
            head
            + 0.121 * sin(a) * sin(b) * s * X
            + (0.04 - 0.127 * cos(a) * sin(b)) * Y
            + (0.076 + 0.113 * cos(b)) * Z
        )

        def curl(t):
            w = 10 * t + i * 0.134
            return (
                p
                + 0.017 * sin(w) * X
                + 0.014 * cos(w) * Z
                + 0.014 * t * Y
                + 0.011 * sin(w * 0.79) * F
            )

        tube(
            curl,
            lambda t: 0.011 * ease(9 * t) * ease(7 - 7 * t),
            H,
            linen if s > 0 and 0.966 < a < 1.637 and b > 1.13 else hair,
            16,
            6,
        )
    for j in range(27):
        z = rand(-119, -103)
        tube(
            lambda t: facepos(s * (9 + 76 * t), z - 39 * t**1.4, 6),
            lambda t: 0.0031 * (1.031 - t) * ease(11 * t),
            H,
            hair,
            16,
            5,
        )
    for j in range(61):
        x = rand(1, 89)
        z = rand(-246, -182) - 11 * (1 - x / 89)
        arc(
            [
                facepos(s * x, z, -6),
                facepos(s * x, z - 12, 11),
                facepos(s * x * 0.87, z - 21, 13) - 0.009 * Z,
            ],
            lambda t: 0.0032 * (1.14 - t),
            H,
            hair,
            9,
            6,
        )
ring(facepos(39, -174, 11), 0.012 * Y, 0.011 * Z, 0.0022, H, gilt)
tube(
    lambda t: facepos(78 + 19 * t, 29 + 49 * t, 3),
    lambda t: 0.0017 * sin(pi * t),
    H,
    nail,
    13,
    5,
)


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.261, 0.229, 0.924),
            (0.231, 0.212, 1.027),
            (0.226, 0.189, 1.106),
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
        uv(431 + 16 * sin(tau * v), 973 - 216 * t),
    ),
    plum,
)
grid(
    6,
    33,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.159 * Z, t), torso, (t, v)),
    skin,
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

    def pelisse(t, v):
        a = 0.343 + (pi - 0.343) * v + (0.381 * t + 0.197 * sin(t * 8)) * (1 - v)
        x, y, z = profile(
            [
                (0.112, 0.13, 1.779),
                (0.316, 0.214, 1.682),
                (0.294, 0.212, 1.293),
                (0.296, 0.227, 1.088),
                (0.363, 0.339, 0.66),
                (0.446, 0.419, 0.334),
            ],
            t,
        )
        r = 0.014 * sin(21 * a + t * 4) + 0.026 * cos(13 * a - 3 * t)
        return (
            (x + r) * s * sin(a) * X
            + ((y + r) * cos(a) - 0.139 * t * t) * F
            + (z + t**4 * (0.019 * sin(29 * a) + 0.056 * s + 0.029 * cos(11 * a))) * Z
        )

    def lining(t):
        return mix("Chest", f"Skirt.{s}", ease((t - 0.314) / 0.351))

    grid(
        46,
        53,
        lambda t, v: (pelisse(t, v), lining(t), uv(312 + 49 * v, 661 + 221 * t)),
        panel,
    )
    for i in range(142):
        a = i / 142
        b = rand(0, 0.053)
        p = pelisse(a, b)
        v = (0.014 + 0.01 * sin(i)) * X + rand(0.01, 0.056) * F - rand(0.034, 0.116) * Z
        arc(
            [p, p + 0.033 * F - 0.011 * Z, p + v],
            lambda t: 0.012 * (1.017 - t),
            lining(a),
            chalk if i % 3 else linen,
            8,
            5,
        )
    for j in range(4):
        tube(
            lambda t: pelisse(0.144 - 0.037 * j + 0.027 * sin(pi * t), t),
            lambda t: 0.048 + 0.012 * cos(t * 42 + j),
            torso,
            linen if j % 2 else chalk,
            62,
            8,
        )
    grid(
        21,
        9,
        lambda t, v: (
            gown(0.461 + 0.531 * t, s * (0.498 - 0.476 * t + 0.616 * v), 0.007),
            torso,
            (t, v),
        ),
        skin,
    )
for j in range(3):
    tube(
        lambda t: gown(0.431 + 0.014 * j + 0.064 * sin(t * tau), t * tau, 0.061),
        0.021,
        waist,
        tar,
        55,
        8,
    )
ring(gown(0.438, 0, 0.081), 0.044 * X, 0.032 * Z, 0.008, waist, brass, 8, 6)
p = V((0.213, -0.194, 1.162))
w = group("Dial")
for i in range(5):
    ring(
        p - 0.024 * i * Z,
        0.013 * X + 0.009 * (-1) ** i * Y,
        0.017 * Z,
        0.005,
        w,
        brass,
        11,
        5,
    )
p -= 0.211 * Z


def dial(t, v):
    a = pi * (t - 0.473)
    r = 0.023 + 0.018 * sin(21 * t) ** 2
    return p + ((1 - v) * r + 0.136 * v) * (sin(a) * Z + cos(a) * X)


grid(33, 6, lambda t, v: (dial(t, v), w, (t, v)), brass)
tube(lambda t: dial(t, 1), 0.006, w, gilt, 31, 6)
for i in range(12):
    arc([dial(i / 12, 0.1), dial(i / 12, 0.966)], 0.002, w, tar, 5, 5)
for j in range(4):
    tube(
        lambda t: p
        + 0.211 * Z
        + 0.286 * t * t * X
        - (0.493 + 0.074 * j) * t * Z
        + 0.061 * sin(9 * t) * Y,
        lambda t: 0.014 * (1.1 - t),
        w,
        chalk,
        23,
        7,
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
        [0.131, 0.139, 0.128, 0.113, 0.102, 0.096, 0.091, 0.088, 0.066],
        lambda u, v: uv(441 + 31 * sin(tau * v), 817 + 185 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(221 + 29 * sin(tau * v), 1421 - u * 66)),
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
        [0.109, 0.113, 0.096, 0.078, 0.081, 0.079, 0.068, 0.053, 0.041],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.089 * X, 0.088 * Y, 0.087 * Z, group(upper), (388, 295))

    def wool(t, v):
        u = 0.642 * t
        c = path([a, k, h], u)
        return c.lerp(sleeve(u, v), 1.312 + 0.395 * t * t + 0.108 * sin(v * 57))

    grid(
        31,
        37,
        lambda t, v: (
            wool(t, v),
            sw(0.642 * t),
            uv(202 + 69 * t, 443 + 32 * cos(tau * v)),
        ),
        panel,
    )
    for j in range(49):
        p = wool(1, j / 49)
        arc(
            [p, p + 0.029 * F - 0.037 * Z, p + 0.016 * F - rand(0.043, 0.107) * Z],
            lambda t: 0.009 * (1.1 - t),
            sw(0.642),
            chalk if j % 4 else linen,
            8,
            5,
        )
    grid(
        16,
        29,
        lambda t, v: (
            sleeve(0.761 + 0.19 * t, v).lerp(path([a, k, h], 0.761 + 0.19 * t), -0.151),
            sw(0.834),
            (t, v),
        ),
        brass,
    )
    for j in range(2):
        u = 0.76 + 0.19 * j
        tube(lambda v: sleeve(u, v), 0.014, sw(u), gilt, 37, 6)
    for j in range(12):
        tube(
            lambda t: sleeve(0.782 + 0.059 * t, j / 12).lerp(
                path([a, k, h], 0.782 + 0.059 * t), -0.16
            ),
            0.003,
            sw(0.82),
            tar,
            5,
            5,
        )
    w = group(f"Hand.{s}")
    if s > 0:
        c = h + 0.067 * Z
        oval(c, 0.056 * X, 0.034 * Y, 0.081 * Z, skin, w, 18, 13)
        for j in range(4):
            p = c + 0.025 * (j - 1.5) * X + 0.041 * Z
            if j == 0:
                arc(
                    [
                        p,
                        p + 0.04 * Z,
                        p + 0.089 * Z + 0.01 * F,
                        p + 0.127 * Z + 0.024 * F,
                    ],
                    lambda t: 0.015 - 0.004 * t,
                    w,
                    skin,
                )
                bead(p + 0.127 * Z + 0.024 * F, 0.011, w, skin)
                ring(p + 0.007 * F + 0.056 * Z, 0.013 * X, 0.014 * Y, 0.003, w, gilt)
            else:
                arc(
                    [
                        p - 0.012 * F,
                        p + 0.037 * Z + 0.011 * F,
                        p + 0.036 * F + 0.017 * Z,
                        p + 0.039 * F - 0.023 * Z,
                    ],
                    0.013,
                    w,
                    skin,
                    17,
                    6,
                )
                bead(p + 0.041 * F - 0.019 * Z, 0.007, w, nail)
        arc(
            [h, c - 0.041 * X + 0.031 * F, c - 0.016 * X + 0.053 * F + 0.013 * Z],
            0.018,
            w,
            skin,
        )
    else:
        c = h + 0.083 * F + 0.036 * Z
        oval(
            h + 0.034 * F + 0.028 * Z, 0.047 * X, 0.051 * Y, 0.061 * Z, skin, w, 18, 11
        )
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
        w = group("Gnomon")
        arc([c + 0.091 * Z, c - 0.161 * Z], 0.022, w, tar)
        tube(
            lambda t: c
            - (0.147 * t - 0.071) * Z
            + 0.023 * (cos(11 * tau * t) * X + sin(11 * tau * t) * Y),
            0.005,
            w,
            reed,
            99,
            6,
        )
        bead(c + 0.093 * Z, 0.026, w, gilt)

        def wedge(t, v, s):
            return (
                c
                - (0.12 + 0.539 * t) * Z
                + (0.019 * s * (1 - 0.71 * v)) * F
                + (0.251 * t * v + 0.035 * v - 0.018 - 0.041 * t) * X
            )

        for side in sides:
            grid(15, 7, lambda t, v: (wedge(t, v, side), w, (t, v)), plum)
            for i in range(2):
                tube(lambda t: wedge(t, i, side), 0.006, w, gilt, 12, 6)
                tube(lambda v: wedge(i, v, side), 0.006, w, gilt, 12, 6)
        for i in range(2):
            grid(4, 9, lambda t, v: (wedge(t, i, 2 * v - 1), w, (t, v)), brass)
            grid(4, 9, lambda v, t: (wedge(i, t, 2 * v - 1), w, (t, v)), brass)
        for i in range(12):
            p = wedge((i + 0.461) / 12, 0, 1)
            arc([p, p + (0.041 if i % 3 == 0 else 0.026) * X], 0.003, w, gilt, 6, 5)

w = group("Sun")
p = V((0, -2.13, 0.056))
ring(p, 0.549 * X, 0.549 * Y, 0.007, w, warm, 61, 6)
for i in range(12):
    a = tau * i / 12
    d = cos(a) * X + sin(a) * Y
    e = cos(a) * Y - sin(a) * X
    arc([p + 0.479 * d, p + 0.539 * d], 0.009, w, warm)
    q = p + 0.423 * d
    r = q + 0.17 * e
    tip = p + (0.539 + 0.311 * cos(a) ** 4) * Z
    grid(3, 6, lambda t, v: (q.lerp(r, v).lerp(tip, t), w, (t, v)), plum)
    arc([q, tip], 0.007, w, warm)
arc([p, p + 1.549 * Z], 0.011, w, warm)
bead(p + 1.549 * Z, 0.028, w, cold)
tube(
    lambda t: p + 0.81 * Z + 0.589 * t * Y - 0.216 * t * X,
    lambda t: 0.012 - 0.006 * t,
    w,
    warm,
    19,
    5,
)

mesh.finish("One o’clock")
counts = dict(Idle=137, Move=51, Attack=96, Hit=28, Victory=126, Yield=102)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    walk = float(name == "Move")
    trace = beat("Idle", 0.071, 0.238, 0.304, 0.637)
    press = beat("Idle", 0.329, 0.627, 0.712, 0.933)
    listen = cue(2, 11, 17, 28)
    rise = cue(14, 31, 34, 45)
    draw = cue(31, 51, 57, 69)
    close = cue(52, 63, 66, 76)
    stagger = cue(61, 74, 77, 93)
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
            - 0.069 * draw
            + 0.059 * close
            + 0.07 * knock
            - 0.069 * fall,
            0.011 * cos(p)
            + 0.049 * listen
            + 0.059 * rise
            - 0.277 * draw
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
        goal = h + walk * (0.171 * cos(phase) * Y + 0.144 * max(0, sin(phase)) ** 2 * Z)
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
        + +0.336 * draw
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
            -0.107
            + 0.047 * cos(p)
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
            -0.039
            + 0.021 * sin(p)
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
        "Dial",
        Q(
            Y,
            -0.154
            - 0.064 * cos(2 * p)
            - 0.216 * walk
            - 0.181 * listen
            - 0.138 * draw
            - 0.218 * knock
            - 0.277 * recognise,
        )
        @ Q(
            X,
            0.223
            + 0.161 * sin(p)
            + 0.183 * walk
            + 0.331 * draw
            + 0.262 * close
            + 0.179 * fall,
        ),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s > 0:
            goal = h + V(
                (
                    0.023 * cos(p)
                    - 0.203 * trace
                    + 0.171 * press
                    - 0.164 * listen
                    + 0.171 * rise
                    + 0.244 * draw
                    - 0.136 * close
                    + 0.197 * knock
                    - 0.133 * recognise
                    + 0.079 * lift
                    + 0.18 * fall,
                    -0.131 * walk * cos(p)
                    + 0.079 * trace
                    + 0.061 * rise
                    + 0.327 * draw
                    - 0.169 * close
                    + 0.176 * knock
                    - 0.084 * catch
                    - 0.048 * fall,
                    0.029 * sin(p)
                    - 0.173 * walk
                    + 0.023 * trace
                    + 0.181 * listen
                    + 0.036 * rise
                    - 0.309 * draw
                    + 0.161 * close
                    - 0.173 * knock
                    + 0.113 * recognise
                    + 0.211 * lift
                    - 0.497 * grieve,
                )
            )
            rot = Q(
                Y,
                -0.084
                + 0.153 * sin(p)
                - 0.141 * trace
                + 0.229 * press
                + 0.247 * walk
                - 0.217 * listen
                + 0.493 * rise
                + 1.511 * draw
                - 0.157 * close
                + 0.371 * catch
                + 0.149 * recognise
                + 1.139 * fall,
            ) @ Q(
                X,
                0.041 * cos(p)
                + 0.317 * press
                + 0.173 * walk
                + 0.171 * listen
                - 0.147 * rise
                + 0.391 * draw
                + 0.311 * knock
                - 0.227 * lift,
            )
        else:
            goal = h + V(
                (
                    -0.091 * walk
                    + 0.046 * trace
                    + 0.073 * press
                    - 0.119 * listen
                    - 0.164 * rise
                    + 0.374 * draw
                    + 0.259 * close
                    - 0.063 * knock
                    - 0.081 * recognise
                    - 0.106 * lift
                    - 0.033 * fall,
                    0.151 * walk * cos(p)
                    - 0.089 * trace
                    - 0.187 * press
                    - 0.073 * listen
                    - 0.212 * rise
                    - 0.423 * draw
                    - 0.149 * close
                    + 0.063 * knock
                    - 0.253 * recognise
                    - 0.101 * lift
                    + 0.053 * grieve,
                    0.046 * cos(p)
                    + 0.141 * walk
                    + 0.041 * trace
                    + 0.193 * press
                    + 0.247 * listen
                    + 0.799 * rise
                    + 0.161 * draw
                    + 0.431 * close
                    + 0.133 * stagger
                    + 0.191 * knock
                    + 0.413 * recognise
                    + 0.257 * lift
                    + 0.074 * grieve,
                )
            )
            rot = Q(
                Y,
                0.067 * sin(p)
                - 0.161 * press
                + 0.224 * knock
                + 0.373 * rise
                - 0.207 * draw,
            ) @ Q(
                X,
                -0.079
                + 0.077 * cos(p)
                - 0.133 * walk
                - 0.529 * listen
                - 1.627 * rise
                - 1.039 * draw
                - 0.431 * close
                - 1.201 * recognise
                - 0.301 * lift
                + 0.106 * fall,
            )
            tilt = Q(
                Y,
                0.089
                + 0.079 * cos(p)
                + 0.209 * walk
                - 0.283 * press
                + 0.184 * listen
                + 0.719 * rise
                - 0.041 * draw
                - 0.322 * close
                + 0.219 * knock
                - 0.378 * recognise
                + 0.093 * fall,
            ) @ Q(
                X,
                -0.079
                + 0.111 * sin(p)
                - 0.201 * walk
                - 0.558 * listen
                - 2.348 * rise
                - 1.139 * draw
                - 0.574 * close
                - 1.389 * recognise
                - 0.471 * lift
                + 0.213 * fall,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.657 * s * X + 0.217 * Y - 0.715 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        if s < 0:
            key("Gnomon", rot.inverted() @ tilt)
    key("Sun", Q(), -shift)
    b = rig.pose.bones["Sun"]
    b.scale = (0.0002 + 0.9998 * cue(45, 52, 56, 69),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
