"""Meret Spall • Engineer of the Service Dark. Blender 4.3 -- model.glb."""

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
    "Meret Spall", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(45108)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.039, 1.909))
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
    shoulder = V((s * 0.229, 0, 1.629))
    elbow = V((s * 0.361, -0.047, 1.296))
    wrist = V((s * 0.437, -0.138 + 0.023 * s, 0.997 + 0.034 * s))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
lamps = [V((0, -0.271, 1.526))]
for s in sides:
    a = arms[s][2]
    joint(f"Thumb.{s}", a + 0.029 * F, a + 0.029 * F - 0.067 * Z, f"Hand.{s}")
    joint(f"Ring.{s}", a - 0.061 * Z, a - 0.134 * Z, f"Hand.{s}")
    joint(f"Braid.{s}", head + 0.096 * s * X, head + 0.089 * s * X - 0.186 * Z, "Head")
    joint(
        f"Pouch.{s}",
        V((s * 0.139, -0.198, 1.171)),
        V((s * 0.143, -0.222, 0.936)),
        "Root",
    )
    for j in range(3):
        lamps.append(
            V((s * (0.199 + 0.024 * j), -0.211 - 0.018 * j, 1.513 - 0.263 * j))
        )


def lampMount(i):
    return "Chest" if i in (0, 1, 4) else "Root"


for i, p in enumerate(lamps):
    joint(f"Lamp.{i}", p, p + 0.087 * F, lampMount(i))
    joint(f"Corona.{i}", p + 0.041 * F, p + 0.122 * F, lampMount(i))
    joint(f"Tick.{i}", V((0, -0.283, 1.306)), V((0, -0.571, 1.306)), "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Service dark",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-meret_spall_night_engineer.webp",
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
eye = finish("Smoky quartz", (0.066, 0.039, 0.019), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.051, 0.029, 0.021))
leather = finish("Saddle hide", (0.043, 0.027, 0.018))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.287, 0.173, 0.083), 0.74, 0.333)
copper = finish("Wire", (0.106, 0.065, 0.033), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 556, 1 - y / 860)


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


