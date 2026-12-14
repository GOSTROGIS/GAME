"""Pella Salt • The Tithe in Teeth. Blender 4.3 -- model.glb."""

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
    "Pella Salt", bpy.data.armatures.new("Procession")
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
rng = random.Random(39336)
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
    shoulder = V((s * 0.211, 0, 1.656))
    elbow = V((s * 0.393, -0.024, 1.376))
    wrist = V((-0.534, -0.263, 1.049)) if s < 0 else V((0.703, -0.303, 1.683))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

hook = arms[1][2] + V((0.062, -0.056, -0.059))
pivot = hook - 0.231 * Z
rod = arms[-1][2] + V((-0.012, -0.079, -0.008))
joint("Ring", hook, pivot, "Hand.1")
joint("Beam", pivot, pivot + 0.189 * X, "Ring")
joint("Wand", rod, rod + 0.312 * Z, "Hand.-1")
joint("Loose", rod, rod - 0.212 * Z, "Hand.-1")
joint("Nimbus", head, head + 0.222 * Z, "Head")
joint("Salt", pivot, pivot + 0.164 * Z, "Root")
for s in sides:
    pin = pivot + s * 0.191 * X
    joint(f"Pan.{s}", pin, pin - 0.349 * Z, "Beam")
    p = V((0.148 * s, 0.117, 1.578))
    q = V((0.57 * s, 0.236, 1.993 - 0.089 * s))
    joint(f"Pinion.{s}", p, q, "Chest")
    joint(f"Flight.{s}", q, q + V((0.173 * s, 0.133, -0.429)), f"Pinion.{s}")


