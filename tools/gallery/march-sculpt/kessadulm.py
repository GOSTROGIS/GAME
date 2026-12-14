"""Kessa Dulm • Cellar landlord. Blender 4.3 -- model.glb."""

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
    "Kessa Dulm", bpy.data.armatures.new("Hearthmere Underways")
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
rng = random.Random(97237)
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
    shoulder = V((s * 0.267, 0, 1.656))
    elbow = V((s * 0.429, -0.069, 1.349))
    wrist = V((-0.564, -0.367, 1.538)) if s < 0 else V((0.279, -0.119, 1.711))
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


grip = arms[-1][2] - 0.077 * Z + 0.021 * Y
joint("Lantern", grip, grip - 0.283 * Z, "Hand.-1")
joint("Verse", grip - 0.309 * Z, grip - 0.456 * Z, "Lantern")
joint("Sash", V((0.232, -0.161, 1.142)), V((0.247, -0.293, 0.744)), "Root")
joint("Knot", head + 0.138 * F - 0.139 * Z, head + 0.163 * F - 0.243 * Z, "Head")
for i in range(8):
    a = i * pi / 4
    p = V((0.262 * sin(a), -0.232 * cos(a), 1.183))
    joint(f"Panel.{i}", p, p - 0.639 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Cellar damask",
    Path(__file__).resolve().parents[3] / "site/factions/root_choir/kessa_dulm.png",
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


skin = finish("Hands", (0.137, 0.059, 0.028))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.032, 0.023, 0.019))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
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
    (-270, 74, -132, 74),
    (-242, 136, -97, 112),
    (-207, 169, -71, 149),
    (-173, 162, -43, 175),
    (-121, 168, -16, 195),
    (-79, 181, -5, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the landlord’s square jaw and prominent brow.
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
    f = -24 * g(x - 113, z + 62, 56, 42) + 18 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 38 * g(x, z + 38, 27, 52)
        + 57 * g(x, z + 85, 35, 34)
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
    f += 4.017 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 4.023 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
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
pix[:, :, :3] = tone[:, :, None] * [0.321, 0.176, 0.107]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 302 + 0.036 * x - 0.009 * z
py = 87 - 0.029 * z - 0.006 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.198 * (albedo - pix[:, :, :3])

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


grid(91, 107, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.198 * Z, 0.068 * X, 0.074 * Y, 0.171 * Z, skin, torso, 26, 17)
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
                        (0.137 + tint, 0.062 + tint, 0.026 + tint)
                        if r <= 16
                        else (0.497, 0.418, 0.351)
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
        z = 39 + 6 * sin(i * pi / 23) + s * 11 + rand(-3, 3)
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
    x = 179 * (u - 0.5)
    z = (
        -160
        - 13.7 * abs(2 * u - 1) ** 2
        + 6.7 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((8 if k else -9) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((23 if k else -31) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.211, 0.091, 0.069]) + grad * np.array(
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
ash = finish("Smoked wool", (0.047, 0.037, 0.034))
hemp = finish("Waxed cotton", (0.081, 0.075, 0.069))
cloud = finish("Silver wave", (0.229, 0.232, 0.234))
shadow = finish("Natural umber", (0.011, 0.007, 0.005))
sleet = finish("Silvered roots", (0.148, 0.153, 0.158))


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


frame = finish("Old penny", (0.312, 0.146, 0.057), 0.811, 0.344)
lens = finish("Dulm brass", (0.547, 0.323, 0.147), 0.817, 0.352)
glass = finish("Orchard light", (0.039, 0.226, 0.196), 0.124, 0.423, 0.541)
nail = finish("Sallow nail", (0.167, 0.079, 0.051), 0.054, 0.414)
wine = finish("Key silk", (0.211, 0.026, 0.013), 0.064, 0.831)
boot = finish("Cellar leather", (0.057, 0.032, 0.019), 0.236, 0.57)
woodcut = finish("Carved jet", (0.023, 0.012, 0.007), 0.207, 0.429)
iron = finish("Vacated iron", (0.077, 0.071, 0.054), 0.67, 0.513)
light = finish("Tenant voices", (0.109, 0.661, 0.579), 0.117, 0.192, 0.701)
# Three concentric plaits with a silver part, crowned with pale gills.
for j in range(3):
    for k in range(3):

        def plait(t):
            a = t * tau
            b = 23 * a + tau * k / 3
            r = 0.147 - 0.021 * j + 0.016 * cos(b)
            return head + V(
                (
                    r * cos(a),
                    0.029 + 0.147 * sin(a) + 0.017 * cos(b) * sin(a),
                    0.054 + 0.046 * j - 0.056 * sin(a) + 0.014 * sin(b),
                )
            )

        tube(plait, 0.021, H, [hair, shadow, sleet if j == 1 else ash][k], 179, 8)
for i in range(6):
    a = tau * i / 6
    d = cos(a) * X + sin(a) * Y
    q = head + 0.117 * d + 0.122 * Z + 0.039 * Y
    p = q + 0.044 * d + (0.088 + 0.024 * sin(i * 2)) * Z
    arc([q, q + 0.031 * Z, p], 0.005, H, linen, 11, 6)

    def fungus(t, v):
        r, z = profile(
            [
                (0.001, 0),
                (0.027, -0.004),
                (0.023, 0.009),
                (0.016, 0.016),
                (0.001, 0.022),
            ],
            t,
        )
        return (
            p
            + r * (cos(tau * v) * X + sin(tau * v) * Y)
            + Z * (z + 0.003 * cos(5 * tau * v)),
            H,
            (v, t),
        )

    grid(9, 17, fungus, linen)
    for j in range(8):
        b = tau * j / 8
        post(
            p - 0.003 * Z,
            p + 0.024 * (cos(b) * X + sin(b) * Y) - 0.007 * Z,
            0.001,
            H,
            hemp,
            6,
        )
for s in sides:
    p = head + s * 0.107 * X - 0.027 * Z
    oval(p, 0.023 * X, 0.024 * Y, 0.041 * Z, skin, H, 14, 9)
    oval(p + 0.017 * s * X, 0.009 * X, 0.014 * Y, 0.027 * Z, blush, H, 13, 8)
    for i in range(24):
        a = 0.763 + i * 0.096
        pts = []
        for j in range(21):
            t = j / 20
            c = t * (1.687 + 0.377 * sin(a)) + 0.041
            v = a + 0.103 * sin(11 * t + i * 0.38) + 0.073 * sin(19 * t + i)
            r = 0.122 + 0.009 * sin(13 * t + i * 0.41)
            pts.append(
                head
                + V(
                    (
                        s * r * sin(v) * sin(c),
                        0.017 - 0.139 * cos(v) * sin(c) + 0.011 * sin(24 * t + i),
                        0.167 * cos(c) + 0.008 * sin(21 * t + i),
                    )
                )
            )
        lock(pts, 0.014, H, i % 9 == 0, 19)
    for j in range(9):
        p = head + 0.104 * s * X - 0.049 * Y - 0.017 * Z
        tube(
            lambda t: p
            + 0.021 * t * s * X
            + 0.019 * cos(t * 17 + j) * X
            + 0.008 * sin(t * 28 + j) * Y
            - (0.176 + 0.017 * sin(j)) * t * Z,
            lambda t: 0.003 * (1 - 0.941 * t),
            group(f"Lock.{s}"),
            sleet if j % 3 == 0 else ash,
            29,
            4,
        )
    for j in range(3):
        tube(
            lambda t: facepos(s * (41 + 81 * t), -19 - j * 8 - 17 * sin(pi * t), 1.7),
            lambda t: 0.00076 * sin(pi * t),
            H,
            blush,
            17,
            5,
        )
        tube(
            lambda t: facepos(s * (12 + 7 * j + 4 * cos(7 * t)), 41 + t * 46, 1.5),
            lambda t: 0.00079 * sin(pi * t),
            H,
            fold,
            13,
            4,
        )
    q = facepos(s * 127, -189, 1)
    for i in range(9):
        arc(
            [
                q + 0.003 * s * (i - 3) * X,
                q + (0.018 + 0.003 * i) * F - 0.041 * Z,
                head + (0.029 + 0.003 * i) * s * X + 0.169 * F - 0.23 * Z,
                head + 0.016 * s * X + 0.173 * F - 0.257 * Z,
            ],
            0.006,
            group("Knot"),
            straw if i % 3 else linen,
            17,
            5,
        )
q = head + 0.173 * F - 0.262 * Z


def knot(t):
    a = t * tau
    return q + 0.014 * (
        (sin(a) + 2 * sin(2 * a)) * X + (cos(a) - 2 * cos(2 * a)) * Z - sin(3 * a) * Y
    )


tube(knot, 0.011, group("Knot"), linen, 62, 7)
for s in sides:
    for j in range(13):
        a = head + s * 0.113 * X + 0.026 * Y
        t = j / 13
        arc(
            [
                a,
                a - 0.041 * F + 0.017 * Z,
                a + 0.033 * s * X - 0.026 * Z,
                a + 0.011 * s * X + 0.059 * F - 0.073 * Z,
                a + 0.034 * s * X + 0.084 * F - 0.141 * Z,
                a + 0.017 * s * X + 0.064 * F - 0.173 * Z,
            ],
            lambda v: 0.007 * (1 - 0.886 * v),
            lambda v: mix("Head", f"Lock.{s}", ease(v)),
            hair if j % 5 else sleet,
            17,
            5,
        )
    for j in range(19):
        q = facepos(s * (89 + j * 2), -169 - j * 2, 4)
        p = head + 0.109 * s * X + 0.083 * F - 0.131 * Z
        arc(
            [q, q + 0.014 * F, p, p - 0.023 * Z],
            lambda t: 0.0027 * (1 - 0.81 * t),
            H,
            straw if j % 3 else hemp,
            9,
            4,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.311, 0.229, 0.904),
            (0.271, 0.201, 1.087),
            (0.214, 0.188, 1.279),
            (0.239, 0.206, 1.411),
            (0.297, 0.234, 1.519),
            (0.269, 0.181, 1.608),
            (0.216, 0.128, 1.683),
            (0.113, 0.105, 1.726),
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
        uv(298 + 17 * sin(tau * v), 249 - 52 * u),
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
    leg, lw = limb(
        a,
        k,
        b,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.125, 0.133, 0.122, 0.111, 0.079, 0.081, 0.069, 0.057, 0.054],
        lambda t, v: uv(176 + 11 * sin(v * tau), 677 + 96 * t),
    )
    oval(b + 0.089 * F - 0.055 * Z, 0.096 * X, 0.191 * Y, 0.054 * Z, boot, shoe, 21, 13)
    oval(b + 0.089 * F - 0.098 * Z, 0.099 * X, 0.194 * Y, 0.013 * Z, iron, shoe, 22, 9)
    for j in range(4):
        q = b + (0.063 + 0.031 * j) * F + 0.016 * Z
        arc(
            [q - 0.051 * X - 0.026 * Z, q + 0.001 * Z, q + 0.056 * X - 0.013 * Z],
            0.004,
            shoe,
            straw,
            9,
            5,
        )
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.116, 0.187, 0.172, 0.149, 0.086, 0.131, 0.108, 0.069, 0.047],
        lambda t, v: uv(181 + 23 * cos(tau * v), 163 + 69 * t),
    )
    for i in range(11):
        tube(
            lambda t: arm(0.037 + 0.446 * t, i / 11 + 0.054 * sin(t * pi)),
            lambda t: 0.013 * sin(pi * t),
            lambda t: aw(0.037 + 0.446 * t),
            boot if i % 3 else straw,
            18,
            5,
        )

    def ruff(t, v):
        u = 0.799 + 0.121 * t + 0.051 * t * cos(29 * v)
        p = arm(u, v)
        center = path([a, k, b], u)
        return (
            center + (p - center) * (1 + 0.43 * t),
            aw(u),
            uv(147 + 21 * v, 241 + 39 * t),
        )

    grid(11, 28, ruff, panel)
    tube(lambda v: ruff(0.933, v)[0], 0.004, aw(0.862), linen, 39)
