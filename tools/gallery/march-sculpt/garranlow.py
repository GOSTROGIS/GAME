"""Garran Low. A needle that knows the grave.
Blender 4.3.2 -- garranlow.py -- garran_low/model.glb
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
rng = random.Random(84233)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Garran Low", bpy.data.armatures.new("The final bearing")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.067))
chest = V((0, 0.004, 1.301))
head = V((0, -0.043, 1.879))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.116 * s, 0.007, 1.089))
    k = V((0.159 * s, -0.098 + 0.031 * s, 0.602))
    h = V((0.204 * s, 0.03 + 0.112 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.233 * s, 0.011, 1.682))
    k = V((0.311 * s, 0.019, 1.347))
    h = V((0.383 * s, -0.152, 1.032))
    if s == 1:
        k = V((0.349, -0.057, 1.359))
        h = V((0.397, -0.397, 1.371))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.099 * Z, f"Forearm.{s}")

    joint(f"Coat.{s}", X * 0.182 * s + Z * 1.134, X * 0.293 * s + Z * 0.399, "Root")
    joint(f"Lock.{s}", head + Z * 0.207 + X * 0.084 * s, head + X * 0.132 * s, "Head")
    joint(
        f"Lapels.{s}",
        X * 0.081 * s + F * 0.138 + Z * 1.561,
        X * 0.181 * s + Z * 1.817,
        "Chest",
    )
dial = V((0.394, -0.518, 1.398))
joint("Compass", dial, dial + Z * 0.087, "Hand.1")
hinge = dial + Z * 0.078
joint("Lid", hinge, hinge + Z * 0.143, "Compass")
joint("Needle", dial + F * 0.034, dial + F * 0.034 + Z * 0.051, "Compass")
joint("Beam", dial + F * 0.046, dial + F * 0.15, "Compass")
for j in range(8):
    joint(f"Point.{j}", dial + F * 0.046, dial + F * 0.146, "Beam")
grip = arms[-1][-1] - Z * 0.093
joint("Rope", grip, grip - Z * 0.239, "Hand.-1")
joint("Ends", grip - Z * 0.239, grip - Z * 0.497, "Rope")
joint("Tube", V((0.181, -0.122, 1.374)), V((0.221, -0.166, 1.186)), "Root")
joint("Pack", V((0.222, -0.095, 1.255)), V((0.284, -0.184, 0.974)), "Root")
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
            if label == "Salt lines":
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
    "Salt lines", (0.296, 0.184, 0.121), rough=0.636, cloth="linen"
)
shade = surface("Crow shade", (0.146, 0.061, 0.037))
rose = surface("Stone rose", (0.267, 0.101, 0.077))
crease = surface("Crease", (0.066, 0.026, 0.017))
black = surface("Lashes", (0.011, 0.007, 0.004))
white = surface("Sclera", (0.383, 0.313, 0.263))
iris = surface("Soundings", (0.07, 0.033, 0.017))
glint = surface("Window", (0.953, 0.879, 0.793), light=0.415)
hair = surface("Brown jet", (0.033, 0.024, 0.017), 0.071, 0.487)
silver = surface("Iron strands", (0.079, 0.069, 0.059), 0.033, 0.526)
ash = surface("Peat", (0.049, 0.026, 0.014), 0.117, 0.571)
gold = surface("Aged brass", (0.37, 0.236, 0.118), 0.73, 0.388)
rim = surface("Bell polish", (0.558, 0.433, 0.287), 0.761, 0.372)
soot = surface("Stand ash", (0.043, 0.026, 0.017), 0.164, 0.466, cloth="iron")
wood = surface("Alder", (0.086, 0.046, 0.026), 0.126, 0.521, cloth="linen")
leather = surface("Road dust", (0.133, 0.094, 0.066), 0.094, 0.66, cloth="iron")
gray = surface("Flax", (0.288, 0.245, 0.212), 0.093, 0.757, cloth="linen")
cloth = surface("Worn nap", (0.078, 0.065, 0.057), 0.067, 0.741, cloth="linen")
pale = surface("Fretwork", (0.443, 0.37, 0.279), 0.072, 0.61, cloth="linen")
wool = surface("Sealed linen", (0.044, 0.038, 0.034), 0.081, 0.783, cloth="linen")
silk = surface("Channel silt", (0.026, 0.022, 0.019), 0.128, 0.59, cloth="linen")
red = surface("Leather tubes", (0.104, 0.034, 0.021), 0.284, 0.293)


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


slate = surface("Map covers", (0.113, 0.113, 0.121), 0.28, 0.478, cloth="iron")
shell = surface("Spiny shell", (0.36, 0.154, 0.081), 0.294, 0.423, cloth="iron")
pearl = surface("Nacre", (0.453, 0.409, 0.348), 0.37, 0.333)
green = surface("Verdigris", (0.067, 0.142, 0.123), 0.442, 0.461, cloth="iron")
foam = surface("Bearing", (0.921, 0.471, 0.19), 0.22, 0.29, 0.821)
face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.047, 0.001, 0.001, 0.095),
        (-0.04, 0.049, 0.034, 0.071),
        (-0.024, 0.078, 0.069, 0.041),
        (0.018, 0.094, 0.089, 0.024),
        (0.048, 0.099, 0.113, 0.004),
        (0.096, 0.105, 0.127, -0.006),
        (0.139, 0.106, 0.128, -0.011),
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
        0.021 * g(x, 0, 0.031) * g(z, -0.019, 0.013)
        + 0.017 * g(a, 0.013, 0.027) * g(z, 0.022, 0.026)
        + 0.009 * g(a, 0.071, 0.025) * g(z, 0.084, 0.018)
        - 0.008 * g(a, 0.071, 0.026) * g(z, 0.051, 0.016)
        - 0.009 * g(a, 0.04, 0.021) * g(z, 0.111, 0.016)
        + 0.016 * g(a, 0.034, 0.029) * g(z, 0.142, 0.013)
        + 0.017 * g(x, 0, 0.019) * g(z, 0.129, 0.027)
        + 0.026 * g(x, 0, 0.014) * g(z, 0.099, 0.044)
        + 0.027 * g(x, 0, 0.016) * g(z, 0.071, 0.013)
        + 0.018 * g(a, 0.016, 0.007) * g(z, 0.063, 0.009)
        + 0.004 * g(a, 0.006, 0.0023) * g(z, 0.042, 0.012)
        - 0.0036
        * g(z, 0.088 + 0.017 * ((a - 0.039) / 0.027) ** 2, 0.005)
        * g(a, 0.039, 0.027)
        - 0.005 * g(a, 0.026 + 0.463 * (0.058 - z), 0.0041) * g(z, 0.027, 0.032)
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


grid(
    87,
    121,
    lambda t, v: (skull(-0.047 + 0.306 * t, (v - 0.5) * tau), face, (v, t)),
    skin,
)
for s in sides:
    c = skin_at(s * 0.015, 0.06, 0.001)
    oval(c, X * 0.0052, Y * 0.0022, Z * 0.0022, shade, face, 11, 7)

    def lid(t, v, push=0):
        x = 0.018 + 0.049 * t
        width = max(0, sin(pi * t))
        z = 0.112 + 0.00084 * width + 0.0032 * t + 0.0069 * v * width**0.77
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
        y = 0.146 + sin(tau * u) * r * v / 0.0069
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0097, 0.00063), (black, 0.0059, 0.0011)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.478 - 0.048 * s, 0.449, 0.0017), 0.00112, face, glint)

    def brow(t):
        return skin_at(
            s * (0.011 + 0.068 * t),
            0.122 + 0.013 * sin(t * pi * 0.94) + 0.0051 * t,
            0.0027,
        )

    line(brow, lambda t: 0.0056 * sin(0.16 + 2.98 * t) ** 0.65, face, hair, 21, 7)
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
    e = head + X * 0.111 * s + Z * 0.078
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
    # The ears are bare.
    for j in range(3):

        def furrow(t):
            return skin_at(
                s * (0.018 + 0.052 * t),
                0.092 + 0.006 * t + 0.011 * (t - 0.38) ** 2 - 0.0037 * j,
                0.00037,
            )

        line(furrow, lambda t: 0.00061 * sin(t * pi), face, shade, 17, 5)
    for j in range(4):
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
    for i in range(11):
        p = skin_at(s * rand(0.031, 0.079), rand(0.057, 0.079), 0.00039)
        stud(p, rand(0.00047, 0.00123), face, shade)


def lips(t):
    return skin_at(
        0.081 * (t - 0.5),
        0.023 + 0.0014 * cos(9 * t) - 0.0053 * (2 * t - 1) ** 2,
        0.0029,
    )


for s in sides:
    grid(
        23,
        8,
        lambda t, v: (
            lips(t)
            + Z * s * v * (0.006 if s == 1 else 0.009) * sin(t * pi) ** 0.72
            + F * (0.0027 * sin(v * pi) - 0.003 * v),
            face,
            (t, v),
        ),
        rose,
        s == 1,
    )
line(lips, lambda t: 0.0014 * sin(pi * t) ** 0.66, face, crease, 19, 5)


def cap(t, a):
    z0 = 0.031 + 0.182 * g(abs(a), 0, 1.293) + 0.005 * sin(5 * a)
    z = z0 + (0.259 - z0) * t
    q = 0.008 + 0.002 * cos(32 * a - 7 * t)
    return skull(z, a) + V((sin(a) * q, -cos(a) * q, 0.009 + 0.003 * sin(t * pi)))


grid(39, 121, lambda t, v: (cap(t, (v - 0.5) * tau), face, (v, t)), hair)
# A broken side part swept over the temples, with hair cut above
# the collar and a second continuous surface following the jaw.
for j in range(181):
    a = rand(-pi, pi)
    s = 1 if a > 0.297 else -1
    bob = rand(0.12, 0.63)

    def wave(t):
        b = a + t * (1.338 * s - 0.251) + 0.117 * sin(12 * t + 6 * a) * sin(pi * t)
        return cap(bob * sin(t * pi) + 0.051 * cos(14 * t + a) * sin(t * pi), b) + V(
            (sin(b), -cos(b), 0.878)
        ) * (0.013 + 0.008 * sin(16 * t + 2 * a)) * sin(t * pi)

    line(
        wave,
        lambda t: 0.0047 * sin(t * pi) ** 0.61 + 0.00019,
        face,
        rng.choice([ash, hair, hair, silver]),
        23,
        5,
    )
for s in sides:
    for j in range(21):
        a = rand(0.119, 0.94)
        p = head + V((s * (0.092 + 0.017 * cos(a * 3)), 0.029 - 0.057 * a, 0.187))
        arc(
            [
                cap(0.19, s * a),
                p + Z * 0.043,
                p + X * s * 0.019 - Y * 0.038,
                p + X * s * 0.011 - Z * 0.052,
                p + X * s * 0.028 - Y * 0.016 - Z * (0.118 + 0.037 * a),
            ],
            lambda t: 0.0057 * (1 - t) ** 0.758,
            group(f"Lock.{s}"),
            hair if j % 4 else ash,
            23,
        )

    def beard(t, v):
        a = 1.56 * v
        h = 0.051 + 0.023 * v + 0.019 * g(v, 0.949, 0.137) - 0.054 * g(v, 0.076, 0.281)
        z = h * (1 - t) + (-0.042 + 0.031 * v) * t
        return skull(z, s * a) + V((s * sin(a), -cos(a), -0.634 * t)) * (
            0.001 + 0.006 * t + 0.0006 * sin(37 * a)
        )

    grid(23, 44, lambda t, v: (beard(t, v), face, (v, t)), hair, s == 1)
    for j in range(347):
        u = rand(0.002, 0.96)
        a = rand(0.002, 0.847)
        line(
            lambda t: beard(a + 0.147 * t, u + 0.027 * t) + F * 0.001,
            lambda t: 0.00169 * (1 - t) ** 0.7,
            face,
            rng.choice([hair, hair, ash, hair, silver]),
            6,
            4,
        )
    for j in range(51):
        z = rand(0.031, 0.048)
        dx = rand(-0.0008, 0.002)
        arc(
            [
                skin_at(s * dx, z, 0.0011),
                skin_at(s * 0.023, z - 0.006, 0.004),
                skin_at(s * 0.036, z - 0.012, 0.004),
                skin_at(s * 0.045, z - 0.032, 0.003),
            ],
            lambda t: 0.00198 * (1 - 0.91 * t),
            face,
            rng.choice([hair, hair, hair, ash]),
            13,
            5,
        )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.017 - 0.033 * t, 1.611 + 0.324 * t)),
    lambda t: 0.097 - 0.024 * sin(pi * t),
    body,
    skin,
    19,
    21,
)


def drape(t, v, s):
    z, x, y, d, a = profile(
        [
            (0.334, 0.391, 0.368, 0.03, 0.602),
            (0.706, 0.364, 0.384, 0.008, 0.523),
            (1.042, 0.268, 0.273, 0.004, 0.343),
            (1.293, 0.19, 0.177, 0.011, 0.024),
            (1.477, 0.209, 0.177, 0.008, 0.013),
            (1.682, 0.251, 0.169, -0.007, 0.057),
            (1.724, 0.182, 0.118, 0.003, 0.443),
            (1.769, 0.096, 0.091, -0.021, 0.441),
        ],
        t,
    )
    q = a + v * (pi + 0.024 - a)
    r = (
        0.009 * sin(6 * q + 8 * t)
        + 0.017 * sin(7 * q - 2 * t + s) * max(0, 1 - 2 * t)
        + 0.004 * sin(18 * q - 5 * t)
    )
    rag = max(0, 1 - 5 * t)
    return V(
        (
            s * (x + r) * sin(q),
            d - (y + r) * cos(q),
            z + rag * (0.041 * sin(3 * q) + 0.028 * cos(7 * q) + 0.017 * sin(37 * q)),
        )
    )


for s in sides:

    def wt(t):
        if t < 0.396:
            return mix(f"Coat.{s}", "Root", ease((t - 0.173) / 0.223))
        return mix("Root", "Chest", ease((t - 0.396) / 0.157))

    grid(39, 63, lambda t, v: (drape(t, v, s), wt(t), (v, t)), wool, s < 0)
    for v in (0.001, 0.029, 0.493, 0.843):
        line(lambda t: drape(t, v, s), 0.0041, wt, cloth, 38, 5)
    for j in range(71):
        v = j / 71
        a = drape(0, v, s)
        b = a + V((rand(-0.012, 0.012), 0.009, -rand(0.007, 0.073)))
        line(
            lambda t: a.lerp(b, t),
            lambda t: 0.0036 * (1 - 0.946 * t),
            wt(0),
            leather if j % 5 else gray,
            8,
            4,
        )
    for j in range(4):
        line(
            lambda t: drape(
                0.059 + 0.067 * j + 0.082 * sin(2.5 * t), 0.696 + 0.271 * t, s
            )
            + Y * 0.002,
            0.0034,
            wt(0.089 + 0.067 * j),
            cloth,
            24,
        )

    def collar(t, v):
        q = 0.309 + t * 2.934
        r = 0.119 + 0.097 * v + 0.027 * sin(q * 2)
        return V(
            (
                s * r * sin(q),
                -0.026 - r * 0.826 * cos(q),
                1.667 - 0.163 * cos(q) + v * (0.11 + 0.057 * sin(q * 2)),
            )
        )

    w = group(f"Lapels.{s}")
    grid(31, 9, lambda t, v: (collar(t, v), w, (t, v)), cloth, s < 0)
    for v in (0.894, 0.971):
        line(lambda t: collar(t, v), 0.0032, w, leather, 29, 5)
    for i in range(4):
        stud(drape(0.366 + i * 0.065, 0.014, s), 0.009, wt(0.366 + i * 0.065), gold, 9)
for j in range(4):
    line(
        lambda t: V(
            (
                (0.139 + 0.01 * j) * sin(t * tau),
                -0.032 - (0.119 + 0.013 * j) * cos(t * tau),
                1.813 - 0.029 * j - 0.067 * cos(t * tau) + 0.022 * sin(t * tau + j),
            )
        ),
        0.033,
        body,
        soot,
        39,
        9,
    )
for j in range(3):
    loop(V((0, 0, 1.219 + 0.024 * j)), X * 0.225, Y * 0.194, 0.021, hip, wood)


def sash(t, v):
    return path(
        [
            V((-0.206, 0.082, 1.197)),
            V((-0.171, -0.161, 1.248)),
            V((0.008, -0.214, 1.489)),
            V((0.184, -0.107, 1.731)),
            V((0.153, 0.113, 1.732)),
            V((-0.027, 0.207, 1.462)),
            V((-0.206, 0.082, 1.197)),
        ],
        t,
    ) + V((0.083, 0, -0.063)) * (v - 0.5)


def tie(t):
    return mix("Root", "Chest", ease((t - 0.122) / 0.207) * ease((0.916 - t) / 0.198))


grid(46, 8, lambda t, v: (sash(t, v), tie(t), (v, t)), leather)
for v in (0, 0.963):
    line(lambda t: sash(t, v), 0.005, tie, wood, 39, 5)
    for i in range(56):
        stud(sash(i / 56, v), 0.0029, tie(i / 56), gray, 5)
loop(
    sash(0.281, 0.491) + F * 0.009,
    (X - Z) * 0.039,
    (X + Z) * 0.032,
    0.006,
    tie(0.281),
    gold,
)


def volume(p, u, v, d, m):
    for s in sides:

        def at(t, q):
            a = tau * q
            r = 1 / (cos(a) ** 10 + sin(a) ** 10) ** 0.1
            return p + t * r * (u * cos(a) + v * sin(a)) + d * s

        grid(4, 33, lambda t, q: (at(t, q), w, (q, t)), m, s == 1)
    grid(8, 33, lambda t, q: (at(1, q) - d * 2 * t, w, (q, t)), leather)


w = group("Pack")
p = V((0.273, -0.182, 1.021))
for i in (-1, 1):
    arc(
        [p + X * 0.118 * i, p + Z * 0.192 + X * 0.067 * i, V((0.187, -0.113, 1.265))],
        0.026,
        w,
        wood,
    )
volume(p, X * 0.14, Z * 0.124, Y * 0.072, leather)
volume(p + F * 0.078 + Z * 0.049, X * 0.142, Z * 0.076, Y * 0.019, wood)
volume(p + F * 0.096, X * 0.017, Z * 0.061, Y * 0.008, leather)
loop(p + F * 0.113 - Z * 0.039, X * 0.028, Z * 0.014, 0.005, w, gold)
w = group("Tube")
p = V((0.182, -0.213, 1.302))
volume(p, X * 0.087, Z * 0.081, Y * 0.044, wood)
for j in range(4):
    a = p + X * (j - 0.987) * 0.041
    b = a + Z * (0.202 + 0.037 * sin(j * 1.6)) + X * (j - 1.5) * 0.031
    line(lambda t: a.lerp(b, t), 0.023, w, red if j % 2 else slate, 16, 11)
    ring(b, b - a, 0.023, w, gold, 0.003, 12)
    ring(b - Z * 0.028, b - a, 0.023, w, wood, 0.005, 12)
    stud(b, 0.021, w, soot, 9)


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
    pants = sleeve(a, k, 0.123, 0.119, w, wool if s == 1 else cloth)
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
    leg = sleeve(k, h, 0.093, 0.056, w, soot)
    for j in range(4):
        ring(k.lerp(h, 0.083 + 0.071 * j), h - k, 0.094 - 0.004 * j, w, wood, 0.014, 19)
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
    top = sleeve(a, k, 0.099, 0.106, w, wool)
    line(lambda v: top(0.901, v), 0.014, w, leather, 29)
    w = group(f"Forearm.{s}")
    fn = sleeve(k, h, 0.091, 0.064, w, wool)
    for j in range(4):
        line(
            lambda v: fn(0.064 + 0.071 * j + 0.024 * cos(v * tau + j * 1.3), v),
            0.013,
            w,
            wood if j % 2 else leather,
            26,
            7,
        )
    for j in range(3):
        line(
            lambda v: fn(0.816 + 0.062 * j, v),
            0.009,
            w,
            leather if j == 1 else cloth,
            23,
            5,
        )
    w = group(f"Hand.{s}")
    if s < 0:
        oval(h - Z * 0.048, X * 0.037, Y * 0.057, Z * 0.071, skin, w, 18, 12)
        for j in range(4):
            c = grip + Y * (0.024 * j - 0.036)
            arc(
                [
                    c - X * 0.021 + Z * 0.023,
                    c - X * 0.033 - Z * 0.024,
                    c + X * 0.009 - Z * 0.047,
                    c + X * 0.026 - Z * 0.009,
                ],
                0.013,
                w,
                skin,
                13,
                8,
            )
        arc(
            [
                grip + Z * 0.071,
                grip + X * 0.037 + Z * 0.034,
                grip + X * 0.026 - F * 0.039,
            ],
            0.015,
            w,
            skin,
            12,
            8,
        )
    else:
        # Place the heel of the hand behind the dial. The folded fingers
        # pass around its lower rim and the thumb rests outside the hinge.
        oval(
            h + F * 0.069 - Z * 0.018, X * 0.061, Y * 0.068, Z * 0.043, skin, w, 21, 11
        )
        for j in range(4):
            a = 0.021 * j - 0.029
            c = dial + X * a
            arc(
                [
                    c + Y * 0.066 - Z * 0.047,
                    c + Y * 0.013 - Z * 0.083,
                    c + F * 0.026 - Z * 0.076,
                    c + F * 0.038 - Z * 0.065,
                ],
                0.011,
                w,
                skin,
                16,
                8,
            )
            stud(c + F * 0.038 - Z * 0.065, 0.01, w, skin, 9)
        arc(
            [
                h + F * 0.049 + X * 0.042,
                dial + X * 0.078 + Y * 0.043,
                dial + X * 0.081 + F * 0.031,
                dial + X * 0.061 + F * 0.039,
            ],
            0.016,
            w,
            skin,
            17,
            9,
        )
w = group("Rope")
for j in range(6):
    c = grip + X * 0.011 * (j - 2.5)

    def rope(t):
        a = tau * t
        return (
            c
            + (Y * 0.971 - X * 0.24) * 0.126 * sin(a)
            + Z * 0.133 * (cos(a) - 1)
            + X * 0.002 * cos(31 * a)
        )

    line(rope, 0.009, w, wood, 79, 7)
    line(lambda t: rope(t) + X * 0.009, 0.0018, w, gray, 71, 4)
for j in range(3):
    p = grip - Z * 0.254 + X * 0.014 * j
    arc(
        [
            p,
            p + F * 0.029 - Z * 0.039,
            p + Y * 0.027 - Z * 0.154,
            p + Y * 0.013 - Z * (0.214 + 0.053 * j),
        ],
        0.008,
        group("Ends"),
        leather,
        16,
        7,
    )
# A two-piece bearing case with dark glass and an inset pivot.
for j, p in enumerate((dial, hinge + Z * 0.073)):
    w = group("Compass" if j == 0 else "Lid")
    oval(p, X * 0.079, Y * 0.026, Z * 0.079, wood, w, 32, 14)
    for r, d in ((0.079, 0.003), (0.071, 0.019), (0.066, 0.027)):
        loop(p + F * d, X * r, Z * r, 0.004, w, gold if d < 0.022 else rim, 36, 6)
    oval(p + F * 0.026, X * 0.066, Y * 0.006, Z * 0.066, pale if j else slate, w, 32, 9)
    for i in range(32):
        a = tau * i / 32
        d = X * cos(a) + Z * sin(a)
        line(
            lambda t: p
            + F * 0.032
            + d * (0.062 - (0.017 if i % 4 == 0 else 0.008) * t),
            0.0017,
            w,
            soot if j else rim,
            6,
            4,
        )
w = group("Compass")
line(lambda t: hinge + X * (t - 0.5) * 0.056, 0.009, w, gold, 8, 10)
w = group("Needle")
for s in sides:
    line(
        lambda t: dial + F * 0.035 + Z * s * 0.059 * t,
        lambda t: 0.006 * (1 - 0.976 * t),
        w,
        red if s == 1 else rim,
        12,
        7,
    )
stud(dial + F * 0.039, 0.008, w, rim)
c = dial + F * 0.046
stud(c, 0.008, group("Beam"), foam)
for j in range(8):
    v = X * cos(j * pi / 4) + Z * sin(j * pi / 4)
    w = group(f"Point.{j}")
    line(lambda t: c + v * 0.034 * t, lambda t: 0.003 * (1 - 0.961 * t), w, foam, 9, 6)
    stud(c + v * 0.034, 0.004, w, foam)
mesh.finish("A needle that knows the grave")


def pose(name, t, p, key, beat):
    def sign(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    read = sign(2, 15, 21, 38)
    swing = sign(14, 31, 34, 47)
    mark = sign(28, 43, 51, 71)
    send = sign(37, 48, 48, 63)
    back = sign(51, 68, 72, 84)
    hit = beat("Hit", 0.024, 0.178, 0.274, 0.628)
    wind = beat("Hit", 0.253, 0.571, 0.707, 0.964)
    chart = beat("Victory", 0.017, 0.247, 0.37, 0.574)
    hail = beat("Victory", 0.322, 0.559, 0.764, 0.957)
    low = beat("Yield", 0.061, 0.572)
    close = beat("Yield", 0.342, 0.954)
    off = V(
        (
            0.018 * cos(p)
            + 0.048 * walk * cos(p)
            + 0.087 * read
            - 0.117 * swing
            + 0.09 * mark
            - 0.067 * back
            - 0.114 * hit
            + 0.071 * wind
            - 0.081 * chart
            + 0.099 * hail
            - 0.128 * low,
            0.007 * sin(p)
            + 0.112 * read
            + 0.046 * swing
            - 0.197 * mark
            + 0.069 * back
            + 0.138 * hit
            - 0.044 * wind
            - 0.014 * chart
            + 0.082 * hail
            + 0.117 * low,
            -0.034
            - 0.016 * sin(p)
            - 0.076 * walk
            - 0.034 * walk * cos(2 * p)
            - 0.082 * read
            - 0.029 * swing
            - 0.139 * mark
            - 0.061 * back
            - 0.109 * hit
            - 0.118 * wind
            - 0.094 * chart
            + 0.011 * hail
            - 0.206 * low
            - 0.119 * close,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.237 * F * cos(phase) + 0.124 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.29 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Coat.{s}",
            Q(
                Y,
                -s
                * (
                    0.067
                    + 0.027 * cos(phase)
                    + 0.166 * walk
                    + 0.132 * read
                    + 0.227 * mark
                    + 0.198 * hit
                    + 0.219 * hail
                    + 0.377 * low
                ),
            )
            @ Q(
                X,
                0.033 * sin(phase)
                - 0.119 * walk
                - 0.269 * walk * cos(phase)
                - 0.129 * read
                + 0.039 * mark
                - 0.107 * back
                - 0.206 * hit
                - 0.123 * chart
                - 0.296 * low
                - 0.157 * close,
            ),
            Z
            * (
                0.072 * walk + 0.054 * mark + 0.061 * wind + 0.112 * low + 0.106 * close
            ),
        )
        key(
            f"Lock.{s}",
            Q(
                X,
                0.038 * cos(2 * p + s)
                + 0.087 * walk
                - 0.118 * swing
                + 0.144 * mark
                - 0.14 * back
                + 0.167 * hit
                - 0.108 * chart
                + 0.169 * close,
            ),
        )
        key(
            f"Lapels.{s}",
            Q(
                Y,
                s
                * (
                    0.021 * sin(p + s)
                    + 0.052 * walk
                    - 0.047 * read
                    + 0.078 * mark
                    + 0.062 * hit
                    + 0.066 * hail
                    - 0.086 * close
                ),
            ),
        )
    key(
        "Pack",
        Q(
            X,
            -0.039
            + 0.057 * sin(p)
            - 0.218 * walk * cos(p)
            - 0.141 * read
            + 0.093 * mark
            - 0.206 * hit
            - 0.187 * chart
            - 0.297 * low,
        ),
    )
    key(
        "Tube",
        Q(
            Y,
            0.041 * cos(p)
            + 0.077 * walk
            + 0.112 * read
            - 0.133 * mark
            + 0.107 * hit
            - 0.092 * hail
            + 0.178 * close,
        ),
    )
    bend = Q(
        Z,
        -0.041
        + 0.071 * cos(p)
        + 0.152 * walk * cos(p)
        - 0.323 * read
        - 0.521 * swing
        + 0.387 * mark
        - 0.31 * back
        - 0.483 * hit
        + 0.319 * wind
        + 0.342 * chart
        - 0.433 * hail
        - 0.291 * close,
    ) @ Q(
        X,
        0.047
        + 0.027 * sin(p)
        + 0.117 * walk
        + 0.21 * read
        - 0.198 * swing
        + 0.27 * mark
        - 0.171 * back
        - 0.37 * hit
        + 0.342 * wind
        + 0.249 * chart
        - 0.139 * hail
        + 0.587 * close,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.143
            + 0.178 * cos(p)
            - 0.133 * walk * cos(p)
            + 0.587 * read
            + 0.334 * swing
            - 0.472 * mark
            + 0.244 * back
            + 0.573 * hit
            - 0.262 * wind
            - 0.521 * chart
            + 0.652 * hail
            + 0.371 * low,
        )
        @ Q(
            X,
            -0.071
            + 0.044 * cos(p)
            - 0.084 * walk
            + 0.334 * read
            - 0.17 * swing
            - 0.216 * mark
            + 0.194 * back
            + 0.097 * hit
            + 0.211 * wind
            + 0.391 * chart
            - 0.199 * hail
            + 0.397 * close,
        ),
    )
    # The compass hand sweeps left across the chest, then presents the
    # bearing at arm's length. The needle settles only at full extension.
    a, k, h = arms[1]
    start = chest + bend @ (a - chest)
    goal = h + V(
        (
            0.042 * cos(p)
            + 0.058 * walk
            - 0.313 * read
            - 0.524 * swing
            - 0.37 * mark
            + 0.119 * back
            + 0.133 * hit
            - 0.274 * wind
            - 0.396 * chart
            - 0.118 * hail
            + 0.087 * low,
            0.041 * sin(p)
            + 0.087 * walk * cos(p)
            + 0.023 * read
            + 0.047 * swing
            - 0.288 * mark
            - 0.031 * back
            + 0.128 * hit
            + 0.012 * chart
            + 0.043 * hail
            + 0.114 * close,
            0.026 * cos(p)
            - 0.133 * walk
            + 0.153 * read
            + 0.329 * swing
            + 0.11 * mark
            - 0.191 * back
            - 0.273 * hit
            - 0.168 * wind
            + 0.129 * chart
            + 0.69 * hail
            - 0.436 * low,
        )
    )
    v = goal - start
    goal -= v.normalized() * max(0, v.length - (a - k).length - (h - k).length + 0.001)
    hi, lo, slide = solve(a, k, h, start, goal, X * 0.793 + Y * 0.427 - Z)
    key("Arm.1", bend.inverted() @ hi)
    key("Forearm.1", hi.inverted() @ lo)
    hand = Q(
        Z,
        0.084 * sin(p)
        + 0.119 * walk
        - 0.473 * read
        - 0.627 * swing
        + 0.169 * mark
        - 0.226 * back
        + 0.466 * hit
        - 0.219 * chart
        + 0.336 * hail
        + 0.337 * close,
    ) @ Q(
        X,
        0.078 * cos(p)
        + 0.218 * walk
        - 0.837 * read
        - 0.219 * swing
        - 0.097 * mark
        + 0.383 * back
        + 0.718 * hit
        - 0.981 * chart
        - 0.233 * hail
        + 0.917 * close,
    )
    key("Hand.1", lo.inverted() @ hand)
    key("Compass", Q())
    key(
        "Lid",
        Q(
            X,
            0.091
            + 0.063 * sin(p)
            + 0.238 * walk
            + 0.193 * read
            + 0.657 * swing
            - 0.071 * mark
            + 0.474 * back
            + 1.457 * hit
            + 0.294 * chart
            - 0.087 * hail
            + 2.546 * close,
        ),
    )
    key(
        "Needle",
        Q(
            Y,
            0.63 * sin(p)
            + 1.39 * walk * cos(p)
            - 2.191 * read
            + 2.517 * swing
            - 0.127 * mark
            + 1.393 * back
            - 2.19 * hit
            + 1.941 * chart
            - 0.087 * hail
            + 2.319 * close,
        ),
    )
    origin = goal + off + hand @ (dial + F * 0.046 - h)
    target = V((0, -2.294, 1.481))
    key(
        "Beam",
        hand.inverted().slerp(Q(), 1 - send),
        hand.inverted() @ ((target - origin) * send),
    )
    for j in range(8):
        a = j * pi / 4
        key(
            f"Point.{j}",
            Q(
                Y,
                0.039 * sin(3 * p + j)
                + 0.062 * walk
                + 0.039 * read
                - 0.076 * mark
                + 0.04 * hit
                + 0.091 * chart
                - 0.058 * close,
            ),
            (X * cos(a) + Z * sin(a)) * (0.241 if j % 2 else 0.314) * send,
        )
    upper = Q(
        Y,
        0.079
        + 0.064 * sin(p)
        + 0.113 * walk
        + 0.384 * read
        + 0.783 * swing
        + 0.531 * mark
        + 0.276 * back
        + 0.431 * hit
        + 0.227 * chart
        + 0.894 * hail
        + 0.243 * close,
    ) @ Q(
        X,
        0.078 * cos(p)
        - 0.412 * walk * cos(p)
        - 0.262 * read
        + 0.191 * swing
        - 0.197 * mark
        - 0.423 * back
        + 0.276 * hit
        - 0.577 * wind
        - 0.491 * chart
        - 0.61 * hail
        - 0.261 * close,
    )
    fore = Q(
        X,
        -0.077
        + 0.049 * sin(p)
        - 0.114 * walk
        - 0.213 * read
        - 0.491 * swing
        - 0.471 * mark
        - 0.187 * back
        - 0.192 * hit
        - 0.63 * wind
        - 0.439 * chart
        - 0.321 * hail
        - 0.484 * low,
    )
    wrist = Q(
        Z,
        0.079 * sin(p)
        + 0.296 * walk
        + 0.383 * read
        - 0.274 * mark
        + 0.334 * hit
        - 0.351 * chart
        + 0.443 * low,
    )
    key("Arm.-1", upper)
    key("Forearm.-1", fore)
    key("Hand.-1", wrist)
    key(
        "Rope",
        (bend @ upper @ fore @ wrist).inverted()
        @ Q(
            X,
            0.143 * sin(p)
            + 0.497 * walk * cos(p)
            - 0.18 * read
            + 0.288 * swing
            - 0.413 * mark
            + 0.197 * back
            + 0.274 * hit
            - 0.294 * chart
            + 0.39 * low,
        ),
    )
    key(
        "Ends",
        Q(
            Y,
            0.144 * cos(p)
            + 0.26 * walk
            - 0.218 * swing
            + 0.387 * mark
            - 0.23 * hit
            + 0.288 * hail
            + 0.363 * low,
        ),
    )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
