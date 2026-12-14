"""Ansa Fan • The last breath. Blender 4.3 -- model.glb."""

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
    "Ansa Fan",
    bpy.data.armatures.new("Warden of summer air"),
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
    shoulder = V((s * 0.251, 0, 1.656))
    elbow = V((s * 0.296, -0.041, 1.285))
    wrist = V((-0.377, -0.226, 1.122)) if s < 0 else V((0.364, -0.203, 1.112))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
pane = V((0, 0.133, 1.53))
for s in sides:
    joint(
        f"Stole.{s}", chest + X * s * 0.145, chest + X * s * 0.145 - 0.482 * Z, "Root"
    )
    a = pane + X * s * 0.178
    b = a + X * s * 0.406 + Z * 0.403
    joint(f"Wing.{s}", a, b, "Chest")
    joint(f"Pinion.{s}", b, b + X * s * 0.37 - Z * 0.31, f"Wing.{s}")
pivot = arms[1][2] + F * 0.094 + X * 0.009 + Z * 0.031
ribs = 17


def ray(i):
    a = (i / 16 - 0.5) * 2.168
    return sin(a) * X + cos(a) * Z


for i in range(ribs):
    joint(f"Fan.{i}", pivot, pivot + 0.412 * ray(i), "Hand.1")
for s in sides:
    e = arms[s][1]
    joint(f"Drape.{s}", e, e - 0.419 * Z, f"Forearm.{s}")
joint("Plait", head + 0.099 * Y, head + 0.178 * Y - 0.427 * Z, "Head")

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
rgba[:, :, :3] = np.clip((0.647 + pile + flock)[:, :, None] * [1.08, 0.939, 0.74], 0, 1)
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


skin = finish("Salt skin", (0.55, 0.318, 0.195))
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
mm = 0.000458


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 42, -132, 74),
    (-242, 86, -98, 112),
    (-207, 119, -67, 149),
    (-173, 138, -39, 175),
    (-121, 150, -18, 195),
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


