"""Spur Shell Hound. Run on the restored Veil Coast Frontier blend at 24 fps."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert Path(bpy.data.filepath).stem == "spur_shell_hound"
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(3518)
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


F = Q(Z, 0.855211333) @ (-Y)
R = Q(Z, 0.855211333) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


front = paint("Veil Coast Frontier", folder / "march-concepts/spur_shell_hound.webp")
back = paint("Storm coat", folder / "march-back-paintings/spur_shell_hound-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
charcoal = material("River rock", (0.024, 0.019, 0.018))
seal = material("Soot", (0.014, 0.011, 0.012))
umber = material("Sable", (0.039, 0.022, 0.019))
gloss = material("Smoked fur", (0.082, 0.069, 0.057))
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


grey = material("Old ash", (0.16, 0.128, 0.11))
marl = material("Halite", (0.327, 0.274, 0.257))
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
pivot = P(0, 0, 1.086)
shoulder = P(0, 0.392, 1.292)
atlas = P(0, 0.851, 1.772)
muzzle = P(0, 1.314, 1.874)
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
hinge = P(0, 0.957, 1.709)
joint("Jaw", hinge, P(0, 1.231, 1.674), "Head")
legs = {}
eyes = {}
ears = {}
for s in sides:
    e = P(0.135 * s, 0.821, 1.826)
    f = e + P(0.195 * s, -0.21, 0.049)
    ears[s] = e, f
    joint(f"Ear.{s}", e, f, "Head")
    c = P(0.139 * s, 1.002, 1.838)
    eyes[s] = c
    joint(f"Lid.{s}", c, c + Z * 0.033, "Head")
    for rear in (False, True):
        n = ("Hind." if rear else "Fore.") + str(s)
        if rear:
            a = P(0.137 * s, -0.551 + 0.034 * s, 1.178)
            k = P(0.204 * s, -0.452 + 0.038 * s, 0.787)
            h = P(0.209 * s, -0.881 + 0.122 * s, 0.449)
            q = P(0.231 * s, -0.795 + 0.212 * s, 0.132)
        else:
            a = P(0.146 * s, 0.422 + 0.041 * s, 1.259)
            k = P(0.185 * s, 0.246 + 0.063 * s, 0.859)
            h = P(0.198 * s, 0.566 + 0.14 * s, 0.284)
            q = P(0.224 * s, 0.637 + 0.188 * s, 0.132)
        legs[n] = a, k, h, q
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Cannon", h, q, n + ".Lower")
        joint(n + ".Foot", q, q + P(0, 0.08, -0.094), n + ".Cannon")
brush = [
    P(0, -0.652, 1.218),
    P(0.017, -0.943, 1.061),
    P(-0.056, -1.173, 0.803),
    P(-0.119, -1.272, 0.571),
    P(-0.173, -1.381, 0.313),
]
for i in range(4):
    joint(f"Brush.{i}", brush[i], brush[i + 1], f"Brush.{i-1}" if i else "Root")
for s in sides:
    p = P(s * 0.132, 0.759, 1.654)
    joint(f"Ruff.{s}", p, p - Z * 0.231, "Neck")
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
neck = group("Neck")
head = group("Head")
jaw = group("Jaw")

lip = material("Dark gum", (0.051, 0.014, 0.011))
pink = material("Tongue", (0.149, 0.039, 0.031))
amber = material("Sunset", (0.56, 0.15, 0.033))
pearl = material("Canine", (0.603, 0.462, 0.338))


def node(p, r, w, m):
    oval(p, R * r, F * r, Z * r, m, w, 8, 5)


buff = material("Calcite", (0.372, 0.28, 0.201))
shell = material("Dog whelk", (0.359, 0.231, 0.134))
ridge = material("Saddle", (0.176, 0.086, 0.039))
lining = material("Iridescence", (0.434, 0.377, 0.395))
glint = material("Saltwater", (0.765, 0.743, 0.655))
glint.roughness = 0.142
for m in [lining, shell, ridge, buff]:
    m.roughness = 0.322
    m.metallic = 0.145
# Build a wiry double coat. Lay thin guard hairs over clumped, wavy locks.
pelt = [grey, marl, gloss, chestnut, rust, mink, mink]


def wet(p, q, r, normal, w, palette=pelt):
    d = q - p
    side = d.cross(normal).normalized()
    curl = rng.uniform(-0.038, 0.038)
    bias = rng.uniform(-1.75, 1.75)

    def curve(t):
        return (
            p
            + t * d
            + side * (sin(5.62 * t + bias) * sin(pi * t) * curl)
            + normal * (sin(pi * t) * r * 0.449)
        )

    def at(t, v):
        m = r * (1 - 0.945 * t**2) * (0.817 + 0.22 * sin(t * 10))
        return (
            curve(t)
            + side * ((v - 0.5) * m * 2)
            + normal * ((1 - abs(v - 0.5) * 2) * m * 0.493),
            w,
            (t, v),
        )

    grid(6, 3, at, rng.choice(palette))
    if rng.random() < 0.6:
        tube(
            lambda t: curve(t) + side * r * 0.56 + normal * r * 0.311 + Z * 0.018 * t,
            lambda t: r * (0.111 - 0.107 * t),
            w,
            rng.choice(palette + [ivory]),
            7,
            3,
        )


outline = [
    (-0.813, 1.086, 0.042, 0.043),
    (-0.691, 1.113, 0.178, 0.209),
    (-0.531, 1.125, 0.24, 0.247),
    (-0.326, 1.143, 0.193, 0.211),
    (-0.111, 1.156, 0.19, 0.208),
    (0.067, 1.146, 0.229, 0.277),
    (0.265, 1.174, 0.245, 0.312),
    (0.435, 1.219, 0.223, 0.349),
    (0.551, 1.314, 0.186, 0.312),
    (0.653, 1.471, 0.176, 0.234),
    (0.785, 1.639, 0.154, 0.214),
    (0.88, 1.751, 0.142, 0.134),
]


def coat(t, v):
    y, z, x, h = profile(outline, t)
    a = v * tau
    r = (sin(11 * a + 21 * t) + 0.59 * cos(21 * a - 14 * t)) * 0.009
    p = P((x + r) * sin(a), y, z + (h + r) * cos(a))
    return (
        p,
        mix("Root", "Neck", ease((t - 0.616) / 0.264)),
        uv(139 + 309 * t - 20 * sin(a), 234 - 109 * t - 46 * cos(a) - 65 * t**7),
    )


grid(71, 48, coat, front)
for i in range(685):
    t = rng.uniform(0.056, 0.966)
    v = rng.random()
    p, w, _ = coat(t, v)
    d = R * sin(v * tau) + Z * cos(v * tau)
    q = (
        p
        + d * rng.uniform(0.019, 0.059)
        - F * rng.uniform(0.056, 0.191)
        - Z * rng.uniform(0.044, 0.147)
    )
    wet(p - 0.009 * d, q, rng.uniform(0.011, 0.033), d, w)


def brush_weight(t):
    a = 4 * t - 0.5
    i = max(0, min(2, int(a)))
    return mix(f"Brush.{i}", f"Brush.{i+1}", ease(a - i))


def tail(t, v):
    a = tau * v
    return (
        path(brush, t) + (R * cos(a) + (Z - F) * 0.707 * sin(a)) * (0.081 - 0.046 * t),
        brush_weight(t),
        uv(410 + 51 * t + 19 * sin(a), 173 + 245 * t),
    )


grid(32, 17, tail, back)
for i in range(322):
    t, v = rng.random(), rng.random()
    p, w, _ = tail(t, v)
    d = (p - path(brush, t)).normalized()
    wet(
        p,
        p + d * 0.055 - F * 0.084 - Z * rng.uniform(0.067, 0.216),
        rng.uniform(0.009, 0.036),
        d,
        w,
    )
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
                return (0.171 if rear else 0.134) * (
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
                    (196 if rear else 321) + (17 - i * 4) * sin(b),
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
        for j in range([176 if rear else 65, 56, 18][i]):
            t, v = rng.random(), rng.random()
            p, _, _ = muscle(t, v)
            d = (p - start.lerp(end, t)).normalized()
            wet(
                p,
                p
                + d * 0.034
                - Z * rng.uniform(0.028, 0.063 if i == 2 else 0.149)
                - F * 0.021,
                rng.uniform(0.012, 0.031),
                d,
                w,
                pelt,
            )
    w = group(n + ".Foot")
    oval(
        q + P(0, 0.041, -0.042),
        R * 0.082,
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
        toe = q + P(0.051 * x, 0.117 - 0.021 * abs(x), -0.089)
        oval(
            toe, R * 0.029, F * 0.058, Z * 0.043, grey if j % 2 else charcoal, w, 14, 10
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


# Skull, long raised nose, hooked incisors and a hinged lower jaw.
cranial = [
    (0.684, 1.768, 0.025, 0.031),
    (0.783, 1.772, 0.148, 0.147),
    (0.896, 1.769, 0.186, 0.175),
    (1.017, 1.783, 0.137, 0.133),
    (1.077, 1.792, 0.109, 0.081),
    (1.181, 1.821, 0.101, 0.063),
    (1.269, 1.847, 0.077, 0.048),
    (1.294, 1.863, 0.032, 0.027),
]


def skull(t, v):
    d, z, x, h = profile(cranial, t)
    a = v * tau
    return (
        P(x * sin(a), d, z + h * cos(a)),
        head,
        uv(418 + 138 * t + 6 * sin(a), 77 - 29 * cos(a) - 13 * t),
    )


grid(54, 34, skull, front)
oval(
    P(0, 1.302, 1.871), R * 0.074, F * 0.039 + Z * 0.012, Z * 0.047, seal, head, 25, 16
)
oval(P(0, 1.156, 1.771), R * 0.084, F * 0.133 + Z * 0.033, Z * 0.022, lip, head)
oval(
    P(0, 1.088, 1.675),
    R * 0.094,
    F * 0.202 - Z * 0.006,
    Z * 0.048,
    front,
    jaw,
    24,
    12,
    uv(491, 87),
)
oval(P(0, 1.131, 1.709), R * 0.088, F * 0.142 - Z * 0.012, Z * 0.023, lip, jaw)
oval(P(0, 1.151, 1.718), R * 0.055, F * 0.096 - Z * 0.01, Z * 0.019, pink, jaw)
tube(lambda t: P(0, 1.118 + 0.122 * t, 1.74 - 0.016 * t), 0.0029, jaw, lip)
for s in sides:
    side = s * R
    nose = P(0.041 * s, 1.331, 1.882)
    oval(nose, side * 0.018, F * 0.008, Z * 0.013, jet, head)
    tube(
        lambda t: nose
        + side * 0.023 * cos(pi * t)
        + F * 0.006
        + Z * 0.016 * sin(pi * t),
        0.004,
        head,
        gloss,
    )
    eye = eyes[s]
    out = (0.757 * side + 0.636 * F + 0.138 * Z).normalized()
    across = (F - out * out.dot(F)).normalized()
    up = across.cross(out) * (-s)
    if up.z < 0:
        up = -up
    oval(eye, across * 0.055, out * 0.021, up * 0.035, ink, head)
    oval(eye + 0.011 * out, across * 0.033, out * 0.021, up * 0.024, honey, head)
    oval(eye + 0.026 * out, across * 0.021, out * 0.013, up * 0.018, amber, head)
    oval(eye + 0.037 * out, across * 0.008, out * 0.005, up * 0.015, jet, head)
    node(eye + 0.041 * out + up * 0.007 + across * 0.006, 0.0047, head, glint)
    for sign in (-1, 1):

        def lidline(t):
            return (
                eye
                + 0.048 * across * cos(pi * t)
                + out * (0.012 + 0.025 * sin(t * pi))
                + up * (sign * 0.019 * sin(pi * t) - 0.011 * cos(pi * t))
            )

        tube(
            lidline,
            lambda t: 0.005 + 0.004 * sin(pi * t),
            group(f"Lid.{s}") if sign > 0 else head,
            ink,
            16,
        )
        if sign > 0:
            tube(
                lambda t: lidline(t) + Z * 0.013 - out * 0.006,
                lambda t: 0.016 + 0.004 * sin(pi * t),
                head,
                grey,
                17,
            )
            for i in range(24):
                c = lidline(rng.random()) + Z * 0.016
                lock(
                    c,
                    c - F * rng.uniform(0.016, 0.079) + Z * rng.uniform(0.016, 0.046),
                    0.008,
                    out,
                    head,
                    rng.choice([mink, silt, ivory]),
                )
    for i in range(10):
        for upper in (False, True):
            t = i / 9
            w = head if upper else jaw
            z = 1.708 + 0.081 * t if upper else 1.705 - 0.006 * t
            c = P(s * (0.091 - 0.03 * t**3), 1.061 + 0.199 * t + 0.006 * upper, z)
            length = (
                0.076 if (i == 8 if upper else i == 6) else rng.uniform(0.019, 0.038)
            )
            tube(
                lambda v: c
                + P(0.006 * s * v, -0.014 * v * v, (-1 if upper else 1) * length * v),
                lambda v: (0.015 if length > 0.041 else 0.01) * (1 - v * 0.935),
                w,
                pearl if i % 3 else silt,
                8,
                7,
            )
    for j in range(3):
        for i in range(4):
            c = P(
                s * (0.098 - 0.009 * i + 0.005 * j),
                1.158 + 0.026 * i,
                1.807 + 0.005 * i + 0.012 * j,
            )
            node(c, 0.004, head, umber)
            tube(
                lambda t: c
                + P(0.083 * s * t, -0.081 * t, -(0.071 + 0.016 * j) * t * t),
                lambda t: 0.0017 - 0.0015 * t,
                head,
                gloss if i % 2 else marl,
                9,
                3,
            )
    # Folded, wind-flattened ears, with torn tips and crimped outer ridges.
    e, f = ears[s]

    def flap(t, v):
        a = v * tau
        d = side * 0.735 + F * 0.678
        b = (0.013 + 0.075 * (1 - t**1.66)) * (0.864 + 0.126 * sin(8 * t + sin(a)))
        return (
            e.lerp(f, t)
            + Z * (0.039 * sin(pi * t) + b * cos(a))
            + d * (0.029 * sin(a) * (1 - t) - 0.044 * abs(cos(a)) * (1 - t)),
            group(f"Ear.{s}"),
            uv(443 - 66 * t, 56 + 12 * cos(a)),
        )

    grid(25, 16, flap, front)
    oval(
        e.lerp(f, 0.337) + side * 0.016,
        (f - e) * 0.311,
        (side + F) * 0.013,
        Z * 0.046,
        umber,
        group(f"Ear.{s}"),
    )
    for i in range(32):
        p, w, _ = flap(rng.random(), rng.random())
        lock(
            p,
            p + side * 0.051 - F * 0.036 - Z * rng.uniform(-0.027, 0.027),
            0.012,
            side,
            w,
            rng.choice(pelt),
        )
    for i in range(124):
        t = rng.uniform(0.115, 0.443)
        v = rng.uniform(0.023, 0.46) * s
        p, w, _ = skull(t, v)
        if (p - eye).length < 0.064:
            continue
        wet(
            p,
            p + side * 0.041 - F * 0.066 - Z * rng.uniform(-0.012, 0.093),
            0.016,
            side,
            w,
        )
    for i in range(84):
        p = P(
            s * rng.uniform(0.104, 0.154),
            rng.uniform(0.666, 0.825),
            rng.uniform(1.558, 1.763),
        )
        wet(
            p,
            p + side * 0.062 - F * 0.097 - Z * rng.uniform(0.084, 0.241),
            0.023,
            side,
            group(f"Ruff.{s}"),
        )
for i in range(94):
    p = P(rng.uniform(-0.076, 0.076), rng.uniform(0.956, 1.259), 1.65)
    wet(
        p,
        p + P(rng.uniform(-0.031, 0.031), -0.055, -rng.uniform(0.018, 0.099)),
        0.01,
        -Z,
        jaw,
    )
for i in range(6):
    p = P((-0.048 + 0.018 * i), rng.uniform(1.175, 1.267), 1.661)
    h = rng.uniform(0.093, 0.189)
    tube(
        lambda t: p + P(0, -0.011 * t, -t * h),
        lambda t: 0.0056 * (0.944 - 0.699 * sin(t * pi)),
        jaw,
        lining,
        12,
        4,
    )
    oval(p + P(0, -0.011, -h), R * 0.005, F * 0.005, Z * 0.014, glint, jaw, 6, 5)


# Acorn barnacles wrap around the spine, shoulders and the spur mouths.
# Model the hollows with an actual lip, crenellated shell and dark bed.
def barnacle(c, out, r, w):
    out = out.normalized()
    dx = out.orthogonal().normalized()
    dy = out.cross(dx)
    lobes = rng.choice((5, 6, 7))
    b = rng.random() * tau

    def lip(t, v):
        a = tau * v
        z, h = profile(
            [
                (-0.59, 0.73),
                (-0.34, 1),
                (0.19, 0.84),
                (0.453, 1),
                (0.564, 0.74),
                (0.34, 0.584),
                (0.15, 0.471),
                (0.081, 0.01),
            ],
            t,
        )
        m = 0.077 * cos(lobes * a) + 0.051 * sin(7 * a + b) + 0.046 * sin(a * 14)
        return (
            c + r * ((h + m * h) * (dx * cos(a) + dy * sin(a)) + out * (z + 0.68 * m)),
            w,
            (t, v),
        )

    for j, mat in enumerate(
        [
            rng.choice([grey, ridge, rust]),
            rng.choice([shell, mink, grey]),
            lining,
            buff,
            ivory,
            marl,
            gloss,
        ]
    ):
        grid(2, 15, lambda t, v: lip((j + t) / 7, v), mat)
    for j in range(lobes):
        tube(
            lambda t: lip(0.113 + t * 0.364, j / lobes)[0],
            r * 0.043,
            w,
            ivory if j % 3 else chestnut,
            3,
            3,
        )


for s in sides:
    for j in range(3):
        for i in range(7 - j):
            t = 0.507 + 0.047 * (i + 0.43 * j) + rng.uniform(-0.012, 0.012)
            v = s * (0.041 + 0.069 * j + rng.uniform(-0.017, 0.017))
            p, w, _ = coat(t, v)
            out = R * sin(tau * v) + Z * cos(tau * v)
            barnacle(p + out * 0.046, out - F * 0.318, rng.uniform(0.05, 0.098), w)
    for i in range(8):
        p, w, _ = coat(0.175 + 0.046 * i, s * (0.039 + 0.051 * rng.random()))
        barnacle(p + Z * 0.034, Z + R * 0.422 * s, 0.042 * rng.uniform(0.761, 1.28), w)
    n = f"Fore.{s}"
    a, k, h, q = legs[n]
    w = group(n + ".Lower")
    d = (h - k).normalized()
    side = R * s
    out = (F - d * d.dot(F)).normalized()
    lateral = d.cross(out)
    base = k.lerp(h, 0.215) + out * 0.065
    tip = h + out * 0.079 + d * 0.116

    def spur(t, v):
        a = tau * v
        r = 0.11 * (1 - t) ** 1.046 + 0.003
        curl = 0.024 * sin(t * pi)
        return (
            base.lerp(tip, t)
            + (out * cos(a) + lateral * sin(a))
            * r
            * (1 + 0.054 * cos(9 * a) + 0.13 * sin(8 * tau * t + a))
            + out * curl,
            w,
            (t, v),
        )

    for i, mat in enumerate([ridge, mink, shell, lining, buff, pearl]):
        grid(12, 22, lambda t, v: spur((i + t) / 6, v), mat)
    for i in range(9):
        tube(
            lambda v: spur((i + v) / 9, v)[0],
            0.009 * (1 - i / 10),
            w,
            ridge if i % 3 else grey,
            25,
            5,
        )
        tube(
            lambda v: spur((i + v + 0.24) / 9.25, v)[0],
            0.004 * (1 - i / 10),
            w,
            ivory,
            24,
            4,
        )
    for i in range(7):
        v = i / 7
        axis = out * cos(tau * v) + lateral * sin(tau * v)
        barnacle(spur(0.041, v)[0], axis - d * 0.39, rng.uniform(0.043, 0.067), w)
    for i in range(32):
        p = spur(0.033, rng.random())[0]
        wet(p, p - Z * 0.094 - F * 0.065, 0.013, R * s, w)

mesh = bpy.data.meshes.new("Wrack and whelk")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Spur Shell Hound · Veil Coast Frontier", mesh)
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
counts = (92, 32, 66, 20, 74, 60)


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    walk = name == "Move"
    wind = 1 if idle or walk else 0.5 - 0.5 * cos(p)
    gait = walk * sin(p)
    watch = beat("Idle", 0.019, 0.222, 0.357, 0.561) - beat(
        "Idle", 0.509, 0.701, 0.779, 0.932
    )
    sniff = beat("Idle", 0.21, 0.35, 0.37, 0.628)

    def strike(a, b, c, d):
        return beat("Attack", a / 66, b / 66, c / 66, d / 66)

    bow = strike(0, 18, 30, 42)
    setfoot = strike(6, 21, 46, 61)
    gather = strike(19, 32, 34, 45)
    cast = strike(32, 43, 43, 58)
    follow = strike(41, 49, 51, 62)
    spring = strike(26, 42, 47, 65)
    hit = beat("Hit", 0, 0.191, 0.251, 0.617)
    replant = beat("Hit", 0.219, 0.577, 0.653, 0.974)
    bark = beat("Victory", 0, 0.122, 0.147, 0.248) + beat(
        "Victory", 0.175, 0.281, 0.338, 0.452
    )
    bay = beat("Victory", 0.352, 0.568, 0.739, 0.974)
    limp = beat("Yield", 0, 0.249, 0.316, 0.544)
    kneel = beat("Yield", 0.136, 0.497)
    collapse = beat("Yield", 0.511, 0.867)
    rest = beat("Yield", 0.783, 0.977)
    shift = P(
        0.038 * gait
        - 0.071 * bow
        - 0.158 * gather
        - 0.071 * cast
        + 0.088 * follow
        - 0.109 * hit
        + 0.123 * kneel,
        0.027 * sin(2 * p) * walk
        - 0.102 * bow
        + 0.307 * spring
        + 0.077 * cast
        - 0.147 * hit
        + 0.039 * replant
        - 0.071 * bay
        - 0.056 * limp
        - 0.103 * kneel,
        -0.027 * gait * gait
        - 0.139 * bow
        - 0.087 * gather
        - 0.148 * cast
        - 0.201 * follow
        - 0.112 * hit
        - 0.146 * replant
        - 0.075 * bark
        - 0.039 * bay
        - 0.168 * limp
        - 0.332 * kneel
        - 0.179 * collapse
        + 0.019 * rest,
    )
    rot = (
        Q(
            F,
            0.027 * gait
            - 0.214 * bow
            - 0.106 * gather
            + 0.075 * cast
            + 0.187 * follow
            - 0.135 * hit
            + 0.237 * kneel,
        )
        @ Q(
            R,
            -0.018 * wind * sin(2 * p)
            + 0.183 * bow
            + 0.074 * gather
            - 0.052 * cast
            + 0.121 * follow
            - 0.159 * hit
            + 0.112 * replant
            + 0.128 * bark
            - 0.123 * bay
            + 0.212 * limp
            + 0.302 * kneel
            - 0.117 * collapse,
        )
        @ Q(
            Z,
            0.041 * gait
            - 0.074 * bow
            - 0.132 * gather
            + 0.061 * cast
            + 0.235 * follow
            + 0.166 * hit
            - 0.151 * kneel,
        )
    )
    key("Root", rot, shift)
    key(
        "Neck",
        Q(
            Z,
            0.128 * watch
            - 0.073 * gait
            + 0.094 * bow
            - 0.239 * cast
            - 0.315 * follow
            + 0.137 * hit
            - 0.214 * limp
            + 0.378 * kneel,
        )
        @ Q(
            R,
            0.046 * wind * sin(2 * p)
            + 0.316 * sniff
            + 0.357 * bow
            - 0.194 * gather
            - 0.183 * cast
            + 0.086 * follow
            - 0.172 * hit
            + 0.226 * replant
            + 0.184 * bark
            - 0.369 * bay
            + 0.291 * kneel
            + 0.619 * collapse,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.219 * watch
            + 0.04 * gait
            + 0.145 * gather
            - 0.087 * cast
            - 0.201 * hit
            + 0.195 * replant
            - 0.205 * collapse,
        )
        @ Q(
            F,
            -0.116 * watch
            + 0.066 * gait
            + 0.258 * bow
            + 0.306 * follow
            - 0.36 * hit
            + 0.168 * bay
            + 0.559 * collapse,
        )
        @ Q(
            R,
            0.049 * idle * sin(5 * p)
            + 0.171 * sniff
            - 0.083 * bow
            + 0.128 * gather
            + 0.184 * cast
            - 0.221 * follow
            - 0.166 * replant
            - 0.293 * bark
            - 0.362 * bay
            + 0.179 * limp
            - 0.196 * kneel
            + 0.193 * collapse
            - 0.059 * rest,
        ),
    )
    key(
        "Jaw",
        Q(
            R,
            0.069 * wind * sin(4 * p)
            - 0.089 * sniff
            - 0.061 * bow
            + 0.281 * gather
            + 0.17 * cast
            - 0.127 * follow
            + 0.288 * hit
            + 0.264 * bark
            + 0.271 * bay
            + 0.058 * bay * sin(9 * p)
            + 0.164 * limp
            - 0.114 * collapse,
        ),
    )
    blink = beat("Idle", 0.171, 0.196, 0.203, 0.241) + beat(
        "Idle", 0.754, 0.776, 0.783, 0.806
    )
    for s in sides:
        key(
            f"Lid.{s}", Q(), -Z * 0.022 * (blink + 0.712 * hit + 0.439 * bay + collapse)
        )
        key(
            f"Ear.{s}",
            Q(
                Z,
                s
                * (
                    -0.126 * wind * sin(p * 3 + 0.68 * s)
                    - 0.312 * sniff
                    - 0.363 * bow
                    - 0.386 * cast
                    + 0.257 * follow
                    - 0.362 * hit
                    + 0.416 * bay
                    - 0.258 * collapse
                ),
            )
            @ Q(
                F,
                s
                * (
                    0.119 * wind * sin(p * 2 + 0.47 * s)
                    + 0.164 * s * watch
                    - 0.292 * bow
                    - 0.231 * cast
                    + 0.177 * follow
                    + 0.162 * bark
                    + 0.426 * bay
                    - 0.386 * collapse
                ),
            ),
        )
        key(
            f"Ruff.{s}",
            Q(
                R,
                0.141 * wind * sin(p * 2 + 0.461 * s)
                - 0.174 * bow
                + 0.258 * cast
                - 0.356 * follow
                + 0.29 * hit
                + 0.312 * bark
                - 0.294 * bay
                - 0.774 * collapse,
            )
            @ Q(F, 0.123 * s * wind * cos(p) + 0.294 * hit + 0.226 * cast),
        )
    for i in range(4):
        key(
            f"Brush.{i}",
            Q(
                Z,
                0.189 * wind * sin(p - 0.666 * i)
                + 0.102 * bow
                + 0.266 * gather
                - 0.19 * cast
                - 0.319 * follow
                + 0.119 * hit
                + 0.141 * bay
                + 0.317 * collapse,
            )
            @ Q(
                R,
                0.063 * walk
                + 0.127 * bow
                + 0.173 * gather
                + 0.163 * cast
                + 0.064 * follow
                + 0.182 * hit
                + 0.146 * bark
                + 0.162 * bay
                + 0.218 * kneel
                + 0.117 * collapse,
            ),
        )
    for n, (a, k, h, q) in legs.items():
        rear = n.startswith("Hind")
        s = 1 if a.dot(R) > 0 else -1
        phase = s * (-1 if rear else 1)
        stepup = max(0, gait * phase) ** 2
        offset = P(s * 0.017 * stepup, -0.201 * walk * cos(p) * phase, 0.142 * stepup)
        tilt = 0.196 * stepup
        ankle = 0.174 * stepup
        if n == "Fore.1":
            # Fold across the braced paw. Open through the middle then
            # carry the shell out past the shoulder on the return.
            up = strike(19, 31, 44, 63)
            rake = strike(34, 43, 43, 56)
            side = strike(42, 49, 52, 63)
            tuck = strike(19, 32, 34, 44)
            offset += P(
                -0.34 * tuck - 0.256 * rake + 0.624 * side,
                -0.216 * tuck + 0.902 * rake + 0.018 * side,
                0.283 * up + 0.175 * rake + 0.091 * tuck,
            )
            tilt += 0.243 * tuck - 0.173 * rake + 0.043 * side
            ankle += 0.483 * tuck - 0.291 * rake + 0.065 * side
        else:
            advance = (
                setfoot
                if n == "Fore.-1"
                else strike(14, 25, 43, 54) if s > 0 else strike(23, 34, 53, 65)
            )
            arc = 3.999 * advance * (1 - advance)
            offset += P(
                0.047 * s * advance, (0.187 if rear else 0.399) * advance, 0.124 * arc
            )
            tilt += 0.173 * arc
        if not rear:
            offset += P(
                0.08 * s * kneel,
                0.236 * kneel,
                0.117 * limp * (s > 0) + 0.117 * 4 * kneel * (1 - kneel),
            )
            tilt += 0.22 * kneel
        else:
            offset += P(
                0.091 * s * collapse,
                0.268 * collapse,
                0.097 * 4 * collapse * (1 - collapse),
            )
            tilt += 0.323 * collapse
        cannon = Q(R, tilt)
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
        key(n + ".Foot", cannon.inverted() @ Q(R, ankle))


bake(rig, counts, pose)
