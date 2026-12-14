"""Gwen Skerry • Counter of souls aboard. Blender 4.3 -- model.glb."""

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
    "Gwen Skerry", bpy.data.armatures.new("Gloamharbor")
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
rng = random.Random(28812)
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
    elbow = V((s * 0.427, -0.127, 1.453))
    wrist = V((-0.408, -0.148, 1.075)) if s < 0 else V((0.532, -0.186, 1.797))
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
        if s > 0:
            q = p + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * j) * Z
            m = q + 0.052 * F
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(
            f"Tip.{s}.{j}",
            m,
            m - 0.039 * Z if s < 0 else m + 0.044 * F,
            f"Sign.{s}.{j}",
        )
    q = p - 0.044 * s * X - 0.042 * Z if s < 0 else p - 0.039 * s * X - 0.025 * Z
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


counter = arms[-1][2] + V((0.034, 0.027, -0.141))
joint("Pearl", counter, counter + 0.031 * Z, "Root")
abacus = root + 0.277 * F + 0.032 * X + 0.065 * Z
joint("Frame", abacus, abacus - 0.379 * Z, "Root")
for i in range(4):
    p = abacus - (0.077 + 0.074 * i) * Z + (1 if i % 2 == 0 else -1) * 0.078 * X
    joint(f"Row.{i}", p, p - 0.064 * Z, "Frame")
for s in sides:
    p = root + 0.224 * s * X - 0.069 * Y
    joint(f"Strings.{s}", p, p - 0.183 * Z, "Root")
grip = arms[1][2] + 0.043 * F - 0.092 * Z
end = grip - 0.739 * Z
joint("Rigging", grip, grip - 0.078 * Z, "Hand.1")
joint("Tackle", end, end - 0.093 * Z, "Rigging")


mesh.sculpt()
panel = mesh.front = paint(
    "Pilot twill",
    Path(__file__).resolve().parents[3]
    / "site/factions/drowned_pilots/gwen_skerry.png",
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


skin = finish("Hands", (0.152, 0.061, 0.031))
blush = finish("Warm ochre", (0.098, 0.031, 0.017))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.018, 0.009, 0.006))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000544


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


