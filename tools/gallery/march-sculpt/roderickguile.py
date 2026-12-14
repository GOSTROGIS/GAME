"""Roderick Guile • Dead man’s cook. Blender 4.3 -- model.glb."""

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
    "Roderick Guile", bpy.data.armatures.new("Salt supper")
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
rng = random.Random(925715)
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
    elbow = V((s * 0.409, -0.054, 1.361))
    wrist = V((-0.596, -0.351, 1.077)) if s < 0 else V((0.494, -0.284, 1.743))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.197 * s * X, root + 0.347 * s * X - 0.614 * Z, "Root")
    t = head + 0.106 * Y - 0.031 * Z
    joint(f"Kerchief.{s}", t, t + 0.119 * Y - 0.116 * Z, "Head")
handle = arms[-1][2] + 0.083 * F
joint("Skillet", handle, handle + 0.317 * F, "Hand.-1")
pot = handle + 0.392 * F + 0.173 * X - 0.021 * Z
joint("Sand", pot, pot + 0.138 * Z, "Skillet")
pinch = arms[1][2] + 0.127 * F - 0.069 * X + 0.017 * Z
joint("Pinch", pinch, pinch - 0.177 * Z, "Hand.1")
for n in ["Salt", "Heat"]:
    c = V((0, -2.151, 0.043))
    joint(n, c, c + 0.211 * Z, "Root")