for i in range(4):
    p = head - (0.191 + 0.021 * i) * Z
    ring(p, 0.099 * X, 0.112 * Y, 0.019, torso, woodcut, 31)
    if i in (0, 3):
        ring(p, 0.119 * X, 0.131 * Y, 0.004, torso, frame, 31)
for i in range(6):
    p = jerkin(0.427 + 0.068 * i, 0, 0.017)
    oval(p, 0.019 * X, 0.011 * Y, 0.019 * Z, frame, torso)
    bead(p + 0.009 * F, 0.007, torso, lens)
# Each gore pivots on its own yoke. Every key is securely mounted to
# the same cloth panel as the two red stitches holding it in place.
for i in range(8):
    w = group(f"Panel.{i}")

    def gore(t, v):
        a = (i + 1.227 * (v - 0.5)) * pi / 4
        r = 0.274 + 0.382 * t + 0.014 * sin(23 * a + 7 * t) + 0.009 * cos(47 * a)
        p = V(
            (
                r * sin(a),
                -0.918 * r * cos(a),
                1.219 - 0.931 * t + 0.027 * t * sin(11 * a),
            )
        )
        return (
            p,
            mix("Root", f"Panel.{i}", ease(5 * t)),
            uv((211 if i % 2 else 263) + 47 * v, 377 + 286 * t),
        )

    grid(21, 16, gore, panel, True)
    stitch(lambda t: gore(t, 0.131)[0], w, wine, 21, 0.003)
    for j in range(4):
        for k in range(2):
            t = 0.221 + 0.189 * j
            v = 0.281 + 0.411 * k
            a = (i + 1.227 * (v - 0.5)) * pi / 4
            x = cos(a) * X + sin(a) * Y
            n = sin(a) * X + cos(a) * F
            q = gore(t, v)[0] + 0.021 * n
            r = gore(t + 0.131, v)[0] + 0.026 * n
            ring(q, 0.023 * x, 0.019 * Z, 0.004, w, iron, 12, 4)
            post(q - 0.016 * Z, r, 0.006, w, iron, 7)
            block(r + 0.009 * Z + 0.012 * x, 0.013 * x, 0.005 * n, 0.011 * Z, w, iron)
            post(
                q - 0.029 * Z + n * 0.009, q - 0.038 * Z + n * 0.013, 0.008, w, frame, 7
            )
            arc(
                [
                    q + 0.037 * Z - 0.014 * n,
                    q + 0.019 * Z + 0.011 * n,
                    q + 0.003 * Z - 0.013 * n,
                ],
                0.003,
                w,
                wine,
                6,
                4,
            )
            bead(r + 0.007 * n, 0.004, w, wine)
    for j in range(8):
        p, w, _ = gore(0.989, j / 8)
        arc(
            [p, p + 0.011 * Y - 0.024 * Z, p + 0.013 * X - rand(0.026, 0.066) * Z],
            0.004,
            w,
            straw,
            5,
            4,
        )