# Adapt the Reed Sisters face loft to Ansa’s tapered jaw and lifted cheeks.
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
    f = -23 * g(x - 113, z + 62, 56, 42) + 9 * g(x - 132, z + 129, 39, 46)
    f += 18 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        29 * g(x, z - 16, 22, 69)
        + 28 * g(x, z + 38, 22, 53)
        + 27 * g(x, z + 85, 31, 32)
    )
    f -= 23 * g(x - 38, z + 96, 26, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.69 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 11 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.2 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.25 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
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
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.412 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Ansa. Fine pores and liver spots wrap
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
    0.175 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.32 * dapple(80, 2, 61, 39)
)
tone -= 0.084 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.004
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(170):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
tone -= 0.019 * dapple(76, -217, 135, 67) + 0.175 * dapple(113, -144, 46, 85)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.796, 0.615, 0.501]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Salt-bright skin", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Ansa • weathered cheeks", width=W, height=D)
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
            -4 + 5 * u + f * (-11.8 + 23 * v + 4 * v * (1 - u)),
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
        x = 16 + i * 4.9
        z = 28 + 7 * sin(i * pi / 23) + s * 2 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 3 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00184 * (1.2 - t),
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
    oval(facepos(s * 36, -104, 7), 0.0073 * X, 0.0033 * F, 0.0024 * Z, fold, H)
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
        + sin(pi * u) * ((24 if k else -26) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (10.8 + 6.6 * sin(pi * v) - 7.6 * v**3))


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
rgba[:, :, :3] = np.array([0.384, 0.237, 0.189]) + grad * np.array(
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
# Loose dark curls and a thorn of horn over the torn ear.
oval(head + 0.031 * Y + 0.074 * Z, 0.088 * X, 0.095 * Y, 0.07 * Z, hair, H, 32, 20)
for i in range(157):
    a = i * tau / 157
    c = cos(a)
    h = 0.125 - 0.191 * (1 - c) / 2 + rand(-0.046, 0.008)
    r = rand(0.104, 0.134)

    def curl(u):
        t = a + 0.25 * sin(4 * u + i * 0.26) * u
        d = r * (0.22 + 0.8 * sin(u * 2.07)) + 0.009 * sin(13 * u + i * 0.34)
        return head + V(
            (
                d * sin(t),
                0.011 - d * cos(t),
                0.151 * (1 - u) + h * u + 0.022 * sin(5 * u + i * 0.52),
            )
        )

    tube(
        curl,
        lambda u: 0.0004 + 0.013 * (1 - u**3),
        H,
        rng.choice([wood, hair, whisker, hair]),
        15,
        6,
    )
    tube(
        lambda u: curl(u) + 0.009 * Z,
        0.00082,
        H,
        rng.choice([whisker, wood, floss]),
        16,
        4,
    )
halo = head + 0.172 * Y
ring(halo, 0.24 * X, 0.24 * Z, 0.003, H, brass, 80)
for i in range(24):
    d = cos(i * tau / 24) * X + sin(i * tau / 24) * Z
    arc(
        [halo + d * 0.214, halo + d * (0.289 if i % 3 == 0 else 0.259)],
        0.0021,
        H,
        brass,
    )
    bead(halo + 0.24 * d, 0.006, H, shine)
# Tight layered waves at the nape and over the crown.
for j in range(83):
    a = rand(-1.63, 1.63)

    def wave(t):
        angle = a + 0.212 * sin(t * 9 + j)
        rad = 0.119 * sin(2.21 * t) + 0.006 * sin(9 * t + j)
        return head + V(
            (
                rad * sin(angle),
                0.029 + rad * cos(angle),
                0.155 * cos(t * 2.29) + 0.015 * sin(9 * t + j * 0.21),
            )
        )

    tube(
        wave,
        lambda t: 0.001 + 0.012 * sin(pi * (0.12 + 0.88 * t)),
        H,
        rng.choice([whisker, wood, hair]),
        21,
        7,
    )
# Long ringlets fall behind the ears. Blend out head rotation gradually.
for s in sides:
    for j in range(33):
        a = 0.085 + rand(-0.03, 0.013)

        def lock(t):
            return head + V(
                (
                    s * (a + 0.039 * t + 0.012 * cos(24 * t + j)),
                    0.049 + 0.176 * t + 0.041 * sin(t * 8 + j * 0.61),
                    0.066 - 0.521 * t + 0.011 * sin(t * 19 + j),
                )
            )

        tube(
            lock,
            lambda t: 0.001 + 0.009 * (1 - t**5),
            lambda t: mix("Head", "Plait", ease(t * 3)),
            rng.choice([hair, wood, sable]),
            29,
            6,
        )
    p = head + X * s * 0.096
    arc([p, p + 0.011 * s * X - 0.047 * Z, p - 0.099 * Z], 0.002, H, brass, 12)
    oval(p - 0.105 * Z, 0.009 * X, 0.009 * Y, 0.017 * Z, pearl, H)
# A single ridged horn curves above her lifted cheek.
curve = [
    head + 0.077 * X + 0.055 * F + 0.052 * Z,
    head + 0.122 * X + 0.101 * F + 0.074 * Z,
    head + 0.158 * X + 0.089 * F + 0.133 * Z,
    head + 0.154 * X + 0.044 * F + 0.194 * Z,
]
tube(
    lambda t: path(curve, t),
    lambda t: 0.001 + 0.026 * (1 - t) ** 0.8 * (0.89 + 0.113 * cos(53 * t)),
    H,
    sienna,
    47,
    12,
)
for i in range(13):
    a = i * tau / 13
    d = cos(a) * X + sin(a) * Z
    arc([halo + d * 0.118, halo + d * 0.218], 0.0015, H, brass)
    bead(halo + d * 0.186, 0.008, H, pearl)
ring(halo, 0.183 * X, 0.183 * Z, 0.006, H, brass, 73)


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
for j in range(7):
    t = 0.21 + j * 0.081
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)


