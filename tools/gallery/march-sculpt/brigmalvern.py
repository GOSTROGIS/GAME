"""Brig Malvern • Laundry captain. Blender 4.3 -- model.glb."""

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
    "Brig Malvern", bpy.data.armatures.new("Hollow Abbey")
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
rng = random.Random(41137)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.046, 1.891))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.164, 0, 1.05))
    knee = V((s * 0.221, -0.051, 0.578))
    ankle = V((s * 0.249, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.313, 0, 1.656))
    elbow = V((s * 0.494, -0.013, 1.353))
    wrist = V((-0.479, -0.331, 1.757)) if s < 0 else V((0.331, -0.421, 1.384))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

for s in sides:
    p = arms[s][2]
    joint(f"Cuff.{s}", p, p + 0.068 * Z, f"Forearm.{s}")
    for j in range(4):
        q = p + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * j) * Z
        m = q + 0.052 * F
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", m, m + 0.044 * F, f"Sign.{s}.{j}")
    q = p - 0.039 * s * X - 0.025 * Z
    joint(f"Thumb.{s}", q, q - 0.051 * Z + 0.031 * F, f"Hand.{s}")


def post(a, b, r, w, m, k=13, end=None):
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def at(t, v):
        u, p = profile(
            [(0, 0.001), (0, 0.934), (0.052, 1), (0.94, 1), (1, 0.94), (1, 0.001)], t
        )
        return (
            a.lerp(b, u)
            + p
            * (r if end is None else r + (end - r) * u)
            * (x * cos(v * tau) + y * sin(v * tau)),
            w,
            (t, v),
        )

    grid(5, k, at, m)


def block(q, x, y, z, w, m):
    def edge(t, v):
        l, r = profile(
            [(-1, 0.001), (-1, 0.841), (-0.88, 1), (0.88, 1), (1, 0.841), (1, 0.001)], t
        )
        u = cos(v * tau)
        a = sin(v * tau)
        square = lambda b: (1 if b > 0 else -1) * abs(b) ** 0.291
        return q + l * z + r * (x * square(u) + y * square(a)), w, (v, t)

    grid(5, 8, edge, m, x.cross(y).dot(z) < 0)


grip = arms[-1][2] + 0.043 * F - 0.083 * Z
book = arms[1][2] + 0.043 * F - 0.083 * Z
joint("Paddle", grip, grip - 0.291 * Z, "Hand.-1")
joint("Notices", book, book + 0.174 * Z, "Hand.1")
for i in range(3):
    q = book + (0.017 + 0.006 * i) * F
    joint(f"Notice.{i}", q, q + 0.104 * Z, "Notices")
joint("Echo", head + 0.177 * Y, head + 0.177 * Y + 0.143 * Z, "Chest")
joint("Pearl", root + 0.326 * F + 0.116 * Z, root + 0.326 * F - 0.164 * Z, "Root")
joint(
    "Pegs",
    root + 0.261 * F + 0.179 * X + 0.113 * Z,
    root + 0.268 * F + 0.183 * X - 0.119 * Z,
    "Root",
)


mesh.sculpt()
panel = mesh.front = paint(
    "Malvern patchwork",
    Path(__file__).resolve().parents[3]
    / "site/factions/order_of_the_last_bed/brig_malvern.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.79
shader.inputs["Specular IOR Level"].default_value = 0.206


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


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.132)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Umber iris", (0.041, 0.022, 0.011), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 573, 1 - y / 860)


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


skin = finish("Hands", (0.341, 0.177, 0.126))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.241, 0.071, 0.018))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000613


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 69, -127, 74),
    (-242, 127, -106, 112),
    (-207, 151, -79, 149),
    (-173, 177, -52, 175),
    (-121, 187, -26, 195),
    (-79, 196, -1, 213),
    (-41, 183, 4, 218),
    (0, 196, 17, 239),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the laundry captain’s furrowed brow and full lower face.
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
    f = -22 * g(x - 113, z + 62, 56, 42) + 10 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 46 * g(x, z + 38, 27, 52)
        + 49 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 4 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 2.5 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 1.11 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 4.96 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 5.87 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Brig. Fine pores and liver spots wrap
# around the face, with a narrow warm ridge along the bridge and hooded orbit.
import numpy as np

W, D = 640, 420
a = np.arange(W)[None, :] * tau / W - pi
a -= 0.68 * np.sin(a)
z = np.arange(D)[:, None] * 564 / D - 281
x = np.sin(a) * np.array([section(v)[0] for v in z[:, 0]])[:, None]


