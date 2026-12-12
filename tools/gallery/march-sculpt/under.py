"""Cella Under, last witness. Restore the Afterward stage alongside Alma.

The arch, knuckled limbs and drawn face are tracked in the painting's
650-wide coordinate system. Depth is in the same units, positive away.
"""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, fit_face
from portrait import material, finish, portrait
from stride import plant

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Cella Under"].find_armature()
assert len(rig.data.bones) == 11
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(33195)
tau = 2 * pi
front = paint("Last witness", folder / "march-concepts/cella_under.webp")
back = paint(
    "Crossed scapular cloth", folder / "march-back-paintings/cella_under-rear.webp"
)
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.79
wine = material("Madder", (0.082, 0.021, 0.022))
shadow = material("Torn fibres", (0.039, 0.018, 0.013))
sinew = material("Tendon", (0.183, 0.094, 0.062))
hair = [
    material("Grey curl " + str(i), col)
    for i, col in enumerate(
        [
            (0.022, 0.011, 0.008),
            (0.038, 0.026, 0.021),
            (0.064, 0.043, 0.033),
            (0.105, 0.077, 0.055),
            (0.164, 0.126, 0.089),
        ]
    )
]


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
        d = (curve(u + 0.0001) - curve(u - 0.0001)).normalized()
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


unit = 0.003


def P(x, y, z):
    return V(((x - 325) * unit, y * unit, (485 - z) * unit))


def path(points):
    pts = [P(*p) for p in points]
    return lambda u: smooth(pts, u * (len(pts) - 1))


def uv(p, rear=False):
    return (
        (325 - p.x / unit if rear else 325 + p.x / unit) / 650,
        1 - (485 - p.z / unit) / 650,
    )


root = P(325, 0, 161)
head = P(345, -91, 224)
body = group("Body")
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Body":
        bones.remove(b)
bones["Body"].head = root
bones["Body"].tail = root + Z * 0.116


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("Inverted nape", P(329, -6, 165), head, "Body")
joint("Head", head + Z * 0.083, head - Z * 0.076, "Inverted nape")
for side in (-1, 1):
    for rear in (False, True):
        l = side == -1
        if rear:
            a, k, h = (
                P(325 + side * 153, 46, 164),
                P(325 + side * (236 if l else 226), 92, 267),
                P(325 + side * 201, 138, 437),
            )
        else:
            a, k, h = (
                P(325 + side * 146, -39, 169),
                P(325 + side * (232 if l else 224), -76, 252 if l else 247),
                P(146 if l else 508, -119 if l else -92, 447),
            )
        n = ("Rear pillar " if rear else "Bearing arm ") + str(side)
        d = Q(Z, side * (0.734 if rear else 0.354)) @ (Y if rear else -Y)
        if rear:
            d.x *= -1
        legs[n] = (a, k, h, h + d * 0.222 - Z * 0.094)
        joint(n, a, k, "Body")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, h + d * 0.182 - Z * 0.06, n + ".Lower")
        joint(
            n + ".Digits",
            h + d * 0.09 - Z * 0.051,
            h + d * 0.224 - Z * 0.091,
            n + ".Foot",
        )
        joint(n + ".Drape", k, k - Z * 0.346, n + ".Lower")
bpy.ops.object.mode_set(mode="OBJECT")

# Central trunk. The peaks above the shoulder blades are rounded, the
# spinal furrow dips between them and the paired sockets hang well below.
outline = [
    (123, 216, 247, 54),
    (146, 181, 251, 81),
    (186, 139, 219, 103),
    (213, 108, 196, 109),
    (230, 82, 194, 101),
    (249, 86, 189, 93),
    (270, 105, 193, 91),
    (305, 117, 216, 99),
    (325, 113, 236, 115),
    (343, 121, 219, 103),
    (378, 104, 196, 87),
    (397, 91, 185, 89),
    (413, 86, 189, 94),
    (431, 104, 195, 103),
    (469, 143, 208, 95),
    (501, 179, 224, 79),
    (525, 209, 248, 54),
]


