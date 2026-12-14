"""Amon Pleat • Wool carder. Blender 4.3 -- model.glb."""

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
    "Amon Pleat", bpy.data.armatures.new("The Vigil of Cold Ash")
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
rng = random.Random(9138)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.022, 1.929))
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
    shoulder = V((s * 0.253, 0, 1.643))
    elbow = V((s * 0.351, -0.012, 1.296))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((0.427 * s, -0.406 + 0.043 * s, 1.397 - 0.081 * s))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
digit = {}
for s in sides:
    h = arms[s][2]
    for i in range(5):
        if i:
            d = ((i - 2.459) * 0.151 * s * X + 0.133 * F + Z).normalized()
            p = h + 0.027 * s * (i - 2.5) * X + (0.126 - 0.008 * (i - 2.1) ** 2) * Z
            length = [0.0, 0.096, 0.104, 0.097, 0.081][i]
            q = p + 0.441 * length * d
            r = q + 0.319 * length * d + 0.007 * F
            b = r + 0.237 * length * d + 0.008 * F
        else:
            p = h - 0.033 * s * X + 0.016 * F + 0.029 * Z
            q = p - 0.036 * s * X + 0.014 * F + 0.027 * Z
            r = q - 0.016 * s * X + 0.008 * F + 0.023 * Z
            b = r - 0.014 * s * X + 0.004 * F + 0.021 * Z
        if s == 1 and i:
            q = p + 0.023 * F + 0.019 * Z
            r = q + 0.029 * F - 0.009 * Z
            b = r + 0.009 * F - 0.029 * Z
        if s == 1 and i == 0:
            q = p - 0.013 * X + 0.038 * F + 0.023 * Z
            r = q + 0.017 * X + 0.017 * F + 0.016 * Z
            b = r + 0.027 * X + 0.002 * F + 0.003 * Z
        digit[s, i] = p, q, r, b
        for j, (a, k) in enumerate([(p, q), (q, r), (r, b)]):
            joint(
                f"Digit.{s}.{i}.{j}",
                a,
                k,
                f"Hand.{s}" if not j else f"Digit.{s}.{i}.{j-1}",
            )
comb = arms[1][2] + 0.047 * F + 0.093 * Z
joint("Comb", comb, comb + 0.31 * Z, "Hand.1")
joint("Fleece", V((-0.226, 0.064, 1.61)), V((-0.346, 0.131, 0.62)), "Chest")
joint("Braid", head + 0.121 * F - 0.124 * Z, head + 0.149 * F - 0.263 * Z, "Head")
joint(
    "Roving",
    arms[-1][2] + 0.026 * F + 0.076 * Z,
    arms[-1][2] + 0.221 * F + 0.076 * Z,
    "Hand.-1",
)
for j in range(3):
    c = V((-0.132 + j * 0.051, -0.226, 1.201))
    joint(f"Spindle.{j}", c, c - 0.241 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Smoke wool",
    Path(__file__).resolve().parents[3] / "site/factions/cinder_vigil/amon_pleat.png",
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
eye = finish("Unlit eye", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.106, 0.067, 0.038))
leather = finish("Saddle hide", (0.041, 0.027, 0.019))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.257, 0.154, 0.076), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


# Small UV islands use the portrait as a fabric atlas. Downsample once in
# Blender to keep the delivered texture in proportion to its screen coverage.
woven = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
woven.scale(672, 1008)
woven.pack()


def uv(x, y):
    return (x / 420, 1 - y / 630)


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


