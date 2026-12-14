"""Hesk Runnel • Boiler tender. Blender 4.3 -- model.glb."""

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
    "Hesk Runnel", bpy.data.armatures.new("The Rivet Hospice")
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
rng = random.Random(24931)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.932))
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
    ankle = V((s * 0.184, 0.033 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.257, 0, 1.612))
    elbow = V((s * 0.389, -0.013, 1.344))
    wrist = V((-0.394, -0.341, 1.339)) if s < 0 else V((0.431, -0.346, 1.214))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
# The glass needle responds after the bellows. The work light can be
# raised to his ear without twisting the dial on its shoulder pin.
gauge = arms[-1][2] + F * 0.091
center = gauge + Z * 0.131 + F * 0.018
joint("Gauge", gauge, center, "Hand.-1")
joint("Needle", center, center + Z * 0.067, "Gauge")
joint("Stethoscope", gauge - Z * 0.083, gauge - Z * 0.376, "Gauge")
hub = arms[1][2] + F * 0.089
joint("Piston", hub, hub - Y * 0.232, "Hand.1")
joint("Carriage", hub + F * 0.162, hub + F * 0.344, "Piston")
for s in sides:
    p = hub + F * 0.224 + Z * s * 0.054
    joint(f"Grasper.{s}", p, p + F * 0.199, "Carriage")
    p = V((s * 0.159, 0.188, 1.274))
    joint(f"Pump.{s}", p, p + Z * 0.453, "Chest")
    p = V((s * 0.271, 0.287, 1.819))
    joint(f"Vane.{s}", p, p + Z * 0.218, f"Pump.{s}")
joint("Hammock", V((0, 0.38, 1.619)), V((0, 0.479, 0.715)), "Chest")
joint("Tube", V((0.092, 0.296, 1.362)), V((0.271, 0.34, 1.177)), "Chest")
joint("Apron", V((0, -0.18, 1.238)), V((0, -0.318, 0.547)), "Root")
joint(
    "Respirator", head + V((0, -0.071, -0.078)), head + V((0, -0.214, -0.226)), "Head"
)
joint("Tag", V((-0.19, -0.236, 1.259)), V((-0.23, -0.281, 1.002)), "Root")


mesh.sculpt()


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


panel = mesh.front = weave("Oxblood boiler suit", (0.283, 0.121, 0.081))
pad = weave("Pit fleece", (0.286, 0.219, 0.179))
buff = weave("Sacking", (0.616, 0.493, 0.334))
boot_hide = weave("Oiled apron", (0.141, 0.108, 0.09))


def uv(x, y):
    return (x / 512, y / 512)


