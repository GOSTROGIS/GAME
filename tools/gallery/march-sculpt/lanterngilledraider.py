"""Lantern-Gilled Raider. Raking tide of Veil Coast Frontier.
Blender 4.3.2 -- lanterngilledraider.py -- lantern_gilled_raider/model.glb
"""

import bpy, sys
from math import sin, cos, pi, tau, sqrt
from pathlib import Path
import random
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    tube,
    path,
    oval,
    joint,
    solve,
    profile,
    ease,
    material,
)

F = -Y
rng = random.Random(127866)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Lantern-Gilled Raider", bpy.data.armatures.new("Shoal pulse")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.003))
chest = V((0, 0.004, 1.163))
head = V((0, -0.111, 1.842))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((s * 0.153, 0.015, 1.017))
    k = V((s * 0.224, -0.118 - s * 0.096, 0.559))
    h = V((s * 0.299, 0.047 - s * 0.14, 0.124))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.167 * F, f"Shin.{s}")
    a = V((0.285 * s, 0.008, 1.602))
    k = V((0.448 * s, -0.061, 1.215))
    h = V((0.537 * s, -0.269, 0.888))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.15 * F, "Root")
    joint(f"Mantle.{s}", a, a + X * 0.199 * s, "Chest")
    joint(f"Vane.{s}", legs[s][0], legs[s][0] - 0.537 * Z, "Root")
    for i in range(5):
        c = chest + V((0.049 * s, -0.217, 0.357 - 0.089 * i))
        joint(f"Gill.{s}.{i}", c, c + X * 0.179 * s, "Chest")
    joint(f"Tide.{s}", h + 0.106 * F, h + 0.223 * F, f"Hand.{s}")
# The five rays are different lengths. The thumb rolls in from behind the palm.
digits = {}
for s in sides:
    h = arms[s][2]
    for i, (u, v, length) in enumerate(
        [
            (-0.056, 0.057, 0.132),
            (-0.04, 0.143, 0.163),
            (-0.009, 0.151, 0.184),
            (0.022, 0.146, 0.158),
            (0.05, 0.131, 0.137),
        ]
    ):
        a = h + s * X * u + F * v + (0.023 if i == 0 else 0.004) * Z
        d = (
            F
            + X * s * (u * (17 if i == 0 else 4.83))
            + (0.312 if i == 0 else 0.146) * Z
        ).normalized()
        k = a + d * 0.492 * length
        b = k + d * 0.508 * length
        digits[s, i] = (a, k, b)
        joint(f"Ray.{s}.{i}", a, k, f"Hand.{s}")
        joint(f"Tip.{s}.{i}", k, b, f"Ray.{s}.{i}")
joint("Jaw", head - 0.049 * Z, head + F * 0.156 - Z * 0.185, "Head")
joint("Sail", head + Z * 0.084, head + Z * 0.351, "Head")
mesh.sculpt()


def surface(label, c, metal=0.0, rough=0.57, light=0, cloth=False):
    m = material(label, c)
    m.metallic = metal
    m.roughness = rough
    if light or cloth:
        m.use_nodes = True
        tree = m.node_tree
        bs = tree.nodes["Principled BSDF"]
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        if light:
            bs.inputs["Base Color"].default_value = (*c, 1)
            bs.inputs["Emission Color"].default_value = (*c, 1)
            bs.inputs["Emission Strength"].default_value = light
        if cloth:
            n = 512
            y, x = np.mgrid[:n, :n]

            def octave(size):
                val = np.random.default_rng(751 + size).normal(size=(size, size))
                i = x * size / n
                j = y * size / n
                a = i.astype(int)
                b = j.astype(int)
                u = i - a
                v = j - b
                return (1 - u) * (
                    (1 - v) * val[a, b] + v * val[a, (b + 1) % size]
                ) + u * (
                    (1 - v) * val[(a + 1) % size, b]
                    + v * val[(a + 1) % size, (b + 1) % size]
                )

            d = (
                octave(6) * 0.101
                + octave(24) * 0.133
                + octave(91) * 0.109
                + octave(512) * 0.083
            )
            if cloth == "iron":
                d += (
                    np.maximum(octave(126) - 1, 0) * 0.25
                    + np.maximum(octave(173) - 1.96, 0) * 0.68
                )
            else:
                d += np.cos((x + y) * tau / 5) * 0.046 + np.sin(x * tau / 4) * 0.041
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