for s in sides:

    def foldbelt(t, v):
        a = tau * v
        r = 0.263 + 0.091 * t + 0.018 * sin(11 * v)
        return (
            V(
                (
                    r * sin(a),
                    -0.963 * r * cos(a),
                    1.263 - 0.171 * t + 0.066 * sin(a) + 0.019 * sin(5 * a),
                )
            ),
            mix("Root", f"Tail.{s}", ease(t)),
            uv(215 + 79 * v, 307 + 47 * t),
        )

    grid(11, 34, lambda t, v: foldbelt(t, s * 0.5 * v), panel, s > 0)
p = V((0.192, -0.231, 1.198))
textile(p, 0.073 * X, 0.057 * Y, 0.062 * Z, waist, (329, 301), 18, 11)
for j in range(2):

    def silk(t, v):
        q = (
            p
            + (0.181 * t + 0.143 * (v - 0.5)) * X
            - (0.189 * t + 0.016 * sin(16 * v + 3 * t)) * Y
            - (0.46 + 0.173 * j) * t * Z
        )
        return q, group("Sash"), uv(344 + 39 * v, 316 + 143 * t)

    grid(21, 13, silk, panel, True)
    for i in range(13):
        q, w, _ = silk(0.987, i / 13)
        arc(
            [q, q - 0.017 * F - 0.038 * Z, q + 0.006 * X - rand(0.044, 0.089) * Z],
            0.003,
            w,
            lens,
            6,
            4,
        )