skin = finish("Warmed copper", (0.426, 0.193, 0.116))
blush = finish("Ochre", (0.164, 0.048, 0.027))
fold = finish("Soot", (0.019, 0.009, 0.006))
hair = finish("Iron grey", (0.061, 0.043, 0.033), rough=0.684)
tar = finish("Coal rubber", (0.017, 0.017, 0.013))
welt = finish("Oil thread", (0.154, 0.099, 0.064))
golden = finish("Engraving", (0.494, 0.326, 0.118), 0.542, 0.417)
ash = finish("Pale ash", (0.463, 0.387, 0.312))
clay = finish("Boiler scale", (0.271, 0.045, 0.018), 0.087, 0.817)
gore = finish("Old blood", (0.113, 0.007, 0.004), 0.12, 0.38)
fresh = finish("Wet carmine", (0.269, 0.004, 0.002), 0.039, 0.261)
iron = finish("Pitted iron", (0.047, 0.052, 0.05), 0.631, 0.439)
tin = finish("Tarnished tin", (0.239, 0.253, 0.213), 0.631, 0.363)
oxide = finish("Verdigris", (0.031, 0.114, 0.094), 0.132, 0.812)
lens = finish("Amber sodium glass", (0.163, 0.061, 0.019), 0.047, 0.275)
green = finish("Petroleum glass", (0.026, 0.103, 0.093), 0.138, 0.247)
light = finish("Heater", (0.861, 0.162, 0.019), 0.069, 0.376, 0.791)
hot = finish("Window", (0.919, 0.419, 0.036), 0.032, 0.287, 1.291)
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000481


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
    (-281, 1, -143, 0.1),
    (-268, 88, -118, 89),
    (-242, 137, -87, 144),
    (-197, 158, -41, 181),
    (-149, 171, -28, 194),
    (-112, 178, -11, 201),
    (-72, 188, -3, 214),
    (-48, 191, 2, 221),
    (0, 184, 8, 214),
    (72, 178, 13, 218),
    (126, 176, 17, 214),
    (173, 165, 23, 196),
    (219, 147, 24, 173),
    (257, 112, 27, 134),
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
    skew = x / 184
    x = abs(x)
    nose = (
        25 * g(x, z + 11, 24, 79)
        + 38 * g(x, z + 57, 24, 49)
        + 63 * g(x, z + 93, 31, 24)
        + 27 * g(x - 34, z + 101, 19, 17)
    )
    brow = (
        26 * g(x - 79, z - 51, 63, 29)
        - 22 * g(x - 82, z, 49, 33)
        + 13 * g(x - 88, z + 2, 28, 19)
    )
    cheek = (
        36 * g(x - 123, z + 72, 61, 57)
        - 16 * g(x - 131, z + 134, 33, 41)
        + 11 * g(x - 91, z + 41, 57, 19)
    )
    lips = (
        19 * g(x, z + 153, 67, 54)
        + 9 * g(x - 19, z + 144, 26, 13)
        + 17 * g(x, z + 178, 53, 14)
    )
    lips -= 7 * g(x - 81 + 0.433 * (z + 153), z + 146, 8, 39)
    chin = (
        21 * g(x, z + 234, 63, 38)
        - 9 * g(x, z + 203, 52, 16)
        - 4 * g(x, z + 227, 9, 23)
    )
    return -(nose + brow + cheek + lips + chin) + skew * 3.61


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
    p = np.full(x.shape + (3,), (0.699, 0.459, 0.314))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 116, z + 67, 53, 51, (0.732, 0.307, 0.197), 0.71)
    glaze(u - 98, z + 19, 49, 28, (0.24, 0.137, 0.108), 0.63)
    glaze(u - 85, z - 25, 57, 21, (0.19, 0.099, 0.074), 0.77)
    glaze(
        u - 84,
        z - 42 + 0.00142 * (u - 81) ** 2 - 0.063 * x,
        47,
        9,
        (0.052, 0.026, 0.018),
        0.94,
    )
    glaze(u - 82, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.52)
    glaze(u - 38, z + 106, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 53, (0.777, 0.396, 0.214), 0.486)
    glaze(u - 81 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.225, 0.11, 0.094), 0.642)
    glaze(x, z + 158, 78, 25, (0.442, 0.166, 0.089), 1)
    glaze(x, z + 171, 42, 12, (0.717, 0.386, 0.278), 0.84)
    glaze(x, z + 158 + 0.123 * x - 0.0014 * x * x, 61, 4, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.239, 0.092, 0.047), 0.59)
    glaze(x, z + 232, 56, 29, (0.642, 0.397, 0.257), 0.63)
    glaze(u - 153, z + 97, 36, 66, (0.181, 0.136, 0.093), 0.367)
    glaze(x, z - 173, 191, 36, (0.361, 0.239, 0.141), 0.249)
    for j in range(6):
        glaze(
            x + 12 * j - 51,
            z - 88 - 17 * j + 0.0019 * (x - 31) ** 2,
            123,
            2.4,
            (0.327, 0.201, 0.139),
            0.69,
        )
    for j in range(113):
        a, b = rand(-172, 174), rand(-193, 157)
        r = rand(0.8, 4.1)
        glaze(x - a, z - b, r, r * 0.796, (0.211, 0.089, 0.041), rand(0.07, 0.61))
    p += noise.normal(0, 0.018, x.shape)[:, :, None]
    return pigment("Furnace freckles", p, 0.697)


face = complexion()


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, (0.5 + x / 394, (z + 281) / 564)


grid(134, 147, portrait, face)
for s in sides:
    ear = pt(s * 194, 6, -67)
    oval(ear, 0.018 * X, 0.018 * Y, 0.042 * Z, skin, H, 16, 12)
    ring(ear + s * 0.014 * X, Y * 0.015, Z * 0.034, 0.0046, H, skin)
    oval(ear + s * 0.017 * X - Y * 0.008, 0.006 * X, 0.007 * Y, 0.016 * Z, fold, H)
    for j in range(14):
        a = rand(113, 152)
        b = rand(-73, -45)
        arc(
            [facepos(s * (a + 0.6 * j), b, 2), facepos(s * (a + 0.6 * j), b - 9, 2)],
            0.00057,
            H,
            blush,
            4,
            4,
        )
    arc(
        [facepos(s * x, z, 1) for x, z in [(19, -99), (33, -101), (46, -103)]],
        lambda t: 0.0014 * sin(pi * t),
        H,
        fold,
        13,
        6,
    )
tube(
    lambda u: facepos(
        132 * u - 66, -158 - 0.123 * (132 * u - 66) + 0.0014 * (132 * u - 66) ** 2, 1.52
    ),
    lambda u: 0.0016 * sin(pi * u),
    H,
    fold,
    39,
    6,
)


# The hairline has burnt away under a cracked leather goggle strap.
def scalp(t, v):
    a = tau * v
    q = (0.267 + 0.974 * (1 - cos(a)) + 0.044 * cos(9 * a)) * (1 - t)
    return head + V(
        (0.094 * sin(q) * sin(a), 0.013 - 0.111 * sin(q) * cos(a), 0.139 * cos(q))
    )


