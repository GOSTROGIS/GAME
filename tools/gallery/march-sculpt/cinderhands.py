"""Cinderward. Orik the Last Smith and Sava the Quench-master."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z


def build(title, original_sha, painting, paint_sha, durations):
    orik = title == "Orik Senn"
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
    rng = random.Random(6851 if orik else 93441)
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
        # Project the left cheek of the smith and the right of the quench-master.
        if orik:
            xp = 512.8 - 0.321 * abs(x) - 0.017 * z + 3 * g(x, z + 89, 46, 32)
            yp = 158.4 - 0.344 * z - 0.009 * abs(x)
        else:
            xp = 454.8 + 0.327 * abs(x) + 0.031 * z - 2 * g(x, z + 91, 39, 36)
            yp = 162.1 - 0.328 * z + 0.004 * abs(x)
        i, j = int(xp), int(yp)
        return tuple(
            (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
            + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i))
            * (yp - j)
        )

    mm = 0.000491 if orik else 0.000478

    def pt(x, y, z):
        return head + mm * V((x, y, z))

    skin = (0.20, 0.123, 0.084) if orik else (0.167, 0.091, 0.048)
    profiles = [
        (-281, 0.5, -173, 0.5),
        (-269, 59, -157, 69),
        (-245, 104, -111, 119),
        (-211, 134, -69, 159),
        (-173, 152, -39, 182),
        (-126, 163, -11, 201),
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
    if orik:
        profiles = [
            (-281, 1, -170, 0.1),
            (-270, 64, -141, 76),
            (-242, 114, -112, 121),
            (-207, 147, -65, 146),
            (-173, 144, -39, 171),
            (-121, 161, -18, 191),
            (-79, 183, -3, 211),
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
        f = -22 * g(x - 113, z + 62, 56, 42) + (17 if orik else 6) * g(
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
        f += (9 if orik else 4) * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
        f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
        f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
        f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
            x - 154, z - 11 + 0.211 * (x - 143), 29, 4
        )
        f -= 8 * g(x, z + 243, 69, 18)
        for k in range(3):
            f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
        if orik:
            f -= 11 * g(x, z + 89, 31, 44) + 16 * g(x - 74, z - 39, 52, 19)
            f += (
                14 * g(x - 137, z + 105, 56, 69)
                + 8 * g(x - 107, z + 147, 34, 39)
                + 7 * g(x - 132, z + 56, 41, 33)
            )
            f += 3 * g(x - 93 + 0.27 * (z + 186), z + 179, 7, 34)
        else:
            f += (
                7 * g(x, z + 42, 19, 61)
                + 10 * g(x - 16, z + 91, 21, 21)
                + 7 * g(x - 72, z - 33, 52, 16)
            )
            f -= (
                9 * g(x - 71, z + 5, 47, 24)
                + 12 * g(x - 134, z + 128, 32, 42)
                + 6 * g(x - 111, z + 68, 49, 31)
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
            shade(pigment(x, z), 0.452 if orik else 0.407),
            exposed,
        )

    bind("Head")
    first = len(points)
    shell(149, 127, skinpoint, complexion, 0, False, 0.051)
    for s in (-1, 1):

        def aperture(u, v):
            x = 33 + 95 * u
            z = (
                (7 if orik else 4) * u
                - 8
                + sin(pi * u) * (-11 + (27 if orik else 34) * v)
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
            z = (23 if orik else 31) + 16 * sin(j * pi / 18) + 4 * s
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
        x = (139 if orik else 138) * (u - 0.5)
        z = (
            -171
            - (13 if orik else 5) * abs(2 * u - 1) ** 2
            + sin(pi * u)
            * (((12 if orik else 21) if k else -21) * v + 2.46 * cos(5 * pi * u) * v)
        )
        return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))

    for k in (0, 1):

        def tone(u, v):
            x, y, z = (mouth(u, v, k) - head) / mm
            return mix((0.086, 0.025, 0.018), pigment(x, z), 0.211 + 0.323 * v)

        shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
    line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)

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
    if orik:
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
        for j in range(538):
            z = rand(-265, -113)
            x = rand(-0.88, 0.88) * section(z)[0]
            if abs(x) < 79 and (-207 < z < -141 or z > -118):
                continue
            rod(
                facepos(x, z, 1.07),
                facepos(x + rand(-2, 3), z - 5, 2.6),
                rand(0.00026, 0.00053),
                vary((0.16, 0.143, 0.12)),
                0,
                1,
                4,
            )
    else:
        for i in range(37):
            x = rand(35, 146)
            z = rand(-93, -33)
            bead(facepos(x, z, 1), rand(0.00057, 0.00122), shade(skin, 0.51), 0, 4)
        bead(facepos(-67, 97, 1), 0.00192, shade(skin, 0.28), 0, 8)
    hair = (0.042, 0.034, 0.029) if orik else (0.008, 0.006, 0.005)
    shine = (0.163, 0.142, 0.118) if orik else (0.031, 0.022, 0.014)

    def cap(a, t):
        theta = (1.784 - (0.893 if orik else 0.754) * cos(a) + 0.091 * cos(5 * a)) * t
        return pt(
            213 * sin(theta) * sin(a), 24 - 271 * sin(theta) * cos(a), 304 * cos(theta)
        )

    shell(
        64,
        26,
        lambda u, v: cap(tau * v, u),
        lambda u, v: shade(hair, 0.871 + 0.278 * cos(81 * v + 7 * u)),
        0,
        True,
    )
    for s in (-1, 1):
        for i in range(69):
            a = 0.006 + i * pi / 69
            ps = []
            for j in range(17):
                u = j / 16
                t = 1.031 - 0.576 * sin(pi * u**0.93) + 0.126 * u
                k = sin(9 * u + 4 * a) * (0.111 if orik else 0.066)
                b = a + (pi - a) * u + k
                p = cap(s * b, t + rand(-0.031, 0.018)).lerp(
                    head, -rand(0.029, 0.046) - 0.061 * sin(pi * u)
                )
                ps.append(p)
            strand(ps, rand(0.0042, 0.0082), vary(hair), 13, 5)
            strand(
                [p.lerp(head, -0.036) for p in ps],
                rand(0.00066, 0.00133),
                vary(shine, 0.74),
                13,
                4,
            )
        for i in range(17):
            a = i / 16
            ps = [
                pt(
                    s * (169 + 34 * a + 14 * sin(3 * t + i)),
                    -137 + 111 * t + 24 * a,
                    136 + 69 * a - 179 * t,
                )
                for t in [j / 13 for j in range(14)]
            ]
            strand(ps, rand(0.0011, 0.0041), vary(hair), 12, 5)
        for i in range(8):
            paths = [
                pt(
                    s * (202 + 16 * sin(7 * t + i) + 11 * t),
                    -109 + 41 * t + 8 * i,
                    116 - 184 * t + 8 * sin(9 * t + i),
                )
                for t in [k / 14 for k in range(15)]
            ]
            strand(paths, rand(0.0007, 0.0017), vary(shine, 0.54), 17, 4)
    for j in range(66):
        x = (j - 33) / 33
        ps = []
        for k in range(17):
            t = k / 16
            a = t * pi * 0.795 - (0.493 if orik else 0.349) + rand(-0.083, 0.084)
            u = 1.568 * x + 0.147 * sin(11 * t + 3 * x + rand(-0.193, 0.197)) * sin(
                pi * t
            )
            p = pt(
                222 * sin(u),
                14 + 287 * sin(a) * cos(u),
                (301 if orik else 304) * cos(a) * cos(u),
            )
            ps.append(p.lerp(head, -rand(0.006, 0.039)))
        strand(ps, rand(0.0036, 0.0071), vary(hair, 0.393), 15, 5)
        strand([p.lerp(head, -0.045) for p in ps], 0.00132, vary(shine, 0.69), 15, 4)
    if orik:
        for j in range(89):
            x = rand(-151, 149)
            ps = [
                pt(
                    x + 31 * sin(6 * t + j) - 17 * t,
                    -14 - 224 * t + 0.003 * x * x,
                    316
                    - 163 * t**2
                    + 24 * sin(7 * t + j)
                    - 0.0031 * x * x
                    + rand(-7, 7),
                )
                for t in [i / 12 for i in range(13)]
            ]
            strand(ps, rand(0.0024, 0.0064), vary(hair), 13, 5)
            strand([p.lerp(head, -0.044) for p in ps], 0.00094, vary(shine), 12, 4)
        for j in range(67):
            x = rand(-1.339, 1.339)
            a = rand(-0.496, 1.348)
            ps = []
            for k in range(10):
                t = k / 9
                b = a + t * 0.661
                u = x + 0.153 * sin(6 * t + j)
                ps.append(
                    pt(
                        224 * sin(u), 22 + 291 * sin(b) * cos(u), 319 * cos(b) * cos(u)
                    ).lerp(head, -0.036 * sin(t * pi))
                )
            strand(ps, rand(0.0022, 0.0042), vary(shine, 0.667), 11, 4)
    else:
        knot = pt(14, 254, -61)
        oval(knot, 0.096 * X, 0.081 * Y, 0.093 * Z, hair, 0, 23, 14)
        for i in range(45):
            a = tau * i / 45
            ps = [
                knot
                + V(
                    (
                        0.093 * sin(a + 2 * t) * sin(pi * t),
                        0.083 * cos(pi * t),
                        0.096 * cos(a + 2 * t) * sin(pi * t),
                    )
                )
                for t in [j / 14 for j in range(15)]
            ]
            strand(ps, rand(0.0027, 0.0094), vary(shine, 0.66), 15, 5)
        for j in range(47):
            x = rand(-82, 39)
            side = 1 if j % 3 else -1
            ps = [
                pt(
                    x * (1 - t) + side * 186 * t + 5 * sin(13 * t + j),
                    -214 + 171 * t * t + 18 * cos(9 * t + j) + rand(-9, 9),
                    159 + 28 * sin(4 * t + j) + 96 * sin(3 * t) - 123 * t,
                )
                for t in [i / 13 for i in range(14)]
            ]
            strand(ps, rand(0.0032, 0.0074), vary(hair), 17, 5)
            strand([p.lerp(head, -0.051) for p in ps], 0.00126, vary(shine), 14, 4)
        for i in range(15):
            f = i / 14
            ps = [
                pt(x + rand(-4, 4), y + rand(-9, 9), z + f * 27 + rand(-7, 7))
                for x, y, z in [
                    (-104, -198, 188),
                    (-74, -202, 219),
                    (-19, -181, 243),
                    (21, -157, 263),
                    (51, -107, 292),
                    (89, -46, 279),
                ]
            ]
            strand(ps, rand(0.0019, 0.0049), vary(hair), 13, 5)
            strand(
                [p.lerp(head, -0.042) for p in ps], 0.00094, vary(shine, 0.581), 13, 4
            )
        slate = (0.008, 0.012, 0.017)
        for i in range(4):

            def wrap(u, v):
                a = pi * (v - 0.5) * 1.377
                r = (
                    0.108
                    - 0.047 * abs(2 * v - 1) ** 5
                    + (1 - abs(2 * v - 1) ** 4)
                    * (0.018 + 0.008 * sin(pi * u) + 0.004 * cos(13 * a + 4 * u + i))
                )
                return head + V(
                    (
                        r * sin(a),
                        -0.052
                        + 0.064 * u
                        + 0.046 * i
                        + 0.011 * sin(a * 2)
                        + 0.068 * sin(a) ** 2
                        - 0.023 * abs(2 * v - 1) ** 5,
                        0.027 + (r + 0.006 * i) * cos(a) - 0.021 * i,
                    )
                )

            shell(
                53,
                11,
                wrap,
                lambda u, v: shade(
                    slate, 1 + 0.271 * cos(43 * v + u) + 0.301 * sin(17 * u + 3 * v)
                ),
                0,
                False,
                0.31,
            )
            trim(lambda t: wrap(0, t), 0.0034, shade(slate, 1.89), 47)
            if not i:
                stitches(lambda t: wrap(0.122, t), 38, 0.00131, (0.086, 0.043, 0.023))
        for i in range(4):
            strand(
                [
                    pt(
                        -173 - 53 * t + 17 * sin(t * 12 + i),
                        -109 - 114 * t + 12 * i,
                        129 - 337 * t + 21 * sin(7 * t),
                    )
                    for t in [j / 21 for j in range(22)]
                ],
                0.00127,
                hair,
                25,
                5,
            )
    turn = (
        Q(Z, 0.227 if orik else -0.227)
        @ Q(Y, 0.037 if orik else -0.022)
        @ Q(X, 0.057 if orik else -0.037)
    )
    for j in range(first, len(points)):
        points[j] = head + turn @ (points[j] - head)

    # Slit undercoats and an asymmetric hem. The two front falls and two back pleats
    # are cut free at the waist so that each knee can clear its own panel.
    calf = (0.066, 0.034, 0.017)
    coat = (0.021, 0.016, 0.013) if orik else (0.014, 0.014, 0.012)
    leather = (0.036, 0.024, 0.016)

    def oily(u, v):
        return shade(
            leather,
            0.978
            + 0.231 * sin(52 * u - 12 * v)
            + 0.247 * cos(53 * v + 11 * u)
            + 0.149 * sin(75 * u - 62 * v),
        )

    length_skirt = 0.821 if orik else 0.938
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
            (0, 0, 1.659, 0.212 if orik else 0.239, 0.154),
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

        shell(9, 46, neckerchief, (0.071, 0.011, 0.006), 0, True)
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
                    (0.114, 0.121, 1.806),
                    (0.128, 0.033, 1.821),
                    (0.118, -0.118, 1.762),
                    (0.067, -0.164, 1.663),
                    (0.018, -0.162, 1.578),
                ]
            ]
            return spline(ps, u) + (v - 0.5) * V((s * 0.071, -0.027, 0.047))

        shell(6, 22, lapel, grain, 0, s > 0, 0.31)
        for i in (0, 1):
            trim(lambda t: lapel(t, i), 0.004, leather, 19)
        stitches(lambda t: lapel(t, 0.928), 27, 0.0015, brown)
    glove = (0.046, 0.026, 0.016)
    ember = (0.067, 0.011, 0.006)
    iron = (0.071, 0.063, 0.054)
    copper = (0.282, 0.089, 0.032)

    def ironwork(u, v):
        c = mix(iron, burn, 0.084 + 0.078 * cos(18 * v + 11 * u))
        return shade(
            c,
            1.061
            + 0.154 * cos(57 * u - v)
            + 0.23 * sin(38 * v + 2 * u)
            + 0.169 * cos(123 * v - 24 * u),
        )

    def worn(u, v):
        c = mix(
            (0.023, 0.016, 0.011) if orik else (0.027, 0.024, 0.021),
            iron,
            0.053 + 0.046 * cos(43 * u + 7 * v),
        )
        return shade(
            c,
            0.831
            + 0.113 * cos(38 * v + sin(12 * u))
            + 0.126 * sin(63 * v - 3 * u)
            - 0.077 * u**4,
        )

    for s in (-1, 1):
        hinge("Cape." + str(s), V((s * 0.149, 0.011, 1.708)), "Spine")

        def cape(u, v):
            t = pi * v
            return V(
                (
                    s
                    * (
                        0.124
                        + 0.021 * u
                        + (0.054 + (0.131 if orik else 0.106) * sin(pi * u * 0.49))
                        * sin(t)
                    ),
                    0.009 - (0.127 + 0.067 * u) * cos(t),
                    1.771
                    - (0.133 if orik else 0.095) * u
                    + 0.056 * sin(t)
                    - 0.021 * cos(t)
                    + 0.006 * sin(4 * t + u),
                )
            )

        shell(36, 18, cape, ironwork if orik else grain, 3 if orik else 0, s > 0, 0.32)
        for i in (0, 1):
            trim(lambda v: cape(i, v), 0.0041, iron, 27)
        trim(lambda u: cape(u, 0), 0.0041, leather, 17)
        studs(lambda t: cape(0.924, t), 14, 0.0047, brass)
        if orik:
            for t in (0.214, 0.409, 0.61, 0.791):
                trim(lambda u: cape(u, t), 0.0031, shade(steel, 0.63), 19)
                studs(lambda u: cape(u, t), 4, 0.0047, iron)
    bind("Spine")

    def bib(u, v):
        a = (2 * v - 1) * (1.48 - 0.547 * u)
        return V(
            (
                (0.189 + 0.027 * u) * sin(a),
                -(0.174 + 0.021 * u + 0.007 * sin(a * 9 + 5 * u)) * cos(a) - 0.016,
                1.202 + 0.385 * u + 0.011 * sin(a * 4 + u),
            )
        )

    shell(47, 26, bib, worn, 1, False, 0.49)
    for j in (0, 1):
        trim(lambda v: bib(j, v), 0.0046, leather, 37)
        trim(lambda u: bib(u, j), 0.0048, calf, 27)
        stitches(lambda v: bib(0.964 * j + 0.018, v), 41, 0.00151, brown)
        studs(lambda u: bib(u, 0.947 * j + 0.031), 7, 0.0047, brass)
    for s in (-1, 1):

        def strap(u, v):
            path = [
                V((s * x, y, z))
                for x, y, z in [
                    (0.159, 0.117, 1.193),
                    (0.045, 0.179, 1.401),
                    (-0.122, 0.201, 1.68),
                    (-0.159, 0.086, 1.804),
                    (-0.166, -0.024, 1.808),
                    (-0.153, -0.148, 1.733),
                    (-0.143, -0.194, 1.662),
                    (-0.139, -0.176, 1.561),
                    (-0.136, -0.167, 1.511),
                ]
            ]
            return spline(path, u) + (v - 0.5) * V((0.049, -0.004, 0.011))

        shell(7, 43, strap, hide, 1, True, 0.36)
        for j in (0, 1):
            trim(lambda t: strap(t, j), 0.0031, leather, 43)
            stitches(lambda t: strap(t, 0.091 + j * 0.812), 49, 0.0012, brown)
        p = strap(0.807, 0.5) - 0.005 * Y
        ring(p, 0.031 * X + 0.021 * Z, 0.031 * X - 0.021 * Z, 0.0042, brass, 4, 6)
        for j in range(3):
            bead(strap(0.879 + 0.05 * j, 0.5) - 0.006 * Y, 0.0053, brass, 3, 6)
        if orik:
            p = strap(0.77, 0.5) - 0.018 * Y
            ring(p, 0.024 * X, 0.027 * Z, 0.0043, iron, 19, 6)
            for i in range(3):
                q = p + 0.014 * X * (i - 1) - 0.131 * Z - 0.043 * Y
                rod(q - 0.132 * Z, q + 0.096 * Z, 0.0086, iron, 3)
                rod(q + 0.096 * Z, p - 0.021 * Z, 0.0043, brass, 3)
                ring(q - 0.093 * Z, 0.009 * X, 0.009 * Y, 0.0024, copper, 11, 4)
    if orik:
        for i in range(9):
            p = bib(0.484, 0.211 + 0.061 * i) - 0.007 * Y
            rod(
                p - 0.061 * Z,
                p + (0.037 + 0.029 * sin(0.93 * i)) * Z,
                0.0071,
                iron,
                3,
                4,
                7,
            )
            bead(p + (0.037 + 0.029 * sin(0.93 * i)) * Z, 0.0096, steel, 3, 7)
        for i in (0.387, 0.427):
            trim(lambda t: bib(i, 0.159 + 0.651 * t) - 0.016 * Y, 0.011, calf, 27)
        for i in range(2):
            q = V((-0.114, -0.208, 1.298 + 0.043 * i))
            rod(q, q + (0.223 - 0.046 * i) * X, 0.013, brass, 3, 4, 6)
            for k in (0, 1):
                rod(
                    q + (0.211 - 0.046 * i) * k * X,
                    q + (0.211 - 0.046 * i) * k * X + 0.084 * Y,
                    0.011,
                    iron,
                    3,
                )
            for j in range(9 - i * 2):
                bead(q + 0.013 * (2 * j + 1) * X - 0.012 * Y, 0.0041, iron, 3, 6)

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
                    else (0.133 + 1.473 * v if orik else 0.042 + 1.57 * v)
                )
                r = (0.01 + 0.021 * u) * (
                    0.429 * sin(14 * a + u * 4) + 0.251 * cos(27 * a - 3 * u)
                )
                return V(
                    (
                        (0.186 + (0.161 if orik else 0.186) * u + r) * sin(a),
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

                def facing(u, v):
                    return panel(u, 0.598 * v) + V(
                        (
                            s * 0.004,
                            -0.012 - 0.013 * sin(9 * v - 4 * u),
                            u * (0.094 if orik else 0.097),
                        )
                    )

                shell(
                    23,
                    27,
                    facing,
                    lambda u, v: shade(ember, 1 + 0.423 * cos(29 * v - 6 * u)),
                    0,
                    s > 0,
                    0.49,
                )

                def apron(u, v):
                    p = panel(u, 0.499 * v)
                    return p + V(
                        (
                            s * (-0.034 + 0.026 * v),
                            -0.035 - 0.009 * cos(7 * v - 5 * u),
                            u
                            * (
                                0.271 - 0.053 * v + 0.071 * s
                                if orik
                                else 0.156 - 0.031 * v
                            ),
                        )
                    )

                shell(29, 24, apron, worn, 1, s > 0, 0.492)
                for v in (0.018, 0.978):
                    trim(lambda u: apron(u, v), 0.003, leather, 23)
                    stitches(lambda u: apron(u, 0.01 + 0.967 * v), 39, 0.00127, brown)
                trim(lambda v: apron(1, v), 0.0041, leather, 26)
                if orik and s > 0:
                    for j in range(4):
                        z = 0.214 + j * 0.179
                        trim(
                            lambda v: apron(z, 0.051 + 0.81 * v) - 0.009 * Y,
                            0.0141,
                            iron,
                            19,
                        )
                        studs(
                            lambda v: apron(z, 0.051 + 0.81 * v) - 0.022 * Y,
                            5,
                            0.0046,
                            brass,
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

    hinge("Bag", V((0.171, -0.106, 1.224)))
    p = V((0.239, -0.059, 1.029))
    if orik:
        # Thin pattern box hung from a double sling.
        p += 0.087 * Y - 0.239 * Z
        for j in (-1, 1):
            line(
                [
                    p + 0.114 * j * Y + 0.121 * Z,
                    p + 0.137 * j * Y + 0.228 * Z,
                    p - 0.023 * X + 0.121 * j * Y + 0.438 * Z,
                    p - 0.118 * X + 0.111 * j * Y + 0.438 * Z,
                ],
                0.013,
                leather,
            )
        satchel(p, 0.063, 0.139, 0.168)
        for s in (-1, 1):
            for j in (-1, 1):
                q = p + 0.127 * s * Y + 0.144 * j * Z
                rod(q - 0.047 * X, q + 0.066 * X, 0.008, iron, 3)
                rod(q + 0.066 * X, q + 0.066 * X - 0.061 * s * Y, 0.0063, brass)
                bead(q + 0.067 * X, 0.0086, brass, 3, 7)
    else:
        # Twin ceramic cooling-salt bottles, valve key and folded linen.
        satchel(p, 0.081, 0.101, 0.139)
        for j in range(2):
            q = V((0.026 + 0.068 * j, -0.238, 1.081))
            loft(
                [
                    row(q + z * Z, w, w)
                    for z, w in [
                        (-0.097, 0.001),
                        (-0.091, 0.033),
                        (0.061, 0.031),
                        (0.076, 0.017),
                        (0.098, 0.018),
                    ]
                ],
                (0.233, 0.19, 0.153),
                1,
                17,
                16,
            )
            rod(q + 0.088 * Z, q + 0.117 * Z, 0.014, calf)
            ring(q + 0.094 * Z, 0.018 * X, 0.018 * Y, 0.004, iron, 15, 5)
            ring(q - 0.027 * Z, 0.034 * X, 0.034 * Y, 0.007, leather, 17, 5)
            rod(q - 0.027 * Z, q + 0.076 * Y, 0.013, leather)
        for i in range(2):
            r = p + 0.026 * i * X + 0.121 * Y - 0.114 * Z
            oval(r, 0.038 * X, 0.063 * Y, 0.207 * Z, shade(linen, 0.53), 0, 18, 14)
        q = p - 0.061 * X - 0.152 * Y + 0.13 * Z
        ring(q, 0.026 * X, 0.028 * Z, 0.0067, brass, 17, 6)
        rod(q, q - 0.211 * Z, 0.007, brass, 3)
        for j in range(3):
            rod(
                q - (0.156 + 0.021 * j) * Z,
                q + 0.022 * X - (0.156 + 0.021 * j) * Z,
                0.006,
                iron,
            )
    hinge("Tags", V((-0.124, -0.14, 1.228)))
    if orik:
        # Spare glove pinned through the cuff.
        q = V((-0.164, -0.199, 1.116))
        oval(q, 0.054 * X, 0.024 * Y, 0.092 * Z, glove)
        for j in range(5):
            p = q + 0.023 * (j - 2) * X - 0.058 * Z
            oval(p - 0.042 * Z, 0.014 * X, 0.019 * Y, 0.084 * Z - 0.016 * X, glove)
        ring(q + 0.063 * Z, 0.047 * X, 0.021 * Y, 0.007, calf, 18, 5)
        medallion(q + 0.073 * Z - 0.022 * Y, -Y, 0.013)
    else:
        q = V((-0.146, -0.201, 1.017))
        satchel(q, 0.103, 0.043, 0.189)
        for j in range(8):
            p = q + 0.024 * (j - 3.5) * X - 0.049 * Y
            rod(p - 0.167 * Z, p + (0.173 + 0.057 * cos(4 * j)) * Z, 0.0081, iron, 3)
            rod(p - 0.044 * Z, p + 0.039 * Z, 0.0094, copper, 3)
        for j in (-1, 1):
            p = q - 0.059 * Y + 0.071 * j * Z
            rod(p - 0.099 * X, p + 0.106 * X, 0.011, leather)
            for i in range(8):
                bead(p + 0.024 * (i - 3.5) * X - 0.012 * Y, 0.0041, brass, 3, 6)
        q = V((0.222, -0.221, 1.134))
        for j in range(2):
            tilt = Q(X, 2.337 * j)
            x = 0.081 * X
            z = tilt @ (0.081 * Z)
            center = q + z

            def tray(u, v):
                def corner(x):
                    return (1 if x >= 0 else -1) * abs(x) ** 0.19

                a = tau * v
                return (
                    center
                    + (x * corner(sin(a)) + z * corner(cos(a))) * sin(u * pi) ** 0.18
                    + tilt @ (0.02 * Y) * corner(cos(u * pi))
                )

            shell(24, 8, tray, ironwork, 3, True)
            if not j:
                for a in (-1, 1):
                    rod(
                        center + 0.061 * a * X,
                        center + 0.061 * a * X + 0.111 * Y,
                        0.009,
                        leather,
                    )
                medallion(center - 0.021 * Y, -Y, 0.016, brass)
                ring(center - 0.021 * Y, 0.038 * X, 0.034 * Z, 0.0036, iron, 19, 5)
            frame = center + tilt @ Y * (0.019 if j else -0.019)
            for i in (-1, 1):
                for k in (-1, 1):
                    bead(frame + x * i + z * k, 0.0066, brass, 3, 6)
            for a in (-1, 1):
                rod(frame + a * z - x, frame + a * z + x, 0.0058, brass, 3)
                rod(frame + a * x - z, frame + a * x + z, 0.0058, brass, 3)
            if j:
                for i in range(9):
                    p = (
                        center
                        + 0.613 * ((i % 3 - 1) * x + (i // 3 - 1) * z)
                        + tilt @ (0.024 * Y)
                    )
                    oval(
                        p,
                        0.02 * X,
                        tilt @ (0.009 * Y),
                        tilt @ (0.021 * Z),
                        vary(copper, 0.64),
                        3,
                        9,
                        6,
                    )
                for a in (-1, 1):
                    rod(
                        frame + x * 0.307 * a - z,
                        frame + x * 0.307 * a + z,
                        0.004,
                        iron,
                        3,
                    )
                    rod(
                        frame + z * 0.307 * a - x,
                        frame + z * 0.307 * a + x,
                        0.004,
                        iron,
                        3,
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
        a = V((s * (0.229 if orik else 0.24), -0.006, 1.678))
        b = V((0.307, 0.019, 1.349)) if s == 1 else V((-0.316, 0.004, 1.352))
        if orik:
            c = V((0.367, -0.133, 1.106)) if s == 1 else V((-0.374, -0.134, 1.073))
        else:
            c = V((0.437, -0.292, 1.299)) if s == 1 else V((-0.382, -0.123, 1.078))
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

        upper = sleeve(a, b, 0.078 if orik else 0.085, grain)
        oval(b, 0.074 * X, 0.068 * Y, 0.071 * Z, grain)
        hinge("Forearm." + h, b, "Sleeve." + h)
        fore = sleeve(b, c, 0.074, grain)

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
        oval(c, 0.042 * X, 0.041 * Y, 0.043 * Z, glove, 0, 15, 9)
        hinge("Hand." + h, c, "Forearm." + h)
        if orik:
            grip = (
                c + V((0.003, -0.049, -0.084))
                if s > 0
                else c + V((-0.011, -0.091, -0.041))
            )
        else:
            grip = (
                c + V((0.014, -0.084, -0.052))
                if s > 0
                else c + V((-0.011, -0.059, -0.082))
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
    k = palms[1] - 0.01 * Y - 0.014 * Z
    if orik:
        hinge("Planisher", h, "Hand.-1")
        rod(h + 0.092 * Z, h - 0.274 * Z, 0.017, calf, 1, 11, 14)
        for i in (0.071, -0.089, -0.206, -0.217):
            ring(h + i * Z, 0.0181 * X, 0.0181 * Y, 0.0043, brass, 17, 5)
        bead(h + 0.092 * Z, 0.017, calf)
        p = h - 0.242 * Z
        axis = V((0.724, 0.689, 0))
        across = axis.cross(Z)

        def ironhead(u, v):
            a = tau * v
            width = spline([0.037, 0.031, 0.036, 0.038, 0.023, 0.013], u)

            def sq(x):
                return (1 if x > 0 else -1) * abs(x) ** 0.511

            return (
                p
                + axis * (0.214 * u - 0.113)
                + width * across * sq(cos(a))
                + (0.036 - 0.013 * u) * Z * sq(sin(a))
            )

        shell(19, 18, ironhead, ironwork, 3, True)
        for t in (0, 0.055, 1):
            trim(lambda u: ironhead(t, u), 0.0031, steel, 23)
            if not t or t == 1:
                shell(
                    19,
                    3,
                    lambda u, v: ironhead(t, v).lerp(p + axis * (0.214 * t - 0.113), u),
                    steel,
                    3,
                )
        origin = p - 0.097 * axis
        hinge("Caliper", k, "Hand.1")
        pivot = k - 0.077 * Z
        rod(k + 0.065 * Z, pivot, 0.0161, iron, 3)
        bead(k + 0.063 * Z, 0.017, brass, 3)
        medallion(pivot - 0.011 * Y, -Y, 0.029)
        for j in (-1, 1):
            if j == 1:
                hinge("Jaw", pivot, "Caliper")

            def jaw(t):
                return pivot + V(
                    (j * (0.016 + 0.059 * sin(pi * t)), j * 0.009, -0.391 * t)
                )

            pipe(jaw, lambda t: 0.014 * (1 - 0.732 * t**1.4), ironwork, 3, 31, 8)
            for t in (0.078, 0.161, 0.249, 0.342, 0.454):
                rod(
                    jaw(t) - 0.0041 * X - 0.011 * Y,
                    jaw(t) + 0.006 * X - 0.011 * Y,
                    0.0017,
                    brass,
                    3,
                    1,
                    4,
                )
        # Hot scales fan from the face of the moving hammer.
        for i in range(7):
            hinge(f"Scale.{i}", origin, None)
            for j in range(16):
                p = origin + V(
                    (rand(-0.138, 0.138), rand(-0.059, 0.081), rand(-0.083, 0.096))
                )
                axis = V((rand(-0.056, 0.056), rand(0.041, 0.212), rand(-0.057, 0.054)))
                line(
                    [p, p + axis * 0.54 + 0.019 * Z, p + axis],
                    rand(0.0028, 0.0071),
                    glow,
                    4,
                    6,
                    4,
                )
                bead(p, rand(0.0047, 0.0096), gilt, 4, 5)
    else:
        hinge("Flask", h, "Hand.-1")
        rod(h - 0.056 * X, h + 0.056 * X, 0.015, leather, 1, 5, 9)
        p = h - 0.291 * Z
        pipe(
            lambda t: h + 0.089 * cos(pi * t) * X - 0.189 * (1 - sin(pi * t)) * Z,
            0.013,
            leather,
            1,
            24,
            9,
        )
        body = loft(
            [
                row(p + z * Z, w, w)
                for z, w in [
                    (-0.201, 0.001),
                    (-0.197, 0.092),
                    (-0.171, 0.1),
                    (0.094, 0.1),
                    (0.141, 0.079),
                    (0.161, 0.032),
                    (0.198, 0.033),
                ]
            ],
            lambda u, v: shade(
                copper,
                0.758 + 0.184 * cos(37 * v - 4 * u) + 0.127 * sin(71 * u - 13 * v),
            ),
            3,
            34,
            23,
            0.002,
        )
        for t in (0.176, 0.316, 0.559, 0.724, 0.929):
            trim(lambda u: body(t, u), 0.0051, iron, 34)
        for i in range(2):
            ring(
                p + (0.181 + 0.017 * i) * Z, 0.032 * X, 0.032 * Y, 0.0046, brass, 17, 5
            )
        rod(p + 0.184 * Z, p + 0.212 * Z, 0.029, iron)
        oval(p + 0.214 * Z, 0.031 * X, 0.031 * Y, 0.008 * Z, iron, 3)
        for j in (-1, 1):
            ring(
                h + 0.089 * j * X - 0.176 * Z,
                0.021 * Y,
                0.021 * Z,
                0.0043,
                brass,
                15,
                5,
            )
            rod(
                h + 0.071 * j * X - 0.186 * Z,
                h + 0.105 * j * X - 0.186 * Z,
                0.011,
                iron,
                3,
            )
        hinge("Basket", k, "Hand.1")
        rod(k - 0.056 * X, k + 0.056 * X, 0.014, iron, 3, 5, 9)
        p = k - 0.362 * Z
        pipe(
            lambda t: k
            + 0.099 * cos(pi * t) * X
            - 0.35 * (1 - sin(pi * t)) ** 1.68 * Z,
            0.0116,
            iron,
            3,
            31,
            9,
        )
        for j in (-1, 1):
            rod(p + 0.085 * j * X, p + 0.122 * j * X, 0.016, brass, 3)
            medallion(p + 0.113 * j * X, j * X, 0.023)

        # A true open mesh with a rolled lip and a shallow copper base.
        def sieve(u, v):
            return (
                p
                + (0.098 + 0.011 * u) * (sin(tau * v) * X - cos(tau * v) * Y)
                - 0.481 * (1 - u) * Z
            )

        for i in range(29):
            pipe(lambda u: sieve(u, i / 29), 0.0058, ironwork, 3, 4, 6)
        for i in range(19):
            pipe(lambda v: sieve(i / 18, v), 0.0067, ironwork, 3, 32, 5)
        for a, b in [(0, 0.077), (0.464, 0.531), (0.937, 1.074)]:
            shell(33, 6, lambda u, v: sieve(a + (b - a) * u, v), ironwork, 3)
            for t in (a, b):
                trim(lambda v: sieve(t, v), 0.0046, brass, 31)
            studs(lambda t: sieve((a + b) * 0.5, t), 12, 0.0054, steel)
        oval(p - 0.477 * Z, 0.102 * X, 0.101 * Y, 0.012 * Z, copper, 3)
        origin = p - 0.241 * Z
        for i in range(9):
            hinge(f"Steam.{i}", origin, None)
            for j in range(4):

                def eddy(t):
                    a = j * pi / 2 + 4.11 * t
                    r = 0.031 + 0.163 * t + 0.011 * sin(12 * t)
                    return origin + V(
                        (cos(a) * r, 0.056 * sin(a * 2) + 0.098 * t, sin(a) * r)
                    )

                line(
                    [eddy(k / 19) for k in range(20)],
                    0.0084,
                    (0.124, 0.191, 0.261),
                    4,
                    19,
                    5,
                )
                for k in range(10):
                    w = rand(0.0041, 0.0247)
                    p = eddy(rand(0.1, 1)) + V(
                        (rand(-0.071, 0.071), rand(-0.061, 0.086), rand(-0.069, 0.091))
                    )
                    oval(
                        p,
                        w * X,
                        w * 0.61 * Y,
                        w * 1.33 * Z,
                        (0.099, 0.143, 0.163),
                        2,
                        6,
                        4,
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
                (0.306, 0.448, 0.52, 1) if not orik else (1, 0.194, 0.028, 1)
            )
            shader.inputs["Emission Strength"].default_value = 1.66 if orik else 0.581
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
        draw = attack * (pulse(8, 18, 23, 34) if orik else pulse(4, 18, 25, 39))
        plant = attack * (pulse(17, 33, 45, 61) if orik else pulse(17, 37, 53, 73))
        strike = attack * (pulse(24, 34, 39, 53) if orik else pulse(19, 38, 45, 63))
        settle = attack * (pulse(46, 56, 59, 71) if orik else pulse(49, 64, 68, 80))
        win = action == "Victory"
        survey = win * pulse(2, 22, 55, 76)
        decree = win * pulse(24, 42, 53, 74)
        recoil = (action == "Hit") * pulse(0, 6, 8, 21)
        fall = beat("Yield", 0.01, 0.713)
        bow = beat("Yield", 0.33, 0.984)
        q = Q(
            Z, 0.073 * walk + 0.137 * draw + (0.134 if orik else -0.166) * strike
        ) @ Q(X, 0.059 * plant + 0.082 * fall)
        sq = Q(
            X,
            0.121 * plant
            + (0.181 if orik else 0.097) * strike
            - 0.108 * draw
            - 0.149 * decree
            + 0.399 * bow
            - 0.229 * recoil
            - 0.024 * idle,
        ) @ Q(
            Z,
            -0.138 * walk
            + (0.312 if orik else -0.213) * strike
            + (-0.217 if orik else 0.235) * draw
            + 0.226 * recoil
            - 0.232 * survey,
        )
        shift = V(
            (
                0.021 * walk - 0.048 * plant,
                -0.219 * plant - 0.113 * strike + 0.097 * recoil - 0.069 * fall,
                -0.041 * walk * walk
                - 0.032 * step
                - 0.115 * plant
                - 0.054 * strike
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
                + (-0.217 if orik else 0.164) * plant
                - 0.112 * strike
                + (0.098 if orik else -0.149) * draw
                + 0.077 * weigh
                + 0.296 * survey
                - 0.453 * decree
                - 0.364 * recoil
                + 0.167 * bow,
            )
            @ Q(
                X,
                0.233 * survey
                + 0.222 * weigh
                - 0.386 * decree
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
                - 0.674 * fall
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
                - (0.28 if orik else 0.39) * fall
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
                        -(0.367 if orik else 0.296) * plant - 0.293 * fall
                        if lead
                        else 0.273 * fall
                    ),
                    0.126 * max(0, s * walk) ** 2
                    + (
                        0.132
                        * attack
                        * (
                            (
                                pulse(17, 23, 25, 33) + pulse(45, 52, 55, 61)
                                if orik
                                else pulse(17, 26, 28, 37) + pulse(53, 62, 64, 73)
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
            if orik and s < 0:
                goal = home + V(
                    (
                        -0.071,
                        -0.099 - 0.177 * walk - 0.027 * idle,
                        0.119 * step + 0.095 * recoil + 0.156 * fall,
                    )
                )
                goal = goal.lerp(V((-0.391, -0.363, 1.286)), weigh)
                goal = goal.lerp(V((-0.47, -0.233, 1.992)), draw)
                goal = goal.lerp(V((-0.056, -1.024, 1.204)), strike)
                goal = goal.lerp(V((-0.423, -0.419, 1.216)), settle)
                goal = goal.lerp(V((-0.366, -0.479, 1.291 + 0.521 * decree)), survey)
                orient = Q(
                    X,
                    -0.214
                    - 0.33 * walk
                    - 1.797 * draw
                    - 0.543 * strike
                    - 0.479 * survey
                    - 0.828 * decree,
                ) @ Q(Y, 0.176 * draw - 0.212 * strike + 0.182 * fall)
            elif orik:
                goal = home + V(
                    (
                        0.048,
                        -0.094 + 0.117 * walk + 0.021 * idle,
                        0.087 * step + 0.042 * idle + 0.116 * recoil + 0.156 * bow,
                    )
                )
                goal = goal.lerp(V((0.179, -0.524, 1.54)), weigh)
                goal = goal.lerp(V((0.103, -0.582, 1.579)), draw)
                goal = goal.lerp(V((0.515, -0.242, 1.291)), strike)
                goal = goal.lerp(V((0.13, -0.514, 1.707 - 0.385 * decree)), survey)
                orient = Q(
                    X,
                    0.358 * walk
                    - 0.752 * draw
                    - 0.412 * weigh
                    + 0.177 * strike
                    - 0.514 * survey,
                ) @ Q(Y, 0.154 * wave - 0.107 * strike - 0.173 * draw + 0.073 * idle)
                key(
                    "Jaw",
                    Q(Y, -0.216 * draw - 0.079 * idle - 0.147 * survey + 0.012 * walk),
                )
            elif s < 0:
                goal = home + V(
                    (
                        -0.064 - 0.041 * idle,
                        -0.037 - 0.142 * walk - 0.039 * idle,
                        0.046 * idle + 0.153 * step + 0.244 * fall + 0.105 * recoil,
                    )
                )
                goal = goal.lerp(V((-0.392, -0.516, 1.458)), draw)
                goal = goal.lerp(V((-0.571, -0.044, 1.336)), strike)
                goal = goal.lerp(V((-0.213, -0.496, 1.499 + 0.168 * decree)), survey)
                orient = Q(
                    X, -0.342 * walk - 0.156 * draw + 0.519 * strike - 0.412 * survey
                ) @ Q(Y, 0.118 * idle + 0.446 * decree + 0.218 * fall)
            else:
                goal = home + V(
                    (
                        0.056 + 0.051 * recoil,
                        -0.069 + 0.081 * walk - 0.031 * idle,
                        0.022 * idle + 0.143 * step + 0.427 * fall + 0.091 * recoil,
                    )
                )
                goal = goal.lerp(V((0.498, -0.427, 1.531)), weigh)
                goal = goal.lerp(V((0.673, -0.172, 1.897)), draw)
                goal = goal.lerp(V((0.16, -0.991, 1.474)), strike)
                goal = goal.lerp(V((0.599, -0.281, 1.297)), settle)
                goal = goal.lerp(V((0.553, -0.356, 1.283 + 0.302 * decree)), survey)
                orient = Q(
                    X,
                    0.213 * walk
                    - 0.046 * idle
                    - 0.158 * draw
                    - 1.074 * strike
                    + 0.329 * settle
                    - 0.276 * survey
                    - 0.227 * fall,
                ) @ Q(Y, -0.139 * walk - 0.249 * draw + 0.118 * strike - 0.129 * decree)
            actual = reach(
                arms[s],
                "Sleeve.",
                "Forearm.",
                "Hand.",
                goal,
                orient,
                0.681 * s * X - Z + 0.441 * Y,
                True,
            )
            if (s < 0) == orik:
                release = actual + orient @ (origin - wrist)
            for j in range(5):
                bend = (
                    0.049 * idle
                    + 0.061 * walk
                    - 0.067 * strike
                    + 0.081 * recoil
                    + 0.094 * bow
                ) * (1 - 0.111 * j)
                key(f"Finger.{h}.{j}", Q(Y, s * bend))
        for i in range(7 if orik else 9):
            if orik:
                prop = "Scale." + str(i)
                u = attack * pulse(34, 42, 51, 63)
                visible = attack * pulse(32, 35, 44, 52 + i)
                target = V(
                    (
                        (i - 3) * 0.141,
                        -2.086 + 0.071 * abs(i - 3),
                        0.821 + 0.109 * sin(2.83 * i),
                    )
                )
                loc = release.lerp(target, u) + Z * (
                    0.337 * sin(pi * u) - 0.387 * attack * pulse(43, 54, 57, 69)
                )
                turn = Q(Y, 0.511 * i + 0.638 * u)
            else:
                prop = "Steam." + str(i)
                u = attack * pulse(32 + i * 0.833, 42 + i, 54 + i, 67 + i)
                visible = attack * pulse(31 + i * 0.833, 35 + i * 0.833, 47 + i, 59 + i)
                target = V(
                    (
                        -0.086 * sin(0.5 * pi * i),
                        -2.327 + 0.081 * (8 - i),
                        0.831 + 0.091 * cos(0.5 * pi * i),
                    )
                )
                loc = release.lerp(target, u) + V(
                    (
                        0.091 * sin(u * tau),
                        0,
                        0.22 * sin(pi * u)
                        + 0.376 * attack * pulse(48 + i, 57 + i, 60 + i, 73 + i),
                    )
                )
                turn = Q(Y, 1.087 * i + 5.164 * u) @ Q(X, -0.412 * sin(pi * u))
            size = 0.0001 + visible * (0.114 + 0.886 * u)
            key(prop, turn, loc - origin)
            b = rig.pose.bones[prop]
            b.scale = (size,) * 3
            b.keyframe_insert("scale", frame=round(f * t))

    bake(rig, durations, pose)
