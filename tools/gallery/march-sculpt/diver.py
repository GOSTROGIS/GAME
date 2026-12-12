"""Paddlejaw Diver. Run on the restored Veil Coast Frontier blend at 24 fps."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert Path(bpy.data.filepath).stem == "paddlejaw_diver"
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(78913)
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


F = Q(Z, 0.942477796) @ (-Y)
R = Q(Z, 0.942477796) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


front = paint("Veil Coast Frontier", folder / "march-concepts/paddlejaw_diver.webp")
back = paint("Storm coat", folder / "march-back-paintings/paddlejaw_diver-rear.webp")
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


grey = material("Old ash", (0.123, 0.11, 0.103))
marl = material("Halite", (0.313, 0.283, 0.263))
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
pivot = P(0, 0, 0.802)
shoulder = P(0, 0.327, 0.717)
atlas = P(0, 0.683, 0.686)
muzzle = P(0, 1.341, 0.486)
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
hinge = P(0, 0.851, 0.579)
joint("Jaw", hinge, P(0, 1.294, 0.439), "Head")
legs = {}
eyes = {}
ears = {}
for s in sides:
    e = P(0.184 * s, 0.763, 0.762)
    f = e + P(0.026 * s, -0.045, 0.078)
    ears[s] = e, f
    joint(f"Ear.{s}", e, f, "Head")
    c = P(0.139 * s, 1.004, 0.737)
    eyes[s] = c
    joint(f"Lid.{s}", c, c + Z * 0.033, "Head")
    joint(f"Fan.{s}", P(0.158 * s, 1.003, 0.641), P(0.337 * s, 1.096, 0.599), "Head")
    joint(f"Water.{s}", P(0.087 * s, 1.285, 0.446), P(0.087 * s, 1.285, 0.253), "Jaw")
    for rear in (False, True):
        n = ("Hind." if rear else "Fore.") + str(s)
        if rear:
            a = P(0.156 * s, -0.476 + 0.029 * s, 0.826)
            k = P(0.227 * s, -0.323 + 0.035 * s, 0.474)
            h = P(0.221 * s, -0.557 + 0.061 * s, 0.233)
            q = P(0.234 * s, -0.494 + 0.106 * s, 0.092)
        else:
            a = P(0.211 * s, 0.341 + 0.037 * s, 0.719)
            k = P(0.355 * s, 0.223 + 0.046 * s, 0.456)
            h = P(0.409 * s, 0.446 + 0.061 * s, 0.189)
            q = P(0.378 * s, 0.593 + 0.094 * s, 0.092)
        legs[n] = a, k, h, q
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Cannon", h, q, n + ".Lower")
        joint(n + ".Foot", q, q + P(0, 0.168, -0.048), n + ".Cannon")
brush = [
    P(0, -0.626, 0.86),
    P(-0.039, -0.947, 0.694),
    P(-0.155, -1.173, 0.404),
    P(-0.34, -1.264, 0.158),
    P(-0.618, -1.111, 0.117),
    P(-0.821, -0.921, 0.107),
]
for i in range(5):
    joint(f"Brush.{i}", brush[i], brush[i + 1], f"Brush.{i-1}" if i else "Root")
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
neck = group("Neck")
head = group("Head")
jaw = group("Jaw")

lip = material("Dark gum", (0.051, 0.014, 0.011))
pink = material("Tongue", (0.149, 0.039, 0.031))
pearl = material("Canine", (0.603, 0.462, 0.338))


def node(p, r, w, m):
    oval(p, R * r, F * r, Z * r, m, w, 8, 5)


oyster = material("Oyster", (0.448, 0.394, 0.36))
silver = material("Silver", (0.53, 0.497, 0.48))
slate = material("Shingle", (0.093, 0.087, 0.093))
wet = material("Wet seal", (0.047, 0.041, 0.048))
amber = material("Hazel", (0.183, 0.081, 0.026))
rain = material("Water", (0.314, 0.292, 0.296))
for m in (rain, wet, silver, slate):
    m.roughness = 0.134 if m == rain else 0.371
    m.metallic = 0.233 if m == rain else 0.092


# The same spots continue from the painted skin into the raised guard hairs.
def fur(p, n, flow, w, r, light=0):
    d = p.dot(F)
    x = p.dot(R)
    pattern = (
        sin(51 * d + 3 * cos(28 * x)) + sin(35 * p.z + 9 * d) + cos(42 * x + 11 * p.z)
    )
    pale = pattern > 1.41 - light
    palette = (
        [marl, grey, oyster, silver, mink]
        if pale
        else [slate, gloss, grey, umber, seal, wet, wet]
    )
    q = p + flow * r + n * 0.029
    lock(p - 0.011 * n, q, r * 0.216, n, w, rng.choice(palette))
    if rng.random() < 0.49:
        tube(
            lambda t: p.lerp(q, t)
            + n * (0.007 + 0.018 * sin(pi * t))
            + 0.011 * flow * t,
            lambda t: 0.0033 * (1 - 0.921 * t),
            w,
            rng.choice(palette),
            4,
            3,
        )


outline = [
    (-0.807, 0.834, 0.044, 0.121),
    (-0.689, 0.813, 0.21, 0.271),
    (-0.526, 0.852, 0.276, 0.332),
    (-0.373, 0.903, 0.298, 0.353),
    (-0.241, 0.927, 0.282, 0.356),
    (-0.083, 0.883, 0.246, 0.341),
    (0.085, 0.785, 0.254, 0.328),
    (0.263, 0.697, 0.283, 0.31),
    (0.394, 0.661, 0.282, 0.272),
    (0.548, 0.657, 0.226, 0.212),
    (0.732, 0.658, 0.198, 0.164),
    (0.829, 0.669, 0.159, 0.124),
]


def coat(t, v):
    d, z, x, h = profile(outline, t)
    a = v * tau
    r = 0.008 * sin(12 * a + 11 * t) + 0.006 * cos(19 * a - 18 * t)
    p = P((x + r) * sin(a), d, z + (h + r) * cos(a))
    return (
        p,
        mix("Root", "Neck", ease((t - 0.701) / 0.262)),
        uv(
            143 + 247 * t - 20 * sin(a),
            219 - 58 * cos(a) + 26 * t - 55 * sin(1.26 * pi * t),
        ),
    )


grid(62, 47, coat, front)
for i in range(1843):
    t = rng.uniform(0.059, 0.941)
    v = rng.random()
    p, w, _ = coat(t, v)
    out = R * sin(v * tau) + Z * cos(v * tau)
    flow = -F - Z * (0.316 + 0.443 * sin(v * tau) ** 2)
    fur(p, out, flow, w, rng.uniform(0.038, 0.117), -0.209 if t < 0.721 else 0.27)


def tailweights(t):
    a = t * 5 - 0.5
    j = max(0, min(3, int(a)))
    return mix(f"Brush.{j}", f"Brush.{j+1}", ease(a - j))


def tail(t, v):
    a = tau * v
    center = path(brush, t)
    tangent = (path(brush, t + 0.001) - path(brush, t - 0.001)).normalized()
    dx = tangent.cross(Z).normalized()
    dy = tangent.cross(dx)
    r = 0.159 * (1 - t) ** 0.769 + 0.003
    return (
        center + dx * (r * sin(a)) + dy * (r * cos(a) * (0.957 - 0.233 * t)),
        tailweights(t),
        uv(421 + 46 * sin(t * pi) + 22 * sin(a), 168 + 329 * t),
    )


grid(54, 24, tail, back, True)
for i in range(451):
    t, v = rng.uniform(0.021, 0.961), rng.random()
    p, w, _ = tail(t, v)
    d = (p - path(brush, t)).normalized()
    flow = (path(brush, t + 0.01) - path(brush, t - 0.01)).normalized()
    fur(p, d, flow, w, rng.uniform(0.055, 0.112), -0.51)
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
                return (0.168 if rear else 0.129) * (
                    0.822 + 0.195 * sin(t * 3.55 + 0.283)
                )
            if i == 1:
                return 0.079 + 0.053 * (1 - t) ** 1.491
            return 0.077 + 0.009 * cos(tau * t)

        def muscle(t, v):
            m = mass(t)
            b = tau * v
            d = width * sin(b) + normal * cos(b) * (1.292 if i == 0 else 0.935)
            p = start.lerp(end, t) + m * d
            return (
                p,
                w,
                uv(
                    (147 if rear else 266) + (21 - i * 5) * sin(b),
                    211 + 54 * i + 41 * t + 8 * cos(b),
                ),
            )

        grid(13, 18, muscle, front, True)
        for b, t in [(start, 0), (end, 1)]:
            r = mass(t)
            oval(
                b,
                width * r,
                normal * r * 1.099,
                axis * r * 0.851,
                front,
                w,
                14,
                9,
                uv(151 if rear else 255, 237 + 41 * i + 33 * t),
            )
        for j in range([189, 109, 38][i]):
            t, v = rng.random(), rng.random()
            if i == 2 and t > 0.46:
                continue
            p, _, _ = muscle(t, v)
            d = (p - start.lerp(end, t)).normalized()
            fur(p, d, axis, w, rng.uniform(0.033, 0.079) if i != 2 else 0.036, -0.681)
    w = group(n + ".Foot")
    factor = 0.824 if rear else 1
    oval(
        q + P(0, 0.068, -0.021),
        R * 0.129 * factor,
        F * 0.136,
        Z * 0.066,
        front,
        w,
        21,
        14,
        uv(294, 394),
    )

    def digit(x, t):
        return q + P(
            factor * x * (0.031 + 0.043 * t),
            (0.256 - 0.037 * abs(x) ** 1.4) * t,
            0.019 * sin(t * pi) - 0.054 * t,
        )

    for j in range(5):
        x = j - 2
        toe = digit(x, 1)
        tube(
            lambda t: digit(x, t),
            lambda t: 0.039 - 0.008 * t + 0.005 * sin(t * 10),
            w,
            slate,
            14,
            9,
        )
        oval(toe, R * 0.029, F * 0.044, Z * 0.038, grey, w, 13, 8)
        tube(
            lambda t: toe + P(0.014 * x * t, 0.018 + 0.071 * t, 0.021 - 0.052 * t * t),
            lambda t: 0.022 * (1 - 0.929 * t),
            w,
            umber,
            10,
            7,
        )
        tube(
            lambda t: toe + P(0.014 * x * t, 0.018 + 0.066 * t, 0.039 - 0.061 * t * t),
            lambda t: 0.004 * (1 - 0.92 * t),
            w,
            marl,
        )
        if j < 4:

            def web(t, v):
                p = digit(x + v, t * (1 - 0.146 * sin(pi * v)))
                return p + Z * (0.016 - 0.043 * sin(v * pi) * t), w, (t, v)

            grid(11, 9, web, wet, True)
            tube(lambda v: web(1, v)[0], 0.004, w, grey)
# The eyes sit high above a broad, flat, scalloped palate.
rows = [
    (0.658, 0.687, 0.148, 0.123),
    (0.773, 0.689, 0.207, 0.164),
    (0.873, 0.686, 0.226, 0.159),
    (0.973, 0.662, 0.194, 0.131),
    (1.048, 0.641, 0.156, 0.107),
    (1.117, 0.611, 0.119, 0.077),
    (1.209, 0.556, 0.104, 0.047),
    (1.282, 0.524, 0.131, 0.037),
    (1.35, 0.509, 0.122, 0.031),
    (1.39, 0.501, 0.063, 0.019),
    (1.395, 0.498, 0.006, 0.003),
]


def skull(t, v):
    d, z, r, h = profile(rows, t)
    a = tau * v
    return (
        P(r * sin(a), d, z + h * cos(a)),
        head,
        uv(
            357 + 183 * t + 26 * sin(a),
            215 + 92 * t - 21 * cos(a) + 6 * sin(5 * a + t * 9),
        ),
    )


grid(54, 39, skull, front)
for i in range(769):
    t, v = rng.uniform(0.047, 0.511), rng.random()
    p, w, _ = skull(t, v)
    if min((p - c).length for c in eyes.values()) < 0.059:
        continue
    fur(
        p,
        R * sin(tau * v) + Z * cos(tau * v),
        -F - Z * 0.23,
        w,
        rng.uniform(0.022, 0.067),
        0.797,
    )
lower = [
    (0.816, 0.582, 0.089, 0.031),
    (0.933, 0.561, 0.147, 0.047),
    (1.094, 0.512, 0.122, 0.036),
    (1.209, 0.468, 0.113, 0.026),
    (1.289, 0.447, 0.131, 0.022),
    (1.358, 0.447, 0.113, 0.021),
    (1.383, 0.448, 0.012, 0.01),
]


def chin(t, v):
    d, z, r, h = profile(lower, t)
    a = tau * v
    return (
        P(r * sin(a), d, z + h * cos(a)),
        jaw,
        uv(435 + 129 * t + 9 * sin(a), 281 + 42 * t - 16 * cos(a)),
    )


grid(41, 36, chin, front)
oval(P(0, 1.178, 0.503), R * 0.101, F * 0.151 - Z * 0.048, Z * 0.017, pink, jaw)
oval(P(0, 1.107, 0.675), R * 0.083, F * 0.043 - Z * 0.021, Z * 0.029, wet, head, 21, 13)
for s in sides:
    side = s * R
    c = eyes[s]
    out = (0.691 * side + 0.598 * F + 0.393 * Z).normalized()
    across = (F - out * out.dot(F)).normalized()
    up = out.cross(across) * (-s)
    oval(c, across * 0.061, out * 0.022, up * 0.041, ink, head)
    oval(c + out * 0.012, across * 0.037, out * 0.024, up * 0.029, amber, head)
    oval(c + out * 0.027, across * 0.022, out * 0.015, up * 0.023, jet, head)
    node(c + out * 0.041 + up * 0.011 + across * 0.008, 0.0061, head, silver)
    node(c + out * 0.039 - up * 0.002 - across * 0.014, 0.0029, head, shine)
    for j in [-1, 1]:

        def rim(t):
            return (
                c
                + across * 0.049 * cos(t * pi)
                + out * (0.011 + 0.021 * sin(t * pi))
                + up * (0.028 * j * sin(t * pi) - 0.008 * cos(pi * t))
            )

        tube(
            rim,
            lambda t: 0.006 + 0.005 * sin(pi * t),
            group(f"Lid.{s}") if j > 0 else head,
            seal,
            17,
        )
        tube(
            lambda t: rim(t) + up * 0.014 * j - out * 0.007,
            0.012,
            head,
            gloss if j > 0 else grey,
            18,
        )
        for i in range(17):
            p = rim(rng.random()) + up * 0.017 * j
            lock(
                p,
                p - F * 0.052 + up * rng.uniform(0.011, 0.033) * j,
                0.007,
                out,
                head,
                rng.choice([marl, slate, silver, mink]),
            )
    nostril = P(0.041 * s, 1.134, 0.676)
    oval(nostril, side * 0.023, F * 0.013, Z * 0.016, ink, head)
    tube(
        lambda t: nostril
        + side * 0.024 * cos(pi * t)
        + F * 0.011
        + Z * 0.016 * sin(pi * t),
        0.004,
        head,
        grey,
        12,
    )
    e, f = ears[s]
    c = e.lerp(f, 0.317)
    axis = (side + F * 0.436 + Z * 0.281).normalized()
    up = (Z - axis * Z.dot(axis)).normalized()
    tangent = axis.cross(up)
    w = group(f"Ear.{s}")
    oval(c, up * 0.068, tangent * 0.057, axis * 0.032, front, w, 17, 10, uv(408, 241))
    oval(c + axis * 0.022, up * 0.043, tangent * 0.037, axis * 0.018, umber, w)
    tube(
        lambda u: c
        + axis * 0.034
        + (up * 0.054 * cos(tau * u) + tangent * 0.037 * sin(tau * u)),
        0.011,
        w,
        chestnut,
        17,
        7,
    )
    tube(
        lambda u: c
        + axis * 0.039
        + up * 0.028 * cos(pi * u)
        + tangent * 0.025 * sin(pi * u),
        0.006,
        w,
        mink,
        13,
    )
    for i in range(18):
        p = c + axis * 0.026 + up * 0.051 * cos(i) + tangent * 0.043 * sin(i)
        lock(
            p,
            p - F * 0.042 + Z * 0.022,
            0.009,
            axis,
            w,
            rng.choice([slate, marl, mink]),
        )
    for i in range(23):
        r = rng.uniform(0.087, 0.227)
        a = rng.uniform(0.276, 0.649)
        p = P(0.145 * s, 1.006 + rng.uniform(-0.017, 0.058), rng.uniform(0.613, 0.671))
        node(p, 0.006, head, grey)
        tube(
            lambda t: p
            + P(
                s * r * t,
                0.128 * t - 0.146 * t * t,
                0.061 * t - a * r * t * t - 0.055 * t * t,
            ),
            lambda t: 0.003 * (1 - 0.87 * t),
            group(f"Fan.{s}"),
            rng.choice([oyster, ivory, marl, slate]),
            11,
            4,
        )
    for high in (True, False):
        w = head if high else jaw

        def gums(t):
            if high:
                return skull(0.348 + 0.629 * t, s * (0.331 - 0.059 * t))[0]
            return chin(0.219 + 0.739 * t, s * 0.193)[0]

        tube(gums, lambda t: 0.013 - 0.006 * t, w, lip, 39, 7)
        for i in range(19):
            p = gums((i + 0.16 + 0.37 * high) / 19)
            h = rng.uniform(0.014, 0.027)
            tube(
                lambda t: p + P(0.003 * s * t, 0.006 * t, h * t * (-1 if high else 1)),
                lambda t: 0.008 - 0.007 * t,
                w,
                pearl if i % 3 else mink,
                6,
                5,
            )
    for i in range(3):
        p = P((0.046 + 0.029 * i) * s, 1.346 - 0.043 * i, 0.439 + 0.014 * i)
        h = rng.uniform(0.052, 0.176)
        w = group(f"Water.{s}")
        tube(
            lambda t: p + P(0, -0.017 * t, -h * t),
            lambda t: 0.007 - 0.0048 * sin(pi * t) ** 0.432,
            w,
            rain,
            13,
            5,
        )
        oval(p + P(0, -0.017, -h), R * 0.006, F * 0.006, Z * 0.013, silver, w, 7, 6)
for i in range(68):
    p, w, _ = skull(rng.uniform(0.544, 0.886), rng.uniform(-0.179, 0.179))
    node(p, rng.uniform(0.002, 0.006), w, rng.choice([mink, wet, grey]))
for i in range(289):
    t = rng.uniform(0.153, 0.469)
    v = rng.uniform(-0.126, 0.126)
    p, w, _ = skull(t, v)
    if min((p - c).length for c in eyes.values()) < 0.057:
        continue
    n = R * sin(tau * v) + Z * cos(tau * v)
    lock(
        p,
        p + P(0.009 * sin(i), -0.036, 0.017),
        0.009,
        n,
        w,
        rng.choice([grey, gloss, mink, slate, marl]),
    )

mesh = bpy.data.meshes.new("Pewter and shale")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Paddlejaw Diver · Veil Coast Frontier", mesh)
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
# Measure the weighted tail surface before export, including the coarse
# guard hairs. A height constraint on the final joint misses the curl.
import numpy as np

tail_ids = [i for i, row in enumerate(weights) if row[0][0].startswith("Brush.")]
rest_floor = min(verts[i].z for i in tail_ids)
samples = []
for j in range(5):
    points = []
    for k, i in enumerate(tail_ids):
        w = dict(weights[i]).get(f"Brush.{j}", 0)
        if w > 0:
            points.append((k, w, *(verts[i] - brush[j])))
    k, w, x, y, z = np.asarray(points).T
    samples.append((k.astype(int), w, x, y, z))


def slap_angle(height, rotations, target):
    raised = np.zeros(len(tail_ids))
    cross = np.zeros(len(tail_ids))
    origin = V((0, 0, 0))
    axis = (R - F * 0.481).normalized()
    for i, rot in enumerate(rotations):
        ids, w, x, y, z = samples[i]
        mat = rot.to_matrix()

        def component(j):
            return mat[j][0] * x + mat[j][1] * y + mat[j][2] * z + origin[j]

        raised[ids] += w * component(2)
        cross[ids] += w * (axis.x * component(1) - axis.y * component(0))
        origin += rot @ (brush[i + 1] - brush[i])
    # The tip may fold underneath itself. Always use the lowest point.
    low, high = -0.97, 1.19
    for _ in range(21):
        angle = 0.5 * (low + high)
        floor = height + (raised * cos(angle) + cross * sin(angle)).min()
        if floor < target:
            low = angle
        else:
            high = angle
    return Q(axis, high)


counts = (90, 30, 74, 17, 68, 52)


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    walk = name == "Move"
    gait = walk * sin(p)
    wind = 1 if idle or walk else 0.5 - 0.5 * cos(p)
    scent = beat("Idle", 0.049, 0.256, 0.349, 0.51) - beat(
        "Idle", 0.512, 0.639, 0.718, 0.946
    )
    sniff = beat("Idle", 0.111, 0.21, 0.259, 0.393) + beat(
        "Idle", 0.226, 0.362, 0.399, 0.523
    )

    def dive(a, b, c, d):
        return beat("Attack", a / 74, b / 74, c / 74, d / 74)

    first = dive(0, 14, 17, 28)
    coil = dive(12, 25, 26, 34)
    slap = dive(26, 30, 30, 36)
    wheel = dive(21, 34, 37, 48)
    charge = dive(34, 49, 49, 69)
    scoop = dive(37, 45, 46, 49)
    catch = dive(46, 49, 54, 61)
    slow = dive(49, 57, 59, 72)
    hit = beat("Hit", 0, 0.201, 0.254, 0.581)
    brace = beat("Hit", 0.206, 0.593, 0.634, 0.99)
    shake = beat("Victory", 0.011, 0.189, 0.365, 0.54)
    toss = beat("Victory", 0.347, 0.622, 0.738, 0.966)
    drag = beat("Yield", 0.013, 0.246, 0.286, 0.612)
    fold = beat("Yield", 0.213, 0.553)
    sink = beat("Yield", 0.557, 0.924)
    shift = P(
        0.052 * gait
        - 0.133 * first
        + 0.151 * wheel
        - 0.022 * charge
        - 0.074 * slow
        + 0.087 * hit
        - 0.042 * brace
        + 0.117 * shake * sin(p * 5)
        + 0.11 * fold,
        0.019 * walk * sin(2 * p)
        + 0.091 * first
        - 0.124 * coil
        - 0.131 * wheel
        + 0.428 * charge
        - 0.034 * slow
        - 0.096 * hit
        + 0.054 * brace
        - 0.103 * toss
        - 0.058 * drag
        - 0.071 * fold,
        -0.036 * gait * gait
        - 0.078 * first
        + 0.026 * coil
        - 0.059 * slap
        - 0.076 * wheel
        - 0.051 * charge
        - 0.068 * slow
        - 0.091 * hit
        - 0.066 * brace
        - 0.094 * shake
        + 0.034 * toss
        - 0.144 * drag
        - 0.127 * fold
        - 0.114 * sink,
    )
    rot = (
        Q(
            F,
            0.047 * gait
            + 0.12 * first
            - 0.136 * wheel
            + 0.08 * slow
            - 0.156 * hit
            + 0.127 * shake * sin(p * 5)
            - 0.136 * drag
            + 0.198 * sink,
        )
        @ Q(
            R,
            0.016 * wind * sin(p * 2)
            + 0.131 * first
            - 0.122 * coil
            + 0.054 * slap
            + 0.047 * wheel
            + 0.067 * charge
            + 0.097 * slow
            - 0.144 * hit
            + 0.123 * brace
            - 0.269 * toss
            + 0.113 * fold
            - 0.076 * sink,
        )
        @ Q(
            Z,
            0.065 * gait
            - 0.161 * first
            + 0.203 * wheel
            - 0.049 * slow
            + 0.164 * hit
            + 0.143 * shake * sin(p * 5)
            + 0.329 * fold,
        )
    )
    key("Root", rot, shift)
    key(
        "Neck",
        Q(
            Z,
            0.166 * scent
            - 0.093 * gait
            - 0.184 * first
            + 0.211 * wheel
            - 0.139 * slow
            + 0.158 * hit
            + 0.236 * shake * sin(p * 5)
            - 0.366 * fold,
        )
        @ Q(
            R,
            0.043 * idle * sin(2 * p)
            + 0.059 * sniff
            + 0.08 * first
            - 0.161 * coil
            - 0.044 * wheel
            - 0.117 * charge
            - 0.132 * slow
            - 0.116 * hit
            - 0.38 * toss
            + 0.051 * drag
            - 0.104 * fold
            + 0.098 * sink,
        ),
    )
    key(
        "Head",
        Q(
            F,
            0.143 * scent
            + 0.066 * gait
            + 0.171 * first
            - 0.282 * wheel
            - 0.148 * slap
            + 0.124 * slow
            - 0.312 * hit
            + 0.185 * shake * sin(p * 5)
            + 0.451 * sink,
        )
        @ Q(
            Z,
            0.174 * scent
            + 0.061 * gait
            + 0.118 * first
            - 0.063 * wheel
            + 0.281 * slow
            - 0.256 * hit
            + 0.288 * shake * sin(p * 5)
            - 0.177 * sink,
        )
        @ Q(
            R,
            0.037 * wind * sin(4 * p)
            + 0.066 * sniff
            - 0.249 * first
            + 0.189 * coil
            - 0.191 * wheel
            - 0.117 * charge
            - 0.289 * slow
            + 0.229 * hit
            - 0.114 * brace
            - 0.221 * toss
            + 0.049 * fold
            - 0.123 * sink,
        ),
    )
    key(
        "Jaw",
        Q(
            R,
            0.029 * wind * sin(p * 4)
            + 0.122 * coil
            + 0.075 * wheel
            + 0.327 * scoop
            - 0.046 * catch
            + 0.169 * hit
            + 0.083 * shake
            + 0.236 * toss
            - 0.02 * sink,
        ),
    )
    blink = beat("Idle", 0.46, 0.491, 0.507, 0.536) + beat(
        "Idle", 0.686, 0.714, 0.725, 0.751
    )
    for s in sides:
        key(f"Lid.{s}", Q(), -Z * 0.026 * (blink + slap + hit + sink))
        key(
            f"Ear.{s}",
            Q(
                Z,
                s
                * (
                    0.197 * wind * sin(3 * p + s)
                    - 0.236 * first
                    - 0.286 * slap
                    - 0.376 * charge
                    + 0.163 * slow
                    - 0.289 * hit
                    - 0.211 * fold
                ),
            )
            @ Q(
                F,
                s
                * (
                    0.163 * wind * sin(2 * p + s)
                    + 0.13 * scent * s
                    - 0.196 * charge
                    + 0.212 * toss
                ),
            ),
        )
        key(
            f"Fan.{s}",
            Q(
                Z,
                s
                * (
                    0.246 * sniff
                    - 0.162 * first
                    - 0.179 * coil
                    - 0.267 * wheel
                    - 0.422 * charge
                    + 0.245 * catch
                    + 0.121 * hit
                    + 0.226 * toss
                    - 0.143 * sink
                ),
            )
            @ Q(
                R,
                0.068 * wind * sin(4 * p)
                + 0.075 * slap
                - 0.193 * charge
                + 0.226 * slow,
            ),
        )
        key(
            f"Water.{s}",
            Q(
                F,
                0.21 * wind * sin(p * 3 + s)
                + 0.31 * first
                - 0.48 * wheel
                + 0.219 * slow
                + 0.39 * hit
                + 0.71 * shake * sin(5 * p)
                + 0.386 * fold,
            )
            @ Q(
                R,
                0.124 * wind * sin(p * 2 + s)
                + 0.309 * first
                - 0.336 * wheel
                + 0.426 * charge
                - 0.604 * scoop
                - 0.258 * slow
                - 0.231 * hit
                - 0.316 * toss
                - 0.798 * fold
                - 0.475 * sink,
            ),
        )
    # Counter the spine to lay the tail low over the wake. Flick up
    # on the first dive, slap the surface, then let the tip trail.
    base = pivot + shift + rot @ (brush[0] - pivot)
    lift = (
        0.019 * wind * (1 - cos(2 * p))
        + 0.233 * first
        + 0.684 * coil
        - 0.129 * slap
        + 0.166 * wheel
        + 0.231 * charge
        + 0.141 * slow
        + 0.181 * hit
        + 0.102 * brace
        + 0.29 * shake
        + 0.521 * toss
        + 0.184 * drag
        + 0.037 * fold
        + 0.097 * sink
    )
    yaw = (
        0.157 * wind * sin(p)
        - 0.284 * first
        + 0.247 * coil
        + 0.138 * wheel
        - 0.353 * charge
        + 0.117 * slow
        - 0.212 * hit
        + 0.244 * shake * sin(p * 5)
        + 0.365 * fold
    )
    rotations = [Q(Z, yaw)]
    for i in range(1, 5):
        ripple = dive(6 + i * 3, 14 + i * 3, 19 + i * 2, 29 + i)
        rotations.append(
            rotations[-1]
            @ Q(
                Z,
                0.153 * wind * sin(p - 0.784 * i)
                + 0.208 * ripple
                - 0.198 * charge
                + 0.182 * slow
                + 0.148 * hit
                + 0.228 * shake * sin(5 * p - 0.48 * i)
                + 0.215 * fold,
            )
            @ Q(R, 0.102 * ripple + 0.096 * charge + 0.109 * toss + 0.036 * sink)
        )
    pitch = slap_angle(
        base.z,
        rotations,
        0.0003 * slap + (1 - slap) * (rest_floor + 0.84 * (lift + 0.129 * slap)),
    )
    key("Brush.0", rot.inverted() @ pitch @ rotations[0])
    for i in range(1, 5):
        key(f"Brush.{i}", rotations[i - 1].inverted() @ rotations[i])
    for n, (a, k, h, q) in legs.items():
        rear = n.startswith("Hind")
        s = 1 if a.dot(R) > 0 else -1
        phase = s * (-1 if rear else 1)
        stepup = max(0, gait * phase) ** 2
        offset = P(s * 0.021 * stepup, -0.146 * walk * cos(p) * phase, 0.101 * stepup)
        tilt = 0.09 * stepup
        ankle = 0.117 * stepup
        if rear:
            plant = dive(19 + s * 6, 30 + s * 6, 55 + s * 6, 66 + s * 6)
            offset += P(
                0.067 * s * plant, 0.182 * plant, 0.068 * 4 * plant * (1 - plant)
            )
            offset += P(0.124 * s * sink, 0.098 * sink, 0.07 * 4 * sink * (1 - sink))
            tilt += 0.199 * sink
        else:
            plant = dive(3, 14, 18, 30) if s == -1 else dive(18, 28, 31, 42)
            land = dive(32 + s * 3, 44 + s * 3, 53 + s * 3, 68 + s * 3)
            arc = 4 * (plant * (1 - plant) + land * (1 - land))
            offset += P(
                0.113 * s * plant + 0.092 * s * land,
                0.153 * plant + 0.466 * land,
                0.122 * arc,
            )
            offset += P(0.13 * s * fold, 0.034 * fold, 0.104 * 4 * fold * (1 - fold))
            tilt += 0.137 * arc + 0.136 * fold
            ankle += 0.121 * arc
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
