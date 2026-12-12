"""Eelgrass Strangler. Run on the restored Dunmire blend at 24 fps."""

import bpy, sys, random
import numpy as np
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.find_armature().data.bones) == 19
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(6163)
tau = 2 * pi


def ease(t):
    v = max(0, min(1, t))
    return v * v * (3 - 2 * v)


def smooth(line, t):
    n = len(line) - 1
    i = max(0, min(n - 1, int(t)))
    a, b, c, d = [line[min(n, max(j, 0))] for j in range(i - 1, i + 3)]
    u = t - i
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


verts = []
weights = []
uvs = []
faces = []
indices = []
materials = []


def group(n):
    return ((n, 1),)


def mix(n, m, t):
    return ((n, 1 - t), (m, t))


def grid(rows, cols, sample, mat, reverse=False):
    base = len(verts)
    if mat not in materials:
        materials.append(mat)
    index = materials.index(mat)
    for i in range(rows + 1):
        for j in range(cols + 1):
            p, w, uv = sample(i / rows, j / cols)
            verts.append(p)
            weights.append(w)
            uvs.append(uv)
            if i < rows and j < cols:
                a = base + i * (cols + 1) + j
                f = (a, a + 1, a + cols + 2, a + cols + 1)
                faces.append(f[::-1] if reverse else f)
                indices.append(index)


def oval(p, x, y, z, mat, w, n=14, m=9, patch=(0.453, 0.357)):
    def at(u, v):
        a = tau * v
        point = p + sin(u * pi) * (x * cos(a) + y * sin(a)) - z * cos(u * pi)
        return (
            point,
            w,
            (patch[0] + 0.023 * cos(a), patch[1] + 0.019 * sin(a) + 0.043 * (u - 0.5)),
        )

    grid(m, n, at, mat, x.cross(y).dot(z) < 0)


def tube(curve, radius, w, mat, n=10, k=6, texture=None):
    frames = []
    for i in range(n + 1):
        u = i / n
        d = (curve(min(1, u + 0.0001)) - curve(max(0, u - 0.0001))).normalized()
        if i == 0:
            a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        a = b.cross(d)
        frames.append((a, b))

    def at(u, v):
        a, b = frames[round(u * n)]
        r = radius(u) if callable(radius) else radius
        weight = w(u) if callable(w) else w
        coords = texture(u, v) if texture else (u, v)
        return curve(u) + r * (a * cos(tau * v) + b * sin(tau * v)), weight, coords

    grid(n, k, at, mat)


F = Q(Z, 0.84) @ (-Y)
R = Q(Z, 0.84) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 688, 1 - y / 688


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Dunmire", folder / "march-concepts/eelgrass_strangler.webp")
back = paint(
    "Reverse scales", folder / "march-back-paintings/eelgrass_strangler-rear.webp"
)
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
umber = material("Peat shadow", (0.042, 0.026, 0.019))
bronze = material("River bronze", (0.196, 0.126, 0.07))
tarnish = material("Patina", (0.099, 0.076, 0.047))
moss = material("Twisted weed", (0.102, 0.078, 0.013))
sedge = material("Rush edge", (0.263, 0.191, 0.063))
scar = material("Healed cut", (0.272, 0.127, 0.083))
pearl = material("Pearl", (0.539, 0.444, 0.364))
slate = material("Plum grey", (0.097, 0.076, 0.081))
mouth = material("Maroon", (0.048, 0.009, 0.009))
eye = material("Jet", (0.011, 0.007, 0.008))
gleam = material("Sun", (0.859, 0.766, 0.694))
for m in (eye, pearl, slate, bronze, moss, front, back):
    m.roughness = 0.175 if m == eye else 0.492
    if m.use_nodes:
        m.node_tree.nodes["Principled BSDF"].inputs[
            "Roughness"
        ].default_value = m.roughness

