"""Cloister Burrower. Bristled mask and hinged cloister tesserae."""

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
assert len(scan.data.vertices) == 49289
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(4219)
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
    return x / 720, 1 - y / 720


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Abbey fur", folder / "march-concepts/cloister_burrower.webp")
back = paint("Reverse fur", folder / "march-back-paintings/cloister_burrower-rear.webp")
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

    grid(3, 2, sample, m)


root = P(0, 0, 0.52)
head = P(0, 0.56, 0.598)
nose = P(0, 1.166, 0.261)
tail = P(0, -0.69, 0.546)
legs = {}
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


joint("Head", head, nose, "Root")
joint("Tail", tail, P(0, -1.046, 0.165), "Root")
joint("Jaw", P(0, 0.81, 0.355), nose - Z * 0.054, "Head")
joint("Tile", P(0, -0.028, 1.01), P(0, 0.23, 0.95), "Root")
for s in sides:
    joint(f"Ear.{s}", P(s * 0.159, 0.749, 0.586), P(s * 0.184, 0.77, 0.697), "Head")
    for fore in (True, False):
        n = ("Fore." if fore else "Hind.") + str(s)
        line = (
            [
                (0.219, 0.38, 0.525),
                (0.304, 0.247, 0.29),
                (0.319, 0.57, 0.091),
                (0.33, 0.833, 0.002),
            ]
            if fore
            else [
                (0.218, -0.458, 0.524),
                (0.293, -0.234, 0.315),
                (0.314, -0.579, 0.091),
                (0.334, -0.322, 0.002),
            ]
        )
        a, k, h, q = legs[n] = [P(s * x, d, z) for x, d, z in line]
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, q, n + ".Lower")
for i in range(12):
    p = P(0.037 * (i - 6), 0.09, 0.54)
    joint(f"Grout.{i}", p, p + Z * 0.1, "Root")
bpy.ops.object.mode_set(mode="OBJECT")

rw = group("Root")
hw = group("Head")
dark = [ink, seal, umber, charcoal, gloss]
grizzle = dark + [umber, chestnut, mink, seal]
cream = [mink, silt, ivory, silt]


def tuft(p, normal, flow, w, colors, scale=1):
    length = r(0.051, 0.108) * scale
    drift = (
        flow.normalized() * length
        + P(r(-0.018, 0.018), r(-0.009, 0.009), r(-0.012, 0.012)) * scale
    )
    lock(
        p - normal * 0.003,
        p + normal * r(0.008, 0.026) * scale + drift,
        r(0.0024, 0.0072) * scale,
        normal,
        w,
        rng.choice(colors),
    )


# A single neck skin. Blend out of the mobile skull before the shoulder blades.
sections = [
    (-0.837, 0.56, 0.006, 0.009),
    (-0.78, 0.556, 0.205, 0.236),
    (-0.657, 0.566, 0.299, 0.323),
    (-0.465, 0.581, 0.36, 0.395),
    (-0.19, 0.6, 0.375, 0.426),
    (0.095, 0.603, 0.37, 0.414),
    (0.32, 0.587, 0.345, 0.381),
    (0.515, 0.548, 0.287, 0.317),
    (0.673, 0.511, 0.233, 0.245),
    (0.81, 0.467, 0.188, 0.184),
    (0.946, 0.391, 0.128, 0.124),
    (1.064, 0.311, 0.084, 0.079),
    (1.163, 0.271, 0.051, 0.041),
    (1.187, 0.262, 0.005, 0.004),
]


def pelt(u, v):
    d, z, x, h = profile(sections, u)
    a = tau * v
    n = X * cos(a) + Z * sin(a)
    w = mix("Root", "Head", ease((d - 0.397) / 0.307))
    base = P(x * cos(a), d, z + h * sin(a))
    return base, n, w


def colors(d, a):
    # Cream median and cheek bands taper down to the black leather nose.
    j = abs((a - pi / 2 + pi) % tau - pi)
    mask = ease((d - 0.42) / 0.33)
    if (
        j < (0.225 + 0.17 * ease((d - 0.86) / 0.267)) * mask
        or abs(j - 1.51) < 0.247 * mask
    ):
        return cream
    if d > 0.558 and j < 2.22:
        return dark
    return grizzle


