"""Della Quorum • Recorder of the Unseated Cost. Blender 4.3 -- model.glb."""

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
    "Della Quorum",
    bpy.data.armatures.new("Standing rules"),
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
rng = random.Random(91336)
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
    shoulder = V((s * 0.219, 0, 1.656))
    elbow = V((s * 0.296, -0.041, 1.285))
    wrist = V((-0.332, -0.172, 1.049)) if s < 0 else V((0.332, -0.15, 1.049))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
knot = head + 0.109 * Y + 0.097 * Z
for i in range(4):
    p = knot - i * 0.135 * Z
    joint(f"Fall.{i}", p, p - 0.125 * Z, "Head" if not i else f"Fall.{i-1}")
debt = arms[-1][2] + X * (-0.065) + 0.057 * Z
for i in range(10):
    c = debt + i * 0.036 * F
    joint(f"Bond.{i}", c, c + 0.041 * F, "Root")
joint("Brooch", V((-0.118, -0.157, 1.58)), V((-0.118, -0.157, 1.61)), "Chest")

for s in sides:
    a = head + V((s * 0.094, 0.015, -0.052))
    joint(f"Curl.{s}", a, a - 0.094 * Z, "Head")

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

panel = mesh.front = finish("Maintenance twill", (0.076, 0.063, 0.065), rough=0.88)
panel.use_nodes = True
graph = panel.node_tree
tex = graph.nodes.new("ShaderNodeTexImage")
wool = bpy.data.images.new("Quarry twill", width=384, height=384)
v, u = np.mgrid[:384, :384]
pile = 0.043 * np.cos((np.abs(u % 24 - 12) + v) * tau / 6) + 0.023 * np.sin(
    u * pi * 0.5
)
flock = np.random.default_rng(1046).normal(0, 0.062, (384, 384))
rgba = np.ones((384, 384, 4), np.float32)
rgba[:, :, :3] = np.clip((0.269 + pile + flock)[:, :, None] * [1, 0.983, 1.041], 0, 1)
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


