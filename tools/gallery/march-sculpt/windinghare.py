"""Winding Hare, Procession. Blender -- <catalog original.glb> <model.glb>."""

import sys, bpy, hashlib, random
from math import pi, tau, sin, cos, exp, atan2
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source = Path(sys.argv[sys.argv.index("--") + 1])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "d3758db4faf32418e72a1f418445bb1d179922e739bacf4463710870cc944575"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
# The reference pose is deliberately asymmetrical. Preserve the raised
# paw and crouched haunches, rebuild in the courtyard's forward axis.
old = bpy.data.objects["Winding Hare"].find_armature()
assert all(
    n in old.data.bones for n in ("Ear.0", "ForeRaised.Lower", "SpringNear.Upper")
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Winding Hare"
joints = rig.data.edit_bones
joints.remove(joints[0])
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(4996)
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
    pipe(lambda u: p + a * cos(tau * u) + b * sin(tau * u), r, c, 1, m, n)


def disk(p, axis, r, depth, c):
    a = axis.orthogonal().normalized()
    b = axis.cross(a)
    steps = [(0, -1), (0.87, -1), (1, -0.72), (1, 0.72), (0.87, 1), (0, 1)]

    def face(u, v):
        scale, h = steps[round(u * 5)]
        return p + axis * depth * h + (a * cos(tau * v) + b * sin(tau * v)) * scale * r

    shell(28, 5, face, lambda u, v: shade(c, 1.23 if u in (0.2, 0.8) else 0.93), 1)


def bolt(p, axis, r):
    disk(p, axis, r, r * 0.39, brass)
    v = axis.orthogonal().normalized() * r * 0.65
    u = p + axis * (0.385 * r)
    rod(u - v, u + v, r * 0.102, soot, 1, 2, 6)


soot = (0.027, 0.013, 0.007)
hide = (0.234, 0.138, 0.082)
sable = (0.153, 0.077, 0.035)
flax = (0.534, 0.355, 0.192)
ivory = (0.789, 0.591, 0.409)
cream = (0.992, 0.854, 0.648)
rose = (0.389, 0.177, 0.11)
brass = (0.532, 0.263, 0.071)
edge = (0.921, 0.567, 0.193)
nacre = (0.752, 0.54, 0.404)


def pearl(u, v):
    v += 0.04 * sin(21 * u + 7 * v)
    w = 0.4 + 0.32 * cos(25 * u - 13 * v) + 0.22 * sin(51 * v - 19 * u)
    a = mix(nacre, (0.67, 0.581, 0.808), w * w)
    return shade(
        mix(a, cream, 0.45 * sin(11 * v + 37 * u) ** 6), 0.713 + 0.09 * cos(v * 31)
    )


def spline(rows, u):
    u = u * (len(rows) - 1)
    i = min(len(rows) - 2, max(0, int(u)))
    a, b, c, d = [rows[max(0, min(j, len(rows) - 1))] for j in range(i - 1, i + 3)]
    t = u - i
    return b + 0.5 * t * (
        c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))
    )


def tuft(p, d, n, width, c):
    side = d.cross(n).normalized()

    def point(u, v):
        a = tau * v
        return (
            p
            + d * u
            + width
            * (
                n * (0.48 * sin(pi * u) + 0.32 * sin(a))
                + side * (cos(a) + 0.224 * sin(2 * pi * u))
            )
            * max(0.001, 1 - u**2) ** 0.68
        )

    shell(
        4,
        4,
        point,
        lambda u, v: shade(c, 0.673 + 0.69 * u + 0.193 * sin(tau * v)),
        0,
        side.cross(n).dot(d) < 0,
        0.272,
    )


def fleece(rows, color, coats=0, length=0.063, side=X, detail=30):
    # Each station stores centre, cross radius and vertical radius.
    rows = (
        [V(row[:3]) for row in rows],
        [row[3] for row in rows],
        [row[4] for row in rows],
    )

    def frame(u):
        p = spline(rows[0], u)
        d = (spline(rows[0], u + 0.0001) - spline(rows[0], u - 0.0001)).normalized()
        z = d.cross(side).normalized()
        x = z.cross(d).normalized()
        return p, x, z, d

    def skin(u, v):
        p, x, z, d = frame(u)
        return (
            p
            + x * (spline(rows[1], u) * cos(tau * v))
            + z * (spline(rows[2], u) * sin(tau * v))
        )

    def at(u, v):
        return color(u, v) if callable(color) else color

    shell(detail, detail, skin, at, noise=0.225)
    for i in range(coats):
        u = rand(0.053, 0.914)
        v = rand(0, 1)
        p = skin(u, v)
        a, x, z, d = frame(u)
        n = (p - a).normalized()
        t = (skin(u + 0.001, v) - p).normalized()
        sideward = n.cross(t).normalized()
        h = length * rand(0.69, 1.38)
        tangent = (
            t * rand(0.61, 1.14)
            + sideward * rand(-0.176, 0.176)
            + n * rand(0.094, 0.201)
        )
        width = h * rand(0.083, 0.163)
        tint = shade(at(u, v), rand(0.738, 1.221))
        if p.z > 0.112 and u > 0.058:
            tuft(p - n * h * 0.096, tangent * h, n, width, tint)
    return skin


