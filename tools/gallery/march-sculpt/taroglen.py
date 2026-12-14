"""Taro Glen • Mouse keeper. Blender 4.3 -- model.glb."""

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
    "Taro Glen", bpy.data.armatures.new("Pale Measure")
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
rng = random.Random(76571)
rand = rng.uniform
root = V((0, 0, 0.855))
chest = V((0, 0, 0.967))
head = V((0, -0.011, 1.541))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.093, 0, 0.842))
    knee = V((s * 0.123, -0.046, 0.443))
    ankle = V((s * 0.136, 0.019 + s * 0.053, 0.089))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.171, 0, 1.334))
    elbow = V((s * 0.282, -0.074, 1.063))
    wrist = V((-0.246, -0.219, 1.398)) if s < 0 else V((0.244, -0.274, 1.381))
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
        q = (
            p - 0.029 * X + 0.026 * F - (0.029 + 0.019 * j) * Z
            if s < 0
            else p + (0.019 * j - 0.027) * X + 0.079 * F
        )
        m = q + 0.043 * F
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", m, m + 0.031 * F, f"Sign.{s}.{j}")
    q = p + 0.034 * X - 0.021 * Z if s < 0 else p - 0.034 * X + 0.028 * F
    joint(f"Thumb.{s}", q, q - 0.041 * Z + 0.026 * F, f"Hand.{s}")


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


grip = arms[-1][2] + 0.043 * F - 0.083 * Z
book = arms[1][2] + 0.043 * F - 0.083 * Z
joint("Staff", grip, grip - 0.201 * Z, "Hand.-1")
cup = arms[1][2] + 0.081 * F
snout = cup + 0.043 * Z - 0.019 * X
joint("Mouse", cup, cup + 0.089 * Z, "Hand.1")
joint("Nose", snout, snout - 0.043 * X + 0.032 * Z, "Mouse")
joint("Train", cup + 0.046 * X + 0.023 * Z, cup + 0.157 * X - 0.024 * Z, "Mouse")
joint("Scarf", V((0.097, -0.114, 1.377)), V((0.104, -0.187, 1.089)), "Chest")
joint("Flap", V((0.076, 0.124, 1.364)), V((0.14, 0.156, 1.037)), "Chest")


mesh.sculpt()
panel = mesh.front = paint(
    "Assize corduroy",
    Path(__file__).resolve().parents[3] / "site/factions/pale_assize/taro_glen.png",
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


skin = finish("Hands", (0.317, 0.197, 0.146))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.096, 0.028, 0.008))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000411


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 43, -121, 74),
    (-242, 86, -91, 112),
    (-207, 113, -65, 149),
    (-173, 129, -41, 175),
    (-121, 156, -17, 195),
    (-79, 174, -2, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the apprentice’s short chin and freckled cheeks.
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
    f = -21 * g(x - 113, z + 62, 56, 42) + 5 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 23 * g(x, z + 38, 27, 52)
        + 22 * g(x, z + 85, 35, 34)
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
        f += 0.13 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 0.69 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.63 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Taro. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.668, 0.514, 0.427]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 256 + 0.127 * x + 0.026 * z
