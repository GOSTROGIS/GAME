"""Gloamfarer, The Lost Watch. Blender 4.3 -- original.glb model.glb."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "66c4e3ae3bb5ab6a8dc907f7947bc5d03f0ca56804cd8338ca1a86900493aac4"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
assert old.data.bones["upper_arm.R"] and old.data.bones["hand.L"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Gloamfarer"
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


# The near cheek is the best source for the complexion. Sample that side
# in portrait units, reconstructing the far cheek and both ears by hand.
import numpy as np

painting = Path(__file__).resolve().parents[3] / "assets/characters/gloamfarer-v3.png"
assert (
    hashlib.sha256(painting.read_bytes()).hexdigest()
    == "12c1dbb0318261f9dc8876e426064bedcfab9eb85c0176c528080834d9267335"
)
photo = bpy.data.images.load(str(painting))
pixels = np.empty(len(photo.pixels), dtype=np.float32)
photo.pixels.foreach_get(pixels)
pixels = pixels.reshape(photo.size[1], photo.size[0], 4)[::-1, :, :3]


def pigment(x, z):
    # The painting turns the head 30 degrees toward the left shoulder.
    xp = 497 + (390 - 1.047 * abs(x) - 0.00135 * x * x + 0.128 * z) / 4
    yp = 47 + (286 - 1.124 * z - 0.199 * abs(x)) / 4
    i, j = int(xp), int(yp)
    return tuple(
        (pixels[j, i] * (1 - xp + i) + pixels[j, i + 1] * (xp - i)) * (1 - yp + j)
        + (pixels[j + 1, i] * (1 - xp + i) + pixels[j + 1, i + 1] * (xp - i)) * (yp - j)
    )


mm = 0.000478


def pt(x, y, z):
    return head + mm * V((x, y, z))


skin = (0.266, 0.157, 0.111)
profiles = [
    (-281, 0.5, -173, 0.5),
    (-267, 49, -151, 71),
    (-243, 89, -109, 106),
    (-211, 126, -81, 135),
    (-173, 147, -61, 161),
    (-126, 156, -28, 189),
    (-76, 181, -8, 202),
    (-43, 186, 0, 211),
    (0, 177, 9, 209),
    (49, 178, 12, 211),
    (119, 174, 15, 215),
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
    f = -18 * g(x - 111, z + 64, 54, 31) + 22 * g(x - 132, z + 129, 39, 46)
    f += 31 * g(x - 73, z - 3, 51, 31) - 22 * g(x - 59, z - 36, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        14 * g(x, z - 16, 22, 69)
        + 36 * g(x, z + 38, 27, 52)
        + 47 * g(x, z + 96, 32, 31)
    )
    f -= 21 * g(x - 29, z + 106, 16, 19) + 19 * g(x, z + 111, 18, 14)
    f += 3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 16 * g(x, z + 168, 73, 41) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 4 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.61 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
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
        * fade(abs(x), 183, 121)
    )
    return mix(
        hair,
        mix(
            shade(skin, 0.597 + 0.079 * cos(9 * v + u * 3)),
            shade(pigment(x, z), 0.977),
            exposed,
        ),
        fade(z, 194, 107),
    )


bind("Head")
first = len(points)
shell(149, 127, skinpoint, complexion, 0, False, 0.051)
for s in (-1, 1):

    def aperture(u, v):
        x = 28 + 86 * u
        z = 8 * u - 7 + sin(pi * u) * (-16 + 32 * v)
        return facepos(
            s * x, z, 1.753 + 11 * sin(pi * u) * (0.811 + 0.247 * sin(v * pi))
        )

    def gaze(u, v):
        x, y, z = (aperture(u, v) - head) / mm
        d = ((abs(x) - 72 - s * 4) ** 2 + (z - 2) ** 2) ** 0.5
        if d < 5:
            return black
        if d < 12:
            return (0.187, 0.168, 0.159)
        if d < 15.9:
            return dark
        return mix((0.119, 0.069, 0.058), flesh, abs(2 * u - 1))

    shell(16, 43, aperture, gaze, 0, s > 0)
    for k in (0, 1):

        def cover(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            q = facepos(x, z + (19 if k else -16) * sin(pi * u), -0.523)
            return p.lerp(q, v) - mm * Y * (4.1 * sin(pi * v) * sin(pi * u))

        def tone(u, v):
            x, y, z = (cover(u, v) - head) / mm
            return mix((0.099, 0.019, 0.019), pigment(x, z), 0.18 + 0.641 * v)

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
        z = 22 + 17 * sin(0.74 * j * pi / 18) + 0.831 * j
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
    p = facepos(s * 29, -115, 1)
    oval(p, X * 0.0064, Z * 0.0026, Y * 0.0019, dark, 0, 12, 5)
    ear = pt(s * 182, -4, -56)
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
    x = 117 * u - 59
    z = (
        -171
        - 4 * abs(2 * u - 1)
        + sin(pi * u) * ((18 if k else -23) * v + 2.46 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (7.1 + 5 * sin(pi * v) - 8 * v**4))


for k in (0, 1):

    def tone(u, v):
        x, y, z = (mouth(u, v, k) - head) / mm
        return mix((0.089, 0.015, 0.016), pigment(x, z), 0.36 + 0.57 * v)

    shell(9, 35, lambda u, v: mouth(u, v, k), tone, 0, k)
line([mouth(u / 12, 0, 0) - Y * 0.00058 for u in range(13)], 0.0014, dark, 1, 23, 5)
# Flecks of dried ochre and two healed scratches under the washed-out eye.
for x, z in [
    (-64, -61),
    (-67, -126),
    (-103, -82),
    (-103, -119),
    (131, -87),
    (133, -152),
]:
    bead(facepos(x, z, 1), rand(0.00061, 0.00154), vary(coal), 0, 6)
for x, z in [(-93, -33), (-101, -98), (109, -39)]:
    line(
        [
            facepos(x + dx, z + dz, 1)
            for dx, dz in [(0, 0), (4, -13), (0, -39), (2, -59)]
        ],
        0.0011,
        (0.062, 0.024, 0.016),
        0,
        12,
        4,
    )
hair = (0.006, 0.004, 0.004)
lock = (0.024, 0.016, 0.012)


def cap(a, t):
    theta = (1.786 - 1.01 * cos(a) + 0.172 * cos(2 * a)) * t
    return pt(
        205 * sin(theta) * sin(a), 24 - 247 * sin(theta) * cos(a), 283 * cos(theta)
    )


shell(53, 22, lambda u, v: cap(tau * v, u), hair, 0, True)
for s in (-1, 1):
    for j in range(38):
        a = s * (0.141 + j * 0.063)
        t = rand(0.971, 1.19)
        ps = [cap(a, 0.257).lerp(head, 0.291)]
        for k in range(9):
            u = k / 8
            ps.append(
                cap(a + 0.216 * sin(4 * u + a), 0.279 + u * (t - 0.279)).lerp(
                    head, -rand(0.01, 0.094)
                )
            )
        strand(ps, rand(0.0028, 0.0084), vary(hair), 14, 5)
        strand(
            [p.lerp(head, -rand(0.011, 0.061)) for p in ps],
            rand(0.00062, 0.0012),
            vary(lock, 0.53),
            12,
            4,
        )
    for j in range(13):
        x = rand(111, 179)
        ps = [
            pt(s * a, b + rand(-18, 18), c + rand(-17, 17))
            for a, b, c in [
                (74, -129, 191),
                (x, -177, 163),
                (x + 9, -143, 79),
                (x + 13, -147, 8),
                (x - 12, -164, -43),
                (x + 11, -148, -122),
                (x, -139, -191),
                (x + 18, -113, -273),
            ]
        ]
        strand(ps, rand(0.00076, 0.00326), vary(hair), 19, 5)
        strand(
            [p.lerp(head, -rand(0.031, 0.09)) for p in ps],
            rand(0.00044, 0.00101),
            vary(lock),
            15,
            4,
        )
for k in range(17):
    f = k / 16
    ps = [
        pt(x - 81 * f, y + rand(-7, 7), z + rand(-18, 18))
        for x, y, z in [
            (43, -154, 196),
            (72, -196, 153),
            (73, -216, 118),
            (46, -223, 67),
            (92, -209, 34),
        ]
    ]
    strand(ps, rand(0.00068, 0.00227), vary(lock if k % 2 else hair, 0.471), 14, 4)
slate = (0.011, 0.012, 0.015)
ink = (0.003, 0.003, 0.004)


def wool(u, v):
    return shade(
        slate,
        1
        + 0.243 * sin(19 * u + 53 * v)
        + 0.194 * cos(122 * v - 11 * u)
        + 0.162 * sin(55 * u - 13 * v),
    )


# Hood extends beyond each cheek. The lining returns into the same rim
# and the cut rises toward the nearer eye, leaving peripheral vision.
def hood(u, v):
    a = tau * v
    k = cos(a)
    w = spline([0.139, 0.143, 0.151, 0.157, 0.149, 0.118, 0.002], u)
    d = spline([-0.116, -0.113, -0.066, 0.024, 0.099, 0.151, 0.169], u)
    h = spline([0.207, 0.215, 0.218, 0.213, 0.192, 0.119, 0.002], u)
    edge = 0.007 * sin(8 * a + u * 2) + 0.004 * cos(19 * a - u) + 0.0019 * sin(33 * a)
    x = (w + 0.731 * edge) * sin(a)
    y = d + (0.017 * sin(a) + 0.013 * k - 0.004 * sin(11 * a)) * max(0, 1 - 2 * u)
    z = (h + edge) * k - 0.029 - 0.019 * abs(sin(a)) - 0.019 * u + 0.009 * sin(a)
    return head + V((x, y, z))


shell(79, 33, hood, wool, 0, False, 0.418)
shell(79, 8, lambda u, v: hood(0.391 * u, v).lerp(head, 0.051 * u), ink, 0, True)
for u in (0, 0.046, 0.084):
    trim(lambda v: hood(u, v), 0.0036, collar if u else leather, 83)
stitches(lambda v: hood(0.036, v), 81, 0.00132, brown)
for j in range(61):
    v = rand(0, 1)
    p = hood(0, v)
    strand(
        [hood(0.036, v), p, p + V((rand(-0.006, 0.006), -0.005, rand(-0.011, 0.003)))],
        rand(0.00081, 0.00231),
        vary(coal),
        5,
        4,
    )
for s in (-1, 1):

    def seam(t):
        return hood(0.024 + 0.751 * t, s * (0.044 + 0.044 * sin(pi * t)))

    trim(seam, 0.0027, collar, 37)
    stitches(seam, 23, 0.0011, leather)

    def dart(t):
        return hood(0.037 + 0.842 * t, s * (0.211 + 0.036 * cos(6 * t)))

    trim(dart, 0.003, slate, 31)
    stitches(dart, 34, 0.0011, coal)
for j in range(29):
    f = j / 28
    ps = [
        pt(x + rand(-16, 16), y + rand(-11, 11), z + rand(-17, 17))
        for x, y, z in [
            (23, -52, 245),
            (96 - 179 * f, -126, 251),
            (88 - 209 * f, -171, 187),
            (79 - 216 * f, -182, 133),
            (127 - 268 * f, -168, 71),
        ]
    ]
    strand(ps, rand(0.0022, 0.0047), vary(hair, 0.55), 13, 5)
    strand(
        [p.lerp(head, -rand(0.021, 0.061)) for p in ps],
        rand(0.00064, 0.00116),
        vary(lock, 0.64),
        11,
        4,
    )
turn = Q(Z, 0.414) @ Q(X, 0.084) @ Q(Y, 0.061)
for j in range(first, len(points)):
    points[j] = head + turn @ (points[j] - head)
# Raw canvas beneath an oilskin and a faded midnight mantle.
canvas = (0.078, 0.064, 0.045)
tan = (0.146, 0.091, 0.047)
coat = (0.024, 0.023, 0.021)
leather = (0.042, 0.025, 0.016)


def rag(u, v):
    return shade(
        canvas,
        0.823
        + 0.163 * sin(47 * v + 8 * u)
        + 0.243 * cos(121 * v - 9 * u)
        + 0.167 * sin(134 * u - 61 * v),
    )


bind("Spine")
loft(
    [
        (0, 0.012, 1.609, 0.146, 0.131),
        (0, 0, 1.733, 0.119, 0.111),
        (0, -0.029, 1.854, 0.078, 0.077),
        (0, -0.049, 1.96, 0.084, 0.081),
    ],
    lambda u, v: shade(skin, 0.638 + 0.134 * sin(19 * v + u)),
    0,
    32,
    14,
    0.002,
)
tunic = loft(
    [
        (0, 0, 1.212, 0.166, 0.131),
        (0, 0, 1.319, 0.158, 0.127),
        (0, -0.009, 1.538, 0.186, 0.158),
        (0, 0, 1.681, 0.214, 0.132),
        (0, 0, 1.766, 0.123, 0.103),
    ],
    rag,
    0,
    57,
    29,
    0.0061,
)
for i in (-1, 1):
    trim(lambda t: tunic(0.036 + t * 0.794, 0.021 * i), 0.004, leather, 26)
for i in range(11):
    a = tunic(0.11 + i * 0.046, 0.018 * (-1) ** i)
    b = tunic(0.156 + i * 0.046, -0.019 * (-1) ** i)
    line([a, (a + b) / 2 - 0.021 * Y, b], 0.0035, leather, 1, 6, 5)
for j in range(5):

    def shawl(u, v):
        t = tau * u
        r = 0.093 + 0.016 * j + 0.026 * cos(tau * v)
        return V(
            (
                r * sin(t),
                -0.032 - r * cos(t),
                1.838
                - 0.028 * j
                + 0.028 * sin(tau * v)
                - 0.036 * cos(t)
                + 0.026 * sin(2 * t + j),
            )
        )

    shell(9, 47, shawl, grain if j < 2 else wool, 0, True, 0.361)
    trim(lambda t: shawl(t, 0.074), 0.003, collar, 41)
for s in (-1, 1):

    def harness(u, v):
        return V(
            (
                s * (0.183 - 0.353 * u) + 0.027 * (v * 2 - 1),
                -0.178 + 0.053 * cos(tau * u) - (0.037 if s > 0 else 0.021),
                1.722 - 0.452 * u - 0.017 * s * (2 * v - 1),
            )
        )

    shell(6, 19, harness, hide, 1, True, 0.29)
    for i in (0, 1):
        trim(lambda t: harness(t, i), 0.0041, calf, 26)
        stitches(lambda t: harness(t, 0.067 + 0.863 * i), 27, 0.00138, brown)
    ring(
        harness(0.479, 0.5),
        0.029 * X - 0.038 * s * Z,
        0.039 * X + 0.026 * s * Z,
        0.0037,
        brass,
        4,
        5,
    )
    hinge("Cape." + str(s), V((s * 0.138, 0.021, 1.716)), "Spine")

    def mantle(u, v):
        a = pi * v
        k = cos(a)
        w = 0.16 + 0.167 * sin(0.5 * u * pi) + 0.009 * sin(13 * a + 3 * u)
        x = s * (w * sin(a) + 0.069 * u) + 0.119 * (1 - u) * max(k, 0)
        y = (0.178 + 0.041 * sin(pi * u)) * -k - 0.039 + 0.009 * cos(16 * a - 2 * u)
        z = (
            1.763
            - (0.411 + 0.126 * s) * u
            + 0.089 * sin(a)
            - 0.022 * k
            + 0.015 * cos(8 * a + u) * u
        )
        return V((x, y, z))

    shell(53, 22, mantle, wool, 0, s > 0, 0.415)
    for u in (0.91, 0.99):
        trim(lambda t: mantle(u, t), 0.0038, coal, 51)
    trim(lambda u: mantle(u, 0), 0.0051, leather, 29)
    stitches(lambda u: mantle(u, 0.016), 27, 0.00157, brown)
    for k in range(27):
        v = rand(0, 1)
        p = mantle(0.989, v)
        strand(
            [mantle(0.93, v), p, p + V((0.006 * s, 0.009, -rand(0.012, 0.046)))],
            rand(0.0011, 0.0043),
            vary(coal),
            6,
            4,
        )
bind("Spine")
clasp = V((0.119, -0.223, 1.741))
ring(clasp, X * 0.032, Z * 0.032, 0.0072, brass)
medallion(clasp, -Y, 0.019, steel)
for i in range(8):
    a = tau * i / 8
    bead(clasp + 0.031 * (X * cos(a) + Z * sin(a)), 0.0052, gilt, 3, 6)


def tag(p, w, h):
    def tally(u, v):
        return (
            p
            + Z * ((u - 0.5) * h)
            + X * ((v - 0.5) * w * (1 - 0.361 * abs(2 * u - 1) ** 8))
            + 0.003 * Y * sin(5 * u + 3 * v)
        )

    shell(
        7,
        12,
        tally,
        lambda u, v: shade(bone, 0.691 + 0.163 * sin(29 * v + 12 * u)),
        0,
        False,
        0.392,
    )
    for j in range(6):
        y = 0.178 + j * 0.101
        line(
            [
                tally(y, 0.22) - 0.002 * Y,
                tally(y + 0.026, 0.411) - 0.002 * Y,
                tally(y, 0.77) - 0.002 * Y,
            ],
            0.0018,
            brown,
            0,
            5,
            4,
        )
    ring(tally(0.903, 0.5) - 0.003 * Y, X * 0.0051, Z * 0.0051, 0.0023, brass, 9, 4)


for j in range(3):
    hinge("Tally." + str(j), clasp, "Spine")
    p = clasp + V((0.051 * j - 0.014, -0.063 - 0.004 * j, -0.127 - 0.09 * j))
    tag(p, 0.052 - 0.005 * j, 0.127 - 0.016 * j)
    q = p + Z * (0.051 - 0.006 * j)
    rod(clasp, q, 0.0027, brown, 0, 5, 6)
    studs(lambda t: clasp.lerp(q, t), 12 + 5 * j, 0.0042, brass)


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


# Irregular, ash-eaten cloak. Each side catches the wind at its own angle.
for s in (-1, 1):
    hinge("Cloak." + str(s), V((s * 0.126, 0.111, 1.608)), "Spine")

    def hem(u, v):
        d = (
            0.939
            - 0.179 * s
            + 0.192 * sin(4 * v + s * 0.44)
            + 0.133 * v
            + 0.071 * sin(16 * v)
            + 0.061 * sin(39 * v + 0.83 * s)
            + 0.029 * cos(83 * v)
        )
        w = 0.229 + 0.14 * u + 0.061 * s * u
        return V(
            (
                s * (w * sin(1.631 * v) - 0.026),
                0.218
                + 0.141 * u
                - 0.311 * v**3
                + (0.011 + 0.019 * u) * sin(18 * v + 2 * u + 1.523 * sin(5 * v + u))
                + 0.011 * cos(41 * v - 6 * u),
                1.713 - u * d - 0.026 * v,
            )
        )

    shell(76, 26, hem, wool, 0, s < 0, 0.48)
    trim(lambda u: hem(u, 0.998), 0.0041, coal, 31)
    stitches(lambda u: hem(u, 0.993), 42, 0.0015, brown)
    for j in range(36):
        v = rand(0, 1)
        p = hem(1, v)
        strand(
            [
                hem(0.962, v),
                p,
                p + V((rand(-0.021, 0.021), 0.016, -rand(0.011, 0.049))),
            ],
            rand(0.0016, 0.0052),
            vary(soot),
            6,
            4,
        )
    for j in range(19):
        v = rand(0.011, 0.984)
        p = hem(0.89, v)
        q = hem(0.972, v + 0.008)
        strand(
            [
                p,
                p.lerp(q, 0.31),
                q,
                hem(1, v) + V((rand(-0.013, 0.013), 0.011, -rand(0.013, 0.071))),
            ],
            rand(0.0017, 0.0048),
            vary(coal),
            7,
            4,
        )
    trim(lambda v: hem(0.954, v), 0.0021, coal, 69)
    stitches(lambda t: hem(0.962, t), 47, 0.0012, leather)
bind("Spine")
satchel(V((-0.079, 0.236, 1.593)), 0.191, 0.131, 0.224)
for s in (-1, 1):
    trim(
        lambda t: V((-0.074 + s * 0.114, 0.374, 1.399 + 0.389 * t)), 0.013, leather, 19
    )
    medallion(V((-0.074 + s * 0.114, 0.374, 1.597)), Y, 0.026, brass)
# Rolled blanket sits above the rucksack, both ends stitched.
roll = V((-0.089, 0.211, 1.711))
rod(roll + 0.229 * X, roll - 0.229 * X, 0.103, grain, 0, 12, 29)
for s in (-1, 1):
    p = roll + 0.228 * s * X
    oval(p, 0.008 * X, 0.104 * Y, 0.101 * Z, leather)
    pipe(
        lambda t: p
        + 0.008 * s * X
        + (0.006 + 0.089 * t) * (Y * cos(23 * t) + Z * sin(23 * t)),
        0.0068,
        coal,
        0,
        74,
        5,
    )
    ring(roll + 0.161 * s * X, Y * 0.104, Z * 0.103, 0.013, leather, 26, 7)
# Pilgrim's charm on a slanting mast, with swinging bell and name tag.
mast = roll - 0.087 * X
up = V((-0.427, -0.193, 0.893)).normalized()
end = mast + 0.377 * up
rod(mast - 0.162 * up, end + 0.091 * up, 0.012, calf, 1, 16, 12)
across = V((0.894, 0, 0.427)).normalized()
rod(end - 0.081 * across, end + 0.076 * across, 0.0073, brass, 3)
for i in range(7):
    ring(
        mast + up * (0.111 + 0.034 * i), 0.014 * across, 0.014 * Y, 0.0036, brass, 12, 5
    )
hinge("Bell", end - 0.061 * across, "Spine")
p = end - 0.061 * across
q = p - 0.137 * Z
rod(p, q, 0.004, brass)


def chime(u, v):
    r = spline([0.037, 0.028, 0.021, 0.016, 0.004], u)
    return q + Z * (u - 0.5) * 0.071 + r * (X * cos(tau * v) + Y * sin(tau * v))


shell(19, 12, chime, brass, 3)
for j in (0.021, 0.17, 0.781):
    trim(lambda t: chime(j, t), 0.003, gilt, 17)
p = end - 0.079 * across
hinge("Vow", p, "Spine")
rod(p, p - 0.208 * Z, 0.0039, brown)
tag(p - 0.255 * Z, 0.041, 0.113)
bind("Body")
loft(
    [
        (0, 0.011, 1.011, 0.177, 0.137),
        (0, 0.011, 1.166, 0.187, 0.146),
        (0, 0.003, 1.308, 0.158, 0.134),
    ],
    rag,
    0,
    39,
    16,
    0.004,
)
for j in range(2):

    def belt(u, v):
        a = tau * v
        return V(
            (
                0.191 * sin(a),
                -0.161 * cos(a),
                1.193 + 0.051 * j + 0.051 * u + 0.043 * sin(a) * (-1) ** j,
            )
        )

    shell(38, 5, belt, hide, 1)
    for u in (0, 1):
        trim(lambda v: belt(u, v), 0.0037, calf, 36)
    ring(
        belt(0.51, -0.023 * j) - 0.009 * Y,
        0.031 * X + 0.029 * Z,
        0.036 * X - 0.024 * Z,
        0.0048,
        steel,
        4,
        5,
    )
    studs(lambda v: belt(0.491, v), 18, 0.0041, brass)
hinge("Pouch", V((0.123, -0.133, 1.243)))
satchel(V((0.121, -0.177, 1.084)), 0.128, 0.063, 0.127)
for side in (-1, 1):
    trim(
        lambda t: V((0.121 + 0.092 * side, -0.233, 0.984 + 0.197 * t)), 0.0053, calf, 16
    )
    stitches(
        lambda t: V((0.121 + 0.082 * side, -0.237, 0.989 + 0.18 * t)), 16, 0.0016, brown
    )
trim(
    lambda t: V((0.013 + 0.212 * t, -0.244, 1.064 + 0.02 * cos(tau * t))),
    0.006,
    calf,
    26,
)
rod(V((0.12, -0.248, 1.021)), V((0.12, -0.248, 1.194)), 0.0146, leather)
ring(
    V((0.12, -0.268, 1.072)),
    0.026 * X + 0.021 * Z,
    0.026 * X - 0.021 * Z,
    0.0046,
    brass,
    4,
    5,
)
hinge("Canister", V((-0.163, -0.079, 1.224)))
p = V((-0.201, -0.106, 1.069))
rod(p + 0.051 * Z, V((-0.163, -0.079, 1.224)), 0.008, calf)
rod(p - 0.049 * Z, p + 0.062 * Z, 0.041, steel, 3, 9, 17)
for j in (-0.05, 0.052):
    oval(p + j * Z, 0.041 * X, 0.041 * Y, 0.006 * Z, brass, 3)
    ring(p + j * Z, 0.041 * X, 0.041 * Y, 0.0031, gilt, 16, 5)
for j in range(7):
    bead(
        p + (0.041 * sin(j * 3.5)) * X - 0.042 * Y + (0.061 * j / 7 - 0.03) * Z,
        0.0037,
        soot,
    )
for s in (-1, 1):
    hinge("Tab." + str(s), V((s * 0.081, -0.126, 1.213)))

    def panel(u, v):
        a = s * (0.039 + v * 1.831)
        radius = (
            0.184 + u * 0.094 + 0.011 * sin(14 * v + 4 * u) + 0.008 * cos(31 * v + u)
        )
        d = (
            0.557
            + 0.091 * s
            - 0.124 * v
            + 0.068 * cos(v * 19 + s)
            + 0.039 * sin(v * 26)
            + 0.029 * cos(71 * v)
        )
        return V((radius * sin(a), -0.87 * radius * cos(a), 1.215 - d * u))

    shell(41, 19, panel, rag, 0, s > 0, 0.479)
    for j in range(28):
        v = rand(0, 1)
        p = panel(1, v)
        strand(
            [
                panel(0.935, v),
                p,
                p + V((rand(-0.014, 0.014), 0.009, -rand(0.009, 0.044))),
            ],
            rand(0.0012, 0.0047),
            vary(brown),
            5,
            4,
        )
# Buckled calf-high boots, rolled soles and pleats below the open tails.
legs = {}
for s in (-1, 1):
    h = str(s)
    hip = V((s * 0.109, 0.003, 1.122))
    knee = V((s * 0.132, s * 0.045 - 0.044, 0.596))
    ankle = V((s * 0.16, s * 0.084, 0.129))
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
    for j in (0.148, 0.39, 0.689, 0.881):
        trim(lambda t: boot(j + 0.087 * sin(tau * t), t), 0.0081, leather, 31)
        medallion(boot(j, 0.189 * s), s * X, 0.0114, brass)
    hinge("Foot." + h, ankle, "Shin." + h)
    rot = Q(Z, 0.174 * s - 0.041)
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
    a = V((s * 0.229, -0.006, 1.678))
    b = V((0.313, 0.023, 1.358)) if s == 1 else V((-0.304, 0.027, 1.347))
    c = V((0.348, -0.13, 1.056)) if s == 1 else V((-0.351, -0.138, 1.062))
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

    shell(29, 16, cuff, hide, 1, True, 0.382)
    for j in (0.026, 0.113, 0.891, 0.966):
        trim(lambda t: cuff(j, t), 0.0048, calf, 28)
    trim(lambda t: cuff(t, s * 0.223), 0.005, calf, 17)
    studs(lambda t: cuff(t, s * 0.223), 5, 0.006, brass)
    stitches(lambda t: cuff(t, s * 0.239), 17, 0.00132, brown)
    shell(23, 4, lambda u, v: c.lerp(cuff(1, v), u), collar, 0)
    oval(c, 0.042 * X, 0.041 * Y, 0.043 * Z, skin, 0, 15, 9)
    for j in range(4):
        trim(
            lambda t: cuff(0.17 + 0.196 * j + 0.056 * sin(tau * t), t), 0.0076, calf, 28
        )
    hinge("Hand." + h, c, "Forearm." + h)
    grip = V((0.331, -0.189, 0.969)) if s > 0 else V((-0.37, -0.202, 0.989))
    if s < 0:
        hilt = grip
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
    shell(
        23, 12, lambda u, v: hand(0.789 * u, v).lerp(palm, -0.103), hide, 1, True, 0.39
    )
    trim(lambda v: hand(0.781, v).lerp(palm, -0.111), 0.0032, leather, 22)
    for j in range(2):
        trim(
            lambda v: hand(0.288 + 0.159 * j + 0.114 * cos(tau * v), v).lerp(
                palm, -0.136
            ),
            0.0046,
            calf,
            21,
        )
    stitches(lambda t: hand(0.711, t).lerp(palm, -0.128), 16, 0.00131, brown)
    for i in range(5):
        if i < 4:
            p = grip + (1.5 - i) * side * 0.023
            if s == 1:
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
                        (0.031, 0.002, 0),
                        (0.03, 0.024, 0.001),
                        (0.003, 0.037, 0.002),
                        (-0.022, 0.031, 0.004),
                        (-0.029, 0.005, 0.005),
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
        elif s == 1:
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
# Antique watch relic. The silver leaf and wind-beaten ribbon share
# the palm's frame even through the lunging turn.
hinge("Hilt", hilt, "Hand.-1")
axis = V((0.214, 0.032, -0.976)).normalized()
cross = axis.cross(Y).normalized()
tangent = axis.cross(cross)
rod(hilt - 0.143 * axis, hilt + 0.163 * axis, 0.018, calf, 1, 12, 13)
bead(hilt - 0.146 * axis, 0.031, brass, 3, 14)
for j in range(9):
    ring(
        hilt + axis * (0.112 - 0.026 * j),
        cross * 0.019,
        tangent * 0.019,
        0.0034,
        leather,
        12,
        6,
    )
guard = hilt + 0.11 * axis
rod(guard - 0.111 * tangent, guard + 0.111 * tangent, 0.011, brass, 3)
for s in (-1, 1):
    bead(guard + 0.112 * s * tangent, 0.014, brass, 3)
    medallion(guard + 0.016 * s * cross, s * cross, 0.024, steel)
glint = hilt + 0.964 * axis


def leafedge(u, v):
    a = tau * v
    w = 0.024 * (0.91 - 0.239 * u) * (1 - fade(u, 0.887, 1))
    return guard.lerp(glint, u) + w * (tangent * cos(a) + 0.311 * cross * sin(a))


shell(
    4,
    29,
    leafedge,
    lambda u, v: shade(steel, 0.83 + 0.473 * cos(31 * v - 7 * u) + 0.183 * sin(57 * u)),
    3,
    True,
    0.314,
)
for s in (-1, 1):
    line(
        [guard + s * 0.007 * cross, guard + 0.171 * axis + s * 0.008 * cross, glint],
        0.0026,
        steel,
        3,
        13,
        4,
    )
hinge("Glint", glint, "Hilt")
bead(glint, 0.0013, silver, 3, 5)
hinge("Streamer", guard - 0.109 * tangent, "Hilt")
for j in range(2):

    def streamer(u, v):
        return (
            guard
            - 0.109 * tangent
            + V(
                (
                    -0.021 * sin(8 * u + j),
                    0.011 * (2 * v - 1),
                    -0.211 * u + 0.052 * u * j,
                )
            )
        )

    shell(4, 12, streamer, hide, 0)
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("The Lost Watch")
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
obj = bpy.data.objects.new("Gloamfarer · The Lost Watch", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = {"Idle": 95, "Move": 36, "Attack": 76, "Hit": 20, "Victory": 86, "Yield": 62}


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
    grip = attack * pulse(1, 14, 20, 33)
    sweep = attack * pulse(8, 19, 26, 39)
    wind = attack * pulse(14, 31, 39, 62)
    stridein = attack * pulse(18, 32, 46, 64)
    strike = attack * pulse(26, 39, 39, 53)
    returnstroke = attack * pulse(40, 54, 56, 71)
    win = action == "Victory"
    bow = win * pulse(3, 23, 31, 53)
    dawn = win * pulse(31, 54, 62, 83)
    recoil = (action == "Hit") * pulse(0, 5, 8, 19)
    fall = beat("Yield", 0.032, 0.779)
    mourn = beat("Yield", 0.381, 0.982)
    q = Q(Z, 0.087 * walk - 0.211 * sweep + 0.146 * strike) @ Q(
        X, 0.056 * stridein + 0.071 * fall
    )
    sq = Q(
        X,
        0.091 * stridein
        + 0.216 * strike
        - 0.096 * sweep
        - 0.163 * dawn
        + 0.325 * mourn
        + 0.174 * bow
        - 0.221 * recoil
        - 0.024 * idle,
    ) @ Q(
        Z, -0.153 * walk + 0.26 * strike - 0.251 * sweep + 0.234 * recoil + 0.121 * dawn
    )
    shift = V(
        (
            0.024 * walk - 0.07 * stridein,
            -0.199 * stridein - 0.102 * strike + 0.079 * recoil - 0.082 * fall,
            -0.031 * walk * walk
            - 0.017 * step
            - 0.112 * stridein
            - 0.039 * strike
            - 0.064 * recoil
            - 0.326 * fall
            - 0.011 * idle,
        )
    )
    key("Body", q, shift)
    key("Spine", sq)
    key(
        "Head",
        Q(
            Z,
            -0.166 * idle
            - 0.298 * wind
            - 0.391 * strike
            - 0.112 * sweep
            - 0.346 * grip
            - 0.344 * bow
            + 0.133 * dawn
            - 0.319 * recoil
            + 0.138 * mourn,
        )
        @ Q(
            X,
            0.186 * bow
            + 0.152 * grip
            - 0.371 * dawn
            + 0.058 * sweep
            - 0.217 * strike
            - 0.111 * recoil
            + 0.268 * mourn
            + 0.043 * wave,
        ),
    )
    key(
        "Pouch",
        Q(
            X,
            -0.123 * walk
            - 0.29 * stridein
            + 0.096 * recoil
            + 0.037 * idle
            - 0.417 * fall,
        ),
    )
    key(
        "Canister",
        Q(
            X,
            -0.271 * walk
            - 0.238 * stridein
            - 0.166 * wind
            - 0.651 * fall
            + 0.183 * recoil
            + 0.054 * idle
            - 0.164 * bow,
        )
        @ Q(Y, 0.095 * wave + 0.062 * strike),
    )
    key(
        "Bell",
        Q(
            X,
            0.279 * walk
            - 0.313 * sweep
            - 0.421 * strike
            - 0.422 * fall
            + 0.211 * recoil
            + 0.097 * idle
            - 0.126 * bow,
        )
        @ Q(Y, 0.187 * wave + 0.216 * strike + 0.128 * bow),
    )
    key(
        "Vow",
        Q(
            X,
            0.172 * walk
            - 0.263 * grip
            - 0.193 * stridein
            - 0.337 * fall
            + 0.129 * recoil
            + 0.072 * idle
            - 0.193 * bow,
        )
        @ Q(Y, 0.116 * wave + 0.264 * strike + 0.232 * bow),
    )
    key(
        "Streamer",
        Q(
            X,
            0.413 * walk
            - 0.531 * sweep
            + 1.352 * strike
            + 0.486 * fall
            + 0.379 * recoil
            + 0.103 * idle
            + 0.729 * dawn,
        )
        @ Q(Y, 0.179 * wave - 0.493 * sweep + 0.166 * strike),
    )
    for j in range(3):
        key(
            f"Tally.{j}",
            Q(
                X,
                -0.115 * walk
                - 0.141 * grip
                - 0.229 * strike
                - 0.296 * fall
                + 0.124 * recoil
                + 0.031 * idle
                - 0.138 * bow
                - 0.011 * j,
            )
            @ Q(Y, 0.097 * wave - 0.237 * wind + 0.391 * strike + 0.15 * bow),
        )
    for s in (-1, 1):
        h = str(s)
        key(
            "Cape." + h,
            Q(
                Y,
                -s
                * (
                    0.17 * wind
                    + 0.137 * recoil
                    + 0.149 * dawn
                    + 0.2 * sweep
                    + 0.091 * s * walk
                ),
            )
            @ Q(X, 0.107 * grip - 0.078 * s * walk - 0.099 * bow + 0.093 * mourn),
        )
        key(
            "Cloak." + h,
            Q(
                X,
                0.243 * step
                + 0.178 * walk * s
                + 0.361 * wind
                + 0.393 * fall
                + 0.167 * recoil
                + 0.075 * bow
                - 0.052 * idle,
            )
            @ Q(Y, -s * (0.163 * fall + 0.264 * wind + 0.087 * wave))
            @ Q(Z, -0.119 * walk - 0.291 * wind + 0.093 * returnstroke),
        )
        key(
            "Tab." + h,
            Q(
                X,
                -0.116 * step
                - 0.261 * max(0, s * stride)
                - (0.415 if s < 0 else 0.047) * stridein
                - 0.667 * fall
                + 0.093 * recoil
                - 0.087 * bow
                + 0.028 * idle,
            )
            @ Q(Y, -s * (0.131 * fall + 0.087 * stridein + 0.059 * wave)),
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
                s * (0.053 * stridein * lead + 0.054 * fall),
                0.171 * s * stride
                + (-0.427 * stridein - 0.223 * fall if lead else 0.275 * fall),
                0.129 * max(0, s * walk) ** 2
                + (
                    0.141 * attack * (pulse(18, 25, 26, 32) + pulse(46, 53, 55, 64))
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
            -Y + s * X * (0.177 + 0.189 * fall),
        )
        wrist = arms[s][-1]
        home = root + shift + q @ (spine - root + sq @ (wrist - spine))
        if lead:
            goal = home + V(
                (
                    -0.19 * recoil,
                    -0.117 * walk - 0.022 * idle - 0.256 * mourn,
                    0.189 * recoil + 0.064 * step,
                )
            )
            goal = goal.lerp(V((-0.699, -0.141, 1.511)), sweep)
            goal = goal.lerp(V((-0.421, -0.438, 1.533)), bow)
            goal = goal.lerp(V((-0.362, -0.348, 1.625)), dawn)
            goal = goal.lerp(V((-0.527, -0.527, 1.172)), returnstroke)
            orient = (
                Q(Z, -0.177 * walk + 0.256 * sweep - 0.71 * returnstroke)
                @ Q(
                    X,
                    0.058 * idle
                    - 0.352 * walk
                    - 0.314 * grip
                    - 0.977 * sweep
                    - 0.866 * returnstroke
                    - 0.722 * recoil
                    - 1.336 * fall
                    - 0.772 * bow
                    - 2.394 * dawn,
                )
                @ Q(Y, 1.504 * sweep + 0.447 * recoil + 0.289 * bow + 0.056 * walk)
            )
            final = (glint - wrist).rotation_difference(V((0.148, -0.972, -0.064)))
            goal = goal.lerp(V((0, -2.183, 1.214)) - final @ (glint - wrist), strike)
            orient = orient.slerp(final, strike)
            goal.z = max(goal.z, 0.037 - (orient @ (glint - wrist)).z)
        else:
            goal = home + V(
                (
                    0.068 * recoil,
                    0.134 * walk - 0.016 * idle - 0.131 * mourn,
                    0.056 * idle + 0.126 * recoil,
                )
            )
            goal = goal.lerp(V((0.18, -0.299, 1.683)), grip)
            goal = goal.lerp(V((0.591, 0.052, 1.245)), strike)
            goal = goal.lerp(
                V((0.149, -0.283, 1.442 + 0.255 * dawn)), bow + dawn * 0.891
            )
            orient = (
                q
                @ sq
                @ Q(
                    X,
                    -1.979 * grip
                    + 0.366 * strike
                    - 0.121 * returnstroke
                    - 0.153 * mourn
                    + 0.051 * idle
                    - 1.29 * bow
                    - 1.966 * dawn,
                )
                @ Q(
                    Y,
                    0.361 * grip
                    + 0.159 * bow
                    + 0.283 * dawn
                    + 0.077 * walk
                    - 0.233 * recoil,
                )
            )
        reach(
            arms[s],
            "Sleeve.",
            "Forearm.",
            "Hand.",
            goal,
            orient,
            0.829 * s * X - Z + 0.404 * Y,
            True,
        )
        for j in range(5):
            bend = (
                0.034 * recoil
                - 0.046 * mourn
                + 0.031 * idle
                + 0.026 * walk
                + 0.043 * bow
                - 0.036 * sweep
                if lead
                else 0.21 * recoil
                + 0.151 * walk
                - 0.263 * bow
                - 0.137 * strike
                + 0.422 * grip
                - 0.227 * mourn
                + 0.087 * idle
            )
            key(f"Finger.{h}.{j}", Q(Y, s * bend * (1 - 0.151 * j)))


bake(rig, tuple(counts.values()), pose)
