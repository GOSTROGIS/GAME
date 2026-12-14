"""Bel Crowfoot • Baker for the court. Blender 4.3 -- model.glb."""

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
    "Bel Crowfoot", bpy.data.armatures.new("Pale Measure")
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
rng = random.Random(21829)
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
    shoulder = V((s * 0.249, 0, 1.656))
    elbow = V((s * 0.375, -0.043, 1.303))
    wrist = V((-0.473, -0.351, 1.492)) if s < 0 else V((0.435, -0.161, 1.043))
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


spade = arms[-1][2] - 0.074 * Z + 0.043 * F
sack = arms[1][2] - 0.086 * Z + 0.043 * F
crumb = sack - 0.017 * Z
joint("Peel", spade, spade + 0.203 * Z, "Hand.-1")
joint("Purse", sack, sack - 0.236 * Z, "Hand.1")
joint("Crumbs", crumb, crumb + 0.039 * F, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Hearth linen",
    Path(__file__).resolve().parents[3] / "site/factions/pale_assize/bel_crowfoot.png",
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


skin = finish("Hands", (0.218, 0.094, 0.047))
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
mm = 0.000623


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


# Adapt the Reed Sisters face loft to the baker’s reed-sharp brows and blackened eyelid.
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
    f += 5.43 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 3.7 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Bel. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.404, 0.223, 0.121]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 326 + 0.095 * x - 0.014 * z
py = 124 - 0.069 * z - 0.013 * x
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
im = bpy.data.images.new("B.C. • weathered cheeks", width=W, height=D)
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
oval(head - 0.198 * Z, 0.095 * X, 0.089 * Y, 0.177 * Z, skin, torso, 26, 17)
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
                facepos(
                    x,
                    z + (28 if k and s > 0 else 16 if k else -12) * sin(pi * u),
                    -0.27,
                ),
                v,
            ) + 0.00135 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), sable if k and s > 0 else skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.0012 if k else 0.00042,
            H,
            sable if k else blush,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 24 + 13 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
