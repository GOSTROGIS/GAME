"""Pavel Keat. The Blind Reader.
Blender 4.3.2 -- pavelkeat.py -- pavel_keat/model.glb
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
rng = random.Random(6261)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Pavel Keat", bpy.data.armatures.new("Glass pen"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.733))
chest = V((0, 0.004, 0.944))
head = V((0, -0.041, 1.232))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.097 * s, 0.007, 0.755))
    k = V((0.134 * s, -0.04 - 0.039 * s, 0.435))
    h = V((0.162 * s, 0.011 - 0.079 * s, 0.151))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.184 * s, 0.004, 1.121))
    k = V((0.334 * s, -0.061, 0.898))
    h = V((0.272, -0.291, 0.934)) if s > 0 else V((-0.318, -0.262, 1.175))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.099 * Z, f"Forearm.{s}")
    joint(f"Coat.{s}", X * 0.133 * s + Z * 0.809, X * 0.274 * s + Z * 0.379, "Root")
pin = head + V((-0.069, -0.121, 0.164))
joint("Monocle", pin, pin - Z * 0.057, "Head")
digits = []
for j in range(5):
    p = (
        arms[-1][2] + V(((j - 1.5) * 0.026, -0.014, 0.097 - 0.004 * (j - 1) ** 2))
        if j < 4
        else arms[-1][2] + V((0.034, -0.007, 0.014))
    )
    digits.append(p)
    joint(f"Digit.{j}", p, p + Z * 0.066, "Hand.-1")
quill = legs[1][1] + V((0.084, 0.046, 0.006))
joint("Quill", quill, quill + Z * 0.169, "Shin.1")
for j in range(3):
    p = V((-0.216 + 0.053 * j, -0.109 - 0.057 * j, 0.837))
    joint(f"Pot.{j}", p, p - Z * 0.109, "Root")
book = arms[1][2] + V((-0.071, -0.031, 0.059))
joint("Page", book, book + Z * 0.136, "Hand.1")
mark = arms[-1][2] + Z * 0.103 + F * 0.069
joint("Mark", mark, mark + F * 0.088, "Hand.-1")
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
            if label == "Dry parchment":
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
    "Dry parchment", (0.277, 0.142, 0.081), 0.041, 0.687, cloth="linen"
)
shade = surface("Saddle", (0.11, 0.046, 0.021))
rose = surface("Brick", (0.219, 0.081, 0.051))
crease = surface("Hollow", (0.041, 0.013, 0.008))
black = surface("Carbon", (0.008, 0.004, 0.003))
white = surface("Sclera", (0.359, 0.306, 0.231))
iris = surface("Amber", (0.111, 0.053, 0.014))
glint = surface("Cold light", (0.953, 0.876, 0.774), light=0.529)
hair = surface("Raven", (0.019, 0.012, 0.009), 0.069, 0.437)
silver = surface("Lead", (0.224, 0.18, 0.116), 0.141, 0.496)
beard = surface("Umber", (0.071, 0.039, 0.021), 0.069, 0.532)
ash = surface("Shale", (0.046, 0.026, 0.016), 0.076, 0.491)
gold = surface("Buckle", (0.238, 0.141, 0.061), 0.76, 0.379)
rim = surface("Beaten rim", (0.364, 0.247, 0.114), 0.801, 0.328)
soot = surface("Gaiters", (0.046, 0.026, 0.013), 0.183, 0.501, cloth="iron")
wood = surface("Welt", (0.099, 0.053, 0.018), 0.149, 0.553)
leather = surface("Girdle", (0.192, 0.11, 0.039), 0.191, 0.496, cloth="linen")
gray = surface("Grain", (0.219, 0.171, 0.104), 0.102, 0.674)
cloth = surface("Court red", (0.094, 0.014, 0.009), 0.127, 0.656, cloth="linen")
wool = surface("Rag", (0.177, 0.047, 0.026), 0.123, 0.651)
silk = surface("Hose", (0.036, 0.022, 0.015), 0.141, 0.662, cloth="linen")
pale = surface("Cambric", (0.439, 0.329, 0.204), 0.068, 0.73, cloth="linen")
thread = surface("Flax thread", (0.384, 0.243, 0.107), 0.13, 0.649)
paper = surface("Vellum", (0.589, 0.432, 0.226), 0.047, 0.751)
iron = surface("Wrought clasp", (0.081, 0.057, 0.04), 0.794, 0.47)
ink = surface("Ink vial", (0.013, 0.007, 0.021), 0.354, 0.16)
salt = surface("Salt pane", (0.434, 0.448, 0.426), 0.797, 0.177, cloth="iron")
sky = surface("Blue tarnish", (0.121, 0.184, 0.202), 0.72, 0.237)
light = surface("Imprint", (0.183, 0.678, 0.832), 0.37, 0.24, 1.154)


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
        (-0.003, 0.071, 0.089, 0.024),
        (0.052, 0.091, 0.107, 0.009),
        (0.116, 0.104, 0.128, -0.002),
        (0.19, 0.102, 0.117, -0.009),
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
        - 0.016 * g(a, 0.073, 0.022) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.021 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.026 * g(x, 0, 0.014) * g(z, 0.102, 0.049)
        + 0.045 * g(x, 0, 0.019) * g(z, 0.076, 0.013)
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
        0.024 + 0.00083 * cos(9 * t) - 0.0064 * (x / 0.039) ** 2 + 0.002 * sin(4 * t),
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
for s in sides:
    for j in range(5):
        line(
            lambda t: skin_at(
                s * (0.014 + 0.021 * t + 0.003 * j), 0.066 - 0.043 * t, 0.00047
            ),
            0.00079,
            face,
            shade,
            10,
            4,
        )
    for i in range(33):
        v = i / 33
        p = skin_at(s * (0.001 + 0.046 * v), 0.038 + 0.006 * sin(pi * v), 0.002)
        arc(
            [
                p,
                p + F * 0.007 - X * s * 0.003,
                skin_at(s * (0.016 + 0.031 * v), 0.032 - 0.013 * v, 0.007),
                skin_at(s * (0.03 + 0.027 * v), 0.026 - 0.018 * v, 0.002),
            ],
            lambda t: 0.0024 * (1 - 0.953 * t * t),
            face,
            ash if i % 3 else beard,
            9,
            4,
        )
    for j in range(34):
        a = s * (1.17 + 1.961 * j / 33)
        top = skull(0.184, a)
        r = rand(0.107, 0.232)
        arc(
            [
                top,
                top + X * 0.013 * s + Y * 0.019 - Z * 0.038,
                top + X * 0.023 * s + Y * 0.033 - Z * 0.081,
                top + X * 0.009 * s + Y * 0.051 - Z * r,
            ],
            lambda t: (0.005 if j % 3 else 0.011) * (1 - 0.974 * t**3),
            face,
            rng.choice((ash, hair, hair, beard)),
            15,
            5,
        )
    for j in range(29):
        p = (
            head
            + X * s * (0.089 + 0.014 * sin(j))
            + Z * (0.125 + 0.007 * cos(j))
            + F * (0.022 + 0.024 * sin(2.399 * j))
        )
        arc(
            [
                p,
                p - Z * 0.056 + X * s * 0.011,
                p + F * 0.021 - X * s * 0.007 - Z * 0.084,
                p + F * 0.038 - X * s * 0.018 - Z * 0.117,
            ],
            lambda t: 0.0033 * (1 - 0.975 * t),
            face,
            ash if j % 3 else hair,
            11,
            4,
        )
for j in range(97):
    a = j * 2.399
    r = rand(0.008, 0.031)
    q = skin_at(r * sin(a), -0.004 + 0.008 * cos(a), 0.001)
    arc(
        [
            q,
            q + F * 0.009 - Z * 0.012,
            q + Z * (-0.039 + 0.004 * sin(a)) - X * 0.006 * cos(2 * a),
            q + Y * 0.016 - Z * rand(0.039, 0.071),
        ],
        lambda t: 0.0033 * (1 - 0.934 * t * t),
        face,
        rng.choice((silver, silver, beard, ash)),
        9,
        5,
    )
for j in range(4):
    p = skin_at(-0.01, 0.099 - 0.009 * j, 0.001)
    line(lambda t: p + Y * (0.014 * t) + X * 0.003 * t, 0.0012, face, rose, 4, 4)


def hat(t, v):
    a = v * tau
    z, r = profile(
        [
            (0.162, 0.118),
            (0.186, 0.136),
            (0.211, 0.123),
            (0.237, 0.136),
            (0.249, 0.122),
            (0.286, 0.112),
            (0.291, 0.061),
            (0.297, 0.013),
        ],
        t,
    )
    r += 0.006 * cos(11 * a + 3 * t)
    return head + V(
        (
            r * sin(a) + 0.026 * t,
            0.013 - r * 1.126 * cos(a),
            z + 0.011 * sin(5 * a) * t - 0.008 * sin(a),
        )
    )


grid(26, 53, lambda t, v: (hat(t, v), face, (v, t)), leather)
for i in (0.034, 0.104, 0.219):
    line(lambda t: hat(i, t), 0.006, face, wood if i != 0.104 else gold, 51, 6)
for j in range(19):
    a = j * tau / 19
    d = X * sin(a) + F * cos(a)
    u = Z.cross(d)
    c = head + d * (0.141 + 0.006 * cos(a)) + Y * 0.014 + Z * (0.171 - 0.008 * sin(a))
    peak = c + d * 0.019 + Z * (0.067 if j % 3 else 0.037) + X * 0.008
    left, right = c - u * 0.023, c + u * 0.023
    grid(
        3,
        5,
        lambda t, v: (
            left.lerp(right, v).lerp(peak, t) + d * 0.009 * sin(pi * v) * (1 - t),
            face,
            (t, v),
        ),
        salt if j % 3 else sky,
    )
    arc([left, peak, right], 0.002, face, gold, 11, 5)
    stud(c + d * 0.01, 0.004, face, rim)
w = group("Monocle")
q = pin + V((0.027, -0.032, -0.053))
line(lambda t: pin.lerp(q - X * 0.037, t), 0.005, w, gold, 5, 7)
stud(pin, 0.009, w, rim, 8)
loop(q, X * 0.034, Z * 0.034, 0.0037, w, gold, 27)
stud(q - X * 0.035, 0.006, w, rim)
line(
    lambda t: q + Z * 0.031 * cos(t + 0.421) + X * 0.031 * sin(t + 0.421),
    0.0013,
    w,
    glint,
    11,
    4,
)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.016 - 0.025 * t, 1.106 + 0.172 * t)),
    lambda t: 0.081 - 0.033 * t,
    lambda t: mix("Chest", "Head", ease((t - 0.43) / 0.48)),
    skin,
    18,
    21,
)


def bodice(t, v):
    h, x, d = profile(
        [
            (0.617, 0.244, 0.17),
            (0.709, 0.222, 0.18),
            (0.827, 0.186, 0.159),
            (0.913, 0.193, 0.156),
            (1.051, 0.216, 0.164),
            (1.133, 0.196, 0.131),
            (1.193, 0.137, 0.112),
        ],
        t,
    )
    a = tau * v
    r = 0.007 * cos(13 * a - 5 * t)
    return V(
        (
            (x + r) * sin(a),
            -(d + r) * cos(a),
            h + 0.057 * sin(4 * a + 3 * t) * max(0, 1 - 5 * t),
        )
    )


def wear(t):
    return mix("Root", "Chest", ease((t - 0.376) / 0.259))


grid(29, 47, lambda t, v: (bodice(t, v), wear(t), (v, t)), cloth)
for i in range(4):
    u = 0.409 + 0.093 * i
    c = bodice(u, 0)
    arc(
        [c - X * 0.042, c + F * 0.017 + Z * 0.004, c + X * 0.033 + Z * 0.012],
        0.005,
        wear(u),
        gold,
        9,
        5,
    )
    for s in sides:
        stud(
            c + X * s * 0.033 + F * 0.006 + Z * (0.012 if s > 0 else 0),
            0.008,
            wear(u),
            iron,
        )
for s in sides:

    def collar(t, v):
        a = s * (0.376 + 2.767 * v)
        return V(
            (
                (0.126 + 0.071 * t) * sin(a),
                -(0.117 + 0.048 * t) * cos(a),
                1.086 + t * (0.069 + 0.128 * v + 0.042 * sin(pi * v)),
            )
        )

    grid(11, 27, lambda t, v: (collar(t, v), body, (v, t)), wool, s < 0)
    line(lambda v: collar(0.976, v), 0.005, body, leather, 24, 5)
    arc(
        [
            Z * 1.201 + X * s * 0.084 + Y * 0.026,
            Z * 1.177 + X * s * 0.083 + F * 0.089,
            Z * 1.109 + F * 0.137,
            Z * 1.04 + F * 0.169,
        ],
        lambda t: 0.024 - 0.019 * t,
        body,
        pale,
        13,
        7,
    )

    def coat(t, v):
        a = s * ((0.069 if s < 0 else 1.033) + (pi - (0.069 if s < 0 else 1.033)) * v)
        x = 0.339 - 0.128 * t + 0.007 * cos(9 * a)
        z = 0.217 + 0.106 * v + 0.077 * cos(9 * a) + (0.211 if s > 0 else 0)
        if v > 0.71:
            z = z * (1 - ease((v - 0.71) / 0.29)) + 0.329 * ease((v - 0.71) / 0.29)
        return V(
            (x * sin(a), -x * 0.968 * cos(a) + 0.082 * (1 - t), z + t * (0.829 - z))
        )

    def seam(t, v):
        f = ease((v - 0.71) / 0.29) * 0.5
        u = ease((t - 0.473) / 0.413)
        return (
            (f"Coat.{s}", (1 - f) * (1 - u)),
            (f"Coat.{-s}", f * (1 - u)),
            ("Root", u),
        )

    grid(23, 44, lambda t, v: (coat(t, v), seam(t, v), (v, t)), cloth, s < 0)
    for j in (0.033, 0.119, 0.822):
        line(lambda t: coat(t, j), 0.004, lambda t: seam(t, j), wool, 17, 5)
    if s < 0:

        def patch(t, v):
            u = 0.181 + 0.397 * t + 0.073 * sin(23 * v)
            q = 0.008 + 0.393 * v
            return coat(u, q) + V((-0.013, -0.013, 0)), seam(u, q), (v, t)

        grid(19, 26, patch, leather, True)
        for j in range(26):
            v = 0.014 + 0.038 * j
            for t in (0.034, 0.963):
                p, w, _ = patch(t, v)
                line(
                    lambda u: p + Z * 0.027 * (u - 0.41) + X * 0.009 * (u - 0.5),
                    0.0021,
                    w,
                    pale,
                    3,
                    4,
                )


def belt(t, v):
    a = tau * v
    return V((0.211 * sin(a), -0.189 * cos(a), 0.783 - 0.034 * sin(a) + 0.064 * t))


grid(5, 44, lambda t, v: (belt(t, v), hip, (t, v)), leather)
for i in (0.08, 0.94):
    line(lambda t: belt(i, t), 0.004, hip, wood, 34, 5)
q = belt(0.513, 0) + F * 0.011
for s in sides:
    arc(
        [
            q + X * s * 0.041,
            q + X * s * 0.041 + Z * 0.031,
            q + Z * 0.031,
            q - X * s * 0.041 + Z * 0.031,
            q - X * s * 0.041,
        ],
        0.006,
        hip,
        rim,
        14,
        6,
    )
    q = q - Z * 0.03
line(lambda t: belt(0.5, 0) + F * 0.013 + X * (t - 0.5) * 0.071, 0.005, hip, gold, 3)
for j in range(3):
    p = V((-0.216 + 0.053 * j, -0.109 - 0.057 * j, 0.837))
    w = group(f"Pot.{j}")
    arc(
        [
            p + X * 0.048 + Y * 0.056,
            p,
            p + F * 0.052 - Z * 0.051,
            p + F * 0.083 - Z * 0.104,
        ],
        0.009,
        w,
        wood,
        8,
        6,
    )
    p = p + F * 0.083 - Z * 0.104
    line(
        lambda t: p - Z * t * 0.117,
        lambda t: 0.019 + 0.017 * ease(t / 0.36),
        w,
        ink,
        9,
        12,
    )
    oval(p - Z * 0.117, X * 0.036, Y * 0.036, Z * 0.006, iron, w, 14, 5)
    for t in (0.019, 0.111):
        ring(p - Z * t, Z, 0.026 if t < 0.1 else 0.036, w, gold, 0.004, 14)
    stud(p, 0.016, w, leather)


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
    sleeve(a, k, 0.103, 0.091, w, silk)
    for j in range(4):
        ring(a.lerp(k, 0.459 + 0.121 * j), k - a, 0.096 - 0.003 * j, w, silk, 0.014, 14)
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.084, 0.059, w, silk)
    for j in range(5):
        ring(k.lerp(h, 0.131 * j + 0.407), h - k, 0.081 - 0.006 * j, w, soot, 0.014, 16)
    ring(k, h - k, 0.091, w, wood, 0.016, 17)
    oval(k + F * 0.084, X * 0.022, Y * 0.012, Z * 0.017, gold, w, 11, 6)
    w = group(f"Foot.{s}")
    d = (F + X * 0.19 * s).normalized()
    u = Z.cross(d)

    def shoe(t, v):
        q, x, z, r = profile(
            [
                (-0.079, 0.003, 0.069, 0.003),
                (-0.074, 0.059, 0.081, 0.079),
                (0.007, 0.069, 0.082, 0.107),
                (0.077, 0.067, 0.073, 0.069),
                (0.158, 0.07, 0.059, 0.055),
                (0.207, 0.068, 0.049, 0.043),
                (0.236, 0.061, 0.048, 0.042),
                (0.242, 0.002, 0.044, 0.002),
            ],
            t,
        )
        return (
            h
            + d * q
            + u * x * cos(tau * v)
            + Z * (max(0.00032, z + r * sin(tau * v)) - 0.151)
        )

    grid(19, 21, lambda t, v: (shoe(t, v), w, (t, v)), soot)
    for j in (0.41, 0.46, 0.713):
        line(lambda t: shoe(j, t * 0.5), 0.004, w, wood, 14)
    for j in (0.0, 0.5):
        line(lambda t: shoe(0.121 + 0.779 * t, j), 0.004, w, wood, 21)
    oval(h + d * 0.08 - Z * 0.133, d * 0.161, u * 0.077, Z * 0.017, wood, w, 23, 8)
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.087, 0.078, w, cloth)
    for i in range(3):
        ring(
            a.lerp(k, 0.066 + 0.116 * i),
            k - a,
            0.093,
            w,
            wool if i == 0 else cloth,
            0.014,
            16,
        )
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.083, 0.042, w, cloth)
    arc(
        [
            k + X * s * 0.071,
            k + X * s * 0.099 - Z * 0.049,
            k + X * s * 0.107 - Z * 0.197,
        ],
        lambda t: 0.036 * (1 - 0.98 * t),
        w,
        wool,
        11,
        7,
    )
    sleeve(k.lerp(h, 0.627), h, 0.068, 0.042, w, pale)
    for j in range(14):
        p = (
            k.lerp(h, rand(0.673, 0.957))
            + F * rand(0.042, 0.054)
            + X * rand(-0.031, 0.031)
        )
        stud(p, rand(0.002, 0.006), w, ink)
    w = group(f"Hand.{s}")
    if s < 0:
        oval(h + Z * 0.046, X * 0.055, Y * 0.032, Z * 0.071, skin, w, 16, 10)
        for j, c in enumerate(digits):
            b = group(f"Digit.{j}")
            if j == 4:
                points = [
                    c,
                    c + X * 0.031 + F * 0.019 + Z * 0.037,
                    c + F * 0.037 + Z * 0.084,
                ]
            else:
                x = (j - 1) * 0.007
                points = [
                    c,
                    c + Z * 0.048 + X * x,
                    c + Z * (0.096 - 0.017 * j) + X * x * 1.9 + F * (0.017 + 0.019 * j),
                ]
            arc(points, lambda t: 0.014 - 0.005 * t, b, skin, 11, 7)
            stud(points[-1], 0.009, b, skin)
            stud(c, 0.014, b, skin)
            ring(points[1], points[-1] - c, 0.011, b, shade, 0.0012, 9)
            oval(points[-1] + F * 0.008, X * 0.006, Y * 0.002, Z * 0.008, gray, b, 9, 5)
    else:
        oval(h, X * 0.063, Y * 0.046, Z * 0.046, skin, w, 13, 7)
        for j in range(4):
            c = h + X * (j - 1.5) * 0.024
            arc(
                [
                    c,
                    c + F * 0.051,
                    c + F * 0.093 + Z * 0.029,
                    c + F * 0.133 + Z * 0.078,
                ],
                lambda t: 0.014 - 0.004 * t,
                w,
                skin,
                11,
                6,
            )
        arc(
            [
                h - X * 0.029,
                h - X * 0.071 + F * 0.029,
                h - X * 0.091 + Z * 0.073 + F * 0.078,
            ],
            0.017,
            w,
            skin,
            9,
            6,
        )
w = group("Quill")


def feather(t):
    return (
        quill
        + X * (0.019 + 0.169 * t * t)
        + Z * (-0.053 + 0.337 * t)
        + Y * (0.046 * sin(pi * t))
    )


line(feather, lambda t: 0.005 - 0.004 * t, w, thread, 19, 6)
for s in sides:
    for j in range(34):
        t = 0.271 + 0.711 * j / 34
        c = feather(t)
        q = feather(t + 0.058) + X * s * 0.034 * sin(pi * (t - 0.271) / 0.711) ** 0.476
        arc(
            [c, q.lerp(c, 0.514) + Z * 0.009, q],
            lambda t: 0.005 - 0.004 * t,
            w,
            wood if j % 9 < 3 else paper,
            5,
            4,
        )
w = group("Hand.1")
# The ledger opens about a tilted spine. Ribbed notes stand proud of the
# paper so his sister can read the signs with her fingertips.
up = (Z + Y * 0.559).normalized()
normal = X.cross(up)


def leaf(t, v, s, r=0):
    return (
        book
        + up * (0.267 * t - 0.047)
        + X * s * 0.191 * v
        + normal * (r + 0.034 * sin(v * 2.661) - 0.031 * v)
    )


for s in sides:
    grid(11, 18, lambda t, v: (leaf(t, v, s, -0.023), w, (v, t)), wood, s < 0)
    for i in range(3):
        r = -0.011 + 0.011 * i
        grid(
            8,
            13,
            lambda t, v: (leaf(t * 0.967 + 0.017, v * 0.966, s, r), w, (v, t)),
            paper if i == 2 else gray,
            s < 0,
        )
        for t in (0.01, 0.989):
            line(lambda v: leaf(t, v, s, r), 0.003, w, gray, 12, 4)
    line(lambda t: leaf(t, 0.984, s, -0.023), 0.009, w, gold, 8, 6)
    for j in range(3):
        t = 0.179 + 0.311 * j

        def script(u):
            return leaf(t + 0.029 * sin(4 * tau * u), 0.139 + 0.371 * u, s, 0.014)

        line(script, 0.002, w, ink, 22, 4)
        for i in range(4):
            line(
                lambda v: leaf(t + 0.107 * v, 0.591 + 0.083 * i + 0.034 * v, s, 0.015),
                0.002,
                w,
                ink,
                4,
                4,
            )
        loop(leaf(t, 0.711, s, 0.014), X * 0.023, up * 0.017, 0.002, w, ink, 11, 4)
        line(
            lambda v: leaf(t - 0.079, 0.167 + 0.71 * v, s, -0.027), 0.002, w, rim, 9, 5
        )
line(lambda t: leaf(t, 0, 1, -0.021), 0.015, w, leather, 6, 9)
w = group("Page")
grid(
    9,
    11,
    lambda t, v: (leaf(0.019 + 0.928 * t, v * 0.946, -1, 0.019 + 0.031 * v), w, (v, t)),
    paper,
    True,
)
for j in range(6):
    t = 0.123 + 0.134 * j
    line(
        lambda v: leaf(
            t + 0.013 * sin(15 * v + j),
            0.106 + 0.671 * v,
            -1,
            0.024 + 0.031 * (0.106 + 0.671 * v),
        ),
        0.0021,
        w,
        ink,
        14,
        4,
    )
w = group("Mark")
loop(mark, X * 0.026, Z * 0.037, 0.004, w, light, 17, 5)
for j in range(5):
    a = (j - 2) * 0.521
    d = Z * cos(a) + X * sin(a)
    line(lambda t: mark + d * (0.027 + t * 0.061), 0.003, w, light, 5, 5)
mesh.finish("The Blind Reader")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    lift = cue(2, 12, 18, 27)
    turn = cue(9, 24, 31, 43)
    copy = cue(23, 34, 38, 49)
    cast = cue(33, 46, 51, 63)
    line = cue(37, 48, 48, 63)
    close = cue(48, 62, 71, 86)
    hit = beat("Hit", 0.019, 0.149, 0.218, 0.571)
    settle = beat("Hit", 0.211, 0.517, 0.688, 0.947)
    salute = beat("Victory", 0.026, 0.213, 0.344, 0.542)
    count = beat("Victory", 0.211, 0.486, 0.563, 0.786)
    write = beat("Victory", 0.477, 0.739, 0.811, 0.949)
    drop = beat("Yield", 0.034, 0.482)
    read = beat("Yield", 0.358, 0.953)
    off = V(
        (
            0.014 * sin(p)
            + 0.029 * walk * cos(p)
            - 0.039 * lift
            + 0.063 * turn
            + 0.079 * copy
            - 0.082 * cast
            + 0.037 * close
            + 0.094 * hit
            - 0.058 * settle
            - 0.061 * salute
            + 0.063 * count
            + 0.032 * write
            + 0.081 * drop,
            0.008 * cos(p)
            + 0.027 * lift
            + 0.057 * turn
            - 0.038 * copy
            - 0.109 * cast
            + 0.042 * close
            + 0.084 * hit
            - 0.069 * settle
            - 0.038 * salute
            + 0.047 * count
            - 0.051 * write
            + 0.074 * read,
            -0.021
            - 0.011 * cos(p)
            - 0.057 * walk
            - 0.037 * walk * cos(2 * p)
            - 0.036 * lift
            - 0.028 * turn
            - 0.051 * copy
            - 0.084 * cast
            - 0.044 * close
            - 0.073 * hit
            - 0.088 * settle
            - 0.027 * salute
            - 0.064 * count
            - 0.036 * write
            - 0.113 * drop
            - 0.098 * read,
        )
    )
    key("Root", Q(), off)
    sway = (
        0.063 * sin(2 * p)
        + 0.191 * walk * cos(p)
        - 0.139 * lift
        + 0.186 * turn
        - 0.138 * copy
        + 0.176 * cast
        - 0.151 * close
        + 0.169 * hit
        - 0.162 * settle
        + 0.166 * salute
        - 0.148 * count
        + 0.164 * write
        - 0.213 * read
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.164 * F * cos(phase) + 0.118 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.226 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Coat.{s}",
            Q(
                X,
                0.014 * sin(phase)
                - 0.143 * walk
                - 0.16 * walk * cos(phase)
                - 0.081 * turn
                + 0.037 * copy
                - 0.094 * cast
                - 0.122 * hit
                - 0.096 * settle
                - 0.163 * drop,
            )
            @ Q(
                Y,
                -s
                * (
                    0.026
                    + 0.021 * cos(phase)
                    + 0.121 * walk
                    + 0.116 * turn
                    + 0.179 * cast
                    + 0.142 * hit
                    + 0.139 * write
                    + 0.24 * drop
                ),
            ),
            Z
            * (
                0.119 * walk
                + 0.036 * copy
                + 0.078 * cast
                + 0.079 * hit
                + 0.088 * settle
                + 0.178 * drop
            ),
        )
    key(
        "Quill",
        Q(X, 0.573 * sway)
        @ Q(
            Y,
            0.073 * sin(p)
            + 0.127 * walk
            + 0.079 * turn
            + 0.142 * cast
            + 0.127 * hit
            + 0.143 * salute
            + 0.183 * read,
        ),
    )
    for j in range(3):
        key(
            f"Pot.{j}",
            Q(X, -0.087 + sway + 0.039 * sin(3 * p + 0.74 * j))
            @ Q(Y, 0.711 * sway + 0.076 * cos(p + j)),
        )
    bend = Q(
        Z,
        0.063 * cos(p)
        - 0.112 * walk * cos(p)
        + 0.192 * lift
        + 0.286 * turn
        - 0.193 * copy
        + 0.327 * cast
        - 0.246 * close
        - 0.307 * hit
        + 0.219 * settle
        + 0.146 * salute
        - 0.241 * count
        + 0.123 * write
        + 0.188 * read,
    ) @ Q(
        X,
        0.021
        + 0.016 * sin(p)
        + 0.132 * walk
        - 0.067 * lift
        - 0.125 * turn
        + 0.177 * copy
        + 0.187 * cast
        - 0.139 * close
        - 0.241 * hit
        + 0.243 * settle
        - 0.147 * salute
        + 0.149 * count
        - 0.079 * write
        + 0.448 * read,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.121
            + 0.136 * sin(p)
            + 0.121 * walk * cos(p)
            - 0.293 * lift
            - 0.449 * turn
            + 0.378 * copy
            - 0.246 * cast
            + 0.331 * close
            + 0.361 * hit
            - 0.261 * settle
            - 0.291 * salute
            + 0.404 * count
            - 0.311 * write
            - 0.284 * read,
        )
        @ Q(
            X,
            -0.073
            + 0.037 * cos(p)
            - 0.083 * walk
            - 0.118 * lift
            + 0.141 * turn
            + 0.146 * copy
            - 0.197 * cast
            + 0.221 * close
            + 0.166 * hit
            + 0.134 * settle
            - 0.146 * salute
            + 0.097 * count
            + 0.216 * write
            + 0.152 * read,
        ),
    )
    key(
        "Monocle",
        Q(
            Y,
            0.027 * sin(p)
            + 0.064 * walk
            - 0.576 * lift
            - 0.251 * turn
            + 0.046 * copy
            - 0.134 * cast
            - 0.531 * hit
            + 0.076 * settle
            - 0.389 * salute
            + 0.104 * count
            - 0.259 * write
            - 0.468 * read,
        ),
    )
    for s, (a, k, h) in arms.items():
        if s < 0:
            target = h + V(
                (
                    0.027 * cos(p)
                    + 0.058 * walk
                    + 0.111 * lift
                    - 0.053 * turn
                    + 0.237 * copy
                    + 0.214 * cast
                    - 0.047 * close
                    - 0.053 * hit
                    + 0.149 * settle
                    + 0.101 * salute
                    + 0.147 * count
                    + 0.254 * write
                    + 0.081 * drop,
                    0.129 * walk * cos(p)
                    + 0.081 * lift
                    + 0.021 * turn
                    - 0.116 * copy
                    - 0.177 * cast
                    + 0.058 * close
                    + 0.068 * hit
                    - 0.139 * settle
                    - 0.112 * salute
                    - 0.084 * count
                    - 0.109 * write
                    + 0.089 * read,
                    0.039 * sin(p)
                    - 0.121 * walk
                    + 0.122 * lift
                    - 0.067 * turn
                    - 0.119 * copy
                    - 0.097 * cast
                    + 0.131 * close
                    + 0.071 * hit
                    - 0.144 * settle
                    + 0.173 * salute
                    - 0.089 * count
                    - 0.184 * write
                    - 0.353 * read,
                )
            )
            q = (
                Q(Z, 0.129 * cos(p) + sway)
                @ Q(
                    X,
                    0.041
                    + 0.106 * sin(p)
                    + 0.241 * walk
                    + 0.098 * lift
                    + 0.288 * turn
                    + 0.916 * copy
                    + 1.163 * cast
                    + 0.181 * close
                    + 0.472 * hit
                    + 0.926 * settle
                    + 0.181 * salute
                    + 0.611 * count
                    + 1.315 * write
                    + 1.362 * read,
                )
                @ Q(
                    Y,
                    0.013
                    + 0.123 * cos(p)
                    + 0.23 * walk
                    + 0.287 * lift
                    - 0.362 * turn
                    + 0.699 * copy
                    - 0.188 * cast
                    + 0.331 * hit
                    - 0.171 * salute
                    + 0.693 * write
                    - 0.256 * read,
                )
            )
            for j in range(5):
                u = 26 + 3 * j
                key(
                    f"Digit.{j}",
                    Q(
                        X,
                        (0.141, 0.276, 0.439, 0.693, -0.138)[j]
                        + 0.131 * sin(p + j)
                        + 0.203 * walk
                        + 0.147 * lift
                        + 0.283 * turn
                        + 0.47 * cue(u, u + 4, u + 7, u + 13)
                        - 0.133 * cast
                        + 0.213 * close
                        + 0.497 * hit
                        + 0.219 * settle
                        - 0.127 * salute
                        + 0.331 * count
                        + 0.172 * write
                        + 0.413 * drop,
                    )
                    @ Q(
                        Y,
                        0.043 * (j - 1.5)
                        + 0.081 * sin(p + 0.46 * j)
                        + 0.093 * turn
                        - 0.089 * cast
                        + 0.167 * hit
                        - 0.133 * write,
                    ),
                )
            key(
                "Mark",
                Q(
                    Y,
                    0.153 * sin(p)
                    + 0.33 * walk
                    + 0.197 * lift
                    - 0.32 * turn
                    + 0.417 * copy
                    + 1.624 * line
                    - 0.316 * hit
                    + 0.514 * salute
                    - 0.376 * write
                    + 0.337 * read,
                ),
                (q.inverted() @ (V((0, -2.053, 1.116)) - target - off) - (mark - h))
                * line,
            )
        else:
            target = h + V(
                (
                    0.012 * cos(p)
                    + 0.023 * walk
                    + 0.037 * lift
                    - 0.072 * turn
                    + 0.041 * copy
                    + 0.123 * cast
                    - 0.021 * close
                    + 0.096 * hit
                    - 0.027 * settle
                    + 0.063 * salute
                    - 0.042 * count
                    - 0.062 * write
                    + 0.048 * drop,
                    0.012 * sin(p)
                    - 0.062 * walk * cos(p)
                    + 0.013 * lift
                    - 0.043 * turn
                    - 0.063 * copy
                    + 0.037 * cast
                    - 0.063 * close
                    + 0.059 * hit
                    - 0.067 * settle
                    - 0.043 * salute
                    - 0.066 * count
                    - 0.057 * write
                    - 0.124 * read,
                    0.012 * cos(p)
                    + 0.038 * walk
                    + 0.039 * lift
                    + 0.078 * turn
                    - 0.019 * copy
                    - 0.087 * cast
                    + 0.076 * close
                    + 0.091 * hit
                    + 0.041 * settle
                    + 0.063 * salute
                    + 0.027 * count
                    + 0.038 * write
                    - 0.078 * read,
                )
            )
            q = Q(
                Y,
                0.073
                + 0.713 * sway
                - 0.119 * turn
                + 0.217 * cast
                + 0.316 * hit
                + 0.297 * drop,
            ) @ Q(
                X,
                0.046 * sin(p)
                + 0.073 * walk
                + 0.083 * lift
                + 0.174 * turn
                - 0.091 * copy
                + 0.169 * cast
                - 0.103 * close
                - 0.174 * hit
                + 0.162 * settle
                - 0.115 * salute
                + 0.103 * count
                - 0.091 * write
                + 0.27 * read,
            )
            key(
                "Page",
                Q(
                    up,
                    -0.139
                    - 0.073 * sin(p)
                    - 0.109 * walk
                    - 0.439 * lift
                    - 0.916 * turn
                    - 0.148 * copy
                    - 0.411 * cast
                    - 0.579 * close
                    - 0.964 * hit
                    - 0.109 * settle
                    - 0.421 * salute
                    - 0.683 * count
                    - 0.297 * write
                    - 1.047 * drop,
                ),
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.587 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
