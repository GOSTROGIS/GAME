"""Petra Doff • Keeper of the word sieve. Blender 4.3 -- model.glb."""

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
    "Petra Doff", bpy.data.armatures.new("Warden Reed")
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
rng = random.Random(73922)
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
    shoulder = V((s * 0.241, 0, 1.656))
    elbow = V((s * 0.386, -0.057, 1.342))
    wrist = V((-0.502, -0.318, 1.257)) if s < 0 else V((0.264, -0.389, 1.153))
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
        q = p + 0.021 * (j - 1.5) * (s * X if s > 0 else Y) - 0.096 * Z
        m = q - (0.039 - 0.004 * abs(j - 1)) * Z
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", m, m - 0.039 * Z, f"Sign.{s}.{j}")
    q = p - 0.044 * (s * X if s > 0 else Y) - 0.042 * Z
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


handle = arms[-1][2] + 0.046 * X - 0.086 * Z
rim = handle + 0.484 * F - 0.093 * Z
joint("Sieve", handle, rim, "Hand.-1")
spout = rim - 0.136 * Z
joint("Pour", spout, spout - 0.183 * Z, "Sieve")
joint("Drop", spout - 0.217 * Z, spout - 0.341 * Z, "Pour")
for s in sides:
    p = head + 0.103 * F + 0.074 * s * X - 0.018 * Z
    joint(f"Cord.{s}", p, p - 0.124 * Z, "Head")
    q = root + 0.242 * s * X + 0.156 * F + 0.334 * Z
    joint(f"Lamps.{s}", q, q - 0.316 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Fen twill",
    Path(__file__).resolve().parents[3] / "site/factions/fen_post/petra_doff.png",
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


skin = finish("Hands", (0.176, 0.079, 0.039))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.024, 0.011, 0.008))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000573


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 54, -127, 74),
    (-242, 102, -93, 112),
    (-207, 137, -61, 149),
    (-173, 146, -36, 175),
    (-121, 157, -17, 195),
    (-79, 174, -4, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the sieve keeper’s full cheeks and low nasal bridge.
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
        11 * g(x, z - 16, 22, 69)
        + 21 * g(x, z + 38, 27, 52)
        + 21 * g(x, z + 85, 35, 34)
    )
    f -= 22 * g(x - 38, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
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
    f += 2.86 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 1.25 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Petra. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.379, 0.205, 0.118]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 277 + 0.079 * x - 0.014 * z
py = 64 - 0.041 * z - 0.027 * x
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
im = bpy.data.images.new("Petra • weathered cheeks", width=W, height=D)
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


