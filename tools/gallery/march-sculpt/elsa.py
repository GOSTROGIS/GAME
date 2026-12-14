"""Elsa Mink • Interpreter of gestures. Blender 4.3 -- model.glb."""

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
    "Elsa Mink", bpy.data.armatures.new("Mirror-Salt Waste")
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
rng = random.Random(159831)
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
    shoulder = V((s * 0.223, 0, 1.656))
    elbow = V((s * 0.347, -0.024, 1.334))
    wrist = V((-0.408, -0.148, 1.075)) if s < 0 else V((0.398, -0.154, 1.062))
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
        q = p + 0.021 * (j - 1.5) * s * X - 0.096 * Z
        m = q - (0.039 - 0.004 * abs(j - 1)) * Z
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", m, m - 0.039 * Z, f"Sign.{s}.{j}")
    q = p - 0.044 * s * X - 0.042 * Z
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


pend = V((0.134, -0.198, 1.109))
joint("Prism", pend, pend - 0.349 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Witness silk",
    Path(__file__).resolve().parents[3] / "site/factions/glass_witnesses/elsa_mink.png",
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


skin = finish("Hands", (0.243, 0.128, 0.105))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.248, 0.167, 0.129))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000517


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


# Adapt the Reed Sisters face loft to the interpreter’s sharp cheekbones and short jaw.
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
        + 39 * g(x, z + 38, 27, 52)
        + 33 * g(x, z + 85, 35, 34)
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
    f += 1.39 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 1.25 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Elsa. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.519, 0.381, 0.321]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 533 + 0.293 * x - 0.049 * z
py = 64 - 0.263 * z - 0.024 * x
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
im = bpy.data.images.new("Elsa • weathered cheeks", width=W, height=D)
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
        z = 33 + 18 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
rgba[:, :, :3] = np.array([0.446, 0.224, 0.196]) + grad * np.array(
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
ash = finish("Smoked wool", (0.318, 0.226, 0.184))
hemp = finish("Waxed cotton", (0.197, 0.128, 0.092))
cloud = finish("Silver wave", (0.577, 0.444, 0.362))
shadow = finish("Natural umber", (0.143, 0.094, 0.064))
sleet = finish("Silvered roots", (0.441, 0.343, 0.251))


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


frame = finish("Gunmetal", (0.14, 0.083, 0.047), 0.781, 0.311)
lens = finish("Polished silver", (0.357, 0.314, 0.289), 0.872, 0.219)
glass = finish("Mirror flash", (0.764, 0.823, 0.881), 0.596, 0.173, 0.116)
nail = finish("Lacquer", (0.052, 0.014, 0.022), 0.228, 0.227)
wine = finish("Witness velvet", (0.079, 0.017, 0.027), 0.146, 0.714)
boot = finish("Laced leather", (0.049, 0.026, 0.019), 0.314, 0.524)
# A low centre part. The bob rolls outward at jaw level and breaks
# into little independent flicks behind the ears.
for s in sides:
    q = head + V((s * 0.093, -0.017, -0.033))
    oval(q, 0.021 * X, 0.026 * Y, 0.034 * Z, skin, H, 14, 9)
    oval(q + 0.016 * s * X, 0.009 * X, 0.018 * Y, 0.021 * Z, blush, H, 11, 7)
    for i in range(28):
        a = 1.028 + i * 0.079
        pts = []
        for j in range(23):
            t = j / 22
            c = t * (2.064 + 0.315 * sin(a)) + 0.074
            v = a + 0.139 * sin(9 * t + i * 0.2) + 0.071 * sin(17 * t + i)
            r = 0.116 + 0.011 * sin(9 * t + i * 0.39) + 0.063 * t**3
            p = head + V(
                (
                    s * r * sin(v) * sin(c),
                    0.017 - 0.144 * cos(v) * sin(c) + 0.011 * sin(14 * t + i),
                    0.159 * cos(c) - 0.021 * t + 0.016 * sin(8 * t + i),
                )
            )
            p += 0.034 * t**4 * s * X
            pts.append(p)
        lock(
            pts,
            0.013,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.444) * 1.89)),
            i % 3 != 1,
            14,
        )
    for i in range(10):
        a = 0.047 * i
        pts = [
            head + V(v)
            for v in [
                (s * 0.004, -0.023 + 0.042 * a, 0.146),
                (s * 0.037, -0.071 + 0.057 * a, 0.141 + 0.019 * a),
                (s * 0.086, -0.097 + 0.046 * a, 0.104 + 0.079 * a),
                (s * 0.099, -0.077 + 0.091 * a, 0.049 + 0.043 * a),
                (s * 0.124, -0.071 + 0.113 * a, 0.013),
                (s * 0.143, -0.059 + 0.11 * a, -0.054),
                (s * 0.126, -0.026 + 0.17 * a, -0.081),
                (s * 0.154, -0.02 + 0.14 * a, -0.103 + 0.071 * a),
            ]
        ]
        lock(
            pts,
            0.0053,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.443) * 1.821)),
            i % 3 == 0,
            11,
        )

    arc(
        [q, q + 0.022 * s * X - 0.034 * Z, q + 0.019 * s * X - 0.053 * Z],
        0.002,
        H,
        frame,
        9,
        4,
    )
    block(q + 0.018 * s * X - 0.052 * Z, 0.011 * X, 0.007 * Y, 0.016 * Z, H, lens)