mesh.sculpt()
panel = mesh.front = paint(
    "Procession",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/pella_salt.webp",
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
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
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
    return (x / 887, 1 - y / 887)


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


skin = finish("Hands", (0.431, 0.286, 0.236))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.336, 0.187, 0.083))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000489


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 61, -128, 74),
    (-242, 119, -93, 112),
    (-207, 148, -69, 149),
    (-173, 156, -37, 175),
    (-121, 173, -21, 195),
    (-79, 191, -4, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the scribe’s round chin and high sloping cheekbones.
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
    f = -15 * g(x - 113, z + 62, 56, 42) + -12 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 18 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 24 * g(x, z + 38, 27, 52)
        + 32 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 5 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 2.5 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.31 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 1.4 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 0.46 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.44 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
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
pix[:, :, :3] = tone[:, :, None] * [0.748, 0.576, 0.511]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 415 + 0.136 * x - 0.009 * z
py = 71 - 0.141 * z - 0.013 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.68 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Pella • weathered cheeks", width=W, height=D)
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


grid(122, 137, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.202 * Z, 0.061 * X, 0.071 * Y, 0.164 * Z, skin, torso, 26, 17)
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

    colour = finish("Honey " + str(s), (0.138, 0.093, 0.051), rough=0.50)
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
                        (0.397 + tint, 0.162 + tint, 0.061 + tint)
                        if r <= 16
                        else (0.677, 0.558, 0.461)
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
    bead(aperture(0.483 - 0.047 * s, 0.703) + F * 0.00047, 0.00123, H, pearl)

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
        z = 41 + 22 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00162 * (1.1 - t),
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
    oval(facepos(s * 25, -97, 6), 0.0049 * X, 0.003 * F, 0.00265 * Z, sable, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)


def mouth(u, v, k):
    x = 154 * (u - 0.5)
    z = (
        -160
        - 5.9 * abs(2 * u - 1) ** 2
        + 1.6 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((7 if k else -8) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((27 if k else -31) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.596, 0.317, 0.295]) + grad * np.array(
    [-0.147, -0.193, -0.171]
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
ash = finish("Smoked wool", (0.513, 0.338, 0.154))
hemp = finish("Waxed cotton", (0.472, 0.32, 0.171))
cloud = finish("Silver wave", (0.638, 0.477, 0.291))
shadow = finish("Natural umber", (0.161, 0.079, 0.034))
sleet = finish("Silvered roots", (0.39, 0.201, 0.073))


# A swept crown with a part right of centre. Build each lock as an
# elliptic curl with secondary strands following its whorl.
def base(t, v):
    a = v * tau
    u = t * (1.021 + 1.398 * ease((0.959 - cos(a)) / 0.998))
    return head + V(
        (
            0.117 * sin(a) * sin(u),
            0.017 - 0.14 * cos(a) * sin(u),
            0.152 * cos(u) + 0.003,
        )
    )


grid(
    29,
    70,
    lambda t, v: (base(t, v), H, uv(373 + 6 * sin(tau * v), 74 + 8 * t)),
    panel,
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
    for k in range(3):
        ang = tau * k / 3
        tube(
            lambda t: strand(t, ang),
            lambda t: r * 0.16 * (1 - t**3) + 0.00019,
            w,
            rng.choice([sleet, cloud, hemp] if light else [shadow, hair, shadow, ash]),
            19,
            3,
        )


gilt = finish("Broken sun", (0.676, 0.391, 0.151), 0.741, 0.34)
opal = finish("White salt", (0.731, 0.662, 0.546), 0.241, 0.339, 0.041)
rose = finish("Copper oxide", (0.369, 0.139, 0.079), 0.183, 0.491)
for s in sides:
    for i in range(18):
        pts = []
        for k in range(25):
            t = k / 24
            a = 0.361 + 0.157 * i + 0.839 * t
            r = (0.118 + 0.147 * t) * sin(0.062 + min(1.486, 4 * t))
            pts.append(
                head
                + V(
                    (
                        s * r * sin(a) - 0.169 * t + 0.034 * sin(32 * t + 0.94 * i),
                        0.033
                        - (r + 0.022) * cos(a)
                        + 0.124 * t
                        + 0.027 * cos(37 * t + i),
                        0.154
                        - (0.846 - 0.193 * s) * t**1.495
                        + 0.016 * cos(32 * t + i)
                        + 0.063 * sin(i) * t,
                    )
                )
            )
        lock(
            pts,
            0.021,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.304) * 2.37)),
            i % 5 == 2,
            15.1,
        )
    for i in range(6):
        pts = [
            head
            + V((s * x + 0.007 * sin(i + j), y + 0.006 * i, z + 0.009 * cos(i + j)))
            for j, (x, y, z) in enumerate(
                [
                    (0.011, -0.071, 0.116),
                    (0.013, -0.108, 0.143),
                    (0.039, -0.117, 0.128),
                    (0.08, -0.105, 0.089),
                    (0.087, -0.089, 0.066),
                    (0.117, -0.086, 0.046),
                    (0.124, -0.054, 0.024),
                    (0.099, -0.043, -0.016),
                    (0.141, -0.027, -0.036),
                    (0.156, -0.046, -0.077),
                ]
            )
        ]
        lock(pts, 0.009, H, i % 3 == 0, 9.18)
    c = head + V((s * 0.107, -0.053, -0.067))
    ring(c, 0.009 * X, 0.016 * Z, 0.002, H, gilt)
    for j in range(3):
        bead(c - 0.021 * (j + 1) * Z, 0.007, H, opal)
p = facepos(-107, -39, 2)
arc([p, p - 0.012 * Z], 0.0019, H, rose)
bead(p - 0.013 * Z, 0.003, H, rose)
# Crystal encrustation spreads from the right ear up to the brow.
p = head + V((0.117, -0.086, 0.01))
for i in range(15):
    a = i * 2.399
    j = 0.029 + 0.002 * i
    q = p + V((j * cos(a), -0.019 * sin(a * 2), 1.317 * j * sin(a)))
    oval(q, 0.023 * X, 0.02 * Y, 0.032 * Z, rose, H, 9, 8)
    for k in range(4):
        r = q + V((rand(-0.022, 0.022), -0.018, rand(-0.023, 0.023)))
        oval(
            r,
            X * 0.011,
            Y * 0.015,
            Z * 0.019,
            panel,
            H,
            6,
            5,
            uv(rand(436, 462), rand(71, 113)),
        )
    bead(q - 0.034 * Y, 0.009, H, tear)
    ring(q - 0.033 * Y, 0.011 * X, 0.013 * Z, 0.002, H, gilt)
    arc(
        [q, q + 0.091 * X + 0.037 * sin(i) * Z, q + 0.121 * X + 0.073 * sin(i) * Z],
        lambda t: 0.017 * (1 - t),
        H,
        panel,
        11,
        6,
        sampled(443, 79, 14, 29),
    )


def horn(t):
    return p + V((0.027 + 0.094 * sin(t * 2.4), -0.021 * t, 0.03 + 0.154 * t))


tube(horn, lambda t: 0.031 * (1 - t**1.45), H, panel, 28, 11, sampled(449, 32, 14, 26))
tube(
    lambda t: horn(t) + 0.031 * (1 - t**1.45) * (sin(71 * t) * X + cos(71 * t) * Y),
    0.002,
    H,
    gilt,
    119,
)
w = group("Nimbus")
c = head + 0.192 * Y
for r in [0.221, 0.284]:
    ring(c, r * X, r * 0.89 * Z, 0.003, w, gilt, 61)
for i in range(24):
    a = tau * i / 24
    d = sin(a) * X + 0.89 * cos(a) * Z
    q = c + 0.284 * d
    arc(
        [q - 0.082 * d, q + d * (0.143 if i % 6 == 0 else 0.068)],
        lambda t: 0.0048 * (1 - 0.917 * t),
        w,
        gilt,
        6,
    )
    bead(q, 0.007, w, gilt)
    ring(q - 0.033 * d, 0.012 * d, 0.012 * d.cross(F), 0.002, w, gilt, 11)
# Two finer waves break the line where the halo meets her forehead.
for i in range(3):
    pts = [
        head + V((x + 0.003 * i, y - 0.001 * i, z + 0.005 * cos(i + j)))
        for j, (x, y, z) in enumerate(
            [
                (0.048, -0.092, 0.096),
                (0.014, -0.117, 0.138),
                (-0.009, -0.125, 0.115),
                (-0.016, -0.126, 0.087),
                (-0.037, -0.121, 0.081),
                (-0.056, -0.114, 0.059),
            ]
        )
    ]
    lock(pts, 0.005, H, i == 0, 4.11)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.214, 0.18, 0.904),
            (0.212, 0.159, 1.087),
            (0.148, 0.118, 1.279),
            (0.163, 0.127, 1.411),
            (0.199, 0.169, 1.519),
            (0.217, 0.123, 1.608),
            (0.161, 0.092, 1.683),
            (0.075, 0.067, 1.726),
        ],
        u,
    )
    fold = 0.0035 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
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
        uv(433 + 29 * sin(tau * v), 339 - 133 * u),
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
            + 0.002 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