# A low return coil supporting a raised S-bend. The first ring beyond
# the ground is the fulcrum from which the animal throws its head.
centers = [
    V(x)
    for x in [
        (0.279, 0.039, 0.022),
        (0.104, 0.136, 0.052),
        (-0.041, 0.234, 0.082),
        (-0.233, 0.337, 0.116),
        (-0.421, 0.424, 0.127),
        (-0.656, 0.448, 0.14),
        (-0.861, 0.361, 0.143),
        (-1.011, 0.178, 0.151),
        (-1.033, -0.056, 0.159),
        (-0.947, -0.298, 0.161),
        (-0.746, -0.484, 0.166),
        (-0.468, -0.613, 0.17),
        (-0.175, -0.692, 0.174),
        (0.141, -0.711, 0.181),
        (0.458, -0.627, 0.188),
        (0.716, -0.465, 0.195),
        (0.867, -0.221, 0.201),
        (0.896, 0.057, 0.208),
        (0.802, 0.293, 0.246),
        (0.626, 0.467, 0.294),
        (0.417, 0.541, 0.36),
        (0.204, 0.508, 0.486),
        (0.011, 0.392, 0.618),
        (-0.142, 0.272, 0.791),
        (-0.178, 0.146, 1.012),
        (-0.132, 0.021, 1.186),
        (-0.018, -0.072, 1.304),
        (0.125, -0.171, 1.392),
        (0.259, -0.282, 1.447),
        (0.361, -0.376, 1.479),
    ]
]
widths = [
    0.009,
    0.048,
    0.082,
    0.116,
    0.127,
    0.14,
    0.143,
    0.151,
    0.159,
    0.161,
    0.166,
    0.17,
    0.174,
    0.181,
    0.188,
    0.195,
    0.201,
    0.208,
    0.216,
    0.217,
    0.204,
    0.196,
    0.183,
    0.171,
    0.161,
    0.149,
    0.143,
    0.132,
    0.12,
    0.109,
]
B = 18
H = len(centers) - 1
head = centers[H]


def ring(j):
    return "Head" if j == H else "Segment." + str(j)


def skin(t):
    j = min(H - 1, max(0, int(t)))
    return mix(ring(j), ring(j + 1), max(0, min(t - j, 1)))


def frame(line, t):
    a = smooth(line, t)
    d = (smooth(line, t + 0.001) - smooth(line, t - 0.001)).normalized()
    side = Z.cross(d).normalized()
    up = d.cross(side)
    return a, d, side, up


def face(x, d, z):
    return head + P(x, d, z)


bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = (0, 0, 0.137)
bones["Root"].tail = (0, 0, 0.241)


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


for j, c in enumerate(centers):
    joint(ring(j), c, centers[j + 1] if j < H else c + F * 0.319, "Root")
joint("Jaw", face(0, 0.097, -0.013), face(0, 0.413, 0.014), "Head")
for s in (-1, 1):
    eye_pos = face(s * 0.088, 0.183, 0.068)
    joint("Lid." + str(s), eye_pos, eye_pos + Z * 0.029, "Head")
    joint(
        "Whisker." + str(s),
        face(0.041 * s, 0.372, 0.017),
        face(0.12 * s, 0.425, -0.145),
        "Jaw",
    )
ties = []
for i, j in enumerate((5, 7, 10, 11, 14, 16, 18, 20, 22, 24, 25, 26, 27, 28)):
    c, d, x, z = frame(centers, j)
    n = "Knot." + str(i)
    ties.append((n, j, c, d, x, z))
    joint(n, c, c + x * 0.117, ring(j))
    joint(n + ".Flag", c + z * 0.085, c + z * 0.283, n)
lariat = centers[25]
joint("Lariat", lariat, lariat + Z * 0.164, ring(25))
bpy.ops.object.mode_set(mode="OBJECT")


