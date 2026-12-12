"""Marshlight Midwife. Rebuild from her original GLB, including its embedded painting.

blender -b -t 1 --python-exit-code 1 -P midwife.py -- ORIGINAL.glb model.glb
The 587 by 880 design space is the full two-to-three source painting.
"""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from stride import plant

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = bpy.data.objects["Marshlight Midwife"]
assert all(b in rig.data.bones for b in ("pool", "mask.left", "mask.right", "wisp.3"))
hemp, front, pale, peat, glow, moss, pod = bpy.data.objects[
    "Tied hemp sculpture"
].data.materials
assert front.name.startswith("Hand-worked plate")
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)


def metal(name, col, shine=0.52, rough=0.31):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*col, 1)
    node = m.node_tree.nodes["Principled BSDF"]
    node.inputs["Base Color"].default_value = (*col, 1)
    node.inputs["Metallic"].default_value = shine
    node.inputs["Roughness"].default_value = rough
    return m


rng = random.Random(3841)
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


unit = 1 / 315


def P(x, y, z):
    return V(((x - 281) * unit, y * unit, (848 - z) * unit))


def path(points):
    pts = [P(*p) for p in points]
    return lambda u: smooth(pts, u * (len(pts) - 1))


def uv(x, z):
    return x / 587, 1 - z / 880


def patch(x, z, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), z + h * u)


coal = metal("Soot", (0.007, 0.005, 0.003), 0.09, 0.714)
gold = metal("Silted brass", (0.236, 0.162, 0.071), 0.67)
sage = metal("Bog olive", (0.071, 0.074, 0.014), 0.088, 0.511)
wax = metal("Moth tallow", (0.282, 0.251, 0.116), 0.183, 0.269)
mud = metal("Drowned alder", (0.047, 0.032, 0.018), 0.147, 0.486)
fire = metal("Wick", (0.293, 0.379, 0.047), 0.11, 0.236)
node = fire.node_tree.nodes["Principled BSDF"]
node.inputs["Emission Color"].default_value = (0.43, 0.79, 0.096, 1)
node.inputs["Emission Strength"].default_value = 1.59

pelvis = P(278, 4, 414)
chest = P(273, -3, 361)
neck = P(263, -26, 220)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "pelvis":
        bones.remove(b)
bones["pelvis"].head = pelvis
bones["pelvis"].tail = pelvis + Z * 0.117


def joint(n, a, b, parent=None):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


joint("chest", chest, neck, "pelvis")
joint("Head", neck, P(271, -32, 67), "chest")
joint("pool", P(282, -57, 387), P(303, -103, 464), "pelvis")
arms = {}
legs = {}
for s, (a, k, h, end) in enumerate(
    [
        [(183, -13, 212), (122, -56, 331), (79, -127, 441), (67, -139, 501)],
        [(311, 11, 230), (352, -38, 329), (429, -137, 347), (461, -165, 323)],
    ]
):
    a, k, h, end = map(lambda p: P(*p), (a, k, h, end))
    n = "arm." + str(s)
    arms[n] = (a, k, h, end)
    joint(n + ".0", a, k, "chest")
    joint(n + ".1", k, h, n + ".0")
    joint(n + ".2", h, end, n + ".1")
    joint(n + ".3", end, end + (end - h) * 0.62, n + ".2")
for s, line in enumerate(
    [
        [(238, -6, 425), (254, -68, 585), (209, 37, 729), (208, -31, 842)],
        [(310, 13, 425), (369, -43, 558), (333, 47, 722), (362, -27, 836)],
    ]
):
    n = "leg." + str(s)
    a, k, h, end = [P(*p) for p in line]
    legs[n] = (a, k, h, end)
    joint(n, a, k, "pelvis")
    joint(n + ".Lower", k, h, n)
    joint(n + ".Foot", h, end, n + ".Lower")
for s, n in [(-1, "mask.left"), (1, "mask.right")]:
    joint(n, P(268 + s * 45, -27, 123), P(268 + s * 41, -28, 81), "Head")
bulbs = {}
for i, (x, y, z, r) in enumerate(
    ((469, -112, 147, 16), (460, -162, 221, 17), (421, -178, 285, 13)), 1
):
    c = P(x, y, z)
    n = "wisp." + str(i)
    bulbs[n] = (c, r * unit)
    joint(n, c, c + X * 0.039)
    joint(n + ".Silk", c - X * 0.053, c - X * 0.201, n)
