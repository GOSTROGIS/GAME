"""Crucible Scuttler. Run on the restored Cinderward blend at 24 fps."""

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
assert len(scan.find_armature().data.bones) == 20
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(8237)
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


F = Q(Z, -0.266) @ (-Y)
R = Q(Z, -0.266) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Cinderward", folder / "march-concepts/crucible_scuttler.webp")
back = paint(
    "Shell and plate", folder / "march-back-paintings/crucible_scuttler-rear.webp"
)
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


def polished(name, tint, metal=0.24, rough=0.34):
    m = material(name, tint)
    m.metallic = metal
    m.roughness = rough
    return m


gold = polished("Worn gold", (0.406, 0.202, 0.059), 0.636)
brass = polished("Beaten brass", (0.262, 0.117, 0.032), 0.568)
bronze = polished("Dark bronze", (0.129, 0.055, 0.016), 0.43)
lacquer = polished("Black lacquer", (0.008, 0.006, 0.012), 0.419, 0.193)
plum = polished("Coal eye", (0.031, 0.019, 0.046), 0.317, 0.189)
lilac = polished("Amethyst glint", (0.067, 0.043, 0.094), 0.346, 0.258)
onyx = polished("Scutum", (0.019, 0.016, 0.022), 0.328, 0.347)


def bead(p, r, w, mat):
    oval(p, X * r, Y * r, Z * r, mat, w, 9, 6)


def ridge(a, b, r, w, color):
    tube(lambda t: a.lerp(b, t), lambda t: r * (1 - 0.952 * t), w, color, 6, 5)


oxide = polished("Iron oxide", (0.209, 0.042, 0.019), 0.32, 0.533)
ochre = polished("Runny glaze", (0.356, 0.107, 0.027), 0.26, 0.237)
biscuit = polished("Biscuit", (0.521, 0.302, 0.167), 0.071, 0.566)
slag = polished("Slag", (0.045, 0.018, 0.013), 0.36, 0.398)
iron = paint(
    "Blackened iron", folder / "march-back-paintings/crucible_scuttler-rear.webp"
)
metal = iron.node_tree.nodes["Principled BSDF"]
metal.inputs["Metallic"].default_value = 0.491
metal.inputs["Roughness"].default_value = 0.418
shell = paint("Fused clay", folder / "march-concepts/crucible_scuttler.webp")
shell.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.367
root = P(0, -0.015, 0.403)
head = P(0, 0.297, 0.361)
center = P(0.016, -0.085, 0)
pivot = center + Z * 0.468
legs = {}
tappers = {}
# The boss is fused into fired clay at the lower shoulder. The top
# is tilted and chipped; an inner wall runs down to the firebrick bed.
profile_rows = [
    (0.347, 0.211),
    (0.439, 0.389),
    (0.526, 0.487),
    (0.623, 0.554),
    (0.74, 0.577),
    (0.822, 0.562),
    (0.937, 0.489),
    (1.011, 0.414),
    (1.067, 0.416),
    (1.085, 0.426),
]


def ceramic(t, a, inner=False):
    z, r = profile(profile_rows, t)
    out = R * sin(a) + F * cos(a)
    height = 0.109 * sin(a) - 0.056 * cos(a)
    height += 0.006 * sin(a * 8 + 0.3) + 0.004 * sin(a * 21)
    height -= (
        0.061
        * ease((t - 0.801) / 0.176)
        * (max(0, cos(a - 1.264)) ** 175 + max(0, cos(a + 2.114)) ** 92)
    )
    r += (
        0.005 * sin(3 * a + 5 * t)
        + 0.0029 * sin(21 * a - 7 * t)
        + 0.0014 * cos(39 * a + t)
    )
    if inner:
        r -= 0.042 + 0.011 * (1 - t)
    return center + out * r + Z * (z + height * t**1.617)


bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.144


def joint(n, a, b, parent):
    bn = bones.new(n)
    bn.head = a
    bn.tail = b
    bn.parent = bones[parent]


