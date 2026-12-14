"""Wax Nurse • shuttered-ward. Blender 4.3 -- model.glb."""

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
    "Wax Nurse", bpy.data.armatures.new("shuttered-ward")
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
rng = random.Random(59383)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.952))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.103, 0, 1.083))
    knee = V((s * 0.128, -0.051, 0.578))
    ankle = V((s * 0.147, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.242, 0, 1.717))
    elbow = V((s * 0.346, 0.022, 1.329))
    wrist = V((s * 0.351, -0.287, 1.232)) if s < 0 else V((0.341, -0.311, 1.301))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

pivot = V((0, -0.061, 1.674))
wick = pivot - 0.156 * Z
joint("Lantern", pivot, pivot - 0.171 * Z, "Chest")
joint("Wax", wick, wick - 0.061 * Z, "Lantern")
joint("Spark", wick - 0.036 * Z, wick - 0.061 * Z, "Wax")
joint("Skirt", root, root - 0.971 * Z, "Root")
joint("Apron", root - 0.186 * Y, root - 0.186 * Y - 0.686 * Z, "Root")
joint("Train", root + 0.196 * Y, root + 0.196 * Y - 0.721 * Z, "Root")
for s in sides:
    a, k, h = arms[s]
    joint(f"Tab.{s}", a, a - 0.189 * Z, f"Arm.{s}")

