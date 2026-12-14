"""Polly Ven. The Note Above.
Blender 4.3.2 -- polly.py -- polly_ven/model.glb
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
rng = random.Random(5921)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Polly Ven", bpy.data.armatures.new("North without needle")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.041, 1.673))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.109 * s, 0.007, 0.997))
    k = V((0.167 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.202 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.202 * s, 0.009, 1.518))
    k = V((0.361 * s, -0.069, 1.224))
    h = V((0.299, -0.339, 1.188)) if s > 0 else V((-0.511, -0.241, 1.497))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.099 * Z, f"Forearm.{s}")
    joint(
        f"Curl.{s}",
        head + X * s * 0.106 + Z * 0.116,
        head + X * s * 0.13 - Z * 0.065,
        "Head",
    )
    joint(f"Coat.{s}", X * 0.156 * s + Z * 1.102, X * 0.287 * s + Z * 0.421, "Root")
joint("Jaw", head + Z * 0.075, head + F * 0.106 - Z * 0.012, "Head")
joint("Sash", X * 0.184 + Z * 1.171, X * 0.247 + Z * 0.619, "Root")
joint("Tip", X * 0.537 + Z * 0.941, X * 0.891 + Z * 0.753, "Sash")
joint("Stream", X * 0.176 + Z * 1.061, X * 0.492 + Z * 0.662, "Root")
joint("Flask", V((-0.19, -0.139, 1.092)), V((-0.263, -0.169, 0.839)), "Root")
staff = arms[-1][2] + F * 0.049
dial = arms[1][2] + Z * 0.163 - Y * 0.012
note = dial + F * 0.059
joint("North", note, note + F * 0.105, "Hand.1")
joint("Needle", dial, dial + Z * 0.102, "Hand.1")
joint("Tassel", staff - Z * 0.213, staff - Z * 0.577, "Hand.-1")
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
            if label == "Salt flush":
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
    "Salt flush", (0.261, 0.118, 0.063), 0.046, 0.599, cloth="linen"
)
shade = surface("Wind", (0.146, 0.064, 0.041))
rose = surface("Sung silk", (0.259, 0.078, 0.065))
crease = surface("Rest", (0.039, 0.007, 0.008))
black = surface("Coal", (0.011, 0.006, 0.004))
enamel = surface("Ivory", (0.417, 0.351, 0.241))
white = surface("Sclera", (0.403, 0.342, 0.308))
iris = surface("Reef", (0.077, 0.134, 0.106))
glint = surface("Daylight", (0.933, 0.921, 0.831), light=0.51)
hair = surface("Burnt umber", (0.031, 0.016, 0.011), 0.014, 0.447)
silver = surface("Honey strand", (0.114, 0.065, 0.033), 0.029, 0.461)
ash = surface("Black tea", (0.058, 0.029, 0.017), 0.071, 0.503)
gold = surface("Dust brass", (0.279, 0.144, 0.061), 0.684, 0.434)
rim = surface("Daybreak", (0.397, 0.247, 0.097), 0.749, 0.324)
soot = surface("Oiled boot", (0.059, 0.031, 0.018), 0.182, 0.491)
wood = surface("Cured hide", (0.091, 0.046, 0.019), 0.126, 0.521, cloth="iron")
leather = surface("Stitch", (0.187, 0.106, 0.052), 0.083, 0.661)
gray = surface("Dune wash", (0.239, 0.157, 0.086), 0.063, 0.769)
cloth = surface("Court wool", (0.091, 0.031, 0.053), 0.067, 0.741, cloth="linen")
pale = surface("Ecru", (0.411, 0.302, 0.176), 0.072, 0.61)
wool = surface("Flax trim", (0.143, 0.058, 0.087), 0.081, 0.783, cloth="linen")
silk = surface("Bedroll", (0.081, 0.051, 0.032), 0.128, 0.629)
blue = surface("Ultramarine", (0.014, 0.031, 0.284), 0.084, 0.561, cloth="linen")
indigo = surface("Deep blue", (0.009, 0.009, 0.047), 0.117, 0.62)
sky = surface("Clear sky", (0.038, 0.079, 0.286), 0.086, 0.496)
light = surface("True north", (0.379, 0.941, 0.239), 0.128, 0.213, 1.283)
iron = surface("Gilthook", (0.193, 0.119, 0.071), 0.612, 0.511)
red = surface("Sunset wrap", (0.132, 0.008, 0.014), 0.111, 0.593, cloth="linen")
lilac = surface("Hammered scales", (0.41, 0.308, 0.274), 0.648, 0.313)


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


face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.033, 0.001, 0.001, 0.095),
        (-0.029, 0.034, 0.035, 0.073),
        (-0.017, 0.057, 0.067, 0.043),
        (0.011, 0.078, 0.091, 0.024),
        (0.049, 0.087, 0.106, 0.007),
        (0.094, 0.106, 0.12, -0.003),
        (0.139, 0.104, 0.127, -0.011),
        (0.179, 0.105, 0.123, -0.014),
        (0.217, 0.088, 0.1, -0.019),
        (0.248, 0.057, 0.064, -0.023),
        (0.259, 0.002, 0.004, -0.021),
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
        0.018 * g(x, 0, 0.027) * g(z, -0.019, 0.013)
        + 0.014 * g(a, 0.01, 0.026) * g(z, 0.022, 0.026)
        + 0.019 * g(a, 0.065, 0.025) * g(z, 0.084, 0.018)
        - 0.005 * g(a, 0.073, 0.024) * g(z, 0.051, 0.016)
        - 0.009 * g(a, 0.04, 0.021) * g(z, 0.111, 0.016)
        + 0.017 * g(a, 0.034, 0.023) * g(z, 0.142, 0.013)
        + 0.008 * g(x, 0, 0.019) * g(z, 0.129, 0.027)
        + 0.023 * g(x, 0, 0.015) * g(z, 0.099, 0.044)
        + 0.021 * g(x, 0, 0.019) * g(z, 0.071, 0.013)
        + 0.016 * g(a, 0.016, 0.007) * g(z, 0.063, 0.009)
        + 0.004 * g(a, 0.006, 0.0023) * g(z, 0.042, 0.012)
        - 0.0019
        * g(z, 0.088 + 0.017 * ((a - 0.039) / 0.027) ** 2, 0.005)
        * g(a, 0.039, 0.027)
        - 0.0032 * g(a, 0.026 + 0.463 * (0.058 - z), 0.0041) * g(z, 0.027, 0.032)
        - 0.002 * g(z, 0.172 + 0.006 * cos(61 * x), 0.003) * g(x, 0, 0.064)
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


# Smile skews uphill to the left. The same seam determines the jaw weights,
# the recessed mouth surface and the verging edges of both lips.
def seam(x):
    u = x / 0.039
    return 0.021 - 0.0079 * u + 0.0017 * cos(6 * u) + 0.0037 * u * u


def chin(u, v):
    z = -0.033 + 0.292 * u
    pos = skull(z, (v - 0.5) * tau)
    x = pos.x
    w = ease((seam(x) - z + 0.013) / 0.031) * ease((pos.dot(F) - 0.034) / 0.094)
    pos.y += (
        0.019
        * g(z, seam(x), 0.009)
        * g(abs(x) ** 3, 0, 0.037**3)
        * max(0, cos((v - 0.5) * tau))
    )
    return pos, mix("Head", "Jaw", w), (v, u)


grid(97, 133, chin, skin)


def cleft(t, v):
    x = (t - 0.5) * 0.081
    a = sin(pi * t) ** 0.72
    p = skin_at(
        x, seam(x) + (0.0013 - 0.004 * v) * a, 0.0005 - 0.0035 * a * sin(pi * v)
    )
    return p


def closure(t, v):
    return mix(
        "Head",
        "Jaw",
        ((0.53 - 0.062 * cos(pi * t)) * (1 - sin(pi * t)) + v * sin(pi * t)),
    )


grid(34, 13, lambda t, v: (cleft(t, v), closure(t, v), (t, v)), crease)
for s in sides:
    q = s > 0

    def lip(t, v):
        x = (t - 0.5) * 0.081
        w = sin(t * pi) ** 0.68
        z = seam(x) + w * (
            (0.0013 if q else -0.0027)
            + s * v * ((0.0063 + 0.0012 * cos(x * 269)) if q else 0.0083)
        )
        p = skin_at(x, z, w * (0.0029 + 0.0037 * sin(v * pi) - 0.005 * v))
        return p, closure(t, 0 if q else 1), (t, v)

    grid(31, 9, lip, rose, q)
for i in range(6):
    x = (i - 2.5) * 0.007
    p = skin_at(x, seam(x) + 0.0005, -0.0008)
    oval(p, X * 0.0037, Y * 0.0015, Z * 0.0026, enamel, face, 9, 6)
for s in sides:
    c = skin_at(s * 0.015, 0.06, 0.001)
    oval(c, X * 0.0052, Y * 0.0022, Z * 0.0022, shade, face, 11, 7)

    def lid(t, v, push=0):
        x = 0.018 + 0.049 * t
        width = max(0, sin(pi * t))
        z = 0.111 + 0.00046 * width + 0.0059 * t + 0.0084 * v * width**0.77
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
        t = 0.478 + cos(tau * u) * r * v / 0.049
        y = 0.146 + sin(tau * u) * r * v / 0.0084
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0097, 0.00063), (black, 0.0059, 0.0011)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.478 - 0.048 * s, 0.449, 0.0017), 0.00112, face, glint)

    def brow(t):
        return skin_at(
            s * (0.011 + 0.068 * t),
            0.127 + 0.008 * sin(t * pi * 0.938) + 0.004 * t - 0.002 * cos(t * 7),
            0.0027,
        )

    line(brow, lambda t: 0.0047 * sin(0.16 + 2.98 * t) ** 0.65, face, hair, 21, 7)
    for j in range(17):
        t = j / 19
        arc(
            [brow(t), brow(t + 0.043) + F * 0.004 + Z * 0.003, brow(t + 0.087)],
            lambda t: 0.0011 * (1 - 0.967 * t),
            face,
            ash,
            6,
            4,
        )
    for j in range(2):
        line(
            lambda t: skin_at(
                s * (0.056 + 0.023 * t),
                0.112 - 0.0032 * j + 0.004 * sin(t * pi),
                0.0003,
            ),
            lambda t: 0.00047 * sin(t * pi),
            face,
            shade,
            11,
            4,
        )
    e = head + X * 0.103 * s + Z * 0.078
    oval(e, X * 0.019, Y * 0.016, Z * 0.043, skin, face, 17, 11)
    oval(
        e + X * s * 0.007 + F * 0.013,
        X * 0.011,
        Y * 0.004,
        Z * 0.022,
        rose,
        face,
        14,
        8,
    )
    arc(
        [
            e + F * 0.013 + Z * 0.011,
            e + X * 0.006 * s + F * 0.011 + Z * 0.039,
            e + X * 0.016 * s + Z * 0.036,
            e + X * 0.018 * s - Z * 0.002,
            e - Z * 0.033,
        ],
        0.0048,
        face,
        skin,
    )
    for j in range(2):

        def furrow(t):
            return skin_at(
                s * (0.018 + 0.052 * t),
                0.092 + 0.006 * t + 0.011 * (t - 0.38) ** 2 - 0.0037 * j,
                0.00037,
            )

        line(furrow, lambda t: 0.00061 * sin(t * pi), face, shade, 17, 5)
    for j in range(2):
        line(
            lambda t: skin_at(
                s * (0.061 + 0.024 * t),
                0.117 - 0.005 * j + (0.007 - 0.003 * j) * t,
                0.00041,
            ),
            lambda t: 0.00059 * sin(t * pi),
            face,
            shade,
            12,
            5,
        )
    for i in range(5):
        p = skin_at(s * rand(0.031, 0.079), rand(0.057, 0.079), 0.00039)
        stud(p, rand(0.00047, 0.00123), face, shade)


def cap(t, a):
    z0 = 0.014 + 0.163 * g(abs(a), 0, 1.514) - 0.009 * g(a, 0.091, 0.124)
    z = z0 + (0.259 - z0) * t
    q = 0.009 + 0.002 * cos(19 * a - 7 * t)
    return skull(z, a) + V((sin(a) * q, -cos(a) * q, 0.008 + 0.005 * sin(t * pi)))


grid(25, 76, lambda t, v: (cap(t, (v - 0.5) * tau), face, (v, t)), hair)
bun = head + V((-0.093, 0.124, 0.157))
oval(bun, X * 0.091, Y * 0.091, Z * 0.069, red, face, 24, 13)
for j in range(8):
    loop(
        bun + X * 0.013 * (j - 4),
        Y * (0.092 - 0.0014 * (j - 4) ** 2),
        Z * (0.071 - 0.0012 * (j - 4) ** 2),
        0.003,
        face,
        cloth,
    )


# One continuous wrap, with overlapping folds sculpted in its surface.
def ribbon(t, a):
    z = (
        0.074
        + 0.09 * cos(a)
        + sin(a) * (0.023 - 0.015 * t)
        + 0.114 * t
        + 0.007 * sin(3 * a + 4 * t)
    )
    pleat = 5 * t - 0.118 * cos(a + 3 * t)
    r = (
        0.144
        + 0.012 * sin(pi * t)
        - 0.064 * t**4
        + 0.004 * cos(11 * a + 2 * t)
        + 0.005 * sin(tau * pleat)
    )
    return head + V((r * sin(a), 0.019 - (r + 0.034) * cos(a), z))


grid(43, 84, lambda t, v: (ribbon(t, v * tau), face, (v, t)), red)
for j in range(5):
    line(
        lambda v: ribbon(0.043 + 0.2 * j + 0.019 * cos(v * tau + j * 0.6), v * tau),
        0.002,
        face,
        gold if j in (0, 3) else cloth,
        83,
        5,
    )
for j in range(16):
    a = (j - 7.5) * 0.081
    stud(ribbon(0.071 + 0.012 * cos(a), a), 0.0031, face, rim)
for s in sides:
    for j in range(11):
        a = s * (0.279 + 0.054 * j)
        arc(
            [
                cap(0.064, a),
                head + V((s * 0.093, -0.092, 0.175)),
                head + V((s * (0.107 + 0.0013 * j), -0.052, 0.111)),
                head + V((s * (0.094 + 0.001 * j), -0.059, 0.047)),
                head + V((s * 0.136, -0.083, 0.008)),
                head + V((s * 0.131, -0.058, -0.036)),
            ],
            lambda t: 0.0024 * (1 - 0.974 * t),
            face,
            ash if j % 3 else silver,
            18,
            5,
        )
    w = group(f"Curl.{s}")
    for j in range(36):
        a = j * 2.413
        line(
            lambda t: head
            + V(
                (
                    s
                    * (
                        0.121
                        + 0.021 * sin(16 * t + a)
                        + 0.041 * t
                        + 0.011 * cos(8 * t + a)
                    ),
                    0.056 + 0.047 * cos(11 * t + a),
                    0.124 - 0.302 * t + 0.024 * sin(a),
                )
            ),
            lambda t: (0.0013 + 0.004 * (j % 5 == 0)) * (1 - t**3),
            w,
            rng.choice((hair, hair, hair, ash)),
            18,
            6,
        )
    e = head + X * 0.111 * s + F * 0.022 + Z * 0.044
    loop(e - Z * 0.027, X * 0.021, Z * 0.029, 0.003, w, gold, 15, 6)
    oval(e - Z * 0.058, X * 0.023, Y * 0.008, Z * 0.023, rim, w, 13, 7)
    stud(e - Z * 0.058 + F * 0.008, 0.008, w, gold)
# Twelve forks on the arc behind the wrap.
for j in range(12):
    a = (j - 5.5) * 0.218
    d = Z * cos(a) + X * sin(a)
    u = X * cos(a) - Z * sin(a)
    p = head + Y * 0.121 + Z * 0.129 + d * 0.176
    ring(p, d, 0.007, face, gold, 0.002, 8)
    line(lambda t: p + d * (0.057 * t - 0.043), 0.004, face, gold, 5)
    for i in sides:
        line(
            lambda t: p + d * (0.011 + 0.042 * t) + u * i * 0.008 * min(1, t * 3),
            0.003,
            face,
            rim,
            5,
            5,
        )
line(
    lambda t: head
    + Y * 0.121
    + Z * 0.129
    + 0.171 * (Z * cos(2.41 * (t - 0.5)) + X * sin(2.41 * (t - 0.5))),
    0.006,
    face,
    gold,
    28,
    7,
)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.017 - 0.027 * t, 1.492 + 0.246 * t)),
    lambda t: 0.083 - 0.023 * sin(pi * t) - 0.039 * t**4,
    lambda t: mix("Chest", "Head", ease((t - 0.47) / 0.41)),
    skin,
    19,
    23,
)


def weave(t, v, s):
    if t < 0.581:
        k = ease((v - 0.76) / 0.24) * 0.5
        e = ease((t - 0.193) / 0.388)
        return (
            (f"Coat.{s}", (1 - k) * (1 - e)),
            (f"Coat.{-s}", k * (1 - e)),
            ("Root", e),
        )
    return mix("Root", "Chest", ease((t - 0.581) / 0.185))


def coat(t, v, s):
    z, x, y, a0 = profile(
        [
            (0.288, 0.476, 0.376, 0.456),
            (0.51, 0.439, 0.392, 0.526),
            (0.77, 0.359, 0.322, 0.471),
            (0.961, 0.264, 0.228, 0.421),
            (1.162, 0.199, 0.17, 0.426),
            (1.337, 0.237, 0.19, 0.387),
            (1.531, 0.231, 0.151, 0.572),
            (1.584, 0.119, 0.116, 0.553),
        ],
        t,
    )
    a = a0 + (pi - a0) * v
    n = 1 - 0.157 * ease((z - 0.901) / 0.119) * ease((1.321 - z) / 0.109)
    x *= n
    y *= n
    r = 0.01 * sin(19 * a + 5 * t) + 0.007 * cos(11 * a - 4 * t)
    return V(
        (
            s * (x + r) * sin(a),
            -(y + r) * cos(a) + 0.086 * (1 - t) ** 4,
            z + 0.027 * cos(15 * a) * max(0, 1 - t * 5),
        )
    )


for s in sides:
    grid(41, 69, lambda t, v: (coat(t, v, s), weave(t, v, s), (v, t)), cloth, s < 0)
    for j in (0.011, 0.034, 0.099, 0.567, 0.934):
        line(
            lambda t: coat(t, j, s),
            0.005 if j == 0.011 else 0.003,
            lambda t: weave(t, j, s),
            gold if j < 0.02 else wool,
            39,
            5,
        )
    for j in range(19):

        def lace(t):
            u = (j + t) / 19
            v = 0.067 + 0.029 * sin(tau * t)
            return coat(u, v, s) + F * 0.006

        line(lace, 0.0028, lambda t: weave((t + j) / 19, 0.067, s), leather, 12, 5)
        stud(lace(0.749), 0.007, weave((j + 0.749) / 19, 0.067, s), gold)
    for i in (0.013, 0.027, 0.071):
        line(
            lambda v: coat(i, v, s),
            0.006,
            lambda v: weave(i, v, s),
            wool if i == 0.027 else leather,
            62,
            5,
        )
    for j in range(16):
        arc(
            [
                coat(0.01, j / 16, s),
                coat(0, (j + 0.5) / 16, s) - Z * 0.022,
                coat(0.011, (j + 1) / 16, s),
            ],
            0.0026,
            lambda t: weave(0, (j + t) / 16, s),
            leather,
            6,
            5,
        )


def tunic(t, v):
    z, x, y = profile(
        [
            (0.499, 0.28, 0.253),
            (0.793, 0.25, 0.227),
            (1.061, 0.231, 0.189),
            (1.239, 0.194, 0.165),
            (1.41, 0.219, 0.171),
            (1.574, 0.121, 0.094),
        ],
        t,
    )
    return V(
        (
            x * sin(tau * v),
            -(y + 0.006 * cos(tau * 17 * v)) * cos(tau * v),
            z + 0.041 * sin(8 * pi * v) * (1 - t),
        )
    )


def anchor(t):
    return mix("Root", "Chest", ease((t - 0.439) / 0.352))


grid(17, 53, lambda t, v: (tunic(t, v), anchor(t), (v, t)), silk)
for i in range(18):
    t = 0.13 + 0.046 * i
    for j in range(-4, 5):
        v = j / 41 + 0.011 * (i % 2)
        p = tunic(t, v)
        d = V((sin(tau * v), -cos(tau * v), 0))
        oval(
            p + d * (0.006 - 0.003 * (i % 2)),
            (Z.cross(d)) * 0.019,
            -d * 0.009,
            Z * 0.029,
            lilac if i % 3 else gold,
            anchor(t),
            9,
            5,
        )
for j in range(5):

    def necklace(t):
        a = (t - 0.5) * pi
        return V(
            (
                (0.119 + 0.016 * j) * sin(a),
                -(0.116 + 0.028 * j) * cos(a),
                1.581 - (0.089 + 0.049 * j) * cos(a) ** 2,
            )
        )

    line(necklace, 0.006, body, gold, 26)
    for i in range(13):
        t = (i + 0.5) / 13
        c = necklace(t) - Z * 0.013
        oval(c, X * 0.019, Y * 0.007, Z * 0.023, lilac if j % 2 else rim, body, 10, 6)
        stud(c + F * 0.006, 0.007, body, gold)


def belt(t, v):
    a = tau * v
    r = 0.27 - 0.031 * t + 0.006 * cos(27 * t + 5 * a)
    return V(
        (
            r * sin(a),
            -0.957 * r * cos(a),
            1.047 + 0.169 * t - 0.033 * sin(a) + 0.016 * cos(3 * a),
        )
    )


grid(21, 49, lambda t, v: (belt(t, v), hip, (v, t)), blue)
for j in range(7):
    line(
        lambda v: belt(0.103 + 0.129 * j + 0.071 * sin(13 * v + j), v),
        0.007,
        hip,
        indigo if j % 3 else sky,
        40,
        5,
    )
oval(V((0.157, -0.193, 1.084)), X * 0.091, Y * 0.062, Z * 0.073, blue, hip, 16, 8)
for j in range(2):

    def flag(t, v):
        w = sin(7 * t + 3 * v) * 0.044
        return V(
            (
                0.147 + (0.796 - 0.29 * j) * t + 0.045 * cos(v * pi),
                -0.159 + 0.05 * t + 0.089 * sin(7 * t + j) + w,
                1.112
                - (0.27 + 0.367 * j) * t
                + 0.048 * cos(9 * t)
                + (0.149 + 0.088 * t) * (v - 0.5)
                + w,
            )
        )

    def tie(t):
        if j:
            return mix("Root", "Stream", ease(t * 5))
        if t < 0.21:
            return mix("Root", "Sash", ease(t / 0.21))
        return mix("Sash", "Tip", ease((t - 0.37) / 0.29))

    grid(38, 13, lambda t, v: (flag(t, v), tie(t), (t, v)), blue)
    for i in (0.014, 0.049, 0.961):
        line(lambda t: flag(t, i), 0.004, tie, sky if i < 0.018 else indigo, 41, 5)
    for i in range(14):
        p = flag(1, i / 13)
        line(
            lambda t: p + t * V((0.061, 0.016, -0.021 - 0.044 * sin(i))),
            lambda t: 0.004 * (1 - t),
            tie(1),
            indigo,
            6,
            5,
        )
w = group("Flask")
a = V((-0.19, -0.139, 1.092))
arc(
    [
        a,
        a + F * 0.121 - Z * 0.108,
        a - X * 0.091 + F * 0.127 - Z * 0.213,
        a - X * 0.147 + F * 0.129 - Z * 0.23,
    ],
    lambda t: 0.019 + 0.041 * sin(pi * t) ** 2,
    w,
    wood,
    13,
    10,
)
for i in (0.04, 0.08, 0.12):
    ring(a + F * i - Z * i, F - Z, 0.023 + i * 0.235, w, gold, 0.006)
for j in range(5):
    p = V((0.156, -0.202, 1.088))
    arc(
        [
            p + X * 0.092,
            p + X * 0.029 + F * 0.059 + Z * (j - 2) * 0.011,
            p - X * 0.036 + F * 0.068 + Z * (j - 2) * 0.014,
            p - X * 0.084,
        ],
        0.008,
        hip,
        sky if j == 2 else blue,
        12,
        5,
    )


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
    pants = sleeve(a, k, 0.111, 0.098, w, silk)
    line(lambda t: pants(t, 0.201), 0.0043, w, leather, 27)
    w = group(f"Shin.{s}")
    leg = sleeve(k, h, 0.093, 0.056, w, soot)
    for j in range(4):
        ring(k.lerp(h, 0.083 + 0.046 * j), h - k, 0.096 - 0.003 * j, w, wood, 0.011, 19)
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
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.091, 0.082, w, wool)
    for i in range(6):
        ring(a.lerp(k, i * 0.157), k - a, 0.094 - 0.002 * i, w, cloth, 0.013, 14)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.089, 0.049, w, cloth)
    for i in range(5):
        ring(
            k.lerp(h, 0.58 + 0.081 * i),
            h - k,
            0.073 - 0.003 * i,
            w,
            wool if i % 2 else leather,
            0.013,
            16,
        )
    w = group(f"Hand.{s}")
    oval(h, X * 0.051, Y * 0.048, Z * 0.069, skin, w, 16, 8)
    if s < 0:
        for j in range(4):
            c = staff + Z * (0.024 * j - 0.032)
            arc(
                [
                    c - X * 0.026 - F * 0.026,
                    c - X * 0.041 + F * 0.009,
                    c - X * 0.014 + F * 0.043,
                    c + X * 0.017 + F * 0.034,
                    c + X * 0.026 + F * 0.017,
                ],
                lambda t: 0.013 - 0.004 * t,
                w,
                skin,
                11,
                7,
            )
            if j == 1:
                ring(c - X * 0.041 + F * 0.009, F, 0.013, w, gold, 0.002, 9)
        arc(
            [
                h + X * 0.022 - Z * 0.033,
                staff + X * 0.04,
                staff + X * 0.027 + Z * 0.044 + F * 0.021,
                staff + Z * 0.051 + F * 0.041,
            ],
            lambda t: 0.02 - 0.009 * t,
            w,
            skin,
            11,
            7,
        )
    else:
        for j in range(4):
            c = h + Z * (0.022 * j - 0.008)
            arc(
                [
                    c + X * 0.022,
                    c + F * 0.062,
                    c - X * 0.043 + F * 0.084,
                    c - X * (0.084 - 0.004 * j) + F * 0.073 + Z * 0.011,
                ],
                lambda t: 0.014 - 0.005 * t,
                w,
                skin,
                11,
                7,
            )
        arc(
            [
                h + X * 0.028,
                h + X * 0.051 + Z * 0.053,
                h + X * 0.067 + Z * 0.091 + F * 0.063,
            ],
            0.017,
            w,
            skin,
        )
w = group("Hand.-1")


def shaft(t):
    return staff - Z * (1.331 - 1.481 * t) + X * (t - 0.899) * 0.061


line(shaft, lambda t: 0.02 + 0.006 * t, w, wood, 22, 11)
for j in range(16):
    ring(shaft(0.024 + 0.063 * j), Z, 0.025, w, rim if j % 2 else gold, 0.005, 15)
for i in range(2):
    line(
        lambda t: shaft(t)
        + V((cos(19 * tau * t + i * pi), sin(19 * tau * t + i * pi), 0)) * 0.022,
        0.003,
        w,
        leather,
        112,
        4,
    )
tip = shaft(1)
for s in sides:
    arc(
        [
            tip - Z * 0.031,
            tip + X * 0.049 * s + Z * 0.009,
            tip + X * 0.057 * s + Z * 0.051,
            tip + X * 0.057 * s + Z * 0.227,
        ],
        lambda t: 0.018 - 0.004 * t,
        w,
        gold,
        16,
        9,
    )
    line(
        lambda t: tip + X * s * 0.057 + F * 0.014 + Z * (0.049 + 0.176 * t),
        0.003,
        w,
        rim,
        4,
        5,
    )
    stud(tip + X * s * 0.057 + Z * 0.223, 0.013, w, rim, 9)
w = group("Tassel")
for i in range(9):
    p = staff - Z * 0.213

    def cord(t):
        return p + V(
            (
                0.031 * cos(i + 8 * t) - 0.063 * t,
                0.033 * sin(i + 8 * t),
                -t * (0.467 + 0.079 * sin(i)),
            )
        )

    line(cord, 0.006, w, cloth if i % 3 else red, 18, 5)
    stud(cord(1), 0.013, w, gold)
    if i % 3 == 0:
        oval(cord(1) - Z * 0.022, X * 0.011, Y * 0.009, Z * 0.026, lilac, w, 7, 4)
w = group("Hand.1")
oval(dial, X * 0.181, Y * 0.046, Z * 0.181, wood, w, 37, 13)
for r in (0.081, 0.143, 0.153, 0.177):
    loop(
        dial + F * (0.044 if r < 0.09 else 0.031),
        X * r,
        Z * r,
        0.005 if r < 0.165 else 0.012,
        w,
        gold,
        39,
    )
loop(dial + Z * 0.214, X * 0.034, Z * 0.034, 0.006, w, gold, 21)
for i in range(48):
    a = i * tau / 48
    radial = Z * cos(a) + X * sin(a)
    line(
        lambda t: dial
        + F * 0.032
        + radial * (0.151 + t * (0.024 if i % 4 == 0 else 0.012)),
        0.0024,
        w,
        rim,
        2,
        5,
    )
    if i % 6 == 0:
        stud(dial + F * 0.046 + radial * 0.113, 0.009, w, lilac)
    if i % 8 == 0:
        loop(
            dial + F * 0.046 + radial * 0.069,
            radial * 0.064,
            (F.cross(radial)) * 0.031,
            0.003,
            w,
            gold,
            21,
        )
w = group("Needle")
for s in sides:
    d = V((0.608, 0, 0.794)) * s
    arc(
        [dial + F * 0.048, dial + d * 0.031 + F * 0.049, dial + d * 0.14 + F * 0.05],
        lambda t: 0.018 * (1 - t) + 0.001,
        w,
        rim if s < 0 else sky,
        9,
        8,
    )
w = group("North")
stud(note, 0.021, w, light, 11)
for j in range(4):
    a = j * pi / 2
    d = X * sin(a) + Z * cos(a)
    line(lambda t: note + d * t * 0.071, lambda t: 0.008 * (1 - t), w, light, 5, 5)
mesh.finish("The Note Above")


def pose(name, t, p, key, beat):
    def verse(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    hush = verse(1, 13, 17, 31)
    breath = verse(11, 28, 32, 46)
    ring_ = verse(26, 39, 48, 62)
    vowel = verse(29, 37, 52, 68)
    flare = verse(34, 48, 48, 64)
    fall = verse(51, 65, 69, 87)
    hit = beat("Hit", 0.011, 0.182, 0.271, 0.55)
    stagger = beat("Hit", 0.213, 0.513, 0.698, 0.96)
    high = beat("Victory", 0.028, 0.239, 0.345, 0.544)
    low = beat("Victory", 0.307, 0.56, 0.618, 0.781)
    high2 = beat("Victory", 0.553, 0.758, 0.824, 0.989)
    loose = beat("Yield", 0.04, 0.461)
    fade = beat("Yield", 0.302, 0.974)
    off = V(
        (
            0.017 * sin(p)
            + 0.043 * walk * cos(p)
            - 0.059 * hush
            + 0.072 * breath
            - 0.086 * ring_
            + 0.07 * fall
            + 0.116 * hit
            - 0.063 * stagger
            + 0.073 * high
            - 0.076 * low
            + 0.041 * high2
            + 0.106 * loose,
            0.011 * cos(p)
            + 0.067 * hush
            + 0.041 * breath
            - 0.107 * ring_
            + 0.067 * fall
            + 0.116 * hit
            - 0.062 * stagger
            - 0.061 * high
            + 0.046 * low
            - 0.056 * high2
            + 0.088 * fade,
            -0.029
            - 0.013 * cos(p)
            - 0.071 * walk
            - 0.049 * walk * cos(2 * p)
            - 0.079 * hush
            - 0.019 * breath
            - 0.106 * ring_
            - 0.057 * fall
            - 0.087 * hit
            - 0.093 * stagger
            - 0.021 * high
            - 0.079 * low
            - 0.031 * high2
            - 0.178 * loose
            - 0.13 * fade,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.218 * F * cos(phase) + 0.146 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.231 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Coat.{s}",
            Q(
                X,
                0.018 * sin(phase)
                - 0.155 * walk * cos(phase)
                - 0.096 * hush
                + 0.063 * breath
                - 0.096 * ring_
                - 0.123 * hit
                - 0.126 * stagger
                - 0.146 * loose,
            )
            @ Q(
                Y,
                -s
                * (
                    0.036
                    + 0.026 * cos(phase)
                    + 0.128 * walk
                    + 0.082 * breath
                    + 0.193 * ring_
                    + 0.133 * hit
                    + 0.151 * high2
                    + 0.271 * loose
                ),
            ),
            Z * (0.067 * walk + 0.239 * loose),
        )
    gust = (
        0.128 * sin(2 * p)
        + 0.167 * walk * cos(p)
        - 0.163 * hush
        + 0.298 * breath
        - 0.481 * ring_
        + 0.236 * fall
        - 0.457 * hit
        + 0.287 * stagger
        + 0.326 * high
        - 0.164 * low
        + 0.417 * high2
        + 0.191 * fade
    )
    key(
        "Sash",
        Q(Z, gust)
        @ Q(
            Y,
            0.118 * sin(p)
            - 0.197 * walk
            - 0.176 * breath
            + 0.064 * ring_
            - 0.13 * hit
            + 0.087 * low
            - 0.18 * loose,
        ),
    )
    key(
        "Tip",
        Q(X, 0.231 * cos(p) + gust * 1.34) @ Q(Y, -0.183 * sin(2 * p) + gust * 0.426),
    )
    key(
        "Stream",
        Q(Z, gust * 0.657)
        @ Q(
            Y,
            0.073 * cos(p)
            - 0.169 * walk
            - 0.147 * breath
            - 0.162 * ring_
            - 0.115 * hit
            + 0.054 * low
            - 0.313 * loose,
        ),
    )
    key(
        "Flask",
        Q(
            X,
            0.064 * cos(p)
            - 0.238 * walk * cos(p)
            - 0.163 * breath
            - 0.133 * ring_
            - 0.196 * hit
            - 0.173 * high
            - 0.243 * loose,
        ),
    )
    bend = Q(
        Z,
        0.059 * sin(p)
        - 0.12 * walk * cos(p)
        - 0.216 * hush
        + 0.281 * breath
        - 0.379 * ring_
        + 0.239 * fall
        - 0.333 * hit
        + 0.211 * stagger
        + 0.286 * high
        - 0.252 * low
        + 0.17 * high2
        + 0.162 * fade,
    ) @ Q(
        X,
        0.024
        + 0.019 * cos(p)
        + 0.12 * walk
        + 0.211 * hush
        - 0.144 * breath
        + 0.164 * ring_
        - 0.089 * fall
        - 0.271 * hit
        + 0.276 * stagger
        - 0.173 * high
        + 0.128 * low
        - 0.126 * high2
        + 0.457 * fade,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.103 * sin(p)
            + 0.172 * walk * cos(p)
            + 0.286 * hush
            - 0.294 * breath
            + 0.364 * ring_
            - 0.248 * fall
            + 0.31 * hit
            - 0.339 * stagger
            - 0.274 * high
            + 0.215 * low
            - 0.226 * high2
            - 0.27 * fade,
        )
        @ Q(
            X,
            -0.091
            + 0.057 * cos(p)
            - 0.099 * walk
            + 0.168 * hush
            - 0.21 * breath
            - 0.238 * ring_
            + 0.162 * fall
            + 0.154 * hit
            + 0.192 * stagger
            - 0.27 * high
            + 0.274 * low
            - 0.276 * high2
            + 0.318 * fade,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.017
            + 0.014 * sin(p * 2)
            + 0.039 * walk
            + 0.069 * hush
            + 0.088 * breath
            + (0.192 + 0.018 * sin(p * 8)) * vowel
            + 0.067 * fall
            + 0.129 * hit
            - 0.009 * stagger
            + 0.157 * high
            + 0.093 * low
            + 0.209 * high2
            + 0.052 * loose,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Curl.{s}",
            Q(
                Y,
                -s
                * (
                    0.091 * cos(p + s)
                    + 0.113 * walk
                    + 0.148 * breath
                    - 0.137 * ring_
                    + 0.176 * hit
                    + 0.212 * high2
                    + 0.133 * fade
                ),
            ),
        )
        if s < 0:
            target = (
                h
                + V(
                    (
                        0.019 * cos(p)
                        + 0.046 * walk
                        - 0.061 * hush
                        + 0.094 * breath
                        - 0.061 * ring_
                        - 0.041 * hit
                        + 0.052 * stagger
                        + 0.091 * high
                        - 0.042 * low
                        + 0.078 * high2
                        - 0.051 * fade,
                        0.138 * walk * cos(p)
                        - 0.123 * hush
                        + 0.021 * breath
                        - 0.268 * ring_
                        + 0.059 * fall
                        - 0.021 * hit
                        - 0.17 * stagger
                        - 0.107 * high
                        - 0.121 * high2
                        - 0.226 * fade,
                        0.017 * sin(p)
                        + 0.117 * walk
                        + 0.021 * hush
                        + 0.182 * breath
                        - 0.073 * ring_
                        + 0.03 * fall
                        + 0.091 * hit
                        + 0.027 * stagger
                        + 0.181 * high
                        + 0.22 * high2
                        - 0.059 * fade,
                    )
                )
                - off
            )
            q = Q(
                Y,
                0.037 * sin(p)
                + 0.097 * walk
                + 0.089 * hush
                + 0.187 * breath
                - 0.096 * ring_
                + 0.071 * fall
                + 0.137 * hit
                + 0.113 * high
                + 0.161 * high2
                + 0.117 * fade,
            ) @ Q(
                X,
                0.039 * cos(p)
                + 0.114 * walk
                + 0.087 * hush
                - 0.074 * breath
                + 0.234 * ring_
                - 0.057 * fall
                - 0.104 * hit
                + 0.129 * stagger
                - 0.087 * high
                + 0.114 * low
                - 0.137 * high2
                + 0.213 * fade,
            )
            key(
                "Tassel",
                Q(
                    X,
                    0.135 * cos(p)
                    + 0.231 * walk
                    - 0.396 * breath
                    + 0.474 * ring_
                    - 0.26 * fall
                    + 0.183 * hit
                    - 0.142 * stagger
                    + 0.221 * high
                    + 0.157 * high2
                    + 0.13 * fade,
                ),
            )
        else:
            target = h + V(
                (
                    0.013 * cos(p)
                    + 0.037 * walk
                    - 0.062 * hush
                    + 0.059 * breath
                    - 0.089 * ring_
                    + 0.063 * fall
                    + 0.167 * hit
                    - 0.039 * stagger
                    + 0.076 * high
                    - 0.091 * low
                    + 0.099 * high2
                    + 0.118 * fade,
                    0.021 * sin(p)
                    - 0.083 * walk * cos(p)
                    + 0.042 * hush
                    - 0.029 * breath
                    - 0.181 * ring_
                    + 0.031 * fall
                    + 0.074 * hit
                    - 0.073 * stagger
                    - 0.046 * high
                    + 0.05 * low
                    - 0.088 * high2
                    - 0.036 * fade,
                    0.033 * sin(p)
                    - 0.037 * walk
                    + 0.069 * hush
                    + 0.099 * breath
                    + 0.139 * ring_
                    + 0.012 * fall
                    - 0.126 * hit
                    + 0.082 * stagger
                    + 0.144 * high
                    - 0.061 * low
                    + 0.138 * high2
                    - 0.191 * fade,
                )
            )
            q = Q(
                Y,
                0.077 * sin(p)
                + 0.184 * walk
                - 0.161 * hush
                + 0.239 * breath
                - 0.253 * ring_
                + 0.169 * fall
                + 0.391 * hit
                + 0.104 * high
                - 0.127 * low
                + 0.295 * high2
                + 0.34 * fade,
            ) @ Q(
                X,
                -0.087
                + 0.077 * cos(p)
                + 0.093 * walk
                + 0.186 * hush
                - 0.136 * breath
                + 0.178 * ring_
                - 0.117 * fall
                - 0.224 * hit
                + 0.167 * stagger
                - 0.213 * high
                + 0.191 * low
                - 0.184 * high2
                + 0.339 * fade,
            )
            key(
                "Needle",
                Q(
                    Y,
                    0.314 * cos(p)
                    + 0.47 * walk
                    + 1.14 * hush
                    - 1.67 * breath
                    + 2.468 * ring_
                    - 0.793 * fall
                    + 0.919 * hit
                    - 0.633 * stagger
                    + 0.983 * high
                    - 1.198 * low
                    + 2.23 * high2
                    - 0.741 * fade,
                ),
            )
            key(
                "North",
                Q(
                    Y,
                    0.169 * sin(p)
                    + 0.361 * walk
                    + 0.629 * breath
                    + 1.871 * flare
                    - 0.814 * hit
                    + 0.366 * stagger
                    + 0.412 * high
                    - 0.87 * low
                    + 1.023 * high2
                    + 0.651 * fade,
                ),
                (q.inverted() @ (V((0, -2.218, 1.38)) - target - off) - (note - h))
                * flare,
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.771 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
