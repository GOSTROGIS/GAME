"""Solenne Marrow • Child of Both Skies. Blender 4.3 -- model.glb."""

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
    "Solenne Marrow", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(177291)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.952))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.138, -0.054, 0.578))
    ankle = V((s * 0.177, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.188, 0, 1.651))
    elbow = V((s * 0.288, 0.008, 1.307))
    wrist = V((s * 0.324, -0.094, 1.023)) if s < 0 else V((0.339, -0.118, 1.026))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
from math import atan2

hook = V((0.154, -0.142, 1.697))
tie = V((0.206, -0.136, 1.421))
knot = V((0.056, -0.199, 1.198))
joint("Scarf", hook, tie, "Chest")
joint("Tassel", tie, tie - Z * 0.186, "Scarf")
joint("Knot", knot, knot - Z * 0.229, "Root")


# Each ray maps a moving segment onto the paving. The two shadows
# share the foot contacts but have opposed horizontal components.
def project(p, sign, i):
    return V(
        (
            p.x + sign * 0.514 * p.z,
            p.y + 0.402 * p.z,
            0.004 + sign * 0.00067 + 0.000127 * i,
        )
    )


parts = [("root", "breast", 0.169), ("breast", "poll", 0.057), ("poll", "crown", 0.124)]
rest = {
    "root": root,
    "breast": chest + Z * 0.42,
    "poll": head - 0.083 * Z,
    "crown": head + 0.112 * Z,
}
for s in sides:
    hip, knee, ankle = legs[s]
    a, k, h = arms[s]
    for prefix, chain in [
        ("l", [hip, knee, ankle, ankle + F * 0.143 - Z * 0.11]),
        ("u", [a, k, h, h - Z * 0.157]),
    ]:
        refs = [prefix + str(s) + str(i) for i in range(4)]
        rest.update(zip(refs, chain))
        for i, r in enumerate(
            [0.109, 0.08, 0.063] if prefix == "l" else [0.079, 0.046, 0.04]
        ):
            parts.append((refs[i], refs[i + 1], r))
echoes = {}
for sign in sides:
    for i, (first, last, r) in enumerate(parts):
        a, b = project(rest[first], sign, i), project(rest[last], sign, i)
        n = ("D" if sign < 0 else "N") + str(i)
        echoes[n] = i, a, b, r, first, last, sign
        joint(n, a, b, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Coal wool",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-solenne_marrow_child_of_both_skies.webp",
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
    return (x / 659, 1 - y / 1000)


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


skin = finish("Soot shadow", (0.362, 0.223, 0.161))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Coal", (0.026, 0.018, 0.014))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000497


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
    (-281, 1, -141, 0.5),
    (-267, 56, -103, 89),
    (-244, 81, -72, 125),
    (-201, 118, -36, 163),
    (-152, 139, -14, 179),
    (-115, 154, -9, 187),
    (-73, 162, -7, 192),
    (-37, 169, -2, 195),
    (0, 171, 1, 191),
    (61, 173, 6, 197),
    (128, 168, 11, 196),
    (174, 159, 19, 183),
    (217, 138, 21, 162),
    (254, 99, 23, 120),
    (283, 1, 29, 1),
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
    s = x / 171
    x = abs(x)
    nose = (
        28 * g(x, z - 11, 23, 63)
        + 47 * g(x, z + 47, 26, 54)
        + 49 * g(x, z + 75, 24, 17)
        + 21 * g(x - 27, z + 81, 18, 14)
    )
    brow = (
        22 * g(x - 74, z - 41 - 5 * s, 53, 21)
        - 19 * g(x - 74, z, 46, 29)
        + 9 * g(x - 72, z + 6, 21, 14)
    )
    cheeks = 22 * g(x - 99, z + 56, 56, 46) - 7 * g(x - 111, z + 133, 37, 59)
    lips = (
        29 * g(x, z + 153, 61, 51)
        + 11 * g(x - 15, z + 139, 23, 12)
        + 16 * g(x, z + 163, 41, 13)
    )
    chin = 19 * g(x, z + 223, 51, 41) - 7 * g(x, z + 191, 42, 14)
    return -(nose + brow + cheeks + lips + chin) - s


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
    p = np.full(x.shape + (3,), (0.733, 0.577, 0.483))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.674, 0.396, 0.301), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.382, 0.214, 0.181), 0.63)
    glaze(u - 71, z - 25, 57, 21, (0.286, 0.188, 0.189), 0.77)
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
    glaze(x, z + 56, 27, 54, (0.882, 0.551, 0.432), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.527, 0.284, 0.226), 1)
    glaze(x, z + 164, 42, 12, (0.793, 0.474, 0.409), 0.84)
    glaze(x, z + 149 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.856, 0.601, 0.479), 0.63)
    for j in range(109):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Daylight", p, 0.613)