mesh.sculpt()
panel = mesh.front = paint(
    "Last Warmth",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/shuttered-ward/wax-nurse-v3.png",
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
    return (x / 1024, 1 - y / 1000)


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


skin = finish("Soot shadow", (0.017, 0.014, 0.013))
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
mm = 0.000485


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


noise = np.random.default_rng(99137)
y, x = np.mgrid[0:512, 0:512]
dust = noise.normal(size=x.shape) * 0.041
cloth = (
    np.sin(x * 1.776 + y * 0.117) * 0.027
    + np.cos(y * 1.513 - x * 0.213) * 0.041
    + 0.039 * np.cos(y * 0.068 + x * 0.091)
)
cloak = pigment(
    "Patient cloth", np.array((0.374, 0.318, 0.259)) + (dust + cloth)[:, :, None]
)
linen = pigment(
    "Warm linen", np.array((0.617, 0.539, 0.437)) + (dust + cloth * 0.811)[:, :, None]
)
coal = finish("Empty", (0.006, 0.004, 0.003))
husk = finish("Scorched edge", (0.074, 0.046, 0.027))
tray = finish("Tarnished brass", (0.277, 0.139, 0.058), 0.536, 0.417)
gold = finish("Ward thread", (0.427, 0.257, 0.091), 0.421, 0.391)
ivory = finish("Tallow", (0.632, 0.454, 0.284), 0.014, 0.361)
ember = finish("Wick", (0.967, 0.171, 0.024), 0.031, 0.439, 2.961)
flame = finish("Warmth", (1, 0.741, 0.336), 0.013, 0.476, 4.391)


# A folded hood with a continuous inset lining and an open throat.
def hood(t, v):
    a = v * tau
    r = 0.119 + 0.014 * sin(a * 7 + 2 * t) + 0.041 * t - 0.109 * t**5
    return head + V(
        (
            r * sin(a) * 0.847 - 0.049 * t,
            -0.211 + 0.371 * t + 0.051 * cos(a) * cos(pi * t),
            (0.143 + 0.043 * sin(pi * t) - 0.109 * t**3) * cos(a)
            - 0.048 * t
            - 0.033
            + 0.019 * sin(a * 4 + t),
        )
    )


grid(34, 42, lambda t, v: (hood(t, v), H, (v, t)), linen)
grid(20, 39, lambda t, v: (hood(t, v).lerp(head + 0.017 * Y, 0.079), H, (v, t)), husk)
oval(head + 0.093 * Y - 0.056 * Z, 0.123 * X, 0.027 * Y, 0.136 * Z, coal, H, 21, 11)
for r in [0.002, 0.064, 0.153, 0.287]:
    tube(lambda t: hood(r, t), 0.008, H, linen if r < 0.059 else cloak, 51, 7)
stitch(lambda t: hood(0.064, t) - 0.007 * Y, H, gold, 59, 0.0019)
for j in range(6):

    def scarf(t):
        a = tau * t
        r = 0.188 - 0.007 * j + 0.012 * cos(7 * a + j)
        return V(
            (
                r * sin(a),
                -0.021 - r * cos(a),
                1.711 + 0.017 * j - 0.091 * cos(a + j * 0.221) + 0.022 * sin(2 * a + j),
            )
        )

    tube(scarf, 0.027, H, linen if j % 2 else cloak, 51, 10)
    if j in [0, 5]:
        tube(lambda t: scarf(t) - 0.024 * Z, 0.004, H, tray, 61, 5)


# The lantern window remains physically open from the front.
def jacket(t, v):
    a = 0.773 + (tau - 1.546) * v
    r = 0.251 - 0.043 * t + 0.019 * sin(13 * a + 3 * t) + 0.014 * sin(pi * t)
    return V((r * sin(a), -r * 0.837 * cos(a), 1.769 - 0.651 * t))


grid(34, 76, lambda t, v: (jacket(t, v), torso, (v, t)), cloak)
grid(
    16,
    47,
    lambda t, v: (
        jacket(t, v)
        - V((0.009 * sin(0.773 + 4.737 * v), -0.009 * cos(0.773 + 4.737 * v), 0)),
        torso,
        (v, t),
    ),
    coal,
)
for j in [0, 1]:
    for m in [0, 1, 2]:
        tube(
            lambda t: jacket(t, j + (1 - 2 * j) * m * 0.011),
            0.009,
            torso,
            [tray, husk, linen][m],
            31,
            6,
        )
    for i in range(13):
        bead(jacket((i + 0.5) / 13, j), 0.011, torso, gold)
for j in range(4):
    c = V((0, -0.016, 1.118 + 0.021 * j))
    ring(
        c, X * (0.244 - 0.011 * j), Y * (0.217 - 0.011 * j), 0.029, torso, cloak, 51, 8
    )
    ring(
        c - 0.014 * Z,
        X * (0.261 - 0.011 * j),
        Y * (0.234 - 0.011 * j),
        0.008,
        torso,
        tray,
        51,
        6,
    )
w = group("Lantern")
tube(
    lambda t: pivot - 0.156 * t * Z,
    lambda t: 0.041 - 0.009 * t + 0.003 * sin(26 * t),
    w,
    ivory,
    33,
    16,
)
for i in range(17):
    a = tau * i / 17
    p = pivot + 0.036 * (X * sin(a) + Y * cos(a))
    q = p - Z * rand(0.097, 0.197)
    tube(lambda t: p.lerp(q, t), lambda t: 0.006 - 0.003 * t, w, ivory, 10)
    bead(q, 0.005, w, ivory)
for j in range(3):
    ring(pivot - 0.015 * j * Z, 0.054 * X, 0.054 * Y, 0.007, w, tray, 21)
w = group("Wax")
tube(lambda t: wick - 0.039 * t * Z, 0.004, w, coal)
for j in range(3):

    def tongue(t):
        return (
            wick
            - (0.026 + t * (0.111 - 0.023 * j)) * Z
            + 0.027 * t * sin(6 * t + j) * X
            + 0.014 * t * cos(4 * t + j) * Y
        )

    tube(
        tongue,
        lambda t: 0.024 * (1 - t) * max(0, sin(pi * (t + 0.001))) ** 0.391,
        w,
        ember if not j else flame,
        18,
        8,
    )
w = group("Spark")
for j in range(19):
    a = tau * j / 19
    p = wick - 0.036 * Z + V((0.011 * sin(a), 0.014 * cos(3 * a), 0.012 * cos(a)))
    tube(
        lambda t: p
        + t * V((0.023 * sin(a), 0.026 + 0.013 * sin(2 * a), 0.023 * cos(a))),
        lambda t: 0.011 * (1 - t),
        w,
        ember if j % 3 else flame,
        4,
        5,
    )

for s in sides:
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    oval(a, 0.104 * X, 0.113 * Y, 0.108 * Z, linen, w)
    tube(
        lambda t: a.lerp(k, t),
        lambda t: 0.093 - 0.019 * t + 0.011 * cos(25 * t),
        w,
        linen,
        31,
        19,
    )
    oval(k, 0.083 * X, 0.081 * Y, 0.092 * Z, cloak, group(f"Forearm.{s}"))
    for j in range(5):

        def cover(t, v):
            a0 = pi * (0.131 * j + 0.317 * v) + 0.461
            return a + V(
                (
                    s * (0.146 * sin(a0) + 0.041 * t),
                    -0.147 * cos(a0),
                    0.082 - 0.172 * t - 0.073 * t * v,
                )
            )

        w = group(f"Tab.{s}")
        grid(
            21, 17, lambda t, v: (cover(t, v), w, uv(481 + 39 * v, 321 + 77 * t)), panel
        )
        tube(lambda t: cover(0.966, t), 0.004, w, gold, 12, 5)
        for i in range(6):
            c = cover(1, i / 6)
            arc(
                [c, c - Z * 0.021, c - Z * rand(0.034, 0.069)],
                lambda t: 0.0027 * (1 - t),
                w,
                linen,
                6,
                4,
            )

    def sleeve(t, v, r=0):
        ang = tau * v
        width = 0.081 + 0.041 * t + 0.009 * cos(27 * t) + 0.004 * sin(7 * ang) + r
        return k.lerp(h, t) + V(
            (
                width * sin(ang),
                0.026 * cos(ang) - 0.041 * t,
                -(0.086 * t**2) + (width + 0.063 * t) * cos(ang),
            )
        )

    def weights(t):
        return mix(
            f"Forearm.{s}", f"Hand.{s}", ease((t - 0.77) / 0.23) if t > 0.77 else 0
        )

    for r, m in [(0, linen), (-0.019, husk)]:
        grid(37, 36, lambda t, v: (sleeve(t, v, r), weights(t), (v, t)), m)
    w = group(f"Hand.{s}")
    for t in [0.814, 0.901, 0.976, 1]:
        tube(
            lambda v: sleeve(t, v),
            0.016 if t == 1 else 0.008,
            weights(t),
            tray if t == 0.976 else cloak,
            46,
            7,
        )
    stitch(lambda v: sleeve(0.931, v, 0.007), w, gold, 51, 0.0021)
    for i in range(12):
        t = i / 12
        bead(sleeve(0.911, t, 0.007), 0.006, w, gold)
    for bn, u, d in [
        (f"Thigh.{s}", legs[s][0], legs[s][1]),
        (f"Shin.{s}", legs[s][1], legs[s][2]),
    ]:
        tube(lambda t: u.lerp(d, t), 0.047, group(bn), husk, 10, 9)
    p = legs[s][2]
    oval(
        p - 0.039 * Z - Y * 0.039,
        0.061 * X,
        0.097 * Y,
        0.072 * Z,
        husk,
        group(f"Foot.{s}"),
    )


def fold(t, v):
    a = tau * v
    r = (
        0.204
        + 0.272 * t
        + 0.029 * cos(23 * a + t * 4)
        + 0.017 * sin(13 * a - 2 * t)
        + 0.031 * sin(7 * a + t)
    )
    return V(
        (
            r * sin(a),
            0.081 * t - r * cos(a),
            1.169 - t * (1.126 + 0.018 * sin(31 * a) + 0.011 * sin(17 * a)),
        )
    )


def skirt(t):
    return mix("Root", "Skirt", ease(min(1, t * 3.7)))


grid(46, 139, lambda t, v: (fold(t, v), skirt(t), (v * 4, t)), cloak)
for u in [0.064, 0.096, 0.926, 0.961, 0.986]:
    tube(lambda t: fold(u, t), 0.006, skirt(u), tray if u == 0.961 else linen, 227, 5)
for i in range(104):
    p = fold(1, (i + 0.134) / 104)
    arc(
        [p, p + 0.006 * X - 0.004 * Z, p - rand(0.004, 0.009) * Z],
        0.0017,
        group("Skirt"),
        linen,
        4,
        4,
    )
for j in sides:

    def apron(t, v):
        a = 1.437 * (v - 0.5)
        r = (
            0.243
            + 0.262 * t
            + 0.014 * sin(14 * a + 4 * t)
            + 0.009 * cos(17 * a - 3 * t)
            + 0.016 * t
        )
        return V(
            (
                r * sin(a),
                0.064 * t + j * r * cos(a),
                1.154 - t * (0.828 + 0.069 * cos(4 * a) + 0.013 * sin(21 * a)),
            )
        )

    def pin(t):
        return mix("Root", "Apron" if j < 0 else "Train", ease(min(1, t * 4)))

    grid(36, 49, lambda t, v: (apron(t, v), pin(t), (v, t)), linen)
    for s in sides:
        tube(lambda t: apron(t, 0.5 + 0.486 * s), 0.007, pin, husk, 39)
    for u in [0.779, 0.804, 0.946, 0.974]:
        tube(lambda t: apron(u, t), 0.006, pin(u), gold if u == 0.946 else cloak, 59, 6)
    for i in range(23):

        def lattice(t):
            return (
                apron(
                    0.874 + 0.066 * cos(tau * t), (i + 0.5 + 0.726 * sin(tau * t)) / 23
                )
                + j * Y * 0.005
            )

        tube(lattice, 0.0037, pin(1), tray, 19, 5)
        bead(apron(0.874, (i + 0.5) / 23) + Y * j * 0.004, 0.006, pin(1), gold)
        c = apron(1, (i + 0.5) / 23)
        tube(lambda t: c - t * Z * 0.042, 0.003, pin(1), linen, 5)
        bead(c - 0.042 * Z, 0.006, pin(1), tray)

mesh.finish("Last Warmth")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    heat = cue(4, 19, 28, 47)
    cock = cue(16, 32, 38, 49)
    cast = cue(37, 50, 50.01, 76)
    hiss = cue(52, 67, 77, 92)
    hit = beat("Hit", 0.012, 0.212, 0.291, 0.747)
    recover = beat("Hit", 0.218, 0.441, 0.614, 1)
    raise_up = beat("Victory", 0.031, 0.326, 0.624, 0.927)
    turn_in = beat("Victory", 0.267, 0.583, 0.702, 0.979)
    kneel = beat("Yield", 0.012, 0.936)
    bow = beat("Yield", 0.316, 0.961)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.061 * step * cos(p)
            - 0.061 * heat
            + 0.041 * cast
            + 0.057 * hit,
            -0.01 * breath + 0.039 * heat - 0.114 * cast + 0.092 * hit,
            -0.019
            - 0.011 * breath
            - 0.067 * step
            - 0.023 * step * cos(p * 2)
            - 0.049 * heat
            - 0.068 * cast
            - 0.083 * hit
            - 0.097 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.123 * cos(phase) * F + 0.061 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.161 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    turn = Q(
        Z,
        0.069 * breath
        + 0.124 * step * sin(p)
        + 0.231 * heat
        - 0.317 * cast
        - 0.171 * hiss
        - 0.317 * hit
        - 0.348 * turn_in,
    ) @ Q(
        X,
        0.014 * sin(p)
        - 0.093 * cock
        + 0.179 * cast
        + 0.039 * step
        - 0.176 * hit
        + 0.091 * recover
        + 0.274 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.074 * cos(p)
            + 0.176 * step * sin(p)
            - 0.364 * heat
            + 0.379 * cast
            - 0.293 * hit
            + 0.631 * raise_up
            - 0.729 * turn_in,
        )
        @ Q(
            X,
            0.079
            + 0.041 * sin(2 * p)
            + 0.116 * heat
            - 0.231 * cast
            + 0.174 * hiss
            - 0.216 * hit
            - 0.189 * raise_up
            + 0.367 * bow,
        ),
    )
    key(
        "Skirt",
        Q(
            Z,
            0.041 * sin(p)
            + 0.071 * step
            - 0.113 * heat
            + 0.137 * cast
            + 0.171 * hit
            + 0.319 * raise_up
            - 0.092 * bow,
        ),
        V((-0.011 + 0.011 * breath, 0.017 * step, -offset.z)),
    )
    key(
        "Train",
        Q(
            Z,
            0.037 * sin(p)
            + 0.073 * step
            - 0.093 * heat
            + 0.126 * cast
            + 0.154 * hit
            + 0.295 * raise_up
            - 0.081 * bow,
        )
        @ Q(X, 0.047 * step + 0.053 * cast + 0.027 * hit),
        V((0, 0, -offset.z * 0.871)),
    )
    key(
        "Apron",
        Q(
            Z,
            0.034 * sin(p)
            + 0.061 * step
            - 0.094 * heat
            + 0.137 * cast
            + 0.156 * hit
            + 0.296 * raise_up
            - 0.081 * bow,
        )
        @ Q(X, -0.043 * step - 0.068 * cast - 0.037 * hit),
        V((0, 0, -offset.z * 0.911)),
    )
    swing = Q(
        Y,
        0.137 * sin(p)
        - 0.331 * step
        + 0.316 * heat
        + 0.163 * cast
        - 0.531 * hit
        + 0.633 * turn_in
        - 0.236 * bow,
    ) @ Q(
        X,
        0.113 * cos(p)
        + 0.216 * heat
        - 0.814 * cock
        - 0.959 * cast
        + 0.257 * hiss
        - 0.451 * hit
        - 0.541 * raise_up
        + 0.286 * bow,
    )
    key("Lantern", swing)
    bend = Q(
        X,
        0.143 * sin(4 * p)
        - 0.526 * heat
        - 0.411 * cock
        - 0.476 * cast
        + 0.176 * hit
        - 0.119 * turn_in
        + 0.289 * bow,
    )
    key("Wax", bend)
    center = (
        chest
        + offset
        + turn @ (pivot - chest + swing @ (wick - pivot + bend @ (-0.036 * Z)))
    )
    key(
        "Spark",
        Q(
            Y,
            0.116 * breath
            - 0.471 * heat
            + 0.961 * cast
            - 0.391 * hit
            + 0.317 * raise_up
            - 0.181 * bow,
        ),
        (turn @ swing @ bend).inverted() @ (V((0, -1.656, 1.172)) - center) * cast,
    )
    b = rig.pose.bones["Spark"]
    r = 1 + 0.414 * sin(p) + 1.63 * cock + 3.11 * cast - 0.451 * bow
    r += (0.001 - r) * cue(50, 55, 74, 91)
    b.scale = (max(0.001, r),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        phase = p + 0.518 * s
        start = chest + turn @ (a - chest)
        target = h + V(
            (
                s
                * (
                    0.024 * breath
                    + 0.037 * step
                    - 0.121 * heat
                    + 0.211 * cock
                    + 0.171 * cast
                    + 0.214 * hit
                    + 0.231 * raise_up
                    - 0.114 * turn_in
                    + 0.013 * bow
                ),
                s * 0.053 * step * cos(p)
                - 0.234 * heat
                - 0.114 * cock
                - 0.311 * cast
                - 0.129 * hiss
                + 0.111 * hit
                - 0.091 * raise_up
                - 0.194 * turn_in
                + 0.086 * bow,
                0.036 * sin(phase)
                + 0.031 * step
                + 0.186 * heat
                + 0.214 * cock
                + 0.168 * cast
                - 0.097 * hiss
                - 0.082 * hit
                + 0.443 * raise_up
                + 0.271 * turn_in
                - 0.193 * bow,
            )
        )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.691 + Y * 0.333 - Z * 0.651
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(
            f"Hand.{s}",
            Q(
                Y,
                s
                * (
                    0.043 * sin(p)
                    + 0.117 * step
                    + 0.192 * heat
                    - 0.331 * cast
                    - 0.114 * hit
                    + 0.281 * raise_up
                    + 0.142 * bow
                ),
            ),
        )
        key(
            f"Tab.{s}",
            Q(
                X,
                0.031 * sin(p)
                + 0.081 * step
                + 0.126 * heat
                + 0.133 * cast
                + 0.211 * hit
                - 0.221 * raise_up
                - 0.119 * bow,
            ),
        )


bake(rig, tuple(counts.values()), pose)
