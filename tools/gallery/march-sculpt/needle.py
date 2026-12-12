"""Glaze Needle. Run on the restored Cinderward blend at 24 fps."""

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
assert len(scan.find_armature().data.bones) == 11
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


F = Q(Z, -0.831) @ (-Y)
R = Q(Z, -0.831) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Cinderward", folder / "march-concepts/glaze_needle.webp")
back = paint("Reverse enamel", folder / "march-back-paintings/glaze_needle-rear.webp")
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


def polished(name, tint, metal=0.24, rough=0.34):
    m = material(name, tint)
    m.metallic = metal
    m.roughness = rough
    return m


gold = polished("Worn gold", (0.406, 0.202, 0.059), 0.636)
brass = polished("Beaten brass", (0.262, 0.117, 0.032), 0.568)
bronze = polished("Dark bronze", (0.129, 0.055, 0.016), 0.43)
lacquer = polished("Black lacquer", (0.008, 0.006, 0.012), 0.419, 0.193)
plum = polished("Compound violet", (0.031, 0.019, 0.046), 0.317, 0.189)
lilac = polished("Upper facet", (0.067, 0.043, 0.094), 0.346, 0.258)
onyx = polished("Scutum", (0.019, 0.016, 0.022), 0.328, 0.347)
glaze = paint("Craquelure", folder / "march-concepts/glaze_needle.webp")
bs = glaze.node_tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.209
bs.inputs["Metallic"].default_value = 0.269
membrane = paint("Cellophane", folder / "march-back-paintings/glaze_needle-rear.webp")
membrane.surface_render_method = "BLENDED"
bs = membrane.node_tree.nodes["Principled BSDF"]
bs.inputs["Alpha"].default_value = 0.518
bs.inputs["Roughness"].default_value = 0.367

root = P(0, 0, 0.554)
head = P(0, 0.228, 0.506)
waist = P(0, -0.191, 0.543)
abd = P(0, -0.369, 0.542)
ferrule = P(0, -0.909, 0.368)
point = P(0, -1.396, 0.078)
legs = {}
feelers = {}
wings = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.15


def joint(n, a, b, parent):
    bn = bones.new(n)
    bn.head = a
    bn.tail = b
    bn.parent = bones[parent]


joint("Head", head, P(0, 0.478, 0.433), "Root")
joint("Petiole", waist, abd, "Root")
joint("Gaster", abd, ferrule, "Petiole")
joint("Sting", ferrule, point, "Gaster")

for s in (-1, 1):
    m = str(s)
    joint("Jaw." + m, P(s * 0.067, 0.432, 0.418), P(s * 0.019, 0.513, 0.299), "Head")
    antenna = [
        P(s * x, d, z)
        for x, d, z in [
            (0.037, 0.424, 0.526),
            (0.143, 0.49, 0.775),
            (0.239, 0.686, 0.745),
            (0.312, 0.855, 0.534),
        ]
    ]
    feelers[s] = antenna
    for i in range(3):
        joint(
            "Flagellum%d." % i + m,
            antenna[i],
            antenna[i + 1],
            "Flagellum%d." % (i - 1) + m if i else "Head",
        )
    for j, row in enumerate(
        [
            [
                (0.09, 0.143, 0.465),
                (0.196, 0.384, 0.347),
                (0.258, 0.588, 0.054),
                (0.281, 0.738, 0.009),
            ],
            [
                (0.121, -0.001, 0.461),
                (0.316, 0.094, 0.39),
                (0.471, 0.199, 0.061),
                (0.542, 0.282, 0.009),
            ],
            [
                (0.081, -0.146, 0.484),
                (0.292, -0.368, 0.443),
                (0.456, -0.572, 0.064),
                (0.518, -0.691, 0.009),
            ],
        ]
    ):
        n = "Leg%d." % j + m
        a, k, h, toe = [P(s * x, d, z) for x, d, z in row]
        legs[n] = (a, k, h, toe)
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, toe, n + ".Lower")
    for fore in (True, False):
        n = ("Forewing." if fore else "Hindwing.") + m
        a = P(0.117 * s, 0.079 if fore else -0.029, 0.642)
        b = P(1.136 * s, -0.661, 1.394) if fore else P(0.84 * s, -0.621, 0.923)
        wings[n] = a, b
        joint(n, a, a.lerp(b, 0.46), "Root")
        joint(n + ".Tip", a.lerp(b, 0.46), b, n)
