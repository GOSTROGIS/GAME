"""Reed Sisters of Dunmire. Causeway undertaker and the drowned-name listener."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z


def build(title, original_sha, painting, paint_sha, durations):
    tess = title == "Tess Fen"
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
    rng = random.Random(10546 if tess else 61933)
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
        # Both turn to the right of the canvas. Sample the near cheek
        # with separate scales for the pronounced tilt of Roan’s eyes.
        if tess:
            xp = 548.4 - 0.321 * abs(x) + 0.012 * z + 5.3 * g(x, z + 89, 41, 32)
            yp = 160.7 - 0.314 * z - 0.003 * abs(x)
        else:
            xp = 501.2 - 0.336 * abs(x) - 0.084 * z + 5 * g(x, z + 91, 39, 36)
            yp = 155.1 - 0.315 * z + 0.089 * abs(x)
        i, j = int(xp), int(yp)
        return tuple(
            (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
            + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i))
            * (yp - j)
        )

    mm = 0.000454 if tess else 0.000482

    def pt(x, y, z):
        return head + mm * V((x, y, z))

    skin = (0.226, 0.139, 0.088) if tess else (0.191, 0.111, 0.062)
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
    if tess:
        profiles = [
            (-281, 1, -148, 0.1),
            (-270, 68, -129, 76),
            (-242, 103, -99, 116),
            (-207, 147, -65, 146),
            (-173, 159, -39, 171),
            (-121, 173, -18, 191),
            (-79, 196, -3, 211),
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
        f = -22 * g(x - 113, z + 62, 56, 42) + (6 if tess else 17) * g(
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
        f += (3 if tess else 7) * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
        f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
        f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
        f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
            x - 154, z - 11 + 0.211 * (x - 143), 29, 4
        )
        f -= 8 * g(x, z + 243, 69, 18)
        for k in range(3):
            f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
        if tess:
            f += 9 * g(x, z + 81, 31, 44) + 12 * g(x - 74, z - 39, 42, 19)
            f -= (
                16 * g(x - 137, z + 105, 56, 69)
                + 8 * g(x - 107, z + 147, 34, 39)
                + 7 * g(x - 132, z + 56, 41, 33)
            )
            f += 3 * g(x - 93 + 0.27 * (z + 186), z + 179, 7, 34)
        else:
            f -= (
                9 * g(x, z + 42, 19, 61)
                + 8 * g(x - 16, z + 91, 21, 21)
                + 6 * g(x - 72, z - 33, 52, 16)
            )
            f += (
                9 * g(x - 71, z + 5, 47, 24)
                + 11 * g(x - 134, z + 128, 32, 42)
                + 9 * g(x - 91 + 0.473 * (z + 159), z + 138, 7, 43)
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
            shade(pigment(x, z), 0.461 if tess else 0.374),
            exposed,
        )

    bind("Head")
    first = len(points)
    shell(149, 127, skinpoint, complexion, 0, False, 0.051)
    for s in (-1, 1):

        def aperture(u, v):
            x = 33 + 95 * u
            z = (
                (6 if tess else 15) * u
                - 8
                + sin(pi * u) * (-11 + (34 if tess else 28) * v)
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
            z = (29 if tess else 24) + 16 * sin(j * pi / 18) + 4 * s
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
        x = (133 if tess else 152) * (u - 0.5)
        z = (
            -171
            - (9 if tess else 11) * abs(2 * u - 1) ** 2
            + sin(pi * u)
            * (((21 if tess else 13) if k else -21) * v + 2.46 * cos(5 * pi * u) * v)
        )
        return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))

    for k in (0, 1):

        def tone(u, v):
            x, y, z = (mouth(u, v, k) - head) / mm
            return mix((0.106, 0.036, 0.028), pigment(x, z), 0.211 + 0.323 * v)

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
    if not tess:
        for i in range(2):
            strand(
                [
                    facepos(
                        j * 9, 79 + 24 * i + 0.0013 * (j * 9) ** 2 + 1.78 * sin(j), 1.11
                    )
                    for j in range(-10, 11)
                ],
                0.00057,
                shade(flesh, 0.453),
                22,
                4,
            )
        for j in range(597):
            z = rand(-269, -93)
            x = rand(-0.88, 0.88) * section(z)[0]
            if abs(x) < 79 and (-207 < z < -139 or z > -116):
                continue
            rod(
                facepos(x, z, 1.01),
                facepos(x + rand(-3, 3), z - 7, 3),
                rand(0.00043, 0.00083),
                vary((0.037, 0.023, 0.014)),
                0,
                1,
                4,
            )
        for s in (-1, 1):
            for j in range(55):
                x = rand(4, 73)
                z = rand(-123, -109) - 0.217 * x
                strand(
                    [
                        facepos(s * (x + 17 * t), z - 28 * t, 1 + 8 * t)
                        for t in (0, 0.24, 0.49, 0.74, 1)
                    ],
                    rand(0.00057, 0.00098),
                    vary(hair),
                    6,
                    4,
                )
    hair = (0.009, 0.007, 0.006) if tess else (0.004, 0.003, 0.003)
    shine = (0.027, 0.019, 0.012) if tess else (0.016, 0.013, 0.009)

    def cap(a, t):
        theta = (1.789 - 0.733 * cos(a) + 0.026 * cos(5 * a)) * t
        return pt(
            221 * sin(theta) * sin(a), 27 - 284 * sin(theta) * cos(a), 311 * cos(theta)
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
        for i in range(61):
            a = 0.006 + i * pi / 61
            ps = []
            for j in range(17):
                u = j / 16
                t = 1.034 - 0.684 * sin(pi * u**0.93) + 0.208 * u
                k = sin(9 * u + 4 * a) * (0.043 if tess else 0.127)
                b = a + (pi - a) * u + k
                p = cap(s * b, t + rand(-0.032, 0.015)).lerp(
                    head, -rand(0.024, 0.068) - 0.048 * sin(pi * u)
                )
                ps.append(p)
            strand(ps, rand(0.0054, 0.0119), vary(hair), 13, 5)
            strand(
                [p.lerp(head, -0.047) for p in ps],
                rand(0.00083, 0.00152),
                vary(shine, 0.69),
                13,
                4,
            )
        for i in range(27):
            f = i / 26
            pts = [
                pt(s * (x + rand(-16, 16)), y + rand(-17, 17), z + rand(-19, 19))
                for x, y, z in [
                    (14, -193, 173),
                    (52, -183, 239),
                    (112, -151, 248),
                    (156, -162, 149 + 71 * f),
                    (159 + 26 * f, -181, 113 + 43 * f),
                    (147 + 57 * f, -167 + 39 * f, 68),
                    (161 + 41 * f, -122, 23),
                    (181 + 24 * f, -104, -48),
                ]
            ]
            strand(pts, rand(0.0018, 0.006), vary(hair), 14, 5)
            strand([p.lerp(head, -0.051) for p in pts], 0.00116, vary(shine), 14, 4)
        for i in range(11):
            paths = [
                pt(
                    s * (197 + 26 * sin(7 * t + i) + 11 * t),
                    -106 + 63 * t + 12 * i,
                    123 - 216 * t + 8 * sin(15 * t + i),
                )
                for t in [k / 14 for k in range(15)]
            ]
            strand(paths, rand(0.0007, 0.0021), vary(shine, 0.61), 17, 4)
    if tess:
        knot = pt(-14, 264, -113)
        oval(knot, 0.077 * X, 0.062 * Y, 0.074 * Z, hair, 0, 23, 14)
        for i in range(58):
            a = tau * i / 58
            ps = [
                knot
                + V(
                    (
                        0.081 * sin(a + 2 * t) * sin(pi * t),
                        0.079 * cos(pi * t),
                        0.079 * cos(a + 2 * t) * sin(pi * t),
                    )
                )
                for t in [j / 14 for j in range(15)]
            ]
            strand(ps, rand(0.0027, 0.0087), vary(shine, 0.719), 17, 5)
    else:
        for i in range(71):
            a = i * tau / 71
            ps = [
                cap(a + 0.117 * sin(17 * t + a), 0.537 + 0.482 * t).lerp(
                    head, -0.109 - 0.067 * sin(12 * t + 3 * a)
                )
                for t in [j / 12 for j in range(13)]
            ]
            strand(ps, rand(0.0027, 0.0063), vary(shine), 13, 4)
        for i in range(18):
            s = rand(-18, 18)
            strand(
                [
                    pt(x + s + rand(-7, 7), y + rand(-10, 10), z + s)
                    for x, y, z in [
                        (-129, -171, 191),
                        (-114, -221, 179),
                        (-68, -248, 177),
                        (-49, -258, 113),
                        (-4, -243, 97),
                        (38, -217, 53),
                    ]
                ],
                rand(0.00091, 0.0036),
                vary(hair),
                16,
                5,
            )
    # Feather the part and run the guard hairs over the vertex, including
    # tangential locks that read against a light background in either profile.
    for j in range(57):
        x = (j - 28) / 28
        h = abs(x)
        ps = []
        for k in range(17):
            t = k / 16
            a = t * pi * 0.821 - 0.731
            ripple = sin(13 * t + 3 * x + rand(-0.216, 0.216))
            width = (0.107 if tess else 0.19) * ripple
            u = 1.182 * x + width * sin(pi * t)
            p = pt(232 * sin(u), 31 + 292 * sin(a) * cos(u), 326 * cos(a) * cos(u))
            ps.append(p.lerp(head, -rand(0.012, 0.039)))
        strand(ps, rand(0.0049, 0.0097), vary(hair, 0.493), 15, 5)
        strand([p.lerp(head, -0.057) for p in ps], 0.00149, vary(shine, 0.81), 15, 4)
    if not tess:
        for j in range(53):
            x = rand(-149, 149)
            a = rand(-0.641, 1.746)
            p = pt(x, 22 + 279 * sin(a), 319 * cos(a))
            p = p.lerp(head, 0.29 * abs(x / 163) ** 2)
            ps = [
                p
                + 0.023 * V((cos(7 * t + j), sin(7 * t + j), 0.81 * sin(4 * t)))
                - 0.028 * Y * t
                for t in [i / 11 for i in range(12)]
            ]
            strand(ps, rand(0.0031, 0.0076), vary(hair), 12, 5)
    turn = (
        Q(Z, 0.377 if tess else 0.349)
        @ Q(Y, 0.027 if tess else -0.194)
        @ Q(X, -0.071 if tess else -0.056)
    )
    for j in range(first, len(points)):
        points[j] = head + turn @ (points[j] - head)

    # Slit undercoats and an asymmetric hem. The two front falls and two back pleats
    # are cut free at the waist so that each knee can clear its own panel.
    calf = (0.066, 0.034, 0.017)
    coat = (0.021, 0.016, 0.013) if tess else (0.014, 0.014, 0.012)
    leather = (0.036, 0.024, 0.016)

    def oily(u, v):
        return shade(
            leather,
            0.978
            + 0.231 * sin(52 * u - 12 * v)
            + 0.247 * cos(53 * v + 11 * u)
            + 0.149 * sin(75 * u - 62 * v),
        )

    length_skirt = 0.87 if tess else 0.844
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
            (0, 0, 1.659, 0.212 if tess else 0.239, 0.154),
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

        shell(9, 46, neckerchief, grain, 0, True)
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
    pitch = (0.009, 0.009, 0.011)
    reed = (0.092, 0.061, 0.026)
    for s in (-1, 1):
        hinge("Cape." + str(s), V((s * 0.127, 0.021, 1.717)), "Spine")

        def cape(u, v):
            t = pi * v
            a = 0.011 * sin(13 * t - 3 * u)
            w = (0.017 + 0.086 * u) * (0.12 + 0.88 * cos(0.5 * t))
            return V(
                (
                    s * (w + (0.117 + 0.248 * (1 - (1 - u) ** 3) + a) * sin(t)),
                    0.009 - (0.164 + 0.107 * max(0, u) ** 0.59 + a) * cos(t),
                    1.808
                    - (0.391 if tess else 0.291) * u
                    + 0.026 * sin(t)
                    - 0.04 * cos(t)
                    + 0.017 * sin(8 * t + u) * u,
                )
            )

        shell(
            51,
            29,
            cape,
            lambda u, v: shade(
                pitch, 0.913 + 0.291 * sin(35 * v + u) + 0.117 * cos(71 * v - 4 * u)
            ),
            0,
            s > 0,
            0.427,
        )
        for v in (0, 1):
            trim(lambda t: cape(t, v), 0.0041, calf, 23)
        if tess:
            for j in range(52):
                v = (j + 0.037) / 52
                rod(
                    cape(1, v),
                    cape(0.94 + 0.018 * sin(10 * v), v),
                    0.0021,
                    vary(linen),
                    0,
                    1,
                    4,
                )
            trim(lambda t: cape(1, t), 0.0038, brass, 39)
            stitches(lambda t: cape(0.969, t), 46, 0.0014, brown)
        else:
            # Consecutive bundles vary in length and carry pale broken ends.
            for j in range(65):
                f = (j + 0.033) / 65
                length = rand(1.131, 1.537)
                ps = [
                    cape(t, f).lerp(spine, -0.052 - 0.023 * sin(7 * f))
                    for t in (0.017, 0.186, 0.372, 0.573, 0.797, 0.941)
                ]
                p = (
                    ps[-1]
                    + (ps[-1] - ps[-3]).normalized() * 0.26 * (length - 0.89)
                    + V((s * 0.041 * sin(f * pi), -0.021, rand(-0.088, 0.051)))
                )
                line(ps + [p], rand(0.0027, 0.0057), vary(reed, 0.717), 1, 9, 4)
                if j % 3 == 2:
                    rod(
                        p,
                        p + 0.023 * (p - ps[-1]).normalized(),
                        0.0031,
                        vary(linen),
                        0,
                        1,
                        4,
                    )
            for u in (0.148, 0.212, 0.277):
                trim(lambda v: cape(u, v).lerp(spine, -0.083), 0.0051, leather, 33)
    bind("Spine")

    def gather(u, v):
        a = tau * v
        r = 0.091 + 0.137 * sin(pi * u * 0.46)
        return V(
            (
                r * sin(a),
                -0.031 - (0.082 + 0.113 * u) * cos(a),
                1.819 - 0.119 * u - 0.036 * cos(a) + 0.011 * sin(6 * a - u),
            )
        )

    shell(41, 17, gather, grain, 0, False, 0.336)
    for j in (0.012, 0.078):
        trim(lambda v: gather(j, v), 0.0048, leather, 43)
    for j in range(2):

        def cowl(u, v):
            a = tau * v
            r = 0.109 + 0.118 * sin(pi * u * 0.574)
            return V(
                (
                    r * sin(a),
                    -0.024 - (0.116 + 0.096 * u) * cos(a),
                    1.811
                    - 0.083 * u
                    - 0.041 * cos(a)
                    - j * 0.029
                    + 0.011 * sin(9 * a + u),
                )
            )

        shell(43, 14, cowl, pitch, 0, False, 0.316)
        trim(lambda t: cowl(1, t), 0.0046, brown if not j else leather, 49)

    def back(u, v):
        k = v - 0.5
        return V(
            (
                k * (0.261 + 0.16 * u),
                0.141 + 0.093 * u + 0.014 * cos(26 * v + 2 * u),
                1.778 - 0.356 * u,
            )
        )

    shell(19, 16, back, pitch)
    trim(lambda v: back(1, v), 0.0041, leather)
    if tess:

        def strap(u, v):
            path = [
                V((x, y, z))
                for x, y, z in [
                    (-0.173, 0.197, 1.248),
                    (-0.024, 0.277, 1.584),
                    (0.172, 0.163, 1.753),
                    (0.155, 0.029, 1.791),
                    (0.137, -0.146, 1.731),
                    (0.107, -0.221, 1.623),
                    (-0.077, -0.231, 1.409),
                    (-0.201, -0.149, 1.184),
                ]
            ]
            return spline(path, u) + (v - 0.5) * V((0.044, 0, -0.033 * cos(tau * u)))

        shell(7, 43, strap, hide, 1, True, 0.36)
        for j in (0, 1):
            trim(lambda t: strap(t, j), 0.0031, leather, 43)
            stitches(lambda t: strap(t, 0.091 + j * 0.812), 56, 0.0013, brown)
        ring(
            strap(0.714, 0.5),
            0.027 * X - 0.021 * Z,
            0.021 * X + 0.023 * Z,
            0.0042,
            brass,
            9,
            6,
        )
        for s in (-1, 1):
            p = V((0.021 * s, -0.222, 1.677))
            line(
                [
                    p,
                    p + 0.042 * s * X - 0.061 * Z,
                    p - 0.032 * Z,
                    p + 0.052 * s * X - 0.15 * Z,
                ],
                0.0047,
                reed,
            )
            bead(p, 0.0091, brass, 3)
    else:
        # The back of the rush cloak hangs below the shoulder binding.
        def waterfall(u, v):
            a = pi * (v - 0.5)
            r = 0.019 * cos(23 * a + u) + 0.009 * sin(43 * a - 2 * u)
            return V(
                (
                    (0.261 + 0.083 * u + r) * sin(a),
                    0.091 + (0.154 + 0.107 * u + r) * cos(a) + 0.066 * u,
                    1.619 - 1.226 * u + 0.024 * cos(19 * a) * u,
                )
            )

        shell(69, 36, waterfall, pitch, 0, False, 0.523)
        for i in range(59):
            v = i / 59
            p = waterfall(1, v)
            rod(p, p - 0.046 * Z + 0.029 * X * sin(62 * v), 0.0023, vary(coat), 0, 1, 5)
        for i in range(27):
            p = waterfall(0.023, i / 27)
            q = waterfall(rand(0.236, 0.371), i / 27)
            line(
                [p, p.lerp(q, 0.51) + 0.046 * Y, q + 0.043 * Y],
                0.0052,
                vary(reed),
                1,
                6,
                4,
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
                    else (0.046 + 1.54 * v if tess else 0.386 + 1.22 * v)
                )
                r = (0.01 + 0.021 * u) * (
                    0.429 * sin(14 * a + u * 4) + 0.251 * cos(27 * a - 3 * u)
                )
                return V(
                    (
                        (0.186 + (0.161 if tess else 0.186) * u + r) * sin(a),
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

                def apron(u, v):
                    p = panel(u, 0.511 * v)
                    return p + V(
                        (
                            s * 0.008 * v,
                            -0.019 - 0.007 * sin(7 * v - 5 * u),
                            u
                            * (
                                0.262 - 0.076 * v + 0.121 * s
                                if tess
                                else 0.077 - 0.071 * v
                            ),
                        )
                    )

                def stained(u, v):
                    return shade(
                        (0.104, 0.079, 0.054) if tess else (0.073, 0.059, 0.044),
                        0.758
                        + 0.142 * cos(38 * v + sin(12 * u))
                        + 0.126 * sin(63 * v - 3 * u)
                        - 0.077 * u**4,
                    )

                shell(23, 22, apron, stained, 0, s > 0, 0.492)
                for v in (0.018, 0.978):
                    trim(lambda u: apron(u, v), 0.0027, linen, 23)
                    stitches(lambda u: apron(u, 0.01 + 0.967 * v), 39, 0.00127, bone)
                for j in range(31):
                    p = apron(0.99, j / 31)
                    rod(
                        p,
                        p + rand(-0.009, 0.009) * X - rand(0.019, 0.043) * Z,
                        0.00138,
                        vary(linen),
                        0,
                        2,
                        4,
                    )
            for j in range(32):
                p = panel(0.991, j / 32)
                rod(
                    p,
                    p - 0.038 * Z + rand(-0.011, 0.011) * X,
                    0.0016,
                    vary(coat),
                    0,
                    1,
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

    if tess:
        # Tarred canvas and a rolled shroud, lashed to the wood frame.
        bind("Spine")
        p = V((0, 0.274, 1.487))
        satchel(p, 0.202, 0.083, 0.231)
        for s in (-1, 1):
            q = p + 0.142 * s * X
            rod(q - 0.213 * Z, q + 0.271 * Z, 0.0219, leather)
            for z in (-0.121, 0.041):
                ring(p + z * Z, 0.237 * X, 0.103 * Y, 0.017, leather, 29, 6)
        q = p + 0.269 * Z
        rod(q - 0.259 * X, q + 0.259 * X, 0.081, linen, 0, 6, 26)
        for s in (-1, 1):

            def scroll(t):
                a = t * 10 * pi
                return q + 0.26 * s * X + 0.081 * t * (cos(a) * Y + sin(a) * Z)

            trim(scroll, 0.0081, bone, 63)
            ring(q + 0.15 * s * X, 0.084 * Y, 0.084 * Z, 0.013, leather, 21)
            line(
                [
                    p + 0.141 * s * X + 0.081 * Y - 0.191 * Z,
                    q + 0.151 * s * X + 0.087 * Y,
                    q + 0.151 * s * X + 0.064 * Z,
                ],
                0.017,
                leather,
            )
    hinge("Bag", V((-0.171, -0.106, 1.224)))
    p = V((-0.232, -0.111, 1.077))
    satchel(p, 0.064, 0.114, 0.123)
    for i in range(3):
        q = p + Y * (i - 1) * 0.068 - 0.063 * X
        line([q - 0.076 * Z, q + 0.061 * Z, q + 0.123 * Z + 0.042 * X], 0.0098, leather)
        medallion(q, -X, 0.0148, brass)
    if tess:
        for j in range(4):
            p = V((-0.149 + 0.02 * j, -0.214, 1.121))
            q = p + V((-0.123, 0, -0.442))
            rod(p, q, 0.0117, vary(reed), 1)
            for i in (0.046, 0.538, 0.976):
                ring(p.lerp(q, i), 0.013 * X, 0.013 * Y, 0.0041, brass, 12, 4)
            rod(p, V((-0.112, -0.166, 1.24)), 0.0046, leather)
    else:
        for i in range(6):
            p = V((0.184 + 0.011 * i, -0.173, 1.143))
            line(
                [
                    p + 0.057 * Z,
                    p + 0.018 * X - 0.007 * Y,
                    p - 0.032 * X + 0.019 * Y - 0.261 * Z,
                    p + 0.021 * X - 0.072 * Y - (0.309 + 0.029 * i) * Z,
                    p + 0.042 * X - 0.044 * Y - 0.171 * Z,
                    p + 0.057 * Z,
                ],
                0.0058,
                vary(reed),
                1,
                27,
                5,
            )
    hinge(
        "Tags",
        V((0.041, -0.168, 1.228)) if tess else V((-0.02, -0.203, 1.678)),
        "Body" if tess else "Spine",
    )
    if tess:
        for i in range(4):
            p = V(
                (
                    0.142 - 0.04 * i,
                    -0.216 - 0.019 * cos(i),
                    1.128 - 0.074 * sin(i * 2.18) ** 2,
                )
            )
            rod(V((0.081, -0.17, 1.219)), p, 0.0045, linen)
            oval(p, X * 0.03, Y * 0.011, Z * 0.047, vary(brown))
            ring(p + 0.034 * Z, 0.011 * X, 0.016 * Z, 0.0027, brass, 12, 4)
            for j in range(3):
                rod(
                    p - 0.013 * Y - 0.016 * X + j * 0.01 * Z,
                    p - 0.013 * Y + 0.011 * X + j * 0.01 * Z,
                    0.0013,
                    soot,
                    0,
                    1,
                    4,
                )
        satchel(V((0.201, -0.131, 1.142)), 0.063, 0.073, 0.117)
        for j in range(3):
            p = V((0.199, -0.211, 1.201 - 0.067 * j))
            medallion(p, -Y, 0.027)
        rod(V((0.256, -0.159, 0.964)), V((0.256, -0.159, 1.299)), 0.023, calf)
    else:
        for i in range(6):
            u = i % 2
            p = V((-0.074 + 0.051 * u, -0.247 - 0.016 * i, 1.537 - 0.063 * i))
            rod(V((-0.011, -0.209, 1.673)), p, 0.0048, vary(brown))
            oval(p, 0.029 * X, 0.016 * Y, 0.048 * Z, vary((0.11, 0.127, 0.131)))
            ring(p + 0.042 * Z, 0.011 * X, 0.016 * Z, 0.0037, brass, 12, 5)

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
        a = V((s * (0.229 if tess else 0.24), -0.006, 1.678))
        b = V((0.307, 0.019, 1.349)) if s == 1 else V((-0.316, 0.004, 1.352))
        if tess:
            c = V((0.379, -0.121, 1.089)) if s == 1 else V((-0.434, -0.241, 1.278))
        else:
            c = V((0.249, -0.337, 1.214)) if s == 1 else V((-0.313, -0.164, 1.692))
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

        upper = sleeve(a, b, 0.078 if tess else 0.085, grain)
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
        if tess:
            grip = (
                c + V((0.008, -0.056, -0.078))
                if s > 0
                else c + V((-0.006, -0.083, -0.032))
            )
        else:
            grip = (
                c + V((-0.034, -0.102, 0.019))
                if s > 0
                else c + V((-0.008, -0.092, 0.092))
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
            lambda u, v: shade(skin, 0.836 + 0.116 * cos(13 * v + 4 * u)),
            0,
            True,
        )
        for i in range(5):
            if i < 4:
                p = grip + (1.5 - i) * side * 0.023
                if s < 0 and not tess:
                    curl = 1 - 0.081 * i
                    path = [
                        p + V((x, -0.01 + 0.005 * i, z * curl))
                        for x, z in [
                            (0.014, 0.003),
                            (0.024, 0.024),
                            (0.051, 0.051),
                            (0.069, 0.066),
                            (0.078, 0.078),
                        ]
                    ]
                else:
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
                    mix(skin, flesh, 0.311),
                    0,
                    8,
                    5,
                )
            elif s < 0 and not tess:
                path = [
                    grip + V(p)
                    for p in [
                        (0.015, 0.047, 0.022),
                        (0.027, 0.043, 0.039),
                        (0.049, 0.033, 0.043),
                        (0.07, 0.016, 0.041),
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

    if tess:
        h = palms[-1] - 0.018 * Y
        hinge("Spade", h, "Hand.-1")
        rod(h - 0.063 * X, h + 0.063 * X, 0.0173, calf, 1, 4, 13)
        for s in (-1, 1):
            bead(h + 0.063 * s * X, 0.017, leather, 1)
        for s in (-1, 1):
            line(
                [
                    h + 0.058 * s * X,
                    h + 0.054 * s * X - 0.061 * Z,
                    h - 0.122 * Z,
                    h - 0.16 * Z,
                ],
                0.0093,
                steel,
                1,
                13,
                6,
            )
        lower = V((h.x, h.y, 0.151))
        rod(lower, h - 0.116 * Z, 0.019, calf, 1, 12, 13)
        rod(lower, lower + 0.281 * Z, 0.021, steel, 1, 8, 12)
        for z in (0.135, 0.144, 0.262):
            ring(lower + z * Z, 0.022 * X, 0.022 * Y, 0.0033, brass, 14, 5)

        def blade(u, v):
            w = (2 * v - 1) * (0.046 + 0.056 * u) * sin(pi * u * 0.61) ** 0.67
            return V(
                (
                    h.x + w,
                    h.y + 0.038 * sin(pi * v) - 0.051 * (1 - u),
                    0.014 + 0.313 * u + 0.019 * cos(2 * pi * v) * u,
                )
            )

        shell(
            18,
            25,
            blade,
            lambda u, v: shade(
                (0.066, 0.061, 0.049),
                0.822 + 0.195 * sin(17 * u + v) + 0.218 * cos(38 * v + u),
            ),
            1,
            True,
            0.451,
        )
        for s in (0, 1):
            line([blade(t / 18, s) for t in range(19)], 0.0038, steel, 1, 21, 5)
        rod(lower - 0.078 * Z, lower + 0.171 * Z, 0.013, steel)
        line(
            [
                lower - 0.078 * Z,
                blade(0.451, 0.5),
                blade(0.817, 0.5),
                lower + 0.211 * Z,
            ],
            0.0098,
            steel,
        )
        case = palms[1] - 0.014 * Z - 0.011 * Y
        hinge("Casket", case, "Hand.1")
        p = case - 0.196 * Z
        satchel(p, 0.152, 0.068, 0.128)
        line(
            [
                case - 0.079 * X - 0.078 * Z,
                case - 0.062 * X,
                case + 0.062 * X,
                case + 0.081 * X - 0.078 * Z,
            ],
            0.0117,
            brass,
            3,
            17,
            6,
        )
        for s in (-1, 1):
            for j in (-1, 1):
                q = p + s * 0.144 * X + j * 0.119 * Z
                oval(q, 0.019 * X, 0.064 * Y, 0.017 * Z, leather, 1, 13, 6)
                bead(q - 0.066 * Y, 0.0093, gilt, 3, 8)
                bead(q + 0.066 * Y, 0.0093, brass, 3, 8)
                rod(
                    q - 0.066 * Y, q - 0.066 * Y - 0.048 * j * Z, 0.0042, brass, 1, 2, 5
                )
                for k in (-1, 1):
                    bead(q + 0.061 * k * Y - 0.004 * s * X, 0.0059, brass, 3, 7)
                rod(q - 0.066 * Y, q + 0.066 * Y, 0.0088, brass)
                rod(q - 0.068 * Y, q - 0.068 * Y - 0.034 * s * X, 0.007, brass)
            rod(
                p + s * 0.133 * X - 0.114 * Z - 0.066 * Y,
                p + s * 0.133 * X + 0.116 * Z - 0.066 * Y,
                0.0042,
                calf,
            )
        for s in (-1, 1):
            rod(
                p - 0.142 * X - 0.069 * Y + s * 0.117 * Z,
                p + 0.142 * X - 0.069 * Y + s * 0.117 * Z,
                0.0061,
                calf,
            )
            rod(
                p - 0.144 * X + s * 0.098 * Z,
                p + 0.144 * X + s * 0.098 * Z,
                0.0032,
                leather,
            )
            stitches(
                lambda t: p - 0.07 * Y + s * 0.103 * Z + 0.251 * (t - 0.5) * X,
                21,
                0.00137,
                linen,
            )
        for s in (-1, 1):
            rod(
                case + 0.071 * s * X - 0.077 * Z,
                case + 0.066 * s * X - 0.098 * Z,
                0.0091,
                brass,
            )
        medallion(p - 0.069 * Y, -Y, 0.016)
        origin = V((0, 0, 0.025))
        for i in range(7):
            hinge("Cairn." + str(i), origin, None)
            for j in range(3):
                p = origin + V((rand(-0.098, 0.098), rand(-0.079, 0.079), 0))
                w = rand(0.041, 0.093)
                hgt = rand(0.08, 0.164) + 0.012 * i
                v = Z * hgt + X * rand(-0.037, 0.037)
                oval(
                    p + v,
                    w * X,
                    w * 0.79 * Y,
                    v,
                    lambda u, v: shade(coal, 0.873 + 0.196 * cos(9 * v + u)),
                    0,
                    9,
                    7,
                )
                rod(
                    p + v * 1.5 - w * 0.68 * Y - 0.024 * X,
                    p + v * 1.5 - w * 0.68 * Y + 0.024 * X,
                    0.0041,
                    wax,
                    4,
                    1,
                    5,
                )
                rod(
                    p + v * 1.2 - w * 0.79 * Y,
                    p + v * 1.72 - w * 0.68 * Y,
                    0.0037,
                    wax,
                    4,
                    1,
                    5,
                )
                for k in range(4):
                    q = p + V(
                        (rand(-0.132, 0.141), rand(-0.081, 0.081), rand(0.051, 0.256))
                    )
                    lozenge(q, 0.024 * X, 0.014 * Y, 0.019 * Z, vary(coat))
    else:
        hand = palms[-1]
        hinge("Conch", hand, "Hand.-1")
        center = hand + V((0.121, 0.081, 0.048))
        a = V((0.768, 0.641, 0))
        b = V((-0.641, 0.768, 0))

        def coil(t):
            theta = 1.11 + tau * 1.67 * t
            r = 0.103 * (1 - 0.73 * t)
            return center + r * (a * cos(theta) + Z * sin(theta)) + 0.037 * b * t

        pipe(
            coil,
            lambda t: 0.061 * (1 - 0.791 * t),
            lambda u, v: shade(
                (0.093, 0.074, 0.042),
                0.893 + 0.142 * sin(124 * u + 4 * v) + 0.162 * cos(11 * v),
            ),
            1,
            92,
            19,
        )
        for k in range(40):
            t = k / 40
            n = (coil(t + 0.001) - coil(t)).normalized()
            x = n.cross(b).normalized()
            y = x.cross(n).normalized()
            r = 0.061 * (1 - 0.791 * t)
            ring(coil(t), r * x, r * y, 0.0027, vary(linen), 17, 4)
            if not k:
                oval(coil(0), r * x, r * y, 0.002 * n, soot, 0, 18, 6)
        palm = palms[1] - 0.019 * Y
        hinge("Basin", palm, "Hand.1")
        bowl = palm - 0.161 * X

        def vessel(u, v):
            r = 0.03 + 0.136 * sin(pi * u * 0.472)
            return bowl + V((r * sin(tau * v), -r * cos(tau * v), -0.082 + 0.084 * u))

        shell(39, 17, vessel, chased, 3, False, 0.261)
        for j in (0.138, 0.812, 0.98):
            trim(lambda t: vessel(j, t), 0.0058, brass, 39)
        oval(
            bowl - 0.019 * Z,
            0.157 * X,
            0.157 * Y,
            0.004 * Z,
            (0.029, 0.057, 0.071),
            2,
            31,
            7,
        )
        ring(bowl - 0.014 * Z, 0.057 * X, 0.057 * Y, 0.0024, (0.16, 0.343, 0.41), 23, 5)
        origin = bowl
        for i in range(9):
            hinge("Current." + str(i), origin, None)
            r = 0.146 + 0.016 * i
            for j in range(3):

                def swirl(t):
                    a = tau * (t * 0.31 + j / 3)
                    return (
                        origin
                        + r * (cos(a) * X + 0.843 * sin(a) * Z)
                        + 0.084 * sin(a * 3) * Y
                    )

                pipe(
                    swirl,
                    lambda t: 0.012 + 0.023 * sin(pi * t),
                    (0.156, 0.423, 0.522),
                    2,
                    13,
                    5,
                )
                trim(swirl, 0.0153, steel, 13)
                for k in range(4):
                    p = swirl(k * 0.273) + V(
                        (rand(-0.078, 0.078), rand(-0.059, 0.059), rand(-0.079, 0.079))
                    )
                    oval(p, 0.012 * X, 0.043 * Y, 0.012 * Z, ivory, 4, 6, 3)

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
                (0.142, 0.691, 1, 1) if not tess else (0.473, 0.854, 0.516, 1)
            )
            shader.inputs["Emission Strength"].default_value = 1.482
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
        draw = attack * (pulse(8, 17, 22, 33) if tess else pulse(7, 20, 25, 39))
        plant = attack * (pulse(15, 31, 45, 65) if tess else pulse(20, 39, 54, 77))
        strike = attack * (pulse(22, 31, 42, 58) if tess else pulse(22, 36, 49, 62))
        settle = attack * (pulse(46, 56, 59, 71) if tess else pulse(49, 64, 68, 80))
        win = action == "Victory"
        survey = win * pulse(2, 22, 55, 76)
        decree = win * pulse(24, 42, 53, 74)
        recoil = (action == "Hit") * pulse(0, 6, 8, 21)
        fall = beat("Yield", 0.01, 0.713)
        bow = beat("Yield", 0.33, 0.984)
        q = Q(Z, 0.073 * walk + 0.137 * draw - 0.216 * strike) @ Q(
            X, 0.059 * plant + 0.082 * fall
        )
        sq = Q(
            X,
            0.121 * plant
            + (0.181 if tess else 0.097) * strike
            - 0.108 * draw
            - 0.149 * decree
            + 0.399 * bow
            - 0.229 * recoil
            - 0.024 * idle,
        ) @ Q(
            Z,
            -0.138 * walk
            + (0.312 if tess else -0.213) * strike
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
                - 0.324 * plant
                - 0.181 * strike
                - 0.264 * draw
                - 0.233 * weigh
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
                -0.151 * walk
                - 0.133 * draw
                - 0.221 * strike
                - (0.814 if tess else 0.211) * fall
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
                        -(0.367 if tess else 0.296) * plant - 0.293 * fall
                        if lead
                        else 0.273 * fall
                    ),
                    0.126 * max(0, s * walk) ** 2
                    + (
                        0.132
                        * attack
                        * (
                            (
                                pulse(15, 22, 24, 31) + pulse(45, 52, 55, 65)
                                if tess
                                else pulse(20, 28, 31, 39) + pulse(54, 63, 67, 77)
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
            if tess and s < 0:
                # Straight lift into a planted stamp. A short pause carries
                # the burial stones forward after the hand has stopped moving.
                goal = wrist + V(
                    (
                        -0.019 * walk - 0.074 * draw,
                        -0.073 * walk - 0.029 * idle - 0.109 * survey - 0.131 * draw,
                        0.119 * max(0, walk)
                        + 0.019 * abs(idle)
                        + 0.247 * draw
                        + 0.066 * weigh
                        + 0.139 * survey
                        + 0.121 * recoil,
                    )
                )
                goal = goal.lerp(
                    V((-0.372, -0.667, 1.278)), attack * pulse(22, 31, 46, 63)
                )
                orient = Q(
                    X,
                    -0.194 * walk
                    + 0.086 * attack * pulse(7, 16, 20, 29)
                    - 0.379 * bow
                    - 0.149 * decree,
                ) @ Q(Y, -0.216 * attack * pulse(8, 17, 21, 30))
            elif tess:
                goal = home + V(
                    (
                        0.061 + 0.047 * recoil,
                        -0.082 - 0.149 * walk - 0.024 * idle,
                        0.029 * idle + 0.096 * recoil + 0.076 * step + 0.253 * bow,
                    )
                )
                goal = goal.lerp(V((0.501, -0.349, 1.03)), weigh)
                goal = goal.lerp(V((0.481, -0.389, 1.192)), draw)
                goal = goal.lerp(V((0.521, 0.057, 1.223)), strike)
                goal = goal.lerp(V((0.391, -0.496, 1.217)), settle)
                goal = goal.lerp(V((0.267, -0.481, 1.28 + 0.211 * decree)), survey)
                orient = Q(
                    X,
                    0.424 * walk
                    - 0.761 * draw
                    + 0.672 * strike
                    - 0.231 * settle
                    + 0.248 * decree
                    - 0.312 * recoil,
                ) @ Q(Y, 0.138 * wave - 0.176 * strike + 0.122 * idle)
            elif s < 0:
                goal = home + q @ sq @ V(
                    (
                        0.048 - 0.022 * idle - 0.136 * recoil - 0.176 * settle,
                        -0.033 - 0.076 * survey - 0.053 * bow + 0.026 * walk,
                        0.057
                        - 0.139 * recoil
                        - 0.266 * settle
                        + 0.051 * draw
                        - 0.346 * survey
                        + 0.276 * decree,
                    )
                )
                orient = (
                    q
                    @ sq
                    @ Q(
                        X, -0.13 * idle + 0.231 * draw - 0.279 * survey - 0.262 * recoil
                    )
                    @ Q(Z, 0.134 * strike - 0.116 * walk)
                )
            else:
                goal = home + V(
                    (
                        0.031,
                        -0.092 - 0.044 * walk - 0.016 * idle,
                        0.021 * idle + 0.054 * recoil + 0.071 * step + 0.068 * bow,
                    )
                )
                goal = goal.lerp(V((0.312, -0.496, 1.388)), draw)
                goal = goal.lerp(V((0.278, -0.873, 1.396)), strike)
                goal = goal.lerp(V((0.404, -0.37, 1.161)), settle)
                goal = goal.lerp(V((0.268, -0.517, 1.419 + 0.263 * decree)), survey)
                orient = Q(
                    X, -0.062 * walk - 0.187 * draw + 0.782 * strike - 0.226 * survey
                ) @ Q(Y, 0.059 * idle - 0.076 * walk - 0.372 * strike)
            actual = reach(
                arms[s],
                "Sleeve.",
                "Forearm.",
                "Hand.",
                goal,
                orient,
                0.688 * s * X - Z + 0.431 * Y,
                True,
            )
            if not tess and s > 0:
                release = actual + orient @ (origin - wrist)
            for j in range(5):
                bend = (
                    0.036 * idle
                    + 0.047 * walk
                    - 0.048 * strike
                    + 0.079 * recoil
                    + 0.081 * bow
                ) * (1 - 0.109 * j)
                if not tess and s < 0:
                    bend += 0.073 * draw * sin(j * 1.324 + f * t)
                key(f"Finger.{h}.{j}", Q(Y, s * bend))
        for i in range(7 if tess else 9):
            if tess:
                prop = "Cairn." + str(i)
                hit = 32 + 2 * i
                visible = attack * pulse(hit - 5, hit, hit + 1, hit + 11)
                loc = origin + V(
                    (
                        0.09 * sin(pi * i / 2),
                        -0.744 - 0.192 * i,
                        0.037 * visible * sin(pi * visible),
                    )
                )
                turn = Q(Z, i * 0.674 + 0.138 * visible)
                size = 0.0001 + visible
            else:
                prop = "Current." + str(i)
                u = attack * pulse(27 + i * 1.71, 44 + i, 55 + i, 66 + i)
                visible = attack * pulse(27 + i * 1.71, 32 + i * 1.71, 48 + i, 53 + i)
                target = V(
                    (
                        0.096 * sin(pi * i * 0.75),
                        -2.194 + 0.074 * (8 - i),
                        0.749 + 0.063 * cos(0.5 * pi * i),
                    )
                )
                loc = release.lerp(target, u) + V(
                    (0.096 * sin(u * tau), 0, 0.134 * sin(pi * u))
                )
                turn = Q(Y, 0.617 * i + 5.467 * u) @ Q(X, -0.312 * sin(pi * u))
                size = 0.0001 + visible * (0.167 + 0.833 * u)
            key(prop, turn, loc - origin)
            b = rig.pose.bones[prop]
            b.scale = (size,) * 3
            b.keyframe_insert("scale", frame=round(f * t))

    bake(rig, durations, pose)