joint("Head", head, P(0, 0.581, 0.356), "Root")
joint("Bowl", pivot, pivot + Z * 0.334, "Root")
for s in (-1, 1):
    m = str(s)
    joint("Eye." + m, P(0.16 * s, 0.483, 0.431), P(0.198 * s, 0.557, 0.474), "Head")
    joint("Palp." + m, P(0.141 * s, 0.51, 0.373), P(0.194 * s, 0.684, 0.196), "Head")
    joint("Jaw." + m, P(0.051 * s, 0.546, 0.336), P(0.012 * s, 0.597, 0.24), "Head")
    a = P(0.103 * s, 0.55, 0.448)
    mark = ceramic(0.363, 0.558 * s)
    mark = mark.lerp(a, 0.087)
    b = a + P(0.17 * s, 0.232, 0.084).normalized() * (mark - a).length
    tappers[s] = a, b, mark
    joint("Knocker." + m, a, b, "Root")
    for i, row in enumerate(
        [
            [
                (0.206, 0.226, 0.349),
                (0.419, 0.49, 0.531),
                (0.543, 0.743, 0.344),
                (0.584, 0.867, 0),
            ],
            [
                (0.289, 0.073, 0.358),
                (0.644, 0.245, 0.687),
                (0.87, 0.34, 0.432),
                (0.948, 0.395, 0),
            ],
            [
                (0.302, -0.127, 0.364),
                (0.673, -0.168, 0.611),
                (0.871, -0.212, 0.383),
                (0.963, -0.292, 0),
            ],
            [
                (0.209, -0.255, 0.34),
                (0.468, -0.494, 0.526),
                (0.611, -0.693, 0.329),
                (0.663, -0.82, 0),
            ],
        ]
    ):
        n = "Leg%d." % i + m
        a, k, h, tip = [P(s * x, d, z) for x, d, z in row]
        legs[n] = a, k, h, tip
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, tip, n + ".Lower")
        if i == 0:
            joint("Hook." + m, h, h.lerp(tip, 0.763) - R * 0.109 * s, n + ".Foot")
bpy.ops.object.mode_set(mode="OBJECT")
pot = group("Bowl")
base = group("Root")
skull = group("Head")


def skin(t, a):
    q = abs(sin(a))
    if cos(a) > 0:
        x = 336 + 53 * sin(a) + 22 * sin(t * 6)
        y = 257 - 79 * t + 11 * q
    else:
        x = 328 + 76 * sin(a)
        y = 278 - 115 * t + 19 * q
    return uv(x, y)


for rear in (False, True):

    def outer(t, v):
        a = pi * (v - 0.5 + rear)
        return ceramic(t, a), pot, skin(t, a)

    grid(54, 66, outer, back if rear else shell)


def inside(t, v):
    a = tau * v
    return ceramic(t, a, True), pot, uv(264 + 28 * sin(a), 174 - 9 * t + 5 * sin(a * 3))


grid(27, 68, inside, front, True)


def rim(t, v):
    a = tau * v
    p = ceramic(1, a).lerp(ceramic(1, a, True), t) + Z * 0.008 * sin(pi * t)
    return p, pot, uv(248 + 29 * sin(a), 164 + 12 * t + 6 * cos(a))


grid(7, 92, rim, front)
tube(lambda v: ceramic(1, tau * v), 0.006, pot, bronze, 112, 6)
tube(lambda v: ceramic(1, tau * v, True), 0.006, pot, slag, 112, 5)
oval(center + Z * 0.477, R * 0.373, F * 0.373, Z * 0.048, slag, pot, 26, 9)
for j in range(67):
    a = j * 2.39996
    d = rng.uniform(0.036, 0.326)
    p = center + P(d * cos(a), d * sin(a), 0.516 + rng.uniform(-0.019, 0.031))
    r = rng.uniform(0.026, 0.067)
    oval(p, R * r, F * r * 0.869, Z * r * 0.673, iron, pot, 7, 4, uv(238, 286))

# Broken crazing and a mineral crust, independent of the paint. The
# alternating tessellation follows the turning of the pot at every row.
rows = 6
sectors = 23
knots = []
for j in range(rows + 1):
    line = []
    for k in range(sectors):
        u = (j + rng.uniform(-0.33, 0.33)) / rows
        line.append(
            (
                max(0.211, min(0.997, 0.228 + 0.771 * u)),
                (k + 0.369 * (j % 2) + rng.uniform(-0.214, 0.214)) * tau / sectors,
            )
        )
    knots.append(line + [(line[0][0], line[0][1] + tau)])


