"""Orvis Cole • Arrival clerk. Blender 4.3 -- model.glb."""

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
    "Orvis Cole", bpy.data.armatures.new("Ember Gate")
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
rng = random.Random(726874)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.064, 1.891))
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
    shoulder = V((s * 0.318, 0, 1.656))
    elbow = V((s * 0.523, -0.097, 1.197))
    wrist = V((-0.487, -0.463, 1.527)) if s < 0 else V((0.428, -0.493, 1.271))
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
nib = grip + 0.117 * X + 0.089 * F - 0.091 * Z
joint("Quill", grip, nib, "Hand.-1")
joint("Blot", nib, nib - 0.049 * Z, "Quill")
joint("Folio", book, book + 0.121 * Z, "Hand.1")
seam = book + 0.146 * Z
joint("Leaf", seam, seam + 0.131 * X, "Folio")
for i in range(3):
    q = root + (0.116 + 0.071 * i) * X + (0.382 - 0.028 * i) * F + 0.024 * Z
    joint(f"Mass.{i}", q, q - 0.097 * Z, "Root")
joint(
    "Inkwell",
    root + 0.352 * F - 0.218 * X,
    root + 0.352 * F - 0.218 * X - 0.123 * Z,
    "Root",
)


mesh.sculpt()
panel = mesh.front = paint(
    "Painted damask",
    Path(__file__).resolve().parents[3] / "site/factions/ash_porters/orvis_cole.png",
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


skin = finish("Hands", (0.237, 0.107, 0.069))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.173, 0.106, 0.069))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000672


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


# Adapt the Reed Sisters face loft to the clerk’s full cheeks and deep-set eyes.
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
    f += 3.72 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 3.27 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Ren. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.389, 0.201, 0.132]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 265 + 0.096 * x - 0.013 * z