def gem(p, r, w):
    oval(p, X * r * 0.739, Y * r * 0.687, Z * r, opal, w, 12, 9)
    ring(p, X * r * 0.81, Z * r * 1.04, r * 0.127, w, gilt, 18, 5)


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.098, 0.113, 0.101, 0.079, 0.063, 0.074, 0.081, 0.053, 0.041],
        lambda u, v: uv(458 - 42 * u + 8 * sin(v * tau), 456 + 317 * u),
    )
    for j in sides:
        tube(
            lambda u: leg(0.532 + 0.458 * u, j * 1.76 * u),
            0.006,
            group(f"Shin.{s}"),
            linen,
            63,
        )
        tube(
            lambda u: leg(0.532 + 0.458 * u, 0.019 + j * 1.76 * u),
            0.002,
            group(f"Shin.{s}"),
            gilt,
            62,
        )
    oval(h - 0.054 * Y - 0.047 * Z, 0.064 * X, 0.143 * Y, 0.058 * Z, skin, shoe, 23, 11)
    textile(
        h - 0.048 * Y - 0.103 * Z, 0.068 * X, 0.146 * Y, 0.0078 * Z, shoe, (364, 851)
    )
    for j in range(5):
        p = h + V(((j - 2) * 0.024 * s, -0.163 + 0.009 * j, -0.079))
        oval(p, X * (0.017 - 0.001 * j), Y * 0.051, Z * 0.026, skin, shoe, 14, 8)
        oval(
            p + 0.021 * Z - 0.024 * Y, 0.009 * X, 0.011 * Y, 0.004 * Z, opal, shoe, 9, 6
        )
    ring(h + 0.019 * Z, 0.052 * X, 0.054 * Y, 0.005, shoe, gilt, 21)
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.068, 0.076, 0.078, 0.092, 0.084, 0.063, 0.046, 0.038, 0.032],
        lambda u, v: uv(418 - 42 * u + 9 * sin(v * tau), 173 + 116 * u),
    )
    oval(a, 0.078 * X, 0.081 * Y, 0.073 * Z, skin, group(upper))
    for j in [0.081, 0.169, 0.214, 0.714, 0.788, 0.835, 0.946, 0.962]:
        tube(lambda v: sleeve(j, v), 0.004, sw(j), gilt, 23)

    # Handkerchief points trail below the gathered upper sleeve.
    def fall(t, v):
        a = 3.946 * v - 0.606
        return k + V(
            (
                s * (0.054 * sin(a) + -0.094 * t + 0.024 * sin(17 * v + t * 5) * t),
                0.076 * cos(a) + 0.073 * t + 0.066 * t * sin(4 * a),
                -0.466 * t + 0.136 * t * cos(a * 3) + 0.119 * t * sin(a) + 0.024,
            )
        )

    grid(
        26,
        27,
        lambda t, v: (fall(t, v), group(upper), uv(299 + 31 * v, 299 + 211 * t)),
        panel,
        s < 0,
    )
    tube(lambda t: fall(t, 1), 0.004, group(upper), gilt, 29)
    gem(fall(1, 1) - 0.011 * Z, 0.021, group(upper))
    arc(
        [
            V((0.148 * s, -0.073, 1.712)),
            V((0.089 * s, -0.178, 1.604)),
            V((0, -0.213, 1.532)),
            V((0.083 * s, -0.171, 1.411)),
            V((0.048 * s, -0.163, 1.301)),
        ],
        0.008,
        torso,
        gilt,
        27,
    )
    gem(V((0.085 * s, -0.181, 1.601)), 0.039, torso)
