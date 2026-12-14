"""Weir Mother. Harvest of Light.
Blender 4.3.2 -- weirmother.py -- weir_mother/model.glb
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
rng = random.Random(476823)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Weir Mother", bpy.data.armatures.new("Reflection brood")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.661))
head = V((0, -0.639, 0.735))
jaw = head + V((0, -0.081, -0.056))
pivot = V((0, -0.131, 1.129))
tail = V((0, 1.017, 0.743))
b = bones.new("Root")
b.head = root
b.tail = root + Y * 0.307
joint("Head", head, head + F * 0.389, "Root")
joint("Jaw", jaw, jaw + F * 0.349, "Head")
joint("Basket", pivot, pivot + Y * 0.431, "Root")
joint("Tail", tail, tail + Y * 0.231, "Root")
sides = (-1, 1)
legs = []
for s in sides:
    joint(f"Fan.{s}", tail, tail + Y * 0.414 + Z * 0.229 * s, "Tail")
    joint(
        f"Barbel.{s}",
        jaw + V((s * 0.261, -0.272, 0.012)),
        jaw + V((s * 0.647, -0.351, 0.016)),
        "Head",
    )
    joint(
        f"Slack.{s}",
        jaw + V((s * 0.115, -0.32, -0.021)),
        jaw + V((s * 0.174, -0.357, -0.211)),
        "Jaw",
    )
    joint(
        f"Gill.{s}",
        head + V((s * 0.312, -0.086, 0.013)),
        head + V((s * 0.445, 0.125, 0.037)),
        "Head",
    )
    for j in range(2):
        a = V((s * (0.347 - 0.059 * j), -0.428 + 0.992 * j, 0.534))
        k = V((s * (0.613 - 0.061 * j), -0.612 + 1.229 * j, 0.361))
        h = V((s * (0.729 - 0.039 * j), -0.673 + 1.438 * j, 0.108))
        i = len(legs)
        legs.append((a, k, h))
        joint(f"Lobe.{i}", a, k, "Root")
        joint(f"Ray.{i}", k, h, f"Lobe.{i}")
        joint(f"Foot.{i}", h, h + X * 0.087 * s, f"Ray.{i}")
lights = []
for j in range(9):
    # Keep all idle sparks inside the taper, including their drifting satellites.
    u = 0.064 + j * 0.081
    r = 0.369 - 0.323 * u * u
    p = V(
        (
            0.394 * r * sin(j * 2.472),
            -0.604 + 1.629 * u,
            1.386 + 0.204 * u**3 + 0.044 * cos(u * tau) + r * 0.178 * cos(j * 3.411),
        )
    )
    lights.append(p)
    joint(f"Glimmer.{j}", p, p + F * 0.071, "Basket")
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


hide = mesh.front = surface(
    "Tarn hide", (0.115, 0.111, 0.048), 0.242, 0.427, cloth="iron"
)
belly = surface("Silt", (0.258, 0.183, 0.126), 0.204, 0.426, cloth="iron")
flesh = surface("Red webbing", (0.191, 0.084, 0.054), 0.217, 0.437, cloth="linen")
reed = surface("Wicker", (0.158, 0.097, 0.046), 0.279, 0.537, cloth="linen")
cord = surface("Wet rope", (0.078, 0.059, 0.038), 0.273, 0.531, cloth="linen")
spot = surface("Bile", (0.051, 0.057, 0.026), 0.209, 0.398, cloth="iron")
pupil = surface("Black pupil", (0.009, 0.006, 0.004), 0.319, 0.231)
iris = surface("Iris", (0.261, 0.152, 0.048), 0.539, 0.267)
glow = surface("Reflections", (0.924, 0.413, 0.091), 0.248, 0.256, 1.946)
pink = surface("Soft lip", (0.324, 0.162, 0.11), 0.176, 0.352, cloth="iron")


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=reed):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=reed, gauge=0.006, n=22):
    u, v = axes(d)
    loop(c, r * u, r * v, gauge, w, m, n, 5)


body = group("Root")
face = group("Head")
chin = group("Jaw")


# Wrapped flank with a pale ventral seam.
def back(t, v):
    y, z, r, h = profile(
        [
            (-0.842, 0.719, 0.291, 0.211),
            (-0.618, 0.688, 0.434, 0.359),
            (-0.311, 0.654, 0.513, 0.437),
            (0.073, 0.655, 0.491, 0.453),
            (0.441, 0.661, 0.42, 0.391),
            (0.767, 0.687, 0.303, 0.284),
            (1.053, 0.746, 0.127, 0.167),
            (1.178, 0.746, 0.031, 0.069),
        ],
        t,
    )
    a = tau * v
    return V((r * sin(a), y, z + h * cos(a)))


for j in range(4):
    grid(
        32,
        16,
        lambda t, v: (back(t, (j + v) / 4), body, ((j + v) / 4, t)),
        hide if j in (0, 3) else belly,
    )
for i in range(193):
    t = rand(0.075, 0.865)
    v = rand(-0.288, 0.288)
    p = back(t, v)
    r = rand(0.005, 0.021)
    oval(
        p,
        X * r,
        Y * r * 1.28,
        Z * r * 0.718,
        rng.choice((spot, spot, hide, belly)),
        body,
        7,
        4,
    )
for s in sides:
    for j in range(6):
        line(
            lambda t: back(
                0.123 + t * 0.297, s * (0.267 + 0.013 * j + 0.017 * sin(t * pi))
            ),
            0.007,
            body,
            belly,
            18,
            5,
        )


# The face flattens into a shallow upturned gape.
def skull(t, v):
    y, z, r, h = profile(
        [
            (-0.417, 0.033, 0.141, 0.013),
            (-0.396, 0.067, 0.232, 0.051),
            (-0.336, 0.092, 0.291, 0.097),
            (-0.237, 0.117, 0.358, 0.156),
            (-0.112, 0.113, 0.391, 0.203),
            (0.052, 0.071, 0.426, 0.257),
            (0.21, 0.064, 0.358, 0.218),
        ],
        t,
    )
    a = tau * v
    return head + V((r * sin(a), y, z + h * cos(a)))


grid(29, 52, lambda t, v: (skull(t, v), face, (v, t)), hide)
oval(
    head + V((0, -0.214, -0.028)), X * 0.299, Y * 0.216, Z * 0.099, pupil, face, 32, 11
)
oval(
    head + V((0, -0.169, -0.099)), X * 0.326, Y * 0.269, Z * 0.123, belly, chin, 34, 17
)
for s in sides:

    def rim(t):
        x = t * 2 - 1
        return head + V(
            (
                0.337 * x,
                -0.425 + 0.217 * x * x,
                0.013 + 0.032 * s - 0.097 * x * x + 0.024 * cos(x * 3.141),
            )
        )

    line(
        rim,
        lambda t: 0.014 + 0.011 * sin(t * pi),
        face if s == 1 else chin,
        pink,
        42,
        8,
    )
    line(
        lambda t: rim(t) + Z * 0.024 * s,
        0.012,
        face if s == 1 else chin,
        belly if s < 0 else hide,
        42,
        7,
    )
    p = head + V((s * 0.246, -0.299, 0.172))
    n = V((s * 0.628, -0.696, 0.349)).normalized()
    u, v = axes(n)
    oval(p, u * 0.076, v * 0.076, n * 0.053, spot, face, 26, 13)
    ring(p + n * 0.031, n, 0.057, face, belly, 0.009, 23)
    ring(p + n * 0.046, n, 0.036, face, iris, 0.009, 22)
    oval(p + n * 0.052, u * 0.029, v * 0.029, n * 0.015, pupil, face, 21, 9)
    stud(p + n * 0.068 + Z * 0.013 - X * 0.011, 0.006, face, glow)
    for j in range(29):
        t = rand(0.22, 0.73)
        r = rand(0.004, 0.013)
        stud(skull(t, s * rand(0.042, 0.193)), r, face, rng.choice((spot, belly)))
    g = group(f"Gill.{s}")
    for j in range(5):
        arc(
            [
                head + V((s * 0.336, -0.116, 0.219)),
                head + V((s * (0.393 + 0.016 * j), -0.108 + 0.042 * j, 0.083)),
                head + V((s * (0.39 + 0.019 * j), -0.013 + 0.044 * j, -0.107)),
                head + V((s * 0.213, 0.124 + 0.033 * j, -0.246)),
            ],
            0.016,
            g,
            spot if j % 2 else belly,
            18,
            7,
        )
    w = group(f"Barbel.{s}")
    arc(
        [
            head + V((s * 0.233, -0.332, 0.013)),
            head + V((s * 0.417, -0.467, 0.061)),
            head + V((s * 0.689, -0.538, 0.032)),
            head + V((s * 0.86, -0.539, -0.142)),
            head + V((s * 0.924, -0.487, -0.342)),
            head + V((s * 0.901, -0.401, -0.412)),
        ],
        lambda t: 0.016 - 0.014 * t,
        w,
        pink,
        42,
        7,
    )
    w = group(f"Slack.{s}")
    for j in range(2):
        a = head + V((s * (0.078 + 0.114 * j), -0.399 + 0.041 * j, -0.041))
        arc(
            [
                a,
                a + F * 0.048 - Z * 0.071,
                a + V((s * (0.02 + 0.088 * j), -0.059, -0.207)),
                a + V((s * (0.064 + 0.141 * j), -0.023, -0.343 + 0.099 * j)),
            ],
            lambda t: 0.011 - 0.009 * t,
            w,
            belly,
            22,
            6,
        )
for i, (a, k, h) in enumerate(legs):
    s = -1 if a.x < 0 else 1
    u = group(f"Lobe.{i}")
    v = group(f"Ray.{i}")
    w = group(f"Foot.{i}")
    oval(a, X * 0.171, Y * 0.174, Z * 0.174, hide, u, 17, 11)
    line(lambda t: a.lerp(k, t), lambda t: 0.143 - 0.039 * t, u, hide, 7, 17)
    oval(k, X * 0.099, Y * 0.107, Z * 0.11, hide, u, 17, 9)
    line(lambda t: k.lerp(h, t), lambda t: 0.093 - 0.017 * t, v, belly, 7, 17)
    for j in range(7):
        d = (X * cos(j * pi / 4) + Y * sin(j * pi / 4)) * 0.061
        arc([k + d, h + d * 0.849 + Z * 0.098, h + d], 0.018, v, hide, 8, 5)

    def lobe(t, v):
        a = (v * 2 - 1) * 1.854
        r = 0.061 + t * 0.206 * (0.942 + 0.058 * cos(v * 12 * pi))
        return h + V(
            (
                s * r * cos(a),
                r * sin(a),
                -0.1075 * (1 - (1 - t) ** 2) + 0.006 * (1 - cos(v * 12 * pi)) * t,
            )
        )

    grid(14, 48, lambda t, v: (lobe(t, v), w, (v, t)), flesh, s == 1)
    for j in range(13):
        line(
            lambda t: lobe(t, j / 12) + Z * (0.018 - 0.015 * t),
            lambda t: 0.019 - 0.016 * t,
            w,
            belly if j % 2 else hide,
            14,
            6,
        )
for s in sides:
    w = group(f"Fan.{s}")

    def tailfin(t, v):
        return tail + V(
            (
                0.079 * sin(t * 3.31),
                0.644 * t - 0.121 * t * v**2 + 0.023 * t * cos(v * 9 * pi),
                s * v * (0.092 + 0.323 * sin(t * 2.077)),
            )
        )

    grid(26, 47, lambda t, v: (tailfin(t, v), w, (v, t)), flesh, s < 0)
    for j in range(10):
        line(
            lambda t: tailfin(t, j / 9),
            lambda t: 0.015 - 0.011 * t,
            w,
            hide if j % 3 else belly,
            21,
            6,
        )
# Suspended fyke with paired throat hoops and a woven return.
basket = group("Basket")


def weir(t, v):
    a = tau * v
    r = 0.369 - 0.323 * t**2
    return V(
        (
            r * sin(a),
            -0.604 + 1.629 * t,
            1.386 + 0.204 * t**3 + 0.044 * cos(pi * t * 2) + r * 0.963 * cos(a),
        )
    )


for j in range(24):
    line(lambda t: weir(t, j / 24), 0.012, basket, reed, 27, 5)
for j in range(16):
    loopfn = lambda v: weir(j / 16, v)
    line(loopfn, 0.016 if j % 4 == 0 else 0.009, basket, cord if j % 3 else reed, 36, 6)
for j in range(3):
    line(lambda v: weir(0.019 * j, v), 0.018, basket, reed, 39, 7)
    for i in range(9):
        c = weir(0.02 * j, i / 9)
        ring(c, weir(0.02 * j, i / 9 + 0.003) - c, 0.018, basket, cord, 0.005, 11)
for j, c in enumerate(lights):
    w = group(f"Glimmer.{j}")
    stud(c, 0.027, w, glow, 9)
    for k in range(7):
        stud(
            c
            + V((rand(-0.056, 0.056), rand(-0.043, 0.043), rand(-0.047, 0.047)))
            * (1 - 0.046 * j),
            rand(0.004, 0.009),
            w,
            glow,
        )
for s in sides:
    for j in range(3):
        u = 0.142 + 0.216 * j
        for h in range(3):
            line(
                lambda t: back(u + 0.01 * h, s * (0.017 + 0.464 * t)) * 1.026,
                0.012,
                body,
                cord if h % 2 else reed,
                21,
                5,
            )
        p = back(u, s * 0.173)
        q = weir(0.089 + 0.234 * j, s * 0.319)
        for h in range(3):
            line(
                lambda t: (p + Y * 0.019 * h).lerp(q + Y * 0.013 * h, t),
                0.012,
                lambda t: mix("Root", "Basket", t),
                reed if h % 2 else cord,
                7,
                5,
            )
        stud(p, 0.044, body, reed)
        if j > 0:
            oval(
                p + X * s * 0.02 - Z * 0.114,
                X * 0.054,
                Y * 0.068,
                Z * 0.123,
                reed,
                body,
                11,
                8,
            )
            ring(p + X * s * 0.02 - Z * 0.121, Z, 0.068, body, cord, 0.009, 11)
    for j in range(9):
        line(
            lambda t: back(
                0.346 + 0.229 * t, s * (0.142 + 0.011 * j + 0.081 * sin(t * pi))
            )
            * 1.044,
            0.005,
            body,
            cord,
            13,
            4,
        )
        line(
            lambda t: back(
                0.346 + 0.024 * j + 0.031 * sin(t * pi), s * (0.153 + 0.149 * t)
            )
            * 1.046,
            0.004,
            body,
            reed,
            11,
            4,
        )
mesh.finish("Harvest of Light")


def pose(name, t, p, key, beat):
    def net(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    fan = net(2, 13, 19, 34)
    feel = net(9, 29, 36, 48)
    tip = net(27, 42, 52, 68)
    drain = net(48, 63, 71, 85)
    hit = beat("Hit", 0.016, 0.137, 0.242, 0.513)
    rock = beat("Hit", 0.179, 0.539, 0.671, 0.927)
    sift = beat("Victory", 0.023, 0.197, 0.334, 0.521)
    keep = beat("Victory", 0.302, 0.56, 0.734, 0.93)
    tire = beat("Yield", 0.018, 0.426)
    sink = beat("Yield", 0.276, 0.957)
    off = V(
        (
            0.02 * sin(p)
            + 0.092 * walk * sin(p)
            - 0.11 * fan
            + 0.089 * feel
            - 0.046 * tip
            + 0.097 * drain
            + 0.109 * hit
            - 0.072 * rock
            + 0.087 * sift
            - 0.083 * keep
            + 0.084 * tire,
            0.013 * cos(p)
            + 0.099 * fan
            + 0.061 * feel
            - 0.156 * tip
            + 0.123 * drain
            + 0.112 * hit
            - 0.09 * rock
            + 0.092 * sift
            - 0.099 * keep
            + 0.085 * sink,
            0.019 * sin(p)
            + 0.069 * walk * cos(p * 2) ** 2
            + 0.083 * fan
            - 0.041 * feel
            + 0.056 * tip
            - 0.063 * drain
            - 0.079 * hit
            + 0.047 * rock
            - 0.054 * sift
            + 0.111 * keep
            - 0.066 * tire
            - 0.052 * sink,
        )
    )
    key("Root", Q(), off)
    for i, (a, k, h) in enumerate(legs):
        phase = p + pi * (i in (1, 2)) + 0.213 * (i % 2)
        goal = h + walk * (0.137 * F * cos(phase) + 0.118 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, (k - a).normalized() + Z * 0.588)
        key(f"Lobe.{i}", top, slide)
        key(f"Ray.{i}", top.inverted() @ lo)
        key(f"Foot.{i}", lo.inverted())
    key(
        "Head",
        Q(
            X,
            0.046 * cos(p)
            + 0.111 * walk * sin(p)
            - 0.201 * fan
            + 0.117 * feel
            + 0.08 * tip
            - 0.123 * drain
            - 0.219 * hit
            + 0.114 * rock
            + 0.127 * sift
            - 0.267 * keep
            + 0.121 * sink,
        )
        @ Q(
            Z,
            0.072 * sin(p)
            - 0.163 * walk * cos(p)
            - 0.167 * fan
            + 0.26 * feel
            - 0.142 * tip
            + 0.187 * drain
            - 0.271 * hit
            + 0.176 * rock
            + 0.177 * sift
            - 0.237 * keep
            + 0.368 * tire,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.057
            + 0.047 * cos(p * 2)
            + 0.08 * walk
            + 0.161 * fan
            - 0.027 * feel
            + 0.274 * tip
            - 0.071 * drain
            + 0.291 * hit
            + 0.083 * rock
            + 0.113 * sift
            + 0.318 * keep
            + 0.199 * tire,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.137 * sin(p)
            + 0.471 * walk * cos(p)
            + 0.293 * fan
            - 0.528 * feel
            + 0.46 * tip
            - 0.377 * drain
            - 0.47 * hit
            + 0.36 * rock
            + 0.441 * sift
            - 0.484 * keep
            + 0.421 * tire,
        ),
    )
    for s in sides:
        key(
            f"Fan.{s}",
            Q(
                X,
                s
                * (
                    0.093 * cos(p + s)
                    + 0.119 * walk
                    - 0.207 * fan
                    + 0.33 * feel
                    - 0.203 * tip
                    + 0.186 * drain
                    + 0.16 * hit
                    - 0.084 * rock
                    + 0.139 * sift
                    - 0.183 * keep
                    - 0.239 * tire
                ),
            ),
        )
        key(
            f"Barbel.{s}",
            Q(
                Z,
                -s
                * (
                    0.123 * sin(p + s)
                    + 0.146 * walk
                    - 0.28 * fan
                    + (0.16 if s < 0 else 1.442) * feel
                    + 0.21 * tip
                    - 0.218 * drain
                    + 0.427 * hit
                    + 0.118 * rock
                    + 0.234 * sift
                    + 0.671 * keep
                    + 0.127 * tire
                ),
            ),
        )
        key(
            f"Slack.{s}",
            Q(
                Y,
                s
                * (
                    0.129 * sin(p + s)
                    + 0.168 * walk
                    - 0.192 * fan
                    + 0.431 * feel
                    - 0.209 * tip
                    + 0.173 * drain
                    + 0.338 * hit
                    + 0.077 * rock
                    + 0.176 * sift
                    - 0.313 * keep
                    + 0.221 * tire
                ),
            ),
        )
        key(
            f"Gill.{s}",
            Q(
                Z,
                -s
                * (
                    0.09 * sin(p * 2 + s)
                    + 0.124 * walk
                    - 0.159 * fan
                    + 0.186 * feel
                    - 0.11 * tip
                    + 0.091 * drain
                    + 0.157 * hit
                    - 0.113 * rock
                    + 0.164 * sift
                    - 0.121 * keep
                    + 0.083 * tire
                ),
            ),
        )
    turn = Q(
        X,
        0.049 * cos(p)
        + 0.074 * walk * cos(p * 2)
        - 0.179 * fan
        - 0.091 * feel
        + 0.419 * tip
        - 0.118 * drain
        + 0.133 * hit
        - 0.101 * rock
        - 0.116 * sift
        + 0.251 * keep
        + 0.319 * tire,
    ) @ Q(
        Y,
        0.022 * sin(p)
        - 0.059 * walk
        + 0.081 * fan
        + 0.074 * feel
        - 0.089 * tip
        + 0.061 * drain
        - 0.073 * hit
        + 0.111 * rock
        + 0.068 * sift
        - 0.078 * keep
        - 0.293 * sink,
    )
    key("Basket", turn)
    for j, c in enumerate(lights):
        pulse = net(28 + j * 0.7, 48 + j, 48 + j, 61 + j)
        goal = V((0.107 * sin(j * 1.392), -2.273, 0.982 + 0.104 * sin(j * 0.746)))
        jitter = (0.86 - 0.059 * j) * V(
            (
                0.017 * sin(p + j),
                0.021 * cos(p + j),
                0.053 * cos(p + j)
                + 0.077 * walk
                - 0.052 * fan
                + 0.063 * feel
                - 0.059 * tip
                + 0.061 * drain
                + 0.078 * hit
                - 0.061 * rock
                + 0.072 * sift
                - 0.061 * keep
                + 0.059 * tire,
            )
        )
        key(
            f"Glimmer.{j}",
            Q(Z, 0.074 * sin(p + j)),
            jitter * (1 - pulse)
            + (turn.inverted() @ (goal - pivot - off) - (c - pivot)) * pulse,
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