hems = []
for i in range(11):
    angle = -1.926 + 3.852 * i / 10
    origin = P(275 + 58 * sin(angle), 7 + 59 * cos(angle), 361)
    n = "hem." + str(i)
    hems.append((n, angle, origin))
    joint(n, origin, origin - Z * 0.451, "pelvis")
    joint(n + ".tip", origin - Z * 0.451, origin - Z * 0.964, n)
seeds = []
for i, (arm, x, z, length, r) in enumerate(
    [
        (0, 129, 317, 123, 14),
        (0, 175, 245, 82, 10),
        (1, 398, 348, 87, 10),
        (1, 422, 351, 141, 16),
        (1, 448, 337, 89, 13),
    ]
):
    parent = "arm.%s.%s" % (arm, 0 if i == 1 else 2 if i == 4 else 1)
    anchor = P(x, (-53, -21, -109, -132, -155)[i], z)
    n = "Seed." + str(i)
    seeds.append((n, anchor, r * unit, length * unit, arm))
    joint(n, anchor, anchor - Z * (length * unit), parent)
bpy.ops.object.mode_set(mode="OBJECT")
body = group("pelvis")
rib = group("chest")
skull = group("Head")


# Bundled river reeds with splintered lengths and double windings.
def bundle(a, b, r, w, source, joints=(0.158, 0.859), fibres=7):
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def strand(t, v):
        theta = tau * v + 0.331 * sin(5 * t)
        width = r * (
            0.906
            + 0.106 * cos(8 * t + v)
            + 0.066 * sin(5 * theta)
            + 0.059 * cos(11 * theta)
        )
        return a.lerp(b, t) + width * (cos(theta) * x + sin(theta) * y)

    tube(
        lambda t: a.lerp(b, t),
        lambda t: r * (0.868 + 0.071 * sin(5 * t)),
        w,
        front,
        13,
        11,
        source,
    )
    for j in range(fibres):
        v = (j + rng.uniform(-0.15, 0.15)) / fibres
        tube(
            lambda t: strand(t, v),
            r * rng.uniform(0.112, 0.231),
            w,
            rng.choice([peat, mud, hemp, front]),
            8,
            5,
            source,
        )
    for t in joints:
        for z in (-0.011, 0.023):
            tube(
                lambda v: strand(t + z + 0.019 * cos(tau * v), v),
                0.0068,
                w,
                hemp if z > 0 else peat,
                16,
                5,
            )


# Reed cage around the ribcage. The stream of wet weeds which feeds
# the basin follows both chest and hips under the flared shoulder caps.
profile = [
    (277, 2, 448, 59, 46),
    (277, 3, 392, 72, 61),
    (268, 0, 322, 61, 52),
    (256, -6, 250, 75, 56),
    (249, -2, 208, 62, 45),
    (264, -23, 174, 28, 32),
]


def torso(t, a):
    x, y, z, r, h = [smooth(row, 5 * t) for row in zip(*profile)]
    return P(x + r * sin(a), y - h * cos(a), z), mix(
        "pelvis", "chest", ease((t - 0.138) * 2.36)
    )


def chestnut(t, v):
    p, w = torso(t, tau * v)
    return p, w, uv(260 + 48 * sin(tau * v), 418 - 206 * t)


grid(45, 43, chestnut, front)
for i in range(32):
    a = tau * i / 32
    tube(
        lambda t: torso(t, a + 0.204 * sin(9 * t + i))[0],
        lambda t: 0.006 + 0.007 * sin(pi * t),
        lambda t: torso(t, a)[1],
        rng.choice([hemp, moss, mud, peat, front]),
        19,
        5,
        patch(236, 236, 10, 139),
    )
for j in range(17):
    x = rng.uniform(-31, 31)
    line = [
        P(265 + x * 0.52, -51, 203),
        P(269 + x, -78, 281),
        P(292 + x, -96, 372),
        P(305 + x, -103, 414),
    ]

    def vine(t):
        return smooth(line, 3 * t) + V(
            (0.016 * sin(19 * t + j), 0.013 * sin(17 * t + j), 0.003 * sin(31 * t + j))
        )

    def leaf_weight(t):
        return mix("chest", "pool", ease((t - 0.46) * 2.04))

    tube(
        vine,
        lambda t: 0.004 + 0.006 * sin(pi * t),
        leaf_weight,
        rng.choice([moss, sage, peat, front]),
        24,
        5,
        patch(280, 216, 15, 154),
    )
    for k in range(5):
        t = 0.151 + k * 0.142
        p = vine(t)
        oval(
            p,
            X * 0.007,
            Y * 0.006,
            Z * 0.014,
            glow if j % 7 == 0 and k == 2 else sage,
            leaf_weight(t),
            7,
            4,
        )