bpy.ops.object.mode_set(mode="OBJECT")


def bead(p, r, w, mat):
    oval(p, X * r, Y * r, Z * r, mat, w, 9, 6)


def ridge(a, b, r, w, color):
    tube(lambda t: a.lerp(b, t), lambda t: r * (1 - 0.952 * t), w, color, 6, 5)


# Short segmented thorax. Bronze collars are set back under the
# overhangs of three polished black plates and their dorsal hackles.
base = group("Root")
fleece = [chestnut, umber, rust, mink, brass, silt]
for j, (d, z, x, y, h) in enumerate(
    [
        (-0.114, 0.539, 0.136, 0.127, 0.131),
        (0.017, 0.562, 0.174, 0.175, 0.178),
        (0.142, 0.549, 0.146, 0.116, 0.139),
    ]
):
    center = P(0, d, z)
    oval(center, R * x, F * y, Z * h, onyx, base, 24, 16)
    for a in (-0.48, 0.636):
        r = (1 - a * a) ** 0.5
        tube(
            lambda t: center + P(x * r * cos(tau * t), a * y, h * r * sin(tau * t)),
            0.006,
            base,
            bronze,
            29,
            6,
        )
    for i in range(125):
        q = rng.uniform(-1.283, 1.316)
        theta = rng.uniform(-1.94, 1.94)
        out = P(sin(theta) * cos(q), sin(q), cos(theta) * cos(q))
        p = center + P(x * out.dot(R), y * out.dot(F), h * out.z)
        bias = out * rng.uniform(0.013, 0.058) - F * rng.uniform(0.011, 0.067)
        lock(
            p - out * 0.004,
            p + bias,
            0.005,
            out,
            base,
            rng.choice(fleece if i % 3 == 0 else [umber, charcoal, gloss]),
        )
    for s in (-1, 1):
        p = center + R * s * x * 0.868 - Z * 0.024
        oval(
            p, R * 0.042, F * y * 0.762, Z * h * 0.60, front, base, 16, 11, uv(235, 286)
        )
        tube(
            lambda t: p
            + R * s * 0.039
            + P(0, y * 0.635 * cos(t * tau), h * 0.403 * sin(t * tau)),
            0.004,
            base,
            gloss,
            19,
            5,
        )

# Narrow wasp waist, then five stepped turquoise ceramic segments.
tube(
    lambda t: waist.lerp(abd, t),
    lambda t: 0.047 + 0.037 * cos(tau * t) ** 4,
    group("Petiole"),
    lacquer,
    23,
    14,
)
for i in range(4):
    p = waist.lerp(abd, 0.19 + 0.209 * i)
    r = 0.055 + 0.021 * cos((0.19 + 0.209 * i) * tau) ** 4
    tube(
        lambda v: p + R * r * cos(v * tau) + Z * r * sin(v * tau),
        0.0045,
        group("Petiole"),
        bronze,
        18,
        5,
    )

profile_rows = [
    (-0.312, 0.536, 0.079, 0.073),
    (-0.365, 0.555, 0.126, 0.134),
    (-0.458, 0.556, 0.166, 0.169),
    (-0.557, 0.539, 0.179, 0.177),
    (-0.67, 0.505, 0.161, 0.155),
    (-0.783, 0.443, 0.121, 0.124),
    (-0.909, 0.368, 0.067, 0.066),
]


def shell(t, a, offset=0):
    d, z, w, h = profile(profile_rows, t)
    p = P(0, d, z)
    slope = 0.511 * ease((t - 0.216) * 1.38)
    up = Z * cos(slope) - F * sin(slope)
    out = R * cos(a) + up * sin(a)
    return p + R * w * cos(a) + up * h * sin(a) + out * offset


