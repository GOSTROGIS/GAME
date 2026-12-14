"""Nel Hartwood • Lamp plumber. Blender 4.3 -- model.glb."""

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
    "Nel Hartwood", bpy.data.armatures.new("Rime Lanterns")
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
rng = random.Random(62877)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.861))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.162, 0, 1.05))
    knee = V((s * 0.199, -0.051, 0.578))
    ankle = V((s * 0.21, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.289, 0, 1.599))
    elbow = V((s * 0.419, 0.019, 1.317))
    wrist = V((s * 0.468, -0.317, 1.141)) if s < 0 else V((0.469, -0.291, 1.141))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
ringp = arms[-1][2] - 0.111 * Y - 0.051 * Z
pipe = arms[1][2] - 0.117 * Y - 0.076 * Z
nozzle = pipe - 0.509 * Z + 0.14 * X
joint("Cage", ringp, ringp - 0.651 * Z, "Hand.-1")
joint("Oil", ringp - 0.479 * Z, ringp - 0.311 * Z, "Cage")
joint("Riser", pipe, nozzle, "Hand.1")
joint("Burner", nozzle, nozzle - 0.176 * Z, "Riser")
joint("Flame", nozzle - 0.117 * Z, nozzle - 0.196 * Z, "Burner")
joint("Flag", head - 0.124 * Z, head + 0.421 * X - 0.113 * Z, "Chest")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
for s in sides:
    p = head + V((s * 0.111, -0.038, -0.069))
    joint(f"Braid.{s}", p, p + 0.157 * s * X - 0.139 * Z, "Head")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/rime_watch/nel_hartwood.png"
panel = mesh.front = paint(
    "Lamp plumber cloth", source if source.exists() else base / source.name
)
texture = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
texture.scale(640, 960)
texture.pack()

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
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Harbour ice", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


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


skin = finish("Soot shadow", (0.344, 0.224, 0.167))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Coal", (0.024, 0.017, 0.013))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.00052


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


import numpy as np


# Bake dye, seams and patina into portable textures so the exported
# player keeps them in the Yard without any procedural shaders.
def pigment(name, pixels, rough=0.76):
    image = bpy.data.images.new(
        name, width=pixels.shape[1], height=pixels.shape[0], alpha=False
    )
    image.colorspace_settings.name = "sRGB"
    rgba = np.ones((*pixels.shape[:2], 4), dtype="float32")
    rgba[:, :, :3] = np.clip(pixels, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    mat = finish(name, (0.18, 0.1, 0.07), rough=rough)
    mat.use_nodes = True
    bs = mat.node_tree
    tex = bs.nodes.new("ShaderNodeTexImage")
    tex.image = image
    bs.links.new(tex.outputs["Color"], bs.nodes["Principled BSDF"].inputs["Base Color"])
    bs.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.197
    return mat


noise = np.random.default_rng(7412)
velvet = finish("Burgundy", (0.086, 0.027, 0.029), 0.026, 0.716)
welt = finish("Saddle stitch", (0.196, 0.124, 0.069))
tar = finish("Oiled hide", (0.049, 0.031, 0.022))
cream = finish("Cotton", (0.459, 0.349, 0.247))
grey = finish("Iron grey", (0.211, 0.181, 0.159))
white = finish("Snow at the temples", (0.384, 0.338, 0.319))
golden = finish("Brass", (0.521, 0.321, 0.135), 0.621, 0.389)
rose = finish("Distillate", (0.589, 0.109, 0.186), 0.279, 0.262, 0.087)
ruby = finish("Wineglass", (0.191, 0.027, 0.045), 0.113, 0.217, 0.27)
mirror = finish("Flare", (0.631, 0.179, 0.235), 0.153, 0.261, 0.17)

profiles = [
    (-281, 1, -111, 0.5),
    (-269, 91, -71, 114),
    (-246, 133, -42, 153),
    (-211, 153, -42, 163),
    (-151, 179, -33, 174),
    (-111, 184, -16, 193),
    (-77, 187, -11, 211),
    (-45, 181, 1, 219),
    (0, 176, 9, 218),
    (61, 181, 17, 227),
    (121, 186, 29, 221),
    (171, 169, 32, 197),
    (218, 131, 36, 166),
    (255, 89, 39, 113),
    (283, 1, 31, 1),
]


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
    side = x / 166
    x = abs(x)
    nose = (
        46 * g(x, z - 12, 23, 76)
        + 55 * g(x - 7 * side, z + 49, 31, 54)
        + 49 * g(x, z + 81, 26, 19)
        + 36 * g(x - 37, z + 91, 31, 19)
    )
    brow = (
        44 * g(x - 73, z - 42 - 0.33 * (x - 65) + 9 * side, 62, 24)
        - 26 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        36 * g(x - 101, z + 48, 49, 39)
        + 16 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        31 * g(x, z + 143, 64, 37)
        + 14 * g(x - 16, z + 131, 17, 11)
        + 21 * g(x, z + 163, 36, 11)
    )
    chin = (
        34 * g(x, z + 221, 67, 25)
        + 31 * g(x, z + 256, 111, 18)
        - 11 * g(x, z + 239, 83, 7)
        - 12 * g(x, z + 191, 57, 11)
    )
    return -(nose + brow + cheek + lips + chin) - 3 * side


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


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


def complexion():
    z, x = np.mgrid[-281:283:626j, -197:197:492j]
    p = np.full(x.shape + (3,), (0.62, 0.439, 0.348))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.639, 0.264, 0.21), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.324, 0.224, 0.191), 0.52)
    glaze(u - 71, z - 25, 57, 21, (0.216, 0.149, 0.171), 0.52)
    glaze(
        u - 69,
        z - 42 + 0.00142 * (u - 76) ** 2 - 0.063 * x,
        47,
        9,
        (0.104, 0.081, 0.071),
        0.94,
    )
    glaze(u - 69, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.274)
    glaze(u - 27, z + 99, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 54, (0.791, 0.437, 0.337), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.492, 0.227, 0.183), 1)
    glaze(x, z + 164, 42, 12, (0.737, 0.426, 0.319), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.743, 0.491, 0.349), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(119):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    for i in range(76):
        a = rand(11, 174)
        glaze(
            x - a,
            z + 236 - 0.0057 * a * a + rand(-17, 19),
            rand(4, 17),
            rand(3, 17),
            (0.064, 0.046, 0.041),
            rand(0.21, 0.81),
        )
        glaze(
            x + 154,
            z + 118 + rand(-49, 39),
            rand(6, 21),
            rand(3, 13),
            (0.117, 0.071, 0.053),
            rand(0.1, 0.271),
        )
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Chimney soot", p, 0.613)