# Wet back, lighter throat and two interleaved lateral lines of scales.
def body(t, a):
    p, d, x, z = frame(centers, t)
    r = smooth(widths, t)
    wave = 0.016 * sin(13 * t + 3 * a) + 0.009 * sin(11 * a - 21 * t)
    point = p + r * (x * sin(a) + z * cos(a)) * (1 + wave)
    if point.z < 0.018:
        point.z = max(0.0, point.z - 0.007)
    return point, skin(t)


def belly(u, v):
    t = u * H
    a = tau * v
    p, w = body(t, a)
    coord = uv(
        346 + 39 * sin(a) + 29 * sin(t * 0.462), 469 + 23 * cos(t * 1.725) + 24 * cos(a)
    )
    return p, w, coord


grid(204, 47, belly, back, True)
# A lighter stripe runs up each cheek from the anterior belly.
for s in (-1, 1):

    def pale_stripe(u, v):
        t = 1.24 + 27.76 * u
        a = s * (1.683 + 1.479 * v + 0.051 * sin(19 * t))
        p, w = body(t, a)
        p += (p - smooth(centers, t)) * 0.017
        if p.z < 0.001:
            p.z = 0.001
        return (
            p,
            w,
            uv(444 + 24 * sin(37 * u) + 28 * v, 115 + 13 * cos(109 * u) - 14 * v),
        )

    grid(175, 16, pale_stripe, front, s > 0)
    for i in range(67):
        t = 2.21 + 0.387 * i

        def edge(v):
            p, w = body(t + 0.048 * cos(4 * v), s * (0.615 + 1.305 * v))
            return p + (p - smooth(centers, t)) * 0.004

        tube(edge, 0.0022, skin(t), umber if i % 4 else bronze, 9, 4)
    for j in range(3):
        for i in range(54):
            t = 2.046 + 0.487 * i + 0.133 * j
            a = s * (0.508 + 0.294 * j + 0.083 * sin(t * 4))

            def scale(u, v):
                g = t + 0.313 * u + 0.054 * cos(pi * 2 * v)
                angle = a + s * (v - 0.5) * 0.262 * (0.472 + 0.524 * sin(pi * u))
                p, w = body(g, angle)
                p += (p - smooth(centers, g)) * (
                    0.012 + 0.038 * sin(u * pi) * sin(v * pi)
                )
                return (
                    p,
                    w,
                    uv(302 + 19 * cos(i) + 14 * v, 477 + 31 * sin(t * 5) + 15 * u),
                )

            grid(5, 5, scale, back, s > 0)
# Interrupted copper scars in the painted reverse.
for j, a in (
    (5.6, 0.31),
    (9.3, -0.47),
    (13.3, 0.48),
    (16.6, 0.58),
    (18.4, -0.711),
    (22.6, 0.812),
):

    def stitch(t):
        point, _ = body(j + 0.671 * t, a + 0.482 * t)
        return point + (point - smooth(centers, j + 0.671 * t)) * 0.016

    tube(
        stitch,
        lambda t: 0.002 + 0.006 * sin(pi * t),
        lambda t: skin(j + 0.671 * t),
        scar,
        12,
        6,
    )
    for k in range(4):
        t = 0.186 + k * 0.197
        tube(
            lambda u: body(
                j + 0.671 * t + 0.126 * (u - 0.5), a + 0.482 * t - 0.228 * (u - 0.5)
            )[0],
            0.0036,
            skin(j + 0.671 * t),
            tarnish,
            6,
            5,
        )

# Tapered pearl-white snout, joined at the gill and opening into a dark palate.
top = [
    (-0.096, 0.096, -0.014, 0.104),
    (0.0, 0.113, -0.013, 0.124),
    (0.107, 0.116, -0.016, 0.123),
    (0.188, 0.109, -0.006, 0.112),
    (0.247, 0.094, 0.006, 0.091),
    (0.316, 0.083, 0.022, 0.078),
    (0.386, 0.078, 0.036, 0.066),
    (0.429, 0.053, 0.045, 0.041),
    (0.445, 0.004, 0.049, 0.013),
]
lower = [
    (-0.051, 0.086, -0.015, 0.061),
    (0.011, 0.103, -0.013, 0.091),
    (0.105, 0.102, -0.021, 0.083),
    (0.18, 0.094, -0.013, 0.078),
    (0.251, 0.081, -0.002, 0.064),
    (0.319, 0.072, 0.014, 0.054),
    (0.38, 0.066, 0.031, 0.041),
    (0.409, 0.049, 0.038, 0.036),
    (0.432, 0.002, 0.042, 0.014),
]