gaster = group("Gaster")
for i in range(6):

    def panel(t, v):
        a = tau * v
        # Curved scale edge, pinched at the center of the back.
        u = (i + t + 0.143 * sin(a * 3) + 0.108 * (t - 1)) / 6
        p = shell(u, a, 0.013 * t**3)
        return p, gaster, uv(382 + 75 * u + 11 * sin(a), 302 + 26 * cos(a) + 11 * u)

    grid(12, 30, panel, glaze if i else back, True)
    tube(lambda v: panel(1, v)[0], 0.0054, gaster, gold if i > 0 else bronze, 31, 6)
    for j in range(8):
        v = (j + 0.27 * (i % 2)) / 8
        shift = rng.uniform(-0.049, 0.049)

        def fault(t):
            return panel(t, v + shift * t + 0.011 * sin(8 * t + j))[0]

        tube(fault, lambda t: 0.0022 * (1 - 0.471 * t), gaster, brass, 10, 4)
        if (i + j) % 3 == 0:
            bead(fault(0.994), 0.007, gaster, gold)
            ridge(
                fault(0.99), fault(0.99) - F * 0.026 + Z * 0.013, 0.006, gaster, bronze
            )
        if i > 0 and j % 2 == 0:
            tube(
                lambda t: panel(
                    0.439 + 0.267 * t,
                    v + 0.439 * shift + 0.068 * t + 0.009 * cos(t * 6),
                )[0],
                0.0014,
                gaster,
                bronze,
                7,
                4,
            )
for i in range(18):
    t = (i + 0.5) / 18
    p = shell(t, pi / 2, 0.005)
    ridge(p, p + P(0, -0.034, 0.023), 0.006, gaster, brass)
# Ringed socket, three fluted ridges and a drawn-out black point.
sting = group("Sting")
shaft = point - ferrule
perp = shaft.cross(R).normalized()


def taper(t):
    return 0.064 * (1 - t) ** 1.49 + 0.002 * (1 - t)


tube(
    lambda t: ferrule.lerp(point, t),
    lambda t: taper(t) + 0.0003,
    sting,
    lacquer,
    27,
    17,
)
for j in range(3):
    t = 0.011 + 0.038 * j
    p = ferrule.lerp(point, t)
    tube(
        lambda v: p + (R * cos(v * tau) + perp * sin(v * tau)) * taper(t),
        0.0056,
        sting,
        brass if j == 0 else onyx,
        23,
        6,
    )
    a = j * tau / 3
    tube(
        lambda u: ferrule.lerp(point, u) + (R * cos(a) + perp * sin(a)) * taper(u),
        lambda t: 0.003 * (1 - 0.927 * t),
        sting,
        plum,
        17,
        5,
    )

# Bent femur, tibial spurs and jointed tarsus. Each toe pair makes
# contact at the same height, including the reversed rear pair.
for n, (a, k, h, toe) in legs.items():
    s = 1 if a.dot(R) > 0 else -1
    out = R * s
    for i, (p, q, part) in enumerate(
        [(a, k, n), (k, h, n + ".Lower"), (h, toe, n + ".Foot")]
    ):
        w = group(part)
        d = (q - p).normalized()
        axis = d.cross(F).normalized()
        up = d.cross(axis)
        r = (0.036, 0.024, 0.012)[i]
        count = 4 if i == 2 else 2
        for j in range(count):
            C = p.lerp(q, j / count)
            D = p.lerp(q, (j + 1) / count)
            width = r * (1 - 0.312 * j / count)
            tube(
                lambda t: C.lerp(D, t),
                lambda t: width * (0.693 + 0.291 * sin(pi * t) + 0.038 * cos(14 * t)),
                w,
                back,
                11,
                9,
                patch(175, 309, 7, 56),
            )
            bead(C, width * 0.907, w, onyx)
            tube(
                lambda t: C + (axis * cos(t * tau) + up * sin(t * tau)) * width * 0.854,
                0.0029,
                w,
                brass,
                11,
                4,
            )
            for side in (-1, 1):
                offset = axis * side * 0.42 + out * 0.676
                ridge(
                    C + offset * width * 0.449,
                    C + offset * width * 1.618 + d * width * 1.716,
                    width * 0.22,
                    w,
                    gold if side > 0 else bronze,
                )
        for j in range(9 if i != 2 else 3):
            u = (j + 1) / 11
            angle = 2.4 * j
            radial = axis * cos(angle) + up * sin(angle)
            p0 = p.lerp(q, u) + radial * r * 0.7
            ridge(
                p0,
                p0 + d * r * 0.82 + radial * rng.uniform(0.011, 0.034),
                0.0035,
                w,
                rng.choice(fleece),
            )
    for side in (-1, 1):
        tip = toe + P(side * 0.016, 0.021 if "Leg2" not in n else -0.021, -0.007)
        tube(
            lambda t: toe.lerp(tip, t) + Z * 0.009 * sin(pi * t),
            lambda t: 0.007 * (1 - 0.825 * t),
            w,
            bronze,
            8,
            5,
        )
        oval(tip, R * 0.0018, F * 0.0018, Z * 0.002, ink, w, 6, 4)