for s in sides:
    p = arms[s][0] - 0.051 * s * X - 0.039 * Z
    textile(p, 0.139 * X, 0.133 * Y, 0.119 * Z, torso, (199, 172), 21, 14)
    arc(
        [
            p - 0.117 * s * X + 0.067 * Z,
            p + 0.097 * F + 0.071 * Z,
            p + 0.069 * s * X + 0.123 * F - 0.039 * Z,
        ],
        0.012,
        torso,
        straw,
        21,
    )
    stitch(
        lambda t: jerkin(0.846 - 0.378 * t, 0.611 * s, 0.039), torso, straw, 19, 0.0027
    )


w = group("Lantern")
q = grip - 0.07 * Z
ring(q, 0.067 * X, 0.067 * Z, 0.009, w, frame, 24)
post(q - 0.056 * Z, q - 0.149 * Z, 0.029, w, frame, 16, 0.056)
p = grip - 0.397 * Z
post(p - 0.148 * Z, p - 0.183 * Z, 0.089, w, frame, 17, 0.074)


def pear(t, v):
    z, r = profile(
        [
            (-0.151, 0.068),
            (-0.131, 0.112),
            (-0.083, 0.139),
            (-0.011, 0.119),
            (0.073, 0.073),
            (0.151, 0.047),
            (0.186, 0.044),
        ],
        t,
    )
    return p + r * (cos(tau * v) * X + sin(tau * v) * Y) + z * Z, w, (t, v)


