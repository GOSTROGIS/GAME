"""Iro. Thirteen unlit bells and the windless road.
Blender 4.3.2 -- iropennant.py -- iro_pennant_without_wind/model.glb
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
rng = random.Random(98044)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Iro", bpy.data.armatures.new("Weatherless"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.071))
chest = V((0, 0.004, 1.328))
head = V((0, -0.026, 1.939))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.117 * s, 0.008, 1.082))
    k = V((0.159 * s, -0.063 - 0.014 * s, 0.612))
    h = V((0.236 * s, 0.011 - 0.052 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.187 * F, f"Shin.{s}")
    a = V((0.207 * s, 0.018, 1.739))
    k = V((-0.363, -0.031, 1.432)) if s < 0 else V((0.343, -0.011, 1.402))
    h = V((-0.487, -0.331, 1.482)) if s < 0 else V((0.483, -0.144, 1.117))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.118 * F if s < 0 else h - 0.126 * Z, f"Forearm.{s}")
    joint(
        f"Skirt.{s}", V((0.154 * s, 0.05, 1.217)), V((0.277 * s, 0.067, 0.617)), "Root"
    )
    joint(
        f"Trail.{s}", V((0.106 * s, 0.173, 1.241)), V((0.173 * s, 0.241, 0.694)), "Root"
    )
    joint(f"Braid.{s}", head + 0.112 * X * s, head + 0.119 * X * s - Z * 0.142, "Head")
grip = V((-0.494, -0.401, 1.471))
joint("Staff", grip, grip + 0.453 * Z, "Hand.-1")
joint("Fingers", arms[1][-1] - 0.103 * Z, arms[1][-1] - 0.204 * Z, "Hand.1")
joint("Satchel", V((-0.126, -0.188, 1.292)), V((-0.217, -0.214, 1.032)), "Root")
joint("Scroll", V((0.149, -0.168, 1.295)), V((0.177, -0.182, 1.138)), "Root")
joint("Lappet", V((-0.064, -0.18, 1.273)), V((-0.12, -0.254, 0.637)), "Root")
joint("Crest", head + Z * 0.181 - X * 0.076, head + Z * 0.226 - X * 0.162, "Head")
banner = grip + Z * 0.558 - X * 0.016
for j in range(6):
    p = banner - X * 0.064 * j - Z * 0.04 * j
    joint(f"Silk.{j}", p, p - X * 0.064 - Z * 0.04, "Staff" if not j else f"Silk.{j-1}")
for j in range(13):
    a, k, h = arms[1]
    if j < 7:
        p = a.lerp(k, (j + 0.2) / 7)
        parent = "Arm.1"
    else:
        p = k.lerp(h, (j - 6.8) / 6)
        parent = "Forearm.1"
    p += X * 0.084 + F * 0.072
    joint(f"Bell.{j}", p, p - 0.047 * Z, parent)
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
            if label == "Olive":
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


skin = mesh.front = surface("Olive", (0.36, 0.228, 0.159), rough=0.636, cloth="linen")
shade = surface("Crow shade", (0.146, 0.061, 0.037))
rose = surface("Stone rose", (0.267, 0.101, 0.077))
crease = surface("Crease", (0.066, 0.026, 0.017))
black = surface("Lashes", (0.011, 0.007, 0.004))
white = surface("Sclera", (0.383, 0.313, 0.263))
iris = surface("Pearl gray", (0.047, 0.065, 0.051))
glint = surface("Window", (0.953, 0.879, 0.793), light=0.415)
hair = surface("Pewter hair", (0.197, 0.177, 0.172), 0.071, 0.487)
silver = surface("Brighter strands", (0.328, 0.304, 0.291), 0.033, 0.526)
ash = surface("Graphite", (0.103, 0.081, 0.074), 0.117, 0.571)
gold = surface("Aged brass", (0.37, 0.236, 0.118), 0.73, 0.388)
rim = surface("Bell polish", (0.558, 0.433, 0.287), 0.761, 0.372)
soot = surface("Stand ash", (0.043, 0.026, 0.017), 0.164, 0.466, cloth="iron")
wood = surface("Alder", (0.086, 0.046, 0.026), 0.126, 0.521, cloth="linen")
leather = surface("Road dust", (0.133, 0.094, 0.066), 0.094, 0.66, cloth="iron")
gray = surface("Stone flax", (0.233, 0.209, 0.186), 0.093, 0.757, cloth="linen")
cloth = surface("Iron linen", (0.146, 0.132, 0.122), 0.067, 0.741, cloth="linen")
pale = surface("Fretwork", (0.443, 0.37, 0.279), 0.072, 0.61, cloth="linen")
wool = surface("Overcast", (0.074, 0.061, 0.054), 0.081, 0.783, cloth="linen")
silk = surface("Preserved shadow", (0.026, 0.022, 0.019), 0.128, 0.59, cloth="linen")
red = surface("Carved carnelian", (0.241, 0.027, 0.018), 0.284, 0.293)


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


# Strong upper cheeks and a long tapering neck. The upward gaze is
# modelled with the upper lids resting just across the two irises.
face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.042, 0.001, 0.001, 0.094),
        (-0.034, 0.032, 0.029, 0.071),
        (-0.018, 0.055, 0.062, 0.042),
        (0.009, 0.071, 0.083, 0.022),
        (0.043, 0.091, 0.104, 0.002),
        (0.092, 0.104, 0.12, -0.006),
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
        0.017 * g(x, 0, 0.023) * g(z, -0.019, 0.013)
        + 0.014 * g(a, 0.01, 0.026) * g(z, 0.022, 0.026)
        + 0.012 * g(a, 0.066, 0.022) * g(z, 0.084, 0.018)
        - 0.007 * g(a, 0.069, 0.024) * g(z, 0.051, 0.016)
        - 0.009 * g(a, 0.04, 0.021) * g(z, 0.111, 0.016)
        + 0.013 * g(a, 0.034, 0.023) * g(z, 0.142, 0.013)
        + 0.008 * g(x, 0, 0.019) * g(z, 0.129, 0.027)
        + 0.023 * g(x, 0, 0.011) * g(z, 0.099, 0.044)
        + 0.029 * g(x, 0, 0.014) * g(z, 0.071, 0.013)
        + 0.018 * g(a, 0.016, 0.007) * g(z, 0.063, 0.009)
        + 0.003 * g(a, 0.006, 0.0023) * g(z, 0.042, 0.012)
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
    lambda t, v: (skull(-0.042 + 0.301 * t, (v - 0.5) * tau), face, (v, t)),
    skin,
)
for s in sides:
    c = skin_at(s * 0.015, 0.06, 0.001)
    oval(c, X * 0.0052, Y * 0.0022, Z * 0.0022, shade, face, 11, 7)

    def lid(t, v, push=0):
        x = 0.017 + 0.051 * t
        width = max(0, sin(pi * t))
        z = 0.109 + 0.00115 * width + 0.0047 * t + 0.0068 * v * width**0.77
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
        t = 0.478 + cos(tau * u) * r * v / 0.051
        y = 0.146 + sin(tau * u) * r * v / 0.0068
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0097, 0.00063), (black, 0.0059, 0.0011)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.478 - 0.048 * s, 0.449, 0.0017), 0.00112, face, glint)

    def brow(t):
        return skin_at(
            s * (0.011 + 0.068 * t), 0.134 + 0.01 * sin(t * pi) + 0.0022 * t, 0.0027
        )

    line(brow, lambda t: 0.004 * sin(0.16 + 2.98 * t) ** 0.65, face, soot, 21, 7)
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
    loop(e - Z * 0.039, X * 0.008, Z * 0.013, 0.0021, face, gold, 17)
    w = group(f"Braid.{s}")
    a = e - Z * 0.046
    for j in range(7):
        p = a + V((s * 0.004 * sin(3 * j), 0, -0.017 * j))
        oval(p, X * 0.007, Y * 0.007, Z * 0.012, silver, w, 9, 5)
        ring(p, Z, 0.007, w, gold, 0.0018, 9)
    p = a - Z * 0.122
    oval(p, X * 0.009, Y * 0.008, Z * 0.017, rim, w, 12, 8)


def mouth(t):
    x = 0.068 * (t - 0.5)
    return skin_at(x, 0.024 + 0.0016 * cos(9 * t) - 0.003 * (2 * t - 1) ** 2, 0.0028)


for s in sides:

    def lip(t, v):
        rise = 0.009 + 0.002 * cos(17 * t) if s == 1 else 0.011
        return (
            mouth(t)
            + Z * s * rise * sin(t * pi) ** 0.71 * v
            + F * (0.0026 * sin(pi * v) - 0.0031 * v)
        )

    grid(23, 7, lambda t, v: (lip(t, v), face, (t, v)), rose, s == 1)
line(mouth, lambda t: 0.0013 * sin(pi * t) ** 0.63, face, crease, 19, 5)


# Hair curves behind the ear, gathered by a braid and carnelian.
def cap(t, a):
    z0 = 0.031 + 0.182 * g(abs(a), 0, 1.293) + 0.005 * sin(5 * a)
    z = z0 + (0.259 - z0) * t
    q = 0.008 + 0.002 * cos(32 * a - 7 * t)
    return skull(z, a) + V((sin(a) * q, -cos(a) * q, 0.009 + 0.003 * sin(t * pi)))


grid(39, 121, lambda t, v: (cap(t, (v - 0.5) * tau), face, (v, t)), hair)
for j in range(119):
    a = (j + rng.random()) / 119 * tau - pi
    flow = (1 if a >= 0 else -1) * rand(0.616, 1.167)

    def lock(t):
        b = a + flow * t
        return cap(0.173 * sin(t * pi) + 0.397 * t, b) + V(
            (sin(b), -cos(b), 0.47)
        ) * 0.005 * sin(t * pi)

    line(
        lock,
        lambda t: 0.0024 * sin(pi * t) ** 0.704 + 0.0001,
        face,
        rng.choice([ash, hair, silver]),
        16,
        5,
    )
for j in range(41):
    t = j / 41
    a = 0.062 + 0.711 * t
    arc(
        [
            cap(0.16, a),
            cap(0.64, a + 0.51) + Z * 0.008,
            cap(0.347, a + 1.131) + X * 0.006,
            cap(0.016, a + 1.332) + Y * 0.029,
        ],
        lambda u: 0.0036 * sin(0.076 + 3.061 * u) ** 0.741,
        face,
        rng.choice([ash, hair, silver]),
        14,
        6,
    )
bun = head + V((-0.094, 0.103, 0.165))
w = group("Crest")
oval(bun, X * 0.076, Y * 0.073, Z * 0.074, hair, w, 28, 17)
for j in range(34):
    a = j * tau / 34
    line(
        lambda t: bun
        + V(
            (
                0.076 * sin(a + 3 * t) * sin(t * pi),
                0.077 * cos(a + 3 * t) * sin(t * pi),
                -0.073 * cos(t * pi),
            )
        ),
        lambda t: 0.005 * sin(t * pi) ** 0.65,
        w,
        ash if j % 2 else silver,
        15,
        5,
    )
arc(
    [
        cap(0.026, -0.479),
        head + V((-0.093, -0.052, 0.234)),
        bun + V((-0.017, -0.045, 0.051)),
        bun + V((-0.079, -0.012, 0.018)),
    ],
    0.013,
    w,
    wood,
    27,
)
for j in range(19):
    p = path(
        [
            cap(0.026, -0.479),
            head + V((-0.093, -0.052, 0.234)),
            bun + V((-0.017, -0.045, 0.051)),
            bun + V((-0.079, -0.012, 0.018)),
        ],
        j / 18,
    )
    oval(p, X * 0.016, Y * 0.011, Z * 0.011, gold if j % 4 == 0 else ash, w, 9, 6)
oval(bun + V((-0.073, -0.023, 0.014)), X * 0.018, Y * 0.019, Z * 0.021, red, w, 11, 8)
# Fine escaped curls break across the temples and travel toward the nape.
for s in sides:
    for j in range(17):
        d = (j - 8) * 0.0011
        arc(
            [
                cap(0.17, s * (0.487 + j * 0.021)),
                head + V((s * (0.089 + d), -0.097, 0.194 + d)),
                head + V((s * (0.109 + d), -0.054, 0.143 + d)),
                head + V((s * (0.094 + d), -0.045, 0.099 + d)),
                head + V((s * (0.101 + d), -0.049, 0.057 + d)),
                head + V((s * (0.097 + d), -0.028, 0.032 + d * 3)),
            ],
            lambda t: 0.0024 * (1 - 0.937 * t),
            face,
            [ash, hair, silver, hair][j % 4],
            27,
            5,
        )
# A double stole with a broken key pattern passes through the shoulder ring.
body = group("Chest")
hip = group("Root")


def robe(c, rows, w, m, n=27, k=39):
    def surface(t, v):
        z, x, y, d = profile(rows, t)
        q = tau * v
        r = 0.009 * cos(12 * q - 3 * t) + 0.003 * sin(18 * q + t * 2)
        return c + V(((x + r) * sin(q), d - (y + r) * cos(q), z))

    grid(n, k, lambda t, v: (surface(t, v), w(t) if callable(w) else w, (v, t)), m)
    return surface


def border(fn, w, m, fringe=0, n=25):
    grid(n, 12, lambda t, v: (fn(t, v), w(t) if callable(w) else w, (v, t)), m, True)
    for v in (0, 1):
        line(lambda t: fn(t, v), 0.0034, w, pale, n, 4)
    if fringe:
        for i in range(fringe):
            v = (i + 0.13) / fringe
            p = fn(1, v)
            d = (p - fn(0.974, v)).normalized()
            a = p + d * rand(0.013, 0.046) + X * rand(-0.008, 0.008)
            line(
                lambda t: p.lerp(a, t) + X * 0.0017 * sin(11 * t),
                lambda t: 0.0026 - 0.0024 * t,
                w(1) if callable(w) else w,
                m if i % 4 else pale,
                7,
                5,
            )


def key_pattern(fn, w, count):
    for v in (0.097, 0.903):
        line(lambda t: fn(t, v), 0.0024, w, pale, 27, 4)
    for i in range(count):
        for j in sides:
            line(
                lambda t: fn((i + t) / count, 0.5 + j * 0.29 * (1 - abs(2 * t - 1))),
                0.0033,
                (lambda t: w((i + t) / count)) if callable(w) else w,
                pale,
                8,
                5,
            )
            line(
                lambda t: fn(
                    (i + 0.201 + 0.598 * t) / count,
                    0.5 + j * 0.127 * (1 - abs(2 * t - 1)),
                ),
                0.0022,
                (lambda t: w((i + 0.201 + 0.598 * t) / count)) if callable(w) else w,
                pale,
                8,
                4,
            )


def ribbon(points, width, axis):
    return (
        lambda t, v: path(points, t)
        + axis * (v - 0.5) * width(t)
        + F * 0.005 * sin(13 * v + 4 * t)
    )


robe(
    V(),
    [
        (1.052, 0.204, 0.143, 0.012),
        (1.296, 0.173, 0.146, 0.002),
        (1.516, 0.198, 0.146, -0.013),
        (1.632, 0.219, 0.146, -0.019),
        (1.739, 0.201, 0.112, -0.004),
        (1.826, 0.071, 0.074, -0.021),
    ],
    lambda t: mix("Root", "Chest", ease((t - 0.106) / 0.267)),
    cloth,
)
line(
    lambda t: V((0, -0.011 - 0.016 * t, 1.722 + 0.263 * t)),
    lambda t: 0.082 - 0.022 * sin(pi * t),
    body,
    skin,
    14,
    17,
)
belt = robe(
    V(),
    [
        (1.209, 0.208, 0.159, 0.004),
        (1.247, 0.203, 0.158, 0.011),
        (1.322, 0.197, 0.163, 0.003),
        (1.364, 0.187, 0.161, 0.002),
    ],
    hip,
    leather,
)
for j in range(4):

    def tie(t):
        q = t * tau
        return V(
            (
                0.21 * sin(q),
                -0.174 * cos(q),
                1.291 + 0.018 * j + 0.033 * cos(q + 2.1 * j),
            )
        )

    line(tie, 0.012, hip, wool if j % 2 else wood, 43, 7)
loop(V((0, -0.193, 1.308)), X * 0.049, Z * 0.031, 0.008, hip, rim)
for j in range(7):

    def fold(t):
        q = t * tau
        r = 0.148 + 0.019 * j + 0.013 * sin(6 * q + j)
        return V(
            (
                r * sin(q),
                -0.014 - r * 0.783 * cos(q),
                1.82 - 0.023 * j - 0.061 * cos(q) + 0.029 * sin(q + j * 0.55),
            )
        )

    line(fold, 0.036, body, gray if j in (0, 2, 4, 5) else cloth, 47, 11)
    line(
        lambda t: fold(t) + V((sin(t * tau), -cos(t * tau), 0.2)) * 0.033,
        0.0039,
        body,
        pale,
        39,
        4,
    )
for s in sides:

    def cape(t, v):
        a = t * (pi - 0.262) + 0.342
        width = 0.259 + 0.101 * v
        return V(
            (
                s * width * sin(a),
                -0.011 - 0.207 * cos(a),
                1.739
                + 0.071 * sin(a)
                - v * (0.219 - 0.129 * sin(a))
                - 0.044 * cos(a)
                - 0.019 * sin(v * 13),
            )
        )

    border(cape, body, gray, 21)
    fn = ribbon(
        [
            V((s * 0.127, -0.103, 1.727)),
            V((s * 0.073, -0.185, 1.538)),
            V((-0.031 * s, -0.18, 1.336)),
        ],
        lambda t: 0.131 - 0.046 * t,
        X,
    )
    border(fn, body, cloth)
    key_pattern(fn, body, 5)
    for j in range(4):

        def panel(t, v):
            a = 0.073 + 0.788 * j + 0.928 * v
            z = 1.279 - t * (
                0.631 + 0.078 * (j == 0) + 0.069 * sin(a * 2 + j) + 0.034 * sin(6 * a)
            )
            r = 0.228 + 0.162 * t + 0.023 * sin(a * 7 + t * 4)
            return V((s * r * sin(a), 0.023 - (r - 0.062 + 0.071 * t) * cos(a), z))

        w = group(("Skirt." if j < 2 else "Trail.") + str(s))
        border(panel, w, wool if j % 2 else cloth, 11)
    q = group(f"Skirt.{s}")
    fn = ribbon(
        [
            V((0.138 * s, -0.133, 1.246)),
            V((0.203 * s, -0.239, 1.103)),
            V((0.302 * s, -0.293, 0.706)),
        ],
        lambda t: 0.101 + 0.079 * t,
        X,
    )
    border(fn, q, gray, 18)
    key_pattern(fn, q, 8)
c = V((-0.088, -0.246, 1.682))
loop(c, X * 0.041, Z * 0.042, 0.011, body, gold)
loop(c + F * 0.007, X * 0.032, Z * 0.035, 0.004, body, rim)
studs(
    lambda t: c + F * 0.01 + 0.041 * (X * sin(t * tau) + Z * cos(t * tau)),
    body,
    13,
    0.004,
    pale,
)
for i in sides:
    line(lambda t: c + V((0.022 * i, -0.019 * t, -0.157 * t)), 0.009, body, leather)
    stud(c + V((0.022 * i, -0.019, -0.157)), 0.011, body, rim)
fn = ribbon(
    [
        V((-0.053, -0.174, 1.293)),
        V((-0.039, -0.288, 1.042)),
        V((-0.111, -0.404, 0.653)),
    ],
    lambda t: 0.036 + 0.079 * t,
    X,
)
border(fn, group("Lappet"), gray, 17)
key_pattern(fn, group("Lappet"), 8)
# A roll case opposes the weight of the messenger's leather pouch.
w = group("Satchel")
p = V((-0.229, -0.209, 1.064))
robe(
    p,
    [
        (-0.147, 0.021, 0.019, 0),
        (-0.119, 0.099, 0.037, 0),
        (0.057, 0.11, 0.043, 0.017),
        (0.093, 0.102, 0.036, 0.006),
    ],
    w,
    leather,
)
fn = ribbon(
    [p + Y * 0.02 + Z * 0.081, p + F * 0.039 + Z * 0.107, p + F * 0.052 - Z * 0.021],
    lambda t: 0.207 - 0.038 * t,
    X,
)
border(fn, w, leather)
loop(p + F * 0.064 - Z * 0.021, X * 0.016, Z * 0.021, 0.005, w, gold)
line(lambda t: p + V((0, -0.067, -0.112 * t)), 0.011, w, wood)
w = group("Scroll")
a = V((0.089, -0.244, 1.087))
b = V((0.251, -0.118, 1.173))
d = (b - a).normalized()
line(lambda t: a.lerp(b, t), 0.056, w, leather, 14, 18)
for t in (0, 0.11, 0.86, 1):
    ring(a.lerp(b, t), d, 0.054, w, gold, 0.009)
oval(a, X * 0.051, Y * 0.051, Z * 0.051, wood, w, 15, 8)
stud(a - d * 0.048, 0.016, w, gold)


# Gathered sleeves and thirteen separately rigged bell mouths.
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
    sleeve(a, k, 0.109, 0.093, group(f"Thigh.{s}"), wool)
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.08, 0.054, w, leather)
    for j in range(5):
        t = 0.137 + j * 0.156
        ring(k.lerp(h, t), h - k, 0.088 - 0.021 * t, w, wood, 0.013)
        loop(
            k.lerp(h, t) + X * s * (0.101 - 0.021 * t),
            Y * 0.023,
            Z * 0.012,
            0.0046,
            w,
            gold,
        )
    w = group(f"Foot.{s}")
    ahead = (F + 0.253 * s * X).normalized()
    right = Z.cross(ahead)

    def boot(t, v):
        d, x, z, r = profile(
            [
                (-0.091, 0.001, 0.048, 0.001),
                (-0.079, 0.053, 0.084, 0.089),
                (0.003, 0.072, 0.111, 0.113),
                (0.069, 0.062, 0.069, 0.07),
                (0.139, 0.068, 0.053, 0.053),
                (0.202, 0.071, 0.057, 0.059),
                (0.249, 0.053, 0.047, 0.038),
                (0.261, 0.001, 0.029, 0.001),
            ],
            t,
        )
        return (
            h
            + ahead * d
            + right * x * cos(v * tau)
            + Z * (max(0.00021, z + r * sin(v * tau)) - 0.166)
        )

    grid(26, 23, lambda t, v: (boot(t, v), w, (v, t)), leather)
    for j in range(3):
        line(lambda v: boot(0.314 + j * 0.047, 0.5 * v), 0.008, w, wood, 14)
    for i in (0, 0.5):
        line(lambda t: boot(0.154 + 0.726 * t, i), 0.004, w, wood, 23)
    a, k, h = arms[s]
    sleeve(a, k, 0.107, 0.087, group(f"Arm.{s}"), gray)
    w = group(f"Forearm.{s}")
    fn = sleeve(k, h, 0.096, 0.133, w, gray)
    for j in range(3):
        line(
            lambda v: fn(0.853 + j * 0.044, v),
            0.006,
            w,
            pale if j == 1 else wool,
            24,
            6,
        )
    for j in range(17):
        v = j / 17
        p = fn(1, v)
        d = (h - k).normalized()
        line(
            lambda t: p + d * 0.051 * t + Z * (-0.027 * t * t),
            lambda t: 0.0025 - 0.0023 * t,
            w,
            pale,
            8,
            4,
        )
    w = group(f"Hand.{s}")
    if s < 0:
        line(lambda t: h.lerp(grip, t), 0.046, w, skin, 8, 12)
        oval(grip + Y * 0.029, X * 0.046, Y * 0.034, Z * 0.059, skin, w, 17, 11)
        for i in range(4):
            c = grip + Z * (0.037 - 0.024 * i)
            arc(
                [
                    c + Y * 0.021 - X * 0.032,
                    c - X * 0.044 - Y * 0.017,
                    c - X * 0.021 - Y * 0.043,
                    c + X * 0.017 - Y * 0.031,
                ],
                0.013,
                w,
                skin,
                13,
                9,
            )
            stud(c + X * 0.017 - Y * 0.031, 0.012, w, skin, 9)
        arc(
            [
                grip + Y * 0.039 + X * 0.024,
                grip + X * 0.043 + Z * 0.03,
                grip + X * 0.027 - Y * 0.031 + Z * 0.019,
            ],
            0.017,
            w,
            skin,
            11,
            8,
        )
    else:
        c = h - Z * 0.057
        oval(c, X * 0.033, Y * 0.049, Z * 0.074, skin, w, 19, 11)
        f = group("Fingers")
        for i in range(4):
            a = c + Y * (0.023 * i - 0.034)
            b = a - Z * 0.047
            d = b - X * 0.016 - Z * (0.081, 0.094, 0.088, 0.074)[i]
            line(lambda t: a.lerp(b, t), 0.013, w, skin, 8, 9)
            arc([b, b - Z * 0.051, d], lambda t: 0.0127 - 0.004 * t, f, skin, 12, 9)
            stud(b, 0.013, f, skin)
            stud(d, 0.009, f, skin)
            oval(d + X * 0.008, X * 0.002, Y * 0.006, Z * 0.008, white, f, 8, 6)
        arc(
            [
                c + F * 0.031,
                c + F * 0.057 - X * 0.023 - Z * 0.027,
                c + F * 0.067 - X * 0.036 - Z * 0.056,
            ],
            0.014,
            w,
            skin,
            13,
            9,
        )
for j in range(13):
    a, k, h = arms[1]
    p = (
        (a.lerp(k, (j + 0.2) / 7) if j < 7 else k.lerp(h, (j - 6.8) / 6))
        + X * 0.084
        + F * 0.072
    )
    w = group(f"Bell.{j}")
    ring(p, Y, 0.009, w, gold, 0.0028, 12)

    def bell(t, v):
        z, r = profile(
            [
                (-0.044, 0.023),
                (-0.037, 0.017),
                (-0.027, 0.014),
                (-0.018, 0.012),
                (-0.011, 0.008),
                (-0.01, 0.001),
            ],
            t,
        )
        return p + V((r * cos(tau * v), r * sin(tau * v), z))

    grid(8, 15, lambda t, v: (bell(t, v), w, (v, t)), gold)
    line(lambda v: bell(0, v), 0.0028, w, rim, 17, 5)
    stud(p - Z * 0.043, 0.006, w, wood)
# The staff and closed fingers are authored against the same point.
# All the metalwork follows one straight bone, including the ring finial.
w = group("Staff")
heel = grip - Z * 1.468
top = grip + Z * 0.631
line(
    lambda t: heel.lerp(top, t),
    lambda t: 0.016 + 0.008 * sin(t * pi) ** 0.51,
    w,
    wood,
    34,
    14,
)
for j in range(7):
    a = (j - 0.5) * tau / 7
    line(
        lambda t: heel.lerp(top, t)
        + (0.016 + 0.008 * sin(t * pi) ** 0.51) * V((sin(a), cos(a), 0)),
        0.0019,
        w,
        leather,
        29,
        4,
    )
for c in (
    heel + Z * 0.093,
    grip - Z * 0.124,
    grip + Z * 0.091,
    top - Z * 0.349,
    top - Z * 0.159,
    top - Z * 0.04,
):
    for j in range(3):
        ring(c + Z * 0.013 * j, Z, 0.025, w, gold if j != 1 else rim, 0.005)
line(lambda t: heel + Z * 0.101 * t, lambda t: 0.004 + 0.024 * t, w, gold, 10, 10)
c = top + Z * 0.061
loop(c, X * 0.058, Z * 0.048, 0.008, w, gold)
loop(c, X * 0.016, Z * 0.052, 0.005, w, rim)
line(lambda t: top + Z * 0.16 * t, lambda t: 0.011 - 0.01 * t, w, gold, 13)
for j in sides:
    stud(c + X * 0.061 * j, 0.011, w, gold)


# Windless shadow. Uneven tongue lengths and gaps run out from the
# lower edge. Bone weights graduate across the upper gathering.
def flag(t, v):
    return banner + V(
        (
            -0.381 * t - 0.046 * v * sin(4 * t + 2 * v),
            0.028 * sin(11 * t + 3 * v) + 0.033 * sin(6 * t - 4 * v),
            -0.258 * t
            - 0.021 * sin(6 * t)
            - v * (0.29 + 1.056 * t + 0.081 * sin(16 * t)),
        )
    )


def weave(t):
    u = min(t * 6, 5.999)
    i = int(u)
    return mix("Staff" if not i else f"Silk.{i-1}", f"Silk.{i}", u - i)


grid(59, 32, lambda t, v: (flag(t, v), weave(t), (t, v)), silk)
for v in (0.021, 0.058):
    line(lambda t: flag(t, v), 0.0039, weave, wood, 43, 5)
for j in range(23):
    t = (j + 0.5) / 23
    stud(flag(t, 0.046), 0.0046, weave(t), gold)
for j in range(34):
    a = (j + 0.023) / 34
    length = 0.049 + 0.164 * a + rand(-0.03, 0.049)

    def end(t, v):
        u = a + 0.029 * v
        return flag(u, 1) + V(
            (0.045 * sin(4 * t + j) * t, 0.028 * sin(3 * t + j) * t, -length * t)
        )

    grid(9, 4, lambda t, v: (end(t, v), weave(a + 0.029 * v), (v, t)), silk, True)
mesh.finish("Thirteen unlit bells")


def pose(name, t, p, key, beat):
    def road(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    walk = float(name == "Move")
    still = road(5, 17, 25, 43)
    lift = road(17, 32, 36, 52)
    point = road(34, 52, 52, 69)
    after = road(53, 67, 73, 94)
    shake = beat("Hit", 0.014, 0.168, 0.278, 0.638)
    regain = beat("Hit", 0.228, 0.568, 0.67, 0.949)
    listen = beat("Victory", 0.032, 0.291, 0.43, 0.664)
    send = beat("Victory", 0.377, 0.661, 0.789, 0.975)
    fall = beat("Yield", 0.048, 0.439)
    curl = beat("Yield", 0.319, 0.973)
    off = V(
        (
            0.017 * sin(p)
            - 0.048 * walk * cos(p)
            + 0.082 * lift
            - 0.064 * point
            + 0.058 * after
            + 0.119 * shake
            - 0.089 * regain
            - 0.088 * listen
            + 0.06 * send
            + 0.087 * fall,
            0.009 * cos(p)
            + 0.083 * lift
            - 0.207 * point
            + 0.06 * after
            + 0.131 * shake
            - 0.059 * regain
            - 0.064 * listen
            + 0.112 * fall,
            -0.037
            - 0.021 * sin(p)
            - 0.081 * walk
            + 0.032 * walk * cos(2 * p)
            - 0.095 * still
            + 0.017 * lift
            - 0.139 * point
            - 0.064 * after
            - 0.109 * shake
            - 0.13 * regain
            - 0.102 * listen
            + 0.026 * send
            - 0.204 * fall
            - 0.173 * curl,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.242 * F * cos(phase) + 0.165 * Z * max(0, sin(phase)) ** 2)
        top, low, slide = solve(a, k, h, a + off, goal, F + X * 0.267 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Skirt.{s}",
            Q(
                X,
                0.025 * sin(phase)
                - 0.162 * walk
                - 0.307 * walk * cos(phase)
                - 0.115 * lift
                - 0.197 * point
                - 0.119 * after
                - 0.233 * shake
                - 0.211 * listen
                - 0.486 * fall
                - 0.087 * curl,
            )
            @ Q(
                Y,
                -s
                * (
                    0.039
                    + 0.092 * walk
                    + 0.203 * point
                    + 0.127 * after
                    + 0.179 * shake
                    + 0.117 * send
                    + 0.293 * fall
                ),
            ),
        )
        key(
            f"Trail.{s}",
            Q(
                X,
                0.035 * cos(phase)
                + 0.391 * walk
                + 0.139 * still
                + 0.304 * point
                - 0.133 * after
                + 0.163 * shake
                + 0.143 * send
                + 0.242 * curl,
            )
            @ Q(
                Y,
                -s
                * (
                    0.078 * sin(phase)
                    + 0.139 * lift
                    + 0.178 * after
                    + 0.274 * shake
                    + 0.187 * fall
                ),
            ),
        )
        key(
            f"Braid.{s}",
            Q(
                X,
                0.037 * sin(p + s)
                + 0.127 * walk
                - 0.199 * lift
                + 0.211 * point
                - 0.113 * after
                + 0.286 * shake
                - 0.21 * listen
                + 0.218 * curl,
            )
            @ Q(
                Y,
                s
                * (
                    0.11
                    + 0.074 * cos(2 * p)
                    + 0.172 * walk
                    + 0.174 * point
                    + 0.183 * shake
                    + 0.261 * curl
                ),
            ),
        )
    key(
        "Satchel",
        Q(
            X,
            0.048 * sin(p)
            + 0.193 * walk
            - 0.11 * lift
            + 0.152 * point
            - 0.137 * after
            + 0.161 * shake
            - 0.172 * listen
            - 0.244 * fall,
        ),
    )
    key(
        "Scroll",
        Q(
            Y,
            0.067 * sin(p)
            - 0.088 * walk
            + 0.173 * still
            - 0.197 * point
            + 0.173 * shake
            - 0.212 * send
            + 0.304 * curl,
        ),
    )
    key(
        "Lappet",
        Q(
            X,
            0.029 * sin(p)
            - 0.241 * walk
            - 0.094 * lift
            - 0.326 * point
            + 0.173 * after
            - 0.159 * shake
            - 0.114 * listen
            - 0.511 * fall,
        )
        @ Q(
            Y,
            0.083 * cos(p)
            + 0.117 * still
            - 0.103 * point
            + 0.191 * shake
            - 0.177 * curl,
        ),
    )
    bend = Q(
        Z,
        0.017
        + 0.061 * sin(p)
        + 0.147 * walk * cos(p)
        - 0.231 * still
        + 0.273 * lift
        - 0.421 * point
        - 0.291 * after
        + 0.417 * shake
        - 0.286 * regain
        - 0.218 * listen
        + 0.433 * send
        - 0.391 * curl,
    ) @ Q(
        X,
        0.023 * cos(p)
        + 0.093 * walk
        + 0.096 * still
        - 0.176 * lift
        + 0.316 * point
        - 0.163 * after
        - 0.284 * shake
        + 0.377 * regain
        + 0.171 * listen
        - 0.086 * send
        + 0.559 * curl,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.141
            + 0.189 * sin(p)
            - 0.133 * walk * cos(p)
            - 0.118 * still
            - 0.494 * lift
            + 0.322 * point
            + 0.249 * after
            - 0.599 * shake
            + 0.213 * listen
            - 0.323 * send
            + 0.389 * fall,
        )
        @ Q(
            X,
            -0.098
            + 0.053 * sin(p)
            - 0.093 * walk
            + 0.257 * still
            - 0.169 * lift
            - 0.138 * point
            + 0.291 * after
            + 0.163 * shake
            + 0.274 * listen
            - 0.157 * send
            + 0.239 * curl,
        ),
    )
    key(
        "Crest",
        Q(
            Y,
            0.031 * sin(2 * p)
            + 0.041 * walk
            + 0.059 * lift
            - 0.093 * point
            + 0.137 * shake
            + 0.091 * send
            - 0.114 * fall,
        ),
    )
    # Bind the closed hand to the shaft. The left elbow follows the arc
    # described by its brass foot, while the finial stays on the same line.
    a, k, h = arms[-1]
    station = grip + V(
        (
            -0.031 * walk
            - 0.096 * lift
            - 0.126 * after
            + 0.08 * shake
            + 0.033 * listen
            - 0.096 * send
            + 0.091 * fall,
            0.132 * walk * cos(p)
            - 0.097 * lift
            + 0.071 * after
            + 0.195 * shake
            - 0.064 * listen
            + 0.027 * send
            + 0.197 * fall,
            0.09 * walk * (1 + cos(p))
            + 0.223 * lift
            + 0.117 * after
            + 0.096 * shake
            + 0.279 * send
            + 0.032 * fall
            - 0.308 * curl,
        )
    )
    station = station.lerp(V((-0.243, -0.629, 1.552)), point)
    q = Q(
        Y,
        0.033 * sin(p)
        + 0.107 * walk
        + 0.173 * lift
        - 0.387 * after
        + 0.358 * shake
        - 0.213 * listen
        + 0.339 * send
        + 1.041 * curl,
    ) @ Q(
        X,
        0.057 * cos(p)
        - 0.201 * walk * cos(p)
        + 0.094 * still
        - 0.403 * lift
        - 0.449 * after
        - 0.287 * shake
        + 0.134 * listen
        - 0.213 * send
        - 0.669 * curl,
    )
    aim = (-Z).rotation_difference(V((0.243, -1.38, -0.435)))
    q = q.slerp(aim, point)
    start = chest + bend @ (a - chest)
    wrist = station - off - q @ (grip - h)
    top, low, slide = solve(a, k, h, start, wrist, -Z - 0.493 * X)
    key("Arm.-1", bend.inverted() @ top, bend.inverted() @ slide)
    key("Forearm.-1", top.inverted() @ low)
    key("Hand.-1", low.inverted() @ q)
    key("Staff", Q())
    for j in range(6):
        key(
            f"Silk.{j}",
            Q(
                Z,
                0.071 * sin(p - 0.54 * j)
                + 0.082 * walk
                + 0.062 * still
                - 0.145 * lift
                + 0.221 * point
                - 0.147 * after
                + 0.132 * shake
                - 0.18 * send
                + 0.057 * fall,
            )
            @ Q(
                Y,
                0.007 * sin(p - j)
                + 0.009 * walk
                - 0.016 * lift
                + 0.036 * point
                - 0.033 * shake
                + 0.013 * listen
                - 0.112 * curl,
            ),
        )
    upper = Q(
        Y,
        -0.043
        + 0.093 * sin(p)
        - 0.084 * walk
        - 0.291 * still
        - 0.614 * lift
        - 0.288 * point
        - 0.347 * after
        - 0.294 * shake
        - 0.096 * listen
        - 1.038 * send
        - 0.127 * fall,
    ) @ Q(
        X,
        0.071 * cos(p)
        + 0.393 * walk * cos(p)
        - 0.579 * still
        - 0.217 * lift
        + 0.448 * point
        - 0.393 * after
        + 0.123 * shake
        - 0.594 * regain
        - 0.429 * listen
        - 0.79 * send
        - 0.163 * curl,
    )
    lower = Q(
        Z,
        -0.041
        - 0.167 * still
        - 0.46 * lift
        + 0.223 * point
        - 0.552 * after
        - 0.418 * shake
        - 0.482 * listen
        + 0.297 * send
        + 0.091 * curl,
    ) @ Q(
        X,
        -0.094
        + 0.063 * sin(p)
        - 0.066 * walk
        - 0.762 * still
        - 0.117 * lift
        - 0.221 * point
        - 0.667 * after
        - 0.229 * shake
        - 0.91 * listen
        - 0.416 * send
        - 0.074 * curl,
    )
    key("Arm.1", upper)
    key("Forearm.1", lower)
    key(
        "Hand.1",
        Q(
            Y,
            0.127 * sin(p)
            + 0.417 * still
            - 0.318 * lift
            + 0.146 * point
            - 0.451 * after
            + 0.32 * shake
            + 0.417 * listen
            - 0.294 * send
            + 0.129 * fall,
        ),
    )
    key(
        "Fingers",
        Q(
            Y,
            0.113
            + 0.129 * sin(p)
            + 0.226 * walk
            - 0.218 * still
            + 0.417 * point
            - 0.201 * after
            + 0.529 * shake
            + 0.461 * listen
            - 0.173 * send
            - 0.226 * fall,
        ),
    )
    for j in range(13):
        parent = bend @ upper if j < 7 else bend @ upper @ lower
        key(
            f"Bell.{j}",
            parent.inverted().slerp(Q(), 0.61)
            @ Q(
                X,
                0.072 * sin(p - 0.431 * j)
                + 0.186 * walk * cos(p - 0.211 * j)
                + 0.09 * still
                + 0.163 * lift
                - 0.217 * point
                + 0.188 * after
                + 0.237 * shake
                - 0.231 * send
                + 0.136 * curl,
            ),
        )


bake(rig, (124, 47, 98, 29, 119, 97), pose)
