"""Pella Lusk • Ash bath keeper. Blender 4.3 -- model.glb."""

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
    "Pella Lusk", bpy.data.armatures.new("Cinderward")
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
rng = random.Random(77382)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.934))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.191, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.253, 0, 1.656))
    elbow = V((s * 0.446, -0.041, 1.336))
    wrist = V((-0.441, -0.337, 1.727)) if s < 0 else V((0.311, -0.389, 1.313))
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
joint("Sieve", grip, grip + 0.251 * Z, "Hand.-1")
joint("Basin", V((0.164, -0.211, 1.196)), V((0.187, -0.311, 0.991)), "Root")
joint(
    "Iris", head + V((-0.061, -0.169, 0.014)), head + V((-0.061, -0.224, 0.014)), "Head"
)
joint("Jaw", head + V((0, -0.036, -0.056)), head + V((0, -0.128, -0.137)), "Head")
joint("Ratchet", arms[-1][0] - 0.101 * Y, arms[-1][0] - 0.171 * Y, "Arm.-1")
joint("Gauge", V((0.251, 0.279, 1.797)), V((0.329, 0.279, 1.821)), "Chest")


mesh.sculpt()
panel = mesh.front = paint(
    "Ash keeper linen",
    Path(__file__).resolve().parents[3] / "site/factions/brass_ward/pella_lusk.png",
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
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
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


skin = finish("Hands", (0.287, 0.143, 0.096))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.143, 0.031, 0.013))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000541


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 48, -123, 74),
    (-242, 92, -99, 112),
    (-207, 123, -73, 149),
    (-173, 136, -39, 175),
    (-121, 143, -16, 195),
    (-79, 166, -2, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the bath keeper’s exhausted angular face.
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
    f = -26 * g(x - 113, z + 62, 56, 42) + 23 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 51 * g(x, z + 38, 27, 52)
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
        f += 4.39 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 5.91 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 5.91 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Pella. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.593, 0.384, 0.314]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 304 + 0.146 * x + 0.014 * z