skin = finish("Salt skin", (0.217, 0.123, 0.077))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.014, 0.013, 0.019))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.167, 0.138, 0.105))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000492


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 44, -132, 74),
    (-242, 85, -98, 112),
    (-207, 115, -67, 149),
    (-173, 138, -39, 175),
    (-121, 153, -18, 195),
    (-79, 179, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the recorder’s narrow chin and broad temples.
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
        + 41 * g(x, z + 38, 27, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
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
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Della. Fine pores and liver spots wrap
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


tone = np.random.default_rng(8843).normal(0.94, 0.043, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.32 * dapple(80, 2, 61, 39)
)
tone -= 0.084 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.026
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(170):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
tone -= 0.019 * dapple(76, -217, 135, 67) + 0.108 * dapple(113, -144, 46, 85)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.563, 0.401, 0.312]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Salt-bright skin", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Della • weathered cheeks", width=W, height=D)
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
            s * (36 + 84 * u),
            -4 + 9 * u + f * (-11.8 + 29 * v + 5 * v * (1 - u)),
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
    oval(facepos(s * 26, -104, 7), 0.0053 * X, 0.0033 * F, 0.0024 * Z, fold, H)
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
    x = 145 * (u - 0.5)
    z = (
        -168
        - 1.9 * abs(2 * u - 1) ** 2
        + 2.7 * sin(3 * pi * u) ** 2
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((16 if k else -19) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (6.8 + 4.6 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.158, 0.047, 0.027), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.483, 0.313, 0.245]) + grad * np.array(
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
curls = [hair, wood, hair, whisker, sable]
# Iron-black hair pulled high in back. Strands separate over the pinnae,
# then break into thin flyaways at the corners of the jaw.
slate = finish("Slate", (0.043, 0.04, 0.046))
charcoal = finish("Soft carbon", (0.008, 0.007, 0.008))
strands = [slate, hair, hair, charcoal, charcoal]


def cap(u, v):
    a = v * tau
    z = 279 - (277 - 149 * cos(a) + 14 * cos(4 * a) + 6 * cos(11 * a)) * u
    w, y, d = section(z)
    return pt((w + 11) * sin(a), y - (d + 14) * cos(a), z + 9)


grid(28, 72, lambda u, v: (cap(u, v), H, (v, u)), hair)
oval(knot, 0.061 * X, 0.064 * Y, 0.051 * Z, hair, H)
for i in range(77):
    v = (i + 0.5) / 77
    a = v * tau
    side = 1 if sin(a) > 0 else -1
    pts = [
        cap(0.992, v) - 0.003 * Z,
        cap(0.671, v + side * 0.043),
        cap(0.291, v + side * 0.125),
        knot + 0.024 * Z + 0.027 * X * sin(a),
        knot,
    ]
    tube(
        lambda t: path(pts, t),
        lambda t: 0.0026 + 0.004 * sin(pi * t),
        H,
        rng.choice(strands),
        17,
    )
for i in range(56):
    a = i * tau / 56
    r = rand(0.022, 0.064)

    def lock(u):
        b = a + u * 1.83
        return knot + V(
            (
                r * sin(b) * (0.998 - 0.54 * u) + 0.038 * sin(7 * u),
                r * cos(b) + 0.113 * sin(pi * u) + 0.063 * u,
                -0.526 * u + 0.023 * cos(a) * u,
            )
        )

    def fw(u):
        d = min(3, u * 4)
        j = int(d)
        return mix(f"Fall.{j}", f"Fall.{min(j+1,3)}", d - j)

    tube(lock, lambda u: 0.011 * (1 - u**3) + 0.001, fw, rng.choice(strands), 32, 6)
for s in sides:
    for j in range(28):
        c = head + s * X * rand(0.071, 0.104)
        end = c + s * 0.025 * X + 0.113 * F - 0.193 * Z
        pts = [
            head + s * 0.003 * X + 0.101 * Z + 0.054 * F,
            head + 0.088 * F + 0.109 * Z + s * X * 0.053,
            c + 0.073 * F + 0.064 * Z,
            c + 0.061 * F,
            c + 0.051 * F - 0.055 * Z,
            c + 0.042 * F - 0.104 * Z,
            end,
        ]
        shift = V((rand(-0.009, 0.009), rand(-0.009, 0.013), rand(-0.007, 0.009)))

        def wave(t):
            return (
                path(pts, t)
                + shift
                + (0.011 * X * sin(t * 12 + s * j * 0.28) + 0.009 * Y * sin(t * 17 + j))
                * t
            )

        tube(
            wave,
            lambda t: 0.0027 * (1 - t * t) + 0.00061,
            lambda t: mix("Head", f"Curl.{s}", ease((t - 0.48) * 2)),
            rng.choice(strands),
            31,
            5,
        )
    for i in range(12):
        t = i / 12
        tube(
            lambda u: facepos(
                s * (39 + 82 * t + 4 * u), 12 + 3 * sin(t * pi) + 6 * u, 7 + 3 * u
            ),
            0.00041,
            H,
            hair,
            5,
            4,
        )
for s in sides:
    for j in range(26):
        v = rand(0.002, 0.165) * s
        p = cap(0.99, v) + 0.002 * F
        points = [
            p,
            p + V((s * 0.013, -0.002, 0.014)),
            head + V((s * 0.073, -0.069, 0.094)),
            head + V((s * 0.089, -0.051, 0.039)),
            head + V((s * 0.085, -0.074, -0.084)),
        ]
        tube(
            lambda t: path(points, t) + 0.005 * sin(pi * t * 3 + j) * X,
            lambda t: 0.0018 * sin(pi * t) + 0.00042,
            H,
            rng.choice(strands),
            19,
            4,
        )
# Part above the temples and hide the roots under the lifted crown.
for side in sides:
    for i in range(38):
        v = (i + 0.5) / 38
        p = head + V((side * 0.002, 0.092 * v - 0.067, 0.107 + 0.022 * sin(pi * v)))
        q = head + V(
            (
                side * (0.059 + 0.008 * sin(v * pi)),
                0.142 * v - 0.082,
                0.094 + 0.017 * sin(pi * v),
            )
        )
        end = head + V((side * 0.073, 0.152 * v - 0.057, 0.031))
        tube(
            lambda t: path([p, p.lerp(q, 0.38) + 0.013 * Z, q, end], t),
            lambda t: 0.0015 + 0.0018 * sin(t * pi),
            H,
            rng.choice(strands),
            17,
            5,
        )
# Comb fine sections along the scalp starting directly at the part.
for side in sides:
    for i in range(61):
        r = i / 60

        def comb(t):
            v = side * (0.002 + t * (0.228 + 0.156 * r))
            u = (0.871 - 0.807 * r) * (1 - t) + (0.828 + 0.128 * sin(3 * r)) * t
            c = cap(u, v)
            d = (c - head).normalized()
            return c + d * (0.001 + 0.006 * sin(pi * t) + 0.002 * sin(t * 5 + r * 8))

        tube(
            comb,
            lambda t: 0.0017 + 0.0015 * sin(pi * t),
            H,
            rng.choice([hair, charcoal, hair, slate]),
            28,
            5,
        )
        if i % 3 == 1:
            tube(lambda t: comb(t) + 0.0016 * F, 0.00047, H, slate, 25, 4)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.247, 0.182, 0.904),
            (0.213, 0.158, 1.087),
            (0.177, 0.139, 1.279),
            (0.228, 0.172, 1.411),
            (0.217, 0.167, 1.519),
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


