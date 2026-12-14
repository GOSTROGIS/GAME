"""Mirla Seton • Porter of the Ember Gate. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Mirla Seton", bpy.data.armatures.new("Porters of the Ember Gate")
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
rng = random.Random(69913)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.919))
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
    ankle = V((s * 0.208, 0.037 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.266, 0, 1.667 + 0.058 * s))
    elbow = V((s * 0.391, -0.053, 1.27))
    wrist = V((-0.393, -0.319, 1.056)) if s < 0 else V((0.287, -0.345, 1.42))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
basket = V((0, 0.297, 1.55))
joint("Basket", basket, basket - 0.386 * Z, "Chest")
joint("Quilt", basket + Y * 0.378 + 0.249 * Z, basket + Y * 0.39 - 0.126 * Z, "Basket")
joint(
    "Bell",
    basket + X * 0.293 + Y * 0.137,
    basket + X * 0.298 + Y * 0.137 - 0.119 * Z,
    "Basket",
)
joint("Pad", arms[1][0], arms[1][0] + X * 0.135, "Chest")
joint("Apron", V((0, -0.219, 1.216)), V((0, -0.269, 0.674)), "Root")
for s in sides:
    a = head + V((s * 0.106, 0.011, -0.077))
    joint(f"Drop.{s}", a, a - Z * 0.061, "Head")
for s in sides:
    h = arms[s][2]
    along = V(
        (s * 0.107, -0.901, -0.391) if s < 0 else (-0.23, -0.654, 0.703)
    ).normalized()
    across = (X - along * X.dot(along)).normalized()
    grip = h + along * 0.114 + along.cross(across) * s * 0.032
    joint(f"Handle.{s}", grip, grip + across * 0.073, f"Hand.{s}")


mesh.sculpt()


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
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.041
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


panel = mesh.front = weave("Verdigris wool", (0.186, 0.225, 0.204))
pad = weave("Vermilion", (0.572, 0.149, 0.088))
buff = weave("Ash canvas", (0.514, 0.416, 0.302))


def uv(x, y):
    return (x / 512, y / 512)


skin = finish("Copper", (0.183, 0.061, 0.033))
blush = finish("Ochre", (0.164, 0.048, 0.027))
fold = finish("Kohl brown", (0.029, 0.009, 0.006))
hair = finish("Twisted ebony", (0.012, 0.009, 0.008), rough=0.626)
tar = finish("Oilskin", (0.039, 0.026, 0.017))
welt = finish("Moss thread", (0.191, 0.147, 0.084))
golden = finish("Lichen gold", (0.494, 0.326, 0.118), 0.542, 0.417)
ash = finish("Pale ash", (0.463, 0.387, 0.312))
clay = finish("Pad binding", (0.174, 0.023, 0.011))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000535
boot_hide = weave("Oil-blackened leather", (0.194, 0.122, 0.078))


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


profiles = [
    (-281, 2, -118, 1),
    (-271, 54, -89, 108),
    (-243, 105, -67, 149),
    (-201, 142, -45, 172),
    (-163, 158, -27, 182),
    (-111, 174, -12, 198),
    (-72, 182, -1, 205),
    (-41, 189, 3, 212),
    (0, 181, 11, 209),
    (68, 179, 15, 218),
    (112, 176, 19, 216),
    (166, 171, 18, 207),
    (211, 151, 21, 172),
    (253, 104, 25, 119),
    (283, 1, 29, 1),
]


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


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
    side = x / 182
    x = abs(x)
    brow = (
        22 * g(x - 84, z - 39 - 13 * side, 65, 22)
        - 24 * g(x - 87, z, 52, 32)
        + 11 * g(x - 92, z + 4, 34, 19)
    )
    nose = (
        19 * g(x, z - 4, 26, 71) + 26 * g(x, z + 44, 29, 48) + 42 * g(x, z + 76, 37, 27)
    )
    nose += 24 * g(x - 39, z + 78, 19, 17) + 19 * g(x, z + 93, 16, 12)
    cheek = 31 * g(x - 119, z + 55, 51, 48) - 12 * g(x - 119, z + 144, 57, 47)
    lips = (
        27 * g(x, z + 146, 78, 44)
        + 14 * g(x - 23, z + 133, 34, 15)
        + 19 * g(x, z + 164, 51, 16)
    )
    lips -= 6 * g(x - 71 + 0.46 * (z + 141), z + 139, 6, 41)
    chin = 18 * g(x, z + 231, 69, 41) + 8 * g(x - 125, z + 187, 39, 36)
    return -(nose + brow + cheek + lips + chin) + 1.6 * side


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


# Hand-placed complexion fields, temple marks, nasolabial lines and
# the diagonal pale trace left in the bridge of her left brow.
def complexion():
    z, x = np.mgrid[-281:283:626j, -197:197:492j]
    p = np.full(x.shape + (3,), (0.476, 0.286, 0.196))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 116, z + 67, 53, 51, (0.586, 0.295, 0.184), 0.71)
    glaze(u - 98, z + 19, 49, 28, (0.24, 0.137, 0.108), 0.63)
    glaze(u - 85, z - 25, 57, 21, (0.19, 0.099, 0.074), 0.77)
    glaze(
        u - 84,
        z - 42 + 0.00142 * (u - 76) ** 2 - 0.063 * x,
        47,
        9,
        (0.052, 0.026, 0.018),
        0.94,
    )
    glaze(u - 82, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.52)
    glaze(u - 39, z + 83, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 53, (0.727, 0.434, 0.297), 0.486)
    glaze(u - 76 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.225, 0.11, 0.094), 0.642)
    glaze(x, z + 147, 69, 25, (0.312, 0.106, 0.078), 1)
    glaze(x, z + 164, 42, 12, (0.759, 0.387, 0.317), 0.84)
    glaze(x, z + 145 + 4 * np.cos(0.076 * x), 61, 4, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.239, 0.092, 0.047), 0.59)
    glaze(x, z + 232, 56, 29, (0.642, 0.397, 0.257), 0.63)
    for j in range(3):
        glaze(x, z - 74 - 19 * j + 0.0014 * x * x, 99, 2, (0.281, 0.133, 0.092), 0.51)
    glaze(x - 108 - 0.2 * z, z - 58, 4, 51, (0.802, 0.571, 0.41), 0.67)
    for j in range(153):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.45, 2.91)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Kiln freckles", p, 0.613)


face = complexion()


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, (0.5 + x / 394, (z + 281) / 564)


grid(139, 151, portrait, face)
for s in sides:
    ear = pt(s * 178, 6, -72)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.016 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)

    # Recess opaque eyelids into the brow, sample highlight separately.
    def lid(u, k):
        return facepos(
            s * (44 + 84 * u), -3 + 10 * u + k * (13 if k > 0 else 8) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.229, 0.179, 0.129)), s > 0)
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
    center = cornea(0.468, 0.558)[0] + F * 0.00045
    oval(center, X * 0.0075, Y * 0.0025, Z * 0.0076, eye, H, 21, 9)
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00074, H, pearl)
    for i in range(22):
        x = 31 + 4.24 * i
        z = 38 + 10 * s + 13 * sin(pi * i / 22) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00083 * (1 - u),
            H,
            hair,
            6,
            4,
        )
    arc(
        [facepos(s * x, z, 1) for x, z in [(19, -86), (33, -82), (48, -85)]],
        lambda t: 0.00213 * sin(pi * t),
        H,
        fold,
        13,
        6,
    )
tube(
    lambda u: facepos(138 * u - 69, -145 + 3 * sin(3 * pi * u), 1.52),
    lambda u: 0.00143 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (44 + 84 * u), -3 + 10 * u + 14 * sin(pi * u), 2)
        arc(
            [v, v + F * 0.003, v + F * 0.006 + Z * 0.002 + X * s * 0.001],
            lambda u: 0.00057 * (1 - u),
            H,
            sable,
            6,
            4,
        )


def cap(u, v):
    a = tau * v
    phi = (0.951 + 0.71 * (1 - cos(a)) + 0.037 * cos(9 * a)) * (1 - u)
    return head + V(
        (0.112 * sin(a) * sin(phi), 0.019 - 0.137 * cos(a) * sin(phi), 0.163 * cos(phi))
    )


grid(22, 69, lambda t, v: (cap(t, v), H, (t, v)), hair)
knot = head + V((0, 0.093, 0.137))
oval(knot, X * 0.111, Y * 0.095, Z * 0.082, hair, H, 27, 17)
for i in range(44):
    v = i / 44
    for s in sides:

        def twist(t):
            a = v + 0.081 * t + s * 0.005 * sin(42 * t)
            p = cap(0.72 * t, a)
            return (
                p + Z * 0.006 * (1 + s * cos(t * 42)) + V((0, 0.084 * t * t, 0.016 * t))
            )

        tube(
            twist,
            lambda t: 0.0064 + 0.0017 * sin(t * 36),
            H,
            hair if i % 8 else tar,
            38,
            6,
        )
for i in range(48):
    a = tau * i / 48
    tube(
        lambda t: knot
        + Z * 0.083 * cos(pi * t)
        + V((0.108 * sin(a + t * 3), 0.093 * cos(a + t * 3), 0.011 * sin(9 * t + i)))
        * sin(pi * t),
        0.007,
        H,
        hair if i % 7 else tar,
        27,
        5,
    )
for j in range(3):
    ring(
        knot - Z * (0.034 + 0.009 * j),
        0.103 * X,
        0.088 * Y,
        0.004,
        H,
        clay if j != 1 else golden,
        42,
    )
for s in sides:
    p = head + V((s * 0.105, 0.009, -0.076))
    ring(p, X * 0.026, Z * 0.037, 0.0042, group(f"Drop.{s}"), golden)
    bead(p + Z * 0.036, 0.007, H, brass)
    bead(p - Z * 0.039, 0.007, group(f"Drop.{s}"), brass)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.226, 0.183, 1.279),
            (0.269, 0.214, 1.411),
            (0.275, 0.214, 1.519),
            (0.294, 0.181, 1.608),
            (0.259, 0.153, 1.683),
            (0.119, 0.121, 1.726),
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
        uv(500 * v, 500 * u),
    ),
    panel,
)
grid(
    16,
    46,
    lambda t, v: (
        head
        + V(
            (
                (0.071 + 0.03 * (1 - t) ** 2) * sin(tau * v),
                0.015 - (0.071 + 0.021 * (1 - t) ** 2) * cos(tau * v),
                0.209 * t - 0.314,
            )
        ),
        torso,
        (t, v),
    ),
    skin,
)


# The waxed coat opens onto a padded scarf and raw canvas skirt.
def stock(u, v):
    a = tau * v
    r = 0.119 + 0.069 * (1 - u) + 0.013 * sin(a * 3 - 4 * u)
    return V(
        (
            r * sin(a),
            -0.022 - r * 0.811 * cos(a),
            1.63 + 0.142 * u - 0.034 * cos(a + 0.44),
        )
    )


grid(17, 51, lambda u, v: (stock(u, v), torso, (u, v)), buff)
for i in [0, 0.18, 0.91, 1]:
    tube(lambda v: stock(i, v), 0.006, torso, welt, 54)
for s in sides:
    for a in [0.066, 0.173, 0.904, 2.3]:
        tube(lambda t: jerkin(t, s * a, 0.004), 0.0036, jw, welt, 46, 5)
    for t in [0.329, 0.414, 0.494, 0.57]:
        c = jerkin(t, 0.197 * s, 0.016)
        bead(c, 0.009, jw(t), golden)
        arc([c, jerkin(t, 0, 0.019)], 0.006, jw(t), tar)

    # Short scalloped skirts, charred at the tips.
    def skirt(t, v):
        a = s * (0.094 + 0.174 * t + (pi - 0.091 - 0.171 * t) * v)
        r = 0.247 + 0.112 * t + 0.014 * sin(11 * a + t * 4)
        return V(
            (
                r * sin(a),
                -(r + 0.028) * cos(a) + 0.029 * t * t,
                1.169 - t * (0.349 + 0.067 * sin(a * 3 + 0.41) + 0.032 * sin(a * 7)),
            )
        )

    def sw(t, v):
        return mix("Root", f"Tail.{s}", ease(1.83 * t) * ease((1 - v) * 3.8))

    grid(28, 46, lambda t, v: (skirt(t, v), sw(t, v), (t, v)), panel, s > 0)
    for i in [0.046, 0.963, 1]:
        tube(
            lambda v: skirt(i, v),
            0.006,
            lambda v: sw(i, v),
            tar if i == 1 else welt,
            68,
        )
    for v in [0, 0.046, 0.379, 0.641]:
        tube(lambda t: skirt(t, v), 0.004, lambda t: sw(t, v), welt, 27)
for t in [0.224, 0.288]:
    tube(lambda v: jerkin(t, tau * v, 0.029), 0.023, jw(t), tar, 56, 8)
    for side in [-1, 1]:
        tube(
            lambda v: jerkin(t, tau * v, 0.042) + Z * side * 0.017,
            0.0034,
            jw(t),
            welt,
            56,
        )
    for i in range(21):
        bead(jerkin(t, tau * i / 21, 0.05), 0.0062, jw(t), golden)
c = jerkin(0.261, 0, 0.052)
ring(c, 0.054 * X, 0.039 * Z, 0.009, waist, golden, 12)
arc([c - X * 0.052, c + F * 0.019, c + X * 0.024], 0.0078, waist, brass)


def bib(t, v):
    return V(
        (
            (0.217 + 0.089 * t) * (v - 0.5),
            -0.276 - 0.075 * t - 0.011 * sin(15 * v + t * 5),
            1.144 - (0.402 + 0.084 * v + 0.021 * cos(v * 6)) * t,
        )
    )


w = group("Apron")
grid(29, 27, lambda t, v: (bib(t, v), w, (t, v)), buff)
for i in [0, 1]:
    tube(lambda t: bib(t, i), 0.005, w, tar, 26)
    tube(lambda v: bib(i, v), 0.006, w, tar, 32)
for j in range(7):
    c = bib(0.104, j * 0.128 + 0.117)
    arc(
        [c, bib(0.34, j * 0.128 + 0.115) + F * 0.017, bib(0.48, j * 0.128 + 0.117)],
        0.011,
        w,
        tar,
    )
    bead(c, 0.009, w, brass)
# Seven marks in rust-red thread count return journeys.
for i in range(7):
    tube(
        lambda t: bib(0.796 + 0.129 * t, 0.151 + i * 0.104 + 0.047 * t) + F * 0.006,
        0.0034,
        w,
        clay,
        9,
        5,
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
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(
        38,
        27,
        lambda u, v: (point(u, v), weights(u), patch(u, v)),
        panel if upper.startswith("Arm") else boot_hide,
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
        [0.127, 0.123, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(173 + 32 * sin(tau * v), 586 + 78 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(242 + 33 * sin(tau * v), 598 + 46 * u)),
        boot_hide,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (193, 615))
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
        [0.116, 0.108, 0.109, 0.094, 0.094, 0.078, 0.091, 0.072, 0.054],
        lambda u, v: uv(
            473 * v,
            440 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (62, 451))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(57, 438 if i < 0.55 else 492, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    # Banded forearms and hand wraps under the porter’s straps.
    for i in range(7):
        t = 0.636 + i * 0.049
        tube(
            lambda v: sleeve(t + 0.015 * sin(v * tau + i), v),
            0.012,
            sw(t),
            tar if i in [0, 1, 6] else welt,
            29,
        )
    for i in range(3):
        t = 0.181 + i * 0.137
        tube(
            lambda v: sleeve(t + 0.013 * sin(v * 2 * tau + i), v),
            0.008,
            group(upper),
            welt,
            35,
        )
    w = group(f"Hand.{s}")
    along = V(
        (s * 0.107, -0.901, -0.391) if s < 0 else (-0.23, -0.654, 0.703)
    ).normalized()
    across = (X - along.dot(X) * along).normalized()
    inward = along.cross(across) * s
    palm = h + 0.066 * along
    oval(palm, 0.061 * across, 0.036 * inward, 0.084 * along, skin, w, 21, 14)
    oval(
        palm - 0.013 * inward,
        0.065 * across,
        0.034 * inward,
        0.067 * along,
        tar,
        w,
        19,
        11,
    )
    for i in range(4):
        a = h + along * 0.107 + across * (i - 1.5) * 0.028
        points = [
            a - 0.024 * along,
            a + along * 0.034,
            a + 0.056 * along + inward * 0.027,
            a + 0.041 * along + inward * 0.064,
            a + along * 0.008 + inward * 0.059,
        ]
        arc(points, lambda t: 0.016 - 0.0041 * t, w, skin, 22, 8)
        for q in points[1:4]:
            bead(q, 0.0146, w, skin)
        bead(points[-1], 0.0112, w, blush)
    arc(
        [
            palm - across * 0.042 * s,
            palm - across * 0.069 * s + 0.036 * inward,
            palm + along * 0.032 - across * 0.048 * s + inward * 0.061,
            palm + along * 0.027 - across * 0.006 * s + inward * 0.064,
        ],
        lambda t: 0.022 - 0.007 * t,
        w,
        skin,
        18,
        9,
    )
    grip = palm + along * 0.048 + inward * 0.032
    w = group(f"Handle.{s}")
    for i in [-1, 0, 1]:
        tube(
            lambda t: grip
            + across * (t - 0.5) * 0.154
            + 0.008
            * (inward * cos(t * 26 + i * tau / 3) + along * sin(t * 26 + i * tau / 3)),
            0.0072,
            w,
            welt,
            29,
            5,
        )
    a0 = grip + across * 0.071
    b0 = grip - across * 0.071
    if s > 0:
        arc(
            [
                a0,
                a0 + X * 0.034 + Y * 0.046,
                arms[1][0] + F * 0.213 - Z * 0.038,
                arms[1][0] + V((-0.01, -0.231, 0.006)),
            ],
            0.014,
            lambda t: mix("Hand.1", "Pad", ease((t - 0.115) / 0.721)),
            welt,
            26,
            7,
        )
        arc(
            [
                b0,
                b0 - X * 0.042 + Y * 0.038,
                jerkin(0.394, 0.337, 0.034),
                jerkin(0.306, 0.202, 0.047),
            ],
            0.013,
            lambda t: mix("Hand.1", "Chest", ease((t - 0.135) / 0.705)),
            welt,
            24,
        )
    else:
        c = grip + Z * (-0.221)
        for d in [-1, 1]:
            arc(
                [
                    grip + across * 0.073 * d,
                    grip + X * 0.084 * d - Z * 0.062,
                    c + X * 0.041 * d,
                    c,
                ],
                0.011,
                w,
                welt,
                23,
            )
        ring(c, X * 0.041, Z * 0.047, 0.01, w, brass)
        bead(c - Z * 0.073, 0.028, w, golden)

# Twenty-six rows of willow splits interlaced around twenty-six uprights.
w = group("Basket")


def willow(t, v):
    a = tau * v
    r = 0.199 + 0.117 * t + 0.022 * sin(pi * t) + 0.006 * sin(11 * a + t * 4)
    return basket + V(
        (
            r * sin(a),
            0.149 + 0.048 * t - r * 0.787 * cos(a),
            -0.534 + 0.832 * t + 0.028 * sin(a + 0.37),
        )
    )


grid(30, 67, lambda t, v: (willow(t, v), w, (t, v)), tar)
for j in range(26):
    v = j / 26
    tube(lambda u: willow(u, v), 0.012, w, welt, 21, 6)
for j in range(26):
    t = (j + 0.568) / 26

    def strand(v):
        p = willow(t, v)
        return p + V((sin(v * tau), -cos(v * tau), 0)) * (
            0.011 + 0.011 * cos(v * 13 * tau + j * pi)
        )

    tube(strand, 0.0154, w, welt if j % 4 else wood, 106, 6)
for t in [0, 0.054, 0.426, 0.943, 1]:
    tube(lambda v: willow(t, v), 0.023, w, tar if t in [0.054, 0.426] else welt, 69, 7)
for j in range(26):
    c = willow(0.431, j / 26) + V((sin(tau * j / 26), -cos(tau * j / 26), 0)) * 0.023
    bead(c, 0.0087, w, brass)
for t in [0, 0.932]:
    c = basket + V((0, 0.149 + 0.048 * t, -0.531 + 0.83 * t))
    oval(
        c,
        (0.203 + 0.091 * t) * X,
        (0.165 + 0.076 * t) * Y,
        0.024 * Z,
        ash if t else tar,
        w,
        43,
        8,
    )
    if t:
        for j in range(58):
            a = j * 2.49
            r = 0.251 * sqrt((j + 1) / 59)
            q = c + V((r * sin(a), r * 0.816 * cos(a), 0.023 + rand(-0.017, 0.013)))
            oval(q, 0.046 * X, 0.038 * Y, 0.016 * Z, ash if j % 4 else welt, w, 9, 6)
for s in sides:
    a = willow(0.881, 0.189 * s)
    b = willow(0.07, 0.18 * s)
    arc([a, a + Y * 0.011 - Z * 0.125, b], 0.026, w, tar, 16)
    c = arms[s][0]
    points = [
        a,
        c + Y * 0.104 + Z * 0.104,
        c + Z * 0.124 - X * s * 0.064,
        c + F * 0.151 + Z * 0.027 - X * s * 0.049,
        jerkin(0.522, s * 0.669, 0.014),
        jerkin(0.327, s * 0.896, 0.027),
        b,
    ]
    arc(points, 0.024, torso, tar, 38, 7)
    arc(
        [p + X * s * 0.007 + Z * 0.029 + F * 0.014 for p in points],
        0.004,
        torso,
        welt,
        36,
    )
# The folded wedding quilt sits over the rim with a fringe of heavy tassels.
w = group("Quilt")


def quilt(t, v):
    return basket + V(
        (
            -0.193 + 0.312 * v + 0.034 * sin(t * 4),
            0.337 + 0.139 * sin(pi * 0.752 * t) + 0.026 * sin(15 * v + t * 2),
            0.351 - 0.421 * t * t + 0.022 * sin(7 * v) - 0.118 * (1 - t) ** 9,
        )
    )


grid(24, 29, lambda t, v: (quilt(t, v), w, (v, t)), buff)
for t in [0.748, 0.86, 0.938, 1]:
    tube(lambda v: quilt(t, v), 0.0059, w, clay, 32)
for i in range(9):
    v = (i + 0.53) / 9
    q = quilt(0.99, v)
    arc(
        [q, q - Z * 0.047, q - Z * 0.074 + Y * 0.013],
        lambda u: 0.008 + 0.006 * sin(u * pi),
        w,
        welt,
        9,
        6,
    )
    for j in range(3):
        arc(
            [
                quilt(0.227 + j * 0.156, v),
                quilt(0.317 + j * 0.156, v + 0.042),
                quilt(0.419 + j * 0.156, v),
            ],
            0.0038,
            w,
            clay,
            12,
            5,
        )
# A small bell rides the handle at the base of the carrying pad.
w = group("Bell")
p = basket + X * 0.293 + Y * 0.137
arc([p, p + X * 0.043 - Z * 0.077, p + X * 0.046 - Z * 0.142], 0.0067, w, brass)
c = p + X * 0.046 - Z * 0.135
oval(c, 0.043 * X, 0.043 * Y, 0.051 * Z, brass, w)
ring(c - Z * 0.024, 0.041 * X, 0.041 * Y, 0.007, w, golden)
bead(c - Z * 0.053, 0.015, w, golden)
# Woven red shoulder cushion, pinched along diagonal quilting channels.
w = group("Pad")
center = arms[1][0] + V((0.053, -0.016, 0.042))


def bolster(t, v):
    a = tau * v
    q = (0.016 + 0.984 * t) * 2.071
    channels = 0.5 + 0.5 * cos(6 * a + 23 * t) * cos(6 * a - 23 * t)
    r = 0.198 + 0.019 * channels + 0.011 * cos(4 * a)
    return center + V(
        (r * sin(q) * cos(a), r * 1.039 * sin(q) * sin(a), r * 0.884 * cos(q))
    )


grid(53, 87, lambda t, v: (bolster(t, v), w, (v, t)), pad)
for t in [0.846, 0.891, 0.963, 0.993]:
    tube(lambda v: bolster(t, v), 0.009, w, golden if t == 0.891 else clay, 73, 6)
for j in range(12):
    v = j / 12
    for s in sides:
        tube(lambda t: bolster(t * 0.862, v + s * t * 0.311), 0.0028, w, clay, 41, 5)
    for i in range(4):
        bead(bolster(0.21 + i * 0.203, v + (i % 2) * 0.0417), 0.0081, w, golden)
ring(center + Z * 0.185, 0.063 * X, 0.066 * Y, 0.009, w, tar)
oval(center + Z * 0.183, 0.049 * X, 0.045 * Y, 0.016 * Z, brass, w, 12, 7)
# A scalloped leather underside and a riveted clasp fix the harness
# to the pad. The upper loop flexes around this hard point.
grid(
    8, 49, lambda t, v: (bolster(0.999, v).lerp(center - Z * 0.046, t), w, (t, v)), tar
)
c = center + V((-0.063, -0.224, -0.036))
ring(c, 0.034 * X, 0.032 * Z, 0.0068, w, golden, 18)
oval(c + Y * 0.005, 0.038 * X, 0.012 * Y, 0.04 * Z, tar, w, 16, 9)
bead(c + F * 0.013, 0.011, w, brass)
for s in sides:
    q = c + Z * 0.024 * s
    bead(q + F * 0.006, 0.0053, w, golden)
for j in range(5):
    a = 1.12 + j * 0.176
    center = arms[1][0] + V((0.053, -0.016, 0.042))
    tube(
        lambda t: bolster(
            0.127 + 0.67 * t, 0.75 + 0.005 * sin(t * 9) + (j - 2) * 0.014
        ),
        0.0064,
        w,
        tar,
        21,
    )

mesh.finish("Porter of the Ember Gate")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 90, b / 90, c / 90, d / 90)

    step = float(name == "Move")
    gather = cue(3, 20, 28, 48)
    focus = cue(11, 29, 37, 51)
    cast = cue(32, 48, 48, 78)
    settle = cue(47, 61, 69, 88)
    gleam = cue(38, 48, 48, 58)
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
            -0.01 * breath + 0.061 * gather - 0.293 * cast + 0.063 * hit,
            -0.019
            - 0.011 * breath
            - 0.054 * step
            - 0.023 * step * cos(p * 2)
            - 0.046 * gather
            - 0.082 * cast
            - 0.093 * hit
            - 0.196 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.192 * cos(phase) * F + 0.079 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.211 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 1.947)))
    turn = Q(
        Z,
        0.054 * breath
        + 0.081 * step * sin(p)
        + 0.473 * gather
        - 1.07 * cast
        + 0.239 * hit
        + 0.267 * exchange,
    ) @ Q(
        X,
        0.026 * sin(p)
        - 0.118 * focus
        + 0.298 * cast
        + 0.082 * step
        - 0.277 * hit
        + 0.061 * return_to_stance
        + 0.231 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.062
            - 0.078 * breath
            - 0.27 * gather
            + 0.804 * cast
            - 0.258 * hit
            + 0.238 * examine
            - 0.496 * exchange,
        )
        @ Q(
            X,
            -0.027
            + 0.027 * sin(2 * p)
            + 0.037 * gather
            - 0.085 * cast
            + 0.17 * settle
            - 0.163 * hit
            + 0.172 * return_to_stance
            + 0.073 * examine
            + 0.329 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.512 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.027
                    + 0.014 * sin(phase)
                    + 0.096 * step
                    + 0.033 * kneel
                    + 0.083 * hit
                ),
            )
            @ Q(X, -0.017 + 0.013 * cos(phase) - max(0, clearance - 0.121) * 1.33),
        )
        start = chest + turn @ (a - chest)
        key(
            f"Drop.{s}",
            Q(
                X,
                0.067 * sin(phase)
                + 0.157 * step
                - 0.139 * gather
                + 0.287 * cast
                - 0.282 * settle
                + 0.247 * hit
                - 0.192 * bow,
            )
            @ Q(Y, s * 0.107 * sin(p) + 0.114 * cast),
        )
        if s == 1:
            shift = V(
                (
                    -0.024 * sin(p) + 0.047 * gather + 0.046 * cast + 0.034 * hit,
                    -0.013 * cos(p)
                    - 0.023 * focus
                    - 0.018 * cast
                    - 0.106 * hit
                    - 0.078 * examine,
                    0.019 * sin(p)
                    + 0.029 * step
                    + 0.037 * gather
                    - 0.081 * cast
                    - 0.054 * hit
                    + 0.084 * examine
                    - 0.138 * bow,
                )
            )
            target = chest + turn @ (h + shift - chest)
            rotation = (
                turn
                @ Q(
                    Z,
                    0.071 * sin(p)
                    + 0.209 * focus
                    - 0.115 * cast
                    + 0.298 * hit
                    - 0.173 * examine,
                )
                @ Q(X, 0.046 * sin(phase) + 0.244 * cast + 0.179 * hit - 0.117 * bow)
            )
            pole = X * 0.716 + Y * 0.185 - Z
        else:
            shift = V(
                (
                    0.018 * breath
                    - 0.092 * gather
                    + 0.078 * cast
                    + 0.084 * hit
                    + 0.156 * examine
                    + 0.253 * exchange
                    - 0.131 * bow,
                    0.137 * step * cos(p)
                    - 0.182 * gather
                    + 0.107 * cast
                    - 0.117 * hit
                    - 0.204 * examine
                    - 0.118 * exchange
                    - 0.183 * bow,
                    0.023 * sin(p)
                    + 0.071 * step
                    + 0.302 * gather
                    + 0.193 * focus
                    + 0.263 * cast
                    + 0.203 * hit
                    + 0.511 * examine
                    + 0.113 * exchange
                    - 0.106 * bow,
                )
            )
            target = chest + turn @ (h - chest) + shift
            rotation = (
                turn
                @ Q(
                    Y,
                    0.091 * sin(p)
                    + 0.146 * gather
                    - 0.36 * cast
                    - 0.32 * hit
                    + 0.544 * examine,
                )
                @ Q(
                    X,
                    0.083 * sin(phase)
                    - 0.375 * focus
                    + 0.209 * cast
                    - 0.154 * hit
                    - 0.986 * examine
                    + 0.138 * bow,
                )
            )
            pole = -X * 0.447 + Y * 0.211 - Z
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, turn @ pole)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        key(
            f"Handle.{s}",
            Q(
                X,
                0.032 * sin(phase)
                + 0.095 * step
                + 0.136 * gather
                - 0.127 * cast
                + 0.176 * hit
                + (0.849 if s < 0 else 0.116) * examine,
            ),
        )
    key(
        "Apron",
        Q(Y, 0.068 * breath + 0.174 * gather - 0.073 * cast + 0.161 * hit)
        @ Q(
            X, -0.039 - 0.015 * sin(p) - max(0, clearance - 0.087) * 1.87 - 0.142 * hit
        ),
    )
    key(
        "Pad",
        Q(Z, 0.027 * breath + 0.171 * gather - 0.052 * cast + 0.247 * hit)
        @ Q(
            Y,
            -0.024
            - 0.054 * sin(p)
            - 0.127 * step
            + 0.137 * focus
            - 0.12 * cast
            - 0.098 * examine
            + 0.204 * bow,
        ),
    )
    key(
        "Basket",
        Q(
            X,
            0.037
            + 0.018 * sin(p)
            + 0.141 * step
            - 0.168 * gather
            + 0.042 * cast
            - 0.172 * settle
            + 0.225 * hit
            - 0.187 * bow,
        )
        @ Q(
            Y,
            0.033 * sin(p)
            + 0.139 * step * cos(p)
            + 0.102 * gather
            - 0.147 * cast
            + 0.147 * hit,
        )
        @ Q(Z, 0.042 * sin(p) - 0.132 * focus + 0.219 * cast - 0.202 * settle),
    )
    key(
        "Quilt",
        Q(
            X,
            0.069
            + 0.031 * sin(p)
            + 0.107 * step
            + 0.093 * gather
            + 0.124 * cast
            + 0.169 * hit
            + 0.124 * examine,
        ),
    )
    key(
        "Bell",
        Q(
            X,
            0.074 * cos(p)
            + 0.226 * step * sin(p)
            + 0.38 * focus
            - 0.41 * cast
            + 0.496 * settle
            - 0.35 * hit,
        )
        @ Q(
            Y,
            0.146 * sin(p)
            + 0.261 * step
            - 0.247 * gather
            - 0.271 * cast
            + 0.161 * hit
            + 0.146 * bow,
        ),
    )


counts = dict(Idle=118, Move=46, Attack=90, Hit=26, Victory=108, Yield=76)
bake(rig, tuple(counts.values()), pose)
