"""The River That Remembers Backward. Reverse Catchment.
Blender 4.3.2 -- riverremembersbackward.py -- river_remembers_backward/model.glb
"""

import bpy, sys
from math import exp, atan2, sin, cos, pi, tau, sqrt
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
rng = random.Random(340677)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "The River That Remembers Backward", bpy.data.armatures.new("Ebb and flow")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0.041, 1.218))
b = bones.new("Root")
b.head = root
b.tail = root + Z * 0.137
locations = [
    (-1.023, -0.597, 0.69),
    (-0.639, -0.182, 0.713),
    (-0.179, 0.239, 1.056),
    (0.243, -0.316, 1.478),
    (0.676, 0.202, 1.728),
    (1.077, 0.477, 1.836),
]
points = [V(p) for p in locations]
joint("Head", points[0], points[0] + F * 0.231, "Root")
joint("Iris", points[0] + F * 0.193, points[0] + F * 0.265, "Head")
joint("Spate", points[0] + F * 0.232, points[0] + F * 0.391, "Head")
sides = (-1, 1)
for j, c in enumerate(points[1:], 1):
    joint(f"Echo.{j}", c, c + F * 0.198, "Root")
    for s in sides:
        joint(f"Curl.{s}.{j}", c, c + Z * 0.374 * s, f"Echo.{j}")
for s in sides:
    joint(f"Ebb.{s}", root, root + X * 0.463 * s, "Root")
    for j in range(5):
        c = points[j].lerp(points[j + 1], 0.663)
        joint(f"Dew.{s}.{j}", c, c + Z * 0.069 * s, f"Ebb.{s}")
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


tide = mesh.front = surface(
    "Moonlit tide", (0.059, 0.113, 0.146), 0.648, 0.287, cloth="iron"
)
ink = surface("Black water", (0.009, 0.017, 0.023), 0.461, 0.272)
skin = surface("Faces", (0.247, 0.307, 0.337), 0.733, 0.316)
silver = surface("Whitecaps", (0.429, 0.536, 0.549), 0.688, 0.247)
lead = surface("Rust line", (0.112, 0.109, 0.098), 0.661, 0.439, cloth="iron")
jade = surface("Slate eddies", (0.034, 0.067, 0.069), 0.327, 0.323, cloth="iron")
gold = surface("Aperture", (0.309, 0.267, 0.191), 0.651, 0.287)
light = surface("Last reflection", (0.407, 0.648, 0.731), 0.299, 0.227, 0.89)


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


def g(x, a, w):
    return exp(-(((x - a) / w) ** 2))


def jointname(j):
    return "Head" if j == 0 else f"Echo.{j}"


def river(t):
    return path(points, t)


def weight(t):
    value = t * 5
    k = min(4, int(value))
    return mix(jointname(k), jointname(k + 1), ease(value - k))


# The river has a lenticular cross section. The crown runs across
# the silver brows, the deeper current doubles back behind them.
for j in range(27):
    a = j * tau / 27

    def current(t):
        r = 0.108 + 0.086 * sin(15 * t + a * 0.139) ** 2
        q = a + 0.79 * cos(9 * t) + 0.21 * sin(21 * t + a)
        return river(t) + V((0.076 * sin(21 * t + a), 0.183 + r * cos(q), r * sin(q)))

    line(
        current,
        lambda t: 0.043 + 0.013 * sin(23 * t + a),
        weight,
        tide if j % 4 else jade,
        85,
        7,
    )
    line(
        lambda t: current(t) + F * 0.044,
        0.0036,
        weight,
        silver if j % 2 else lead,
        89,
        5,
    )