# Fine chain on the lower lip. Each plaque carries a bright bevel.
def chain(t):
    x = (t - 0.5) * 296
    return facepos(x, -146 + 0.0013 * x * x, 16)


tube(chain, 0.0018, H, frame, 38, 5)
for i in range(19):
    p = chain((i + 0.381) / 19)
    ring(p, 0.004 * X, 0.003 * Z, 0.001, H, lens, 9, 4)
    if i % 3 == 0:
        q = p - 0.019 * Z + 0.003 * F
        block(q, 0.005 * X, 0.002 * Y, 0.009 * Z, H, frame)
        bead(q + 0.003 * F - 0.008 * Z, 0.002, H, glass)
# Coiled roots laterally frame the part instead of laying against the brow.
for s in sides:
    for j in range(13):
        u = j / 12
        lock(
            [
                head + V(pt)
                for pt in [
                    (s * 0.001, -0.051 + 0.023 * u, 0.135 + 0.018 * u),
                    (s * 0.014, -0.089 + 0.051 * u, 0.117 + 0.039 * u),
                    (s * 0.047, -0.116 + 0.058 * u, 0.116 + 0.049 * u),
                    (s * 0.081, -0.113 + 0.066 * u, 0.081 + 0.053 * u),
                    (s * 0.109, -0.082 + 0.041 * u, 0.052 + 0.036 * u),
                    (s * 0.117, -0.051 + 0.046 * u, 0.027 + 0.043 * u),
                ]
            ],
            0.006,
            lambda t: H,
            j % 4 > 0,
            9,
        )
# Root filaments continue across the crown into the whorl at the nape.
for s in sides:
    for j in range(6):
        x = s * (0.002 + j * 0.006)
        arc(
            [
                head + V((x, -0.089, 0.129)),
                head + V((x, -0.038, 0.155)),
                head + V((x, 0.024, 0.165)),
                head + V((x, 0.091, 0.138)),
                head + V((x, 0.141, 0.076)),
            ],
            0.0051,
            H,
            shadow if not j else sleet,
            21,
            5,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.247, 0.181, 0.904),
            (0.208, 0.157, 1.087),
            (0.158, 0.128, 1.279),
            (0.179, 0.144, 1.411),
            (0.208, 0.169, 1.519),
            (0.214, 0.133, 1.608),
            (0.172, 0.101, 1.683),
            (0.071, 0.068, 1.726),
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
        uv(294 + 13 * sin(tau * v), 266 - 87 * u),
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


def tile(p, x, n, z, w, m):
    block(p, x, n, z, w, m)
    bead(p + 0.81 * z + n, 0.003, w, frame)


