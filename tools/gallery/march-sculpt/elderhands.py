"""Reed Sisters of Dunmire. Pale salt and the six sealed names."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z


def build(title, original_sha, painting, paint_sha, durations):
    envoy = title == "Iva Pell"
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
    rng = random.Random(4378 if envoy else 6167)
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
        # with separate scales for the pronounced tilt of Cal’s eyes.
        if envoy:
            xp = 517.7 - 0.291 * abs(x) + 0.007 * z + 3.3 * g(x, z + 89, 41, 32)
            yp = 152.6 - 0.298 * z - 0.002 * abs(x)
        else:
            xp = 499.2 - 0.304 * abs(x) - 0.042 * z + 2 * g(x, z + 91, 39, 36)
            yp = 185.1 - 0.291 * z + 0.039 * abs(x)
        i, j = int(xp), int(yp)
        return tuple(
            (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
            + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i))
            * (yp - j)
        )

    mm = 0.000465 if envoy else 0.000485

    def pt(x, y, z):
        return head + mm * V((x, y, z))

    skin = (0.211, 0.109, 0.058) if envoy else (0.183, 0.101, 0.076)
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
    if envoy:
        profiles = [
            (-281, 1, -148, 0.1),
            (-270, 56, -129, 76),
            (-242, 96, -99, 116),
            (-207, 137, -65, 146),
            (-173, 161, -39, 171),
            (-121, 181, -18, 191),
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
        if envoy:
            f += 9 * g(x, z + 81, 31, 44) + 17 * g(x - 74, z - 39, 42, 19)
            f -= (
                13 * g(x - 137, z + 105, 56, 69)
                + 8 * g(x - 107, z + 147, 34, 39)
                + 7 * g(x - 132, z + 56, 41, 33)
            )
            f += 6 * g(x - 93 + 0.27 * (z + 186), z + 179, 7, 34)
        else:
            f -= (
                9 * g(x, z + 42, 19, 61)
                + 8 * g(x - 16, z + 91, 21, 21)
                + 6 * g(x - 72, z - 33, 52, 16)
            )
            f += (
                11 * g(x - 71, z + 5, 47, 24)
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
            shade(pigment(x, z), 0.387 if envoy else 0.517),
            exposed,
        )

    bind("Head")
    first = len(points)
    shell(149, 127, skinpoint, complexion, 0, False, 0.051)
    for s in (-1, 1):

        def aperture(u, v):
            x = 33 + 95 * u
            z = (
                (6 if envoy else 15) * u
                - 8
                + sin(pi * u) * (-11 + (31 if envoy else 25) * v)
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
        bead(aperture(0.485 + 0.031 * s, 0.697) - Y * 0.0008, 0.00146, wax, 2, 8)
        for j in range(19):
            x = 21 + j * 5.9
            z = (29 if envoy else 24) + 16 * sin(j * pi / 18) + 4 * s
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
        x = (142 if envoy else 157) * (u - 0.5)
        z = (
            -171
            - (7 if envoy else 14) * abs(2 * u - 1) ** 2
            + sin(pi * u)
            * (((14 if envoy else 12) if k else -21) * v + 2.46 * cos(5 * pi * u) * v)
        )
        return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))

    for k in (0, 1):

        def tone(u, v):
            x, y, z = (mouth(u, v, k) - head) / mm
            return mix((0.083, 0.023, 0.015), pigment(x, z), 0.211 + 0.323 * v)

        shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
    line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)

    # Crow's feet, folded cheek and the two short creases below the nose.
    for s in (-1, 1):
        for i in range(4):
            line(
                [
                    facepos(s * (124 + j * 7), -5 - i * 4 + j * (5 - i * 3), 0.95)
                    for j in range(5)
                ],
                0.00049,
                shade(flesh, 0.716),
                0,
                7,
                4,
            )
        line(
            [
                facepos(s * x, z, 0.83)
                for x, z in [(41, -106), (69, -143), (84, -171), (91, -208)]
            ],
            0.00056,
            shade(flesh, 0.671),
            0,
            12,
            4,
        )
        line(
            [
                facepos(s * x, z, 1.029)
                for x, z in [(48, -109), (76, -141), (91, -174), (97, -201)]
            ],
            0.00083,
            shade(skin, 0.859),
            0,
            12,
            4,
        )
    for i in range(3):
        strand(
            [
                facepos(
                    10 * j,
                    83 + 23 * i + 0.00156 * (10 * j) ** 2 + 3 * sin(i + 1.3 * j),
                    1.09,
                )
                for j in range(-11, 12)
            ],
            0.00049,
            shade(skin, 0.694),
            24,
            4,
        )
    hair = (0.033, 0.019, 0.011) if envoy else (0.008, 0.006, 0.006)
    highlight = (0.067, 0.044, 0.022) if envoy else (0.021, 0.019, 0.018)
    ash = (0.134, 0.121, 0.103)

    def cap(a, t):
        theta = (
            1.769 - (0.692 if not envoy else 0.733) * cos(a) + 0.017 * cos(4 * a)
        ) * t
        return pt(
            223 * sin(theta) * sin(a), 27 - 284 * sin(theta) * cos(a), 315 * cos(theta)
        )

    shell(
        64,
        26,
        lambda u, v: cap(tau * v, u),
        lambda u, v: shade(hair, 0.87 + 0.269 * cos(74 * v + 7 * u)),
        0,
        True,
    )
    if envoy:
        # Entire crown swept backward to a coil at the nape.
        for i in range(143):
            a = tau * i / 143

            def sweep(t):
                f = t**1.37
                p = cap(
                    a + sin(a) * f * 1.17 + 0.054 * sin(8 * t + i * 0.127),
                    1.022 - t * 0.849,
                )
                return p.lerp(head, -0.093 * sin(pi * t) - rand(0.006, 0.031)).lerp(
                    pt(17, 278, -104), fade(t, 0.481, 1)
                )

            ps = [sweep(j / 13) for j in range(14)]
            strand(ps, rand(0.005, 0.011), vary(hair, 0.43), 14, 6)
            strand(
                [p.lerp(head, -0.049) for p in ps],
                rand(0.0007, 0.002),
                vary(ash if i % 7 == 0 else highlight),
                14,
                4,
            )
        bun = pt(8, 248, -69)
        oval(bun, 0.078 * X, 0.073 * Y, 0.076 * Z, hair)
        for j in range(27):
            a = j * 0.231
            ps = [
                bun
                + V(
                    (
                        0.074 * cos(t + a) * sin(t),
                        0.073 * sin(t),
                        0.071 * sin(a + t) * sin(t),
                    )
                )
                for t in [k * 0.213 for k in range(16)]
            ]
            strand(ps, 0.0078, vary(highlight), 21, 5)
        # Fine grey paths continue over the vertex of the scalp. Wrapping right
        # to the nape avoids exposing a disk when viewed from above.
        for i in range(67):
            f = (i - 33) / 33
            k = abs(f)
            ps = [
                pt(f * 109, -163, 162),
                pt(f * 121, -151, 246 - 42 * k),
                pt(f * 167, -61, 282 - 61 * k * k),
                pt(f * 181, 28, 317 - 118 * k * k),
                pt(f * 161, 147, 291 - 96 * k * k),
                pt(f * 134, 229, 204 - 88 * k * k),
                pt(f * 96, 281, 57 - 38 * k * k),
                pt(f * 55, 283, -74),
            ]
            ps = [
                p + V((rand(-0.003, 0.003), rand(-0.004, 0.004), rand(-0.003, 0.003)))
                for p in ps
            ]
            strand(ps, rand(0.0049, 0.0087), vary(hair), 16, 5)
            strand(
                [p.lerp(head, -0.054) for p in ps],
                0.00113,
                vary(ash if i % 8 == 0 else highlight),
                16,
                4,
            )
        for i in range(23):
            a = tau * i / 23
            p = V((cos(a), 0, sin(a)))
            t = p.cross(Y)
            strand(
                [
                    bun + p * 0.064 + Y * 0.022,
                    bun + p * 0.054 + Y * 0.061,
                    bun + p * 0.031 + Y * 0.079 + 0.021 * t,
                    bun + Y * 0.074,
                ],
                0.0087,
                vary(hair),
                11,
                5,
            )
        for s in (-1, 1):
            for i in range(17):
                strand(
                    [
                        pt(
                            s * (159 + 39 * sin(0.274 * k) + 7 * cos(k + i)),
                            rand(-141, -94) + 13 * k,
                            111 - 23 * k + rand(-18, 18),
                        )
                        for k in range(11)
                    ],
                    rand(0.001, 0.0043),
                    vary(highlight),
                    18,
                    5,
                )
            bead(pt(212 * s, -24, -118), 0.0053, gilt, 3, 8)
        # Silver hairs escape the temple in twos and threes below the swept crown.
        state = rng.getstate()
        for s in (-1, 1):
            for j in range(12):
                a = rand(0.277, 1.131)
                ps = [
                    cap(
                        s * (a + 0.83 * t + 0.039 * cos(t * 12 + j)),
                        1.024 - 0.242 * t + 0.061 * sin(5 * t + j),
                    ).lerp(head, -0.136 - 0.071 * sin(pi * t))
                    for t in [k / 12 for k in range(13)]
                ]
                strand(
                    ps,
                    rand(0.00071, 0.00168),
                    vary(ash if j % 3 == 0 else highlight),
                    16,
                    4,
                )
            for j in range(6):
                ps = [
                    pt(
                        s * (198 + 16 * sin(9 * t + j) + 16 * t),
                        -103 + 56 * t + 11 * j,
                        104 - 159 * t + 8 * sin(13 * t + j),
                    )
                    for t in [k / 13 for k in range(14)]
                ]
                strand(ps, rand(0.0007, 0.00121), vary(ash), 17, 4)
        rng.setstate(state)
    else:
        # Uneven jaw length locks, swept behind the right ear.
        for s in (-1, 1):
            for j in range(95):
                f = j / 94
                y = -184 + 426 * f
                h = rand(-21, 14)
                ps = [
                    pt(s * 7, -111, 198),
                    pt(s * 31, -126 + 226 * f, 262),
                    pt(s * 113, -151 + 307 * f, 262 + h),
                    pt(s * (172 + 21 * sin(pi * f)), -149 + 356 * f, 212 + h),
                    pt(s * (167 + 58 * sin(pi * f)), y, 122 + h),
                    pt(s * (201 + 26 * sin(pi * f)), y + 22, 32),
                    pt(s * (176 + 63 * sin(pi * f)), y + 15 + rand(-33, 55), -74 + h),
                    pt(s * (167 + 31 * sin(pi * f)), y + 25, -93 - 133 * f + h),
                ]
                strand(ps, rand(0.0047, 0.0121), vary(hair, 0.54), 14, 5)
                strand(
                    [p.lerp(head, -0.063) for p in ps],
                    rand(0.0007, 0.0021),
                    vary(ash if j % 14 == 0 else highlight),
                    13,
                    4,
                )
        # Lay nape locks over the skullcap before lifting the hair at the roots.
        for j in range(58):
            x = -179 + j * 6.21
            h = rand(-23, 27)
            k = abs(x / 181)
            ps = [
                pt(0.31 * x, 64, 283),
                pt(0.69 * x, 154, 276 - 48 * k),
                pt(x, 259 - 41 * k, 184 - 31 * k),
                pt(x + 8, 316 - 97 * k, 48 + k * 37),
                pt(x - 7, 317 - 114 * k, -63),
                pt(x + 17, 253 - 69 * k, -118 + h),
                pt(x + 24, 212 - 57 * k, -176 + h),
            ]
            strand(ps, rand(0.006, 0.013), vary(hair, 0.541), 12, 6)
            strand([p.lerp(head, -0.06) for p in ps], 0.00141, vary(highlight), 14, 4)
        for s in (-1, 1):
            for j in range(36):
                f = j / 35
                start = 0.013 + 1.148 * f + rand(-0.019, 0.019)
                ps = []
                for k in range(15):
                    u = k / 14
                    a = s * (start + 1.694 * u + 0.094 * sin(7 * u + 3 * f))
                    t = (0.977 + 0.056 * sin(4 * f) + rand(-0.012, 0.012)) * (
                        1 - 0.652 * sin(pi * u * 0.81)
                    ) + 0.46 * u
                    ps.append(
                        cap(a, t).lerp(head, -0.081 * sin(pi * u) - rand(0.007, 0.057))
                    )
                strand(ps, rand(0.005, 0.0097), vary(hair), 16, 6)
                strand(
                    [p.lerp(head, -0.054) for p in ps],
                    rand(0.00089, 0.00168),
                    vary(ash if j % 13 == 0 else highlight),
                    16,
                    4,
                )
            for i in range(6):
                path = [
                    pt(59 * s, -153, 217),
                    pt(108 * s, -181, 229),
                    pt((126 + 4 * i) * s, -199, 153),
                    pt(149 * s, -186, 73),
                    pt((111 + 10 * i) * s, -177, 28 - 7 * i),
                    pt((127 + 4 * i) * s, -146, -19 - 2 * i),
                ]
                strand(path, 0.00181, vary(highlight), 14, 4)
        for j in range(393):
            z = rand(-267, -111)
            x = rand(-0.92, 0.92) * section(z)[0]
            if -214 < z < -142 and abs(x) < 74:
                continue
            rod(
                facepos(x, z, 1),
                facepos(x + 2, z - 6, 3),
                rand(0.00036, 0.00069),
                vary((0.054, 0.034, 0.025)),
                0,
                1,
                4,
            )
    turn = Q(Z, 0.297 if envoy else 0.342) @ Q(Y, 0.011 if envoy else -0.127)
    for j in range(first, len(points)):
        points[j] = head + turn @ (points[j] - head)

    # An open, salt-blanched coat or layered wool. The two front falls and two back pleats
    # are cut free at the waist so that each knee can clear its own panel.
    calf = (0.066, 0.034, 0.017)
    coat = (0.024, 0.021, 0.013) if envoy else (0.022, 0.019, 0.018)
    leather = (0.036, 0.024, 0.016)

    def oily(u, v):
        return shade(
            leather,
            0.978
            + 0.231 * sin(52 * u - 12 * v)
            + 0.247 * cos(53 * v + 11 * u)
            + 0.149 * sin(75 * u - 62 * v),
        )

    length_skirt = 0.925 if envoy else 0.817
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
            (0, 0, 1.659, 0.212 if envoy else 0.239, 0.154),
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
                    1.792
                    - 0.012 * j
                    + 0.021 * sin(tau * v)
                    - 0.043 * cos(a)
                    + 0.031 * sin(a) * (-1) ** j,
                )
            )

        shell(9, 46, neckerchief, linen if envoy else grain, 0, True)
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
    if envoy:

        def drape(u, v):
            a = tau * v
            r = 0.027 + 0.94 * sin(1.24 * pi * u * 0.5)
            return V(
                (
                    (0.086 + 0.218 * r) * sin(a),
                    -0.018 - (0.083 + 0.082 * r) * cos(a),
                    1.818 - 0.102 * u + 0.008 * sin(7 * a + u),
                )
            )

        shell(41, 17, drape, (0.042, 0.021, 0.011), 0, False, 0.392)
        for i in (0.021, 0.127):
            trim(lambda v: drape(i, v), 0.0046, calf, 51)
            stitches(lambda v: drape(i + 0.043, v), 38, 0.00151, linen)
        for s in (-1, 1):
            hinge("Cape." + str(s), V((s * 0.144, 0.019, 1.713)), "Spine")

            def cape(u, v):
                t = pi * v
                a = 0.014 * sin(9 * t - 3 * u)
                w = (0.019 + 0.079 * u) * (0.173 + 0.827 * cos(0.5 * t))
                return V(
                    (
                        s * (w + (0.117 + 0.263 * (1 - (1 - u) ** 3) + a) * sin(t)),
                        0.012 - (0.146 + 0.116 * max(0, u) ** 0.61 + a) * cos(t),
                        1.811 - 0.375 * u + 0.036 * sin(t) - 0.033 * cos(t),
                    )
                )

            shell(
                49,
                27,
                cape,
                lambda u, v: shade(
                    (0.054, 0.026, 0.013),
                    0.805 + 0.124 * sin(37 * v + 2 * u) + 0.162 * cos(74 * v - 3 * u),
                ),
                0,
                s > 0,
                0.42,
            )
            for i in (0.956, 1):
                trim(lambda v: cape(i, v), 0.0036, leather, 46)
            stitches(lambda v: cape(0.979, v), 47, 0.0016, linen)
            for j in (0, 1):
                trim(lambda u: cape(u, j), 0.0054, leather, 27)
            # The clasps are raised from the sloping cape. Turn a calfskin
            # rosette into each seat and pass a pin through the wool.
            clasp = cape(0.246, 0.034)
            state = rng.getstate()
            oval(clasp - 0.011 * Y, 0.041 * X, 0.028 * Y, 0.041 * Z, leather, 1, 21, 9)
            rod(clasp + 0.016 * Y, clasp - 0.032 * Y, 0.011, brass, 3, 2, 11)
            rng.setstate(state)
            medallion(cape(0.246, 0.034) - 0.032 * Y, -Y, 0.037)
        bind("Spine")

        def back(u, v):
            return V(
                (
                    (v - 0.5) * 0.213,
                    0.151 + 0.113 * u + 0.007 * cos(18 * v + 2 * u),
                    1.778 - 0.352 * u,
                )
            )

        shell(17, 14, back, (0.044, 0.026, 0.014))
        trim(lambda v: back(1, v), 0.004, leather)
        for i in range(3):
            line(
                [
                    V((-0.069, -0.211, 1.678)),
                    V((0, -0.226, 1.639 - 0.027 * i)),
                    V((0.069, -0.211, 1.678)),
                ],
                0.0032,
                brass,
                3,
                16,
                6,
            )
    else:

        def collarwall(u, v):
            t = 0.711 + v * (tau - 1.422)
            r = 0.124 + 0.046 * u + 0.006 * cos(5 * t - u)
            return V(
                (
                    r * sin(t),
                    -0.01 - r * cos(t),
                    1.734 + 0.154 * u - 0.052 * cos(t) + 0.009 * sin(4 * t + u),
                )
            )

        shell(48, 13, collarwall, hide, 1, False, 0.324)
        trim(lambda v: collarwall(1, v), 0.0041, calf, 44)
        stitches(lambda v: collarwall(0.947, v), 41, 0.00167, brown)
        for s in (-1, 1):

            def collarcut(u, v):
                p = spline(
                    [
                        V((s * x, y, z))
                        for x, y, z in [
                            (0.129, 0.094, 1.888),
                            (0.173, -0.019, 1.823),
                            (0.157, -0.103, 1.729),
                            (0.106, -0.168, 1.63),
                            (0.033, -0.187, 1.349),
                        ]
                    ],
                    u,
                )
                return p + (v - 0.5) * V(
                    (s * spline([0.039, 0.096, 0.161, 0.087, 0.008], u), -0.013, 0.017)
                )

            shell(17, 28, collarcut, grain, 1, s > 0, 0.429)
            for j in (0, 1):
                trim(lambda t: collarcut(t, j), 0.004, calf, 23)
            for j in range(85):
                p = collarcut(rand(0.221, 0.906), rand(0.013, 0.975)) - 0.002 * Y
                bead(p, rand(0.001, 0.003), vary(stone), 0, 4)
            medallion(collarcut(0.588, 0.41) - 0.005 * Y, -Y, 0.012, brass)

    def strap(u, v):
        s = -1 if envoy else 1
        ps = [
            V((s * x, y, z))
            for x, y, z in [
                (0.193, 0.122, 1.244),
                (0.004, 0.183, 1.467),
                (-0.147, 0.144, 1.689),
                (-0.161, 0.019, 1.791),
                (-0.137, -0.167, 1.691),
                (-0.073, -0.211, 1.574),
                (0.057, -0.217, 1.427),
                (0.212, -0.111, 1.201),
            ]
        ]
        return spline(ps, u) + V((0.046 * s, 0, 0.041 * cos(tau * u))) * (v - 0.5)

    shell(6, 41, strap, hide, 1, envoy, 0.376)
    for j in (0, 1):
        trim(lambda t: strap(t, j), 0.0034, calf, 44)
        stitches(lambda t: strap(t, 0.093 + 0.811 * j), 61, 0.00139, brown)
    ring(
        strap(0.711, 0.5),
        0.032 * X + 0.024 * Z,
        0.019 * X - 0.033 * Z,
        0.0037,
        brass,
        8,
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
                a = s * (
                    1.463 + 1.708 * v
                    if back
                    else (0.012 + 1.57 * v if envoy else 0.102 + 1.484 * v)
                )
                r = (0.01 + 0.021 * u) * (
                    0.429 * sin(14 * a + u * 4) + 0.251 * cos(27 * a - 3 * u)
                )
                return V(
                    (
                        (0.186 + (0.205 if envoy else 0.19) * u + r) * sin(a),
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
                    w = 0.42 if envoy else (0.347 if s < 0 else 0.51)
                    p = panel(u * (0.91 if envoy else 0.856), w * v)
                    return p + V(
                        (
                            s * 0.009 * v,
                            -0.019 - 0.004 * sin(7 * v - 5 * u),
                            0.019 * u * cos(pi * v),
                        )
                    )

                def stained(u, v):
                    col = (0.131, 0.098, 0.067) if envoy else (0.192, 0.171, 0.142)
                    return shade(
                        col,
                        0.844
                        + 0.188 * cos(43 * v + sin(13 * u))
                        + 0.124 * sin(61 * v - 3 * u)
                        - 0.374 * u**8,
                    )

                shell(26, 28, apron, stained, 0, s > 0, 0.418)
                for v in (0.015, 0.99):
                    trim(lambda u: apron(u, v), 0.0031, linen, 26)
                    stitches(lambda u: apron(u, 0.008 + 0.974 * v), 33, 0.00138, bone)
                for j in range(43):
                    p = apron(0.991, j / 43)
                    rod(
                        p,
                        p + rand(-0.009, 0.009) * X - rand(0.021, 0.048) * Z,
                        0.0013,
                        vary(linen),
                        0,
                        2,
                        4,
                    )
                if not envoy:
                    for j in range(92):
                        bead(
                            apron(rand(0.079, 0.993), rand(0, 1)) - 0.002 * Y,
                            rand(0.001, 0.005),
                            vary(coat),
                            0,
                            4,
                        )
            if envoy:

                def wool(u, v):
                    return panel(0.819 * u, 0.384 + 0.616 * v if not back else v) + V(
                        (s * 0.037, -0.011 if not back else 0.01, 0.008)
                    )

                shell(25, 21, wool, grain, 0, s > 0, 0.441)
                for j in (0.933, 0.983):
                    stitches(lambda v: wool(j, v), 35, 0.0022, brown)
                trim(lambda v: wool(1, v), 0.0036, calf)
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

    side = -1 if envoy else 1
    p = V((0.229 * side, -0.132, 1.074))
    hinge("Satchel", p + 0.142 * Z)
    satchel(p, 0.136 if envoy else 0.071, 0.084, 0.131)
    w = 0.128 if envoy else 0.066

    def flap(u, v):
        return p + V(
            (
                w * (2 * v - 1),
                -0.087 + 0.091 * (1 - u) ** 4,
                0.132 - 0.143 * u + 0.007 * sin(7 * v),
            )
        )

    shell(19, 9, flap, hide, 1, True)
    for i in (0, 1):
        trim(lambda t: flap(t, i), 0.0033, calf, 12)
    stitches(lambda t: flap(0.933, t), 19, 0.0013, brown)
    rod(p - 0.082 * Y - 0.079 * Z, p - 0.092 * Y + 0.033 * Z, 0.0169, calf)
    ring(p - 0.105 * Y - 0.044 * Z, 0.021 * X, 0.025 * Z, 0.0039, brass, 13, 5)

    def paper(center, r, spin):
        right = Q(Y, spin) @ X * r
        up = Q(Y, spin) @ Z * r * 1.48

        def sheet(u, v):
            return (
                center
                + right * (u - 0.5)
                + up * (v - 0.5)
                + Y * r * (0.039 * sin(6 * u + 4 * v) - 0.017 * cos(4 * v))
            )

        shell(
            11,
            12,
            sheet,
            lambda u, v: shade(bone, 0.839 + 0.121 * cos(33 * u + v)),
            0,
            False,
            0.224,
        )
        for j in (0, 1):
            trim(lambda t: sheet(j, t), 0.0021, linen, 14)
        for j in range(5):
            trim(
                lambda t: sheet(0.169 + t * (0.621 - j * 0.055), 0.819 - j * 0.072)
                - 0.002 * Y,
                0.0013,
                calf,
                9,
            )
        medallion(sheet(0.537, 0.168) - 0.002 * Y, -Y, 0.086 * r, brass)

    hinge("Vials", V((-0.053 * side, -0.161, 1.214)))
    if envoy:
        c = V((-0.05, -0.25, 0.966))
        rod(c - 0.113 * Z, c + 0.111 * Z, 0.041, brass, 3, 4, 23)
        for z in (-0.106, -0.033, 0.087, 0.102):
            ring(c + z * Z, 0.044 * X, 0.044 * Y, 0.0049, brass, 22, 5)
        for j in range(4):
            k = V((-0.031 + 0.014 * j, -0.164, 1.194))
            line(
                [
                    k,
                    k + 0.041 * X - 0.173 * Z - 0.076 * Y,
                    c - 0.031 * Z + 0.043 * X,
                    k - 0.077 * X - 0.091 * Z,
                    k,
                ],
                0.0047,
                linen,
            )
    else:
        for i in range(3):
            p = V((-0.193 + 0.034 * i, -0.183, 1.227))
            q = p + V((-0.053, -0.021, -0.176 - 0.012 * i))
            d = (p - q).normalized()
            right = d.cross(Y)
            rod(p, q, 0.024, steel, 1, 5, 11)
            for v in (0.03, 0.236, 0.961):
                ring(p.lerp(q, v), 0.024 * right, 0.024 * Y, 0.0039, leather, 13, 5)
            rod(p, p + 0.028 * d, 0.014, calf)
    hinge("Letters" if envoy else "Salt", V((0.124, -0.128, 1.232)))
    if envoy:
        for i in range(4):
            p = V((0.146 + 0.019 * i, -0.218 - 0.018 * i, 1.013 + 0.021 * i))
            paper(p, 0.112, -0.381 + 0.058 * i)
            rod(p, V((0.173, -0.16, 1.221)), 0.0039, brown)
        p = V((0.246, -0.165, 1.176))
        rod(p - 0.058 * Y, p + 0.047 * Y, 0.049, linen, 0, 5, 19)
        for j in range(7):
            ring(
                p - 0.058 * Y,
                0.007 * (j + 1) * X,
                0.007 * (j + 1) * Z,
                0.004,
                vary(linen),
                19,
                4,
            )
        for j in range(2):
            ring(p + 0.029 * j * Y, 0.052 * X, 0.052 * Z, 0.0056, calf)
    else:
        for j in range(3):
            p = V((-0.041 + j * 0.083, -0.217, 1.095 + 0.018 * cos(4 * j)))
            shell(
                18,
                13,
                lambda u, v: p
                + 0.075 * Z * (2 * u - 1)
                + 0.043
                * (0.5 + 0.5 * sin(pi * u))
                * (X * sin(tau * v) - Y * cos(tau * v)),
                (0.231, 0.219, 0.201) if j == 0 else (0.071, 0.079, 0.081),
                2,
                False,
                0.35,
            )
            rod(p + 0.069 * Z, p + 0.104 * Z, 0.02, calf)
            for v in (-0.07, -0.054, 0.054, 0.071):
                r = 0.023 if abs(v) > 0.059 else 0.033
                ring(p + v * Z, r * X, r * Y, 0.004, brass)
            for k in range(8):
                line(
                    [
                        p + V((0.026 * sin(k), -0.026 * cos(k), 0.062)),
                        p + V((0.051 * sin(k + 0.611), -0.051 * cos(k + 0.611), 0)),
                        p + V((0.029 * sin(k + 1.32), -0.029 * cos(k + 1.32), -0.061)),
                    ],
                    0.0024,
                    leather,
                )
        ring(V((0.004, -0.231, 0.976)), 0.037 * X, 0.039 * Z, 0.0057, brass)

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
        a = V((s * (0.229 if envoy else 0.24), -0.006, 1.678))
        b = V((0.307, 0.019, 1.349)) if s == 1 else V((-0.316, 0.004, 1.352))
        if envoy:
            c = V((0.419, -0.208, 1.537)) if s == 1 else V((-0.201, -0.243, 1.317))
        else:
            c = V((0.386, -0.138, 1.087)) if s == 1 else V((-0.436, -0.213, 1.197))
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

        upper = sleeve(a, b, 0.078 if envoy else 0.085, grain)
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
        if envoy:
            grip = (
                c + V((0.012, -0.085, 0.006))
                if s > 0
                else c + V((0.052, -0.048, -0.059))
            )
        else:
            grip = (
                c + V((0.012, -0.052, -0.077))
                if s == 1
                else c + V((-0.016, -0.084, -0.016))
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
            lambda u, v: shade(
                (skin if envoy else collar), 0.836 + 0.116 * cos(13 * v + 4 * u)
            ),
            0,
            True,
        )
        for i in range(5):
            if i < 4:
                p = grip + (1.5 - i) * side * 0.023
                if s < 0 and envoy:
                    curl = 1 - 0.081 * i
                    path = [
                        p + V((x, -0.01 + 0.005 * i, z * curl))
                        for x, z in [
                            (-0.013, 0.003),
                            (0.013, -0.027),
                            (0.036, -0.054),
                            (0.055, -0.061),
                            (0.066, -0.057),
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
            elif s < 0 and envoy:
                path = [
                    grip + V(p)
                    for p in [
                        (0.004, -0.024, 0.034),
                        (0.018, -0.048, 0.014),
                        (0.027, -0.065, -0.007),
                        (0.035, -0.077, -0.021),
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

    handle = palms[1 if envoy else -1] - 0.012 * Y
    if envoy:
        hinge("Knot", handle, "Hand.1")
        foot = V((handle.x, handle.y, 0.024))
        crown = V((handle.x, handle.y, 1.849))
        rod(foot, crown, 0.0193, leather, 1, 19, 13)
        bead(foot, 0.019, brass, 3)
        for j in range(8):
            ring(
                crown - Z * (0.016 * j),
                0.0198 * X,
                0.0198 * Y,
                0.0046,
                vary(brass),
                16,
                5,
            )
        for i in range(3):

            def braid(t):
                a = tau * t + i * tau / 3
                return crown + V(
                    (
                        0.039 * sin(1.5 * tau * t + i * tau / 3) * sin(pi * t),
                        0.023 * sin(2 * a) * sin(pi * t),
                        0.174 * t,
                    )
                )

            trim(braid, 0.0069, brass, 33)
        ring(crown + 0.157 * Z, 0.021 * X, 0.031 * Z, 0.0065, gilt, 21, 6)
        origin = crown + 0.067 * Z
        for i in range(6):
            hinge("Name." + str(i), origin, None)
            paper(origin, 0.108, 0.274)
            for j in range(4):
                p = origin + 0.041 * Z
                line(
                    [
                        p,
                        p + V((rand(-0.053, 0.053), 0.091, 0.046)),
                        p + V((rand(-0.044, 0.044), 0.212, 0.019)),
                    ],
                    0.0029,
                    gold,
                    4,
                    9,
                    4,
                )
    else:
        hinge("Rake", handle, "Hand.-1")
        base = V((handle.x, handle.y, 0.127))
        rod(base, handle + 0.11 * Z, 0.0158, calf, 1, 12, 14)
        bead(handle + 0.11 * Z, 0.016, steel, 1)
        rod(base - 0.166 * X, base + 0.166 * X, 0.017, steel, 1)
        for i in range(10):
            p = base + 0.035 * X * (i - 4.5)
            rod(p, p - 0.116 * Z - 0.018 * Y, 0.0049, steel, 1, 4, 6)
            bead(p - 0.012 * Y, 0.0083, brass, 3, 6)
        for s in (-1, 1):
            rod(base + 0.131 * Z, base + 0.081 * s * X, 0.004, steel)
        grip = palms[1] - 0.013 * Y - 0.011 * Z
        hinge("Sieve", grip, "Hand.1")
        x = V((0.891, 0.453, 0))
        y = Z.cross(x)
        center = grip - 0.164 * Z
        for j in range(2):
            radius = 0.164 - 0.014 * j

            def rim(u, v):
                a = tau * v
                return (
                    center + (u - 0.5) * 0.08 * y + radius * (cos(a) * x + sin(a) * Z)
                )

            shell(39, 5, rim, hide, 1, bool(j))
            for u in (0, 1):
                trim(lambda t: rim(u, t), 0.0048, brass, 43)
        for j in range(31):
            span = 0.0094 * (j - 15)
            r = (0.151**2 - span**2) ** 0.5
            p = center + 0.029 * y
            rod(p + x * span - Z * r, p + x * span + Z * r, 0.0014, steel, 1, 1, 4)
            rod(p + Z * span - x * r, p + Z * span + x * r, 0.0014, steel, 1, 1, 4)
        for j in range(65):
            p = center + V((rand(-0.093, 0.093), 0, rand(-0.073, 0.071))) + 0.018 * y
            lozenge(p, 0.008 * x, 0.017 * Z, 0.007 * y, vary(stone))
        origin = center
        for i in range(13):
            hinge("Crystal." + str(i), origin, None)
            for j in range(4):
                p = origin + V(
                    (rand(-0.041, 0.041), rand(0.0, 0.103), rand(-0.046, 0.047))
                )
                lozenge(p, 0.018 * X, 0.013 * Z, rand(0.021, 0.097) * Y, ivory)
                if j == 0:
                    surfaces[-8:] = [4] * 8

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
        ("Remembrance", 0, 0.413),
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
        if name == "Remembrance":
            shader.inputs["Emission Color"].default_value = (
                (0.427, 0.818, 1, 1) if not envoy else (1, 0.521, 0.124, 1)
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
        weigh = attack * pulse(1, 11, 13, 26)
        draw = attack * (pulse(11, 24, 29, 41) if envoy else pulse(7, 17, 21, 30))
        plant = attack * (pulse(17, 34, 56, 78) if envoy else pulse(8, 20, 38, 55))
        strike = attack * (pulse(27, 42, 51, 67) if envoy else pulse(19, 32, 38, 51))
        settle = attack * (pulse(52, 68, 71, 88) if envoy else pulse(38, 52, 56, 70))
        win = action == "Victory"
        survey = win * pulse(2, 22, 55, 76)
        decree = win * pulse(24, 42, 53, 74)
        recoil = (action == "Hit") * pulse(0, 6, 8, 21)
        fall = beat("Yield", 0.01, 0.713)
        bow = beat("Yield", 0.33, 0.984)
        q = Q(Z, 0.073 * walk - 0.198 * draw + 0.216 * strike) @ Q(
            X, 0.059 * plant + 0.082 * fall
        )
        sq = Q(
            X,
            0.121 * plant
            + (-0.077 if envoy else 0.162) * strike
            - 0.108 * draw
            - 0.149 * decree
            + 0.399 * bow
            - 0.229 * recoil
            - 0.024 * idle,
        ) @ Q(
            Z,
            -0.138 * walk
            + (0.339 if envoy else -0.467) * strike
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
                - 0.298 * plant
                - 0.238 * strike
                + 0.073 * draw
                - 0.314 * weigh
                - 0.468 * survey
                + 0.232 * decree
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
            "Satchel",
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
            "Vials",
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
            "Letters" if envoy else "Salt",
            Q(
                X,
                -0.353 * walk
                - 0.268 * draw
                - 0.19 * strike
                - (0.917 if envoy else 0.602) * fall
                + 0.112 * recoil
                + 0.053 * idle
                - 0.181 * survey
                - 0.118 * plant,
            )
            @ Q(Y, 0.189 * wave + 0.221 * strike + 0.12 * survey),
        )
        for s in (-1, 1):
            h = str(s)
            if envoy:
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
                    @ Q(
                        X,
                        0.158 * weigh - 0.051 * s * walk - 0.081 * survey + 0.093 * bow,
                    ),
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
                        -(0.241 if envoy else 0.391) * plant - 0.293 * fall
                        if lead
                        else 0.273 * fall
                    ),
                    0.126 * max(0, s * walk) ** 2
                    + (
                        0.132
                        * attack
                        * (
                            (
                                pulse(17, 23, 26, 34) + pulse(56, 63, 66, 78)
                                if envoy
                                else pulse(8, 13, 15, 20) + pulse(38, 44, 48, 55)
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
            if envoy and s > 0:
                # Lift the knot, pivot it toward the sky and settle on one point
                # for the six names. The palm and staff use the same parent space.
                goal = wrist + V(
                    (
                        0.031 * walk + 0.081 * draw,
                        -0.092 * walk - 0.047 * idle - 0.151 * weigh - 0.191 * survey,
                        0.12 * max(0, walk)
                        + 0.014 * abs(idle)
                        + 0.242 * draw
                        + 0.077 * weigh
                        + 0.116 * survey
                        + 0.047 * recoil,
                    )
                )
                goal = goal.lerp(
                    V((0.391, -0.593, 1.537)), attack * pulse(22, 38, 61, 78)
                )
                orient = Q(
                    X,
                    -0.008 * idle
                    - 0.192 * walk
                    + 0.166 * attack * pulse(11, 24, 28, 37)
                    - 0.466 * bow
                    - 0.154 * decree,
                ) @ Q(Y, 0.192 * attack * pulse(11, 24, 28, 37))
            elif envoy:
                goal = home + V(
                    (
                        -0.013 - 0.038 * walk,
                        -0.084 - 0.067 * idle - 0.127 * walk,
                        0.018 * idle + 0.071 * recoil,
                    )
                )
                goal = goal.lerp(V((0.114, -0.331, 1.331)), weigh)
                goal = goal.lerp(V((0.046, -0.465, 1.686)), draw)
                goal = goal.lerp(V((-0.304, -0.832, 1.524)), strike)
                goal = goal.lerp(V((-0.438, -0.414, 1.146)), settle)
                goal = goal.lerp(V((0.052, -0.314, 1.712 - 0.201 * decree)), survey)
                orient = (
                    q
                    @ sq
                    @ Q(X, -0.553 * draw - 0.703 * strike - 0.362 * survey)
                    @ Q(Y, 0.213 * strike)
                )
            elif s < 0:
                goal = wrist + V(
                    (
                        -0.018 * walk - 0.053 * strike,
                        -0.126 * walk - 0.036 * idle - 0.214 * survey,
                        0.147 * max(0, walk)
                        + 0.027 * abs(idle)
                        + 0.119 * recoil
                        + 0.148 * survey,
                    )
                )
                goal = goal.lerp(V((-0.414, -0.664, 1.307)), weigh)
                goal = goal.lerp(V((-0.397, -0.673, 1.197)), draw)
                goal = goal.lerp(V((-0.473, -0.176, 1.263)), strike)
                orient = Q(
                    X,
                    -0.163 * walk
                    + 0.144 * weigh
                    - 0.037 * draw
                    - 0.151 * strike
                    - 0.307 * decree
                    - 0.628 * bow,
                )
            else:
                goal = home + V(
                    (
                        0.061,
                        -0.069 - 0.131 * walk - 0.021 * idle,
                        0.019 * idle + 0.137 * recoil + 0.071 * step + 0.057 * bow,
                    )
                )
                goal = goal.lerp(V((0.371, -0.518, 1.418)), draw)
                goal = goal.lerp(V((0.169, -0.873, 1.366)), strike)
                goal = goal.lerp(V((0.512, -0.369, 1.089)), settle)
                goal = goal.lerp(V((0.227, -0.526, 1.513 + 0.212 * decree)), survey)
                orient = (
                    q
                    @ sq
                    @ Q(
                        X, 0.161 * walk - 0.894 * draw + 0.605 * strike - 0.636 * survey
                    )
                    @ Q(Y, 0.267 * strike)
                )
            actual = reach(
                arms[s],
                "Sleeve.",
                "Forearm.",
                "Hand.",
                goal,
                orient,
                0.716 * s * X - Z + 0.47 * Y,
                True,
            )
            if s == 1:
                release = actual + orient @ (origin - wrist)
            for j in range(5):
                bend = (
                    0.032 * idle
                    + 0.053 * walk
                    - 0.063 * strike
                    + 0.091 * recoil
                    + 0.057 * bow
                ) * (1 - 0.109 * j)
                if envoy and s < 0:
                    bend += 0.129 * strike * sin(j * 1.69 + f * t)
                key(f"Finger.{h}.{j}", Q(Y, s * bend))
        for i in range(6 if envoy else 13):
            if envoy:
                prop = "Name." + str(i)
                u = attack * pulse(30 + 2 * i, 51 + i, 63 + i, 74 + i)
                visible = attack * pulse(29 + 2 * i, 41 + 2 * i, 56 + i, 63 + i)
                angle = tau * (i / 6 + 0.738 * u)
                swirl = 0.344 * sin(u * pi)
                target = V(
                    (
                        0.083 * sin(tau * i / 5),
                        -2.289 + 0.046 * (5 - i),
                        1.127 + 0.166 * sin(2.51 * i),
                    )
                )
                loc = release.lerp(target, u) + swirl * (
                    cos(angle) * X + sin(angle) * Z
                )
                turn = Q(Y, 0.27 * i + 4.641 * u) @ Q(X, 0.233 * sin(angle))
            else:
                prop = "Crystal." + str(i)
                u = attack * pulse(23 + i * 0.47, 42, 49, 58)
                visible = attack * pulse(
                    23 + i * 0.47, 34 + i * 0.47, 42, 47 + i * 0.23
                )
                target = V(
                    (
                        0.063 * (i - 6),
                        -1.881 + 0.023 * abs(i - 6),
                        0.869 + 0.131 * sin(i * 3.41),
                    )
                )
                loc = release.lerp(target, u) + V(
                    (0.111 * cos(i), 0, 0.126 + 0.098 * sin(i))
                ) * sin(pi * u)
                turn = Q(Y, tau * u + 0.421 * i)
            key(prop, turn, loc - origin)
            b = rig.pose.bones[prop]
            size = 0.0001 + visible * (0.174 + 0.826 * u)
            b.scale = (size,) * 3
            b.keyframe_insert("scale", frame=round(f * t))

    bake(rig, durations, pose)