for s in sides:
    w = group(f"Ebb.{s}")
    for j in range(13):
        a = j * 0.71

        def ebb(t):
            p = river(t)
            return p + V(
                (
                    0.113 * cos(17 * t + a),
                    -0.133 * cos(13 * t + a * 0.199),
                    s * (0.201 + 0.124 * sin(19 * t) + 0.061 * sin(27 * t + a)),
                )
            )

        line(
            ebb,
            lambda t: 0.003 + 0.018 * sin(pi * t) ** 0.601,
            w,
            tide if j % 2 else jade,
            69,
            6,
        )
    for j in range(5):
        w = group(f"Dew.{s}.{j}")
        p = points[j].lerp(points[j + 1], 0.663)
        for i in range(9):
            a = rand(0.171, 0.804)
            c = p + V((rand(-0.079, 0.079), rand(-0.096, 0.111), s * a * 0.46))
            oval(
                c,
                X * 0.009,
                Y * 0.012,
                Z * rand(0.011, 0.027),
                silver if i % 2 else tide,
                w,
                9,
                7,
            )
# A seven-blade iris at the estuary closes over an unlit pupil.
w = group("Head")
c = points[0]
oval(c, X * 0.226, Y * 0.176, Z * 0.198, ink, w, 34, 19)
for j in range(5):
    p = c + F * (0.113 + 0.016 * j)
    loop(
        p,
        X * (0.221 - 0.014 * j),
        Z * (0.199 - 0.014 * j),
        0.013,
        w,
        lead if j % 2 else silver,
        39,
        7,
    )
w = group("Iris")
c = c + F * 0.191
for j in range(7):

    def iris(t, v):
        a = (j + v * 0.977) * tau / 7 + 0.637 * t
        r = 0.036 + 0.122 * t
        return c + V((r * sin(a), -0.013 * sin(t * pi) + 0.009 * v, r * 0.921 * cos(a)))

    grid(14, 8, lambda t, v: (iris(t, v), w, (v, t)), skin if j % 2 else silver)
    line(lambda t: iris(t, 0.016), 0.0037, w, lead, 12, 4)
w = group("Spate")
for j in range(4):
    r = 0.018 + 0.011 * j
    loop(c + F * 0.037, X * r, Z * r, 0.004, w, light if j % 2 else tide, 21, 5)
for i in range(11):
    a = tau * i / 11
    stud(c + F * 0.039 + (X * cos(a) + Z * sin(a)) * 0.069, 0.007, w, light)