# Teal cassock fitted at the waist, split over the boots. An inlaid eye
# and the crack beneath it are repeated on the ivory bands of office.
def skirt(u, a):
    r = 0.237 + 0.194 * u + 0.019 * sin(a * 23 + u * 2.4)
    return V(
        (r * sin(a), -(r - 0.025) * cos(a), 1.255 - 0.974 * u + 0.046 * sin(7 * a) * u)
    )


def ww(u, a):
    return mix(
        "Root", "Tail." + str(1 if a < pi else -1), ease(2 * u) * ease(abs(pi - a) * 4)
    )


grid(
    37,
    136,
    lambda u, v: (
        skirt(u, 0.165 + v * (tau - 0.33)),
        ww(u, 0.165 + v * (tau - 0.33)),
        (v * 6, u * 2),
    ),
    panel,
    True,
)
for j in range(4):
    t = 0.943 + j * 0.014
    tube(
        lambda u: skirt(t, 0.165 + u * (tau - 0.33)),
        0.004,
        lambda u: ww(t, 0.165 + u * (tau - 0.33)),
        brass if j == 1 else jade,
        155,
    )


def emblem(p, r, w):
    ring(p, r * X, r * Z, 0.004, w, brass)
    bead(p, 0.012, w, shine)
    for j in range(8):
        d = cos(j * pi / 4) * X + sin(j * pi / 4) * Z
        arc([p, p + r * d], 0.002, w, brass, 4)


for i in range(13):
    a = 0.21 + i * 0.157
    s = (-1) ** i

    def fold_edge(t, u):
        angle = a + 0.068 * sin(t * 6 + i) + u * 0.229
        length = 0.796 + 0.083 * sin(a * 28) + 0.13 * u + 0.059 * sin(u * 15 + i) * u**4
        d = 0.274 + 0.246 * t + 0.023 * sin(t * 8 + u * 5 + i)
        return V((s * d * sin(angle), -d * cos(angle), 1.24 - t * length))

    w = group(f"Tail.{s}")
    grid(23, 13, lambda t, u: (fold_edge(t, u), w, (u, t)), linen if i % 3 else panel)
    tube(lambda t: fold_edge(t, 1), 0.003, w, brass, 29)
for i in range(33):
    t = i / 32
    p = V(
        (
            -0.312 + 0.517 * t,
            -0.231 - 0.182 * sin(t * pi),
            1.072 + 0.205 * t - 0.231 * sin(pi * t),
        )
    )
    ring(p, 0.018 * X, (Z if i % 2 else Y) * 0.012, 0.003, waist, brass)
p = V((-0.163, -0.334, 1.033))
oval(p, 0.064 * X, 0.058 * Y, 0.087 * Z, bronze, waist)
for i in range(9):
    a = i * tau / 9
    ring(
        p + X * 0.047 * sin(a) + Z * 0.059 * cos(a) + 0.044 * F,
        0.01 * X,
        0.011 * Z,
        0.003,
        waist,
        brass,
    )
for s in sides:
    for j in range(3):

        def flounce(t, u):
            a = t * tau
            r = 0.119 + 0.055 * u + 0.013 * cos(a * 9) * u
            return V(
                (
                    s * (0.246 + 0.017 * j) + r * cos(a),
                    r * sin(a),
                    1.753 - 0.049 * j - 0.092 * u + 0.022 * cos(5 * a) * u,
                )
            )

        grid(62, 9, lambda t, u: (flounce(t, u), torso, (t, u)), panel)
        tube(lambda t: flounce(t, 1), 0.004, torso, brass, 65)
    for j in range(3):
        tube(
            lambda t: V(
                (
                    s * (0.225 - 0.419 * t),
                    -0.128 - 0.119 * sin(pi * t),
                    1.707 - 0.39 * t - 0.032 * j,
                )
            ),
            0.012,
            torso,
            brass if j != 1 else leather,
            35,
        )