def dapple(x0, z0, w, h):
    return np.exp(-((abs(x) - x0) ** 2 / w**2 + (z - z0) ** 2 / h**2)) * np.clip(
        np.cos(a), 0, 1
    )


tone = np.random.default_rng(4092).normal(0.9, 0.041, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.295 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.083
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(314):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.599, 0.441, 0.379]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 294 + 0.117 * x + 0.034 * z
py = 96 - 0.136 * z + 0.031 * x
samp = plate[
    np.clip(sh - 1 - py.astype(int), 0, sh - 1), np.clip(px.astype(int), 0, sw - 1)
]
gate = (
    np.clip((np.cos(a) - 0.33) / 0.38, 0, 1)
    * np.clip((z + 270) / 58, 0, 1)
    * np.clip((177 - z) / 52, 0, 1)
)
gate *= np.clip(
    1
    - 1.52 * dapple(85, 18, 76, 48)
    - 1.62 * dapple(0, -169, 96, 21)
    - 1.55 * dapple(17, -97, 47, 15),
    0,
    1,
)
gate *= np.clip((samp[:, :, 0] - 0.038) * 14, 0, 1)
albedo = np.clip(1.055 * samp ** (1 / 2.2) - 0.055, 0.02, 0.97)
pix[:, :, :3] += gate[:, :, None] * 0.217 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.102
tree = complexion.node_tree
im = bpy.data.images.new("Ren • weathered cheeks", width=W, height=D)
im.pixels.foreach_set(pix.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])


def skull(u, v):
    z = u * 564 - 281
    a = tau * v - pi - 0.68 * sin(tau * v - pi)
    w, y, d = section(z)
    x = w * sin(a)
    return pt(
        x,
        y
        - d * cos(a) * max(0.00001, abs(cos(a))) ** (-0.214)
        + feature(x, z) * ease((cos(a) - 0.18) / 0.58),
        z,
    )


grid(93, 107, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head + 0.028 * Y - 0.198 * Z, 0.085 * X, 0.077 * Y, 0.165 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (28 + 102 * u),
            -6 + 8 * u + f * (-15 + 29 * v + 4 * v * (1 - u)),
            4.1 + 10.6 * f,
        )

    colour = finish("Chestnut " + str(s), (0.138, 0.093, 0.051), rough=0.50)
    colour.use_nodes = True
    layer = colour.node_tree
    eye_image = bpy.data.images.new("Tea iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.483) * 96
            dz = (v - 0.452) * 29 * sin(pi * u) ** 0.74 + 8 * (u - 0.483)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.051, 0.032, 0.024)
                if r < 7.65
                else (
                    (0.125, 0.072, 0.042)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.186 + tint, 0.074 + tint, 0.019 + tint)
                        if r <= 16
                        else (0.591, 0.481, 0.382)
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
    bead(aperture(0.483 - 0.047 * s, 0.731) + F * 0.00047, 0.00239, H, pearl)

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (16 if k else -12) * sin(pi * u), -0.27), v
            ) + 0.00135 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.0012 if k else 0.00042,
            H,
            sable if k else blush,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 31 + 21 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00134 * (1.1 - t),
            H,
            rng.choice([sable, hair, sable]),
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
    for i in [0]:
        tube(
            lambda t: facepos(s * (39 + 82 * t), -12 - i * 11 - 23 * sin(pi * t), 1),
            lambda t: 0.00029 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 27, -99, 2), 0.0042 * X, 0.0014 * F, 0.0019 * Z, fold, H)