# The two rigid shutters expose an inner vertical lamp. Nails, fraying
# peg ends and the crown binding all part with their respective halves.
oval(P(268, -29, 117), X * 0.131, Y * 0.126, Z * 0.232, coal, skull, 32, 23)
oval(P(269, -63, 119), X * 0.064, Y * 0.037, Z * 0.142, glow, skull, 27, 19)
oval(P(269, -72, 119), X * 0.013, Y * 0.011, Z * 0.134, fire, skull, 17, 15)
# Frayed filaments lining the inside of the mask make the opened cavity
# a continuation of the weeds running down the sternum.
for s in (-1, 1):
    for j in range(6):

        def splint(t):
            rise = sin(pi * t)
            x = 268 + s * (2 + rise * (22 + 3.4 * j) + 2.1 * sin(10 * t + 1.8 * j))
            depth = -44 - (26 - j * 2) * rise - 2 * sin(19 * t + j)
            return P(x, depth, 59 + 126 * t)

        tube(splint, 0.0046, skull, (sage, mud, moss, peat)[j % 4], 17, 5)
        for m in range(3):
            p = splint(0.171 + 0.212 * m + 0.022 * j)
            q = p + V((-0.021 * s, -0.008, 0.019))
            tube(
                lambda t: p.lerp(q, t),
                lambda t: 0.0051 * (1 - 0.951 * t),
                skull,
                gold if m == 1 else moss,
                5,
                4,
            )
    for j in range(6):
        t = j / 5
        p = P(268 + s * (6 + 18 * sin(pi * t)), -66, 67 + 107 * t)
        oval(
            p,
            X * 0.005,
            Y * 0.007,
            Z * 0.009,
            fire if j % 3 == 1 else sage,
            skull,
            8,
            5,
        )
helmet = [
    (266, -19, 39, 8, 12),
    (268, -24, 61, 39, 43),
    (269, -28, 102, 53, 59),
    (268, -29, 137, 49, 54),
    (265, -29, 175, 36, 43),
    (263, -31, 212, 24, 35),
    (267, -32, 228, 16, 22),
]
for s, n in ((-1, "mask.left"), (1, "mask.right")):
    for rear in (False, True):
        w = skull if rear else group(n)

        def shutter(t, v):
            x, y, z, r, h = [smooth(row, 6 * t) for row in zip(*helmet)]
            a = 1.607 + v * 1.578 if rear else 0.079 + v * 1.624
            a += 0.023 * cos(t * 21 + s) * sin(pi * v)
            p = P(x + s * r * sin(a), y - h * cos(a), z)
            p += (X * s * sin(a) - Y * cos(a)) * 0.004 * sin(29 * a + 3 * t)
            return p, w, uv(267 + s * (r * 0.77 * sin(a) + 7), z + 3 * cos(3 * a))

        grid(38, 19, shutter, front, s > 0)
        for j in range(12):
            v = (j + 0.41) / 12
            tube(
                lambda t: shutter(t, v + 0.029 * sin(12 * t + j))[0],
                lambda t: 0.003 + 0.002 * sin(pi * t),
                w,
                rng.choice([peat, mud, pale, hemp, front]),
                22,
                4,
                patch(250, 52, 8, 126),
            )
        for j in range(5):
            t = (0.031, 0.136, 0.197, 0.724, 0.839)[j]
            tube(
                lambda v: shutter(t + 0.047 * sin(v * 3 + j), v)[0],
                0.006 if j == 1 else 0.0037,
                w,
                hemp if j % 2 else peat,
                19,
                5,
            )
        for j in range(18):
            t = rng.uniform(0.055, 0.89)
            v = rng.uniform(0.074, 0.96)
            p = shutter(t, v)[0]
            d = (p - P(266, -21, 134)).normalized()
            q = p + d * rng.uniform(0.017, 0.048) + Z * 0.019
            tube(
                lambda u: p.lerp(q, u),
                lambda u: 0.0064 * (1 - 0.966 * u),
                w,
                hemp,
                4,
                5,
            )
        if rear:
            continue
        tube(lambda t: shutter(t, 0.005)[0], 0.008, w, peat, 33, 6)
        for i in range(17):
            p = shutter(0.11 + 0.049 * i, 0.016)[0]
            q = p - s * X * 0.016 - Y * 0.006 + Z * 0.009
            tube(
                lambda t: p.lerp(q, t) + Z * 0.006 * sin(t * pi),
                lambda t: 0.005 * (1 - 0.871 * t),
                w,
                gold if i % 3 == 0 else sage,
                6,
                4,
            )
            if i % 2:
                oval(p, X * 0.006, Y * 0.006, Z * 0.007, gold, w, 8, 6)