def trunk(t, a, extra=0):
    x, top, bottom, deep = [smooth(row, 16 * t) for row in zip(*outline)]
    diagonal = (
        4 * sin(a * 7 + t * 31) + 2 * sin(16 * a + 13 * t) + 1.8 * sin(9 * a - 71 * t)
    )
    z = (top + bottom) * 0.5 - (0.5 * (bottom - top) + extra + diagonal) * sin(a)
    y = -(deep + extra + diagonal) * cos(a)
    return P(x, y, z)


def stone(p, rear=False):
    x = 325 + p.x / unit
    z = 485 - p.z / unit
    if rear:
        edge = 129 + 0.0022 * (x - 325) ** 2
        return ((650 - x) / 650, 1 - min(max(edge - 19, z), edge + 37) / 650)
    edge = 137 + 0.0022 * (x - 325) ** 2
    return (x / 650, 1 - min(max(edge - 11, z), edge + 46) / 650)


for rear in (False, True):

    def surface(u, v):
        a = (v - 0.5) * pi + rear * pi
        p = trunk(u, a)
        return p, body, stone(p, rear)

    grid(108, 39, surface, back if rear else front)
# The bridging processes and ridges alternate in size. Rear costal
# attachments taper into the hollow beneath each blade.
for j in range(8):
    a = 1.222 + 0.311 * j
    p = trunk(0.5, a)
    normal = V((0, -cos(a), sin(a)))
    oval(
        p + normal * 0.005,
        X * (0.023 + 0.006 * sin(j)),
        Y * 0.032,
        Z * 0.031,
        back,
        body,
        12,
        8,
        (0.496, 0.78 - 0.013 * j),
    )
    for side in (-1, 1):

        def rib(t):
            return trunk(
                0.5 + side * (0.013 + 0.181 * t),
                a - 0.431 * t + 0.097 * sin(6 * t + j),
                1,
            )

        tube(
            rib,
            lambda t: 0.003 + 0.010 * sin(t * pi) ** 0.84,
            body,
            back,
            31,
            8,
            lambda t, v: (
                (327 - side * (10 + t * 57)) / 650,
                1 - (102 + 12 * j + 3 * sin(v * tau)) / 650,
            ),
        )
for side in (-1, 1):
    for j in range(7):

        def ridge(t):
            return trunk(
                0.5 + side * (0.029 + 0.393 * t),
                -0.101 + 0.233 * j - 0.268 * sin(pi * t) + 0.068 * cos(t * 11 + j),
                2.1,
            )

        tube(
            ridge,
            lambda t: 0.002 + 0.0075 * sin(t * pi) ** 0.67,
            body,
            front,
            37,
            8,
            lambda t, v: stone(ridge(t) + Z * 0.017 * cos(tau * v)),
        )

    # A scraped fold of thin shoulder skin crossing the hollow.
    def blade(u, v):
        x = 325 + side * (9 + 118 * u + 52 * v * u)
        y = -84 - 18 * sin(pi * u) - 9 * sin(5 * v)
        z = 136 + 31 * v + 22 * sin(pi * u) + 21 * u * v - 34 * u * (1 - v)
        p = P(x, y, z)
        return p, body, stone(p)

    grid(26, 19, blade, front, side == -1)
    tube(lambda t: blade(t, 0.951)[0], 0.006, body, sinew, 28, 6)

