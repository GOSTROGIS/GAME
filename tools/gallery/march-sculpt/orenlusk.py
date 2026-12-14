"""Oren Lusk. Three calendars and his last borrowed year in Hearthmere.
Blender 4.3.2 -- orenlusk.py -- oren_lusk_last_calendarer/model.glb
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
rng = random.Random(77321)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Oren Lusk", bpy.data.armatures.new("A private almanac")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.965))
chest = V((0, 0.004, 1.186))
head = V((0, -0.122, 1.743))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
wheels = []
for s in sides:
    a = V((0.113 * s, 0.012, 0.969))
    k = V((0.167 * s, -0.122 - 0.069 * s, 0.54))
    h = V((0.194 * s, 0.069 - 0.137 * s, 0.146))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.23 * F, f"Shin.{s}")
    a = V((0.221 * s, -0.019, 1.573))
    k = V((0.31 * s, -0.051, 1.27))
    h = V((0.337 * s, -0.174, 0.954))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - Z * 0.13, f"Forearm.{s}")
    joint(
        f"Skirt.{s}", V((0.203 * s, 0.031, 0.981)), V((0.242 * s, 0.011, 0.477)), "Root"
    )
    joint(f"Shawl.{s}", a, a + 0.122 * X * s - 0.274 * Z, "Chest")
    joint(
        f"Train.{s}", V((0.094 * s, 0.136, 1.097)), V((0.127 * s, 0.202, 0.409)), "Root"
    )
joint("Pouch", V((-0.226, -0.041, 1.097)), V((-0.246, -0.169, 0.744)), "Root")
for j in range(3):
    c = V((0, -0.235 - 0.028 * (j == 0), 1.397 - j * 0.331))
    wheels.append(c)
    joint(f"Calendar.{j}", c, c + F * 0.081, "Chest" if not j else "Root")
    joint(f"Month.{j}", c + Y * 0.041, c + Y * 0.041 + Z * 0.127, f"Calendar.{j}")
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
            if label == "Warm ochre":
                d = 0.23 * d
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
    "Warm ochre", (0.314, 0.153, 0.096), rough=0.598, cloth="linen"
)
rose = surface("Cut lip", (0.207, 0.074, 0.046))
shade = surface("Age shadow", (0.151, 0.061, 0.033))
crease = surface("Mouth", (0.064, 0.019, 0.011))
black = surface("Soft ink", (0.013, 0.009, 0.006))
white = surface("Old sclera", (0.413, 0.34, 0.287))
iris = surface("Walnut", (0.12, 0.061, 0.019))
glint = surface("Summer", (0.936, 0.82, 0.624), light=0.44)
beard = surface("Silver beard", (0.268, 0.223, 0.174), 0.043, 0.655)
ash = surface("Side locks", (0.161, 0.132, 0.107))
silver = surface("Gossamer", (0.306, 0.268, 0.232))
gold = surface("Watch brass", (0.406, 0.221, 0.077), 0.787, 0.347)
rim = surface("Nickel", (0.566, 0.384, 0.188), 0.689, 0.287)
felt = surface("Charcoal felt", (0.033, 0.028, 0.024), 0.077, 0.76, cloth="linen")
soot = surface("Boots", (0.061, 0.04, 0.028), 0.087, 0.573, cloth="iron")
leather = surface("Harness", (0.113, 0.066, 0.034), 0.128, 0.609, cloth="iron")
paper = surface("Seed paper", (0.312, 0.243, 0.161), rough=0.732, cloth="linen")
pale = surface("Almanac", (0.539, 0.437, 0.309), rough=0.66, cloth="linen")
dusk = surface("Folded corners", (0.241, 0.18, 0.117), rough=0.744, cloth="linen")
flare = surface("April", (0.917, 0.462, 0.109), 0.36, 0.441, 1.31)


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
        (-0.003, 0.077, 0.083, 0.024),
        (0.052, 0.094, 0.102, 0.009),
        (0.116, 0.107, 0.123, -0.002),
        (0.19, 0.098, 0.116, -0.009),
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
        - 0.012 * g(a, 0.073, 0.022) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.013 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.026 * g(x, 0, 0.014) * g(z, 0.102, 0.049)
        + 0.031 * g(x, 0, 0.017) * g(z, 0.076, 0.013)
        + 0.018 * g(a, 0.016, 0.008) * g(z, 0.068, 0.009)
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
    return skin_at(x, 0.024 + 0.00083 * cos(9 * t) - 0.0071 * (x / 0.039) ** 2, 0.0031)


for j, m in ((1, rose), (-1, rose), (0, crease)):
    line(
        lambda t: mouth(t) + Z * 0.0036 * j,
        lambda t: (0.0018 if j == 0 else 0.0043) * sin(t * pi) ** 0.6,
        face,
        m,
        22,
        8,
    )
# Continuous silver nap follows the vault and recedes around each temple.
# The narrow grooves flow away from the hairline towards the nape.
rng.seed(3164)


def crown(t, a):
    angle = a + 0.229 * t * sin(a)
    root = 0.051 + 0.177 * g(abs(a), 0, 1.364) + 0.002 * sin(14 * a)
    z = root + (0.252 - root) * t
    ridge = (
        0.006
        + 0.005 * sin(t * pi)
        + 0.0014 * sin(63 * a + 11 * t)
        + 0.00084 * cos(143 * a - 22 * t)
    )
    return skull(z, angle) + V(
        (sin(angle) * ridge, -cos(angle) * ridge, 0.005 + 0.0025 * sin(t * pi))
    )


grid(41, 171, lambda t, v: (crown(t, (v - 0.5) * tau), face, (v, t)), beard)
for i in range(239):
    a = (i + rng.random()) / 239 * tau - pi
    drift = rand(0.121, 0.515) * (1 if a > 0 else -1)
    extent = rand(0.41, 0.957)

    def strand(t):
        u = a + drift * t + 0.037 * sin(t * tau)
        return crown(extent * t, u) + V((sin(u), -cos(u), 0.37)) * (
            0.0003 + 0.0027 * sin(pi * t) - 0.0013 * cos(tau * t)
        )

    line(
        strand,
        lambda t: 0.00135 * (0.079 + sin(pi * t) ** 0.66),
        face,
        rng.choice([ash, beard, silver]),
        13,
        4,
    )
for s in sides:
    for i in range(42):
        t = i / 42
        start = crown(0.019, (0.319 + 1.167 * t) * s)
        tip = crown(0.331, (1.188 + 1.036 * t) * s)
        arc(
            [
                start,
                start.lerp(tip, 0.43) + V((s * 0.011, -0.013, 0.017)),
                tip + Z * 0.004,
                tip + Y * 0.026 - Z * 0.019,
            ],
            lambda u: 0.00118 * (0.046 + sin(u * pi) ** 0.66),
            face,
            rng.choice([ash, beard, silver]),
            12,
            4,
        )

    # Upper lip in two gently drooping arcs.
    def whisker(t, v):
        x = 0.001 + 0.048 * t
        return skin_at(
            s * (x + 0.008 * v * t),
            0.048 - 0.013 * t - (0.012 + 0.005 * t) * v,
            0.001 + 0.007 * sin(v * pi) ** 0.5 * sin(t * pi) ** 0.23,
        )

    grid(23, 9, lambda t, v: (whisker(t, v), face, (t, v)), beard, s < 0)
    for j in range(35):
        u = (j + rng.random()) / 36
        line(
            lambda v: whisker(u + 0.035 * sin(v * pi), v) + F * 0.0008,
            lambda v: 0.00093 * sin(pi * v) ** 0.65,
            face,
            rng.choice([beard, ash, silver]),
            8,
            4,
        )


# Short beard under the jaw. A rounded body gives the wisps a base,
# avoiding a row of disconnected spikes along the chin.
def fuzz(t, a):
    u = abs(a) / 1.431
    root = 0.009 + 0.061 * u**3 + 0.002 * sin(13 * a)
    p = skull(root, a)
    q = skull(-0.018 + 0.063 * u * u, a)
    q += V((0.004 * sin(a), -0.004 * cos(a), -0.021 + 0.008 * u))
    r = (
        0.013 * sin(pi * t) ** 0.711
        + 0.0017 * sin(63 * a + 5 * t)
        + 0.0007 * cos(104 * a - 4 * t)
    )
    return p.lerp(q, t) + V((sin(a) * r, -cos(a) * r, -0.003 * t))


grid(26, 126, lambda t, v: (fuzz(t, (v - 0.5) * 2.862), face, (v, t)), beard, True)
for i in range(234):
    a = 2.84 * (i + rng.random()) / 234 - 1.42
    wav = rand(-0.041, 0.041)
    phase = rand(0, tau)

    def strand(t):
        b = a * (1 - 0.118 * t) + wav * sin(t * pi) + 0.018 * sin(t * 8 + phase)
        return fuzz(t, b) + V((sin(b), -cos(b), -0.07)) * (0.001 + 0.001 * sin(pi * t))

    line(
        strand,
        lambda t: 0.0013 * (0.054 + sin(pi * t) ** 0.594),
        face,
        rng.choice([ash, beard, beard, silver]),
        11,
        4,
    )


# A short neck, receding chest and thick linen beneath the three dials.
def sheath(c, rows, w, m, n=26, k=29):
    def fn(t, v):
        z, x, y, d = profile(rows, t)
        a = v * tau
        f = 1 + 0.027 * sin(11 * a + 1.36 * t) + 0.013 * sin(7 * a - 1.936 * t)
        return c + V((x * f * sin(a), d - y * f * cos(a), z))

    grid(n, k, lambda t, v: (fn(t, v), w(t) if callable(w) else w, (v, t)), m)
    return fn


body = group("Chest")
hip = group("Root")
sheath(
    V(),
    [
        (1.503, 0.126, 0.109, -0.037),
        (1.664, 0.074, 0.076, -0.089),
        (1.806, 0.073, 0.072, -0.111),
    ],
    body,
    skin,
)


def coat_weight(t):
    return mix("Root", "Chest", ease((t - 0.337) / 0.28))


coat = sheath(
    V(),
    [
        (0.656, 0.186, 0.148, 0.018),
        (0.715, 0.219, 0.162, 0.014),
        (0.981, 0.197, 0.143, 0.018),
        (1.217, 0.166, 0.144, 0.018),
        (1.462, 0.239, 0.161, -0.024),
        (1.572, 0.214, 0.128, -0.044),
        (1.643, 0.116, 0.089, -0.041),
    ],
    coat_weight,
    felt,
)
for i in range(6):
    c = V((0, -0.069, 1.571 + i * 0.018))

    def throat(t):
        a = t * tau
        r = 0.145 + 0.022 * sin(5 * a + i * 0.45)
        return c + V(
            (r * sin(a), -r * cos(a), -0.066 * cos(a) + 0.041 * sin(a + i * 0.71))
        )

    line(throat, lambda t: 0.034 + 0.006 * sin(t * tau * 5), body, felt, 39, 11)
    line(
        lambda t: throat(t) + V((sin(t * tau), -cos(t * tau), 0.4)) * 0.027,
        0.0041,
        body,
        soot,
        47,
        5,
    )
for j in range(3):
    t = 0.373 + 0.049 * j
    line(
        lambda v: coat(t, v) + V((sin(v * tau), -cos(v * tau), 0)) * 0.014,
        0.025,
        coat_weight(t),
        leather,
        39,
        8,
    )
    studs(
        lambda v: coat(t, v) + V((sin(v * tau), -cos(v * tau), 0)) * 0.036,
        coat_weight(t),
        21,
        0.006,
        gold,
    )


def wrap(a, b, r0, r1, w, m, count):
    u, v = axes(b - a)

    def radius(t):
        return r0 * (1 - t) + r1 * t + 0.009 * cos(count * t * tau)

    def cloth(t, q):
        d = q * tau
        return a.lerp(b, t) + (u * cos(d) + v * sin(d)) * radius(t)

    grid(4 * count + 1, 17, lambda t, q: (cloth(t, q), w, (q, t)), m)
    for j in range(count):
        line(
            lambda q: cloth((j + 0.096 * cos(q * tau + j)) / count, q),
            0.006,
            w,
            m if j else soot,
            19,
            4,
        )
    stud(a, r0, w, m, 16)


for s in sides:
    a, k, h = legs[s]
    wrap(a, k, 0.117, 0.076, group(f"Thigh.{s}"), felt, 6)
    w = group(f"Shin.{s}")
    wrap(k, h, 0.08, 0.056, w, soot, 8)
    line(
        lambda t: k.lerp(h, t)
        + V((sin(13 * t), -cos(13 * t), 0)) * (0.084 - 0.022 * t),
        0.008,
        w,
        leather,
        53,
    )
    w = group(f"Foot.{s}")
    u = (F + 0.168 * s * X).normalized()
    v = Z.cross(u)

    def boot(t, a):
        d, x, z, r = profile(
            [
                (-0.092, 0.0002, 0.089, 0.0001),
                (-0.061, 0.059, 0.084, 0.084),
                (0.012, 0.071, 0.081, 0.087),
                (0.073, 0.06, 0.069, 0.069),
                (0.127, 0.069, 0.053, 0.053),
                (0.197, 0.068, 0.044, 0.053),
                (0.237, 0.041, 0.044, 0.038),
                (0.243, 0.001, 0.041, 0.001),
            ],
            t,
        )
        return (
            h
            + u * d
            + v * x * cos(a * tau)
            + Z * (max(0.00021, z + r * sin(a * tau)) - 0.146)
        )

    grid(26, 21, lambda t, a: (boot(t, a), w, (a, t)), soot)
    for j in range(4):
        t = 0.301 + 0.054 * j
        line(lambda a: boot(t, 0.5 * a), 0.007, w, leather, 17)
    for j in sides:
        line(
            lambda t: boot(0.126 + 0.697 * t, 0.249 - 0.243 * j) + Z * 0.014,
            0.004,
            w,
            dusk,
            20,
            4,
        )
    a, k, h = arms[s]
    wrap(a, k, 0.094, 0.066, group(f"Arm.{s}"), felt, 6)
    fore = group(f"Forearm.{s}")
    wrap(k, h, 0.068, 0.052, fore, felt, 7)
    for j in range(3):
        ring(h.lerp(k, 0.067 + 0.035 * j), k - h, 0.059, fore, leather, 0.008)
    w = group(f"Hand.{s}")
    c = h - Z * 0.056
    oval(c, X * 0.033, Y * 0.053, Z * 0.076, skin, w, 19, 12)
    for j in range(4):
        a = c + Y * (0.023 * j - 0.035)
        length = (0.082, 0.096, 0.089, 0.074)[j]
        b = a - Z * 0.048
        d = b + V((-0.013 * s, 0.003, -length * 0.553))
        e = d + V((-0.023 * s, 0.002, -length * 0.381))
        arc([a, b, d, e], lambda t: 0.014 - 0.005 * t, w, skin, 14, 9)
        for p in (b, d, e):
            stud(p, 0.0097, w, skin, 9)
        oval(e + X * s * 0.007, Z * 0.006, Y * 0.007, X * 0.003, white, w, 9, 6)
        arc(
            [a + X * s * 0.024, c + Z * 0.031 + X * 0.027 * s, h + X * 0.026 * s],
            0.003,
            w,
            skin,
            9,
            5,
        )
    b = c + V((-0.003 * s, -0.046, 0.026))
    e = b + V((-0.031 * s, -0.033, -0.081))
    arc([b, b + F * 0.029 - Z * 0.036, e], lambda t: 0.023 - 0.01 * t, w, skin, 13, 9)
    stud(e, 0.012, w, skin, 12)


# Seed-paper mantle. Gores overlap from the back seam to the open
# front and each broken corner carries a separate fringe of fibres.
def rag(fn, w, m, count=7):
    def weight(t):
        return w(t) if callable(w) else w

    grid(15, 12, lambda t, v: (fn(t, v), weight(t), (v, t)), m, True)
    for v in (0, 1):
        line(lambda t: fn(t, v), 0.0025, w, dusk, 18, 4)
    for j in range(count):
        p = fn(1, (j + 0.193) / count)
        q = p + V((rand(-0.014, 0.014), rand(-0.01, 0.01), -rand(0.009, 0.043)))
        line(
            lambda t: p.lerp(q, t) + X * 0.002 * sin(t * 8),
            lambda t: 0.0021 * (1 - 0.993 * t),
            weight(1),
            pale,
            6,
            4,
        )


def tear(v, j):
    return (
        -0.019 * abs(sin(v * 9 + j))
        - 0.014 * abs(sin(v * 37 + j))
        - 0.04 * max(0, sin(16 * v + j)) ** 9
    )


for s in sides:
    for j in range(8):
        start = 0.778 + j * 0.293
        for k in range(3):
            z0 = (1.564, 1.61, 1.611)[k]
            bottom = (0.345, 0.521, 0.893)[k] + rand(-0.071, 0.063) + 0.129 * (j == 0)

            def flap(t, v):
                a = start + (0.426 * v if s == 1 else 0.426 * (1 - v))
                z = z0 - t * (z0 - bottom) + t**4 * tear(v, j)
                x = (
                    0.244
                    + 0.151 * t
                    + 0.013 * k
                    + 0.022 * sin(6 * v + j)
                    + 0.019 * sin(11 * t + j)
                )
                y = 0.192 + 0.134 * t + 0.019 * k + 0.014 * sin(9 * v + j)
                return V(
                    (
                        s * x * sin(a),
                        0.067 - 0.064 * (1 - t) ** 3 - y * cos(a),
                        z - 0.036 * sin(t * pi),
                    )
                )

            def cloth(t):
                z = z0 - t * (z0 - bottom)
                return mix(
                    "Chest",
                    ("Skirt." if j < 3 else "Train.") + str(s),
                    ease((1.459 - z) / 0.543),
                )

            rag(flap, cloth, (dusk, paper, paper)[k])
    for i in range(3):
        a = arms[s][0]
        for j in range(4):

            def shawl(t, v):
                q = -1.39 + j * 0.779 + (v if s == 1 else 1 - v) * 1.018
                r = 0.143 + 0.009 * i + 0.081 * t
                return a + V(
                    (
                        s * (-0.051 + sin(t * 1.64) * 0.095 + r * cos(q)),
                        r * sin(q),
                        0.088
                        - 0.034 * abs(sin(q))
                        + i * 0.008
                        - 0.062 * t
                        - (0.437 - i * 0.139 + 0.04 * sin(4 * j)) * t * t
                        + t**4 * tear(v, j),
                    )
                )

            rag(
                shawl,
                lambda t: mix("Chest", f"Shawl.{s}", ease(t / 0.764)),
                pale if i == 2 else paper,
            )

    def strap(t):
        return path(
            [
                V((s * 0.147, 0.194, 1.209)),
                V((s * 0.174, 0.131, 1.549)),
                V((s * 0.174, -0.016, 1.664)),
                V((s * 0.179, -0.168, 1.549)),
                V((s * 0.153, -0.211, 1.331)),
                V((s * 0.188, -0.196, 1.142)),
            ],
            t,
        )

    line(strap, 0.027, body, leather, 31, 8)
    studs(lambda t: strap(t) + F * 0.025, body, 17, 0.0053, gold)
# Rolled days, vellum edges and brass buttons at the satchel mouth.
w = group("Pouch")
c = V((-0.243, -0.161, 0.903))
sheath(
    c,
    [
        (-0.231, 0.03, 0.021, 0.027),
        (-0.203, 0.081, 0.054, 0.01),
        (-0.143, 0.097, 0.071, 0),
        (0.029, 0.083, 0.066, 0),
        (0.046, 0.09, 0.072, 0),
    ],
    w,
    leather,
)
loop(c + Z * 0.041, X * 0.09, Y * 0.074, 0.007, w, soot)
for j in range(3):
    p = c + V((-0.053 + j * 0.049, 0.018 - 0.044 * (j == 2), 0.05))
    d = V((-0.31 + 0.217 * j, -0.247, 0.959)).normalized()
    u, v = axes(d)
    end = p + d * (0.133 - 0.033 * j)
    line(lambda t: p.lerp(end, t), 0.029, w, paper, 12, 14)
    line(
        lambda t: end + (0.029 - 0.025 * t) * (u * cos(17 * t) + v * sin(17 * t)),
        0.0025,
        w,
        dusk,
        29,
    )
    ring(end, d, 0.029, w, pale, 0.003)
arc(
    [
        c + V((-0.084, -0.011, 0.014)),
        c + V((0, -0.081, -0.063)),
        c + V((0.084, -0.011, 0.014)),
    ],
    0.011,
    w,
    soot,
)
stud(c + V((0, -0.09, -0.054)), 0.016, w, gold)
# Three village calendars. The centre dial shows rasped oval blanks.
for j, c in enumerate(wheels):
    w = group(f"Calendar.{j}")

    def radial(t):
        return X * cos(t * tau) + Z * sin(t * tau)

    def tangent(t):
        return -X * sin(t * tau) + Z * cos(t * tau)

    def disc(t, v):
        return (
            c
            + radial(v) * (0.156 * min(1, t * 1.18))
            + Y * (0.047 * ease((t - 0.842) / 0.158))
        )

    grid(
        12,
        52,
        lambda t, v: (
            disc(t, v),
            w,
            (0.5 + 0.45 * t * cos(v * tau), 0.5 + 0.45 * t * sin(v * tau)),
        ),
        pale,
        True,
    )
    for rad, gauge, m in (
        (0.157, 0.011, leather),
        (0.151, 0.005, gold),
        (0.094, 0.0027, dusk),
        (0.022, 0.007, gold),
    ):
        loop(c, X * rad, Z * rad, gauge, w, m, 47)
    loop(c + Y * 0.029, X * 0.158, Z * 0.158, 0.013, w, soot, 43)
    for i in range(16):
        a = i / 16
        line(lambda t: c + (0.095 + 0.055 * t) * radial(a), 0.0018, w, soot, 5, 4)
        stud(c + radial(a) * 0.155 + F * 0.009, 0.004, w, rim)
        if j == 1:
            q = a + 0.03125
            p = c + radial(q) * 0.121
            oval(p, radial(q) * 0.024, tangent(q) * 0.017, F * 0.0023, dusk, w, 12, 7)
            for k in range(4):
                d = p + tangent(q) * (-0.009 + 0.0051 * k) + F * 0.0023
                line(
                    lambda t: d
                    + radial(q) * (0.016 - 0.031 * t)
                    + tangent(q) * 0.004 * t,
                    0.00147,
                    w,
                    paper,
                    5,
                    4,
                )
    q = (0.149, 0.233, -0.123)[j]
    line(
        lambda t: c + F * 0.013 + radial(q) * (0.134 * t - 0.019),
        lambda t: 0.008 - 0.006 * t,
        w,
        gold,
        18,
        8,
    )
    stud(c + F * 0.018, 0.019, w, soot, 14)
    stud(c + F * 0.032, 0.011, w, rim, 12)
    w = group(f"Month.{j}")

    def sheet(t, v):
        return (
            c
            + Y * 0.041
            + X * ((t - 0.5) * 0.119)
            + Z * ((v - 0.5) * 0.18 + 0.006 * sin(18 * t + 4 * j) * v**6)
            + F * (0.008 * sin(t * 5 + v * 3))
        )

    grid(14, 17, lambda t, v: (sheet(t, v), w, (t, v)), pale, True)
    for u in (0, 1):
        line(lambda t: sheet(t, u), 0.004, w, flare)
        line(lambda t: sheet(u, t), 0.004, w, flare)
    for k in range(5):
        line(
            lambda t: sheet(0.147 + 0.711 * t, 0.20 + 0.116 * k),
            0.003,
            w,
            leather,
            11,
            4,
        )
    loop(sheet(0.521, 0.693) + F * 0.005, X * 0.016, Z * 0.016, 0.004, w, flare)
mesh.finish("The dates Oren kept")


def pose(name, t, p, key, beat):
    def date(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    walk = float(name == "Move")
    gather = date(3, 23, 32, 47)
    read = date(14, 34, 43, 64)
    cast = date(33, 48, 55, 72)
    turn = date(49, 66, 71, 91)
    shock = beat("Hit", 0.016, 0.22, 0.326, 0.662)
    catch = beat("Hit", 0.324, 0.602, 0.711, 0.94)
    count = beat("Victory", 0.069, 0.297, 0.493, 0.746)
    salute = beat("Victory", 0.347, 0.586, 0.706, 0.942)
    settle = beat("Yield", 0.048, 0.582)
    fold = beat("Yield", 0.324, 0.962)
    off = V(
        (
            0.012 * sin(p)
            - 0.051 * walk * cos(p)
            - 0.054 * gather
            + 0.082 * cast
            - 0.103 * shock
            + 0.066 * salute
            - 0.086 * settle,
            0.009 * cos(p)
            + 0.076 * gather
            - 0.172 * cast
            + 0.053 * turn
            + 0.112 * shock
            - 0.074 * catch
            + 0.06 * count
            + 0.093 * settle,
            -0.026
            - 0.012 * cos(p)
            - 0.074 * walk
            + 0.032 * walk * cos(2 * p)
            - 0.071 * gather
            - 0.098 * cast
            - 0.126 * shock
            - 0.097 * catch
            - 0.078 * count
            + 0.018 * salute
            - 0.157 * settle
            - 0.134 * fold,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        target = h + walk * (
            0.207 * F * cos(phase) + 0.126 * Z * max(0, sin(phase)) ** 2
        )
        top, low, slide = solve(a, k, h, a + off, target, F + X * s * 0.274)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        rise = Z * (
            0.041 * walk
            + 0.054 * cast
            + 0.081 * settle
            + 0.086 * fold
            + 0.034 * shock
            + 0.027 * catch
        )
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.026
                    + 0.018 * sin(phase)
                    + 0.142 * walk
                    + 0.113 * gather
                    + 0.201 * cast
                    + 0.121 * shock
                    + 0.09 * count
                    + 0.228 * settle
                ),
            )
            @ Q(
                X,
                0.026 * cos(phase)
                - 0.244 * walk * cos(phase)
                + 0.126 * gather
                + 0.233 * cast
                - 0.107 * turn
                + 0.136 * shock
                + 0.133 * salute
                - 0.225 * fold,
            ),
            rise,
        )
        key(
            f"Train.{s}",
            Q(
                X,
                0.041 * sin(phase)
                + 0.287 * walk
                - 0.141 * gather
                + 0.291 * cast
                - 0.209 * turn
                + 0.238 * shock
                + 0.198 * salute
                + 0.116 * fold,
            )
            @ Q(Y, -s * (0.023 + 0.124 * cast + 0.145 * count + 0.191 * fold)),
            rise,
        )
    key(
        "Pouch",
        Q(
            X,
            0.071 * cos(p)
            + 0.298 * walk * cos(p)
            - 0.202 * gather
            + 0.167 * cast
            - 0.256 * shock
            + 0.141 * salute
            - 0.236 * fold,
        )
        @ Q(
            Y,
            0.027 * sin(p)
            + 0.152 * walk
            + 0.179 * cast
            + 0.181 * shock
            + 0.286 * settle,
        ),
    )
    bend = Q(
        Z,
        -0.027
        + 0.047 * sin(p)
        + 0.113 * walk * cos(p)
        + 0.291 * gather
        - 0.257 * cast
        - 0.228 * turn
        - 0.371 * shock
        + 0.18 * catch
        + 0.2 * count
        - 0.188 * salute
        + 0.179 * fold,
    ) @ Q(
        X,
        0.041
        + 0.018 * cos(p)
        + 0.087 * walk
        - 0.179 * gather
        + 0.18 * cast
        - 0.268 * shock
        + 0.272 * catch
        + 0.172 * count
        - 0.276 * salute
        + 0.383 * fold,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.053
            + 0.101 * sin(p + 0.47)
            - 0.121 * walk * cos(p)
            - 0.35 * gather
            + 0.249 * cast
            + 0.281 * turn
            + 0.283 * shock
            + 0.191 * count
            - 0.377 * salute
            - 0.223 * settle,
        )
        @ Q(
            X,
            -0.046
            + 0.052 * cos(p)
            - 0.074 * walk
            + 0.34 * read
            - 0.193 * cast
            + 0.116 * turn
            - 0.166 * shock
            + 0.197 * catch
            + 0.289 * count
            - 0.217 * salute
            + 0.339 * fold,
        ),
    )
    for s, (a, k, h) in arms.items():
        lead = s == 1
        open_ = (
            0.091
            + 0.067 * sin(p + s)
            + 0.088 * walk
            + 0.328 * gather
            + (0.519 if lead else 0.214) * cast
            + 0.167 * turn
            + 0.27 * shock
            + 0.14 * count
            + 0.231 * salute
            + 0.094 * fold
        )
        upper = Q(Y, -s * open_) @ Q(
            X,
            0.047
            + 0.054 * cos(p + s)
            + 0.339 * s * walk * cos(p)
            - 0.26 * gather
            - (0.849 if lead else 0.246) * cast
            + 0.206 * turn
            + 0.38 * shock
            - 0.328 * catch
            - 0.281 * count
            - (0.168 if lead else 0.775) * salute
            - 0.126 * fold,
        )
        key(f"Arm.{s}", upper)
        key(
            f"Shawl.{s}",
            Q().slerp(upper, 0.54)
            @ Q(
                X,
                0.069 * cos(2 * p + s)
                + 0.169 * cast
                - 0.126 * turn
                + 0.172 * salute
                + 0.219 * fold,
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                -0.112
                + 0.078 * sin(p + s)
                - 0.178 * walk
                - 0.705 * gather
                - 0.386 * cast
                + 0.213 * shock
                - 0.511 * catch
                - 0.931 * count
                - 0.439 * salute
                - 0.169 * fold,
            )
            @ Q(
                Z,
                -s
                * (
                    0.118
                    + 0.083 * sin(p + s)
                    + 0.491 * read
                    + 0.268 * cast
                    + 0.221 * shock
                    + 0.517 * count
                    - 0.224 * salute
                    + 0.187 * fold
                ),
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                Y,
                s
                * (
                    0.059 * cos(p)
                    + 0.282 * read
                    - 0.231 * cast
                    - 0.195 * shock
                    + 0.22 * count
                    - 0.314 * salute
                    - 0.183 * settle
                ),
            )
            @ Q(
                X,
                0.067 * sin(p + s)
                - 0.256 * read
                + 0.283 * cast
                + 0.199 * shock
                - 0.247 * count
                + 0.173 * salute
                + 0.237 * fold,
            ),
        )
    for j, c in enumerate(wheels):
        # The clock hands have stopped. Each face rocks as one solid unit.
        lean = Q(
            X,
            0.026 * sin(p - j)
            + 0.041 * walk * cos(p + j)
            - 0.076 * gather
            + 0.033 * cast
            + 0.073 * shock
            - 0.123 * count
            + 0.09 * salute
            - 0.119 * fold,
        ) @ Q(
            Y,
            0.015 * cos(p + j)
            + 0.064 * walk
            + 0.084 * read
            + 0.083 * turn
            - 0.119 * shock
            + 0.135 * count
            - 0.082 * fold,
        )
        key(
            f"Calendar.{j}",
            lean,
            F
            * (
                (0.019 + 0.109 * fold + 0.069 * catch + 0.058 * walk + 0.037 * cast)
                * j
                / 2
            ),
        )
        issue = date(19 + 4 * j, 51 - (j != 1) * 2, 51 - (j != 1) * 2, 79 + 4 * j)
        split = 4 * issue * (1 - issue)
        line_ = V(
            (
                (j - 1) * (0.143 + 0.276 * split),
                -2.127 + 0.226 * abs(j - 1),
                1.169 - 0.176 * (j - 1) + 0.221 * split,
            )
        )
        world = (bend if j == 0 else Q()) @ lean
        start = (
            (chest + bend @ (c - chest) if not j else c)
            + off
            + F
            * (
                (0.019 + 0.109 * fold + 0.069 * catch + 0.058 * walk + 0.037 * cast)
                * j
                / 2
            )
            + world @ (Y * 0.041)
        )
        show = (
            Q(Y, issue * (j - 1) * 1.57 + 0.742 * split)
            @ Q(X, 0.973 * split - 0.123 * issue)
            @ Q(Z, 0.87 * split)
        )
        key(
            f"Month.{j}",
            Q().slerp(world.inverted() @ show, issue),
            world.inverted() @ ((line_ - start) * issue),
        )


bake(rig, (121, 50, 96, 24, 110, 93), pose)