for j in range(5):
    p = V((0, -0.211 - 0.043 * sin(j * pi / 4), 1.68 - 0.107 * j))
    bead(p, 0.038, torso, pearl)
    ring(p, 0.049 * X, 0.049 * Z, 0.008, torso, brass)

for s in sides:
    w = group(f"Stole.{s}")

    def stole(t, v):
        return V(
            (
                s * (0.163 + 0.058 * t + 0.028 * sin(t * 5)) + (v - 0.5) * 0.147,
                -0.231 - 0.138 * t + 0.014 * sin(v * 9 + t * 3),
                1.229 - 0.879 * t + 0.024 * sin(v * pi),
            )
        )

    grid(24, 18, lambda u, v: (stole(u, v), w, (u, v)), bone, True)
    for v in (0.041, 0.113, 0.912, 0.963):
        tube(
            lambda t: stole(t, v), 0.003, w, brass if v < 0.1 or v > 0.96 else jade, 29
        )
    for t in (0.178, 0.563, 0.882):
        emblem(stole(t, 0.5) + F * 0.017, 0.041, w)
    for i in range(17):
        p = stole(1, (i + 0.5) / 17)
        arc([p, p - 0.082 * Z + 0.008 * Y], 0.0031, w, brass if i % 4 == 0 else bone, 5)
    top = [
        stole(0, 0.5),
        V((s * 0.156, -0.249, 1.491)),
        V((s * 0.164, -0.201, 1.643)),
        V((s * 0.159, 0, 1.762)),
        V((s * 0.144, 0.182, 1.612)),
        pane + 0.186 * Z + s * 0.151 * X,
    ]

    def bw(t):
        return mix("Root", "Chest", ease(t * 5))

    grid(
        51, 9, lambda t, v: (path(top, t) + X * (v - 0.5) * 0.148, bw(t), (t, v)), bone
    )
    for r in (-1, 1):
        tube(lambda t: path(top, t) + 0.066 * r * X, 0.006, bw, brass, 49)
    emblem(top[1] + 0.017 * F, 0.059, torso)
for j in range(6):
    tube(
        lambda t: V(
            (0.256 * sin(t * tau), -0.244 * cos(t * tau) - 0.011, 1.187 + 0.016 * j)
        ),
        0.012,
        waist,
        tar if j % 4 else brass,
        51,
        8,
    )
