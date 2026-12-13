"""Keel Cat. Layered wet guard hairs, hinged driftwood sails and gas bladders."""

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
assert len(scan.data.vertices) == 27675
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(2401)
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
            assert isinstance(w, tuple), (sample, w, mat)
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
    return x / 600, 1 - y / 600


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


r = rng.uniform
sides = (-1, 1)

root = P(0, -0.071, 0.792)
legs = {}
head = P(0, 0.551, 1.155)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.11


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("Scuff", root, head, "Root")
joint("Head", head, head + Z * 0.18, "Scuff")
joint("Jaw", P(0, 0.674, 1.146), P(0, 0.907, 1.13), "Head")
for s in sides:
    for front in [True, False]:
        n = ("Fore" if front else "Hind") + f".{s}"
        d = 0.413 if front else -0.441
        a = P(0.139 * s, d, 0.751)
        knee = P(0.17 * s, d + (-0.162 if front else 0.192), 0.456)
        paw = P(0.192 * s, d + 0.035 * s + (0.042 if front else -0.124), 0.098)
        toe = paw + P(0, 0.138, -0.056)
        legs[n] = (a, knee, paw, toe)
        joint(n, a, knee, "Root")
        joint(n + ".Lower", knee, paw, n)
        joint(n + ".Foot", paw, toe, n + ".Lower")
    a = P(s * 0.119, 0.57, 1.335)
    joint(f"Tuft.{s}", a, a + P(s * 0.076, 0, 0.187), "Head")
    joint(f"Lid.{s}", P(0.094 * s, 0.768, 1.257), P(0.095 * s, 0.818, 1.257), "Head")
for i in range(4):
    a = P(0, 0.241 - 0.24 * i, 1.028 - 0.012 * i)
    joint(f"Keel.{i}", a, a + P(0, -0.144, 0.274 * 0.74**i), "Root")
tail = [
    P(*p) + Z * max(0, -p[2] + 0.391)
    for p in [
        (0, -0.586, 0.812),
        (0.113, -0.845, 0.666),
        (0.24, -1.032, 0.478),
        (0.414, -1.179, 0.342),
        (0.605, -1.191, 0.285),
        (0.785, -1.08, 0.262),
        (0.907, -0.871, 0.27),
        (0.985, -0.611, 0.237),
        (1.019, -0.374, 0.222),
    ]
]
for i, (a, b) in enumerate(zip(tail, tail[1:])):
    joint(f"Train.{i}", a, b, f"Train.{i-1}" if i else "Root")
bpy.ops.object.mode_set(mode="OBJECT")
front = paint("Tide stripes", folder / "march-concepts/keel_cat.webp")
rear = paint("Wake", folder / "march-back-paintings/keel_cat-rear.webp")
umber = material("Bark", (0.109, 0.048, 0.021))
ash = material("Marl", (0.283, 0.164, 0.092))
black = material("Kohl", (0.018, 0.009, 0.009))
jet = material("Pupil", (0.005, 0.003, 0.001))
salt = material("Ivory", (0.675, 0.512, 0.34))
bone = material("Shell", (0.438, 0.306, 0.18))
rose = material("Nose", (0.256, 0.078, 0.05))
moss = material("Sea olive", (0.19, 0.104, 0.016))
honey = material("Pneumatocyst", (0.431, 0.213, 0.026))
iris = material("Iris", (0.524, 0.628, 0.16))
glint = material("Reflection", (0.978, 0.97, 0.858))
for m in (jet, moss, honey, iris):
    m.roughness = 0.218


def rod(ps, w, rad, mat=front, n=6, end=0.092, k=5, tex=(151, 133)):
    tube(
        lambda t: path(ps, t),
        lambda t: rad * (1 - (1 - end) * t),
        w,
        mat,
        n,
        k,
        patch(*tex, 8, 65),
    )


def tuft(p, delta, width, w, m=front, tex=(154, 147)):
    # Curl each wet lock off the undercoat.
    out = V((r(-0.022, 0.022), r(-0.023, 0.023), r(-0.015, 0.014)))
    rod(
        [p, p + delta * 0.431 + out, p + delta * 0.769 - out * 0.32, p + delta],
        w,
        width,
        m,
        5,
        0.026,
        4,
        tex,
    )


def fur(surface, num, delta, w, tex=(145, 141), sz=0.013):
    for i in range(num):
        t, v = r(0.015, 0.983), r(0, 1)
        p = surface(t, v)[0]
        tuft(
            p,
            delta(t, v) * r(0.474, 1.32),
            sz * r(0.422, 1.22),
            w(t) if callable(w) else w,
            rng.choice([front, front, rear, front, umber, ash, black]),
            tex,
        )


