"""Standing Stone Walker. Broken slabs held together by a black root system."""

from pathlib import Path
from math import pi, tau, cos, sin
import bpy, sys, random

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from stride import plant
from portrait import portrait, material, finish
from measured import paint, uv

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Standing Stone Walker"]
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 26725
bpy.data.objects.remove(scan, do_unlink=True)
rng = random.Random(1047)
r = rng.uniform
brush = portrait(rig)
stone = paint("Graven grit", folder / "march-concepts/standing_stone_walker.webp")
slate = paint(
    "Shaded shale", folder / "march-back-paintings/standing_stone_walker-rear.webp"
)
char = material("Black birch", (0.024, 0.014, 0.011))
bark = material("Peeled roots", (0.076, 0.044, 0.027))
ochre = material("Amber scale", (0.372, 0.23, 0.038))
sage = material("Crustose lichen", (0.227, 0.239, 0.15))
fissure = material("Split flint", (0.019, 0.013, 0.007))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(n, a, b, parent):
    j = bones.get(n) or bones.new(n)
    j.use_connect = False
    j.head = a
    j.tail = b
    if parent:
        j.parent = bones[parent]


hip = V((0, 0.018, 0.799))
chest = V((-0.047, 0, 1.401))
joint("Root", hip, hip + Z * 0.129, None)
joint("Spine", hip, chest, "Root")
joint("Head", chest, (0.076, -0.117, 1.771), "Spine")
legs = {}
arms = {}
for s in (-1, 1):
    t = "." + str(s)
    a = V((s * 0.082, 0.014, 0.811))
    k = V((s * 0.138, -0.141, 0.451))
    h = V((s * 0.133, 0.056 + s * 0.064, 0.082))
    legs["Hind" + t] = (a, k, h, h - Y * 0.152)
    joint("Hind" + t, a, k, "Root")
    joint("Hind" + t + ".Lower", k, h, "Hind" + t)
    joint("Hind" + t + ".Foot", h, h - Y * 0.152, "Hind" + t + ".Lower")
    a = V((s * 0.242 - 0.049, 0.006, 1.302 - s * 0.059))
    k = V((s * 0.361 - 0.041, 0.069, 0.992 - s * 0.064))
    h = V((s * 0.398 - 0.047, -0.114, 0.667 - s * 0.055))
    arms[s] = (a, k, h)
    joint("Arm" + t, a, k, "Spine")
    joint("Forearm" + t, k, h, "Arm" + t)
    joint("Hand" + t, h, h - Z * 0.232, "Forearm" + t)
    joint("Digits" + t, h - Z * 0.141, h - Z * 0.3, "Hand" + t)
    joint("Vine" + t, a, a - Z * 0.283, "Arm" + t)
for i in range(12):
    joint("Bramble." + str(i), (0, 0, 0), (0, 0, 0.32), None)
bpy.ops.object.mode_set(mode="OBJECT")


def tendril(line, radius, mat=char, n=17, end=0.0011):
    taper = lambda t: radius * (1 - t) ** 1.27 + end
    if not brush.bone.startswith("Bramble.") and radius < 0.005:
        fibres(line, taper, mat, max(6, n - 3))
    else:
        brush.tube("Rootlet", line, taper, mat, n)


def cord(a, b, rad, twist=1.2, count=5):
    d = b - a
    x = d.orthogonal().normalized()
    y = d.normalized().cross(x)
    for j in range(count):
        phase = tau * j / count

        def coil(t):
            u = phase + tau * t * twist + 0.168 * sin(13 * t + phase)
            return (
                a
                + t * d
                + (x * cos(u) + y * sin(u))
                * rad
                * (0.82 + 0.25 * sin(pi * t) + 0.054 * sin(14 * t))
            )

        tendril(coil, r(0.004, 0.011), char if j % 2 else bark, 27, 0.004)
        for i in range(4):
            t = r(0.07, 0.93)
            p = coil(t)
            delta = (p - a - t * d) * 0.51 - Z * r(0.036, 0.122)
            tendril(lambda u: p + delta * u + X * 0.01 * sin(12 * u), 0.004, char, 10)


