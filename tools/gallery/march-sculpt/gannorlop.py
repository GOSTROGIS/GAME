"""Gann Orlop • Wheelchair runner. Blender 4.3 -- model.glb."""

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
    "Gann Orlop", bpy.data.armatures.new("Cinderward")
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
rng = random.Random(147311)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.207, 1.951))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
axle = V((0, -0.889, 0.45))
joint("Chair", axle, axle + 0.281 * Z, "Root")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.129, 0, 1.05))
    knee = V((s * 0.164, -0.051, 0.578))
    ankle = V((s * 0.197, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.243, 0, 1.656))
    elbow = V((s * 0.411, -0.096, 1.466))
    wrist = V((-0.279, -0.487, 1.384)) if s < 0 else V((0.279, -0.487, 1.384))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Chair")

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


caster = V((0, -1.301, 0.09))
for s in sides:
    q = axle + 0.379 * s * X
    joint(f"Wheel.{s}", q, q + 0.141 * X, "Chair")
    q = caster + 0.207 * s * X
    joint(f"Caster.{s}", q, q + 0.053 * X, "Chair")
joint("Fare", V((0, -1.128, 0.464)), V((0, -1.128, 0.331)), "Chair")
joint("Captain", V((0, -0.897, 0.556)), V((0, -0.897, 0.671)), "Chair")
joint("Jaw", head + 0.081 * F - 0.079 * Z, head + 0.131 * F - 0.146 * Z, "Head")
joint("Pressure", V((0, 0.327, 1.78)), V((0, 0.327, 1.85)), "Chest")


mesh.sculpt()
panel = mesh.front = paint(
    "Runner cloth",
    Path(__file__).resolve().parents[3] / "site/factions/brass_ward/gann_orlop.png",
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


skin = finish("Hands", (0.286, 0.147, 0.09))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.146, 0.087, 0.079))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000601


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


# Adapt the Reed Sisters face loft to the runner’s sunken temples and brass jaw.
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
        21 * g(x, z - 16, 22, 69)
        + 59 * g(x, z + 38, 27, 52)
        + 61 * g(x, z + 85, 35, 34)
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
        f += 1.11 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 7.39 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 5.77 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Ren. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.436, 0.237, 0.177]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 294 + 0.048 * x - 0.011 * z