grid(112, 126, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.198 * Z, 0.071 * X, 0.075 * Y, 0.168 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (36 + 86 * u),
            -6 + 8 * u + f * (-13 + 25 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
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
                        (0.143 + tint, 0.109 + tint, 0.071 + tint)
                        if r <= 16
                        else (0.646, 0.532, 0.397)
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
        z = 29 + 14 * sin(i * pi / 23) + s * 6 - i * 0.83 + rand(-3, 3)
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
    oval(facepos(s * 37, -99, 2), 0.0042 * X, 0.0014 * F, 0.0019 * Z, fold, H)


def mouth(u, v, k):
    x = 153 * (u - 0.5)
    z = (
        -160
        - 2.9 * abs(2 * u - 1) ** 2
        + 2.4 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((5 if k else -5) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((20 if k else -24) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.283, 0.123, 0.069]) + grad * np.array(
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
ash = finish("Smoked wool", (0.052, 0.029, 0.018))
hemp = finish("Waxed cotton", (0.026, 0.014, 0.009))
cloud = finish("Silver wave", (0.117, 0.058, 0.034))
shadow = finish("Natural umber", (0.013, 0.008, 0.006))
sleet = finish("Silvered roots", (0.061, 0.033, 0.019))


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


frame = finish("Verdigris copper", (0.193, 0.069, 0.023), 0.674, 0.336)
lens = finish("Brass", (0.492, 0.267, 0.102), 0.823, 0.292)
glass = finish("Rushlight oil", (0.987, 0.471, 0.044), 0.129, 0.18, 0.737)
nail = finish("Russet nails", (0.231, 0.103, 0.051), 0.033, 0.426)
wine = finish("Burnt madder", (0.156, 0.031, 0.011), 0.029, 0.771)
boot = finish("Saddle leather", (0.071, 0.027, 0.013), 0.219, 0.547)
wick = finish("Mallow", (0.481, 0.241, 0.106), 0.044, 0.631)
horn = finish("Black bronze", (0.061, 0.039, 0.029), 0.778, 0.297)
reed = finish("Reed cord", (0.197, 0.142, 0.031), 0.063, 0.676)
mist = finish("Lamp glass", (0.104, 0.069, 0.041), 0.161, 0.127)
for s in sides:
    q = head + V((s * 0.102, -0.011, -0.042))
    oval(q, 0.023 * X, 0.024 * Y, 0.036 * Z, skin, H, 13, 9)
    ring(q + 0.014 * s * X - 0.037 * Z, 0.009 * X, 0.017 * Z, 0.002, H, lens, 15, 4)
    bead(q + 0.014 * s * X - 0.052 * Z, 0.007, H, glass)
    for i in range(32):
        a = 0.77 + 2.54 * i / 31
        pts = []
        for j in range(13):
            t = j / 12
            u = 0.244 + t * (1.53 + 0.811 * abs(cos(a * 0.74)))
            pts.append(
                head
                + V(
                    (
                        0.127 * s * sin(u) * sin(a) + 0.009 * sin(j * 2 + i),
                        0.017 - 0.142 * sin(u) * cos(a) + 0.009 * cos(2 * j + i),
                        0.167 * cos(u) + 0.009 * sin(2 * j),
                    )
                )
            )
        lock(pts, 0.012, lambda t: H, i % 4 == 0, 12)
    for i in range(9):
        a = 0.744 + i * 0.107
        pts = []
        for j in range(22):
            t = j / 21
            q = head + 0.119 * s * X + 0.016 * Y - 0.041 * Z
            pts.append(
                q
                + V(
                    (
                        0.022 * cos(14 * t + i),
                        0.017 * sin(21 * t + i) - 0.119 * (1 - t),
                        0.174 - 0.244 * t + 0.017 * sin(14 * t + i),
                    )
                )
            )
        arc(
            pts,
            lambda t: 0.0036 - 0.0033 * t,
            lambda t: mix("Head", f"Lock.{s}", ease(t * 1.43)),
            hair,
            24,
            4,
        )
# Plaited crown with three overlapping locks. A second ridge of hair
# crosses the top so there is no exposed scalp behind the part.
for layer in range(2):
    for i in range(3):

        def braid(t):
            a = tau * t
            p = head + V(
                (
                    0.117 * sin(a),
                    0.019 - 0.129 * cos(a),
                    0.103 + 0.029 * cos(a) + 0.023 * sin(2 * a),
                )
            )
            u = 7 * a + tau * i / 3 + 0.447 * layer
            n = sin(a) * X + cos(a) * F
            return (
                p
                + 0.029 * (n * sin(u) + Z * cos(u))
                - 0.055 * layer * n
                + 0.041 * layer * Z
            )

        tube(braid, 0.022, H, hair if i % 2 else shadow, 127, 9)
        for j in range(4):
            tube(
                lambda t: braid(t)
                + 0.023
                * (
                    X * sin(t * tau) * cos(j * 1.55)
                    + F * cos(t * tau) * cos(j * 1.55)
                    + Z * sin(j * 1.55)
                ),
                0.0012,
                H,
                ash if j % 2 else sable,
                114,
                4,
            )
# Tiny brass reading spectacles. The two cords move independently.
for s in sides:
    q = head + V((s * 0.049, -0.147, -0.035))
    ring(q, 0.032 * X, 0.029 * Z, 0.0025, H, lens, 27)
    bead(q + 0.031 * s * X, 0.004, H, lens)
    arc(
        [
            q + 0.03 * s * X,
            q + 0.049 * s * X + 0.018 * Y + 0.004 * Z,
            head + 0.112 * s * X + 0.016 * Y,
        ],
        0.0027,
        H,
        frame,
        13,
        5,
    )
    p = head + 0.11 * s * X + 0.032 * Y - 0.041 * Z
    for j in range(2):
        pts = [
            q + 0.032 * s * X,
            q + 0.036 * s * X + 0.021 * F - 0.133 * Z,
            q + 0.047 * s * X + 0.029 * F - 0.291 * Z,
            q + 0.081 * s * X + 0.019 * F - 0.312 * Z,
            p + 0.069 * s * X + 0.137 * F - 0.261 * Z,
            p + 0.043 * s * X + 0.11 * F - 0.124 * Z,
            p,
        ]

        def cord(t):
            return path(pts, t) + 0.0017 * (
                X * cos(t * 179 + pi * j) + Y * sin(t * 179 + pi * j)
            )

        tube(
            cord,
            0.0029,
            lambda t: mix("Head", f"Cord.{s}", sin(pi * t) ** 0.693),
            reed if j else lens,
            88,
            4,
        )
arc(
    [
        head - 0.017 * X + 0.147 * F - 0.033 * Z,
        head + 0.162 * F - 0.023 * Z,
        head + 0.017 * X + 0.147 * F - 0.033 * Z,
    ],
    0.0026,
    H,
    lens,
    18,
    6,
)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.287, 0.216, 0.904),
            (0.291, 0.259, 1.087),
            (0.282, 0.242, 1.279),
            (0.239, 0.196, 1.411),
            (0.274, 0.209, 1.519),
            (0.261, 0.179, 1.608),
            (0.188, 0.126, 1.683),
            (0.099, 0.095, 1.726),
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
        uv(303 + 24 * sin(v * tau), 244 - 38 * u),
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


# Continuous fitted madder bodice and high-waisted gown. The bias hem
# sways under the belly, which remains attached to the chest.
def dress(t, v):
    a = tau * v
    x, y, z, b = profile(
        [
            (0.451, 0.399, 0.234, 0.018),
            (0.401, 0.379, 0.438, 0.021),
            (0.336, 0.343, 0.786, -0.022),
            (0.298, 0.344, 1.014, -0.073),
            (0.294, 0.351, 1.164, -0.096),
            (0.271, 0.269, 1.326, -0.079),
            (0.247, 0.204, 1.438, -0.047),
            (0.256, 0.22, 1.551, -0.044),
            (0.229, 0.174, 1.631, -0.033),
            (0.079, 0.097, 1.735, -0.017),
        ],
        t,
    )
    delta = (0.007 + 0.013 * (1 - t) ** 2) * sin(19 * a + 3 * t) + 0.004 * cos(
        35 * a - 4 * t
    )
    p = V(
        (
            (x + delta) * sin(a),
            b - (y + delta) * cos(a),
            z + 0.024 * cos(a * 9) * (1 - t) ** 6,
        )
    )
    return (
        p,
        mix("Hem", "Chest", ease((t - 0.104) * 5.11)),
        (
            uv(327 + 28 * sin(a), 309 - 54 * t)
            if t > 0.579
            else uv(323 + 32 * sin(a), 657 - 237 * t)
        ),
    )


grid(54, 61, dress, panel)
for t in [0.012, 0.031, 0.066, 0.681]:
    tube(
        lambda v: dress(t, v)[0],
        0.006,
        dress(t, 0.4)[1],
        wine if t < 0.02 else boot,
        61,
        6,
    )
for i in range(4):
    t = 0.601 + 0.013 * i
    tube(lambda v: dress(t, v)[0], 0.019, torso, boot, 61, 7)
    tube(lambda v: dress(t, v)[0] + 0.016 * F, 0.0026, torso, lens, 61, 4)
p = dress(0.622, 0)[0] + 0.031 * F
ring(p, 0.053 * X, 0.033 * Z, 0.006, torso, lens, 19)
arc([p - 0.051 * X, p + 0.013 * X], 0.006, torso, lens, 9, 6)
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
        [0.127, 0.107, 0.101, 0.097, 0.083, 0.072, 0.066, 0.058, 0.048],
        lambda t, v: uv(199 + 14 * sin(tau * v), 608 + 168 * t),
    )
    oval(b + 0.064 * F - 0.056 * Z, 0.076 * X, 0.17 * Y, 0.054 * Z, boot, shoe, 21, 11)
    oval(b + 0.068 * F - 0.098 * Z, 0.081 * X, 0.179 * Y, 0.013 * Z, tar, shoe, 21, 12)
    ring(b + 0.063 * F - 0.088 * Z, 0.079 * X, 0.175 * Y, 0.004, shoe, straw, 28)
    post(b, b.lerp(k, 0.627), 0.069, shin, boot, 23, 0.088)
    for j in range(7):
        p = b.lerp(k, 0.033 + 0.077 * j) + (0.069 + 0.004 * j) * F
        arc(
            [p - 0.043 * X + 0.019 * Z, p + 0.008 * F, p + 0.043 * X - 0.018 * Z],
            0.004,
            shin,
            straw,
            11,
            5,
        )
        arc(
            [p + 0.043 * X + 0.019 * Z, p + 0.008 * F, p - 0.043 * X - 0.018 * Z],
            0.004,
            shin,
            straw,
            11,
            5,
        )

    def wrap(t, v):
        u = 0.029 + 0.933 * (1 - t)
        a = s * (0.577 + 0.144 * sin(pi * t) + v * (pi - 0.526 - 0.144 * sin(pi * t)))
        n = X * sin(a) + F * cos(a)
        q, w, _ = dress(u, a / tau)
        q += (
            n * (0.031 + 0.014 * sin(29 * v + 8 * t) + 0.021 * t)
            + 0.064 * t * Y
            + 0.038 * t * sin(7 * v + 2 * t) * Z
        )
        w = mix("Chest", f"Tail.{s}", ease((t - 0.629) / 0.333))
        return q, w, uv(204 + 28 * v - 31 * t, 421 + 184 * t)

    grid(37, 44, wrap, panel, s > 0)
    tube(lambda t: wrap(t, 0.012)[0], 0.009, lambda t: wrap(t, 0.012)[1], boot, 34)
    stitch(
        lambda t: wrap(t, 0.033)[0] + 0.006 * F,
        lambda t: wrap(t, 0.033)[1],
        lens,
        42,
        0.0021,
    )
    tube(lambda v: wrap(0.986, v)[0], 0.005, wrap(0.986, 0.4)[1], straw, 44, 5)
    for j in range(27):
        p, w, _ = wrap(0.993, j / 27)
        arc([p, p + 0.008 * F - rand(0.013, 0.047) * Z], 0.003, w, ash, 4, 4)
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.098, 0.114, 0.106, 0.093, 0.101, 0.097, 0.109, 0.076, 0.051],
        lambda t, v: uv(199 + 16 * sin(v * tau), 171 + 69 * t),
    )
    for j in range(2):

        def guard(t, v):
            a0 = tau * v
            p = a.lerp(k, 0.079 + 0.126 * j)
            r = 0.147 + 0.019 * j
            n = sin(a0) * X + cos(a0) * F
            return (
                p
                + r * n * sin(t * pi * 0.52)
                + 0.112 * (1 - t * t) * Z
                + 0.012 * sin(a0 * 6) * t**5 * Z,
                group(f"Arm.{s}"),
                uv(213 + 23 * sin(a0), 137 + 38 * t),
            )

        grid(9, 26, guard, panel, True)
        tube(lambda v: guard(1, v)[0], 0.006, guard(1, 0.5)[1], lens, 27, 5)
        for i in range(8):
            bead(guard(0.921, i / 8)[0] + 0.007 * F, 0.008, guard(1, 0)[1], frame)

    def sleeve(t, v):
        p = arm(0.546 + 0.369 * t, v)
        q = path([a, k, b], 0.546 + 0.369 * t)
        return (
            p
            + (p - q).normalized() * (0.011 + 0.051 * t)
            + 0.123 * t * t * Y
            - 0.169 * t**3 * (0.63 + 0.311 * sin(v * tau)) * Z,
            aw(0.546 + 0.369 * t),
            uv(156 + 23 * sin(v * tau), 238 + 54 * t),
        )

    grid(17, 23, sleeve, panel)
    tube(lambda v: sleeve(0.979, v)[0], 0.007, group(f"Forearm.{s}"), straw, 27)
    for j in range(3):
        u = 0.861 + 0.031 * j
        tube(lambda v: arm(u, v), 0.024, aw(u), linen, 21)
