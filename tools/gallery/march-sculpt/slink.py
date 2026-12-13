"""Blackwater Slink. Run on the restored Dunmire blend at 24 fps."""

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
assert len(scan.find_armature().data.bones) == 16
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(1828)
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


F = Q(Z, 0.817) @ (-Y)
R = Q(Z, 0.817) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 660, 1 - y / 660


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Dunmire", folder / "march-concepts/blackwater_slink.webp")
back = paint("Reverse fur", folder / "march-back-paintings/blackwater_slink-rear.webp")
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


root = P(0, -0.17, 0.314)
chest = P(0, 0.088, 0.321)
neck = P(0, 0.349, 0.342)
head = P(0, 0.588, 0.553)
tail = [
    P(*a)
    for a in [
        (0, -0.398, 0.28),
        (-0.022, -0.543, 0.249),
        (-0.028, -0.698, 0.203),
        (0.011, -0.846, 0.162),
        (0.093, -0.981, 0.131),
        (0.219, -1.082, 0.113),
        (0.366, -1.137, 0.112),
        (0.531, -1.136, 0.116),
        (0.697, -1.099, 0.129),
        (0.829, -1.038, 0.14),
    ]
]
axis = (tail[-1] - tail[-2]).normalized()
across = Z.cross(axis).normalized()
heel = tail[-1]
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
joint("Jaw", P(0, 0.706, 0.58), P(0, 0.887, 0.594), "Head")
for j in range(len(tail) - 1):
    joint("Tail." + str(j), tail[j], tail[j + 1], "Tail." + str(j - 1) if j else "Root")
