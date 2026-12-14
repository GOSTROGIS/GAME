"""Cantor Oss. Voice Beneath Stone.
Blender 4.3.2 -- cantoross.py -- cantor_oss/model.glb
"""

import bpy, sys
from math import atan2, sin, cos, pi, tau, sqrt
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
rng = random.Random(58631)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Cantor Oss", bpy.data.armatures.new("Litany Beneath Stone")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.353))
head = V((0, 0, 1.681))
eye = V((0, -0.046, 0.969))
b = bones.new("Root")
b.head = root
b.tail = head
joint("Head", head, head + Z * 0.718, "Root")
joint("Eye", eye, eye + F * 0.298, "Root")
joint("Gaze", eye + F * 0.366 + Z * 0.149, eye + F * 0.477 + Z * 0.149, "Eye")
joint("Maw", V((0, -0.382, 1.998)), V((0, -0.382, 1.791)), "Head")
joint("Ring", V((0, 0, 1.841)), V((0, 0, 2.713)), "Root")
joint("Chalice", V((0, 0.083, 0.223)), V((0, 0.083, 0.568)), "Root")
sides = (-1, 1)
for s in sides:
    joint(
        f"Fang.{s}",
        V((0.439 * s, 0.044, 0.357)),
        V((0.66 * s, 0.023, 0.782)),
        "Chalice",
    )


def point(a):
    return V(
        (
            0.906 * sin(a),
            0.181 * sin(a * 3 + 0.57) + 0.363 * max(0, -cos(a)) ** 4,
            1.877 + 0.839 * cos(a),
        )
    )


urns = []
for i in range(11):
    a = 0.581 + 0.494 * i
    c = point(a)
    urns.append(c)
    joint(f"Urn.{i}", c, c - Z * 0.091, "Ring")
    joint(f"Name.{i}", c + F * 0.084, c + F * 0.227, f"Urn.{i}")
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
            if label == "Quayside bronze":
                d *= 0.276
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


bronze = mesh.front = surface(
    "Basilica bronze", (0.164, 0.109, 0.074), 0.682, 0.436, cloth="iron"
)
gold = surface("Patina", (0.357, 0.212, 0.104), 0.748, 0.347, cloth="iron")
rim = surface("Relief", (0.411, 0.303, 0.191), 0.77, 0.389, cloth="iron")
slate = surface("Bell stone", (0.144, 0.128, 0.142), 0.259, 0.677, cloth="iron")
shale = surface("Burial shale", (0.073, 0.061, 0.077), 0.317, 0.62, cloth="iron")
ink = surface("Ink", (0.013, 0.009, 0.017), 0.237, 0.344)
vine = surface("Night roots", (0.063, 0.037, 0.077), 0.311, 0.61, cloth="iron")
violet = surface("Violet core", (0.157, 0.061, 0.237), 0.228, 0.36, 0.686)
fire = surface("Choir flame", (0.661, 0.349, 0.86), 0.271, 0.247, 1.287)
song = surface("Litany", (0.442, 0.163, 0.637), 0.249, 0.316, 0.87)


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


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=gold, gauge=0.006, n=22):
    u, v = axes(d)
    loop(c, r * u, r * v, gauge, w, m, n, 5)


# A through fracture. The edges cross two courses of bronze, with
# a separate inner wall so the mouth has depth in strict profile.
w = group("Head")


def bell(t, v, inner=0):
    r, z, g, shift = profile(
        [
            (0.583, 1.408, 0.288, 0.168),
            (0.526, 1.493, 0.507, 0.087),
            (0.441, 1.676, 0.769, 0.031),
            (0.386, 1.915, 0.926, 0.14),
            (0.356, 2.133, 0.48, 0.289),
            (0.339, 2.286, 0.027, 0.298),
            (0.309, 2.412, 0, 0.193),
            (0.203, 2.489, 0, 0.119),
            (0.089, 2.515, 0, 0.0),
        ],
        t,
    )
    a = shift + g + v * (tau - 2 * g)
    a += 0.051 * sin(77 * t + v * 2) * min(1, g * 3) * abs(2 * v - 1) ** 8
    r -= 0.037 * inner
    return V((r * sin(a), -r * cos(a), z))


