"""Mayor Sile Rusk • Chimney Elected. Blender 4.3 -- model.glb."""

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
    "Mayor Sile Rusk",
    bpy.data.armatures.new("Chimney Elected"),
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
rng = random.Random(7721)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.921))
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
    shoulder = V((s * 0.229, 0, 1.607))
    elbow = V((s * 0.296, -0.041, 1.285))
    wrist = V((-0.377, -0.226, 1.122)) if s < 0 else V((0.364, -0.203, 1.112))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
stamp = V((0.171, -0.249, 1.104))
pendant = stamp - 0.138 * Z + 0.034 * F
joint("Seal", stamp, pendant, "Root")
joint("Latch", pendant, pendant - 0.133 * Z, "Seal")
for j in range(5):
    p = V(((j - 2) * 0.081, -0.24 + 0.012 * (j - 2) ** 2, 1.479 + 0.022 * (j - 2) ** 2))
    joint(f"Vote.{j}", p, p - 0.178 * Z, "Chest")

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


# Grey herringbone. Warp changes direction at every second warp stripe,
# interrupted by plucked threads and scattered graphite flecks.
import numpy as np

panel = mesh.front = finish("Drowned silk", (0.076, 0.063, 0.065), rough=0.88)
panel.use_nodes = True
graph = panel.node_tree
tex = graph.nodes.new("ShaderNodeTexImage")
wool = bpy.data.images.new("The dark shore", width=384, height=384)
v, u = np.mgrid[:384, :384]
pile = 0.043 * np.cos((np.abs(u % 24 - 12) + v) * tau / 6) + 0.023 * np.sin(
    u * pi * 0.5
)
flock = np.random.default_rng(1046).normal(0, 0.062, (384, 384))
rgba = np.ones((384, 384, 4), np.float32)
rgba[:, :, :3] = np.clip(
    (0.387 + pile + flock)[:, :, None] * [0.723, 0.681, 0.652], 0, 1
)
wool.pixels.foreach_set(rgba.ravel())
wool.pack()
tex.image = wool
graph.links.new(tex.outputs[0], graph.nodes["Principled BSDF"].inputs["Base Color"])

sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Harbour ice", (0.103, 0.064, 0.03), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.084, 0.039, 0.017))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return x / 64, y / 96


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


skin = finish("Salt skin", (0.397, 0.204, 0.129))
blush = finish("Warm ochre", (0.298, 0.147, 0.096))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.051, 0.022, 0.009))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.167, 0.138, 0.105))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000501


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 42, -132, 74),
    (-242, 86, -98, 112),
    (-207, 124, -67, 149),
    (-173, 143, -39, 175),
    (-121, 157, -18, 195),
    (-79, 169, -3, 213),
    (-41, 177, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 154, 17, 197),
    (228, 119, 23, 144),
    (267, 67, 24, 84),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to Sile’s tapered jaw and lifted cheeks.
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
    f = -24 * g(x - 113, z + 62, 56, 42) + 11 * g(x - 132, z + 129, 53, 59)
    f += 18 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        24 * g(x, z - 16, 35, 72)
        + 31 * g(x, z + 38, 37, 62)
        + 27 * g(x, z + 85, 36, 39)
    )
    f -= 23 * g(x - 38, z + 96, 26, 19) + 12 * g(x, z + 104, 18, 14)
    f += 1.2 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 1 * g(x, z + 245, 7, 14) - 1 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.04 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 11 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 44, 29) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 24, 52
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 0.3 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.25 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.13 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    return (
        f
        - 2 * g(x, z + 22, 28, 77)
        - 13 * g(x - 36, z + 92, 19, 16)
        - 3 * g(x - 57, z - 45, 54, 17)
        + 5 * g(x - 125, z + 113, 37, 29)
    )


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.511 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Sile. Fine pores and liver spots wrap
# around the face, with a narrow warm ridge along the bridge and hooded orbit.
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


