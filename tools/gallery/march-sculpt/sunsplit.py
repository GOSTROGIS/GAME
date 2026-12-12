"""Sunsplit Glider. Run on the restored Salt Waste Frontier blend at 24 fps."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.find_armature().data.bones) == 5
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


F = Q(Z, 0.742) @ (-Y)
R = Q(Z, 0.742) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Salt Waste Frontier", folder / "march-concepts/sunsplit_glider.webp")
back = paint(
    "Flecked mantle", folder / "march-back-paintings/sunsplit_glider-rear.webp"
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


gold = material("Satin gold", (0.638, 0.321, 0.098))
nacre = material("Nacre", (0.674, 0.554, 0.362))
ash = material("Dune silver", (0.422, 0.414, 0.423))
shale = material("Iron", (0.212, 0.161, 0.13))
for m in (gold, nacre, ash, shale):
    m.metallic = 0.719
    m.roughness = 0.31


def glitter(name, light, strength):
    m = material(name, light)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*light, 1)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Base Color"].default_value = (*light, 1)
    b.inputs["Roughness"].default_value = 0.219
    return m


sun = glitter("Verge", (0.981, 0.654, 0.219), 1.407)
flare = glitter("Noon", (0.967, 0.853, 0.521), 3.359)
sides = (-1, 1)
pivot = P(0, -0.073, 1.026)
shoulder = P(0, 0.371, 1.107)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = pivot
bones["Root"].tail = shoulder


def joint(n, a, b, parent):
    bn = bones.new(n)
    bn.head = a
    bn.tail = b
    bn.parent = bones[parent]


joint("Head", shoulder, P(0, 0.842, 1.191), "Root")
joint("Jaw", P(0, 0.712, 1.029), P(0, 0.911, 1.082), "Head")
tail = [
    P(x, d, z)
    for x, d, z in [
        (0, -0.781, 0.811),
        (0.036, -1.048, 0.699),
        (0.088, -1.309, 0.549),
        (0.199, -1.586, 0.412),
        (0.184, -1.883, 0.313),
        (0.057, -2.077, 0.233),
        (-0.243, -2.247, 0.176),
    ]
]
for i, (a, b) in enumerate(zip(tail, tail[1:])):
    joint(f"Tail.{i}", a, b, "Root" if not i else f"Tail.{i-1}")
for s in sides:
    joint(f"Lid.{s}", P(0.168 * s, 0.673, 1.287), P(0.225 * s, 0.699, 1.319), "Head")
    joint(f"Gill.{s}", P(0.117 * s, 0.381, 0.982), P(0.145 * s, 0.068, 0.903), "Root")
    joint(
        f"Shoulder.{s}", P(0.159 * s, 0.019, 1.011), P(0.571 * s, 0.019, 1.021), "Root"
    )
    joint(
        f"Span.{s}",
        P(0.571 * s, 0.019, 1.021),
        P(1.043 * s, 0.01, 1.129),
        f"Shoulder.{s}",
    )
    joint(f"Tip.{s}", P(1.043 * s, 0.01, 1.129), P(1.446 * s, 0.341, 1.49), f"Span.{s}")
    joint(
        f"Skirt.{s}",
        P(0.221 * s, -0.364, 0.941),
        P(0.368 * s, -0.881, 0.686),
        f"Shoulder.{s}",
    )
bpy.ops.object.mode_set(mode="OBJECT")
head = group("Head")
body = group("Root")
jaw = group("Jaw")
# Each chord starts on the thick round nose and leading edge,
# thinning to a translucent-looking, scalloped trailing margin.
ribs = [
    # fore, aft, fore height, aft height, ridge, upper width, lower width
    (0.919, -1.004, 1.176, 0.731, 0.069, 0.188, 0.168),
    (0.841, -0.962, 1.151, 0.699, 0.06, 0.166, 0.132),
    (0.633, -0.859, 1.107, 0.714, 0.049, 0.103, 0.069),
    (0.476, -0.718, 1.054, 0.777, 0.024, 0.063, 0.037),
    (0.384, -0.653, 1.082, 0.826, 0.018, 0.046, 0.029),
    (0.351, -0.596, 1.16, 0.874, 0.002, 0.041, 0.026),
    (0.368, -0.543, 1.273, 0.907, -0.005, 0.033, 0.023),
    (0.413, -0.584, 1.415, 0.879, -0.014, 0.022, 0.019),
    (0.493, -0.731, 1.557, 0.709, 0, 0.009, 0.008),
]


def blend_weights(a, b, t):
    entries = {}
    for x, y in ((a, 1 - t), (b, t)):
        for n, w in x:
            entries[n] = entries.get(n, 0) + y * w
    return tuple((n, w) for n, w in entries.items() if w > 0.00001)


def membrane(s, u, v, top=True):
    fore, aft, high, low, ridge, upper, lower = profile(ribs, u)
    wave = 1 - cos(tau * u * 14)
    bend = sin(pi * u) ** 0.66
    x = u * (1.471 - 0.151 * v - 0.246 * u**5 * sin(pi * v) ** 0.639)
    y = fore + (aft - fore) * v + 0.008 * wave * bend * v**7
    z = (
        high
        + (low - high) * v
        + ridge * sin(v * pi)
        + 0.061 * bend * sin(v * pi)
        - 0.014 * wave * v**4 * bend
    )
    r = (upper if top else -lower) * sin(pi * v**0.803) ** 0.581
    z += (
        r * (1 - 0.35 * v)
        + 0.004 * sin(51 * u + v * 5) * bend
        + 0.006 * sin(97 * u + 3 * v) * v * bend
    )
    if u < 0.459:
        core = mix("Root", "Head", ease((y - 0.146) / 0.337))
        if y < -0.698:
            core = mix("Root", "Tail.0", ease((-0.698 - y) / 0.321))
        if not top and y > 0.691:
            core = blend_weights(
                core,
                jaw,
                ease((y - 0.691) / 0.19)
                * ease((0.183 - u) / 0.084)
                * sin(pi * min(1, v / 0.152)),
            )
        w = blend_weights(core, group(f"Shoulder.{s}"), ease((u - 0.154) / 0.15))
    else:
        w = group(f"Span.{s}")
    if 0.319 < u < 0.592:
        w = mix(f"Shoulder.{s}", f"Span.{s}", ease((u - 0.319) / 0.171))
    if u > 0.592:
        w = mix(f"Span.{s}", f"Tip.{s}", ease((u - 0.598) / 0.214))
    hem = (
        ease((v - 0.52) / 0.34) * ease((0.593 - u) / 0.241) * ease((u - 0.093) / 0.105)
    )
    if hem:
        w = blend_weights(w, group(f"Skirt.{s}"), hem * 0.849)
    if top:
        tx = 312 + s * u * (241 - 52 * v - 34 * sin(pi * v))
        ty = (
            83
            + 221 * v
            + 39 * sin(pi * u) * (0.92 - v)
            - 54 * u * v
            - 42 * u**4 * (1 - v)
        )
        coords = uv(tx, ty)
    else:
        coords = uv(225 + 96 * u - 42 * v, 196 + 62 * v + 14 * sin(4 * u))
    return P(x * s, y, z), w, coords


# The two halves meet over a chevron ridge. Use broad painted patches
# for the saddle and the reverse, plus real pinstriped ray supports.
for s in sides:
    for top in (True, False):
        grid(
            87,
            61,
            lambda u, v: membrane(s, u, v, top),
            back if top else front,
            (s > 0) == top,
        )

    def wingtip(t, v):
        a, w, uv = membrane(s, 1, v)
        b = membrane(s, 1, v, False)[0]
        return a.lerp(b, t), w, uv

    grid(3, 61, wingtip, back, s > 0)
    for edge in (0, 1):
        tube(
            lambda t: membrane(s, t, edge)[0],
            lambda t: 0.006 * (1 - 0.381 * t),
            lambda t: membrane(s, t, edge)[1],
            mink if edge else silt,
            87,
            5,
        )
    for i in range(1, 24):
        u = (i + 0.118) / 24

        def rib(v):
            a = 0.632 * u + 0.368 * u * v + 0.02 * sin(v * pi) * sin(5 * u)
            return membrane(s, a, 0.074 + 0.926 * v, False)

        tube(
            lambda t: rib(t)[0],
            lambda t: 0.0042 * (1 - 0.699 * t) * sin(pi * t) ** 0.43,
            lambda t: rib(t)[1],
            rust if i % 3 else silt,
            27,
            4,
        )
        if i % 2:
            tube(
                lambda v: membrane(s, u * (0.801 + 0.199 * v), v)[0],
                0.0023,
                lambda v: membrane(s, u * (0.801 + 0.199 * v), v)[1],
                chestnut,
                20,
                3,
            )
    for i in range(16):
        v = (i + 0.73) / 17
        p, w, _ = membrane(s, 0.018, v)
        q = membrane(s, 0.064, v + 0.029)[0]
        tube(
            lambda t: p.lerp(q, t) + Z * 0.007 * sin(pi * t),
            lambda t: 0.016 * (1 - 0.948 * t),
            w,
            mink,
            7,
            5,
        )


# Faceted mica flecks. A handful are hinged above the brightest
# patches so their glints can advance from the eyes to each wingtip.
def chip(p, a, b, h, w, m):
    def row(t, v):
        scale = 1 - 0.943 * t
        return p + (a * cos(v * tau) + b * sin(v * tau)) * scale + h * t, w, (t, v)

    grid(1, 5, row, m)


highlights = []
for s in sides:
    for i in range(531):
        u = rng.uniform(0.075, 0.994)
        v = rng.uniform(0.042, 0.953)
        p, w, _ = membrane(s, u, v)
        a = (membrane(s, u + 0.001, v)[0] - p).normalized()
        b = (membrane(s, u, v + 0.001)[0] - p).normalized()
        h = s * a.cross(b).normalized()
        size = rng.uniform(0.003, 0.019) * (1.721 if i % 7 == 0 else 1)
        chip(
            p + h * 0.003,
            a * size,
            b * size * rng.uniform(0.52, 1.8),
            h * 0.004,
            w,
            rng.choice([ash, shale, gold, nacre, gold, sun if i % 5 == 0 else ash]),
        )
    for i, (u, v) in enumerate(
        [
            (0.304, 0.208),
            (0.319, 0.357),
            (0.499, 0.313),
            (0.526, 0.551),
            (0.593, 0.231),
            (0.831, 0.464),
            (0.883, 0.244),
            (0.931, 0.578),
        ]
    ):
        p, w, _ = membrane(s, u, v)
        highlights.append((s, i, p, max(w, key=lambda x: x[1])[0]))
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for s, i, p, n in highlights:
    joint(f"Flash.{s}.{i}", p, p + Z * 0.041, n)
bpy.ops.object.mode_set(mode="OBJECT")
for s, i, p, n in highlights:
    w = group(f"Flash.{s}.{i}")
    chip(p + Z * 0.006, R * 0.014, -F * 0.012, Z * 0.005, w, flare)
    for j in range(4):
        d = Q(Z, j * pi * 0.5 - 0.41) @ R
        tube(
            lambda t: p + Z * 0.009 + d * t * (0.028 if j % 2 else 0.044),
            lambda t: 0.0064 * (1 - 0.977 * t),
            w,
            sun,
            5,
            4,
        )


# Raised eyes, paired nostrils, narrow upturned lips and a long
# intake split beneath each shoulder. Avoid a mammal's face.
def node(p, r, w, m):
    oval(p, R * r, F * r, Z * r, m, w, 12, 8)


for s in sides:
    side = R * s
    gaze = (side * 0.718 + F * 0.696).normalized()
    tangent = (F * 0.718 - side * 0.696).normalized()
    p = membrane(s, 0.123, 0.109)[0]
    eye = p + Z * 0.023
    oval(
        p - Z * 0.009,
        side * 0.081,
        F * 0.102,
        Z * 0.079,
        front,
        head,
        23,
        14,
        uv(385, 138),
    )
    oval(
        eye + gaze * 0.031, tangent * 0.052, gaze * 0.04, Z * 0.047, umber, head, 24, 13
    )
    oval(
        eye + gaze * 0.041,
        tangent * 0.043,
        gaze * 0.037,
        Z * 0.042,
        honey,
        head,
        24,
        16,
    )
    oval(
        eye + gaze * 0.056, tangent * 0.032, gaze * 0.027, Z * 0.038, jet, head, 24, 16
    )
    node(eye + gaze * 0.078 + tangent * 0.01 + Z * 0.014, 0.007, head, shine)
    node(eye + gaze * 0.075 + tangent * 0.018 + Z * 0.007, 0.0029, head, nacre)
    for j in [-1, 1]:

        def lid(t):
            return (
                eye
                + gaze * (0.042 + 0.014 * sin(pi * t))
                + tangent * 0.052 * cos(pi * t)
                + Z * j * 0.046 * sin(pi * t)
            )

        tube(
            lid,
            0.0058,
            group(f"Lid.{s}") if j > 0 else head,
            mink if j < 0 else silt,
            16,
            5,
        )
    # Curled nasal flanges around the paired inlets.
    outer = P(0.102 * s, 0.871, 1.153)
    oval(outer, side * 0.048, F * 0.075, Z * 0.064, front, head, 22, 13, uv(447, 132))
    oval(
        outer + F * 0.054 - Z * 0.026,
        side * 0.014,
        F * 0.024,
        Z * 0.042,
        ink,
        head,
        17,
        10,
    )
    tube(
        lambda t: outer
        + side * 0.016 * cos(t * tau)
        + Z * (0.041 * sin(t * tau) - 0.026)
        + F * 0.062,
        0.0057,
        head,
        chestnut,
        19,
        6,
    )

    def ridge(t):
        return path(
            [
                outer + F * 0.038 + Z * 0.043,
                outer + Z * 0.058 + side * 0.016,
                p + Z * 0.006 + F * 0.067,
                p + Z * 0.022,
                p - F * 0.082,
                membrane(s, 0.216, 0.221)[0],
            ],
            t,
        )

    tube(
        ridge,
        lambda t: 0.019 * (1 - 0.592 * t),
        head,
        front,
        24,
        7,
        patch(434, 118, 9, 12),
    )

    def lip(t):
        return path(
            [
                P(0, 0.923, 1.126),
                P(0.048 * s, 0.916, 1.121),
                P(0.082 * s, 0.887, 1.082),
                P(0.113 * s, 0.836, 1.056),
                P(0.153 * s, 0.779, 1.041),
            ],
            t,
        )

    tube(lip, lambda t: 0.006 + 0.011 * sin(pi * t), head, ink, 27, 7)
    tube(lambda t: lip(t) + Z * 0.014 + F * 0.006, 0.009, head, mink, 24, 6)
    tube(lambda t: lip(t) - Z * 0.014 + F * 0.003, 0.011, jaw, silt, 24, 6)
    for j in range(7):
        y = 0.251 + 0.045 * j

        def vent(t):
            u = 0.024 + 0.119 * t
            v = y + 0.041 * sin(t * pi) + 0.053 * t
            return membrane(s, u, v, False)[0]

        tube(
            lambda t: vent(t) - Z * 0.003,
            lambda t: 0.017 * sin(pi * t) ** 0.498,
            group(f"Gill.{s}"),
            ink,
            19,
            6,
        )
        tube(
            lambda t: vent(t) + F * 0.014 - Z * 0.006,
            lambda t: 0.017 * sin(pi * t) ** 0.498,
            group(f"Gill.{s}"),
            mink,
            19,
            6,
        )
        tube(
            lambda t: vent(t) - F * 0.009 - Z * 0.009,
            lambda t: 0.012 * sin(pi * t) ** 0.563,
            group(f"Gill.{s}"),
            silt,
            19,
            5,
        )

    # Swept trailing leaflets and bronzed edge line.
    def lobe(t, v):
        p = membrane(s, 0.094 + 0.15 * v, 0.737 + 0.178 * t)[0]
        return (
            p
            + P(
                0.079 * s * t,
                -0.281 * t * (1 - v * 0.712),
                -0.114 * t - 0.063 * sin(pi * v),
            ),
            group(f"Skirt.{s}"),
            uv(264 + 43 * v, 281 + 41 * t),
        )

    grid(13, 14, lobe, front, s < 0)
    tube(lambda t: lobe(1, t)[0], 0.0041, group(f"Skirt.{s}"), mink, 14, 4)


# Six tapering vertebrae carry alternating streamers. Each fork
# follows the local tangent to keep its seam over the tail.
def wt(t):
    r = 6 * t
    i = min(4, max(0, int(r - 0.5)))
    return mix(f"Tail.{i}", f"Tail.{i+1}", ease((r - i - 0.644) / 0.712))


node(tail[0], 0.057, body, chestnut)
tube(
    lambda t: path(tail, t),
    lambda t: 0.058 * (1 - 0.994 * t**0.691),
    wt,
    back,
    62,
    15,
    patch(296, 308, 7, 174),
)
for s in sides:
    tube(
        lambda t: path(tail, t) + R * 0.054 * s * (1 - 0.999 * t**0.694),
        lambda t: 0.0071 * (1 - 0.95 * t),
        wt,
        gold,
        43,
        5,
    )
for i, (u, length, width, s) in enumerate(
    [
        (0.051, 0.296, 0.117, -1),
        (0.19, 0.328, 0.213, 1),
        (0.376, 0.336, 0.178, -1),
        (0.572, 0.297, 0.145, 1),
    ]
):

    def streamer(t, v):
        x = u + length * t
        p = path(tail, x)
        d = (path(tail, x + 0.001) - p).normalized()
        side = d.cross(Z).normalized() * s
        p += side * (0.006 + v * width * sin(pi * t) ** 0.795)
        p += Z * (0.013 * sin(pi * v) * sin(2 * pi * t) + 0.06 * v * t)
        return p, wt(x), uv(174 + 34 * v, 367 + 21 * t)

    grid(21, 9, streamer, front, s < 0)
    tube(lambda t: streamer(t, 1)[0], 0.0036, lambda t: streamer(t, 1)[1], mink, 22, 4)
    for j in range(9):
        a = 0.071 + 0.092 * j
        tube(
            lambda t: streamer(a + 0.141 * t, t)[0],
            0.0027,
            lambda t: streamer(a + 0.141 * t, t)[1],
            silt,
            5,
            4,
        )
mesh = bpy.data.meshes.new("Mica and membrane")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Sunsplit Glider · Salt Waste Frontier", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = materials[i] not in (ash, gold, shale, nacre, sun, flare)
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Dune skim", "ARMATURE").object = rig

counts = dict(
    zip(
        ("Idle", "Move", "Attack", "Hit", "Victory", "Yield"), (110, 38, 66, 18, 76, 62)
    )
)


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    move = name == "Move"
    turn = move * sin(p)
    breathe = idle * sin(p)
    float_ = 1 if idle or move else (1 - cos(p)) * 0.5
    scan = beat("Idle", 0.111, 0.219, 0.344, 0.581) - beat(
        "Idle", 0.622, 0.748, 0.824, 0.956
    )
    bank = beat("Attack", 0.031, 0.299, 0.382, 0.563)
    arc = beat("Attack", 0.131, 0.329, 0.433, 0.582)
    skim = beat("Attack", 0.337, 39 / 66, 39 / 66, 0.846)
    exit_turn = beat("Attack", 0.607, 0.763, 0.797, 0.987)
    toss = beat("Hit", 0, 0.216, 0.291, 0.733)
    right = beat("Hit", 0.232, 0.657, 0.685, 0.997)
    soar = beat("Victory", 0.038, 0.297, 0.424, 0.69)
    wheel = beat("Victory", 0.239, 0.579, 0.604, 0.851)
    crest = beat("Victory", 0.562, 0.891)
    buckle = beat("Yield", 0, 0.21, 0.241, 0.617)
    settle = beat("Yield", 0.183, 0.879)
    sink = beat("Yield", 0.489, 0.996)
    # A ray glides without wingbeats. The attack glints appear while
    # banked across the light, then it levels and skims the slope.
    yaw = (
        0.067 * breathe
        + 0.146 * turn
        - 0.398 * bank
        + 0.289 * exit_turn
        + 0.286 * toss
        - 0.147 * right
        + 0.56 * soar
        - 0.477 * wheel
        + 0.173 * crest
        - 0.365 * settle
    )
    pitch = (
        0.029 * breathe
        + 0.028 * move * sin(2 * p)
        + 0.062 * move
        - 0.11 * bank
        + 0.218 * skim
        + 0.061 * exit_turn
        - 0.169 * toss
        + 0.144 * right
        - 0.135 * soar
        + 0.186 * wheel
        - 0.044 * crest
        - 0.119 * buckle
        + 0.248 * settle
    )
    roll = (
        0.084 * scan
        + 0.249 * turn
        + 0.619 * bank
        - 0.469 * exit_turn
        - 0.498 * toss
        + 0.197 * right
        + 0.529 * soar
        - 0.691 * wheel
        + 0.101 * crest
        + 0.579 * buckle
        - 0.147 * settle
    )
    shift = P(
        0.086 * breathe
        + 0.105 * turn
        - 0.319 * arc
        + 0.311 * exit_turn
        + 0.149 * toss
        - 0.226 * soar
        + 0.185 * wheel
        - 0.131 * settle,
        0.033 * move * sin(2 * p)
        - 0.146 * bank
        + 1.018 * skim
        + 0.084 * exit_turn
        - 0.244 * toss
        + 0.038 * right
        + 0.189 * wheel
        - 0.141 * settle,
        0.177 * idle
        + 0.058 * breathe
        + 0.117 * move
        + 0.049 * move * sin(p)
        + 0.362 * bank
        + 0.023 * beat("Attack", 0, 0.055, 0.073, 0.188)
        + 0.058 * beat("Yield", 0, 0.061, 0.105, 0.241)
        - 0.304 * skim
        + 0.185 * exit_turn
        + 0.481 * toss
        + 0.062 * right
        + 0.472 * soar
        + 0.009 * beat("Victory", 0, 0.059, 0.083, 0.169)
        + 0.134 * wheel
        + 0.192 * crest
        + 0.398 * buckle
        - 0.321 * settle
        - 0.046 * sink,
    )
    key("Root", Q(Z, yaw) @ Q(F, roll) @ Q(R, pitch), shift)
    key(
        "Head",
        Q(F, -0.269 * roll)
        @ Q(Z, 0.129 * scan - 0.472 * yaw)
        @ Q(
            R,
            0.043 * idle * sin(2 * p)
            - 0.073 * move
            + 0.081 * bank
            - 0.076 * skim
            + 0.102 * toss
            - 0.109 * soar
            + 0.291 * sink,
        ),
    )
    key(
        "Jaw",
        Q(
            R,
            0.123 * float_ * (0.65 + 0.35 * sin(2 * p))
            + 0.123 * bank
            + 0.199 * skim
            + 0.167 * toss
            + 0.141 * wheel
            + 0.063 * settle,
        ),
    )
    for s in sides:
        blink = (
            beat("Idle", 0.537, 0.563, 0.576, 0.607)
            + beat("Move", 0.231, 0.264, 0.283, 0.34)
            + toss
            + 0.471 * wheel
            + sink
        )
        key(f"Lid.{s}", Q(), -Z * 0.046 * blink)
        key(
            f"Gill.{s}",
            Q(F, s * 0.036 * float_ * sin(2 * p)),
            -Z
            * (
                0.007 * (1 - cos(2 * p)) * float_
                + 0.017 * skim
                + 0.014 * toss
                + 0.011 * soar
            ),
        )
        # Progressive tip washout and compliance at the trailing skirt.
        trim = (
            0.036 * breathe
            + 0.091 * move
            + 0.186 * skim
            - 0.163 * toss
            + 0.136 * soar
            - 0.293 * settle
        )
        key(f"Shoulder.{s}", Q(F, -roll * 0.093) @ Q(R, 0.086 * trim))
        key(
            f"Span.{s}",
            Q(F, -0.18 * roll - 0.428 * trim * s)
            @ Q(R, 0.063 * turn * s + 0.139 * trim),
        )
        key(
            f"Tip.{s}",
            Q(
                R,
                0.214 * trim
                - 0.137 * bank
                + 0.089 * exit_turn
                + 0.17 * wheel
                + 0.18 * buckle,
            )
            @ Q(
                F,
                s * (-0.65 * trim + 0.142 * toss + 0.163 * soar - 0.64 * sink)
                - 0.174 * roll,
            ),
        )
        key(
            f"Skirt.{s}",
            Q(
                R,
                0.066 * float_ * sin(2 * p + s * 0.344)
                + 0.119 * bank
                - 0.127 * skim
                + 0.164 * wheel
                + 0.26 * settle,
            )
            @ Q(
                Z,
                s
                * (
                    0.076 * turn
                    + 0.189 * bank
                    - 0.164 * skim
                    + 0.171 * toss
                    + 0.276 * sink
                ),
            ),
        )
        for i in range(8):
            n = f"Flash.{s}.{i}"
            tick = (9 + 2 * i + (s + 1)) / 66
            warn = beat("Attack", tick - 4 / 66, tick, tick, tick + 6 / 66)
            trail = beat(
                "Attack",
                0.418 + 0.013 * i,
                0.498 + 0.013 * i,
                0.509 + 0.013 * i,
                0.627 + 0.013 * i,
            )
            fan = beat(
                "Victory",
                0.207 + 0.045 * i,
                0.309 + 0.045 * i,
                0.334 + 0.045 * i,
                0.508 + 0.045 * i,
            )
            radius = (
                0.236
                + 0.187 * float_ * (0.5 + 0.5 * sin(p * 3 + 1.126 * i + s))
                + 2.947 * warn
                + 1.73 * trail
                + 2.103 * fan
                + 1.234 * toss
            )
            key(n, Q(Z, 0.366 * warn - 0.291 * fan + 0.131 * float_ * sin(p + i)))
            control = rig.pose.bones[n]
            control.scale = V((radius,) * 3)
            control.keyframe_insert("scale", frame=round(t * counts[name]))
    # Successive tail joints respond later than the saddle. The
    # terminal leaflet traces a longer path on the recovery turn.
    for i in range(6):
        delay = 0.016 * i
        stream = beat(
            "Attack", 0.338 + delay, 0.543 + delay, 0.63 + delay, 0.808 + delay
        )
        twist = (
            0.145 * float_ * sin(p - 0.657 * i)
            + 0.128 * move * sin(2 * p - 0.473 * i)
            - 0.114 * bank
            + 0.241 * stream
            - 0.201 * exit_turn
            + 0.313 * toss
            - 0.175 * soar
            + 0.179 * wheel
            - 0.231 * settle
        )
        lift = (
            (0.163 if i == 0 else 0.039) * beat("Attack", 0.313, 0.46, 0.532, 0.723)
            + 0.028 * float_ * sin(2 * p - 0.578 * i)
            + 0.039 * bank
            - 0.029 * stream
            + 0.081 * toss
            + 0.042 * soar
            + 0.127 * settle
        )
        key(
            f"Tail.{i}",
            Q(Z, twist)
            @ Q(R, lift)
            @ Q(F, 0.058 * turn + 0.119 * bank - 0.146 * wheel + 0.131 * buckle),
        )


bake(rig, counts.values(), pose)
