"""Pew Rail Ram. Hollow Abbey | turned walnut, layered brocade and crimped locks."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 52873
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(4188)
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
            (
                patch[0] + 0.033 * cos(a) * sin(pi * u),
                patch[1] + 0.028 * sin(a) * sin(pi * u) + 0.041 * (u - 0.5),
            ),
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


front = paint("Abbey cloth", folder / "march-concepts/pew_rail_ram.webp")
back = paint("Crimped locks", folder / "march-back-paintings/pew_rail_ram-rear.webp")
for m in (front, back):
    s = m.node_tree.nodes["Principled BSDF"]
    s.inputs["Roughness"].default_value = 0.782
    s.inputs["Specular IOR Level"].default_value = 0.194


def uv(x, y):
    return (x / 607, 1 - y / 607)


walnut = back.copy()
walnut.name = "Waxed walnut"
shader = walnut.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.326
shader.inputs["Specular IOR Level"].default_value = 0.311
base = material("Cream", (0.516, 0.39, 0.288))
shade = material("Umbra", (0.158, 0.098, 0.057))
wool = material("Linen", (0.326, 0.231, 0.158))
flax = material("Flax", (0.529, 0.383, 0.235))
trim = material("Gold braid", (0.568, 0.307, 0.101))
trim.metallic = 0.291
red = material("Piping", (0.117, 0.009, 0.012))
bark = material("End grain", (0.089, 0.026, 0.009))
ridge = material("Chamfer", (0.174, 0.047, 0.012))
wood = material("Carved recess", (0.038, 0.012, 0.007))
hoof = material("Hoof", (0.044, 0.028, 0.019))
iris = material("Copper iris", (0.202, 0.091, 0.023))
black = material("Pupil", (0.009, 0.004, 0.002))
mouth = material("Lip", (0.053, 0.028, 0.019))
ear = material("Fawn", (0.266, 0.122, 0.084))
rose = material("Nostril", (0.237, 0.113, 0.083))
white = material("Reflection", (0.983, 0.907, 0.815))
for m in (bark, ridge, wood, hoof):
    m.roughness = 0.287
for m in (iris, black):
    m.roughness = 0.182
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = V((0, 0, 0))
bones["Root"].tail = Z * 0.211


def joint(n, a, b, parent="Root"):
    j = bones.new(n)
    j.head = a
    j.tail = b
    j.parent = bones[parent]


root = V((0, 0.076, 0.941))
neck = V((0, -0.457, 1.196))
head = V((0, -0.891, 1.604))
poll = head + Z * 0.138
tail = V((0, 0.805, 1.194))
hinge = head + V((0, -0.094, -0.11))
sides = (-1, 1)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.19
joint("Neck", neck, head)
joint("Head", head, head - Y * 0.26 - Z * 0.129, "Neck")
joint("Jaw", hinge, hinge - Y * 0.208 - Z * 0.044, "Head")
joint("Tail", tail, tail + Y * 0.249 - Z * 0.348)
legs = {}
eyes = {}
ears = {}
for s in sides:
    k = f".{s}"
    eyes[s] = head + V((s * 0.134, -0.167, 0.044))
    ears[s] = head + V((s * 0.141, 0.003, 0.013))
    joint("Eye" + k, eyes[s], eyes[s] - Y * 0.053, "Head")
    joint("Ear" + k, ears[s], ears[s] + V((s * 0.188, 0.063, -0.054)), "Head")
    joint(
        "Beard" + k,
        head + V((s * 0.102, -0.071, -0.089)),
        head + V((s * 0.127, -0.038, -0.347)),
        "Head",
    )
    for i in range(4):
        p = V((s * 0.366, -0.279 + 0.327 * i, 1.304))
        joint(f"Drape.{i}" + k, p, p + V((s * 0.091, 0.047, -0.446)))
        joint(
            f"Fringe.{i}" + k,
            p + V((s * 0.091, 0.047, -0.446)),
            p + V((s * 0.081, 0.067, -0.681)),
            f"Drape.{i}" + k,
        )
    for f in sides:
        label = ("Fore" if f < 0 else "Hind") + k
        a = V((s * 0.204, -0.426, 0.987)) if f < 0 else V((s * 0.203, 0.602, 0.924))
        b = V((s * 0.247, -0.341, 0.563)) if f < 0 else V((s * 0.272, 0.862, 0.506))
        c = V((s * 0.24, -0.558, 0.151)) if f < 0 else V((s * 0.251, 0.694, 0.146))
        h = c - Y * 0.119 - Z * 0.11
        joint(label, a, b)
        joint(label + ".Lower", b, c, label)
        joint(label + ".Foot", c, h, label + ".Lower")
        legs[label] = (a, b, c, h, s, f)
bpy.ops.object.mode_set(mode="OBJECT")
rngf = rng.uniform


def bead(p, r, m, w, n=8):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def line(p, q, r, w, m, steps=1, l=5, arc=Z * 0):
    tube(lambda t: p.lerp(q, t) + arc * sin(pi * t), r, w, m, steps, l)


def bristle(p, d, r, w, m, curve=-Z * 0.006):
    line(p, p + d, lambda t: r * (1 - t) ** 1.58 + 0.00009, w, m, 3, 4, curve)


def hoop(p, d, r, t, w, m):
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    tube(lambda u: p + r * (a * cos(tau * u) + b * sin(tau * u)), t, w, m, 17, 6)


body = group("Root")
neckw = group("Neck")
skull = group("Head")
jaw = group("Jaw")


# Crimp in two perpendicular planes so locks catch light all along their tips.
def lock(p, d, r, w, shade=back, steps=6):
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    phase = tau * rng.random()
    x0, y0 = rngf(342, 378), rngf(267, 327)

    def curl(t, v):
        k = tau * v + t * 0.901
        amp = 0.703 + 0.269 * sin(11 * t + phase)
        path = (
            p
            + d * t
            + r * (a * 0.463 * sin(9 * t + phase) * t + b * 0.513 * sin(5 * t))
        )
        size = r * (1 - t) ** 0.72 * amp
        return (
            path + size * (a * cos(k) + b * 0.691 * sin(k)),
            w,
            uv(x0 + 13 * sin(k), y0 + 46 * t + 12 * cos(k)),
        )

    grid(steps, 5, curl, shade)
    if rng.random() < 0.41:
        bristle(
            p + d * 0.18,
            d * 0.921 + a * r,
            r * 0.131,
            w,
            rng.choice([base, flax, wool]),
            b * r * 0.431,
        )


# Broad chest, high withers, curved belly and shorter haunch.
sections = [
    (-0.871, 1.087, 0.058, 0.123),
    (-0.782, 1.103, 0.256, 0.357),
    (-0.522, 1.069, 0.383, 0.483),
    (-0.176, 0.994, 0.361, 0.427),
    (0.196, 0.977, 0.379, 0.431),
    (0.541, 1.016, 0.366, 0.407),
    (0.789, 1.029, 0.303, 0.352),
    (0.926, 1.018, 0.163, 0.233),
    (0.979, 1.028, 0.024, 0.061),
]


def trunk(t, a):
    y, z, x, r = [smooth([p[i] for p in sections], t * 8) for i in range(4)]
    return V((x * sin(a), y, z + r * cos(a)))


grid(
    35,
    44,
    lambda t, v: (
        trunk(t, tau * v),
        body,
        uv(346 + 21 * sin(tau * v), 296 + 73 * t + 13 * cos(tau * v)),
    ),
    back,
)
for t in (0, 1):
    oval(
        trunk(t, 0) * 0.5 + trunk(t, pi) * 0.5,
        X * 0.094,
        Y * 0.093,
        Z * 0.149,
        back,
        body,
        12,
        9,
        uv(332, 328),
    )
for i in range(373):
    t = rngf(0.061, 0.971)
    a = rngf(0.61, 5.67)
    if 0.317 < t < 0.663 and abs(a - pi) > 1.141:
        continue
    n = V((sin(a), 0.21 if t > 0.5 else -0.32, cos(a)))
    p = trunk(t, a)
    lock(
        p - n * 0.039,
        V((rngf(-0.023, 0.023), rngf(-0.023, 0.071), -rngf(0.093, 0.169))) + n * 0.056,
        rngf(0.032, 0.076),
        body,
    )


# Neck ruff, falling skirt and narrower locks close to the chin.
def mane(t, v):
    a = tau * v
    p = neck.lerp(head, t)
    r = 0.353 - 0.184 * t + 0.046 * sin(4 * t)
    return (
        p + V((r * sin(a), r * cos(a) * 0.781, r * cos(a) * 0.821)),
        neckw,
        uv(338 + 28 * sin(a), 295 + 78 * (1 - t) + 20 * cos(a)),
    )


grid(23, 32, mane, back, True)
for i in range(397):
    t = rngf(0, 0.97)
    v = rngf(0.011, 0.981)
    p = mane(t, v)[0]
    n = (p - neck.lerp(head, t)).normalized()
    lock(
        p - n * 0.035,
        V((rngf(-0.031, 0.031), rngf(-0.084, 0.041), -rngf(0.103, 0.247))) + n * 0.104,
        rngf(0.031, 0.079),
        neckw,
        base if i % 5 == 0 else back,
    )
for i in range(126):
    a = tau * rng.random()
    n = V((sin(a), -0.673, 0.729 * cos(a)))
    p = V((0.286 * sin(a), -0.684, 1.209 + 0.272 * cos(a)))
    lock(
        p,
        n * 0.063 - Z * rngf(0.134, 0.237),
        rngf(0.038, 0.077),
        neckw,
        base if i % 4 == 0 else back,
    )
tailw = group("Tail")
line(
    tail,
    tail + V((0, 0.216, -0.337)),
    lambda t: 0.117 - 0.065 * t,
    tailw,
    wool,
    16,
    12,
    Y * 0.096,
)
for i in range(82):
    u = rngf(0.083, 0.981)
    p = tail + V((rngf(-0.077, 0.077), 0.214 * u + 0.096 * sin(u * pi), -0.346 * u))
    lock(
        p,
        V((rngf(-0.034, 0.034), 0.092, -rngf(0.128, 0.233))),
        rngf(0.026, 0.074),
        tailw,
    )
# Forelegs and projecting rear hocks, hoof wall split at the toe.
for label, (a, b, c, h, s, f) in legs.items():
    for j, (p, q, r0, r1) in enumerate(
        ((a, b, 0.167 if f < 0 else 0.203, 0.091), (b, c, 0.085, 0.062))
    ):
        w = group(label if j == 0 else label + ".Lower")
        d = (q - p).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)

        def muscle(t, v):
            angle = v * tau
            r = (1 - t) * r0 + r1 * t + (0.034 if j == 0 else -0.012) * sin(pi * t)
            o = p.lerp(q, t) + Y * (-0.061 if j == 0 and f > 0 else -0.018) * sin(
                pi * t
            )
            return (
                o + r * (x * cos(angle) + y * (1.168 - j * 0.114) * sin(angle)),
                w,
                uv(407 + 10 * cos(angle), 373 + j * 57 + 63 * t + 6 * sin(angle)),
            )

        grid(14, 16, muscle, back)
        for p0, r in ((p, r0), (q, r1)):
            oval(p0, X * r, Y * r * 1.076, Z * r, back, w, 13, 8, uv(405, 419))
        for i in range(82 if j == 0 else 47):
            t = rngf(0.036, 0.846 if j == 1 else 0.941)
            v = rng.random()
            o = muscle(t, v)[0]
            n = x * cos(tau * v) + y * sin(tau * v)
            lock(
                o - n * 0.017,
                (d + n * 0.322) * rngf(0.092, 0.186) * (0.534 if j else 1),
                rngf(0.021, 0.058) * (0.491 if j else 1),
                w,
                steps=5,
            )
    w = group(label + ".Foot")
    oval(c - Z * 0.037, X * 0.079, Y * 0.066, Z * 0.061, back, w, 14, 9, uv(402, 448))
    for side in sides:

        def toe(t, v):
            a = tau * v
            r = 0.042 * (1 - 0.312 * t)
            z = 0.00037 + 0.11 * t
            return (
                V(
                    (
                        c.x + side * (r + 0.003) + r * cos(a),
                        c.y - 0.059 + 0.039 * t + (0.113 - 0.037 * t) * sin(a),
                        z,
                    )
                ),
                w,
                (v, t),
            )

        grid(8, 18, toe, hoof)
        for t in (0, 1):

            def sole(u, v):
                p = toe(t, v)[0]
                o = (toe(t, 0)[0] + toe(t, 0.5)[0]) * 0.5
                return o.lerp(p, u), w, (u, v)

            grid(1, 18, sole, hoof, t > 0)
        tube(lambda u: toe(0.846, u)[0], 0.0036, w, shade, 18, 4)
        bead(c + V((side * 0.033, 0.059, -0.026)), 0.021, hoof, w)
# The poll broadens behind the eyes. The bridge descends into a warm
# muzzle split by a philtrum and turned nostrils.
face_sections = [
    (0.136, 0.004, 0.039, 0.051),
    (0.058, 0.028, 0.163, 0.17),
    (-0.116, 0.026, 0.171, 0.163),
    (-0.201, 0.008, 0.147, 0.134),
    (-0.302, -0.043, 0.112, 0.086),
    (-0.394, -0.081, 0.097, 0.069),
    (-0.457, -0.092, 0.063, 0.049),
    (-0.474, -0.099, 0.021, 0.013),
]


def face(t, v):
    y, z, x, r = [smooth([p[i] for p in face_sections], t * 7) for i in range(4)]
    a = v * tau
    return (
        head + V((x * sin(a), y, z + r * cos(a))),
        skull,
        uv(358 + 10 * sin(a) + 2 * cos(21 * t), 271 + 31 * t - 4 * cos(a)),
    )


grid(36, 33, face, back, True)
for j in range(141):
    t = rngf(0.194, 0.691)
    v = rngf(-0.21, 0.21)
    if t > 0.337 and abs(v) > 0.122:
        continue
    q = face(t, v)[0]
    bristle(
        q,
        V((0.016 * sin(tau * v), -0.034, -0.011)),
        rngf(0.0024, 0.0083),
        skull,
        rng.choice([wool, flax, base]),
        0.005 * Z,
    )

oval(
    head + V((0, -0.287, -0.144)),
    X * 0.104,
    Y * 0.165,
    Z * 0.058,
    front,
    jaw,
    26,
    13,
    uv(464, 124),
)
oval(head + V((0, -0.434, -0.09)), X * 0.089, Y * 0.051, Z * 0.044, rose, skull, 23, 12)
line(
    head - Y * 0.482 - Z * 0.083,
    head - Y * 0.469 - Z * 0.143,
    0.0036,
    skull,
    mouth,
    6,
    5,
    -Y * 0.003,
)
for s in sides:
    k = f".{s}"
    p = head + V((s * 0.057, -0.471, -0.088))
    oval(p, X * 0.021, Y * 0.009, Z * 0.009, black, skull, 15, 9)
    line(
        p - X * s * 0.025,
        p + X * s * 0.026 + Z * 0.009,
        0.0047,
        skull,
        ear,
        11,
        6,
        Z * 0.012,
    )
    line(
        head - Y * 0.469 - Z * 0.142,
        head + V((s * 0.096, -0.349, -0.138)),
        0.0061,
        skull,
        mouth,
        11,
        7,
        -Z * 0.012 + X * s * 0.036 - Y * 0.012,
    )
    # Down along the edge of the muzzle.
    line(
        head + V((0, -0.462, -0.146)),
        head + V((s * 0.095, -0.344, -0.142)),
        0.007,
        jaw,
        wool,
        12,
        6,
        -Z * 0.023 + X * s * 0.039 - Y * 0.013,
    )
    for j in range(15):
        q = head + V(
            (s * rngf(0.073, 0.093), rngf(-0.426, -0.387), rngf(-0.127, -0.092))
        )
        bristle(q, V((s * 0.054, -0.019, rngf(-0.032, 0.019))), 0.0017, skull, flax)
    p = eyes[s]
    d = V((s * 0.844, -0.526, 0.107)).normalized()
    x = V((s * 0.526, 0.844, 0)).normalized()
    bead(p, 0.046, mouth, skull, 18)
    ew = group("Eye" + k)
    oval(p + d * 0.018, x * 0.037, d * 0.033, Z * 0.028, iris, ew, 18, 12)
    oval(p + d * 0.047, x * 0.027, d * 0.007, Z * 0.008, black, ew, 18, 10)
    bead(p + d * 0.052 + Z * 0.009 - x * 0.009, 0.0047, white, ew)
    for sign in sides:

        def lid(t):
            a = t * 2 - 1
            return (
                p
                + x * 0.056 * a
                + d * 0.041 * (1 - a * a)
                + Z * (0.007 * a + 0.023 * sign * sin(pi * t) ** 0.74)
            )

        tube(lid, 0.0083, skull, mouth, 15, 6)
        tube(lambda t: lid(t) + Z * sign * 0.014, 0.012, skull, wool, 15, 6)
    for i in range(13):
        q = p + V((s * rngf(-0.014, 0.021), rngf(-0.051, 0.023), 0.042))
        lock(q, V((s * 0.014, 0.062, 0.029)), 0.018, skull, steps=4)
    pin = ears[s]

    def leaf(t, v):
        width = sin(t * pi) ** 0.733
        p = pin + V(
            (
                s * 0.202 * t,
                0.099 * t - 0.024 * v * width,
                -0.061 * t + 0.051 * width * cos(pi * v),
            )
        )
        return p, group("Ear" + k), uv(412 + 27 * t, 112 + 8 * v)

    grid(17, 9, leaf, ear, s < 0)
    for v in (0, 1):
        tube(
            lambda t: leaf(t, v)[0],
            lambda t: 0.014 - 0.012 * t,
            group("Ear" + k),
            wool,
            14,
            6,
        )
    for i in range(31):
        q = head + V((s * rngf(0.026, 0.112), rngf(-0.17, -0.036), -0.139))
        lock(
            q,
            V((s * 0.043, 0.019, -rngf(0.138, 0.259))),
            rngf(0.021, 0.044),
            group("Beard" + k),
        )
for i in range(93):
    q = poll + V((rngf(-0.127, 0.127), rngf(-0.172, 0.046), rngf(0.004, 0.052)))
    lock(
        q,
        V((rngf(-0.051, 0.051), -0.093, -rngf(0.02, 0.096))),
        rngf(0.018, 0.047),
        skull,
    )
# Lathe-cut collars, ogees and a returning hook along each spiral. The
# wood UVs follow the arc of the painted arch, preserving its grain.
for s in sides:
    pts = [
        head + V((s * x, y, z))
        for x, y, z in [
            (0.082, 0.009, 0.119),
            (0.226, 0.039, 0.259),
            (0.374, 0.006, 0.309),
            (0.514, -0.037, 0.241),
            (0.614, -0.077, 0.082),
            (0.622, -0.093, -0.061),
            (0.588, -0.124, -0.202),
            (0.528, -0.192, -0.291),
            (0.432, -0.319, -0.258),
            (0.409, -0.368, -0.117),
            (0.451, -0.361, -0.058),
        ]
    ]

    def horn(t):
        return smooth(pts, t * 10)

    def radius(t):
        return smooth(
            [
                0.112,
                0.136,
                0.141,
                0.125,
                0.094,
                0.059,
                0.064,
                0.052,
                0.041,
                0.021,
                0.00051,
            ],
            10 * t,
        ) + sum(
            height * max(0, 1 - abs((t - at) / width) ** 2) ** 2
            for at, width, height in [
                (0.384, 0.011, 0.009),
                (0.411, 0.013, 0.021),
                (0.433, 0.012, 0.011),
                (0.561, 0.043, 0.038),
                (0.603, 0.018, 0.023),
                (0.661, 0.012, 0.019),
                (0.687, 0.008, 0.011),
            ]
        )

    def timber(t, v):
        a = tau * v
        d = (horn(t + 0.0001) - horn(t - 0.0001)).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)
        p = horn(t) + radius(t) * (x * cos(a) + y * sin(a))
        phase = 2.04 - 3.192 * t
        return (
            p,
            skull,
            uv(
                363 + (42 + 11 * cos(a)) * cos(phase),
                94 - (64 + 13 * cos(a)) * sin(phase) + 4 * sin(a),
            ),
        )

    grid(112, 24, timber, walnut)
    for t in (
        0.131,
        0.367,
        0.389,
        0.418,
        0.446,
        0.526,
        0.586,
        0.619,
        0.646,
        0.671,
        0.699,
    ):
        tube(
            lambda v: timber(t, v)[0],
            0.0046,
            skull,
            wood if t < 0.411 or t > 0.59 else ridge,
            31,
            5,
        )
    for i in range(23):
        tube(
            lambda t: timber(0.064 + 0.874 * t, i / 23 + 0.011 * sin(15 * t + i))[0],
            lambda t: 0.0019 * (1 - t) + 0.00029,
            skull,
            ridge if i % 3 == 1 else bark,
            31,
            4,
        )
# Seatcloth crosses the spine in two staggered valances. A repeating gold
# quatrefoil and knotted fringe follow the actual hem during the charge.
for s in sides:
    k = f".{s}"
    for layer in range(2):

        def hem(u, t):
            y = -0.423 + 1.224 * u + 0.042 * t + 0.031 * t * sin(tau * u)
            phase = 39 * u + 1.77 * t
            pleat = (
                0.016 * sin(phase)
                + 0.008 * sin(phase * 2 + 0.631)
                + 0.009 * sin(phase * 3)
            )
            r = 0.424 + 0.039 * layer + pleat - 0.067 * ease((u - 0.738) / 0.249)
            high = (
                1.489
                + 0.115 * (1 - u) ** 5
                - 0.071 * u
                + 0.043 * layer
                + 0.02 * cos(13 * u)
                + 0.543 * pleat
            )
            low = (
                0.592
                + 0.142 * u
                + 0.194 * layer
                + 0.066 * cos(8 * u + layer)
                - 0.027 * sin(19 * u) ** 4
                - 0.057 * pleat
            )
            a = min(1, t / 0.586) * pi * 0.5
            x = s * r * (sin(a) + 0.018 * sin(t * 14) * sin(a) ** 4)
            z = (
                high
                - 0.442 * (1 - cos(a))
                + (low + 0.442 - high) * max(0, (t - 0.586) / 0.414)
            )
            p = V((x, y, z))
            q = min(3, max(0, u * 3.75 - 0.375))
            j = min(2, int(q))
            hemweight = ease((t - 0.647) / 0.321)
            upper = ease(t / 0.511)
            w = tuple(
                (f"Drape.{i}" + k, r * (1 - hemweight) * upper)
                for i, r in ((j, 1 - q + j), (j + 1, q - j))
            )
            if upper < 1:
                w += (("Root", 1 - upper),)
            else:
                w += tuple(
                    (f"Fringe.{i}" + k, r * hemweight)
                    for i, r in ((j, 1 - q + j), (j + 1, q - j))
                )
            if layer:
                return p, w, uv(211 - 48 * u + 6 * sin(phase), 200 + 92 * t + 4 * u)
            return p, w, uv(211 - 63 * u, 245 + 55 * t + 7 * sin(phase))

        grid(86, 24, hem, front, s > 0)
        for h in (0.849, 0.958, 0.991):
            tube(
                lambda u: hem(u, h)[0],
                0.0047,
                lambda u: hem(u, h)[1],
                flax if h != 0.958 else red,
                136,
                5,
            )
        for u in (0, 1):
            tube(lambda t: hem(u, t)[0], 0.007, lambda t: hem(u, t)[1], red, 27, 5)
        for i in range(79):
            u = (i + 0.41) / 79
            p, w, _ = hem(u, 0.996)
            braid = V(
                (s * rngf(-0.011, 0.023), rngf(-0.012, 0.023), rngf(-0.103, -0.056))
            )
            bead(p, 0.008, trim if layer else red, w, 6)
            line(
                p,
                p + braid,
                lambda t: 0.0064 - 0.003 * t,
                w,
                flax if layer else red,
                4,
                4,
                s * X * 0.005,
            )
            bristle(
                p + braid * 0.699,
                braid * 0.528 + Y * 0.014,
                0.005,
                w,
                trim if layer else wool,
            )
        for i in range(9):
            u = (i + 0.5) / 9
            for j in range(4):
                a = tau * j / 4

                def petal(v):
                    t = tau * v
                    h = u + 0.017 * (cos(a) * (1 + cos(t)) + 0.531 * sin(a) * sin(t))
                    b = 0.744 + 0.039 * (
                        sin(a) * (1 + cos(t)) - 0.531 * cos(a) * sin(t)
                    )
                    p, w, _ = hem(h, b)
                    return p + X * s * 0.003, w

                tube(lambda t: petal(t)[0], 0.0029, lambda t: petal(t)[1], trim, 11, 4)
            p, w, _ = hem(u, 0.744)
            bead(p, 0.008, trim, w, 7)
mesh = bpy.data.meshes.new("Seatcloth")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Pew Rail Ram · Hollow Abbey", mesh)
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
actor.modifiers.new("Bench", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=90, Move=28, Attack=78, Hit=22, Victory=72, Yield=56)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)
    idle = name == "Idle"
    trot = name == "Move"

    def charge(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    wind = charge(1, 11, 17, 26)
    rail = charge(17, 34, 39, 68)
    press = charge(22, 34, 35, 48)
    pitch = charge(9, 25, 39, 57)
    up = charge(34, 43, 46, 61)
    hit = beat("Hit", 0, 0.207, 0.323, 1)
    listen = beat("Idle", 0.181, 0.347, 0.498, 0.713)
    victory = beat("Victory", 0.068, 0.273, 0.697, 0.949)
    toss = beat("Victory", 0.297, 0.413, 0.537, 0.752)
    knelt = beat("Yield", 0.16, 0.764)
    sink = beat("Yield", 0.47, 1)
    breath = idle * sin(p)
    bob = trot * sin(2 * p)
    sway = trot * sin(p)
    shift = V(
        (
            0.032 * sway
            - 0.079 * wind
            + 0.027 * press
            + 0.076 * hit
            - 0.03 * victory * sin(2 * p)
            + 0.036 * sink,
            0.118 * wind
            - 0.781 * rail
            - 0.066 * press
            + 0.103 * hit
            - 0.066 * toss
            + 0.083 * knelt,
            0.019 * breath
            + 0.026 * bob
            - 0.05 * wind
            - 0.097 * rail
            - 0.073 * press
            + 0.064 * up
            - 0.107 * hit
            + 0.028 * toss
            - 0.176 * knelt
            - 0.042 * sink,
        )
    )
    spin = (
        Q(
            Z,
            0.039 * sway
            + 0.066 * wind
            + 0.071 * press
            - 0.092 * hit
            + 0.116 * toss
            - 0.046 * sink,
        )
        @ Q(Y, 0.067 * wind + 0.047 * sway - 0.116 * hit + 0.072 * sink)
        @ Q(
            X,
            0.064 * bob
            - 0.094 * wind
            + 0.116 * press
            - 0.126 * up
            + 0.076 * hit
            - 0.047 * toss
            + 0.183 * knelt,
        )
    )
    key("Root", spin, shift)
    key(
        "Neck",
        Q(
            X,
            0.046 * breath
            + 0.078 * bob
            - 0.131 * wind
            + 0.486 * pitch
            + 0.163 * press
            - 0.213 * up
            + 0.159 * hit
            - 0.213 * victory
            + 0.087 * toss
            + 0.289 * knelt,
        )
        @ Q(Z, 0.09 * listen - 0.082 * wind - 0.11 * hit + 0.208 * toss + 0.132 * sink),
    )
    key(
        "Head",
        Q(
            X,
            -0.024 * breath
            - 0.053 * bob
            + 0.136 * wind
            + 0.347 * pitch
            + 0.091 * press
            - 0.186 * up
            - 0.227 * hit
            + 0.052 * victory
            - 0.137 * toss
            + 0.311 * sink,
        )
        @ Q(
            Z,
            0.196 * listen
            + 0.112 * wind
            - 0.097 * up
            + 0.153 * hit
            + 0.107 * victory * sin(3 * p),
        )
        @ Q(Y, 0.113 * listen - 0.101 * press + 0.127 * toss + 0.169 * sink),
    )
    key(
        "Jaw",
        Q(
            X,
            0.054 * listen
            + 0.039 * wind
            + 0.042 * up
            + 0.063 * hit
            + 0.127 * toss
            + 0.021 * sink,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.054 * breath
            + 0.167 * bob
            + 0.094 * wind
            + 0.217 * rail
            + 0.161 * hit
            + 0.079 * victory
            + 0.113 * knelt,
        )
        @ Q(
            Y,
            0.163 * listen
            + 0.147 * sway
            + 0.128 * up
            + 0.114 * hit
            + 0.261 * victory * sin(3 * p),
        ),
    )
    for s in sides:
        k = f".{s}"
        flick = beat(
            "Idle",
            0.314 + s * 0.103,
            0.353 + s * 0.103,
            0.388 + s * 0.103,
            0.464 + s * 0.103,
        )
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.187 * breath
                    + 0.071 * bob
                    + 0.304 * flick
                    + 0.331 * wind
                    + 0.241 * press
                    - 0.269 * up
                    + 0.317 * hit
                    - 0.237 * toss
                    + 0.31 * knelt
                ),
            ),
        )
        key(
            "Eye" + k,
            Q(
                Z,
                -0.147 * listen
                + 0.081 * sway
                + 0.167 * wind
                - 0.117 * pitch
                - 0.152 * hit
                + 0.107 * victory
                + 0.11 * sink,
            ),
        )
        key(
            "Beard" + k,
            Q(
                X,
                0.051 * breath
                - 0.138 * bob
                + 0.118 * wind
                - 0.286 * pitch
                + 0.231 * up
                - 0.116 * hit
                + 0.167 * toss
                - 0.196 * sink,
            ),
        )
        for j in range(4):
            ripple = idle * sin(p + j * 0.77) * 0.021 + trot * 0.109 * sin(
                p * 2 + 0.91 * j
            )
            key(
                f"Drape.{j}" + k,
                Q(
                    Y,
                    -s
                    * (
                        0.046 * abs(ripple)
                        + 0.083 * rail
                        + 0.019 * press
                        + 0.064 * hit
                        + 0.031 * victory
                        + 0.096 * knelt
                    ),
                )
                @ Q(
                    X,
                    ripple
                    + 0.081 * wind
                    + 0.129 * rail
                    - 0.097 * press
                    + 0.058 * hit
                    + 0.056 * toss
                    - 0.126 * knelt,
                ),
            )
            key(
                f"Fringe.{j}" + k,
                Q(
                    X,
                    0.17 * idle * sin(p + j * 0.87)
                    + 0.284 * trot * sin(p * 2 + j * 0.91 - 1.16)
                    + 0.136 * wind
                    + 0.237 * rail
                    - 0.367 * press
                    + 0.157 * up
                    - 0.241 * hit
                    + 0.163 * victory
                    - 0.127 * knelt,
                ),
            )
    # A single fore hoof folds under the brisket. The other three support
    # the weight until the diagonal pair pushes off.
    for label, (a, b, c, h, s, end) in legs.items():
        fore = end < 0
        phase = p + pi * (s * end < 0)
        gait = max(0, sin(phase)) ** 2 * trot
        lift = advance = 0
        if name == "Attack":
            lead = s * end < 0
            if fore and s == 1:
                lift = 0.151 * charge(4, 11, 16, 23)
                advance = -0.242 * charge(5, 14, 16, 23)
            for i in range(2):
                start = 16 + 9 * i + 4 * (not lead)
                retract = 44 + 12 * i + 6 * lead
                q = ease((f - start) / 5)
                r = ease((f - retract) / 6)
                lift += 0.137 * sin(pi * q) + 0.094 * sin(pi * r)
                advance += 0.393 * (q - r)
        target = c + V(
            (
                0.036 * gait * s + 0.08 * s * knelt,
                0.144 * cos(phase) * trot
                - advance
                + (-0.172 if fore else 0.178) * knelt,
                0.131 * gait + lift,
            )
        )
        start = root + shift + spin @ (a - root)
        u = b - a
        v = c - b
        axis = target - start
        n = axis.normalized()
        slide = n * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= slide
        pole = V((s * (0.173 + 0.386 * knelt), 1, 0.091))
        pole = (pole - n * n.dot(pole)).normalized()
        d = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        elbow = n * d + pole * max(0, u.length_squared - d * d) ** 0.5
        top = u.rotation_difference(elbow)
        lower = v.rotation_difference(axis - elbow)
        key(label, spin.inverted() @ top, spin.inverted() @ slide)
        key(label + ".Lower", top.inverted() @ lower)
        key(label + ".Foot", lower.inverted() @ Q(X, 0.276 * gait + 1.061 * lift))


bake(rig, tuple(counts.values()), pose)