py = 66 - 0.042 * z - 0.008 * x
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
oval(head - 0.198 * Z + 0.061 * Y, 0.088 * X, 0.103 * Y, 0.193 * Z, skin, torso, 26, 17)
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
        z = 29 + 19 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    x = 161 * (u - 0.5)
    z = (
        -160
        - 19 * abs(2 * u - 1) ** 2
        + 11.6 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((7 if k else -11) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((18 if k else -24) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.31, 0.118, 0.091]) + grad * np.array(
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
ash = finish("Smoked wool", (0.243, 0.226, 0.184))
hemp = finish("Waxed cotton", (0.134, 0.088, 0.049))
cloud = finish("Silver wave", (0.391, 0.327, 0.281))
shadow = finish("Natural umber", (0.079, 0.051, 0.033))
sleet = finish("Silvered roots", (0.227, 0.191, 0.178))


# Wisps of unwashed hair along each temple. Build each lock as an
# elliptic curl with secondary strands following its whorl.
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


frame = finish("Piston brass", (0.341, 0.173, 0.061), 0.822, 0.317)
lens = finish("Hammer gold", (0.461, 0.229, 0.088), 0.764, 0.371)
glass = finish("Gann glass", (0.018, 0.121, 0.008), 0.176, 0.294, 0.477)
fire = finish("Gann spark", (0.169, 0.696, 0.026), 0.109, 0.347, 1.468)
nail = finish("Grease", (0.049, 0.029, 0.026), 0.623, 0.391)
wine = finish("Seat velvet", (0.142, 0.011, 0.014), 0.048, 0.861)
boot = finish("Runner hide", (0.057, 0.026, 0.013), 0.261, 0.591)
rust = finish("Corroded copper", (0.227, 0.058, 0.021), 0.517, 0.651)
age = finish("Bilge green", (0.071, 0.138, 0.111), 0.618, 0.569)
rope = finish("Cobbled sail", (0.374, 0.291, 0.196), 0.019, 0.83)
jaw = group("Jaw")
for s in sides:
    q = head + s * 0.111 * X - 0.029 * Z
    oval(q, 0.019 * X, 0.024 * Y, 0.034 * Z, skin, H)
    p = head + s * 0.063 * X + 0.146 * F
    post(p - 0.036 * F, p + 0.012 * F, 0.058, H, frame, 24)
    ring(p + 0.011 * F, 0.053 * X, 0.053 * Z, 0.008, H, lens, 29)
    oval(p + 0.014 * F, 0.045 * X, 0.024 * Y, 0.045 * Z, glass, H, 24, 14)
    oval(p + 0.033 * F, 0.023 * X, 0.011 * Y, 0.023 * Z, glass, H, 21, 12)
    ring(p + 0.041 * F, 0.013 * X, 0.013 * Z, 0.002, H, fire, 24)
    bead(p + 0.046 * F + 0.004 * X + 0.003 * Z, 0.009, H, fire)
    bead(p + 0.034 * F + 0.016 * X + 0.021 * Z, 0.004, H, pearl)
    arc(
        [p, p + 0.059 * s * X - 0.031 * F, q + 0.031 * F, q - 0.076 * F], 0.012, H, boot
    )
    a = q - 0.017 * Z
    post(a - 0.017 * s * X, a + 0.021 * s * X, 0.019, H, frame, 17)
    b = head + 0.091 * s * X + 0.022 * F - 0.097 * Z
    c = head + 0.061 * s * X + 0.122 * F - 0.156 * Z
    arc([a, b, c, head + 0.143 * F - 0.163 * Z], 0.019, jaw, frame, 21, 7)
    for i in range(6):
        u = i / 5
        d = b.lerp(c, u)
        bead(d + 0.014 * s * X, 0.006, jaw, nail)
        r = (
            head
            + s * (0.059 * u) * X
            + (0.146 - 0.017 * u) * F
            - (0.126 - 0.019 * u) * Z
        )
        post(r, r - 0.024 * Z, 0.005, jaw, lens, 9)
    for i in range(39):
        t = i / 39
        p = head + s * rand(0.052, 0.083) * X - 0.01 * F + rand(0.109, 0.141) * Z
        pts = []
        for j in range(22):
            u = j / 21
            a = 1.003 + t * 1.786 + 0.136 * sin(u * 11 + 17 * t)
            r = 0.123 + 0.019 * sin(u * 9 + i * 0.491)
            v = 0.523 + u * 1.816
            q = head + V(
                (
                    s * r * sin(a) * sin(v),
                    0.039 - 0.147 * cos(a) * sin(v),
                    0.161 * cos(v),
                )
            )
            q += u**3 * V((s * 0.093 * sin(u * 4 + i), 0.117, -0.126))
            pts.append(p.lerp(q, ease(u * 3.11)))
        arc(
            pts,
            lambda u: 0.008 * (1 - 0.962 * u),
            lambda t: mix("Head", f"Lock.{s}", ease(t)),
            rng.choice([hemp, ash, hair, hair, sleet]),
            27,
            5,
        )
    for i in range(16):
        a = head + 0.054 * s * X + rand(0.073, 0.084) * F + 0.099 * Z
        arc(
            [
                a,
                a + 0.033 * s * X + 0.041 * Z,
                a + 0.091 * s * X + 0.029 * Z,
                a + 0.073 * s * X - 0.041 * Z,
                a + 0.111 * s * X - 0.053 * Z - 0.031 * F,
                a + 0.12 * s * X - rand(0.102, 0.269) * Z - 0.082 * F,
            ],
            lambda u: 0.001 * (1 - 0.986 * u),
            H,
            ash,
            26,
            4,
        )
    for j in range(4):
        tube(
            lambda t: facepos(s * (49 + 84 * t), -44 - 11 * j - 24 * sin(4 * t), 1.8),
            lambda t: 0.0013 * sin(pi * t),
            H,
            fold,
            19,
            5,
        )
block(head + 0.142 * F - 0.152 * Z, 0.037 * X, 0.013 * Y, 0.024 * Z, jaw, lens)
arc(
    [
        head - 0.061 * X + 0.147 * F,
        head + 0.154 * F + 0.019 * Z,
        head + 0.061 * X + 0.147 * F,
    ],
    0.008,
    H,
    frame,
)
for j in range(7):
    tube(
        lambda t: facepos(
            (t - 0.5) * 194, 71 + 13 * j + 14 * (2 * t - 1) ** 2 + 5 * sin(t * 9), 1.9
        ),
        0.00091,
        H,
        fold,
        24,
        5,
    )


def scar(t):
    return facepos(-51 + 64 * t + 11 * sin(t * 11), 41 + 206 * t, 3)


tube(scar, 0.0027, H, rust, 26)
for i in range(8):
    p = scar(0.119 * i + 0.057)
    arc([p - 0.011 * X, p + 0.003 * F, p + 0.013 * X - 0.004 * Z], 0.001, H, nail, 7, 4)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.239, 0.179, 0.904),
            (0.204, 0.168, 1.087),
            (0.189, 0.139, 1.279),
            (0.196, 0.156, 1.411),
            (0.226, 0.197, 1.519),
            (0.248, 0.184, 1.608),
            (0.229, 0.151, 1.683),
            (0.131, 0.141, 1.726),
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
        uv(148 + 17 * sin(tau * v), 259 - 134 * u),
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
        [0.109, 0.103, 0.096, 0.081, 0.064, 0.061, 0.058, 0.044, 0.041],
        lambda t, v: uv(114 + 9 * sin(tau * v), 494 + 93 * t),
    )
    oval(b + 0.089 * F - 0.059 * Z, 0.079 * X, 0.179 * Y, 0.052 * Z, boot, shoe, 19, 11)
    oval(b + 0.091 * F - 0.099 * Z, 0.084 * X, 0.183 * Y, 0.012 * Z, nail, shoe, 18, 11)
    for i in range(4):
        u = 0.784 + 0.046 * i
        tube(
            lambda v: leg(u + 0.014 * sin(tau * v), v),
            0.011,
            lw(u),
            boot if i else frame,
            21,
        )
    for i in range(2):

        def coat(t, v):
            a = s * (0.611 + 0.113 * i + 2.62 * v + 0.11 * sin(6 * t))
            r = 0.214 + 0.164 * t + 0.032 * i + 0.023 * sin(16 * a + 3 * t)
            p = V(
                (
                    r * sin(a),
                    0.193 * t - 0.831 * r * cos(a),
                    1.201
                    - t * (0.717 - 0.121 * i + 0.117 * v)
                    + 0.039 * sin(18 * v + 3 * i) * t,
                )
            )
            return (
                p,
                mix("Root", f"Tail.{s}", ease(1.317 * t)),
                uv((92 if i else 159) + 21 * v, 332 + 143 * t),
            )

        grid(24, 29, coat, panel, s > 0)
        for j in range(23):
            p, w, _ = coat(0.986, j / 23)
            arc(
                [p, p + 0.032 * Y - 0.029 * Z, p + 0.019 * X - rand(0.047, 0.127) * Z],
                0.0038,
                w,
                hemp if j % 3 else linen,
                7,
                4,
            )
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.121, 0.118, 0.089, 0.082, 0.066, 0.073, 0.061, 0.043, 0.047],
        lambda t, v: uv(163 + 14 * cos(tau * v), 119 + 57 * t),
    )

    def sleeve(t, v):
        u = 0.074 + t * (0.376 + 0.109 * cos(5 * v) + 0.047 * sin(47 * v))
        p = arm(u, v)
        return (
            p - 0.187 * t * t * Z + 0.043 * t * s * X,
            aw(u),
            uv(148 + 24 * v, 101 + 117 * t),
        )

    grid(19, 34, sleeve, panel)
    for i in range(13):
        p, w, _ = sleeve(0.984, i / 13)
        arc(
            [p, p + 0.011 * Y - 0.039 * Z, p + 0.023 * X - 0.097 * Z],
            0.003,
            w,
            hemp,
            7,
            4,
        )
    mid = k.lerp(b, 0.46)
    w = group(f"Forearm.{s}")
    post(k.lerp(b, 0.091), mid, 0.089, w, age, 18, 0.081)
    post(mid, b, 0.067, w, frame, 23, 0.052)
    d = (b - k).normalized()
    e = d.cross(X).normalized()
    h = d.cross(e)
    for i in range(7):
        a = tau * i / 7
        n = cos(a) * e + sin(a) * h
        arc(
            [k + 0.084 * n, mid + 0.107 * n, b + 0.053 * n],
            0.013,
            w,
            rust if i % 2 else lens,
            19,
            6,
        )
        bead(mid + 0.093 * n, 0.019, w, frame)
    for i in range(4):
        u = 0.101 + 0.131 * i
        ring(k.lerp(b, u), 0.091 * e, 0.091 * h, 0.008, w, frame, 21)
    arc(
        [
            V((0.146 * s, 0.371, 1.697)),
            V((0.209 * s, 0.152, 1.739)),
            V((0.211 * s, -0.129, 1.708)),
            V((0.171 * s, -0.199, 1.466)),
            V((0.144 * s, -0.207, 1.312)),
        ],
        0.024,
        torso,
        boot,
        29,
    )
    ring(V((0.194 * s, -0.181, 1.586)), 0.037 * X, 0.051 * Z, 0.009, torso, lens, 15)
    arc(
        [
            V((0.214 * s, 0.311, 1.559)),
            V((0.281 * s, 0.267, 1.397)),
            V((0.262 * s, 0.169, 1.199)),
            V((0.191 * s, -0.024, 1.331)),
        ],
        0.033,
        torso,
        rust,
        24,
    )


