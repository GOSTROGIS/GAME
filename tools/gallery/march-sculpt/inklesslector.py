"""Inkless Lector. Living Annotation, Hollow Abbey.
Blender 4.3.2 -- inklesslector.py -- inkless_lector/model.glb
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
rng = random.Random(89543)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Inkless Lector", bpy.data.armatures.new("The invisible choir")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.003))
chest = V((0, 0.004, 1.205))
head = V((0, -0.012, 1.893))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((s * 0.413, 0.015, 1.015))
    k = V((s * 0.428, -0.018 - s * 0.061, 0.559))
    h = V((s * 0.456, 0.006 - s * 0.166, 0.124))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.167 * F, f"Shin.{s}")
    a = V((0.215 * s, -0.016, 1.722))
    k = V((0.381 * s, -0.122, 1.462))
    h = V((0.465 * s, -0.343, 1.242))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.15 * F, "Root")
    joint(f"Leaf.{s}", k + 0.045 * F, k + 0.045 * F - 0.29 * Z, f"Forearm.{s}")
# The five rays are different lengths. The thumb rolls in from behind the palm.
digits = {}
for s in sides:
    h = arms[s][2]
    for i, (u, v, length) in enumerate(
        [
            (-0.056, 0.057, 0.112),
            (-0.04, 0.143, 0.124),
            (-0.009, 0.151, 0.134),
            (0.022, 0.146, 0.126),
            (0.05, 0.131, 0.093),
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
# Raised letters turn edge-on beneath the leather between recitations.
for j in range(7):
    h = arms[1][2]
    c = h + F * (0.032 + j * 0.015) + Z * 0.022
    joint(f"Verse.{j}", c, c + Z * 0.037, "Hand.1")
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


vellum = mesh.front = surface(
    "Burnished parchment", (0.42, 0.337, 0.235), 0.099, 0.705, cloth="linen"
)
hem = surface("Cut edge", (0.371, 0.234, 0.127), 0.211, 0.56)
silk = surface("Ivory stain", (0.625, 0.5, 0.346), 0.151, 0.648)
salt = surface("Stone dust", (0.674, 0.579, 0.49), 0.113, 0.63)
clay = surface("Tallow", (0.425, 0.338, 0.273), 0.171, 0.563, cloth="iron")
nail = surface("Alabaster", (0.705, 0.612, 0.487), 0.313, 0.344)
hemp = surface("Soaked hemp", (0.191, 0.126, 0.089), 0.051, 0.734, cloth="linen")
pitch = surface("Worn knots", (0.096, 0.047, 0.029), 0.011, 0.86)
fiber = surface("Frayed bast", (0.354, 0.263, 0.181), 0.048, 0.662)
wax = surface("Sealing wax", (0.143, 0.035, 0.019), 0.119, 0.409)
gold = surface("Chalcedony", (0.654, 0.419, 0.157), 0.61, 0.416)
night = surface("Abbey dusk", (0.015, 0.009, 0.005), 0.019, 0.949)
ink = surface("Living Annotation", (0.959, 0.682, 0.274), 0.102, 0.481, 2.651)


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


# Each load-bearing rope turns over on four smaller strands.
# Local guide axes keep the plait continuous through shoulder and heel bends.
def braid(points, guide, width, turns, plies=4):
    centers = [v for v, b in points]

    def wt(t):
        a = t * (len(points) - 1)
        i = min(len(points) - 2, int(a))
        n, m = points[i][1], points[i + 1][1]
        return group(n) if n == m else mix(n, m, ease(a - i))

    def frame(t):
        y = (
            path(centers, min(1, t + 0.002)) - path(centers, max(0, t - 0.002))
        ).normalized()
        x = y.cross(guide).normalized()
        return x, x.cross(y)

    count = round(turns * 22)
    line(lambda t: path(centers, t), width * 0.529, wt, pitch, count // 2, 10)
    for j in range(plies):

        def cable(t, phase=0):
            angle = t * tau * turns + j * tau / plies
            x, y = frame(t)
            lift = 0.581 + 0.047 * sin(2 * t * tau * turns + j * pi / 2)
            d = cos(angle) * x + sin(angle) * y
            side = -sin(angle) * x + cos(angle) * y
            c = path(centers, t) + d * lift * width
            if phase:
                small = t * tau * turns * 3 + phase
                c += width * 0.447 * (cos(small) * d + sin(small) * side)
            return c

        line(cable, width * 0.463, wt, hemp if j != 1 else pitch, count, 8)
        for i in range(3):
            line(
                lambda t: cable(t, (i + 1) * pi * 0.737),
                width * 0.069,
                wt,
                pitch if i == 0 else fiber,
                count,
                4,
            )
        for i in range(int(turns * 1.34)):
            t = rand(0.08, 0.88)
            d = cable(t) - path(centers, t)
            arc(
                [
                    cable(t) + d * 0.45,
                    cable(t + 0.011) + d * 0.57,
                    cable(t + 0.023) + d * 0.783,
                ],
                lambda u: 0.0014 * (1 - u) + 0.00009,
                wt(t),
                fiber,
                4,
                3,
            )


# A loop joins the two feet three centimetres above the stones.
left = legs[-1][2]
right = legs[1][2]
braid(
    [
        (left, "Foot.-1"),
        (left + 0.072 * X - 0.049 * Z, "Foot.-1"),
        (V((-0.17, 0.064, 0.061)), "Foot.-1"),
        (V((0.17, 0.064, 0.061)), "Foot.1"),
        (right - 0.072 * X - 0.049 * Z, "Foot.1"),
        (right, "Foot.1"),
    ],
    Y,
    0.036,
    5.21,
)

for s in sides:
    a, k, h = legs[s]
    up = f"Thigh.{s}"
    lo = f"Shin.{s}"
    elbow = arms[s][1]
    braid(
        [
            (h, f"Foot.{s}"),
            (h + 0.14 * Z, lo),
            (k - 0.032 * Z, lo),
            (k + 0.084 * Z, up),
            (a, up),
            (a + Z * 0.219 + Y * 0.044, "Chest"),
            (elbow + Y * 0.044, f"Arm.{s}"),
        ],
        X,
        0.036,
        7.24,
    )
    # Carved feet with a flexed instep, raised veins and turned toes.
    foot = group(f"Foot.{s}")
    along = (F + X * s * 0.77).normalized()
    cross = Z.cross(along)

    def footform(t, v):
        dist, width, height, r = profile(
            [
                (-0.071, 0.0001, 0.074, 0.001),
                (-0.056, 0.042, 0.066, 0.043),
                (-0.02, 0.051, 0.071, 0.071),
                (0.026, 0.053, 0.071, 0.071),
                (0.086, 0.055, 0.059, 0.046),
                (0.127, 0.069, 0.037, 0.037),
                (0.179, 0.061, 0.031, 0.03),
                (0.195, 0.003, 0.031, 0.005),
            ],
            t,
        )
        a = tau * v
        return (
            h
            + along * dist
            + cross * width * cos(a)
            + Z * (max(-0.12394, height - 0.124 + r * sin(a)))
        )

    grid(31, 24, lambda t, v: (footform(t, v), foot, (v, t)), clay)
    for i in range(5):
        lateral = (i - 2) * s * 0.026
        b = h + along * 0.169 + cross * lateral - 0.089 * Z
        c = b + along * (0.063 - 0.007 * i) + 0.082 * lateral * cross - Z * 0.014
        r = 0.0185 - i * 0.00148
        line(
            lambda t: b.lerp(c, t) + 0.009 * sin(pi * t) * Z,
            lambda t: r * (1 + 0.104 * cos(3 * pi * t)),
            foot,
            clay,
            9,
            9,
        )
        oval(c, r * cross, 0.022 * along, 0.017 * Z, clay, foot, 10, 6)
        oval(
            c + 0.013 * Z, r * 0.716 * cross, 0.014 * along, 0.005 * Z, nail, foot, 9, 5
        )
        arc(
            [
                b + Z * 0.013,
                b - along * 0.063 + Z * 0.061,
                h + 0.022 * Z + cross * lateral * 0.64,
            ],
            0.0029,
            foot,
            salt,
            10,
            4,
        )
    for j in range(3):
        loop(
            h + Z * (j * 0.017 - 0.019),
            X * 0.049,
            Y * 0.053,
            0.006,
            foot,
            hemp if j != 1 else pitch,
        )
    # A second cord climbs to the hood, with the arm splitting off at the knot.
    a, k, h = arms[s]
    up = f"Arm.{s}"
    lo = f"Forearm.{s}"
    hand = f"Hand.{s}"
    braid(
        [
            (head + Z * 0.001, "Head"),
            (head + X * s * 0.096 - 0.053 * Z, "Chest"),
            (a, "Chest"),
            (a.lerp(k, 0.67), up),
            (k, up),
            (k.lerp(h, 0.62), lo),
            (h, hand),
        ],
        Y,
        0.046,
        5.27,
    )
    for j in range(3):
        p = k - 0.031 * Z + j * 0.027 * Z
        loop(p, X * 0.058, Y * 0.059, 0.008, group(up), fiber if j == 2 else hemp, 19)
    # Open scroll sleeves twist with the elbow. The trailing flap hangs from its own root.
    d = (h - k).normalized()
    x = (X - X.dot(d) * d).normalized()
    y = d.cross(x)

    def cuff(t, v):
        theta = tau * v - 0.57 * t
        radius = 0.066 + 0.022 * cos(pi * t) ** 4 + 0.003 * sin(17 * theta)
        return (
            k.lerp(h, t)
            + (0.012 * cos(4 * theta) * t**3 - 0.029 * (1 - t) ** 3) * d
            + radius * (cos(theta) * x + sin(theta) * y)
        )

    grid(31, 42, lambda t, v: (cuff(t, v), group(lo), (v, t)), vellum, True)
    for t in (0.023, 0.096, 0.888, 0.974):
        line(lambda u: cuff(t, u), 0.0045, group(lo), hem, 39)
    for j in range(12):
        v = (j + 0.5) / 12
        line(lambda t: cuff(0.101 + t * 0.779, v), 0.0021, group(lo), silk, 18, 4)
        for i in range(6):
            t = 0.148 + i * 0.121

            def letter(u):
                return cuff(
                    t + 0.038 * sin(pi * u * (1 + (i + j) % 3)), v + 0.054 * u
                ) + 0.0018 * (cos(v * tau) * x + sin(v * tau) * y)

            line(letter, 0.002, group(lo), hem, 8, 4)
            if (j + i) % 3 == 0:
                stud(letter(0.52), 0.003, group(lo), gold)
    w = group(f"Leaf.{s}")

    def banner(t, v):
        length = (0.39 if s < 0 else 0.734) + 0.032 * sin(v * 23) + 0.063 * sin(v * 11)
        return (
            k
            + F * 0.042
            + X
            * s
            * (0.064 + 0.039 * t - 0.018 * sin(2 * pi * t) + 0.026 * sin(v * 9 + t * 4))
            + Y * (0.208 * (v - 0.5) + 0.048 * t * t)
            - Z * (length * t + 0.021 * cos(13 * v) * t**8)
        )

    grid(38, 19, lambda t, v: (banner(t, v), w, (v, t)), vellum)
    for v in (0.045, 0.213, 0.789, 0.956):
        line(lambda t: banner(t, v), 0.0034, w, hem, 32, 4)
    for i in range(11):
        t = 0.061 + 0.079 * i
        line(
            lambda v: banner(t + 0.026 * sin(pi * v * (i % 3 + 1)), 0.27 + v * 0.461),
            0.003,
            w,
            hem,
            12,
            4,
        )
        stud(banner(t + 0.031, 0.511), 0.0046, w, gold, 6)
    for i in range(14):
        p = banner(1, i / 14)
        arc(
            [p, p - Z * 0.026, p + X * rand(-0.021, 0.031) - Z * rand(0.046, 0.091)],
            0.00145,
            w,
            silk,
            5,
            4,
        )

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

# A two-sided vaulted hood. Its throat recedes into the raised rope bridge.
mask = group("Head")


def hood(t, v):
    a = (v - 0.5) * 2.48
    depth = 0.187 - 0.36 * t
    span = 0.13 + 0.025 * sin(t * pi) - 0.056 * t**4
    crest = 0.286 + 0.081 * sin(t * pi) - 0.131 * t**3
    z = crest * cos(a) - 0.047 - 0.097 * t - 0.027 * abs(sin(8 * a)) * t**7
    return (
        head
        + X * (span * sin(a) + 0.013 * sin(a * 11) * sin(pi * t))
        + F * (depth - 0.057 * abs(a) + 0.016 * cos(7 * a) * t**7)
        + Z * z
    )


grid(39, 42, lambda t, v: (hood(t, v), mask, (v, t)), vellum)
grid(
    31,
    38,
    lambda t, v: (hood(t, v) - Z * 0.009 - X * 0.009 * (v - 0.5), mask, (v, t)),
    pitch,
    True,
)
for v in (0, 0.024, 0.976, 1):
    line(lambda t: hood(t, v), 0.0042, mask, hem, 34)
for t in (0, 0.028, 0.92, 0.978):
    line(lambda v: hood(t, v), 0.0043, mask, silk, 44)
    studs(
        lambda v: hood(t, v) + F * 0.003, mask, 22, 0.0035, gold if t < 0.018 else hem
    )
for i in range(8):
    v = (i + 0.5) / 8
    line(lambda t: hood(0.05 + 0.869 * t, v), 0.0017, mask, hem, 36, 4)
    for j in range(6):
        t = 0.075 + j * 0.119
        arc(
            [
                hood(t, v),
                hood(t + 0.025, v + 0.034),
                hood(t + 0.083, v - 0.037),
                hood(t + 0.101, v + 0.017),
            ],
            0.0022,
            mask,
            silk,
            8,
            4,
        )
for s in sides:
    # The linen flares out from a single rolled seam on each cheek.
    def pleat(t, v):
        start = hood(v, 0.5 + s * 0.5)
        end = (
            head
            + X * s * (0.152 + 0.06 * v)
            + Z * (-0.057 - 0.047 * v - 0.018 * sin(19.4 * v))
            + Y * (0.214 * v - 0.116)
        )
        return (
            start.lerp(end, t)
            + X * s * (0.011 * sin(pi * t) + 0.009 * cos(v * 32) * t)
            + Z * 0.013 * sin(t * pi * 2)
        )

    grid(13, 44, lambda t, v: (pleat(t, v), mask, (v, t)), vellum, s > 0)
    line(lambda u: pleat(u, 0), 0.004, mask, silk, 18, 5)
    line(lambda u: pleat(1, u), 0.004, mask, hem, 42, 5)
    for j in range(9):
        line(lambda t: pleat(t, 0.064 + j * 0.104), 0.0018, mask, hem, 10, 4)
    for j in range(26):
        c = pleat(1, rand(0.021, 0.958))
        arc(
            [c, c - Z * 0.012, c + X * s * 0.013 - Z * rand(0.013, 0.033)],
            0.0011,
            mask,
            silk,
            5,
            4,
        )
# Closed back arch and dim inner folds leave a broad, eyeless opening.
grid(
    25,
    32,
    lambda t, v: (hood(1, v).lerp(head + Y * 0.057 - Z * 0.031, t), mask, (v, t)),
    vellum,
)
grid(
    27,
    32,
    lambda t, v: (hood(0.896, v).lerp(head + Y * 0.024 - Z * 0.011, t), mask, (v, t)),
    night,
    True,
)
for j in range(7):
    c = head + V((0.127, -0.046, -0.024))
    line(
        lambda t: c
        + V(
            (
                0.055 * cos(t * tau),
                0.049 * sin(t * tau),
                0.033 * sin(t * 2 * tau + j * 0.38) + 0.009 * (j - 3),
            )
        ),
        0.0067,
        mask,
        fiber if j % 3 else hemp,
        30,
        5,
    )

# Seven miniature glyphs slide through the skin as the voice reaches the palm.
for j in range(7):
    c = arms[1][2] + F * (0.032 + j * 0.015) + Z * 0.022
    w = group(f"Verse.{j}")
    line(
        lambda t: c + X * (t - 0.5) * 0.076 + F * 0.004 * sin(t * tau * (j % 3 + 1)),
        0.00235,
        w,
        ink,
        20,
        4,
    )
    for i in range(3):
        a = c + X * 0.022 * (i - 1)
        loop(a, X * 0.0056, F * (0.006 + 0.002 * (j % 2)), 0.0018, w, ink, 10, 4)
    stud(c + 0.042 * X, 0.0028, w, gold)
mesh.finish("First reading, without ink")


def pose(name, t, p, key, beat):
    def word(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    step = float(name == "Move")
    draw = word(3, 18, 26, 43)
    inscribe = word(12, 29, 33, 44)
    reach = word(29, 46.9, 46.9, 71)
    reply = word(49, 66, 69, 88)
    stagger = beat("Hit", 0.014, 0.252, 0.297, 0.781)
    recover = beat("Hit", 0.328, 0.627, 0.699, 0.984)
    preach = beat("Victory", 0.062, 0.244, 0.633, 0.878)
    hear = beat("Victory", 0.251, 0.519, 0.737, 0.972)
    mute = beat("Yield", 0.041, 0.513)
    fall = beat("Yield", 0.309, 0.964)
    sway = sin(p)
    off = V(
        (
            0.021 * sway
            + 0.051 * step * cos(p)
            + 0.119 * draw
            - 0.153 * reach
            + 0.107 * stagger
            - 0.066 * preach
            + 0.118 * mute,
            -0.009 * cos(p)
            + 0.063 * draw
            - 0.173 * reach
            + 0.088 * stagger
            - 0.038 * recover
            - 0.036 * preach
            - 0.087 * fall,
            -0.012
            - 0.008 * sin(2 * p)
            - 0.067 * step
            - 0.03 * step * cos(2 * p)
            - 0.054 * draw
            - 0.145 * reach
            - 0.066 * stagger
            - 0.073 * recover
            - 0.217 * mute
            - 0.31 * fall,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        lift = max(0, sin(phase))
        target = h + step * (0.197 * F * cos(phase) + 0.121 * Z * lift**2)
        top, low, slide = solve(a, k, h, a + off, target, F + 0.27 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
    turn = (
        Q(
            Z,
            -0.321
            + 0.087 * sway
            + 0.21 * step * sin(p)
            + 0.55 * draw
            - 0.44 * reach
            + 0.18 * reply
            + 0.492 * stagger
            - 0.147 * recover
            + 0.146 * preach
            - 0.189 * hear
            + 0.54 * mute,
        )
        @ Q(
            X,
            0.052
            + 0.025 * cos(p)
            + 0.093 * step
            - 0.151 * inscribe
            + 0.352 * reach
            - 0.304 * stagger
            + 0.225 * recover
            - 0.117 * preach
            + 0.565 * fall,
        )
        @ Q(
            Y,
            -0.094
            + 0.047 * sin(p)
            - 0.19 * draw
            + 0.149 * stagger
            + 0.117 * hear
            - 0.375 * fall,
        )
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.232
            + 0.104 * cos(p)
            - 0.227 * draw
            + 0.388 * reach
            + 0.122 * reply
            - 0.338 * stagger
            - 0.429 * preach
            + 0.221 * hear
            - 0.306 * mute,
        )
        @ Q(
            X,
            0.101
            + 0.033 * sin(p)
            - 0.042 * step
            + 0.247 * inscribe
            - 0.324 * reach
            + 0.183 * reply
            - 0.218 * stagger
            + 0.251 * recover
            - 0.184 * preach
            + 0.212 * hear
            + 0.489 * fall,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s > 0:
            target = V(
                (
                    0.506
                    + 0.023 * sway
                    - 0.376 * draw
                    - 0.311 * reach
                    - 0.162 * stagger
                    - 0.209 * preach
                    + 0.106 * hear
                    - 0.056 * fall,
                    -0.493
                    - 0.062 * cos(p)
                    + 0.156 * step * cos(p)
                    + 0.139 * draw
                    - 0.526 * reach
                    + 0.189 * stagger
                    - 0.072 * recover
                    + 0.21 * preach
                    - 0.123 * hear
                    + 0.176 * fall,
                    1.561
                    + 0.067 * sway
                    - 0.293 * step
                    - 0.058 * draw
                    + 0.169 * inscribe
                    - 0.173 * reach
                    - 0.134 * reply
                    - 0.292 * stagger
                    + 0.291 * preach
                    + 0.112 * hear
                    - 0.344 * fall,
                )
            )
            palm = (
                Q(
                    Z,
                    0.542
                    + 0.102 * sway
                    - 1.08 * draw
                    - 0.693 * reach
                    + 0.381 * stagger
                    - 0.36 * preach
                    - 0.22 * fall,
                )
                @ Q(
                    X,
                    -0.352
                    + 0.094 * cos(p)
                    + 0.54 * step
                    - 0.722 * inscribe
                    + 0.646 * reach
                    + 0.51 * stagger
                    - 0.439 * preach
                    - 0.384 * hear
                    + 1.349 * fall,
                )
                @ Q(
                    Y,
                    -0.174
                    + 0.158 * sway
                    + 0.983 * draw
                    + 0.262 * reach
                    - 0.63 * stagger
                    - 0.637 * hear,
                )
            )
        else:
            target = V(
                (
                    -0.657
                    - 0.041 * sway
                    + 0.212 * draw
                    - 0.081 * reach
                    + 0.077 * reply
                    + 0.224 * stagger
                    + 0.202 * preach
                    - 0.148 * hear
                    + 0.029 * fall,
                    -0.19
                    - 0.061 * cos(p)
                    - 0.179 * step * cos(p)
                    - 0.26 * draw
                    + 0.161 * reach
                    - 0.16 * stagger
                    - 0.093 * preach
                    - 0.16 * fall,
                    1.163
                    + 0.047 * cos(p)
                    + 0.397 * draw
                    + 0.262 * reach
                    + 0.245 * stagger
                    - 0.048 * recover
                    + 0.59 * preach
                    + 0.121 * hear
                    + 0.109 * mute,
                )
            )
            palm = (
                Q(
                    Z,
                    -0.368
                    + 0.091 * sway
                    + 0.746 * draw
                    - 0.383 * reach
                    + 0.718 * preach
                    + 0.126 * fall,
                )
                @ Q(
                    X,
                    1.207
                    + 0.104 * sin(p)
                    + 0.167 * step
                    - 1.59 * draw
                    - 0.93 * reach
                    - 0.441 * stagger
                    - 1.66 * preach
                    + 0.201 * hear
                    - 0.214 * fall,
                )
                @ Q(
                    Y,
                    0.71
                    + 0.117 * cos(p)
                    + 0.716 * draw
                    + 0.152 * stagger
                    + 0.741 * preach
                    - 0.416 * fall,
                )
            )
        v = target - start
        target -= v.normalized() * max(
            0, v.length - (a - k).length - (k - h).length + 0.001
        )
        top, low, slide = solve(a, k, h, start, target, X * 0.76 * s + 0.268 * Y - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", palm, target - h)
        key(
            f"Leaf.{s}",
            low.inverted()
            @ Q(
                X,
                -0.062
                + 0.091 * sin(p + s)
                - 0.096 * step
                - 0.238 * draw
                + 0.446 * reach
                - 0.291 * reply
                + 0.382 * stagger
                - 0.203 * recover
                - 0.167 * preach
                - 0.319 * fall,
            )
            @ Q(
                Y,
                -s
                * (
                    0.053
                    + 0.086 * cos(p)
                    + 0.193 * step
                    + 0.232 * draw
                    + 0.217 * stagger
                    + 0.104 * preach
                    + 0.783 * fall
                ),
            ),
        )
        for i in range(5):
            curl = (
                (0.257 + 0.139 * (i > 1) + 0.158 * (s < 0))
                + 0.126 * sin(p + i * 0.77)
                + 0.106 * step
                + 0.648 * draw
                - 0.41 * reach
                + 0.309 * stagger
                - 0.243 * preach
                + 0.223 * hear
                + 0.432 * mute
                - 0.188 * fall
            )
            if i == 0:
                curl *= 0.481
            key(
                f"Ray.{s}.{i}",
                Q(
                    Z,
                    s
                    * (i - 2)
                    * (
                        0.043
                        + 0.012 * cos(p)
                        - 0.082 * draw
                        + 0.076 * reach
                        + 0.061 * preach
                    ),
                )
                @ Q(X, -curl),
            )
            key(f"Tip.{s}.{i}", Q(X, -0.829 * curl - 0.143 * sin(p + 0.2 * i)))
    for i in range(7):
        show = word(7 + i * 3, 19 + i * 3, 48 + i, 62 + i * 2) + beat(
            "Victory", 0.05 + i * 0.028, 0.22 + i * 0.029, 0.604, 0.883
        )
        key(
            f"Verse.{i}",
            Q(Z, 0.072 * sin(2 * p + 0.42 * i) * show),
            Z * (-0.025 + 0.052 * show),
        )


bake(rig, (109, 44, 92, 27, 109, 88), pose)
