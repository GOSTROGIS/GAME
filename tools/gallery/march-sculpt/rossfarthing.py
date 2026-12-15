"""Ross Farthing • Buyer of burnt oil. Blender 4.3 -- model.glb."""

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
    "Ross Farthing", bpy.data.armatures.new("Rushlight Post")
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
rng = random.Random(96993)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.946))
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
    ankle = V((s * 0.177, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.208, 0, 1.656))
    elbow = V((s * 0.463, -0.108, 1.312))
    wrist = V((s * 0.443, -0.399, 1.421)) if s < 0 else V((0.493, -0.319, 1.536))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[1][2] - 0.113 * Y
bulb = arms[-1][2] - 0.116 * Y + 0.129 * Z
reed = root + V((-0.299, -0.183, -0.139))
joint("Siphon", grip, grip + 0.317 * Z, "Hand.1")
joint("Drain", grip - 0.516 * Z, grip - 0.324 * Z, "Siphon")
joint("Flask", bulb, bulb + 0.174 * Z, "Hand.-1")
joint("Home", bulb, bulb + 0.113 * Z, "Flask")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
joint("Wick", reed, reed + 0.287 * Z, "Root")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/fen_post/ross_farthing.png"
panel = mesh.front = paint(
    "Buyer of burnt oil cloth", source if source.exists() else base / source.name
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
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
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


skin = finish("Soot shadow", (0.313, 0.136, 0.069))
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
mm = 0.000489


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
    (-281, 2, -81, 2),
    (-269, 97, -62, 131),
    (-243, 137, -41, 156),
    (-211, 169, -23, 183),
    (-151, 172, -16, 192),
    (-111, 181, -12, 197),
    (-77, 191, -9, 216),
    (-45, 189, 1, 221),
    (0, 181, 2, 219),
    (61, 184, 9, 218),
    (121, 176, 14, 206),
    (171, 158, 23, 182),
    (218, 123, 24, 144),
    (255, 87, 24, 101),
    (274, 49, 24, 63),
    (283, 2, 24, 2),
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
        38 * g(x, z - 12, 28, 63)
        + 49 * g(x - 11 * side, z + 49, 37, 54)
        + 63 * g(x, z + 79, 39, 34)
        + 41 * g(x - 43, z + 91, 32, 17)
    )
    brow = (
        51 * g(x - 78, z - 51 - 0.29 * (x - 65) + 13 * side, 66, 28)
        - 19 * g(x - 77, z, 49, 28)
        + 21 * g(x - 81, z + 5, 31, 17)
    )
    cheek = (
        61 * g(x - 109, z + 51, 51, 43)
        + 23 * g(x - 119, z + 131, 33, 49)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    z -= x * x * 0.0031 + 8 * side
    lips = (
        39 * g(x, z + 143, 73, 37)
        + 16 * g(x - 16, z + 131, 17, 11)
        + 17 * g(x, z + 163, 41, 11)
    )
    chin = 23 * g(x, z + 229, 61, 39) - 12 * g(x, z + 191, 57, 11)
    return (
        -(nose + brow + cheek + lips + chin)
        - 3 * side
        + 3 * g(x - 89, z + 37, 36, 8)
        + 4 * g(x, z - 119 + 9 * sin(x * 0.03), 98, 6)
    )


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
    p = np.full(x.shape + (3,), (0.419, 0.231, 0.159))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.451, 0.149, 0.081), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.149, 0.048, 0.021), 0.52)
    glaze(u - 71, z - 25, 57, 21, (0.154, 0.061, 0.026), 0.52)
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
    glaze(x, z + 56, 27, 54, (0.526, 0.167, 0.096), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.319, 0.101, 0.056), 1)
    glaze(x, z + 164, 42, 12, (0.471, 0.189, 0.111), 0.84)
    glaze(x, z + 143 - 0.0031 * x * x - 8 * x / 166, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.399, 0.216, 0.166), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(214):
        a, b = rand(-157, 157), rand(-90, 214)
        r = rand(0.87, 3.37)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    glaze(u - 97, z + 191, 107, 76, (0.032, 0.018, 0.013), 0.631)
    glaze(x, z + 119 - 0.003 * x * x, 69, 12, (0.013, 0.011, 0.006), 0.871)
    for j in range(3):
        glaze(
            x,
            z - 104 - 19 * j + 0.0019 * x * x + 7 * np.sin(x * 0.031),
            91,
            3,
            (0.157, 0.046, 0.017),
            0.467,
        )
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Lamp soot", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (24 if k > 0 else 14) * sin(pi * u), 3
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
    center = cornea(0.485 + 0.007 * s, 0.603)[0] + F * 0.00045
    oval(
        center,
        X * 0.008,
        Y * 0.00196,
        Z * 0.008,
        finish("Ink", (0.074, 0.021, 0.009), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0043, Y * 0.00114, Z * 0.0047, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 47 - 5 * s - 0.201 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.0021 * (1 - u),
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
    lambda u: facepos(
        96 * u - 48, -143 + 0.0031 * (96 * u - 48) ** 2 + 8 * (96 * u - 48) / 166, 1.52
    ),
    lambda u: 0.00127 * sin(pi * u),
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

oil = finish("Spent oil", (0.117, 0.032, 0.001), 0.211, 0.171)
fire = finish("Warm window", (0.964, 0.367, 0.021), 0.069, 0.187, 2.671)
ruff = finish("Ochre silk", (0.546, 0.271, 0.068), 0.137, 0.381)
horn = finish("Hornplate", (0.217, 0.126, 0.057), 0.571, 0.283)
bottle = finish("Bottle green", (0.017, 0.037, 0.021))
glass = finish("Windowglass", (0.339, 0.466, 0.464), 0.367, 0.139)
gilt = finish("Dream glass", (0.619, 0.233, 0.011), 0.147, 0.13, 0.416)
for m, a in [(glass, 0.41), (gilt, 0.374)]:
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Alpha"].default_value = a
    bs.inputs["Base Color"].default_value = (
        m.diffuse_color if m == glass else (0.619, 0.233, 0.011, 1)
    )
    bs.inputs["Metallic"].default_value = 0.287
    bs.inputs["Roughness"].default_value = 0.159
    m.surface_render_method = "DITHERED"
for s in sides:
    for j in range(189):
        x = rand(0, 143)
        z = rand(-243, -109)
        if x < 59 and z > -183:
            continue
        q = facepos(s * x, z, 1.69)
        arc(
            [q, q + F * 0.0018 - Z * rand(0.002, 0.007)],
            0.00081,
            H,
            grey if j % 7 == 0 else hair,
            4,
            4,
        )
    for j in range(37):
        x = 0.061 + j * 1.537
        q = facepos(s * x, -111 + 0.0031 * x * x, 3.6)
        arc(
            [
                q,
                q + 0.006 * s * X - 0.001 * Y - 0.003 * Z,
                q + 0.009 * s * X - 0.006 * Z,
            ],
            0.00161,
            H,
            hair,
            6,
            4,
        )
    ring(pt(178 * s, 1, -109), 0.009 * X, 0.016 * Z, 0.0021, H, brass)
    oval(pt(178 * s, 1, -156), 0.007 * X, 0.008 * Y, 0.009 * Z, pearl, H)


def box(c, x, y, z, w, m):
    for u, v, r in [(x, y, z), (y, z, x), (z, x, y)]:
        for s in sides:
            grid(
                2,
                2,
                lambda a, b: (c + u * (2 * a - 1) + v * (2 * b - 1) + s * r, w, (a, b)),
                m,
                s < 0,
            )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.251, 0.192, 0.999),
            (0.249, 0.197, 1.087),
            (0.259, 0.21, 1.279),
            (0.261, 0.197, 1.411),
            (0.257, 0.181, 1.519),
            (0.218, 0.149, 1.608),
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
        uv(479 + 31 * sin(v * tau), 541 - 211 * u),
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


def collar(t, v):
    a = v * tau
    r = 0.091 + 0.131 * t
    return V(
        (
            r * sin(a),
            -r * cos(a) - 0.014,
            1.721
            + 0.036 * t
            - 0.047 * cos(a)
            + 0.029 * sin(a * 39) * (0.236 + 0.764 * t),
        )
    )


grid(11, 341, lambda t, v: (collar(t, v), torso, (v, t)), ruff)
tube(lambda v: collar(1, v), 0.004, torso, linen, 341)
for j in range(5):
    for i in range(9):
        a = 0.227 * (i - 4) + 0.091 * (j % 2)
        t = 0.419 + 0.067 * j - 0.031 * abs(i - 4)

        def scale(u, v):
            d = a + 0.139 * (2 * v - 1)
            e = t + 0.121 * u - 0.027 * abs(v - 0.5) * 2
            return jerkin(e, d, 0.056 - 0.021 * u + 0.009 * j)

        grid(
            7,
            7,
            lambda u, v: (scale(u, v), torso, (u, v)),
            horn if (j + i) % 3 else brass,
        )
        tube(lambda v: scale(0, v), 0.003, torso, copper)
        bead(scale(0.531, 0.5), 0.007, torso, brass)
for i in range(3):
    tube(lambda v: jerkin(0.103 + 0.046 * i, v * tau, 0.036), 0.019, waist, tar, 67)
for j in sides:
    p = jerkin(0.137, 0, 0.067)
    arc(
        [p + 0.064 * j * X - 0.047 * Z, p + 0.064 * j * X + 0.047 * Z],
        0.009,
        waist,
        brass,
    )
    arc(
        [p - 0.064 * X + 0.046 * j * Z, p + 0.064 * X + 0.046 * j * Z],
        0.009,
        waist,
        brass,
    )
for s in sides:

    def coat(t, v):
        a = s * (pi * v + 0.31 * t * (1 - v))
        r = 0.271 + 0.157 * t + 0.011 * sin(23 * a)
        return root + V(
            (
                r * sin(a),
                -0.883 * r * cos(a),
                0.066 - 0.517 * t + 0.049 * sin(6 * a) * t,
            )
        )

    grid(
        23,
        73,
        lambda t, v: (
            coat(t, v),
            mix("Root", f"Tail.{s}" if v < 0.651 else "Wrap", ease(t)),
            uv(281 + 54 * sin(tau * v), 798 + 203 * t),
        ),
        panel,
        s < 0,
    )


def apron(t, v):
    return root + V(
        (
            (v - 0.5) * (0.43 + 0.141 * t),
            -0.247 - 0.091 * t + 0.061 * (v * 2 - 1) ** 2 + 0.016 * sin(v * 37 + t * 7),
            0.043 - 0.636 * t + 0.033 * t * sin(19 * v) + 0.147 * v * t,
        )
    )


grid(
    31,
    41,
    lambda t, v: (
        apron(t, v),
        mix("Root", "Hem", ease(t * 2)),
        uv(391 + 149 * v, 739 + 344 * t),
    ),
    panel,
)
for i in range(3):
    p = apron(0.546 + 0.147 * i, 0.337 + 0.166 * i)
    box(p - 0.017 * Y, 0.051 * X, 0.006 * Y, 0.041 * Z, group("Hem"), tar)
    for j in range(6):
        arc(
            [
                p + 0.018 * (j - 2.5) * X - 0.029 * Y + 0.033 * Z,
                p + 0.018 * (j - 2.5) * X - 0.029 * Y + 0.051 * Z,
            ],
            0.002,
            group("Hem"),
            welt,
        )
w = group("Wick")
for i in range(19):
    d = 0.049 * V((cos(i * 2.39), sin(i * 2.39), 0)) * rand(0.117, 1)
    q = reed + 2 * d + rand(0.177, 0.261) * Z
    arc([reed + d - 0.127 * Z, q], 0.009, w, ruff)
    arc([q, q + 0.024 * Z], 0.004, w, hair)
for j in sides:
    ring(reed + 0.077 * j * Z, 0.071 * X, 0.071 * Y, 0.011, w, leather)
for j in range(4):
    p = jerkin(0.149, 0.346 * j - 0.417, 0.054)
    arc([p, p - 0.137 * Z], 0.007, waist, leather)
    oval(p - 0.137 * Z, 0.037 * X, 0.037 * Y, 0.047 * Z, oil, waist)
    ring(p - 0.137 * Z, 0.039 * X, 0.039 * Y, 0.004, waist, brass)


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
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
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
        [0.093, 0.091, 0.085, 0.094, 0.094, 0.078, 0.067, 0.055, 0.043],
        lambda u, v: uv(
            348 + 14 * sin(tau * v),
            343 + 66 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (427, 457))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(337, 511 if i < 0.55 else 556, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    for i in range(12):

        def puff(t, v):
            u = t * 0.886 + 0.013
            off = (i + 0.771 * v + 0.327 * t) * tau / 12
            return (
                sleeve(u, off / tau)
                + V((sin(off), cos(off), 0)) * 0.049 * sin(t * pi * 2) ** 2
            )

        grid(
            27,
            6,
            lambda t, v: (puff(t, v), sw(t * 0.886 + 0.013), (t, v)),
            ruff if i % 2 else bottle,
        )
    for j in range(3):
        tube(lambda t: sleeve(0.891 + j * 0.031, t), 0.011, group(lower), linen, 31)
    if s > 0:
        arc([h, grip + 0.019 * Y, grip - 0.019 * X], 0.046, w, skin)
        for j in range(4):
            p = grip + Z * (0.026 * j - 0.039)
            arc(
                [
                    p + 0.036 * X,
                    p - 0.046 * Y,
                    p - 0.029 * X - 0.033 * Y,
                    p - 0.031 * X,
                ],
                0.014,
                w,
                skin,
            )
        arc(
            [
                h - 0.029 * X,
                grip - 0.039 * X + 0.046 * Z,
                grip - 0.013 * X + 0.026 * Z - 0.039 * Y,
            ],
            0.017,
            w,
            skin,
        )
    else:
        arc([h, bulb - 0.153 * Z], 0.047, w, skin)
        for i in range(4):
            x = (i - 1.5) * 0.029
            p = bulb + x * X
            arc(
                [
                    p - 0.161 * Z,
                    p - 0.09 * Y - 0.127 * Z,
                    p - 0.124 * Y - 0.083 * Z,
                    p - 0.137 * Y - 0.056 * Z,
                ],
                lambda t: 0.016 - 0.005 * t,
                w,
                skin,
                15,
            )
        arc(
            [
                h + 0.029 * X,
                bulb + 0.116 * X - 0.11 * Z,
                bulb + 0.139 * X - 0.043 * Z - 0.033 * Y,
            ],
            0.017,
            w,
            skin,
        )

w = group("Siphon")
c = grip + 0.349 * Z


def bend(t):
    return c + V((0.104 - 0.104 * cos(3.619 * t), 0, 0.116 * sin(3.619 * t)))


arc([grip - 1.229 * Z, c], 0.027, w, glass, 17, 16)
tube(bend, 0.027, w, glass, 34, 16)
tube(lambda t: bend(t) - 0.023 * Y, 0.002, w, pearl, 31)
arc([grip - 1.228 * Z - 0.024 * Y, c - 0.024 * Y], 0.00167, w, pearl)
for i in range(7):
    p = c - 0.253 * i * Z
    arc([p, p - 0.033 * Z], 0.033, w, brass)
    for s in sides:
        bead(p + s * 0.032 * X - 0.016 * Z, 0.007, w, copper)
w = group("Drain")
arc([grip - 0.641 * Z, grip - 0.369 * Z], 0.021, w, oil, 7, 13)
for i in range(7):
    bead(
        grip - 0.337 * Z + 0.024 * i * Z + rand(-0.011, 0.011) * X,
        rand(0.004, 0.009),
        w,
        oil,
    )
w = group("Flask")
oval(bulb, 0.14 * X, 0.14 * Y, 0.143 * Z, gilt, w, 36, 22)
arc([bulb + 0.127 * Z, bulb + 0.217 * Z], 0.031, w, brass)
for i in range(2):
    ring(bulb + (0.157 + 0.039 * i) * Z, 0.034 * X, 0.034 * Y, 0.007, w, copper, 26)
ring(bulb + 0.201 * Z + 0.031 * X, 0.029 * X, 0.029 * Z, 0.006, w, brass, 23)
arc(
    [
        bulb + V((0.084 * cos(t), -0.111, 0.084 * sin(t)))
        for t in [0.511, 0.933, 1.21, 1.431]
    ],
    0.003,
    w,
    pearl,
)
oval(bulb - 0.043 * Z, 0.129 * X, 0.122 * Y, 0.009 * Z, fire, w, 29, 11)
w = group("Home")
box(bulb - 0.009 * Z, 0.063 * X, 0.037 * Y, 0.031 * Z, w, wood)
for s in sides:
    p = bulb + s * 0.027 * Y + 0.046 * Z
    box(p, 0.071 * X, 0.027 * Y - 0.017 * s * Z, 0.004 * Z + 0.004 * s * Y, w, hair)
    for j in range(3):
        q = bulb + 0.039 * (j - 1) * X + 0.039 * s * Y
        box(q, 0.012 * X, 0.002 * Y, 0.014 * Z, w, fire)
        arc(
            [q + 0.003 * s * Y - 0.013 * Z, q + 0.003 * s * Y + 0.013 * Z],
            0.001,
            w,
            wood,
        )
box(bulb + 0.039 * X + 0.069 * Z, 0.009 * X, 0.009 * Y, 0.019 * Z, w, tar)
for s in sides:
    p = bulb + 0.093 * s * X
    arc([p - 0.047 * Z, p + 0.066 * Z], 0.003, w, tar)
    for j in range(5):
        arc(
            [p + 0.013 * j * Z, p + 0.013 * j * Z + 0.021 * Z + 0.016 * (-1) ** j * X],
            0.002,
            w,
            wood,
        )
mesh.finish("Other people’s homes")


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
        + 0.386 * gather
        - 0.403 * cast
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
            0.136
            + 0.094 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.457 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.173
            + 0.054 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.329 * examine
            - 0.147 * exchange
            + 0.319 * bow,
        )
        @ Q(
            Y, 0.179 - 0.051 * breath - 0.261 * gather - 0.137 * cast + 0.119 * examine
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
    key("Siphon", Q())
    key("Flask", Q())
    key(
        "Drain",
        Q(Z, 0.213 * breath),
        Z
        * (
            0.116 * sin(p)
            + 0.091 * step
            - 0.195 * gather
            + 0.481 * cast
            + 0.153 * hit
            + 0.391 * examine
        ),
    )
    key(
        "Home",
        Q(
            Z,
            0.211 * breath
            + 0.27 * step
            - 0.171 * gather
            + 0.361 * cast
            + 0.473 * hit
            + 1.739 * examine,
        ),
    )
    key(
        "Wick",
        Q(
            Y,
            0.026 * breath
            + 0.043 * step
            + 0.116 * gather
            - 0.184 * cast
            + 0.113 * hit
            + 0.119 * examine,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.031
                    + 0.061 * sin(phase)
                    + 0.133 * step
                    + 0.216 * cast
                    + 0.123 * hit
                    + 0.121 * bow
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            target = V(
                (
                    0.537
                    + 0.026 * sin(phase)
                    + 0.124 * gather
                    - 0.211 * cast
                    + 0.091 * hit
                    - 0.079 * examine,
                    -0.339
                    + 0.124 * step * cos(p)
                    + 0.314 * gather
                    - 0.784 * cast
                    - 0.121 * hit
                    - 0.091 * examine,
                    1.539
                    + 0.037 * sin(phase)
                    + 0.069 * step
                    + 0.179 * gather
                    - 0.127 * cast
                    - 0.057 * hit
                    + 0.127 * examine
                    - 0.062 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.027
                + 0.057 * sin(phase)
                + 0.287 * gather
                - 0.137 * cast
                - 0.227 * hit
                + 0.094 * examine,
            ) @ Q(
                X,
                0.067
                + 0.071 * breath
                + 0.09 * step
                - 0.731 * gather
                + 1.517 * cast
                + 0.211 * hit
                + 0.129 * examine
                + 0.071 * bow,
            )
        else:
            target = V(
                (
                    -0.473
                    + 0.038 * sin(phase)
                    + 0.176 * gather
                    - 0.107 * cast
                    + 0.091 * hit
                    + 0.219 * examine,
                    -0.431
                    + 0.147 * step * cos(p)
                    - 0.214 * gather
                    + 0.232 * cast
                    - 0.147 * hit
                    - 0.167 * examine
                    - 0.131 * bow,
                    1.417
                    + 0.067 * sin(p)
                    + 0.047 * step
                    + 0.117 * gather
                    - 0.183 * cast
                    + 0.119 * settle
                    + 0.147 * hit
                    + 0.203 * examine
                    + 0.187 * exchange
                    - 0.119 * bow,
                )
            )
            rotation = Q(
                Z,
                0.136 * sin(phase)
                - 0.119 * gather
                + 0.173 * cast
                + 0.118 * hit
                - 0.251 * examine,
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