def hide(u, v):
    p, n, w = pelt(u, v)
    d = -p.y
    if d > 0.498:
        a = tau * v
        bright = colors(d, a) == cream
        return (
            p,
            w,
            uv(
                (197 if bright else 226) - 116 * (d - 0.5),
                (294 if bright else 317) + 237 * (d - 0.498) + 7 * cos(16 * a),
            ),
        )
    return p, w, uv(324 + 157 * n.x, 220 - 88 * n.z + 130 * (d + 0.8) / 1.3)


grid(104, 128, hide, front)
for i in range(7570):
    u = r(0.018, 0.97)
    v = r(0, 1)
    p, n, w = pelt(u, v)
    d = -p.y
    if n.z < -0.59 and d < 0.585:
        continue
    if 0.84 < d < 1.012 and abs(n.z - 0.32) < 0.22:
        continue
    tuft(
        p,
        n,
        P(0.16 * n.x, -1, 0.36 if d > 0.56 else -0.48 + 0.61 * n.z),
        w,
        colors(d, tau * v + r(-0.058, 0.058)),
        0.38 if d > 0.838 else (0.69 if d > 0.579 else 1.05),
    )

# Thin guard hairs run back along the grain of the mask.
for i in range(1870):
    u = r(0.4, 0.904)
    v = r(0, 0.57)
    p, n, w = pelt(u, v)
    d = -p.y
    if 0.837 < d < 0.987 and abs(n.z - 0.32) < 0.248:
        continue
    q = pelt(u - r(0.013, 0.039), v + r(-0.011, 0.011))[0]
    lock(
        p - n * 0.002,
        q + n * r(0.006, 0.019),
        r(0.001, 0.0038),
        n,
        w,
        rng.choice(colors(d, tau * v + r(-0.072, 0.072))),
    )
# Wet snout, lower lip, dark mask, pinnae cupped around a hollow.
oval(nose, X * 0.059, F * 0.042, Z * 0.038, charcoal, hw, 26, 16)
oval(
    P(0, 0.982, 0.293),
    X * 0.084,
    P(0, 0.18, -0.088),
    P(0, 0.012, 0.026),
    seal,
    group("Jaw"),
)
for s in sides:
    oval(nose + P(0.03 * s, 0.032, 0.002), X * 0.014, F * 0.01, Z * 0.009, ink, hw)
    tube(
        lambda u: nose + P(s * (0.012 + 0.035 * u), 0.035, 0.008 + 0.009 * sin(pi * u)),
        0.0025,
        hw,
        mink,
    )
    e = P(s * 0.126, 0.92, 0.441)
    normal = P(s * 0.774, 0.548, 0.307).normalized()
    horiz = P(s * 0.562, -0.81, 0.04).normalized()
    up = normal.cross(horiz) * s
    oval(e, normal * 0.029, horiz * 0.036, up * 0.027, ink, hw, 22, 12)
    oval(e + normal * 0.022, horiz * 0.018, normal * 0.009, up * 0.018, honey, hw, 18)
    oval(e + normal * 0.029, horiz * 0.011, normal * 0.006, up * 0.013, jet, hw, 18)
    oval(
        e + normal * 0.035 + up * 0.007 - horiz * 0.004,
        X * 0.0035,
        F * 0.0035,
        Z * 0.0035,
        shine,
        hw,
        8,
        5,
    )
    for sign in sides:
        tube(
            lambda u: e
            + horiz * 0.043 * cos(pi * u)
            + up * (sign * 0.023 * sin(pi * u) + 0.009 * cos(pi * u))
            + normal * 0.015,
            lambda u: 0.003 + 0.006 * sin(pi * u),
            hw,
            umber if sign < 0 else seal,
        )
    for i in range(13):
        b = P(s * r(0.062, 0.079), r(1.021, 1.1), r(0.274, 0.318))
        tube(
            lambda u: b
            + P(
                s * u * (0.107 + 0.007 * i),
                u * (0.047 - 0.009 * i),
                (0.062 - 0.007 * i) * u - 0.044 * u * u,
            ),
            lambda u: 0.00135 * (1 - 0.88 * u),
            hw,
            rng.choice([umber, mink, silt]),
            8,
            4,
        )
    ew = group(f"Ear.{s}")
    base = P(0.179 * s, 0.737, 0.606)

    def ear(u, v):
        a = tau * v
        return (
            base
            + P(
                s * (0.063 * u * cos(a) + 0.016 * u * sin(a)),
                0.052 * u**2 - 0.04 * u * cos(a),
                0.082 * u * sin(a),
            ),
            ew,
            (u, v),
        )

    grid(11, 26, ear, seal, s < 0)
    oval(base - F * 0.002, X * 0.052, F * 0.03, Z * 0.074, umber, ew)
    tube(lambda u: ear(1, u)[0], 0.012, ew, mink, 24)
    for i in range(96):
        u = r(0, 1)
        tuft(
            ear(0.96, u)[0],
            F,
            -F + X * s * 0.5 + Z * sin(tau * u),
            ew,
            cream if u < 0.49 else dark,
            0.351,
        )

