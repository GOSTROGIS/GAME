"""Luthra Sift • Bride of the night watch. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake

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
    "Luthra Sift", bpy.data.armatures.new("The waking thread")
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
rng = random.Random(28901)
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
    hip = V((s * 0.122, 0, 1.05))
    knee = V((s * 0.152, -0.051, 0.578))
    ankle = V((s * 0.207, 0.012 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.238, 0, 1.641))
    elbow = V((s * 0.327, -0.027, 1.304))
    wrist = V((s * 0.316, -0.376, 1.318))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", chest + 0.247 * s * X, chest + 0.376 * s * X - 0.818 * Z, "Root")
    joint(
        f"Veil.{s}",
        head + 0.113 * s * X + 0.053 * Y,
        head + 0.224 * s * X + 0.185 * Y - 0.357 * Z,
        "Head",
    )
rail = arms[-1][2] + 0.087 * F
bail = arms[1][2] + 0.087 * F
joint("Hoop", rail, rail + 0.24 * Z, "Hand.-1")
joint("Bobbin", bail, bail + 0.21 * Z, "Hand.1")
joint("Vow", V((0, -0.506, 1.233)), V((0, -0.508, 1.083)), "Root")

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


skin = finish("Burnt umber", (0.112, 0.048, 0.03), rough=0.829)
blush = finish("Earthen red", (0.068, 0.021, 0.012), rough=0.842)
fold = finish("Coal dust", (0.018, 0.007, 0.004), rough=0.81)
hair = finish("Iron roots", (0.029, 0.026, 0.026), rough=0.699)
silver = finish("Cinder grey", (0.156, 0.142, 0.132), rough=0.711)
ash = finish("Salt smoke", (0.072, 0.061, 0.056), rough=0.794)
pearl = finish("Reflection", (0.689, 0.611, 0.544), 0.3, 0.277)
brass = finish("Old bell metal", (0.304, 0.167, 0.057), 0.76, 0.317)
tar = finish("Walnut", (0.039, 0.016, 0.007), 0.07, 0.56)
flax = finish("Flax", (0.381, 0.299, 0.204), rough=0.831)
red = finish("Lac dye", (0.14, 0.022, 0.016), rough=0.847)
gilt = finish("Tiny stitches", (0.429, 0.283, 0.114), 0.192, 0.586)
charcoal = finish("Ash binding", (0.019, 0.014, 0.011), rough=0.851)
green = finish("Sage", (0.063, 0.081, 0.069), rough=0.87)
vow = finish("Waking thread", (0.472, 0.079, 0.016), 0.16, 0.46, 1.186)
vow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.491,
    0.093,
    0.021,
    1,
)


def uv(x, y):
    return (x / 537, 1 - y / 812)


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
mm = 0.000574


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-272, 61, -119, 73),
    (-253, 110, -92, 114),
    (-216, 151, -57, 158),
    (-167, 166, -32, 182),
    (-119, 174, -14, 201),
    (-71, 188, -2, 215),
    (-31, 188, 2, 224),
    (0, 179, 11, 221),
    (56, 177, 17, 226),
    (117, 179, 24, 218),
    (169, 167, 27, 206),
    (224, 135, 31, 169),
    (265, 81, 36, 113),
    (283, 1, 35, 1),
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
    x = abs(x)
    f = -28 * g(x - 109, z + 61, 63, 51) + 8 * g(x - 113, z + 145, 46, 39)
    f += 24 * g(x - 84, z - 3, 55, 32) - 24 * g(x - 71, z - 39, 62, 24)
    f -= (
        19 * g(x, z - 16, 29, 63)
        + 26 * g(x, z + 32, 32, 59)
        + 41 * g(x, z + 79, 34, 33)
    )
    f -= 29 * g(x - 42, z + 89, 22, 23) + 17 * g(x, z + 107, 14, 18)
    f += 8 * g(x - (44 - (z + 92) * 0.47), z + 135, 7, 52)
    f -= 24 * g(x, z + 154, 76, 42) + 4 * g(x - 11, z + 121, 5, 17)
    f += 8 * g(x, z + 201, 49, 13) - 13 * g(x, z + 241, 59, 29)
    f += 4 * g(x - 86, z + 39 + 0.004 * (x - 74) ** 2, 46, 6) + 3 * g(
        x - 152, z - 12, 28, 5
    )
    f += 3 * g(x - 13, z - 53, 6, 24) + 2 * cos(0.31 * z + 0.07 * x) * g(
        x - 119, z + 7, 38, 27
    )
    f += 4 * g(x - 91 + 0.37 * (z + 139), z + 157, 4, 43)
    for j in range(3):
        f += 2.33 * g(x, z - 77 - j * 19 - 0.0013 * x * x, 91, 3.7)
        f += 3 * g(x - 133, z + 6 + j * 9 + 0.18 * (x - 132), 22, 2)
    f += 5 * g(x - 83, z + 51 + 0.006 * (x - 74) ** 2, 46, 7) + 3 * g(
        x - 75, z + 187, 6, 22
    )
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


import numpy as np

W, D = 640, 420
a = np.arange(W)[None, :] * tau / W
a -= 0.68 * np.sin(a)
z = np.arange(D)[:, None] * 564 / D - 281
x = np.sin(a) * np.array([section(v)[0] for v in z[:, 0]])[:, None]


def dapple(x0, z0, w, h):
    return np.exp(-((abs(x) - x0) ** 2 / w**2 + (z - z0) ** 2 / h**2)) * np.clip(
        np.cos(a), 0, 1
    )


tone = np.random.default_rng(8067).normal(0.89, 0.077, (D, W))
tone += 0.115 * dapple(108, -61, 49, 43) + 0.092 * dapple(0, -68, 22, 41)
tone -= 0.292 * dapple(81, -4, 49, 32) + 0.152 * dapple(0, -198, 54, 12)
tone -= 0.12 * dapple(112, -166, 24, 28)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.412, 0.275, 0.209]
pix[:, :, 0] += 0.023 * dapple(81, -71, 62, 39)
for i in range(211):
    u = rng.choice([1, -1]) * rng.randrange(20, 151)
    v = rng.randrange(97, 262)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.581, 0.846)
# A broken ring of soot develops above the sleepers' brows.
radius = np.sqrt(x**2 + (z - 106) ** 2) + np.random.default_rng(15).normal(0, 3, (D, W))
deposit = np.exp(-(((radius - 34) / 9) ** 2)) * np.clip(np.cos(a), 0, 1)
pix[:, :, :3] *= 1 - 0.79 * deposit[:, :, None]
complexion = finish("Sleeping skin", (0.092, 0.043, 0.022), rough=0.923)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Luthra • Ember freckles", width=W, height=D)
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


grid(138, 146, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.207 * Z, 0.084 * X, 0.087 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 82 * u),
            -3 - 3 * u + f * (-11 + 24 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Hazel sap " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Luthra iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.49) * 82
            dz = (v - 0.566) * 24 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.051, 0.032, 0.024)
                if r < 8.02
                else (
                    (0.125, 0.072, 0.042)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.361 + tint, 0.231 + tint, 0.103 + tint)
                        if r <= 16
                        else (0.354, 0.296, 0.241)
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
    bead(aperture(0.49 - 0.047 * s, 0.731) + F * 0.00047, 0.00105, H, pearl)

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0013 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00095 if k else 0.00043,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 30 + 24 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00158 * (1.11 - t),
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
            lambda t: 0.00037 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 34, -96, 4.8), 0.0058 * X, 0.0021 * F, 0.0023 * Z, fold, H)
    ear = pt(s * 178, -22, -61)
    oval(ear, 0.017 * X, 0.019 * Y, 0.032 * Z, skin, H)
    ring(ear + s * 0.012 * X, Y * 0.014 + 0.006 * Z, Z * 0.029, 0.0037, H, skin)
    oval(ear + 0.014 * s * X + 0.004 * F, 0.005 * X, 0.011 * Y, 0.018 * Z, blush, H)


def mouth(u, v, k):
    x = 155 * (u - 0.5)
    z = (
        -156
        - 4 * abs(2 * u - 1) ** 2
        + ((3 if k else -4) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((18 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (5.8 + 3.9 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Wild rose", (0.13, 0.067, 0.043), rough=0.749)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.356, 0.231, 0.182]) + grad * np.array(
    [-0.017, -0.047, -0.008]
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
# Nine pieced stars across the keeper’s wedding quilt. A second weave
# along each diagonal picks out the stitching between the diamonds.
panel = mesh.front = finish("Vigil patchwork", (0.113, 0.037, 0.023), rough=0.769)
panel.use_nodes = True
layer = panel.node_tree
layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.831
layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.143
u, v = np.meshgrid(np.arange(864) / 864, np.arange(864) / 864)
qx = u * 9
qy = v * 6
i = np.floor(qx)
j = np.floor(qy)
x = qx - i - 0.5
y = qy - j - 0.5
r = np.hypot(x, y)
a = np.arctan2(y, x)
colors = np.array(
    [
        [0.349, 0.123, 0.101],
        [0.267, 0.294, 0.233],
        [0.576, 0.422, 0.301],
        [0.397, 0.294, 0.196],
        [0.151, 0.116, 0.103],
        [0.204, 0.101, 0.072],
    ]
)
base = colors[((3 * i + 5 * j + i * j) % 6).astype(int)]
alt = colors[((3 * i + 5 * j + i * j + 2) % 6).astype(int)]
star = np.where((r < 0.331 + 0.143 * np.cos(8 * a))[:, :, None], alt, base)
star = np.where((abs(x) + abs(y) < 0.167)[:, :, None], colors[4], star)
star = np.where((r < 0.067)[:, :, None], colors[2], star)
seam = np.maximum(abs(x), abs(y))
star = np.where((seam > 0.479)[:, :, None], colors[4], star)
thread = (seam > 0.444) & (seam < 0.459) & (np.sin((x + y) * 94) > 0.05)
star = np.where(thread[:, :, None], colors[2], star)
star = np.where((u < 0.189)[:, :, None], colors[4], star)
field = np.random.default_rng(147).normal(1, 0.069, r.shape)
field += 0.047 * np.cos(u * 1469) + 0.042 * np.sin(v * 979) + 0.073 * np.sin(9 * r)
pixels = np.ones((*u.shape, 4), np.float32)
pixels[:, :, :3] = star * field[:, :, None]
image = bpy.data.images.new("Promises in flax", width=864, height=864)
image.pixels.foreach_set(pixels.ravel())
image.pack()
mapnode = layer.nodes.new("ShaderNodeTexImage")
mapnode.image = image
layer.links.new(mapnode.outputs[0], layer.nodes["Principled BSDF"].inputs["Base Color"])


# Linen cowl with a deep pointed arc. Folds radiate from the fastening
# beneath the chin. The two ears of the veil settle separately.
def hood(t, v):
    a = pi * (v - 0.5) * 2
    b = -0.675 + 2.24579 * t
    d = 0.007 * sin(11 * a + 3 * t) + 0.004 * cos(29 * a - 16 * t)
    return head + V(
        (
            (0.179 + d) * sin(a) * cos(b),
            0.038 + 0.226 * sin(b),
            (0.239 + d) * cos(a) * cos(b) + 0.021 - 0.047 * t,
        )
    )


grid(49, 112, lambda t, v: (hood(t, v), H, (v, t)), flax)
for t in [0, 0.024, 0.068, 0.087]:
    tube(
        lambda v: hood(t, v),
        0.008 if t == 0 else 0.003,
        H,
        red if t in [0, 0.087] else gilt,
        119,
        6,
    )
stitch(lambda v: hood(0.052, v), H, tar, 103, 0.00144)
for s in sides:
    w = group(f"Veil.{s}")

    def tie(t, v):
        return head + V(
            (
                s * (0.121 + 0.106 * t + 0.026 * cos(t * 7) + 0.056 * (v - 0.5)),
                0.01 + 0.197 * t + 0.021 * sin(7 * t + 8 * v),
                -0.036 - 0.467 * t + 0.021 * sin(5 * v),
            )
        )

    grid(32, 16, lambda t, v: (tie(t, v), w, (t, v)), flax)
    for v in [0, 1]:
        tube(lambda t: tie(t, v), 0.003, w, gilt, 35)
    for j in range(5):
        arc([tie(1, j / 4), tie(1, j / 4) - rand(0.026, 0.062) * Z], 0.003, w, red)
# Dark undercut and iron-grey corkscrew locks pressed out of the hood.
oval(head + 0.049 * Z + 0.027 * Y, 0.116 * X, 0.139 * Y, 0.133 * Z, hair, H, 31, 22)
for i in range(31):
    a = (i - 15) * 0.088
    base = head + V(
        (0.117 * sin(a), -0.104 + 0.061 * (1 - cos(a)), 0.125 * cos(a) + 0.028)
    )
    k = rand(0.068, 0.117) + 0.074 * abs(sin(a)) ** 3
    phase = rand(0, tau)

    def spiral(t):
        b = phase + 18 * t
        return base + V(
            (
                0.012 * cos(b) + 0.03 * sin(a) * t,
                0.014 * sin(b) - 0.024 * t,
                -k * t + 0.022 * (1 - cos(t * pi)),
            )
        )

    tube(
        spiral,
        lambda t: 0.0093 - 0.0039 * t,
        H,
        rng.choice([ash, ash, hair, silver]),
        34,
        6,
    )
    tube(lambda t: spiral(t) + 0.007 * F, 0.00185, H, silver, 34, 4)
for i in range(22):
    s = rng.choice(sides)
    a = rand(0.904, 1.499)
    b = rand(0, tau)

    def cork(t):
        return head + V(
            (
                s * (0.121 + 0.012 * cos(b + t * 24) + 0.022 * t),
                -0.081 + 0.017 * sin(t * 23 + b) + 0.032 * sin(a * 3),
                0.067 - t * (0.191 - 0.028 * cos(b)),
            )
        )

    tube(cork, lambda t: 0.0061 - 0.0045 * t, H, rng.choice([hair, ash, silver]), 43, 5)


def jacket(t, a):
    x, y, z = profile(
        [
            (0.277, 0.206, 1.053),
            (0.234, 0.181, 1.174),
            (0.213, 0.179, 1.328),
            (0.251, 0.213, 1.477),
            (0.263, 0.186, 1.569),
            (0.257, 0.137, 1.633),
            (0.117, 0.111, 1.723),
        ],
        t,
    )
    d = 0.005 * sin(19 * a + 7 * t) + 0.003 * cos(39 * t - 9 * a)
    return V(((x + d) * sin(a), -(y + d) * cos(a), z))


def jt(t):
    return mix("Root", "Chest", ease((t - 0.074) / 0.236))


grid(
    36,
    74,
    lambda t, v: (jacket(t, v * tau), jt(t), (v * 0.644 + 0.222, 0.336 * t)),
    red,
)
for s in sides:
    for i in range(2):
        tube(
            lambda t: jacket(t, s * (0.014 + 0.037 * i + 0.331 * t)),
            0.008,
            jt,
            gilt if i else tar,
            41,
        )
    for i in range(7):
        t = 0.34 + 0.059 * i
        bead(jacket(t, s * (0.137 + 0.331 * t)), 0.012, jt(t), brass)


# A folded corner of the wedding quilt is worn over her shoulders.
def cape(t, v):
    a = tau * v
    d = 0.013 * cos(7 * t + 10 * a) + 0.006 * cos(13 * t - 3 * a)
    return V(
        (
            (0.394 - 0.282 * t + d) * sin(a),
            -(0.293 - 0.172 * t + d) * cos(a),
            1.429
            + 0.281 * t
            + 0.046 * cos(a)
            - 0.036 * cos(2 * a)
            + 0.062 * sin(a) * (1 - t),
        )
    )


grid(26, 97, lambda t, v: (cape(t, v), torso, (0.222 + 0.777 * v, 0.333 * t)), panel)
for t in [0, 0.048, 0.933]:
    tube(lambda v: cape(t, v), 0.008, torso, red if t else charcoal, 106, 7)
stitch(lambda v: cape(0.026, v), torso, gilt, 159, 0.0019)
for i in range(5):
    tube(lambda v: cape(0.849 + i * 0.037, v) + 0.009 * i * Z, 0.023, torso, flax, 74)
for j in range(56):
    v = j / 56
    a = cape(0, v)
    p = a - 0.044 * Z + 0.016 * (sin(v * tau) * X - cos(v * tau) * Y)
    arc([a, p], 0.0038, torso, rng.choice([red, gilt, flax]))
    bead(p, 0.0052, torso, brass)
pin = cape(0.568, 0.006) + 0.038 * F
oval(pin, 0.054 * X, 0.014 * Y, 0.054 * Z, brass, torso)
ring(pin + 0.009 * F, 0.044 * X, 0.044 * Z, 0.005, torso, tar)
# The crossed flame of the Vigil.
arc(
    [
        pin + V((x, -0.017, z))
        for x, z in [
            (-0.022, -0.013),
            (-0.024, 0.009),
            (-0.013, 0.018),
            (-0.009, 0.003),
            (0.006, 0.028),
            (0.012, 0.011),
            (0.024, -0.013),
            (-0.022, -0.013),
        ]
    ],
    0.003,
    torso,
    charcoal,
    27,
)
arc(
    [pin - 0.024 * X + 0.019 * F + 0.022 * Z, pin + 0.024 * X + 0.019 * F - 0.021 * Z],
    0.004,
    torso,
    tar,
)


def skirt(t, v):
    a = v * pi
    d = (0.007 + 0.019 * t) * sin(19 * a + 2 * t) + 0.006 * cos(31 * a - 8 * t)
    return V(
        (
            (0.237 + 0.167 * t**0.91 + d) * sin(a),
            -(0.192 + 0.168 * t**0.76 + d) * cos(a),
            1.196 - 0.981 * t + 0.018 * sin(7 * a) * t**4,
        )
    )


def swt(t, v):
    q = ease(t * 1.37)
    f = ease((0.573 - abs(v)) / 0.318)
    fade = ease((1 - abs(v)) / 0.21)
    return (
        ("Root", 1 - q * fade),
        ("Hem", q * f * fade),
        (f"Flap.{1 if v>=0 else -1}", q * (1 - f) * fade),
    )


for layer in range(3):
    width = [1, 1, 0.461][layer]
    length = [1, 0.937, 0.811][layer]

    def skirtpoint(t, v):
        q = v * width
        a = q * pi
        return (
            skirt(t * length, q)
            + 0.023 * layer * (sin(a) * X - cos(a) * Y)
            + t**2 * layer * 0.028 * (1 - cos(a)) * Z
        )

    def weight(t, v):
        return swt(t * length, v * width)

    def grain(t, v):
        return (0.5554 + 0.3333 * v, t * 0.999)

    grid(
        45,
        108,
        lambda t, v: (
            skirtpoint(t, v * 2 - 1),
            weight(t, v * 2 - 1),
            grain(t, v * 2 - 1),
        ),
        [green, red, panel][layer],
        True,
    )
    for t in [1, 0.976, 0.929]:
        tube(
            lambda v: skirtpoint(t, 2 * v - 1),
            0.006 if t == 1 else 0.003,
            lambda v: weight(t, 2 * v - 1),
            charcoal if t == 1 else gilt,
            121,
        )
    stitch(
        lambda v: skirtpoint(0.953, 2 * v - 1),
        lambda v: weight(0.953, 2 * v - 1),
        flax,
        int(width * 179) + 13,
        0.00152,
    )
    if layer == 2:
        for s in sides:
            tube(lambda t: skirtpoint(t, s), 0.006, lambda t: weight(t, s), tar, 51)
            stitch(lambda t: skirtpoint(t, 0.982 * s), lambda t: weight(t, s), flax, 53)
        for j in range(7):
            v = j / 3 - 1
            tube(lambda t: skirtpoint(t, v), 0.003, lambda t: weight(t, v), tar, 51)


def belt(a):
    return V((0.276 * sin(a), -0.249 * cos(a), 1.169 + 0.011 * sin(2 * a)))


for j in range(3):
    tube(
        lambda t: belt(t * tau) + 0.023 * (j - 1) * Z,
        0.023,
        waist,
        tar if j == 1 else charcoal,
        86,
    )
for j in range(53):
    a = belt(tau * j / 53)
    bead(a + 0.02 * V((a.x, a.y, 0)).normalized(), 0.006, waist, brass)
ring(belt(0) + 0.017 * F, 0.062 * X, 0.043 * Z, 0.008, waist, brass)
for s in sides:
    c = belt(s * 1.216) - 0.139 * Z + 0.027 * s * X
    oval(c, 0.082 * X, 0.096 * Y, 0.121 * Z, tar, waist, 22, 16)
    ring(c + 0.047 * Z, 0.084 * X, 0.094 * Y, 0.009, waist, red)
    ring(c + 0.091 * F, 0.057 * X, 0.065 * Z, 0.004, waist, brass)
    bead(c + 0.106 * F, 0.013, waist, brass)
    arc([c + 0.019 * s * X, c + 0.016 * s * X + 0.146 * Z], 0.014, waist, tar)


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
            + 0.0038 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.0025 * sin(15 * pi * v + 3 * u)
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
        [0.102, 0.103, 0.101, 0.086, 0.069, 0.077, 0.065, 0.053, 0.046],
        lambda u, v: uv(64 + 21 * sin(tau * v), 621 + 186 * u),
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
                0.084 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(64 + 18 * sin(tau * v), 784 - u * 67)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.084 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (64, 754))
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
        [0.094, 0.107, 0.116, 0.101, 0.089, 0.091, 0.084, 0.073, 0.061],
        lambda u, v: uv(
            227 + 96 * v,
            356 + 288 * u,
        ),
    )
    textile(a, 0.089 * X, 0.099 * Y, 0.097 * Z, group(upper), (239, 319))
    # Layered embroidered sleeve edges.
    for i in [0.164, 0.722, 0.756, 0.831, 0.891, 0.924]:
        tube(
            lambda t: sleeve(i + 0.008 * sin(tau * 5 * t), t),
            0.012 if i > 0.88 else 0.005,
            sw(i),
            red if i not in [0.722, 0.831] else gilt,
            29,
            7,
        )
    for j in range(8):
        for direction in [-1, 1]:

            def diamond(t):
                return sleeve(t * 0.717 + 0.081, j / 8 + direction * t * 0.41)

            tube(diamond, 0.0019, lambda t: sw(t * 0.717 + 0.081), gilt, 26, 4)
    w = group(f"Hand.{s}")
    oval(h, 0.055 * X, 0.049 * Y, 0.048 * Z, skin, w, 18, 12)
    ring(h - 0.017 * F, 0.058 * X, 0.058 * Z, 0.008, group(lower), red)
    c = rail if s < 0 else bail
    lateral = Z
    back = X * s
    oval(h + 0.046 * F + 0.014 * back, 0.052 * X, 0.069 * Y, 0.052 * Z, skin, w)
    for j in range(4):
        q = c + (j - 1.5) * 0.025 * lateral
        pts = [
            q - 0.036 * F + 0.028 * back,
            q + 0.012 * F + 0.036 * back,
            q + 0.038 * F + 0.017 * back,
            q + 0.032 * F - 0.018 * back,
            q + 0.007 * F - 0.031 * back,
        ]
        arc(pts, lambda t: 0.0145 - 0.004 * t, w, skin, 15, 9)
        oval(pts[2] + 0.009 * F, 0.007 * lateral, 0.003 * F, 0.008 * back, blush, w)
        arc(
            [
                pts[2] - 0.009 * lateral + 0.012 * F,
                pts[2] + 0.009 * lateral + 0.012 * F,
            ],
            0.0009,
            w,
            blush,
        )
    arc(
        [
            c - 0.061 * F + 0.031 * lateral,
            c - 0.039 * F + 0.057 * lateral,
            c + 0.014 * F + 0.053 * lateral + 0.022 * back,
        ],
        0.016,
        w,
        skin,
    )

# A bronze embroidery frame, with a second smaller ring cut from
# Orik's bell suspended by the nine threads of the night watch.
w = group("Hoop")
center = rail - 0.208 * X
for r, m in [(0.208, brass), (0.193, tar), (0.072, brass)]:
    ring(center, r * X, r * Z, 0.011 if r > 0.1 else 0.008, w, m, 64, 9)
for j in range(9):
    a = tau * j / 9

    def spoke(t):
        b = a + t * 0.263
        return (
            center
            + (0.072 + 0.121 * t) * (cos(b) * X + sin(b) * Z)
            + 0.012 * F * sin(pi * t)
        )

    tube(spoke, 0.0039, w, vow, 14, 6)
    bead(spoke(1), 0.014, w, gilt)
    bead(spoke(0), 0.009, w, gilt)
    for k in [-1, 1]:
        p = spoke(1)
        arc(
            [
                p,
                center + 0.128 * (cos(a + 0.21 * k) * X + sin(a + 0.21 * k) * Z),
                spoke(0),
            ],
            0.002,
            w,
            gilt,
        )
for s in sides:
    ring(rail + s * 0.072 * Z - 0.013 * X, 0.021 * X, 0.022 * Y, 0.004, w, brass)
w = group("Bobbin")
arc([bail - 0.177 * Z, bail + 0.203 * Z], 0.022, w, tar, 12, 14)
for s in sides:
    core = bail + 0.121 * s * Z
    oval(core, 0.037 * X, 0.037 * Y, 0.044 * Z, flax, w, 25, 15)
    for h in [-1, 1]:
        p = core + 0.044 * h * Z
        oval(p, 0.053 * X, 0.053 * Y, 0.013 * Z, brass, w, 23, 10)
        ring(p, 0.052 * X, 0.052 * Y, 0.003, w, red, 31)
    tube(
        lambda t: core
        + 0.039 * (X * cos(15 * pi * t) + Y * sin(15 * pi * t))
        + (t - 0.5) * 0.078 * Z,
        0.0038,
        w,
        vow if s > 0 else gilt,
        123,
        5,
    )
bead(bail + 0.197 * Z, 0.022, w, brass)
# Both ends stay fixed to the implements. The centre carries a
# separately keyed wave that starts low and snaps out at full reach.
left = rail + 0.077 * Z + 0.016 * F - 0.017 * X
right = bail + 0.12 * Z + 0.039 * F
for i in [-1, 0, 1]:

    def link(t):
        return left.lerp(right, t) + sin(pi * t) * (
            0.06 * F - (0.202 + 0.024 * i) * Z + 0.019 * cos(t * tau) * X * i
        )

    def blend(t):
        if t < 0.5:
            return mix("Hoop", "Vow", ease(2 * t))
        return mix("Vow", "Bobbin", ease(2 * t - 1))

    tube(link, 0.004 if i == 0 else 0.0023, blend, vow if i == 0 else gilt, 71, 6)
    if i == 0:
        for j in range(1, 18):
            p = link(j / 18)
            bead(p, 0.0075, blend(j / 18), brass)
mesh.finish("Wedding vows")
counts = dict(Idle=132, Move=46, Attack=96, Hit=30, Victory=114, Yield=90)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    step = float(name == "Move")
    wind = cue(1, 21, 26, 43)
    lift = cue(11, 29, 54, 74)
    strike = cue(28, 47, 48, 64)
    ripple = cue(39, 58, 61, 81)
    hit = beat("Hit", 0, 0.198, 0.26, 0.717)
    gasp = beat("Hit", 0.234, 0.524, 0.597, 0.946)
    celebrate = beat("Victory", 0.042, 0.447, 0.713, 0.976)
    raiseup = beat("Victory", 0.218, 0.387, 0.488, 0.651)
    nod = beat("Victory", 0.637, 0.756, 0.814, 0.937)
    kneel = beat("Yield", 0.039, 0.844)
    bow = beat("Yield", 0.248, 0.951)
    breath = sin(p)
    glance = beat("Idle", 0.16, 0.326, 0.432, 0.717)
    offset = V(
        (
            0.013 * breath
            + 0.041 * step * sin(p)
            + 0.061 * wind
            - 0.081 * strike
            + 0.09 * hit,
            -0.008 * breath
            + 0.126 * wind
            - 0.192 * strike
            + 0.086 * hit
            - 0.044 * gasp
            - 0.051 * bow,
            -0.027
            - 0.009 * breath
            - 0.039 * step
            - 0.016 * step * cos(2 * p)
            - 0.086 * wind
            - 0.106 * strike
            - 0.071 * hit
            - 0.039 * gasp
            - 0.151 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.173 * cos(phase) * F + 0.088 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.185 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Flap.{s}",
            Q(
                Y,
                -s
                * (
                    0.031
                    + 0.025 * sin(2 * p + s)
                    + step * (0.084 + 0.033 * cos(phase))
                    + 0.099 * wind
                    + 0.119 * strike
                    + 0.167 * kneel
                ),
            )
            @ Q(
                X,
                0.019
                + 0.017 * cos(p + s)
                + 0.061 * step
                + 0.134 * strike
                - 0.029 * wind,
            ),
            0.063 * kneel * Z,
        )
    key(
        "Hem",
        Q(X, -0.027 - 0.121 * step - 0.111 * wind - 0.102 * hit - 0.232 * kneel),
        0.071 * kneel * Z,
    )
    turn = Q(
        Z,
        0.036 * breath
        + 0.121 * step * sin(p)
        + 0.346 * wind
        - 0.225 * strike
        - 0.326 * hit
        + 0.161 * gasp
        + 0.107 * glance,
    ) @ Q(
        X,
        0.021 * breath
        + 0.08 * step
        - 0.104 * wind
        + 0.29 * strike
        - 0.241 * hit
        + 0.139 * gasp
        + 0.344 * kneel
        - 0.106 * celebrate,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.023
            - 0.124 * breath
            - 0.316 * wind
            + 0.241 * strike
            - 0.307 * glance
            - 0.183 * hit
            + 0.139 * nod,
        )
        @ Q(
            X,
            -0.031
            + 0.044 * cos(p * 2)
            - 0.033 * wind
            - 0.174 * strike
            + 0.167 * ripple
            + 0.169 * gasp
            - 0.141 * celebrate
            + 0.269 * nod
            + 0.413 * bow,
        )
        @ Q(Y, 0.025 * sin(p) - 0.084 * glance + 0.142 * wind - 0.137 * gasp),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Veil.{s}",
            Q(
                X,
                0.047 * cos(p + s)
                - 0.103 * step
                + 0.121 * strike
                - 0.164 * hit
                + 0.214 * bow,
            )
            @ Q(Y, -s * (0.059 + 0.029 * breath + 0.181 * wind + 0.117 * hit)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.021 * breath
                    + 0.118 * wind
                    - 0.243 * lift
                    + 0.123 * strike
                    - 0.118 * hit
                    - 0.186 * celebrate,
                    -0.09 * step * cos(p)
                    + 0.052 * wind
                    - 0.209 * strike
                    - 0.054 * celebrate
                    - 0.101 * bow,
                    0.021 * breath
                    + 0.062 * step
                    + 0.276 * wind
                    + 0.134 * lift
                    - 0.163 * strike
                    + 0.147 * hit
                    + 0.307 * celebrate
                    + 0.087 * raiseup
                    - 0.162 * bow,
                )
            )
            rotation = (
                Q(Y, 0.037 * breath + 0.216 * wind - 0.519 * strike + 0.196 * celebrate)
                @ Q(
                    Z,
                    0.143
                    + 0.109 * glance
                    - 0.489 * lift
                    + 0.506 * strike
                    + 0.321 * hit,
                )
                @ Q(X, 0.026 * cos(p) + 0.234 * wind - 0.21 * strike + 0.197 * bow)
            )
        else:
            move = V(
                (
                    0.014 * breath
                    + 0.111 * wind
                    + 0.199 * lift
                    - 0.309 * strike
                    - 0.133 * ripple
                    + 0.113 * hit
                    + 0.134 * celebrate,
                    0.091 * step * cos(p)
                    + 0.061 * wind
                    - 0.35 * strike
                    - 0.036 * celebrate
                    - 0.074 * bow,
                    0.017 * breath
                    + 0.049 * step
                    + 0.159 * wind
                    + 0.337 * lift
                    - 0.266 * strike
                    - 0.179 * ripple
                    + 0.172 * hit
                    + 0.306 * celebrate
                    + 0.127 * raiseup
                    - 0.246 * bow,
                )
            )
            rotation = Q(
                Y, 0.096 * breath + 0.338 * lift - 0.186 * strike - 0.209 * celebrate
            ) @ Q(
                X,
                0.067 * breath
                - 0.416 * wind
                + 0.871 * strike
                + 0.314 * ripple
                + 0.277 * hit
                + 0.326 * bow,
            )
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.671 + Y * 0.237 - Z * 0.767
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key("Hoop")
    key("Bobbin")
    key(
        "Vow",
        Q(Y, 0.063 * breath + 0.31 * wind - 0.357 * strike),
        V(
            (
                0.058 * sin(2 * p) + 0.119 * wind - 0.157 * strike,
                -0.054 * breath
                - 0.107 * lift
                - 0.833 * strike
                - 0.264 * ripple
                - 0.117 * celebrate
                - 0.167 * bow,
                0.029 * breath
                + 0.063 * step
                + 0.314 * wind
                + 0.263 * lift
                + 0.055 * strike
                - 0.228 * ripple
                + 0.44 * celebrate
                + 0.109 * raiseup
                - 0.124 * bow,
            )
        ),
    )


bake(rig, tuple(counts.values()), pose)