def mouth(u, v, k):
    x = 173 * (u - 0.5)
    z = (
        -160
        - 17 * abs(2 * u - 1) ** 2
        + 13 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((9 if k else -13) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((28 if k else -34) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (6.8 + 4.6 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.101, 0.032, 0.019), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.383, 0.167, 0.116]) + grad * np.array(
    [-0.078, -0.093, -0.081]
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
tar = finish("Coal", (0.015, 0.013, 0.014), 0.13, 0.64)
ash = finish("Smoked wool", (0.284, 0.087, 0.023))
hemp = finish("Waxed cotton", (0.284, 0.129, 0.061))
cloud = finish("Silver wave", (0.476, 0.196, 0.067))
shadow = finish("Natural umber", (0.163, 0.043, 0.012))
sleet = finish("Silvered roots", (0.368, 0.141, 0.038))


# A swept crown with a part right of centre. Build each lock as an
# elliptic curl with secondary strands following its whorl.
def base(t, v):
    a = v * tau
    u = t * (0.787 + 1.546 * ease((0.959 - cos(a)) / 0.998))
    return head + V(
        (
            0.117 * sin(a) * sin(u),
            0.017 - 0.14 * cos(a) * sin(u),
            0.158 * cos(u) + 0.003,
        )
    )


grid(
    29,
    70,
    lambda t, v: (base(t, v), H, uv(244 + 8 * sin(tau * v), 54 + 12 * t)),
    shadow,
    True,
)


def lock(pts, r, w, light=False, roll=0):
    def at(t):
        return path(pts, t)

    def strand(t, a):
        radial = X * sin(a + t * roll) + F * cos(a + t * roll)
        return at(t) + radial * r * (0.73 + 0.27 * sin(pi * t)) * (1 - t**5)

    arc(
        pts,
        lambda t: r * (0.67 + 0.33 * sin(pi * t)) * (1 - t**5),
        w,
        rng.choice([cloud, sleet] if light else [shadow, hair]),
        25,
        6,
    )
    for k in range(2):
        ang = tau * k / 2
        tube(
            lambda t: strand(t, ang),
            lambda t: r * 0.16 * (1 - t**3) + 0.00019,
            w,
            rng.choice([sleet, cloud, hemp] if light else [shadow, hair, shadow, ash]),
            19,
            3,
        )


frame = finish("Copper wash", (0.341, 0.149, 0.063), 0.728, 0.326)
lens = finish("Clasp", (0.419, 0.221, 0.137), 0.734, 0.327)
glass = finish("Grief pearl", (0.044, 0.032, 0.061), 0.291, 0.148)
nail = finish("Bleached", (0.393, 0.201, 0.147), 0.079, 0.339)
wine = finish("Madder", (0.148, 0.031, 0.009), 0.039, 0.671)
boot = finish("Line hide", (0.057, 0.029, 0.019), 0.261, 0.559)
oak = finish("Spotted oak", (0.174, 0.081, 0.031), 0.114, 0.637)
leaf = finish("Newsprint", (0.593, 0.442, 0.266), 0.013, 0.739)
glory = finish("Heard names", (0.814, 0.634, 0.474), 0.173, 0.221, 1.971)
# Tonsure cut with a ring of short reddish curls and heavy side whiskers.
for s in sides:
    q = head + V((s * 0.119, -0.012, -0.027))
    oval(q, 0.023 * X, 0.022 * Y, 0.037 * Z, skin, H, 16, 11)
    oval(q + 0.014 * s * X, 0.014 * X, 0.014 * Y, 0.023 * Z, blush, H, 13, 9)
    for i in range(63):
        a = pi * i / 63
        u = 1.011 + 0.071 * cos(3 * a) + rand(-0.111, 0.133)
        q = head + V(
            (
                s * 0.116 * sin(a) * sin(u),
                -0.138 * cos(a) * sin(u) + 0.011,
                0.161 * cos(u),
            )
        )

        def curl(t):
            b = 12 * t + i * 0.31
            radial = cos(a) * F + s * sin(a) * X
            axis = radial.cross(Z)
            return (
                q
                + 0.016 * sin(b) * Z
                + 0.021 * cos(b) * axis
                + 0.033 * t * radial
                + (0.028 - 0.019 * t) * Z
            )

        tube(
            curl,
            lambda t: 0.009 * (1 - 0.871 * t),
            H,
            rng.choice([ash, hemp, hair, sleet]),
            22,
            5,
        )
    for i in range(51):
        a = rand(-0.053, 0.069)
        pts = []
        for j in range(16):
            t = j / 15
            pts.append(
                head
                + V(
                    (
                        s * (0.101 + 0.009 * cos(t * 16 + i) + a * 0.21),
                        -0.041 - 0.084 * t + 0.009 * sin(t * 19 + i) + a * 0.39,
                        0.058 - 0.222 * t - 0.018 * t * sin(i * 0.081),
                    )
                )
            )
        arc(
            pts,
            lambda t: 0.009 * (1 - 0.979 * t * t),
            lambda t: mix("Head", f"Lock.{s}", ease(t)),
            rng.choice([ash, hair, hemp, sleet]),
            23,
            5,
        )
    for j in range(4):
        tube(
            lambda t: facepos(s * (21 + 7 * j + 9 * sin(8 * t)), 37 + 74 * t, 1.39),
            lambda t: 0.00079 * sin(pi * t),
            H,
            fold,
            17,
            4,
        )
        tube(
            lambda t: facepos(s * (44 + 85 * t), -19 - 7 * j - 14 * sin(3 * t), 1.9),
            lambda t: 0.00081 * sin(pi * t),
            H,
            blush,
            17,
            4,
        )
    for j in range(36):
        x = rand(64, 139)
        z = rand(-91, -29)
        oval(facepos(s * x, z, 1.8), 0.001 * X, 0.001 * Y, 0.001 * Z, blush, H, 6, 4)
for j in range(3):
    tube(
        lambda t: facepos(218 * t - 109, 99 + j * 21 + 4 * sin(t * 11), 1.8),
        lambda t: 0.00093 * sin(t * pi),
        H,
        blush,
        23,
        4,
    )
w = group("Echo")
p = head + 0.177 * Y + 0.047 * Z
ring(p, 0.241 * X, 0.239 * Z, 0.003, w, lens, 57, 5)
for i in range(48):
    a = i * tau / 48
    bead(p + 0.241 * cos(a) * X + 0.239 * sin(a) * Z, 0.011, w, glory)
for s in sides:
    for j in range(91):
        x = rand(7, 148)
        z = rand(-240, -194) + 0.0022 * x * x
        if x > section(z)[0] - 0.5:
            continue
        p = facepos(x * s, z, 0.8)
        arc(
            [p, p - 0.004 * Y - 0.004 * Z, p + 0.002 * s * X - 0.006 * Y - 0.012 * Z],
            lambda t: 0.0018 * (1 - 0.97 * t),
            H,
            rng.choice([hair, ash, hemp]),
            7,
            4,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.313, 0.242, 0.904),
            (0.287, 0.231, 1.087),
            (0.276, 0.223, 1.279),
            (0.299, 0.231, 1.411),
            (0.316, 0.218, 1.519),
            (0.306, 0.203, 1.608),
            (0.276, 0.176, 1.683),
            (0.166, 0.137, 1.726),
        ],
        u,
    )
    fold = 0.004 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
    return V(
        (
            (x + fold) * sin(a),
            -(y + fold) * cos(a) - 0.017 - 0.018 * u,
            z + 0.044 * (1 - u) ** 7 * sin(3 * a),
        )
    )