for s in sides:

    def binding(t):
        q = dress(0.669 + 0.257 * t, s * (0.075 + 0.037 * t))[0]
        return q + 0.008 * F

    tube(binding, 0.009, torso, boot, 21, 6)
    for j in range(6):
        p = binding(0.043 + 0.163 * j)
        ring(p, 0.009 * X, 0.008 * Z, 0.002, torso, lens, 11, 4)
        arc(
            [p, binding(0.137 + 0.159 * j) - 2 * p.x * X + 0.014 * F],
            0.0027,
            torso,
            straw,
            8,
            4,
        )
    for j in range(5):
        t = 0.491 + 0.024 * j
        p, w, _ = wrap(t, 0.071)
        q = p + 0.009 * F
        ring(q, 0.012 * X, 0.021 * Z, 0.003, w, straw, 14, 5)


# A copper strainer with actual over-and-under wicker. The little
# vertical spill at rest becomes an amber comet as the rim rolls.
w = group("Sieve")
post(handle - 0.119 * F, handle + 0.274 * F - 0.063 * Z, 0.027, w, boot, 13, 0.022)
for j in range(7):
    p = handle + (0.077 + 0.024 * j) * F - (0.013 + 0.004 * j) * Z
    ring(p, 0.029 * X, 0.027 * Z, 0.006, w, frame, 17, 5)