grid(21, 53, lambda t, v: (scalp(t, v), H, (t, v)), hair)
for i in range(135):
    v = i / 135
    a = scalp(0.033, v)
    b = scalp(0.262, v + 0.022) + Z * 0.019
    end = scalp(0.138, v + 0.057) + Y * 0.039
    if 0.166 < v < 0.851:
        end += V((0.021 * sin(tau * v), 0.001, rand(-0.109, -0.027)))
    arc(
        [a, b, b + Y * 0.014, end],
        lambda t: 0.0037 * (1 - t**1.767),
        H,
        ash if i % 5 == 0 else hair,
        15,
        5,
    )
for i in range(2):
    ring(
        head + Z * (0.016 + i * 0.026) + Y * 0.014, X * 0.103, Y * 0.123, 0.017, H, tar
    )
for s in sides:
    # Recess a bright concentric lens in a different setting for each eye.
    c = head + V((s * 0.052, -0.094, 0.013 if s < 0 else 0.006))
    r = 0.047 if s < 0 else 0.039
    d = 0.039 if s < 0 else 0.019
    grid(
        8,
        29,
        lambda t, v: (c + V((r * cos(tau * v), -t * d, r * sin(tau * v))), H, (t, v)),
        tin if s < 0 else welt,
    )
    for j in range(3):
        ring(
            c + F * j * d * 0.5, r * X, r * Z, 0.0056, H, golden if j == 2 else iron, 31
        )
    p = c + F * d
    oval(
        p, r * 0.894 * X, 0.017 * Y, r * 0.893 * Z, lens if s < 0 else green, H, 29, 19
    )
    ring(
        p + F * 0.015, X * r * 0.381, Z * r * 0.381, 0.003, H, light if s < 0 else oxide
    )
    bead(p + F * 0.017, 0.009, H, hot if s < 0 else brass)
    oval(
        p + F * 0.016 - X * 0.01 + Z * 0.012,
        X * 0.007,
        0.003 * Y,
        0.0027 * Z,
        ash,
        H,
        11,
        7,
    )
    for j in range(12):
        a = tau * j / 12
        bead(
            p + V((r * sin(a), -0.005, r * cos(a))), 0.003, H, brass if j % 3 else oxide
        )
    ring(head + V((s * 0.109, 0.014, -0.021)), Y * 0.044, Z * 0.046, 0.011, H, welt, 28)
    oval(head + V((s * 0.113, 0.014, -0.021)), X * 0.014, Y * 0.041, Z * 0.046, tin, H)
    for i in range(63):
        x = rand(47, 144)
        z = rand(-226, -152)
        p = facepos(s * x, z, 2)
        arc(
            [p, p + V((0.003 * s, -0.004, -0.003)), p + V((0.001 * s, -0.005, -0.011))],
            lambda t: 0.0014 * (1 - t),
            H,
            hair if i % 4 else ash,
            5,
            4,
        )
    for i in range(44):
        x = rand(9, 44)
        z = rand(-144, -122)
        p = facepos(s * x, z, 2)
        q = facepos(s * 79, -164 + rand(-11, 7), 9)
        arc(
            [
                p,
                p + V((s * 0.011, -0.007, -0.0004)),
                q,
                q + V((s * 0.011, 0.001, -0.009)),
            ],
            lambda t: 0.0021 * (1 - t**3),
            H,
            hair if i % 5 else ash,
            11,
            5,
        )
# Half-mask hangs loose below the chin on two hinge pins.
w = group("Respirator")
p = head + V((0, -0.137, -0.151))
oval(p, X * 0.061, 0.043 * Y, 0.04 * Z, iron, w)
for s in sides:
    q = p + X * s * 0.047 + F * 0.016
    arc(
        [head + V((s * 0.089, -0.061, -0.036)), p + X * s * 0.079 + Z * 0.044, q],
        0.007,
        w,
        tar,
        15,
    )
    for i in range(5):
        ring(
            q + F * 0.009 * i, 0.029 * X, 0.03 * Z, 0.005, w, tin if i % 2 else tar, 18
        )
    oval(q + F * 0.035, X * 0.023, Y * 0.008, Z * 0.023, welt, w, 15, 9)
    for i in [-1, 0, 1]:
        arc(
            [
                q + F * 0.043 + X * i * 0.011 + Z * 0.016,
                q + F * 0.043 + X * i * 0.011 - Z * 0.016,
            ],
            0.003,
            w,
            tar,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.219, 0.181, 1.279),
            (0.267, 0.204, 1.411),
            (0.251, 0.197, 1.519),
            (0.275, 0.189, 1.608),
            (0.269, 0.163, 1.683),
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
    14,
    37,
    lambda t, v: (
        head
        + V((0.081 * sin(tau * v), 0.007 - 0.081 * cos(tau * v), 0.199 * t - 0.294)),
        torso,
        (t, v),
    ),
    skin,
)