for s in (-1, 1):
    suffix = str(s)
    joint("Fin." + suffix, heel, heel + axis * 0.275 + across * s * 0.203, "Tail.8")
    joint(
        "Ear." + suffix, P(0.117 * s, 0.648, 0.632), P(0.163 * s, 0.615, 0.697), "Head"
    )
    joint(
        "Lid." + suffix, P(0.11 * s, 0.775, 0.679), P(0.136 * s, 0.797, 0.686), "Head"
    )
    joint(
        "Whisker." + suffix,
        P(0.067 * s, 0.852, 0.619),
        P(0.213 * s, 0.893, 0.553),
        "Head",
    )
    for fore in (True, False):
        if fore:
            coords = [
                (0.139, 0.283, 0.359),
                (0.208, 0.177, 0.202),
                (0.199, 0.342, 0.066),
                (0.226, 0.477, 0.006),
            ]
            n = "Fore." + suffix
        else:
            coords = [
                (0.156, -0.321, 0.321),
                (0.256, -0.14, 0.189),
                (0.241, -0.396, 0.091),
                (0.294, -0.229, 0.006),
            ]
            n = "Hind." + suffix
        a, k, h, tip = [P(x * s, d, z) for x, d, z in coords]
        legs[n] = (a, k, h, tip)
        joint(n, a, k, "Chest" if fore else "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, tip, n + ".Lower")
bpy.ops.object.mode_set(mode="OBJECT")


# Wet hair follows the grain in overlapping clumps. Pale hairs are
# concentrated on the throat and at the tip of each lobe of the fin.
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


def wet(p, d, w, r):
    oval(p, X * r, Y * r, Z * r * 1.45, charcoal, w, 7, 4)
    oval(
        p + Z * r * 0.817 + d * r * 0.594,
        X * r * 0.427,
        Y * r * 0.427,
        Z * r * 0.444,
        shine,
        w,
        6,
        4,
    )


dark = [charcoal, seal, umber, gloss, seal, ink]
light = [mink, silt, rust, ivory]
# Continuous belly, saddle and shoulder. The dorsal line arches into
# the neck. Each intermediate row blends the two adjacent controls.
barrel = [
    (-0.562, 0.242, 0.081, 0.097),
    (-0.481, 0.261, 0.148, 0.153),
    (-0.349, 0.299, 0.197, 0.193),
    (-0.169, 0.328, 0.209, 0.207),
    (-0.011, 0.328, 0.203, 0.202),
    (0.151, 0.309, 0.191, 0.176),
    (0.269, 0.313, 0.198, 0.174),
    (0.369, 0.341, 0.179, 0.167),
    (0.46, 0.389, 0.159, 0.154),
    (0.538, 0.469, 0.148, 0.147),
    (0.606, 0.538, 0.14, 0.138),
    (0.713, 0.592, 0.108, 0.095),
]


def trunk(t, a):
    d, z, x, y = profile(barrel, t)
    before, after = profile(barrel, t - 0.0001), profile(barrel, t + 0.0001)
    tangent = P(0, after[0] - before[0], after[1] - before[1]).normalized()
    up = tangent.cross(R)
    c = P(0, d, z)
    out = R * sin(a) + up * cos(a)
    p = c + (R * x * sin(a) + up * y * cos(a)) * (
        1 + 0.017 * sin(9 * a + 12 * t) + 0.009 * cos(23 * a - 16 * t)
    )
    if d < -0.329:
        w = mix("Tail.0", "Root", ease((d + 0.522) / 0.193))
    elif d < 0.227:
        w = mix("Root", "Chest", ease((d + 0.107) / 0.327))
    elif d < 0.479:
        w = mix("Chest", "Throat", ease((d - 0.227) / 0.227))
    else:
        w = mix("Throat", "Head", ease((d - 0.487) / 0.172))
    return p, w, out, tangent


def pelt(t, v):
    a = v * tau
    p, w, out, d = trunk(t, a)
    return (
        p,
        w,
        uv(324 - 131 * t + 11 * cos(a), 208 + 17 * sin(7 * t) + 18 * sin(a)),
    )


grid(78, 49, pelt, back, True)
for i in range(704):
    t = rng.uniform(0.032, 0.966)
    a = rng.uniform(-2.574, 2.574)
    p, w, d, tangent = trunk(t, a)
    length = rng.uniform(0.039, 0.108)
    q = p - tangent * length + d * rng.uniform(-0.003, 0.016) - Z * 0.014
    lock(p - d * 0.004, q, 0.011, d, w, rng.choice(dark))
    if i % 8 == 0:
        wet(p + d * 0.006, d, w, rng.uniform(0.002, 0.005))
for s in (-1, 1):

    def bib(t, v):
        a = s * (pi - (0.226 + 0.975 * t) * v)
        p, w, out, d = trunk(0.629 + 0.369 * t, a)
        return p + out * 0.004, w, uv(455 + 45 * t + 11 * v, 196 - 68 * t)

    grid(24, 18, bib, front, s < 0)
    for i in range(91):
        p, w, _ = bib(rng.random(), rng.random())
        out = R * s * 0.359 + F * 0.393 - Z * 0.432
        q = p + P(s * 0.019, -0.023, -rng.uniform(0.034, 0.093))
        lock(
            p,
            q,
            rng.uniform(0.004, 0.015),
            out,
            w,
            rng.choice(light if i % 3 else dark),
        )


# Rounded haunch, tightly folded hocks, broad webbed paws and claws.
def limb(a, b, r, w, texture):
    d = (b - a).normalized()
    x = d.cross(R).normalized()
    y = d.cross(x)

    def sample(t, v):
        out = x * cos(tau * v) + y * sin(tau * v)
        pt = a.lerp(b, t) + out * r * (0.968 + 0.208 * sin(pi * t) - 0.378 * t)
        return pt, w, texture(t, v)

    grid(14, 14, sample, back)
    for j in range(60):
        t, v = rng.random() * 0.744, rng.random()
        p = sample(t, v)[0]
        out = (p - a.lerp(b, t)).normalized()
        lock(p, p + d * r * 0.49 + out * 0.008, 0.012, out, w, rng.choice(dark))


for n, (a, k, h, toe) in legs.items():
    fore = n.startswith("Fore")
    s = 1 if a.dot(R) > 0 else -1
    r = 0.084 if fore else 0.128
    for i, (p, q, part) in enumerate(((a, k, n), (k, h, n + ".Lower"))):
        w = group(part)
        radius = r if i == 0 else r * 0.566
        oval(
            p,
            R * radius,
            F * radius * (1.23 if i == 0 else 1.01),
            Z * radius * (1.126 if i == 0 else 0.981),
            front,
            w,
            18,
            11,
            uv(376, 241) if fore else uv(216, 248),
        )
        limb(p, q, radius, w, patch(277, 241, 23, 87))
    w = group(n + ".Foot")
    oval(h, R * 0.057, F * 0.071, Z * 0.048, back, w, 14, 9, uv(259, 361))
    for i in range(5):
        f = i - 2
        tip = toe + P(f * 0.039, -0.013 * f * f, 0)
        center = h.lerp(tip, 0.511) + P(0.006 * f, 0.009, 0.011)
        line = [h + R * f * 0.017, center, h.lerp(tip, 0.748) + Z * 0.017, tip]
        tube(
            lambda t: path(line, 0.84 * t),
            lambda t: 0.022 * (1 - 0.556 * t),
            w,
            front,
            12,
            7,
            patch(409, 313, 9, 17),
        )
        oval(center, R * 0.021, F * 0.027, Z * 0.018, umber, w, 9, 6)
        tube(
            lambda t: path(line, 0.689 + 0.311 * t),
            lambda t: 0.009 * (1 - 0.843 * t),
            w,
            mink,
            7,
            6,
        )
        oval(tip, X * 0.005, Y * 0.005, Z * 0.006, rust, w, 7, 5)
        if i == 4:
            continue

        def web(t, v):
            p = h.lerp(tip, 0.767 * t) + R * 0.039 * v * t + Z * 0.009 * sin(t * pi)
            return p, w, (t, v)

        grid(5, 4, web, umber, s < 0)

# The tail is a continuous taper. At the caudal fork the outer edges
# carry their own controls and the pale web narrows to a concave V.
widths = [0.166, 0.146, 0.128, 0.111, 0.093, 0.081, 0.071, 0.064, 0.054, 0.046]


def tail_skin(t, a):
    g = 9 * t
    c = path(tail, t)
    d = (path(tail, t + 0.0001) - path(tail, t - 0.0001)).normalized()
    x = Z.cross(d).normalized()
    up = d.cross(x)
    r = path(widths, t)
    out = x * cos(a) + up * 0.741 * sin(a)
    p = c + out * r
    j = min(int(g), 7)
    w = mix("Tail." + str(j), "Tail." + str(j + 1), ease((g - j - 0.551) * 1.32))
    return p, w, out, d


def coat(t, v):
    p, w, _, _ = tail_skin(t, tau * v)
    return p, w, uv(447 + 83 * t + 21 * sin(tau * v), 357 + 112 * t + 28 * cos(tau * v))


grid(77, 31, coat, back)
for i in range(339):
    t, v = rng.random(), rng.random() * tau
    p, w, d, tangent = tail_skin(t, v)
    q = (
        p
        + tangent * rng.uniform(0.047, 0.093)
        + d * 0.009
        - Z * rng.uniform(0.002, 0.027)
    )
    lock(p, q, 0.009, d, w, rng.choice(dark))
    if i % 12 == 0:
        wet(p + d * 0.006, d, w, rng.uniform(0.002, 0.004))
for s in (-1, 1):
    n = "Fin." + str(s)

    def fluke(t, v):
        # The inner edge ends much sooner than the leading edge.
        l = 0.104 + 0.235 * v**1.38
        r = 0.026 + 0.184 * t**1.174
        offset = 0.032 * sin(pi * t) * sin(pi * v)
        p = heel + axis * (t * l - 0.036) + across * s * (r * v + offset)
        p += Z * (
            0.021 * (1 - v) * sin(pi * t)
            + 0.007 * sin(v * 27 + t * 4)
            - 0.097 * t * t * (0.651 + 0.349 * v)
        )
        return (
            p,
            mix("Tail.8", n, ease(t * 2.763)),
            uv(204 + 68 * t + 19 * v, 464 + 76 * t - 17 * v),
        )

    grid(22, 19, fluke, front, s > 0)
    for i in range(15):
        v = i / 14
        tube(
            lambda t: fluke(t, v)[0],
            lambda t: (0.009 if i in (0, 14) else 0.004) * (1 - 0.831 * t),
            lambda t: fluke(t, v)[1],
            rng.choice([silt, mink, rust, ivory]),
            17,
            5,
        )
    for k in range(21):
        t, v = rng.random() * 0.521, rng.random()
        p, w, _ = fluke(t, v)
        lock(p, p + axis * 0.074 + across * s * 0.032, 0.01, Z, w, rng.choice(light))

# Short otter skull with full cheeks, a pale chin, inset eyes beneath
# wet brows, and small cupped ears with curled rims.
skull = group("Head")
chin = group("Jaw")
oval(
    P(0, 0.682, 0.598),
    R * 0.141,
    F * 0.176,
    Z * 0.125,
    front,
    skull,
    33,
    19,
    uv(504, 94),
)
oval(
    P(0, 0.751, 0.614),
    R * 0.121,
    F * 0.136,
    Z * 0.087,
    front,
    skull,
    25,
    16,
    uv(531, 88),
)
oval(
    P(0, 0.798, 0.569),
    R * 0.092,
    F * 0.115,
    Z * 0.042,
    front,
    chin,
    23,
    13,
    uv(524, 132),
)
oval(P(0, 0.815, 0.592), R * 0.084, F * 0.094, Z * 0.019, ink, skull, 21, 11)
for s in (-1, 1):
    n = "Ear." + str(s)
    w = group(n)
    p = P(0.13 * s, 0.637, 0.647)
    out = (R * s + F * 0.523).normalized()
    side = (F - R * s * 0.523).normalized()
    oval(p, side * 0.041, out * 0.018, Z * 0.044, umber, w, 17, 11)
    oval(p + out * 0.015, side * 0.031, out * 0.012, Z * 0.031, chestnut, w, 14, 9)
    oval(
        p + out * 0.024 - Z * 0.007, side * 0.022, out * 0.004, Z * 0.022, ink, w, 13, 8
    )
    tube(
        lambda t: p
        + side * 0.035 * cos(t * tau)
        + Z * 0.041 * sin(t * tau)
        + out * 0.02,
        0.006,
        w,
        rust,
        21,
        6,
    )
    for j in range(9):
        a = tau * j / 9
        q = p + side * 0.037 * cos(a) + Z * 0.041 * sin(a) + out * 0.02
        lock(q, q - F * 0.036 + Z * 0.009, 0.004, out, w, rng.choice(dark))
    p = P(0.094 * s, 0.777, 0.649)
    out = (R * s + F * 0.901).normalized()
    across = (F - R * s * 0.901).normalized()
    oval(p, across * 0.043, out * 0.021, Z * 0.029, charcoal, skull, 21, 13)
    p += out * 0.013
    oval(p, across * 0.027, out * 0.021, Z * 0.021, honey, skull, 19, 13)
    oval(p + out * 0.012, across * 0.018, out * 0.015, Z * 0.019, jet, skull, 17, 11)
    oval(
        p + out * 0.025 + Z * 0.006 - F * 0.004,
        X * 0.0037,
        Y * 0.0037,
        Z * 0.0037,
        shine,
        skull,
        9,
        7,
    )
    oval(
        p + out * 0.022 + Z * 0.009 + F * 0.006,
        X * 0.0019,
        Y * 0.0019,
        Z * 0.0019,
        ivory,
        skull,
        7,
        5,
    )

    def brow(t):
        return (
            p
            + across * 0.115 * (t - 0.5)
            + Z * (0.008 + 0.023 * sin(t * pi))
            + out * 0.006
        )

    tube(
        brow,
        lambda t: 0.006 + 0.009 * sin(pi * t),
        skull,
        front,
        17,
        8,
        patch(526, 70, 4, 8),
    )
    tube(
        lambda t: p
        + across * (t - 0.5) * 0.068
        + out * 0.009
        - Z * 0.021 * sin(t * pi),
        0.004,
        skull,
        rust,
        14,
        6,
    )
    oval(
        p + out * 0.016 + Z * 0.021,
        across * 0.027,
        out * 0.012,
        Z * 0.01,
        charcoal,
        group("Lid." + str(s)),
        17,
        8,
    )
    for j in range(7):
        q = brow(0.253 + j * 0.084)
        tube(
            lambda t: q + P(s * 0.009 * t, -0.038 * t, 0.027 * t * t),
            lambda t: 0.0019 * (1 - 0.982 * t),
            skull,
            mink,
            7,
            4,
        )
    for j in range(98):
        a = rng.uniform(0.166, 1.621)
        b = rng.uniform(0.111, 2.279)
        d = P(s * sin(b) * sin(a), cos(b) * sin(a), cos(a))
        point = P(
            0.14 * s * sin(b) * sin(a),
            0.681 + 0.175 * cos(b) * sin(a),
            0.599 + 0.123 * cos(a),
        )
        lock(
            point,
            point + P(s * 0.012, -0.053, 0.013 * cos(a) - 0.009),
            0.006,
            d,
            skull,
            rng.choice(dark),
        )
    oval(
        P(0.046 * s, 0.852, 0.624),
        R * 0.054,
        F * 0.079,
        Z * 0.048,
        front,
        skull,
        23,
        14,
        uv(551, 105),
    )
    oval(
        P(0.069 * s, 0.796, 0.593),
        R * 0.046,
        F * 0.086,
        Z * 0.037,
        front,
        skull,
        21,
        13,
        uv(515, 114),
    )
    for j in range(51):
        d = rng.uniform(0.669, 0.827)
        point = P(s * (0.123 - (d - 0.66) * 0.083), d, rng.uniform(0.555, 0.613))
        lock(
            point,
            point + P(s * 0.007, -0.064, -0.036),
            0.007,
            out,
            skull,
            rng.choice(light),
        )
    tube(
        lambda t: P(
            s * (0.004 + 0.092 * t), 0.921 - 0.117 * t * t, 0.614 - 0.015 * sin(t * pi)
        ),
        0.0031,
        skull,
        ink,
        17,
        6,
    )
    for i in range(3):
        for j in range(5):
            u = 0.381 + 0.163 * j
            loc = P(
                s * (0.051 + 0.048 * sin(u)), 0.854 + 0.069 * cos(u), 0.612 + i * 0.009
            )
            oval(loc, X * 0.0034, Y * 0.0034, Z * 0.0034, umber, skull, 7, 4)
            delta = P(
                s * rng.uniform(0.105, 0.183),
                0.028 - 0.034 * j,
                -0.134 + 0.027 * i - 0.012 * j,
            )

            def whisk(t):
                return loc + delta * t + Z * (0.059 + 0.01 * i) * sin(t * pi)

            tube(
                whisk,
                lambda t: 0.00156 * (1 - 0.863 * t),
                lambda t: mix("Head", "Whisker." + str(s), ease(t * 2.18)),
                ivory if j % 2 else mink,
                13,
                4,
            )
            if i == 0 and j % 2 == 0:
                wet(whisk(0.836), out, group("Whisker." + str(s)), 0.0034)
# Broad philtrum, dark wet rhinarium and two recessed nostrils.
oval(P(0, 0.916, 0.663), R * 0.052, F * 0.031, Z * 0.027, ink, skull, 21, 14)
tube(lambda t: P(0, 0.934 - 0.014 * t, 0.662 - 0.047 * t), 0.004, skull, umber, 11, 7)
for s in (-1, 1):
    p = P(0.028 * s, 0.934, 0.667)
    oval(p, R * 0.022, F * 0.013, Z * 0.015, chestnut, skull, 14, 9)
    oval(p + F * 0.008, R * 0.015, F * 0.007, Z * 0.01, jet, skull, 14, 9)
    tube(
        lambda t: p + F * 0.014 + R * 0.019 * cos(t * pi) + Z * 0.013 * sin(t * pi),
        0.003,
        skull,
        umber,
        11,
        5,
    )
    oval(P(0.014 * s, 0.932, 0.684), R * 0.009, F * 0.006, Z * 0.002, mink, skull, 9, 5)
# Wet undercoat follows the throat and shoulder weights. Keep the
# darker roots visible through the sparser long guard hairs.
for i in range(1360):
    t = rng.uniform(0.568, 0.964) if i < 890 else rng.uniform(0.124, 0.605)
    a = rng.uniform(-pi, pi) if i < 890 else rng.uniform(-1.976, 1.976)
    p, w, out, grain = trunk(t, a)
    fullness = ease((t - 0.45) / 0.35)
    lightness = ease((abs(a) - 1.74) / 1.18) * fullness
    lean = R * cos(a) * 0.009 * sin(t * 32 + 3 * a)
    r = rng.uniform(0.004, 0.012)
    q = (
        p
        - grain * rng.uniform(0.032, 0.112)
        + out * (0.011 + 0.022 * fullness)
        + lean
        - Z * (0.012 + 0.019 * fullness)
    )
    shade = (
        rng.choice((silt, mink, rust, mink))
        if rng.random() < lightness
        else rng.choice(dark)
    )
    lock(p - out * 0.003, q, r, out, w, shade)
    if i % 5 == 0:
        lock(
            p,
            q - grain * 0.033 + out * 0.006,
            0.0023,
            out,
            w,
            mink if lightness > 0.4 else gloss,
        )
    if i % 51 == 0:
        wet(q, out, w, rng.uniform(0.002, 0.004))
mesh = bpy.data.meshes.new("Oil and quill")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Blackwater Slink · Dunmire", mesh)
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
actor.modifiers.new("Reversing wake", "ARMATURE").object = rig


def circle(f):
    # Reverse the short feint and carry the fin all the way through.
    wind = ease((f - 2) / 11) - ease((f - 14) / 14)
    turn = tau * ease((f - 15) / 36.9) - 0.287 * wind
    travel = ease((f - 25) / 13) - ease((f - 39) / 22)
    return turn, P(-0.052 * wind, 0.205 * travel - 0.037 * wind, 0)


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    run = float(name == "Move")
    frame = t * 66
    breathe = idle * sin(2 * p)
    stride = run * sin(p)
    bounce = run * cos(2 * p)
    listen = beat("Idle", 0.135, 0.323, 0.451, 0.761)
    sniff = beat("Idle", 0.56, 0.642, 0.686, 0.871)
    dip = beat("Attack", 0.017, 0.215, 0.263, 0.469)
    wheel = beat("Attack", 0.221, 0.409, 0.676, 0.887)
    lash = beat("Attack", 0.397, 38 / 66, 0.58, 0.791)
    skid = beat("Attack", 0.691, 0.836, 0.872, 1)
    jolt = beat("Hit", 0, 0.209, 0.228, 0.769)
    recoil = beat("Hit", 0.253, 0.541, 0.61, 1)
    rise = beat("Victory", 0.043, 0.432, 0.729, 0.99)
    call = beat("Victory", 0.302, 0.488, 0.59, 0.847)
    watch = beat("Victory", 0.761, 1)
    fold = beat("Yield", 0.124, 0.676)
    tuck = beat("Yield", 0.441, 0.934)
    yaw, slide = circle(frame) if name == "Attack" else (0, V())
    pivot = Q(Z, yaw - 0.072 * stride + 0.121 * jolt)
    shift = slide + P(
        0.017 * stride - 0.028 * fold,
        -0.096 * jolt + 0.031 * recoil - 0.047 * rise,
        0.008 * breathe
        - 0.018 * bounce
        - 0.035 * dip
        - 0.021 * wheel
        - 0.038 * skid
        - 0.036 * fold
        - 0.034 * recoil
        + 0.043 * rise,
    )
    key("Root", pivot, shift)
    ribs = Q(
        Z, 0.136 * stride + 0.154 * dip - 0.157 * lash - 0.149 * jolt + 0.196 * tuck
    ) @ Q(
        R,
        -0.022 * breathe
        + 0.075 * bounce
        + 0.109 * dip
        + 0.124 * skid
        - 0.158 * jolt
        - 0.827 * rise
        + 0.191 * fold,
    )
    key("Chest", ribs)
    key(
        "Throat",
        Q(
            Z,
            0.145 * listen
            - 0.11 * stride
            + 0.275 * wheel
            - 0.227 * dip
            - 0.23 * jolt
            + 0.185 * tuck,
        )
        @ Q(
            R,
            0.22 * sniff
            + 0.15 * dip
            + 0.184 * wheel
            - 0.11 * watch
            + 0.312 * fold
            + 0.269 * rise,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.21 * listen
            - 0.199 * sniff
            + 0.26 * wheel
            - 0.321 * skid
            - 0.158 * jolt
            - 0.25 * watch
            + 0.352 * tuck,
        )
        @ Q(
            R,
            -0.058 * breathe
            + 0.196 * sniff
            - 0.079 * bounce
            + 0.171 * dip
            + 0.286 * jolt
            + 0.239 * rise
            - 0.163 * call
            + 0.188 * tuck,
        )
        @ Q(F, 0.161 * listen - 0.27 * jolt + 0.226 * watch - 0.31 * tuck),
    )
    key(
        "Jaw",
        Q(R, 0.021 * sniff + 0.119 * wheel + 0.183 * jolt + 0.243 * call + 0.023 * run),
    )
    blink = (
        beat("Idle", 0.495, 0.52, 0.53, 0.57)
        + beat("Hit", 0, 0.128, 0.245, 0.492)
        + beat("Yield", 0.47, 0.8)
    )
    for s in (-1, 1):
        suffix = str(s)
        key("Lid." + suffix, Q(), P(0.006 * s, 0.005, -0.022) * blink)
        key(
            "Ear." + suffix,
            Q(
                F,
                s
                * (
                    0.25 * listen
                    + 0.137 * idle * sin(p * 4 + s)
                    - 0.61 * wheel
                    - 0.54 * jolt
                    - 0.516 * fold
                ),
            )
            @ Q(R, 0.239 * stride - 0.295 * rise),
        )
        key(
            "Whisker." + suffix,
            Q(
                Z,
                s
                * (
                    0.076 * sniff
                    - 0.191 * wheel
                    - 0.147 * jolt
                    + 0.085 * call
                    + 0.08 * bounce
                ),
            )
            @ Q(F, s * (0.065 * breathe + 0.074 * stride + 0.087 * fold)),
        )
        key(
            "Fin." + suffix,
            Q(
                Z.cross(axis).normalized(),
                0.141 * dip
                - 0.197 * lash
                + 0.039 * breathe
                + 0.084 * stride
                - 0.096 * jolt
                - 0.103 * rise,
            ),
        )
    for i in range(9):
        wave = 0.023 * idle * sin(p - 0.33 * i) + 0.057 * run * sin(p - 0.49 * i)
        sway = (
            wave
            + 0.043 * dip
            - 0.037 * wheel
            + 0.052 * skid
            + 0.049 * jolt
            - 0.033 * recoil
            + 0.028 * rise
            - 0.042 * fold
        )
        lift = (
            0.236 * lash + 0.113 * rise + 0.061 * run * (1 + sin(p - 0.31 * i))
            if i == 5
            else 0
        )
        key("Tail." + str(i), Q(Z, sway) @ Q(F, lift), -Z * shift.z if i == 0 else V())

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
            phase = (frame + (0 if pair > 0 else 3)) % 6
            start = frame - phase
            turn0, step0 = circle(start + 1.5)
            turn1, step1 = circle(start + 7.5)
            alpha = ease((phase - 3) / 3)
            heading = Q(Z, turn0 + (turn1 - turn0) * alpha)
            lift = 0.077 * sin(pi * alpha) * beat("Attack", 0, 0.179, 0.821, 1)
            goal = root + step0.lerp(step1, alpha) + heading @ (h - root) + Z * lift
        elif name == "Move":
            swing = pair * sin(p)
            lift = max(0, swing) ** 2
            goal += P(s * 0.021 * lift, -0.143 * pair * cos(p), 0.096 * lift)
            heading = Q(R, -0.286 * lift)
        elif fore:
            goal += P(
                -s * 0.119 * rise + s * 0.046 * fold,
                0.104 * rise + 0.066 * fold,
                0.436 * rise + 0.057 * s * call,
            )
            heading = Q(R, 0.403 * rise) @ Q(Z, -s * 0.381 * rise)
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

        plant(legs, solve, n, base.inverted() @ (goal - origin) + center - h)


bake(rig, (88, 30, 66, 19, 64, 52), pose)
