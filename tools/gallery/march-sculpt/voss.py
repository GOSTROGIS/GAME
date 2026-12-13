"""Maela Voss, Ember Ledger. Blender 4.3 -- original.glb model.glb."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "a1476192e6c2dd66711823c6289c1ad86d45d1c1742d1da2cc3fe980882e594c"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
assert old.data.bones["upper_arm.R"] and old.data.bones["hand.L"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Maela Voss"
joints = rig.data.edit_bones
joints.remove(joints[0])
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(3762)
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
head = V((0, -0.059, 1.965))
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


# Transfer only the painted skin to the sculpt. The occluded temple, ear and
# jaw returns have their own pigments, without stretching a frontal projection.
import numpy as np

painting = (
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/ember-ledger/maela-voss-v1.png"
)
assert (
    hashlib.sha256(painting.read_bytes()).hexdigest()
    == "70a284ddd835c59f6dc0dce7a9f06285d5fe9b7f7f42029b75d35b0c972a1121"
)
photo = bpy.data.images.load(str(painting))
pixels = np.empty(len(photo.pixels), dtype=np.float32)
photo.pixels.foreach_get(pixels)
pixels = pixels.reshape(photo.size[1], photo.size[0], 4)[::-1, :, :3]


def pigment(x, z):
    xp = 329 + (264 + 0.974 * x - 0.048 * z) * 0.5
    yp = (344 - z - 0.064 * x) * 0.5
    i, j = int(xp), int(yp)
    return tuple(
        (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
        + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i)) * (yp - j)
    )


# Portrait units are half a painting pixel.
mm = 0.000693


def pt(x, y, z):
    return head + mm * V((x, y, z))


profiles = [
    (-184, 0.4, -119, 0.4),
    (-177, 38, -96, 49),
    (-161, 76, -57, 94),
    (-143, 94, -31, 111),
    (-114, 103, -18, 125),
    (-79, 111, -7, 143),
    (-48, 121, 0, 149),
    (-31, 126, 5, 154),
    (0, 124, 9, 155),
    (31, 119, 6, 155),
    (72, 115, 6, 151),
    (113, 108, 7, 142),
    (151, 86, 9, 119),
    (181, 37, 11, 64),
    (186, 0.5, 11, 0.5),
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
    f = -8 * g(x - 82, z + 37, 36, 24) + 9 * g(x - 82, z + 81, 28, 37)
    f += 12 * g(x - 51, z, 39, 21) - 11 * g(x - 54, z - 27, 39, 13)
    f += 4 * g(x - 19, z - 42, 6, 21)
    f -= (
        13 * g(x, z - 9, 18, 53) + 20 * g(x, z + 31, 19, 39) + 22 * g(x, z + 54, 27, 18)
    )
    f -= 14 * g(x - 21, z + 61, 12, 11) + 13 * g(x, z + 69, 11, 10)
    f += 6 * g(x - (31 - (z + 68) * 0.52), z + 87, 5, 31)
    f -= 14 * g(x, z + 103, 49, 20) + 3 * g(x - 11, z + 91, 4, 13)
    f -= 7 * g(x, z + 155, 39, 15)
    for k in range(3):
        f += 1.35 * g(x, z - 56 - k * 18 - 0.0021 * x * x, 56, 2.9)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.402 + feature(x, z) - r, z)


def skinpoint(u, v):
    z = -184 + 370 * u
    w, y, d = section(z)
    a = tau * v
    x = w * sin(a)
    k = cos(a)
    return pt(
        x, y - d * k * abs(k) ** (-0.196) + feature(x, z) * fade(k, 0.183, 0.762), z
    )


def skinshade(u, v):
    x, y, z = (skinpoint(u, v) - head) / mm
    exposed = (
        fade(cos(tau * v), 0.285, 0.661)
        * fade(z, -183, -159)
        * fade(z, 146, 115)
        * fade(abs(x), 113, 86)
    )
    return mix(
        shade(skin, 0.821 + 0.084 * cos(9 * v + u * 3)),
        shade(pigment(x, z), 0.694),
        exposed,
    )


# The returned cheek and ear receive the same tint in profile.
bind("Head")
first = len(points)
shell(169, 137, skinpoint, skinshade, 0, False, 0.065)
for s in (-1, 1):

    def almond(u, v):
        x = 22 + 63 * u
        z = 6 * u - 6 + sin(pi * u) * (-7 + 19 * v)
        return facepos(s * x, z, 1.33 + 9 * sin(pi * u) * (0.811 + 0.247 * sin(v * pi)))

    def gaze(u, v):
        x, y, z = (almond(u, v) - head) / mm
        d = ((abs(x) - 52 - s * 2) ** 2 + (z - 1) ** 2) ** 0.5
        if d < 5:
            return (0.003, 0.002, 0.001)
        if d < 10:
            return (0.071, 0.034, 0.017)
        if d < 11.7:
            return dark
        return mix((0.262, 0.201, 0.166), flesh, abs(2 * u - 1))

    shell(12, 36, almond, gaze, 2, s > 0)
    for k in (0, 1):

        def eyelid(u, v):
            p = almond(u, k)
            x, y, z = (p - head) / mm
            q = facepos(x, z + (16 if k else -11) * sin(pi * u), -0.32)
            return p.lerp(q, v) - mm * Y * (2.4 * sin(pi * v) * sin(pi * u))

        def tone(u, v):
            x, y, z = (eyelid(u, v) - head) / mm
            return mix(flesh, pigment(x, z), 0.39 + 0.6 * v)

        shell(6, 23, eyelid, tone, 0, (s > 0) == bool(k))
        trim(
            lambda t: almond(t, k) - Y * 0.0006,
            0.0016 if k else 0.00059,
            dark if k else flesh,
            24,
        )
    bead(almond(0.419, 0.699) - Y * 0.00091, 0.0013, stone, 2, 8)
    for j in range(16):
        x = 15 + j * 4
        strand(
            [
                facepos(s * x, 19 + 0.159 * x, 1),
                facepos(s * (x + 5), 24 + 0.157 * x, 2.4),
                facepos(s * (x + 13), 28 + 0.116 * x, 1),
            ],
            rand(0.0007, 0.0018),
            vary(lock),
            6,
            4,
        )
    p = facepos(s * 18, -65, 1.8)
    oval(p, X * 0.0051, Z * 0.0024, Y * 0.0012, dark, 1, 10, 6)
    ear = pt(s * 125, -6, -36)
    oval(ear, X * 0.021, Y * 0.016, Z * 0.037, skin)
    ring(ear + s * 0.012 * X, Y * 0.014 - Z * 0.004, Z * 0.032, 0.0041, flesh, 21, 6)
    oval(ear + s * 0.017 * X, Y * 0.011, X * 0.005, Z * 0.023, flesh, 0, 11, 6)
    line(
        [
            ear + s * 0.022 * X + V((0, y, z))
            for y, z in [
                (-0.003, -0.023),
                (-0.007, -0.002),
                (-0.004, 0.014),
                (0.004, 0.012),
                (0.005, -0.005),
            ]
        ],
        0.0035,
        skin,
    )


def mouth(u, v, k):
    x = 91 * u - 45
    z = (
        -110
        - 5 * abs(2 * u - 1)
        + sin(pi * u) * ((11 if k else -15) * v + 1.526 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (4.7 + 4 * sin(pi * v) - 5 * v**4))


for k in (0, 1):

    def rose(u, v):
        x, y, z = (mouth(u, v, k) - head) / mm
        return mix((0.164, 0.052, 0.036), pigment(x, z), 0.59 + 0.37 * v)

    shell(9, 35, lambda u, v: mouth(u, v, k), rose, 0, k)
line([mouth(u / 12, 0, 0) - Y * 0.00049 for u in range(13)], 0.00127, dark, 1, 21, 5)
for s in (-1, 1):
    for j in range(2):
        line(
            [
                facepos(s * x, z, 1.7)
                for x, z in [
                    (31, -9 - j * 4),
                    (47, -18 - j * 6),
                    (66, -16 - j * 4),
                    (83, -6 - j * 3),
                ]
            ],
            0.00091,
            flesh,
            0,
            11,
            4,
        )
    line(
        [facepos(s * x, z, 2) for x, z in [(8, 19), (11, 34), (11, 50)]], 0.00087, flesh
    )
    for j in range(2):
        line(
            [
                facepos(x * s, 55 + j * 17 + 0.0021 * x * x, 1.11)
                for x in (0, 14, 29, 46, 67)
            ],
            0.00082,
            flesh,
        )


# Pulled-back black hair with a single smoke-white streak, a net of fine
# strands over the tied top knot and asymmetric falling wisps at both temples.
def cap(u, v):
    a = tau * v
    theta = (1.819 - 1.014 * cos(a) + 0.096 * cos(a * 3)) * u
    return pt(
        143 * sin(theta) * sin(a), 7 - 172 * sin(theta) * cos(a), 212 * cos(theta)
    )


shell(
    72, 23, cap, lambda u, v: shade(hair, 0.969 + 0.178 * sin(82 * v - u * 13)), 0, True
)
silver = (0.219, 0.213, 0.187)
knot = pt(-24, 79, 183)
oval(knot, X * 0.072, Y * 0.077, Z * 0.064, hair, 0, 23, 13)
for j in range(21):
    a = tau * j / 21

    def curl(u):
        b = tau * u + 0.243 * sin(4 * u * pi + a)
        return knot + Q(Y, a * 0.838) @ V(
            (0.074 * cos(b), 0.074 * sin(b), 0.026 * sin(b * 2 + 3 * a))
        )

    pipe(curl, rand(0.0042, 0.0117), vary(hair, 0.441), 0, 19, 6)
    strand(
        [curl(i / 12).lerp(knot, -rand(0.081, 0.209)) for i in range(13)],
        rand(0.00072, 0.0021),
        vary(lock),
        19,
        4,
    )
for s in (-1, 1):
    for i in range(21):
        v = s * (0.009 + 0.471 * i / 20)
        path = [cap(1.007, v).lerp(head, 0.163)]
        for k in range(8):
            t = k / 8
            p = cap(0.967 - 0.918 * t, v + 0.093 * s * sin(t * pi))
            path.append(p.lerp(head, -(0.041 + 0.059 * sin(t * pi))))
        path.append(knot)
        strand(path, 0.0076, vary(hair), 19, 6)
        for l in range(4):
            color = (
                silver
                if s < 0 and i in (1, 2, 3) and l < 3
                else lock if l < 2 else dark
            )
            strand(
                [
                    p.lerp(head, -0.061)
                    + V((rand(-0.004, 0.004), rand(-0.004, 0.004), rand(-0.004, 0.004)))
                    for p in path
                ],
                rand(0.00067, 0.00224),
                vary(color, 0.566),
                19,
                4,
            )
    for i in range(17):
        u = i / 16
        path = [
            pt(s * x, y, z)
            for x, y, z in [
                (2, -124, 119),
                (26, -141, 147),
                (47, -99 + 43 * u, 187),
                (51 + 38 * u, -33, 206 - 32 * u),
                (56 + 41 * u, 54, 198 - 27 * u),
                (33, 85, 181),
            ]
        ]
        strand(
            [
                p + V((rand(-0.009, 0.009), rand(-0.011, 0.011), rand(-0.009, 0.009)))
                for p in path
            ],
            rand(0.0031, 0.0077),
            vary(hair, 0.421),
            13,
            6,
        )
        strand(
            [
                p + V((rand(-0.008, 0.008), rand(-0.011, 0.011), rand(-0.005, 0.012)))
                for p in path
            ],
            0.00156,
            vary(lock),
            14,
            4,
        )
    for i in range(18):
        path = [
            cap(0.986 - 0.095 * k, s * (0.029 + i * 0.025 + 0.073 * sin(k * 0.3))).lerp(
                head, -rand(0.065, 0.223)
            )
            for k in range(11)
        ]
        strand(path, rand(0.00065, 0.00191), vary(lock, 0.45), 22, 4)
    for i in range(8):
        t = i / 7
        path = [
            pt(s * x, y, z)
            for x, y, z in [
                (21, -116, 147),
                (59, -139, 138),
                (87 + t * 19, -125, 107),
                (79 + t * 24, -119, 61),
                (97 + t * 17, -126, 17),
                (104 + t * 18, -102, -24),
                (95 + t * 23, -127, -57),
                (88 + t * 22, -114, -94),
            ]
        ]
        strand(
            [
                p + V((rand(-0.004, 0.004), rand(-0.004, 0.004), rand(-0.003, 0.003)))
                for p in path
            ],
            rand(0.0006, 0.0022),
            vary(hair if i % 2 else lock),
            23,
            5,
        )
    for j in range(7):
        x = s * rand(102, 121)
        strand(
            [
                pt(x, 69, 42),
                pt(1.22 * x, 43, -3),
                pt(1.08 * x, 27, -67),
                pt(1.17 * x, 36, -99),
                pt(0.931 * x, 17, -137),
                pt(1.064 * x, -8, -182 - j * 6),
            ],
            rand(0.0012, 0.0031),
            vary(hair),
            17,
            4,
        )
turn = Q(Z, 0.178) @ Q(Y, -0.059)
for j in range(first, len(points)):
    points[j] = head + turn @ (points[j] - head)
# A wrapped neck and belted waist keep the weathered coat in several layers.
bind("Spine")
loft(
    [
        (0, -0.016, 1.693, 0.114, 0.103),
        (0, -0.021, 1.764, 0.084, 0.079),
        (0, -0.031, 1.861, 0.067, 0.066),
        (0, -0.041, 1.917, 0.085, 0.082),
    ],
    lambda u, v: shade(skin, 0.693 + 0.124 * cos(22 * v)),
    0,
    31,
    14,
)
bodice = loft(
    [
        (0, 0.016, 1.096, 0.201, 0.158),
        (0, 0.001, 1.21, 0.186, 0.147),
        (0, 0.001, 1.279, 0.174, 0.129),
        (0, -0.011, 1.418, 0.19, 0.147),
        (0, -0.023, 1.568, 0.229, 0.191),
        (0, -0.009, 1.701, 0.238, 0.153),
        (0, -0.019, 1.751, 0.161, 0.113),
    ],
    grain,
    0,
    67,
    31,
    0.005,
)
for j in range(4):

    def scarf(u, v):
        a = tau * v
        w = 0.164 - 0.018 * j + 0.011 * u + 0.007 * sin(a * 9 + j * 0.7)
        return V(
            (
                w * sin(a),
                -0.031 - w * 0.913 * cos(a),
                1.637
                + 0.047 * j
                + 0.081 * u
                - 0.057 * cos(a)
                - 0.037 * sin(2 * a - j * 0.6),
            )
        )

    shell(
        51, 7, lambda u, v: scarf(u, v).lerp(V((0, 0, 1.692)), 0.029), collar, 0, True
    )
    shell(
        51,
        7,
        scarf,
        lambda u, v: shade(collar, 0.756 + 0.286 * sin(pi * u) + 0.116 * sin(27 * v)),
        0,
    )
    trim(lambda v: scarf(0.969, v), 0.0044, leather, 41)
    if j == 3:
        stitches(lambda v: scarf(0.884, v), 51, 0.00183, brown)
for s in (-1, 1):

    def strap(t):
        v = s * (0.137 - 0.276 * t)
        p = bodice(0.932 - 0.684 * t, v)
        return p - Y * (0.019 + 0.009 * s)

    shell(
        6,
        32,
        lambda u, v: strap(u) + V((s * (v - 0.5) * 0.044, 0, (0.5 - v) * 0.044)),
        hide,
        1,
        s < 0,
    )
    for j in (-1, 1):
        trim(lambda t: strap(t) + V((s * j * 0.021, 0, -j * 0.021)), 0.0028, brown)
    studs(strap, 9, 0.005, gilt)
    for j in range(5):
        medallion(bodice(0.137 * j + 0.139, 0.001), -Y, 0.014)
    chainline = [
        bodice(0.89, 0.168 * s),
        bodice(0.728, 0.114 * s) - 0.033 * Y,
        bodice(0.639, 0.027 * s) - 0.02 * Y,
        bodice(0.63, 0) - 0.019 * Y,
    ]
    trim(lambda t: spline(chainline, t), 0.003, brass)
    studs(lambda t: spline(chainline, t), 16, 0.0047, gilt)
medallion(bodice(0.606, 0) - 0.029 * Y, -Y, 0.032)
for s in (-1, 1):
    hinge("Cape." + str(s), V((s * 0.121, -0.021, 1.745)), "Spine")

    def mantle(u, v):
        a = s * (0.041 + (pi - 0.028) * v)
        outer = 0.028 * abs(sin(a)) ** 3
        r = (
            0.143
            + 0.224 * u
            + outer
            + 0.008 * sin(a * 17 + u * 3)
            + 0.009 * sin(8 * a - u * 2)
        )
        h = 0.131 * u + 0.019 * sin(a * 6 + u)
        return V(
            (
                r * sin(a),
                -0.003
                - (
                    0.132
                    + 0.114 * u
                    + 0.079 * u * max(0, -cos(a))
                    + 0.014 * sin(a * 11)
                )
                * cos(a),
                1.831
                - h
                - 0.141 * u * abs(sin(a)) ** 2
                - 0.097 * cos(a)
                - 0.354 * u * max(0, -cos(a)) ** 2,
            )
        )

    shell(47, 17, mantle, grain, 0, s > 0, 0.351)
    shell(32, 11, lambda u, v: mantle(u, v) - Z * 0.008, hide, 1, s < 0)
    for k in (0, 0.951, 1):
        trim(lambda v: mantle(k, v), 0.0042, leather, 44)
    stitches(lambda v: mantle(0.978, v), 48, 0.00177, brown)
    for j in range(3):
        trim(lambda t: mantle(t, 0.009 + 0.009 * j), 0.0023, brown)
    medallion(mantle(0.647, 0.077), -Y, 0.022)
    for v in (0.767, 0.863, 0.951):
        trim(lambda t: mantle(t, v), 0.0038, leather)
bind("Body")
oval(root, X * 0.208, Y * 0.161, Z * 0.149, coat)
for j in range(2):

    def belt(u, v):
        a = v * tau
        w = 0.197 + 0.026 * j + 0.002 * sin(33 * a)
        return V(
            (
                w * sin(a),
                -0.81 * w * cos(a),
                1.312 - 0.037 * j + 0.067 * u + 0.021 * sin(a + j * 0.44),
            )
        )

    shell(53, 6, belt, hide, 1)
    for u in (0.051, 0.928):
        trim(lambda t: belt(u, t), 0.0035, brown, 52)
    if j:
        studs(lambda t: belt(0.416, t), 31, 0.0069, brass)
    p = belt(0.489, -0.027 * j) - 0.006 * Y
    ring(p, X * 0.034, Z * 0.029, 0.0053, gilt, 18, 6)
    rod(p - X * 0.031, p + X * 0.023 - 0.005 * Y, 0.0037, brass, 3, 1, 6)
for s in (-1, 1):
    hinge("Tail." + str(s), V((s * 0.124, 0.036, 1.246)))

    def panel(u, v):
        a = s * (0.17 + 3.019 * v - 0.087 * u + 0.071 * sin(v * 6))
        w = (
            0.217
            + 0.151 * u
            + 0.008 * sin(13 * a + u)
            + u * (0.034 * sin(9 * a + 3 * u) + 0.009 * cos(31 * a))
        )
        return V(
            (
                w * sin(a),
                0.019 + 0.059 * u - (w * 0.846 + 0.041 * u) * cos(a),
                1.275 - u * (0.784 + 0.118 * v + 0.091 * s + 0.054 * sin(7 * v + 1)),
            )
        )

    shell(57, 23, panel, grain, 0, s > 0, 0.431)
    shell(37, 16, lambda u, v: panel(u, v).lerp(root, 0.013), hide, 0, s < 0)
    for k in (0.006, 0.044, 0.351, 0.687, 0.928, 0.991):
        trim(lambda t: panel(t, k), 0.005, leather, 23)
    stitches(lambda t: panel(t, 0.028), 39, 0.0022, brown)
    trim(lambda t: panel(1, t), 0.005, hide, 49)
    for j in range(7):
        medallion(panel(0.094 + j * 0.076, 0.019), -Y, 0.009)
hinge("Tabs", V((0, -0.182, 1.237)))
for j in range(14):

    def tag(u, v):
        return V(
            (
                0.039 * (2 * v - 1) - 0.012 - 0.014 * sin(j * 0.276),
                -0.219 - j * 0.0054 + 0.008 * sin(5 * v) - 0.017 * u,
                1.276 - j * 0.041 - 0.064 * u + 0.007 * sin(v * 3 + j),
            )
        )

    shell(9, 6, tag, lambda u, v: shade(linen, 0.861 + 0.112 * cos(j)), 0, True, 0.418)
    for v in (0.09, 0.91):
        bead(tag(0.114, v) - Y * 0.002, 0.0041, brass, 3, 6)
    for i in range(3):
        a = rand(0.147, 0.569)
        rod(
            tag(0.316 + 0.173 * i, a) - Y * 0.002,
            tag(0.316 + 0.173 * i, a + 0.238) - Y * 0.002,
            0.0019,
            coat,
            1,
            1,
            4,
        )
# Buckled calf-high boots, rolled soles and pleats below the open tails.
legs = {}
for s in (-1, 1):
    h = str(s)
    hip = V((s * 0.113, 0.003, 1.122))
    knee = V((s * 0.136, s * 0.045 - 0.044, 0.596))
    ankle = V((s * 0.153, s * 0.083, 0.129))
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
    for j in range(9):
        f = 0.143 + 0.079 * j
        for k in (-1, 1):
            a, b = boot(f, 0.044 * k), boot(f + 0.069, -0.044 * k)
            line([a, a.lerp(b, 0.5) - 0.009 * Y, b], 0.0029, leather, 0, 4, 5)
            bead(a, 0.0046, brass, 3, 5)
    hinge("Foot." + h, ankle, "Shin." + h)
    rot = Q(Z, 0.214 * s - 0.11)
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
arms = {}
ledger = V((0.235, -0.248, 1.263))
pen = V((-0.329, -0.142, 1.082))
tilt = Q(Y, -0.211) @ Q(Z, 0.122)


def folio(x, y, z):
    return ledger + tilt @ V((x, y, z))


for s in (-1, 1):
    h = str(s)
    a = V((s * 0.229, -0.001, 1.654))
    b = V((s * 0.321, 0.014 if s < 0 else -0.012, 1.377))
    c = V((-0.321, -0.132, 1.164)) if s < 0 else V((0.371, -0.203, 1.188))
    arms[s] = a, b, c
    hinge("Sleeve." + h, a, "Spine")
    oval(a, X * 0.096, Y * 0.095, Z * 0.119, coat)

    def arm(a, b, width, skin):
        d = (a - b).normalized()
        x = Y.cross(d).normalized()
        y = d.cross(x)

        def tube(u, v):
            t = tau * v
            w = width * (
                1
                - 0.292 * u
                + 0.101 * cos(27 * u + 1.731 * sin(t * 2))
                + 0.047 * sin(49 * u + 4 * t)
                + 0.049 * cos(t * 7 - u * 4)
            )
            return a.lerp(b, u) + w * (x * sin(t) - y * cos(t))

        shell(24, 29, tube, skin, 1, True, 0.281)
        for u in (0.09, 0.866):
            trim(lambda t: tube(u, t), 0.004, collar, 27)
        for k in (0.249, 0.749):
            trim(lambda t: tube(t, k), 0.0028, leather, 26)
        return tube

    sleeve = arm(a, b, 0.092, grain)
    oval(b, X * 0.073, Y * 0.071, Z * 0.079, coat)
    hinge("Forearm." + h, b, "Sleeve." + h)
    glove = arm(b, c, 0.071, hide)
    for j in range(3):

        def band(u, v):
            return glove(0.177 + 0.231 * j + 0.089 * u + 0.053 * cos(tau * v), v).lerp(
                b.lerp(c, 0.182 + 0.231 * j), -0.111
            )

        shell(
            26,
            4,
            band,
            lambda u, v: shade(calf, 0.698 + 0.241 * sin(tau * v + 12)),
            1,
            True,
        )
        trim(lambda v: band(0.013, v), 0.0027, brown, 27)
        medallion(band(0.596, 0.249 * s), s * X, 0.0093, brass)
    hinge("Hand." + h, c, "Forearm." + h)
    oval(c, X * 0.048, Y * 0.046, Z * 0.042, hide, 1, 14, 9)
    mid = V((-0.331, -0.141, 1.112)) if s < 0 else folio(0.109, 0.015, -0.131)
    oval(mid, X * 0.049, Y * 0.047, Z * 0.056, hide, 1, 17, 9)
    rod(c, mid, 0.043, hide, 1, 4, 12)
    for i in range(5):
        thumb = i == 4
        if s < 0:
            if thumb:
                path = [
                    mid - 0.027 * Y + 0.019 * Z,
                    pen + 0.028 * X - 0.034 * Y + 0.052 * Z,
                    pen + 0.037 * X - 0.029 * Y + 0.012 * Z,
                    pen + 0.018 * X - 0.01 * Y,
                ]
            else:
                p = pen + Y * ((i - 1.5) * 0.02)
                path = [
                    p + V((-0.032, 0.003, 0.049)),
                    p + V((-0.039, 0.001, 0.012)),
                    p + V((-0.014, -0.003, -0.019)),
                    p + V((0.01, -0.002, -0.013)),
                ]
        elif thumb:
            path = [
                mid + 0.022 * Z,
                folio(0.121, -0.031, -0.092),
                folio(0.121, -0.038, -0.058),
                folio(0.111, -0.036, -0.041),
            ]
        else:
            p = 0.081 - 0.022 * i
            path = [
                mid - X * (0.004 + 0.009 * i) - Z * 0.029,
                folio(p, 0.011, -0.181),
                folio(p, -0.043, -0.168),
                folio(p - 0.011, -0.06, -0.121 + i * 0.004),
            ]
        hinge(f"Finger.{s}.{i}", path[0], "Hand." + h)

        def digit(t):
            return spline([mid.lerp(path[0], 0.454)] + path, t)

        pipe(
            digit,
            lambda u: (0.0167 if thumb else 0.0128)
            * (1.085 + 0.063 * cos(8 * pi * u) - 0.264 * u),
            hide,
            1,
            14,
            8,
        )
        bead(path[-1], 0.012 if not thumb else 0.014, leather, 1, 8)
        for j in (1, 2):
            d = (path[j + 1] - path[j - 1]).normalized()
            axis = d.orthogonal().normalized()
            ring(path[j], axis * 0.0132, d.cross(axis) * 0.0132, 0.0014, brown, 8, 4)
hinge("Stylus", pen, "Hand.-1")
axis = V((-0.091, -0.17, -0.141))
rod(
    pen - axis * 0.381, pen + axis * 0.83, lambda t: 0.0091 - 0.0043 * t, calf, 1, 8, 10
)
for t in (-0.38, -0.318, 0.228, 0.732, 0.799):
    bead(pen + axis * t, 0.0094, brass, 3, 7)
leaf(pen + axis * 0.79, axis * 0.263, 0.011, -Y, gilt)


# Rigid leaves sit between separately bound calfskin boards.
def box(p, a, b, c, tint, m=1, n=2):
    for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
        for s in (-1, 1):
            shell(
                n,
                n,
                lambda u, v: p + x * (v * 2 - 1) + y * (u * 2 - 1) + z * s,
                tint,
                m,
                x.cross(y).dot(z) * s < 0,
                0.285,
            )


hinge("Ledger", ledger, "Hand.1")
lx, ly, lz = [tilt @ a for a in (X, Y, Z)]
box(ledger, 0.098 * lx, 0.038 * ly, 0.143 * lz, linen, 0, 4)
for j in range(13):
    d = (j - 6) * 0.00591
    rod(folio(-0.096, d, 0.143), folio(0.098, d, 0.143), 0.0013, vary(brown), 1, 2, 4)
    rod(
        folio(-0.098, d, -0.143), folio(-0.098, d, 0.143), 0.00131, vary(brown), 1, 2, 4
    )
box(ledger + ly * 0.044, lx * 0.107, ly * 0.006, lz * 0.153, calf, 1, 5)
box(folio(0.102, 0, 0), lx * 0.008, ly * 0.047, lz * 0.152, leather)
for z in (-0.123, -0.064, 0.062, 0.125):
    box(folio(0.108, 0, z), lx * 0.005, 0.051 * ly, 0.008 * lz, brown)


def page(y, k):
    for j in range(12):
        z = 0.12 - 0.0212 * j
        for i in range(3):
            x = -0.078 + i * 0.047
            rod(
                folio(x, y, z),
                folio(x + rand(0.018, 0.046), y, z),
                0.0016,
                burn if i != 2 else calf,
                0,
                1,
                4,
            )
    medallion(folio(0.063, y, -0.089), ly * k, 0.017, calf)


page(-0.0388, -1)
hinge("Cover", folio(0.107, -0.048, 0), "Ledger")
box(
    folio(0, -0.048, 0),
    lx * 0.107,
    ly * 0.008,
    lz * 0.153,
    lambda u, v: shade(calf, 1.24 + 0.211 * sin(16 * u - 6 * v)),
    1,
    9,
)
page(-0.0392, 1)
for s in (-1, 1):
    for b in (-1, 1):
        p = folio(s * 0.094, -0.058, b * 0.139)
        medallion(p, -ly, 0.009)
        leaf(p, -s * lx * 0.033, 0.005, -ly, brass)
        leaf(p, -b * lz * 0.033, 0.005, -ly, brass)
    stitches(lambda t: folio(0.091 * s, -0.058, t * 0.257 - 0.128), 23, 0.0014, brown)
    box(folio(0, -0.061, s * 0.062), lx * 0.109, ly * 0.005, lz * 0.011, hide)
    studs(lambda t: folio((t - 0.5) * 0.196, -0.067, s * 0.062), 7, 0.004, brass)
box(folio(0, -0.057, 0), lx * 0.014, ly * 0.006, lz * 0.154, hide)
medallion(folio(0, -0.069, 0), -ly, 0.04)
lozenge(folio(0, -0.078, 0), lx * 0.014, ly * 0.009, lz * 0.023, calf)
# An expanding, handwritten ember mark. Strokes orbit the closing ledger entry.
origin = folio(0, -0.098, 0)
hinge("Entry", origin)
ring(origin, X * 0.093, Z * 0.093, 0.0038, gilt)
ring(origin, X * 0.086, Z * 0.086, 0.0032, calf)
for j in range(14):
    d = Q(Y, tau * j / 14) @ Z
    leaf(origin + d * 0.079, d * 0.035, 0.009, -Y, gilt)
    bead(origin + 0.102 * d, 0.0048, gold, 4, 6)
for i in range(4):
    ps = [
        origin + V((x, -0.006, z))
        for x, z in [
            (-0.051, -0.043),
            (-0.029, 0.041),
            (-0.016, -0.01),
            (0.017, 0.043),
            (0.027, -0.018),
            (0.054, 0.037),
        ]
    ]
    line([p + V((0.002 * i, -0.001, 0.003 * i)) for p in ps], 0.0032, gold, 4, 19, 5)
line(
    [
        origin + V((x, -0.008, z))
        for x, z in [
            (-0.063, -0.027),
            (-0.021, -0.032),
            (0.046, -0.021),
            (0.061, -0.034),
            (0.001, -0.053),
        ]
    ],
    0.0046,
    gold,
    4,
    19,
    6,
)
for j in range(6):
    hinge(f"Ember.{j}", origin, "Entry")
    p = origin + Q(Y, tau * j / 6) @ X * 0.123
    lozenge(p, X * 0.007, Y * 0.01, Z * 0.021, gilt)
    bead(p, 0.0087, gold, 4, 7)
# Satchel and hanging seals move independently from the writing hand.
p = V((0.221, 0.111, 1.148))
hinge("Pouch", p)
box(p, 0.066 * X, 0.108 * Y, 0.101 * Z, hide, 1, 6)
box(p + 0.067 * X + 0.047 * Z, 0.009 * X, 0.116 * Y, 0.059 * Z, calf, 1, 7)
medallion(p + X * 0.081, X, 0.023, brass)
for j in (-1, 1):
    stitches(lambda u: p + X * 0.076 + j * 0.103 * Y + Z * (0.106 - 0.112 * u), 11)
    ring(p + j * 0.082 * Y + 0.104 * Z, X * 0.024, Z * 0.027, 0.005, brass, 14, 6)
    line(
        [
            p + j * 0.082 * Y + 0.126 * Z,
            V((0.177, 0.081 + j * 0.088, 1.269)),
            V((0.175, 0.061, 1.33)),
        ],
        0.016,
        leather,
    )
for j in range(3):
    p = V((0.056 + 0.033 * j, -0.191, 1.243))
    hinge(f"Seal.{j}", p)
    q = p + V((0.021, -0.061, -0.223 - 0.07 * j))
    rod(p, q, 0.0038, brass, 3, 4, 6)
    for i in range(6):
        ring(p.lerp(q, i / 6), X * 0.014, Z * 0.024, 0.0024, brass, 10, 4)
    medallion(q, -Y, 0.037, brass)
    oval(
        q - 0.009 * Y, X * 0.022, Y * 0.006, Z * 0.023, (0.141, 0.027, 0.014), 0, 12, 5
    )
    lozenge(q - 0.017 * Y, X * 0.01, Y * 0.003, Z * 0.016, gilt)
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Ember Ledger")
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
obj = bpy.data.objects.new("Maela Voss · Ember Ledger", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = {"Idle": 94, "Move": 36, "Attack": 68, "Hit": 20, "Victory": 96, "Yield": 62}


def pose(action, t, r, key, beat):
    f = counts[action]

    def pulse(a, b, c, d):
        return beat(action, a / f, b / f, c / f, d / f)

    idle = (action == "Idle") * sin(r)
    step = action == "Move"
    walk = sin(r) * step
    stride = cos(r) * step
    attack = action == "Attack"
    load = attack * pulse(3, 16, 22, 33)
    flare = attack * pulse(16, 27, 35, 56)
    openbook = attack * pulse(6, 23, 34, 54)
    strike = attack * pulse(20, 34, 37, 62)
    lunge = attack * pulse(14, 26, 44, 63)
    launch = attack * pulse(26, 34, 34, 49)
    win = action == "Victory"
    read = win * pulse(0, 33, 69, 93)
    raisebook = win * pulse(34, 55, 67, 92)
    recoil = (action == "Hit") * pulse(0, 5, 7, 19)
    fall = beat("Yield", 0.014, 0.735)
    bow = beat("Yield", 0.405, 0.947)
    wave = sin(2 * r) * step
    q = Q(Z, 0.106 * walk + 0.129 * load - 0.138 * strike) @ Q(
        X, 0.054 * lunge + 0.061 * fall
    )
    sq = Q(
        X,
        0.094 * strike
        + 0.122 * read
        - 0.188 * raisebook
        + 0.471 * bow
        - 0.211 * recoil
        - 0.031 * idle,
    ) @ Q(Z, -0.157 * walk - 0.233 * strike + 0.146 * load + 0.172 * recoil)
    shift = V(
        (
            0.027 * walk - 0.049 * lunge,
            -0.139 * lunge + 0.079 * recoil - 0.069 * fall,
            -0.049 * walk * walk
            - 0.027 * step
            - 0.113 * lunge
            - 0.063 * recoil
            - 0.356 * fall
            - 0.011 * idle,
        )
    )
    key("Body", q, shift)
    key("Spine", sq)
    key(
        "Head",
        Q(
            Z,
            0.126 * idle
            - 0.218 * load
            + 0.221 * strike
            - 0.116 * read
            - 0.296 * recoil
            + 0.171 * bow,
        )
        @ Q(
            X,
            0.248 * read
            - 0.28 * raisebook
            + 0.152 * load
            - 0.093 * strike
            - 0.11 * recoil
            + 0.224 * bow
            + 0.043 * wave,
        ),
    )
    key(
        "Pouch",
        Q(
            X,
            0.176 * walk - 0.247 * lunge + 0.123 * recoil + 0.036 * idle + 0.068 * read,
        ),
    )
    key(
        "Tabs",
        Q(
            X,
            -0.19 * abs(walk)
            - 0.178 * strike
            - 0.549 * fall
            - 0.109 * recoil
            - 0.051 * read
            + 0.036 * idle,
        ),
    )
    for j in range(3):
        key(
            f"Seal.{j}",
            Q(
                X,
                -0.338 * walk
                - 0.349 * load
                - 0.129 * flare
                - 0.521 * fall
                + 0.126 * recoil
                + 0.056 * idle,
            )
            @ Q(Y, 0.11 * wave + 0.01 * j - 0.243 * strike + 0.107 * read),
        )
    for s in (-1, 1):
        h = str(s)
        key(
            "Cape." + h,
            Q(
                Y,
                -s
                * (
                    0.096 * strike
                    + 0.121 * recoil
                    + 0.173 * raisebook
                    + 0.089 * load
                    + 0.063 * s * walk
                ),
            )
            @ Q(X, -0.116 * openbook - 0.041 * s * walk - 0.074 * read + 0.067 * bow),
        )
        key(
            "Tail." + h,
            Q(
                X,
                0.173 * step
                + 0.123 * walk * s
                + 0.156 * lunge
                + 0.658 * fall
                + 0.114 * recoil
                + 0.044 * read
                - 0.034 * idle,
            )
            @ Q(Y, -s * (0.197 * fall + 0.113 * lunge + 0.069 * wave)),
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

        lead = s < 0
        goal = legs[s][-1] + V(
            (
                s * (0.029 * lunge + 0.044 * fall),
                0.156 * s * stride
                + (-0.302 * lunge - 0.201 * fall if lead else 0.308 * fall),
                0.119 * max(0, s * walk) ** 2
                + (
                    0.092 * attack * (pulse(14, 19, 20, 26) + pulse(44, 52, 55, 63))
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
            -Y + s * X * (0.149 + 0.169 * fall),
        )
        wrist = arms[s][-1]
        home = root + shift + q @ (spine - root + sq @ (wrist - spine))
        if s < 0:
            goal = home + V(
                (
                    -0.137 * recoil,
                    -0.156 * walk - 0.023 * idle - 0.138 * bow,
                    0.061 * recoil + 0.048 * abs(walk),
                )
            )
            goal = goal.lerp(V((-0.161, -0.392, 1.551)), load)
            goal = goal.lerp(V((-0.119, -0.606, 1.475)), flare)
            goal += V(
                (
                    0.116 * strike - 0.088 * launch,
                    -0.184 * strike,
                    0.176 * strike - 0.173 * launch,
                )
            )
            goal = goal.lerp(V((-0.213, -0.416, 1.266 + 0.261 * raisebook)), read)
            orient = (
                Q(Z, 0.804 * load + 0.711 * flare + 0.514 * read - 0.358 * strike)
                @ Q(
                    X,
                    -0.717 * load
                    - 0.681 * flare
                    - 0.418 * read
                    - 0.328 * walk
                    - 0.436 * recoil
                    - 0.277 * fall,
                )
                @ Q(Y, -0.024 * idle + 0.342 * strike)
            )
            orient = q @ sq @ orient
        else:
            goal = home + V(
                (
                    0.089 * recoil,
                    0.051 * walk - 0.027 * idle - 0.211 * bow,
                    0.021 * idle + 0.084 * recoil,
                )
            )
            goal = goal.lerp(V((0.278, -0.427, 1.371)), openbook)
            goal = goal.lerp(V((0.34, -0.503, 1.143)), strike)
            goal = goal.lerp(V((0.271, -0.406, 1.384 + 0.291 * raisebook)), read)
            orient = (
                q
                @ sq
                @ Q(
                    X,
                    -0.214 * openbook
                    + 0.221 * strike
                    + 0.137 * read
                    - 0.181 * bow
                    + 0.046 * idle,
                )
                @ Q(
                    Y,
                    0.317 * openbook
                    + 0.274 * read
                    - 0.311 * raisebook
                    + 0.081 * walk
                    - 0.212 * recoil,
                )
            )
        position = reach(
            arms[s],
            "Sleeve.",
            "Forearm.",
            "Hand.",
            goal,
            orient,
            0.791 * s * X - Z + 0.591 * Y,
            True,
        )
        if s < 0:
            tip = position + orient @ (pen + axis * 1.053 - wrist)
        for j in range(5):
            key(
                f"Finger.{h}.{j}",
                Q(
                    Y,
                    s
                    * (
                        0.073 * recoil
                        - 0.073 * bow
                        + 0.046 * idle
                        + 0.036 * walk
                        + 0.071 * read
                        - 0.064 * openbook
                    )
                    * (j < 3),
                ),
            )
    key("Cover", Q(tilt @ Z, 2.129 * openbook + 1.886 * read - 0.631 * raisebook))
    stamp = tip.lerp(V((0, -1.813, 1.208)), launch)
    key(
        "Entry",
        q.inverted() @ Q(Y, r * 2),
        q.inverted() @ (stamp - root - shift) - (origin - root),
    )
    size = 0.001 + attack * pulse(20, 33, 35, 45) + 0.421 * win * pulse(19, 33, 41, 54)
    mark = rig.pose.bones["Entry"]
    mark.scale = V((size,) * 3)
    mark.keyframe_insert("scale", frame=round(t * f))
    for j in range(6):
        key(
            f"Ember.{j}",
            Q(Y, r * (1 if j % 2 else -1)),
            Q(Y, j * tau / 6) @ X * (0.149 * attack * pulse(33, 42, 43, 54)),
        )


bake(rig, tuple(counts.values()), pose)