tone = np.random.default_rng(6201).normal(0.94, 0.043, (D, W))
tone += (
    0.079 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.32 * dapple(80, 2, 61, 39)
)
tone -= 0.081 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.001
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(170):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
tone -= 0.019 * dapple(76, -217, 135, 67) + 0.079 * dapple(113, -144, 46, 85)
for k in range(4):
    tone -= (
        0.144
        * dapple(125, -33, 45, 68)
        * np.exp(
            -(((z + 13 + 11 * k + 0.239 * (abs(x) - 123)) / (2.35 + k * 0.39)) ** 2)
        )
    )
tone -= 0.124 * dapple(93, -47, 41, 19) + 0.127 * dapple(112, -149, 23, 54)
tone -= 0.105 * dapple(58, -154, 19, 44)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.666, 0.474, 0.376]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Salt-bright skin", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Sile • warm cheeks", width=W, height=D)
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
oval(head - 0.201 * Z, 0.065 * X, 0.073 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (34 + 79 * u),
            -4 + 5 * u + f * (-14.2 + 28.6 * v + 4 * v * (1 - u)),
            3.1 + 8.8 * f,
        )

    colour = finish("Hazel " + str(s), (0.138, 0.093, 0.051), rough=0.88)
    colour.use_nodes = True
    layer = colour.node_tree
    eye_image = bpy.data.images.new("Honey iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.491) * 82
            dz = (v - 0.535) * 29 * sin(pi * u) ** 0.74 + 8 * (u - 0.491)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.051, 0.032, 0.024)
                if r < 8.7
                else (
                    (0.125, 0.072, 0.042)
                    if r < 9 or 16.8 < r < 18.8
                    else (
                        (0.292 + tint, 0.194 + tint, 0.111 + tint)
                        if r <= 16.8
                        else (0.497, 0.445, 0.371)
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
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.076
    grid(15, 44, lambda u, v: (aperture(u, v), H, (u, v)), colour)
    bead(aperture(0.491 - 0.047 * s, 0.731) + F * 0.00047, 0.00112, H, pearl)

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (11 if k else -13) * sin(pi * u), -0.27), v
            ) + 0.0011 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00144 if k else 0.00056,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 26 + i * 4.68
        z = 33 + 13 * sin(i * pi / 23) + s * 2 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 3 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00243 * (1.2 - t),
            H,
            rng.choice([hair, hair, whisker]),
            5,
            4,
        )
    tube(
        lambda t: facepos(s * (36 + 88 * t), 4 + 21 * sin(pi * t), 1.6),
        lambda t: 0.00084 * sin(pi * t),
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
    oval(facepos(s * 36, -104, 7), 0.0062 * X, 0.0033 * F, 0.0024 * Z, fold, H)
    ear = pt(s * 177, 11, -59)
    oval(ear, 0.019 * X, 0.014 * Y, 0.036 * Z, skin, H, 21, 15)
    T = (s * X + 0.29 * Y).normalized()
    U = V((s * 0.33, 0.941, 0.0))
    center = ear + 0.013 * T
    oval(center, 0.004 * T, 0.011 * U, 0.021 * Z, blush, H)
    arc(
        [
            center - 0.009 * U,
            center - 0.013 * U + 0.018 * Z,
            center + 0.005 * U + 0.031 * Z,
            center + 0.021 * U + 0.025 * Z,
            center + 0.019 * U - 0.004 * Z,
            center - 0.004 * U - 0.032 * Z,
        ],
        lambda t: 0.0037 + 0.002 * t,
        H,
        skin,
        24,
        8,
    )
    arc(
        [
            center + 0.006 * T - 0.019 * Z,
            center + 0.005 * T + 0.009 * U,
            center + 0.006 * T + 0.014 * Z,
        ],
        0.0028,
        H,
        skin,
    )


def mouth(u, v, k):
    x = 112 * (u - 0.5)
    z = (
        -168
        - 1.9 * abs(2 * u - 1) ** 2
        + 2.7 * sin(3 * pi * u) ** 2
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((19 if k else -23) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (7.8 + 4.6 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.301, 0.058, 0.039), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.512, 0.338, 0.277]) + grad * np.array(
    [-0.043, -0.081, -0.064]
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
tar = finish("Storm black", (0.022, 0.018, 0.015), 0.24, 0.46)
hemp = finish("Raw linen", (0.289, 0.191, 0.108))
sienna = finish("Russet thread", (0.136, 0.036, 0.018))
tarnish = finish("Weathered pewter", (0.245, 0.191, 0.138), 0.64, 0.49)
silver = finish("Quicksilver", (0.624, 0.658, 0.671), 0.82, 0.27)
jade = finish("Verdigris", (0.32, 0.172, 0.069), 0.43, 0.4)
bone = finish("Salt ivory", (0.49, 0.428, 0.335), 0.13, 0.47)
smoke = finish("Pepper", (0.066, 0.055, 0.046))
mercury = finish("Hollow pane", (0.215, 0.089, 0.041), 0.92, 0.119)
quartz = finish("Silver salt", (0.171, 0.463, 0.472), 0.5, 0.167, 0.52)
iron = finish("Blued iron", (0.069, 0.047, 0.043), 0.53, 0.376)
red = finish("Chimney lacquer", (0.225, 0.037, 0.024), 0.32, 0.446)
cream = finish("Parchment", (0.537, 0.352, 0.197), 0.037, 0.822)
ash = finish("Ash streak", (0.219, 0.176, 0.143), 0.05, 0.79)
wine = finish("Mantle", (0.132, 0.014, 0.012), 0.074, 0.833)
oval(head + 0.073 * Y + 0.038 * Z, 0.121 * X, 0.1 * Y, 0.117 * Z, hair, H, 29, 19)
oval(head + 0.133 * Y - 0.062 * Z, 0.102 * X, 0.079 * Y, 0.084 * Z, hair, H, 24, 15)
tube(lambda t: head - 0.223 * Z + 0.138 * t * Z, 0.071, torso, skin, 8, 25)


def gorget(t, v):
    a = v * tau
    return (
        X * (0.164 - 0.044 * t) * sin(a)
        + F * ((0.179 - 0.051 * t) * cos(a) + 0.018)
        + Z * (1.633 + 0.176 * t - 0.042 * cos(a))
    )


grid(14, 54, lambda t, v: (gorget(t, v), torso, (t, v)), iron)
for u in (0.069, 0.789, 0.963):
    tube(lambda v: gorget(u, v), 0.006, torso, brass, 54)
for i in range(24):
    oval(gorget(0.856, i / 24), X * 0.006, Y * 0.006, Z * 0.008, tarnish, torso, 9, 6)
# Sweep the two temples up and back into a braided knot.
for s in sides:
    for j in range(38):
        a = 2.42 * j / 38

        def sweep(t):
            phi = 12 * t + j * 0.396
            return head + V(
                (
                    s
                    * (
                        0.003 + 0.119 * sin(t * 2.1) * sin(a + 0.164) + 0.009 * sin(phi)
                    ),
                    (0.089 + 0.028 * sin(pi * t)) * cos(a)
                    - 0.012 * (1 - t)
                    + 0.091 * t**3
                    + 0.007 * cos(phi),
                    0.109
                    + 0.019 * sin(pi * 1.6 * t)
                    - 0.155 * t**2
                    + 0.013 * sin(2 * phi)
                    + 0.014 * cos(a),
                )
            )

        tube(
            sweep,
            lambda t: 0.013 * (1 - t**4) * (0.2 + 0.8 * sin(min(1, t * 3) * pi * 0.5))
            + 0.001,
            H,
            hair,
            34,
            7,
        )
        for k in (-1, 1):
            tube(
                lambda t: sweep(t) + s * 0.011 * X + 0.008 * Y * k,
                lambda t: 0.0018 * (1 - t**2),
                H,
                ash if (j + k) % 4 == 1 else whisker,
                34,
                4,
            )
    for j in range(9):

        def coil(t):
            a = t * 5.81 + 0.112 * j
            return head + V(
                (
                    s * (0.085 + 0.019 * cos(a)),
                    0.121 + 0.057 * sin(a) + 0.003 * j,
                    0.038 + 0.049 * cos(a) + 0.003 * j,
                )
            )

        tube(coil, 0.014, H, hair if j % 3 else whisker, 36, 7)
    p = head + 0.099 * s * X - 0.017 * Y - 0.047 * Z
    ring(p, 0.013 * X, 0.017 * Z, 0.003, H, brass)
    pinhead_s = p - 0.024 * Z
    oval(pinhead_s, 0.007 * X, 0.007 * Y, 0.012 * Z, red, H)
for j in range(14):

    def twist(t):
        return head + V(
            (
                0.09 * cos(t * 4 * pi + j * 0.37),
                0.17 + 0.018 * sin(4 * pi * t + j * 0.37),
                0.131 - 0.224 * t,
            )
        )

    tube(twist, lambda t: 0.011 - 0.005 * t, H, ash if j == 0 else hair, 44, 7)
for j in range(31):
    s = (-1) ** j

    def part(t):
        return head + V(
            (
                -0.014 + s * 0.126 * t + 0.011 * sin(7 * t + 0.1 * j),
                -0.087 + 0.0031 * j + 0.041 * t - 0.011 * sin(5 * t + j * 0.13),
                0.109
                + 0.039 * sin(pi * t)
                - 0.114 * t**2
                + 0.011 * sin(13 * t + j * 0.22),
            )
        )

    tube(part, lambda t: 0.008 * (1 - t**3) + 0.001, H, hair, 28, 7)
    tube(
        lambda t: part(t) + 0.007 * Z,
        lambda t: 0.0013 * sin(pi * t),
        H,
        ash if j % 2 else whisker,
        31,
        4,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.247, 0.182, 0.904),
            (0.213, 0.158, 1.087),
            (0.218, 0.178, 1.279),
            (0.228, 0.172, 1.411),
            (0.245, 0.19, 1.519),
            (0.231, 0.143, 1.608),
            (0.196, 0.121, 1.683),
            (0.097, 0.098, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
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
        uv(137 + 26 * sin(tau * v), 596 - 125 * u),
    ),
    panel,
)
# Lined mantle with a broken gold selvedge
for s in sides:

    def coat(t, a):
        width = 0.28 - 0.084 * sin(min(1, t * 1.4) * pi) + t**3 * 0.113
        depth = 0.219 - 0.021 * sin(t * pi) + 0.151 * t**3
        q = s * (0.002 + 0.052 * t + a * (3.03 - 0.159 * t))
        fold = 0.013 * sin(17 * q + 7 * t) + 0.008 * sin(38 * q - 3 * t)
        return (
            X * (width + fold) * sin(q)
            + F * ((depth + fold) * cos(q) + 0.013)
            + Z
            * (
                1.693
                - 1.164 * t
                + 0.079 * cos(2 * q) * t
                + 0.072 * sin(5 * q) * t**4
                - 0.018 * sin(15 * q) * t**5
            )
        )

    def lining(t):
        return (
            mix("Chest", "Root", ease((t - 0.219) / 0.199))
            if t < 0.419
            else mix("Root", f"Tail.{s}", ease((t - 0.42) / 0.302))
        )

    grid(52, 66, lambda t, v: (coat(t, v), lining(t), (t, v)), wine, s < 0)
    for k in (0.011, 0.973):
        tube(lambda t: coat(t, k), 0.005, lining, leather, 52, 6)
        stitch(lambda t: coat(t, k + 0.012), lining, thread, 56, 0.0018)
for j in range(4):
    ring(
        Z * (1.094 + j * 0.021) + F * 0.029,
        0.256 * X,
        0.229 * Y,
        0.019,
        waist,
        leather,
        34,
    )
for s in sides:
    for j in range(4):
        w = group(f"Arm.{s}")

        def plate(t, v):
            a = (v - 0.5) * 4.13
            return (
                arms[s][0]
                + X * s * (0.029 + 0.012 * j + (0.099 + 0.071 * t) * cos(a))
                + Y * (0.134 + 0.058 * t) * sin(a)
                + Z
                * (
                    0.112
                    - 0.062 * j
                    - 0.061 * t
                    - 0.052 * cos(a) * t
                    + 0.007 * sin(10 * a) * t
                )
            )

        grid(
            16, 44, lambda t, v: (plate(t, v), w, (t, v)), red if j % 2 else wine, s < 0
        )
        for k in (0.891, 0.982):
            tube(lambda t: plate(k, t), 0.004, w, tarnish if k > 0.9 else iron, 41)
        for k in range(9):
            p = plate(0.95, 0.05 + 0.112 * k)
            oval(p, 0.005 * X, 0.005 * Y, 0.006 * Z, brass, w, 7, 5)
    for k in range(4):
        p = V((s * (0.033 + 0.058 * k), -0.258 + 0.008 * k * k, 1.479 + 0.018 * k * k))
        oval(p, X * 0.027, Y * 0.013, Z * 0.031, tarnish, torso)
        ring(p + 0.012 * F, 0.019 * X, 0.021 * Z, 0.003, torso, brass)
for j in range(5):
    d = group(f"Vote.{j}")
    p = V(((j - 2) * 0.081, -0.24 + 0.012 * (j - 2) ** 2, 1.479 + 0.022 * (j - 2) ** 2))

    def ballot(t, v):
        return (
            p
            + X * (v - 0.5) * 0.078
            + F * (0.029 + 0.013 * sin(9 * t) + 0.012 * v)
            + Z * (-0.254 * t + 0.015 * sin(v * 17) * t**6)
        )

    grid(24, 12, lambda t, v: (ballot(t, v), d, (t, v)), cream if j % 2 else wine)
    for u in (0.041, 0.953):
        tube(lambda t: ballot(t, u), 0.003, d, tarnish, 22)
    for k in range(3):
        tube(
            lambda t: ballot(0.284 + 0.353 * t, 0.283 + 0.21 * k + 0.091 * cos(t * 5))
            + 0.004 * F,
            0.004,
            d,
            red if j % 2 else cream,
            17,
        )
sw = group("Seal")
kw = group("Latch")
p = stamp - 0.069 * Z + 0.027 * F
ring(stamp, X * 0.022, Z * 0.027, 0.007, sw, brass)
oval(p, 0.067 * X, 0.019 * Y, 0.071 * Z, red, sw, 27, 12)
for r in (0.044, 0.064):
    ring(p + 0.016 * F, X * r, Z * r, 0.004, sw, brass, 36)
for i in range(3):
    tube(
        lambda t: p
        + X * ((i - 1) * 0.016 + 0.006 * cos(5 * t))
        + 0.021 * F
        + Z * (0.048 * t - 0.026),
        0.004,
        sw,
        tarnish,
        19,
    )
ring(pendant, 0.031 * X, 0.031 * Z, 0.006, kw, brass, 24)
tube(lambda t: pendant - Z * (0.032 + 0.132 * t), 0.009, kw, brass)
for i in range(3):
    tube(
        lambda t: pendant - Z * (0.121 + 0.017 * i) + X * t * (0.024 + 0.008 * (i % 2)),
        0.007,
        kw,
        tarnish,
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
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(62 + 19 * sin(tau * v), 457 + 138 * u),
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
                0.081 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(133 + 26 * sin(tau * v), 688 - u * 51)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (123, 672))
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
        [0.069, 0.078, 0.081, 0.072, 0.071, 0.068, 0.061, 0.052, 0.037],
        lambda u, v: uv(
            48 + 24 * sin(tau * v),
            467 + 177 * u,
        ),
    )
    textile(a, 0.083 * X, 0.081 * Y, 0.072 * Z, group(upper), (75, 573))
    for i in [0.223, 0.314, 0.637, 0.728, 0.806, 0.868]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(84, 610 if i < 0.55 else 662, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)
    w = group(f"Hand.{s}")
    p = h - 0.037 * Z + 0.026 * F
    oval(p, 0.028 * X, 0.052 * Y, 0.065 * Z, skin, w, 18, 12)
    for i in range(4):
        q = p + Y * (i - 1.5) * 0.023 - 0.039 * Z
        end = (
            q - (0.106 - 0.014 * abs(1 - i)) * Z - 0.028 * s * X + (i - 1.5) * 0.011 * Y
        )
        arc(
            [q, q - 0.044 * Z - s * 0.006 * X, end],
            lambda t: 0.0123 - 0.005 * t,
            w,
            skin,
            14,
            9,
        )
        oval(end + s * 0.007 * X + 0.008 * Z, 0.003 * X, 0.006 * Y, 0.01 * Z, blush, w)
    arc(
        [p, p + 0.056 * F + 0.016 * Z - 0.028 * s * X, p + 0.074 * F - 0.053 * Z],
        0.014,
        w,
        skin,
        14,
    )
    oval(p, 0.031 * X, 0.056 * Y, 0.064 * Z, leather, w, 16, 11)
    for j in range(5):
        tube(
            lambda t: sleeve(0.168 + 0.069 * j, t),
            0.008,
            sw(0.168 + 0.069 * j),
            cream,
            26,
        )
    for j in range(4):
        tube(
            lambda t: sleeve(0.769 + 0.046 * j, t),
            0.013,
            sw(0.769 + 0.046 * j),
            wine,
            29,
        )
    for j in range(3):
        ring(h + 0.011 * j * Z, 0.046 * X, 0.049 * Y, 0.006, w, leather, 17)

