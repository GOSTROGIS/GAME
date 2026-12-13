"""Two hands of the Hush Order. Silent infirmarian and fugitive witness."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z


def build(title, original_sha, painting, paint_sha, durations):
    iven = title == "Brother Iven"
    source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
    assert hashlib.sha256(source.read_bytes()).hexdigest() == original_sha
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    assert old.data.bones["upper_arm.R"] and old.data.bones["hand.L"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.object.armature_add(enter_editmode=True)
    rig = bpy.context.object
    rig.name = title
    joints = rig.data.edit_bones
    joints.remove(joints[0])
    points = []
    faces = []
    colors = []
    surfaces = []
    weights = {}
    rng = random.Random(80427 if iven else 39672)
    rand = rng.uniform
    joint = None

    def hinge(n, p, parent="Body", axis=Z):
        nonlocal joint
        joint = n
        j = joints.new(n)
        j.head = p
        j.tail = p + 0.051 * axis
        if parent:
            j.parent = joints[parent]

    def bind(n):
        nonlocal joint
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
            brass,
            gold,
            0.56 + 0.213 * sin(v * 7 + u * 12) + 0.139 * cos(32 * v - 6 * u),
        )

    def porcelain(u, v):
        return shade(wax, 0.896 + 0.073 * sin(v * 12 + u * 4) + 0.054 * cos(41 * v))

    def lining(u, v):
        return shade(coal, 0.811 + 0.394 * sin(7 * v + u))

    def leaf(p, d, width, n, c=gold):
        x = d.cross(n).normalized()

        def bud(u, v):
            size = (0.005 + sin(pi * u) ** 0.853) * width
            return (
                p + d * u + size * (x * cos(tau * v) + n * (0.39 * sin(tau * v) + 0.21))
            )

        shell(5, 6, bud, c, 3, x.cross(n).dot(d) < 0)

    def lozenge(p, x, y, z, c):
        def cut(u, v):
            a = tau * v
            return (
                p + (1 - abs(2 * u - 1)) * (x * cos(a) + y * sin(a)) + z * (2 * u - 1)
            )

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

    # Reproject the exposed cheek. Keep the eye whites, lips and lashes separate.
    import numpy as np

    assert hashlib.sha256(painting.read_bytes()).hexdigest() == paint_sha
    photo = bpy.data.images.load(str(painting))
    pixels = np.empty(len(photo.pixels), dtype=np.float32)
    photo.pixels.foreach_get(pixels)
    pixels = pixels.reshape(photo.size[1], photo.size[0], 4)[::-1, :, :3]

    def pigment(x, z):
        # The infirmarian leans to the right of the canvas. Aven lowers his gaze.
        if iven:
            xp = 488.3 + 0.341 * abs(x) - 0.061 * z
            yp = 154.7 - 0.337 * z - 0.074 * abs(x)
        else:
            xp = 537.4 - 0.334 * abs(x) - 0.024 * z
            yp = 172.6 - 0.327 * z - 0.014 * abs(x)
        i, j = int(xp), int(yp)
        sampled = tuple(
            (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
            + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i))
            * (yp - j)
        )
        # Retain the ruddy undertones around the exposed temples.
        if iven:
            return sampled[0] * 1.267, sampled[1] * 1.019, sampled[2] * 0.893
        return sampled[0] * 1.24, sampled[1] * 0.984, sampled[2] * 0.886

    mm = 0.000485 if iven else 0.000478

    def pt(x, y, z):
        return head + mm * V((x, y, z))

    skin = (0.196, 0.116, 0.067) if iven else (0.186, 0.099, 0.056)
    profiles = [
        (-281, 0.5, -173, 0.5),
        (-269, 72, -153, 76),
        (-245, 117, -104, 124),
        (-211, 151, -61, 162),
        (-173, 167, -39, 179),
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
    if iven:
        profiles = [
            (-281, 1, -170, 0.1),
            (-270, 64, -141, 76),
            (-242, 115, -109, 114),
            (-207, 147, -65, 146),
            (-173, 161, -39, 171),
            (-121, 167, -18, 191),
            (-79, 187, -3, 211),
            (-41, 199, 4, 213),
            (0, 194, 11, 217),
            (59, 189, 14, 224),
            (114, 183, 19, 219),
            (176, 171, 17, 198),
            (234, 138, 24, 161),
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
        f = -22 * g(x - 113, z + 62, 56, 42) + (14 if iven else 18) * g(
            x - 132, z + 129, 39, 46
        )
        f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
        f += 5 * g(x - 16, z - 64, 7, 31)
        f -= (
            21 * g(x, z - 16, 22, 69)
            + 36 * g(x, z + 38, 27, 52)
            + 39 * g(x, z + 87, 35, 34)
        )
        f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
        f += (7 if iven else 9) * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
        f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
        f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
        f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
            x - 154, z - 11 + 0.211 * (x - 143), 29, 4
        )
        f -= 8 * g(x, z + 243, 69, 18)
        for k in range(3):
            f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
        if iven:
            f -= 6 * g(x, z + 83, 32, 41) + 9 * g(x - 72, z - 39, 43, 19)
            f += (
                8 * g(x - 137, z + 105, 56, 69)
                + 8 * g(x - 107, z + 147, 34, 39)
                + 7 * g(x - 132, z + 56, 41, 33)
            )
            f += 3 * g(x - 93 + 0.27 * (z + 186), z + 179, 7, 34)
        else:
            f -= (
                14 * g(x, z + 39, 21, 55)
                + 8 * g(x - 16, z + 91, 21, 21)
                + 11 * g(x - 72, z - 33, 52, 16)
            )
            f += (
                9 * g(x - 71, z + 5, 47, 24)
                + 13 * g(x - 134, z + 128, 32, 42)
                + 9 * g(x - 91 + 0.417 * (z + 153), z + 149, 7, 41)
            )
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
        return mix(
            shade(skin, 0.597 + 0.079 * cos(9 * v + u * 3)),
            shade(pigment(x, z), 0.484 if iven else 0.518),
            exposed,
        )

    bind("Head")
    first = len(points)
    shell(149, 127, skinpoint, complexion, 0, False, 0.051)
    for s in (-1, 1):

        def aperture(u, v):
            x = 33 + 95 * u
            z = (
                (11 if iven else 7) * u
                - 8
                + sin(pi * u) * (-11 + (27 if iven else 29) * v)
            )
            return facepos(
                s * x, z, 1.753 + 10 * sin(pi * u) * (0.811 + 0.247 * sin(v * pi))
            )

        def gaze(u, v):
            x, y, z = (aperture(u, v) - head) / mm
            d = ((abs(x) - 81 - s * 2.5) ** 2 + (z - 2) ** 2) ** 0.5
            if d < 8:
                return black
            if d < 15:
                return (0.026, 0.018, 0.013)
            if d < 16.2:
                return dark
            return mix((0.291, 0.209, 0.167), flesh, abs(2 * u - 1))

        shell(16, 43, aperture, gaze, 0, s > 0)
        for k in (0, 1):

            def cover(u, v):
                p = aperture(u, k)
                x, y, z = (p - head) / mm
                q = facepos(x, z + (18 if k else -15) * sin(pi * u), -0.523)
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
        bead(aperture(0.485 + 0.031 * s, 0.697) - Y * 0.0008, 0.00146, wax, 2, 8)
        for j in range(19):
            x = 21 + j * 5.9
            z = (29 if iven else 21) + 16 * sin(j * pi / 18) + 4 * s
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
            0.00057,
            shade(flesh, 0.716),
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
        x = (138 if iven else 143) * (u - 0.5)
        z = (
            -171
            - (11 if iven else 8) * abs(2 * u - 1) ** 2
            + sin(pi * u)
            * (((18 if iven else 14) if k else -21) * v + 2.46 * cos(5 * pi * u) * v)
        )
        return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))

    for k in (0, 1):

        def tone(u, v):
            x, y, z = (mouth(u, v, k) - head) / mm
            return mix((0.106, 0.036, 0.028), pigment(x, z), 0.211 + 0.323 * v)

        shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
    line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)

    for s in (-1, 1):
        for i in range(5 if iven else 3):
            strand(
                [
                    facepos(s * (114 + 8 * j), -7 - 4 * i + j * (4 - 1.44 * i), 1.17)
                    for j in range(6)
                ],
                0.00058,
                shade(skin, 0.411),
                11,
                4,
            )
    for j in range(3):
        strand(
            [
                facepos(
                    k * 9, 78 + 22 * j + 0.0018 * (k * 9) ** 2 + 3.07 * sin(k / 2), 1.34
                )
                for k in range(-11, 12)
            ],
            0.00057 if iven else 0.00039,
            shade(flesh, 0.483),
            22,
            4,
        )
    hair = (0.051, 0.042, 0.035) if iven else (0.008, 0.006, 0.005)
    shine = (0.187, 0.169, 0.146) if iven else (0.034, 0.029, 0.021)

    def cap(a, t):
        k = cos(a)
        edge = 11 + 166 * k - 51 * k * k + 17 * cos(4 * a) - 19 * sin(2 * a)
        z = 283 + (edge - 283) * t**1.91
        w, y, d = section(z)
        x = w * sin(a)
        depth = (
            y
            - d * k * max(0.0001, abs(k)) ** (-0.214)
            + feature(x, z) * fade(k, 0.183, 0.762)
        )
        return pt(x, depth, z).lerp(head, -(0.041 if iven else 0.077))

    shell(
        64,
        24,
        lambda u, v: cap(tau * v, u),
        lambda u, v: shade(hair, 0.871 + 0.278 * cos(81 * v + 7 * u)),
        0,
        True,
    )
    for s in (-1, 1):
        for j in range(67):
            f = j / 66
            ps = []
            for k in range(17):
                u = k / 16
                a = -0.763 + 2.91 * u
                x = s * (f * 1.376 + 0.086 * sin(13 * u + f * 9))
                r = rand(0.011, 0.061) + (
                    0.037 * sin(21 * u + f * 7) if not iven else 0
                )
                p = pt(227 * sin(x), 18 + 278 * sin(a) * cos(x), 317 * cos(a) * cos(x))
                ps.append(p.lerp(head, -r))
            strand(ps, rand(0.004, 0.0093), vary(hair), 15, 5)
            strand(
                [p.lerp(head, -0.054) for p in ps],
                rand(0.00087, 0.00151),
                vary(shine, 0.719),
                16,
                4,
            )
        for j in range(32):
            u = j / 31
            if iven:
                path = [
                    (-64, -191, 141),
                    (-49, -217, 174),
                    (41, -206, 203),
                    (136, -156, 166),
                    (188, -111, 126),
                    (214, -37, 75),
                    (206, 51, 17),
                    (193, 116, -73),
                ]
            else:
                path = [
                    (16, -216, 134),
                    (43, -232, 183),
                    (94, -231, 146),
                    (136, -218, 91),
                    (174, -187, 47),
                    (182, -129, -48),
                    (213, -81, -98),
                    (241, -64, -193),
                    (239, -69, -249),
                ]
            ps = [
                pt(
                    s * (x + rand(-13, 13)),
                    y + u * 89 + rand(-16, 16),
                    z + u * 51 + rand(-17, 17),
                )
                for x, y, z in path
            ]
            strand(ps, rand(0.0024, 0.0084), vary(hair), 19, 5)
            strand(
                [p.lerp(head, -0.041) for p in ps],
                rand(0.00081, 0.00151),
                vary(shine, 0.71),
                19,
                4,
            )
        if iven:
            for j in range(14):
                ps = [
                    pt(
                        s * (191 + 14 * sin(8 * t + j)),
                        -89 + 4 * j + 29 * t,
                        126 - 231 * t + 11 * sin(9 * t),
                    )
                    for t in [k / 12 for k in range(13)]
                ]
                strand(ps, rand(0.0017, 0.0037), vary(shine, 0.716), 14, 4)
        else:
            for j in range(35):
                a = 0.966 + 2.169 * j / 34
                ps = [
                    pt(
                        s * (211 + 27 * sin(12 * t + j)) * sin(a),
                        23 - (243 + 19 * cos(16 * t + j)) * cos(a),
                        167 - 546 * t + 19 * sin(12 * t + j),
                    )
                    for t in [k / 16 for k in range(17)]
                ]
                strand(ps, rand(0.0057, 0.0128), vary(hair), 19, 5)
                strand([p.lerp(head, -0.041) for p in ps], 0.00113, vary(shine), 19, 4)
            if s < 0:
                for j in range(9):
                    strand(
                        [
                            pt(
                                22 - 154 * t + 6 * sin(8 * t + j),
                                -219 - 27 * sin(4 * t) + rand(-6, 6),
                                164 - 181 * t + 14 * cos(3 * t + j),
                            )
                            for t in [k / 13 for k in range(14)]
                        ],
                        rand(0.00074, 0.00191),
                        vary(hair),
                        14,
                        4,
                    )
    # The top fold bridges the nose, with slack at the cheeks. Give the cloth
    # seven uneven gathers that converge under the ear on the tied side.
    shroud = (0.243, 0.194, 0.147) if iven else (0.008, 0.008, 0.009)

    def veil(u, v):
        a = tau * v
        k = cos(a)
        fold = (
            0.007 * sin(31 * u + 5 * sin(a) + 2 * cos(a * 4))
            + 0.003 * cos(46 * u - 5 * a)
            + 0.003 * sin(a * 11 + 5 * u)
        )
        w = 0.104 + 0.027 * u + 0.009 * sin(u * pi) + fold
        d = 0.129 + 0.019 * u + fold - 0.017 * u**3
        bridge = 0.037 * max(0, k) ** 11 * exp(-3 * u)
        return head + V(
            (
                w * sin(a),
                0.004 - d * k - bridge,
                -0.042
                + 0.027 * max(0, k) ** 9
                - 0.167 * u
                + 0.015 * sin(a)
                + 0.011 * sin(7 * a + u * 9) * u,
            )
        )

    shell(
        72,
        51,
        veil,
        lambda u, v: shade(
            shroud, 0.906 + 0.113 * sin(31 * u + 7 * v) + 0.091 * cos(124 * v + 4 * u)
        ),
        0,
        True,
        0.323,
    )
    for j in (0, 1):
        trim(lambda v: veil(j, v), 0.0037, shade(shroud, 1.36), 63)
        stitches(lambda v: veil(0.027 + 0.94 * j, v), 67, 0.00105, shade(shroud, 0.66))
    turn = (
        Q(Z, -0.227 if iven else 0.227)
        @ Q(Y, -0.183 if iven else 0.039)
        @ Q(X, -0.046 if iven else 0.089)
    )
    for j in range(first, len(points)):
        points[j] = head + turn @ (points[j] - head)

    # Slit undercoats and an asymmetric hem. The two front falls and two back pleats
    # are cut free at the waist so that each knee can clear its own panel.
    calf = (0.066, 0.034, 0.017)
    coat = (0.151, 0.126, 0.104) if iven else (0.011, 0.012, 0.013)
    leather = (0.036, 0.024, 0.016)

    def oily(u, v):
        return shade(
            leather,
            0.978
            + 0.231 * sin(52 * u - 12 * v)
            + 0.247 * cos(53 * v + 11 * u)
            + 0.149 * sin(75 * u - 62 * v),
        )

    length_skirt = 0.951 if iven else 0.837
    bind("Spine")
    loft(
        [
            (0, 0, 1.672, 0.104, 0.091),
            (0, -0.021, 1.807, 0.081, 0.073),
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
            (0, 0, 1.659, 0.212 if iven else 0.239, 0.154),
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
                    1.808
                    - 0.018 * j
                    + 0.021 * sin(tau * v)
                    - 0.043 * cos(a)
                    + 0.031 * sin(a) * (-1) ** j,
                )
            )

        shell(
            9,
            46,
            neckerchief,
            (0.186, 0.163, 0.137) if iven else (0.008, 0.008, 0.008),
            0,
            True,
        )
        trim(lambda t: neckerchief(t, 0.12), 0.0022, collar, 39)
    for s in (-1, 1):

        def welt(u, v):
            a = s * (0.514 + 0.224 * u + (pi - 0.472 - 0.224 * u) * v)
            x, y, z, w, d = [
                spline(vals, u)
                for vals in zip(
                    (0, 0.003, 1.711, 0.217, 0.139),
                    (0, 0.013, 1.601, 0.233, 0.173),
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
            p = V(
                (
                    s * (0.119 - 0.071 * u),
                    0.121 - 0.297 * sin(pi * u * 0.481),
                    1.778 - 0.134 * u,
                )
            )
            return p + (v - 0.5) * V((0.089, -0.019, 0.037))

        shell(7, 17, lapel, shroud, 0, s > 0, 0.287)
    glove = skin
    iron = (0.073, 0.061, 0.049)
    vellum = (0.271, 0.218, 0.146)

    def habit(u, v):
        return shade(
            (0.186, 0.159, 0.136) if iven else (0.014, 0.012, 0.013),
            0.963
            + 0.158 * sin(29 * u + 6 * v)
            + 0.148 * cos(71 * v - 12 * u)
            + 0.104 * sin(82 * u + 22 * v),
        )

    def worn(u, v):
        return shade(
            (0.031, 0.019, 0.013) if iven else (0.011, 0.009, 0.008),
            0.866 + 0.148 * cos(46 * v + 7 * u) + 0.119 * sin(56 * u - 9 * v),
        )

    for j in range(4):

        def cowl(u, v):
            a = tau * v
            w = 0.12 + 0.027 * j + 0.021 * sin(pi * u * 0.573) + 0.011 * sin(6 * a + u)
            d = (
                0.143
                + 0.019 * j
                + 0.022 * sin(pi * u * 0.721)
                + 0.007 * cos(9 * a - 5 * u)
            )
            return V(
                (
                    w * sin(a),
                    -0.027 - d * cos(a),
                    1.858
                    - 0.036 * j
                    - 0.078 * u
                    - 0.083 * cos(a)
                    + 0.037 * sin(2 * a + j * 3)
                    + 0.009 * sin(12 * a - u),
                )
            )

        shell(48, 13, cowl, habit, 0, True, 0.344)
        trim(lambda t: cowl(1, t), 0.0037, shade(shroud, 0.709), 38)
        stitches(lambda t: cowl(0.946, t), 51, 0.00129, shade(shroud, 1.311))
    for s in (-1, 1):
        hinge("Cape." + str(s), V((s * 0.153, 0.011, 1.708)), "Spine")
        if iven:

            def band(u, v):
                a = pi * v
                return V(
                    (
                        s * (0.131 + (0.04 + 0.126 * sin(pi * u * 0.519)) * sin(a)),
                        0.019 - (0.121 + 0.047 * u) * cos(a),
                        1.766 - 0.069 * u + 0.047 * sin(a) - 0.031 * cos(a),
                    )
                )

            shell(28, 11, band, habit, 0, s > 0, 0.299)
            trim(lambda v: band(1, v), 0.0041, linen, 31)
            stitches(lambda t: band(0.857, t), 29, 0.00142, brown)
        else:

            def cape(u, v):
                t = pi * v
                r = 0.013 * sin(t * 13 + 4 * u) + 0.007 * cos(t * 19 - 3 * u)
                return V(
                    (
                        s * (0.029 + 0.051 * u + (0.101 + 0.181 * u + r) * sin(t)),
                        0.021 - (0.176 + 0.073 * u + r) * cos(t),
                        1.807
                        - 0.343 * u
                        + 0.079 * sin(t)
                        - 0.041 * cos(t)
                        + 0.016 * sin(11 * t + 2 * u) * u,
                    )
                )

            shell(48, 26, cape, worn, 0, s > 0, 0.543)
            trim(lambda t: cape(t, 0), 0.0058, calf, 27)
            trim(lambda t: cape(0.967, t), 0.0047, calf, 38)
            stitches(lambda v: cape(0.926, v), 53, 0.00153, brown)
            for i in range(61):
                p = cape(0.98, i / 61)
                line(
                    [p + 0.024 * Z, p, p - rand(0.016, 0.079) * Z + 0.016 * s * X],
                    0.0031,
                    vary(calf if i % 29 == 1 else coat),
                    0,
                    6,
                    4,
                )
    bind("Spine")

    def baldric(u, v):
        j = 1 if iven else -1
        ps = [
            V((x * j, y, z))
            for x, y, z in [
                (-0.173, 0.111, 1.233),
                (-0.023, 0.211, 1.479),
                (0.136, 0.149, 1.698),
                (0.147, 0.021, 1.806),
                (0.134, -0.143, 1.732),
                (0.111, -0.242, 1.616),
                (-0.019, -0.218, 1.483),
                (-0.114, -0.19, 1.361),
                (-0.184, -0.133, 1.202),
            ]
        ]
        return spline(ps, u) + (v - 0.5) * V(
            (0.064 * j, 0.002, -0.057 * sin(1.246 * pi * u) ** 2)
        )

    shell(7, 46, baldric, hide, 1, True, 0.379)
    for j in (0, 1):
        trim(lambda u: baldric(u, j), 0.0039, calf, 44)
        stitches(lambda u: baldric(u, 0.073 + 0.859 * j), 71, 0.00149, brown)
    ring(
        baldric(0.878, 0.5) - 0.007 * Y,
        0.037 * X - 0.034 * Z,
        0.024 * X + 0.021 * Z,
        0.0052,
        brass,
        4,
        5,
    )
    if iven:
        for i in range(5):
            p = baldric(0.631 + 0.047 * i, 0.5) - 0.021 * Y
            axis = V((-0.654, 0, 0.757))
            x = Y.cross(axis)
            rod(
                p - 0.051 * axis,
                p + 0.054 * axis,
                0.0177,
                vary((0.083, 0.076, 0.064)),
                2,
                6,
                12,
            )
            for j in (-0.039, 0.031):
                ring(p + j * axis, 0.0184 * x, 0.0184 * Y, 0.0046, brass, 17, 5)
            rod(p + 0.051 * axis, p + 0.069 * axis, 0.012, brown)
    else:
        for s in (-1, 1):
            p = V((s * 0.037, -0.241, 1.621))
            line(
                [
                    p,
                    p + 0.047 * s * X - 0.041 * Z,
                    p - 0.071 * Z,
                    p + 0.046 * s * X - 0.203 * Z,
                ],
                0.0061,
                calf,
            )
            bead(p, 0.0111, brass, 3)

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
            stitches(
                lambda t: bag(0.129 + t * 0.736, 0.49 + s * 0.136), 17, 0.0013, linen
            )
            trim(lambda t: bag(0.14 + t * 0.72, 0.23 * s), 0.0041, calf)
        trim(lambda t: bag(0.477, 0.304 + 0.392 * t), 0.006, calf)
        stitches(lambda t: bag(0.523, 0.319 + 0.362 * t), 26, 0.0015, brown)
        medallion(center + Y * d, Y, 0.022)

    bind("Body")
    loft(
        [
            (0, 0.011, 0.998, 0.171, 0.13),
            (0, 0.011, 1.166, 0.181, 0.137),
            (0, 0.003, 1.308, 0.158, 0.134),
        ],
        grain,
        0,
        29,
        17,
        0.003,
    )
    for s in (-1, 1):
        for back in (0, 1):
            hinge(
                ("Tail." if back else "Fall.") + str(s),
                V((0.149 * s, 0.071 if back else -0.071, 1.232)),
            )

            def panel(u, v):
                a = s * (
                    1.463 + 1.708 * v
                    if back
                    else (0.038 + 1.562 * v if iven else 0.331 + 1.263 * v)
                )
                r = (0.01 + 0.021 * u) * (
                    0.429 * sin(14 * a + u * 4) + 0.251 * cos(27 * a - 3 * u)
                )
                return V(
                    (
                        (0.186 + (0.161 if iven else 0.186) * u + r) * sin(a),
                        0.015
                        + u * 0.039
                        - (
                            0.162
                            + 0.126 * u
                            + r
                            + 0.058 * sin(pi * u * 0.844) * max(0, cos(a))
                        )
                        * cos(a),
                        1.242
                        - length_skirt * u
                        + 0.026 * u * cos(4 * a)
                        + 0.017 * s * u,
                    )
                )

            shell(25, 23, panel, grain, 1, s > 0, 0.38)
            trim(lambda t: panel(1, t), 0.0051, calf, 32)
            stitches(lambda t: panel(0.983, t), 29, 0.0015, brown)
            if not back:
                trim(lambda t: panel(t, 0), 0.0051, leather, 31)
                stitches(lambda t: panel(t, 0.047), 36, 0.00143, brown)
            for i in range(5):
                a = (i + 0.47) / 5
                line(
                    [panel(u, a) for u in (0.02, 0.258, 0.616, 0.73, 0.977)],
                    0.0042,
                    leather,
                    1,
                    17,
                    4,
                )
            if not back:

                def tab(u, v):
                    return panel(u, 0.751 * v) + V(
                        (
                            s * (-0.023 + 0.019 * v),
                            -0.024 - 0.011 * sin(11 * v - 3 * u),
                            u * (0.146 if iven else 0.058 + 0.021 * cos(31 * v)),
                        )
                    )

                shell(27, 26, tab, worn, 1, s > 0, 0.489)
                for i in (0, 1):
                    trim(lambda t: tab(t, i), 0.0041, calf if iven else leather, 23)
                    stitches(lambda t: tab(t, 0.021 + 0.952 * i), 36, 0.00129, brown)
                trim(lambda v: tab(1, v), 0.0044, leather, 26)
                if not iven:
                    for j in range(43):
                        p = tab(0.981, j / 43)
                        line(
                            [
                                p + 0.061 * Z,
                                p,
                                p - rand(0.057, 0.154) * Z + 0.027 * s * X,
                            ],
                            0.0068,
                            vary(coat),
                            0,
                            7,
                            5,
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

    hinge("Bag", V((-0.171, -0.126, 1.223)))
    p = V((-0.251, -0.096, 1.013))
    satchel(p, 0.081, 0.112, 0.143)
    if iven:
        for i in range(3):
            q = p - 0.053 * Y + 0.091 * Z - 0.067 * Z * i
            rod(q - 0.071 * X, q + 0.046 * X, 0.042, shroud)

            def coil(u):
                a = 6 * pi * u
                return q - 0.073 * X + 0.042 * u * (Y * cos(a) + Z * sin(a))

            trim(coil, 0.0052, linen, 43)
            ring(q - 0.013 * X, 0.046 * Y, 0.046 * Z, 0.0096, calf, 19, 5)
        for i in range(2):
            q = V((0.089 + 0.033 * i, -0.181, 1.178))
            rod(q - 0.114 * Z, q + 0.179 * Z, 0.013, leather, 1)
            bead(q + 0.171 * Z, 0.0131, brass, 3)
            ring(q + 0.051 * Z, 0.017 * X, 0.017 * Y, 0.004, brass, 14, 4)
        satchel(V((0.219, 0.011, 1.064)), 0.059, 0.113, 0.114)
    else:
        for i in (-1, 1):
            q = p - 0.073 * X + 0.051 * i * Y
            rod(q + 0.081 * Z, q - 0.141 * Z, 0.011, leather)
            line(
                [
                    q - 0.094 * Z,
                    q + 0.117 * Z,
                    q + 0.081 * X + 0.186 * Z,
                    q + 0.122 * X + 0.214 * Z,
                ],
                0.014,
                calf,
            )
            ring(
                q + 0.056 * Z,
                0.023 * Y + 0.021 * Z,
                0.023 * Y - 0.021 * Z,
                0.0041,
                brass,
                4,
                5,
            )
    hinge("Tags", V((0.043, -0.177, 1.197)))
    for j in range(1 if iven else 3):
        q = V(
            (
                0.067 - 0.053 * j if iven else -0.061 * j,
                -0.223 - 0.024 * j,
                1.039 - 0.053 * j,
            )
        )
        rod(q + 0.037 * Z, V((q.x, -0.157, 1.221)), 0.0052, leather)
        ring(q + 0.077 * Z, 0.014 * X, 0.018 * Z, 0.0041, brass, 14, 5)
        oval(q, 0.051 * X, 0.007 * Y, 0.073 * Z, iron, 3)
        ring(
            q - 0.004 * Y,
            0.043 * X + 0.06 * Z,
            0.043 * X - 0.06 * Z,
            0.0047,
            brass if iven else iron,
            4,
            5,
        )
    if not iven:
        p = V((0.124, -0.171, 1.197))
        for i in range(4):
            ring(p - 0.024 * i * Z, 0.009 * X, 0.016 * Z, 0.0036, brass, 13, 4)
        for s in (-1, 1):
            line(
                [
                    p - 0.074 * Z,
                    p - 0.126 * Z + s * 0.028 * X,
                    p - 0.146 * Z + s * 0.01 * X,
                    p - 0.186 * Z + s * 0.034 * X,
                    p - 0.213 * Z,
                ],
                0.0053,
                brass,
                3,
                21,
                6,
            )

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
        hinge("Shin." + h, knee, "Thigh." + h)

        def boot(u, v):
            a = tau * v
            w = spline([0.079, 0.092, 0.086, 0.069, 0.056, 0.053, 0.058], u)
            w += 0.0056 * cos(38 * u + 2 * sin(a * 3 - 3 * u)) + 0.002 * sin(
                63 * u + 9 * a
            )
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
    palms = {}
    for s in (-1, 1):
        h = str(s)
        a = V((s * (0.229 if iven else 0.24), -0.006, 1.678))
        b = V((0.307, 0.019, 1.349)) if s == 1 else V((-0.316, 0.004, 1.352))
        if iven:
            c = V((0.359, -0.126, 1.083)) if s == 1 else V((-0.433, -0.344, 1.248))
        else:
            c = V((0.401, -0.146, 1.09)) if s == 1 else V((-0.284, -0.422, 1.509))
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

        upper = sleeve(a, b, 0.099 if iven else 0.085, habit)
        oval(b, 0.074 * X, 0.068 * Y, 0.071 * Z, grain)
        hinge("Forearm." + h, b, "Sleeve." + h)
        fore = sleeve(b, c, 0.093 if iven else 0.074, habit)

        def cuff(u, v):
            p = fore(0.233 + 0.741 * u, v)
            return p.lerp(b.lerp(c, 0.233 + 0.741 * u), -0.127 + 0.191 * u**4)

        shell(29, 16, cuff, habit, 1, True, 0.382)
        for j in (0.026, 0.113, 0.891, 0.966):
            trim(lambda t: cuff(j, t), 0.0048, calf, 28)
        trim(lambda t: cuff(t, s * 0.223), 0.005, calf, 17)
        studs(lambda t: cuff(t, s * 0.223), 5, 0.006, brass)
        stitches(lambda t: cuff(t, s * 0.239), 17, 0.00132, brown)
        shell(23, 4, lambda u, v: c.lerp(cuff(1, v), u), collar, 0)
        oval(c, 0.042 * X, 0.041 * Y, 0.043 * Z, glove, 0, 15, 9)
        hinge("Hand." + h, c, "Forearm." + h)
        if iven:
            grip = (
                c + V((0.003, -0.056, -0.084))
                if s > 0
                else c + V((-0.046, -0.084, 0.021))
            )
        else:
            grip = (
                c + V((0.014, -0.051, -0.087))
                if s > 0
                else c + V((-0.017, -0.026, 0.085))
            )
        palms[s] = grip
        if s < 0:
            # Open gesture. Iven offers an empty hand, Aven stops a witness.
            axis = V(
                (-0.388, -0.91, 0.117) if iven else (-0.081, -0.091, 0.993)
            ).normalized()
            normal = Z if iven else -Y
            span = normal.cross(axis).normalized()
            normal = axis.cross(span).normalized()
            palm = c + axis * 0.064

            def hand(u, v):
                w = spline([0.031, 0.039, 0.047, 0.052, 0.046, 0.009], u)
                d = spline([0.024, 0.028, 0.023, 0.019, 0.016, 0.004], u)
                return (
                    palm
                    + axis * (0.132 * u - 0.069)
                    + span * w * cos(tau * v)
                    + (d * sin(tau * v) + 0.009 * cos(tau * v) ** 2) * normal
                )

            shell(
                27,
                19,
                hand,
                lambda u, v: mix(skin, flesh, 0.18 + 0.11 * sin(12 * v + 5 * u)),
                0,
                False,
                0.217,
            )
            for j in range(5):
                if j == 4:
                    ps = [
                        palm + axis * a + span * b + normal * d
                        for a, b, d in [
                            (-0.021, 0.012, 0.004),
                            (-0.011, 0.032, 0.013),
                            (0.007, 0.051, 0.017),
                            (0.027, 0.069, 0.026),
                            (0.052, 0.084, 0.037),
                        ]
                    ]
                else:
                    base = (1.5 - j) * 0.0234
                    length = [0.086, 0.098, 0.091, 0.073][j]
                    lift = 0.043 if iven else 0.016
                    ps = [
                        palm
                        + axis * (0.043 + length * t)
                        + span * base * (1 + 0.536 * t)
                        + normal * (lift * t * t + 0.011 * (t - 0.51) ** 2)
                        for t in [0, 0.27, 0.49, 0.72, 1]
                    ]
                hinge(f"Finger.{h}.{j}", ps[0], "Hand." + h)
                radius = [0.0124, 0.0126, 0.0121, 0.011, 0.0142][j]
                pipe(
                    lambda t: spline(ps, t),
                    lambda t: radius * (1.316 - 0.538 * t + 0.046 * sin(7 * t)),
                    lambda u, v: mix(skin, flesh, 0.296 * u),
                    0,
                    16,
                    9,
                )
                bead(ps[-1], 0.823 * radius, mix(skin, flesh, 0.35), 0, 9)
                bead(ps[0], 1.26 * radius, skin, 0, 10)
                d = (ps[-1] - ps[-2]).normalized()
                n = d.cross(span).normalized()
                oval(
                    ps[-1] - 0.007 * d - 0.0081 * n,
                    0.0092 * d,
                    0.0067 * span,
                    0.0016 * n,
                    mix(skin, bone, 0.232),
                    0,
                    11,
                    5,
                )
                for i in (1, 3):
                    p = ps[i]
                    line(
                        [
                            p - 0.008 * span + 0.008 * normal,
                            p + normal * 0.011,
                            p + 0.008 * span + 0.009 * normal,
                        ],
                        0.00076,
                        shade(skin, 0.62),
                        0,
                        6,
                        4,
                    )
                bind("Hand." + h)
                line(
                    [
                        c - 0.017 * axis + 0.031 * span,
                        palm - 0.009 * normal,
                        ps[0] - 0.013 * normal,
                    ],
                    0.0021,
                    mix(skin, flesh, 0.344),
                    0,
                    9,
                    6,
                )
            for j in range(3):
                line(
                    [
                        palm
                        + span * x
                        + normal * (0.019 + 0.011 * (x / 0.047) ** 2)
                        + axis * (0.016 * j + 0.31 * x - 0.029)
                        for x in (-0.037, -0.021, 0, 0.021, 0.037)
                    ],
                    0.00077,
                    shade(flesh, 0.617),
                    0,
                    11,
                    4,
                )
            continue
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
            lambda u, v: shade(glove, 0.836 + 0.116 * cos(13 * v + 4 * u)),
            0,
            True,
        )
        for i in range(5):
            if i < 4:
                p = grip + (1.5 - i) * side * 0.023
                path = [
                    p + X * (s * x) + d * y + side * z
                    for x, y, z in [
                        (0.021, 0.001, 0),
                        (0.025, 0.028, 0.001),
                        (0.004, 0.044, 0.002),
                        (-0.021, 0.039, 0.004),
                        (-0.029, 0.014, 0.005),
                    ]
                ]
                line(
                    [
                        c - 0.011 * d + 0.032 * s * X,
                        p - 0.027 * d + 0.036 * s * X,
                        path[0] + s * 0.013 * X,
                    ],
                    0.0027,
                    mix(glove, calf, 0.311),
                    0,
                    8,
                    5,
                )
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
                lambda u, v: mix(glove, calf, 0.327 * u),
                0,
                16,
                9,
            )
            bead(path[-1], r * 0.856, mix(glove, calf, 0.413), 0, 9)
            bead(path[1], r * 0.984, mix(glove, calf, 0.176), 0, 9)
            n = (path[-1] - path[-2]).normalized()
            k = n.cross(s * X).normalized()
            normal = n.cross(k)
            oval(
                path[-1].lerp(path[-2], 0.211) + normal * 0.766 * r,
                0.0083 * n,
                0.0064 * k,
                0.00171 * normal,
                mix(glove, calf, 0.431),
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

    palm = palms[-1]
    k = palms[1] - 0.014 * Y - 0.011 * Z
    hinge("Coffer", k, "Hand.1")
    p = k - 0.197 * Z
    width = 0.166 if iven else 0.124
    satchel(p, width, 0.073, 0.136)
    pipe(
        lambda t: k + 0.064 * X * cos(pi * t) - 0.078 * (1 - sin(pi * t)) * Z,
        0.0131,
        calf,
        1,
        19,
        9,
    )
    for s in (-1, 1):
        for j in (-1, 1):
            q = p + s * (width - 0.012) * X + j * 0.118 * Z
            rod(q - 0.071 * Y, q + 0.071 * Y, 0.0087, iron, 3)
            for a in (-1, 1):
                r = q + 0.069 * a * Y
                bead(r, 0.009, brass, 3, 6)
                rod(r, r - 0.041 * j * Z, 0.0061, iron, 3)
                rod(r, r - 0.041 * s * X, 0.0061, iron, 3)
            oval(q, 0.019 * X, 0.066 * Y, 0.016 * Z, leather)
        for j in (-1, 1):
            rod(
                p - 0.117 * Z + 0.072 * j * Y + (width - 0.012) * s * X,
                p + 0.117 * Z + 0.072 * j * Y + (width - 0.012) * s * X,
                0.0047,
                iron,
                3,
            )
            rod(
                p + 0.061 * Z + 0.074 * j * Y - (width - 0.012) * X,
                p + 0.061 * Z + 0.074 * j * Y + (width - 0.012) * X,
                0.0057,
                brass,
                3,
            )
        rod(
            p + 0.069 * Y + 0.061 * Z + (width - 0.011) * s * X,
            p - 0.067 * Y + 0.061 * Z + (width - 0.011) * s * X,
            0.005,
            iron,
            3,
        )
    medallion(p - 0.078 * Y + 0.053 * Z, -Y, 0.023, brass)
    ring(p - 0.086 * Y + 0.024 * Z, 0.014 * X, 0.022 * Z, 0.004, iron, 18, 6)
    origin = palm + (Z * 0.041 if iven else -0.04 * Y)
    for i in range(7 if iven else 5):
        if iven:
            hinge(f"Gauze.{i}", origin, None)

            def gauze(u, v):
                a = tau * u * 1.331
                r = 0.057 + 0.119 * u + 0.034 * v
                return origin + V(
                    (r * sin(a), 0.127 * u + (v - 0.5) * 0.032, r * cos(a))
                )

            shell(5, 38, gauze, shroud, 0, False, 0.314)
            for j in (0, 1):
                pipe(lambda t: gauze(t, j), 0.0028, ivory, 4, 41, 4)
            for j in range(21):
                p = gauze(rand(0.06, 0.98), rand(0, 1))
                line(
                    [p, p + 0.026 * Y, p + 0.091 * Y + rand(-0.047, 0.047) * X],
                    0.0031,
                    ivory,
                    4,
                    5,
                    4,
                )
        else:
            hinge(f"Echo.{i}", origin, None)
            for j in range(4):

                def wave(t):
                    a = t * tau
                    r = 0.124 + 0.049 * i + 0.021 * j + 0.016 * sin(5 * a + j * 0.206)
                    return origin + V((r * cos(a), 0.051 * sin(3 * a + j), r * sin(a)))

                pipe(wave, 0.0091, coat, 1, 51, 7)
                pipe(
                    lambda t: wave(t) - 0.007 * Y,
                    0.0037,
                    (0.199, 0.17, 0.251),
                    4,
                    55,
                    5,
                )
                for k in range(19):
                    q = wave(rand(0.01, 0.991))
                    lozenge(q, 0.007 * X, 0.034 * Y, 0.013 * Z, iron)

    for s in (-1, 1):
        hinge("Gather." + str(s), V((0.149 * s, -0.071, 0.72)), "Fall." + str(s))
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh = bpy.data.meshes.new(title)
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
        ("Afterimage", 0, 0.413),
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
        if name == "Afterimage":
            shader.inputs["Emission Color"].default_value = (
                (0.121, 0.082, 0.197, 1) if not iven else (0.418, 0.387, 0.234, 1)
            )
            shader.inputs["Emission Strength"].default_value = 1.387 if iven else 1.018
        mesh.materials.append(mat)
    obj = bpy.data.objects.new(title, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = rig
    obj.modifiers.new("Movement", "ARMATURE").object = rig
    for name, ids in weights.items():
        obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
    # Across each side gusset blend front and rear drapes by the same azimuth.
    # This keeps the curved side seams closed even as the leg pushes one side out.
    from math import atan2

    for side in ("1", "-1"):
        front = "Fall." + side
        back = "Tail." + side
        gather = obj.vertex_groups.new(name="Gather." + side)
        for index in weights[front] + weights[back]:
            x, y, z = points[index]
            a = atan2(abs(x), 0.015 + 0.039 * (1.242 - z) / length_skirt - y)
            w = fade(a, 0.868, 2.302)
            # Preserve the seam at the waist. Let the cloth ride the shin and
            # taper the added depth at the side seams and below the kneecap.
            bulge = (
                fade(z, 1.197, 0.791)
                * (0.654 + 0.346 * fade(z, 0.326, 0.539))
                * fade(a, 1.84, 1.14)
                * (1 - w)
            )
            gather.add([index], bulge, "REPLACE")
            obj.vertex_groups[front].add([index], 1 - w - bulge, "REPLACE")
            obj.vertex_groups[back].add([index], w, "REPLACE")

    counts = dict(zip(("Idle", "Move", "Attack", "Hit", "Victory", "Yield"), durations))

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
        weigh = attack * pulse(1, 12, 16, 26)
        draw = attack * (pulse(8, 22, 29, 44) if iven else pulse(6, 16, 21, 32))
        plant = attack * (pulse(18, 37, 54, 72) if iven else pulse(15, 31, 46, 63))
        strike = attack * (pulse(26, 39, 48, 64) if iven else pulse(21, 32, 41, 56))
        settle = attack * (pulse(51, 61, 64, 76) if iven else pulse(39, 51, 56, 67))
        win = action == "Victory"
        survey = win * pulse(2, 22, 55, 76)
        decree = win * pulse(24, 42, 53, 74)
        recoil = (action == "Hit") * pulse(0, 6, 8, 21)
        fall = beat("Yield", 0.01, 0.713)
        bow = beat("Yield", 0.33, 0.984)
        q = Q(Z, 0.079 * walk + 0.137 * draw + (0.091 if iven else 0.156) * strike) @ Q(
            X, 0.059 * plant + 0.082 * fall
        )
        sq = Q(
            X,
            0.093 * plant
            + (0.127 if iven else 0.188) * strike
            - 0.108 * draw
            - 0.149 * decree
            + 0.399 * bow
            - 0.229 * recoil
            - 0.024 * idle,
        ) @ Q(
            Z,
            -0.138 * walk
            + (0.193 if iven else 0.241) * strike
            + (-0.221 if iven else -0.195) * draw
            + 0.226 * recoil
            - 0.232 * survey,
        )
        shift = V(
            (
                0.021 * walk - 0.048 * plant,
                -(0.166 if iven else 0.214) * plant
                - 0.111 * strike
                + 0.097 * recoil
                - 0.069 * fall,
                -0.041 * walk * walk
                - 0.032 * step
                - (0.09 if iven else 0.112) * plant
                - 0.043 * strike
                - 0.069 * recoil
                - 0.357 * fall
                - 0.014 * idle,
            )
        )
        key("Body", q, shift)
        key("Spine", sq)
        key(
            "Head",
            Q(
                Z,
                0.162 * idle
                + (-0.217 if iven else 0.164) * plant
                - 0.112 * strike
                + (0.098 if iven else -0.149) * draw
                + 0.077 * weigh
                + 0.296 * survey
                - 0.453 * decree
                - 0.364 * recoil
                + 0.167 * bow,
            )
            @ Q(
                X,
                0.197 * survey
                + 0.222 * weigh
                - 0.248 * decree
                + 0.097 * draw
                - 0.294 * strike
                - 0.141 * recoil
                + 0.262 * bow
                + 0.037 * wave,
            ),
        )
        key(
            "Bag",
            Q(
                X,
                0.149 * walk
                - 0.161 * plant
                - 0.554 * fall
                + 0.093 * recoil
                + 0.029 * idle
                + 0.061 * survey,
            ),
        )
        key(
            "Tags",
            Q(
                X,
                -0.151 * walk
                - 0.133 * draw
                - 0.221 * strike
                - (0.171 if iven else 0.228) * fall
                + 0.136 * recoil
                + 0.037 * idle
                - 0.153 * survey,
            )
            @ Q(Y, 0.158 * wave + 0.128 * strike + 0.084 * survey),
        )
        for s in (-1, 1):
            h = str(s)
            key(
                "Cape." + h,
                Q(
                    Y,
                    -s
                    * (
                        0.107 * strike
                        + 0.119 * recoil
                        + 0.124 * survey
                        + 0.157 * draw
                        + 0.081 * s * walk
                    ),
                )
                @ Q(X, 0.158 * weigh - 0.051 * s * walk - 0.081 * survey + 0.093 * bow),
            )
            key(
                "Tail." + h,
                Q(
                    X,
                    0.173 * step
                    + 0.199 * walk * s
                    + 0.139 * plant
                    + 0.448 * fall
                    + 0.131 * recoil
                    + 0.052 * survey
                    - 0.033 * idle,
                )
                @ Q(Y, -s * (0.284 * fall + 0.148 * plant + 0.069 * wave)),
            )
            sway = Q(
                X,
                -0.146 * step
                - 0.241 * max(0, s * stride)
                - (0.382 if s < 0 else 0.076) * plant
                - 0.601 * fall
                + 0.059 * recoil
                - 0.074 * survey
                + 0.034 * idle,
            ) @ Q(Y, -s * (0.187 * fall + 0.096 * plant + 0.042 * wave))
            key("Fall." + h, sway)

            def reach(
                path, label, lower_label, end, goal, orientation, pole, arm=False
            ):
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
                return hip + axis if arm else hip + k + extra

            lead = s < 0
            goal = legs[s][-1] + V(
                (
                    s * (0.073 * plant * lead + 0.037 * fall),
                    0.167 * s * stride
                    + (
                        -(0.284 if iven else 0.312) * plant - 0.293 * fall
                        if lead
                        else 0.273 * fall
                    ),
                    0.126 * max(0, s * walk) ** 2
                    + (
                        0.132
                        * attack
                        * (
                            (
                                pulse(18, 27, 31, 37) + pulse(54, 61, 65, 72)
                                if iven
                                else pulse(15, 21, 26, 31) + pulse(46, 52, 56, 63)
                            )
                        )
                        if lead
                        else 0
                    ),
                )
            )
            knee = reach(
                legs[s],
                "Thigh.",
                "Shin.",
                "Foot.",
                goal,
                Q(),
                -Y + s * X * (0.183 + 0.224 * fall),
            )
            # Express the kneecap in the moving front panel's own rest frame.
            seam = V((s * 0.149, -0.071, 1.232))
            local = seam + sway.inverted() @ (
                root + q.inverted() @ (knee - root - shift) - seam
            )
            depth = max(0, -local.y - 0.091)
            width = max(0, s * local.x - 0.139)
            key("Gather." + h, Q(), V((s * width, -depth - 0.21 * width, 0.12 * depth)))
            wrist = arms[s][-1]
            home = root + shift + q @ (spine - root + sq @ (wrist - spine))
            if s < 0:
                goal = home + V(
                    (
                        -0.046,
                        -0.066 - 0.081 * walk - 0.027 * idle,
                        0.043 * idle + 0.041 * step + 0.123 * recoil + 0.104 * bow,
                    )
                )
                goal = goal.lerp(V((-0.329, -0.464, 1.446)), weigh)
                goal = goal.lerp(V((-0.106, -0.371, 1.543 if iven else 1.703)), draw)
                goal = goal.lerp(V((-0.174, -1.016, 1.251 if iven else 1.324)), strike)
                goal = goal.lerp(V((-0.413, -0.493, 1.43)), settle)
                goal = goal.lerp(V((-0.103, -0.376, 1.593 + 0.137 * decree)), survey)
                orient = Q(
                    X,
                    -0.119 * walk
                    + (0.331 if iven else -0.311) * draw
                    + (0.114 if iven else 0.213) * strike
                    + 0.144 * survey,
                ) @ Q(Y, 0.124 * idle - 0.317 * draw + 0.186 * strike - 0.312 * survey)
            else:
                goal = home + V(
                    (
                        0.071,
                        -0.098 + 0.148 * walk - 0.027 * idle,
                        0.049 * idle + 0.109 * step + 0.159 * fall + 0.121 * recoil,
                    )
                )
                goal = goal.lerp(V((0.38, -0.373, 1.237)), weigh)
                goal = goal.lerp(V((0.274, -0.464, 1.371)), draw)
                goal = goal.lerp(V((0.517, -0.184, 1.199)), strike)
                goal = goal.lerp(V((0.421, -0.346, 1.143)), settle)
                goal = goal.lerp(V((0.269, -0.497, 1.263 + 0.198 * decree)), survey)
                orient = Q(
                    X,
                    0.374 * walk
                    - 0.398 * draw
                    + 0.497 * strike
                    - 0.272 * survey
                    - 0.251 * fall,
                ) @ Q(Y, -0.153 * walk - 0.118 * draw + 0.117 * strike + 0.173 * decree)
            actual = reach(
                arms[s],
                "Sleeve.",
                "Forearm.",
                "Hand.",
                goal,
                orient,
                0.674 * s * X - Z + 0.47 * Y,
                True,
            )
            if s < 0:
                release = actual + orient @ (origin - wrist)
            for i in range(5):
                bend = (
                    0.034 * idle
                    + 0.049 * walk
                    - 0.058 * strike
                    + 0.071 * recoil
                    + 0.066 * bow
                ) * (1 - 0.094 * i)
                if s < 0:
                    bend += (1 - 0.16 * i) * (
                        0.77 * draw
                        + 0.212 * weigh
                        - 0.226 * strike
                        + 0.383 * settle
                        + 0.326 * survey
                    )
                    key(
                        f"Finger.{h}.{i}",
                        Q(X, -bend if iven else bend)
                        @ Q(Y, (1.5 - i) * 0.097 * strike),
                    )
                else:
                    key(f"Finger.{h}.{i}", Q(Y, bend))
        for i in range(7 if iven else 5):
            prop = f"Gauze.{i}" if iven else f"Echo.{i}"
            hit = (40 if iven else 36) + 2 * i
            u = attack * pulse(hit - (9 if iven else 8), hit, hit + 5, hit + 19)
            visible = attack * pulse(hit - 9, hit - 5, hit + 3, hit + 12)
            target = V(
                (
                    0.093 * sin(0.5 * pi * i),
                    -2.079 + 0.107 * (6 - i) if iven else -2.389 + 0.166 * (4 - i),
                    0.973 + 0.118 * cos(0.5 * pi * i),
                )
            )
            loc = release.lerp(target, u) + V(
                (0.086 * sin(tau * u), 0, 0.219 * sin(pi * u))
            )
            turn = Q(Y, 1.491 * i + 5.112 * u) @ Q(X, -0.271 * sin(pi * u))
            size = 0.0001 + visible * (0.127 + 0.873 * u)
            key(prop, turn, loc - origin)
            b = rig.pose.bones[prop]
            b.scale = (size,) * 3
            b.keyframe_insert("scale", frame=round(f * t))

    bake(rig, durations, pose)