# Five different depths, five drowned expressions. Closed eyes at the
# mouth of the river give way to a stare higher up the current.
for j, c in enumerate(points[1:], 1):
    w = group(f"Echo.{j}")
    orient = (
        Q(Z, (-0.217, 0.383, -0.438, 0.231, -0.339)[j - 1])
        @ Q(X, -0.231 - 0.094 * j)
        @ Q(Y, 0.261 * cos(j * 1.63))
    )
    x, y, z = [orient @ axis for axis in (X, Y, Z)]
    size = 1.03 + 0.171 * sin(j * 1.79)

    def at(u, v, d):
        return c + size * (x * u + z * v - y * d)

    def section(v):
        rows = [
            (-0.187, 0.007, 0.006, 0.123),
            (-0.167, 0.057, 0.043, 0.091),
            (-0.124, 0.091, 0.089, 0.059),
            (-0.057, 0.121, 0.129, 0.018),
            (0.021, 0.143, 0.153, -0.003),
            (0.096, 0.141, 0.164, -0.011),
            (0.167, 0.108, 0.137, -0.029),
            (0.207, 0.061, 0.069, -0.041),
            (0.224, 0.003, 0.004, -0.039),
        ]
        for k in range(len(rows) - 1):
            if v <= rows[k + 1][0]:
                return profile(
                    rows,
                    (k + (v - rows[k][0]) / (rows[k + 1][0] - rows[k][0]))
                    / (len(rows) - 1),
                )[1:]
        return rows[-1][1:]

    def polish(u, v):
        a = abs(u)
        return (
            0.017 * g(u, 0, 0.039) * g(v, -0.147, 0.019)
            + 0.017 * g(u, 0, 0.049) * g(v, -0.086, 0.024)
            + 0.015 * g(a, 0.081, 0.028) * g(v, -0.018, 0.03)
            - 0.009 * g(a, 0.089, 0.027) * g(v, -0.057, 0.027)
            - 0.013 * g(a, 0.056, 0.034) * g(v, 0.021, 0.023)
            + 0.019 * g(a, 0.052, 0.044) * g(v, 0.059 + 0.081 * a, 0.019)
            + 0.008 * g(u, 0, 0.028) * g(v, 0.051, 0.031)
            + 0.039 * g(u, 0, 0.016) * g(v, 0.001, 0.061)
            + 0.034 * g(u, 0, 0.021) * g(v, -0.031, 0.016)
            + 0.019 * g(a, 0.022, 0.011) * g(v, -0.041, 0.011)
        )

    def cheek(v, q):
        r, h, d = section(v)
        u = r * sin(q)
        return at(u, v, d + h * cos(q) + polish(u, v) * max(0, cos(q)) ** 2)

    def trace(u, v, surface=0.001):
        r, h, d = section(v)
        f = sqrt(max(0, 1 - (u / r) ** 2))
        return at(u, v, d + h * f + polish(u, v) * f * f + surface)

    grid(54, 65, lambda t, v: (cheek(-0.187 + 0.411 * t, tau * v), w, (v, t)), skin)
    for s in sides:
        oval(trace(s * 0.019, -0.044), x * 0.008, y * 0.004, z * 0.003, ink, w, 11, 6)

        def lid(t, v):
            a = 0.021 + 0.068 * t
            arch = sin(pi * t)
            return trace(
                s * a,
                0.014 + 0.007 * t + (0.002 * j * v - 0.002) * arch,
                0.002 + 0.011 * arch - 0.002 * v * v,
            )

        grid(19, 7, lambda t, v: (lid(t, 2 * v - 1), w, (t, v)), ink, s == 1)
        for h in sides:
            line(
                lambda t: lid(t, h),
                lambda t: 0.002 + 0.0016 * sin(pi * t),
                w,
                silver if h == 1 else lead,
                21,
                6,
            )
        if j > 2:
            stud(lid(0.47, 0.041) - y * 0.001, 0.0016 * j, w, light, 13)
        line(
            lambda t: trace(
                s * (0.019 + 0.083 * t), 0.046 + 0.014 * sin(pi * t) + 0.007 * t
            ),
            lambda t: 0.0036 * sin(pi * t),
            w,
            tide,
            21,
            6,
        )
        for i in range(7):
            line(
                lambda t: trace(
                    s * (0.086 + 0.012 * sin(6 * t + i) + 0.004 * i),
                    0.078 - 0.127 * t,
                    0.0003,
                ),
                lambda t: 0.0029 * sin(pi * t),
                w,
                silver if i % 4 else tide,
                16,
                5,
            )

    def lip(t, v):
        return trace(
            (0.092 + 0.003 * j) * (t - 0.5),
            -0.093
            - 0.004 * (2 * t - 1) ** 2
            + (0.004 + 0.007 * sin(1.34 * j) ** 2) * v * sin(pi * t),
            0.004,
        )

    grid(21, 7, lambda t, v: (lip(t, 2 * v - 1), w, (t, v)), ink)
    for s in sides:
        line(
            lambda t: lip(t, s),
            lambda t: 0.0051 * sin(t * pi) ** 0.621,
            w,
            silver if s < 0 else lead,
            21,
            7,
        )
    for s in sides:
        for i in range(12):
            a = 0.61 + i * 0.119
            arc(
                [
                    cheek(0.116, s * a),
                    at(s * 0.186, 0.099, 0.037),
                    at(s * 0.162, 0.037, -0.094),
                    at(s * 0.191, 0.021, -0.201),
                    at(s * 0.172, 0.166, -0.282),
                ],
                lambda t: 0.009 * (1 - 0.968 * t),
                w,
                tide if i % 3 else silver,
                22,
                5,
            )
        w2 = group(f"Curl.{s}.{j}")
        for i in range(11):
            q = i * tau / 11

            def eddy(t):
                a = 4.27 * t
                r = (0.326 + 0.072 * sin(j + s)) * (1 - 0.63 * t)
                return c + V(
                    (
                        0.391 * t + s * r * sin(a),
                        0.046 * cos(q) + 0.169 * sin(7 * t + s * j),
                        s * (0.358 - r * cos(a) + 0.051 * sin(q + 8 * t)),
                    )
                )

            line(
                eddy,
                lambda t: 0.023 * (1 - 0.976 * t),
                w2,
                tide if i % 2 else jade,
                27,
                7,
            )
            if i % 3 == 0:
                line(
                    lambda t: eddy(t) + F * 0.014,
                    lambda t: 0.005 * (1 - 0.911 * t),
                    w2,
                    silver,
                    24,
                    5,
                )
                for k in range(5):
                    p = eddy(rand(0.481, 0.989)) + V(
                        (
                            rand(-0.041, 0.047),
                            rand(-0.077, 0.071),
                            s * rand(0.016, 0.071),
                        )
                    )
                    stud(p, rand(0.004, 0.011), w2, silver if k % 3 else tide)
