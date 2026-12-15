"""Emmie Hobnail • Washer of forks. Blender 4.3 -- model.glb."""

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
    "Emmie Hobnail", bpy.data.armatures.new("Ninth mile")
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
rng = random.Random(922814)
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
    hip = V((s * 0.137, 0, 1.059))
    knee = V((s * 0.161, -0.079, 0.578))
    ankle = V((s * 0.186, 0.006 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.228, 0, 1.634))
    elbow = V((s * 0.416, -0.086, 1.339))
    wrist = V((-0.431, -0.387, 1.641)) if s < 0 else V((0.486, -0.194, 1.072))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.201 * s * X, root + 0.366 * s * X - 0.567 * Z, "Root")
    c = wrist + 0.083 * F + 0.036 * Z if s < 0 else wrist - 0.056 * Z + 0.046 * F
    joint("Forks" if s > 0 else "Spoon", c, c + 0.128 * Z, f"Hand.{s}")
    c = V((s * 0.097, 0.017, 2.011))
    joint(f"Lock.{s}", c, c - 0.179 * Z, "Head")
for j in range(3):
    c = arms[1][2] - 0.193 * Z + 0.046 * F + 0.037 * (j - 1) * X
    joint(f"Tine.{j}", c, c - 0.184 * Z, "Forks")
    p = V((0, -2.153, 0.039))
    joint(f"Chime.{j}", p, p + 0.273 * Z, "Root")
joint("Lamp", V((-0.169, -0.217, 1.238)), V((-0.169, -0.217, 0.966)), "Root")
joint("Checked", V((-0.073, -0.239, 1.21)), V((-0.073, -0.239, 0.998)), "Root")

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
    Path(__file__).resolve().parents[3] / "site/factions/mile_widows/emmie_hobnail.png"
)
panel = mesh.front = paint(
    "Green flax", painting if painting.is_file() else Path("emmie_hobnail.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.329, 0.168, 0.091), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.117, 0.031, 0.013), rough=0.749)
hair = finish("Sloe", (0.327, 0.089, 0.014), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.661, 0.269, 0.063), rough=0.784)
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
plum = finish("Wine linen", (0.083, 0.026, 0.044), rough=0.896)
wine = finish("Madder", (0.209, 0.022, 0.009), rough=0.638)
warm = finish("Mile marker", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Moonlit pewter", (0.426, 0.619, 0.914), 0.017, 0.501, 2.281)
straw = finish("Broom straw", (0.717, 0.417, 0.089), rough=0.813)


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
    (-281, 0.1, -119, 0.1),
    (-266, 32, -129, 56),
    (-244, 73, -126, 96),
    (-211, 116, -67, 139),
    (-172, 129, -26, 171),
    (-127, 141, -12, 191),
    (-78, 179, -4, 211),
    (-41, 169, 3, 216),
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
    f -= 31 * g(x - 111, z + 66, 58, 44) + 5 * g(x - 76, z + 57, 41, 38)
    f += 19 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 42 * g(x + s * 3, z + 44, 26, 51)
        + 48 * g(x, z + 86, 19, 26)
    )
    f -= 29 * g(x - 37, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 5 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 5 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 1.1 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 11 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    return f + 16 * g(x - 149, z + 131, 37, 51)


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


tone = np.random.default_rng(276414).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.419 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.167 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.736, 0.494, 0.339]
pix[:, :, 0] += 0.122 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(91):
    u = rng.choice([1, -1]) * rng.randrange(22, 111)
    v = rng.randrange(83, 116)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.439, 0.771)
