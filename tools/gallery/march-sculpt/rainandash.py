"""An ash sieve for Dain Coal and an empty suit of rain for Nhal."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z


def build(title, original_sha, painting, paint_sha, durations):
    dain = title == "Dain Coal"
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
    rng = random.Random(13561 if dain else 71238)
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
        # Coal grime on the cheek turned towards the light.
        xp = 518.2 - 0.319 * abs(x) - 0.011 * z + 3.7 * g(x, z + 91, 39, 36)
        yp = 168.1 - 0.328 * z - 0.003 * abs(x)
        i, j = int(xp), int(yp)
        return tuple(
            (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
            + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i))
            * (yp - j)
        )

    mm = 0.000477

    def pt(x, y, z):
        return head + mm * V((x, y, z))

    skin = (0.146, 0.084, 0.052) if dain else (0.009, 0.011, 0.014)
    if dain:
        profiles = [
            (-281, 1, -170, 0.1),
            (-270, 64, -141, 76),
            (-242, 121, -111, 128),
            (-207, 147, -65, 146),
            (-173, 175, -39, 171),
            (-121, 182, -18, 191),
            (-79, 197, -3, 211),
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
            f = -22 * g(x - 113, z + 62, 56, 42) + (11) * g(x - 132, z + 129, 39, 46)
            f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
            f += 5 * g(x - 16, z - 64, 7, 31)
            f -= (
                21 * g(x, z - 16, 22, 69)
                + 36 * g(x, z + 38, 27, 52)
                + 39 * g(x, z + 87, 35, 34)
            )
            f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
            f += (8) * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
            f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
            f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
            f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
                x - 154, z - 11 + 0.211 * (x - 143), 29, 4
            )
            f -= 8 * g(x, z + 243, 69, 18)
            for k in range(3):
                f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
            f -= 12 * g(x, z + 88, 41, 47) + 13 * g(x - 74, z - 39, 52, 19)
            f += (
                8 * g(x - 137, z + 105, 56, 69)
                + 8 * g(x - 107, z + 147, 34, 39)
                + 7 * g(x - 132, z + 56, 41, 33)
            )
            f += 3 * g(x - 93 + 0.27 * (z + 186), z + 179, 7, 34)
            return f

        def facepos(x, z, r=0):
            w, y, d = section(z)
            return pt(
                x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z
            )

        def skinpoint(u, v):
            z = -281 + 564 * u
            w, y, d = section(z)
            a = tau * v
            x = w * sin(a)
            k = cos(a)
            return pt(
                x,
                y - d * k * abs(k) ** (-0.214) + feature(x, z) * fade(k, 0.183, 0.762),
                z,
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
                shade(pigment(x, z), 0.373),
                exposed,
            )

        bind("Head")
        first = len(points)
        shell(149, 127, skinpoint, complexion, 0, False, 0.051)
        for s in (-1, 1):

            def aperture(u, v):
                x = 33 + 95 * u
                z = (6) * u - 8 + sin(pi * u) * (-11 + (26) * v)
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
                z = (21) + 16 * sin(j * pi / 18) + 4 * s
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
            oval(p, X * 0.0054, Z * 0.0022, Y * 0.0016, dark, 0, 12, 5)
            ear = pt(s * 193, -5, -69)
            oval(ear, X * 0.019, Y * 0.016, Z * 0.034, skin)
            ring(
                ear + s * 0.013 * X,
                Y * 0.014 - Z * 0.005,
                Z * 0.029,
                0.0057,
                skin,
                21,
                6,
            )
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
            x = (148) * (u - 0.5)
            z = (
                -171
                - (9) * abs(2 * u - 1) ** 2
                + sin(pi * u) * (((15) if k else -21) * v + 2.46 * cos(5 * pi * u) * v)
            )
            return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))

        for k in (0, 1):

            def tone(u, v):
                x, y, z = (mouth(u, v, k) - head) / mm
                return mix((0.106, 0.036, 0.028), pigment(x, z), 0.211 + 0.323 * v)

            shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
        line(
            [mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)],
            0.0014,
            dark,
            1,
            23,
            5,
        )
        # The eyes and jaw are shaded independently of the hair and temple folds.
        for s in (-1, 1):
            for i in range(3):
                line(
                    [
                        facepos(s * (122 + j * 8), -6 - i * 4 + j * (5 - i * 3), 1.12)
                        for j in range(5)
                    ],
                    0.00053,
                    shade(flesh, 0.617),
                    0,
                    7,
                    4,
                )
            line(
                [
                    facepos(s * x, z, 1.07)
                    for x, z in [(43, -109), (68, -137), (79, -167), (92, -193)]
                ],
                0.00044,
                shade(flesh, 0.748),
                0,
                11,
                4,
            )
        for i in range(3):
            strand(
                [
                    facepos(
                        j * 9,
                        79 + 21 * i + 0.0013 * (j * 9) ** 2 + 2.78 * sin(j / 2),
                        1.34,
                    )
                    for j in range(-11, 12)
                ],
                0.00072,
                shade(flesh, 0.45),
                22,
                4,
            )
        for s in (-1, 1):
            for z in (-173,):
                strand(
                    [
                        facepos(s * x, z - 14 * j, 1.06)
                        for j, x in enumerate([126, 124, 121, 118])
                    ],
                    0.00051,
                    shade(skin, 0.61),
                    13,
                    4,
                )
        for j in range(288):
            z = rand(-265, -113)
            x = rand(-0.88, 0.88) * section(z)[0]
            if abs(x) < 79 and (-207 < z < -141 or z > -118):
                continue
            rod(
                facepos(x, z, 1.07),
                facepos(x + rand(-2, 3), z - 5, 2.6),
                rand(0.00021, 0.00043),
                vary((0.056, 0.039, 0.021)),
                0,
                1,
                4,
            )
        hair = (0.014, 0.01, 0.008)
        shine = (0.059, 0.049, 0.036)
        for s in (-1, 1):
            for j in range(68):
                x = rand(83, 157)
                z = rand(-146, -36)
                bead(
                    facepos(s * x, z, 1.091),
                    rand(0.00023, 0.00085),
                    shade((0.041, 0.027, 0.017), rand(0.51, 1.35)),
                    0,
                    5,
                )
            for j in range(14):
                x = rand(5, 71)
                strand(
                    [
                        facepos(s * (x + 7 * t), -124 - 0.216 * x - 14 * t, 1 + 5 * t)
                        for t in (0, 0.41, 0.85, 1)
                    ],
                    0.00049,
                    vary(shine),
                    5,
                    4,
                )

        def cap(a, t):
            # Match the crown to the actual cranial profile at every level.
            k = cos(a)
            edge = 13 + 173 * k - 49 * k * k + 18 * cos(4 * a) - 21 * sin(2 * a)
            edge += 32
            z = 283 + (edge - 283) * t**1.91
            w, y, d = section(z)
            x = w * sin(a)
            depth = (
                y
                - d * k * max(0.0001, abs(k)) ** (-0.214)
                + feature(x, z) * fade(k, 0.183, 0.762)
            )
            p = pt(x, depth, z)
            return p.lerp(head, -0.046)

        shell(
            61,
            21,
            lambda u, v: cap(tau * v, u),
            lambda u, v: shade(hair, 0.859 + 0.129 * cos(93 * v + 5 * u)),
            0,
            True,
        )
        for i in range(1123):
            a = rand(-pi, pi)
            u = rand(0.014, 1.017)
            height = rand(0.018, 0.049)
            ps = [
                cap(a + 0.114 * t + 0.026 * sin(t * 7 + i), u * (1 - 0.126 * t)).lerp(
                    head, -height * (0.21 + sin(t * pi))
                )
                for t in [k / 7 for k in range(8)]
            ]
            strand(
                ps,
                rand(0.0016, 0.0037),
                vary(shine, 0.79) if i % 4 == 0 else vary(hair),
                7,
                4,
            )
        for s in (-1, 1):
            for i in range(14):
                ps = [
                    pt(
                        s * (179 + 12 * t + rand(-7, 7)),
                        -104 + 3 * i + 18 * t,
                        97 - 126 * t + rand(-15, 14),
                    )
                    for t in [k / 9 for k in range(10)]
                ]
                strand(ps, 0.00264, hair, 9, 4)
        turn = Q(Z, 0.227) @ Q(X, -0.043)
        for j in range(first, len(points)):
            points[j] = head + turn @ (points[j] - head)
    else:
        # The abbey rain is all that remains of the gatewarden. Leave
        # the cross-shaped sightline dark and the lower rim open.
        bind("Head")
        first = len(points)
        iron = (0.049, 0.058, 0.072)
        rivet = (0.19, 0.164, 0.107)

        def wet(u, v):
            return shade(
                iron,
                0.687
                + 0.28 * cos(72 * v - u * 9)
                + 0.113 * sin(86 * u - 3 * v)
                + 0.173 * sin(41 * v + 2 * u)
                + 0.081 * sin(157 * v + 3 * u),
            )

        def bell(u, a):
            row = [
                spline(xs, u)
                for xs in zip(
                    (0.168, 0.179, -0.217),
                    (0.137, 0.159, -0.146),
                    (0.129, 0.146, -0.067),
                    (0.131, 0.151, 0.031),
                    (0.116, 0.133, 0.124),
                    (0.081, 0.101, 0.183),
                    (0.043, 0.06, 0.218),
                    (0.001, 0.001, 0.242),
                )
            ]
            w, d, z = row
            ridge = 0.017 * max(0, cos(a)) ** 14 * (1 - u**5)
            return head + V(
                (
                    w * sin(a),
                    0.031 - (d + ridge) * cos(a),
                    z + 0.026 * cos(a) * (1 - u) ** 3,
                )
            )

        for s in (-1, 1):

            def visor(u, v):
                a = 0.044 * (1 - u**4)
                return bell(u, s * (a + (pi - a) * v))

            shell(42, 43, visor, wet, 3, s < 0, 0.394)
            for k in (0, 0.059, 0.121, 0.189, 0.35, 0.517, 0.693, 0.852, 1):
                trim(lambda u: visor(u, k), 0.0036, shade(iron, 1.64), 32)
            trim(lambda u: visor(u, 0), 0.0031, steel, 29)
            trim(lambda v: visor(0.011, v), 0.0043, rivet, 38)
            studs(lambda u: visor(u, 0.016), 24, 0.0031, rivet)
            studs(lambda v: visor(0.031, v), 26, 0.0033, iron)
            for j in range(2):

                def brow(t):
                    return visor(0.443 - 0.056 * t + 0.014 * j, t).lerp(head, -0.042)

                trim(brow, 0.0049, iron if not j else rivet, 41)
                if not j:
                    studs(brow, 19, 0.0041, rivet)
            for j in range(6):
                a = 0.034 + j * 0.076
                p = visor(0.587, a)
                q = visor(0.632, a)
                r = visor(0.589, a + 0.041)
                line([p, q, r], 0.0042, rivet, 3)
            for i in range(131):
                p = visor(rand(0.041, 0.824), rand(0.009, 0.991))
                oval(
                    p,
                    0.0023 * X,
                    0.0021 * Y,
                    0.0041 * Z,
                    vary((0.141, 0.16, 0.177), 0.711),
                    2,
                    5,
                    3,
                )
            for j in range(9):
                p = visor(0.013, 0.097 * j + 0.034)
                d = rand(0.021, 0.091)
                rod(p, p - d * Z, 0.00093, shade(steel, 0.576), 2, 3, 5)
                oval(
                    p - d * Z,
                    0.00191 * X,
                    0.00192 * Y,
                    0.0047 * Z,
                    (0.108, 0.187, 0.241),
                    2,
                    6,
                    4,
                )
            p = visor(0.438, 0.514)
            medallion(p, s * X, 0.024, rivet)
            oval(p, 0.009 * X, 0.013 * Y, 0.013 * Z, iron, 3)
        oval(
            head + 0.012 * Y, 0.114 * X, 0.128 * Y, 0.197 * Z, (0.001, 0.001, 0.002), 1
        )
        for j in range(7):
            p = head + V((0.0019 * sin(7 * j), -0.121, -0.117 + 0.034 * j))
            oval(p, 0.0014 * X, 0.0017 * Y, 0.0051 * Z, (0.093, 0.167, 0.213), 2, 6, 4)
        turn = Q(Z, 0.106) @ Q(X, 0.014)
        for j in range(first, len(points)):
            points[j] = head + turn @ (points[j] - head)
    # Slit undercoats and an asymmetric hem. The two front falls and two back pleats
    # are cut free at the waist so that each knee can clear its own panel.
    calf = (0.066, 0.034, 0.017)
    coat = (0.021, 0.016, 0.013) if dain else (0.014, 0.014, 0.012)
    leather = (0.036, 0.024, 0.016)

    def oily(u, v):
        return shade(
            leather,
            0.978
            + 0.231 * sin(52 * u - 12 * v)
            + 0.247 * cos(53 * v + 11 * u)
            + 0.149 * sin(75 * u - 62 * v),
        )

    length_skirt = 0.817 if dain else 0.794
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
            (0, 0, 1.659, 0.212 if dain else 0.239, 0.154),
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
            (0.024, 0.02, 0.014) if dain else (0.009, 0.011, 0.017),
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
            ps = [
                V((s * x, y, z))
                for x, y, z in [
                    (0.119, 0.123, 1.808),
                    (0.127, 0.033, 1.81),
                    (0.119, -0.123, 1.746),
                    (0.086, -0.18, 1.672),
                    (0.017, -0.191, 1.609),
                ]
            ]
            return spline(ps, u) + (v - 0.5) * V((s * 0.083, -0.029, 0.054))

        shell(7, 24, lapel, oily, 1, s > 0, 0.324)
        for j in (0, 1):
            trim(lambda u: lapel(u, j), 0.0038, leather, 23)
    ash = (0.081, 0.067, 0.056)
    edge = (0.106, 0.026, 0.009)
    glove = (0.019, 0.013, 0.009) if dain else (0.017, 0.019, 0.027)
    iron = (0.063, 0.055, 0.043) if dain else (0.051, 0.056, 0.063)

    def ironwork(u, v):
        return shade(
            iron,
            0.861
            + 0.191 * cos(38 * v + 11 * u)
            + 0.156 * sin(91 * u + 3 * v)
            + 0.128 * cos(102 * v + 5 * u),
        )

    def worn(u, v):
        return shade(
            ash if dain else (0.027, 0.031, 0.041),
            0.981
            + 0.167 * cos(21 * v + 6 * u)
            + 0.153 * cos(83 * v - 4 * u)
            - 0.141 * sin(59 * u - 11 * v),
        )

    for s in (-1, 1):
        hinge("Cape." + str(s), V((s * 0.143, 0.011, 1.708)), "Spine")

        def cap(u, v):
            a = pi * v
            w = 0.103 + 0.012 * u if dain else 0.118 + 0.016 * u
            return V(
                (
                    s
                    * (
                        w
                        + (
                            0.041
                            + (0.243 if dain else 0.146)
                            * max(0, sin(pi * u * 0.482)) ** (0.66 if dain else 1)
                        )
                        * sin(a)
                    ),
                    0.019 - (0.143 + 0.071 * u + 0.009 * sin(7 * a + u)) * cos(a),
                    1.787
                    - (0.221 if dain else 0.152) * u
                    + 0.046 * sin(a)
                    - 0.021 * cos(a),
                )
            )

        shell(34, 17, cap, hide if dain else ironwork, 1 if dain else 3, s > 0, 0.36)
        trim(lambda v: cap(1, v), 0.0054, edge if dain else steel, 33)
        stitches(lambda v: cap(0.949, v), 37, 0.00144, brown)
        for v in (0, 1):
            trim(lambda u: cap(u, v), 0.0043, leather, 19)
        if not dain:
            for v in (0.214, 0.467, 0.711):
                trim(lambda u: cap(u, v), 0.0048, iron, 24)
            studs(lambda t: cap(0.917, t), 11, 0.0053, brass)
            for i in (0, 1):

                def flange(u, v):
                    return cap(0.379 + 0.571 * u, v).lerp(
                        spine, -0.041 - 0.059 * i
                    ) + Z * (0.034 + 0.051 * i)

                shell(34, 13, flange, ironwork, 3, s > 0, 0.421)
                trim(lambda v: flange(1, v), 0.0048, steel, 32)
                studs(lambda v: flange(0.916, v), 13, 0.0042, brass)
    bind("Spine")
    if dain:

        def front(u, v):
            a = (2 * v - 1) * (0.981 + 0.121 * u)
            w = 0.201 + 0.018 * u
            return V(
                (
                    w * sin(a),
                    -0.013 - (0.163 + 0.023 * u + 0.009 * sin(14 * a + 4 * u)) * cos(a),
                    1.243 + 0.397 * u - 0.01 * cos(4 * a),
                )
            )

        shell(43, 31, front, worn, 0, False, 0.46)
        for v in (0, 1):
            trim(lambda u: front(u, v), 0.0081, edge, 26)
            stitches(lambda u: front(u, 0.027 + 0.946 * v), 31, 0.0012, linen)
        trim(lambda t: front(1, t), 0.0046, calf, 39)
        for s in (-1, 1):
            q = V((0.089 * s, -0.182, 1.687))
            rod(q, q - 0.091 * s * X - 0.044 * Y - 0.154 * Z, 0.012, leather)
            medallion(q - 0.019 * Y, -Y, 0.013)
        rod(V((0, -0.212, 1.531)), V((0.017, -0.223, 1.41)), 0.011, leather)
    else:
        for s in (-1, 1):

            def stole(u, v):
                x = 0.091 + 0.074 * v + 0.087 * sin(2.815 * u + 0.181)
                return V(
                    (
                        s * x,
                        0.016 - (0.151 + 0.097 * sin(u * pi)) * cos(1.267 * v),
                        1.821 - 0.601 * u - 0.027 * v,
                    )
                )

            shell(25, 34, stole, worn, 1, s > 0, 0.389)
            for j in (0, 1):
                trim(lambda t: stole(t, j), 0.0053, brass, 32)
            for j in range(6):
                p = stole(0.081 + 0.163 * j, 0.328)
                medallion(p - 0.009 * Y, -Y, 0.017, brass)
            hinge("Train." + str(s), V((s * 0.041, 0.116, 1.656)), "Spine")

            def cloak(u, v):
                a = 1.87 * v
                r = 0.036 * sin(a * 12 + u * 2) + 0.021 * cos(18 * a - 7 * u)
                return V(
                    (
                        s * (0.223 + 0.162 * u + 0.062 * sin(pi * u) + r) * sin(a),
                        0.071 + 0.036 * u + (0.174 + 0.151 * u + r) * cos(a),
                        1.771 - 1.407 * u - 0.084 * v + 0.058 * u * sin(a * 8),
                    )
                )

            shell(41, 31, cloak, worn, 0, s > 0, 0.551)
            for i in range(36):
                p = cloak(1, (i + 0.146) / 36)
                line(
                    [p + 0.069 * Z, p, p - rand(0.031, 0.118) * Z + 0.039 * Y],
                    0.0096,
                    vary(glove),
                    0,
                    7,
                    4,
                )
            for i in range(11):
                q = cloak(0.07, i / 11)
                line(
                    [q, cloak(0.29, i / 11), cloak(0.52, i / 11), cloak(0.89, i / 11)],
                    0.0037,
                    iron,
                    3,
                    23,
                    4,
                )
            bind("Spine")

        def cowl(u, v):
            a = tau * v
            return V(
                (
                    (0.157 + 0.064 * u) * sin(a),
                    -0.031 - (0.158 + 0.042 * u) * cos(a),
                    1.819 - 0.118 * u - 0.061 * cos(a) + 0.021 * sin(a * 6 + u),
                )
            )

        shell(47, 16, cowl, worn, 1, False, 0.38)
        trim(lambda v: cowl(1, v), 0.0041, brass, 42)
        p = cowl(0.921, 0)
        medallion(p, -Y, 0.034, brass)
        for s in (-1, 1):
            for i in range(7):
                q = V(
                    (s * (0.014 + 0.01 * i), -0.19 - 0.007 * sin(i), 1.634 - 0.021 * i)
                )
                rod(q, q - 0.137 * Z, 0.0017, steel, 2, 4, 4)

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
                    else (0.03 + 1.563 * v if dain else 0.417 + 1.164 * v)
                )
                r = (0.01 + 0.021 * u) * (
                    0.429 * sin(14 * a + u * 4) + 0.251 * cos(27 * a - 3 * u)
                )
                return V(
                    (
                        (0.186 + (0.161 if dain else 0.186) * u + r) * sin(a),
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

                def fall(u, v):
                    return panel(u, 0.649 * v) + V(
                        (
                            -s * 0.018,
                            -0.021 - 0.009 * sin(13 * v - 2 * u),
                            u * (0.024 if dain else 0.225 - 0.169 * v),
                        )
                    )

                shell(22, 23, fall, worn, 0 if dain else 1, s > 0, 0.463)
                for i in (0, 1):
                    trim(lambda t: fall(t, i), 0.0046, edge if dain else brass, 22)
                    stitches(lambda t: fall(t, 0.023 + 0.954 * i), 39, 0.00137, brown)
                trim(lambda v: fall(1, v), 0.0047, calf, 23)
                if not dain:
                    for j in range(11):
                        p = fall(0.061 + 0.079 * j, 0.498)
                        medallion(p, -Y, 0.0128, brass)
                    for j in range(24):
                        p = fall(1, j / 24)
                        line(
                            [p + 0.031 * Z, p, p - rand(0.013, 0.061) * Z],
                            0.0036,
                            vary(glove),
                            0,
                            6,
                            4,
                        )
    bind("Body")
    for j in range(2):
        belt = loft(
            [
                (0, 0.002, 1.171 + 0.053 * j, 0.198, 0.193 if dain else 0.166),
                (0, 0.003, 1.217 + 0.053 * j, 0.194, 0.2 if dain else 0.172),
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
            V((-0.027, -0.196 if dain else -0.171, 1.202 + j * 0.053)),
            0.034 * X + 0.025 * Z,
            0.034 * X - 0.025 * Z,
            0.0042,
            brass,
            4,
            5,
        )

    hinge("Bag", V((0.16, -0.087, 1.226)))
    if dain:
        for i in range(3):
            q = V((0.247 + 0.009 * i, -0.119 + 0.071 * i, 0.956))
            w = 0.036
            rod(q - 0.211 * Z, q + 0.201 * Z, w, iron, 3)
            for j in range(21):
                ring(q + (0.191 - 0.019 * j) * Z, w * X, w * Y, 0.0014, leather, 13, 4)
            for j in range(12):
                p = q + w * X * sin(tau * j / 12) + w * Y * cos(tau * j / 12)
                rod(p - 0.209 * Z, p + 0.199 * Z, 0.0017, iron, 3, 1, 4)
            for j in (-0.154, 0.151):
                ring(q + j * Z, w * X, w * Y, 0.0047, brass, 15, 5)
            line(
                [q + 0.177 * Z, q + 0.227 * Z - 0.012 * X, q + 0.293 * Z - 0.101 * X],
                0.014,
                leather,
            )
            oval(q + 0.201 * Z, w * X, w * Y, 0.003 * Z, soot)
        for i in range(2):
            p = V((0.104 + 0.062 * i, -0.192, 1.057))
            loft(
                [
                    row(p + z * Z, r, r)
                    for z, r in [
                        (-0.084, 0.006),
                        (-0.074, 0.033),
                        (0.031, 0.038),
                        (0.073, 0.019),
                        (0.094, 0.021),
                    ]
                ],
                (0.154, 0.124, 0.086),
                1,
                19,
                13,
            )
            rod(p + 0.084 * Z, p + 0.106 * Z, 0.017, brown)
            ring(p + 0.073 * Z, 0.022 * X, 0.022 * Y, 0.0037, brass, 16, 4)
            ring(p + 0.024 * Z, 0.036 * X, 0.036 * Y, 0.0058, leather, 16, 5)
            rod(p + 0.022 * Z, p + 0.166 * Z + 0.046 * Y, 0.0046, leather)
        for j in range(4):
            p = V((0.076 + 0.017 * j, -0.271, 1.118))

            def rag(u, v):
                return p + V(
                    (
                        0.031 * sin(5 * u) + (0.024 + 0.016 * u) * (v - 0.5),
                        -0.013 * cos(7 * v + u),
                        -(0.363 + 0.019 * j) * u,
                    )
                )

            shell(11, 14, rag, linen, 0, False, 0.414)
            trim(lambda v: rag(0.969, v), 0.0051, edge, 14)
            rod(p, p + 0.096 * Y + 0.074 * Z, 0.0087, leather)
    else:
        satchel(V((0.221, 0.031, 1.073)), 0.053, 0.087, 0.131)
        for i in range(4):
            p = V((0.236 + 0.008 * i, -0.086, 1.143 - 0.061 * i))
            line([p + 0.09 * Z, p - 0.013 * Y, p - 0.047 * X - 0.092 * Z], 0.0054, iron)
            medallion(p, -Y, 0.0198, brass)
    hinge("Tags", V((-0.142, -0.118, 1.211)))
    if dain:
        # Inspected filter, separate round mask, and a shallow sieve.
        q = V((-0.244, -0.097, 1.09))
        oval(q, 0.061 * X, 0.096 * Y, 0.099 * Z, glove)
        line([q + 0.044 * Z, q + 0.101 * Z, q + 0.121 * Z + 0.093 * X], 0.0122, leather)
        n = V((-0.698, -0.716, 0))
        x = Z.cross(n)
        p = q + 0.086 * n
        rod(q, p, 0.047, iron, 3)
        ring(p, 0.048 * x, 0.048 * Z, 0.0064, brass, 22, 5)
        for i in range(-4, 5):
            a = 0.009 * i
            r = (0.047**2 - a * a) ** 0.5
            rod(p + a * x - r * Z, p + a * x + r * Z, 0.002, iron, 3, 1, 4)
            rod(p + a * Z - r * x, p + a * Z + r * x, 0.002, iron, 3, 1, 4)
        satchel(V((-0.031, -0.19, 0.946)), 0.101, 0.053, 0.139)
        p = V((-0.031, -0.291, 1.048))
        rod(p, p + 0.053 * Y, 0.063, brown)
        ring(p, 0.063 * X, 0.063 * Z, 0.0069, brass, 22, 6)
        for i in range(-8, 9):
            w = 0.007 * i
            r = (0.061**2 - w * w) ** 0.5
            rod(p + w * X - r * Z, p + w * X + r * Z, 0.00137, iron, 3, 1, 4)
            rod(p + w * Z - r * X, p + w * Z + r * X, 0.00137, iron, 3, 1, 4)
        rod(p + 0.06 * Z, p + 0.171 * Z + 0.108 * Y, 0.007, leather)
    else:
        for i in range(6):
            p = V(
                (
                    -0.186 + 0.051 * i,
                    -0.201 - 0.01 * i,
                    1.044 - 0.117 * sin(i * 1.78) ** 2,
                )
            )
            rod(V((-0.146, -0.174, 1.209)), p, 0.004, iron, 3)
            ring(p, 0.021 * X, 0.027 * Z, 0.0047, brass, 16, 5)
            rod(p - 0.026 * Z, p - 0.143 * Z, 0.0067, iron, 3)
            rod(p - 0.117 * Z, p - 0.117 * Z + 0.017 * X, 0.0046, steel, 3)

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

        shell(26, 33, boot, hide if dain else ironwork, 1 if dain else 3, True, 0.32)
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

        shell(
            27,
            21,
            shoe,
            lambda u, v: dark if u < 0.183 else hide(u, v) if dain else ironwork(u, v),
            1,
        )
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
        a = V((s * (0.229 if dain else 0.24), -0.006, 1.678))
        b = V((0.307, 0.019, 1.349)) if s == 1 else V((-0.316, 0.004, 1.352))
        if not dain:
            b = V((0.287, -0.074, 1.324)) if s == 1 else V((-0.328, -0.046, 1.312))
        if dain:
            c = V((0.366, -0.126, 1.114)) if s == 1 else V((-0.476, -0.299, 1.526))
        else:
            c = V((-0.042, -0.336, 1.307)) if s == 1 else V((-0.138, -0.317, 1.511))
        arms[s] = a, b, c
        hinge("Sleeve." + h, a, "Spine")
        oval(a, X * 0.079, Y * 0.085, Z * 0.078, grain if dain else ironwork)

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

        upper = sleeve(a, b, 0.078 if dain else 0.085, grain if dain else ironwork)
        oval(b, 0.074 * X, 0.068 * Y, 0.071 * Z, grain if dain else ironwork)
        hinge("Forearm." + h, b, "Sleeve." + h)
        fore = sleeve(b, c, 0.074, grain if dain else ironwork)

        def cuff(u, v):
            p = fore(0.233 + 0.741 * u, v)
            return p.lerp(b.lerp(c, 0.233 + 0.741 * u), -0.127 + 0.191 * u**4)

        shell(29, 16, cuff, grain if dain else ironwork, 1, True, 0.382)
        for j in (0.026, 0.113, 0.891, 0.966):
            trim(lambda t: cuff(j, t), 0.0048, calf, 28)
        trim(lambda t: cuff(t, s * 0.223), 0.005, calf, 17)
        studs(lambda t: cuff(t, s * 0.223), 5, 0.006, brass)
        stitches(lambda t: cuff(t, s * 0.239), 17, 0.00132, brown)
        shell(23, 4, lambda u, v: c.lerp(cuff(1, v), u), collar, 0)
        oval(c, 0.042 * X, 0.041 * Y, 0.043 * Z, glove, 0, 15, 9)
        hinge("Hand." + h, c, "Forearm." + h)
        if dain:
            grip = (
                c + V((0.002, -0.053, -0.089))
                if s > 0
                else c + V((-0.009, -0.089, -0.019))
            )
        else:
            grip = (
                c + V((-0.037, -0.078, 0.001))
                if s > 0
                else c + V((0.023, -0.097, 0.004))
            )
        palms[s] = grip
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

    h = palms[-1] - 0.013 * Y - 0.009 * Z
    k = palms[1] - 0.014 * Y - 0.014 * Z
    if dain:
        hinge("Rod", h, "Hand.-1")
        foot = V((h.x, h.y, 0.076))
        rod(foot, h + 0.434 * Z, 0.0147, ironwork, 3, 16, 12)
        ring(h + 0.458 * Z, 0.027 * X, 0.027 * Z, 0.0061, iron, 26, 7)
        line(
            [
                foot + 0.096 * Z,
                foot,
                foot - 0.03 * X - 0.047 * Z,
                foot - 0.077 * X - 0.063 * Z,
            ],
            0.017,
            iron,
            3,
            17,
            8,
        )
        for i in (-0.29, -0.096, 0.066, 0.341, 0.408):
            ring(h + i * Z, 0.017 * X, 0.017 * Y, 0.0031, brass, 14, 4)
        hinge("Filter", k, "Hand.1")
        rho = Q(Y, -0.096)
        x = rho @ X
        z = rho @ Z
        origin = k - 0.293 * z
        for j in (-1, 1):
            rod(
                origin + j * 0.117 * x - 0.302 * z,
                origin + j * 0.117 * x + 0.302 * z,
                0.016,
                calf,
            )
            rod(
                origin + j * 0.293 * z - 0.117 * x,
                origin + j * 0.293 * z + 0.117 * x,
                0.017,
                calf,
            )
            rod(
                origin + j * 0.103 * x - 0.292 * z,
                origin + j * 0.103 * x + 0.292 * z,
                0.0052,
                iron,
                3,
            )
            for a in (-1, 1):
                p = origin + j * 0.117 * x + a * 0.293 * z
                bead(p, 0.016, iron, 3, 8)
                bead(p - 0.014 * Y, 0.0076, brass, 3, 6)
        rod(origin - 0.293 * z, origin + 0.293 * z, 0.0068, iron, 3)
        rod(origin - 0.117 * x, origin + 0.117 * x, 0.0086, iron, 3)
        for i in range(53):
            p = origin + 0.011 * (i - 26) * z
            rod(p - 0.113 * x, p + 0.113 * x, 0.00192, iron, 3, 1, 4)
        for i in range(21):
            p = origin + 0.011 * (i - 10) * x
            rod(p - 0.284 * z, p + 0.284 * z, 0.00173, iron, 3, 1, 4)
        for j in range(7):
            hinge("Cinder." + str(j), origin, None)
            for i in range(21):
                p = origin + V(
                    (0.047 * (i % 3 - 1), rand(-0.013, 0.023), 0.039 * (i // 3 - 3))
                )
                d = V((rand(-0.029, 0.024), rand(-0.136, -0.031), rand(-0.051, 0.047)))
                line([p, p + d * 0.51, p + d], 0.0046, glow, 4, 5, 4)
                oval(p, 0.011 * X, 0.023 * Y, 0.014 * Z, vary(soot), 0, 6, 4)
    else:
        # The upper and lower palms share a single staff transform.
        hinge("Key", h, "Hand.-1")
        axis = (h - k).normalized()
        x = Y.cross(axis).normalized()
        y = axis.cross(x).normalized()
        foot = h - axis * ((h.z - 0.031) / axis.z)
        lintel = h + 0.613 * axis
        rod(foot, lintel, 0.017, ironwork, 3, 26, 14)
        for u in (0.069, 0.089, 0.206, 0.449, 0.682, 0.731, 0.848, 0.878, 0.934):
            p = foot.lerp(lintel, u)
            for j in (-0.009, 0.009):
                ring(p + j * axis, 0.021 * x, 0.021 * y, 0.0044, rivet, 16, 5)
            rod(p - 0.011 * axis, p + 0.011 * axis, 0.0223, iron, 3)
        lozenge(lintel + 0.036 * axis, 0.027 * x, 0.027 * y, 0.06 * axis, steel)
        p = lintel - 0.123 * axis
        rod(p - 0.251 * x, p + 0.094 * x, 0.016, ironwork, 3)
        ring(p + 0.111 * x, 0.032 * x, 0.032 * axis, 0.0077, rivet, 21, 6)
        for i in range(5):
            v = p - (0.113 + 0.027 * i) * x
            rod(v, v - (0.041 + 0.033 * (i % 2)) * axis, 0.0098, rivet, 3)
            rod(
                v - 0.037 * axis - 0.016 * x,
                v - 0.037 * axis + 0.016 * x,
                0.009,
                steel,
                3,
            )
        for i in (-1, 1):
            for j in (-1, 1):
                line(
                    [
                        p + 0.079 * i * x,
                        p + 0.042 * i * x + 0.037 * j * axis,
                        p + 0.094 * j * axis,
                    ],
                    0.0091,
                    steel,
                    3,
                )
        medallion(p - 0.019 * y, -y, 0.021, rivet)
        origin = p - 0.093 * x
        hinge("Chain", origin, "Key")
        for i in range(17):
            ring(
                origin - 0.019 * i * Z,
                0.0071 * (X if i % 2 else Y),
                0.012 * Z,
                0.0027,
                iron,
                10,
                4,
            )
        lozenge(origin - 0.331 * Z, 0.019 * X, 0.019 * Y, 0.027 * Z, rivet)
        for i in range(9):
            hinge("Rain." + str(i), origin, None)
            for j in range(27):
                a = tau * j / 27
                r = 0.166 + 0.02 * cos(13 * a + i)
                p = origin + r * sin(a) * X + r * cos(a) * Z + rand(-0.039, 0.063) * Y
                if cos(a) < -0.66:
                    p.x = origin.x + 0.061 * sin(a)
                    p.z -= 0.179 * (1 - abs(sin(a)))
                d = V((0.007, 0.014, rand(0.027, 0.104)))
                line([p, p + d * 0.51, p + d], rand(0.0021, 0.0051), silver, 4, 4, 4)
                oval(
                    p, 0.0069 * X, 0.0067 * Y, 0.015 * Z, (0.103, 0.283, 0.451), 2, 6, 4
                )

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
                (0.113, 0.336, 0.591, 1) if not dain else (0.842, 0.177, 0.047, 1)
            )
            shader.inputs["Emission Strength"].default_value = 1.206 if dain else 1.492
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
        draw = attack * (pulse(6, 18, 22, 32) if dain else pulse(11, 26, 32, 48))
        plant = attack * (pulse(17, 31, 46, 67) if dain else pulse(22, 43, 58, 78))
        strike = attack * (pulse(22, 33, 41, 58) if dain else pulse(31, 44, 53, 71))
        settle = attack * (pulse(46, 54, 59, 72) if dain else pulse(55, 66, 71, 84))
        win = action == "Victory"
        survey = win * pulse(2, 22, 55, 76)
        decree = win * pulse(24, 42, 53, 74)
        recoil = (action == "Hit") * pulse(0, 6, 8, 21)
        fall = beat("Yield", 0.01, 0.713)
        bow = beat("Yield", 0.33, 0.984)
        q = Q(
            Z, 0.086 * walk + 0.137 * draw + (-0.136 if dain else 0.077) * strike
        ) @ Q(X, 0.059 * plant + 0.082 * fall)
        sq = Q(
            X,
            0.129 * plant
            + (0.116 if dain else 0.082) * strike
            - 0.108 * draw
            - 0.149 * decree
            + 0.399 * bow
            - 0.229 * recoil
            - 0.024 * idle,
        ) @ Q(
            Z,
            -0.138 * walk
            + (-0.218 if dain else 0.119) * strike
            + (0.316 if dain else -0.184) * draw
            + 0.226 * recoil
            - 0.232 * survey,
        )
        shift = V(
            (
                0.021 * walk - 0.048 * plant,
                -(0.189 if dain else 0.236) * plant
                - 0.107 * strike
                + 0.097 * recoil
                - 0.069 * fall,
                -0.041 * walk * walk
                - 0.032 * step
                - (0.083 if dain else 0.043) * plant
                - 0.046 * strike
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
                + (-0.217 if dain else 0.164) * plant
                - 0.112 * strike
                + (0.098 if dain else -0.149) * draw
                + 0.077 * weigh
                + 0.296 * survey
                - 0.453 * decree
                - 0.364 * recoil
                + 0.167 * bow,
            )
            @ Q(
                X,
                0.14 * survey
                + 0.222 * weigh
                - 0.236 * decree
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
                - 0.463 * fall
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
                - (0.21 if dain else 0.382) * fall
                + 0.136 * recoil
                + 0.037 * idle
                - 0.153 * survey,
            )
            @ Q(Y, 0.158 * wave + 0.128 * strike + 0.084 * survey),
        )
        for s in (-1, 1):
            h = str(s)
            if not dain:
                # The heavy train swings away from the floor as the suit folds.
                trail = (
                    0.176 * step
                    + 0.071 * wave
                    + 0.154 * draw
                    + 0.123 * plant
                    + 0.371 * recoil
                    + 0.616 * fall
                    - 0.101 * bow
                    + 0.073 * survey
                    + 0.126 * decree
                )
                key(
                    "Train." + h,
                    Q(X, trail) @ Q(Y, -s * (0.061 * plant + 0.114 * fall)),
                )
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
                extra = V() if arm and dain else axis - d * length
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
                return hip + axis + extra if arm else hip + k + extra

            lead = s < 0
            goal = legs[s][-1] + V(
                (
                    s * (0.073 * plant * lead + 0.037 * fall),
                    0.167 * s * stride
                    + (
                        -(0.316 if dain else 0.336) * plant - 0.293 * fall
                        if lead
                        else 0.273 * fall
                    ),
                    0.126 * max(0, s * walk) ** 2
                    + (
                        0.132
                        * attack
                        * (
                            (
                                pulse(17, 23, 25, 31) + pulse(46, 53, 56, 67)
                                if dain
                                else pulse(22, 31, 34, 43) + pulse(58, 68, 71, 78)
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
            if dain and s < 0:
                orient = Q(
                    X,
                    -0.114 * walk
                    + 0.062 * idle
                    + 0.226 * draw
                    - 0.472 * strike
                    - 0.173 * survey
                    - 0.259 * bow,
                ) @ Q(Y, -0.156 * draw + 0.106 * strike + 0.143 * recoil)
                goal = wrist + V(
                    (
                        -0.064 * draw + 0.034 * walk,
                        -0.071 * walk - 0.066 * survey - 0.227 * plant + 0.044 * idle,
                        0.113 * max(0, walk)
                        + 0.13 * draw
                        + 0.201 * decree
                        + 0.079 * recoil
                        + 0.073 * fall,
                    )
                )
            elif dain:
                goal = home + V(
                    (
                        0.051,
                        -0.131 + 0.144 * walk - 0.023 * idle,
                        0.045 * idle + 0.119 * step + 0.342 * fall + 0.139 * recoil,
                    )
                )
                goal = goal.lerp(V((0.39, -0.486, 1.363)), weigh)
                goal = goal.lerp(V((0.476, -0.173, 1.687)), draw)
                goal = goal.lerp(V((0.171, -0.959, 1.571)), strike)
                goal = goal.lerp(V((0.419, -0.354, 1.231)), settle)
                goal = goal.lerp(V((0.199, -0.511, 1.576 - 0.274 * decree)), survey)
                orient = Q(
                    X,
                    0.218 * walk
                    + 0.293 * draw
                    - 0.697 * strike
                    - 0.246 * survey
                    + 0.124 * settle
                    - 0.083 * bow,
                ) @ Q(Y, -0.134 * walk - 0.478 * draw + 0.213 * strike + 0.09 * survey)
            else:
                # Both grips stay on the same rigid object. The socket rises
                # with either step, turns in the lock and settles once more.
                orient = (
                    Q(
                        X,
                        0.061 * walk
                        - 0.038 * idle
                        + 0.15 * draw
                        + 0.596 * strike
                        + 0.229 * bow
                        - 0.096 * recoil,
                    )
                    @ Q(
                        Y,
                        0.017 * idle
                        + 0.103 * walk
                        - 0.297 * draw
                        + 0.258 * strike
                        + 0.207 * fall,
                    )
                    @ Q(Z, 0.082 * wave - 0.214 * draw + 1.59 * strike - 0.514 * survey)
                )
                lift = (
                    0.097 * step
                    + 0.142 * draw
                    + 0.164 * decree
                    + 0.096 * recoil
                    + 0.062 * settle
                )
                c = arms[-1][-1]
                goal = c + V(
                    (
                        0.061 * walk + 0.075 * strike + 0.042 * survey,
                        -0.057 * stride
                        - 0.033 * idle
                        - 0.094 * draw
                        - 0.289 * plant
                        - 0.095 * strike
                        - 0.081 * fall,
                        0.027 * idle
                        + 0.041 * abs(walk)
                        + lift
                        - 0.129 * strike
                        - 0.066 * plant
                        - 0.123 * fall,
                    )
                )
                off = goal + orient @ (foot - c)
                goal += orient @ (wrist - c) + Z * max(0.0, 0.029 - off.z)
                if s < 0:
                    key(
                        "Chain",
                        orient.inverted()
                        @ Q(
                            X,
                            -0.197 * walk
                            + 0.314 * draw
                            + 0.557 * strike
                            - 0.491 * settle
                            + 0.093 * idle,
                        )
                        @ Q(Y, 0.172 * draw - 0.352 * strike + 0.127 * recoil),
                    )
            actual = reach(
                arms[s],
                "Sleeve.",
                "Forearm.",
                "Hand.",
                goal,
                orient,
                0.634 * s * X - Z + 0.498 * Y,
                True,
            )
            if (s > 0) == dain:
                release = actual + orient @ (origin - wrist)
            for j in range(5):
                bend = (
                    0.033 * idle
                    + 0.054 * walk
                    - 0.066 * strike
                    + 0.047 * recoil
                    + 0.053 * bow
                ) * (1 - 0.096 * j)
                key(f"Finger.{h}.{j}", Q(Y, s * bend))
        for i in range(7 if dain else 9):
            if dain:
                prop = f"Cinder.{i}"
                hit = 34 + 2 * i
                u = attack * pulse(hit - 7, hit, hit + 4, hit + 16)
                visible = attack * pulse(hit - 8, hit - 4, hit + 3, hit + 11)
                target = V(
                    (
                        0.059 * sin(i * 0.5 * pi),
                        -2.061 + 0.121 * (6 - i),
                        0.814 + 0.097 * cos(0.5 * pi * i),
                    )
                )
                loc = release.lerp(target, u) + V(
                    (0.099 * sin(2 * pi * u), 0, 0.086 * sin(pi * u))
                )
                turn = Q(Y, 1.748 * i + 3.112 * u)
            else:
                prop = f"Rain.{i}"
                u = attack * pulse(38 + i * 0.916, 48 + i, 55 + i, 72 + i)
                visible = attack * pulse(37 + i * 0.916, 42 + i * 0.916, 51 + i, 62 + i)
                target = V(
                    (
                        -0.112 * sin(0.5 * pi * i),
                        -2.478 + 0.102 * (8 - i),
                        1.037 + 0.13 * cos(0.5 * pi * i),
                    )
                )
                loc = release.lerp(target, u) + V(
                    (
                        0.097 * sin(u * tau),
                        0,
                        0.194 * sin(pi * u)
                        - 0.412 * attack * pulse(51 + i, 61 + i, 66 + i, 78 + i),
                    )
                )
                turn = Q(Y, 0.198 * i + 4.62 * u) @ Q(X, -0.367 * sin(u * pi))
            size = 0.0001 + visible * (0.146 + 0.854 * u)
            key(prop, turn, loc - origin)
            b = rig.pose.bones[prop]
            b.scale = (size,) * 3
            b.keyframe_insert("scale", frame=round(f * t))

    bake(rig, durations, pose)