body = group("Root")
skull = group("Head")


def spine_weight(t):
    return mix("Root", "Scuff", ease((t - 0.624) / 0.344))


def coat(t, v):
    d, z, rx, rz = profile(
        [
            (-0.711, 0.771, 0.027, 0.054),
            (-0.513, 0.756, 0.238, 0.252),
            (-0.274, 0.791, 0.205, 0.21),
            (0.058, 0.756, 0.211, 0.265),
            (0.31, 0.733, 0.244, 0.289),
            (0.46, 0.803, 0.213, 0.264),
            (0.504, 1.054, 0.17, 0.212),
            (0.591, 1.222, 0.132, 0.115),
        ],
        t,
    )
    angle = tau * v
    return (
        P(rx * cos(angle), d, z + rz * sin(angle)),
        spine_weight(t),
        uv(371 - 269 * t, 171 - 44 * sin(angle)),
    )


grid(42, 32, coat, front)
fur(
    coat,
    525,
    lambda t, v: P(0.038 * cos(v * tau), -0.122, -0.137 + 0.078 * sin(v * tau)),
    spine_weight,
    (249, 148),
)
for n, (a, k, h, toe) in legs.items():
    fore = n.startswith("Fore")
    s = 1 if n.endswith(".1") else -1
    for i, (j, b, c) in enumerate(((n, a, k), (n + ".Lower", k, h))):
        w = group(j)
        rad = (0.091 if fore else 0.139) if not i else 0.068
        ps = [b, c] if fore or not i else [b, b.lerp(c, 0.498) - F * 0.096, c]

        def leg(t, v):
            angle = tau * v
            size = rad * (1 + 0.26 * sin(pi * t) - 0.29 * t)
            return (
                path(ps, t)
                + size * (R * cos(angle) + F * (1 if fore else 1.16) * sin(angle)),
                w,
                uv((132 if fore else 339) + 15 * cos(angle), 190 + 65 * (i + t)),
            )

        grid(11, 12, leg, front, True)
        oval(
            b, X * rad, Y * rad * 1.173, Z * rad * 1.232, front, w, 12, 7, uv(146, 184)
        )
        if not i:
            fur(
                leg,
                47,
                lambda t, v: P(0.027 * cos(v * tau), -0.078, -0.117),
                w,
                (321, 194),
            )
    w = group(n + ".Foot")
    oval(
        h + P(0, 0.055, -0.03),
        X * 0.083,
        Y * 0.111,
        Z * 0.064,
        front,
        w,
        14,
        8,
        uv(132, 347),
    )
    for j in range(-2, 2):
        p = toe + P(0.041 * (j + 0.5), -0.013 * abs(j + 0.5), 0.001)
        oval(p, X * 0.028, Y * 0.058, Z * 0.043, front, w, 10, 6, uv(128 + j * 3, 357))
        rod(
            [
                p + F * 0.033 + Z * 0.015,
                p + F * 0.058 + Z * 0.011,
                p + F * 0.067 - Z * 0.016,
            ],
            w,
            0.007,
            salt,
            4,
        )


# A broad zygomatic arch narrows into the whisker pads.
def brow(t, v):
    z, rx, dep, d = profile(
        [
            (1.086, 0.068, 0.065, 0.702),
            (1.153, 0.16, 0.147, 0.681),
            (1.211, 0.197, 0.162, 0.655),
            (1.317, 0.168, 0.137, 0.64),
            (1.382, 0.131, 0.118, 0.613),
            (1.414, 0.021, 0.042, 0.611),
        ],
        t,
    )
    a = tau * v
    return (
        P(rx * cos(a), d + dep * sin(a), z),
        skull,
        uv(133 + 34 * cos(a), 104 - 58 * t),
    )