skin = finish("Marble", (0.347, 0.204, 0.159))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.016, 0.011, 0.009))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.176, 0.123, 0.083), 0.18, 0.5)
sclera = finish("Ivory", (0.213, 0.192, 0.155))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000514


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 99, -98, 112),
    (-207, 129, -67, 149),
    (-173, 145, -39, 175),
    (-121, 154, -18, 195),
    (-79, 172, -3, 213),
    (-41, 177, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the engineer’s spare chin and deep eye sockets.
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
    f = -32 * g(x - 113, z + 62, 56, 42) + 25 * g(x - 132, z + 129, 39, 46)
    f += 29 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 36 * g(x, z + 38, 26, 52)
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
        f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 5.3 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.1 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Meret. Fine pores and liver spots wrap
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


tone = np.random.default_rng(5726).normal(0.931, 0.058, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.507 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.029
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(314):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.647, 0.511, 0.459]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
rind = (
    np.clip((-z - 74 + 14 * np.sin(x * 0.17) + 5 * np.sin(z * 0.21)) / 34, 0, 1)
    * np.clip((-x - 81 + 8 * np.cos(z * 0.11)) / 33, 0, 1)
    * np.clip(np.cos(a) * 3, 0, 1)
)
rind *= np.clip((z + 219 + 13 * np.cos(x * 0.159)) / 27, 0, 1)
pix[:, :, :3] += rind[:, :, None] * np.array([0.106, 0.162, 0.193])
complexion = finish("Calcifying skin", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Meret • weathered cheeks", width=W, height=D)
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
oval(head - 0.181 * Z, 0.076 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-11.6 + 29 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.482 + s * 0.021, 0.521)
    for r, d, m in [(0.0083, 0.0017, eye), (0.0047, 0.0028, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00137, H, pearl)
    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0026 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F, 0.0015 if k else 0.0007, H, fold, 25
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 27 + 27 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.002 * (1.1 - t),
            H,
            rng.choice([wood, hair, whisker]),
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
    oval(facepos(s * 28, -104, 1), 0.006 * X, 0.002 * F, 0.0021 * Z, umber, H)

    # One folded pinna per side, carved from rim to concha.
    def pinna(t, v):
        a = tau * v
        r = t * (1 + 0.091 * cos(3 * a))
        return pt(
            s * (178 + 33 * r * sin(a) + 13 * r * cos(a)),
            4 - 18 * r + 21 * r * sin(a) + 7 * sin(11 * t),
            -51 + 57 * r * cos(a),
        )

    grid(19, 33, lambda t, v: (pinna(t, v), H, (t, v)), skin)
    tube(lambda v: pinna(0.95, v), 0.0024, H, skin, 43, 6)
    tube(lambda v: pinna(0.6, v * 0.779) + 0.001 * F, 0.0016, H, blush, 23, 5)
    oval(pinna(0.22, 0.572), 0.004 * X, 0.002 * Y, 0.007 * Z, fold, H)


def mouth(u, v, k):
    x = 145 * (u - 0.5)
    z = (
        -168
        - 4 * abs(2 * u - 1) ** 2
        + ((6 if k else -8) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.613, 0.455, 0.427]) + grad * np.array(
    [-0.059, -0.124, -0.111]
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
tar = finish("Oxide", (0.014, 0.012, 0.013), 0.197, 0.603)
bone = finish("Porcelain", (0.551, 0.491, 0.453), 0.169, 0.479)
rock = finish("Day lime", (0.377, 0.332, 0.303), 0.159, 0.751)
silver = finish("Worn edge", (0.276, 0.232, 0.177), 0.737, 0.347)
iron = finish("Service iron", (0.081, 0.079, 0.077), 0.783, 0.349)
# Mineral bloom follows one side of the face, spreading out from a split near the jaw.
for j in range(136):
    x = rand(-153, -82)
    z = rand(-221, -91)
    width = section(z)[0]
    if abs(x) > 0.94 * width or z > -0.962 * x - 211:
        continue
    p = facepos(x, z, 1.49)
    r = rand(0.001, 0.004)
    oval(p, r * X, 0.0017 * F, 1.137 * r * Z, rng.choice([rock, rock, bone]), H, 6, 4)
for x, z in [(-111, -156), (-122, -62), (-94, -177)]:
    tube(
        lambda t: facepos(
            x + 29 * t + 4 * sin(17 * t), z - 56 * t + 6 * sin(11 * t), 2.34
        ),
        lambda t: 0.0011 * (1 - 0.90 * t),
        H,
        bone,
        19,
        4,
    )
for j in range(39):
    a = rand(-1.391, -0.067)
    p = head + V((0.076 * sin(a), -0.083 * cos(a), rand(-0.246, -0.137)))
    oval(p, 0.004 * X, 0.003 * Y, 0.006 * Z, rock, torso, 7, 4)
for j in range(5):
    x = -140 + 9 * j
    z = -93 - j * 11
    tube(
        lambda t: facepos(
            x + 39 * t + 7 * sin(11 * t + j), z - 64 * t + 5 * sin(17 * t + j), 1.831
        ),
        lambda t: 0.00161 * (1.047 - 0.817 * t),
        H,
        rock if j % 2 else bone,
        25,
        5,
    )

# The centre part is pulled into a knot behind a sprung goggle strap.
umberveil = finish("Walnut shine", (0.056, 0.031, 0.022), rough=0.857)


def dome(a, t, r=0):
    z0 = 137 * cos(a) + 23 * cos(a * 2) + 7
    z = z0 + (282 - z0) * t
    w, y, d = section(z)
    p = pt(w * sin(a), y - d * cos(a) * abs(cos(a) + 1e-8) ** (-0.214), z)
    return p + (0.011 + r) * (p - head).normalized()


grid(27, 69, lambda t, v: (dome(v * tau, t), H, (v, t)), hair)
bun = head + 0.113 * Y + 0.063 * Z
oval(bun, 0.092 * X, 0.081 * Y, 0.089 * Z, hair, H, 29, 17)
for j in range(47):
    a = j * tau / 47
    tube(
        lambda t: bun
        + 0.091
        * (
            sin(t * pi) * (X * cos(a + t * 1.658) + Z * sin(a + t * 1.658))
            + 0.899 * cos(t * pi) * Y
        ),
        0.006,
        H,
        umberveil if j % 4 == 0 else hair,
        23,
        6,
    )
for s in sides:
    w = group(f"Braid.{s}")
    for j in range(54):
        a = (j + 0.2) / 54

        def wave(t):
            return (
                path(
                    [
                        dome(s * 0.148, a * 0.844 + 0.043),
                        dome(s * 0.913, a * 0.807 + 0.039, 0.005),
                        dome(s * 1.84, 0.276 + a * 0.601, 0.009),
                        dome(s * 2.77, 0.211 + a * 0.439),
                        bun,
                    ],
                    t,
                )
                + 0.003 * X * sin(12 * t + j)
                + 0.005 * Z * sin(16 * t + j)
            )

        tube(
            wave,
            lambda t: 0.0048 * (0.86 + 0.17 * sin(11 * t + j)),
            H,
            rng.choice([hair, hair, umberveil]),
            23,
            5,
        )
    for j in range(26):
        a = rand(0.011, 0.064)
        f = rand(0.009, 0.054)
        p = rand(0, tau)
        c = head + 0.079 * s * X + V((0, -0.057 + a, 0.089))
        d = head + 0.11 * s * X + V((0, -0.041 - 0.668 * f, 0.009))
        e = head + 0.103 * s * X + V((0, -0.027 - 0.731 * f, -0.067))
        g = head + 0.111 * s * X + V((0, -0.019 - 0.781 * f, -0.092 - 2.1 * a))
        tube(
            lambda t: path([c, d, e, g], t)
            + (0.004 + 0.007 * t) * sin(11 * t + p) * X
            + 0.009 * cos(13 * t + p) * Y,
            lambda t: 0.0036 * (1.043 - t),
            lambda t: mix("Head", f"Braid.{s}", ease(t / 0.74)),
            rng.choice([hair, hair, umberveil]),
            21,
            5,
        )

lens = finish("Night glass", (0.016, 0.026, 0.039), 0.593, 0.149)
# Two open wire loops surround the smoky lenses. The flat straps buckle under the bun.
for s in sides:
    a = head + 0.048 * s * X + 0.125 * Z + 0.094 * F
    n = (F + 0.47 * Z + 0.279 * s * X).normalized()
    u = Z.cross(n).normalized()
    v = u.cross(n).normalized()
    oval(a, 0.043 * u, 0.041 * v, 0.016 * n, iron, H, 24, 13)
    oval(a + 0.012 * n, 0.037 * u, 0.037 * v, 0.013 * n, lens, H, 32, 17)
    for z in [0, 0.014]:
        ring(a + z * n, 0.041 * u, 0.041 * v, 0.004, H, brass, 37)
    ring(a + 0.014 * n, 0.052 * u, 0.049 * v, 0.00199, H, silver, 43)
    for j in range(6):
        b = j * tau / 6
        bead(a + 0.014 * n + 0.041 * (u * sin(b) + v * cos(b)), 0.003, H, iron)
    p = head + 0.114 * s * X + 0.043 * Z
    pathpoints = [
        a + 0.036 * s * u,
        p + 0.063 * F + 0.036 * Z,
        p,
        p + 0.071 * Y - 0.052 * Z,
        bun - 0.074 * Z,
    ]
    grid(
        21,
        4,
        lambda t, v: (path(pathpoints, t) + 0.026 * (v - 0.5) * Z, H, (t, v)),
        leather,
    )
    tube(lambda t: path(pathpoints, t) + 0.011 * Z, 0.002, H, brass, 21, 5)
    ring(p + 0.031 * s * X, 0.023 * X, 0.022 * Z, 0.003, H, brass)
    arc([p, p + 0.021 * s * X], 0.007, H, iron)
    ring(p - 0.004 * Z, 0.039 * Y, 0.031 * Z, 0.0017, H, brass, 37)
arc(
    [
        head + 0.019 * X + 0.131 * Z + 0.099 * F,
        head + 0.129 * Z + 0.109 * F,
        head - 0.019 * X + 0.131 * Z + 0.099 * F,
    ],
    0.005,
    H,
    brass,
)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.225, 0.179, 1.087),
            (0.197, 0.156, 1.279),
            (0.202, 0.168, 1.411),
            (0.247, 0.202, 1.519),
            (0.233, 0.153, 1.608),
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
        uv(275 + 13 * sin(tau * v), 436 - 159 * u),
    ),
    panel,
)
for j in range(7):
    t = 0.176 + j * 0.091
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(259 + 22 * t, 312 + 21 * v)),
        panel,
    )
    for k in [-1, 1]:
        tube(lambda t: fn(t, k * width * 0.5), 0.0028, w, wood, 36, 5)
        stitch(lambda t: fn(t, k * width * 0.37) + 0.003 * F, w, straw, 32)