gem(V((0, -0.212, 1.534)), 0.043, torso)
for i in range(4):
    ring(
        V((0, -0.034, 1.293 + i * 0.013)),
        0.174 * X,
        0.144 * Y,
        0.009,
        waist,
        gilt if i % 3 == 0 else copper,
        44,
    )


# A divided silk train drawn clear of the lead leg, gem panels at the open edge.
def dress(t, v, d=0):
    a = 0.158 + v * (tau - 0.316) - 0.196 * t + 0.454
    r = 0.173 + 0.334 * t + 0.032 * sin(21 * a + 5 * t) * (0.366 + t) + d
    z = (
        1.321
        - 1.039 * t
        + 0.023 * t * sin(9 * a)
        + 0.021 * t * sin(15 * a)
        + 0.202 * t**2 * abs(2 * v - 1) ** 14
    )
    return V((r * sin(a), -(r + 0.041 * t) * cos(a) + 0.176 * t * t - 0.04, z))


def drape(t, v):
    if v < 0.179 or v > 0.859:
        return mix("Root", "Hem", ease(t * 2))
    return mix("Root", f"Tail.{1 if v<.496 else -1}", ease(t * 2))


grid(
    42,
    101,
    lambda t, v: (
        dress(t, v),
        drape(t, v),
        uv(337 + 49 * sin(v * tau * 8), 347 + 449 * t),
    ),
    panel,
    True,
)
for v in [0, 0.059, 0.294, 0.502, 0.739, 0.926, 1]:
    tube(lambda t: dress(t, v, 0.007), 0.0041, lambda t: drape(t, v), gilt, 42)
for i in range(7):
    v0 = 0.129 * i + 0.068

    def veil(t, v):
        u = v0 + 0.139 * v
        return (
            dress(t, u, 0.017 + 0.038 * sin(v * pi))
            + 0.097 * t**3 * sin(5 * v + i) * Z
            + 0.021 * Z * t**3
        )

    grid(
        26,
        13,
        lambda t, v: (
            veil(t, v),
            drape(t, v0 + 0.139 * v),
            uv(284 + 32 * v, 443 + 331 * t),
        ),
        panel,
        True,
    )
    tube(lambda t: veil(t, 0), 0.003, lambda t: drape(t, v0), linen, 25)
    gem(veil(1, 0), 0.018, drape(1, v0))
# Scaled bodice over a net of metallic embroidery.
for s in sides:
    for i in range(7):
        v = i / 6
        q = V(
            (
                s * (0.017 + 0.149 * v),
                -0.191 + 0.064 * v * v,
                1.56 - 0.047 * sin(pi * v),
            )
        )
        oval(
            q,
            0.032 * X,
            0.026 * Y,
            0.049 * Z,
            panel,
            torso,
            10,
            7,
            uv(422 + 37 * v, 216),
        )
        arc(
            [q - 0.023 * X, q - 0.039 * Z + 0.019 * F, q + 0.021 * X],
            0.003,
            torso,
            gilt,
            8,
        )
    for j in range(4):
        arc(
            [
                V((0.077 * s, 0.047, 1.707)),
                V((0.181 * s, -0.079, 1.694 - 0.014 * j)),
                V((0.109 * s, -0.166, 1.638 - 0.013 * j)),
                V((0, -0.218, 1.586 - 0.017 * j)),
            ],
            0.0038,
            torso,
            gilt,
            16,
        )
    for j in range(8):
        tube(
            lambda t: jerkin(0.29 + 0.267 * t, s * (1.359 * t + 0.301 * j), 0.011),
            0.0033,
            torso,
            gilt,
            15,
            4,
        )