grid(22, 28, brow, front, True)
for s in sides:
    for i in range(86):
        t = r(0.172, 0.875)
        p = brow(t, (r(-0.39, 0.084) if s == 1 else r(0.419, 0.803)))[0]
        tuft(
            p,
            P(s * r(0.011, 0.06), -r(0.049, 0.129), -r(0.043, 0.118)),
            r(0.009, 0.019),
            skull,
            rng.choice([rear, front, ash, front]),
            (133, 83),
        )
    w = group(f"Tuft.{s}")

    def ear(t, v):
        l, e, z, rad, depth = profile(
            [
                (0.106, 0.614, 1.3, 0.086, 0.069),
                (0.139, 0.603, 1.397, 0.078, 0.054),
                (0.174, 0.578, 1.485, 0.047, 0.029),
                (0.201, 0.559, 1.573, 0.002, 0.002),
            ],
            t,
        )
        a = tau * v
        return (
            P(l * s + rad * cos(a), e + depth * sin(a), z),
            w,
            uv(112 + 11 * cos(a), 61 - 35 * t),
        )

    grid(13, 16, ear, front, True)

    def pinna(t, v):
        p = ear(t * 0.776 + 0.126, 0.059 + 0.382 * v)[0]
        return p + F * 0.004, w, (v, t)

    grid(12, 10, pinna, rose, True)
    for v in [0.065, 0.438]:
        rod([pinna(i / 5, v)[0] for i in range(6)], w, 0.012, bone, 8)
    for i in range(23):
        tuft(
            ear(r(0.184, 0.88), r(0.02, 0.48))[0],
            P(s * r(0.008, 0.057), 0.016, r(0.031, 0.076)),
            0.005,
            w,
            rng.choice([front, bone, umber]),
        )
    for i in range(7):
        tuft(
            ear(0.891, r(0, 1))[0],
            P(s * r(0.006, 0.039), -r(0.022, 0.059), r(0.039, 0.093)),
            0.003,
            w,
            black,
        )
    # The iris fits between the rising corners of the almond-shaped lids.
    eye = P(0.091 * s, 0.792, 1.251)
    axis = Q(Z, s * 0.371)
    ex, ey = axis @ X, axis @ F
    oval(eye, ex * 0.054, ey * 0.021, Z * 0.039, black, skull, 20, 12)
    center = eye + ey * 0.011
    oval(center, ex * 0.037, ey * 0.016, Z * 0.032, iris, skull, 22, 14)
    oval(center + ey * 0.015, ex * 0.008, ey * 0.003, Z * 0.031, jet, skull, 14, 9)
    oval(
        center + ey * 0.017 + Z * 0.012 - ex * 0.01,
        ex * 0.006,
        ey * 0.003,
        Z * 0.006,
        glint,
        skull,
        8,
        6,
    )
    for sign in sides:
        ps = [
            eye
            + s * ex * ((t - 0.5) * 0.111)
            + ey * (0.018 * sin(pi * t))
            + Z * (sign * 0.032 * sin(t * pi) + (t - 0.5) * 0.027)
            for t in [i / 6 for i in range(7)]
        ]
        rod(ps, group(f"Lid.{s}") if sign == 1 else skull, 0.009, black, 10, 0.53)
        rod(
            [p + Z * sign * 0.013 - ey * 0.008 for p in ps],
            skull,
            0.012,
            ash if sign > 0 else bone,
            10,
            0.37,
        )
    for j in range(3):
        rod(
            [
                eye + Z * (0.048 + 0.014 * j),
                eye + P(0.051 * s, -0.032, 0.057 + 0.014 * j),
                P(s * 0.181, 0.641, 1.303 + j * 0.018),
            ],
            skull,
            0.009,
            black,
        )
        rod(
            [
                eye + Z * 0.036,
                P(0.126 * s, 0.78, 1.349),
                P(s * (0.172 + j * 0.032), 0.719, 1.424 + 0.013 * j),
            ],
            skull,
            0.002,
            salt,
        )
    pad = P(0.047 * s, 0.807, 1.164)
    oval(pad, X * 0.062, F * 0.073, Z * 0.051, front, skull, 18, 12, uv(140, 107))
    for i in range(13):
        p = pad + P(0.024 * s, 0.058, r(-0.021, 0.026))
        rod(
            [
                p,
                p + P(0.056 * s, 0.041, 0.02),
                p + P(0.179 * s, 0.043, r(-0.022, 0.04)),
                p + P(r(0.214, 0.324) * s, -r(0, 0.114), r(-0.124, 0.025)),
            ],
            skull,
            0.0017,
            rng.choice([salt, bone, umber]),
            10,
        )
        oval(p, X * 0.003, Y * 0.003, Z * 0.004, black, skull, 6, 4)
    rod(
        [
            P(0, 0.871, 1.131),
            pad + P(0.017 * s, 0.049, -0.041),
            P(0.096 * s, 0.783, 1.122),
        ],
        skull,
        0.007,
        black,
    )
    oval(P(s * 0.025, 0.874, 1.194), X * 0.014, Y * 0.009, Z * 0.008, black, skull)
