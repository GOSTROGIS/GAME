"""Thistle Charger. Thorny seedheads snagged deep in double fleece."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 54007
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(1871)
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


front = paint("Bramble", folder / "march-concepts/thistle_charger.webp")
back = paint(
    "Thistle fleece", folder / "march-back-paintings/thistle_charger-rear.webp"
)
for m in (front, back):
    s = m.node_tree.nodes["Principled BSDF"]
    s.inputs["Roughness"].default_value = 0.782
    s.inputs["Specular IOR Level"].default_value = 0.194


def uv(x, y):
    return (x / 560, 1 - y / 560)


horn = front.copy()
horn.name = "Damson horn"
shader = horn.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.326
shader.inputs["Specular IOR Level"].default_value = 0.311
base = material("Cream", (0.516, 0.39, 0.288))
shade = material("Umbra", (0.158, 0.098, 0.057))
wool = material("Linen", (0.326, 0.231, 0.158))
flax = material("Flax", (0.529, 0.383, 0.235))
lip = material("Horn rim", (0.137, 0.054, 0.104))
deep = material("Horn furrow", (0.023, 0.009, 0.012))
spike = material("Thorn", (0.21, 0.107, 0.051))
vine = material("Husk", (0.085, 0.037, 0.018))
burr = material("Burr", (0.163, 0.031, 0.11))
seed = material("Pollen", (0.479, 0.145, 0.362))
plum = material("Thistle down", (0.262, 0.057, 0.169))
hoof = material("Hoof", (0.044, 0.028, 0.019))
iris = material("Amber iris", (0.681, 0.336, 0.041))
black = material("Pupil", (0.009, 0.004, 0.002))
mouth = material("Lip", (0.053, 0.028, 0.019))
ear = material("Fawn", (0.266, 0.122, 0.084))
rose = material("Nostril", (0.114, 0.085, 0.078))
white = material("Reflection", (0.983, 0.907, 0.815))
for m in (lip, deep, hoof):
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
    eyes[s] = head + V((s * 0.148, -0.182, 0.044))
    ears[s] = head + V((s * 0.141, 0.055, -0.021))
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
        joint(f"Burr.{i}" + k, p, p + V((s * 0.091, 0.047, -0.446)))
        joint(
            f"Lock.{i}" + k,
            p + V((s * 0.091, 0.047, -0.446)),
            p + V((s * 0.081, 0.067, -0.681)),
            f"Burr.{i}" + k,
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
    x0, y0 = rngf(254, 332), rngf(142, 269)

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
        uv(289 + 21 * sin(tau * v), 161 + 73 * t + 13 * cos(tau * v)),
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
        V((rngf(-0.023, 0.023), rngf(-0.023, 0.071), -rngf(0.14, 0.25))) + n * 0.056,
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
        uv(267 + 28 * sin(a), 150 + 78 * (1 - t) + 20 * cos(a)),
    )


grid(23, 32, mane, back, True)
for i in range(397):
    t = rngf(0, 0.97)
    v = rngf(0.011, 0.981)
    p = mane(t, v)[0]
    n = (p - neck.lerp(head, t)).normalized()
    lock(
        p - n * 0.035,
        V((rngf(-0.031, 0.031), rngf(-0.084, 0.041), -rngf(0.143, 0.291))) + n * 0.104,
        rngf(0.027, 0.065),
        neckw,
        burr if i % 9 == 0 else back,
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
        V((rngf(-0.034, 0.034), 0.092, -rngf(0.157, 0.315))),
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
                uv(340 + 10 * cos(angle), 373 + j * 57 + 63 * t + 6 * sin(angle)),
            )

        grid(14, 16, muscle, back)
        for p0, r in ((p, r0), (q, r1)):
            oval(p0, X * r, Y * r * 1.076, Z * r, back, w, 13, 8, uv(339, 419))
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
        uv(444 + 21 * t + 7 * sin(a) + 2 * cos(21 * t), 53 + 31 * t - 4 * cos(a)),
    )


grid(36, 33, face, front, True)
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
# Sweep a narrowing helix. The sheath darkens at transverse growth checks.
for s in sides:

    def spiral(t):
        a = 2.488 - 8.201 * t
        r = 0.286 - 0.182 * t - 0.083 * ease((t - 0.57) / 0.43)
        return head + V(
            (
                s
                * (
                    0.386
                    + r * cos(a)
                    + 0.057 * t
                    - 0.049 * (1 - ease(t / 0.12))
                    + 0.021 * ease((t - 0.58) / 0.42)
                ),
                0.067
                + 0.139 * sin(4 * t)
                - 0.053 * t
                - 0.141 * ease((t - 0.615) / 0.385),
                -0.009 + r * sin(a),
            )
        )

    def radius(t):
        return (
            (0.111 - 0.059 * t)
            * (1 - 0.973 * ease((t - 0.773) / 0.227))
            * (1 + 0.043 * sin(55 * pi * t))
        )

    def glaze(t, v):
        a = 2.488 - 8.201 * t
        r = 53 + 8 * cos(v * tau)
        return uv(352 + r * cos(a), 86 - r * sin(a))

    tube(spiral, radius, skull, horn, 166, 19, glaze)
    # Socket the broad base in the poll. The uppermost ring and the
    # bulb share a radius and pass through each other before the seam.
    seat = spiral(0)
    axis = (spiral(0.0001) - seat).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)
    oval(
        seat - axis * 0.021,
        x * 0.119,
        y * 0.119,
        axis * 0.121,
        horn,
        skull,
        27,
        14,
        uv(355, 42),
    )
    hoop(seat, axis, 0.117, 0.009, skull, deep)
    for j in range(25):
        t = 0.027 + j / 27.5
        p = spiral(t)
        d = (spiral(t + 0.001) - spiral(t - 0.001)).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)

        def ring(q, o):
            c = q * tau
            return (
                p
                + (x * cos(c) + y * sin(c)) * radius(t) * 1.027
                + d * (o + 0.006 * sin(c * 3 + j) + 0.003 * cos(c * 5))
            )

        tube(lambda q: ring(q, 0), radius(t) * 0.058, skull, lip, 25, 5)
        tube(lambda q: ring(q, 0.006), radius(t) * 0.031, skull, deep, 21, 4)
        for k in range(3):
            q = rng.random()
            bristle(ring(q, 0), d * rngf(0.015, 0.043), 0.003, skull, deep, d * 0)
    # Perianth sits in a cage of thorns. The flowers and the long, snagged
    # locks below pivot together at the roots, with delayed motion at the tip.
    for i in range(4):
        label = f"Burr.{i}.{s}"
        end = f"Lock.{i}.{s}"

        def sprig(p, d, w, size):
            a = d.normalized()
            x = a.orthogonal().normalized()
            y = a.cross(x)
            q = p + d
            line(p, q, size * 0.214, w, vine, 7, 6, Y * 0.017)
            for j in range(7):
                c = j * 2.399
                t = 0.11 + j * 0.12
                bristle(
                    p + d * t + Y * 0.017 * sin(pi * t),
                    size * (x * cos(c) + y * sin(c) - a * 0.5),
                    size * 0.18,
                    w,
                    spike,
                )
            oval(q, x * size, y * size, a * size * 1.171, burr, w, 11, 7)
            for j in range(29):
                c = 2.399 * j
                n = x * cos(c) + y * sin(c)
                u = j / 29
                r = (1 - (u * 1.7 - 0.78) ** 2) ** 0.5
                b = q + size * (n * r + a * (u * 1.7 - 0.78))
                if j < 16:
                    bristle(
                        b,
                        size * (n * rngf(0.6, 1.15) + a * rngf(0.5, 0.88)),
                        size * 0.169,
                        w,
                        vine if j % 3 else spike,
                    )
                else:
                    bristle(
                        b,
                        size * (n * 0.52 + a * rngf(0.63, 1.02)),
                        size * 0.219,
                        w,
                        plum if j % 3 else seed,
                    )

        for j in range(3):
            a = 0.13 + j * 0.618 + rngf(-0.119, 0.134)
            t = 0.319 + i * 0.169 + rngf(-0.041, 0.041)
            n = V((s * sin(a), 0.156, cos(a)))
            p = trunk(t, s * a)
            sprig(
                p - n * 0.04,
                n * rngf(0.198, 0.253) - Y * rngf(0.042, 0.132),
                mix("Root", label, 0.52),
                rngf(0.029, 0.049),
            )
        for j in range(61):
            t = 0.314 + i * 0.17 + rngf(-0.083, 0.092)
            a = rngf(0.18, 1.981)
            n = V((s * sin(a), 0.229, cos(a)))
            p = trunk(t, s * a) - n * 0.042
            w = mix("Root", label, ease(a * 0.56))
            lock(
                p,
                n * 0.153 + Y * rngf(0.047, 0.126) - Z * rngf(0.241, 0.414),
                rngf(0.039, 0.081),
                w,
                back if j % 12 else burr,
            )
        for j in range(14):
            x = s * rngf(0.337, 0.453)
            p = V((x, -0.241 + i * 0.318 + rngf(-0.129, 0.12), 1.062))
            d = V((0.027 * s, rngf(0.032, 0.184), -rngf(0.316, 0.565)))

            def wisps(t, v):
                r = 0.036 * (1 - t) ** 0.58
                c = v * tau
                return (
                    p
                    + d * t
                    + V(
                        (
                            s * 0.067 * sin(3 * t + j * 0.047) + r * cos(c),
                            r * sin(c) + 0.016 * sin(15 * t + j),
                            0.025 * cos(9 * t),
                        )
                    ),
                    mix(label, end, ease((t - 0.211) * 1.74)),
                    uv(291 + 19 * sin(c) + 13 * cos(j), 243 + 61 * t),
                )

            grid(10, 5, wisps, burr if j % 11 == 1 else back)
# Splayed, prostrate guard locks across the withers. Alternate handedness
# down the parting so the painted nap follows the spine from both views.
for s in sides:
    for j in range(347):
        a = rngf(0.001, 1.692)
        v = rngf(0.184, 0.927)
        n = V((s * sin(a), 0.189, cos(a)))
        p = trunk(v, s * a) - n * 0.021
        d = V((s * 0.103 * cos(a), rngf(0.074, 0.211), -0.101 * sin(a))) + n * rngf(
            0.068, 0.145
        )
        lock(p, d, rngf(0.026, 0.061), body, back if j % 13 else shade, 5)
    for j in range(49):
        q = head + V((s * rngf(0.053, 0.128), rngf(-0.056, 0.091), rngf(0.123, 0.192)))
        lock(
            q,
            V((s * 0.046, -0.087, rngf(0.029, 0.081))),
            rngf(0.017, 0.046),
            skull,
            back,
            4,
        )
    for j in range(68):
        q = head + V((s * rngf(0.042, 0.125), rngf(-0.165, -0.084), rngf(0.082, 0.141)))
        lock(
            q,
            V((s * 0.06, rngf(0.065, 0.138), rngf(0.037, 0.081))),
            rngf(0.018, 0.033),
            skull,
            back,
            4,
        )
    for j in range(33):
        p = head + V(
            (s * rngf(0.09, 0.133), rngf(-0.179, -0.035), rngf(-0.083, -0.009))
        )
        lock(
            p,
            V((s * 0.064, 0.053, -rngf(0.071, 0.186))),
            rngf(0.019, 0.036),
            skull,
            back,
            5,
        )
mesh = bpy.data.meshes.new("Seedheads")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Thistle Charger · The Graven Road", mesh)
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
actor.modifiers.new("Briar", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=104, Move=28, Attack=78, Hit=20, Victory=80, Yield=58)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)
    idle = name == "Idle"
    trot = name == "Move"
    charge = lambda a, b, c, d: beat("Attack", a / 78, b / 78, c / 78, d / 78)
    prickle = charge(2, 6, 15, 20)
    lower = charge(12, 22, 34, 45)
    run = charge(19, 34, 38, 69)
    thrust = charge(27, 34, 34, 41)
    toss = charge(35, 45, 47, 59)
    spasm = beat("Hit", 0, 0.209, 0.283, 0.711)
    recoil = beat("Hit", 0.203, 0.461, 0.556, 1)
    flick = beat("Idle", 0.297, 0.372, 0.448, 0.639)
    stamp = beat("Victory", 0.039, 0.214, 0.652, 0.783)
    sky = beat("Victory", 0.283, 0.491, 0.639, 0.971)
    knelt = beat("Yield", 0.116, 0.597)
    sink = beat("Yield", 0.487, 0.881)
    breath = sin(p) * idle
    bob = sin(2 * p) * trot
    sway = sin(p) * trot
    pulse = sin(f * 0.782) * run
    shudder = sin(f * 1.716) * prickle
    shift = V(
        (
            0.033 * sway
            + 0.012 * shudder
            - 0.076 * spasm
            + 0.061 * stamp
            + 0.026 * sink,
            0.108 * prickle
            - 0.793 * run
            - 0.086 * thrust
            + 0.116 * recoil
            - 0.056 * sky
            + 0.091 * knelt,
            0.014 * breath
            + 0.047 * bob
            - 0.057 * prickle
            - 0.064 * lower
            - 0.072 * thrust
            + 0.018 * pulse
            - 0.111 * spasm
            + 0.033 * sky
            - 0.168 * knelt
            - 0.009 * sink,
        )
    )
    spin = (
        Q(Z, 0.053 * sway + 0.019 * shudder + 0.079 * spasm + 0.144 * sink)
        @ Q(
            Y,
            0.047 * sway
            - 0.064 * stamp
            + 0.027 * prickle
            + 0.114 * recoil
            - 0.122 * sink,
        )
        @ Q(
            X,
            0.079 * bob
            + 0.124 * lower
            + 0.067 * thrust
            - 0.132 * toss
            + 0.136 * spasm
            - 0.082 * sky
            + 0.219 * knelt,
        )
    )
    key("Root", spin, shift)
    key(
        "Neck",
        Q(
            X,
            0.032 * breath
            - 0.027 * flick
            + 0.157 * bob
            - 0.159 * prickle
            + 0.512 * lower
            + 0.109 * thrust
            - 0.194 * toss
            + 0.187 * spasm
            - 0.132 * recoil
            + 0.166 * stamp
            - 0.449 * sky
            + 0.358 * knelt,
        )
        @ Q(
            Z,
            0.205 * flick
            + 0.048 * shudder
            + 0.061 * sway
            + 0.148 * spasm
            + 0.166 * stamp * sin(2 * p)
            + 0.229 * sink,
        ),
    )
    key(
        "Head",
        Q(
            X,
            -0.018 * breath
            + 0.076 * flick
            - 0.077 * bob
            + 0.085 * prickle
            + 0.848 * lower
            + 0.168 * thrust
            - 0.169 * toss
            + 0.244 * recoil
            - 0.339 * spasm
            + 0.254 * stamp
            - 0.246 * sky
            + 0.394 * sink,
        )
        @ Q(
            Y,
            -0.123 * flick
            - 0.047 * shudder
            + 0.051 * sway
            - 0.195 * recoil
            + 0.233 * stamp * sin(3 * p)
            + 0.243 * sink,
        )
        @ Q(Z, -0.047 * flick - 0.061 * sway - 0.221 * recoil - 0.066 * sink),
    )
    key(
        "Jaw",
        Q(
            X,
            0.029 * breath
            + 0.052 * prickle
            + 0.071 * (1 + bob) * trot
            + 0.166 * toss
            + 0.131 * recoil
            + 0.178 * sky
            + 0.037 * knelt,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.061 * breath
            + 0.139 * bob
            + 0.467 * lower
            - 0.144 * prickle
            + 0.338 * spasm
            + 0.49 * sky
            + 0.277 * knelt,
        )
        @ Q(
            Y,
            0.178 * flick
            + 0.227 * sway
            + 0.133 * shudder
            + 0.147 * pulse
            - 0.127 * recoil
            + 0.373 * stamp * sin(3 * p)
            + 0.576 * sink,
        ),
    )
    for s in sides:
        k = f".{s}"
        key(
            "Eye" + k,
            Q(
                Z,
                0.167 * flick
                - 0.078 * sway
                + 0.087 * prickle
                + 0.134 * spasm
                + 0.082 * stamp,
            )
            @ Q(X, 0.034 * breath - 0.196 * lower + 0.135 * sky + 0.182 * knelt),
        )
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.062 * breath
                    + 0.144 * bob
                    + 0.174 * shudder
                    - 0.284 * lower
                    + 0.172 * recoil
                    + 0.219 * stamp
                    + 0.396 * sink
                ),
            )
            @ Q(
                Z,
                s
                * (
                    0.398 * flick
                    + 0.044 * sway
                    + 0.326 * prickle
                    - 0.129 * toss
                    - 0.417 * spasm
                    + 0.207 * sky
                ),
            ),
        )
        key(
            "Beard" + k,
            Q(
                X,
                0.068 * breath
                + 0.161 * bob
                - 0.112 * prickle
                - 0.448 * lower
                + 0.197 * thrust
                + 0.262 * toss
                - 0.322 * recoil
                + 0.183 * stamp
                + 0.174 * sky
                - 0.39 * knelt,
            ),
        )
        for i in range(4):
            delay = i * 0.663 + s * 0.448
            shake = sin(f * 1.716 - delay) * prickle
            stream = trot * sin(2 * p - delay) + sin(f * 0.827 - delay) * run
            gust = (
                0.049 * idle * sin(p - delay)
                + 0.194 * stream
                + 0.417 * shake
                + 0.273 * thrust
                - 0.267 * toss
                + 0.314 * spasm
                - 0.195 * recoil
                + 0.228 * stamp * sin(3 * p - delay)
                + 0.128 * knelt
            )
            key(
                f"Burr.{i}" + k,
                Q(X, gust)
                @ Q(
                    Y,
                    -s
                    * (
                        0.074 * sway
                        + 0.336 * shake
                        + 0.162 * lower
                        + 0.172 * recoil
                        + 0.214 * sky
                        + 0.19 * knelt
                    ),
                ),
            )
            key(
                f"Lock.{i}" + k,
                Q(
                    X,
                    -0.463 * gust
                    + 0.312 * run
                    + 0.155 * trot * sin(2 * p - delay - 0.503)
                    + 0.141 * recoil
                    - 0.138 * sky
                    + 0.087 * sink,
                ),
            )
    for label, (a, b, c, h, s, end) in legs.items():
        fore = end < 0
        phase = p + pi * (s * end < 0)
        gait = max(0, sin(phase)) ** 2 * trot
        lift = advance = 0
        if name == "Attack":
            # Two rapid diagonal pushes. The second pair catches up after impact.
            for j in range(2):
                start = 16 + 9 * j + 4 * (s * end > 0)
                backstep = 41 + 13 * j + 6 * (s * end < 0)
                step = ease((f - start) / 5)
                retreat = ease((f - backstep) / 6)
                lift += 0.163 * sin(pi * step) + 0.098 * sin(pi * retreat)
                advance += 0.402 * (step - retreat)
        if name == "Victory" and fore:
            lift = (
                0.211 * beat("Victory", 0.052, 0.164, 0.192, 0.239)
                if s < 0
                else 0.186 * beat("Victory", 0.25, 0.311, 0.338, 0.398)
            )
            advance = -0.676 * lift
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