skin = finish("Salt skin", (0.254, 0.138, 0.091))
blush = finish("Warm ochre", (0.209, 0.115, 0.079))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Black ash", (0.014, 0.013, 0.014))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000537


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 112, -102, 112),
    (-207, 143, -71, 149),
    (-173, 153, -44, 175),
    (-121, 161, -21, 195),
    (-79, 164, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the carder’s square jaw and deep eye sockets.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 16 * g(x - 114, z + 129, 39, 46)
    f += 23 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 47 * g(x, z + 43, 27, 52)
        + 39 * g(x, z + 85, 36, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 1.3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.18 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 1 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 0.7 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 0.04 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.22 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 7 * g(x - 37, z + 80, 31, 21) + 5 * g(x, z + 85, 47, 39)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Amon. Fine pores and liver spots wrap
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


tone = np.random.default_rng(8811).normal(0.907, 0.061, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.394 * dapple(80, 2, 61, 39)
)
tone -= 0.07 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.009
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(156):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
edge = np.abs(x) / np.maximum(1, np.array([section(v)[0] for v in z[:, 0]])[:, None])
stubble = np.clip((-z - 209 + 168 * edge**1.81) / 32, 0, 1) * np.clip(
    1.62 * np.cos(a), 0, 1
)
tone *= 1 - 0.67 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.574, 0.421, 0.347]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Amon • cheeks", width=W, height=D)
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


grid(109, 127, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.176 * Z, 0.083 * X, 0.081 * Y, 0.152 * Z, skin, torso, 26, 17)
sun = finish("Ash", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Fibre light", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-9.6 + 23.4 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.49 - s * 0.024, 0.471)
    for r, d, m in [
        (0.0096, 0.00222, eye),
        (0.0037, 0.0028, sable),
    ]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00152, H, pearl)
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
    for i in range(33):
        x = 16 + i * 3.51
        z = 31 + 14 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0026 * (1.021 - t),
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
    for i in [0]:
        tube(
            lambda t: facepos(s * (39 + 82 * t), -12 - i * 11 - 23 * sin(pi * t), 1),
            lambda t: 0.0006 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 31, -102, 3), 0.005 * X, 0.002 * F, 0.0022 * Z, umber, H)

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
    x = 156 * (u - 0.5)
    z = (
        -168
        - 12 * abs(2 * u - 1) ** 2
        + ((5 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (6.8 + 4.6 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.105, 0.042, 0.032), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.476, 0.327, 0.279]) + grad * np.array(
    [-0.051, -0.093, -0.059]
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
tar = finish("Pitch", (0.018, 0.014, 0.012))
hemp = finish("Hemp", (0.222, 0.142, 0.076))
pale = finish("Hemp fibre", (0.328, 0.236, 0.142))
soot = finish("Charcoal", (0.014, 0.011, 0.009))
patina = finish("Copper loop", (0.469, 0.216, 0.083), 0.69, 0.294)
scar = finish("Spar cut", (0.328, 0.13, 0.088))
silver = finish("Iron filings", (0.108, 0.093, 0.087), rough=0.892)
for s in sides:
    for i in range(103):
        x = rand(-0.061, 0.98)
        z = rand(-265, -218 + 164 * abs(x) ** 1.81)
        w = section(z)[0]
        q = facepos(s * x * w, z, 1.4)
        arc(
            [
                q,
                q + 0.0016 * s * X + 0.003 * F - 0.005 * Z,
                q + 0.0033 * F + rand(-0.004, 0.005) * s * X - rand(0.006, 0.017) * Z,
            ],
            lambda t: 0.0023 * (1.022 - t),
            H,
            rng.choice([hair, soot, hair, silver, tar]),
            6,
            4,
        )
    for i in range(43):
        x = rand(4, 81)
        z = -126 - 26 * (x / 81) ** 2 + rand(-12, 3)
        tube(
            lambda t: facepos(
                s * (x + 28 * t), z - 21 * t - 6 * t * (x / 81), 3 + 11 * sin(t * pi)
            ),
            lambda t: 0.0021 * (1.126 - t),
            H,
            rng.choice([hair, hair, tar, silver]),
            8,
            5,
        )
    for i in range(32):
        x = rand(73, 95)
        z = -159 + rand(-13, 7)
        tube(
            lambda t: facepos(s * (x + 9 * t), z - 54 * t, 2 + 13 * sin(t * pi)),
            lambda t: 0.0026 * (1.1 - t),
            H,
            rng.choice([tar, hair, soot]),
            8,
            5,
        )
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (9 + 99 * t), 86 + 15 * j + 8 * sin(pi * t * 1.32), 0.58
            ),
            lambda t: 0.00064 * sin(pi * t),
            H,
            blush,
            25,
            4,
        )


# A dark underlayer wraps the occiput and temples. Lay curls in offset
# rows with different twist, radius, length and highlights.
def dome(a, t, r=0):
    bottom = 158 * cos(a) + 29 * cos(2 * a) + 88
    z = bottom + (282 - bottom) * t
    w, y, d = section(z)
    p = pt(w * sin(a), y - d * cos(a) * abs(cos(a) + 1e-8) ** (-0.214), z)
    return p + (p - head).normalized() * (0.003 + r)


