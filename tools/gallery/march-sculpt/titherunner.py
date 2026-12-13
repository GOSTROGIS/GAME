"""Grave Tithe Runner, The Grave Tithe. Blender 4.3 -- original.glb model.glb."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "def51f8bf58f5bdf3d8369466710a49080c0a05c954d0a8d9f8c064dea18e7ee"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
assert old.data.bones["upper_arm.R"] and old.data.bones["hand.L"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Grave Tithe Runner"
joints = rig.data.edit_bones
joints.remove(joints[0])
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(9176)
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
head = V((0, -0.059, 1.968))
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


# The near cheek is the best source for the complexion. Sample that side
# in portrait units, reconstructing the far cheek and both ears by hand.
import numpy as np

painting = (
    Path(__file__).resolve().parents[3] / "assets/characters/grave-tithe-runner-v2.png"
)
assert (
    hashlib.sha256(painting.read_bytes()).hexdigest()
    == "5a5adc892cee507d202af714bd791c06d21acbb60ccea0278b50fdbf396cb400"
)
photo = bpy.data.images.load(str(painting))
pixels = np.empty(len(photo.pixels), dtype=np.float32)
photo.pixels.foreach_get(pixels)
pixels = pixels.reshape(photo.size[1], photo.size[0], 4)[::-1, :, :3]


def pigment(x, z):
    # The painting turns the head 16 degrees toward the left shoulder.
    xp = 429 + (311 - 0.906 * abs(x) - 0.00119 * x * x - 0.03 * z) / 3
    yp = 31 + (341 - z - 0.029 * abs(x)) / 3
    i, j = int(xp), int(yp)
    return tuple(
        (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
        + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i)) * (yp - j)
    )


mm = 0.000463


def pt(x, y, z):
    return head + mm * V((x, y, z))


skin = (0.266, 0.157, 0.111)
profiles = [
    (-271, 0.5, -182, 0.5),
    (-258, 51, -154, 61),
    (-235, 103, -111, 108),
    (-207, 144, -71, 141),
    (-168, 161, -43, 165),
    (-126, 167, -24, 193),
    (-76, 178, -9, 202),
    (-43, 189, 1, 211),
    (0, 189, 11, 217),
    (49, 188, 14, 217),
    (119, 191, 21, 222),
    (174, 172, 21, 206),
    (236, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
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
    f = -17 * g(x - 111, z + 55, 63, 46) + 9 * g(x - 132, z + 129, 39, 46)
    f += 22 * g(x - 77, z - 3, 51, 31) - 14 * g(x - 64, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        16 * g(x, z - 16, 22, 69)
        + 36 * g(x, z + 38, 27, 52)
        + 34 * g(x, z + 72, 33, 27)
    )
    f -= 21 * g(x - 29, z + 81, 16, 19) + 19 * g(x, z + 91, 18, 14)
    f += 3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 16 * g(x, z + 159, 73, 41) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 238, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 2 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.61 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


def skinpoint(u, v):
    z = -271 + 554 * u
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
        * fade(z, -267, -232)
        * fade(z, 198, 161)
        * fade(abs(x), 183, 137)
    )
    return mix(
        shade(skin, 0.597 + 0.079 * cos(9 * v + u * 3)),
        shade(pigment(x, z), 0.607),
        exposed,
    )


bind("Head")
first = len(points)
shell(149, 127, skinpoint, complexion, 0, False, 0.051)
for s in (-1, 1):

    def aperture(u, v):
        x = 29 + 96 * u
        z = 5 * u - 6 + sin(pi * u) * (-14 + 35 * v)
        return facepos(
            s * x, z, 1.753 + 11 * sin(pi * u) * (0.811 + 0.247 * sin(v * pi))
        )

    def gaze(u, v):
        x, y, z = (aperture(u, v) - head) / mm
        d = ((abs(x) - 78 - s * 4) ** 2 + (z - 1) ** 2) ** 0.5
        if d < 9:
            return black
        if d < 16:
            return (0.04, 0.021, 0.013)
        if d < 17.9:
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
            return mix(flesh, pigment(x, z), 0.393 + 0.411 * v)

        shell(8, 24, cover, tone, 0, (s > 0) == bool(k))
        trim(
            lambda t: aperture(t, k) - Y * 0.0007,
            0.00136 if k else 0.00067,
            dark if k else flesh,
            27,
        )
    bead(aperture(0.473 + 0.039 * s, 0.669) - Y * 0.0008, 0.0017, wax, 2, 8)
    for j in range(19):
        x = 21 + j * 5.9
        z = 33 + 14 * sin(0.99 * j * pi / 18)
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
    p = facepos(s * 29, -88, 1)
    oval(p, X * 0.0064, Z * 0.0026, Y * 0.0019, dark, 0, 12, 5)
    ear = pt(s * 181, -4, -56)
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


def mouth(u, v, k):
    x = 129 * u - 65
    z = (
        -159
        - 6 * abs(2 * u - 1)
        + sin(pi * u) * ((20 if k else -24) * v + 2.46 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))


for k in (0, 1):

    def tone(u, v):
        x, y, z = (mouth(u, v, k) - head) / mm
        return mix((0.145, 0.041, 0.028), pigment(x, z), 0.233 + 0.694 * v)

    shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)
# Short brown crop, lifted at the crown with a diagonal fringe.
hair = (0.016, 0.011, 0.008)
lock = (0.046, 0.029, 0.016)
russet = (0.099, 0.059, 0.027)


def cap(a, t):
    theta = (1.674 - 0.826 * cos(a) + 0.101 * cos(2 * a) - 0.045 * sin(5 * a)) * t
    return pt(
        221 * sin(theta) * sin(a), 21 - 263 * sin(theta) * cos(a), 301 * cos(theta)
    )


shell(63, 26, lambda u, v: cap(tau * v, u), hair, 0, True)
for j in range(111):
    a = tau * j / 111
    start = rand(0.016, 0.356)
    end = rand(0.899, 1.083)
    ps = [cap(a, start).lerp(head, 0.269)]
    for k in range(8):
        f = k / 7
        b = a + (0.79 * cos(a) - 0.219 * sin(a)) * (1 - f) + 0.141 * sin(pi * 2 * f + a)
        ps.append(cap(b, start + (end - start) * f).lerp(head, -rand(0.016, 0.086)))
    ps[-1] -= 0.006 * Z
    strand(ps, rand(0.0049, 0.0091), vary(hair, 0.442), 14, 5)
    for k in range(2):
        strand(
            [p.lerp(head, -rand(0.023, 0.066)) for p in ps],
            rand(0.00061, 0.00166),
            vary(lock if k else russet, 0.547),
            12,
            4,
        )
for s in (-1, 1):
    for j in range(13):
        f = j / 12
        ps = [
            pt(x * s + rand(-7, 7), y + rand(-9, 9), z + rand(-18, 18))
            for x, y, z in [
                (154, -73, 126),
                (183, -117, 77),
                (198, -68 - f * 31, -14),
                (177, -51 - f * 53, -114),
            ]
        ]
        strand(ps, rand(0.0017, 0.0051), vary(lock, 0.556), 11, 5)
    for j in range(8):
        ps = [
            pt(x * s, y + rand(-14, 14), z + rand(-26, 26))
            for x, y, z in [
                (143, 111, 44),
                (178, 167, 16),
                (142, 166, -119),
                (133, 116, -196),
            ]
        ]
        strand(ps, rand(0.0031, 0.0099), vary(hair, 0.519), 11, 5)
for j in range(41):
    f = j / 40
    ps = [
        pt(x + rand(-16, 16), y + rand(-14, 14), z + rand(-19, 19))
        for x, y, z in [
            (87, 76, 228),
            (104, 41, 296),
            (78 - 126 * f, -37, 303),
            (87 - 184 * f, -133, 248),
            (67 - 188 * f, -183, 201 - 43 * f),
            (26 - 178 * f, -199 + 57 * f, 139 - 53 * f),
        ]
    ]
    strand(ps, rand(0.0047, 0.0073), vary(hair, 0.41), 15, 6)
    for k in range(2):
        strand(
            [p.lerp(head, -rand(0.011, 0.069)) for p in ps],
            rand(0.00073, 0.00141),
            vary(lock if k else russet, 0.61),
            14,
            4,
        )
for s in (-1, 1):
    for j in range(19):
        f = j / 18
        ps = [
            pt(s * x + rand(-9, 9), y + rand(-14, 14), z + rand(-13, 13))
            for x, y, z in [
                (111, -91, 193),
                (143, -161, 145),
                (174, -119, 74),
                (194, -73, 21 - 81 * f),
                (181, -66, -43 - 56 * f),
            ]
        ]
        strand(ps, rand(0.001, 0.0033), vary(lock if j % 3 else russet), 12, 4)
for j in range(15):
    f = j / 14
    ps = [
        pt(x - 68 * f, y + rand(-9, 9), z + rand(-12, 12))
        for x, y, z in [
            (75, -89, 253),
            (39, -183, 211),
            (11, -206, 151),
            (-43, -198, 118),
            (-73, -184, 81 - 31 * f),
        ]
    ]
    strand(ps, rand(0.00073, 0.0021), vary(lock, 0.753), 12, 4)
turn = Q(Z, 0.292) @ Q(X, -0.037) @ Q(Y, -0.016)
for j in range(first, len(points)):
    points[j] = head + turn @ (points[j] - head)
calf = (0.081, 0.039, 0.021)
coat = (0.021, 0.019, 0.018)
leather = (0.043, 0.028, 0.019)


def oily(u, v):
    return shade(
        leather,
        0.978
        + 0.231 * sin(52 * u - 12 * v)
        + 0.247 * cos(53 * v + 11 * u)
        + 0.149 * sin(75 * u - 62 * v),
    )


bind("Spine")
loft(
    [
        (0, 0, 1.672, 0.104, 0.091),
        (0, -0.026, 1.807, 0.081, 0.073),
        (0, -0.039, 1.918, 0.079, 0.077),
        (0, -0.043, 1.951, 0.088, 0.069),
    ],
    lambda u, v: shade(skin, 0.691 + 0.118 * sin(15 * v + u)),
    0,
    31,
    15,
    0.0021,
)
waistcoat = loft(
    [
        (0, 0, 1.179, 0.16, 0.136),
        (0, 0.004, 1.289, 0.161, 0.131),
        (0, 0, 1.511, 0.19, 0.148),
        (0, 0, 1.659, 0.212, 0.148),
        (0, 0, 1.737, 0.148, 0.121),
        (0, 0, 1.772, 0.093, 0.087),
    ],
    grain,
    0,
    41,
    27,
    0.0033,
)
for v in (-0.017, 0.017, 0.134, -0.134):
    trim(lambda u: waistcoat(u, v), 0.0031, leather, 22)
for i in range(9):
    medallion(waistcoat(0.131 + 0.079 * i, 0), -Y, 0.0084, brass)
for j in range(4):

    def neckerchief(u, v):
        a = tau * u
        r = 0.086 + 0.021 * cos(tau * v) + 0.008 * j + 0.008 * sin(7 * a + 2 * j)
        return V(
            (
                r * sin(a),
                -0.026 - r * cos(a),
                1.814
                - 0.014 * j
                + 0.021 * sin(tau * v)
                - 0.043 * cos(a)
                + 0.031 * sin(a) * (-1) ** j,
            )
        )

    shell(9, 46, neckerchief, grain, 0, True)
    trim(lambda t: neckerchief(t, 0.12), 0.0022, collar, 39)
for s in (-1, 1):

    def welt(u, v):
        a = s * (0.514 + 0.224 * u + (pi - 0.472 - 0.224 * u) * v)
        x, y, z, w, d = [
            spline(vals, u)
            for vals in zip(
                (0, 0.003, 1.711, 0.187, 0.132),
                (0, 0.013, 1.601, 0.217, 0.169),
                (0, 0.013, 1.389, 0.195, 0.163),
                (0, 0.016, 1.162, 0.178, 0.139),
            )
        ]
        r = 0.006 * sin(13 * a + 4 * u)
        return V((sin(a) * (w + r), y - cos(a) * (d + r), z))

    shell(32, 21, welt, oily, 1, s > 0, 0.36)
    trim(lambda u: welt(u, 0), 0.005, leather, 27)
    stitches(lambda u: welt(u, 0.023), 24, 0.0016, brown)

    def lapel(u, v):
        ps = [
            V((s * x, y, z))
            for x, y, z in [
                (0.124, 0.119, 1.832),
                (0.147, 0.033, 1.886),
                (0.123, -0.118, 1.803),
                (0.064, -0.167, 1.652),
                (0.021, -0.161, 1.556),
            ]
        ]
        return spline(ps, u) + (v - 0.5) * V((s * 0.085, -0.029, 0.054))

    shell(6, 22, lapel, oily, 1, s > 0, 0.31)
    for i in (0, 1):
        trim(lambda t: lapel(t, i), 0.0048, leather, 21)
    stitches(lambda t: lapel(t, 0.928), 33, 0.0015, brown)
    medallion(lapel(0.577, 0.714), -Y, 0.014, brass)
# High collar and the rounded back yoke. No ridge along the spine.
rust = (0.161, 0.022, 0.009)
pewter = (0.059, 0.046, 0.03)


def patina(u, v):
    return shade(
        pewter, 0.822 + 0.16 * sin(31 * u + 6 * v) + 0.17 * cos(17 * u + 56 * v)
    )


def collarwall(u, v):
    t = 0.961 + v * (tau - 1.922)
    r = 0.121 + 0.032 * u + 0.009 * cos(5 * t - u)
    return V(
        (
            r * sin(t),
            -0.011 - r * cos(t),
            1.706 + 0.156 * u - 0.043 * cos(t) + 0.012 * sin(3 * t + u),
        )
    )


shell(39, 14, collarwall, oily, 1, False, 0.319)
trim(lambda v: collarwall(1, v), 0.0053, calf, 42)
stitches(lambda v: collarwall(0.947, v), 43, 0.00163, brown)
for s in (-1, 1):

    def straps(u, v):
        d = sin(pi * u)
        return V(
            (
                s * (0.154 - 0.353 * u) + 0.054 * (v - 0.5),
                -0.162 - 0.047 * d - 0.019 * (s > 0),
                1.746 - 0.411 * u - 0.041 * s * (v - 0.5),
            )
        )

    shell(7, 22, straps, hide, 1, True, 0.35)
    for i in (0, 1):
        trim(lambda t: straps(t, i), 0.0048, calf, 23)
        stitches(lambda t: straps(t, 0.093 + 0.816 * i), 29, 0.0014, brown)
    ring(
        straps(0.29, 0.48),
        X * 0.027 - 0.031 * s * Z,
        X * 0.033 + 0.026 * s * Z,
        0.0039,
        brass,
        4,
        6,
    )

    def harness(u, v):
        p = spline(
            [
                V((0.149 * s, -0.159, 1.624)),
                V((0.142 * s, -0.136, 1.742)),
                V((0.147 * s, 0.016, 1.786)),
                V((0.138 * s, 0.179, 1.71)),
                V((-0.145 * s, 0.218, 1.311)),
            ],
            u,
        )
        return (
            p
            + V((0.058, 0.014 * s, -0.021 * s)) * (v - 0.5)
            + (0.016 * s * Y * sin(2 * pi * u))
        )

    shell(7, 28, harness, hide, 1, s > 0)
    for i in (0, 1):
        trim(lambda t: harness(t, i), 0.0043, leather, 31)
        stitches(lambda t: harness(t, 0.098 + 0.806 * i), 43, 0.00122, brown)
    studs(lambda t: harness(0.12 + 0.443 * t, 0.53), 9, 0.0048, brass)


def receipt(p, w, h):
    def paper(u, v):
        return (
            p
            + X * ((v - 0.5) * w + 0.017 * u)
            + Z * (u - 0.5) * h
            + Y * (0.0047 * sin(6 * u - 3 * v) + 0.006 * sin(6 * v))
        )

    shell(
        9,
        13,
        paper,
        lambda u, v: shade(bone, 0.789 + 0.157 * sin(17 * u - 3 * v)),
        0,
        False,
        0.22,
    )
    for k in (0, 1):
        trim(lambda t: paper(t, k), 0.0024, brown, 12)
        trim(lambda t: paper(k, t), 0.0024, brown, 10)
    for j in range(5):
        y = 0.19 + 0.113 * j
        line(
            [
                paper(y, 0.124) - 0.002 * Y,
                paper(y + 0.047, 0.351) - 0.002 * Y,
                paper(y, 0.849) - 0.002 * Y,
            ],
            0.0016,
            calf,
            0,
            7,
            4,
        )
    seal = paper(0.819, 0.52) - Y * 0.006
    oval(seal, 0.019 * X, 0.009 * Y, 0.018 * Z, rust, 0, 13, 5)
    ring(seal - 0.007 * Y, X * 0.012, Z * 0.012, 0.0024, calf, 13, 5)
    for s in (-1, 1):
        leaf(seal - 0.011 * Y, V((s * 0.01, 0, -0.022)), 0.0026, -Y, brass)


pivot = V((0.092, -0.189, 1.723))
hinge("Credential", pivot, "Spine")
receipt(pivot - 0.076 * Z - 0.054 * Y, 0.091, 0.119)
rod(pivot, pivot - 0.026 * Z - 0.059 * Y, 0.0072, leather)
medallion(pivot - 0.028 * Z - 0.061 * Y, -Y, 0.0178, brass)
hinge("Warrant", V((-0.031, -0.229, 1.418)), "Spine")
receipt(V((-0.031, -0.241, 1.317)), 0.094, 0.122)
rod(V((-0.031, -0.229, 1.418)), V((-0.028, -0.246, 1.368)), 0.005, brass)
ring(V((-0.031, -0.233, 1.421)), 0.03 * X, 0.03 * Z, 0.0048, calf)
oval(V((-0.031, -0.239, 1.421)), 0.026 * X, 0.011 * Y, 0.026 * Z, rust)
medallion(V((-0.031, -0.249, 1.421)), -Y, 0.016, brass)


# Independent satchels. Each has a box gusset, folded flap, buckle and
# strap keeper. The lower secure pouch holds the runner's stamped writ.
def pouch(p, w, h, d):
    def box(u, v):
        a = tau * v

        def square(t):
            return (1 if t >= 0 else -1) * abs(t) ** 0.347

        t = abs(sin(pi * u)) ** 0.399
        return p + V(
            (square(sin(a)) * w * t, -square(cos(a)) * d * t, square(-cos(pi * u)) * h)
        )

    shell(32, 19, box, hide, 1, False, 0.392)
    for k in (-1, 1):
        trim(lambda u: box(u, 0.141 * k), 0.0039, calf, 22)
        stitches(lambda u: box(u, 0.162 * k), 19, 0.0014, brown)

    def flap(u, v):
        return p + V(
            (
                (2 * v - 1) * (0.983 - 0.142 * u**5) * w,
                -d * (0.394 + 0.826 * sin(u * pi * 0.662)),
                h * (1.103 - 1.129 * u - 0.298 * u * sin(pi * v)),
            )
        )

    shell(14, 12, flap, oily, 1, True, 0.431)
    trim(lambda v: flap(1, v), 0.0047, calf, 17)
    stitches(lambda v: flap(0.926, v), 19, 0.0013, brown)
    for i in (0, 1):
        trim(lambda t: flap(t, i), 0.0046, calf, 14)
    q = flap(0.753, 0.5) - 0.007 * Y
    rod(q + Z * 0.049, q - Z * 0.054, 0.012, calf, 1, 6, 7)
    ring(
        q - 0.011 * Y, 0.018 * X + 0.017 * Z, 0.018 * X - 0.017 * Z, 0.0037, brass, 4, 5
    )
    bead(q - 0.041 * Z - 0.012 * Y, 0.0047, gilt, 3)


bind("Body")
loft(
    [
        (0, 0.008, 1.018, 0.169, 0.131),
        (0, 0.004, 1.169, 0.184, 0.141),
        (0, 0, 1.313, 0.147, 0.122),
    ],
    grain,
    0,
    31,
    12,
    0.003,
)
for j in range(3):

    def belt(u, v):
        t = tau * v
        return V(
            (
                0.201 * sin(t),
                0.018 - 0.193 * cos(t),
                1.084 + 0.064 * j + 0.062 * u + 0.044 * sin(t + j * 2),
            )
        )

    shell(39, 6, belt, hide, 1)
    for k in (0, 1):
        trim(lambda t: belt(k, t), 0.0046, calf, 37)
    studs(lambda t: belt(0.471, t), 23, 0.0049, brass)
    ring(
        belt(0.5, -0.043 * j) - Y * 0.007,
        0.028 * X + 0.029 * Z,
        0.034 * X - 0.019 * Z,
        0.004,
        brass,
        4,
        5,
    )
hinge("Bag", V((0.193, -0.107, 1.257)))
pouch(V((0.218, -0.127, 1.161)), 0.083, 0.069, 0.049)
hinge("Packet", V((0.204, -0.133, 1.088)))
pouch(V((0.234, -0.142, 0.982)), 0.096, 0.073, 0.047)
receipt(V((0.254, -0.213, 1.006)), 0.063, 0.101)
hinge("Purse", V((-0.184, -0.086, 1.127)))
pouch(V((-0.204, -0.101, 1.014)), 0.063, 0.097, 0.043)
hinge("Keys", V((0.126, -0.169, 1.12)))
p = V((0.146, -0.191, 0.989))
ring(p, 0.059 * X, 0.061 * Z, 0.0051, brass)
for j in range(6):
    ring(
        p + V((-0.019, -0.005, 0.061 + 0.012 * j)),
        0.009 * X,
        0.012 * Z,
        0.0026,
        brass,
        12,
        4,
    )
for j in range(3):
    q = p + V((-0.041 + j * 0.024, -0.009, -0.051))
    ring(q, 0.011 * X, 0.015 * Z, 0.0029, brass, 13, 5)
    rod(q, q - Z * (0.073 + 0.012 * j), 0.0048, brass, 3)
    for k in range(2):
        r = q - Z * (0.063 + 0.012 * j + 0.011 * k)
        rod(r, r + 0.013 * X, 0.0039, brass, 3, 3, 5)
for s in (-1, 1):
    hinge("Tail." + str(s), V((0.151 * s, 0.014, 1.142)))

    def hem(u, v):
        a = s * (0.901 + 2.296 * v + 0.187 * u)
        w = 0.197 + 0.121 * u + 0.014 * sin(19 * v + u * 4)
        return V(
            (
                w * sin(a),
                0.009 + 0.141 * u - (0.161 + 0.117 * u) * cos(a),
                1.197
                - (0.635 + 0.128 * v + 0.044 * sin(11 * v) + 0.018 * cos(27 * v)) * u,
            )
        )

    shell(41, 24, hem, oily, 1, s > 0, 0.374)
    trim(lambda t: hem(1, t), 0.006, calf, 42)
    stitches(lambda t: hem(0.971, t), 47, 0.00156, brown)
    trim(lambda t: hem(t, 0), 0.007, calf, 27)
    stitches(lambda t: hem(t, 0.017), 39, 0.0015, brown)
hinge("Tabard", V((0, -0.146, 1.117)))


def tabard(u, v):
    return V(
        (
            0.223 * (v - 0.5) + 0.014 * sin(7 * v - 3 * u),
            -0.161 - 0.096 * u + 0.013 * sin(23 * v + u) + 0.008 * cos(51 * v - 2 * u),
            1.127 - u * (0.564 + 0.035 * sin(4 * v) + 0.016 * cos(21 * v)),
        )
    )


shell(32, 24, tabard, grain, 0, True, 0.321)
for j in range(32):
    v = rand(0, 1)
    p = tabard(1, v)
    strand(
        [tabard(0.941, v), p, p + V((rand(-0.011, 0.011), 0.008, -rand(0.006, 0.041)))],
        rand(0.0012, 0.0048),
        vary(coal),
        6,
        4,
    )
bind("Spine")
for j in range(3):

    def scarf(u, v):
        t = tau * u
        r = 0.09 + 0.012 * j + 0.017 * cos(tau * v)
        return V(
            (
                r * sin(t),
                -0.029 - r * cos(t),
                1.841
                - 0.021 * j
                + 0.018 * sin(tau * v)
                - 0.038 * cos(t)
                + 0.029 * sin(t + j),
            )
        )

    shell(9, 41, scarf, grain, 0, True)
    trim(lambda t: scarf(t, 0.119), 0.0022, collar, 38)


def nape(u, v):
    return V(
        (
            0.213 * (v - 0.5),
            0.167 + 0.022 * u + 0.011 * sin(pi * v),
            1.693 - 0.464 * u - 0.017 * sin(tau * v),
        )
    )


shell(11, 18, nape, oily, 1)
trim(lambda t: nape(t, 0.531), 0.0048, calf, 23)
stitches(lambda t: nape(t, 0.562), 31, 0.0014, brown)
# Buckled calf-high boots, rolled soles and pleats below the open tails.
legs = {}
for s in (-1, 1):
    h = str(s)
    hip = V((s * 0.109, 0.003, 1.122))
    knee = V((s * 0.132, s * 0.045 - 0.044, 0.596))
    ankle = V((s * 0.151, s * 0.052, 0.129))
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
    if s > 0:
        p = hip.lerp(knee, 0.229) - 0.101 * Y
        q = knee + 0.091 * Z + 0.057 * X - 0.11 * Y
        rod(p, q, 0.037, calf, 1, 19, 8)
        for u in (0.097, 0.692, 0.933):
            ring(p.lerp(q, u), 0.037 * X, 0.037 * Y, 0.0042, brass, 14, 4)
        bead(q, 0.035, leather, 0)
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
    for i in range(5):
        v = 0.116 + i * 0.164
        trim(lambda t: boot(v + 0.087 * sin(tau * t + 0.841 * i), t), 0.009, calf, 29)
        if i % 2 == 1:
            medallion(boot(v, 0.225 * s), s * X, 0.013, brass)
    if s > 0:
        for u in (0.39, 0.51, 0.669):
            trim(lambda t: breeches(u + 0.013 * sin(tau * t), t), 0.008, leather, 27)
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
arms = {}
for s in (-1, 1):
    h = str(s)
    a = V((s * 0.229, -0.006, 1.678))
    b = V((0.301, 0.021, 1.351)) if s == 1 else V((-0.304, 0.026, 1.339))
    c = V((0.352, -0.118, 1.051)) if s == 1 else V((-0.33, -0.259, 1.231))
    arms[s] = a, b, c
    hinge("Sleeve." + h, a, "Spine")
    oval(a, X * 0.074, Y * 0.074, Z * 0.074, grain)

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

    upper = sleeve(a, b, 0.075, grain)

    # The credential side wears one broad riveted shoulder. The other
    # shows the actual sleeve seam beneath its narrow leather guard.
    def guard(u, v):
        a = tau * v
        t = 0.019 + 1.734 * u
        r = 0.122 - 0.039 * (s < 0) + 0.008 * u
        return a0 + V(
            (
                r * sin(t) * sin(a) + 0.031 * s * u,
                -r * sin(t) * cos(a),
                r * cos(t) + 0.011,
            )
        )

    a0 = a
    shell(28, 13, guard, patina if s > 0 else hide, 3 if s > 0 else 1, True, 0.327)
    trim(lambda v: guard(0.97, v), 0.0053, calf, 28)
    if s > 0:
        studs(lambda v: guard(0.893, v), 17, 0.0042, brass)
        for v in (0.071, 0.196, 0.297, 0.441):
            trim(lambda t: guard(t, v), 0.0036, brass, 15)
        for i in range(8):
            t = (i + 0.368) / 8
            line(
                [guard(0.357, t), guard(0.51, t + 0.021), guard(0.614, t + 0.039)],
                0.0013,
                brass,
                3,
                6,
                4,
            )
    oval(b, 0.074 * X, 0.068 * Y, 0.071 * Z, grain)
    hinge("Forearm." + h, b, "Sleeve." + h)
    fore = sleeve(b, c, 0.074, grain)

    def cuff(u, v):
        p = fore(0.233 + 0.741 * u, v)
        return p.lerp(b.lerp(c, 0.233 + 0.741 * u), -0.127 + 0.191 * u**4)

    shell(29, 16, cuff, hide, 1, True, 0.382)
    for j in (0.026, 0.113, 0.891, 0.966):
        trim(lambda t: cuff(j, t), 0.0048, calf, 28)
    trim(lambda t: cuff(t, s * 0.223), 0.005, calf, 17)
    studs(lambda t: cuff(t, s * 0.223), 5, 0.006, brass)
    stitches(lambda t: cuff(t, s * 0.239), 17, 0.00132, brown)
    shell(23, 4, lambda u, v: c.lerp(cuff(1, v), u), collar, 0)
    oval(c, 0.042 * X, 0.041 * Y, 0.043 * Z, skin, 0, 15, 9)
    for j in range(4):
        trim(
            lambda t: cuff(0.17 + 0.196 * j + 0.056 * sin(tau * t), t), 0.0076, calf, 28
        )
    hinge("Hand." + h, c, "Forearm." + h)
    grip = V((0.338, -0.18, 0.967)) if s > 0 else V((-0.361, -0.331, 1.233))
    if s < 0:
        hook = grip
    d = (grip - c).normalized()
    side = d.cross(X).normalized()
    palm = grip - d * 0.016 + X * 0.016 * s
    path = [
        c - 0.039 * d,
        c,
        palm - 0.023 * d,
        palm,
        palm + 0.016 * d,
        palm + 0.031 * d,
        palm + 0.038 * d,
    ]

    def hand(u, v):
        w = spline([0.029, 0.038, 0.046, 0.052, 0.051, 0.041, 0.001], u)
        k = spline([0.031, 0.034, 0.027, 0.021, 0.018, 0.011, 0.001], u)
        return spline(path, u) + w * side * cos(tau * v) + k * X * sin(tau * v)

    shell(
        23,
        17,
        hand,
        lambda u, v: shade(skin, 0.836 + 0.116 * cos(13 * v + 4 * u)),
        0,
        True,
    )
    shell(
        23, 12, lambda u, v: hand(0.789 * u, v).lerp(palm, -0.103), hide, 1, True, 0.39
    )
    trim(lambda v: hand(0.781, v).lerp(palm, -0.111), 0.0032, leather, 22)
    for j in range(2):
        trim(
            lambda v: hand(0.288 + 0.159 * j + 0.114 * cos(tau * v), v).lerp(
                palm, -0.136
            ),
            0.0046,
            calf,
            21,
        )
    stitches(lambda t: hand(0.711, t).lerp(palm, -0.128), 16, 0.00131, brown)
    for i in range(5):
        if i < 4:
            p = grip + (1.5 - i) * side * 0.023
            if s == 1:
                curl = 1 - 0.081 * i
                path = [
                    p + V((x, -0.01 + 0.005 * i, z * curl))
                    for x, z in [
                        (0.021, 0.003),
                        (0.019, -0.027),
                        (0.009, -0.064),
                        (-0.016, -0.089),
                        (-0.038, -0.091),
                    ]
                ]
            else:
                path = [
                    p + X * (s * x) + d * y + side * z
                    for x, y, z in [
                        (0.031, 0.002, 0),
                        (0.03, 0.024, 0.001),
                        (0.003, 0.037, 0.002),
                        (-0.022, 0.031, 0.004),
                        (-0.029, 0.005, 0.005),
                    ]
                ]
            line(
                [
                    c - 0.011 * d + 0.032 * s * X,
                    p - 0.027 * d + 0.036 * s * X,
                    path[0] + s * 0.013 * X,
                ],
                0.0027,
                mix(skin, flesh, 0.311),
                0,
                8,
                5,
            )
        elif s == 1:
            path = [
                grip + V(p)
                for p in [
                    (-0.004, -0.024, 0.034),
                    (-0.018, -0.048, 0.014),
                    (-0.027, -0.065, -0.007),
                    (-0.035, -0.077, -0.021),
                ]
            ]
        else:
            path = [
                grip + X * (s * x) + d * y + side * z
                for x, y, z in [
                    (0.009, -0.021, 0.028),
                    (-0.009, -0.018, 0.041),
                    (-0.021, 0.006, 0.049),
                    (-0.027, 0.022, 0.031),
                    (-0.023, 0.021, 0.012),
                ]
            ]
        hinge(f"Finger.{h}.{i}", path[0], "Hand." + h)
        r = 0.0167 if i == 4 else 0.0142 - 0.00069 * i
        ps = [palm.lerp(path[0], 0.37)] + path
        pipe(
            lambda t: spline(ps, t),
            lambda u: r * (1.129 - 0.309 * u + 0.083 * cos(8 * pi * u)),
            lambda u, v: mix(skin, flesh, 0.327 * u),
            0,
            16,
            9,
        )
        bead(path[-1], r * 0.856, mix(skin, flesh, 0.413), 0, 9)
        bead(path[1], r * 0.984, mix(skin, flesh, 0.176), 0, 9)
        n = (path[-1] - path[-2]).normalized()
        k = n.cross(s * X).normalized()
        normal = n.cross(k)
        oval(
            path[-1].lerp(path[-2], 0.211) + normal * 0.766 * r,
            0.0083 * n,
            0.0064 * k,
            0.00171 * normal,
            mix(skin, bone, 0.18),
            0,
            9,
            5,
        )
        if i == 2 and s == 1:
            n = (path[2] - path[1]).normalized()
            k = n.cross(Y).normalized()
            ring(
                path[1].lerp(path[2], 0.397),
                0.0142 * k,
                0.0142 * n.cross(k),
                0.0028,
                brass,
                14,
                5,
            )
# Receipt hook, cord and square of sealing wax. The loose copper cord
# catches up with the wrist after the short run.
hinge("Hook", hook, "Hand.-1")
axis = V((-0.186, -0.081, 0.979)).normalized()
across = V((0.982, 0, 0.186)).normalized()
rod(hook - 0.159 * axis, hook + 0.178 * axis, 0.0179, calf, 1, 8, 14)
for j in range(9):
    ring(
        hook + axis * (0.108 - 0.026 * j),
        across * 0.019,
        Y * 0.019,
        0.0036,
        leather,
        14,
        5,
    )
for j in (-0.161, -0.133, 0.127, 0.164):
    ring(hook + axis * j, across * 0.024, Y * 0.024, 0.0057, brass, 16, 5)
rod(
    hook - 0.161 * axis,
    hook - 0.223 * axis,
    lambda u: 0.014 * (1 - 0.989 * u),
    pewter,
    3,
    7,
    10,
)


def crook(u):
    a = pi * 1.107 * u
    return hook + 0.174 * axis + 0.041 * (axis * sin(a) + across * (cos(a) - 1))


pipe(crook, lambda t: 0.013 * (1 - 0.862 * t * t), steel, 3, 26, 11)
bead(crook(1), 0.0024, pewter, 3, 6)
q = hook + 0.096 * axis
hinge("Loop", q, "Hook")
end = q - X * 0.102 - Z * 0.276
for j in (-1, 1):
    ps = [
        q,
        q + V((-0.066, -0.023, 0.006)),
        q + V((-0.113, -0.026, -0.071)),
        q + V((-0.126, -0.014, -0.169)),
        end,
    ]

    def cord(t):
        return spline(ps, t) + 0.0033 * j * (X * sin(t * 47) + Y * cos(t * 47))

    pipe(cord, 0.0038, brass if j > 0 else leather, 1, 63, 5)
hinge("Seal", end, "Loop")
oval(end, 0.026 * X, 0.011 * Y, 0.034 * Z, rust, 0, 17, 9)
ring(end - 0.009 * Y, 0.018 * X, 0.025 * Z, 0.0034, calf, 19, 5)
lozenge(end - 0.011 * Y, 0.011 * X, 0.004 * Y, 0.016 * Z, brass)
for s in (-1, 1):
    p = end + 0.016 * s * X - 0.074 * Z
    rod(end, p, 0.0028, brown)
    ring(p, 0.008 * X, 0.011 * Z, 0.0032, brass, 9, 4)
    bead(p - 0.011 * Z, 0.006, brass, 3, 7)
q0 = q
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("The Grave Tithe")
mesh.from_pydata(points, [], faces)
mesh.update()
mesh.polygons.foreach_set("material_index", surfaces)
mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
attr = mesh.color_attributes.new(name="Patina", type="FLOAT_COLOR", domain="POINT")
attr.data.foreach_set("color", [x for col in colors for x in col])
for name, metal, rough in [
    ("Sateen", 0.036, 0.746),
    ("Oxide", 0.023, 0.582),
    ("Oiled calf", 0.116, 0.149),
    ("Electrum", 0.494, 0.431),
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
obj = bpy.data.objects.new("Grave Tithe Runner · The Grave Tithe", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = {"Idle": 84, "Move": 32, "Attack": 66, "Hit": 19, "Victory": 80, "Yield": 61}


def pose(action, t, r, key, beat):
    f = counts[action]

    def pulse(a, b, c, d):
        return beat(action, a / f, b / f, c / f, d / f)

    idle = sin(r) * (action == "Idle")
    step = action == "Move"
    walk = sin(r) * step
    stride = cos(r) * step
    wave = sin(2 * r) * step
    attack = action == "Attack"
    raisehook = attack * pulse(1, 11, 16, 29)
    tuck = attack * pulse(8, 17, 22, 32)
    skip = attack * pulse(13, 24, 39, 54)
    strike = attack * pulse(21, 33, 33, 45)
    lash = attack * pulse(25, 33, 33, 42)
    catch = attack * pulse(34, 46, 51, 64)
    win = action == "Victory"
    present = win * pulse(2, 21, 59, 79)
    nod = win * pulse(24, 39, 44, 62)
    recoil = (action == "Hit") * pulse(0, 4, 7, 18)
    fall = beat("Yield", 0.028, 0.753)
    surrender = beat("Yield", 0.402, 0.973)
    q = Q(Z, 0.121 * walk - 0.158 * tuck + 0.173 * strike) @ Q(
        X, 0.079 * skip + 0.091 * fall
    )
    sq = Q(
        X,
        0.096 * skip
        + 0.291 * strike
        - 0.081 * tuck
        - 0.141 * present
        + 0.214 * nod
        + 0.397 * surrender
        - 0.191 * recoil
        - 0.024 * idle,
    ) @ Q(
        Z,
        -0.207 * walk
        + 0.256 * strike
        - 0.214 * tuck
        + 0.226 * recoil
        - 0.186 * present,
    )
    shift = V(
        (
            0.029 * walk - 0.024 * skip,
            -0.211 * skip - 0.154 * strike + 0.091 * recoil - 0.076 * fall,
            -0.061 * walk * walk
            - 0.047 * step
            - 0.103 * skip
            - 0.074 * strike
            - 0.069 * recoil
            - 0.337 * fall
            - 0.013 * idle,
        )
    )
    key("Body", q, shift)
    key("Spine", sq)
    key(
        "Head",
        Q(
            Z,
            0.131 * idle
            - 0.337 * strike
            - 0.266 * tuck
            - 0.369 * raisehook
            - 0.41 * present
            + 0.155 * nod
            - 0.276 * recoil
            + 0.194 * surrender,
        )
        @ Q(
            X,
            0.227 * nod
            - 0.158 * raisehook
            - 0.194 * present
            + 0.117 * tuck
            - 0.336 * strike
            - 0.139 * recoil
            + 0.251 * surrender
            + 0.058 * wave,
        ),
    )
    for j, n in enumerate(("Bag", "Packet", "Purse", "Keys", "Tabard")):
        side = -1 if j in (2, 4) else 1
        key(
            n,
            Q(
                X,
                side * (0.147 + 0.061 * j) * walk
                - (0.143 + 0.073 * j) * skip
                - (0.175 + 0.163 * j) * fall
                + 0.072 * recoil
                + 0.036 * idle
                - 0.046 * nod,
            )
            @ Q(Y, 0.064 * wave + 0.047 * catch + 0.089 * side * strike),
        )
    for j, n in enumerate(("Warrant", "Credential")):
        key(
            n,
            Q(
                X,
                -0.151 * walk
                - 0.127 * tuck
                - 0.397 * strike
                - 0.311 * fall
                + 0.164 * recoil
                + 0.052 * idle
                - 0.226 * nod
                - 0.091 * j,
            )
            @ Q(Y, 0.171 * wave - 0.16 * tuck + 0.361 * strike + 0.176 * nod),
        )
    for s in (-1, 1):
        h = str(s)
        key(
            "Tail." + h,
            Q(
                X,
                0.233 * step
                + 0.227 * walk * s
                + 0.198 * skip
                + 0.557 * fall
                + 0.137 * recoil
                + 0.061 * present
                - 0.043 * idle,
            )
            @ Q(Y, -s * (0.229 * fall + 0.124 * skip + 0.073 * wave))
            @ Q(Z, -0.13 * walk + 0.219 * strike),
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
                s * (0.069 * skip * lead + 0.041 * fall),
                0.203 * s * stride
                + (-0.518 * skip - 0.267 * fall if lead else 0.294 * fall),
                0.161 * max(0, s * walk) ** 2
                + (
                    0.146 * attack * (pulse(13, 17, 19, 24) + pulse(39, 44, 47, 54))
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
            -Y + s * X * (0.227 + 0.183 * fall),
        )
        wrist = arms[s][-1]
        home = root + shift + q @ (spine - root + sq @ (wrist - spine))
        if lead:
            goal = home + V(
                (
                    -0.161 * recoil,
                    -0.137 * walk - 0.023 * idle - 0.268 * surrender,
                    0.086 * recoil + 0.11 * step,
                )
            )
            goal = goal.lerp(V((-0.517, -0.332, 1.586)), raisehook)
            goal = goal.lerp(V((-0.567, -0.193, 1.427)), tuck)
            goal = goal.lerp(V((-0.374, -0.457, 1.527 + 0.159 * nod)), present)
            goal = goal.lerp(V((-0.386, -0.631, 1.391)), catch)
            orient = Q(
                X,
                0.171 * idle
                - 0.412 * walk
                - 0.069 * raisehook
                - 0.247 * tuck
                + 0.941 * strike
                - 0.31 * catch
                + 0.487 * recoil
                + 0.231 * surrender
                + 0.109 * present,
            ) @ Q(
                Y,
                -0.187 * raisehook
                - 0.348 * tuck
                + 0.238 * catch
                + 0.163 * recoil
                + 0.193 * walk,
            )
            carry = Q(
                X,
                -0.469 * idle
                + 0.388 * walk
                - 0.711 * raisehook
                + 0.479 * tuck
                + 0.98 * catch
                - 0.487 * recoil
                + 0.336 * surrender
                - 0.277 * present
                - 0.348 * nod,
            ) @ Q(Y, 0.141 * walk + 0.413 * raisehook + 0.111 * tuck - 0.149 * nod)
            cast = (end - q0).rotation_difference(V((0.581, -0.806, -0.097)))
            swing = carry.slerp(cast, lash)
            key("Loop", orient.inverted() @ swing)
            key(
                "Seal",
                Q(
                    Z,
                    0.312 * idle
                    + 0.526 * walk
                    + 0.591 * raisehook
                    + 0.679 * strike
                    + 0.417 * catch
                    + 0.648 * present
                    - 0.387 * recoil
                    + 0.151 * fall,
                ),
            )
            center = V((0, -1.561, 1.101))
            goal = goal.lerp(
                center - orient @ (q0 - wrist) - swing @ (end - q0), strike
            )
        else:
            goal = home + V(
                (
                    0.108 * recoil,
                    0.21 * walk - 0.022 * idle - 0.139 * surrender,
                    0.049 * idle + 0.128 * recoil + 0.142 * step,
                )
            )
            goal = goal.lerp(V((0.179, -0.261, 1.193)), raisehook)
            goal = goal.lerp(V((0.137, -0.354, 1.422)), tuck)
            goal = goal.lerp(V((0.542, 0.236, 1.241)), strike)
            goal = goal.lerp(V((0.187, -0.291, 1.571 - 0.218 * nod)), present)
            orient = (
                q
                @ sq
                @ Q(
                    X,
                    -0.94 * raisehook
                    - 1.126 * tuck
                    + 0.472 * strike
                    - 0.227 * catch
                    - 0.19 * surrender
                    + 0.052 * idle
                    - 1.438 * present,
                )
                @ Q(
                    Y,
                    0.36 * tuck
                    + 0.18 * raisehook
                    + 0.199 * present
                    + 0.058 * walk
                    - 0.216 * recoil,
                )
            )
        reach(
            arms[s],
            "Sleeve.",
            "Forearm.",
            "Hand.",
            goal,
            orient,
            0.837 * s * X - Z + 0.462 * Y,
            True,
        )
        for j in range(5):
            bend = (
                0.041 * recoil
                - 0.049 * surrender
                + 0.034 * idle
                + 0.029 * walk
                + 0.037 * nod
                - 0.038 * tuck
                if lead
                else 0.161 * recoil
                + 0.141 * walk
                - 0.299 * present
                + 0.196 * strike
                + 0.34 * raisehook
                - 0.211 * surrender
                + 0.091 * idle
            )
            key(f"Finger.{h}.{j}", Q(Y, s * bend * (1 - 0.121 * j)))


bake(rig, tuple(counts.values()), pose)