face = complexion()


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, (0.5 + x / 394, (z + 281) / 564)


grid(139, 151, portrait, face)
for s in sides:
    ear = pt(s * 163, 5, -69)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.016 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)

    # Recess opaque eyelids into the brow, sample highlight separately.
    def lid(u, k):
        return facepos(
            s * (36 + 76 * u), -4 + 4 * u + k * (12 if k > 0 else 9.5) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.236, 0.182, 0.152)), s > 0)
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
    center = cornea(0.463 + 0.047 * s, 0.568)[0] + F * 0.00045
    oval(
        center,
        X * 0.0067,
        Y * 0.0025,
        Z * 0.0067,
        finish("Deep walnut", (0.079, 0.066, 0.049), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 36 + 5 * s + 12 * sin(pi * i / 39) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00112 * (1 - u),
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
    lambda u: facepos(96 * u - 48, -149 - 0.0009 * (96 * u - 48) ** 2, 1.52),
    lambda u: 0.00093 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (36 + 76 * u), -4 + 4 * u + 12 * sin(pi * u), 2)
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


# Uneven bob. First a dense dark undercoat, then the free ends of
# small wavy locks, with the part swept clear of the lids.
def cap(t, v):
    a = tau * v
    phi = (0.778 + 0.894 * (1 - cos(a)) - 0.121 * sin(2 * a) + 0.071 * cos(5 * a)) * (
        1 - t
    )
    return head + V(
        (0.113 * sin(phi) * sin(a), 0.013 - 0.135 * sin(phi) * cos(a), 0.158 * cos(phi))
    )


grid(26, 61, lambda t, v: (cap(t, v), H, (t, v)), hair)
for i in range(51):
    v = 0.167 + 0.666 * i / 50
    a = tau * v
    p = cap(0.547, v)
    q = head + V((0.123 * sin(a), 0.024 - 0.137 * cos(a), 0.031))
    r = head + V((0.131 * sin(a), 0.031 - 0.119 * cos(a), -0.067 + 0.013 * cos(4 * a)))
    end = head + V(
        (0.131 * sin(a), 0.054 - 0.134 * cos(a), -0.119 + rand(-0.029, 0.031))
    )
    arc([p, q, r, end], lambda t: 0.014 * sin(pi * t) ** 0.461, H, hair, 19, 8)
    for j in range(4):
        d = V((sin(a), -cos(a), 0.053))
        u = V((cos(a), sin(a), 0))

        def wave(t):
            return (
                path([p, q, r, end], t)
                + d * (0.019 * sin(t * pi) + 0.011 * cos(21 * t + i))
                + 0.014 * u * sin(13 * t + i + j)
                + X * (0.005 * j - 0.008)
            )

        tube(
            wave,
            lambda t: 0.004 * (1 - t) ** 0.53,
            H,
            [sable, hair, tar, hair][j],
            26,
            5,
        )
for s in sides:
    for i in range(67):
        k = i / 66
        a = cap(0.274 + 0.653 * k, 0.021)
        b = cap(0.032 + 0.696 * k, s * 0.098) + Z * 0.013
        c = head + V((0.096 * s, -0.096 + 0.101 * k, 0.021 + 0.087 * k))
        d = head + V((s * 0.127, -0.013 + 0.113 * k, -0.037 + 0.066 * k))
        e = head + V((s * 0.117, 0.027 + 0.132 * k, -0.071 - 0.049 * k))

        def lock(t):
            return (
                path([a, b, c, d, e], t)
                + 0.009 * sin(i * 0.551 + 23 * t) * X
                + 0.006 * cos(i * 0.41 + 17 * t) * Y
                + 0.008 * sin(t * 11 + 0.369 * i) * Z
            )

        tube(
            lock,
            lambda t: 0.005 * sin(pi * t) ** 0.41 + 0.00027,
            H,
            [hair, sable, hair, tar][i % 4],
            29,
            5,
        )
# Crown whorl and short wisps over the part at the back.
for i in range(71):
    a = i * tau / 71
    d = V((sin(a), -cos(a), 0))
    turn = V((cos(a), sin(a), 0))

    def whorl(t):
        p = (
            head
            + V((0, 0.021, 0.157))
            + 0.139 * d * sin(0.948 * t)
            + 0.011 * turn * sin(5 * t)
        )
        return (
            p
            - Z * (0.148 * (1 - cos(0.948 * t)))
            + 0.004 * d * sin(i + 15 * t)
            + 0.007 * Z * sin(i * 0.71 + 6 * t)
        )

    tube(
        whorl,
        lambda t: 0.0056 * (1 - t) ** 0.46,
        H,
        [sable, hair, hair, tar][i % 4],
        19,
        5,
    )
for s in sides:
    for i in range(21):
        a = s * rand(0.054, 0.118)
        q = head + V((a, -0.091 + rand(-0.013, 0.013), rand(0.043, 0.083)))
        d = head + V(
            (a * 0.377 + 0.061 * s, -0.079 + rand(-0.037, 0.043), rand(-0.074, -0.019))
        )

        def wisp(t):
            return (
                path([cap(0.231, s * 0.009), q, d, d + 0.042 * s * X - 0.036 * Z], t)
                + 0.006 * X * sin(t * 16 + i)
                + 0.008 * Y * sin(t * 11 + i)
            )

        tube(
            wisp,
            lambda t: 0.0026 * (1 - t) ** 0.517,
            H,
            [sable, tar, hair][i % 3],
            24,
            5,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.217, 0.169, 0.999),
            (0.212, 0.153, 1.087),
            (0.159, 0.124, 1.279),
            (0.185, 0.145, 1.411),
            (0.198, 0.127, 1.519),
            (0.183, 0.132, 1.608),
            (0.173, 0.118, 1.683),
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
        uv(312 + 33 * sin(v * tau), 487 - 211 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V((0.059 * sin(tau * v), 0.007 - 0.059 * cos(tau * v), 0.211 * t - 0.306)),
        torso,
        (t, v),
    ),
    skin,
)