# Fore and rear limbs are one continuous skin surface. The back painting
# supplies the patellae, outer tendons and heel-side colours.
for n, (a, k, h, t) in legs.items():
    side = 1 if a.x > 0 else -1
    rear = n.startswith("Rear")
    centers = [
        a - X * side * 0.181,
        a,
        a.lerp(k, 0.62),
        k,
        k.lerp(h, 0.28),
        k.lerp(h, 0.72),
        h,
        h.lerp(t, 0.288),
    ]
    radii = [0.032, 0.143, 0.119, 0.111, 0.092, 0.065, 0.059, 0.052]

    def bind(u):
        if u < 2:
            return mix("Body", n, ease(u * 0.912))
        if u < 5:
            return mix(n, n + ".Lower", ease((u - 2.38) / 1.26))
        return mix(n + ".Lower", n + ".Foot", ease((u - 5.36) / 1.14))

    def limb(u, angle, ext=0):
        center = smooth(centers, u)
        d = (smooth(centers, u + 0.001) - smooth(centers, u - 0.001)).normalized()
        b = d.cross(Y).normalized()
        ort = b.cross(d)
        r = (smooth(radii, u) + ext) * (
            1 + 0.052 * cos(5 * angle + 0.87 * u) + 0.039 * sin(angle * 9 + u)
        )
        point = center + r * (ort * cos(angle) + b * sin(angle))
        if u < 2.89:
            along = u / 2.89
            x = 219 - 98 * along + 8 * cos(angle)
            z = 139 + 96 * along + 12 * sin(angle) + 6 * cos(angle)
            coords = (
                (x / 650, 1 - z / 650)
                if along < 0.62
                else (
                    (145 + 12 * cos(angle)) / 650,
                    1 - (184 + 21 * along + 9 * sin(angle)) / 650,
                )
            )
        elif rear:
            coords = (
                (557 - 9 * (u - 3) + 11 * sin(angle)) / 650,
                1 - (274 + 56 * (u - 3)) / 650,
            )
        else:
            coords = (
                (94 + 14 * (u - 3) + 11 * sin(angle)) / 650,
                1 - (253 + 51 * (u - 3)) / 650,
            )
        return point, bind(u), coords

    mat = back if rear else front
    grid(61, 26, lambda u, v: limb(u * 7, tau * v), mat)
    # String-like bundles of muscle curve over both sockets.
    for j in range(9):
        angle = j * tau / 9

        def muscle(t):
            return limb(0.421 + 1.125 * t, angle + 0.23 * sin(t * 4), 0.0008)

        tube(
            lambda t: muscle(t)[0],
            lambda t: 0.002 + 0.006 * sin(t * pi),
            lambda t: muscle(t)[1],
            mat,
            16,
            5,
            lambda t, v: muscle(t)[2],
        )
    face = Y * (1 if rear else -1)
    oval(
        k + face * 0.069,
        X * 0.076,
        Y * 0.058,
        Z * 0.086,
        mat,
        mix(n, n + ".Lower", 0.5),
        20,
        12,
        (0.833, 0.589) if rear else (0.142, 0.605),
    )
    for j in range(11):
        angle = tau * j / 11

        def tendon(u):
            return limb(3.13 + 3 * u, angle + 0.158 * sin(6 * u + j), 0.001)

        tube(
            lambda t: tendon(t)[0],
            lambda t: 0.0014 + 0.005 * sin(pi * t),
            lambda t: tendon(t)[1],
            mat,
            19,
            5,
            lambda t, v: tendon(t)[2],
        )
    for j in range(4):
        tube(
            lambda t: limb(5.721 + 0.118 * j + 0.032 * cos(t * tau), t * tau)[0],
            0.0027,
            lambda t: limb(5.72 + 0.118 * j, t * tau)[1],
            sinew,
            21,
            4,
        )
    # Old fingers on the ground, including the splayed short thumb.
    direction = V((t.x - h.x, t.y - h.y, 0)).normalized()
    across = Z.cross(direction)
    palm = n + ".Foot"
    digits = n + ".Digits"
    w = group(palm)
    center = h + direction * 0.072 - Z * 0.039
    patch = (0.827, 0.227) if rear else (0.219, 0.292)
    oval(center, direction * 0.116, across * 0.081, Z * 0.053, mat, w, 22, 14, patch)
    oval(h - Z * 0.011, X * 0.059, Y * 0.06, Z * 0.062, mat, w, 19, 13, patch)
    if rear:
        oval(h - Z * 0.069, X * 0.059, Y * 0.06, Z * 0.057, mat, w, 16, 11, patch)
    for j in range(5):
        s = j - 2
        length = (0.231 - 0.017 * s * s) * (1.05 if not rear else 0.995)
        p0 = h + direction * 0.028 + across * 0.013 * s - Z * 0.029
        p1 = center + direction * 0.044 + across * 0.029 * s + Z * 0.003
        p2 = V((h.x, h.y, 0.049)) + direction * length * 0.815 + across * 0.048 * s
        end = V((h.x, h.y, 0.018)) + direction * length + across * 0.073 * s
        line = [p0, p1, p2, end]

        def weight(t):
            return mix(palm, digits, ease((t - 0.285) * 3.178))

        tube(
            lambda u: smooth(line, u * 3),
            lambda t: 0.011 + 0.011 * sin(pi * t) + 0.004 * cos(6 * pi * t),
            weight,
            mat,
            17,
            11,
            lambda t, v: (patch[0] + 0.012 * cos(tau * v), patch[1] - 0.024 * t),
        )
        for idx, point in enumerate(line[1:]):
            r = 0.023 - idx * 0.004
            oval(
                point,
                direction * r * 1.26,
                across * r,
                Z * r,
                mat,
                weight((1 + idx) / 3),
                12,
                8,
                patch,
            )
        oval(
            end + direction * 0.008,
            direction * 0.025,
            across * 0.014,
            Z * 0.018,
            sinew,
            group(digits),
            13,
            8,
        )
        tube(lambda u: p0.lerp(p1, u) + Z * 0.021, 0.003, w, sinew, 8, 4)

    # Crimson binding rolls round each shoulder. A long skirt of remnants
    # trails along the outside of the pillar and lifts with the knee.
    def ragtex(u, v):
        if rear:
            return ((101 + 23 * v + 21 * u) / 650, 1 - (197 + 146 * u) / 650)
        return ((480 + 17 * v - 19 * u) / 650, 1 - (243 + 112 * u) / 650)

    for j in range(3):

        def binding(u, v):
            angle = tau * v
            loc, w, _ = limb(
                1.47 + 0.42 * j + 0.51 * u + 0.131 * cos(angle + 2 * j),
                angle,
                0.019 + 0.009 * sin(7 * angle + 3 * u) + 0.007 * cos(7 * u + j),
            )
            return loc, w, ragtex(0.144 * j + 0.273 * u, 0.5 + 0.45 * cos(angle))

        grid(14, 43, binding, mat)
        tube(
            lambda t: binding(0.97, t)[0],
            0.004,
            lambda t: binding(0.97, t)[1],
            wine,
            43,
            5,
        )
    for j in range(3):

        def tatter(u, v):
            angle = (v - 0.5) * 1.452 + 0.24 * (j - 1) + 0.063 * sin(5 * u)
            l = 0.129 + 0.021 * sin(13 * angle + u) + 0.016 * cos(21 * angle - 3 * u)
            loc = a.lerp(k, ease(2.6 * u + 0.27))
            loc += V((side * cos(angle) * l, sin(angle) * l, 0))
            loc += Y * ((0.124 if not rear else -0.121) * u + 0.101 * angle)
            loc -= X * side * 0.083 * u
            loc += Z * (
                0.039 * sin(5 * angle)
                - (
                    0.329
                    + 0.067 * j
                    + 0.055 * sin(j * 3 + angle * 17)
                    + 0.029 * sin(71 * angle)
                )
                * u
            )
            if u < 0.296:
                w = mix(n, n + ".Lower", ease(u * 3.5))
            else:
                w = mix(n + ".Lower", n + ".Drape", ease((u - 0.296) * 1.88))
            return loc, w, ragtex(u, v)

        grid(29, 24, tatter, mat, side > 0)
        for v in (0.017, 0.971):
            tube(
                lambda t: tatter(t, v)[0],
                0.0032,
                lambda t: tatter(t, v)[1],
                shadow,
                27,
                4,
            )
        for jx in range(37):
            v = rng.uniform(0, 1)
            p, w, _ = tatter(1, v)
            l = rng.uniform(0.019, 0.084)
            tube(
                lambda t: p - Z * l * t + Y * 0.008 * sin(7 * t),
                lambda t: 0.004 * (1 - 0.87 * t),
                w,
                wine if jx % 4 else shadow,
                6,
                4,
            )
    if not rear:

        def looped(u, v):
            p0 = a.lerp(k, 0.43) + V((0, -0.162, -0.022))
            p1 = P(325 + side * 82, -72, 174)
            sag = 0.211 if side == 1 else 0.164
            p = p0.lerp(p1, v) - Z * sin(pi * v) * (
                sag + 0.144 * u + 0.018 * cos(11 * v) + 0.009 * sin(27 * v)
            )
            p += Y * (0.018 * sin(11 * u) - 0.023 * cos(9 * v))
            return p, mix(n, "Body", ease(v)), ragtex(u, v)

        grid(13, 33, looped, front, side > 0)
        for j in range(28):
            pos, w, _ = looped(1, rng.random())
            depth = rng.uniform(0.027, 0.112)
            tube(
                lambda t: pos - Z * t * depth + X * 0.006 * cos(8 * t),
                lambda t: 0.0038 * (1 - 0.9 * t),
                w,
                shadow if j % 2 else wine,
                7,
                4,
            )