skin = mesh.front = surface(
    "Bathyal indigo", (0.064, 0.132, 0.18), 0.253, 0.496, cloth="iron"
)
clay = surface("Scaled nail bed", (0.052, 0.098, 0.131), 0.389, 0.49, cloth="iron")
plate = surface("Black pearl", (0.089, 0.117, 0.139), 0.634, 0.386, cloth="iron")
web = surface("Storm membrane", (0.039, 0.145, 0.196), 0.349, 0.488, cloth="linen")
rim = surface("Sea-worn edge", (0.272, 0.279, 0.261), 0.732, 0.411)
gold = surface("Verdigris chain", (0.282, 0.202, 0.119), 0.646, 0.41)
hem = surface("Old kelp", (0.081, 0.059, 0.042), 0.103, 0.66)
salt = surface("Spindle", (0.093, 0.188, 0.164), 0.379, 0.394)
nail = surface("Pearl hook", (0.479, 0.436, 0.339), 0.589, 0.354)
coral = surface("Coral", (0.516, 0.132, 0.061), 0.149, 0.526)
aqua = surface("Lantern gill", (0.018, 0.675, 0.84), 0.161, 0.207, 2.189)
ebb = surface("Wave", (0.023, 0.281, 0.324), 0.249, 0.264, 0.681)
black = surface("Trench", (0.004, 0.011, 0.014), 0.188, 0.458)


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=gold):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