py = 107 - 0.087 * z - 0.011 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.461 * (albedo - pix[:, :, :3])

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
oval(head - 0.198 * Z, 0.136 * X, 0.143 * Y, 0.189 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (28 + 102 * u),
            -6 + 8 * u + f * (-19 + 36 * v + 4 * v * (1 - u)),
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
            dz = (v - 0.531) * 37 * sin(pi * u) ** 0.74 + 8 * (u - 0.483)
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
        z = 36 + 16 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
rgba[:, :, :3] = np.array([0.31, 0.133, 0.091]) + grad * np.array(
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
ash = finish("Smoked wool", (0.273, 0.257, 0.244))
hemp = finish("Waxed cotton", (0.269, 0.201, 0.147))
cloud = finish("Silver wave", (0.491, 0.457, 0.463))
shadow = finish("Natural umber", (0.134, 0.091, 0.069))
sleet = finish("Silvered roots", (0.337, 0.317, 0.287))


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


frame = finish("Gate brass", (0.324, 0.162, 0.063), 0.731, 0.413)
lens = finish("Worn bezels", (0.563, 0.322, 0.124), 0.849, 0.331)
glass = finish("Bleeding ink", (0.012, 0.006, 0.009), 0.254, 0.101)
nail = finish("Callus", (0.291, 0.113, 0.073), 0.167, 0.327)
wine = finish("Red plume", (0.295, 0.017, 0.006), 0.039, 0.639)
boot = finish("Tanner apron", (0.056, 0.027, 0.014), 0.251, 0.456)
slate = finish("Split slate", (0.039, 0.033, 0.029), 0.323, 0.646)
vein = finish("Quartz", (0.171, 0.154, 0.134), 0.479, 0.549)
leaf = finish("Vellum", (0.527, 0.329, 0.193), 0.008, 0.772)
# A broad mineral visor, recessed for his eyes. Split the stone into
# upper and lower courses joined at the temples with a hinged bronze pin.
for s in sides:
    q = head + V((s * 0.137, -0.012, -0.047))
    oval(q, 0.027 * X, 0.027 * Y, 0.037 * Z, skin, H, 17, 13)
    oval(q + 0.018 * s * X, 0.012 * X, 0.019 * Y, 0.022 * Z, blush, H)
    for i in range(28):
        a = 0.728 + 0.09 * i
        pts = []
        for j in range(22):
            t = j / 21
            v = a + 0.084 * sin(j * 0.81 + i * 0.61)
            c = t * (1.217 + 1.251 * sin(0.716 * a)) + 0.061
            r = 0.143 + 0.017 * sin(j * 0.96 + i * 0.43) + 0.058 * t**2
            p = head + V(
                (
                    s * r * sin(v) * sin(c),
                    0.011 - 0.171 * cos(v) * sin(c) + 0.017 * sin(12 * t + i * 0.6),
                    0.194 * cos(c) - 0.018 * t + 0.018 * sin(14 * t + i * 0.41),
                )
            )
            pts.append(p)
        lock(
            pts,
            0.017,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.467) * 1.74)),
            i % 4 == 1,
            16,
        )
    for i in range(25):
        a = i / 24
        p = head + V((s * 0.129 * a, 0.017, 0.167 - 0.019 * a))
        pts = []
        for j in range(24):
            t = j / 23
            pts.append(
                p
                + V(
                    (
                        s * (0.029 * t + 0.014 * sin(14 * t + i * 0.27)),
                        0.021
                        - 0.167 * t
                        + 0.076 * a * a
                        + 0.013 * cos(17 * t + i * 0.211),
                        0.027 - 0.081 * t + 0.029 * sin(14 * t + i * 0.41),
                    )
                )
            )
        lock(pts, 0.014, H, i % 5 == 0, 21)
    for i in range(14):
        c = i / 14
        tube(
            lambda t: head
            + V(
                (
                    s * (0.014 * cos(17 * t) + 0.087 * t),
                    -0.104 - 0.061 * t + 0.023 * sin(11 * t + c),
                    0.181 - 0.051 * t + 0.028 * sin(14 * t + i * 0.37),
                )
            ),
            lambda t: 0.006 * (1 - 0.917 * t),
            H,
            hemp if i % 3 else hair,
            28,
            5,
        )
    for i in range(74):
        x = rand(3, 169)
        z = -213 + 0.0046 * x * x + rand(-17, 11)
        p = facepos(x * s, z, 1)
        q = head + s * (0.071 + 0.00029 * x) * X + 0.093 * F - 0.186 * Z
        q = q.lerp(p, 0.57) - 0.034 * Z
        arc(
            [
                p,
                p + 0.018 * F - 0.014 * Z,
                p + 0.019 * F - 0.031 * Z + 0.012 * s * X,
                q - 0.014 * Z,
            ],
            lambda t: 0.007 * (1 - 0.916 * t),
            H,
            rng.choice([ash, cloud, hemp, sleet]),
            11,
            5,
        )
    for i in range(27):
        p = facepos(s * (11 + rand(0, 24)), -106 - i, 4)
        q = facepos(s * rand(53, 97), -143 - rand(11, 39), 19)
        arc(
            [p, p + 0.027 * s * X + 0.017 * F, q + 0.009 * F + 0.023 * Z, q],
            lambda t: 0.004 * (1 - 0.943 * t),
            H,
            rng.choice([cloud, hemp, sleet]),
            10,
            4,
        )
    for i in range(7):
        tube(
            lambda t: facepos(s * (38 + 91 * t), -25 - i * 7 - 11 * sin(t * pi), 1.6),
            lambda t: 0.001 * sin(pi * t),
            H,
            fold,
            14,
            4,
        )


def mask(u, z, dr=0):
    v = (u - 0.5) * 2.724
    return head + V(
        (
            (0.169 + dr) * sin(v),
            -(0.213 + dr) * cos(v),
            z + 0.009 * cos(3 * v) - 0.007 * abs(v),
        )
    )


for i in range(2):

    def ridge(u):
        return 0.041 + 0.039 * u if i == 0 else -0.039 - 0.026 * u

    def stone(t, v):
        return mask(v, ridge(t), 0.001 * sin(51 * v + 7 * t)), H, (v, t)

    grid(5, 41, stone, slate, i != 0)
    for j in range(3):
        tube(
            lambda t: mask(t, ridge(j * 0.5), 0.002),
            0.0024,
            H,
            vein if j == 2 else slate,
            37,
            5,
        )
    for j in range(8):
        tube(
            lambda t: mask(0.116 * j + 0.037 * t, ridge(0.117 + 0.736 * t), 0.002),
            0.00091,
            H,
            vein,
            9,
            4,
        )