# Repaired tunic with a short side vent, coarse fringe and knotted sash.
weft = finish("Loose weft", (0.096, 0.079, 0.069))
rose = finish("Cherry bark", (0.142, 0.081, 0.069))
for s in sides:

    def skirt(t, v):
        a = pi * v + s * 0.015 * (1 - t) ** 6
        hem = 0.771 + 0.034 * s + 0.029 * sin(3 * a) + 0.009 * sin(61 * a + 1.511 * s)
        r = (
            0.279
            - 0.113 * t
            + 0.013 * sin(17 * a - 3 * t)
            + 0.011 * cos(23 * a + 5 * t)
        )
        return V((s * sin(a) * r, -0.031 - r * 0.777 * cos(a), hem + t * (1.279 - hem)))

    def swt(t):
        return mix(f"Tail.{s}", "Chest", ease((t - 0.649) / 0.267))

    grid(
        31,
        83,
        lambda t, v: (skirt(t, v), swt(t), uv(308 + 42 * sin(v * 8), 529 - 143 * t)),
        panel,
        s < 0,
    )
    tube(lambda t: skirt(0.021, t), 0.004, swt(0), tar, 74, 5)
    stitch(lambda t: skirt(0.039, t), swt(0), weft, 49)
    for i in range(114):
        v = i / 114
        p = skirt(0.004, v)
        arc(
            [
                p,
                p + (0.003 * X - 0.005 * Z),
                p + 0.006 * s * X - Z * rand(0.009, 0.023),
            ],
            0.00094,
            swt(0),
            weft,
            5,
            4,
        )
for j in range(4):

    def belt(v):
        a = tau * v
        return V(
            (
                0.208 * sin(a),
                -0.033 - 0.157 * cos(a),
                1.181 + 0.011 * j + 0.011 * cos(a * 3 - j * 0.56),
            )
        )

    tube(belt, 0.013, waist, tar, 48, 7)
    for k in range(2):
        tube(
            lambda t: belt(t)
            + V(
                (
                    sin(t * 87 + k * pi) * 0.009,
                    cos(t * 87 + k * pi) * 0.009,
                    0.006 * cos(t * 81),
                )
            ),
            0.0041,
            waist,
            welt,
            107,
            5,
        )
w = group("Knot")
for j in range(2):
    p = knot - X * (0.047 * j) - Z * (0.117 + 0.169 * j)
    ring(knot, 0.023 * X, 0.015 * Z, 0.012, w, tar)
    arc([knot, p + 0.061 * Z - X * 0.021, p], 0.01, w, tar, 15)
    for i in range(9):
        arc(
            [p, p + V((rand(-0.014, 0.014), rand(-0.013, 0.013), -rand(0.019, 0.043)))],
            0.0022,
            w,
            welt,
        )