for i in range(4):
    rod(
        [
            P((i - 1.5) * 0.007, 0.827, 1.247),
            P((i - 1.5) * 0.016, 0.858, 1.213),
            P((i - 1.5) * 0.018, 0.873, 1.189),
        ],
        skull,
        0.016,
        ash,
    )
oval(P(0, 0.871, 1.19), X * 0.036, Y * 0.017, Z * 0.017, rose, skull, 20, 10)
rod([P(0, 0.885, 1.193), P(0, 0.88, 1.174), P(0, 0.871, 1.135)], skull, 0.013, black)
oval(P(0, 0.791, 1.111), X * 0.083, Y * 0.076, Z * 0.031, bone, group("Jaw"))
for i in range(90):
    p = P(r(-0.137, 0.137), r(0.539, 0.664), r(0.934, 1.125))
    tuft(
        p,
        P(p.x * 0.29, 0.017, r(-0.084, -0.211)),
        r(0.008, 0.019),
        group("Scuff"),
        rng.choice([bone, front, ash, salt, front]),
        (106, 125),
    )
# Driftwood fins pivot flush to the back. Longitudinal grain follows each split.
for i in range(4):
    a = P(0, 0.241 - 0.24 * i, 1.028 - 0.012 * i)
    w = group(f"Keel.{i}")

    def fin(t, v):
        x, y, z, width = profile(
            [
                (0, 0.031, -0.125, 0.182),
                (0.01, -0.083, 0.067, 0.121),
                (0.021, -0.164, 0.224, 0.064),
                (0.027, -0.274, 0.318, 0.032),
                (0.033, -0.369, 0.348, 0.002),
            ],
            t,
        )
        ang = tau * v
        return (
            a + P(x + width * 0.385 * cos(ang), y + width * sin(ang), z) * 0.738**i,
            w,
            uv(229 + t * 63 + 12 * sin(ang), 139 - 92 * t),
        )

    grid(20, 16, fin, front, True)
    for j in range(10):
        rod(
            [fin(k / 8, j / 10 + r(-0.02, 0.02))[0] for k in range(9)],
            w,
            r(0.003, 0.009),
            rng.choice([bone, ash, umber]),
            13,
        )
    for j in range(9):
        p = fin(r(0.167, 0.519), r(0, 1))[0]
        oval(p, X * 0.017, Y * 0.023, Z * 0.018, bone, w, 8, 5)
        oval(p + Z * 0.01, X * 0.012, Y * 0.015, Z * 0.01, umber, w, 7, 4)


def train(t):
    u = min(t * 8, 7.999)
    i = int(u)
    return mix(f"Train.{i}", f"Train.{min(7,i+1)}", ease(u - i))


tube(
    lambda t: path(tail, t),
    lambda t: 0.073 - 0.053 * t,
    train,
    rear,
    42,
    12,
    patch(187, 213, 15, 143),
)
for i in range(19):
    a = i * tau / 19
    start = r(0.016, 0.534)
    length = r(0.451, 0.81)
    # A few larger blades stream beyond the chain of gas bladders.
    wake = {2: 1.44, 6: 1.56, 9: 1.37, 14: 1.48}.get(i)
    if wake:
        length = wake - start

    def strip(t, v):
        u = start + length * t
        p = path(tail, min(u, 1)) + P(0.21, 0.994, 0.032) * max(0, u - 1)
        if wake and u > 1:
            lag = (u - 1) / (wake - 1)
            p += Z * (0.038 * sin(tau * lag) + lag * (0.132 + 0.062 * cos(a)))
            p += X * lag * (0.109 * cos(2 * a) + 0.067 * sin(tau * lag + a))
        b = a + u * 3.72
        x = P(cos(b), sin(b), 0.4 * sin(2 * b))
        center = (
            p
            + x * (0.109 + 0.047 * sin(t * tau * 1.53 + a))
            + Z * (0.061 * cos(3 * tau * t + a) - 0.06)
        )
        return (
            center
            + P(0.65 * cos(b + 0.9), 0.321 * sin(b), cos(b + t * 12))
            * (v - 0.5)
            * 0.135
            * sin(pi * t) ** 0.64
            + Z * 0.021 * sin(pi * v),
            train(u),
            uv(407 + 14 * v, 206 + t * 205),
        )

    grid(54 if wake else 32, 5, strip, rear if i % 3 else moss)
    tube(
        lambda t: strip(t, 0.5)[0],
        0.006,
        lambda t: train(start + length * t),
        umber,
        24,
        4,
    )
    for j in range(2):
        t = r(0.106, 0.649)
        p = strip(t, 0.5)[0]
        oval(
            p, X * 0.036, Y * 0.054, Z * 0.035, honey, train(start + t * length), 10, 7
        )