# Adapt the Reed Sisters face loft to the pilot’s raised cheekbones and uneven smile.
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
    return f + 8 * g(x - 91, z + 139, 8, 9)


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Gwen. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.304, 0.167, 0.094]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 280 + 0.051 * x - 0.021 * z
py = 67 - 0.054 * z - 0.031 * x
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
im = bpy.data.images.new("Gwen • weathered cheeks", width=W, height=D)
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
                        (0.096 + tint, 0.043 + tint, 0.022 + tint)
                        if r <= 16
                        else (0.462, 0.353, 0.241)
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
    x = 174 * (u - 0.5)
    z = (
        -160
        + 22.6 * abs(2 * u - 1) ** 2
        + 27.1 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((7 if k else -8) * sin(pi * u) * (1 - v))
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
rgba[:, :, :3] = np.array([0.317, 0.163, 0.098]) + grad * np.array(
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
ash = finish("Smoked wool", (0.021, 0.012, 0.009))
hemp = finish("Waxed cotton", (0.041, 0.027, 0.019))
cloud = finish("Silver wave", (0.066, 0.057, 0.052))
shadow = finish("Natural umber", (0.009, 0.006, 0.005))
sleet = finish("Silvered roots", (0.023, 0.021, 0.019))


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


frame = finish("Verdigris", (0.119, 0.182, 0.159), 0.678, 0.527)
lens = finish("Shore brass", (0.411, 0.227, 0.123), 0.761, 0.294)
glass = finish("Moon shell", (0.833, 0.794, 0.726), 0.093, 0.219, 0.204)
nail = finish("Salt nails", (0.266, 0.154, 0.123), 0.119, 0.411)
wine = finish("Sounding cord", (0.188, 0.052, 0.032), 0.193, 0.742)
boot = finish("Oiled calf", (0.052, 0.024, 0.018), 0.327, 0.484)
old = finish("Old ivory", (0.384, 0.279, 0.211), 0.038, 0.603)
for j in range(7):
    u = 0.303 + j * 0.059
    p = mouth(u, 0, 1)
    q = mouth(u, 0, 0)
    block(
        p.lerp(q, 0.359) + -0.0003 * F,
        0.00269 * X,
        0.00057 * Y,
        0.289 * (p - q),
        H,
        old,
    )
for s in sides:
    q = head + V((s * 0.094, -0.017, -0.033))
    oval(q, 0.021 * X, 0.026 * Y, 0.034 * Z, skin, H, 14, 9)
    oval(q + 0.016 * s * X, 0.009 * X, 0.018 * Y, 0.021 * Z, blush, H, 11, 7)
    ring(q + 0.016 * s * X - 0.036 * Z, 0.011 * X, 0.018 * Z, 0.002, H, lens, 14, 5)
    bead(q + 0.016 * s * X - 0.055 * Z, 0.006, H, glass)
# Tightly coiled wet hair winds away from the forehead except for one
# loose lock that bobs under the knotted part.
for s in sides:
    for i in range(54):
        a = 0.881 + 0.131 * (i % 18)
        e = 0.116 + 0.397 * (i // 18)
        u = V((s * sin(a), -cos(a), 0))
        ax = Z.cross(u)
        pts = []
        for j in range(24):
            t = j / 23
            k = e + t * (0.961 + 0.381 * (i // 18))
            q = (
                head
                + 0.011 * Y
                + 0.184 * cos(k) * Z
                + (0.139 + 0.009 * cos(i)) * sin(k) * u
            )
            h = 22 * t + i
            pts.append(
                q + 0.016 * (cos(h) * ax + sin(h) * u) + 0.014 * cos(h * 0.7) * Z
            )
        arc(
            pts,
            lambda t: 0.0091 - 0.007 * t**4,
            lambda t: mix("Head", f"Lock.{s}", 0.499 * ease(t)),
            rng.choice([sable, hair, shadow, ash]),
            23,
            5,
        )
    for j in range(11):
        v = j / 10
        pts = [
            head + V((s * 0.017, -0.062 + 0.091 * v, 0.163)),
            head + V((s * 0.062, -0.103 + 0.071 * v, 0.137 + 0.023 * v)),
            head + V((s * 0.104, -0.081 + 0.081 * v, 0.073)),
            head + V((s * 0.124, -0.058 + 0.103 * v, 0.039)),
            head + V((s * 0.139, -0.073 + 0.1 * v, 0.017)),
            head + V((s * 0.118, -0.064 + 0.126 * v, -0.027)),
        ]
        lock(pts, 0.006, lambda t: mix("Head", f"Lock.{s}", 0.91 * t), j % 3 == 0, 11)
pts = []
for i in range(33):
    t = i / 32
    pts.append(
        head
        + V(
            (
                -0.027 + 0.013 * sin(17 * t),
                -0.083 - 0.052 * t + 0.008 * cos(17 * t),
                0.151 - 0.119 * t + 0.003 * cos(13 * t),
            )
        )
    )
arc(pts, lambda t: 0.008 - 0.006 * t, H, hair, 33, 5)
for j in range(8):
    p = head + V((-0.047 + 0.013 * j, 0.014, 0.151))
    arc(
        [
            p
            + 0.028 * X * cos(t * 0.73 + j)
            + 0.053 * Y * sin(t * 0.41)
            + 0.019 * Z * sin(t * 0.73 + j)
            for t in range(17)
        ],
        lambda t: 0.008 - 0.003 * t,
        H,
        hair,
        22,
        5,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.247, 0.181, 0.904),
            (0.241, 0.186, 1.087),
            (0.196, 0.152, 1.279),
            (0.202, 0.163, 1.411),
            (0.221, 0.173, 1.519),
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
        uv(245 + 21 * sin(v * tau), 263 - 63 * u),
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
for s in sides:
    # Tall, worn travelling boots, with separately weighted heel and sole.
    a, k, b = legs[s]
    shoe = group(f"Foot.{s}")
    shin = group(f"Shin.{s}")
    leg, lw = limb(
        a,
        k,
        b,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.112, 0.121, 0.114, 0.106, 0.078, 0.068, 0.059, 0.046, 0.042],
        lambda t, v: uv(263 + 26 * sin(v * tau), 512 + 136 * t),
    )
    oval(b + 0.067 * F - 0.056 * Z, 0.076 * X, 0.167 * Y, 0.054 * Z, boot, shoe, 21, 11)
    oval(b + 0.061 * F - 0.098 * Z, 0.079 * X, 0.179 * Y, 0.013 * Z, tar, shoe, 21, 13)
    ring(b + 0.063 * F - 0.088 * Z, 0.076 * X, 0.176 * Y, 0.004, shoe, straw, 28)
    post(b, b.lerp(k, 0.812), 0.067, shin, boot, 23, 0.093)
    for j in range(6):
        q = b.lerp(k, 0.023 + 0.116 * j)
        ring(
            q,
            (0.071 + 0.004 * j) * X,
            (0.067 + 0.004 * j) * Y + 0.011 * cos(j) * Z,
            0.009,
            shin,
            boot,
            19,
            6,
        )
    ring(b.lerp(k, 0.786), 0.099 * X, 0.101 * Y, 0.031, shin, boot, 23)
    ring(b.lerp(k, 0.789), 0.131 * X, 0.132 * Y, 0.003, shin, lens, 24, 5)

    def tails(t, v):
        r = (
            0.274
            + 0.263 * t
            + 0.017 * sin(17 * v + 2 * t)
            + 0.011 * cos(34 * v - 3 * t)
        )
        a = s * (0.479 + 0.163 * t + v * (pi - 0.421 - 0.166 * t))
        x = r * sin(a)
        y = 0.214 * t - 0.827 * r * cos(a)
        z = 1.144 - t * (0.688 + 0.241 * v) + 0.055 * sin(25 * v) * t**6
        return (
            V((x, y, z)),
            mix("Root", f"Tail.{s}", ease(t * 1.9)),
            uv(183 + 46 * v - 64 * t, 367 + 211 * t),
        )

    grid(26, 39, tails, panel, s > 0)
    tube(lambda v: tails(0.977, v)[0], 0.008, tails(1, 0.37)[1], boot, 38)
    tube(lambda t: tails(t, 0.01)[0], 0.011, lambda t: tails(t, 0)[1], boot, 21)
    for j in range(7):
        p, w, _ = tails(0.133 + j * 0.102, 0.043)
        bead(p + 0.009 * F, 0.013, w, lens)
    for j in range(39):
        p, w, _ = tails(1, j / 39)
        arc(
            [p, p + 0.007 * F - rand(0.014, 0.041) * Z],
            rand(0.001, 0.003),
            w,
            ash,
            3,
            4,
        )
    # Rolled cuffs uncover the forearm, with tendon contours projecting
    # from the heel of each hand into the heavier mass below the elbow.
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.081, 0.091, 0.093, 0.087, 0.081, 0.073, 0.059, 0.048, 0.038],
        lambda t, v: uv(194 + 14 * sin(tau * v), 171 + 74 * t),
    )
    grid(
        21,
        28,
        lambda t, v: (
            arm(0.448 + 0.552 * t, v)
            + 0.004
            * (
                arm(0.448 + 0.552 * t, v) - path([a, k, b], 0.448 + 0.552 * t)
            ).normalized(),
            aw(0.448 + 0.552 * t),
            (t, v),
        ),
        skin,
    )
    for j in range(4):
        u = 0.389 + 0.043 * j
        tube(
            lambda v: arm(u + 0.017 * sin(v * tau), v),
            0.021,
            aw(u),
            linen if j % 3 else boot,
            24,
            7,
        )
    for j in range(5):
        v = j / 5
        tube(
            lambda t: arm(0.58 + 0.416 * t, v + 0.061 * t)
            + 0.003
            * (
                arm(0.58 + 0.416 * t, v + 0.061 * t) - path([a, k, b], 0.58 + 0.416 * t)
            ).normalized(),
            lambda t: 0.0061 * sin(pi * t),
            lambda t: aw(0.58 + 0.416 * t),
            skin,
            16,
            5,
        )

    # The double-breasted oilskin turns back at two oversized lapels.
    def lapel(t, v):
        a = s * (0.056 + 0.491 * t + 0.523 * v)
        u = 0.359 + 0.522 * t
        p = jerkin(u, a, 0.032 + 0.041 * v * t)
        return p + 0.052 * t * v * Z, jw(u), uv(224 + 23 * v, 225 - 69 * t)

    grid(21, 12, lapel, panel, s < 0)
    tube(lambda t: lapel(t, 1)[0], 0.008, lambda t: lapel(t, 1)[1], tar, 21)
    stitch(
        lambda t: lapel(t, 0.93)[0] + 0.008 * F,
        lambda t: lapel(t, 0.93)[1],
        straw,
        21,
        0.0016,
    )
    for j in range(3):
        for i in [0, 1]:
            p, w, _ = lapel(0.169 + 0.211 * j, 0.226 + 0.479 * i)
            bead(p, 0.019, w, lens)
            ring(p + 0.014 * F, 0.014 * X, 0.014 * Z, 0.003, w, frame, 11, 4)
for j in range(4):

    def scarf(v):
        a = v * tau
        return head + V(
            (
                (0.121 + 0.009 * j) * sin(a),
                -0.134 * cos(a),
                -0.173 - 0.021 * j + 0.039 * sin(2 * a + j * 0.4),
            )
        )

    tube(scarf, 0.027, torso, straw, 29)
    tube(lambda v: scarf(v) + 0.024 * F, 0.003, torso, lens, 29, 4)
for i in range(3):
    p = root + (0.036 + 0.031 * i) * Z
    ring(p, 0.282 * X, 0.233 * Y, 0.023, waist, boot, 34)
    ring(p, 0.301 * X, 0.256 * Y, 0.005, waist, lens, 34, 5)
for j in range(3):

    def strap(v):
        a = v * tau
        return jerkin(0.283 + 0.021 * cos(a) + 0.023 * j, a, 0.021)

    tube(strap, 0.024, waist, boot, 37, 7)
    tube(lambda v: strap(v) + 0.023 * F, 0.002, waist, lens, 31, 4)
p = jerkin(0.332, -0.039, 0.059)
ring(p, 0.061 * X, 0.036 * Z, 0.006, waist, lens, 19, 6)
post(p - 0.047 * X, p + 0.013 * X, 0.006, waist, frame)
for s in sides:
    a, k, b = arms[s]
    for j in range(5):
        p = a.lerp(k, 0.137 + 0.107 * j)
        d = (k - a).normalized()
        v = d.cross(Y).normalized()
        ring(
            p,
            (0.084 + 0.004 * j) * v,
            (0.096 + 0.004 * j) * Y,
            0.009,
            group(f"Arm.{s}"),
            tar if j % 2 else boot,
            22,
            5,
        )


# Four independent rods, four sliding counters on each. The seventeenth
# pearl has been lifted free for a child who can stay another night.
def rope(a, b, r, w, m, n=1):
    axis = (b - a).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)
    post(a, b, r * 0.949, w, m, 9)
    for j in range(3):

        def q(t):
            u = tau * (n * t + j / 3)
            return a.lerp(b, t) + 0.726 * r * (cos(u) * x + sin(u) * y)

        tube(q, 0.454 * r, w, straw if j else boot, n * 8, 4)


W = group("Frame")
for s in sides:
    p = abacus + 0.173 * s * X
    rope(p + 0.018 * Z, p - 0.403 * Z, 0.019, W, straw, 7)
    arc(
        [
            p,
            root + 0.167 * s * X + 0.214 * F + 0.106 * Z,
            root + 0.176 * s * X + 0.128 * F + 0.124 * Z,
        ],
        0.024,
        waist,
        boot,
    )
    for j in [0, 1]:
        q = p - 0.374 * j * Z
        for k in [-1, 0, 1]:
            ring(
                q + 0.009 * k * X,
                0.039 * F,
                0.047 * Z + 0.031 * k * X,
                0.007,
                W,
                straw,
                16,
                5,
            )
for j in [0, 1]:
    p = abacus - 0.374 * j * Z
    post(p - 0.198 * X, p + 0.198 * X, 0.019, W, boot)
    for k in range(5):
        a = k * tau * 0.2
        arc(
            [
                p - 0.195 * X + 0.021 * (Y * cos(a) + Z * sin(a)),
                p + 0.193 * X + 0.021 * (Y * cos(a) + Z * sin(a)),
            ],
            0.003,
            W,
            straw,
            11,
            4,
        )
for i in range(4):
    p = abacus - (0.077 + 0.074 * i) * Z
    rope(p - 0.173 * X, p + 0.173 * X, 0.007, W, straw, 4)
    for j in range(4):
        q = p + X * ((1 if i % 2 == 0 else -1) * 0.078 + (j - 1.5) * 0.042)
        oval(q, 0.021 * X, 0.022 * Y, 0.022 * Z, glass, group(f"Row.{i}"), 15, 9)
oval(counter, 0.024 * X, 0.024 * Y, 0.024 * Z, glass, group("Pearl"), 19, 12)
W = group("Rigging")
rope(grip + 0.464 * Z, end, 0.022, W, straw, 13)
for k in range(4):
    p = grip + (0.429 - 0.381 * k) * Z
    rope(p, p + 0.239 * X, 0.016, W, straw, 4)
    for j in [-1, 0, 1]:
        ring(p + 0.014 * j * Z, 0.037 * X, 0.036 * Y, 0.007, W, boot, 16)
    for i in range(5):
        q = p + 0.203 * X + 0.021 * (cos(i * 3) * Y + sin(i * 3) * Z)
        bead(q, 0.012, W, linen)
rope(grip + 0.481 * Z + 0.239 * X, end + 0.239 * X - 0.037 * Z, 0.018, W, boot, 12)
W = group("Tackle")
oval(end - 0.041 * Z, 0.079 * X, 0.049 * Y, 0.088 * Z, frame, W, 19, 12)
ring(end - 0.041 * Z, 0.078 * X, 0.089 * Z, 0.019, W, straw, 21)
post(end - 0.041 * Z + 0.057 * F, end - 0.041 * Z - 0.057 * F, 0.031, W, lens, 14)
for s in sides:
    # A small net bag at the hip carries the wet brass tally bell.
    p = root + 0.267 * s * X + 0.116 * F + 0.071 * Z
    w = group(f"Strings.{s}")
    q = p + 0.117 * s * X + 0.031 * F - 0.343 * Z
    rope(p, q, 0.013, w, boot, 6)
    ring(p, 0.037 * X, 0.042 * Z, 0.009, w, lens, 17)
    oval(p - 0.136 * Z, 0.083 * X, 0.064 * Y, 0.122 * Z, boot, w, 14, 9)
    for i in range(7):
        a = i * tau / 7
        for j in sides:
            tube(
                lambda t: p
                - 0.043 * Z
                - 0.187 * t * Z
                + (0.077 + 0.031 * sin(t * pi))
                * (sin(a + 2 * t * j) * X + cos(a + 2 * t * j) * Y),
                0.004,
                w,
                straw,
                12,
                4,
            )
    ring(q, 0.021 * X, 0.023 * Z, 0.006, w, lens, 16)
    post(q - 0.027 * Z, q - 0.119 * Z, 0.022, w, lens, 18, 0.051)
    ring(q - 0.113 * Z, 0.051 * X, 0.051 * Y, 0.006, w, boot, 19)
    bead(q - 0.128 * Z, 0.013, w, frame)


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    if s < 0:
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
                n + 0.006 * Z + 0.007 * F,
                0.006 * X,
                0.0021 * Y,
                0.009 * Z,
                nail,
                tip,
                9,
                5,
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
    else:
        oval(q - 0.063 * Z, 0.059 * X, 0.038 * Y, 0.068 * Z, skin, w, 17, 11)
        oval(q, 0.058 * X, 0.056 * Y, 0.058 * Z, skin, group(f"Forearm.{s}"), 15, 9)
        for i in range(4):
            p = q + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * i) * Z
            m = p + 0.052 * F
            n = m + 0.044 * F
            sign = group(f"Sign.{s}.{i}")
            tip = group(f"Tip.{s}.{i}")
            arc([p, p + 0.024 * F + 0.014 * s * X, m], 0.0134, sign, skin, 9, 7)
            arc(
                [m, m + 0.021 * F + 0.009 * s * X, n],
                lambda t: 0.0131 - 0.0024 * t,
                tip,
                skin,
                9,
                7,
            )
            bead(m, 0.014, tip, skin)
            bead(n, 0.011, tip, skin)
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
            arc([p, q + 0.052 * s * X - 0.054 * Z, q], 0.014, w, skin)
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
            skin,
            14,
            8,
        )
    axis = (arms[s][1] - q).normalized()
    u = axis.cross(X).normalized()
    v = axis.cross(u)
    for j in range(4):
        p = q + (0.017 + 0.019 * j) * axis
        m = group(f"Cuff.{s}")
        ring(p, 0.061 * u, 0.062 * v, 0.011, m, frame if j % 2 else boot, 21, 6)
        if j == 3:
            for i in range(13):
                a = tau * i / 13
                bead(
                    p + 0.074 * (cos(a) * u + sin(a) * v),
                    0.011,
                    m,
                    lens if i % 4 else glass,
                )