for s in sides:

    def clasp(t, v):
        return mask(0.5 + s * (0.332 + 0.168 * v), -0.061 + 0.139 * t), H, (t, v)

    grid(6, 13, clasp, slate, s < 0)
    q = mask(0.5 + 0.429 * s, 0, 0.008)
    block(q, 0.013 * X, 0.021 * Y, 0.031 * Z, H, frame)
    post(q - 0.039 * Z, q + 0.039 * Z, 0.011, H, lens)
    for j in sides:
        ring(q + 0.031 * j * Z, 0.013 * X, 0.013 * Y, 0.003, H, lens, 13, 4)
    arc([q, q + 0.089 * Y, q + 0.139 * Y - 0.039 * Z], 0.019, H, boot)
ring(head + 0.091 * Z, 0.143 * X, 0.159 * Y, 0.022, H, boot, 38)
for i in range(13):
    a = (i - 6) * 0.18
    bead(head + 0.168 * sin(a) * X + 0.181 * cos(a) * F + 0.091 * Z, 0.005, H, frame)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.411, 0.328, 0.904),
            (0.413, 0.332, 1.087),
            (0.393, 0.331, 1.279),
            (0.379, 0.327, 1.411),
            (0.381, 0.301, 1.519),
            (0.364, 0.237, 1.608),
            (0.298, 0.192, 1.683),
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
        uv(167 + 31 * sin(tau * v), 414 - 213 * u),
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


# Slashed velvet alternates with striped damask on the padded sleeves.
def velvet(t, v):
    return uv(151 + 39 * cos(tau * v), 214 + 54 * t)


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
        [0.159, 0.177, 0.188, 0.162, 0.121, 0.117, 0.093, 0.092, 0.081],
        lambda t, v: uv(188 + 11 * sin(tau * v), 528 + 184 * t),
    )
    oval(b + 0.073 * F - 0.05 * Z, 0.113 * X, 0.193 * Y, 0.061 * Z, boot, shoe, 18, 13)
    oval(
        b + 0.074 * F - 0.096 * Z, 0.114 * X, 0.204 * Y, 0.015 * Z, slate, shoe, 23, 12
    )
    for j in range(7):
        u = 0.586 + 0.051 * j
        tube(lambda v: leg(u + 0.023 * sin(v * 13), v), 0.017, lw(u), boot, 23)
    for j in range(33):
        a = tau * j / 33
        p = b + 0.091 * cos(a) * X + 0.157 * sin(a) * F + 0.078 * F - 0.031 * Z
        bead(p, rand(0.002, 0.007), shoe, rng.choice([vein, ash, hemp]))
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.148, 0.197, 0.183, 0.148, 0.127, 0.181, 0.149, 0.107, 0.066],
        velvet,
    )
    for i in range(14):
        v = i / 14
        tube(
            lambda t: arm(t * 0.871, v + 0.02 * cos(t * 7)),
            lambda t: 0.012 * (1 - 0.329 * t),
            lambda t: aw(t * 0.871),
            boot if i % 2 else leather,
            19,
            5,
        )

    def cuff(t, v):
        u = 0.823 + 0.077 * t + 0.022 * cos(39 * v) * t
        p = arm(u, v)
        return p, aw(u), uv(117 + 23 * v, 315 + 11 * t)

    grid(9, 34, cuff, linen)
    tube(lambda v: cuff(0.984, v)[0], 0.011, aw(0.906), linen, 32)

    def tails(t, v):
        a = s * (0.348 + 2.822 * v)
        r = 0.392 + 0.171 * t + 0.027 * sin(17 * a + 2 * t)
        p = V(
            (
                r * sin(a),
                0.079 * t - 0.846 * r * cos(a),
                1.291 - 0.531 * t + 0.031 * sin(7 * a) * t,
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(t * 1.13)),
            uv(166 + 29 * v, 407 + 134 * t),
        )

    grid(17, 34, tails, panel, s > 0)
    for j in range(9):
        u = (j + 0.34) / 9
        tube(lambda t: tails(t, u)[0], 0.011, lambda t: tails(t, u)[1], leather, 19, 4)

    # Knotted load ropes step over the shoulder seam.
    def yoke(t):
        return path(
            [
                V((0.304 * s, 0.362, 1.732)),
                V((0.296 * s, 0.151, 1.773)),
                V((0.286 * s, -0.061, 1.804)),
                V((0.31 * s, -0.197, 1.697)),
                V((0.293 * s, -0.28, 1.403)),
                V((0.363 * s, -0.147, 1.236)),
            ],
            t,
        )

    for i in range(3):

        def braid(t):
            a = t * 84 + tau * i / 3
            p = yoke(t)
            d = (yoke(min(t + 0.003, 1)) - yoke(max(t - 0.003, 0))).normalized()
            return p + 0.019 * (cos(a) * X + sin(a) * d.cross(X))

        tube(braid, 0.014, torso, straw if i % 2 else hemp, 112, 6)
    p = yoke(0.651)
    for j in range(4):
        ring(p + 0.009 * j * Z, 0.047 * X, 0.05 * Y, 0.011, torso, hemp, 23)
    arc(
        [
            V((0.211 * s, 0.231, 1.691)),
            V((0.169 * s, -0.135, 1.754)),
            V((0.172 * s, -0.287, 1.632)),
            V((0.177 * s, -0.337, 1.461)),
        ],
        0.029,
        torso,
        boot,
        21,
    )
    p = V((0.178 * s, -0.339, 1.499))
    for i in range(4):
        a = tau * i / 4
        q = p + 0.044 * (cos(a) * X + sin(a) * Z)
        post(p, q, 0.014, torso, frame, 11)
        bead(q, 0.018, torso, frame)
        bead(q + 0.012 * F, 0.007, torso, lens)
    p = head + 0.079 * s * X - 0.157 * Z
    arc(
        [
            p,
            p + 0.123 * s * X - 0.021 * Z,
            p + 0.104 * F - 0.093 * Z,
            p + 0.072 * F - 0.138 * Z,
        ],
        lambda t: 0.048 * (1 - 0.913 * t),
        torso,
        linen,
        26,
        9,
    )