def jw(t):
    return mix("Hem", "Chest", ease((t - 0.19) / 0.33))


grid(
    36,
    76,
    lambda u, v: (
        jerkin(u, tau * v),
        jw(u),
        uv(214 + 8 * sin(tau * v), 271 - 111 * u),
    ),
    panel,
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
            + 0.003 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


for s in sides:
    a, k, b = legs[s]
    shoe = group(f"Foot.{s}")
    shin = group(f"Shin.{s}")
    leg, lw = limb(
        a,
        k,
        b,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.137, 0.151, 0.136, 0.118, 0.097, 0.091, 0.097, 0.079, 0.074],
        lambda t, v: uv(196 + 12 * sin(v * tau), 626 + 171 * t),
    )
    oval(b + 0.079 * F - 0.054 * Z, 0.097 * X, 0.199 * Y, 0.055 * Z, boot, shoe, 19, 13)
    oval(b + 0.077 * F - 0.097 * Z, 0.101 * X, 0.209 * Y, 0.014 * Z, boot, shoe, 22, 12)
    for j in range(7):
        q = b.lerp(k, 0.086 * j + 0.084) + 0.091 * F
        for i in sides:
            post(
                q - 0.057 * X - 0.024 * i * Z,
                q + 0.057 * X + 0.024 * i * Z,
                0.005,
                shin,
                linen,
                6,
            )
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.131, 0.169, 0.144, 0.129, 0.111, 0.107, 0.079, 0.061, 0.051],
        lambda t, v: uv(196 + 11 * sin(tau * v), 161 + 69 * t),
    )
    grid(
        14,
        23,
        lambda t, v: (
            arm(0.556 + 0.444 * t, v)
            + 0.006
            * (
                arm(0.556 + 0.444 * t, v) - path([a, k, b], 0.556 + 0.444 * t)
            ).normalized(),
            aw(0.556 + 0.444 * t),
            (t, v),
        ),
        skin,
    )
    for i in range(5):
        u = 0.427 + i * 0.031
        tube(
            lambda t: arm(u + 0.037 * sin(t * 11 + i), t),
            0.027,
            aw(u),
            linen if i % 2 else leaf,
            27,
        )
    for i in range(72):
        u = rand(0.599, 0.967)
        v = rand(0.016, 0.979)
        bead(
            arm(u, v) + 0.006 * (arm(u, v) - path([a, k, b], u)).normalized(),
            rand(0.002, 0.005),
            aw(u),
            blush,
        )

    def drape(t, v):
        a = s * (1.124 + 2.19 * v)
        r = 0.271 + 0.192 * t + 0.021 * cos(21 * a + 3 * t)
        return (
            V(
                (
                    r * sin(a),
                    0.077 * t - r * cos(a),
                    1.279 - 0.894 * t + 0.024 * t * cos(8 * a),
                )
            ),
            mix("Root", f"Tail.{s}", ease(t)),
            uv(188 + 32 * v, 193 + 211 * t),
        )

    grid(27, 43, drape, panel, s > 0)
    arc(
        [
            V((0.167 * s, 0.184, 1.587)),
            V((0.196 * s, 0.066, 1.759)),
            V((0.214 * s, -0.119, 1.736)),
            V((0.158 * s, -0.216, 1.516)),
        ],
        0.028,
        torso,
        boot,
        22,
    )
    p = V((0.171 * s, -0.214, 1.591))
    ring(p, 0.033 * X, 0.044 * Z, 0.006, torso, lens, 14)
    bead(p - 0.047 * Z, 0.01, torso, frame)
    arc(
        [
            head - 0.169 * Z + 0.081 * s * X,
            head - 0.199 * Z + 0.131 * s * X,
            head - 0.249 * Z + 0.181 * s * X + 0.061 * F,
        ],
        0.042,
        torso,
        linen,
        17,
    )