# Contrasting inverted nape tapers beneath the chin. Give the hair its own
# lifted crown and trace individual loose ends down to the open space.
neck = group("Inverted nape")
skull = group("Head")
nape = path(
    [(328, 53, 169), (329, 13, 201), (332, -31, 237), (333, -61, 281), (329, -69, 317)]
)
tube(
    nape,
    lambda t: smooth((0.128, 0.154, 0.134, 0.068, 0.016), 4 * t),
    neck,
    front,
    33,
    28,
    lambda u, v: ((338 + 10 * cos(tau * v)) / 650, 1 - (250 + 49 * u) / 650),
)
for j in range(16):
    angle = tau * j / 16

    def sinews(u):
        point = nape(u)
        r = smooth((0.13, 0.154, 0.133, 0.069, 0.015), 4 * u)
        return (
            point + r * (X * cos(angle) + Y * sin(angle)) + X * 0.019 * sin(7 * u + j)
        )

    tube(
        sinews,
        lambda t: 0.011 * (1 - 0.91 * t),
        neck,
        front,
        17,
        5,
        lambda u, v: ((332 + 6 * cos(v * tau)) / 650, 1 - (241 + 64 * u) / 650),
    )
brush = portrait(rig)
brush.bone = "Head"
local, right, forward, up, lm, skin = fit_face(
    folder,
    "cella_under",
    rig,
    brush,
    front,
    head,
    0.067,
    0.234,
    1.81,
    False,
    0.536,
    0.0027,
)
oval(
    local(0, -0.046, -0.002),
    right * 0.094,
    forward * 0.095,
    Z * 0.122,
    hair[2],
    skull,
    25,
    17,
)
rim = [234, 127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356, 454]