grid(26, 63, lambda t, v: (dome(1.061 + (tau - 2.122) * v, t * 0.819), H, (t, v)), hair)
warm = finish("Umber glints", (0.064, 0.057, 0.054), rough=0.88)
hair.roughness = 0.872
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
# Braided fork at the chin, thinning widow’s peak, long curls behind the ears.
b = group("Braid")
for s in sides:
    oval(pt(s * 76, -169, -209), 0.037 * X, 0.023 * Y, 0.041 * Z, whisker, H)
    for i in range(27):
        a = s * (1.067 + i * 0.064)
        p = dome(a, 0.036)
        h = rand(0.251, 0.393)

        def fall(t):
            return (
                p
                + (0.011 * sin(26 * t + i) + s * (0.054 * t + 0.006)) * X
                + (0.011 * sin(t * 28 + i) + 0.094 * t) * Y
                - h * t * Z
            )

        tube(
            fall,
            lambda t: 0.012 * (1.017 - t),
            H,
            rng.choice([hair, warm, hair]),
            24,
            6,
        )
        tube(
            lambda t: fall(t) + 0.011 * s * X + 0.004 * F,
            lambda t: 0.002 * (1 - t),
            H,
            whisker,
            17,
            4,
        )
    for i in range(34):
        x = rand(3, 83)
        arc(
            [
                facepos(x * s, -121, 3),
                facepos((x + 17) * s, -147, 19),
                pt((91 + 0.291 * x) * s, -246, -206 - rand(0, 39)),
            ],
            lambda t: 0.0036 * (1.07 - t),
            H,
            silver if i % 3 else warm,
            11,
            5,
        )
    for j in range(3):
        tube(
            lambda t: facepos(s * (49 + 81 * t), -22 - 7 * j - 17 * sin(pi * t), 0.82),
            lambda t: 0.00085 * sin(pi * t),
            H,
            fold if j == 0 else skin,
            17,
            4,
        )
    for i in range(53):
        x = rand(0.117, 0.953)
        p = facepos(s * x * 143, -186 + 51 * x, 2)
        q = pt(s * 24, -258, -301)
        arc(
            [p, p.lerp(q, 0.51) + 0.007 * s * X + 0.019 * F, q],
            lambda t: 0.0059 * (1 - 0.692 * t),
            H,
            rng.choice([warm, silver, hair, whisker]),
            12,
            4,
        )
for j in range(3):

    def plait(t):
        a = 26 * t + tau * j / 3
        return (
            head
            + 0.109 * F
            - 0.131 * Z
            + 0.084 * t * F
            - 0.17 * t * Z
            + 0.021 * (1 - 0.61 * t) * (X * cos(a) + F * sin(a))
        )

    tube(plait, lambda t: 0.017 * (1 - 0.473 * t), b, warm if j else silver, 32, 7)
    for i in range(4):
        tube(
            lambda t: plait(t)
            + 0.013 * (X * cos(i * 1.571) + F * sin(i * 1.571)) * (1 - 0.43 * t),
            lambda t: 0.0029 * (1 - 0.42 * t),
            b,
            silver if i == 0 else hair,
            33,
            4,
        )
ring(head + 0.188 * F - 0.286 * Z, 0.021 * X, 0.019 * F, 0.005, b, brass)
for j in range(4):
    tube(
        lambda t: facepos(181 * (t - 0.5), 79 + 17 * j + 3 * sin(11 * t), 1.08),
        lambda t: 0.00051 * sin(pi * t),
        H,
        blush,
        23,
        4,
    )
# Comb loose grey hairs back along the temple. The crown is bare.
for s in sides:
    for j in range(78):
        a = s * rand(0.912, 2.743)
        u = rand(0.016, 0.752)

        def backcomb(t):
            return dome(
                a + s * 0.588 * t,
                u * (1 - t) + 0.046 * t,
                0.003 + 0.009 * sin(t * pi) + 0.002 * sin(17 * t + j),
            )

        tube(
            backcomb,
            lambda t: 0.0029 * (1.019 - t),
            H,
            rng.choice([silver, hair, warm, whisker]),
            14,
            4,
        )
    for j in range(28):
        a = s * rand(1.121, 2.113)
        p = dome(a, 0.029)
        length = rand(0.133, 0.316)
        tube(
            lambda t: p
            + s * (0.041 * t + 0.011 * sin(23 * t + j)) * X
            + 0.112 * t * Y
            - 0.069 * t * F
            - length * t * Z,
            lambda t: 0.0021 * (1 - t),
            H,
            rng.choice([hair, warm, whisker]),
            23,
            4,
        )
    for j in range(59):
        x = rand(0.056, 0.948)
        p = facepos(s * (12 + 118 * x), -139 + rand(-22, 22), 2.1)
        q = pt(s * (14 + 32 * x), -241, -307)
        arc(
            [p, p.lerp(q, 0.451) + 0.014 * F + 0.006 * s * X, q + 0.009 * s * X],
            lambda t: 0.0039 * (1 - 0.711 * t),
            H,
            rng.choice([whisker, silver, wood, hair]),
            12,
            5,
        )