def apron(t, v):
    x = (v - 0.5) * (0.384 + 0.529 * t)
    z = 1.566 - 1.184 * t + 0.019 * cos(7 * v) * t + 0.009 * sin(31 * v) * t
    p = V((x, -0.271 - 0.231 * t + 1.346 * x * x + 0.013 * cos(29 * v + 6 * t), z))
    return (
        p,
        mix("Chest", "Hem", ease((t - 0.196) * 3.251)),
        uv(198 + 199 * v, 191 + 454 * t),
    )


grid(39, 52, apron, panel, True)
for j in range(5):
    v = 0.079 + j * 0.213
    stitch(
        lambda t: apron(t, v)[0] + 0.003 * F,
        lambda t: apron(t, v)[1],
        linen,
        44,
        0.0016,
    )
for j in range(7):
    u = 0.083 + j * 0.144
    stitch(lambda t: apron(u, t)[0] + 0.003 * F, apron(u, 0.5)[1], hemp, 29, 0.0016)
for i in range(4):
    ring(
        root + 0.071 * F + (0.101 + 0.022 * i) * Z,
        0.343 * X,
        0.307 * Y,
        0.017,
        waist,
        boot,
        39,
    )
p = root + 0.391 * F + 0.131 * Z
block(p, 0.063 * X, 0.013 * Y, 0.047 * Z, waist, frame)
block(p + 0.017 * F, 0.051 * X, 0.009 * Y, 0.036 * Z, waist, boot)
w = group("Pearl")
q = p - 0.167 * Z + 0.013 * F
arc([p - 0.081 * X, q, p + 0.086 * X], 0.004, w, lens, 17)
ring(q, 0.043 * X, 0.043 * Z, 0.005, w, frame, 19)
oval(q, 0.041 * X, 0.041 * Y, 0.041 * Z, glass, w, 16, 11)
w = group("Pegs")
for j in range(6):
    p = root + (0.161 + 0.019 * j) * X + (0.347 - 0.007 * j) * F + 0.096 * Z
    q = p - 0.161 * Z + 0.014 * (j - 3) * X + 0.043 * F
    ring(p, 0.011 * X, 0.019 * Z, 0.004, w, frame, 11, 4)
    for k in sides:
        post(p, q + 0.011 * k * X, 0.007, w, oak, 7, 0.009)
for j in range(3):
    p = root - (0.191 + 0.024 * j) * X + (0.329 - 0.014 * j) * F + 0.076 * Z
    ring(p, 0.029 * X, 0.029 * Z, 0.006, waist, lens, 14)
    post(p - 0.021 * Z, p - 0.139 * Z, 0.008, waist, lens)
    block(p - 0.137 * Z - 0.01 * X, 0.016 * X, 0.009 * Y, 0.016 * Z, waist, lens)