# Red scale collects most heavily in the folds of the tin gorget.
def collar(t, v):
    a = v * tau
    r = 0.278 - 0.101 * t + 0.024 * cos(t * 7) + 0.004 * sin(a * 27)
    return V(
        (r * sin(a), -0.052 - r * 0.974 * cos(a), 1.578 + 0.226 * t - 0.106 * cos(a))
    )


grid(25, 87, lambda t, v: (collar(t, v), torso, (t, v)), tin)
for t in [0, 0.094, 0.51, 0.609, 0.932, 1]:
    tube(lambda v: collar(t, v), 0.0078, torso, welt if t in (0, 1) else iron, 72)
for j in range(33):
    v = j / 33
    for t in [0.167, 0.882]:
        bead(collar(t, v), 0.009, torso, golden if j % 6 else oxide)
for j in range(222):
    v = rand(0, 1)
    a = v * tau
    p = collar(rand(0.039, 0.983), v)
    r = rand(0.003, 0.017)
    oval(
        p,
        (X * cos(a) + Y * sin(a)) * r,
        (X * sin(a) - Y * cos(a)) * 0.003,
        Z * r * rand(0.431, 1.297),
        clay if j % 6 else oxide,
        torso,
        6,
        4,
    )
for s in sides:
    for j in range(2):

        def strap(t, v):
            a = s * (0.587 + 0.271 * t + (v - 0.5) * 0.191 + j * 0.179)
            return jerkin(0.266 + 0.616 * t, a, 0.023)

        def gw(t):
            return jw(0.266 + 0.616 * t)

        grid(23, 7, lambda t, v: (strap(t, v), gw(t), (t, v)), tar)
        for v in [0.03, 0.93]:
            tube(lambda t: strap(t, v), 0.0036, gw, welt, 25)
        for i in range(8):
            t = 0.134 + 0.093 * i
            bead(strap(t, 0.5), 0.006, gw(t), golden)

    # Coal-dusted skirts and a split oiled apron.
    def flank(t, v):
        a = s * (0.182 + 0.232 * t + (pi - 0.182 - 0.232 * t) * v)
        r = 0.236 + 0.086 * t + 0.016 * sin(12 * a + t * 4)
        return V(
            (
                r * sin(a),
                -r * cos(a) + 0.041 * t,
                1.222 - (0.477 + 0.038 * sin(a * 7 + t) + 0.114 * v) * t,
            )
        )

    def wf(t, v):
        return mix("Root", f"Tail.{s}", ease(t * 2.71) * ease((1 - v) * 2.67))

    grid(21, 47, lambda t, v: (flank(t, v), wf(t, v), (t, v)), pad, s > 0)
    for v in [0, 0.027, 0.293, 0.432, 0.481, 0.726]:
        tube(lambda t: flank(t, v), 0.004, lambda t: wf(t, v), tar, 23)
    for t in [0.917, 1]:
        tube(lambda v: flank(t, v), 0.006, lambda v: wf(t, v), tar, 56)
    for i in range(15):
        bead(flank(0.958, i / 15), 0.007, wf(0.958, i / 15), welt)


def apron(t, v):
    return V(
        (
            (v - 0.5) * (0.399 + 0.128 * t),
            -0.312 - 0.057 * t - 0.018 * cos(18 * v + t),
            1.232 - t * (0.604 + 0.051 * sin(pi * v) + 0.029 * sin(v * 6)),
        )
    )


w = group("Apron")
grid(27, 32, lambda t, v: (apron(t, v), w, (t, v)), boot_hide)
for t in [0.061, 0.91, 0.977]:
    tube(lambda v: apron(t, v), 0.004, w, welt, 32)
for v in [0.031, 0.092, 0.901, 0.967]:
    tube(lambda t: apron(t, v), 0.004, w, welt, 31)
for j in range(83):
    u = rand(0.257, 0.887)
    v = rand(0.523, 0.916)
    p = apron(u, v)
    r = rand(0.0021, 0.015)
    oval(
        p - F * 0.001,
        X * r,
        Y * 0.003,
        Z * r * rand(0.881, 2.616),
        fresh if j % 6 == 0 else gore,
        w,
        6,
        4,
    )
for j in range(4):
    t = 0.217 + j * 0.041
    tube(lambda v: jerkin(t, v * tau, 0.051), 0.022, jw(t), tar, 61)
    for i in range(23):
        bead(jerkin(t, i * tau / 23, 0.072), 0.007, jw(t), tin if i % 3 else oxide)
p = V((0, -0.313, 1.229))
for s in sides:
    arc(
        [p + X * s * 0.073 + Z * 0.039, p + X * s * 0.073 - Z * 0.039],
        0.008,
        waist,
        golden,
    )
    arc(
        [p - X * 0.073 + Z * s * 0.039, p + X * 0.073 + Z * s * 0.039],
        0.008,
        waist,
        golden,
    )
