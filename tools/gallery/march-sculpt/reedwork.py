"""Reed Sisters of Dunmire. The healer and the charm weaver."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z


def build(title, original_sha, painting, paint_sha, durations):
    weaver = title == "Nima Reed"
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
    rng = random.Random(2195 if weaver else 7831)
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
        # Invert the tilt of the loom worker’s head. Compensate for the
        # foreshortening on her far cheek and nose before sampling the paint.
        if weaver:
            x = -abs(x)
            xp = 529.6 + 0.307 * x + 0.096 * z + 4.2 * g(x, z + 93, 41, 31)
            yp = 166.9 - 0.277 * z + 0.088 * x
        else:
            xp = 501.4 + 0.302 * x - 0.009 * z
            yp = 194.1 - 0.309 * z - 0.004 * x
        i, j = int(xp), int(yp)
        return tuple(
            (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
            + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i))
            * (yp - j)
        )

    mm = 0.000448 if weaver else 0.000477

    def pt(x, y, z):
        return head + mm * V((x, y, z))

    skin = (0.167, 0.073, 0.038) if weaver else (0.186, 0.088, 0.046)

    profiles = [
        (-281, 1, -147, 0.1),
        (-270, 61, -132, 74),
        (-242, 91, -98, 112),
        (-207, 133, -67, 149),
        (-173, 151, -39, 175),
        (-121, 172, -18, 195),
        (-79, 184, -3, 213),
        (-41, 192, 4, 218),
        (0, 189, 11, 219),
        (59, 185, 14, 224),
        (114, 185, 19, 221),
        (176, 171, 17, 197),
        (234, 138, 24, 161),
        (271, 62, 24, 89),
        (283, 1, 24, 1),
    ]
    if weaver:
        profiles = [
            (z, w + 9 * exp(-(((z + 199) / 55) ** 2)), y, d) for z, w, y, d in profiles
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
            + 31 * g(x, z + 38, 27, 52)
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
        f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
        if weaver:
            f -= (
                13 * g(x - 124, z + 68, 61, 63)
                + 14 * g(x - 93, z + 136, 44, 64)
                + 6 * g(x - 118, z + 159, 9, 16)
            )
            f += 6 * g(x, z + 36, 26, 61) - 13 * g(x - 31, z + 93, 21, 17)
        else:
            f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
                x - 88 + 0.324 * (z + 158), z + 151, 9, 48
            )
            f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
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
            shade(skin, 0.711 + 0.079 * cos(9 * v + u * 3)),
            shade(pigment(x, z), 0.391 if weaver else 0.404),
            exposed,
        )

    bind("Head")
    first = len(points)
    shell(149, 127, skinpoint, complexion, 0, False, 0.051)
    for s in (-1, 1):

        def aperture(u, v):
            x = 37 + 91 * u
            z = (17 if weaver else 5) * u - 8 + sin(pi * u) * (-13 + 33 * v)
            return facepos(
                s * x, z, 1.753 + 9 * sin(pi * u) * (0.811 + 0.247 * sin(v * pi))
            )

        def gaze(u, v):
            x, y, z = (aperture(u, v) - head) / mm
            d = ((abs(x) - 81 - s * 1.5) ** 2 + (z - 2) ** 2) ** 0.5
            if d < 8:
                return black
            if d < 16:
                return (0.026, 0.018, 0.013)
            if d < 17.2:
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
        bead(aperture(0.49 + 0.023 * s, 0.697) - Y * 0.0008, 0.00146, wax, 2, 8)
        for j in range(19):
            x = 21 + j * 5.9
            z = (
                34 + 23 * sin(j * pi / 18) if weaver else 31 + 15 * sin(j * pi / 18)
            ) + 5 * s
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
        x = (153 if weaver else 143) * (u - 0.5)
        z = (
            -169
            + ((17 - 9 * u) if weaver else 6) * abs(2 * u - 1) ** 2
            + sin(pi * u)
            * (((21 if weaver else 21) if k else -29) * v + 2.46 * cos(5 * pi * u) * v)
        )
        return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))

    for k in (0, 1):

        def tone(u, v):
            x, y, z = (mouth(u, v, k) - head) / mm
            return mix((0.094, 0.029, 0.016), pigment(x, z), 0.174 + 0.28 * v)

        shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
    line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)

    # Lay coils on the dome along two perpendicular tangents. The headcloth
    # gathers the healer's braid, leaving a few silver flyaways behind her ears.
    hair = (0.006, 0.004, 0.003)
    lock = (0.021, 0.014, 0.011)

    def cap(a, t):
        theta = (1.76 - 0.732 * cos(a) + 0.046 * cos(5 * a)) * t
        return pt(
            216 * sin(theta) * sin(a), 27 - 271 * sin(theta) * cos(a), 295 * cos(theta)
        )

    shell(
        64,
        26,
        lambda u, v: cap(tau * v, u),
        lambda u, v: shade(hair, 0.811 + 0.326 * cos(74 * v + 7 * u)),
        0,
        True,
    )
    if weaver:
        for i in range(211):
            a = 2.399963 * i
            v = ((i + 0.13) / 211) ** 0.54
            p = cap(a, v)
            n = (p - head).normalized()
            h = V((cos(a), sin(a), 0))
            b = h.cross(n).normalized()
            r = rand(0.008, 0.019)
            theta = rand(1, 4)

            def coil(t):
                k = theta + t * rand(8.9, 9.1)
                return (
                    p
                    + n * (0.038 * sin(pi * t) - 0.013)
                    + r * (h * cos(k) + b * sin(k))
                    + 0.036 * (t - 0.5) * b
                )

            ps = [coil(j / 13) for j in range(14)]
            strand(ps, rand(0.006, 0.013), vary(hair, 0.639), 16, 6)
            strand([q + n * 0.009 for q in ps], 0.0017, vary(lock, 0.72), 16, 4)
            if (17 * i + 113) % 16 == 0:
                ring(ps[7], 0.011 * b, 0.011 * n, 0.0029, gilt, 12, 4)
        for s in (-1, 1):
            for i in range(9):
                p = pt(s * 179, -94 + 4 * i, 66)
                strand(
                    [
                        p,
                        p + s * 0.007 * X + 0.021 * Y - 0.023 * Z,
                        p - 0.003 * X - 0.048 * Z,
                        p - 0.063 * Z - 0.011 * Y,
                        p - 0.038 * Z - 0.024 * Y,
                        p + 0.008 * Y - 0.073 * Z,
                    ],
                    rand(0.0013, 0.0054),
                    vary(lock),
                    18,
                    5,
                )
            e = pt(213 * s, -16, -124)
            ring(e, 0.006 * X, 0.015 * Z, 0.0021, gilt, 16, 5)
            for i in range(3):
                leaf(
                    e - 0.013 * Z,
                    V((s * (i - 1) * 0.015, -0.009, -0.046 + 0.005 * i)),
                    0.006,
                    -Y,
                    brass,
                )
        for i in range(13):
            p = cap(0.137 + 0.56 * i, 0.712 + 0.143 * cos(i))
            strand(
                [
                    p.lerp(head, -0.29 * sin(t * pi))
                    + 0.018 * V((sin(9 * t), cos(t * 7), -0.79 * t))
                    for t in [j / 9 for j in range(10)]
                ],
                0.00153,
                vary(lock),
                14,
                4,
            )
        for j in range(3):
            p = pt(j * 58 - 87, -229, 204)
            strand(
                [
                    p
                    + V(
                        (
                            0.009 * sin(1.24 * k + j),
                            -0.006 * cos(0.7 * k),
                            -0.004 * k + 0.008 * cos(1.24 * k + j),
                        )
                    )
                    for k in range(13)
                ],
                0.0035,
                vary(hair),
                24,
                5,
            )
    else:
        for s in (-1, 1):
            for i in range(29):

                def braid(t):
                    a = t * 2.31
                    k = t * 34 + i * 0.218
                    return cap(
                        a * s, 0.976 + 0.052 * sin(k) + rand(-0.023, 0.031)
                    ).lerp(head, -0.059 - 0.067 * cos(k))

                ps = [braid(j / 30) for j in range(31)]
                strand(ps, rand(0.002, 0.005), vary(lock if i % 6 else linen), 33, 5)
            for i in range(7):
                strand(
                    [
                        pt(s * (199 + 13 * sin(j + i)), rand(-76, -42), 25 - 21 * j)
                        for j in range(12)
                    ],
                    0.00096,
                    vary(lock),
                    18,
                    4,
                )

        def wrap(u, v):
            a = tau * v
            t = (1.461 - 0.498 * cos(a) + 0.052 * sin(4 * a) + 0.023 * sin(7 * a)) * u
            r = (
                1
                + 0.031 * sin(26 * u + 4 * sin(a) + 2 * cos(5 * a))
                + 0.014 * sin(47 * u - 6 * a)
            )
            return pt(
                r * 254 * sin(t) * sin(a),
                37 - r * 307 * sin(t) * cos(a),
                r * 336 * cos(t),
            )

        def flax(u, v):
            return shade(
                (0.071, 0.058, 0.042),
                0.842
                + 0.258 * sin(37 * u - 8 * cos(tau * v))
                + 0.138 * sin(117 * v - 16 * u),
            )

        shell(64, 48, wrap, flax, 0, True, 0.331)
        for j in range(4):

            def fold(u):
                return wrap(0.979 - 0.121 * j + 0.039 * sin(2 * tau * u + j), u).lerp(
                    head, -0.019
                )

            trim(fold, 0.0044, leather, 63)
            stitches(lambda t: fold(t).lerp(head, -0.031), 89, 0.0012, linen)
        oval(pt(0, 209, -132), 0.056 * X, 0.066 * Y, 0.071 * Z, flax)
    turn = (
        Q(Z, 0.298 if weaver else -0.071)
        @ Q(Y, 0.301 if weaver else -0.019)
        @ Q(X, 0.061 if weaver else -0.041)
    )
    for j in range(first, len(points)):
        points[j] = head + turn @ (points[j] - head)

    # Split marsh apron. The two front falls and two back pleats
    # are cut free at the waist so that each knee can clear its own panel.
    calf = (0.066, 0.034, 0.017)
    coat = (0.028, 0.024, 0.022) if weaver else (0.028, 0.026, 0.014)
    leather = (0.036, 0.024, 0.016)

    def oily(u, v):
        return shade(
            leather,
            0.978
            + 0.231 * sin(52 * u - 12 * v)
            + 0.247 * cos(53 * v + 11 * u)
            + 0.149 * sin(75 * u - 62 * v),
        )

    length_skirt = 0.833 if weaver else 0.901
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
            (0, 0.004, 1.289, 0.146, 0.131),
            (0, 0, 1.511, 0.178, 0.159),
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

        shell(9, 46, neckerchief, grain, 0, True)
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
    # Hand-tied lattice or the healer's double strap, fastening at the back.
    reed = (0.177, 0.098, 0.038)
    dried = (0.267, 0.177, 0.083)
    if weaver:
        for s in (-1, 1):
            hinge("Cape." + str(s), V((s * 0.153, 0.012, 1.717)), "Spine")

            def cape(u, v):
                t = pi * v
                d = sin(pi * u * 0.5)
                return V(
                    (
                        s * (0.066 + 0.094 * u + (0.089 + 0.159 * d) * sin(t)),
                        0.014
                        - (0.178 + 0.041 * u) * cos(t)
                        + 0.009 * sin(13 * t - 4 * u) * u,
                        1.762
                        - 0.203 * u
                        + 0.061 * sin(t)
                        - 0.018 * cos(t)
                        + 0.011 * sin(9 * t + u) * u,
                    )
                )

            shell(33, 16, cape, grain, 0, s > 0, 0.349)
            for i in range(17):
                v = (i + 0.15) / 17
                line(
                    [
                        cape(u, v).lerp(spine, -0.031)
                        for u in (0.039, 0.378, 0.58, 0.793, rand(0.98, 1.23))
                    ],
                    rand(0.0027, 0.0051),
                    vary(reed, 0.56),
                    1,
                    9,
                    5,
                )
            for j in range(14):
                c = vary(dried if j % 3 == 0 else reed, 0.63)
                trim(
                    lambda t: cape((j + 0.4) / 14 + 0.043 * sin(10 * t + j), t).lerp(
                        spine, -0.037 - 0.019 * cos(t * 17 * pi)
                    ),
                    0.0033,
                    c,
                    27,
                )
            for i in range(5):
                v = (i + 0.61) / 5
                trim(
                    lambda u: cape(u, v + 0.116 * u).lerp(spine, -0.059),
                    0.0041,
                    calf,
                    13,
                )
                trim(
                    lambda u: cape(u, v - 0.073 * u).lerp(spine, -0.059),
                    0.0031,
                    dried,
                    13,
                )
        bind("Spine")
        for s in (-1, 1):
            line(
                [
                    V((s * 0.052 * (-1) ** j, -0.166, 1.687 - 0.061 * j))
                    for j in range(7)
                ],
                0.0054,
                leather,
                1,
                21,
                6,
            )
            for j in range(6):
                ring(
                    V((s * 0.052, -0.161, 1.687 - 0.061 * j)),
                    0.011 * X,
                    0.011 * Z,
                    0.0026,
                    brass,
                    10,
                    4,
                )
    else:
        for s in (-1, 1):

            def strap(u, v):
                ps = [
                    V((s * x, y, z))
                    for x, y, z in [
                        (0.194, 0.112, 1.235),
                        (0.084, 0.183, 1.441),
                        (-0.118, 0.144, 1.696),
                        (-0.143, 0.009, 1.793),
                        (-0.121, -0.14, 1.704),
                        (-0.061, -0.18, 1.626),
                        (0.043, -0.202, 1.461),
                        (0.193, -0.18, 1.201),
                    ]
                ]
                return (
                    spline(ps, u)
                    + V((s * 0.039, 0, 0.031 * cos(tau * u))) * (v - 0.5)
                    - Y * (s * 0.008)
                )

            shell(6, 41, strap, hide, 1, s > 0, 0.376)
            for j in (0, 1):
                trim(lambda t: strap(t, j), 0.0031, calf, 44)
                stitches(lambda t: strap(t, 0.093 + 0.811 * j), 62, 0.00141, brown)
            ring(
                strap(0.687, 0.5),
                0.028 * X + 0.024 * s * Z,
                0.021 * X - 0.024 * s * Z,
                0.0035,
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
                a = s * (1.463 + 1.708 * v if back else 0.036 + 1.55 * v)
                r = (0.01 + 0.021 * u) * (
                    0.429 * sin(14 * a + u * 4) + 0.251 * cos(27 * a - 3 * u)
                )
                return V(
                    (
                        (0.186 + 0.166 * u + r) * sin(a),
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
            # Overlap one cut apron and one hanging selvage across the walking slit.
            # Displace the worn edge along the drape, then pick out split threads.
            if not back:

                def patch(u, v):
                    w = v * (0.47 if s < 0 else 0.61) + (0.047 if s < 0 else 0.184)
                    p = panel(u * (0.913 - 0.059 * v * s + 0.041 * sin(pi * v)), w)
                    p += V(
                        (
                            s * 0.011 * (0.6 + v),
                            -0.024 - 0.007 * sin(17 * v + 4 * u),
                            0.024 * v,
                        )
                    )
                    return p

                def worn(u, v):
                    dye = (
                        (0.019, 0.021, 0.014)
                        if not weaver and s < 0
                        else (0.033, 0.024, 0.019)
                    )
                    return shade(
                        dye,
                        0.93
                        + 0.257 * cos(37 * v + 2 * sin(17 * u))
                        + 0.061 * sin(62 * v + u)
                        + 0.479 * u**12,
                    )

                shell(24, 27, patch, worn, 0, s > 0, 0.47)
                for i in (0, 1):
                    trim(lambda t: patch(t, i), 0.0036, calf, 28)
                    stitches(lambda t: patch(t, 0.049 + 0.902 * i), 29, 0.0016, linen)
                for j in range(37):
                    v = (j + 0.053) / 37
                    p = patch(0.99, v)
                    line(
                        [
                            p,
                            p - 0.023 * Z,
                            p + rand(-0.013, 0.013) * X - rand(0.026, 0.069) * Z,
                        ],
                        0.0016,
                        vary(coat),
                        0,
                        4,
                        4,
                    )
            for j in range(22):
                v = (j + 0.191) / 22
                p = panel(0.99, v)
                rod(
                    p,
                    p + rand(-0.009, 0.009) * X - rand(0.028, 0.079) * Z,
                    0.0019,
                    vary(leather),
                    0,
                    2,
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

    def knot(p, x, z, r):
        for i in range(4):
            a = i * pi / 4 + 0.13
            d = x * cos(a) + z * sin(a)
            t = x * sin(a) - z * cos(a)
            for j in (-1, 1):
                rod(
                    p + r * (j * t * 0.287 - d),
                    p + r * (j * t * 0.287 + d),
                    0.0037,
                    vary(dried),
                    1,
                    1,
                    5,
                )
        for i in range(2):
            for j in range(4):

                def where(k):
                    a = k * pi / 2 + i * pi / 4
                    return p + (x * cos(a) + z * sin(a)) * 0.699 * r

                rod(where(j), where(j + 1), 0.0042, vary(reed), 1, 2, 5)

    def bottle(p, r):
        glass = (0.034, 0.043, 0.036)

        def pot(u, v):
            a = tau * v
            w = (
                spline([0.02, 0.88, 1, 1, 0.96, 0.94, 0.61, 0.48, 0.56, 0.57, 0.01], u)
                * r
            )
            return p + Z * (u - 0.5) * r * 3.77 + w * (X * sin(a) - Y * cos(a))

        shell(15, 17, pot, glass, 2, False, 0.276)
        rod(p + 1.711 * r * Z, p + 2.167 * r * Z, 0.456 * r, brown, 1, 2, 9)
        for u in (0.748, 0.794, 0.841):
            trim(lambda t: pot(u, t), r * 0.084, linen, 14)
        trim(lambda t: pot(0.389 + 0.039 * sin(tau * t), t), r * 0.156, calf, 13)

    def bird(p, r):
        oval(p, 0.043 * r * X, 0.072 * r * Y, 0.041 * r * Z, reed, 0, 13, 8)
        for i in range(8):
            ring(
                p + r * (0.052 - i * 0.014) * Y,
                r * (0.042 - 0.00089 * abs(4 - i) ** 2) * X,
                r * (0.044 - 0.00108 * abs(4 - i) ** 2) * Z,
                0.0034 * r,
                vary(dried),
                12,
                4,
            )
        h = p + (0.032 * Z - 0.061 * Y) * r
        bead(h, 0.029 * r, dried, 1, 11)
        for s in (-1, 1):
            bead(h + r * (s * 0.024 * X + 0.007 * Z - 0.013 * Y), 0.006 * r, dark)
        lozenge(h - r * 0.044 * Y, 0.009 * r * X, 0.011 * r * Z, 0.025 * r * Y, brass)
        for i in range(5):
            leaf(
                p + 0.051 * r * Y,
                (0.097 * Y + 0.021 * Z + 0.022 * (i - 2) * X) * r,
                0.013 * r,
                Z,
                dried,
            )

    if weaver:
        hinge("Jars", V((0.193, -0.133, 1.182)))
        satchel(V((0.207, -0.117, 1.067)), 0.071, 0.077, 0.136)
        for i in range(3):
            p = V((0.249 + 0.048 * i, -0.172 + 0.086 * i, 1.021 - 0.058 * i))
            line(
                [p + 0.048 * Z, V((0.162, -0.126, 1.249)), p + 0.114 * Z], 0.0076, calf
            )
            bottle(p, 0.044)
        hinge("Straw", V((-0.158, -0.144, 1.193)))
        for i in range(9):
            p = V((-0.167 - 0.011 * i, -0.136 + 0.007 * i, 1.217))
            line(
                [
                    p,
                    p + V((-0.092, -0.042, -0.216 - 0.021 * i)),
                    p + V((-0.028, -0.113, -0.237 - 0.016 * i)),
                    p + V((0.036, -0.048, -0.161)),
                    p,
                ],
                0.0052,
                vary(reed),
                1,
                24,
                5,
            )
        for i in range(4):
            p = V(
                (-0.316 + 0.024 * i, -0.188 - 0.036 * i, 0.736 + 0.086 * sin(i * 2.57))
            )
            rod(p, V((-0.181, -0.131, 1.224)), 0.0046, reed)
            knot(p, X, Z, 0.097)
        hinge("Charms", V((-0.027, -0.168, 1.207)))
        for i in range(3):
            p = V((-0.109 + 0.073 * i, -0.241, 1.106 - 0.036 * (i % 2)))
            rod(p, p + V((0, 0.071, 0.146)), 0.0056, calf)
            bird(p, 0.621)
        ring(V((0.104, -0.213, 1.143)), 0.032 * X, 0.057 * Z, 0.0049, brass)
    else:
        hinge("Jars", V((0.193, -0.133, 1.182)))
        p = V((0.237, -0.189, 0.962))
        satchel(p, 0.169, 0.091, 0.152)
        for j in range(4):
            v = V(
                (
                    0.121 + 0.071 * j,
                    -0.194 + 0.026 * sin(2 * j),
                    1.139 + 0.012 * (j % 3),
                )
            )
            bottle(v, 0.031 + 0.003 * (j % 2))
            satchel(v - 0.074 * Z, 0.038, 0.043, 0.047)
        for j in range(3):
            v = p + X * (j - 1) * 0.093 - 0.087 * Y
            satchel(v, 0.045, 0.025, 0.067)
            medallion(v - 0.032 * Y, -Y, 0.014)
            ring(v + 0.051 * Z - 0.012 * Y, 0.042 * X, 0.023 * Y, 0.005, calf, 17, 6)
        for i in (-1, 1):
            line(
                [
                    p + 0.126 * i * X,
                    p + 0.116 * Z + 0.136 * i * X,
                    V((0.183, -0.159, 1.233)),
                ],
                0.013,
                calf,
            )
        for i in (-1, 1):

            def hem(t):
                return p + V(
                    (i * 0.131, -0.085 - 0.008 * sin(pi * t), -0.102 + t * 0.221)
                )

            trim(hem, 0.0056, calf, 13)
            stitches(lambda t: hem(t) + X * i * 0.009, 12, 0.0013, linen)
            trim(
                lambda t: p + V((0.139 * (2 * t - 1), -0.091, i * 0.113)),
                0.0041,
                calf,
                18,
            )
        for j in range(3):
            line(
                [
                    p + V((-0.111, -0.091, 0.15)),
                    p + V((0.012, -0.117, 0.14 - 0.008 * j)),
                    p + V((0.136, -0.087, 0.141)),
                ],
                0.0047,
                calf,
                1,
                13,
                5,
            )
        medallion(p + 0.107 * Z - 0.099 * Y - 0.081 * X, -Y, 0.039, calf)
        hinge("Straw", V((-0.158, -0.144, 1.193)))
        for i in range(13):
            a = V((-0.166, -0.118, 1.211))
            b = a + V((rand(-0.125, -0.049), rand(-0.076, 0.032), rand(-0.296, -0.199)))
            rod(a, b, 0.0046, vary(reed), 1, 1, 5)
            leaf(b, (b - a) * 0.184, 0.012, -Y, brown)
        hinge("Charms", V((0.084, 0.192, 1.549)), "Spine")
        satchel(V((0.068, 0.201, 1.498)), 0.184, 0.093, 0.197)
        for i in range(16):
            a = V((0.157, 0.207, 1.574))
            b = V((rand(0.187, 0.397), rand(0.181, 0.317), rand(1.804, 2.071)))
            line([a, a.lerp(b, 0.671) - 0.024 * X, b], 0.0035, vary(reed), 1, 8, 5)
            for j in range(11):
                k = rand(0.413, 1)
                p = a.lerp(b, k) - sin(k * pi) * 0.024 * X
                tip = p + V(
                    (rand(-0.04, 0.04), rand(-0.043, 0.043), rand(0.021, 0.074))
                )
                rod(p, tip, 0.0017, reed, 1, 1, 4)
                leaf(p, tip - p, 0.011, Y, vary((0.132, 0.112, 0.033)))
                if j % 3 == 0:
                    bead(tip, 0.0067, vary(dried), 1, 6)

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
        a = V((s * 0.215, -0.006, 1.678))
        b = V((0.307, 0.019, 1.349)) if s == 1 else V((-0.316, 0.004, 1.352))
        if weaver:
            c = V((0.299, -0.285, 1.389)) if s == 1 else V((-0.088, -0.283, 1.353))
        else:
            c = V((0.382, -0.178, 1.081)) if s == 1 else V((-0.301, -0.246, 1.389))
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
        if not weaver:
            for j in range(5):
                trim(
                    lambda t: fore(
                        0.213 + 0.031 * j + 0.024 * sin(tau * t + j), t
                    ).lerp(b.lerp(c, 0.218 + 0.03 * j), -0.161),
                    0.0087,
                    vary(linen),
                    23,
                )
        shell(23, 4, lambda u, v: c.lerp(cuff(1, v), u), collar, 0)
        oval(c, 0.042 * X, 0.041 * Y, 0.043 * Z, skin, 0, 15, 9)
        hinge("Hand." + h, c, "Forearm." + h)
        if weaver:
            grip = c + V((-0.019 * s, -0.092, -0.029))
        else:
            grip = (
                c + V((-0.006, -0.037, -0.088))
                if s == 1
                else c + V((0.026, -0.104, -0.018))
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
                if s == 1 and not weaver:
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
                            (0.021, 0.001, 0),
                            (0.025, 0.029, 0.001),
                            (0.004, 0.054, 0.002),
                            (-0.021, 0.045, 0.004),
                            (-0.034, 0.014, 0.005),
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
            elif s == 1 and not weaver:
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

    if weaver:
        # The frame turns on the left hand. Her free hand traces individual
        # paths across the warp, then comes away at the instant of release.
        pivot = palms[1]
        hinge("Loom", pivot, "Hand.1")
        across = pivot - palms[-1]
        rise = V((0.086, -0.038, 0.293))

        def rail(u, v):
            return palms[-1] + u * across + rise * v - 0.018 * Y

        for i in (0, 1):
            rod(rail(i, -0.112), rail(i, 1.073), 0.0147, calf, 1)
            rod(rail(-0.049, i), rail(1.049, i), 0.0154, brown, 1)
            for j in (0, 1):
                for k in range(4):
                    p = rail(i, j) + (-0.012 + 0.008 * k) * X
                    ring(p, 0.019 * Y, 0.021 * Z, 0.004, linen, 12, 4)
        for j in range(14):
            u = (j + 1) / 15
            rod(rail(u, 0), rail(u, 1), 0.0018, vary(linen), 0, 2, 5)
        for j in (0.13, 0.22, 0.71, 0.91):
            rod(rail(0, j), rail(1, j), 0.0031, vary(reed), 0, 3, 5)
        knot(rail(0.463, 0.478) - 0.009 * Y, X, Z, 0.107)
        origin = rail(0.463, 0.478) - 0.031 * Y
        hinge("Wren", origin, None)
        bird(origin, 1.121)
        for s in (-1, 1):
            p = origin + 0.021 * s * X
            hinge("Wing." + str(s), p, "Wren")
            for i in range(9):
                d = V(
                    (s * (0.268 - 0.016 * i), -0.081 + 0.028 * i, 0.037 * cos(i * 0.28))
                )
                leaf(p, d, 0.031, Z, reed)
                rod(p, p + d, 0.0035, dried, 1 if i % 3 else 4, 2, 5)
            line(
                [p, p + 0.118 * s * X - 0.033 * Y, p + 0.239 * s * X - 0.061 * Y],
                0.0065,
                dried,
                4,
                13,
                5,
            )
    else:
        pivot = palms[-1]
        hinge("Poultice", pivot, "Hand.-1")
        up = V((-0.277, -0.073, 0.958))
        right = up.cross(-Y).normalized()
        for j in range(8):
            p = (
                pivot
                + 0.007 * Y
                - (0.004 + 0.003 * j) * right
                + rand(-0.019, 0.019) * Y
            )
            d = (up - rand(-0.071, 0.161) * X).normalized()
            b = p + d * rand(0.231, 0.411)
            rod(p - d * 0.116, b, 0.007, vary(dried), 1, 4, 6)
            rod(b, b + 0.002 * d, 0.0041, dark, 0, 1, 6)
        for j in range(2):
            p = pivot + 0.026 * right + 0.024 * Y * (1 - 2 * j) + up * (0.069 * j)
            rod(p - 0.113 * up, p + 0.127 * up, 0.031, linen, 0, 3, 17)
            for k in range(9):
                q = p + up * (-0.106 + 0.027 * k)
                ring(q, 0.032 * right, 0.032 * Y, 0.0043, vary(bone), 16, 5)

            def spiral(t):
                a = t * 9 * pi
                return (
                    p + 0.128 * up + (0.001 + t * 0.032) * (cos(a) * right + sin(a) * Y)
                )

            trim(spiral, 0.004, bone, 54)
        origin = V((0, 0, 0.026))
        for i in range(6):
            hinge("Sedge." + str(i), origin, None)
            for j in range(6):
                p = origin + V((rand(-0.039, 0.039), rand(-0.039, 0.039), 0))
                b = p + V(
                    (
                        rand(-0.181, 0.181),
                        rand(-0.127, 0.129),
                        rand(0.137, 0.312) + 0.047 * i,
                    )
                )
                line(
                    [p, p.lerp(b, 0.462) - 0.053 * X, b],
                    0.0062,
                    dried,
                    4 if j % 3 == 0 else 0,
                    7,
                    5,
                )
                leaf(p, b - p, 0.025, -Y, (0.141, 0.183, 0.047))
                oval(b, 0.014 * X, 0.014 * Y, 0.036 * Z, dried, 4, 7, 4)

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
        ("Marsh light", 0, 0.413),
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
        if name == "Marsh light":
            shader.inputs["Emission Color"].default_value = (
                (0.472, 0.816, 0.24, 1) if not weaver else (1, 0.387, 0.082, 1)
            )
            shader.inputs["Emission Strength"].default_value = 1.46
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
        weigh = attack * pulse(1, 9, 13, 24)
        draw = (
            attack * pulse(6, 16, 21, 29) if weaver else attack * pulse(8, 18, 24, 34)
        )
        plant = attack * (pulse(11, 23, 38, 58) if weaver else pulse(17, 31, 47, 70))
        strike = attack * (pulse(18, 28, 36, 48) if weaver else pulse(22, 35, 41, 59))
        settle = attack * (pulse(38, 47, 50, 64) if weaver else pulse(43, 56, 59, 72))
        win = action == "Victory"
        survey = win * pulse(2, 22, 55, 76)
        decree = win * pulse(24, 42, 53, 74)
        recoil = (action == "Hit") * pulse(0, 6, 8, 21)
        fall = beat("Yield", 0.01, 0.713)
        bow = beat("Yield", 0.33, 0.984)
        q = Q(Z, 0.073 * walk + 0.195 * draw - 0.167 * strike) @ Q(
            X, 0.059 * plant + 0.082 * fall
        )
        sq = Q(
            X,
            0.121 * plant
            + (0.059 if weaver else 0.283) * strike
            - 0.108 * draw
            - 0.149 * decree
            + 0.399 * bow
            - 0.229 * recoil
            - 0.024 * idle,
        ) @ Q(
            Z,
            -0.138 * walk
            + (0.173 if weaver else -0.396) * strike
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
                + 0.127 * plant
                + 0.123 * strike
                - 0.271 * draw
                + 0.244 * weigh
                + 0.369 * survey
                - 0.501 * decree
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
            "Jars",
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
            "Straw",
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
            "Charms",
            Q(
                X,
                -0.353 * walk
                - 0.268 * draw
                - 0.19 * strike
                - (0.951 if weaver else 0.093) * fall
                + 0.112 * recoil
                + 0.053 * idle
                - 0.181 * survey
                - 0.118 * plant,
            )
            @ Q(Y, 0.189 * wave + 0.221 * strike + 0.12 * survey),
        )
        for s in (-1, 1):
            h = str(s)
            if weaver:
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
                        -(0.293 if weaver else 0.408) * plant - 0.293 * fall
                        if lead
                        else 0.273 * fall
                    ),
                    0.126 * max(0, s * walk) ** 2
                    + (
                        0.132
                        * attack
                        * (
                            (
                                pulse(11, 16, 18, 23) + pulse(38, 46, 48, 58)
                                if weaver
                                else pulse(17, 23, 25, 31) + pulse(47, 55, 59, 70)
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
            if weaver:
                orient = (
                    q
                    @ sq
                    @ Q(
                        Y,
                        0.193
                        - 0.427 * draw
                        + 0.306 * strike
                        - 0.218 * settle
                        - 0.542 * decree
                        + 0.088 * idle,
                    )
                    @ Q(X, -0.214 * draw + 0.138 * survey - 0.312 * bow)
                )
                delta = V(
                    (
                        -0.096 * draw - 0.131 * strike + 0.055 * walk,
                        -0.083 - 0.102 * strike - 0.093 * draw - 0.048 * idle,
                        0.083 * draw
                        + 0.218 * strike
                        + 0.176 * survey
                        + 0.098 * decree
                        + 0.103 * recoil
                        - 0.156 * settle,
                    )
                )
                goal = (
                    home + delta + (orient @ (wrist - pivot) - q @ sq @ (wrist - pivot))
                )
                if s < 0:
                    goal += orient @ (
                        across
                        * (
                            0.176 * weigh
                            + 0.609 * draw
                            - 0.179 * strike
                            + 0.344 * survey
                        )
                        + rise * (0.493 * draw + 0.137 * weigh + 0.492 * survey)
                    )
                    goal += V(
                        (
                            -0.143 * strike - 0.094 * settle,
                            -0.048 * strike + 0.061 * draw - 0.093 * settle,
                            -0.123 * strike,
                        )
                    )
            elif s < 0:
                goal = home + V(
                    (
                        -0.015 - 0.132 * draw - 0.176 * strike - 0.111 * settle,
                        -0.075 - 0.075 * walk - 0.011 * idle,
                        0.023 * idle
                        + 0.127 * weigh
                        + 0.217 * survey
                        + 0.119 * recoil
                        - 0.179 * strike,
                    )
                )
                orient = (
                    q
                    @ sq
                    @ Q(
                        Y,
                        -0.109 * idle - 0.411 * strike + 0.132 * draw + 0.379 * decree,
                    )
                    @ Q(X, -0.118 * survey + 0.332 * walk - 0.287 * bow)
                )
            else:
                goal = home + V(
                    (
                        0.061,
                        -0.073 - 0.124 * walk - 0.011 * idle,
                        0.026 * idle + 0.116 * recoil + 0.057 * step,
                    )
                )
                goal = goal.lerp(V((0.233, -0.338, 1.306)), weigh)
                goal = goal.lerp(V((0.438, -0.471, 1.667)), draw)
                goal = goal.lerp(V((0.127, -0.987, 0.898)), strike)
                goal = goal.lerp(V((0.456, -0.519, 1.044)), settle)
                goal = goal.lerp(V((0.137, -0.369, 1.479 + 0.308 * decree)), survey)
                orient = (
                    q
                    @ sq
                    @ Q(
                        X,
                        -0.577 * draw
                        - 0.815 * strike
                        - 0.363 * survey
                        - 0.213 * walk
                        + 0.207 * weigh,
                    )
                    @ Q(Y, 0.255 * strike)
                )
            actual = reach(
                arms[s],
                "Sleeve.",
                "Forearm.",
                "Hand.",
                goal,
                orient,
                0.78 * s * X - Z + 0.42 * Y,
                True,
            )
            if weaver and s == 1:
                release = actual + orient @ (origin - wrist)
            for j in range(5):
                bend = (
                    0.047 * idle
                    + 0.052 * walk
                    - 0.11 * strike
                    + 0.106 * recoil
                    + 0.086 * bow
                ) * (1 - 0.109 * j)
                if weaver and s < 0:
                    bend += 0.173 * draw * sin(j * 1.81 + f * t)
                key(f"Finger.{h}.{j}", Q(Y, s * bend))
        for i in range(1 if weaver else 6):
            if weaver:
                prop = "Wren"
                u = attack * pulse(23, 38, 45, 51)
                visible = attack * pulse(19, 26, 38, 45)
                loc = release.lerp(V((0, -2.219, 1.123)), u) + 0.243 * Z * sin(pi * u)
                key(
                    prop,
                    Q(X, 0.193 * cos(pi * u)) @ Q(Z, 0.123 * sin(pi * 2 * u)),
                    loc - origin,
                )
                for s in (-1, 1):
                    key(
                        "Wing." + str(s), Q(Y, 0.886 * s * visible * sin(t * f * 0.858))
                    )
                size = 0.0001 + visible * (0.43 + 0.57 * u)
            else:
                prop = "Sedge." + str(i)
                hit = 31 + 3 * i
                visible = attack * pulse(hit - 8, hit, hit + 1, hit + 12)
                loc = origin + V((0.103 * sin(pi * i * 0.8), -0.615 - 0.239 * i, 0))
                key(prop, Q(Z, 0.531 * i + 0.333 * visible), loc - origin)
                size = 0.0001 + visible
            b = rig.pose.bones[prop]
            b.scale = (size,) * 3
            b.keyframe_insert("scale", frame=round(f * t))

    bake(rig, durations, pose)