face = complexion()


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, (0.5 + x / 394, (z + 281) / 564)


grid(118, 137, portrait, face)
for s in sides:
    ear = pt(s * 163, 5, -69)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.016 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)

    # Recess opaque eyelids into the brow, sample highlight separately.
    def lid(u, k):
        return facepos(
            s * (31 + 92 * u), -4 + 4 * u + k * (14 if k > 0 else 9.5) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.271, 0.221, 0.198)), s > 0)
    for k in [-1, 1]:
        tube(
            lambda u: lid(u, k),
            lambda u: (0.0016 if k > 0 else 0.00091) * sin(pi * u) ** 0.55,
            H,
            sable if k > 0 else blush,
            25,
            6,
        )
        arc(
            [lid(t, k) + k * Z * 0.003 - Y * 0.0007 for t in [0, 0.25, 0.55, 0.81, 1]],
            lambda u: 0.0015 * sin(pi * u),
            H,
            skin if k > 0 else blush,
            23,
            6,
        )
    center = cornea(0.485 - 0.046 * s, 0.554)[0] + F * 0.00045
    oval(
        center,
        X * 0.0065,
        Y * 0.00196,
        Z * 0.0065,
        finish("Ink", (0.084, 0.079, 0.067), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0034, Y * 0.00114, Z * 0.0037, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 32 + 8 * s + 0.163 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00127 * (1 - u),
            H,
            hair,
            6,
            4,
        )
    arc(
        [facepos(s * x, z, 1) for x, z in [(12, -99), (22, -95), (36, -99)]],
        lambda t: 0.00107 * sin(pi * t),
        H,
        fold,
        13,
        6,
    )
tube(
    lambda u: facepos(96 * u - 48, -143 - 0.0013 * (96 * u - 48) ** 2, 1.52),
    lambda u: 0.00093 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (31 + 92 * u), -4 + 4 * u + 12 * sin(pi * u), 2)
        arc(
            [v, v + F * 0.003, v + F * 0.006 + Z * 0.002 + X * s * 0.001],
            lambda u: 0.00057 * (1 - u),
            H,
            sable,
            6,
            4,
        )
for s in sides:
    p = facepos(s * 25, -89, 2)
    oval(p, 0.005 * X, 0.0016 * Y, 0.002 * Z, fold, H, 12, 6)
    arc(
        [
            facepos(s * x, z, 1.26)
            for x, z in [(38, -99), (43, -92), (42, -84), (37, -79)]
        ],
        0.00061,
        H,
        blush,
        12,
        5,
    )

knit = finish("Cured wool", (0.256, 0.116, 0.029))
red = finish("Signal", (0.391, 0.081, 0.021))
ash = finish("Lampblack", (0.029, 0.017, 0.014))
rope = finish("Flax", (0.239, 0.157, 0.107))
glass = finish("Smoke glass", (0.053, 0.036, 0.026), 0.561, 0.151)
blue = finish("Salt ice", (0.017, 0.057, 0.166), 0.219, 0.136, 0.317)
flame = finish("Whale oil", (0.999, 0.341, 0.031), 0.136, 0.291, 2.419)
glow = finish("Undertow", (0.269, 0.917, 0.411), 0.113, 0.227, 1.517)
nickel = finish("Sea green", (0.094, 0.171, 0.129), 0.467, 0.399)
boot = finish("Tar", (0.031, 0.029, 0.041), 0.271, 0.218)
for j in range(3):
    tube(
        lambda t: facepos(218 * t - 109, 87 + 16 * j + 6 * sin(t * 8), 1.7),
        lambda t: 0.00077 * sin(t * pi),
        H,
        fold,
        17,
        5,
    )
for s in sides:
    for j in range(3):
        tube(
            lambda t: facepos(s * (99 + t * 39), -14 - 8 * j - 13 * t, 2),
            lambda t: 0.00071 * sin(t * pi),
            H,
            blush,
            13,
            4,
        )
    arc(
        [
            facepos(s * x, z, 1.21)
            for x, z in [(44, -83), (57, -111), (74, -149), (78, -176)]
        ],
        0.00079,
        H,
        fold,
        13,
        4,
    )
oval(head + 0.059 * Y + 0.014 * Z, 0.113 * X, 0.093 * Y, 0.128 * Z, hair, H, 21, 16)
for s in sides:
    for i in range(29):
        a = rand(-0.317, 2.617)
        b = rand(0.123, 0.176)
        p = head + V((s * 0.044, 0.019 - 0.061 * cos(a), 0.089))
        q = head + V((s * 0.094, -0.101 * cos(a), 0.053))
        r = head + V((s * rand(0.117, 0.157), -0.081 * cos(a) + 0.031, -b))
        tube(
            lambda t: path([p, q, r], t)
            + V((s * 0.013 * sin(21 * t + a), 0.013 * cos(13 * t + a), 0))
            * sin(pi * t),
            lambda t: 0.0081 * (1 - t * 0.67),
            H,
            whisker if i % 3 else leather,
            19,
            5,
        )
    w = group(f"Braid.{s}")
    p = head + V((s * 0.101, -0.039, -0.046))
    q = head + V((s * 0.193, -0.247, -0.254))
    for j in range(3):
        tube(
            lambda t: p.lerp(q, t)
            + V(
                (
                    0.013 * cos(24 * t + j * 2.094),
                    0.016 * sin(t * 21 + j * 2.094),
                    0.011 * cos(27 * t + j * 2.094),
                )
            ),
            0.011,
            w,
            whisker if j == 1 else leather,
            31,
        )
    for j in range(3):
        ring(q + 0.013 * j * Z, 0.024 * X, 0.026 * Y, 0.005, w, brass, 17, 4)
    if s > 0:
        for j in range(19):
            d = p + V((rand(0.163, 0.459), rand(-0.094, 0.046), rand(-0.069, 0.161)))
            tube(
                lambda t: p.lerp(d, t)
                + V((0, 0.014 * sin(13 * t + j), 0.023 * cos(11 * t + j))),
                lambda t: 0.0043 * (1 - t),
                w,
                whisker if j % 2 else leather,
                23,
                4,
            )
c = head + 0.091 * Z


def cap(t, v):
    a = v * tau
    r = 0.133 * (1 - t**1.71) ** 0.584 + 0.004 * sin(55 * a)
    return c + V(
        (r * sin(a) - 0.033 * t, -r * cos(a) - 0.007, 0.143 * t - 0.014 * cos(3 * a))
    )


grid(
    21,
    127,
    lambda t, v: (cap(t, v), H, uv(391 + 33 * sin(v * tau), 102 - 61 * t)),
    panel,
)
for j in range(4):
    ring(
        c + (0.01 * j - 0.023) * Z - 0.006 * Y, 0.129 * X, 0.133 * Y, 0.008, H, knit, 49
    )
for s in sides:
    p = c + 0.047 * s * X - 0.136 * Y + 0.039 * Z
    ring(p, 0.047 * X, 0.038 * Z, 0.011, H, wood)
    ring(p - 0.011 * Y, 0.043 * X, 0.037 * Z, 0.004, H, brass)
    oval(p, 0.042 * X, 0.011 * Y, 0.037 * Z, glass, H, 21, 8)
    arc(
        [p, p + 0.077 * s * X + 0.065 * Y, c + 0.127 * s * X, c + 0.121 * Y],
        0.016,
        H,
        boot,
        21,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.251, 0.192, 0.999),
            (0.249, 0.197, 1.087),
            (0.159, 0.124, 1.279),
            (0.185, 0.145, 1.411),
            (0.211, 0.157, 1.519),
            (0.208, 0.138, 1.608),
            (0.196, 0.121, 1.683),
            (0.097, 0.098, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
    return V(
        (
            (1.39 * x + fold) * sin(a),
            -(1.49 * y + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(449 + 31 * sin(v * tau), 484 - 131 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V((0.059 * sin(tau * v), 0.007 - 0.059 * cos(tau * v), 0.246 * t - 0.306)),
        torso,
        (t, v),
    ),
    skin,
)


for i in range(5):
    ring(
        head - 0.159 * Z - 0.016 * i * Z,
        0.206 * X,
        0.206 * Y,
        0.027,
        torso,
        red if i % 3 else leather,
        37,
    )
w = group("Flag")
for i in range(5):
    p = head - 0.184 * Z + 0.111 * X - 0.191 * Y
    q = p + V((rand(0.491, 0.797), rand(0.141, 0.363), rand(-0.311, -0.097)))

    def scarf(t, v):
        return p.lerp(q, t) + V(
            (
                0.077 * sin(17 * v) * t * t,
                0.044 * sin(13 * t + i),
                0.079 * (v - 0.5) + 0.047 * cos(i + 7 * t),
            )
        )

    grid(21, 11, lambda t, v: (scarf(t, v), w, uv(469 + 33 * v, 282 + 18 * t)), panel)
w = group("Chest")
c = V((0.171, 0.327, 1.816))


def loop(t):
    a = t * pi
    return c + V((-0.309 * cos(a), -0.013 * sin(2 * a), 0.29 * sin(a)))


tube(loop, 0.051, w, copper, 37, 13)
for s in sides:
    p = c + 0.309 * s * X
    arc([p, p - 0.461 * Z], 0.051, w, copper)
    ring(p, 0.061 * X, 0.061 * Y, 0.014, w, brass)
    for j in range(4):
        ring(p - 0.111 * j * Z, 0.054 * X, 0.054 * Y, 0.009, w, nickel)
        arc(
            [p - 0.111 * j * Z, V((s * 0.139, 0.129, 1.636 - 0.101 * j))],
            0.024,
            w,
            wood,
        )
q = c + 0.473 * X
arc([q, c + 0.31 * X], 0.029, w, brass)
oval(q - 0.041 * Z, 0.071 * X, 0.079 * Y, 0.123 * Z, flame, w, 15, 9)
for j in range(7):
    a = j * tau / 7
    k = q + (0.084 * sin(a) * X + 0.084 * cos(a) * Y)
    arc([k - 0.179 * Z, k + 0.107 * Z], 0.008, w, brass)
    ring(q + (0.1 - 0.046 * j) * Z, 0.081 * X, 0.084 * Y, 0.009, w, brass)


def skirt(t, v):
    a = (v - 0.5) * 4.791
    r = 0.257 + 0.257 * t + 0.021 * sin(a * 23 + 7 * t)
    return V(
        (
            r * sin(a) - 0.114 * t * t,
            0.06 + r * cos(a),
            1.337 - 0.879 * t + 0.093 * sin(a * 7 + t) * t + 0.117 * t * sin(a),
        )
    )


def coatweight(t):
    return mix("Chest", "Wrap", ease((t - 0.066) / 0.341))


grid(
    33,
    79,
    lambda t, v: (
        skirt(t, v),
        coatweight(t),
        uv(169 + 59 * sin(tau * 4 * v), 761 + 436 * t),
    ),
    panel,
)
for j in range(16):
    tube(lambda t: skirt(t, j / 15), 0.006, coatweight, boot, 24)


def apron(t, v):
    a = (v - 0.5) * 1.437
    return V(
        (
            (0.274 + 0.073 * t) * sin(a),
            -(0.286 + 0.063 * t) * cos(a),
            1.473 - 0.746 * t + 0.039 * cos(7 * v),
        )
    )


def aw(t):
    return mix("Chest", "Hem", ease(t / 0.367))


grid(31, 37, lambda t, v: (apron(t, v), aw(t), uv(413 + 113 * v, 422 + 471 * t)), panel)
for j in range(4):
    t = 0.027 + j * 0.311
    tube(lambda v: apron(t, v), 0.011, aw(t), copper, 19)
    for i in range(8):
        bead(apron(t, i / 7) - 0.007 * Y, 0.01, aw(t), brass)
for s in sides:
    p = V((s * 0.171, -0.2, 1.609))
    arc(
        [p + 0.174 * Y + 0.071 * Z, p, apron(0.307, 0.5 + 0.49 * s)], 0.021, torso, wood
    )
    w = group(f"Tail.{s}")
    p = V((s * 0.267, -0.17, 1.091))
    oval(p, 0.083 * X, 0.093 * Y, 0.119 * Z, wood, w)
    ring(p - 0.021 * Y, 0.083 * X, 0.116 * Z, 0.008, w, leather)
    bead(p - 0.093 * Y, 0.014, w, brass)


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

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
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
        [0.153, 0.146, 0.131, 0.113, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(604 + 17 * sin(v * tau), 941 + 183 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(529 + 32 * sin(v * tau), 1228 + 137 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (413, 1339))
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
        [0.123, 0.129, 0.123, 0.116, 0.094, 0.078, 0.067, 0.055, 0.043],
        lambda u, v: uv(
            645 + 27 * sin(tau * v),
            402 + 171 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (623, 346))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(642, 513 if i < 0.55 else 551, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    w = group(f"Forearm.{s}")
    for i in range(23):
        c = sleeve(0.761 + rand(-0.094, 0.071), i / 23)
        oval(c, 0.033 * X, 0.034 * Y, 0.047 * Z, whisker if i % 3 else rope, w, 8, 5)
    w = group(f"Hand.{s}")
    p = ringp if s < 0 else pipe
    arc([h, p + 0.034 * Z, p], 0.044, w, ash)
    for j in range(4):
        q = p + (0.028 * j - 0.042) * X
        arc([q + 0.041 * Y, q + 0.046 * Z, q - 0.039 * Y + 0.017 * Z], 0.016, w, ash)
        arc(
            [
                q - 0.039 * Y + 0.017 * Z,
                q - 0.047 * Y - 0.019 * Z,
                q - 0.031 * Y - 0.029 * Z,
            ],
            0.014,
            w,
            skin,
        )
    arc(
        [h - 0.039 * s * X, p - 0.073 * s * X, p - 0.036 * s * X - 0.051 * Z],
        0.017,
        w,
        ash,
    )

w = group("Cage")
p = ringp - 0.081 * Z
ring(p, 0.084 * X, 0.081 * Z, 0.01, w, copper)
c = ringp - 0.391 * Z
for j in [-1, 1]:
    q = c + 0.191 * j * Z
    for i in range(3):
        ring(
            q + 0.011 * i * j * Z,
            0.113 * X,
            0.111 * Y,
            0.008,
            w,
            brass if i % 2 else copper,
        )
    oval(q + 0.036 * j * Z, 0.113 * X, 0.111 * Y, 0.037 * Z, copper, w, 9, 6)
for j in range(8):
    a = tau * j / 8
    d = X * sin(a) + Y * cos(a)
    q = c + 0.114 * d
    arc([q + 0.19 * Z, q - 0.191 * Z], 0.007, w, brass)
    if j not in (3, 4, 5):
        oval(q, 0.034 * X, 0.041 * Y, 0.196 * Z, blue, w, 6, 5)
        textile(
            q + 0.028 * d, 0.023 * X, 0.024 * Y, 0.166 * Z, w, (61 + j * 3, 451), 5, 5
        )
    p = c - 0.181 * Z + d * 0.064
    textile(
        p,
        0.063 * X,
        0.062 * Y,
        (0.109 + 0.041 * cos(13 * a)) * Z,
        w,
        (112 + j * 8, 599 + 4 * j),
        6,
        6,
    )
w = group("Oil")
oval(c - 0.044 * Z, 0.061 * X, 0.061 * Y, 0.096 * Z, flame, w)
for i in range(5):
    p = c + (0.021 * i - 0.042) * X
    arc(
        [p - 0.049 * Z, p + 0.091 * Z - 0.03 * X, p + (0.149 + 0.021 * sin(i)) * Z],
        lambda t: 0.023 * (1 - t),
        w,
        flame,
    )
w = group("Riser")
arc(
    [
        pipe + 0.061 * Z,
        pipe - 0.311 * Z,
        pipe - 0.383 * Z + 0.014 * X,
        nozzle + 0.107 * Z - 0.016 * X,
        nozzle,
    ],
    0.037,
    w,
    nickel,
    26,
    9,
)
for i in range(4):
    ring(pipe - 0.104 * i * Z, 0.041 * X, 0.041 * Y, 0.008, w, copper)
w = group("Burner")
for i in range(5):
    ring(
        nozzle - 0.016 * i * Z,
        (0.03 + 0.01 * i) * X,
        (0.03 + 0.01 * i) * Y,
        0.009,
        w,
        brass,
    )
for i in range(6):
    d = sin(i * tau / 6) * X + cos(i * tau / 6) * Y
    arc(
        [
            nozzle - 0.063 * Z + 0.071 * d,
            nozzle - 0.151 * Z + 0.069 * d,
            nozzle - 0.217 * Z,
        ],
        0.006,
        w,
        copper,
    )
bead(nozzle - 0.217 * Z, 0.017, w, brass)
w = group("Flame")
oval(nozzle - 0.137 * Z, 0.046 * X, 0.043 * Y, 0.059 * Z, glow, w)
for j in range(6):
    d = sin(j * tau / 6) * X + cos(j * tau / 6) * Y
    arc(
        [
            nozzle - 0.099 * Z,
            nozzle - 0.161 * Z + 0.021 * d,
            nozzle - 0.207 * Z + 0.024 * d,
        ],
        lambda t: 0.016 * (1 - t),
        w,
        glow,
    )
w = group("Cage")
for j in range(11):
    a = tau * j / 11
    d = X * sin(a) + Y * cos(a)
    q = c + 0.134 * d
    arc([q + 0.179 * Z, q - 0.174 * Z, q - 0.237 * Z - 0.034 * d], 0.004, w, brass)
    for s in sides:
        ring(q + 0.166 * s * Z, 0.026 * d.cross(Z), 0.029 * Z, 0.004, w, brass, 11, 5)

mesh.finish("Below the waterline")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(3, 19, 26, 46)
    focus = cue(11, 30, 36, 49)
    cast = cue(34, 50, 50.01, 81)
    settle = cue(52, 64, 75, 94)
    gleam = cue(27, 44, 55, 72)
    hit = beat("Hit", 0.012, 0.232, 0.291, 0.833)
    return_to_stance = beat("Hit", 0.223, 0.441, 0.57, 1)
    examine = beat("Victory", 0.031, 0.33, 0.716, 0.991)
    exchange = beat("Victory", 0.302, 0.537, 0.612, 0.859)
    kneel = beat("Yield", 0.012, 0.936)
    bow = beat("Yield", 0.391, 0.961)
    breath = sin(p)
    offset = V(
        (
            0.013 * breath
            + 0.052 * step * cos(p)
            - 0.032 * gather
            + 0.014 * cast
            + 0.072 * hit,
            -0.01 * breath + 0.039 * gather - 0.168 * cast + 0.063 * hit,
            -0.019
            - 0.011 * breath
            - 0.062 * step
            - 0.023 * step * cos(p * 2)
            - 0.019 * gather
            - 0.054 * cast
            - 0.093 * hit
            - 0.081 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.208 * cos(phase) * F + 0.086 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.211 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.079) * 1.9)))
    turn = Q(
        Z,
        0.028 * breath
        + 0.052 * step * sin(p)
        + 0.263 * gather
        + 0.291 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.197 * cast
        + 0.034 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.106
            + 0.071 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.367 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.109
            + 0.057 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.089 * exchange
            + 0.319 * bow,
        ),
    )
    key(
        "Wrap",
        Q(
            X,
            0.041 * breath
            + 0.194 * step
            + 0.153 * gather
            + 0.243 * cast
            + 0.183 * hit
            + 0.136 * examine
            + 0.113 * bow,
        ),
    )
    key(
        "Flag",
        Q(
            Y,
            0.081 * sin(p)
            + 0.167 * step
            - 0.261 * gather
            + 0.317 * cast
            - 0.237 * hit
            + 0.379 * examine
            + 0.146 * bow,
        ),
    )
    key(
        "Oil",
        Q(
            Y,
            0.211 * sin(2 * p)
            + 0.317 * step
            + 0.396 * focus
            - 0.287 * cast
            + 0.439 * hit
            + 0.516 * exchange
            - 0.276 * bow,
        ),
    )
    key("Riser", Q())
    key(
        "Burner",
        Q(
            Z,
            0.126 * sin(p)
            + 0.261 * step
            - 0.327 * focus
            + 0.226 * cast
            + 0.271 * hit
            - 0.431 * examine,
        ),
    )
    key(
        "Flame",
        Q(
            Y,
            0.149 * sin(2 * p)
            - 0.217 * gather
            + 0.361 * cast
            + 0.214 * hit
            + 0.419 * examine,
        ),
        -Z * (0.063 * gather + 0.164 * cast + 0.026 * hit + 0.041 * exchange),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Braid.{s}",
            Q(
                X,
                0.063 * cos(phase)
                + 0.116 * step
                - 0.166 * gather
                - 0.211 * cast
                + 0.141 * hit
                - 0.239 * exchange
                + 0.117 * bow,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.031
                    + 0.071 * sin(phase)
                    + 0.129 * step
                    + 0.213 * cast
                    + 0.117 * hit
                    + 0.131 * bow
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.587
                    + 0.019 * sin(phase)
                    + 0.271 * gather
                    - 0.149 * cast
                    + 0.193 * hit
                    - 0.196 * examine,
                    -0.379
                    + 0.124 * step * cos(p)
                    - 0.139 * gather
                    + 0.127 * cast
                    - 0.109 * hit
                    - 0.163 * examine,
                    1.994
                    + 0.031 * breath
                    - 0.231 * step
                    + 0.127 * gather
                    - 0.411 * cast
                    - 0.216 * hit
                    + 0.107 * examine
                    - 0.461 * bow,
                )
            )
            rotation = Q(
                Z,
                -0.113
                + 0.163 * sin(p)
                + 0.179 * gather
                - 0.116 * cast
                + 0.261 * hit
                - 0.171 * examine,
            )
            key(
                "Cage",
                rotation.inverted()
                @ Q(
                    X,
                    0.114 * sin(phase)
                    + 0.219 * step
                    - 0.371 * gather
                    + 0.219 * cast
                    + 0.169 * hit
                    - 0.143 * exchange
                    + 0.193 * bow,
                ),
            )
        else:
            target = h + V(
                (
                    0.039 * sin(phase)
                    + 0.117 * gather
                    - 0.327 * cast
                    + 0.114 * hit
                    - 0.219 * examine
                    - 0.079 * bow,
                    -0.027
                    + 0.151 * step * cos(p)
                    + 0.116 * gather
                    - 0.819 * cast
                    - 0.274 * hit
                    - 0.253 * examine
                    - 0.261 * bow,
                    0.071
                    + 0.031 * sin(p)
                    + 0.079 * step
                    + 0.261 * gather
                    + 0.196 * focus
                    + 0.327 * cast
                    + 0.151 * settle
                    + 0.243 * hit
                    + 0.363 * examine
                    + 0.081 * bow,
                )
            )
            rotation = Q(
                Z,
                0.081 * sin(phase)
                - 0.113 * gather
                + 0.249 * cast
                + 0.191 * hit
                - 0.133 * examine,
            ) @ Q(
                X,
                0.091 * breath
                + 0.434 * gather
                - 0.371 * focus
                - 1.479 * cast
                - 0.416 * settle
                - 0.411 * hit
                - 0.881 * examine
                + 0.196 * bow,
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.007
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.691 * X + 0.196 * Y - 0.713 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)


bake(rig, (116, 48, 94, 26, 112, 76), pose)