def apron(t, v):
    x = (v - 0.5) * (0.321 + 0.159 * t)
    z = 1.469 - 0.686 * t + 0.079 * (v - 0.5) * t + 0.027 * sin(17 * v) * t**4
    return (
        V((x, -0.236 - 0.069 * t + 0.144 * x * x + 0.011 * cos(17 * v + 2 * t), z)),
        mix("Chest", "Hem", ease((t - 0.231) * 2.617)),
        uv(181 + 61 * v, 237 + 141 * t),
    )


grid(26, 23, apron, panel, True)
for i in range(3):
    ring(root + 0.046 * F + 0.021 * i * Z, 0.251 * X, 0.219 * Y, 0.017, waist, boot, 29)


def sling(t, v):
    return (
        path(
            [
                V((-0.134, -0.102, 1.692)),
                V((-0.142, -0.214, 1.498)),
                V((-0.069, -0.276, 1.315)),
                V((0.067, -0.246, 1.452)),
                V((0.111, -0.154, 1.718)),
            ],
            t,
        )
        + (0.051 * X + 0.083 * Z) * (v - 0.5),
        torso,
        uv(203 + 21 * v, 101 + 113 * sin(t * pi)),
    )


grid(24, 11, sling, panel)
p = V((0, 0.302, 1.494))
post(p - 0.274 * Z, p + 0.277 * Z, 0.211, torso, frame, 29, 0.193)
for i in range(4):
    ring(p + (0.24 - 0.159 * i) * Z, 0.207 * X, 0.207 * Y, 0.013, torso, nail, 28)