# Directed wing venation runs along the leading edge, divides into
# the radial cells, then joins a fine scalloped trailing margin.
for n, (a, b) in wings.items():
    fore = n.startswith("Fore")
    s = 1 if a.dot(R) > 0 else -1
    normal = (b - a).cross(-F).normalized() * s
    width = (normal.cross((b - a).normalized()) * s - Z * 0.724).normalized()

    def wing(t, v):
        bend = 0.087 if fore else 0.05
        p = a.lerp(b, t) + Z * 0.049 * sin(pi * t)
        span = (
            (0.144 if fore else 0.103)
            * max(0, sin(pi * t)) ** 0.68
            * (0.676 + 0.691 * t)
        )
        q = 0.038 * cos(t * 31) * v
        p += width * (span * (2 * v - 1 + q) - bend * sin(t * pi))
        p += normal * sin(pi * v) * sin(pi * t) * (0.031 + 0.009 * sin(t * 23))
        w = mix(n, n + ".Tip", ease((t - 0.293) / 0.363))
        return p, w, uv(411 + 109 * t + 31 * v, 163 - 91 * t + 22 * v)

    grid(43, 15, wing, membrane, s > 0)
    bead(a, 0.034, group(n), brass)

    def vein(u0, v0, u1, v1, bow, r, mat):
        def trace(t):
            return wing(u0 + (u1 - u0) * t, v0 + (v1 - v0) * t + bow * sin(t * pi))

        steps = max(5, int(42 * (u1 - u0)))
        tube(
            lambda t: trace(t)[0],
            lambda t: r * (1 - 0.61 * t),
            lambda t: trace(t)[1],
            mat,
            steps,
            5,
        )

    for j, (v, r) in enumerate([(0, 0.012), (0.31, 0.007), (0.58, 0.006), (1, 0.006)]):
        vein(0, v, 1, v, 0.064 * sin(j * pi), r, brass if j in (0, 3) else bronze)
    for j in range(7):
        t = 0.056 + j * 0.118
        for k, (v0, v1) in enumerate([(0, 0.31), (0.31, 0.58), (0.58, 1)]):
            off = 0.048 * ((k + j) % 2)
            far = min(0.989, t + off + 0.063 + 0.013 * cos(j))
            vein(
                t + off,
                v0,
                far,
                v1,
                0.074 * sin(j + k),
                0.0027,
                gold if j % 3 else bronze,
            )
            p, w, _ = wing(t + off, v0)
            bead(p, 0.0044, w, brass)
    vein(0.03, 0.58, 0.62, 0.87, 0.031, 0.0039, gold)
    vein(0.031, 0.31, 0.37, 0.024, 0.094, 0.0047, brass)

