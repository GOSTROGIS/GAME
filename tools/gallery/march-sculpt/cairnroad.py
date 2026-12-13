"""The moving road and the warmth of lost cairns."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z


def build(title, original_sha, painting, paint_sha, durations):
    kora = title == "Kora Path"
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
    rng = random.Random(274812 if kora else 228159)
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
    brown = (0.13, 0.087, 0.043)
    bone = (0.443, 0.323, 0.187)
    wax = (0.786, 0.689, 0.557)
    gilt = (0.612, 0.356, 0.119)
    brass = (0.312, 0.179, 0.067)
    gold = (0.862, 0.596, 0.252)
    glow = (1, 0.712, 0.266)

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
        # Sample the more visible side of each face from its own concept.
        if kora:
            xp = 527.7 - 0.274 * abs(x) + 0.023 * z + 5 * g(x, z + 81, 44, 32)
            yp = 151.1 - 0.293 * z + 0.007 * abs(x)
        else:
            xp = 442.1 + 0.287 * abs(x) + 0.021 * z - 6 * g(x, z + 83, 43, 41)
            yp = 186.2 - 0.309 * z - 0.033 * abs(x)
        i, j = int(xp), int(yp)
        sample = tuple(
            (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
            + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i))
            * (yp - j)
        )
        # Temper the painting's highlights for the in-scene key light.
        tint = (0.947, 0.694, 0.55) if kora else (0.92, 0.762, 0.644)
        return tuple(float(channel) * t for channel, t in zip(sample, tint))

    mm = 0.000458 if kora else 0.000481

    def pt(x, y, z):
        return head + mm * V((x, y, z))

    skin = (0.246, 0.113, 0.063) if kora else (0.199, 0.093, 0.051)
    if kora:
        profiles = [
            (-281, 1, -156, 1),
            (-267, 53, -138, 77),
            (-239, 95, -107, 114),
            (-204, 129, -68, 149),
            (-166, 144, -43, 172),
            (-123, 159, -19, 193),
            (-79, 179, -3, 208),
            (-37, 184, 5, 218),
            (0, 182, 11, 219),
            (58, 183, 13, 223),
            (108, 186, 17, 222),
            (165, 179, 23, 206),
            (224, 141, 26, 167),
            (268, 77, 24, 91),
            (283, 1, 24, 1),
        ]
    else:
        profiles = [
            (-281, 1, -149, 1),
            (-267, 81, -126, 84),
            (-241, 121, -94, 129),
            (-213, 151, -69, 153),
            (-169, 166, -34, 176),
            (-119, 178, -14, 193),
            (-67, 192, -1, 209),
            (-34, 193, 4, 212),
            (0, 186, 12, 219),
            (53, 191, 14, 225),
            (123, 185, 19, 215),
            (172, 169, 23, 203),
            (235, 126, 21, 145),
            (268, 73, 24, 88),
            (283, 1, 25, 1),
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
        if kora:
            f += (
                -14 * g(x - 122, z + 134, 44, 48)
                + 2 * g(x, z + 62, 29, 43)
                + 8 * g(x - 80, z - 42, 52, 22)
            )
            f -= 4 * g(x - 97, z + 72, 39, 32) + 7 * g(x, z + 162, 39, 31)
        else:
            f -= (
                12 * g(x, z + 92, 41, 43)
                + 16 * g(x - 68, z - 30, 52, 24)
                + 8 * g(x - 144, z + 77, 22, 22)
            )
            f += 9 * g(x - 109, z + 126, 43, 48) + 7 * g(x - 121, z + 56, 45, 6)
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
            shade(pigment(x, z), 0.368 if kora else 0.454),
            exposed,
        )

    bind("Head")
    first = len(points)
    shell(149, 127, skinpoint, complexion, 0, False, 0.051)
    for s in (-1, 1):

        def aperture(u, v):
            x = 33 + 94 * u
            z = (
                (9 if kora else 5) * u
                - 8
                + sin(pi * u) * (-12 + (25 if kora else 23) * v)
            )
            return facepos(
                s * x, z, 1.753 + 11 * sin(pi * u) * (0.811 + 0.247 * sin(v * pi))
            )

        def gaze(u, v):
            x, y, z = (aperture(u, v) - head) / mm
            d = ((abs(x) - 81 - s * (7 if kora else -4)) ** 2 + (z - 2) ** 2) ** 0.5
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
                return mix(flesh, pigment(x, z), 0.143 + 0.232 * v)

            shell(8, 24, cover, tone, 0, (s > 0) == bool(k))
            trim(
                lambda t: aperture(t, k) - Y * 0.0007,
                0.00096 if k else 0.00047,
                dark if k else flesh,
                27,
            )
        bead(
            aperture(0.487 + (0.067 if kora else -0.049) * s, 0.697) - Y * 0.0008,
            0.00146,
            wax,
            2,
            8,
        )
        for j in range(19):
            x = 21 + j * 5.9
            z = (33 if kora else 24) + 14 * sin(j * pi / 18) + 4 * s
            strand(
                [
                    facepos(s * x, z, 1),
                    facepos(s * (x + 8), z + 5, 3.7),
                    facepos(s * (x + 19), z + 7, 1),
                ],
                rand(0.0011, 0.0024) if kora else rand(0.0018, 0.0034),
                vary(hair),
                6,
                5,
            )
        for j in range(1 if kora else 2):
            line(
                [
                    facepos(s * x, z - j * 9, 1.016)
                    for x, z in [(37, -11), (60, -27), (95, -28), (125, -13)]
                ],
                0.00041,
                mix(skin, flesh, 0.312),
            )
        line(
            [facepos(s * x, z, 1.67) for x, z in [(14, 37), (17, 56), (15, 81)]],
            0.0004,
            shade(flesh, 0.839),
        )
        p = facepos(s * 31, -105, 1)
        oval(p, X * 0.0055, Z * 0.0023, Y * 0.0015, dark, 0, 12, 5)
        ear = pt(s * 193, -5, -69)
        oval(ear, X * 0.017, Y * 0.016, Z * 0.034, skin)

        def helix(t):
            a = -0.481 + 4.89 * t
            return (
                ear
                + s * (0.009 + 0.006 * sin(pi * t)) * X
                + Y * (0.014 * cos(a) - 0.003)
                + Z * (0.026 * sin(a) - 0.004 * cos(a))
            )

        pipe(helix, lambda t: 0.001 + 0.0034 * sin(pi * t), skin, 0, 21, 6)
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
        x = (141 if kora else 152) * (u - 0.5)
        z = (
            -169
            - (3 if kora else 15) * abs(2 * u - 1) ** 2
            + 3 * sin(pi * (u - 0.5))
            + sin(pi * u)
            * (((22 if kora else 14) if k else -23) * v + 2.46 * cos(5 * pi * u) * v)
        )
        return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))

    for k in (0, 1):

        def tone(u, v):
            x, y, z = (mouth(u, v, k) - head) / mm
            return mix((0.162, 0.048, 0.033), pigment(x, z), 0.149 + 0.312 * v)

        shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
    line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)

    # Radial locks follow the skull; the exposed temples are cut back to the ear.
    hair = (0.012, 0.007, 0.004) if kora else (0.029, 0.024, 0.021)
    lock = (0.043, 0.023, 0.013) if kora else (0.113, 0.096, 0.076)
    salt = (0.257, 0.218, 0.182)

    def dome(a, u):
        rim = -0.474 + 1.016 * cos(a) + 0.132 * sin(3 * a + 0.571) + 0.017 * sin(15 * a)
        t = rim + (pi / 2 - rim) * u
        w = 1 + 0.018 * cos(19 * a - 6 * u) + 0.012 * sin(23 * a - 9 * u)
        return pt(
            w * 222 * sin(a) * cos(t), 21 - w * 261 * cos(a) * cos(t), 5 + 311 * sin(t)
        )

    shell(79, 29, lambda u, v: dome(v * tau, u), hair, 0, False, 0.37)
    if kora:
        # Gather the crown over a knotted wrap, leaving a part above the left brow.
        pin = pt(-35, 232, 145)
        oval(pin, X * 0.072, Y * 0.066, Z * 0.067, hair, 0, 35, 22)
        for i in range(56):
            a = tau * i / 56
            r = rand(0.049, 0.066)

            def loop(t):
                return pin + V(
                    (
                        r * cos(a) * cos(pi * t) + 0.011 * cos(t * 8 + a),
                        r * 1.32 * sin(pi * t) + 0.005 * sin(7 * t + i),
                        r * sin(a) * cos(pi * t) + 0.012 * sin(9 * t - i),
                    )
                )

            strand(
                [loop(j / 11) for j in range(12)],
                rand(0.002, 0.008),
                vary(lock if i % 6 == 0 else hair, 0.45),
                15,
            )
        for i in range(4):
            ring(
                pin - Y * (0.039 + 0.005 * i),
                X * 0.061,
                Z * 0.065,
                0.0029,
                leather,
                31,
                5,
            )
        for i in range(228):
            a = -pi + tau * i / 228
            side = 1 if a > -0.16 else -1

            def trace(t):
                angle = a + side * (pi - abs(a)) * t**1.23
                k = (0.91 - 0.68 * abs(a) / pi) * sin(pi * 0.945 * t)
                p = dome(angle, k) + V(
                    (
                        side * 0.008 * sin(t * 9 + i),
                        -0.009 * cos(t * 9 + i),
                        0.008 + 0.009 * cos(t * 13 + i),
                    )
                )
                return p.lerp(pin, fade(t, 0.54, 1))

            strand(
                [trace(t / 17) for t in range(18)],
                rand(0.0009, 0.0038),
                vary(lock if i % 8 == 1 else hair, 0.62),
                26,
            )
        # A thinner second comb covers the part's crown and the exposed sides
        # of the knot without swelling its silhouette.
        for i in range(66):
            x = rand(-0.059, 0.059)
            p = head + V((x, -0.073, 0.094 + rand(-0.023, 0.003)))
            ps = [
                p,
                head + V((x, -0.033, 0.148 + rand(-0.009, 0.011))),
                head + V((x, 0.048, 0.142 + rand(-0.004, 0.018))),
                head + V((x, 0.097, 0.116)),
                pin,
            ]
            strand(
                ps, rand(0.0011, 0.0029), vary(lock if i % 5 == 2 else hair, 0.37), 18
            )
        for i in range(41):
            a = tau * i / 41
            r = rand(0.067, 0.079)
            strand(
                [
                    pin + V((r * sin(a) * cos(t), r * sin(t), r * cos(a) * cos(t)))
                    for t in (-1.33, -0.78, -0.33, 0.05, 0.34, 0.69, 1.27)
                ],
                rand(0.0011, 0.0035),
                vary(hair if i % 5 else lock),
                19,
            )
        for s in (-1, 1):
            for i in range(23):
                a = s * rand(0.44, 1.125)
                p = dome(a, 0.227)
                h = rand(0.021, 0.178)
                strand(
                    [
                        p,
                        dome(a, 0.028),
                        pt(s * 153, -163, 68),
                        pt(s * (151 + 14 * cos(i)), -163, -11),
                        pt(s * (185 + 27 * cos(i)), -134 + 21 * sin(i), -89)
                        + V((0, 0, -h * 0.31)),
                        pt(s * (189 + 22 * sin(i)), -111, -108) + V((0, 0, -h * 0.68)),
                        pt(s * (154 + 46 * sin(i)), -147, -128) - Z * h,
                    ],
                    rand(0.00061, 0.00183),
                    vary(hair if i % 5 else lock, 0.36),
                    27,
                )
    else:
        # Short silver waves above a broken beard, grown out along the chin.
        for i in range(205):
            a = i * 2.399
            k = (i + 0.64) / 205
            color = vary([salt, lock, hair, hair, lock][i % 5])

            def wave(t):
                angle = a + (0.143 + 0.074 * cos(i)) * sin(t * 8 + i) + 0.34 * t
                p = dome(angle, k + (0.209 - k * 0.113) * sin(4 * t - 0.34))
                return p + V(
                    (
                        0.014 * sin(t * 14 + i),
                        0.014 * cos(t * 14 + i),
                        0.013 * sin(t * 8 + i) + 0.007,
                    )
                )

            path = [wave(j / 15) for j in range(16)]
            strand(path, rand(0.0025, 0.0069), shade(color, 0.7), 22)
            strand(
                [p + V((0.002 * cos(i), -0.003, 0.0035)) for p in path],
                0.00121,
                color,
                22,
            )
        for j in range(56):
            # A few wind-separated silver wisps comb forward over the temples.
            a = (j - 27) * 0.041
            strand(
                [
                    dome(a + 0.193, 0.403),
                    dome(a + 0.224, 0.212) - 0.015 * Y,
                    dome(a + 0.164, 0.081) - 0.021 * Y,
                    dome(a + 0.03, 0.013) - 0.012 * Y,
                    dome(a, 0) + V((0.014 * sin(j), -0.009, -0.021 * cos(j))),
                ],
                rand(0.001, 0.0023),
                vary(salt if j % 5 == 1 else lock),
                17,
            )
        for s in (-1, 1):
            for i in range(194):
                z = rand(-238, -52)
                x = rand(max(1, 139 + 0.735 * (z + 68)), section(z)[0] * 0.979)
                if z > -179 and x < 91:
                    continue
                p = facepos(s * x, z, 2)
                h = rand(0.017, 0.038) * (1.1 - 0.31 * x / 160)
                path = [
                    p
                    + V(
                        (
                            s * (0.0042 * sin(i + 10 * t) - 0.011 * t * t + 0.013 * t),
                            -0.017 * t - 0.006 * sin(pi * t),
                            -h * t,
                        )
                    )
                    for t in [0, 0.19, 0.38, 0.61, 0.8, 1]
                ]
                strand(
                    path,
                    rand(0.0013, 0.0037),
                    vary([hair, lock, lock, salt][i % 4], 0.48),
                    10,
                )
            for i in range(32):
                p = facepos(s * (3 + i * 0.73), -122 - rand(1, 21), 6)
                strand(
                    [
                        p,
                        p + V((s * 0.013, -0.009, -0.005)),
                        p + V((s * 0.023, -0.008, -0.012)),
                        p
                        + V(
                            (
                                s * (0.031 + 0.011 * cos(i)),
                                0.001,
                                -0.031 + 0.012 * cos(i),
                            )
                        ),
                    ],
                    rand(0.0011, 0.0031),
                    vary(hair if i % 3 else lock),
                    12,
                )
    turn = Q(Z, 0.326 if kora else -0.32) @ Q(X, -0.039 if kora else 0.17)
    for j in range(first, len(points)):
        points[j] = head + turn @ (points[j] - head)

    # Two road coats. The two front falls and two back pleats
    # are cut free at the waist so that each knee can clear its own panel.
    calf = (0.066, 0.034, 0.017)
    coat = (0.026, 0.025, 0.024) if kora else (0.018, 0.017, 0.016)
    length_skirt = 0.797 if kora else 0.711
    leather = (0.036, 0.024, 0.016)

    def scarf(u, v):
        return shade(
            (0.183, 0.092, 0.031) if kora else (0.019, 0.017, 0.017),
            0.9 + 0.19 * cos(46 * v + 4 * u) + 0.122 * sin(131 * u + v * 21),
        )

    def vest(u, v):
        return shade(
            (0.202, 0.141, 0.084) if kora else (0.034, 0.027, 0.021),
            0.94 + 0.176 * sin(52 * v - 9 * u) + 0.124 * cos(63 * u + 17 * v),
        )

    def grain(u, v):
        k = (
            0.904
            + 0.191 * sin(72 * v - 3 * u)
            + 0.125 * sin(117 * v + 2 * u)
            + 0.149 * cos(55 * u - v * 7)
        )
        if kora:
            return shade(coat, k + 0.14 * cos(u * 123 + v * 74))
        fleck = max(
            0,
            (
                sin(u * 49 + 15 * cos(v * 7))
                + sin(v * 47 + 11 * cos(24 * u))
                + 0.8 * sin(u * 272 - v * 513)
                - 0.981
            )
            * 0.391,
        )
        return mix(shade(coat, k), (0.146, 0.129, 0.058), fleck)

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
            (0, 0, 1.511, 0.172 if kora else 0.207, 0.165),
            (0, 0, 1.659, 0.192 if kora else 0.229, 0.159),
            (0, 0, 1.737, 0.148, 0.121),
            (0, 0, 1.772, 0.093, 0.087),
        ],
        vest,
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
            r = (
                (0.092 if kora else 0.116)
                + (0.018 if kora else 0.024) * cos(tau * v)
                + 0.008 * j
                + 0.008 * sin(7 * a + 2 * j)
            )
            return V(
                (
                    r * sin(a),
                    -0.026 - r * cos(a),
                    1.819
                    - 0.028 * j
                    + 0.021 * sin(tau * v)
                    - (0.044 + j * 0.027) * cos(a)
                    + 0.031 * sin(a) * (-1) ** j,
                )
            )

        shell(9, 46, neckerchief, scarf, 0, True)
        trim(lambda t: neckerchief(t, 0.12), 0.0022, collar, 39)
    for s in (-1, 1):

        def welt(u, v):
            a = s * (0.514 + 0.224 * u + (pi - 0.472 - 0.224 * u) * v)
            x, y, z, w, d = [
                spline(vals, u)
                for vals in zip(
                    (0, 0.003, 1.711, 0.195 if kora else 0.229, 0.146),
                    (0, 0.013, 1.601, 0.214 if kora else 0.235, 0.177),
                    (0, 0.013, 1.389, 0.195, 0.163),
                    (0, 0.016, 1.223, 0.18, 0.147),
                )
            ]
            r = 0.009 * sin(18 * a + 4 * u)
            return V((sin(a) * (w + r), y - cos(a) * (d + r), z))

        shell(32, 21, welt, grain, 1, s > 0, 0.36)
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
            if not kora:
                ps = [
                    V((s * x, y, z))
                    for x, y, z in [
                        (0.105, 0.118, 1.732),
                        (0.124, 0.051, 1.768),
                        (0.13, -0.159, 1.715),
                        (0.083, -0.211, 1.622),
                        (0.032, -0.198, 1.567),
                    ]
                ]
            return spline(ps, u) + (v - 0.5) * V((s * 0.085, -0.029, 0.054))

        shell(6, 22, lapel, grain, 1, s > 0, 0.31)
        for i in (0, 1):
            trim(lambda t: lapel(t, i), 0.0048, leather, 21)
        stitches(lambda t: lapel(t, 0.928), 33, 0.0015, brown)
        medallion(lapel(0.577, 0.714), -Y, 0.014, brass)

    # The standing collar stops below the nape; two separate pack straps pass
    # over the shoulders outside it, then buckle just above the lower rib.
    def collarwall(u, v):
        t = 0.893 + v * (tau - 1.786)
        r = 0.127 + 0.023 * u + 0.011 * cos(4 * t - u)
        return V(
            (
                r * sin(t),
                -0.018 - r * cos(t),
                1.723
                + (0.113 if kora else 0.062) * u
                - 0.044 * cos(t)
                + 0.012 * sin(3 * t + u),
            )
        )

    shell(39, 13, collarwall, grain, 0, False, 0.324)
    trim(lambda v: collarwall(1, v), 0.0061, calf, 44)
    stitches(lambda v: collarwall(0.927, v), 41, 0.00167, brown)
    for s in (-1, 1):

        def strap(u, v):
            path = [
                V((s * x, y, z))
                for x, y, z in [
                    (0.193, 0.249, 1.312),
                    (0.204, 0.186, 1.648),
                    (0.163, 0.118, 1.751),
                    (0.161, 0.017, 1.787),
                    (0.157, -0.091, 1.75),
                    (0.164, -0.154, 1.631),
                    (0.183, -0.139, 1.497),
                    (0.214, -0.094, 1.373),
                    (0.202, 0.095, 1.291),
                    (0.19, 0.223, 1.292),
                ]
            ]
            return spline(path, u) + (v - 0.5) * V(
                (s * (0.05 if kora else 0.068), 0.008, 0.04 * fade(u, 0.649, 0.91))
            )

        shell(9, 54, strap, hide, 1, s < 0, 0.33)
        for edge in (0, 1):
            trim(lambda t: strap(t, edge), 0.0041, calf, 55)
            stitches(lambda t: strap(t, 0.093 + 0.814 * edge), 51, 0.00133, brown)
        for i in range(2):
            p = strap(0.519 + 0.107 * i, 0.5)
            ring(
                p,
                X * 0.039 + Z * 0.035,
                X * 0.039 - Z * 0.035,
                0.0043,
                steel if kora else brass,
                4,
                5,
            )
            rod(p - 0.027 * Z, p + 0.027 * Z, 0.0028, brass)
        for i in range(5):
            medallion(strap(0.395 + i * 0.058, 0.5), -Y, 0.0073, brass)

        def sash(u, v):
            return spline(
                [
                    V((s * x, y, z))
                    for x, y, z in [
                        (0.161, -0.137, 1.614),
                        (0.091, -0.188, 1.513),
                        (-0.074, -0.206, 1.403),
                        (-0.181, -0.139, 1.326),
                    ]
                ],
                u,
            ) + (v - 0.5) * V((-0.023 * s, 0, 0.038))

        if kora or s < 0:
            shell(5, 28, sash, hide, 1, s < 0)
            for e in (0, 1):
                trim(lambda t: sash(t, e), 0.0025, brown, 28)
            stitches(lambda t: sash(t, 0.15), 26, 0.00134, linen)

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
                    else (0.51 + 0.247 * u if kora else 0.229 + 0.105 * u) * (1 - v)
                    + 1.558 * v
                )
                r = (0.01 + 0.021 * u) * (
                    0.429 * sin(14 * a + u * 4) + 0.251 * cos(27 * a - 3 * u)
                )
                return V(
                    (
                        (0.196 + (0.206 if kora else 0.139) * u + r) * sin(a),
                        0.015
                        + u * 0.039
                        - (
                            0.162
                            + 0.125 * u
                            + r
                            + 0.062 * sin(pi * u * 0.844) * max(0, cos(a))
                        )
                        * cos(a),
                        1.242
                        - length_skirt * u
                        + 0.026 * u * cos(4 * a)
                        + 0.017 * s * u,
                    )
                )

            shell(41, 43, panel, grain, 0, s > 0, 0.38)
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
                (0, 0.002, 1.171 + 0.053 * j, 0.201, 0.185),
                (0, 0.003, 1.217 + 0.053 * j, 0.198, 0.184),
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
            V((-0.027, -0.188, 1.202 + j * 0.053)),
            0.034 * X + 0.025 * Z,
            0.034 * X - 0.025 * Z,
            0.0042,
            brass,
            4,
            5,
        )

    def pebble(p, r, warm=False):
        def facet(u, v):
            k = 1 + 0.061 * cos(9 * v + 4 * u) + 0.043 * sin(21 * v - 5 * u)
            return p + k * r * V(
                (
                    sin(pi * u) * cos(tau * v),
                    0.786 * sin(pi * u) * sin(tau * v),
                    -0.719 * cos(pi * u),
                )
            )

        def quartz(u, v):
            t = (0.157, 0.138, 0.12) if warm else (0.105, 0.099, 0.088)
            return shade(
                t,
                0.91
                + 0.27 * sin(47 * u + 4 * sin(11 * v))
                + 0.24 * cos(14 * v + 11 * u),
            )

        shell(26, 16, facet, quartz, 1, False, 0.36)
        for j in range(2):
            pipe(
                lambda t: facet(0.461 + 0.057 * sin(t * 12 + j) + j * 0.041, t),
                r * 0.025,
                gold if warm else brown,
                4 if warm else 0,
                41,
                4,
            )
        for j in range(11):
            bead(
                facet(rand(0.19, 0.83), rand(0, 1)),
                r * rand(0.017, 0.037),
                vary(linen),
                0,
                5,
            )

    def label(p, tilt):
        d = Q(Y, tilt)
        x = d @ X
        z = d @ Z
        oval(p, x * 0.028, Y * 0.007, z * 0.063, linen, 1, 10, 7)
        ring(p + z * 0.041, 0.008 * x, 0.009 * z, 0.0026, brass, 12, 5)
        for j in range(3):
            a = p + x * (0.011 - 0.009 * j) - z * 0.008
            line(
                [
                    a - 0.007 * Y + z * 0.012,
                    a - 0.009 * Y,
                    a - z * (0.009 + 0.006 * j) - 0.007 * Y,
                ],
                0.00193,
                soot,
            )

    hinge("Bag", V((0.219, -0.091, 1.226)))
    satchel(V((0.233, -0.054, 1.113)), 0.067, 0.123, 0.13)
    ring(V((0.248, -0.143, 1.21)), 0.031 * X, 0.028 * Z, 0.004, brass, 18)
    if kora:
        hinge("Tags", V((0.061, -0.191, 1.221)))
        for j in range(2):
            p = V((0.062 + 0.028 * j, -0.218, 1.161 - 0.021 * j))
            ring(p, X * 0.019, Z * 0.034, 0.005, steel, 21)
            rod(p + 0.024 * Z, p + 0.064 * Z, 0.005, leather)
        bind("Body")
        for j in range(3):

            def rope(t):
                a = t * tau
                return V(
                    (
                        0.206 * sin(a),
                        -0.201 * cos(a),
                        1.27 + 0.037 * sin(a + j * 1.771) + 0.005 * cos(61 * a + j),
                    )
                )

            pipe(rope, 0.0068, brown, 0, 97, 6)
        for j in range(2):
            p = V((-0.056 + 0.039 * j, -0.202, 1.252))
            ring(p, 0.042 * X + Z * 0.019, 0.019 * Z - X * 0.007, 0.0045, brown, 16, 6)
        bind("Spine")
        satchel(V((0.007, 0.254, 1.451)), 0.204, 0.087, 0.229)
        satchel(V((-0.072, 0.339, 1.463)), 0.111, 0.044, 0.089)
        for j in range(5):
            bottom = V((-0.103 + 0.061 * j, 0.264 + 0.044 * cos(j * 4), 1.39))
            axis = V((0.031 * j + 0.033, 0.027, 0.464 + rand(-0.07, 0.065)))
            top = bottom + axis
            d = axis.normalized()
            x = d.cross(Y).normalized()
            y = d.cross(x)
            rod(bottom, top, 0.0227, vary(brown), 1, 7, 16)
            for a in (0.153, 0.546, 0.716, 0.951):
                ring(bottom + axis * a, 0.023 * x, 0.023 * y, 0.0039, brass, 14)
            for k in range(4):
                rod(
                    bottom + x * (0.0079 * k - 0.013),
                    top + x * (0.0079 * k - 0.013) + d * rand(0.027, 0.066),
                    0.0042,
                    shade(steel, 0.34),
                    3,
                )
            bead(top, 0.016, soot)
        # Five hinged lengths carry the surveyor's twenty dyed intervals.
        # Stiff strips meet on brass rivets; a split tassel falls from the last.
        prev = "Spine"
        tick = [
            (0.216, 0.138, 0.062),
            (0.022, 0.022, 0.018),
            (0.207, 0.041, 0.021),
            (0.032, 0.024, 0.018),
            (0.217, 0.151, 0.088),
        ]

        def ribbon(u, v):
            return V(
                (
                    0.279 + 0.098 * sin(2.513 * u) + 0.113 * u,
                    0.297 + 0.174 * u + 0.028 * sin(9 * u),
                    1.704 - 1.206 * u,
                )
            ) + (v - 0.5) * V((0.055, 0.045 * cos(5 * u), 0.008 * sin(9 * u)))

        rod(V((0.14, 0.313, 1.629)), ribbon(0, 0.5), 0.011, leather)
        ring(ribbon(0, 0.5), X * 0.042, Z * 0.022, 0.0051, brass)
        for i in range(5):
            name = f"Trail.{i}"
            hinge(name, ribbon(i * 0.2, 0.5), prev)
            prev = name
            for j in range(4):
                k = i * 4 + j

                def span(u, v):
                    return ribbon((k + u) / 20, v)

                shell(8, 6, span, tick[k % 5], 0, False, 0.37)
                for e in (0, 1):
                    trim(lambda t: span(t, e), 0.0022, leather, 6)
                    stitches(lambda t: span(t, 0.084 + 0.832 * e), 5, 0.00114, brown)
                rod(span(0.01, 0), span(0.01, 1), 0.0026, calf)
                for a in (0.096, 0.904):
                    bead(span(0.026, a), 0.0042, brass, 3, 6)
        p = ribbon(1, 0.5)
        rod(p, p - 0.036 * Z, 0.012, linen)
        for i in range(38):
            q = p + V((rand(-0.032, 0.032), rand(-0.027, 0.027), rand(-0.151, -0.114)))
            strand(
                [
                    p - 0.021 * Z,
                    p - 0.047 * Z,
                    p.lerp(q, 0.621) + rand(-0.006, 0.006) * X,
                    q,
                ],
                rand(0.0018, 0.0044),
                vary(brown),
                9,
            )
    else:
        # A frame of peeled saplings with paired lashings. A clear recess
        # above the centre stone keeps the nape distinct from the load.
        bind("Spine")
        for s in (-1, 1):
            a = V((s * 0.223, 0.293, 1.099))
            top = a + Z * 0.863
            rod(a, top, 0.019, shade(brown, 0.59))
            for i in range(3):
                z = 1.152 + 0.371 * i
                p = V((s * 0.223, 0.293, z))
                for j in range(5):
                    ring(
                        p + Z * (0.009 * (j - 2)),
                        0.031 * X,
                        0.031 * Y,
                        0.0048,
                        leather if j % 2 else brown,
                        16,
                        5,
                    )
                medallion(p + 0.034 * Y, Y, 0.014)
                if s < 0:
                    rod(p - X * 0.027, p + X * 0.477, 0.016, leather)
        satchel(V((0, 0.255, 1.327)), 0.204, 0.094, 0.192)
        satchel(V((0.019, 0.373, 1.359)), 0.159, 0.053, 0.149)
        for s in (-1, 1):
            satchel(V((s * 0.233, 0.277, 1.299)), 0.066, 0.097, 0.139)
        for k in range(3):
            p = V(((k - 1) * 0.134, 0.297, 1.596 + 0.026 * cos(k * 3)))
            for j in range(2):
                pebble(p + Z * (0.135 * j), 0.073 + 0.008 * cos(k + j))
            for x in (-0.038, 0.038):
                strand(
                    [
                        p + X * x + V((0, 0.028, -0.14)),
                        p + X * x + V((0, 0.091, 0.016)),
                        p + X * x + V((0, 0.062, 0.182)),
                        p + X * x + V((0, 0.001, 0.193)),
                        p + X * x + V((0, -0.084, 0.107)),
                        p + X * x + V((0, -0.08, -0.066)),
                    ],
                    0.008,
                    leather,
                    18,
                    7,
                )
            for j in range(3):
                ring(
                    p + Z * (0.029 + 0.011 * j),
                    X * 0.082,
                    Y * 0.093,
                    0.0046,
                    brown,
                    20,
                    5,
                )
        # Rolled wool slung under the frame, waxed buckles on each end.
        p = V((0, 0.306, 1.077))
        rod(p - 0.203 * X, p + 0.203 * X, 0.074, grain, 0, 27, 26)
        for side in (-1, 1):
            q = p + 0.203 * X * side
            oval(q, 0.017 * X, 0.074 * Y, 0.074 * Z, grain, 0, 17, 11)
            for j in range(3):
                r = 0.025 + 0.017 * j
                ring(q + 0.014 * side * X, r * Y, r * Z, 0.003, leather, 19, 5)
            q = p + 0.132 * X * side
            for j in (-1, 0, 1):
                ring(q + X * j * 0.009, Y * 0.079, Z * 0.079, 0.0053, leather, 23, 6)
            rod(q + Z * 0.037, q + Z * 0.193, 0.016, leather)
            medallion(q + Y * 0.082, Y, 0.018, brass)
        for j in range(4):
            p = V(
                (
                    (j - 1.5) * 0.094,
                    -0.212 + 0.028 * abs(j - 1.5),
                    1.44 + 0.008 * sin(j),
                )
            )
            pebble(p + Z * 0.081, 0.053)
            satchel(p, 0.052, 0.061, 0.063)
            trim(
                lambda t: p + V((0.053 * cos(t * tau), 0.065 * sin(t * tau), 0.026)),
                0.0055,
                calf,
                18,
            )
            medallion(p - Y * 0.066, -Y, 0.011)
        bind("Body")
        for j in range(4):
            p = V((0.173 + 0.027 * j, -0.189 + 0.016 * j, 1.063))
            rod(p - 0.171 * Z, p + 0.087 * Z, 0.014, steel, 3)
            ring(p + 0.055 * Z, 0.021 * X, 0.021 * Y, 0.006, brass, 18)
            if not j:
                rod(
                    p + 0.078 * Z - 0.053 * X,
                    p + 0.078 * Z + 0.053 * X,
                    0.022,
                    steel,
                    3,
                )
        for j in range(2):
            p = V((0.211 + 0.035 * j, 0.421, 1.223 + 0.035 * j))
            rod(p + Z * 0.035, p + V((-0.073, -0.043, 0.149)), 0.0036, brown)
            label(p, 0.241 - 0.06 * j)
        hinge("Tags", V((0, -0.201, 1.226)))
        for j in range(4):
            p = V((0.038 * (j - 1.5), -0.24, 0.993 + 0.027 * sin(j * 2)))
            rod(p + 0.039 * Z, p + V((0, 0.033, 1.211 - p.z)), 0.0038, leather)
            label(p, 0.31 * cos(j))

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
        for j in range(6):

            def wrap(u, v):
                t = 0.032 + 0.068 * j + 0.069 * u + 0.073 * v
                a = tau * u
                return boot(t, u) + (0.008 + 0.001 * j) * V((sin(a), -cos(a), 0))

            shell(5, 32, wrap, vest if kora else grain, 0, True, 0.43)
            trim(lambda t: wrap(t, 0.955), 0.0026, leather, 34)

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
    for s in (-1, 1):
        h = str(s)
        a = V((s * (0.203 if kora else 0.231), -0.006, 1.678))
        b = (
            V((0.297 if kora else 0.341, 0.013 if kora else -0.096, 1.349))
            if s == 1
            else V((-0.291 if kora else -0.331, -0.042, 1.352))
        )
        if kora:
            c = V((0.343, -0.069, 1.063)) if s == 1 else V((-0.367, -0.348, 1.436))
        else:
            c = V((0.179, -0.287, 1.166)) if s == 1 else V((-0.351, -0.363, 1.296))
        arms[s] = a, b, c
        hinge("Arm." + h, a, "Spine")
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

        upper = sleeve(a, b, 0.073 if kora else 0.093, grain)
        oval(b, 0.074 * X, 0.068 * Y, 0.071 * Z, grain)
        hinge("Forearm." + h, b, "Arm." + h)
        fore = sleeve(b, c, 0.067 if kora else 0.086, grain)

        def cuff(u, v):
            p = fore(0.233 + 0.741 * u, v)
            return p.lerp(b.lerp(c, 0.233 + 0.741 * u), -0.127 + 0.191 * u**4)

        shell(29, 16, cuff, grain, 1, True, 0.382)
        for j in (0.026, 0.113, 0.891, 0.966):
            trim(lambda t: cuff(j, t), 0.0048, calf, 28)
        trim(lambda t: cuff(t, s * 0.223), 0.005, calf, 17)
        studs(lambda t: cuff(t, s * 0.223), 5, 0.006, brass)
        stitches(lambda t: cuff(t, s * 0.239), 17, 0.00132, brown)
        shell(23, 4, lambda u, v: c.lerp(cuff(1, v), u), collar, 0)
        oval(c, 0.042 * X, 0.041 * Y, 0.043 * Z, skin, 0, 15, 9)
        hinge("Hand." + h, c, "Forearm." + h)
        if kora:
            grip = (
                c + V((-0.017, -0.087, -0.017))
                if s < 0
                else c + V((0.004, -0.041, -0.08))
            )
        else:
            grip = (
                c + V((-0.016, -0.086, 0.016))
                if s < 0
                else c + V((-0.061, -0.033, 0.035))
            )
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
            if not kora and s < 0:
                return spline(path, u) + w * X * cos(tau * v) + k * Z * sin(tau * v)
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
                if not kora and s < 0:
                    p = palm + (1.5 - i) * X * 0.023
                    path = [
                        p + V((0.005 * t, -y, z + 0.006 * cos(i)))
                        for t, (y, z) in enumerate(
                            [
                                (0.013, 0.004),
                                (0.048, -0.003),
                                (0.073, 0.009),
                                (0.086, 0.028),
                                (0.091, 0.047),
                            ]
                        )
                    ]
                elif kora and s > 0:
                    curl = 1 - 0.081 * i
                    path = [
                        p + V((x, -0.01 + 0.005 * i, z * curl))
                        for x, z in [
                            (0.021, 0.003),
                            (0.019, -0.027),
                            (0.009, -0.064),
                            (-0.004, -0.088),
                            (-0.023, -0.097),
                        ]
                    ]
                else:
                    path = [
                        p + X * (s * x) + d * y + side * z
                        for x, y, z in [
                            (0.026, 0.002, 0),
                            (0.024, 0.024, 0.001),
                            (0.004, 0.039, 0.002),
                            (-0.018, 0.031, 0.004),
                            (-0.026, 0.009, 0.005),
                        ]
                    ]
                line(
                    [
                        c - 0.011 * d + 0.022 * s * X,
                        p - 0.027 * d + 0.018 * s * X,
                        path[0] + s * 0.006 * X,
                    ],
                    0.0022,
                    mix(skin, flesh, 0.311),
                    0,
                    8,
                    5,
                )
            elif not kora and s < 0:
                path = [
                    palm + V(a)
                    for a in [
                        (0.019, 0.012, 0),
                        (0.037, 0.005, 0.016),
                        (0.051, -0.005, 0.037),
                        (0.053, -0.027, 0.042),
                    ]
                ]
            elif kora and s > 0:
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

    if kora:
        hinge("Staff", hook, "Hand.-1")
        foot = V((hook.x + 0.009, hook.y - 0.031, 0.046))
        crown = hook + Z * 0.419
        rod(foot + 0.086 * Z, crown, 0.022, hide, 1, 47, 19)
        loft(
            [
                row(foot, 0.002, 0.002),
                row(foot + Z * 0.073, 0.019, 0.019),
                row(foot + Z * 0.177, 0.026, 0.026),
            ],
            steel,
            3,
            15,
            8,
        )
        for t in (0.151, 0.381, 0.697, 0.784, 0.93, 0.969):
            p = foot.lerp(crown, t)
            for j in (-1, 1):
                ring(p + Z * 0.014 * j, 0.023 * X, 0.023 * Y, 0.0035, brass, 17, 5)
            medallion(p - 0.022 * Y, -Y, 0.009, steel)
        for i in range(8):
            ring(
                hook + Z * (0.074 + 0.009 * i),
                X * 0.023,
                Y * 0.023,
                0.0047,
                brown,
                16,
                5,
            )
        pipe(
            lambda t: spline(
                [
                    crown - Z * 0.107,
                    crown - Z * 0.014,
                    crown + X * 0.014,
                    crown + X * 0.074,
                ],
                t,
            ),
            0.022,
            steel,
            3,
            21,
            8,
        )
        rod(crown + X * 0.073, crown + X * 0.073 - Z * 0.019, 0.016, brass)
        origin = foot
        # One fresh section of the following road opens at each planted beat.
        for i in range(8):
            hinge(f"Route.{i}", origin, None)

            def flag(u, v):
                a = tau * v
                x, y = cos(a), sin(a)
                return origin + V(
                    (
                        0.217
                        * x
                        * max(0.0001, abs(x)) ** (-0.561)
                        * sin(u * pi) ** 0.214,
                        0.081
                        * y
                        * max(0.0001, abs(y)) ** (-0.55)
                        * sin(u * pi) ** 0.27,
                        0.062 * (u - 0.5) + 0.008 * sin(a * 7 + 0.3 * i),
                    )
                )

            shell(24, 9, flag, (0.075, 0.056, 0.035), 1, False, 0.62)
            for s in (-1, 1):
                line(
                    [
                        origin + s * X * 0.123 + Y * 0.037 + Z * 0.041,
                        origin + X * 0.083 * s + Z * 0.046,
                        origin - Y * 0.041 + Z * 0.04,
                    ],
                    0.0072,
                    glow,
                    4,
                    8,
                    5,
                )
            for j in range(9):
                p = origin + V(
                    (rand(-0.24, 0.24), rand(-0.087, 0.087), rand(0.042, 0.129))
                )
                lozenge(p, X * 0.011, Y * 0.009, Z * 0.024, brass)
    else:
        origin = hook + V((-0.022, -0.019, 0.058))
        hinge("Stone", origin, "Hand.-1")
        pebble(origin, 0.054, True)
        # Warmth lifted from the held stone travels as concentric traces,
        # then resolves into a cairn of thin glowing mineral bands.
        for i in range(7):
            hinge(f"Heat.{i}", origin, None)
            rx = 0.14 - 0.012 * i
            for j in range(3):

                def trace(t):
                    a = tau * t + 0.57 * i
                    return origin + V(
                        (
                            (rx + 0.007 * j) * cos(a),
                            0.066 * sin(a),
                            0.049 * sin(a * 3 + j) + 0.077 * cos(a),
                        )
                    )

                pipe(trace, 0.004 if j else 0.008, glow if j else gold, 4, 27, 5)
            for j in range(9):
                a = tau * j / 9
                p = origin + V(
                    (rx * cos(a), 0.066 * sin(a), 0.071 * cos(a) + rand(-0.081, 0.081))
                )
                oval(p, 0.009 * X, 0.013 * Y, 0.017 * Z, brass, 3, 7, 5)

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
                (0.845, 0.536, 0.197, 1) if kora else (1, 0.376, 0.082, 1)
            )
            shader.inputs["Emission Strength"].default_value = 1.65 if kora else 2.18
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
        weigh = (
            pulse(1, 9, 14, 22) if kora and attack else attack * pulse(2, 14, 19, 31)
        )
        draw = attack * (pulse(6, 18, 22, 32) if kora else pulse(11, 26, 32, 48))
        plant = attack * (pulse(17, 31, 46, 67) if kora else pulse(22, 43, 58, 78))
        strike = attack * (pulse(21, 32, 39, 55) if kora else pulse(30, 43, 51, 68))
        settle = attack * (pulse(44, 49, 55, 69) if kora else pulse(52, 60, 71, 83))
        win = action == "Victory"
        survey = win * pulse(3, 23, 56, 86) if kora else win * pulse(5, 34, 79, 97)
        decree = win * pulse(21, 39, 55, 77) if kora else win * pulse(36, 58, 66, 84)
        recoil = (action == "Hit") * pulse(0, 6, 8, 21)
        fall = beat("Yield", 0.01, 0.713)
        bow = beat("Yield", 0.33, 0.984)
        q = Q(Z, 0.086 * walk + 0.137 * draw + (0.113 if kora else 0.092) * strike) @ Q(
            X, 0.059 * plant + 0.082 * fall
        )
        sq = Q(
            X,
            0.129 * plant
            + (0.116 if kora else 0.082) * strike
            - 0.108 * draw
            - 0.149 * decree
            + 0.399 * bow
            - 0.229 * recoil
            - 0.024 * idle,
        ) @ Q(
            Z,
            -0.162 * walk
            + (0.245 if kora else 0.327) * strike
            + (-0.244 if kora else -0.237) * draw
            + 0.226 * recoil
            - 0.232 * survey,
        )
        shift = V(
            (
                0.021 * walk - 0.048 * plant,
                -(0.189 if kora else 0.236) * plant
                - 0.107 * strike
                + 0.097 * recoil
                - 0.069 * fall,
                -0.041 * walk * walk
                - 0.032 * step
                - (0.083 if kora else 0.043) * plant
                - 0.046 * strike
                - 0.069 * recoil
                - 0.327 * fall
                - 0.014 * idle,
            )
        )
        key("Body", q, shift)
        key("Spine", sq)
        key(
            "Head",
            Q(
                Z,
                (0.219 if kora else 0.071) * idle
                + (-0.217 if kora else 0.164) * plant
                - 0.112 * strike
                + (-0.194 if kora else -0.149) * draw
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
                - 0.413 * fall
                + 0.127 * recoil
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
                - (0.21 if kora else 0.382) * fall
                + 0.136 * recoil
                + 0.037 * idle
                - 0.153 * survey,
            )
            @ Q(Y, 0.158 * wave + 0.128 * strike + 0.084 * survey),
        )
        if kora:
            for j in range(5):
                # The tail of the ribbon lags the hips through every reversal.
                lag = attack * (
                    pulse(9 + 2 * j, 19 + 2 * j, 22 + 2 * j, 34 + 2 * j)
                    - pulse(23 + 2 * j, 36 + 2 * j, 44 + 2 * j, 59 + 2 * j)
                )
                sway = (
                    0.081 * step * sin(r - 0.631 * j)
                    + 0.031 * idle * cos(j)
                    + 0.169 * lag
                    + 0.096 * recoil
                    + 0.064 * survey
                )
                key(
                    f"Trail.{j}",
                    Q(X, sway + 0.119 * fall)
                    @ Q(Y, -0.072 * plant - 0.064 * fall - 0.071 * walk + 0.032 * wave)
                    @ Q(Z, 0.085 * wave - 0.096 * lag),
                )
        for s in (-1, 1):
            h = str(s)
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
                return hip + axis + extra if arm else hip + k + extra

            lead = s < 0
            goal = legs[s][-1] + V(
                (
                    s * (0.073 * plant * lead + 0.037 * fall),
                    0.167 * s * stride
                    + (
                        -(0.316 if kora else 0.336) * plant - 0.293 * fall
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
                                if kora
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
            if s < 0 and kora:
                # Raise the surveyor's crook, plant it on the next square, reset.
                lift = (
                    step * 0.109
                    + 0.226 * draw
                    + 0.124 * recoil
                    + 0.307 * decree
                    + 0.079 * settle
                )
                orient = Q(
                    X,
                    0.139 * walk
                    + 0.097 * draw
                    - 0.061 * strike
                    - 0.79 * fall
                    - 0.28 * survey
                    + 0.018 * idle,
                ) @ Q(Y, 0.116 * recoil - 0.166 * draw + 0.066 * strike + 0.323 * bow)
                goal = wrist + V(
                    (
                        0.047 * walk - 0.137 * draw + 0.069 * strike,
                        -0.061 * stride
                        - 0.046 * idle
                        - 0.238 * plant
                        - 0.093 * strike
                        - 0.196 * fall,
                        lift - 0.027 * plant - 0.172 * fall,
                    )
                )
                base = goal + orient @ (foot - wrist)
                # The tip, rather than the wrist, defines the planting plane.
                touch = 0.002 + 0.099 * step + 0.051 * abs(walk) + lift + 0.174 * fall
                goal += Z * (touch - base.z)
            elif s < 0:
                # Keep the warm pebble cupped level from study through release.
                orient = Q(
                    Z, 0.152 * walk + 0.313 * draw - 0.126 * strike + 0.29 * survey
                ) @ Q(
                    X, -0.169 * weigh - 0.23 * decree + 0.091 * strike + 0.093 * recoil
                )
                goal = wrist + V(
                    (
                        0.021 * walk + 0.07 * idle,
                        0.052 * walk + 0.023 * idle,
                        0.023 * idle + 0.049 * wave,
                    )
                )
                goal = goal.lerp(V((-0.182, -0.381, 1.641)), weigh)
                goal = goal.lerp(V((-0.282, -0.268, 1.574)), draw)
                goal = goal.lerp(V((-0.157, -1.036, 1.323)), strike)
                goal = goal.lerp(V((-0.336, -0.511, 1.203)), settle)
                goal = goal.lerp(V((-0.112, -0.477, 1.607 + 0.172 * decree)), survey)
                goal = goal.lerp(V((-0.253, -0.517, 0.838)), fall)
                goal += V((-0.043, 0.033, 0.122)) * recoil
            elif kora:
                goal = home + V(
                    (
                        0.033 + 0.112 * draw,
                        -0.042 + 0.173 * walk - 0.269 * weigh + 0.109 * strike,
                        0.056 * idle
                        + 0.07 * step
                        + 0.193 * recoil
                        + 0.119 * fall
                        + 0.183 * weigh,
                    )
                )
                goal = goal.lerp(V((0.372, -0.473, 1.956)), survey)
                orient = Q(Y, -0.089 * walk + 0.351 * survey - 0.264 * strike) @ Q(
                    X, 0.18 * walk - 0.849 * survey + 0.226 * draw + 0.397 * fall
                )
            else:
                goal = home + V(
                    (0.017, 0.035 * walk, 0.036 * wave + 0.019 * idle + 0.091 * recoil)
                )
                goal = goal.lerp(V((0.098, -0.367, 1.498)), weigh)
                goal = goal.lerp(V((0.283, -0.226, 1.387)), strike)
                goal = goal.lerp(V((0.123, -0.414, 1.531)), survey)
                orient = (
                    q
                    @ sq
                    @ Q(
                        Y, 0.114 * wave + 0.053 * idle - 0.114 * survey + 0.249 * recoil
                    )
                )
            actual = reach(
                arms[s],
                "Arm.",
                "Forearm.",
                "Hand.",
                goal,
                orient,
                0.634 * s * X - Z + 0.498 * Y,
                True,
            )
            if s < 0:
                release = actual + orient @ (origin - wrist)
            for j in range(5):
                bend = (
                    0.033 * idle
                    + 0.054 * walk
                    - 0.066 * strike
                    + 0.047 * recoil
                    + 0.053 * bow
                ) * (1 - 0.096 * j)
                if kora and s > 0:
                    bend += 0.276 * draw - 0.197 * survey
                key(f"Finger.{h}.{j}", Q(Y, s * bend))
        for i in range(8 if kora else 7):
            if kora:
                prop = f"Route.{i}"
                hit = 30 + 2 * i
                u = attack * pulse(hit - 5, hit, hit + 5, hit + 16)
                visible = attack * pulse(hit - 6, hit - 2, hit + 4, hit + 12)
                target = V(
                    (
                        -0.046 * (7 - i) + 0.109 * sin((7 - i) * 0.8),
                        -1.92 + 0.161 * (7 - i),
                        0.19 - 0.015 * (7 - i),
                    )
                )
                loc = release.lerp(target, u)
                loc.z = max(0.048, loc.z)
                turn = Q(Z, 0.087 * sin(i * 2)) @ Q(X, 0.426 * (1 - u))
            else:
                prop = f"Heat.{i}"
                hit = 40 + 2 * i
                u = attack * pulse(hit - 13, hit, hit + 3, hit + 23)
                visible = attack * pulse(hit - 14, hit - 9, hit + 3, hit + 13)
                target = V(
                    (
                        0.046 * sin((6 - i) * 1.411),
                        -1.83 + 0.094 * (6 - i),
                        0.94 - 0.106 * (6 - i),
                    )
                )
                loc = release.lerp(target, u) + V(
                    (0.161 * sin(pi * u), 0, 0.319 * sin(pi * u))
                )
                turn = Q(Y, 0.292 * i + 3.817 * u) @ Q(X, 0.466 * sin(pi * u))
            size = 0.0001 + visible * (0.146 + 0.854 * u)
            key(prop, turn, loc - origin)
            b = rig.pose.bones[prop]
            b.scale = (size,) * 3
            b.keyframe_insert("scale", frame=round(f * t))

    bake(rig, durations, pose)