rgba[:, :, :3] = np.array([0.287, 0.107, 0.062]) + grad * np.array(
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
ash = finish("Smoked wool", (0.063, 0.024, 0.013))
hemp = finish("Waxed cotton", (0.018, 0.008, 0.005))
cloud = finish("Silver wave", (0.263, 0.146, 0.104))
shadow = finish("Natural umber", (0.018, 0.011, 0.009))
sleet = finish("Silvered roots", (0.147, 0.065, 0.034))


# A swept crown with a part right of centre. Build each lock as an
# elliptic curl with secondary strands following its whorl.
def base(t, v):
    a = v * tau
    u = t * (1.006 + 1.327 * ease((0.959 - cos(a)) / 0.998))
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


frame = finish("Assize brass", (0.371, 0.187, 0.073), 0.722, 0.371)
lens = finish("High points", (0.696, 0.413, 0.188), 0.816, 0.347)
crust = finish("Caramelised crust", (0.421, 0.202, 0.075), 0.02, 0.719)
wheat = finish("Flour", (0.673, 0.531, 0.346), 0.018, 0.842)
nail = finish("Thumb nails", (0.309, 0.185, 0.133), 0.039, 0.508)
wine = finish("Brick linen", (0.177, 0.034, 0.015), 0.041, 0.711)
boot = finish("Oiled cordovan", (0.067, 0.031, 0.021), 0.139, 0.526)
sole = finish("Cork", (0.137, 0.071, 0.039), 0.036, 0.778)
for s in sides:
    q = head + V((s * 0.101, -0.017, -0.033))
    oval(q, 0.021 * X, 0.026 * Y, 0.034 * Z, skin, H, 14, 9)
    oval(q + 0.016 * s * X, 0.009 * X, 0.018 * Y, 0.021 * Z, blush, H, 11, 7)
    ring(q + 0.017 * s * X - 0.038 * Z, 0.008 * X, 0.019 * Z, 0.003, H, frame, 16, 5)
for s in sides:
    for j in range(25):
        a = 0.829 + 0.091 * j
        pts = []
        for i in range(14):
            t = i / 13
            v = a + 0.129 * sin(i * 2.386 + a * 1.81)
            u = 0.769 + t * (1.817 + 0.032 * j)
            pts.append(
                head
                + V(
                    (
                        s * (0.137 + 0.012 * cos(i + j)) * sin(u) * sin(v),
                        0.021 - 0.163 * sin(u) * cos(v) + 0.012 * sin(i + j),
                        0.184 * cos(u) - 0.047 * t,
                    )
                )
            )
        lock(
            pts,
            0.0093,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.31) * 1.81)),
            j % 6 == 0,
            12,
        )
    # Broken skin folds around the bruised eye.
    for i in range(7):
        tube(
            lambda t: facepos(s * (54 + 113 * t), -16 - i * 9 - 27 * sin(pi * t), 1.2),
            lambda t: 0.00073 * sin(pi * t),
            H,
            fold if i % 2 else skin,
            21,
            4,
        )
    for i in range(3):
        tube(
            lambda t: facepos(s * (43 + i * 8 + 64 * t), -89 - 116 * t, 1.3),
            lambda t: 0.00093 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
bruise = finish("Bruised temple", (0.029, 0.008, 0.011), 0.051, 0.763)
for i in range(14):
    tube(
        lambda t: facepos(26 + 119 * t, -11 - i * 2.08 - 14 * sin(pi * t), 2.5),
        lambda t: 0.00147 * sin(pi * t),
        H,
        bruise if i % 4 else fold,
        17,
        4,
    )


# The court toque is pinned off-centre and compressed into seven bias folds.
def toque(t, v):
    a = tau * v
    r, z = profile(
        [
            (0.116, 0.059),
            (0.143, 0.117),
            (0.179, 0.231),
            (0.226, 0.302),
            (0.227, 0.344),
            (0.189, 0.377),
            (0.126, 0.408),
            (0.001, 0.393),
        ],
        t,
    )
    r += (
        0.011 * sin(21 * a + t * 11)
        + 0.014 * cos(13 * a - t * 16)
        + 0.027 * t * sin(9 * a + 7 * t)
    )
    x = r * sin(a)
    return (
        head
        + V(
            (
                x - 0.083 * t,
                0.021 - 1.077 * r * cos(a),
                z + 0.249 * x + 0.018 * sin(a * 10 + t * 12),
            )
        ),
        H,
        uv(262 + 23 * cos(a), 92 - 43 * t),
    )


grid(34, 74, toque, panel)
for i in range(6):

    def foldcap(t, v):
        a = tau * v
        r = 0.131 + 0.008 * i + 0.008 * sin(9 * a + 3 * t + i) + 0.009 * sin(t * pi)
        x = r * sin(a)
        return (
            head
            + V(
                (
                    x - 0.003 * i,
                    0.014 - 1.074 * r * cos(a),
                    0.051
                    + 0.019 * i
                    + 0.033 * t
                    + 0.131 * x
                    + 0.008 * sin(a * 5 + i * 0.2),
                )
            ),
            H,
            uv(256 + 26 * sin(a), 114 - 6 * i - 17 * t),
        )

    grid(6, 44, foldcap, panel)
    tube(lambda v: foldcap(0.11, v)[0], 0.002, H, straw, 42, 5)
p = head + 0.166 * F + 0.131 * Z + 0.014 * X
arc([p + 0.042 * Z, p - 0.049 * Z], 0.004, H, frame)
arc([p - 0.051 * X + 0.023 * Z, p + 0.051 * X + 0.016 * Z], 0.004, H, frame)
for s in sides:
    q = p + s * 0.036 * X + (0.022 - 0.005 * s) * Z
    arc([q - 0.016 * X - 0.031 * Z, q, q + 0.016 * X - 0.031 * Z], 0.002, H, frame)
    arc(
        [q - 0.016 * X - 0.031 * Z, q - 0.041 * Z, q + 0.016 * X - 0.031 * Z],
        0.005,
        H,
        frame,
    )
for s in sides:
    p = head + 0.146 * Y + 0.081 * Z

    def tie(t, v):
        q = p + V(
            (
                s * (0.021 + 0.067 * t + 0.017 * cos(13 * t) + 0.036 * (v - 0.5)),
                0.072 * t + 0.037 * sin(t * pi) + 0.011 * cos(9 * t + 3 * v),
                -0.269 * t,
            )
        )
        return q, H, uv(237 + 26 * v, 53 + 72 * t)

    grid(19, 8, tie, panel)
    for v in [0, 1]:
        tube(lambda t: tie(t, v)[0], 0.004, H, straw, 19, 5)
for i in range(16):
    tube(
        lambda t: facepos(29 + 99 * t, 16 + i * 1.52 + 7 * sin(pi * t), 2),
        lambda t: 0.0011 * sin(t * pi),
        H,
        bruise if i % 6 else fold,
        17,
        4,
    )
for i in range(4):
    tube(
        lambda t: facepos(184 * (t - 0.5), 64 + i * 16 - 9 * sin(pi * t), 1.7),
        lambda t: 0.00087 * sin(pi * t),
        H,
        fold,
        19,
        4,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.314, 0.241, 0.904),
            (0.292, 0.213, 1.087),
            (0.251, 0.188, 1.279),
            (0.254, 0.201, 1.411),
            (0.282, 0.224, 1.519),
            (0.291, 0.192, 1.608),
            (0.209, 0.138, 1.683),
            (0.108, 0.101, 1.726),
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
        uv(288 + 43 * sin(tau * v), 354 - 143 * u),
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


for i in range(3):
    ring(root + (0.019 + i * 0.028) * Z, 0.312 * X, 0.254 * Y, 0.022, waist, boot, 36)
    ring(
        root + (0.023 + i * 0.028) * Z, 0.331 * X, 0.272 * Y, 0.003, waist, lens, 42, 5
    )


def waistcloth(t, a, r=0):
    w = (
        0.31
        + 0.164 * t
        + 0.023 * sin(21 * a + 2 * t)
        + 0.014 * cos(29 * a - 0.47 * t)
        + r
    )
    return V(
        (
            w * sin(a),
            -0.815 * w * cos(a) - 0.016 + 0.17 * t,
            1.144 - t * (0.889 - 0.033 * cos(a)) + 0.017 * sin(11 * a) * t**5,
        )
    )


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
        [0.141, 0.148, 0.136, 0.111, 0.092, 0.095, 0.081, 0.059, 0.053],
        lambda t, v: uv(302 + 8 * sin(v * tau), 451 + 84 * t),
    )
    oval(b + 0.057 * F - 0.054 * Z, 0.086 * X, 0.171 * Y, 0.055 * Z, boot, shoe, 24, 14)
    oval(b + 0.067 * F - 0.096 * Z, 0.089 * X, 0.181 * Y, 0.015 * Z, sole, shoe, 24, 12)
    ring(b + 0.065 * F - 0.087 * Z, 0.087 * X, 0.177 * Y, 0.005, shoe, straw, 32, 5)
    for j in range(5):
        p = b.lerp(k, 0.043 + 0.105 * j)
        ring(
            p,
            (0.059 + 0.006 * j) * X,
            (0.057 + 0.008 * j) * Y + 0.039 * s * Z,
            0.019,
            shin,
            boot,
            21,
            7,
        )
        ring(
            p,
            (0.079 + 0.006 * j) * X,
            (0.078 + 0.008 * j) * Y + 0.039 * s * Z,
            0.004,
            shin,
            straw,
            21,
            5,
        )

    # Back pleats rotate independently at the waist.
    def train(t, v):
        a = s * (0.266 + (pi - 0.222) * v)
        return (
            waistcloth(t, a),
            mix("Root", f"Tail.{s}", ease(t * 1.145)),
            uv(131 + 31 * cos(a), 523 + 198 * t),
        )

    grid(31, 43, train, panel, s > 0)
    for t in [0.86, 0.89, 0.973]:
        tube(lambda v: train(t, v)[0], 0.006, train(t, 0.41)[1], wine, 43, 6)
    for v in [0.004, 0.987]:
        tube(lambda t: train(t, v)[0], 0.007, lambda t: train(t, v)[1], lens, 32)
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.124, 0.156, 0.148, 0.122, 0.099, 0.102, 0.095, 0.072, 0.059],
        lambda t, v: uv(181 + 14 * sin(tau * v), 197 + 54 * t),
    )
    # Taper visible muscle over the elbow and down to each hand.
    grid(
        27,
        36,
        lambda t, v: (
            arm(0.32 + 0.68 * t, v)
            + 0.006
            * (arm(0.32 + 0.68 * t, v) - path([a, k, b], 0.32 + 0.68 * t)).normalized(),
            aw(0.32 + 0.68 * t),
            (t, v),
        ),
        skin,
    )
    for i in range(7):
        v = (i + 0.3) / 7
        tube(
            lambda t: arm(0.557 + 0.422 * t, v + 0.06 * t)
            + 0.005
            * (
                arm(0.557 + 0.422 * t, v + 0.06 * t)
                - path([a, k, b], 0.557 + 0.422 * t)
            ).normalized(),
            lambda t: 0.011 * sin(t * pi) ** 0.578,
            lambda t: aw(0.557 + 0.422 * t),
            skin,
            23,
            6,
        )
    for j in range(4):
        q = 0.216 + 0.058 * j
        tube(lambda v: arm(q + 0.024 * cos(v * tau + j), v), 0.031, aw(q), linen, 27, 8)
        tube(
            lambda v: arm(q + 0.024 * cos(v * tau + j) + 0.028, v),
            0.012,
            aw(q),
            straw if j % 2 else linen,
            26,
            6,
        )
    for i in range(24):
        t = rand(0.511, 0.953)
        v = rand(0, 1)
        p = arm(t, v) + 0.006 * (arm(t, v) - path([a, k, b], t)).normalized()
        bead(p, rand(0.002, 0.005), aw(t), blush if i % 3 else linen)


