"""Cartshade Harrier. The Graven Road | split awning panels, ratline fringes and a steel-white ridge."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 55900
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(2381)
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


front = paint("Road mantle", folder / "march-concepts/cartshade_harrier.webp")
rear = paint(
    "Canvas underwing", folder / "march-back-paintings/cartshade_harrier-rear.webp"
)


def tex(x, y):
    return (x / 560, 1 - y / 560)


chalk = material("Chalk bill", (0.691, 0.605, 0.521))
rim = material("Bill seam", (0.154, 0.086, 0.049))
ink = material("Nostril", (0.011, 0.007, 0.004))
black = material("Raven", (0.018, 0.014, 0.013))
slate = material("Dust grey", (0.096, 0.085, 0.074))
grey = material("Chamois", (0.263, 0.234, 0.214))
white = material("Plume", (0.478, 0.425, 0.394))
talon = material("Claw", (0.052, 0.041, 0.035))
gold = material("Iris", (0.829, 0.473, 0.10))
pupil = material("Pupil", (0.003, 0.002, 0.001))
glint = material("Eye reflection", (0.968, 0.894, 0.829))
for m in (pupil, gold, glint):
    m.roughness = 0.186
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


red = material("Wagon red", (0.181, 0.041, 0.024))
garnet = material("Claret", (0.085, 0.021, 0.017))
web = material("Scaled foot", (0.057, 0.035, 0.024))
straw = material("Sisal", (0.341, 0.234, 0.147))
bronze = material("Quill", (0.211, 0.126, 0.086))
steel = material("Needle edge", (0.727, 0.659, 0.538))
steel.metallic = 0.438
steel.roughness = 0.219
canvas = front.copy()
canvas.name = "Striped awning"
root = V((0, 0.067, 1.205))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.184
sides = (-1, 1)
spine = [
    root + V(q)
    for q in [
        (0, -0.229, 0.124),
        (0, -0.417, 0.236),
        (0, -0.34, 0.443),
        (0, -0.417, 0.548),
        (0, -0.591, 0.487),
    ]
]
for i, (a, b) in enumerate(zip(spine, spine[1:])):
    joint(f"Neck.{i}", a, b, "Root" if i == 0 else f"Neck.{i-1}")
head = spine[-1]
joint("Head", head, head - Y * 0.214 - Z * 0.058, "Neck.3")
joint("Jaw", head - Y * 0.081 - Z * 0.058, head - Y * 0.303 - Z * 0.166, "Head")
joint("Crest", head + Z * 0.091, head + Y * 0.344 + Z * 0.193, "Head")
tail = root + V((0, 0.316, -0.147))
joint("Tail", tail, tail + V((0, 0.508, -0.377)))
legs = {}
wings = {}
for s in sides:
    k = f".{s}"
    eye = head + V((s * 0.111, -0.09, 0.037))
    joint("Lid" + k, eye, eye + Y * 0.053, "Head")
    hip = root + V((s * 0.134, 0.069, -0.117))
    knee = V((s * 0.201, -0.163 - 0.104 * s, 0.872))
    hock = V((s * 0.221, 0.248 - 0.184 * s, 0.467))
    foot = V((s * 0.266, 0.063 - 0.319 * s, 0.079))
    label = "Leg" + k
    legs[label] = (hip, knee, hock, foot, s)
    joint(label, hip, knee)
    joint(label + ".Shin", knee, hock, label)
    joint(label + ".Tarsus", hock, foot, label + ".Shin")
    joint(label + ".Foot", foot, foot - Y * 0.201, label + ".Tarsus")
    shoulder = root + V((s * 0.129, -0.139, 0.087))
    elbow = V((s * 0.453, 0.132, 1.381))
    wrist = V((s * 0.572, -0.156, 1.884))
    tip = V((s * 1.256, 0.861, 1.319))
    wings[s] = shoulder, elbow, wrist, tip
    joint("Wing" + k, shoulder, elbow)
    joint("Spar" + k, elbow, wrist, "Wing" + k)
    joint("Canvas" + k, wrist, tip, "Spar" + k)
    for j in range(4):
        a = wrist.lerp(tip, (j + 0.5) / 4)
        joint(f"Hem.{j}" + k, a, a + V((s * 0.074, 0.227, -0.367)), "Canvas" + k)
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
face = group("Head")


def plume(p, d, a, w, r, mat, patch=(237, 197), curve=-Z * 0.017, rib=False):
    a = a.normalized()
    n = d.cross(a).normalized()

    def point(t, v):
        width = r * (sin(pi * t) ** 0.757 + 0.007)
        q = (
            p
            + d * t
            + curve * sin(pi * t)
            + a * v * width
            + n * width * (0.24 - 0.42 * abs(v))
        )
        return q, w, tex(patch[0] + 7 * v, patch[1] + 22 * t)

    grid(9 if rib else 6, 4, lambda u, v: point(u, v * 2 - 1), mat)
    if rib:
        tube(
            lambda t: point(t, 0)[0],
            lambda t: 0.0024 * (1 - t) + 0.00014,
            w,
            slate,
            9,
            4,
        )


# Narrow, bent keel with overlapping chevrons running to the train.
def keel(t, a):
    r = 0.267 * sin(t * pi) ** 0.687
    return root + V((r * sin(a), -0.417 + 0.952 * t, 0.166 - 0.378 * t + r * cos(a)))


grid(
    28,
    37,
    lambda t, v: (keel(t, tau * v), body, tex(289 + 25 * sin(tau * v), 143 + 97 * t)),
    rear,
)
for i in range(16):
    t = 0.093 + 0.043 * i
    for j in range(21):
        a = (j + 0.47 * (i % 2)) * tau / 21
        n = V((sin(a), 0.37 * cos(a), cos(a))).normalized()
        o = keel(t, a) - n * 0.017
        d = V((rngf(-0.041, 0.041), rngf(0.15, 0.281), rngf(-0.17, -0.054)))
        plume(
            o,
            d,
            n.cross(d),
            body,
            0.061 - rngf(0, 0.023),
            rear,
            (280 + rngf(-14, 21), rngf(131, 199)),
            n * 0.053,
            j % 4 == 2,
        )
for i in range(55):
    a = tau * i / 55
    r = rngf(0.091, 0.158)
    o = tail + r * (X * cos(a) + Z * sin(a))
    d = V((rngf(-0.156, 0.156), rngf(0.39, 0.771), rngf(-0.553, -0.311)))
    plume(
        o,
        d,
        X + Z * 0.187,
        group("Tail"),
        rngf(0.026, 0.062),
        front,
        (rngf(206, 267), rngf(207, 267)),
        Z * 0.037,
        True,
    )
    bristle(
        o + d * 0.53,
        d * 0.536,
        0.0062,
        group("Tail"),
        rng.choice([straw, black, garnet]),
    )


# A double bend opens into the thrust. Separate shafts carry the stripes up the neck.
def path(t):
    return smooth(spine, t * 4)


def collar(t):
    i = min(3, int(t * 4))
    return mix(f"Neck.{i}", "Head" if i == 3 else f"Neck.{i+1}", ease(t * 4 - i))


tube(
    path,
    lambda t: 0.147 - 0.061 * sin(pi * t),
    collar,
    front,
    41,
    21,
    lambda t, v: tex(416 + 7 * cos(v * tau), 169 - 64 * t),
)
for i in range(14):
    t = 0.071 * i
    d = (path(t + 0.002) - path(t)).normalized()
    a = d.cross(X)
    for j in range(13):
        u = tau * (j + 0.5 * (i % 2)) / 13
        n = X * cos(u) + a * sin(u)
        p = path(t) + n * (0.121 - 0.056 * sin(pi * t))
        plume(
            p,
            -d * rngf(0.097, 0.189) + Y * 0.027 + n * 0.078,
            d.cross(n),
            collar(t),
            0.034,
            rear,
            (300 + rngf(-6, 9), rngf(56, 112)),
            n * 0.032,
            j % 4 == 0,
        )
# Skull and eye masks. The mobile, hooded lid rides over the corneal dome.
oval(head, X * 0.156, Y * 0.209, Z * 0.147, front, face, 33, 25, tex(450, 116))
for s in sides:
    n = V((s * 0.828, -0.561, 0.125)).normalized()
    a = Z.cross(n).normalized()
    b = n.cross(a)
    o = head + V((s * 0.111, -0.09, 0.037))
    oval(o, n * 0.027, a * 0.081, b * 0.049, slate, face, 25, 16)
    oval(o + n * 0.018, n * 0.022, a * 0.048, b * 0.042, ink, face, 26, 17)
    oval(o + n * 0.029, n * 0.018, a * 0.033, b * 0.032, gold, face, 24, 18)
    for j in range(27):
        d = a * cos(tau * j / 27) + b * sin(tau * j / 27)
        line(
            o + n * 0.048 + d * 0.013,
            o + n * 0.041 + d * 0.028,
            0.0013,
            face,
            white if j % 2 else rim,
            2,
            4,
        )
    oval(o + n * 0.043, n * 0.009, a * 0.016, b * 0.018, pupil, face, 18, 13)
    bead(o + n * 0.053 - a * 0.006 + b * 0.009, 0.0048, glint, face)
    bead(o + n * 0.052 + a * 0.009 + b * 0.006, 0.0021, glint, face)
    lid = group(f"Lid.{s}")
    for k in range(3):
        tube(
            lambda t: o
            + n * (0.044 - k * 0.005)
            + a * 0.055 * cos(pi * t)
            + b * ((0.015 + 0.009 * k) * sin(pi * t) + 0.018 * s * cos(pi * t)),
            lambda t: 0.004 + 0.008 * sin(pi * t),
            lid,
            [black, bronze, straw][k],
            19,
            7,
        )
    for j in range(24):
        q = o + a * s * rngf(0.021, 0.079) + b * rngf(-0.052, 0.044)
        plume(
            q,
            Y * rngf(0.092, 0.261) + X * s * 0.043 + Z * rngf(-0.093, 0.056),
            Z,
            face,
            0.024,
            front,
            (442, rngf(91, 118)),
            n * 0.027,
        )
# Broken crest, converging cheek stripes and light skimming the bill.
for i in range(74):
    s = rng.choice(sides)
    p = head + V((s * rngf(0.014, 0.096), rngf(-0.161, 0.03), rngf(0.049, 0.109)))
    d = V((s * rngf(0.014, 0.076), rngf(0.174, 0.638), rngf(0.04, 0.203)))
    bend = Z * rngf(0.042, 0.114)
    plume(
        p,
        d,
        X,
        mix("Head", "Crest", d.y * 1.48),
        rngf(0.016, 0.043),
        red if i % 5 == 0 else front,
        (rngf(412, 447), rngf(91, 101)),
        bend,
        i % 4 == 1,
    )
    bristle(
        p, d * 1.143, 0.006, group("Crest"), rng.choice([garnet, black, straw]), bend
    )


def edge(t):
    return head + V((0, -0.125 - 0.479 * t, -0.028 - 0.431 * t + 0.054 * sin(pi * t)))


for j in sides:
    w = face if j > 0 else group("Jaw")

    def visor(t, v):
        a = pi * v
        r = 0.077 * (1 - t) ** 0.938 + 0.001
        return (
            edge(t)
            + X * r * cos(a)
            + V((0, -0.627, 0.794)) * r * j * sin(a) * (1.07 + j * 0.157),
            w,
            tex(479 + 47 * t, 139 + 57 * t + 3 * j * sin(a)),
        )

    grid(37, 24, visor, front, j < 0)
    tube(
        lambda t: visor(t, 0.5)[0],
        lambda t: 0.008 * (1 - t) ** 0.558 + 0.00032,
        w,
        steel if j > 0 else black,
        36,
        7,
    )
    for side in (0, 1):
        tube(
            lambda t: visor(t, side)[0],
            lambda t: 0.005 * (1 - t) ** 0.763 + 0.0002,
            w,
            black,
            25,
            5,
        )
        tube(
            lambda t: visor(t, 0.131 + 0.738 * side)[0],
            lambda t: 0.0026 * (1 - t) + 0.00035,
            w,
            bronze,
            24,
            5,
        )
for s in sides:
    p = visor(0.144, 0.875 if s < 0 else 0.125)[0]
    o = V((s * 0.882, -0.294, 0.367))
    d = V((0, -0.793, -0.609))
    oval(p + o * 0.003, o * 0.009, d * 0.052, o.cross(d) * 0.012, ink, face, 18, 9)
    line(
        p - d * 0.058 + Z * 0.009,
        p + d * 0.059 + Z * 0.011,
        0.0053,
        face,
        rim,
        10,
        5,
        Z * 0.006,
    )

# The elbow under the awning forms a second, shorter silhouette.
# Outer strips wrap around the leading edge. A length profile leaves
# individual pieces ragged. Fraying and fold lines share the hem weights.
for s in sides:
    a, b, c, d = wings[s]
    k = f".{s}"
    wing = "Wing" + k
    spar = "Spar" + k
    sail = "Canvas" + k
    for p, q, label in [(a, b, wing), (b, c, spar), (c, d, sail)]:
        w = group(label)
        tube(
            lambda t: p.lerp(q, t),
            lambda t: 0.034 + 0.022 * (1 - t),
            w,
            front,
            19,
            15,
            lambda t, v: tex(287 + 7 * cos(tau * v) - 49 * t, 29 + 17 * t),
        )
        oval(p, X * 0.068, Y * 0.077, Z * 0.076, front, w, 15, 11, tex(248, 51))
        for l in range(18):
            n = (
                Q((q - p).normalized(), l * tau / 18)
                @ (q - p).orthogonal().normalized()
            )
            plume(
                p + n * 0.052 - Z * 0.026,
                (q - p).normalized() * 0.159 + Z * 0.034 + n * 0.074,
                n.cross(q - p),
                w,
                0.029,
                front,
                (224 + l, 38),
                Z * 0.04,
                True,
            )
        for i in range(37):
            t = rng.random()
            u = (q - p).normalized()
            o = Q(u, tau * rng.random()) @ u.orthogonal().normalized()
            plume(
                p.lerp(q, t) + o * 0.043,
                Y * rngf(0.071, 0.153) - Z * rngf(0.088, 0.166) + o * 0.036,
                X + Z * 0.476,
                w,
                0.037,
                front,
                (rngf(123, 152), rngf(98, 128)),
                o * 0.027,
            )
    for j in range(11):
        t = j / 10
        w = mix(wing, spar, t)
        p = a.lerp(b, 2 * t) if t < 0.5 else b.lerp(c, 2 * t - 1)
        direction = V((s * (0.05 + 0.138 * t), 0.611 - 0.22 * t, -0.427 - 0.392 * t))
        plume(
            p,
            direction,
            X * s + Z,
            w,
            0.109,
            front,
            (195 - 33 * t, 67 + 56 * t),
            Y * 0.066,
            True,
        )
    for row in (1, 0):
        for j in range(8):
            label = f"Hem.{j//2}" + k
            r = (j + 0.5) / 8
            height = (
                (0.441 if row == 0 else 0.762)
                + 0.082 * cos(pi * r)
                + rngf(-0.067, 0.074)
            )
            # Aged dye sampled along the unbroken part of each painted stripe.
            redstripe = (j // 2 + row) % 2 == 0
            x0, y0 = (235, 43) if redstripe else (194, 59)
            x0 += rngf(-4, 4)
            tears = [rngf(0.761, 0.995) for _ in range(15)]
            for l in range(1, 14, 5):
                tears[l] = rngf(0.595, 0.756)

            def sheet(t, v):
                q = (j + v * 1.081 - 0.045) / 8
                i = min(13, int(14 * v))
                length = tears[i] + (tears[i + 1] - tears[i]) * (v * 14 - i)
                u = t * (1 - (1 - length) * ease((t - 0.563) / 0.437))
                fold = 0.019 * cos(pi * 2 * v) + 0.006 * sin(tau * 3 * v + t * 7)
                p = c.lerp(d, q)
                p += V(
                    (
                        s
                        * (
                            0.088 * sin(pi * q)
                            + 0.124 * u
                            + 0.087 * sin(pi * u)
                            - row * 0.064
                            + fold
                        ),
                        -0.031 * u + 0.131 * q * u + 0.034 * sin(6 * u + j),
                        -u * height + 0.066 * sin(4 * q) - 0.031 * row,
                    )
                )
                w = mix(sail, label, ease((u - 0.097) / 0.743))
                return p, w, tex(x0 + (v - 0.5) * 18 - 23 * u, y0 + 39 * u)

            grid(17, 14, sheet, canvas, s > 0)
            for v in (0, 0.971):
                tube(
                    lambda t: sheet(t, v)[0],
                    lambda t: 0.0063 * (1 - t) + 0.001,
                    lambda t: sheet(t, v)[1],
                    garnet if redstripe else straw,
                    16,
                    4,
                )
            for l in range(13):
                t = l / 13
                p, w, _ = sheet(t, 0)
                q = sheet(t + 0.027, 0.044)[0]
                line(p + X * s * 0.003, q + X * s * 0.003, 0.0019, w, straw, 2, 4)
                v = rng.choice([0, 1]) if l % 4 == 0 else rng.random()
                p, w, _ = sheet(rngf(0.841, 0.982), v)
                bristle(
                    p,
                    V(
                        (
                            s * rngf(-0.023, 0.033),
                            rngf(0.021, 0.091),
                            -rngf(0.034, 0.174),
                        )
                    ),
                    rngf(0.002, 0.008),
                    w,
                    rng.choice(
                        [red, garnet, bronze] if redstripe else [straw, grey, bronze]
                    ),
                    X * s * 0.011,
                )
for label, (hip, knee, hock, foot, s) in legs.items():
    fw = group(label + ".Foot")
    for j, (a, b) in enumerate(((hip, knee), (knee, hock), (hock, foot))):
        w = group(label + ["", ".Shin", ".Tarsus"][j])
        if j == 0:
            oval(
                (a + b) * 0.5,
                X * 0.091,
                Y * 0.111,
                (a - b) * 0.735,
                front,
                w,
                19,
                13,
                tex(246, 268),
            )
            for k in range(24):
                d = X * cos(k * 2.47) + Y * sin(k * 2.47)
                plume(
                    a + d * 0.092 - Z * rngf(0.019, 0.098),
                    b - a + Y * 0.173 - Z * 0.057,
                    Z.cross(d),
                    w,
                    0.047,
                    front,
                    (247 + rngf(1, 34), 246),
                    d * 0.034,
                )
        else:

            def radius(t):
                return (0.038 + 0.023 * abs(2 * t - 1) ** 2 + 0.003 * cos(t * 89)) * (
                    0.741
                )

            tube(
                lambda t: a.lerp(b, t),
                radius,
                w,
                front,
                53,
                13,
                lambda t, v: tex(274 + 5 * cos(tau * v) + 31 * t, 376 + 41 * t),
            )
            for k in range(14):
                t = (k + 0.5) / 14
                hoop(a.lerp(b, t), b - a, radius(t), 0.0026, w, rim if k % 3 else web)
            bead(a, radius(0) * 1.138, web, w, 14)
            for k in range(3):
                hoop(a.lerp(b, 0.021 * k), b - a, radius(0) * 1.109, 0.0044, w, garnet)
    fw = group(label + ".Foot")
    bead(foot, 0.043, talon, fw, 12)
    pad = foot - Z * 0.049
    oval(pad, X * 0.055, Y * 0.067, Z * 0.0296, talon, fw, 18, 12)
    for i, angle in enumerate([-0.681, 0.089, 0.763, 3.294]):
        d = Q(Z, angle * s) @ (-Y)

        def digit(t):
            return (
                pad
                + d * [0.226, 0.318, 0.261, 0.12][i] * t
                + Z * (0.007 * sin(3 * pi * t) - 0.01 * t)
            )

        tube(
            digit,
            lambda t: (0.022 + 0.002 * cos(t * 41)) * (1 - 0.61 * t),
            fw,
            front,
            26,
            9,
            lambda t, v: tex(172 + 7 * cos(v * tau), 440 + 21 * t),
        )
        line(
            digit(1),
            digit(1) + d * 0.061 - Z * 0.018,
            lambda t: 0.012 * (1 - t) ** 0.851 + 0.0001,
            fw,
            black,
            8,
            6,
            Z * 0.022,
        )
        for h in (0.28, 0.57, 0.853):
            p = digit(h)
            bead(p, 0.021 * (1 - 0.436 * h), talon, fw, 9)
assert min(q.z for q in verts) > 0
mesh = bpy.data.meshes.new("Striped awning")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Cartshade Harrier · The Graven Road", mesh)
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
actor.modifiers.new("Canopy", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=94, Move=40, Attack=82, Hit=18, Victory=84, Yield=58)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)
    idle = name == "Idle"
    walk = name == "Move"
    atk = lambda a, b, c, d: beat("Attack", a / 82, b / 82, c / 82, d / 82)
    knit = atk(5, 22, 25, 36)
    point = atk(8, 24, 29, 36)
    thrust = atk(25, 37, 37, 51)
    run = atk(21, 37, 42, 71)
    recover = atk(38, 49, 51, 64)
    hit = beat("Hit", 0, 0.198, 0.298, 0.748)
    after = beat("Hit", 0.216, 0.439, 0.552, 1)
    call = beat("Victory", 0.064, 0.316, 0.714, 0.934)
    parade = beat("Victory", 0.276, 0.459, 0.516, 0.738)
    collapse = beat("Yield", 0.069, 0.512)
    fall = beat("Yield", 0.417, 0.921)
    glance = beat("Idle", 0.151, 0.349, 0.509, 0.668)
    blink = beat("Idle", 0.376, 0.405, 0.417, 0.462) + beat(
        "Idle", 0.809, 0.839, 0.851, 0.88
    )
    breathe = sin(p) * idle
    rock = sin(p) * walk
    bob = sin(p * 2) * walk
    shift = V(
        (
            0.053 * rock
            - 0.091 * knit
            + 0.061 * recover
            - 0.087 * hit
            + 0.056 * call * sin(p)
            + 0.121 * fall,
            0.118 * knit
            - 0.686 * run
            - 0.067 * thrust
            - 0.076 * recover
            + 0.096 * hit
            - 0.064 * parade
            - 0.082 * collapse,
            0.026 * breathe
            + 0.059 * bob
            - 0.168 * knit
            - 0.171 * thrust
            + 0.061 * recover
            - 0.137 * after
            + 0.068 * parade
            - 0.369 * collapse
            - 0.064 * fall,
        )
    )
    bow = (
        Q(
            Z,
            0.086 * rock
            - 0.089 * knit
            - 0.161 * recover
            + 0.127 * hit
            + 0.147 * call * sin(p)
            + 0.162 * fall,
        )
        @ Q(
            Y,
            0.082 * rock + 0.079 * knit - 0.092 * recover + 0.119 * hit - 0.244 * fall,
        )
        @ Q(
            X,
            0.039 * breathe
            + 0.073 * bob
            - 0.099 * knit
            + 0.241 * thrust
            - 0.144 * recover
            - 0.124 * hit
            + 0.099 * after
            - 0.195 * parade
            + 0.18 * collapse
            + 0.166 * fall,
        )
    )
    key("Root", bow, shift)
    previous = bow
    for i in range(4):
        a = (0.618, 1.872, 1.087, -0.093)[i]
        delay = 0.481 * i
        absolute = Q(
            Z,
            0.037 * idle * sin(p - delay)
            + 0.149 * glance
            + 0.095 * rock
            - 0.124 * knit
            - 0.136 * recover
            + 0.293 * hit
            + 0.164 * call * sin(3 * p - delay)
            - 0.369 * fall,
        ) @ Q(
            X,
            0.054 * idle * sin(p * 2 - delay)
            + 0.144 * walk * sin(2 * p - delay)
            + (0.533, -0.384, 0.214, 0.152)[i] * knit
            + a * thrust
            - 0.274 * recover
            - 0.26 * hit
            + 0.176 * after
            - 0.246 * parade
            + (0.623, 0.939, 0.74, 0.326)[i] * collapse
            + 0.134 * fall,
        )
        key(f"Neck.{i}", previous.inverted() @ absolute)
        previous = absolute
    aim = (
        Q(
            Z,
            0.361 * glance
            + 0.086 * rock
            + 0.037 * point
            - 0.201 * recover
            + 0.267 * hit
            - 0.142 * after
            + 0.381 * call * sin(p * 3)
            - 0.447 * fall,
        )
        @ Q(
            X,
            -0.126 * glance
            + 0.048 * breathe
            - 0.095 * bob
            - 0.581 * point
            - 0.239 * thrust
            - 0.428 * recover
            - 0.364 * hit
            + 0.184 * after
            - 0.771 * call
            - 0.201 * parade
            + 0.292 * collapse
            + 0.226 * fall,
        )
        @ Q(
            Y,
            -0.184 * glance
            + 0.082 * point
            - 0.116 * recover
            + 0.231 * hit
            - 0.141 * parade
            + 0.475 * fall,
        )
    )
    key("Head", previous.inverted() @ aim)
    key(
        "Jaw",
        Q(
            X,
            0.018 * breathe
            + 0.042 * walk
            + 0.024 * point
            + 0.107 * recover
            + 0.127 * hit
            + 0.193 * call
            + 0.061 * call * sin(5 * p)
            + 0.064 * fall,
        ),
    )
    key(
        "Crest",
        Q(
            X,
            0.077 * breathe
            + 0.086 * bob
            + 0.147 * point
            + 0.284 * thrust
            - 0.146 * recover
            - 0.246 * hit
            + 0.188 * call
            - 0.091 * collapse
            - 0.124 * fall,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.129 * breathe
            - 0.157 * rock
            + 0.23 * knit
            - 0.176 * recover
            - 0.296 * hit
            + 0.373 * call * sin(2 * p)
            + 0.338 * collapse,
        )
        @ Q(
            X,
            -0.031 * breathe
            - 0.066 * bob
            + 0.27 * knit
            - 0.077 * thrust
            + 0.236 * recover
            + 0.221 * hit
            + 0.196 * call
            + 0.178 * collapse
            + 0.121 * fall,
        ),
    )
    for s in sides:
        k = f".{s}"
        key(
            "Lid" + k,
            Q(X, -0.074 * rock),
            -Z * (0.036 * blink + 0.009 * point + 0.021 * hit + 0.039 * fall),
        )
        up = (
            0.077 * breathe
            + 0.076 * bob
            + 0.163 * walk
            - 0.089 * knit
            + 0.437 * thrust
            + 0.569 * recover
            - 0.129 * hit
            + 0.243 * after
            + 0.827 * call
            + 0.131 * call * sin(5 * p)
            + 0.376 * collapse
            - 0.119 * fall
        )
        key(
            "Wing" + k,
            Q(Y, -s * up)
            @ Q(
                Z,
                s
                * (
                    0.063 * rock
                    + 0.367 * knit
                    + 0.232 * thrust
                    - 0.149 * recover
                    + 0.172 * after
                    - 0.398 * call
                    + 0.317 * collapse
                ),
            ),
        )
        key(
            "Spar" + k,
            Q(
                Y,
                s
                * (
                    0.62 * up
                    + 0.07 * rock
                    + 0.033 * knit
                    + 0.141 * recover
                    - 0.144 * hit
                    - 0.427 * call
                    - 0.177 * collapse
                ),
            )
            @ Q(
                X,
                0.058 * rock
                + 0.037 * knit
                + 0.166 * thrust
                - 0.188 * recover
                - 0.218 * call
                + 0.234 * fall,
            ),
        )
        key(
            "Canvas" + k,
            Q(
                Y,
                -s
                * (
                    0.195 * knit
                    + 0.056 * bob
                    + 0.114 * thrust
                    - 0.098 * recover
                    - 0.172 * after
                    + 0.228 * parade
                    - 0.179 * collapse
                ),
            )
            @ Q(
                X,
                0.061 * breathe
                + 0.046 * rock
                + 0.192 * knit
                + 0.116 * thrust
                + 0.176 * recover
                + 0.201 * hit
                - 0.127 * parade
                + 0.072 * collapse
                + 0.086 * fall,
            ),
        )
        for i in range(4):
            delay = 0.408 * i + 0.271 * s
            key(
                f"Hem.{i}" + k,
                Q(
                    X,
                    0.074 * idle * sin(2 * p - delay)
                    + 0.172 * walk * sin(2 * p - delay)
                    + 0.208 * knit * sin(6 * p - delay)
                    + 0.315 * run * sin(4 * p - delay)
                    + 0.248 * hit
                    - 0.138 * after
                    + 0.286 * call * sin(5 * p - delay)
                    + 0.189 * collapse
                    + 0.111 * fall,
                ),
            )
    for label, (a, k, h, w, s) in legs.items():
        phase = p + (pi if s < 0 else 0)
        stride = max(0, sin(phase)) ** 2 * walk
        if s > 0:
            forward = atk(23, 33, 54, 66)
            up = atk(23, 28, 28, 33) + atk(54, 60, 60, 66)
        else:
            forward = atk(14, 23, 36, 49)
            up = atk(14, 18, 18, 23) + atk(36, 42, 42, 49)
        target = w + V(
            (
                0.044 * s * stride + 0.038 * s * forward + 0.127 * s * collapse,
                0.232 * cos(phase) * walk
                - (0.614 if s > 0 else 0.649) * forward
                - 0.112 * collapse,
                0.207 * stride + 0.214 * up,
            )
        )
        thigh = Q(
            X,
            0.323 * cos(phase) * walk
            - 0.326 * forward
            - 0.149 * thrust
            - 0.624 * collapse
            + 0.144 * recover,
        )
        # Ease the femur into the narrow cone that allows the full
        # chain to reach the planted foot without lengthening a shin.
        hip = root + shift + bow @ (a - root)
        u, v = h - k, w - h
        delta = target - hip
        axis = delta.normalized()
        aim = thigh @ (k - a)
        reach = (u.length + v.length) - 0.004
        # The pelvis glides with the extended leg at the end of each stride.
        slide = axis * max(0, delta.length - aim.length - reach + 0.003)
        hip += slide
        delta -= slide
        limit = (delta.length_squared + aim.length_squared - reach * reach) / (
            2 * delta.length
        )
        extent = axis.dot(aim)
        if extent < limit + 0.019:
            depth = limit + max(0, extent - limit + 0.019) ** 2 / 0.076
            revised = (
                depth * axis
                + (aim - axis * extent).normalized()
                * max(0, aim.length_squared - depth**2) ** 0.5
            )
            thigh = aim.rotation_difference(revised) @ thigh
        key(label, bow.inverted() @ thigh, bow.inverted() @ slide)
        axis = target - hip - thigh @ (k - a)
        assert abs(u.length - v.length) < axis.length < u.length + v.length, (
            name,
            f,
            label,
            axis.length,
            u.length,
            v.length,
        )
        unit = axis.normalized()
        bias = Y + X * s * 0.082
        bend = (bias - unit * unit.dot(bias)).normalized()
        length = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        joint = unit * length + bend * max(0, u.length_squared - length**2) ** 0.5
        shin = u.rotation_difference(joint)
        shin2 = v.rotation_difference(axis - joint)
        key(label + ".Shin", thigh.inverted() @ shin)
        key(label + ".Tarsus", shin.inverted() @ shin2)
        key(
            label + ".Foot",
            shin2.inverted() @ Q(X, 0.184 * stride + 0.192 * up),
        )


bake(rig, tuple(counts.values()), pose)