grid(21, 28, pear, glass)
for j in range(6):

    def vine(t):
        return pear(t, (j + 0.889 * t + 0.217 * sin(11 * t + j)) / 6)[0]

    tube(vine, 0.009, w, hemp, 27)
    for i in range(3):
        r = vine(0.206 + 0.117 * i)
        arc(
            [
                r,
                r - 0.024 * Z + 0.031 * X,
                r - 0.119 * Z + 0.061 * X,
                r - 0.163 * Z + 0.043 * X,
            ],
            lambda t: 0.004 * (1 - t),
            w,
            straw,
            12,
            4,
        )
for t in [0.046, 0.231, 0.843, 0.96]:
    tube(lambda v: pear(t, v)[0], 0.01, w, lens, 24)
w = group("Verse")
for i in range(4):
    q = p + 0.127 * (cos(i * tau / 4) * X + sin(i * tau / 4) * Y)
    arc(
        [q - 0.097 * Z, q + 0.012 * X, q + 0.038 * Z - 0.026 * X, q + 0.13 * Z],
        lambda t: 0.011 * (1 - 0.981 * t),
        w,
        light,
        24,
        6,
    )


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    oval(q, 0.042 * X, 0.041 * Y, 0.039 * Z, skin, group(f"Forearm.{s}"), 15, 11)
    w = group(f"Hand.{s}")
    oval(q - 0.051 * Z, 0.046 * X, 0.024 * Y, 0.057 * Z, skin, w, 17, 11)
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
    axis = (arms[s][1] - q).normalized()
    normal = axis.cross(X).normalized()
    side = axis.cross(normal)
    for j in range(3):
        u = q + (0.031 + j * 0.009) * axis
        ring(
            u,
            0.048 * normal,
            0.048 * side,
            0.006,
            group(f"Cuff.{s}"),
            wine if s > 0 else linen,
            23,
            5,
        )


painting.scale(456, 684)
painting.pack()
mesh.finish("Kessa Dulm • Cellar landlord")