for i in range(3):
    p = V((-0.226 - 0.036 * i, -0.193 + 0.046 * i, 1.123 + 0.079 * i))
    oval(p, 0.047 * X, 0.049 * Y, 0.071 * Z, panel, waist, 16, 11, uv(369, 379))
    arc([p + 0.013 * Z, p + 0.147 * Z], 0.016, waist, copper, 8)
    ring(p + 0.089 * Z, 0.028 * X, 0.028 * Y, 0.007, waist, gilt)
    gem(p - 0.04 * Y, 0.023, waist)
    arc(
        [p + 0.14 * Z, p + 0.167 * Z + 0.033 * X, V((-0.151, -0.102, 1.337))],
        0.004,
        waist,
        gilt,
        9,
    )


def feather(c, d, r, w, x, y, length, lit=False):
    across = Y.cross(d).normalized()

    def vane(t, v):
        return (
            c
            + t * d
            + across
            * r
            * (
                0.43 * sin(pi * t)
                + (2 * v - 1) * sin(pi * t) ** 0.61 * (1 + 0.081 * cos(63 * t + v * 2))
            )
            + Y * (0.013 * (2 * v - 1) ** 2 + 0.063 * sin(t * pi))
        )

    grid(
        14,
        6,
        lambda t, v: (vane(t, v), w, uv(x + 24 * (v - 0.5), y + length * t)),
        panel,
    )
    tube(
        lambda t: vane(t, 0.5) - 0.004 * Y,
        lambda t: 0.0052 * (1 - t * 0.937),
        w,
        gilt if lit else linen,
        17,
        4,
    )
    for u in [0.329, 0.616, 0.731]:
        for j in [0, 1]:
            arc(
                [vane(u, 0.5), vane(u + 0.06, j)],
                0.0015,
                w,
                gilt if lit else linen,
                3,
                4,
            )


for s in sides:
    w = group(f"Pinion.{s}")
    v = group(f"Flight.{s}")
    p = V((0.148 * s, 0.117, 1.578))
    q = V((0.57 * s, 0.236, 1.993 - 0.089 * s))

    def crest(t):
        return p.lerp(q, t) - 0.117 * sin(t * pi) * Z

    tube(crest, 0.042, w, panel, 21, 9, sampled(217 if s < 0 else 578, 134, 17, 25))
    if s < 0:
        for i in range(16):
            t = i / 15
            c = crest(t) + 0.031 * Z
            d = V((-0.047 - 0.137 * t, 0.132, -0.348 - 0.474 * t))
            feather(c, d, 0.104, w, 196, 138, 188)
            feather(c + 0.034 * F, 0.547 * d, 0.077, w, 219, 117, 124)
            feather(c + 0.064 * F, 0.316 * d, 0.061, w, 179, 148, 81, True)
        for i in range(16):
            t = i / 15
            c = q + V((-0.246 * sin(1.369 * t), 0.052 * t, -0.647 * t**1.409))
            d = V((-0.271 + 0.302 * t, -0.009, -0.521 - 0.528 * t))
            feather(c, d, 0.093, v, 147, 186, 268)
            feather(c + 0.022 * F, 0.621 * d, 0.076, v, 166, 161, 133)
    else:
        for j in range(5):

            def teardrop(t, u):
                a = (u + j) / 5
                return (
                    crest(a) - 0.243 * t * Z * (1 - 0.564 * sin(u * pi)) + 0.092 * t * Y
                )

            grid(
                12,
                9,
                lambda t, u: (teardrop(t, u), w, uv(541 + 33 * u, 171 + 29 * t)),
                panel,
            )
            tube(lambda t: teardrop(t, 0), 0.004, w, gilt, 9)

        def spur(t):
            return q + V((0.496 * sin(1.616 * t), 0.117 * t, -0.299 * t * t))

        tube(
            spur,
            lambda t: 0.042 * (1 - 0.71 * t),
            v,
            panel,
            29,
            9,
            sampled(721, 113, 32, 47),
        )
        for j in range(7):

            def sail(t, u):
                a = (u + j) / 7
                return spur(a) + V(
                    (
                        0.11 * t,
                        0.06 * t + 0.02 * sin(17 * u),
                        -(0.34 + 0.058 * sin(13 * a)) * t * (1 - 0.477 * sin(pi * u)),
                    )
                )

            grid(
                16,
                12,
                lambda t, u: (sail(t, u), v, uv(687 + 14 * j + 11 * u, 121 + 59 * t)),
                panel,
            )
            tube(lambda t: sail(t, 0), lambda t: 0.016 * (1 - 0.933 * t), v, rose, 14)
            bead(spur(j / 7), 0.017, v, rose)
        arc(
            [spur(1), spur(1) + 0.114 * X - 0.196 * Z, spur(1) + 0.052 * X - 0.399 * Z],
            lambda t: 0.024 * (1 - t),
            v,
            rose,
            19,
        )