def fissure(p0, p1, r):
    a, b = p0
    c, d = p1
    skew = rng.uniform(-0.016, 0.016)

    def at(t):
        u = a + (c - a) * t + skew * sin(2 * pi * t) * sin(pi * t)
        return ceramic(u, b + (d - b) * t + 0.014 * sin(t * pi) * sin(11 * t))

    tube(at, lambda t: r * (0.784 + 0.184 * sin(7 * t)), pot, ink, 8, 4)


for j in range(rows):
    for k in range(sectors):
        if rng.random() > 0.317:
            fissure(knots[j][k], knots[j + 1][k], rng.uniform(0.002, 0.0048))
        if rng.random() > 0.339:
            fissure(knots[j][k], knots[j][k + 1], rng.uniform(0.002, 0.0042))


def crust(a, t0, t1, width, mat):
    bend = rng.uniform(-0.047, 0.047)

    def flow(t, v):
        angle = (
            a
            + bend * t
            + 0.012 * sin(7 * t)
            + width * (2 * v - 1) * (0.81 + 0.216 * cos(11 * t) - 0.42 * t)
        )
        p = ceramic(t0 + (t1 - t0) * t, angle)
        p += (R * sin(angle) + F * cos(angle)) * (0.004 + 0.005 * sin(pi * v))
        return p, pot, uv(223 + 21 * v, 184 + 68 * t)

    grid(13, 5, flow, mat)
    p = flow(1, 0.5)[0]
    oval(p, R * width * 0.214, F * width * 0.214, Z * width * 0.423, ochre, pot, 8, 5)


for j in range(42):
    a = rng.random() * tau
    u = rng.uniform(0.413, 0.922)
    crust(a, 1, u, rng.uniform(0.009, 0.052), rng.choice([shell, bronze, ochre, front]))
for i in range(41):
    a = i * tau / 41
    top = rng.uniform(0.229, 0.389)
    p = ceramic(top, a)
    out = R * sin(a) + F * cos(a)
    across = R * cos(a) - F * sin(a)
    oval(
        p,
        out * 0.027,
        across * rng.uniform(0.046, 0.096),
        Z * rng.uniform(0.036, 0.079),
        iron,
        pot,
        10,
        6,
        uv(233, 284),
    )
    if i % 3 == 0:
        ridge(p, p + out * 0.047 - Z * 0.083, 0.026, pot, slag)

# Crimped iron abdomen wraps the lower part of the crucible.
oval(
    P(0, -0.026, 0.411),
    R * 0.417,
    F * 0.429,
    Z * 0.194,
    iron,
    base,
    37,
    19,
    uv(307, 297),
)
for i in range(7):
    a = (i - 3) * 0.846
    out = R * sin(a) - F * cos(a)
    side = R * cos(a) + F * sin(a)
    p = root + out * 0.334
    for j in range(3):
        q = p + Z * (0.126 - j * 0.107) + out * (0.021 - 0.008 * j)

        def plate(t, v):
            x = 2 * v - 1
            pos = q + out * (0.122 - 0.033 * x * x - 0.02 * t + 0.011 * cos(7 * x))
            pos += side * x * (0.148 + 0.027 * sin(t * pi) - 0.031 * t * t)
            pos += Z * (0.058 - 0.123 * t + 0.031 * x * x - 0.048 * t**3 * (1 - abs(x)))
            return pos, base, uv(301 + 34 * x, 283 + 29 * j + 34 * t)

        grid(8, 13, plate, iron)
        tube(lambda v: plate(1, v)[0], 0.006, base, bronze, 13, 5)
        for v in (0.159, 0.841):
            bead(plate(0.716, v)[0], 0.012, base, brass)
    ridge(p - Z * 0.128 + out * 0.034, p + out * 0.09 - Z * 0.241, 0.051, base, slag)


# Forged limbs have separate ball joints, fluted greaves, split
# knuckle shells and worn edge rivets. Only the first pair has a thumb.
def rivet(p, n, r, w):
    x = n.orthogonal().normalized()
    y = n.cross(x).normalized()
    oval(p, x * r, y * r, n * r * 0.587, bronze, w, 7, 4)
    oval(p + n * r * 0.43, x * r * 0.613, y * r * 0.613, n * r * 0.374, oxide, w, 6, 4)