for i in range(21):
    a = i * tau / 21

    def fibre(t):
        r = 0.031 - 0.013 * t
        return (
            head
            + (0.108 + 0.084 * t) * F
            - (0.133 + 0.166 * t) * Z
            + r * (X * sin(17 * t + a) + F * cos(17 * t + a))
        )

    tube(
        fibre,
        lambda t: 0.0029 * (1 - 0.569 * t),
        b,
        rng.choice([whisker, warm, silver]),
        23,
        4,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.226, 0.183, 1.279),
            (0.228, 0.172, 1.411),
            (0.274, 0.204, 1.519),
            (0.249, 0.145, 1.608),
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
        uv(181 + 12 * sin(tau * v), 197 - 45 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(235 + 26 * t, 383 + 14 * v)),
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


# Coarse wool with staggered tufts along a twisted staple. Only the
# longest locks need flyaways; the short fibres read in the atlas.
pelt = finish("Grave wool", (0.224, 0.177, 0.131), rough=0.911)
grease = finish("Lanolin", (0.329, 0.249, 0.183), rough=0.847)
tawny = finish("Firelint", (0.194, 0.036, 0.011), rough=0.837)


def staple(p, q, w, fine=True):
    n = (q - p).normalized()
    u = n.cross(X).normalized()
    v = n.cross(u)
    r = rand(0.011, 0.024)
    twist = rand(9, 21)
    a = rand(1, 5)

    def curl(t, phase, r0):
        d = twist * t + a + phase
        return p.lerp(q, t) + r0 * (1 - 0.68 * t) * (cos(d) * u + sin(d) * v)

    tube(
        lambda t: curl(t, 0, r),
        lambda t: r * (1 - 0.981 * t),
        w,
        rng.choice([pelt, grease, whisker]),
        17,
        5,
    )
    if fine:
        tube(
            lambda t: curl(t, 0.441, r * 1.713),
            lambda t: 0.0027 * (1.033 - t),
            w,
            rng.choice([pale, hemp, whisker]),
            21,
            4,
        )


# Split tunic with a patched, burnt orange facing.
for s in sides:

    def loom(t, v):
        a = s * (0.293 + 0.083 * t + v * (pi - 0.29 - 0.082 * t))
        u = 0.837 - 0.702 * min(1, t / 0.49)
        q = jerkin(u, a, 0.029 + 0.011 * sin(42 * v + t * 4))
        return q + max(0, (t - 0.49) / 0.51) * V(
            (
                0.143 * sin(a),
                -0.131 * cos(a),
                -0.616 - 0.072 * v + 0.053 * sin(14 * v) + 0.017 * sin(39 * v),
            )
        )

    def garment(t):
        return mix("Chest", f"Apron.{s}", ease((t - 0.171) / 0.273))

    grid(
        43,
        57,
        lambda t, v: (loom(t, v), garment(t), uv(149 + 38 * v, 271 + 141 * t)),
        panel,
    )
    tube(lambda v: loom(1, v), 0.011, garment(1), tawny, 69, 6)
    tube(lambda t: loom(t, 0), 0.007, garment, leather, 45)
    for i in range(26):
        t = 0.047 + 0.036 * i
        arc(
            [loom(t, 0.008) + 0.005 * F, loom(t + 0.024, 0.036) + 0.005 * F],
            0.0028,
            garment(t),
            straw,
            5,
            4,
        )
        arc(
            [loom(t, 0.036) + 0.005 * F, loom(t + 0.024, 0.008) + 0.005 * F],
            0.0028,
            garment(t),
            straw,
            5,
            4,
        )
        if s < 0 and i % 4 == 1:
            p = loom(t, 0.007) + 0.012 * F
            oval(p, 0.027 * X, 0.009 * F, 0.027 * Z, brass, garment(t), 14, 7)
            for j in [-1, 1]:
                bead(p + 0.006 * j * X + 0.009 * F, 0.004, garment(t), tar)
    for j in range(15):
        p = loom(1, rand(0.014, 0.991))
        arc(
            [p, p + 0.008 * Y - 0.021 * Z, p + rand(-0.014, 0.023) * X - 0.063 * Z],
            lambda t: 0.003 * (1 - t),
            garment(1),
            tawny,
            4,
            4,
        )