for k in (0, 1):
    grid(79, 63, lambda t, v: (bell(t, v, k), w, (v, t)), ink if k else bronze, bool(k))
    for i in (0, 1):
        if not k:
            grid(79, 6, lambda t, v: (bell(t, i, v), w, (v, t)), slate, i == 1)
            line(lambda t: bell(t, i), 0.0062, w, gold, 71, 5)
    grid(7, 54, lambda t, v: (bell(k, v, t), w, (v, t)), gold, k == 0)
for t in (
    0.011,
    0.039,
    0.137,
    0.154,
    0.201,
    0.212,
    0.571,
    0.609,
    0.701,
    0.732,
    0.781,
    0.817,
    0.847,
    0.894,
    0.95,
):
    line(
        lambda v: bell(t, v),
        0.0094,
        w,
        gold if t not in (0.137, 0.701, 0.817) else rim,
        49,
        7,
    )
for i in range(26):
    v = (i + 0.16) / 26
    stud(bell(0.108, v), 0.012, w, rim)
    for s in sides:
        line(lambda t: bell(0.091 + 0.039 * t, v + 0.012 * s * t), 0.004, w, gold, 9, 5)
for j in range(3):
    p = V(((j - 1) * 0.109, 0, 2.502))
    loop(p, (X if j != 1 else Y) * 0.086, Z * 0.113, 0.027, w, bronze)
    loop(p, (X if j != 1 else Y) * 0.101, Z * 0.118, 0.006, w, rim)
# Four hollow voices open across a web of luminous roots.
w = group("Maw")
for j in range(4):
    c = V((0.016 + 0.052 * cos(j * 2), -0.217, 2.187 - 0.192 * j))
    r = 0.077 + 0.051 * sin(j * 1.08)
    for i in range(4):

        def mouth(t):
            q = t * tau
            return c + V(
                (
                    r * cos(q),
                    0.018 * sin(q * 4 + 1.58 * i),
                    r * 0.811 * sin(q) + 0.012 * sin(q * 3 + i),
                )
            )

        line(mouth, 0.018, w, vine if i % 2 else ink, 33, 6)
        line(lambda t: mouth(t) + F * 0.017, 0.0036, w, violet, 31, 4)
    for s in sides:
        p = c + X * s * r
        arc(
            [
                p,
                p + V((s * 0.071, 0.044, 0.034)),
                p + V((s * 0.083, 0.071, -0.028)),
                V((s * 0.298, -0.071, c.z + 0.027)),
            ],
            0.014,
            w,
            vine,
            21,
        )
# The orbit bends behind the casting and returns in front at the base.
w = group("Ring")
for k in range(5):

    def chain(t):
        a = tau * t
        return point(a) + 0.021 * V((sin(33 * a + k), cos(22 * a + k), sin(26 * a + k)))

    line(chain, 0.012, w, vine if k else violet, 159, 6)
for s in sides:
    arc(
        [V((s * 0.109, 0, 2.56)), V((s * 0.124, -0.051, 2.654)), point(0.109 * s)],
        0.021,
        w,
        gold,
        17,
    )
for j, c in enumerate(urns):
    w = group(f"Urn.{j}")
    d = V((c.x * 0.14, -0.621, -0.861)).normalized()
    x, y = axes(d)

    def pot(t, v):
        l, r = profile(
            [
                (-0.12, 0.005),
                (-0.089, 0.072),
                (-0.034, 0.092),
                (0.021, 0.094),
                (0.077, 0.069),
                (0.109, 0.046),
                (0.121, 0.053),
                (0.122, 0.039),
                (0.089, 0.033),
                (0.061, 0.002),
            ],
            t,
        )
        a = tau * v
        return c + d * l + r * (x * cos(a) + y * sin(a))

    grid(27, 22, lambda t, v: (pot(t, v), w, (t, v)), shale)
    for t in (0.119, 0.513, 0.673, 0.807):
        line(lambda v: pot(t, v), 0.0056, w, gold, 22, 6)
    for i in range(7):
        line(
            lambda t: pot(0.071 + 0.576 * t, (i + 0.164 * sin(7 * t + j)) / 7),
            0.0041,
            w,
            bronze,
            13,
            5,
        )
    oval(c + d * 0.119, x * 0.034, y * 0.034, d * 0.008, ink, w, 16, 7)
    w = group(f"Name.{j}")
    p = c + d * 0.127
    stud(p, 0.019, w, fire, 11)
    for k in range(3):
        a = k * tau / 3
        line(
            lambda t: p
            + d * 0.067 * t
            + 0.021 * (x * sin(a + t * 4) + y * cos(a + t * 4)) * sin(pi * t),
            lambda t: 0.005 * (1 - 0.982 * t),
            w,
            song,
            11,
            5,
        )