py = 66 - 0.144 * z + 0.013 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.259 * (albedo - pix[:, :, :3])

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
oval(head - 0.198 * Z, 0.069 * X, 0.081 * Y, 0.161 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (36 + 86 * u),
            -6 + 8 * u + f * (-16 + 27 * v + 4 * v * (1 - u)),
            3.1 + 9.6 * f,
        )

    colour = finish("Chestnut " + str(s), (0.138, 0.093, 0.051), rough=0.50)
    colour.use_nodes = True
    layer = colour.node_tree
    eye_image = bpy.data.images.new("Tea iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.483) * 86
            dz = (v - 0.566) * 24 * sin(pi * u) ** 0.74 + 8 * (u - 0.483)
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
                        (0.226 + tint, 0.139 + tint, 0.098 + tint)
                        if r <= 16
                        else (0.521, 0.433, 0.391)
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
    bead(aperture(0.483 - 0.047 * s, 0.731) + F * 0.00047, 0.00128, H, pearl)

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
        z = 36 + 23 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    x = 144 * (u - 0.5)
    z = (
        -160
        - 16.3 * abs(2 * u - 1) ** 2
        + -1.7 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((21 if k else -27) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.341, 0.142, 0.101]) + grad * np.array(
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
ash = finish("Smoked wool", (0.151, 0.043, 0.013))
hemp = finish("Waxed cotton", (0.232, 0.052, 0.014))
cloud = finish("Silver wave", (0.473, 0.177, 0.044))
shadow = finish("Natural umber", (0.103, 0.022, 0.009))
sleet = finish("Silvered roots", (0.277, 0.081, 0.024))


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


frame = finish("Soot brass", (0.284, 0.126, 0.033), 0.732, 0.296)
lens = finish("Stripped nickel", (0.283, 0.208, 0.146), 0.748, 0.312)
oil = finish("Quenched iron", (0.042, 0.021, 0.013), 0.661, 0.327)
rust = finish("Pitted red", (0.181, 0.039, 0.011), 0.293, 0.617)
nail = finish("White crescents", (0.427, 0.309, 0.271), 0.127, 0.279)
boot = finish("Burnt cords", (0.061, 0.027, 0.021), 0.179, 0.507)
warm = finish("Amber furnace", (0.566, 0.131, 0.004), 0.213, 0.194, 0.539)
cold = finish("Ice eye", (0.138, 0.279, 0.321), 0.323, 0.136, 0.741)


def cog(p, r, w, n=14):
    post(p - 0.008 * F, p + 0.008 * F, r, w, frame, 24)
    ring(p + 0.011 * F, 0.873 * r * X, 0.873 * r * Z, 0.07 * r, w, lens, 26, 4)
    for j in range(n):
        a = tau * j / n
        d = X * cos(a) + Z * sin(a)
        block(p + r * d, 0.153 * r * d, 0.012 * Y, 0.102 * r * d.cross(Y), w, frame)
        if j % 2 == 0:
            bead(p + 0.596 * r * d + 0.006 * F, 0.153 * r, w, oil)
    post(p, p + 0.023 * F, r * 0.251, w, lens, 12)


# The bent bronze frame has unequal rims; the left iris searches
# over the enamel. The right lens has gone cloudy.
for s in sides:
    p = head + 0.064 * s * X + 0.127 * F + 0.014 * Z
    r = 0.081 if s < 0 else 0.053
    post(p - 0.066 * F, p + 0.008 * F, r, H, oil, 31, r * 0.973)
    oval(
        p, r * 0.86 * X, r * 0.516 * Y, r * 0.86 * Z, warm if s < 0 else cold, H, 32, 16
    )
    ring(p + 0.011 * F, 0.916 * r * X, 0.916 * r * Z, 0.009, H, frame, 36, 7)
    ring(p + 0.021 * F, 0.816 * r * X, 0.816 * r * Z, 0.004, H, lens, 36, 5)
    for i in range(12):
        a = tau * i / 12
        bead(p + 0.973 * r * (X * cos(a) + Z * sin(a)) + 0.018 * F, 0.005, H, lens)
    if s < 0:
        ring(p + 0.038 * F, 0.033 * X, 0.033 * Z, 0.003, H, frame, 22)
        oval(p + 0.042 * F, 0.014 * X, 0.004 * Y, 0.029 * Z, oil, group("Iris"), 17, 9)
        bead(p + 0.042 * F + 0.014 * Z - 0.021 * X, 0.006, H, pearl)
    else:
        bead(p + 0.027 * F + 0.009 * Z - 0.013 * X, 0.004, H, pearl)
    q = head + 0.092 * s * X - 0.031 * Z
    oval(q, 0.024 * X, 0.022 * Y, 0.039 * Z, skin, H, 19, 11)
    arc(
        [p + s * 0.811 * r * X, q + 0.016 * s * X + 0.023 * Z, q - 0.031 * Z],
        0.012,
        H,
        oil,
        12,
    )
    for j in range(3):
        q = facepos(s * (21 + j * 41), 101, 2)
        tube(
            lambda t: facepos(s * (19 + 41 * j + 11 * cos(4 * t + j)), 64 + 93 * t, 2),
            0.0024,
            H,
            fold,
            17,
            5,
        )
        for k in range(4):
            x = 19 + 41 * j + 11 * cos(k + j)
            z = 77 + k * 19
            post(
                facepos(s * x - 7, z + 4, 3),
                facepos(s * x + 7, z - 5, 3),
                0.0014,
                H,
                oil,
                5,
            )
    w = group("Jaw")
    q = head + 0.091 * s * X + 0.069 * F - 0.052 * Z
    arc(
        [
            q,
            q - 0.049 * Z + 0.011 * F,
            head + 0.063 * s * X + 0.104 * F - 0.129 * Z,
            head + 0.117 * F - 0.147 * Z,
        ],
        0.012,
        w,
        frame,
        22,
    )
    bead(q, 0.012, w, lens)
    bead(q - 0.052 * Z + 0.012 * F, 0.014, w, lens)
    for i in range(21):
        a = i * 0.157
        q = head + V((0.104 * s * sin(a), -0.109 * cos(a), 0.084 + 0.017 * cos(3 * a)))
        arc(
            [
                q,
                q + 0.013 * Z + 0.016 * s * X,
                q + 0.021 * Z + 0.024 * Y,
                q + 0.022 * Y - 0.017 * Z,
                q - 0.011 * Y - 0.026 * Z,
            ],
            0.013,
            H,
            rng.choice([hair, hemp, sleet, ash]),
            16,
            6,
        )
    for i in range(11):
        q = head + s * 0.103 * X + 0.033 * Y + 0.096 * Z
        arc(
            [
                q,
                q + 0.011 * s * X + 0.014 * F,
                q + 0.073 * s * X + 0.018 * Y - 0.086 * Z,
                q + 0.051 * s * X + 0.079 * Y - 0.107 * Z,
                q + 0.091 * s * X + 0.033 * Y - rand(0.136, 0.24) * Z,
            ],
            lambda t: 0.003 * (1 - t * t),
            lambda t: mix("Head", f"Lock.{s}", ease(t)),
            rng.choice([hair, hemp, ash]),
            17,
            4,
        )
cog(head + 0.123 * F - 0.138 * Z, 0.023, group("Jaw"), 9)
post(
    head + 0.137 * F + 0.033 * Z - 0.026 * X,
    head + 0.137 * F + 0.033 * Z + 0.027 * X,
    0.007,
    H,
    frame,
    9,
)
# Tight braid woven along the crown; the hairs catch on the goggle rims.
for j in range(7):

    def crown(t):
        a = t * tau
        b = a * 17 + j * tau / 7
        return head + V(
            (
                (0.107 + 0.013 * cos(b)) * sin(a),
                -(0.129 + 0.012 * cos(b)) * cos(a),
                0.073 + 0.015 * sin(b) + 0.021 * cos(3 * a),
            )
        )

    tube(crown, 0.011, H, rng.choice([hair, hemp, ash]), 113, 5)
for s in sides:
    for j in range(23):
        a = j * 0.137
        u = s * X * sin(a) - Y * cos(a)
        q = head + 0.086 * Y + 0.088 * Z
        p = head + 0.111 * u + 0.073 * Z
        arc(
            [
                p,
                p + 0.019 * u + 0.034 * Z,
                q + 0.076 * u + 0.079 * Z,
                q + 0.099 * Y + 0.057 * Z,
                q + 0.083 * Y,
            ],
            lambda t: 0.016 * (1 - 0.416 * t),
            H,
            rng.choice([hair, hemp, sleet, ash]),
            19,
            6,
        )
    for i in range(28):
        q = head + 0.103 * s * X + 0.102 * Z + 0.021 * Y
        h = rand(0.111, 0.209)
        d = rand(0.013, 0.081)
        arc(
            [
                q,
                q + 0.016 * s * X + 0.056 * F,
                q + 0.061 * s * X - 0.041 * Z,
                q + d * s * X - 0.073 * Z + 0.027 * F,
                q + 0.021 * s * X - h * Z - 0.036 * Y,
            ],
            lambda t: 0.002 * (1 - 0.97 * t * t),
            lambda t: mix("Head", f"Lock.{s}", ease(t)),
            rng.choice([hair, ash, sleet]),
            17,
            4,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.247, 0.181, 0.904),
            (0.208, 0.157, 1.087),
            (0.158, 0.128, 1.279),
            (0.179, 0.144, 1.411),
            (0.238, 0.184, 1.519),
            (0.251, 0.146, 1.608),
            (0.172, 0.101, 1.683),
            (0.071, 0.068, 1.726),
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
        uv(299 + 16 * sin(tau * v), 261 - 79 * u),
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


# Left leg prosthesis and right piston arm share no geometry.
for s in sides:
    a, k, b = legs[s]
    shoe = group(f"Foot.{s}")
    shin = group(f"Shin.{s}")
    thigh = group(f"Thigh.{s}")
    if s < 0:
        leg, lw = limb(
            a,
            k,
            b,
            f"Thigh.{s}",
            f"Shin.{s}",
            [0.123, 0.121, 0.109, 0.094, 0.076, 0.071, 0.064, 0.049, 0.044],
            lambda t, v: uv(198 + 11 * sin(tau * v), 512 + 186 * t),
        )
        oval(
            b + 0.072 * F - 0.057 * Z,
            0.074 * X,
            0.167 * Y,
            0.053 * Z,
            boot,
            shoe,
            21,
            13,
        )
        oval(
            b + 0.082 * F - 0.095 * Z,
            0.079 * X,
            0.182 * Y,
            0.016 * Z,
            oil,
            shoe,
            21,
            12,
        )
        post(b - 0.041 * Z, k - 0.013 * Z, 0.061, shin, boot, 24, 0.089)
        for j in range(9):
            p = b.lerp(k, 0.116 + 0.089 * j) + (0.071 + 0.002 * j) * F
            for i in sides:
                post(
                    p - 0.036 * X + i * 0.023 * Z,
                    p + 0.036 * X - i * 0.023 * Z,
                    0.004,
                    shin,
                    linen,
                    6,
                )
    else:
        post(a, k, 0.111, thigh, boot, 16, 0.061)
        for i in range(5):
            p = k.lerp(a, 0.051 + 0.043 * i)
            ring(p, 0.073 * X, 0.072 * Y, 0.011, thigh, frame, 19)
        post(k, b, 0.041, shin, frame, 19, 0.017)
        for j in sides:
            p = k + j * 0.049 * X + 0.021 * Y
            q = b + j * 0.032 * X + 0.043 * Y
            post(p, p.lerp(q, 0.619), 0.012, shin, oil, 11)
            post(p.lerp(q, 0.601), q, 0.007, shin, lens, 11)
        post(k - 0.074 * X, k + 0.074 * X, 0.061, shin, frame, 21)
        post(b - 0.054 * X, b + 0.054 * X, 0.032, shoe, oil, 17)
        for j in range(4):
            p = b.lerp(k, 0.073 + j * 0.051)
            ring(p, 0.039 * X, 0.036 * Y, 0.009, shin, frame, 19)
        for v in [0.793, -0.793, 0, pi]:
            d = cos(v) * F + sin(v) * X
            u = b + 0.089 * d - 0.047 * Z
            p = b + 0.162 * d - 0.059 * Z
            post(b, u, 0.037, shoe, frame, 13, 0.021)
            post(u, p, 0.027, shoe, lens, 11, 0.021)
            arc(
                [p, p + 0.034 * d - 0.012 * Z, p + 0.057 * d - 0.0519 * Z],
                lambda t: 0.023 * (1 - 0.999 * t * t),
                shoe,
                oil,
                14,
                8,
            )
            bead(u, 0.023, shoe, frame)
    a, k, b = arms[s]
    arm = group(f"Arm.{s}")
    wrist = group(f"Forearm.{s}")
    if s > 0:
        sleeve, aw = limb(
            a,
            k,
            b,
            f"Arm.{s}",
            f"Forearm.{s}",
            [0.111, 0.139, 0.121, 0.142, 0.119, 0.106, 0.076, 0.063, 0.051],
            lambda t, v: uv(389 + 11 * sin(tau * v), 159 + 102 * t),
        )
        for j in range(3):
            tube(
                lambda t: sleeve(0.561 + 0.027 * j + 0.021 * sin(23 * t), t),
                0.023,
                aw(0.591),
                linen,
                27,
            )
        grid(
            19,
            23,
            lambda t, v: (
                sleeve(0.631 + 0.369 * t, v)
                + 0.007
                * (
                    sleeve(0.631 + 0.369 * t, v) - path([a, k, b], 0.631 + 0.369 * t)
                ).normalized(),
                aw(0.631 + 0.369 * t),
                (t, v),
            ),
            skin,
        )
    else:
        post(a, k, 0.091, arm, oil, 17, 0.044)
        post(k, b, 0.064, wrist, oil, 17, 0.034)
        post(k - 0.077 * X, k + 0.077 * X, 0.061, wrist, frame, 19)
        cog(a + 0.129 * F, 0.064, group("Ratchet"))
        for p, q, w in [(a, k, arm), (k, b, wrist)]:
            d = (q - p).normalized()
            u = d.cross(X).normalized()
            v = d.cross(u)
            for j in range(6):
                t = tau * j / 6
                r = u * cos(t) + v * sin(t)
                left = p.lerp(q, 0.123) + 0.073 * r
                right = p.lerp(q, 0.951) + 0.046 * r
                post(
                    left,
                    left.lerp(right, 0.567),
                    0.019,
                    w,
                    frame if j % 2 else rust,
                    11,
                )
                post(left.lerp(right, 0.51), right, 0.011, w, lens, 12)
            for j in range(4):
                r = 0.091 - j * 0.011
                ring(p.lerp(q, 0.216 + j * 0.156), r * u, r * v, 0.011, w, frame, 21)
            arc(
                [
                    p - 0.071 * X,
                    p.lerp(q, 0.39) - 0.127 * X + 0.044 * Y,
                    q - 0.074 * X,
                    q,
                ],
                0.014,
                w,
                oil,
                21,
            )
    oval(a, 0.136 * X, 0.139 * Y, 0.121 * Z, rust, arm, 19, 14)
    for j in range(13):
        p = a + 0.133 * cos(j * 0.251) * X + 0.101 * sin(j * 0.251) * Z + 0.056 * F
        bead(p, 0.012, arm, lens)
    for j in range(3):
        tube(
            lambda t: a
            + V((s * (j - 0.31) * 0.064, -0.142 * cos(pi * t), 0.143 * sin(pi * t))),
            0.019,
            arm,
            frame if j == 1 else oil,
            27,
        )

    def coat(t, v):
        angle = s * (0.766 + 2.536 * v)
        r = (
            0.228
            + 0.242 * t
            + 0.021 * cos(16 * angle + 3 * t)
            + 0.023 * sin(27 * angle - 7 * t)
        )
        p = V(
            (
                r * sin(angle),
                0.086 * t - r * cos(angle),
                1.171
                - 0.778 * t
                - 0.069 * v * t
                + 0.039 * cos(v * 17) * t
                + 0.029 * t * sin(v * 51),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(1.213 * t)),
            uv(173 + 28 * v, 326 + 236 * t),
        )

    grid(35, 49, coat, panel, s > 0)
    for j in range(43):
        p, w, _ = coat(1, j / 43)
        arc(
            [p, p + 0.024 * Y - 0.027 * Z, p + 0.019 * Y - rand(0.029, 0.061) * Z],
            0.0023,
            w,
            straw,
            6,
            4,
        )
    arc(
        [
            a + 0.098 * Y,
            a + 0.096 * Z,
            a + 0.076 * Z + 0.093 * F,
            V((s * 0.109, -0.196, 1.539)),
        ],
        0.026,
        torso,
        boot,
        23,
    )


def apron(t, v):
    x = (v - 0.5) * (0.453 + 0.291 * t)
    p = V(
        (
            x,
            -0.218 - 0.173 * t + 1.238 * x * x + 0.011 * cos(31 * v + t * 3),
            1.161
            - 0.638 * t
            + 0.037 * t * sin(v * 18)
            + 0.071 * t * cos(7 * v)
            + 0.023 * t * sin(v * 39),
        )
    )
    return p, mix("Root", "Hem", ease(t)), uv(209 + 149 * v, 316 + 219 * t)


grid(28, 51, apron, panel, True)
for j in range(37):
    q, w, _ = apron(1, j / 37)
    arc(
        [q, q - 0.017 * F - 0.029 * Z, q + 0.021 * X - rand(0.036, 0.087) * Z],
        0.003,
        w,
        linen,
        6,
    )
for j in range(4):
    ring(
        root + 0.026 * F + (0.097 + j * 0.017) * Z,
        0.212 * X,
        0.192 * Y,
        0.015,
        waist,
        boot,
        33,
    )
for j in range(8):
    p = jerkin(0.321 + j * 0.064, 0, 0.016)
    for s in sides:
        post(
            p - 0.069 * X - 0.021 * s * Z,
            p + 0.069 * X + 0.021 * s * Z,
            0.004,
            torso,
            floss,
            6,
        )
# Offset each row of lace to sit on the cloth rather than behind it.
for i in range(5):
    p = head - (0.189 + 0.011 * i) * Z
    ring(
        p,
        (0.126 + 0.011 * i) * X,
        (0.119 + 0.009 * i) * Y + 0.057 * Z,
        0.011,
        torso,
        linen,
        26,
    )


# Six distinct pressed seals are registered into a tilted pan. Each
# impression uses its own position in the original ash painting.
w = group("Basin")
p = V((0.186, -0.367, 1.007))
up = (0.617 * F + 0.787 * Z).normalized()
side = up.cross(X)


def pan(t, v):
    r, h = profile(
        [
            (0.001, -0.118),
            (0.106, -0.087),
            (0.172, -0.044),
            (0.196, 0.034),
            (0.199, 0.039),
            (0.188, 0.031),
            (0.171, 0),
        ],
        t,
    )
    return p + h * up + r * (X * cos(tau * v) + side * sin(tau * v)), w, (t, v)


grid(14, 43, pan, frame)
ring(p + 0.037 * up, 0.198 * X, 0.198 * side, 0.007, w, lens, 43)


def ashpan(t, v):
    u = t * cos(tau * v)
    h = t * sin(tau * v)
    return (
        p + 0.179 * (X * u + side * h) + 0.003 * cos(23 * u) * sin(31 * h) * up,
        w,
        uv(369 + 82 * u, 378 - 45 * h),
    )


grid(32, 61, ashpan, panel)
for i in range(6):
    q = p + 0.084 * (i % 3 - 1) * X + 0.043 * (1 - 2 * (i // 3)) * side + 0.002 * up
    ring(q, 0.034 * X, 0.034 * side, 0.002, w, fold, 21, 4)
for j in sides:
    q = p + 0.174 * j * X
    arc(
        [q, q + 0.153 * Y + 0.067 * Z, V((j * 0.162, -0.167, 1.186))],
        0.019,
        w,
        boot,
        19,
    )
    ring(q, 0.023 * X, 0.033 * Z, 0.006, w, frame)
# The mesh of the sieve is open and bounded by a tarnished hoop.
w = group("Sieve")
post(grip - 1.426 * Z, grip + 0.171 * Z, 0.023, w, wood, 17, 0.021)
for j in range(11):
    ring(grip + (0.127 - 0.143 * j) * Z, 0.025 * X, 0.025 * Y, 0.006, w, frame, 13, 5)
p = grip + 0.306 * Z
side = (Z - 0.211 * F).normalized()
for j in sides:
    ring(p + 0.017 * j * F, 0.179 * X, 0.178 * side, 0.012, w, frame, 37, 7)
for j in range(-11, 12):
    t = j / 12
    h = 0.177 * sqrt(1 - t * t)
    for a, b in [(side, X), (X, side)]:
        q = p + 0.177 * t * a
        post(q - h * b, q + h * b, 0.0018, w, oil, 4)
for i in range(13):
    u = tau * i / 13
    q = p + 0.179 * (X * cos(u) + side * sin(u))
    post(q - 0.027 * F, q + 0.027 * F, 0.006, w, lens, 7)
# Furnace, valves and a visible moving pressure needle.
q = V((0.137, 0.288, 1.424))
post(q, q + 0.363 * Z, 0.164, torso, oil, 29)
oval(q + 0.361 * Z, 0.164 * X, 0.164 * Y, 0.089 * Z, rust, torso, 25, 11)
for j in range(7):
    ring(q + (0.021 + j * 0.059) * Z, 0.166 * X, 0.166 * Y, 0.009, torso, frame, 26)
for j in range(23):
    u = tau * j / 23
    d = cos(u) * X + sin(u) * Y
    p = q + 0.164 * d
    post(p + 0.149 * Z, p + 0.194 * Z, 0.011, torso, warm, 8)
    bead(p + 0.302 * Z, 0.008, torso, lens)
for j in sides:
    p = q + 0.071 * j * X + 0.411 * Z
    arc(
        [p, p + 0.136 * Z, p + 0.177 * Z + 0.027 * Y, p + 0.187 * Z + 0.094 * Y],
        0.027,
        torso,
        oil,
        21,
        9,
    )
    for i in range(4):
        ring(p + 0.041 * i * Z, 0.029 * X, 0.029 * Y, 0.006, torso, frame, 17)
p = V((0.251, 0.279, 1.797))
post(p - 0.037 * X, p + 0.032 * X, 0.047, torso, frame, 16)
post(p + 0.031 * X, p + 0.036 * X, 0.041, torso, linen, 16)
post(p + 0.038 * X, p + 0.038 * X + 0.027 * Z, 0.004, group("Gauge"), oil, 7)


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    hand = frame if s < 0 else skin
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.063 * Z, 0.059 * X, 0.038 * Y, 0.068 * Z, hand, w, 17, 11)
    oval(q, 0.058 * X, 0.056 * Y, 0.058 * Z, hand, group(f"Forearm.{s}"), 15, 9)
    for i in range(4):
        p = q + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * i) * Z
        m = p + 0.052 * F
        n = m + 0.044 * F
        sign = group(f"Sign.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        arc([p, p + 0.024 * F + 0.014 * s * X, m], 0.0134, sign, hand, 9, 7)
        arc(
            [m, m + 0.021 * F + 0.009 * s * X, n],
            lambda t: 0.0131 - 0.0024 * t,
            tip,
            hand,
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
        hand,
        14,
        8,
    )
    oval(
        p + 0.084 * F - 0.041 * Z + 0.007 * s * X,
        0.013 * X,
        0.004 * Y,
        0.012 * Z,
        nail,
        thumb,
        15,
        9,
    )
    # A brass knuckle is built of two facets, while every pale nail
    # keeps a crescent of coal at its tip.
    for i in range(4):
        p = q + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * i) * Z
        m = p + 0.052 * F
        n = m + 0.044 * F
        if s < 0:
            block(
                p + 0.023 * F,
                0.018 * X,
                0.027 * Y,
                0.014 * Z,
                group(f"Sign.{s}.{i}"),
                oil,
            )
            block(
                m + 0.021 * F,
                0.014 * X,
                0.021 * Y,
                0.012 * Z,
                group(f"Tip.{s}.{i}"),
                frame,
            )
            bead(p - 0.019 * X, 0.008, group(f"Sign.{s}.{i}"), lens)
        else:
            tube(
                lambda t: n
                + 0.0131 * X
                - (0.007 - 0.003 * sin(pi * t)) * F
                + 0.014 * (t - 0.5) * Z,
                0.0021,
                group(f"Tip.{s}.{i}"),
                sable,
                9,
                4,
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
mesh.finish("Pella Lusk • Ash bath keeper")


counts = dict(Idle=162, Move=62, Attack=132, Hit=38, Victory=195, Yield=122)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 132, b / 132, c / 132, d / 132)

    step = float(name == "Move")
    turn = mark(1, 16, 19, 35)
    shakepan = mark(13, 34, 39, 54)
    lift = mark(34, 54, 58, 75)
    drive = mark(54, 75, 80, 103)
    swing = mark(63, 76, 79, 107)
    draw = mark(83, 105, 111, 131)
    hit = beat("Hit", 0, 0.187, 0.223, 0.566)
    shake = beat("Hit", 0.126, 0.389, 0.566, 0.932)
    inspect = beat("Victory", 0.093, 0.291, 0.766, 0.927)
    sift = beat("Victory", 0.153, 0.361, 0.396, 0.571)
    count = beat("Victory", 0.354, 0.537, 0.587, 0.737)
    dismiss = beat("Victory", 0.566, 0.776, 0.856, 0.993)
    bow = beat("Yield", 0.017, 0.719)
    wait = beat("Yield", 0.364, 0.949)
    w = sin(p)
    offset = V(
        (
            0.026 * w
            + 0.047 * step * cos(p)
            + 0.059 * turn
            - 0.097 * lift
            + 0.104 * drive
            - 0.091 * hit
            + 0.079 * count,
            -0.019 * w
            + 0.083 * lift
            - 0.388 * drive
            - 0.092 * draw
            + 0.104 * hit
            + 0.099 * bow,
            -0.024
            - 0.014 * w
            - 0.071 * step
            - 0.034 * step * cos(2 * p)
            - 0.027 * lift
            - 0.107 * drive
            - 0.089 * hit
            - 0.129 * bow
            - 0.052 * dismiss,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (
            0.214 * cos(phase) * F + (0.093 + 0.021 * s) * max(0, sin(phase)) ** 2 * Z
        )
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.291 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.077 - 0.051 * w - 0.206 * step - 0.107 * drive - 0.121 * bow))
    body = Q(
        Z,
        0.073 * w
        + 0.139 * step * sin(p)
        - 0.344 * turn
        - 0.297 * shakepan
        - 0.324 * lift
        + 0.617 * drive
        - 0.069 * draw
        - 0.216 * hit
        + 0.139 * inspect
        - 0.237 * count,
    ) @ Q(
        X,
        0.041
        + 0.027 * w
        + 0.084 * step
        + 0.043 * turn
        - 0.089 * lift
        + 0.221 * drive
        - 0.216 * hit
        + 0.213 * shake
        - 0.187 * inspect
        + 0.261 * dismiss
        + 0.342 * bow,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.236
            - 0.218 * cos(p)
            + 0.217 * turn
            + 0.247 * shakepan
            + 0.311 * lift
            - 0.671 * drive
            + 0.167 * draw
            + 0.471 * hit
            + 0.331 * inspect
            - 0.592 * sift
            - 0.234 * dismiss,
        )
        @ Q(
            X,
            0.037
            + 0.079 * sin(2 * p)
            + 0.411 * turn
            + 0.144 * shakepan
            - 0.142 * drive
            - 0.271 * hit
            + 0.207 * shake
            - 0.198 * sift
            + 0.147 * count
            + 0.391 * dismiss
            + 0.233 * wait,
        )
        @ Q(Y, 0.084 + 0.033 * cos(p) + 0.161 * turn - 0.091 * count + 0.246 * hit),
    )
    key(
        "Basin",
        Q(
            X,
            -0.081
            + 0.084 * w
            + 0.169 * turn
            - 0.171 * lift
            + 0.214 * drive
            + 0.198 * shake
            + 0.211 * dismiss
            + 0.248 * wait,
        ),
    )
    key(
        "Gauge",
        Q(
            Y,
            0.113 * sin(3 * p)
            + 0.143 * turn
            - 0.191 * lift
            + 0.381 * drive
            - 0.141 * draw
            + 0.323 * hit
            - 0.268 * sift
            + 0.189 * count,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.081 * sin(2 * p + s))
            @ Q(
                X,
                0.067 * cos(p + s)
                + 0.169 * turn
                - 0.121 * drive
                - 0.191 * hit
                + 0.117 * count,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.035
                    + 0.031 * sin(p + s)
                    + 0.077 * step
                    + 0.186 * drive
                    + 0.091 * bow
                ),
            )
            @ Q(X, 0.073 * cos(p + s) + 0.151 * step + 0.212 * drive + 0.153 * bow),
        )
        start = chest + body @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.029 * w
                    - 0.081 * turn
                    + 0.193 * shakepan
                    + 0.129 * lift
                    + 0.181 * drive
                    + 0.037 * draw
                    - 0.111 * hit
                    + 0.063 * inspect
                    - 0.163 * count
                    - 0.073 * bow,
                    -0.113
                    + 0.051 * step * cos(p)
                    - 0.049 * turn
                    + 0.043 * shakepan
                    + 0.121 * drive
                    - 0.088 * draw
                    - 0.132 * hit
                    - 0.104 * inspect
                    - 0.257 * count
                    - 0.131 * bow,
                    -0.021
                    + 0.014 * w
                    + 0.047 * turn
                    + 0.212 * shakepan
                    + 0.041 * lift
                    - 0.104 * drive
                    + 0.037 * draw
                    + 0.066 * hit
                    + 0.112 * inspect
                    + 0.047 * count
                    - 0.134 * dismiss
                    - 0.214 * bow,
                )
            )
            rot = Q(
                Z,
                -0.067
                + 0.077 * w
                + 0.116 * turn
                + 0.331 * shakepan
                - 0.097 * drive
                + 0.214 * hit
                - 0.329 * count,
            ) @ Q(X, -0.19 - 0.049 * w - 0.219 * turn + 0.361 * drive - 0.423 * count)
        else:
            move = V(
                (
                    0.031 * w
                    - 0.081 * turn
                    + 0.061 * shakepan
                    - 0.079 * lift
                    + 0.367 * drive
                    - 0.162 * draw
                    + 0.126 * hit
                    - 0.086 * inspect
                    - 0.107 * dismiss
                    + 0.084 * bow,
                    -0.087
                    - 0.071 * step * cos(p)
                    - 0.092 * turn
                    - 0.118 * shakepan
                    + 0.033 * lift
                    - 0.496 * drive
                    - 0.147 * draw
                    - 0.141 * hit
                    - 0.112 * inspect
                    - 0.186 * dismiss
                    - 0.173 * bow,
                    0.048
                    + 0.041 * w
                    + 0.053 * turn
                    + 0.194 * shakepan
                    + 0.302 * lift
                    - 0.119 * drive
                    + 0.216 * draw
                    + 0.127 * hit
                    + 0.027 * inspect
                    + 0.111 * dismiss
                    + 0.133 * bow,
                )
            )
            rot = (
                Q(
                    Z,
                    0.061 * w
                    - 0.224 * turn
                    - 0.349 * lift
                    + 0.164 * drive
                    - 0.194 * draw
                    - 0.247 * hit
                    + 0.136 * inspect,
                )
                @ Q(
                    X,
                    -0.123
                    + 0.039 * w
                    - 0.092 * turn
                    - 0.314 * shakepan
                    + 0.296 * lift
                    - 1.396 * swing
                    - 0.251 * draw
                    - 0.487 * hit
                    - 0.112 * inspect
                    - 0.163 * count
                    - 0.376 * bow,
                )
                @ Q(Y, 0.056 * w - 0.216 * lift - 0.181 * drive + 0.292 * draw)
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
                + 0.119 * turn
                + 0.107 * lift
                + 0.136 * drive
                + 0.091 * hit
                - 0.112 * inspect
                + 0.127 * sift
                + 0.051 * count
            )
            if s > 0:
                grip = (
                    0.119
                    + 0.041 * sin(2 * p + i * 0.621)
                    + 0.151 * turn
                    + 0.074 * drive
                    + 0.197 * hit
                    - 0.053 * count
                )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.814 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * drive - 0.093 * inspect + 0.157 * dismiss)),
        )
    key("Sieve", Q())
    key(
        "Jaw",
        Q(
            X,
            0.033
            + 0.028 * w
            + 0.141 * drive
            + 0.069 * hit
            + 0.097 * count
            + 0.074 * count * sin(9 * p),
        ),
    )
    key(
        "Iris",
        Q(
            Y,
            0.183 * w
            - 0.277 * turn
            + 0.387 * lift
            - 0.281 * drive
            + 0.167 * hit
            + 0.251 * sift,
        ),
    )
    key(
        "Ratchet",
        Q(
            Y,
            0.264 * w
            + 0.434 * turn
            + 0.941 * lift
            - 1.371 * drive
            + 0.377 * draw
            + 0.256 * hit
            - 0.247 * count
            + 0.338 * dismiss,
        ),
    )


bake(rig, tuple(counts.values()), pose)
