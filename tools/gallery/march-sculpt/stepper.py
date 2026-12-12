"""Crust Stepper. Run on the restored Salt Waste Frontier blend at 24 fps."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.find_armature().data.bones) == 16
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(4200)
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


F = Q(Z, 1.023) @ (-Y)
R = Q(Z, 1.023) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Salt Waste Frontier", folder / "march-concepts/crust_stepper.webp")
back = paint("Winter pelage", folder / "march-back-paintings/crust_stepper-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
charcoal = material("River rock", (0.024, 0.019, 0.018))
seal = material("Soot", (0.014, 0.011, 0.012))
umber = material("Sable", (0.039, 0.022, 0.019))
gloss = material("Smoked fur", (0.071, 0.041, 0.031))
chestnut = material("Casing", (0.098, 0.051, 0.033))
rust = material("Cinnamon", (0.16, 0.096, 0.061))
mink = material("Mink", (0.218, 0.153, 0.104))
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


def lock(p, q, r, d, w, m):
    strand = q - p
    side = strand.cross(d).normalized()
    if side.length < 0.5:
        side = strand.orthogonal().normalized()
    twist = rng.uniform(-0.641, 0.641)

    def sample(t, v):
        f = 2 * v - 1
        width = r * (0.449 + 0.662 * sin(pi * t)) * (1 - 0.958 * t**5)
        tip = (
            p.lerp(q, t)
            + d * width * (0.44 - 0.28 * abs(f))
            + side * width * (f + twist * t)
        )
        return tip, w, (t, v)

    grid(5, 3, sample, m)


salt = material("Salt", (0.621, 0.504, 0.432))
ice = material("Prism", (0.463, 0.432, 0.461))
chalk = material("Rime", (0.862, 0.754, 0.693))
grey = material("Old ash", (0.132, 0.094, 0.083))
marl = material("Halite", (0.327, 0.274, 0.257))
for m in (ice, salt, chalk):
    m.roughness = 0.254
    m.metallic = 0.169
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
pivot = P(0, 0, 1.325)
shoulder = P(0, 0.324, 1.419)
atlas = P(0, 0.845, 1.964)
muzzle = P(0, 1.279, 2.047)
sides = (-1, 1)
bones["Root"].head = pivot
bones["Root"].tail = shoulder


def joint(n, a, b, parent):
    bn = bones.new(n)
    bn.head = a
    bn.tail = b
    bn.parent = bones[parent]


joint("Neck", shoulder, atlas, "Root")
joint("Head", atlas, muzzle, "Neck")
joint("Jaw", P(0, 0.984, 1.946), P(0, 1.209, 1.977), "Head")
joint("Ruff", P(0, 0.855, 1.866), P(0, 0.892, 1.388), "Neck")
joint("Tail", P(0, -0.803, 1.537), P(0, -1.012, 1.023), "Root")
legs = {}
ears = {}
for s in sides:
    e = P(s * 0.114, 0.86, 2.011)
    f = e + P(0.191 * s, -0.157, 0.052)
    ears[s] = e, f
    joint(f"Ear.{s}", e, f, "Head")
    for rear in [True, False]:
        n = ("Hind." if rear else "Fore.") + str(s)
        if rear:
            a = P(0.116 * s, -0.589 + 0.031 * s, 1.419)
            k = P(0.202 * s, -0.398 + 0.033 * s, 1.007)
            h = P(0.216 * s, -0.848 + 0.138 * s, 0.636)
            q = P(0.234 * s, -0.802 + 0.209 * s, 0.157)
        else:
            a = P(0.105 * s, 0.409 + 0.033 * s, 1.446)
            k = P(0.154 * s, 0.257 + 0.082 * s, 0.998)
            h = P(0.172 * s, 0.487 + 0.109 * s, 0.664)
            q = P(0.192 * s, 0.468 + 0.132 * s, 0.157)
        legs[n] = a, k, h, q
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Cannon", h, q, n + ".Lower")
        joint(n + ".Foot", q, q + P(0, 0.106, -0.123), n + ".Cannon")
fissure = P(-0.192, 0.374, 0.016)
for i in range(6):
    joint(f"Crust.{i}", fissure, fissure + Z * 0.114, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
head = group("Head")
neck = group("Neck")
ruff = group("Ruff")
jaw = group("Jaw")
tail = group("Tail")


def gem(p, d, r, w, m=None):
    # Hexagonal columns with a fractured shoulder and pyramidal cap.
    axis = d.normalized()
    a = axis.orthogonal().normalized()
    b = axis.cross(a)
    skew = rng.uniform(0.473, 0.856)
    color = m or rng.choice([salt, salt, marl, ice, chalk])

    def prism(u, v):
        level = int(round(3 * u))
        h = [0, 0.191, skew, 1][level]
        radius = [0.489, 1, 0.804, 0.023][level] * r
        q = p + d * h + radius * (a * sin(tau * v) + b * cos(tau * v))
        return q, w, (u, v)

    grid(3, 5, prism, color, True)


def node(p, r, w, m):
    oval(p, R * r, F * r, Z * r, m, w, 10, 6)


def strand(p, q, d, r, w, m):
    bend = rng.uniform(-1, 1) * r * 0.251

    def hair(t):
        return p.lerp(q, t) + d * (0.866 * r * sin(pi * t) + bend * sin(7 * t))

    lock(p, q, r, d, w, m)
    tube(hair, lambda t: r * 0.168 * (1 - 0.916 * t), w, m, 6, 3)


# Wide pelvis, pinched flank and a heavier heart girth. Neck and
# haunch seams share the underlying coat instead of rigid shells.
outline = [
    (-0.956, 1.347, 0.022, 0.021),
    (-0.875, 1.34, 0.201, 0.217),
    (-0.71, 1.334, 0.254, 0.296),
    (-0.576, 1.341, 0.262, 0.303),
    (-0.387, 1.358, 0.204, 0.237),
    (-0.178, 1.311, 0.249, 0.289),
    (0.019, 1.298, 0.263, 0.327),
    (0.238, 1.309, 0.246, 0.345),
    (0.413, 1.329, 0.217, 0.327),
    (0.564, 1.368, 0.154, 0.231),
    (0.633, 1.436, 0.051, 0.076),
]


def flank(t, v):
    y, z, x, h = profile(outline, t)
    a = tau * v
    outward = R * sin(a) + Z * cos(a)
    p = P(x * sin(a), y, z + h * cos(a))
    p += outward * (0.004 * cos(9 * a + 17 * t) + 0.003 * sin(48 * t + 12 * a))
    return (
        p,
        mix("Root", "Neck", ease((t - 0.681) / 0.319) * 0.628),
        uv(163 + 212 * t, 267 - 51 * cos(a) + 5 * sin(a)),
    )


grid(53, 38, flank, front)
for i in range(396):
    t = rng.uniform(0.073, 0.914)
    v = rng.random()
    a = v * tau
    d = R * sin(a) + Z * cos(a)
    p, w, _ = flank(t, v)
    size = rng.uniform(0.063, 0.127)
    q = p + d * 0.026 - F * size - Z * (0.097 - 0.082 * max(0, cos(a)))
    strand(
        p - d * 0.007,
        q,
        d,
        rng.uniform(0.008, 0.024),
        w,
        rng.choice([mink, gloss, grey, umber, chestnut, rust]),
    )
    if i % 6 == 0 and cos(a) > 0.31:
        gem(p - d * 0.009, d * 0.034, 0.018, w, marl)


def throat(t, v):
    a = tau * v
    c = path(
        [
            P(0, 0.312, 1.346),
            P(0, 0.594, 1.518),
            P(0, 0.717, 1.797),
            P(0, 0.874, 1.989),
        ],
        t,
    )
    r = 0.218 - 0.126 * t + 0.027 * sin(t * pi)
    d = R * sin(a) + (0.844 * F - 0.536 * Z) * cos(a)
    p = c + r * d + F * (0.041 * cos(a))
    p += d * 0.006 * sin(18 * a + t * 13)
    return (
        p,
        mix("Root", "Neck", ease(t * 2.23)),
        uv(415 + 22 * cos(a) + 12 * sin(a), 237 - 109 * t),
    )


grid(28, 36, throat, front)
for i in range(216):
    t = rng.uniform(0.149, 0.96)
    v = rng.uniform(-0.5, 0.5)
    a = tau * v
    d = R * sin(a) + F * cos(a)
    p, w, _ = throat(t, v)
    pale = cos(a) > 0.541
    q = p + d * rng.uniform(0.023, 0.077) - F * 0.026 - Z * rng.uniform(0.079, 0.193)
    strand(
        p - 0.007 * d,
        q,
        d,
        rng.uniform(0.011, 0.029),
        w,
        rng.choice(
            [mink, grey, chestnut, silt] if pale else [seal, gloss, chestnut, grey]
        ),
    )
for i in range(76):
    x = rng.uniform(-0.095, 0.095)
    p = P(x, 0.899 - abs(x) * 0.416, 1.865 - rng.uniform(0.021, 0.228))
    q = p + P(x * 0.063, 0.037 + rng.uniform(-0.041, 0.034), -rng.uniform(0.146, 0.354))
    strand(
        p - F * 0.047,
        q,
        F,
        rng.uniform(0.01, 0.023),
        ruff,
        rng.choice([silt, mink, rust, chestnut]),
    )


def plume(t):
    return path(
        [
            P(0, -0.789, 1.551),
            P(0, -0.957, 1.479),
            P(0, -1.023, 1.236),
            P(0, -0.993, 1.076),
        ],
        t,
    )


tube(
    plume,
    lambda t: 0.026 + 0.072 * sin(pi * (t + 0.041)),
    tail,
    back,
    19,
    11,
    patch(423, 213, 16, 114),
)
for i in range(53):
    a = rng.uniform(0, tau)
    t = rng.uniform(0.09, 0.916)
    d = R * sin(a) - F * cos(a)
    p = plume(t) + d * (0.025 + 0.064 * sin(pi * t))
    strand(
        p,
        p + d * 0.028 - Z * rng.uniform(0.078, 0.181),
        d,
        rng.uniform(0.014, 0.033),
        tail,
        rng.choice([mink, gloss, chestnut, silt]),
    )
# Loft the cheek, straight nasal bridge and narrow muzzle along the
# actual line of the raised face. The lower lip has a separate hinge.
rows = [
    (0.778, 1.982, 0.038, 0.051),
    (0.843, 2.002, 0.11, 0.134),
    (0.947, 2.009, 0.139, 0.141),
    (1.026, 2.007, 0.128, 0.112),
    (1.087, 2.016, 0.098, 0.077),
    (1.149, 2.03, 0.084, 0.061),
    (1.247, 2.054, 0.077, 0.053),
    (1.292, 2.056, 0.051, 0.036),
]


def cheek(t, v):
    y, z, x, h = profile(rows, t)
    a = tau * v
    p = P(x * sin(a), y, z + h * cos(a))
    return p, head, uv(433 + 72 * t, 113 - 14 * cos(a) + 3 * sin(a))


grid(31, 36, cheek, front, True)
oval(
    P(0, 1.153, 1.977),
    R * 0.068,
    F * 0.139 + Z * 0.027,
    Z * 0.034,
    front,
    jaw,
    24,
    10,
    uv(483, 119),
)
oval(P(0, 1.245, 2.041), R * 0.077, F * 0.062, Z * 0.049, gloss, head, 24, 12)
oval(P(0, 1.277, 2.068), R * 0.077, F * 0.046, Z * 0.036, ink, head, 24, 12)
for s in sides:
    side = R * s
    gaze = (0.891 * side + 0.452 * F).normalized()
    along = (0.891 * F - 0.452 * side).normalized()
    eye = P(0.117 * s, 1.021, 2.051)
    oval(
        eye - gaze * 0.011, along * 0.058, gaze * 0.026, Z * 0.043, umber, head, 20, 12
    )
    oval(
        eye + gaze * 0.009, along * 0.031, gaze * 0.018, Z * 0.023, honey, head, 20, 12
    )
    oval(eye + gaze * 0.017, along * 0.026, gaze * 0.014, Z * 0.019, jet, head, 20, 12)
    for j in [-1, 1]:

        def lid(t):
            a = pi * t
            return (
                eye
                + gaze * (0.013 + 0.008 * sin(a))
                + along * (0.037 * cos(a))
                + Z * (j * 0.021 * sin(a) - 0.012 * cos(a))
            )

        tube(
            lid,
            lambda t: 0.004 + 0.004 * sin(pi * t),
            head,
            seal if j == 1 else mink,
            16,
            6,
        )
        if j == 1:
            tube(lambda t: lid(t) + Z * 0.015, 0.006, head, mink, 15, 5)
    node(eye + along * 0.012 + gaze * 0.027 + Z * 0.009, 0.0046, head, shine)
    node(eye + along * 0.019 + gaze * 0.025 + Z * 0.005, 0.002, head, salt)
    oval(P(0.049 * s, 1.306, 2.074), side * 0.017, F * 0.009, Z * 0.013, jet, head)
    tube(
        lambda t: P(
            s * (0.064 + 0.005 * sin(pi * t) - 0.023 * t**7),
            1.113 + 0.168 * t,
            1.989 + 0.022 * t - 0.004 * sin(5 * t),
        ),
        0.006,
        head,
        ink,
        16,
        5,
    )
    for k in range(12):
        x = k / 12
        p = P(s * (0.055 + 0.011 * x), 1.191 + 0.074 * x, 2.019 + 0.012 * sin(k))
        tube(
            lambda t: p + P(0.042 * s * t, 0.061 * t, -0.032 * t * t),
            lambda t: 0.0017 * (1 - 0.956 * t),
            head,
            gloss,
            7,
            3,
        )
    for i in range(23):
        a = rng.uniform(0.84, 2.343)
        p, w, _ = cheek(rng.uniform(0.223, 0.464), s * a / tau)
        lock(
            p,
            p - F * 0.064 - Z * 0.036,
            0.009,
            side,
            w,
            rng.choice([mink, chestnut, gloss, grey]),
        )
    e, f = ears[s]
    w = group(f"Ear.{s}")

    def pinna(u, v):
        bow = sin(pi * u) ** 0.849
        q = (
            e.lerp(f, u)
            + Z * (0.071 * (2 * v - 1) * bow)
            + F * (0.104 * (v - 0.5) ** 2 - 0.044) * bow
        )
        return q, w, uv(399 + 24 * u, 100 + 11 * v)

    grid(16, 10, pinna, front, s > 0)
    for i in (0, 1):
        tube(lambda t: pinna(t, i)[0], 0.009, w, mink, 17, 5)
    tube(lambda t: pinna(t, 0.518)[0], lambda t: 0.014 * sin(t * pi), w, umber, 16, 6)
# Paired back-swept beams, branching tines and halite columns.
for s in sides:

    def tine(line, r, order=0):
        def center(t):
            return path(line, t)

        def radius(t):
            return r * (1 - 0.966 * t**1.49) * (0.944 + 0.091 * sin(t * 44))

        tube(center, radius, head, back, 20 if order else 39, 9, patch(271, 71, 13, 16))
        for i in range(5 if order else 11):
            t = rng.uniform(0.04, 0.758)
            p = center(t)
            a = rng.uniform(0, tau)
            d = R * sin(a) + Z * cos(a)
            node(
                p + d * radius(t) * 0.754,
                0.011 if order else 0.016,
                head,
                rng.choice([mink, gloss, chestnut]),
            )
        for i in range(2 if order else 5):
            t = rng.uniform(0.286, 0.868)
            p = center(t)
            d = P(s * rng.uniform(-0.2, 0.54), -0.163, 1 if i % 4 else -1)
            gem(
                p,
                d * (0.064 if order else rng.uniform(0.083, 0.153)),
                0.015 if order else 0.033,
                head,
            )

    def horn(*row):
        return [P(x * s, y, z) for x, y, z in row]

    beam = horn(
        (0.077, 0.931, 2.081),
        (0.172, 0.863, 2.163),
        (0.346, 0.681, 2.191),
        (0.512, 0.489, 2.191),
        (0.629, 0.315, 2.252),
        (0.721, 0.231, 2.336),
    )
    tine(beam, 0.061)
    for line, r in [
        (
            horn((0.178, 0.862, 2.161), (0.271, 0.948, 2.286), (0.246, 1.003, 2.407)),
            0.03,
        ),
        (
            horn(
                (0.318, 0.721, 2.181),
                (0.407, 0.692, 2.314),
                (0.416, 0.613, 2.491),
                (0.418, 0.544, 2.553),
            ),
            0.042,
        ),
        (
            horn((0.41, 0.683, 2.321), (0.498, 0.518, 2.419), (0.527, 0.459, 2.486)),
            0.026,
        ),
        (
            horn(
                (0.531, 0.464, 2.192),
                (0.664, 0.416, 2.287),
                (0.668, 0.365, 2.442),
                (0.639, 0.359, 2.512),
            ),
            0.036,
        ),
        (
            horn((0.649, 0.42, 2.278), (0.787, 0.336, 2.382), (0.839, 0.257, 2.438)),
            0.022,
        ),
        (horn((0.301, 0.741, 2.196), (0.373, 0.684, 2.089)), 0.02),
        (horn((0.564, 0.415, 2.222), (0.609, 0.401, 2.108)), 0.019),
    ]:
        tine(line, r, 1)
    for t in [0.356, 0.536, 0.794]:
        gem(path(beam, t), P(s * 0.016, -0.021, 0.178), 0.042, head, ice)
    for j in range(8):
        root = path(beam, (j + 0.51) / 9)
        gem(
            root,
            P(0.024 * s, 0.016, rng.uniform(0.043, 0.118)),
            rng.uniform(0.018, 0.031),
            head,
        )
# Rounded muscle bellies, hock ridges, spoon-shaped cloven hoofs
# and a crust of faceted mineral deposits on the cannon bones.
for n, (a, k, h, q) in legs.items():
    rear = n.startswith("Hind")
    s = 1 if a.dot(R) > 0 else -1
    side = R * s
    for i, (start, end, w) in enumerate(
        [(a, k, group(n)), (k, h, group(n + ".Lower")), (h, q, group(n + ".Cannon"))]
    ):
        span = end - start
        axis = span.normalized()
        normal = side.cross(axis).normalized()
        width = axis.cross(normal)

        def mass(t):
            if i == 0:
                return (0.184 if rear else 0.154) * (
                    0.654 + 0.368 * sin(0.973 + t * 2.864)
                )
            if i == 1:
                return 0.053 + (0.069 if rear else 0.046) * (1 - t) ** 1.158
            return 0.046 + 0.014 * cos(2 * pi * t)

        def muscle(t, v):
            m = mass(t)
            b = tau * v
            d = width * sin(b) + normal * cos(b) * (1.09 if i != 0 else 1.268)
            p = start.lerp(end, t) + m * d
            p += Z * (0.039 * sin(b) * sin(pi * t) if i == 0 else 0.004)
            return (
                p,
                w,
                uv(
                    (186 if rear else 366) + (18 - i * 4) * sin(b),
                    241 + 81 * i + 78 * t + 5 * cos(b),
                ),
            )

        grid(19, 16, muscle, front, True)
        oval(
            start,
            width * mass(0),
            normal * mass(0) * 1.18,
            axis * mass(0) * 0.93,
            front,
            w,
            16,
            10,
            uv(181 if rear else 369, 242 + 81 * i),
        )
        oval(
            end,
            width * mass(1),
            normal * mass(1) * 1.17,
            axis * mass(1),
            front,
            w,
            16,
            10,
            uv(183 if rear else 368, 302 + 81 * i),
        )
        if i < 2:
            for j in range(84 if not i else 28):
                t = rng.uniform(0.006, 0.849)
                v = rng.random()
                p, _, _ = muscle(t, v)
                d = (p - start.lerp(end, t)).normalized()
                lock(
                    p,
                    p + d * 0.029 - Z * rng.uniform(0.059, 0.132) - F * 0.022,
                    0.023,
                    d,
                    w,
                    rng.choice([mink, grey, gloss, chestnut]),
                )
        else:
            for j in range(56):
                t = rng.random() ** 0.593
                v = rng.random()
                p, _, _ = muscle(t, v)
                d = (p - start.lerp(end, t)).normalized()
                r = rng.uniform(0.009, 0.029)
                gem(p - d * 0.008, d * r * 1.42 + Z * r * 0.869, r, w)
            tube(lambda t: muscle(t, 0.223)[0], 0.006, w, ivory, 14, 5)
    w = group(n + ".Foot")
    oval(q, R * 0.064, F * 0.068, Z * 0.071, marl, w, 12, 9)
    for j in [-1, 1]:

        def toe(t, v):
            angle = v * tau
            b = q + P(j * (0.038 + 0.011 * t), 0.114 - 0.108 * t, -0.157 + 0.138 * t)
            return (
                b + P(0.043 * sin(angle), 0.089 * cos(angle), 0) * (1 - 0.418 * t),
                w,
                (t, v),
            )

        grid(9, 14, toe, seal)
        grid(
            2,
            14,
            lambda t, v: (
                toe(0, v)[0].lerp(q + P(j * 0.038, 0.114, -0.157), t),
                w,
                (t, v),
            ),
            charcoal,
        )
        for l in range(5):
            tube(lambda t: toe(0.028 + 0.963 * t, l / 5)[0], 0.0029, w, gloss, 8, 4)
        for l in range(17):
            p = toe(rng.uniform(0.5, 1), rng.random())[0]
            gem(p, P(0.017 * j, 0.018, 0.036), rng.uniform(0.012, 0.031), w)
# Rest these fine seams inside the raised hoof. Each piece unfolds
# along the ground after the stamp, carrying a small fan of spalled salt.
for i in range(6):
    w = group(f"Crust.{i}")
    start = len(verts)
    a = (-1) ** i

    def trace(t):
        return fissure + P(
            a * (0.044 * sin(2 * pi * t) + 0.016 * sin(5 * pi * t)),
            0.249 * t,
            0.004 * sin(pi * t),
        )

    tube(trace, 0.013, w, seal, 21, 5)
    tube(lambda t: trace(t) + Z * 0.009, 0.006, w, chalk, 21, 4)
    for j in range(4):
        p = trace((j + 0.5) / 4)
        s = (-1) ** j

        def fiss(t):
            return p + P(
                s * ((0.139 + 0.028 * cos(2.524 * j + i)) * t + 0.016 * sin(5 * t)),
                0.096 * t + 0.021 * sin(t * 8),
                0,
            )

        tube(fiss, lambda t: 0.012 * (1 - 0.911 * t), w, chestnut, 9, 5)
        for l in range(4):
            gem(
                fiss(0.21 * l),
                P(0.023 * s, 0.016, rng.uniform(0.043, 0.173)),
                rng.uniform(0.012, 0.028),
                w,
            )
    for j in range(start, len(verts)):
        verts[j] = fissure + (verts[j] - fissure) * 0.027
mesh = bpy.data.meshes.new("Halite and guard hair")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Crust Stepper · Salt Waste Frontier", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = materials[i] not in (ice, salt, marl, chalk)
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Salt walk", "ARMATURE").object = rig

counts = (100, 36, 78, 20, 76, 60)


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    walk = name == "Move"
    pulse = idle * sin(p)
    watch = beat("Idle", 0.053, 0.204, 0.338, 0.479) - beat(
        "Idle", 0.525, 0.679, 0.737, 0.934
    )
    step = walk * sin(p)
    wind = 1 if idle or walk else 0.5 * (1 - cos(p))
    gather = beat("Attack", 0.068, 0.264, 0.432, 42 / 78)
    stamp = beat("Attack", 0.387, 42 / 78, 44 / 78, 0.786)
    return_step = beat("Attack", 0.618, 0.779, 0.797, 0.945)
    hit = beat("Hit", 0, 0.169, 0.247, 0.711)
    brace = beat("Hit", 0.236, 0.556, 0.649, 1)
    rise = beat("Victory", 0.077, 0.348, 0.533, 0.697)
    shake = beat("Victory", 0.472, 0.639, 0.67, 0.872)
    proud = beat("Victory", 0.659, 0.914)
    stumble = beat("Yield", 0, 0.183, 0.213, 0.591)
    kneel = beat("Yield", 0.154, 0.749)
    bow = beat("Yield", 0.438, 0.916)
    shift = P(
        0.039 * step
        + 0.025 * pulse
        + 0.049 * gather
        - 0.031 * stamp
        - 0.103 * hit
        + 0.04 * rise
        - 0.067 * kneel,
        0.014 * pulse
        + 0.024 * walk * sin(2 * p)
        - 0.089 * gather
        + 0.157 * stamp
        - 0.111 * hit
        + 0.052 * brace
        - 0.056 * rise
        + 0.072 * shake
        - 0.084 * kneel,
        0.017 * pulse
        - 0.047 * walk * (0.621 + 0.379 * cos(2 * p))
        - 0.014 * gather
        - 0.137 * stamp
        - 0.036 * return_step
        - 0.1 * hit
        - 0.062 * brace
        + 0.019 * rise
        - 0.102 * shake
        - 0.062 * stumble
        - 0.456 * kneel,
    )
    key("Root", Q(), shift)
    key(
        "Neck",
        Q(
            Z,
            0.142 * watch
            + 0.082 * step
            - 0.119 * gather
            + 0.149 * hit
            + 0.15 * rise
            - 0.197 * shake
            - 0.244 * bow,
        )
        @ Q(
            R,
            0.041 * pulse
            + 0.074 * walk * cos(2 * p)
            - 0.126 * gather
            + 0.419 * stamp
            - 0.217 * hit
            + 0.23 * brace
            - 0.206 * rise
            + 0.267 * shake
            - 0.079 * proud
            - 0.146 * stumble
            + 0.938 * bow,
        ),
    )
    key(
        "Head",
        Q(F, 0.081 * watch + 0.204 * hit - 0.133 * shake + 0.309 * bow)
        @ Q(
            Z,
            0.318 * watch
            - 0.053 * step
            + 0.194 * gather
            - 0.117 * stamp
            - 0.218 * hit
            - 0.195 * rise
            + 0.278 * shake
            - 0.147 * proud
            - 0.17 * bow,
        )
        @ Q(
            R,
            0.027 * pulse
            - 0.051 * walk * cos(2 * p)
            - 0.087 * gather
            + 0.178 * stamp
            - 0.188 * hit
            + 0.114 * brace
            - 0.213 * rise
            + 0.125 * shake
            - 0.07 * proud
            + 0.128 * stumble
            + 0.377 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            R,
            0.034 * idle * (1 - cos(2 * p))
            + 0.051 * walk * (1 - cos(2 * p))
            + 0.092 * gather
            + 0.156 * hit
            + 0.252 * rise
            + 0.139 * stumble,
        ),
    )
    key(
        "Ruff",
        Q(F, 0.117 * step + 0.061 * watch - 0.158 * hit + 0.127 * shake + 0.219 * bow)
        @ Q(
            R,
            0.081 * wind * sin(2 * p)
            - 0.174 * stamp
            + 0.211 * hit
            + 0.165 * rise
            - 0.316 * bow,
        ),
    )
    key(
        "Tail",
        Q(F, 0.124 * wind * sin(2 * p) + 0.109 * hit - 0.198 * shake + 0.323 * bow)
        @ Q(
            R,
            0.07 * pulse
            + 0.173 * walk
            + 0.094 * gather
            + 0.326 * stamp
            + 0.257 * hit
            + 0.23 * rise
            + 0.772 * kneel,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Z,
                s
                * (
                    0.168 * wind * sin(3 * p + s)
                    + 0.258 * gather
                    + 0.426 * stamp
                    + 0.539 * hit
                    - 0.233 * rise
                    + 0.323 * stumble
                    + 0.123 * bow
                ),
            )
            @ Q(
                F,
                s
                * (
                    0.127 * wind * sin(2 * p + s)
                    - 0.118 * stamp
                    + 0.183 * rise
                    - 0.392 * bow
                ),
            ),
        )
    # Hock and wrist bend in opposite directions. Solve the upper two
    # links after rotating the cannon above a fixed world-space hoof.
    for n, (a, k, h, q) in legs.items():
        rear = n.startswith("Hind")
        s = 1 if a.dot(R) > 0 else -1
        phase = s * (-1 if rear else 1)
        lift = max(0, step * phase) ** 2
        lead = n == "Fore.-1"
        lift_leg = beat("Attack", 7 / 78, 28 / 78, 32 / 78, 42 / 78) * lead
        reach = beat("Attack", 17 / 78, 41 / 78, 53 / 78, 71 / 78) * lead
        reset = return_step * lead
        flourish = beat("Victory", 0.147, 0.336, 0.434, 0.577) * (n == "Fore.1")
        advance = beat("Victory", 0.209, 0.496, 0.549, 0.827) * (n == "Fore.1")
        offset = P(
            0.052 * lift_leg + 0.086 * reach + 0.02 * s * lift,
            -0.194 * walk * cos(p) * phase
            + 0.404 * reach
            - 0.166 * lift_leg
            + 0.273 * advance
            - 0.183 * reset,
            0.186 * lift
            + 0.591 * lift_leg
            + 0.177 * reset
            + 0.369 * flourish
            + 0.099 * advance * (1 - advance),
        )
        cannon = Q(
            R,
            (0.163 if not rear else -0.062) * lift
            + 0.686 * lift_leg
            - 0.236 * reach
            + 0.258 * reset
            + 0.371 * flourish
            + (-0.167 if rear else 0.26) * kneel,
        )
        target = q + offset + cannon @ (h - q) - a - shift
        upper = k - a
        lower = h - k
        axis = target.normalized()
        excess = axis * max(0, target.length - upper.length - lower.length + 0.0001)
        target -= excess
        distance = (
            upper.length_squared - lower.length_squared + target.length_squared
        ) / (2 * target.length)
        out = F if rear else -F
        bend = (out - axis * out.dot(axis)).normalized()
        elbow = (
            axis * distance + bend * max(0, upper.length_squared - distance**2) ** 0.5
        )
        top = upper.rotation_difference(elbow)
        shin = lower.rotation_difference(target - elbow)
        key(n, top, excess)
        key(n + ".Lower", top.inverted() @ shin)
        key(n + ".Cannon", shin.inverted() @ cannon)
        key(
            n + ".Foot",
            cannon.inverted()
            @ Q(R, 0.173 * lift + 0.481 * lift_leg + 0.167 * reset + 0.219 * flourish),
        )
    # A fresh seam follows the lead hoof at one segment per frame.
    for i in range(6):
        n = f"Crust.{i}"
        start = (41 + i) / 78
        spread = beat("Attack", start, start + 1 / 78, (54 + i) / 78, (63 + i) / 78)
        source = P(-0.051 + 0.016 * i, 0.892 + 0.243 * i, 0.016)
        key(
            n,
            Q(),
            (source - fissure) * beat("Attack", 0.42, 0.49, 0.891, 0.981) - shift,
        )
        b = rig.pose.bones[n]
        b.scale = V((0.001 + spread / 0.027,) * 3)
        b.keyframe_insert(
            "scale",
            frame=round(
                t
                * dict(
                    zip(("Idle", "Move", "Attack", "Hit", "Victory", "Yield"), counts)
                )[name]
            ),
        )


bake(rig, counts, pose)