post(handle + 0.227 * F - 0.039 * Z, rim - 0.219 * F - 0.027 * Z, 0.024, w, lens, 11)


def side(t, v):
    r = 0.229 + 0.009 * t
    return (
        rim + r * (sin(tau * v) * X + cos(tau * v) * F) + (0.036 - 0.119 * t) * Z,
        w,
        uv(43 + 136 * v, 358 + 46 * t),
    )


grid(7, 43, side, panel, True)
for j in [0, 0.86, 1]:
    tube(lambda v: side(j, v)[0], 0.007, w, lens if j < 0.99 else frame, 42)
for j in range(15):
    bead(side(0.27, j / 15)[0], 0.007, w, lens)
for k in [0, 1]:
    for j in range(-10, 11):
        x = 0.021 * j

        def weave(t):
            y = (2 * t - 1) * sqrt(0.227**2 - x * x)
            z = (
                -0.139
                + 0.061 * (x * x + y * y) / 0.227**2
                + 0.003 * cos(pi * (j + y / 0.021 + k))
            )
            return rim + V((x, y, z) if k else (y, x, z))

        tube(weave, 0.0037, w, frame if k else lens, 38, 4)
for i in range(17):
    p = rim + V((rand(-0.092, 0.092), rand(-0.117, 0.117), -0.124))
    bead(p, rand(0.006, 0.014), w, glass)