def mosaic(fn, across, along, lining):
    # The gilt arrises follow the same curved surface as the shell panels.
    shell(across * 9, along * 8, fn, pearl, 3)
    # Turn the edge in against the fur, including the underside
    # of each shoulder boss when the hare fully extends its paw.
    for j in (0, 1):
        for swap in (False, True):

            def lip(t, u):
                a, b = (j, t) if swap else (t, j)
                p = fn(a, b)
                return p + (lining(a, b) - p) * u * 1.16

            shell(4, 32, lip, lambda t, u: mix(brass, sable, u), 1)
            pipe(lambda t: lip(t, 0.317), 0.0027, brass, 1, 26, 5)
    for i in range(across + 1):
        pipe(lambda u: fn(u, i / across), 0.0057, brass, 1, 22)
    for j in range(along + 1):
        pipe(lambda u: fn(j / along, u), 0.0043, brass, 1, 21)
        for i in range(across + 1):
            p = fn(j / along, i / across)
            bead(p, 0.009, brass, 1, 9)
            for k in (-1, 1):
                if 0 <= i + k <= across and j < along:
                    pipe(
                        lambda u: fn(
                            (j + 0.147 * u) / along, (i + k * 0.141 * (1 - u)) / across
                        ),
                        0.0024,
                        brass,
                        1,
                        4,
                        5,
                    )


def shape(p, q):
    # Curves for the side panels and the two mirrored hind limbs.
    return (p.x, p.y, p.z, q, q)


rump = V((0, 0.357, 0.533))
chest = V((0, -0.112, 0.969))
neck = V((0, -0.204, 1.074))
skull = V((0, -0.544, 1.303))
hinge("Body", rump, None)
back = fleece(
    [
        (0, -0.303, 1.126, 0.018, 0.027),
        (0, -0.194, 1.033, 0.13, 0.166),
        (0, -0.054, 0.912, 0.202, 0.238),
        (0, 0.163, 0.76, 0.24, 0.296),
        (0, 0.37, 0.572, 0.216, 0.274),
        (0, 0.532, 0.374, 0.201, 0.185),
        (0, 0.571, 0.169, 0.094, 0.086),
        (0, 0.571, 0.137, 0.011, 0.021),
    ],
    lambda u, v: mix(hide, flax, 0.537 - 0.248 * cos(7 * v) + 0.157 * sin(13 * u)),
    668,
    0.086,
    detail=41,
)


def saddle(u, v):
    a = 0.183 + 0.631 * u + 0.028 * sin(pi * v)
    b = -0.25 + (v - 0.5) * (0.377 + 0.047 * sin(2 * pi * u))
    p = back(a, b)
    return p + 0.037 * V((cos(tau * b), -sin(tau * b) * 0.659, -sin(tau * b) * 0.841))


