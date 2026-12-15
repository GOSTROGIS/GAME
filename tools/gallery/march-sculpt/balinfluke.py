"""Balin Fluke. Family Passage.
Blender 4.3.2 -- balinfluke.py -- balin_fluke/model.glb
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
rng = random.Random(8193)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Balin Fluke", bpy.data.armatures.new("Toll"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.929))
chest = V((0, 0.004, 1.293))
head = V((0, -0.113, 1.819))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.19 * s, 0.007, 0.953))
    k = V((0.251 * s, -0.063 + 0.028 * s, 0.511))
    h = V((0.304 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.354 * s, 0.021, 1.567))
    k = V((-0.594, -0.233, 1.271)) if s < 0 else V((0.607, -0.17, 1.235))
    h = V((-0.439, -0.574, 1.606)) if s < 0 else V((0.577, -0.487, 1.171))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.148 * F, f"Forearm.{s}")
    p = head + V((0.093 * s, -0.203, 0.147))
    joint(f"Whisker.{s}", p, p + X * 0.083 * s - Z * 0.164, "Head")
    p = V((0.263 * s, -0.12, 1.654))
    joint(f"Lapels.{s}", p, p + X * 0.113 * s - Z * 0.226, "Chest")
joint("Coat", V((0, 0, 1.091)), V((0, 0, 0.517)), "Root")
joint("Scarf", V((-0.039, -0.313, 1.567)), V((-0.069, -0.437, 1.339)), "Chest")
joint("Padlock", V((0, -0.691, 1.171)), V((0, -0.691, 1.066)), "Root")
hold = arms[1][2] + V((-0.031, -0.079, -0.014))
stride = 0.091
for j in range(12):
    p = hold - Z * stride * j
    joint(f"Chain.{j}", p, p - Z * stride, f"Chain.{j-1}" if j else "Hand.1")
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
            n = 256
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
            if label == "Seal hide":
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


skin = mesh.front = surface(
    "Seal hide", (0.177, 0.099, 0.067), 0.022, 0.613, cloth="linen"
)
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Tea", (0.086, 0.027, 0.007), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Ringlet", (0.392, 0.223, 0.102), 0.037, 0.418)
ash = surface("Brown wool", (0.021, 0.013, 0.012))
beard = surface("Highlights", (0.669, 0.461, 0.214), 0.086, 0.531)
gold = surface("Treasury", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Oxblood", (0.173, 0.024, 0.009), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.241, 0.131, 0.061), 0.088, 0.623, cloth="linen")
silk = surface("Tarred wool", (0.011, 0.008, 0.006), 0.092, 0.608, cloth="linen")
blue = surface("Marine", (0.019, 0.079, 0.069), 0.079, 0.663, cloth="linen")
smoke = surface("Hops", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Indigo", (0.017, 0.027, 0.064), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Wedding band", (0.896, 0.572, 0.171), 0.191, 0.349, 0.533)
tusk = surface("Chalk ivory", (0.609, 0.44, 0.257), 0.071, 0.604, cloth="linen")
bark = surface("Tally wood", (0.209, 0.093, 0.028), 0.141, 0.537, cloth="iron")
rope = surface("Rotted rope", (0.199, 0.127, 0.067), 0.126, 0.68, cloth="linen")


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


# Muzzle, rolled neck and brow folds formed in a single surface. The
# front of the muzzle swells on either side of a twisted median groove.
face = group("Head")
body = group("Chest")
hip = group("Root")


def skull(t, a):
    z, x, y, c = profile(
        [
            (-0.293, 0.041, 0.039, 0.097),
            (-0.231, 0.241, 0.241, 0.087),
            (-0.139, 0.337, 0.279, 0.066),
            (-0.059, 0.311, 0.276, 0.051),
            (0.021, 0.304, 0.297, 0.036),
            (0.089, 0.249, 0.264, 0.009),
            (0.145, 0.229, 0.244, 0.009),
            (0.205, 0.218, 0.219, 0.013),
            (0.281, 0.21, 0.194, 0.016),
            (0.349, 0.174, 0.143, 0.019),
            (0.391, 0.076, 0.07, 0.017),
            (0.399, 0.001, 0.001, 0.013),
        ],
        t,
    )
    ripple = (
        0.009 * sin(43 * t + 0.61 * cos(7 * a))
        + 0.004 * sin(64 * t + 0.47 * sin(9 * a))
        + 0.003 * cos(107 * t + 0.38 * cos(13 * a))
    )
    x = (x + ripple * sin(pi * t)) * sin(a)
    g = lambda x, w: exp(-((x / w) ** 2))
    f = (y + ripple * sin(pi * t)) * cos(a) - c
    f += max(0, cos(a)) ** 2 * (
        0.106 * g(z - 0.131, 0.069) * g(abs(x) - 0.061, 0.107)
        + 0.039 * g(z - 0.18, 0.09) * g(x, 0.076)
        - 0.016 * g(x, 0.014) * g(z - 0.131, 0.074)
        - 0.041 * g(z - 0.23, 0.031) * g(abs(x) - 0.121, 0.053)
        + 0.031 * g(z - 0.273, 0.029) * g(abs(x) - 0.096, 0.066)
    )
    return head + V((x, -f, z))


def neck(t):
    return mix("Chest", "Head", ease((t - 0.127) / 0.269))


grid(92, 93, lambda t, v: (skull(t, (v - 0.5) * tau), neck(t), (v, t)), skin)
for j in range(5):
    t = 0.114 + 0.057 * j
    line(
        lambda v: skull(t, v * tau),
        lambda v: 0.003 + 0.002 * cos(v * tau * 8 + j),
        neck(t),
        shade,
        84,
        6,
    )
for j in range(4):
    line(
        lambda q: skull(0.711 + 0.013 * j + 0.009 * cos(17 * q), (q - 0.5) * 1.621),
        lambda q: 0.0021 * sin(pi * q),
        face,
        shade,
        39,
    )
for s in sides:
    a = 0.531 * s
    c = skull(0.673, a) + V((0, -0.049, 0))
    n = V((sin(a), -cos(a), 0))
    u = Z.cross(n) * s

    def lid(t, b):
        x = 0.079 * (t - 0.5)
        return (
            c
            + u * x
            + n * (0.019 * sin(pi * t) + 0.005)
            + Z * (0.006 - 0.016 * t + b * 0.016 * sin(t * pi) ** 0.696)
        )

    def pupil(t, v):
        p = lid(t, 2 * v - 1)
        return p + n * (0.004 * sin(pi * t) * sin(pi * v))

    grid(23, 14, lambda t, v: (pupil(t, v), face, (t, v)), crease, s < 0)
    for b in sides:

        def eye(t, v):
            return lid(t, b).lerp(
                skull(0.673 + b * 0.047 * v, a + s * 0.587 * (t - 0.5)), v
            ) + n * 0.009 * sin(pi * v)

        grid(33, 12, lambda t, v: (eye(t, v), face, (t, v)), skin, s != b)
        line(
            lambda t: lid(t, b),
            lambda t: 0.003 + 0.002 * sin(pi * t),
            face,
            shade,
            26,
            6,
        )
        for i in range(3):
            line(
                lambda t: eye(t, 0.336 + 0.211 * i),
                lambda t: 0.0019 * sin(pi * t),
                face,
                shade,
                25,
                4,
            )
    for r, m in ((0.015, iris), (0.01, black)):
        oval(pupil(0.484, 0.519) + n * 0.0003, u * r, n * 0.0027, Z * r, m, face, 18, 9)
    stud(pupil(0.431 - 0.034 * s, 0.679) + n * 0.0022, 0.0031, face, glint, 9)
    for i in range(7):
        line(
            lambda t: skull(0.631 + 0.014 * i - 0.061 * t, a + s * (0.073 + 0.637 * t)),
            lambda t: 0.0017 * sin(pi * t),
            face,
            shade,
            22,
            4,
        )

    # Adult ivory has concentric wear at the gum. One tusk is fractured.
    def fang(t, q):
        l = 0.311 if s > 0 else 0.114
        r = (0.036 - 0.009 * t) * ((1 - t**2) ** 0.57 if s > 0 else 1)
        z = -l * t + (
            0.017 * t**7 * (sin(q * tau * 3) + 0.41 * cos(q * tau * 11)) if s < 0 else 0
        )
        return head + V(
            (
                s * (0.119 + 0.061 * t**1.7) + r * sin(q * tau),
                -0.276 - 0.059 * t - 0.019 * t * t + r * cos(q * tau),
                0.104 + z,
            )
        )

    grid(27, 39, lambda t, q: (fang(t, q), face, (q, t)), tusk)
    for i in range(5):
        line(lambda q: fang(0.076 + 0.027 * i, q), 0.0024, face, cloth, 32, 4)
    if s < 0:
        grid(
            6,
            39,
            lambda t, q: (
                fang(1, q).lerp(head + V((-0.176, -0.351, -0.007)), t),
                face,
                (q, t),
            ),
            cloth,
        )
    for i in range(8):
        q = rand(0.039, 0.97)
        line(
            lambda t: fang(0.279 + 0.689 * t, q),
            lambda t: 0.00106 * sin(t * pi),
            face,
            cloth,
            14,
            4,
        )
    for i in range(198):
        a = s * rand(0.009, 0.811)
        z = rand(0.461, 0.562)
        p = skull(z, a)
        spread = s * rand(0.031, 0.083)
        length = rand(0.073, 0.136) + 0.011 * abs(a)

        def bristle(t):
            return p + V(
                (
                    spread * (t + 0.137 * sin(t * pi)),
                    -0.076 * sin(1.704 * t) + 0.017 * t * t,
                    -length * t**1.69,
                )
            )

        line(
            bristle,
            lambda t: 0.0034 * (1 - t**2),
            lambda t: mix("Head", f"Whisker.{s}", ease((t - 0.101) / 0.686)),
            rng.choice([silver, beard, ash, cloth]),
            13,
            4,
        )
        if i % 4 == 0:
            stud(p, 0.0039, face, crease)
snout = head + V((0, -0.313, 0.184))
oval(snout, X * 0.076, Y * 0.037, Z * 0.044, shade, face, 28, 17)
for s in sides:
    c = snout + X * 0.024 * s + F * 0.032
    oval(
        c,
        X * 0.009 * s + Z * 0.014,
        Y * 0.006,
        Z * 0.006 - X * s * 0.011,
        black,
        face,
        16,
        9,
    )
    arc(
        [
            c - X * s * 0.009 - Z * 0.017,
            c + X * s * 0.019,
            c + X * s * 0.001 + Z * 0.019,
        ],
        0.0047,
        face,
        skin,
        13,
        5,
    )


def hat(t, q):
    z, r, d = profile(
        [
            (0.301, 0.207, 0.008),
            (0.326, 0.233, 0.013),
            (0.371, 0.221, 0.026),
            (0.421, 0.186, 0.049),
            (0.456, 0.133, 0.066),
            (0.471, 0.098, 0.079),
            (0.484, 0.001, 0.103),
        ],
        t,
    )
    a = tau * q
    r += 0.006 * sin(21 * a + 7 * t) * sin(pi * t)
    return head + V(
        (r * sin(a) + d, d - r * cos(a), z - 0.039 * sin(a) - 0.022 * sin(a) ** 2)
    )


grid(27, 79, lambda t, v: (hat(t, v), face, (v, t)), silk)
for i in range(79):
    line(lambda t: hat(0.331 * t, i / 79), 0.009, face, silk, 9, 6)
for i in range(22):
    line(lambda t: hat(0.317 + 0.631 * t, i / 22), 0.004, face, ash, 14, 5)


def attire(t, a):
    z, x, y = profile(
        [
            (0.347, 0.647, 0.543),
            (0.697, 0.619, 0.479),
            (0.887, 0.564, 0.456),
            (1.062, 0.503, 0.397),
            (1.23, 0.526, 0.417),
            (1.461, 0.484, 0.361),
            (1.61, 0.423, 0.287),
            (1.691, 0.294, 0.241),
        ],
        t,
    )
    r = 0.023 * cos(19 * a + 6 * t) + 0.013 * sin(23 * a + 8 * t)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a),
            z + 0.036 * cos(13 * a) * max(0, 1 - 6 * t),
        )
    )


def wear(t):
    if t < 0.391:
        return mix("Coat", "Root", ease((t - 0.133) / 0.249))
    return mix("Root", "Chest", ease((t - 0.456) / 0.223))


grid(
    44,
    97,
    lambda t, q: (attire(0.14 + 0.86 * t, tau * q), wear(0.14 + 0.86 * t), (q, t)),
    cloth,
)


def redcoat(t, q):
    a = 0.469 + 0.055 * cos(pi * 3 * t)
    a = a + (tau - 2 * a) * q
    return attire(t, a) + V((0.049 * sin(a), -0.051 * cos(a), 0.014))


grid(42, 91, lambda t, q: (redcoat(t, q), wear(t), (q, t)), wool)
for q in (0.004, 0.017, 0.983, 0.996):
    line(lambda t: redcoat(t, q), 0.009, wear, leather, 53, 6)
for t in (0.017, 0.034, 0.949):
    line(lambda q: redcoat(t, q), 0.007, wear(t), leather, 97, 6)
for s in sides:
    for i in range(8):
        stud(
            redcoat(0.084 + 0.106 * i, 0.029 if s < 0 else 0.971),
            0.014,
            wear(0.084 + 0.106 * i),
            gold,
            9,
        )

    def lapel(t, v):
        return V(
            (
                s * (0.259 + 0.231 * v + 0.039 * t + 0.091 * sin(3 * t)),
                0.163 - 0.494 * t + 0.19 * v * t - 0.046 * cos(11 * t + v),
                1.661 + 0.117 * sin(pi * t) - 0.251 * t * t - 0.14 * v * t - 0.064 * v,
            )
        )

    w = lambda t: mix("Chest", f"Lapels.{s}", ease(t))
    grid(25, 13, lambda t, v: (lapel(t, v), w(t), (v, t)), wool)
    line(lambda t: lapel(t, 0.979), 0.011, w, leather, 26, 6)
    line(lambda v: lapel(0.963, v), 0.009, w(1), iron, 13, 6)
    for i in range(11):
        stud(lapel(0.961, i / 11), 0.005, w(1), gold)
for i in range(6):

    def shawl(q):
        a = q * tau
        return V(
            (
                (0.361 + 0.011 * i) * sin(a),
                -(0.366 + 0.016 * i) * cos(a) - 0.031,
                1.752
                - 0.034 * i
                - 0.184 * max(0, cos(a)) ** 4
                + 0.031 * sin(7 * a + 1.71 * i),
            )
        )

    line(shawl, 0.053, body, blue, 71, 11)
    if i % 2 == 0:
        line(
            lambda q: shawl(q)
            + V((0.047 * sin(q * tau), -0.047 * cos(q * tau), 0.014)),
            0.006,
            body,
            rope,
            71,
            5,
        )


def tie(t, v):
    return V(
        (
            -0.181 + 0.216 * v + 0.061 * t,
            -0.461 - 0.041 * t + 0.017 * sin(11 * t + v * 14),
            1.532 - 0.289 * t + 0.029 * sin(11 * v + 3 * t),
        )
    )


w = group("Scarf")
grid(21, 22, lambda t, v: (tie(t, v), w, (v, t)), blue)
for j in range(29):
    c = tie(1, j / 29)
    arc(
        [c, c + Z * -0.017 + F * 0.013, c + Z * rand(-0.058, -0.029) + F * 0.041],
        0.0032,
        w,
        rope,
        7,
        4,
    )


def strap(q):
    a = q * tau
    return V((0.579 * sin(a), -0.469 * cos(a), 1.029 - 0.061 * cos(a)))


line(strap, 0.054, hip, leather, 91, 9)
for i in range(51):
    a = i * tau / 51
    stud(strap(i / 51) + V((0.053 * sin(a), -0.053 * cos(a), 0)), 0.009, hip, iron)


def plank(c, x, y, z, w, m):
    for u, v, d in (
        (X * x, Y * y, Z * z),
        (Y * y, Z * z, X * x),
        (Z * z, X * x, Y * y),
    ):
        for s in sides:
            grid(
                3,
                3,
                lambda t, q: (c + u * (2 * t - 1) + v * (2 * q - 1) + d * s, w, (q, t)),
                m,
                s < 0,
            )


safe = V((0, -0.548, 1.021))
plank(safe, 0.217, 0.128, 0.156, hip, wood)
for i in range(5):
    c = safe + Z * (0.061 * i - 0.127)
    plank(c + F * 0.128, 0.211, 0.008, 0.029, hip, bark)
    for j in range(4):
        x = rand(-0.19, 0.099)
        line(
            lambda t: c
            + F * 0.137
            + X * (x + 0.117 * t)
            + Z * (0.011 * sin(1.21 * j) + 0.003 * cos(7 * t + j)),
            0.0018,
            hip,
            wood,
            13,
            5,
        )
for s in sides:
    c = safe + X * 0.206 * s
    plank(c + F * 0.14, 0.016, 0.014, 0.159, hip, gray)
    for i in range(6):
        stud(c + Z * (0.052 * i - 0.131) + F * 0.154, 0.008, hip, gold)
    for j in range(2):
        plank(
            safe + Z * 0.127 * s + F * (0.121 - 0.234 * j),
            0.221,
            0.021,
            0.017,
            hip,
            iron,
        )
    plank(safe + Z * 0.166 + Y * 0.069 * s, 0.219, 0.054, 0.012, hip, bark)
    plank(safe + Z * 0.166 + X * 0.149 * s, 0.071, 0.024, 0.012, hip, bark)
    for j in range(4):
        stud(
            safe + Z * 0.178 + X * 0.191 * s + Y * (0.073 * j - 0.108), 0.006, hip, gray
        )
    arc(
        [
            c + Z * 0.109,
            V((s * 0.243, -0.479, 1.217)),
            V((s * 0.316, -0.319, 1.473)),
            V((s * 0.314, 0.058, 1.723)),
            V((s * 0.269, 0.314, 1.479)),
            V((s * 0.251, 0.434, 1.109)),
        ],
        0.031,
        lambda t: mix("Root", "Chest", sin(pi * t) ** 2),
        leather,
        43,
        9,
    )
plank(safe + Z * 0.157, 0.076, 0.014, 0.002, hip, black)
plank(safe + F * 0.142 + Z * 0.113, 0.026, 0.016, 0.043, hip, iron)
loop(safe + F * 0.161 + Z * 0.113, Z * 0.036, Y * 0.029, 0.009, hip, gold)
w = group("Padlock")
p = V((0, -0.726, 1.079))
loop(p + Z * 0.021, X * 0.031, Z * 0.046, 0.008, w, gold)
plank(p, 0.048, 0.021, 0.033, w, gold)
oval(p - Z * 0.017, X * 0.047, Y * 0.024, Z * 0.043, gold, w, 22, 9)
stud(p + F * 0.023, 0.009, w, black, 9)
line(lambda t: p + F * 0.024 - Z * 0.026 * t, 0.005, w, black, 7, 6)


def sleeve(a, b, r0, r1, w, m):
    u, v = axes(b - a)

    def at(t, q):
        r = (
            r0 * (1 - t)
            + r1 * t
            + 0.006 * sin(31 * t + q * tau * 2)
            + 0.006 * cos(17 * t - 4 * q * tau)
        )
        return a.lerp(b, t) + r * (u * cos(q * tau) + v * sin(q * tau))

    grid(28, 19, lambda t, q: (at(t, q), w, (q, t)), m)
    oval(a, X * r0, Y * r0, Z * r0, m, w, 18, 11)
    line(lambda q: at(0.946, q), 0.007, w, gray, 25, 6)
    return at


for s in sides:
    a, k, h = legs[s]
    sleeve(a, k, 0.191, 0.163, group(f"Thigh.{s}"), smoke)
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.154, 0.119, w, skin)
    for j in range(5):
        ring(k.lerp(h, 0.319 + 0.127 * j), h - k, 0.137 - 0.006 * j, w, skin, 0.021, 23)
    w = group(f"Foot.{s}")
    ahead = (F + 0.179 * s * X).normalized()
    right = Z.cross(ahead)

    def sole(t, q):
        d, x, z, r = profile(
            [
                (-0.136, 0.001, 0.069, 0.001),
                (-0.109, 0.103, 0.093, 0.091),
                (0.021, 0.132, 0.119, 0.133),
                (0.111, 0.127, 0.074, 0.091),
                (0.223, 0.151, 0.057, 0.063),
                (0.287, 0.159, 0.036, 0.041),
                (0.304, 0.101, 0.037, 0.039),
                (0.306, 0.001, 0.029, 0.001),
            ],
            t,
        )
        return (
            h
            + ahead * d
            + right * x * cos(q * tau)
            + Z * (max(0.00019, z + r * sin(q * tau)) - 0.166)
        )

    grid(27, 32, lambda t, v: (sole(t, v), w, (v, t)), skin)
    for j in range(5):
        p = h + right * 0.067 * (j - 2) - Z * 0.123 + ahead * (0.269 + 0.011 * (j % 2))
        oval(p, right * 0.038, ahead * 0.093, Z * 0.042, skin, w, 18, 12)
        oval(
            p + ahead * 0.071, right * 0.019, ahead * 0.039, Z * 0.017, cloth, w, 13, 7
        )
        for i in range(3):
            arc(
                [
                    p
                    + right * (v - 0.5) * 0.061
                    + Z * (0.022 + 0.019 * sin(v * pi))
                    + ahead * (0.02 * i - 0.017)
                    for v in (0, 0.5, 1)
                ],
                0.0029,
                w,
                shade,
                9,
                4,
            )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    coat = sleeve(a, k, 0.183, 0.131, w, wool)
    for i in range(5):
        line(
            lambda t: coat(0.217 + 0.154 * i + 0.036 * sin(8 * t + i), t),
            0.016,
            w,
            wool,
            26,
            7,
        )
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.121, 0.067, w, skin)
    cuff = sleeve(k, k.lerp(h, 0.813), 0.151, 0.137, w, wool)
    for i in range(3):
        line(
            lambda q: cuff(0.81 + 0.063 * i, q),
            0.014,
            w,
            leather if i == 2 else wool,
            27,
            7,
        )
    for i in range(21):
        stud(cuff(0.91, i / 21), 0.006, w, iron)
    w = group(f"Hand.{s}")
    oval(h, X * 0.096, Y * 0.077, Z * 0.099, skin, w, 22, 13)
    if s < 0:
        for i in range(3):
            c = h + X * (0.052 * i - 0.053) + Z * 0.041
            pts = [
                c,
                c + V((0.013, -0.021, 0.041)),
                c + V((0.026, -0.031, 0.103 - 0.01 * i)),
                c + V((0.057, -0.016, 0.139 - 0.016 * i)),
                c + V((0.076, 0.031, 0.147 - 0.019 * i)),
            ]
            arc(pts, lambda t: 0.031 - 0.009 * t, w, skin, 21, 11)
            stud(pts[-1], 0.022, w, skin, 11)
            oval(pts[-1] + Z * 0.019, X * 0.014, Y * 0.019, Z * 0.005, cloth, w, 12, 6)
            ring(pts[2], pts[3] - pts[1], 0.026, w, shade, 0.002, 16)
            if i == 1:
                d = pts[2] - pts[1]
                for j in range(3):
                    ring(
                        pts[1].lerp(pts[2], 0.406 + 0.083 * j),
                        d,
                        0.03,
                        w,
                        light if j == 1 else rim,
                        0.0057,
                        25,
                    )
        arc(
            [
                h + Z * 0.01,
                h + X * 0.077 + F * 0.011,
                h + X * 0.131 + Y * 0.037 + Z * 0.054,
                h + X * 0.109 + Y * 0.099 + Z * 0.074,
            ],
            lambda t: 0.04 - 0.017 * t,
            w,
            skin,
            16,
            9,
        )
    else:
        for i in range(3):
            c = h + Z * (i - 1) * 0.047
            pts = [
                c + X * 0.047,
                c + X * 0.041 + F * 0.073,
                c + F * 0.13,
                c - X * 0.077 + F * 0.131,
                c - X * 0.096 + F * 0.073,
            ]
            arc(pts, lambda t: 0.031 - 0.011 * t, w, skin, 17, 9)
            stud(pts[-1], 0.02, w, skin, 11)
            oval(pts[3] + F * 0.019, X * 0.019, Y * 0.009, Z * 0.014, cloth, w, 9, 6)
        arc(
            [
                h + Z * 0.011,
                h - X * 0.076 + Z * 0.051,
                h - X * 0.116 + F * 0.059 + Z * 0.053,
                h - X * 0.081 + F * 0.119 + Z * 0.037,
            ],
            0.027,
            w,
            skin,
            15,
            9,
        )
# Alternating links engage over an uninterrupted eleven-joint chain.
for j in range(12):
    w = group(f"Chain.{j}")
    c = hold - Z * stride * (j + 0.5)
    u = X if j % 2 else Y
    loop(c, u * 0.034, Z * 0.066, 0.013, w, iron if j % 3 == 0 else gray, 24, 9)
    for i in range(3):
        t = rand(0, tau)
        stud(c + u * 0.034 * sin(t) + Z * 0.066 * cos(t), 0.014, w, iron)
mesh.finish("Family Passage")


def pose(name, t, p, key, beat):
    def tug(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    weigh = tug(1, 11, 16, 29)
    wind = tug(11, 25, 29, 41)
    retract = tug(23, 34, 36, 45)
    cast = tug(32, 47, 51, 62)
    reach = tug(37, 48, 48, 62)
    pull = tug(48, 61, 67, 81)
    rest = tug(61, 73, 76, 88)
    hit = beat("Hit", 0.016, 0.132, 0.203, 0.469)
    brace = beat("Hit", 0.143, 0.387, 0.637, 0.976)
    show = beat("Victory", 0.013, 0.193, 0.303, 0.487)
    puzzle = beat("Victory", 0.179, 0.441, 0.569, 0.747)
    heart = beat("Victory", 0.484, 0.717, 0.827, 0.981)
    sink = beat("Yield", 0.019, 0.431)
    grief = beat("Yield", 0.338, 0.943)
    off = V(
        (
            0.026 * cos(p)
            - 0.094 * walk * cos(p)
            - 0.084 * weigh
            + 0.167 * wind
            + 0.076 * retract
            - 0.164 * cast
            + 0.181 * pull
            - 0.091 * rest
            - 0.154 * hit
            + 0.136 * brace
            - 0.139 * show
            + 0.126 * puzzle
            - 0.036 * heart
            + 0.191 * sink
            - 0.087 * grief,
            0.019 * sin(p)
            - 0.026 * walk
            - 0.071 * weigh
            - 0.043 * wind
            + 0.118 * retract
            - 0.163 * cast
            + 0.09 * pull
            - 0.081 * rest
            + 0.103 * hit
            - 0.131 * brace
            + 0.081 * show
            - 0.047 * puzzle
            - 0.084 * heart
            + 0.099 * sink
            - 0.141 * grief,
            -0.034
            + 0.017 * cos(p)
            - 0.061 * walk
            - 0.033 * walk * cos(2 * p)
            - 0.099 * weigh
            - 0.051 * wind
            + 0.013 * retract
            - 0.124 * cast
            - 0.074 * pull
            - 0.086 * rest
            - 0.104 * hit
            - 0.168 * brace
            + 0.011 * show
            - 0.082 * puzzle
            - 0.061 * heart
            - 0.157 * sink
            - 0.133 * grief,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.107 * sin(p)
        + 0.193 * walk * cos(p)
        + 0.161 * weigh
        - 0.241 * wind
        - 0.143 * retract
        + 0.259 * cast
        - 0.194 * pull
        + 0.126 * rest
        + 0.213 * hit
        - 0.231 * brace
        + 0.149 * show
        - 0.204 * puzzle
        + 0.191 * heart
        - 0.116 * sink
        + 0.237 * grief
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.176 * F * cos(phase) + 0.147 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.239 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Coat",
        Q(Y, 0.199 * wave)
        @ Q(
            X,
            -0.023
            + 0.074 * cos(p)
            + 0.127 * walk
            - 0.096 * retract
            + 0.169 * cast
            - 0.127 * hit
            + 0.109 * brace
            - 0.096 * show
            + 0.131 * heart
            + 0.146 * grief,
        ),
        Z * (-0.726 * off.z + 0.061 * walk + 0.081 * cast + 0.074 * grief),
    )
    key(
        "Padlock",
        Q(Y, 0.291 * sin(2 * p) + 1.27 * wave)
        @ Q(
            X,
            -0.261
            + 0.127 * sin(p)
            - 0.173 * walk
            - 0.114 * wind
            - 0.249 * cast
            - 0.179 * hit
            - 0.164 * heart
            - 0.271 * grief,
        ),
    )
    bend = Q(
        Z,
        0.061
        + 0.073 * sin(p)
        - 0.153 * walk * cos(p)
        - 0.23 * weigh
        + 0.279 * wind
        + 0.424 * retract
        - 0.636 * cast
        + 0.437 * pull
        - 0.214 * rest
        + 0.421 * hit
        - 0.316 * brace
        - 0.39 * show
        + 0.157 * puzzle
        - 0.169 * heart
        + 0.189 * grief,
    ) @ Q(
        X,
        -0.017
        + 0.041 * cos(p)
        + 0.097 * walk
        + 0.167 * weigh
        + 0.091 * wind
        - 0.134 * retract
        + 0.213 * cast
        - 0.126 * pull
        + 0.176 * rest
        - 0.237 * hit
        + 0.266 * brace
        - 0.133 * show
        + 0.114 * puzzle
        + 0.034 * heart
        + 0.127 * sink
        + 0.259 * grief,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.207
            + 0.196 * cos(p)
            + 0.209 * walk
            - 0.203 * weigh
            + 0.129 * wind
            - 0.214 * retract
            + 0.713 * cast
            + 0.57 * pull
            + 0.34 * rest
            - 0.276 * hit
            + 0.539 * brace
            - 0.143 * show
            - 0.241 * puzzle
            + 0.121 * heart
            + 0.216 * grief,
        )
        @ Q(
            Y,
            -0.163
            + 0.229 * walk
            + 0.719 * wave
            + 0.24 * weigh
            + 0.251 * show
            - 0.187 * puzzle
            + 0.261 * heart,
        )
        @ Q(
            X,
            -0.037
            + 0.077 * sin(p)
            - 0.084 * walk
            + 0.133 * weigh
            + 0.17 * wind
            - 0.127 * retract
            - 0.216 * cast
            + 0.067 * pull
            + 0.187 * rest
            + 0.091 * hit
            + 0.146 * brace
            - 0.191 * show
            + 0.117 * puzzle
            + 0.093 * heart
            + 0.16 * grief,
        ),
    )
    key(
        "Scarf",
        Q(Y, -0.241 + 0.849 * wave)
        @ Q(
            X,
            -0.291
            + 0.084 * cos(p)
            - 0.107 * walk
            - 0.096 * wind
            - 0.167 * cast
            - 0.136 * hit
            - 0.107 * heart
            - 0.113 * grief,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Whisker.{s}",
            Q(
                X,
                0.091 * sin(3 * p + s)
                + 0.279 * wave
                + 0.174 * walk
                + 0.211 * retract
                - 0.139 * cast
                + 0.197 * pull
                + 0.176 * hit
                - 0.116 * brace
                + 0.153 * show
                - 0.131 * heart
                + 0.177 * grief,
            )
            @ Q(Y, s * (0.041 * cos(p) + 0.219 * wave)),
        )
        key(
            f"Lapels.{s}",
            Q(Y, 0.181 * wave - 0.11 * s + 0.063 * cos(2 * p + s))
            @ Q(
                X,
                0.131 * sin(p + s)
                + 0.097 * walk
                + 0.134 * weigh
                - 0.13 * retract
                + 0.184 * cast
                - 0.16 * hit
                + 0.123 * brace
                - 0.153 * show
                + 0.211 * grief,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    0.041 * cos(p)
                    - 0.137 * walk
                    + 0.041 * weigh
                    - 0.227 * wind
                    + 0.136 * retract
                    - 0.241 * cast
                    + 0.089 * pull
                    - 0.069 * rest
                    - 0.147 * hit
                    + 0.079 * brace
                    - 0.099 * show
                    + 0.121 * puzzle
                    + 0.179 * heart
                    - 0.163 * sink
                    + 0.037 * grief,
                    0.097 * walk * cos(p)
                    - 0.106 * weigh
                    + 0.187 * wind
                    - 0.131 * retract
                    + 0.263 * cast
                    - 0.137 * pull
                    + 0.109 * rest
                    + 0.137 * hit
                    - 0.119 * brace
                    - 0.079 * show
                    - 0.123 * puzzle
                    - 0.094 * heart
                    + 0.191 * sink
                    + 0.114 * grief,
                    0.031 * sin(p)
                    - 0.233 * walk
                    + 0.081 * weigh
                    - 0.201 * wind
                    - 0.069 * retract
                    + 0.133 * cast
                    - 0.173 * pull
                    - 0.119 * rest
                    + 0.126 * hit
                    - 0.117 * brace
                    + 0.221 * show
                    + 0.069 * puzzle
                    - 0.144 * heart
                    - 0.214 * sink
                    - 0.223 * grief,
                )
            )
            q = (
                Q(
                    Z,
                    0.163 * sin(p)
                    + 1.08 * weigh
                    - 0.31 * wind
                    + 0.417 * retract
                    - 0.526 * cast
                    + 0.39 * pull
                    + 0.377 * hit
                    + 0.16 * brace
                    - 0.271 * show
                    + 1.117 * puzzle
                    + 0.48 * heart
                    - 0.416 * grief,
                )
                @ Q(
                    X,
                    0.23 * sin(p)
                    + 0.142 * walk
                    - 0.119 * weigh
                    + 0.761 * wind
                    + 0.317 * cast
                    + 0.181 * pull
                    - 0.214 * hit
                    + 0.271 * brace
                    - 0.21 * show
                    + 0.314 * puzzle
                    + 0.781 * heart
                    + 0.426 * sink
                    + 0.784 * grief,
                )
                @ Q(Y, 0.139 + 0.811 * wave + 0.187 * show - 0.361 * puzzle)
            )
        else:
            target = h + V(
                (
                    0.037 * cos(p)
                    + 0.063 * walk
                    + 0.116 * weigh
                    + 0.177 * wind
                    + 0.136 * retract
                    - 0.19 * cast
                    + 0.163 * pull
                    - 0.057 * rest
                    + 0.137 * hit
                    - 0.081 * brace
                    + 0.127 * show
                    + 0.143 * heart
                    + 0.091 * sink
                    + 0.113 * grief,
                    -0.071 * walk * cos(p)
                    + 0.097 * weigh
                    - 0.213 * wind
                    + 0.307 * retract
                    - 0.389 * cast
                    + 0.069 * pull
                    - 0.114 * rest
                    + 0.086 * hit
                    - 0.167 * brace
                    + 0.096 * show
                    - 0.116 * puzzle
                    + 0.084 * heart
                    + 0.073 * sink
                    - 0.093 * grief,
                    0.029 * cos(p)
                    + 0.109 * walk
                    + 0.086 * weigh
                    + 0.371 * wind
                    + 0.643 * retract
                    + 0.113 * cast
                    + 0.296 * pull
                    + 0.046 * rest
                    + 0.161 * hit
                    + 0.089 * brace
                    + 0.081 * show
                    + 0.164 * puzzle
                    + 0.053 * heart
                    - 0.089 * sink
                    - 0.147 * grief,
                )
            )
            q = Q(Y, 0.176 * wave) @ Q(
                X,
                -0.113 * cos(p)
                + 0.137 * walk
                - 0.216 * wind
                - 0.291 * retract
                + 0.371 * cast
                - 0.216 * pull
                + 0.242 * hit
                + 0.191 * brace
                - 0.169 * show
                + 0.179 * grief,
            )
            # The wrist leads. Resolve the links from hand to tip with lag
            # and a floor skid, without changing link pitch or scale.
            impact = V((0, -2.036, 0.927))
            aim = V((-0.267, -0.951, -0.154)).normalized()
            target = target.lerp(
                impact - aim * (11 * stride) - off - q @ (hold - h), reach
            )
            # Ease the draw to full extension without pulling the shoulder
            # from its socket or changing the impact at frame 48.
            shoulder = chest + bend @ (a - chest)
            delta = target - shoulder
            limit = (a - k).length + (h - k).length - 0.001
            slack = 0.033
            if delta.length > limit - slack:
                target = shoulder + delta.normalized() * (
                    limit - slack * exp(-(delta.length - limit + slack) / slack)
                )
            c = target + off + q @ (hold - h)
            prior = q
            for j in range(12):
                u = j / 11
                yaw = (
                    0.247 * sin(2 * p - 1.4 * u)
                    + 0.447 * walk * cos(p - 1.3 * u)
                    - 0.213 * weigh
                    + 0.634 * wind
                    - 1.37 * retract
                    + 0.93 * cast
                    + 0.89 * pull
                    - 0.37 * rest
                    - 0.463 * hit
                    + 0.427 * brace
                    - 0.31 * show
                    + 0.32 * puzzle
                    - 0.21 * heart
                    + 0.841 * sink
                    + 0.539 * grief
                )
                b = (
                    0.073
                    + 0.186 * cos(p - u)
                    + 0.41 * walk
                    + 0.174 * weigh
                    + 0.439 * wind
                    + 0.319 * retract
                    - 0.209 * cast
                    + 0.464 * pull
                    + 0.219 * hit
                    + 0.231 * show
                    + 0.491 * grief
                )
                d = (
                    V((sin(b), -sin(yaw) * cos(b), -cos(yaw) * cos(b)))
                    .lerp(aim, reach)
                    .normalized()
                )
                if c.z + stride * d.z < 0.064:
                    dz = (0.064 - c.z) / stride
                    d = (
                        V((d.x, d.y, 0)).normalized() * sqrt(max(0, 1 - dz * dz))
                        + Z * dz
                    )
                rot = (-Z).rotation_difference(d)
                key(f"Chain.{j}", prior.inverted() @ rot)
                prior = rot
                c += d * stride
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.796 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