# Brush with a lighter tip and rear painting following its length.
tw = group("Tail")


def brush(u, v):
    a = tau * v
    radius = 0.142 * (0.655 + 0.448 * sin(pi * u)) * (1 - 0.98 * u**3)
    return (
        tail
        + P(
            radius * cos(a),
            -0.372 * u - 0.074 * sin(u * pi) - radius * 0.78 * sin(a),
            -0.38 * u + radius * 0.63 * sin(a),
        ),
        tw,
        uv(377 + 56 * cos(a), 350 + 246 * u),
    )


grid(28, 28, brush, back)
for i in range(465):
    u = r(0, 0.981)
    v = r(0, 1)
    tuft(
        brush(u, v)[0],
        P(cos(tau * v), -0.78 * sin(tau * v), 0.63 * sin(tau * v)),
        P(0, -0.32, -1),
        tw,
        grizzle if u < 0.717 else cream,
        0.74,
    )

# Five splayed digits. Move the wrist and all claws together through contact.
for n, (a, k, h, q) in legs.items():
    s = int(n.split(".")[-1])
    fore = n.startswith("Fore")
    foot = group(n + ".Foot")
    lo = group(n + ".Lower")
    top = group(n)
    oval(
        a.lerp(k, 0.48),
        X * 0.151,
        F * 0.178,
        Z * 0.218,
        front,
        top,
        24,
        16,
        (0.517, 0.492),
    )
    oval(k, X * 0.123, F * 0.124, Z * 0.124, front, lo, 18, 10, (0.475, 0.495))
    tube(
        lambda u: k.lerp(h, u),
        lambda u: 0.134 - 0.059 * u,
        lo,
        front,
        20,
        20,
        patch(334, 373, 43, 54),
    )
    oval(
        h + F * 0.052,
        X * 0.116,
        F * 0.14,
        Z * 0.076,
        front,
        foot,
        22,
        12,
        (0.405, 0.331),
    )
    for i in range(550):
        u = r(0, 1)
        v = r(0, tau)
        normal = P(cos(v), sin(v), 0)
        p = a.lerp(k, u) + normal * (0.155 + 0.022 * sin(u * pi))
        tuft(p, normal, P(s * 0.123, -0.4, -1), top, grizzle, 0.728)
    for i in range(177):
        u = r(0, 0.671)
        v = r(0, tau)
        normal = X * cos(v) + (h - k).normalized().cross(X) * sin(v)
        p = k.lerp(h, u) + normal * (0.13 - 0.06 * u)
        tuft(p, normal, (h - k).normalized(), lo, dark, 0.617)
    for j in range(-2, 3):
        b = h + P(j * 0.043, 0.126 - 0.013 * j * j, -0.032)
        oval(b, X * 0.029, F * 0.066 + X * j * 0.008, Z * 0.036, charcoal, foot)
        for l in range(3):
            tube(
                lambda u: b
                + P(
                    0.026 * cos(pi * u) + j * 0.002 * l,
                    0.008 + 0.013 * l,
                    0.035 * sin(pi * u),
                ),
                0.0027,
                foot,
                umber,
                8,
                4,
            )
        length = 0.124 if fore else 0.09

        def talon(u):
            return b + P(
                j * 0.013 * u,
                0.038 + length * u,
                0.006 + 0.029 * sin(pi * u) - 0.0646 * u**1.71,
            )

        tube(talon, lambda u: 0.018 * (1 - u**1.63) + 0.00054, foot, mink, 13, 10)
        tube(
            lambda u: talon(u) + Z * 0.012 * (1 - u),
            lambda u: 0.005 * (1 - 0.96 * u),
            foot,
            silt,
            10,
            5,
        )

    # Combed upper arm over the raised shoulder.
    for i in range(265):
        u = r(-0.58, 1.44)
        v = r(-1.49, 1.49)
        normal = P(s * cos(u) * cos(v), cos(u) * sin(v), sin(u))
        p = a.lerp(k, 0.48) + P(0.15 * normal.x, -0.178 * normal.y, 0.218 * normal.z)
        tuft(p, normal, P(0.26 * s, -0.53, -1), top, grizzle, 0.724)
    for i in range(78):
        v = r(0, tau)
        p = h + P(0.109 * cos(v), 0.052 + 0.125 * sin(v), 0.033)
        tuft(p, P(cos(v), sin(v), 0.37), F - Z * 0.235, foot, dark, 0.367)