q = p + 0.267 * Z
oval(q, 0.193 * X, 0.182 * Y, 0.141 * Z, frame, torso, 21, 13)
post(q + 0.103 * Z, q + 0.196 * Z, 0.057, torso, rust, 16)
ring(q + 0.196 * Z, 0.057 * X, 0.057 * Y, 0.013, torso, frame)
p = V((0, 0.327, 1.78))
arc(
    [p, p + 0.155 * X, p + 0.155 * X + 0.143 * Z, p + 0.104 * X + 0.143 * Z],
    0.016,
    group("Pressure"),
    age,
    23,
)
bead(p + 0.104 * X + 0.143 * Z, 0.023, group("Pressure"), frame)


# Covered wheels and casters share an axle frame. The spokes and all
# cloth bindings are rigidly attached to their wheel, never the axle.
C = group("Chair")
post(axle - 0.427 * X, axle + 0.427 * X, 0.031, C, wood, 17)
for s in sides:
    q = axle + 0.379 * s * X
    w = group(f"Wheel.{s}")
    ring(q, 0.403 * Y, 0.403 * Z, 0.044, w, rope, 64, 12)
    ring(q, 0.356 * Y, 0.356 * Z, 0.023, w, wood, 57, 7)
    ring(q + 0.066 * s * X, 0.331 * Y, 0.331 * Z, 0.017, w, frame, 53)
    for i in range(12):
        a = i * tau / 12
        n = cos(a) * Y + sin(a) * Z
        tangent = n.cross(X)
        post(q, q + 0.365 * n, 0.017, w, wood, 9, 0.012)
        post(q + 0.311 * n, q + 0.332 * n + 0.066 * s * X, 0.011, w, frame, 9)
        ring(q + 0.403 * n, 0.052 * X, 0.041 * n, 0.006, w, wine, 18)
        ring(q + 0.403 * n + 0.009 * tangent, 0.052 * X, 0.041 * n, 0.006, w, wine, 18)
        for j in [1, 2, 3]:
            v = a + 0.129 * j
            d = cos(v) * Y + sin(v) * Z
            ring(
                q + 0.403 * d,
                0.047 * X,
                0.043 * d + 0.021 * d.cross(X),
                0.003,
                w,
                hemp,
                14,
                4,
            )
    post(q - 0.047 * X, q + 0.047 * X, 0.068, w, frame, 19)
    bead(q + 0.067 * s * X, 0.033, w, age)
    q = caster + 0.207 * s * X
    w = group(f"Caster.{s}")
    ring(q, 0.076 * Y, 0.076 * Z, 0.014, w, boot, 28)
    for i in range(5):
        a = tau * i / 5
        post(q, q + 0.076 * (cos(a) * Y + sin(a) * Z), 0.008, w, wood, 7)
    post(q - 0.039 * X, q + 0.039 * X, 0.024, w, frame, 11)
    p = q + 0.167 * Z
    for j in sides:
        arc([q + 0.031 * j * X, p + 0.041 * j * X - 0.046 * Z, p], 0.011, C, lens, 13)
    arc(
        [p, p + 0.011 * Z, p + 0.117 * Y + 0.136 * Z, p + 0.259 * Y + 0.269 * Z],
        0.019,
        C,
        frame,
        17,
    )
    # Brass handles and the armrests remain in one rigid linkage.
    g = arms[s][2] + 0.043 * F - 0.083 * Z
    arc(
        [
            g - 0.094 * F,
            g,
            g + 0.149 * F,
            g + 0.193 * F - 0.084 * Z,
            V((0.279 * s, -0.756, 0.517)),
            V((0.279 * s, -1.093, 0.491)),
        ],
        0.021,
        C,
        frame,
        43,
        8,
    )
    block(V((0.283 * s, -0.931, 0.817)), 0.037 * X, 0.201 * Y, 0.031 * Z, C, boot)
    post(V((0.279 * s, -1.093, 0.491)), V((0.279 * s, -1.093, 0.817)), 0.018, C, frame)
    for i in range(4):
        p = V((0.279 * s, -0.746, 0.871 + 0.097 * i))
        ring(p, 0.023 * X, 0.023 * Y, 0.005, C, lens, 14)