# Salt staff and its free chain hang from the loose hand.
def chain(a, b, n, w, pitch=0.009):
    d = (b - a) / n
    for j in range(n):
        p = a + (j + 0.5) * d
        ring(p, d * 0.709, pitch * (X if j % 2 else Y), pitch * 0.269, w, gilt, 9, 4)


w = group("Hand.-1")
h = arms[-1][2]
oval(h + 0.041 * F, 0.038 * X, 0.061 * Y, 0.053 * Z, skin, w)
for i in range(4):
    c = rod + 0.023 * (i - 1.5) * Z
    arc(
        [
            c - 0.011 * X + 0.037 * Y,
            c - 0.026 * X + 0.012 * F,
            c - 0.013 * X + 0.032 * F,
            c + 0.016 * X + 0.026 * F - 0.014 * Z,
        ],
        lambda t: 0.011 - 0.004 * t,
        w,
        skin,
        14,
        7,
    )
    oval(
        c + 0.017 * X + 0.032 * F - 0.013 * Z,
        0.005 * X,
        0.003 * Y,
        0.009 * Z,
        opal,
        w,
        9,
        5,
    )
arc(
    [h, h + 0.026 * X + 0.043 * F + 0.024 * Z, rod + 0.017 * X + 0.013 * F + 0.032 * Z],
    0.013,
    w,
    skin,
)
ring(rod + 0.039 * F, 0.038 * X, 0.026 * Z, 0.0038, w, gilt)
w = group("Loose")
a = rod + 0.04 * F
chain(a, a - 0.245 * Z, 13, w)
chain(a - 0.245 * Z, rod + 0.082 * F, 15, w)
gem(a - 0.257 * Z, 0.024, w)
w = group("Wand")
shaft = V((0.071, -0.117, -0.99))
tube(lambda t: rod + shaft * (1.189 * t - 0.34), 0.013, w, gilt, 29, 9)
for j in [-0.303, -0.178, 0.167, 0.398, 0.647, 0.806, 0.848]:
    q = rod + j * shaft
    ring(q, X * 0.024, Y * 0.024, 0.005, w, copper)
    bead(q, 0.024, w, gilt)
for j in range(48):
    c = (
        rod
        + rand(0.699, 0.861) * shaft
        + rand(-0.044, 0.044) * X
        + rand(-0.039, 0.039) * Y
    )
    oval(c, 0.018 * X, 0.017 * Y, 0.026 * Z, opal, w, 5, 4)
gem(rod - 0.333 * shaft, 0.037, w)
# Three fingers just curl over the upper arc. The fourth extends.
w = group("Hand.1")
h = arms[1][2]
oval(h + 0.036 * X + 0.021 * F, 0.06 * X, 0.038 * Y, 0.033 * Z, skin, w)
for i in range(4):
    c = hook + X * (i - 1.5) * 0.023
    p = c + 0.042 * Z
    arc(
        [
            h + 0.041 * X + 0.024 * F,
            p + 0.031 * Z,
            p + 0.019 * F,
            p + 0.018 * F - 0.023 * Z + X * 0.018 * (i == 3),
        ],
        lambda t: 0.011 - 0.005 * t,
        w,
        skin,
        13,
        7,
    )
    oval(
        p + 0.022 * F - 0.016 * Z + X * 0.016 * (i == 3),
        0.005 * X,
        0.003 * Y,
        0.009 * Z,
        opal,
        w,
        9,
        5,
    )
arc(
    [h, h + 0.043 * X + 0.019 * F - 0.027 * Z, hook + 0.038 * Z + 0.014 * Y],
    0.012,
    w,
    skin,
)
w = group("Ring")
ring(hook, 0.046 * X, 0.046 * Z, 0.005, w, gilt, 34)
chain(hook - 0.043 * Z, pivot, 9, w)
w = group("Beam")
arc([pivot - 0.221 * X, pivot + 0.221 * X], 0.006, w, gilt)
gem(pivot, 0.041, w)
for j in range(12):
    a = tau * j / 12
    d = sin(a) * X + cos(a) * Z
    arc(
        [pivot + 0.032 * d, pivot + 0.059 * d], lambda t: 0.005 * (1 - t), w, gilt, 4, 4
    )