def apron(t, v):
    x = (v - 0.5) * (0.446 + 0.374 * t)
    z = 1.498 - t * 0.877 + 0.032 * cos(6 * v) * t + 0.012 * sin(24 * v) * t
    return (
        V((x, -0.349 - 0.133 * t + 0.426 * x * x + 0.016 * cos(16 * v + 5 * t), z)),
        mix("Chest", "Hem", ease((t - 0.23) * 2.509)),
        uv(219 + 164 * v, 241 + 373 * t),
    )


grid(27, 34, apron, panel, True)
for j in range(3):
    u = 0.121 + j * 0.279
    stitch(
        lambda t: apron(u + 0.144 * t, t)[0] + 0.009 * F,
        apron(u + 0.078, 0.5)[1],
        hemp,
        28,
        0.0021,
    )
for i in range(4):
    p = root + 0.084 * F + (0.037 + i * 0.021) * Z
    ring(p, 0.427 * X - 0.053 * Z, 0.371 * Y, 0.019, waist, boot, 44)
p = root + 0.469 * F + 0.071 * Z
block(p, 0.068 * X, 0.013 * Y, 0.051 * Z, waist, frame)
block(p + 0.017 * F, 0.054 * X, 0.012 * Y, 0.039 * Z, waist, boot)
post(p + 0.072 * X + 0.028 * F, p + 0.028 * F, 0.006, waist, lens)
# Wicker carrier and the loose cool ash.
p = V((0, 0.438, 1.409))
for j in range(19):
    r = 0.314 + 0.008 * j

    def cane(t):
        a = t * tau
        return p + V(
            (
                (r + 0.009 * cos(21 * a + j * pi)) * sin(a),
                (0.21 + 0.005 * j) * cos(a),
                0.043 * j - 0.341 + 0.013 * sin(23 * a),
            )
        )

    tube(cane, 0.024, torso, boot if j % 3 else wood, 76, 6)
for j in range(23):
    a = tau * j / 23
    arc(
        [
            p
            + V(
                (
                    (0.317 + 0.146 * t) * sin(a),
                    (0.214 + 0.088 * t) * cos(a),
                    -0.341 + 0.796 * t,
                )
            )
            for t in (0, 0.36, 0.73, 1)
        ],
        0.017,
        torso,
        straw,
        13,
    )