# Measured releases from the fingertips and pan in three successive frames.
showers = {
    "Salt": [
        (0.36746, -0.53242, 1.73285),
        (0.31858, -0.66363, 1.59711),
        (0.27495, -0.78811, 1.46596),
    ],
    "Heat": [
        (-0.56729, -0.87412, 1.02350),
        (-0.47602, -1.01248, 1.24260),
        (-0.38290, -1.12987, 1.46020),
    ],
}
for n, origins in showers.items():
    for j, p in enumerate(origins):
        joint(f"{n}.{j}", V(p), V(p) + 0.091 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


painting = (
    Path(__file__).resolve().parents[3]
    / "site/factions/drowned_pilots/roderick_guile.png"
)
panel = mesh.front = paint(
    "Gloamharbor", painting if painting.is_file() else Path("roderick_guile.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cork", (0.277, 0.124, 0.069), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Old walnut", (0.072, 0.031, 0.014), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.248, 0.213, 0.181), rough=0.784)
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
fire = finish("Ember light", (0.991, 0.141, 0.016), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Mulberry", (0.077, 0.011, 0.019), rough=0.896)
wine = finish("Wine ribbon", (0.155, 0.023, 0.042), rough=0.638)
warm = finish("Vesper", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Matins", (0.151, 0.607, 1), 0.017, 0.501, 2.281)
ochre = finish("Saffron", (0.393, 0.172, 0.031), rough=0.846)
char = finish("Pitch", (0.016, 0.017, 0.019), rough=0.711)
rust = finish("Burnt umber", (0.126, 0.027, 0.014), rough=0.751)
copper = finish("Scorch", (0.227, 0.083, 0.029), 0.781, 0.419)
grain = finish("Warming sand", (0.961, 0.243, 0.031), 0.144, 0.761, 0.83)
salt = finish("Salt", (0.901, 0.877, 0.799), 0.019, 0.391, 1.26)
sea = finish("Pea coat", (0.007, 0.021, 0.029), rough=0.936)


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
mm = 0.000542


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -122, 0.1),
    (-272, 39, -129, 52),
    (-251, 67, -119, 86),
    (-219, 104, -56, 142),
    (-172, 133, -31, 171),
    (-118, 149, -11, 189),
    (-79, 166, -4, 211),
    (-41, 174, 3, 217),
    (0, 168, 9, 217),
    (57, 159, 13, 215),
    (113, 167, 19, 211),
    (166, 147, 24, 189),
    (212, 119, 28, 159),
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
    lean = x - 8 * g(x, z + 79, 33, 56)
    x = abs(x)
    f = 27 * g(x - 122, z + 137, 37, 53) - 39 * g(x - 115, z + 55, 38, 34)
    f += 32 * g(x - 78, z + 3, 42, 26) - 31 * g(x - 81, z - 38, 58, 27)
    f -= (
        33 * g(lean, z - 3, 21, 62)
        + 53 * g(lean, z + 65, 23, 74)
        + 61 * g(lean, z + 103, 28, 28)
    )
    f -= 31 * g(x - 36, z + 99, 22, 24) + 14 * g(x, z + 125, 16, 13)
    f += 14 * g(x - 34, z + 113, 12, 8) + 8 * g(x - 55, z + 97, 7, 19)
    f += 17 * g(x - 57 + (z + 108) * 0.589, z + 142, 10, 43)
    f -= 16 * g(x, z + 154, 68, 39) + 6 * g(x - 19, z + 131, 9, 21)
    f += 14 * g(x, z + 203, 37, 13) - 19 * g(x, z + 245, 32, 34)
    f += 10 * g(x - 76, z + 29 + 0.004 * (x - 85) ** 2, 41, 7)
    f += 5 * sin(0.28 * z - 0.0016 * x * x) * g(x, z - 96, 97, 42)
    f -= 23 * g(x - 29, z - 52, 21, 27)
    f += 13 * g(x - 14 - 0.146 * z, z - 51, 8, 39)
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


tone = np.random.default_rng(84688).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.319 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.157 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.553, 0.371, 0.281]
pix[:, :, 0] += 0.059 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(211):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Smoked cheeks", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Roderick • Tide wind", width=W, height=D)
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
            -3 - 7 * u + f * (-9 + 17 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Walnut " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Roderick iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.47) * 82
            dz = (v - 0.536) * 26 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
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
                        (0.077 + tint, 0.231 + tint, 0.171 + tint)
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
        z = 61 + 7 * sin(i * pi / 23) + s * 5 - 1.773 * i + rand(-3, 3)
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
        -166
        - 7 * (2 * u - 1) ** 2
        + 5 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((1 if k else -2) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((11 if k else -14) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (7.1 + 4.1 * sin(pi * v) - 6.1 * v**3))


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
    [-0.117, -0.187, -0.127]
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
        lambda t: facepos(s * (51 + 42 * t), -17 - 3 * sin(t * pi), 3),
        lambda t: 0.00071 * sin(pi * t),
        H,
        glass,
        13,
        5,
    )
    for j in range(48):
        p = facepos(s * rand(49, 137), rand(-88, 97), 1.8)
        bead(p, rand(0.00036, 0.00143), H, blush)
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (13 + 106 * t), 83 + 19 * j + 3 * sin(7 * t) - 13 * t * t, 1.3
            ),
            lambda t: 0.0009 * sin(pi * t),
            H,
            fold,
            21,
            5,
        )
    for j in range(51):
        x = rand(12, 159)
        z = -218 + 0.0023 * x * x + rand(0, 19)
        p = facepos(s * x, z, 1)
        q = facepos(s * 0.79 * x, z - 24, 6)
        end = (
            facepos(s * 43, -252, 16)
            + rand(0.004, 0.033) * F
            - rand(0.013, 0.086) * Z
            + 0.029 * X * s * rand(-0.3, 1)
        )
        arc(
            [p, q, end],
            lambda t: 0.005 * (1 - t) ** 0.77,
            H,
            rng.choice([ash, reed, hair, hair, scour]),
            11,
            4,
        )
    for j in range(37):
        x = rand(11, 43)
        p = facepos(s * x, rand(-144, -126), 2)
        q = facepos(s * rand(54, 73), rand(-172, -149), 4)
        arc(
            [p, p.lerp(q, 0.591) + 0.004 * F, q],
            lambda t: 0.0021 * (1 - t),
            H,
            rng.choice([ash, cedar, hair]),
            6,
            5,
        )
    for j in range(22):
        x = rand(129, 164)
        p = facepos(s * x, rand(-49, 48), 1)
        q = facepos(s * rand(134, 163), -123, 4)
        arc(
            [p, p.lerp(q, 0.5) + 0.006 * s * X, q - 0.014 * Z],
            lambda t: 0.0036 * (1 - t),
            H,
            rng.choice([ash, reed, hair]),
            9,
            4,
        )
    if s > 0:
        bead(pt(s * 195, 13, -157), 0.008, H, pearl)
oval(head + 0.071 * Y + 0.032 * Z, 0.096 * X, 0.084 * Y, 0.114 * Z, hair, H, 24, 16)
for s in sides:
    for j in range(31):
        p = head + V((s * rand(0.061, 0.087), rand(-0.089, 0.081), rand(0.071, 0.136)))
        q = head + V((s * rand(0.089, 0.119), rand(-0.034, 0.019), rand(-0.081, 0.016)))
        z = rand(-0.117, 0.013)

        def wave(t):
            a = 14 * t + j
            return (
                path([p, p.lerp(q, 0.46) + s * 0.029 * X, q, q + 0.014 * X + z * Z], t)
                + 0.008 * sin(a) * X
                + 0.019 * cos(a) * Y
            )

        tube(
            wave,
            lambda t: 0.0056 * (1 - t) ** 0.83,
            H,
            rng.choice([ash, hair, reed, fold]),
            21,
            5,
        )
    for j in range(16):
        p = head + V((s * rand(0.02, 0.087), -0.102, 0.111))
        q = head + V((s * rand(0.091, 0.131), -0.087, rand(-0.046, 0.062)))
        tube(
            lambda t: p.lerp(q, t)
            + 0.01 * sin(t * 9 + j) * X
            + 0.013 * cos(t * 11 + j) * Y,
            lambda t: 0.0022 * (1 - t),
            H,
            rng.choice([reed, ash, hair]),
            21,
            5,
        )


def scarf(t, v):
    a = v * tau
    d = sin(a) * X + cos(a) * F
    return (
        head
        + (0.129 + 0.017 * sin(19 * t + sin(a * 3)) * 0.47) * cos(t * pi / 2) * d
        + 0.039 * Y * t
        + (0.059 + 0.063 * cos(a) + (0.134 - 0.068 * cos(a)) * sin(t * pi / 2)) * Z
    )


grid(
    18,
    49,
    lambda t, v: (
        scarf(t, v),
        H,
        uv(455 + 34 * sin(tau * v) * (1 - t), 42 + 16 * cos(tau * v) * (1 - t)),
    ),
    panel,
)
for t in [0, 0.074, 0.136]:
    tube(lambda v: scarf(t, v), 0.005, H, rust, 53, 5)
oval(head + 0.133 * Y + 0.018 * Z, 0.056 * X, 0.041 * Y, 0.037 * Z, rust, H, 17, 14)
for s in sides:

    def rag(t, v):
        return (
            head
            + 0.133 * Y
            + 0.017 * Z
            + 0.159 * Y * t
            + (0.039 * sin(6 * t) + 0.034 * s * t + 0.091 * (v - 0.5)) * X
            - (0.189 - 0.054 * s) * t * Z
            + 0.016 * sin(v * 11 + t * 7) * Y
        )

    grid(
        17,
        12,
        lambda u, v: (rag(u, v), group(f"Kerchief.{s}"), uv(455 + 44 * v, 21 + 45 * u)),
        panel,
    )


def tunic(t, v, r=0):
    a = tau * v
    x, y, z = profile(
        [
            (0.276, 0.223, 1.216),
            (0.219, 0.184, 1.346),
            (0.263, 0.213, 1.529),
            (0.286, 0.176, 1.635),
            (0.119, 0.129, 1.751),
        ],
        t,
    )
    k = 0.01 * sin(13 * a + 9 * t) + 0.006 * cos(26 * t + 3 * a) + r
    return V(
        (
            (x + k) * sin(a),
            -(y + k) * cos(a),
            z + 0.017 * sin(6 * a) * (1 - t) - 0.061 * max(0, cos(a)) * t,
        )
    )


grid(28, 59, lambda t, v: (tunic(t, v), torso, uv(451 + 67 * v, 454 - 103 * t)), panel)
tube(lambda v: tunic(0, v), 0.009, torso, sea, 61, 5)
for s in sides:
    grid(
        18,
        10,
        lambda t, v: (
            tunic(
                0.57 + 0.423 * t,
                s * (0.031 + 0.169 * t * v + 0.035 * sin(t * pi)),
                0.012 + 0.029 * v,
            ),
            torso,
            uv(537 + 32 * v, 429 - 96 * t),
        ),
        panel,
    )
    tube(
        lambda t: tunic(
            0.57 + 0.423 * t, s * (0.031 + 0.169 * t + 0.035 * sin(t * pi)), 0.041
        ),
        0.005,
        torso,
        ash,
        21,
        5,
    )
    for j in range(4):
        p = tunic(0.146 + 0.142 * j, 0.047 * s, 0.011)
        oval(p, 0.017 * X, 0.009 * Y, 0.018 * Z, copper, torso, 14, 9)
        ring(p + 0.006 * F, 0.014 * X, 0.014 * Z, 0.002, torso, gilt, 14, 4)

    def flap(t, v):
        a = s * (v * 2.087 + 0.164 * t**3 - 0.117)
        return (
            V(
                (
                    (0.257 + 0.054 * t) * sin(a),
                    -(0.207 + 0.067 * t) * cos(a),
                    1.224 - 0.541 * t + 0.039 * t * sin(a * 5),
                )
            )
            + (0.009 * sin(t * 14 + a * 9) + 0.027) * F
        )

    def flapw(t, v):
        return mix(
            "Root", "Hem" if v < 0.48 else f"Skirt.{s}", ease((t - 0.127) / 0.579)
        )

    grid(
        22,
        36,
        lambda t, v: (flap(t, v), flapw(t, v), uv(417 + 61 * v, 683 + 279 * t)),
        panel,
    )
    for v in [0, 1]:
        tube(lambda t: flap(t, v), 0.005, lambda t: flapw(t, v), tar, 26, 6)
    stitch(lambda v: flap(0.967, v) + F * 0.002, lambda v: flapw(0.967, v), ash, 34)
for i in range(4):

    def foldband(t):
        return V(
            (
                0.269 * sin(tau * t),
                -0.238 * cos(tau * t),
                1.154 + i * 0.022 + 0.023 * sin(tau * 2 * t + i),
            )
        )

    tube(foldband, 0.021, waist, panel, 47, 9, sampled(426, 539, 76, 23))
tie = V((0.201, -0.194, 1.193))
oval(tie, 0.059 * X, 0.046 * Y, 0.057 * Z, ochre, waist, 16, 10)
for s in sides:

    def tip(t, v):
        return (
            tie
            + 0.127 * t * X
            - 0.396 * t * Z
            + 0.039 * t * F
            + 0.093 * (v - 0.5) * X
            + 0.034 * s * sin(4 * t) * X
            + 0.022 * sin(9 * v + 9 * t) * Y
        )

    grid(
        26,
        9,
        lambda t, v: (tip(t, v), group("Skirt.1"), uv(429 + 29 * v, 533 + 19 * t)),
        panel,
    )
    for j in range(11):
        p = tip(1, j / 10)
        arc(
            [p, p - 0.063 * Z + 0.033 * X * rand(-1, 1)],
            0.0026,
            group("Skirt.1"),
            ochre,
        )
c = V((0.16, -0.343, 0.977))
arc([tie, c], 0.006, waist, brass)
oval(c, 0.047 * X, 0.043 * Y, 0.064 * Z, chalk, waist, 19, 13)
for z in [-0.034, 0.018, 0.031]:
    ring(c + z * Z, 0.048 * X, 0.044 * Y, 0.004, waist, brass)
bead(c + 0.066 * Z, 0.011, waist, chalk)


# A fitted linen yoke seals the neckline through the sternum turn.
def yoke(t, v):
    a = v * tau
    return (
        tunic(1, v).lerp(head - 0.14 * Z + 0.063 * (sin(a) * X + cos(a) * F), t)
        + 0.011 * sin(pi * t) * Z
    )


grid(7, 61, lambda t, v: (yoke(t, v), torso, (t, v)), linen)
tube(lambda v: yoke(0.59, v), 0.006, torso, scour, 54, 6)
tube(lambda v: yoke(0, v), 0.009, torso, sea, 54, 6)
for s in sides:

    def collar(t, v):
        a = t * (pi - 0.283) + 0.283 * (1 - v)
        p = tunic(1, s * a / tau, 0.005)
        return p + v * (
            (0.069 - 0.054 * cos(t * pi)) * Z + 0.026 * (sin(a) * s * X + cos(a) * F)
        )

    grid(23, 9, lambda t, v: (collar(t, v), torso, (t, v)), sea)
    tube(lambda t: collar(t, 1), 0.0041, torso, linen, 27, 6)
    tube(lambda t: collar(t, 0.91), 0.0023, torso, ochre, 28, 5)
textile(
    V((0, 0.033, 1.076)), 0.237 * X, 0.198 * Y, 0.213 * Z, waist, (422, 1053), 25, 15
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
        [0.119, 0.113, 0.111, 0.108, 0.097, 0.091, 0.081, 0.071, 0.058],
        lambda u, v: uv(389 + 29 * sin(tau * v), 1229 + 117 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(394 + 33 * sin(tau * v), 1432 - u * 71)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.087 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (389, 1371))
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
    textile(a, 0.103 * X, 0.103 * Y, 0.097 * Z, group(upper), (426, 355))

    # Sailcloth breeches blouse out above the seaboots.
    def hose(t, v):
        u = 0.063 + t * 0.519
        r = leg(u, v) - path(list(legs[s]), u)
        return leg(u, v) + r.normalized() * (
            0.033 + 0.019 * t + 0.011 * sin(49 * v + 8 * t) - 0.047 * t**14
        )

    for j in range(24):
        grid(
            18,
            4,
            lambda t, v: (hose(t, (v + j) / 24), lw(0.063 + t * 0.519), (t, v)),
            sea if j % 2 else charcoal,
        )
    tube(lambda v: leg(0.568, v), 0.018, lw(0.568), tar, 31, 8)
    tube(lambda v: leg(0.618, v), 0.011, lw(0.618), tar, 31, 8)

    def rolled(t, v):
        u = 0.6 * t
        d = (sleeve(u, v) - path([a, k, h], u)).normalized()
        return sleeve(u, v) + d * (
            0.029 + 0.014 * sin(27 * t + 9 * v) + 0.014 * sin(33 * v + 5 * t)
        )

    grid(
        26,
        32,
        lambda t, v: (
            rolled(t, v),
            sw(0.6 * t),
            uv(332 + 14 * cos(tau * v), 349 + 36 * t),
        ),
        panel,
    )
    for j in range(5):
        t = 0.751 + 0.056 * j
        tube(
            lambda v: rolled(t + 0.017 * sin(12 * v + j), v),
            0.018,
            sw(0.6 * t),
            panel,
            31,
            7,
            sampled(314, 425, 51, 28),
        )
    # Freckles follow the tapered arm, including the backs of the wrists.
    for j in range(186):
        u = rand(0.633, 0.989)
        v = rand(0, 1)
        bead(sleeve(u, v), rand(0.0007, 0.0032), sw(u), rng.choice([blush, reed, hair]))
    for j in range(3):
        v = 0.17 + j * 0.321
        tube(
            lambda t: sleeve(0.66 + 0.291 * t, v + 0.033 * sin(7 * t + j)),
            lambda t: 0.004 * sin(pi * t),
            group(lower),
            skin,
            16,
            5,
        )
    w = group(f"Hand.{s}")
    oval(h + 0.039 * F, 0.047 * X, 0.061 * Y, 0.033 * Z, skin, w, 16, 11)
    if s < 0:
        d = (pot - handle).normalized()
        b = d.cross(Z).normalized()
        for j in range(4):
            p = handle + 0.024 * (j - 1.5) * d
            pts = [
                p - 0.044 * F + 0.026 * Z,
                p - 0.034 * b + 0.023 * Z,
                p + 0.029 * b + 0.027 * Z,
                p + 0.034 * b - 0.011 * Z,
                p - 0.004 * b - 0.027 * Z,
            ]
            arc(pts, lambda t: 0.014 - 0.004 * t, w, skin, 17, 8)
            oval(pts[3] + 0.011 * b, 0.007 * d, 0.002 * b, 0.008 * Z, nail, w, 9, 5)
        arc(
            [
                h + 0.032 * X,
                handle + 0.039 * X + 0.033 * F,
                handle + 0.03 * F - 0.017 * Z,
            ],
            lambda t: 0.018 - 0.006 * t,
            w,
            skin,
        )
    else:
        for j in range(4):
            p = pinch + 0.026 * j * X + 0.018 * Z * j
            pts = [
                h + 0.042 * F + 0.021 * (j - 1.5) * X,
                h + 0.067 * F + 0.016 * (j - 1.5) * X + 0.056 * Z,
                p + 0.014 * X + 0.023 * Z,
                p,
            ]
            arc(pts, lambda t: 0.014 - 0.005 * t, w, skin, 17, 7)
            oval(pts[-1] + 0.009 * F, 0.006 * X, 0.001 * Y, 0.008 * Z, nail, w, 8, 6)
        arc(
            [h - 0.033 * X, h + 0.089 * F - 0.053 * X, pinch + 0.012 * Y],
            lambda t: 0.018 - 0.006 * t,
            w,
            skin,
        )
    for j in range(14):
        bead(
            h
            + 0.041 * F
            + 0.031 * Z
            + rand(-0.027, 0.027) * X
            + rand(-0.018, 0.018) * Y,
            0.0018,
            w,
            hair,
        )

w = group("Skillet")
d = (pot - handle).normalized()
b = d.cross(Z).normalized()
arc(
    [handle - 0.123 * d, pot - 0.211 * d],
    lambda t: 0.023 + 0.011 * t,
    w,
    copper,
    15,
    10,
)
ring(handle - 0.127 * d, 0.023 * d, 0.018 * b, 0.007, w, brass)


def pan(t, v):
    r, z = profile(
        [
            (0.001, -0.068),
            (0.176, -0.068),
            (0.213, -0.063),
            (0.231, -0.033),
            (0.249, 0.038),
            (0.241, 0.042),
            (0.212, -0.044),
            (0.003, -0.047),
        ],
        t,
    )
    return pot + r * (sin(tau * v) * X + cos(tau * v) * Y) + z * Z


grid(21, 48, lambda t, v: (pan(t, v), w, (t, v)), copper)
for t in [0.25, 0.307, 0.587, 0.69]:
    tube(lambda v: pan(t, v), 0.006, w, brass if t > 0.5 else charcoal, 49, 5)
w = group("Sand")
oval(pot, 0.231 * X, 0.228 * Y, 0.035 * Z, grain, w, 34, 12)
for i in range(173):
    a = rand(0, tau)
    r = 0.209 * rand(0.017, 1) ** 0.5
    p = pot + r * (sin(a) * X + cos(a) * Y) + 0.035 * sqrt(1 - (r / 0.228) ** 2) * Z
    bead(p, rand(0.002, 0.009), w, rng.choice([gilt, ochre, fire, grain]))
for j in range(6):

    def smoke(t):
        a = tau * j / 6 + 6 * t
        return (
            pot + (0.091 + 0.014 * t) * sin(a) * X + 0.103 * cos(a) * Y + 0.306 * t * Z
        )

    tube(smoke, lambda t: 0.0021 * (1 - t) * abs(sin(6 * t)), w, ochre, 21, 5)
w = group("Pinch")
for i in range(41):
    t = rand(0.01, 1)
    p = pinch - 0.379 * t * Z + t * (rand(-0.034, 0.034) * X + rand(-0.019, 0.021) * Y)
    bead(p, rand(0.0017, 0.0049), w, salt)
for n in ["Salt", "Heat"]:
    w = group(n)
    mat = salt if n == "Salt" else grain
    p = V((0, -2.151, 0.043))
    for r in [0.418, 0.491]:
        ring(p, r * X, r * Y, 0.006, w, mat, 43, 5)
    for j in range(19):
        a = tau * j / 19

        def stream(t):
            r = 0.093 + 0.379 * t
            b = a + t * 1.477
            return (
                p
                + r * (sin(b) * X + cos(b) * Y)
                + (0.417 + 0.173 * cos(a)) * (t if n == "Heat" else (1 - t) ** 1.16) * Z
            )

        tube(stream, lambda t: 0.013 * (1 - t), w, mat, 16, 5)
        for i in range(8):
            bead(
                stream(rand(0.107, 1)) + 0.061 * Z * rand(-0.29, 1),
                rand(0.003, 0.016),
                w,
                mat,
            )
    for j, origin in enumerate(showers[n]):
        w = group(f"{n}.{j}")
        for i in range(23):
            q = V(origin) + V(
                (rand(-0.091, 0.091), rand(-0.061, 0.061), rand(-0.078, 0.081))
            )
            bead(
                q,
                rand(0.004, 0.019),
                w,
                mat if i % 3 else (fire if n == "Heat" else pearl),
            )

mesh.finish("Salt supper")
counts = dict(Idle=133, Move=56, Attack=98, Hit=33, Victory=128, Yield=97)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    walk = float(name == "Move")
    trace = beat("Idle", 0.059, 0.228, 0.337, 0.671)
    press = beat("Idle", 0.347, 0.539, 0.68, 0.927)
    listen = cue(1, 11, 16, 27)
    rise = cue(9, 21, 27, 37)
    draw = cue(27, 36, 39, 47)
    close = cue(33, 45, 48, 57)
    fling = cue(48, 56, 59, 71)
    stagger = cue(58, 71, 76, 94)
    knock = beat("Hit", 0.011, 0.176, 0.239, 0.644)
    catch = beat("Hit", 0.207, 0.356, 0.496, 0.949)
    recognise = beat("Victory", 0.017, 0.263, 0.736, 0.971)
    lift = beat("Victory", 0.316, 0.493, 0.647, 0.879)
    grieve = beat("Yield", 0.056, 0.619)
    fall = beat("Yield", 0.29, 0.96)
    shift = V(
        (
            0.019 * sin(p)
            + 0.052 * walk * cos(p)
            - 0.049 * trace
            + 0.057 * press
            + 0.093 * listen
            - 0.063 * rise
            + 0.101 * draw
            + 0.046 * close
            - 0.123 * fling
            + 0.073 * knock
            - 0.042 * fall,
            0.008 * cos(p)
            + 0.039 * listen
            + 0.093 * rise
            - 0.167 * draw
            + 0.088 * close
            - 0.213 * fling
            + 0.061 * stagger
            + 0.143 * knock
            - 0.067 * fall,
            -0.021
            + 0.009 * sin(p)
            - 0.032 * walk
            - 0.016 * walk * cos(2 * p)
            - 0.041 * listen
            - 0.046 * draw
            - 0.091 * close
            - 0.071 * fling
            - 0.063 * knock
            - 0.029 * catch
            - 0.092 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.21 * cos(phase) * Y + 0.186 * max(0, sin(phase)) ** 2 * Z)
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
            - 0.557 * walk
            - 0.061 * listen
            - 0.127 * close
            - 0.114 * knock
            - 0.206 * fall,
        ),
    )
    turn = Q(
        Z,
        -0.043 * sin(p)
        + 0.129 * walk * cos(p)
        - 0.289 * trace
        + 0.163 * press
        + 0.146 * listen
        + 0.361 * rise
        - 0.337 * draw
        - 0.432 * close
        + 0.417 * fling
        - 0.261 * stagger
        - 0.287 * knock
        + 0.176 * recognise
        - 0.244 * lift
        - 0.13 * grieve,
    ) @ Q(
        X,
        0.049 * cos(p)
        + 0.093 * walk
        + 0.077 * trace
        + 0.121 * listen
        - 0.139 * rise
        + 0.211 * draw
        + 0.133 * close
        + 0.183 * fling
        - 0.266 * knock
        + 0.177 * catch
        - 0.164 * recognise
        + 0.127 * lift
        + 0.326 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.204
            + 0.079 * cos(p)
            + 0.156 * walk
            - 0.257 * trace
            + 0.619 * press
            + 0.284 * listen
            - 0.109 * rise
            + 0.497 * draw
            + 0.337 * close
            - 0.17 * fling
            + 0.167 * stagger
            + 0.294 * knock
            + 0.539 * recognise
            - 0.469 * lift
            + 0.047 * fall,
        )
        @ Q(
            X,
            0.196
            + 0.037 * sin(p)
            + 0.147 * trace
            - 0.066 * press
            + 0.132 * listen
            - 0.248 * rise
            - 0.109 * draw
            - 0.051 * close
            - 0.311 * fling
            + 0.094 * stagger
            + 0.166 * catch
            - 0.226 * recognise
            + 0.184 * lift
            + 0.121 * fall,
        )
        @ Q(
            Y,
            -0.102
            + 0.036 * sin(p)
            + 0.067 * trace
            + 0.117 * press
            + 0.047 * listen
            + 0.208 * draw
            - 0.083 * close
            + 0.217 * fling
            - 0.173 * knock
            + 0.201 * recognise
            + 0.239 * fall,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Kerchief.{s}",
            Q(
                Z,
                s * 0.096 * sin(p)
                + 0.176 * walk
                - 0.106 * rise
                + 0.19 * draw
                - 0.314 * fling
                + 0.369 * knock,
            )
            @ Q(
                X, 0.093 + 0.073 * cos(p) + 0.109 * walk + 0.273 * fling + 0.089 * lift
            ),
        )
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.029 * sin(p)
                    - 0.086 * walk
                    + 0.106 * trace
                    + 0.131 * press
                    + 0.077 * listen
                    - 0.118 * rise
                    - 0.091 * draw
                    - 0.152 * close
                    + 0.326 * fling
                    + 0.193 * stagger
                    - 0.109 * knock
                    + 0.137 * recognise
                    + 0.107 * lift
                    - 0.069 * fall,
                    0.099 * walk * cos(p)
                    - 0.114 * trace
                    - 0.051 * press
                    - 0.076 * listen
                    + 0.109 * rise
                    + 0.161 * draw
                    + 0.166 * close
                    - 0.419 * fling
                    - 0.173 * stagger
                    + 0.173 * knock
                    - 0.064 * recognise
                    - 0.129 * lift
                    + 0.117 * fall,
                    0.026 * cos(p)
                    + 0.109 * walk
                    + 0.147 * trace
                    + 0.059 * press
                    + 0.164 * listen
                    + 0.064 * rise
                    + 0.149 * draw
                    - 0.139 * close
                    + 0.547 * fling
                    + 0.234 * stagger
                    - 0.093 * knock
                    + 0.331 * catch
                    + 0.163 * recognise
                    + 0.153 * lift
                    - 0.14 * grieve,
                )
            )
            rot = Q(
                Z,
                0.06 * sin(p)
                - 0.103 * walk
                + 0.287 * trace
                + 0.16 * listen
                - 0.317 * draw
                - 0.377 * close
                + 0.111 * fling
                + 0.317 * stagger
                - 0.184 * knock
                + 0.131 * recognise,
            ) @ Q(
                X,
                0.038 * cos(p)
                + 0.097 * walk
                - 0.157 * trace
                + 0.079 * press
                + 0.153 * listen
                - 0.183 * rise
                + 0.144 * draw
                + 0.311 * close
                - 0.843 * fling
                + 0.239 * stagger
                - 0.431 * knock
                + 0.186 * catch
                - 0.11 * recognise
                - 0.095 * lift
                + 0.39 * fall,
            )
        else:
            goal = h + V(
                (
                    0.027 * cos(p)
                    + 0.046 * walk
                    - 0.099 * trace
                    - 0.16 * press
                    - 0.23 * listen
                    + 0.113 * rise
                    - 0.334 * draw
                    + 0.194 * close
                    + 0.183 * fling
                    - 0.196 * stagger
                    - 0.147 * knock
                    - 0.076 * recognise
                    - 0.219 * lift
                    + 0.111 * fall,
                    -0.149 * walk * cos(p)
                    - 0.076 * trace
                    - 0.184 * press
                    - 0.104 * listen
                    + 0.111 * rise
                    - 0.433 * draw
                    + 0.261 * close
                    + 0.249 * fling
                    - 0.164 * stagger
                    - 0.098 * knock
                    - 0.104 * recognise
                    - 0.187 * lift
                    + 0.074 * fall,
                    0.021 * sin(p)
                    - 0.476 * walk
                    + 0.093 * trace
                    - 0.136 * press
                    - 0.203 * listen
                    + 0.244 * rise
                    - 0.418 * draw
                    - 0.173 * close
                    - 0.346 * fling
                    - 0.216 * stagger
                    - 0.221 * knock
                    + 0.124 * catch
                    + 0.086 * recognise
                    - 0.259 * lift
                    - 0.427 * grieve
                    - 0.179 * fall,
                )
            )
            rot = Q(
                Y,
                0.081 * sin(p)
                + 0.211 * walk
                + 0.247 * trace
                - 0.341 * press
                + 0.169 * listen
                + 0.198 * rise
                - 0.377 * draw
                + 0.24 * close
                + 0.264 * fling
                + 0.39 * knock
                - 0.071 * lift
                - 0.127 * fall,
            ) @ Q(
                X,
                0.149 * cos(p)
                + 0.274 * walk
                + 0.189 * trace
                + 0.071 * listen
                - 0.247 * rise
                + 0.553 * draw
                + 0.221 * knock
                - 0.167 * recognise
                + 0.261 * fall,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.711 * s * X + 0.151 * Y - 0.613 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
    key("Skillet")
    key("Sand", Q(X, 0.029 * cos(p) - 0.058 * walk + 0.134 * fling + 0.121 * knock))
    key(
        "Pinch",
        rot.inverted()
        @ Q(Z, 0.313 * cos(3 * p))
        @ Q(X, -0.091 + 0.217 * sin(p) - 0.239 * draw),
    )
    for n, value in [("Salt", cue(28, 37, 41, 54)), ("Heat", cue(49, 57, 61, 78))]:
        key(n, Q(), -shift)
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * value,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))
        for j, place in enumerate(showers[n]):
            release = (31 if n == "Salt" else 51) + j
            flight = max(0, min(1, (98 * t - release) / 6)) * cue(
                release - 3, release, release + 7, release + 13
            )
            origin = V(place)
            aim = V(((j - 1) * 0.136, -2.151, 0.107))
            q = (
                origin.lerp(aim, flight)
                + (0.217 if n == "Salt" else 0.399) * sin(pi * flight) * Z
            )
            bone = f"{n}.{j}"
            key(
                bone,
                Q(Z, flight * tau),
                q - origin - shift if name == "Attack" else V((0, 0, 0)),
            )
            spray = rig.pose.bones[bone]
            spray.scale = (
                0.0002
                + 0.9998 * cue(release - 1, release + 1, release + 5, release + 7),
            ) * 3
            spray.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