mosaic(
    saddle,
    4,
    6,
    lambda u, v: back(
        0.183 + 0.631 * u + 0.028 * sin(pi * v),
        -0.25 + (v - 0.5) * (0.377 + 0.047 * sin(2 * pi * u)),
    ),
)
hinge("Tail", V((0, 0.539, 0.221)))
tail = fleece(
    [
        (0, 0.49, 0.189, 0.021, 0.031),
        (0, 0.61, 0.158, 0.108, 0.086),
        (0, 0.741, 0.193, 0.108, 0.073),
        (0, 0.823, 0.291, 0.061, 0.064),
        (0, 0.864, 0.384, 0.001, 0.001),
    ],
    ivory,
    174,
    0.061,
)
mosaic(
    lambda u, v: tail(0.28 + 0.672 * u, 0.25 + 0.36 * (v - 0.5))
    + 0.026 * V((2 * v - 1, 0.8, 0)),
    2,
    2,
    lambda u, v: tail(0.28 + 0.672 * u, 0.25 + 0.36 * (v - 0.5)),
)
hinge("Neck", neck)
fleece(
    [
        (0, -0.681, 1.365, 0.041, 0.072),
        (0, -0.544, 1.287, 0.106, 0.147),
        (0, -0.41, 1.218, 0.113, 0.123),
        (0, -0.252, 1.099, 0.147, 0.151),
        (0, -0.132, 1.01, 0.151, 0.156),
        (0, -0.021, 0.93, 0.088, 0.079),
    ],
    lambda u, v: mix(hide, ivory, 0.556 - 0.304 * sin(tau * v)),
    352,
    0.091,
)
hinge("Head", skull, "Neck")
muzzle = fleece(
    [
        (0, -0.883, 1.338, 0.004, 0.005),
        (0, -0.855, 1.329, 0.055, 0.054),
        (0, -0.787, 1.319, 0.081, 0.085),
        (0, -0.669, 1.323, 0.112, 0.123),
        (0, -0.573, 1.317, 0.113, 0.126),
        (0, -0.473, 1.283, 0.061, 0.092),
        (0, -0.431, 1.269, 0.009, 0.013),
    ],
    lambda u, v: mix(flax, ivory, 0.44 + 0.311 * sin(tau * v) + 0.142 * cos(21 * u)),
    302,
    0.024,
    detail=32,
)
hinge("Chin", V((0, -0.71, 1.295)), "Head")
oval(V((0, -0.797, 1.271)), 0.048 * X, 0.071 * Y, 0.029 * Z, ivory, 0, 19, 11)
hinge("Nose", V((0, -0.824, 1.352)), "Head")
nose = V((0, -0.872, 1.352))
oval(nose, X * 0.041, Y * 0.018, Z * 0.022, rose, 0, 23, 11)
for s in (-1, 1):
    bind("Nose")
    oval(
        nose + V((0.019 * s, -0.011, 0)),
        X * 0.011,
        Y * 0.006,
        X * 0.005 * s + Z * 0.005,
        soot,
        0,
        14,
        7,
    )
    bind("Head")
    cheek = V((0.041 * s, -0.825, 1.312))
    oval(cheek, X * 0.047, Y * 0.056, Z * 0.05, ivory, 0, 24, 14)
    pipe(
        lambda u: cheek
        + V(
            (
                0.041 * s * sin(pi * u / 2) - 0.041 * s * (1 - u),
                -0.056 + 0.071 * u,
                -0.022 - 0.028 * sin(pi * u),
            )
        ),
        0.0028,
        hide,
        0,
        13,
        5,
    )
    hinge("Whiskers." + str(s), cheek, "Head")
    for i in range(13):
        t = i / 12
        p = cheek + V((s * 0.036, -0.029 + 0.009 * (i % 3), -0.021 + 0.034 * t))
        d = V((s * rand(0.131, 0.224), -0.074 + 0.103 * t, -0.07 + 0.086 * t))
        bead(p, 0.0041, hide, 0, 6)
        pipe(
            lambda u: p + d * u + Z * 0.026 * sin(pi * u) + Y * 0.056 * u * u,
            lambda u: 0.00134 * (1 - 0.937 * u),
            ivory if i % 4 else hide,
            0,
            9,
            4,
        )
    bind("Head")
    n = V((s * 0.924, -0.326, 0.164)).normalized()
    x = V((s * 0.326, 0.924, 0)).normalized()
    z = x.cross(n) * -s
    eye = V((s * 0.099, -0.676, 1.363))
    oval(eye, 0.055 * x, 0.046 * z, 0.024 * n, hide, 0, 20, 11)
    oval(
        eye + 0.01 * n,
        0.041 * x,
        0.036 * z,
        0.026 * n,
        (0.049, 0.019, 0.009),
        2,
        28,
        15,
    )
    oval(
        eye + 0.028 * n,
        0.022 * x,
        0.022 * z,
        0.012 * n,
        (0.224, 0.062, 0.019),
        2,
        24,
        11,
    )
    oval(
        eye + 0.034 * n,
        0.017 * x,
        0.018 * z,
        0.008 * n,
        (0.01, 0.004, 0.003),
        2,
        23,
        13,
    )
    bead(eye + 0.041 * n - 0.007 * x + 0.008 * z, 0.0051, cream, 2)
    bead(eye + 0.038 * n + 0.012 * x + 0.005 * z, 0.0019, ivory, 2)
    for j in (-1, 1):

        def lid(t):
            a = t * pi
            return (
                eye
                + x * 0.044 * cos(a)
                + z * j * 0.029 * sin(a)
                + n * (0.011 + 0.013 * sin(a))
            )

        pipe(lid, 0.0056, sable, 0, 20)
        pipe(
            lambda t: lid(t) + j * z * 0.009 + 0.001 * n,
            lambda u: 0.006 + 0.004 * sin(pi * u),
            flax if j > 0 else rose,
            0,
            20,
        )
        for i in range(11):
            p = lid(0.049 + 0.09 * i) + j * z * 0.017
            tuft(
                p - 0.011 * n,
                x * 0.031 + n * 0.012 + z * j * 0.011,
                n,
                0.007,
                ivory if j > 0 else flax,
            )
    for i in range(14):
        a = pi * (i + 0.5) / 14
        p = eye + x * 0.048 * cos(a) + z * 0.046 * sin(a)
        tuft(
            p - 0.014 * n,
            0.037 * x + n * 0.016 + z * 0.012,
            n,
            0.0064,
            shade(ivory, 0.752 + 0.308 * sin(a)),
        )
    hinge("Lid." + str(s), eye, "Head", x)
    shell(
        16,
        9,
        lambda u, v: eye
        + x * 0.041 * sin((v - 0.5) * pi)
        + 0.045
        * cos((v - 0.5) * pi)
        * (n * cos(0.807 + u * 1.36) + z * sin(0.807 + u * 1.36)),
        hide,
        0,
        s < 0,
    )