# Palms are hollowed on top. The lunate nails face the backs of the five rays.
for s in sides:
    h = arms[s][2]
    palm = group(f"Hand.{s}")

    def handform(t, v):
        dist, width, depth = profile(
            [
                (-0.039, 0.039, 0.031),
                (0.008, 0.049, 0.034),
                (0.056, 0.061, 0.041),
                (0.115, 0.069, 0.031),
                (0.144, 0.062, 0.024),
                (0.156, 0.041, 0.014),
            ],
            t,
        )
        a = tau * v
        return h + V(
            (
                width * cos(a),
                -dist,
                depth * sin(a) - 0.014 * (1 - abs(cos(a))) ** 2 * sin(t * pi),
            )
        )

    grid(19, 23, lambda t, v: (handform(t, v), palm, (v, t)), clay)
    for i in range(5):
        a, k, b = digits[s, i]
        knuckle = group(f"Ray.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        r = [0.021, 0.018, 0.017, 0.016, 0.014][i]
        stud(a, r * 1.08, knuckle, clay, 12)
        stud(k, r * 0.907, tip, clay, 11)
        for start, end, w, scale in [(a, k, knuckle, 1), (k, b, tip, 0.876)]:
            line(
                lambda t: start.lerp(end, t) + 0.0038 * sin(pi * t) * Z,
                lambda t: r * scale * (0.927 + 0.052 * cos(t * tau) - 0.167 * t),
                w,
                clay,
                10,
                10,
            )
            for j in (0.13, 0.207, 0.249):
                arc(
                    [
                        start.lerp(end, j) + X * r * 0.65 + Z * r * 0.65,
                        start.lerp(end, j) + Z * r * 0.919,
                        start.lerp(end, j) - X * r * 0.65 + Z * r * 0.65,
                    ],
                    0.0012,
                    w,
                    hem,
                    5,
                    3,
                )
        oval(b, X * r * 0.733, F * r * 0.73, Z * r * 0.718, clay, tip, 12, 8)
        oval(
            b + Y * 0.005 - Z * r * 0.573,
            X * r * 0.57,
            F * r * 0.731,
            Z * r * 0.283,
            nail,
            tip,
            11,
            6,
        )
        arc(
            [a - 0.013 * Z, h.lerp(a, 0.66) - 0.027 * Z, h - 0.023 * Z],
            0.0024,
            palm,
            salt,
            12,
            5,
        )
        arc(
            [a + 0.017 * Z, h.lerp(a, 0.44) + 0.013 * Z, h + 0.018 * Z],
            0.0018,
            palm,
            hem,
            12,
            5,
        )
    for j in range(4):
        arc(
            [
                h + X * 0.056 + F * (0.042 + 0.019 * j),
                h + F * (0.037 + j * 0.021) + 0.022 * Z,
                h - X * 0.04 + F * (0.055 + 0.018 * j),
            ],
            0.0013,
            palm,
            hem,
            13,
            4,
        )

        # The narrow spurs behind the nails catch spray.
    for i in range(1, 5):
        a, k, b = digits[s, i]
        line(
            lambda t: b + 0.028 * t * F + Z * 0.037 * t * t,
            lambda t: 0.012 * (1 - t),
            group(f"Tip.{s}.{i}"),
            nail,
            7,
            7,
        )
    # Short curved crests of luminous foam fall away from each palm.
    water = group(f"Tide.{s}")
    for j in range(3):

        def wave(t, v):
            a = (t - 0.48) * 2.76 + 0.31 * j
            r = (0.068 + 0.027 * j) + 0.018 * sin(t * pi) * v
            return (
                h
                + F * (0.22 + cos(a) * r)
                + Z * (0.067 + 0.025 * j + sin(a) * r)
                + X * (s * (j - 1) * 0.035 + 0.008 * sin(7 * t + 1.83 * j))
            )

        grid(16, 4, lambda t, v: (wave(t, v), water, (t, v)), ebb)
        line(
            lambda t: wave(t, 1), lambda t: 0.001 + 0.004 * sin(t * pi), water, aqua, 16
        )
        for i in range(5):
            c = wave(rand(0.36, 0.98), 1) + V(
                (rand(-0.016, 0.016), -0.017, rand(0.01, 0.048))
            )
            oval(c, X * 0.004, Y * 0.006, Z * 0.01, ebb if i % 2 else aqua, water, 6, 4)


def spike(c, d, w, m=coral, r=0.006):
    line(
        lambda t: c + d * t + Y * 0.008 * sin(pi * t),
        lambda t: r * (1 - 0.984 * t),
        w,
        m,
        6,
        5,
    )


def horn(c, d, w):
    line(
        lambda t: c + d * t + V((0.014 * sin(t * 10), 0.011 * cos(12 * t), 0)),
        lambda t: 0.008 * (1 - 0.871 * t),
        w,
        coral,
        16,
    )
    for j in range(5):
        t = 0.19 + j * 0.149
        a = c + d * t + V((0.014 * sin(t * 10), 0.011 * cos(12 * t), 0))
        b = V((0.054 * (-1) ** j, rand(-0.044, 0.017), 0.044))
        spike(a, b, w)
        spike(a + b * 0.43, d * 0.132 - X * 0.024 * (-1) ** j, w, coral, 0.004)


# Narrow tipped, overlapping scales with radial ribs.
def shell(fn, w, m=plate, n=10, k=8, spines=False):
    grid(n, k, lambda t, v: (fn(t, v), w, (v, t)), m)
    for v in [0, 0.5, 1]:
        line(
            lambda t: fn(t, v),
            lambda t: 0.0061 * (1 - 0.67 * t),
            w,
            gold if v == 0.5 else rim,
            n,
            5,
        )
    if spines:
        for j in range(4):
            t = 0.17 + 0.209 * j
            p = fn(t, 0.5)
            stud(p, 0.008, w, gold, 6)
            spike(p, (fn(t + 0.043, 0.5) - p) * 1.14 + 0.021 * Z, w, coral, 0.004)


def scale(c, d, u, n, w, m=plate, spines=False):
    def face(t, v):
        a = 2 * v - 1
        return (
            c
            + d * t
            + u * a * (0.72 + 0.267 * sin(4 * t) - 0.53 * t * t)
            + n * (0.246 + 0.754 * sin(pi * v)) * sin(t * pi * 0.91)
        )

    shell(face, w, m, spines=spines)


for s in sides:
    a, k, h = legs[s]
    foot = group(f"Foot.{s}")
    out = Q(Z, 0.193 * s)
    oval(
        h - 0.057 * Z, out @ X * 0.077, out @ Y * 0.136, Z * 0.0669, clay, foot, 17, 10
    )

    # Articulated webbing fans out from a low heel to five raised toes.
    def toe(t, j):
        q = (j - 2) / 2
        return h + out @ V(
            (
                0.052 * q + 0.109 * q * t,
                -0.032 - t * (0.318 - 0.068 * q * q),
                -0.038 - 0.058 * sin(t * 2.173) + 0.009 * q * q * t,
            )
        )

    for j in range(5):
        line(lambda t: toe(t, j), lambda t: 0.026 - 0.017 * t, foot, clay, 16, 10)
        line(lambda t: toe(t, j) + Z * (0.021 - 0.014 * t), 0.0032, foot, rim, 15, 5)
        spike(toe(1, j), out @ V((0.009 * (j - 2), -0.033, 0.017)), foot, nail, 0.011)
        if j < 4:

            def fin(t, v):
                b = t * (0.977 - 0.133 * sin(pi * v))
                return toe(b, j).lerp(toe(b, j + 1), v) - Z * 0.008 * sin(pi * v)

            grid(14, 7, lambda t, v: (fin(t, v), foot, (t, v)), web)
            line(lambda v: fin(1, v), 0.0036, foot, gold, 10)
    for b, c, name, r0, r1 in [
        (a, k, "Thigh", 0.123, 0.095),
        (k, h, "Shin", 0.106, 0.072),
        (*arms[s][:2], "Arm", 0.118, 0.087),
        (*arms[s][1:], "Forearm", 0.1, 0.058),
    ]:
        w = group(f"{name}.{s}")
        d = (c - b).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)

        def radius(t):
            return r0 + (r1 - r0) * t + 0.017 * sin(t * pi * 1.27)

        line(lambda t: b.lerp(c, t), radius, w, skin, 18, 21)
        stud(b, r0 * 1.05, w, clay, 16)
        stud(c, r1, w, clay, 14)
        for i in range(4):
            u = tau * i / 4 + 0.067
            side = x * cos(u) + y * sin(u)
            axis = x * sin(u) - y * cos(u)
            for j in range(3):
                t = 0.036 + 0.224 * j + 0.031 * (i % 2)
                p = b.lerp(c, t) + radius(t) * side * 0.832
                scale(
                    p,
                    (c - b) * 0.423 + side * 0.036,
                    axis * 0.092,
                    side * 0.047,
                    w,
                    plate if (i + j) % 2 else clay,
                    i == 0,
                )
        if name in ("Shin", "Forearm"):
            for i in range(3):
                t = 0.777 + i * 0.092
                loop(
                    b.lerp(c, t),
                    x * (radius(t) + 0.009),
                    y * (radius(t) + 0.009),
                    0.009,
                    w,
                    gold,
                    21,
                )
            horn(b.lerp(c, 0.37) + X * 0.097 * s, V((0.057 * s, 0.092, 0.127)), w)
            # Serrated fins run down the back of calf and forearm.
            for j in range(3):
                scale(
                    b.lerp(c, 0.094 + j * 0.184) + Y * 0.062,
                    Y * (0.209 - 0.031 * j) + 0.094 * Z,
                    X * 0.042,
                    X * 0.018 * s,
                    w,
                    web,
                    True,
                )
    shoulder = arms[s][0]
    mw = group(f"Mantle.{s}")
    for i in range(5):
        theta = -1.47 + i * 0.713
        side = V((s * cos(theta), sin(theta), 0))
        scale(
            shoulder + 0.106 * Z + side * 0.041,
            side * 0.182 + X * 0.154 * s - 0.198 * Z,
            side.cross(Z) * 0.123,
            (side + Z) * 0.092,
            mw,
            plate,
            True,
        )
    horn(shoulder + Z * 0.131 + X * s * 0.094, V((s * 0.094, 0.069, 0.123)), mw)
    vane = group(f"Vane.{s}")
    for i in range(5):
        ang = -1.27 + i * 0.718
        side = V((s * cos(ang), sin(ang), 0))
        scale(
            a + side * 0.104 + 0.082 * Z,
            side * 0.162 + X * s * 0.07 - Z * (0.504 + 0.089 * sin(ang)),
            side.cross(Z) * 0.099,
            side * 0.072,
            vane,
            plate if i % 2 else skin,
            i % 2 == 0,
        )