# Two overlapping grey panels with raised welts along the slit.
def coat(t, u, s):
    a = 0.194 + 0.592 * (1 - t) ** 2 + (2.881 - 0.55 * (1 - t) ** 2) * u
    r = 0.217 + 0.099 * (1 - t) + 0.014 * sin(a * 19 + t * 4)
    return V(
        (
            s * r * sin(a),
            -(r - 0.02) * cos(a) - 0.022,
            1.229
            - 0.806 * (1 - t)
            + 0.169 * (1 - u) ** 2 * (1 - t)
            + 0.036 * sin(7 * a) * (1 - t),
        )
    )


def cw(t, s):
    return mix(f"Tail.{s}", "Root", ease((t - 0.67) * 3.04))


for s in sides:
    grid(
        36,
        51,
        lambda t, v: (coat(t, v, s), cw(t, s), uv(115 + v * 44, 524 - 67 * t)),
        panel,
        s < 0,
    )
    for v in (0, 0.019, 0.084, 0.566, 1):
        tube(
            lambda u: coat(u, v, s),
            0.0045,
            lambda u: cw(u, s),
            leather if v else tar,
            46,
        )
    for i in range(4):
        a = coat(0.721 + i * 0.061, 0.12, s)
        bead(a, 0.006, cw(0.721 + i * 0.061, s), brass)

    def collar(t, u):
        a = s * (3.142 * u)
        return V(
            (
                (0.108 + 0.029 * t) * sin(a),
                -(0.113 + 0.026 * t) * cos(a) - 0.011,
                1.63 + 0.163 * t - 0.066 * cos(a),
            )
        )

    grid(
        16,
        34,
        lambda t, u: (collar(t, u), torso, uv(135 + t * 52, 341 + u * 18)),
        panel,
        s < 0,
    )
    tube(lambda t: collar(1, t), 0.006, torso, tar, 33)
    stitch(lambda t: collar(0.941, t), torso, tarnish, 43)
    for i in range(7):
        t = 0.23 + i * 0.076
        bead(jerkin(t, s * 0.48, 0.007), 0.009, jw(t), brass)
    tube(
        lambda t: jerkin(0.201 + t * 0.69, 0.79 * s, 0.003),
        0.003,
        lambda t: jw(0.201 + t * 0.69),
        tar,
        32,
    )