oval(V((0, -0.273, 1.231)), X * 0.079, F * 0.019, Z * 0.054, mercury, waist)
emblem(V((0, -0.295, 1.231)), 0.066, waist)
for s in sides:
    p = V((s * 0.165, -0.197, 1.632))
    oval(p, 0.053 * X, 0.019 * F, 0.042 * Z, brass, torso)
    ring(p + F * 0.017, X * 0.041, Z * 0.032, 0.0038, torso, bone)
    oval(p + F * 0.018, 0.021 * X, 0.007 * F, 0.021 * Z, jade, torso)
    arc(
        [p, p * 1.0 + F * 0.023 - Z * 0.073, p - F * 0.012 - Z * 0.108],
        0.005,
        torso,
        silver,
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
        [0.086, 0.096, 0.106, 0.095, 0.099, 0.087, 0.091, 0.087, 0.044],
        lambda u, v: uv(
            48 + 24 * sin(tau * v),
            467 + 177 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (75, 573))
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
    p = h + 0.045 * F + 0.014 * Z if s > 0 else h - 0.054 * Z + 0.026 * F
    oval(p, 0.028 * X, 0.052 * Y, 0.067 * Z, skin, w, 18, 12)
    for i in range(4):
        if s > 0:
            a = p + 0.021 * X + 0.022 * (i - 1) * Z
            b = p + 0.074 * F - 0.009 * X + 0.023 * (i - 1) * Z
            c = p + 0.058 * F - 0.011 * X + 0.024 * (i - 1) * Z
            arc(
                [a, a + 0.048 * F + 0.012 * X, b, c],
                lambda t: 0.012 - 0.005 * t,
                w,
                skin,
                14,
                8,
            )
        else:
            q = p + Y * (i - 1.5) * 0.024 - 0.037 * Z
            end = (
                q - (0.123 - 0.018 * abs(1 - i)) * Z + 0.034 * X + (i - 1.5) * 0.013 * Y
            )
            arc(
                [q, q - 0.046 * Z + 0.009 * X, end],
                lambda t: 0.013 - 0.006 * t,
                w,
                skin,
                14,
                9,
            )
            oval(end - 0.006 * X + 0.008 * Z, 0.003 * X, 0.006 * Y, 0.01 * Z, blush, w)
    arc(
        [
            p,
            p + 0.059 * F + 0.031 * Z - 0.028 * s * X,
            p + 0.069 * F + (0.022 if s > 0 else -0.069) * Z,
        ],
        0.014,
        w,
        skin,
        14,
    )
    for j in range(3):
        ring(
            p + 0.046 * Y + 0.012 * j * Y if s > 0 else h + 0.012 * j * Z,
            0.046 * X,
            0.057 * (Z if s > 0 else Y),
            0.005,
            w,
            brass,
        )

    # Gathered open sleeve. Its weighted fall remains vertical when the elbow rises.
    def gauze(t, u):
        d = sin(pi * u)
        return k + V(
            (
                s * (0.036 + 0.21 * u + 0.036 * t + 0.031 * sin(13 * u + 6 * t)),
                0.047 + 0.183 * t + 0.091 * sin(5 * u + 4 * t),
                -t * (0.591 + 0.12 * d + 0.104 * cos(11 * u)) + 0.018 * sin(9 * u),
            )
        )

    def hem(t):
        return mix(f"Forearm.{s}", f"Drape.{s}", ease(t * 2.9))

    grid(34, 28, lambda t, u: (gauze(t, u), hem(t), (t, u)), panel)
    for u in [0.018, 0.073, 0.925, 0.985]:
        tube(
            lambda t: gauze(t, u),
            0.004,
            hem,
            brass if u < 0.04 or u > 0.95 else bone,
            46,
        )


# Each ivory stay rotates about the pin in her palm. Keep the leaf pleated
# at half intervals, interpolating the neighboring ribs over the paper.
def leaf(i, t):
    return pivot + ray(i) * (0.157 + 0.315 * t) + F * (0.015 * cos(i * tau) + 0.022 * t)


def fw(i):
    j = min(15, int(i))
    return mix(f"Fan.{j}", f"Fan.{j+1}", i - j)


grid(21, 128, lambda t, u: (leaf(16 * u, t), fw(16 * u), (u * 3, t)), panel)
for j in range(17):
    w = group(f"Fan.{j}")
    arc(
        [pivot, leaf(j, 0), leaf(j, 1)],
        0.005 if j % 16 else 0.009,
        w,
        brass if j % 16 == 0 else bone,
        18,
        7,
    )
    bead(leaf(j, 0.884) + 0.007 * F, 0.008, w, brass)
    bead(leaf(j, 0.174) + 0.006 * F, 0.006, w, sienna)
for t in [0.017, 0.081, 0.938, 0.995]:
    tube(
        lambda u: leaf(u * 16, t) + 0.004 * F,
        0.003,
        lambda u: fw(u * 16),
        brass,
        128,
        4,
    )
for j in range(7):

    def iris(t):
        a = t * tau
        i = 8 + (2.5 - 0.19 * j) * cos(a)
        return leaf(i, 0.492 + (0.229 - j * 0.023) * sin(a)) + 0.006 * F

    tube(
        iris,
        0.003,
        lambda t: fw(8 + (2.5 - 0.19 * j) * cos(t * tau)),
        sienna if j % 3 else brass,
        64,
        5,
    )
bead(pivot, 0.023, group("Hand.1"), brass)

# One living wing with overlapping primaries. Only the ribs and small
# islands of membrane survive on the opposite side.
for s in sides:
    w = group(f"Wing.{s}")
    tip = group(f"Pinion.{s}")
    a = pane + s * X * 0.178
    b = a + s * 0.406 * X + Z * 0.403
    arc(
        [a, a + s * 0.204 * X + 0.088 * Z, b],
        lambda t: 0.074 - 0.039 * t,
        w,
        linen if s > 0 else leather,
        22,
        12,
    )
    ring(b, 0.057 * X, 0.057 * Z, 0.008, tip, brass)
    if s > 0:
        for row in range(4):
            for j in range(17):
                q = j / 16
                start = (
                    b
                    + X * (-0.302 + 0.779 * q)
                    + Z * (0.048 - 0.392 * q * q - 0.077 * row)
                    + F * row * 0.046
                )
                d = X * (0.185 - 0.115 * q) + Z * (-0.329 - 0.494 * q + 0.166 * row)

                def vane(t, u=0.5):
                    breadth = (
                        0.083
                        * sin(pi * t**0.667) ** 0.67
                        * (1 - 0.12 * cos(58 * t + u))
                    )
                    return (
                        start
                        + t * d
                        + X * ((2 * u - 1) * breadth - 0.034 * sin(t * pi))
                        + F * (0.049 * sin(pi * t) - 0.019 * (2 * u - 1) ** 2)
                    )

                grid(
                    19,
                    6,
                    lambda t, u: (vane(t, u), tip, (t, u)),
                    rng.choice([bone, linen, pearl, hemp]),
                )
                tube(vane, 0.002, tip, brass if j % 4 == 0 else bone, 17, 5)
        for j in range(34):
            t = j / 33
            q = path([a, a + s * 0.204 * X + 0.088 * Z, b], t)
            oval(
                q - 0.069 * Z + 0.043 * F,
                0.048 * X,
                0.048 * Y,
                0.117 * Z,
                linen if j % 3 else bone,
                w,
            )
    else:
        ruby = finish("Smoked vellum", (0.228, 0.061, 0.034), 0.11, 0.73)

        def spar(u, t):
            return b + V(
                (
                    (-0.668 * u + 0.161) * t + 0.049 * sin(pi * t),
                    -0.152 * t + 0.03 * sin(7 * u),
                    (0.267 * u - 1.093) * t + 0.121 * sin(pi * t),
                )
            )

        for i in range(6):
            tube(
                lambda t: spar(i / 5, t),
                lambda t: 0.022 * (1 - t) + 0.002,
                tip,
                bronze,
                22,
                8,
            )
            for t in (0.19, 0.41, 0.66):
                bead(spar(i / 5, t), 0.021 * (1 - t) + 0.004, tip, brass)
            if i < 5:

                def web(t, u):
                    length = (
                        0.92
                        - 0.088 * sin(pi * u)
                        - 0.11 * sin(pi * u) ** 2 * cos(17 * u) ** 6
                    )
                    return spar((i + u) / 5, t * length) + Y * 0.039 * sin(pi * u) * t

                grid(18, 25, lambda t, u: (web(t, u), tip, (t, u)), ruby)
                tube(lambda u: web(1, u), 0.004, tip, leather, 30)
        arc(
            [b, b + 0.041 * Z, b + 0.121 * Z - 0.079 * X],
            lambda u: 0.028 * (1 - u) + 0.001,
            tip,
            bone,
            16,
            10,
        )

mesh.finish("Seventeen folds")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 100, b / 100, c / 100, d / 100)

    step = float(name == "Move")
    brace = cue(3, 19, 24, 53)
    lift = cue(9, 26, 34, 56)
    show = cue(33, 52, 55, 84)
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
        + -0.377 * brace
        + 0.269 * show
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
            0.553
            - 0.092 * breath
            - 0.233 * brace
            + 0.242 * show
            + -0.209 * lift
            - 0.531 * search
            + 0.195 * hit,
        )
        @ Q(
            X,
            -0.213
            + 0.061 * sin(p * 2)
            + 0.194 * brace
            - 0.135 * show
            + 0.219 * settle
            + 0.21 * back
            - 0.186 * salute
            + 0.429 * bow,
        ),
    )
    surge = cue(28, 54.8, 55.01, 77)
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(Y, -s * (0.052 + 0.034 * sin(p + s) + 0.105 * step + 0.083 * kneel))
            @ Q(
                X,
                -0.055
                + 0.031 * cos(p + s)
                - 0.099 * step
                - 0.146 * show
                + 0.083 * kneel,
            ),
        )
        key(
            f"Stole.{s}",
            Q(
                Y,
                -s
                * (0.073 + 0.036 * breath + 0.174 * step + 0.13 * lift + 0.193 * kneel),
            )
            @ Q(
                X,
                -0.074 + 0.06 * cos(p + s) - 0.12 * step - 0.158 * show - 0.176 * kneel,
            ),
        )
        key(
            f"Wing.{s}",
            Q(
                Z,
                s
                * (
                    0.195
                    + 0.124 * sin(p + s)
                    + 0.39 * brace
                    - 0.405 * surge
                    + 0.29 * hit
                    + 0.39 * kneel
                ),
            )
            @ Q(
                Y,
                -s
                * (
                    (-0.544 if s > 0 else 0.107)
                    + 0.088 * breath
                    + 0.24 * lift
                    + 0.265 * salute
                    - 0.35 * bow
                ),
            ),
        )
        key(
            f"Pinion.{s}",
            Q(
                Z,
                s
                * (
                    0.192
                    + 0.099 * cos(p + s)
                    + 0.31 * step
                    + 0.433 * lift
                    - 0.418 * surge
                    + 0.51 * kneel
                ),
            )
            @ Q(
                Y,
                -s
                * (
                    -0.041
                    + 0.081 * cos(p)
                    + 0.27 * surge
                    + 0.139 * salute
                    - 0.097 * hit
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            target = h + V(
                (
                    0.209
                    + 0.044 * breath
                    + 0.11 * lift
                    - 0.587 * surge
                    - 0.23 * salute,
                    -0.302 - 0.041 * breath - 0.383 * surge,
                    0.701
                    + 0.034 * breath
                    + 0.221 * lift
                    - 0.128 * hit
                    + 0.164 * salute
                    - 0.243 * bow,
                )
            )
            rotation = (
                Q(Z, -0.18 + 0.332 * surge - 0.203 * brace)
                @ Q(X, 0.102 + 0.041 * breath + 0.248 * lift + 0.693 * surge)
                @ Q(Y, 0.111 + 0.32 * lift - 1.32 * surge)
            )
        else:
            target = h + V(
                (
                    -0.089 - 0.026 * breath - 0.124 * brace - 0.176 * surge,
                    -0.101 + 0.127 * step * cos(p) - 0.159 * brace,
                    0.107
                    + 0.064 * breath
                    + 0.252 * surge
                    + 0.097 * hit
                    + 0.174 * salute,
                )
            )
            rotation = Q(X, -0.238 + 0.066 * breath - 0.143 * step + 0.228 * hit) @ Q(
                Y, 0.192 + 0.052 * breath - 0.31 * surge
            )
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.41 + Y * 0.41 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        key(
            f"Drape.{s}",
            bottom.inverted()
            @ Q(
                X,
                0.035 * cos(p + s)
                + 0.273 * step
                + 0.15 * lift
                - 0.164 * hit
                + 0.093 * bow,
            )
            @ Q(Y, -s * (0.092 + 0.042 * breath + 0.211 * surge)),
        )
    key(
        "Plait",
        Q(X, 0.029 * cos(p) + 0.148 * step + 0.211 * hit - 0.118 * bow)
        @ Q(Y, 0.121 * breath + 0.209 * lift - 0.21 * surge),
    )
    opening = (
        0.768
        + 0.079 * breath
        - 0.484 * brace
        + 0.231 * surge
        - 0.362 * hit
        + 0.104 * salute
        - 0.55 * bow
    )
    for i in range(ribs):
        key(f"Fan.{i}", Q(Y, (i / 16 - 0.5) * 2.168 * (opening - 1)))


bake(rig, tuple(counts.values()), pose)