def jaw_profile(row, t):
    return [smooth(c, t * 8) for c in zip(*row)]


for upper, row, n in ((False, lower, "Jaw"), (True, top, "Head")):
    w = group(n)

    def muzzle(t, v):
        d, r, z, h = jaw_profile(row, t)
        a = tau * v
        u = (1 + cos(a)) * 0.5
        p = face(r * sin(a), d, z + h * (u**1.22 if upper else -((1 - u) ** 1.22)))
        return (
            p,
            w,
            uv(482 + 155 * t + 7 * sin(a), (79 if upper else 103) - 29 * t - 18 * u),
        )

    grid(43, 39, muzzle, front, True)
    for s in (-1, 1):

        def rim(t):
            d, r, z, h = jaw_profile(row, t)
            return face(s * r * 0.853, d, z + (0.013 if upper else -0.011))

        tube(rim, 0.0062, w, bronze if upper else pearl, 43, 6)
        for i in range(14):
            t = 0.274 + 0.049 * i
            d, r, z, h = jaw_profile(row, t)
            p = face(s * r * 0.717, d, z)
            tube(
                lambda v: p
                + P(0.002 * s, -0.003 * v, (0.008 - 0.02 * v) * (1 if upper else -1)),
                lambda v: 0.0039 * (1 - 0.992 * v),
                w,
                pearl,
                5,
                5,
            )
    oval(
        face(0, 0.237, 0.009 if upper else -0.008),
        R * 0.078,
        F * 0.181,
        Z * 0.014,
        mouth,
        w,
        19,
        10,
    )