def temple(u, v):
    start = lm[rim[round(16 * u)]]
    dest = local(-0.109 * cos(pi * u), -0.056, 0.123 * sin(pi * u))
    return (
        start.lerp(dest, v) + Z * 0.013 * sin(v * pi),
        skull,
        (0.503 + 0.014 * u, 0.69 + 0.015 * v),
    )


grid(16, 10, temple, front)
for side in (-1, 1):
    ear = local(0.101 * side, 0.003, -0.038)
    oval(ear, right * 0.012, forward * 0.027, Z * 0.037, skin, skull)
    tube(
        lambda t: ear
        + right * 0.011 * side
        + forward * 0.016 * sin(tau * t)
        + Z * 0.03 * cos(tau * t),
        0.004,
        skull,
        sinew,
        16,
        5,
    )
    for j in range(39):
        a = rng.uniform(0.38, 2.22)
        length = rng.uniform(0.23, 0.499)
        phase = rng.random() * tau

        def strand(t):
            b = a + 0.69 * t + 0.115 * sin(19 * t + phase)
            r = 0.132 * sin(min(pi / 2, t * 4)) + 0.007 * sin(21 * t + phase)
            return local(
                side * r * sin(b),
                -0.007 + r * cos(b),
                0.127 - length * abs(t) ** 1.63 + 0.008 * cos(t * 21 + phase),
            )

        tube(
            strand,
            lambda t: 0.0067 * (1 - 0.927 * t),
            skull,
            rng.choice(hair[1:]),
            26,
            5,
        )
    for j in range(21):
        length = rng.uniform(0.122, 0.292)
        depth = rng.uniform(0.015, 0.058)
        phase = rng.random() * tau

        def sweep(t):
            return local(
                side * (0.113 * sin(pi * t * 0.71) + 0.012 * cos(11 * t + phase)),
                depth + 0.024 * cos(4 * t + phase),
                0.127 - length * t * t + 0.012 * cos(11 * t + phase),
            )

        tube(
            sweep, lambda t: 0.006 * (1 - 0.86 * t), skull, rng.choice(hair[1:]), 21, 5
        )