# Broken clay with a green glaze, uneven gilded rims, exposed chips and fissures.
glaze = paint(
    "Oxidised green glaze", folder / "march-back-paintings/cloister_burrower-rear.webp"
)
brass = material("Worn brass", (0.201, 0.104, 0.038))
jade = material("Celadon", (0.028, 0.083, 0.059))
clay = material("Earthenware", (0.15, 0.083, 0.045))


def plate(center, across, along, normal, w, scale, chip):
    edge = [
        (-1, -0.88),
        (-0.66, -1),
        (-0.3, -0.91),
        (0.02, -0.727),
        (0.295, -1.04),
        (0.882, -0.96),
        (1, -0.61),
        (0.92, 0.015),
        (1.01, 0.73),
        (0.77, 0.99),
        (-0.225, 1.02),
        (-0.94, 0.86),
        (-1, 0.275),
        (-0.84, 0.08),
    ]
    if chip:
        edge[4] = (0.274, -0.585)

    def face(x, y, h=0):
        return center + scale * (
            across * 0.103 * x
            + along * 0.128 * y
            + normal * (h - 0.032 * x * x + 0.005 * sin(4 * y + x))
        )

    def tile(u, v):
        c = int(v * len(edge))
        j = v * len(edge) - c
        l, m = edge[c % len(edge)], edge[(c + 1) % len(edge)]
        x, y = [u * (a + (b - a) * j) for a, b in zip(l, m)]
        return face(x, y), w, ((257 + 24 * x) / 500, 1 - (202 + 16 * y) / 500)

    grid(7, len(edge) * 3, tile, glaze, across.cross(along).dot(normal) < 0)
    grid(
        2,
        len(edge) * 3,
        lambda u, v: (tile(u, v)[0] - normal * 0.022 * scale, w, (u, v)),
        clay,
    )
    grid(
        2,
        len(edge) * 3,
        lambda u, v: (tile(1, v)[0] - normal * 0.022 * u * scale, w, (u, v)),
        clay,
    )
    tube(lambda u: tile(0.937, u)[0] + normal * 0.001, 0.0037 * scale, w, brass, 56, 5)
    if chip:
        tube(
            lambda u: face(
                0.274 - 0.389 * u + 0.047 * sin(19 * u), -0.582 + 1.24 * u, 0.0018
            ),
            0.0027,
            w,
            ink,
            28,
            4,
        )
    for sign in sides:
        oval(
            face(sign * 0.78, 0.732, 0.002),
            X * 0.006,
            F * 0.006,
            Z * 0.006,
            brass,
            w,
            7,
            5,
        )
    for i in range(34):
        p = face(r(-0.74, 0.74), r(-0.62, 0.61), 0.002)
        oval(
            p,
            across * r(0.002, 0.018),
            along * r(0.004, 0.02),
            normal * 0.002,
            rng.choice([jade, jade, brass]),
            w,
            6,
            4,
        )


for s in sides:
    for i in range(6):
        u = 0.505 - i * 0.068
        v = 0.119 + r(-0.021, 0.018)
        if s < 0:
            v = 0.5 - v
        p, n, _ = pelt(u, v)
        along = (pelt(u + 0.02, v)[0] - pelt(u - 0.02, v)[0]).normalized()
        across = n.cross(along).normalized()
        plate(p + n * (0.035 + 0.004 * i), across, along, n, rw, r(0.87, 1.04), i % 2)
for i in range(4):
    u = 0.357 - 0.073 * i
    p, n, _ = pelt(u, 0.25)
    along = (pelt(u + 0.012, 0.25)[0] - pelt(u - 0.012, 0.25)[0]).normalized()
    plate(p + Z * 0.029, X, along, along.cross(X).normalized(), rw, 1.05, i % 2)
