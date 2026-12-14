"""Hawser Hand. Ship Shadow Tow.
Blender 4.3.2 -- hawserhand.py -- hawser_hand/model.glb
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
rng = random.Random(469860)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Hawser Hand", bpy.data.armatures.new("Longshore")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.568))
head = root + Z * 0.116
hub = head + Z * 0.047
b = bones.new("Root")
b.head = root
b.tail = root + Y * 0.241
joint("Head", head, head + Z * 0.094, "Root")
joint("Hub", hub, hub + Z * 0.217, "Head")
seal = hub + F * 0.241 + Z * 0.014
joint("Tow", seal, seal + F * 0.184, "Root")
legs = []
for i, angle in enumerate([-1.971, -1.091, -0.174, 0.63, 1.891]):
    d = Q(Z, angle) @ F
    a = d * 0.369 + Z * 0.59
    k = d * (0.687 + 0.078 * sin(i)) + Z * 0.405
    h = d * (1.029 + 0.069 * cos(i * 3.56)) + Z * 0.084
    legs.append((d, a, k, h))
    joint(f"Knuckle.{i}", a, k, "Root")
    joint(f"Finger.{i}", k, h, f"Knuckle.{i}")
    joint(f"Pad.{i}", h, h + d * 0.147, f"Finger.{i}")
wrist = [
    V(p)
    for p in [
        (0, 0.349, 0.546),
        (0.09, 0.693, 0.419),
        (0.232, 0.996, 0.208),
        (0.257, 1.285, 0.129),
        (0.065, 1.533, 0.124),
        (-0.241, 1.563, 0.113),
        (-0.439, 1.414, 0.133),
        (-0.383, 1.174, 0.122),
        (-0.137, 1.059, 0.123),
        (0.259, 1.141, 0.362),
        (0.671, 1.284, 0.347),
        (1.012, 1.268, 0.297),
        (1.197, 1.116, 0.184),
        (1.286, 0.827, 0.132),
        (1.411, 0.599, 0.121),
        (1.617, 0.51, 0.123),
    ]
]
for j, c in enumerate(wrist):
    joint(f"Twist.{j}", c, c + Y * 0.117, "Root")
sides = (-1, 1)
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


iron = mesh.front = surface(
    "Riveted iron", (0.047, 0.053, 0.056), 0.616, 0.453, cloth="iron"
)
pitch = surface("Pitch", (0.009, 0.011, 0.012), 0.277, 0.512, cloth="iron")
wire = surface("Copper wire", (0.316, 0.063, 0.034), 0.613, 0.391, cloth="iron")
gold = surface("Bilge brass", (0.238, 0.167, 0.097), 0.766, 0.379, cloth="iron")
edge = surface("Gunnel", (0.142, 0.138, 0.127), 0.699, 0.322, cloth="iron")
hemp = surface("Sailcloth", (0.112, 0.091, 0.069), 0.32, 0.582, cloth="linen")
hemp2 = surface("Tarred cord", (0.068, 0.063, 0.049), 0.381, 0.533, cloth="linen")
sea = surface("Glass", (0.037, 0.164, 0.177), 0.431, 0.232, cloth="iron")
glow = surface("Signal", (0.122, 0.698, 0.633), 0.168, 0.202, 1.15)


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


def barrel(p, a, b, c, rows, w, m, n=18):
    def sample(t, v):
        z, r = profile(rows, t)
        return p + c * z + r * (a * cos(tau * v) + b * sin(tau * v)), w, (v, t)

    grid(len(rows) - 1, n, sample, m)


base = group("Root")
oval(root, X * 0.546, Y * 0.517, Z * 0.231, pitch, base, 35, 17)
for i, (d, a, k, h) in enumerate(legs):
    n = Z.cross(d)
    u = group(f"Knuckle.{i}")
    v = group(f"Finger.{i}")
    w = group(f"Pad.{i}")

    # The finger guards fan outward from the visor. Large nail heads remain visible in profile.
    def plate(t, v):
        x = v * 2 - 1
        r = 0.177 + 0.369 * t
        return (
            r * d
            + n * x * (0.091 + 0.097 * sin(t * pi * 0.906))
            + Z * (0.784 - 0.193 * t * t - 0.081 * x * x)
        )

    grid(16, 19, lambda t, v: (plate(t, v), base, (v, t)), iron, True)
    for j in (0, 0.5, 1):
        line(lambda t: plate(t, j), 0.01, base, wire if j == 0.5 else edge, 15, 6)
        studs(lambda t: plate(t, j), base, 6, 0.014 if j == 0.5 else 0.009, gold)
    for j, c in enumerate((a, k, h)):
        radius = [0.121, 0.096, 0.064][j]
        weight = [u, v, w][j]
        line(
            lambda t: c + n * (2 * t - 1) * radius * 1.103, radius, weight, pitch, 2, 15
        )
        for s in sides:
            end = c + n * radius * s * 1.034
            ring(end, n, radius, weight, edge, 0.013, 18)
            ring(end, n, radius * 0.596, weight, gold, 0.012, 13)
            oval(
                end + n * 0.009 * s,
                d * radius * 0.406,
                Z * radius * 0.406,
                n * 0.024,
                iron,
                weight,
                8,
                5,
            )
            stud(end + n * 0.029 * s, 0.019, weight, edge)
    for j, (p, q, w1, r) in enumerate(((a, k, u, 0.101), (k, h, v, 0.063))):
        axis = (q - p).normalized()
        top = axis.cross(n)
        barrel(
            p,
            n,
            top,
            q - p,
            [
                (0, r),
                (0.11, r),
                (0.181, r * 1.14),
                (0.671, r * 0.863),
                (0.804, r),
                (0.94, r * 0.71),
                (1, r * 0.693),
            ],
            w1,
            iron,
            10,
        )
        for b0 in (0.14, 0.693, 0.817):
            ring(
                p.lerp(q, b0),
                axis,
                r * (1.051 if b0 < 0.33 else 0.919),
                w1,
                edge,
                0.011,
                10,
            )
        for s in sides:
            line(
                lambda t: p.lerp(q, t) + n * r * 0.512 * s + top * r * 0.837,
                0.009,
                w1,
                edge,
                5,
                5,
            )
            for b0 in (0.237, 0.62):
                stud(
                    p.lerp(q, b0) + n * r * 0.512 * s + top * r * 0.898, 0.014, w1, gold
                )
        barrel(
            p + top * r * 0.942,
            n,
            0.29 * top,
            q - p,
            [
                (0.13, 0),
                (0.17, r * 0.91),
                (0.511, r * 0.821),
                (0.76, r * 0.71),
                (0.846, 0),
            ],
            w1,
            iron,
            9,
        )
    barrel(
        h,
        d,
        n,
        Z,
        [
            (-0.0835, 0.101),
            (-0.0835, 0.157),
            (-0.067, 0.164),
            (-0.019, 0.167),
            (0.021, 0.146),
            (0.031, 0),
        ],
        w,
        iron,
        22,
    )
    for s in sides:
        loop(h + Z * (0.034 * s - 0.026), d * 0.164, n * 0.164, 0.014, w, gold, 25, 6)
    for j in range(3):

        def lay(t):
            q = t * tau
            c = q * 11 + j * tau / 3
            return (
                h
                + (d * sin(q) + n * cos(q)) * (0.144 + 0.018 * cos(c))
                + Z * (0.018 + 0.019 * sin(c))
            )

        line(lay, 0.021, w, hemp if j == 0 else hemp2, 92, 5)
# Copper dome and black cut-out visor on a swivelling brass ring.
w = group("Head")
barrel(
    head,
    X,
    Y,
    Z,
    [(-0.068, 0.191), (-0.026, 0.234), (0.008, 0.242), (0.071, 0.217), (0.127, 0.183)],
    w,
    iron,
    34,
)
for r, z in ((0.244, 0.016), (0.225, 0.061)):
    ring(head + Z * z, Z, r, w, edge, 0.013, 36)
w = group("Hub")
barrel(
    hub,
    X,
    Y,
    Z,
    [
        (0, 0.206),
        (0.048, 0.221),
        (0.11, 0.216),
        (0.162, 0.181),
        (0.196, 0.154),
        (0.228, 0.066),
        (0.237, 0),
    ],
    w,
    gold,
    48,
)
for z, r in [(0.036, 0.219), (0.122, 0.216), (0.207, 0.126)]:
    ring(hub + Z * z, Z, r, w, iron, 0.012, 40)
for i in range(12):
    d = Q(Z, tau * i / 12) @ F
    arc(
        [
            hub + d * 0.212 + Z * 0.023,
            hub + d * 0.213 + Z * 0.119,
            hub + d * 0.154 + Z * 0.201,
            hub + Z * 0.241,
        ],
        0.009,
        w,
        iron,
        14,
        6,
    )
    stud(hub + d * 0.217 + Z * 0.122, 0.014, w, edge)
stud(hub + Z * 0.241, 0.026, w, gold)


def bezel(t, v):
    a = (t * 2 - 1) * 1.144
    return (
        hub
        + (F * cos(a) + X * sin(a)) * (0.227 + 0.016 * abs(v * 2 - 1) ** 4)
        + Z * (0.047 + 0.079 * v + 0.018 * abs(a))
    )


grid(22, 7, lambda t, v: (bezel(t, v), w, (v, t)), pitch, True)
for j in (0, 1):
    line(lambda t: bezel(t, j), 0.013, w, edge, 23, 7)
for j in range(13):
    line(lambda t: bezel(j / 12, t) + F * 0.001, 0.006, w, gold, 6, 5)
for j in range(12):
    p = bezel((j + 0.5) / 12, 0.51)
    oval(
        p,
        X * 0.011,
        Y * 0.011,
        Z * (0.011 + 0.018 * sin(j * pi / 11)),
        glow if j in [4, 5, 6, 7] else sea,
        w,
        8,
        6,
    )


# Wet wrist coil. Countertwisted three-ply rope follows sixteen control joints.
def cord(t):
    return path(wrist, t)


def blend(t):
    v = t * (len(wrist) - 1)
    i = min(int(v), len(wrist) - 2)
    return mix(f"Twist.{i}", f"Twist.{i+1}", v - i)


line(cord, 0.059, blend, pitch, 110, 8)
for j in range(3):

    def strand(t):
        u = (cord(min(1, t + 0.0004)) - cord(max(0, t - 0.0004))).normalized()
        v = u.cross(Z).normalized()
        phase = t * tau * 25 + j * tau / 3
        return cord(t) + 0.034 * (v * cos(phase) + u.cross(v) * sin(phase))

    line(
        strand,
        lambda t: 0.039 * (1 - 0.889 * t**43),
        blend,
        hemp if j == 0 else hemp2,
        301,
        7,
    )
for t in (0.027, 0.042, 0.058, 0.881, 0.892, 0.903, 0.914):
    a = cord(t)
    u = cord(t + 0.001) - cord(t - 0.001)
    ring(a, u, 0.077, blend(t), wire, 0.013, 17)
w = group("Tow")
for j in range(3):

    def lay(t):
        a = t * tau
        v = a * 8 + j * tau / 3
        return (
            seal
            + (X * sin(a) + Z * cos(a)) * (0.078 + 0.01 * sin(v))
            + F * 0.013 * cos(v)
        )

    line(lay, 0.012, w, wire if j == 0 else edge, 78, 6)
loop(seal, X * 0.063, Z * 0.063, 0.006, w, glow)
mesh.finish("Ship Shadow Tow")


def pose(name, t, p, key, beat):
    def tide(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    point = tide(1, 14, 21, 36)
    brace = tide(9, 26, 32, 45)
    draw = tide(27, 42, 51, 66)
    line = tide(31, 48, 48, 62)
    jerk = tide(49, 61, 69, 85)
    hit = beat("Hit", 0.021, 0.173, 0.269, 0.578)
    reset = beat("Hit", 0.212, 0.539, 0.697, 0.922)
    winch = beat("Victory", 0.017, 0.215, 0.318, 0.524)
    reel = beat("Victory", 0.211, 0.577, 0.729, 0.927)
    sag = beat("Yield", 0.037, 0.512)
    stop = beat("Yield", 0.241, 0.938)
    off = V(
        (
            0.023 * sin(p)
            + 0.056 * walk * sin(p)
            - 0.091 * point
            + 0.116 * brace
            - 0.052 * draw
            + 0.073 * jerk
            + 0.114 * hit
            - 0.059 * reset
            + 0.089 * winch
            - 0.077 * reel
            + 0.101 * sag,
            0.026 * cos(p)
            + 0.104 * point
            + 0.056 * brace
            - 0.234 * draw
            + 0.117 * jerk
            + 0.089 * hit
            - 0.093 * reset
            + 0.114 * winch
            - 0.102 * reel
            + 0.122 * stop,
            0.016 * sin(2 * p)
            + 0.063 * walk * cos(p * 2) ** 2
            + 0.089 * point
            - 0.093 * brace
            + 0.068 * draw
            - 0.083 * jerk
            - 0.081 * hit
            + 0.053 * reset
            - 0.062 * winch
            + 0.114 * reel
            - 0.098 * sag
            - 0.069 * stop,
        )
    )
    key("Root", Q(), off)
    for i, (d, a, k, h) in enumerate(legs):
        phase = p + tau * i * 0.4
        goal = h + walk * (0.172 * F * cos(phase) + 0.131 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, d + Z * 0.743)
        key(f"Knuckle.{i}", top, slide)
        key(f"Finger.{i}", top.inverted() @ lo)
        key(f"Pad.{i}", lo.inverted())
    key(
        "Head",
        Q(
            X,
            0.067 * cos(p)
            + 0.143 * walk * sin(p)
            - 0.201 * point
            + 0.169 * brace
            - 0.21 * draw
            + 0.163 * jerk
            + 0.224 * hit
            - 0.143 * reset
            + 0.173 * winch
            - 0.271 * reel
            + 0.337 * stop,
        )
        @ Q(
            Y,
            0.082 * sin(p)
            - 0.118 * walk
            - 0.191 * point
            + 0.214 * brace
            - 0.113 * draw
            + 0.161 * jerk
            - 0.17 * hit
            + 0.154 * reset
            + 0.163 * winch
            - 0.239 * reel
            + 0.531 * sag,
        ),
    )
    key(
        "Hub",
        Q(
            Z,
            0.149 * sin(p)
            + 0.278 * walk
            + 0.672 * point
            - 0.621 * brace
            + 0.183 * draw
            - 0.248 * jerk
            - 0.841 * hit
            + 0.397 * reset
            - 0.814 * winch
            + 1.136 * reel
            - 0.613 * stop,
        ),
    )
    key(
        "Tow",
        Q(
            Y,
            0.183 * sin(p)
            + 0.38 * walk
            + 0.543 * point
            - 0.646 * brace
            + 0.813 * draw
            - 1.311 * jerk
            + 0.351 * hit
            - 0.334 * reset
            + 0.488 * winch
            - 0.812 * reel
            + 0.797 * stop,
        ),
        (V((0, -2.112, 0.863)) - off - seal) * line,
    )
    for j in range(len(wrist)):
        q = p - 0.617 * j
        f = min(1, j / 3)
        delay = tide(6 + j, 18 + j, 21 + j, 37 + j)
        pull = tide(27 + j, 39 + j, 41 + j, 57 + j)
        kick = beat(
            "Hit",
            0.008 + j * 0.018,
            0.203 + j * 0.019,
            0.271 + j * 0.019,
            0.679 + j * 0.019,
        )
        diff = V(
            (
                0.019 * cos(q)
                + 0.074 * walk * sin(q)
                - 0.097 * delay
                + 0.117 * pull
                + 0.073 * kick
                - 0.079 * reset
                + 0.098 * winch
                - 0.053 * reel
                + 0.031 * sag,
                0.013 * sin(q)
                + 0.074 * walk * cos(q)
                + 0.086 * delay
                - 0.156 * pull
                + 0.121 * kick
                - 0.052 * reset
                + 0.086 * winch
                - 0.102 * reel
                + 0.052 * stop,
                0.013 * (1 + cos(q))
                + 0.044 * walk * (1 + sin(q))
                + 0.19 * delay
                + 0.119 * pull
                + 0.087 * kick
                + 0.173 * winch
                + 0.138 * reel
                + 0.041 * sag,
            )
        )
        key(
            f"Twist.{j}",
            Q(
                Z,
                0.114 * sin(q)
                + 0.159 * walk * cos(q)
                + 0.194 * delay
                - 0.209 * pull
                + 0.157 * kick
                - 0.169 * reset
                + 0.197 * winch
                - 0.177 * reel
                + 0.154 * stop,
            ),
            (diff - off) * f,
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