oval(face(0, 0.231, -0.011), R * 0.037, F * 0.121, Z * 0.009, scar, group("Jaw"))
skull = group("Head")
for s in (-1, 1):
    # Raised gill arch sweeps beneath the eye towards the sense pores.
    oval(
        face(0.075 * s, 0.056, 0.002),
        R * 0.044,
        F * 0.095,
        Z * 0.091,
        front,
        skull,
        19,
        13,
        uv(503, 93),
    )
    for i in range(3):

        def arch(t):
            a = pi * (0.21 + t * 0.644)
            return face(
                s * (0.093 + 0.026 * sin(t * pi)),
                0.102 + i * 0.016 - 0.045 * sin(a) + 0.024 * cos(a),
                0.092 * cos(a),
            )

        tube(
            arch,
            lambda t: 0.002 + 0.003 * sin(pi * t),
            skull,
            slate if i == 0 else tarnish,
            16,
            5,
        )
    out = (R * s + F * 0.529 + Z * 0.144).normalized()
    across = (F - R * s * 0.529).normalized()
    p = face(s * 0.092, 0.19, 0.062)
    oval(p, across * 0.044, out * 0.022, Z * 0.034, umber, skull, 21, 11)
    p += out * 0.016
    oval(p, across * 0.026, out * 0.018, Z * 0.022, bronze, skull, 19, 13)
    oval(p + out * 0.008, across * 0.022, out * 0.017, Z * 0.02, eye, skull, 19, 13)
    oval(
        p + out * 0.024 + Z * 0.007 - F * 0.004,
        X * 0.004,
        Y * 0.004,
        Z * 0.004,
        gleam,
        skull,
        9,
        6,
    )

    def brow(t):
        return (
            p
            + across * (0.112 * (t - 0.5))
            + Z * (0.006 + 0.024 * sin(t * pi))
            - out * 0.003
        )

    tube(
        brow,
        lambda t: 0.008 + 0.004 * sin(t * pi),
        skull,
        front,
        19,
        7,
        patch(560, 53, 7, 9),
    )
    oval(
        p + Z * 0.024 + out * 0.008,
        across * 0.027,
        out * 0.016,
        Z * 0.009,
        slate,
        group("Lid." + str(s)),
        14,
        8,
    )
    for j in range(16):
        t = 0.433 + 0.417 * rng.random()
        d, r, z, h = jaw_profile(top, t)
        a = rng.uniform(0.733, 1.29)
        p = face(s * r * sin(a), d, z + h * ((1 + cos(a)) / 2) ** 1.22)
        oval(
            p,
            R * 0.003,
            F * rng.uniform(0.003, 0.007),
            Z * 0.003,
            bronze if j % 3 else pearl,
            skull,
            7,
            4,
        )
    for j in range(6):
        d, r, z, h = jaw_profile(top, 0.559 + j * 0.056)
        point = face(s * r * 0.892, d, z + 0.028)
        oval(point, X * 0.005, Y * 0.006, Z * 0.006, umber, skull, 9, 6)
    point = face(s * 0.037, 0.404, 0.089)
    oval(point, R * 0.012, F * 0.016, Z * 0.009, pearl, skull, 12, 7)
    oval(point + Z * 0.006, R * 0.008, F * 0.012, Z * 0.006, ink, skull, 10, 7)
    for j in range(4):
        line = [
            face(s * (0.055 + 0.004 * j), 0.408 - 0.037 * j, 0.037 - 0.014 * j),
            face(s * (0.096 + 0.014 * j), 0.467 - 0.044 * j, 0.006 - 0.013 * j),
            face(s * (0.117 + 0.028 * j), 0.487 - 0.066 * j, -0.079 - 0.022 * j),
            face(s * (0.106 + 0.036 * j), 0.395 - 0.111 * j, -0.106 - 0.038 * j),
        ]
        tube(
            lambda t: smooth(line, t * 3),
            lambda t: 0.0048 * (1 - 0.843 * t),
            lambda t: mix("Jaw", "Whisker." + str(s), ease(t * 2)),
            bronze,
            18,
            5,
        )


# Broad wet ribbons turn over themselves at the knot. Secondary veins
# follow the same tangent as the strip and fray into long, narrow ends.
def ribbon(line, width, w, phase, mat, n):
    def leaf(t, v):
        c = smooth(line, t * (len(line) - 1))
        d = (
            smooth(line, min(1, t + 0.001) * (len(line) - 1))
            - smooth(line, max(0, t - 0.001) * (len(line) - 1))
        ).normalized()
        angle = phase + 6 * t + 1.38 * sin(12 * t)
        ref = V((cos(angle), sin(angle), 0.56 * cos(7 * t)))
        x = d.cross(ref).normalized()
        y = d.cross(x)
        a = 2 * v - 1
        r = (
            width
            * (0.597 + 0.383 * sin(9 * t + phase) + 0.177 * sin(28 * t + phase))
            * (1 - 0.958 * t**4)
        )
        p = c + x * a * r + y * (0.012 * sin(t * 29) * a * a + 0.006 * (1 - abs(a)))
        p.z = max(0.014, p.z)
        weight = w(t) if callable(w) else w
        return (
            p,
            weight,
            uv(348 + 16 * v + 8 * sin(9 * t), 164 + 104 * t + 9 * cos(21 * t)),
        )

    grid(n, 5, leaf, mat)
    for v in (0.053, 0.52):
        tube(
            lambda t: leaf(t, v)[0],
            lambda t: 0.001 + 0.0026 * (1 - t),
            lambda t: leaf(t, v)[1],
            sedge if v < 0.4 else moss,
            n,
            4,
        )


