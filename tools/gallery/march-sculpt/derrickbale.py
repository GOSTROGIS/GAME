"""Derrick Bale • Keeper of the west latch. Blender 4.3 -- model.glb."""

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
    "Derrick Bale", bpy.data.armatures.new("The Lock Brethren")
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
rng = random.Random(12417)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.039, 1.943))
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
    shoulder = V((s * 0.326 if s < 0 else 0.243, 0, 1.659))
    elbow = V((s * 0.475 if s < 0 else 0.371, -0.046, 1.319))
    wrist = V((-0.619, -0.291, 1.088)) if s < 0 else V((0.521, -0.173, 1.067))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.063 * Z, f"Hand.{s}")
    joint(
        f"Lock.{s}",
        V((s * 0.292, -0.184, 1.117)),
        V((s * 0.314, -0.215, 0.884)),
        "Root",
    )
grip = {s: arms[s][2] - (0.117 if s < 0 else 0.073) * Z + 0.051 * F for s in sides}
joint("Latch", grip[-1], grip[-1] - 0.227 * Z, "Hand.-1")
joint("Skiff", grip[1], grip[1] - 0.287 * Z, "Hand.1")
joint("Cap", head + 0.429 * Z, head + 0.301 * Z - 0.257 * X, "Head")
for i in range(4):
    p = V((-0.182 + 0.031 * i, -0.329, 1.091))
    joint(f"Key.{i}", p, p - 0.187 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Checkered linen",
    Path(__file__).resolve().parents[3]
    / "site/factions/lock_brethren/derrick_bale.png",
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
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Unlit eye", (0.092, 0.063, 0.03), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.142, 0.102, 0.064))
leather = finish("Saddle hide", (0.041, 0.027, 0.019))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.439, 0.198, 0.037), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


# Small UV islands use the portrait as a fabric atlas. Downsample once in
# Blender to keep the delivered texture in proportion to its screen coverage.
woven = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
woven.scale(672, 1008)
woven.pack()


def uv(x, y):
    return (x / 1024, 1 - y / 1536)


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


skin = finish("Salt skin", (0.187, 0.096, 0.057))
blush = finish("Warm ochre", (0.209, 0.115, 0.079))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Black ash", (0.201, 0.142, 0.086))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000587


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 119, -114, 112),
    (-207, 137, -99, 149),
    (-173, 139, -72, 175),
    (-121, 163, -42, 195),
    (-79, 172, -9, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 158, 17, 198),
    (234, 111, 24, 143),
    (271, 53, 24, 71),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the latch keeper’s sharp nose and sleepless stare.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 29 * g(x - 128, z + 133, 39, 46)
    f += 27 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 57 * g(x, z + 38, 22, 52)
        + 49 * g(x, z + 85, 27, 34)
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
        f += 4.19 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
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


