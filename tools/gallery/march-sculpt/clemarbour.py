"""Clem Arbour • Bed carpenter. Blender 4.3 -- model.glb."""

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
    "Clem Arbour", bpy.data.armatures.new("Rivet Hospice")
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
rng = random.Random(16482)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.873))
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
    shoulder = V((s * 0.294, 0, 1.647))
    elbow = V((s * 0.433, 0.009, 1.316))
    wrist = V((s * 0.529, -0.234, 1.063)) if s < 0 else V((0.52, -0.386, 1.458))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
oak = arms[1][2] - 0.139 * Y - 0.019 * Z
palm = arms[-1][2] - 0.091 * Y - 0.047 * Z
door = oak - 0.077 * Y + 0.313 * Z - 0.031 * X
joint("Post", oak, oak + 0.449 * Z, "Hand.1")
joint("Door", door, door + 0.133 * Z, "Post")
joint(
    "Curl",
    head - 0.086 * X - 0.097 * Y - 0.044 * Z,
    head - 0.096 * X - 0.107 * Y - 0.137 * Z,
    "Head",
)
joint("Flask", chest + 0.149 * Y, chest + 0.314 * Y + 0.694 * Z, "Chest")
joint("Mantle", root + 0.191 * Y, root + 0.343 * Y - 0.673 * Z, "Root")
for j in range(5):
    p = palm + (j - 2) * 0.037 * X
    joint(f"Claw.{j}", p, p - 0.137 * Z, "Hand.-1")
for s in sides:
    p = head + 0.057 * s * X - 0.121 * Y + 0.011 * Z
    joint(f"Lens.{s}", p, p - 0.077 * Y, "Head")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/brass_ward/clem_arbour.png"
panel = mesh.front = paint(
    "Bed carpenter cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.246, 0.089, 0.053))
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
mm = 0.000533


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
    (-269, 84, -82, 113),
    (-246, 124, -51, 149),
    (-211, 141, -33, 166),
    (-151, 157, -20, 186),
    (-111, 162, -9, 197),
    (-77, 177, -1, 203),
    (-45, 176, 1, 208),
    (0, 167, 7, 211),
    (61, 176, 16, 216),
    (121, 181, 17, 223),
    (171, 174, 24, 191),
    (218, 146, 32, 163),
    (255, 99, 33, 108),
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
        44 * g(x, z - 12, 29, 71)
        + 51 * g(x - 4 * side, z + 49, 33, 57)
        + 49 * g(x, z + 81, 26, 19)
        + 36 * g(x - 36, z + 91, 29, 21)
    )
    brow = (
        32 * g(x - 78, z - 46 - 0.25 * (x - 65) + 7 * side, 66, 28)
        - 23 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        41 * g(x - 101, z + 48, 49, 39)
        - 14 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        37 * g(x, z + 143, 64, 37)
        + 14 * g(x - 16, z + 131, 17, 11)
        + 21 * g(x, z + 163, 36, 11)
    )
    chin = 22 * g(x, z + 229, 49, 32) - 12 * g(x, z + 191, 57, 11)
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
    p = np.full(x.shape + (3,), (0.557, 0.319, 0.237))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.469, 0.24, 0.16), 0.71)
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
    glaze(x, z + 56, 27, 54, (0.777, 0.379, 0.213), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.492, 0.227, 0.183), 1)
    glaze(x, z + 164, 42, 12, (0.563, 0.287, 0.209), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.69, 0.411, 0.287), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(73):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Old varnish", p, 0.613)


face = complexion()


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, (0.5 + x / 394, (z + 281) / 564)


grid(118, 137, portrait, face)