# Layered bark pauldrons on shoulder and back, tips torn and split.
for s in (-1, 1):
    for j in range(14):
        x, y, z = (224, 0, 172) if s < 0 else (283, 6, 184)
        a = -1.17 + 0.182 * j
        start = P(x, y, z + 8 * sin(2 * j))
        end = P(
            x + s * (53 + 33 * cos(a) + 13 * sin(j)) * (1 if s < 0 else 0.76),
            y + 69 * sin(a),
            z + 65 + 16 * cos(j),
        )
        across = V((-s * sin(a), cos(a), 0))

        def petal(t, v):
            k = 2 * v - 1
            p = start.lerp(end, t) + Z * (0.083 * sin(pi * t) - 0.019 * abs(k))
            p += across * (0.022 + 0.047 * sin(t * pi)) * (1 - 0.92 * t**5) * k
            return p, rib, uv(201 - 44 * t + 11 * k, 169 + 38 * t + 5 * k)

        grid(10, 6, petal, front, s < 0)
        tube(lambda t: petal(t, 0.52)[0], 0.004, rib, peat, 10, 4)
        tube(lambda t: petal(t, 0.951)[0], 0.0027, rib, hemp, 10, 4)
for j in range(10):
    start = P(258 + 6 * sin(j), 49, 210 + j * 13)
    for s in (-1, 1):
        far = P(266 + s * (34 + 24 * sin(j * 0.36)), 36, 248 + j * 13)
        tube(
            lambda t: start.lerp(far, t) + Y * 0.033 * sin(t * pi),
            lambda t: 0.012 * (1 - 0.93 * t),
            rib,
            hemp if j % 3 else moss,
            12,
            5,
        )
    oval(
        start, X * 0.028, Y * 0.027, Z * 0.031, gold if j % 3 == 0 else pod, rib, 11, 8
    )

# Hanging fronds bow out at the knee and overlap around the back.
for j, (n, a, start) in enumerate(hems):
    # The mantle covers the skirt roots and crosses under the ribs.
    def stole(t, v):
        k = 2 * v - 1
        angle = a + 0.301 * k + 0.092 * sin(t * 5)
        r = 46 + 49 * t
        h = 47 + 77 * t
        x = 254 + 21 * t + r * sin(angle)
        y = 6 + h * cos(angle)
        z = 253 + 147 * t - 23 * abs(k) * t * t + 13 * sin(17 * v) * t**4
        return (
            P(x, y, z),
            mix("chest", n, ease(t * 1.37)),
            uv(212 - 35 * t + 14 * k, 265 + 97 * t),
        )

    grid(14, 8, stole, front, True)
    for k in (0.046, 0.461, 0.893):
        tube(
            lambda t: stole(t, k)[0],
            0.006,
            lambda t: stole(t, k)[1],
            hemp if k < 0.4 else peat,
            13,
            4,
        )

    def skirt(t, v):
        k = 2 * v - 1
        angle = a + 0.272 * k + 0.064 * sin(8 * t + j)
        r = 62 + 111 * t + 14 * sin(t * 8 + j) - 26 * t**5
        h = 78 + 63 * t + 12 * sin(j + t * 4)
        z = 332 + (411 + 35 * sin(j * 5)) * t - 26 * abs(k) * t * t
        end = P(275 + r * sin(angle), 13 + h * cos(angle), z)
        end.z += 0.027 * t * t * sin(v * 17 + 4 * t)
        d = max(0, 1 - t**6)
        if d < 1:
            end.x -= unit * 0.26 * k * r * cos(a) * (1 - d)
            end.y += unit * 0.26 * k * h * sin(a) * (1 - d)
        return (
            end,
            mix(n, n + ".tip", ease((t - 0.284) * 3)),
            uv(219 - 91 * t + 10 * k, 338 + 334 * t - 15 * k),
        )

    grid(24, 9, skirt, front, True)
    for k in range(7):
        v = (k + 0.42) / 7
        tube(
            lambda t: skirt(t, v + 0.034 * sin(t * 16 + k))[0],
            lambda t: 0.008 * (1 - 0.927 * t),
            lambda t: skirt(t, v)[1],
            rng.choice([moss, hemp, mud, peat, front]),
            19,
            4,
            patch(205, 381, 9, 163),
        )
    for k in range(3):
        u = rng.uniform(0.24, 0.78)
        p, w, _ = skirt(u, 0.857)
        d = V((sin(a), cos(a), -2.29))
        tube(
            lambda t: p + d * 0.089 * t,
            lambda t: 0.018 * (1 - 0.978 * t),
            w,
            mud if k % 2 else pod,
            6,
            6,
        )

