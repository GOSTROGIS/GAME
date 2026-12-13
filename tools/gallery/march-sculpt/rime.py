"""Alda Rime, Bell Wardens. Blender 4.3 -- original.glb model.glb."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "5e04098a3f909d19a820c5d4af95e71c857797fdc420ad66c9a7ea46ba2c8e2b"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
assert old.data.bones["upper_arm.R"] and old.data.bones["hand.L"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Alda Rime"
joints = rig.data.edit_bones
joints.remove(joints[0])
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(478)
rand = rng.uniform


def hinge(n, p, parent="Body", axis=Z):
    global joint
    joint = n
    j = joints.new(n)
    j.head = p
    j.tail = p + 0.051 * axis
    if parent:
        j.parent = joints[parent]


def bind(n):
    global joint
    joint = n


def shade(c, k):
    return tuple(t * k for t in c)


def mix(c, d, k):
    return tuple(t * (1 - k) + s * k for t, s in zip(c, d))


def shell(n, m, fn, c, surf=0, flip=False, noise=0.1):
    start = len(points)
    for i in range(m + 1):
        for j in range(n + 1):
            u, v = i / m, j / n
            p = fn(u, v)
            tint = c(u, v) if callable(c) else c
            colors.append((*shade(tint, rand(1 - noise, 1 + noise)), 1))
            points.append(p)
            if i < m and j < n:
                a = len(points) - 1
                f = (a, a + 1, a + n + 2, a + n + 1)
                faces.append(f[::-1] if flip else f)
                surfaces.append(surf)
    weights.setdefault(joint, []).extend(range(start, len(points)))


def oval(p, x, y, z, c, surf=0, n=16, m=10):
    shell(
        n,
        m,
        lambda u, v: p
        - z * cos(pi * u)
        + (cos(tau * v) * x + sin(tau * v) * y) * sin(pi * u),
        c,
        surf,
        x.cross(y).dot(z) < 0,
    )


def bead(p, r, c, surf=0, n=10):
    oval(p, r * X, r * Y, r * Z, c, surf, n, n // 2 + 1)


def pipe(fn, r, c, surf=1, m=9, n=8):
    frames = []
    for i in range(m + 1):
        u = i / m
        d = (fn(u + 0.0001) - fn(u - 0.0001)).normalized()
        if i == 0:
            a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        a = b.cross(d)
        frames.append((a, b))

    def sample(u, v):
        a, b = frames[round(m * u)]
        return fn(u) + (r(u) if callable(r) else r) * (
            a * cos(tau * v) + b * sin(tau * v)
        )

    shell(n, m, sample, c, surf)


def rod(a, b, r, c, surf=1, m=5, n=9):
    pipe(lambda u: a + (b - a) * u, r, c, surf, m, n)


def ring(p, a, b, r, c, m=30, n=8):
    pipe(lambda u: p + a * cos(tau * u) + b * sin(tau * u), r, c, 3, m, n)


def spline(rows, u):
    u = u * (len(rows) - 1)
    i = min(len(rows) - 2, max(0, int(u)))
    a, b, c, d = [rows[max(0, min(j, len(rows) - 1))] for j in range(i - 1, i + 3)]
    t = u - i
    return b + 0.5 * t * (
        c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))
    )


def line(ps, r, c, surf=1, m=11, n=6):
    pipe(
        lambda t: spline(ps, t),
        lambda t: r * (0.021 + 0.979 * sin(t * pi) ** 0.573),
        c,
        surf,
        m,
        n,
    )


def fade(x, a, b):
    u = min(1, max(0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def row(p, w, h):
    return (*p, w, h)


def vary(c, spread=0.22):
    return shade(c, rand(1 - spread, 1 + spread))


def loft(rows, col, surf=1, n=36, m=19, wrinkle=0.0):
    def fn(u, v):
        x, y, z, w, d = [spline(r, u) for r in zip(*rows)]
        a = tau * v
        r = wrinkle * (
            sin(a * 13 + u * 2)
            + 0.4 * cos(a * 23 - u * 8)
            + 0.319 * sin(a * 7 + u * 11)
        )
        return V((x + (w + r) * sin(a), y - (d + r) * cos(a), z))

    shell(n, m, fn, col, surf, rows[0][2] > rows[-1][2], 0.196)
    return fn


black = (0.002, 0.001, 0.001)
soot = (0.014, 0.009, 0.006)
burn = (0.076, 0.039, 0.017)
brown = (0.13, 0.087, 0.043)
coal = (0.033, 0.027, 0.021)
bone = (0.443, 0.323, 0.187)
stone = (0.658, 0.512, 0.341)
wax = (0.786, 0.689, 0.557)
ivory = (0.931, 0.834, 0.673)
silver = (0.692, 0.664, 0.598)
gilt = (0.612, 0.356, 0.119)
brass = (0.312, 0.179, 0.067)
gold = (0.862, 0.596, 0.252)
glow = (1, 0.712, 0.266)


def chased(u, v):
    return mix(
        brass, gold, 0.56 + 0.213 * sin(v * 7 + u * 12) + 0.139 * cos(32 * v - 6 * u)
    )


def porcelain(u, v):
    return shade(wax, 0.896 + 0.073 * sin(v * 12 + u * 4) + 0.054 * cos(41 * v))


def lining(u, v):
    return shade(coal, 0.811 + 0.394 * sin(7 * v + u))


def leaf(p, d, width, n, c=gold):
    x = d.cross(n).normalized()

    def bud(u, v):
        size = (0.005 + sin(pi * u) ** 0.853) * width
        return p + d * u + size * (x * cos(tau * v) + n * (0.39 * sin(tau * v) + 0.21))

    shell(5, 6, bud, c, 3, x.cross(n).dot(d) < 0)


def lozenge(p, x, y, z, c):
    def cut(u, v):
        a = tau * v
        return p + (1 - abs(2 * u - 1)) * (x * cos(a) + y * sin(a)) + z * (2 * u - 1)

    shell(4, 2, cut, c, 3, x.cross(y).dot(z) < 0)


def medallion(p, d, r, c=gold):
    n = d.normalized()
    x = n.orthogonal().normalized()
    y = n.cross(x)
    oval(p, x * r, y * r, n * (0.19 * r), brass, 3, 12, 5)
    ring(p + 0.12 * r * n, x * 0.79 * r, y * 0.79 * r, 0.088 * r, c, 12, 4)
    bead(p + 0.161 * r * n, 0.29 * r, c, 3, 6)


root = V((0, 0.012, 1.101))
spine = V((0, -0.011, 1.298))
head = V((0, -0.059, 2.009))
hinge("Body", root, None)
hinge("Spine", spine)
hinge("Head", head, "Spine")
dark = (0.009, 0.006, 0.004)
skin = (0.214, 0.122, 0.081)
flesh = (0.183, 0.082, 0.051)
hair = (0.013, 0.009, 0.007)
lock = (0.046, 0.032, 0.022)
steel = (0.226, 0.204, 0.166)
linen = (0.19, 0.139, 0.092)
coat = (0.032, 0.028, 0.025)
collar = (0.022, 0.019, 0.017)
leather = (0.049, 0.031, 0.022)
calf = (0.103, 0.047, 0.024)
brass = (0.224, 0.127, 0.058)
gilt = (0.401, 0.247, 0.116)


def trim(fn, r=0.0039, c=gilt, m=28):
    pipe(fn, r, c, 3, m, 5)


def strand(ps, r, c=hair, m=14, n=5):
    pipe(
        lambda u: spline(ps, u),
        lambda u: r * (0.016 + sin(pi * (0.16 + 0.84 * u)) ** 0.741),
        c,
        0,
        m,
        n,
    )


def grain(u, v):
    return shade(
        coat,
        0.922
        + 0.206 * sin(42 * v - 3 * u)
        + 0.15 * sin(107 * v + 2 * u)
        + 0.119 * cos(51 * u - v * 7),
    )


def hide(u, v):
    return shade(
        leather, 0.846 + 0.153 * sin(51 * v - 4 * u) + 0.149 * cos(32 * u - v * 7)
    )


def studs(fn, n=8, r=0.004, c=brass):
    for i in range(n):
        bead(fn((i + 0.5) / n), r, c, 3, 6)


def stitches(fn, n=16, r=0.0017, c=linen):
    for j in range(n):
        rod(fn((j + 0.163) / n), fn((j + 0.783) / n), r, c, 0, 1, 4)


# Alda's near temple is the best source for her complexion. Sample that side
# in portrait units, reconstructing the far cheek and both ears by hand.
import numpy as np

painting = (
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/bell-wardens/alda-rime-v1.png"
)
assert (
    hashlib.sha256(painting.read_bytes()).hexdigest()
    == "14e2f2b11e71014edb1dcacaaa4a5da72cbb15fb690a896059671dd04758ad90"
)
photo = bpy.data.images.load(str(painting))
pixels = np.empty(len(photo.pixels), dtype=np.float32)
photo.pixels.foreach_get(pixels)
pixels = pixels.reshape(photo.size[1], photo.size[0], 4)[::-1, :, :3]


def pigment(x, z):
    # The painting turns the head 36 degrees toward the left shoulder.
    xp = 385 + (439 - 0.813 * abs(x) - 0.0011 * x * x - 0.054 * z) / 3
    yp = 46 + (353 - z + 0.017 * abs(x)) / 3
    i, j = int(xp), int(yp)
    return tuple(
        (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
        + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i)) * (yp - j)
    )


mm = 0.000499


def pt(x, y, z):
    return head + mm * V((x, y, z))


skin = (0.266, 0.157, 0.111)
profiles = [
    (-254, 0.5, -163, 0.5),
    (-244, 54, -144, 67),
    (-223, 103, -99, 111),
    (-194, 136, -59, 139),
    (-159, 153, -39, 164),
    (-117, 166, -19, 188),
    (-73, 178, -4, 197),
    (-43, 188, 1, 204),
    (0, 181, 11, 209),
    (49, 179, 14, 211),
    (119, 167, 21, 209),
    (174, 159, 21, 194),
    (218, 122, 24, 161),
    (254, 53, 24, 89),
    (261, 1, 24, 1),
]


def section(z):
    for i in range(len(profiles) - 1):
        if z <= profiles[i + 1][0]:
            u = (z - profiles[i][0]) / (profiles[i + 1][0] - profiles[i][0])
            return [
                spline(values, (i + u) / (len(profiles) - 1))
                for values in zip(*profiles)
            ][1:]
    return profiles[-1][1:]


def g(x, z, w, h):
    return exp(-((x / w) ** 2 + (z / h) ** 2))


def feature(x, z):
    x = abs(x)
    f = -16 * g(x - 104, z + 58, 56, 47) + 11 * g(x - 132, z + 129, 39, 46)
    f += 21 * g(x - 79, z - 3, 51, 31) - 17 * g(x - 66, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        17 * g(x, z - 16, 22, 69)
        + 36 * g(x, z + 38, 26, 47)
        + 35 * g(x, z + 73, 33, 27)
    )
    f -= 21 * g(x - 29, z + 79, 16, 19) + 19 * g(x, z + 91, 18, 14)
    f += 7 * g(x - (39 - (z + 87) * 0.63), z + 126, 6, 52)
    f -= 17 * g(x, z + 151, 69, 31) + 4 * g(x - 12, z + 118, 6, 16)
    f -= 8 * g(x, z + 221, 63, 18)
    for k in range(3):
        f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


def skinpoint(u, v):
    z = -254 + 515 * u
    w, y, d = section(z)
    a = tau * v
    x = w * sin(a)
    k = cos(a)
    return pt(
        x, y - d * k * abs(k) ** (-0.214) + feature(x, z) * fade(k, 0.183, 0.762), z
    )


def complexion(u, v):
    x, y, z = (skinpoint(u, v) - head) / mm
    exposed = (
        fade(cos(tau * v), 0.201, 0.586)
        * fade(z, -251, -217)
        * fade(z, 189, 134)
        * fade(abs(x), 179, 129)
    )
    return mix(
        shade(skin, 0.731 + 0.079 * cos(9 * v + u * 3)),
        shade(pigment(x, z), 0.798),
        exposed,
    )


bind("Head")
first = len(points)
shell(167, 132, skinpoint, complexion, 0, False, 0.051)
for s in (-1, 1):

    def aperture(u, v):
        x = 32 + 89 * u
        z = 8 * u - 6 + sin(pi * u) * (-9 + 24 * v)
        return facepos(
            s * x, z, 1.753 + 11 * sin(pi * u) * (0.811 + 0.247 * sin(v * pi))
        )

    def gaze(u, v):
        x, y, z = (aperture(u, v) - head) / mm
        d = ((abs(x) - 76 - s * 6) ** 2 + (z - 7) ** 2) ** 0.5
        if d < 7:
            return black
        if d < 14:
            return (0.079, 0.038, 0.016)
        if d < 15.9:
            return dark
        return mix((0.291, 0.209, 0.167), flesh, abs(2 * u - 1))

    shell(16, 43, aperture, gaze, 0, s > 0)
    for k in (0, 1):

        def cover(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            q = facepos(x, z + (19 if k else -16) * sin(pi * u), -0.523)
            return p.lerp(q, v) - mm * Y * (4.1 * sin(pi * v) * sin(pi * u))

        def tone(u, v):
            x, y, z = (cover(u, v) - head) / mm
            return mix(flesh, pigment(x, z), 0.463 + 0.496 * v)

        shell(8, 24, cover, tone, 0, (s > 0) == bool(k))
        trim(
            lambda t: aperture(t, k) - Y * 0.0007,
            0.00136 if k else 0.00067,
            dark if k else flesh,
            27,
        )
    bead(aperture(0.473 + 0.057 * s, 0.828) - Y * 0.0008, 0.0013, stone, 2, 8)
    for j in range(19):
        x = 18 + j * 5.1
        z = 28 + 18 * sin(j * pi / 18)
        strand(
            [
                facepos(s * x, z, 1),
                facepos(s * (x + 8), z + 5, 3.7),
                facepos(s * (x + 19), z + 7, 1),
            ],
            rand(0.0013, 0.0027),
            vary(hair),
            6,
            5,
        )
    for j in range(2):
        line(
            [
                facepos(s * x, z - j * 9, 1.016)
                for x, z in [(37, -11), (60, -27), (95, -28), (125, -13)]
            ],
            0.00063,
            mix(skin, flesh, 0.312),
        )
    line(
        [facepos(s * x, z, 1.67) for x, z in [(14, 37), (17, 56), (15, 81)]],
        0.00091,
        flesh,
    )
    p = facepos(s * 26, -89, 1)
    oval(p, X * 0.0064, Z * 0.0026, Y * 0.0019, dark, 0, 12, 5)
    ear = pt(s * 184, -8, -51)
    oval(ear, X * 0.021, Y * 0.017, Z * 0.036, skin)
    ring(ear + s * 0.013 * X, Y * 0.014 - Z * 0.005, Z * 0.029, 0.0057, skin, 21, 6)
    oval(ear + s * 0.017 * X, Y * 0.011, X * 0.005, Z * 0.021, flesh, 0, 11, 6)
    line(
        [
            ear + s * 0.022 * X + V((0, y, z))
            for y, z in [
                (-0.003, -0.022),
                (-0.007, -0.002),
                (-0.004, 0.014),
                (0.004, 0.014),
                (0.005, -0.003),
            ]
        ],
        0.0032,
        skin,
    )
    medallion(ear + s * 0.016 * X - Z * 0.029, s * X, 0.0054, brass)


def mouth(u, v, k):
    x = 131 * u - 65
    z = (
        -154
        - 10 * abs(2 * u - 1)
        + sin(pi * u) * ((15 if k else -21) * v + 2.46 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))


for k in (0, 1):

    def tone(u, v):
        x, y, z = (mouth(u, v, k) - head) / mm
        return mix((0.134, 0.047, 0.033), pigment(x, z), 0.36 + 0.57 * v)

    shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)


# Swept silver temples are collected into two smaller braids on the sides,
# then into one loose plait over the right shoulder.
def cap(u, v):
    a = tau * v
    theta = (1.786 - 1.004 * cos(a) + 0.061 * cos(3 * a)) * u
    return pt(
        215 * sin(theta) * sin(a), 24 - 258 * sin(theta) * cos(a), 311 * cos(theta)
    )


shell(
    62, 24, cap, lambda u, v: shade(hair, 0.916 + 0.217 * sin(76 * v + 4 * u)), 0, True
)
ash = (0.171, 0.161, 0.156)
for s in (-1, 1):
    for j in range(31):
        v = s * (0.001 + 0.458 * j / 30)
        path = [cap(1.053, v).lerp(head, 0.192)]
        for i in range(12):
            f = i / 11
            theta = (
                (1.796 - 0.976 * cos(v * tau) + 0.055 * cos(v * tau * 3)) * (1 - f)
                + f * 2.613
                - sin(pi * f) * 1.21
            )
            a = v * tau + (s * 3.09 - v * tau) * f
            path.append(
                pt(
                    215 * sin(theta) * sin(a),
                    19 - 258 * sin(theta) * cos(a),
                    314 * cos(theta),
                )
            )
        path.append(pt(s * 32, 116, -157))
        strand(path, 0.0087 if j % 2 else 0.0064, vary(hair), 23, 6)
        for i in range(3):
            tint = ash if (j < 6 and i != 1) or j % 9 == 4 and i == 0 else lock
            strand(
                [
                    p.lerp(head, -rand(0.036, 0.103))
                    + V((rand(-0.003, 0.003), rand(-0.003, 0.003), rand(-0.002, 0.002)))
                    for p in path
                ],
                rand(0.00074, 0.00149),
                vary(tint, 0.547),
                18,
                4,
            )
    for j in range(3):

        def smallbraid(u):
            a = pi * 9 * u + tau * j / 3
            return spline(
                [
                    pt(s * x, y, z)
                    for x, y, z in [
                        (97, -151, 204),
                        (178, -68, 168),
                        (217, 23, 91),
                        (207, 124, -6),
                        (132, 164, -112),
                        (44, 139, -157),
                    ]
                ],
                u,
            ) + 0.009 * (X * sin(a) + Z * cos(2 * a))

        pipe(smallbraid, 0.0097, vary(hair), 0, 42, 7)
        trim(
            lambda u: smallbraid(u) + s * 0.008 * X, 0.0015, ash if j == 1 else lock, 43
        )
    for j in range(12):
        ps = [
            pt(s * x, y, z)
            + V((rand(-0.007, 0.007), rand(-0.008, 0.008), rand(-0.011, 0.011)))
            for x, y, z in [
                (123, -128, 193),
                (176, -127, 93),
                (186, -79, 37),
                (206, 14, -113),
                (176, -4, -172),
                (188, 13, -239),
            ]
        ]
        strand(ps, rand(0.0005, 0.0014), vary(lock), 18, 4)
    for i in range(16):
        t = i / 15
        path = [
            pt(s * x, y, z)
            + V((rand(-0.005, 0.005), rand(-0.004, 0.004), rand(-0.005, 0.005)))
            for x, y, z in [
                (7, -142, 149),
                (36 + 44 * t, -167, 213 - 53 * t),
                (37 + 102 * t, -89, 288 - 57 * t),
                (42 + 121 * t, 6, 306 - 96 * t),
                (34 + 148 * t, 106, 286 - 148 * t),
                (21 + 126 * t, 228, 203 - 92 * t),
                (17 + 36 * t, 264, 88 - 39 * t),
                (37 + 42 * t, 249, -27),
                (27 + 37 * t, 149, -136),
            ]
        ]
        strand(path, rand(0.0051, 0.0099), vary(hair, 0.462), 19, 6)
        for j in range(2):
            strand(
                [p.lerp(head, -rand(0.023, 0.083)) for p in path],
                rand(0.00083, 0.00191),
                vary(ash if (i < 5 or j == 1 and i % 5 == 0) else lock, 0.571),
                19,
                4,
            )
    for i in range(9):
        path = [
            pt(x * s, y, z)
            + V((rand(-0.007, 0.007), rand(-0.009, 0.009), rand(-0.007, 0.007)))
            for x, y, z in [
                (8, -131, 183),
                (16, -113, 276),
                (41, -4, 314),
                (54, 153, 266),
                (88, 216, 173),
                (86, 251, 21),
                (59, 209, -117),
            ]
        ]
        strand(path, rand(0.0041, 0.0096), vary(hair), 18, 6)
        strand(
            [p.lerp(head, -rand(0.031, 0.062)) for p in path],
            rand(0.00068, 0.00171),
            vary(ash if i < 3 else lock),
            19,
            4,
        )
turn = Q(Z, 0.526) @ Q(Y, -0.039)
for j in range(first, len(points)):
    points[j] = head + turn @ (points[j] - head)
hinge("Braid", pt(-82, 63, -158), "Spine")
for j in range(3):

    def braid(u):
        a = tau * j / 3 + u * 13 * pi
        width = 0.019 * (1 - 0.651 * u)
        return spline(
            [
                head + V((-0.067, 0.041, -0.042)),
                V((-0.114, -0.013, 1.829)),
                V((-0.131, -0.104, 1.804)),
                V((-0.16, -0.14, 1.756)),
                V((-0.159, -0.166, 1.666)),
                V((-0.176, -0.174, 1.557)),
            ],
            u,
        ) + width * (X * sin(a) + Y * cos(2 * a))

    pipe(braid, lambda u: 0.018 * (1 - 0.759 * u), vary(hair), 0, 84, 7)
    trim(lambda t: braid(t) - 0.014 * (1 - 0.759 * t) * Y, 0.0016, lock, 76)
ring(V((-0.171, -0.171, 1.583)), X * 0.017, Y * 0.017, 0.0037, brass, 14, 6)
# Riveted black steel and saddle-red cloth underneath.
bind("Spine")
iron = (0.061, 0.058, 0.061)
russet = (0.086, 0.024, 0.016)


def damask(u, v):
    return shade(
        russet, 0.786 + 0.26 * sin(v * 29 - u * 6) + 0.151 * cos(74 * v + u * 3)
    )


def blued(u, v):
    return shade(
        iron, 0.947 + 0.177 * sin(v * 21 + u * 3) + 0.136 * cos(62 * v + u * 14)
    )


neck = loft(
    [
        (0, 0.004, 1.739, 0.113, 0.087),
        (0, -0.027, 1.812, 0.081, 0.087),
        (0, -0.036, 1.884, 0.071, 0.078),
        (0, -0.047, 1.948, 0.08, 0.076),
    ],
    lambda u, v: shade(skin, 0.772 + 0.08 * sin(18 * v)),
    0,
    29,
    15,
)
for s in (-1, 1):
    line(
        [
            neck(u, s * v)
            for u, v in [(0.11, 0.056), (0.339, 0.117), (0.69, 0.169), (0.911, 0.194)]
        ],
        0.0077,
        shade(skin, 0.903),
    )

    def collarpiece(u, v):
        a = s * (0.039 + v * 3.21)
        w = 0.105 + 0.012 * cos(tau * u) + 0.007 * sin(13 * a + u * 4)
        return V(
            (
                w * sin(a),
                -0.014 - (w + 0.009) * cos(a),
                1.72 + 0.157 * u - 0.056 * max(0, cos(a)) ** 3,
            )
        )

    shell(28, 11, collarpiece, grain, 0, s < 0)
    trim(lambda t: collarpiece(1, t), 0.0044, leather)
    stitches(lambda t: collarpiece(0.939, t), 26)
    trim(lambda t: collarpiece(t, 0), 0.003, brown, 15)
    medallion(collarpiece(0.61, 0.039), -Y, 0.014)
loft(
    [
        (0, 0.008, 1.122, 0.194, 0.147),
        (0, 0.002, 1.372, 0.179, 0.141),
        (0, 0.001, 1.611, 0.203, 0.134),
        (0, -0.015, 1.758, 0.183, 0.129),
        (0, -0.021, 1.793, 0.122, 0.112),
    ],
    grain,
    0,
    38,
    21,
    0.006,
)
armor_rows = [
    (0.186, 0.161, 1.304),
    (0.177, 0.148, 1.413),
    (0.211, 0.159, 1.509),
    (0.244, 0.186, 1.62),
    (0.234, 0.158, 1.714),
    (0.192, 0.143, 1.762),
    (0.106, 0.117, 1.792),
]


def plate(u, v):
    a = tau * v
    w, d, z = [spline(vals, u) for vals in zip(*armor_rows)]
    x = w * sin(a)
    y = -(d + 0.006 * abs(cos(6 * a)) ** 6) * cos(a) - 0.026 * g(
        abs(x) - 0.092, z - 1.598, 0.079, 0.084
    ) * fade(cos(a), 0, 0.5)
    return V((x, y, z))


def touch(x, z):
    # Invert the shell at a measured contact point on the breastplate.
    from math import asin

    lower, upper = 0.0, 1.0
    for i in range(16):
        u = (lower + upper) / 2
        if plate(u, 0).z < z:
            lower = u
        else:
            upper = u
    return plate(u, asin(x / plate(u, 0.25).x) / tau)


shell(64, 27, plate, blued, 3, False, 0.314)
for k in (0.036, 0.214, 0.697, 0.981):
    trim(lambda v: plate(k, v), 0.0046, steel if k == 0.981 else collar, 48)
    studs(lambda v: plate(k, v) - Y * 0.001, 26, 0.0044, brass)
for s in (-1, 1):
    for k in (0, 1):
        v = s * (0.071 + k * 0.293)

        def belt(u, t):
            p = plate(
                0.073 + 0.871 * u, v + s * 0.017 * (2 * t - 1) + s * 0.023 * sin(5 * u)
            )
            return p.lerp(V((0, 0, p.z)), -0.033)

        shell(5, 21, belt, hide, 1, s < 0)
        for edge in (0, 1):
            trim(lambda t: belt(t, edge), 0.0023, brass, 22)
        studs(lambda t: belt(t, 0.5), 9, 0.006, gilt)
    for j in range(3):
        p = plate(0.117 + 0.179 * j, s * 0.151)
        medallion(p, p.lerp(V((0, 0, p.z)), -1) - p, 0.02, brass)
trim(lambda t: plate(t, 0.5), 0.0077, steel, 29)
for j in range(9):
    p = plate(0.094 + j * 0.099, 0.5)
    lozenge(p + 0.008 * Y, X * 0.016, Y * 0.009, Z * 0.021, brass)
bind("Body")
oval(root, 0.221 * X, 0.152 * Y, 0.163 * Z, grain, 0, 22, 13)
loft(
    [
        (0, 0, 1.072, 0.223, 0.156),
        (0, 0, 1.222, 0.209, 0.154),
        (0, 0, 1.356, 0.183, 0.141),
    ],
    damask,
    0,
    37,
    12,
    0.006,
)
for j in range(3):

    def harness(u, v):
        a = tau * v
        w = 0.189 + 0.017 * j + 0.003 * sin(a * 14)
        return V(
            (
                w * sin(a),
                -0.796 * w * cos(a),
                1.317 - 0.053 * j + 0.046 * u + 0.019 * cos(a + j),
            )
        )

    shell(43, 6, harness, hide, 1)
    for k in (0.044, 0.97):
        trim(lambda v: harness(k, v), 0.0035, brown, 42)
    studs(lambda v: harness(0.476, v), 19, 0.0051, brass)
    p = harness(0.508, -0.023 * j) - 0.006 * Y
    ring(p, 0.026 * X, 0.018 * Z, 0.0049, gilt, 12, 5)
    rod(p - 0.024 * X, p + 0.011 * X - 0.012 * Y, 0.0039, brass, 3, 2, 6)
for s in (-1, 1):
    hinge("Skirt." + str(s), V((s * 0.141, 0.063, 1.205)))

    def skirt(u, v):
        a = s * (0.091 + v * 3.106 + 0.176 * u * (1 - v))
        w = (
            0.221
            + u * 0.129
            + 0.009 * sin(14 * a + u * 4)
            + 0.011 * sin(21 * a - 7 * u)
        )
        z = 1.223 - u * (
            0.771
            + 0.063 * cos(8 * v)
            + 0.073 * s * sin(4 * v)
            + 0.029 * sin(31 * v)
            + 0.021 * sin(111 * v) * u**4
        )
        return V((w * sin(a), 0.118 * u - 0.811 * w * cos(a), z))

    shell(61, 21, skirt, damask, 0, s > 0, 0.46)
    shell(36, 12, lambda u, v: skirt(u, v).lerp(root, 0.021), grain, 0, s < 0)
    for k in (0.011, 0.066, 0.561, 0.901, 0.991):
        trim(lambda t: skirt(t, k), 0.004, leather)
    stitches(lambda t: skirt(t, 0.041), 32, 0.0024, brown)
    for j in range(21):
        p = skirt(0.969, (j + 0.5) / 21)
        line(
            [p, p - Z * 0.033, p - Z * rand(0.047, 0.082) + s * 0.009 * X],
            0.0036,
            russet,
            0,
            6,
            4,
        )
# Buckled calf-high boots, rolled soles and pleats below the open tails.
legs = {}
for s in (-1, 1):
    h = str(s)
    hip = V((s * 0.121, 0.003, 1.122))
    knee = V((s * 0.158, s * 0.045 - 0.044, 0.596))
    ankle = V((s * 0.197, s * 0.052, 0.129))
    legs[s] = hip, knee, ankle
    hinge("Thigh." + h, hip)
    breeches = loft(
        [
            row(hip, 0.111, 0.116),
            row(hip.lerp(knee, 0.28), 0.107, 0.108),
            row(hip.lerp(knee, 0.748), 0.081, 0.091),
            row(knee - Z * 0.044, 0.073, 0.084),
        ],
        grain,
        0,
        27,
        13,
        0.0041,
    )
    oval(knee, X * 0.078, Y * 0.088, Z * 0.082, coat)
    hinge("Shin." + h, knee, "Thigh." + h)

    def boot(u, v):
        a = tau * v
        w = spline([0.079, 0.092, 0.086, 0.069, 0.056, 0.053, 0.058], u)
        w += 0.0056 * cos(38 * u + 2 * sin(a * 3 - 3 * u)) + 0.002 * sin(63 * u + 9 * a)
        return knee.lerp(ankle, u) + (X * sin(a) - 1.16 * Y * cos(a)) * w

    shell(26, 33, boot, hide, 1, True, 0.32)
    for j in (0, 0.084, 0.932, 1):
        trim(lambda t: boot(j, t), 0.0052, leather, 27)
    for a in (0.083, -0.083, 0.5):
        trim(lambda t: boot(t, a), 0.0035, collar, 23)
    for j in range(8):
        f = 0.187 + 0.087 * j
        for k in (-1, 1):
            a, b = boot(f, 0.044 * k), boot(f + 0.069, -0.044 * k)
            line([a, a.lerp(b, 0.5) - 0.009 * Y, b], 0.0029, leather, 0, 4, 5)
            bead(a, 0.0046, brass, 3, 5)
    hinge("Foot." + h, ankle, "Shin." + h)
    rot = Q(Z, 0.126 * s - 0.063)
    side = rot @ X
    toe = rot @ (-Y)
    foot = ankle - 0.129 * Z

    def shoe(u, v):
        a = tau * v
        z, w, d, f = [
            spline(vals, u)
            for vals in zip(
                (0, 0.066, 0.148, 0.077),
                (0.026, 0.072, 0.155, 0.077),
                (0.036, 0.069, 0.155, 0.077),
                (0.062, 0.064, 0.144, 0.076),
                (0.079, 0.061, 0.129, 0.068),
                (0.121, 0.057, 0.084, 0.01),
                (0.163, 0.053, 0.062, 0),
                (0.196, 0.046, 0.055, 0),
            )
        ]
        return (
            foot
            + side * (w * sin(a) * (1 + 0.121 * sin(2 * a)))
            + toe * (f + d * cos(a))
            + Z * z
        )

    shell(27, 21, shoe, lambda u, v: dark if u < 0.183 else hide(u, v), 1)
    shell(27, 1, lambda u, v: foot.lerp(shoe(0, v), u), dark, 0)
    for u in (0.127, 0.216, 0.82):
        trim(lambda v: shoe(u, v), 0.0045, leather, 29)
    stitches(lambda t: shoe(0.198, t), 41, 0.0014, brown)
    for k in (-1, 1):
        line(
            [
                shoe(0.916, k * 0.236),
                shoe(0.712, k * 0.146),
                shoe(0.616, k * 0.092),
                shoe(0.441, k * 0.126),
            ],
            0.0045,
            collar,
        )
    medallion(shoe(0.742, 0.211 * s), s * side, 0.013, brass)
# Chain of joint returns at the elbow and the wrist with a separate steel
# shoulder shell on the oath side. The knuckles follow the breastplate.
arms = {}
for s in (-1, 1):
    h = str(s)
    a = V((s * 0.229, -0.006, 1.678))
    b = V((0.377, -0.087, 1.393)) if s == 1 else V((-0.292, 0.011, 1.383))
    c = touch(0.191, 1.538) - 0.058 * Y if s == 1 else V((-0.316, -0.127, 1.151))
    arms[s] = a, b, c
    hinge("Sleeve." + h, a, "Spine")
    oval(a, X * 0.089, Y * 0.102, Z * 0.108, grain)

    def sleeve(a, b, w, clr):
        d = (a - b).normalized()
        x = Y.cross(d).normalized()
        y = d.cross(x)

        def cut(u, v):
            t = tau * v
            w1 = w * (
                1
                - 0.241 * u
                + 0.041 * sin(32 * u + 5 * t)
                + 0.084 * cos(21 * u + 3 * sin(2 * t))
            )
            return a.lerp(b, u) + w1 * (x * sin(t) - y * cos(t))

        shell(23, 25, cut, clr, 0, True, 0.31)
        for i in (0.123, 0.946):
            trim(lambda t: cut(i, t), 0.0031, collar, 22)
        trim(lambda u: cut(u, 0.5), 0.0031, leather, 19)
        return cut

    upper = sleeve(a, b, 0.086, grain)
    if s == 1:
        for j in range(3):

            def pauldron(u, v):
                t = tau * v
                r = 0.118 + 0.013 * u - 0.007 * j
                f = pi * (0.021 + 0.503 * u)
                return a + V(
                    (
                        r * sin(t) * sin(f) + 0.033 * j,
                        -r * cos(t) * sin(f),
                        r * cos(f) - 0.057 * j + 0.017,
                    )
                )

            shell(26, 9, pauldron, blued, 3, True, 0.32)
            trim(lambda t: pauldron(1, t), 0.0053, steel, 25)
            studs(lambda t: pauldron(0.943, t), 17, 0.005, brass)
    oval(b, X * 0.073, Y * 0.067, Z * 0.071, grain)
    hinge("Forearm." + h, b, "Sleeve." + h)
    fore = sleeve(b, c, 0.068, hide)
    for i in range(6):
        t = 0.127 * i

        def band(u, v):
            p = fore(0.128 + t + 0.146 * u + 0.076 * cos(tau * v), v)
            return p.lerp(b.lerp(c, 0.173 + t), -0.071)

        shell(
            22, 4, band, lambda u, v: shade(calf, 0.628 + 0.176 * cos(tau * v)), 1, True
        )
        trim(lambda v: band(1, v), 0.0033, brown, 21)
        medallion(band(0.476, s * 0.247), s * X, 0.0073, brass)
    hinge("Hand." + h, c, "Forearm." + h)
    if s < 0:
        oval(c, X * 0.043, Y * 0.041, Z * 0.039, skin, 0, 16, 8)
        continue
    palm = touch(0.131, 1.575) - 0.029 * Y
    toward = (c - palm).normalized()
    tangent = toward.cross(Y).normalized()
    normal = tangent.cross(toward)

    def hand(u, v):
        path = [
            c + toward * 0.031,
            c,
            c.lerp(palm, 0.531),
            palm,
            touch(0.102, 1.586) - Y * 0.026,
            touch(0.086, 1.591) - Y * 0.021,
            touch(0.081, 1.592) - Y * 0.02,
        ]
        w = spline([0.031, 0.041, 0.044, 0.049, 0.052, 0.037, 0.001], u)
        d = spline([0.032, 0.037, 0.034, 0.029, 0.021, 0.016, 0.001], u)
        a = tau * v
        return spline(path, u) + w * tangent * cos(a) + d * normal * sin(a)

    shell(26, 21, hand, lambda u, v: shade(skin, 0.931 + 0.072 * sin(8 * v + 7 * u)), 0)
    for i in range(5):
        thumb = i == 4
        if thumb:
            phalanges = [
                (0.158, 1.602, 0.037),
                (0.146, 1.633, 0.035),
                (0.126, 1.655, 0.027),
                (0.106, 1.679, 0.021),
            ]
        else:
            phalanges = [
                (0.114 - 0.011 * i, 1.619 - 0.023 * i, 0.027),
                (0.069 - 0.007 * i, 1.644 - 0.029 * i, 0.024),
                (0.039 - 0.003 * i, 1.657 - 0.029 * i, 0.018),
                (0.014 + 0.005 * i, 1.664 - 0.029 * i, 0.0145 - 0.0013 * i),
            ]
        path = [touch(x, z) - r * Y for x, z, r in phalanges]
        hinge(f"Finger.1.{i}", path[0], "Hand.1")
        thick = 0.0176 if thumb else 0.014 - 0.00071 * i
        path = [palm.lerp(path[0], 0.507)] + path
        pipe(
            lambda t: spline(path, t),
            lambda u: thick * (1.103 + 0.091 * cos(8 * pi * u) - 0.364 * u),
            lambda u, v: mix(skin, flesh, 0.391 * u),
            0,
            14,
            8,
        )
        bead(path[-1], thick * 0.841, mix(skin, flesh, 0.4), 0, 9)
        p = path[-1].lerp(path[-2], 0.238)
        tipdir = (path[-1] - path[-2]).normalized()
        side = tipdir.cross(Y).normalized()
        n = side.cross(tipdir).normalized()
        oval(
            p - n * (0.764 * thick),
            tipdir * 0.0081,
            n * 0.0017,
            side * 0.0063,
            mix(skin, stone, 0.159),
            0,
            9,
            6,
        )
        if not thumb:

            bead(path[1], thick * 1.01, mix(skin, flesh, 0.203), 0, 9)
        if i == 2:
            d = (path[2] - path[1]).normalized()
            x = d.cross(Y).normalized()
            ring(
                path[1].lerp(path[2], 0.443), x * 0.014, Y * 0.014, 0.0027, brass, 13, 5
            )
bind("Hand.-1")
grip = V((-0.319, -0.147, 1.071))
palm = grip + V((-0.006, 0.011, 0.031))
oval(palm, X * 0.039, Y * 0.043, Z * 0.047, skin, 0, 17, 9)
pipe(lambda u: arms[-1][2].lerp(palm, u), lambda u: 0.038 - 0.004 * u, skin, 0, 6, 12)
for i in range(5):
    if i == 4:
        path = [
            grip + V(p)
            for p in [
                (0.023, -0.006, 0.044),
                (0.034, -0.017, 0.021),
                (0.037, -0.023, 0.007),
                (0.016, -0.029, -0.01),
            ]
        ]
    else:
        p = grip + V((0, (i - 1.5) * 0.022, 0))
        path = [
            p + V(q)
            for q in [
                (-0.027, 0.003, 0.034),
                (-0.031, 0.003, -0.009),
                (-0.008, -0.003, -0.029),
                (0.014, -0.003, -0.018),
            ]
        ]
    hinge(f"Finger.-1.{i}", path[0], "Hand.-1")
    pipe(
        lambda t: spline([palm.lerp(path[0], 0.31)] + path, t),
        lambda u: 0.015 * (1.151 - 0.379 * u + 0.103 * cos(7 * pi * u)),
        skin,
        0,
        11,
        7,
    )
    bead(path[-1], 0.0119, mix(flesh, skin, 0.677), 0, 8)
hinge("Mallet", grip, "Hand.-1")
end = grip + V((-0.073, -0.084, -0.226))
shaft = (end - grip).normalized()
cross = shaft.cross(X).normalized()
along = cross.cross(shaft)
rod(grip - 0.069 * shaft, end, 0.011, calf, 1, 9, 10)
for t in (-0.056, 0.058, 0.073, 0.17, 0.188):
    ring(grip + t * shaft, cross * 0.013, along * 0.013, 0.0037, brass, 13, 5)
oval(end, cross * 0.042, along * 0.042, shaft * 0.064, damask, 0, 17, 10)
for t in (-0.032, 0, 0.032):
    ring(
        end + shaft * t,
        cross * (0.041 - abs(t) * 0.178),
        along * (0.041 - abs(t) * 0.178),
        0.0038,
        brown,
        19,
        6,
    )
# Six independently hung tongues with pierced corners and stamped numerals.
rack = V((0.161, -0.224, 1.241))
hinge("Rack", rack)


def block(p, x, y, z, c, m=1):
    for a, b, d in ((x, y, z), (y, z, x), (z, x, y)):
        for s in (-1, 1):
            shell(
                3,
                4,
                lambda u, v: p + a * (2 * v - 1) + b * (2 * u - 1) + d * s,
                c,
                m,
                s < 0,
                0.34,
            )


for j in range(2):
    p = rack + Z * j * 0.059
    rod(p - 0.14 * X, p + 0.14 * X, 0.011, brown, 1, 6, 11)
    for s in (-1, 1):
        bead(p + s * 0.138 * X, 0.015, brass, 3)
        ring(p + s * 0.106 * X, Y * 0.016, Z * 0.019, 0.0049, gilt, 13, 6)
        line(
            [
                p + s * 0.107 * X,
                p + V((s * 0.087, 0.041, 0.038)),
                V((0.124 + 0.059 * s, -0.143, 1.321)),
            ],
            0.011,
            leather,
        )
bars = []
for j in range(6):
    p = rack + (j - 2.5) * 0.041 * X
    hinge(f"Bell.{j}", p, "Rack")
    ring(p - Z * 0.024, 0.015 * Y, 0.029 * Z, 0.0043, brass, 14, 6)
    q = p - Z * (0.153 - 0.004 * j)
    bars.append(q)
    block(
        q,
        X * 0.018,
        Y * 0.009,
        Z * (0.113 - 0.004 * j),
        lambda u, v: shade(steel, 0.688 + 0.206 * sin(8 * v + 2 * j)),
        3,
    )
    medallion(q - 0.009 * Y + 0.054 * Z, -Y, 0.011, brass)
    for k in range(j + 1):
        x = q - 0.009 * Y - Z * (0.011 * k)
        rod(x - 0.011 * X, x + 0.011 * X - Z * 0.006, 0.0015, coal, 1, 1, 4)
for i in (-1, 1):
    p = V((-0.117 + 0.069 * i, -0.188, 1.242))
    hinge("Token." + str(i), p)
    endtag = p + V((0.021, -0.062, -0.414 + 0.117 * i))
    rod(p, endtag, 0.0039, brass, 1, 6, 6)
    for k in range(8):
        ring(p.lerp(endtag, k / 8), X * 0.011, Z * 0.018, 0.0021, brass, 12, 5)
    bead(endtag, 0.031, calf, 3, 12)
    for j in range(5):
        angle = (j - 2) * 0.157
        across = Q(Y, angle) @ X
        down = Q(Y, angle) @ (-Z)
        label = endtag + 0.169 * down - Y * 0.009 * j
        block(
            label, across * 0.026, 0.004 * Y, down * (-0.141), linen if i < 0 else calf
        )
        for k in range(9):
            a = label + 0.019 * down * (k - 4) - 0.005 * Y
            rod(
                a - 0.014 * across,
                a + rand(0.003, 0.017) * across,
                0.002,
                coal,
                0,
                1,
                4,
            )
echo = bars[2] - 0.034 * Y
hinge("Peal", echo)
for j in range(3):
    ring(echo, (0.131 + 0.027 * j) * X, (0.131 + 0.027 * j) * Z, 0.0043, gold, 49, 6)
for j in range(24):
    d = Q(Y, j * tau / 24) @ Z
    rod(echo + 0.117 * d, echo + d * (0.212 if j % 2 else 0.243), 0.0035, gold, 4, 2, 5)
    bead(echo + 0.181 * d, 0.009, gold, 4, 6)
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Bell Wardens")
mesh.from_pydata(points, [], faces)
mesh.update()
mesh.polygons.foreach_set("material_index", surfaces)
mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
attr = mesh.color_attributes.new(name="Patina", type="FLOAT_COLOR", domain="POINT")
attr.data.foreach_set("color", [x for col in colors for x in col])
for name, metal, rough in [
    ("Sateen", 0.036, 0.746),
    ("Oxide", 0.023, 0.437),
    ("Oiled calf", 0.116, 0.149),
    ("Electrum", 0.628, 0.323),
    ("Dawn", 0, 0.413),
]:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    paint = tree.nodes.new("ShaderNodeVertexColor")
    paint.layer_name = "Patina"
    tree.links.new(paint.outputs["Color"], shader.inputs["Base Color"])
    if name == "Dawn":
        shader.inputs["Emission Color"].default_value = (1, 0.225, 0.051, 1)
        shader.inputs["Emission Strength"].default_value = 2.68
    mesh.materials.append(mat)
obj = bpy.data.objects.new("Alda Rime · Bell Wardens", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = {"Idle": 98, "Move": 38, "Attack": 72, "Hit": 22, "Victory": 88, "Yield": 68}


def pose(action, t, r, key, beat):
    f = counts[action]

    def pulse(a, b, c, d):
        return beat(action, a / f, b / f, c / f, d / f)

    idle = (action == "Idle") * sin(r)
    breathe = (action == "Idle") * sin(r * 0.5) ** 2
    step = action == "Move"
    walk = sin(r) * step
    stride = cos(r) * step
    attack = action == "Attack"
    load = attack * pulse(1, 17, 19, 28)
    tap = attack * pulse(18, 28, 29, 49)
    force = attack * pulse(8, 23, 37, 63)
    shake = attack * pulse(28, 35, 38, 58)
    pulseout = attack * pulse(28, 38, 38, 59)
    salute = (action == "Victory") * pulse(3, 34, 62, 86)
    turn = (action == "Victory") * pulse(14, 41, 53, 76)
    recoil = (action == "Hit") * pulse(0, 5, 7, 21)
    fall = beat("Yield", 0.039, 0.771)
    bow = beat("Yield", 0.446, 0.987)
    wave = sin(2 * r) * step
    q = Q(Z, 0.084 * walk + 0.081 * load - 0.091 * tap) @ Q(
        X, 0.044 * force + 0.029 * fall
    )
    sq = Q(
        X,
        0.073 * tap
        - 0.087 * load
        - 0.115 * salute
        + 0.418 * bow
        - 0.196 * recoil
        + 0.026 * idle,
    ) @ Q(Z, -0.173 * walk - 0.257 * tap + 0.143 * load + 0.314 * recoil + 0.078 * turn)
    shift = V(
        (
            0.037 * walk + 0.031 * force,
            -0.061 * force + 0.079 * recoil - 0.079 * fall,
            -0.036 * walk * walk
            - 0.037 * step
            - 0.106 * force
            - 0.097 * recoil
            - 0.299 * fall
            + 0.009 * idle,
        )
    )
    key("Body", q, shift)
    key("Spine", sq)
    key(
        "Head",
        Q(
            Z,
            0.149 * idle
            - 0.263 * load
            - 0.374 * tap
            - 0.414 * salute
            - 0.286 * recoil
            - 0.364 * bow
            - 0.116 * walk,
        )
        @ Q(
            X,
            0.122 * breathe
            - 0.136 * turn
            + 0.157 * tap
            - 0.063 * shake
            - 0.184 * recoil
            + 0.249 * bow
            + 0.054 * wave,
        ),
    )
    key(
        "Braid",
        Q(
            X,
            0.139 * wave
            - 0.071 * load
            - 0.148 * tap
            + 0.16 * recoil
            - 0.291 * bow
            - 0.063 * breathe,
        )
        @ Q(Y, 0.087 * walk - 0.073 * salute + 0.111 * shake),
    )
    # The right hand is sworn to the breastplate, even during stagger and yield.
    for i in ("Sleeve.1", "Forearm.1", "Hand.1"):
        key(i)
    for i in range(5):
        key(
            f"Finger.1.{i}",
            Q(
                Y,
                -(0.011 + 0.003 * i)
                * (breathe + 0.772 * force + turn + recoil + fall + 0.536 * wave),
            ),
        )
        key(
            f"Finger.-1.{i}",
            Q(
                Y,
                -0.044
                * (idle + walk + force + turn + recoil + fall + 0.49 * shake)
                * (i in (1, 2, 3)),
            ),
        )
    rackrot = Q(
        X,
        -0.138 * walk
        - 0.234 * fall
        + 0.073 * idle
        + 0.122 * recoil
        - 0.068 * turn
        - 0.043 * shake,
    )
    key("Rack", rackrot)
    for j in range(6):
        phase = j * 0.667
        delay = abs(j - 2)
        swing = (
            sin((t * f - 28) * 0.337 - phase * 0.174)
            * pulse(28 + delay, 30 + delay, 34, 62)
            * attack
        )
        key(
            f"Bell.{j}",
            Q(
                X,
                0.66 * swing
                + 0.049 * idle
                + 0.113 * wave
                + 0.133 * recoil
                - 0.116 * fall
                + 0.053 * salute,
            ),
        )
    for s in (-1, 1):
        h = str(s)
        key(
            "Token." + h,
            Q(
                X,
                -0.271 * s * walk
                - 0.091 * load
                - 0.142 * turn
                - 0.163 * recoil
                - 0.344 * bow
                + 0.039 * s * idle,
            )
            @ Q(Y, 0.098 * wave - 0.104 * tap),
        )
        key(
            "Skirt." + h,
            Q(
                X,
                0.114 * step
                + 0.123 * walk * s
                + 0.196 * force
                + 0.446 * fall
                + 0.081 * recoil
                + 0.038 * turn
                - 0.032 * idle,
            )
            @ Q(Y, -s * (0.157 * fall + 0.128 * force + 0.069 * wave)),
        )

        def reach(path, label, lower_label, end, goal, orientation, pole, arm=False):
            a, b, c = path
            hip = (
                root
                + shift
                + q @ (spine - root + sq @ (a - spine) if arm else a - root)
            )
            parent = q @ sq if arm else q
            axis = goal - hip
            u = b - a
            v = c - b
            d = axis.normalized()
            length = min(
                u.length + v.length - 0.002,
                max(abs(u.length - v.length) + 0.003, axis.length),
            )
            extra = V() if arm else axis - d * length
            axis = d * length
            pole = (pole - d * d.dot(pole)).normalized()
            along = (u.length_squared - v.length_squared + length * length) / (
                2 * length
            )
            k = d * along + pole * max(0, u.length_squared - along**2) ** 0.5
            upper = u.rotation_difference(k)
            lower = v.rotation_difference(axis - k)
            key(label + h, parent.inverted() @ upper, parent.inverted() @ extra)
            key(lower_label + h, upper.inverted() @ lower)
            key(end + h, lower.inverted() @ orientation)
            return hip + axis

        lead = s > 0
        goal = legs[s][-1] + V(
            (
                s * (0.041 * force + 0.047 * fall),
                0.169 * s * stride
                + (-0.209 * force - 0.221 * fall if lead else 0.27 * fall),
                0.127 * max(0, s * walk) ** 2
                + (
                    0.064 * attack * (pulse(8, 15, 16, 23) + pulse(37, 49, 51, 63))
                    if lead
                    else 0
                ),
            )
        )
        reach(
            legs[s],
            "Thigh.",
            "Shin.",
            "Foot.",
            goal,
            Q(),
            -Y + s * X * (0.16 + 0.172 * fall),
        )
        if lead:
            continue
        wrist = arms[s][-1]
        home = root + shift + q @ (spine - root + sq @ (wrist - spine))
        goal = home + V(
            (
                -0.139 * recoil - 0.084 * load,
                -0.19 * walk - 0.016 * idle - 0.113 * bow,
                0.071 * recoil + 0.041 * abs(walk),
            )
        )
        goal = goal.lerp(V((-0.374, -0.402, 1.619)), load)
        goal = goal.lerp(V((-0.274, -0.361, 1.665)), salute)
        orient = (
            q
            @ sq
            @ Q(Z, 0.348 * load + 0.212 * salute)
            @ Q(
                X,
                -2.142 * load
                - 2.519 * salute
                - 0.314 * walk
                - 0.566 * recoil
                - 0.348 * fall
                + 0.066 * idle,
            )
        )
        # Solve from the felt head to the third bar, not the wrist center.
        aim = (end - wrist).rotation_difference(V((0.291, -0.043, -0.181)))
        base = bars[2] - Y * 0.051
        contact = root + shift + q @ (rack - root + rackrot @ (base - rack))
        orientation = q @ rackrot @ aim
        orient = orient.slerp(orientation, tap)
        goal = goal.lerp(contact - orientation @ (end - wrist), tap)
        reach(
            arms[s],
            "Sleeve.",
            "Forearm.",
            "Hand.",
            goal,
            orient,
            0.936 * s * X - Z + 0.607 * Y,
            True,
        )
    source = root + shift + q @ (rack - root + rackrot @ (echo - rack))
    targetpoint = source.lerp(V((0, -1.709, 0.974)), pulseout)
    key(
        "Peal",
        q.inverted() @ Q(Y, r * 2),
        q.inverted() @ (targetpoint - root - shift) - (echo - root),
    )
    size = 0.002 + attack * pulse(28, 38, 40, 53)
    ringbone = rig.pose.bones["Peal"]
    ringbone.scale = V((size,) * 3)
    ringbone.keyframe_insert("scale", frame=round(t * f))


bake(rig, tuple(counts.values()), pose)