def buckle(p, angle, w, r):
    a = Q(Y, angle) @ X
    b = Q(Y, angle) @ Z
    corners = [p + r * (a * i + b * k) for i, k in [(-1, 1), (1, 1), (1, -1), (-1, -1)]]
    for i in range(4):
        arc([corners[i], corners[(i + 1) % 4]], 0.005, w, brass, 3, 7)
        bead(corners[i], 0.006, w, copper)
    arc([p - r * b, p + r * b], 0.003, w, copper, 3)
    arc([p, p + a * r * 1.27 + 0.004 * F], 0.003, w, brass, 4)


wool = finish("Damson wool", (0.054, 0.024, 0.023), rough=0.881)


# Long split overcoat, double-faced collar and repaired wool scarf.
def coattail(t, v, s):
    a = s * (0.553 + 0.114 * sin(4 * t) + (pi - 0.539) * v)
    x = 0.263 + 0.142 * t
    z = 1.219 - 0.764 * t - 0.079 * t * v + 0.014 * t**5 * sin(v * 49)
    d = 0.014 * sin(17 * v + 4 * t) + 0.007 * sin(36 * v - 7 * t)
    return V(((x + d) * sin(a), -0.033 - (0.227 + 0.129 * t + d) * cos(a), z))


def tailw(t, s):
    return mix("Root", f"Apron.{s}", ease(t / 0.37))