oval(p + 0.417 * Z, 0.437 * X, 0.284 * Y, 0.116 * Z, vein, torso, 27, 13)
for i in range(73):
    a = rand(0, tau)
    r = rand(0.061, 0.946)
    q = p + V((0.411 * cos(a) * r, 0.274 * sin(a) * r, 0.559 - 0.119 * r * r))
    bead(q, rand(0.013, 0.046), torso, rng.choice([ash, vein, slate]))


w = group("Quill")
tip = grip - 0.273 * X - 0.019 * F + 0.224 * Z
arc([nib, grip, tip + 0.127 * X - 0.026 * Z, tip], 0.007, w, wood, 24)
post(nib, grip + 0.061 * X + 0.038 * F - 0.041 * Z, 0.011, w, frame, 12, 0.002)
for i in range(31):
    u = i / 31
    q = path([grip, tip + 0.127 * X - 0.026 * Z, tip], 0.183 + 0.817 * u)
    for s in sides:
        arc(
            [
                q,
                q + 0.014 * X * s + 0.031 * Z * s,
                q - 0.036 * X + 0.044 * s * Z + 0.017 * F,
            ],
            lambda t: 0.009 * (1 - 0.881 * t) * (0.449 + sin(pi * u)),
            w,
            wine if i % 4 else leather,
            9,
            4,
        )
oval(nib - 0.021 * Z, 0.009 * X, 0.009 * Y, 0.023 * Z, glass, group("Blot"))
w = group("Folio")
for s in sides:
    block(seam + 0.146 * s * X - 0.065 * Z, 0.151 * X, 0.198 * Y, 0.021 * Z, w, boot)
    for i in range(6):

        def page(t, v):
            return (
                seam
                + 0.284 * s * t * X
                + 0.379 * (v - 0.5) * Y
                + (0.039 * sin(t * pi) - 0.008 * i + 0.006 * cos(v * 11 + t)) * Z
            )

        W = group("Leaf") if i == 0 and s > 0 else w
        grid(14, 13, lambda t, v: (page(t, v), W, (t, v)), leaf, s > 0)
        tube(lambda v: page(1, v), 0.003, W, straw, 11, 4)
        for j in [0, 1]:
            tube(lambda t: page(t, j), 0.004, W, hemp, 11, 4)
        if i == 0:
            for j in range(9):
                tube(
                    lambda t: page(0.073 + 0.857 * t, 0.094 + 0.101 * j) + 0.002 * Z,
                    0.0017,
                    W,
                    straw,
                    13,
                    4,
                )
            for j in [0, 1]:
                tube(
                    lambda t: page(0.209 + 0.554 * j, 0.073 + 0.87 * t) + 0.003 * Z,
                    0.002,
                    W,
                    straw,
                    14,
                    4,
                )
    for j in sides:
        q = seam + 0.261 * s * X + 0.179 * j * Y - 0.067 * Z
        block(q, 0.042 * X, 0.024 * Y, 0.024 * Z, w, frame)
post(seam - 0.214 * Y - 0.061 * Z, seam + 0.214 * Y - 0.061 * Z, 0.041, w, leather)
for i in range(3):
    q = root + (0.116 + 0.071 * i) * X + (0.382 - 0.028 * i) * F + 0.024 * Z
    w = group(f"Mass.{i}")
    ring(q, 0.019 * X, 0.028 * Z, 0.005, w, frame, 16)
    post(
        q - 0.021 * Z,
        q - (0.127 - 0.024 * i) * Z,
        0.029 - 0.005 * i,
        w,
        frame,
        17,
        0.033 - 0.004 * i,
    )
    ring(q - 0.042 * Z, 0.029 * X, 0.029 * Y, 0.005, w, lens, 16)
w = group("Inkwell")
p = root + 0.352 * F - 0.218 * X
ring(p, 0.031 * X, 0.039 * Z, 0.007, w, frame, 16)
post(p - 0.037 * Z, p - 0.101 * Z, 0.041, w, lens)
oval(p - 0.124 * Z, 0.077 * X, 0.077 * Y, 0.087 * Z, glass, w, 17, 13)
for j in sides:
    ring(p - (0.124 + 0.041 * j) * Z, 0.07 * X, 0.07 * Y, 0.007, w, frame, 21)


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
mesh.finish("Orvis Cole • Arrival clerk")