arc([p - X * 0.076, p], 0.007, waist, golden)
w = group("Tag")
p = V((-0.19, -0.236, 1.259))
for s in sides:
    arc(
        [p, p + X * s * 0.021 - Y * 0.093 - Z * 0.117, p - Y * 0.113 - Z * 0.194],
        0.004,
        w,
        golden,
    )
p += F * 0.113 - Z * 0.194
oval(p, X * 0.048, Y * 0.009, Z * 0.064, tin, w, 15, 8)
for i in range(7):
    p0 = p + F * 0.009 + X * (i - 3) * 0.009
    arc([p0 - Z * 0.012, p0 + Z * 0.011], 0.001, w, tar)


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
        [0.096, 0.087, 0.089, 0.094, 0.094, 0.078, 0.069, 0.067, 0.049],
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

    # Riveted forearm guards, flax bands, tool-burnt gloves.
    for j in range(7):
        t = 0.641 + j * 0.047
        tube(
            lambda v: sleeve(t + 0.009 * sin(tau * v + j), v),
            0.017,
            sw(t),
            buff if j % 2 else tar,
            26,
            6,
            lambda u, v: (u, v),
        )
    for t in [0.173, 0.266, 0.344, 0.634, 0.914]:
        tube(lambda v: sleeve(t, v), 0.012, sw(t), iron, 29)
        for i in range(9):
            bead(sleeve(t, i / 9), 0.014, sw(t), welt)

    def shoulder(t, v):
        a = tau * v
        q = 0.114 + 2.144 * t
        return arms[s][0] + V(
            (
                s * 0.14 * sin(q) * sin(a) + s * 0.071 * t,
                -0.151 * sin(q) * cos(a),
                0.116 * cos(q) - 0.067 * t - 0.016 * sin(5 * a) * t,
            )
        )

    grid(16, 37, lambda t, v: (shoulder(t, v), group(upper), (t, v)), iron, s > 0)
    for t in [0.417, 0.832, 1]:
        tube(lambda v: shoulder(t, v), 0.007, group(upper), welt, 41)
    for i in range(15):
        bead(shoulder(0.924, i / 15), 0.009, group(upper), golden)
    w = group(f"Hand.{s}")
    c = gauge if s < 0 else hub
    oval(h + F * 0.063 + X * s * 0.019, 0.049 * X, 0.078 * Y, 0.066 * Z, tar, w, 19, 13)
    oval(
        h + F * 0.052 + X * s * 0.043, 0.044 * X, 0.064 * Y, 0.061 * Z, welt, w, 17, 12
    )
    for i in range(4):
        p = c + (i - 1.5) * Z * 0.03
        pts = [
            p + X * s * 0.039 + Y * 0.037,
            p + X * s * 0.059 - Y * 0.013,
            p + X * s * 0.024 + F * 0.043,
            p - X * s * 0.017 + F * 0.041,
            p - X * s * 0.032 + F * 0.013,
        ]
        arc(pts, lambda t: 0.017 - 0.003 * t, w, tar, 19, 9)
        for q in pts[1:4]:
            bead(q, 0.016, w, welt)
            arc(
                [q + F * 0.014 + Z * 0.012, q + F * 0.017, q + F * 0.014 - Z * 0.009],
                0.0014,
                w,
                tar,
                7,
                4,
            )
        ring(pts[2], Y * 0.017, Z * 0.016, 0.003, w, iron)
    arc(
        [
            h,
            c + Y * 0.038 - X * s * 0.018 + Z * 0.021,
            c + Y * 0.007 - X * s * 0.046 + Z * 0.053,
            c - X * s * 0.029 + Z * 0.069 + F * 0.021,
        ],
        lambda t: 0.027 - 0.009 * t,
        w,
        tar,
        19,
        9,
    )

# The listening glass. Marks close up above redline.
w = group("Gauge")
arc([gauge - Z * 0.12, gauge, center], 0.023, w, tar, 13, 9)
for z in [-0.104, -0.076, 0.069]:
    ring(gauge + Z * z, X * 0.032, Y * 0.032, 0.005, w, golden)
oval(center, 0.104 * X, 0.044 * Y, 0.104 * Z, iron, w, 28, 14)
p = center + F * 0.046
oval(p, 0.093 * X, 0.008 * Y, 0.093 * Z, buff, w, 25, 9, uv(63, 71))
for r in [0.091, 0.106]:
    ring(p, X * r, Z * r, 0.008, w, golden, 33)
for j in range(28):
    a = -2.1 + 4.2 * (j / 27) ** 0.797
    n = X * sin(a) + Z * cos(a)
    q = p + F * 0.009
    arc(
        [q + n * (0.056 if j % 5 == 0 else 0.071), q + n * 0.084],
        0.0023,
        w,
        tar if j < 21 else fresh,
        5,
    )
    if j % 5 == 0:
        bead(q + n * 0.049, 0.0036, w, welt)