for s in sides:
    grid(
        34,
        61,
        lambda t, v: (coattail(t, v, s), tailw(t, s), uv(357 + 21 * v, 371 + 227 * t)),
        panel,
    )
    for v in [0, 0.037, 0.94]:
        tube(lambda t: coattail(t, v, s), 0.004, lambda t: tailw(t, s), leather, 37)
    stitch(lambda t: coattail(t, 0.021, s), lambda t: tailw(t, s), thread, 34)
    for j in range(49):
        p = coattail(1, j / 48, s)
        arc(
            [p, p + 0.009 * Y - rand(0.013, 0.046) * Z],
            lambda t: 0.0036 * (1.016 - t),
            tailw(1, s),
            leather,
            6,
            4,
        )

    def collar(t, v):
        a = s * (0.317 + v * 2.829)
        return V(
            (
                (0.147 + 0.128 * t) * sin(a),
                -(0.15 + 0.041 * t) * cos(a) - 0.016,
                1.773 - 0.202 * t - 0.086 * max(cos(a), 0) ** 2 + 0.013 * sin(a * 4),
            )
        )

    grid(
        23,
        34,
        lambda t, v: (collar(t, v), torso, uv(354 + 26 * v, 144 + t * 51)),
        panel,
    )
    for t in [0, 1]:
        tube(lambda v: collar(t, v), 0.006, torso, leather, 31)

    def lapel(t, v):
        return jerkin(0.319 + 0.556 * t, s * (0.636 + 0.113 * cos(t * pi) + v), 0.033)

    grid(
        28,
        6,
        lambda t, v: (lapel(t, 0.263 * v), torso, uv(329 + 14 * v, 282 - 97 * t)),
        panel,
    )
    tube(lambda t: lapel(t, 0), 0.006, torso, leather, 32)

    def cross(t, v):
        return jerkin(0.297 + 0.46 * t, s * (2 * t - 1.03 + v), 0.017)

    leather_band(lambda t, v: cross(t, v * 4.61), lambda t: jw(0.297 + 0.46 * t), 0.041)