bone = finish("Old enamel", (0.713, 0.533, 0.349), 0.041, 0.294)
for s in sides:
    w = group(f"Pan.{s}")
    pin = pivot + s * 0.191 * X
    ring(pin, 0.015 * X, 0.015 * Z, 0.004, w, gilt)
    c = pin - 0.337 * Z
    for j in range(3):
        a = tau * j / 3 + 0.394
        chain(pin - 0.012 * Z, c + 0.132 * (X * sin(a) + Y * cos(a)), 17, w, 0.006)

    def dish(t, v):
        return (
            c
            + 0.132 * sin(t * pi * 0.5) * (X * cos(v * tau) + Y * sin(v * tau))
            - 0.067 * Z * cos(t * pi * 0.5)
        )

    grid(
        9,
        31,
        lambda t, v: (dish(t, v), w, uv(666 + 21 * sin(v * 13), 451 - 23 * t)),
        panel,
    )
    ring(c, 0.132 * X, 0.132 * Y, 0.006, w, gilt, 29, 7)
    for j in range(7):
        tube(lambda t: dish(t, j / 7), 0.0028, w, gilt, 9, 4)
    bead(c - 0.071 * Z, 0.009, w, gilt)
    # A bifurcated root supports a four-cusped tooth in each dish.
    for j in sides:
        p = c + 0.021 * j * X
        arc(
            [p - 0.043 * Z, p + 0.029 * Z, p + 0.075 * Z],
            lambda t: 0.008 + 0.013 * t,
            w,
            bone,
            12,
            8,
        )
        for k in sides:
            oval(
                p + 0.013 * k * Y + 0.072 * Z,
                0.024 * X,
                0.021 * Y,
                0.029 * Z,
                bone,
                w,
                12,
                8,
            )
    for j in range(13):
        q = c + rand(-0.06, 0.06) * X + rand(-0.057, 0.057) * Y - 0.037 * Z
        oval(q, 0.012 * X, 0.011 * Y, 0.022 * Z, opal, w, 5, 4)
# Outward burst of salt shards with an echo of the weighing beam.
w = group("Salt")
glint = finish("White verdict", (0.955, 0.731, 0.481), 0.29, 0.343, 1.374)
for i in range(24):
    a = tau * i / 24
    d = sin(a) * X + cos(a) * Z
    oval(
        pivot + 0.271 * d,
        0.016 * d.cross(F),
        0.014 * Y,
        (0.111 if i % 2 == 0 else 0.052) * d,
        glint,
        w,
        5,
        5,
    )
ring(pivot, 0.193 * X, 0.193 * Z, 0.005, w, glint, 29)
arc([pivot - 0.307 * X, pivot + 0.307 * X], 0.009, w, glint)
mesh.finish("Pella Salt • The Tithe in Teeth")