# The smaller eye sits in a radial stone cup. Every wedge is closed
# along the radial cut, giving the lower course a visible underside.
w = group("Eye")
for i in range(28):
    rise = rand(-0.009, 0.01)

    def cup(t, v):
        r, z = profile(
            [
                (0.167, 0.061),
                (0.307, 0.081),
                (0.478, 0.107),
                (0.524, 0.097),
                (0.526, -0.022),
                (0.416, -0.086),
                (0.289, -0.099),
                (0.153, -0.091),
                (0.167, 0.061),
            ],
            t,
        )
        q = (i + v * 0.973) * tau / 28
        return eye + V(
            (r * cos(q), r * 0.87 * sin(q), z + rise - 0.088 * max(0, -sin(q)))
        )

    grid(19, 5, lambda t, v: (cup(t, v), w, (t, v)), slate if i % 4 else shale)
    for j in (0, 1):
        p = (
            cup(0.02, j)
            - Z * 0.066
            + V((0.131 * cos(tau * i / 28), 0.131 * sin(tau * i / 28), 0))
        )
        grid(17, 3, lambda t, v: (p.lerp(cup(t, j), v), w, (t, v)), shale, j == 1)
for j in range(7):
    a = (j + 1) * tau / 7
    p = eye + 0.116 * (X * cos(a) + Y * sin(a))
    arc(
        [
            p,
            p + Z * 0.177,
            p + Z * 0.279 - X * 0.061,
            p + Z * 0.396 + X * 0.071,
            p + Z * 0.549 + Y * 0.021,
        ],
        0.023,
        w,
        vine,
        27,
        7,
    )
    line(
        lambda t: p + Z * 0.484 * t + X * 0.046 * sin(12 * t + j),
        0.004,
        w,
        violet,
        29,
        5,
    )
c = eye + F * 0.366 + Z * 0.149
oval(c, X * 0.191, Y * 0.134, Z * 0.112, ink, w, 29, 17)
for s in sides:

    def lid(t):
        return c + V(((t - 0.5) * 0.472, -0.119 * sin(pi * t), s * 0.117 * sin(t * pi)))

    line(lid, 0.029, w, bronze, 31, 9)
    line(lambda t: lid(t) + F * 0.024, 0.005, w, rim, 31, 5)
    for j in range(13):
        p = lid((j + 0.5) / 13)
        stud(p + F * 0.024, 0.008, w, gold)
w = group("Gaze")
p = c + F * 0.128
oval(p, X * 0.076, Y * 0.021, Z * 0.072, vine, w, 22, 14)
loop(p + F * 0.017, X * 0.059, Z * 0.054, 0.007, w, song)
oval(p + F * 0.022, X * 0.013, Y * 0.008, Z * 0.047, ink, w, 13, 11)
stud(p + F * 0.033 + X * 0.022 + Z * 0.034, 0.009, w, fire)
# A split crescent beneath the cup, hung from a fine network of fibres.
for s in sides:
    w = group(f"Fang.{s}")

    def moon(t, v):
        a = 0.071 + 1.427 * t
        b = v * tau
        r = 0.047 + 0.025 * sin(t * pi) - 0.044 * t**6
        return V(
            (
                s * (0.727 + r * cos(b)) * sin(a),
                0.028 + 0.121 * r / 0.071 * sin(b),
                0.951 - (0.687 + r * cos(b)) * cos(a),
            )
        )

    grid(51, 17, lambda t, v: (moon(t, v), w, (t, v)), shale, s == 1)
    for v in (0, 0.362, 0.471, 0.75):
        line(lambda t: moon(t, v), 0.005, w, gold, 39, 5)
    for j in range(7):
        p = moon((j + 0.11) / 7, 0.719)
        arc(
            [p, p + V((s * 0.026, -0.066, 0.022)), p + V((s * 0.071, -0.097, 0.087))],
            lambda t: 0.024 * (1 - 0.986 * t),
            w,
            slate,
            11,
            5,
        )
        a = eye + V((0.051 * s * j, 0.04, -0.06))
        arc(
            [a, a - Z * 0.143, p + Y * 0.076 + Z * 0.076, p],
            0.006,
            group("Chalice"),
            vine,
            19,
            5,
        )
    for j in range(3):
        line(
            lambda t: moon(t, 0.073 * j + 0.047 * sin(t * 29)), 0.003, w, violet, 51, 4
        )
