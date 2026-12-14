"""Len Hodges. Sunday.
Blender 4.3.2 -- lenhodges.py -- len_hodges/model.glb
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
rng = random.Random(6051)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Len Hodges", bpy.data.armatures.new("Lowest Pipe")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.041, 1.718))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.131 * s, 0.007, 0.997))
    k = V((0.167 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.202 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.237 * s, 0.009, 1.503))
    k = V((0.433 * s, -0.057, 1.193))
    h = V((0.692, -0.207, 1.197)) if s > 0 else V((-0.503, -0.271, 1.509))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.099 * Z, f"Forearm.{s}")
    joint(
        f"Whiskers.{s}",
        head + X * s * 0.041 + F * 0.089 + Z * 0.036,
        head + X * s * 0.056 + F * 0.196 - Z * 0.173,
        "Head",
    )
    joint(f"Coat.{s}", X * 0.159 * s + Z * 1.099, X * 0.202 * s + Z * 0.613, "Root")
for j in range(5):
    a = V((-0.232 + 0.058 * j, -0.247 - 0.026 * j, 1.002 + 0.017 * j))
    joint(f"Bell.{j}", a, a - Z * 0.097, "Root")
edge = (X + 0.597 * Y).normalized()
front = edge.cross(Z)
door = arms[1][2] - edge * 0.426 + front * 0.009
joint("Hinge", door, door + edge * 0.167, "Hand.1")
knocker = door + edge * 0.216 + front * 0.056 - Z * 0.398
joint("Ring", knocker, knocker - Z * 0.191, "Hinge")
tone = knocker + front * 0.018 - Z * 0.131
joint("Note", tone, tone + F * 0.11, "Hinge")
can = arms[-1][2] + X * 0.147 + F * 0.024
spout = can + V((0.234, -0.079, 0.384))
joint("Oil", spout, spout - Z * 0.067, "Hand.-1")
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
            if label == "Sluice patina":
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
    "Sluice patina", (0.286, 0.146, 0.083), 0.063, 0.586, cloth="linen"
)
shade = surface("Sunspot", (0.107, 0.053, 0.024))
rose = surface("Bark", (0.209, 0.071, 0.043))
crease = surface("Seams", (0.047, 0.019, 0.009))
black = surface("Deep pitch", (0.006, 0.003, 0.002))
enamel = surface("Milk", (0.408, 0.316, 0.21))
white = surface("Sclera", (0.391, 0.319, 0.271))
iris = surface("Mire blue", (0.069, 0.117, 0.093))
glint = surface("Water glints", (0.973, 0.886, 0.751), light=0.432)
hair = surface("Mink", (0.042, 0.021, 0.016), 0.133, 0.601)
silver = surface("Fishbone", (0.156, 0.126, 0.092), 0.114, 0.636)
beard = surface("Lanolin", (0.101, 0.069, 0.041), 0.099, 0.613)
ash = surface("Tallow", (0.059, 0.051, 0.037), 0.093, 0.659)
gold = surface("Leached bronze", (0.227, 0.091, 0.038), 0.677, 0.457, cloth="iron")
rim = surface("New wear", (0.287, 0.193, 0.089), 0.697, 0.372)
soot = surface("Wet boot", (0.038, 0.022, 0.013), 0.317, 0.364, cloth="iron")
wood = surface("Rawhide", (0.094, 0.046, 0.021), 0.103, 0.604)
leather = surface("Thread", (0.147, 0.093, 0.058), 0.091, 0.644)
gray = surface("Twine", (0.184, 0.124, 0.064), 0.093, 0.618)
cloth = surface("Sluice apron", (0.056, 0.053, 0.028), 0.271, 0.481, cloth="iron")
wool = surface("Meadow linen", (0.277, 0.181, 0.112), 0.064, 0.768, cloth="linen")
silk = surface("Hose", (0.111, 0.073, 0.043), 0.114, 0.713)
iron = surface("Scale", (0.084, 0.053, 0.034), 0.687, 0.562, cloth="iron")
pine = surface("Rot", (0.074, 0.048, 0.019), 0.176, 0.61, cloth="linen")
teal = surface("Remnant paint", (0.029, 0.083, 0.062), 0.137, 0.596, cloth="iron")
light = surface("Sunday note", (0.926, 0.473, 0.094), 0.233, 0.379, 0.812)
oil = surface("Lamp oil", (0.459, 0.271, 0.033), 0.297, 0.187, 0.173)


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


# One continuous surface from throat to temples, with a convex chin,
# a narrow high bridge and local hollows under the cheekbones.
face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.042, 0.001, 0.004, 0.081),
        (-0.03, 0.046, 0.051, 0.047),
        (-0.003, 0.091, 0.093, 0.024),
        (0.052, 0.107, 0.113, 0.009),
        (0.116, 0.114, 0.127, -0.002),
        (0.19, 0.113, 0.119, -0.009),
        (0.221, 0.075, 0.095, -0.011),
        (0.244, 0.041, 0.062, -0.007),
        (0.252, 0.001, 0.002, 0),
    ]
    for i in range(len(rows) - 1):
        if z <= rows[i + 1][0]:
            return profile(
                rows,
                (i + (z - rows[i][0]) / (rows[i + 1][0] - rows[i][0]))
                / (len(rows) - 1),
            )[1:]
    return rows[-1][1:]


def soft(x, z):
    a = abs(x)
    return (
        0.019 * g(x, 0, 0.046) * g(z, -0.013, 0.029)
        + 0.013 * g(x, 0, 0.052) * g(z, 0.039, 0.03)
        + 0.009 * g(a, 0.064, 0.023) * g(z, 0.085, 0.018)
        - 0.006 * g(a, 0.073, 0.022) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.021 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.026 * g(x, 0, 0.014) * g(z, 0.102, 0.049)
        + 0.036 * g(x, 0, 0.023) * g(z, 0.076, 0.013)
        + 0.019 * g(a, 0.018, 0.011) * g(z, 0.068, 0.009)
        - 0.005 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
    )


def skull(z, a):
    w, h, d = breadth(z)
    x = w * sin(a)
    return (
        head + X * x + Z * z + F * (d + h * cos(a) + soft(x, z) * max(0, cos(a)) ** 2)
    )


def skin_at(x, z, t=0):
    w, h, d = breadth(z)
    f = sqrt(max(0, 1 - (x / w) ** 2))
    return head + X * x + Z * z + F * (d + h * f + soft(x, z) * f * f + t)


grid(
    92,
    117,
    lambda t, v: (skull(-0.042 + 0.294 * t, (v - 0.5) * tau), face, (v, t)),
    skin,
)
for s in sides:
    c = skin_at(s * 0.016, 0.065, 0.0008)
    oval(c, X * 0.006, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width - 0.0022 * t + 0.0064 * v * width**0.77
        p = skin_at(s * x, z)
        p.y -= 0.0028 + 0.0077 * width * (1 - 0.245 * v * v) + push
        return p

    grid(31, 10, lambda t, v: (lid(t, 2 * v - 1), face, (t, v)), white, s == 1)
    for sign in sides:
        line(
            lambda t: lid(t, sign, 0.00021),
            lambda t: 0.00082 + (0.00142 if sign == 1 else 0.00069) * sin(pi * t),
            face,
            rose if sign < 0 else crease,
            23,
            7,
        )

        def fold(t, v):
            a = lid(t, sign)
            z = a.z - head.z + v * 0.009 * sign
            return a.lerp(skin_at(a.x, z, 0.0002), v) + F * 0.003 * sin(v * pi)

        grid(25, 8, lambda t, v: (fold(t, v), face, (t, v)), skin, s == sign)
        line(
            lambda t: fold(t, 0.719),
            lambda t: 0.00063 * sin(t * pi),
            face,
            shade,
            21,
            4,
        )

    def disc(u, v, r, d):
        t = 0.474 + cos(tau * u) * r * v / 0.046
        y = 0.034 + sin(tau * u) * r * v / 0.0064
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.00674, 0.00063), (black, 0.00381, 0.0011)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.474 - 0.048 * s, 0.449, 0.0017), 0.00112, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.139 - 0.012 * t + 0.005 * sin(t * pi) + s * 0.00047,
            0.0036,
        )

    line(
        brow,
        lambda t: 0.0054 * (1 - 0.748 * t) * (0.36 + 0.64 * ease(t * 9)),
        face,
        ash,
        21,
    )
    for i in range(27):
        t = i / 31
        p = brow(t) + F * 0.0038 + Z * rand(-0.003, 0.003)
        arc(
            [
                p,
                p + X * s * 0.006 + Z * 0.003,
                brow(t + 0.107) + F * 0.0038 + Z * rand(-0.002, 0.004),
            ],
            lambda u: 0.0013 - 0.0012 * u,
            face,
            rng.choice([silver, beard, ash]),
            7,
            4,
        )
    for i in range(3):
        line(
            lambda t: skin_at(
                (0.061 + 0.021 * t) * s,
                0.113 - (i + 0.2) * 0.0043 + (1 - i) * 0.009 * t,
                0.0004,
            ),
            lambda t: 0.00041 * (1 - 0.70 * t),
            face,
            shade,
            12,
            4,
        )
    line(
        lambda t: skin_at((0.022 + 0.024 * t) * s, 0.067 - 0.061 * t, 0.0003),
        lambda t: 0.00068 * sin(pi * t),
        face,
        shade,
        16,
        4,
    )
    e = head + X * 0.103 * s + Z * 0.077
    oval(e, X * 0.021, Y * 0.017, Z * 0.042, skin, face, 21, 13)
    oval(
        e + X * s * 0.006 + F * 0.014,
        X * 0.011,
        Y * 0.004,
        Z * 0.024,
        rose,
        face,
        17,
        9,
    )
    arc(
        [
            e + F * 0.013 + Z * 0.011,
            e + X * 0.006 * s + F * 0.011 + Z * 0.039,
            e + X * 0.016 * s + Z * 0.034,
            e + X * 0.018 * s - Z * 0.002,
            e - Z * 0.034,
        ],
        0.0054,
        face,
        skin,
    )
for i in range(3):
    line(
        lambda t: skin_at(
            0.113 * (t - 0.5),
            0.159 + 0.009 * i + 0.0011 * sin(t * 4 * pi) - 0.001 * sin(t * pi),
            0.00019,
        ),
        lambda t: 0.00041 * sin(pi * t),
        face,
        shade,
        25,
        4,
    )


def mouth(t):
    x = (t - 0.5) * 0.084
    return skin_at(
        x,
        0.024 + 0.00083 * cos(9 * t) - 0.0031 * (x / 0.039) ** 2 + 0.0034 * sin(5 * t),
        0.0031,
    )


for j, m in ((1, rose), (-1, rose), (0, crease)):
    line(
        lambda t: mouth(t) + Z * 0.0036 * j,
        lambda t: (0.0018 if j == 0 else 0.0043) * sin(t * pi) ** 0.6,
        face,
        m,
        22,
        8,
    )
# Chipped, laughing teeth, with the missing lower edge on the right.
line(
    lambda t: mouth(t) + F * 0.004,
    lambda t: 0.0072 * sin(pi * t) ** 0.65,
    face,
    black,
    23,
    8,
)
for j in (1, 2, 4, 5, 6):
    c = mouth(0.106 + 0.11 * j) + Z * 0.002 + F * 0.009
    oval(
        c, X * 0.0037, Y * 0.0021, Z * (0.0042 if j != 5 else 0.002), enamel, face, 8, 5
    )
for i in range(52):
    x = rand(-0.076, 0.076)
    z = rand(0.066, 0.208)
    if abs(z - 0.117) > 0.023:
        stud(skin_at(x, z, 0.0002), rand(0.0004, 0.00154), face, shade, 5)
for s in sides:
    for i in range(27):
        a = s * rand(0.61, 2.69)
        z = rand(0.192, 0.241)
        q = skull(z, a)
        r = skull(rand(0.136, 0.183), a * 0.83 + s * 0.417)
        arc(
            [
                q,
                q + Z * 0.012 + Y * 0.019,
                r + Z * 0.017 + X * s * 0.009,
                r + Y * 0.043 - Z * 0.027,
            ],
            lambda t: 0.00143 * (1 - 0.927 * t),
            face,
            ash if i % 3 else silver,
            12,
            4,
        )
    for j in range(44):
        a = s * (1.216 + 1.913 * j / 44)
        q = skull(0.147 + 0.019 * sin(j), a)
        d = rand(0.126, 0.287)

        def wisp(t):
            return q + V(
                (
                    s * (0.029 * sin(pi * t) + 0.013 * sin(13 * t + j) * t),
                    0.094 * t + 0.014 * sin(13 * t + 0.5 * j),
                    -d * t + 0.013 * sin(9 * t),
                )
            )

        line(
            wisp,
            lambda t: (0.0019 + 0.004 * (j % 5 == 0)) * (1 - t**3),
            face,
            rng.choice((ash, hair, beard, silver)),
            18,
            4,
        )
    w = group(f"Whiskers.{s}")
    for i in range(37):
        u = (i + 0.5) / 37
        q = skin_at(
            s * (0.003 + 0.071 * u), 0.038 + 0.013 * sin(pi * u) - 0.011 * u, 0.001
        )
        arc(
            [
                q,
                q + Z * 0.008 + F * 0.011,
                skin_at(s * (0.041 + 0.029 * u), 0.019 - 0.019 * u, 0.016),
                skin_at(s * (0.051 + 0.031 * u), 0.003, 0.013) - Z * 0.041 * u,
            ],
            lambda t: 0.003 * (1 - 0.937 * t * t),
            lambda t: mix("Head", f"Whiskers.{s}", t * t),
            rng.choice((beard, hair, beard, silver)),
            12,
            5,
        )
    for j in range(6):
        u = (j + 0.5) / 6
        q = skin_at(s * (0.004 + 0.076 * u), -0.002 + 0.039 * u, 0.002)
        d = rand(0.169, 0.268)

        def lock(t):
            return q + V(
                (
                    s * (0.009 * sin(11 * t + u * 7 + j * 3) - u * t * 0.043),
                    -0.083 * t
                    - 0.031 * sin(pi * t)
                    - 0.019 * u * t
                    + 0.016 * t * sin(5 * j),
                    -d * t,
                )
            )

        line(
            lock,
            lambda t: 0.016 * (1 - t**2),
            lambda t: mix("Head", f"Whiskers.{s}", ease(t / 0.27)),
            ash if j % 2 else beard,
            17,
            7,
        )
        for i in range(14):
            a = i * 2.399
            r = rand(0.014, 0.024)
            line(
                lambda t: lock(t)
                + r
                * V((sin(a + 6 * t), cos(a + 6 * t), sin(13 * t + a) * t))
                * (1 - 0.721 * t**3),
                lambda t: 0.0019 * (1 - t**2),
                lambda t: mix("Head", f"Whiskers.{s}", ease(t / 0.27)),
                rng.choice((ash, silver, hair, silver, beard)),
                18,
                4,
            )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.017 - 0.027 * t, 1.491 + 0.268 * t)),
    lambda t: 0.086 - 0.019 * sin(pi * t),
    body,
    skin,
    17,
    19,
)


def torso(t, v):
    z, x, y = profile(
        [
            (0.846, 0.297, 0.217),
            (1.091, 0.244, 0.205),
            (1.304, 0.279, 0.205),
            (1.503, 0.264, 0.171),
            (1.579, 0.172, 0.134),
            (1.621, 0.091, 0.096),
        ],
        t,
    )
    a = tau * v
    r = 0.006 * sin(9 * a - 19 * t) * sin(pi * t)
    return V(((x + r) * sin(a), -(y + r) * cos(a), z + 0.016 * cos(9 * a)))


def frame(t):
    return mix("Root", "Chest", ease((t - 0.211) / 0.193))


grid(22, 46, lambda t, v: (torso(t, v), frame(t), (v, t)), iron)
# Linked rows follow the irregular chest taper around the shoulders.
for j in range(11):
    t = 0.431 + 0.049 * j
    for i in range(39):
        v = (i + 0.5 * (j % 2)) / 39
        c = torso(t, v)
        radial = V((sin(tau * v), -cos(tau * v), 0))
        loop(
            c + 0.011 * radial,
            Z.cross(radial) * (0.019 - 0.007 * j / 11) + radial * 0.006 * (-1) ** j,
            Z * 0.017,
            0.004,
            body,
            gold if (i + 3 * j) % 9 else rim,
            9,
            4,
        )
for s in sides:
    p = V((0.183 * s, -0.163, 1.408))
    arc(
        [
            p - Z * 0.179 + F * 0.047,
            p,
            p + Z * 0.136 + Y * 0.041,
            p + Z * 0.163 + Y * 0.167,
            p + Z * 0.106 + Y * 0.293,
            p - Z * 0.194 + Y * 0.366,
        ],
        0.025,
        body,
        soot,
        28,
        9,
    )
    loop(p + F * 0.032, X * 0.027, Z * 0.036, 0.005, body, rim, 16)


def apron(t, v, s):
    z, x, y = profile(
        [
            (0.514, 0.129, 0.281),
            (0.726, 0.181, 0.277),
            (0.987, 0.236, 0.243),
            (1.117, 0.227, 0.231),
            (1.264, 0.211, 0.229),
            (1.436, 0.184, 0.206),
        ],
        t,
    )
    r = 0.008 * sin(22 * v + 7 * t) + 0.009 * cos(11 * v - 16 * t)
    return V(
        (
            s * x * v,
            -y + 0.066 * v**2 + r,
            z - 0.091 * v * v * (0.4 + t) + 0.019 * sin(29 * v * s) * (1 - t),
        )
    )


for s in sides:

    def hang(t, v):
        if t < 0.5:
            return mix(
                f"Coat.{s}", "Root", 1 - ease(v / 0.54) * (1 - ease((t - 0.12) / 0.38))
            )
        return mix("Root", "Chest", ease((t - 0.56) / 0.22))

    grid(32, 28, lambda t, v: (apron(t, v, s), hang(t, v), (v, t)), cloth, s < 0)
    for j in range(9):
        v = 0.064 + 0.107 * j
        q = apron(0, v, s)
        arc(
            [q, q - Z * 0.023 + X * 0.013, q - Z * rand(0.046, 0.114)],
            lambda t: 0.009 * (1 - t),
            hang(0, v),
            leather if j % 4 == 0 else cloth,
            6,
            5,
        )
    for j in range(4):
        p = V((s * 0.195, -0.129, 1.152 - 0.033 * j))
        arc(
            [
                p,
                p + V((s * 0.058, 0.076, -0.139)),
                p
                + V((s * (0.103 + 0.013 * j), -0.013 + j * 0.038, -0.327 - 0.024 * j)),
            ],
            lambda t: 0.052 * (1 - 0.927 * t**3),
            group(f"Coat.{s}"),
            wood if j % 2 else cloth,
            11,
            7,
        )
for j in range(4):
    line(
        lambda t: V(
            (
                0.242 * sin(t * tau),
                -0.262 * cos(t * tau),
                1.105 + 0.018 * j - 0.064 * sin(t * tau),
            )
        ),
        0.013,
        hip,
        wood if j % 2 else gray,
        34,
        6,
    )
line(
    lambda t: V((-0.243 + 0.288 * t, -0.251 - 0.131 * t, 1.002 + 0.085 * t)),
    0.012,
    hip,
    soot,
    7,
    6,
)
for j in range(5):
    a = V((-0.232 + 0.058 * j, -0.247 - 0.026 * j, 1.002 + 0.017 * j))
    w = group(f"Bell.{j}")
    loop(a, X * 0.011, Z * 0.023, 0.004, w, rim, 11)
    line(
        lambda t: a - Z * (0.019 + 0.066 * t),
        lambda t: 0.011 + 0.016 * t * t,
        w,
        gold,
        9,
        11,
    )
    ring(a - Z * 0.083, Z, 0.027, w, rim, 0.004, 12)
    stud(a - Z * 0.089, 0.009, w, iron)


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
    stud(a, r0, w, m, 16)
    line(lambda q: at(0.946, q), 0.007, w, gray, 25, 6)
    return at


for s in sides:
    a, k, h = legs[s]
    w = group(f"Thigh.{s}")
    pants = sleeve(a, k, 0.123, 0.119, w, silk)
    for j in range(3):
        line(
            lambda v: pants(0.768 + j * 0.101 + 0.038 * sin(tau * v + 2.2 * j), v),
            0.016,
            w,
            wool,
            27,
            7,
        )
    line(lambda t: pants(t, 0.201), 0.0043, w, leather, 27)
    w = group(f"Shin.{s}")
    leg = sleeve(k, h, 0.116, 0.078, w, soot)
    for j in range(4):
        ring(k.lerp(h, 0.083 + 0.046 * j), h - k, 0.117 - 0.003 * j, w, wood, 0.011, 19)
    for j in range(6):
        p = k.lerp(h, 0.391 + 0.086 * j) + F * (0.089 - 0.004 * j)
        for i in sides:
            c = p + i * X * 0.022
            stud(c, 0.007, w, gold)
            arc(
                [c, p + F * 0.007 - Z * 0.018, p - X * i * 0.022 - Z * 0.033],
                0.0038,
                w,
                leather,
                7,
                5,
            )
    w = group(f"Foot.{s}")
    ahead = (F + 0.231 * s * X).normalized()
    right = Z.cross(ahead)

    def boot(t, v):
        d, x, z, r = profile(
            [
                (-0.089, 0.001, 0.061, 0.001),
                (-0.081, 0.063, 0.10, 0.089),
                (0.006, 0.071, 0.111, 0.114),
                (0.089, 0.068, 0.081, 0.071),
                (0.172, 0.073, 0.059, 0.057),
                (0.221, 0.076, 0.051, 0.048),
                (0.264, 0.057, 0.049, 0.046),
                (0.273, 0.001, 0.039, 0.001),
            ],
            t,
        )
        return (
            h
            + ahead * d
            + right * x * cos(v * tau)
            + Z * (max(0.00021, z + r * sin(v * tau)) - 0.166)
        )

    grid(26, 23, lambda t, v: (boot(t, v), w, (v, t)), soot)
    for j in range(2):
        line(lambda v: boot(0.576 + j * 0.031, 0.5 * v), 0.005, w, leather, 16)
    for i in (0, 0.5):
        line(lambda t: boot(0.149 + 0.702 * t, i), 0.0037, w, wood, 23)

    def sole(v):
        return (
            h
            + ahead * (0.091 + 0.179 * cos(v * tau))
            + right * 0.082 * sin(v * tau)
            - Z * 0.159
        )

    grid(5, 31, lambda t, v: (sole(v) + Z * 0.022 * t, w, (v, t)), wood)
    oval(
        h + ahead * 0.091 - Z * 0.15,
        ahead * 0.179,
        right * 0.082,
        Z * 0.015,
        soot,
        w,
        29,
        8,
    )
    w = group(f"Shin.{s}")
    for i in range(9):
        p = k.lerp(h, 0.221 + 0.077 * i)
        line(
            lambda t: p
            + V(
                (
                    cos(tau * t) * (0.114 - i * 0.004),
                    sin(tau * t) * (0.114 - i * 0.004),
                    0.026 * sin(i + tau * t * 2),
                )
            ),
            0.014,
            w,
            soot,
            19,
            6,
        )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.096, 0.102, w, wool)
    for i in range(6):
        ring(a.lerp(k, i * 0.103), k - a, 0.103 - i * 0.002, w, iron, 0.015, 14)
        u, v = axes(k - a)
        for j in range(13):
            angle = (j + 0.5 * (i % 2)) * tau / 13
            d = u * cos(angle) + v * sin(angle)
            loop(
                a.lerp(k, i * 0.103) + d * (0.116 - i * 0.002),
                (k - a).normalized() * 0.019,
                d.cross((k - a).normalized()) * 0.022,
                0.005,
                w,
                gold,
                8,
                4,
            )
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.11, 0.049, w, wool)
    for i in range(4):
        ring(k.lerp(h, 0.159 * i), h - k, 0.113 - 0.012 * i, w, wool, 0.014, 16)
    for i in range(4):
        ring(
            k.lerp(h, 0.74 + 0.056 * i),
            h - k,
            0.076 - 0.004 * i,
            w,
            rim if i in (0, 3) else gold,
            0.012,
            16,
        )
    w = group(f"Hand.{s}")
    oval(h, X * 0.052, Y * 0.042, Z * 0.072, skin, w, 14, 9)
    for j in range(4):
        c = h + Z * (0.029 * j - 0.046)
        arc(
            [
                c + X * s * 0.017,
                c + X * s * 0.037 + F * 0.041,
                c + F * 0.077 - X * s * 0.013,
                c + F * 0.071 - X * s * 0.061,
            ],
            lambda t: 0.016 - 0.005 * t,
            w,
            skin,
            13,
            7,
        )
        oval(
            c + F * 0.083 - X * s * 0.051,
            X * 0.011,
            Y * 0.003,
            Z * 0.008,
            gray,
            w,
            8,
            4,
        )
    arc(
        [
            h - X * s * 0.013 - Z * 0.052,
            h - X * s * 0.043,
            h - X * s * 0.053 + Z * 0.052 + F * 0.021,
            h + Z * 0.061 + F * 0.054 - X * s * 0.011,
        ],
        lambda t: 0.022 - 0.011 * t,
        w,
        skin,
        11,
        7,
    )
w = group("Hand.-1")
arc(
    [
        can - Z * 0.111,
        can - X * 0.121 - Z * 0.151,
        arms[-1][2] + F * 0.037,
        can - X * 0.108 + Z * 0.064,
        can + Z * 0.054,
    ],
    0.014,
    w,
    gold,
    18,
    8,
)
line(
    lambda t: can + Z * (-0.237 + 0.279 * t),
    lambda t: 0.094 - 0.024 * t,
    w,
    gold,
    13,
    21,
)
oval(can - Z * 0.235, X * 0.094, Y * 0.094, Z * 0.008, iron, w, 19, 7)
for t in (0.011, 0.792, 0.987):
    ring(can + Z * (-0.237 + 0.279 * t), Z, 0.094 - 0.024 * t, w, iron, 0.007, 21)
line(
    lambda t: can + Z * (0.031 + 0.057 * t), lambda t: 0.076 - 0.049 * t, w, gold, 6, 21
)
line(lambda t: can + Z * (0.081 + 0.061 * t), 0.013, w, iron, 5, 9)
oval(can + Z * 0.139, X * 0.04, Y * 0.04, Z * 0.011, rim, w, 13, 6)


def pipe(t):
    return path(
        [
            can + X * 0.041 + Z * 0.061,
            can + X * 0.067 + Z * 0.187,
            can + X * 0.111 + Z * 0.337,
            can + X * 0.217 + Z * 0.408,
            spout,
        ],
        t,
    )


line(pipe, lambda t: 0.027 - 0.022 * t, w, gold, 26, 10)
for t in (0.032, 0.079, 0.861):
    ring(pipe(t), pipe(t + 0.01) - pipe(t), 0.029 - 0.022 * t, w, rim, 0.003, 11)
w = group("Oil")
oval(spout - Z * 0.012, X * 0.007, Y * 0.007, Z * 0.015, oil, w, 11, 6)
w = group("Hinge")


def board(x, z, d=0):
    return door + edge * x + Z * z + front * d


# The inset strips on both faces are separate from the hinge leaves.
for j in range(5):
    bottom = -1.113 + 0.018 * sin(2.8 * j)
    top = 0.378 + 0.031 * cos(0.89 * j)

    def plank(t, v):
        a = tau * v
        return board(
            0.047
            + 0.087 * j
            + 0.042 * max(0.00001, abs(cos(a))) ** 0.182 * (1 if cos(a) > 0 else -1),
            bottom + (top - bottom) * t + 0.007 * cos(7 * a + 1.9 * j),
            0.029 * abs(sin(a)) ** 0.18 * (1 if sin(a) > 0 else -1),
        )

    grid(14, 19, lambda t, v: (plank(t, v), w, (v, t)), pine, True)
    for f in (0, 1):
        grid(
            2,
            19,
            lambda t, v: (
                plank(f, v).lerp(
                    board(0.047 + 0.087 * j, bottom if f == 0 else top), t
                ),
                w,
                (v, t),
            ),
            pine,
            f == 1,
        )
    for i in range(19):
        u = (i + 0.5) / 19
        a = rand(0.027, 0.236)
        b = rand(0.803, 0.989)
        for sign in sides:

            def flake(t):
                return board(
                    0.047 + 0.087 * j + 0.079 * (u - 0.5) + 0.0017 * sin(14 * t + j),
                    bottom + (top - bottom) * (a + (b - a) * t),
                    0.0295 * sign,
                )

            line(
                flake,
                lambda t: 0.0048 * min(1, sin(t * pi) * 4),
                w,
                rng.choice([teal, teal, teal, pine, wood]),
                9,
                4,
            )
for z in (0.139, -0.649):
    line(
        lambda t: board(0.021 + 0.402 * t, z, 0.041),
        lambda t: 0.026 - 0.019 * t,
        w,
        iron,
        9,
        8,
    )
    for j in range(5):
        stud(board(0.064 + 0.074 * j, z, 0.067 - 0.004 * j), 0.008, w, gold)
    line(lambda t: board(0.011, z + (t - 0.5) * 0.189, 0.04), 0.018, w, iron, 3, 9)
    for s in sides:
        arc(
            [
                board(0.051, z, 0.042),
                board(0.047, z + 0.056 * s, 0.047),
                board(0.093, z + 0.093 * s, 0.042),
                board(0.127, z + 0.064 * s, 0.042),
                board(0.094, z + 0.049 * s, 0.042),
            ],
            0.014,
            w,
            iron,
            13,
            7,
        )
        stud(board(0.053, z + 0.056 * s, 0.061), 0.009, w, rim)
for z in (0.118, -0.619):
    line(lambda t: board(0.027 + 0.381 * t, z, -0.034), 0.024, w, iron, 4, 8)
    for j in range(5):
        stud(board(0.052 + 0.082 * j, z, -0.059), 0.007, w, gold)
oval(knocker, edge * 0.041, -front * 0.017, Z * 0.069, iron, w, 13, 7)
stud(knocker + front * 0.03, 0.023, w, gold)
loop(
    knocker + front * 0.024 - Z * 0.076,
    edge * 0.067,
    Z * 0.079,
    0.013,
    group("Ring"),
    iron,
    22,
    7,
)
w = group("Note")
loop(tone, edge * 0.031, Z * 0.036, 0.006, w, light, 19, 6)
for i in range(7):
    a = i * tau / 7
    line(
        lambda t: tone + (edge * cos(a) + Z * sin(a)) * (0.039 + t * 0.043),
        lambda t: 0.005 * (1 - t),
        w,
        light,
        5,
        5,
    )
mesh.finish("Sunday")


def pose(name, t, p, key, beat):
    def toll(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    tip = toll(1, 13, 19, 37)
    listen = toll(12, 23, 31, 44)
    open_ = toll(21, 36, 38, 47)
    shut = toll(36, 46, 53, 66)
    peal = toll(39, 48, 48, 64)
    still = toll(52, 64, 69, 86)
    hit = beat("Hit", 0.012, 0.138, 0.259, 0.604)
    shrug = beat("Hit", 0.243, 0.477, 0.721, 0.98)
    toast = beat("Victory", 0.032, 0.221, 0.327, 0.51)
    laugh = beat("Victory", 0.231, 0.463, 0.537, 0.729)
    echo = beat("Victory", 0.44, 0.731, 0.839, 0.98)
    slump = beat("Yield", 0.019, 0.456)
    kneel = beat("Yield", 0.327, 0.961)
    off = V(
        (
            0.021 * sin(p)
            + 0.049 * walk * cos(p)
            - 0.069 * tip
            + 0.08 * listen
            + 0.117 * open_
            - 0.096 * shut
            + 0.072 * still
            + 0.119 * hit
            - 0.039 * shrug
            - 0.089 * toast
            + 0.077 * laugh
            - 0.028 * echo
            + 0.134 * slump,
            0.01 * cos(p)
            + 0.038 * tip
            + 0.049 * open_
            - 0.086 * shut
            + 0.049 * still
            + 0.124 * hit
            - 0.076 * shrug
            - 0.058 * toast
            + 0.054 * laugh
            - 0.062 * echo
            + 0.053 * kneel,
            -0.029
            - 0.013 * sin(p)
            - 0.076 * walk
            - 0.045 * walk * cos(2 * p)
            - 0.058 * tip
            - 0.047 * listen
            - 0.073 * open_
            - 0.108 * shut
            - 0.052 * still
            - 0.119 * hit
            - 0.061 * shrug
            - 0.033 * toast
            - 0.077 * laugh
            - 0.053 * echo
            - 0.171 * slump
            - 0.131 * kneel,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.211 * F * cos(phase) + 0.146 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.231 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Coat.{s}",
            Q(
                X,
                0.024 * sin(phase)
                - 0.21 * walk
                - 0.214 * walk * cos(phase)
                - 0.124 * tip
                + 0.034 * open_
                - 0.126 * shut
                - 0.097 * hit
                - 0.128 * shrug
                - 0.214 * slump
                - 0.137 * kneel,
            )
            @ Q(
                Y,
                -s
                * (
                    0.036
                    + 0.026 * cos(phase)
                    + 0.104 * walk
                    + 0.132 * open_
                    + 0.127 * shut
                    + 0.115 * hit
                    + 0.154 * echo
                    + 0.195 * slump
                ),
            ),
        )
    for j in range(5):
        key(
            f"Bell.{j}",
            Q(
                X,
                0.113 * sin(2 * p + j * 0.8)
                + 0.28 * walk * cos(2 * p + j * 0.72)
                - 0.239 * tip
                + 0.096 * listen
                - 0.314 * open_
                + 0.178 * shut
                - 0.143 * still
                + 0.261 * hit
                - 0.271 * shrug
                - 0.153 * toast
                + 0.179 * laugh
                - 0.097 * echo
                - 0.327 * kneel,
            )
            @ Q(
                Y,
                0.083 * sin(p + j * 0.61)
                + 0.291 * walk * cos(p)
                - 0.207 * open_
                + 0.311 * shut
                + 0.193 * hit
                - 0.219 * echo
                + 0.25 * kneel,
            ),
        )
    bend = Q(
        Z,
        0.074 * sin(p)
        - 0.109 * walk * cos(p)
        + 0.137 * tip
        - 0.213 * listen
        + 0.324 * open_
        - 0.291 * shut
        + 0.213 * still
        - 0.319 * hit
        + 0.224 * shrug
        + 0.191 * toast
        - 0.194 * laugh
        + 0.242 * echo
        + 0.217 * kneel,
    ) @ Q(
        X,
        0.026
        + 0.021 * cos(p)
        + 0.102 * walk
        + 0.113 * tip
        + 0.186 * listen
        - 0.144 * open_
        + 0.216 * shut
        - 0.108 * still
        - 0.311 * hit
        + 0.236 * shrug
        - 0.191 * toast
        + 0.101 * laugh
        - 0.176 * echo
        + 0.418 * kneel,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.111 * sin(p)
            + 0.146 * walk * cos(p)
            - 0.186 * tip
            + 0.513 * listen
            - 0.256 * open_
            + 0.273 * shut
            - 0.196 * still
            + 0.352 * hit
            - 0.29 * shrug
            - 0.254 * toast
            + 0.274 * laugh
            - 0.148 * echo
            - 0.352 * kneel,
        )
        @ Q(
            X,
            -0.067
            + 0.044 * sin(p)
            - 0.097 * walk
            + 0.153 * tip
            - 0.041 * listen
            - 0.121 * open_
            + 0.037 * shut
            + 0.132 * still
            + 0.201 * hit
            + 0.131 * shrug
            - 0.211 * toast
            + 0.133 * laugh
            - 0.184 * echo
            + 0.227 * kneel,
        )
        @ Q(
            Y,
            -0.119
            + 0.073 * sin(p)
            + 0.089 * tip
            + 0.231 * listen
            - 0.154 * shut
            + 0.134 * hit
            - 0.147 * laugh
            + 0.121 * kneel,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Whiskers.{s}",
            Q(
                X,
                0.064 * cos(p + 0.39 * s)
                + 0.179 * walk * cos(p)
                - 0.106 * tip
                - 0.151 * listen
                + 0.171 * open_
                - 0.253 * shut
                + 0.207 * hit
                - 0.152 * shrug
                + 0.233 * toast
                - 0.143 * laugh
                + 0.16 * echo
                - 0.339 * kneel,
            )
            @ Q(
                Y,
                0.047 * sin(p + s)
                + 0.114 * walk
                + 0.163 * open_
                - 0.196 * shut
                + 0.107 * hit
                - 0.147 * echo
                + 0.106 * kneel,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    0.026 * sin(p)
                    + 0.041 * walk
                    + 0.071 * tip
                    - 0.049 * listen
                    - 0.041 * open_
                    + 0.087 * shut
                    - 0.067 * hit
                    + 0.128 * shrug
                    + 0.134 * toast
                    - 0.042 * laugh
                    + 0.103 * echo
                    + 0.074 * kneel,
                    0.133 * walk * cos(p)
                    - 0.174 * tip
                    - 0.103 * listen
                    + 0.118 * open_
                    - 0.18 * shut
                    + 0.043 * still
                    + 0.093 * hit
                    - 0.149 * shrug
                    - 0.183 * toast
                    + 0.037 * laugh
                    - 0.134 * echo
                    - 0.214 * kneel,
                    0.028 * cos(p)
                    + 0.094 * walk
                    - 0.111 * tip
                    + 0.041 * listen
                    + 0.164 * open_
                    - 0.173 * shut
                    + 0.07 * still
                    + 0.072 * hit
                    - 0.104 * shrug
                    + 0.196 * toast
                    - 0.119 * laugh
                    + 0.194 * echo
                    - 0.291 * kneel,
                )
            )
            q = Q(
                Z,
                -0.116
                + 0.066 * cos(p)
                - 0.131 * walk
                - 0.287 * tip
                - 0.176 * listen
                + 0.073 * open_
                - 0.322 * shut
                + 0.119 * hit
                - 0.143 * shrug
                - 0.208 * toast
                + 0.177 * laugh
                - 0.312 * echo
                - 0.348 * slump,
            ) @ Q(
                Y,
                0.054 * sin(p)
                + 0.231 * walk
                + 0.687 * tip
                + 0.173 * listen
                - 0.231 * open_
                + 0.662 * shut
                - 0.126 * still
                + 0.282 * hit
                - 0.196 * shrug
                - 0.184 * toast
                + 0.416 * laugh
                - 0.079 * echo
                + 0.997 * kneel,
            )
            key(
                "Oil",
                Q(
                    Z,
                    0.241 * sin(p)
                    + 0.473 * walk
                    + 0.38 * tip
                    - 0.391 * open_
                    + 0.818 * shut
                    - 0.32 * hit
                    + 0.431 * toast
                    - 0.19 * laugh
                    + 0.661 * kneel,
                ),
                q.inverted()
                @ (-Z)
                * (
                    0.003 * sin(p)
                    + 0.009 * walk
                    + 0.118 * tip
                    + 0.244 * shut
                    + 0.048 * hit
                    + 0.097 * laugh
                    + 0.038 * kneel
                ),
            )
        else:
            target = (
                h
                + V(
                    (
                        0.013 * cos(p)
                        - 0.064 * walk
                        - 0.023 * listen
                        - 0.021 * open_
                        - 0.196 * shut
                        - 0.046 * still
                        - 0.187 * hit
                        - 0.081 * shrug
                        - 0.078 * toast
                        - 0.13 * laugh
                        - 0.051 * echo
                        - 0.143 * kneel,
                        0.122 * walk * cos(p)
                        - 0.096 * tip
                        - 0.163 * listen
                        + 0.132 * open_
                        - 0.187 * shut
                        - 0.06 * still
                        - 0.017 * hit
                        - 0.148 * shrug
                        - 0.066 * toast
                        - 0.112 * laugh
                        + 0.074 * echo
                        - 0.212 * kneel,
                        0.004 * sin(p)
                        + 0.083 * walk
                        + 0.043 * listen
                        + 0.072 * open_
                        + 0.017 * shut
                        + 0.09 * hit
                        + 0.053 * toast
                        + 0.086 * echo
                        + 0.008 * kneel,
                    )
                )
                - off
            )
            q = Q(
                X,
                0.028 * sin(p)
                + 0.112 * walk
                - 0.067 * tip
                + 0.107 * open_
                - 0.156 * shut
                + 0.113 * hit
                - 0.148 * shrug
                + 0.097 * laugh
                - 0.061 * echo
                + 0.044 * kneel,
            )
            swing = Q(
                Z,
                0.047 * cos(p)
                + 0.126 * walk * sin(p)
                - 0.118 * tip
                + 0.294 * listen
                + 0.701 * open_
                - 0.387 * shut
                + 0.191 * still
                + 0.611 * hit
                - 0.227 * shrug
                + 0.164 * toast
                - 0.167 * laugh
                + 0.286 * echo
                + 0.339 * kneel,
            )
            key("Hinge", swing, (swing @ (door - h)) - (door - h))
            key(
                "Ring",
                Q(
                    edge,
                    -0.086
                    - 0.063 * sin(p)
                    - 0.371 * walk
                    - 0.194 * tip
                    - 0.396 * listen
                    - 0.644 * open_
                    - 0.181 * shut
                    - 0.417 * still
                    - 0.694 * hit
                    - 0.168 * shrug
                    - 0.296 * toast
                    - 0.619 * laugh
                    - 0.145 * echo
                    - 0.131 * kneel,
                ),
            )
            key(
                "Note",
                Q(
                    Y,
                    0.184 * sin(p)
                    + 0.677 * walk
                    + 0.489 * tip
                    - 0.354 * listen
                    + 0.59 * open_
                    + 1.864 * peal
                    - 0.497 * hit
                    + 0.486 * shrug
                    + 0.331 * toast
                    - 0.581 * laugh
                    + 0.317 * echo
                    - 0.278 * kneel,
                ),
                (
                    (q @ swing).inverted() @ (V((0, -2.167, 1.153)) - target - off)
                    - (tone - h)
                )
                * peal,
            )
        top, lo, slide = solve(
            a, k, h, chest + bend @ (a - chest), target, -Z + 0.57 * X * s
        )
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