counts = dict(Idle=114, Move=44, Attack=94, Hit=27, Victory=109, Yield=83)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    brace = cue(1, 14, 18, 34)
    lift = cue(9, 27, 29, 45)
    show = cue(29, 42, 49, 77)
    settle = cue(44, 61, 66, 87)
    hit = beat("Hit", 0, 0.264, 0.281, 0.814)
    back = beat("Hit", 0.291, 0.619, 0.64, 1)
    salute = beat("Victory", 0.035, 0.387, 0.623, 0.943)
    search = beat("Victory", 0.303, 0.523, 0.725, 0.98)
    kneel = beat("Yield", 0.038, 0.894)
    bow = beat("Yield", 0.31, 0.96)
    breath = sin(p)
    offset = V(
        (
            0.01 * breath
            + 0.044 * step * cos(p)
            - 0.073 * brace
            + 0.047 * show
            - 0.083 * hit,
            -0.012 * breath + 0.053 * brace - 0.155 * show + 0.071 * hit,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.052 * show
            - 0.081 * hit
            - 0.097 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.173 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 1.296)))
    turn = Q(
        Z,
        0.088 * breath
        + 0.126 * step * sin(p)
        + -0.163 * brace
        + 0.094 * show
        + 0.16 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.208 * show
        - 0.334 * hit
        + 0.166 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.149
            + 0.067 * breath
            + 0.329 * brace
            - 0.317 * show
            - 0.26 * lift
            + 0.443 * search
            - 0.488 * hit,
        )
        @ Q(
            X,
            -0.148
            + 0.032 * sin(p * 2)
            + 0.281 * brace
            - 0.116 * show
            + 0.123 * settle
            + 0.17 * back
            - 0.207 * salute
            + 0.416 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.043
                    + 0.036 * sin(p + s)
                    + 0.061 * step
                    + 0.063 * kneel
                    + 0.044 * hit
                ),
            )
            @ Q(
                X,
                -0.021
                + 0.023 * cos(p + s)
                + 0.098 * step
                + 0.161 * show
                + 0.086 * kneel,
            ),
        )
        key(
            f"Lock.{s}",
            Q(X, 0.057 * sin(2 * p + s) - 0.051 * hit + 0.184 * show + 0.089 * step)
            @ Q(Y, 0.067 * cos(p + s)),
        )
        start = chest + turn @ (a - chest)
        vane = (
            0.156 * breath
            + 0.233 * step * sin(2 * p)
            + 0.423 * lift
            + 0.272 * brace
            - 0.216 * show
            + 0.513 * salute
            - 0.162 * bow
            - 0.133 * hit
        )
        key(
            f"Pinion.{s}",
            Q(Y, -s * vane * 0.68)
            @ Q(Z, s * (0.127 + 0.067 * sin(p) + 0.212 * show + 0.147 * salute)),
        )
        key(
            f"Flight.{s}",
            Q(
                Y,
                -s
                * (vane * 0.76 + 0.256 * show + 0.179 * settle + 0.078 * sin(p - 0.28)),
            ),
        )
        if s > 0:
            move = V(
                (
                    0.033 * breath
                    - 0.064 * brace
                    + 0.146 * lift
                    - 0.236 * show
                    - 0.181 * settle
                    - 0.136 * hit
                    - 0.012 * bow,
                    -0.064 * step * cos(p)
                    - 0.073 * breath
                    - 0.366 * show
                    - 0.172 * lift
                    - 0.117 * settle
                    + 0.112 * hit,
                    0.046 * sin(2 * p)
                    + 0.024 * step
                    - 0.143 * brace
                    + 0.268 * lift
                    - 0.053 * show
                    - 0.319 * settle
                    + 0.218 * salute
                    - 0.271 * bow,
                )
            )
            rotation = Q(Z, -0.179 * breath - 0.312 * show + 0.197 * lift)
            hand = rotation
        else:
            move = V(
                (
                    0.086 * brace
                    - 0.104 * lift
                    + 0.186 * show
                    + 0.031 * settle
                    + 0.098 * bow,
                    0.057 * step * cos(p)
                    + 0.038 * breath
                    - 0.411 * show
                    - 0.064 * lift
                    - 0.194 * bow,
                    0.032 * breath
                    + 0.071 * brace
                    + 0.234 * lift
                    + 0.561 * show
                    + 0.082 * settle
                    + 0.401 * salute
                    + 0.049 * bow
                    + 0.339 * hit,
                )
            )
            rotation = Q(
                Y,
                0.103 * breath
                + 0.053 * step
                - 0.179 * lift
                - 0.261 * show
                + 0.126 * hit,
            ) @ Q(X, -0.133 - 0.962 * show - 0.412 * lift - 0.227 * brace - 0.319 * hit)
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.813 + Y * 0.193 - Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        if s > 0:
            origin = target + offset + rotation @ (hook - h)
    key("Wand")
    key(
        "Loose",
        Q(X, 0.316 * breath - 0.253 * step + 0.317 * show + 0.293 * lift - 0.291 * hit)
        @ Q(Y, 0.206 * sin(2 * p)),
    )
    tilt = Q(
        X, 0.086 * sin(p * 2) + 0.214 * step * cos(p) - 0.186 * show + 0.097 * lift
    ) @ Q(Y, 0.067 * breath + 0.114 * brace - 0.219 * show)
    balance = Q(
        Y,
        0.271 * sin(p * 2)
        + 0.206 * brace
        - 0.251 * lift
        + 0.252 * show
        - 0.286 * salute,
    )
    key("Ring", hand.inverted() @ tilt)
    key("Beam", tilt.inverted() @ balance)
    for s in sides:
        sway = Q(
            X,
            0.072 * sin(2 * p + 0.516 * s)
            + 0.172 * step * cos(p)
            - 0.138 * show
            + 0.091 * hit,
        )
        key(f"Pan.{s}", balance.inverted() @ sway)
    key("Nimbus", Q(Y, 0.097 * breath + 0.674 * lift + 0.311 * search))
    flight = cue(38, 54, 67, 89)
    size = cue(34, 49, 57, 69)
    point = (origin + tilt @ (pivot - hook)).lerp(
        V((0.098, -2.133, 1.123)), flight
    ) + 0.179 * sin(pi * flight) * Z
    key("Salt", Q(Y, 2 * p), point - pivot - offset)
    b = rig.pose.bones["Salt"]
    b.scale = (size + 0.0001,) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