# Alternating plate rows overlap the lower edge of the preceding row.
for i in range(8):
    t = 0.243 + i * 0.074
    for j in range(24):
        a = (j + 0.5 * (i % 2)) * tau / 24
        p = jerkin(t, a, 0.016)
        n = X * sin(a) + F * cos(a)
        x = Z.cross(n)
        d = (jerkin(t + 0.03, a) - jerkin(t - 0.03, a)).normalized()
        tile(
            p,
            (0.026 + 0.004 * abs(sin(a))) * x,
            0.008 * n,
            0.034 * d,
            jw(t),
            frame if j % 6 == 3 else lens,
        )
for i in range(5):
    p = root + (0.064 + 0.022 * i) * Z
    ring(p, 0.236 * X, 0.194 * Y, 0.019, waist, boot if i < 4 else frame, 36)
for i in range(3):
    p = head - (0.184 + i * 0.022) * Z
    ring(p, 0.093 * X, 0.096 * Y, 0.022, torso, frame, 27, 6)
    ring(p + 0.011 * Z, 0.112 * X, 0.114 * Y, 0.003, torso, lens, 28, 5)
p = V((0.027, -0.237, 1.171))
block(p, 0.051 * X, 0.016 * Y, 0.048 * Z, waist, frame)
ring(p + 0.014 * F, 0.043 * X, 0.032 * Z, 0.004, waist, lens, 15)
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
        [0.12, 0.121, 0.112, 0.106, 0.081, 0.08, 0.069, 0.058, 0.051],
        lambda t, v: uv(337 + 8 * sin(v * tau), 451 + 84 * t),
    )
    oval(b + 0.064 * F - 0.055 * Z, 0.073 * X, 0.153 * Y, 0.054 * Z, boot, shoe, 18, 12)
    oval(
        b + 0.071 * F - 0.098 * Z, 0.076 * X, 0.183 * Y, 0.013 * Z, frame, shoe, 22, 12
    )
    post(
        b + 0.077 * F - 0.049 * Z,
        b + 0.256 * F - 0.093 * Z,
        0.061,
        shoe,
        frame,
        13,
        0.003,
    )
    arc(
        [
            b + 0.061 * Z,
            b + 0.059 * F,
            b + 0.168 * F - 0.042 * Z,
            b + 0.257 * F - 0.092 * Z,
        ],
        0.006,
        shoe,
        lens,
        15,
    )
    for j in range(3):
        p = b.lerp(k, 0.179 + 0.276 * j)
        ring(
            p,
            (0.073 + 0.006 * j) * X,
            (0.061 + 0.013 * j) * Y + 0.064 * s * Z,
            0.009,
            shin,
            boot,
            21,
            5,
        )
        ring(
            p,
            (0.071 + 0.008 * j) * X,
            (0.069 + 0.008 * j) * Y - 0.057 * s * Z,
            0.006,
            shin,
            frame,
            21,
            5,
        )

    def greave(t, v):
        n = sin(v * pi - 0.5 * pi) * X + cos(v * pi - 0.5 * pi) * F
        return (
            b.lerp(k, t)
            + (0.058 + 0.047 * t + 0.016 * sin(pi * v)) * n
            + 0.063 * t**4 * sin(pi * v) * Z,
            shin,
            (t, v),
        )

    grid(13, 14, greave, frame)
    for v in [0.031, 0.49, 0.964]:
        tube(lambda t: greave(t, v)[0], 0.004, shin, lens, 16, 5)
    # Two asymmetric brocade panels with genuine folds and hanging
    # gilt hems. The shorter panel reveals the leading greave.
    for i in range(2):

        def train(t, v):
            a = s * (0.399 + (pi - 0.387) * v - 0.194 * (s < 0) + 0.131 * i)
            r = (
                0.263
                + 0.298 * t**1.233
                + 0.023 * sin(17 * a + 2 * t)
                + 0.014 * sin(9 * a - 5 * t)
                + 0.029 * i
            )
            p = V(
                (
                    r * sin(a),
                    -0.811 * r * cos(a) + 0.121 * t,
                    1.159
                    - t * (0.787 + 0.301 * v + 0.193 * (s < 0) - i * 0.349)
                    + 0.113 * t * cos(2 * a)
                    + 0.014 * sin(22 * v) * t**5,
                )
            )
            p.z = max(0.168 + 0.04 * i, p.z)
            return (
                p,
                mix("Root", f"Tail.{s}", ease(t * 1.391)),
                uv(277 + 54 * sin(v * pi * 0.61) - 88 * t, 297 + 228 * t),
            )

        grid(24, 41, train, panel, s > 0)
        for v in [0.015, 0.977]:
            tube(lambda t: train(t, v)[0], 0.007, lambda t: train(t, v)[1], wine, 23, 5)
            stitch(
                lambda t: train(t, v)[0] + 0.005 * F,
                lambda t: train(t, v)[1],
                frame,
                35,
                0.002,
            )
        tube(lambda v: train(0.986, v)[0], 0.006, train(1, 0.51)[1], frame, 36)
        for j in range(12):
            t = 0.083 + 0.077 * j
            w = train(t, 0.027)[1]
            p = train(t, 0.027)[0]
            ring(p, 0.019 * X, 0.026 * Z, 0.003, w, frame, 12, 4)
            bead(p, 0.006, w, straw)
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.081, 0.127, 0.104, 0.136, 0.079, 0.078, 0.06, 0.052, 0.043],
        lambda t, v: uv(221 + 11 * cos(v * tau), 124 + 54 * t),
    )
    for j in range(3):
        q = 0.08 + 0.133 * j
        tube(lambda v: arm(q, v), 0.016, aw(q), frame, 27)
        tube(lambda v: arm(q + 0.027, v), 0.007, aw(q), lens, 27)
        for i in range(10):
            a0 = i * 0.1
            arc(
                [
                    arm(q, a0),
                    arm(q + 0.059, a0) + 0.07 * (arm(q + 0.059, a0) - a),
                    arm(q + 0.133, a0),
                ],
                0.011,
                aw(q),
                wine if s > 0 else frame,
                9,
            )
    for i in range(3):
        q = 0.591 + 0.097 * i
        tube(lambda v: arm(q, v), 0.017, aw(q), frame, 21, 6)
        tube(lambda v: arm(q - 0.028, v), 0.009, aw(q), lens, 21, 5)