def chestform(t, v):
    width, depth, z = profile(
        [
            (0.147, 0.148, 0.894),
            (0.238, 0.187, 1.018),
            (0.186, 0.152, 1.166),
            (0.273, 0.204, 1.425),
            (0.321, 0.221, 1.562),
            (0.225, 0.165, 1.693),
            (0.115, 0.132, 1.788),
        ],
        t,
    )
    a = tau * v
    return V((width * sin(a), -depth * cos(a), z))


grid(
    32,
    45,
    lambda t, v: (
        chestform(t, v),
        mix("Root", "Chest", ease((t - 0.141) * 2.4)),
        (v, t),
    ),
    skin,
)
rib = group("Chest")
oval(chest + 0.215 * Z + 0.106 * F, X * 0.172, Y * 0.129, Z * 0.278, ebb, rib, 24, 14)
for s in sides:
    for j in range(5):
        w = group(f"Gill.{s}.{j}")
        length = 0.298 - 0.019 * j

        def gill(t, v):
            return chest + V(
                (
                    s * (0.012 + length * sin(1.596 * t)),
                    (-0.272 + 0.174 * t * t + 0.023 * sin(j + 0.5))
                    - 0.032 * sin(v * pi),
                    0.372 - 0.089 * j + 0.149 * t - 0.085 * v * (1 - 0.73 * t * t),
                )
            )

        shell(gill, w, plate, 15, 9, True)
        line(
            lambda t: gill(t, 0.91) + Z * (-0.013) + F * 0.006,
            lambda t: 0.017 * sin(pi * t),
            rib,
            aqua,
            16,
            8,
        )
        for i in range(6):
            stud(
                gill(0.137 + 0.127 * i, 0.91) + Z * (-0.019) + F * 0.012,
                0.007,
                rib,
                aqua,
            )
        scale(
            chest + Z * (0.452 - j * 0.073) + Y * 0.151,
            V((s * (0.251 - 0.015 * j), -0.02, -0.185)),
            Z * 0.09,
            Y * 0.078,
            rib,
            plate,
            True,
        )