def casing(a, b, bend, r, part, claw=False):
    w = group(part)
    axis = (b - a).normalized()
    outer = (bend - axis * axis.dot(bend)).normalized()
    across = axis.cross(outer).normalized()

    def curve(t):
        return a.lerp(b, t) + bend * sin(pi * t)

    def radius(t):
        return (
            r * (0.687 + 0.138 * sin(pi * t) - 0.677 * t**1.23)
            if claw
            else r * (0.721 + 0.254 * sin(pi * t) - 0.09 * t)
        )

    tube(curve, radius, w, iron, 16, 11, patch(109, 344, 9, 49))
    if not claw:
        bead(a, 0.829 * r, w, onyx)

    def cover(t, v):
        arc = (v - 0.5) * 3.61
        u = 0.068 + t * (0.847 if not claw else 0.521) + 0.046 * cos(arc * 3) * t**4
        out = outer * cos(arc) + across * sin(arc)
        width = radius(u) + r * (0.116 + 0.103 * cos(arc * 4) + 0.119 * t * t)
        p = curve(u) + out * width
        return p, w, uv(180 + 11 * sin(arc), 309 + 61 * u + 5 * cos(arc))

    grid(11, 12, cover, iron)
    for j in (0, 1):
        tube(lambda v: cover(j, v)[0], 0.0047, w, bronze, 13, 4)
        for t in (0.212, 0.801):
            v = 0.183 + 0.634 * j
            d = outer * cos((v - 0.5) * 3.61) + across * sin((v - 0.5) * 3.61)
            rivet(cover(t, v)[0], d, r * 0.146, w)
    tube(lambda t: cover(t, 0.5)[0], 0.0057, w, gloss, 11, 4)
    if claw:
        for j in range(3):
            t = 0.423 + j * 0.163
            p = curve(t) - outer * radius(t) * 0.81
            ridge(p, p - outer * 0.032 + axis * 0.044, 0.013, w, bronze)
        oval(b + Z * 0.002, X * 0.002, Y * 0.002, Z * 0.002, slag, w, 6, 4)


for n, (a, k, h, tip) in legs.items():
    s = 1 if a.dot(R) > 0 else -1
    depth = 1 if a.dot(F) > 0 else -1
    fore = n.startswith("Leg0.")
    out = R * s
    r = 0.092 if fore else 0.078
    oval(a, R * r, F * r, Z * r, iron, base, 11, 7, uv(257, 372))
    casing(a, k, -Z * 0.036 + F * depth * 0.011, r, n)
    casing(k, h, out * 0.026 + Z * 0.037, r * 0.929, n + ".Lower")
    casing(h, tip, out * 0.035 + F * depth * 0.018, r * 0.846, n + ".Foot", True)
    for jointpoint, part in [(k, n + ".Lower"), (h, n + ".Foot")]:
        axis = (F * s * 0.864 - out * 0.37 * depth).normalized()
        x = Z
        y = axis.cross(x)
        w = group(part)
        p = jointpoint + F * depth * r * 0.51
        oval(p, x * r * 0.524, y * r * 0.524, axis * r * 0.374, gloss, w, 9, 7)
        tube(
            lambda t: p
            + (x * cos(t * tau) + y * sin(t * tau)) * r * 0.372
            + F * depth * r * 0.24,
            0.006,
            w,
            bronze,
            12,
            4,
        )
    if fore:
        w = group("Hook." + str(s))
        tooth = [
            h,
            h.lerp(tip, 0.274) - out * 0.097,
            h.lerp(tip, 0.633) - out * 0.088,
            h.lerp(tip, 0.816) - out * 0.037,
        ]
        tube(
            lambda t: path(tooth, t),
            lambda t: r * 0.477 * (1 - 0.937 * t),
            w,
            iron,
            19,
            10,
            patch(141, 348, 11, 52),
        )
        tube(
            lambda t: path(tooth, t) - out * r * 0.414 * (1 - t),
            lambda t: 0.008 * (1 - 0.848 * t),
            w,
            bronze,
            13,
            5,
        )

# A broad visor projects over the mouth, with individual gemlike eyes
# cradled in socket plates, hooked jaws and two segmented feeding palps.
oval(
    P(0, 0.413, 0.394),
    R * 0.218,
    F * 0.149,
    Z * 0.117,
    iron,
    skull,
    26,
    16,
    uv(251, 303),
)
oval(P(0, 0.531, 0.347), R * 0.148, F * 0.066, Z * 0.095, ink, skull, 16, 9)