for i in range(4):
    tube(
        lambda v: V(
            (
                0.108 * sin(tau * v),
                -0.032 - (0.117 + 0.008 * i) * cos(tau * v),
                1.713 + 0.022 * i - 0.031 * cos(v * tau) + 0.011 * cos(i + 8 * v),
            )
        ),
        0.021,
        torso,
        wool,
        46,
        10,
    )


def belt(t, v):
    return jerkin(0.224 + v * 1.314, t * tau, 0.026)


leather_band(belt, lambda t: waist, 0.056)
buckle(belt(0.011, 0) + 0.018 * F, 0, waist, 0.033)
# Field report on the left. Service keys on the right.
for s in sides:
    w = group(f"Pouch.{s}")
    p = V((s * 0.136, -0.267, 0.982))
    ring(p + 0.157 * Z, 0.033 * X, 0.033 * Z, 0.005, w, brass)
    arc([p + 0.21 * Z + 0.085 * Y, p + 0.143 * Z, p + 0.08 * Z], 0.021, w, leather)
    textile(p, 0.081 * X, 0.043 * Y, 0.124 * Z, w, (311, 438), 21, 14)
    if s < 0:
        for j in sides:
            a = p + 0.031 * j * X
            arc([a, a + 0.174 * Z + 0.019 * j * X], 0.024, w, linen, 11, 11)
            ring(
                a + 0.171 * Z + 0.019 * j * X, 0.021 * X, 0.021 * Y, 0.003, w, straw, 19
            )
    else:
        for j in sides:
            a = p + 0.031 * j * X + 0.036 * F
            arc([a - 0.064 * Z, a + 0.129 * Z], 0.013, w, silver)
            ring(a + 0.108 * Z, 0.019 * X, 0.021 * Z, 0.006, w, iron, 19)
    arc([p - 0.081 * X, p + 0.058 * F, p + 0.081 * X], 0.014, w, leather, 19)
    buckle(p + 0.073 * F, 0, w, 0.016)

goldglass = finish("Night service", (0.827, 0.361, 0.09), glow=2.173)
goldglass.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.881,
    0.351,
    0.117,
    1,
)
# Seven separate pivots. Each shell turns aside for one maintenance interval.
for i, p in enumerate(lamps):
    w = group(f"Lamp.{i}")
    hold = group(lampMount(i))
    arc([p + 0.146 * Y, p + 0.041 * Y], 0.021, hold, iron)
    for s in sides:
        a = p + 0.058 * s * Z
        arc([p + 0.071 * Y, a + 0.023 * Y, a], 0.01, hold, leather)
        ring(a, 0.037 * X, 0.037 * Y, 0.007, hold, brass, 23)
        oval(a, 0.026 * X, 0.028 * Y, 0.023 * Z, iron, hold)
        for j in range(7):
            x = j * tau / 7
            bead(a + 0.038 * (cos(x) * X + sin(x) * Y), 0.004, hold, silver)
    oval(p, 0.043 * X, 0.043 * Y, 0.054 * Z, brass, hold, 19, 12)

    def lid(t, v):
        return (
            p
            + 0.054 * cos(t * pi) * Z
            + 0.052
            * sin(pi * t)
            * (X * sin(4.78 * (v - 0.5)) + F * cos(4.78 * (v - 0.5)))
        )

    grid(19, 24, lambda t, v: (lid(t, v), w, (v, t)), iron)
    for v in [0, 1]:
        tube(lambda t: lid(t, v), 0.003, w, silver, 18)
    for j in range(6):
        a = tau * j / 6
        bead(lid(0.437 + 0.072 * sin(a), 0.5 + 0.083 * cos(a)), 0.004, w, tar)
    w = group(f"Corona.{i}")
    oval(p + 0.016 * F, 0.039 * X, 0.033 * Y, 0.047 * Z, goldglass, w, 19, 13)