def slab(a, b, w, d, patch=(0.519, 0.228), painted=stone, taper=0.73, lichen=7):
    # A shared radial fracture changes direction at the flaked end planes.
    axis = b - a
    u = axis.normalized()
    v = (Y if abs(u.y) < 0.93 else X).cross(u).normalized()
    normal = u.cross(v)
    n = 11
    phase = r(0, 1)
    radii = [r(0.8, 1.16) for i in range(n)]
    rows = [
        (0, 0.06),
        (0.063, 0.69),
        (0.22, 1),
        (0.69, 0.929),
        (0.891, taper),
        (0.982, 0.44 * taper),
        (1, 0.013),
    ]
    points = []
    for t, scale in rows:
        ring = []
        for j in range(n):
            angle = phase + tau * j / n + t * 0.273
            radius = radii[j] * scale * r(0.911, 1.065)
            ring.append(
                a
                + axis * (t + scale * (0.068 * cos(angle) + r(-0.027, 0.027)))
                + radius * (w * v * cos(angle) + d * normal * sin(angle))
            )
        points.append(ring)

    def at(x, y):
        return points[round(y * 6)][round(x * n) % n]

    o = brush.grid("Weathered fracture", at, n, 6, painted)
    for f in o.data.polygons:
        f.use_smooth = False

    # Map the usable centre of the painted face around the stone.
    def register(i):
        p = o.data.vertices[i].co - (a + b) * 0.5
        return patch[0] + 0.279 * p.dot(v) + 0.083 * p.dot(normal), 1 - patch[
            1
        ] + 0.241 * p.dot(u)

    uv(o, register)
    for i in range(lichen):
        f = rng.choice(list(o.data.polygons)[n:-n])
        center = f.center + f.normal * 0.0008
        tangent = f.normal.orthogonal().normalized()
        bit = f.normal.cross(tangent)
        for j in range(4):
            c = center + tangent * r(-0.011, 0.011) + bit * r(-0.01, 0.01)
            size = r(0.0019, 0.008)
            brush.grid(
                "Lichen",
                lambda t, y: c
                + (tangent * cos(tau * t) + bit * sin(tau * t)) * size * y
                + f.normal * (1 - y) * 0.0012,
                6,
                1,
                ochre if i % 3 else sage,
            )
    if lichen:
        scree(o, lichen + 4)
    return o


# Mineral ghosts sit on actual triangle planes. Sampling barycentric
# points avoids the floating facets that occur across a warped quad.
salt = material("Quartz", (0.43, 0.38, 0.31))
shale = material("Graphite", (0.052, 0.044, 0.041))
ash = material("Weathered shale", (0.15, 0.123, 0.103))