for i in range(4):
    tube(
        lambda t: V(
            (
                0.096 * sin(t * tau),
                -0.098 * cos(t * tau) - 0.011,
                1.689 + i * 0.022 - 0.032 * cos(t * tau) + 0.01 * sin(t * tau * 3 + i),
            )
        ),
        0.017,
        torso,
        tar,
        61,
        11,
    )


def sash(t):
    return path(
        [
            V((-0.163, 0.121, 1.582)),
            V((-0.172, -0.029, 1.724)),
            V((-0.122, -0.176, 1.587)),
            V((0.022, -0.201, 1.393)),
            V((0.143, -0.16, 1.22)),
            V((0.195, -0.118, 1.146)),
        ],
        t,
    )


def sw(t):
    return mix("Chest", "Root", ease((t - 0.58) * 3))


grid(
    56,
    7,
    lambda t, u: (sash(t) + (u - 0.5) * (0.058 * X + 0.052 * Z), sw(t), (t, u)),
    leather,
)
for s in sides:
    tube(lambda t: sash(t) + s * (0.029 * X + 0.026 * Z), 0.005, sw, tar, 50)


def belt(t):
    return V((0.243 * sin(t * tau), -0.215 * cos(t * tau) - 0.022, 1.191))


grid(61, 6, lambda t, u: (belt(t) + Z * (u - 0.5) * 0.079, waist, (t, u)), tar, True)
for s in sides:
    tube(lambda t: belt(t) + 0.04 * s * Z, 0.0045, waist, leather, 53)
for i in range(22):
    p = belt(i / 22)
    bead(p, 0.008, waist, tarnish)
arc(
    [
        belt(0) + V((x, -0.005, z))
        for x, z in [
            (-0.044, -0.029),
            (0.046, -0.029),
            (0.046, 0.029),
            (-0.044, 0.029),
            (-0.044, -0.029),
        ]
    ],
    0.006,
    waist,
    brass,
    18,
)
p = V((0.226, -0.081, 1.094))
textile(p, 0.086 * X, 0.091 * Y, 0.107 * Z, waist, (161, 354))
oval(p + 0.057 * F, 0.094 * X, 0.034 * Y, 0.081 * Z, leather, waist)
bead(p + 0.091 * F, 0.014, waist, brass)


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
    p = h - 0.062 * Z + 0.008 * F
    oval(p, 0.032 * X, 0.059 * Y, 0.074 * Z, skin, w, 18, 13)
    for j in range(4):
        q = p + Y * (j - 1.5) * 0.026 - 0.038 * Z
        end = q - Z * (0.087 - 0.017 * abs(1 - j)) - 0.031 * s * X
        arc(
            [q, q - 0.029 * Z + 0.003 * s * X, q - 0.056 * Z - 0.009 * s * X, end],
            lambda u: 0.014 - 0.005 * u,
            w,
            skin,
            12,
            8,
        )
        oval(end + 0.007 * s * X + 0.009 * Z, 0.004 * X, 0.007 * Y, 0.009 * Z, blush, w)
        arc(
            [q + 0.018 * s * X, q + 0.029 * s * X + 0.054 * Z, h + 0.022 * s * X],
            0.002,
            w,
            skin,
        )
        if j == 2:
            ring(q - 0.03 * Z, X * 0.014, Y * 0.014, 0.003, w, brass)
    arc(
        [
            p + 0.024 * F + 0.03 * Z,
            p + 0.058 * F - 0.009 * s * X,
            p + 0.069 * F - 0.046 * Z - 0.019 * s * X,
        ],
        0.017,
        w,
        skin,
    )

    # Each sleeve carries three parallel conductors under four dated seals.
    for j in range(3):
        tube(
            lambda t: sleeve(0.106 + t * 0.814, 0.5 - s * 0.118 + (j - 1) * 0.034),
            0.0054,
            lambda t: sw(0.106 + t * 0.814),
            brass,
            44,
        )
    for j in range(4):
        u = (0.179, 0.53, 0.728, 0.863)[j]
        p = sleeve(u, 0.5 - s * 0.118)
        z = (sleeve(u + 0.001, 0.5 - s * 0.118) - p).normalized()
        side = (sleeve(u, 0.501 - s * 0.118) - p).normalized()
        normal = side.cross(z).normalized()
        p += normal * 0.009
        w = sw(u)
        oval(p, 0.032 * side, 0.033 * z, 0.009 * normal, tarnish, w, 20, 6)
        ring(p + normal * 0.006, side * 0.032, z * 0.033, 0.0024, w, brass)
        for k in range(j + 1):
            a = p + normal * 0.009 + side * (k - j / 2) * 0.008
            arc([a - 0.013 * z, a + 0.013 * z], 0.002, w, leather, 4)