for s in sides:
    for i in range(3):

        def span(t):
            return jerkin(
                0.427 + 0.083 * i + 0.246 * t * t, s * (0.017 + t * 0.935), 0.034
            )

        tube(span, 0.006, torso, frame, 25, 5)
        for j in range(14):
            q = span((j + 0.5) / 14)
            ring(q, 0.009 * X, 0.013 * Z, 0.002, torso, lens if j % 2 else frame, 9, 4)
for i in range(5):
    p = jerkin(0.319 + i * 0.137, 0, 0.049)
    block(p, 0.022 * X, 0.007 * Y, 0.024 * Z, jw(0.319 + i * 0.137), frame)
    bead(p + 0.008 * F, 0.01, jw(0.319 + i * 0.137), glass)


w = group("Prism")
p = pend + 0.067 * F
ring(p, 0.031 * X, 0.039 * Z, 0.007, w, frame, 16)
for j in range(6):
    q = p - (0.044 + 0.026 * j) * Z
    ring(q, 0.011 * (Y if j % 2 else X), 0.021 * Z, 0.004, w, lens, 11, 5)
q = p - 0.236 * Z
for j in range(4):
    a = pi * j / 2
    u = q + 0.064 * (X * cos(a) + Y * sin(a))
    v = q + 0.064 * (X * cos(a + pi / 2) + Y * sin(a + pi / 2))
    arc([q + 0.056 * Z, u, q - 0.163 * Z], 0.006, w, frame)
    post(u, v, 0.005, w, lens, 7)
    grid(
        5,
        3,
        lambda t, x: (u.lerp(v, x).lerp(q - 0.166 * Z, t), w, (t, x)),
        glass if j == 3 else frame,
    )