for n, (a, k, h, end) in legs.items():
    for i, (p, q, part) in enumerate(((a, k, n), (k, h, n + ".Lower"))):
        w = group(part)
        bundle(
            p,
            q,
            0.073 if i == 0 else 0.062,
            w,
            patch(242 if i == 0 else 219, 499 if i == 0 else 603, 11, 76),
            (0.093, 0.613, 0.827),
            10,
        )
        oval(p, X * 0.081, Y * 0.077, Z * 0.081, front, w, 14, 11, uv(249, 558))
    w = group(n + ".Foot")
    oval(h, X * 0.054, Y * 0.052, Z * 0.064, mud, w)
    # Five splayed weight bearing roots with flattened knuckles.
    s = 1 if n.endswith(".1") else -1
    for j in range(5):
        f = (j - 2) / 2
        toe = end + V(
            (
                f * 0.103 + 0.017 * s + 0.011 * sin(7 * j),
                0.213 * abs(f) + 0.021 * cos(5 * j),
                0,
            )
        )
        toe.z = 0.006
        middle = h.lerp(toe, 0.506) + Z * 0.033
        line = [
            h,
            middle + X * 0.016 * sin(4 * j),
            toe.lerp(middle, 0.171) + Z * 0.026,
            toe,
        ]
        tube(
            lambda t: smooth(line, t * 3),
            lambda t: 0.027 * (1 - 0.881 * t),
            w,
            front,
            18,
            9,
            patch(207, 730, 8, 77),
        )
        oval(middle, X * 0.024, Y * 0.024, Z * 0.025, peat, w, 9, 6)
        oval(toe, X * 0.007, Y * 0.008, Z * 0.006, mud, w, 9, 6)
    bundle(
        h + Z * 0.054, h - Z * 0.088, 0.047, w, patch(204, 704, 9, 45), (0.33, 0.66), 5
    )

for n, (a, k, h, end) in arms.items():
    for i, (p, q, part) in enumerate(
        ((a, k, n + ".0"), (k, h, n + ".1"), (h, end, n + ".2"))
    ):
        w = group(part)
        bundle(
            p,
            q,
            (0.055, 0.044, 0.031)[i],
            w,
            patch(145 if i == 0 else 111, 257 if i == 0 else 343, 8, 53),
            (0.117, 0.29, 0.911),
        )
        oval(p, X * 0.052, Y * 0.049, Z * 0.054, front, w, 12, 8, uv(136, 315))
    for i in range(4):
        f = i - 1.5
        if n == "arm.0":
            line = [
                h,
                P(73 + f * 8, -147, 477),
                P(61 + 13 * i, -163 - 14 * i, 513),
                P(57 + 16 * i, -164 - 11 * i, 544 - 12 * i),
                P(69 + 13 * i, -159 - 10 * i, 565 - 18 * i),
            ]
        else:
            line = [
                h,
                P(455 + 5 * f, -156 - 9 * f, 334),
                P(447 + 15 * i, -175 - 8 * i, 326 - 5 * i),
                P(448 + 18 * i, -184 - 7 * i, 305 - 6 * i),
                P(439 + 23 * i, -192 - 5 * i, 287 - 9 * i),
            ]

        def finger(t):
            return mix(n + ".2", n + ".3", ease((t - 0.231) * 3.5))

        tube(
            lambda t: smooth(line, t * 4),
            lambda t: 0.019 * (1 - 0.964 * t**3),
            finger,
            front,
            17,
            8,
            patch(459, 307, 6, 17),
        )
        for t in (0.47, 0.72):
            p = smooth(line, t * 4)
            oval(p, X * 0.016, Y * 0.016, Z * 0.017, hemp, finger(t), 8, 5)

# Cradle suspended from crossed bindings, including its visible well.
basin = P(298, -99, 395)
w = group("pool")


def bowl(t, v):
    a = tau * v
    r = 0.161 * (1 - 0.737 * t**2)
    return (
        basin + V((r * cos(a), r * sin(a), -0.224 * t)),
        w,
        uv(298 + 41 * cos(a), 406 + 47 * t),
    )


grid(14, 39, bowl, front, True)
oval(basin - Z * 0.005, X * 0.161, Y * 0.161, Z * 0.024, coal, w, 28, 10)
oval(basin + Z * 0.008, X * 0.123, Y * 0.123, Z * 0.021, glow, w, 24, 10)
for i in range(3):
    tube(
        lambda t: bowl(0.016, t)[0] + Z * 0.009 * sin(97 * t + i * 2),
        0.009,
        w,
        hemp if i else pale,
        79,
        5,
    )