bronze = finish("Rivet", (0.411, 0.147, 0.037), 0.73, 0.23)
iron = finish("Moors", (0.076, 0.033, 0.017), 0.617, 0.257)
rust = finish("Stain", (0.176, 0.034, 0.009), 0.347, 0.469)
tint = finish("Green glass", (0.109, 0.146, 0.041), 0.417, 0.131)
tint2 = finish("Red glass", (0.214, 0.021, 0.006), 0.339, 0.121)
liquid = finish("Amber", (0.494, 0.081, 0.019), 0.224, 0.134, 0.67)
sky = finish("Home", (0.211, 0.439, 0.879), 0.126, 0.219, 1.37)
light = finish("Threshold", (0.911, 0.537, 0.134), 0.29, 0.153, 1.01)
oakwood = finish("Curl", (0.499, 0.214, 0.049))
ink = finish("Oil on linen", (0.131, 0.059, 0.036))
lip = facepos(0, -141, 9)
oval(lip, 0.024 * X, 0.009 * Y, 0.011 * Z, sable, H)
for j in range(8):
    p = lip + V(((j - 3.5) * 0.0053, -0.009, 0.004))
    oval(p, 0.0026 * X, 0.0019 * Y, 0.0041 * Z, floss, H, 8, 5)
for s in sides:
    p = facepos(s * 31, -99, 1)
    oval(p, 0.007 * X, 0.003 * Y, 0.003 * Z, fold, H)
    ear = pt(s * 163, 5, -69)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    for i in range(39):
        x = s * rand(14, 121)
        p = facepos(x, rand(-19, 93), 1)
        bead(p, rand(0.00074, 0.0026), H, blush if i % 3 else fold)
        p = facepos(s * rand(3, 76), rand(-188, -156), 4)
        q = p + V((rand(-0.011, 0.011), rand(-0.014, 0.003), rand(-0.031, -0.026)))
        arc(
            [p, p.lerp(q, 0.5) - 0.004 * Y, q],
            lambda t: 0.00156 * (1 - t),
            H,
            whisker if i % 3 else hair,
            8,
            4,
        )
    for i in range(23):
        q = head + V((s * 0.081, 0.017 + 0.023 * sin(i), rand(0.027, 0.103)))
        arc(
            [
                q - 0.026 * s * X,
                q + 0.033 * s * X - 0.016 * Y,
                q - 0.106 * Z + 0.021 * s * X,
            ],
            lambda t: 0.0021 * (1 - t),
            H,
            whisker,
            13,
            4,
        )
    c = head + 0.057 * s * X - 0.118 * Y + 0.012 * Z
    r = 0.054 if s < 0 else 0.039
    arc([c, c + 0.081 * Y, head + 0.103 * s * X + 0.096 * Y], 0.031, H, iron)
    for j in range(3):
        ring(c - 0.014 * j * Y, X * r, Z * r, 0.009, H, bronze if j == 2 else iron)
    w = group(f"Lens.{s}")
    oval(
        c - 0.031 * Y,
        0.906 * r * X,
        0.016 * Y,
        0.906 * r * Z,
        tint if s < 0 else tint2,
        w,
        33,
        13,
    )
    for i in range(14):
        bead(
            c - 0.036 * Y + r * (cos(tau * i / 14) * X + sin(tau * i / 14) * Z),
            0.003,
            w,
            brass,
        )
    bead(c - 0.047 * Y + 0.01 * Z - 0.012 * X, 0.004, w, pearl)
for i in range(3):
    tube(
        lambda t: facepos(117 * t - 58, 131 + 18 * i + 0.0049 * (61 - 124 * t) ** 2, 1),
        0.00071,
        H,
        fold,
        21,
        4,
    )
arc([head + V((s * 0.044, -0.133, 0.014)) for s in sides], 0.006, H, brass, 16)
p = head - 0.076 * X - 0.079 * Y - 0.054 * Z
oval(p, 0.049 * X, 0.049 * Y, 0.043 * Z, wood, H)
for i in range(9):
    q = p + V((0.036 - 0.006 * i, -0.037, -0.029 + 0.006 * i))
    arc([q - 0.004 * X, q + 0.003 * X + 0.009 * Z], 0.0019, H, floss, 5)