# Gravedigger's pelt and curled horn hang diagonally from the left shoulder.
def hide(t, v):
    a = pi * (v - 0.57) * 1.069
    x = 0.259 + 0.119 * t + 0.021 * sin(v * 19)
    return V(
        (
            -0.181 - 0.196 * sin(t * pi * 0.721) - (0.213 - 0.166 * t) * cos(a),
            0.074 + 0.304 * sin(a) + 0.079 * t,
            1.723 - 1.104 * t + 0.041 * cos(9 * a),
        )
    )


def peltW(t):
    return mix("Chest", "Fleece", ease(t / 0.381))


grid(39, 31, lambda t, v: (hide(t, v), peltW(t), uv(88 + 33 * v, 109 + 233 * t)), panel)
for j in range(129):
    t = rand(0, 0.916)
    v = rand(0.017, 0.973)
    p = hide(t, v)
    q = p + 0.034 * X * sin(t * 22) + 0.056 * Y - rand(0.124, 0.306) * Z
    staple(p, q, peltW(t), j % 2 == 1)
for s in sides:
    for i in range(4):
        p = V((s * (0.107 + 0.058 * i), 0.043, 1.658 - 0.017 * i))
        textile(p, 0.146 * X, 0.219 * Y, 0.116 * Z, torso, (167, 147))
        for j in range(8):
            u = p + (0.09 - 0.016 * j) * Z + 0.206 * F
            staple(u, u + 0.107 * s * X + 0.041 * Y - rand(0.096, 0.218) * Z, torso)
for i in range(42):
    p = hide(rand(0.006, 0.177), rand(0.097, 0.827)) + 0.011 * Z
    staple(p, p + 0.083 * Y - 0.124 * Z - 0.057 * X, torso)


def horn(t):
    r = 0.134 - 0.097 * t
    return V((-0.511 - 0.041 * t, -0.031 + r * sin(6 * t), 1.596 + r * cos(6 * t)))


tube(horn, lambda t: 0.068 * (1.027 - t), torso, hemp, 39, 11)
for j in range(26):
    t = 0.031 * j
    n = horn(t + 0.006) - horn(t)
    r = 0.069 * (1.044 - t)
    ring(horn(t), r * X, r * X.cross(n).normalized(), 0.004, torso, whisker, 11, 4)
leather_band(lambda t, d: jerkin(0.291 + d, tau * t, 0.061), lambda t: waist, 0.076)
buckle(jerkin(0.291, 0.041, 0.086), -0.041, waist, 0.046)
for j in range(3):
    w = group(f"Spindle.{j}")
    p = V((-0.132 + j * 0.051, -0.226, 1.201))
    q = p + 0.079 * F - (0.193 + 0.054 * j) * Z - 0.046 * X
    arc([p, q], 0.012, w, wood)
    arc([q + 0.083 * Z, q - 0.131 * Z], 0.009, w, brass)
    for i in range(11):
        r = 0.021 + 0.013 * sin(i * pi / 11)
        ring(
            q + (0.041 - 0.008 * i) * Z,
            r * X,
            r * Y,
            0.005,
            w,
            pelt if i % 3 else pale,
            11,
            4,
        )
for i in range(9):
    ring(
        V((0.207, -0.263, 1.163 - i * 0.006)),
        0.067 * X,
        0.079 * Z,
        0.005,
        waist,
        tawny if i % 3 else copper,
        24,
    )