for j in range(6):

    def cowl(t):
        a = t * tau
        return V(
            (
                (0.187 - 0.009 * j) * sin(a),
                -0.012 - (0.154 - 0.009 * j) * cos(a),
                1.697 + 0.019 * j - 0.047 * cos(a) - 0.031 * sin(a + 0.491 * j),
            )
        )

    tube(cowl, 0.034, torso, panel, 43, 9, sampled(273, 163, 27, 19))
    tube(lambda t: cowl(t) + Z * 0.022, 0.009, torso, rose, 43, 6)
for j in range(2):

    def hanging(t, v):
        return hook + V(
            (
                0.051 * t + 0.107 * (v - 0.5) + 0.014 * sin(6 * t),
                -0.061 * t - 0.029 * j + 0.011 * sin(27 * v + t * 4),
                -(0.457 - 0.157 * j) * t
                + 0.027 * sin(4 * v)
                + 0.014 * cos(34 * v) * t**7,
            )
        )

    def hw(t):
        return mix("Scarf", "Tassel", ease((t - 0.431) / 0.374))

    grid(
        27,
        31,
        lambda t, v: (hanging(t, v), hw(t), uv(397 + 21 * v, 223 + 123 * t)),
        panel,
        True,
    )
    for i in range(31):
        p = hanging(1, i / 30)
        arc(
            [
                p,
                p + 0.009 * X - 0.018 * Z,
                p + V((rand(-0.014, 0.014), 0.01, -rand(0.023, 0.073))),
            ],
            0.002,
            hw(1),
            rose,
            6,
            4,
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

    end_t = 0.627 if upper.startswith("Arm") else 1.0
    grid(
        38,
        27,
        lambda u, v: (point(u * end_t, v), weights(u * end_t), patch(u * end_t, v)),
        panel,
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
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(367 + 17 * sin(v * tau), 609 + 101 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(228 + 14 * sin(v * tau), 908 + 62 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (221, 936))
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
        [0.086, 0.089, 0.077, 0.081, 0.076, 0.063, 0.042, 0.039, 0.031],
        lambda u, v: uv(
            238 + 8 * sin(tau * v),
            228 + 155 * u,
        ),
    )
    textile(a, 0.094 * X, 0.084 * Y, 0.087 * Z, group(upper), (241, 252))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(213, 338 if i < 0.55 else 363, 14, 17),
        )

    w = group(f"Hand.{s}")
    for i in range(5):
        t = 0.477 + i * 0.033
        tube(
            lambda v: sleeve(t + 0.016 * sin(5 * v * tau + i), v),
            0.016,
            sw(t),
            panel,
            34,
            9,
            sampled(211, 354, 19, 23),
        )

    # Round the radius and ulna into the palm. A short overlap at the
    # moving wrist avoids an open rim even in the farthest extension.
    def exposed(t, v):
        p = path(
            [
                k.lerp(h, 0.201),
                k.lerp(h, 0.482),
                k.lerp(h, 0.731),
                h,
                h - 0.025 * Z,
                h - 0.059 * Z,
            ],
            t,
        )
        r = mesh.smooth([0.057, 0.049, 0.032, 0.026, 0.028, 0.025], t * 5)
        a = tau * v
        u = sin(a) * r
        d = cos(a) * r * (1.06 + 0.219 * ease((t - 0.571) / 0.301))
        vtx = p + X * u + Y * d - Z * d * 0.224 * (1 - t)
        return vtx, mix(lower, f"Hand.{s}", ease((t - 0.508) / 0.263)), (v, t)

    grid(35, 29, exposed, skin)
    oval(h, 0.027 * X, 0.028 * Y, 0.028 * Z, skin, group(lower), 19, 11)
    for i in range(4):
        t = 0.733 + i * 0.059
        v, q = 0.044, 0.216
        arc([leg(t, v), leg(t + 0.061, q)], 0.0046, lw(t), welt, 6)
        arc([leg(t, q), leg(t + 0.061, v)], 0.0052, lw(t), tar, 6)
    oval(h - 0.053 * Z, 0.033 * X, 0.046 * Y, 0.069 * Z, skin, w, 19, 13)
    for j in range(4):
        q = h + Y * (j - 1.5) * 0.021
        a = q - 0.093 * Z + X * s * 0.009
        b = q - (0.149 - 0.006 * abs(1 - j)) * Z - X * s * 0.017
        c = b - 0.024 * Z - 0.019 * s * X
        arc([q - 0.039 * Z, a, b, c], lambda t: 0.0121 - 0.004 * t, w, skin, 17, 8)
        bead(a, 0.012, w, skin)
        oval(
            c + 0.007 * s * X + 0.006 * Z,
            X * 0.003,
            Y * 0.006,
            Z * 0.008,
            blush,
            w,
            9,
            6,
        )
    arc(
        [
            h,
            h + 0.013 * s * X - 0.059 * Y - 0.066 * Z,
            h - 0.023 * s * X - 0.061 * Y - 0.107 * Z,
        ],
        lambda t: 0.022 - 0.009 * t,
        w,
        skin,
        17,
        9,
    )


# Layered penumbra and a separate pale deposit, each skinned to
# sliding ground joints. No vertical geometry below the boot soles.
def shade(name, color, alpha, glow=0):
    m = finish(name, color, 0, 0.969, glow)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        *color,
        1,
    )
    m.node_tree.nodes["Principled BSDF"].inputs[
        "Specular IOR Level"
    ].default_value = 0.017
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    m.blend_method = "BLEND"
    return m