# The handle is continuous through his palm. Build the slats separately
# so light from the yard can pass through the five openings in the paddle.
w = group("Paddle")
post(grip - 1.092 * Z, grip + 0.163 * Z, 0.024, w, oak, 16, 0.031)
post(grip + 0.144 * Z, grip + 0.183 * Z, 0.044, w, oak, 15, 0.039)
q = grip - 1.072 * Z
block(q, 0.104 * X, 0.024 * Y, 0.047 * Z, w, oak)
for j in range(6):
    x = (j - 2.5) * 0.037
    block(q + x * X - 0.191 * Z, 0.011 * X, 0.021 * Y, 0.16 * Z, w, oak)
    for k in range(3):
        a = q + (x + 0.003 * k) * X + 0.022 * F - rand(0.186, 0.267) * Z
        arc([a, a - 0.087 * Z, a - 0.129 * Z - 0.003 * X], 0.0009, w, hemp, 7, 4)
block(q - 0.382 * Z, 0.104 * X, 0.022 * Y, 0.044 * Z, w, oak)
for j in range(18):
    p = q - 0.393 * Z + 0.024 * F + 0.097 * sin(j * 3.27) * X
    arc([p, p - 0.033 * Z], 0.002, w, linen, 4, 4)
for j in range(6):
    p = q + 0.139 * j * Z
    ring(p, 0.026 * X, 0.026 * Y, 0.0018, w, boot, 19)