# Crown is braced at the ear roots, with freestanding hour marks.
crown = V((0, -0.416, 1.402))
hinge("Halo", crown, "Head")
ring(crown, X * 0.284, Z * 0.284, 0.0038, brass, 68)
for i in range(36):
    d = X * cos(tau * i / 36) + Z * sin(tau * i / 36)
    rod(
        crown + 0.264 * d,
        crown + d * (0.332 if i % 3 == 0 else 0.289),
        0.003 if i % 3 == 0 else 0.0018,
        brass,
        1,
        3,
        5,
    )
    if i % 3 == 0:
        bead(crown + 0.284 * d, 0.0061, edge, 1, 8)
joints_normal = {}
for s in (-1, 1):
    p = V((s * 0.071, -0.529, 1.386))
    anchor = crown + X * s * 0.284
    pipe(lambda t: p.lerp(anchor, t) + Z * 0.069 * sin(pi * t), 0.0046, brass)
    rod(anchor, crown + X * s * 0.222 + Z * 0.068, 0.0034, brass)
    bind("Head")
    oval(p + V((0, -0.018, -0.038)), X * 0.057, Y * 0.067, Z * 0.064, flax, 0, 18, 12)
    hinge("Ear." + str(s), p, "Head")
    q = V((-0.617, 0.591, 2.08)) if s < 0 else V((0.584, -1.136, 2.143))
    d = (q - p).normalized()
    n = V((-0.92, -0.942, 0.264)) if s < 0 else V((-0.872, -0.981, 0.04))
    n = (n - d * n.dot(d)).normalized()
    width = d.cross(n)
    joints_normal[s] = n.copy()

    def path(t):
        return p + (q - p) * t - Z * 0.045 * sin(t * tau) + n * 0.064 * sin(t * pi)

    def radius(t):
        return spline(
            [0.027, 0.052, 0.063, 0.043, 0.072, 0.144, 0.138, 0.084, 0.001], t
        )

    def skin(t, v):
        return (
            path(t)
            + width * radius(t) * cos(tau * v)
            + n * sin(tau * v) * (0.028 - 0.024 * t)
        )

    shell(
        20,
        48,
        skin,
        lambda t, v: (
            pearl(t, v) if t > 0.423 else mix(flax, rose, 0.45 + 0.389 * sin(tau * v))
        ),
        3,
    )
    for i in range(32):
        a = rand(0, 0.414)
        v = rand(0, 1)
        u = (skin(a, v) - path(a)).normalized()
        tuft(
            skin(a, v) - u * 0.008,
            d * 0.039 + u * 0.011,
            u,
            0.011,
            shade(ivory, rand(0.44, 0.941)),
        )
    for j in (0, 0.5):
        pipe(lambda t: skin(0.371 + 0.629 * t, j), 0.0056, brass, 1, 33)
        for i in range(1, 13):
            t = 0.38 + i * 0.048
            u = skin(t, j)
            v = path(t)
            rod(
                u,
                u.lerp(v, 0.17 if i % 3 == 0 else 0.093) + n * 0.01,
                0.0027,
                brass,
                1,
                3,
                6,
            )
            bead(u, 0.0054, edge, 1, 6)
    # Both face and reverse have raised arbors and an engraved open hand.
    hub = path(0.549)
    rod(hub - 0.035 * n, hub + 0.035 * n, 0.021, brass)
    hinge("Hand." + str(s), hub, "Ear." + str(s), n)
    for j in (-1, 1):
        base = hub + j * n * 0.033
        length = (q - p).length * 0.338
        ring(base, d * 0.041, width * 0.041, 0.006, brass)
        bolt(base + j * n * 0.006, n * j, 0.012)
        rod(base - 0.057 * d, base + length * d, 0.0056, brass)
        ring(base + d * length * 0.427, d * 0.028, width * 0.028, 0.0057, brass, 19)
        for k in (-1, 1):
            point = base + length * 0.809 * d + width * 0.021 * k
            rod(point, base + length * d, 0.0043, brass)
            rod(point, base + length * 0.664 * d, 0.0043, brass)