night = shade("Skin shadow", (0.003, 0.002, 0.005), 0.843)
smoke = shade("Soft edge", (0.017, 0.014, 0.022), 0.284)
day = shade("Daylight cast", (0.437, 0.401, 0.347), 0.719, 0.226)
halo = shade("Daylight bloom", (0.318, 0.277, 0.193), 0.12, 0.124)
for n, (i, a, b, r, first, last, sign) in echoes.items():
    w = group(n)
    side = (b - a).normalized().cross(Z)

    def strip(width, t0, t1, m, o=0, lift=0):
        def point(t, v):
            return (
                a.lerp(b, t0 + (t1 - t0) * t)
                + side * (o + (v * 2 - 1) * width * sin(pi * t) ** 0.327)
                + Z * lift,
                w,
                (t, v),
            )

        grid(15, 2, point, m)

    if sign > 0:
        strip(r * 1.21, -0.154, 1.147, smoke, 0, -0.00034)
        strip(r, -0.087, 1.09, night)
        if i == 0:
            strip(0.202, -0.631, 0.237, night, 0, 0.00053)
    else:
        strip(r * 1.11, -0.04, 1.05, halo, 0, -0.0004)
        if i == 0:
            strip(0.024, -0.093, 1.029, day)
            strip(0.118, -0.166, 0.16, day, 0, 0.00042)
            for j in range(7):
                t = 0.45 + j * 0.074

                def rib(u, v):
                    return (
                        a.lerp(b, t + 0.061 * (2 * v - 1) ** 2 + 0.018 * u)
                        + side * (v * 2 - 1) * (0.121 + 0.016 * sin(j * 0.569))
                        + Z * 0.00035,
                        w,
                        (u, v),
                    )

                grid(2, 18, rib, day)
        elif i == 2:
            strip(0.082, -0.153, 1.22, day)
            strip(0.049, -0.094, 0.33, day, 0, 0.00042)
        else:
            strip(0.016 if i % 3 else 0.021, -0.034, 0.991, day)
            for t in [0, 1]:
                strip(0.031, t - 0.094, t + 0.084, day, 0, 0.00046)

