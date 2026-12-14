"""Orrin Wake • Warden of the empty cradle. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Orrin Wake", bpy.data.armatures.new("The Order of the Last Bed")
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
rng = random.Random(5273)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 2.132))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.126, 0, 1.082))
    knee = V((s * 0.149, -0.052, 0.607))
    ankle = V((s * 0.167, 0.037 + s * 0.087, 0.103))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.254, 0, 1.694))
    elbow = V((s * 0.387, -0.061, 1.231))
    wrist = V((s * 0.398, -0.564, 1.204))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.16 * s * X, chest + 0.246 * s * X - 0.795 * Z, "Root")
    joint(f"Temple.{s}", head + 0.082 * s * X, head + 0.111 * s * X - 0.179 * Z, "Head")
    spur = shoulder + V((s * 0.193, 0.153, 0.162))
    joint(f"Wing.{s}", shoulder + 0.072 * Y, spur, "Chest")
    joint(f"Vane.{s}", spur, spur + V((s * 0.416, 0.186, -0.673)), f"Wing.{s}")
    joint(f"Cover.{s}", elbow, elbow + 0.249 * F + 0.281 * Z, f"Forearm.{s}")
    joint(f"Stole.{s}", elbow, elbow - 0.601 * Z, f"Forearm.{s}")
joint("Crest", head, head + 0.271 * Y, "Head")
cot = V((0, -0.489, 1.233))
joint("Cradle", cot, cot + 0.318 * Z, "Root")
linenfall = cot - 0.221 * X + 0.206 * F + 0.189 * Z
joint("Cloth", linenfall, linenfall - 0.653 * Z, "Cradle")
hush = cot + 0.204 * F + 0.163 * Z
joint("Hush", hush, hush + 0.197 * F, "Cradle")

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


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Hazel", (0.082, 0.077, 0.059), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.054, 0.033, 0.022))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.234, 0.163, 0.083), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 680, 1 - y / 1020)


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


skin = finish("Vellum skin", (0.57, 0.389, 0.294))
blush = finish("Warm ochre", (0.317, 0.166, 0.102))
fold = finish("Folds", (0.171, 0.072, 0.046))
hair = finish("Ash locks", (0.027, 0.019, 0.014))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Coat thread", (0.132, 0.113, 0.087), 0.18, 0.5)
sclera = finish("Ivory", (0.19, 0.158, 0.133))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000543


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 56, -132, 74),
    (-242, 111, -98, 112),
    (-207, 148, -67, 149),
    (-173, 161, -39, 175),
    (-121, 169, -18, 195),
    (-79, 182, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 181, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the warden’s high temples and long jaw.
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
    f = -22 * g(x - 113, z + 62, 56, 42) + 15 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        17 * g(x, z - 16, 22, 69)
        + 42 * g(x, z + 38, 24, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 19, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 3 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.11 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 3.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.2 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.6 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Orrin. Fine pores and liver spots wrap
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


tone = np.random.default_rng(4092).normal(0.97, 0.023, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.221 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.029
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(31):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.816, 0.694, 0.623]
pix[:, :, 0] += 0.016 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.46)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Orrin • weathered cheeks", width=W, height=D)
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


grid(115, 133, lambda u, v: (skull(u, v), H, (v, u)), complexion)

for s in sides:

    # Two closed lids follow the orb, meeting over a fine rose crease.
    def lid(t, v):
        x = s * (27 + 98 * t)
        z = 3 + 11 * t + v * 32 * sin(pi * t) - 13 * sin(pi * t)
        return facepos(x, z, 1 + sin(pi * t) * (9.5 + 7 * sin(v * pi)))

    grid(27, 11, lambda t, v: (lid(t, v), H, (t, v)), skin)
    tube(
        lambda t: lid(t, 0) + 0.0012 * F, lambda t: 0.0016 * sin(pi * t), H, fold, 23, 5
    )
    tube(lambda t: lid(t, 1), lambda t: 0.00074 * sin(pi * t), H, blush, 21, 4)
    tube(
        lambda t: facepos(s * (33 + 101 * t), 34 + 27 * sin(t * pi), 1.3),
        lambda t: 0.0041 * sin(pi * t),
        H,
        skin,
        21,
        6,
    )
    oval(facepos(s * 28, -104, 3), 0.0051 * X, 0.0024 * Y, 0.0026 * Z, fold, H)
    for j in range(3):
        x = 122 + 10 * j
        tube(
            lambda t: facepos(s * (x - 24 * t), -31 - (102 - 22 * j) * t, 2),
            lambda t: 0.0013 * (1.12 - t),
            H,
            copper,
            13,
            5,
        )


def mouth(u, v, k):
    x = 142 * (u - 0.5)
    z = (
        -168
        - 9 * abs(2 * u - 1) ** 2
        + ((3 if k else -5) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((16 if k else -23) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (6.1 + 3.8 * sin(pi * v) - 7.6 * v**3))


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
rgba[:, :, :3] = np.array([0.769, 0.621, 0.536]) + grad * np.array(
    [-0.173, -0.259, -0.211]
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


# The throat blends from the sternum to the underside of the jaw
# with successive rings attached to both chest and head.
def throat(t, v):
    w, d, z = profile(
        [
            (0.161, 0.137, -0.483),
            (0.098, 0.095, -0.396),
            (0.069, 0.078, -0.281),
            (0.076, 0.079, -0.167),
            (0.091, 0.098, -0.048),
        ],
        t,
    )
    a = v * tau
    return head + V((w * sin(a), 0.009 - d * cos(a) + 0.018 * t, z))


def neck(t):
    return mix("Chest", "Head", ease((t - 0.214) / 0.69))


grid(24, 48, lambda t, v: (throat(t, v), neck(t), (t, v)), skin)
for s in sides:
    tube(
        lambda t: throat(0.19 + 0.68 * t, s * (0.057 + 0.163 * t)),
        lambda t: 0.012 * sin(pi * t),
        lambda t: neck(0.19 + 0.68 * t),
        skin,
        22,
    )
parchment = finish("Linen shade", (0.407, 0.285, 0.196))
cream = finish("Crib linen", (0.657, 0.503, 0.368), rough=0.814)
silk = finish("Moth silk", (0.784, 0.641, 0.522), 0.026, 0.437)
stole = finish("Stained hem", (0.251, 0.142, 0.083), rough=0.802)
vein = finish("Veins in ivory", (0.372, 0.179, 0.077), 0.172, 0.551)
ivory = finish("Old ivory", (0.524, 0.331, 0.222), 0.065, 0.418)
nacre = finish("Pearlescent shell", (0.624, 0.446, 0.377), 0.143, 0.276)
cavity = finish("Recess", (0.058, 0.022, 0.011))
leaf = finish("Gilded brass", (0.587, 0.329, 0.139), 0.747, 0.301)
flash = finish("Mothlight", (0.841, 0.579, 0.316), glow=1.02)
# The robe is woven independently of the painting so that every fold
# continues round the body without importing a second figure's features.
panel = mesh.front = finish("Ward gown", (0.4, 0.25, 0.161))
panel.use_nodes = True
tree = panel.node_tree
bs = tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.841
y, x = np.mgrid[0:tau:384j, 0:tau:384j]
noise = np.random.default_rng(77).normal(0.842, 0.091, x.shape)
for i in range(38):
    noise += 0.027 * np.cos(x * rand(-15, 15) + y * rand(-6, 6))
noise += 0.031 * np.sin(x * 138) * np.cos(y * 106)
rgba = np.ones((384, 384, 4), np.float32)
rgba[:, :, :3] = noise[:, :, None] * [0.808, 0.682, 0.548]
im = bpy.data.images.new("Linen cross thread", width=384, height=384)
im.pixels.foreach_set(rgba.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], bs.inputs["Base Color"])


def beam(p, q, d, r, w, m):
    axis = (q - p).normalized()
    v = axis.cross(Y if abs(axis.y) < 0.98 else X).normalized()
    b = axis.cross(v).normalized()
    outline = [
        (-0.83, -1),
        (0.83, -1),
        (1, -0.83),
        (1, 0.83),
        (0.83, 1),
        (-0.83, 1),
        (-1, 0.83),
        (-1, -0.83),
        (-0.83, -1),
    ]

    def section(u, t):
        l = [0, 0.01, 0.04, 0.96, 0.99, 1][round(5 * u)]
        k = [0.001, 0.93, 1, 1, 0.93, 0.001][round(5 * u)]
        a, c = outline[round(8 * t)]
        return p.lerp(q, l) + k * (a * d * v + c * r * b)

    grid(5, 8, lambda u, t: (section(u, t), w, (u, t)), m)


# Concentric, uneven socket walls. A perforation may either be backed
# with a recessed hollow or left open where a spun spur clears the skull.
def socket(p, a, b, w, solid=True, n=17):
    normal = a.cross(b).normalized()
    r = min(a.length, b.length)
    phi = rand(0, 6)

    def wall(t, u):
        angle = tau * u
        k = 1 + 0.08 * sin(angle * 3 + phi) + 0.047 * cos(angle * 5 + phi)
        f, h = profile(
            [
                (0.551, -0.242),
                (0.643, -0.059),
                (0.791, 0.118),
                (0.862, 0.172),
                (1.073, 0.094),
                (1.204, -0.101),
            ],
            t,
        )
        return (
            p
            + f * k * (a * cos(angle) + b * sin(angle))
            + normal * r * (h + 0.032 * sin(angle * 5))
        )

    grid(7, n, lambda t, v: (wall(t, v), w, (t, v)), ivory)
    tube(lambda t: wall(0.61, t), r * 0.048, w, nacre, n, 4)
    if solid:
        oval(
            p - normal * 0.112 * r,
            a * 0.753,
            b * 0.758,
            0.089 * r * normal,
            cavity,
            w,
            n,
            6,
        )
    for j in range(3):
        a0 = rand(0, 1)
        bead(wall(0.61, a0), r * 0.086, w, vein)


w = group("Crest")
# Swept spines interlock. The openings between the last branches
# show a true void from either side instead of a dark oval on a plane.
for s in sides:

    def spine(j, t):
        x, y, z = profile(
            [
                (0.029 + j * 0.019, -0.049 + 0.009 * j, 0.114 - 0.016 * j),
                (0.062 + j * 0.014, 0.008, 0.149 - 0.035 * j),
                (0.082 + 0.016 * j, 0.141, 0.147 - 0.051 * j),
                (0.124 + 0.013 * j, 0.239 - 0.012 * j, 0.169 - 0.051 * j),
                (0.122 + 0.012 * j, 0.337 - 0.024 * j, 0.139 - 0.038 * j),
                (
                    0.109 + 0.024 * j,
                    0.422 - 0.031 * j + 0.033 * sin(j * 3),
                    0.058 - 0.038 * j,
                ),
            ],
            t,
        )
        return head + V((s * x, y, z))

    for j in range(6):
        tube(
            lambda t: spine(j, t),
            lambda t: (0.061 + 0.939 * ease(t * 17))
            * 0.021
            * (1 - t**1.611)
            * (0.876 + 0.128 * cos(42 * t + j))
            + 0.00041,
            w,
            ivory,
            39,
            7,
        )
        tube(
            lambda t: spine(j, t) + 0.013 * (1 - t * t) * Z,
            lambda t: 0.0051 * (1.04 - t),
            w,
            nacre,
            27,
            5,
        )
        for k in range(4):
            a = 0.128 + 0.183 * k + 0.049 * sin(j + k)
            c = spine(j, a)
            d = spine(j, min(1, a + 0.119)) + 0.03 * s * X + 0.014 * Z
            arc(
                [c, c.lerp(d, 0.45) + 0.016 * s * X, d],
                lambda t: 0.009 * (1.031 - t),
                w,
                ivory,
                7,
                5,
            )
            if j and (j + k) % 3 != 0:
                prev = spine(j - 1, a - 0.063)
                arc(
                    [c, c.lerp(prev, 0.5) + 0.014 * X * s, prev],
                    lambda t: 0.009 * (1 - 0.511 * a),
                    w,
                    ivory,
                    7,
                    5,
                )
        if j in [0, 3, 5]:
            for k in [0.312, 0.635]:
                bead(spine(j, k) + 0.021 * X * s, 0.0057, w, leaf)
    for j in range(4):
        p = spine(2, j * 0.129 + 0.261)
        socket(
            p + 0.041 * s * X, 0.046 * Y + 0.014 * X * s, 0.043 * Z * s, w, j < 2, 18
        )
    socket(head + V((s * 0.109, 0.009, -0.038)), 0.045 * Y, 0.047 * Z * s, w)
    socket(
        head + V((s * 0.093, -0.058, 0.026)),
        0.023 * Y + 0.017 * s * X,
        0.021 * s * Z,
        w,
    )
    socket(
        head + V((s * 0.063, -0.042, 0.143)), s * 0.026 * X, 0.036 * Y + 0.011 * Z, w
    )
    p = pt(193 * s, -53, -136)
    w0 = group(f"Temple.{s}")
    arc(
        [pt(s * 178, -103, 13), p, p + 0.035 * Y - 0.034 * Z, pt(124 * s, 87, -221)],
        lambda t: 0.0084 * (1.07 - t),
        w0,
        ivory,
        13,
    )
    for k in range(5):
        bead(p - 0.014 * k * Z, 0.0061, w0, nacre if k % 2 else leaf)
    oval(p - 0.077 * Z, 0.005 * X, 0.006 * Y, 0.02 * Z, vein, w0)
# Rear bridge ties opposite sides together over the occiput.
for j in range(4):

    arc(
        [
            head - 0.062 * X + 0.031 * j * Y + 0.122 * Z,
            head + 0.049 * j * Y + 0.143 * Z,
            head + 0.062 * X + 0.031 * j * Y + 0.122 * Z,
        ],
        0.014,
        w,
        ivory,
        13,
    )
for j in range(4):
    socket(head + (j - 1.5) * 0.041 * Z + 0.126 * Y, 0.048 * X, -0.022 * Z, w)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.282, 0.199, 0.892),
            (0.253, 0.169, 1.087),
            (0.181, 0.119, 1.279),
            (0.214, 0.143, 1.441),
            (0.247, 0.169, 1.542),
            (0.274, 0.148, 1.649),
            (0.174, 0.114, 1.727),
            (0.096, 0.094, 1.802),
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
    return mix("Root", "Chest", ease((t - 0.19) / 0.33))


grid(
    36,
    76,
    lambda u, v: (
        jerkin(u, tau * v),
        jw(u),
        (v * 4, u * 2),
    ),
    skin,
)


# Continue the same pitted structure across both clavicles and the back.
for s in sides:
    socket(V((0.154 * s, -0.158, 1.683)), 0.055 * X, 0.053 * Z, torso)
    for j in range(6):
        p = V((s * (0.065 + 0.038 * j), -0.132 - 0.014 * sin(j), 1.71 - 0.034 * j))
        socket(p, 0.019 * X, 0.023 * Z, torso, True, 13)
        q = V((s * (0.068 + 0.039 * j), 0.131, 1.739 - 0.033 * j))
        socket(q, 0.032 * X, -0.032 * Z, torso, True, 12)
        arc(
            [p, p - 0.021 * F - 0.083 * Z, p - 0.044 * X * s - 0.132 * Z],
            lambda t: 0.008 * (1.004 - t),
            torso,
            ivory,
        )
    for j in range(5):
        arc(
            [
                throat(0.473, s * (0.093 + 0.021 * j)),
                jerkin(0.809, s * (0.082 + 0.159 * j), 0.004),
                jerkin(0.586, 0.03 + s * (0.089 + 0.074 * j), 0.009),
            ],
            lambda t: 0.0027 * (1 - 0.571 * t),
            torso,
            vein,
            18,
        )


# Weighted chapel robe. Each exposed edge is hemmed twice and the front
# follows the leading knee without affecting the fabric across the back.
def skirt(t, v):
    a = tau * v
    x, d, z = profile(
        [
            (0.446, 0.471, 0.256),
            (0.381, 0.389, 0.536),
            (0.341, 0.326, 0.813),
            (0.292, 0.261, 1.047),
            (0.208, 0.193, 1.259),
            (0.183, 0.162, 1.396),
        ],
        t,
    )
    f = (
        0.025 * sin(23 * a - 5 * t)
        + 0.014 * cos(31 * a + 9 * t)
        + 0.008 * sin(62 * a - 5 * t)
    ) * (1 - 0.742 * t)
    return V(
        (
            (x + f) * sin(a),
            -(d + f) * cos(a) + 0.052 - 0.081 * t,
            z
            + (0.022 * cos(4 * a) + 0.063 * cos(a) + 0.021 * sin(27 * a))
            * (1 - t) ** 4,
        )
    )


def drape(t, v):
    a = ease((t - 0.537) * 3.494)
    b = (1 - a) * ease((abs(v - 0.5) - 0.276) * 5)
    c = (1 - a - b) * ease(abs(v - 0.5) * 14)
    return (("Root", 1 - b - c), ("Hem", b), ("Tail.1" if v < 0.5 else "Tail.-1", c))


grid(44, 131, lambda t, v: (skirt(t, v), drape(t, v), (6 * v, 2 * t)), panel)
for j in [0.009, 0.042, 0.067, 0.79, 0.858, 0.909, 0.98]:
    tube(
        lambda v: skirt(j, v),
        0.005,
        lambda v: drape(j, v),
        cream if j < 0.07 else vein,
        129,
        5,
    )
for j in range(15):
    v = j / 15
    tube(
        lambda t: skirt(t, v) + 0.003 * (X * sin(tau * v) + F * cos(tau * v)),
        lambda t: 0.0041 * (1 - 0.631 * t),
        lambda t: drape(t, v),
        stole,
        29,
        4,
    )
for s in sides:

    def overlap(t, v):
        q = skirt(t, 0.09 * s + 0.086 * (v - 0.5) * s)
        return q + V((0.027 * s, -0.031, -0.049 * v * (1 - t)))

    def ww(t):
        return drape(t, 0.09 if s > 0 else 0.91)

    grid(34, 21, lambda t, v: (overlap(t, v), ww(t), (v, t * 2)), panel)
    for i in [0.033, 0.121, 0.926]:
        tube(lambda t: overlap(t, i), 0.0037, ww, ivory, 31, 5)
    for i in range(13):
        p = overlap(0, i / 13)
        tube(
            lambda t: p - 0.041 * Z * t + 0.007 * X * sin(t * pi),
            0.0017,
            ww(0),
            stole,
            7,
            4,
        )


# Feather shafts are curved in depth. Each vane has two creased faces.
def feather(p, q, d, r, w, mat):
    axis = (q - p).normalized()
    d = (d - axis * d.dot(axis)).normalized()
    n = axis.cross(d)

    def barb(t, v):
        k = 2 * v - 1
        f = sin(t * pi) ** 0.573 * (1 - 0.353 * t)
        return (
            p.lerp(q, t)
            + r
            * f
            * (d * k + n * (0.319 - 0.343 * abs(k) + 0.058 * sin(62 * t - 6 * abs(k))))
            - 0.034 * Y * sin(pi * t)
        )

    grid(15, 6, lambda t, v: (barb(t, v), w, (t, v)), mat)
    tube(lambda t: barb(t, 0.5), lambda t: 0.004 * (1.039 - t), w, ivory, 13, 4)


for s in sides:
    start = arms[s][0] + 0.072 * Y
    elbow = start + V((0.193 * s, 0.081, 0.162))
    w = group(f"Wing.{s}")
    arc(
        [start, start + 0.101 * X * s + 0.038 * Y, elbow],
        lambda t: 0.064 - 0.013 * sin(t * pi),
        w,
        nacre,
        18,
        9,
    )
    for j in range(4):
        a = start.lerp(elbow, (j + 0.5) / 4)
        socket(a + 0.037 * F, 0.031 * X, 0.03 * Z, w, True, 13)
    w = group(f"Vane.{s}")
    end = elbow + V((s * 0.413, 0.441, -0.353))
    guide = [elbow, elbow + V((s * 0.165, 0.08, -0.018)), end]
    arc(guide, lambda t: 0.055 * (1 - 0.742 * t), w, nacre, 21, 9)
    for i in range(3):
        for j in range(13 - i):
            u = j / (12 - i)
            p = path(guide, u) + 0.031 * i * F
            q = p + V(
                (
                    (0.021 + 0.104 * u) * s,
                    0.293 - 0.071 * i,
                    -(0.928 - 0.191 * u - 0.214 * i + 0.039 * cos(j * 3)),
                )
            )
            feather(p, q, X, 0.071 - 0.009 * i, w, [parchment, silk, cream][i])
            if i == 2:
                socket(p + 0.046 * F, 0.022 * X, 0.027 * Z, w, True, 13)
    for i in range(9):
        u = i / 9
        p = path(guide, u)
        feather(p, p + V((0.172 * s, 0.122, -0.193)), Z, 0.052, w, nacre)
# Broken lacunae between the neck tendons meet the collar, with a
# second curving row at the back to carry the crest into the scapula.
for s in sides:
    for i in range(5):
        t = i / 4
        u = 0.22 + 0.104 * t
        p = throat(u, s * (0.277 + 0.036 * t))
        socket(p + 0.007 * X * s, 0.014 * Y, 0.022 * s * Z, neck(u), True, 11)
        p = throat(u, s * (0.399 + 0.06 * t))
        socket(p + 0.009 * Y, 0.019 * X, -0.021 * Z, neck(u), True, 11)
    arc(
        [
            head + 0.071 * s * X + 0.043 * Y - 0.105 * Z,
            chest + 0.078 * s * X + 0.139 * Y + 0.53 * Z,
            chest + 0.127 * s * X + 0.139 * Y + 0.462 * Z,
        ],
        0.009,
        torso,
        ivory,
        13,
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
            + 0.0024 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.002 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), skin)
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
        [0.107, 0.092, 0.084, 0.073, 0.059, 0.071, 0.059, 0.042, 0.039],
        lambda u, v: uv(285 + 14 * sin(tau * v), 515 + 211 * u),
    )

    # Bare toes shorten toward the
    # outer edge of each foot.
    def heel(u, v):
        w, d, z, y = profile(
            [
                (0.046, 0.103, -0.1026, 0.054),
                (0.061, 0.113, -0.088, 0.049),
                (0.062, 0.106, -0.062, 0.053),
                (0.054, 0.089, -0.041, 0.036),
                (0.039, 0.059, -0.014, 0.019),
                (0.032, 0.041, 0.016, 0),
            ],
            u,
        )
        return h + V(
            (
                w * sin(tau * v),
                -y - d * cos(v * tau),
                z + 0.009 * max(0, -s * sin(v * tau)) * sin(pi * u),
            )
        )

    grid(19, 39, lambda t, v: (heel(t, v), shoe, (v, t)), skin)
    oval(h + 0.061 * F - 0.094 * Z, 0.051 * X, 0.112 * Y, 0.0085 * Z, skin, shoe, 24, 7)
    for i in range(5):
        q = h + (-0.047 + i * 0.024) * s * X + (0.194 - 0.009 * i) * F - 0.084 * Z
        oval(
            q,
            (0.015 - 0.0013 * i) * X,
            (0.041 - 0.002 * i) * Y,
            (0.016 - 0.0011 * i) * Z,
            skin,
            shoe,
            16,
            8,
        )
        oval(
            q + 0.021 * F + 0.013 * Z,
            (0.008 - 0.0008 * i) * X,
            (0.01 - 0.0008 * i) * Y,
            0.0018 * Z,
            brass,
            shoe,
            10,
            5,
        )
        arc(
            [q + 0.006 * Z, q - 0.045 * F + 0.026 * Z, h + 0.049 * F - 0.027 * Z],
            0.003,
            shoe,
            skin,
        )
    for j in range(3):
        ring(
            h + 0.017 * j * Z,
            0.039 * X,
            0.046 * Y,
            0.005,
            shoe,
            ivory if j != 1 else leaf,
        )
    for j in range(10):
        p = h + 0.043 * X * sin(j * tau / 10) + 0.045 * F * cos(j * tau / 10)
        bead(p, 0.007, shoe, leaf)
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, armw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.077, 0.083, 0.064, 0.054, 0.059, 0.063, 0.057, 0.038, 0.033],
        lambda t, v: (v, t),
    )
    oval(h, 0.035 * X, 0.037 * Y, 0.039 * Z, skin, armw(1))
    oval(a, 0.094 * X, 0.113 * Y, 0.091 * Z, nacre, group(upper), 18, 13)
    for i in [0.08, 0.113, 0.733, 0.829, 0.904]:
        tube(
            lambda t: sleeve(i + 0.009 * sin(12 * t), t),
            0.0038,
            armw(i),
            ivory if i < 0.8 else vein,
            28,
        )
    w = group(f"Stole.{s}")

    def strip(t, v):
        a = tau * v
        f = 0.012 * sin(9 * a + 5 * t) + 0.009 * cos(14 * a)
        return k + V(
            (
                s * (0.034 + 0.092 * t) + (0.082 + f) * sin(a),
                -0.012 + 0.097 * t + (0.104 + f) * cos(a),
                0.081 - 0.647 * t + 0.138 * t * cos(a) + 0.027 * sin(7 * a),
            )
        )

    grid(24, 45, lambda t, v: (strip(t, v), w, (v, t)), panel)
    for i in [0.017, 0.063, 0.13, 0.926, 0.956]:
        tube(lambda t: strip(i, t), 0.004, w, cream if i < 0.9 else ivory, 44, 5)
    for j in range(16):
        p = strip(0.963, j / 16)
        arc([p, p - 0.058 * Z + 0.006 * X, p - 0.089 * Z], 0.0015, w, parchment, 7, 4)
    # Small wings cup the ends of the crib when the ward answers.
    w = group(f"Cover.{s}")
    arc(
        [k, k + 0.079 * F + 0.132 * Z, k + 0.176 * F + 0.213 * Z],
        lambda t: 0.034 * (1.013 - t),
        w,
        ivory,
        16,
        7,
    )
    for i in range(11):
        u = i / 10
        p = k + 0.146 * u * Z + 0.094 * u * F
        q = p + 0.327 * F + 0.154 * Z - 0.071 * s * X + u * 0.087 * Z
        feather(p, q, Z, 0.039, w, cream if i % 2 else silk)

nail = finish("Nail", (0.613, 0.424, 0.329))
stain = finish("Indigo stain", (0.036, 0.029, 0.033))


def finger(pts, w, r=0.012):
    arc(pts, lambda t: r * (1.12 - 0.301 * t), w, skin, 16, 9)
    p = pts[-1]
    oval(p, X * r * 0.842, Y * r * 0.911, Z * r * 0.839, skin, w, 12, 7)
    axis = (p - pts[-2]).normalized()
    cross = axis.cross(F).normalized()
    oval(p + 0.008 * F, 0.006 * axis, 0.005 * cross, 0.0015 * F, nail, w, 10, 6)
    for k in (1, 2):
        p = pts[k]
        arc(
            [
                p - 0.006 * cross + 0.011 * F,
                p + 0.002 * cross + 0.012 * F,
                p + 0.007 * cross + 0.011 * F,
            ],
            0.0008,
            w,
            blush,
            4,
            4,
        )


for s in sides:
    w = group(f"Hand.{s}")
    p = arms[s][2] + 0.056 * F + 0.009 * Z
    oval(p, 0.043 * X, 0.073 * Y, 0.032 * Z, skin, w, 19, 11)
    for i in range(4):
        a = p + 0.017 * s * X - 0.016 * i * s * X
        finger(
            [
                a + 0.024 * F,
                a + 0.069 * F,
                a + 0.092 * F + 0.014 * Z,
                a + 0.098 * F + 0.032 * Z - 0.016 * X * s,
            ],
            w,
            0.011,
        )
    finger(
        [
            p + 0.027 * X * s,
            p + 0.039 * X * s + 0.039 * F + 0.031 * Z,
            p + 0.028 * X * s + 0.058 * F + 0.053 * Z,
            p + 0.001 * X * s + 0.068 * F + 0.056 * Z,
        ],
        w,
        0.014,
    )

# A true rectangular cot. The lining descends from all four rails into a
# pressed mattress. The coverlet hangs from a separate cloth joint.
w = group("Cradle")


def place(x, y, z):
    return cot + V((x, y, z))


for s in sides:
    for side in sides:
        a = place(s * 0.387, 0.2 * side, 0)
        beam(a - 0.011 * Z, a + 0.331 * Z, 0.014, 0.014, w, brass)
        for h in [0, 0.039, 0.218, 0.261, 0.309]:
            ring(a + h * Z, 0.018 * X, 0.018 * Y, 0.005, w, leaf, 14, 5)
        oval(a + 0.338 * Z, 0.019 * X, 0.019 * Y, 0.027 * Z, leaf, w)
        bead(a + 0.366 * Z, 0.007, w, leaf)

    def arch(t):
        return place(0.387 * s, -0.2 * cos(pi * t), 0.227 + 0.151 * sin(pi * t))

    tube(arch, 0.009, w, leaf, 29)
    for j in range(5):
        a = arch((j + 1) / 6)
        b = V((a.x, a.y, 1.437))
        arc([a, b], 0.005, w, brass, 7)
        bead(a - 0.021 * Z, 0.011, w, leaf)
        bead(b + 0.017 * Z, 0.009, w, leaf)
    for j in [0, 0.031, 0.211, 0.239]:
        beam(
            place(-0.383, 0.201 * s, j),
            place(0.383, 0.201 * s, j),
            0.009,
            0.011,
            w,
            leaf if j == 0.031 or j == 0.239 else brass,
        )
        beam(
            place(0.387 * s, -0.201, j),
            place(0.387 * s, 0.201, j),
            0.009,
            0.011,
            w,
            leaf if j == 0.031 or j == 0.239 else brass,
        )
    for i in range(11):
        t = i * 0.071 - 0.355
        p = place(t, 0.201 * s, 0.008)
        arc([p, p + 0.214 * Z], 0.005, w, brass, 5)
        for j in [0.047, 0.167]:
            bead(p + j * Z, 0.009, w, leaf)
        if i < 10:
            tube(
                lambda u: p
                + 0.036 * X
                + 0.109 * Z
                + 0.036 * X * sin(tau * u)
                + 0.081 * Z * cos(tau * u),
                0.0035,
                w,
                leaf,
                21,
                4,
            )

    def liner(t, v, side):
        q = (0.018 + 0.008 * sin(54 * v + 3 * t)) * (1 - 0.769 * sin(pi * t))
        if side:
            return place(
                0.743 * (v - 0.5),
                s * (0.166 + q),
                0.011 + 0.227 * t + 0.014 * sin(34 * v) * t,
            )
        return place(
            s * (0.339 + q),
            0.364 * (v - 0.5),
            0.011 + 0.226 * t + 0.009 * sin(21 * v) * t,
        )

    for side in [0, 1]:
        grid(13, 51, lambda t, v: (liner(t, v, side), w, (v, t)), cream)
        tube(lambda t: liner(1, t, side), 0.017, w, silk, 52)
        for j in range(12):
            tube(lambda t: liner(t, (j + 0.5) / 12, side), 0.005, w, parchment, 12, 4)
beam(place(-0.376, 0, 0.036), place(0.376, 0, 0.036), 0.034, 0.197, w, parchment)
for j in range(10):
    p = place(-0.334 + 0.074 * j, 0, 0.067)
    oval(p, 0.059 * X, 0.186 * Y, 0.044 * Z, cream, w, 15, 7)
oval(place(0.249, 0.011, 0.121), 0.106 * X, 0.154 * Y, 0.044 * Z, silk, w, 17, 9)
w = group("Cloth")


def fall(t, v):
    q = path(
        [
            place(-0.211, -0.082, 0.084),
            place(-0.221, -0.163, 0.216),
            place(-0.219, -0.207, 0.263),
            place(-0.205, -0.247, 0.214),
            place(-0.195, -0.257, -0.093),
            place(-0.196, -0.239, -0.31),
            place(-0.209, -0.207, -0.434),
        ],
        t,
    )
    return (
        q
        + 0.206 * (v - 0.5) * X
        + 0.012 * Y * sin(31 * v - 4 * t)
        + 0.011 * Z * sin(15 * v + 7 * t)
        - 0.082 * Z * t**5 * cos(v * 6)
    )


def clothweight(t):
    return mix("Cradle", "Cloth", ease((t - 0.478) * 4))


grid(43, 35, lambda t, v: (fall(t, v), clothweight(t), (v, t)), panel)
for v in [0.011, 0.029, 0.936, 0.981]:
    tube(lambda t: fall(t, v), 0.003, clothweight, cream, 39, 4)
for j in range(27):
    a = fall(0.98, (j + 0.5) / 27)
    end = a - Z * rand(0.041, 0.154)
    arc([a, a - 0.028 * Z + 0.007 * F, end], rand(0.0009, 0.0028), w, cream, 9, 4)
# The call of the empty bed becomes a wake of moths, with a crest
# luminous enough to read from behind the fighter.
w = group("Hush")
for j in range(9):
    t = j / 8
    p = (
        hush
        + (1.921 - 0.721 * abs(t - 0.5)) * F
        + (t - 0.5) * 1.451 * X
        + sin(4 * pi * t) * 0.196 * Z
    )
    oval(p, 0.011 * X, 0.008 * Y, 0.052 * Z, leaf, w, 10, 6)
    for s in sides:
        for k in [0, 1]:
            d = 0.091 * s * X + (0.068 - 0.133 * k) * Z + 0.043 * Y
            oval(
                p + 0.571 * d,
                d * 0.641,
                0.013 * Y,
                0.031 * Z - 0.013 * X * s,
                flash,
                w,
                11,
                6,
            )
        arc([p + 0.044 * Z, p + 0.017 * X * s + 0.067 * Z], 0.002, w, leaf)
    tube(lambda u: hush.lerp(p, u) + 0.111 * Z * sin(pi * u), 0.003, w, flash, 16, 4)
mesh.finish("Night round in the empty ward")
counts = dict(Idle=143, Move=52, Attack=109, Hit=27, Victory=129, Yield=95)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 109, b / 109, c / 109, d / 109)

    step = float(name == "Move")
    inhale = cue(1, 20, 31, 53)
    sweep = cue(11, 29, 39, 61)
    vent = cue(32, 53, 53.01, 77)
    recover = cue(57, 71, 82, 109)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.041 * step * cos(p)
            - 0.055 * inhale
            + 0.037 * vent
            + 0.041 * hit,
            -0.008 * breath + 0.089 * inhale - 0.11 * vent + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.052 * vent
            - 0.054 * back
            - 0.097 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.193 * step * cos(phase) * F + 0.119 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        0.033 * breath
        - 0.116 * step * sin(p)
        + -0.142 * inhale
        + 0.104 * vent
        - 0.126 * hit
        + 0.139 * trace,
    ) @ Q(
        X,
        0.019 * sin(p)
        + 0.087 * step
        - 0.124 * inhale
        + 0.179 * vent
        - 0.253 * hit
        + 0.153 * back
        - 0.147 * trace
        + 0.361 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.068 * breath
            - 0.15 * inhale
            - 0.157 * vent
            + 0.17 * trace
            - 0.081 * listen
            + 0.128 * hit,
        )
        @ Q(
            X,
            -0.423
            + 0.058 * sin(p)
            + 0.647 * inhale
            - 0.174 * vent
            + 0.149 * recover
            + 0.314 * back
            - 0.177 * trace
            + 0.88 * bow,
        ),
    )
    key("Crest", Q())
    lift = (
        Q(
            Z,
            0.046 * sin(p)
            + 0.073 * step * sin(p)
            - 0.127 * inhale
            + 0.136 * vent
            + 0.076 * trace,
        )
        @ Q(
            X,
            -0.038 * breath - 0.219 * inhale + 0.117 * vent - 0.142 * hit + 0.228 * bow,
        )
        @ Q(
            Y,
            0.089 * breath
            + 0.041 * step * sin(p)
            + 0.091 * back
            + 0.12 * sin(3 * p) * listen,
        )
    )
    shift = V(
        (
            0.036 * sin(p)
            + 0.033 * step * cos(p)
            - 0.096 * inhale
            + 0.077 * vent
            + 0.06 * hit,
            -0.017 * breath
            - 0.035 * step
            + 0.057 * inhale
            - 0.435 * vent
            + 0.067 * back
            - 0.121 * trace
            - 0.149 * kneel,
            0.024 * breath
            + 0.068 * step
            + 0.387 * inhale
            + 0.273 * vent
            + 0.154 * hit
            + 0.578 * trace
            - 0.271 * kneel,
        )
    )
    # Both hands follow one rigid frame. Limit the common displacement
    # against both reach spheres before solving the two elbows.
    for _ in range(4):
        for a, k, h in arms.values():
            start = chest + turn @ (a - chest)
            d = cot + shift + lift @ (h - cot) - start
            shift -= d.normalized() * max(
                0, d.length - (a - k).length - (h - k).length + 0.002
            )
    key("Cradle", lift, shift)
    key(
        "Cloth",
        lift.inverted()
        @ Q(
            X,
            0.023 * sin(p)
            + 0.191 * step * cos(p)
            + 0.44 * inhale
            - 0.536 * vent
            + 0.28 * recover
            - 0.314 * hit
            + 0.124 * bow,
        )
        @ Q(Y, 0.094 * cos(p) + 0.186 * inhale - 0.133 * vent),
    )
    key("Hush", lift.inverted())
    b = rig.pose.bones["Hush"]
    b.scale = V((1, 1, 1)) * (0.0001 + cue(37, 53, 53.01, 69))
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        target = cot + shift + lift @ (h - cot)
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.468 * X + 0.277 * Y - 0.995 * Z
        )
        assert slide.length < 0.00001
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", lift, target - h)
        key(
            f"Temple.{s}",
            Q(
                X,
                0.096 * breath
                + 0.116 * step
                - 0.094 * inhale
                - 0.16 * vent
                + 0.138 * hit
                - 0.177 * trace,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.019
                    + 0.014 * sin(p + s)
                    + 0.081 * step
                    + 0.183 * kneel
                    + 0.077 * hit
                    + 0.139 * vent
                    + 0.062 * inhale
                ),
            )
            @ Q(X, 0.002 + 0.033 * cos(2 * p + s) - 0.082 * step - 0.017 * vent),
        )
        key(
            f"Stole.{s}",
            bottom.inverted()
            @ Q(
                Y,
                -s
                * (
                    0.136
                    + 0.065 * breath
                    + 0.157 * step
                    + 0.323 * kneel
                    + 0.183 * hit
                    + 0.138 * vent
                ),
            )
            @ Q(X, 0.073 + 0.063 * cos(p + s) + 0.093 * step - 0.047 * vent),
        )
        key(
            f"Cover.{s}",
            bottom.inverted()
            @ lift
            @ Q(
                Y,
                -s
                * (
                    0.041
                    + 0.073 * breath
                    + 0.611 * inhale
                    - 0.642 * vent
                    + 0.518 * back
                    + 0.392 * bow
                    + 0.391 * listen
                ),
            )
            @ Q(X, -0.054 - 0.078 * sin(p) - 0.161 * inhale + 0.26 * vent),
        )
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.081
                    + 0.108 * sin(p)
                    + 0.311 * step
                    + 0.32 * inhale
                    + 0.46 * vent
                    + 0.214 * hit
                    + 0.375 * trace
                    - 0.248 * bow
                ),
            )
            @ Q(Z, s * (0.081 + 0.091 * breath + 0.229 * inhale - 0.338 * vent)),
        )
        key(
            f"Vane.{s}",
            Q(
                Y,
                -s
                * (
                    0.029
                    + 0.099 * sin(p - 0.891)
                    + 0.178 * step
                    + 0.046 * inhale
                    + 0.331 * vent
                    + 0.21 * trace
                    - 0.183 * bow
                ),
            )
            @ Q(X, 0.063 * cos(2 * p) + 0.216 * step + 0.173 * hit),
        )


bake(rig, tuple(counts.values()), pose)