def visor(t, v):
    x = 2 * v - 1
    d = 0.294 + (0.338 - 0.133 * abs(x)) * t
    z = (
        0.50
        + 0.058 * sin(pi * t)
        - 0.137 * t**3
        + 0.024 * abs(x)
        - 0.023 * x * x
        + 0.011 * cos(6 * x)
    )
    p = P(x * (0.218 - 0.124 * t * t), d, z)
    return p, skull, uv(259 + 37 * x, 280 + 54 * t)


grid(19, 25, visor, front, True)
for j in range(5):
    v = j * 0.25
    tube(lambda t: visor(t, v)[0], lambda t: 0.005 + 0.004 * t, skull, bronze, 15, 6)
tube(lambda v: visor(1, v)[0], 0.01, skull, brass, 23, 6)
for s in (-1, 1):
    m = str(s)
    out = (R * s * 0.713 + F).normalized()
    across = (R - F * s * 0.713).normalized()
    p = P(0.194 * s, 0.507, 0.442)
    oval(p, across * 0.086, out * 0.047, Z * 0.082, slag, skull, 19, 12)
    tube(
        lambda t: p
        + across * 0.066 * cos(t * tau)
        + Z * 0.069 * sin(t * tau)
        + out * 0.032,
        0.011,
        skull,
        bronze,
        21,
        7,
    )
    w = group("Eye." + m)
    p += out * 0.039
    oval(p, across * 0.057, out * 0.043, Z * 0.058, plum, w, 21, 14)
    oval(p + out * 0.021, across * 0.047, out * 0.032, Z * 0.047, lacquer, w, 19, 11)
    bead(p + out * 0.049 + Z * 0.019 - across * 0.009, 0.0082, w, shine)
    bead(p + out * 0.047 + Z * 0.012 + across * 0.018, 0.0039, w, ivory)
    tube(
        lambda t: p
        + across * 0.167 * (t - 0.5)
        + Z * (0.049 + 0.026 * sin(t * pi))
        + out * 0.016,
        0.011,
        skull,
        iron,
        17,
        7,
        patch(281, 287, 9, 18),
    )
    for j in range(4):
        q = p + across * s * (0.023 + j * 0.019) + Z * (0.063 - 0.007 * j)
        ridge(q, q + P(0.014 * s, 0.021, 0.023), 0.013, skull, bronze)
    q = P(0.061 * s, 0.586, 0.366)
    oval(q, R * 0.022, F * 0.019, Z * 0.018, brass, skull)
    bead(q + F * 0.014, 0.013, skull, ink)
    w = group("Jaw." + m)
    line = [
        P(s * x, d, z)
        for x, d, z in [
            (0.079, 0.539, 0.344),
            (0.054, 0.591, 0.318),
            (0.026, 0.612, 0.254),
            (0.011, 0.589, 0.228),
        ]
    ]
    tube(
        lambda t: path(line, t),
        lambda t: 0.038 * (1 - 0.934 * t),
        w,
        iron,
        17,
        9,
        patch(268, 326, 9, 23),
    )
    tube(
        lambda t: path(line, t) + F * 0.032 * (1 - t),
        lambda t: 0.006 * (1 - 0.873 * t),
        w,
        brass,
        12,
        5,
    )
    for j in range(3):
        p = path(line, 0.181 + j * 0.157)
        ridge(p, p + P(-s * 0.033, 0.024, -0.031), 0.011, w, bronze)
    w = group("Palp." + m)
    limb = [
        P(s * x, d, z)
        for x, d, z in [
            (0.143, 0.515, 0.379),
            (0.176, 0.617, 0.318),
            (0.193, 0.675, 0.223),
            (0.183, 0.699, 0.141),
        ]
    ]
    for j in range(3):
        p = limb[j]
        r = 0.031 - 0.007 * j
        bead(p, r, w, onyx)
        tube(
            lambda t: smooth(limb, j + t),
            lambda t: r * (0.907 - 0.334 * t - 0.491 * t * (j == 2)),
            w,
            front,
            9,
            7,
            patch(202, 366, 6, 20),
        )
        if j < 2:
            ridge(p + F * 0.009, p + P(0.026 * s, 0.044, -0.018), r * 0.46, w, brass)
    # A pair of bowed feelers, each terminating in a dense iron bead.
    a, b, mark = tappers[s]
    w = group("Knocker." + m)

    def feeler(t):
        return a.lerp(b, t) + Z * 0.064 * sin(t * pi) + R * s * 0.022 * sin(t * pi)

    tube(feeler, lambda t: 0.012 - 0.004 * t, w, bronze, 21, 7)
    for j in range(4):
        bead(feeler(j * 0.231), 0.012 - 0.0017 * j, w, brass)
    bead(b, 0.019, w, brass)
    hit = ceramic(0.363, 0.558 * s)
    oval(hit, R * 0.029, F * 0.022, Z * 0.031, slag, pot, 14, 8)
    rivet(hit + (a - hit).normalized() * 0.018, (a - hit).normalized(), 0.014, pot)
    bead(b + Z * 0.012, 0.011, w, ochre)

