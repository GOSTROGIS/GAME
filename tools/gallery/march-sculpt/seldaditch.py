"""Selda Ditch. The Empty Seat.
Blender 4.3.2 -- seldaditch.py -- selda_ditch/model.glb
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
rng = random.Random(6128)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Selda Ditch", bpy.data.armatures.new("Last Supper")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.041, 1.729))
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
    a = V((0.224 * s, 0.011, 1.497))
    k = V((0.412 * s, -0.088, 1.274))
    h = V((-0.447, -0.365, 1.553)) if s < 0 else V((0.386, -0.357, 1.196))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.099 * Z, f"Forearm.{s}")
    joint(f"Coat.{s}", X * 0.196 * s + Z * 1.11, X * 0.357 * s + Z * 0.31, "Root")
    joint(
        f"Ear.{s}",
        head + X * s * 0.107 + Z * 0.057,
        head + X * s * 0.122 - Z * 0.031,
        "Head",
    )
joint("Jaw", head + Z * 0.075, head + F * 0.106 - Z * 0.012, "Head")
joint("Napkin", V((0.131, -0.249, 1.141)), V((0.236, -0.329, 0.677)), "Root")
for i in range(4):
    p = V((-0.208 + 0.036 * i, -0.318 - 0.024 * i, 1.053 - 0.016 * i))
    joint(f"Spoon.{i}", p, p - Z * 0.181, "Root")
joint("Keys", V((0.013, -0.349, 1.032)), V((0.036, -0.267, 0.911)), "Root")
bell = arms[-1][-1] + V((0.019, -0.057, -0.047))
joint("Bell", bell, bell - Z * 0.159, "Hand.-1")
joint("Clapper", bell - Z * 0.091, bell - Z * 0.177, "Bell")
pot = arms[1][-1] + V((-0.081, -0.012, 0.043))
lid = pot + V((-0.113, -0.059, 0.204))
joint("Lid", lid, lid + X * 0.196, "Hand.1")
steam = pot + Z * 0.184 + X * 0.061
for j in range(2):
    p = steam + V((0.044 * j, 0.021 * j, 0))
    joint(f"Steam.{j}", p, p + Z * 0.207, "Hand.1")
answer = steam + V((0.037, 0, 0.123))
joint("Answer", answer, answer + F * 0.17, "Hand.1")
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
            if label == "Claret":
                pixels[:, :, :3] = np.clip(
                    (1 + 0.22 * d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1
                )
                # Diffuse warmth into the alae. Preserve the linen grain above.
                u = (x / n - 0.5) * tau * 0.103
                v = y / n * 0.292 - 0.033
                heat = np.exp(-((u / 0.032) ** 2 + ((v - 0.073) / 0.019) ** 2))
                heat += 0.373 * np.exp(
                    -(((abs(u) - 0.071) / 0.023) ** 2 + ((v - 0.079) / 0.018) ** 2)
                )
                pixels[:, :, :3] *= 1 + heat[:, :, None] * np.array(
                    [0.134, -0.36, -0.27]
                )
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


skin = mesh.front = surface(
    "Salt flush", (0.41, 0.241, 0.173), 0.041, 0.63, cloth="linen"
)
blush = surface("Claret", (0.41, 0.241, 0.173), 0.041, 0.631, cloth="linen")
shade = surface("Umber", (0.192, 0.093, 0.057))
rose = surface("Raspberry jam", (0.271, 0.043, 0.04))
crease = surface("Clove", (0.046, 0.007, 0.004))
black = surface("Mole", (0.013, 0.006, 0.003))
enamel = surface("Ivory", (0.451, 0.397, 0.309))
white = surface("Sclera", (0.386, 0.322, 0.289))
iris = surface("Mallow", (0.064, 0.081, 0.06))
glint = surface("Daylight", (0.948, 0.896, 0.811), light=0.521)
hair = surface("Greystone", (0.136, 0.114, 0.093), 0.064, 0.564)
silver = surface("Silver", (0.326, 0.273, 0.217), 0.113, 0.506)
ash = surface("Smoke", (0.092, 0.078, 0.059), 0.043, 0.566)
gold = surface("Tarnish", (0.214, 0.116, 0.048), 0.713, 0.401)
rim = surface("Ale brass", (0.368, 0.222, 0.086), 0.784, 0.324)
soot = surface("Toecap", (0.043, 0.022, 0.016), 0.211, 0.461)
wood = surface("Cured hide", (0.084, 0.041, 0.029), 0.173, 0.552)
leather = surface("Twist", (0.141, 0.086, 0.048), 0.118, 0.532)
gray = surface("Piping", (0.19, 0.148, 0.096), 0.097, 0.672)
cloth = surface("Blue-black silk", (0.023, 0.023, 0.042), 0.144, 0.561, cloth="linen")
pale = surface("Starched lace", (0.564, 0.453, 0.312), 0.081, 0.686, cloth="linen")
wool = surface("Morello velvet", (0.087, 0.009, 0.021), 0.129, 0.712, cloth="linen")
silk = surface("Night pleats", (0.011, 0.009, 0.019), 0.141, 0.671)
blue = surface("Cobalt petals", (0.013, 0.037, 0.102), 0.204, 0.313)
sky = surface("Cornflower", (0.041, 0.083, 0.189), 0.153, 0.353)
wine = surface("Morello trim", (0.151, 0.029, 0.044), 0.319, 0.474)
starch = surface("Spun flax", (0.309, 0.249, 0.196), 0.071, 0.697)
china = surface("Glaze", (0.487, 0.409, 0.339), 0.112, 0.269, cloth="iron")
chip = surface("Biscuit", (0.276, 0.193, 0.117), 0.068, 0.683)
pearl = surface("Pearl", (0.648, 0.541, 0.407), 0.467, 0.237)
light = surface("Broth", (0.792, 0.518, 0.277), 0.122, 0.322, 0.623)
mist = surface("Vapour", (0.244, 0.211, 0.178), 0.071, 0.44, 0.149)
iron = surface("Burnish", (0.126, 0.086, 0.056), 0.819, 0.391)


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
        (0.011, 0.084, 0.089, 0.024),
        (0.049, 0.087, 0.106, 0.007),
        (0.094, 0.113, 0.126, -0.003),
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
        + 0.014 * g(a, 0.065, 0.025) * g(z, 0.084, 0.018)
        - 0.003 * g(a, 0.073, 0.024) * g(z, 0.051, 0.016)
        - 0.009 * g(a, 0.04, 0.021) * g(z, 0.111, 0.016)
        + 0.017 * g(a, 0.034, 0.023) * g(z, 0.142, 0.013)
        + 0.008 * g(x, 0, 0.019) * g(z, 0.129, 0.027)
        + 0.027 * g(x, 0, 0.018) * g(z, 0.099, 0.044)
        + 0.027 * g(x, 0, 0.021) * g(z, 0.071, 0.013)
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
    return 0.023 + 0.0016 * u + 0.0011 * cos(8 * u) - 0.0054 * u * u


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


grid(97, 133, chin, blush)


def cleft(t, v):
    x = (t - 0.5) * 0.059
    a = sin(pi * t) ** 0.72
    p = skin_at(
        x, seam(x) + (0.0013 - 0.009 * v) * a, 0.0005 - 0.0035 * a * sin(pi * v)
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
        x = (t - 0.5) * 0.059
        w = sin(t * pi) ** 0.68
        z = seam(x) + w * (
            (0.0013 if q else -0.0077)
            + s * v * ((0.0063 + 0.0012 * cos(x * 269)) if q else 0.0083)
        )
        p = skin_at(x, z, w * (0.0029 + 0.0037 * sin(v * pi) - 0.005 * v))
        return p, closure(t, 0 if q else 1), (t, v)

    grid(31, 9, lip, rose, q)
for i in range(4):
    x = (i - 1.5) * 0.007
    p = skin_at(x, seam(x) + 0.0005, -0.0008)
    oval(p, X * 0.0037, Y * 0.0015, Z * 0.0026, enamel, face, 9, 6)
for s in sides:
    c = skin_at(s * 0.015, 0.06, 0.001)
    oval(c, X * 0.0052, Y * 0.0022, Z * 0.0022, shade, face, 11, 7)

    def lid(t, v, push=0):
        x = 0.018 + 0.049 * t
        width = max(0, sin(pi * t))
        z = 0.111 + 0.00046 * width + -0.0024 * t + 0.0061 * v * width**0.77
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
        y = 0.146 + sin(tau * u) * r * v / 0.0061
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
stud(skin_at(-0.041, 0.013, 0.002), 0.0043, face, black, 9)
for j in range(4):
    line(
        lambda t: skin_at(
            0.118 * (t - 0.5), 0.147 + 0.009 * j + 0.0017 * sin(13 * t), 0.00026
        ),
        lambda t: 0.00053 * sin(t * pi),
        face,
        shade,
        19,
        5,
    )
for s in sides:
    for j in range(4):
        line(
            lambda t: skin_at(
                s * (0.026 + 0.019 * t + 0.005 * sin(3 * t) + 0.004 * j),
                0.057 - 0.051 * t + 0.008 * j + 0.0016 * j,
                0.00019,
            ),
            lambda t: 0.00031 * sin(t * pi),
            face,
            shade,
            11,
            4,
        )
    for j in range(7):
        line(
            lambda t: skin_at(
                s * (0.065 + 0.019 * t), 0.113 + (0.0024 * j - 0.006) * (1 + t), 0.00016
            ),
            lambda t: 0.00047 * sin(t * pi),
            face,
            shade,
            9,
            4,
        )
    c = head + X * 0.111 * s + Z * 0.043
    w = group(f"Ear.{s}")
    loop(c - Z * 0.013, X * 0.012, Z * 0.018, 0.0024, w, rim, 13, 5)
    oval(c - Z * 0.043, X * 0.011, Y * 0.011, Z * 0.017, pearl, w, 10, 6)
# Rolled hair with fine strands swept up to the pearl net.
oval(head + Y * 0.011 + Z * 0.211, X * 0.115, Y * 0.121, Z * 0.061, hair, face, 28, 13)
oval(head + Y * 0.081 + Z * 0.197, X * 0.138, Y * 0.109, Z * 0.141, hair, face, 24, 16)
for s in sides:
    for j in range(4):
        a = 0.021 * j

        def wave(t):
            return head + V(
                (
                    s * (-0.017 + 0.144 * sin(t * pi * 0.983)),
                    0.029 - 0.127 * cos(t * pi) + 0.011 * j,
                    0.216
                    - 0.136 * t
                    + 0.095 * t * t
                    + 0.061 * sin(6 * t + 0.163 * j)
                    - 0.79 * a
                    + 0.007 * s,
                )
            )

        line(
            wave,
            lambda t: 0.029 - 0.009 * t - 0.023 * exp(-((t / 0.049) ** 2)),
            face,
            hair if j % 2 else silver,
            24,
            9,
        )
        for i in range(16):
            u = tau * i / 16
            line(
                lambda t: wave(t)
                + V((sin(t * pi * 2) * cos(u), -cos(t * pi * 2) * cos(u), sin(u)))
                * (0.029 - 0.009 * t - 0.023 * exp(-((t / 0.049) ** 2))),
                0.0019,
                face,
                rng.choice([hair, silver, silver, ash]),
                19,
                4,
            )
    for j in range(5):
        center = (
            head
            + X * (0.117 + 0.008 * sin(j * 4)) * s
            + Y * (0.018 * j - 0.035)
            + Z * (0.117 - 0.011 * j)
        )

        def curl(t):
            return (
                center
                + X * s * (0.009 * sin(11 * t))
                + F * 0.033 * cos(8 * t)
                + Z * 0.029 * sin(8 * t)
            )

        line(curl, 0.012, face, ash if j % 2 else silver, 18, 6)
for j in range(4):

    def chain(t):
        a = tau * t
        return head + V(
            (
                (0.151 - 0.013 * j) * sin(a),
                0.066 - (0.143 - 0.014 * j) * cos(a),
                0.17 + 0.037 * j + 0.047 * cos(a) ** 2 + 0.022 * cos(4 * a + j * 0.37),
            )
        )

    line(chain, 0.003, face, rim, 42)
    studs(chain, face, 33, 0.008, pearl if j % 2 else gold)
stud(head + Z * 0.327 + Y * 0.076, 0.019, face, gold)
for s in sides:
    for i in range(29):
        u = (i + 0.3) / 29
        p = head + V((-s * 0.039, -0.082, 0.207 + 0.038 * u))
        arc(
            [
                p,
                head + V((s * 0.064, -0.114, 0.213 + 0.071 * u)),
                head + V((s * 0.129, -0.062, 0.156 + 0.076 * u)),
                head + V((s * 0.114, -0.039, 0.125 * u + 0.073)),
                head + V((s * 0.126, -0.023, 0.049 + 0.024 * u)),
            ],
            lambda t: 0.0027 * sin(pi * t) ** 0.54,
            face,
            rng.choice([hair, ash, silver]),
            21,
            4,
        )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.017 - 0.027 * t, 1.479 + 0.321 * t)),
    lambda t: 0.089 - 0.021 * sin(pi * t) - 0.047 * t**4,
    lambda t: mix("Chest", "Head", ease((t - 0.42) / 0.537)),
    skin,
    22,
    23,
)


# Hand-pleated collar. The edge bobbins follow the alternating creases.
def fan(t, v):
    a = 4.63 * (v - 0.5)
    r = 0.128 + 0.263 * t + 0.008 * cos(33 * tau * v)
    x = r * sin(a) * (0.983 - 0.267 * max(0, -cos(a)))
    y = 0.178 + 0.191 * cos(a) - 0.037 * t + 0.013 * cos(33 * tau * v)
    z = 1.743 + r * cos(a) + 0.067 * (1 - t)
    return V((x, y, z))


grid(12, 198, lambda t, v: (fan(t, v), body, (v, t)), pale)
for j in range(34):
    line(lambda t: fan(t, j / 33), 0.003, body, starch, 8, 4)
    if j < 33:
        for k in range(2):
            line(
                lambda t: fan(1 + 0.034 * sin(t * pi), (j + 0.5 * (k + t)) / 33),
                0.002,
                body,
                pale,
                6,
                5,
            )
        stud(fan(1, (j + 0.5) / 33), 0.005, body, pearl, 6)
for j in range(3):
    line(
        lambda t: fan(0.817 + 0.051 * j, t),
        0.0029,
        body,
        starch if j == 1 else pale,
        136,
        4,
    )
for s in sides:
    arc(
        [
            fan(1, 0 if s < 0 else 1),
            V((s * 0.152, -0.087, 1.564)),
            V((s * 0.067, -0.153, 1.504)),
            V((0, -0.177, 1.463)),
        ],
        0.039,
        body,
        starch,
        21,
        9,
    )
    for j in range(12):
        a = j / 12
        c = V((s * (0.021 + 0.147 * a), -0.174 + 0.113 * a, 1.47 + 0.111 * a))
        loop(c, X * 0.012, Z * 0.023, 0.004, body, pale, 12, 4)
        stud(c + F * 0.019, 0.007, body, pearl)


def bellskirt(t, v):
    z, x, y = profile(
        [
            (0.189, 0.519, 0.455),
            (0.284, 0.537, 0.443),
            (0.742, 0.439, 0.398),
            (1.049, 0.377, 0.316),
            (1.173, 0.231, 0.216),
        ],
        t,
    )
    a = tau * v
    r = 0.017 * sin(19 * a + 6 * t) + 0.012 * sin(26 * a - 4 * t)
    taper = 1 - 0.284 * ease((z - 0.741) / 0.239)
    x *= taper
    y *= taper
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a),
            z + 0.017 * sin(8 * a) * max(0, 1 - t * 4),
        )
    )


def falls(t, v):
    f = 0.5 + 0.5 * sin(tau * v)
    r = ease((t - 0.17) / 0.52)
    return (("Coat.1", f * (1 - r)), ("Coat.-1", (1 - f) * (1 - r)), ("Root", r))


grid(31, 124, lambda t, v: (bellskirt(t, v), falls(t, v), (v, t)), cloth)
for j in range(18):
    line(lambda t: bellskirt(t, j / 18), 0.006, lambda t: falls(t, j / 18), silk, 19, 5)
for j in range(2):
    line(
        lambda v: bellskirt(0.029 + j * 0.029, v),
        0.004,
        lambda v: falls(0.029, v),
        leather,
        123,
        5,
    )


def bodice(t, v):
    z, x, y = profile(
        [
            (0.941, 0.421, 0.379),
            (1.061, 0.367, 0.338),
            (1.146, 0.253, 0.244),
            (1.327, 0.247, 0.218),
            (1.463, 0.292, 0.213),
            (1.531, 0.241, 0.169),
            (1.571, 0.114, 0.098),
        ],
        t,
    )
    a = tau * v
    r = 0.006 * sin(11 * a - 16 * t) + 0.008 * cos(29 * a)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a),
            z + 0.034 * sin(5 * a) * max(0, 1 - t * 6),
        )
    )


def frame(t):
    return mix("Root", "Chest", ease((t - 0.369) / 0.216))


grid(31, 71, lambda t, v: (bodice(t, v), frame(t), (v, t)), wool)
for j in range(9):
    line(lambda t: bodice(t, j / 9), 0.005, frame, wine, 25, 5)
for j in range(10):
    t = 0.271 + 0.054 * j
    stud(bodice(t, 0) + F * 0.009, 0.009, frame(t), gold)
for j in (0.034, 0.27, 0.349, 0.398):
    line(lambda v: bodice(j, v), 0.0047, frame(j), leather, 63, 5)
stud(V((0, -0.19, 1.479)), 0.029, body, gold)
stud(V((0, -0.212, 1.479)), 0.021, body, pearl)
for i in range(4):
    p = V((-0.208 + 0.036 * i, -0.318 - 0.024 * i, 1.053 - 0.016 * i))
    w = group(f"Spoon.{i}")
    loop(p, X * 0.019, Z * 0.031, 0.006, w, gold, 13, 5)
    q = p - Z * (0.113 + 0.034 * i) + F * 0.19 - X * 0.029
    line(lambda t: p.lerp(q, t), 0.008, w, rim, 8, 6)
    oval(q, X * 0.023, Y * 0.017, Z * 0.041, iron, w, 11, 6)
    loop(q + F * 0.009, X * 0.021, Z * 0.037, 0.003, w, rim, 15, 5)
w = group("Keys")
p = V((0.013, -0.349, 1.032))
q = p + F * 0.14 - Z * 0.091
line(lambda t: p.lerp(q, t), 0.009, w, gold, 7, 6)
loop(q, X * 0.042, Z * 0.044, 0.006, w, rim, 18, 6)
for j in range(4):
    c = q + X * (j - 1.5) * 0.026 - Z * 0.049
    loop(c, X * 0.011, Z * 0.015, 0.005, w, gold, 10, 5)
    line(
        lambda t: c - Z * (0.154 - 0.021 * j) * t + F * 0.041 * t, 0.006, w, gold, 5, 6
    )
    for k in (0, 1):
        line(
            lambda t: c
            - Z * (0.143 - 0.021 * j - 0.019 * k)
            + F * 0.038
            + X * t * 0.017,
            0.005,
            w,
            rim,
            3,
            5,
        )
w = group("Napkin")


def napkin(t, v):
    return V(
        (
            0.131 + 0.141 * t + 0.094 * (v - 0.5) * (1 + t),
            -0.249 - 0.215 * t - 0.097 * sin(pi * t) + 0.021 * sin(22 * v + 3 * t),
            1.141 - 0.562 * t + 0.149 * (v - 0.51) * t,
        )
    )


grid(27, 31, lambda t, v: (napkin(t, v), w, (v, t)), pale, True)
for j in range(3):
    line(lambda v: napkin(0.876 + 0.047 * j, v), 0.003, w, starch, 22, 5)
for j in range(21):
    p = napkin(1, j / 20)
    line(lambda t: p - Z * t * (0.031 + 0.008 * cos(9 * j)), 0.002, w, pale, 6, 4)


# Each folded gusset meets the larger fan at the shoulders.
def bib(t, v):
    a = (v - 0.5) * 4.87
    d = 0.113 + 0.069 * t + 0.013 * cos(33 * a)
    return V(
        (
            d * sin(a),
            -0.022 - d * cos(a),
            1.638 - 0.135 * t + 0.074 * t * (1 - cos(a)) + 0.009 * cos(19 * a),
        )
    )


grid(11, 165, lambda t, v: (bib(t, v), body, (v, t)), pale, True)
for j in range(26):
    line(lambda t: bib(t, j / 25), 0.003, body, starch, 8, 4)
line(lambda v: bib(0.03, v), 0.004, body, pearl, 88, 5)
# Short leather tabs take the weight of each utensil ring.
for i in range(4):
    p = V((-0.208 + 0.036 * i, -0.318 - 0.024 * i, 1.053 - 0.016 * i))
    arc(
        [p + Z * 0.107 + Y * 0.173, p + Z * 0.088 + Y * 0.073, p + Z * 0.016, p],
        0.012,
        hip,
        wood,
        11,
        6,
    )
    stud(p + F * 0.007, 0.008, hip, rim)
arc(
    [V((0.013, -0.213, 1.153)), V((0.013, -0.325, 1.096)), V((0.013, -0.349, 1.032))],
    0.013,
    hip,
    wood,
    11,
    6,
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
    pants = sleeve(a, k, 0.109, 0.093, w, silk)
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
    sleeve(a, k, 0.102, 0.109, w, wool)
    for j in range(6):
        ring(
            a.lerp(k, 0.093 + 0.141 * j),
            k - a,
            0.107,
            w,
            wine if j in [1, 4] else wool,
            0.012,
            15,
        )
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.104, 0.053, w, wool)
    for j in range(4):
        ring(k.lerp(h, 0.21 * j), h - k, 0.112 - 0.013 * j, w, wool, 0.013, 15)
    for j in range(4):
        ring(
            k.lerp(h, 0.814 + j * 0.047),
            h - k,
            0.076 + 0.011 * sin(12 * j),
            w,
            pale if j % 2 else starch,
            0.014,
            17,
        )
    u, v = axes(h - k)
    for i in range(15):
        t = tau * i / 15
        p = h + 0.081 * (u * sin(t) + v * cos(t))
        loop(
            p,
            u * 0.031 * cos(t) - v * 0.031 * sin(t),
            (h - k).normalized() * 0.027,
            0.004,
            w,
            pale,
            10,
            4,
        )
    w = group(f"Hand.{s}")
    oval(h, X * 0.061, Y * 0.051, Z * 0.044, skin, w, 14, 9)
    for j in range(4):
        if s < 0:
            c = h + X * (0.025 * j - 0.034)
            arc(
                [
                    c,
                    c + Z * 0.027 + F * 0.039,
                    c + F * 0.077,
                    c + F * 0.079 - Z * 0.036,
                ],
                lambda t: 0.015 - 0.005 * t,
                w,
                skin,
                10,
                6,
            )
            oval(
                c + F * 0.087 - Z * 0.031,
                X * 0.008,
                Y * 0.003,
                Z * 0.009,
                gray,
                w,
                9,
                4,
            )
        else:
            c = h + Y * (0.022 * j - 0.042)
            arc(
                [
                    c + 0.027 * X,
                    c + F * 0.086 + Z * 0.031,
                    c - X * 0.056 + F * 0.09 + Z * 0.041,
                    c - X * 0.099 + F * 0.074 + Z * 0.047,
                ],
                lambda t: 0.015 - 0.005 * t,
                w,
                skin,
                10,
                6,
            )
    if s < 0:
        arc(
            [h + X * 0.042, h + X * 0.067 + F * 0.041 - Z * 0.021, bell],
            lambda t: 0.021 - 0.009 * t,
            w,
            skin,
            13,
            7,
        )
    else:
        arc(
            [
                h + 0.037 * X,
                h + 0.069 * X + 0.061 * Z,
                h + F * 0.047 + 0.061 * X + 0.074 * Z,
            ],
            0.017,
            w,
            skin,
            9,
            6,
        )
w = group("Bell")
line(lambda t: bell + Z * (0.018 - 0.097 * t), 0.009, w, rim, 5, 7)
stud(bell + Z * 0.017, 0.017, w, gold, 12)
line(
    lambda t: bell - Z * (0.076 + 0.097 * t),
    lambda t: 0.016 + 0.051 * sqrt(t) * (0.821 + 0.267 * cos(tau * t)),
    w,
    gold,
    13,
    22,
)
for t, r in ((0.084, 0.033), (0.121, 0.038), (0.166, 0.07)):
    ring(bell - Z * t, Z, r, w, rim, 0.005, 19)
stud(bell - Z * 0.178, 0.017, group("Clapper"), iron)
w = group("Hand.1")


# The crack starts inside a missing wedge of the lip. Only the deepest
# two rows open to the clay, so the liquid stays below the broken section.
def body_at(t, a, dr=0):
    z, r = profile(
        [
            (-0.007, 0.069),
            (0.004, 0.107),
            (0.021, 0.119),
            (0.057, 0.161),
            (0.119, 0.175),
            (0.172, 0.158),
            (0.194, 0.17),
            (0.206, 0.181),
        ],
        t,
    )
    chip_depth = 0.037 * max(0, 1 - abs(a + 0.294) / 0.192) * ease((t - 0.704) / 0.294)
    return pot + V(((r + dr) * sin(a), -0.849 * (r + dr) * cos(a), z - chip_depth))


grid(27, 76, lambda t, v: (body_at(t, tau * (v - 0.5)), w, (v, t)), china)
grid(
    12,
    74,
    lambda t, v: (body_at(0.724 + t * 0.276, tau * (v - 0.5), -0.009), w, (v, t)),
    chip,
    True,
)
grid(3, 96, lambda t, v: (body_at(1, tau * (v - 0.5), -0.009 * t), w, (v, t)), chip)
oval(pot + Z * 0.152, X * 0.162, Y * 0.136, Z * 0.003, iron, w, 32, 8)
for t in (0.152, 0.211, 0.788, 0.888):
    line(
        lambda v: body_at(t, tau * (v - 0.5)), 0.003, w, blue if t < 0.8 else rim, 91, 5
    )
for j in range(8):
    u = j * tau / 8
    for k in range(5):
        a = k * tau / 5

        def petal(t):
            rr = 0.115 * (0.5 + 0.5 * sin(tau * t))
            q = 0.039 * cos(tau * t)
            return body_at(
                0.541 + rr * cos(a) - q * sin(a),
                u + rr * sin(a) * 1.76 + q * cos(a),
                0.001,
            )

        line(petal, 0.003, w, blue if k % 2 else sky, 10, 5)
    stud(body_at(0.54, u, 0.003), 0.007, w, gold)

    def vine(t):
        return body_at(0.304 + 0.079 * sin(8 * t), u + 0.781 * t, 0.001)

    line(vine, 0.0021, w, blue, 15, 5)
    for t in (0.141, 0.377, 0.654, 0.88):
        stud(vine(t), 0.005, w, sky)
arc(
    [
        body_at(t, a, 0.002)
        for t, a in (
            (1, -0.294),
            (0.78, -0.29),
            (0.74, -0.342),
            (0.64, -0.299),
            (0.529, -0.41),
            (0.372, -0.397),
            (0.267, -0.427),
        )
    ],
    0.0021,
    w,
    iron,
    31,
    5,
)
for s in sides:
    arc(
        [
            pot + X * 0.147 * s + Z * 0.146,
            pot + X * 0.208 * s + Z * 0.203,
            pot + X * 0.224 * s + Z * 0.159,
            pot + X * 0.153 * s + Z * 0.067,
        ],
        0.011,
        w,
        gold,
        18,
        7,
    )
w = group("Lid")


def dome(t, v):
    r = 0.178 * t
    return (
        pot
        + X * (r * sin(v * tau))
        + F * (r * cos(v * tau) * 0.85)
        + Z * (0.289 - 0.061 * t * t + r * sin(v * tau) * 0.132)
    )


grid(19, 51, lambda t, v: (dome(t, v), w, (v, t)), china, True)
for t in (0.169, 0.749, 0.826, 0.981):
    line(lambda v: dome(t, v), 0.0037, w, blue if t < 0.92 else rim, 48, 6)
for i in range(18):
    line(
        lambda t: dome(0.431 + 0.171 * sin(t * tau), i / 18 + 0.011 * cos(t * tau)),
        0.004,
        w,
        blue,
        13,
        5,
    )
loop(dome(0, 0) + Z * 0.021, X * 0.029, Z * 0.027, 0.009, w, blue, 18, 6)
for j in range(2):
    p = steam + V((0.044 * j, 0.021 * j, 0))
    w = group(f"Steam.{j}")
    for i in range(3):
        line(
            lambda t: p
            + V(
                (
                    0.171 * t + 0.041 * sin(13 * t + i * 0.47),
                    0.018 * sin(12 * t + 2 * i) - 0.067,
                    0.229 * t + 0.017 * i,
                )
            ),
            lambda t: 0.004 * (1 - t * t),
            w,
            mist,
            23,
            4,
        )
w = group("Answer")
for j in range(2):
    line(
        lambda t: answer
        + V(
            (
                0.069 * sin(7 * t + pi * j),
                -0.073 + 0.022 * cos(pi * t),
                0.057 * cos(7 * t + pi * j) + 0.014 * sin(14 * t),
            )
        ),
        lambda t: 0.006 * sin(t * pi),
        w,
        light,
        22,
        5,
    )
for s in sides:
    stud(answer + V((0.021 * s, -0.072, 0.007)), 0.007, w, light)
loop(answer + V((0, -0.073, -0.016)), X * 0.011, Z * 0.014, 0.004, w, light, 9, 5)
mesh.finish("The Empty Seat")


def pose(name, t, p, key, beat):
    def call(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    summon = call(1, 13, 16, 29)
    ring_ = call(8, 21, 24, 38)
    wait = call(19, 32, 37, 48)
    cry = call(29, 43, 52, 69)
    toss = call(37, 48, 48, 66)
    echo = call(51, 64, 71, 86)
    hit = beat("Hit", 0.018, 0.169, 0.241, 0.58)
    grip = beat("Hit", 0.214, 0.497, 0.654, 0.923)
    noon = beat("Victory", 0.037, 0.226, 0.315, 0.576)
    tune = beat("Victory", 0.199, 0.47, 0.529, 0.772)
    last = beat("Victory", 0.412, 0.726, 0.818, 0.953)
    spill = beat("Yield", 0.041, 0.488)
    bow = beat("Yield", 0.321, 0.936)
    off = V(
        (
            0.016 * sin(p)
            + 0.042 * walk * cos(p)
            - 0.061 * summon
            + 0.072 * ring_
            + 0.036 * wait
            - 0.076 * cry
            + 0.073 * echo
            + 0.108 * hit
            - 0.063 * grip
            + 0.074 * noon
            - 0.065 * tune
            + 0.048 * last
            + 0.096 * spill,
            0.009 * cos(p)
            + 0.068 * summon
            - 0.073 * ring_
            + 0.078 * wait
            - 0.122 * cry
            + 0.063 * echo
            + 0.139 * hit
            - 0.068 * grip
            - 0.053 * noon
            + 0.051 * tune
            - 0.054 * last
            + 0.087 * bow,
            -0.031
            - 0.014 * cos(p)
            - 0.069 * walk
            - 0.04 * walk * cos(2 * p)
            - 0.038 * summon
            - 0.06 * ring_
            - 0.029 * wait
            - 0.097 * cry
            - 0.048 * echo
            - 0.094 * hit
            - 0.064 * grip
            - 0.037 * noon
            - 0.077 * tune
            - 0.034 * last
            - 0.153 * spill
            - 0.136 * bow,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.204 * F * cos(phase) + 0.146 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.231 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Coat.{s}",
            Q(
                X,
                0.021 * sin(phase)
                - 0.093 * walk
                - 0.118 * walk * cos(phase)
                - 0.066 * ring_
                + 0.037 * wait
                - 0.097 * cry
                + 0.062 * echo
                - 0.094 * hit
                - 0.078 * grip
                - 0.119 * spill,
            )
            @ Q(
                Y,
                -s
                * (
                    0.023
                    + 0.022 * cos(phase)
                    + 0.141 * walk
                    + 0.089 * summon
                    + 0.126 * cry
                    + 0.116 * hit
                    + 0.094 * tune
                    + 0.24 * spill
                ),
            ),
            Z
            * (
                0.166 * walk
                + 0.063 * ring_
                + 0.1 * cry
                + 0.097 * hit
                + 0.043 * grip
                + 0.042 * tune
                + 0.267 * spill
            ),
        )
    rock = (
        0.083 * sin(2 * p)
        + 0.183 * walk * cos(p)
        - 0.183 * summon
        + 0.167 * ring_
        - 0.126 * wait
        + 0.193 * cry
        - 0.157 * echo
        + 0.21 * hit
        - 0.176 * grip
        + 0.176 * noon
        - 0.189 * tune
        + 0.169 * last
        - 0.245 * spill
    )
    key(
        "Napkin",
        Q(Y, -0.067 + 0.671 * rock)
        @ Q(X, -0.081 + 0.392 * rock - 0.092 * walk - 0.146 * bow),
    )
    key("Keys", Q(X, -0.139 + 0.611 * rock) @ Q(Y, rock))
    for j in range(4):
        key(
            f"Spoon.{j}",
            Q(X, -0.116 + 0.559 * rock + 0.059 * sin(2 * p + j))
            @ Q(Y, 0.823 * rock + 0.073 * cos(p + j)),
        )
    bend = Q(
        Z,
        0.062 * sin(p)
        - 0.102 * walk * cos(p)
        + 0.239 * summon
        - 0.248 * ring_
        + 0.259 * wait
        - 0.338 * cry
        + 0.196 * echo
        - 0.33 * hit
        + 0.236 * grip
        + 0.216 * noon
        - 0.127 * tune
        + 0.22 * last
        + 0.184 * spill,
    ) @ Q(
        X,
        0.006
        + 0.021 * cos(p)
        + 0.099 * walk
        - 0.117 * summon
        + 0.156 * ring_
        - 0.147 * wait
        + 0.186 * cry
        - 0.118 * echo
        - 0.242 * hit
        + 0.239 * grip
        - 0.116 * noon
        + 0.077 * tune
        - 0.137 * last
        + 0.349 * bow,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.101 * sin(p)
            + 0.143 * walk * cos(p)
            - 0.313 * summon
            + 0.217 * ring_
            - 0.182 * wait
            + 0.363 * cry
            - 0.223 * echo
            + 0.328 * hit
            - 0.262 * grip
            - 0.276 * noon
            + 0.209 * tune
            - 0.118 * last
            - 0.23 * bow,
        )
        @ Q(
            X,
            -0.123
            + 0.053 * cos(p)
            - 0.087 * walk
            - 0.133 * summon
            + 0.117 * ring_
            + 0.056 * wait
            - 0.267 * cry
            + 0.204 * echo
            + 0.162 * hit
            + 0.114 * grip
            - 0.156 * noon
            + 0.193 * tune
            - 0.166 * last
            + 0.276 * bow,
        )
        @ Q(
            Y,
            0.087
            + 0.038 * sin(p)
            - 0.151 * wait
            + 0.104 * cry
            - 0.143 * hit
            + 0.112 * last
            - 0.117 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.046
            + 0.033 * sin(2 * p)
            + 0.031 * walk
            + 0.121 * summon
            - 0.012 * ring_
            + 0.026 * wait
            + (0.156 + 0.021 * sin(8 * p)) * cry
            + 0.047 * echo
            + 0.102 * hit
            + 0.027 * grip
            + 0.122 * noon
            + 0.034 * tune
            + 0.147 * last
            - 0.028 * spill,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(f"Ear.{s}", Q(X, 0.056 * cos(p + s) + rock) @ Q(Y, s * 0.12 + 0.473 * rock))
        if s < 0:
            target = h + V(
                (
                    0.029 * cos(p)
                    + 0.067 * walk
                    + 0.133 * summon
                    + 0.024 * ring_
                    - 0.088 * wait
                    + 0.079 * cry
                    - 0.039 * echo
                    - 0.048 * hit
                    + 0.153 * grip
                    + 0.107 * noon
                    - 0.051 * tune
                    + 0.077 * last
                    + 0.011 * bow,
                    0.114 * walk * cos(p)
                    + 0.037 * summon
                    - 0.164 * ring_
                    + 0.027 * wait
                    - 0.121 * cry
                    + 0.046 * echo
                    + 0.067 * hit
                    - 0.091 * grip
                    - 0.046 * noon
                    - 0.094 * tune
                    + 0.068 * last
                    + 0.212 * bow,
                    0.048 * sin(p)
                    - 0.113 * walk
                    + 0.198 * summon
                    - 0.118 * ring_
                    + 0.127 * wait
                    + 0.107 * cry
                    - 0.192 * echo
                    + 0.121 * hit
                    - 0.209 * grip
                    + 0.178 * noon
                    - 0.137 * tune
                    + 0.21 * last
                    - 0.421 * bow,
                )
            )
            q = Q(Z, 0.182 * cos(p) + rock) @ Q(
                X,
                -0.09
                + 0.103 * sin(p)
                + 0.169 * walk
                - 0.312 * summon
                + 0.387 * ring_
                - 0.124 * wait
                + 0.179 * cry
                - 0.231 * echo
                + 0.223 * hit
                - 0.176 * grip
                - 0.261 * noon
                + 0.178 * tune
                - 0.179 * last
                + 0.432 * bow,
            )
            swing = (
                0.194 * sin(p)
                + 0.223 * walk * cos(p)
                - 0.726 * summon
                + 0.834 * ring_
                - 0.531 * wait
                + 0.667 * cry
                - 0.382 * echo
                + 0.624 * hit
                - 0.363 * grip
                - 0.749 * noon
                + 0.639 * tune
                - 0.587 * last
                + 0.451 * spill
            )
            key("Bell", Q(X, swing) @ Q(Y, rock))
            key("Clapper", Q(X, -0.573 * swing + 0.157 * sin(p * 5)))
        else:
            target = h + V(
                (
                    0.017 * cos(p)
                    + 0.019 * walk
                    - 0.047 * summon
                    + 0.049 * ring_
                    + 0.039 * wait
                    - 0.158 * cry
                    + 0.044 * echo
                    + 0.094 * hit
                    - 0.046 * grip
                    + 0.076 * noon
                    - 0.081 * tune
                    + 0.067 * last
                    + 0.081 * bow,
                    0.017 * sin(p)
                    - 0.039 * walk * cos(p)
                    + 0.019 * summon
                    - 0.066 * ring_
                    - 0.041 * wait
                    - 0.178 * cry
                    + 0.033 * echo
                    + 0.073 * hit
                    - 0.068 * grip
                    - 0.039 * noon
                    - 0.107 * tune
                    - 0.076 * last
                    - 0.087 * bow,
                    0.028 * sin(p)
                    + 0.057 * walk
                    + 0.031 * summon
                    + 0.059 * ring_
                    + 0.137 * wait
                    + 0.168 * cry
                    + 0.026 * echo
                    + 0.114 * hit
                    + 0.066 * grip
                    + 0.081 * noon
                    + 0.021 * tune
                    + 0.115 * last
                    - 0.139 * bow,
                )
            )
            q = Q(
                Y, -0.091 + rock * 0.614 - 0.144 * cry + 0.231 * hit + 0.361 * spill
            ) @ Q(
                X,
                0.047 * sin(p)
                + 0.084 * walk
                + 0.084 * summon
                + 0.147 * ring_
                - 0.109 * wait
                + 0.196 * cry
                - 0.124 * echo
                - 0.169 * hit
                + 0.157 * grip
                - 0.14 * noon
                + 0.094 * tune
                - 0.151 * last
                + 0.372 * bow,
            )
            key(
                "Lid",
                Q(
                    Y,
                    -0.014
                    + 0.037 * sin(2 * p)
                    + 0.048 * walk
                    - 0.163 * summon
                    - 0.117 * ring_
                    - 0.256 * wait
                    - 0.533 * cry
                    - 0.152 * echo
                    - 0.322 * hit
                    - 0.131 * grip
                    - 0.137 * noon
                    - 0.211 * tune
                    - 0.251 * last
                    - 0.359 * spill,
                ),
            )
            for j in range(2):
                key(
                    f"Steam.{j}",
                    Q(
                        Y,
                        0.187 * cos(2 * p + j)
                        + 0.79 * rock
                        + 0.279 * wait
                        + 0.301 * cry
                        + 0.171 * last
                        + 0.275 * bow,
                    ),
                )
            key(
                "Answer",
                Q(
                    Y,
                    0.222 * sin(p)
                    + 0.277 * walk
                    + 0.311 * summon
                    - 0.349 * ring_
                    + 0.441 * wait
                    - 0.761 * toss
                    + 0.43 * hit
                    - 0.196 * grip
                    + 0.411 * noon
                    - 0.247 * tune
                    + 0.389 * last
                    + 0.662 * bow,
                ),
                (q.inverted() @ (V((0, -2.056, 1.227)) - target - off) - (answer - h))
                * toss
                + Z * 0.196 * wait * (1 - toss),
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.721 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
