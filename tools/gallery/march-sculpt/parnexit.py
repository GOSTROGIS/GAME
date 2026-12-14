"""Parn Exit-Law. The right to leave.
Blender 4.3.2 -- parnexit.py -- parn_exit_law/model.glb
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
rng = random.Random(60634)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Parn Exit-Law", bpy.data.armatures.new("The open threshold")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.016))
chest = V((0, 0.009, 1.261))
head = V((0, -0.043, 1.856))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.107 * s, 0.013, 1.024))
    k = V((0.137 * s, -0.057 - 0.038 * s, 0.548))
    h = V((0.156 * s, 0.064 - 0.104 * s, 0.146))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.18 * F, f"Shin.{s}")
    a = V((0.201 * s, 0, 1.655))
    k = V((0.261 * s, -0.039, 1.345))
    h = V((0.314 * s, -0.112, 1.017))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.11 * Z, f"Forearm.{s}")
    joint(f"Finger.{s}", h - 0.097 * Z, h - 0.183 * Z, f"Hand.{s}")
    joint(f"Hem.{s}", V((0.162 * s, 0.031, 1.061)), V((0.218 * s, 0.069, 0.31)), "Root")
    joint(
        f"Curl.{s}",
        head + X * 0.094 * s,
        head + X * 0.119 * s + Y * 0.016 + Z * 0.071,
        "Head",
    )
door = V((0.116, -0.137, 1.511))
hinge = door + X * 0.044 + F * 0.032
joint("Portal", hinge, hinge - X * 0.084, "Chest")
joint("Bolt", hinge - X * 0.077, hinge - X * 0.077 + Z * 0.023, "Portal")
joint("Echo", door, door + F * 0.115, "Chest")
for j in range(6):
    a = door + F * 0.007
    joint(f"Boundary.{j}", a, a + Z * 0.034, "Echo")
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
            if label == "Porcelain":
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
    "Porcelain", (0.362, 0.266, 0.22), rough=0.677, cloth="linen"
)
shade = surface("Kohl shade", (0.139, 0.078, 0.063))
rose = surface("Wine lip", (0.254, 0.103, 0.083))
crease = surface("Deep shadow", (0.06, 0.027, 0.02))
black = surface("Exit", (0.009, 0.005, 0.004))
white = surface("Sclera", (0.547, 0.477, 0.41))
iris = surface("Seal brown", (0.102, 0.048, 0.016))
glint = surface("Catchlight", (0.923, 0.849, 0.664), light=0.37)
hair = surface("Damp jet", (0.018, 0.013, 0.011), 0.127, 0.499)
ash = surface("Hairline", (0.009, 0.006, 0.005))
silver = surface("Wet curl", (0.068, 0.047, 0.031), 0.153, 0.388)
gold = surface("Burnished latch", (0.359, 0.18, 0.061), 0.763, 0.422)
rim = surface("Pale gold", (0.536, 0.354, 0.169), 0.702, 0.387)
soot = surface("Oxblood", (0.041, 0.026, 0.021), 0.147, 0.329, cloth="iron")
wool = surface("Briar brocade", (0.03, 0.026, 0.024), 0.142, 0.594, cloth="linen")
velvet = surface("Night velvet", (0.018, 0.017, 0.016), 0.093, 0.781, cloth="linen")
edge = surface("Brown piping", (0.073, 0.048, 0.035))
linen = surface("Pale stitch", (0.208, 0.148, 0.106))
inner = surface("Rib enamel", (0.238, 0.013, 0.017), 0.174, 0.51)
honey = surface("Outside air", (0.953, 0.533, 0.256), 0.231, 0.409, 2.26)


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


# Finer jaw and shallow Cupid's bow. A rise above the zygoma leads
# to a soft plane at the outer corner of each upward-tilted eye.
face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.045, 0.002, 0.009, 0.076),
        (-0.038, 0.034, 0.042, 0.062),
        (-0.02, 0.051, 0.068, 0.042),
        (0.007, 0.068, 0.097, 0.011),
        (0.052, 0.084, 0.112, -0.008),
        (0.088, 0.103, 0.119, -0.007),
        (0.117, 0.102, 0.122, -0.011),
        (0.163, 0.106, 0.126, -0.014),
        (0.198, 0.101, 0.116, -0.017),
        (0.23, 0.074, 0.093, -0.014),
        (0.249, 0.044, 0.059, -0.018),
        (0.257, 0.001, 0.002, -0.019),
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
        0.016 * g(x, 0, 0.028) * g(z, -0.02, 0.018)
        + 0.016 * g(x, 0, 0.039) * g(z, 0.022, 0.028)
        + 0.011 * g(a, 0.067, 0.026) * g(z, 0.081, 0.023)
        - 0.012 * g(a, 0.071, 0.022) * g(z, 0.042, 0.019)
        - 0.009 * g(a, 0.043, 0.023) * g(z, 0.112, 0.014)
        + 0.011 * g(a, 0.039, 0.027) * g(z, 0.138 + 0.078 * a, 0.013)
        + 0.007 * g(x, 0, 0.019) * g(z, 0.146, 0.022)
        + 0.026 * g(x, 0, 0.011) * g(z, 0.092, 0.046)
        + 0.026 * g(x, 0, 0.015) * g(z, 0.067, 0.014)
        + 0.015 * g(a, 0.014, 0.007) * g(z, 0.058, 0.008)
        + 0.002 * g(a, 0.004, 0.0025) * g(z, 0.04, 0.011)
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
    lambda t, v: (skull(-0.045 + 0.302 * t, (v - 0.5) * tau), face, (v, t)),
    skin,
)
for s in sides:
    c = skin_at(s * 0.014, 0.055, 0.001)
    oval(c, X * 0.0052, Y * 0.0022, Z * 0.0022, shade, face, 11, 7)

    def lid(t, v):
        x = 0.018 + 0.048 * t
        z = (
            0.107
            + 0.0058 * t
            + 0.0024 * sin(pi * t)
            + (0.0074 * v) * sin(pi * t) ** 0.78
        )
        return skin_at(x * s, z, 0.0028 + 0.0071 * sin(pi * t) * (1 - 0.272 * v * v))

    grid(23, 9, lambda t, v: (lid(t, 2 * v - 1), face, (t, v)), white, s == 1)
    for sign in sides:
        line(
            lambda t: lid(t, sign),
            lambda t: 0.0007 + (0.00155 if sign > 0 else 0.00086) * sin(pi * t),
            face,
            rose if sign < 0 else ash,
            21,
            6,
        )

        def fold(t, v):
            a = lid(t, sign)
            z = a.z - head.z + v * (0.012 if sign > 0 else -0.009)
            return a.lerp(skin_at(a.x, z, 0.0004), v) + F * 0.0023 * sin(v * pi)

        grid(19, 8, lambda t, v: (fold(t, v), face, (t, v)), skin, s == sign)
        if sign == 1:
            line(
                lambda t: fold(t, 0.647),
                lambda t: 0.00065 * sin(t * pi),
                face,
                shade,
                18,
                4,
            )

    def disc(u, v, r, d):
        t = 0.483 + cos(tau * u) * r * v / 0.048
        y = 0.094 + sin(tau * u) * r * v / 0.0074
        return lid(t, max(-0.957, min(0.957, y))) + F * d

    for m, r, d in ((iris, 0.0081, 0.00072), (black, 0.0043, 0.0011)):
        grid(24, 7, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.483 - 0.047 * s, 0.451) + F * 0.00176, 0.00129, face, glint)

    def brow(t):
        return skin_at(
            s * (0.011 + 0.073 * t),
            0.135 + 0.001 * t + 0.009 * sin(t * pi) + s * 0.003,
            0.0021,
        )

    line(
        brow,
        lambda t: 0.005 * sin((t * 0.902 + 0.098) * pi) ** 0.72 * (1 - 0.42 * t),
        face,
        hair,
        29,
        7,
    )
    for j in range(29):
        t = j / 35
        p = brow(t) + F * 0.0031 + Z * rand(-0.003, 0.002)
        arc(
            [
                p,
                p + X * s * 0.005 + Z * 0.003,
                brow(t + 0.097) + F * 0.002 + Z * rand(-0.002, 0.003),
            ],
            lambda u: 0.0011 - 0.001 * u,
            face,
            ash if j % 3 else hair,
            7,
            4,
        )
    e = head + X * 0.101 * s + Z * 0.082
    oval(e, X * 0.019, Y * 0.016, Z * 0.039, skin, face, 19, 12)
    oval(
        e + X * s * 0.006 + F * 0.012, X * 0.01, Y * 0.004, Z * 0.021, rose, face, 17, 9
    )
    arc(
        [
            e + F * 0.013 + Z * 0.011,
            e + X * 0.006 * s + F * 0.011 + Z * 0.034,
            e + X * 0.016 * s + Z * 0.029,
            e + X * 0.018 * s - Z * 0.002,
            e - Z * 0.029,
        ],
        0.0048,
        face,
        skin,
    )


def mouth(t):
    x = (t - 0.5) * 0.077
    return skin_at(x, 0.021 + 0.0017 * cos(12 * t) - 0.0027 * (x / 0.039) ** 2, 0.0043)


for j in sides:

    def lip(t, v):
        a = mouth(t)
        k = sin(pi * t) ** 0.706
        rise = 0.008 + 0.002 * sin(3 * pi * t) if j > 0 else 0.01
        return a + Z * j * rise * v * k + F * k * (0.0031 * sin(pi * v) - 0.003 * v)

    grid(31, 7, lambda t, v: (lip(t, v), face, (t, v)), rose, j == 1)
line(mouth, lambda t: 0.00129 * sin(pi * t) ** 0.5, face, crease, 19, 5)


# Keep a clear strip of skin at the nape. The two loose side clusters
# are weighted to short bones and move after the head.
def cap(t, v):
    a = v * tau
    z = 0.257 - t * (0.207 - 0.149 * g(min(v, 1 - v), 0, 0.151))
    return skull(z, a) + V((sin(a) * 0.006, -cos(a) * 0.006, 0.008))


grid(27, 52, lambda t, v: (cap(t, v), face, (v, t)), hair, True)


def curl(a, z, end, tight, r, w, phase):
    def at(t):
        u = a + 0.237 * t + 0.114 * sin(t * tight + phase)
        h = z + (end - z) * t + 0.009 * sin(t * tight + phase)
        outward = V((sin(u), -cos(u), 0))
        return (
            skull(h, u)
            + outward * (0.011 + 0.007 * sin(t * tight + 0.31 + phase) + 0.021 * t * t)
            + Z * 0.007
        )

    line(
        at,
        lambda t: r * (0.45 + 0.55 * sin(pi * t) ** 0.55) * (1 - 0.996 * t**4),
        w,
        hair,
        23,
        7,
    )
    for j in (0, 1):
        line(
            lambda t: at(t)
            + r
            * (0.58 + 0.397 * sin(pi * t))
            * (V((sin(a + 0.61 * j), -cos(a + 0.61 * j), 0)) * 0.73 + Z * 0.359)
            * (1 - t**3),
            lambda t: 0.00088 * (1 - 0.98 * t),
            w,
            silver if j else ash,
            19,
            4,
        )


for j in range(91):
    a = tau * (j + rand(-0.27, 0.27)) / 91
    s = 1 if j < 32 else -1
    end = 0.056 + 0.107 * g(min(a, tau - a), 0, 0.957) + rand(-0.012, 0.012)
    w = group(f"Curl.{s}") if 0.944 < min(a, tau - a) < 1.819 and j % 2 else face
    curl(
        a,
        rand(0.204, 0.239),
        end,
        rand(6.21, 10.18),
        rand(0.0039, 0.0092),
        w,
        rand(0, tau),
    )
for j in range(23):
    q = j / 23

    def crest(t):
        a = tau * q
        return skull(0.253 - t * 0.065, a + 0.481 * t + 0.171 * sin(pi * t * 2)) + V(
            (sin(a) * 0.012, -cos(a) * 0.012, 0.012 + 0.012 * sin(t * pi))
        )

    line(crest, lambda t: 0.0076 * (1 - 0.983 * t**3), face, hair, 16, 7)
    line(
        lambda t: crest(t) + Z * 0.007 * (1 - t * t),
        lambda t: 0.00081 * (1 - 0.98 * t),
        face,
        silver,
        15,
        4,
    )
for j in range(31):
    t = j / 31
    a = 0.239 + t * 1.243
    arc(
        [
            skull(0.242, 0.41),
            skull(0.248, a) + Z * 0.019,
            skull(0.211, a + 0.55) + Z * 0.043,
            skull(0.189, a + 0.91) + X * 0.011,
        ],
        lambda u: 0.0056 * sin(0.112 + 2.984 * u) ** 0.617,
        face,
        hair if j % 5 else ash,
        17,
        6,
    )
for s in sides:
    for j in range(16):
        a = 0.247 + j * 0.045
        arc(
            [
                skull(0.231, a * s),
                skull(0.209, (a + 0.14) * s) + F * 0.016,
                skull(0.191, (a + 0.341) * s) + F * 0.014,
                skull(0.128 + rand(-0.006, 0.024), (a + 0.176) * s) + F * 0.012,
            ],
            lambda u: 0.0038 * sin(0.016 + 3.124 * u) ** 0.697,
            face,
            hair,
            13,
            5,
        )
# The neck meets a high stand collar above a long fitted coat.
body = group("Chest")
hip = group("Root")


def stamp(c, x, y, w, m):
    grid(2, 2, lambda t, v: (c + x * (2 * t - 1) + y * (2 * v - 1), w, (v, t)), m, True)


def frame(c, x, y, w, m, r):
    for s in sides:
        line(lambda t: c + s * x + y * (2 * t - 1), r, w, m, 9)
        line(lambda t: c + s * y + x * (2 * t - 1), r, w, m, 9)


def latch(c, x, y, w, k=1):
    u = x * k
    v = y * k
    n = x.cross(y).normalized()
    for s in sides:
        p = c + s * 0.033 * u
        stamp(p, u * 0.017, v * 0.014, w, edge)
        frame(p, u * 0.017, v * 0.014, w, gold, 0.002)
        for j in sides:
            stud(p + j * v * 0.01 + s * u * 0.011, 0.003, w, rim)
        arc([p + v * 0.012, p + s * u * 0.024, p - v * 0.012], 0.003, w, gold, 9, 4)
    a = c - u * 0.019 + n * 0.005
    b = c + u * 0.026 + n * 0.005
    line(lambda t: a.lerp(b, t), 0.005, w, gold, 6, 8)
    ring(a, n, 0.007, w, rim, 0.002)
    arc([b, b + v * 0.009, b - u * 0.01 + v * 0.01], 0.0024, w, rim, 8)


def coat(t, v, s):
    z, x, y, d, a = profile(
        [
            (0.241, 0.319, 0.252, 0.061, 0.357),
            (0.521, 0.292, 0.224, 0.043, 0.208),
            (0.876, 0.231, 0.179, 0.021, 0.121),
            (1.096, 0.193, 0.153, 0.011, 0),
            (1.285, 0.156, 0.122, 0.001, 0),
            (1.507, 0.208, 0.145, -0.014, 0),
            (1.638, 0.219, 0.127, -0.004, 0),
            (1.697, 0.167, 0.095, -0.016, 0),
            (1.724, 0.095, 0.077, -0.038, 0),
        ],
        t,
    )
    q = a + v * (pi + 0.013 - a)
    r = 0.009 * cos(q * 9 + 3 * t) + 0.006 * cos(q * 7 - 7 * t)
    p = V((s * (x + r) * sin(q), d - (y + r) * cos(q), z))
    if p.y < 0:
        p.y -= 0.154 * g(z, 0.493, 0.316) * cos(q) ** 1.5 if cos(q) > 0 else 0
    if s == 1 and p.y < 0:
        p.y += 0.048 * g(p.x, door.x, 0.064) * g(p.z, door.z, 0.074)
    return p


for s in sides:

    def seam(t):
        if t < 0.416:
            return mix(f"Hem.{s}", "Root", ease((t - 0.206) / 0.21))
        return mix("Root", "Chest", ease((t - 0.416) / 0.152))

    grid(57, 43, lambda t, v: (coat(t, v, s), seam(t), (v, t)), wool, s < 0)
    for v in (0.001, 0.016, 0.226, 0.517, 0.972):
        line(lambda t: coat(t, v, s), 0.004, seam, edge, 42, 5)
    for t in (0.008, 0.021):
        line(lambda v: coat(t, v, s), 0.003, seam(t), edge, 37, 5)

    # A high collar sweeps outward behind each ear without touching the hair.
    def collar(t, v):
        a = 0.081 + 3.096 * v
        return V(
            (
                s * (0.103 + 0.006 * t) * sin(a),
                -0.039 - (0.081 + 0.009 * t) * cos(a),
                1.669 + t * (0.108 - 0.022 * cos(a)),
            )
        )

    grid(16, 24, lambda t, v: (collar(t, v), body, (v, t)), velvet, s < 0)
    line(lambda v: collar(1, v), 0.004, body, edge, 27)
    line(lambda t: collar(t, 0), 0.004, body, edge, 9)
line(
    lambda t: V((0, -0.031 - 0.009 * t, 1.624 + 0.292 * t)),
    lambda t: 0.079 - 0.021 * sin(t * pi),
    body,
    skin,
    16,
    18,
)
for k, t in enumerate((0.302, 0.387, 0.466, 0.544, 0.619, 0.696, 0.771, 0.859)):
    p = coat(t, 0, 1)
    latch(p + F * 0.008, X, Z, seam(t), 0.891 if k < 6 else 0.787)
for t in (0.077, 0.158, 0.234):
    latch(coat(t, 0, 1) + F * 0.007, X, Z, group("Hem.1"), 0.75)
# A true recessed doorway. The opening follows the ribs and the panel
# is a separate hinged leaf with a moving catch and an enamel lining.
stamp(door - Y * 0.001, X * 0.046, Z * 0.051, body, inner)
stamp(door - Y * 0.003, X * 0.039, Z * 0.043, body, black)
for s in sides:
    p = door + F * 0.003
    stamp(p + X * 0.05 * s, Y * 0.034, Z * 0.053, body, edge)
    stamp(p + Z * 0.053 * s, X * 0.051, Y * 0.034, body, edge)
    line(
        lambda t: door + X * 0.043 * s + F * 0.007 + Z * (0.093 * t - 0.046),
        0.003,
        body,
        inner,
    )
for d, m in ((0.032, gold), (0.026, edge), (0.015, soot)):
    frame(door + F * d, X * 0.049, Z * 0.053, body, m, 0.004)
for z in (-0.033, 0.033):
    p = hinge + Z * z
    line(lambda t: p + Z * (0.021 * t - 0.01), 0.0067, body, gold, 8, 8)
    for s in sides:
        stud(p + Z * 0.011 * s, 0.006, body, rim)
w = group("Portal")
p = hinge - X * 0.043
stamp(p, X * 0.041, Z * 0.047, w, soot)
stamp(p + F * 0.002, X * 0.037, Z * 0.044, w, wool)
frame(p + F * 0.003, X * 0.035, Z * 0.039, w, edge, 0.004)
for j in range(4):
    line(
        lambda t: p + F * 0.004 + Z * (0.072 * t - 0.036) + X * (0.016 * j - 0.024),
        0.0021,
        w,
        edge,
        11,
        5,
    )
w = group("Bolt")
p = hinge - X * 0.077
loop(p + F * 0.009, X * 0.009, Z * 0.016, 0.003, w, rim)
stud(p + F * 0.009 + Z * 0.016, 0.005, w, gold)
w = group("Echo")
frame(door, X * 0.021, Z * 0.03, w, honey, 0.003)
line(lambda t: door + Z * (0.021 - 0.042 * t), 0.0028, w, honey, 7)
for j in range(6):
    q = tau * j / 6
    w = group(f"Boundary.{j}")
    a = X * cos(q) + Z * sin(q)
    b = F.cross(a)
    arc(
        [door + a * 0.026 - b * 0.012, door + a * 0.037, door + a * 0.026 + b * 0.012],
        0.003,
        w,
        honey,
        8,
    )
    stud(door + a * 0.027, 0.005, w, rim)


# Fitted sleeves, tapered boots and individually articulated fingers.
def sleeve(a, b, r, s, w, m):
    u, v = axes(b - a)

    def at(t, q):
        r0 = (
            r * (1 - t)
            + s * t
            + 0.003 * sin(t * 29 + q * tau)
            + 0.002 * cos(11 * q * tau)
        )
        return a.lerp(b, t) + r0 * (u * cos(q * tau) + v * sin(q * tau))

    grid(27, 23, lambda t, q: (at(t, q), w, (q, t)), m)
    stud(a, r, w, m, 16)
    line(lambda t: at(t, 0.083), 0.0032, w, edge, 21, 4)
    line(lambda q: at(0.963, q), 0.004, w, edge, 21, 5)


for s in sides:
    a, k, h = legs[s]
    sleeve(a, k, 0.107, 0.067, group(f"Thigh.{s}"), velvet)
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.076, 0.055, w, soot)
    ring(h + Z * 0.039, Z, 0.062, w, edge, 0.012)
    latch(h + Z * 0.039 + F * 0.062, X, Z, w, 0.678)
    w = group(f"Foot.{s}")
    ahead = (F + 0.163 * s * X).normalized()
    right = Z.cross(ahead)

    def boot(t, v):
        d, x, z, r = profile(
            [
                (-0.087, 0.001, 0.067, 0.001),
                (-0.063, 0.05, 0.081, 0.077),
                (-0.009, 0.063, 0.081, 0.088),
                (0.068, 0.055, 0.068, 0.07),
                (0.123, 0.062, 0.058, 0.058),
                (0.181, 0.058, 0.046, 0.049),
                (0.251, 0.041, 0.031, 0.028),
                (0.293, 0.001, 0.023, 0.001),
            ],
            t,
        )
        return (
            h
            + ahead * d
            + right * x * cos(v * tau)
            + Z * (max(0.00018, z + r * sin(v * tau)) - 0.146)
        )

    grid(28, 22, lambda t, v: (boot(t, v), w, (v, t)), soot)
    for t in (0.318, 0.397, 0.467):
        line(lambda v: boot(t, v * 0.5), 0.005, w, edge, 14)
    for v in (0, 0.5):
        line(lambda t: boot(0.181 + 0.769 * t, v), 0.0028, w, edge, 14, 5)
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.079, 0.057, w, wool)
    axis = (k - a).normalized()
    ring(a + 0.031 * axis, axis, 0.083, w, edge, 0.006)
    ring(a + 0.044 * axis, axis, 0.081, w, velvet, 0.005)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.064, 0.05, w, wool)
    sleeve(h.lerp(k, 0.389), h, 0.069, 0.061, w, velvet)
    for t in (0.09, 0.198, 0.302):
        latch(h.lerp(k, t) + X * s * 0.066, s * Y, Z, w, 0.583)
    w = group(f"Hand.{s}")
    f = group(f"Finger.{s}")
    c = h - Z * 0.054
    oval(c, X * 0.032, Y * 0.049, Z * 0.074, skin, w, 21, 12)
    for j in range(4):
        q = c + Y * (0.023 * j - 0.033)
        a = q - Z * 0.043
        b = a + V((-0.01 * s, 0.002, -0.055 + 0.003 * j))
        d = b + V((-0.019 * s, 0.004, -(0.038, 0.043, 0.032, 0.022)[j]))
        line(lambda t: q.lerp(a, t), 0.012, w, skin, 8, 8)
        arc([a, b, d], lambda t: 0.0126 - 0.0046 * t, f, skin, 14, 9)
        for p, r in ((a, 0.0126), (b, 0.0096), (d, 0.008)):
            stud(p, r, f, skin, 9)
        oval(d + X * 0.007 * s, Z * 0.007, Y * 0.006, X * 0.002, white, f, 8, 6)
        arc(
            [q - Z * 0.027 + X * 0.022 * s, q + X * 0.027 * s, h + X * 0.014 * s],
            0.003,
            w,
            skin,
            8,
            4,
        )
    a = c + V((-0.011 * s, -0.033, 0.026))
    b = a + V((-0.027 * s, -0.041, -0.067))
    arc(
        [a, a + V((-0.017 * s, -0.029, -0.031)), b],
        lambda t: 0.019 - 0.008 * t,
        w,
        skin,
        13,
        9,
    )
    stud(b, 0.011, w, skin, 11)
mesh.finish("The right to leave")


def pose(name, t, p, key, beat):
    def plea(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    walk = float(name == "Move")
    ask = plea(3, 17, 22, 39)
    release = plea(9, 19, 72, 79)
    open_ = plea(19, 29, 67, 73)
    offer = plea(23, 37, 56, 75)
    exit_ = plea(31, 49, 49, 64)
    recoil = plea(51, 62, 66, 84)
    flinch = beat("Hit", 0.024, 0.188, 0.291, 0.603)
    brace = beat("Hit", 0.216, 0.561, 0.673, 0.926)
    point = beat("Victory", 0.047, 0.293, 0.572, 0.837)
    bow = beat("Victory", 0.354, 0.552, 0.676, 0.944)
    sink = beat("Yield", 0.041, 0.623)
    faint = beat("Yield", 0.374, 0.942)
    off = V(
        (
            0.017 * sin(p)
            + 0.042 * walk * cos(p)
            + 0.089 * ask
            - 0.044 * offer
            - 0.067 * exit_
            + 0.082 * recoil
            - 0.074 * flinch
            + 0.074 * point
            - 0.087 * sink,
            0.006 * cos(p)
            + 0.093 * ask
            - 0.164 * offer
            + 0.096 * recoil
            + 0.109 * flinch
            - 0.043 * brace
            - 0.069 * bow
            + 0.066 * faint,
            -0.025
            - 0.012 * cos(p)
            - 0.085 * walk
            - 0.043 * walk * cos(2 * p)
            - 0.074 * ask
            - 0.114 * offer
            - 0.042 * recoil
            - 0.078 * flinch
            - 0.144 * brace
            - 0.081 * bow
            - 0.181 * sink
            - 0.142 * faint,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        target = h + walk * (
            0.221 * F * cos(phase) + 0.119 * Z * max(0, sin(phase)) ** 2
        )
        top, low, slide = solve(a, k, h, a + off, target, F + X * 0.267 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Hem.{s}",
            Q(
                X,
                0.018 * sin(phase)
                - 0.092 * walk
                - 0.309 * walk * cos(phase)
                - 0.201 * ask
                - 0.108 * offer
                - 0.199 * recoil
                - 0.242 * flinch
                - 0.269 * brace
                - 0.131 * bow
                - 0.527 * sink
                - 0.085 * faint,
            )
            @ Q(
                Y,
                -s
                * (
                    0.047
                    + 0.032 * cos(phase)
                    + 0.094 * walk
                    + 0.061 * offer
                    + 0.12 * recoil
                    + 0.162 * flinch
                    + 0.109 * point
                    + 0.272 * sink
                ),
            ),
            Z * (0.032 * walk + 0.047 * brace + 0.067 * sink + 0.137 * faint),
        )
    bend = Q(
        Z,
        0.026
        + 0.047 * sin(p)
        - 0.114 * walk * cos(p)
        - 0.438 * ask
        + 0.324 * offer
        - 0.292 * recoil
        + 0.431 * flinch
        - 0.147 * brace
        - 0.456 * point
        + 0.34 * faint,
    ) @ Q(
        X,
        0.02 * cos(p)
        + 0.122 * walk
        + 0.183 * ask
        - 0.116 * offer
        + 0.164 * recoil
        - 0.391 * flinch
        + 0.396 * brace
        + 0.288 * bow
        - 0.118 * point
        + 0.684 * faint,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.088
            + 0.138 * cos(p)
            + 0.129 * walk * cos(p)
            + 0.421 * ask
            - 0.284 * offer
            + 0.16 * exit_
            + 0.26 * recoil
            - 0.551 * flinch
            + 0.41 * point
            - 0.291 * sink,
        )
        @ Q(
            X,
            -0.116
            + 0.047 * sin(p)
            - 0.071 * walk
            + 0.277 * ask
            - 0.116 * offer
            + 0.296 * recoil
            + 0.107 * flinch
            + 0.211 * brace
            - 0.181 * point
            + 0.32 * bow
            + 0.428 * faint,
        ),
    )
    for s, (a, k, h) in arms.items():
        invitation = ask if s == 1 else offer
        clear = offer if s == 1 else ask
        sign = point if s == 1 else bow
        key(
            f"Curl.{s}",
            Q(
                X,
                0.067 * cos(2 * p + s)
                + 0.171 * walk
                + 0.16 * ask
                - 0.161 * offer
                + 0.227 * recoil
                - 0.273 * flinch
                + 0.286 * bow
                + 0.318 * faint,
            ),
        )
        key(
            f"Arm.{s}",
            Q(
                Y,
                -s
                * (
                    0.043
                    + 0.046 * cos(p + s)
                    + 0.134 * walk
                    + 0.084 * invitation
                    + 0.971 * clear
                    + 0.191 * recoil
                    + 0.276 * flinch
                    + 0.546 * sign
                    + 0.177 * faint
                ),
            )
            @ Q(
                X,
                -0.062
                + 0.094 * sin(p + s)
                + 0.351 * walk * cos(p) * s
                - 0.514 * invitation
                - 0.224 * clear
                + 0.093 * recoil
                + 0.176 * flinch
                - 0.513 * brace
                - 0.791 * sign
                - 0.19 * faint,
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                Z,
                -s
                * (
                    0.054
                    + 0.126 * sin(p + s)
                    + 0.117 * walk
                    + 0.641 * invitation
                    - 0.166 * clear
                    + 0.291 * recoil
                    + 0.166 * flinch
                    + 0.284 * brace
                    - 0.304 * sign
                    + 0.226 * faint
                ),
            )
            @ Q(
                X,
                -0.114
                + 0.072 * cos(p + s)
                - 0.128 * walk
                - 1.103 * invitation
                - 0.131 * clear
                - 0.272 * recoil
                + 0.184 * flinch
                - 0.79 * brace
                - 0.372 * sign
                - 0.091 * faint,
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                Y,
                -s
                * (
                    0.073 * sin(p + s)
                    + 0.117 * walk
                    - 0.461 * invitation
                    + 0.391 * clear
                    - 0.221 * recoil
                    + 0.433 * flinch
                    - 0.557 * sign
                    + 0.173 * faint
                ),
            )
            @ Q(
                X,
                0.046 * cos(p + s)
                - 0.388 * invitation
                + 0.231 * clear
                - 0.259 * recoil
                - 0.232 * brace
                + 0.152 * sign
                + 0.136 * faint,
            ),
        )
        key(
            f"Finger.{s}",
            Q(
                Y,
                s
                * (
                    0.177
                    + 0.126 * cos(2 * p + s)
                    + 0.11 * walk
                    + 0.42 * invitation
                    - 0.271 * clear
                    + 0.253 * recoil
                    + 0.511 * flinch
                    - 0.212 * sign
                    - 0.138 * faint
                ),
            ),
        )
    key(
        "Bolt",
        Q(
            X,
            0.111 * sin(p)
            + 0.067 * walk
            - 0.792 * release
            + 0.153 * flinch
            + 0.196 * point
            - 0.177 * sink,
        ),
    )
    key(
        "Portal",
        Q(
            Z,
            0.239
            + 0.042 * cos(p)
            + 0.066 * walk
            + 1.479 * open_
            + 0.183 * flinch
            + 0.456 * point
            - 0.212 * sink,
        ),
    )
    goal = V((0, -2.053, 1.373))
    start = chest + bend @ (door - chest) + off
    shift = bend.inverted() @ ((goal - start) * exit_)
    key("Echo", Q().slerp(bend.inverted() @ Q(Y, 1.624 * exit_), exit_), shift)
    for j in range(6):
        q = tau * j / 6
        key(
            f"Boundary.{j}",
            Q(
                Y,
                0.069 * cos(p + q)
                + 0.074 * walk
                + 0.551 * exit_
                - 0.081 * flinch
                + 0.091 * point
                - 0.073 * sink,
            ),
            0.206 * exit_ * (X * cos(q) + Z * sin(q)),
        )


bake(rig, (112, 43, 92, 27, 118, 98), pose)