counts = dict(Idle=172, Move=56, Attack=132, Hit=36, Victory=206, Yield=107)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 132, b / 132, c / 132, d / 132)

    step = float(name == "Move")
    hear = mark(1, 19, 26, 42)
    swing = mark(22, 41, 45, 64)
    pull = mark(41, 61, 63, 82)
    cast = mark(63, 80, 83, 106)
    arc = mark(66, 82, 86, 113)
    easeback = mark(86, 109, 113, 131)
    hit = beat("Hit", 0, 0.243, 0.286, 0.694)
    shake = beat("Hit", 0.244, 0.581, 0.617, 0.943)
    wait = beat("Victory", 0.031, 0.183, 0.724, 0.967)
    argue = beat("Victory", 0.183, 0.321, 0.392, 0.587)
    answer = beat("Victory", 0.387, 0.557, 0.631, 0.871)
    reply = beat("Victory", 0.641, 0.744, 0.814, 0.966)
    sit = beat("Yield", 0.052, 0.872)
    cringe = beat("Yield", 0.296, 0.976)
    w = sin(p)
    offset = V(
        (
            0.026 * w
            + 0.043 * step * cos(p)
            + 0.066 * hear
            - 0.053 * pull
            + 0.113 * cast
            - 0.118 * hit
            - 0.039 * argue,
            -0.017 * w
            + 0.101 * pull
            - 0.497 * cast
            - 0.146 * easeback
            + 0.109 * hit
            + 0.126 * sit,
            -0.024
            - 0.016 * w
            - 0.057 * step
            - 0.025 * step * cos(2 * p)
            - 0.059 * pull
            - 0.109 * cast
            - 0.041 * hit
            - 0.092 * sit
            - 0.021 * answer,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.203 * cos(phase) * F + 0.076 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.179 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.036 - 0.034 * w - 0.137 * step - 0.126 * cast - 0.073 * sit))
    key(
        "Knot",
        Q(
            Y,
            0.073 * w
            + 0.164 * hear
            - 0.134 * pull
            + 0.182 * cast
            - 0.261 * hit
            + 0.227 * argue
            + 0.093 * answer * sin(12 * p),
        ),
    )
    key(
        "Sash",
        Q(
            Y,
            0.089 * cos(2 * p)
            + 0.216 * pull
            - 0.312 * cast
            + 0.179 * easeback
            + 0.241 * hit
            - 0.173 * answer,
        ),
    )
    for i in range(8):
        a = i * pi / 4
        flare = (
            0.028
            + 0.017 * sin(2 * p + a)
            + 0.077 * step * (1 + 0.52 * cos(p + a))
            + 0.056 * cast
            + 0.047 * sit
        )
        key(
            f"Panel.{i}",
            Q(Z, 0.027 * w + 0.032 * step + 0.041 * pull - 0.056 * cast + 0.041 * argue)
            @ Q(X * cos(a) + Y * sin(a), -flare),
        )
    body = Q(
        Z,
        0.059 * w
        + 0.111 * step * sin(p)
        + 0.226 * hear
        - 0.474 * pull
        + 0.619 * cast
        - 0.183 * easeback
        - 0.298 * hit
        + 0.249 * argue
        - 0.229 * answer,
    ) @ Q(
        X,
        0.019
        + 0.047 * w
        + 0.043 * step
        - 0.127 * pull
        + 0.223 * cast
        - 0.189 * hit
        + 0.123 * shake
        + 0.077 * argue
        - 0.171 * reply
        + 0.382 * sit,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.039
            - 0.164 * cos(p)
            - 0.486 * hear
            + 0.371 * pull
            - 0.492 * cast
            + 0.217 * easeback
            + 0.537 * hit
            - 0.538 * argue
            + 0.734 * answer
            - 0.173 * reply,
        )
        @ Q(
            X,
            -0.011
            + 0.041 * sin(2 * p)
            + 0.161 * hear
            - 0.139 * pull
            - 0.057 * cast
            - 0.214 * hit
            + 0.171 * shake
            + 0.183 * wait
            - 0.217 * answer
            + 0.162 * reply
            + 0.271 * cringe,
        )
        @ Q(
            Y,
            0.064
            + 0.047 * w
            + 0.168 * hear
            - 0.234 * hit
            + 0.119 * argue
            - 0.164 * reply,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.071 * sin(2 * p + s))
            @ Q(
                X,
                0.054 * cos(p + s)
                + 0.163 * hear
                - 0.117 * cast
                - 0.171 * hit
                + 0.143 * argue,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.017
                    + 0.014 * sin(p + s)
                    + 0.063 * step
                    + 0.111 * cast
                    + 0.089 * sit
                ),
            )
            @ Q(X, 0.051 * cos(p + s) + 0.196 * step + 0.114 * cast + 0.088 * sit),
        )
        start = chest + body @ (a - chest)
        if s > 0:
            move = V(
                (
                    -0.054
                    + 0.029 * w
                    - 0.081 * hear
                    + 0.194 * swing
                    + 0.061 * pull
                    + 0.257 * cast
                    + 0.112 * easeback
                    - 0.051 * hit
                    - 0.054 * wait
                    + 0.093 * answer
                    + 0.117 * reply
                    - 0.091 * sit,
                    -0.097
                    + 0.076 * step * cos(p)
                    - 0.042 * hear
                    - 0.337 * swing
                    - 0.291 * pull
                    + 0.144 * cast
                    - 0.189 * easeback
                    - 0.267 * hit
                    - 0.088 * wait
                    - 0.279 * answer
                    - 0.373 * reply
                    - 0.184 * sit,
                    0.017
                    + 0.049 * w
                    + 0.047 * hear
                    + 0.106 * swing
                    + 0.136 * pull
                    - 0.196 * cast
                    + 0.078 * easeback
                    + 0.074 * hit
                    + 0.031 * wait
                    + 0.061 * argue
                    - 0.118 * answer
                    + 0.116 * reply
                    - 0.191 * sit,
                )
            )
            rot = (
                Q(
                    Z,
                    0.611
                    + 0.049 * w
                    + 0.263 * hear
                    - 0.422 * swing
                    - 0.718 * cast
                    + 0.221 * hit
                    + 0.166 * wait
                    - 0.621 * reply,
                )
                @ Q(
                    Y,
                    -0.463
                    + 0.039 * w
                    + 0.161 * hear
                    + 0.641 * swing
                    + 0.916 * cast
                    + 0.312 * hit
                    + 0.063 * argue
                    + 0.438 * answer
                    - 0.123 * sit,
                )
                @ Q(
                    X,
                    -3.013
                    + 0.146 * w
                    + 0.166 * hear
                    + 0.479 * swing
                    + 1.167 * cast
                    + 0.373 * easeback
                    + 0.311 * hit
                    + 0.139 * argue
                    + 0.513 * answer
                    + 0.871 * sit,
                )
            )
        else:
            move = V(
                (
                    0.037 * w
                    + 0.141 * hear
                    + 0.293 * swing
                    - 0.133 * pull
                    + 0.463 * cast
                    - 0.116 * easeback
                    + 0.059 * hit
                    + 0.261 * wait
                    - 0.226 * argue
                    + 0.114 * answer
                    + 0.109 * sit,
                    -0.073
                    - 0.123 * step * cos(p)
                    - 0.197 * hear
                    - 0.173 * swing
                    + 0.206 * pull
                    - 0.633 * cast
                    - 0.076 * easeback
                    - 0.134 * hit
                    - 0.197 * wait
                    - 0.061 * argue
                    - 0.118 * answer
                    - 0.121 * sit,
                    0.017
                    + 0.057 * w
                    + 0.109 * hear
                    + 0.209 * swing
                    - 0.119 * pull
                    - 0.071 * cast
                    + 0.111 * easeback
                    + 0.087 * hit
                    + 0.134 * wait
                    + 0.141 * argue
                    - 0.163 * answer
                    - 0.361 * sit,
                )
            )
            rot = Q(
                Z,
                0.063 * w
                - 0.154 * hear
                - 0.277 * pull
                + 0.201 * cast
                - 0.136 * easeback
                - 0.143 * hit
                + 0.197 * argue
                - 0.293 * answer,
            ) @ Q(
                X,
                0.059 * w
                - 0.084 * hear
                + 0.117 * pull
                - 0.246 * cast
                + 0.147 * easeback
                + 0.076 * hit
                + 0.197 * answer
                - 0.269 * sit,
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.639 * X + 0.186 * Y - 0.471 * Z
        )
        key(f"Arm.{s}", body.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            k0 = (
                0.167
                + 0.036 * sin(p + i)
                + 0.119 * hear
                + 0.551 * pull
                + 0.631 * cast
                + 0.359 * hit
                + 0.136 * argue
                + 0.091 * answer
                + 0.36 * sit
                if s > 0
                else 1.119
                + 0.039 * sin(p + i)
                + 0.073 * cast
                - 0.061 * wait
                + 0.127 * answer
            )
            key(
                f"Sign.{s}.{i}",
                Q(X, k0)
                @ Q(
                    Y,
                    (
                        -(i - 1.5) * (0.079 + 0.09 * swing + 0.127 * reply)
                        if s > 0
                        else 0.011
                    ),
                ),
            )
            key(f"Tip.{s}.{i}", Q(X, 1.156 * k0))
        key(
            f"Thumb.{s}",
            Q(Y, 0.519 + 0.071 * w + 0.083 * cast - 0.168 * wait + 0.131 * argue),
        )
    key(
        "Lantern",
        Q(
            Y,
            0.131 * sin(2 * p)
            - 0.363 * hear
            + 0.213 * pull
            - 0.191 * cast
            + 0.217 * easeback
            - 0.364 * hit
            + 0.381 * argue
            - 0.291 * answer,
        )
        @ Q(
            X,
            0.149 * cos(p)
            + 0.219 * hear
            - 0.383 * swing
            - 0.712 * pull
            - 1.174 * arc
            + 0.436 * easeback
            - 0.241 * hit
            + 0.299 * argue
            - 0.381 * answer
            + 0.297 * reply,
        ),
    )
    key(
        "Verse",
        Q(
            Z,
            0.291 * w
            + 0.693 * swing
            + 1.319 * cast
            - 0.486 * hit
            + 0.781 * argue
            - 0.661 * answer,
        )
        @ Q(
            X,
            0.061 * cos(4 * p)
            + 0.089 * pull
            - 0.167 * arc
            + 0.109 * easeback
            + 0.136 * hit
            - 0.173 * wait,
        ),
    )


bake(rig, tuple(counts.values()), pose)