complexion = finish("Windburn", (0.373, 0.201, 0.093), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Emmie • Last light", width=W, height=D)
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
            5 - 9 * u + f * (-17 + 34 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Hedgerow " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Emmie iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.47) * 82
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
                        (
                            (0.127 if s > 0 else 0.247) + tint,
                            (0.391 if s > 0 else 0.116) + tint,
                            0.079 + tint,
                        )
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
        z = 61 + 17 * sin(i * pi / 23) + s * 4 - 1.619 * i + rand(-3, 3)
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
rgba[:, :, :3] = np.array([0.478, 0.237, 0.179]) + grad * np.array(
    [-0.146, -0.159, -0.111]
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
oval(head + 0.031 * Y + 0.073 * Z, 0.113 * X, 0.114 * Y, 0.103 * Z, hair, H, 24, 16)
oval(head + 0.084 * Y - 0.031 * Z, 0.114 * X, 0.086 * Y, 0.134 * Z, hair, H, 21, 11)
for s in sides:
    for i in range(57):
        p = head + V((s * rand(0.003, 0.023), rand(-0.029, 0.061), rand(0.111, 0.163)))
        q = head + V((s * rand(0.091, 0.173), rand(-0.104, 0.127), rand(0.081, 0.166)))
        r = head + V(
            (s * rand(0.109, 0.196), rand(-0.041, 0.156), rand(-0.211, -0.119))
        )
        if s > 0:
            r += rand(0.013, 0.091) * X + rand(0.039, 0.173) * Z

        def lock(t):
            b = t * (17 + i * 0.091) + i
            return (
                path([p, q, r], t)
                + 0.014 * sin(b) * X
                + 0.013 * cos(b) * Y
                + 0.013 * cos(b + 0.931) * Z
            )

        def lw(t):
            return mix("Head", f"Lock.{s}", ease((t - 0.47) / 0.43))

        tube(
            lock,
            lambda t: 0.014 * ease(9 * t) * (1.019 - t),
            lw,
            hair if i % 3 else fold,
            28,
            6,
        )
        tube(lambda t: lock(t) + 0.009 * F, 0.0014, lw, ash if i % 3 else hair, 26, 4)
# Broken copper fringe sweeping across the high forehead, fixed at her left temple.
for i in range(26):
    p = facepos(-51 + i * 0.63, 145 + 1.06 * i, 2)
    q = facepos(21, 86 + 1.84 * i, 16)
    r = facepos(104 + 1.18 * i, 71 + 1.61 * i, 9)
    e = head + 0.148 * X + 0.021 * F + (0.044 + i * 0.002) * Z

    def fringe(t):
        b = 0.161 * i + 12 * t
        return (
            path([p, q, r, e], t)
            + 0.004 * sin(b) * X
            + 0.009 * sin(1.31 * b) * F
            + 0.005 * cos(b) * Z
        )

    tube(
        fringe,
        lambda t: 0.0081 * sin(pi * t) ** 0.67,
        H,
        hair if i % 5 else fold,
        29,
        6,
    )
    tube(lambda t: fringe(t) + 0.007 * F, lambda t: 0.0011 * sin(pi * t), H, ash, 23, 4)
for s in sides:
    for i in range(19):
        a = -12 + i * 1.39
        p = facepos(-34 + a, 145 + 1.63 * i, 3)
        q = facepos(56 * s, 136 + 1.83 * i, 26)
        r = facepos(114 * s, 102 + 1.91 * i, 14)
        e = head + 0.136 * s * X + 0.063 * Y + (0.074 + i * 0.002) * Z
        tube(
            lambda t: path([p, q, r, e], t) + 0.006 * cos(14 * t + i) * Z,
            lambda t: 0.011 * sin(pi * t) ** 0.77,
            H,
            hair if i % 3 else fold,
            24,
            6,
        )
for i in range(44):
    a = pi * (i / 43 - 0.5)
    p = head + 0.144 * Z
    q = head + 0.122 * sin(a) * X + (0.066 + 0.107 * cos(a)) * Y + 0.073 * Z
    r = head + 0.107 * sin(a) * X + (0.047 + 0.106 * cos(a)) * Y - 0.107 * Z
    tube(
        lambda t: path([p, q, r], t) + 0.006 * cos(16 * t + i) * Y,
        0.011,
        H,
        hair if i % 4 else fold,
        23,
        6,
    )


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.431, 0.371, 0.281),
            (0.408, 0.361, 0.42),
            (0.389, 0.336, 0.742),
            (0.321, 0.274, 1.036),
            (0.212, 0.157, 1.261),
            (0.239, 0.191, 1.485),
            (0.249, 0.176, 1.625),
            (0.086, 0.089, 1.764),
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
        uv(374 + 23 * sin(tau * v), 1098 - 164 * t),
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
    a = (v - 0.5) * (0.961 + 0.147 * sin(pi * t))
    u = 0.118 + 0.443 * t + 0.016 * sin(9 * v)
    return gown(u, a, 0.026 + 0.007 * sin(17 * v + 21 * t)), gw(u, a)


grid(41, 41, lambda t, v: (*apron(t, v), uv(448 + 141 * v, 1088 - 326 * t)), panel)
for j in range(6):
    tube(
        lambda t: gown(
            0.546 + 0.011 * j + 0.013 * sin(3 * tau * t + j), tau * t, 0.034
        ),
        0.015,
        waist,
        wine,
        48,
        7,
    )
for s in sides:
    grid(
        21,
        7,
        lambda t, v: (
            gown(0.763 + 0.226 * t, s * (0.606 + 0.253 * v + 0.59 * t), 0.019),
            torso,
            uv(434 + 27 * v, 398 - 91 * t),
        ),
        panel,
    )
p = V((-0.169, -0.217, 1.238))
w = group("Lamp")
ring(p - 0.061 * Z, 0.044 * X, 0.061 * Z, 0.008, w, brass)
q = p - 0.226 * Z
for s in sides:
    oval(q + 0.091 * s * Z, 0.067 * X, 0.067 * Y, 0.016 * Z, brass, w, 17, 9)
for j in range(6):
    r = q + 0.061 * (sin(j * tau / 6) * X + cos(j * tau / 6) * Y)
    arc([r + 0.089 * Z, r - 0.089 * Z], 0.004, w, brass)
oval(q - 0.016 * Z, 0.027 * X, 0.029 * Y, 0.047 * Z, warm, w, 18, 11)


def cloth(t, v):
    return V(
        (
            -0.073 + 0.349 * t,
            -0.256 - 0.23 * t + 0.013 * cos(14 * v + 3 * t),
            1.21 - 0.247 * t + 0.036 * sin(9 * t),
        )
    ) + (0.063 + 0.069 * t) * (2 * v - 1) * (0.481 * X + 0.871 * Z)


w = group("Checked")
grid(34, 21, lambda t, v: (cloth(t, v), w, uv(477 + 111 * t, 624 + 41 * v)), panel)
for j in range(7):
    tube(lambda t: cloth(0.137 * j, t), 0.0018, w, scour, 21, 4)
for j in range(5):
    tube(lambda t: cloth(t, 0.235 * j), 0.0018, w, scour, 29, 4)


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

    for lo, hi, mat in (
        [(0, 0.543, plum), (0.543, 1, skin)]
        if upper.startswith("Arm.")
        else [(0, 1, panel)]
    ):

        def sample(t, v):
            u = lo + (hi - lo) * t
            return point(u, v), weights(u), patch(u, v)

        grid(round(38 * (hi - lo)), 27, sample, mat)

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
        [0.109, 0.108, 0.106, 0.099, 0.094, 0.089, 0.077, 0.071, 0.057],
        lambda u, v: uv(321 + 34 * sin(tau * v), 1127 + 127 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(358 + 22 * sin(tau * v), 1428 - u * 91)),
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
    textile(a, 0.089 * X, 0.088 * Y, 0.087 * Z, group(upper), (346, 347))
    for j in range(9):
        t = 0.307 + 0.026 * j
        tube(
            lambda v: sleeve(t + 0.017 * sin(13 * v + j), v),
            0.011,
            sw(t),
            plum if j % 3 else straw,
            34,
            6,
        )
    t = 0.385
    p = max(
        (sleeve(t + 0.017 * sin(13 * v + 3), v) for v in (j / 34 for j in range(34))),
        key=lambda point: s * point.x,
    )
    u = sw(t)
    bead(p, 0.016, u, straw)
    for j in range(18):
        q = (
            p
            + (0.089 + 0.031 * sin(j)) * s * X
            + rand(-0.089, 0.029) * Z
            + rand(-0.083, 0.061) * F
        )
        arc([p, p + 0.056 * s * X + rand(0.011, 0.051) * Z, q], 0.0031, u, straw)
    w = group(f"Hand.{s}")
    if s < 0:
        c = h + 0.083 * F + 0.036 * Z
        oval(
            h + 0.034 * F + 0.028 * Z, 0.039 * X, 0.047 * Y, 0.059 * Z, skin, w, 18, 11
        )
        for j in range(4):
            p = c + 0.023 * (j - 1.5) * Z
            arc(
                [
                    p - 0.046 * X + 0.044 * Y,
                    p - 0.042 * X,
                    p - 0.007 * X + 0.026 * F,
                    p + 0.021 * X + 0.009 * F,
                ],
                lambda t: 0.013 - 0.004 * t,
                w,
                skin,
            )
            bead(p + 0.011 * X + 0.021 * F, 0.006, w, nail)
        arc(
            [h + 0.029 * X, c + 0.031 * X + 0.021 * Y, c + 0.023 * X + 0.021 * Z],
            0.016,
            w,
            skin,
        )
        sw = group("Spoon")
        arc(
            [c - 0.093 * Z, c + 0.171 * Z],
            lambda t: 0.008 + 0.004 * sin(pi * t * 2),
            sw,
            iron,
        )
        p = c + 0.197 * Z
        grid(
            13,
            33,
            lambda t, v: (
                p
                + 0.036 * t * sin(tau * v) * X
                + 0.056 * t * cos(tau * v) * Z
                + 0.019 * (1 - t * t) * Y,
                sw,
                (t, v),
            ),
            silver,
        )
        ring(p, 0.036 * X, 0.056 * Z, 0.0037, sw, iron, 33, 7)
        bead(p + 0.029 * X + 0.034 * Z, 0.006, sw, cold)
    else:
        c = h - 0.056 * Z + 0.046 * F
        oval(
            h - 0.034 * Z + 0.023 * F, 0.049 * X, 0.032 * Y, 0.059 * Z, skin, w, 17, 11
        )
        for j in range(4):
            q = c + 0.022 * (j - 1.5) * X
            arc(
                [
                    q + 0.041 * Z,
                    q + 0.026 * F - 0.019 * Z,
                    q - 0.033 * Z,
                    q + 0.017 * Y - 0.017 * Z,
                ],
                lambda t: 0.014 - 0.004 * t,
                w,
                skin,
            )
        arc(
            [h - 0.034 * X, c - 0.059 * X + 0.027 * Z, c - 0.039 * X + 0.021 * F],
            0.014,
            w,
            skin,
        )
        ring(c - 0.069 * Z, 0.067 * X, 0.071 * Z, 0.006, group("Forks"), silver, 31, 6)
        for j in range(3):
            p = c - 0.137 * Z + 0.037 * (j - 1) * X
            bw = group(f"Tine.{j}")
            ring(p, 0.011 * Y, 0.016 * Z, 0.004, bw, iron)
            arc([p, p - 0.141 * Z], 0.006, bw, silver)
            oval(p - 0.141 * Z, 0.021 * X, 0.007 * Y, 0.021 * Z, silver, bw, 13, 7)
            for i in range(4):
                q = p - 0.149 * Z + 0.011 * (i - 1.5) * X
                arc([q, q - 0.061 * Z], lambda t: 0.0036 - 0.002 * t, bw, iron)

for j in range(3):
    p = V((0, -2.153, 0.039))
    w = group(f"Chime.{j}")
    for r in [0.557, 0.413 - 0.086 * j]:
        ring(p, r * X, r * Y, 0.008, w, cold, 39, 6)
    for i in range(6 + 3 * j):
        a = i * tau / (6 + 3 * j)
        d = cos(a) * X + sin(a) * Y
        e = cos(a) * Y - sin(a) * X
        q = p + 0.426 * d
        arc([q, q + (0.216 + 0.123 * j) * Z], 0.008, w, warm)
        bead(q + (0.216 + 0.123 * j) * Z, 0.024, w, cold)

mesh.finish("Ninth mile")
counts = dict(Idle=129, Move=57, Attack=106, Hit=30, Victory=124, Yield=98)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 106, b / 106, c / 106, d / 106)

    walk = float(name == "Move")
    trace = beat("Idle", 0.071, 0.238, 0.304, 0.637)
    press = beat("Idle", 0.329, 0.627, 0.712, 0.933)
    listen = cue(1, 13, 16, 27)
    rise = cue(12, 24, 27, 37)
    draw = cue(29, 43, 47, 57)
    close = cue(45, 55, 58, 67)
    stagger = cue(68, 81, 86, 103)
    sing = cue(57, 67, 71, 87)
    chime = draw + close + sing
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
            - 0.151 * close
            - 0.211 * sing
            + 0.073 * stagger
            + 0.116 * knock
            - 0.077 * fall,
            -0.019
            + 0.009 * sin(p)
            - 0.033 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.037 * listen
            - 0.038 * draw
            - 0.051 * close
            - 0.083 * sing
            - 0.079 * knock
            - 0.033 * catch
            - 0.088 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.177 * cos(phase) * Y + 0.144 * max(0, sin(phase)) ** 2 * Z)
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
        + -0.318 * draw
        - 0.133 * close
        - 0.296 * sing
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
        + 0.116 * draw
        + 0.107 * close
        + 0.217 * sing
        - 0.194 * knock
        + 0.167 * catch
        - 0.107 * recognise
        + 0.296 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.044 * cos(p)
            - 0.119 * walk * cos(p)
            - 0.307 * trace
            + 0.338 * press
            - 0.131 * listen
            + 0.307 * rise
            - -0.229 * draw
            + 0.137 * close
            + 0.237 * sing
            + 0.413 * knock
            - 0.25 * recognise
            + 0.37 * lift
            - 0.173 * fall,
        )
        @ Q(
            X,
            -0.146
            + 0.053 * sin(p)
            + 0.131 * trace
            + 0.189 * press
            + 0.174 * listen
            - 0.029 * rise
            + 0.031 * draw
            - 0.068 * close
            + 0.137 * stagger
            + 0.203 * catch
            - 0.094 * recognise
            - 0.196 * lift
            + 0.247 * fall,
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
        "Lamp",
        Q(
            X,
            0.469
            + 0.046 * cos(p)
            + 0.146 * walk
            + 0.102 * chime
            + 0.187 * knock
            + 0.146 * grieve,
        )
        @ Q(Y, 0.096 * sin(p) + 0.173 * draw - 0.144 * close + 0.193 * knock),
    )
    key(
        "Checked",
        Q(
            X,
            -0.161
            + 0.143 * sin(p)
            - 0.213 * walk
            - 0.113 * draw
            - 0.147 * sing
            - 0.244 * fall,
        )
        @ Q(Y, 0.093 * sin(2 * p) + 0.23 * walk - 0.152 * close),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s > 0:
            goal = h + V(
                (
                    0.044 * cos(p)
                    + 0.081 * walk
                    - 0.046 * trace
                    + 0.117 * press
                    - 0.146 * listen
                    + 0.176 * rise
                    - 0.344 * draw
                    - 0.199 * close
                    - 0.348 * sing
                    + 0.136 * knock
                    - 0.192 * recognise
                    + 0.104 * lift
                    + 0.073 * fall,
                    -0.176 * walk * cos(p)
                    - 0.197 * press
                    - 0.319 * listen
                    + 0.029 * rise
                    - 0.496 * draw
                    - 0.513 * close
                    - 0.493 * sing
                    + 0.059 * knock
                    - 0.101 * catch
                    - 0.317 * recognise
                    - 0.176 * fall,
                    0.023 * sin(p)
                    + 0.091 * walk
                    + 0.161 * press
                    + 0.564 * listen
                    + 0.201 * rise
                    + 0.711 * draw
                    + 0.469 * close
                    + 0.586 * sing
                    + 0.114 * knock
                    + 0.083 * catch
                    + 0.371 * recognise
                    + 0.314 * lift
                    - 0.087 * grieve,
                )
            )
            tilt = Q(
                Y,
                0.091 * sin(p)
                + 0.161 * walk * cos(p)
                - 0.164 * press
                - 0.163 * rise
                + 0.233 * draw
                - 0.229 * close
                + 0.136 * sing
                + 0.216 * knock,
            ) @ Q(
                X,
                -0.096
                + 0.097 * cos(p)
                - 0.116 * walk
                - 0.316 * chime
                - 0.184 * recognise
                - 0.134 * fall,
            )
        else:
            goal = h + V(
                (
                    -0.079 * walk
                    + 0.219 * trace
                    - 0.114 * press
                    + 0.137 * listen
                    - 0.149 * rise
                    - 0.114 * draw
                    - 0.146 * close
                    - 0.259 * sing
                    - 0.083 * knock
                    + 0.049 * recognise
                    + 0.198 * lift
                    - 0.146 * fall,
                    0.114 * walk * cos(p)
                    - 0.077 * trace
                    + 0.022 * listen
                    + 0.159 * rise
                    - 0.113 * draw
                    + 0.141 * close
                    + 0.082 * sing
                    + 0.162 * knock
                    - 0.237 * recognise
                    - 0.111 * lift
                    + 0.061 * grieve,
                    0.031 * sin(p)
                    - 0.244 * walk
                    + 0.023 * trace
                    - 0.279 * listen
                    + 0.226 * rise
                    - 0.139 * draw
                    + 0.321 * close
                    + 0.207 * sing
                    + 0.131 * knock
                    + 0.136 * recognise
                    + 0.149 * lift
                    - 0.463 * grieve,
                )
            )
            tilt = Q(
                Y,
                0.064 * sin(p)
                + 0.191 * trace
                + 0.146 * rise
                - 0.219 * draw
                - 0.227 * sing
                + 0.197 * knock
                + 0.237 * lift,
            ) @ Q(
                X,
                0.071 * cos(p)
                + 0.311 * walk
                + 0.419 * listen
                - 0.279 * rise
                + 0.173 * chime
                + 0.207 * knock
                + 0.941 * fall,
            )
        rot = Q(
            Y, s * (0.067 * sin(p) - 0.219 * press + 0.141 * knock - 0.161 * draw)
        ) @ Q(
            X,
            0.111 * cos(p)
            + 0.066 * walk
            + 0.141 * listen
            - 0.117 * rise
            + 0.109 * chime
            - 0.191 * recognise
            + 0.177 * fall,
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
        key("Forks" if s > 0 else "Spoon", rot.inverted() @ tilt)
        key(
            f"Lock.{s}",
            Q(
                X,
                0.063 * sin(2 * p + s)
                + 0.191 * walk
                + 0.172 * rise
                - 0.149 * chime
                + 0.271 * knock
                - 0.373 * fall,
            )
            @ Q(Y, -0.117 + 0.073 * cos(p + s) + 0.131 * draw - 0.216 * close),
        )
    for j, f in enumerate(range(44, 69, 12)):
        key(
            f"Tine.{j}",
            Q(Y, -0.163 * (j - 1))
            @ Q(
                X,
                0.073 * sin(2 * p + j)
                + 0.224 * walk * sin(p)
                + 0.161 * rise
                - 0.943 * cue(f - 6, f, f + 2, f + 8)
                + 0.291 * knock,
            ),
        )
        n = f"Chime.{j}"
        key(n, Q(), -shift)
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * cue(f - 5, f, f + 2, f + 11),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