for j in range(7):
    c = chest + Z * (0.069 + j * 0.092) + Y * 0.186
    oval(c, X * 0.053, Y * 0.041, Z * 0.061, plate, rib, 9, 8)
    spike(c, Y * 0.102 + Z * 0.058, rib, rim, 0.024)
for j in range(3):
    c = chest + F * 0.274 + Z * (0.366 - j * 0.15)
    oval(c, X * 0.028, Y * 0.013, Z * 0.054, aqua, rib, 13, 9)
    for s in sides:
        arc([c + Z * 0.094, c + s * X * 0.042, c - Z * 0.096], 0.011, rib, gold)
# Knotted side ropes threaded with scallop shells.
for j in range(2):
    line(
        lambda t: V(
            (
                0.246 * sin(t * tau),
                -0.192 * cos(t * tau),
                1.049 + 0.046 * j - 0.049 * cos(t * tau * 2 + 0.18 * j),
            )
        ),
        0.019,
        group("Root"),
        hem,
        48,
    )
for s in sides:
    for j in range(2):
        c = V((s * (0.109 + 0.044 * j), -0.193 + 0.034 * j, 1.029))
        d = V((0.073 * s, 0.021, -0.309 + 0.092 * j))
        line(lambda t: c + d * t + 0.016 * F * sin(t * 7), 0.009, group("Root"), gold)
        for i in range(4):
            p = c + d * (0.19 + i * 0.258) + 0.016 * F * sin((0.19 + i * 0.258) * 7)
            oval(p, X * 0.021, Y * 0.017, Z * 0.023, nail, group("Root"), 8, 5)
# The tethered dorsal pennants continue around the pelvic shield.
rootw = group("Root")
oval(V((0, 0, 0.966)), X * 0.195, Y * 0.178, Z * 0.135, clay, rootw, 17, 12)
for j in range(-2, 3):
    c = V((0.046 * j, -0.236 + 0.013 * j * j, 1.035 + 0.014 * j * j))
    scale(
        c,
        V((j * 0.032, -0.014, -0.467 + 0.061 * abs(j))),
        X * 0.04,
        F * 0.04,
        rootw,
        web if j % 2 else plate,
        j == 0,
    )
    scale(
        c + Y * 0.428,
        V((j * 0.023, 0.057, -0.381 + 0.061 * abs(j))),
        X * 0.049,
        Y * 0.039,
        rootw,
        clay,
    )
    stud(c + F * 0.009, 0.021, rootw, gold, 10)
for s in sides:
    for j in range(3):
        c = chest + V((s * (0.063 + j * 0.045), -0.187 + j * 0.018, 0.508))
        scale(c, V((s * 0.083, -0.072, -0.138)), X * 0.049, F * 0.052, rib, plate, True)
        scale(
            chest + V((s * (0.095 + j * 0.047), 0.149, 0.53)),
            V((s * 0.089, -0.022, -0.132)),
            X * 0.072,
            Y * 0.076,
            rib,
            plate,
        )
