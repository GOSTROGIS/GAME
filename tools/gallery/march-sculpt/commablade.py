"""Comma-Blade Ascetic. The unbroken clause, Hollow Abbey.
Blender 4.3.2 -- commablade.py -- comma_blade/model.glb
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
rng = random.Random(124017)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Comma Blade", bpy.data.armatures.new("Written on air")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.309))
chest = V((0, 0.004, 1.482))
head = V((0, -0.01, 1.973))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((s * 0.179, -0.144, 1.343))
    k = V((s * 0.449, -0.073 - s * 0.074, 0.727))
    h = V((s * 0.33, 0.06 - s * 0.122, 0.221))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.167 * F, f"Shin.{s}")
    a = V((0.291 * s, 0.004, 1.727))
    k = V((0.546 * s, -0.016, 1.473))
    h = legs[s][0]
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.15 * F, "Root")
    joint(f"Pennon.{s}", legs[s][1], legs[s][1] - 0.319 * Z, f"Shin.{s}")
anchor = arms[-1][1]
joint("Wake", anchor, anchor - 0.241 * X, "Root")
# The five rays are different lengths. The thumb rolls in from behind the palm.
digits = {}
for s in sides:
    h = arms[s][2]
    for i, (u, v, length) in enumerate(
        [
            (-0.056, 0.057, 0.101),
            (-0.04, 0.143, 0.124),
            (-0.009, 0.151, 0.128),
            (0.022, 0.146, 0.116),
            (0.05, 0.131, 0.087),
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


vellum = mesh.front = surface(
    "Pumice linen", (0.317, 0.293, 0.257), 0.099, 0.705, cloth="linen"
)
hem = surface("Cut edge", (0.371, 0.234, 0.127), 0.211, 0.56)
silk = surface("Ivory stain", (0.625, 0.5, 0.346), 0.151, 0.648)
salt = surface("Stone dust", (0.674, 0.579, 0.49), 0.113, 0.63)
clay = surface("Tallow", (0.351, 0.325, 0.286), 0.171, 0.563, cloth="iron")
nail = surface("Alabaster", (0.705, 0.612, 0.487), 0.313, 0.344)
hemp = surface("Soaked hemp", (0.313, 0.179, 0.076), 0.051, 0.734, cloth="linen")
pitch = surface("Worn knots", (0.096, 0.047, 0.029), 0.011, 0.86)
fiber = surface("Frayed bast", (0.544, 0.399, 0.219), 0.048, 0.662)
gold = surface("Chalcedony", (0.654, 0.419, 0.157), 0.61, 0.416)
night = surface("Abbey dusk", (0.015, 0.009, 0.005), 0.019, 0.949)
violet = surface("Knapped violet", (0.148, 0.073, 0.177), 0.547, 0.434, cloth="iron")
plum = surface("Plum shale", (0.337, 0.196, 0.322), 0.521, 0.382, cloth="iron")
opal = surface("Luminous fracture", (0.747, 0.491, 0.752), 0.549, 0.392, 0.612)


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


# The body is one rope from toe to toe, travelling over the brow.
def binding(c, d, w, r):
    u = d.orthogonal().normalized()
    v = d.cross(u).normalized()
    for j in range(3):
        line(
            lambda t: c
            + d * ((0.009 * j - 0.012) + 0.025 * sin(2 * tau * t + j * 0.622))
            + r * (u * cos(tau * t) + v * sin(tau * t)),
            0.012,
            w,
            hemp if j != 1 else pitch,
            31,
            7,
        )
        line(
            lambda t: c
            + d * ((0.009 * j - 0.012) + 0.025 * sin(2 * tau * t + j * 0.622))
            + (r + 0.012) * (u * cos(tau * t) + v * sin(tau * t)),
            0.002,
            w,
            fiber,
            32,
            4,
        )


left = legs[-1][2]
right = legs[1][2]
braid(
    [
        (left, "Foot.-1"),
        (left + 0.055 * X - 0.073 * Z, "Foot.-1"),
        (V((-0.161, 0.133, 0.073)), "Foot.-1"),
        (V((0.161, 0.133, 0.073)), "Foot.1"),
        (right - 0.055 * X - 0.073 * Z, "Foot.1"),
        (right, "Foot.1"),
    ],
    Y,
    0.037,
    4.11,
    3,
)
for s in sides:
    a, k, h = legs[s]
    up = f"Thigh.{s}"
    low = f"Shin.{s}"
    foot = group(f"Foot.{s}")
    braid(
        [
            (h, low),
            (h.lerp(k, 0.47) + 0.012 * s * X, low),
            (k, low),
            (k.lerp(a, 0.263) + 0.037 * s * X, up),
            (k.lerp(a, 0.684), up),
            (a, up),
        ],
        Y,
        0.041,
        5.77,
        3,
    )
    # Pointed foot, high heel and shallow channels down all five extensor tendons.
    along = (F + X * s * 0.89).normalized()
    cross = Z.cross(along)

    def footform(t, v):
        dist, width, height, r = profile(
            [
                (-0.064, 0.0001, 0.17, 0.001),
                (-0.044, 0.041, 0.172, 0.048),
                (-0.01, 0.057, 0.171, 0.061),
                (0.039, 0.052, 0.139, 0.069),
                (0.079, 0.048, 0.092, 0.047),
                (0.103, 0.058, 0.051, 0.046),
                (0.142, 0.058, 0.029, 0.029),
                (0.158, 0.002, 0.031, 0.004),
            ],
            t,
        )
        a = tau * v
        return (
            h
            + along * dist
            + cross * width * cos(a)
            + Z * (max(0.00016, height + r * sin(a)) - 0.221)
        )

    grid(26, 22, lambda t, v: (footform(t, v), foot, (v, t)), clay)
    for i in range(5):
        lateral = (i - 2) * s * 0.023
        b = h + along * 0.129 + cross * lateral - 0.194 * Z
        c = b + along * (0.063 - 0.007 * i) + 0.082 * lateral * cross - Z * 0.009
        r = 0.0152 - i * 0.00126
        line(
            lambda t: b.lerp(c, t) + 0.008 * sin(pi * t) * Z,
            lambda t: r * (1 + 0.104 * cos(3 * pi * t)),
            foot,
            clay,
            9,
            9,
        )
        oval(c, r * cross, 0.022 * along, 0.016 * Z, clay, foot, 10, 6)
        oval(
            c + 0.013 * Z, r * 0.716 * cross, 0.014 * along, 0.005 * Z, nail, foot, 9, 5
        )
        arc(
            [
                b + Z * 0.013,
                b - along * 0.044 + Z * 0.067,
                h + 0.044 * along + cross * lateral * 0.67,
            ],
            0.0022,
            foot,
            salt,
            12,
            4,
        )
    binding(h, Z, foot, 0.052)
    # Narrow strips of reused sailcloth lace between the moving calves.
    w = group(f"Pennon.{s}")

    def tail(t, v):
        return (
            k
            + X * s * (0.013 - 0.111 * v - 0.071 * t + 0.018 * sin(4 * t + 6 * v))
            + Y * (0.028 + 0.079 * v + 0.054 * sin(5 * t))
            - 0.426 * Z * t
            + Z * (0.039 * v + 0.019 * cos(29 * v) * t**5 - 0.093 * v * (1 - t))
        )

    grid(29, 24, lambda t, v: (tail(t, v), w, (v, t)), vellum)
    for v in [0, 0.113, 0.877, 0.976]:
        line(lambda t: tail(t, v), 0.0033, w, hem, 23, 4)
    for j in range(7):
        t = 0.089 + j * 0.115
        line(
            lambda v: tail(t + 0.026 * sin(tau * v), 0.219 + v * 0.526),
            0.0019,
            w,
            gold,
            11,
            4,
        )
        stud(tail(t, 0.539), 0.003, w, silk)
    for j in range(14):
        a0 = tail(1, j / 14)
        arc(
            [
                a0,
                a0 + Y * 0.009 - Z * 0.012,
                a0 + X * rand(-0.023, 0.012) - Z * rand(0.021, 0.061),
            ],
            0.0013,
            w,
            silk,
            5,
            4,
        )
    a, k, h = arms[s]
    up = f"Arm.{s}"
    lo = f"Forearm.{s}"
    hand = f"Hand.{s}"
    braid(
        [
            (head + V((0.132 * s, -0.079, -0.012)), "Head"),
            (a.lerp(head, 0.451) - Y * 0.038, "Chest"),
            (a, "Chest"),
            (a.lerp(k, 0.65) + Z * 0.021, up),
            (k, lo),
            (k.lerp(h, 0.342) - Z * 0.056, lo),
            (k.lerp(h, 0.763) - Z * 0.017, lo),
            (h, hand),
        ],
        Y,
        0.041,
        5.879,
        3,
    )
    binding(h, F, group(hand), 0.052)
    # Loose tiers of embroidered cuffs suspend from the shoulders.
    d = (k - a).normalized()
    u = Y.cross(d).normalized()
    v = d.cross(u)
    for i in range(4):

        def cuff(t, q):
            b = tau * q
            r = 0.052 + 0.007 * i + 0.028 * t * t + 0.004 * cos(17 * b)
            return (
                a
                + d * (0.079 - 0.039 * i + t * (0.062 + 0.01 * cos(6 * b)))
                + r * (u * cos(b) + v * sin(b))
                - Z * 0.041 * t * t
            )

        grid(9, 31, lambda t, q: (cuff(t, q), group(up), (q, t)), vellum)
        for t in (0.145, 0.961):
            line(lambda q: cuff(t, q), 0.0031, group(up), hem, 36, 4)
        for j in range(17):
            q = (j + 0.481 * (i % 2)) / 17
            line(lambda t: cuff(t, q + 0.019 * t), 0.0019, group(up), silk, 6, 3)
            stud(cuff(0.585, q), 0.0029, group(up), gold)
# A deep arch of braided rope is braced by sewn ribs on the trailing roof.
mask = group("Head")


def cowl(t, v):
    theta = (v - 0.5) * 2.807
    s = sin(theta)
    c = cos(theta)
    width = 0.131 + 0.064 * sin(pi * t) - 0.069 * t * t
    return head + V(
        (
            s * width + 0.058 * c * c - 0.021 * t + 0.009 * sin(theta * 12) * t,
            -0.157 + 0.373 * t + 0.073 * abs(s),
            -0.044 + 0.347 * c - 0.122 * t * t + 0.019 * cos(theta * 7) * t**3,
        )
    )


grid(31, 42, lambda t, v: (cowl(t, v), mask, (v, t)), vellum)
grid(
    27,
    38,
    lambda t, v: (cowl(t, v) - Z * 0.012 - X * 0.012 * (v - 0.5), mask, (v, t)),
    pitch,
    True,
)
grid(
    24,
    42,
    lambda t, v: (cowl(0.758, v).lerp(head + Y * 0.12 - Z * 0.028, t), mask, (v, t)),
    night,
    True,
)
grid(
    24,
    42,
    lambda t, v: (cowl(1, v).lerp(head + Y * 0.163 - Z * 0.027, t), mask, (v, t)),
    vellum,
)
braid([(cowl(0.021, i / 10), "Head") for i in range(11)], Y, 0.029, 5.124, 3)
for j in range(11):
    v = (j + 0.5) / 11
    line(lambda t: cowl(t, v), 0.0044, mask, hem, 27)
    for i in range(6):
        t = i * 0.131 + 0.122
        line(
            lambda q: cowl(t + 0.06 * q, v + 0.023 * sin(pi * q * 2)),
            0.0024,
            mask,
            silk,
            9,
            4,
        )
        stud(cowl(t, v), 0.003, mask, gold)
for t in (0.101, 0.866, 0.927, 0.976):
    line(lambda v: cowl(t, v), 0.003, mask, hem, 39)
for s in sides:

    def side(t, v):
        p = cowl(v, 0.5 + s * 0.5)
        end = head + V(
            (
                s * (0.166 + 0.11 * v),
                -0.068 + 0.218 * v,
                -0.087 - 0.113 * v + 0.019 * cos(17 * v),
            )
        )
        return p.lerp(end, t) + X * s * (0.014 * sin(t * pi) + 0.009 * cos(12 * v) * t)

    grid(15, 24, lambda t, v: (side(t, v), mask, (v, t)), vellum, s > 0)
    for t in (0.092, 0.939, 1):
        line(lambda v: side(t, v), 0.004, mask, hem, 31, 5)
    for j in range(12):
        line(lambda t: side(t, j / 12), 0.0021, mask, silk, 11, 4)
binding(cowl(0.022, 0.029) - Z * 0.004, Z, mask, 0.031)
binding(cowl(0.022, 0.976) - Z * 0.006, Z, mask, 0.043)
# A rift in the shape of a punctuation mark. Both surfaces roll back toward
# the hand. Twisting its plane leaves the far rim visible past the elbow.
w = group("Wake")
tilt = Q(Z, -0.591)


def comma(t, v, side=1):
    a = 0.58 + 4.64 * t
    r = 0.419 - 0.087 * t + 0.049 * sin(t * 4)
    width = (0.028 + 0.096 * sin(pi * t) ** 0.65) * (0.06 + 0.94 * (1 - t**13))
    return anchor + tilt @ V(
        (
            -0.348 + (r + width * (v - 0.5)) * cos(a),
            0.18
            + 0.096 * sin(1.179 * a)
            + 0.051 * (v - 0.5)
            + side * (0.005 + 0.018 * sin(pi * v)) * sin(t * pi) ** 0.3,
            0.049 + (r + width * (v - 0.5)) * sin(a) + 0.019 * cos(18 * t) * (v - 0.5),
        )
    )


for s in sides:
    for i, m in enumerate((plum, violet, plum)):
        a, b = [0.0, 0.073, 0.886, 1][i : i + 2]
        grid(
            75,
            6,
            lambda t, v: (comma(t, a + (b - a) * v, s), w, (v * 0.167, t)),
            m,
            s > 0,
        )
    for v in (0.063, 0.889):
        line(
            lambda t: comma(t, v, s),
            lambda t: 0.003 * sin(pi * t),
            w,
            opal if v < 0.1 else plum,
            81,
            4,
        )
    for j in range(18):
        t = 0.046 + 0.051 * j
        line(
            lambda v: comma(t + 0.01 * cos(pi * v * 2), 0.217 + 0.566 * v, s),
            0.0017,
            w,
            plum,
            8,
            4,
        )
for v in (0, 1):
    grid(75, 3, lambda t, b: (comma(t, v, -1 + 2 * b), w, (b, t)), plum, v == 0)
# The first strip disappears into a thick knot behind the upper arm.
arc(
    [anchor, anchor + tilt @ V((0.057, 0.14, 0.103)), comma(0, 0.5)],
    lambda t: 0.013 + 0.013 * sin(t * pi),
    w,
    violet,
    17,
    9,
)
binding(anchor + tilt @ V((0.023, 0.051, 0.039)), tilt @ (Y + Z).normalized(), w, 0.03)
mesh.finish("The unbroken clause")


def pose(name, t, p, key, beat):
    def ink(a, b, c, d):
        return beat("Attack", a / 83, b / 83, c / 83, d / 83)

    step = float(name == "Move")
    pinch = ink(4, 18, 24, 38)
    hide = ink(13, 26, 27, 41)
    slash = ink(25, 42, 42, 58)
    turnback = ink(43, 54, 59, 77)
    flinch = beat("Hit", 0.01, 0.204, 0.257, 0.731)
    arrest = beat("Hit", 0.294, 0.657, 0.719, 0.984)
    bow = beat("Victory", 0.053, 0.349, 0.395, 0.688)
    rise = beat("Victory", 0.385, 0.682, 0.735, 0.979)
    lose = beat("Yield", 0.039, 0.647)
    kneel = beat("Yield", 0.34, 0.967)
    off = V(
        (
            0.036 * sin(p)
            + 0.059 * step * cos(p)
            - 0.111 * pinch
            + 0.187 * slash
            + 0.09 * turnback
            - 0.097 * flinch
            + 0.073 * rise
            + 0.107 * lose,
            -0.014 * cos(p)
            + 0.074 * pinch
            - 0.314 * slash
            - 0.048 * turnback
            + 0.107 * flinch
            - 0.094 * bow
            + 0.089 * lose,
            -0.031
            - 0.023 * sin(p)
            - 0.094 * step
            - 0.037 * step * cos(2 * p)
            - 0.137 * pinch
            - 0.228 * slash
            - 0.124 * turnback
            - 0.206 * flinch
            - 0.072 * arrest
            - 0.248 * bow
            + 0.012 * rise
            - 0.245 * lose
            - 0.412 * kneel,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        lift = max(0, sin(phase))
        target = h + step * (0.172 * F * cos(phase) + 0.127 * Z * lift**2)
        top, low, slide = solve(
            a, k, h, a + off, target, X * s + 0.241 * F + 0.361 * Y * slash
        )
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Pennon.{s}",
            Q(
                X,
                -0.032
                + 0.076 * sin(p + s)
                - 0.186 * step
                + 0.263 * pinch
                - 0.22 * slash
                + 0.31 * turnback
                + 0.394 * flinch
                - 0.174 * bow
                + 0.161 * rise
                + 0.463 * kneel,
            ),
        )
    turn = (
        Q(
            Z,
            0.071
            + 0.116 * sin(p)
            + 0.24 * step * cos(p)
            - 0.578 * hide
            + 0.814 * slash
            + 0.86 * turnback
            - 0.582 * flinch
            + 0.296 * arrest
            - 0.178 * bow
            + 0.418 * rise
            - 0.344 * lose,
        )
        @ Q(
            X,
            0.083
            + 0.042 * cos(p)
            + 0.088 * step
            - 0.172 * pinch
            + 0.481 * slash
            + 0.136 * turnback
            - 0.197 * flinch
            + 0.296 * arrest
            + 0.642 * bow
            - 0.251 * rise
            + 0.591 * kneel,
        )
        @ Q(
            Y,
            -0.051
            + 0.069 * sin(p)
            + 0.294 * hide
            - 0.209 * slash
            + 0.179 * flinch
            - 0.194 * rise
            - 0.599 * kneel,
        )
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.038
            + 0.162 * cos(p)
            + 0.478 * hide
            - 0.701 * slash
            - 0.437 * turnback
            + 0.272 * flinch
            - 0.31 * bow
            - 0.179 * rise
            + 0.241 * lose,
        )
        @ Q(
            X,
            -0.068
            + 0.078 * sin(p)
            - 0.107 * step
            + 0.338 * pinch
            - 0.389 * slash
            + 0.233 * flinch
            + 0.391 * bow
            - 0.263 * rise
            + 0.552 * kneel,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        direct = (
            X * s * (0.878 - 0.741 * slash)
            + Y
            * (
                0.183
                + 0.417 * (1 - slash)
                + 0.169 * sin(p + s)
                + 0.241 * step
                + 0.449 * hide
                + 0.297 * flinch
                + 0.134 * rise
                - 0.641 * kneel
            )
            + Z
            * (-0.342 + 0.148 * sin(p) - 0.521 * flinch + 0.381 * rise - 0.265 * kneel)
        )
        if s < 0:
            direct += F * (1.43 * slash + 0.984 * turnback + 0.466 * bow)
        else:
            direct += Y * (0.517 * slash - 0.87 * pinch + 0.31 * turnback)
        top, low, slide = solve(a, k, h, start, h, direct)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        palm = (
            Q(
                Z,
                -s
                * (
                    0.346
                    + 0.147 * sin(p + s)
                    + 0.294 * step
                    + 0.196 * pinch
                    - 0.763 * slash
                    - 0.38 * turnback
                    + 0.581 * flinch
                    - 0.378 * bow
                    + 0.233 * rise
                    - 0.599 * kneel
                ),
            )
            @ Q(
                X,
                -1.083
                - 0.094 * cos(p)
                + 0.209 * step
                + 0.18 * pinch
                + 0.913 * slash
                + 0.181 * turnback
                + 0.794 * flinch
                + 0.47 * bow
                - 0.294 * rise
                + 1.391 * kneel,
            )
            @ Q(
                Y,
                -s
                * (
                    1.284
                    + 0.064 * sin(p)
                    - 0.793 * hide
                    - 0.441 * slash
                    + 0.221 * flinch
                    + 0.674 * bow
                    - 0.396 * rise
                    - 0.841 * kneel
                ),
            )
        )
        key(f"Hand.{s}", palm)
        for i in range(5):
            curl = (
                0.176
                + 0.127 * (s > 0)
                + 0.143 * sin(p + i * 0.522 + s)
                + 0.228 * step
                + 0.621 * pinch
                - 0.268 * slash
                + 0.403 * flinch
                + 0.351 * bow
                - 0.208 * rise
                + 0.441 * kneel
            )
            key(
                f"Ray.{s}.{i}",
                Q(
                    Z,
                    s
                    * (i - 2)
                    * (
                        0.043
                        + 0.025 * cos(p)
                        - 0.079 * pinch
                        + 0.05 * slash
                        + 0.067 * rise
                    ),
                )
                @ Q(X, -curl),
            )
            key(f"Tip.{s}.{i}", Q(X, -0.832 * curl))
        if s < 0:
            elbow = start + top @ (k - a)
            swing = (
                Q(
                    Z,
                    -0.578
                    + 0.088 * sin(p)
                    + 0.192 * step
                    - 0.32 * hide
                    + 2.552 * slash
                    + 2.131 * turnback
                    - 0.392 * flinch
                    + 0.277 * arrest
                    + 0.352 * bow
                    - 0.212 * rise
                    - 0.399 * kneel,
                )
                @ Q(
                    X,
                    0.183
                    + 0.127 * cos(p)
                    + 0.361 * step
                    - 0.774 * hide
                    - 0.545 * slash
                    + 0.53 * turnback
                    + 0.673 * flinch
                    + 0.519 * bow
                    - 0.544 * rise
                    + 0.837 * kneel,
                )
                @ Q(
                    Y,
                    -0.044
                    + 0.129 * sin(p)
                    - 0.264 * step
                    + 0.782 * pinch
                    - 0.227 * slash
                    - 0.893 * turnback
                    - 0.491 * flinch
                    - 0.279 * bow
                    + 0.872 * rise
                    + 0.169 * kneel,
                )
            )
            key("Wake", swing @ tilt.inverted(), elbow - anchor)


bake(rig, (111, 41, 83, 23, 106, 84), pose)
