"""Crucible Pear. Hot Seed.
Blender 4.3.2 -- cruciblepear.py -- crucible_pear/model.glb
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
rng = random.Random(576541)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Crucible Pear", bpy.data.armatures.new("Slag windfalls")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.071))
b = bones.new("Root")
b.head = root
b.tail = root + Z * 0.211
head = V((0, -0.113, 0.97))
stem = V((0, 0, 1.742))
seed = V((0.112, -0.301, 0.966))
joint("Head", head, head + F * 0.198, "Root")
joint("Stalk", stem, stem + Z * 0.207, "Root")
joint("Leaf", V((-0.329, 0.023, 1.994)), V((-0.641, 0.026, 1.803)), "Stalk")
joint("Seed", seed, seed + F * 0.117, "Head")
sides = (-1, 1)
legs = []
for s in sides:
    joint(f"Valve.{s}", V((0, 0.243, 1.127)), V((s * 0.329, 0.173, 1.057)), "Root")
    for j in sides:
        i = len(legs)
        a = V((s * 0.262, j * 0.203, 0.747))
        k = V((s * (0.512 + 0.076 * j), j * (0.344 + 0.057 * s), 0.478))
        h = V((s * (0.597 + 0.094 * j), j * (0.431 + 0.038 * s), 0.113))
        legs.append((a, k, h))
        joint(f"Rootlet.{i}", a, k, "Root")
        joint(f"Fork.{i}", k, h, f"Rootlet.{i}")
        joint(f"Toe.{i}", h, h + X * 0.093 * s, f"Fork.{i}")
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


metal = mesh.front = surface(
    "Kiln scale", (0.079, 0.068, 0.064), 0.698, 0.441, cloth="iron"
)
pit = surface("Soot", (0.017, 0.011, 0.011), 0.353, 0.713, cloth="iron")
oxid = surface("Scale pits", (0.149, 0.054, 0.022), 0.328, 0.614, cloth="iron")
rootmat = surface("Scorched bark", (0.088, 0.047, 0.031), 0.319, 0.557, cloth="linen")
leaf = surface("Etched copper", (0.216, 0.107, 0.039), 0.648, 0.561, cloth="iron")
edge = surface("Leaf tip", (0.353, 0.169, 0.047), 0.624, 0.473, cloth="iron")
red = surface("Core", (0.786, 0.039, 0.005), 0.121, 0.383, 1.19)
gold = surface("Fire", (0.954, 0.301, 0.017), 0.198, 0.217, 2.13)
ember = surface("Cinder", (0.307, 0.024, 0.009), 0.319, 0.463, 0.233)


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


# The tear runs right through both walls, with a return of hot metal
# visible in profile. The lip turns toward the seam as pressure builds.
def shell(t, v, s, depth=0):
    h, r, z = profile(
        [
            (0.581, 0.019, 0.012),
            (0.597, 0.269, 0.016),
            (0.673, 0.401, 0.0),
            (0.839, 0.479, -0.027),
            (1.027, 0.443, -0.033),
            (1.231, 0.323, -0.009),
            (1.424, 0.236, 0.011),
            (1.616, 0.179, 0.022),
            (1.729, 0.109, 0.014),
            (1.754, 0.031, 0.016),
        ],
        t,
    )
    a = (
        0.131
        + 0.137 * sin(8.7 * t - 0.714)
        + 0.037 * cos(t * 37)
        + s * (0.064 + 0.284 * sin(pi * t) ** 2 + 0.069 * sin(19 * t) ** 2)
    )
    a = a + (s * (pi + 0.013) - a) * v
    r = r * (1 - depth) + 0.005 * cos(a * 17 + 9 * t) * sin(t * pi)
    return V((r * sin(a), z - r * 0.973 * cos(a), h))


for s in sides:
    w = group(f"Valve.{s}")
    grid(58, 44, lambda t, v: (shell(t, v, s), w, (v, t)), metal, s < 0)
    grid(58, 41, lambda t, v: (shell(t, v, s, 0.117), w, (v, t)), pit, s > 0)
    grid(58, 6, lambda t, v: (shell(t, 0, s, 0.117 * v), w, (v, t)), oxid, s > 0)
    line(
        lambda t: shell(t, 0, s, 0.06),
        lambda t: 0.004 + 0.006 * sin(pi * t) ** 2,
        w,
        ember,
        69,
        6,
    )
    for j in range(9):
        u = 0.123 + 0.091 * j
        line(
            lambda t: shell(u - 0.018 * sin(t * pi * 2 + j), t * 0.217, s, -0.003),
            lambda t: 0.0042 - 0.0037 * t,
            w,
            oxid,
            18,
            5,
        )
    for j in range(5):
        a = 0.139 + j * 0.163

        def scroll(t):
            return shell(
                0.411 + 0.113 * sin(t * 7) + 0.118 * t,
                a + 0.084 * cos(t * 7) * (1 - 0.743 * t),
                s,
                -0.003,
            )

        line(scroll, 0.006, w, leaf, 31, 5)
        for k in range(8):
            p = scroll((k + 0.45) / 8)
            oval(p, X * 0.009, Y * 0.011, Z * 0.021, oxid if k % 2 else leaf, w, 7, 5)
    for j in range(197):
        p = shell(rand(0.079, 0.932), rand(0.011, 0.99), s, -0.003)
        stud(p, rand(0.004, 0.014), w, rng.choice([oxid, pit, metal]), 6)
    for j in range(3):
        line(
            lambda t: shell(0.811 + j * 0.016, t, s, -0.001),
            0.009,
            w,
            oxid if j == 1 else leaf,
            29,
            6,
        )
w = group("Head")
oval(head, X * 0.237, Y * 0.189, Z * 0.318, pit, w, 31, 19)
for j in range(13):
    a = j * pi / 6
    arc(
        [
            head + Z * 0.301,
            head + X * 0.186 * sin(a) + Y * 0.163 * cos(a) + Z * 0.163,
            head + X * 0.227 * sin(a) + Y * 0.189 * cos(a) - Z * 0.093,
            head - Z * 0.307,
        ],
        0.013,
        w,
        ember,
        22,
        6,
    )
w = group("Seed")
oval(seed, X * 0.098, Y * 0.087, Z * 0.158, red, w, 24, 17)
for j in range(11):
    a = tau * j / 11
    line(
        lambda t: seed
        + V(
            (
                0.101 * sin(pi * t) * sin(a + 0.63 * t),
                0.091 * sin(pi * t) * cos(a + 0.63 * t),
                0.159 * cos(t * pi),
            )
        ),
        lambda t: 0.003 + 0.007 * sin(pi * t),
        w,
        gold,
        19,
        6,
    )
for j in range(23):
    p = seed + V((rand(-0.099, 0.093), rand(-0.027, 0.047), rand(-0.234, 0.219)))
    stud(p, 0.006, w, gold)
w = group("Stalk")


def bough(t):
    return path(
        [
            stem - Z * 0.061,
            stem + Z * 0.148,
            stem + V((-0.063, 0.03, 0.303)),
            V((-0.186, 0.027, 2.108)),
            V((-0.329, 0.023, 1.994)),
        ],
        t,
    )


line(bough, lambda t: 0.042 - 0.024 * t, w, rootmat, 29, 11)
for j in range(7):
    a = tau * j / 7
    line(
        lambda t: bough(t)
        + V((sin(a) * cos(t * pi), cos(a), sin(a) * sin(t * pi))) * (0.042 - 0.024 * t),
        0.004,
        w,
        oxid if j % 2 else leaf,
        23,
        5,
    )
w = group("Leaf")


# A serrated, curling leaf with two large missing teeth.
def blade(t, v):
    center = path(
        [
            V((-0.329, 0.023, 1.994)),
            V((-0.471, -0.031, 1.951)),
            V((-0.713, -0.079, 1.789)),
            V((-0.827, -0.076, 1.598)),
            V((-0.873, 0.013, 1.451)),
        ],
        t,
    )
    side = v * 2 - 1
    notch = 0.017 * abs(sin(33 * t + side)) + 0.063 * max(
        0, 1 - abs(t - (0.713 if side > 0 else 0.42)) * 27
    )
    width = (0.157 - notch) * sin(pi * t) ** 0.763
    return center + V(
        (
            side * width,
            -0.061 * side**2 * sin(pi * t) + 0.031 * sin(t * 11 + side * 2),
            -side * width * 0.892,
        )
    )


grid(67, 18, lambda t, v: (blade(t, v), w, (v, t)), leaf, True)
for s in (0, 1):
    line(lambda t: blade(t, s), 0.003, w, edge, 69, 5)
    for j in range(11):
        a = 0.039 + j * 0.069
        line(
            lambda t: blade(a + 0.146 * t, (s - 0.5) * t + 0.5),
            lambda t: 0.005 - 0.004 * t,
            w,
            edge,
            12,
            5,
        )
line(lambda t: blade(t, 0.5), lambda t: 0.012 - 0.009 * t, w, rootmat, 28, 6)
for i, (a, k, h) in enumerate(legs):
    s = 1 if a.x > 0 else -1
    for j, (b, c, n) in enumerate(((a, k, f"Rootlet.{i}"), (k, h, f"Fork.{i}"))):
        w = group(n)

        def stemline(t):
            return b.lerp(c, t) + V(
                (
                    0.046 * sin(t * 6 + j),
                    0.036 * sin(t * 11 + i),
                    0.051 * cos(t * 5 + i),
                )
            ) * sin(pi * t)

        line(stemline, lambda t: 0.058 - 0.013 * j - 0.016 * t, w, rootmat, 19, 9)
        for m in range(7):
            d = 0.041 - 0.008 * j
            line(
                lambda t: stemline(t)
                + d * (X * cos(t * 6 + m * 0.91) + Y * sin(t * 6 + m * 0.91)),
                lambda t: 0.012 - 0.006 * t,
                w,
                oxid if m % 3 == 0 else rootmat,
                18,
                5,
            )
        stud(c, 0.041, w, rootmat)
    w = group(f"Toe.{i}")
    for j in range(5):
        d = Q(Z, j * tau / 5 + 0.36 * i) @ X
        u = Z.cross(d)
        p = h + d * (0.083 + 0.034 * cos(i + j)) - Z * 0.067
        arc(
            [h, h + d * 0.037 + Z * 0.004, p, p + d * 0.041 - Z * 0.041],
            lambda t: 0.023 - 0.02 * t,
            w,
            rootmat,
            13,
            6,
        )
        for n in sides:
            q = p + d * 0.064 + u * 0.051 * n - Z * 0.042
            arc(
                [p + Z * 0.009, p + d * 0.024 + u * 0.044 * n, q],
                lambda t: 0.014 - 0.011 * t,
                w,
                oxid,
                11,
                6,
            )
            oval(q, X * 0.009, Y * 0.009, Z * 0.0036, pit, w, 7, 4)
# Flatten just the bark where the branching toes wear against the stone.
for v, weights in zip(mesh.verts, mesh.weights):
    if weights[0][0].startswith("Toe.") and v.z < 0.0004:
        v.z = 0.0004
mesh.finish("Hot Seed")


def pose(name, t, p, key, beat):
    def kiln(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    turn = kiln(1, 14, 18, 33)
    squeeze = kiln(9, 28, 34, 43)
    part = kiln(30, 41, 56, 69)
    spit = kiln(34, 48, 48, 63)
    cool = kiln(51, 65, 71, 86)
    hit = beat("Hit", 0.024, 0.179, 0.23, 0.57)
    drag = beat("Hit", 0.173, 0.496, 0.669, 0.951)
    bloom = beat("Victory", 0.014, 0.189, 0.363, 0.513)
    sway = beat("Victory", 0.239, 0.57, 0.731, 0.933)
    drop = beat("Yield", 0.038, 0.487)
    cold = beat("Yield", 0.318, 0.949)
    off = V(
        (
            0.028 * sin(p)
            + 0.064 * walk * cos(p)
            - 0.071 * turn
            + 0.083 * squeeze
            - 0.052 * part
            + 0.064 * cool
            + 0.121 * hit
            - 0.071 * drag
            + 0.098 * bloom
            - 0.08 * sway
            + 0.132 * drop,
            0.024 * cos(p)
            + 0.072 * turn
            + 0.101 * squeeze
            - 0.164 * part
            + 0.085 * cool
            + 0.126 * hit
            - 0.062 * drag
            + 0.096 * bloom
            - 0.074 * sway
            + 0.113 * cold,
            -0.041
            + 0.026 * sin(p)
            - 0.074 * walk * cos(p * 2) ** 2
            + 0.049 * turn
            - 0.086 * squeeze
            + 0.056 * part
            - 0.073 * cool
            - 0.106 * hit
            + 0.042 * drag
            - 0.083 * bloom
            + 0.057 * sway
            - 0.13 * drop
            - 0.101 * cold,
        )
    )
    key("Root", Q(), off)
    for i, (a, k, h) in enumerate(legs):
        phase = p + pi * (i in (1, 2)) + 0.174 * (i % 2)
        goal = h + walk * (0.183 * F * cos(phase) + 0.144 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, (k - a).normalized() + Z * 0.533)
        key(f"Rootlet.{i}", top, slide)
        key(f"Fork.{i}", top.inverted() @ lo)
        key(f"Toe.{i}", lo.inverted())
    tilt = Q(
        Z,
        0.078 * sin(p)
        + 0.124 * walk * cos(p)
        + 0.206 * turn
        - 0.168 * squeeze
        + 0.124 * part
        - 0.169 * cool
        + 0.237 * hit
        - 0.131 * drag
        + 0.171 * bloom
        - 0.209 * sway
        + 0.324 * drop,
    )
    key("Head", tilt)
    key(
        "Seed",
        Q(
            Y,
            0.293 * cos(p)
            + 0.327 * walk
            + 0.513 * turn
            - 0.676 * squeeze
            + 1.192 * part
            - 0.721 * cool
            + 0.534 * hit
            - 0.419 * drag
            + 0.61 * bloom
            - 0.881 * sway
            + 1.127 * cold,
        ),
        (tilt.inverted() @ (V((0, -2.146, 0.886)) - head - off) - (seed - head)) * spit
        + Y * 0.113 * squeeze,
    )
    for s in sides:
        key(
            f"Valve.{s}",
            Q(
                Z,
                s
                * (
                    0.016
                    + 0.024 * sin(p)
                    + 0.037 * walk
                    + 0.052 * turn
                    - 0.085 * squeeze
                    + 0.172 * part
                    - 0.043 * cool
                    + 0.127 * hit
                    - 0.035 * drag
                    - 0.043 * bloom
                    + 0.131 * sway
                    + 0.067 * drop
                    - 0.081 * cold
                ),
            ),
        )
    key(
        "Stalk",
        Q(
            Y,
            0.153 * sin(p)
            + 0.212 * walk * cos(p)
            - 0.277 * turn
            + 0.298 * squeeze
            - 0.311 * part
            + 0.237 * cool
            + 0.391 * hit
            - 0.316 * drag
            - 0.238 * bloom
            + 0.42 * sway
            - 0.438 * drop,
        ),
    )
    key(
        "Leaf",
        Q(
            X,
            0.184 * sin(p + 1)
            + 0.311 * walk * cos(p)
            + 0.416 * turn
            - 0.379 * squeeze
            + 0.538 * part
            - 0.362 * cool
            + 0.683 * hit
            - 0.361 * drag
            + 0.466 * bloom
            - 0.627 * sway
            + 0.614 * cold,
        )
        @ Q(
            Y,
            0.13 * cos(p)
            + 0.181 * walk
            - 0.237 * turn
            + 0.171 * squeeze
            - 0.231 * part
            + 0.184 * cool
            - 0.29 * hit
            + 0.127 * drag
            + 0.161 * bloom
            - 0.213 * sway
            - 0.266 * cold,
        ),
    )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