# A single loose loop stands proud of the frill. Its two ends stay
# caught under the lower weed as the animal cinches the loop.
loop = [
    lariat + V(x)
    for x in [
        (0.006, 0.012, 0.114),
        (-0.094, 0.073, 0.258),
        (-0.288, 0.147, 0.427),
        (-0.511, 0.132, 0.476),
        (-0.688, 0.081, 0.366),
        (-0.681, 0.017, 0.169),
        (-0.518, 0.022, 0.061),
        (-0.321, 0.013, 0.121),
        (-0.155, 0.017, 0.148),
        (-0.079, -0.048, 0.072),
    ]
]
ribbon(
    loop,
    0.044,
    lambda t: mix(ring(25), "Lariat", ease(t * 4) * ease((1 - t) * 4)),
    0.364,
    front,
    68,
)
for i, (n, j, c, d, x, z) in enumerate(ties):
    active = j >= 22
    for k in range(3 if active else 2):
        phase = rng.uniform(-0.331, 0.33)
        start = -1.091 - 0.716 * k
        line = []
        for m in range(13):
            t = m / 12
            a = start + t * 4.351 + phase
            u = j - 0.662 + t * 1.277 + 0.064 * sin(t * 12)
            p, _ = body(u, a)
            p += (p - smooth(centers, u)) * (0.066 + 0.093 * sin(9 * t + phase))
            line.append(p)
        ribbon(line, 0.029, group(n), phase, front, 28)
    count = 6 if active else 4
    for k in range(count):
        angle = tau * k / count + 0.581 * i
        length = rng.uniform(0.322, 0.628) if active else rng.uniform(0.19, 0.372)
        side = x * cos(angle) + z * sin(angle)
        start = c + side * widths[j] * 0.881
        q = start + side * 0.121 - d * 0.052
        if active:
            end = q - d * length * 0.537 + side * 0.142 - Z * length
            line = [
                start,
                q,
                q - d * 0.132 + side * 0.108,
                q - d * length * 0.492 + side * 0.2 - Z * 0.19,
                end + side * 0.083 + Z * 0.152,
                end,
            ]
        else:
            line = [
                start,
                q,
                q + side * 0.071 - Z * 0.094,
                q + side * 0.109 - Z * length,
            ]
        weight = lambda t: mix(n, n + ".Flag", ease((t - 0.086) * 1.981))
        ribbon(
            line, rng.uniform(0.021, 0.048), weight, angle, front if k % 3 else moss, 23
        )
mesh = bpy.data.meshes.new("Pearl and ribbon")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Eelgrass Strangler · Dunmire", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = True
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Braided loops", "ARMATURE").object = rig

# Preserve measured distances through the lifted bend. Both ends are
# prescribed, so the throat can carry the movement back into the knot.
lengths = [(b - a).length for a, b in zip(centers, centers[1:])]
strike = [
    P(*p)
    for p in [
        (0.58, 0.266, 0.322),
        (0.337, 0.203, 0.407),
        (0.073, 0.206, 0.531),
        (-0.141, 0.311, 0.673),
        (-0.281, 0.512, 0.818),
        (-0.282, 0.803, 0.877),
        (-0.216, 1.028, 0.898),
        (-0.131, 1.211, 0.85),
        (-0.056, 1.401, 0.782),
        (-0.018, 1.581, 0.753),
        (0, 1.72, 0.723),
    ]
]
surrender = [
    P(*p)
    for p in [
        (0.525, 0.287, 0.238),
        (0.317, 0.166, 0.243),
        (0.083, 0.057, 0.309),
        (-0.127, -0.068, 0.338),
        (-0.349, -0.012, 0.371),
        (-0.479, 0.239, 0.433),
        (-0.46, 0.477, 0.47),
        (-0.314, 0.625, 0.491),
        (-0.126, 0.688, 0.495),
        (0.043, 0.732, 0.489),
        (0.201, 0.766, 0.48),
    ]
]