hind = {}
front = {}
digits = {}
for s in (-1, 1):
    h = str(s)
    hip = V((s * 0.223, 0.401, 0.478))
    knee = V((s * 0.299, 0.029, 0.759))
    heel = V((s * 0.273, 0.498, 0.071))
    hind[s] = (hip, knee, heel)
    hinge("Haunch." + h, hip)
    thigh = fleece(
        [
            shape(knee + V((0, -0.092, 0.067)), 0.014),
            shape(knee + V((0, -0.057, 0.043)), 0.089),
            shape(knee, 0.131),
            shape(knee.lerp(hip, 0.33), 0.167),
            shape(knee.lerp(hip, 0.736), 0.182),
            shape(hip, 0.152),
            shape(hip + V((0, 0.092, -0.172)), 0.104),
            shape(hip + V((0, 0.143, -0.234)), 0.011),
        ],
        lambda u, v: mix(hide, ivory, 0.591 + 0.167 * cos(8 * u + 6 * v)),
        261,
        0.074,
        detail=26,
    )
    for i in range(53):
        t = rand(0.16, 0.697)
        v = (0 if s == 1 else 0.5) + rand(-0.202, 0.189)
        p = thigh(t, v)
        n = ((thigh(t, v + 0.001) - p).cross(thigh(t + 0.001, v) - p)).normalized()
        d = (thigh(t + 0.001, v) - p).normalized()
        pipe(
            lambda u: p + n * (0.009 * sin(pi * u) - 0.004) + 0.079 * d * u,
            lambda u: 0.0023 * (1 - u),
            shade(ivory, rand(0.619, 1.136)),
            0,
            5,
            4,
        )
    hinge("Shin." + h, knee, "Haunch." + h)
    fleece(
        [
            shape(knee + Z * 0.019, 0.081),
            shape(knee, 0.09),
            shape(knee.lerp(heel, 0.226), 0.102),
            shape(knee.lerp(heel, 0.671), 0.069),
            shape(knee.lerp(heel, 0.923), 0.047),
            shape(heel, 0.05),
            shape(heel + V((0, 0.024, 0)), 0.009),
        ],
        flax,
        167,
        0.049,
        detail=21,
    )
    hinge("Hock." + h, heel, "Shin." + h)
    toe = V((s * 0.269, -0.106, 0.068))
    fleece(
        [
            shape(heel + 0.052 * Y, 0.011),
            shape(heel, 0.057),
            shape(heel.lerp(toe, 0.19), 0.041),
            shape(heel.lerp(toe, 0.627), 0.048),
            shape(heel.lerp(toe, 0.865), 0.063),
            shape(toe, 0.051),
        ],
        hide,
        117,
        0.034,
        detail=20,
    )
    oval(heel, X * 0.057, Y * 0.058, Z * 0.0708, hide, 0, 15, 14)
    hinge("Foot." + h, toe, "Hock." + h)
    oval(toe, X * 0.091, Y * 0.112, Z * 0.0678, flax, 0, 17, 14)
    for j in range(4):
        spread = j - 1.5
        p = toe + V((spread * 0.049, -0.057, -0.016))
        q = p + V((spread * 0.016, -0.111 + 0.019 * spread**2, -0.01))
        hinge(f"Pad.{s}.{j}", p, "Foot." + h)
        fleece(
            [
                shape(p + 0.032 * Y, 0.013),
                shape(p, 0.029),
                shape(p.lerp(q, 0.56) + Z * 0.015, 0.038),
                shape(q, 0.025),
                shape(q - 0.013 * Y, 0.011),
            ],
            flax,
            16,
            0.029,
            detail=12,
        )
        pipe(
            lambda t: q - Y * 0.047 * t + Z * (0.011 * sin(pi * t) - 0.0415 * t * t),
            lambda t: 0.014 * (1 - 0.987 * t),
            sable,
            1,
            10,
            7,
        )
    raised = s == 1
    a = V((s * 0.157, -0.151, 0.984))
    elbow = V((s * 0.189, -0.273, 0.646)) if raised else V((s * 0.219, -0.04, 0.641))
    w = V((s * 0.157, -0.739, 0.894)) if raised else V((s * 0.212, -0.306, 0.112))
    front[s] = (a, elbow, w)
    hinge("Arm." + h, a)
    upper = fleece(
        [
            shape(a + Z * 0.136, 0.039),
            shape(a + Z * 0.061, 0.106),
            shape(a, 0.129),
            shape(a.lerp(elbow, 0.27), 0.117),
            shape(a.lerp(elbow, 0.71), 0.065),
            shape(elbow, 0.063),
            shape(elbow - Z * 0.016, 0.041),
        ],
        flax,
        191,
        0.061,
        detail=21,
    )
    mosaic(
        lambda u, v: upper(0.228 + 0.434 * u, (0.5 if s < 0 else 0) + 0.281 * (v - 0.5))
        + 0.031 * V((s, v - 0.5, 0.28)),
        2,
        2,
        lambda u, v: upper(
            0.228 + 0.434 * u, (0.5 if s < 0 else 0) + 0.281 * (v - 0.5)
        ),
    )
    hinge("Forearm." + h, elbow, "Arm." + h)
    fleece(
        [
            shape(elbow + 0.016 * Y, 0.034),
            shape(elbow, 0.061),
            shape(elbow.lerp(w, 0.184), 0.055),
            shape(elbow.lerp(w, 0.739), 0.034),
            shape(w, 0.043),
        ],
        hide,
        86,
        0.047,
        detail=19,
    )
    hinge("Paw." + h, w, "Forearm." + h)
    palm = w + V((0, -0.084, 0.083 if raised else -0.048))
    along = (palm - w).normalized()
    up = along.cross(X)
    oval(w, X * 0.044, Y * 0.046, Z * 0.041, hide, 0, 15, 9)
    oval(palm.lerp(w, 0.298), 0.061 * X, 0.044 * up, 0.101 * along, flax, 0, 20, 14)
    for j in range(4):
        spread = j - 1.5
        base = palm + X * spread * 0.036 + along * 0.034
        q = base + V(
            (
                spread * 0.011,
                -0.116 + 0.019 * spread**2,
                0.094 + 0.021 * spread if raised else -0.023,
            )
        )
        if not raised:
            q.z = 0.033
        label = f"Digit.{s}.{j}"
        hinge(label, base, "Paw." + h)
        joint_tip = q + V((0.005 * spread, -0.05, 0.018 if raised else -0.0325))
        digits[s, j] = joint_tip
        fleece(
            [
                shape(base - along * 0.039, 0.012),
                shape(base, 0.024),
                shape(base.lerp(q, 0.476) + Z * 0.017, 0.024),
                shape(q, 0.019),
                shape(q - Y * 0.017, 0.006),
            ],
            flax,
            14,
            0.028,
            detail=12,
        )
        pipe(
            lambda t: q.lerp(joint_tip, t) + Z * 0.009 * sin(pi * t),
            lambda t: 0.011 * (1 - 0.989 * t),
            sable,
            1,
            10,
            6,
        )
        if raised and j == 1:
            hinge("Tap", joint_tip, label)
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Fur, opal and gold")
mesh.from_pydata(points, [], faces)
mesh.update()
mesh.polygons.foreach_set("material_index", surfaces)
mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
attr = mesh.color_attributes.new(name="Patina", type="FLOAT_COLOR", domain="POINT")
attr.data.foreach_set("color", [x for col in colors for x in col])
for name, metal, rough in [
    ("March flax", 0.036, 0.746),
    ("Gilt", 0.663, 0.374),
    ("Vitreous", 0.116, 0.149),
    ("Mother of pearl", 0.215, 0.273),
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
    mesh.materials.append(mat)
obj = bpy.data.objects.new("Winding Hare · Procession", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = dict(Idle=96, Move=36, Attack=65, Hit=21, Victory=89, Yield=62)


def pose(name, t, phase, key, beat):
    def pulse(action, a, b, c, d):
        rate = counts[action]
        return beat(action, a / rate, b / rate, c / rate, d / rate)

    sniff = sin(phase * 5)
    glance = pulse("Idle", 11, 20, 34, 44) - 0.7 * pulse("Idle", 54, 62, 76, 83)
    blink = pulse("Idle", 37, 39, 40, 42) + pulse("Idle", 82, 84, 85, 87)
    lift = pulse("Move", 6, 13, 17, 25)
    push = pulse("Move", 0, 6, 6, 13)
    step = pulse("Move", 13, 22, 23, 34)
    run = name == "Move"
    wind = pulse("Attack", 0, 17, 19, 30)
    launch = pulse("Attack", 19, 28, 28, 35)
    tap = pulse("Attack", 22, 34, 34, 45)
    catch = pulse("Attack", 35, 42, 43, 50)
    jump = pulse("Attack", 20, 29, 36, 43)
    back = pulse("Attack", 43, 49, 50, 57)
    settle = pulse("Attack", 54, 58, 59, 65)
    recoil = pulse("Hit", 0, 5, 5, 14)
    shiver = pulse("Hit", 7, 12, 13, 21)
    straighten = pulse("Victory", 1, 21, 52, 75)
    salute = pulse("Victory", 13, 32, 39, 58)
    bow = pulse("Victory", 54, 71, 73, 88)
    yield_down = beat("Yield", 0.092, 0.85)
    sigh = pulse("Yield", 11, 19, 19, 36)
    twitch = pulse("Yield", 41, 45, 45, 51)
    breath = sin(phase * 2) * (1 - yield_down) * (1 - tap)
    pitch = (
        0.029 * breath
        - 0.117 * lift
        + 0.156 * step
        + 0.081 * wind
        - 0.091 * launch
        - 0.122 * tap
        + 0.109 * catch
        - 0.135 * back
        - 0.225 * recoil
        + 0.093 * shiver
        - 0.364 * straighten
        + 0.153 * bow
        + 0.389 * yield_down
    )
    turn = (
        0.096 * glance
        + 0.039 * step
        - 0.151 * wind
        - 0.119 * launch
        + 0.142 * tap
        - 0.127 * catch
        + 0.112 * recoil
        - 0.153 * straighten
        - 0.147 * yield_down
    )
    q = (
        Q(Z, turn)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.036 * glance
            + 0.088 * wind
            - 0.081 * launch
            - 0.109 * recoil
            + 0.042 * salute
            + 0.063 * yield_down,
        )
    )
    shift = V(
        (
            0.029 * glance
            - 0.033 * wind
            + 0.069 * launch
            - 0.049 * catch
            + 0.041 * recoil
            - 0.063 * yield_down,
            0.082 * push
            - 0.091 * step
            + 0.087 * wind
            - 0.103 * launch
            - 0.478 * tap
            - 0.241 * catch
            - 0.094 * back
            + 0.102 * recoil
            - 0.036 * shiver
            - 0.16 * straighten
            - 0.041 * bow
            - 0.077 * yield_down,
            0.009 * breath
            + 0.271 * lift
            + 0.042 * step
            + 0.17 * launch
            + 0.148 * jump
            + 0.143 * back
            + 0.071 * recoil
            + 0.176 * straighten
            + 0.089 * bow
            + 0.081 * yield_down,
        )
    )
    key("Body", q, shift)
    key(
        "Tail",
        Q(
            X,
            0.122 * breath
            + 0.273 * lift
            - 0.132 * wind
            + 0.341 * launch
            + 0.276 * catch
            + 0.242 * straighten
            + 0.091 * yield_down,
        ),
        Z
        * (
            0.064 * wind
            + 0.113 * settle
            + 0.142 * yield_down
            + 0.114 * step
            + 0.114 * catch
            + 0.059 * bow
        ),
    )
    cran = Q(
        X,
        0.043 * breath
        + 0.147 * wind
        - 0.049 * tap
        - 0.147 * catch
        + 0.061 * step
        + 0.116 * salute
        + 0.232 * bow
        + 0.271 * yield_down,
    )
    key("Neck", cran)
    key(
        "Head",
        Q(
            Z,
            0.419 * glance
            - 0.182 * wind
            - 0.111 * tap
            + 0.124 * catch
            + 0.241 * recoil
            + 0.304 * salute
            - 0.226 * yield_down,
        )
        @ Q(
            X,
            -0.044 * breath
            + 0.023 * sniff
            - 0.107 * wind
            + 0.081 * tap
            + 0.084 * step
            + 0.192 * recoil
            - 0.067 * straighten
            + 0.148 * bow
            + 0.237 * yield_down
            + 0.053 * twitch,
        )
        @ Q(Y, -0.211 * glance + 0.19 * wind - 0.273 * shiver + 0.143 * salute),
    )
    key("Nose", Q(X, 0.089 * sniff), Z * 0.004 * sniff)
    key(
        "Chin",
        Q(
            X,
            0.034 * sniff
            + 0.111 * wind
            + 0.148 * recoil
            + 0.149 * salute
            + 0.077 * sigh,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            0.216 * glance
            + 0.089 * lift
            - 0.307 * wind
            + 0.741 * tap
            - 0.371 * catch
            + 0.499 * recoil
            + 0.354 * straighten
            - 0.216 * yield_down,
        ),
    )
    for s in (-1, 1):
        h = str(s)
        key(
            "Whiskers." + h,
            Q(
                Z,
                s
                * (
                    0.111 * sniff
                    + 0.132 * wind
                    - 0.236 * tap
                    + 0.16 * recoil
                    - 0.157 * yield_down
                ),
            ),
        )
        key(
            "Lid." + h,
            Q(
                V((s * 0.326, 0.924, 0)).normalized(),
                s * 1.357 * (blink + recoil + yield_down),
            ),
        )
        # One ear listens a fraction after the other. Rotate the brass
        # hand in the tangent plane of each nacre dial.
        listen = pulse("Idle", 19 + s * 3, 24 + s * 3, 32 + s * 3, 44 + s * 3)
        sweep = (
            0.096 * breath
            + 0.139 * glance
            + 0.322 * listen
            - 0.416 * lift
            - 0.119 * wind
            - 0.426 * launch
            - 0.476 * tap
            + 0.146 * catch
            - 0.284 * back
            - 0.283 * recoil
            + 0.17 * shiver
            + 0.191 * salute
            - 0.141 * bow
            - 0.284 * yield_down
            + 0.123 * twitch
        )
        key(
            "Ear." + h,
            Q(Y, s * sweep)
            @ Q(
                X,
                0.162 * listen
                + 0.097 * step
                - 0.226 * wind
                - 0.137 * launch
                - 0.276 * tap
                + 0.251 * recoil
                - 0.213 * salute
                + 0.173 * bow
                + 0.278 * yield_down,
            )
            @ Q(Z, 0.159 * glance - 0.219 * tap + 0.186 * recoil + 0.241 * straighten),
        )
        axis = joints_normal[s]
        key(
            "Hand." + h,
            Q(
                axis,
                s
                * (
                    0.077 * breath
                    + 0.111 * listen
                    + 0.172 * lift
                    + 0.256 * wind
                    - 0.182 * tap
                    + 0.152 * recoil
                    - 0.243 * straighten
                    + 0.208 * salute
                    + 0.15 * yield_down
                ),
            ),
        )

        def reach(path, label, lower_label, end, goal, orientation, pole):
            a, b, c = path
            hip = rump + shift + q @ (a - rump)
            axis = goal - hip
            u = b - a
            v = c - b
            d = axis.normalized()
            length = min(
                u.length + v.length - 0.002,
                max(abs(u.length - v.length) + 0.003, axis.length),
            )
            extra = axis - d * length
            axis = d * length
            pole = (pole - d * d.dot(pole)).normalized()
            along = (u.length_squared - v.length_squared + length * length) / (
                2 * length
            )
            k = d * along + pole * max(0, u.length_squared - along**2) ** 0.5
            upper = u.rotation_difference(k)
            lower = v.rotation_difference(axis - k)
            key(label + h, q.inverted() @ upper, q.inverted() @ extra)
            key(lower_label + h, upper.inverted() @ lower)
            key(end + h, lower.inverted() @ orientation)

        hip, knee, heel = hind[s]
        forward = pulse("Attack", 20, 36, 44, 57)
        spring = lift + jump + back
        goal = heel + V(
            (
                0.047 * s * spring,
                0.184 * sin(phase) * run - 0.357 * forward,
                0.281 * lift + 0.229 * jump + 0.202 * back,
            )
        )
        reach(
            hind[s],
            "Haunch.",
            "Shin.",
            "Hock.",
            goal,
            Q(X, 0.181 * spring),
            -Y + 0.77 * Z + 0.241 * s * X,
        )
        key("Foot." + h, Q(X, 0.157 * spring))
        for j in range(4):
            key(f"Pad.{s}.{j}", Q(X, 0.102 * spring) @ Q(Z, (j - 1.5) * 0.135 * spring))
        a, elbow, w = front[s]
        if s < 0:
            load = pulse("Attack", 15, 26, 30, 39) + pulse("Attack", 44, 52, 53, 61)
            wave = pulse("Victory", 3, 22, 48, 73)
            skip = pulse("Move", 2, 9, 13, 21)
            stretch = pulse("Attack", 16, 32, 46, 61)
            curl = 0.211 * load + 0.176 * recoil + 0.184 * skip + 0.351 * wave
            wrist = w + V(
                (
                    -0.083 * load - 0.118 * wave,
                    0.072 * skip - 0.38 * stretch - 0.104 * wave - 0.13 * step,
                    0.487 * load
                    + 0.375 * skip
                    + 0.632 * wave
                    + 0.218 * step
                    + 0.157 * recoil
                    + 0.149 * catch,
                )
            )
            wrist_q = Q(X, curl - 0.838 * wave)
        else:
            curl = (
                0.122 * breath
                - 0.178 * glance
                + 0.211 * lift
                + 0.297 * wind
                + 0.182 * catch
                + 0.216 * recoil
                - 0.198 * salute
                + 0.339 * yield_down
            )
            wrist = w + V(
                (
                    0.079 * glance
                    - 0.157 * wind
                    + 0.192 * launch
                    + 0.197 * catch
                    + 0.118 * recoil
                    - 0.217 * salute
                    + 0.051 * yield_down,
                    0.189 * lift
                    - 0.044 * step
                    + 0.294 * wind
                    + 0.111 * launch
                    - 0.126 * catch
                    + 0.234 * recoil
                    - 0.051 * straighten
                    + 0.121 * bow
                    + 0.134 * yield_down,
                    0.041 * breath
                    + 0.041 * glance
                    + 0.376 * lift
                    - 0.094 * step
                    + 0.21 * wind
                    + 0.36 * launch
                    - 0.281 * catch
                    + 0.222 * recoil
                    + 0.35 * straighten
                    + 0.311 * salute
                    - 0.389 * bow
                    - 0.718 * yield_down,
                )
            )
            wrist_q = Q(
                X,
                0.147 * breath
                - 0.283 * glance
                + 0.141 * lift
                - 0.327 * wind
                + 0.572 * catch
                - 0.429 * recoil
                - 0.341 * salute
                + 0.348 * bow
                + 0.991 * yield_down,
            )
            if tap:
                lock = Q(X, 0.659)
                wrist = wrist.lerp(V((0, -1.61, 1.18)) - lock @ (digits[s, 1] - w), tap)
                wrist_q = wrist_q.slerp(lock, tap)
                curl *= 1 - tap
        reach(
            front[s],
            "Arm.",
            "Forearm.",
            "Paw.",
            wrist,
            wrist_q,
            Y - 0.68 * Z + 0.217 * s * X,
        )
        for j in range(4):
            key(
                f"Digit.{s}.{j}",
                Q(X, curl * (1 + 0.107 * j)) @ Q(Z, (j - 1.5) * (0.273 * curl)),
            )
    key("Tap")


bake(rig, tuple(counts.values()), pose)