mask = group("Head")
jaw = group("Jaw")
sail = group("Sail")
oval(head, X * 0.131, Y * 0.167, Z * 0.169, plate, mask, 24, 15)
oval(head + F * 0.102 - Z * 0.074, X * 0.101, Y * 0.118, Z * 0.072, black, mask, 21, 13)
oval(head + F * 0.125 - Z * 0.107, X * 0.081, Y * 0.122, Z * 0.046, clay, jaw, 20, 10)
# A narrow wedge of light in the throat and a paired rack of hooked teeth.
for s in sides:
    arc(
        [
            head + F * 0.228 - Z * 0.1,
            head + X * s * 0.072 + F * 0.153 - Z * 0.084,
            head + X * s * 0.103 + F * 0.053 - Z * 0.063,
        ],
        0.012,
        jaw,
        aqua,
    )
    for j in range(8):
        c = head + V(
            (s * (0.009 + 0.012 * j), -0.223 + 0.0027 * j * j, -0.093 + 0.005 * j)
        )
        spike(c, V((0.003 * s, -0.014, 0.034 - 0.002 * j)), jaw, nail, 0.007)
        spike(c + 0.048 * Z, V((0.006 * s, 0.004, -0.029)), mask, rim, 0.007)
    for i in range(3):
        c = head + V((s * (0.076 + 0.022 * i), -0.151 + 0.046 * i, 0.007 + 0.02 * i))
        oval(c, X * 0.021, Y * 0.028, Z * 0.018, aqua, mask, 13, 8)
        oval(
            c + X * s * 0.014 + F * 0.017,
            X * 0.006,
            Y * 0.006,
            Z * 0.014,
            black,
            mask,
            8,
            5,
        )
        arc(
            [
                c - Z * 0.016 - F * 0.027,
                c + X * s * 0.019 - Z * 0.019,
                c + F * 0.024 - Z * 0.016,
            ],
            0.006,
            mask,
            rim,
        )
        scale(
            c + Z * 0.018,
            V((s * 0.085, 0.184, 0.098)),
            Z * 0.041,
            X * s * 0.039,
            mask,
            plate,
            True,
        )
        scale(
            head + V((s * 0.036, -0.211, -0.039 + 0.043 * i)),
            V((0.113 * s, 0.306, 0.173)),
            Z * 0.061,
            X * s * 0.04,
            mask,
            clay,
            True,
        )
    horn(head + X * 0.126 * s, V((0.091 * s, 0.082, 0.138)), mask)
    for j in range(2):
        scale(
            head + V((0.073 * s, -0.119 + 0.057 * j, 0.041)),
            V((0.062 * s, 0.248, 0.259 - 0.073 * j)),
            Y * 0.079,
            X * 0.051 * s,
            sail,
            web,
            True,
        )
# Ribbed central casque narrows at the bridge.
for j in range(3):
    c = head + V((0, -0.112 - 0.029 * j, 0.136 - 0.053 * j))
    scale(
        c,
        V((0, -0.08 + 0.016 * j, -0.106 + 0.009 * j)),
        X * (0.101 - 0.019 * j),
        F * 0.043,
        mask,
        clay,
        True,
    )
for s in sides:
    for j in range(2):
        scale(
            head + V((s * (0.052 + 0.053 * j), 0.121, 0.094)),
            V((0.042 * s, 0.054, -0.143)),
            X * 0.067,
            Y * 0.034,
            mask,
            plate,
        )


def crest(t, v):
    return head + V(
        (
            0.036 * sin(v * pi) * (1 - t),
            -0.224 + 0.44 * t + 0.296 * (1 - t) * v,
            -0.021 + 0.389 * t - 0.073 * v + 0.11 * sin(pi * v),
        )
    )


for s in sides:
    shell(
        lambda t, v: V((s * crest(t, v).x, crest(t, v).y, crest(t, v).z)),
        sail,
        web,
        17,
        13,
        True,
    )
    for i in range(6):
        line(
            lambda t: crest(t, 0.066 + i * 0.162) + X * s * 0.018 * sin(t * pi),
            lambda t: 0.007 * (1 - 0.82 * t),
            sail,
            rim,
            11,
            5,
        )
mesh.finish("Ebb lantern")


