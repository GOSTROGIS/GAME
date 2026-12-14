"""Polly Chimewell. One More Verse.
Blender 4.3.2 -- pollychimewell.py -- polly_chimewell/model.glb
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
rng = random.Random(66105)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Polly Chimewell", bpy.data.armatures.new("Discharge singer")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.074, 1.681))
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
    k = V((0.167 * s, 0.044 + 0.028 * s, 0.563))
    h = V((0.202 * s, 0.011 + 0.077 * s, 0.063))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.207 * s, 0.019, 1.477))
    k = V((-0.427, -0.004, 1.392)) if s < 0 else V((0.372, -0.094, 1.182))
    h = V((-0.632, -0.184, 1.519)) if s < 0 else V((0.333, -0.421, 1.102))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    joint(f"Coat.{s}", X * 0.156 * s + Z * 1.102, X * 0.287 * s + Z * 0.421, "Root")
    joint(f"Sleeve.{s}", k, k - Z * 0.351, f"Arm.{s}")
    joint(
        f"Stole.{s}",
        V((s * 0.173, -0.173, 1.168)),
        V((s * 0.187, -0.271, 0.781)),
        "Root",
    )
fasten = V((-0.169, -0.181, 1.478))
hinge = arms[1][2] + Z * 0.058 + F * 0.061 - X * 0.025
up = (Z + 0.348 * F).normalized()
joint("Leaf", hinge, hinge + up * 0.237, "Hand.1")
N = 22


# Fit equal-length chain segments to both moving endpoints with gravity and swing.
def chain(a, b, wave):
    d = (F * (0.458 + wave) - Z).normalized()

    def curve(h):
        return [a.lerp(b, i / 48) + d * h * (i * (48 - i) / 576) for i in range(49)]

    lo, hi = 0, 0.61
    for _ in range(12):
        h = (lo + hi) * 0.5
        row = curve(h)
        if sum((u - v).length for u, v in zip(row, row[1:])) < 0.953:
            lo = h
        else:
            hi = h
    length = [0]
    for u, v in zip(row, row[1:]):
        length.append(length[-1] + (u - v).length)
    knots = [a]
    i = 1
    for j in range(1, N):
        t = j * length[-1] / N
        while length[i] < t:
            i += 1
        knots.append(
            row[i - 1].lerp(row[i], (t - length[i - 1]) / (length[i] - length[i - 1]))
        )
    return knots + [b]


base = chain(fasten, hinge, 0)
for j in range(N):
    joint(f"Link.{j}", base[j], base[j + 1], "Root")
for j in range(4):
    p = arms[-1][2] + Z * (0.029 - 0.034 * j)
    joint(f"Primary.{j}", p, p - X * 0.177, "Hand.-1")
jaw = head + F * 0.144 + Z * 0.061
joint("Bill", jaw, jaw + F * 0.143, "Head")
joint("Crest", head + Z * 0.238, head + Z * 0.253 + Y * 0.189, "Head")
joint("Tail", V((0, 0.209, 0.961)), V((0, 0.482, 0.697)), "Root")
song = head + F * 0.077 + Z * 0.049
joint("Verse", song, song + F * 0.083, "Head")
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
            if label == "Down":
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


down = mesh.front = surface("Down", (0.832, 0.426, 0.017), 0.013, 0.709, cloth="linen")
bright = surface("Canary", (0.911, 0.597, 0.031), 0.027, 0.687)
golden = surface("Saffron", (0.617, 0.281, 0.014), 0.047, 0.618)
olive = surface("Flight", (0.294, 0.157, 0.009), 0.068, 0.642)
umber = surface("Shadow", (0.111, 0.041, 0.003))
white = surface("Plume", (0.736, 0.613, 0.493), 0.062, 0.72)
pale = surface("Crest", (0.508, 0.384, 0.252), 0.045, 0.76)
ivory = surface("Old ivory", (0.647, 0.429, 0.224), 0.12, 0.436, cloth="linen")
rose = surface("Coral throat", (0.203, 0.042, 0.021))
black = surface("Jet", (0.003, 0.001, 0.0007), 0.241, 0.176)
glint = surface("Chapel window", (0.918, 0.774, 0.629), 0.11, 0.282, 0.712)
pitch = surface("Ink", (0.018, 0.006, 0.002))
foot = surface("Apricot", (0.442, 0.146, 0.061), 0.16, 0.511, cloth="iron")
pad = surface("Rose scales", (0.254, 0.072, 0.023), 0.153, 0.527)
wool = surface("Oblate", (0.024, 0.014, 0.006), 0.081, 0.686, cloth="linen")
soot = surface("Dusk", (0.011, 0.007, 0.006), 0.107, 0.689)
gray = surface("Threadbare", (0.108, 0.065, 0.032), 0.07, 0.72)
lace = surface("Tatted linen", (0.379, 0.258, 0.154), 0.073, 0.707, cloth="linen")
silk = surface("Scarlet damask", (0.317, 0.008, 0.011), 0.149, 0.531, cloth="linen")
gold = surface("Old gilding", (0.427, 0.257, 0.067), 0.819, 0.361, cloth="iron")
rim = surface("Foil", (0.584, 0.343, 0.089), 0.827, 0.334)
chainmetal = surface("Burnished link", (0.336, 0.187, 0.048), 0.811, 0.28)
leather = surface("Goatskin", (0.017, 0.007, 0.005), 0.16, 0.367, cloth="iron")
paper = surface("Parchment", (0.638, 0.429, 0.214), 0.012, 0.738)
note = surface("Last verse", (0.997, 0.583, 0.096), 0.183, 0.277, 2.47)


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


# Cambered vanes, tapered at the rachis. The last sixth curls under the leading edge.
def feather(p, q, u, width, w, m, shaft=None, camber=0.007, n=9):
    d = (q - p).normalized()
    normal = d.cross(u).normalized()
    u = normal.cross(d)

    def vane(t, v):
        a = 2 * v - 1
        r = width * sin(pi * t) ** 0.66 * (0.813 + 0.28 * t)
        return (
            p.lerp(q, t)
            + r * u * (a + 0.267 * t * t)
            + normal * camber * (sin(t * pi) * (0.98 - 0.73 * a * a) - 0.73 * t**4)
        )

    grid(n, 4, lambda t, v: (vane(t, v), w, (t, v)), m)
    if shaft:
        line(
            lambda t: vane(t, 0.5),
            lambda t: width * 0.071 * (1 - 0.92 * t),
            w,
            shaft,
            n,
            4,
        )


face = group("Head")


def cheek(t, v):
    z, x, y, d = profile(
        [
            (-0.119, 0.061, 0.081, 0.019),
            (-0.061, 0.121, 0.141, 0.03),
            (0.029, 0.167, 0.168, 0.019),
            (0.112, 0.169, 0.187, 0.007),
            (0.194, 0.143, 0.149, 0.021),
            (0.244, 0.073, 0.083, 0.029),
            (0.251, 0.002, 0.001, 0.031),
        ],
        t,
    )
    a = v * tau
    r = 0.0021 * sin(19 * a + 9 * t) + 0.0016 * cos(32 * a - 13 * t)
    return head + V(((x + r) * sin(a), d - (y + r) * cos(a), z))


grid(41, 76, lambda t, v: (cheek(t, v), face, (t, v)), down)
for j in range(6):
    for i in range(34):
        t = 0.129 + 0.103 * j + rand(-0.026, 0.026)
        v = (i + (0.51 if j % 2 else 0) + rand(-0.171, 0.171)) / 34
        if min(v, 1 - v) < 0.14 and t > 0.27:
            continue
        d = V((sin(tau * v), -cos(tau * v), 0))
        p = cheek(t + 0.078, v)
        q = (
            cheek(t - 0.031, v + 0.009 * sin(tau * v))
            + d * 0.021
            - Z * rand(0.017, 0.029)
        )
        feather(
            p,
            q,
            d.cross(Z),
            0.019,
            face,
            rng.choice((golden, bright, down, down)),
            None,
            0.007,
            6,
        )
for i in range(103):
    a = tau * i / 103
    p = cheek(0.621 + 0.107 * sin(4 * a), i / 103)
    n = V((sin(a), -cos(a), 0))
    if abs(p.x) < 0.09 and n.y < 0:
        continue
    arc(
        [p, p + n * 0.009 + Z * 0.008, p + n * 0.021 - Z * 0.019],
        lambda t: 0.0041 * (1 - t),
        face,
        bright if i % 3 == 1 else down,
        8,
        4,
    )
for s in sides:
    n = V((s * 0.746, -0.666, 0))
    u = Z.cross(n)
    c = head + n * 0.144 + Z * 0.122
    oval(c - n * 0.007, u * 0.063, -n * 0.029, Z * 0.052, golden, face, 18, 11)
    oval(c, u * 0.042, -n * 0.032, Z * 0.043, umber, face, 21, 14)
    c += n * 0.007
    loop(c + n * 0.017, u * 0.036, Z * 0.037, 0.0037, face, ivory, 27, 6)
    oval(c, u * 0.036, -n * 0.036, Z * 0.036, black, face, 26, 14)
    stud(c + n * 0.031 + Z * 0.014 + u * 0.006, 0.0063, face, glint, 11)
    stud(c + n * 0.033 - Z * 0.008 - u * 0.007, 0.0027, face, pale, 9)
    for j in range(12):
        a = j * tau / 12
        d = Z * cos(a) + u * sin(a)
        feather(
            c + n * 0.012 + d * 0.041,
            c + n * 0.002 + d * 0.074 + Y * 0.022,
            d.cross(n),
            0.011,
            face,
            bright if j < 3 else golden,
            None,
            0.004,
            6,
        )
# Split upper bill with a true change in curvature along the cutting edge.
bill = group("Bill")


def beak(t, q, side):
    d, r, z, h = profile(
        [
            (0.129, 0.067, 0.068, 0.054),
            (0.181, 0.059, 0.071, 0.047),
            (0.236, 0.039, 0.074, 0.031),
            (0.275, 0.014, 0.077, 0.014),
            (0.291, 0.001, 0.071, 0.002),
        ],
        t,
    )
    a = q * pi
    return head + V(
        (r * cos(a), -d, z + side * h * sin(a) - (0.004 + 0.016 * t if side < 0 else 0))
    )


for side in sides:
    w = face if side == 1 else bill
    grid(21, 26, lambda t, v: (beak(t, v, side), w, (v, t)), ivory, side < 0)
    grid(
        19,
        5,
        lambda t, v: (beak(t, 0, side).lerp(beak(t, 1, side), v), w, (t, v)),
        rose,
        side < 0,
    )
    for j in (0, 1):
        line(lambda t: beak(t, j, side), 0.0026, w, pale, 16, 5)
for v in (0.214, 0.786):
    oval(beak(0.258, v, 1), X * 0.004, Y * 0.012, Z * 0.005, umber, face, 12, 7)
line(
    lambda t: beak(0.497 + 0.024 * sin(11 * t) + 0.131 * t, t * 0.497, 1) + Z * 0.0011,
    0.0022,
    face,
    umber,
    17,
    5,
)
line(
    lambda t: beak(0.557 + 0.119 * t, 0.22 - 0.084 * t, 1) + X * 0.001,
    0.00113,
    face,
    umber,
    9,
    5,
)
oval(jaw + F * 0.051, X * 0.027, Y * 0.058, Z * 0.01, rose, bill, 14, 8)
# Pale swept crown and trailing individual barbs.
w = group("Crest")
for j in range(4):
    for i in range(14):
        a = (i - 6.5) / 6.5
        z = abs(a)
        start = head + V(
            (0.113 * a, -0.113 + 0.096 * z + 0.047 * j, 0.207 - 0.066 * z + 0.009 * j)
        )
        bridge = head + V((0.141 * a, 0.012 + 0.031 * j, 0.298 - 0.096 * z - 0.024 * j))
        bend = head + V(
            (
                0.183 * a,
                0.123 + 0.038 * j,
                0.31 - 0.158 * z - 0.027 * j + rand(-0.009, 0.009),
            )
        )
        tip = head + V(
            (
                0.173 * a,
                0.237 + 0.047 * j - 0.021 * z,
                0.356 - 0.224 * z - 0.063 * j + rand(-0.019, 0.017),
            )
        )
        u = V((1, 0.081 * a, -a)).normalized()

        def blade(t, v):
            radius = 0.029 * sin(t * pi) ** 0.733 * (1.251 - 0.571 * t)
            return (
                path([start, bridge, bend, tip], t)
                + u * (v * 2 - 1) * radius
                + Z * 0.0049 * sin(v * pi) * sin(t * pi)
            )

        grid(
            17, 5, lambda t, v: (blade(t, v), w, (t, v)), white if (i + j) % 4 else pale
        )
        for k in range(3):
            line(
                lambda t: blade(t, k * 0.431 + 0.08)
                + Z * (0.003 + 0.008 * t)
                + Y * 0.013 * t,
                lambda t: 0.0029 * (1 - t),
                w,
                white,
                17,
                4,
            )
for s in sides:
    for j in range(15):
        t = j / 14
        a = head + V((s * (0.039 + 0.107 * t), -0.116 + 0.094 * t, 0.203 - 0.047 * t))
        b = a + V((0.029 * s, 0.096, 0.089 - 0.038 * t))
        c = a + V((0.047 * s, 0.204, 0.096 - 0.113 * t))
        arc([a, b, c], lambda u: 0.0079 * (1 - 0.984 * u), w, white, 13, 5)
w = group("Verse")
for i in range(3):
    c = song + Y * 0.012 * i
    loop(c, X * (0.023 + 0.022 * i), Z * (0.019 + 0.019 * i), 0.0034, w, note, 29, 5)
body = group("Chest")
hip = group("Root")


def neck(t, q):
    a = tau * q
    r = 0.124 - 0.027 * t + 0.006 * cos(19 * a + 6 * t)
    return V((r * sin(a), -0.041 - 0.044 * t - r * cos(a), 1.482 + 0.254 * t))


def neckskin(t):
    return mix("Chest", "Head", ease((t - 0.111) / 0.693))


grid(19, 43, lambda t, q: (neck(t, q), neckskin(t), (q, t)), down)
for j in range(27):
    a = j / 27
    feather(
        neck(0.837, a),
        neck(0.197 + rand(-0.043, 0.053), a)
        + V((0.023 * sin(a * tau), -0.023 * cos(a * tau), -0.016)),
        V((cos(a * tau), sin(a * tau), 0)),
        0.021,
        neckskin(0.35),
        bright if j % 3 else golden,
        None,
        0.01,
        8,
    )


def tunic(t, q):
    z, x, y = profile(
        [
            (0.873, 0.292, 0.263),
            (1.11, 0.207, 0.178),
            (1.244, 0.23, 0.179),
            (1.414, 0.263, 0.187),
            (1.498, 0.216, 0.151),
            (1.557, 0.121, 0.158),
        ],
        t,
    )
    a = q * tau
    r = 0.012 * sin(a * 17 + 4 * t) + 0.007 * sin(23 * a - 8 * t)
    return V(
        ((x + r) * sin(a), -(y + r) * cos(a), z + 0.022 * cos(a * 12) * (1 - t) ** 3)
    )


def binding(t):
    return mix("Root", "Chest", ease((t - 0.234) / 0.176))


grid(29, 67, lambda t, q: (tunic(t, q), binding(t), (q, t)), wool)
for j in range(15):
    line(
        lambda t: tunic(t, j / 15 + 0.011 * cos(9 * t + j)),
        0.0044,
        binding,
        gray,
        28,
        5,
    )
for j in range(3):
    line(
        lambda q: V(
            (
                0.237 * sin(tau * q),
                -0.208 * cos(tau * q),
                1.087 + 0.012 * sin(99 * q + j * tau / 3),
            )
        ),
        0.0108,
        hip,
        gray,
        113,
        6,
    )
for j in range(22):
    p = tunic(1, j / 22)
    arc([p, p + Z * 0.036, tunic(1, (j + 1) / 22)], 0.0034, body, lace, 10, 5)
c = V((0, -0.213, 1.443))
stud(c, 0.031, body, gold, 12)
for u in (X, Z):
    line(
        lambda t: c - Z * 0.067 + u * (t - 0.5) * (0.076 if u.x else 0.129),
        lambda t: 0.009 + 0.003 * cos(tau * t),
        body,
        rim,
        13,
        8,
    )
for s in sides:

    def robe(t, v):
        a = s * (0.001 + pi * v)
        r = 0.037 * cos(13 * a + 6 * t) + 0.018 * sin(19 * a - 4 * t)
        return V(
            (
                sin(a) * (0.221 + 0.269 * t + r),
                -cos(a) * (0.19 + 0.31 * t + r) + 0.109 * t * t,
                1.105
                - t
                * (
                    0.894
                    + 0.045 * cos(a * 13)
                    + 0.016 * sin(a * 37)
                    - 0.106 * max(0, cos(a)) ** 4
                ),
            )
        )

    def fabric(t):
        return mix("Root", f"Coat.{s}", ease(t / 0.228))

    grid(32, 84, lambda t, v: (robe(t, v), fabric(t), (v, t)), wool, s < 0)
    grid(
        21,
        68,
        lambda t, v: (robe(t, v) * 0.961 + Z * 0.017, fabric(t), (v, t)),
        soot,
        s > 0,
    )
    for i in range(10):
        v = (i + 0.4) / 10
        line(lambda t: robe(t, v + 0.017 * cos(t * 14)), 0.0027, fabric, gray, 41, 4)
        for j in range(5):
            t = 0.157 + 0.164 * j
            for k in sides:

                def leaf(u, q):
                    y = t + 0.092 * u
                    return robe(
                        y,
                        v
                        + 0.017 * cos(t * 14)
                        + k * (0.031 * u + 0.011 * sin(pi * u) * (q - 0.5) * 2),
                    )

                grid(
                    6,
                    3,
                    lambda u, q: (leaf(u, q), fabric(t + 0.092 * u), (q, u)),
                    gray,
                    k == s,
                )
        for j in range(4):
            p = robe(1, v + 0.009 * j)
            length = rand(0.011, 0.046)
            line(
                lambda t: p + Z * (-length * t) + X * 0.003 * cos(t * 12),
                lambda t: 0.003 * (1 - t),
                group(f"Coat.{s}"),
                gray,
                6,
                4,
            )
    line(lambda v: robe(1, v), 0.005, group(f"Coat.{s}"), gray, 91, 5)

    # Gold tendrils and reliquaries on the two arms of the stole.
    def stole(t, v):
        x, y, z = profile(
            [
                (0.148, 0.133, 1.486),
                (0.153, 0.019, 1.577),
                (0.155, -0.167, 1.503),
                (0.149, -0.207, 1.274),
                (0.168, -0.191, 1.073),
                (0.207, -0.278, 0.803),
                (0.25, -0.331, 0.524),
            ],
            t,
        )
        return V(
            (
                s * (x + 0.139 * (v - 0.5)),
                y + 0.014 * sin(v * 8 + t * 7),
                z + 0.029 * (v - 0.5),
            )
        )

    def ribbon(t):
        if t < 0.68:
            return mix("Chest", "Root", ease((t - 0.49) / 0.182))
        return mix("Root", f"Stole.{s}", ease((t - 0.68) / 0.112))

    grid(44, 11, lambda t, v: (stole(t, v), ribbon(t), (t, v)), silk, s < 0)
    for v in (0.03, 0.97):
        line(lambda t: stole(t, v), 0.0046, ribbon, gold, 44, 5)
    line(
        lambda t: stole(t, 0.5 + 0.144 * sin(28 * t)) + F * 0.003,
        0.0021,
        ribbon,
        rim,
        51,
        4,
    )
    for j in range(11):
        t = 0.279 + 0.057 * j
        for k in sides:
            line(
                lambda u: stole(
                    t + 0.049 * u,
                    0.5 + 0.144 * sin(28 * t) + k * 0.259 * sin(u * pi * 0.68),
                )
                + F * 0.004,
                0.002,
                ribbon(t),
                rim,
                9,
                4,
            )
    for j in range(6):
        p = stole(1, 0.09 + 0.163 * j)
        w = group(f"Stole.{s}")
        line(lambda t: p - Z * 0.102 * t, lambda t: 0.009 + 0.005 * t, w, gold, 9)
        ring(p - Z * 0.023, Z, 0.009, w, rim, 0.004, 9)
    for j in (0.561, 0.748):
        p = stole(j, 0.45) + F * 0.019
        w = ribbon(j)
        oval(p, X * 0.026, Y * 0.011, Z * 0.047, lace, w, 16, 8)
        loop(p + F * 0.009, X * 0.027, Z * 0.048, 0.005, w, gold, 21)
        stud(p + F * 0.016, 0.009, w, rim)
stud(fasten, 0.039, body, gold, 14)
loop(fasten + F * 0.022, X * 0.038, Z * 0.038, 0.006, body, rim, 19)
w = group("Tail")
for j in range(11):
    a = (j - 5) / 5
    p = V((0.122 * a, 0.167, 0.967))
    q = V((0.21 * a, 0.827 - 0.091 * a * a, 0.436 + 0.162 * a * a))
    feather(p, q, X, 0.058, w, olive if j % 2 else golden, rim, 0.014, 15)
for j in range(9):
    a = (j - 4) / 4
    p = V((0.123 * a, 0.209, 0.928))
    q = V((0.218 * a, 0.742 - 0.101 * a * a, 0.598 + 0.097 * a * a))
    feather(p, q, -X, 0.06, w, golden if j % 2 else olive, bright, 0.027, 17)
for s in sides:
    a, k, h = legs[s]
    w = group(f"Thigh.{s}")
    line(lambda t: a.lerp(k, t), 0.096, w, soot, 7, 15)
    w = group(f"Shin.{s}")
    line(lambda t: k.lerp(h, t), lambda t: 0.063 - 0.037 * t, w, foot, 11, 16)
    for j in range(16):
        ring(
            k.lerp(h, 0.229 + 0.05 * j), k - h, 0.056 - 0.00181 * j, w, pad, 0.0046, 14
        )
    w = group(f"Foot.{s}")
    oval(h, X * 0.043, Y * 0.061, Z * 0.036, foot, w, 13, 8)
    for j in range(4):
        angle = (j - 1) * 0.541 + s * 0.189 if j != 3 else pi - s * 0.16
        d = V((sin(angle), -cos(angle), 0))
        u = Z.cross(d)
        end = h + d * (0.239 if j == 1 else 0.148) - Z * 0.039

        def toe(t):
            return h.lerp(end, t) + u * 0.009 * sin(t * pi) - Z * 0.016 * sin(t * pi)

        line(toe, lambda t: 0.022 - 0.008 * t, w, foot, 12, 9)
        for i in range(8):
            ring(toe(0.209 + 0.101 * i), d, 0.021 - 0.00083 * i, w, pad, 0.0024, 9)
        oval(end, X * 0.019, Y * 0.021, Z * 0.0237, pad, w, 12, 8)
        arc(
            [end, end + d * 0.027 + Z * 0.004, end + d * 0.049 - Z * 0.022],
            lambda t: 0.011 - 0.0107 * t,
            w,
            black,
            9,
            6,
        )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    line(lambda t: a.lerp(k, t), lambda t: 0.105 + 0.017 * sin(17 * t), w, wool, 21, 21)
    oval(a, X * 0.119, Y * 0.127, Z * 0.103, wool, w, 19, 11)
    for j in range(3):
        ring(a.lerp(k, 0.16 + 0.307 * j), k - a, 0.111, w, gray, 0.007, 18)
    w = group(f"Forearm.{s}")
    line(lambda t: k.lerp(h, t), lambda t: 0.093 - 0.041 * t, w, down, 15, 17)
    for j in range(4):
        if j == 0:
            line(
                lambda t: k.lerp(h, 0.459 * t),
                lambda t: 0.139 - 0.027 * t + 0.014 * cos(13 * t),
                w,
                wool,
                17,
                19,
            )
        ring(k.lerp(h, 0.424 + 0.017 * j), h - k, 0.126 - 0.006 * j, w, lace, 0.005, 21)
    b = group(f"Sleeve.{s}")

    def sleeve(t, q):
        a = tau * q
        r = 0.123 + 0.071 * t + 0.017 * sin(13 * a + t * 4)
        return k + V(
            (
                r * sin(a),
                -r * cos(a),
                0.082 - (0.441 + 0.111 * cos(a) + 0.058 * cos(13 * a)) * t,
            )
        )

    grid(17, 57, lambda t, q: (sleeve(t, q), b, (t, q)), wool)
    for i in (0.911, 0.989):
        line(lambda q: sleeve(i, q), 0.005, b, lace, 81, 5)
    oval(k, X * 0.13, Y * 0.133, Z * 0.119, wool, b, 17, 10)
    u, v = axes(h - k)
    for j in range(14):
        n = u * cos(tau * j / 14) + v * sin(tau * j / 14)
        p = k.lerp(h, 0.446) + n * 0.057
        q = h + n * 0.063 + (h - k).normalized() * 0.024
        feather(
            p,
            q,
            (h - k).cross(n),
            0.023,
            w,
            bright if j % 2 else golden,
            down,
            0.009,
            9,
        )
    w = group(f"Hand.{s}")
    oval(h, X * 0.074, Y * 0.081, Z * 0.066, down, w, 17, 9)
    if s < 0:
        for j in range(12):
            theta = 0.623 - 0.162 * j
            p = h + Z * (0.057 - 0.012 * j)
            q = p + V(
                (-0.382 * cos(theta), -0.095 + 0.196 * (j / 12), 0.358 * sin(theta))
            )
            b = group(f"Primary.{j//3}")
            feather(
                p,
                q,
                V((sin(theta), 0.31, cos(theta))),
                0.047,
                b,
                bright if j < 3 else golden,
                olive,
                0.021,
                17,
            )
            feather(
                p + F * 0.009,
                p.lerp(q, 0.693) + F * 0.043,
                V((sin(theta), 0.31, cos(theta))),
                0.039,
                b,
                down,
                bright,
                0.017,
                13,
            )
            feather(
                p + F * 0.033,
                p.lerp(q, 0.406) + F * 0.064,
                V((sin(theta), 0.31, cos(theta))),
                0.03,
                b,
                golden if j % 3 else bright,
                down,
                0.01,
                9,
            )
    else:
        for j in range(6):
            p = h + V((0.021 * (j - 2), -0.026, 0.003 * j))
            q = h + V((-0.174 + 0.032 * j, -0.129, 0.057 + 0.014 * j))
            feather(p, q, Z, 0.026, w, bright if j % 2 else down, golden, 0.012, 11)
# Page pivots along the bound edge, away from the reader.
w = group("Hand.1")
for s in sides:
    across = V((s, -0.372, 0.067)).normalized()
    n = (F - Z * 0.348 + X * (-s * 0.372)).normalized()

    def book(t, q, d):
        return hinge + up * q * 0.276 + across * t * 0.22 + n * d

    for m, d in ((leather, 0.017), (paper, -0.016)):
        for side in (0, 1):
            grid(
                6,
                6,
                lambda t, q: (book(t, q, d + 0.012 * side), w, (t, q)),
                m,
                side == (s == 1),
            )
        for q in (0, 1):
            grid(9, 4, lambda t, v: (book(t, q, d + 0.012 * v), w, (t, v)), m)
            grid(9, 4, lambda t, v: (book(q, t, d + 0.012 * v), w, (t, v)), m)
    for i in range(5):

        def page(t, q):
            return book(
                t, q, -0.005 - 0.011 * i - 0.029 * sin(pi * t) ** 0.71
            ) + Z * 0.008 * cos(9 * t + i)

        grid(13, 3, lambda t, q: (page(t, q), w, (t, q)), paper, s > 0)
        line(lambda t: page(t, 1), 0.0021, w, pale, 16, 4)
    for q in (0.042, 0.959):
        line(lambda t: book(t, q, 0.031), 0.0032, w, gold)
        line(lambda t: book(q, t, 0.031), 0.0032, w, gold)
        for i in (0.067, 0.928):
            stud(book(i, q, 0.032), 0.018, w, gold, 9)
    c = book(0.512, 0.5, 0.035)
    loop(c, X * 0.073 + F * 0.029 * s, up * 0.109, 0.004, w, gold, 29)
    oval(c, X * 0.031, Y * 0.009, up * 0.046, rim, w, 13, 8)
    stud(c + up * 0.041 + X * 0.019, 0.022, w, rim, 13)
    arc(
        [
            c + up * 0.042 + X * 0.019,
            c + up * 0.049 + X * 0.047,
            c + up * 0.053 + X * 0.061,
        ],
        lambda t: 0.009 * (1 - t),
        w,
        rim,
        6,
        4,
    )
    stud(c + up * 0.046 + X * 0.022 + F * 0.022, 0.0039, w, black)
    for i in range(7):
        arc(
            [
                c + F * 0.011,
                c + F * 0.024 - X * 0.022 - up * 0.003 * i,
                c - X * (0.017 + 0.006 * i) - up * 0.031 + F * 0.018,
            ],
            0.0028,
            w,
            gold,
            7,
            4,
        )
    arc(
        [c, c - X * 0.021 - up * 0.014, c - X * 0.057 - up * 0.071],
        lambda t: 0.013 * (1 - t),
        w,
        gold,
        11,
    )
line(lambda t: hinge + up * 0.286 * t, 0.022, w, leather, 8, 14)
for i in range(5):
    ring(hinge + up * (0.018 + 0.061 * i), up, 0.024, w, gold, 0.004, 14)
w = group("Leaf")


def flight(t, q):
    return (
        hinge
        + up * q * 0.277
        + X * 0.213 * t
        + F * (0.061 * t - 0.127 * sin(pi * t))
        + 0.009 * Z * sin(11 * t)
    )


grid(25, 4, lambda t, q: (flight(t, q), w, (t, q)), paper)
for j in range(7):
    line(
        lambda t: flight(0.139 + 0.729 * t, 0.192 + 0.098 * j) + Y * 0.002,
        0.0015,
        w,
        pitch,
        15,
        4,
    )
for j in range(N):
    p, q = base[j : j + 2]
    d = (q - p).normalized()
    v = d.cross(F).normalized()
    loop(
        (p + q) * 0.5,
        d * 0.027,
        (v if j % 2 else d.cross(v)) * 0.011,
        0.0039,
        group(f"Link.{j}"),
        chainmetal,
        13,
        5,
    )
mesh.finish("One More Verse")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    open_ = cue(2, 11, 18, 31)
    breath = cue(11, 26, 33, 46)
    beat1 = cue(19, 26, 28, 34)
    beat2 = cue(28, 34, 36, 42)
    sing = cue(31, 44, 52, 67)
    verse = cue(36, 48, 48, 66)
    fold = cue(51, 62, 71, 86)
    hit = beat("Hit", 0.031, 0.167, 0.226, 0.519)
    sob = beat("Hit", 0.228, 0.489, 0.638, 0.96)
    hum = beat("Victory", 0.029, 0.173, 0.271, 0.498)
    rouse = beat("Victory", 0.223, 0.451, 0.547, 0.768)
    mute = beat("Victory", 0.511, 0.733, 0.804, 0.968)
    fall = beat("Yield", 0.027, 0.526)
    hush = beat("Yield", 0.317, 0.928)
    off = V(
        (
            0.016 * cos(p)
            + 0.047 * walk * cos(p)
            + 0.042 * open_
            - 0.079 * breath
            + 0.023 * beat1
            - 0.035 * beat2
            + 0.093 * sing
            + 0.042 * fold
            - 0.094 * hit
            + 0.061 * sob
            + 0.051 * hum
            - 0.063 * rouse
            + 0.049 * mute
            + 0.109 * fall,
            0.008 * sin(p)
            + 0.035 * open_
            + 0.079 * breath
            - 0.037 * beat2
            - 0.134 * sing
            + 0.062 * fold
            + 0.107 * hit
            - 0.071 * sob
            - 0.042 * hum
            + 0.053 * rouse
            - 0.074 * mute
            + 0.098 * hush,
            -0.031
            - 0.013 * cos(p)
            - 0.071 * walk
            - 0.037 * walk * cos(2 * p)
            - 0.054 * open_
            + 0.014 * breath
            - 0.049 * beat1
            - 0.028 * beat2
            - 0.091 * sing
            - 0.073 * fold
            - 0.076 * hit
            - 0.129 * sob
            - 0.057 * hum
            + 0.017 * rouse
            - 0.104 * mute
            - 0.159 * fall
            - 0.131 * hush,
        )
    )
    key("Root", Q(), off)
    pulse = (
        0.066 * sin(2 * p)
        + 0.179 * walk * cos(p)
        + 0.127 * open_
        - 0.179 * breath
        + 0.101 * beat1
        - 0.076 * beat2
        + 0.237 * sing
        - 0.197 * fold
        - 0.226 * hit
        + 0.163 * sob
        - 0.164 * hum
        + 0.194 * rouse
        - 0.171 * mute
        + 0.201 * hush
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.177 * F * cos(phase) + 0.151 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.219 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Coat.{s}",
            Q(
                X,
                0.034 * sin(phase)
                - 0.143 * walk * cos(phase)
                - 0.057 * breath
                - 0.129 * sing
                - 0.136 * hit
                - 0.184 * sob
                - 0.12 * mute
                - 0.171 * fall,
            )
            @ Q(Y, -s * (0.034 + 0.478 * abs(pulse) + 0.068 * walk + 0.159 * fall)),
            Z
            * (
                0.013
                - 0.939 * off.z
                + 0.044 * walk
                + 0.049 * breath
                + 0.066 * sing
                + 0.091 * hit
                + 0.093 * sob
                + 0.079 * mute
                + 0.116 * fall
            ),
        )
        key(
            f"Stole.{s}",
            Q(Y, 0.467 * pulse)
            @ Q(
                X,
                -0.067
                + 0.069 * sin(phase)
                - 0.126 * walk
                - 0.176 * open_
                - 0.134 * sing
                - 0.191 * hit
                - 0.143 * sob
                - 0.167 * mute
                - 0.297 * hush,
            ),
        )
    key(
        "Tail",
        Q(Z, 0.157 * sin(p) + 1.137 * pulse)
        @ Q(
            X,
            0.078 * cos(p)
            + 0.241 * walk
            + 0.126 * open_
            - 0.133 * breath
            + 0.177 * sing
            + 0.176 * hit
            + 0.277 * sob
            + 0.168 * hum
            - 0.211 * rouse
            + 0.16 * mute
            + 0.397 * fall,
        ),
    )
    bend = Q(
        Z,
        0.059 * sin(p)
        - 0.119 * walk * cos(p)
        + 0.138 * open_
        - 0.223 * breath
        + 0.093 * beat1
        - 0.097 * beat2
        + 0.376 * sing
        - 0.211 * fold
        - 0.299 * hit
        + 0.214 * sob
        + 0.149 * hum
        - 0.223 * rouse
        + 0.237 * mute
        - 0.216 * hush,
    ) @ Q(
        X,
        0.046
        + 0.017 * sin(p)
        + 0.137 * walk
        + 0.119 * open_
        - 0.231 * breath
        + 0.159 * beat1
        + 0.076 * beat2
        + 0.282 * sing
        - 0.104 * fold
        - 0.257 * hit
        + 0.317 * sob
        + 0.167 * hum
        - 0.191 * rouse
        + 0.342 * mute
        + 0.421 * hush,
    )
    key("Chest", bend)
    turn = (
        Q(
            Z,
            0.229
            + 0.122 * sin(p)
            + 0.129 * walk * cos(p)
            + 0.247 * open_
            - 0.517 * breath
            + 0.193 * beat1
            - 0.441 * beat2
            - 0.591 * sing
            + 0.136 * fold
            + 0.447 * hit
            - 0.134 * sob
            + 0.221 * hum
            - 0.446 * rouse
            + 0.237 * mute
            + 0.207 * hush,
        )
        @ Q(
            X,
            -0.253
            + 0.076 * sin(2 * p)
            - 0.086 * walk
            + 0.517 * open_
            - 0.173 * breath
            + 0.261 * beat1
            + 0.083 * beat2
            - 0.041 * sing
            + 0.159 * fold
            + 0.098 * hit
            + 0.24 * sob
            + 0.397 * hum
            - 0.167 * rouse
            + 0.367 * mute
            + 0.297 * hush,
        )
        @ Q(Y, 0.077 + 0.631 * pulse)
    )
    key("Head", turn)
    key(
        "Bill",
        Q(
            X,
            0.114
            + 0.074 * sin(3 * p)
            + 0.092 * walk
            - 0.091 * open_
            + 0.223 * breath
            + 0.142 * beat1
            + 0.177 * beat2
            + 0.456 * sing
            - 0.106 * fold
            + 0.217 * hit
            - 0.074 * sob
            + 0.146 * hum
            + (0.339 + 0.137 * cos(12 * p)) * rouse
            - 0.099 * mute
            - 0.091 * hush,
        ),
    )
    key(
        "Crest",
        Q(Y, 0.429 * pulse)
        @ Q(
            X,
            0.074 * sin(2 * p)
            + 0.119 * walk
            + 0.138 * open_
            - 0.227 * breath
            + 0.171 * beat1
            + 0.286 * sing
            - 0.114 * fold
            - 0.257 * hit
            + 0.246 * sob
            + 0.119 * hum
            - 0.176 * rouse
            + 0.189 * mute
            + 0.186 * hush,
        ),
    )
    spin = bend @ turn
    pivot = off + chest + bend @ (head - chest)
    key(
        "Verse",
        Q(Y, 0.129 * sin(p) + 0.469 * pulse + 2.553 * verse),
        (spin.inverted() @ (V((0, -2.064, 1.39)) - pivot) - (song - head)) * verse,
    )
    for s, (a, k, h) in arms.items():
        if s < 0:
            target = h + V(
                (
                    0.027 * cos(p)
                    + 0.184 * walk
                    + 0.147 * open_
                    + 0.111 * breath
                    + 0.173 * beat1
                    + 0.104 * beat2
                    + 0.283 * sing
                    + 0.127 * fold
                    + 0.158 * hit
                    + 0.168 * sob
                    + 0.219 * hum
                    + 0.038 * rouse
                    + 0.246 * mute
                    + 0.294 * fall,
                    0.141 * walk * cos(p)
                    - 0.129 * open_
                    + 0.087 * breath
                    - 0.166 * beat1
                    - 0.107 * beat2
                    - 0.217 * sing
                    + 0.073 * fold
                    + 0.163 * hit
                    - 0.138 * sob
                    - 0.147 * hum
                    + 0.074 * rouse
                    - 0.174 * mute
                    + 0.127 * fall,
                    0.037 * sin(p)
                    - 0.285 * walk
                    - 0.101 * open_
                    + 0.234 * breath
                    - 0.161 * beat1
                    - 0.138 * beat2
                    - 0.213 * sing
                    + 0.114 * fold
                    + 0.096 * hit
                    - 0.327 * sob
                    - 0.171 * hum
                    + 0.187 * rouse
                    - 0.29 * mute
                    - 0.436 * fall,
                )
            )
            q = Q(
                Z,
                0.093 * sin(p)
                + 0.144 * walk
                + 0.379 * open_
                - 0.193 * breath
                + 0.491 * beat1
                + 0.153 * beat2
                + 0.988 * sing
                - 0.203 * fold
                - 0.291 * hit
                + 0.279 * sob
                + 0.569 * hum
                - 0.291 * rouse
                + 0.763 * mute
                - 0.114 * hush,
            ) @ Q(
                Y,
                0.146 * cos(p)
                - 0.543 * walk
                - 0.124 * open_
                + 0.616 * breath
                - 0.466 * beat1
                - 0.237 * beat2
                - 0.713 * sing
                + 0.421 * fold
                + 0.349 * hit
                - 0.798 * sob
                - 0.269 * hum
                + 0.751 * rouse
                - 0.731 * mute
                - 1.07 * fall,
            )
            for j in range(4):
                key(
                    f"Primary.{j}",
                    Q(
                        Y,
                        0.076 * sin(2 * p + j)
                        + (0.5 * j - 0.759)
                        * (
                            0.257 * walk
                            + 0.247 * open_
                            - 0.169 * breath
                            + 0.224 * beat1
                            + 0.119 * beat2
                            - 0.188 * sing
                            + 0.297 * fold
                            + 0.281 * hit
                            + 0.336 * sob
                            + 0.121 * hum
                            - 0.196 * rouse
                            + 0.311 * mute
                            + 0.419 * fall
                        ),
                    )
                    @ Q(
                        Z, 0.093 * sin(2 * p + j * 0.784) + 0.13 * walk + 0.627 * pulse
                    ),
                )
        else:
            target = h + V(
                (
                    0.016 * sin(p)
                    + 0.027 * walk
                    - 0.066 * open_
                    + 0.063 * breath
                    - 0.057 * beat1
                    + 0.073 * sing
                    - 0.094 * fold
                    + 0.083 * hit
                    - 0.087 * sob
                    - 0.073 * hum
                    + 0.089 * rouse
                    - 0.097 * mute
                    + 0.033 * fall,
                    0.017 * cos(p)
                    - 0.043 * walk * cos(p)
                    - 0.037 * open_
                    + 0.079 * breath
                    - 0.041 * beat2
                    + 0.079 * sing
                    + 0.017 * fold
                    + 0.087 * hit
                    - 0.057 * sob
                    - 0.063 * hum
                    + 0.047 * rouse
                    - 0.073 * mute
                    + 0.069 * fall,
                    0.019 * sin(p)
                    + 0.047 * walk
                    + 0.106 * open_
                    + 0.057 * breath
                    + 0.061 * beat1
                    - 0.016 * beat2
                    - 0.061 * sing
                    + 0.101 * fold
                    + 0.127 * hit
                    - 0.047 * sob
                    + 0.137 * hum
                    + 0.03 * rouse
                    - 0.039 * mute
                    - 0.053 * fall,
                )
            )
            q = (
                Q(
                    Z,
                    0.047 * sin(p)
                    + 0.136 * open_
                    - 0.037 * breath
                    - 0.149 * sing
                    + 0.154 * fold
                    + 0.198 * hit
                    + 0.081 * hum
                    - 0.167 * rouse
                    + 0.173 * mute
                    - 0.127 * hush,
                )
                @ Q(
                    X,
                    0.064
                    + 0.076 * cos(p)
                    - 0.118 * walk
                    + 0.179 * open_
                    - 0.153 * breath
                    + 0.173 * sing
                    - 0.098 * fold
                    - 0.204 * hit
                    + 0.142 * sob
                    + 0.091 * hum
                    - 0.157 * rouse
                    + 0.173 * mute
                    + 0.297 * hush,
                )
                @ Q(Y, 0.364 * pulse)
            )
            key(
                "Leaf",
                Q(
                    -up,
                    -0.057
                    - 0.033 * sin(2 * p)
                    - 0.117 * walk
                    - 0.616 * open_
                    - 0.196 * breath
                    - 0.921 * beat1
                    - 0.226 * beat2
                    - 0.527 * sing
                    - 0.193 * fold
                    - 0.716 * hit
                    - 0.203 * sob
                    - 0.43 * hum
                    - 0.689 * rouse
                    - 0.093 * mute
                    - 0.297 * hush,
                ),
            )
            knots = chain(
                chest + bend @ (fasten - chest), target + q @ (hinge - h), 0.39 * pulse
            )
            for j in range(N):
                key(
                    f"Link.{j}",
                    (base[j + 1] - base[j]).rotation_difference(
                        knots[j + 1] - knots[j]
                    ),
                    knots[j] - base[j],
                )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.512 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)
        key(
            f"Sleeve.{s}",
            top.inverted()
            @ Q(X, 0.117 + 0.073 * walk + 0.331 * pulse)
            @ Q(
                Y,
                -s
                * (
                    0.087
                    + 0.183 * walk
                    + 0.119 * breath
                    + 0.164 * sing
                    + 0.181 * hit
                    + 0.159 * rouse
                    + 0.171 * fall
                ),
            ),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