mesh.finish("Smoke ballot")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 100, b / 100, c / 100, d / 100)

    step = float(name == "Move")
    brace = cue(3, 19, 24, 53)
    lift = cue(9, 26, 34, 56)
    show = cue(32, 51, 51.01, 84)
    settle = cue(57, 70, 83, 98)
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
            -0.012 * breath + 0.053 * brace - 0.128 * show + 0.071 * hit,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.052 * show
            - 0.081 * hit
            - 0.179 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.174 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 2.06)))
    turn = Q(
        Z,
        0.049 * breath
        + 0.126 * step * sin(p)
        + 0.374 * brace
        + -0.368 * show
        + 0.227 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.113 * show
        - 0.334 * hit
        + 0.163 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.094
            - 0.059 * breath
            - 0.233 * brace
            + 0.242 * show
            + -0.209 * lift
            - 0.531 * search
            + 0.195 * hit,
        )
        @ Q(
            X,
            -0.264
            + 0.048 * sin(p * 2)
            + 0.194 * brace
            - 0.135 * show
            + 0.219 * settle
            + 0.21 * back
            - 0.186 * salute
            + 0.429 * bow,
        ),
    )
    surge = cue(24, 52, 53, 78)
    key(
        "Seal",
        Q(
            X,
            -0.213 * cos(p)
            - 0.074 * step
            + 0.144 * hit
            - 0.521 * surge
            - 0.313 * kneel,
        ),
    )
    key(
        "Latch",
        Q(
            Y,
            0.172 * sin(p)
            - 0.184 * step
            + 0.127 * brace
            - 0.462 * surge
            + 0.092 * hit
            + 0.209 * bow,
        )
        @ Q(X, -0.137 * cos(2 * p) - 0.281 * lift),
    )
    for j in range(5):
        key(
            f"Vote.{j}",
            Q(
                X,
                -0.174
                - 0.067 * sin(p + j)
                - 0.172 * step
                - 0.114 * brace
                - (0.34 + 0.082 * j) * surge
                - 0.127 * hit
                - 0.145 * salute
                - 0.087 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(Y, -s * (0.044 + 0.039 * sin(p + s) + 0.114 * step + 0.094 * kneel))
            @ Q(
                X,
                -0.066
                + 0.046 * cos(p + s)
                - 0.101 * step
                - 0.092 * show
                + 0.118 * kneel,
            ),
        )
        start = chest + turn @ (a - chest)
        target = h + V(
            (
                s * (0.056 + 0.015 * breath + 0.172 * brace - 0.154 * surge),
                -0.024 + 0.123 * s * step * cos(p) - 0.043 * brace,
                0.048 + 0.035 * breath + 0.119 * hit + 0.141 * salute,
            )
        )
        if s > 0:
            target += V(
                (
                    -0.193 * surge,
                    -0.773 * surge - 0.136 * lift,
                    0.599 * lift + 0.179 * surge + 0.261 * salute,
                )
            )
        else:
            target += V((0.31 * brace, -0.181 * show, 0.271 * brace + 0.255 * show))
        rotation = Q(
            X,
            -0.246
            + 0.047 * breath
            - 0.224 * step
            - (1.338 if s > 0 else 0.236) * surge
            - 0.217 * hit
            - 0.266 * salute,
        ) @ Q(Y, -s * (0.112 + 0.063 * breath + 0.19 * brace))
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.41 + Y * 0.41 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)


bake(rig, tuple(counts.values()), pose)