mesh.finish("Litany Beneath Stone")


def pose(name, t, p, key, beat):
    def answer(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    gather = answer(2, 19, 27, 44)
    lift = answer(14, 34, 42, 56)
    open_ = answer(29, 46, 51, 69)
    wave = answer(37, 48, 48, 66)
    settle = answer(47, 66, 69, 85)
    hit = beat("Hit", 0.019, 0.141, 0.24, 0.567)
    chime = beat("Hit", 0.206, 0.518, 0.67, 0.953)
    eyeup = beat("Victory", 0.046, 0.262, 0.361, 0.542)
    toll = beat("Victory", 0.263, 0.598, 0.741, 0.958)
    sigh = beat("Yield", 0.052, 0.527)
    rest = beat("Yield", 0.411, 0.977)
    off = V(
        (
            0.019 * sin(p)
            + 0.119 * walk * sin(p)
            - 0.079 * gather
            + 0.071 * lift
            - 0.099 * settle
            + 0.152 * hit
            - 0.118 * chime
            + 0.139 * eyeup
            - 0.141 * toll
            + 0.128 * sigh,
            0.016 * cos(p)
            + 0.114 * gather
            - 0.293 * open_
            + 0.103 * settle
            + 0.156 * hit
            - 0.097 * chime
            - 0.083 * eyeup
            + 0.032 * toll
            + 0.115 * rest,
            0.041 * sin(2 * p)
            + 0.055 * walk * (1 + cos(p))
            - 0.076 * gather
            + 0.161 * lift
            - 0.061 * open_
            + 0.107 * settle
            + 0.052 * hit
            - 0.079 * chime
            + 0.097 * eyeup
            + 0.213 * toll
            - 0.044 * sigh
            - 0.016 * rest,
        )
    )
    key("Root", Q(), off)
    key(
        "Head",
        Q(
            Z,
            0.067 * sin(p)
            + 0.176 * walk * cos(p)
            + 0.26 * gather
            - 0.319 * lift
            + 0.086 * open_
            - 0.272 * settle
            + 0.382 * hit
            - 0.233 * chime
            + 0.479 * eyeup
            - 0.308 * toll
            + 0.287 * rest,
        )
        @ Q(
            X,
            0.041 * cos(2 * p)
            + 0.126 * walk
            - 0.199 * gather
            - 0.137 * lift
            + 0.368 * open_
            - 0.244 * settle
            - 0.384 * hit
            + 0.279 * chime
            - 0.213 * eyeup
            + 0.218 * toll
            + 0.393 * rest,
        ),
    )
    key(
        "Maw",
        Q(
            Y,
            0.064 * cos(p)
            + 0.099 * walk
            - 0.172 * gather
            + 0.224 * open_
            - 0.194 * settle
            - 0.34 * hit
            + 0.198 * chime
            - 0.243 * toll
            + 0.361 * sigh,
        ),
        F
        * (
            0.009 * sin(3 * p)
            + 0.013 * walk
            + 0.037 * gather
            + 0.169 * open_
            - 0.041 * settle
            + 0.082 * hit
            + 0.068 * toll
            - 0.071 * rest
        ),
    )
    key(
        "Eye",
        Q(
            Z,
            0.107 * sin(p)
            + 0.186 * walk * cos(p)
            - 0.273 * gather
            + 0.476 * lift
            - 0.096 * open_
            + 0.313 * settle
            - 0.443 * hit
            + 0.357 * chime
            - 0.637 * eyeup
            + 0.526 * toll
            - 0.399 * sigh,
        )
        @ Q(
            X,
            0.051 * cos(p)
            + 0.106 * walk
            + 0.099 * lift
            - 0.227 * open_
            + 0.244 * hit
            - 0.186 * eyeup
            + 0.207 * toll
            + 0.479 * rest,
        ),
    )
    key(
        "Gaze",
        Q(
            X,
            0.128 * sin(p)
            + 0.244 * walk
            - 0.155 * gather
            + 0.347 * lift
            - 0.17 * open_
            + 0.39 * hit
            - 0.246 * eyeup
            + 0.131 * toll
            - 0.246 * rest,
        ),
        X
        * (
            0.031 * cos(p)
            + 0.041 * walk
            - 0.063 * gather
            + 0.054 * lift
            - 0.056 * settle
            + 0.072 * hit
            - 0.066 * chime
            + 0.067 * eyeup
            - 0.041 * toll
        ),
    )
    key(
        "Chalice",
        Q(
            Z,
            0.084 * cos(p)
            + 0.217 * walk
            + 0.161 * gather
            - 0.274 * open_
            + 0.296 * hit
            - 0.137 * chime
            + 0.293 * eyeup
            - 0.279 * toll
            + 0.227 * rest,
        ),
    )
    for s in sides:
        key(
            f"Fang.{s}",
            Q(
                Y,
                s
                * (
                    0.031 * sin(p + s)
                    + 0.079 * walk
                    - 0.129 * gather
                    + 0.074 * lift
                    + 0.157 * open_
                    - 0.137 * settle
                    + 0.203 * hit
                    - 0.082 * chime
                    - 0.123 * eyeup
                    + 0.166 * toll
                    - 0.163 * sigh
                ),
            ),
        )
    ringrot = Q(
        Y,
        0.081 * sin(p)
        + 0.127 * walk * cos(p)
        + 0.336 * gather
        - 0.399 * lift
        - 0.148 * open_
        + 0.386 * settle
        - 0.473 * hit
        + 0.269 * chime
        + 0.557 * eyeup
        - 0.823 * toll
        + 0.499 * rest,
    ) @ Q(
        Z,
        0.027 * cos(p)
        + 0.063 * walk
        - 0.097 * gather
        + 0.111 * open_
        - 0.174 * hit
        + 0.097 * toll
        + 0.137 * rest,
    )
    key("Ring", ringrot)
    anchor = V((0, 0, 1.841))
    for j, c in enumerate(urns):
        pulse = answer(2 + 2.26 * j, 8 + 2.26 * j, 16 + 2.26 * j, 23 + 2.26 * j)
        tilt = Q(
            X,
            0.161 * sin(p + 0.67 * j)
            + 0.257 * walk * cos(p + j * 0.76)
            - 0.273 * gather
            + 0.489 * pulse
            + 0.619 * open_
            - 0.387 * settle
            - 0.427 * hit
            + 0.243 * chime
            + 0.343 * eyeup
            - 0.563 * toll
            + 0.617 * rest,
        )
        key(f"Urn.{j}", tilt, Z * 0.039 * pulse)
        origin = (
            off
            + anchor
            + ringrot @ (c - anchor + Z * 0.039 * pulse + tilt @ (F * 0.084))
        )
        goal = V(
            (
                (j - 5) * 0.19,
                -2.223 + 0.022 * (j - 5) ** 2,
                1.167 + 0.141 * sin(j * 1.671),
            )
        )
        d = ringrot @ tilt
        key(
            f"Name.{j}",
            d.inverted().slerp(Q(), 1 - wave)
            @ Q(
                Z,
                0.21 * sin(p + j)
                + 0.38 * walk
                + 0.39 * gather
                + 0.47 * open_
                - 0.31 * hit
                + 0.76 * toll
                + 0.31 * rest,
            ),
            d.inverted() @ ((goal - origin) * wave) + F * 0.193 * pulse,
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
