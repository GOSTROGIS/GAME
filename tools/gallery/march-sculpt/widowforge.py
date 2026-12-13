"""Cinderward. Tarn Widow, keeper of the forge and Mera Bolt, salvage engineer."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z


def build(title, original_sha, painting, paint_sha, durations):
    tarn = title == "Tarn Widow"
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
    rng = random.Random(97702 if tarn else 4338)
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
        # The keeper lifts her chin. Project with a shallower eye / chin interval.
        if tarn:
            xp = 555.1 - 0.32 * abs(x) - 0.023 * z + 5.9 * g(x, z + 89, 46, 32)
            yp = 138.1 - 0.281 * z - 0.021 * abs(x)
        else:
            xp = 546.1 - 0.313 * abs(x) - 0.048 * z + 4.3 * g(x, z + 91, 39, 36)
            yp = 168.4 - 0.326 * z - 0.008 * abs(x)
        i, j = int(xp), int(yp)
        sampled = tuple(
            (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
            + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i))
            * (yp - j)
        )
        # Preserve the warm cheek to temple contrast of Mera's portrait
        # under neutral studio fill and the cooler courtyard lighting.
        if tarn:
            return sampled
        return sampled[0] * 1.14, sampled[1] * 0.711, sampled[2] * 0.563

    mm = 0.000465 if tarn else 0.000469

    def pt(x, y, z):
        return head + mm * V((x, y, z))

    skin = (0.196, 0.116, 0.067) if tarn else (0.212, 0.081, 0.039)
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
    if tarn:
        profiles = [
            (-281, 1, -170, 0.1),
            (-270, 64, -141, 76),
            (-242, 108, -111, 117),
            (-207, 147, -65, 146),
            (-173, 157, -39, 171),
            (-121, 174, -18, 191),
            (-79, 198, -3, 211),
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
        f = -22 * g(x - 113, z + 62, 56, 42) + (11 if tarn else 1) * g(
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
        f += (6 if tarn else 2) * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
        f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
        f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
        f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
            x - 154, z - 11 + 0.211 * (x - 143), 29, 4
        )
        f -= 8 * g(x, z + 243, 69, 18)
        for k in range(3):
            f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
        if tarn:
            f -= 6 * g(x, z + 86, 39, 47) + 9 * g(x - 74, z - 39, 52, 19)
            f += (
                6 * g(x - 137, z + 105, 56, 69)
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
                4 * g(x - 71, z + 5, 47, 24)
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
            shade(pigment(x, z), 0.396 if tarn else 0.411),
            exposed,
        )

    bind("Head")
    first = len(points)
    shell(149, 127, skinpoint, complexion, 0, False, 0.051)
    for s in (-1, 1):

        def aperture(u, v):
            x = 33 + 95 * u
            z = (
                (12 if tarn else 9) * u
                - 8
                + sin(pi * u) * (-11 + (28 if tarn else 31) * v)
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
            z = (29 if tarn else 36) + 16 * sin(j * pi / 18) + 4 * s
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
        x = (128 if tarn else 151) * (u - 0.5)
        z = (
            -171
            - (11 if tarn else 6) * abs(2 * u - 1) ** 2
            + sin(pi * u)
            * (((15 if tarn else 19) if k else -21) * v + 2.46 * cos(5 * pi * u) * v)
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
    if tarn:
        for s in (-1, 1):
            for i in range(4):
                strand(
                    [
                        facepos(
                            s * (104 + 8 * j), -16 - 5 * i + j * (4 - 1.6 * i), 1.29
                        )
                        for j in range(7)
                    ],
                    0.00047,
                    shade(skin, 0.48),
                    14,
                    4,
                )
            strand(
                [
                    facepos(s * x, z, 1.21)
                    for x, z in [(126, -198), (109, -208), (98, -222)]
                ],
                0.00077,
                shade(skin, 0.41),
                9,
                4,
            )
            ear = pt(s * 193, -5, -69)
            ring(
                ear + 0.013 * s * X - 0.029 * Z,
                0.0047 * X,
                0.012 * Z,
                0.00181,
                brass,
                15,
                5,
            )
        for i in range(2):
            strand(
                [
                    facepos(
                        j * 9,
                        76 + 17 * i + 0.0012 * (j * 9) ** 2 + 2.18 * sin(j / 2),
                        1.34,
                    )
                    for j in range(-11, 12)
                ],
                0.00055,
                shade(flesh, 0.42),
                22,
                4,
            )
    else:
        for i in range(31):
            x = rand(-141, -49)
            z = rand(-134, -39)
            bead(facepos(x, z, 1), rand(0.00043, 0.00108), shade(skin, 0.35), 0, 4)
        bead(facepos(-43, -116, 1.29), 0.00153, shade(skin, 0.29), 0, 7)
    hair = (0.021, 0.018, 0.016) if tarn else (0.0057, 0.0033, 0.0021)
    shine = (0.093, 0.078, 0.061) if tarn else (0.026, 0.014, 0.007)

    def cap(a, t):
        # Match the crown to the actual cranial profile at every level.
        k = cos(a)
        edge = 13 + 173 * k - 49 * k * k + 18 * cos(4 * a) - 21 * sin(2 * a)
        if tarn:
            edge -= 21
        else:
            # Raised, short hairline. The temple recedes over the ear.
            edge = 18 + 141 * k - 22 * k * k + 6 * cos(4 * a) + 3 * sin(7 * a)
            edge += 23 * exp(-(((abs(a) - 0.87) / 0.32) ** 2))
        z = 283 + (edge - 283) * t**1.91
        w, y, d = section(z)
        x = w * sin(a)
        depth = (
            y
            - d * k * max(0.0001, abs(k)) ** (-0.214)
            + feature(x, z) * fade(k, 0.183, 0.762)
        )
        p = pt(x, depth, z)
        return p.lerp(head, -(0.078 if tarn else 0.034))

    shell(
        64,
        26,
        lambda u, v: cap(tau * v, u),
        lambda u, v: shade(hair, 0.871 + 0.278 * cos(81 * v + 7 * u)),
        0,
        True,
    )
    if tarn:
        for s in (-1, 1):
            for j in range(71):
                f = j / 70
                a = 0.026 + f * 0.991
                ps = []
                for k in range(19):
                    t = k / 18
                    b = t * pi * 1.201 - 0.741 + f * 0.296
                    angle = (
                        s * (a + 0.414 * sin(pi * t) + 0.057 * sin(19 * t + f * 4))
                        + 0.153
                    )
                    p = pt(
                        223 * sin(angle),
                        23 + 274 * sin(b) * cos(angle),
                        325 * cos(b) * cos(angle),
                    )
                    ps.append(p.lerp(head, -rand(0.011, 0.038)))
                strand(ps, rand(0.0057, 0.0113), vary(hair), 18, 5)
                strand(
                    [p.lerp(head, -0.071) for p in ps],
                    rand(0.00081, 0.00172),
                    vary(shine, 0.716),
                    19,
                    4,
                )
            for j in range(35):
                f = j / 34
                path = [
                    (26, -189, 194),
                    (65, -233, 201),
                    (109, -217, 172),
                    (154, -181, 101),
                    (183, -101, 42),
                    (206, -31, 23),
                    (218, 57, -11),
                    (187, 127, -48),
                    (93, 232, -116),
                ]
                ps = [
                    pt(
                        s * (x + rand(-9, 9) + 16 * f),
                        y + rand(-8, 8) + 32 * f,
                        z + rand(-11, 11) + 76 * f,
                    )
                    for x, y, z in path
                ]
                strand(ps, rand(0.0023, 0.0078), vary(hair), 18, 5)
                strand(
                    [p.lerp(head, -0.047) for p in ps],
                    0.00128,
                    vary(shine, 0.66),
                    18,
                    4,
                )
            for j in range(6):
                strand(
                    [
                        pt(
                            s * (182 + 18 * sin(t * 11 + j) + 26 * t),
                            -116 + 77 * t,
                            119 - 363 * t + 23 * sin(t * 12),
                        )
                        for t in [k / 18 for k in range(19)]
                    ],
                    0.00113,
                    hair,
                    23,
                    4,
                )
            # Temple wisps run across the join between parting and chignon.
            for j in range(21):
                f = j / 20
                ps = [
                    pt(
                        s * (x + rand(-9, 9)),
                        y + 33 * f + rand(-8, 8),
                        z + 47 * f + rand(-9, 9),
                    )
                    for x, y, z in [
                        (27, -193, 207),
                        (82, -189, 213),
                        (143, -164, 175),
                        (181, -147, 137),
                        (199, -81, 91),
                        (214, -2, 66),
                        (208, 57, 28),
                        (173, 137, -43),
                        (97, 202, -106),
                    ]
                ]
                strand(ps, rand(0.0047, 0.0092), vary(hair), 17, 5)
                strand(
                    [p.lerp(head, -0.04) for p in ps],
                    0.00127,
                    vary(shine, 0.684),
                    16,
                    4,
                )
            for i in range(13):
                f = i / 12
                ps = [
                    pt(s * (x + rand(-8, 8)), y + rand(-9, 9), z + 41 * f + rand(-6, 6))
                    for x, y, z in [
                        (7, -176, 204),
                        (19, -202, 201),
                        (63, -211, 184),
                        (96, -203, 153),
                        (147, -177, 111),
                        (187, -111, 77),
                        (197, -64, 28),
                    ]
                ]
                strand(ps, 0.0047, vary(hair), 13, 4)
                strand(
                    [p.lerp(head, -0.044) for p in ps],
                    0.00139,
                    vary(shine, 0.56),
                    13,
                    4,
                )
        knot = pt(-31, 263, -116)
        oval(knot, 0.091 * X, 0.071 * Y, 0.086 * Z, hair, 0, 21, 14)
        for j in range(58):
            a = tau * j / 58
            ps = [
                knot
                + V(
                    (
                        0.092 * sin(a + 2 * t) * sin(pi * t),
                        0.078 * cos(pi * t),
                        0.093 * cos(a + 2 * t) * sin(pi * t),
                    )
                )
                for t in [i / 14 for i in range(15)]
            ]
            strand(ps, rand(0.0041, 0.0111), vary(hair), 16, 5)
            strand(
                [p.lerp(knot, -0.111) for p in ps], 0.00141, vary(shine, 0.72), 14, 4
            )
    else:
        # Short curls lie close over the crown. Each arc turns in the
        # tangent plane of the head to prevent dark gaps along the hairline.
        for i in range(1854):
            a = rand(-pi, pi)
            u = rand(0.011, 1.007) ** 0.694
            center = cap(a, u)
            n = (center - head).normalized()
            x = n.orthogonal().normalized()
            y = n.cross(x)
            theta = rand(-pi, pi)
            radius = rand(0.0021, 0.0052)
            lift = rand(0.0017, 0.0051) * (1 - 0.336 * u)
            ps = []
            for j in range(8):
                t = j / 7
                angle = theta + 3.9 * t
                ps.append(
                    center
                    + radius * (x * cos(angle) + y * sin(angle))
                    + lift * sin(pi * t) * n
                )
            strand(
                ps,
                rand(0.0011, 0.0024),
                vary(shine, 0.61) if i % 9 == 0 else vary(hair),
                7,
                4,
            )
        for s in (-1, 1):
            for i in range(17):
                ps = [
                    pt(
                        s * (174 + 14 * t + rand(-4, 4)),
                        -109 + 2 * i + 13 * t,
                        86 - 123 * t + rand(-13, 9),
                    )
                    for t in [k / 8 for k in range(9)]
                ]
                strand(ps, 0.00179, hair, 9, 4)
    turn = (
        Q(Z, 0.297 if tarn else 0.227)
        @ Q(Y, 0.038 if tarn else 0.012)
        @ Q(X, -0.163 if tarn else -0.029)
    )
    for j in range(first, len(points)):
        points[j] = head + turn @ (points[j] - head)

    # Slit undercoats and an asymmetric hem. The two front falls and two back pleats
    # are cut free at the waist so that each knee can clear its own panel.
    calf = (0.066, 0.034, 0.017)
    coat = (0.021, 0.016, 0.013) if tarn else (0.014, 0.014, 0.012)
    leather = (0.036, 0.024, 0.016)

    def oily(u, v):
        return shade(
            leather,
            0.978
            + 0.231 * sin(52 * u - 12 * v)
            + 0.247 * cos(53 * v + 11 * u)
            + 0.149 * sin(75 * u - 62 * v),
        )

    length_skirt = 0.994 if tarn else 0.583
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
            (0, 0, 1.659, 0.212 if tarn else 0.239, 0.154),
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
            (0.016, 0.012, 0.01) if tarn else (0.071, 0.011, 0.006),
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
                    (0.149, 0.133, 1.842),
                    (0.147, 0.011, 1.844 if tarn else 1.787),
                    (0.134, -0.121, 1.783 if tarn else 1.755),
                    (0.089, -0.168, 1.616),
                    (0.072, -0.163, 1.461),
                    (0.116, -0.154, 1.292),
                ]
            ]
            return spline(ps, u) + (v - 0.5) * V(
                (s * (0.071 + 0.054 * sin(u * pi)), -0.029, 0.051)
            )

        if tarn:
            shell(9, 34, lapel, grain, 0, s > 0, 0.31)
            for i in (0, 1):
                trim(lambda t: lapel(t, i), 0.0043, leather, 31)
            stitches(lambda t: lapel(t, 0.928), 33, 0.0015, brown)
            trim(lambda t: lapel(0.517 * t, 0.104), 0.011, (0.087, 0.016, 0.009), 22)
        else:

            def hem(u, v):
                q = lapel(0.664 * u, v)
                return q + V((-s * 0.037 * u, -0.023 * u, -0.042 - 0.099 * u))

            shell(9, 26, hem, oily, 1, s > 0, 0.423)
            trim(lambda t: hem(t, 0), 0.006, calf, 26)
    glove = (0.018, 0.013, 0.011)
    ember = (0.081, 0.013, 0.006)
    iron = (0.066, 0.058, 0.05)
    copper = (0.257, 0.084, 0.026)

    def ironwork(u, v):
        return shade(
            mix(iron, burn, 0.084 + 0.078 * cos(18 * v + 11 * u)),
            0.917
            + 0.154 * cos(57 * u - v)
            + 0.23 * sin(38 * v + 2 * u)
            + 0.169 * cos(123 * v - 24 * u),
        )

    def worn(u, v):
        return shade(
            (0.019, 0.015, 0.012) if tarn else (0.048, 0.029, 0.016),
            0.831
            + 0.113 * cos(38 * v + sin(12 * u))
            + 0.126 * sin(63 * v - 3 * u)
            - 0.077 * u**4,
        )

    if tarn:

        def collarwall(u, v):
            a = 0.849 + v * (tau - 1.698)
            r = 0.146 + 0.021 * u + 0.009 * cos(4 * a - u)
            return V(
                (
                    r * sin(a),
                    -0.013 - r * cos(a),
                    1.753 + 0.134 * u - 0.046 * cos(a) + 0.013 * sin(3 * a + u),
                )
            )

        shell(44, 13, collarwall, grain, 0, False, 0.32)
        trim(lambda t: collarwall(1, t), 0.0059, iron, 44)
        stitches(lambda t: collarwall(0.943, t), 33, 0.00161, brown)
        for i in range(6):

            def brace(u, v):
                a = tau * v
                r = 0.198 - 0.007 * i + 0.006 * u
                return V(
                    (
                        r * sin(a),
                        -(r - 0.024) * cos(a) - 0.011,
                        1.188
                        + 0.045 * i
                        + 0.053 * u
                        + 0.014 * sin(3 * a)
                        + 0.006 * cos(a * i),
                    )
                )

            shell(44, 6, brace, worn, 1, False, 0.36)
            trim(lambda v: brace(1, v), 0.0051, iron, 42)
            studs(lambda t: brace(0.738, t), 15, 0.0041, brass)
            ring(
                brace(0.53, 0.028) - 0.003 * Y,
                0.031 * X + 0.016 * Z,
                0.029 * X - 0.018 * Z,
                0.0033,
                brass,
                4,
                4,
            )
    else:
        for s in (-1, 1):

            def bib(u, v):
                a = s * (0.092 + 0.271 * u + (1.498 - 0.816 * u) * v)
                return V(
                    (
                        (0.183 + 0.039 * u) * sin(a),
                        -(0.177 + 0.01 * u + 0.006 * sin(13 * a + 5 * u)) * cos(a)
                        - 0.01,
                        1.226 + 0.454 * u - 0.021 * cos(3 * a),
                    )
                )

            shell(25, 27, bib, worn, 1, s > 0, 0.49)
            trim(lambda v: bib(1, v), 0.0043, leather, 27)
            trim(lambda u: bib(u, 0), 0.0037, calf, 22)
            stitches(lambda u: bib(u, 0.049), 33, 0.00153, brown)
            studs(lambda u: bib(u, 0.23), 6, 0.0063, brass)

        def facing(u, v):
            a = (v - 0.5) * 0.548
            return V(
                (
                    0.228 * sin(a),
                    -0.165 + 0.004 * sin(a * 26 + 6 * u) + 0.013 * u,
                    1.22 + 0.405 * u - 0.133 * u * abs(a),
                )
            )

        shell(
            17,
            21,
            facing,
            lambda u, v: shade(ember, 0.681 + 0.196 * sin(23 * v + u)),
            0,
            False,
            0.314,
        )
    for s in (-1, 1):
        hinge("Cape." + str(s), V((s * 0.147, 0.011, 1.708)), "Spine")
        if tarn:

            def plate(u, v):
                t = pi * v
                return V(
                    (
                        s
                        * (
                            0.138
                            + 0.026 * u
                            + (0.051 + 0.147 * sin(pi * u * 0.512)) * sin(t)
                        ),
                        0.013 - (0.116 + 0.073 * u) * cos(t),
                        1.769 - 0.139 * u + 0.041 * sin(t) - 0.026 * cos(t),
                    )
                )

            shell(34, 18, plate, ironwork, 3, s > 0, 0.287)
            for i in (0, 1):
                trim(lambda v: plate(i, v), 0.0044, iron, 29)
            for i in (0, 0.411, 0.727):
                trim(lambda u: plate(u, i), 0.0036, iron, 19)
            studs(lambda t: plate(0.926, t), 11, 0.0064, steel)

            def tails(u, v):
                return V(
                    (
                        s * (0.021 + (0.201 + 0.122 * u) * v),
                        0.141
                        + 0.067 * u
                        + 0.035 * sin(8 * v + u)
                        + 0.031 * sin(4 * v - 2 * u),
                        1.761 - 0.441 * u - 0.067 * v,
                    )
                )

            shell(23, 18, tails, grain, 0, s < 0, 0.346)
            trim(lambda u: tails(u, 0), 0.0052, leather, 21)
            trim(lambda v: tails(1, v), 0.0047, iron, 24)
            stitches(lambda v: tails(0.949, v), 27, 0.00163, brown)
        else:

            def shoulder(u, v):
                path = [
                    V((s * x, y, z))
                    for x, y, z in [
                        (0.13, 0.115, 1.192),
                        (0.084, 0.182, 1.419),
                        (0.171, 0.141, 1.679),
                        (0.161, 0.029, 1.791),
                        (0.148, -0.112, 1.756),
                        (0.131, -0.169, 1.644),
                        (0.121, -0.159, 1.559),
                    ]
                ]
                return spline(path, u) + (v - 0.5) * V((0.057, 0, 0.011))

            shell(6, 39, shoulder, hide, 1, True, 0.36)
            for v in (0, 1):
                trim(lambda t: shoulder(t, v), 0.0031, leather, 39)
                stitches(lambda t: shoulder(t, 0.091 + v * 0.801), 49, 0.0012, brown)
            ring(
                shoulder(0.817, 0.5) - 0.006 * Y,
                0.034 * X + 0.019 * Z,
                0.034 * X - 0.019 * Z,
                0.0053,
                brass,
                4,
                5,
            )
            medallion(shoulder(0.927, 0.5), -Y, 0.012)
    bind("Spine")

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
                    else (0.427 + 1.181 * v if tarn else 0.118 + 1.479 * v)
                )
                r = (0.01 + 0.021 * u) * (
                    0.429 * sin(14 * a + u * 4) + 0.251 * cos(27 * a - 3 * u)
                )
                return V(
                    (
                        (0.186 + (0.161 if tarn else 0.186) * u + r) * sin(a),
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
                    return panel(u, 0.391 * v) + V(
                        (
                            s * (0.024 * v - 0.051),
                            -0.014 - 0.009 * sin(11 * v - 3 * u),
                            u * (0.043 if tarn else 0.102),
                        )
                    )

                shell(
                    22,
                    26,
                    facing,
                    lambda u, v: shade(ember, 0.783 + 0.227 * sin(31 * v + 4 * u)),
                    0,
                    s > 0,
                    0.476,
                )
                trim(lambda v: facing(1, v), 0.0033, calf, 29)

                def tab(u, v):
                    return panel(u, 0.641 * v) + V(
                        (
                            -s * 0.029,
                            -0.034 - 0.012 * sin(9 * v - 4 * u),
                            u * (0.142 + 0.048 * v if tarn else 0.039 - 0.027 * v),
                        )
                    )

                shell(28, 24, tab, grain if tarn else worn, 1, s > 0, 0.419)
                for v in (0, 1):
                    trim(lambda u: tab(u, v), 0.0046, leather, 26)
                    stitches(lambda u: tab(u, 0.013 + 0.96 * v), 41, 0.00139, brown)
                trim(lambda t: tab(1, t), 0.005, calf, 23)
                if not tarn:
                    studs(lambda t: tab(0.941, t), 9, 0.004, brass)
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

    def block(p, x, y, z, c, surf=3):
        def slab(u, v):
            def sq(a):
                return (1 if a > 0 else -1) * abs(a) ** 0.228

            d = sin(pi * u) ** 0.226
            return (
                p
                + (sq(sin(tau * v)) * x - sq(cos(tau * v)) * y) * d
                - z * sq(cos(pi * u))
            )

        shell(16, 8, slab, c, surf, x.cross(y).dot(z) < 0, 0.326)

    hinge("Bag", V((0.164, -0.117, 1.218)))
    if tarn:
        q = V((0.194, -0.218, 1.034))
        satchel(q, 0.106, 0.048, 0.173)
        for i in range(6):
            p = q + 0.101 * (i % 2 - 0.5) * X + 0.102 * (i // 2 - 1) * Z - 0.053 * Y
            block(p, 0.047 * X, 0.009 * Y, 0.048 * Z, ironwork)
            ring(
                p - 0.012 * Y,
                0.038 * X + 0.038 * Z,
                0.038 * X - 0.038 * Z,
                0.003,
                iron,
                4,
                5,
            )
            for j in (-1, 1):
                bead(p - 0.014 * Y + j * 0.031 * Z, 0.0047, brass, 3, 6)
        for i in range(2):
            p = q - 0.064 * X - 0.106 * Y - (0.173 + 0.159 * i) * Z
            block(p, 0.059 * X, 0.011 * Y, 0.078 * Z, (0.192, 0.128, 0.073), 0)
            rod(p - 0.014 * Y - 0.075 * Z, p - 0.014 * Y + 0.077 * Z, 0.0032, calf)
            rod(p - 0.014 * Y - 0.061 * X, p - 0.014 * Y + 0.061 * X, 0.0032, calf)
            bead(p - 0.018 * Y, 0.012, ember)
        rod(
            q - 0.061 * X - 0.048 * Y + 0.078 * Z,
            q - 0.064 * X - 0.105 * Y - 0.314 * Z,
            0.0046,
            leather,
        )
        q = V((0.028, -0.204, 1.071))
        loft(
            [
                row(q + z * Z, r, r)
                for z, r in [
                    (-0.093, 0.001),
                    (-0.082, 0.042),
                    (-0.017, 0.046),
                    (0.039, 0.018),
                    (0.074, 0.019),
                ]
            ],
            ironwork,
            3,
            18,
            19,
        )
        ring(q + 0.064 * Z, 0.019 * X, 0.019 * Y, 0.0049, brass, 14)
        rod(q + 0.071 * Z, q + 0.096 * Z, 0.016, calf)
        ring(q + 0.109 * Z, 0.024 * X, 0.028 * Z, 0.0047, brass, 14)
    else:
        p = V((0.347, 0.027, 0.687))
        for j in (-1, 1):
            line(
                [
                    p + 0.117 * j * Y + 0.121 * Z,
                    p + 0.138 * j * Y + 0.228 * Z,
                    p - 0.057 * X + 0.121 * j * Y + 0.449 * Z,
                    p - 0.199 * X + 0.108 * j * Y + 0.538 * Z,
                ],
                0.013,
                leather,
            )
        block(p, 0.079 * X, 0.139 * Y, 0.169 * Z, worn, 1)
        for j in (-1, 1):
            ring(
                p + 0.138 * j * Z,
                0.081 * X + 0.131 * Y,
                0.081 * X - 0.131 * Y,
                0.0063,
                brass,
                4,
                5,
            )
            for k in (-1, 1):
                rod(
                    p + 0.08 * j * X + 0.129 * k * Y - 0.153 * Z,
                    p + 0.08 * j * X + 0.129 * k * Y + 0.153 * Z,
                    0.0062,
                    iron,
                    3,
                )
                bead(p + 0.081 * j * X + 0.129 * k * Y + 0.139 * Z, 0.0091, brass, 3, 7)
        p = V((0.076, -0.212, 1.101))
        ring(p + 0.083 * Z, 0.029 * X, 0.029 * Z, 0.0054, brass, 17)
        oval(p, 0.039 * X, 0.021 * Y, 0.064 * Z, calf)
        medallion(p - 0.021 * Y, -Y, 0.0193)
        rod(p - 0.037 * Z, p - 0.219 * Z, 0.0058, brass, 3)
        lozenge(p - 0.228 * Z, 0.027 * X, 0.027 * Y, 0.067 * Z, brass)
        for i in range(12):
            c = p + 0.092 * X - 0.031 * Y + 0.088 * Z - 0.027 * i * Z
            ring(c, 0.013 * (X if i % 2 else Y), 0.019 * Z, 0.0036, iron, 10, 4)
    hinge("Tags", V((-0.128, -0.141, 1.219)))
    if tarn:
        q = V((-0.149, -0.236, 1.068))
        rod(q + 0.059 * Z, q + 0.108 * Y + 0.148 * Z, 0.013, leather)
        ring(q, 0.061 * X, 0.064 * Z, 0.0084, brass, 23, 6)
        for i in range(7):
            p = (
                q
                + 0.036 * (i - 3) * X
                - (0.067 + 0.017 * i) * Y
                - (0.067 + 0.051 * cos(i * 2.82) ** 2) * Z
            )
            line(
                [q + 0.051 * sin(i) * X - 0.043 * Z, p + 0.049 * Z, p + 0.011 * Z],
                0.0061,
                iron,
            )
            ring(p, 0.024 * X, 0.028 * Z, 0.0056, iron if i % 3 else brass, 15, 5)
            h = 0.126 + 0.126 * sin(i * 2) ** 2
            rod(p - 0.026 * Z, p - h * Z, 0.0069, iron, 3)
            ring(p - 0.064 * Z, 0.008 * X, 0.008 * Y, 0.0031, brass, 10, 4)
            for j in range(2 + i % 2):
                rod(
                    p - (h - 0.016 * j) * Z,
                    p - (h - 0.016 * j) * Z + 0.021 * X,
                    0.0052,
                    brass,
                    3,
                )
    else:
        q = V((-0.194, -0.253, 1.049))
        angle = Q(X, 0.412) @ Q(Y, 0.228)
        x, y, z = [angle @ a for a in (X, Y, Z)]
        block(q, 0.112 * x, 0.021 * y, 0.151 * z, worn, 1)
        for i in range(4):
            rod(
                q - 0.046 * y - 0.107 * x + (i - 1.5) * 0.098 * z,
                q - 0.046 * y + 0.107 * x + (i - 1.5) * 0.098 * z,
                0.0073,
                brass,
                3,
            )
        for i in range(3):
            rod(
                q - 0.046 * y - 0.145 * z + (i - 1) * 0.106 * x,
                q - 0.046 * y + 0.145 * z + (i - 1) * 0.106 * x,
                0.0073,
                iron,
                3,
            )
        for i in range(6):
            for j in range(5):
                p = (
                    q
                    - 0.024 * y
                    + 0.048 * (j // 3 - 0.5) * x
                    + 0.096 * (i // 2 - 1) * z
                    + rand(-0.033, 0.033) * x
                    + rand(-0.024, 0.024) * z
                )
                rod(p, p - 0.028 * y, 0.0067, iron, 3, 3, 6)
                bead(p - 0.031 * y, 0.012, vary(brass if i % 2 else steel), 3, 6)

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
        if not tarn:
            p = knee - 0.087 * Y
            oval(p, 0.078 * X, 0.036 * Y, 0.103 * Z, ironwork, 3, 23, 16)
            ring(p - 0.013 * Y, 0.074 * X, 0.094 * Z, 0.0064, leather, 24, 5)
            studs(
                lambda t: p
                - 0.017 * Y
                + 0.069 * X * cos(tau * t)
                + 0.087 * Z * sin(tau * t),
                8,
                0.0058,
                brass,
            )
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
        a = V((s * (0.229 if tarn else 0.24), -0.006, 1.678))
        b = V((0.307, 0.019, 1.349)) if s == 1 else V((-0.316, 0.004, 1.352))
        if tarn:
            c = V((0.442, -0.261, 1.434)) if s == 1 else V((-0.383, -0.162, 1.148))
        else:
            c = V((0.368, -0.114, 1.091)) if s == 1 else V((-0.317, -0.336, 1.331))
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

        upper = sleeve(a, b, 0.078 if tarn else 0.085, grain)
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
        if tarn:
            grip = (
                c + V((0.003, -0.084, -0.038))
                if s > 0
                else c + V((-0.011, -0.047, -0.091))
            )
        else:
            grip = (
                c + V((0.014, -0.088, -0.044))
                if s > 0
                else c + V((0.039, -0.091, 0.019))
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
    if tarn:
        hinge("Wheel", h, "Hand.-1")
        center = h - 0.113 * Z
        ring(center, 0.113 * X, 0.113 * Z, 0.0122, brass, 39, 8)
        ring(center, 0.092 * X, 0.092 * Z, 0.0047, iron, 33, 6)
        block(center, 0.023 * X, 0.023 * Y, 0.026 * Z, ironwork)
        medallion(center - 0.027 * Y, -Y, 0.021, brass)
        for i in range(5):
            a = tau * (i + 0.5) / 5
            d = X * sin(a) + Z * cos(a)
            rod(center + d * 0.021, center + d * 0.112, 0.0093, iron, 3)
            bead(center + d * 0.112, 0.016, brass, 3, 9)
            rod(center + d * 0.112, center + d * 0.112 - 0.057 * Y, 0.0091, iron, 3)
            bead(center + d * 0.112 - 0.057 * Y, 0.013, iron, 3, 8)
        hinge("Lever", k, "Hand.1")
        # Paired rails pivot from a ball socket on the forge shoe.
        shoe = V((k.x, k.y, 0.053))
        elbow = shoe + 0.496 * Z
        for i in (-1, 1):
            p = shoe + 0.044 * i * X
            block(p + 0.221 * Z, 0.019 * X, 0.036 * Y, 0.221 * Z, ironwork)
            line(
                [p + 0.316 * Z, p + 0.449 * Z, elbow, elbow + 0.068 * Z],
                0.022,
                ironwork,
                3,
                19,
                7,
            )
            for j in range(3):
                bead(p + 0.037 * Y + (0.051 + j * 0.153) * Z, 0.0083, brass, 3, 7)
        block(shoe, 0.078 * X, 0.059 * Y, 0.039 * Z, ironwork)
        rod(shoe, shoe + 0.195 * Z, 0.019, iron, 3)
        rod(shoe + 0.187 * Z, k + 0.051 * Z, 0.0192, ironwork, 3, 16, 13)
        for j in (-0.186, -0.164, -0.111, 0.049):
            ring(k + j * Z, 0.024 * X, 0.024 * Y, 0.0041, brass, 14, 5)
        rod(k - 0.182 * Z, k - 0.083 * Z, 0.022, calf)
        bead(k + 0.064 * Z, 0.026, iron, 3, 14)
        for d in (-Y, Y):
            medallion(elbow + 0.019 * d, d, 0.039, brass)
        origin = V((0, 0, 0.055))
        for j in range(7):
            hinge("Gate." + str(j), origin, None)
            for i in (-1, 1):
                p = origin + 0.126 * i * X
                q = p + (0.291 + 0.061 * j) * Z
                block((p + q) * 0.5, 0.026 * X, 0.034 * Y, 0.51 * (q - p), ironwork)
                block(q, 0.047 * X, 0.047 * Y, 0.037 * Z, ironwork)
                for t in (-1, 1):
                    rod(p + 0.031 * t * Y, q + 0.031 * t * Y, 0.0049, glow, 4, 5, 5)
                for a in (0.172, 0.81):
                    ring(
                        p.lerp(q, a),
                        0.026 * X + 0.033 * Y,
                        0.026 * X - 0.033 * Y,
                        0.006,
                        brass,
                        4,
                        5,
                    )
                line(
                    [q, q - 0.061 * i * X - 0.027 * Z, q - 0.126 * i * X + 0.074 * Z],
                    0.0142,
                    gilt,
                    4,
                )
            for u in (0.297, 0.519, 0.733):
                r = origin + u * (0.291 + 0.061 * j) * Z
                rod(r - 0.127 * X, r + 0.127 * X, 0.0071, iron, 3)
                rod(
                    r - 0.127 * X - 0.006 * Y,
                    r + 0.127 * X - 0.006 * Y,
                    0.0029,
                    glow,
                    4,
                )
            for i in range(18):
                p = origin + V(
                    (
                        rand(-0.167, 0.167),
                        rand(-0.099, 0.102),
                        rand(0.051, 0.381 + 0.07 * j),
                    )
                )
                line(
                    [p, p + 0.041 * Z, p + 0.072 * Z + rand(-0.016, 0.016) * X],
                    0.0037,
                    glow,
                    4,
                    4,
                    4,
                )
    else:
        hinge("Jack", h, "Hand.-1")
        axis = V((-0.182, 0, 0.983))
        x = V((0.983, 0, 0.182))
        q = h + 0.113 * axis + 0.024 * Y
        for i in (-1, 1):
            p = q + 0.106 * i * x
            block(p, 0.018 * x, 0.047 * Y, 0.293 * axis, ironwork)
            r = q + 0.291 * i * axis
            block(r, 0.137 * x, 0.061 * Y, 0.019 * axis, ironwork)
            for j in (-1, 1):
                bead(r + 0.103 * j * x - 0.058 * Y, 0.012, brass, 3, 8)
                rod(
                    r + 0.11 * j * x,
                    r + 0.11 * j * x + 0.039 * i * axis,
                    0.019,
                    iron,
                    3,
                )
            rod(
                p - 0.226 * axis - 0.051 * Y,
                p + 0.232 * axis - 0.051 * Y,
                0.0072,
                brass,
                3,
            )
        rod(q - 0.294 * axis, q + 0.339 * axis, 0.0211, iron, 3, 14, 13)
        pipe(
            lambda t: q
            + axis * (0.481 * t - 0.222)
            + 0.0219 * (x * sin(56 * pi * t) + Y * cos(56 * pi * t)),
            0.0058,
            steel,
            3,
            281,
            5,
        )
        block(q + 0.331 * axis, 0.026 * x, 0.028 * Y, 0.019 * axis, ironwork)
        hinge("Nut", q + 0.092 * axis, "Jack", axis)
        block(q + 0.092 * axis, 0.071 * x, 0.051 * Y, 0.039 * axis, ironwork)
        medallion(q + 0.092 * axis - 0.052 * Y, -Y, 0.018, brass)
        hinge("Spanner", k, "Hand.1")
        p = k - 0.261 * Z
        rod(k + 0.069 * Z, p, 0.0161, ironwork, 3, 12, 11)
        ring(k + 0.084 * Z, 0.024 * X, 0.024 * Z, 0.0077, brass, 17)
        for j in (-1, 1):
            line(
                [
                    k - 0.051 * Z,
                    k - 0.161 * Z + 0.011 * j * X,
                    p + 0.031 * j * X,
                    p + 0.037 * j * X - 0.048 * Z,
                ],
                0.017,
                ironwork,
                3,
            )
        medallion(p - 0.019 * Y, -Y, 0.023)
        for j in (-1, 1):
            line(
                [
                    p,
                    p + 0.046 * j * X - 0.016 * Z,
                    p + 0.047 * j * X - 0.073 * Z,
                    p + 0.039 * j * X - 0.099 * Z,
                ],
                0.017,
                ironwork,
                3,
            )
            block(p + 0.039 * j * X - 0.077 * Z, 0.009 * X, 0.009 * Y, 0.017 * Z, steel)
        origin = p - 0.063 * Z
        for j in range(7):
            hinge("Chip." + str(j), origin, None)
            for i in range(12):
                p = origin + V(
                    (rand(-0.083, 0.083), rand(-0.079, 0.096), rand(-0.091, 0.086))
                )
                d = V((rand(-0.037, 0.037), rand(0.029, 0.141), rand(-0.039, 0.029)))
                rod(p, p + d * 0.39, 0.011, iron, 3, 3, 5)
                line([p, p + d * 0.54, p + d + 0.044 * Z], 0.0041, glow, 4, 6, 4)
                ring(p, 0.016 * X, 0.019 * Z, 0.0061, copper, 6, 4)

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
                (1, 0.403, 0.064, 1) if not tarn else (0.962, 0.104, 0.014, 1)
            )
            shader.inputs["Emission Strength"].default_value = 1.229 if tarn else 1.846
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
        draw = attack * (pulse(9, 22, 29, 42) if tarn else pulse(6, 13, 18, 29))
        plant = attack * (pulse(22, 39, 55, 72) if tarn else pulse(13, 27, 41, 56))
        strike = attack * (pulse(28, 41, 52, 67) if tarn else pulse(19, 29, 35, 46))
        settle = attack * (pulse(53, 62, 67, 79) if tarn else pulse(36, 46, 49, 61))
        win = action == "Victory"
        survey = win * pulse(2, 22, 55, 76)
        decree = win * pulse(24, 42, 53, 74)
        recoil = (action == "Hit") * pulse(0, 6, 8, 21)
        fall = beat("Yield", 0.01, 0.713)
        bow = beat("Yield", 0.33, 0.984)
        q = Q(
            Z, 0.047 * walk + 0.137 * draw + (0.109 if tarn else -0.215) * strike
        ) @ Q(X, 0.059 * plant + 0.082 * fall)
        sq = Q(
            X,
            0.064 * plant
            + (0.079 if tarn else 0.198) * strike
            - 0.108 * draw
            - 0.149 * decree
            + 0.399 * bow
            - 0.229 * recoil
            - 0.024 * idle,
        ) @ Q(
            Z,
            -0.138 * walk
            + (0.153 if tarn else -0.334) * strike
            + (-0.266 if tarn else 0.137) * draw
            + 0.226 * recoil
            - 0.232 * survey,
        )
        shift = V(
            (
                0.021 * walk - 0.048 * plant,
                -(0.136 if tarn else 0.252) * plant
                - 0.075 * strike
                + 0.097 * recoil
                - 0.069 * fall,
                -0.041 * walk * walk
                - 0.032 * step
                - (0.043 if tarn else 0.13) * plant
                - 0.061 * strike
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
                + (-0.217 if tarn else 0.164) * plant
                - 0.112 * strike
                + (0.098 if tarn else -0.149) * draw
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
                - 0.534 * fall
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
                - (0.52 if tarn else 0.22) * fall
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
                        -(0.232 if tarn else 0.339) * plant - 0.293 * fall
                        if lead
                        else 0.273 * fall
                    ),
                    0.126 * max(0, s * walk) ** 2
                    + (
                        0.132
                        * attack
                        * (
                            (
                                pulse(22, 28, 31, 39) + pulse(55, 62, 64, 72)
                                if tarn
                                else pulse(13, 19, 21, 27) + pulse(41, 46, 49, 56)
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
            if tarn and s < 0:
                goal = home + V(
                    (
                        -0.064,
                        -0.138 - 0.111 * walk - 0.027 * idle,
                        0.063 * step + 0.079 * recoil + 0.126 * fall,
                    )
                )
                goal = goal.lerp(V((-0.318, -0.442, 1.511)), weigh)
                goal = goal.lerp(V((-0.147, -0.543, 1.671)), draw)
                goal = goal.lerp(V((-0.418, -0.589, 1.227)), strike)
                goal = goal.lerp(V((-0.38, -0.396, 1.316)), settle)
                goal = goal.lerp(V((-0.236, -0.451, 1.573 + 0.24 * decree)), survey)
                orient = Q(
                    Y, 0.221 * walk - 1.139 * draw + 0.632 * strike + 0.574 * decree
                ) @ Q(X, -0.16 * survey + 0.118 * idle)
            elif tarn:
                # Keep the base seated while drawing the lever in, the wrist
                # describes an arc around the pivot at floor level.
                orient = Q(
                    X,
                    0.097 * walk
                    + 0.031 * idle
                    + 0.19 * draw
                    - 0.196 * strike
                    - 0.237 * bow
                    - 0.133 * survey
                    - 0.107 * recoil,
                ) @ Q(Y, -0.054 * draw - 0.053 * recoil + 0.031 * wave + 0.036 * idle)
                goal = (
                    shoe
                    + orient @ (wrist - shoe)
                    + V(
                        (
                            0.021 * walk,
                            0.057 * walk - 0.03 * idle,
                            0.117 * max(0, walk) + 0.047 * recoil + 0.173 * decree,
                        )
                    )
                )
                # Move the lever to the next socket before the downbeat.
                goal += V(
                    (
                        0.01 * plant,
                        -0.277 * plant,
                        0.166
                        * attack
                        * (pulse(22, 27, 32, 39) + pulse(55, 62, 64, 72)),
                    )
                )
            elif s < 0:
                goal = home + V(
                    (
                        -0.054 - 0.031 * idle,
                        -0.087 - 0.116 * walk - 0.024 * idle,
                        0.062 * idle + 0.05 * step + 0.106 * fall + 0.077 * recoil,
                    )
                )
                goal = goal.lerp(V((-0.484, -0.496, 1.489)), draw)
                goal = goal.lerp(V((-0.541, -0.299, 1.229)), strike)
                goal = goal.lerp(V((-0.279, -0.518, 1.461 + 0.157 * decree)), survey)
                orient = Q(
                    X, -0.161 * walk - 0.126 * draw + 0.224 * strike - 0.261 * survey
                ) @ Q(Y, 0.076 * idle + 0.206 * decree + 0.152 * fall)
                key(
                    "Nut",
                    Q(),
                    axis
                    * (
                        0.021 * walk
                        + 0.011 * idle
                        + 0.054 * draw
                        - 0.196 * strike
                        - 0.085 * survey
                    ),
                )
            else:
                goal = home + V(
                    (
                        0.059 + 0.061 * recoil,
                        -0.062 + 0.151 * walk - 0.017 * idle,
                        0.041 * idle + 0.081 * step + 0.134 * fall + 0.091 * recoil,
                    )
                )
                goal = goal.lerp(V((0.476, -0.311, 1.272)), weigh)
                goal = goal.lerp(V((0.591, -0.236, 1.741)), draw)
                goal = goal.lerp(V((0.137, -1.018, 1.423)), strike)
                goal = goal.lerp(V((0.331, -0.457, 1.253)), settle)
                goal = goal.lerp(V((0.326, -0.39, 1.373 + 0.168 * decree)), survey)
                orient = Q(
                    X,
                    0.314 * walk
                    - 0.106 * idle
                    - 1.824 * draw
                    - 1.053 * strike
                    - 0.54 * survey
                    - 0.161 * fall,
                ) @ Q(Y, -0.173 * walk - 0.651 * draw + 0.419 * strike + 0.291 * decree)
            actual = reach(
                arms[s],
                "Sleeve.",
                "Forearm.",
                "Hand.",
                goal,
                orient,
                0.677 * s * X - Z + 0.484 * Y,
                True,
            )
            if s > 0:
                release = actual + orient @ (origin - wrist)
            for j in range(5):
                bend = (
                    0.038 * idle
                    + 0.044 * walk
                    - 0.071 * strike
                    + 0.075 * recoil
                    + 0.085 * bow
                ) * (1 - 0.111 * j)
                key(f"Finger.{h}.{j}", Q(Y, s * bend))
        for i in range(7):
            if tarn:
                prop = "Gate." + str(i)
                hit = 42 + 2 * i
                visible = attack * pulse(hit - 5, hit, hit + 3, hit + 13)
                loc = V((0.031 * sin(i * pi * 0.5), -0.867 - 0.259 * i, 0.041))
                turn = Q(Z, 0.441 * sin(i * 0.5 * pi) + 0.281 * (1 - visible))
                size = 0.0001 + visible
            else:
                prop = "Chip." + str(i)
                u = attack * pulse(28 + 0.664 * i, 32 + i, 44 + i, 52 + i)
                visible = attack * pulse(26 + 0.664 * i, 29 + 0.664 * i, 35 + i, 47 + i)
                target = V(
                    (
                        -0.131 * sin(0.5 * pi * i),
                        -1.891 + 0.037 * (6 - i),
                        1.081 + 0.19 * cos(0.5 * pi * i),
                    )
                )
                loc = release.lerp(target, u) + V(
                    (
                        0.061 * sin(u * tau),
                        0,
                        0.176 * sin(pi * u)
                        - 0.637 * attack * pulse(36 + i, 46 + i, 48 + i, 57 + i),
                    )
                )
                turn = Q(Y, 1.087 * i + 5.164 * u) @ Q(X, -0.512 * sin(pi * u))
                size = 0.0001 + visible * (0.166 + 0.834 * u)
            key(prop, turn, loc - origin)
            b = rig.pose.bones[prop]
            b.scale = (size,) * 3
            b.keyframe_insert("scale", frame=round(f * t))

    bake(rig, durations, pose)