for s in sides:
    j = 1 if s < 0 else 4
    top, mid, low = lamps[j : j + 3]
    tube(
        lambda t: path(
            [top - 0.062 * Z, top - 0.115 * Z + 0.012 * s * X, mid + 0.064 * Z], t
        ),
        0.011,
        lambda t: mix("Chest", "Root", ease(t)),
        iron,
        18,
        7,
    )
    arc([mid - 0.066 * Z, low + 0.069 * Z], 0.011, waist, iron, 12, 7)
    for d in [0, 0.012]:
        tube(
            lambda t: path(
                [
                    low - 0.062 * Z,
                    low - 0.168 * Z + 0.017 * s * X,
                    low - 0.209 * Z + 0.117 * s * X + 0.102 * Y,
                    low - 0.096 * Z + 0.091 * s * X + 0.331 * Y,
                    low + 0.168 * Z + 0.472 * Y - 0.087 * s * X,
                ],
                t,
            )
            + d * X,
            0.007,
            lambda t: mix("Root", f"Apron.{s}", sin(t * pi) * 0.61),
            copper if d else iron,
            29,
            6,
        )
    arc(
        [
            top + 0.062 * Z,
            top + 0.099 * Z + 0.093 * Y,
            V((0.14 * s, 0.074, 1.672)),
            V((0.061 * s, 0.177, 1.507)),
            V((0.079 * s, 0.209, 1.331)),
        ],
        0.011,
        torso,
        iron,
        29,
    )
    ring(V((0.079 * s, 0.207, 1.329)), 0.038 * X, 0.038 * Z, 0.008, torso, brass)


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

    limit = 0.693 if upper.startswith("Arm") else 1
    grid(
        38,
        27,
        lambda u, v: (point(u * limit, v), weights(u * limit), patch(u * limit, v)),
        panel,
    )
    if limit < 1:
        grid(
            16,
            29,
            lambda u, v: (
                point(limit + u * (1 - limit), v),
                weights(limit + u * (1 - limit)),
                (u, v),
            ),
            skin,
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
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(212 + 17 * sin(tau * v), 562 + 112 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(178 + 14 * sin(tau * v), 837 - 61 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (172, 774))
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
        [0.089, 0.092, 0.089, 0.084, 0.104, 0.099, 0.063, 0.054, 0.042],
        lambda u, v: uv(
            401 + 16 * sin(tau * v),
            244 + 53 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (366, 192))
    for i in [0.223, 0.314, 0.637, 0.675]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(389, 257 if i < 0.55 else 299, 14, 17),
        )

    for t in [0.591, 0.623, 0.647, 0.681]:
        tube(
            lambda v: sleeve(t + 0.013 * cos(11 * v), v),
            0.019,
            sw(t),
            panel,
            29,
            7,
            sampled(409, 309, 21, 17),
        )
    for i in range(9):
        t = 0.771 + 0.024 * i
        tube(
            lambda v: sleeve(t + 0.014 * v, v),
            0.011,
            sw(t),
            leather if i % 3 else iron,
            31,
        )
        bead(sleeve(t, 0.467) + 0.007 * F, 0.0046, sw(t), silver)
    for j in range(4):
        i = 0.641 + j * 0.061
        arc(
            [leg(i, 0.376), leg(i + 0.027, 0.5) + 0.006 * F, leg(i + 0.061, 0.589)],
            0.003,
            lw(i),
            tar,
            8,
            5,
        )
        arc(
            [leg(i, 0.589), leg(i + 0.027, 0.5) + 0.009 * F, leg(i + 0.061, 0.376)],
            0.003,
            lw(i),
            tar,
            8,
            5,
        )
    buckle(leg(0.683, 0.323), s * 0.067, lw(0.683), 0.027)

for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h - 0.046 * Z, 0.038 * X, 0.049 * Y, 0.069 * Z, leather, w, 19, 14)
    oval(h, 0.042 * X, 0.047 * Y, 0.037 * Z, tar, w)
    ring(h, 0.041 * X, 0.049 * Y, 0.007, w, iron)
    for j in range(4):
        f = group(f"Ring.{s}") if j > 0 else w
        p = h + 0.022 * s * X + (0.034 - 0.022 * j) * F - 0.064 * Z
        q = p + 0.002 * s * X - 0.037 * Z
        a = q - 0.019 * s * X - (0.032 - 0.004 * j) * Z
        b = a - 0.023 * s * X - 0.014 * Z
        arc([p, q, a, b], lambda t: 0.0134 - 0.005 * t, f, skin, 18, 8)
        arc([p, q], 0.014, f, leather, 9, 8)
        oval(b, 0.009 * X, 0.009 * Y, 0.01 * Z, skin, f)
        oval(b - 0.004 * Z, 0.007 * X, 0.006 * Y, 0.008 * Z, blush, f)
        bead(p + 0.008 * s * X, 0.008, w, iron)
        arc(
            [
                p + 0.011 * s * X,
                h + 0.039 * s * X + 0.5 * (0.029 - 0.021 * j) * F - 0.021 * Z,
            ],
            0.003,
            w,
            tar,
        )
    w = group(f"Thumb.{s}")
    p = h + 0.039 * F - 0.031 * Z
    q = p - 0.026 * s * X + 0.013 * F - 0.036 * Z
    b = q - 0.017 * s * X - 0.026 * Z
    arc([p, q, b], lambda t: 0.017 - 0.007 * t, w, skin, 15, 8)
    arc([p, q], 0.017, w, leather, 10, 7)
    oval(b, 0.012 * X, 0.011 * Y, 0.012 * Z, skin, w)