# Glossy paired eyes with a darker outer ring and a sparse array of
# hexagonal facets. The gold clypeus tapers to a pair of hooked jaws.
skull = group("Head")
oval(
    P(0, 0.323, 0.481),
    R * 0.14,
    F * 0.132,
    Z * 0.142,
    front,
    skull,
    27,
    17,
    uv(172, 316),
)
oval(P(0, 0.403, 0.467), R * 0.098, F * 0.066, Z * 0.108, bronze, skull, 19, 14)
oval(
    P(0, 0.447, 0.474),
    R * 0.061,
    F * 0.031,
    Z * 0.086,
    front,
    skull,
    17,
    12,
    uv(141, 331),
)
for s in (-1, 1):
    m = str(s)
    out = (R * s + F * 0.571).normalized()
    span = (F - R * s * 0.571).normalized()
    z = (Z - span * 0.356).normalized()
    x = (span + Z * 0.356).normalized()
    p = P(0.102 * s, 0.375, 0.491)
    oval(p, x * 0.102, out * 0.066, z * 0.124, onyx, skull, 23, 14)
    tube(
        lambda t: p + x * 0.094 * cos(tau * t) + z * 0.115 * sin(tau * t) + out * 0.027,
        0.007,
        skull,
        brass,
        31,
        6,
    )
    p += out * 0.019

    def eye(u, v):
        theta = v * tau
        a = u * pi * 0.501
        d = out * cos(a) + x * sin(a) * cos(theta) + z * sin(a) * sin(theta)
        return p + out * 0.067 * d.dot(out) + x * 0.092 * d.dot(x) + z * 0.11 * d.dot(z)

    oval(p, x * 0.092, out * 0.067, z * 0.11, plum, skull, 28, 19)
    for j in range(6):
        count = (j + 1) * 6
        for k in range(count):
            u = (j + 1) * 0.132
            v = k / count + 0.031 * j
            if sin(v * tau) < -0.313 and j % 2:
                continue
            pt = eye(u, v)
            d = (pt - p).normalized()
            a = d.cross(Z).normalized()
            b = d.cross(a)

            def facet(t, q):
                return (
                    pt
                    + d * 0.0012
                    + (a * cos(tau * q) + b * sin(tau * q)) * 0.0076 * t,
                    skull,
                    (t, q),
                )

            grid(1, 6, facet, lilac if sin(v * tau) > 0.456 else onyx, True)
    bead(eye(0.32, 0.225), 0.0084, skull, shine)
    bead(eye(0.38, 0.19), 0.0042, skull, ivory)
    tube(
        lambda t: P(
            s * (0.02 + 0.033 * sin(pi * t)),
            0.466 + 0.009 * sin(pi * t),
            0.539 - 0.151 * t,
        ),
        0.005,
        skull,
        brass,
        16,
        6,
    )
    for i in range(3):
        bead(P(0.014 * s, 0.476, 0.519 - i * 0.025), 0.0058, skull, ink)
    w = group("Jaw." + m)
    mandible = [
        P(0.058 * s, 0.423, 0.427),
        P(0.064 * s, 0.451, 0.39),
        P(0.043 * s, 0.48, 0.33),
        P(0.008 * s, 0.514, 0.273),
    ]
    tube(
        lambda t: path(mandible, t),
        lambda t: 0.032 * (1 - 0.935 * t),
        w,
        lacquer,
        21,
        9,
    )
    tube(
        lambda t: path(mandible, t) + out * 0.022 * (1 - t),
        lambda t: 0.007 * (1 - 0.918 * t),
        w,
        brass,
        16,
        5,
    )
    for j in range(3):
        p = path(mandible, 0.347 + 0.14 * j)
        ridge(p, p + P(-0.029 * s, 0.013, -0.017), 0.008, w, bronze)

    # Long articulated flagella with alternating ochre collars.
    points = feelers[s]
    for i in range(3):
        w = group("Flagellum%d." % i + m)
        for j in range(4):
            u = i + j / 4
            p = smooth(points, u)
            r = 0.017 * (1 - 0.223 * u)
            tube(
                lambda t: smooth(points, u + t * 0.25),
                lambda t: r * (0.762 + 0.251 * sin(pi * t)),
                w,
                onyx,
                9,
                7,
            )
            bead(p, 0.873 * r, w, brass if j % 2 else bronze)
    for j in range(131):
        q = rng.uniform(0.116, 1.872)
        a = rng.uniform(1.288, 3.124)
        d = P(s * sin(q) * sin(a), sin(q) * cos(a), cos(q))
        pt = P(0, 0.323, 0.481) + d * 0.136
        lock(
            pt - d * 0.004,
            pt + d * rng.uniform(0.016, 0.05) - F * 0.023,
            0.005,
            d,
            skull,
            rng.choice(fleece),
        )
for j in range(3):
    bead(P(0.026 * (j - 1), 0.379, 0.615 - 0.009 * (j % 2)), 0.011, skull, lacquer)

# Coarse amber pile around the collar, shorter hairs on the cheeks
# and a raised tuft behind the three ocelli.
for j in range(287):
    a = rng.uniform(-2.18, 2.18)
    side = R * sin(a) + Z * cos(a)
    depth = rng.uniform(-0.146, 0.16)
    p = P(0, depth, 0.551) + side * (0.174 - 0.028 * abs(depth / 0.16))
    length = rng.uniform(0.026, 0.087)
    lock(
        p - side * 0.008,
        p + side * length - F * 0.039,
        0.006,
        side,
        base,
        rng.choice(fleece if j % 2 else [bronze, umber, ink]),
    )
for j in range(194):
    a = rng.uniform(-2.78, 2.78)
    side = R * sin(a) + Z * cos(a)
    p = P(0, rng.uniform(0.234, 0.312), 0.486) + side * 0.136
    q = p + side * rng.uniform(0.011, 0.067) - F * 0.063
    lock(p - side * 0.007, q, 0.005, side, skull, rng.choice(fleece))
    if j % 3 == 0:
        tube(
            lambda t: p.lerp(q, t) + side * 0.014 * sin(t * pi),
            lambda t: 0.0021 * (1 - 0.956 * t),
            skull,
            rng.choice(fleece),
            6,
            4,
        )