# Three ragged sheets pivot under the thumb. The uneven lines remain
# intentionally illegible in the game camera.
for j in range(3):
    w = group(f"Notice.{j}")

    def sheet(t, v):
        x = (v - 0.5) * 0.223 - 0.033 * t
        z = (
            t * (0.271 + 0.004 * cos(42 * v))
            - 0.071
            + 0.007 * sin(47 * v) * t
            - 0.006 * j
        )
        return (
            book
            + x * X
            + (0.019 + 0.007 * j + 0.026 * sin(v * 4) + 0.031 * t * t + 0.014 * x * x)
            * F
            + z * Z,
            w,
            (v, t),
        )

    grid(13, 23, sheet, leaf)
    for i in range(9):
        t = 0.266 + 0.061 * i
        tube(
            lambda v: sheet(t, 0.102 + (0.767 - 0.31 * (i == 8)) * v)[0] + 0.002 * F,
            0.0014,
            w,
            straw,
            9,
            4,
        )
    for i in range(13):
        p = sheet(0.986, i / 13)[0]
        arc([p, p + 0.009 * X + rand(0.003, 0.026) * Z], 0.003, w, leaf, 5, 4)


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.063 * Z, 0.059 * X, 0.038 * Y, 0.068 * Z, skin, w, 17, 11)
    oval(q, 0.058 * X, 0.056 * Y, 0.058 * Z, skin, group(f"Forearm.{s}"), 15, 9)
    for i in range(4):
        p = q + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * i) * Z
        m = p + 0.052 * F
        n = m + 0.044 * F
        sign = group(f"Sign.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        arc([p, p + 0.024 * F + 0.014 * s * X, m], 0.0134, sign, skin, 9, 7)
        arc(
            [m, m + 0.021 * F + 0.009 * s * X, n],
            lambda t: 0.0131 - 0.0024 * t,
            tip,
            skin,
            9,
            7,
        )
        bead(m, 0.014, tip, skin)
        bead(n, 0.011, tip, skin)
        oval(
            n - 0.011 * F + 0.011 * s * X,
            0.0016 * X,
            0.008 * F,
            0.007 * Z,
            nail,
            tip,
            9,
            5,
        )
        arc([p, q + 0.052 * s * X - 0.054 * Z, q], 0.014, w, skin)
    thumb = group(f"Thumb.{s}")
    p = q - 0.039 * s * X - 0.025 * Z
    arc(
        [
            p,
            p + 0.039 * F - 0.012 * Z,
            p + 0.082 * F - 0.034 * Z,
            p + 0.091 * F - 0.042 * Z + 0.019 * s * X,
        ],
        lambda t: 0.019 - 0.006 * t,
        thumb,
        skin,
        14,
        8,
    )
    cuff = group(f"Cuff.{s}")
    axis = (arms[s][1] - q).normalized()
    normal = axis.cross(X).normalized()
    side = axis.cross(normal)
    for j in range(3):
        u = q + (0.021 + j * 0.014) * axis
        ring(u, 0.067 * normal, 0.067 * side, 0.009, cuff, linen if j else boot, 25, 6)
    for i in range(6):
        angle = i * 0.4 - 0.7
        p = q + 0.044 * axis + 0.071 * (cos(angle) * normal + sin(angle) * side)
        bead(p, 0.004, cuff, frame)


painting.scale(456, 684)
painting.pack()
mesh.finish("Brig Malvern • Laundry captain")


counts = dict(Idle=169, Move=52, Attack=142, Hit=39, Victory=213, Yield=112)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 142, b / 142, c / 142, d / 142)

    step = float(name == "Move")
    read = mark(1, 22, 26, 46)
    signal = mark(23, 42, 47, 66)
    lift = mark(42, 61, 66, 82)
    strike = mark(62, 82, 85, 111)
    swing = mark(66, 84, 89, 114)
    draw = mark(88, 112, 117, 141)
    hit = beat("Hit", 0, 0.218, 0.259, 0.708)
    shake = beat("Hit", 0.221, 0.511, 0.616, 0.979)
    pray = beat("Victory", 0.041, 0.183, 0.792, 0.954)
    turnpage = beat("Victory", 0.134, 0.303, 0.336, 0.427)
    turnback = beat("Victory", 0.393, 0.531, 0.553, 0.684)
    recite = beat("Victory", 0.566, 0.723, 0.801, 0.964)
    kneel = beat("Yield", 0.071, 0.816)
    praylow = beat("Yield", 0.291, 0.963)
    w = sin(p)
    offset = V(
        (
            0.034 * w
            + 0.047 * step * cos(p)
            + 0.067 * read
            - 0.061 * lift
            + 0.106 * strike
            - 0.142 * hit
            - 0.056 * pray,
            -0.023 * w
            + 0.097 * lift
            - 0.483 * strike
            - 0.104 * draw
            + 0.139 * hit
            + 0.121 * kneel,
            -0.024
            - 0.013 * w
            - 0.074 * step
            - 0.036 * step * cos(2 * p)
            - 0.043 * lift
            - 0.144 * strike
            - 0.069 * hit
            - 0.162 * kneel
            - 0.021 * recite,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.219 * cos(phase) * F + 0.096 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.247 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.091 - 0.043 * w - 0.243 * step - 0.137 * strike - 0.147 * kneel))
    body = Q(
        Z,
        0.054 * w
        + 0.132 * step * sin(p)
        - 0.283 * read
        + 0.144 * signal
        - 0.476 * lift
        + 0.597 * strike
        - 0.177 * draw
        - 0.276 * hit
        - 0.211 * pray
        + 0.167 * recite,
    ) @ Q(
        X,
        0.046
        + 0.031 * w
        + 0.053 * step
        + 0.113 * read
        - 0.193 * lift
        + 0.217 * strike
        - 0.223 * hit
        + 0.147 * shake
        + 0.092 * pray
        - 0.221 * recite
        + 0.449 * kneel,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.213
            - 0.178 * cos(p)
            + 0.429 * read
            - 0.218 * signal
            + 0.257 * lift
            - 0.497 * strike
            + 0.174 * draw
            + 0.399 * hit
            + 0.273 * pray
            - 0.312 * recite,
        )
        @ Q(
            X,
            0.084
            + 0.076 * sin(2 * p)
            + 0.221 * read
            - 0.287 * lift
            - 0.139 * strike
            - 0.223 * hit
            + 0.132 * shake
            + 0.223 * pray
            - 0.481 * recite
            + 0.213 * praylow,
        )
        @ Q(Y, 0.069 + 0.031 * cos(p) + 0.124 * read - 0.137 * turnback + 0.223 * hit),
    )
    key(
        "Echo",
        Q(
            Y,
            0.084 * w
            + 0.171 * read
            - 0.237 * lift
            + 0.316 * strike
            + 0.231 * hit
            - 0.331 * pray
            + 0.417 * recite,
        ),
    )
    key(
        "Pearl",
        Q(
            Y,
            0.153 * w
            + 0.237 * signal
            - 0.191 * lift
            + 0.316 * strike
            - 0.213 * draw
            + 0.263 * hit
            - 0.174 * pray
            + 0.231 * recite,
        ),
    )
    key(
        "Pegs",
        Q(
            X,
            0.136 * cos(2 * p)
            + 0.231 * step
            + 0.373 * lift
            - 0.461 * strike
            + 0.294 * draw
            - 0.224 * hit
            + 0.238 * turnpage
            - 0.161 * turnback,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.063 * sin(2 * p + s))
            @ Q(
                X,
                0.047 * cos(p + s)
                + 0.172 * read
                - 0.136 * strike
                - 0.166 * hit
                + 0.113 * recite,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.021
                    + 0.014 * sin(p + s)
                    + 0.091 * step
                    + 0.153 * strike
                    + 0.116 * kneel
                ),
            )
            @ Q(X, 0.057 * cos(p + s) + 0.194 * step + 0.193 * strike + 0.193 * kneel),
        )
        start = chest + body @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.031 * w
                    - 0.183 * read
                    + 0.187 * signal
                    + 0.131 * lift
                    + 0.217 * strike
                    + 0.117 * draw
                    - 0.163 * hit
                    - 0.187 * pray
                    + 0.046 * turnpage
                    + 0.204 * recite
                    - 0.153 * kneel,
                    -0.073
                    + 0.083 * step * cos(p)
                    - 0.089 * read
                    - 0.224 * signal
                    - 0.191 * lift
                    + 0.218 * strike
                    - 0.137 * draw
                    - 0.168 * hit
                    - 0.157 * pray
                    - 0.067 * turnback
                    - 0.091 * kneel,
                    0.039
                    + 0.034 * w
                    + 0.091 * read
                    + 0.379 * signal
                    + 0.169 * lift
                    - 0.124 * strike
                    + 0.084 * draw
                    + 0.174 * hit
                    + 0.138 * pray
                    + 0.069 * turnback
                    + 0.244 * recite
                    - 0.264 * kneel,
                )
            )
            rot = Q(
                Z,
                0.237
                + 0.059 * w
                + 0.183 * read
                - 0.373 * signal
                - 0.221 * strike
                + 0.391 * hit
                + 0.284 * pray
                - 0.377 * recite,
            ) @ Q(
                X,
                -0.146
                - 0.069 * w
                - 0.013 * read
                + 0.118 * signal
                + 0.349 * strike
                - 0.296 * hit
                + 0.181 * pray
                + 0.296 * turnpage
                - 0.231 * turnback
                + 0.147 * recite
                - 0.521 * kneel,
            )
        else:
            move = V(
                (
                    0.047 * w
                    - 0.059 * read
                    + 0.079 * signal
                    - 0.114 * lift
                    + 0.417 * strike
                    - 0.057 * draw
                    + 0.093 * hit
                    - 0.083 * pray
                    + 0.117 * recite
                    + 0.081 * kneel,
                    -0.068
                    - 0.077 * step * cos(p)
                    - 0.094 * read
                    - 0.164 * signal
                    + 0.188 * lift
                    - 0.541 * strike
                    - 0.087 * draw
                    - 0.116 * hit
                    - 0.119 * pray
                    - 0.079 * recite
                    - 0.094 * kneel,
                    0.046
                    + 0.041 * w
                    + 0.081 * read
                    + 0.124 * signal
                    + 0.291 * lift
                    - 0.217 * strike
                    + 0.227 * draw
                    + 0.129 * hit
                    + 0.079 * pray
                    + 0.181 * recite
                    + 0.143 * kneel,
                )
            )
            rot = Q(
                Z,
                0.067 * w
                - 0.121 * read
                - 0.319 * lift
                + 0.171 * strike
                - 0.209 * draw
                - 0.141 * hit
                + 0.073 * pray,
            ) @ Q(
                X,
                -0.096
                + 0.049 * w
                - 0.073 * read
                - 0.263 * signal
                + 0.419 * lift
                - 1.341 * swing
                - 0.371 * draw
                - 0.421 * hit
                + 0.081 * pray
                - 0.233 * recite
                - 0.281 * kneel,
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.641 * X + 0.087 * Y - 0.471 * Z
        )
        key(f"Arm.{s}", body.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            grip = (
                0.661
                + 0.021 * cos(p + i)
                + 0.022 * i
                + 0.119 * read
                + 0.107 * lift
                + 0.136 * strike
                + 0.091 * hit
                - 0.112 * pray
                + 0.127 * turnpage
                + 0.051 * recite
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.814 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * strike - 0.093 * pray + 0.157 * turnback)),
        )
    key("Paddle", Q())
    key("Notices", Q())
    for i in range(3):
        key(
            f"Notice.{i}",
            Q(
                Y,
                (i - 1)
                * (
                    0.094
                    + 0.037 * sin(2 * p + i)
                    + 0.093 * read
                    + 0.114 * signal
                    + 0.121 * hit
                )
                + 0.476 * turnpage * (i == 2)
                - 0.396 * turnback * (i == 0),
            )
            @ Q(
                X,
                0.049 * cos(3 * p + i)
                + 0.121 * step
                + 0.221 * lift
                - 0.399 * strike
                + 0.149 * draw
                - 0.191 * hit
                - 0.177 * recite,
            ),
        )


bake(rig, tuple(counts.values()), pose)