# Chevron plates and jagged oxidised margins follow the chitin over
# the sternum. The visor ends in a hooked bronze rostrum.
for j in range(5):
    d = -0.286 + 0.132 * j
    z = 0.178 + 0.054 * (j - 2) ** 2 * 0.27

    def sternum(t, v):
        x = v * 2 - 1
        p = P(
            0.284 * x,
            d + 0.106 * t - 0.053 * (1 - x * x),
            z + 0.075 * x * x + 0.034 * (1 - t) ** 2,
        )
        return p, base, uv(282 + 32 * x, 302 + 19 * j + 16 * t)

    grid(7, 13, sternum, iron)
    tube(lambda v: sternum(1, v)[0], 0.006, base, gloss, 15, 5)
for i in range(16):
    a = i * tau / 16
    p = ceramic(0.303, a)
    out = R * sin(a) + F * cos(a)
    side = R * cos(a) - F * sin(a)

    def shard(t, v):
        x = v * 2 - 1
        radius = 0.119 * (1 - 0.789 * t * t)
        q = p + out * (0.013 + 0.026 * sin(t * pi) - 0.024 * x * x - 0.021 * t)
        q += side * x * radius + Z * (0.046 - 0.162 * t + 0.037 * abs(x))
        return q, pot, uv(249 + 26 * x, 266 + 39 * t)

    grid(8, 10, shard, iron, True)
    for j in [0, 1]:
        tube(lambda t: shard(t, j)[0], 0.006, pot, slag, 8, 5)
    rivet(shard(0.471, 0.53)[0], out, 0.013, pot)
for v in (0.27, 0.73):
    p = visor(0.758, v)[0]
    rivet(p, F * 0.8 + Z * 0.6, 0.011, skull)
for s in (-1, 1):
    q = visor(1, 0.5 + 0.263 * s)[0]
    ridge(q, q + P(-0.016 * s, 0.024, -0.048), 0.021, skull, bronze)
    for j in range(4):
        p = P((0.095 + 0.022 * j) * s, 0.56 - 0.011 * j, 0.373 - 0.017 * j)
        ridge(
            p, p + P(0.016 * s, 0.023, -0.064), 0.019, skull, gloss if j % 2 else bronze
        )
# Faults along the two broken pieces of rim run into the darker
# oxidised skirt below the glaze.
for a in (1.264, -2.114, -1.08):
    for j in range(9):
        t = 0.271 + j * 0.081
        q = a + 0.108 * sin(t * 8) + rng.uniform(-0.065, 0.065)
        side = R * cos(q) - F * sin(q)
        out = R * sin(q) + F * cos(q)
        p = ceramic(t, q)
        oval(
            p,
            side * rng.uniform(0.023, 0.058),
            out * 0.014,
            Z * 0.044,
            front,
            pot,
            10,
            7,
            uv(409, 189),
        )
        if j % 3 == 0:
            bead(p + out * 0.014, 0.009, pot, bronze)
p = visor(1, 0.5)[0]
ridge(p, p + P(0, 0.011, -0.079), 0.026, skull, brass)
mesh = bpy.data.meshes.new("Crazed earthenware and iron")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Crucible Scuttler · Cinderward", mesh)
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
actor.modifiers.new("Three raps", "ARMATURE").object = rig