block(V((0, -1.311, 0.237)), 0.214 * X, 0.158 * Y, 0.017 * Z, C, rust)
block(V((0, -0.934, 0.503)), 0.287 * X, 0.218 * Y, 0.029 * Z, C, wood)
block(V((0, -0.934, 0.562)), 0.284 * X, 0.214 * Y, 0.046 * Z, C, wine)
block(V((0, -0.751, 0.901)), 0.251 * X, 0.023 * Y, 0.297 * Z, C, wood)
block(V((0, -0.789, 0.916)), 0.236 * X, 0.031 * Y, 0.269 * Z, C, wine)
for j in range(4):
    for i in range(3):
        p = V(((i - 1) * 0.139, -0.821, 0.703 + 0.139 * j))
        bead(p, 0.013, C, boot)
        for s in sides:
            arc([p, p + 0.061 * s * X - 0.049 * Z], 0.003, C, wine, 6, 4)
for i in range(16):
    bead(V((0.034 * i - 0.264, -1.148, 0.546)), 0.007, C, lens)
# The captain's hat stays in his place.
w = group("Captain")
p = V((0, -0.966, 0.631))
oval(p, 0.114 * X, 0.103 * Y, 0.089 * Z, nail, w, 23, 14)


def brim(t, v):
    a = tau * v
    r = 0.064 + 0.107 * t + 0.023 * cos(3 * a) * t
    return (
        p + r * (cos(a) * X + sin(a) * Y) + (0.097 - 0.043 * cos(3 * a)) * t * t * Z,
        w,
        (t, v),
    )


