"""Hobbis Wax. In the Wolf’s Print.
Blender 4.3.2 -- hobbiswax.py -- hobbis_wax/model.glb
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
rng = random.Random(65987)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Hobbis Wax", bpy.data.armatures.new("Black wax"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.129, 1.694))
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
    a = V((0.239 * s, -0.022, 1.497))
    k = V((-0.383, -0.14, 1.218)) if s < 0 else V((0.406, -0.165, 1.224))
    h = V((-0.444, -0.487, 1.087)) if s < 0 else V((0.439, -0.501, 1.467))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    joint(f"Coat.{s}", X * 0.156 * s + Z * 1.102, X * 0.287 * s + Z * 0.421, "Root")
    joint(f"Sleeve.{s}", k, k - Z * 0.378, f"Arm.{s}")
    joint(
        f"Script.{s}",
        V((s * 0.179, -0.21, 1.386)),
        V((s * 0.187, -0.271, 1.08)),
        "Chest",
    )
    joint(
        f"Roll.{s}", V((s * 0.195, 0.274, 1.509)), V((s * 0.206, 0.403, 1.148)), "Chest"
    )
palm = arms[1][2] + Z * 0.107
digits = []
for j in range(5):
    p = palm + X * (0.052 * (j - 2)) + Z * (0.093 - 0.012 * (j - 2.4) ** 2)
    q = p + X * (0.047 * (j - 2)) + Z * (0.226 - 0.024 * (j - 2.1) ** 2)
    digits.append((p, q))
    joint(f"Digit.{j}", p, p.lerp(q, 0.286), "Hand.1")
    joint(f"Drip.{j}", q, q - Z * 0.07, f"Digit.{j}")
for s in sides:
    e = palm + F * 0.054 + Z * 0.047 * s
    joint(f"Eye.{s}", e, e + F * 0.039, "Hand.1")
seal = palm + F * 0.073
joint("Print", seal, seal + F * 0.081, "Hand.1")
joint("Halo", head + Z * 0.184, head + F * 0.195 - Z * 0.039, "Head")
joint("Medal", V((0, -0.247, 1.236)), V((0, -0.263, 0.984)), "Chest")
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
            if label == "Paraffin":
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
    "Paraffin", (0.474, 0.324, 0.208), 0.034, 0.519, cloth="linen"
)
shade = surface("Dark ochre", (0.148, 0.062, 0.036))
rose = surface("Beetle lake", (0.196, 0.037, 0.023), 0.261, 0.381)
black = surface("Sealed pitch", (0.003, 0.001, 0.002), 0.365, 0.203)
void = surface("Rictus", (0.0002, 0.00012, 0.00032), 0, 0.971)
bone = surface("Amber teeth", (0.449, 0.336, 0.162), 0.084, 0.374)
hair = surface("Calcified hair", (0.384, 0.246, 0.139), 0.122, 0.615)
rim = surface("Distressed gold", (0.447, 0.239, 0.082), 0.799, 0.301)
gold = surface("Nine carat", (0.264, 0.122, 0.036), 0.806, 0.362, cloth="iron")
rust = surface("Iron scale", (0.166, 0.063, 0.029), 0.544, 0.419)
iron = surface("Kiln slag", (0.049, 0.023, 0.013), 0.69, 0.354, cloth="iron")
chain = surface("Split link", (0.098, 0.062, 0.037), 0.697, 0.34)
gray = surface("Dust on ash", (0.07, 0.039, 0.022), 0.091, 0.734)
soot = surface("Coals", (0.014, 0.008, 0.003), 0.29, 0.584)
wool = surface("Cinder velvet", (0.019, 0.012, 0.009), 0.093, 0.789, cloth="linen")
silk = surface("Exorcist", (0.204, 0.018, 0.012), 0.127, 0.568, cloth="linen")
wood = surface("Stamp stock", (0.071, 0.019, 0.012), 0.204, 0.44)
paper = surface("Discharge note", (0.333, 0.216, 0.121), 0.041, 0.74, cloth="linen")
ink = surface("Gall ink", (0.08, 0.029, 0.009))
sealwax = surface("Scarlet seal", (0.319, 0.013, 0.003), 0.203, 0.243)
wax = surface("Living wax", (0.466, 0.033, 0.013), 0.187, 0.307, cloth="iron")
red = surface("Old wound", (0.084, 0.004, 0.001), 0.129, 0.333)
iris = surface("Soul fire", (0.976, 0.369, 0.007), 0.149, 0.292, 1.952)
glint = surface("Eye of the pit", (0.969, 0.638, 0.049), 0.084, 0.311, 3.18)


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
        (-0.067, 0.002, 0.001, 0.15),
        (-0.049, 0.027, 0.038, 0.087),
        (-0.018, 0.053, 0.061, 0.062),
        (0.011, 0.071, 0.089, 0.044),
        (0.049, 0.087, 0.106, 0.007),
        (0.094, 0.111, 0.132, -0.003),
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
        0.019 * g(x, 0, 0.021) * g(z, -0.031, 0.023)
        + 0.014 * g(a, 0.01, 0.026) * g(z, 0.022, 0.026)
        + 0.027 * g(a, 0.064, 0.025) * g(z, 0.084, 0.018)
        - 0.022 * g(a, 0.073, 0.024) * g(z, 0.051, 0.016)
        - 0.018 * g(a, 0.04, 0.021) * g(z, 0.111, 0.016)
        + 0.022 * g(a, 0.034, 0.023) * g(z, 0.142, 0.013)
        + 0.008 * g(x, 0, 0.019) * g(z, 0.129, 0.027)
        + 0.041 * g(x, 0, 0.012) * g(z, 0.099, 0.044)
        + 0.023 * g(x, 0, 0.016) * g(z, 0.071, 0.013)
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


grid(
    87,
    121,
    lambda t, v: (skull(-0.067 + 0.326 * t, (v - 0.5) * tau), face, (v, t)),
    skin,
)
for s in sides:
    # Pitch-flooded sockets with separate lower streams.
    oval(
        skin_at(s * 0.014, 0.061, 0.002),
        X * 0.0064,
        Y * 0.004,
        Z * 0.003,
        shade,
        face,
        11,
        7,
    )
    for j in range(4):

        def wrinkle(t):
            return skin_at(
                s * (0.012 + 0.054 * t),
                0.133 + 0.018 * sin(t * pi) + 0.006 * j + 0.0021 * sin(13 * t + j),
                0.00034,
            )

        line(wrinkle, lambda t: 0.00092 * sin(t * pi), face, shade, 16, 5)
        line(
            lambda t: wrinkle(t) + Z * 0.0021,
            lambda t: 0.0018 * sin(t * pi),
            face,
            skin,
            16,
            5,
        )

    def socket(t, q):
        a = q * tau
        x = s * (0.046 + 0.037 * t * cos(a))
        z = 0.11 + 0.028 * t * sin(a) + 0.009 * t * cos(a)
        return skin_at(x, z, 0.003 + 0.023 * (1 - t * t))

    grid(10, 33, lambda t, q: (socket(t, q), face, (t, q)), black, s < 0)
    for j in range(3):
        line(
            lambda t: socket((0.566 + 0.17 * j) * sin(pi * t), t * 0.5),
            0.0024,
            face,
            soot,
            18,
            5,
        )
    for i in range(12):
        p = socket(0.871, i / 24)
        arc(
            [p, p + Z * 0.009 + F * 0.002, p + Z * rand(0.014, 0.029) + X * 0.006 * s],
            lambda t: 0.004 * (1 - t),
            face,
            black,
            7,
            5,
        )
    for j in range(4):
        x = 0.021 + 0.0161 * j
        length = (0.046, 0.073, 0.114, 0.067)[j] - 0.009 * s

        def streak(t):
            z = 0.109 - length * t
            width = breadth(z)[0]
            return skin_at(
                min(0.904 * width, x + 0.011 * t + 0.003 * sin(t * 7)) * s,
                z,
                0.002 + 0.011 * (1 - t) ** 8,
            )

        line(
            streak,
            lambda t: (0.0058 - 0.0044 * t) * (0.98 + 0.142 * sin(t * 23)),
            face,
            black,
            23,
            6,
        )
        oval(streak(1), X * 0.003, Y * 0.003, Z * 0.0056, black, face, 8, 6)
    for j in range(3):
        line(
            lambda t: skin_at(
                (0.023 + 0.033 * t + 0.006 * j) * s,
                0.065 - 0.057 * t + 0.0023 * sin(t * 7),
                0.00063,
            ),
            lambda t: 0.00087 * sin(t * pi),
            face,
            shade,
            17,
            5,
        )
for j in range(8):
    x = 0.006 * (j - 3.5)
    line(
        lambda t: skin_at(
            x * (1 - t * 0.73), -0.012 - 0.046 * t + 0.0021 * cos(j), 0.00031
        ),
        lambda t: 0.00087 * sin(t * pi),
        face,
        shade,
        15,
        5,
    )


def grin(t, q):
    x = 0.113 * (t - 0.5)
    z = 0.011 + 0.027 * (2 * t - 1) ** 2 + sin(t * pi) ** 0.681 * 0.019 * (2 * q - 1)
    return skin_at(x, z, 0.006 + 0.004 * sin(pi * t))


grid(47, 15, lambda t, q: (grin(t, q), face, (t, q)), void)
for i in range(15):
    t = 0.073 + 0.061 * i
    for sign in sides:
        p = grin(t, 0.954 if sign > 0 else 0.04) + F * 0.001
        l = (0.021 if sign > 0 else 0.013) * sin(pi * t) ** 0.71 * rand(0.819, 1.093)
        line(
            lambda v: p - Z * l * v * sign + X * 0.0012 * sin(3 * v + i),
            lambda t: 0.0032 * (1 - 0.931 * t**1.59),
            face,
            bone,
            7,
            6,
        )
for j in (0, 1):
    line(
        lambda t: grin(t, j) + F * 0.002,
        lambda t: 0.0042 * sin(pi * t) ** 0.5,
        face,
        rose,
        39,
        7,
    )
    line(
        lambda t: grin(t, j) + Z * 0.006 * (2 * j - 1),
        lambda t: 0.0047 * sin(pi * t) ** 0.5,
        face,
        skin,
        39,
        5,
    )


# Pointed cap, old punched iron and fine dust along each scallop.
def mitre(t, q):
    a = tau * q
    r = 0.144 * (1 - t) ** 0.924 + 0.004
    return head + V(
        (
            r * sin(a) - 0.098 * t * t * t,
            0.033 + 0.076 * t - 1.174 * r * cos(a),
            0.081 + 0.536 * t + 0.089 * max(0, cos(a)) ** 3 * (1 - t),
        )
    )


grid(37, 52, lambda t, q: (mitre(t, q), face, (q, t)), iron)
for j in range(13):
    line(
        lambda t: mitre(t, j / 13),
        lambda t: 0.004 * (1 - 0.681 * t),
        face,
        gold if j % 3 == 0 else rust,
        29,
    )
line(lambda q: mitre(0, q), 0.007, face, gold, 48)
for j in range(5):
    for i in range(6):
        t = 0.073 + 0.137 * i
        q = (j - 2.5) / 13

        def relief(u):
            a = tau * u
            d = 1 + 0.234 * cos(4 * a)
            return mitre(
                t + 0.039 * (1 - 0.59 * t) * cos(a) * d, q + 0.022 * sin(a) * d
            )

        line(relief, 0.0022, face, rust, 18, 5)
        stud(mitre(t, q), 0.012 * (1 - t), face, soot)
for s in sides:
    points = [
        head + V((s * x, y, z))
        for x, y, z in (
            (0.096, 0.027, 0.243),
            (0.162, 0.024, 0.303),
            (0.207, 0.04, 0.392),
            (0.261, 0.081, 0.41),
            (0.353, 0.109, 0.331),
            (0.334, 0.114, 0.207),
            (0.318, 0.136, 0.155),
            (0.341, 0.144, 0.119),
        )
    ]

    def horn(t, q):
        u = (
            path(points, min(1, t + 0.005)) - path(points, max(0, t - 0.005))
        ).normalized()
        right = u.cross(Y).normalized()
        back = right.cross(u)
        return path(points, t) + (right * cos(q * tau) + back * sin(q * tau)) * (
            0.071 * (1 - t) ** 1.19 + 0.0012
        ) * (0.968 + 0.076 * cos(139 * t + 4 * q))

    grid(103, 17, lambda t, q: (horn(t, q), face, (q, t)), soot)
    for j in range(22):
        line(
            lambda q: horn(0.052 + 0.041 * j, q),
            lambda q: 0.0044 * (1 - 0.039 * j),
            face,
            iron,
            17,
            5,
        )
    for i in range(3):
        line(
            lambda t: horn(t, i / 3 + 0.06 * sin(18 * t)),
            lambda t: 0.00113 * (1 - t),
            face,
            rust,
            37,
            4,
        )
    for i in range(9):
        x = s * (0.095 + 0.0047 * i)

        def lock(t):
            return head + V(
                (
                    x + 0.008 * sin(12 * t + i),
                    0.007 * i - 0.047 - 0.012 * cos(11 * t),
                    0.104 - (0.26 + 0.07 * sin(i)) * t,
                )
            )

        line(lock, lambda t: 0.009 * (1 - 0.872 * t**2), face, hair, 24, 7)


def links(points, n, w, r=0.013):
    for i in range(n):
        t = (i + 0.5) / n
        u = (path(points, t + 0.001) - path(points, t - 0.001)).normalized()
        v = u.cross(F).normalized()
        loop(
            path(points, t),
            u * r * 1.34,
            (v if i % 2 == 0 else u.cross(v)) * 0.73 * r,
            0.0031,
            w,
            chain,
            12,
            4,
        )


w = group("Halo")
c = head - Z * 0.114 + F * 0.063
for s in sides:
    links([head + X * s * 0.147 + Z * 0.236, c + X * s * 0.238], 14, w)
for j in range(3):
    loop(
        c + Z * (j - 1) * 0.012,
        X * 0.239,
        Y * 0.23,
        0.0078,
        w,
        iron if j == 1 else rust,
        46,
    )
for i in range(21):
    stud(
        c + X * 0.244 * cos(i * tau / 21) + Y * 0.236 * sin(i * tau / 21),
        0.0068,
        w,
        rim,
    )
line(lambda t: c + F * 0.231 - Z * 0.089 * t, lambda t: 0.019 * (1 - t), w, gold, 8, 9)


# A short coif beneath the mitre covers the nape between hair locks.
def coif(t, q):
    a = 0.904 + 4.475 * q
    r = 0.137 - 0.015 * t + 0.007 * cos(18 * a)
    return head + V(
        (
            r * sin(a),
            0.019 - r * cos(a),
            0.156 * t - 0.159 * (1 - t) + 0.009 * sin(13 * a),
        )
    )


grid(22, 46, lambda t, q: (coif(t, q), face, (q, t)), wool)
for j in range(16):
    line(lambda t: coif(t, j / 15), 0.0047, face, gray, 22, 5)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.039 - 0.094 * t, 1.474 + 0.289 * t)),
    lambda t: 0.126 - 0.049 * t + 0.009 * cos(33 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.228) / 0.635)),
    hair,
    32,
    21,
)


def cope(t, q):
    a = tau * q
    z, x, y, d = profile(
        [
            (1.017, 0.309, 0.221, 0.027),
            (1.241, 0.253, 0.209, 0.014),
            (1.412, 0.291, 0.232, 0),
            (1.51, 0.354, 0.248, 0.036),
            (1.58, 0.302, 0.211, 0.073),
            (1.638, 0.217, 0.172, 0.077),
            (1.694, 0.102, 0.091, 0.046),
        ],
        t,
    )
    r = 0.013 * sin(19 * a + 4 * t) + 0.008 * sin(16 * t + 11 * a)
    return V(
        (
            (x + r) * sin(a),
            d - (y + r) * cos(a),
            z
            + 0.024 * cos(13 * a) * max(0, 1 - 5 * t)
            - 0.22 * t * t * max(0, cos(a)) ** 3,
        )
    )


def binding(t):
    return mix("Root", "Chest", ease((t - 0.017) / 0.188))


grid(33, 68, lambda t, q: (cope(t, q), binding(t), (q, t)), wool)
for j in range(4):
    line(
        lambda q: cope(0.63 + 0.102 * j + 0.041 * cos(3 * tau * q + 1.1 * j), q),
        0.016,
        body,
        soot,
        66,
        6,
    )
for j in range(16):
    line(
        lambda t: cope(t, j / 16 + 0.017 * sin(9 * t + j)), 0.0046, binding, gray, 34, 5
    )


def paw(c, u, v, r, w, m):
    n = u.cross(v).normalized()
    oval(c - v * 0.015 * r, u * 0.036 * r, v * 0.023 * r, n * 0.007 * r, m, w, 14, 7)
    oval(c + v * 0.002 * r, u * 0.019 * r, v * 0.015 * r, n * 0.006 * r, m, w, 9, 5)
    for j in (-1.5, -0.5, 0.5, 1.5):
        p = c + u * (j * 0.024 * r) + v * ((0.046 - 0.009 * j * j) * r)
        oval(p, u * 0.009 * r, v * 0.013 * r, n * 0.007 * r, m, w, 10, 6)
        line(
            lambda t: p + v * r * (0.014 + 0.012 * t),
            lambda t: 0.0034 * r * (1 - t),
            w,
            m,
            6,
            5,
        )


def seal_at(c, w, r=1):
    oval(c, X * 0.059 * r, Y * 0.012 * r, Z * 0.064 * r, sealwax, w, 19, 8)
    loop(c + F * 0.011 * r, X * 0.049 * r, Z * 0.053 * r, 0.005 * r, w, wax, 22)
    paw(c + F * 0.013 * r, X, Z, 0.667 * r, w, red)
    line(
        lambda t: c + X * 0.007 * r - Z * r * (0.043 + 0.063 * t),
        lambda t: 0.0061 * r * (1 - 0.78 * t),
        w,
        sealwax,
        9,
    )
    stud(c + X * 0.007 * r - Z * 0.106 * r, 0.0041 * r, w, wax)


for s in sides:

    def robe(t, q):
        a = 0.061 + 3.106 * q + 0.032 * sin(t * 6)
        r = 0.017 * sin(18 * a - 6 * t) + 0.019 * cos(12 * a + 4 * t)
        f = 0.5 + 0.32 * cos(17 * a) + 0.16 * sin(41 * a)
        return V(
            (
                s * (0.27 + 0.252 * t + r) * sin(a),
                -(0.212 + 0.243 * t + r) * cos(a) + 0.105 * t * t,
                1.173 - t * (0.916 + 0.104 * f * t - 0.091 * max(0, cos(a)) ** 6),
            )
        )

    def fabric(t):
        return mix("Root", f"Coat.{s}", ease(t / 0.273))

    grid(31, 94, lambda t, q: (robe(t, q), fabric(t), (q, t)), wool, s < 0)
    grid(
        28,
        70,
        lambda t, q: (robe(t, q) * 0.973 - Z * 0.018 * t, fabric(t), (q, t)),
        silk,
        s > 0,
    )
    for j in range(18):
        q = j / 18
        line(
            lambda t: robe(t, q + 0.009 * sin(13 * t + j)), 0.0038, fabric, gray, 33, 5
        )
        for i in range(3):
            d = rand(0.014, 0.057)
            p = robe(1, q + 0.016 * i)
            line(
                lambda t: p - Z * d * t + X * 0.006 * sin(11 * t),
                lambda t: 0.0039 * (1 - t),
                group(f"Coat.{s}"),
                soot,
                9,
                4,
            )
    w = group(f"Script.{s}")
    for j in range(3):

        def rag(t, q):
            return V(
                (
                    s
                    * (
                        0.138
                        + 0.061 * j
                        + 0.047 * (q - 0.5)
                        + 0.049 * t
                        + 0.014 * cos(9 * t + 3 * j)
                    ),
                    -0.224
                    - 0.167 * t
                    + 0.018 * cos(14 * t + 3 * j)
                    + 0.007 * sin(12 * q),
                    1.454
                    - t
                    * (
                        0.719
                        + 0.183 * sin(4 * j + 0.1 * s)
                        + 0.063 * sin(29 * q) * t * t
                    ),
                )
            )

        def stitch(t):
            return mix("Chest", f"Script.{s}", ease(t / 0.19))

        grid(35, 11, lambda t, q: (rag(t, q), stitch(t), (q, t)), paper)
        c = rag(0.014, 0.5)
        center = V((s * 0.173, 0.041, 1.501))
        stud(c, 0.022, body, rust)
        line(lambda t: center.lerp(c, t), lambda t: 0.026 - 0.011 * t, body, iron, 6, 8)
        line(lambda t: rag(0.016, t), 0.005, body, gold, 7, 5)
        for i in range(8):
            line(
                lambda t: rag(
                    0.146 + 0.048 * i + 0.005 * sin(14 * t + i), 0.193 + 0.539 * t
                )
                + F * 0.0017,
                0.0014,
                stitch(0.146 + 0.048 * i),
                ink,
                11,
                4,
            )
        if j == 1:
            seal_at(rag(0.187, 0.516) + F * 0.009, w, 0.689)

        def back(t, q):
            return V(
                (
                    s
                    * (0.143 + 0.064 * j + 0.052 * (q - 0.5) + 0.021 * cos(t * 11 + j)),
                    0.274 + 0.216 * t + 0.008 * sin(12 * q),
                    1.558 - t * (0.797 + 0.073 * j + 0.061 * sin(16 * q) * t),
                )
            )

        def fold(t):
            return mix("Chest", f"Roll.{s}", ease((t - 0.14) / 0.21))

        grid(23, 12, lambda t, q: (back(t, q), fold(t), (q, t)), paper, s > 0)
        c = back(0.021, 0.5)
        center = V((s * 0.184, 0.116, 1.542))
        line(lambda t: center.lerp(c, t), lambda t: 0.036 - 0.014 * t, body, iron, 9, 9)
        line(lambda t: back(0.01, t), 0.0057, body, gold, 7, 6)
        stud(c + Y * 0.007, 0.016, body, rim)
        p = back(0.113, 0.47) + Y * 0.016
        oval(p, X * 0.043, Y * 0.018, Z * 0.049, sealwax, body, 12, 7)
        paw(p + Y * 0.016, -X, Z, 0.658, body, red)
    links(
        [
            V((s * 0.273, -0.186, 1.483)),
            V((s * 0.174, -0.259, 1.312)),
            V((0, -0.248, 1.236)),
        ],
        16,
        body,
    )
    links(
        [
            V((s * 0.219, -0.251, 1.35)),
            V((s * 0.134, -0.316, 1.013)),
            V((0, -0.38, 0.768)),
        ],
        21,
        w,
    )
    seal_at(V((s * 0.134, -0.338, 1.013)), w, 0.841)
w = group("Medal")
p = V((0, -0.272, 1.127))
for axis, b, m in ((Z, 0.128, X), (X, 0.073, Z)):
    c = p if axis == Z else p - Z * 0.057
    line(
        lambda t: c + axis * (2 * t - 1) * b,
        lambda t: 0.016 + 0.006 * cos(t * tau),
        w,
        gold,
        13,
        8,
    )
    for s in sides:
        line(
            lambda t: c
            + axis * b * (2 * t - 1)
            + b * 0.0 * Z
            + m * 0.014 * s
            + F * 0.013,
            0.0027,
            w,
            rim,
            13,
            4,
        )
        stud(c + axis * b * s, 0.022, w, rim, 10)
seal_at(V((0, -0.389, 0.759)), group("Script.1"), 1.066)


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
    sleeve(a, k, 0.109, 0.091, w, wool)
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.093, 0.061, w, wood)
    for i in range(6):
        ring(
            k.lerp(h, 0.297 + 0.133 * i), k - h, 0.084 - 0.004 * i, w, chain, 0.009, 19
        )
    w = group(f"Foot.{s}")
    ahead = (F + 0.286 * s * X).normalized()
    right = Z.cross(ahead)

    def shoe(t, v):
        d, x, z, r = profile(
            [
                (-0.08, 0.001, 0.058, 0.001),
                (-0.073, 0.05, 0.097, 0.095),
                (0.006, 0.069, 0.113, 0.113),
                (0.087, 0.066, 0.083, 0.074),
                (0.164, 0.063, 0.056, 0.056),
                (0.213, 0.049, 0.049, 0.044),
                (0.298, 0.021, 0.034, 0.021),
                (0.364, 0.001, 0.042, 0.001),
            ],
            t,
        )
        return (
            h
            + ahead * d
            + right * x * cos(v * tau)
            + Z * (max(0.0004, z + r * sin(v * tau)) - 0.166)
        )

    grid(29, 22, lambda t, v: (shoe(t, v), w, (v, t)), iron)
    for j in range(5):
        line(
            lambda v: shoe(0.311 + j * 0.104 + 0.027 * sin(v * pi), 0.5 * v),
            0.0048,
            w,
            rust,
            18,
        )
    oval(
        h + ahead * 0.057 - Z * 0.153,
        ahead * 0.127,
        right * 0.066,
        Z * 0.0124,
        soot,
        w,
        23,
        8,
    )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.139, 0.104, w, wool)
    oval(a, X * 0.152, Y * 0.158, Z * 0.145, wool, w, 22, 13)
    for i in range(4):
        ring(a.lerp(k, 0.153 + 0.159 * i), k - a, 0.149 - 0.007 * i, w, soot, 0.021, 21)
    top = group(f"Sleeve.{s}")

    def rag(t, v):
        a = tau * v
        r = 0.122 + 0.024 * sin(13 * a + 7 * t) + 0.084 * t
        return k + V(
            (
                r * cos(a) + 0.068 * s * t,
                r * sin(a) + 0.063 * t,
                -t * (0.741 + 0.091 * cos(5 * a) + 0.072 * sin(19 * a) * t + 0.041 * s),
            )
        )

    grid(21, 63, lambda t, v: (rag(t, v), top, (t, v)), wool)
    for j in range(5):

        def lining(t, v):
            return rag(t, (j + 0.817 * v) / 5) + V(
                (
                    0.012 * cos(tau * (j + 0.817 * v) / 5),
                    0.012 * sin(tau * (j + 0.817 * v) / 5),
                    -0.032 * t,
                )
            )

        grid(
            19,
            12,
            lambda t, v: (lining(t, v), top, (t, v)),
            silk if j in (3, 4) else soot,
        )
        line(lambda t: lining(t, 0), 0.0047, top, gray, 21, 5)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.084, 0.051, w, skin if s < 0 else wax)
    for j in range(5):
        ring(
            k.lerp(h, 0.039 + 0.092 * j),
            h - k,
            0.117 - 0.007 * j,
            w,
            wool if j != 4 else silk,
            0.021,
            19,
        )
    for j in range(4):
        u, v = axes(h - k)
        line(
            lambda t: k.lerp(h, t)
            + (u * cos(1.57 * j) + v * sin(1.57 * j)) * (0.085 - 0.033 * t),
            0.006,
            w,
            hair if s < 0 else sealwax,
            19,
            5,
        )
# The old bronze stamp carries a relief paw print.
w = group("Hand.-1")
h = arms[-1][2]
oval(h, X * 0.068, Y * 0.043, Z * 0.072, skin, w, 16, 9)
axis = (F - 0.822 * Z).normalized()
up = X.cross(-axis)
c = h + F * 0.042
for j in range(4):
    d = h + Z * (0.023 * j - 0.038)
    arc(
        [
            d - X * 0.032,
            d - X * 0.061 + F * 0.047,
            d - X * 0.012 + F * 0.093,
            d + X * 0.021 + F * 0.066,
        ],
        lambda t: 0.016 - 0.007 * t,
        w,
        skin,
        13,
        6,
    )
arc(
    [
        h + X * 0.034 - Z * 0.037,
        h + X * 0.058 + F * 0.023,
        h + X * 0.026 + F * 0.069 + Z * 0.041,
    ],
    0.019,
    w,
    skin,
)
line(
    lambda t: c + axis * (-0.106 + 0.362 * t),
    lambda t: 0.026 + 0.014 * cos(4 * pi * t) + 0.043 * t**3,
    w,
    wood,
    22,
    12,
)
for j in range(3):
    ring(c + axis * (0.153 + 0.03 * j), axis, 0.057 + 0.011 * j, w, rim, 0.008, 21)
c += axis * 0.269
line(lambda t: c + axis * 0.054 * t, 0.106, w, gold, 4, 29)
for j in (0, 1):
    ring(c + axis * 0.052 * j, axis, 0.106, w, rim, 0.007, 26)
paw(c + axis * 0.057, X, up, 1.389, w, iron)
# Oversized bright palm. Two separate lids rotate around the same wax channel.
w = group("Hand.1")
h = arms[1][2]
oval(palm, X * 0.126, Y * 0.061, Z * 0.149, wax, w, 27, 16)
oval(h, X * 0.076, Y * 0.061, Z * 0.073, wax, w, 15, 9)
for s in sides:
    e = palm + F * 0.054 + Z * 0.047 * s
    b = group(f"Eye.{s}")
    oval(e, X * 0.049, Y * 0.021, Z * 0.032, iris, b, 23, 13)
    for j in sides:

        def lid(t):
            return (
                e
                + X * (0.142 * (t - 0.5))
                + Z * j * 0.034 * sin(t * pi) ** 1.47
                + F * 0.007
            )

        line(lid, lambda t: 0.008 + 0.003 * sin(t * pi), w, sealwax, 22, 7)
        line(lambda t: lid(t) + Z * 0.013 * j, 0.0039, w, red, 17)
    oval(e + F * 0.019, X * 0.006, Y * 0.004, Z * 0.027, void, b, 13, 8)
    stud(e + F * 0.022 + X * 0.012 + Z * 0.009, 0.0036, b, glint, 10)
for j, (p, q) in enumerate(digits):
    line(lambda t: palm.lerp(p, t), lambda t: 0.031 - 0.009 * t, w, wax, 9, 7)
    b = group(f"Digit.{j}")
    a = p.lerp(q, 0.47) + F * 0.009
    arc(
        [p, a, p.lerp(q, 0.813) + Y * 0.007, q],
        lambda t: 0.022 - 0.007 * t + 0.002 * sin(t * 17),
        b,
        wax,
        17,
        9,
    )
    stud(q, 0.016, b, sealwax, 10)
    line(lambda t: p.lerp(q, t) + F * (0.022 - 0.006 * t), 0.002, b, sealwax, 14, 4)
    b = group(f"Drip.{j}")
    length = 0.062 + 0.029 * cos(3 * j)
    line(
        lambda t: q - Z * length * t + X * 0.026 * (t**0.28) * (1 if j > 2 else -1),
        lambda t: 0.0075 - 0.0051 * t,
        b,
        sealwax,
        11,
        6,
    )
    oval(
        q - Z * length + X * 0.026 * (1 if j > 2 else -1),
        X * 0.005,
        Y * 0.005,
        Z * 0.009,
        wax,
        b,
        8,
        5,
    )
w = group("Print")
loop(seal, X * 0.109, Z * 0.136, 0.0033, w, iris, 39)
paw(seal + F * 0.014, X, Z, 0.517, w, red)
mesh.finish("In the Wolf’s Print")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    tap = cue(1, 9, 13, 22)
    inspect = cue(8, 21, 27, 39)
    blind = cue(14, 25, 31, 38)
    aim = cue(22, 36, 41, 54)
    brand = cue(34, 45, 51, 66)
    mark = cue(37, 48, 48, 63)
    recoil = cue(49, 62, 70, 87)
    hurt = beat("Hit", 0.018, 0.153, 0.246, 0.549)
    flinch = beat("Hit", 0.193, 0.517, 0.627, 0.979)
    peer = beat("Victory", 0.016, 0.176, 0.28, 0.506)
    declare = beat("Victory", 0.212, 0.423, 0.549, 0.727)
    toll = beat("Victory", 0.514, 0.724, 0.817, 0.971)
    fall = beat("Yield", 0.029, 0.532)
    dim = beat("Yield", 0.317, 0.947)
    off = V(
        (
            0.019 * sin(p)
            + 0.052 * walk * cos(p)
            - 0.061 * tap
            - 0.035 * inspect
            + 0.104 * aim
            - 0.121 * brand
            + 0.084 * recoil
            - 0.134 * hurt
            + 0.053 * flinch
            - 0.037 * peer
            + 0.094 * declare
            - 0.067 * toll
            - 0.116 * fall,
            0.019 * cos(p)
            - 0.043 * tap
            + 0.076 * inspect
            + 0.029 * aim
            - 0.152 * brand
            + 0.079 * recoil
            + 0.103 * hurt
            - 0.077 * flinch
            - 0.036 * peer
            + 0.051 * declare
            - 0.092 * toll
            + 0.119 * dim,
            -0.047
            - 0.019 * cos(p)
            - 0.06 * walk
            - 0.048 * walk * cos(2 * p)
            - 0.078 * tap
            + 0.019 * inspect
            - 0.037 * aim
            - 0.134 * brand
            - 0.027 * recoil
            - 0.064 * hurt
            - 0.131 * flinch
            - 0.044 * peer
            + 0.018 * declare
            - 0.182 * toll
            - 0.177 * fall
            - 0.152 * dim,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.062 * sin(2 * p)
        + 0.179 * walk * cos(p)
        - 0.149 * tap
        + 0.187 * inspect
        - 0.219 * aim
        + 0.237 * brand
        - 0.177 * recoil
        - 0.217 * hurt
        + 0.176 * flinch
        - 0.167 * peer
        + 0.213 * declare
        - 0.227 * toll
        - 0.226 * dim
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.19 * F * cos(phase) + 0.149 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.226 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Coat.{s}",
            Q(
                X,
                0.043 * sin(phase)
                - 0.16 * walk * cos(phase)
                - 0.081 * tap
                - 0.117 * brand
                - 0.132 * hurt
                - 0.14 * flinch
                - 0.151 * toll
                - 0.173 * fall,
            )
            @ Q(Y, -s * (0.037 + 0.587 * abs(wave) + 0.074 * walk + 0.196 * fall)),
            Z
            * (
                0.03
                - 0.937 * off.z
                + 0.046 * walk
                + 0.069 * tap
                + 0.086 * brand
                + 0.074 * hurt
                + 0.089 * flinch
                + 0.116 * toll
                + 0.128 * fall
            ),
        )
    bend = Q(
        Z,
        0.087 * cos(p)
        - 0.146 * walk * cos(p)
        + 0.264 * tap
        + 0.201 * inspect
        + 0.357 * aim
        - 0.464 * brand
        + 0.374 * recoil
        - 0.328 * hurt
        + 0.236 * flinch
        + 0.307 * peer
        - 0.261 * declare
        + 0.277 * toll
        - 0.277 * dim,
    ) @ Q(
        X,
        0.087
        + 0.029 * sin(p)
        + 0.109 * walk
        + 0.166 * tap
        - 0.178 * inspect
        - 0.139 * aim
        + 0.207 * brand
        - 0.161 * recoil
        - 0.251 * hurt
        + 0.311 * flinch
        - 0.12 * peer
        - 0.176 * declare
        + 0.281 * toll
        + 0.378 * dim,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.137
            + 0.147 * sin(p)
            + 0.193 * walk * cos(p)
            - 0.502 * tap
            - 0.457 * inspect
            - 0.214 * aim
            + 0.453 * brand
            - 0.311 * recoil
            + 0.499 * hurt
            - 0.333 * flinch
            - 0.526 * peer
            + 0.627 * declare
            - 0.371 * toll
            + 0.439 * dim,
        )
        @ Q(
            X,
            -0.14
            + 0.07 * cos(p)
            - 0.104 * walk
            + 0.044 * tap
            + 0.19 * inspect
            - 0.093 * aim
            - 0.187 * brand
            + 0.229 * recoil
            + 0.113 * hurt
            + 0.169 * flinch
            + 0.176 * peer
            - 0.173 * declare
            + 0.154 * toll
            + 0.143 * dim,
        )
        @ Q(Y, 0.093 + 0.051 * sin(2 * p) + 0.633 * wave),
    )
    key(
        "Halo",
        Q(Y, 0.048 * cos(p) + 0.354 * wave)
        @ Q(
            X,
            0.068 * sin(p)
            - 0.079 * tap
            + 0.072 * inspect
            + 0.11 * brand
            - 0.063 * recoil
            + 0.109 * hurt
            + 0.087 * declare
            - 0.112 * dim,
        ),
    )
    key(
        "Medal",
        Q(Y, 0.058 * cos(p) + 0.571 * wave)
        @ Q(
            X,
            -0.161
            + 0.071 * sin(p)
            - 0.12 * walk
            - 0.17 * tap
            - 0.091 * brand
            - 0.131 * flinch
            - 0.169 * toll
            - 0.29 * dim,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Roll.{s}",
            Q(Y, 0.027 * sin(2 * p + s) + 0.263 * wave)
            @ Q(
                X,
                0.039
                + 0.047 * walk
                + 0.029 * sin(p + s)
                + 0.047 * tap
                + 0.073 * brand
                + 0.061 * hurt
                + 0.185 * dim,
            ),
        )
        key(
            f"Script.{s}",
            Q(Y, 0.033 * cos(p + s) + 0.258 * wave)
            @ Q(
                X,
                -0.067
                + 0.033 * sin(p)
                - 0.086 * walk
                - 0.163 * tap
                - 0.103 * brand
                - 0.116 * flinch
                - 0.19 * toll
                - 0.274 * dim,
            ),
            Z * (0.067 * walk + 0.078 * brand + 0.068 * toll + 0.134 * fall),
        )
        if s < 0:
            target = h + V(
                (
                    -0.026 * sin(p)
                    - 0.053 * walk
                    - 0.069 * tap
                    + 0.124 * inspect
                    - 0.116 * aim
                    - 0.096 * brand
                    + 0.093 * recoil
                    - 0.098 * hurt
                    + 0.08 * flinch
                    + 0.143 * peer
                    - 0.072 * declare
                    + 0.063 * toll
                    - 0.04 * dim,
                    0.119 * walk * cos(p)
                    + 0.083 * tap
                    - 0.091 * inspect
                    + 0.186 * aim
                    + 0.209 * brand
                    - 0.064 * recoil
                    + 0.097 * hurt
                    + 0.073 * flinch
                    - 0.086 * peer
                    + 0.087 * declare
                    - 0.034 * toll
                    + 0.089 * fall,
                    0.034 * cos(p)
                    + 0.101 * walk
                    - 0.074 * tap
                    + 0.334 * inspect
                    + 0.19 * aim
                    - 0.044 * brand
                    + 0.14 * recoil
                    + 0.196 * hurt
                    + 0.049 * flinch
                    + 0.362 * peer
                    + 0.157 * declare
                    - 0.167 * toll
                    + 0.016 * fall,
                )
            )
            q = Q(
                Z,
                0.111 * sin(p)
                + 0.648 * wave
                - 0.237 * tap
                + 0.738 * inspect
                - 0.284 * aim
                - 0.337 * brand
                + 0.137 * recoil
                + 0.313 * hurt
                - 0.173 * flinch
                + 0.722 * peer
                - 0.367 * declare
                + 0.347 * toll
                - 0.313 * dim,
            ) @ Q(
                X,
                0.094 * sin(p)
                + 0.19 * walk
                + 0.671 * tap
                - 0.935 * inspect
                - 0.419 * aim
                + 0.341 * brand
                - 0.439 * recoil
                - 0.576 * hurt
                + 0.376 * flinch
                - 0.863 * peer
                - 0.337 * declare
                + 0.687 * toll
                + 0.431 * dim,
            )
        else:
            target = h + V(
                (
                    0.027 * cos(p)
                    + 0.069 * walk
                    + 0.077 * tap
                    - 0.189 * inspect
                    + 0.09 * aim
                    - 0.37 * brand
                    + 0.067 * recoil
                    + 0.127 * hurt
                    - 0.119 * flinch
                    - 0.16 * peer
                    + 0.14 * declare
                    + 0.017 * toll
                    - 0.089 * dim,
                    -0.104 * walk * cos(p)
                    + 0.026 * tap
                    - 0.089 * inspect
                    + 0.209 * aim
                    - 0.177 * brand
                    + 0.169 * recoil
                    + 0.211 * hurt
                    - 0.068 * flinch
                    - 0.079 * peer
                    + 0.103 * declare
                    + 0.132 * toll
                    + 0.165 * fall,
                    0.04 * sin(p)
                    - 0.116 * walk
                    + 0.129 * tap
                    - 0.076 * inspect
                    + 0.223 * aim
                    - 0.103 * brand
                    + 0.154 * recoil
                    + 0.101 * hurt
                    - 0.269 * flinch
                    - 0.03 * peer
                    + 0.327 * declare
                    - 0.214 * toll
                    - 0.513 * dim,
                )
            )
            q = (
                Q(
                    Z,
                    0.089 * sin(p)
                    - 0.243 * walk
                    - 0.394 * tap
                    - 1.26 * inspect
                    + 0.067 * aim
                    - 0.112 * brand
                    + 0.217 * recoil
                    + 0.367 * hurt
                    - 0.611 * flinch
                    - 1.53 * peer
                    + 0.353 * declare
                    - 0.371 * toll
                    + 0.473 * dim,
                )
                @ Q(
                    X,
                    0.108 * cos(p)
                    + 0.132 * walk
                    + 0.116 * tap
                    + 0.533 * inspect
                    - 0.242 * aim
                    + 0.124 * brand
                    + 0.172 * recoil
                    - 0.164 * hurt
                    + 0.131 * flinch
                    + 0.264 * peer
                    - 0.225 * declare
                    + 0.423 * toll
                    + 1.079 * dim,
                )
                @ Q(
                    Y,
                    0.083 * sin(p)
                    - 0.171 * walk
                    - 0.193 * tap
                    - 0.261 * inspect
                    + 0.383 * aim
                    - 0.251 * brand
                    + 0.17 * recoil
                    + 0.413 * hurt
                    - 0.287 * flinch
                    - 0.147 * peer
                    + 0.214 * declare
                    + 0.354 * toll
                    + 1.378 * dim,
                )
            )
            for j in range(5):
                start = 11 + 2 * j
                curl = (
                    0.131 * sin(2 * p + 0.938 * j)
                    + 0.21 * walk
                    + 0.148 * tap
                    + 0.927 * cue(start, start + 6, start + 10, start + 21)
                    - 0.161 * brand
                    + 0.339 * recoil
                    + 0.697 * hurt
                    + 0.199 * flinch
                    + 0.538 * peer
                    - 0.194 * declare
                    + 0.313 * toll
                    + 0.813 * dim
                )
                finger = Q(X, curl) @ Q(
                    Y, 0.073 * cos(p + j) + 0.026 * (j - 2) + 0.303 * wave
                )
                key(f"Digit.{j}", finger)
                key(
                    f"Drip.{j}",
                    finger.inverted()
                    @ q.inverted()
                    @ Q(X, 0.107 * sin(p + j) + 0.551 * wave),
                )
            for k2 in sides:
                key(
                    f"Eye.{k2}",
                    Q(
                        X,
                        0.143 * cos(2 * p + k2)
                        + 0.117 * walk
                        + 0.363 * tap
                        + 0.36 * inspect
                        + (0.91 if k2 < 0 else 0.21) * blind
                        - 0.106 * brand
                        + 0.212 * recoil
                        + 0.447 * hurt
                        + 0.171 * flinch
                        + 0.214 * peer
                        - 0.163 * declare
                        + 0.349 * toll
                        + 0.69 * dim,
                    )
                    @ Q(Z, 0.137 * sin(2 * p) + 0.37 * wave),
                )
            key(
                "Print",
                Q(Y, 0.092 * cos(p) + 0.214 * wave + 2.137 * mark),
                (q.inverted() @ (V((0, -2.112, 1.176)) - target - off) - (seal - h))
                * mark,
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.484 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)
        key(
            f"Sleeve.{s}",
            top.inverted()
            @ Q(
                X,
                0.119
                + 0.134 * walk
                + 0.079 * tap
                + 0.07 * inspect
                + 0.139 * brand
                + 0.137 * hurt
                + 0.167 * declare
                + 0.193 * toll
                + 0.181 * fall,
            )
            @ Q(Y, -s * (0.096 + 0.394 * abs(wave) + 0.139 * walk + 0.183 * fall)),
            top.inverted() @ Z * (0.087 * toll + 0.149 * dim),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
