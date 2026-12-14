"""The Lung-Tax Office. Assessed Atmosphere.
Blender 4.3.2 -- lungtaxoffice.py -- lung_tax_office/model.glb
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
rng = random.Random(456978)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "The Lung-Tax Office", bpy.data.armatures.new("Counting house")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.13))
head = V((0, -1.016, 1.317))
b = bones.new("Root")
b.head = root
b.tail = root + Y * 0.241
joint("Head", head, head + Z * 0.513, "Root")
joint("Crown", V((0, 0, 1.84)), V((0, 0, 2.6)), "Root")
joint("Refund", head, head + F * 0.29, "Root")
sides = (-1, 1)
legs = []
booths = []
for i in range(4):
    d = Q(Z, i * pi / 2) @ F
    p = d * 0.997
    q = Q(Z, pi / 2) @ d
    f = (d + q) * 0.981 + Z * 1.828
    booths.append((d, q, p, f))
    joint(f"Stack.{i}", f, f + Z * 0.351, "Root")
    joint(f"Rack.{i}", p + Z * 1.81, p + Z * 1.36, "Root")
for s in sides:
    for j in range(3):
        a = V((0.714 * s, 0.774 * (j - 1), 0.837))
        k = V((1.077 * s, 0.931 * (j - 1), 0.474))
        h = V((1.121 * s, 0.966 * (j - 1), 0.137))
        i = len(legs)
        legs.append((a, k, h))
        joint(f"Leg.{i}", a, k, "Root")
        joint(f"Shin.{i}", k, h, f"Leg.{i}")
        joint(f"Foot.{i}", h, h + X * 0.126 * s, f"Shin.{i}")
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


slate = mesh.front = surface(
    "Blue slate", (0.061, 0.068, 0.095), 0.583, 0.383, cloth="iron"
)
soot = surface("Soot", (0.011, 0.013, 0.017), 0.232, 0.796, cloth="linen")
brass = surface("Tarnished casing", (0.224, 0.122, 0.059), 0.782, 0.346, cloth="iron")
rust = surface("Bronze scales", (0.132, 0.068, 0.043), 0.782, 0.471, cloth="iron")
ledger = surface("Ledger", (0.023, 0.054, 0.131), 0.363, 0.272, cloth="iron")
blue = surface("Blue fire", (0.016, 0.174, 0.708), 0.096, 0.181, 1.231)
air = surface("Breath", (0.153, 0.544, 0.893), 0.17, 0.246, 1.173)
fine = surface("Tithe clasp", (0.306, 0.223, 0.159), 0.694, 0.346)
felt = surface("Ash coats", (0.043, 0.038, 0.037), 0.228, 0.741, cloth="linen")


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=brass):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=brass, gauge=0.006, n=22):
    u, v = axes(d)
    loop(c, r * u, r * v, gauge, w, m, n, 5)


def turn(p, rows, w, m, n=24, mx=1, my=1):
    def sample(t, v):
        h, r = profile(rows, t)
        return (
            p + Z * h + r * (X * mx * cos(v * tau) + Y * my * sin(v * tau)),
            w,
            (v, t),
        )

    grid(len(rows) - 1, n, sample, m)


def box(p, u, v, z, w, m):
    for a, b, c in [(u, v, z), (v, z, u), (z, u, v)]:
        for s in sides:
            grid(
                1,
                1,
                lambda t, q: (
                    p + s * (a + b * (2 * q - 1)) + c * (2 * t - 1),
                    w,
                    (q, t),
                ),
                m,
            )


base = group("Root")
box(Z * 1.283, X * 0.954, Y * 0.954, Z * 0.495, base, soot)
for i, (a, k, h) in enumerate(legs):
    w = group(f"Foot.{i}")
    p = h - Z * 0.1366
    turn(
        p,
        [
            (0.0, 0.281),
            (0.028, 0.279),
            (0.039, 0.261),
            (0.112, 0.227),
            (0.145, 0.214),
            (0.148, 0.239),
            (0.229, 0.203),
            (0.294, 0.184),
            (0.303, 0.191),
            (0.335, 0.153),
            (0.339, 0),
        ],
        w,
        rust,
        12,
    )
    for height, r in [(0.009, 0.28), (0.149, 0.236), (0.303, 0.191)]:
        ring(p + Z * height, Z, r, w, brass, 0.008 if height < 0.01 else 0.012, 12)
    for j in range(6):
        d = Q(Z, j * pi / 3) @ X
        arc(
            [
                p + 0.017 * Z + 0.28 * d,
                p + 0.153 * Z + 0.226 * d,
                p + 0.298 * Z + 0.192 * d,
                p + 0.329 * Z + 0.143 * d,
            ],
            0.013,
            w,
            slate,
            6,
            5,
        )
        stud(p + 0.059 * Z + 0.269 * d, 0.015, w, fine)
    w = group(f"Shin.{i}")
    line(lambda t: h.lerp(k, t), 0.133, w, slate, 3, 10)
    turn(
        k,
        [
            (-0.105, 0.219),
            (-0.089, 0.219),
            (-0.017, 0.149),
            (0.031, 0.142),
            (0.092, 0.081),
        ],
        w,
        brass,
        12,
    )
    w = group(f"Leg.{i}")
    line(lambda t: k.lerp(a, t), lambda t: 0.119 + 0.031 * sin(t * pi), w, rust, 8, 12)
    for j in range(4):
        ring(k.lerp(a, (j + 1) * 0.213), a - k, 0.157, w, brass, 0.013, 14)
    oval(a, X * 0.181, Y * 0.181, Z * 0.179, slate, w, 14, 8)
# Eight-sided roof carved as four continuous scored planes.
w = group("Crown")
for d, q, p, f in booths:

    def slope(t, v):
        x = v * 2 - 1
        r = 1.129 - 0.983 * t
        return (d + x * q) * r + Z * (
            1.824 + 0.241 * t + 0.394 * t**4 + 0.095 * x**6 * (1 - t)
        )

    grid(17, 28, lambda t, v: (slope(t, v), w, (v, t)), slate)
    for j in range(11):
        line(lambda t: slope(t, j / 11), 0.014 if j == 0 else 0.006, w, brass, 12, 5)
        for h in (0.036, 0.323, 0.681):
            stud(slope(h, j / 11), 0.011, w, fine)
    for j in range(4):
        line(lambda t: slope(j * 0.23, t), 0.013 if j == 0 else 0.006, w, rust, 16, 5)
turn(
    Z * 2.233,
    [
        (0, 0.231),
        (0.097, 0.237),
        (0.173, 0.219),
        (0.221, 0.187),
        (0.276, 0.181),
        (0.392, 0.264),
        (0.417, 0.264),
        (0.424, 0.241),
        (0.301, 0.143),
        (0.292, 0),
    ],
    w,
    rust,
    32,
)
for h, r in [(2.466, 0.198), (2.502, 0.199), (2.643, 0.266)]:
    ring(Z * h, Z, r, w, brass, 0.014, 32)
turn(Z * 2.554, [(0, 0.171), (0.001, 0)], w, soot, 24)
for i, (d, q, p, f) in enumerate(booths):
    # Extended stack with a curved open bore and pinned bands.
    w = group(f"Stack.{i}")
    away = (d + q).normalized()

    def stack(t):
        return f + Z * (0.21 * t + 0.483 * sin(1.612 * t)) + away * 0.293 * t**3

    def flow(t):
        return (stack(t + 0.001) - stack(t - 0.001)).normalized()

    def width(t):
        return 0.096 + 0.069 * (1 - t) ** 4 + 0.077 * t**8

    line(stack, width, w, rust, 21, 16)
    for j in range(6):
        t = 0.047 + j * 0.188
        ring(stack(t), flow(t), width(t), w, brass, 0.012, 16)
    e = stack(1)
    u, v = axes(flow(1))
    oval(e - 0.031 * flow(1), u * 0.161, v * 0.161, flow(1) * 0.019, soot, w, 16, 5)
    ring(e, flow(1), 0.171, w, fine, 0.008, 24)
    ring(e - 0.009 * flow(1), flow(1), 0.106, w, ledger, 0.007, 19)
    w = base
    for z in (0.782, 1.296, 1.782):
        box(p + Z * z, q * 1.049, d * 0.126, Z * 0.031, w, slate)
        for s in sides:
            line(
                lambda t: p + Z * (z + 0.029 * s) + (t * 2 - 1) * q * 1.052 + d * 0.124,
                0.009,
                w,
                brass,
                2,
                6,
            )
    for j in (-1, 1):
        c = p + j * q * 0.904 + d * 0.086
        line(lambda t: c + Z * (0.642 + 1.254 * t), 0.029, w, brass, 2, 8)
        for z in (0.657, 0.823, 1.244, 1.345, 1.731):
            ring(c + Z * z, Z, 0.036, w, fine, 0.009, 9)
        arc(
            [
                c + Z * 0.822,
                c + Z * 0.796 - q * 0.179 * j,
                c + Z * 0.614 - q * 0.281 * j,
                c + Z * 0.663 - q * 0.147 * j,
                c + Z * 0.738 - q * 0.236 * j,
            ],
            0.011,
            w,
            brass,
            15,
            5,
        )
        turn(
            c,
            [(0.486, 0), (0.49, 0.044), (0.53, 0.027), (0.553, 0.027), (0.566, 0)],
            w,
            brass,
            9,
        )
        line(lambda t: c + Z * (0.54 + t * 0.168), 0.006, w, fine, 3, 5)
    # The empty coats are hung by their collars above the knees.
    w = group(f"Rack.{i}")
    for j in (-2, -1, 1, 2):
        for h in (1.261, 1.738):
            c = p + Z * h + q * j * 0.344 + d * 0.026

            def fold(t, v):
                a = v * tau
                r = (0.098 + 0.056 * t**2 - 0.073 * (1 - t) ** 12) * (
                    0.94 + 0.089 * cos(a * 9 + t * 0.641)
                )
                return (
                    c
                    + r * (q * sin(a) + d * 0.42 * cos(a))
                    - Z * (0.403 * t + 0.021 * t * t * cos(a * 4))
                )

            grid(
                7,
                19,
                lambda t, v: (fold(t, v), w, (v, t)),
                felt if (j + i) % 2 else soot,
            )
            for s in sides:
                line(
                    lambda t: fold(t, 0.077 * s + t * 0.019 * s), 0.005, w, slate, 7, 4
                )
                arc(
                    [
                        c - Z * 0.061,
                        c + q * 0.088 * s - Z * 0.083,
                        c + q * 0.126 * s - Z * 0.217,
                        c + q * 0.133 * s - Z * 0.262 + d * 0.043,
                    ],
                    lambda t: 0.019 + 0.017 * sin(pi * t),
                    w,
                    felt,
                    5,
                    6,
                )
            stud(c + d * 0.057 - Z * 0.077, 0.015, w, brass)
            ring(c + Z * 0.016, d, 0.024, w, brass, 0.006, 8)
    # Three tiers of luminous traceried windows.
    w = group("Head") if i == 0 else base
    c = p + d * 0.036
    turn(
        c,
        [
            (0.589, 0),
            (0.656, 0.139),
            (0.792, 0.241),
            (1.813, 0.241),
            (1.941, 0.151),
            (2.034, 0.018),
            (2.156, 0),
        ],
        w,
        slate,
        16,
    )
    for z in (0.816, 1.146, 1.469, 1.784):
        ring(c + Z * z, Z, 0.247, w, brass, 0.013, 16)
    for k in range(-2, 3):
        normal = Q(Z, k * pi / 4) @ d
        cross = Z.cross(normal)
        for j in range(3):
            mid = c + Z * (0.976 + 0.325 * j) + normal * 0.242

            def panel(t, v):
                a = v * 2 - 1
                return (
                    mid
                    + cross * 0.073 * a
                    + Z * (0.119 * (2 * t - 1) - 0.061 * t * a * a)
                )

            grid(5, 8, lambda t, v: (panel(t, v), w, (v, t)), ledger)
            line(lambda t: panel(1, t), 0.007, w, brass, 8, 5)
            for s in (0, 1):
                line(lambda t: panel(t, s), 0.008, w, brass, 3, 5)
            for n in (-1, 0, 1):
                a = mid + cross * 0.036 * n + normal * 0.004 - Z * 0.044
                oval(
                    a,
                    cross * 0.012,
                    normal * 0.005,
                    Z * (0.078 - 0.023 * abs(n)),
                    blue if i == 0 else ledger,
                    w,
                    6,
                    4,
                )
                if n == 0:
                    stud(a, 0.013, w, air)
w = group("Refund")
for j in range(7):
    loop(
        head + F * (0.179 + j * 0.017),
        X * (0.102 + 0.009 * j),
        Z * (0.131 + 0.008 * j),
        0.009,
        w,
        blue if j % 2 else brass,
        23,
        5,
    )
for j in range(12):
    a = j * tau / 12
    d = X * cos(a) + Z * sin(a)
    arc(
        [
            head + d * 0.164 + F * 0.231,
            head + d * 0.149 + F * 0.302,
            head + d * 0.044 + F * 0.339,
            head + F * 0.351,
        ],
        0.006,
        w,
        air,
        9,
        5,
    )
mesh.finish("Assessed Atmosphere")


def pose(name, t, p, key, beat):
    def count(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    bill = count(2, 16, 19, 32)
    fill = count(11, 29, 34, 47)
    vent = count(30, 43, 53, 66)
    due = count(32, 48, 48, 65)
    settle = count(48, 63, 69, 85)
    hit = beat("Hit", 0.015, 0.164, 0.211, 0.613)
    rebound = beat("Hit", 0.178, 0.537, 0.688, 0.921)
    hail = beat("Victory", 0.023, 0.201, 0.311, 0.592)
    reign = beat("Victory", 0.263, 0.562, 0.707, 0.944)
    fall = beat("Yield", 0.031, 0.498)
    empty = beat("Yield", 0.351, 0.963)
    off = V(
        (
            0.019 * sin(p)
            + 0.074 * walk * sin(p)
            + 0.113 * bill
            - 0.038 * fill
            + 0.093 * settle
            + 0.137 * hit
            - 0.089 * rebound
            + 0.107 * hail
            - 0.079 * reign
            + 0.079 * fall,
            0.014 * cos(p)
            + 0.079 * bill
            + 0.114 * fill
            - 0.169 * vent
            + 0.083 * settle
            + 0.168 * hit
            - 0.093 * rebound
            + 0.11 * hail
            - 0.087 * reign
            + 0.177 * fall,
            0.047 * sin(p)
            + 0.113 * walk * cos(p) ** 2
            - 0.094 * bill
            + 0.151 * fill
            - 0.103 * vent
            + 0.084 * settle
            - 0.096 * hit
            + 0.077 * rebound
            - 0.084 * hail
            + 0.146 * reign
            - 0.103 * fall
            - 0.061 * empty,
        )
    )
    key("Root", Q(), off)
    for i, (a, k, h) in enumerate(legs):
        phase = p + pi * (i % 2) + 0.188 * (i % 3)
        goal = h + walk * (0.219 * F * cos(phase) + 0.192 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, (k - a).normalized() + Z * 0.632)
        key(f"Leg.{i}", top, slide)
        key(f"Shin.{i}", top.inverted() @ lo)
        key(f"Foot.{i}", lo.inverted())
    breathe = (
        0.046 * sin(p)
        + 0.051 * walk * cos(p * 2)
        - 0.089 * bill
        + 0.136 * fill
        - 0.079 * vent
        + 0.067 * settle
        - 0.108 * hit
        + 0.084 * rebound
        - 0.074 * hail
        + 0.147 * reign
        - 0.111 * fall
    )
    key(
        "Head",
        Q(
            Z,
            0.069 * cos(p)
            + 0.114 * walk * sin(p)
            + 0.219 * bill
            - 0.218 * fill
            + 0.071 * vent
            - 0.146 * settle
            - 0.21 * hit
            + 0.14 * rebound
            + 0.244 * hail
            - 0.341 * reign
            + 0.428 * fall,
        )
        @ Q(
            X,
            0.039 * sin(p)
            - 0.069 * walk
            + 0.143 * bill
            - 0.153 * fill
            + 0.134 * vent
            - 0.109 * settle
            + 0.152 * hit
            - 0.079 * rebound
            - 0.153 * hail
            + 0.176 * reign
            + 0.253 * empty,
        ),
        Z * breathe * 0.337,
    )
    key(
        "Crown",
        Q(
            Y,
            0.021 * sin(p)
            + 0.036 * walk
            + 0.054 * bill
            - 0.026 * fill
            + 0.032 * vent
            - 0.037 * settle
            + 0.057 * hit
            - 0.048 * rebound
            + 0.093 * hail
            - 0.061 * reign
            + 0.101 * empty,
        ),
        Z * breathe * 0.455,
    )
    key(
        "Refund",
        Q(
            Y,
            0.19 * sin(p)
            + 0.277 * walk
            + 0.491 * bill
            - 0.87 * fill
            + 1.174 * vent
            - 1.776 * settle
            + 0.38 * hit
            - 0.277 * rebound
            + 0.546 * hail
            - 0.811 * reign
            + 0.81 * empty,
        ),
        (V((0, -2.26, 1.314)) - off - head) * due,
    )
    for i, (d, q, p0, f) in enumerate(booths):
        key(
            f"Stack.{i}",
            Q(
                (q - d).normalized(),
                0.116 * sin(p + i)
                + 0.129 * walk * cos(p + i)
                + 0.241 * bill
                - 0.368 * fill
                + 0.472 * vent
                - 0.218 * settle
                - 0.271 * hit
                + 0.223 * rebound
                - 0.365 * hail
                + 0.402 * reign
                + 0.367 * fall
                + 0.613 * empty,
            )
            @ Q(
                Z,
                0.131 * cos(p + i)
                + 0.199 * walk
                + 0.328 * bill
                - 0.374 * fill
                + 0.222 * vent
                - 0.196 * settle
                - 0.376 * hit
                + 0.292 * rebound
                - 0.331 * hail
                + 0.531 * reign
                - 0.347 * fall,
            ),
        )
        key(
            f"Rack.{i}",
            Q(
                q,
                0.031 * sin(p + i)
                + 0.036 * walk
                + 0.049 * bill
                - 0.047 * fill
                + 0.062 * vent
                - 0.046 * settle
                - 0.043 * hit
                + 0.036 * rebound
                - 0.046 * hail
                + 0.073 * reign
                + 0.047 * fall,
            ),
            d * (breathe * 0.257),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