w = group("Needle")
arc(
    [p + F * 0.014 - Z * 0.017, p + F * 0.014 + Z * 0.077],
    lambda t: 0.0061 * (1 - t * 0.816),
    w,
    clay,
)
bead(p + F * 0.019, 0.009, w, golden)
w = group("Stethoscope")
q = gauge - Z * 0.324 + X * 0.041
arc(
    [gauge - Z * 0.088, gauge - X * 0.069 - Z * 0.211, q, q + X * 0.043 + Z * 0.124],
    0.009,
    w,
    tar,
    26,
)
oval(q + X * 0.043 + Z * 0.124, X * 0.037, Y * 0.016, Z * 0.036, tin, w)
ring(q + X * 0.043 + Z * 0.124 + F * 0.013, 0.034 * X, 0.034 * Z, 0.006, w, welt)
# A three-bellows pump rides in a pair of ribbed housings. The sleeper
# slings his hammock between the valves on the reverse.
for s in sides:
    w = group(f"Pump.{s}")
    p = V((s * 0.159, 0.261, 1.256))
    arc([p, p + Z * 0.531], 0.141, w, iron, 12, 27)
    for i in range(8):
        q = p + Z * (0.059 + 0.059 * i)
        ring(q, 0.147 * X, 0.144 * Y, 0.018, w, welt if i % 2 else tar, 31)
        for j in range(7):
            a = tau * j / 7
            bead(q + V((0.162 * sin(a), 0.162 * cos(a), 0)), 0.008, w, tin)
    for j in [0, 0.528]:
        oval(p + Z * j, X * 0.144, Y * 0.144, Z * 0.093, tin, w, 21, 11)
        ring(p + Z * j, 0.154 * X, 0.154 * Y, 0.017, w, brass, 32)
    q = p + Z * 0.562
    arc(
        [q, q + Z * 0.096 + X * s * 0.043, q + Z * 0.121 + X * s * 0.113],
        0.044,
        w,
        welt,
        14,
        11,
    )
    w = group(f"Vane.{s}")
    q += X * s * 0.112 + Z * 0.081
    arc([q, q + Z * (0.296 if s < 0 else 0.191)], 0.049, w, iron, 13, 13)
    for i in range(5 if s < 0 else 3):
        ring(q + Z * (0.067 + i * 0.049), X * 0.052, Y * 0.052, 0.008, w, brass, 22)
    q += Z * (0.296 if s < 0 else 0.191)
    oval(q, X * 0.052, Y * 0.051, Z * 0.023, light, w, 13, 7)
    for i in range(7):
        a = tau * i / 7
        v = q + V((0.056 * sin(a), 0.056 * cos(a), 0))
        arc([v, v + Z * 0.043, q + Z * 0.061], 0.006, w, tin, 11)
    bead(q + Z * 0.051, 0.029, w, welt)
w = group("Tube")
arc(
    [
        V((0.136, 0.411, 1.42)),
        V((0.283, 0.463, 1.324)),
        V((0.452, 0.331, 1.244)),
        V((0.413, 0.206, 1.013)),
        V((0.177, 0.221, 1.138)),
    ],
    0.029,
    w,
    tar,
    36,
    9,
)
w = group("Hammock")


def canvas(t, v):
    return V(
        (
            (v - 0.5) * (0.611 + 0.093 * t),
            0.448 + 0.061 * t + 0.023 * sin(21 * v + t * 3),
            1.732
            - 0.147 * sin(pi * v)
            - t * (0.494 + 0.11 * sin(pi * v) + 0.019 * sin(12 * v)),
        )
    )


grid(27, 41, lambda t, v: (canvas(t, v), w, (t, v)), buff)
for t in [0, 0.067, 0.937, 1]:
    tube(lambda v: canvas(t, v), 0.009, w, welt, 41)
for i in range(17):
    v = i / 16
    tube(lambda t: canvas(t, v), 0.003, w, tar, 31)
    p = canvas(1, v)
    arc([p, p - Z * 0.044 + X * 0.009, p - Z * 0.061 - X * 0.008], 0.005, w, buff, 7, 4)
for s in sides:
    p = canvas(0, 0.5 + s * 0.5)
    arc([p, p + Z * 0.073 - Y * 0.014, p - Y * 0.124 + Z * 0.049], 0.013, w, tar)
# The corroded fitting tool has a nested piston, two hinged pads
# and a stained surgical cuff. Dirt pools around the screw holes.
w = group("Piston")
arc([hub - Z * 0.093, hub, hub + Z * 0.105], 0.027, w, iron, 11, 8)
arc([hub + F * 0.059, hub + F * 0.163], 0.089, w, tin, 8, 17)
for i in range(4):
    q = hub + F * (0.061 + i * 0.034)
    ring(q, 0.093 * X, 0.093 * Z, 0.011, w, welt if i % 2 else oxide, 26)
    for j in range(8):
        a = j * tau / 8 + i * 0.23
        bead(q + V((0.102 * sin(a), 0, 0.102 * cos(a))), 0.009, w, iron)