def pose(name, t, p, key, beat):
    def wave(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    step = float(name == "Move")
    fill = wave(1, 17, 22, 34)
    pull = wave(9, 25, 26, 39)
    rake = wave(24, 39, 39, 53)
    wake = wave(39, 51, 56, 73)
    crack = beat("Hit", 0.01, 0.249, 0.287, 0.673)
    recoil = beat("Hit", 0.28, 0.55, 0.671, 0.97)
    roar = beat("Victory", 0.04, 0.381, 0.612, 0.935)
    spread = beat("Victory", 0.327, 0.626, 0.733, 0.968)
    dive = beat("Yield", 0.01, 0.857)
    curl = beat("Yield", 0.346, 0.963)
    off = V(
        (
            0.024 * sin(p)
            + 0.043 * step * cos(p)
            - 0.095 * pull
            + 0.121 * rake
            - 0.067 * wake
            + 0.093 * crack
            - 0.055 * spread
            + 0.081 * dive,
            -0.021
            + 0.018 * cos(p)
            + 0.084 * pull
            - 0.161 * rake
            + 0.081 * crack
            - 0.051 * recoil
            - 0.035 * spread
            + 0.038 * dive,
            -0.042
            + 0.016 * sin(2 * p)
            - 0.061 * step
            - 0.031 * step * cos(2 * p)
            - 0.074 * fill
            - 0.163 * rake
            - 0.084 * wake
            - 0.051 * crack
            - 0.133 * recoil
            + 0.012 * roar
            - 0.102 * spread
            - 0.407 * dive,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        lift = max(0, sin(phase))
        target = h + step * (0.228 * F * cos(phase) + 0.151 * Z * lift**2)
        top, low, slide = solve(a, k, h, a + off, target, F + 0.46 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted() @ Q(X, 0.204 * lift**3 * step))
        key(
            f"Vane.{s}",
            top.slerp(Q(), 0.36)
            @ Q(
                Y,
                -s
                * (
                    0.119
                    + 0.034 * sin(p + s)
                    + 0.146 * rake
                    + 0.186 * crack
                    + 0.283 * dive
                ),
            ),
        )
    turn = Q(
        Z,
        -0.164
        + 0.111 * sin(p)
        + 0.254 * step * cos(p)
        + 0.947 * pull
        - 0.484 * rake
        - 0.898 * wake
        + 0.607 * crack
        - 0.381 * recoil
        + 0.381 * roar
        - 0.391 * spread
        + 0.476 * dive,
    ) @ Q(
        X,
        0.156
        + 0.051 * cos(p)
        + 0.162 * step
        - 0.249 * pull
        + 0.379 * rake
        + 0.108 * wake
        - 0.329 * crack
        + 0.321 * recoil
        - 0.438 * roar
        + 0.284 * spread
        + 0.682 * curl,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.184
            + 0.103 * sin(p)
            - 0.38 * pull
            + 0.467 * rake
            + 0.761 * wake
            - 0.493 * crack
            + 0.281 * recoil
            - 0.413 * roar
            + 0.246 * curl,
        )
        @ Q(
            X,
            -0.058
            + 0.063 * sin(p)
            - 0.102 * step
            + 0.192 * pull
            - 0.317 * rake
            + 0.372 * crack
            + 0.218 * recoil
            - 0.293 * roar
            + 0.307 * spread
            + 0.389 * curl,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.097
            + 0.091 * sin(p)
            + 0.18 * step
            + 0.258 * fill
            + 0.409 * rake
            + 0.241 * crack
            + 0.551 * roar
            + 0.109 * dive,
        ),
    )
    key(
        "Sail",
        Q(
            X,
            -0.033
            + 0.064 * cos(p)
            - 0.182 * step
            + 0.311 * fill
            - 0.436 * rake
            - 0.298 * crack
            + 0.252 * roar
            - 0.674 * curl,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        hand = s > 0
        if hand:
            target = V(
                (
                    0.563
                    + 0.054 * sin(p)
                    + 0.157 * pull
                    - 0.675 * rake
                    - 1.034 * wake
                    - 0.27 * crack
                    + 0.319 * roar
                    - 0.689 * spread
                    - 0.098 * curl,
                    -0.339
                    - 0.066 * cos(p)
                    + 0.344 * step * cos(p)
                    + 0.438 * pull
                    - 0.811 * rake
                    - 0.261 * wake
                    + 0.153 * crack
                    + 0.167 * roar
                    - 0.264 * spread
                    - 0.12 * curl,
                    1.028
                    + 0.056 * cos(p)
                    + 0.248 * step
                    + 0.718 * pull
                    + 0.302 * rake
                    + 0.011 * wake
                    + 0.142 * crack
                    + 0.963 * roar
                    - 0.044 * spread
                    + 0.071 * curl,
                )
            )
        else:
            target = V(
                (
                    -0.523
                    - 0.06 * sin(p)
                    + 0.29 * pull
                    - 0.088 * rake
                    + 0.158 * crack
                    - 0.404 * roar
                    + 0.483 * spread
                    - 0.096 * curl,
                    -0.363
                    + 0.036 * sin(p)
                    - 0.361 * step * cos(p)
                    - 0.393 * pull
                    + 0.612 * rake
                    + 0.204 * wake
                    + 0.125 * crack
                    + 0.147 * roar
                    - 0.317 * spread
                    + 0.167 * curl,
                    1.077
                    + 0.062 * sin(p)
                    + 0.194 * step
                    + 0.222 * pull
                    - 0.067 * rake
                    + 0.356 * wake
                    + 0.313 * crack
                    + 0.924 * roar
                    - 0.164 * spread
                    + 0.121 * curl,
                )
            )
        palm = (
            Q(
                Z,
                s
                * (
                    0.13
                    + 0.119 * sin(p)
                    + 0.362 * step
                    - 0.761 * pull
                    - 0.551 * rake
                    - 1.357 * wake
                    + 0.373 * crack
                    + 0.821 * roar
                    - 1.05 * spread
                    + 0.28 * dive
                ),
            )
            @ Q(
                X,
                1.067
                + 0.204 * cos(p + s)
                - 0.346 * step
                - 1.159 * pull
                - 1.011 * rake
                - 0.263 * wake
                - 0.593 * crack
                - 1.637 * roar
                + 0.319 * dive,
            )
            @ Q(
                Y,
                s
                * (
                    1.302
                    + 0.162 * sin(p)
                    - 0.634 * pull
                    - 0.241 * rake
                    + 0.526 * wake
                    - 0.467 * crack
                    - 0.718 * roar
                    + 0.43 * curl
                ),
            )
        )
        v = target - start
        target -= v.normalized() * max(
            0, v.length - (a - k).length - (k - h).length + 0.001
        )
        top, low, slide = solve(
            a, k, h, start, target, X * 0.54 * s + 0.84 * Y - 0.291 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", palm, target - h)
        key(
            f"Mantle.{s}",
            (turn.inverted() @ top).slerp(Q(), 0.478)
            @ Q(Y, -s * (0.051 * sin(p) + 0.261 * fill + 0.362 * roar + 0.168 * dive)),
        )
        key(
            f"Tide.{s}",
            Q(Y, 0.452 * sin(p) + 0.81 * pull + 0.538 * rake + 0.981 * roar),
            F
            * (
                0.029 * sin(p + s)
                + 0.115 * rake
                + 0.061 * crack
                + 0.111 * roar
                + 0.031 * curl
            ),
        )
        for i in range(5):
            pulse = (
                0.184
                + 0.139 * sin(p + 0.63 * i)
                + 0.136 * step
                + 0.372 * fill
                + 0.271 * rake
                + 0.17 * crack
                + 0.483 * roar
                - 0.134 * dive
            )
            key(f"Gill.{s}.{i}", Q(Z, -s * pulse) @ Q(X, 0.231 * pulse))
            bend = (
                0.341
                + 0.17 * sin(p + 0.73 * i + s)
                + 0.184 * step
                - 0.461 * pull
                - 0.244 * rake
                + 0.499 * wake
                + 0.325 * crack
                - 0.371 * roar
                + 0.366 * spread
                + 0.373 * dive
            )
            key(
                f"Ray.{s}.{i}",
                Q(
                    Z,
                    s
                    * (i - 2)
                    * (
                        0.081
                        + 0.02 * cos(p)
                        + 0.044 * pull
                        - 0.062 * wake
                        + 0.093 * roar
                    ),
                )
                @ Q(X, -bend),
            )
            key(f"Tip.{s}.{i}", Q(X, -0.651 * bend))


bake(rig, (96, 34, 78, 25, 97, 81), pose)