mesh = bpy.data.meshes.new("Driftwood tabby")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Keel Cat · Veil Coast Frontier", mesh)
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
actor.modifiers.new("Kelp", "ARMATURE").object = rig

print("mesh", len(verts), 2 * len(faces))
counts = dict(Idle=118, Move=32, Attack=74, Hit=20, Victory=84, Yield=57)


def pose(name, t, p, key, beat):
    def act(a, b, c, d):
        return beat("Attack", a / 74, b / 74, c / 74, d / 74)

    run = float(name == "Move")
    stalk = act(3, 23, 28, 38)
    spring = act(28, 37, 40, 51)
    reach = act(30, 40, 44, 68)
    recoil = beat("Hit", 0, 0.26, 0.334, 1)
    bow = beat("Yield", 0.071, 0.867)
    high = beat("Victory", 0.04, 0.363, 0.638, 0.981)
    shift = P(
        0.018 * sin(p),
        -0.061 * stalk + 0.431 * reach,
        -0.046
        + 0.011 * cos(2 * p)
        - 0.118 * stalk
        - 0.149 * bow
        - 0.103 * reach
        - 0.068 * recoil,
    )
    key("Root", Q(), shift)
    key(
        "Scuff",
        Q(
            X,
            0.044 * sin(p)
            + 0.247 * stalk
            + 0.265 * reach
            + 0.45 * bow
            - 0.135 * high
            - 0.113 * recoil,
        ),
    )
    key(
        "Head",
        Q(Z, 0.218 * sin(p) + 0.183 * recoil - 0.195 * bow)
        @ Q(
            X,
            -0.049 * sin(2 * p)
            - 0.149 * stalk
            - 0.291 * reach
            + 0.183 * bow
            - 0.267 * high,
        ),
    )
    key("Jaw", Q(X, 0.457 * spring + 0.386 * high + 0.093 * recoil))
    for s in sides:
        key(
            f"Tuft.{s}",
            Q(
                Y,
                s
                * (
                    0.411 * stalk
                    + 0.264 * bow
                    + 0.193 * recoil
                    + 0.106 * sin(p * 3 + s)
                ),
            ),
        )
        key(
            f"Lid.{s}",
            Q(),
            -Z
            * (
                0.046 * beat("Idle", 0.231, 0.252, 0.261, 0.288)
                + 0.038 * bow
                + 0.013 * spring
            ),
        )
    for n in legs:
        fore = n.startswith("Fore")
        s = 1 if n.endswith(".1") else -1
        side = s if fore else -s
        step = run * max(0, side * sin(p)) ** 2
        plantstep = act(29, 39, 46, 55) if fore else act(36, 46, 52, 64)
        lift = act(28, 35, 36, 40) if fore else act(40, 42, 43, 46)
        back = act(46, 49, 51, 55) if fore else act(55, 59, 61, 64)
        offset = P(
            s * (0.067 * bow + 0.052 * stalk),
            0.116 * side * run * cos(p) + (0.574 if fore else 0.334) * plantstep,
            0.107 * step + 0.116 * lift + 0.086 * back,
        )
        plant(legs, key, n, offset - shift)
    for i in range(4):
        key(
            f"Keel.{i}",
            Q(
                X,
                -0.087
                + 0.061 * sin(p + i * 0.381)
                - 0.563 * act(5 + i * 2, 16 + i * 2, 40, 52 + i * 2)
                - 0.561 * bow
                + 0.189 * high,
            ),
        )
    for i in range(8):
        swing = act(8 + i * 2, 21 + i * 2, 27 + i * 2, 46 + i * 2)
        key(
            f"Train.{i}",
            Q(
                Z,
                0.047 * sin(p - i * 0.59)
                + 0.128 * swing
                - 0.092 * reach
                + 0.083 * recoil
                + 0.034 * high
                - 0.065 * bow,
            )
            @ Q(
                X,
                (
                    (
                        0.116 * bow
                        + 0.085 * stalk
                        + 0.091 * reach
                        + 0.061 * high
                        + 0.042 * recoil
                    )
                    if not i
                    else (-0.233 * bow if i == 4 else 0)
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