w = group("Carriage")
arc([hub + F * 0.105, hub + F * 0.234], 0.064, w, iron, 11, 16)
for s in sides:
    p = hub + F * 0.206 + X * 0.054 * s
    arc([p + Y * 0.111, p, p + F * 0.068], 0.017, w, brass)
    ring(p, 0.023 * X, 0.021 * Z, 0.005, w, oxide)
    w0 = group(f"Grasper.{s}")

    def claw(t):
        return (
            hub
            + F * (0.224 + 0.221 * t)
            + Z * s * (0.054 + 0.037 * sin(pi * t) - 0.036 * t**3)
        )

    tube(claw, lambda t: 0.029 - 0.013 * t, w0, tin, 31, 9)
    p = claw(0)
    arc([p - X * 0.053, p + X * 0.053], 0.034, w0, welt)
    for u in [-1, 1]:
        bead(p + X * u * 0.054, 0.018, w0, brass)
    q = claw(1)
    oval(q, X * 0.039, Y * 0.041, Z * 0.013, gore, w0, 14, 9)
    for j in range(33):
        t = rand(0.137, 1)
        a = rand(0, tau)
        v = claw(t) + V((sin(a), 0, cos(a))) * (0.027 - 0.012 * t)
        oval(
            v,
            0.007 * X,
            0.013 * Y,
            0.006 * Z,
            fresh if t > 0.761 else gore if t > 0.419 else oxide,
            w0,
            7,
            4,
        )