for s in sides:
    for i in range(35):
        a = rand(-1.7, 1.9)
        p = V(
            (
                s * (0.211 + 0.181 * cos(a)),
                0.011 + 0.201 * sin(a),
                1.744 + rand(-0.073, 0.019),
            )
        )
        q = p + (0.053 * s * X + 0.039 * Y - rand(0.091, 0.214) * Z)
        staple(p, q, torso, i % 3 == 1)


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

    limit = 1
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
        lambda u, v: uv(231 + 16 * sin(tau * v), 391 + 126 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 605 - 51 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (124, 578))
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
        [0.089, 0.098, 0.094, 0.078, 0.084, 0.077, 0.073, 0.062, 0.039],
        lambda u, v: uv(
            245 + 14 * sin(tau * v),
            117 + 66 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (221, 161))
    for i in [0.223, 0.314, 0.637, 0.675]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(239, 141 if i < 0.55 else 166, 14, 17),
        )

    for i in range(13):
        t = 0.531 + 0.033 * i
        tube(
            lambda v: sleeve(t + 0.036 * v, v),
            0.006,
            sw(t),
            leather if i % 3 else iron,
            32,
            7,
        )
        for v in [0.311, 0.369]:
            bead(sleeve(t + 0.036 * v, v), 0.0057, sw(t), brass)
    for t in [0.147, 0.372, 0.96]:
        for j in [0, 1]:
            tube(
                lambda v: sleeve(t + 0.018 * j, v),
                0.008,
                sw(t),
                iron if j == 0 else brass,
                33,
            )
        buckle(sleeve(t, 0.43) + 0.012 * F, 0.187 * s, sw(t), 0.019)
    for i in range(12):
        t = 0.57 + i * 0.031
        tube(
            lambda v: leg(t - 0.031 * v, v),
            0.006,
            lw(t),
            leather if i % 3 else iron,
            32,
        )
    buckle(leg(0.847, 0.5) + 0.019 * F, 0, lw(0.847), 0.042)
    for i in range(4):
        bead(leg(0.689 + 0.039 * i, 0.492), 0.006, lw(0.813), brass)
# Both palm tattoos run over the thenar pad rather than floating in front
# of it. The long fingers curl at the knuckle, middle and distal joints.
mark = finish("Kiln tally", (0.009, 0.007, 0.006), rough=0.796)
nail = finish("Wax nail", (0.321, 0.189, 0.146), rough=0.53)
for s in sides:
    a, k, h = arms[s]
    w = group(f"Hand.{s}")

    def palm(t, u, r=0):
        b = tau * u
        rx, ry, z = profile(
            [
                (0.023, 0.016, -0.015),
                (0.043, 0.027, 0.009),
                (0.053, 0.034, 0.059),
                (0.061, 0.028, 0.106),
                (0.057, 0.023, 0.125),
                (0.041, 0.009, 0.136),
            ],
            t,
        )
        return h + (rx + r) * sin(b) * X + (ry + r) * cos(b) * F + z * Z

    grid(24, 33, lambda t, u: (palm(t, u), w, (t, u)), skin)
    for j in range(2):

        def line(t, u):
            v = (t - 0.5) * 0.393
            return palm(
                0.366 + j * 0.211 + 0.108 * u + 0.007 * sin(17 * t + j), v, 0.00124
            )

        grid(21, 4, lambda t, u: (line(t, u), w, (t, u)), mark)
    for i in range(5):
        p, q, r, b = digit[s, i]
        for j, (u, v) in enumerate([(p, q), (q, r), (r, b)]):
            w = group(f"Digit.{s}.{i}.{j}")
            radius = (0.016 if i == 0 else (0.0127 if i == 4 else 0.0142)) * (
                1 - 0.083 * j
            )
            arc([u, v], lambda t: radius * (1 - 0.123 * sin(pi * t)), w, skin, 5, 8)
            oval(u, radius * X, radius * Y, radius * Z, skin, w, 10, 6)
            if i and j:
                arc(
                    [
                        u + 0.011 * F - 0.007 * X,
                        u + 0.014 * F,
                        u + 0.011 * F + 0.007 * X,
                    ],
                    0.0011,
                    w,
                    blush,
                    4,
                    4,
                )
            if j == 2:
                oval(
                    v,
                    0.91 * radius * X,
                    0.96 * radius * Y,
                    0.86 * radius * Z,
                    skin,
                    w,
                    11,
                    6,
                )
                oval(
                    v + 0.91 * radius * Y - 0.002 * Z,
                    0.66 * radius * X,
                    0.0024 * Y,
                    0.821 * radius * Z,
                    nail,
                    w,
                    9,
                    5,
                )

