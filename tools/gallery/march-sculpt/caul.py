"""Bram Caul, Bell Wardens. Blender 4.3 -- original.glb model.glb."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "8ae6b2214e03bf335df23310185696b868cd0234c415358822979b3b250bf39c"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
assert old.data.bones["upper_arm.R"] and old.data.bones["hand.L"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Bram Caul"
joints = rig.data.edit_bones
joints.remove(joints[0])
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(9176)
rand = rng.uniform


def hinge(n, p, parent="Body", axis=Z):
    global joint
    joint = n
    j = joints.new(n)
    j.head = p
    j.tail = p + 0.051 * axis
    if parent:
        j.parent = joints[parent]


def bind(n):
    global joint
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
        brass, gold, 0.56 + 0.213 * sin(v * 7 + u * 12) + 0.139 * cos(32 * v - 6 * u)
    )


def porcelain(u, v):
    return shade(wax, 0.896 + 0.073 * sin(v * 12 + u * 4) + 0.054 * cos(41 * v))


def lining(u, v):
    return shade(coal, 0.811 + 0.394 * sin(7 * v + u))


def leaf(p, d, width, n, c=gold):
    x = d.cross(n).normalized()

    def bud(u, v):
        size = (0.005 + sin(pi * u) ** 0.853) * width
        return p + d * u + size * (x * cos(tau * v) + n * (0.39 * sin(tau * v) + 0.21))

    shell(5, 6, bud, c, 3, x.cross(n).dot(d) < 0)


def lozenge(p, x, y, z, c):
    def cut(u, v):
        a = tau * v
        return p + (1 - abs(2 * u - 1)) * (x * cos(a) + y * sin(a)) + z * (2 * u - 1)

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


# Bram’s near temple is the best source for his complexion. Sample that side
# in portrait units, reconstructing the far cheek and both ears by hand.
import numpy as np

painting = (
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/bell-wardens/bram-caul-v1.png"
)
assert (
    hashlib.sha256(painting.read_bytes()).hexdigest()
    == "0029afd0253b21330292ab2bca9614f7f45aae929146af4bd2a498fec3c6cadd"
)
photo = bpy.data.images.load(str(painting))
pixels = np.empty(len(photo.pixels), dtype=np.float32)
photo.pixels.foreach_get(pixels)
pixels = pixels.reshape(photo.size[1], photo.size[0], 4)[::-1, :, :3]


def pigment(x, z):
    # The painting turns the head 21 degrees toward the left shoulder.
    xp = 439 + (357 - 0.906 * abs(x) - 0.0008 * x * x - 0.035 * z) / 3
    yp = 76 + (351 - z + 0.026 * abs(x)) / 3
    i, j = int(xp), int(yp)
    return tuple(
        (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
        + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i)) * (yp - j)
    )


mm = 0.000502


def pt(x, y, z):
    return head + mm * V((x, y, z))


skin = (0.266, 0.157, 0.111)
profiles = [
    (-254, 0.5, -163, 0.5),
    (-244, 63, -142, 73),
    (-223, 111, -107, 119),
    (-194, 147, -64, 152),
    (-159, 161, -42, 171),
    (-117, 166, -19, 188),
    (-73, 178, -4, 197),
    (-43, 188, 1, 204),
    (0, 181, 11, 209),
    (49, 179, 14, 211),
    (119, 167, 21, 209),
    (174, 159, 21, 194),
    (218, 122, 24, 161),
    (254, 53, 24, 89),
    (261, 1, 24, 1),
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
    f = -16 * g(x - 104, z + 58, 56, 47) + 11 * g(x - 132, z + 129, 39, 46)
    f += 21 * g(x - 79, z - 3, 51, 31) - 17 * g(x - 66, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 36 * g(x, z + 38, 27, 52)
        + 39 * g(x, z + 80, 35, 29)
    )
    f -= 21 * g(x - 29, z + 87, 16, 19) + 19 * g(x, z + 96, 18, 14)
    f += 7 * g(x - (39 - (z + 87) * 0.63), z + 126, 6, 52)
    f -= 17 * g(x, z + 151, 69, 31) + 4 * g(x - 12, z + 118, 6, 16)
    f -= 8 * g(x, z + 221, 63, 18)
    for k in range(3):
        f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


def skinpoint(u, v):
    z = -254 + 515 * u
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
        * fade(z, -251, -217)
        * fade(z, 189, 134)
        * fade(abs(x), 179, 129)
    )
    return mix(
        shade(skin, 0.669 + 0.079 * cos(9 * v + u * 3)),
        shade(pigment(x, z), 0.632),
        exposed,
    )


bind("Head")
first = len(points)
shell(149, 127, skinpoint, complexion, 0, False, 0.051)
for s in (-1, 1):

    def aperture(u, v):
        x = 27 + 87 * u
        z = 6 * u - 7 + sin(pi * u) * (-10 + 26 * v)
        return facepos(
            s * x, z, 1.753 + 11 * sin(pi * u) * (0.811 + 0.247 * sin(v * pi))
        )

    def gaze(u, v):
        x, y, z = (aperture(u, v) - head) / mm
        d = ((abs(x) - 72 - s * 6) ** 2 + (z - 1) ** 2) ** 0.5
        if d < 8:
            return black
        if d < 14:
            return (0.017, 0.021, 0.019)
        if d < 15.9:
            return dark
        return mix((0.218, 0.163, 0.119), flesh, abs(2 * u - 1))

    shell(16, 43, aperture, gaze, 0, s > 0)
    for k in (0, 1):

        def cover(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            q = facepos(x, z + (19 if k else -16) * sin(pi * u), -0.523)
            return p.lerp(q, v) - mm * Y * (4.1 * sin(pi * v) * sin(pi * u))

        def tone(u, v):
            x, y, z = (cover(u, v) - head) / mm
            return mix(flesh, pigment(x, z), 0.463 + 0.496 * v)

        shell(8, 24, cover, tone, 0, (s > 0) == bool(k))
        trim(
            lambda t: aperture(t, k) - Y * 0.0007,
            0.00136 if k else 0.00067,
            dark if k else flesh,
            27,
        )
    bead(aperture(0.473 + 0.057 * s, 0.671) - Y * 0.0008, 0.0015, wax, 2, 8)
    for j in range(19):
        x = 18 + j * 5.1
        z = 22 + 12 * sin(j * pi / 18)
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
    p = facepos(s * 29, -97, 1)
    oval(p, X * 0.0064, Z * 0.0026, Y * 0.0019, dark, 0, 12, 5)
    ear = pt(s * 184, -8, -51)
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
    x = 119 * u - 60
    z = (
        -155
        - 8 * abs(2 * u - 1)
        + sin(pi * u) * ((15 if k else -16) * v + 2.46 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))


for k in (0, 1):

    def tone(u, v):
        x, y, z = (mouth(u, v, k) - head) / mm
        return mix((0.134, 0.047, 0.033), pigment(x, z), 0.36 + 0.57 * v)

    shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)
# Uneven beard shadow below a blunt jaw. Keep a bare island under the lip.
for s in (-1, 1):
    for _ in range(531):
        z = rand(-246, -62)
        x = rand(1, section(z)[0] * 0.953)
        if (
            (z > -198 and x < 67 and (z < -156 or z > -125))
            or (z > -151 and x < 37)
            or (x < 151 + (z + 63) * 1.18 and z > -122)
        ):
            continue
        p = facepos(x * s, z, 0.93)
        q = facepos((x + rand(-2, 3)) * s, z - rand(3, 9), rand(1, 3.1))
        rod(p, q, lambda t: 0.00043 * (1 - 0.86 * t), vary(brown, 0.36), 0, 1, 3)
hair = (0.047, 0.025, 0.014)
lock = (0.099, 0.061, 0.038)
straw = (0.216, 0.136, 0.077)


def cap(a, t):
    theta = (1.661 - 0.891 * cos(a) + 0.132 * cos(2 * a) - 0.051 * sin(4 * a)) * t
    return pt(
        205 * sin(theta) * sin(a), 26 - 247 * sin(theta) * cos(a), 293 * cos(theta)
    )


shell(
    78,
    24,
    lambda u, v: cap(tau * v, u),
    lambda u, v: shade(hair, 1 + 0.23 * sin(81 * v - 4 * u)),
    0,
    True,
)
for i in range(108):
    a = tau * (i + 0.32) / 108
    v = rand(0.014, 0.69)
    end = rand(0.94, 1.133)
    sweep = rand(0.023, 0.32) * cos(a) - 0.15 * sin(a)
    ps = [cap(a - sweep, v).lerp(head, 0.133)]
    for j in range(1, 7):
        f = j / 6
        ps.append(
            cap(a - sweep * (1 - f) + rand(-0.026, 0.026), v + (end - v) * f).lerp(
                head, -0.044 * sin(pi * f) - rand(0.0, 0.061)
            )
        )
    ps[-1] += rand(0.0, 0.013) * (-Z)
    strand(ps, rand(0.005, 0.011), vary(hair, 0.52), 12, 5)
    for j in range(2):
        strand(
            [p.lerp(head, -rand(0.026, 0.081)) for p in ps],
            rand(0.00057, 0.00164),
            vary(lock if j else straw, 0.54),
            10,
            4,
        )
# Broken windward fringe, swept away from the off-center part.
for s in (-1, 1):
    for k in range(24):
        a = s * rand(0.14, 1.56) - 0.47
        ps = [pt(-66, 43, 234), pt(-79, -27, 302)]
        for j in range(1, 7):
            f = j / 6
            ps.append(
                cap(
                    a * (0.42 + 0.58 * f) + 0.361 * (f - 0.571) - 0.096 * sin(pi * f),
                    0.251 + f * (0.679 + rand(-0.056, 0.087)),
                ).lerp(head, -0.127 * sin(pi * f) - 0.049)
            )
        ps[-1] -= Z * rand(0.005, 0.017)
        strand(ps, rand(0.0038, 0.0081), vary(hair, 0.72), 14, 6)
        for j in range(3):
            strand(
                [p.lerp(head, -rand(0.012, 0.073)) for p in ps],
                rand(0.00061, 0.00144),
                vary(lock if j else straw, 0.53),
                12,
                4,
            )
for j in range(27):
    a = rand(-1, 1)
    ps = [
        pt(-64, 35, 231),
        pt(-21 + 47 * a, 61, 297),
        pt(52 * a, 124, 267),
        pt(107 * a, 196, 205),
        pt(116 * a, 233, 121),
        pt(125 * a, 226, 31),
    ]
    strand(ps, rand(0.005, 0.009), vary(hair, 0.557), 11, 5)
    strand(
        [p.lerp(head, -rand(0.037, 0.066)) for p in ps], 0.0014, vary(lock, 0.41), 10, 4
    )
for i in range(17):
    t = i / 16
    ps = [
        pt(x + rand(-12, 12), y + rand(-14, 14), z + rand(-12, 12))
        for x, y, z in [
            (-73, -46, 262),
            (-47, -76, 302),
            (21 + 60 * t, -128, 292 - 29 * t),
            (81 + 51 * t, -147, 262 - 21 * t),
            (126 + 35 * t, -146, 221 - 27 * t),
            (132 + 51 * t, -161, 165 - 16 * t),
        ]
    ]
    strand(ps, rand(0.003, 0.007), vary(hair, 0.53), 12, 5)
    strand(
        [p.lerp(head, -rand(0.023, 0.069)) for p in ps],
        rand(0.0007, 0.0013),
        vary(lock if i % 4 else straw, 0.52),
        12,
        4,
    )
turn = Q(Z, 0.34) @ Q(Y, -0.02)
for j in range(first, len(points)):
    points[j] = head + turn @ (points[j] - head)
# Red linen tabard, smoke-blackened tin and the ash felt mantle.
rust = (0.115, 0.027, 0.016)
pewter = (0.094, 0.087, 0.083)
coat = (0.016, 0.014, 0.014)


def blued(u, v):
    return shade(
        pewter,
        0.9
        + 0.241 * sin(28 * v + 4 * u)
        + 0.22 * cos(38 * u + 51 * v)
        + 0.16 * sin(71 * v),
    )


def worn(u, v):
    return shade(rust, 0.76 + 0.214 * sin(46 * u + 3 * v) + 0.18 * cos(56 * v - 6 * u))


bind("Spine")
loft(
    [
        (0, -0.018, 1.686, 0.098, 0.083),
        (0, -0.02, 1.811, 0.083, 0.074),
        (0, -0.031, 1.915, 0.076, 0.079),
        (0, -0.049, 1.971, 0.079, 0.077),
    ],
    lambda u, v: shade(skin, 0.643 - 0.211 * cos(14 * v + u)),
    0,
    37,
    15,
    0.002,
)
loft(
    [
        (0, 0, 1.219, 0.154, 0.126),
        (0, 0, 1.506, 0.191, 0.131),
        (0, 0, 1.68, 0.232, 0.136),
        (0, 0, 1.769, 0.129, 0.097),
    ],
    grain,
    0,
    37,
    14,
    0.004,
)
plate = loft(
    [
        (0, 0, 1.311, 0.161, 0.134),
        (0, -0.008, 1.385, 0.173, 0.147),
        (0, -0.011, 1.591, 0.212, 0.165),
        (0, 0, 1.668, 0.214, 0.148),
        (0, 0, 1.747, 0.104, 0.097),
    ],
    blued,
    3,
    49,
    24,
    0.0017,
)
for u in (0.037, 0.076, 0.785, 0.992):
    trim(lambda v: plate(u, v), 0.0047, pewter if u > 0.044 else brass, 43)
    studs(lambda v: plate(u + 0.009, v), 24, 0.0047, brass)
trim(lambda u: plate(u, 0), 0.0044, steel, 23)
for k in (-1, 1):
    trim(
        lambda u: plate(0.637 * u + 0.082, k * (0.103 - 0.018 * sin(pi * u))),
        0.0048,
        brass,
        25,
    )
    studs(
        lambda u: plate(0.637 * u + 0.082, k * (0.117 - 0.018 * sin(pi * u))),
        9,
        0.0048,
        brass,
    )
    for _ in range(21):
        t = rand(0.089, 0.521)
        v = rand(0.011, 0.114) * k
        line(
            [plate(t, v), plate(t + 0.023, v + 0.005), plate(t + 0.052, v + 0.014)],
            rand(0.00051, 0.00139),
            vary(steel),
            3,
            4,
            4,
        )
# A low hood scrunched toward the back. The front opens in a V.
for i in range(5):

    def fold(u, v):
        a = tau * u
        r = 0.112 + 0.012 * i + 0.05 * max(0, -cos(a))
        top = (
            1.736
            + 0.013 * i
            - 0.046 * cos(a)
            - 0.077 * max(cos(a), 0) ** 6
            + 0.011 * sin(3 * a + i)
        )
        return V((r * sin(a), -0.009 - r * cos(a), top)) + 0.022 * (
            V((sin(a), -cos(a), 0)) * cos(tau * v) + Z * sin(tau * v)
        )

    shell(9, 51, fold, grain, 0, True)
    trim(lambda v: fold(v, 0.087), 0.0021, collar, 44)
# The upper mantle opens at the shoulder, with weighted drape on each side.
for s in (-1, 1):
    hinge("Cape." + str(s), V((s * 0.133, 0, 1.724)), "Spine")

    def mantle(u, v):
        a = pi * v
        r = 0.154 + 0.178 * u + 0.021 * sin(12 * a + 3 * u) * u
        return V(
            (
                s * (r * sin(a) + 0.033 + 0.099 * u * cos(a)),
                (0.159 + 0.038 * u) * -cos(a) + 0.016 * cos(12 * a + 2 * u) * u,
                1.776 - 0.312 * u - 0.038 * cos(a) + 0.024 * sin(3 * a) + 0.034 * s * v,
            )
        )

    shell(46, 20, mantle, grain, 0, s > 0, 0.34)
    for u in (0.953, 1):
        trim(lambda t: mantle(u, t), 0.0057 if u == 1 else 0.0037, leather, 46)
    stitches(lambda v: mantle(0.969, v), 39, 0.0016, brown)
    trim(lambda u: mantle(u, 0), 0.006, leather, 18)
    for j in range(6):
        f = (j + 0.46) / 6
        line(
            [mantle(u, f) for u in (0.1, 0.25, 0.553, 0.791, 0.978)],
            0.0034,
            coal,
            0,
            13,
            4,
        )
bind("Spine")
for s in (-1, 1):

    def strap(u, v):
        x = s * (-0.171 + 0.383 * u) + 0.029 * (2 * v - 1)
        return V(
            (
                x,
                -0.183
                + 0.071 * (x / 0.211) ** 2
                - 0.021 * (s < 0)
                - 0.031 * sin(pi * u),
                1.774 - 0.361 * u + 0.019 * s * (2 * v - 1),
            )
        )

    shell(6, 22, strap, worn if s == 1 else hide, 1, True)
    for k in (0, 1):
        trim(lambda u: strap(u, k), 0.0047, leather, 22)
        stitches(lambda u: strap(u, 0.086 + 0.828 * k), 17, 0.00136, brown)
medallion(V((0.009, -0.232, 1.611)), -Y, 0.041, brass)


# Separate worn pack, stitched gussets and buckled flap.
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
        stitches(lambda t: bag(0.129 + t * 0.736, 0.49 + s * 0.136), 17, 0.0013, linen)
        trim(lambda t: bag(0.14 + t * 0.72, 0.23 * s), 0.0041, calf)
    trim(lambda t: bag(0.477, 0.304 + 0.392 * t), 0.006, calf)
    stitches(lambda t: bag(0.523, 0.319 + 0.362 * t), 26, 0.0015, brown)
    medallion(center + Y * d, Y, 0.022)


satchel(V((0, 0.215, 1.536)), 0.146, 0.081, 0.131)
bind("Body")
# Free split panels behind the pack, distinct from the two short shoulders.
loft(
    [
        (0, 0.012, 0.994, 0.163, 0.146),
        (0, 0.011, 1.211, 0.18, 0.148),
        (0, 0, 1.359, 0.157, 0.13),
    ],
    grain,
    0,
    32,
    16,
    0.004,
)
for s in (-1, 1):
    hinge("Tail." + str(s), V((s * 0.121, 0.011, 1.188)))

    def panel(u, v):
        t = pi * (0.031 + 0.927 * v)
        return V(
            (
                s * (0.187 + 0.08 * u) * sin(t),
                0.011 - (0.157 + 0.071 * u) * cos(t) + u * 0.013 * sin(16 * t + u),
                1.221
                - u * (0.417 - 0.041 * sin(2 * t) + 0.016 * s + 0.006 * sin(19 * t)),
            )
        )

    shell(49, 21, panel, grain, 0, s > 0, 0.34)
    trim(lambda t: panel(1, t), 0.0055, leather, 47)
    trim(lambda u: panel(u, 0.94), 0.0041, leather)
    stitches(lambda t: panel(0.963, t), 51, 0.0017, brown)
hinge("Tabard", V((0, -0.157, 1.21)))


def tab(u, v):
    return V(
        (
            (v - 0.5) * (0.172 - 0.046 * u) - 0.028 * u,
            -0.167 - 0.081 * u - 0.013 * sin(13 * v + 2 * u),
            1.225 - 0.429 * u + 0.026 * u * sin(tau * v) + 0.004 * u * sin(41 * v),
        )
    )


shell(22, 24, tab, worn, 0, True, 0.36)
for v in (0.021, 0.949):
    trim(lambda u: tab(u, v), 0.0035, calf, 24)
    stitches(lambda u: tab(u, v), 31, 0.0015, brown)
bind("Body")
belt = loft(
    [
        (0, 0, 1.157, 0.194, 0.166),
        (0, 0, 1.201, 0.189, 0.164),
        (0, 0, 1.253, 0.186, 0.161),
    ],
    hide,
    1,
    47,
    8,
)
for u in (0, 0.946):
    trim(lambda t: belt(u, t), 0.0049, calf, 41)
    stitches(lambda t: belt(0.059 + 0.866 * u, t), 63, 0.0016, brown)
studs(lambda t: belt(0.44, t), 19, 0.005, brass)
for x in (-0.061, 0.007):
    rod(V((x, -0.172, 1.168)), V((x, -0.172, 1.231)), 0.0053, steel, 3)
for z in (1.168, 1.231):
    rod(V((-0.061, -0.172, z)), V((0.007, -0.172, z)), 0.0053, steel, 3)
hinge("Pouch", V((0.203, 0.01, 1.202)))
satchel(V((0.237, 0.01, 1.097)), 0.054, 0.096, 0.116)
medallion(V((0.289, -0.016, 1.117)), X, 0.016)
for j in range(4):
    ring(
        V((0.141, -0.173 - 0.003 * j, 0.993 + 0.004 * j)),
        X * (0.036 + 0.003 * j),
        Z * (0.066 + 0.004 * j),
        0.0047,
        brown,
        24,
        5,
    )
rod(V((0.141, -0.174, 1.197)), V((0.141, -0.177, 1.025)), 0.009, leather)
medallion(V((0.141, -0.177, 1.117)), -Y, 0.037)
hinge("Bell", V((-0.159, -0.147, 1.187)))
rod(V((-0.159, -0.147, 1.187)), V((-0.161, -0.218, 1.053)), 0.011, leather)
bell = loft(
    [
        (-0.161, -0.218, 0.915, 0.046, 0.046),
        (-0.161, -0.218, 0.933, 0.034, 0.034),
        (-0.161, -0.218, 1.018, 0.022, 0.022),
        (-0.161, -0.218, 1.057, 0.013, 0.013),
    ],
    lambda u, v: shade(brass, 0.5 + 0.123 * sin(81 * v)),
    3,
    24,
    12,
)
for u in (0.015, 0.18, 0.554, 0.77, 0.849):
    trim(lambda v: bell(u, v), 0.0042, brass, 21)
bead(V((-0.161, -0.218, 0.915)), 0.017, brass, 3)
bind("Spine")
for j in range(5):

    def stock(u, v):
        t = tau * u
        r = 0.089 + 0.009 * j + 0.023 * cos(tau * v)
        return V(
            (
                r * sin(t),
                -0.029 - r * cos(t),
                1.829
                - 0.027 * j
                - 0.026 * cos(t)
                + 0.022 * sin(tau * v)
                + (0.011 if j % 2 else -0.014) * sin(t),
            )
        )

    shell(8, 44, stock, grain, 0, True)
    trim(lambda u: stock(u, 0.126), 0.0021, collar, 39)
# Buckled calf-high boots, rolled soles and pleats below the open tails.
legs = {}
for s in (-1, 1):
    h = str(s)
    hip = V((s * 0.121, 0.003, 1.122))
    knee = V((s * 0.158, s * 0.045 - 0.044, 0.596))
    ankle = V((s * 0.197, s * 0.052, 0.129))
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
        w += 0.0056 * cos(38 * u + 2 * sin(a * 3 - 3 * u)) + 0.002 * sin(63 * u + 9 * a)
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
    for j in (0.23, 0.641, 0.795):
        trim(lambda t: boot(j + 0.016 * sin(tau * t), t), 0.0081, leather, 31)
        medallion(boot(j, 0.189 * s), s * X, 0.0114, brass)
    if s < 0:
        for j in range(3):

            def guard(u, v):
                a = (v - 0.5) * 2.687
                p = knee + V(
                    (
                        0.091 * sin(a),
                        -0.098 * cos(a),
                        0.071 - 0.082 * u - 0.05 * j - 0.023 * sin(pi * v),
                    )
                )
                return (
                    p - Y * 0.012 * sin(pi * v) * sin(pi * u) + Z * 0.029 * abs(v - 0.5)
                )

            shell(18, 7, guard, blued, 3, True, 0.36)
            trim(lambda v: guard(1, v), 0.004, brass, 18)
            studs(lambda t: guard(0.973, t), 6, 0.004, brass)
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
# Chain of joint returns at the elbow and the wrist with a separate steel
# shoulder shell on the oath side. The knuckles follow the breastplate.
arms = {}
for s in (-1, 1):
    h = str(s)
    a = V((s * 0.229, -0.006, 1.678))
    b = V((0.309, 0.043, 1.363)) if s == 1 else V((-0.329, 0.026, 1.344))
    c = V((0.328, -0.081, 1.065)) if s == 1 else V((-0.363, -0.253, 1.287))
    arms[s] = a, b, c
    hinge("Sleeve." + h, a, "Spine")
    oval(a, X * 0.089, Y * 0.102, Z * 0.108, grain)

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

    upper = sleeve(a, b, 0.086, grain)
    if s == 1:
        for j in range(3):

            def pauldron(u, v):
                t = tau * v
                r = 0.118 + 0.013 * u - 0.007 * j
                f = pi * (0.021 + 0.503 * u)
                return a + V(
                    (
                        r * sin(t) * sin(f) + 0.016 * j,
                        -r * cos(t) * sin(f),
                        r * cos(f) - 0.057 * j + 0.017,
                    )
                )

            shell(26, 9, pauldron, blued, 3, True, 0.32)
            trim(lambda t: pauldron(1, t), 0.0053, steel, 25)
            studs(lambda t: pauldron(0.943, t), 17, 0.005, brass)
    oval(b, X * 0.073, Y * 0.067, Z * 0.071, grain)
    hinge("Forearm." + h, b, "Sleeve." + h)
    fore = sleeve(b, c, 0.068, hide)
    for i in range(6):
        t = 0.127 * i

        def band(u, v):
            p = fore(0.128 + t + 0.146 * u + 0.076 * cos(tau * v), v)
            return p.lerp(b.lerp(c, 0.173 + t), -0.071)

        shell(
            22, 4, band, lambda u, v: shade(calf, 0.628 + 0.176 * cos(tau * v)), 1, True
        )
        trim(lambda v: band(1, v), 0.0033, leather, 21)
        medallion(band(0.476, s * 0.247), s * X, 0.0073, brass)
    hinge("Hand." + h, c, "Forearm." + h)
    grip = V((0.322, -0.114, 0.993)) if s > 0 else V((-0.371, -0.327, 1.295))
    if s < 0:
        staff = grip
    else:
        writs = grip
    d = (grip - c).normalized()
    side = d.cross(X).normalized()
    palm = grip - d * 0.019 + X * 0.023 * s
    path = [
        c - 0.041 * d,
        c,
        palm - 0.023 * d,
        palm,
        palm + 0.016 * d,
        palm + 0.037 * d,
        palm + 0.042 * d,
    ]

    def hand(u, v):
        w = spline([0.031, 0.039, 0.048, 0.052, 0.051, 0.041, 0.001], u)
        k = spline([0.031, 0.035, 0.029, 0.023, 0.019, 0.011, 0.001], u)
        return spline(path, u) + w * side * cos(tau * v) + k * X * sin(tau * v)

    shell(
        27,
        17,
        hand,
        lambda u, v: shade(skin, 0.8 + 0.116 * cos(13 * v + 4 * u)),
        0,
        True,
    )
    for i in range(5):
        if i < 4:
            p = grip + (1.5 - i) * side * 0.024
            path = [
                p + X * (s * x) + d * y + side * z
                for x, y, z in [
                    (0.027, 0.002, 0),
                    (0.028, 0.029, 0.001),
                    (0.003, 0.037, 0.002),
                    (-0.022, 0.03, 0.004),
                    (-0.028, 0.008, 0.005),
                ]
            ]
            if s < 0:
                line(
                    [
                        c - 0.017 * d - 0.032 * X,
                        p - 0.033 * d - 0.041 * X,
                        path[0] - 0.015 * X,
                    ],
                    0.0039,
                    flesh,
                    0,
                    7,
                    5,
                )
        else:
            path = [
                grip + X * (s * x) + d * y + side * z
                for x, y, z in [
                    (0.014, -0.032, 0.026),
                    (-0.014, -0.024, 0.049),
                    (-0.031, 0.006, 0.05),
                    (-0.037, 0.022, 0.031),
                    (-0.031, 0.024, 0.011),
                ]
            ]
        hinge(f"Finger.{h}.{i}", path[0], "Hand." + h)
        r = 0.0178 if i == 4 else 0.0149 - 0.00073 * i
        ps = [palm.lerp(path[0], 0.371)] + path
        pipe(
            lambda t: spline(ps, t),
            lambda t: r * (1.096 - 0.31 * t + 0.09 * cos(8 * pi * t)),
            lambda u, v: mix(skin, flesh, 0.32 * u),
            0,
            17,
            9,
        )
        bead(path[-1], r * 0.861, mix(skin, flesh, 0.367), 0, 9)
        bead(path[1], r * 0.975, mix(skin, flesh, 0.181), 0, 9)
        n = (path[-1] - path[-2]).normalized()
        k = n.cross(s * X).normalized()
        oval(
            path[-1].lerp(path[-2], 0.22) - s * 0.728 * r * X,
            0.0083 * n,
            0.0063 * k,
            0.0017 * X,
            mix(skin, bone, 0.219),
            0,
            9,
            5,
        )
# The watch standard and brass badge share one rigid hand frame. The split
# fly and the small token at the top lag independently through the arc.
hinge("Staff", staff, "Hand.-1")
axis = V((-0.043, 0.044, 1)).normalized()
across = axis.cross(X).normalized()
tangent = across.cross(axis)
base = staff - 1.217 * axis
point = staff + 0.919 * axis
rod(
    base,
    staff + 0.61 * axis,
    0.018,
    lambda u, v: shade(leather, 1 + 0.218 * sin(57 * v + 6 * u)),
    1,
    27,
    17,
)
rod(base, base + 0.117 * axis, 0.021, blued, 3, 7, 13)
bead(base, 0.021, pewter, 3)
for i in (-1.179, -1.107, -0.07, 0.073, 0.352, 0.432, 0.524, 0.596, 0.621):
    ring(staff + i * axis, 0.021 * across, 0.021 * tangent, 0.004, brass, 14, 6)
pipe(
    lambda t: staff
    + (0.339 + 0.261 * t) * axis
    + 0.0192 * (across * sin(22 * pi * t) + tangent * cos(22 * pi * t)),
    0.0046,
    calf,
    0,
    112,
    5,
)
lozenge(staff + 0.742 * axis, 0.026 * across, 0.035 * tangent, 0.177 * axis, blued)
for s in (-1, 1):
    line(
        [staff + 0.565 * axis, staff + 0.742 * axis + s * 0.026 * across, point],
        0.0048,
        steel,
        3,
        17,
        4,
    )
hinge("Crest", point, "Staff")
bead(point, 0.0021, steel, 3, 6)
hinge("Token", staff + 0.469 * axis, "Staff")
origin = staff + 0.469 * axis
p = origin + V((-0.039, -0.011, -0.17))
for s in (-1, 1):
    line([origin, origin + V((s * 0.027, -0.019, -0.07)), p], 0.0046, calf)
medallion(p, -Y, 0.039, brass)
oval(p, 0.031 * X, 0.019 * Y, 0.036 * Z, brass, 3)
hinge("Writs", writs, "Hand.1")
for j in range(3):
    d = V((0.271 + 0.037 * j, 0.486 + j * 0.139, 0.793 - 0.091 * j)).normalized()
    end = writs - 0.224 * d
    x = d.cross(X).normalized()
    y = d.cross(x)
    rod(
        writs + 0.131 * d,
        end,
        lambda u: 0.013 + 0.013 * abs(2 * u - 1),
        linen if j else brown,
        0,
        14,
        14,
    )
    for loc, r in [(end, 0.025), (writs + 0.131 * d, 0.025)]:
        ring(loc, x * r, y * r, 0.0028, brown, 18, 5)
        oval(loc, x * r, y * r, 0.001 * d, coal, 0, 14, 5)
        pipe(
            lambda t: loc
            + 0.0013 * d
            + (x * cos(15 * t) + y * sin(15 * t)) * (r * 0.891 * t),
            0.0025,
            linen,
            0,
            28,
            4,
        )
hinge("Linen", writs - 0.037 * Z, "Writs")


def kerchief(u, v):
    a = tau * v
    r = (0.009 + 0.08 * u) * (
        1 + 0.273 * sin(5 * a + 2 * u) + 0.174 * sin(8 * a - 3 * u)
    )
    return writs + V(
        (
            -0.023 * u + r * cos(a),
            -0.033 * u + r * sin(a),
            -0.038 - u * (0.33 + 0.071 * sin(4 * a + u) + 0.032 * cos(7 * a)),
        )
    )


shell(
    51,
    25,
    kerchief,
    lambda u, v: shade(linen, 0.916 + 0.243 * cos(v * 39 + u)),
    0,
    True,
    0.26,
)
trim(lambda t: kerchief(1, t), 0.0033, brown, 58)
stitches(lambda t: kerchief(0.951, t), 58, 0.0016, bone)
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Bell Wardens")
mesh.from_pydata(points, [], faces)
mesh.update()
mesh.polygons.foreach_set("material_index", surfaces)
mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
attr = mesh.color_attributes.new(name="Patina", type="FLOAT_COLOR", domain="POINT")
attr.data.foreach_set("color", [x for col in colors for x in col])
for name, metal, rough in [
    ("Sateen", 0.036, 0.746),
    ("Oxide", 0.023, 0.437),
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
obj = bpy.data.objects.new("Bram Caul · Bell Wardens", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = {"Idle": 92, "Move": 36, "Attack": 74, "Hit": 21, "Victory": 86, "Yield": 62}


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
    draw = attack * pulse(2, 16, 21, 34)
    cloth = attack * pulse(6, 21, 27, 42)
    aim = attack * pulse(13, 27, 44, 61)
    plant = attack * pulse(14, 30, 44, 66)
    strike = attack * pulse(26, 36, 36, 52)
    pull = attack * pulse(39, 51, 53, 67)
    win = action == "Victory"
    salute = win * pulse(6, 27, 57, 83)
    lift = win * pulse(23, 38, 46, 62)
    recoil = (action == "Hit") * pulse(0, 5, 8, 20)
    fall = beat("Yield", 0.017, 0.742)
    bow = beat("Yield", 0.315, 0.975)
    q = Q(Z, 0.091 * walk - 0.131 * draw + 0.129 * strike) @ Q(
        X, 0.056 * plant + 0.079 * fall
    )
    sq = Q(
        X,
        0.056 * aim
        + 0.177 * strike
        - 0.087 * draw
        - 0.116 * lift
        + 0.46 * bow
        - 0.217 * recoil
        - 0.019 * idle,
    ) @ Q(
        Z,
        -0.174 * walk + 0.223 * strike - 0.219 * draw + 0.204 * recoil - 0.151 * salute,
    )
    shift = V(
        (
            0.024 * walk - 0.046 * plant,
            -0.195 * plant - 0.061 * strike + 0.089 * recoil - 0.074 * fall,
            -0.052 * walk * walk
            - 0.034 * step
            - 0.097 * plant
            - 0.066 * strike
            - 0.053 * recoil
            - 0.389 * fall
            - 0.016 * idle,
        )
    )
    key("Body", q, shift)
    key("Spine", sq)
    key(
        "Head",
        Q(
            Z,
            0.104 * idle
            - 0.231 * aim
            - 0.331 * strike
            - 0.193 * draw
            - 0.117 * salute
            - 0.316 * recoil
            + 0.181 * bow,
        )
        @ Q(
            X,
            0.173 * salute
            - 0.319 * lift
            + 0.071 * draw
            - 0.198 * strike
            - 0.126 * recoil
            + 0.212 * bow
            + 0.029 * wave,
        ),
    )
    key(
        "Pouch",
        Q(
            X,
            0.213 * walk
            - 0.247 * plant
            + 0.123 * recoil
            + 0.036 * idle
            + 0.058 * salute,
        ),
    )
    key(
        "Tabard",
        Q(
            X,
            -0.216 * abs(walk)
            - 0.316 * plant
            - 0.663 * fall
            - 0.107 * recoil
            - 0.072 * lift
            + 0.042 * idle,
        ),
    )
    key(
        "Bell",
        Q(
            X,
            -0.489 * walk
            - 0.384 * draw
            - 0.33 * strike
            - 0.859 * fall
            + 0.116 * recoil
            + 0.059 * idle
            - 0.31 * salute,
        )
        @ Q(Y, 0.13 * wave - 0.263 * strike + 0.149 * salute),
    )
    key(
        "Linen",
        Q(
            X,
            0.471 * walk
            - 0.51 * draw
            + 0.671 * strike
            - 0.211 * fall
            + 0.191 * recoil
            + 0.066 * idle,
        )
        @ Q(Y, 0.21 * wave - 0.728 * cloth + 0.394 * salute - 0.769 * pull),
    )
    key(
        "Token",
        Q(
            X,
            -0.234 * walk
            - 0.461 * draw
            - 1.21 * aim
            - 0.96 * fall
            + 0.409 * recoil
            + 0.116 * idle
            - 0.441 * salute,
        )
        @ Q(Y, 0.241 * wave - 0.319 * strike + 0.31 * lift),
    )
    for s in (-1, 1):
        h = str(s)
        key(
            "Cape." + h,
            Q(
                Y,
                -s
                * (
                    0.094 * strike
                    + 0.157 * recoil
                    + 0.143 * salute
                    + 0.149 * draw
                    + 0.081 * s * walk
                ),
            )
            @ Q(X, 0.098 * cloth - 0.083 * s * walk - 0.093 * salute + 0.127 * bow),
        )
        key(
            "Tail." + h,
            Q(
                X,
                0.258 * step
                + 0.134 * walk * s
                + 0.223 * plant
                + 0.65 * fall
                + 0.113 * recoil
                + 0.068 * salute
                - 0.041 * idle,
            )
            @ Q(Y, -s * (0.226 * fall + 0.178 * plant + 0.072 * wave)),
        )

        def reach(path, label, lower_label, end, goal, orientation, pole, arm=False):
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
                s * (0.04 * plant * lead + 0.051 * fall),
                0.169 * s * stride
                + (-0.389 * plant - 0.232 * fall if lead else 0.292 * fall),
                0.117 * max(0, s * walk) ** 2
                + (
                    0.118 * attack * (pulse(14, 22, 23, 30) + pulse(44, 51, 56, 66))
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
            -Y + s * X * (0.156 + 0.188 * fall),
        )
        wrist = arms[s][-1]
        home = root + shift + q @ (spine - root + sq @ (wrist - spine))
        if s < 0:
            goal = home + V(
                (
                    -0.16 * recoil,
                    -0.107 * walk - 0.024 * idle - 0.134 * bow,
                    0.151 * recoil + 0.061 * step,
                )
            )
            goal = goal.lerp(V((-0.527, -0.171, 1.471)), draw)
            goal = goal.lerp(V((-0.469, -0.386, 1.277)), aim)
            goal = goal.lerp(V((-0.356, -0.344, 1.369 + 0.187 * lift)), salute)
            orient = Q(
                X,
                0.194 * walk
                + 0.091 * idle
                + 0.271 * draw
                + 1.374 * aim
                + 0.47 * recoil
                + 0.119 * salute
                - 0.231 * lift
                + 1.39 * fall,
            ) @ Q(Y, -0.101 * idle - 0.22 * draw - 0.216 * recoil + 0.056 * lift)
            final = (point - wrist).rotation_difference(V((0.297, -0.963, -0.062)))
            goal = goal.lerp(V((0, -1.914, 1.123)) - final @ (point - wrist), strike)
            orient = orient.slerp(final, strike)
            goal.z = max(goal.z, 0.038 - (orient @ (base - wrist)).z)
        else:
            goal = home + V(
                (
                    0.089 * recoil,
                    0.172 * walk - 0.029 * idle - 0.139 * bow,
                    0.021 * idle + 0.086 * recoil,
                )
            )
            goal = goal.lerp(V((0.461, -0.413, 1.479)), cloth)
            goal = goal.lerp(V((0.47, 0.112, 1.117)), strike)
            goal = goal.lerp(V((0.492, -0.183, 1.378)), pull)
            goal = goal.lerp(V((0.115, -0.313, 1.451 + 0.238 * lift)), salute)
            orient = (
                q
                @ sq
                @ Q(
                    X,
                    -0.547 * cloth
                    + 0.427 * strike
                    - 0.161 * pull
                    - 0.171 * bow
                    + 0.036 * idle
                    - 0.588 * salute,
                )
                @ Q(
                    Y,
                    -0.253 * draw
                    - 0.233 * salute
                    + 0.294 * lift
                    + 0.091 * walk
                    - 0.279 * recoil,
                )
            )
        reach(
            arms[s],
            "Sleeve.",
            "Forearm.",
            "Hand.",
            goal,
            orient,
            0.782 * s * X - Z + 0.621 * Y,
            True,
        )
        for j in range(5):
            key(
                f"Finger.{h}.{j}",
                Q(
                    Y,
                    s
                    * (
                        0.049 * recoil
                        - 0.052 * bow
                        + 0.032 * idle
                        + 0.027 * walk
                        + 0.051 * salute
                        - 0.038 * draw
                    )
                    * (j < 4),
                ),
            )


bake(rig, tuple(counts.values()), pose)