w = group("Pour")
arc(
    [spout, spout - 0.023 * Z, spout - 0.091 * Z + 0.004 * Y, spout - 0.224 * Z],
    lambda t: 0.0027 + 0.014 * (1 - t) ** 7,
    w,
    glass,
    19,
    6,
)
w = group("Drop")
arc(
    [spout - 0.217 * Z, spout - 0.296 * Z + 0.003 * F, spout - 0.353 * Z],
    0.0024,
    w,
    glass,
    11,
    5,
)
for i in range(5):
    r = 0.004 + 0.0012 * i
    oval(spout - (0.367 + 0.043 * i) * Z, r * X, r * Y, r * 1.91 * Z, glass, w, 9, 6)
# Braided tag lines tie the waxed rush bundles to the brass post horn.
for s in sides:
    w = group(f"Lamps.{s}")
    p = root + 0.238 * s * X + 0.244 * F + 0.324 * Z
    for i in range(3):
        q = p + 0.061 * s * X + 0.071 * F - 0.247 * Z + 0.031 * i * X
        arc([p - 0.031 * s * X + 0.073 * Z, p + 0.017 * i * F, q], 0.006, w, straw, 17)
    if s > 0:
        q = q - 0.013 * Z
        oval(q - 0.084 * Z, 0.074 * X, 0.051 * Y, 0.099 * Z, boot, w, 19, 12)
        ring(q - 0.051 * Z, 0.071 * X, 0.057 * Y, 0.009, w, frame, 19)
        continue
    for j in range(8):
        q = (
            p
            - 0.058 * X
            + 0.119 * F
            - 0.173 * Z
            + 0.014 * (j % 4) * X
            + 0.017 * (j // 4) * Y
        )
        e = q - 0.046 * X - 0.284 * Z + rand(-0.023, 0.023) * Z
        post(q, e, 0.01, w, wick, 9, 0.012)
        post(e, e - 0.021 * Z, 0.002, w, boot, 5)
    for j in range(5):
        ring(
            p - 0.041 * X + 0.118 * F - (0.243 + 0.013 * j) * Z,
            0.049 * X,
            0.032 * Y,
            0.008,
            w,
            straw,
            16,
        )
    for j in range(2):
        q = p + (0.029 + 0.064 * j) * X + 0.124 * F - (0.247 - 0.046 * j) * Z
        arc(
            [p, p + 0.058 * j * X + 0.083 * F - 0.064 * Z, q + 0.074 * Z],
            0.004,
            w,
            boot,
            13,
        )
        oval(q, 0.032 * X, 0.032 * Y, 0.047 * Z, mist, w, 13, 10)
        post(q + 0.023 * Z, q + 0.071 * Z, 0.014, w, frame, 11)
        post(q + 0.067 * Z, q + 0.087 * Z, 0.009, w, straw, 9)
        ring(q - 0.021 * Z, 0.028 * X, 0.028 * Y, 0.006, w, glass, 15)
    q = p + 0.124 * F + 0.092 * X - 0.364 * Z
    ring(q, 0.067 * X, 0.064 * Z, 0.018, w, horn, 27, 8)
    ring(q, 0.079 * X, 0.076 * Z, 0.004, w, lens, 24)
    e = q - 0.079 * X - 0.041 * Z
    post(e, e - 0.058 * X + 0.04 * F, 0.021, w, horn, 21, 0.051)
    ring(e - 0.058 * X + 0.04 * F, 0.029 * X + 0.042 * F, 0.051 * Z, 0.005, w, lens, 18)


# One set of knuckles closes around the strainer handle.
# The open palm on the other side follows the curve of the gown.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    side = s * X if s > 0 else Y
    fore = Y if s > 0 else X
    oval(
        q - 0.051 * Z,
        0.051 * side,
        -0.031 * fore if s < 0 else 0.031 * fore,
        0.061 * Z,
        skin,
        w,
        17,
        11,
    )
    for i in range(4):
        p = q + 0.021 * (i - 1.5) * side - 0.096 * Z
        m = p - (0.039 - 0.004 * abs(i - 1)) * Z
        n = m - (0.044 - 0.007 * abs(i - 1)) * Z
        sign = group(f"Sign.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        bead(p, 0.012, w, skin)
        arc(
            [p, p.lerp(m, 0.46) + 0.002 * fore, m],
            lambda t: 0.0116 - 0.0019 * t,
            sign,
            skin,
            8,
            7,
        )
        bead(m, 0.011, tip, skin)
        arc([m, m.lerp(n, 0.46), n], lambda t: 0.0098 - 0.0026 * t, tip, skin, 8, 7)
        oval(
            n,
            0.0077 * side,
            0.0074 * fore if s > 0 else -0.0074 * fore,
            0.0087 * Z,
            skin,
            tip,
            10,
            6,
        )
        oval(
            n + 0.006 * Z + 0.007 * (-fore),
            0.006 * side,
            0.0021 * fore if s > 0 else -0.0021 * fore,
            0.009 * Z,
            nail,
            tip,
            9,
            5,
        )
        arc(
            [
                p + 0.011 * (-fore),
                p + 0.021 * (-fore) + 0.029 * Z,
                q + 0.009 * (-fore) - 0.009 * Z,
            ],
            0.0029,
            w,
            skin,
            7,
            5,
        )
    thumb = group(f"Thumb.{s}")
    p = q - 0.044 * side - 0.042 * Z
    arc(
        [
            p,
            p - 0.011 * side - 0.018 * Z + 0.013 * fore,
            p - 0.019 * side - 0.049 * Z + 0.028 * fore,
            p - 0.009 * side - 0.067 * Z + 0.039 * fore,
        ],
        lambda t: 0.016 - 0.004 * t,
        thumb,
        skin,
        11,
        7,
    )
    axis = (arms[s][1] - q).normalized()
    u = axis.cross(X).normalized()
    v = axis.cross(u)
    oval(q, 0.046 * X, 0.044 * Y, 0.051 * Z, skin, group(f"Forearm.{s}"), 15, 9)
    for j in range(2):
        ring(
            q + (0.023 + 0.014 * j) * axis,
            0.058 * u,
            0.061 * v,
            0.009,
            group(f"Cuff.{s}"),
            linen,
            22,
            6,
        )


painting.scale(456, 684)
painting.pack()
mesh.finish("Petra Doff • Keeper of the word sieve")


counts = dict(Idle=163, Move=53, Attack=131, Hit=32, Victory=182, Yield=96)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 131, b / 131, c / 131, d / 131)

    step = float(name == "Move")
    hold = cue(1, 19, 24, 41)
    draw = cue(19, 43, 55, 72)
    spill = cue(46, 72, 76, 98)
    pour = cue(71, 89, 102, 129)
    hit = beat("Hit", 0, 0.237, 0.291, 0.714)
    check = beat("Hit", 0.261, 0.536, 0.617, 0.971)
    whisper = beat("Victory", 0.023, 0.244, 0.31, 0.489)
    kick = beat("Victory", 0.314, 0.377, 0.399, 0.547)
    listen = beat("Victory", 0.367, 0.579, 0.641, 0.795)
    strain = beat("Victory", 0.616, 0.797, 0.866, 0.987)
    bow = beat("Yield", 0.073, 0.881)
    sink = beat("Yield", 0.351, 0.983)
    w = sin(p)
    offset = V(
        (
            0.027 * w
            + 0.052 * step * cos(p)
            + 0.091 * hold
            - 0.108 * draw
            + 0.123 * spill
            - 0.119 * hit
            + 0.057 * kick,
            -0.014 * w
            + 0.121 * draw
            - 0.332 * spill
            - 0.061 * pour
            + 0.117 * hit
            + 0.109 * bow,
            -0.023
            - 0.008 * w
            - 0.061 * step
            - 0.023 * step * cos(2 * p)
            - 0.059 * draw
            - 0.083 * spill
            - 0.042 * hit
            - 0.129 * bow,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.169 * cos(phase) * F + 0.071 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.172 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.027 + 0.019 * w - 0.081 * step - 0.116 * spill - 0.062 * bow))
    turn = Q(
        Z,
        0.039 * w
        + 0.106 * step * sin(p)
        + 0.199 * hold
        - 0.367 * draw
        + 0.453 * spill
        - 0.166 * pour
        - 0.227 * hit
        - 0.096 * whisper
        + 0.124 * strain,
    ) @ Q(
        X,
        0.019 * w
        + 0.027 * step
        - 0.087 * draw
        + 0.103 * spill
        - 0.156 * hit
        + 0.077 * check
        + 0.091 * whisper
        - 0.073 * kick
        + 0.138 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.091
            + 0.134 * cos(p)
            - 0.228 * hold
            + 0.339 * draw
            - 0.372 * spill
            + 0.124 * pour
            + 0.193 * hit
            + 0.192 * whisper
            - 0.291 * listen
            - 0.269 * strain,
        )
        @ Q(
            X,
            0.217
            + 0.053 * sin(2 * p)
            + 0.071 * hold
            - 0.231 * draw
            - 0.166 * spill
            + 0.143 * pour
            - 0.181 * hit
            + 0.091 * check
            + 0.227 * whisper
            - 0.259 * kick
            + 0.138 * listen
            - 0.121 * strain
            + 0.341 * sink,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.057 * sin(2 * p + s))
            @ Q(
                X,
                0.064 * cos(p + s)
                - 0.147 * draw
                + 0.247 * spill
                + 0.161 * hit
                - 0.153 * kick,
            ),
        )
        key(
            f"Cord.{s}",
            Q(
                X,
                -0.144
                + 0.071 * cos(p + s)
                - 0.193 * step
                + 0.091 * draw
                - 0.213 * spill
                - 0.178 * whisper
                + 0.139 * kick
                - 0.248 * bow,
            )
            @ Q(Y, s * (0.124 + 0.084 * w + 0.122 * draw - 0.152 * hit)),
        )
        key(
            f"Lamps.{s}",
            Q(
                X,
                -0.137
                + 0.083 * w
                - 0.139 * step
                + 0.077 * draw
                - 0.221 * spill
                + 0.077 * hit
                - 0.123 * whisper
                - 0.221 * bow,
            )
            @ Q(
                Y,
                -s
                * (
                    0.116
                    + 0.081 * w
                    + 0.071 * step
                    - 0.136 * draw
                    + 0.142 * spill
                    + 0.133 * kick
                ),
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.041
                    + 0.023 * sin(p + s)
                    + 0.073 * step
                    + 0.067 * spill
                    + 0.129 * bow
                ),
            )
            @ Q(X, 0.022 * cos(p + s) + 0.121 * step + 0.097 * spill + 0.043 * sink),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            touch = V(
                (
                    0.162 - 0.016 * w - 0.063 * whisper + 0.047 * kick - 0.023 * listen,
                    -0.432 - 0.014 * w - 0.041 * kick - 0.024 * hit,
                    1.132 + 0.011 * w + 0.12 * whisper + 0.014 * kick + 0.041 * listen,
                )
            )
            target = chest + turn @ (touch - chest)
            rot = (
                turn
                @ Q(X, -0.327 - 0.047 * w - 0.169 * kick)
                @ Q(Y, 1.21 + 0.117 * w + 0.251 * whisper - 0.151 * listen)
            )
        else:
            target = b + V(
                (
                    0.021 * w
                    + 0.111 * hold
                    - 0.227 * draw
                    + 0.377 * spill
                    - 0.094 * pour
                    + 0.143 * hit
                    + 0.109 * whisper
                    + 0.091 * kick
                    + 0.169 * strain,
                    -0.052
                    + 0.037 * w
                    + 0.131 * step * cos(p)
                    - 0.126 * hold
                    + 0.312 * draw
                    - 0.335 * spill
                    - 0.137 * pour
                    - 0.093 * hit
                    - 0.161 * whisper
                    + 0.086 * kick
                    - 0.191 * strain,
                    0.051
                    + 0.031 * w
                    + 0.133 * hold
                    + 0.336 * draw
                    + 0.209 * spill
                    + 0.123 * pour
                    + 0.172 * hit
                    + 0.281 * whisper
                    + 0.076 * kick
                    + 0.354 * strain
                    + 0.043 * bow,
                )
            )
            rot = (
                Q(
                    Z,
                    0.031 * w
                    + 0.156 * hold
                    - 0.689 * draw
                    + 0.158 * spill
                    - 0.149 * pour
                    - 0.364 * hit
                    + 0.241 * whisper
                    - 0.114 * strain,
                )
                @ Q(
                    X,
                    0.036 * w
                    + 0.087 * step
                    + 0.143 * hold
                    - 0.312 * draw
                    - 0.077 * spill
                    + 0.247 * pour
                    - 0.151 * hit
                    + 0.113 * listen
                    + 0.181 * strain,
                )
                @ Q(
                    Y,
                    0.056 * w
                    + 0.371 * draw
                    - 0.283 * spill
                    + 0.284 * pour
                    + 0.212 * hit
                    + 0.183 * sin(12 * p) * strain,
                )
            )
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.614 * X + 0.212 * Y - 0.376 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            n = (
                0.113 + 0.037 * i + 0.063 * kick + 0.031 * sin(p + i) + 0.171 * whisper
                if s > 0
                else 1.124 + 0.077 * draw + 0.079 * spill + 0.053 * strain
            )
            key(f"Sign.{s}.{i}", Q(X if s > 0 else -Y, n))
            key(f"Tip.{s}.{i}", Q(X if s > 0 else -Y, 1.117 * n))
        key(
            f"Thumb.{s}",
            (
                Q(Y, -0.139 + 0.081 * kick - 0.138 * whisper)
                if s > 0
                else Q(X, -0.661 - 0.093 * draw)
            ),
        )
    key("Sieve", Q())
    key(
        "Pour",
        Q(
            X,
            0.047 * w
            - 0.128 * step
            - 0.137 * hold
            + 0.529 * draw
            - 1.413 * spill
            + 0.261 * pour
            + 0.246 * hit
            - 0.191 * strain,
        )
        @ Q(Y, -0.041 * w - 0.241 * draw + 0.433 * spill - 0.143 * pour - 0.163 * hit),
    )
    key(
        "Drop",
        Q(
            X,
            0.034 * w
            + 0.131 * draw
            - 0.257 * spill
            + 0.331 * pour
            + 0.123 * hit
            - 0.097 * strain,
        ),
        (0.052 * sin(4 * p) - 0.061 * spill - 0.041 * strain) * Z,
    )


bake(rig, tuple(counts.values()), pose)