# Hand card. Needle bed on the outward face and a plug of teased fibre.
w = group("Comb")
p = comb
arc(
    [p - 0.146 * Z, p + 0.178 * Z],
    lambda t: 0.018 + 0.007 * cos(t * 12),
    w,
    wood,
    24,
    11,
)
for i in range(6):
    ring(p + (0.139 + 0.012 * i) * Z, 0.026 * X, 0.026 * F, 0.005, w, brass)


def headboard(t, v):
    a = tau * v

    def edge(k):
        return (1 if k > 0 else -1) * abs(k) ** 0.264

    r = spline([0.001, 0.986, 1, 1, 0.986, 0.001], t)
    return (
        p
        + (0.147 + 0.113 * t) * Z
        + 0.146 * r * edge(cos(a)) * X
        + 0.043 * r * edge(sin(a)) * F
    )


grid(14, 27, lambda t, v: (headboard(t, v), w, uv(286 + 31 * v, 138 + 16 * t)), panel)
for j in (0, 1):
    tube(lambda v: headboard(0.185 + 0.636 * j, v), 0.006, w, brass, 27, 5)
for i in range(22):
    q = p + (0.012 * i - 0.126) * X + 0.214 * Z + 0.029 * F
    arc(
        [q, q + 0.023 * F + 0.067 * Z, q + 0.043 * F + 0.093 * Z],
        lambda t: 0.004 * (1 - 0.729 * t),
        w,
        edge,
        6,
        4,
    )
    staple(q + 0.061 * Z, q + 0.131 * Z + 0.057 * X + 0.017 * Y, w)
# Fibres flying from the palm enclose a dark imprint of the last tenant.
w = group("Roving")
p = arms[-1][2] + 0.076 * Z + 0.026 * F
for i in range(15):
    a = i * tau / 15

    def yarn(t):
        r = 0.044 + 0.177 * sin(pi * t) ** 2
        return p + 1.087 * t * F + r * (cos(7 * t + a) * X + sin(7 * t + a) * Z)

    tube(
        yarn,
        lambda t: 0.003 + 0.006 * sin(pi * t) ** 2,
        w,
        rng.choice([pale, pelt, grease]),
        38,
        5,
    )
    staple(yarn(0.811), yarn(0.811) + 0.178 * F, w, False)
q = p + 0.886 * F
oval(q, 0.079 * X, 0.036 * Y, 0.099 * Z, soot, w, 19, 13)
for s in sides:
    oval(
        q + 0.031 * s * X + 0.034 * F + 0.021 * Z,
        0.016 * X,
        0.009 * F,
        0.014 * Z,
        sun,
        w,
    )