for i in range(8):
    v = i / 8
    tube(lambda t: bowl(t, v + 0.008 * sin(t * 13))[0], 0.008, w, hemp, 15, 5)
    if i % 2:
        continue
    p = bowl(0, v)[0]
    q = chest + X * 0.123 * cos(tau * v)
    tube(
        lambda t: p.lerp(q, t) - Z * 0.031 * sin(t * pi),
        0.006,
        lambda t: mix("pool", "chest", t),
        peat,
        10,
        5,
    )
oval(basin - Z * 0.216, X * 0.062, Y * 0.061, Z * 0.032, mud, w)

for n, anchor, r, length, arm in seeds:
    w = group(n)
    center = anchor - Z * length
    tube(lambda t: anchor.lerp(center, t), 0.004, w, hemp, 8, 5)
    oval(center, X * r, Y * r, Z * r * 1.53, front, w, 14, 11, uv(423, 492))
    for i in range(7):
        a = tau * i / 7
        tube(
            lambda t: center
            + r * V((cos(a) * sin(t * pi), sin(a) * sin(t * pi), 1.812 * cos(pi * t))),
            0.004,
            w,
            peat,
            11,
            4,
        )
    oval(center + Z * r * 1.53, X * r * 0.48, Y * r * 0.48, Z * r * 0.42, gold, w, 9, 6)
    tube(
        lambda t: center - Z * r * (1.36 + 1.04 * t),
        lambda t: r * 0.32 * (1 - 0.956 * t),
        w,
        hemp,
        6,
        5,
    )
for n, (c, r) in bulbs.items():
    w = group(n)
    oval(c, X * r, Y * r, Z * r, glow, w, 19, 12)
    for j in range(5):
        tube(
            lambda t: c
            + r
            * V((0.74 - 1.43 * t, 0.746 * sin(tau * j / 5), 0.714 * cos(tau * j / 5))),
            lambda t: 0.008 * (1 - 0.967 * t),
            w,
            wax,
            9,
            5,
        )
    for s in (-1, 1):
        spot = c + r * V((0.421 * s, -0.852, 0.214))
        oval(spot, X * r * 0.259, Y * r * 0.212, Z * r * 0.292, coal, w, 10, 7)
        oval(
            spot - Y * r * 0.173 + Z * r * 0.057,
            X * r * 0.079,
            Y * r * 0.079,
            Z * r * 0.079,
            fire,
            w,
            7,
            5,
        )
    for j in range(5):
        a = tau * j / 5
        trail = [
            c + r * (Z * cos(a) + Y * sin(a)) * 0.882,
            c + r * V((-1.6, sin(a) * 0.72, -0.391 + cos(a) * 0.81)),
            c
            + r * V((-4.04 + sin(a) * 0.898, sin(a) * 1.136, -1.183 + cos(a) * 0.818)),
            c
            + r
            * V((-5.968 + 0.793 * sin(2 * a), sin(a) * 1.52, -4.137 + cos(a) * 0.917)),
        ]
        tube(
            lambda t: smooth(trail, 3 * t) + Z * r * 0.193 * sin(11 * t + j) * t,
            lambda t: r * 0.158 * (1 - 0.938 * t),
            lambda t: mix(n, n + ".Silk", ease(t * 2.16)),
            sage if j % 2 else glow,
            17,
            6,
        )
mesh = bpy.data.meshes.new("Sedge and cradle")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Marshlight Midwife · Dunmire", mesh)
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
actor.modifiers.new("Cradle", "ARMATURE").object = rig