w = group("Brooch")
p = V((-0.116, -0.186, 1.59))
oval(p, 0.043 * X, 0.012 * Y, 0.043 * Z, tar, w, 24, 8)
for r in (0.031, 0.044):
    ring(p + 0.012 * F, X * r, Z * r, 0.0031, w, tarnish, 32)
for i in range(12):
    bead(p + F * 0.012 + Q(Y, i * tau / 12) @ X * 0.038, 0.004, w, brass)
light = finish("Admitted vote", (0.74, 0.316, 0.092), 0.21, 0.32, 1.41)


# Ten weighted lengths unspool from the cuff. The seal closes at the far end.
def conduct(u):
    j = min(u * 9, 9)
    k = int(j)
    return mix(f"Bond.{k}", f"Bond.{min(k+1,9)}", j - k)


for i in range(3):

    def wire(u):
        return (
            debt
            + 0.324 * u * F
            + Q(Y, i * tau / 3 + u * 2.03) @ X * (0.019 + 0.027 * u)
        )

    tube(wire, 0.004, conduct, light if i == 0 else brass, 66)
    for j in range(10):
        bead(wire(j / 9), 0.007, conduct(j / 9), tarnish)
w = group("Bond.9")
p = debt + 0.324 * F
for r in (0.039, 0.051, 0.057):
    ring(p, r * X, r * Z, 0.004, w, light if r == 0.051 else brass, 33)
for i in range(13):
    bead(p + Q(Y, i * tau / 13) @ X * 0.048, 0.006, w, brass)