arc([q - 0.159 * Z, q - 0.293 * Z, q - 0.408 * Z + 0.014 * F], 0.005, w, lens)


def front(t, v):
    x = (v - 0.5) * 0.137
    return (
        V((x, -0.214 - 0.187 * t - 0.017 * cos(v * 17 + t), 1.135 - 0.384 * t)),
        group("Hem"),
        uv(213 + 19 * v, 391 + 44 * t),
    )


grid(16, 17, front, panel)
for i in range(5):
    p = front(0.99, i / 4)[0]
    arc(
        [p, p + 0.016 * F - 0.056 * Z, p - 0.004 * Y - 0.118 * Z],
        0.009,
        group("Hem"),
        wine,
    )


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.051 * Z, 0.051 * X, 0.031 * Y, 0.061 * Z, skin, w, 17, 11)
    for i in range(4):
        p = q + 0.021 * (i - 1.5) * s * X - 0.096 * Z
        m = p - (0.039 - 0.004 * abs(i - 1)) * Z
        n = m - (0.044 - 0.007 * abs(i - 1)) * Z
        sign = group(f"Sign.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        bead(p, 0.012, w, skin)
        arc(
            [p, p.lerp(m, 0.46) + 0.002 * Y, m],
            lambda t: 0.0116 - 0.0019 * t,
            sign,
            skin,
            8,
            7,
        )
        bead(m, 0.011, tip, skin)
        arc([m, m.lerp(n, 0.46), n], lambda t: 0.0098 - 0.0026 * t, tip, skin, 8, 7)
        oval(n, 0.0077 * X, 0.0074 * Y, 0.0087 * Z, skin, tip, 10, 6)
        oval(
            n + 0.006 * Z + 0.007 * F, 0.006 * X, 0.0021 * Y, 0.009 * Z, nail, tip, 9, 5
        )
        arc(
            [p + 0.011 * F, p + 0.021 * F + 0.029 * Z, q + 0.009 * F - 0.009 * Z],
            0.0029,
            w,
            skin,
            7,
            5,
        )
    thumb = group(f"Thumb.{s}")
    p = q - 0.044 * s * X - 0.042 * Z
    arc(
        [
            p,
            p - 0.011 * s * X - 0.018 * Z + 0.013 * Y,
            p - 0.019 * s * X - 0.049 * Z + 0.028 * Y,
            p - 0.009 * s * X - 0.067 * Z + 0.039 * Y,
        ],
        lambda t: 0.016 - 0.004 * t,
        thumb,
        skin,
        11,
        7,
    )
    for j in range(3):
        axis = (arms[s][1] - q).normalized()
        normal = axis.cross(X).normalized()
        side = axis.cross(normal)
        u = q + (0.019 + j * 0.021) * axis
        w = group(f"Cuff.{s}")
        ring(u, 0.071 * normal, 0.072 * side, 0.009, w, frame, 24, 6)
        for i in range(16):
            a = tau * (i + 0.39 * (j % 2)) / 16
            n = sin(a) * normal + cos(a) * side
            x = n.cross(axis)
            block(
                u + 0.078 * n,
                0.013 * x,
                0.005 * n,
                0.01 * axis,
                w,
                lens if (i + j) % 4 else frame,
            )


painting.scale(456, 684)
painting.pack()
mesh.finish("Elsa Mink • Interpreter of gestures")


counts = dict(Idle=131, Move=42, Attack=109, Hit=33, Victory=172, Yield=92)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 109, b / 109, c / 109, d / 109)

    step = float(name == "Move")
    count = cue(0, 19, 24, 38)
    draw = cue(17, 39, 44, 63)
    thrust = cue(45, 63, 66, 83)
    release = cue(64, 81, 91, 108)
    hit = beat("Hit", 0, 0.186, 0.289, 0.711)
    recover = beat("Hit", 0.277, 0.544, 0.619, 0.977)
    read = beat("Victory", 0.021, 0.172, 0.784, 0.972)
    judge = beat("Victory", 0.289, 0.575, 0.737, 0.946)
    drop = beat("Yield", 0.057, 0.847)
    sigh = beat("Yield", 0.326, 0.966)
    w = sin(p)
    poise = (
        1.0
        if name == "Idle"
        else (
            0.0
            if name == "Move"
            else 1.0
            - beat(
                name,
                0,
                0.128,
                1 if name == "Yield" else 0.844,
                2 if name == "Yield" else 1,
            )
        )
    )
    present = poise + 0.384 * count + 0.123 * read + 0.221 * release
    offset = V(
        (
            0.021 * w
            + 0.046 * step * cos(p)
            - 0.061 * count
            + 0.112 * draw
            - 0.107 * thrust
            + 0.081 * hit,
            -0.027 * w
            + 0.067 * draw
            - 0.423 * thrust
            - 0.039 * release
            + 0.117 * hit
            + 0.093 * drop,
            -0.013
            - 0.009 * w
            - 0.049 * step
            - 0.024 * step * cos(2 * p)
            - 0.083 * draw
            - 0.142 * thrust
            - 0.081 * hit
            - 0.142 * drop,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.189 * cos(phase) * F + 0.113 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.169 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.029 - 0.019 * w - 0.168 * step - 0.179 * thrust - 0.083 * drop))
    key(
        "Prism",
        Q(
            Y,
            0.071 * cos(p)
            + 0.314 * draw
            - 0.147 * thrust
            - 0.217 * count
            + 0.199 * hit
            + 0.214 * step * sin(p)
            + 0.098 * judge,
        )
        @ Q(
            X,
            -0.216
            - 0.089 * w
            - 0.179 * step
            - 0.326 * thrust
            - 0.263 * drop
            - 0.096 * read,
        ),
    )
    turn = Q(
        Z,
        0.051 * w
        + 0.131 * step * sin(p)
        - 0.227 * count
        + 0.647 * draw
        - 0.534 * thrust
        + 0.159 * release
        + 0.389 * hit
        - 0.196 * judge,
    ) @ Q(
        X,
        0.033 * w
        + 0.043 * step
        - 0.128 * draw
        + 0.277 * thrust
        - 0.151 * hit
        + 0.126 * recover
        + 0.083 * read
        + 0.398 * drop,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.013
            + 0.121 * cos(p)
            + 0.174 * count
            - 0.446 * draw
            + 0.476 * thrust
            - 0.347 * release
            - 0.324 * hit
            + 0.457 * read
            - 0.623 * judge,
        )
        @ Q(
            X,
            -0.067
            + 0.057 * sin(2 * p)
            + 0.196 * count
            + 0.169 * draw
            - 0.116 * thrust
            - 0.211 * hit
            + 0.173 * recover
            + 0.239 * read
            - 0.261 * judge
            + 0.447 * sigh,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.053 * sin(2 * p + s))
            @ Q(
                X,
                0.069 * cos(p + s)
                - 0.091 * count
                + 0.181 * thrust
                - 0.217 * hit
                + 0.136 * read,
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
                    + 0.063 * step
                    + 0.118 * thrust
                    + 0.131 * drop
                ),
            )
            @ Q(
                X,
                0.027 * cos(p + s)
                + 0.109 * step
                + 0.147 * thrust
                + 0.173 * drop
                + 0.027 * sigh,
            ),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.028 * w
                    - 0.176 * count
                    + 0.079 * draw
                    - 0.387 * thrust
                    - 0.181 * release
                    + 0.061 * hit
                    - 0.104 * read
                    + 0.086 * judge,
                    -0.044 * w
                    + 0.161 * step * cos(p)
                    - 0.223 * count
                    + 0.156 * draw
                    - 0.582 * thrust
                    - 0.228 * release
                    - 0.229 * read
                    + 0.133 * judge,
                    0.037 * w
                    + 0.493 * count
                    + 0.401 * draw
                    + 0.271 * thrust
                    + 0.389 * release
                    + 0.119 * hit
                    + 0.588 * read
                    - 0.154 * judge,
                )
            )
            rot = (
                Q(
                    Z,
                    0.067 * w
                    - 0.319 * count
                    + 0.314 * draw
                    - 0.406 * thrust
                    - 0.293 * read
                    + 0.164 * judge,
                )
                @ Q(
                    X,
                    -0.048 * w
                    - 0.153 * step
                    - 1.743 * count
                    - 0.861 * draw
                    - 1.427 * thrust
                    - 1.461 * release
                    - 0.447 * hit
                    - 2.297 * read
                    + 0.428 * judge,
                )
                @ Q(Y, 0.176 * count + 0.271 * thrust - 0.218 * read + 0.631 * judge)
            )
        else:
            move = V(
                (
                    0.027 * w
                    + 0.044 * count
                    + 0.136 * draw
                    - 0.241 * thrust
                    + 0.239 * release
                    + 0.171 * hit
                    + 0.119 * read
                    + 0.153 * judge,
                    -0.039 * w
                    - 0.147 * step * cos(p)
                    - 0.161 * count
                    - 0.347 * draw
                    + 0.319 * thrust
                    - 0.267 * release
                    + 0.121 * hit
                    - 0.247 * read
                    - 0.104 * judge,
                    0.049 * w
                    + 0.226 * count
                    + 0.447 * draw
                    + 0.174 * thrust
                    + 0.316 * release
                    + 0.299 * hit
                    + 0.559 * read
                    + 0.036 * judge,
                )
            )
            rot = Q(
                X,
                0.073 * w
                - 0.753 * count
                - 1.376 * draw
                + 0.231 * thrust
                - 1.067 * release
                - 0.361 * hit
                - 2.269 * read
                - 0.204 * judge,
            ) @ Q(Z, 0.163 * count + 0.283 * draw - 0.204 * release + 0.191 * judge)
        if s < 0:
            move += present * V((0.071, -0.487, 0.566))
            rot = rot @ Q(X, -2.796 * present) @ Q(Y, 0.241 * present)
        else:
            move += present * V((-0.237, -0.196, 0.554))
            rot = rot @ Q(X, -2.643 * present) @ Q(Y, -0.695 * present)
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.629 * X + 0.211 * Y - 0.374 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        # Three answers to one repeated gesture. The right hand closes
        # identically on each count. The left replies in a new shape.
        for i in range(4):
            delay = 0.009 * (3 - i)
            vow = sum(
                beat("Victory", n + delay, n + 0.063 + delay, n + 0.12, n + 0.176)
                * (1 if s > 0 else int(i in ((1, 2, 3), (0, 3), (2,))[j]))
                for j, n in enumerate((0.151, 0.362, 0.571))
            )
            lock = (
                cue(25 + 3 * (3 - i), 39 + 3 * (3 - i), 68, 81)
                if s > 0
                else 0.71 * thrust + 0.236 * release
            )
            k0 = (
                0.153
                + 0.051 * sin(p + i)
                + 0.089 * step
                + 0.231 * hit
                + 0.093 * sigh
                + 1.017 * lock
                + 1.069 * vow
                + poise * (1.044 if s > 0 or i in (2, 3) else -0.129)
            )
            key(
                f"Sign.{s}.{i}",
                Q(X, k0)
                @ Q(Y, (i - 1.5) * s * 0.107 * (count + release + 0.563 * judge)),
            )
            key(f"Tip.{s}.{i}", Q(X, 1.131 * k0))
        vow = sum(
            beat("Victory", n + 0.07, n + 0.099, n + 0.126, n + 0.163)
            for n in (0.151, 0.362, 0.571)
        )
        key(
            f"Thumb.{s}",
            Q(
                Y,
                -s
                * (
                    0.136
                    + 0.061 * w
                    + 0.089 * step
                    + 0.791 * cue(48, 56, 67, 74)
                    + 0.712 * vow
                    + 0.618 * poise
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