mesh.finish("Names in the wool")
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
            0.017 * breath
            + 0.041 * step * cos(p)
            - 0.055 * inhale
            + 0.037 * vent
            + 0.041 * hit,
            -0.008 * breath
            + 0.089 * inhale
            - 0.171 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.093 * vent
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
        -0.047
        + 0.051 * breath
        + 0.096 * step * sin(p)
        - 0.337 * inhale
        + 0.286 * vent
        - 0.157 * hit
        - 0.277 * trace,
    ) @ Q(
        X,
        0.017
        + 0.029 * cos(p)
        + 0.091 * step
        - 0.129 * inhale
        + 0.172 * vent
        - 0.226 * hit
        + 0.159 * back
        + 0.314 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.066
            + 0.134 * breath
            + 0.237 * inhale
            - 0.342 * vent
            + 0.171 * hit
            + 0.383 * trace,
        )
        @ Q(X, -0.173 + 0.041 * cos(p) + 0.316 * inhale - 0.067 * trace + 0.318 * bow),
    )
    key(
        "Braid",
        Q(
            X,
            0.047 * sin(p - 0.327)
            - 0.219 * step * cos(p)
            - 0.337 * inhale
            + 0.159 * vent
            + 0.197 * hit
            - 0.232 * trace
            + 0.11 * bow,
        ),
    )
    key(
        "Fleece",
        Q(
            X,
            0.077
            + 0.081 * breath
            + 0.161 * step * cos(p)
            + 0.119 * inhale
            - 0.109 * vent
            + 0.144 * hit
            + 0.137 * trace
            - 0.271 * kneel,
        )
        @ Q(Y, 0.039 + 0.031 * breath + 0.123 * vent + 0.083 * hit),
    )
    for s in sides:
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.021
                + 0.019 * breath
                - 0.267 * step * max(0, cos(p) * s)
                - 0.132 * vent
                - 0.071 * hit
                - 0.093 * trace
                - 0.153 * kneel,
            )
            @ Q(Y, -s * (0.009 + 0.026 * step + 0.061 * inhale + 0.053 * hit)),
        )
    for j in range(3):
        key(
            f"Spindle.{j}",
            Q(
                X,
                -0.074
                - 0.167 * step * cos(p - j * 0.674)
                + 0.074 * sin(p - j * 0.631)
                - 0.091 * inhale
                - 0.146 * vent
                + 0.116 * hit
                - 0.27 * trace
                - 0.247 * bow,
            ),
        )
    key(
        "Comb",
        Q(
            X,
            -0.036 * breath
            - 0.114 * step * cos(p)
            - 0.169 * inhale
            + 0.094 * vent
            + 0.14 * hit
            - 0.138 * trace,
        ),
    )
    key("Roving")
    r = rig.pose.bones["Roving"]
    r.scale = V((1, 1, 1)) * (0.0001 + cue(37, 49, 49.01, 65))
    r.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Z,
                0.126
                + 0.041 * breath
                - 0.098 * step
                + 0.464 * inhale
                - 0.071 * vent
                + 0.191 * hit
                + 0.217 * listen,
            ) @ Q(
                X,
                0.047
                + 0.078 * breath
                + 0.139 * step * cos(p)
                + 0.684 * inhale
                - 0.021 * vent
                + 0.199 * hit
                - 0.167 * trace
                + 0.369 * bow,
            )
            target = h + V(
                (
                    0.023 * breath
                    + 0.039 * step
                    + 0.307 * inhale
                    + 0.409 * vent
                    + 0.109 * hit
                    - 0.051 * trace,
                    -0.042 * breath
                    - 0.127 * step * cos(p)
                    + 0.141 * inhale
                    - 0.389 * vent
                    + 0.087 * hit
                    - 0.029 * trace
                    + 0.127 * bow,
                    0.067
                    + 0.031 * cos(p)
                    - 0.209 * step
                    - 0.093 * inhale
                    + 0.057 * vent
                    + 0.124 * hit
                    + 0.346 * trace
                    - 0.276 * bow,
                )
            )
        else:
            hand = Q(
                Y,
                0.291
                + 0.059 * breath
                - 0.161 * step
                - 0.842 * inhale
                + 0.389 * vent
                - 0.251 * hit
                - 0.796 * trace,
            ) @ Q(
                X,
                0.081
                + 0.049 * breath
                - 0.118 * step * cos(p)
                + 0.234 * inhale
                - 0.119 * vent
                + 0.147 * hit
                + 0.211 * trace,
            )
            target = h + V(
                (
                    0.036 * breath
                    + 0.021 * step
                    - 0.259 * inhale
                    + 0.183 * vent
                    - 0.094 * hit
                    - 0.148 * trace,
                    -0.044 * breath
                    + 0.127 * step * cos(p)
                    - 0.17 * inhale
                    + 0.197 * vent
                    + 0.092 * hit
                    - 0.127 * trace
                    + 0.103 * bow,
                    0.087
                    + 0.039 * cos(p)
                    - 0.211 * step
                    + 0.049 * inhale
                    + 0.225 * vent
                    + 0.132 * hit
                    + 0.263 * trace
                    - 0.16 * bow,
                )
            )
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.006
        )
        top, bottom, slide = solve(
            a, k, h, start, target, 0.437 * s * X + 0.561 * Y - 0.864 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)

        for i in range(5):
            curl = cue(4 + i * 2, 19 + i * 2, 31 + i * 2, 49)
            bend = (
                0.066 + 0.046 * breath + 0.024 * step + 0.033 * curl
                if s == 1
                else 0.069
                + 0.094 * i
                + 0.067 * sin(p + i * 0.472)
                + 0.126 * step
                + 0.711 * curl
                - 0.054 * vent
                + 0.307 * hit
                - 0.028 * trace
                + 0.19 * kneel
            )
            for j in range(3):
                q = Q(X, bend * [0.76, 1.13, 0.67][j]) @ Q(
                    Y, s * (i - 2.41) * (0.021 + 0.061 * vent - 0.023 * curl) * (j == 0)
                )
                if i == 0:
                    q = Q(Z, s * bend * 0.676) @ Q(X, 0.634 * bend)
                key(f"Digit.{s}.{i}.{j}", q)


bake(rig, tuple(counts.values()), pose)