grid(9, 37, brim, nail)
tube(lambda v: brim(0.987, v)[0], 0.007, w, lens, 37, 5)
w = group("Fare")
q = V((0, -1.128, 0.464))
ring(q, 0.023 * X, 0.026 * Z, 0.005, C, frame, 14)
post(q - 0.023 * Z, q - 0.117 * Z, 0.021, w, lens, 16, 0.058)
ring(q - 0.115 * Z, 0.053 * X, 0.053 * Y, 0.007, w, frame, 17)
bead(q - 0.128 * Z, 0.016, w, nail)


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.063 * Z, 0.059 * X, 0.038 * Y, 0.068 * Z, frame, w, 17, 11)
    oval(q, 0.058 * X, 0.056 * Y, 0.058 * Z, frame, group(f"Forearm.{s}"), 15, 9)
    for i in range(4):
        p = q + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * i) * Z
        m = p + 0.052 * F
        n = m + 0.044 * F
        sign = group(f"Sign.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        arc([p, p + 0.024 * F + 0.014 * s * X, m], 0.0134, sign, frame, 9, 7)
        arc(
            [m, m + 0.021 * F + 0.009 * s * X, n],
            lambda t: 0.0131 - 0.0024 * t,
            tip,
            frame,
            9,
            7,
        )
        bead(m, 0.014, tip, frame)
        bead(n, 0.011, tip, frame)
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
        arc([p, q + 0.052 * s * X - 0.054 * Z, q], 0.014, w, frame)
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
        frame,
        14,
        8,
    )
    cuff = group(f"Cuff.{s}")
    axis = (arms[s][1] - q).normalized()
    normal = axis.cross(X).normalized()
    side = axis.cross(normal)
    for j in range(3):
        u = q + (0.021 + j * 0.014) * axis
        ring(u, 0.067 * normal, 0.067 * side, 0.009, cuff, rust if j else boot, 25, 6)
    for i in range(6):
        angle = i * 0.4 - 0.7
        p = q + 0.044 * axis + 0.071 * (cos(angle) * normal + sin(angle) * side)
        bead(p, 0.004, cuff, frame)


painting.scale(456, 684)
painting.pack()
mesh.finish("Gann Orlop • Wheelchair runner")


counts = dict(Idle=164, Move=64, Attack=126, Hit=37, Victory=181, Yield=108)