# Deliver Marshlight. The mask opens before the bulbs sweep down to the
# blackwater. Each fibre follows the turn of its own seed or light.
counts = (96, 36, 72, 19, 72, 54)


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    move = float(name == "Move")
    sway = idle * sin(p)
    stride = move * sin(p)
    rise = beat("Attack", 0.022, 0.292, 0.348, 0.511)
    firelight = beat("Attack", 0.071, 0.363, 0.524, 0.827)
    cast = beat("Attack", 0.356, 0.515, 0.599, 0.935)
    knock = beat("Hit", 0.0, 0.21, 0.236, 0.779)
    recover = beat("Hit", 0.212, 0.516, 0.541, 1)
    praise = beat("Victory", 0.03, 0.397)
    choir = beat("Victory", 0.282, 0.586)
    sag = beat("Yield", 0.037, 0.546)
    drop = beat("Yield", 0.242, 0.912)
    drift = V(
        (
            0.017 * sway
            + 0.025 * stride
            - 0.041 * rise
            + 0.016 * cast
            - 0.049 * knock
            + 0.027 * sag,
            -0.021 * sway + 0.064 * rise - 0.129 * cast + 0.087 * knock + 0.013 * drop,
            0.016 * sway
            + 0.023 * move * sin(2 * p)
            - 0.013 * move
            + 0.026 * rise
            - 0.052 * cast
            - 0.045 * knock
            + 0.037 * praise
            - 0.127 * sag,
        )
    )
    yaw = (
        0.033 * sway
        + 0.096 * stride
        - 0.12 * rise
        + 0.218 * cast
        - 0.187 * knock
        + 0.112 * drop
    )
    rootmotion = Q(Z, yaw) @ Q(Y, 0.021 * sway + 0.029 * stride - 0.046 * knock)
    key("pelvis", rootmotion, drift)
    for n, (a, k, h, end) in legs.items():
        s = 1 if n == "leg.1" else -1
        lift = move * max(0, s * sin(p)) ** 2
        offset = V((s * 0.024 * lift, 0.133 * s * move * cos(p), 0.116 * lift))

        def solve(part, q):
            key(part, q @ rootmotion.inverted() if part.endswith(".Foot") else q)

        plant(
            legs,
            solve,
            n,
            rootmotion.inverted() @ (h + offset - pelvis - drift) + pelvis - h,
        )
    spine = (
        Q(
            Z,
            0.072 * sway
            - 0.13 * stride
            - 0.093 * rise
            + 0.129 * cast
            + 0.095 * recover
            - 0.184 * drop,
        )
        @ Q(
            X,
            0.027 * sway
            + 0.061 * move
            + 0.164 * rise
            - 0.255 * cast
            + 0.239 * knock
            - 0.142 * recover
            + 0.167 * praise
            - 0.529 * drop,
        )
        @ Q(Y, 0.039 * sway - 0.102 * knock + 0.107 * drop)
    )
    key("chest", spine)
    key(
        "Head",
        Q(
            Z,
            0.151 * sway
            + 0.063 * stride
            + 0.204 * rise
            - 0.249 * cast
            + 0.174 * knock
            + 0.274 * drop,
        )
        @ Q(
            X,
            -0.068 * sway
            + 0.189 * rise
            + 0.135 * cast
            + 0.208 * knock
            - 0.174 * recover
            + 0.249 * choir
            - 0.361 * sag,
        )
        @ Q(Y, 0.053 * idle * cos(p) - 0.109 * rise + 0.201 * knock - 0.114 * drop),
    )
    gape = (
        0.022 * idle * (1 - cos(p))
        + 0.017 * move * (1 - cos(2 * p))
        + 0.699 * firelight
        + 0.243 * knock
        + 0.487 * choir
        + 0.132 * (sag - drop)
    )
    for s, n in ((-1, "mask.left"), (1, "mask.right")):
        key(n, Q(Z, s * gape))
    key(
        "pool",
        Q(
            X,
            0.032 * sway
            + 0.059 * move * sin(2 * p)
            - 0.161 * rise
            + 0.182 * cast
            + 0.08 * knock
            + 0.167 * drop,
        ),
    )
    for j, (n, angle, start) in enumerate(hems):
        flutter = move * sin(p + 0.326 * j)
        curl = (
            0.013 * idle * sin(p + 0.482 * j)
            + 0.061 * flutter
            + 0.049 * rise
            - 0.081 * cast
            + 0.105 * knock
            + 0.082 * praise
            + 0.142 * drop
        )
        spread = (
            0.096 * move + 0.091 * cast + 0.083 * knock + 0.09 * praise + 0.287 * drop
        )
        key(
            n,
            Q(X, curl + spread * cos(angle))
            @ Q(Y, -spread * sin(angle) + 0.038 * stride)
            @ Q(Z, -0.68 * yaw),
        )
        key(
            n + ".tip",
            Q(
                X,
                0.059 * flutter
                + 0.029 * sway
                + 0.063 * cast
                - 0.137 * knock
                + 0.067 * drop,
            )
            @ Q(Y, -0.096 * stride + 0.049 * sway - 0.083 * rise),
        )

    moving = {}
    for i, n in enumerate(arms):
        s = 2 * i - 1
        swing = s * (0.303 * stride + 0.06 * sway)
        if i:
            upper = Q(
                Y, -0.167 * rise + 0.281 * knock - 0.234 * praise + 0.084 * drop
            ) @ Q(
                X,
                swing
                - 0.491 * rise
                - 0.314 * cast
                + 0.114 * recover
                - 0.679 * praise
                + 0.141 * sag,
            )
            elbow = Q(
                Z,
                -0.331 * rise
                - 0.419 * cast
                + 0.329 * knock
                + 0.423 * praise
                - 0.219 * drop,
            ) @ Q(
                X,
                0.082 * sway
                + 0.134 * stride
                + 0.387 * rise
                - 0.195 * cast
                + 0.338 * praise
                - 0.361 * drop,
            )
            wrist = Q(
                X,
                0.106 * sway
                - 0.081 * stride
                + 0.307 * rise
                - 0.426 * cast
                + 0.288 * knock
                + 0.458 * praise
                - 0.249 * drop,
            )
        else:
            upper = Q(
                Y,
                0.13 * move
                + 0.224 * rise
                + 0.594 * cast
                + 0.259 * knock
                + 0.812 * praise
                - 0.053 * drop,
            ) @ Q(X, swing - 0.205 * rise + 0.228 * cast + 0.291 * knock + 0.159 * drop)
            elbow = Q(
                X,
                -0.072 * sway
                - 0.17 * move
                - 0.493 * rise
                - 0.262 * cast
                + 0.134 * knock
                - 0.697 * praise
                + 0.263 * drop,
            )
            wrist = Q(
                Y,
                0.133 * sway
                + 0.174 * stride
                - 0.441 * rise
                + 0.348 * cast
                + 0.146 * knock
                + 0.26 * praise
                - 0.084 * sag,
            )
        world = rootmotion @ spine
        for j, q in enumerate(
            (
                upper,
                elbow,
                wrist,
                Q(
                    X,
                    0.143 * sway
                    + 0.083 * move
                    + 0.451 * rise
                    - 0.251 * cast
                    + 0.19 * knock
                    + 0.314 * drop,
                ),
            )
        ):
            world = world @ q
            moving[n + "." + str(j)] = world
            key(n + "." + str(j), q)
    for i, (n, anchor, r, length, arm) in enumerate(seeds):
        frame = moving[rig.data.bones[n].parent.name]
        swing = (
            0.083 * idle * sin(p + 0.371 * i)
            + 0.25 * move * sin(p + 0.482 * i)
            + 0.281 * rise
            - 0.599 * cast
            + 0.516 * knock
            - 0.143 * recover
            + 0.179 * choir
            - 0.243 * sag
        )
        key(n, frame.inverted() @ Q(X, swing) @ Q(Y, 0.382 * swing + 0.117 * cast))
    for j, (n, (c, r)) in enumerate(bulbs.items()):
        k = j - 1
        tick = p + 1.842 * j
        driftlight = V(
            (
                0.059 * idle * sin(tick) + 0.068 * move * cos(tick),
                0.062 * idle * cos(tick) + 0.09 * move * sin(tick),
                0.065 * idle * sin(2 * p + j) + 0.047 * move * cos(tick),
            )
        )
        gather = beat("Attack", 0.047 + 0.049 * j, 0.331 + 0.024 * j, 0.397, 0.563)
        aim = beat("Attack", 0.362 + 0.013 * j, 40 / 72, 0.582, 0.913 + 0.028 * j)
        target = V((k * 0.392, -2.478 + 0.078 * abs(k), 1.281 - 0.186 * k))
        pool_point = basin + V((0.114 * k, -0.055 - 0.047 * j, 0.092 + 0.077 * j))
        spot = c + driftlight
        spot = spot.lerp(pool_point, gather)
        spot = spot.lerp(target, aim)
        spot.z += 0.159 * sin(pi * aim)
        spot.x += k * 0.129 * sin(pi * aim)
        spot += V((k * 0.319 * knock, 0.231 * knock, 0.241 * knock - 0.121 * recover))
        spot = spot.lerp(
            V(
                (
                    k * 0.394,
                    -0.099 + 0.172 * cos(tick),
                    2.781 - 0.136 * k * k + 0.088 * sin(tick),
                )
            ),
            choir,
        )
        spot = spot.lerp(V((k * 0.241, -0.591 + 0.173 * k, 0.106 + 0.071 * j)), drop)
        key(
            n,
            Q(Z, -1.317 * aim + 0.391 * knock + 0.191 * choir - 0.32 * drop)
            @ Q(Y, 0.099 * sin(tick) * (idle + move) + 0.334 * aim + 0.42 * drop),
            spot - c,
        )
        key(
            n + ".Silk",
            Q(
                Y,
                0.211 * cos(tick) * (idle + move)
                + 0.411 * gather
                - 0.341 * aim
                + 0.314 * knock
                + 0.313 * choir
                + 0.328 * drop,
            ),
        )


bake(rig, counts, pose)
