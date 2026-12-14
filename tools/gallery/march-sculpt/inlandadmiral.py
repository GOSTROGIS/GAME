"""Admiral of the Inland Tide. Ship Without Water.
Blender 4.3.2 -- inlandadmiral.py -- admiral_of_the_inland_tide/model.glb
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
rng = random.Random(512439)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Admiral of the Inland Tide", bpy.data.armatures.new("Under the keel")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0.014, 0.736))
chest = V((0, 0.167, 1.177))
head = V((0, 0.131, 1.879))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.248 * Z, "Chest")
tip = V((0, -1.734, 2.138))
joint("Prow", tip, tip + Y * 0.314, "Root")
joint("Keel", V((0, -0.664, 0.789)), V((0, -0.664, 0.443)), "Root")
joint("Stern", V((0, 1.116, 0.811)), V((0, 1.298, 1.192)), "Root")
sides = (-1, 1)
arms = {}
for s in sides:
    a = V((0.262 * s, 0.176, 1.723))
    k = V((0.4 * s, 0.082, 1.39))
    h = V((0.481 * s, -0.221, 1.245))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.111 * Z, f"Forearm.{s}")
    joint(f"Fin.{s}", head + X * 0.102 * s, head + X * 0.177 * s + Y * 0.123, "Head")
    joint(f"Cape.{s}", a, a + Y * 0.433 - Z * 0.456, "Chest")
    joint(
        f"Bells.{s}",
        V((0.464 * s, -0.521, 1.197)),
        V((0.464 * s, -0.521, 0.991)),
        "Root",
    )
    name = "Port" if s < 0 else "Starboard"
    joint(name, V((s * 0.297, 0.231, 0.654)), V((s * 0.612, 0.537, 0.477)), "Root")
    for i in range(4):
        a = V((0.36 * s, -0.873 + 0.481 * i, 0.574))
        joint(f"Foam.{s}.{i}", a, a + Y * 0.231, name)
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


steel = mesh.front = surface(
    "Corroded plate", (0.067, 0.079, 0.087), 0.647, 0.387, cloth="iron"
)
pitch = surface("Pitch", (0.011, 0.014, 0.017), 0.264, 0.521, cloth="iron")
bone = surface("Sea ivory", (0.263, 0.231, 0.197), 0.334, 0.466, cloth="iron")
teal = surface("Abyssal glass", (0.021, 0.132, 0.173), 0.457, 0.284, cloth="iron")
light = surface("Ship lights", (0.113, 0.483, 0.576), 0.524, 0.203, 0.552)
spray = surface("Salt foam", (0.194, 0.351, 0.369), 0.323, 0.336, cloth="iron")
sea = surface("Midnight wake", (0.019, 0.047, 0.073), 0.283, 0.224, cloth="iron")
brass = surface("Copper bloom", (0.161, 0.089, 0.052), 0.681, 0.431, cloth="iron")
gold = surface("Signal brass", (0.391, 0.238, 0.123), 0.713, 0.379, cloth="iron")
coral = surface("Deer coral", (0.131, 0.039, 0.027), 0.129, 0.562, cloth="iron")
wood = surface("Spent teak", (0.054, 0.039, 0.029), 0.298, 0.673, cloth="linen")
gray = surface("Dripping linen", (0.031, 0.039, 0.041), 0.186, 0.677, cloth="linen")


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


# Ribs, gunwales and an interior floor, all following the rising sheer.
base = group("Root")


def station(t):
    return profile(
        [
            (-1.598, 0.011, 1.377, 1.842),
            (-1.321, 0.116, 0.847, 1.671),
            (-0.986, 0.249, 0.632, 1.421),
            (-0.508, 0.409, 0.523, 1.197),
            (-0.071, 0.469, 0.46, 1.126),
            (0.426, 0.432, 0.439, 1.095),
            (0.877, 0.323, 0.506, 1.117),
            (1.173, 0.174, 0.623, 1.219),
            (1.404, 0.016, 0.897, 1.377),
        ],
        t,
    )


def hull(t, v, s):
    y, x, z, h = station(t)
    return V((s * x * (0.064 + 0.936 * sin(v * 1.314)), y, z + (h - z) * v))


for s in sides:
    grid(49, 21, lambda t, v: (hull(t, v, s), base, (t, v)), wood, s < 0)
    for v in (0.026, 0.19, 0.811, 0.918, 0.985):
        line(
            lambda t: hull(t, v, s),
            0.021 if v > 0.96 else 0.012,
            base,
            brass if v in (0.19, 0.918) else steel,
            57,
            7,
        )
    for j in range(17):
        a = (j + 0.46) / 17
        line(
            lambda t: hull(a + 0.031 * sin(t * pi) * (-1) ** j, t, s),
            0.018,
            base,
            brass,
            19,
            7,
        )
        for v in (0.267, 0.769):
            stud(hull(a + 0.031 * sin(v * pi) * (-1) ** j, v, s), 0.019, base, gold)
        if j % 2:
            p = hull(a, 0.974, s)
            for k in range(4):
                q = p + V((s * 0.057, -0.048, 0.023 + 0.041 * k))
                arc(
                    [p, p + X * 0.042 * s, q, q + Y * (0.033 * (-1) ** k) + Z * 0.031],
                    lambda t: 0.009 * (1 - 0.93 * t),
                    base,
                    coral,
                    11,
                    5,
                )
    for j in range(3):
        t = (0.172, 0.296, 0.786)[j]
        p = hull(t, 0.536, s)
        oval(p, X * 0.047, Y * 0.077, Z * 0.072, teal, base, 16, 11)
        loop(p + X * 0.031 * s, Y * 0.076, Z * 0.079, 0.011, base, gold)
        stud(p + X * 0.047 * s, 0.023, base, light)
    for j in range(2):

        def chain(t):
            return (
                hull(
                    0.161 + 0.741 * t,
                    0.939 - 0.364 * abs(sin(t * pi * 3 + j * 0.61)),
                    s,
                )
                + X * 0.029 * s
            )

        line(chain, 0.011, base, brass, 63)
        for i in range(47):
            p = chain(i / 47)
            loop(
                p,
                Y * 0.023,
                (X if i % 2 else Z) * 0.014,
                0.0046,
                base,
                gold if i % 4 == 0 else steel,
                12,
                5,
            )
    p = V((0.464 * s, -0.521, 1.197))
    w = group(f"Bells.{s}")
    line(lambda t: p.lerp(hull(0.369, 1, s), t), 0.014, base, wood)
    for j in range(3):
        c = p + V((0, 0.052 * j, -0.106 - 0.047 * j))
        arc([p, p + Y * 0.026 * j - Z * 0.071, c], 0.006, w, brass)
        line(
            lambda t: c - Z * 0.082 * t,
            lambda t: 0.019 + 0.013 * t * t,
            w,
            gold,
            14,
            11,
        )
        ring(c - Z * 0.077, Z, 0.032, w, brass, 0.006, 13)
grid(
    48,
    13,
    lambda t, v: (hull(t, 0.669, -1).lerp(hull(t, 0.669, 1), v), base, (t, v)),
    wood,
)
# Split prow and swept fins framing the tide lamp.
w = group("Prow")
for s in sides:

    def arch(t):
        return path(
            [
                tip,
                V((0.04 * s, -1.512, 1.888)),
                V((0.117 * s, -1.391, 1.621)),
                V((0.167 * s, -1.113, 1.225)),
            ],
            t,
        )

    line(arch, lambda t: 0.009 + 0.071 * sin(2.41 * t), w, steel, 23, 9)
    line(lambda t: arch(t) + X * 0.049 * s * sin(t * pi), 0.008, w, brass, 23, 6)
    for j in range(3):
        a = arch(0.241 + j * 0.226)
        arc(
            [
                a,
                a + V((0.016 * s, -0.144, -0.052)),
                a + V((0.041 * s, -0.186, 0.031)),
                a + V((0.048 * s, -0.173, 0.136)),
            ],
            lambda t: 0.039 * (1 - 0.977 * t),
            w,
            steel,
            19,
            7,
        )
c = V((0, -1.461, 1.639))
oval(c, X * 0.081, Y * 0.054, Z * 0.116, teal, w, 20, 13)
loop(c + F * 0.039, X * 0.079, Z * 0.113, 0.012, w, gold)
stud(c + F * 0.051, 0.031, w, light)
# The tide runs against the hull. Four curling sheets per side collect
# in a stern breaker, each with raised ridges and a fan of spray.
w = group("Keel")


def keel(t):
    return path(
        [
            V((0, -1.416, 1.14)),
            V((0, -1.123, 0.546)),
            V((0, -0.253, 0.269)),
            V((0, 0.433, 0.342)),
            V((0, 1.11, 0.746)),
        ],
        t,
    )


line(keel, lambda t: 0.062 + 0.167 * sin(t * pi), w, sea, 46, 14)
for s in sides:
    for j in range(4):
        w = group(f"Foam.{s}.{j}")
        y = -1.269 + 0.491 * j

        def flow(t, v):
            a = t * pi * 1.503
            return V(
                (
                    s
                    * (
                        0.091
                        + 0.417 * sin(1.813 * t)
                        + 0.071 * v
                        + 0.035 * sin(v * 17 + 4 * t)
                    ),
                    y + 0.237 * v + 0.469 * t + 0.182 * sin(1.6 * a),
                    0.817
                    - (0.576 + 0.037 * j) * sin(t * pi)
                    + 0.129 * v
                    + 0.056 * cos(v * 9 + t * 7) * sin(t * pi)
                    + 0.079 * j * t,
                )
            )

        grid(
            32, 14, lambda t, v: (flow(t, v), w, (v, t)), sea if j % 2 else teal, s < 0
        )
        for k in range(8):
            v = k / 7
            line(
                lambda t: flow(t, v),
                lambda t: 0.017 + 0.036 * sin(t * pi),
                w,
                sea if k % 3 else teal,
                31,
                7,
            )
            line(
                lambda t: flow(t, v) + X * 0.031 * s,
                0.005,
                w,
                spray if k % 3 == 0 else teal,
                31,
                4,
            )
            p = flow(0.973, v)
            arc(
                [
                    p,
                    p + Z * 0.061,
                    p + Y * 0.093 + Z * 0.091,
                    p + Y * 0.142 + Z * 0.067,
                ],
                lambda t: 0.013 * (1 - 0.943 * t),
                w,
                spray,
                13,
                6,
            )
            stud(
                p + V((rand(-0.031, 0.031), rand(0.108, 0.184), rand(0.074, 0.151))),
                rand(0.004, 0.014),
                w,
                spray,
            )
    w = group("Port" if s < 0 else "Starboard")
    for i in range(7):

        def wake(t):
            return path(
                [
                    V((s * 0.086, -1.053, 0.605)),
                    V((s * (0.313 + 0.023 * i), -0.632, 0.362 + 0.041 * i)),
                    V((s * 0.471, 0.106, 0.489 + 0.024 * i)),
                    V((s * 0.388, 0.726, 0.751)),
                    V((s * 0.143, 1.276, 1.061)),
                ],
                t,
            )

        line(wake, 0.025, w, sea if i % 2 else teal, 31, 7)
        line(lambda t: wake(t) + X * 0.023 * s, 0.0047, w, spray, 31, 4)
    w = group("Stern")
    for j in range(9):

        def curl(t):
            a = t * tau * 0.809
            r = 0.483 - 0.341 * t
            return V(
                (
                    s * (0.061 + 0.017 * j + 0.172 * (1 - t)),
                    1.279 + 0.071 * j / 9 + r * sin(a),
                    1.279 - r * cos(a) + 0.027 * j,
                )
            )

        line(curl, lambda t: 0.059 * (1 - 0.938 * t), w, sea if j % 3 else teal, 32, 9)
        line(lambda t: curl(t) + X * s * 0.044 * (1 - t), 0.005, w, spray, 32, 5)
        for i in range(5):
            t = rand(0.224, 0.784)
            stud(
                curl(t) + V((s * 0.073, rand(-0.037, 0.065), rand(0.047, 0.131))),
                rand(0.004, 0.017),
                w,
                spray,
            )
body = group("Chest")


def bodypoint(t, q):
    z, x, y = profile(
        [
            (0.869, 0.201, 0.171),
            (1.242, 0.197, 0.151),
            (1.507, 0.246, 0.176),
            (1.72, 0.304, 0.202),
            (1.791, 0.202, 0.183),
            (1.902, 0.107, 0.093),
        ],
        t,
    )
    return V((x * sin(q), 0.173 - y * cos(q), z))


grid(27, 39, lambda t, v: (bodypoint(t, v * tau), body, (v, t)), pitch)
for j in range(9):
    for i in range(15):
        a = (i + 0.5 * (j % 2)) * tau / 15
        c = bodypoint(0.199 + j * 0.054, a)
        d = V((sin(a), -cos(a), 0))
        u = Z.cross(d)
        oval(c, u * 0.071, d * 0.024, Z * 0.073, steel if j % 3 else brass, body, 11, 7)
        loop(c + d * 0.024, u * 0.041, Z * 0.047, 0.005, body, brass, 13, 5)
        stud(c + d * 0.029, 0.01, body, gold)
c = V((0, -0.063, 1.567))
oval(c, X * 0.091, Y * 0.063, Z * 0.114, teal, body, 19, 11)
loop(c + F * 0.041, X * 0.093, Z * 0.111, 0.009, body, gold)
for i in range(8):
    a = i * tau / 8
    arc(
        [
            c + F * 0.064,
            c + F * 0.069 + X * 0.057 * sin(a) + Z * 0.063 * cos(a),
            c + F * 0.031 + X * 0.098 * sin(a) + Z * 0.119 * cos(a),
        ],
        0.005,
        body,
        brass,
    )
stud(c + F * 0.069, 0.021, body, light)
# A helmet of forged overlapping fins. Only a vertical slit is lit.
face = group("Head")


def helm(t, q):
    z, x, y, d = profile(
        [
            (-0.08, 0.004, 0.004, -0.186),
            (0.011, 0.122, 0.146, -0.062),
            (0.127, 0.161, 0.197, -0.032),
            (0.217, 0.142, 0.156, 0.024),
            (0.293, 0.062, 0.086, 0.079),
            (0.361, 0.002, 0.003, 0.139),
        ],
        t,
    )
    return head + V((x * sin(q), d - y * cos(q), z))


grid(39, 49, lambda t, v: (helm(t, tau * v), face, (v, t)), steel)
line(lambda t: helm(0.061 + 0.618 * t, 0) + F * 0.007, 0.0053, face, light, 28, 6)
for s in sides:
    for j in range(5):

        def fin(t, v):
            q = (0.047 + j * 0.614 + v * 0.623) * s
            return helm(0.021 + t * (0.814 - 0.173 * v), q) + V(
                (s * 0.029 * t, 0.171 * t**4, 0.101 * t**3 * (1 - v))
            )

        w = group(f"Fin.{s}") if j > 1 else face
        grid(
            21, 9, lambda t, v: (fin(t, v), w, (v, t)), steel if j % 2 else pitch, s < 0
        )
        line(lambda t: fin(t, 0.014), 0.007, w, brass, 21)
        line(lambda v: fin(1, v), 0.005, w, gold, 13)
        for k in range(4):
            stud(fin(0.327 + k * 0.113, 0.166), 0.005, w, gold)
    a, k, h = arms[s]
    for u, v, w in ((a, k, group(f"Arm.{s}")), (k, h, group(f"Forearm.{s}"))):
        line(lambda t: u.lerp(v, t), lambda t: 0.095 - 0.026 * t, w, steel, 21, 12)
        stud(u, 0.099, w, pitch, 16)
        for j in range(6):
            ring(
                u.lerp(v, j * 0.164),
                v - u,
                0.096 - 0.0037 * j,
                w,
                brass if j % 2 else steel,
                0.013,
            )
        for j in range(5):
            p = u.lerp(v, j * 0.162) + s * X * 0.083
            arc(
                [p, p + X * 0.034 * s, p + V((s * 0.042, -0.013, 0.051))],
                lambda t: 0.011 * (1 - 0.97 * t),
                w,
                coral,
                9,
            )
    w = group(f"Hand.{s}")
    oval(h - Z * 0.039, X * 0.049, Y * 0.069, Z * 0.064, pitch, w, 14, 8)
    for j in range(4):
        p = h + Y * (0.029 * j - 0.043)
        arc(
            [
                p,
                p + X * 0.063 * s - Z * 0.053,
                p + X * 0.051 * s - Z * 0.109,
                p + X * 0.022 * s - Z * 0.149,
            ],
            0.014,
            w,
            steel,
            15,
            7,
        )
        stud(p + X * 0.063 * s - Z * 0.053, 0.015, w, gold)
    arc([h, h - X * 0.037 * s - Z * 0.071, h + Y * 0.056 - Z * 0.127], 0.018, w, steel)
    w = group(f"Cape.{s}")
    for j in range(6):

        def tail(t, v):
            return a + V(
                (
                    s * (0.067 * sin(5 * t + v) + 0.073 * v - 0.093 * t),
                    0.126 * j + 0.486 * t,
                    0.079 - 0.746 * t - 0.074 * j + 0.061 * sin(7 * v) * t,
                )
            )

        grid(19, 8, lambda t, v: (tail(t, v), w, (t, v)), gray)
        line(lambda t: tail(t, 0), 0.006, w, brass, 19)
mesh.finish("Ship Without Water")


def pose(name, t, p, key, beat):
    def fleet(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    list_ = fleet(2, 17, 22, 41)
    swing = fleet(16, 31, 32, 46)
    ram = fleet(31, 48, 48, 65)
    trail = fleet(46, 62, 69, 85)
    hit = beat("Hit", 0.018, 0.191, 0.263, 0.631)
    catch = beat("Hit", 0.247, 0.559, 0.74, 0.962)
    hail = beat("Victory", 0.034, 0.217, 0.342, 0.609)
    raise_ = beat("Victory", 0.277, 0.56, 0.741, 0.953)
    sink = beat("Yield", 0.042, 0.527)
    drown = beat("Yield", 0.316, 0.959)
    off = V(
        (
            0.041 * sin(p)
            + 0.127 * walk * sin(p)
            - 0.149 * list_
            + 0.12 * swing
            + 0.113 * trail
            + 0.147 * hit
            - 0.086 * catch
            - 0.131 * hail
            + 0.148 * raise_
            - 0.142 * sink,
            0.017 * cos(p)
            + 0.219 * list_
            + 0.077 * swing
            + 0.097 * trail
            + 0.232 * hit
            - 0.047 * catch
            - 0.043 * hail
            + 0.092 * raise_
            + 0.113 * sink,
            0.156
            + 0.038 * sin(2 * p)
            + 0.076 * walk
            + 0.069 * list_
            + 0.186 * swing
            + 0.098 * trail
            + 0.141 * hit
            + 0.094 * catch
            + 0.043 * hail
            + 0.169 * raise_
            + 0.057 * sink,
        )
    )
    roll = (
        Q(
            Z,
            0.047 * cos(p)
            + 0.139 * walk * cos(p)
            + 0.379 * list_
            - 0.226 * swing
            - 0.276 * trail
            + 0.411 * hit
            - 0.196 * catch
            + 0.303 * hail
            - 0.347 * raise_
            + 0.24 * drown,
        )
        @ Q(
            X,
            0.033 * sin(p)
            + 0.047 * walk
            - 0.093 * list_
            - 0.188 * swing
            + 0.099 * trail
            - 0.163 * hit
            + 0.137 * catch
            - 0.059 * hail
            - 0.199 * raise_
            + 0.094 * sink,
        )
        @ Q(
            Y,
            0.048 * sin(p)
            + 0.091 * walk
            + 0.227 * list_
            - 0.113 * swing
            - 0.171 * trail
            + 0.239 * hit
            - 0.093 * catch
            + 0.158 * hail
            - 0.173 * raise_
            + 0.231 * drown,
        )
    )
    key("Root", roll.slerp(Q(X, 0.124), ram), off.lerp(V((0, -0.625, 0.131)), ram))
    key(
        "Prow",
        Q(
            Y,
            0.032 * sin(2 * p)
            + 0.043 * walk
            + 0.054 * list_
            - 0.04 * swing
            + 0.038 * ram
            + 0.046 * hit
            - 0.061 * hail
            + 0.077 * drown,
        ),
    )
    key(
        "Keel",
        Q(
            X,
            0.029 * cos(p)
            + 0.046 * walk
            + 0.052 * list_
            - 0.064 * swing
            + 0.062 * ram
            - 0.049 * trail
            + 0.074 * hit
            - 0.063 * raise_
            + 0.079 * drown,
        ),
    )
    key(
        "Stern",
        Q(
            Y,
            0.094 * sin(p)
            + 0.196 * walk
            - 0.236 * list_
            + 0.173 * swing
            + 0.379 * ram
            - 0.381 * trail
            - 0.417 * hit
            + 0.251 * hail
            - 0.411 * raise_
            + 0.619 * drown,
        ),
    )
    key(
        "Chest",
        Q(
            Z,
            0.086 * cos(p)
            - 0.116 * walk
            - 0.441 * list_
            + 0.382 * swing
            + 0.04 * ram
            + 0.341 * trail
            - 0.493 * hit
            + 0.287 * catch
            - 0.413 * hail
            + 0.541 * raise_
            - 0.393 * drown,
        )
        @ Q(
            X,
            0.037 * sin(p)
            - 0.096 * walk
            + 0.169 * list_
            - 0.171 * swing
            + 0.207 * ram
            - 0.174 * trail
            - 0.318 * hit
            + 0.267 * catch
            + 0.196 * hail
            - 0.146 * raise_
            + 0.506 * drown,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.162 * sin(p)
            + 0.094 * walk
            + 0.374 * list_
            - 0.244 * swing
            - 0.336 * trail
            + 0.443 * hit
            - 0.54 * catch
            + 0.521 * hail
            - 0.819 * raise_
            + 0.417 * sink,
        )
        @ Q(
            X,
            0.077 * cos(p)
            + 0.151 * walk
            - 0.228 * list_
            - 0.107 * swing
            - 0.149 * ram
            + 0.221 * trail
            + 0.176 * hit
            - 0.163 * catch
            + 0.244 * hail
            - 0.126 * raise_
            + 0.296 * drown,
        ),
    )
    for s in sides:
        phase = p + pi * (s < 0)
        call = hail if s == 1 else raise_
        key(
            f"Fin.{s}",
            Q(
                Y,
                s
                * (
                    0.035 * sin(2 * p)
                    + 0.068 * walk
                    - 0.089 * list_
                    + 0.091 * ram
                    - 0.13 * trail
                    + 0.127 * hit
                    - 0.114 * call
                    + 0.157 * drown
                ),
            ),
        )
        key(
            f"Arm.{s}",
            Q(
                Y,
                -s
                * (
                    0.096 * sin(phase)
                    + 0.071 * walk
                    + 0.156 * list_
                    + 0.31 * swing
                    - 0.077 * ram
                    + 0.163 * trail
                    + 0.397 * hit
                    + 0.845 * call
                    + 0.181 * drown
                ),
            )
            @ Q(
                X,
                0.051 * cos(p)
                + 0.146 * walk * cos(phase)
                - 0.319 * list_
                - 0.629 * swing
                - 0.891 * ram
                - 0.127 * trail
                + 0.165 * hit
                - 0.416 * catch
                - 1.023 * call
                - 0.187 * drown,
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                0.043 * sin(phase)
                - 0.056 * walk
                - 0.619 * list_
                - 0.087 * swing
                + 0.223 * ram
                - 0.331 * trail
                + 0.138 * hit
                - 0.426 * catch
                - 0.361 * call
                - 0.174 * drown,
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                Z,
                0.066 * sin(p)
                + 0.121 * walk
                + 0.343 * list_
                - 0.437 * swing
                + 0.466 * ram
                + 0.319 * trail
                - 0.429 * hit
                + 0.623 * call
                + 0.248 * sink,
            ),
        )
        key(
            f"Cape.{s}",
            Q(
                X,
                0.063 * cos(phase)
                + 0.326 * walk
                + 0.216 * list_
                + 0.197 * swing
                + 0.433 * ram
                - 0.147 * trail
                + 0.241 * hit
                + 0.191 * call
                + 0.373 * drown,
            ),
        )
        key(
            f"Bells.{s}",
            Q(
                X,
                0.149 * sin(phase)
                + 0.264 * walk
                + 0.229 * list_
                - 0.323 * swing
                + 0.641 * ram
                - 0.616 * trail
                - 0.591 * hit
                + 0.397 * call
                - 0.421 * drown,
            ),
        )
        key(
            "Port" if s < 0 else "Starboard",
            Q(
                Z,
                0.071 * sin(phase)
                + 0.166 * walk
                + 0.096 * list_
                - 0.138 * swing
                + 0.19 * ram
                + 0.121 * trail
                + 0.179 * hit
                - 0.139 * call
                + 0.171 * drown,
            ),
        )
        for j in range(4):
            key(
                f"Foam.{s}.{j}",
                Q(
                    X,
                    0.071 * sin(phase * 2 + j)
                    + 0.106 * walk
                    + 0.087 * list_
                    - 0.138 * swing
                    + 0.162 * ram
                    - 0.122 * trail
                    - 0.119 * hit
                    + 0.114 * call
                    + 0.169 * drown,
                ),
                Z
                * (
                    0.051 * sin(p + j)
                    + 0.083 * walk
                    + 0.061 * list_
                    + 0.142 * ram
                    + 0.052 * trail
                    + 0.077 * hit
                    + 0.095 * call
                    + 0.047 * sink
                ),
            )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