painting.scale(456, 684)
painting.pack()
mesh.finish("Gwen Skerry • Counter of souls aboard")


counts = dict(Idle=158, Move=44, Attack=126, Hit=36, Victory=174, Yield=108)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 126, b / 126, c / 126, d / 126)

    step = float(name == "Move")
    salute = cue(1, 24, 28, 47)
    cast = cue(19, 46, 53, 74)
    tug = cue(49, 69, 74, 96)
    bob = cue(72, 89, 101, 123)
    hit = beat("Hit", 0, 0.194, 0.248, 0.689)
    recover = beat("Hit", 0.234, 0.512, 0.598, 0.947)
    pick = beat("Victory", 0.014, 0.139, 0.173, 0.32)
    lift = beat("Victory", 0.143, 0.359, 0.441, 0.619)
    castoff = beat("Victory", 0.431, 0.633, 0.718, 0.947)
    sink = beat("Yield", 0.047, 0.897)
    wash = beat("Yield", 0.361, 0.934)
    w = sin(p)
    offset = V(
        (
            0.032 * w
            + 0.031 * step * cos(p)
            - 0.124 * salute
            + 0.086 * cast
            - 0.118 * tug
            - 0.071 * hit,
            0.021 * w
            + 0.113 * cast
            - 0.397 * tug
            - 0.091 * bob
            + 0.144 * hit
            + 0.162 * sink,
            -0.021
            - 0.011 * w
            - 0.069 * step
            - 0.027 * step * cos(2 * p)
            - 0.119 * cast
            - 0.138 * tug
            - 0.064 * hit
            - 0.163 * sink,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.228 * cos(phase) * F + 0.122 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.139 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.033 + 0.027 * w - 0.148 * step - 0.221 * tug - 0.137 * sink))
    turn = Q(
        Z,
        0.084 * w
        + 0.147 * step * sin(p)
        - 0.231 * salute
        + 0.667 * cast
        - 0.547 * tug
        + 0.163 * bob
        + 0.347 * hit
        + 0.193 * pick
        - 0.328 * castoff,
    ) @ Q(
        X,
        0.037 * w
        + 0.036 * step
        - 0.179 * cast
        + 0.317 * tug
        - 0.223 * hit
        + 0.147 * recover
        + 0.143 * pick
        - 0.128 * lift
        + 0.414 * sink,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.137
            + 0.168 * cos(p)
            + 0.144 * salute
            - 0.731 * cast
            + 0.787 * tug
            - 0.236 * bob
            - 0.391 * hit
            - 0.247 * pick
            + 0.482 * lift
            - 0.417 * castoff,
        )
        @ Q(
            X,
            -0.028
            + 0.066 * sin(2 * p)
            + 0.307 * salute
            + 0.088 * cast
            - 0.078 * tug
            - 0.284 * hit
            + 0.121 * recover
            + 0.314 * pick
            - 0.279 * lift
            + 0.338 * castoff
            + 0.387 * wash,
        ),
    )
    hands = {}
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.063 * sin(2 * p + s))
            @ Q(
                X,
                0.096 * cos(p + s)
                + 0.169 * salute
                - 0.171 * tug
                - 0.141 * hit
                + 0.178 * lift,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.027
                    + 0.029 * sin(p + s)
                    + 0.068 * step
                    + 0.124 * tug
                    + 0.107 * sink
                ),
            )
            @ Q(
                X,
                0.041 * cos(p + s)
                + 0.203 * step
                + 0.168 * cast
                + 0.196 * tug
                + 0.164 * wash,
            ),
        )
        key(
            f"Strings.{s}",
            Q(
                X,
                0.056 * w
                + 0.189 * step * cos(p + s)
                - 0.226 * cast
                + 0.142 * tug
                - 0.177 * hit
                + 0.224 * castoff,
            )
            @ Q(
                Y,
                0.044 * cos(p)
                + 0.147 * salute
                + 0.179 * cast
                - 0.234 * tug
                + 0.236 * lift
                - 0.181 * castoff,
            ),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.023 * w
                    - 0.123 * salute
                    + 0.071 * cast
                    - 0.391 * tug
                    - 0.134 * bob
                    + 0.117 * hit
                    - 0.079 * lift
                    + 0.116 * castoff,
                    -0.068
                    - 0.082 * step * cos(p)
                    - 0.213 * salute
                    + 0.287 * cast
                    - 0.427 * tug
                    - 0.211 * bob
                    + 0.113 * hit
                    - 0.131 * lift,
                    -0.086
                    + 0.042 * w
                    + 0.137 * salute
                    + 0.127 * cast
                    - 0.277 * tug
                    - 0.374 * bob
                    - 0.117 * hit
                    + 0.089 * lift
                    - 0.149 * sink,
                )
            )
            rot = (
                Q(
                    Z,
                    0.041 * w
                    + 0.225 * salute
                    - 0.177 * cast
                    - 0.378 * tug
                    + 0.162 * bob,
                )
                @ Q(
                    X,
                    0.113
                    + 0.079 * w
                    - 0.171 * step
                    - 0.319 * salute
                    + 0.724 * cast
                    - 1.593 * tug
                    - 0.482 * bob
                    + 0.233 * hit
                    - 0.184 * lift
                    - 0.127 * sink,
                )
                @ Q(
                    Y,
                    -0.143 + 0.164 * salute - 0.279 * cast + 0.239 * tug + 0.157 * hit,
                )
            )
        else:
            move = V(
                (
                    -0.064
                    + 0.038 * w
                    + 0.291 * salute
                    + 0.197 * cast
                    - 0.199 * tug
                    + 0.113 * bob
                    + 0.142 * hit
                    + 0.381 * pick
                    + 0.296 * lift
                    - 0.146 * castoff,
                    -0.049
                    + 0.19 * step * cos(p)
                    - 0.234 * salute
                    - 0.311 * cast
                    + 0.141 * tug
                    - 0.197 * bob
                    + 0.114 * hit
                    - 0.286 * pick
                    - 0.273 * lift
                    - 0.23 * castoff,
                    0.003
                    + 0.031 * w
                    + 0.464 * salute
                    + 0.333 * cast
                    + 0.291 * tug
                    + 0.218 * bob
                    + 0.264 * hit
                    + 0.109 * pick
                    + 0.574 * lift
                    + 0.116 * castoff,
                )
            )
            rot = Q(
                Z,
                -0.044 * w
                - 0.412 * salute
                - 0.371 * cast
                + 0.147 * tug
                - 0.311 * lift
                - 0.342 * castoff,
            ) @ Q(
                X,
                -0.071
                + 0.062 * w
                - 1.823 * salute
                - 1.317 * cast
                + 0.097 * tug
                - 0.486 * bob
                - 0.453 * hit
                - 0.638 * pick
                - 1.894 * lift
                - 0.329 * castoff,
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.597 * X + 0.314 * Y - 0.348 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        hands[s] = target + rot @ (counter - b)
        for i in range(4):
            h = (
                (1.007 + 0.023 * i + 0.137 * tug + 0.036 * w)
                if s > 0
                else (
                    0.398
                    + 0.191 * i
                    + 0.048 * w
                    - 0.344 * castoff
                    + 0.117 * pick
                    + 0.069 * lift
                )
            )
            key(f"Sign.{s}.{i}", Q(X, h) if s < 0 else Q(Z, -0.726 * h))
            key(f"Tip.{s}.{i}", Q(X, 1.154 * h) if s < 0 else Q(Z, -1.346 * h))
        key(
            f"Thumb.{s}",
            (
                Q(Y, -0.133)
                if s > 0
                else Q(Y, -s * (0.541 + 0.089 * w + 0.244 * tug - 0.441 * castoff))
            ),
        )
    key("Rigging", Q())
    key(
        "Tackle",
        Q(
            X,
            0.113 * w
            + 0.237 * step
            - 0.417 * cast
            + 0.474 * tug
            - 0.537 * bob
            + 0.226 * hit
            - 0.218 * sink,
        ),
    )
    key(
        "Frame",
        Q(
            X,
            -0.081
            - 0.051 * w
            - 0.288 * step
            - 0.033 * tug
            - 0.269 * cast
            + 0.144 * hit
            - 0.184 * pick
            - 0.246 * castoff
            - 0.136 * sink,
        )
        @ Q(Y, 0.058 * cos(p) + 0.073 * hit - 0.107 * lift + 0.163 * castoff),
    )
    for i in range(4):
        count = beat(
            "Victory",
            0.114 + 0.093 * i,
            0.201 + 0.093 * i,
            0.64 + 0.053 * i,
            0.778 + 0.048 * i,
        )
        n = cue(15 + 3 * i, 24 + 3 * i, 81 + 3 * i, 99 + 3 * i)
        key(
            f"Row.{i}",
            Q(),
            (-1) ** (i + 1)
            * (0.154 * count + 0.153 * n + 0.038 * hit + 0.114 * sink)
            * X,
        )
    # The loose pearl has one owner until release. Its first impact on
    # the quay is followed by two much lower bounces and a short roll.
    h = hands[-1]
    if name == "Victory" and t > 0.583:
        u = min(1, (t - 0.583) / 0.106)
        r = max(0, min(1, (t - 0.689) / 0.183))
        f = V(
            (
                -0.86 - 0.197 * r,
                -0.492 - 0.174 * r,
                0.034 - offset.z + 0.133 * abs(sin(2 * pi * r)) * (1 - r),
            )
        )
        h = h.lerp(f, u * u) - 0.087 * sin(pi * u) * X
    key("Pearl", Q(Z, 0.164 * w + 2.133 * castoff), h - counter)


bake(rig, tuple(counts.values()), pose)
