"""Salt Lather Jackal. Run on the restored Salt Waste Frontier blend at 24 fps."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.find_armature().data.bones) == 17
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


F = Q(Z, 0.894) @ (-Y)
R = Q(Z, 0.894) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Salt Waste Frontier", folder / "march-concepts/salt_lather_jackal.webp")
back = paint(
    "Rear brindle", folder / "march-back-paintings/salt_lather_jackal-rear.webp"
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
pivot = P(0, 0, 1.086)
shoulder = P(0, 0.348, 1.236)
atlas = P(0, 0.759, 1.284)
muzzle = P(0, 1.224, 1.049)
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
hinge = P(0, 0.944, 1.063)
joint("Jaw", hinge, P(0, 1.127, 0.893), "Head")
legs = {}
ears = {}
for s in sides:
    e = P(0.126 * s, 0.825, 1.366)
    f = e + P(0.153 * s, -0.148, 0.654)
    ears[s] = e, f
    joint(f"Ear.{s}", e, f, "Head")
    joint(f"Lid.{s}", P(0.139 * s, 1.018, 1.247), P(0.149 * s, 1.031, 1.269), "Head")
    for rear in [True, False]:
        n = ("Hind." if rear else "Fore.") + str(s)
        if rear:
            a = P(0.127 * s, -0.507 + 0.019 * s, 1.179)
            k = P(0.189 * s, -0.396 + 0.042 * s, 0.828)
            h = P(0.195 * s, -0.787 + 0.111 * s, 0.459)
            q = P(0.225 * s, -0.748 + 0.169 * s, 0.132)
        else:
            a = P(0.123 * s, 0.371 + 0.03 * s, 1.187)
            k = P(0.17 * s, 0.191 + 0.084 * s, 0.816)
            h = P(0.185 * s, 0.429 + 0.156 * s, 0.291)
            q = P(0.218 * s, 0.427 + 0.202 * s, 0.132)
        legs[n] = a, k, h, q
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Cannon", h, q, n + ".Lower")
        joint(n + ".Foot", q, q + P(0, 0.09, -0.091), n + ".Cannon")
brush = [
    P(0, -0.621, 1.207),
    P(-0.042, -0.898, 1.029),
    P(-0.103, -1.127, 0.786),
    P(-0.214, -1.221, 0.509),
    P(-0.23, -1.317, 0.251),
]
for i in range(4):
    joint(f"Brush.{i}", brush[i], brush[i + 1], f"Brush.{i-1}" if i else "Root")
for i in range(6):
    y = -0.471 + 0.207 * i
    p = P(0, y, 1.213 + 0.127 * i / 5)
    joint(f"Ridge.{i}", p, p + Z * 0.221, "Root" if i < 5 else "Neck")
for i in range(2):
    p = P(0.049 * (2 * i - 1), 1.111, 0.902)
    joint(f"Drip.{i}", p, p - Z * 0.128, "Jaw")
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
neck = group("Neck")
head = group("Head")
jaw = group("Jaw")
russet = material("Rust red", (0.242, 0.062, 0.027))
lip = material("Dark gum", (0.051, 0.014, 0.011))
pink = material("Tongue", (0.149, 0.039, 0.031))
amber = material("Sunset", (0.56, 0.15, 0.033))
pearl = material("Canine", (0.603, 0.462, 0.338))
froth = material("Lather", (0.453, 0.335, 0.255))
froth.roughness = 0.379


def node(p, r, w, m):
    oval(p, R * r, F * r, Z * r, m, w, 8, 5)


def strand(p, q, d, r, w, m):
    lock(p, q, r, d, w, m)
    if rng.random() < 0.525:
        tube(
            lambda t: p.lerp(q, t) + d * r * 0.52 * sin(pi * t),
            lambda t: r * 0.155 * (1 - 0.947 * t),
            w,
            m,
            5,
            3,
        )


def blend(x, y, t):
    weights = {}
    for w, f in [(x, 1 - t), (y, t)]:
        for n, a in w:
            weights[n] = weights.get(n, 0) + a * f
    row = sorted(
        ((n, a) for n, a in weights.items() if a > 0.00001), key=lambda pair: -pair[1]
    )[:4]
    scale = sum(a for n, a in row)
    return tuple((n, a / scale) for n, a in row)


def pendant(p, d, r, w, m=salt):
    bend = P(rng.uniform(-0.013, 0.013), rng.uniform(-0.011, 0.011), 0)
    tube(
        lambda t: p + t * d + bend * sin(pi * t * 1.5),
        lambda t: r * (0.081 + 0.83 * (1 - t) ** 2 + 0.33 * sin(pi * t * 3) ** 4),
        w,
        m,
        14,
        4,
    )
    oval(p + d - bend, R * r * 0.51, F * r * 0.51, Z * r * 0.994, m, w, 6, 5)


# Tucked belly, sloping croup and bony peaked shoulders. A single
# continuous coat carries the short throat up into the cheeks.
outline = [
    (-0.803, 1.081, 0.031, 0.052),
    (-0.714, 1.102, 0.159, 0.227),
    (-0.52, 1.133, 0.224, 0.239),
    (-0.345, 1.136, 0.166, 0.186),
    (-0.194, 1.148, 0.158, 0.177),
    (0.018, 1.142, 0.214, 0.248),
    (0.211, 1.161, 0.237, 0.29),
    (0.391, 1.164, 0.231, 0.326),
    (0.558, 1.221, 0.167, 0.231),
    (0.7, 1.25, 0.137, 0.18),
    (0.801, 1.266, 0.11, 0.125),
]


def coat(t, v):
    y, z, x, h = profile(outline, t)
    a = tau * v
    d = R * sin(a) + Z * cos(a)
    p = P(x * sin(a), y, z + h * cos(a)) + d * (
        0.008 * sin(11 * a + 7 * t) + 0.004 * cos(9 * a - 21 * t)
    )
    return (
        p,
        mix("Root", "Neck", ease((t - 0.653) / 0.261)),
        uv(163 + 301 * t, 225 - 41 * cos(a) + 6 * sin(a)),
    )


grid(48, 36, coat, front)
for i in range(516):
    t = rng.uniform(0.051, 0.981)
    v = rng.random()
    p, w, _ = coat(t, v)
    d = R * sin(v * tau) + Z * cos(v * tau)
    q = p - F * rng.uniform(0.038, 0.139) + d * 0.036 - Z * rng.uniform(0.032, 0.096)
    strand(
        p - d * 0.012,
        q,
        d,
        rng.uniform(0.009, 0.032),
        w,
        rng.choice([grey, mink, chestnut, seal, gloss, grey, marl]),
    )


def tail_weight(t):
    r = t * 4
    i = max(0, min(2, int(r - 0.45)))
    return mix(f"Brush.{i}", f"Brush.{i+1}", ease((r - i - 0.62) / 0.756))


def tail(t, v):
    a = tau * v
    p = path(brush, t)
    d = (path(brush, min(1, t + 0.001)) - path(brush, max(0, t - 0.001))).normalized()
    out = R * sin(a) + R.cross(d).normalized() * cos(a)
    r = 0.083 + 0.046 * sin(t * pi) - 0.068 * t**4
    return p + out * r, tail_weight(t), uv(505 + 13 * sin(a), 291 + 134 * t)


grid(35, 20, tail, back)
for i in range(226):
    t, v = rng.uniform(0.084, 0.958), rng.random()
    p, w, _ = tail(t, v)
    d = (p - path(brush, t)).normalized()
    q = p + d * 0.059 - Z * rng.uniform(0.097, 0.205) - F * 0.056
    strand(
        p - d * 0.027,
        q,
        d,
        rng.uniform(0.015, 0.039),
        w,
        rng.choice([mink, grey, chestnut, gloss, umber]),
    )
# Raised cheekbones taper into a narrow dipped muzzle. An inset
# enamel ridge follows the bite, leaving a dark space between teeth.
rows = [
    (0.688, 1.244, 0.067, 0.091),
    (0.776, 1.253, 0.155, 0.151),
    (0.879, 1.241, 0.174, 0.166),
    (0.966, 1.192, 0.153, 0.152),
    (1.017, 1.176, 0.119, 0.109),
    (1.083, 1.138, 0.096, 0.079),
    (1.156, 1.089, 0.079, 0.066),
    (1.219, 1.061, 0.058, 0.049),
]


def cheek(t, v):
    y, z, x, h = profile(rows, t)
    a = tau * v
    p = P(x * sin(a), y, z + h * cos(a))
    return p, head, uv(482 + 92 * t, 217 - 16 * cos(a) + 42 * t * t)


grid(38, 38, cheek, front, True)
oval(P(0, 1.205, 1.054), R * 0.063, F * 0.05, Z * 0.044, seal, head, 22, 13)
oval(P(0, 1.231, 1.063), R * 0.059, F * 0.035, Z * 0.038, ink, head, 22, 12)
oval(
    P(0, 1.035, 0.986),
    R * 0.071,
    F * 0.133 - Z * 0.09,
    Z * 0.041,
    front,
    jaw,
    26,
    12,
    uv(547, 283),
)
oval(P(0, 1.066, 0.981), R * 0.06, F * 0.108 - Z * 0.081, Z * 0.029, lip, jaw, 18, 12)
oval(P(0, 1.07, 0.998), R * 0.041, F * 0.083 - Z * 0.066, Z * 0.021, pink, jaw, 17, 9)
oval(P(0, 0.977, 1.042), R * 0.061, F * 0.058, Z * 0.071, lip, head)
for s in sides:
    lateral = R * s
    gaze = (0.694 * lateral + 0.72 * F).normalized()
    along = (0.694 * F - 0.72 * lateral).normalized()
    eye = P(s * 0.119, 1.011, 1.221)
    oval(
        eye - gaze * 0.017, along * 0.061, gaze * 0.027, Z * 0.041, umber, head, 22, 13
    )
    oval(eye + gaze * 0.004, along * 0.034, gaze * 0.019, Z * 0.024, seal, head, 23, 12)
    oval(eye + gaze * 0.018, along * 0.022, gaze * 0.012, Z * 0.02, amber, head, 24, 12)
    oval(eye + gaze * 0.025, along * 0.007, gaze * 0.006, Z * 0.015, jet, head, 16, 10)
    node(eye + gaze * 0.029 + along * 0.005 + Z * 0.006, 0.004, head, shine)
    for j in [-1, 1]:

        def lid(t):
            a = t * pi
            return (
                eye
                + gaze * (0.011 + 0.012 * sin(a))
                + along * 0.04 * cos(a)
                + Z * (0.017 * sin(a) * j - 0.019 * cos(a))
            )

        tube(lid, 0.0065, head if j < 0 else group(f"Lid.{s}"), ink, 17, 5)
        if j == 1:
            tube(
                lambda u: lid(u) + Z * 0.012,
                lambda u: 0.012 + 0.004 * sin(u * pi),
                head,
                grey,
                18,
                6,
            )
        else:
            tube(lambda u: lid(u) - Z * 0.01, 0.005, head, mink, 17, 4)
    for i in range(22):
        p = eye - along * rng.uniform(0.013, 0.043) + Z * rng.uniform(0.013, 0.053)
        q = p - F * rng.uniform(0.033, 0.09) + Z * 0.036 + lateral * 0.037
        lock(
            p,
            q,
            rng.uniform(0.005, 0.014),
            gaze,
            head,
            rng.choice([gloss, seal, mink, grey]),
        )
    for i in range(105):
        t = rng.uniform(0.118, 0.624)
        v = rng.uniform(0.012, 0.156) * s
        p, w, _ = cheek(t, v)
        d = (lateral * abs(sin(tau * v)) + Z * cos(tau * v)).normalized()
        q = p + P(s * 0.021, -rng.uniform(0.037, 0.098), 0.023) + d * 0.014
        lock(p - d * 0.006, q, 0.012, d, w, rng.choice([grey, marl, seal, gloss, mink]))
    for i in range(94):
        t = rng.uniform(0.137, 0.546)
        a = rng.uniform(0.961, 2.745)
        p, w, _ = cheek(t, a * s / tau)
        q = (
            p
            + lateral * rng.uniform(0.013, 0.082)
            - F * rng.uniform(0.06, 0.138)
            - Z * rng.uniform(0.021, 0.073)
        )
        strand(
            p - lateral * 0.014,
            q,
            lateral,
            0.016,
            w,
            rng.choice([grey, seal, mink, chestnut, marl]),
        )
    oval(P(0.032 * s, 1.257, 1.057), lateral * 0.016, F * 0.013, Z * 0.012, jet, head)
    for j in range(3):
        tube(
            lambda t: P(
                s * (0.037 + 0.041 * t),
                1.139 - 0.021 * j - 0.021 * t,
                1.13 + 0.021 * j - 0.024 * t * t,
            ),
            0.0036,
            head,
            gloss,
            8,
            4,
        )
    for i in range(10):
        p = P(s * (0.076 - 0.002 * i), 1.127 + 0.009 * i, 1.092 - 0.009 * i)
        tube(
            lambda t: p + P(s * 0.092 * t, 0.059 * t, -0.044 * t * t),
            lambda t: 0.0014 * (1 - 0.971 * t),
            head,
            gloss,
            6,
            3,
        )

    def upper(t):
        return path(
            [
                P(0.061 * s, 0.969, 1.05),
                P(0.084 * s, 1.019, 1.105),
                P(0.072 * s, 1.124, 1.044),
                P(0.027 * s, 1.216, 1.014),
            ],
            t,
        )

    def lower(t):
        return path(
            [
                P(0.061 * s, 0.969, 1.05),
                P(0.067 * s, 1.032, 0.994),
                P(0.049 * s, 1.119, 0.934),
                P(0.017 * s, 1.152, 0.921),
            ],
            t,
        )

    def mouth(t, v):
        p = upper(0.346 * t).lerp(lower(0.381 * t), v) + lateral * 0.009
        return p, mix("Head", "Jaw", v), (t, v)

    grid(8, 7, mouth, lip, s < 0)
    for j in range(2):
        arc = lower if j else upper
        w = jaw if j else head
        tube(arc, lambda t: 0.014 - 0.009 * t, w, lip, 24, 7)
        tube(
            lambda t: arc(t) + lateral * 0.008 + (1 - 2 * j) * Z * 0.01,
            0.007,
            w,
            ink,
            24,
            6,
        )
        for i in range(8):
            t = 0.227 + 0.097 * i
            long = (i == 5 and not j) or (i == 6 and j)

            def tooth(u):
                return arc(t) + P(
                    0.003 * s,
                    -0.007 * u * u if not j else 0.005 * u,
                    (0.062 if long else 0.023) * u * (2 * j - 1),
                )

            tube(
                tooth,
                lambda u: (0.0125 if long else 0.007) * (1 - 0.946 * u),
                w,
                pearl,
                8,
                6,
            )
    # Sculpted russet funnels turn away from one another. Double
    # skins, thin dark margins and irregular tufts break the contour.
    e, f = ears[s]
    w = group(f"Ear.{s}")

    def ear(t, v, inner=True):
        width = 0.043 * (1 - t) + 0.067 * sin(pi * t) ** 0.728 + 0.007 * sin(6 * pi * t)
        width *= 1 - 0.043 * cos(21 * t + 6 * v)
        p = e.lerp(f, t) + P(
            0.032 * s * sin(t * pi),
            0.042 * sin(6 * t),
            0.013 * sin(6 * v) * sin(pi * t),
        )
        p += P((2 * v - 1) * width * s, 0.036 * cos(t * pi) * v, 0)
        p += F * (
            0.074 * (2 * v - 1) ** 2 * sin(pi * t) ** 0.789 - 0.014 * sin(4 * t)
            if inner
            else -0.027 * sin(pi * t) - 0.009
        )
        return p, w, uv(495 - 36 * t + (v - 0.5) * 25, 162 - 126 * t)

    grid(25, 13, ear, front, s > 0)
    grid(25, 13, lambda t, v: ear(t, v, False), front, s < 0)
    for v in [0, 1]:
        grid(
            22,
            5,
            lambda t, u: (
                ear(t, v)[0].lerp(ear(t, v, False)[0], u),
                w,
                uv(467 + 12 * t, 77 + 51 * u),
            ),
            front,
            v == (s > 0),
        )
        tube(lambda t: ear(t, v)[0], lambda t: 0.008 * (1 - 0.642 * t), w, rust, 24, 4)
    for j in range(31):
        v = rng.uniform(0.021, 0.94)
        t = rng.uniform(0.018, 0.346)
        p = ear(t, v)[0]
        lock(
            p,
            p + P(0.018 * s, 0.017, 0.051),
            0.011,
            F,
            w,
            rng.choice([rust, mink, chestnut, grey]),
        )
for i in range(2):
    p = P(0.049 * (2 * i - 1), 1.111, 0.902)
    pendant(p, P(-0.007, 0.007, -0.126 - 0.048 * i), 0.011, group(f"Drip.{i}"))
# Taut hindquarters and narrow feet with individually hooked nails.
for n, (a, k, h, q) in legs.items():
    rear = n.startswith("Hind")
    s = 1 if a.dot(R) > 0 else -1
    side = R * s
    for i, (start, end, w) in enumerate(
        [(a, k, group(n)), (k, h, group(n + ".Lower")), (h, q, group(n + ".Cannon"))]
    ):
        axis = (end - start).normalized()
        normal = side.cross(axis).normalized()
        width = axis.cross(normal)

        def mass(t):
            if i == 0:
                return (0.16 if rear else 0.134) * (
                    0.69 + 0.314 * sin(0.878 + t * 3.044)
                )
            if i == 1:
                return 0.054 + (0.059 if rear else 0.038) * (1 - t) ** 1.26
            return 0.039 + 0.011 * cos(tau * t)

        def muscle(t, v):
            m = mass(t)
            b = tau * v
            d = width * sin(b) + normal * cos(b) * (1.14 if i != 0 else 1.22)
            p = start.lerp(end, t) + m * d
            p += Z * 0.013 * sin(b) * sin(pi * t)
            return (
                p,
                w,
                uv(
                    (196 if rear else 337) + (17 - i * 4) * sin(b),
                    237 + 84 * i + 76 * t + 7 * cos(b),
                ),
            )

        grid(18, 14, muscle, front, True)
        for b, t in [(start, 0), (end, 1)]:
            r = mass(t)
            oval(
                b,
                width * r,
                normal * r * 1.14,
                axis * r * 0.871,
                front,
                w,
                15,
                9,
                uv(186 if rear else 341, 234 + 87 * i + 72 * t),
            )
        for j in range([66, 36, 15][i]):
            t, v = rng.random(), rng.random()
            p, _, _ = muscle(t, v)
            d = (p - start.lerp(end, t)).normalized()
            lock(
                p,
                p + d * 0.034 - Z * rng.uniform(0.034, 0.107) - F * 0.021,
                rng.uniform(0.007, 0.023),
                d,
                w,
                rng.choice([seal, grey, mink, gloss, chestnut]),
            )
    w = group(n + ".Foot")
    oval(
        q + P(0, 0.041, -0.042),
        R * 0.07,
        F * 0.094 - Z * 0.018,
        Z * 0.057,
        front,
        w,
        18,
        12,
        uv(314, 489),
    )
    for j in range(4):
        x = j - 1.5
        toe = q + P(0.044 * x, 0.117 - 0.021 * abs(x), -0.089)
        oval(
            toe, R * 0.027, F * 0.058, Z * 0.043, grey if j % 2 else charcoal, w, 14, 10
        )
        node(toe + P(0, -0.016, 0.029), 0.027, w, gloss)
        tube(
            lambda t: toe + P(0.011 * x * t, 0.039 + 0.044 * t, 0.009 - 0.047 * t * t),
            lambda t: 0.017 * (1 - 0.953 * t),
            w,
            ink,
            10,
            6,
        )


# Foam is a cut surface with round holes. Clip each crossing edge
# at the actual bubble wall and roll a fine lip around that opening.
def lather(fn, rows, cols, holes):
    samples = []
    for i in range(rows + 1):
        for j in range(cols + 1):
            u, v = i / rows, j / cols
            p, w = fn(u, v)
            val = min(
                ((u - x) / a) ** 2 + ((v - y) / b) ** 2 - 1 for x, y, a, b in holes
            )
            val += 0.34 * sin(84 * u + 51 * v) * cos(61 * u - 26 * v)
            val = min(
                val,
                1.069
                - abs(v - 0.5) * 2.36
                + 0.154 * sin(52 * u + 6 * v)
                + 0.131 * cos(96 * u - 2 * v),
            )
            m = p + Z * 0.009 * min(1, abs(val))
            samples.append(
                (
                    m,
                    w,
                    val,
                    uv(313 + 16 * sin(11 * u) + 8 * v, 109 + 11 * sin(17 * v + 7 * u)),
                )
            )
    if front not in materials:
        materials.append(front)
    index = materials.index(front)
    cache = {}
    for i in range(rows):
        for j in range(cols):
            k = i * (cols + 1) + j
            quad = [k, k + 1, k + cols + 2, k + cols + 1]
            polygon = []
            rim = []
            for m, n in zip(quad, quad[1:] + quad[:1]):
                p, w, value, tex = samples[m]
                q, ww, value2, tex2 = samples[n]
                if value >= 0:
                    if m not in cache:
                        cache[m] = len(verts)
                        verts.append(p)
                        weights.append(w)
                        uvs.append(tex)
                    polygon.append(cache[m])
                if (value < 0) != (value2 < 0):
                    edge = tuple(sorted([m, n]))
                    if edge not in cache:
                        a = value / (value - value2)
                        cache[edge] = len(verts)
                        verts.append(p.lerp(q, a))
                        weights.append(blend(w, ww, a))
                        uvs.append(
                            tuple(x * (1 - a) + y * a for x, y in zip(tex, tex2))
                        )
                    polygon.append(cache[edge])
                    rim.append(cache[edge])
            if len(polygon) >= 3:
                faces.append(tuple(polygon))
                indices.append(index)
            if len(rim) == 2:
                m, n = rim
                p, q = verts[m], verts[n]
                if (p - q).length > 0.001:
                    tube(
                        lambda u: p.lerp(q, u),
                        0.0036,
                        lambda u: blend(weights[m], weights[n], u),
                        salt,
                        1,
                        3,
                    )
    return [n for m, n in cache.items() if isinstance(m, int)]


def foam(t, v):
    a = (2 * v - 1) * (1.219 + 0.224 * sin(14 * t + 2 * v) + 0.139 * sin(25 * t))
    u = 0.043 + 0.878 * t
    y, z, x, h = profile(outline, u)
    p = P((x + 0.066) * sin(a), y, z + (h + 0.079) * cos(a))
    d = R * sin(a) + Z * cos(a)
    p += d * (
        0.029 * sin(21 * t + 14 * v)
        + 0.032 * cos(18 * t - 21 * v)
        + 0.018 * sin(33 * t + 26 * v)
    )
    p += Z * (0.136 * sin(t * pi) ** 3 * max(0, cos(a)) - 0.137 * (2 * v - 1) ** 8)
    p += F * 0.021 * sin(18 * v + 7 * t)
    f = 5 * t
    i = min(4, int(f))
    crest = mix(f"Ridge.{i}", f"Ridge.{i+1}", ease(f - i))
    support = mix("Root", "Neck", ease((u - 0.642) / 0.251))
    return p, blend(support, crest, 0.283 + 0.717 * ease(cos(a)))


def bubbles(n):
    return [
        (
            rng.random(),
            rng.random(),
            rng.uniform(0.012, 0.041),
            rng.uniform(0.029, 0.102),
        )
        for _ in range(n)
    ]


def hackles(t, v):
    p, w = foam(t, 0.257 + 0.486 * v)
    q, b, _ = coat(0.043 + 0.878 * t, (v - 0.5) * 0.245)
    return (
        q.lerp(p, 0.716),
        blend(b, w, 0.706),
        uv(279 + 91 * t, 165 + 19 * cos(6 * v + 7 * t)),
    )


grid(43, 16, hackles, front)
foam_holes = bubbles(163)
origins = lather(foam, 103, 56, foam_holes)
crests = [j for j in origins if verts[j].z > 1.48]
hem = {
    s: [j for j in origins if s * verts[j].dot(R) > 0.201 and verts[j].z < 1.387]
    for s in sides
}
for i in range(91):
    j = rng.choice(crests)
    p, w = verts[j], weights[j]
    if i % 3:
        node(p, rng.uniform(0.013, 0.044), w, rng.choice([marl, froth, salt]))
    else:
        v = P(rng.uniform(-0.093, 0.076), -0.113, 0.082)

        def spray(t):
            return p + v * t + Z * 0.044 * sin(pi * t * 1.36) + R * 0.009 * sin(t * 13)

        tube(
            spray,
            lambda u: 0.016 * (0.231 + 0.732 * (1 - u) + 0.211 * sin(17 * u)),
            w,
            froth,
            15,
            5,
        )
        node(spray(1), 0.009, w, salt)
for s in sides:
    for i in range(24):
        j = rng.choice(hem[s])
        p, w = verts[j], weights[j]
        pendant(
            p,
            P(0.008, -0.037, -rng.uniform(0.071, 0.261)),
            rng.uniform(0.008, 0.021),
            w,
            rng.choice([salt, froth, marl]),
        )


def wash(t, v):
    p, w, _ = tail(0.071 + 0.749 * t, (v - 0.5) * 0.561)
    q = path(brush, 0.071 + 0.749 * t)
    return (
        p
        + (p - q) * (0.381 + 0.21 * sin(t * 18 + v * 17))
        + Z * 0.022 * sin(9 * v + 17 * t),
        w,
    )


lather(wash, 34, 17, bubbles(46))
for i in range(84):
    t = rng.uniform(0.034, 0.943)
    v = rng.uniform(0.008, 0.996)
    p, w, _ = hackles(t, v)
    q, b, _ = coat(0.043 + 0.878 * t, (v - 0.5) * 0.245)
    d = (p - q).normalized()
    lock(
        q, p + d * 0.048 - F * 0.047, 0.027, R, w, rng.choice([mink, grey, gloss, marl])
    )

mesh = bpy.data.meshes.new("Lather and brindle")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Salt Lather Jackal · Salt Waste Frontier", mesh)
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
actor.modifiers.new("Foam ridge", "ARMATURE").object = rig
counts = (98, 34, 70, 18, 72, 58)


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    walk = name == "Move"
    listen = beat("Idle", 0.032, 0.176, 0.331, 0.459) - beat(
        "Idle", 0.538, 0.671, 0.76, 0.942
    )
    pant = idle * sin(3 * p)
    gait = walk * sin(p)
    wind = 1 if idle or walk else (1 - cos(p)) * 0.5

    def hit(a, b, c, d):
        return beat("Attack", a / 70, b / 70, c / 70, d / 70)

    crouch = hit(0, 9, 13, 22)
    feint = hit(5, 17, 21, 33)
    switch = hit(19, 31, 34, 44)
    snap = hit(29, 44, 44, 59)
    bite = hit(39, 44, 48, 55)
    recover = hit(45, 52, 54, 68)
    stagger = beat("Hit", 0, 0.211, 0.273, 0.684)
    brace = beat("Hit", 0.283, 0.594, 0.663, 0.998)
    howl = beat("Victory", 0.012, 0.311, 0.483, 0.739)
    shake = beat("Victory", 0.377, 0.609, 0.716, 0.891)
    hold = beat("Victory", 0.614, 0.946)
    buckle = beat("Yield", 0.006, 0.189, 0.215, 0.479)
    drop = beat("Yield", 0.139, 0.681)
    sink = beat("Yield", 0.471, 0.942)
    shift = P(
        0.042 * gait
        + 0.13 * feint
        - 0.147 * switch
        + 0.062 * recover
        - 0.129 * stagger
        + 0.073 * hold
        - 0.095 * drop,
        0.013 * pant
        - 0.091 * crouch
        + 0.163 * feint
        - 0.018 * switch
        + 0.341 * snap
        - 0.096 * stagger
        + 0.064 * brace
        - 0.116 * howl
        + 0.081 * shake
        - 0.097 * drop,
        0.02 * idle * sin(p)
        - 0.048 * walk * (1 + cos(2 * p))
        - 0.107 * crouch
        - 0.041 * feint
        - 0.143 * switch
        - 0.11 * snap
        - 0.068 * recover
        - 0.086 * stagger
        - 0.103 * brace
        + 0.031 * howl
        - 0.061 * shake
        - 0.087 * buckle
        - 0.319 * drop
        - 0.017 * sink,
    )
    rot = (
        Q(
            Z,
            0.092 * gait
            + 0.182 * feint
            - 0.216 * switch
            + 0.129 * recover
            - 0.124 * stagger
            + 0.104 * shake
            - 0.151 * drop,
        )
        @ Q(
            F,
            0.029 * gait
            + 0.063 * feint
            - 0.074 * switch
            + 0.119 * stagger
            + 0.151 * drop,
        )
        @ Q(
            R,
            0.051 * crouch
            + 0.071 * snap
            + 0.043 * recover
            + 0.074 * brace
            - 0.079 * howl
            + 0.094 * drop,
        )
    )
    key("Root", rot, shift)
    key(
        "Neck",
        Q(
            Z,
            0.152 * listen
            + 0.24 * feint
            - 0.267 * switch
            + 0.185 * recover
            - 0.243 * stagger
            + 0.231 * shake
            - 0.298 * drop,
        )
        @ Q(
            R,
            0.051 * pant
            + 0.081 * walk * cos(2 * p)
            + 0.097 * crouch
            - 0.07 * feint
            + 0.118 * switch
            - 0.141 * snap
            + 0.061 * recover
            - 0.341 * stagger
            + 0.223 * brace
            - 0.687 * howl
            + 0.052 * shake
            - 0.139 * hold
            - 0.081 * buckle
            + 0.367 * sink,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.281 * listen
            - 0.146 * gait
            + 0.096 * feint
            + 0.081 * switch
            + 0.149 * recover
            - 0.207 * stagger
            - 0.42 * shake
            + 0.111 * hold
            + 0.234 * sink,
        )
        @ Q(
            F,
            0.126 * listen
            - 0.21 * feint
            + 0.209 * switch
            + 0.317 * stagger
            + 0.197 * shake
            - 0.429 * sink,
        )
        @ Q(
            R,
            -0.041 * pant
            - 0.062 * walk * cos(2 * p)
            + 0.118 * feint
            - 0.211 * switch
            - 0.026 * snap
            + 0.218 * recover
            - 0.138 * stagger
            + 0.101 * brace
            - 0.481 * howl
            + 0.124 * hold
            + 0.131 * buckle
            + 0.214 * sink,
        ),
    )
    key(
        "Jaw",
        Q(
            R,
            -0.066 * idle * (1 + sin(3 * p))
            - 0.041 * walk * (1 + sin(2 * p))
            - 0.121 * crouch
            + 0.169 * feint
            + 0.183 * switch
            + 0.159 * snap
            - 0.509 * bite
            + 0.092 * recover
            + 0.211 * stagger
            - 0.105 * brace
            + 0.262 * howl
            - 0.138 * shake
            - 0.167 * hold
            + 0.159 * buckle
            - 0.251 * sink,
        ),
    )
    blink = (
        beat("Idle", 0.36, 0.394, 0.417, 0.439)
        + beat("Move", 0.32, 0.389, 0.417, 0.464)
        + bite * 0.469
        + stagger
        + shake
        + sink
    )
    for s in sides:
        key(f"Lid.{s}", Q(), -Z * 0.029 * blink)
        key(
            f"Ear.{s}",
            Q(
                F,
                s
                * (
                    0.116 * listen
                    + 0.042 * wind * sin(3 * p + s)
                    + 0.116 * feint
                    + 0.312 * switch
                    + 0.141 * snap
                    + 0.393 * stagger
                    + 0.212 * howl
                    + 0.21 * buckle
                    + 0.537 * sink
                ),
            )
            @ Q(
                R,
                0.069 * gait
                - 0.062 * listen
                - 0.287 * feint
                - 0.167 * switch
                - 0.48 * snap
                + 0.207 * recover
                - 0.237 * stagger
                + 0.11 * brace
                + 0.167 * howl
                - 0.141 * hold
                - 0.369 * drop,
            ),
        )
    for i in range(2):
        key(
            f"Drip.{i}",
            Q(
                F,
                0.143 * wind * sin(4 * p + i)
                + 0.327 * feint
                - 0.489 * switch
                + 0.432 * recover
                - 0.287 * stagger
                - 0.143 * sink,
            )
            @ Q(
                R,
                0.161 * gait
                + 0.21 * feint
                + 0.349 * snap
                - 0.175 * recover
                + 0.171 * stagger
                + 0.419 * howl
                - 0.496 * drop,
            ),
        )
    for i in range(4):
        key(
            f"Brush.{i}",
            Q(
                Z,
                0.176 * wind * sin(p - i * 0.61)
                - 0.128 * feint
                + 0.263 * switch
                - 0.142 * snap
                + 0.127 * recover
                + 0.317 * stagger
                - 0.123 * shake
                + 0.139 * drop,
            )
            @ Q(
                R,
                0.061 * walk
                + 0.067 * crouch
                + 0.189 * feint
                + 0.112 * switch
                + 0.054 * snap
                + 0.123 * stagger
                + 0.253 * howl
                + 0.125 * hold
                + 0.097 * buckle
                + 0.244 * drop,
            ),
        )
    for i in range(6):
        # Salt ridge runs from the shoulders to the base of the tail
        # before the second footfall. The thinner flanks move less.
        f = 5 - i
        stand = hit(1 + f * 2, 13 + f * 2, 27 + f * 2, 41 + f * 2)
        amount = (
            0.187 * stand + 0.036 * walk + 0.057 * stagger + 0.134 * howl - 0.059 * drop
        )
        key(
            f"Ridge.{i}",
            Q(F, wind * 0.066 * sin(p + 0.694 * i) + 0.111 * switch + 0.16 * stagger)
            @ Q(R, -0.353 * stand + 0.087 * snap - 0.173 * howl + 0.344 * drop),
            Z * amount,
        )
    for n, (a, k, h, q) in legs.items():
        rear = n.startswith("Hind")
        s = 1 if a.dot(R) > 0 else -1
        phase = s * (-1 if rear else 1)
        lift = max(0, gait * phase) ** 2
        # The near forepaw crosses first and supports the reversal,
        # then the far forepaw extends at the end of the bite.
        if n == "Fore.1":
            reach = hit(6, 18, 27, 38)
            land = hit(31, 43, 49, 61)
            lateral = 0.27 * reach
        elif n == "Fore.-1":
            reach = hit(16, 29, 48, 62)
            land = 0
            lateral = -0.225 * reach
        elif n == "Hind.1":
            reach = hit(24, 37, 51, 66)
            land = 0
            lateral = 0.08 * reach
        else:
            reach = hit(9, 21, 29, 39)
            land = 0
            lateral = -0.091 * reach
        stepup = lift + 3.981 * (reach * (1 - reach) + land * (1 - land))
        offset = P(
            lateral + 0.029 * s * lift,
            -0.174 * walk * cos(p) * phase
            + (0.116 if rear else 0.313) * reach
            + 0.272 * land,
            0.132 * stepup,
        )
        cannon = Q(R, (0.116 if rear else 0.241) * stepup + 0.168 * drop)
        origin = pivot + shift + rot @ (a - pivot)
        target = q + offset + cannon @ (h - q) - origin
        upper = k - a
        lower = h - k
        axis = target.normalized()
        excess = axis * max(0, target.length - upper.length - lower.length + 0.0001)
        target -= excess
        d = (upper.length_squared - lower.length_squared + target.length_squared) / (
            2 * target.length
        )
        out = F if rear else -F
        bend = (out - axis * out.dot(axis)).normalized()
        elbow = axis * d + bend * max(0, upper.length_squared - d * d) ** 0.5
        top = upper.rotation_difference(elbow)
        shin = lower.rotation_difference(target - elbow)
        key(n, rot.inverted() @ top, rot.inverted() @ excess)
        key(n + ".Lower", top.inverted() @ shin)
        key(n + ".Cannon", shin.inverted() @ cannon)
        key(n + ".Foot", cannon.inverted() @ Q(R, 0.214 * stepup))


bake(rig, counts, pose)