def relax(line):
    tip = line[-1].copy()
    base = line[B].copy()
    for attempt in range(11):
        line[H] = tip
        for i in range(H - 1, B, -1):
            line[i] = line[i + 1] + lengths[i] * (line[i] - line[i + 1]).normalized()
        line[B] = base
        for i in range(B, H):
            link = lengths[i] * (line[i + 1] - line[i]).normalized()
            margin = widths[i + 1] + 0.048 - line[i].z
            if link.z < margin:
                link.z = 0
                link = (
                    link.normalized() * max(0, lengths[i] ** 2 - margin**2) ** 0.5
                    + Z * margin
                )
            line[i + 1] = line[i] + link
    return line


# Estimate ground contact across all of a ribbon's free ends. Lift the
# distal control just enough that the leaves can fold over the ground.
leaves = {}
for n, j, c, d, x, z in ties:
    base = z * 0.085
    cloud = []
    for p, w in zip(verts, weights):
        if len(w) != 2 or w[1][0] != n + ".Flag" or w[1][1] < 0.12:
            continue
        f = w[1][1]
        point = p - c - base
        cloud.append([*((p - c) * (1 - f) + base * f), *(point * f), f])
    leaves[n] = np.asarray(cloud)

counts = (106, 42, 68, 18, 70, 55)


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    glide = float(name == "Move")
    gather = beat("Attack", 0.013, 0.339, 0.393, 0.565)
    shoot = beat("Attack", 0.372, 39 / 68, 0.612, 0.956)
    hurt = beat("Hit", 0, 0.206, 0.251, 0.747)
    recoil = beat("Hit", 0.209, 0.522, 0.542, 0.966)
    rise = beat("Victory", 0.035, 0.456)
    swing = rise * sin(2 * p)
    sag = beat("Yield", 0.037, 0.758)
    drop = beat("Yield", 0.351, 0.956)
    key("Root")
    line = []
    for j, c in enumerate(centers):
        phase = p + 0.438 * j
        loosen = beat(
            "Attack",
            0.254 + 0.009 * j,
            0.412 + 0.009 * j,
            0.448 + 0.009 * j,
            0.742 + 0.009 * j,
        )
        if j <= B:
            radial = V((c.x, c.y, 0)).normalized()
            knot = ease((j - 8) / 8)
            turn = 0.029 * idle * sin(phase) + 0.118 * glide * sin(phase)
            turn += knot * (
                -0.104 * gather
                + 0.084 * loosen
                + 0.054 * hurt
                + 0.079 * rise
                + 0.027 * sag
            )
            line.append(
                c
                + radial * turn
                + P(0.028 * glide * cos(phase), 0.074 * glide * sin(phase + 0.751), 0)
            )
        else:
            v = (j - B) / (H - B)
            wave = sin(v * pi)
            r = (
                0.051 * idle * sin(phase)
                + 0.101 * glide * sin(phase)
                + 0.184 * hurt
                - 0.109 * recoil
                + 0.199 * swing
                - 0.087 * gather
            )
            d = (
                0.045 * idle * cos(phase)
                + 0.075 * glide * cos(phase)
                - 0.271 * gather
                - 0.244 * hurt
                + 0.138 * recoil
                + 0.022 * rise
            )
            z = (
                0.024 * idle * sin(phase)
                + 0.037 * glide * sin(phase)
                - 0.083 * gather
                + 0.071 * hurt
                - 0.072 * recoil
                + 0.314 * rise
            )
            a = (
                c
                + P(r, d, z) * v
                + P(
                    0.023 * idle * sin(phase),
                    0.013 * glide * cos(phase),
                    -0.028 * gather,
                )
                * wave
            )
            a = a.lerp(strike[j - B - 1], shoot)
            a = a.lerp(surrender[j - B - 1], sag)
            line.append(a)
    relax(line)
    turns = []
    for j, c in enumerate(centers):
        start = max(0, j - 1)
        end = min(H, j + 1)
        old = centers[end] - centers[start]
        moved = line[end] - line[start]
        if j <= B:
            old.z = moved.z = 0
        q = old.rotation_difference(moved)
        if j == H:
            q = (
                Q(
                    Z,
                    0.136 * idle * sin(p)
                    + 0.14 * glide * cos(p)
                    + 0.217 * gather
                    - 0.317 * hurt
                    + 0.114 * recoil
                    + 0.144 * swing
                    + 0.531 * drop,
                )
                @ Q(
                    R,
                    -0.038 * idle * sin(p)
                    - 0.069 * glide * cos(p)
                    - 0.181 * gather
                    + 0.087 * shoot
                    - 0.321 * hurt
                    + 0.142 * recoil
                    - 0.299 * rise
                    + 0.119 * drop,
                )
                @ Q(F, 0.102 * glide * sin(p) + 0.301 * hurt + 0.417 * drop)
            )
        turns.append(q)
        key(ring(j), q, line[j] - c)
    key(
        "Lariat",
        Q(
            Z,
            0.13 * idle * sin(p)
            + 0.113 * glide * cos(p)
            + 0.27 * gather
            - 0.51 * shoot
            + 0.34 * hurt
            - 0.21 * rise,
        ),
    )
    loop_bone = rig.pose.bones["Lariat"]
    loop_bone.scale = (
        1 - 0.541 * gather - 0.24 * shoot + 0.086 * rise - 0.16 * drop,
    ) * 3
    loop_bone.keyframe_insert(
        "scale",
        frame=round(
            t
            * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
        ),
    )
    gape = (
        0.031 * idle * (1 - cos(p))
        + 0.081 * glide * (1 - cos(p))
        + 0.557 * beat("Attack", 0.167, 0.396, 0.464, 39 / 68)
        - 0.025 * shoot
        + 0.318 * hurt
        + 0.327 * rise
        + 0.146 * swing
        - 0.01 * drop
    )
    key("Jaw", Q(R, gape))
    blink = (
        beat("Idle", 0.373, 0.397, 0.407, 0.443) + 0.347 * gather + 0.914 * hurt + drop
    )
    for s in (-1, 1):
        twitch = (
            0.112 * idle * sin(p + s)
            + 0.184 * glide * sin(p + s)
            + 0.318 * gather
            - 0.478 * shoot
            + 0.31 * hurt
            + 0.239 * rise
            - 0.16 * sag
        )
        key("Whisker." + str(s), Q(Z, s * twitch) @ Q(R, 0.34 * twitch - 0.316 * drop))
        key(
            "Lid." + str(s),
            Q(F, -0.312 * s * blink),
            P(0.005 * s * blink, 0.003 * blink, -0.022 * blink),
        )
    for i, (n, j, c, d, x, z) in enumerate(ties):
        phase = p - 0.648 * i
        knot = beat(
            "Attack",
            0.026 + 0.009 * i,
            0.197 + 0.009 * i,
            0.323 + 0.009 * i,
            0.484 + 0.009 * i,
        )
        twist = (
            0.022 * idle * sin(phase)
            + 0.072 * glide * sin(phase)
            + 0.199 * knot
            - 0.159 * shoot
            - 0.149 * hurt
            + 0.137 * recoil
            + 0.074 * swing
            - 0.064 * sag
        )
        axis = d if j >= 22 else Z
        tie = Q(axis, twist)
        key(n, tie)
        parent = turns[j] @ tie
        wave = (
            0.105 * idle * sin(phase)
            + 0.181 * glide * sin(phase)
            - 0.341 * knot
            + 0.531 * shoot
            + 0.418 * hurt
            - 0.211 * recoil
            - 0.319 * rise
            + 0.146 * sag
        )
        flutter = Q(Z, wave) @ parent
        a = parent.inverted() @ Z
        b = flutter.inverted() @ Z
        points = leaves[n]
        heights = points[:, :6] @ np.array([*a, *b]) + line[j].z
        lift = max(0, ((0.006 - heights) / points[:, 6]).max())
        key(n + ".Flag", parent.inverted() @ flutter, a * lift)


bake(rig, counts, pose)