# Fit a separate complexion atlas to Derrick. Fine pores and liver spots wrap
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
    - 0.313 * dapple(80, 2, 61, 39)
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
tone *= 1 - 0.332 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.534, 0.386, 0.277]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Derrick • cheeks", width=W, height=D)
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
oval(head - 0.176 * Z, 0.083 * X, 0.081 * Y, 0.152 * Z, skin, torso, 26, 17)
sun = finish("Shop lamp", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Coal", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-14.3 + 31.8 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.009, 0.504)
    for r, d, m in [
        (0.0097, 0.0027, eye),
        (0.0051, 0.0038, sable),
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
        z = 37 + 7 * i / 25 + 19 * sin(pi * i / 27) + s * 4 + rand(-3, 3)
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
        - (15 + 2 * (2 * u - 1)) * abs(2 * u - 1) ** 2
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
rgba[:, :, :3] = np.array([0.437, 0.279, 0.213]) + grad * np.array(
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
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
tar = finish("Waterline", (0.021, 0.019, 0.016))
gilt = finish("Yellow bronze", (0.397, 0.242, 0.054), 0.743, 0.293)
moss = finish("Sluice weed", (0.084, 0.081, 0.012), rough=0.793)
ochre = finish("Oiled yellow", (0.349, 0.159, 0.026))
silver = finish("Pilgrim badge", (0.48, 0.402, 0.296), 0.79, 0.349)
linenLight = finish("Straw ends", (0.271, 0.203, 0.142))
verm = finish("Claret", (0.151, 0.014, 0.009))
water = finish("Cold dew", (0.17, 0.261, 0.196), 0.577, 0.186)
for s in sides:
    for i in range(49):
        p = facepos(s * rand(119, 153), rand(37, 115), -1)
        q = head + rand(0.103, 0.147) * s * X + 0.041 * Y - 0.197 * Z
        r = (
            q
            + rand(0.007, 0.096) * s * X
            + rand(-0.139, 0.151) * Y
            - rand(0.13, 0.312) * Z
        )
        arc(
            [
                p,
                p + 0.041 * s * X + 0.078 * Y,
                q,
                q.lerp(r, 0.479) + rand(-0.029, 0.041) * X,
                r,
            ],
            lambda t: 0.009 * (1.038 - t),
            H,
            rng.choice([linenLight, hair, sable]),
            21,
            5,
        )
    ring(head + 0.104 * s * X - 0.078 * Z, 0.014 * X, 0.023 * Z, 0.004, H, brass)
    bead(head + 0.104 * s * X - 0.057 * Z, 0.008, H, brass)
    arc(
        [head + 0.104 * s * X - 0.054 * Z, head + 0.092 * s * X - 0.035 * Z],
        0.005,
        H,
        brass,
    )
    for i in range(17):
        p = facepos(s * rand(1, 16), rand(-129, -106), 3)
        arc(
            [
                p,
                facepos(s * 37, -114, 14),
                facepos(s * 81, -152, 17),
                head + 0.116 * s * X + 0.134 * F - 0.141 * Z,
                head + s * rand(0.151, 0.183) * X + 0.116 * F - 0.152 * Z,
            ],
            lambda t: 0.006 * (1.09 - t),
            H,
            rng.choice([silver, linenLight, hair]),
            21,
            6,
        )
for i in range(69):
    x = rand(-83, 83)
    p = facepos(x, -193 + 0.005 * x * x, 3)
    r = head + 0.00024 * x * X + rand(0.091, 0.151) * F - rand(0.177, 0.219) * Z
    arc(
        [p, p + 0.021 * F - 0.029 * Z, r + 0.009 * X + 0.017 * Z, r],
        lambda t: 0.006 * (1.068 - t),
        H,
        rng.choice([linenLight, hair, whisker]),
        13,
        5,
    )


def bonnet(t, v):
    a = tau * v
    k = (
        0.152
        - 0.051 * t
        + 0.012 * sin(11 * a + 4 * t)
        + 0.012 * sin(12 * pi * t + 3 * cos(a + t * 5))
    )
    return head + V(
        (
            k * sin(a) - 0.021 * t,
            -k * cos(a) + 0.033 * t,
            0.044 + 0.434 * t + 0.029 * sin(3 * a) * sin(pi * t),
        )
    )


grid(
    47,
    71,
    lambda t, v: (bonnet(t, v), H, uv(485 + 18 * sin(3 * v * tau), 212 - 98 * t)),
    panel,
)
for i in [0.013, 0.048, 0.92]:
    tube(lambda v: bonnet(i, v), 0.007, H, verm, 76, 6)
stitch(lambda v: bonnet(0.033, v), H, thread, 96, 0.0016)
oval(head + 0.033 * Y + 0.422 * Z, 0.106 * X, 0.107 * Y, 0.079 * Z, verm, H)
arc(
    [
        head + 0.39 * Z + 0.04 * Y,
        head + 0.446 * Z - 0.113 * X + 0.033 * Y,
        head + 0.39 * Z - 0.192 * X,
        head + 0.241 * Z - 0.253 * X,
    ],
    lambda t: 0.109 * (1.025 - t) + 0.009 * sin(39 * t),
    group("Cap"),
    panel,
    33,
    17,
    lambda t, v: uv(482 + 14 * sin(tau * v), 105 + t * 91),
)
for i in range(7):
    p = head + V((-0.016 * i / 7, -0.167 + 0.012 * i, 0.103 + 0.058 * i))
    oval(p, 0.037 * X, 0.011 * F, 0.029 * Z, silver, H, 22, 7)
    ring(p + 0.006 * F, 0.034 * X, 0.026 * Z, 0.002, H, gilt)
    q = p + 0.013 * F
    for j in range(i + 2):
        r = Q(Y, tau * j / (i + 2)) @ (0.022 * Z)
        arc([q, q + r], lambda t: 0.0035 * (1 - t), H, tar, 4)
    bead(q, 0.006, H, brass)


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
            (x * 1.071 + fold) * sin(a),
            -(y * 1.027 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(402 + 51 * sin(tau * v), 531 - 128 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(439 + 66 * t, 571 + 15 * v)),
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


def habit(t, v, d=0):
    a = tau * v
    k = (
        0.293
        + 0.113 * t
        + 0.017 * sin(17 * a + 4 * t)
        + 0.013 * cos(23 * a - 2 * t)
        + d
    )
    return V(
        (
            k * sin(a),
            -(k - 0.019) * cos(a) + 0.025 * t,
            1.187 - 0.826 * t + 0.034 * t * sin(7 * a) + 0.027 * t * cos(16 * a),
        )
    )


def hw(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.479) * ease(abs(sin(tau * v)) * 3.61),
    )


grid(
    32,
    90,
    lambda t, v: (
        habit(t, v),
        hw(t, v),
        uv(442 + 94 * sin(tau * v * 6), 744 + 476 * t),
    ),
    panel,
)


def bib(t, v, d=0):
    return habit(0.927 * t, (v - 0.5) * 0.342, 0.028 + d + 0.009 * sin(17 * v))


def aw(t, v):
    return hw(0.927 * t, (v - 0.5) * 0.342)


grid(
    27, 53, lambda t, v: (bib(t, v), aw(t, v), uv(384 + 279 * v, 621 + 457 * t)), panel
)
for j in [0, 1]:
    tube(lambda t: bib(t, j), 0.006, lambda t: aw(t, j), leather, 32, 5)
    stitch(
        lambda t: bib(t, 0.009 + j * 0.982, 0.003),
        lambda t: aw(t, j),
        thread,
        43,
        0.0017,
    )


def belt(t, d):
    return jerkin(0.289 + d, t * tau, 0.056)


leather_band(belt, lambda t: waist, 0.081)
buckle(belt(0.02, 0) + 0.019 * F, 0.097, waist, 0.042)
for j in range(81):
    v = rand(0.091, 0.781)
    p = bib(0.97, v)
    d = rand(0.027, 0.196) * (1 - v)
    arc(
        [p, p + 0.021 * F - 0.044 * Z, p + 0.018 * F - d * Z],
        lambda t: 0.009 * sin(3.109 * t),
        aw(0.97, v),
        moss if j % 3 else straw,
        7,
        5,
    )
for s in sides:

    def strap(t, d):
        return (
            path(
                [
                    jerkin(0.492, 0.514 * s, 0.031),
                    jerkin(0.721, 0.671 * s, 0.027),
                    V((0.159 * s, 0, 1.694)),
                    jerkin(0.77, 2.49 * s, 0.03),
                    jerkin(0.542, 2.136 * s, 0.031),
                    jerkin(0.271, 1.928 * s, 0.033),
                ],
                t,
            )
            + d * X
        )

    leather_band(strap, lambda t: torso, 0.046)
    buckle(strap(0.182, 0) + 0.013 * F, -s * 0.207, torso, 0.023)
    w = group(f"Lock.{s}")
    c = V((0.299 * s, -0.189, 1.023))
    oval(c, 0.079 * X, 0.089 * Y, 0.132 * Z, leather, w)
    arc([c + 0.127 * Z, c + 0.097 * F, c - 0.077 * Z + 0.071 * F], 0.029, w, wood)
    buckle(c + 0.108 * F, 0, w, 0.024)
    ring(c + 0.081 * Z, 0.081 * X, 0.079 * Y, 0.006, w, brass)


def chestpanel(t, v):
    return jerkin(
        0.297 + 0.397 * t,
        (v - 0.5) * (1.719 - 0.614 * t),
        0.02 + 0.01 * cos(v * tau * 7 + t * 4),
    )


grid(
    29,
    31,
    lambda t, v: (
        chestpanel(t, v),
        jw(0.297 + 0.397 * t),
        uv(432 + 119 * v, 657 - 196 * t),
    ),
    panel,
)
stitch(lambda t: chestpanel(1, t), torso, thread, 56, 0.001)
ring(V((-0.138, -0.329, 1.124)), 0.061 * X, 0.058 * Z, 0.006, waist, brass)
arc([belt(0.928, 0), V((-0.138, -0.329, 1.177))], 0.016, waist, wood)
for i in range(4):
    p = V((-0.182 + 0.031 * i, -0.329, 1.091))
    w = group(f"Key.{i}")
    q = p - (0.219 + 0.044 * sin(i * 5)) * Z - 0.059 * Y
    ring(p, 0.019 * X, 0.022 * Z, 0.006, w, gilt)
    arc([p - 0.014 * Z, q], 0.009, w, brass)
    for j in range(i + 1):
        r = q + 0.016 * j * Z
        arc([r, r + 0.034 * X], 0.005, w, gilt)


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

    limit = 0.992 if upper == "Arm.-1" else 0.611 if upper == "Arm.1" else 1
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
        [0.113, 0.145, 0.154, 0.138, 0.119, 0.092, 0.067, 0.066, 0.049],
        lambda u, v: uv(231 + 16 * sin(tau * v), 1131 + 159 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 1461 - 79 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (259, 1436))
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
    sizes = (
        [0.137, 0.187, 0.194, 0.193, 0.166, 0.173, 0.142, 0.129, 0.093]
        if s < 0
        else [0.088, 0.1, 0.082, 0.074, 0.069, 0.054, 0.039, 0.032, 0.024]
    )
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        sizes,
        lambda t, v: (
            uv(286 + 73 * sin(v * tau * 3), 358 + 268 * t)
            if s < 0
            else uv(594 + 44 * sin(v * tau * 3), 387 + 216 * t)
        ),
    )
    # Gather the sleeve over the shoulder where the elbow turns outward.
    d = (a - k).normalized()

    def gathered(t, v):
        p = sleeve(0.031, v)
        return p.lerp(a, t) + (0.098 if s < 0 else 0.064) * d * sin(t * pi * 0.5)

    grid(
        9,
        39,
        lambda t, v: (
            gathered(t, v),
            group(upper),
            (
                uv(291 + 44 * sin(3 * tau * v), 372 - 36 * t)
                if s < 0
                else uv(615 + 14 * sin(v * tau * 5), 455 - 27 * t)
            ),
        ),
        panel,
    )
    for j in range(11):
        tube(lambda t: gathered(t, j / 11), 0.003, group(upper), wood, 11, 5)
    tube(lambda v: gathered(0.052, v), 0.009, group(upper), leather, 41)
    stitch(lambda v: gathered(0.103, v), group(upper), thread, 34, 0.0016)
    if s < 0:
        for i in range(11):
            for j in range(12):
                if (i + j) % 2:
                    continue

                def square(t, v):
                    u = 0.042 + 0.083 * (i + t)
                    p = path([a, k, h], u)
                    return p.lerp(sleeve(u, (j + v + 0.21 * sin(8 * u)) / 12), 1.033)

                grid(
                    5,
                    5,
                    lambda t, v: (square(t, v), sw(0.042 + 0.083 * (i + t)), (t, v)),
                    tar,
                )
        for t in [0.884, 0.928]:
            tube(lambda v: sleeve(t, v), 0.009, group(lower), ochre, 47, 6)
    else:
        for j in range(3):
            t = 0.459 + 0.063 * j
            tube(lambda v: sleeve(t, v), 0.021, group(lower), wood, 39, 6)
    w = group(f"Hand.{s}")
    d = 1.65 if s < 0 else 0.858
    c = grip[s]
    oval(
        h + 0.027 * F - 0.039 * Z, 0.059 * d * X, 0.053 * d * F, 0.067 * d * Z, skin, w
    )
    for j in range(4):
        p = c + (0.041 - 0.028 * j) * d * X
        seq = [
            p + 0.053 * d * Z,
            p + 0.027 * d * F + 0.026 * d * Z,
            p + 0.031 * d * F - 0.004 * d * Z,
            p + 0.014 * d * F - 0.024 * d * Z,
            p - 0.021 * d * F - 0.023 * d * Z,
        ]
        arc(seq, lambda t: d * (0.016 - 0.005 * t), w, skin, 17, 9)
        oval(
            seq[2] + 0.013 * d * F, 0.008 * d * X, 0.004 * d * F, 0.01 * d * Z, blush, w
        )
        for l in [-1, 1]:
            q = seq[1] + 0.016 * d * F + 0.003 * d * l * Z
            arc([q - 0.006 * d * X, q + 0.006 * d * X], 0.0009, w, fold, 4)
    arc(
        [
            h,
            h - 0.051 * d * s * X + 0.019 * F,
            c - 0.041 * d * s * X + 0.036 * d * F + 0.039 * d * Z,
            c - 0.024 * d * s * X + 0.046 * d * F + 0.014 * d * Z,
        ],
        lambda t: d * (0.021 - 0.008 * t),
        group(f"Thumb.{s}"),
        skin,
        13,
        8,
    )


def block(c, w, m, dx, dy, dz):
    for a, b, d in [(dx, dy, dz), (dy, dz, dx), (dz, dx, dy)]:
        for s in sides:
            grid(
                3,
                3,
                lambda u, v: (
                    c + s * d + (u * 2 - 1) * a + s * (v * 2 - 1) * b,
                    w,
                    (u, v),
                ),
                m,
            )


# Long slide bolt carried under a squared hand loop
p = grip[-1]
w = group("Latch")
block(p, w, iron, 0.131 * X, 0.022 * Y, 0.023 * Z)
q = p - 0.249 * Z
block(q, w, iron, 0.279 * X, 0.064 * Y, 0.073 * Z)
for s in sides:
    block(p + 0.121 * s * X - 0.091 * Z, w, edge, 0.018 * X, 0.021 * Y, 0.097 * Z)
    block(q + 0.216 * s * X, w, edge, 0.027 * X, 0.081 * Y, 0.104 * Z)
    for z in [-0.057, 0.057]:
        bead(q + 0.214 * s * X + 0.082 * F + z * Z, 0.014, w, brass)
r = q - 0.107 * X
block(r - 0.104 * Z, w, iron, 0.084 * X, 0.057 * Y, 0.147 * Z)
for j in range(4):
    u = Q(Y, tau * j / 4)
    ring(
        r - 0.159 * Z + 0.061 * F + u @ (0.026 * X),
        0.027 * X,
        0.027 * Z,
        0.006,
        w,
        gilt,
        15,
    )
for i in range(5):
    bead(q + (0.081 * i - 0.161) * X + 0.066 * F, 0.016, w, brass)
for i in range(17):
    c = q + rand(0.033, 0.222) * X + rand(-0.048, 0.059) * Y - 0.058 * Z
    arc([c, c - rand(0.024, 0.163) * Z], lambda t: 0.008 * (1.043 - t), w, moss)
# The drowned boat, right down to the inner ribs.
w = group("Skiff")
c = grip[1] - 0.321 * Z + 0.046 * X


def planks(t, v):
    a = tau * v
    return c + V(
        (
            (0.165 + 0.079 * t) * cos(a),
            (0.048 + 0.061 * t) * sin(a) * (0.471 + 0.529 * abs(sin(a))),
            0.115 * t + 0.056 * cos(a) ** 4,
        )
    )


grid(
    19,
    57,
    lambda t, v: (planks(t, v), w, uv(837 + 62 * sin(tau * v), 1111 - 64 * t)),
    panel,
)
grid(17, 37, lambda t, v: (c.lerp(planks(0, v), t), w, (t, v)), wood)
for t in [0, 0.261, 0.618, 0.984]:
    tube(
        lambda v: planks(t, v),
        0.009 if t > 0.89 else 0.004,
        w,
        wood if t < 0.89 else brass,
        63,
        5,
    )
for s in sides:
    v = 0.067 if s == 1 else 0.439
    r = planks(0.992, v)
    ring(r, 0.019 * X, 0.019 * Z, 0.005, w, gilt)
    arc([grip[1], r], 0.005, w, straw)
for i in range(9):
    v = 0.07 + i * 0.044
    arc(
        [
            planks(1, v),
            planks(0.018, v),
            c + (planks(0.018, v) - c).dot(X) * X,
            planks(0.018, 1 - v),
            planks(1, 1 - v),
        ],
        0.006,
        w,
        wood,
        16,
        5,
    )
    r = planks(0.019, v)
    oval(r - 0.016 * Z, 0.004 * X, 0.004 * Y, 0.018 * Z, water, w, 7, 6)

mesh.finish("Seven coughs and a fare")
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
        -0.012
        + 0.052 * breath
        + 0.069 * step * cos(p)
        - 0.348 * inhale
        + 0.291 * vent
        - 0.221 * hit
        + 0.224 * trace,
    ) @ Q(
        X,
        0.029
        + 0.023 * cos(p)
        + 0.051 * step
        - 0.184 * inhale
        + 0.187 * vent
        - 0.215 * hit
        + 0.142 * back
        + 0.317 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.127
            + 0.103 * breath
            + 0.331 * inhale
            - 0.275 * vent
            + 0.177 * hit
            + 0.412 * trace,
        )
        @ Q(X, -0.073 + 0.039 * cos(p) - 0.098 * inhale - 0.082 * trace + 0.343 * bow),
    )
    key(
        "Cap",
        Q(
            X,
            -0.079
            + 0.054 * breath
            - 0.257 * step * cos(p)
            - 0.121 * inhale
            - 0.219 * vent
            + 0.193 * hit
            - 0.191 * trace
            - 0.143 * bow,
        ),
    )
    key(
        "Skiff",
        Q(
            X,
            0.069 * breath
            + 0.121 * step * cos(p)
            + 0.236 * inhale
            - 0.092 * vent
            - 0.147 * hit
            - 0.469 * trace,
        ),
    )
    key(
        "Latch",
        Q(
            X,
            0.031 * breath
            - 0.044 * step * cos(p)
            + 0.038 * inhale
            - 0.042 * vent
            + 0.076 * hit
            - 0.057 * trace,
        ),
    )
    for j in range(4):
        key(
            f"Key.{j}",
            Q(
                X,
                -0.041
                + 0.076 * sin(2 * p + j * 0.466)
                - 0.109 * step * cos(p + 0.25 * j)
                - 0.141 * inhale
                - 0.274 * vent
                + 0.081 * hit
                - 0.157 * trace
                - 0.125 * bow,
            )
            @ Q(
                Y,
                0.046 * breath
                + 0.081 * step * cos(p)
                + 0.134 * inhale
                - 0.161 * vent
                + 0.102 * hit
                - 0.113 * trace,
            ),
        )
    for s in sides:
        key(
            f"Lock.{s}",
            Q(
                X,
                -0.021
                + 0.054 * breath
                - 0.264 * s * step * cos(p)
                - 0.209 * inhale
                - 0.141 * vent
                + 0.159 * hit
                - 0.097 * trace
                - 0.126 * kneel,
            ),
        )
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.019
                + 0.012 * breath
                - 0.314 * step * max(0, cos(p) * s)
                - 0.143 * vent
                - 0.071 * hit
                - 0.093 * trace
                - 0.198 * kneel,
            )
            @ Q(Y, -s * (0.016 + 0.026 * step + 0.048 * inhale + 0.066 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.019 * breath
                + 0.037 * step * cos(p)
                + 0.059 * inhale
                - 0.061 * vent
                + 0.076 * hit
                - 0.091 * listen
                + 0.027 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                0.079
                + 0.019 * breath
                - 0.034 * step
                - 0.369 * inhale
                - 0.134 * vent
                + 0.133 * hit
                + 0.087 * trace,
            ) @ Q(
                X,
                0.071
                + 0.061 * breath
                - 0.221 * step * cos(p)
                - 0.571 * inhale
                - 1.699 * vent
                + 0.293 * hit
                - 0.274 * trace
                - 0.081 * kneel,
            )
            target = h + V(
                (
                    -0.023 * breath
                    - 0.074 * step
                    - 0.165 * inhale
                    + 0.479 * vent
                    - 0.071 * hit
                    - 0.036 * trace,
                    -0.033 * breath
                    - 0.153 * step * cos(p)
                    - 0.031 * inhale
                    - 0.776 * vent
                    + 0.197 * hit
                    - 0.168 * trace
                    - 0.076 * bow,
                    0.018
                    + 0.018 * cos(p)
                    + 0.083 * step
                    + 0.694 * inhale
                    + 0.215 * vent
                    + 0.132 * hit
                    + 0.118 * trace
                    - 0.083 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                0.082
                + 0.032 * breath
                - 0.053 * step * cos(p)
                - 0.171 * inhale
                + 0.172 * vent
                + 0.113 * hit
                - 0.141 * trace
                + 0.066 * kneel,
            )
            target = h + V(
                (
                    0.029 * breath
                    + 0.076 * step
                    + 0.091 * inhale
                    + 0.232 * vent
                    + 0.127 * hit
                    + 0.097 * trace,
                    -0.023 * breath
                    + 0.073 * step * cos(p)
                    - 0.136 * inhale
                    + 0.279 * vent
                    + 0.057 * hit
                    - 0.291 * trace
                    - 0.114 * bow,
                    0.033
                    + 0.022 * breath
                    + 0.087 * step
                    + 0.209 * inhale
                    + 0.098 * vent
                    + 0.136 * hit
                    + 0.644 * trace
                    - 0.073 * kneel,
                )
            )
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.006
        )
        top, bottom, slide = solve(
            a, k, h, start, target, 0.486 * s * X + 0.763 * Y - 0.542 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)


bake(rig, tuple(counts.values()), pose)
