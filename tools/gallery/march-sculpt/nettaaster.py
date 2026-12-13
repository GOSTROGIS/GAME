"""Netta Aster, Grave Tithe. Blender 4.3 -- original.glb model.glb."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "87a788c41ffb26ca5a3c579612e0dc0d495ae9c5b2877a76fb254db82aba90de"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
assert old.data.bones["upper_arm.R"] and old.data.bones["hand.L"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Netta Aster"
joints = rig.data.edit_bones
joints.remove(joints[0])
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(13373)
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


import numpy as np

painting = (
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/grave-tithe/netta-aster-v1.png"
)
assert (
    hashlib.sha256(painting.read_bytes()).hexdigest()
    == "c009cbb50dde9ad9867727908bf7a03a312cf1779b9e46a861d7b6dbf500d897"
)
photo = bpy.data.images.load(str(painting))
pixels = np.empty(len(photo.pixels), dtype=np.float32)
photo.pixels.foreach_get(pixels)
pixels = pixels.reshape(photo.size[1], photo.size[0], 4)[::-1, :, :3]


def pigment(x, z):
    # Align the visible cheek and fold pigment under the opposite brow.
    xp = (
        535.6
        - 0.331 * abs(x)
        - 0.00009 * x * x
        + 0.013 * z
        - 14.6 * g(x, z + 74, 61, 36)
    )
    yp = 134.7 - 0.295 * z - 0.003 * abs(x)
    i, j = int(xp), int(yp)
    sampled = tuple(
        (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
        + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i)) * (yp - j)
    )
    return tuple(0.009 + c**1.87 * 0.851 for c in sampled)


mm = 0.000453


def pt(x, y, z):
    return head + mm * V((x, y, z * (0.911 if z < 0 else 1)))


skin = (0.336, 0.188, 0.117)
profiles = [
    (-281, 0.5, -153, 0.5),
    (-269, 53, -124, 67),
    (-245, 96, -96, 111),
    (-211, 119, -63, 147),
    (-173, 145, -36, 172),
    (-126, 166, -16, 192),
    (-76, 189, -7, 207),
    (-43, 198, 1, 211),
    (0, 193, 11, 221),
    (49, 190, 14, 222),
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
    f = -16 * g(x - 113, z + 62, 56, 42) + 6 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 2 * g(x - 16, z - 64, 7, 31)
    f -= (
        16 * g(x, z - 16, 22, 69)
        + 36 * g(x, z + 38, 27, 52)
        + 27 * g(x, z + 81, 37, 36)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 2 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 17 * g(x, z + 152, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 3 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.477 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.4045 + feature(x, z) - r, z)


def skinpoint(u, v):
    z = -281 + 564 * u
    w, y, d = section(z)
    a = tau * v
    x = w * sin(a)
    k = cos(a)
    return pt(
        x, y - d * k * abs(k) ** (-0.191) + feature(x, z) * fade(k, 0.183, 0.762), z
    )


def complexion(u, v):
    x, y, z = (skinpoint(u, v) - head) / mm
    if z < 0:
        z /= 0.911
    exposed = (
        fade(cos(tau * v), 0.201, 0.586)
        * fade(z, -278, -242)
        * fade(z, 198, 161)
        * fade(abs(x), 192, 144)
    )
    return mix(
        shade(skin, 0.597 + 0.079 * cos(9 * v + u * 3)),
        shade(pigment(x, z), 0.891),
        exposed,
    )


bind("Head")
first = len(points)
shell(149, 127, skinpoint, complexion, 0, False, 0.051)
for s in (-1, 1):

    def aperture(u, v):
        x = 33 + 98 * u
        z = 9 * u - 7 + sin(pi * u) * (-12 + 34 * v)
        return facepos(
            s * x, z, 1.753 + 11 * sin(pi * u) * (0.811 + 0.247 * sin(v * pi))
        )

    def gaze(u, v):
        x, y, z = (aperture(u, v) - head) / mm
        d = ((abs(x) - 81 - s * 4) ** 2 + (z - 3) ** 2) ** 0.5
        if d < 9:
            return black
        if d < 14.9:
            return (0.049, 0.024, 0.011)
        if d < 15.9:
            return dark
        return mix((0.291, 0.209, 0.167), flesh, abs(2 * u - 1))

    shell(16, 43, aperture, gaze, 0, s > 0)
    for k in (0, 1):

        def cover(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            q = facepos(x, z + (21 if k else -14) * sin(pi * u), -0.523)
            return p.lerp(q, v) - mm * Y * (4.1 * sin(pi * v) * sin(pi * u))

        def tone(u, v):
            x, y, z = (cover(u, v) - head) / mm
            return mix(flesh, pigment(x, z), 0.437 + 0.361 * v)

        shell(8, 24, cover, tone, 0, (s > 0) == bool(k))
        trim(
            lambda t: aperture(t, k) - Y * 0.0007,
            0.00129 if k else 0.00067,
            dark if k else flesh,
            27,
        )
    bead(aperture(0.478 + 0.041 * s, 0.697) - Y * 0.0008, 0.00146, wax, 2, 8)
    for j in range(19):
        x = 21 + j * 5.9
        z = 42 + 18 * sin(j * pi / 18)
        strand(
            [
                facepos(s * x, z, 1),
                facepos(s * (x + 8), z + 5, 3.7),
                facepos(s * (x + 19), z + 7, 1),
            ],
            rand(0.0014, 0.0024),
            vary(hair),
            6,
            5,
        )
    for j in range(1):
        line(
            [
                facepos(s * x, z - j * 9, 1.016)
                for x, z in [(37, -11), (60, -27), (95, -28), (125, -13)]
            ],
            0.00039,
            mix(skin, flesh, 0.312),
        )
    line(
        [facepos(s * x, z, 1.67) for x, z in [(14, 37), (17, 56), (15, 81)]],
        0.00039,
        flesh,
    )
    p = facepos(s * 27, -101, 1)
    oval(p, X * 0.0051, Z * 0.0022, Y * 0.0019, dark, 0, 12, 5)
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
    x = 143 * u - 71
    z = (
        -159
        - 5 * abs(2 * u - 1) ** 2
        + sin(pi * u) * ((24 if k else -26) * v + 2.46 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (9.1 + 6.91 * sin(pi * v) - 8 * v**4))


for k in (0, 1):

    def tone(u, v):
        x, y, z = (mouth(u, v, k) - head) / mm
        return mix((0.177, 0.051, 0.046), pigment(x, z), 0.177 + 0.419 * v)

    shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.00106, dark, 1, 23, 5)
# A broken left part, loose cheek tendrils and a rolled knot.
for s in (-1, 1):
    for j in range(23):
        p = aperture(0.347 + 0.029 * j, 1)
        p.x = head.x + s * abs(p.x - head.x)
        strand(
            [
                p,
                p - Y * 0.003,
                p + V((s * 0.004, -0.004, 0.0014)),
                p + V((s * 0.006, -0.006, 0.004)),
            ],
            rand(0.00041, 0.00093),
            dark,
            5,
            4,
        )
hair = (0.012, 0.008, 0.006)
shine = (0.029, 0.019, 0.013)


def cap(a, t):
    k = cos(a)
    edge = (
        3 + 191 * k - 38 * k * k + 11 * cos(4 * a) - 11 * sin(2 * a) + 14 * cos(a * 3)
    )
    edge -= (
        14
        - 13 * sin(2 * a)
        + 6 * cos(3 * a)
        + 21 * exp(-(((sin(a - 0.331)) / 0.183) ** 2))
    )
    edge = max(edge, -229)
    z = 283 + (edge - 283) * min(1.043, t) ** 1.417
    w, y, d = section(z)
    x = w * sin(a)
    depth = (
        y
        - d * k * max(0.0001, abs(k)) ** (-0.191)
        + feature(x, z) * fade(k, 0.183, 0.762)
    )
    return pt(x, depth, z).lerp(head, -0.069 + 0.093 * fade(t, 0.861, 1.013))


shell(
    97,
    39,
    lambda u, v: cap(tau * v, u),
    lambda u, v: shade(hair, 0.871 + 0.278 * cos(81 * v + 7 * u)),
    0,
    True,
)
knot = pt(-21, 237, -39)
oval(knot, 0.076 * X, 0.068 * Y, 0.074 * Z, hair, 0, 21, 14)
for j in range(43):
    a = tau * j / 43
    ps = [
        knot
        + V(
            (
                0.077 * sin(a + 2 * t) * sin(pi * t),
                0.068 * cos(pi * t),
                0.079 * cos(a + 2 * t) * sin(pi * t),
            )
        )
        for t in [i / 14 for i in range(15)]
    ]
    strand(ps, rand(0.0031, 0.0081), vary(hair), 16, 5)
    strand([p.lerp(knot, -0.093) for p in ps], 0.00132, vary(shine, 0.66), 14, 4)
for s in (-1, 1):
    # Paths first emerge from beneath the scalp. Vary the separation of
    # the roots and stagger their lengths before gathering into the bun.
    for i in range(71):
        a = 0.977 + (i + rand(-0.43, 0.43)) * (pi - 0.977) / 71
        root_a = 0.199 + s * a
        start = rand(0.971, 1.044)
        part = rand(0.21, 0.49)
        wave = rand(0, tau)
        ps = []
        for j in range(26):
            t = j / 25
            b = root_a + (0.977 * pi * s - root_a) * (0.3 * t + 0.7 * t**1.619)
            b += s * 0.099 * sin(t * 11 + 4 * a) * sin(pi * t)
            u = (
                start
                - (part + 0.087 * cos(a * 2)) * sin(pi * t**0.937)
                - 0.123 * t
                + 0.023 * sin(17 * t + wave)
            )
            lift = (
                0.011
                + (0.039 + 0.031 * sin(wave + 7 * t)) * sin(pi * t)
                + 0.017 * fade(t, 0.041, 0.217)
            )
            p = cap(b, u).lerp(head, -lift + 0.067 * (1 - fade(t, 0, 0.121)))
            ps.append(p.lerp(knot, max(0, 4 * t - 3) ** 2))
        w = rand(0.0021, 0.0039)
        pipe(
            lambda u: spline(ps, u),
            lambda u: w * (0.041 + 0.959 * fade(u, 0, 0.173)) * fade(u, 1, 0.761),
            vary(hair),
            0,
            23,
            5,
        )
        strand(
            [p.lerp(head, -0.024) for p in ps],
            rand(0.00031, 0.00081),
            vary(shine, 0.71),
            22,
            4,
        )
    # Soft flyaway hairs lie across the boundary of the parted crown.
    # Curve fine locks over the crown from an off-centre part. The
    # tangents at both ends vanish into the cap rather than meeting in a ridge.
    for i in range(76):
        f = (i + rand(-0.36, 0.36)) / 76
        d = rand(0.911, 1.013)
        start = -0.961 + 1.988 * f
        phase = rand(0, tau)
        ps = []
        for j in range(21):
            t = j / 20
            b = start + (1.921 - start) * t**1.651
            angle = 0.213 * (1 - t) + s * (1.133 - 0.361 * f) * sin(pi * t * 0.889)
            angle += 0.046 * sin(9 * t + phase) * sin(t * pi)
            r = (
                1.039
                + 0.024 * sin(phase)
                + 0.119 * sin(pi * t) ** 0.61
                - 0.163 * exp(-((t / 0.111) ** 2))
            )
            p = pt(
                218 * r * sin(angle),
                13 + 259 * r * sin(b) * cos(angle),
                301 * r * cos(b) * cos(angle),
            )
            ps.append(p.lerp(knot, max(0, 4 * t - 3) ** 2))
        radius = rand(0.00151, 0.00363)
        pipe(
            lambda u: spline(ps, u),
            lambda u: radius * (0.041 + sin(pi * u) ** 0.431),
            vary(hair),
            0,
            22,
            5,
        )
        strand(
            [p.lerp(head, -0.026) for p in ps],
            rand(0.00027, 0.00061),
            vary(shine, 0.79),
            21,
            4,
        )
    for i in range(91):
        a = 0.171 + s * rand(0.041, 1.824)
        end = rand(0.934, 1.069)
        ps = []
        for j in range(9):
            t = j / 8
            p = cap(
                a + s * (0.3 - 0.433 * t + 0.079 * sin(7 * t + 0.31 * i)),
                end * (0.711 + 0.289 * t),
            )
            ps.append(p.lerp(head, -0.046 * sin(pi * t) - rand(0.003, 0.021)))
        strand(
            ps,
            rand(0.00041, 0.00123),
            vary(shine if i % 3 == 0 else hair, 0.679),
            12,
            4,
        )
    # A lock with a long S shape passes over the ear and curls at the jaw.
    for i in range(38):
        f = i / 37
        length = rand(0.469, 1.006)
        offset = rand(0, 5)
        controls = [
            (28, -67, 197),
            (94, -159, 169),
            (149, -173, 117),
            (181, -113, 62),
            (164, -137, -44),
            (189, -96, -109),
            (198, -47, -193),
            (181, -87, -236),
            (169, -99, -291),
            (193, -83, -331),
        ]
        ps = [
            pt(
                s * (x + 29 * f + 7 * sin(0.73 * j + offset)),
                y + 22 * f + 6 * cos(f * 7 + j * 0.91),
                z - 19 * f + 2 * offset,
            )
            for j, (x, y, z) in enumerate(controls)
        ]
        strand(
            [spline(ps, length * j / 19) for j in range(20)],
            rand(0.00054, 0.00176),
            vary(shine if i % 4 == 0 else hair, 0.593),
            23,
            4,
        )
    for i in range(21):
        phase = rand(0, 5)
        m = rand(-0.27, 0.03)
        ns = [
            pt(
                s * (203 + 18 * sin(phase + 9 * t)),
                -51 + 64 * t + 21 * sin(t * 6 + phase),
                89 - 307 * t + 17 * sin(7 * t + i),
            )
            for t in [j / 17 * (1 + m) for j in range(18)]
        ]
        strand(ns, rand(0.00036, 0.00089), vary(shine, 0.581), 17, 4)
for i in range(53):
    f = i / 52
    path = [
        (44, -62, 212),
        (24, -133, 213),
        (-43, -201, 178),
        (-111, -177, 114),
        (-163, -146, 54),
        (-191, -88, 14),
        (-197, -67, -49),
        (-187, -119, -127),
        (-209, -71, -197),
    ]
    ps = [
        pt(
            x + 31 * cos(f * 3.41 + j * 0.174),
            y - 17 * sin(f * 2.73 + j * 0.173),
            z + 23 * cos(f * 3.36 + j * 0.097),
        )
        for j, (x, y, z) in enumerate(path)
    ]
    end = rand(0.631, 1.021)
    strand(
        [spline(ps, end * u / 19) for u in range(20)],
        rand(0.0005, 0.00162),
        vary(shine if i % 4 == 0 else hair),
        24,
        5,
    )
turn = Q(Z, 0.351) @ Q(Y, -0.031) @ Q(X, -0.141)
for j in range(first, len(points)):
    points[j] = head + turn @ (points[j] - head)
calf = (0.076, 0.038, 0.022)
coat = (0.032, 0.028, 0.022)
leather = (0.039, 0.023, 0.014)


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
        (0, -0.021, 1.807, 0.071, 0.067),
        (0, -0.039, 1.918, 0.063, 0.061),
        (0, -0.043, 1.951, 0.066, 0.062),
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
        r = 0.092 + 0.018 * cos(tau * v) + 0.008 * j + 0.008 * sin(7 * a + 2 * j)
        return V(
            (
                r * sin(a),
                -0.026 - r * cos(a),
                1.781
                - 0.018 * j
                + 0.021 * sin(tau * v)
                - 0.043 * cos(a)
                + 0.031 * sin(a) * (-1) ** j,
            )
        )

    shell(9, 46, neckerchief, (0.082, 0.014, 0.009), 0, True)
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
                (0, 0.016, 1.223, 0.18, 0.147),
            )
        ]
        r = 0.009 * sin(18 * a + 4 * u)
        return V((sin(a) * (w + r), y - cos(a) * (d + r), z))

    shell(32, 21, welt, oily, 1, s > 0, 0.36)
    trim(lambda u: welt(u, 0), 0.005, leather, 27)
    stitches(lambda u: welt(u, 0.023), 24, 0.0016, brown)

    def lapel(u, v):
        ps = [
            V((s * x, y, z))
            for x, y, z in [
                (0.124, 0.119, 1.832),
                (0.147, 0.033, 1.839),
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
def collarwall(u, v):
    t = 0.867 + v * (tau - 1.734)
    r = 0.144 + 0.014 * u + 0.009 * cos(4 * t - u)
    return V(
        (
            r * sin(t),
            -0.011 - r * cos(t),
            1.753 + 0.081 * u - 0.052 * cos(t) + 0.013 * sin(3 * t + u),
        )
    )


shell(39, 13, collarwall, hide, 1, False, 0.324)
trim(lambda v: collarwall(1, v), 0.0061, calf, 44)
stitches(lambda v: collarwall(0.927, v), 41, 0.00167, brown)
bind("Spine")


def yoke(u, v):
    return V(
        (
            (v - 0.5) * 0.311,
            0.119 + 0.094 * sin(pi * u * 0.716) + 0.008 * cos(23 * v + u * 1.9),
            1.788 - 0.311 * u - 0.031 * sin(pi * v),
        )
    )


shell(22, 14, yoke, oily, 1)
trim(lambda t: yoke(1, t), 0.0046, calf)
stitches(lambda t: yoke(0.957, t), 22, 0.0016, brown)


# Saddle-stitched strap following the book all the way over the shoulder.
def baldric(u, v):
    path = [
        V(p)
        for p in [
            (0.223, 0.099, 1.241),
            (0.013, 0.231, 1.526),
            (-0.143, 0.152, 1.74),
            (-0.166, 0.028, 1.814),
            (-0.146, -0.159, 1.748),
            (-0.047, -0.191, 1.587),
            (0.086, -0.208, 1.424),
            (0.221, -0.163, 1.241),
        ]
    ]
    pos = spline(path, u)
    pos.x *= -1
    return pos + V((0.056, 0, -0.041 * cos(tau * u) * 0.831)) * (v - 0.5)


shell(7, 43, baldric, hide, 1, True, 0.376)
for i in (0, 1):
    trim(lambda t: baldric(t, i), 0.0047, calf, 39)
    stitches(lambda t: baldric(t, 0.093 + 0.811 * i), 69, 0.00144, brown)
ring(
    baldric(0.682, 0.5),
    0.037 * X + 0.026 * Z,
    0.023 * X - 0.029 * Z,
    0.0046,
    brass,
    9,
    5,
)


def satchel(center, w, d, h):
    def bag(u, v):
        def sq(t):
            return (1 if t > 0 else -1) * abs(t) ** 0.387

        f = tau * v
        return center + V(
            (
                w * sq(sin(f)) * sin(pi * u) ** 0.411,
                -d * sq(cos(f)) * sin(pi * u) ** 0.399,
                h * sq(-cos(pi * u)),
            )
        )

    shell(36, 18, bag, hide, 1, False, 0.3)
    for s in (-1, 1):
        trim(lambda t: bag(0.134 + t * 0.732, 0.49 + s * 0.12), 0.005, calf)
        stitches(lambda t: bag(0.129 + t * 0.736, 0.49 + s * 0.136), 17, 0.0013, linen)
        trim(lambda t: bag(0.14 + t * 0.72, 0.23 * s), 0.0041, calf)
    trim(lambda t: bag(0.477, 0.304 + 0.392 * t), 0.006, calf)
    stitches(lambda t: bag(0.523, 0.319 + 0.362 * t), 26, 0.0015, brown)
    medallion(center + Y * d, Y, 0.022)


bind("Body")
loft(
    [
        (0, 0.011, 1.013, 0.051, 0.064),
        (0, 0.011, 1.073, 0.157, 0.119),
        (0, 0.011, 1.166, 0.181, 0.137),
        (0, 0.003, 1.308, 0.158, 0.134),
    ],
    grain,
    0,
    29,
    17,
    0.003,
)
bind("Body")
for j in range(2):
    belt = loft(
        [
            (0, 0.002, 1.171 + 0.053 * j, 0.188, 0.164),
            (0, 0.003, 1.217 + 0.053 * j, 0.186, 0.166),
        ],
        hide,
        1,
        39,
        4,
    )
    for u in (0, 1):
        trim(lambda u1: belt(u, u1), 0.0046, calf, 41)
    studs(lambda t: belt(0.51, t), 17, 0.0041, brass)
    ring(
        V((-0.027, -0.169, 1.202 + j * 0.053)),
        0.034 * X + 0.025 * Z,
        0.034 * X - 0.025 * Z,
        0.0042,
        brass,
        4,
        5,
    )
# Twin folded shirt tabs and the throat clasp that keeps the bells out
# of the scarf. The rear waistline follows the seat, not a straight cut.
bind("Spine")
for s in (-1, 1):

    def flap(u, v):
        a = 0.11 + 0.089 * u
        return V(
            (
                s * a * (0.774 + 0.369 * v),
                -0.063 - 0.164 * u + 0.053 * v,
                1.784 - 0.501 * u + 0.046 * v,
            )
        )

    shell(7, 16, flap, hide, 1, s < 0)
    stitches(lambda u: flap(u, 0.941), 29, 0.00136, brown)

    def tongue(u, v):
        path = [
            V((s * x, y, z))
            for x, y, z in [
                (0.116, -0.072, 1.788),
                (0.119, -0.129, 1.731),
                (0.072, -0.169, 1.664),
            ]
        ]
        return spline(path, u) + X * s * (v - 0.5) * 0.073 * (1 - u)

    shell(8, 11, tongue, grain, 0, s < 0)
    trim(lambda t: tongue(t, 0.971), 0.0023, leather, 13)
# Buckled calf-high boots, rolled soles and pleats below the open tails.
legs = {}
for s in (-1, 1):
    h = str(s)
    hip = V((s * 0.103, 0.003, 1.122))
    knee = V((s * 0.157, -s * 0.044 - 0.068, 0.596))
    ankle = V((s * 0.208, -s * 0.084, 0.129))
    legs[s] = hip, knee, ankle
    hinge("Thigh." + h, hip)
    breeches = loft(
        [
            row(hip, 0.112, 0.114),
            row(hip.lerp(knee, 0.28), 0.115, 0.114),
            row(hip.lerp(knee, 0.748), 0.094, 0.099),
            row(knee - Z * 0.044, 0.081, 0.091),
        ],
        grain,
        0,
        27,
        13,
        0.0031,
    )
    oval(knee, X * 0.082, Y * 0.093, Z * 0.082, coat)
    hinge("Shin." + h, knee, "Thigh." + h)

    def boot(u, v):
        a = tau * v
        w = spline([0.079, 0.092, 0.086, 0.069, 0.056, 0.053, 0.058], u)
        w += 0.0041 * cos(38 * u + 2 * sin(a * 3 - 3 * u)) + 0.002 * sin(63 * u + 9 * a)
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
    for j in (0.469, 0.829, 0.898):
        trim(lambda t: boot(j + 0.016 * sin(tau * t), t), 0.0081, leather, 31)
        medallion(boot(j, 0.189 * s), s * X, 0.0114, brass)
    hinge("Foot." + h, ankle, "Shin." + h)
    rot = Q(Z, 0.217 * s - 0.147)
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
    b = V((0.307, 0.019, 1.349)) if s == 1 else V((-0.343, 0.031, 1.339))
    c = V((0.377, -0.141, 1.031)) if s == 1 else V((-0.389, -0.103, 1.035))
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
    fore = sleeve(b, c, 0.072, grain)

    def cuff(u, v):
        p = fore(0.233 + 0.741 * u, v)
        return p.lerp(b.lerp(c, 0.233 + 0.741 * u), -0.127 + 0.191 * u**4)

    shell(29, 16, cuff, oily, 1, True, 0.382)
    for j in (0.026, 0.113, 0.891, 0.966):
        trim(lambda t: cuff(j, t), 0.0048, calf, 28)
    trim(lambda t: cuff(t, s * 0.223), 0.005, calf, 17)
    studs(lambda t: cuff(t, s * 0.223), 5, 0.006, brass)
    stitches(lambda t: cuff(t, s * 0.239), 17, 0.00132, brown)
    shell(23, 4, lambda u, v: c.lerp(cuff(1, v), u), collar, 0)
    oval(c, 0.042 * X, 0.041 * Y, 0.043 * Z, skin, 0, 15, 9)
    hinge("Hand." + h, c, "Forearm." + h)
    grip = V((0.372, -0.172, 0.941)) if s > 0 else V((-0.404, -0.133, 0.948))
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
                        (0.021, 0.002, 0),
                        (0.019, 0.021, 0.001),
                        (0.004, 0.031, 0.002),
                        (-0.016, 0.025, 0.004),
                        (-0.018, 0.006, 0.005),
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
# A graduated peal. Each bell has a hollow flare, bead, wire loop and
# its own hinge. The sash shares the trotting cadence of the calf bells.
bellmounts = []


def bell(p, size, owner):
    bind(owner)
    ring(p + 0.004 * Z, 0.009 * X, 0.012 * Z, 0.0023, brass, 16, 5)
    hinge("Bell." + str(len(bellmounts)), p, owner)
    bellmounts.append(p)

    def skirt(u, v):
        r = spline(
            [
                0.003,
                0.014,
                0.016,
                0.017,
                0.023,
                0.026,
                0.023,
                0.018,
                0.014,
                0.011,
                0.004,
            ],
            u,
        )
        z = spline(
            [
                0,
                -0.006,
                -0.014,
                -0.022,
                -0.033,
                -0.036,
                -0.038,
                -0.032,
                -0.023,
                -0.011,
                -0.004,
            ],
            u,
        )
        return p + size * (r * (X * sin(v * tau) - Y * cos(v * tau)) + z * Z)

    shell(
        19,
        11,
        skirt,
        lambda u, v: shade(gilt, 0.83 + 0.17 * sin(tau * v) if u < 0.48 else 0.29),
        3,
        True,
    )
    for j in (0.113, 0.399, 0.489):
        trim(lambda t: skirt(j, t), size * 0.00192, brass, 19)
    rod(p, p - 0.039 * size * Z, 0.0021 * size, brass, 3, 1, 5)
    bead(p - 0.041 * size * Z, 0.0061 * size, gold, 3, 9)


for s in (-1, 1):
    k = str(s)
    bind("Thigh." + k)
    a, b, _ = legs[s]

    def garter(u, v):
        f = 0.307 + 0.134 * v + s * 0.063 * sin(u * tau)
        return a.lerp(b, f) + V((0.119 * sin(tau * u), -0.121 * cos(tau * u), 0))

    shell(6, 37, garter, hide, 1, True)
    for j in (0, 1):
        trim(lambda t: garter(t, j), 0.0034, calf, 36)
    studs(lambda t: garter(t, 0.517), 13, 0.0039, brass)
    ring(garter(0.114 * s, 0.517), 0.021 * X + 0.019 * Y, 0.023 * Z, 0.0037, brass, 6)

    def patch(u, v):
        p = a.lerp(b, 0.767 + 0.241 * u)
        angle = (v - 0.5) * 1.73
        return p + X * (0.096 * sin(angle)) - Y * (0.109 * cos(angle))

    shell(16, 17, patch, grain, 0, True)
    for i in (0.036, 0.964):
        stitches(lambda t: patch(t, i), 23, 0.00167, leather)
        stitches(lambda t: patch(i, t), 19, 0.00167, leather)
    bind("Spine")

    def shoulder(u, v):
        return (
            spline(
                [
                    V((s * x, y, z))
                    for x, y, z in [
                        (0.173, 0.118, 1.208),
                        (0.177, 0.15, 1.517),
                        (0.153, 0.097, 1.727),
                        (0.175, 0, 1.79),
                        (0.159, -0.131, 1.679),
                        (0.127, -0.179, 1.519),
                        (0.156, -0.13, 1.232),
                    ]
                ],
                u,
            )
            + (v - 0.5) * X * 0.053
        )

    shell(7, 38, shoulder, hide, 1, s < 0, 0.299)
    for j in (0.013, 0.981):
        trim(lambda t: shoulder(t, j), 0.0037, calf, 34)
        stitches(lambda t: shoulder(t, j), 41, 0.0014, brown)
    ring(shoulder(0.804, 0.5), 0.024 * X, 0.019 * Z, 0.0041, brass, 6)
    bell(shoulder(0.863, 0.5) - Y * 0.011, 1, "Spine")
    bell(arms[s][0].lerp(arms[s][1], 0.516) + s * 0.084 * X, 0.81, "Sleeve." + k)
    for i in range(2):
        p = arms[s][1].lerp(arms[s][2], 0.669 + 0.219 * i) + s * X * 0.061 - Y * 0.041
        bell(p, 0.719 - 0.073 * i, "Forearm." + k)
    bell(legs[s][-1] + s * 0.069 * X - 0.009 * Y + 0.011 * Z, 0.671, "Shin." + k)
hinge("Pouch", V((0.191, -0.013, 1.201)))
satchel(V((0.213, 0.013, 1.137)), 0.057, 0.109, 0.117)
for j in range(4):
    p = V((0.081 + 0.037 * j, -0.147 + 0.011 * j, 1.276 + 0.009 * j))
    q = p + V((0.049, 0, -0.216))
    ring(p, X * 0.012, Z * 0.013, 0.0046, steel, 16)
    rod(p - Z * 0.013, q, 0.0054, steel, 2, 7, 7)
    rod(p.lerp(q, 0.467), q - Z * 0.021, 0.0142, oily, 1, 9)
    for h in (0.471, 0.881):
        ring(p.lerp(q, h), 0.014 * X, 0.015 * Y, 0.0027, brass, 13)
hinge("Sash", V((0.036, -0.15, 1.166)))
for j in range(3):
    bind("Sash")

    def ribbon(u, v):
        return V(
            (
                0.039
                + j * 0.021
                + (v - 0.5) * 0.041
                + 0.033 * u
                + 0.017 * sin(7 * u + j),
                -0.181 - 0.036 * u + 0.009 * cos(13 * v + 4 * u + j),
                1.166 - (0.314 + 0.061 * j) * u + 0.017 * cos(tau * v),
            )
        )

    shell(9, 24, ribbon, (0.077, 0.014, 0.008), 0, True, 0.431)
    for k in (0.067, 0.911):
        trim(lambda t: ribbon(t, k), 0.0027, (0.113, 0.026, 0.012), 22)
    bell(ribbon(1, 0.5), 0.514, "Sash")
# Tithe chest. Build the jointed handle through the closed hand,
# then fit leather straps, rolled seams and a brass strike plate.
hinge("Case", hook, "Hand.-1")
center = hook - 0.281 * Z


def chest(u, v):
    def sq(x):
        return (1 if x > 0 else -1) * abs(x) ** 0.138

    r = sin(pi * u) ** 0.138
    return center + V(
        (
            0.099 * sq(sin(v * tau)) * r,
            -0.221 * sq(cos(v * tau)) * r,
            0.173 * sq(-cos(pi * u)),
        )
    )


shell(
    74,
    41,
    chest,
    lambda u, v: shade(coat, 0.69 + 0.31 * sin(37 * u + 41 * v)),
    1,
    False,
    0.399,
)


def outline(y, x, z, scale):
    return [
        center + V((x * i * scale, y, z * k * scale))
        for i, k in [
            (-0.92, -1),
            (-1, -0.91),
            (-1, 0.91),
            (-0.92, 1),
            (0.92, 1),
            (1, 0.91),
            (1, -0.91),
            (0.92, -1),
            (-0.92, -1),
        ]
    ]


for s in (-1, 1):
    for f in (0.816, 0.957):
        ps = outline(s * 0.219 * f, 0.097, 0.174, 1)
        for a, b in zip(ps, ps[1:]):
            rod(a, b, 0.0069, calf, 1, 3, 7)
    for i in (-1, 1):
        p = center + V((s * 0.079, -0.209, 0.153 * i))
        bead(p, 0.027, brass, 3, 13)
        bead(p - Y * 0.024, 0.0063, gilt, 3, 9)
        p = center + V((s * 0.089, 0, 0.167 * i))
        rod(p - Y * 0.197, p + Y * 0.197, 0.0059, leather, 1, 13, 8)
        stitches(
            lambda t: p + Y * (0.394 * t - 0.197) + Z * i * 0.006, 29, 0.00183, brown
        )
    p = hook + s * 0.101 * Y
    line(
        [hook, p, p + s * Y * 0.024 - Z * 0.023, p + s * Y * 0.029 - Z * 0.089],
        0.0143,
        oily,
        1,
        24,
        9,
    )
    ring(p + s * Y * 0.031 - Z * 0.091, 0.016 * Y, 0.016 * Z, 0.0041, brass, 18)
    ring(center + s * Y * 0.214, 0.028 * X, 0.029 * Z, 0.0041, brass, 6)
    rod(
        center + s * Y * 0.221 - Z * 0.163,
        center + s * Y * 0.221 + Z * 0.163,
        0.006,
        calf,
        1,
        11,
        8,
    )
    for j in (1, -1):
        bead(center + s * Y * 0.222 + j * Z * 0.031, 0.0081, gilt, 3, 9)
impact = center + V((0.079, -0.209, -0.153))
for s in (-1, 1):
    for k in (-1, 1):
        p = center + X * 0.098 * s + Y * 0.139 * k
        rod(p - Z * 0.166, p + Z * 0.166, 0.0047, calf, 1, 13)
        stitches(
            lambda t: p + Y * k * 0.012 + Z * (t - 0.5) * 0.316, 27, 0.00153, brown
        )
        for j in (-1, 1):
            bead(p + Z * j * 0.143, 0.0076, brass, 3, 8)
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Watch case")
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
obj = bpy.data.objects.new("Netta Aster", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = {"Idle": 113, "Move": 44, "Attack": 92, "Hit": 26, "Victory": 106, "Yield": 79}


def pose(action, t, r, key, beat):
    f = counts[action]

    def pulse(a, b, c, d):
        return beat(action, a / f, b / f, c / f, d / f)

    idle = sin(r) * (action == "Idle")
    listen = beat("Idle", 0.08, 0.391, 0.589, 0.951)
    step = action == "Move"
    walk = sin(r) * step
    stride = cos(r) * step
    wave = sin(2 * r) * step
    attack = action == "Attack"
    weigh = attack * pulse(1, 16, 19, 38)
    draw = attack * pulse(13, 27, 31, 44)
    plant = attack * pulse(25, 43, 52, 79)
    strike = attack * pulse(31, 47, 47, 68)
    rush = attack * pulse(37, 47, 47, 61)
    settle = attack * pulse(47, 59, 65, 89)
    win = action == "Victory"
    survey = win * pulse(1, 29, 65, 103)
    decree = win * pulse(27, 46, 61, 84)
    recoil = (action == "Hit") * pulse(0, 6, 8, 23)
    recover = (action == "Hit") * pulse(8, 14, 17, 26)
    fall = beat("Yield", 0.031, 0.669)
    bow = beat("Yield", 0.381, 0.939)
    q = Q(Z, 0.079 * walk - 0.154 * draw + 0.149 * strike) @ Q(
        X, 0.039 * plant + 0.076 * fall
    )
    sq = Q(
        X,
        0.136 * plant
        + 0.171 * strike
        - 0.113 * draw
        - 0.139 * decree
        + 0.317 * bow
        - 0.196 * recoil
        + 0.171 * recover
        - 0.023 * idle,
    ) @ Q(
        Z,
        -0.159 * walk
        + 0.382 * strike
        - 0.368 * draw
        + 0.253 * recoil
        - 0.164 * survey
        + 0.143 * listen,
    )
    shift = V(
        (
            0.029 * walk - 0.026 * plant + 0.047 * draw,
            -0.387 * plant
            - 0.183 * strike
            + 0.073 * recoil
            - 0.037 * recover
            - 0.057 * fall,
            -0.041 * walk * walk
            - 0.025 * step
            - 0.109 * plant
            - 0.073 * strike
            - 0.041 * recoil
            - 0.061 * recover
            - 0.251 * fall
            - 0.009 * idle,
        )
    )
    key("Body", q, shift)
    key("Spine", sq)
    key(
        "Head",
        Q(
            Z,
            -0.084 * idle
            - 0.271 * plant
            - 0.476 * strike
            + 0.141 * draw
            - 0.593 * weigh
            - 0.679 * survey
            + 0.421 * decree
            - 0.327 * recoil
            + 0.239 * bow
            - 0.486 * listen,
        )
        @ Q(
            X,
            0.341 * survey
            + 0.163 * weigh
            - 0.498 * decree
            + 0.097 * draw
            - 0.179 * strike
            - 0.119 * recoil
            + 0.112 * recover
            + 0.361 * bow
            + 0.057 * wave
            + 0.137 * listen,
        ),
    )
    key(
        "Pouch",
        Q(
            X,
            0.164 * walk
            - 0.179 * plant
            + 0.137 * recoil
            + 0.043 * idle
            + 0.093 * survey
            - 0.063 * bow,
        ),
    )
    key(
        "Sash",
        Q(
            X,
            -0.211 * walk
            - 0.173 * draw
            - 0.481 * strike
            - 0.713 * fall
            + 0.199 * recoil
            + 0.029 * idle
            - 0.191 * survey
            + 0.173 * settle,
        )
        @ Q(Y, 0.097 * wave - 0.183 * strike + 0.121 * survey + 0.187 * fall),
    )
    key("Case", Q())
    for j in range(len(bellmounts)):
        lag = (sin(r - 0.36 * j) - sin(-0.36 * j)) * (
            0.113 * (action == "Idle") + 0.327 * step
        )
        key(
            "Bell." + str(j),
            Q(
                X,
                lag
                + 0.241 * draw
                - 0.573 * strike
                + 0.493 * settle
                + 0.219 * survey
                - 0.411 * decree
                + 0.381 * recoil
                - 0.171 * recover
                - 0.233 * bow,
            )
            @ Q(
                Y,
                (-1) ** j
                * (
                    0.087 * idle
                    + 0.213 * walk
                    - 0.163 * draw
                    + 0.239 * strike
                    - 0.271 * settle
                    + 0.177 * recoil
                    + 0.133 * survey
                    - 0.207 * fall
                ),
            ),
        )
    for s in (-1, 1):
        h = str(s)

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
                s * (0.041 * plant * lead + 0.044 * fall),
                0.157 * s * stride
                + (-0.471 * plant - 0.139 * fall if lead else 0.271 * fall),
                0.113 * max(0, s * walk) ** 2
                + (
                    0.107 * attack * (pulse(22, 31, 34, 43) + pulse(52, 61, 67, 79))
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
            -Y + s * X * (0.137 + 0.161 * fall),
        )
        wrist = arms[s][-1]
        home = root + shift + q @ (spine - root + sq @ (wrist - spine))
        if lead:
            orient = Q(
                Z,
                0.041 * idle
                - 0.069 * walk
                + 0.091 * weigh
                - 0.263 * draw
                + 0.139 * settle
                + 0.169 * survey
                - 0.157 * recoil,
            ) @ Q(
                X,
                0.037 * idle
                + 0.187 * walk
                - 0.269 * weigh
                + 0.547 * draw
                + 0.11 * settle
                - 0.257 * decree
                - 0.177 * recoil
                + 0.179 * fall,
            )
            goal = home + V(
                (
                    -0.096 * recoil,
                    -0.097 * walk - 0.031 * idle - 0.113 * bow,
                    0.093 * recoil + 0.059 * step + 0.081 * fall,
                )
            )
            goal = goal.lerp(V((-0.484, -0.241, 1.316)), weigh)
            goal = goal.lerp(V((-0.604, 0.226, 1.293)), draw)
            goal = goal.lerp(V((-0.436, -0.363, 1.279 + 0.353 * decree)), survey)
            orient = orient.slerp(Q(X, -0.949), strike)
            goal = goal.lerp(V((-0.438, -0.703, 1.231)), settle)
            goal = goal.lerp(V((0, -1.69, 0.99)) - orient @ (impact - wrist), strike)
        else:
            goal = home + V(
                (
                    0.061 * recoil,
                    0.143 * walk - 0.019 * idle - 0.131 * bow,
                    0.031 * idle + 0.126 * recoil,
                )
            )
            goal = goal.lerp(V((0.167, -0.282, 1.368)), weigh)
            goal = goal.lerp(V((0.231, -0.413, 1.453)), draw)
            goal = goal.lerp(V((0.489, -0.217, 1.237)), strike)
            goal = goal.lerp(V((0.119, -0.309, 1.479 + 0.167 * decree)), survey)
            orient = (
                q
                @ sq
                @ Q(
                    X,
                    -0.491 * weigh
                    - 0.673 * draw
                    + 0.479 * strike
                    - 0.123 * settle
                    - 0.093 * bow
                    + 0.043 * idle
                    - 0.876 * survey,
                )
                @ Q(
                    Y,
                    0.267 * draw
                    + 0.291 * survey
                    + 0.179 * decree
                    + 0.061 * walk
                    - 0.234 * recoil,
                )
            )
        reach(
            arms[s],
            "Sleeve.",
            "Forearm.",
            "Hand.",
            goal,
            orient,
            0.794 * s * X - Z + 0.449 * Y,
            True,
        )
        for j in range(5):
            bend = (
                0.013 * recoil
                - 0.017 * bow
                + 0.011 * idle
                + 0.016 * walk
                + 0.021 * survey
                - 0.023 * draw
                if lead
                else 0.18 * recoil
                + 0.116 * walk
                - 0.287 * survey
                + 0.128 * strike
                + 0.213 * draw
                - 0.223 * bow
                + 0.077 * idle
            )
            key(f"Finger.{h}.{j}", Q(Y, s * bend * (1 - 0.149 * j)))


bake(rig, tuple(counts.values()), pose)