counts = dict(Idle=156, Move=53, Attack=138, Hit=38, Victory=197, Yield=115)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 138, b / 138, c / 138, d / 138)

    step = float(name == "Move")
    gaze = mark(2, 17, 23, 39)
    blot = mark(21, 37, 42, 62)
    lift = mark(45, 62, 64, 80)
    slam = mark(62, 79, 81, 111)
    roll = mark(82, 106, 111, 137)
    hit = beat("Hit", 0, 0.248, 0.261, 0.716)
    shake = beat("Hit", 0.274, 0.546, 0.671, 0.986)
    study = beat("Victory", 0.047, 0.199, 0.744, 0.978)
    write = beat("Victory", 0.147, 0.318, 0.457, 0.616)
    see = beat("Victory", 0.417, 0.671, 0.776, 0.968)
    drop = beat("Yield", 0.068, 0.828)
    sigh = beat("Yield", 0.291, 0.979)
    w = sin(p)
    offset = V(
        (
            0.037 * w
            + 0.055 * step * cos(p)
            - 0.057 * gaze
            + 0.079 * lift
            - 0.148 * slam
            + 0.137 * hit
            + 0.071 * study,
            -0.017 * w
            + 0.149 * lift
            - 0.557 * slam
            - 0.174 * roll
            + 0.109 * hit
            + 0.167 * drop,
            -0.031
            - 0.019 * w
            - 0.083 * step
            - 0.035 * step * cos(2 * p)
            - 0.047 * lift
            - 0.166 * slam
            - 0.073 * hit
            - 0.143 * drop,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.202 * cos(phase) * F + 0.118 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.273 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.121 - 0.063 * w - 0.236 * step - 0.153 * slam - 0.224 * drop))
    turn = Q(
        Z,
        0.079 * w
        + 0.143 * step * sin(p)
        - 0.137 * gaze
        + 0.276 * blot
        + 0.509 * lift
        - 0.579 * slam
        + 0.141 * roll
        + 0.336 * hit
        - 0.181 * study
        + 0.206 * see,
    ) @ Q(
        X,
        -0.039
        + 0.051 * w
        + 0.057 * step
        + 0.176 * gaze
        - 0.154 * lift
        + 0.231 * slam
        - 0.219 * hit
        + 0.194 * shake
        + 0.111 * study
        - 0.147 * see
        + 0.472 * drop,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.044
            + 0.156 * cos(p)
            + 0.441 * gaze
            - 0.221 * blot
            - 0.413 * lift
            + 0.478 * slam
            - 0.271 * roll
            - 0.391 * hit
            + 0.413 * study
            - 0.821 * see,
        )
        @ Q(
            X,
            -0.063
            + 0.077 * sin(2 * p)
            + 0.421 * gaze
            - 0.296 * lift
            + 0.111 * slam
            - 0.193 * hit
            + 0.133 * shake
            + 0.338 * study
            - 0.461 * see
            + 0.238 * sigh,
        )
        @ Q(Y, -0.073 + 0.077 * w - 0.151 * blot + 0.196 * hit + 0.216 * see),
    )
    key(
        "Inkwell",
        Q(
            X,
            0.137 * w
            + 0.149 * step
            - 0.139 * lift
            + 0.353 * slam
            - 0.161 * roll
            - 0.217 * hit
            + 0.272 * study
            - 0.247 * see,
        ),
    )
    for i in range(3):
        key(
            f"Mass.{i}",
            Q(
                Y,
                0.124 * sin(p + i)
                + 0.133 * blot
                - 0.197 * lift
                + 0.284 * slam
                - 0.133 * roll
                + 0.314 * hit
                - 0.218 * study
                + 0.237 * see,
            )
            @ Q(
                X,
                0.153 * cos(2 * p + i)
                + 0.341 * lift
                - 0.449 * slam
                + 0.319 * roll
                - 0.329 * hit
                + 0.233 * write,
            ),
        )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.094 * sin(2 * p + s))
            @ Q(
                X,
                0.036 * cos(p + s)
                + 0.247 * gaze
                - 0.127 * slam
                - 0.173 * hit
                + 0.187 * study,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.019
                    + 0.021 * sin(p + s)
                    + 0.111 * step
                    + 0.164 * slam
                    + 0.126 * drop
                ),
            )
            @ Q(X, 0.053 * cos(p + s) + 0.239 * step + 0.198 * slam + 0.194 * drop),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.058 * w
                    - 0.227 * gaze
                    - 0.149 * blot
                    + 0.239 * lift
                    - 0.531 * slam
                    + 0.149 * roll
                    + 0.181 * hit
                    - 0.223 * study
                    + 0.117 * see
                    + 0.148 * drop,
                    -0.097
                    + 0.117 * step * cos(p)
                    - 0.142 * gaze
                    - 0.173 * blot
                    + 0.148 * lift
                    - 0.831 * slam
                    - 0.161 * roll
                    - 0.171 * hit
                    - 0.117 * study
                    - 0.079 * write
                    - 0.049 * drop,
                    0.039
                    + 0.037 * w
                    + 0.134 * gaze
                    + 0.168 * blot
                    + 0.589 * lift
                    + 0.024 * slam
                    + 0.134 * roll
                    + 0.131 * hit
                    + 0.139 * study
                    + 0.047 * write
                    - 0.186 * drop,
                )
            )
            rot = Q(
                Y,
                0.117 * w
                - 0.226 * gaze
                - 0.189 * blot
                + 0.168 * lift
                - 0.461 * slam
                + 0.217 * roll
                + 0.318 * hit
                - 0.179 * study
                - 0.453 * drop,
            ) @ Q(
                X,
                0.514
                + 0.062 * w
                - 0.427 * gaze
                - 0.489 * blot
                - 0.314 * lift
                - 1.889 * slam
                - 0.079 * roll
                - 0.513 * hit
                - 0.539 * study
                + 0.829 * see
                - 0.971 * drop,
            )
        else:
            move = V(
                (
                    0.041 * w
                    + 0.341 * gaze
                    + 0.417 * blot
                    - 0.123 * lift
                    - 0.148 * slam
                    + 0.117 * roll
                    - 0.124 * hit
                    + 0.379 * study
                    + 0.163 * write
                    - 0.264 * see
                    + 0.138 * drop,
                    -0.053
                    - 0.159 * step * cos(p)
                    - 0.193 * gaze
                    - 0.117 * blot
                    - 0.164 * lift
                    + 0.246 * slam
                    - 0.183 * roll
                    - 0.137 * hit
                    - 0.112 * study
                    - 0.087 * write
                    - 0.126 * drop,
                    0.044
                    + 0.037 * w
                    + 0.196 * gaze
                    + 0.081 * blot
                    + 0.121 * lift
                    - 0.187 * slam
                    + 0.134 * roll
                    + 0.149 * hit
                    + 0.104 * study
                    - 0.061 * write
                    + 0.297 * see
                    - 0.346 * drop,
                )
            )
            rot = Q(
                Z,
                0.083 * w
                - 0.127 * gaze
                - 0.313 * blot
                + 0.263 * lift
                - 0.174 * slam
                + 0.229 * roll
                + 0.251 * hit
                - 0.273 * write
                + 0.238 * see,
            ) @ Q(
                X,
                -0.037 * w
                + 0.179 * gaze
                + 0.349 * blot
                - 0.109 * lift
                - 0.338 * slam
                + 0.193 * roll
                + 0.171 * hit
                + 0.288 * write
                - 0.296 * see
                - 0.134 * drop,
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.667 * X + 0.124 * Y - 0.418 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            grip = (
                0.686
                + 0.021 * cos(p + i)
                + 0.019 * i
                + 0.067 * blot
                + 0.119 * lift
                + 0.137 * slam
                + 0.087 * hit
                - 0.109 * study
                + 0.129 * write
                + 0.067 * see
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.836 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.091 + 0.123 * slam - 0.094 * study + 0.171 * write)),
        )
    key("Folio", Q())
    key("Quill", Q())
    key(
        "Blot",
        Q(
            X,
            0.171 * sin(2 * p)
            + 0.387 * lift
            - 0.619 * slam
            + 0.398 * roll
            + 0.463 * hit
            + 0.433 * write
            - 0.398 * see,
        ),
    )
    key(
        "Leaf",
        Q(
            Y,
            -0.031
            - 0.021 * w
            - 0.141 * gaze
            - 0.268 * blot
            - 0.343 * lift
            - 0.071 * slam
            - 1.841 * roll
            - 0.717 * hit
            - 0.118 * study
            - 2.836 * see
            - 0.376 * drop,
        ),
    )


bake(rig, tuple(counts.values()), pose)