arc(
    [p + X * x + Z * z for x, z in [(-0.022, 0), (-0.006, -0.019), (0.023, 0.026)]],
    0.004,
    w,
    light,
)
mesh.finish("The expiring seal")
counts = dict(Idle=104, Move=44, Attack=92, Hit=31, Victory=102, Yield=83)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    step = float(name == "Move")
    brace = cue(3, 14, 21, 45)
    lift = cue(9, 24, 32, 47)
    show = cue(29, 49, 49.01, 72)
    settle = cue(49, 64, 74, 91)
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
        0.088 * breath
        + 0.126 * step * sin(p)
        + -0.377 * brace
        + 0.584 * show
        + 0.227 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.203 * show
        - 0.334 * hit
        + 0.163 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.033
            - 0.092 * breath
            - 0.233 * brace
            + 0.242 * show
            + -0.209 * lift
            - 0.531 * search
            + 0.195 * hit,
        )
        @ Q(
            X,
            -0.017
            + 0.036 * sin(p * 2)
            + 0.194 * brace
            - 0.135 * show
            + 0.219 * settle
            + 0.21 * back
            - 0.186 * salute
            + 0.429 * bow,
        ),
    )
    key(
        "Brooch",
        Q(
            Y,
            0.023 * breath
            - 0.346 * brace
            + 1.23 * show
            + 0.092 * step * sin(p)
            - 0.272 * hit
            - 0.851 * salute
            - 0.121 * bow,
        ),
    )
    for j in range(4):
        key(
            f"Fall.{j}",
            Q(
                X,
                0.046 * sin(p * 2 - j * 0.87)
                - 0.101 * lift
                + 0.113 * show
                + 0.141 * step
                - 0.138 * hit
                + 0.136 * bow,
            )
            @ Q(Y, 0.051 * sin(p - j * 0.87) + 0.103 * brace - 0.146 * show),
        )
    for s, (a, k, h) in arms.items():
        key(
            f"Curl.{s}",
            Q(
                X,
                0.066 * breath + 0.203 * hit - 0.134 * step - 0.173 * show + 0.13 * bow,
            )
            @ Q(Y, s * 0.096 * sin(p * 2)),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.037
                    + 0.034 * sin(p + s)
                    + 0.126 * step
                    + 0.18 * kneel
                    + 0.068 * hit
                ),
            )
            @ Q(
                X,
                -0.064 + 0.042 * cos(p + s) - 0.141 * step - 0.15 * show + 0.09 * kneel,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.024 * breath
                    - 0.24 * lift
                    + 0.313 * show
                    + 0.098 * hit
                    + 0.131 * salute,
                    0.079 * step * cos(p)
                    - 0.152 * lift
                    - 0.621 * show
                    - 0.176 * salute
                    - 0.153 * bow,
                    0.014 * breath
                    + 0.079 * step
                    + 0.633 * lift
                    + 0.453 * show
                    + 0.077 * hit
                    + 0.53 * salute
                    + 0.151 * kneel,
                )
            )
            rotation = Q(
                X,
                -0.088
                - 0.057 * breath
                - 0.739 * lift
                - 1.44 * show
                - 0.124 * hit
                - 2.02 * salute
                - 0.317 * kneel,
            ) @ Q(Y, 0.132 + 0.845 * lift + 0.175 * show + 0.876 * salute)
        else:
            move = V(
                (
                    0.025 * breath
                    - 0.279 * brace
                    + 0.241 * show
                    + 0.062 * hit
                    - 0.029 * salute,
                    -0.082 * step * cos(p)
                    - 0.226 * brace
                    + 0.188 * show
                    - 0.201 * salute
                    - 0.212 * bow,
                    0.033 * breath
                    + 0.059 * step
                    + 0.357 * brace
                    + 0.17 * show
                    + 0.179 * hit
                    + 0.166 * salute
                    + 0.105 * kneel,
                )
            )
            rotation = Q(
                X,
                -0.077
                - 0.061 * breath
                - 1.42 * brace
                + 0.155 * show
                - 0.161 * hit
                - 0.73 * salute
                - 0.33 * kneel,
            ) @ Q(Y, -0.211 + 0.763 * brace + 0.166 * show + 0.16 * salute)
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.76 + Y * 0.24 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        if s < 0:
            source = target + bottom @ (debt - h)
            for j in range(10):
                u = j / 9
                curl = sin(pi * u)
                reach = cue(26 + j * 1.18, 44 + j * 0.555, 49.01, 62 + j * 1.77)
                end = V((-0.034, -1.941, 1.418))
                pt = source + V(
                    (
                        -0.07 * curl + 0.025 * u * sin(p * 2 - j * 0.53),
                        -0.079 * u - 0.086 * curl,
                        0.156 * u - 0.104 * curl + 0.044 * u * cos(p - j * 0.36),
                    )
                )
                pt = pt.lerp(source.lerp(end, u) + curl * V((-0.076, 0, 0.083)), reach)
                key(
                    f"Bond.{j}",
                    Q(Z, 0.176 * sin(p - j * 0.36) - 0.463 * lift + 0.142 * show)
                    @ Q(
                        Y,
                        0.268 * breath
                        - 1.66 * lift
                        + 2.35 * show
                        + 0.58 * hit
                        - 0.631 * salute,
                    ),
                    pt - (debt + j * 0.036 * F),
                )


bake(rig, tuple(counts.values()), pose)
