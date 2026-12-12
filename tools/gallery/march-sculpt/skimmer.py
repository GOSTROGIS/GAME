"""Frit Skimmer. Weighted loft and profile helpers follow the Slink rig."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material
from stride import plant

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 20194
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(4412)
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


F, R = -Y, X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 580, 1 - y / 580


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Cinderward", folder / "march-concepts/frit_skimmer.webp")
back = paint("Scale keels", folder / "march-back-paintings/frit_skimmer-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
charcoal = material("River rock", (0.024, 0.019, 0.018))
seal = material("Oil-black pelt", (0.014, 0.011, 0.012))
umber = material("Sable", (0.039, 0.022, 0.019))
gloss = material("Blue guard hair", (0.049, 0.044, 0.059))
chestnut = material("Ear", (0.098, 0.051, 0.033))
rust = material("Cinnamon", (0.16, 0.096, 0.061))
mink = material("Mink", (0.218, 0.153, 0.104))
silt = material("Cream", (0.379, 0.276, 0.187))
ivory = material("Quill", (0.541, 0.439, 0.342))
honey = material("Brown iris", (0.194, 0.093, 0.027))
jet = material("Cornea", (0.005, 0.003, 0.002))
shine = material("Droplet", (0.568, 0.497, 0.394))
for m in (front, back, seal, gloss, charcoal, jet, honey, ink, shine):
    value = 0.156 if m in (jet, honey, ink, shine) else 0.442
    m.roughness = value
    if m.use_nodes:
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = value


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


r = rng.uniform
sides = (-1, 1)
root = P(0, 0, 0.401)
chest = P(0, 0.107, 0.435)
neck = P(0, 0.47, 0.573)
head = P(0, 0.728, 0.75)
tail = [
    P(*q)
    for q in [
        (0, -0.472, 0.315),
        (-0.056, -0.625, 0.277),
        (-0.148, -0.792, 0.24),
        (-0.218, -0.964, 0.224),
        (-0.203, -1.146, 0.2),
        (-0.089, -1.277, 0.174),
        (0.097, -1.333, 0.157),
        (0.292, -1.315, 0.139),
        (0.473, -1.235, 0.134),
        (0.623, -1.109, 0.129),
        (0.717, -0.94, 0.126),
        (0.747, -0.769, 0.137),
        (0.803, -0.611, 0.153),
        (0.925, -0.512, 0.14),
    ]
]
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.108


def joint(n, a, b, parent):
    b0 = bones.new(n)
    b0.head = a
    b0.tail = b
    b0.parent = bones[parent]


joint("Chest", chest, neck, "Root")
joint("Throat", neck, head, "Chest")
joint("Head", head, P(0, 0.801, 0.64), "Throat")
joint("Jaw", P(0, 0.743, 0.71), P(0, 1.026, 0.801), "Head")
for i in range(len(tail) - 1):
    joint("Tail." + str(i), tail[i], tail[i + 1], "Tail." + str(i - 1) if i else "Root")
for s in sides:
    for fore in [True, False]:
        n = ("Fore." if fore else "Hind.") + str(s)
        a = P(0.125 * s, 0.352, 0.493) if fore else P(0.143 * s, -0.351, 0.334)
        k = P(0.413 * s, 0.177, 0.281) if fore else P(0.437 * s, -0.158, 0.249)
        h = P(0.347 * s, 0.421, 0.051) if fore else P(0.39 * s, -0.5, 0.051)
        toe = h + P(0.138 * s, 0.156 if fore else -0.071, -0.048)
        joint(n, a, k, "Chest" if fore else "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, toe, n + ".Lower")
        legs[n] = a, k, h, toe


def hinge(i):
    return "Scale." + str(i)


# Ridge sections share the same body profile as the skin underneath.
loft = [
    (-0.592, 0.28, 0.079, 0.091),
    (-0.446, 0.315, 0.166, 0.137),
    (-0.338, 0.347, 0.202, 0.158),
    (-0.185, 0.369, 0.201, 0.161),
    (0.002, 0.401, 0.195, 0.164),
    (0.192, 0.449, 0.187, 0.171),
    (0.341, 0.497, 0.183, 0.151),
    (0.464, 0.57, 0.129, 0.127),
    (0.593, 0.657, 0.115, 0.106),
    (0.769, 0.757, 0.123, 0.091),
]


def dorsal(t):
    d, z, _, h = profile(loft, t)
    return P(0, d, z + h)


blades = []
for i in range(10):
    t = 0.912 - 0.086 * i
    origin = dorsal(t) - Z * 0.031
    length = (0.174, 0.267, 0.379, 0.307, 0.185, 0.219, 0.267, 0.181, 0.14, 0.133)[i]
    blades.append((origin, length))
    joint(
        hinge(i),
        origin,
        origin + Z * 0.124,
        ("Throat" if i == 0 else "Chest" if i <= 3 else "Root"),
    )
    joint("Flare." + str(i), origin, origin + Z * 0.079, hinge(i))
bpy.ops.object.mode_set(mode="OBJECT")


def trunk(t, a):
    d, z, w, h = profile(loft, t)
    bump = 1 + 0.009 * sin(47 * a + 11 * t) + 0.012 * sin(18 * a + 38 * t)
    point = P(
        -0.037 * (max(0, 0.17 - t) / 0.17) ** 2 + w * sin(a) * bump,
        d,
        z + h * cos(a) * bump,
    )
    if t < 0.153:
        weight = mix("Tail.0", "Root", ease((t - 0.019) / 0.134))
    elif t < 0.71:
        weight = mix("Root", "Chest", ease((t - 0.467) / 0.214))
    elif t < 0.885:
        weight = mix("Chest", "Throat", ease((t - 0.717) / 0.158))
    else:
        weight = mix("Throat", "Head", ease((t - 0.903) / 0.095))
    return point, weight


def trunkUV(t, a):
    return uv(185 + 239 * t + 14 * sin(a), 213 - 81 * t + 46 * (1 - cos(a)))


def skin(t, v):
    p, w = trunk(t, v * tau)
    return p, w, trunkUV(t, v * tau)


grid(87, 60, skin, front, True)


def flake(p, d, n, rad, w, tint, patch):
    # Raised, asymmetric overlapping scales, narrowing to a trailing thorn.
    side = n.cross(d).normalized()

    def scale(t, v):
        a = v * tau
        u = sin(t * pi) ** 0.71
        vec = side * (rad * 0.667 * cos(a) * u) + n * (
            rad * (0.48 * u * sin(a) + 0.43 * t * t)
        )
        return (
            p + d * (t - 0.43) * rad * 2.37 + vec,
            w,
            (patch[0] + 0.009 * cos(a), patch[1] + 0.017 * (t - 0.42)),
        )

    grid(4, 6, scale, tint)


for j in range(29):
    for i in range(-8, 9):
        a = i * 0.249 + 0.104 * (j % 2)
        t = 0.056 + j * 0.031 + r(-0.004, 0.004)
        pt, w = trunk(t, a)
        n = R * sin(a) + Z * cos(a)
        d = (trunk(t - 0.005, a)[0] - pt).normalized()
        flake(
            pt,
            d,
            n,
            r(0.018, 0.032) * (1 if abs(i) < 6 else 0.7),
            w,
            front,
            trunkUV(t, a),
        )
        if abs(i) == 2 and j % 2:
            tube(
                lambda u: pt + d * 0.053 * u + n * 0.031 * u * u,
                lambda u: 0.012 * (1 - u) + 0.0002,
                w,
                rust,
                5,
                6,
            )


def train(t):
    k = t * (len(tail) - 1)
    j = min(len(tail) - 2, int(k))
    w = mix(
        "Tail." + str(j),
        "Tail." + str(min(len(tail) - 2, j + 1)),
        ease((k - j - 0.49) / 0.51),
    )
    if k < 0.5:
        w = mix("Root", "Tail.0", ease(2 * k))
    pt = path(tail, t)
    axis = (
        path(tail, min(1, t + 0.0001)) - path(tail, max(0, t - 0.0001))
    ).normalized()
    return pt, axis, Z.cross(axis).normalized(), 0.135 * (1 - t) ** 1.81 + 0.003, w


def train_skin(t, v):
    p, d, x, rad, w = train(t)
    a = tau * v
    return (
        p + rad * (x * sin(a) + d.cross(x) * cos(a)) * (1 + 0.024 * sin(117 * t)),
        w,
        uv(299 - 94 * t + 25 * sin(a), 232 + 187 * t),
    )


grid(101, 32, train_skin, back, True)
for j in range(32):
    t = 0.061 + j * 0.028
    p, d, x, rad, w = train(t)
    for i in range(-3, 4):
        n = x * sin(i * 0.534) + d.cross(x) * cos(i * 0.534)
        flake(
            p + n * rad,
            d,
            n,
            min(0.039, rad * 0.58),
            w,
            back,
            uv(297 - 94 * t + 7 * i, 232 + 187 * t),
        )
glass = paint("Sea glass", folder / "march-concepts/frit_skimmer.webp")
shader = glass.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.192
shader.inputs["Metallic"].default_value = 0.25
jade = material("Split edge", (0.092, 0.325, 0.297))
jade.metallic = 0.329
jade.roughness = 0.169
salt = material("Oxide lace", (0.356, 0.669, 0.511))
flash = material("Furnace reflection", (0.103, 1, 0.568))
flash.use_nodes = True
shader = flash.node_tree.nodes["Principled BSDF"]
shader.inputs["Emission Color"].default_value = (0.031, 1, 0.434, 1)
shader.inputs["Emission Strength"].default_value = 2.08


def facet(p, d, x, h, w, lit=None):
    # An asymmetric kite. Small chips in the cutting edges catch the light.
    n = x.cross(d).normalized()
    if n.z < 0:
        n = -n
    outlines = [
        (-0.224, -0.044),
        (0.039, -0.012),
        (0.233, 0.03),
        (0.218, 0.156),
        (0.354, 0.282),
        (0.489, 0.326),
        (0.425, 0.392),
        (0.553, 0.474),
        (0.807, 0.648),
        (0.634, 0.668),
        (0.305, 0.589),
        (0.271, 0.534),
        (0.205, 0.565),
        (-0.048, 0.424),
        (-0.212, 0.228),
    ]
    pts = [
        p + (d * u + n * v + x * (0.051 * sin(7 * u) + 0.05 * v)) * h
        for u, v in outlines
    ]
    center = p + h * (d * 0.224 + n * 0.318)
    for s in sides:
        top = center + x * s * 0.082 * h
        for i, a in enumerate(pts):
            c = pts[(i + 1) % len(pts)]

            def face(u, v):
                q = top.lerp(a.lerp(c, v), u)
                q += x * (s * h * 0.013 * sin(pi * u) * sin(tau * v))
                return (
                    q,
                    w,
                    uv(365 - 51 * (q - p).dot(d) / h, 131 - 77 * (q - p).dot(n) / h),
                )

            grid(3, 2, face, glass, s < 0)
            if i in (2, 6, 8, 12):
                tube(lambda t: top.lerp(a, t), h * 0.005, w, jade, 4, 4)
            if i == 8 and lit:
                tube(
                    lambda t: top.lerp(a, t) + x * s * 0.006,
                    h * 0.018,
                    lit,
                    flash,
                    5,
                    4,
                )
    for i, a in enumerate(pts):
        c = pts[(i + 1) % len(pts)]
        tube(
            lambda t: a.lerp(c, t),
            h * 0.012,
            w,
            salt if i in (5, 8, 9, 13) else jade,
            3,
            4,
        )
    if lit:
        tube(
            lambda t: p.lerp(pts[8], t) + n * 0.013 * sin(t * pi),
            0.008,
            lit,
            flash,
            8,
            6,
        )


for i, (o, h) in enumerate(blades):
    facet(o, Y, R, h * 1.24, group(hinge(i)), group("Flare." + str(i)))
for i in range(15):
    p, d, x, rad, w = train(0.031 + 0.059 * i)
    facet(p + Z * 0.8 * rad, d, x, 0.193 * (1 - i / 17) ** 1.31, w)
# A muscular thigh, narrow ankle and five granular toes with horn tips.
for n, (a, k, h, toe) in legs.items():
    fore = n.startswith("Fore")
    s = 1 if a.x > 0 else -1
    for j, (p, q, name) in enumerate(((a, k, n), (k, h, n + ".Lower"))):
        w = group(name)
        d = q - p
        x = d.cross(Z).normalized()
        y = d.normalized().cross(x)
        thick = (0.086 if fore else 0.109) if j == 0 else 0.062

        def radius(t):
            return thick * (0.66 + 0.43 * sin(pi * t**0.683) - 0.193 * t * j)

        def curve(t):
            return p.lerp(q, t) + y * 0.016 * sin(pi * t)

        tube(
            curve,
            radius,
            w,
            front,
            22,
            20,
            lambda t, v: (
                uv(
                    (399 - 45 * t if j == 0 else 356 + 43 * t) + 8 * cos(tau * v),
                    (179 + 37 * t if j == 0 else 215 + 67 * t) + 8 * sin(tau * v),
                )
                if fore
                else uv(
                    (217 + 42 * t if j == 0 else 258 - 68 * t) + 10 * cos(tau * v),
                    (236 + 27 * t if j == 0 else 265 + 60 * t) + 9 * sin(tau * v),
                )
            ),
        )
        oval(
            p,
            R * thick * 0.73,
            F * thick * 0.73,
            Z * thick * 0.69,
            back,
            w,
            16,
            10,
            (0.512, 0.482),
        )
        # Layer scales over the bend so the open end of the upper limb
        # stays covered in deep crouch, extension and the recoil pose.
        if not j:
            cap = thick * 0.799
            oval(
                q,
                X * cap,
                Y * cap,
                Z * cap,
                front,
                w,
                19,
                13,
                uv(359, 217) if fore else uv(251, 258),
            )
            for z in range(3):
                for u in range(9):
                    angle = u * tau / 9 + 0.2 * z
                    up = (
                        x * cos(angle) + y * sin(angle) + d.normalized() * (z * 0.64)
                    ).normalized()
                    flake(
                        q + up * cap,
                        d.normalized(),
                        up,
                        0.017,
                        w,
                        front,
                        uv(362, 214) if fore else uv(246, 255),
                    )
        for index in range(12):
            t = 0.035 + index * 0.081
            for u in range(5):
                angle = u * 1.257 + 0.51 * (index % 2)
                up = x * sin(angle) + y * cos(angle)
                pt = curve(t) + up * radius(t)
                flake(
                    pt,
                    d.normalized(),
                    up,
                    r(0.014, 0.028),
                    w,
                    front,
                    uv(373, 239) if fore else uv(235, 251),
                )
    w = group(n + ".Foot")
    palm = h + P(0.043 * s, 0.032, 0.0)
    oval(palm, R * 0.099, F * 0.092, Z * 0.045, front, w, 20, 10, uv(411, 294))
    for i in range(5):
        angle = (i - 2) * 0.595 + (0.931 if fore else 1.429)
        direction = P(s * sin(angle), cos(angle), 0)
        length = [0.147, 0.189, 0.224, 0.213, 0.146][i]
        turn = Z.cross(direction)

        def toe_at(t):
            return (
                palm
                + direction * (0.036 + length * t)
                + turn * 0.014 * sin(pi * t) * s
                + Z * (-0.023 * t + 0.008 * sin(t * 3 * pi))
            )

        tube(
            toe_at,
            lambda t: 0.027 - 0.012 * t + 0.003 * sin(7 * pi * t),
            w,
            front,
            18,
            8,
            patch(419, 280, 11, 33),
        )
        for m in range(4):
            t = 0.162 + m * 0.22
            q = toe_at(t)
            for side in sides:
                oval(
                    q + Z * 0.017 + turn * (side * 0.011),
                    R * 0.009,
                    F * 0.008,
                    Z * 0.009,
                    rust if m % 2 else silt,
                    w,
                    6,
                    4,
                )
        tip = toe_at(1)
        tube(
            lambda t: tip
            + direction * 0.042 * t
            + Z * (0.013 * sin(pi * t) - 0.0279 * t * t),
            lambda t: 0.014 * (1 - t) + 0.00012,
            w,
            charcoal,
            9,
            6,
        )
skull = group("Head")
jaw = group("Jaw")


def cheek(t, a, lower=False):
    d, z, w, h = profile(
        [
            (0.677, 0.724, 0.096, 0.079),
            (0.751, 0.746, 0.132, 0.111),
            (0.829, 0.767, 0.136, 0.119),
            (0.913, 0.789, 0.103, 0.091),
            (1.024, 0.813, 0.067, 0.055),
            (1.06, 0.817, 0.0003, 0.0004),
        ],
        t,
    )
    depth = w * sin(a)
    return P(
        depth,
        d,
        z
        + h * (0.696 * cos(a) - 0.546 if lower else max(-0.259, cos(a)))
        + 0.013 * sin(pi * t),
    )


for lower in [False, True]:
    w = jaw if lower else skull
    grid(
        34,
        40,
        lambda t, v: (
            cheek(t, v * tau, lower),
            w,
            uv(
                449 + 83 * t,
                112 - 43 * t - (12 - 6 * t) * cos(tau * v) + (12 if lower else 0),
            ),
        ),
        front,
        True,
    )
for i in range(10):
    for j in range(-2, 3):
        t = 0.41 + 0.051 * i + 0.011 * (j % 2)
        a = j * 0.308
        flake(
            cheek(t, a),
            Y,
            X * sin(a) + Z * cos(a),
            0.013 if i < 6 else 0.009,
            skull,
            front,
            uv(471 + 6 * i, 86 - 2 * i + j),
        )
for s in sides:
    out = P(s, 0.15, 0.021).normalized()
    p = P(s * 0.126, 0.838, 0.833)
    oval(p, X * 0.023, Y * 0.052, Z * 0.045, umber, skull, 24, 14)
    oval(p + out * 0.011, X * 0.018, Y * 0.041, Z * 0.036, honey, skull, 24, 16)
    oval(p + out * 0.026, X * 0.009, Y * 0.029, Z * 0.031, jet, skull, 22, 16)
    oval(
        p + out * 0.033 + P(0, 0.008, 0.014),
        X * 0.003,
        Y * 0.008,
        Z * 0.005,
        shine,
        skull,
        10,
        6,
    )
    for upper in [1, -1]:

        def lid(t):
            return (
                p
                + out * 0.013
                + P(
                    0,
                    0.051 * cos(t * pi),
                    upper * 0.036 * sin(t * pi) + 0.004 * cos(pi * t),
                )
            )

        tube(
            lid,
            lambda t: 0.004 + 0.006 * sin(pi * t),
            skull,
            silt if upper < 0 else rust,
            21,
            8,
        )
        tube(
            lambda t: lid(t) + Z * upper * 0.009 + out * 0.004,
            0.0022,
            skull,
            umber,
            21,
            6,
        )
    for i in range(5):
        pt = P(
            s * (0.104 + 0.015 * sin(i)),
            0.7 + i * 0.044,
            0.838 + 0.049 * sin(0.741 * i),
        )
        tube(
            lambda t: pt + P(0.034 * s * t, -0.068 * t, 0.056 * t * t),
            lambda t: 0.023 * (1 - t) + 0.0002,
            skull,
            front,
            7,
            7,
            patch(491, 74, 10, 14),
        )
    for i in range(15):
        t = r(0.1, 0.831)
        q = cheek(t, s * r(0.9, 1.72))
        if (q - p).length > 0.066:
            flake(q, Y, out, 0.018, skull, front, uv(440 + 89 * t, 93 - 32 * t))

    def lip(t):
        return cheek(t, s * 1.81)

    tube(lip, 0.006, skull, ink, 32, 8)
    tube(lambda t: lip(t) + Z * 0.009, 0.004, skull, silt, 31, 6)
    tube(lambda t: lip(t) - Z * 0.009, 0.004, jaw, mink, 31, 6)
    for i in range(10):
        v = 0.22 + 0.069 * i
        tube(
            lambda t: lip(v) - R * 0.019 * s - Z * t * 0.021,
            lambda t: 0.0068 * (1 - t) + 0.0001,
            skull,
            ivory,
            5,
            6,
        )
    nose = cheek(0.801, s * 1.13)
    oval(nose, X * 0.008, Y * 0.016, Z * 0.012, umber, skull, 14, 7)
    oval(nose + out * 0.005, X * 0.006, Y * 0.012, Z * 0.008, ink, skull, 14, 7)
    for i in range(8):
        pt = cheek(0.016 + i * 0.056, s * 2.726, True)
        tube(
            lambda t: pt + P(0.012 * s * t, -0.029 * t, -(0.073 - 0.005 * i) * t),
            lambda t: 0.017 * (1 - t) + 0.0001,
            jaw,
            front,
            6,
            6,
            patch(473, 99, 7, 23),
        )
mesh = bpy.data.meshes.new("Glazed scale coat")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Frit Skimmer · Cinderward", mesh)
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
actor.modifiers.new("Spine and glass", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=96, Move=28, Attack=76, Hit=19, Victory=74, Yield=56)


def wheel(frame):
    turn = ease((frame - 7) / 20) - ease((frame - 49) / 22)
    glide = ease((frame - 28) / 12) - ease((frame - 42) / 22)
    load = ease((frame - 2) / 6) - ease((frame - 8) / 12)
    return turn * 1.58 - 0.27 * load, P(-0.041 * load, 0.949 * glide - 0.071 * load, 0)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    attack = name == "Attack"
    run = name == "Move"
    idle = name == "Idle"

    def arc(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    angle, slide = wheel(f) if attack else (0, V())
    breath = sin(p) * idle
    jog = sin(p) * run
    flair = arc(4, 19, 26, 38)
    brace = arc(17, 27, 30, 36)
    skid = arc(28, 40, 42, 57)
    recover = arc(43, 51, 54, 69)
    hit = beat("Hit", 0, 0.158, 0.196, 0.553)
    twitch = beat("Hit", 0.196, 0.47, 0.51, 1)
    stand = beat("Victory", 0.092, 0.46)
    call = beat("Victory", 0.289, 0.45, 0.817, 0.971) * sin(3 * p)
    drop = beat("Yield", 0.011, 0.557)
    rest = beat("Yield", 0.36, 0.862)
    pivot = (
        Q(
            Z,
            angle
            + 0.043 * breath
            + 0.048 * jog
            - 0.174 * hit
            + 0.115 * twitch
            + 0.19 * drop,
        )
        @ Q(
            F,
            0.028 * breath
            - 0.063 * jog
            - 0.087 * flair
            + 0.346 * skid
            + 0.161 * hit
            - 0.123 * twitch
            - 0.219 * rest,
        )
        @ Q(
            R,
            -0.013 * breath
            + 0.037 * jog
            + 0.081 * brace
            - 0.162 * stand
            + 0.132 * drop,
        )
    )
    shift = slide + P(
        0.026 * jog + 0.071 * hit,
        0.018 * breath - 0.091 * hit,
        0.016 * breath
        - 0.026 * jog**2
        - 0.067 * brace
        + 0.019 * skid
        - 0.042 * hit
        + 0.053 * stand
        - 0.123 * drop,
    )
    key("Root", pivot, shift)
    ribs = Q(
        Z,
        0.064 * breath
        + 0.135 * jog
        - 0.137 * flair
        + 0.094 * skid
        - 0.197 * hit
        + 0.142 * stand
        + 0.17 * rest,
    ) @ Q(X, 0.064 * brace - 0.064 * skid - 0.347 * stand + 0.191 * drop)
    key("Chest", ribs)
    key(
        "Throat",
        Q(
            X,
            0.064 * breath
            - 0.092 * jog
            - 0.167 * flair
            + 0.172 * skid
            + 0.113 * hit
            - 0.196 * stand
            + 0.287 * drop,
        )
        @ Q(
            Z,
            -0.052 * breath
            - 0.16 * jog
            - 0.236 * flair
            - 0.356 * skid
            - 0.138 * twitch
            - 0.101 * call,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.137 * breath
            - 0.243 * flair
            - 0.167 * skid
            + 0.116 * recover
            + 0.28 * hit
            - 0.246 * stand
            + 0.247 * rest,
        )
        @ Q(
            X,
            0.033 * breath
            - 0.019 * jog
            + 0.148 * brace
            - 0.138 * skid
            - 0.129 * hit
            + 0.164 * stand
            + 0.071 * call
            - 0.172 * rest,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.021
            + 0.017 * breath
            + 0.168 * flair
            + 0.319 * skid
            + 0.151 * hit
            + 0.462 * stand
            + 0.128 * call
            + 0.134 * rest,
        ),
    )
    for i in range(10):
        w = sin(p * 2 - 0.38 * i)
        fan = arc(5 + i, 13 + i, 23 + i, 32 + i)
        flash = arc(12 + i * 0.61, 16 + i * 0.61, 21 + i * 0.58, 25 + i * 0.58)
        key(
            hinge(i),
            Q(
                F,
                0.052 * w * (run or idle)
                + 0.187 * fan
                + 0.721 * skid
                + 0.122 * hit
                + 0.087 * call
                - 0.385 * rest,
            )
            @ Q(
                X,
                0.031 * breath
                + 0.078 * jog
                + 0.263 * fan
                + 0.01 * skid
                - 0.54 * hit
                - 0.21 * twitch
                + 0.23 * stand
                - 0.64 * drop,
            ),
        )
        n = "Flare." + str(i)
        key(n, Q())
        b = rig.pose.bones[n]
        b.scale = (max(0.00001, flash),) * 3
        b.keyframe_insert("scale", frame=f)
    for i in range(len(tail) - 1):
        lag = i * 0.407
        q = Q(
            Z,
            0.041 * idle * sin(p - lag)
            + 0.091 * run * sin(p - lag)
            - 0.087 * arc(6 + i, 14 + i, 18 + i, 26 + i)
            + 0.054 * arc(26 + i, 34 + i, 39 + i, 53 + i)
            + 0.043 * hit
            - 0.026 * twitch
            + 0.076 * stand
            - 0.051 * drop,
        )
        if i == 0:
            q = pivot.inverted() @ Q(Z, angle + 0.101 * jog + 0.023 * breath) @ q
            offset = pivot.inverted() @ (
                root + slide + Q(Z, angle) @ (tail[0] - root) - (root + shift)
            ) - (tail[0] - root)
        else:
            offset = V()
        key("Tail." + str(i), q, offset)
    # Interleave diagonals. During the sweep each pair stays at a fixed
    # world azimuth during stance, then skips ahead to the next contact.
    for n, (a, k, h, toe) in legs.items():
        fore = n.startswith("Fore")
        s = 1 if a.dot(R) > 0 else -1
        pair = 1 if (s > 0) == fore else -1
        base = pivot @ ribs if fore else pivot
        center = chest if fore else root
        origin = root + shift + pivot @ (center - root)
        heading = Q()
        goal = h.copy()
        if name == "Attack":
            phase = (f + (0 if pair > 0 else 3)) % 6
            start = f - phase
            turn0, step0 = wheel(start + 1.5)
            turn1, step1 = wheel(start + 7.5)
            alpha = ease((phase - 3) / 3)
            heading = Q(Z, turn0 + (turn1 - turn0) * alpha)
            lift = 0.096 * sin(pi * alpha) * beat("Attack", 0, 0.179, 0.821, 1)
            goal = root + step0.lerp(step1, alpha) + heading @ (h - root) + Z * lift
        elif name == "Move":
            swing = pair * sin(p)
            lift = max(0, swing) ** 2
            goal += P(s * 0.021 * lift, -0.096 * pair * cos(p), 0.126 * lift)
            heading = Q(R, -0.286 * lift)
        elif fore:
            goal += P(
                -s * 0.119 * stand + s * 0.046 * drop,
                0.104 * stand + 0.066 * drop,
                0.246 * stand + 0.057 * s * call,
            )
            heading = Q(R, 0.403 * stand) @ Q(Z, -s * 0.381 * stand)
        hip = origin + base @ (a - center)
        reach = (k - a).length + (h - k).length - 0.001
        diff = goal - hip
        if diff.length > reach:
            flat = diff - Z * diff.z
            goal = (
                hip
                + flat.normalized() * max(0, reach**2 - diff.z**2) ** 0.5
                + Z * diff.z
            )

        def solve(part, q):
            key(part, q @ base.inverted() @ heading if part.endswith(".Foot") else q)

        # Roll the elbow away from the floor as the chest collapses.
        # Both bones rotate about the hip-to-ankle axis, preserving the plant.
        axis = base.inverted() @ (goal - hip)
        pole = Q(
            axis.normalized(),
            s * (0.78 * hit + 1.335 * drop) if fore else -s * 0.591 * drop,
        )

        def bend(part, q):
            if part == n:
                q = pole @ q
            elif part.endswith(".Foot"):
                q = q @ pole.inverted()
            solve(part, q)

        plant(legs, bend, n, axis + a - h)


bake(rig, tuple(counts.values()), pose)