plate(P(0, 0.11, 1.047), X, F, Z, group("Tile"), 1.22, True)
for i in range(12):
    p = P(0.037 * (i - 6), 0.09, 0.54)
    oval(
        p,
        X * r(0.023, 0.088),
        F * r(0.022, 0.083),
        Z * r(0.019, 0.04),
        rng.choice([clay, jade, charcoal]),
        group(f"Grout.{i}"),
        5,
        3,
    )
mesh = bpy.data.meshes.new("Celadon and guard hair")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Cloister Burrower · Hollow Abbey", mesh)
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
actor.modifiers.new("Cloister tiles", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=94, Move=30, Attack=74, Hit=19, Victory=76, Yield=52)


def pose(name, t, p, key, beat):
    f = counts[name] * t
    run = float(name == "Move")

    def attack(a, b, c, d):
        return beat("Attack", a / 74, b / 74, c / 74, d / 74)

    lift = attack(3, 17, 26, 37)
    crouch = attack(9, 24, 28, 36)
    surge = attack(28, 38, 46, 66)
    strike = attack(31, 38, 41, 53)
    hit = beat("Hit", 0, 0.24, 0.35, 1)
    fall = beat("Yield", 0.05, 0.81)
    proud = beat("Victory", 0.02, 0.32, 0.65, 0.96)
    sniff = sin(2 * p)
    shift = P(
        0.023 * run * sin(p) + 0.047 * hit,
        0.618 * surge - 0.082 * crouch - 0.064 * hit,
        0.011 * sniff - 0.078 * crouch - 0.118 * fall + 0.043 * proud + 0.041 * strike,
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(Z, 0.084 * sin(p) + 0.236 * hit + 0.254 * fall)
        @ Q(
            X,
            0.04 * sniff
            + 0.175 * crouch
            - 0.467 * strike
            - 0.588 * proud
            + 0.113 * fall
            - 0.155 * hit,
        ),
    )
    key("Tile", Q(X, -1.18 * lift - 0.12 * sniff - 0.238 * hit - 0.214 * proud))
    key("Jaw", Q(X, 0.028 * (1 - cos(3 * p)) + 0.161 * strike + 0.215 * proud))
    key(
        "Tail",
        Q(Z, 0.178 * sin(p) + 0.38 * proud + 0.317 * fall)
        @ Q(X, 0.061 * sniff + 0.213 * crouch + 0.355 * fall + 0.16 * hit),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(X, 0.142 * sin(3 * p + s) - 0.142 * sin(s) + 0.41 * hit + 0.591 * fall),
        )
    for n in legs:
        fore = n.startswith("Fore")
        s = int(n.split(".")[1])
        k = s * (1 if fore else -1)
        step = max(0, k * sin(p)) ** 2 * run
        # Scuff twice while winding up, then drive the forepaws down.
        dig = attack(5, 10, 11, 17) if s > 0 else attack(14, 20, 21, 27)
        air = attack(27, 33, 34, 38) if fore else attack(31, 37, 39, 44)
        retreat = attack(45, 50, 51, 55) if k > 0 else attack(55, 59, 60, 67)
        follow = attack(28, 38, 45 if k > 0 else 54, 55 if k > 0 else 67)
        offset = P(
            s * (0.057 * fall),
            0.095 * k * run * cos(p)
            + (0.098 * dig if fore else 0)
            + 0.618 * follow
            + 0.064 * air * k,
            0.089 * step
            + 0.082 * retreat
            + 0.108 * air
            + (0.084 * dig + 0.112 * proud if fore else 0),
        )
        plant(legs, key, n, offset - shift)
    for i in range(12):
        u = (f - 29 - i % 4) / float(19 + i % 5)
        vis = name == "Attack" and 0 < u < 1
        bone = rig.pose.bones[f"Grout.{i}"]
        bone.scale = (1,) * 3 if vis else (0.0001,) * 3
        bone.keyframe_insert("scale", frame=round(f))
        target = P(
            (i - 6) * (0.046 + 0.103 * u),
            1.55 + 0.38 * u + 0.171 * sin(i * 1.78),
            0.092 + (0.31 + 0.12 * (i % 4)) * 4 * u * (1 - u),
        )
        key(
            bone.name,
            Q(X, u * 6) if vis else Q(),
            target - shift - P(0.037 * (i - 6), 0.09, 0.54) if vis else V((0, 0, 0)),
        )


bake(rig, tuple(counts.values()), pose)