def apron(t, v):
    a = (v - 0.5) * (1.893 - 0.261 * t)
    x = sin(a) * (0.347 + 0.111 * t)
    y = (
        -cos(a) * (0.293 + 0.143 * t)
        + 0.012 * sin(31 * a + t)
        + 0.007 * sin(14 * a - 8 * t)
    )
    z = 1.147 - t * (0.684 + 0.049 * sin(pi * v)) + 0.018 * t**5 * cos(16 * v)
    return V((x, y, z)), group("Hem"), uv(195 + 199 * v, 384 + 278 * t)


grid(28, 34, apron, panel, True)
for v in [0.006, 0.994]:
    tube(lambda t: apron(t, v)[0], 0.009, group("Hem"), straw, 24)
    stitch(
        lambda t: apron(t, 0.029 + 0.942 * v)[0] + 0.006 * F,
        group("Hem"),
        lens,
        39,
        0.002,
    )
for t in [0.028, 0.931, 0.957]:
    tube(lambda v: apron(t, v)[0], 0.005, group("Hem"), wine, 34)
for i in range(137):
    t = rand(0.041, 0.822)
    v = rand(0.031, 0.966)
    p, w, _ = apron(t, v)
    r = rand(0.001, 0.009)
    oval(
        p + 0.001 * F, r * X, 0.002 * F, r * 0.8 * Z, wheat if i % 5 else crust, w, 7, 4
    )
