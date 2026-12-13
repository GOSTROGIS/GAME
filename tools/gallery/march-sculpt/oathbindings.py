"""Hollow Abbey. The vow archivist and the binding advocate."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z


def build(title, original_sha, painting, paint_sha, durations):
    moira = title == "Moira Quiet"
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
    rng = random.Random(88509 if moira else 3884)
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
        # The archivist looks up, the advocate inclines his head.
        if moira:
            xp = 522.3 - 0.324 * abs(x) - 0.006 * z + 3.4 * g(x, z + 89, 46, 32)
            yp = 132.6 - 0.328 * z - 0.003 * abs(x)
        else:
            xp = 519.8 - 0.324 * abs(x) - 0.027 * z + 1.76 * g(x, z + 91, 39, 36)
            yp = 133.4 - 0.317 * z - 0.032 * abs(x)
        i, j = int(xp), int(yp)
        sampled = tuple(
            (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
            + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i))
            * (yp - j)
        )
        # Preserve warm inflections from nose to cheek in cooler light.
        if moira:
            return sampled[0] * 1.289, sampled[1] * 1.014, sampled[2] * 0.921
        return sampled[0] * 1.241, sampled[1] * 0.987, sampled[2] * 0.866

    mm = 0.000467 if moira else 0.00049

    def pt(x, y, z):
        return head + mm * V((x, y, z))

    skin = (0.196, 0.116, 0.067) if moira else (0.186, 0.099, 0.056)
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
    if moira:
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
        f = -22 * g(x - 113, z + 62, 56, 42) + (14 if moira else 18) * g(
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
        f += (7 if moira else 9) * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
        f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
        f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
        f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
            x - 154, z - 11 + 0.211 * (x - 143), 29, 4
        )
        f -= 8 * g(x, z + 243, 69, 18)
        for k in range(3):
            f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
        if moira:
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
            shade(pigment(x, z), 0.413 if moira else 0.428),
            exposed,
        )

    bind("Head")
    first = len(points)
    shell(149, 127, skinpoint, complexion, 0, False, 0.051)
    for s in (-1, 1):

        def aperture(u, v):
            x = 33 + 95 * u
            z = (
                (6 if moira else 11) * u
                - 8
                + sin(pi * u) * (-11 + (32 if moira else 24) * v)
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
            z = (34 if moira else 24) + 16 * sin(j * pi / 18) + 4 * s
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
        x = (138 if moira else 143) * (u - 0.5)
        z = (
            -171
            - (11 if moira else 8) * abs(2 * u - 1) ** 2
            + sin(pi * u)
            * (((18 if moira else 14) if k else -21) * v + 2.46 * cos(5 * pi * u) * v)
        )
        return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))

    for k in (0, 1):

        def tone(u, v):
            x, y, z = (mouth(u, v, k) - head) / mm
            return mix((0.106, 0.036, 0.028), pigment(x, z), 0.211 + 0.323 * v)

        shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
    line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)

    for s in (-1, 1):
        for j in range(4):
            strand(
                [
                    facepos(s * (114 + 8 * i), -6 - 5 * j + i * (3 - 1.29 * j), 1.1)
                    for i in range(6)
                ],
                0.00053,
                shade(skin, 0.47),
                12,
                4,
            )
        for j in range(2):
            line(
                [
                    facepos(s * x, z - j * 9, 1.29)
                    for x, z in [(46, -111), (64, -142), (74, -159), (84, -189)]
                ],
                0.00047,
                shade(skin, 0.397),
                0,
                11,
                4,
            )
        if moira:
            strand(
                [
                    facepos(s * x, z, 1.12)
                    for x, z in [(146, -76), (134, -109), (124, -124), (122, -153)]
                ],
                0.00043,
                shade(skin, 0.446),
                12,
                4,
            )
    for i in range(3):
        strand(
            [
                facepos(
                    j * 9, 76 + 22 * i + 0.0018 * (j * 9) ** 2 + 2.16 * sin(j / 2), 1.34
                )
                for j in range(-11, 12)
            ],
            0.00053,
            shade(flesh, 0.46),
            22,
            4,
        )
    hair = (0.014, 0.011, 0.009) if moira else (0.025, 0.016, 0.012)
    shine = (0.076, 0.064, 0.052) if moira else (0.046, 0.034, 0.029)

    def cap(a, t):
        k = cos(a)
        edge = (
            3
            + 191 * k
            - 38 * k * k
            + 11 * cos(4 * a)
            - 11 * sin(2 * a)
            + 14 * cos(a * 3)
        )
        if moira:
            edge -= 14
        else:
            edge = (
                13
                + 172 * k
                - 17 * k * k
                + 14 * sin(5 * a) ** 2
                + 7 * sin(3 * a)
                - 18 * exp(-sin(a) ** 2 / 0.016)
            )
        edge = max(edge, -229)
        z = 283 + (edge - 283) * min(1.027, t) ** 1.91
        w, y, d = section(z)
        x = w * sin(a)
        depth = (
            y
            - d * k * max(0.0001, abs(k)) ** (-0.214)
            + feature(x, z) * fade(k, 0.183, 0.762)
        )
        return pt(x, depth, z).lerp(head, -(0.063 if moira else 0.039))

    shell(
        64,
        27,
        lambda u, v: cap(tau * v, u),
        lambda u, v: shade(hair, 0.871 + 0.278 * cos(81 * v + 7 * u)),
        0,
        True,
    )
    if moira:
        knot = pt(13, 248, -101)
        oval(knot, 0.074 * X, 0.061 * Y, 0.069 * Z, hair, 0, 21, 14)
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
            strand(
                [p.lerp(knot, -0.093) for p in ps], 0.00132, vary(shine, 0.66), 14, 4
            )
        for s in (-1, 1):
            for i in range(87):
                a = (i + 0.017) * pi / 87
                ps = []
                for j in range(21):
                    t = j / 20
                    b = (
                        a
                        + (0.934 * pi - a) * t
                        + 0.106 * sin(11 * t + 6 * a) * sin(pi * t)
                    )
                    u = (
                        1.008
                        - 0.457 * sin(pi * t**0.793)
                        - 0.139 * t
                        + 0.037 * sin(11 * t + a * 17)
                    )
                    p = cap(s * b, u + rand(-0.019, 0.013)).lerp(
                        head, -rand(0.023, 0.064) - 0.043 * sin(pi * t)
                    )
                    ps.append(p.lerp(knot, max(0, 5 * t - 4) ** 2))
                strand(ps, rand(0.0031, 0.0084), vary(hair), 18, 5)
                strand(
                    [p.lerp(head, -0.047) for p in ps],
                    rand(0.00081, 0.00129),
                    vary(shine, 0.691),
                    19,
                    4,
                )
            for i in range(36):
                f = i / 35
                ps = []
                for j in range(16):
                    t = j / 15
                    a = -0.819 + f * 2.027 + 1.841 * t
                    u = s * (
                        0.013
                        + 0.991 * sin(pi * t * 0.837)
                        + 0.083 * sin(21 * t + f * 8) * sin(pi * t)
                    )
                    ps.append(
                        pt(
                            219 * sin(u),
                            21 + 272 * sin(a) * cos(u),
                            306 * cos(a) * cos(u),
                        ).lerp(head, -rand(0.003, 0.033))
                    )
                strand(ps, rand(0.0029, 0.0058), vary(hair), 17, 5)
                strand(
                    [p.lerp(head, -0.041) for p in ps],
                    0.00113,
                    vary(shine, 0.596),
                    17,
                    4,
                )
            for i in range(9):
                strand(
                    [
                        pt(
                            s * (177 + 21 * sin(13 * t + i) + 31 * t),
                            -121 + 52 * t + 6 * i,
                            93 - 317 * t + 27 * sin(t * 11),
                        )
                        for t in [j / 18 for j in range(19)]
                    ],
                    rand(0.00081, 0.00156),
                    vary(shine, 0.743),
                    23,
                    4,
                )
    else:
        for j in range(1742):
            a = rand(-pi, pi)
            u = rand(0.011, 1.014) ** 0.597
            ps = [
                cap(a + 0.214 * t + 0.041 * sin(7 * t + j), u * (1 - 0.09 * t)).lerp(
                    head, -0.021 * sin(t * pi)
                )
                for t in [i / 7 for i in range(8)]
            ]
            strand(
                ps, rand(0.0011, 0.0027), vary(shine if j % 3 else hair, 0.876), 7, 4
            )
        for i in range(117):
            z = rand(-269, -117)
            x = rand(-0.846, 0.846) * section(z)[0]
            if abs(x) < 73 and (-206 < z < -141 or z > -118):
                continue
            rod(
                facepos(x, z, 1.1),
                facepos(x + rand(-2, 2), z - 4, 1.7),
                rand(0.00024, 0.00049),
                vary((0.103, 0.071, 0.067)),
                0,
                1,
                4,
            )
    turn = (
        Q(Z, 0.227) @ Q(Y, 0.018 if moira else 0.081) @ Q(X, -0.104 if moira else 0.049)
    )
    for j in range(first, len(points)):
        points[j] = head + turn @ (points[j] - head)

    # Slit undercoats and an asymmetric hem. The two front falls and two back pleats
    # are cut free at the waist so that each knee can clear its own panel.
    calf = (0.066, 0.034, 0.017)
    coat = (0.021, 0.016, 0.013) if moira else (0.014, 0.014, 0.012)
    leather = (0.036, 0.024, 0.016)

    def oily(u, v):
        return shade(
            leather,
            0.978
            + 0.231 * sin(52 * u - 12 * v)
            + 0.247 * cos(53 * v + 11 * u)
            + 0.149 * sin(75 * u - 62 * v),
        )

    length_skirt = 0.979 if moira else 0.988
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
            (0, 0, 1.659, 0.212 if moira else 0.239, 0.154),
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
            (0.016, 0.012, 0.01) if moira else (0.023, 0.012, 0.009),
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
            path = [
                V((s * x, y, z))
                for x, y, z in [
                    (0.111, 0.097, 1.807),
                    (0.117, 0.019, 1.841),
                    (0.101, -0.114, 1.789),
                    (0.041, -0.174, 1.721),
                    (-0.018 if moira else 0.026, -0.179, 1.648),
                ]
            ]
            return spline(path, u) + V((s * 0.056, -0.021, 0.053)) * (v - 0.5)

        shell(8, 27, lapel, (0.119, 0.103, 0.084) if moira else grain, 0, s > 0, 0.342)
        for j in (0, 1):
            trim(
                lambda u: lapel(u, j),
                0.0036,
                leather if moira else (0.061, 0.018, 0.011),
                24,
            )
        stitches(lambda u: lapel(u, 0.881), 26, 0.00131, brown)

    def box(p, x, y, z, c, surf=3):
        def slab(u, v):
            def edge(a):
                return (1 if a > 0 else -1) * abs(a) ** 0.177

            d = sin(pi * u) ** 0.18
            return (
                p
                + (edge(sin(tau * v)) * x - edge(cos(tau * v)) * y) * d
                - z * edge(cos(pi * u))
            )

        shell(16, 8, slab, c, surf, x.cross(y).dot(z) < 0, 0.271)

    def block_tag(p, w, h, c):
        box(p, w * X, 0.0043 * Y, h * Z, c, 3)
        for j in (-1, 1):
            bead(p + j * (h - 0.008) * Z - 0.004 * Y, 0.0036, iron, 3, 5)

    glove = skin if moira else (0.016, 0.011, 0.009)
    iron = (0.064, 0.056, 0.047)
    vellum = (0.246, 0.184, 0.116)
    ivory = (0.311, 0.261, 0.191)
    thread = (0.112, 0.019, 0.013)

    def stamped(u, v):
        return shade(
            (0.249, 0.211, 0.167),
            0.842 + 0.126 * sin(54 * v + 11 * u) + 0.094 * cos(58 * u - v),
        )

    def robe(u, v):
        return shade(
            (0.027, 0.024, 0.021) if moira else (0.018, 0.013, 0.011),
            0.847
            + 0.164 * cos(17 * v + u * 4)
            + 0.153 * sin(94 * v + u * 9)
            + 0.107 * cos(77 * u - v),
        )

    def stand(u, v):
        a = (0.138 if moira else 0.236) + v * (tau - (0.276 if moira else 0.472))
        r = 0.111 + 0.014 * u + 0.005 * sin(5 * a + 2 * u)
        return V(
            (
                r * sin(a),
                -0.036 - r * cos(a),
                1.703
                + (0.112 if moira else 0.139) * u
                - (0.018 if moira else 0.032) * cos(a),
            )
        )

    shell(43, 17, stand, robe, 0, False, 0.362)
    for j in (0, 1):
        trim(lambda u: stand(u, j), 0.0036, leather if moira else brass, 21)
        stitches(
            lambda u: stand(u, 0.017 + 0.966 * j),
            13,
            0.00131,
            brown if moira else thread,
        )
    trim(lambda t: stand(1, t), 0.0043, leather if moira else thread, 44)
    for s in (-1, 1):
        hinge("Cape." + str(s), V((s * 0.143, 0.011, 1.708)), "Spine")
        if moira:

            def cap(u, v):
                a = pi * v
                return V(
                    (
                        s
                        * (
                            0.094
                            + 0.019 * u
                            + (0.053 + 0.177 * sin(pi * u * 0.481)) * sin(a)
                        ),
                        0.014 - (0.134 + 0.092 * u) * cos(a),
                        1.776
                        - 0.209 * u
                        + 0.041 * sin(a)
                        - 0.019 * cos(a)
                        + 0.008 * sin(12 * a) * u,
                    )
                )

            shell(36, 19, cap, robe, 0, s > 0, 0.414)
            for j in (0.827, 0.914, 1):
                trim(lambda v: cap(j, v), 0.0047, leather, 36)
            stitches(lambda v: cap(0.957, v), 47, 0.0013, linen)
            trim(lambda t: cap(t, 0), 0.0052, leather, 20)

            def strap(u, v):
                path = [
                    V((s * x, y, z))
                    for x, y, z in [
                        (-0.169, 0.091, 1.193),
                        (-0.019, 0.193, 1.43),
                        (0.127, 0.18, 1.671),
                        (0.159, 0.039, 1.814),
                        (0.141, -0.108, 1.744),
                        (0.113, -0.197, 1.603),
                        (0.132, -0.178, 1.384),
                        (0.151, -0.144, 1.216),
                    ]
                ]
                return spline(path, u) + V((0.044, -0.012, 0.006)) * (v - 0.5)

            shell(6, 41, strap, hide, 1, True, 0.34)
            for j in (0, 1):
                trim(lambda t: strap(t, j), 0.0039, leather, 39)
                stitches(lambda t: strap(t, 0.057 + 0.883 * j), 57, 0.00134, brown)
            ring(
                strap(0.654, 0.5) - 0.007 * Y,
                0.029 * X + 0.021 * Z,
                0.029 * X - 0.021 * Z,
                0.0041,
                brass,
                4,
                6,
            )
        else:

            def stole(u, v):
                a = pi * v
                x = 0.081 + 0.046 * u + (0.067 + 0.148 * u) * max(0, sin(a)) ** 0.734
                y = -0.031 - (0.064 + 0.137 * sin(u * pi * 0.627)) * cos(a)
                z = 1.814 - (0.294 - 0.187 * max(0, sin(a)) ** 1.87) * u - 0.012 * v
                return V((s * x, y, z))

            shell(41, 21, stole, robe, 0, s > 0, 0.374)
            for j in (0.253, 0.547, 0.763, 1):
                trim(lambda v: stole(j, v), 0.0032, thread if j == 1 else leather, 36)
            for j in (0, 1):
                trim(lambda t: stole(t, j), 0.0041, thread, 19)
                stitches(lambda t: stole(t, 0.063 + j * 0.858), 24, 0.00124, brown)
    bind("Spine")
    if moira:
        for j in (0, 1):
            p = V((0, -0.216, 1.617 - 0.137 * j))
            rod(p - 0.128 * X, p + 0.128 * X, 0.0087, calf)
            for i in range(5):
                q = p + 0.056 * (i - 2) * X
                ring(q - 0.007 * Z, 0.009 * Y, 0.014 * Z, 0.0034, brass, 12, 4)
                tag = q - 0.053 * Z - 0.007 * Y
                block_tag(tag, 0.021, 0.036, stamped)
    else:
        for j in range(3):
            q = V((0, -0.178, 1.798 - 0.027 * j))
            rod(q - 0.052 * X, q + 0.052 * X, 0.0041, brass, 3)
            for s in (-1, 1):
                bead(q + 0.048 * s * X, 0.0072, brass, 3, 7)
        for s in (-1, 1):
            for j in range(2):
                p = V((s * (0.097 + 0.06 * j), -0.233 + 0.009 * j, 1.571 + 0.026 * j))
                rod(p, p + 0.066 * Y + 0.028 * Z, 0.0053, leather)
                for i in range(3):
                    q = p - i * 0.151 * Z + 0.011 * i * Y
                    ring(q, 0.011 * X, 0.017 * Z, 0.0034, brass, 12, 5)
                    block_tag(q - 0.076 * Z, 0.021, 0.062, stamped)
                    rod(
                        q - 0.042 * Z - 0.005 * Y,
                        q - 0.111 * Z - 0.005 * Y,
                        0.00171,
                        brown,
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
                    else (0.019 + 1.561 * v if moira else 0.17 + 1.414 * v)
                )
                r = (0.01 + 0.021 * u) * (
                    0.429 * sin(14 * a + u * 4) + 0.251 * cos(27 * a - 3 * u)
                )
                return V(
                    (
                        (0.186 + (0.161 if moira else 0.186) * u + r) * sin(a),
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

                def paneltop(u, v):
                    p = panel(u, 0.633 * v)
                    return p + V(
                        (
                            -0.022 * s + 0.013 * v,
                            -0.023 - 0.013 * sin(9 * v + u * 4),
                            0.086 * u if moira else 0.031 * u,
                        )
                    )

                shell(26, 31, paneltop, robe, 0, s > 0, 0.442)
                for j in (0, 1):
                    trim(
                        lambda t: paneltop(t, j),
                        0.0047,
                        leather if moira else thread,
                        26,
                    )
                    stitches(
                        lambda u: paneltop(u, 0.021 + 0.961 * j), 41, 0.00141, brown
                    )
                trim(lambda t: paneltop(1, t), 0.0047, leather, 24)
                if not moira:
                    for j in (0.21, 0.43, 0.67):
                        trim(lambda u: paneltop(u, j), 0.0032, leather, 27)
            for j in range(2):
                trim(
                    lambda u: panel(u, 0.291 + 0.398 * j),
                    0.00294,
                    leather if moira else thread,
                    29,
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

    hinge("Bag", V((-0.171, -0.131, 1.224)))
    if moira:
        q = V((-0.257, -0.093, 1.037))
        satchel(q, 0.076, 0.141, 0.146)
        for j in (-1, 1):
            p = q - 0.071 * X + 0.069 * j * Y
            rod(p - 0.111 * Z, p + 0.121 * Z, 0.0117, calf)
            ring(p, 0.031 * Y + 0.021 * Z, 0.031 * Y - 0.021 * Z, 0.0043, brass, 4, 5)
            for i in range(4):
                bead(p - 0.011 * X - (0.034 + 0.021 * i) * Z, 0.0047, brass, 3, 6)
        for j in range(2):
            p = V((-0.096 - 0.067 * j, -0.218, 0.99))
            x = V((0.916, 0, 0.402))
            z = x.cross(Y)
            rod(p - 0.143 * z, p + 0.176 * z, 0.032, vary(vellum))
            for k in (-1, 1):
                ring(p + 0.089 * k * z, 0.032 * x, 0.032 * Y, 0.0057, leather, 16, 5)
            rod(p + 0.169 * z, p + 0.122 * z + 0.096 * Y, 0.0097, calf)
            medallion(p - 0.031 * Y, -Y, 0.0126, brass)
    else:
        for s in (-1, 1):
            q = V((0.151 * s, -0.126, 1.171))
            for j in range(4):
                p = q - 0.091 * j * Z - 0.016 * j * Y
                rod(p, p - 0.104 * Z, 0.0031, iron, 3)
                medallion(p, -Y, 0.0088, iron)
    hinge("Tags", V((0.077, -0.161, 1.226)))
    if moira:
        for i in range(4):
            p = V((0.081 + 0.047 * i, -0.229 + 0.016 * i, 1.11 + 0.063 * cos(i)))
            v = V((0.194, 0, 0.981))
            x = Y.cross(v)
            h = 0.146 + 0.036 * sin(i * 3.471)
            rod(p - h * v, p + h * v, 0.027, vary(vellum))
            for j in (-1, 1):
                ring(p + h * 0.617 * j * v, 0.028 * x, 0.028 * Y, 0.0047, calf, 16, 4)

                def coil(u):
                    a = tau * u * 2.5
                    return p + j * h * v + 0.027 * u * (x * cos(a) + Y * sin(a))

                trim(coil, 0.0044, vellum, 36)
            medallion(p - 0.029 * Y, -Y, 0.0154, brass)
        q = V((-0.017, -0.192, 1.203))
        for j in range(4):
            p = q - 0.154 * j * Z - 0.032 * j * Y
            ring(p - 0.023 * Z, 0.016 * X, 0.021 * Z, 0.0037, brass, 14, 4)
            rod(p - 0.039 * Z, p - 0.119 * Z - 0.031 * Y, 0.0038, brass, 3)
            block_tag(p - 0.127 * Z - 0.028 * Y, 0.019, 0.037, stamped)
    else:
        ring(V((0.126, -0.144, 1.211)), 0.029 * X, 0.034 * Z, 0.0054, brass, 17)
        q = V((0.157, -0.181, 1.122))
        for j in (-1, 1):
            box(q + 0.023 * j * X, 0.016 * X, 0.016 * Y, 0.076 * Z, iron, 3)
            ring(q + 0.023 * j * X + 0.079 * Z, 0.013 * X, 0.011 * Z, 0.0031, brass, 12)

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
        a = V((s * (0.229 if moira else 0.24), -0.006, 1.678))
        b = V((0.307, 0.019, 1.349)) if s == 1 else V((-0.316, 0.004, 1.352))
        if moira:
            c = V((0.358, -0.116, 1.087)) if s == 1 else V((-0.189, -0.271, 1.318))
        else:
            c = V((0.423, -0.237, 1.343)) if s == 1 else V((-0.37, -0.164, 1.119))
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

        upper = sleeve(a, b, 0.078 if moira else 0.085, grain)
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
        if moira:
            grip = (
                c + V((0.003, -0.056, -0.084))
                if s > 0
                else c + V((0.061, -0.074, 0.011))
            )
        else:
            grip = (
                c + V((0.014, -0.088, -0.044))
                if s > 0
                else c + V((-0.011, -0.053, -0.087))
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

    h = palms[-1] - 0.014 * Y - 0.014 * Z
    k = palms[1] - 0.014 * Y - 0.014 * Z
    if moira:
        hinge("Ledger", h, "Hand.-1")
        # Closed against the heart. The front board opens on the stitched spine.
        x = V((0.928, -0.164, -0.332)).normalized()
        y = Z.cross(x).normalized()
        z = x.cross(y).normalized()
        p = h - 0.104 * x + 0.039 * z + 0.032 * y
        box(p, 0.091 * x, 0.026 * y, 0.156 * z, vellum, 0)
        box(p + 0.031 * y, 0.098 * x, 0.0067 * y, 0.161 * z, hide, 1)
        spine_edge = p - 0.097 * x
        rod(spine_edge - 0.163 * z, spine_edge + 0.163 * z, 0.021, leather)
        for j in (-0.126, -0.108, 0.108, 0.126):
            ring(spine_edge + j * z, 0.023 * x, 0.023 * y, 0.0036, brass, 14, 5)
        for j in range(7):
            q = p + 0.094 * x + 0.0071 * (j - 3) * y
            rod(q - 0.153 * z, q + 0.153 * z, 0.0017, linen)
        hinge("Cover", spine_edge - 0.031 * y, "Ledger")
        q = p - 0.034 * y
        box(q, 0.097 * x, 0.0069 * y, 0.164 * z, leather, 1)
        for s in (-1, 1):
            rod(
                q - 0.012 * y + s * 0.086 * x - 0.15 * z,
                q - 0.012 * y + s * 0.086 * x + 0.15 * z,
                0.0033,
                brown,
            )
            rod(
                q - 0.012 * y + s * 0.15 * z - 0.086 * x,
                q - 0.012 * y + s * 0.15 * z + 0.086 * x,
                0.0033,
                brown,
            )
        medallion(q - 0.01 * y, -y, 0.021, brass)
        hinge("Dividers", k, "Hand.1")
        ring(k, 0.019 * X, 0.034 * Z, 0.0076, brass, 17, 6)
        q = k - 0.041 * Z
        medallion(q - 0.009 * Y, -Y, 0.0162, brass)
        for s in (-1, 1):
            if s > 0:
                hinge("Index", q, "Dividers")
            d = V((s * 0.048, s * 0.009, -0.293))
            pipe(
                lambda t: q + t * d, lambda u: 0.0111 * (1 - 0.886 * u), brass, 3, 13, 8
            )
            rod(q + d * 0.183, q + d * 0.261, 0.011, iron, 3)
            ring(q + d * 0.294, 0.0096 * X, 0.0096 * Y, 0.0026, brass, 13, 4)
        board_axis = z
        origin = k - 0.326 * Z
        for i in range(7):
            hinge(f"Seal.{i}", origin, None)
            for j in range(3):
                p = origin + V((0.047 * sin(i + j), 0.046 * j, 0.074 * (j - 1)))
                block_tag(p, 0.036, 0.051, stamped)
                ring(p - 0.011 * Y, 0.026 * X, 0.043 * Z, 0.0029, gold, 12, 4)
                medallion(p - 0.012 * Y, -Y, 0.013, brass)
                line(
                    [
                        p + 0.044 * Z,
                        p + 0.083 * Z + 0.091 * Y,
                        p + 0.036 * Z + 0.177 * Y,
                        p + 0.113 * Z + 0.296 * Y,
                    ],
                    0.0062,
                    gold,
                    4,
                    13,
                    5,
                )
    else:
        hinge("Case", h, "Hand.-1")
        p = h - 0.214 * Z
        pipe(
            lambda t: h + 0.061 * X * cos(pi * t) - 0.059 * (1 - sin(pi * t)) * Z,
            0.0138,
            calf,
            1,
            24,
            9,
        )
        box(p, 0.116 * X, 0.079 * Y, 0.163 * Z, hide, 1)
        for j in (-1, 1):
            for s in (-1, 1):
                q = p + j * 0.115 * X + s * 0.077 * Y
                rod(q - 0.156 * Z, q + 0.156 * Z, 0.0073, iron, 3)
                for i in (-1, 1):
                    bead(q + 0.154 * i * Z, 0.0093, brass, 3, 7)
            ring(
                p + j * 0.124 * Z,
                0.117 * X + 0.081 * Y,
                0.117 * X - 0.081 * Y,
                0.0077,
                leather,
                4,
                5,
            )
        hinge("Lid", p - 0.081 * Y - 0.147 * Z, "Case")
        q = p - 0.087 * Y
        box(q, 0.116 * X, 0.011 * Y, 0.157 * Z, (0.063, 0.019, 0.012), 1)
        for j in (-1, 1):
            rod(
                q + 0.091 * j * X - 0.014 * Y - 0.153 * Z,
                q + 0.091 * j * X - 0.014 * Y + 0.153 * Z,
                0.008,
                leather,
            )
            rod(
                q - 0.11 * X - 0.014 * Y + 0.132 * j * Z,
                q + 0.11 * X - 0.014 * Y + 0.132 * j * Z,
                0.0088,
                leather,
            )
        for j in (-1, 1):
            box(q - 0.016 * Y + 0.085 * j * X, 0.0079 * X, 0.0054 * Y, 0.151 * Z, iron)
            for i in range(7):
                bead(
                    q - 0.022 * Y + 0.085 * j * X + 0.047 * (i - 3) * Z,
                    0.0047,
                    brass,
                    3,
                    6,
                )
        medallion(q - 0.023 * Y + 0.123 * Z, -Y, 0.021, brass)
        hinge("Bracket", k, "Hand.1")
        shoe = V((k.x, k.y, 0.027))
        rod(shoe, k + 0.413 * Z, 0.012, iron, 3, 16, 12)
        oval(shoe, 0.026 * X, 0.026 * Y, 0.019 * Z, brass, 3)
        for j in (-0.163, -0.142, 0.112, 0.129, 0.323, 0.402):
            ring(k + j * Z, 0.014 * X, 0.014 * Y, 0.0046, brass, 16, 5)
        top = k + 0.42 * Z
        medallion(top - 0.017 * Y, -Y, 0.018, brass)
        for s in (-1, 1):
            q = top + 0.097 * s * X
            box(q - 0.045 * s * X, 0.05 * X, 0.011 * Y, 0.009 * Z, stamped)
            box(q + 0.105 * Z, 0.011 * X, 0.011 * Y, 0.114 * Z, stamped)
            box(q + 0.211 * Z - 0.027 * s * X, 0.038 * X, 0.009 * Y, 0.008 * Z, stamped)
        origin = V((0, 0, 0.073))
        for i in range(7):
            hinge(f"Law.{i}", origin, None)
            for s in (-1, 1):
                q = origin + s * 0.204 * X
                box(q + 0.316 * Z, 0.019 * X, 0.019 * Y, 0.341 * Z, iron)
                rod(q - 0.019 * Y, q - 0.019 * Y + 0.641 * Z, 0.0051, glow, 4, 4, 5)
                for j in (0, 0.632):
                    p = q + j * Z
                    box(p - 0.056 * s * X, 0.071 * X, 0.017 * Y, 0.017 * Z, stamped)
                    rod(
                        p - 0.017 * Y,
                        p - 0.017 * Y - 0.116 * s * X,
                        0.0061,
                        glow,
                        4,
                        4,
                        5,
                    )
                for j in range(12):
                    p = q + rand(0.018, 0.641) * Z - 0.026 * Y
                    line(
                        [
                            p,
                            p + 0.071 * Y - 0.037 * s * X,
                            p + 0.145 * Y - 0.114 * s * X,
                        ],
                        0.0042,
                        glow,
                        4,
                        5,
                        5,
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
                (0.542, 0.143, 0.086, 1) if not moira else (0.418, 0.308, 0.153, 1)
            )
            shader.inputs["Emission Strength"].default_value = 1.942 if moira else 1.196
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
        draw = attack * (pulse(8, 21, 27, 42) if moira else pulse(7, 17, 22, 32))
        plant = attack * (pulse(19, 36, 51, 71) if moira else pulse(15, 33, 49, 66))
        strike = attack * (pulse(25, 37, 48, 61) if moira else pulse(21, 34, 41, 55))
        settle = attack * (pulse(47, 57, 62, 74) if moira else pulse(42, 53, 57, 68))
        win = action == "Victory"
        survey = win * pulse(2, 22, 55, 76)
        decree = win * pulse(24, 42, 53, 74)
        recoil = (action == "Hit") * pulse(0, 6, 8, 21)
        fall = beat("Yield", 0.01, 0.713)
        bow = beat("Yield", 0.33, 0.984)
        q = Q(
            Z, 0.061 * walk + 0.137 * draw + (-0.156 if moira else 0.097) * strike
        ) @ Q(X, 0.059 * plant + 0.082 * fall)
        sq = Q(
            X,
            0.086 * plant
            + (0.129 if moira else 0.046) * strike
            - 0.108 * draw
            - 0.149 * decree
            + 0.399 * bow
            - 0.229 * recoil
            - 0.024 * idle,
        ) @ Q(
            Z,
            -0.138 * walk
            + (-0.229 if moira else 0.174) * strike
            + (0.296 if moira else -0.181) * draw
            + 0.226 * recoil
            - 0.232 * survey,
        )
        shift = V(
            (
                0.021 * walk - 0.048 * plant,
                -(0.139 if moira else 0.217) * plant
                - 0.091 * strike
                + 0.097 * recoil
                - 0.069 * fall,
                -0.041 * walk * walk
                - 0.032 * step
                - (0.063 if moira else 0.086) * plant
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
                + (-0.217 if moira else 0.164) * plant
                - 0.112 * strike
                + (0.098 if moira else -0.149) * draw
                + 0.077 * weigh
                + 0.296 * survey
                - 0.453 * decree
                - 0.364 * recoil
                + 0.167 * bow,
            )
            @ Q(
                X,
                0.231 * survey
                + 0.222 * weigh
                - 0.29 * decree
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
                - 0.499 * fall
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
                - (0.546 if moira else 0.191) * fall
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
                        -(0.27 if moira else 0.297) * plant - 0.293 * fall
                        if lead
                        else 0.273 * fall
                    ),
                    0.126 * max(0, s * walk) ** 2
                    + (
                        0.132
                        * attack
                        * (
                            (
                                pulse(19, 28, 31, 36) + pulse(51, 59, 62, 71)
                                if moira
                                else pulse(15, 21, 26, 33) + pulse(49, 55, 58, 66)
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
            if moira and s < 0:
                goal = home + V(
                    (
                        -0.027,
                        -0.083 - 0.031 * walk - 0.035 * idle,
                        0.036 * idle + 0.041 * step + 0.118 * recoil + 0.093 * bow,
                    )
                )
                goal = goal.lerp(V((-0.216, -0.481, 1.366)), weigh)
                goal = goal.lerp(V((-0.208, -0.524, 1.539)), draw)
                goal = goal.lerp(V((-0.382, -0.532, 1.273)), strike)
                goal = goal.lerp(V((-0.156, -0.539, 1.418 + 0.188 * decree)), survey)
                orient = Q(
                    X, -0.134 * walk + 0.427 * draw + 0.094 * strike + 0.316 * survey
                ) @ Q(Y, 0.086 * idle + 0.103 * draw - 0.239 * strike)
                key(
                    "Cover",
                    Q(
                        board_axis,
                        -1.05 * draw - 0.684 * strike - 0.981 * survey - 0.29 * recoil,
                    ),
                )
            elif moira:
                goal = home + V(
                    (
                        0.04,
                        -0.093 + 0.181 * walk - 0.017 * idle,
                        0.037 * idle + 0.147 * step + 0.163 * fall + 0.094 * recoil,
                    )
                )
                goal = goal.lerp(V((0.349, -0.384, 1.242)), weigh)
                goal = goal.lerp(V((0.136, -0.544, 1.611)), draw)
                goal = goal.lerp(V((0.16, -0.961, 1.534)), strike)
                goal = goal.lerp(V((0.468, -0.332, 1.216)), settle)
                goal = goal.lerp(V((0.129, -0.526, 1.417 + 0.261 * decree)), survey)
                orient = Q(
                    X,
                    0.318 * walk
                    - 1.597 * draw
                    - 1.275 * strike
                    - 0.473 * survey
                    - 0.166 * fall,
                ) @ Q(Y, -0.211 * walk + 0.632 * draw - 0.129 * strike + 0.531 * decree)
                key(
                    "Index",
                    Q(
                        Y,
                        -0.241 * draw - 0.328 * strike - 0.271 * survey - 0.037 * idle,
                    ),
                )
            elif s < 0:
                goal = home + V(
                    (
                        -0.091 - 0.041 * idle,
                        -0.077 - 0.143 * walk - 0.033 * idle,
                        0.036 * idle + 0.147 * step + 0.266 * fall + 0.119 * recoil,
                    )
                )
                goal = goal.lerp(V((-0.382, -0.497, 1.427)), draw)
                goal = goal.lerp(V((-0.297, -0.81, 1.438)), strike)
                goal = goal.lerp(V((-0.267, -0.514, 1.428 + 0.124 * decree)), survey)
                orient = Q(
                    X, -0.299 * walk + 0.169 * draw - 0.156 * strike - 0.114 * survey
                ) @ Q(Y, 0.063 * idle + 0.074 * decree + 0.251 * fall)
                key("Lid", Q(X, 1.221 * draw + 0.727 * survey + 0.293 * recoil))
            else:
                orient = Q(
                    X,
                    0.117 * walk
                    + 0.046 * idle
                    + 0.182 * draw
                    - 0.173 * strike
                    - 0.239 * bow
                    - 0.187 * survey
                    - 0.071 * recoil,
                ) @ Q(Y, -0.106 * draw - 0.093 * recoil + 0.046 * wave + 0.033 * idle)
                goal = (
                    shoe
                    + orient @ (wrist - shoe)
                    + V(
                        (
                            0.019 * walk,
                            0.089 * walk - 0.027 * idle - 0.254 * plant,
                            0.134 * max(0, walk)
                            + 0.061 * recoil
                            + 0.151 * decree
                            + 0.217
                            * attack
                            * (pulse(15, 21, 26, 33) + pulse(49, 55, 58, 66)),
                        )
                    )
                )
            actual = reach(
                arms[s],
                "Sleeve.",
                "Forearm.",
                "Hand.",
                goal,
                orient,
                0.671 * s * X - Z + 0.454 * Y,
                True,
            )
            if moira and s > 0:
                release = actual + orient @ (origin - wrist)
            for j in range(5):
                bend = (
                    0.04 * idle
                    + 0.051 * walk
                    - 0.046 * strike
                    + 0.086 * recoil
                    + 0.071 * bow
                ) * (1 - 0.113 * j)
                key(f"Finger.{h}.{j}", Q(Y, s * bend))
        for i in range(7):
            if moira:
                prop = f"Seal.{i}"
                hit = 38 + i * 2
                u = attack * pulse(31 + i * 1.513, hit, hit + 4, hit + 19)
                visible = attack * pulse(
                    29 + i * 1.513, 33 + i * 1.513, hit + 3, hit + 12
                )
                target = V(
                    (
                        0.143 * sin(i * 0.5 * pi),
                        -2.161 + 0.092 * (6 - i),
                        1.073 + 0.126 * cos(0.5 * pi * i),
                    )
                )
                loc = release.lerp(target, u) + V(
                    (0.148 * sin(pi * u), 0, 0.126 * sin(tau * u))
                )
                turn = Q(Y, 0.698 * i + 4.112 * u) @ Q(X, -0.452 * sin(pi * u))
                size = 0.0001 + visible * (0.151 + 0.849 * u)
            else:
                prop = f"Law.{i}"
                hit = 36 + i * 2
                visible = attack * pulse(hit - 4, hit, hit + 3, hit + 12)
                loc = V((0.097 * sin(0.5 * pi * i), -0.849 - 0.25 * i, 0.073))
                turn = Q(Z, 0.117 * sin(0.5 * pi * i) + 0.696 * (1 - visible))
                size = 0.0001 + visible
            key(prop, turn, loc - origin)
            b = rig.pose.bones[prop]
            b.scale = (size,) * 3
            b.keyframe_insert("scale", frame=round(f * t))

    bake(rig, durations, pose)