def mineral(o):
    rng2 = random.Random(len(o.data.vertices) * 11 + sum(ord(c) for c in o.name))
    jitter = rng2.uniform
    vs = []
    faces = []
    ids = []
    materials = [pith, ochre, salt, shale, ash, flint]
    for f in o.data.loop_triangles:
        a, b, c = [o.data.vertices[i].co.copy() for i in f.vertices]
        if f.area < 0.00016:
            continue
        for i in range(
            int(
                f.area
                * (
                    2500
                    if brush.bone == "Head"
                    else 1180 if brush.bone == "Spine" else 390
                )
            )
        ):
            p, q = jitter(0.01, 0.98), jitter(0.01, 0.98)
            if p + q > 1:
                p, q = 1 - p, 1 - q
            base = a + (b - a) * p + (c - a) * q + f.normal * 0.00042
            half = jitter(0.0011, 0.0053)
            tint = rng2.choice([0, 1, 2, 3, 4, 4, 4, 5, 5, 5])
            steps = 3 if tint in (0, 1) else 1
            u = (a - b).normalized()
            v = u.cross(f.normal)
            for k in range(steps):
                scale = half * jitter(0.65, 1.35)
                center = base + u * jitter(-0.006, 0.006) + v * jitter(-0.004, 0.004)
                start = len(vs)
                vs.extend(
                    [
                        center - u * scale * v1 + v * scale * v2
                        for v1, v2 in (
                            (1, 0.11),
                            (0.42, -0.67),
                            (-1, -0.23),
                            (-0.31, 0.89),
                        )
                    ]
                )
                faces.append(tuple(range(start, start + 4)))
                ids.append(tint)
    if not faces:
        return
    mesh = bpy.data.meshes.new("Exposed minerals")
    mesh.from_pydata(vs, [], faces)
    for m in materials:
        mesh.materials.append(m)
    for f, i in zip(mesh.polygons, ids):
        f.material_index = i
    obj = bpy.data.objects.new("Veining", mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = rig
    obj.vertex_groups.new(name=brush.bone).add(list(range(len(vs))), 1, "REPLACE")
    obj.modifiers.new("Cling to rock", "ARMATURE").object = rig


def fibres(fn, radius, tint, n=14):
    # Keep secondary bark narrow and faceted. Parallel transport avoids
    # twists when a fine strand changes tangent around an ankle.
    frames = []
    for j in range(n + 1):
        t = j / n
        tangent = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        u = (
            tangent.orthogonal().normalized()
            if j == 0
            else prev.rotation_difference(tangent) @ u
        )
        frames.append((u, u.cross(tangent)))
        prev = tangent

    def strand(t, phi):
        u, v = frames[round(t * n)]
        return fn(t) + radius(t) * (u * cos(tau * phi) + v * sin(tau * phi))

    brush.grid("Fibre", strand, n, 4, tint)


# Use a separate seed for local chips and offshoots so a new flake cannot
# change the distribution of the erupting roots in the attack.
drift = random.Random(811)
noise = drift.uniform
cork = material("Worn cambium", (0.134, 0.083, 0.046))
flint = material("Cleaved flint", (0.19, 0.149, 0.118))
sulphur = material("Sulphur lichen", (0.395, 0.224, 0.048))
pith = material("Dry scale", (0.298, 0.284, 0.21))


def path(points):
    pts = list(map(V, points))

    def at(t):
        x = max(0, min(0.999999, t)) * (len(pts) - 1)
        i = int(x)
        u = x - i
        a, b, c, d = (
            pts[max(i - 1, 0)],
            pts[i],
            pts[i + 1],
            pts[min(i + 2, len(pts) - 1)],
        )
        return b + (0.5 * u) * (
            (c - a) + u * (2 * a - 5 * b + 4 * c - d + u * (-a + 3 * b - 3 * c + d))
        )

    return at


def bough(points, rad, tail=0.0012, tint=char, split=0):
    # Raised bark ridges run with the wood. Side roots hang under gravity.
    guide = path(points)
    phase = noise(0, tau)
    size = lambda t: tail + (rad - tail) * max(0, 1 - t) ** 0.82 * (
        1 + 0.086 * sin(37 * t + phase) + 0.085 * sin(21 * t)
    )
    n = 3 * len(points) + 2
    brush.tube("Suspending root", guide, size, tint, n)
    if rad > 0.009:
        for side in (-1, 1):

            def rib(t):
                return guide(t) + (
                    X * (side * 0.49 + 0.19 * sin(15 * t + phase)) - Y * 0.76
                ) * size(t)

            fibres(
                rib, lambda t: size(t) * 0.20, cork if side == 1 else bark, n // 2 + 2
            )
    for j in range(split):
        s = (j + noise(0.16, 0.76)) / split * 0.85 + 0.056
        a = guide(s)
        sign = 1 if j % 2 else -1
        b = a + V(
            (sign * noise(0.018, 0.06), noise(-0.024, 0.021), -noise(0.015, 0.052))
        )
        c = b + V(
            (sign * noise(-0.013, 0.03), noise(-0.013, 0.021), -noise(0.042, 0.096))
        )
        d = c + V((sign * noise(-0.016, 0.033), 0, -noise(0.024, 0.081)))
        side = path([a, b, c, d])
        fibres(side, lambda t: 0.0007 + min(0.0053, size(s) * 0.58) * (1 - t), char, 9)
        spur = side(0.61)
        fibres(
            path(
                [
                    spur,
                    spur + V((-sign * 0.026, 0.004, -0.016)),
                    spur + V((-sign * 0.037, 0.008, -0.047)),
                ]
            ),
            lambda t: 0.0005 + 0.0025 * (1 - t),
            bark,
            5,
        )


def scree(o, amount):
    # Crusts sit directly on the planes, with thin dark mineral veins.
    mineral(o)
    faces = list(o.data.polygons)
    for i in range(amount):
        f = drift.choice(faces)
        if f.area < 0.00043:
            continue
        v = [o.data.vertices[j].co.copy() for j in f.vertices]
        if len(v) < 3:
            continue
        h = f.normal.copy()
        a = (v[1] - v[0]).normalized()
        b = h.cross(a)
        center = f.center + h * 0.0014
        if i % 4 == 1:
            p = [x.lerp(f.center, 0.09) + h * 0.001 for x in (v[0], v[2])]
            mid = p[0].lerp(p[1], 0.35) + a * 0.008
            fibres(
                path([p[0], mid, center - b * 0.004, p[1]]),
                lambda t: 0.0004 + 0.0027 * (1 - t),
                fissure,
                7,
            )
            continue
        for j in range(1 + i % 3):
            p = center + a * noise(-0.013, 0.015) + b * noise(-0.009, 0.012)
            size = noise(0.0025, 0.010)
            phi = noise(0, tau)

            def flake(t, u):
                angle = t * tau
                w = size * (1 + 0.24 * cos(angle * 3 + phi) + 0.085 * sin(angle * 5))
                return (
                    p
                    + (a * cos(angle) + b * 0.84 * sin(angle)) * (w * u)
                    + h * (0.0023 * (1 - u))
                )

            brush.grid(
                "Crust", flake, 6, 1, (pith, sage, sulphur, sulphur)[(i + j // 3) % 4]
            )


def plate(name, profile, depth, y0, patch, mat=stone, texture=0.22):
    # Each silhouette has its own broken points. Fold the faces around a
    # pitched ridge with irregular bevels to catch light in side view.
    pts = [V((x, y0, z)) for x, z in profile]
    c = sum(pts, V()) / len(pts)
    n = len(pts)
    ys = [noise(-0.19, 0.23) for _ in pts]
    rows = []
    for scale, off in (
        (0.018, -1.19),
        (0.58, -1),
        (0.90, -0.77),
        (1, -0.26),
        (0.914, 0.57),
        (0.64, 0.88),
        (0.02, 1.08),
    ):
        rows.append(
            [
                c
                + (p - c) * (scale * noise(0.961, 1.031))
                + Y * (depth * (off + ys[i] * scale))
                + X * (depth * (0.22 * off + 0.055 * sin(4 * i) * scale))
                for i, p in enumerate(pts)
            ]
        )
    obj = brush.grid(name, lambda u, v: rows[round(v * 6)][round(u * n) % n], n, 6, mat)
    for f in obj.data.polygons:
        f.use_smooth = False

    def stone_uv(i):
        p = obj.data.vertices[i].co - c
        return patch[0] + texture * (p.x + 0.31 * p.y), 1 - patch[1] + texture * (
            p.z - 0.28 * p.y
        )

    uv(obj, stone_uv)
    scree(obj, 18)
    return obj


# An offset cairn under compression. The trunk opens into a dark gap at the
# waist, crossed by the two load-bearing cords. The front and back slabs
# have different cleavages, following the two painted references.
brush.bone = "Root"
core = slab(
    V((0, 0.02, 0.695)),
    V((0.032, 0.009, 1.046)),
    0.111,
    0.101,
    (0.526, 0.375),
    taper=0.47,
)
brush.bone = "Spine"
slab(hip + Z * 0.18, chest + Z * 0.075, 0.169, 0.139, lichen=22)
slab(
    hip + V((-0.028, -0.019, 0.206)),
    chest + V((-0.006, -0.054, 0.027)),
    0.112,
    0.087,
    (0.492, 0.225),
    slate,
    lichen=12,
)
cord(hip + Z * 0.036, chest, 0.101, 0.65, 6)
brush.bone = "Head"
slab(
    V((0.004, -0.026, 1.414)),
    V((0.216, -0.121, 1.792)),
    0.076,
    0.072,
    (0.55, 0.192),
    taper=0.49,
    lichen=14,
)
slab(
    chest - Z * 0.046,
    chest + V((0.115, 0.017, 0.089)),
    0.041,
    0.042,
    (0.487, 0.22),
    slate,
)
cord(chest - Z * 0.046, chest + Z * 0.071, 0.084, 0.57, 3)
brush.bone = "Root"
plate(
    "Buried socket",
    [
        (-0.132, 0.846),
        (-0.101, 0.907),
        (-0.047, 0.922),
        (0.02, 0.853),
        (0.048, 0.723),
        (-0.008, 0.691),
        (-0.088, 0.738),
    ],
    0.066,
    -0.056,
    (0.488, 0.4),
)
plate(
    "Chipped pelvis",
    [
        (0.012, 0.883),
        (0.062, 0.958),
        (0.108, 0.94),
        (0.132, 0.857),
        (0.07, 0.727),
        (0.044, 0.764),
    ],
    0.076,
    -0.033,
    (0.513, 0.371),
)
brush.bone = "Spine"
plate(
    "Sternum",
    [
        (-0.178, 1.248),
        (-0.123, 1.366),
        (-0.051, 1.422),
        (0.018, 1.407),
        (0.068, 1.356),
        (0.113, 1.201),
        (0.024, 1.111),
        (-0.096, 1.074),
        (-0.173, 1.096),
    ],
    0.087,
    -0.102,
    (0.501, 0.229),
    texture=0.283,
)
plate(
    "Short fractured rib",
    [(0.043, 1.418), (0.158, 1.351), (0.19, 1.243), (0.138, 1.215), (0.074, 1.262)],
    0.068,
    -0.079,
    (0.524, 0.237),
)
plate(
    "Keel",
    [
        (-0.173, 1.27),
        (-0.077, 1.434),
        (0.023, 1.396),
        (0.126, 1.259),
        (0.115, 1.176),
        (0.015, 1.052),
        (-0.094, 1.151),
    ],
    0.108,
    0.092,
    (0.5, 0.195),
    slate,
    0.268,
)
plate(
    "Spall below heart",
    [
        (-0.067, 0.959),
        (0.051, 0.989),
        (0.086, 1.064),
        (0.105, 1.137),
        (0.029, 1.113),
        (-0.084, 1.025),
    ],
    0.061,
    -0.054,
    (0.49, 0.246),
    slate,
)
for s in (-1, 1):
    bough(
        [
            (-0.131, 0.073 * s, 0.763),
            (-0.118, 0.121 * s, 0.869),
            (-0.093, 0.111 * s, 0.962),
            (0.012, 0.152 * s, 1.048),
            (0.142, 0.112 * s, 1.13),
            (0.159, 0.083 * s, 1.247),
            (0.065, 0.144 * s, 1.425),
        ],
        0.021,
        0.009,
        char,
        3,
    )
    bough(
        [
            (0.17, 0.034 * s, 1.324),
            (0.139, 0.101 * s, 1.178),
            (0.067, 0.183 * s, 1.109),
            (-0.062, 0.134 * s, 1.054),
            (-0.145, 0.071 * s, 0.983),
            (-0.18, 0.068 * s, 0.912),
            (-0.169, 0.102 * s, 0.824),
            (-0.208, 0.061 * s, 0.73),
        ],
        0.014,
        0.0014,
        bark,
        4,
    )
    bough(
        [
            (0.139, 0.04 * s, 0.763),
            (0.102, 0.114 * s, 0.849),
            (0.039, 0.127 * s, 0.909),
            (-0.073, 0.103 * s, 0.987),
            (-0.156, 0.104 * s, 1.087),
            (-0.198, 0.095 * s, 1.294),
            (-0.155, 0.076 * s, 1.401),
        ],
        0.014,
        0.008,
        bark,
        2,
    )
    bough(
        [
            (-0.074, 0.016 * s, 1.44),
            (0.017, 0.094 * s, 1.473),
            (0.119, 0.095 * s, 1.397),
            (0.204, 0.074 * s, 1.316),
            (0.252, 0.078 * s, 1.17),
            (0.226, 0.082 * s, 1.101),
        ],
        0.017,
        0.002,
        char,
        3,
    )
brush.bone = "Head"
plate(
    "Tilted waystone",
    [
        (0.014, 1.54),
        (0.038, 1.59),
        (0.076, 1.633),
        (0.131, 1.685),
        (0.174, 1.765),
        (0.244, 1.801),
        (0.247, 1.734),
        (0.196, 1.571),
        (0.162, 1.468),
        (0.094, 1.439),
        (0.038, 1.479),
    ],
    0.099,
    -0.086,
    (0.577, 0.086),
    texture=0.189,
)
plate(
    "Crown fault",
    [
        (0.039, 1.556),
        (0.096, 1.636),
        (0.139, 1.712),
        (0.18, 1.736),
        (0.178, 1.663),
        (0.114, 1.516),
        (0.067, 1.48),
    ],
    0.052,
    0.007,
    (0.45, 0.075),
    slate,
)
plate(
    "Sheared leading edge",
    [(0.163, 1.481), (0.18, 1.59), (0.216, 1.654), (0.207, 1.554), (0.182, 1.49)],
    0.042,
    -0.103,
    (0.56, 0.104),
)
bough(
    [
        (-0.081, 0.027, 1.37),
        (-0.038, -0.093, 1.475),
        (0.039, -0.139, 1.461),
        (0.142, -0.137, 1.416),
        (0.181, -0.03, 1.359),
    ],
    0.016,
    0.007,
    char,
    1,
)
bough(
    [
        (-0.115, -0.045, 1.413),
        (0.032, -0.126, 1.482),
        (0.099, -0.157, 1.456),
        (0.151, -0.104, 1.391),
    ],
    0.012,
    0.007,
    bark,
    1,
)
# A falling fault follows the long plane of the waystone. Cut each branch
# against the front triangles, following the change of plane at the ridge.
from mathutils.bvhtree import BVHTree


def crackwork(name, lines):
    obj = bpy.data.objects[name]
    mesh = obj.data
    bvh = BVHTree.FromPolygons(
        [v.co for v in mesh.vertices], [list(f.vertices) for f in mesh.polygons]
    )
    for line in lines:
        knots = []
        for a, b in zip(line, line[1:]):
            for j in range(6):
                x, z = V(a).lerp(V(b), j / 6)
                pos, normal, _, _ = bvh.ray_cast(V((x, -1, z)), Y, 2)
                if pos is not None:
                    knots.append(pos + normal * 0.00074)
        if len(knots) > 3:
            guide = path(knots)
            fibres(
                guide, lambda t: 0.00038 + 0.0023 * (1 - t) ** 1.36, fissure, len(knots)
            )
            fibres(
                lambda t: guide(t) + X * 0.0026,
                lambda t: 0.0003 + 0.00085 * (1 - t),
                flint,
                len(knots),
            )


brush.bone = "Head"
crackwork(
    "Tilted waystone",
    [
        [
            (0.06, 1.61),
            (0.084, 1.594),
            (0.093, 1.579),
            (0.124, 1.574),
            (0.137, 1.551),
            (0.135, 1.534),
            (0.161, 1.492),
        ],
        [(0.122, 1.575), (0.152, 1.599), (0.151, 1.614), (0.197, 1.663)],
        [(0.21, 1.763), (0.198, 1.724), (0.169, 1.714), (0.173, 1.692), (0.149, 1.687)],
        [(0.045, 1.497), (0.079, 1.521), (0.106, 1.517)],
    ],
)
brush.bone = "Spine"
crackwork(
    "Sternum",
    [
        [
            (-0.137, 1.317),
            (-0.109, 1.287),
            (-0.11, 1.27),
            (-0.074, 1.236),
            (-0.076, 1.214),
            (-0.056, 1.193),
        ],
        [
            (-0.124, 1.099),
            (-0.123, 1.146),
            (-0.079, 1.178),
            (-0.084, 1.189),
            (-0.045, 1.224),
        ],
        [(0.064, 1.237), (0.043, 1.202), (0.047, 1.19), (-0.009, 1.132)],
    ],
)
for s in [-1, 1]:
    t = "." + str(s)
    a, k, h, _ = legs["Hind" + t]
    brush.bone = "Hind" + t
    slab(a + Z * 0.025, k - Z * 0.042, 0.097, 0.093, (0.491, 0.559), slate)
    cord(a, k, 0.092, 0.735, 4)
    brush.bone = "Hind" + t + ".Lower"
    slab(k + Z * 0.034, h + Z * 0.047, 0.075, 0.068, (0.497, 0.537))
    cord(k, h + Z * 0.21, 0.073, 1.12, 4)
    brush.bone = "Hind" + t + ".Foot"
    slab(h - Y * 0.106, h + Z * 0.083, 0.077, 0.06, (0.527, 0.34), slate)
    for j in range(11):
        phase = tau * j / 11
        reach = V((0.103 * cos(phase), 0.202 * sin(phase), 0))
        a0 = h + Z * r(0.037, 0.182)
        end = V((h.x, h.y, 0.0022)) + reach

        def root(u):
            return (
                a0.lerp(end, 1 - (1 - u) ** 2)
                + Z * 0.011 * sin(4 * pi * u) * (1 - u)
                + X * 0.009 * sin(11 * u)
            )

        tendril(root, r(0.008, 0.021), bark if j % 3 else char, 21, 0.00155)
    a, k, h = arms[s]
    brush.bone = "Arm" + t
    slab(a + Z * 0.057, k - Z * 0.037, 0.068, 0.061, (0.482, 0.219), slate)
    slab(
        a + V((-0.074 * s, 0.018, 0.116)),
        a + V((0.107 * s, -0.033, -0.108)),
        0.102 if s < 0 else 0.079,
        0.106,
        (0.529, 0.26),
    )
    cord(a + Z * 0.037, k, 0.061, 0.72, 4)
    brush.bone = "Vine" + t
    for j in range(5):
        d = V((s * r(0.048, 0.14), r(-0.086, 0.086), -r(0.24, 0.384)))
        tendril(
            lambda u: a
            + Z * 0.069
            + d * u
            + X * (s * 0.098 * sin(1.24 * pi * u) + 0.011 * sin(19 * u + j)),
            r(0.006, 0.013),
            char,
        )
    brush.bone = "Forearm" + t
    slab(k + Z * 0.041, h - Z * 0.017, 0.084, 0.076, (0.51, 0.55), slate)
    cord(k, h, 0.066, 0.97, 4)
    brush.bone = "Hand" + t
    slab(h + Z * 0.044, h - Z * 0.165, 0.066, 0.046, (0.518, 0.235))
    tendril(
        lambda u: h - X * s * 0.078 * u - Z * 0.148 * u - Y * 0.084 * sin(pi * u * 0.7),
        0.023,
        bark,
        14,
        0.008,
    )
    brush.bone = "Digits" + t
    for j in range(4):
        o = h - Z * 0.104 + X * (j - 1.5) * 0.031
        q = o - Z * (0.151 - 0.012 * abs(j - 1)) + Y * (j - 2) * 0.014
        tendril(
            lambda u: o.lerp(q, u) + X * s * 0.022 * sin(pi * u) - Y * 0.082 * u**3,
            0.016,
            char,
            16,
            0.007,
        )
        slab(o + Z * 0.016, o - Z * 0.069, 0.018, 0.021, (0.51, 0.56), slate, lichen=0)
    # Shoulder mantle suspended by the existing vine bone. The secondaries
    # split from a true hanging loop rather than five parallel hairlines.
    brush.bone = "Vine" + t
    for j in (-1, 1):
        bough(
            [
                a + V((-0.122 * s, 0.028 * j, 0.046)),
                a + V((-0.079 * s, 0.025 * j, 0.127)),
                a + V((0.028 * s, 0.079 * j, 0.099)),
                a + V((0.129 * s, 0.058 * j, 0.024)),
                a + V((0.178 * s, 0.027 * j, -0.142)),
                a + V((0.158 * s, 0.073 * j, -0.232)),
                a + V((0.178 * s, 0.111 * j, -0.286)),
            ],
            0.017 if j == 1 else 0.011,
            0.002,
            bark if j == 1 else char,
            4,
        )
    brush.bone = "Arm" + t
    bough(
        [
            a + V((-0.13 * s, -0.03, 0.083)),
            a + V((-0.063 * s, -0.096, 0.053)),
            a + V((0.058 * s, -0.125, -0.049)),
            a + V((0.087 * s, -0.071, -0.143)),
            k + V((-0.023 * s, -0.052, 0.041)),
            k,
        ],
        0.017,
        0.01,
        char,
        3,
    )
    brush.bone = "Forearm" + t
    for j in (-1, 1):
        bough(
            [
                k,
                k + V((0.048 * s, 0.06 * j, -0.013)),
                k.lerp(h, 0.42) + V((0.087 * s, 0.037 * j, -0.02)),
                h + V((0.069 * s, 0.051 * j, 0.067)),
                h + V((0.055 * s, 0.029 * j, -0.024)),
                h + V((0.092 * s, 0.01 * j, -0.059)),
                h + V((0.084 * s, 0.047 * j, -0.098)),
                h + V((0.121 * s, 0.047 * j, -0.145)),
            ],
            0.012,
            0.001,
            char,
            0,
        )
    brush.bone = "Hind" + t + ".Lower"
    _, k, h, _ = legs["Hind" + t]
    for j in (-1, 1):
        bough(
            [
                k,
                k + V((0.07 * s, 0.03 * j, -0.042)),
                k.lerp(h, 0.52) + V((0.095 * s, 0.041 * j, 0)),
                h + V((0.117 * s, 0.051 * j, 0.108)),
                h + V((0.118 * s, 0.069 * j, 0.049)),
                h + V((0.164 * s, 0.046 * j, -0.017)),
                h + V((0.211 * s, 0.063 * j, -0.047)),
                h + V((0.234 * s, 0.079 * j, -0.073)),
            ],
            0.022,
            0.002,
            bark if j == 1 else char,
        )
        bough(
            [
                k + V((-0.036 * s, 0.023 * j, 0)),
                k + V((0.005 * s, 0.087 * j, -0.034)),
                k.lerp(h, 0.38) + V((0.044 * s, 0.103 * j, 0)),
                h + V((0.071 * s, 0.065 * j, 0.026)),
                h + V((0.091 * s, 0.092 * j, -0.039)),
            ],
            0.016,
            0.005,
            char,
        )
    brush.bone = "Hind" + t + ".Foot"
    for j in range(8):
        phase = j * tau / 8 + 0.22
        reach = V((0.117 * s * cos(phase), 0.192 * sin(phase), 0))
        if reach.x * s > 0:
            reach.x *= 1.45
        toe = h + reach
        toe.z = 0.008
        bough(
            [
                h + Z * noise(0.057, 0.134),
                h + reach * 0.23 + Z * 0.038,
                h + reach * 0.53 - Z * 0.013,
                toe - reach * 0.24 + Z * 0.014,
                toe + X * 0.016 * sin(j * 5),
            ],
            noise(0.016, 0.029),
            0.0021,
            bark if j % 3 else char,
        )

for j in range(12):
    brush.bone = "Bramble." + str(j)
    tip = V((r(-0.104, 0.104), r(-0.225, -0.061), r(0.245, 0.617)))

    def thorn(u):
        return tip * u + Y * 0.067 * sin(pi * u) + X * 0.012 * sin(14 * u)

    tendril(thorn, 0.041, bark, 24)
    for k in range(5):
        p = thorn(0.122 + k * 0.141)
        d = V(((-1) ** k * r(0.04, 0.09), -0.035, 0.108))
        tendril(lambda u: p + d * u + X * 0.009 * sin(9 * u), 0.012, char, 10)
finish(core, rig, None)
for v in core.data.vertices:
    if core.vertex_groups[v.groups[0].group].name.startswith("Bramble."):
        v.co.z = max(0, v.co.z)

# The spreading buttresses begin on the shin but end on the foot. Fade
# their weight across the ankle so the tips stay planted as the knee bends.
for v in core.data.vertices:
    group = core.vertex_groups[v.groups[0].group]
    if (
        group.name.startswith("Hind.")
        and group.name.endswith(".Lower")
        and v.co.z < 0.187
    ):
        foot = core.vertex_groups[group.name.replace(".Lower", ".Foot")]
        t = min(1, (0.187 - v.co.z) / 0.094)
        t = t * t * (3 - 2 * t)
        group.add([v.index], 1 - t, "REPLACE")
        foot.add([v.index], t, "REPLACE")

counts = dict(Idle=120, Move=48, Attack=80, Hit=24, Victory=96, Yield=72)


def pose(name, t, p, key, beat):
    idle = sin(p) * (name == "Idle")
    step = name == "Move"
    brace = beat("Attack", 0.007, 0.274, 0.345, 0.47)
    fall = beat("Attack", 0.313, 0.467, 0.646, 0.982)
    shake = beat("Attack", 0.496, 0.55, 0.57, 0.768)
    hit = beat("Hit", 0.01, 0.24, 0.328, 0.986)
    raise_up = beat("Victory", 0.087, 0.52, 0.78, 0.988)
    kneel = beat("Yield", 0.04, 0.94)
    shift = (
        X * (0.013 * idle + 0.047 * step * cos(p) - 0.066 * brace)
        + Z
        * (
            -0.018
            - 0.046 * brace
            - 0.25462 * fall
            - 0.19 * kneel
            - 0.038 * hit
            - 0.058 * step * sin(p) ** 2
        )
        + Y * (0.083 * brace - 0.156 * fall + 0.058 * hit)
    )
    key("Root", Q(), shift)
    pitch = (
        0.036 * idle
        + 0.102 * step * sin(p)
        - 0.207 * brace
        + 0.963 * fall
        - 0.162 * hit
        + 0.464 * kneel
        - 0.126 * raise_up
    )
    key(
        "Spine",
        Q(X, pitch) @ Q(Y, -0.25 * brace - 0.1283 * fall + 0.197 * hit + 0.061 * idle),
    )
    key(
        "Head",
        Q(
            X,
            0.066 * idle
            + 0.056 * step * sin(p - 0.7)
            + 0.127 * brace
            - 0.238 * fall
            + 0.194 * shake
            - 0.379 * hit
            - 0.331 * raise_up
            + 0.438 * kneel,
        )
        @ Q(Z, 0.155 * idle + 0.483 * raise_up * sin(p)),
    )
    for s in [-1, 1]:
        suffix = "." + str(s)
        phase = p + (pi if s < 0 else 0)
        delta = Y * (0.126 * cos(phase) * step) + Z * (
            0.119 * step * max(0, sin(phase)) ** 2
        )
        plant(legs, key, "Hind" + suffix, delta - shift)
        key(
            "Arm" + suffix,
            Q(
                X,
                0.04 * idle
                - 0.221 * step * cos(phase)
                - 0.8 * brace
                - 0.584 * fall
                + 0.254 * hit,
            )
            @ Q(
                Y,
                -s * (0.076 * idle + 0.341 * brace + 1.823 * raise_up + 0.321 * kneel),
            ),
        )
        key(
            "Forearm" + suffix,
            Q(
                X,
                -0.096 * idle
                - 0.528 * brace
                - 0.398 * fall
                - 0.155 * hit
                - 0.221 * raise_up
                + 0.117 * kneel,
            ),
        )
        key(
            "Hand" + suffix,
            Q(
                X,
                0.093 * idle
                + 0.047 * step * sin(phase)
                - 0.25 * brace
                - 0.168 * fall
                + 0.216 * hit
                - 0.182 * kneel,
            ),
        )
        key(
            "Digits" + suffix,
            Q(
                X,
                -0.116 * idle
                - 0.437 * brace
                - 0.223 * fall
                - 0.662 * hit
                - 0.511 * raise_up,
            ),
        )
        key(
            "Vine" + suffix,
            Q(
                X,
                0.135 * idle
                + 0.331 * step * sin(phase)
                - 0.192 * brace
                + 0.45 * shake
                + 0.107 * hit
                - 0.248 * kneel,
            ),
        )
    for j in range(12):
        n = "Bramble." + str(j)
        onset = (38 + 1.13 * (j // 2)) / 80
        amount = beat(
            "Attack", onset, onset + 0.05, 0.67 + 0.006 * j, 0.844 + 0.007 * j
        )
        key(
            n,
            Q(),
            V(
                (
                    (-1) ** j * (0.138 + 0.063 * sin(j * 7)),
                    -0.485 - 0.189 * (j // 2),
                    0.001,
                )
            ),
        )
        b = rig.pose.bones[n]
        b.scale = (0.0001 + 0.9999 * amount,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, counts.values(), pose)