timber = finish("Peel wood", (0.092, 0.039, 0.018), 0.051, 0.611)
char = finish("Burnt crust", (0.108, 0.029, 0.006), 0.023, 0.744)
# Six individually stitched pockets, loose crumbs, a scoop and a brush.
for i in range(6):
    c = 0.166 + 0.334 * (i % 3)
    b = 0.211 + 0.381 * (i // 3) + 0.041 * sin(7 * i)

    def pocket(t, v):
        q, w, r = apron(b + 0.33 * t, c + 0.319 * (v - 0.5))
        return (
            q + F * (0.009 + 0.081 * (1 - t) * sin(v * pi)),
            w,
            uv(255 + 54 * v, 454 + t * 51),
        )

    grid(11, 17, pocket, panel, True)
    tube(lambda v: pocket(0, v)[0], 0.008, group("Hem"), straw, 19)
    for v in [0, 1]:
        stitch(lambda t: pocket(t, v)[0] + 0.004 * F, group("Hem"), boot, 18, 0.002)
    p, w, _ = pocket(0.007, 0.51)
    if i in [0, 4, 2]:
        for j in range(17):
            q = p + V((rand(-0.049, 0.049), rand(0.013, 0.067), rand(-0.013, 0.041)))
            bead(q, rand(0.006, 0.012), w, crust if j % 3 else wheat)
    elif i == 1:
        q = p + 0.037 * Y + 0.029 * X
        post(q - 0.047 * Z, q + 0.121 * Z, 0.015, w, timber)
        for j in range(11):
            arc(
                [
                    q + 0.087 * Z,
                    q + 0.156 * Z + 0.027 * sin(j) * X + 0.019 * cos(j) * Y,
                ],
                0.006,
                w,
                straw,
                5,
                4,
            )
        ring(q + 0.102 * Z, 0.023 * X, 0.019 * Y, 0.004, w, frame, 13)
        q -= 0.047 * X
        block(q + 0.029 * Z, 0.034 * X, 0.009 * Y, 0.061 * Z, w, frame)
    else:
        q = p + 0.041 * Y
        post(q - 0.014 * Z, q + 0.174 * Z + 0.018 * X, 0.018, w, timber, 9)
        ring(q + 0.195 * Z + 0.018 * X, 0.034 * X, 0.039 * Z, 0.008, w, frame, 16, 6)
for j in range(6):

    def sash(v):
        a = tau * v
        return root + V(
            (
                0.336 * sin(a),
                -0.293 * cos(a),
                0.059 + 0.019 * j + 0.016 * sin(5 * a + j),
            )
        )

    tube(sash, 0.024, waist, wine, 48, 7)
for s in sides:
    for j in range(2):

        def harness(t):
            return jerkin(0.531 + 0.411 * t, s * (0.625 + 0.104 * j + 0.388 * t), 0.031)

        tube(harness, 0.021, torso, boot, 27, 7)
        stitch(lambda t: harness(t) + 0.021 * F, torso, straw, 21, 0.002)
    p = jerkin(0.691, 0.849 * s, 0.057)
    ring(p, 0.047 * X + 0.043 * s * Y, 0.039 * Z, 0.008, torso, frame, 14)
    for j in range(8):
        p = jerkin(0.379 + 0.067 * j, 0.119 * s, 0.011)
        bead(p, 0.007, jw(0.379 + 0.067 * j), frame)
    for j in range(3):
        tube(
            lambda v: jerkin(
                0.349 + 0.088 * j + 0.028 * cos(v * tau), s * v * pi, 0.021
            ),
            0.011,
            torso,
            boot,
            24,
        )
# Purse pinched at the top. The fingers hold its knot as the bag swings.
W = group("Purse")


def parcel(t, v):
    r, z = profile(
        [
            (0.009, 0),
            (0.043, -0.054),
            (0.119, -0.183),
            (0.124, -0.231),
            (0.081, -0.264),
            (0.001, -0.267),
        ],
        t,
    )
    r *= 1 + 0.133 * sin(11 * tau * v + 2 * t)
    return (
        sack + V((r * sin(tau * v), r * cos(tau * v), z)),
        W,
        uv(417 + 51 * v, 483 + 57 * t),
    )


grid(17, 31, parcel, panel)
ring(sack - 0.047 * Z, 0.041 * X, 0.041 * Y, 0.008, W, straw, 18)
# Baked crust with a raised cross score and a scatter of flour.
W = group("Peel")
p = spade + 0.239 * Z + 0.063 * F
post(spade - 1.158 * Z, spade + 0.234 * Z, 0.023, W, timber, 13, 0.032)
for i in range(11):
    a = tau * i / 11
    arc(
        [
            spade
            + (0.023 + 0.009 * t) * (X * cos(a) + Y * sin(a))
            + (-1.158 + 1.392 * t) * Z
            for t in [0, 0.423, 0.91, 1]
        ],
        0.0012,
        W,
        boot,
        12,
        4,
    )
oval(p, 0.196 * X, 0.233 * Y, 0.023 * Z, timber, W, 31, 12)
ring(p + 0.009 * Z, 0.194 * X, 0.229 * Y, 0.009, W, boot, 32)


def bread(t, v):
    a = tau * v
    r, z = profile(
        [
            (0.001, 0.016),
            (0.129, 0.017),
            (0.177, 0.047),
            (0.165, 0.099),
            (0.116, 0.145),
            (0.051, 0.162),
            (0.001, 0.165),
        ],
        t,
    )
    r *= 1 + 0.017 * sin(11 * a + 11 * t)
    return (
        p + V((r * sin(a), r * 1.159 * cos(a), z + 0.002 * sin(a * 21 + t * 9))),
        W,
        uv(83 + 49 * sin(a), 166 - 32 * t),
    )


grid(21, 44, bread, panel)
for i in range(4):
    a = tau * (i + 0.5) / 4
    tube(
        lambda t: bread(0.421 + 0.531 * t, a / tau + 0.016 * sin(5 * t))[0],
        lambda t: 0.009 * sin(t * pi),
        W,
        wheat,
        14,
    )
for i in range(49):
    q = bread(rand(0.383, 0.872), rand(0, 1))[0]
    bead(q, rand(0.002, 0.005), W, wheat if i % 4 else char)


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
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
    cuff = group(f"Cuff.{s}")
    axis = (arms[s][1] - q).normalized()
    normal = axis.cross(X).normalized()
    side = axis.cross(normal)
    for j in range(3):
        u = q + (0.021 + j * 0.014) * axis
        ring(u, 0.067 * normal, 0.067 * side, 0.009, cuff, linen if j else boot, 25, 6)
    for i in range(6):
        angle = i * 0.4 - 0.7
        p = q + 0.044 * axis + 0.071 * (cos(angle) * normal + sin(angle) * side)
        bead(p, 0.004, cuff, crust)
for i in range(19):
    a = V((rand(-0.036, 0.036), rand(-0.019, 0.017), rand(-0.021, 0.018)))
    r = rand(0.003, 0.009)
    oval(
        crumb + a,
        r * X,
        0.968 * r * Y,
        1.129 * r * Z,
        crust if i % 3 else wheat,
        group("Crumbs"),
        7,
        5,
    )


painting.scale(456, 684)
painting.pack()
mesh.finish("Bel Crowfoot • Baker for the court")


counts = dict(Idle=147, Move=46, Attack=116, Hit=31, Victory=152, Yield=92)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 116, b / 116, c / 116, d / 116)

    step = float(name == "Move")
    count = cue(1, 23, 29, 45)
    draw = cue(23, 44, 47, 67)
    thrust = cue(48, 67, 69, 97)
    release = cue(68, 86, 94, 114)
    hit = beat("Hit", 0, 0.237, 0.249, 0.696)
    recover = beat("Hit", 0.273, 0.551, 0.644, 0.957)
    read = beat("Victory", 0.027, 0.213, 0.737, 0.977)
    judge = beat("Victory", 0.216, 0.431, 0.568, 0.807)
    hide = beat("Victory", 0.418, 0.502)
    drop = beat("Yield", 0.053, 0.866)
    sigh = beat("Yield", 0.293, 0.976)
    w = sin(p)
    offset = V(
        (
            0.029 * w
            + 0.047 * step * cos(p)
            + 0.083 * count
            - 0.076 * draw
            + 0.128 * thrust
            - 0.076 * hit,
            -0.019 * w
            + 0.132 * draw
            - 0.493 * thrust
            - 0.096 * release
            + 0.137 * hit
            + 0.188 * drop,
            -0.023
            - 0.016 * w
            - 0.068 * step
            - 0.033 * step * cos(2 * p)
            - 0.089 * draw
            - 0.178 * thrust
            - 0.059 * hit
            - 0.177 * drop,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.213 * cos(phase) * F + 0.089 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.228 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.068 - 0.041 * w - 0.279 * step - 0.117 * thrust - 0.118 * drop))
    turn = Q(
        Z,
        0.047 * w
        + 0.171 * step * sin(p)
        + 0.368 * count
        - 0.544 * draw
        + 0.593 * thrust
        - 0.118 * release
        - 0.366 * hit
        + 0.223 * judge,
    ) @ Q(
        X,
        0.031 * w
        + 0.073 * step
        - 0.157 * draw
        + 0.248 * thrust
        - 0.237 * hit
        + 0.091 * recover
        + 0.096 * read
        + 0.483 * drop,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.037
            - 0.161 * cos(p)
            - 0.236 * count
            + 0.392 * draw
            - 0.446 * thrust
            + 0.253 * release
            + 0.447 * hit
            - 0.419 * read
            + 0.693 * judge,
        )
        @ Q(
            X,
            0.046
            + 0.046 * sin(2 * p)
            + 0.224 * count
            - 0.211 * draw
            - 0.031 * thrust
            - 0.287 * hit
            + 0.147 * recover
            + 0.286 * read
            - 0.357 * judge
            + 0.194 * sigh,
        ),
    )
    hands = {}
    cuffs = {}
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.061 * sin(2 * p + s))
            @ Q(
                X,
                0.057 * cos(p + s)
                + 0.151 * count
                - 0.127 * thrust
                - 0.167 * hit
                + 0.147 * read,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.014
                    + 0.013 * sin(p + s)
                    + 0.066 * step
                    + 0.131 * thrust
                    + 0.129 * drop
                ),
            )
            @ Q(
                X,
                0.054 * cos(p + s)
                + 0.241 * step
                + 0.173 * thrust
                + 0.109 * drop
                - 0.017 * sigh,
            ),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.037 * w
                    + 0.143 * count
                    + 0.114 * draw
                    + 0.148 * thrust
                    + 0.074 * release
                    - 0.213 * hit
                    - 0.213 * read
                    - 0.171 * judge,
                    -0.076
                    + 0.133 * step * cos(p)
                    - 0.231 * count
                    - 0.319 * draw
                    + 0.177 * thrust
                    - 0.131 * release
                    - 0.233 * hit
                    - 0.367 * read
                    - 0.056 * judge,
                    0.067
                    + 0.047 * w
                    + 0.197 * count
                    + 0.374 * draw
                    + 0.176 * thrust
                    + 0.289 * release
                    + 0.243 * hit
                    + 0.442 * read
                    + 0.024 * judge,
                )
            )
            rot = Q(
                Z,
                0.085 * w
                + 0.439 * count
                + 0.379 * draw
                - 0.133 * thrust
                + 0.179 * release
                - 0.113 * read,
            ) @ Q(
                X,
                -0.161
                - 0.091 * w
                - 0.319 * count
                - 0.673 * draw
                + 0.163 * thrust
                - 0.347 * release
                - 0.281 * hit
                - 0.613 * read
                + 0.529 * judge,
            )
        else:
            move = V(
                (
                    0.049 * w
                    - 0.031 * count
                    - 0.174 * draw
                    + 0.329 * thrust
                    - 0.163 * release
                    + 0.073 * hit
                    + 0.134 * read
                    + 0.147 * judge,
                    -0.047
                    - 0.112 * step * cos(p)
                    - 0.127 * count
                    + 0.281 * draw
                    - 0.612 * thrust
                    - 0.044 * release
                    - 0.114 * hit
                    - 0.172 * read
                    - 0.071 * judge,
                    0.036
                    + 0.041 * w
                    + 0.187 * count
                    + 0.104 * draw
                    + 0.117 * thrust
                    + 0.167 * release
                    + 0.127 * hit
                    + 0.068 * read
                    + 0.121 * judge
                    + 0.183 * drop,
                )
            )
            rot = Q(
                Y,
                -0.191
                + 0.052 * w
                - 0.147 * count
                - 0.396 * draw
                + 0.293 * thrust
                - 0.336 * release
                - 0.181 * hit
                + 0.119 * read
                - 0.037 * judge,
            ) @ Q(
                X,
                0.047 * w
                - 0.168 * count
                - 0.476 * draw
                + 1.289 * thrust
                + 0.623 * release
                - 0.269 * hit
                + 0.053 * read
                + 0.181 * judge
                + 0.274 * drop,
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.669 * X + 0.193 * Y - 0.419 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        hands[s] = target + rot @ (0.043 * F - 0.086 * Z)
        cuffs[s] = target + bottom @ ((k - b).normalized() * 0.066)
        for i in range(4):
            grip = (
                0.716
                + 0.019 * cos(p + i)
                + 0.018 * i
                + 0.133 * count
                + 0.112 * draw
                + 0.119 * thrust
                + 0.041 * hit
                - 0.127 * read
                + 0.138 * judge
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.842 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.091 + 0.044 * thrust - 0.094 * read + 0.161 * judge)),
        )
    key("Peel", Q())
    key(
        "Purse",
        Q(
            X,
            0.121 * w
            + 0.207 * step
            - 0.236 * draw
            + 0.417 * thrust
            - 0.294 * release
            - 0.188 * hit
            + 0.317 * read
            - 0.683 * judge,
        ),
    )
    key(
        "Crumbs",
        Q(Z, 0.3 * w + 2.117 * hide),
        hands[1].lerp(cuffs[-1], hide) + 0.077 * Z * sin(hide * pi) - crumb,
    )


bake(rig, tuple(counts.values()), pose)
