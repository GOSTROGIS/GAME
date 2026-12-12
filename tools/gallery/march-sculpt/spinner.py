"""Vellum Spinner. Hollow Abbey | layered illuminated folios, quill feet and weighted silk."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 22816
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(7164)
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


front = paint("Abbey vellum", folder / "march-concepts/vellum_spinner.webp")
back = paint("Sewn leaves", folder / "march-back-paintings/vellum_spinner-rear.webp")
for m in (front, back):
    s = m.node_tree.nodes["Principled BSDF"]
    s.inputs["Roughness"].default_value = 0.782
    s.inputs["Specular IOR Level"].default_value = 0.194


def uv(x, y):
    return (x / 607, 1 - y / 607)


shell = material("Nut brown", (0.068, 0.037, 0.022))
hoof = material("Quill", (0.021, 0.011, 0.009))
gloss = material("Black lacquer", (0.006, 0.003, 0.002))
dark = material("Mouth", (0.012, 0.005, 0.004))
edge = material("Sienna", (0.179, 0.091, 0.046))
band = material("Rubbed bronze", (0.338, 0.171, 0.071))
flake = material("Raw flax", (0.413, 0.298, 0.194))
trim = material("Bone paper", (0.631, 0.444, 0.253))
silk = material("Silk", (0.786, 0.627, 0.431))
white = material("Reflection", (0.893, 0.831, 0.741))
for m, k in [(shell, 0.452), (hoof, 0.261), (gloss, 0.143), (band, 0.371)]:
    m.roughness = k
band.metallic = 0.439
silk.use_nodes = True
bs = silk.node_tree.nodes["Principled BSDF"]
bs.inputs["Emission Color"].default_value = (0.592, 0.392, 0.144, 1)
bs.inputs["Emission Strength"].default_value = 0.55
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


thorax = V((0, -0.346, 0.576))
abd = V((0, 0.436, 0.811))
face = V((0, -0.688, 0.631))
joint("Thorax", thorax, thorax - Y * 0.18)
joint("Head", face + Y * 0.157, face, "Thorax")
joint("Book", abd - Y * 0.436, abd, "Thorax")
joint("Spindle", abd + Y * 0.49, abd + Y * 0.684 - Z * 0.091, "Book")
legs = {}


def tag(i, s):
    return f"Leg.{i}.{s}"


for s in (-1, 1):
    for i, (ax, ay, kx, ky, kz, tx, ty) in enumerate(
        [
            (0.146, -0.505, 0.469, -0.923, 0.773, 0.708, -1.281),
            (0.204, -0.442, 0.842, -0.769, 1.021, 1.211, -0.818),
            (0.247, -0.264, 0.911, 0.081, 0.931, 1.334, 0.291),
            (0.219, -0.147, 0.748, 0.594, 0.714, 1.006, 1.103),
        ]
    ):
        a = V((ax * s, ay, 0.542))
        k = V((kx * s, ky, kz))
        h = V((tx * s, ty, 0.00046))
        n = tag(i, s)
        legs[n] = (a, k, h)
        joint(n, a, k, "Thorax")
        joint(n + ".Tarsus", k, h, n)
    joint(
        f"Palp.{s}",
        face + V((0.143 * s, -0.106, -0.041)),
        face + V((0.235 * s, -0.341, -0.147)),
        "Head",
    )
    joint(
        f"Fang.{s}",
        face + V((0.057 * s, -0.193, -0.03)),
        face + V((0.053 * s, -0.298, -0.144)),
        "Head",
    )
    joint(
        f"Flyleaf.{s}",
        abd + V((0.174 * s, 0.054, 0.312)),
        abd + V((0.458 * s, 0.101, 0.161)),
        "Book",
    )
for i in range(17):
    joint(
        f"Snare.{i}",
        V(((i - 8) * 0.0087, -0.746, 0.553)),
        V(((i - 8) * 0.0087, -0.746, 0.589)),
    )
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


# Alternating stilt pairs, each with a ribbed femur, ink well and split nib.
for n, (a, k, h) in legs.items():
    side = 1 if a.x > 0 else -1
    upper = group(n)
    lower = group(n + ".Tarsus")
    for p, r, w in [(a, 0.087, upper), (k, 0.061, upper)]:
        bead(p, r, shell, w, 14)
    knuckle = k.lerp(h, 0.417) + V((side * 0.079, 0.027, 0.074))
    for j, (p, q, w, thick) in enumerate(
        [(a, k, upper, 0.079), (k, knuckle, lower, 0.051), (knuckle, h, lower, 0.041)]
    ):
        direction = q - p
        d = direction.normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)

        def shaft(t):
            return p.lerp(q, t) + X * side * (0.017 if j == 2 else -0.013) * sin(pi * t)

        def radius(t):
            if j == 2:
                return thick * (1 - t**1.318) ** 0.893 + 0.00041
            return thick * (0.847 + 0.196 * sin(pi * t) - 0.292 * t)

        def skin(t, u):
            A = tau * u
            return shaft(t) + radius(t) * (x * cos(A) + y * sin(A)) * (
                1 + 0.071 * cos(6 * A)
            )

        tube(shaft, radius, w, hoof if j == 2 else shell, 12, 12)
        if j == 1:
            bead(q, 0.052, hoof, w, 12)
        for t in ([0.059, 0.15, 0.882, 0.931] if j < 2 else [0.026, 0.094, 0.67]):
            hoop(
                shaft(t),
                d,
                radius(t) * 0.966,
                0.0062 if j < 2 else 0.004,
                w,
                band if t < 0.08 or t == 0.67 else edge,
            )
        for i in range(10 if j < 2 else 5):
            u = i / 0.97 / (10 if j < 2 else 5)

            def rib(t, v):
                z = 0.083 + t * (0.772 if j < 2 else 0.642)
                v0 = u + (0.084 if j != 2 else 0.046) * (v - 0.5) * (1 - 0.618 * t)
                return (
                    skin(z, v0) + (skin(z, v0) - shaft(z)) * 0.123 * sin(v * pi),
                    w,
                    uv(221 + 9 * v - 21 * t, 259 + 33 * t),
                )

            grid(6, 3, rib, front if j < 2 and i % 3 != 0 else edge, False)
        for i in range(56 if j == 0 else 29):
            u = rng.random()
            t = rngf(0.06, 0.914 if j < 2 else 0.573)
            o = skin(t, u)
            v = (o - shaft(t)).normalized()
            L = rngf(0.034, 0.177) * (1 if j < 2 else 0.601)
            bristle(
                o - v * 0.007,
                (d + v * rngf(0.271, 0.645)) * L,
                rngf(0.004, 0.012),
                w,
                rng.choice([edge, hoof, flake, shell, flake]),
                v * 0.006,
            )
        if j == 2:
            for v in (0.233, 0.743):
                tube(
                    lambda t: skin(0.566 + 0.417 * t, v),
                    lambda t: 0.004 * (1 - t) + 0.0002,
                    w,
                    band,
                    9,
                    4,
                )
            bead(skin(0.691, 0.233), 0.007, gloss, w)
# Thorax, carapace fluting and low ocular cluster.
chest = group("Thorax")
skull = group("Head")
book = group("Book")
oval(thorax, X * 0.307, Y * 0.413, Z * 0.259, shell, chest, 31, 16)
for i in range(6):
    u = i * 0.394 + 0.354
    p = thorax + Y * 0.331 * cos(u) + Z * 0.155 * sin(u)
    oval(
        p,
        X * (0.107 + 0.172 * sin(u)),
        Y * 0.157,
        Z * 0.106,
        front,
        chest,
        21,
        9,
        uv(214, 261),
    )
for s in (-1, 1):
    for i in range(6):
        a = thorax + V((s * 0.283, -0.219 + i * 0.084, 0.029))
        line(
            a,
            thorax + V((s * 0.079, -0.207 + i * 0.066, 0.207)),
            0.021,
            chest,
            edge,
            7,
            6,
            (Z + s * X) * 0.024,
        )
oval(
    face + Y * 0.037,
    X * 0.221,
    Y * 0.286,
    Z * 0.198,
    front,
    skull,
    37,
    22,
    uv(156, 245),
)
oval(face - Z * 0.063, X * 0.197, Y * 0.232, Z * 0.146, shell, skull, 26, 15)
oval(face - Y * 0.182 - Z * 0.086, X * 0.138, Y * 0.092, Z * 0.064, dark, skull, 22, 13)
for s in (-1, 1):
    for j, (x, z, r) in enumerate(
        [
            (0.057, 0.046, 0.048),
            (0.149, 0.061, 0.033),
            (0.121, -0.005, 0.026),
            (0.129, 0.121, 0.021),
        ]
    ):
        y = 0.286 * max(0, 1 - (x / 0.221) ** 2 - (z / 0.198) ** 2) ** 0.5
        p = face + V((s * x, 0.037 - y, z))
        d = V((s * x / 0.221**2, -y / 0.286**2, z / 0.198**2)).normalized()
        bead(p, r * 1.234, shell, skull, 16)
        hoop(p + d * r * 0.647, d, r * 0.97, r * 0.147, skull, band)
        center = p + d * r * 0.713
        bead(center, r, gloss, skull, 21)
        for a, b, sz in [(-0.32, 0.409, 0.142), (0.041, 0.633, 0.061)]:
            bead(center + (d + X * a + Z * b).normalized() * r, r * sz, white, skull)
    for j in range(61):
        th = rngf(0.187, 1.359)
        ph = rngf(-0.094, 0.994)
        p = face + V(
            (
                s * 0.218 * sin(th) * cos(ph),
                0.037 - 0.288 * cos(th) * cos(ph),
                0.199 * sin(ph),
            )
        )
        if p.z - face.z < 0.124 and th < 0.978:
            continue
        bristle(
            p,
            V((s * rngf(0.002, 0.028), 0.034, rngf(0.007, 0.039))),
            0.0041,
            skull,
            rng.choice([shell, edge, flake]),
            Z * 0.005,
        )
    for label, pts, r in [
        (
            "Palp",
            [
                (0.143, -0.106, -0.041),
                (0.209, -0.222, -0.037),
                (0.218, -0.324, -0.137),
                (0.174, -0.348, -0.209),
            ],
            0.049,
        ),
        (
            "Fang",
            [
                (0.057, -0.193, -0.03),
                (0.064, -0.299, -0.088),
                (0.068, -0.317, -0.151),
                (0.027, -0.283, -0.251),
            ],
            0.063,
        ),
    ]:
        w = group(f"{label}.{s}")
        points = [face + V((s * x, y, z)) for x, y, z in pts]

        def hook(t):
            return smooth(points, t * 3)

        tube(hook, lambda t: r * (1 - t**1.81) + 0.00039, w, hoof, 21, 13)
        for j in [0, 1]:
            bead(points[j], r * (1.18 - j * 0.23), shell, w, 14)
        for i in range(47):
            t = rngf(0.184, 0.512)
            u = rng.random() * tau
            v = X * cos(u) + Z * sin(u)
            bristle(
                hook(t) + v * r * 0.958,
                (v * 0.651 - Z) * rngf(0.029, 0.106) - Y * 0.027,
                rngf(0.005, 0.012),
                w,
                rng.choice([shell, edge, flake, hoof]),
                -Y * 0.009,
            )


# Leaf-shaped shell. Latitude increases from the ventral seam to the crown.
# Broken ridges in front of the median furrow.
for s in (-1, 1):
    for j in range(4):

        def ridge(t):
            th = s * (0.151 + j * 0.195 + t * 0.361)
            ph = 0.632 + t * 0.816 + 0.071 * j
            return face + V(
                (
                    0.224 * sin(th) * cos(ph),
                    0.037 - 0.292 * cos(th) * cos(ph),
                    0.197 * sin(ph),
                )
            )

        tube(ridge, lambda t: 0.002 + 0.006 * sin(t * pi), skull, edge, 9, 5)
        for i in range(3):
            bead(ridge(0.102 + i * 0.261), 0.009, band if j == 1 else shell, skull)
    for j in range(18):
        th = s * (1.18 + 0.032 * j)
        ph = 0.093 + 0.241 * sin(j * 0.71)
        p = face + V(
            (
                0.221 * sin(th) * cos(ph),
                0.037 - 0.286 * cos(th) * cos(ph),
                0.199 * sin(ph),
            )
        )
        bristle(
            p,
            V((s * 0.027, 0.084, 0.019 * cos(j))),
            0.009,
            skull,
            flake if j % 3 else shell,
            X * s * 0.012,
        )


def south(t, a, r=0):
    b = t * pi
    width = (0.491 + r) * sin(b) * (1 + 0.117 * sin(b))
    return abd + V(
        (
            width * sin(a),
            (0.643 + r) * sin(b) * cos(a) - 0.136 * cos(b),
            -(0.509 + r) * cos(b),
        )
    )


def pageweight(s, u):
    return mix("Book", f"Flyleaf.{s}", u)


def leather(t, v):
    return south(t, v * tau), book, uv(334 + 72 * sin(v * tau), 336 - 125 * t)


grid(25, 44, leather, back, True)
# Staggered shingled wraps. Each torn edge has its own contour, a curl,
# a rolled rim, and individual threads tying it to older sheets.
for row, (t0, count, height) in enumerate(
    [
        (0.151, 8, 0.268),
        (0.301, 10, 0.251),
        (0.448, 9, 0.235),
        (0.583, 8, 0.226),
        (0.719, 7, 0.217),
        (0.864, 6, 0.136),
    ]
):
    for k in range(count):
        mid = tau * (k + 0.527 * (row % 2)) / count
        broad = tau / count * rngf(0.586, 0.746)
        start = t0 + rngf(-0.024, 0.035)
        side = 1 if sin(mid) > 0 else -1
        spring = ease((row - 1) * 0.382) * abs(sin(mid)) ** 2
        xx = rngf(264, 335) if k % 2 else rngf(132, 226)
        yy = rngf(187, 274)
        ragged = [rngf(-0.009, 0.009) for i in range(33)]
        for i in range(3):
            ragged[rng.randint(2, 30)] += rngf(0.017, 0.046)

        def page(u, v):
            across = 2 * v - 1
            t = (
                start
                + height * u
                + (0.063 * abs(across) ** 1.361 + smooth(ragged, 32 * v)) * (1 - u) ** 2
            )
            a = mid + broad * (across + 0.295 * (u - 0.5) + 0.053 * sin(5 * v + k))
            r = (
                0.013
                + 0.033 * (1 - u)
                + 0.017 * sin(7 * v + row)
                + 0.007 * sin(26 * v + k + 4 * u)
                + 0.014 * sin(8 * u + v * 5) * abs(across)
                + 0.012 * (k % 2)
            )
            r += 0.043 * (1 - u) ** 5 * (0.617 + sin(13 * v + row))
            pos = south(t, a, r)
            return (
                pos,
                pageweight(side, spring * (1 - u) ** 2),
                uv(xx + (v - 0.5) * 86, yy + (1 - u) * 53 + 9 * v),
            )

        mat = back if k % 2 else front
        grid(7, 32, page, mat, True)

        def edgeof(v):
            return page(0, v)[0]

        tube(edgeof, 0.00291, lambda v: page(0, v)[1], trim if k % 3 else flake, 32, 4)
        for j in range(4):
            v = rngf(0.063, 0.944)
            p, w, _ = page(0, v)
            bristle(
                p,
                V((rngf(-0.013, 0.013), rngf(-0.013, 0.013), rngf(-0.071, -0.029))),
                0.0025,
                w,
                flake,
            )
            q, w2, _ = page(0.179, v)
            bead(q, 0.006, edge, w2, 6)
        # short stitch bars
        for j in range(4):
            v = 0.106 + j * 0.216
            p, w, _ = page(0.289, v)
            q = page(0.281, v + 0.074)[0]
            line(p, q, 0.003, w, edge, 3, 4, (p - abd).normalized() * 0.004)
        if k % 2 == 1:
            for j in range(3):
                v = 0.146 + j * 0.041

                def ochre(u):
                    p = page(v, 0.256 + 0.426 * u)[0]
                    return p + (p - abd).normalized() * (0.002 + 0.0006 * sin(u * 41))

                tube(ochre, 0.00148, page(v, 0.51)[1], edge, 12, 3)
# Spinnerets and webs spanning torn corners.
spindle = group("Spindle")
base = abd + V((0, 0.607, -0.089))
oval(base, X * 0.158, Y * 0.123, Z * 0.153, shell, spindle, 15, 11)
for s in (-1, 1):
    p = base + X * s * 0.053
    q = p + V((s * 0.034, 0.181, -0.128))
    line(p, q, lambda t: 0.059 - 0.049 * t, spindle, hoof, 11, 10, Z * 0.036)
    for j in range(25):
        bristle(
            p + V((rngf(-0.047, 0.047), 0.078, rngf(-0.041, 0.043))),
            V((s * 0.034, 0.123, -0.159)) * rngf(0.43, 1),
            0.006,
            spindle,
            rng.choice([edge, flake, shell]),
        )
    for j in range(11):
        a = s * rngf(0.37, 2.71)
        p = south(rngf(0.529, 0.839), a, 0.044)
        q = south(rngf(0.267, 0.466), a + rngf(-0.567, 0.567), 0.053)
        line(p, q, 0.00161, book, flake, 9, 4, V((sin(a), cos(a), -0.281)) * 0.155)
for s in (-1, 1):
    # Filaments stretch between the stitched cap and the page corners.
    for a in (0.67, 1.25, 2.02):
        top = south(0.951, a * s, 0.067)
        outer = south(0.584, (a + 0.13) * s, 0.109)
        rim = south(0.704, (a - 0.354) * s, 0.082)
        line(
            top, outer, 0.0021, book, flake, 8, 4, (X * s * sin(a) + Y * cos(a)) * 0.124
        )
        line(outer, rim, 0.0016, book, flake, 8, 4, -Z * 0.033)
        line(top, rim, 0.0015, book, flake, 7, 4, Z * 0.023)
bead(south(0.993, 0, 0.016), 0.046, edge, book)
for s in (-1, 1):
    for i in range(3):
        p = south(0.951, 0.768 * s, 0.047)
        hoop(
            p + X * 0.047 * s * i,
            Y + X * 0.167 * s,
            0.043 - i * 0.006,
            0.008,
            book,
            band,
        )
# The line goes dark in two pulses. Its seventeen stations live in world
# space under Root so the web follows the nibs only until the cast.
for i in range(17):
    p = V(((i - 8) * 0.0087, -0.746, 0.553))
    w = group(f"Snare.{i}")
    if i % 2 == 0:
        bead(p, 0.031 if i == 8 else 0.019, gloss, w, 9)
    if i == 16:
        break
    for j in range(2):

        def cord(t):
            return p + V((0.0087 * t, 0, 0.008 * sin(t * pi * 2 + j * pi)))

        tube(
            cord,
            0.009 if j else 0.011,
            lambda t: mix(f"Snare.{i}", f"Snare.{i+1}", t),
            silk if j else gloss,
            6,
            5,
        )
mesh = bpy.data.meshes.new("Illuminated folios")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Vellum Spinner · Hollow Abbey", mesh)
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
actor.modifiers.new("Codex", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=96, Move=32, Attack=72, Hit=20, Victory=78, Yield=54)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def shot(a, b, c, d):
        return beat("Attack", a / 72, b / 72, c / 72, d / 72)

    cast = shot(24, 33, 35, 58)
    reach = shot(0, 10, 23, 33)
    draw = shot(7, 20, 24, 31)
    catch = shot(27, 34, 39, 52)
    recoil = beat("Hit", 0, 0.201, 0.316, 1)
    swoon = beat("Yield", 0.051, 0.771)
    seal = beat("Yield", 0.37, 1)
    fan = beat("Victory", 0.04, 0.271, 0.613, 0.94)
    spin = beat("Victory", 0.18, 0.412, 0.592, 0.784)
    taste = beat("Idle", 0.189, 0.337, 0.463, 0.686)
    move = name == "Move"
    idle = name == "Idle"
    breath = sin(p) * idle
    shift = V(
        (
            0.027 * sin(p) * move + 0.103 * recoil + 0.036 * spin * sin(3 * p),
            0.037 * breath
            + 0.117 * recoil
            + 0.123 * draw
            - 0.186 * cast
            - 0.018 * sin(2 * p) * move,
            0.019 * breath
            + 0.034 * (cos(p * 2) - 1) * move
            + 0.046 * reach
            + 0.073 * fan
            - 0.11 * catch
            - 0.105 * recoil
            - 0.196 * swoon,
        )
    )
    turn = Q(Z, 0.079 * taste - 0.161 * recoil + 0.086 * spin * sin(2 * p)) @ Q(
        Y, 0.051 * sin(p) * move + 0.052 * seal
    )
    key("Root")
    key("Thorax", turn, shift)
    key(
        "Book",
        Q(
            X,
            0.081 * breath
            + 0.09 * sin(2 * p) * move
            + 0.117 * draw
            - 0.063 * cast
            - 0.092 * recoil
            + 0.21 * fan
            + 0.048 * seal,
        ),
    )
    key(
        "Spindle",
        Q(
            X,
            -0.298 * draw + 0.211 * cast + 0.133 * breath + 0.201 * fan - 0.136 * seal,
        ),
    )
    key(
        "Head",
        Q(Z, 0.152 * taste - 0.241 * recoil + 0.077 * spin * sin(3 * p))
        @ Q(
            X,
            0.118 * reach
            - 0.157 * draw
            + 0.176 * catch
            - 0.156 * fan
            - 0.245 * seal
            + 0.064 * breath,
        ),
    )
    for s in (-1, 1):
        key(
            f"Flyleaf.{s}",
            Q(
                Y,
                s
                * (
                    -0.041 * breath
                    + 0.14 * cast
                    - 0.131 * reach
                    + 0.098 * seal
                    - 0.22 * fan
                    - 0.118 * recoil
                    + 0.054 * move * sin(2 * p)
                ),
            ),
        )
        key(
            f"Palp.{s}",
            Q(
                Z,
                s
                * (
                    0.14 * breath
                    + 0.34 * draw
                    - 0.23 * cast
                    + 0.26 * recoil
                    - 0.31 * seal
                    + 0.483 * fan
                    + 0.062 * move * sin(3 * p)
                ),
            )
            @ Q(X, 0.452 * cast - 0.387 * fan + 0.271 * reach),
        )
        key(
            f"Fang.{s}",
            Q(
                Y,
                s
                * (
                    0.119 * breath
                    + 0.31 * reach
                    - 0.41 * catch
                    + 0.28 * recoil
                    - 0.153 * seal
                    + 0.331 * spin
                    + 0.094 * move * sin(p)
                ),
            ),
        )
    toes = {}
    for s in (-1, 1):
        for i in range(4):
            n = tag(i, s)
            a, k, h = legs[n]
            phase = (t + 0.5 * ((i + int(s == 1)) % 2)) % 1
            step = sin(2 * pi * phase) * move
            lift = max(0, step) ** 2
            foot = h + V(
                (s * 0.052 * lift, 0.179 * cos(tau * phase) * move, 0.159 * lift)
            )
            if i == 0:
                tap = (
                    beat("Idle", 0.291, 0.392, 0.461, 0.633)
                    if s == -1
                    else beat("Idle", 0.447, 0.576, 0.628, 0.805)
                )
                scrape = sin(3 * p + s * 0.661) * spin
                foot += V(
                    (
                        s
                        * (
                            -0.438 * reach + 0.193 * draw + 0.118 * fan + 0.081 * scrape
                        ),
                        0.416 * reach
                        - 0.127 * draw
                        - 0.187 * cast
                        + 0.095 * scrape
                        + 0.079 * tap,
                        0.493 * reach
                        + 0.203 * draw
                        + 0.144 * cast
                        + 0.081 * tap
                        + 0.621 * fan
                        + 0.153 * scrape,
                    )
                )
            if i == 1:
                foot += V((-s * 0.142, 0.038, 0.123)) * (recoil if s == -1 else spin)
            foot += (
                V(
                    (
                        -s * (0.361 + 0.08 * sin(i)),
                        (0.283 if i < 2 else -0.356),
                        0.022 + 0.016 * cos(i),
                    )
                )
                * seal
            )
            if i == 2:
                foot.z = h.z + 0.159 * lift
            toes[(i, s)] = foot
            # Solve the femur and tarsus in world space before factoring
            # out the moving chest. Nibs stay on their exact anchor points.
            hip = thorax + shift + turn @ (a - thorax)
            axis = foot - hip
            u = axis.normalized()
            arm = k - a
            shin = h - k
            pole = turn @ arm
            pole = (pole - u * pole.dot(u)).normalized()
            d = (axis.length_squared + arm.length_squared - shin.length_squared) / (
                2 * axis.length
            )
            knee = hip + u * d + pole * max(0, arm.length_squared - d * d) ** 0.5
            top = arm.rotation_difference(knee - hip)
            lower = shin.rotation_difference(foot - knee)
            key(n, turn.inverted() @ top)
            key(
                n + ".Tarsus",
                top.inverted() @ lower,
                top.inverted() @ (foot - hip - lower @ shin) - arm,
            )
    for i in range(17):
        v = (i - 8) / 8
        rest = V((0.0696 * v, -0.746, 0.553))
        settle = thorax + shift + turn @ (rest - thorax)
        grip = toes[(0, -1)].lerp(toes[(0, 1)], 0.5 + 0.5 * v)
        grip.z -= (1 - v * v) * (0.107 + 0.043 * sin(2.09 * f) * draw)
        tense = shot(6, 11, 38, 52)
        release = shot(24, 33, 37, 55)
        fade = shot(36, 49, 50, 59)
        ripple = sin(4 * pi * v + 0.712 * f) * (0.058 * release + 0.022 * draw)
        lash = V(
            (
                v * (0.654 - 0.482 * fade),
                -2.321 + 0.517 * v * v + 0.956 * fade,
                0.273 + 0.179 * v * v + ripple - 0.096 * fade,
            )
        )
        target = grip.lerp(lash, release)
        pos = settle.lerp(target, tense)
        # Thread draws back between the palps at rest.
        label = f"Snare.{i}"
        key(label, Q(X, 0.617 * f * tense), pos - rest)
        b = rig.pose.bones[label]
        amount = 0.057 + tense * (1.19 + 0.311 * sin(0.802 * f) ** 2)
        b.scale = (amount, amount, amount)
        b.keyframe_insert("scale", frame=f)


bake(rig, tuple(counts.values()), pose)