py = 83 - 0.109 * z - 0.044 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.181 * (albedo - pix[:, :, :3])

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
oval(head - 0.157 * Z, 0.046 * X, 0.049 * Y, 0.127 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (36 + 86 * u),
            -6 + 8 * u + f * (-16 + 27 * v + 4 * v * (1 - u)),
            3.1 + 9.6 * f,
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
                        (0.226 + tint, 0.139 + tint, 0.098 + tint)
                        if r <= 16
                        else (0.594, 0.511, 0.461)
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
        z = 37 + 16 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    x = 144 * (u - 0.5)
    z = (
        -160
        - 6.3 * abs(2 * u - 1) ** 2
        + 4.2 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((24 if k else -31) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.311, 0.166, 0.137]) + grad * np.array(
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
ash = finish("Smoked wool", (0.117, 0.043, 0.018))
hemp = finish("Waxed cotton", (0.179, 0.051, 0.013))
cloud = finish("Silver wave", (0.313, 0.153, 0.062))
shadow = finish("Natural umber", (0.069, 0.021, 0.007))
sleet = finish("Silvered roots", (0.204, 0.071, 0.021))


# A swept crown with a part right of centre. Build each lock as an
# elliptic curl with secondary strands following its whorl.
def base(t, v):
    a = v * tau
    u = t * (0.787 + 1.546 * ease((0.959 - cos(a)) / 0.998))
    return head + V(
        (
            0.088 * sin(a) * sin(u),
            0.017 - 0.104 * cos(a) * sin(u),
            0.124 * cos(u) + 0.003,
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


frame = finish("Assize gold", (0.449, 0.221, 0.069), 0.774, 0.239)
nail = finish("Fingernails", (0.362, 0.214, 0.154), 0.134, 0.387)
boot = finish("Assize boots", (0.051, 0.026, 0.018), 0.118, 0.497)
blue = finish("Torn twill", (0.057, 0.071, 0.113), 0.104, 0.531)
cream = finish("Winter coat", (0.614, 0.529, 0.446), 0.016, 0.733)
pink = finish("Whiskers", (0.349, 0.136, 0.097))
twill = finish("Pocket flap", (0.176, 0.111, 0.058), 0.052, 0.677)
# Fine freckles, windblown cowlick, uneven ears and a short fringe.
for s in sides:
    q = head + 0.074 * s * X - 0.017 * Z - 0.006 * Y
    oval(q, 0.025 * X, 0.017 * Y, 0.029 * Z, skin, H, 16, 9)
    oval(
        q + 0.008 * s * X + 0.007 * F, 0.017 * X, 0.014 * Y, 0.018 * Z, blush, H, 16, 9
    )
    for i in range(73):
        a = rand(3, 123)
        k = rand(-86, -27)
        p = facepos(a * s, k, 1.89)
        r = rand(0.00031, 0.00107)
        oval(p, r * X, r * Y, 0.874 * r * Z, rng.choice([blush, straw, fold]), H, 6, 4)
    for j in range(41):
        a = 0.514 + j * 0.077
        pts = []
        for i in range(19):
            t = i / 18
            b = a + 0.149 * sin(12 * t + j * 0.217) + 0.147 * t
            u = 0.097 + t * (
                1.191 + 0.947 * ease((a - 0.391) * 0.749) + 0.116 * cos(j * 1.024)
            )
            r = 0.097 + 0.009 * sin(t * 9 + j * 0.313)
            pts.append(
                head
                + V(
                    (
                        s * r * sin(u) * sin(b) - 0.011,
                        0.009
                        - 0.129 * sin(u) * cos(b)
                        + 0.013 * sin(11 * t + 0.219 * j),
                        0.126 * cos(u) + 0.008 * cos(t * 17 + j * 0.457),
                    )
                )
            )
        lock(
            pts,
            0.009,
            lambda t: mix("Head", f"Lock.{s}", 0.437 * ease((t - 0.541) * 2.173)),
            j % 6 == 1,
            14,
        )
    for j in range(31):
        q = head + V((rand(-0.047, 0.047), rand(-0.059, 0.061), 0.097))
        h = rand(0.013, 0.046)
        d = rand(0.021, 0.061)
        arc(
            [
                q,
                q + h * Z + 0.021 * X * s,
                q + d * s * X + 0.031 * Z + 0.012 * Y,
                q + 1.39 * d * s * X - 0.017 * Z + 0.039 * Y,
            ],
            lambda t: 0.0091 * (1 - 0.986 * t),
            H,
            rng.choice([cloud, hemp, ash, hair]),
            16,
            5,
        )
    for j in range(12):
        start = head + V((-0.021, -0.026, 0.114))
        arc(
            [
                start,
                start + 0.041 * s * X + 0.017 * Z + 0.046 * F,
                head + 0.087 * s * X + 0.059 * Z + 0.079 * F,
                head + 0.106 * s * X + 0.078 * Z + 0.047 * F,
                head + 0.121 * s * X + 0.031 * Z + 0.032 * F,
            ],
            lambda t: 0.0023 * (1 - 0.986 * t),
            group(f"Lock.{s}"),
            rng.choice([cloud, hair, ash]),
            21,
            5,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.154, 0.125, 0.784),
            (0.151, 0.118, 0.914),
            (0.132, 0.113, 1.024),
            (0.148, 0.124, 1.113),
            (0.143, 0.124, 1.206),
            (0.171, 0.102, 1.273),
            (0.157, 0.097, 1.352),
            (0.066, 0.066, 1.393),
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
        uv(238 + 11 * sin(tau * v), 349 - 144 * u),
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
        [0.083, 0.091, 0.081, 0.084, 0.076, 0.064, 0.052, 0.041, 0.033],
        lambda t, v: uv(227 + 22 * sin(tau * v), 492 + 133 * t),
    )
    oval(b + 0.061 * F - 0.044 * Z, 0.056 * X, 0.137 * Y, 0.044 * Z, boot, shoe, 17, 11)
    oval(b + 0.057 * F - 0.078 * Z, 0.061 * X, 0.143 * Y, 0.011 * Z, dark, shoe, 21, 12)
    post(b - 0.031 * Z, b.lerp(k, 0.667), 0.058, shin, boot, 17, 0.082)
    for j in range(5):
        q = b.lerp(k, 0.081 + 0.053 * j)
        ring(q, 0.061 * X, 0.063 * Y + 0.019 * Z, 0.009, shin, boot, 18)
    for j in range(2):
        tube(
            lambda t: leg(0.519 + 0.047 * j + 0.026 * sin(12 * t), t),
            0.013,
            lw(0.569),
            straw,
            29,
            5,
        )
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.072, 0.083, 0.076, 0.074, 0.091, 0.083, 0.086, 0.061, 0.041],
        lambda t, v: uv(153 + 11 * cos(tau * v), 217 + 89 * t),
    )
    oval(
        a - 0.006 * s * X,
        0.086 * X,
        0.091 * Y,
        0.091 * Z,
        panel,
        group(f"Arm.{s}"),
        23,
        12,
        uv(208, 172),
    )
    for j in range(5):
        tube(
            lambda v: arm(0.649 + 0.036 * j + 0.029 * cos(tau * v), v),
            0.012,
            aw(0.736),
            twill if j < 4 else linen,
            29,
            5,
        )

    def coat(t, v):
        r = (
            0.179
            + 0.112 * t
            + 0.009 * cos(v * 47 + 8 * t)
            + 0.012 * cos(v * 29 - 3 * t)
        )
        a = s * (0.117 + 3.136 * v + 0.071 * t)
        p = V(
            (
                r * sin(a),
                -0.019 - 0.843 * r * cos(a) + 0.056 * t,
                0.981
                - t * (0.443 + 0.073 * v)
                + 0.021 * t * sin(23 * v)
                + 0.008 * t * cos(69 * v),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(t * 1.583)),
            uv(213 + 28 * v, 371 + 159 * t),
        )

    grid(33, 52, coat, panel, s > 0)
    tube(lambda t: coat(t, 0)[0], 0.005, lambda t: coat(t, 0)[1], twill, 29)
    for j in range(28):
        p, w, _ = coat(1, j / 28)
        arc(
            [p, p - 0.013 * Y - 0.016 * Z, p - 0.032 * Z + 0.009 * X],
            0.0013,
            w,
            twill,
            5,
            4,
        )
    for j in range(4):
        p = V((s * (0.092 + 0.015 * j), -0.131 - 0.007 * j, 1.213 - 0.163 * j))
        w = torso if j < 2 else group(f"Tail.{s}")
        block(p, 0.066 * X, 0.047 * Y, 0.062 * Z, w, twill)
        if (j, s) in [(1, -1), (3, 1)]:
            block(p + 0.053 * Z, 0.057 * X, 0.033 * Y, 0.014 * Z, w, dark)
        else:
            block(
                p + 0.046 * F + 0.039 * Z,
                0.071 * X,
                0.012 * Y,
                0.031 * Z,
                w,
                boot if j % 2 == 0 else twill,
            )
            block(p + 0.063 * F, 0.014 * X, 0.006 * Y, 0.039 * Z, w, leather)
            bead(p + 0.069 * F + 0.009 * Z, 0.008, w, frame)
    tube(
        lambda t: jerkin(0.436 + 0.537 * t, s * (0.213 + 0.654 * t), 0.013),
        0.011,
        torso,
        twill,
        23,
    )
for j in range(5):
    p = V((0, -0.186, 1.221 - 0.097 * j))
    w = torso if j < 3 else waist
    post(p - 0.041 * X, p + 0.041 * X, 0.004, w, frame, 7)
    for s in sides:
        ring(p + 0.041 * s * X, 0.011 * X, 0.014 * Z, 0.003, w, frame, 13)
        bead(p + 0.031 * s * X, 0.005, w, frame)
for j in range(6):
    p = head - (0.123 + j * 0.011) * Z
    ring(
        p,
        (0.107 + j * 0.009) * X,
        (0.111 + j * 0.006) * Y + 0.047 * Z - 0.019 * X,
        0.016,
        torso,
        blue,
        35,
    )
for s in sides:
    w = group("Scarf" if s < 0 else "Flap")

    def flap(t, v):
        p = V(
            (
                0.061 + 0.093 * v + 0.013 * cos(t * 9),
                s * (0.114 + 0.079 * t + 0.017 * sin(12 * v)) - 0.021,
                1.392 - 0.426 * t - 0.013 * t * cos(24 * v),
            )
        )
        return p, w, uv(269 + 14 * v, 152 + 146 * t)

    grid(31, 21, flap, panel, s < 0)
    for i in range(16):
        p = flap(1, i / 16)[0]
        arc(
            [p, p - 0.014 * Z, p - rand(0.021, 0.069) * Z + 0.014 * X],
            0.0014,
            w,
            blue,
            8,
            4,
        )


# One white mouse on his palm and two dormice half-hidden in pockets.
# Only the white mouse has a separate sniff and counterbalancing tail.
def mouse(p, w, m, watch=False):
    oval(p + 0.019 * Z + 0.014 * X, 0.041 * X, 0.023 * Y, 0.025 * Z, m, w, 17, 11)
    nose = group("Nose") if watch else w
    q = p + 0.048 * Z - 0.021 * X
    oval(q, 0.029 * X - 0.014 * Z, 0.018 * Y, 0.019 * Z, m, nose, 16, 11)
    bead(q - 0.029 * X + 0.013 * Z, 0.004, nose, pink)
    for s in sides:
        oval(
            q + s * 0.019 * Y + 0.012 * Z + 0.007 * X,
            0.013 * X,
            0.004 * Y,
            0.012 * Z,
            m,
            nose,
            14,
            9,
        )
        oval(
            q + s * 0.022 * Y + 0.012 * Z + 0.007 * X,
            0.009 * X,
            0.002 * Y,
            0.008 * Z,
            pink,
            nose,
            11,
            7,
        )
        bead(q + s * 0.015 * Y - 0.011 * X + 0.006 * Z, 0.004, nose, tear)
        bead(q + s * 0.019 * Y - 0.011 * X + 0.007 * Z, 0.0012, nose, pearl)
        for i in range(5):
            v = q - 0.021 * X + s * 0.009 * Y + 0.009 * Z
            arc(
                [
                    v,
                    v + 0.021 * s * Y - 0.012 * X,
                    v + s * 0.047 * Y + 0.006 * (i - 2) * Z - 0.021 * X,
                ],
                0.00041,
                nose,
                cream,
                6,
                4,
            )
        arc(
            [
                p + 0.017 * s * Y + 0.019 * Z,
                p + 0.014 * s * Y - 0.021 * X,
                p + 0.017 * s * Y - 0.036 * X,
            ],
            0.0032,
            w,
            pink,
            7,
            4,
        )
    if watch:
        arc(
            [
                p + 0.044 * X + 0.019 * Z,
                p + 0.086 * X + 0.024 * Z,
                p + 0.119 * X - 0.013 * Z,
                p + 0.126 * X - 0.049 * Z,
                p + 0.156 * X - 0.069 * Z,
            ],
            lambda t: 0.0032 * (1 - 0.86 * t),
            group("Train"),
            pink,
            28,
            5,
        )


mouse(cup + 0.017 * Z, group("Mouse"), cream, True)
mouse(V((-0.104, -0.179, 1.121)), torso, hemp)
mouse(V((0.141, -0.189, 0.793)), group("Tail.1"), ash)
w = group("Staff")
q = grip + 0.013 * F + 0.013 * Z
post(q - 1.139 * Z, q + 0.081 * Z, 0.015, w, wood, 15, 0.019)
for j in range(3):
    tube(
        lambda t: q
        + (0.046 - t * 1.179) * Z
        + 0.019 * (X * sin(47 * t + 2.11 * j) + Y * cos(47 * t + 2.11 * j)),
        0.003,
        w,
        leather,
        89,
    )
post(q - 1.169 * Z, q - 1.106 * Z, 0.022, w, frame, 16)
post(q + 0.071 * Z, q + 0.117 * Z, 0.026, w, frame, 17)
oval(q + 0.151 * Z, 0.059 * X, 0.059 * Y, 0.059 * Z, frame, w, 21, 14)
ring(q + 0.221 * Z, 0.026 * X, 0.019 * Z, 0.006, w, frame, 19)


for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q, 0.041 * X, 0.041 * Y, 0.038 * Z, skin, group(f"Forearm.{s}"), 14, 9)
    if s < 0:
        oval(q - 0.053 * Z, 0.041 * X, 0.033 * Y, 0.058 * Z, skin, w, 17, 11)
    else:
        oval(q + 0.043 * F, 0.042 * X, 0.067 * Y, 0.019 * Z, skin, w, 17, 9)
    for j in range(4):
        p = (
            q - 0.029 * X + 0.026 * F - (0.029 + 0.019 * j) * Z
            if s < 0
            else q + (0.019 * j - 0.027) * X + 0.079 * F
        )
        m = p + 0.043 * F
        n = m + 0.031 * F
        sign = group(f"Sign.{s}.{j}")
        tip = group(f"Tip.{s}.{j}")
        arc(
            [p, p + 0.021 * F + 0.009 * (-X if s < 0 else -Z), m],
            0.0107,
            sign,
            skin,
            8,
            7,
        )
        arc(
            [m, m + 0.014 * F + 0.004 * (-X if s < 0 else -Z), n],
            lambda t: 0.01 - 0.0021 * t,
            tip,
            skin,
            9,
            7,
        )
        bead(m, 0.0109, tip, skin)
        bead(n, 0.009, tip, skin)
        oval(
            n - 0.007 * F + 0.008 * (-X if s < 0 else -Z),
            0.0017 * X if s < 0 else 0.005 * X,
            0.006 * F,
            0.005 * Z if s < 0 else 0.0017 * Z,
            nail,
            tip,
            9,
            5,
        )
    p = q + 0.034 * X - 0.021 * Z if s < 0 else q - 0.034 * X + 0.028 * F
    thumb = group(f"Thumb.{s}")
    pts = (
        [
            p,
            p + 0.032 * F - 0.016 * Z,
            p + 0.061 * F - 0.026 * Z,
            p + 0.074 * F - 0.037 * Z - 0.017 * X,
        ]
        if s < 0
        else [p, p + 0.033 * F - 0.018 * X, p + 0.067 * F - 0.019 * X + 0.013 * Z]
    )
    arc(pts, lambda t: 0.014 - 0.004 * t, thumb, skin, 16, 8)
    bead(pts[-1], 0.0107, thumb, skin)
    oval(pts[-1] + 0.007 * Z, 0.005 * X, 0.007 * Y, 0.003 * Z, nail, thumb, 9, 5)
    w = group(f"Cuff.{s}")
    axis = (arms[s][1] - q).normalized()
    u = axis.cross(X).normalized()
    for j in range(2):
        ring(
            q + (0.016 + j * 0.011) * axis,
            0.053 * u,
            0.053 * axis.cross(u),
            0.009,
            w,
            linen,
            19,
        )