mesh.finish("Reverse Catchment")


def pose(name, t, p, key, beat):
    def ebb(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    pause = ebb(3, 11, 17, 29)
    draw = ebb(12, 27, 32, 49)
    flood = ebb(26, 44, 48, 61)
    catch = ebb(35, 48, 48, 63)
    spray = ebb(46, 62, 68, 85)
    hit = beat("Hit", 0.018, 0.144, 0.244, 0.668)
    flinch = beat("Hit", 0.231, 0.496, 0.649, 0.938)
    wash = beat("Victory", 0.048, 0.276, 0.378, 0.681)
    lift = beat("Victory", 0.34, 0.571, 0.769, 0.974)
    drain = beat("Yield", 0.039, 0.553)
    still = beat("Yield", 0.407, 0.966)
    off = V(
        (
            0.023 * cos(p)
            + 0.097 * walk * sin(p)
            + 0.131 * pause
            - 0.137 * draw
            + 0.241 * flood
            - 0.13 * spray
            - 0.191 * hit
            + 0.178 * flinch
            + 0.17 * wash
            - 0.207 * lift
            + 0.112 * still,
            0.016 * sin(p)
            + 0.186 * draw
            - 0.231 * flood
            + 0.144 * spray
            + 0.176 * hit
            - 0.117 * flinch
            + 0.071 * wash
            - 0.141 * lift
            + 0.124 * drain,
            0.143
            + 0.052 * sin(2 * p)
            + 0.033 * walk * cos(p)
            - 0.057 * pause
            + 0.149 * draw
            + 0.09 * flood
            - 0.046 * spray
            + 0.081 * hit
            - 0.073 * flinch
            + 0.161 * wash
            + 0.231 * lift
            - 0.069 * drain
            - 0.047 * still,
        )
    )
    key("Root", Q(), off)
    aim = Q(
        Z,
        0.104 * sin(p)
        + 0.231 * walk
        + 0.313 * pause
        - 0.449 * draw
        + 0.55 * flood
        - 0.389 * spray
        + 0.56 * hit
        - 0.393 * flinch
        - 0.581 * wash
        + 0.331 * lift
        - 0.48 * drain,
    ) @ Q(
        X,
        0.13 * cos(p)
        + 0.146 * walk
        - 0.127 * pause
        + 0.327 * draw
        - 0.247 * flood
        + 0.176 * spray
        - 0.371 * hit
        + 0.271 * flinch
        + 0.156 * wash
        - 0.281 * lift
        + 0.281 * still,
    )
    shift = V(
        (
            0.079 * sin(p)
            + 0.157 * walk * cos(p)
            + 0.197 * draw
            + 0.367 * flood
            + 0.167 * hit
            + 0.188 * lift,
            -0.04 * cos(p)
            - 0.134 * walk
            - 0.19 * flood
            + 0.123 * spray
            + 0.091 * hit
            + 0.211 * wash,
            0.051 * cos(p)
            + 0.027 * walk
            + 0.087 * pause
            + 0.191 * flood
            + 0.134 * hit
            + 0.167 * lift,
        )
    )
    key("Head", aim, shift)
    key(
        "Iris",
        Q(
            Y,
            0.43 * sin(p)
            + 0.761 * walk
            + 0.617 * pause
            - 1.527 * draw
            + 2.417 * flood
            - 0.671 * spray
            + 0.711 * hit
            - 1.38 * flinch
            + 0.97 * wash
            - 1.76 * lift
            + 1.331 * drain,
        ),
    )
    source = points[0] + shift + off + aim @ (F * 0.232)
    target = V((0, -2.317, 1.221))
    key(
        "Spate",
        aim.inverted().slerp(Q(), 1 - catch),
        aim.inverted() @ ((target - source) * catch),
    )
    for s in sides:
        key(
            f"Ebb.{s}",
            Q(
                Z,
                0.041 * cos(p + s)
                + 0.112 * walk
                + 0.088 * pause
                - 0.119 * draw
                + 0.137 * flood
                - 0.089 * spray
                + 0.133 * hit
                - 0.154 * wash
                + 0.114 * lift
                - 0.091 * drain,
            ),
        )
        for j in range(5):
            flow = ebb(
                12 + 4 * (4 - j), 17 + 4 * (4 - j), 23 + 4 * (4 - j), 32 + 4 * (4 - j)
            )
            key(
                f"Dew.{s}.{j}",
                Q(
                    Y,
                    0.163 * cos(p + j)
                    + 0.173 * walk
                    - 0.107 * draw
                    + 0.23 * flood
                    - 0.28 * hit
                    + 0.293 * lift
                    - 0.317 * still,
                ),
                V(
                    (
                        0.073 * sin(p + j) - 0.274 * flow,
                        0.074 * walk + 0.177 * flow,
                        0.041 * sin(p + s)
                        + 0.07 * flow
                        + 0.079 * spray
                        + 0.051 * hit
                        + 0.079 * lift,
                    )
                ),
            )
    for j in range(1, 6):
        phase = p + 0.857 * j
        flow = ebb(
            12 + 4 * (5 - j), 17 + 4 * (5 - j), 23 + 4 * (5 - j), 32 + 4 * (5 - j)
        )
        q = Q(
            Z,
            0.136 * sin(phase)
            + 0.219 * walk * cos(phase)
            + 0.16 * pause
            - 0.589 * flow
            + 0.113 * flood
            - 0.293 * spray
            + 0.473 * hit
            - 0.349 * flinch
            + 0.263 * wash
            - 0.336 * lift
            + 0.483 * still,
        ) @ Q(
            X,
            0.107 * cos(phase)
            + 0.131 * walk
            - 0.114 * pause
            - 0.347 * flow
            + 0.147 * flood
            + 0.296 * spray
            - 0.347 * hit
            + 0.331 * flinch
            - 0.489 * wash
            + 0.291 * lift
            + 0.569 * drain
            + 0.257 * still,
        )
        key(
            f"Echo.{j}",
            q,
            V(
                (
                    0.053 * sin(phase)
                    + 0.079 * walk
                    - 0.144 * flow
                    + 0.076 * spray
                    - 0.123 * hit
                    + 0.069 * lift,
                    0.041 * cos(phase)
                    + 0.073 * walk
                    - 0.261 * flow
                    + 0.071 * hit
                    + 0.093 * wash
                    + 0.169 * drain,
                    0.048 * sin(phase)
                    + 0.063 * walk
                    + 0.143 * flow
                    - 0.061 * hit
                    + 0.101 * lift
                    - 0.087 * still,
                )
            ),
        )
        for s in sides:
            key(
                f"Curl.{s}.{j}",
                Q(
                    Y,
                    s
                    * (
                        0.133 * cos(phase + s)
                        + 0.179 * walk
                        - 0.126 * pause
                        + 0.506 * flow
                        - 0.247 * spray
                        - 0.377 * hit
                        + 0.291 * flinch
                        - 0.284 * wash
                        + 0.541 * lift
                        - 0.389 * drain
                    ),
                ),
            )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