# The knot continues around the back of the suspended face so its roots
# disappear into the back, as in the reverse painting.
oval(
    P(326, 94, 223), X * 0.127, Y * 0.096, Z * 0.113, back, neck, 21, 13, (0.501, 0.647)
)
for j in range(93):
    angle = rng.uniform(-1.36, 1.36)
    phase = rng.random() * tau
    length = rng.uniform(0.197, 0.536)

    def lock(u):
        a = angle + 0.739 * u + 0.16 * sin(15 * u + phase)
        return P(325, 105, 192) + V(
            (
                0.139 * sin(a) * sin(2.67 * u),
                0.11 * cos(a) * sin(3 * u) + 0.032 * sin(14 * u + phase),
                -length * u,
            )
        )

    tube(lock, lambda t: 0.007 * (1 - 0.927 * t), neck, rng.choice(hair), 24, 4)
mesh = bpy.data.meshes.new("Arched scapulae")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Cella Under · last witness", mesh)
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
actor.modifiers.new("Twin vault", "ARMATURE").object = rig
finish(actor, rig, None)

# The longest free ends must skim the ground, including during a deep
# bow. Sample the actual weighted fringe and gather it at the knee.
fringes = {
    n: [point - k for point, row in zip(verts, weights) if (n + ".Drape", 1) in row]
    for n, (_, k, _, _) in legs.items()
}
counts = (88, 32, 54, 19, 63, 48)


