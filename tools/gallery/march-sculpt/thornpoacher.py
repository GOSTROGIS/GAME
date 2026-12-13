"""Thorn Poacher, The Overgrowth. Blender 4.3 -- original.glb model.glb."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "344ac251fe327ace9fc9a08c9bce06c663f6431c26d4ad0f16b18c14c5f51b44"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
assert old.data.bones["upper_arm.R"] and old.data.bones["hand.L"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Thorn Poacher"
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
    if len(ps) > 5:
        ps = (
            [ps[0]]
            + [
                ps[i] * 0.526 + (ps[i - 1] + ps[i + 1]) * 0.237
                for i in range(1, len(ps) - 1)
            ]
            + [ps[-1]]
        )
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


# The unobstructed right temple is the best source for his complexion. Sample that side
# in portrait units, reconstructing the far cheek and both ears by hand.
import numpy as np

painting = (
    Path(__file__).resolve().parents[3] / "assets/characters/thorn-poacher-v2.png"
)
assert (
    hashlib.sha256(painting.read_bytes()).hexdigest()
    == "3161787061085012bf73f34ef7134d1a9be0b917385963456fdca1bc5b7424a0"
)
photo = bpy.data.images.load(str(painting))
pixels = np.empty(len(photo.pixels), dtype=np.float32)
photo.pixels.foreach_get(pixels)
pixels = pixels.reshape(photo.size[1], photo.size[0], 4)[::-1, :, :3]


def pigment(x, z):
    # The painting turns the head 12 degrees toward the right shoulder.
    xp = 421 + (322 + 1.21 * abs(x) + 0.00071 * x * x - 0.041 * z) / 4
    yp = 61 + (355 - z * 1.343 + 0.069 * abs(x)) / 4
    i, j = int(xp), int(yp)
    return tuple(
        (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
        + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i)) * (yp - j)
    )


mm = 0.000462


def pt(x, y, z):
    return head + mm * V((x, y, z))


skin = (0.266, 0.157, 0.111)
profiles = [
    (-281, 0.5, -173, 0.5),
    (-269, 72, -153, 76),
    (-245, 117, -104, 124),
    (-211, 151, -61, 162),
    (-173, 168, -39, 179),
    (-126, 174, -16, 199),
    (-76, 193, -7, 212),
    (-43, 198, 1, 219),
    (0, 194, 11, 223),
    (49, 190, 14, 226),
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
    f = -22 * g(x - 113, z + 62, 56, 42) + 17 * g(x - 132, z + 129, 39, 46)
    f += 29 * g(x - 81, z - 3, 51, 31) - 22 * g(x - 61, z - 35, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 36 * g(x, z + 38, 27, 52)
        + 39 * g(x, z + 87, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


def skinpoint(u, v):
    z = -281 + 564 * u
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
        * fade(z, -278, -242)
        * fade(z, 198, 161)
        * fade(abs(x), 192, 144)
    )
    beard = fade(-z, 123, 204) * (1 - g(x, z + 161, 68, 39)) + 0.512 * fade(
        abs(x), 96, 166
    ) * fade(-z, 47, 172)
    under = shade(skin, 0.597 + 0.079 * cos(9 * v + u * 3))
    scalp = max(
        fade(z, 173, 224),
        fade(abs(x), 111, 167) * fade(z, 49, 111),
        fade(y, 79, 97) * fade(z, -134, -38),
    )
    return mix(
        mix(under, shade(pigment(x, z), 0.591), exposed),
        hair,
        max(scalp, 0.318 * beard),
    )


bind("Head")
first = len(points)
shell(133, 116, skinpoint, complexion, 0, False, 0.051)
for s in (-1, 1):

    def aperture(u, v):
        x = 31 + 99 * u
        z = 7 * u - 7 + sin(pi * u) * (-13 + 30 * v)
        return facepos(
            s * x, z, 1.753 + 11 * sin(pi * u) * (0.811 + 0.247 * sin(v * pi))
        )

    def gaze(u, v):
        x, y, z = (aperture(u, v) - head) / mm
        d = ((abs(x) - 81 + s * 13) ** 2 + (z - 2) ** 2) ** 0.5
        if d < 8:
            return black
        if d < 14:
            return (0.022, 0.042, 0.034)
        if d < 15.9:
            return dark
        return mix((0.213, 0.162, 0.116), flesh, abs(2 * u - 1))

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
    bead(aperture(0.473 - 0.114 * s, 0.697) - Y * 0.0008, 0.00146, wax, 2, 8)
    for j in range(19):
        x = 21 + j * 5.9
        z = 17 + 13 * sin(j * pi / 18) + j * 1.62
        strand(
            [
                facepos(s * x, z, 1),
                facepos(s * (x + 8), z + 5, 3.7),
                facepos(s * (x + 19), z + 7, 1),
            ],
            rand(0.002, 0.0035),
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
    p = facepos(s * 31, -105, 1)
    oval(p, X * 0.0064, Z * 0.0026, Y * 0.0019, dark, 0, 12, 5)
    ear = pt(s * 193, -5, -69)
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
    x = 123 * u - 61
    z = (
        -164
        - 8 * abs(2 * u - 1)
        + sin(pi * u) * ((15 if k else -16) * v + 2.46 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))


for k in (0, 1):

    def tone(u, v):
        x, y, z = (mouth(u, v, k) - head) / mm
        return mix((0.134, 0.047, 0.033), pigment(x, z), 0.36 + 0.57 * v)

    shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)
# Chalk streak under the player's left eye. The crop is asymmetric here.
line(
    [
        facepos(x, z, 2)
        for x, z in [(-132, -79), (-116, -97), (-107, -133), (-111, -151)]
    ],
    0.00191,
    bone,
    0,
    12,
    5,
)
hair = (0.017, 0.009, 0.005)
lock = (0.054, 0.028, 0.012)
russet = (0.131, 0.048, 0.021)
# Broken beard and moustache, with a narrow gap under the lower lip.
for s in (-1, 1):
    for _ in range(427):
        z = rand(-268, -63)
        x = rand(0.1, section(z)[0] * 0.938)
        if z > -201 and x < 67 and (z < -153 or z > -119):
            continue
        if z > -148 and x < 14:
            continue
        if z > -131 and x < 146 + (z + 54) * 0.686:
            continue
        p = facepos(s * x, z, 0.3)
        q = facepos(s * (x + rand(-1, 4)), z - 5, 4.7) - Z * rand(0.001, 0.005)
        rod(
            p,
            q,
            lambda t: 0.00063 * (1 - 0.934 * t),
            vary(hair if s * x % 3 < 1 else lock, 0.549),
            0,
            1,
            4,
        )


# Center part with shoulder-length loose curls. A second set of bones lets
# the lower locks lag when the hunter checks behind his shoulder.
def cap(a, t):
    theta = (1.873 - 0.991 * cos(a) + 0.061 * cos(4 * a)) * t
    return pt(
        228 * sin(theta) * sin(a), 28 - 254 * sin(theta) * cos(a), 301 * cos(theta)
    )


shell(56, 23, lambda u, v: cap(tau * v, u), hair, 0, True)
# Dark undercoat beneath the back curls and above the ears. Preserve air
# between the tips while removing the view straight through to the skull.
loft(
    [
        row(pt(0, 64, -231), 0.081, 0.057),
        row(pt(0, 56, -183), 0.099, 0.084),
        row(pt(0, 49, -107), 0.109, 0.108),
        row(pt(0, 52, 31), 0.109, 0.114),
        row(pt(0, 48, 161), 0.093, 0.095),
        row(pt(0, 53, 231), 0.072, 0.073),
    ],
    hair,
    0,
    39,
    17,
    0.0029,
)
for s in (-1, 1):
    for j in range(12):
        t = j / 11
        ps = [
            pt(s * x + rand(-14, 14), y + rand(-11, 11), z + rand(-16, 16))
            for x, y, z in [
                (82, -34, 175),
                (141, -61, 164),
                (174, -119, 107),
                (182, -107, 32),
                (178, -83, -39),
                (183, -93, -118),
                (194, -52, -171),
            ]
        ]
        strand(ps, rand(0.0042, 0.0091), vary(hair), 13, 5)
for s in (-1, 1):
    for j in range(33):
        t = j / 32
        y = -133 + 324 * t
        a = rand(0, pi)
        ps = [
            pt(x * s + rand(-9, 9), v + rand(-14, 14), z + rand(-14, 14))
            for x, v, z in [
                (6, y * 0.793, 201),
                (13, y * 0.899, 298 - 62 * (1 - sin(pi * t))),
                (84, y, 321 - 84 * (1 - sin(pi * t))),
                (154, y, 258 - 49 * t),
                (198, y, 154),
                (219 + 19 * sin(a), y - 18, 76),
                (209 + 21 * sin(2 * a), y, -11),
                (229 + 18 * cos(a), y + 19, -83),
                (214 + 14 * sin(a), y + 41, -167),
                (227, y + 47, -237),
                (216, y + 51, -311),
            ]
        ]
        if j < 6:
            ps[2:6] = [
                pt(s * x + rand(-11, 11), q + rand(-11, 11), z + rand(-14, 14))
                for x, q, z in [
                    (55, -166, 257),
                    (96, -183, 182),
                    (157, -162, 81),
                    (186, -151, 36),
                ]
            ]
        strand(ps, rand(0.007, 0.012), vary(hair, 0.482), 16, 5)
        for k in range(2):
            path = [p.lerp(head, -rand(0.022, 0.066)) for p in ps]
            strand(
                path, rand(0.00063, 0.00164), vary(lock if k else russet, 0.628), 13, 4
            )
    for j in range(13):
        x = s * (j * 11 + 1)
        ps = [
            pt(x + rand(-17, 17), y + rand(-13, 13), z + rand(-19, 19))
            for y, z in [
                (89, 199),
                (121, 297),
                (219, 246),
                (247, 133),
                (262, 34),
                (237, -63),
                (246, -141),
                (217, -311),
            ]
        ]
        strand(ps, rand(0.008, 0.015), vary(hair, 0.639), 16, 5)
        strand(
            [p.lerp(head, -rand(0.056, 0.097)) for p in ps],
            0.00129,
            vary(lock, 0.671),
            14,
            4,
        )
for s in (-1, 1):
    for j in range(24):
        t = j / 23
        ps = [
            pt(x * s + rand(-19, 19), y + rand(-17, 17), z + rand(-17, 17))
            for x, y, z in [
                (38, -114, 241),
                (63 + 53 * t, -167, 215),
                (104 + 47 * t, -176, 159),
                (143 + 57 * t, -163, 72),
                (159 + 44 * t, -143, -7),
                (196 + 33 * t, -133, -56),
                (172 + 37 * t, -109, -124),
                (207 + 39 * t, -86, -196),
            ]
        ]
        strand(ps, rand(0.0021, 0.0071), vary(hair, 0.63), 16, 5)
        strand(
            [p.lerp(head, -rand(0.021, 0.066)) for p in ps],
            rand(0.00061, 0.00154),
            vary(lock if j % 4 else russet, 0.631),
            14,
            4,
        )
    for j in range(16):
        ps = [
            pt(s * x + rand(-13, 13), y + rand(-17, 17), z + rand(-16, 16))
            for x, y, z in [
                (13, -37, 261),
                (39, -106, 302),
                (88, -143, 271),
                (146, -157, 191),
                (166, -137, 88),
            ]
        ]
        strand(ps, rand(0.001, 0.0039), vary(lock, 0.67), 13, 4)
# Under the windward curl, fine locks follow the skull and flow into
# the longer waves around the back of the ear.
for s in (-1, 1):
    for j in range(16):
        t = j / 15
        path = [
            pt(s * x + rand(-12, 12), y + rand(-16, 16), z + rand(-14, 14))
            for x, y, z in [
                (71, 48, 244),
                (141, 96, 206),
                (172, 134, 144),
                (208 - 89 * t, 143 + 99 * t, 77),
                (197 - 64 * t, 164 + 77 * t, -22),
                (207 - 61 * t, 133 + 99 * t, -122),
                (183 - 77 * t, 147 + 78 * t, -191),
            ]
        ]
        strand(path, rand(0.0021, 0.0057), vary(hair, 0.611), 12, 4)
    for j in range(8):
        t = j / 7
        path = [
            pt(x * s + rand(-7, 7), y + rand(-11, 11), z + rand(-11, 11))
            for x, y, z in [
                (64, -61, 211),
                (114, -116, 211),
                (158, -137, 149),
                (181, -129 + 44 * t, 88),
                (194, -117, 34),
            ]
        ]
        strand(path, rand(0.0013, 0.0039), vary(lock, 0.613), 11, 4)
for j in range(19):
    x = -93 + 10 * j
    ps = [
        pt(x + rand(-12, 12), y + rand(-13, 13), z + rand(-12, 12))
        for y, z in [
            (116, 214),
            (216, 223),
            (281, 157),
            (294, 41),
            (251, -111),
            (271, -161),
            (217, -282),
        ]
    ]
    strand(ps, rand(0.007, 0.013), vary(hair, 0.624), 12, 5)
    strand(
        [p.lerp(head, -rand(0.021, 0.076)) for p in ps],
        rand(0.00083, 0.0022),
        vary(lock),
        10,
        4,
    )
turn = Q(Z, -0.218) @ Q(X, 0.043) @ Q(Y, 0.053)
for j in range(first, len(points)):
    points[j] = head + turn @ (points[j] - head)
for s in (-1, 1):
    hinge("Curl." + str(s), head + turn @ V((0.104 * s, -0.019, -0.064)), "Head")
    for j in range(13):
        y = rand(-0.037, 0.111)
        path = [
            head
            + turn
            @ V(
                (
                    s * x + rand(-0.013, 0.013),
                    y + rand(-0.009, 0.009),
                    z + rand(-0.014, 0.014),
                )
            )
            for x, z in [
                (0.092, -0.033),
                (0.111, -0.081),
                (0.123, -0.127),
                (0.114, -0.168),
                (0.132, -0.199),
                (0.114, -0.258),
            ]
        ]
        strand(path, rand(0.006, 0.011), vary(hair), 11, 5)
        strand(
            [p.lerp(head, -rand(0.023, 0.087)) for p in path],
            rand(0.00081, 0.0021),
            vary(lock, 0.492),
            11,
            4,
        )
calf = (0.096, 0.046, 0.019)
coat = (0.031, 0.028, 0.021)
leather = (0.041, 0.023, 0.013)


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

    # Cracked leather crossbelts and a gusset extending under the raised arm.
    def baldric(u, v):
        return V(
            (
                s * (0.177 - 0.373 * u) + 0.062 * (v - 0.5),
                -0.147 - 0.063 * sin(pi * u) - 0.023 * (s == 1),
                1.725 - 0.419 * u - 0.048 * s * (v - 0.5),
            )
        )

    shell(6, 24, baldric, hide, 1, True, 0.31)
    for i in (0, 1):
        trim(lambda t: baldric(t, i), 0.0038, calf, 23)
        stitches(lambda t: baldric(t, 0.092 + 0.801 * i), 31, 0.0014, brown)
    ring(
        baldric(0.297, 0.5),
        X * 0.036 - 0.036 * s * Z,
        0.034 * X + 0.031 * s * Z,
        0.0051,
        brass,
        4,
        5,
    )
    studs(lambda t: baldric(0.563 + 0.397 * t, 0.472), 7, 0.0044, brass)
    oval(V((0.167 * s, 0, 1.593)), 0.064 * X, 0.116 * Y, 0.152 * Z, oily, 1, 19, 13)
pine = (0.011, 0.021, 0.012)
olive = (0.057, 0.059, 0.021)
lichen = (0.123, 0.105, 0.031)


def moss(u, v):
    return mix(
        pine, olive, 0.266 + 0.201 * sin(39 * u + 11 * v) + 0.145 * cos(49 * v - 6 * u)
    )


# The hood is down, wrapped in soft gathered puffs around the neck.
for j in range(4):

    def cowl(u, v):
        a = tau * u
        r = 0.144 + 0.016 * j + 0.032 * cos(tau * v) + 0.008 * sin(3 * a + 2 * j)
        return V(
            (
                r * sin(a),
                -0.016 - r * cos(a),
                1.787
                - 0.032 * j
                + 0.031 * sin(tau * v)
                - 0.071 * cos(a)
                - 0.072 * sin(a + 0.217 * j),
            )
        )

    shell(9, 48, cowl, moss, 0, True, 0.41)
    trim(lambda t: cowl(t, 0.141), 0.0038, olive, 42)
medallion(V((0.087, -0.219, 1.594)), -Y, 0.03, brass)
for s in (-1, 1):
    hinge("Cape." + str(s), V((0.157 * s, 0.019, 1.706)), "Spine")

    def mantle(u, v):
        a = pi * v
        r = 0.164 + 0.211 * sin(0.571 * pi * u)
        return V(
            (
                s * (0.086 * cos(a) + r * sin(a) + 0.031 * u),
                -0.194 * cos(a) + 0.008 * cos(15 * a - 4 * u),
                1.746
                - (0.274 - 0.056 * s) * u
                + 0.064 * sin(a)
                - 0.051 * cos(a)
                + 0.021 * sin(8 * a + u) * u,
            )
        )

    shell(36, 17, mantle, moss, 0, s > 0, 0.514)
    trim(lambda v: mantle(0.96, v), 0.0043, leather, 41)
    stitches(lambda t: mantle(0.936, t), 37, 0.0014, brown)
    for j in range(27):
        t = rand(0.14, 0.991)
        v = rand(0.037, 0.976)
        p = mantle(t, v)
        n = V((s * sin(pi * v), -cos(pi * v), 0.37)).normalized()
        leaf(
            p,
            V((s * rand(-0.029, 0.031), rand(-0.026, 0.021), -rand(0.029, 0.086)))
            + 0.017 * n,
            rand(0.006, 0.012),
            n,
            vary(olive if j % 4 else lichen, 0.66),
        )
        if j % 3 == 1:
            bead(p, 0.008, vary(olive), 0, 5)
bind("Spine")
loft(
    [
        (0, 0.021, 1.519, 0.173, 0.142),
        (0, 0.004, 1.657, 0.223, 0.174),
        (0, 0, 1.747, 0.176, 0.141),
        (0, -0.016, 1.812, 0.109, 0.091),
    ],
    moss,
    0,
    29,
    11,
    0.007,
)
# Each panel follows a separate, curved taper. Moss and leaves sewn into
# the fraying margins, with a finer trailing edge along the left side.
for s in (-1, 1):
    hinge("Cloak." + str(s), V((0.121 * s, 0.097, 1.647)), "Spine")

    def hem(u, v):
        width = 0.216 + (0.173 - 0.104 * s) * u
        fall = (
            1.131
            + 0.187 * sin(v * pi * 1.2)
            - 0.192 * s * v
            + 0.042 * cos(14 * v)
            + 0.036 * sin(27 * v + u)
            + 0.022 * cos(51 * v)
        )
        return V(
            (
                s * (width * sin(1.491 * v) - 0.01),
                0.166
                + 0.179 * u
                - 0.229 * v**3
                + 0.011 * sin(12 * v + 4 * u + 2.23 * sin(6 * v - 3 * u))
                + 0.017 * cos(7 * v - 4 * u),
                1.671 - u * fall,
            )
        )

    shell(49, 21, hem, moss, 0, s < 0, 0.435)
    for v in (0.91, 0.989):
        trim(lambda t: hem(t, v), 0.0051, olive, 33)
        stitches(lambda t: hem(t, v - 0.013), 41, 0.0016, olive)
    for j in range(32):
        u = rand(0.559, 0.991)
        v = rand(0.93, 0.994) if j % 2 else rand(0.016, 0.984)
        if not j % 2:
            u = 0.975
        p = hem(u, v)
        n = V((s * v * 0.41, 1, -0.219)).normalized()
        d = V((rand(-0.031, 0.043), 0.014, -rand(0.027, 0.091)))
        leaf(p, d, rand(0.006, 0.016), n, vary(olive if j % 4 else lichen, 0.734))
        strand([p, p + d * 0.671, p + d * 1.411], 0.0016, leather, 6, 4)
bind("Body")
loft(
    [
        (0, 0.011, 1.011, 0.183, 0.143),
        (0, 0, 1.129, 0.186, 0.149),
        (0, 0, 1.286, 0.169, 0.149),
    ],
    oily,
    1,
    35,
    15,
    0.004,
)
for j in range(2):

    def belt(u, v):
        t = tau * v
        return V(
            (
                0.191 * sin(t),
                -0.169 * cos(t),
                1.147 + 0.058 * j + 0.053 * u - 0.051 * sin(t + 0.71 * j),
            )
        )

    shell(36, 4, belt, hide, 1)
    for i in (0, 1):
        trim(lambda t: belt(i, t), 0.004, calf, 31)
    studs(lambda t: belt(0.5, t), 19, 0.0047, brass)
    ring(
        belt(0.49, 0.119 - 0.06 * j),
        0.039 * X + 0.031 * Z,
        0.031 * X - 0.032 * Z,
        0.0042,
        brass,
        4,
        5,
    )
hinge("Cord", V((0.027, -0.161, 1.147)))
for j in range(4):
    ring(
        V((0.043, -0.194 - 0.006 * j, 1.057)),
        (0.079 + 0.005 * j) * X,
        (0.081 + 0.004 * j) * Z,
        0.0051,
        brown,
        31,
        5,
    )
rod(V((0.042, -0.21, 0.987)), V((0.027, -0.226, 0.878)), 0.006, calf)
bead(V((0.027, -0.226, 0.878)), 0.014, gilt, 3)
hinge("Pouch", V((-0.163, -0.066, 1.141)))
oval(V((-0.199, -0.091, 1.026)), 0.043 * X, 0.081 * Y, 0.117 * Z, hide, 1, 19, 13)
medallion(V((-0.24, -0.111, 1.074)), -X, 0.021, brass)
for s in (-1, 1):
    hinge("Tab." + str(s), V((s * 0.083, -0.126, 1.139)))

    def skirt(u, v):
        t = s * (v * 1.286 + 0.037)
        r = 0.179 + 0.046 * u + 0.012 * sin(13 * v + 3 * u)
        return V(
            (
                r * sin(t),
                -r * cos(t),
                1.141
                - u * (0.439 - 0.069 * v + 0.043 * cos(19 * v) + 0.017 * sin(31 * v)),
            )
        )

    shell(26, 13, skirt, moss if s == 1 else hide, 0, s > 0, 0.467)
    trim(lambda t: skirt(t, 0), 0.0046, leather)
    for j in range(17):
        v = rand(0, 1)
        p = skirt(1, v)
        strand(
            [
                skirt(0.936, v),
                p,
                p + V((rand(-0.014, 0.013), -0.009, -rand(0.008, 0.042))),
            ],
            0.0027,
            vary(olive),
            6,
            4,
        )
bind("Spine")
loft(
    [
        (0, 0.001, 1.568, 0.159, 0.131),
        (0, 0, 1.684, 0.217, 0.148),
        (0, 0.001, 1.747, 0.172, 0.114),
        (0, -0.023, 1.816, 0.112, 0.091),
    ],
    moss,
    0,
    33,
    13,
    0.004,
)
# Buckled calf-high boots, rolled soles and pleats below the open tails.
legs = {}
for s in (-1, 1):
    h = str(s)
    hip = V((s * 0.109, 0.003, 1.122))
    knee = V((s * 0.132, s * 0.045 - 0.044, 0.596))
    ankle = V((s * 0.168, -s * 0.058, 0.129))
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

    shell(24, 27, boot, hide, 1, True, 0.32)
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
    for j in (0.14, 0.32, 0.541, 0.762, 0.916):
        trim(lambda t: boot(j + 0.076 * sin(tau * t), t), 0.0081, leather, 31)
        medallion(boot(j, 0.189 * s), s * X, 0.0114, brass)
    hinge("Foot." + h, ankle, "Shin." + h)
    rot = Q(Z, 0.291 * s + 0.089)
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

    shell(24, 19, shoe, lambda u, v: dark if u < 0.183 else hide(u, v), 1)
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
    b = V((0.322, 0.021, 1.366)) if s == 1 else V((-0.306, 0.024, 1.343))
    c = V((0.371, -0.169, 1.089)) if s == 1 else V((-0.355, -0.132, 1.041))
    arms[s] = a, b, c
    hinge("Sleeve." + h, a, "Spine")
    oval(a, X * 0.079, Y * 0.085, Z * 0.078, grain)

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

    upper = sleeve(a, b, 0.078, grain)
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
    grip = V((0.384, -0.228, 1.024)) if s > 0 else V((-0.336, -0.193, 0.961))
    if s > 0:
        briar = grip
    else:
        palmseed = grip - 0.061 * Z - 0.011 * Y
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
            if s < 0:
                curl = 1 - 0.081 * i
                path = [
                    p + V((-x, -0.01 + 0.005 * i, z * curl))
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
        elif s < 0:
            path = [
                grip + V((-p[0], p[1], p[2]))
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
        if i == 2 and s < 0:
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
# Moss-grown court regalia. The quiver leans off the left shoulder,
# where individual split feathers catch the rim light.
bind("Spine")
base = V((0.126, 0.222, 1.141))
top = V((-0.316, 0.251, 1.765))
axis = (top - base).normalized()
uaxis = axis.cross(Y).normalized()
vaxis = axis.cross(uaxis)
rod(base, top, lambda t: 0.059 + 0.026 * t, oily, 1, 16, 26)
for j in (0.023, 0.213, 0.728, 0.897, 0.943, 0.993):
    x = base.lerp(top, j)
    r = 0.059 + 0.026 * j
    ring(x, r * uaxis, r * vaxis, 0.0056, calf if j < 0.94 else brass, 24, 6)
for j in range(6):
    p = uaxis * cos(j * tau / 6) + vaxis * sin(j * tau / 6)
    trim(lambda t: base.lerp(top, t) + p * (0.061 + 0.026 * t), 0.0033, brown, 16)
oval(top, 0.086 * uaxis, 0.086 * vaxis, 0.004 * axis, dark, 0, 18, 6)
for j in range(9):
    t = j * tau / 9
    x = uaxis * cos(t) + vaxis * sin(t)
    p = top + (0.049 if j % 2 else 0.023) * x
    d = (axis + 0.204 * x + 0.196 * Z).normalized()
    q = p + d * rand(0.169, 0.287)
    rod(p, q, 0.0056, vary(brown), 1, 5, 6)
    for k in (-1, 1):
        b = (x + 0.31 * Y).normalized() * k

        def plume(u, v):
            w = 0.016 * (0.159 + sin(pi * u) ** 0.4) * (1 + 0.127 * cos(49 * u))
            return q - (0.136 - 0.103 * u) * d + v * (w * b + 0.026 * d)

        shell(3, 11, plume, lambda u, v: shade(linen, 0.68 + 0.26 * cos(26 * u)), 0)
        for i in range(4):
            v = (i + 0.381) / 4
            line([plume(v, 0), plume(v, 0.69), plume(v, 1)], 0.0009, bone, 0, 3, 4)
    ring(q - 0.018 * d, 0.0057 * uaxis, 0.0057 * vaxis, 0.0017, brass, 9, 4)
hinge("Briar", briar, "Hand.1")


def vine(t):
    return briar + V(
        (
            0.289 * t + 0.099 * sin(3 * t),
            0.269 * t * t - 0.096 * t + 0.029 * sin(4 * t),
            0.526 * t - 0.091 * sin(3 * t),
        )
    )


def bark(u, v):
    return mix(
        leather, olive, 0.424 + 0.26 * sin(71 * u + 3 * v) + 0.217 * cos(31 * v + 4 * u)
    )


pipe(
    lambda u: vine(2 * u - 1),
    lambda t: 0.021 * (1 - 0.937 * abs(2 * t - 1) ** 4),
    bark,
    1,
    47,
    12,
)
rod(vine(-1), vine(1), 0.0024, brown, 0, 17, 5)
for i in range(47):
    t = rand(-0.989, 0.989)
    if abs(t) < 0.143:
        continue
    p = vine(t)
    a = rand(0.0, tau)
    n = X * sin(a) + Y * cos(a)
    d = n * rand(0.028, 0.067) + Z * rand(-0.016, 0.028)
    leaf(p, d, rand(0.007, 0.015), Z, vary(olive if i % 2 else lichen, 0.522))
    strand([p, p + n * 0.023, p + d + 0.016 * Z], 0.0054, vary(olive), 7, 5)
for i in range(8):
    p = vine(-0.117 + i * 0.034)
    d = (vine(-0.116 + i * 0.034) - p).normalized()
    x = d.cross(Y).normalized()
    ring(p, 0.022 * x, 0.022 * d.cross(x), 0.0036, calf, 14, 5)
# The seed travels at the crest of a live briar. Adjacent stems overlap
# slightly and telescope to the wrist as the spell folds up.
hinge("Seed", palmseed)
bead(palmseed, 0.034, gilt, 4, 13)
for j in range(7):
    n = Y * cos(j * tau / 7) + X * sin(j * tau / 7)
    leaf(palmseed - 0.043 * Z, 0.077 * Z + n * 0.041, 0.021, n, olive)
for j in range(18):
    hinge(f"Sprig.{j}", palmseed)
    rod(palmseed - Z * 0.004, palmseed + 0.105 * Z, 0.017 - 0.00047 * j, moss, 0, 4, 7)
    for k in (-1, 1):
        p = palmseed + 0.041 * Z
        n = Y * cos(j * 1.17) + X * sin(j * 1.17)
        leaf(
            p,
            0.065 * Z + 0.077 * k * n,
            0.023,
            n.cross(Z),
            vary(olive if j % 3 else lichen, 0.574),
        )
        strand(
            [p, p + 0.033 * k * n, p + 0.062 * k * n - 0.021 * Z], 0.0086, brass, 6, 5
        )
bind("Spine")
oval(base, 0.057 * uaxis, 0.057 * vaxis, 0.011 * axis, calf, 1)
for i in (0.127, 0.671):
    center = base.lerp(top, i)
    ring(center, 0.077 * uaxis, 0.077 * vaxis, 0.014, calf, 26, 6)
    medallion(center + 0.081 * Y, Y, 0.017, brass)
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("The Overgrowth")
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
obj = bpy.data.objects.new("Thorn Poacher · The Overgrowth", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = {"Idle": 98, "Move": 34, "Attack": 80, "Hit": 20, "Victory": 89, "Yield": 64}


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
    sprout = attack * pulse(3, 19, 26, 38)
    clear = attack * pulse(9, 25, 46, 68)
    plant = attack * pulse(18, 32, 53, 71)
    cast = attack * pulse(26, 37, 46, 61)
    lash = attack * pulse(31, 42, 42, 55)
    retract = attack * pulse(46, 58, 62, 77)
    win = action == "Victory"
    present = win * pulse(2, 31, 66, 87)
    bloom = win * pulse(19, 43, 54, 71)
    recoil = (action == "Hit") * pulse(0, 5, 7, 19)
    fall = beat("Yield", 0.022, 0.759)
    bow = beat("Yield", 0.347, 0.968)
    q = Q(Z, 0.083 * walk - 0.131 * sprout + 0.159 * cast) @ Q(
        X, 0.062 * plant + 0.059 * fall
    )
    sq = Q(
        X,
        0.061 * plant
        + 0.136 * cast
        - 0.121 * sprout
        - 0.114 * bloom
        + 0.365 * bow
        - 0.254 * recoil
        - 0.026 * idle,
    ) @ Q(
        Z,
        -0.169 * walk
        + 0.211 * cast
        - 0.213 * sprout
        + 0.246 * recoil
        - 0.166 * present,
    )
    shift = V(
        (
            0.027 * walk - 0.051 * plant,
            -0.146 * plant - 0.058 * cast + 0.097 * recoil - 0.092 * fall,
            -0.053 * walk * walk
            - 0.031 * step
            - 0.109 * plant
            - 0.043 * cast
            - 0.072 * recoil
            - 0.338 * fall
            - 0.013 * idle,
        )
    )
    key("Body", q, shift)
    key("Spine", sq)
    key(
        "Head",
        Q(
            Z,
            0.177 * idle
            - 0.123 * cast
            + 0.457 * sprout
            - 0.194 * clear
            - 0.213 * present
            + 0.217 * bloom
            - 0.361 * recoil
            + 0.117 * bow,
        )
        @ Q(
            X,
            0.248 * present
            + 0.289 * sprout
            - 0.486 * bloom
            - 0.118 * cast
            - 0.179 * recoil
            + 0.223 * bow
            + 0.057 * wave,
        ),
    )
    key(
        "Cord",
        Q(
            X,
            -0.122 * walk
            - 0.167 * plant
            + 0.158 * recoil
            + 0.066 * idle
            - 0.281 * fall,
        )
        @ Q(Y, 0.121 * wave - 0.19 * cast),
    )
    key(
        "Pouch",
        Q(
            X,
            -0.191 * walk
            - 0.183 * plant
            - 0.216 * clear
            - 0.523 * fall
            + 0.173 * recoil
            + 0.052 * idle
            - 0.128 * present,
        ),
    )
    for s in (-1, 1):
        h = str(s)
        key(
            "Curl." + h,
            Q(
                X,
                0.113 * wave
                - 0.229 * sprout
                + 0.19 * cast
                - 0.13 * clear
                + 0.1 * recoil
                + 0.109 * bloom
                - 0.291 * bow
                + 0.034 * idle,
            )
            @ Q(Y, -s * (0.121 * cast + 0.147 * recoil + 0.161 * bloom + 0.087 * walk)),
        )
        key(
            "Cape." + h,
            Q(
                Y,
                -s
                * (
                    0.18 * clear
                    + 0.129 * recoil
                    + 0.179 * present
                    + 0.131 * sprout
                    + 0.092 * s * walk
                ),
            )
            @ Q(X, 0.131 * sprout - 0.061 * s * walk - 0.071 * present + 0.138 * bow),
        )
        key(
            "Cloak." + h,
            Q(
                X,
                0.211 * step
                + 0.169 * walk * s
                + 0.371 * clear
                + 0.423 * fall
                + 0.182 * recoil
                + 0.071 * present
                - 0.037 * idle,
            )
            @ Q(Y, -s * (0.18 * fall + 0.177 * clear + 0.092 * wave))
            @ Q(Z, -0.094 * walk - 0.254 * cast + 0.119 * retract),
        )
        key(
            "Tab." + h,
            Q(
                X,
                -0.143 * step
                - 0.253 * max(0, s * stride)
                - (0.416 if s < 0 else 0.078) * plant
                - 0.758 * fall
                + 0.081 * recoil
                - 0.118 * present
                + 0.033 * idle,
            )
            @ Q(Y, -s * (0.146 * fall + 0.097 * plant + 0.062 * wave)),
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
                s * (0.044 * plant * lead + 0.062 * fall),
                0.189 * s * stride
                + (-0.364 * plant - 0.258 * fall if lead else 0.276 * fall),
                0.126 * max(0, s * walk) ** 2
                + (
                    0.104 * attack * (pulse(18, 24, 26, 32) + pulse(53, 59, 62, 71))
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
            -Y + s * X * (0.201 + 0.179 * fall),
        )
        wrist = arms[s][-1]
        home = root + shift + q @ (spine - root + sq @ (wrist - spine))
        if lead:
            goal = home + V(
                (
                    -0.161 * recoil,
                    -0.172 * walk - 0.026 * idle - 0.267 * bow,
                    0.169 * recoil + 0.059 * step,
                )
            )
            goal = goal.lerp(V((-0.142, -0.311, 1.459)), sprout)
            goal = goal.lerp(V((-0.098, -0.934, 1.226)), cast)
            goal = goal.lerp(V((-0.374, -0.476, 1.179)), retract)
            goal = goal.lerp(V((-0.181, -0.413, 1.389 + 0.278 * bloom)), present)
            orient = Q(Z, 0.367 * sprout + 0.091 * walk + 0.121 * present) @ Q(
                X,
                -0.052 * idle
                - 0.372 * walk
                - 1.669 * sprout
                - 1.34 * cast
                - 0.421 * retract
                - 0.326 * recoil
                - 0.249 * fall
                - 1.419 * present
                - 0.519 * bloom,
            )
        else:
            goal = home + V(
                (
                    0.082 * recoil,
                    0.12 * walk - 0.022 * idle - 0.121 * bow,
                    0.046 * idle + 0.112 * recoil + 0.062 * step,
                )
            )
            goal = goal.lerp(V((0.677, -0.129, 1.324)), clear)
            goal = goal.lerp(V((0.548, 0.191, 1.249)), cast)
            goal = goal.lerp(V((0.374, -0.316, 1.311 + 0.236 * bloom)), present)
            orient = (
                Q(
                    X,
                    0.092 * idle
                    - 0.157 * walk
                    + 0.287 * clear
                    + 0.129 * recoil
                    - 0.579 * fall
                    - 0.381 * present,
                )
                @ Q(
                    Y,
                    -0.389 * clear
                    + 0.314 * cast
                    + 0.163 * walk
                    - 0.188 * recoil
                    + 0.817 * fall
                    - 0.128 * bloom,
                )
                @ Q(Z, 0.381 * cast - 0.176 * clear)
            )
        pos = reach(
            arms[s],
            "Sleeve.",
            "Forearm.",
            "Hand.",
            goal,
            orient,
            0.839 * s * X - Z + 0.436 * Y,
            True,
        )
        if lead:
            origin = pos + orient @ (palmseed - wrist)
        for j in range(5):
            bend = (
                0.163 * recoil
                + 0.127 * walk
                + 0.152 * present
                - 0.153 * cast
                + 0.328 * sprout
                - 0.163 * bow
                + 0.083 * idle
                if lead
                else 0.047 * recoil
                - 0.061 * bow
                + 0.036 * idle
                + 0.028 * walk
                + 0.043 * present
                - 0.039 * clear
            )
            key(f"Finger.{h}.{j}", Q(Y, s * bend * (1 - 0.123 * j)))

    def place(name, center, rot, scale):
        key(
            name,
            q.inverted() @ rot,
            q.inverted() @ (center - root - shift) - (palmseed - root),
        )
        joint = rig.pose.bones[name]
        joint.scale = V(scale)
        joint.keyframe_insert("scale", frame=round(t * f))

    germ = attack * pulse(11, 24, 44, 56) + win * pulse(13, 25, 58, 76)
    size = 0.001 + germ * (1 + 0.433 * lash + 0.266 * bloom)
    target = origin.lerp(V((0, -2.186, 1.176)), lash) + bloom * Z * 0.314
    place("Seed", target, Q(Z, r * 2), (size,) * 3)

    def trail(t):
        curl = sin(pi * t)
        return origin.lerp(target, t) + curl * (
            lash * (X * 0.159 * sin(7 * t + r) + Z * (0.19 * cos(6 * t - r) + 0.041))
            + bloom * 0.061 * (X * cos(7 * t + r) + Y * sin(7 * t + r))
        )

    for j in range(18):
        p = trail(j / 18)
        d = trail((j + 1) / 18) - p
        twist = Z.rotation_difference(d) if d.length > 0.00001 else Q()
        thickness = 0.001 + 0.999 * min(1.0, lash * 2 + bloom * 0.661)
        place(
            f"Sprig.{j}", p, twist, (thickness, max(0.001, d.length / 0.1), thickness)
        )


bake(rig, tuple(counts.values()), pose)