painting.scale(456, 684)
painting.pack()
mesh.finish("Taro Glen • Mouse keeper")


counts = dict(Idle=152, Move=41, Attack=101, Hit=33, Victory=183, Yield=107)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 101, b / 101, c / 101, d / 101)

    step = float(name == "Move")
    turn = mark(0, 11, 14, 27)
    raisehand = mark(9, 21, 27, 36)
    lift = mark(17, 34, 41, 54)
    drive = mark(39, 53, 57, 74)
    swing = mark(42, 54, 59, 79)
    draw = mark(58, 74, 83, 100)
    hit = beat("Hit", 0, 0.187, 0.223, 0.566)
    shake = beat("Hit", 0.126, 0.389, 0.566, 0.932)
    test = beat("Victory", 0.093, 0.291, 0.766, 0.927)
    sniff = beat("Victory", 0.153, 0.361, 0.396, 0.571)
    reject = beat("Victory", 0.354, 0.537, 0.587, 0.737)
    agree = beat("Victory", 0.566, 0.776, 0.856, 0.993)
    bow = beat("Yield", 0.017, 0.719)
    wait = beat("Yield", 0.364, 0.949)
    w = sin(p)
    offset = V(
        (
            0.026 * w
            + 0.047 * step * cos(p)
            + 0.059 * turn
            - 0.097 * lift
            + 0.104 * drive
            - 0.091 * hit
            + 0.079 * reject,
            -0.019 * w
            + 0.083 * lift
            - 0.316 * drive
            - 0.092 * draw
            + 0.104 * hit
            + 0.099 * bow,
            -0.024
            - 0.014 * w
            - 0.071 * step
            - 0.034 * step * cos(2 * p)
            - 0.027 * lift
            - 0.061 * drive
            - 0.089 * hit
            - 0.119 * bow
            - 0.052 * agree,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.201 * cos(phase) * F + 0.073 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.291 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.077 - 0.051 * w - 0.206 * step - 0.107 * drive - 0.121 * bow))
    body = Q(
        Z,
        0.073 * w
        + 0.157 * step * sin(p)
        - 0.344 * turn
        - 0.297 * raisehand
        - 0.324 * lift
        + 0.617 * drive
        - 0.069 * draw
        - 0.216 * hit
        + -0.163 * test
        + 0.229 * reject,
    ) @ Q(
        X,
        0.041
        + 0.027 * w
        + 0.084 * step
        + 0.043 * turn
        - 0.089 * lift
        + 0.221 * drive
        - 0.216 * hit
        + 0.213 * shake
        - 0.187 * test
        + 0.151 * agree
        + 0.307 * bow,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.349
            + 0.227 * cos(p)
            + 0.373 * turn
            + 0.247 * raisehand
            + 0.311 * lift
            - 0.671 * drive
            + 0.167 * draw
            + 0.471 * hit
            + 0.172 * test
            - 0.363 * sniff
            - 0.234 * agree,
        )
        @ Q(
            X,
            0.179
            + 0.061 * sin(2 * p)
            + 0.179 * turn
            + 0.144 * raisehand
            - 0.142 * drive
            - 0.271 * hit
            + 0.207 * shake
            - 0.226 * sniff
            + 0.147 * reject
            + 0.369 * agree
            + 0.233 * wait,
        )
        @ Q(Y, 0.084 + 0.033 * cos(p) + 0.161 * turn - 0.091 * reject + 0.246 * hit),
    )
    key(
        "Scarf",
        Q(
            X,
            -0.081
            + 0.084 * w
            + 0.183 * turn
            - 0.171 * lift
            + 0.214 * drive
            + 0.198 * shake
            + 0.211 * agree
            + 0.248 * wait,
        ),
    )
    key(
        "Flap",
        Q(
            Y,
            0.113 * sin(3 * p)
            + 0.143 * turn
            - 0.191 * lift
            + 0.381 * drive
            - 0.141 * draw
            + 0.323 * hit
            - 0.268 * sniff
            + 0.189 * reject,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.081 * sin(2 * p + s))
            @ Q(
                X,
                0.067 * cos(p + s)
                + 0.183 * turn
                - 0.121 * drive
                - 0.191 * hit
                + 0.117 * reject,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.035
                    + 0.031 * sin(p + s)
                    + 0.077 * step
                    + 0.186 * drive
                    + 0.091 * bow
                ),
            )
            @ Q(X, 0.073 * cos(p + s) + 0.151 * step + 0.212 * drive + 0.153 * bow),
        )
        start = chest + body @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.017 * w
                    - 0.107 * turn
                    + 0.173 * raisehand
                    + 0.029 * lift
                    + 0.181 * drive
                    + 0.037 * draw
                    - 0.111 * hit
                    + 0.063 * test
                    - 0.226 * sniff
                    - 0.149 * reject
                    - 0.073 * bow,
                    -0.113
                    + 0.051 * step * cos(p)
                    - 0.049 * turn
                    + 0.043 * raisehand
                    + 0.121 * drive
                    - 0.088 * draw
                    - 0.132 * hit
                    - 0.104 * test
                    - 0.017 * sniff
                    - 0.227 * reject
                    - 0.131 * bow,
                    0.027
                    + 0.021 * w
                    + 0.047 * turn
                    + 0.087 * raisehand
                    + 0.041 * lift
                    - 0.104 * drive
                    + 0.037 * draw
                    + 0.066 * hit
                    + 0.039 * test
                    + 0.038 * sniff
                    + 0.047 * reject
                    - 0.124 * agree
                    - 0.214 * bow,
                )
            )
            rot = Q(
                Z,
                0.127
                + 0.078 * w
                + 0.291 * turn
                + 0.331 * raisehand
                - 0.097 * drive
                + 0.214 * hit
                - 0.329 * reject,
            )
        else:
            move = V(
                (
                    0.031 * w
                    + 0.143 * turn
                    + 0.061 * raisehand
                    - 0.079 * lift
                    + 0.163 * drive
                    - 0.162 * draw
                    + 0.126 * hit
                    - 0.086 * test
                    + 0.316 * sniff
                    - 0.147 * agree
                    + 0.084 * bow,
                    -0.087
                    - 0.071 * step * cos(p)
                    - 0.092 * turn
                    - 0.118 * raisehand
                    + 0.033 * lift
                    - 0.496 * drive
                    - 0.147 * draw
                    - 0.141 * hit
                    - 0.112 * test
                    - 0.094 * sniff
                    - 0.186 * agree
                    - 0.147 * bow,
                    0.048
                    + 0.028 * w
                    + 0.053 * turn
                    + 0.137 * raisehand
                    + 0.282 * lift
                    - 0.081 * drive
                    + 0.198 * draw
                    + 0.127 * hit
                    + 0.014 * test
                    - 0.036 * sniff
                    + 0.111 * agree
                    + 0.131 * bow,
                )
            )
            rot = (
                Q(
                    Z,
                    0.061 * w
                    - 0.224 * turn
                    - 0.349 * lift
                    + 0.164 * drive
                    - 0.194 * draw
                    - 0.247 * hit
                    + 0.136 * test,
                )
                @ Q(
                    X,
                    -0.123
                    + 0.046 * w
                    - 0.092 * turn
                    - 0.314 * raisehand
                    + 0.216 * lift
                    - 1.371 * swing
                    - 0.251 * draw
                    - 0.487 * hit
                    - 0.039 * test
                    - 0.149 * reject
                    - 0.376 * bow,
                )
                @ Q(
                    Y,
                    0.056 * w
                    + 0.093 * sniff
                    - 0.264 * lift
                    - 0.081 * drive
                    + 0.292 * draw,
                )
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.641 * X + 0.087 * Y - 0.471 * Z
        )
        key(f"Arm.{s}", body.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            grip = (
                0.716
                + 0.021 * cos(p + i)
                + 0.022 * i
                + 0.119 * turn
                + 0.107 * lift
                + 0.136 * drive
                + 0.091 * hit
                - 0.112 * test
                + 0.127 * sniff
                + 0.051 * reject
            )
            key(
                f"Sign.{s}.{i}",
                (
                    Q(Z, grip)
                    if s < 0
                    else Q(X, -0.067 - 0.054 * turn - 0.107 * drive - 0.114 * hit)
                ),
            )
            key(
                f"Tip.{s}.{i}",
                (
                    Q(Z, 1.584 * grip)
                    if s < 0
                    else Q(X, -0.107 - 0.063 * turn - 0.113 * drive - 0.074 * hit)
                ),
            )
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * drive - 0.093 * test + 0.157 * agree)),
        )
    key("Staff", Q())
    key(
        "Mouse",
        Q(
            Z,
            0.121 * w
            + 0.381 * turn
            - 0.174 * raisehand
            + 0.349 * sniff
            - 0.441 * reject
            + 0.171 * agree,
        ),
    )
    key(
        "Nose",
        Q(
            Y,
            0.091
            + 0.087 * sin(9 * p)
            + 0.294 * turn
            - 0.231 * raisehand
            - 0.318 * hit
            + 0.467 * sniff
            - 0.244 * reject
            + 0.124 * wait,
        ),
    )
    key(
        "Train",
        Q(X, 0.137 * cos(3 * p) + 0.231 * turn - 0.516 * drive + 0.254 * reject)
        @ Q(Y, 0.094 * sin(4 * p) - 0.361 * drive - 0.119 * sniff),
    )


bake(rig, tuple(counts.values()), pose)