for i in range(7):
    w = group(f"Tick.{i}")
    p = V((0, -0.283, 1.306))
    a = tau * i / 7
    u = X * sin(a) + Z * cos(a)
    tube(
        lambda t: p
        + F * (0.129 + t * 1.814)
        + 0.104 * sin(t * pi) * u
        + 0.016 * cos(17 * t + i) * Z,
        lambda t: 0.007 - 0.004 * t,
        w,
        goldglass,
        32,
        6,
    )
    q = p + F * 1.943
    tube(
        lambda t: q + (X * sin(a + 0.79 * t) + Z * cos(a + 0.79 * t)) * 0.183,
        0.008,
        w,
        goldglass,
        13,
    )
    bead(q + 0.187 * u, 0.019, w, goldglass)
mesh.finish("Seven minutes of dark")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.021 * breath
            + 0.032 * step * cos(p)
            + 0.026 * inhale
            - 0.054 * vent
            + 0.064 * hit,
            -0.008 * breath
            + 0.089 * inhale
            - 0.139 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.067 * vent
            - 0.054 * back
            - 0.057 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.12 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        -0.074
        + 0.063 * breath
        + 0.079 * step * cos(p)
        + 0.188 * inhale
        + 0.097 * vent
        + 0.137 * hit
        - 0.177 * trace,
    ) @ Q(
        X,
        0.023
        + 0.029 * cos(p)
        + 0.061 * step
        - 0.091 * inhale
        + 0.113 * vent
        - 0.162 * hit
        + 0.123 * back
        - 0.098 * trace
        + 0.219 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.257
            + 0.144 * breath
            - 0.381 * inhale
            - 0.178 * vent
            + 0.333 * hit
            - 0.518 * trace,
        )
        @ Q(
            X,
            -0.119
            + 0.049 * cos(p)
            + 0.113 * inhale
            - 0.093 * vent
            - 0.276 * trace
            + 0.499 * bow,
        ),
    )
    for i in range(7):
        f = 12 + 4 * i
        dim = cue(f, f + 6, 53 + 2 * i, 64 + 2 * i)
        key(
            f"Lamp.{i}",
            Q(
                Z,
                (-1) ** i
                * (
                    0.119 * sin(p + i)
                    + 0.108 * step
                    + 0.173 * hit
                    + 0.381 * trace
                    + 0.124 * bow
                    + 3.024 * dim
                ),
            ),
        )
        key(f"Corona.{i}", Q())
        key(
            f"Tick.{i}",
            Q(Y, 0.077 * breath + 0.322 * inhale + 0.098 * vent),
            -offset.z * Z,
        )
        for n, v in [
            (f"Corona.{i}", dim),
            (f"Tick.{i}", cue(f + 4, 49, 49.01, 62 + i)),
        ]:
            b = rig.pose.bones[n]
            b.scale = V((1, 1, 1)) * (0.0001 + v)
            b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        ready = cue(6 + 3 * s, 23 + 6 * s, 35 + 3 * s, 49)
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.023
                + 0.038 * sin(p + s * 0.2)
                - 0.391 * step * max(0, cos(p) * s)
                - 0.124 * vent
                - 0.083 * hit
                - 0.131 * trace
                - 0.154 * kneel,
            )
            @ Q(
                Y,
                -s
                * (0.037 + 0.039 * step + 0.079 * inhale + 0.161 * vent + 0.073 * hit),
            ),
        )
        key(
            f"Pouch.{s}",
            Q(
                X,
                -0.05
                + 0.067 * sin(p + s * 0.39)
                - 0.266 * step * max(0, cos(p) * s)
                - 0.266 * vent
                - 0.112 * hit
                - 0.061 * trace
                - 0.126 * kneel,
            )
            @ Q(Y, 0.041 * breath + 0.063 * ready),
        )
        key(
            f"Braid.{s}",
            Q(
                X,
                0.074 * sin(p + s * 0.54)
                + 0.163 * step
                - 0.111 * ready
                + 0.241 * vent
                + 0.137 * hit
                + 0.099 * trace
                - 0.223 * kneel,
            )
            @ Q(Y, -s * 0.084 * sin(p + s)),
        )
        key(
            f"Ring.{s}",
            Q(
                Y,
                s
                * (
                    0.099 * sin(p + s)
                    + 0.143 * step
                    - 0.389 * ready
                    + 0.436 * vent
                    + 0.139 * hit
                    - 0.418 * trace
                    + 0.176 * kneel
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        hand = Q(
            Y,
            -s
            * (0.117 + 0.086 * breath + 0.384 * ready - 0.293 * vent + 0.347 * trace),
        ) @ Q(
            X,
            -0.137
            + 0.093 * breath
            - 0.144 * step * sin(p)
            - 1.922 * ready
            - 1.14 * vent
            - 0.335 * hit
            - 0.309 * kneel
            - 1.21 * trace,
        )
        disp = V(
            (
                s
                * (
                    0.027 * breath
                    + 0.019 * step
                    - 0.296 * ready
                    + 0.131 * vent
                    + 0.139 * hit
                    - 0.193 * trace
                ),
                -0.044 * breath
                + 0.196 * step * cos(p) * s
                - 0.268 * ready
                - 0.337 * vent
                + 0.073 * hit
                - 0.251 * kneel
                - 0.169 * trace,
                0.026 * breath
                + 0.043 * step
                + (0.478 + s * 0.131) * ready
                + 0.493 * vent
                + 0.164 * hit
                - 0.047 * back
                + (0.417 - 0.23 * s) * trace
                - 0.074 * kneel,
            )
        )
        d = h + disp - start
        target = (
            h
            + disp
            - d.normalized()
            * max(0, d.length - (a - k).length - (h - k).length + 0.003)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.94 * X + 0.366 * Y - 0.511 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.131 * sin(p)
                + 0.194 * step * cos(p)
                - 0.357 * ready
                + 0.211 * vent
                + 0.261 * hit
                - 0.221 * trace,
            ),
        )


bake(rig, tuple(counts.values()), pose)
