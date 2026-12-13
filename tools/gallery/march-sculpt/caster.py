"""Lampbearers of Hearthmere and Dunmire. Shared body rig and separate fitted costumes."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z


def build(title, original_sha, painting, paint_sha, durations):
    keeper = title == "Neris Thorn"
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
    rng = random.Random(1413 if keeper else 1737)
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
        if keeper:
            xp = 565 - 0.338 * abs(x) - 0.028 * z
            yp = 195 - 0.252 * z + 0.025 * abs(x)
        else:
            xp = 542 - 0.352 * abs(x) - 0.016 * z
            yp = 156 - 0.303 * z + 0.017 * abs(x)
        i, j = int(xp), int(yp)
        return tuple(
            (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
            + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i))
            * (yp - j)
        )

    mm = 0.000476 if keeper else 0.000465

    def pt(x, y, z):
        return head + mm * V((x, y, z))

    skin = (0.202, 0.099, 0.049) if keeper else (0.259, 0.157, 0.123)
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
        f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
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
        if keeper:
            f += (
                8 * g(x, z + 91, 41, 95)
                - 11 * g(x - 119, z + 47, 61, 49)
                - 4 * g(x, z + 173, 62, 24)
            )
        else:
            f -= 16 * g(x, z + 63, 23, 67) + 17 * g(x - 106, z + 72, 28, 47)
            f += 7 * g(x - 89, z + 111, 46, 51)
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
            shade(pigment(x, z), 0.559 if keeper else 0.619),
            exposed,
        )

    bind("Head")
    first = len(points)
    shell(149, 127, skinpoint, complexion, 0, False, 0.051)
    for s in (-1, 1):

        def aperture(u, v):
            x = 27 + (104 if keeper else 96) * u
            z = (14 if keeper else 9) * u - 9 + sin(pi * u) * (-13 + 31 * v)
            return facepos(
                s * x, z, 1.753 + 11 * sin(pi * u) * (0.811 + 0.247 * sin(v * pi))
            )

        def gaze(u, v):
            x, y, z = (aperture(u, v) - head) / mm
            d = ((abs(x) - 81 - s * 7) ** 2 + (z - 2) ** 2) ** 0.5
            if d < 8:
                return black
            if d < 14:
                return (0.026, 0.018, 0.013)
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
                return mix(flesh, pigment(x, z), 0.393 + 0.411 * v)

            shell(8, 24, cover, tone, 0, (s > 0) == bool(k))
            trim(
                lambda t: aperture(t, k) - Y * 0.0007,
                0.00136 if k else 0.00067,
                dark if k else flesh,
                27,
            )
        bead(aperture(0.473 + 0.057 * s, 0.697) - Y * 0.0008, 0.00146, wax, 2, 8)
        for j in range(19):
            x = 21 + j * 5.9
            z = 31 + 14 * sin(j * pi / 18)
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
        x = (136 if keeper else 156) * (u - 0.5)
        z = (
            -169
            - (9 if keeper else 18) * abs(2 * u - 1)
            + sin(pi * u)
            * ((14 if k else (-21 if keeper else -14)) * v + 2.46 * cos(5 * pi * u) * v)
        )
        return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))

    for k in (0, 1):

        def tone(u, v):
            x, y, z = (mouth(u, v, k) - head) / mm
            return mix((0.134, 0.047, 0.033), pigment(x, z), 0.36 + 0.57 * v)

        shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
    line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)

    # Coal-black comb waves, broken at the temples and broken over the right brow.
    hair = (0.004, 0.003, 0.003)
    lock = (0.013, 0.011, 0.013)
    silvering = (0.049, 0.044, 0.039)

    def cap(a, t):
        theta = (1.616 - 0.878 * cos(a) + 0.106 * cos(2 * a) - 0.038 * sin(6 * a)) * t
        return pt(
            221 * sin(theta) * sin(a), 32 - 269 * sin(theta) * cos(a), 308 * cos(theta)
        )

    shell(
        74,
        26,
        lambda u, v: cap(tau * v, u),
        lambda u, v: shade(hair, 0.811 + 0.326 * cos(74 * v + 7 * u)),
        0,
        True,
    )
    for i in range(102):
        a = tau * i / 102
        ps = [cap(a, 1.013).lerp(head, 0.133)]
        for j in range(8):
            f = j / 7
            b = (
                a
                + sin(a) * f * 0.969
                + 0.079 * sin(pi * 3 * f + 1.1 * a)
                + 0.026 * sin(6 * a)
                + rand(-0.01, 0.01)
            )
            ps.append(
                cap(b, 1.01 - 0.739 * f + rand(-0.024, 0.024)).lerp(
                    head, -0.051 * sin(pi * f) - rand(0.007, 0.063)
                )
            )
        ps.append(pt(-31, 129, 209))
        strand(ps, rand(0.0051, 0.011), vary(hair, 0.42), 11, 6)
        for k in range(2):
            c = silvering if k and abs(cos(a)) < 0.331 and i % 2 else lock
            strand(
                [p.lerp(head, -rand(0.049, 0.105)) for p in ps],
                rand(0.00081, 0.00163),
                vary(c, 0.61),
                12,
                4,
            )
    for s in (-1, 1):
        for i in range(23):
            f = i / 22
            ps = [
                pt(x + rand(-17, 17), y + rand(-8, 8), z + rand(-11, 11))
                for x, y, z in [
                    (13, -119, 202),
                    (41, -172, 231),
                    (s * (11 + 107 * f), -153, 293 - 48 * f),
                    (s * (28 + 171 * f), -76, 318 - 113 * f),
                    (s * (16 + 203 * f), 32, 312 - 146 * f),
                    (s * (26 + 153 * f), 166, 283 - 138 * f),
                    (s * (9 + 99 * f), 264, 167 - 78 * f),
                    (44 * s, 196, 51),
                ]
            ]
            strand(ps, rand(0.0067, 0.0123), vary(hair, 0.43), 15, 6)
            for k in range(2):
                strand(
                    [p.lerp(head, -rand(0.014, 0.076)) for p in ps],
                    rand(0.0008, 0.00141),
                    vary(silvering if i % 11 == 0 and k else lock, 0.541),
                    13,
                    4,
                )
        for k in range(17):
            p = pt(s * 171, -111, 134)
            strand(
                [
                    p,
                    pt(s * 187, -103 + k * 4, 89),
                    pt(s * 186, -87 + 3 * k, -13),
                    pt(s * 175 + rand(-4, 4), -89 + 1.9 * k, rand(-91, -45)),
                ],
                rand(0.002, 0.0047),
                vary(lock),
                12,
                5,
            )
    for i in range(12):
        a = rand(-16, 23)
        ps = [
            pt(-31 + a, -104, 262),
            pt(-77 + a, -158, 239),
            pt(-92 + a, -188, 202),
            pt(-111 + a, -171, 147),
            pt(-142 + a, -147, 119),
        ]
        strand(ps, rand(0.00061, 0.0024), vary(lock, 0.56), 13, 5)
    # Fine guard hairs around the temples, a few grey strands above the ear.
    for s in (-1, 1):
        for j in range(33):
            f = j / 32
            ps = [
                pt(s * x, y + rand(-11, 11), z + rand(-11, 11))
                for x, y, z in [
                    (164, -113, 99),
                    (176, -132, 131),
                    (204, -78, 128),
                    (218, -29, 91 + 96 * f),
                    (221, 39, 76 + 86 * f),
                    (209, 86, 56 + 121 * f),
                    (178, 148, 107 * f),
                ]
            ]
            strand(
                ps,
                rand(0.0007, 0.0029),
                vary(silvering if j % 5 == 0 else lock, 0.63),
                12,
                4,
            )
        for j in range(18):
            f = j / 17
            ps = [
                pt(s * x, y + rand(-9, 9), z + rand(-8, 8))
                for x, y, z in [
                    (121, -137, 184),
                    (117, -177, 214),
                    (142, -119, 217 + 79 * f),
                    (131, -46, 279),
                    (88, 35, 303),
                ]
            ]
            strand(ps, rand(0.0009, 0.0022), vary(lock, 0.72), 11, 4)

    # Irregular damp curls cast small shadows across each brow.
    for j in range(54):
        group_index = j // 6
        x = -173 + group_index * 37 + rand(-12, 12)
        curl = sin(group_index * 4.391)
        span = 37 + 31 * curl
        height = rand(-35, 37)
        end = 65 + 38 * sin(2.118 * group_index) + rand(-13, 21) + (45 if keeper else 0)
        pts = [
            pt(x * 0.74 + span, -103, 239),
            pt(x * 0.91 + span, -162, 281 + height),
            pt(x * 0.87 + span + 17 * curl, -215 + 23 * curl, 182 + height),
            pt(x + span * 0.42, -243 + 44 * abs(x / 181), 108 + 19 * curl),
            pt(x + 8 * curl, -236 + 61 * abs(x / 181), end),
        ]
        strand(pts, rand(0.0017, 0.0059), vary(hair), 12, 5)
        strand([p.lerp(head, -0.043) for p in pts], 0.00091, vary(lock), 11, 4)
    if keeper:
        for j in range(83):
            x = rand(-171, 171)
            strand(
                [
                    pt(x, 91, 167),
                    pt(x + 32, 195, 204),
                    pt(0.67 * x, 277, 89),
                    pt(0.69 * x, 291, -16),
                    pt(0.6 * x - 12, 274, -97),
                    pt(x * 0.46 + 7, 209, -177),
                ],
                rand(0.003, 0.009),
                vary(hair),
                14,
                5,
            )
        for s in (-1, 1):
            bead(pt(214 * s, -13, -114), 0.0061, brass, 3)
    else:
        for j in range(413):
            z = rand(-261, -95)
            x = rand(-0.89, 0.89) * section(z)[0]
            if z > -206 and abs(x) < 92:
                continue
            rod(facepos(x, z, 0.1), facepos(x, z - 7, 2), 0.00047, vary(lock), 0, 1, 4)
        line(
            [facepos(x, z, 2) for x, z in [(-121, -43), (-143, -64), (-159, -96)]],
            0.0011,
            flesh,
        )
    turn = Q(Z, 0.243 if keeper else 0.201) @ Q(Y, -0.044 if keeper else 0.018)
    for j in range(first, len(points)):
        points[j] = head + turn @ (points[j] - head)

    # Split work coat. The two front falls and two back pleats
    # are cut free at the waist so that each knee can clear its own panel.
    calf = (0.066, 0.034, 0.017)
    coat = (0.019, 0.016, 0.014)
    leather = (0.036, 0.024, 0.016)

    def oily(u, v):
        return shade(
            leather,
            0.978
            + 0.231 * sin(52 * u - 12 * v)
            + 0.247 * cos(53 * v + 11 * u)
            + 0.149 * sin(75 * u - 62 * v),
        )

    def mantle_tone(u, v):
        return shade(
            (0.033, 0.026, 0.027) if keeper else (0.024, 0.023, 0.024),
            0.711 + 0.119 * cos(114 * u + 21 * v) + 0.158 * sin(71 * v + 3 * u),
        )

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
                    1.817
                    - 0.018 * j
                    + 0.021 * sin(tau * v)
                    - 0.043 * cos(a)
                    + 0.031 * sin(a) * (-1) ** j,
                )
            )

        shell(9, 46, neckerchief, ((0.056, 0.013, 0.011) if keeper else grain), 0, True)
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
    def collarwall(u, v):
        t = 0.867 + v * (tau - 1.734)
        r = 0.144 + 0.014 * u + 0.009 * cos(4 * t - u)
        return V(
            (
                r * sin(t),
                -0.011 - r * cos(t),
                1.753 + 0.132 * u - 0.052 * cos(t) + 0.013 * sin(3 * t + u),
            )
        )

    shell(39, 13, collarwall, hide, 1, False, 0.324)
    trim(lambda v: collarwall(1, v), 0.0061, calf, 44)
    stitches(lambda v: collarwall(0.927, v), 41, 0.00167, brown)
    for s in (-1, 1):
        hinge("Cape." + str(s), V((s * 0.147, 0.011, 1.708)), "Spine")

        def cape(u, v):
            t = pi * v
            d = sin(pi * u * 0.5)
            x = 0.117 + 0.014 * u
            r = (0.061 + 0.217 * d) * sin(t)
            return V(
                (
                    s * (x + r),
                    0.017
                    - (0.157 + 0.057 * u) * cos(t)
                    + 0.011 * sin(13 * t - 4 * u) * u,
                    1.773
                    - (0.349 if keeper else 0.231) * u
                    + 0.064 * sin(t)
                    - 0.029 * cos(t)
                    + 0.011 * sin(9 * t + u) * u,
                )
            )

        shell(37, 22, cape, mantle_tone, 1, s > 0, 0.393)
        for i in (0.934, 1):
            trim(lambda v: cape(i, v), 0.0044, calf if i == 1 else leather, 37)
        stitches(lambda t: cape(0.963, t), 47, 0.00137, brown)
        trim(lambda u: cape(u, 0), 0.0043, calf, 24)
        for i in range(9):
            v = (i + 0.31) / 9
            line(
                [cape(u, v) for u in (0.139, 0.378, 0.58, 0.793, 0.982)],
                0.0039,
                leather,
                1,
                11,
                4,
            )
    bind("Spine")

    def yoke(u, v):
        return V(
            (
                (v - 0.5) * 0.311,
                0.119 + 0.094 * sin(pi * u * 0.716) + 0.008 * cos(23 * v + u * 1.9),
                1.788 - (0.352 if keeper else 0.249) * u - 0.031 * sin(pi * v),
            )
        )

    shell(22, 14, yoke, mantle_tone, 1)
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
        return spline(path, u) + V((0.056, 0, 0.041 * cos(tau * u) * 0.831)) * (v - 0.5)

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
                a = s * (1.463 + 1.708 * v if back else 0.29 + 1.281 * v)
                r = (0.01 + 0.021 * u) * (
                    0.429 * sin(14 * a + u * 4) + 0.251 * cos(27 * a - 3 * u)
                )
                return V(
                    (
                        (0.186 + 0.139 * u + r) * sin(a),
                        0.015 + u * 0.039 - (0.162 + 0.116 * u + r) * cos(a),
                        1.242
                        - (0.819 if keeper else 0.524) * u
                        + 0.026 * u * cos(4 * a)
                        + 0.017 * s * u,
                    )
                )

            shell(25, 23, panel, oily, 1, s > 0, 0.38)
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

    if keeper:
        # Straw epaulettes sit under rolled iron plates. Each bundle breaks
        # at a different length over the outside edge of the shoulder.
        for s in (-1, 1):
            bind("Cape." + str(s))

            def plate(u, v):
                a = (v - 0.5) * 2.53
                return V(
                    (
                        s * (0.168 + 0.201 * u) * cos(a * 0.56),
                        0.019 + 0.206 * sin(a),
                        1.818 - 0.154 * u + 0.053 * sin(u * pi) - 0.076 * a * a,
                    )
                )

            shell(
                21,
                13,
                plate,
                lambda u, v: shade(steel, 0.387 + 0.081 * cos(v * 62 + u * 16)),
                3,
                s < 0,
            )
            for u in (0.038, 0.946):
                trim(lambda t: plate(u, t), 0.005, steel)
            studs(lambda t: plate(0.863, t), 9, 0.006, brass)
            for i in range(72):
                t = rand(0.094, 0.905)
                p = plate(0.926, t)
                q = p + V(
                    (s * rand(0.029, 0.107), rand(-0.048, 0.067), -rand(0.157, 0.317))
                )
                rod(
                    p,
                    q,
                    lambda u: 0.0047 * (1 - 0.891 * u),
                    vary(brown, 0.412),
                    0,
                    4,
                    4,
                )
        bind("Spine")
        cuirass = loft(
            [
                (0, -0.031, 1.299, 0.153, 0.146),
                (0, -0.027, 1.394, 0.189, 0.15),
                (0, -0.047, 1.569, 0.201, 0.163),
                (0, -0.038, 1.671, 0.179, 0.142),
                (0, -0.04, 1.714, 0.157, 0.128),
            ],
            lambda u, v: shade(steel, 0.291 + 0.103 * sin(29 * v + 11 * u)),
            3,
            43,
            18,
            0.003,
        )
        for h in (0.031, 0.971):
            trim(lambda t: cuirass(h, t), 0.007, brass)
            studs(lambda t: cuirass(h, t), 21, 0.0048)
        trim(lambda t: cuirass(t, 0), 0.006, steel)
        medallion(V((0.093, -0.19, 1.668)), -Y, 0.041, steel)
        bind("Body")
        for j in range(4):
            pipe(
                lambda t: V(
                    (
                        0.202 * sin(tau * t),
                        -0.189 * cos(tau * t),
                        1.187 + 0.022 * j + 0.024 * cos(tau * t + 1.66 * j),
                    )
                ),
                0.017,
                vary(brown),
                0,
                49,
                7,
            )
        hinge("Ledger", V((0.186, -0.113, 1.232)))
        for j in range(7):
            origin = V((0.247, -0.132 - j * 0.007, 1.034 + j * 0.009))
            pipe(
                lambda u: origin
                + 0.082 * X * cos(u * tau)
                + Z * 0.188 * sin(u * tau)
                + Y * 0.017 * sin(3 * u * tau),
                0.011,
                vary(brown),
                0,
                33,
                5,
            )
        hinge("Cups", V((-0.188, -0.139, 1.198)))
        pipe(lambda u: V((-0.181, -0.153 - 0.062 * u, 1.211 - 0.318 * u)), 0.005, brown)
        bead(V((-0.182, -0.218, 0.901)), 0.056, calf, 1)
        for j in range(3):
            ring(
                V((-0.182, -0.218, 0.887 + 0.019 * j)),
                0.057 * X,
                0.057 * Y,
                0.004,
                brass,
            )
        hinge("Tags", V((0.01, -0.177, 1.208)))
        for j in range(3):
            p = V((0.05 * (j - 1), -0.261, 1.043))
            rod(p + Z * 0.151, p, 0.005, brown)
            rod(p, p - Z * (0.187 + 0.074 * sin(j)), 0.019, steel, 3)
            for h in (0.009, 0.037, 0.153):
                ring(p - Z * h, X * 0.021, Y * 0.021, 0.004, brass, 12, 5)
    else:
        # Two individual books with exposed signatures, strapped beneath
        # short flaps. Hinge the satchels independently of the front skirts.
        for s in (-1, 1):
            hinge("Ledger" if s == 1 else "Cups", V((s * 0.199, -0.137, 1.211)))
            c = V((s * 0.226, -0.097, 1.068))
            satchel(c, 0.084, 0.124, 0.158)
            for j in range(17):
                x = (j - 8) * 0.0067
                p = c + V((x, -0.124, -0.121))
                rod(p, p + Z * rand(0.229, 0.252), 0.0038, vary(linen, 0.456), 0, 3, 5)
            for side in (-1, 1):
                p = c + V((0.064 * side, -0.124, -0.132))
                rod(p, p + Z * 0.268, 0.008, calf)
            for z in (-0.128, 0.044, 0.132):
                p = c + V((0, -0.131, z))
                rod(p - X * 0.071, p + X * 0.071, 0.009, burn, 1, 4, 6)
            p = c + V((s * 0.085, 0, 0.059))
            medallion(p, s * X, 0.019, brass)
            ring(c + 0.157 * Z, 0.026 * X, 0.033 * Z, 0.005, brass)
            rod(c + 0.15 * Z, c + 0.198 * Z, 0.006, calf)
        hinge("Tags", V((0.031, -0.166, 1.19)))
        for s in (-1, 1):
            a = V((s * 0.097, -0.191, 1.207))
            b = V((s * 0.083, -0.25, 0.949 + 0.047 * s))
            rod(a, b, 0.004, brown)
            ring(b, X * 0.016, Z * 0.018, 0.003, brass, 15, 5)
            plate = loft(
                [
                    row(b - Z * 0.012, 0.019, 0.005),
                    row(b - Z * 0.094, 0.033, 0.006),
                    row(b - Z * 0.126, 0.03, 0.008),
                ],
                porcelain,
                0,
                13,
                5,
            )
            for j in range(5):
                rod(
                    plate(0.353 + 0.068 * j, -0.094),
                    plate(0.353 + 0.068 * j, 0.13),
                    0.0014,
                    leather,
                )
        for h in (0.988, 1.10):
            ring(V((0.003, -0.231, h)), 0.029 * X, 0.028 * Y, 0.0046, brass, 16, 5)
        rod(
            V((0, -0.231, 0.988)),
            V((0, -0.231, 1.098)),
            lambda t: 0.004 + 0.019 * abs(2 * t - 1),
            bone,
            2,
            12,
            12,
        )
        for j in range(3):
            p = V((0.029 * sin(tau * j / 3), -0.231 + 0.029 * cos(tau * j / 3), 1.098))
            rod(p, p - 0.112 * Z, 0.0034, brass)
            rod(p, V((0, -0.19, 1.204)), 0.002, brown)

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
        a = V((s * 0.229, -0.006, 1.678))
        b = V((0.307, 0.019, 1.349)) if s == 1 else V((-0.316, 0.004, 1.352))
        c = (
            V((-0.437, -0.267, 1.364))
            if keeper and s < 0
            else V((s * 0.399, -0.131, 1.08))
        )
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

        shell(29, 16, cuff, oily, 1, True, 0.382)
        for j in (0.026, 0.113, 0.891, 0.966):
            trim(lambda t: cuff(j, t), 0.0048, calf, 28)
        trim(lambda t: cuff(t, s * 0.223), 0.005, calf, 17)
        studs(lambda t: cuff(t, s * 0.223), 5, 0.006, brass)
        stitches(lambda t: cuff(t, s * 0.239), 17, 0.00132, brown)
        shell(23, 4, lambda u, v: c.lerp(cuff(1, v), u), collar, 0)
        oval(c, 0.042 * X, 0.041 * Y, 0.043 * Z, skin, 0, 15, 9)
        hinge("Hand." + h, c, "Forearm." + h)
        grip = (
            c + V((-0.014, -0.081, -0.015))
            if keeper and s < 0
            else c + V((s * 0.016, -0.073, -0.061))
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
            lambda u, v: shade(calf, 0.836 + 0.116 * cos(13 * v + 4 * u)),
            0,
            True,
        )
        for i in range(5):
            if i < 4:
                p = grip + (1.5 - i) * side * 0.023
                if s == 1 and not keeper:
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
            elif s == 1 and not keeper:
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

    near = 1 if keeper else -1
    handle = palms[near]
    hinge("Bail", handle, f"Hand.{near}")
    # Curved carrying wire and a freely swinging, caged light below it.
    hang = handle - 0.161 * Z
    span = Q(Z, -0.687 * near) @ Y
    arc = lambda t: hang + 0.086 * span * cos(pi * t) + 0.161 * Z * sin(pi * t)
    pipe(arc, 0.0064, steel, 3, 28, 6)
    for i in range(7):
        rod(arc(0.398 + i * 0.029), arc(0.422 + i * 0.029), 0.0087, burn)
    hinge("Lantern", hang, "Bail")
    lamp = hang - 0.132 * Z
    radius = 0.097 if keeper else 0.073
    for s in (-1, 1):
        ring(hang + s * 0.086 * span, X * 0.016, Z * 0.019, 0.004, brass)
        rod(hang, hang + 0.086 * s * span, 0.008, brass)
    for s in (-1, 1):
        cap = loft(
            [
                row(lamp + s * z * Z, r * radius, r * radius)
                for z, r in [
                    (0.088, 0.918),
                    (0.113, 1.177),
                    (0.129, 0.831),
                    (0.16, 0.567),
                    (0.172, 0.301),
                    (0.172, 0.002),
                ]
            ],
            lambda u, v: shade(steel, 0.39 + 0.241 * sin(43 * v)),
            3,
            28,
            7,
        )
        for u in (0.083, 0.267, 0.531, 0.931):
            trim(lambda t: cap(u, t), 0.0041, brass)
    oval(lamp, X * 0.043, Y * 0.041, Z * 0.096, (0.792, 0.267, 0.027), 4)
    for i in range(8):
        a = tau * i / 8
        rim = lamp + radius * (X * cos(a) + Y * sin(a))
        rod(rim - Z * 0.112, rim + Z * 0.112, 0.0044, steel, 3)
        bead(rim + 0.11 * Z, 0.0061, gilt, 3)
        if keeper or i % 2 == 0:
            line(
                [
                    lamp
                    + Z * (t * 0.102)
                    + radius * (X * cos(a + 0.47 * t) + Y * sin(a + 0.47 * t))
                    for t in (-1, 0, 1)
                ],
                0.0031,
                brass,
                3,
            )
    for z in (-0.064, 0.037, 0.079):
        ring(lamp + Z * z, radius * X, radius * Y, 0.0028, gilt)
    if keeper:
        # The lower loop touches the paving before the cloth begins to flare.
        grip = palms[-1]
        hinge("Crook", grip, "Hand.-1")
        rod(grip - Z * 1.267, grip + 0.663 * Z, 0.017, steel, 3, 27, 11)
        ring(grip - Z * 1.289, X * 0.032, Z * 0.037, 0.0059, steel, 24, 7)
        pipe(
            lambda t: grip
            + 0.662 * Z
            + 0.074 * (X * (cos(pi * t) - 1) + 1.394 * Z * sin(pi * t)),
            lambda t: 0.017 - 0.011 * t,
            steel,
            3,
            21,
            8,
        )
        for i in range(18):
            ring(
                grip + Z * (0.363 + 0.014 * i),
                X * 0.022 + Z * (0.009 * sin(i)),
                Y * 0.021,
                0.0049,
                vary(brown),
                12,
                5,
            )
        hinge("Cord", grip + 0.39 * Z, "Crook")
        for i in range(4):
            p = grip + 0.39 * Z
            q = p + V((-0.069 + 0.043 * i, -0.033, -0.24 - 0.044 * i))
            line(
                [p, p.lerp(q, 0.3) - Y * 0.014, p.lerp(q, 0.611) + X * 0.021, q],
                0.005,
                brown,
            )
            bead(q, 0.009, gilt, 3)
        for j in range(4):
            hinge("Wave." + str(j), lamp, None)
            ring(lamp, 0.74 * X, 0.473 * Z, 0.012, (1, 0.459, 0.009), 37, 6)
            surfaces[-37 * 6 :] = [4] * (37 * 6)
    else:
        hinge("Spark", lamp, None)
        bead(lamp, 0.077, glow, 4)
        for j in range(9):
            p = lamp + V((rand(-0.052, 0.052), rand(0.12, 0.371), rand(-0.023, 0.07)))
            line([lamp, p + 0.013 * X, p], 0.008, gilt, 4, 11, 4)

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
        for index in weights[front] + weights[back]:
            x, y, z = points[index]
            a = atan2(
                abs(x), 0.015 + 0.039 * (1.242 - z) / (0.819 if keeper else 0.524) - y
            )
            w = fade(a, 0.868, 2.302)
            obj.vertex_groups[front].add([index], 1 - w, "REPLACE")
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
        weigh = attack * pulse(2, 13, 19, 34)
        draw = attack * pulse(11, 22, 26, 38)
        plant = attack * pulse(17, 34, 47, 67)
        strike = (
            attack * pulse(33, 48, 53, 68) if keeper else attack * pulse(25, 39, 43, 54)
        )
        settle = (
            attack * pulse(54, 66, 67, 78) if keeper else attack * pulse(44, 55, 58, 70)
        )
        win = action == "Victory"
        survey = win * pulse(2, 23, 59, 84)
        decree = win * pulse(24, 42, 53, 74)
        recoil = (action == "Hit") * pulse(0, 6, 8, 21)
        fall = beat("Yield", 0.01, 0.713)
        bow = beat("Yield", 0.33, 0.984)
        q = Q(Z, 0.073 * walk - 0.197 * draw + 0.138 * strike) @ Q(
            X, 0.059 * plant + 0.082 * fall
        )
        sq = Q(
            X,
            0.121 * plant
            + (0.127 if keeper else 0.261) * strike
            - 0.108 * draw
            - 0.149 * decree
            + 0.399 * bow
            - 0.229 * recoil
            - 0.024 * idle,
        ) @ Q(
            Z,
            -0.138 * walk
            + (-0.24 if keeper else 0.29) * strike
            - 0.156 * draw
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
                - 0.257 * plant
                - 0.396 * strike
                - 0.238 * draw
                - 0.674 * weigh
                - 0.573 * survey
                + 0.491 * decree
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
            "Ledger",
            Q(
                X,
                0.149 * walk
                - 0.151 * plant
                + 0.093 * recoil
                + 0.029 * idle
                + 0.061 * survey,
            ),
        )
        key(
            "Tags",
            Q(
                X,
                -0.177 * walk
                - 0.184 * draw
                - 0.33 * strike
                - 0.918 * fall
                + 0.113 * recoil
                + 0.041 * idle
                - 0.14 * survey,
            )
            @ Q(Y, 0.073 * wave - 0.168 * strike + 0.11 * survey),
        )
        key(
            "Cups",
            Q(
                X,
                -0.353 * walk
                - 0.268 * draw
                - 0.19 * strike
                - 0.951 * fall
                + 0.112 * recoil
                + 0.053 * idle
                - 0.181 * survey
                - 0.387 * plant,
            )
            @ Q(Y, 0.189 * wave + 0.221 * strike + 0.12 * survey),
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
            key(
                "Fall." + h,
                Q(
                    X,
                    -0.146 * step
                    - 0.241 * max(0, s * stride)
                    - (0.382 if s < 0 else 0.076) * plant
                    - 0.601 * fall
                    + 0.059 * recoil
                    - 0.074 * survey
                    + 0.034 * idle,
                )
                @ Q(Y, -s * (0.187 * fall + 0.096 * plant + 0.042 * wave)),
            )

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
                return hip + axis

            lead = s < 0
            goal = legs[s][-1] + V(
                (
                    s * (0.073 * plant * lead + 0.037 * fall),
                    0.167 * s * stride
                    + (-0.462 * plant - 0.293 * fall if lead else 0.273 * fall),
                    0.126 * max(0, s * walk) ** 2
                    + (
                        0.132 * attack * (pulse(17, 24, 26, 34) + pulse(47, 54, 57, 67))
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
                -Y + s * X * (0.183 + 0.224 * fall),
            )
            wrist = arms[s][-1]
            home = root + shift + q @ (spine - root + sq @ (wrist - spine))
            if s == near:
                goal = home + V(
                    (
                        s * (0.081 + 0.059 * recoil),
                        -0.041 - 0.142 * s * walk - 0.019 * idle - 0.146 * bow,
                        0.054 * recoil + 0.012 * idle + 0.086 * step + 0.081 * bow,
                    )
                )
                goal = goal.lerp(
                    V((s * 0.294, -0.499, 1.569 if keeper else 1.287)), weigh
                )
                goal = goal.lerp(
                    V((s * 0.526, -0.387, 1.676 if keeper else 1.001)), draw
                )
                goal = goal.lerp(
                    V((s * 0.116, -0.989, 1.297 if keeper else 1.018)), strike
                )
                goal = goal.lerp(V((s * 0.491, -0.521, 1.351)), settle)
                goal = goal.lerp(V((s * 0.271, -0.331, 1.791 + 0.212 * decree)), survey)
                orient = Q(
                    X,
                    0.071 * walk
                    + 0.052 * idle
                    - 0.289 * draw
                    + 0.098 * bow
                    + 0.113 * settle,
                )
            elif keeper:
                goal = V(
                    (
                        -0.46,
                        -0.318,
                        1.364
                        + 0.105 * max(0, walk)
                        + 0.007 * idle
                        + 0.124 * recoil
                        + 0.194 * weigh,
                    )
                )
                goal = goal.lerp(
                    V((-0.515, -0.613, 1.348)), attack * pulse(17, 34, 54, 70)
                )
                goal += V(
                    (-0.032 * survey, -0.121 * survey, 0.209 * decree + 0.077 * survey)
                )
                orient = Q(
                    X,
                    -0.014 * idle
                    - 0.195 * walk
                    + 0.051 * weigh
                    - 0.717 * bow
                    - 0.103 * survey,
                )
            else:
                goal = home + V(
                    (
                        0.083,
                        0.156 * walk - 0.017 * idle - 0.163 * bow,
                        0.038 * idle + 0.082 * recoil,
                    )
                )
                goal = goal.lerp(V((0.158, -0.384, 1.311)), weigh)
                goal = goal.lerp(V((0.278, -0.431, 1.429)), draw)
                goal = goal.lerp(V((0.547, 0.093, 1.218)), strike)
                goal = goal.lerp(V((0.094, -0.349, 1.348 + 0.283 * decree)), survey)
                orient = (
                    q
                    @ sq
                    @ Q(
                        X,
                        -0.494 * weigh
                        - 0.555 * draw
                        + 0.334 * strike
                        - 0.168 * bow
                        + 0.041 * idle
                        - 0.661 * survey,
                    )
                )
            actual = reach(
                arms[s],
                "Sleeve.",
                "Forearm.",
                "Hand.",
                goal,
                orient,
                0.94 * s * X - Z + 0.42 * Y,
                True,
            )
            if s == near:
                swing = Q(
                    X,
                    0.112 * idle
                    + 0.365 * walk
                    + 0.292 * weigh
                    + 0.381 * draw
                    - 0.716 * strike
                    + 0.383 * settle
                    - 0.264 * recoil
                    + 0.229 * decree
                    - 0.158 * bow,
                )
                key("Lantern", orient.inverted() @ swing)
                light = actual + orient @ (hang - wrist) + swing @ (lamp - hang)
            elif keeper:
                key(
                    "Cord",
                    Q(
                        Y,
                        0.062 * idle
                        + 0.411 * walk
                        + 0.796 * weigh
                        - 0.377 * strike
                        - 0.411 * recoil
                        + 0.553 * decree,
                    )
                    @ Q(X, -0.273 * strike + 0.813 * bow),
                )
            for j in range(5):
                bend = (
                    0.041 * idle
                    + 0.031 * walk
                    - 0.039 * strike
                    + 0.064 * recoil
                    + 0.052 * bow
                ) * (1 - 0.109 * j)
                key(f"Finger.{h}.{j}", Q(Y, s * bend))
        # The particle is inside the lamp at rest. The final ring and the
        # unbound ember reach the opponent only on their impact samples.
        for i in range(4 if keeper else 1):
            prop = f"Wave.{i}" if keeper else "Spark"
            hit = 51 if keeper else 43
            travel = attack * fade(f * t, hit - 17 + i * 3, hit)
            bright = attack * pulse(hit - 17 + i * 3, hit - 11 + i * 3, hit, hit + 4)
            target = (
                V((0, -1.947 + 0.271 * (3 - i), 0.856))
                if keeper
                else V((0, -2.087, 0.136))
            )
            loc = light.lerp(target, travel * fade(f * t, hit + 6, hit + 3))
            key(prop, Q(Y, tau * 0.171 * travel), loc - lamp)
            b = rig.pose.bones[prop]
            size = 0.0001 + bright * (0.144 + 0.853 * travel) * (
                0.524 + 0.158 * i if keeper else 1
            )
            b.scale = (size,) * 3
            b.keyframe_insert("scale", frame=round(f * t))

    bake(rig, durations, pose)