mesh.finish("Two kinds of weather")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(4, 23, 32, 49)
    focus = cue(19, 35, 40, 49)
    cast = cue(38, 50, 50.01, 78)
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
            - 0.098 * cast
            - 0.093 * hit
            - 0.139 * kneel,
        )
    )
    key("Root", Q(), offset)
    now = {"root": root + offset}
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.192 * cos(phase) * F + 0.079 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.211 * s * X)
        now.update(
            {
                "l" + str(s) + str(i): point
                for i, point in enumerate(
                    [
                        a + offset + slide,
                        a + offset + slide + top @ (k - a),
                        dest,
                        dest + F * 0.143 - Z * 0.11,
                    ]
                )
            }
        )
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.079) * 1.9)))
    turn = Q(
        Z,
        0.028 * breath
        + 0.052 * step * sin(p)
        + 0.342 * gather
        - 0.489 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.172 * cast
        + 0.038 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    now.update(
        {
            k: chest + offset + turn @ (rest[k] - chest)
            for k in ["breast", "poll", "crown"]
        }
    )
    key(
        "Head",
        Q(
            Z,
            0.117
            - 0.053 * breath
            - 0.486 * gather
            + 0.376 * cast
            - 0.224 * hit
            - 0.647 * examine
            + 0.918 * exchange,
        )
        @ Q(
            X,
            0.037
            + 0.027 * sin(2 * p)
            - 0.099 * gather
            + 0.122 * cast
            + 0.096 * settle
            - 0.241 * hit
            + 0.091 * return_to_stance
            + 0.196 * examine
            + 0.509 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.516 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.021
                    + 0.019 * sin(phase)
                    + 0.159 * step
                    + 0.095 * kneel
                    + 0.094 * cast
                    + 0.063 * hit
                ),
            )
            @ Q(X, 0.055 * cos(phase) - max(0, clearance - 0.107) * 1.95),
        )
        start = chest + turn @ (a - chest)
        # Take both palms into the borrowed light. The left hand goes first.
        target = h + V(
            (
                s
                * (
                    0.024
                    + 0.026 * breath
                    + 0.219 * gather
                    - 0.258 * focus
                    + 0.103 * hit
                    + 0.092 * examine
                    + 0.224 * exchange
                    + 0.052 * bow
                ),
                s * 0.143 * step * cos(p)
                - 0.211 * gather
                - 0.211 * focus
                - 0.172 * settle
                - 0.091 * hit
                - 0.141 * examine
                - 0.159 * exchange
                - 0.139 * bow,
                0.029
                + 0.014 * sin(p)
                + 0.081 * step
                + 0.417 * gather
                + 0.269 * focus
                + 0.152 * settle
                + 0.132 * hit
                + 0.416 * examine
                + 0.131 * exchange
                + 0.096 * bow,
            )
        )
        target = target.lerp(
            V((0.006, -0.826, 1.374)) if s > 0 else V((-0.531, -0.131, 1.497)), cast
        )
        rotation = (
            Q(
                Z,
                0.091 * sin(phase)
                + s * (0.424 * gather - 0.321 * focus + 0.151 * cast - 0.219 * examine),
            )
            @ Q(
                X,
                0.082 * breath
                - 0.77 * gather
                - 0.243 * focus
                - 0.121 * hit
                - (1.376 if s > 0 else 0.424) * cast
                - 0.779 * examine
                + 0.138 * exchange
                + 0.223 * bow,
            )
            @ Q(
                Y,
                s
                * (
                    0.171 * step
                    + 0.339 * gather
                    - 0.291 * focus
                    - 0.218 * hit
                    + 0.148 * cast
                    + 0.526 * exchange
                ),
            )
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
        now.update(
            {
                "u" + str(s) + str(i): point + offset
                for i, point in enumerate(
                    [
                        start,
                        start + top @ (k - a),
                        target,
                        target + rotation @ (-Z * 0.157),
                    ]
                )
            }
        )
    key(
        "Scarf",
        Q(
            Y,
            -0.088
            + 0.031 * sin(phase)
            - 0.121 * step
            + 0.143 * gather
            - 0.126 * cast
            + 0.074 * settle
            + 0.156 * hit
            + 0.251 * exchange,
        )
        @ Q(
            X,
            -0.113
            + 0.042 * cos(p)
            - 0.054 * step
            - 0.151 * gather
            - 0.217 * cast
            - 0.149 * hit
            - 0.277 * kneel,
        ),
    )
    key(
        "Tassel",
        Q(
            X,
            -0.026
            + 0.071 * sin(phase)
            + 0.136 * step * cos(p)
            - 0.112 * gather
            - 0.267 * cast
            + 0.132 * settle
            - 0.131 * hit
            - 0.054 * bow,
        ),
    )
    key(
        "Knot",
        Q(
            X,
            -0.157
            + 0.071 * breath
            - 0.193 * step
            - 0.286 * cast
            - 0.158 * gather
            - 0.121 * hit
            - 0.493 * kneel,
        )
        @ Q(
            Y,
            0.079 * cos(p)
            + 0.162 * step * sin(p)
            - 0.221 * gather
            + 0.314 * cast
            + 0.159 * hit,
        ),
    )
    for n, (i, a, b, r, first, last, sign) in echoes.items():
        u, v = project(now[first], sign, i), project(now[last], sign, i)
        ray = b - a
        motion = v - u
        theta = atan2(ray.cross(motion).z, ray.dot(motion))
        key(n, Q(Z, theta), u - a - offset)
        bone = rig.pose.bones[n]
        bone.scale = (1, max(0.003, motion.length / ray.length), 1)
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