mesh.finish("The sigh before the needle")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(3, 22, 29, 44)
    focus = cue(17, 32, 36, 49)
    cast = cue(35, 50, 50, 71)
    settle = cue(52, 66, 73, 93)
    gleam = cue(42, 50, 50, 63)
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
            -0.01 * breath + 0.061 * gather - 0.144 * cast + 0.063 * hit,
            -0.019
            - 0.011 * breath
            - 0.054 * step
            - 0.023 * step * cos(p * 2)
            - 0.046 * gather
            - 0.082 * cast
            - 0.093 * hit
            - 0.173 * kneel,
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
        + 0.358 * gather
        - 0.467 * cast
        + 0.239 * hit
        + 0.267 * exchange,
    ) @ Q(
        X,
        0.026 * sin(p)
        - 0.118 * focus
        + 0.178 * cast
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
            - 0.753 * gather
            + 0.469 * cast
            - 0.258 * hit
            + -0.429 * examine
            + 0.53 * exchange,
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
            + 0.323 * bow,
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
        if s < 0:
            target = h + V(
                (
                    -0.016 * sin(p)
                    + 0.126 * gather
                    - 0.072 * focus
                    - 0.213 * cast
                    - 0.065 * hit
                    + 0.205 * examine
                    - 0.213 * exchange
                    - 0.065 * bow,
                    0.119 * step * cos(p)
                    + 0.111 * gather
                    + 0.074 * focus
                    + 0.305 * cast
                    - 0.101 * hit
                    - 0.056 * examine
                    + 0.21 * exchange
                    - 0.107 * bow,
                    0.022 * cos(p)
                    + 0.067 * step
                    + 0.327 * gather
                    + 0.085 * focus
                    + 0.052 * cast
                    + 0.183 * hit
                    + 0.295 * examine
                    + 0.146 * exchange
                    - 0.117 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.071 * sin(p)
                    - 0.436 * gather
                    - 0.611 * cast
                    - 0.227 * hit
                    + 0.309 * examine,
                )
                @ Q(
                    X,
                    0.028 * sin(phase)
                    - 0.184 * gather
                    + 0.102 * cast
                    + 0.14 * settle
                    + 0.213 * hit
                    - 0.246 * examine
                    + 0.171 * exchange
                    + 0.453 * bow,
                )
                @ Q(
                    Y,
                    0.059 * cos(p)
                    + 0.117 * gather
                    - 0.104 * cast
                    - 0.231 * hit
                    + 0.393 * examine
                    - 0.678 * exchange,
                )
            )
        else:
            target = h + V(
                (
                    0.02 * breath
                    + 0.113 * gather
                    - 0.083 * focus
                    - 0.435 * cast
                    + 0.09 * hit
                    - 0.07 * examine
                    + 0.079 * exchange
                    + 0.07 * bow,
                    -0.137 * step * cos(p)
                    + 0.227 * gather
                    - 0.053 * focus
                    - 0.527 * cast
                    - 0.046 * settle
                    - 0.129 * hit
                    - 0.073 * examine
                    - 0.117 * exchange
                    - 0.063 * bow,
                    0.021 * sin(p)
                    + 0.082 * step
                    + 0.183 * gather
                    + 0.233 * focus
                    + 0.294 * cast
                    + 0.261 * hit
                    + 0.155 * examine
                    + 0.517 * exchange
                    - 0.117 * bow,
                )
            )
            rotation = (
                Q(Z, 0.047 * sin(p) + 0.301 * gather - 0.068 * cast - 0.193 * hit)
                @ Q(
                    X,
                    0.029 * sin(p)
                    - 0.41 * gather
                    - 0.167 * focus
                    + 0.026 * cast
                    + 0.116 * settle
                    - 0.177 * hit
                    - 0.316 * examine
                    + 0.144 * exchange
                    + 0.418 * bow,
                )
                @ Q(Y, 0.041 * cos(p) + 0.419 * gather - 0.517 * cast + 0.222 * hit)
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.611 + Y * 0.296 - Z * 0.791
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        # The two pumps inhale at slightly different rates before registering on the gauge.
        surge = (
            0.034 * sin(phase)
            + 0.091 * cue(1, 14, 25, 42)
            - 0.091 * cast
            + 0.063 * hit
            + 0.079 * examine
        )
        key(
            f"Pump.{s}",
            Q(Y, s * (0.029 + 0.43 * surge))
            @ Q(X, -0.024 + 0.017 * cos(phase) + 0.041 * cast),
        )
        blower = rig.pose.bones[f"Pump.{s}"]
        blower.scale = (1 - 0.181 * surge, 1 + surge, 1 - 0.181 * surge)
        blower.keyframe_insert("scale", frame=round(t * counts[name]))
        key(
            f"Vane.{s}",
            Q(
                Y,
                s
                * (
                    0.037 * sin(phase * 2)
                    + 0.116 * focus
                    - 0.129 * cast
                    + 0.113 * hit
                    + 0.182 * exchange
                ),
            )
            @ Q(X, 0.037 * cos(phase) + 0.143 * hit - 0.093 * step),
        )
        key(
            f"Grasper.{s}",
            Q(
                X,
                -s
                * (
                    0.029 * sin(2 * p)
                    + 0.132 * gather
                    + 0.179 * focus
                    - 0.052 * cast
                    + 0.173 * hit
                    + 0.241 * exchange
                ),
            ),
        )
    key(
        "Apron",
        Q(Y, 0.038 * breath + 0.134 * focus - 0.166 * cast + 0.119 * hit)
        @ Q(
            X, -0.023 - 0.037 * sin(p) - max(0, clearance - 0.109) * 1.297 - 0.134 * hit
        ),
    )
    key(
        "Tag",
        Q(Y, 0.086 * sin(p) + 0.149 * gather - 0.082 * cast + 0.185 * hit + 0.166 * bow)
        @ Q(X, 0.11 * step * cos(p) + 0.026 * breath - 0.043 * cast + 0.08 * settle),
    )
    key(
        "Needle",
        Q(
            Y,
            0.436 * sin(p - 0.83)
            + 1.862 * cue(14, 31, 36, 57)
            - 1.643 * cast
            + 0.527 * settle
            + 1.169 * hit
            + 1.824 * exchange,
        ),
    )
    key(
        "Carriage",
        Q(Y, 0.053 * sin(p) + 0.478 * cast - 0.189 * settle),
        F
        * (
            0.01 * sin(p)
            + 0.026 * gather
            + 0.121 * cast
            + 0.082 * gleam
            + 0.017 * hit
            + 0.058 * exchange
        ),
    )
    key("Piston", Q(Y, 0.046 * breath + 0.094 * gather - 0.237 * cast))
    key("Gauge", Q(Z, 0.041 * breath + 0.197 * gather - 0.193 * cast))
    key(
        "Stethoscope",
        Q(
            X,
            0.054 * cos(p)
            + 0.291 * step * cos(p)
            - 0.248 * gather
            + 0.091 * focus
            + 0.27 * cast
            + 0.231 * hit
            - 0.212 * examine,
        )
        @ Q(Y, 0.137 * sin(p) + 0.129 * focus - 0.179 * cast + 0.127 * hit),
    )
    key(
        "Hammock",
        Q(
            X,
            0.117
            + 0.034 * breath
            + 0.189 * step
            + 0.126 * gather
            - 0.071 * cast
            + 0.213 * hit,
        )
        @ Q(Y, 0.023 * cos(p) - 0.137 * cast + 0.15 * step * sin(p)),
    )
    key("Tube", Q(Z, 0.06 * breath + 0.19 * gather - 0.141 * cast - 0.111 * hit))
    key(
        "Respirator",
        Q(
            X,
            -0.019
            + 0.031 * sin(2 * p)
            - 0.05 * step
            + 0.133 * gather
            - 0.113 * cast
            + 0.239 * hit
            - 0.177 * bow,
        )
        @ Q(Y, 0.027 * breath - 0.094 * gather + 0.091 * cast),
    )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