for j in range(66):
    x = rng.uniform(-0.069, 0.069)
    p = P(x, rng.uniform(0.265, 0.31), 0.608 - 0.447 * abs(x))
    ridge(
        p,
        p + P(0.441 * x, -0.045, rng.uniform(0.063, 0.129)),
        0.0039,
        skull,
        rng.choice(fleece),
    )
for s in (-1, 1):
    tip = feelers[s][-1]
    ridge(
        tip,
        tip + P(0.006 * s, 0.014, -0.038),
        0.005,
        group("Flagellum2." + str(s)),
        onyx,
    )
mesh = bpy.data.meshes.new("Crazed turquoise and gilt")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Glaze Needle · Cinderward", mesh)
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
actor.modifiers.new("Dart and recover", "ARMATURE").object = rig


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    run = float(name == "Move")
    breath = idle * sin(2 * p)
    glance = beat("Idle", 0.135, 0.304, 0.417, 0.701)
    inspect = beat("Idle", 0.511, 0.712, 0.807, 0.971)
    ready = beat("Attack", 0, 0.079, 0.087, 7 / 58)
    hover = beat("Attack", 7 / 58, 16 / 58, 41 / 58, 51 / 58)
    tuck = beat("Attack", 9 / 58, 19 / 58, 37 / 58, 49 / 58)
    cock = beat("Attack", 14 / 58, 24 / 58, 34 / 58, 45 / 58)
    thrust = beat("Attack", 25 / 58, 34 / 58, 34 / 58, 46 / 58)
    brake = beat("Attack", 34 / 58, 39 / 58, 41 / 58, 50 / 58)
    land = beat("Attack", 51 / 58, 0.921, 0.94, 1)
    snap = beat("Hit", 0, 0.157, 0.224, 0.726)
    shake = beat("Hit", 0.261, 0.543, 0.618, 0.995)
    fan = beat("Victory", 0.029, 0.228, 0.734, 0.952)
    raise_tail = beat("Victory", 0.175, 0.497, 0.729, 0.969)
    survey = beat("Victory", 0.598, 0.951)
    kneel = beat("Yield", 0.034, 0.632)
    hide = beat("Yield", 0.369, 0.946)

    # Rise vertically while the spurs retract. The stroke stays on
    # the centre line as the gaster rotates underneath the thorax.
    pitch = (
        0.012 * breath
        + 0.102 * run
        - 0.142 * tuck
        - 0.132 * cock
        - 0.627 * thrust
        + 0.049 * brake
        - 0.117 * snap
        + 0.066 * shake
        + 0.24 * raise_tail
        + 0.135 * kneel
    )
    rot = Q(R, pitch) @ Q(
        F, 0.028 * glance + 0.114 * run * sin(p) + 0.083 * snap - 0.032 * survey
    )
    travel = P(
        0.059 * run * sin(p),
        1.522 * thrust - 0.091 * cock + 0.066 * brake,
        0.874 * hover + 0.164 * thrust + run * (0.454 + 0.044 * sin(4 * p)),
    )
    shift = P(
        -0.038 * snap + 0.022 * shake,
        0.012 * breath - 0.023 * ready + 0.032 * land - 0.053 * snap,
        0.009 * breath - 0.043 * ready - 0.034 * land - 0.029 * shake - 0.112 * kneel,
    )
    key("Root", rot, travel + shift)
    key(
        "Head",
        Q(
            Z,
            0.284 * glance
            - 0.286 * inspect
            + 0.043 * run * sin(p)
            - 0.198 * snap
            + 0.313 * survey
            + 0.219 * hide,
        )
        @ Q(
            R,
            0.21 * inspect
            - 0.099 * run
            + 0.123 * tuck
            + 0.504 * thrust
            + 0.149 * brake
            - 0.157 * snap
            - 0.372 * raise_tail
            + 0.271 * hide,
        )
        @ Q(F, 0.092 * glance - 0.193 * shake),
    )
    key(
        "Petiole",
        Q(
            R,
            0.011 * breath
            - 0.164 * run
            - 0.428 * cock
            - 0.387 * thrust
            + 0.179 * brake
            + 0.169 * snap
            + 0.243 * raise_tail
            + 0.118 * kneel,
        )
        @ Q(Z, 0.037 * glance + 0.067 * run * cos(p) + 0.201 * snap - 0.119 * survey),
    )
    key(
        "Gaster",
        Q(
            R,
            0.009 * breath
            - 0.11 * run
            - 0.286 * cock
            - 0.086 * thrust
            + 0.193 * brake
            - 0.053 * shake
            + 0.221 * raise_tail
            + 0.017 * kneel,
        )
        @ Q(Z, 0.153 * shake + 0.107 * raise_tail * sin(p * 2)),
    )
    key(
        "Sting",
        Q(
            R,
            0.011 * breath
            - 0.156 * run
            - 0.406 * cock
            - 0.128 * thrust
            + 0.17 * brake
            + 0.221 * snap
            + 0.174 * raise_tail
            - 0.10 * kneel,
        ),
    )
    for s in (-1, 1):
        m = str(s)
        key(
            "Jaw." + m,
            Q(
                Z,
                s
                * (
                    0.09 * inspect
                    + 0.149 * tuck
                    + 0.241 * thrust
                    + 0.307 * snap
                    + 0.296 * fan * (0.61 + 0.39 * sin(4 * p))
                ),
            ),
        )
        for j in range(3):
            flick = 0.081 * idle * sin(p * 3 - 0.688 * j + s) + 0.064 * run * cos(
                p * 4 - 0.551 * j
            )
            pitch = (
                flick
                - 0.124 * glance
                + 0.108 * inspect
                - 0.183 * run
                - 0.211 * tuck
                - 0.133 * thrust
                + 0.216 * brake
                - 0.236 * snap
                + 0.164 * shake
                - 0.147 * fan
                + 0.099 * hide
            )
            key(
                "Flagellum%d." % j + m,
                Q(R, pitch)
                @ Q(
                    Z,
                    s
                    * (
                        0.106 * inspect
                        + 0.184 * run
                        + 0.08 * tuck
                        - 0.15 * snap
                        + 0.14 * fan
                        - 0.149 * hide
                    ),
                ),
            )
    # Fore and rear pairs have different phase and sweep. Flex at
    # the distal joint follows the heavier leading edge of each wing.
    for n, (a, b) in wings.items():
        s = 1 if a.dot(R) > 0 else -1
        fore = n.startswith("Fore")
        stage = p * (4 if run else 8 if name == "Attack" else 6) - (
            0 if fore else 0.653
        )
        wave = sin(stage)
        drive = (
            run
            + hover
            + 0.233 * ready
            + 0.32 * land
            + 0.473 * snap
            + 0.281 * shake
            + 0.721 * fan
        )
        fold = hide + 0.23 * kneel
        flap = (
            0.059 * breath
            + 0.031 * idle * sin(6 * p)
            + drive * (wave * 0.644 - (0.31 if fore else 0.113))
            + 0.189 * snap
            + 0.214 * fan
            - (0.283 if fore else 0.131) * fold
        )
        sweep = (
            -0.062 * glance - 0.27 * drive + 0.076 * drive * cos(stage) + 0.413 * fold
        )
        hinge = Q(F, s * flap) @ Q(Z, s * sweep)
        key(n, rot.inverted() @ hinge)
        key(
            n + ".Tip",
            Q(F, s * (0.044 * breath - 0.18 * drive * cos(stage) - 0.139 * fold)),
        )
    for n, (a, k, h, toe) in legs.items():
        s = 1 if a.dot(R) > 0 else -1
        i = int(n[3])
        lift = 0.726 * run + tuck
        yaw = 0.042 * run * sin(p * 2 + s * 0.52)
        held = P(
            s * (0.128 + 0.026 * i), (0.152, 0.01, -0.201)[i], (0.319, 0.29, 0.284)[i]
        )
        fixed = root + rot.inverted() @ (h - root - shift)
        goal = fixed.lerp(held, lift)
        inward = P(0.015 * s, -0.086 if i < 2 else 0.089, 0.015)
        flex = (toe - h).rotation_difference(inward)
        heading = rot.inverted().slerp(flex, lift) @ Q(Z, yaw)

        def solve(part, q):
            key(part, q @ heading if part.endswith(".Foot") else q)

        plant(legs, solve, n, goal - h)


bake(rig, (78, 28, 58, 17, 62, 48), pose)
