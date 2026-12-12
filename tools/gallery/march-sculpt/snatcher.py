"""Shingle Snatcher. Run on the restored Veil Coast Frontier blend at 24 fps."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert Path(bpy.data.filepath).stem == "shingle_snatcher"
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(11579)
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
    assert isinstance(mat, bpy.types.Material), mat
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


F = Q(Z, 0.401425728) @ (-Y)
R = Q(Z, 0.401425728) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


front = paint("Veil Coast Frontier", folder / "march-concepts/shingle_snatcher.webp")
back = paint("Undershell", folder / "march-back-paintings/shingle_snatcher-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
charcoal = material("River rock", (0.024, 0.019, 0.018))
seal = material("Soot", (0.014, 0.011, 0.012))
umber = material("Clay", (0.039, 0.022, 0.019))
gloss = material("Gravel", (0.082, 0.069, 0.057))
chestnut = material("Casing", (0.123, 0.084, 0.063))
rust = material("Cinnamon", (0.186, 0.139, 0.106))
mink = material("Mink", (0.286, 0.217, 0.172))
silt = material("Cream", (0.379, 0.276, 0.187))
ivory = material("Quill", (0.541, 0.439, 0.342))
honey = material("Brown iris", (0.194, 0.093, 0.027))
jet = material("Cornea", (0.005, 0.003, 0.002))
shine = material("Reflection", (0.568, 0.497, 0.394))
for m in (front, back, seal, gloss, charcoal, jet, honey, ink, shine):
    value = 0.156 if m in (jet, honey, ink, shine) else 0.561
    m.roughness = value
    if m.use_nodes:
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = value


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
root = P(0, 0, 0.641)
head = P(0, 0.377, 0.629)
bones["Root"].head = root
bones["Root"].tail = head


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


legs = {}
claws = {}
sides = (-1, 1)
joint("Head", head, head + F * 0.204, "Root")
tell = P(-0.249, 0.331, 0.923)
joint("Pebble", tell, tell + Z * 0.077, "Root")
for s in sides:

    def A(x, d, z):
        return P(x * s, d, z)

    for j in range(4):
        d = 0.253 - 0.161 * j
        a = A(0.348, d, 0.559)
        k = A(
            0.901 + 0.06 * sin(1.647 * j), 0.574 - 0.402 * j, 0.783 + 0.083 * sin(j * 2)
        )
        h = A(1.162 + 0.091 * sin(j * 1.839), 0.701 - 0.498 * j, 0.427)
        q = A(1.207 + 0.094 * sin(j * 1.831), 0.779 - 0.566 * j, 0)
        n = f"Leg.{s}.{j}"
        legs[n] = a, k, h, q
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, q, n + ".Lower")
    n = f"Arm.{s}"
    a = A(0.314, 0.325, 0.527)
    k = A(0.786, 0.584, 0.593)
    h = A(0.714, 0.989 + 0.041 * s, 0.449)
    q = A(0.143, 1.479 + 0.047 * s, 0.178)
    claws[s] = a, k, h, q
    joint(n, a, k, "Root")
    joint(n + ".Lower", k, h, n)
    joint(n + ".Claw", h, q, n + ".Lower")
    joint(n + ".Thumb", h + F * 0.093, q, n + ".Claw")
    e = A(0.161, 0.535, 0.709)
    joint(f"Eye.{s}", e, e + F * 0.082 + Z * 0.046, "Head")
    b = A(0.149, 0.449, 0.553)
    joint(f"Feel.{s}", b, b + F * 0.314 - Z * 0.049, "Head")
    b = A(0.084, 0.581, 0.593)
    joint(f"Jaw.{s}", b, b + F * 0.072 - Z * 0.121, "Head")
    for i in range(2):
        p = A(0.331, 0.036 - 0.273 * i, 0.891)
        joint(f"Kelp.{s}.{i}", p, p - F * 0.288 - Z * 0.178, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
skull = group("Head")
poppy = material("Old lacquer", (0.179, 0.039, 0.02))
oxide = material("Iron red", (0.111, 0.028, 0.021))
ochre = material("Ochre", (0.33, 0.134, 0.049))
milk = material("Bone china", (0.621, 0.528, 0.402))
indigo = material("Cobalt glaze", (0.034, 0.071, 0.161))
clay = material("Unglazed", (0.437, 0.293, 0.19))
porcelain = material("Blue white", (0.481, 0.439, 0.361))
wet = material("Mussel", (0.056, 0.053, 0.062))
sand = material("Coarse sand", (0.201, 0.176, 0.151))
amber = material("Amber", (0.461, 0.142, 0.014))
kelp = material("Oarweed", (0.127, 0.053, 0.009))
stem = material("Frond veins", (0.214, 0.109, 0.025))
for m in (milk, indigo, porcelain, wet, poppy, amber, kelp, stem):
    m.roughness = 0.236
    m.metallic = 0.116


def bead(p, r, w, m):
    oval(p, X * r, Y * r, Z * r, m, w, 8, 5)


def thorn(p, d, r, w, m=clay):
    tube(
        lambda t: p + d * t + Z * r * 0.579 * sin(pi * t),
        lambda t: r * (1 - 0.958 * t),
        w,
        m,
        5,
        5,
    )


# A skirt of chips extends past the overlapping ventral plates.
outline = [
    (0.011, 0.302),
    (0.554, 0.331),
    (0.842, 0.456),
    (0.937, 0.593),
    (0.981, 0.677),
    (1.018, 0.749),
    (0.917, 0.766),
    (0.799, 0.854),
    (0.566, 0.959),
    (0.224, 1.019),
    (0.003, 1.023),
]


def shell(t, v):
    a = tau * v
    r, z = profile(outline, t)
    ridge = sin(15 * a + 3 * t) + 0.61 * cos(28 * a - 2 * t) + 0.32 * sin(51 * a)
    size = r * (1 + 0.018 * ridge + 0.063 * sin(a) ** 2)
    p = P(
        0.639 * size * sin(a),
        0.574 * size * cos(a) - 0.069 * t,
        z + r * 0.017 * ridge + 0.069 * cos(a) * sin(t * pi),
    )
    return p, body, uv(288 + 129 * r * sin(a), 216 + 156 * r * cos(a) - 110 * t)


grid(48, 112, shell, front)
for j in range(65):
    v = (j + 0.039 * sin(j)) / 65
    p, _, _ = shell(0.502, v)
    out = R * sin(tau * v) + F * cos(tau * v)
    thorn(
        p - out * 0.018,
        out * rng.uniform(0.039, 0.093) - Z * rng.uniform(0.027, 0.097),
        rng.uniform(0.019, 0.043),
        body,
        rng.choice([chestnut, oxide, clay, rust]),
    )
    bead(p, 0.025, body, rng.choice([rust, mink, ochre]))
for j in range(6):

    def band(u, v):
        d = -0.476 + 0.061 * j
        tip = 0.317 + 0.056 * j
        b = 2 * v - 1
        return (
            P(
                tip * b,
                d - 0.099 * cos(u * pi * 0.714) + 0.127 * b * b,
                0.312 + 0.061 * j + 0.086 * u + 0.083 * abs(b) + 0.017 * sin(18 * b),
            ),
            body,
            uv(309 + 117 * b, 341 - 19 * j - 13 * u),
        )

    grid(9, 31, band, back)
    tube(lambda v: band(0.03, v)[0], 0.009, body, chestnut, 33, 5)
    for s in sides:
        p = band(0.049, 0.477 + 0.312 * s)[0]
        thorn(p, P(s * 0.071, -0.069, -0.048), 0.031, body, rust)


# Weathered smooth shingle with flecks, splitting veins and tide marks.
def stone(c, r, out, w, m):
    dx = out.orthogonal().normalized()
    dy = out.cross(dx)
    tilt = Q(out, rng.uniform(0, tau))
    dx = tilt @ dx
    dy = tilt @ dy
    phase = rng.uniform(0, tau)

    def at(t, v):
        b = pi * t
        a = tau * v
        size = 1 + 0.043 * sin(3 * a + phase) + 0.048 * sin(5 * a + phase) * sin(b)
        p = c + r * (
            sin(b) * size * (dx * cos(a) * 1.14 + dy * sin(a) * 0.844)
            - out * 0.669 * cos(b)
        )
        return p, w, uv(264 + 29 * sin(b) * cos(a), 141 + 25 * cos(b) + 16 * sin(a))

    grid(11, 16, at, m)
    if r > 0.054:
        if rng.random() < 0.69:
            tube(
                lambda t: at(
                    0.382 + 0.251 * t, 0.189 + 0.871 * t + 0.021 * sin(41 * t)
                )[0],
                r * 0.012,
                w,
                rng.choice([marl, sand, umber]),
                22,
                4,
            )
        for j in range(7):
            p = at(rng.uniform(0.419, 0.944), rng.random())[0]
            bead(p, r * 0.033, w, rng.choice([marl, ink, mink]))


marl = material("Pale marl", (0.352, 0.299, 0.262))
slate = material("Sea slate", (0.139, 0.132, 0.143))
shingle = [front, front, slate, wet, marl, gloss, mink, sand, chestnut]
for i in range(7):
    count = 5 + 5 * i
    for j in range(count):
        v = (j + 0.36 * sin(i)) / count
        t = 0.909 - 0.047 * i + rng.uniform(-0.021, 0.021)
        p, _, _ = shell(t, v)
        if (p - tell).length < 0.153 or (p - P(-0.166, 0.169, 1.008)).length < 0.119:
            continue
        out = (
            R * sin(tau * v) + F * cos(tau * v) + Z * (2.86 - 0.341 * i)
        ).normalized()
        r = rng.uniform(0.67, 1.119) * (0.103 - 0.011 * i)
        stone(p + out * r * 0.28, r, out, body, rng.choice(shingle))
stone(P(0.047, -0.078, 1.082), 0.135, Z, body, rust)
stone(tell, 0.131, (Z + F * 0.886).normalized(), group("Pebble"), ivory)
for i in range(470):
    t = rng.uniform(0.443, 0.83)
    v = rng.random()
    p, _, _ = shell(t, v)
    bead(
        p,
        rng.uniform(0.006, 0.023),
        body,
        rng.choice([sand, gloss, ivory, chestnut, mink]),
    )
for s in sides:
    for j in range(2):
        w = group(f"Kelp.{s}.{j}")
        p = P(0.336 * s, 0.036 - 0.273 * j, 0.911)
        for i in range(7):
            a = P(
                rng.uniform(0.213, 0.348) * s,
                rng.uniform(-0.435, 0.007),
                rng.uniform(-0.093, 0.094),
            )
            b = P(
                rng.uniform(0.117, 0.502) * s,
                rng.uniform(-0.834, -0.269),
                rng.uniform(-0.511, -0.284),
            )

            def frond(t, v):
                u = v - 0.5
                f = 0.06 * (sin(t * pi) ** 0.549) * (0.981 + 0.37 * sin(34 * t + i))
                q = (
                    p
                    + a * t * (1 - t) * 2
                    + b * t * t
                    + Z * (0.057 + 0.018 * cos(i) + 0.023 * s) * sin(pi * t)
                )
                q += P(
                    f * u, 0.5 * f * u, sin(t * 28 + v + i) * 0.039 * t + abs(u) * 0.039
                )
                return q, w, (t, v)

            grid(21, 5, frond, kelp)
            tube(
                lambda t: frond(t, 0.5)[0], lambda t: 0.008 - 0.007 * t, w, stem, 22, 4
            )
# Shield beneath the rear ridge. Exposed chevrons fold under the crab.
for i in range(4):
    span = 0.223 + 0.064 * i

    def apron(t, v):
        x = v * 2 - 1
        c = -0.491 - 0.031 * i - 0.108 * t + 0.183 * x * x
        z = (
            0.288
            + 0.082 * i
            + 0.126 * t
            + 0.061 * abs(x)
            + 0.018 * sin(x * 12) * sin(t * pi)
        )
        return P(span * x, c, z), body, uv(316 + 119 * x, 327 - 24 * i - 17 * t)

    grid(9, 24, apron, back)
    tube(lambda v: apron(0.034, v)[0], 0.011, body, chestnut, 23, 6)
    tube(lambda v: apron(0.118, v)[0], 0.0045, body, mink, 23, 5)
    for j in range(6):
        c = apron(0.174, (j + 0.5) / 6)[0]
        d = P(0.016 * (j - 2.5), -0.037, -0.043)
        thorn(c, d, 0.014, body, rust)
for s in sides:
    for i in range(3):
        c = P((0.246 + 0.095 * i) * s, -0.582 + 0.062 * i, 0.658 + 0.021 * i)
        d = P(0.186 * s, -1, 0.118).normalized()
        oval(c, X * 0.059, F * 0.067, Z * 0.059, front, body, 12, 8, uv(397, 236))
        tube(
            lambda t: c
            + d * 0.041
            + R * 0.045 * cos(tau * t)
            + Z * 0.041 * sin(tau * t),
            0.012,
            body,
            mink,
            16,
            5,
        )
        bead(c + d * 0.038, 0.032, body, ink)
        thorn(c + Z * 0.027, d * 0.053 + Z * 0.039, 0.021, body, clay)


# Legs narrow to a single point of contact. Deliberately leave a
# soft collar visible between the chipped hard segments at every bend.
def segment(p, q, r, w, foot=False, red=False):
    axis = (q - p).normalized()
    dx = axis.orthogonal().normalized()
    dy = axis.cross(dx)

    def lobes(u, v):
        a = tau * v
        return dx * cos(a) + dy * sin(a)

    def cuticle(t, v):
        rad = (1 - t) ** 0.644 if foot else 0.896 + 0.171 * sin(pi * t) - 0.117 * t
        texture = (
            0.043 * sin(t * 21) + 0.084 * sin(v * tau * 7) + 0.063 * cos(v * tau * 3)
        )
        m = r * rad * (1 + texture)
        c = p.lerp(q, t) + dx * 0.046 * sin(pi * t)
        return (
            c + lobes(t, v) * m,
            w,
            uv(
                (161 if red else 82) + 25 * cos(tau * v),
                259 + 139 * t + 31 * sin(tau * v),
            ),
        )

    grid(18, 13, cuticle, front)
    for t in (0.104, 0.22, 0.763):
        tube(
            lambda v: cuticle(t, v)[0], r * 0.067, w, oxide if red else chestnut, 17, 5
        )
    for j in range(9):
        v = j / 9
        t = rng.uniform(0.139, 0.541)
        c = cuticle(t, v)[0]
        d = lobes(t, v)
        thorn(
            c - d * 0.007,
            d * r * 0.502 - axis * r * 0.607,
            0.162 * r,
            w,
            rng.choice([mink, clay, ivory, rust]),
        )
        bead(c, 0.134 * r, w, rng.choice([seal, poppy, ochre]))
    for i in range(3):
        v = i * 0.333
        tube(
            lambda t: cuticle(0.057 + 0.782 * t, v + 0.012 * sin(39 * t))[0],
            0.003,
            w,
            poppy if red else rust,
            11,
            3,
        )


for n, (a, k, h, q) in legs.items():
    for p, b, r, suffix in [
        (a, k, 0.094, ""),
        (k, h, 0.073, ".Lower"),
        (h, q, 0.059, ".Foot"),
    ]:
        w = group(n + suffix)
        segment(p, b, r, w, b == q, b == h)
        oval(
            p,
            X * r * 1.104,
            Y * r * 1.104,
            Z * r * 1.044,
            front,
            w,
            14,
            9,
            uv(119, 236),
        )
for s in sides:
    a, k, h, q = claws[s]
    n = f"Arm.{s}"
    side = R * s
    segment(a, k, 0.104, group(n))
    segment(k, h, 0.126, group(n + ".Lower"), red=True)
    for p, w, r in [(k, group(n), 0.13), (h, group(n + ".Lower"), 0.157)]:
        oval(p, R * r, F * r, Z * r * 0.915, front, w, 18, 13, uv(145, 288))
        for i in range(7):
            out = side * cos(i) + Z * sin(i)
            c = p + out * r * 0.867
            thorn(c, out * 0.069 - F * 0.073, 0.039, w, rng.choice([rust, clay, poppy]))
            bead(c, 0.027, w, rng.choice([oxide, rust, wet]))
    # Curved ceramic tips break out of a knobbly red socket. Dark blue
    # veining branches at each fracture; the inner thumb opens separately.
    for thumb in (False, True):
        w = group(n + (".Thumb" if thumb else ".Claw"))
        line = (
            [
                h,
                h + P(-0.136 * s, 0.087, -0.087),
                q + P(0.224 * s, -0.214, 0.086),
                q + P(-0.014 * s, -0.069, 0.014),
            ]
            if thumb
            else [
                h,
                h + P(-0.022 * s, 0.217, -0.059),
                q + P(0.251 * s, -0.122, 0.103),
                q,
            ]
        )

        def plate(t, v):
            c = path(line, t)
            axis = (path(line, t + 0.001) - path(line, t - 0.001)).normalized()
            dx = axis.cross(Z).normalized()
            dy = axis.cross(dx)
            a = tau * v
            r = (
                (0.086 if thumb else 0.172)
                * (1 - t) ** 0.806
                * (1 + 0.107 * sin(pi * t) + 0.037 * cos(a * 5))
            )
            return c + r * (dx * cos(a) + dy * sin(a) * 0.871), w, (t, v)

        for lo, hi, m in [
            (0, 0.112, oxide),
            (0.112, 0.175, clay),
            (0.175, 0.207, indigo),
            (0.207, 0.413, porcelain),
            (0.413, 0.436, indigo),
            (0.436, 0.461, clay),
            (0.461, 0.824, porcelain),
            (0.824, 1, milk),
        ]:
            grid(6, 17, lambda t, v: plate(lo + (hi - lo) * t, v), m)
        for i in range(7):
            t = rng.uniform(0.171, 0.662)
            v = i / 7

            def crack(u):
                return plate(t + u * 0.31, v + 0.085 * u + 0.016 * sin(26 * u))[0]

            tube(crack, lambda t: 0.0063 - 0.004 * t, w, indigo, 15, 4)
            for j in range(2):
                u = 0.173 + 0.343 * j
                c = crack(u)
                e = plate(t + u * 0.26 + 0.038, v + 0.112 + 0.017 * j)[0]
                tube(lambda t: c.lerp(e, t), 0.0031, w, indigo, 3, 4)
        for j in range(9):
            t = 0.183 + j * 0.077
            c = path(line, t)
            d = (q - h).normalized()
            out = d.cross(Z).normalized() * s * (-1 if thumb else 1)
            r = (0.08 if thumb else 0.168) * (1 - t) ** 0.8
            thorn(c + out * r * 0.793, out * r * 0.44, 0.023 * (1 - t), w, ivory)
    for i in range(73):
        w = group(n + ".Lower")
        t = rng.uniform(0.129, 0.879)
        c = k.lerp(h, t) + P(s * 0.124 * sin(i), 0.023, 0.121 * cos(i))
        bead(
            c,
            rng.uniform(0.007, 0.021),
            w,
            rng.choice([poppy, oxide, ivory, marl, rust]),
        )
oval(
    head + F * 0.067,
    R * 0.289,
    F * 0.158,
    Z * 0.149,
    front,
    skull,
    29,
    19,
    uv(358, 241),
)
oval(head + F * 0.171 - Z * 0.03, R * 0.124, F * 0.036, Z * 0.077, ink, skull)
for s in sides:
    n = str(s)
    side = R * s
    w = group("Eye." + n)
    c = P(s * 0.185, 0.602, 0.741)
    out = (F + 0.331 * side + 0.249 * Z).normalized()
    up = (Z - out * out.z).normalized()
    dx = up.cross(out)
    oval(c, dx * 0.057, up * 0.053, out * 0.071, front, w, 20, 12, uv(367, 218))
    for v, r, m in [(0.027, 0.054, oxide), (0.046, 0.048, clay), (0.058, 0.039, ochre)]:
        tube(
            lambda t: c + out * v + (dx * cos(tau * t) + up * sin(tau * t)) * r,
            0.009,
            w,
            m,
            22,
            6,
        )
    oval(c + out * 0.061, dx * 0.04, up * 0.04, out * 0.038, jet, w, 21, 13)
    tube(
        lambda t: c + out * 0.09 + (dx * cos(tau * t) + up * sin(tau * t)) * 0.024,
        0.003,
        w,
        honey,
        19,
    )
    bead(c + out * 0.094 + up * 0.015 - dx * 0.009, 0.0072, w, milk)
    for i in range(5):
        p = c + (up * sin(i * pi / 4) + dx * cos(i * pi / 4)) * 0.052
        thorn(p, up * 0.036 + F * 0.009, 0.013, w, clay)
    w = group("Jaw." + n)
    for i in range(4):
        p = P(s * (0.022 + 0.033 * i), 0.569 - 0.006 * i, 0.634)
        bend = F * (0.089 + 0.023 * sin(i)) + side * 0.023
        d = P(-s * 0.021, 0.089, -0.127 - 0.061 * sin(0.65 * i))
        tube(
            lambda t: p + d * t + bend * sin(t * pi),
            lambda t: 0.029 * (1 - 0.944 * t),
            w,
            rust if i % 2 else clay,
            14,
            7,
        )
        for j in range(4):
            t = 0.323 + j * 0.128
            c = p + d * t + bend * sin(t * pi)
            thorn(c, -side * 0.029 + Z * 0.017, 0.007, w, mink)
    w = group("Feel." + n)
    points = [
        P(0.144 * s, 0.438, 0.56),
        P(0.243 * s, 0.656, 0.471),
        P(0.324 * s, 0.862, 0.524),
        P(0.327 * s, 1.046, 0.46),
    ]
    for j in range(3):
        p, q = points[j : j + 2]
        axis = (q - p).normalized()
        oval(p, side * 0.052, F * 0.061, Z * 0.059, front, w, 13, 9, uv(289, 277))
        tube(
            lambda t: p.lerp(q, t),
            lambda t: 0.044 * (1 - 0.316 * t),
            w,
            rust if j == 0 else chestnut,
        )
        for t in (0.15, 0.417, 0.777):
            c = p.lerp(q, t)
            bead(c, 0.04, w, mink)
    for j in sides:
        c = points[-1]
        d = P(j * 0.025, 0.106, -0.146 - 0.079 * (j > 0))
        tube(
            lambda t: c + d * t + Z * 0.031 * sin(t * pi),
            lambda t: 0.03 * (1 - 0.949 * t),
            w,
            clay,
            12,
            6,
        )

mesh = bpy.data.meshes.new("Crackled porcelain")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Shingle Snatcher · Veil Coast Frontier", mesh)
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
actor.modifiers.new("Coast runner", "ARMATURE").object = rig
counts = (94, 32, 64, 18, 66, 54)


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    walk = name == "Move"
    wind = 1 if idle or walk else 0.5 - 0.5 * cos(p)
    breathe = idle * sin(p * 2)
    gait = walk * sin(p)

    def snap(a, b, c, d):
        return beat("Attack", a / 64, b / 64, c / 64, d / 64)

    twitch = beat("Idle", 0.163, 0.211, 0.272, 0.443) - beat(
        "Idle", 0.622, 0.714, 0.826, 0.949
    )
    roll = snap(1, 16, 25, 39)
    still = snap(8, 19, 24, 32)
    coil = snap(17, 31, 34, 42)
    openclaw = snap(20, 34, 36, 42)
    thrust = snap(32, 42, 42, 58)
    drag = snap(42, 49, 52, 63)
    flare = snap(13, 24, 44, 61)
    hit = beat("Hit", 0, 0.219, 0.321, 0.704)
    catch = beat("Hit", 0.301, 0.611, 0.673, 0.976)
    rattle = beat("Victory", 0, 0.166, 0.281, 0.494)
    lift = beat("Victory", 0.254, 0.471, 0.741, 0.963)
    close = beat("Victory", 0.453, 0.496, 0.528, 0.611) + beat(
        "Victory", 0.639, 0.671, 0.699, 0.763
    )
    listless = beat("Yield", 0, 0.251, 0.274, 0.574)
    stagger = beat("Yield", 0.188, 0.478)
    sink = beat("Yield", 0.483, 0.89)
    shift = P(
        0.051 * gait
        - 0.025 * still
        + 0.07 * coil
        - 0.022 * thrust
        - 0.041 * drag
        + 0.106 * hit
        - 0.048 * catch
        + 0.053 * rattle * sin(5 * p)
        + 0.071 * stagger,
        0.019 * breathe
        - 0.072 * coil
        + 0.197 * thrust
        - 0.155 * drag
        - 0.116 * hit
        - 0.086 * lift
        - 0.062 * listless,
        0.018 * breathe
        - 0.046 * gait * gait
        - 0.054 * still
        - 0.036 * coil
        + 0.021 * thrust
        - 0.083 * drag
        - 0.039 * hit
        - 0.108 * catch
        + 0.058 * lift
        - 0.098 * listless
        - 0.106 * stagger
        - 0.099 * sink,
    )
    rot = (
        Q(
            Z,
            0.036 * twitch
            - 0.091 * gait
            - 0.142 * coil
            + 0.039 * drag
            + 0.23 * hit
            + 0.096 * rattle * sin(5 * p)
            + 0.161 * stagger,
        )
        @ Q(
            F,
            0.033 * gait
            + 0.171 * coil
            + 0.043 * drag
            + 0.126 * hit
            + 0.174 * listless
            - 0.114 * stagger,
        )
        @ Q(
            R,
            0.022 * breathe
            + 0.093 * still
            - 0.122 * coil
            + 0.072 * drag
            - 0.118 * hit
            + 0.074 * catch
            - 0.219 * lift
            + 0.096 * sink,
        )
    )
    key("Root", rot, shift)
    key(
        "Head",
        Q(
            Z,
            0.126 * twitch
            + 0.047 * gait
            - 0.136 * roll
            + 0.254 * coil
            - 0.171 * drag
            + 0.119 * hit
            + 0.211 * rattle * sin(p * 4)
            - 0.129 * stagger,
        )
        @ Q(
            R,
            0.043 * breathe
            + 0.103 * still
            - 0.096 * thrust
            + 0.175 * catch
            - 0.162 * lift
            + 0.246 * sink,
        ),
    )
    key(
        "Pebble",
        Q(R, -1.414 * roll + 0.081 * rattle * sin(p * 5) + 0.146 * hit + 0.416 * sink)
        @ Q(Z, -0.267 * roll),
        P(
            0.081 * roll,
            -0.147 * roll,
            0.101 * roll + 0.037 * 4 * roll * (1 - roll) + 0.067 * hit + 0.034 * rattle,
        ),
    )
    for s in sides:
        a, k, h, q = claws[s]
        n = f"Arm.{s}"
        key(
            f"Eye.{s}",
            Q(
                Z,
                0.182 * twitch
                + 0.26 * s * roll
                - 0.311 * coil
                + 0.241 * drag
                - 0.438 * s * hit
                + 0.122 * rattle,
            )
            @ Q(
                R,
                0.059 * wind * sin(3 * p + s)
                - 0.179 * roll
                + 0.229 * drag
                - 0.241 * lift
                + 0.63 * sink,
            ),
            Z * (-0.021 * still - 0.024 * hit - 0.035 * sink),
        )
        key(
            f"Feel.{s}",
            Q(
                Z,
                s
                * (
                    0.073 * wind * sin(3 * p + s)
                    - 0.222 * coil
                    + 0.186 * thrust
                    + 0.322 * catch
                    + 0.286 * lift
                    + 0.147 * stagger
                ),
            )
            @ Q(
                R,
                0.061 * wind * sin(p * 4 + s)
                - 0.133 * still
                - 0.234 * thrust
                + 0.138 * drag
                - 0.312 * hit
                - 0.37 * lift
                - 0.569 * sink
                - 0.219 * catch,
            ),
        )
        key(
            f"Jaw.{s}",
            Q(
                Z,
                s
                * (
                    0.08 * wind * sin(6 * p)
                    + 0.17 * coil
                    + 0.331 * thrust
                    + 0.174 * hit
                    + 0.241 * rattle
                    + 0.139 * sink
                ),
            )
            @ Q(R, -0.081 * breathe - 0.167 * coil - 0.157 * lift),
        )
        for i in range(2):
            key(
                f"Kelp.{s}.{i}",
                Q(
                    F,
                    s
                    * (
                        0.069 * wind * sin(p * 2 + 0.541 * i)
                        + 0.132 * thrust
                        - 0.169 * drag
                        + 0.207 * hit
                        - 0.163 * lift
                        + 0.226 * stagger
                    ),
                )
                @ Q(
                    R,
                    0.071 * gait
                    - 0.069 * coil
                    + 0.241 * thrust
                    - 0.082 * catch
                    + 0.173 * rattle
                    + 0.18 * sink,
                ),
            )
        # Counter-rotate against the leaning shell so the closing point
        # of the active chela crosses the lane only at full extension.
        upper = s * (
            0.024 * breathe
            + 0.041 * gait
            + 0.048 * hit
            + 0.192 * catch
            + 0.091 * rattle
            + 0.039 * lift
            + 0.153 * stagger
        )
        lower = s * (
            0.039 * twitch
            + 0.042 * gait
            - 0.156 * hit
            + 0.143 * catch
            - 0.084 * lift
            + 0.074 * stagger
        )
        sweep = s * (
            0.026 * twitch
            + 0.071 * wind * sin(p)
            + 0.143 * hit
            + 0.207 * lift
            + 0.143 * stagger
        )
        raise_arm = (
            0.019 * breathe
            + 0.053 * gait * gait
            + 0.203 * hit
            + 0.138 * catch
            + 0.174 * rattle
            + 0.721 * lift
            + 0.226 * listless
            + 0.183 * stagger
            + 0.108 * sink
        )
        pinch = (
            0.069 * (idle or walk) * (1 - cos(2 * p))
            + 0.144 * hit
            + 0.197 * rattle
            + 0.481 * lift
            - 0.46 * close
            + 0.061 * listless
            + 0.213 * stagger
        )
        if s < 0:
            upper += -0.163 * coil + 0.39 * thrust + 0.019 * drag
            lower += 0.137 * coil - 0.106 * thrust - 0.081 * drag
            sweep += 0.038 * coil + 0.106 * thrust - 0.134 * drag
            raise_arm += 0.131 * still + 0.557 * coil + 0.241 * thrust + 0.286 * drag
            pinch += 0.694 * openclaw
        else:
            upper += 0.324 * flare + 0.236 * thrust
            lower += 0.242 * flare + 0.131 * thrust
            sweep += 0.053 * flare - 0.017 * thrust
            raise_arm += (
                0.146 * still
                + 0.214 * coil
                + 0.081 * flare
                + 0.114 * thrust
                + 0.145 * drag
            )
            pinch += 0.086 * coil
        qa = Q(Z, upper) @ Q(R, -raise_arm * 0.376)
        qb = Q(Z, lower) @ Q(R, -raise_arm * 0.624)
        qc = Q(Z, sweep) @ Q(R, -raise_arm) @ Q(F, s * 0.119 * lift)
        if s < 0:
            qc = qc @ Q((q - h).normalized(), 1.41 * openclaw + 0.31 * coil)
        key(n, rot.inverted() @ qa)
        key(n + ".Lower", qa.inverted() @ qb)
        key(n + ".Claw", qb.inverted() @ qc)
        key(n + ".Thumb", Q(Z, -s * pinch))
    # Walk in staggered groups of four. Helpers keep a stable knee
    # plane on the two outer legs while the shoulder rolls.
    for n, (a, k, h, q) in legs.items():
        _, s, j = n.split(".")
        j = int(j)
        s = int(s)
        phase = s * (-1 if j % 2 else 1)
        cycle = p - 0.234 * j
        stepup = walk * max(0, sin(cycle) * phase) ** 2
        advance = snap(18 + 3 * j, 29 + 3 * j, 47 + j, 59 + j) if phase > 0 else 0
        tripod = 4 * advance * (1 - advance)
        tap = (1 - cos(6 * p)) * 0.5 * rattle if j % 2 == 1 else 0
        tuck = stagger if phase > 0 else sink
        offset = P(
            0.058 * walk * sin(cycle) * phase - 0.156 * s * tuck,
            -0.176 * walk * cos(cycle) * phase + 0.191 * advance,
            0.144 * stepup
            + 0.128 * tripod
            + 0.113 * tap
            + 0.087 * 4 * tuck * (1 - tuck),
        )
        foot = Q(F, s * (0.191 * stepup + 0.311 * tuck)) @ Q(
            R, 0.16 * stepup - 0.176 * tripod
        )
        target = q + offset + foot @ (h - q)
        origin = root + shift + rot @ (a - root)
        delta = target - origin
        axis = delta.normalized()
        u = k - a
        v = h - k
        excess = axis * max(0, delta.length - u.length - v.length + 0.0001)
        delta -= excess
        d = (u.length_squared - v.length_squared + delta.length_squared) / (
            2 * delta.length
        )
        out = u - u.dot((h - a).normalized()) * (h - a).normalized()
        normal = (out - axis * out.dot(axis)).normalized()
        joint = axis * d + normal * max(0, u.length_squared - d * d) ** 0.5
        left = u.rotation_difference(joint)
        right = v.rotation_difference(delta - joint)
        key(n, rot.inverted() @ left, rot.inverted() @ excess)
        key(n + ".Lower", left.inverted() @ right)
        key(n + ".Foot", right.inverted() @ foot)


bake(rig, counts, pose)