def pose(name, t, p, key, beat):
    def shove(a, b, c, d):
        return beat("Attack", a / 126, b / 126, c / 126, d / 126)

    step = float(name == "Move")
    listen = shove(0, 19, 23, 41)
    brace = shove(24, 46, 49, 70)
    push = shove(48, 72, 76, 106)
    check = shove(73, 91, 97, 125)
    hit = beat("Hit", 0, 0.211, 0.239, 0.719)
    flinch = beat("Hit", 0.234, 0.568, 0.594, 0.974)
    watch = beat("Victory", 0.047, 0.213, 0.759, 0.963)
    rock = beat("Victory", 0.164, 0.293, 0.563, 0.747) * sin(4 * p)
    call = beat("Victory", 0.516, 0.714, 0.799, 0.929)
    lose = beat("Yield", 0.061, 0.889)
    bow = beat("Yield", 0.251, 0.973)
    w = sin(p)
    offset = V(
        (
            0.026 * w
            + 0.041 * step * cos(p)
            + 0.031 * listen
            - 0.047 * brace
            + 0.053 * push
            - 0.061 * hit
            + 0.043 * call,
            -0.021 * w
            + 0.137 * brace
            - 0.511 * push
            - 0.131 * check
            + 0.121 * hit
            + 0.061 * rock
            - 0.139 * lose,
            -0.024
            - 0.014 * w
            - 0.067 * step
            - 0.034 * step * cos(2 * p)
            - 0.077 * brace
            - 0.164 * push
            - 0.043 * hit
            - 0.033 * watch
            - 0.164 * lose,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.237 * cos(phase) * F + 0.119 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.241 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.092 - 0.074 * w - 0.251 * step - 0.131 * push - 0.176 * lose))
    turn = Q(
        Z,
        0.063 * w
        + 0.084 * step * sin(p)
        + 0.157 * listen
        - 0.085 * brace
        + 0.066 * push
        - 0.144 * hit
        + 0.149 * call,
    ) @ Q(
        X,
        0.118
        + 0.043 * w
        + 0.067 * step
        - 0.137 * brace
        + 0.261 * push
        - 0.186 * hit
        + 0.153 * flinch
        + 0.107 * watch
        - 0.156 * call
        + 0.441 * lose,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.071
            - 0.174 * cos(p)
            - 0.639 * listen
            + 0.246 * brace
            - 0.126 * push
            + 0.131 * check
            + 0.518 * hit
            - 0.439 * watch
            + 1.017 * call,
        )
        @ Q(
            X,
            0.024
            + 0.037 * sin(2 * p)
            + 0.147 * listen
            - 0.197 * brace
            - 0.226 * push
            - 0.274 * hit
            + 0.251 * flinch
            + 0.429 * watch
            - 0.573 * call
            + 0.199 * bow,
        ),
    )
    key(
        "Pressure",
        Q(
            Y,
            0.121 * sin(5 * p)
            + 0.473 * brace
            - 0.451 * push
            + 0.313 * check
            - 0.349 * hit
            + 0.297 * rock,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.057
            + 0.054 * cos(3 * p)
            + 0.214 * listen
            + 0.247 * brace
            + 0.161 * push
            + 0.318 * hit
            + 0.226 * watch
            + 0.433 * call
            + 0.123 * call * sin(12 * p)
            + 0.173 * bow,
        ),
    )
    # The linkage lives in wheel space. Root travel is cancelled before
    # solving the arms so the handles never depart their respective palms.
    travel = (
        0.014 * w
        - 0.126 * brace
        + 0.719 * push
        + 0.116 * check
        - 0.113 * hit
        + 0.047 * rock
        + 0.084 * lose
    )
    key("Chair", Q(), travel * F - offset)
    theta = step * p + travel / 0.45
    key(
        "Captain",
        Q(
            X,
            0.029 * w
            + 0.138 * brace
            - 0.124 * push
            + 0.073 * check
            + 0.112 * hit
            - 0.119 * rock,
        ),
    )
    key(
        "Fare",
        Q(
            X,
            0.146 * cos(2 * p)
            + 0.259 * step * sin(4 * p)
            + 0.394 * brace
            - 0.846 * push
            + 0.519 * check
            - 0.481 * hit
            + 0.513 * rock,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(f"Wheel.{s}", Q(X, theta))
        key(f"Caster.{s}", Q(X, 5 * theta))
        key(
            f"Lock.{s}",
            Q(Y, s * 0.083 * sin(2 * p + s))
            @ Q(
                X,
                0.066 * cos(p + s)
                + 0.223 * listen
                - 0.126 * push
                - 0.177 * hit
                + 0.157 * call,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.031
                    + 0.017 * sin(p + s)
                    + 0.123 * step
                    + 0.141 * push
                    + 0.119 * lose
                ),
            )
            @ Q(X, 0.059 * cos(p + s) + 0.281 * step + 0.224 * push + 0.146 * lose),
        )
        start = chest + turn @ (a - chest)
        target = b + travel * F - offset
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.626 * X + 0.113 * Y - 0.561 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", Q())
        key(f"Cuff.{s}", Q())
        for i in range(4):
            grip = (
                0.713
                + 0.023 * cos(p + i)
                + 0.018 * i
                + 0.133 * listen
                + 0.087 * brace
                + 0.127 * push
                + 0.083 * hit
                - 0.094 * watch
                + 0.116 * call
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.842 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.091 + 0.044 * push - 0.094 * watch + 0.161 * call)),
        )


bake(rig, tuple(counts.values()), pose)