def pose(name, t, p, key, beat):
    rest = float(name == "Idle")
    walk = float(name == "Move")
    listen = rest * sin(p)
    stride = walk * sin(p)
    rock = beat("Attack", 0.011, 0.243, 0.326, 0.481)
    reach = beat("Attack", 0.297, 32 / 54, 0.649, 0.969)
    bow = beat("Attack", 0.451, 32 / 54, 0.607, 0.773)
    rise = beat("Attack", 0.648, 0.783, 0.817, 0.978)
    recoil = beat("Hit", 0.01, 0.219, 0.256, 0.709)
    tremor = beat("Hit", 0.242, 0.493, 0.547, 0.88)
    answered = beat("Victory", 0.024, 0.421)
    twice = beat("Victory", 0.299, 0.431, 0.472, 0.582) + beat(
        "Victory", 0.619, 0.735, 0.768, 0.926
    )
    fold = beat("Yield", 0.023, 0.604)
    sink = beat("Yield", 0.31, 0.927)
    shiver = beat("Yield", 0.084, 0.305, 0.389, 0.536)
    shift = V(
        (
            0.021 * listen
            + 0.038 * stride
            - 0.064 * recoil
            + 0.035 * tremor
            + 0.041 * twice
            - 0.061 * fold,
            0.011 * rest * (1 - cos(p))
            + 0.094 * rock
            - 0.196 * reach
            + 0.125 * recoil
            + 0.068 * answered
            - 0.049 * sink,
            -0.012 * rest * (1 - cos(p))
            - walk * (0.041 + 0.023 * cos(2 * p))
            - 0.026 * rock
            - 0.079 * reach
            - 0.171 * bow
            + 0.037 * rise
            - 0.083 * recoil
            - 0.125 * tremor
            - 0.023 * twice
            - 0.128 * fold
            - 0.194 * sink,
        )
    )
    pitch = (
        0.019 * listen
        + 0.043 * walk * cos(2 * p)
        - 0.13 * rock
        + 0.179 * bow
        - 0.082 * recoil
        + 0.072 * tremor
        - 0.067 * answered
        + 0.146 * fold
        + 0.12 * sink
    )
    roll = (
        0.019 * listen
        + 0.078 * stride
        - 0.171 * recoil
        + 0.098 * tremor
        + 0.031 * twice
        + 0.157 * sink
    )
    pivot = (
        Q(Z, 0.014 * listen + 0.047 * stride + 0.16 * recoil - 0.048 * twice)
        @ Q(Y, roll)
        @ Q(X, pitch)
    )
    # Compute ground reach before solving the individual elbows. The body
    # can settle between the pillars but a planted palm cannot slide.
    steps = {}
    for n, (a, k, h, tip) in legs.items():
        front = n.startswith("Bearing")
        side = 1 if a.x > 0 else -1
        sign = side if front else -side
        lift = walk * max(0, sign * sin(p)) ** 2
        high = (
            beat(
                "Attack",
                0.104 + (side + 1) * 0.049,
                0.308 + (side + 1) * 0.039,
                0.422,
                32 / 54,
            )
            if front
            else 0
        )
        slam = beat("Attack", 0.292, 0.543, 0.686, 0.921) if front else 0
        returnstep = beat("Attack", 0.677, 0.737, 0.807, 0.949) if front else 0
        tap = (
            beat("Victory", 0.136, 0.229, 0.261, 0.372)
            if side > 0 and front
            else beat("Victory", 0.459, 0.568, 0.607, 0.728) if front else 0
        )
        delta = V(
            (
                side * (0.026 * lift - 0.174 * slam + 0.046 * high),
                0.109 * sign * walk * cos(p) - 0.368 * slam - 0.032 * tap,
                0.103 * lift + 0.267 * high + 0.132 * returnstep + 0.112 * tap,
            )
        )
        goal = h + delta
        diff = root + pivot @ (a - root) + shift - goal
        length = (k - a).length + (h - k).length - 0.002
        shift.z -= max(
            0, diff.z - max(0, length * length - diff.x**2 - diff.y**2) ** 0.5
        )
        steps[n] = goal, 0.284 * lift + 0.549 * high + 0.28 * returnstep + 0.207 * tap
    key("Body", pivot, shift)
    key(
        "Inverted nape",
        Q(
            X,
            0.029 * listen
            + 0.049 * walk * sin(2 * p)
            - 0.169 * rock
            + 0.118 * bow
            + 0.21 * recoil
            - 0.093 * answered
            + 0.086 * twice
            + 0.246 * sink,
        )
        @ Q(Y, 0.075 * listen + 0.101 * stride - 0.137 * tremor + 0.173 * shiver),
    )
    key(
        "Head",
        Q(
            Z,
            0.166 * listen
            - 0.047 * stride
            + 0.167 * rock
            - 0.297 * recoil
            + 0.164 * twice
            - 0.26 * sink,
        )
        @ Q(
            X,
            -0.027 * rest * (1 - cos(p))
            - 0.125 * rock
            + 0.183 * reach
            + 0.19 * tremor
            - 0.246 * answered
            + 0.238 * twice
            + 0.371 * fold,
        ),
    )
    for n, (a, k, h, tip) in legs.items():
        goal, flex = steps[n]
        rotations = []

        def solve(part, q):
            rotations.append(q)
            key(part, q @ pivot.inverted() if part == n + ".Foot" else q)

        plant(legs, solve, n, pivot.inverted() @ (goal - root - shift) + root - h)
        d = tip - h
        d.z = 0
        key(n + ".Digits", Q(d.cross(Z).normalized(), flex))
        side = 1 if a.x > 0 else -1
        drape = Q(
            X,
            0.039 * listen
            + 0.115 * stride
            - 0.143 * rock
            + 0.226 * reach
            - 0.194 * rise
            + 0.159 * recoil
            - 0.108 * tremor
            - 0.165 * sink,
        ) @ Q(Y, -side * (0.081 * twice + 0.219 * fold + 0.071 * bow))
        elbow = root + shift + pivot @ (a - root + rotations[0] @ (k - a))
        lower = pivot @ rotations[0] @ rotations[1]
        vertical = (lower @ drape).inverted() @ Z
        low = elbow.z + min(vertical.dot(p) for p in fringes[n])
        lift = max(0, 0.011 - low)
        key(n + ".Drape", drape, lower.inverted() @ (Z + X * side * 0.168) * lift)


bake(rig, counts, pose)