w = group("Curl")
for j in range(3):
    q = p + V((0.013 * j, -0.057, -0.017 * j))
    tube(
        lambda t: q + V((0.013 * cos(10 * t), -0.033 * t, 0.014 * sin(10 * t))),
        lambda t: 0.0039 * (1 - t * 0.617),
        w,
        oakwood,
        28,
        5,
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
            (1.31 * x + fold) * sin(a),
            -(1.37 * y + fold) * cos(a) - 0.017 - 0.018 * u,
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


for j in range(5):
    ring(
        head - 0.167 * Z - 0.011 * j * Z,
        0.146 * X,
        0.136 * Y,
        0.016,
        torso,
        iron if j % 2 else wood,
    )
for s in sides:
    p = V((0.181 * s, -0.172, 1.64))
    arc(
        [p + 0.266 * Y, p, p - 0.136 * Z, p - 0.249 * Z - 0.091 * Y], 0.027, torso, wood
    )
    ring(p - 0.176 * Z - 0.009 * Y, 0.033 * X, 0.037 * Z, 0.006, torso, brass)
    for j in range(6):
        bead(p - 0.026 * j * Z - 0.029 * Y, 0.007, torso, copper)
    p = V((s * 0.253, -0.091, 1.133))
    w = group(f"Tail.{s}")
    oval(p, 0.083 * X, 0.11 * Y, 0.163 * Z, wood, w)
    for j in range(3):
        p = p + 0.019 * Y
        tube(
            lambda t: p + t * V((0.026 * s, 0.021, 0.241 + j * 0.036)),
            0.013,
            w,
            iron,
            11,
        )
        oval(p + 0.229 * Z, 0.019 * X, 0.019 * Y, 0.066 * Z, leather, w)


def apron(t, v):
    a = (v - 0.5) * 1.946
    return V(
        (
            (0.211 + 0.139 * t) * sin(a),
            -0.081 - (0.169 + 0.084 * t) * cos(a) + 0.013 * sin(29 * v + 6 * t),
            1.484 - 0.719 * t + 0.089 * t * v + 0.054 * t * sin(11 * v),
        )
    )


def aw(t):
    return mix("Chest", "Hem", ease(t / 0.397))


grid(31, 61, lambda t, v: (apron(t, v), aw(t), uv(418 + 179 * v, 373 + 556 * t)), panel)
for v in [0.021, 0.977]:
    tube(lambda t: apron(t, v), 0.007, aw, leather, 27)
for i in range(3):
    t = 0.373 + 0.023 * i
    tube(lambda v: apron(t, v), 0.016, aw(t), wood, 37)
ring(apron(0.397, 0.5) - 0.027 * Y, 0.041 * X, 0.043 * Z, 0.006, waist, brass)
w = group("Hem")
p = apron(0.397, 0.796) - 0.029 * Y
arc([p, p + 0.036 * X - 0.337 * Z], 0.027, w, oakwood)
for j in range(23):
    c = p - 0.026 * Y + j * 0.0016 * X - 0.014 * j * Z
    arc([c, c + X * (0.017 if j % 4 else 0.029)], 0.0017, w, iron, 4, 4)
for j in range(7):
    p = apron(0.417, 0.121) - 0.021 * Y
    tube(
        lambda t: p + V((0.017 * cos(23 * t + j), 0.019 * sin(23 * t + j), -0.231 * t)),
        0.004,
        w,
        oakwood,
        37,
        5,
    )


def cloth(t, v):
    a = (v - 0.5) * 4.243
    r = 0.276 + 0.193 * t + 0.039 * sin(14 * a + 6 * t)
    return V(
        (r * sin(a), 0.034 + r * cos(a), 1.197 - 0.851 * t + 0.079 * t * cos(19 * a))
    )


w = group("Mantle")
grid(
    26,
    73,
    lambda t, v: (cloth(t, v), w, uv(776 + 17 * sin(v * tau), 563 + t * 191)),
    panel,
)
for j in range(11):
    tube(lambda t: cloth(t, j / 10), 0.007, w, ink, 21)
w = group("Flask")
c = V((-0.133, 0.21, 1.636))


def cage(a):
    return c + 0.36 * (X * sin(a) + Z * cos(a))


for i in range(3):
    tube(
        lambda t: cage(t * 3.591 - 1.97) + 0.031 * i * Y,
        0.019,
        w,
        bronze if i != 1 else iron,
        33,
    )
for i in range(9):
    a = 3.017 * i / 8 - 1.531
    p = cage(a)
    d = (p - c).normalized()
    u = d.cross(Y)
    oval(p, 0.071 * u, 0.039 * Y, 0.017 * d, bronze, w)
    oval(p + 0.077 * d, 0.041 * u, 0.041 * Y, 0.073 * d, liquid if i % 3 else tint, w)
    for j in range(3):
        ring(p + (0.121 + j * 0.017) * d, 0.026 * u, 0.031 * Y, 0.006, w, brass, 17, 5)
    arc([p, c], 0.009, w, iron)
for j in range(4):
    ring(c + 0.011 * j * Y, 0.093 * X, 0.093 * Z, 0.019, w, iron)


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
        [0.146, 0.14, 0.133, 0.116, 0.094, 0.095, 0.079, 0.072, 0.061],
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
    a, k, h = legs[s]
    w = group(f"Shin.{s}")
    for i in range(4):
        p = k.lerp(h, 0.096 + 0.249 * i)
        ring(p, 0.111 * X, 0.108 * Y, 0.017, w, iron)
        bead(p - 0.124 * Y, 0.017, w, bronze)
    for j in sides:
        arc([k + 0.109 * j * X, h + 0.099 * j * X], 0.013, w, leather)
        bead(k + 0.109 * j * X, 0.037, w, bronze)
    a, k, h = arms[s]
    w = group(f"Arm.{s}")

    def arm(t, v):
        r = 0.121 - 0.024 * t + 0.013 * sin(29 * t + 6 * v)
        return a.lerp(k, t) + r * (X * cos(v * tau) + Y * sin(v * tau))

    grid(
        26,
        29,
        lambda t, v: (arm(t, v), w, uv(674 + 29 * sin(v * tau), 277 + 96 * t)),
        panel,
    )
    oval(a, 0.133 * X, 0.137 * Y, 0.143 * Z, leather, w)
    for i in range(4):
        tube(lambda t: arm(0.157 + i * 0.147, t), 0.011, w, wood, 23)
    if s > 0:
        for j in range(16):
            q = a + V((rand(0.097, 0.214), rand(-0.119, 0.104), rand(-0.216, -0.061)))
            arc(
                [a + 0.106 * Z, q + 0.137 * Z, q],
                lambda t: 0.031 * (1 - t),
                w,
                whisker,
                13,
            )
    w = group(f"Forearm.{s}")
    d = (h - k).normalized()
    u = d.cross(X).normalized()
    v = u.cross(d)
    if s > 0:
        grid(
            21,
            19,
            lambda t, a: (
                k.lerp(h, t)
                + (0.116 - 0.043 * t + 0.016 * sin(31 * t))
                * (u * sin(tau * a) + v * cos(tau * a)),
                w,
                uv(732 + 14 * sin(tau * a), 319 + t * 64),
            ),
            panel,
        )
        oval(k, 0.117 * X, 0.113 * Y, 0.101 * Z, wood, w)
    else:
        for i in range(6):
            q = 0.069 * (u * sin(tau * i / 6) + v * cos(tau * i / 6))
            arc(
                [k + q, k.lerp(h, 0.543) + q * 1.1, h + 0.761 * q],
                0.014,
                w,
                bronze if i % 3 else iron,
                9,
            )
        p = k.lerp(h, 0.511)
        oval(p, 0.046 * u, 0.046 * v, 0.117 * d, liquid, w, 17, 8)
        for j in sides:
            ring(p + 0.089 * j * d, 0.047 * u, 0.047 * v, 0.009, w, brass)
    for t in [0.011, 0.041, 0.099, 0.821, 0.881, 0.946]:
        p = k.lerp(h, t)
        r = 0.103 - 0.039 * t
        ring(p, r * u, r * v, 0.019, w, iron if t < 0.9 else bronze)
        for i in range(7):
            bead(p + r * (u * sin(tau * i / 7) + v * cos(tau * i / 7)), 0.022, w, rust)
    w = group(f"Hand.{s}")
    if s < 0:
        arc([h, palm], 0.033, w, bronze)
        for i in range(5):
            q = palm + 0.037 * (i - 2) * X
            arc([h, q], 0.014, w, iron)
            w1 = group(f"Claw.{i}")
            r = q + V((0.012 * (i - 2), -0.039, -0.081))
            end = r + 0.061 * Y - 0.053 * Z
            arc([q, r, end], 0.009, w1, bronze)
            for p in [q, r, end]:
                bead(p, 0.016, w1, iron)
            arc(
                [end, end + 0.029 * Y + 0.021 * Z], lambda t: 0.01 * (1 - t), w1, copper
            )
    else:
        arc([h, oak + 0.074 * Y], 0.049, w, leather)
        for j in range(4):
            q = oak + (0.039 * j - 0.059) * Z
            arc(
                [
                    h,
                    q + 0.094 * X,
                    q + 0.041 * X - 0.089 * Y,
                    q - 0.036 * X - 0.087 * Y,
                ],
                0.019,
                w,
                wood,
                19,
            )
        arc(
            [h - 0.041 * X, oak - 0.091 * X, oak - 0.041 * X - 0.069 * Y + 0.03 * Z],
            0.017,
            w,
            leather,
        )

# Relief of the hospice road. The sky opens at the tiny door under the crown.
w = group("Post")


def post(t, v):
    r = 0.081 + 0.004 * sin(v * tau * 11)
    return oak + V((r * sin(v * tau), -r * cos(v * tau), 0.436 - t * 1.637))


grid(
    61,
    49,
    lambda t, v: (post(t, v), w, uv(833 + 47 * sin(v * tau), 116 + t * 1157)),
    panel,
)
for j in range(4):
    v = 0.25 * j
    tube(lambda t: post(t, v), 0.004, w, oakwood, 29)
for z in [-1.217, -0.968, -0.931, 0.423, 0.467]:
    p = oak + z * Z
    ring(p, 0.091 * X, 0.091 * Y, 0.017, w, leather)
    ring(p + 0.016 * Z, 0.093 * X, 0.093 * Y, 0.009, w, oakwood)
oval(oak + 0.533 * Z, 0.071 * X, 0.071 * Y, 0.071 * Z, leather, w)
for j in range(4):
    p = oak - 0.079 * Y - (0.219 + 0.176 * j) * Z
    arc(
        [
            p - 0.034 * X - 0.033 * Z,
            p - 0.034 * X + 0.029 * Z,
            p + 0.056 * Z,
            p + 0.034 * X + 0.029 * Z,
            p + 0.034 * X - 0.033 * Z,
        ],
        0.005,
        w,
        oakwood,
        21,
    )
    arc(
        [
            p - 0.009 * X - 0.026 * Z,
            p - 0.009 * X,
            p + 0.009 * X,
            p + 0.009 * X - 0.026 * Z,
        ],
        0.004,
        w,
        leather,
    )
    for i in range(3):
        arc(
            [
                p - 0.066 * X - 0.011 * Z,
                p - 0.009 * Y - 0.043 * Z - i * 0.016 * Z,
                p + 0.066 * X - 0.093 * Z,
            ],
            0.004,
            w,
            oakwood,
            11,
        )
p = door + 0.031 * X - 0.011 * Y
oval(p, 0.039 * X, 0.007 * Y, 0.061 * Z, sky, w, 19, 11)
for s in sides:
    arc(
        [p + 0.041 * s * X - 0.059 * Z, p + 0.041 * s * X + 0.041 * Z, p + 0.077 * Z],
        0.007,
        w,
        light,
        13,
    )
w = group("Door")
grid(
    11,
    14,
    lambda t, v: (
        p + V((0.081 * (v - 0.5), -0.017, 0.123 * (t - 0.5))),
        w,
        uv(826 + 43 * v, 633 - 71 * t),
    ),
    panel,
)
bead(p + 0.021 * X - 0.021 * Y, 0.007, w, bronze)
oval(oak - 1.206 * Z, 0.083 * X, 0.083 * Y, 0.016 * Z, leather, group("Post"))

mesh.finish("The door in the sky")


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
            - 0.067 * cast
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
        + 0.241 * cast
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
            0.173
            + 0.079 * breath
            - 0.247 * gather
            + 0.267 * cast
            - 0.271 * hit
            + 0.483 * examine
            - 0.171 * exchange,
        )
        @ Q(
            X,
            -0.137
            + 0.061 * cos(p)
            + 0.239 * focus
            + 0.164 * cast
            - 0.214 * hit
            - 0.117 * exchange
            + 0.337 * bow,
        ),
    )
    key(
        "Mantle",
        Q(
            X,
            0.041 * breath
            + 0.141 * step
            + 0.131 * gather
            + 0.223 * cast
            + 0.173 * hit
            + 0.166 * examine
            + 0.113 * bow,
        ),
    )
    key(
        "Flask",
        Q(
            Y,
            0.037 * sin(p)
            + 0.069 * step
            - 0.126 * gather
            + 0.187 * cast
            - 0.131 * hit
            + 0.176 * exchange
            + 0.116 * bow,
        ),
    )
    key("Post", Q())
    key(
        "Door",
        Q(
            Z,
            -0.051
            - 0.039 * cos(p)
            - 1.761 * cue(14, 37, 61, 84)
            - 0.411 * hit
            - 1.619 * examine
            - 0.341 * bow,
        ),
    )
    key(
        "Curl",
        Q(
            X,
            0.113 * sin(p)
            + 0.241 * step
            - 0.219 * gather
            + 0.191 * cast
            + 0.291 * hit
            - 0.214 * exchange
            + 0.119 * bow,
        ),
    )
    for j in range(5):
        key(
            f"Claw.{j}",
            Q(
                X,
                0.211 * sin(p + 0.717 * j)
                - 0.246 * step
                + 0.461 * gather
                - 0.739 * cast
                + 0.511 * hit
                - 0.684 * examine
                + 0.251 * bow,
            ),
        )
    for s, (a, k, h) in arms.items():
        phase = p + 0.813 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.046
                    + 0.031 * sin(phase)
                    + 0.134 * step
                    + 0.146 * cast
                    + 0.126 * hit
                    + 0.063 * bow
                ),
            ),
        )
        key(
            f"Lens.{s}",
            Q(
                Z,
                0.037 * cos(phase)
                + 0.043 * step
                + 0.196 * gather
                - 0.184 * cast
                - 0.143 * hit
                + 0.071 * examine
                - 0.091 * bow,
            ),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            target = V(
                (
                    0.487
                    + 0.039 * sin(p)
                    - 0.179 * cast
                    + 0.161 * hit
                    - 0.179 * examine,
                    -0.347
                    + 0.069 * step * cos(p)
                    + 0.193 * gather
                    - 0.639 * cast
                    - 0.131 * examine,
                    1.627
                    + 0.027 * sin(p)
                    + 0.041 * step
                    + 0.241 * gather
                    - 0.067 * cast
                    + 0.111 * hit
                    + 0.266 * examine
                    + 0.019 * bow,
                )
            )
            rotation = Q(Z, 0.053 * sin(p) + 0.181 * cast - 0.107 * gather) @ Q(
                X,
                0.071 * breath
                + 0.076 * step
                - 0.517 * gather
                + 1.507 * cast
                - 0.219 * hit
                + 0.117 * examine
                - 0.163 * bow,
            )
        else:
            target = h + V(
                (
                    0.023 * sin(phase)
                    + 0.217 * gather
                    - 0.146 * cast
                    + 0.124 * hit
                    + 0.197 * examine
                    + 0.079 * bow,
                    -0.046
                    + 0.139 * step * cos(p)
                    - 0.311 * gather
                    - 0.031 * cast
                    - 0.163 * hit
                    - 0.236 * examine
                    - 0.191 * bow,
                    0.041
                    + 0.051 * sin(p)
                    + 0.063 * step
                    + 0.419 * gather
                    + 0.204 * focus
                    + 0.061 * cast
                    + 0.164 * settle
                    + 0.217 * hit
                    + 0.526 * examine
                    + 0.137 * bow,
                )
            )
            rotation = Q(
                Z,
                -0.091 * breath
                + 0.216 * gather
                - 0.279 * cast
                + 0.141 * hit
                + 0.357 * examine,
            ) @ Q(
                X,
                0.047 * sin(p)
                - 0.771 * gather
                - 0.664 * focus
                + 0.347 * cast
                - 0.163 * hit
                - 0.713 * examine
                + 0.161 * bow,
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.007
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.681 * X + 0.261 * Y - 0.736 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)


bake(rig, (116, 48, 94, 26, 112, 76), pose)