def pose(name, t, p, key, beat):
    still = float(name == "Idle")
    moving = float(name == "Move")
    scan = beat("Idle", 0.074, 0.31, 0.524, 0.819)
    taste = beat("Idle", 0.55, 0.727, 0.766, 0.92)
    breath = still * sin(p * 2)

    def rap(f):
        return beat("Attack", (f - 6) / 72, f / 72, f / 72, (f + 4) / 72)

    left, right, both = rap(14), rap(25), rap(36)
    tone = left + right + both
    ring = rap(16) + rap(27) + rap(38)
    first = beat("Attack", 1 / 72, 13 / 72, 47 / 72, 64 / 72)
    second = beat("Attack", 16 / 72, 24 / 72, 45 / 72, 61 / 72)
    last = beat("Attack", 26 / 72, 35 / 72, 42 / 72, 53 / 72)
    raise_pair = 0.32 * first + 0.327 * second + 0.353 * last
    plunge = beat("Attack", 36 / 72, 42 / 72, 47 / 72, 62 / 72)
    crash = beat("Attack", 40 / 72, 44 / 72, 46 / 72, 60 / 72)
    hurt = beat("Hit", 0, 0.192, 0.268, 0.75)
    stagger = beat("Hit", 0.221, 0.576, 0.61, 1)
    display = beat("Victory", 0.096, 0.372, 0.666, 0.946)
    cheer = beat("Victory", 0.286, 0.529, 0.585, 0.871)
    turn = beat("Victory", 0.683, 0.973)
    sink = beat("Yield", 0.024, 0.671)
    cower = beat("Yield", 0.312, 0.89)
    swing = moving * sin(p)
    lean = (
        0.041 * swing
        + 0.026 * scan
        + 0.048 * (left - right)
        + 0.096 * hurt
        - 0.029 * turn
    )
    rot = (
        Q(Z, 0.059 * swing + 0.041 * scan - 0.12 * hurt + 0.053 * turn)
        @ Q(F, lean)
        @ Q(
            R,
            -0.134 * raise_pair
            + 0.227 * plunge
            - 0.116 * hurt
            + 0.061 * stagger
            - 0.113 * display
            + 0.061 * sink,
        )
    )
    shift = P(
        0.023 * swing - 0.036 * hurt + 0.014 * turn,
        0.258 * plunge - 0.04 * raise_pair - 0.056 * hurt + 0.013 * stagger,
        0.009 * breath
        - 0.014 * moving * cos(2 * p)
        + 0.062 * raise_pair
        - 0.071 * crash
        - 0.051 * stagger
        + 0.039 * display
        - 0.084 * sink,
    )
    key("Root", rot, shift)
    # A brief delayed wobble only after contact, leaving the marked
    # shoulder in its neutral position on all three strikes.
    rock = (
        beat("Attack", 14 / 72, 16 / 72, 17 / 72, 23 / 72)
        - beat("Attack", 25 / 72, 27 / 72, 28 / 72, 34 / 72)
        + beat("Attack", 36 / 72, 38 / 72, 39 / 72, 46 / 72)
    )
    key(
        "Bowl",
        Q(
            F,
            0.034 * rock
            + 0.019 * swing
            + 0.082 * hurt
            - 0.061 * stagger
            + 0.034 * cheer * sin(3 * p)
            - 0.079 * cower,
        )
        @ Q(
            R,
            0.018 * breath
            + 0.037 * rock
            + 0.061 * crash
            - 0.077 * hurt
            + 0.089 * cower,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.217 * scan
            - 0.149 * taste
            - 0.112 * swing
            + 0.148 * (left - right)
            - 0.181 * hurt
            + 0.194 * turn,
        )
        @ Q(
            R,
            -0.064 * breath
            + 0.137 * taste
            + 0.034 * moving * sin(2 * p)
            - 0.143 * tone
            + 0.134 * plunge
            + 0.223 * hurt
            - 0.163 * cheer
            + 0.167 * cower,
        ),
        P(0, 0.011 * taste - 0.034 * hurt - 0.066 * cower, 0),
    )
    for s, (a, b, target) in tappers.items():
        m = str(s)
        contact = (left if s < 0 else right) + both
        strike = (b - a).rotation_difference(target - a)
        antenna = Q(
            Z,
            s
            * (
                0.197 * scan
                + 0.094 * breath
                + 0.171 * swing
                - 0.167 * ring
                - 0.274 * hurt
                + 0.253 * cheer
                + 0.422 * cower
            ),
        ) @ Q(
            R,
            0.157 * taste
            - 0.068 * breath
            + 0.103 * swing
            - 0.112 * first
            + 0.263 * plunge
            + 0.112 * hurt
            - 0.337 * display
            + 0.349 * cower,
        )
        key("Knocker." + m, antenna.slerp(strike, contact))
        key(
            "Eye." + m,
            Q(
                Z,
                0.327 * scan
                - 0.136 * taste
                + 0.133 * (left - right)
                - 0.203 * hurt
                + 0.176 * turn,
            )
            @ Q(R, 0.121 * taste - 0.137 * first + 0.138 * plunge + 0.216 * cower),
        )
        key(
            "Jaw." + m,
            Q(
                Z,
                s
                * (
                    0.113 * breath
                    + 0.169 * taste
                    + 0.048 * swing
                    + 0.191 * tone
                    + 0.318 * plunge
                    + 0.187 * hurt
                    + 0.265 * cheer
                ),
            ),
        )
        key(
            "Palp." + m,
            Q(
                R,
                0.122 * breath
                + 0.206 * taste
                - 0.119 * s * swing
                - 0.33 * tone
                - 0.392 * plunge
                - 0.216 * hurt
                - 0.35 * display
                - 0.612 * cower,
            )
            @ Q(Z, s * (0.219 * scan + 0.182 * first + 0.043 * crash + 0.258 * cheer)),
        )
        key(
            "Hook." + m,
            Q(
                F,
                -s
                * (
                    0.083 * breath
                    + 0.146 * first
                    + 0.176 * second
                    + 0.093 * last
                    - 0.339 * plunge
                    + 0.297 * display
                    - 0.076 * cower
                ),
            ),
        )

    # Alternating tetrapod walk. Four centre feet brace the vessel
    # while the rear pair takes a short step under its shifting load.
    for n, (a, k, h, tip) in legs.items():
        i = int(n[3])
        s = 1 if a.dot(R) > 0 else -1
        phase = p + pi * (i % 2 + (s > 0))
        hop = max(0, sin(phase)) ** 2 * moving
        goal = h + P(
            -0.087 * moving * cos(phase), -0.097 * moving * cos(phase), 0.103 * hop
        )
        heading = Q(R, -0.141 * hop)
        if i == 3:
            brace = beat(
                "Attack",
                (26 + s * 3) / 72,
                (36 + s * 3) / 72,
                (51 + s * 2) / 72,
                (63 + s * 2) / 72,
            )
            goal += P(0, 0.149 * brace, 0.074 * sin(pi * brace))
        if i == 0:
            if name == "Attack":
                # Swing from raised toes to a shared impact plane. The
                # toe remains fixed while the bowl catches up at 44.
                lift = raise_pair
                if t > 47 / 72:
                    lift = beat("Attack", 0, 47 / 72, 48 / 72, 68 / 72)
                overhead = P(0.488 * s, 0.571, 0.824)
                watch = h.lerp(overhead, lift)
                q = Q(Z, -s * 0.162) @ Q(R, -0.773)
                at = P(0.222 * s, 1.323, 0) - q @ (tip - h)
                goal = watch.lerp(at, plunge)
                heading = Q(F, s * 0.269 * lift) @ Q(R, -1.537 * lift)
                heading = heading.slerp(q, plunge)
            if name == "Victory":
                salute = display * (1 - 0.107 * s * sin(3 * p))
                goal = h.lerp(P(0.632 * s, 0.548, 0.827), salute)
                heading = Q(F, s * 0.387 * salute) @ Q(R, -1.063 * salute)
            if name == "Hit" and s > 0:
                goal += P(0.046, -0.071, 0.156) * hurt
                heading = Q(R, -0.266 * hurt)

        def solve(part, q):
            key(part, q @ rot.inverted() @ heading if part.endswith(".Foot") else q)

        plant(legs, solve, n, rot.inverted() @ (goal - root - shift) + root - h)


bake(rig, (96, 32, 72, 19, 68, 54), pose)
