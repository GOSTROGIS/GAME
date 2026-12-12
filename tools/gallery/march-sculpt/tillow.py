"""Sera Tillow, finger shepherd. Restore the Afterward stage alongside Alma.

The orchard roots, hanging boots and crook are tracked in the painting's
720-wide coordinate system. Depth is in the same units, positive away.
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
rig = bpy.data.objects["Sera Tillow"].find_armature()
assert len(rig.data.bones) == 15
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(9472)
tau = 2 * pi
front = paint("Finger shepherd", folder / "march-concepts/sera_tillow.webp")
back = paint(
    "Crossed orchard sling", folder / "march-back-paintings/sera_tillow-rear.webp"
)
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.79
wine = material("Madder", (0.082, 0.021, 0.022))
linen = material("Oat", (0.187, 0.117, 0.069))
shadow = material("Torn fibres", (0.039, 0.018, 0.013))
hemp = material("Darning thread", (0.216, 0.136, 0.063))
teeth = material("Worn tooth", (0.446, 0.327, 0.214))
gum = material("Quick", (0.119, 0.047, 0.032))
sinew = material("Tendon", (0.183, 0.094, 0.062))
vein = material("Old veins", (0.098, 0.048, 0.041))
stones = [
    material("River stone " + str(i), col)
    for i, col in enumerate(
        [(0.132, 0.083, 0.046), (0.051, 0.052, 0.042), (0.255, 0.134, 0.051)]
    )
]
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


unit = 0.0032


def P(x, y, z):
    return V(((x - 340) * unit, y * unit, (664 - z) * unit))


def path(points):
    pts = [P(*p) for p in points]
    return lambda u: smooth(pts, u * (len(pts) - 1))


def uv(p, rear=False):
    return (
        (380 - p.x / unit if rear else 340 + p.x / unit) / 720,
        1 - (664 - p.z / unit) / 720,
    )


leather = material("Foxed leather", (0.067, 0.036, 0.024))
bronze = material("Bell bronze", (0.325, 0.174, 0.056))
bronze.use_nodes = True
node = bronze.node_tree.nodes["Principled BSDF"]
node.inputs["Base Color"].default_value = (0.318, 0.164, 0.048, 1)
node.inputs["Metallic"].default_value = 0.71
node.inputs["Roughness"].default_value = 0.282
nail = material("Orchard horn", (0.196, 0.111, 0.083))
sole = material("Peat sole", (0.027, 0.016, 0.012))
bark = material("Hawthorn", (0.064, 0.032, 0.016))
hearth = group("Body")
spine = group("Spine")
hips = P(302, 0, 274)
chest = P(272, 0, 211)
head = P(469, -9, 53)
grip = P(581, 48, 129)
bell = P(638, 48, 86)
legs = {}
arms = {}
toes = {}
boots = [
    ((235, -68, 206), (184, -88, 286), -0.99, 0.228, 1.00),
    ((270, -89, 181), (239, -122, 241), 1.12, 0.114, 1.06),
    ((282, -95, 215), (287, -137, 302), -0.87, -0.107, 1.12),
    ((317, -91, 205), (328, -128, 327), 0.61, 0.174, 1.05),
    ((325, 90, 181), (346, 141, 270), 2.31, 0.161, 1.03),
    ((363, 75, 186), (402, 120, 298), 3.51, 0.083, 1.08),
]
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Body":
        bones.remove(b)
bones["Body"].head = hips
bones["Body"].tail = hips + Z * 0.104


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("Spine", chest, head, "Body")
joint("Head", head - Z * 0.072, head + Z * 0.085, "Spine")
for i, (a, k, h) in enumerate(
    [
        ((255, 22, 286), (277, 84, 438), (195, 38, 568)),
        ((343, -21, 286), (401, -69, 418), (435, -39, 561)),
    ]
):
    n = "Root leg" + str(i)
    a, k, h = map(lambda v: P(*v), (a, k, h))
    legs[n] = (a, k, h, h - Z * 0.23)
    joint(n, a, k, "Body")
    joint(n + ".Lower", k, h, n)
    joint(n + ".Foot", h, h - Z * 0.23, n + ".Lower")
    for j in range(8):
        angle = (j + 0.117 * i) * tau / 8
        axis = V((cos(angle), sin(angle), 0))
        length = (rng.uniform(74, 106) + i * 14 + 6 * cos(angle)) * unit
        name = "Root finger%d.%d" % (i, j)
        toes[name] = (axis, length, h, i, j)
        joint(name, h - Z * 0.052, h + axis * length - Z * 0.247, n + ".Foot")
for i, (a, k, h, t) in enumerate(
    [
        ((380, -66, 126), (404, -89, 243), (485, -105, 353), (511, -104, 427)),
        ((414, 52, 130), (494, 72, 223), (560, 51, 152), (587, 48, 129)),
    ]
):
    a, k, h, t = map(lambda v: P(*v), (a, k, h, t))
    n = "Shepherd sleeve" + str(i)
    arms[n] = (a, k, h, t)
    joint(n, a, k, "Spine")
    joint(n + ".Lower", k, h, n)
    joint(n + ".Foot", h, t, n + ".Lower")
joint("Crook", grip, grip - Z * 0.441, "Shepherd sleeve1.Foot")
joint("Bell", bell, bell - 0.211 * Z, "Crook")
joint("Clapper", bell - Z * 0.099, bell - Z * 0.235, "Bell")
for j, (a, b, *_) in enumerate(boots):
    joint("Boot " + str(j), P(*a), P(*b), "Body")
for j in range(8):
    a = tau * j / 8
    p = P(309 + 103 * cos(a), 85 * sin(a), 287)
    joint("Hem " + str(j), p, p - Z * 0.39, "Body")
bpy.ops.object.mode_set(mode="OBJECT")

# Follow the curved back in horizontal sections. The old profile had
# almost no room behind the far shoulder for her arm to reach the crook.
body = [
    (286, 394, 92, 72),
    (300, 300, 118, 77),
    (309, 226, 116, 86),
    (331, 165, 114, 87),
    (358, 124, 94, 85),
    (392, 97, 58, 64),
    (416, 85, 18, 31),
]


def mantle(u, v, extra=0):
    x, z, w, d = [smooth(row, u * 6) for row in zip(*body)]
    a = v * tau
    w += extra + 4 * sin(13 * a + 11 * u) + 3 * sin(21 * a - 2 * u)
    d += extra + 3 * sin(17 * a + 9 * u)
    p = P(x + w * cos(a), d * sin(a), z)
    return p, mix("Body", "Spine", ease(0.055 + u * 1.91)), uv(p, sin(a) > 0)


for rear in (True, False):

    def cloth(u, v):
        p, w, _ = mantle(u, v * 0.5 + (0 if rear else 0.5))
        x = 340 + p.x / unit
        z = 664 - p.z / unit
        if rear:
            return (
                p,
                w,
                (
                    (max(383, min(483, 441 - (x - 301) * 0.56))) / 720,
                    1 - max(114, z) / 720,
                ),
            )
        return p, w, (max(346, min(386, x)) / 720, 1 - max(124, z) / 720)

    grid(49, 46, cloth, back if rear else front)
# Overlapping oat underdress and red wool gores with pulled threads.
for j in range(16):
    a = tau * j / 16
    panel = "Hem " + str(((j + 1) // 2) % 8)
    for layer in range(2):

        def gore(u, v):
            angle = a + (v - 0.5) * (0.527 + 0.09 * sin(j * 4 + 3 * u))
            ripple = (
                5 * sin(23 * angle - 2 * u)
                + 3 * sin(41 * angle + 4 * u)
                + 3 * cos(9 * angle + 5 * u)
            )
            w = 107 + 36 * sin(1.55 * u) + ripple + 11 * layer
            d = 71 + 24 * sin(1.5 * u) + ripple + 11 * layer
            x = 307 + w * cos(angle) - 3 * u
            z = (
                199
                + u * (289 - 76 * layer)
                + u
                * u
                * (
                    17 * cos(9 * angle)
                    + 12 * sin(7 * angle)
                    + 7 * sin(59 * angle)
                    + 51 * abs(sin(angle)) ** 2
                )
            )
            p = P(x, d * sin(angle), z)
            if sin(a) > 0:
                coord = (
                    (393 - 117 * cos(angle) + 12 * v) / 720,
                    1 - (194 + u * (276 - 76 * layer)) / 720,
                )
            elif layer:
                coord = (
                    (384 + 0.122 * (x - 302) + 9 * v) / 720,
                    1 - (252 + u * 159) / 720,
                )
            else:
                coord = (
                    (231 + 33 * v + 67 * (1 + cos(angle))) / 720,
                    1 - (337 + 151 * u) / 720,
                )
            return p, mix("Body", panel, ease((u - 0.15) * 1.56)), coord

        textile = back if sin(a) > 0 else front
        grid(26, 13, gore, textile, True)
        tube(
            lambda u: gore(u, 0.932)[0],
            0.0028,
            lambda u: gore(u, 0.932)[1],
            shadow,
            19,
            4,
        )
        for k in range(9):
            v = rng.uniform(0.012, 0.978)
            p, w, _ = gore(1, v)
            l = rng.uniform(0.026, 0.111)
            tube(
                lambda t: p - t * Z * l + X * 0.007 * sin(t * 9),
                lambda t: 0.004 * (1 - 0.81 * t),
                w,
                shadow if k % 3 else linen,
                7,
                3,
            )
# Fringed overcloth spreads across her raised shoulder blades.
for j in range(3):

    def wrap(u, v):
        a = tau * v
        arc = 0.439 + 0.216 * cos(a) + 0.061 * j + 0.214 * u + 0.021 * sin(9 * a)
        p, w, _ = mantle(arc, v, 19 + 1.5 * j + 7 * sin(7 * u + a) + 6 * cos(13 * a))
        coord = (
            ((416 - 58 * cos(a)) / 720, 1 - (196 - 71 * u - 10 * j) / 720)
            if sin(a) > 0
            else (
                (352 + 51 * cos(a)) / 720,
                1 - (137 - 24 * u - 10 * j - 19 * cos(a)) / 720,
            )
        )
        return p, spine, coord

    for rear in (True, False):
        grid(
            14,
            69,
            lambda u, v: wrap(u, 0.5 * v + (0 if rear else 0.5)),
            back if rear else front,
        )
    tube(lambda v: wrap(0.025, v)[0], 0.005, spine, linen, 114, 5)
    for k in range(112 if j == 0 else 29):
        v = rng.uniform(0.0, 1)
        p = wrap(0, v)[0]
        d = V((0.014 * cos(tau * v), 0.014 * sin(tau * v), -rng.uniform(0.022, 0.097)))
        tube(
            lambda u: p + d * u + X * 0.005 * sin(10 * u),
            lambda u: 0.0035 * (1 - 0.84 * u),
            spine,
            hemp if k % 3 else linen,
            6,
            3,
        )

# Narrow, torn overskirt on the outer knee follows her stride.
for side in (-1, 1):
    n = "Root leg" + str(int(side > 0))
    a, k, h, _ = legs[n]

    def drape(t, v):
        c = a.lerp(k, 1.14 * t)
        angle = pi * (0.84 + 1.36 * v)
        d = V((side * 0.182 * cos(angle), 0.176 * sin(angle), 0))
        c += d * (0.64 + 0.29 * t + 0.12 * sin(7 * angle + 4 * t)) + Z * (
            0.04 * cos(6 * angle) * t * t + 0.031 * sin(angle * 17) * t * t
        )
        return (
            c,
            mix("Body", n, ease(2 * t)),
            ((369 + v * 22) / 720, 1 - (263 + 145 * t) / 720),
        )

    grid(26, 26, drape, front, side == 1)
    for j in range(29):
        pos, w, _ = drape(1, j / 29)
        l = rng.uniform(0.036, 0.126)
        tube(
            lambda u: pos - Z * l * u + X * 0.008 * sin(u * 7),
            lambda t: 0.004 * (1 - 0.86 * t),
            w,
            shadow if j % 2 else wine,
            6,
            3,
        )


# The gnarled digits split at a lifted metacarpal. Each horn tip reaches
# the same ground plane while the middle joint rises clear of the mud.
def oldskin(u, v):
    return ((441 - 20 * u + 4 * cos(tau * v)) / 720, 1 - (580 - 79 * u) / 720)


for n, (a, k, h, t) in legs.items():
    line = [a, a.lerp(k, 0.63), k, k.lerp(h, 0.42), h, h - Z * 0.086]

    def shin(u):
        return smooth(line, u * 5)

    def load(u):
        if u < 0.6:
            return mix(n, n + ".Lower", ease((u - 0.332) / 0.184))
        return mix(n + ".Lower", n + ".Foot", ease((u - 0.673) / 0.212))

    tube(
        shin,
        lambda t: smooth((0.082, 0.074, 0.059, 0.053, 0.069, 0.051), t * 5),
        load,
        front,
        41,
        19,
        lambda u, v: oldskin(1 - u, v),
    )
    for j in range(11):
        d = X * cos(tau * j / 11) + Y * sin(tau * j / 11)
        tube(
            lambda t: shin(0.491 + 0.42 * t)
            + d * (0.053 + 0.011 * t + 0.004 * sin(j + 8 * t)),
            lambda t: 0.002 + 0.003 * sin(pi * t),
            lambda t: load(0.491 + 0.42 * t),
            sinew if j % 4 else vein,
            13,
            5,
        )
for n, (axis, length, h, i, j) in toes.items():
    side = Z.cross(axis)
    base = h + Z * 0.045
    knuckle = h + axis * length * 0.215 - Z * 0.105
    bridge = V((h.x, h.y, 0.149)) + axis * length * 0.651 + side * 0.023 * sin(j)
    end = V((h.x, h.y, 0.025)) + axis * length
    pts = [base, knuckle, bridge, end + Z * 0.057 - axis * 0.034, end]
    w = group(n)

    def finger(t):
        return smooth(pts, t * 4)

    def weight(t):
        return mix("Root leg%d.Foot" % i, n, ease(t * 4.86))

    tube(
        finger,
        lambda t: smooth((0.029, 0.042, 0.032, 0.024, 0.015), 4 * t),
        weight,
        front,
        26,
        11,
        lambda u, v: (
            (441 + 26 * u + 5 * cos(tau * v)) / 720,
            1 - (562 + 67 * u) / 720,
        ),
    )
    for p, r in [(knuckle, 0.043), (bridge, 0.033), (pts[-2], 0.027)]:
        oval(p, axis * r * 1.17, side * r, Z * 0.94 * r, front, w, 11, 7, (0.61, 0.203))
        tube(
            lambda t: p + side * r * cos(pi * t) + Z * r * sin(pi * t),
            0.003,
            w,
            vein,
            9,
            4,
        )
    oval(end + axis * 0.007, axis * 0.035, side * 0.019, Z * 0.025, nail, w, 12, 8)
    for s in (-1, 1):
        tube(
            lambda t: finger(t * 0.74)
            + side * s * 0.013
            + Z * (0.025 + 0.006 * cos(5 * t)),
            lambda t: 0.004 - 0.002 * t,
            lambda t: weight(t * 0.74),
            sinew if s == 1 else vein,
            14,
            4,
        )
    if j % 2 == i:
        sprout = [
            bridge,
            bridge + side * 0.056 - Z * 0.029,
            bridge + side * 0.082 + axis * 0.082 - Z * 0.084,
            bridge + side * 0.088 + axis * 0.087 - Z * 0.128,
        ]
        tube(
            lambda t: smooth(sprout, t * 3),
            lambda t: 0.023 - 0.012 * t,
            w,
            front,
            16,
            9,
            oldskin,
        )
        oval(sprout[-1], axis * 0.021, side * 0.012, Z * 0.018, nail, w)

# Sleeves run continuously over the bent elbows, with a shorter red layer.
for n, (a, k, h, t) in arms.items():
    p = [a, a.lerp(k, 0.52), k, k.lerp(h, 0.43), h]

    def bone(u):
        return mix(n, n + ".Lower", ease((u - 0.404) * 5))

    tube(
        lambda u: smooth(p, 4 * u),
        lambda u: 0.056 - 0.027 * u + 0.009 * sin(4 * u),
        bone,
        front,
        26,
        14,
        lambda u, v: (
            (436 + 50 * u + 3 * cos(tau * v)) / 720,
            1 - (292 + 58 * u) / 720,
        ),
    )
    for j in (0, 1):

        def sleeve(u, v):
            angle = tau * v
            m = (0.788 - 0.304 * j + 0.036 * sin(angle * 5)) * u
            loc = smooth(p, 4 * m)
            d = (smooth(p, 4 * m + 0.002) - smooth(p, 4 * m - 0.002)).normalized()
            ort = d.cross(Y).normalized()
            radial = Y * cos(angle) + ort * sin(angle)
            loc += radial * (
                0.102
                + 0.023 * j
                + 0.019 * sin(12 * u + angle)
                + 0.016 * sin(6 * angle + 3 * u)
                + 0.022 * u
            )
            tex = ((392 + 7 * cos(angle) + 21 * u) / 720, 1 - (235 + 49 * u) / 720)
            if j:
                tex = ((353 + 19 * cos(angle) + 16 * u) / 720, 1 - (161 + 58 * u) / 720)
            return loc, bone(m), tex

        grid(33, 31, sleeve, front)
        tube(
            lambda t: sleeve(0.972, t)[0],
            0.005,
            lambda t: sleeve(0.972, t)[1],
            wine if j else linen,
            61,
        )
        for f in range(37):
            v = rng.random()
            loc, w, _ = sleeve(1, v)
            mag = rng.uniform(0.031, 0.131)
            tube(
                lambda u: loc - Z * (u * mag) + Y * 0.008 * sin(7 * u),
                lambda t: 0.0035 * (1 - 0.8 * t),
                w,
                shadow if f % 3 else linen,
                6,
                4,
            )

# Hanging hand opposite four fingers folded around the thorn stem.
for held in (False, True):
    n = "Shepherd sleeve%d.Foot" % held
    w = group(n)
    h = arms[n[:-5]][2]
    center = P(572, 48, 131) if held else P(494, -105, 379)
    tube(
        lambda t: h.lerp(center, t),
        lambda t: 0.034 + 0.012 * t,
        w,
        front,
        11,
        13,
        oldskin,
    )
    oval(
        center,
        X * (0.038 if held else 0.046),
        Y * 0.028,
        Z * 0.062,
        front,
        w,
        16,
        11,
        (0.677, 0.497),
    )
    for j in range(5):
        x = j - 1.5
        if held:
            z = 115 + j * 9
            points = [
                (570, 52, z),
                (581, 61, z - 4),
                (594, 50, z - 4),
                (589, 36, z),
                (578, 34, z + 3),
            ]
            if j == 4:
                points = [
                    (567, 45, 142),
                    (564, 34, 127),
                    (571, 29, 117),
                    (579, 32, 114),
                    (584, 33, 111),
                ]
        else:
            u = 503 + 8 * x
            points = [
                (487 + 3 * x, -105, 366),
                (u, -108, 390),
                (u + x * 2, -104, 408),
                (u + 3 * x - 2, -102, 422 - abs(x) * 4),
                (u - 8 + 3 * x, -106, 435 - abs(x) * 7),
            ]
            if j == 4:
                points = [
                    (490, -105, 374),
                    (481, -111, 383),
                    (479, -115, 395),
                    (482, -118, 403),
                    (487, -118, 406),
                ]
        arc = path(points)
        tube(
            arc,
            lambda t: 0.015 - 0.006 * t + 0.002 * sin(t * pi * 4) ** 2,
            w,
            front,
            23,
            9,
            oldskin,
        )
        oval(arc(1), X * 0.008, Y * 0.008, Z * 0.011, nail, w, 9, 6)
        if not held:
            tube(lambda t: h.lerp(arc(0.25), t) - Y * 0.027, 0.003, w, sinew, 11, 4)

# A crooked branch and pear-shaped brass bell use separate pivots.
staff = group("Crook")
stem = path(
    [
        (564, 48, 664),
        (556, 49, 565),
        (568, 52, 454),
        (579, 48, 358),
        (570, 48, 277),
        (583, 47, 215),
        (581, 48, 129),
        (592, 48, 65),
        (613, 48, 40),
        (638, 48, 38),
        (653, 48, 57),
        (649, 48, 76),
        (638, 48, 86),
    ]
)


def crook(u, v):
    d = (stem(u + 0.0001) - stem(u - 0.0001)).normalized()
    radial = Y * cos(tau * v) + d.cross(Y).normalized() * sin(tau * v)
    point = stem(u) + radial * (
        0.021 + 0.004 * cos(77 * u + v * 4) + 0.003 * cos(6 * tau * v + 13 * u)
    )
    point.z = max(point.z, 0.0)
    return point, staff, ((582 + 4 * cos(tau * v)) / 720, 1 - (175 + 19 * u) / 720)


grid(167, 15, crook, front)
for j in range(7):
    tube(
        lambda u: crook(0.005 + u * 0.99, j / 7 + 0.015 * sin(u * 53))[0],
        0.0023,
        staff,
        shadow if j % 2 else bark,
        113,
        4,
    )
for j in range(17):
    u = rng.uniform(0.037, 0.96)
    oval(stem(u), X * 0.025, Y * 0.026, Z * 0.031, bark, staff, 8, 6)
bw = group("Bell")
tube(
    lambda u: bell + X * 0.033 * sin(tau * u) + Z * (0.045 * cos(tau * u) - 0.043),
    0.0041,
    bw,
    bronze,
    36,
    6,
)
profile = [
    (0.079, 0.007),
    (0.083, 0.016),
    (0.097, 0.013),
    (0.109, 0.007),
    (0.115, 0.021),
    (0.122, 0.03),
    (0.158, 0.034),
    (0.186, 0.043),
    (0.194, 0.054),
    (0.204, 0.055),
    (0.207, 0.051),
    (0.195, 0.042),
    (0.159, 0.027),
    (0.128, 0.019),
    (0.124, 0),
]


def brass(u, v):
    z, r = [smooth(row, u * 14) for row in zip(*profile)]
    return bell - Z * z + r * (X * cos(tau * v) + Y * sin(tau * v)), bw, (u, v)


grid(31, 32, brass, bronze, True)
for z, r in [(0.111, 0.023), (0.172, 0.039), (0.177, 0.042), (0.195, 0.055)]:
    tube(
        lambda t: bell - Z * z + r * (X * sin(tau * t) + Y * cos(tau * t)),
        0.002,
        bw,
        hemp,
        29,
        5,
    )
tube(lambda t: bell - Z * (0.119 + t * 0.1), 0.005, group("Clapper"), bronze)
oval(bell - Z * 0.218, X * 0.013, Y * 0.013, Z * 0.018, bronze, group("Clapper"))

# Portrait landmarks capture the high chin and the asymmetry in her gaze.
brush = portrait(rig)
brush.bone = "Head"
local, right, forward, up, lm, skin = fit_face(
    folder,
    "sera_tillow",
    rig,
    brush,
    front,
    head + Y * 0.043,
    0.632,
    0.164,
    2.74,
    False,
    0.556,
    0.0067,
)
# Recover the hidden cheek from the lit half using the interocular
# axis. The far side in the profile painting is mostly sky.
for obj in bpy.context.scene.objects:
    if obj.type != "MESH" or obj.name in ("Measured portrait", "Mandible return"):
        continue
    if obj.find_armature() == rig:
        for v in obj.data.vertices:
            v.co += V((0.006, -0.002, 0.001))
face = bpy.data.objects["Measured portrait"].data
axis = (lm[263] - lm[33]).normalized()
axis.z = 0
axis.normalize()
for loop in face.loops:
    p = lm[loop.vertex_index]
    across = (p - lm[1]).dot(axis)
    if across > 0:
        src = Q(right, -0.164) @ (p - axis * (2 * across) - lm[1])
        face.uv_layers.active.data[loop.index].uv = (
            0.728649 + src.dot(right) / 2.74,
            1 - 0.064449 + src.z / 2.74,
        )
skull = group("Head")
tube(
    path([(391, 0, 107), (436, -5, 97), (468, -9, 76)]),
    lambda t: 0.124 - 0.039 * t,
    lambda u: mix("Spine", "Head", ease(u)),
    front,
    20,
    18,
    lambda u, v: ((474 + 11 * u + 6 * cos(tau * v)) / 720, 1 - (107 - 16 * u) / 720),
)
oval(
    head - X * 0.083 - Z * 0.012,
    X * 0.074,
    Y * 0.088,
    Z * 0.118,
    hair[2],
    skull,
    28,
    21,
)
oval(
    head + X * 0.019 - Z * 0.049,
    X * 0.069,
    Y * 0.047,
    Z * 0.067,
    front,
    skull,
    26,
    19,
    (0.679, 0.918),
)
# Close the temple and hairline with a loft from the portrait boundary.
rim = [234, 127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356, 454]


def temple(u, v):
    p = lm[rim[round(u * 16)]]
    pos = head + V((-0.086, -0.105 * cos(pi * u), 0.119 * sin(pi * u) - 0.017))
    return (
        p.lerp(pos, v) + Z * 0.017 * sin(pi * v),
        skull,
        (0.656 + 0.017 * sin(6 * u), 0.935 - 0.02 * v),
    )


grid(16, 8, temple, front)
for side in (-1, 1):
    ear = head + Y * 0.092 * side - X * 0.031 - Z * 0.022
    oval(ear, X * 0.019, Y * 0.013, Z * 0.034, skin, skull)
    tube(
        lambda t: ear
        + side * Y * 0.013
        + Z * 0.026 * cos(tau * t)
        + X * 0.013 * sin(tau * t),
        0.004,
        skull,
        sinew,
        14,
    )
    oval(ear + Y * side * 0.013, X * 0.008, Y * 0.003, Z * 0.013, vein, skull)
    for j in range(22):
        p = V(
            (
                rng.uniform(-0.069, 0.031 if side == 1 else -0.011),
                side * 0.095,
                rng.uniform(0.044, 0.066),
            )
        )
        tube(
            lambda t: head
            + p
            + V((0.009 * cos(9 * t + j), side * 0.011 * cos(5 * t + j), -0.194 * t)),
            lambda t: 0.004 * (1 - 0.81 * t),
            skull,
            rng.choice(hair[1:]),
            14,
            4,
        )

# A folded hood behind the skull, and two silver braids.
# Run a second return from temple to nape behind the ear.
for side, ids in [
    (-1, [127, 234, 93, 132, 58, 172, 136, 150]),
    (1, [356, 454, 323, 361, 288, 397, 365, 379]),
]:

    def cheek(t, v):
        p = lm[ids[round(t * 7)]]
        q = head + V((-0.076 + 0.063 * t, side * 0.084, -0.105 * t))
        return p.lerp(q, v), skull, (0.673 + 0.011 * v, 0.924 - 0.026 * t)

    grid(7, 9, cheek, front, side > 0)
for j in range(3):
    q = P(427 + j * 6, 3, 54 + j * 7)

    def hood(u, v):
        a = tau * v
        b = pi * u
        r = 0.123 + 0.017 * sin(9 * a + 3 * b) + 0.015 * sin(12 * b + 3 * a) + j * 0.008
        return (
            q + V((-0.105 * cos(b), r * cos(a) * sin(b), r * sin(a) * sin(b))),
            skull,
            ((427 + 10 * cos(a)) / 720, 1 - (48 + 12 * sin(b)) / 720),
        )

    grid(21, 38, hood, front)
# Loose, swept crown follows the skull into the cowl.
for j in range(83):
    sign = -1 if j % 2 else 1
    v = rng.random()
    phase = rng.random() * tau

    def crown(t):
        a = 0.21 + 1.316 * t
        return head + V(
            (
                0.018 - 0.051 * v + 0.034 * cos(a) - 0.083 * t,
                sign * (0.103 * sin(a) + 0.009 * cos(t * 11 + phase)),
                0.121 * cos(a) - 0.007 * v + 0.008 * cos(9 * t + phase),
            )
        )

    tube(crown, lambda t: 0.006 - 0.004 * t, skull, rng.choice(hair[1:]), 16, 5)
for j in range(117):
    side = -1 if j % 2 else 1
    length = rng.uniform(0.165, 0.508)
    phase = rng.random() * tau
    x = rng.uniform(-0.103, -0.021)

    def strand(t):
        angle = min(pi / 2, t * 2.3)
        return head + V(
            (
                x + 0.013 * sin(14 * t + phase) - 0.044 * t + 0.012 * cos(angle),
                side * (0.003 + 0.103 * sin(angle) + 0.009 * sin(11 * t + phase)),
                0.125 * cos(angle)
                - length * t * t
                - 0.021 * (x / 0.083) ** 2
                + 0.011 * cos(9 * t + phase),
            )
        )

    tube(strand, lambda t: 0.007 * (1 - 0.856 * t), skull, rng.choice(hair[1:]), 21, 5)
for side in (-1, 1):
    for j in range(3):

        def plait(t):
            a = 11 * pi * t + j * tau / 3
            return (
                P(451 - 8 * t, side * (34 + 21 * t), 63 + 158 * t)
                + Y * 0.014 * sin(a)
                + X * 0.017 * cos(a)
            )

        tube(plait, lambda t: 0.015 * (1 - 0.69 * t), skull, hair[2 + j], 49, 6)

# Six lives carried on the belt. Model the two parts of each sole, the
# toe box, rolled throat, dark opening, eyelets and opposing laces.
last = [
    (0, 0, 0, 0),
    (1, 1, 16, 17),
    (9, 1, 16, 16),
    (29, 1, 14, 16),
    (43, 0, 14, 15),
    (56, 1, 14, 16),
    (63, 3, 17, 18),
    (71, 9, 17, 25),
    (76, 16, 19, 32),
    (83, 18, 20, 35),
    (87, 18, 20, 35),
    (92, 18, 19, 35),
    (94, 18, 1, 1),
]
for j, (anchor, top, angle, tilt, size) in enumerate(boots):
    w = group("Boot " + str(j))
    pivot = P(*anchor)
    start = P(*top)
    b = Q(Z, angle) @ Q(X, tilt)
    out = 1 if j >= 4 else -1

    def axis(x, y, z):
        return b @ V((x, -y, -z)) * unit * size

    for sign in (-1, 1):

        def lace(t):
            return (
                pivot.lerp(start + axis(13 * sign, 0, 3), t)
                + out * Y * 0.02 * sin(pi * t)
                + X * (sign * 0.012 * sin(pi * t))
            )

        tube(lace, 0.005, w, hemp, 16, 6)
    oval(pivot, X * 0.024, Y * 0.022, Z * 0.015, hemp, w)

    def shoe(t, v):
        z, y, r, d = [smooth(row, t) for row in zip(*last)]
        a = tau * v
        fold = (
            (1 + 0.046 * sin(a * 5 + t * 3) + 0.025 * sin(9 * a - t * 4))
            if t < 8
            else 1
        )
        loc = start + axis(r * sin(a) * fold, y + d * cos(a) * fold, z)
        coord = ((276 + 10 * sin(a)) / 720, 1 - (312 + z * 0.637) / 720)
        if j in (0, 3):
            coord = ((323 + 10 * sin(a)) / 720, 1 - (337 + z * 0.73) / 720)
        return loc, w, coord

    for lo, hi, mat in [(0, 1, sole), (1, 10, front), (10, 12, sole)]:
        grid(int(hi - lo) * 3, 25, lambda u, v: shoe(lo + (hi - lo) * u, v), mat, True)
    for f in (1.11, 1.71, 9.83, 10.5):
        tube(lambda v: shoe(f, v)[0], 0.0038, w, leather if f < 5 else linen, 25, 5)
    for sign in (-1, 1):
        tube(lambda u: shoe(1.22 + u * 6, 0.25 * sign)[0], 0.0035, w, leather, 23, 5)
        for k in range(6):
            t = 2 + k * 0.791
            p = shoe(t, 0.067 * sign)[0]
            oval(p, axis(1.8, 0, 0), axis(0, 1, 0), axis(0, 0, 1.8), bronze, w, 7, 5)
            tube(
                lambda u: shoe(t + u * 0.784, sign * (0.067 - u * 0.134))[0]
                + axis(0, 1, 0),
                0.0034,
                w,
                hemp,
                8,
                4,
            )
for side in (-1, 1):
    for k in range(3):
        line = path(
            [
                (325 + side * 58, -82, 188),
                (281 + side * 73, -51, 190),
                (285 + side * 102, 1, 188),
                (322 + side * 97, 69, 186),
                (314 + side * 59, 96, 195),
                (291 + side * 22, 103, 223),
            ]
        )
        tube(lambda t: line(t) + Z * 0.012 * k, 0.005, hearth, hemp, 39, 5)
    # Rope slings disappear under the shawl at the far shoulder.
    line = path(
        [
            (413, -16, 87),
            (397, 63, 91),
            (373, 100, 113),
            (312, 113, 162),
            (242, 95, 220),
            (222, 94, 249),
        ]
    )
    tube(lambda t: line(t) + Z * 0.014 * side, 0.0075, spine, linen, 31)
for k in range(2):
    p = P(252 + 69 * k, 111, 309 - 44 * k)
    center = group("Hem " + str(3 - k))
    oval(p, X * 0.081, Y * 0.064, Z * 0.102, back, center, 22, 17, (0.48, 0.601))
    for j in range(8):
        a = tau * j / 8
        tube(
            lambda u: p
            + V(
                (
                    0.082 * cos(a + u) * sin(pi * u),
                    0.065 * sin(a + u) * sin(pi * u),
                    -0.108 * cos(pi * u),
                )
            ),
            0.0037,
            center,
            hemp,
            15,
            4,
        )
    tube(
        lambda t: p
        + Z * (0.076 + 0.228 * t)
        + X * 0.028 * sin(4 * t)
        - Y * 0.089 * t * t,
        0.008,
        center,
        linen,
        16,
    )
mesh = bpy.data.meshes.new("Branching orchard fingers")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Sera Tillow · orchard road", mesh)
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
actor.modifiers.new("Orchard step", "ARMATURE").object = rig
finish(actor, rig, None)

counts = (92, 38, 56, 18, 66, 52)


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    walk = float(name == "Move")
    breath = idle * (1 - cos(p))
    sway = walk * sin(p)
    weight = beat("Attack", 0.04, 0.281, 0.391, 0.581)
    strike = beat("Attack", 0.383, 34 / 56, 0.644, 0.979)
    recoil = beat("Attack", 0.615, 0.712, 0.735, 0.882)
    shock = beat("Hit", 0.01, 0.21, 0.268, 0.826)
    settle = beat("Hit", 0.302, 0.628, 0.719, 0.998)
    ring = beat("Victory", 0.016, 0.417, 0.668, 0.909)
    listen = beat("Victory", 0.577, 0.903)
    despair = beat("Yield", 0.031, 0.521)
    slump = beat("Yield", 0.316, 0.887)
    tremor = beat("Yield", 0.131, 0.31, 0.336, 0.57)
    shift = V(
        (
            -0.009 * breath
            + 0.037 * sway
            - 0.071 * weight
            + 0.214 * strike
            - 0.125 * shock
            - 0.051 * ring
            - 0.059 * slump,
            0.025 * idle * sin(p)
            + 0.074 * sway
            + 0.041 * weight
            - 0.05 * strike
            - 0.052 * shock
            + 0.077 * slump,
            -0.013 * breath
            - walk * (0.078 + 0.024 * cos(2 * p))
            - 0.041 * weight
            - 0.163 * strike
            + 0.037 * recoil
            - 0.076 * shock
            - 0.059 * settle
            - 0.034 * ring
            - 0.071 * despair
            - 0.108 * slump,
        )
    )
    key("Body", Q(), shift)
    pitch = (
        0.037 * idle * sin(p)
        + 0.079 * walk * sin(2 * p)
        - 0.182 * weight
        + 0.267 * strike
        - 0.096 * recoil
        - 0.216 * shock
        + 0.164 * settle
        - 0.177 * ring
        - 0.118 * listen
        + 0.111 * despair
        + 0.208 * slump
    )
    twist = (
        0.062 * idle * sin(p)
        - 0.106 * sway
        + 0.11 * weight
        - 0.204 * strike
        + 0.204 * shock
        - 0.17 * ring
        + 0.073 * listen
    )
    body = Q(Z, twist) @ Q(Y, pitch)
    key("Spine", body)
    key(
        "Head",
        Q(
            Y,
            -0.041 * breath
            - 0.08 * walk * sin(2 * p)
            + 0.295 * weight
            + 0.107 * strike
            - 0.144 * shock
            + 0.236 * settle
            - 0.186 * ring
            + 0.194 * listen
            + 0.393 * despair
            - 0.092 * tremor,
        )
        @ Q(
            Z,
            0.128 * idle * sin(p)
            - 0.086 * sway
            - 0.118 * strike
            + 0.315 * listen
            - 0.154 * slump,
        ),
    )

    # Lead with the crook. Its foot is held while she leans past it,
    # with the forearm solved back from the handle at every sample.
    support = walk * max(0, -sin(p)) ** 2
    hand = "Shepherd sleeve1"
    bottom = P(564, 48, 664)
    pole = Q(
        Y,
        0.041 * support
        + 0.069 * ring
        - 0.053 * weight
        + 0.062 * strike
        - 0.068 * shock
        - 0.063 * slump,
    )
    travel = V(
        (
            -0.139 * walk * cos(p) - 0.048 * ring,
            0.053 * strike + 0.031 * support,
            0.09 * support + 0.26 * ring + 0.005 * (weight + strike + shock + slump),
        )
    )
    a, k, h, _ = arms[hand]
    target = (
        body.inverted() @ (bottom + travel + pole @ (h - bottom) - chest - shift)
        + chest
    )

    def gripkey(n, q):
        if n == hand + ".Foot":
            q = q @ body.inverted() @ pole
        key(n, q)

    plant(arms, gripkey, hand, target - h)
    key("Crook")
    peal = (
        0.097 * idle * sin(p)
        + 0.22 * sway
        + 0.33 * walk * sin(2 * p)
        - 0.391 * weight
        + 0.514 * strike
        - 0.607 * recoil
        + 0.483 * shock
        - 0.37 * settle
        + 0.66 * ring * sin(3 * p)
        + 0.306 * tremor
        - 0.21 * slump
    )
    key("Bell", Q(Y, peal))
    key("Clapper", Q(Y, -0.81 * peal + 0.314 * ring * sin(4 * p)))
    free = "Shepherd sleeve0"
    key(
        free,
        Q(
            Y,
            0.044 * idle * sin(p)
            + 0.31 * sway
            + 0.311 * weight
            - 0.446 * strike
            + 0.274 * shock
            - 0.292 * ring
            + 0.283 * slump,
        )
        @ Q(X, -0.192 * strike - 0.201 * slump),
    )
    key(
        free + ".Lower",
        Q(
            Y,
            0.046 * breath
            - 0.184 * sway
            + 0.416 * weight
            - 0.395 * strike
            - 0.41 * shock
            - 0.469 * ring
            - 0.124 * slump,
        ),
    )
    key(
        free + ".Foot",
        Q(X, 0.088 * sway + 0.329 * strike - 0.244 * ring)
        @ Q(Y, -0.27 * weight - 0.237 * shock + 0.442 * despair),
    )

    for i, (n, (a, k, h, _)) in enumerate(legs.items()):
        sign = 1 if i else -1
        raisefoot = walk * max(0, sign * sin(p)) ** 2
        flex = beat("Attack", 0.136, 0.301, 0.431, 34 / 56) * i
        draw = beat("Attack", 0.683, 0.739, 0.789, 0.94) * i
        lunge = beat("Attack", 0.381, 0.568, 0.724, 0.916) * i
        offset = V(
            (
                -0.151 * sign * walk * cos(p) + 0.371 * lunge - 0.061 * flex,
                -sign * 0.041 * raisefoot - 0.122 * lunge,
                0.155 * raisefoot + 0.426 * flex + 0.127 * draw,
            )
        )
        delta = offset - shift
        plant(legs, key, n, delta)
        for j in range(8):
            finger = "Root finger%d.%d" % (i, j)
            axis, length, *_ = toes[finger]
            # Flex clear of the ground, uncurl before landing.
            angle = (0.146 * raisefoot + 0.402 * flex + 0.181 * draw) * (
                0.892 + 0.193 * cos(j * 2.37)
            )
            key(finger, Q(Z, angle * 0.41 * sin(2 * j)) @ Q(Z.cross(axis), -angle))
    for j in range(len(boots)):
        pendulum = (
            0.042 * idle * sin(p + 0.53 * j)
            + 0.173 * walk * sin(p - 0.43 * j)
            - 0.217 * weight
            + 0.397 * strike
            - 0.331 * recoil
            + 0.214 * shock
            - 0.229 * settle
            - 0.114 * ring
            + 0.127 * slump
        )
        key(
            "Boot " + str(j),
            Q(X, -0.086 * walk * (1 - cos(2 * p)) - 0.164 * strike - 0.141 * slump)
            @ Q(Y, pendulum * (1 - 0.091 * j)),
        )
    for j in range(8):
        a = tau * j / 8
        swing = (
            0.045 * idle * sin(p + a)
            + 0.168 * walk * cos(p + a)
            - 0.112 * weight
            + 0.225 * strike
            - 0.141 * recoil
            + 0.133 * shock
            - 0.063 * slump
        )
        key(
            "Hem " + str(j),
            Q(Y, swing - 0.306 * slump * cos(a))
            @ Q(X, 0.292 * slump * sin(a) + 0.081 * sway),
        )


bake(rig, counts, pose)
