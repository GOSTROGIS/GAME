"""Reedjaw Skulker. Run on the restored Dunmire blend at 24 fps."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, X, Y, Z
from measured import paint
from portrait import material
from stride import plant

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.find_armature().data.bones) == 17
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(7641)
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


F = Q(Z, 0.59) @ (-Y)
R = Q(Z, 0.59) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 674, 1 - y / 674


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Dunmire", folder / "march-concepts/reedjaw_skulker.webp")
back = paint("Rear scute", folder / "march-back-paintings/reedjaw_skulker-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
mud = material("Lacquered clay", (0.063, 0.039, 0.021))
pitch = material("Peat hide", (0.032, 0.019, 0.012))
wear = material("Ochre seam", (0.189, 0.113, 0.051))
bark = material("Walnut scales", (0.086, 0.062, 0.043))
gum = material("Black plum", (0.061, 0.014, 0.009))
ivory = material("Old dentine", (0.498, 0.357, 0.213))
amber = material("Honey", (0.613, 0.282, 0.018))
gleam = material("Glint", (0.941, 0.817, 0.612))
rush = material("Bundled straw", (0.427, 0.231, 0.095))
weed = material("Water weed", (0.098, 0.097, 0.009))
olive = material("Sedge", (0.189, 0.166, 0.046))
iris = material("Old amber", (0.374, 0.133, 0.018))
for m in (ink, amber, iris, gum):
    m.roughness = 0.238


def arc(points, t):
    return smooth(points, t * (len(points) - 1))


def ribs(profile, t):
    return [smooth(row, t * (len(profile) - 1)) for row in zip(*profile)]


root = P(0, -0.217, 0.302)
chest = P(0, 0.012, 0.303)
head = P(0, 0.516, 0.323)
hinge = P(0, 0.702, 0.321)
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.111


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("Chest", chest, head, "Root")
joint("Head", head, hinge, "Chest")
joint("Crown", hinge, P(0, 1.466, 0.38), "Head")
joint("Jaw", hinge, P(0, 1.429, 0.249), "Head")
for s in (-1, 1):
    for hind in (True, False):
        if hind:
            pts = [
                (0.193, -0.423, 0.302),
                (0.511, -0.224, 0.272),
                (0.573, -0.541, 0.114),
                (0.647, -0.427, 0.021),
            ]
            n = "Hind." + str(s)
        else:
            pts = [
                (0.193, 0.34, 0.314),
                (0.519, 0.137, 0.266),
                (0.611, 0.523, 0.121),
                (0.592, 0.669, 0.021),
            ]
            n = "Fore." + str(s)
        a, k, h, toe = [P(s * x, y, z) for x, y, z in pts]
        legs[n] = (a, k, h, toe)
        joint(n, a, k, "Root" if hind else "Chest")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, toe, n + ".Lower")
    joint(
        "Lid." + str(s), P(0.146 * s, 0.844, 0.492), P(0.211 * s, 0.852, 0.495), "Crown"
    )
    joint(
        "Rush." + str(s),
        P(0.176 * s, 0.943, 0.412),
        P(0.138 * s, 1.311, 0.373),
        "Crown",
    )
    for j in range(3):
        d = -0.407 + 0.424 * j
        joint(
            "Weed.%s.%s" % (j, s),
            P(0.222 * s, d, 0.489),
            P(0.316 * s, d, 0.264),
            "Root" if j < 2 else "Chest",
        )
tail = [
    P(*x)
    for x in [
        (0, -0.498, 0.303),
        (-0.026, -0.693, 0.277),
        (-0.087, -0.864, 0.253),
        (-0.123, -1.028, 0.219),
        (-0.128, -1.214, 0.199),
        (-0.072, -1.396, 0.169),
        (0.029, -1.559, 0.142),
        (0.174, -1.681, 0.122),
        (0.338, -1.775, 0.096),
        (0.529, -1.839, 0.081),
        (0.696, -1.863, 0.059),
        (0.858, -1.844, 0.046),
    ]
]
for j in range(len(tail) - 1):
    joint("Tail." + str(j), tail[j], tail[j + 1], "Tail." + str(j - 1) if j else "Root")
bpy.ops.object.mode_set(mode="OBJECT")

# The ribs and caudal plates overlap in the direction of the tail.
profile = [
    (-0.698, 0.195, 0.276, 0.169),
    (-0.517, 0.282, 0.306, 0.213),
    (-0.298, 0.323, 0.309, 0.235),
    (-0.034, 0.327, 0.296, 0.211),
    (0.229, 0.326, 0.312, 0.227),
    (0.413, 0.298, 0.317, 0.221),
    (0.591, 0.225, 0.327, 0.167),
    (0.741, 0.166, 0.334, 0.116),
]


def spine(t, a):
    d, r, z, h = ribs(profile, t)
    p = P(sin(a) * r, d, z + cos(a) * h)
    if d < -0.415:
        return p, mix("Root", "Tail.0", ease((-0.415 - d) / 0.229))
    if d > 0.412:
        return p, mix("Chest", "Head", ease((d - 0.412) / 0.194))
    return p, mix("Root", "Chest", ease((d + 0.117) / 0.33))


def torso(t, v):
    p, w = spine(t, v * tau)
    return p, w, uv(352 + 58 * sin(tau * v), 249 - 113 * t + 31 * cos(tau * v))


grid(61, 42, torso, back, True)


def keel(c, w, d, y, z, r, h, length, offset, tex, m):
    def scute(t, v):
        f = 2 * v - 1
        k = sin(t * pi)
        u = t - 0.5
        point = (
            c
            + d * (length * (u + 0.173 * abs(f) * (1 - t)))
            + y * (r * f * (0.896 + 0.117 * k))
        )
        ridge = max(0, 1 - abs(f) * 3.667) * (1 - t) ** 1.3
        point += z * (
            offset
            + h
            * (
                0.42 * k
                + 0.32 * (1 - abs(f))
                + 0.807 * ridge
                + 0.081 * sin(10 * f + 3 * t)
            )
        )
        return point, w, tex(t, v)

    grid(6, 9, scute, m)

    def rim(t, v):
        p, w, coord = scute(0.006, v)
        return p - z * t * (h + 0.011), w, coord

    grid(2, 9, rim, m, True)
    tube(lambda t: scute(0.012, t)[0], 0.0038, w, wear, 10, 4)
    tube(lambda t: scute(t, 0.509)[0], 0.0028, w, bark, 7, 4)


for i in range(9):
    t = (i + 0.64) / 9
    for j in range(-3, 4):
        a = 0.412 * j
        c, w = spine(t, a)
        normal = Z * cos(a) + R * sin(a)
        tangent = R * cos(a) - Z * sin(a)
        keel(
            c,
            w,
            F,
            tangent,
            normal,
            0.062 if abs(j) < 3 else 0.047,
            0.039 if abs(j) < 2 else 0.024,
            0.201,
            0.002,
            lambda u, v: uv(347 + 21 * j + 16 * (v - 0.5), 216 - 10 * i + 27 * u),
            back,
        )
    tube(
        lambda v: spine(t - 0.04, (v - 0.5) * 3.876)[0],
        0.006,
        lambda v: spine(t - 0.04, (v - 0.5) * 3.876)[1],
        wear,
        28,
        4,
    )
    for s in (-1, 1):
        for j in range(4):
            p, w = spine(t + 0.034 * cos(9 * j), s * (1.479 + 0.259 * j))
            oval(p, X * 0.032, Y * 0.032, Z * 0.028, back, w, 8, 5, uv(307, 194))

widths = [
    0.244,
    0.204,
    0.168,
    0.149,
    0.127,
    0.107,
    0.089,
    0.072,
    0.051,
    0.036,
    0.021,
    0.001,
]


def tail_shape(t, v):
    c = smooth(tail, t * 11)
    d = (smooth(tail, t * 11 - 0.001) - smooth(tail, t * 11 + 0.001)).normalized()
    across = Z.cross(d).normalized()
    up = d.cross(across)
    r = smooth(widths, t * 11)
    a = v * tau
    j = min(9, int(t * 11))
    w = mix("Tail." + str(j), "Tail." + str(j + 1), ease((t * 11 - j - 0.667) * 1.49))
    p = c + r * (across * sin(a) + up * 0.818 * cos(a)) * (
        1 + 0.032 * sin(11 * a + 7 * t)
    )
    return p, w, uv(371 + 42 * sin(a) + 137 * t, 369 + 181 * t + 17 * cos(a))


grid(88, 31, tail_shape, back)
for j in range(18):
    t = 0.029 + j * 0.052
    c, w, _ = tail_shape(t, 0)
    r = smooth(widths, t * 11)
    d = (smooth(tail, t * 11 - 0.001) - smooth(tail, t * 11 + 0.001)).normalized()
    for s in (-1, 1):
        p, w, _ = tail_shape(t, 0.067 * s)
        across = Z.cross(d).normalized()
        z = (Z + across * s * 0.36).normalized()
        keel(
            p,
            w,
            d,
            across,
            z,
            0.448 * r,
            0.291 * r,
            0.141,
            0.002,
            lambda u, v: uv(397 + 102 * t + 11 * s + 9 * v, 385 + 129 * t + 17 * u),
            back,
        )
    tube(
        lambda v: tail_shape(t, v)[0],
        0.002 + r * 0.031,
        w,
        wear if j % 3 == 0 else bark,
        23,
        4,
    )
    for s in (-1, 1):
        p = tail_shape(t, 0.197 * s)[0]
        oval(p, R * r * 0.091, F * 0.041, Z * 0.023, bark, w, 8, 5)

# Deep upper palate and separately articulated lower jaw. The shape is
# broader at the tooth batteries and rises again at the wet nostrils.
top = [
    (0.516, 0.189, 0.331, 0.111),
    (0.679, 0.221, 0.334, 0.138),
    (0.82, 0.207, 0.342, 0.151),
    (0.949, 0.18, 0.342, 0.118),
    (1.061, 0.161, 0.327, 0.091),
    (1.193, 0.136, 0.326, 0.076),
    (1.308, 0.142, 0.332, 0.089),
    (1.409, 0.124, 0.343, 0.076),
    (1.463, 0.088, 0.342, 0.067),
    (1.492, 0.003, 0.354, 0.011),
]
bottom = [
    (0.529, 0.171, 0.325, 0.079),
    (0.661, 0.199, 0.314, 0.117),
    (0.792, 0.184, 0.312, 0.135),
    (0.931, 0.147, 0.299, 0.122),
    (1.063, 0.121, 0.284, 0.091),
    (1.187, 0.107, 0.269, 0.067),
    (1.316, 0.119, 0.263, 0.063),
    (1.394, 0.1, 0.255, 0.053),
    (1.439, 0.069, 0.257, 0.044),
    (1.46, 0.002, 0.249, 0.009),
]
for upper, shape, n in [(False, bottom, "Jaw"), (True, top, "Crown")]:
    w = group(n)

    def muzzle(t, v):
        a = tau * v
        d, r, z, h = ribs(shape, t)
        k = sin(a)
        above = (1 + cos(a)) * 0.5
        up = above**1.26 if upper else -((1 - above) ** 1.26)
        p = P(r * k, d, z + h * up + 0.003 * sin(61 * t + 6 * a))
        return (
            p,
            w,
            uv(
                369 + 246 * t + 15 * k,
                (298 if upper else 366) + 52 * t - 32 * up + 8 * sin(17 * t),
            ),
        )

    grid(52, 41, muzzle, front, True)
    for s in (-1, 1):

        def edge(t):
            d, r, z, h = ribs(shape, t)
            return P(s * r * 0.707, d, z + (0.011 if upper else -0.011))

        tube(edge, lambda t: 0.004 + 0.012 * sin(t * pi), w, gum, 37, 7)
        for i in range(15):
            t = 0.213 + i * 0.046 + (0.022 if upper else 0.0)
            d, r, z, h = ribs(shape, t)
            length = (0.042 + 0.023 * (i % 4 == 2) + 0.012 * sin(4 * i)) * (
                1 if upper else 0.708
            )
            loc = P(
                s * r * (0.84 if upper else 0.67), d, z + (0.026 if upper else -0.024)
            )
            point = loc + P(-s * 0.006, -0.011, -length if upper else length)
            tube(
                lambda u: loc.lerp(point, u) + F * 0.008 * sin(pi * u),
                lambda u: 0.011 * (1 - 0.969 * u),
                w,
                ivory,
                8,
                6,
            )
            oval(loc, R * 0.015, F * 0.019, Z * 0.013, wear, w, 8, 5)
        for i in range(10):
            t = 0.23 + 0.068 * i
            p = muzzle(t, 0.228 * s)[0]
            oval(p, R * 0.016, F * 0.033, Z * 0.019, front, w, 9, 5, uv(501, 331))
    oval(
        P(0, 1.064, 0.327 if upper else 0.282),
        R * 0.107,
        F * 0.399,
        Z * 0.024,
        gum,
        w,
        24,
        11,
    )
oval(P(0, 1.014, 0.296), R * 0.091, F * 0.282, Z * 0.029, mud, group("Jaw"), 17, 9)
for s in (-1, 1):
    w = group("Crown")
    # Raised cheek and squared tooth batteries under the eye.
    oval(
        P(s * 0.151, 0.732, 0.342),
        R * 0.091,
        F * 0.142,
        Z * 0.091,
        front,
        w,
        21,
        13,
        uv(448, 354),
    )
    for j in range(3):
        d = 0.671 + 0.051 * j
        p = P(s * 0.222, d, 0.363 + 0.011 * j)
        oval(p, R * 0.034, F * 0.037, Z * 0.042, back, w, 10, 8, uv(345, 236))
    for i, (shape, name) in enumerate(((top, "Crown"), (bottom, "Jaw"))):

        def lip(t):
            d, r, z, h = ribs(shape, 0.19 + 0.739 * t)
            return P(s * r * 0.919, d, z + (0.029 if i == 0 else -0.027))

        tube(
            lip,
            lambda t: 0.017 + 0.006 * sin(23 * t),
            group(name),
            front,
            38,
            8,
            patch(527, 344 + 49 * i, 10, 11),
        )
        for k in range(16):
            u = 0.066 + 0.058 * k
            p = lip(u)
            tube(
                lambda t: p
                + P(
                    0.013 * s * sin(pi * t),
                    0.006 * t,
                    (0.036 if i == 0 else -0.032) * t,
                ),
                0.0029,
                group(name),
                pitch,
                6,
                4,
            )
    # High orbital shelves. The blink follows the curve of each cornea.
    p = P(0.168 * s, 0.844, 0.455)
    out = (R * s + F * 0.438).normalized()
    across = (F - R * s * 0.438).normalized()
    oval(p, R * 0.062, F * 0.077, Z * 0.051, pitch, w, 18, 13)
    q = p + out * 0.041
    oval(q, across * 0.046, out * 0.023, Z * 0.036, iris, w, 18, 13)
    oval(q + out * 0.015, across * 0.033, out * 0.014, Z * 0.029, amber, w, 19, 15)
    oval(q + out * 0.027, across * 0.007, out * 0.004, Z * 0.027, ink, w, 13, 11)
    oval(
        q + out * 0.029 + Z * 0.009 + F * 0.009,
        X * 0.005,
        Y * 0.005,
        Z * 0.005,
        gleam,
        w,
        9,
        7,
    )

    def brow(t):
        return (
            q
            + across * (0.148 * (t - 0.5))
            + Z * (0.014 + 0.036 * sin(pi * t))
            + out * 0.017
        )

    tube(
        brow,
        lambda t: 0.021 + 0.006 * sin(3 * pi * t),
        w,
        front,
        19,
        9,
        patch(477, 279, 9, 17),
    )
    tube(lambda t: brow(t) - Z * 0.016, 0.005, w, mud, 21, 5)
    oval(
        q + Z * 0.033 + out * 0.013,
        across * 0.044,
        out * 0.018,
        Z * 0.013,
        bark,
        group("Lid." + str(s)),
        16,
        9,
    )
    p = P(0.069 * s, 1.379, 0.406)
    oval(p, R * 0.029, F * 0.041, Z * 0.021, bark, w, 11, 8)
    oval(p + Z * 0.012, R * 0.018, F * 0.028, Z * 0.016, ink, w, 10, 8)
    for i in range(6):
        t = 0.269 + 0.085 * i

        def wrinkle(v):
            d, r, z, h = ribs(top, t + 0.011 * cos(v * 8))
            a = tau * (0.037 + 0.114 * v)
            return P(s * r * sin(a), d, z + h * ((1 + cos(a)) * 0.5) ** 1.26)

        tube(wrinkle, 0.004, w, mud, 12, 4)
    # Knotted rushes pull apart from the lip before the bite.
    for j in range(11):
        t = 0.212 + j * 0.06
        d, r, z, h = ribs(top, t)
        loc = P(s * r * 0.953, d, z + h * 0.631)
        tip = P(
            s * (r + 0.014),
            d - 0.081 + 0.024 * sin(6 * j),
            z - 0.11 - 0.071 * cos(14 * j),
        )
        if j < 4:
            tip = P(s * 0.212, 0.606 + j * 0.032, 0.346 + 0.074 * cos(j * 4))
        line = [loc, P(s * (r + 0.013), d - 0.021, z + 0.021), tip]
        hold = lambda t: mix("Crown", "Rush." + str(s), ease((t - 0.042) * 1.192))
        tube(
            lambda t: arc(line, t),
            lambda t: 0.008 * (1 - 0.861 * t),
            hold,
            rush if j % 3 else wear,
            14,
            4,
        )
    for j in range(5):
        d = 0.687 + 0.105 * j
        line = [
            P(s * (0.187 - 0.016 * j), d, 0.402 - 0.013 * j),
            P(s * 0.086, d + 0.079, 0.481 - 0.024 * j),
            P(s * 0.013, d + 0.171, 0.498 - 0.023 * j),
        ]
        tube(
            lambda t: arc(line, t),
            lambda t: 0.0081 * (1 - 0.782 * t),
            hold,
            rush,
            11,
            5,
        )


# Splayed heavy feet. The tips remain rigid relative to the ankle even
# while the humerus and tibia sweep back along the waterline.
def shank(p, q, w, r, fore):
    d = (q - p).normalized()
    x = d.cross(Z).normalized()
    y = d.cross(x)

    def cover(t, v):
        a = tau * v
        width = r * (0.793 + 0.267 * sin(t * pi) - 0.129 * t + 0.026 * cos(11 * a))
        point = p.lerp(q, t) + width * (x * cos(a) + y * sin(a))
        return (
            point,
            w,
            (
                uv(218 + 19 * cos(a), 321 + 71 * t)
                if fore
                else uv(204 + 21 * cos(a), 291 + 142 * t)
            ),
        )

    grid(24, 17, cover, front if fore else back)
    for j in range(6):
        t = 0.097 + 0.148 * j
        tube(
            lambda v: cover(t + 0.023 * sin(tau * 3 * v), v)[0], 0.0047, w, pitch, 19, 5
        )
        for k in range(5):
            loc = cover(t + 0.054, 0.185 * k)[0]
            oval(loc, X * 0.023, Y * 0.023, Z * 0.019, back, w, 8, 4, uv(247, 371))


for n, (a, k, h, toe) in legs.items():
    fore = n.startswith("Fore")
    s = 1 if a.dot(R) > 0 else -1
    for j, (p, q, bone, r) in enumerate(
        (
            (a, k, n, 0.114 if fore else 0.146),
            (k, h, n + ".Lower", 0.086 if fore else 0.104),
        )
    ):
        w = group(bone)
        oval(p, X * r, Y * r, Z * r, front, w, 14, 9, uv(192, 335))
        shank(p, q, w, r, fore)
    w = group(n + ".Foot")
    oval(h + F * 0.019, R * 0.079, F * 0.098, Z * 0.071, back, w, 14, 9, uv(226, 460))
    for i in range(5 if fore else 4):
        f = i - (2 if fore else 1.5)
        target = toe + R * f * 0.073 - F * 0.029 * f * f
        target.z = 0.005
        base = h + F * 0.029 + R * f * 0.024
        line = [
            base,
            base.lerp(target, 0.401) + Z * 0.006,
            base.lerp(target, 0.772) + Z * 0.028,
            target,
        ]
        tube(
            lambda t: arc(line, t * 0.822),
            lambda t: 0.031 * (1 - 0.543 * t),
            w,
            back,
            11,
            8,
            patch(222, 465, 8, 36),
        )
        for j in range(2):
            p = arc(line, 0.251 + 0.341 * j)
            oval(p, X * 0.026, Y * 0.026, Z * 0.025, front, w, 8, 5, uv(216, 506))
        tube(
            lambda t: arc(line, 0.702 + 0.298 * t),
            lambda t: 0.019 * (1 - 0.94 * t),
            w,
            wear,
            7,
            7,
        )
        oval(target, X * 0.005, Y * 0.005, Z * 0.005, mud, w, 7, 4)

# Wide twisting strips of duckweed, notched on opposite sides. Long
# fronds are attached to their own pivots to follow the gathering rush.
for s in (-1, 1):
    for j in range(3):
        d = -0.407 + 0.424 * j
        for m in range(7):
            y = d + 0.057 * (m - 3)
            z = rng.uniform(0.159, 0.269)
            points = [
                P(s * 0.106, y - 0.083, 0.53),
                P(s * 0.252, y, 0.451),
                P(s * (0.349 + 0.024 * sin(m)), y - 0.064, 0.311),
                P(s * (0.414 + 0.036 * cos(4 * m)), y - 0.093, z),
            ]
            if j == 2:
                points[-1] += F * 0.232
            w = group("Weed.%s.%s" % (j, s))

            def leaf(t, v):
                width = (0.026 + 0.011 * cos(m + 7 * t)) * (1 - 0.793 * t)
                width *= 1 - 0.67 * max(0, cos(46 * t + 13 * v)) ** 3
                twist = 11 * t + m
                p = arc(points, t) + (R * cos(twist) + F * sin(twist)) * width * (
                    2 * v - 1
                )
                p += P(
                    0.014 * sin(t * 23 + m),
                    0.012 * sin(t * 15 - m),
                    0.006 * cos(t * 24 + m),
                )
                return p, w, uv(265 + 12 * v, 253 + 162 * t)

            grid(21, 4, leaf, front)
            tube(
                lambda t: leaf(t, 0.452)[0],
                lambda t: 0.008 * (1 - 0.711 * t),
                w,
                weed if m % 2 else olive,
                19,
                4,
            )
            for u in (0.28, 0.474, 0.653):
                p = leaf(u, 0.471)[0]
                q = p + P(0.016 * s, -0.023, -0.067)
                tube(
                    lambda t: p.lerp(q, t),
                    lambda t: 0.012 * (1 - 0.945 * t),
                    w,
                    weed,
                    5,
                    5,
                )
# Trailing sedges snag on the dorsal ridges. Share the wet rush pivots
# so they peel back on the lunge and collapse on the same side in Yield.
silt = material("Soaked sedge", (0.051, 0.052, 0.009))
edge = material("Flax fibre", (0.271, 0.194, 0.056))
stream = random.Random(118)
for s in (-1, 1):
    for j in range(3):
        anchor = -0.407 + 0.424 * j
        w = group(f"Weed.{j}.{s}")
        for i in range(9):
            phase = stream.uniform(-pi, pi)
            d = anchor + 0.026 * (i - 4) + 0.043 * sin(phase)
            span = stream.uniform(0.424, 0.497)
            drag = stream.uniform(0.144, 0.312)
            bottom = stream.uniform(0.157, 0.255)
            if j == 1:
                bottom -= 0.033
            path = [
                P(-s * 0.041, d + 0.096, 0.502),
                P(s * 0.112, d + 0.065, 0.563 + 0.043 * cos(phase)),
                P(s * 0.26, d, 0.52),
                P(s * (span - 0.053), d - 0.056, 0.42),
                P(s * span, d - 0.39 * drag, 0.348),
                P(s * (span + 0.079), d - 0.69 * drag, bottom + 0.064),
                P(s * (span + 0.042), d - drag, bottom),
            ]

            def strand(t):
                return arc(path, t) + P(
                    0.017 * sin(15 * t + phase),
                    0.021 * cos(21 * t - phase),
                    0.011 * cos(23 * t + phase),
                )

            tube(
                strand,
                lambda t: 0.009 * (1 - 0.87 * t),
                w,
                (silt, weed, olive)[i % 3],
                27,
                5,
            )
            for leaf_index in range(5):
                start = 0.13 + 0.143 * leaf_index + stream.uniform(-0.04, 0.04)
                sign = (-1) ** leaf_index

                def flag(t, v):
                    u = start + 0.219 * t
                    rib = strand(u)
                    drift = t * t * P(s * 0.024, sign * 0.043, -0.032)
                    side = F * sign * cos(phase + t * 2) + R * sin(phase + t * 2)
                    breadth = 0.021 * sin(pi * (0.037 + 0.953 * t)) ** 0.68
                    p = (
                        rib
                        + drift
                        + side * (2 * v - 1) * breadth
                        + Z * 0.006 * sin(pi * v)
                    )
                    return p, w, uv(248 + v * 14, 245 + 137 * u)

                grid(
                    8,
                    3,
                    flag,
                    [weed, silt, olive, front][(i + leaf_index) % 4],
                    sign < 0,
                )
                if (i + leaf_index) % 3 == 0:
                    tube(
                        lambda t: flag(t, 0.5)[0],
                        lambda t: 0.0034 * (1 - 0.93 * t),
                        w,
                        edge,
                        9,
                        4,
                    )
mesh = bpy.data.meshes.new("Armoured hide")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Reedjaw Skulker · Dunmire", mesh)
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
actor.modifiers.new("Split rushes", "ARMATURE").object = rig

counts = (104, 34, 62, 18, 68, 49)


def pose(name, t, p, key, beat):
    # Crouch and part the reed knot before lifting the upper jaw. The
    # lower jaw meets it just as the forefeet land. A ripple reverses
    # through the tail as the head comes back to the waterline.
    idle = float(name == "Idle")
    move = float(name == "Move")
    breath = idle * sin(p)
    crawl = move * sin(p)
    warn = beat("Attack", 0.031, 0.241, 0.43, 0.577)
    openwide = beat("Attack", 0.174, 0.426, 0.479, 36 / 62)
    reach = beat("Attack", 0.459, 36 / 62, 0.644, 0.965)
    close = beat("Attack", 0.504, 36 / 62, 0.739, 0.986)
    pain = beat("Hit", 0, 0.211, 0.244, 0.786)
    settle = beat("Hit", 0.233, 0.531, 0.538, 1)
    roar = beat("Victory", 0.08, 0.406)
    chuff = roar * (0.5 - 0.5 * cos(3 * p))
    buckle = beat("Yield", 0.0, 0.493)
    rest = beat("Yield", 0.336, 0.882)
    pivot = Q(
        Z,
        0.047 * crawl
        - 0.057 * warn
        + 0.067 * reach
        + 0.114 * pain
        - 0.044 * settle
        - 0.119 * buckle,
    )
    shift = P(
        0.024 * crawl - 0.017 * warn + 0.024 * pain - 0.021 * rest,
        -0.082 * warn + 0.184 * reach - 0.064 * pain - 0.029 * roar,
        0.004 * breath
        + 0.016 * move * sin(2 * p)
        - 0.027 * warn
        + 0.024 * openwide
        - 0.021 * reach
        + 0.019 * pain
        + 0.038 * roar
        - 0.039 * buckle,
    )
    key("Root", pivot, shift)
    ribs = Q(
        Z,
        -0.082 * crawl
        + 0.067 * warn
        - 0.091 * reach
        - 0.174 * pain
        + 0.109 * settle
        + 0.112 * chuff
        + 0.242 * rest,
    ) @ Q(
        R,
        -0.017 * breath
        - 0.046 * crawl
        - 0.136 * openwide
        + 0.047 * reach
        - 0.093 * pain
        - 0.214 * roar
        + 0.061 * rest,
    )
    key("Chest", ribs)
    key(
        "Head",
        Q(
            Z,
            0.023 * breath
            - 0.043 * crawl
            + 0.074 * warn
            - 0.026 * reach
            - 0.184 * pain
            + 0.095 * settle
            - 0.126 * chuff
            + 0.187 * rest,
        )
        @ Q(
            R,
            0.013 * breath
            + 0.047 * crawl
            - 0.057 * openwide
            + 0.018 * reach
            - 0.172 * pain
            + 0.067 * settle
            - 0.132 * roar
            + 0.023 * rest,
        )
        @ Q(F, 0.151 * pain + 0.079 * rest),
    )
    key(
        "Crown",
        Q(
            R,
            -0.008 * breath
            - 0.017 * move
            - 0.589 * openwide
            + 0.028 * close
            - 0.237 * pain
            - 0.391 * roar
            - 0.227 * chuff
            + 0.009 * rest,
        ),
    )
    key(
        "Jaw",
        Q(
            R,
            0.011 * breath
            + 0.027 * move
            + 0.211 * openwide
            - 0.054 * close
            + 0.137 * pain
            + 0.295 * roar
            - 0.108 * chuff
            - 0.039 * rest,
        ),
    )
    blink = (
        beat("Idle", 0.213, 0.241, 0.253, 0.291)
        + beat("Idle", 0.732, 0.761, 0.78, 0.807)
        + 0.269 * warn
        + pain
        + rest
    )
    for s in (-1, 1):
        key(
            "Lid." + str(s),
            Q(F, -0.419 * s * blink),
            P(s * 0.009 * blink, 0.009 * blink, -0.007 * blink),
        )
        key(
            "Rush." + str(s),
            Q(
                Z,
                s
                * (
                    0.026 * breath
                    + 0.041 * crawl
                    + 0.237 * warn
                    + 0.052 * pain
                    + 0.173 * roar
                ),
            )
            @ Q(
                R,
                -0.454 * warn
                + 0.037 * reach
                - 0.073 * pain
                - 0.217 * roar
                - 0.057 * rest,
            ),
        )
        for j in range(3):
            wave = move * sin(p + 0.876 * j)
            key(
                "Weed.%d.%d" % (j, s),
                Q(
                    R,
                    0.081 * wave
                    + 0.018 * breath
                    - 0.117 * warn
                    + 0.268 * reach
                    - 0.214 * pain
                    + 0.119 * roar
                    + 0.176 * rest,
                )
                @ Q(F, -s * (0.036 * wave + 0.11 * reach + 0.071 * buckle)),
            )
    for n, (a, k, h, tip) in legs.items():
        s = 1 if a.dot(R) > 0 else -1
        fore = n.startswith("Fore")
        direction = s if fore else -s
        lift = move * max(0, direction * sin(p)) ** 2
        foot = P(s * 0.034 * lift, -0.093 * direction * move * cos(p), 0.089 * lift)
        if fore:
            delay = 0.061 * (s < 0)
            plant_step = beat(
                "Attack", 0.321 + delay, 0.499 + delay, 0.715 + delay, 0.925 + delay
            )
            swing = beat(
                "Attack", 0.218 + delay, 0.366 + delay, 0.437 + delay, 0.52 + delay
            )
            back = beat(
                "Attack", 0.654 + delay, 0.797 + delay, 0.801 + delay, 0.928 + delay
            )
            foot += P(
                s * 0.024 * (swing + back),
                0.153 * plant_step,
                0.106 * swing + 0.062 * back,
            )
        if name == "Yield":
            f = beat("Yield", 0.144 + 0.362 * fore, 0.486 + 0.362 * fore)
            foot += P(s * 0.053 * f, -0.033 * f, 0.031 * sin(pi * f))
        base = pivot @ ribs if fore else pivot
        origin = root + shift + pivot @ (chest - root) if fore else root + shift
        center = chest if fore else root

        def solve(part, q):
            key(part, q @ base.inverted() if part.endswith(".Foot") else q)

        plant(legs, solve, n, base.inverted() @ (h + foot - origin) + center - h)
    for j in range(len(tail) - 1):
        lag = 0.016 * j
        whip = beat("Attack", 0.194 + lag, 0.467 + lag, 0.488 + lag, 0.733 + lag)
        reply = beat("Attack", 0.456 + lag, 0.631 + lag, 0.642 + lag, 0.835 + lag)
        ripple = beat("Hit", lag, 0.236 + lag, 0.266 + lag, 0.738 + lag)
        roll = 0.006 * idle * sin(p - 0.52 * j) + 0.065 * move * sin(p - 0.476 * j)
        roll += (
            0.071 * whip
            - 0.139 * reply
            + 0.097 * ripple
            - 0.059 * settle
            + 0.067 * roar * sin(p - 0.692 * j)
            + 0.038 * rest
        )
        swivel = Q(Z, roll)
        if j == 0:
            key("Tail.0", swivel, -Z * shift.z)
        else:
            key("Tail." + str(j), swivel)


bake(rig, counts, pose)
