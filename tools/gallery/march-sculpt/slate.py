"""Slate Vein Skitter. Hearthmere Underways | layered shale and a branching gular light."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 7042
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(642)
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
            (
                patch[0] + 0.033 * cos(a) * sin(pi * u),
                patch[1] + 0.028 * sin(a) * sin(pi * u) + 0.041 * (u - 0.5),
            ),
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


front = paint("Slate shale", folder / "march-concepts/slate_vein_skitter.webp")
rear = paint(
    "Broken seams", folder / "march-back-paintings/slate_vein_skitter-rear.webp"
)
for m in (front, rear):
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Specular IOR Level"].default_value = 0.317
    shader.inputs["Roughness"].default_value = 0.472
vein = material("White veins", (0.643, 0.461, 0.273))
phosphor = material("Phosphor root", (0.981, 0.732, 0.32))
phosphor.use_nodes = True
shader = phosphor.node_tree.nodes["Principled BSDF"]
shader.inputs["Emission Color"].default_value = (1, 0.656, 0.199, 1)
shader.inputs["Emission Strength"].default_value = 2.897
stone = material("Exposed layer", (0.127, 0.107, 0.083))
dark = material("Fault line", (0.022, 0.017, 0.014))


def tex(x, y):
    return (x / 560, 1 - y / 560)


sand = material("Stone", (0.112, 0.092, 0.078))
pale = material("Chalk", (0.227, 0.179, 0.134))
shadow = material("Undercoat", (0.037, 0.027, 0.028))
gilt = material("Ochre", (0.224, 0.127, 0.062))
nail = material("Hook", (0.059, 0.032, 0.021))
black = material("Pupil", (0.006, 0.003, 0.002))
iris = material("Obsidian iris", (0.067, 0.038, 0.019))
white = material("Reflection", (0.956, 0.901, 0.827))
lip = material("Lip", (0.067, 0.029, 0.016))
palate = material("Mouth", (0.096, 0.012, 0.011))
pink = material("Tongue", (0.269, 0.044, 0.031))
ivory = material("Ivory tooth", (0.796, 0.636, 0.43))
for m in (nail, black, iris):
    m.roughness = 0.151
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = V((0, 0, 0))
bones["Root"].tail = Z * 0.211


def joint(n, a, b, parent="Root"):
    j = bones.new(n)
    j.head = a
    j.tail = b
    j.parent = bones[parent]


sides = (-1, 1)
root = V((0, 0.083, 0.403))
neck = V((0, -0.291, 0.608))
head = V((0, -0.659, 1.011))
hinge = head + V((0, -0.054, -0.029))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.166
joint("Neck", neck, head)
joint("Head", head, head - Y * 0.327 + Z * 0.141, "Neck")
joint("Jaw", hinge, hinge - Y * 0.331 + Z * 0.096, "Head")
joint("Dewlap", hinge, hinge + Y * 0.101 - Z * 0.286, "Neck")
legs = {}
eyes = {}
for s in sides:
    k = f".{s}"
    eyes[s] = head + V((s * 0.136, -0.168, 0.098))
    joint("Trace" + k, head + X * s * 0.149, head + X * s * 0.155 - Y * 0.214, "Head")
    joint("Gill" + k, neck + X * s * 0.172, head + X * s * 0.147, "Neck")
    joint("Eye" + k, eyes[s], eyes[s] - Y * 0.051, "Head")
    for f in sides:
        n = ("Fore" if f < 0 else "Hind") + k
        if f < 0:
            a, b, h = (
                V((s * 0.154, -0.284, 0.537)),
                V((s * 0.473, -0.191, 0.326)),
                V((s * 0.369, -0.501, 0.074)),
            )
        else:
            a, b, h = (
                V((s * 0.194, 0.338, 0.279)),
                V((s * 0.481, 0.121, 0.316)),
                V((s * 0.509, 0.552, 0.069)),
            )
        joint(n, a, b)
        joint(n + ".Lower", b, h, n)
        joint(n + ".Foot", h, h - Y * 0.157 - Z * 0.044, n + ".Lower")
        legs[n] = (a, b, h, s, f)
# Cross sections run from the muzzle base to the long return of the tail.
spine = [
    head,
    V((0, -0.488, 0.822)),
    neck,
    V((0, -0.11, 0.484)),
    V((0, 0.174, 0.359)),
    V((0, 0.411, 0.294)),
    V((-0.016, 0.648, 0.267)),
    V((0.034, 0.962, 0.227)),
    V((0.232, 1.218, 0.188)),
    V((0.519, 1.343, 0.153)),
    V((0.861, 1.329, 0.133)),
    V((1.094, 1.19, 0.082)),
    V((1.157, 0.894, 0.069)),
    V((1.096, 0.579, 0.071)),
    V((0.938, 0.264, 0.048)),
]
widths = [
    0.146,
    0.167,
    0.205,
    0.229,
    0.247,
    0.229,
    0.166,
    0.139,
    0.119,
    0.094,
    0.071,
    0.053,
    0.037,
    0.021,
    0.002,
]


def center(t):
    return smooth(spine, t)


def tag(i):
    return "Tail" if i == 0 else f"Tail.{i}"


for i in range(18):
    joint(
        tag(i),
        center(5 + i * 0.5),
        center(5 + (i + 1) * 0.5),
        "Root" if i == 0 else tag(i - 1),
    )
joint("Gular", hinge, hinge - Y * 0.067 - Z * 0.264, "Dewlap")
bpy.ops.object.mode_set(mode="OBJECT")
rngf = rng.uniform


def bead(p, r, m, w, n=8):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def line(p, q, r, w, m, steps=1, l=5, arc=Z * 0):
    tube(lambda t: p.lerp(q, t) + arc * sin(pi * t), r, w, m, steps, l)


def bristle(p, d, r, w, m, curve=-Z * 0.006):
    line(p, p + d, lambda t: r * (1 - t) ** 1.58 + 0.00009, w, m, 3, 4, curve)


def hoop(p, d, r, t, w, m):
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    tube(lambda u: p + r * (a * cos(tau * u) + b * sin(tau * u)), t, w, m, 17, 6)


body = group("Root")
skull = group("Head")
jaw = group("Jaw")


def tendon(t):
    if t < 0.624:
        return mix("Head", "Neck", ease((t + 0.147) / 0.771))
    if t < 2.407:
        return mix("Neck", "Root", ease((t - 1.61) / 0.797))
    if t < 5.181:
        return mix("Root", "Tail", ease((t - 4.753) / 0.428))
    pos = min(17, (t - 5) * 2)
    j = int(pos)
    return (
        group(tag(17))
        if j >= 17
        else mix(tag(j), tag(j + 1), ease((pos - j - 0.618) / 0.382))
    )


def trunk(t, u, h=0):
    p = center(t)
    d = (center(t + 0.0001) - center(t - 0.0001)).normalized()
    x = d.cross(Z).normalized()
    n = x.cross(d)
    radius = smooth(widths, t)
    ratio = 1.152 - 0.288 * ease((t - 1) / 3) + 0.113 * ease((t - 5) / 2)
    return p + ((radius + h) * sin(u)) * x + ((radius * ratio + h) * cos(u)) * n


grid(
    159, 28, lambda t, v: (trunk(t * 14, tau * v), tendon(t * 14), (v, t)), shadow, True
)

# The dorsal plates overhang like chips of quarried slate. Each slab
# carries its own dark cleavage and a narrow, ragged break along the edge.
for i in range(31):
    t = smooth([0.018, 2.977, 5.891, 8.84, 11.184, 12.821, 13.898], 6 * i / 31)
    step = smooth([0.527, 0.454, 0.519, 0.432, 0.341, 0.189, 0.091], 6 * i / 31)
    r = smooth(widths, t)
    for j in range(-4, 5):
        a = j * 0.401
        x0 = 281 + 39 * sin(a) + rngf(-17, 17)
        y0 = 141 + 117 * t / 14 + rngf(-17, 14)
        long = step * rngf(1.477, 1.682)
        seed = rngf(0.067, 0.961)

        def sheet(u, v):
            edge = (v - 0.5) * 2
            width = 0.313 + 0.028 * cos(13 * u + seed)
            width *= 1 - 0.177 * u - 0.207 * ease((u - 0.861) / 0.139)
            chip = 0.029 * sin(33 * v + seed * 4) + 0.046 * cos(14 * v + seed)
            end = 1 - 0.207 * abs(edge) + chip
            z = min(13.995, t + long * (u * end - 0.196 - abs(j) * 0.067))
            angle = a + width * edge + 0.061 * u * sin(seed * 17)
            depth = (
                (0.012 + 0.142 * u + 0.044 * (1 - abs(edge)) + 0.034 * sin(u * pi))
                * r
                * (1.15 - 0.113 * abs(j))
            )
            # Shoulder and hip shelves break away at different angles.
            ledge = max(0, 1 - min(abs(t - 2.84), abs(t - 5.06)) / 1.17)
            if abs(j) in (2, 3, 4):
                depth += (
                    r * ledge * u**1.52 * (0.23 + 0.17 * seed) * (1 - 0.26 * abs(edge))
                )
                angle += (0.091 if j < 0 else -0.091) * ledge * u
            return trunk(z, angle, depth), tendon(z), tex(x0 + 12 * edge, y0 + 22 * u)

        grid(8, 9, sheet, rear, True)
        for v in (0.011, 0.992):
            tube(
                lambda u: sheet(u, v)[0],
                lambda u: r * (0.013 + 0.008 * u),
                lambda u: sheet(u, v)[1],
                dark,
                8,
                4,
            )
        tube(lambda v: sheet(1, v)[0], r * 0.018, lambda v: sheet(1, v)[1], stone, 9, 4)
        if j % 3 == 0:
            tube(
                lambda u: sheet(0.282 + 0.715 * u, 0.531 + 0.031 * sin(u * 17))[0],
                lambda u: r * 0.013 * u + 0.0002,
                lambda u: sheet(0.282 + 0.715 * u, 0.531)[1],
                stone,
                8,
                4,
            )
# Low rounded flank scales join the dorsal sheets to the belly.
for i in range(35):
    t = 0.117 + i * 0.327
    for s in sides:
        for j in range(4):
            a = s * (1.796 + j * 0.334)

            def ventral(u, v):
                z = t + 0.384 * u
                k = a + (v - 0.5) * 0.429 * sin(pi * u) ** 0.423
                return (
                    trunk(z, k, 0.009 * sin(pi * u) * sin(pi * v)),
                    tendon(z),
                    tex(243 + 17 * v, 274 + 19 * u),
                )

            grid(5, 4, ventral, front, True)
# Sprawling limbs with scaled knuckles and five independently curved toes
# on each pad. The sole under the penultimate joint bears the load.
for n, (a, b, h, s, end) in legs.items():
    for j, (p, q, r0, r1) in enumerate(
        [(a, b, 0.111 if end < 0 else 0.147, 0.076), (b, h, 0.081, 0.047)]
    ):
        w = group(n if j == 0 else n + ".Lower")
        d = (q - p).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)

        def limb(u, v, relief=0):
            r = r0 * (1 - u) + r1 * u + sin(pi * u) * (0.016 - j * 0.009) + relief
            return p.lerp(q, u) + r * (x * cos(v) + y * sin(v))

        grid(16, 18, lambda t, v: (limb(t, v * tau), w, (v, t)), shadow)
        for c, r in ((p, r0), (q, r1)):
            oval(c, X * r, Y * r, Z * r, front, w, 13, 9, tex(203, 311))
        for i in range(7 if not j else 9):
            count = 10 if i < 4 else 8
            for z in range(count):

                def scale(t, v):
                    u = (i + t * 1.151 - 0.093) / (9 if j else 7)
                    a = tau * (z + 0.5 * (i % 2) + (v - 0.5) * 1.078) / count
                    r = 0.0031 + 0.0061 * sin(pi * v) * sin(pi * t)
                    return (
                        limb(u, a, r),
                        w,
                        tex(191 + 11 * sin(a) + 6 * v, 289 + 27 * u + 6 * t),
                    )

                grid(3, 4, scale, front)
    w = group(n + ".Foot")
    oval(
        h - Z * 0.021 - Y * 0.021,
        X * 0.079,
        Y * 0.104,
        Z * 0.041,
        front,
        w,
        16,
        9,
        tex(197, 307),
    )
    for i in range(5):
        a = (-0.511 + 0.339 * i) if end < 0 else (-0.331 + 0.357 * i)
        d = V((s * sin(a), -cos(a), 0))
        p = h + X * s * (i - 2) * 0.021 - Y * 0.056 - Z * 0.026
        q = p + d * (0.093 + 0.034 * (2 - abs(i - 2)))
        q.z = 0.0163
        line(p, q, lambda t: 0.022 - 0.008 * t, w, sand, 7, 8, Z * 0.017)
        for m in range(4):
            f = m / 4
            bead(
                p.lerp(q, f) + Z * (0.016 * sin(pi * f)),
                0.0225 - 0.006 * f,
                pale if m == 1 else sand,
                w,
                9,
            )
        oval(q, X * 0.017, Y * 0.021, Z * 0.016, front, w, 11, 8, tex(175, 297))
        tube(
            lambda t: q + d * 0.068 * t + Z * (0.037 * sin(pi * t) - 0.0142 * t),
            lambda t: 0.012 * (1 - t) ** 0.821 + 0.00041,
            w,
            nail,
            10,
            7,
        )
# Upturned head. A folded pouch hangs below the jaw.
sections = [
    (0.081, 0.034, 0.12, 0.147),
    (0.001, 0.037, 0.167, 0.117),
    (-0.107, 0.066, 0.164, 0.115),
    (-0.193, 0.108, 0.139, 0.089),
    (-0.283, 0.139, 0.103, 0.077),
    (-0.361, 0.154, 0.083, 0.061),
    (-0.403, 0.161, 0.058, 0.046),
    (-0.418, 0.159, 0.013, 0.014),
]


def skullpoint(t, v):
    y, z, r, h = [smooth([p[i] for p in sections], t * 7) for i in range(4)]
    p = V((r * sin(v), y, z + h * cos(v)))
    p.z = max(p.z, -0.064 - 0.48 * y)
    return head + p


def seam(t, s):
    p = skullpoint(t, 1.397 * s)
    p.z = head.z - 0.064 - 0.48 * (p.y - head.y)
    return p


grid(
    43,
    32,
    lambda t, v: (
        skullpoint(t, v * tau),
        skull,
        tex(381 + 89 * t, 161 - 26 * t - 6 * cos(tau * v)),
    ),
    front,
    True,
)


def mandible(t, v):
    q = seam(t * 0.851 + 0.091, 1)
    a = tau * v
    p = q + V((0, 0.011, -0.038 + 0.034 * cos(a)))
    p.x = q.x * 0.931 * sin(a)
    return p, jaw, tex(383 + 84 * t, 174 - 36 * t + 7 * cos(a))


grid(37, 26, mandible, front, True)
# Close the upturned muzzle at both ends, including the exposed chin.
for edge in (0, 1):

    def cap(t, v):
        p = mandible(edge, v)[0]
        center = (mandible(edge, 0)[0] + mandible(edge, 0.5)[0]) * 0.5
        return (
            center.lerp(p, t) + Y * 0.008 * (1 - t) * (1 - 2 * edge),
            jaw,
            tex(390 + edge * 64 + t * 11, 166 - edge * 26 + 8 * v),
        )

    grid(4, 23, cap, front, edge == 1)
oval(
    head + V((0, -0.411, 0.159)),
    X * 0.034,
    Y * 0.011,
    Z * 0.022,
    front,
    skull,
    19,
    11,
    tex(472, 135),
)
oval(
    head + V((0, 0.038, 0.036)),
    X * 0.158,
    Y * 0.122,
    Z * 0.154,
    front,
    skull,
    19,
    11,
    tex(394, 164),
)

oval(
    head + V((0, -0.347, 0.076)),
    X * 0.079,
    Y * 0.061,
    Z * 0.031,
    front,
    jaw,
    17,
    10,
    tex(439, 149),
)


def floor(t, v):
    q = seam(0.08 + t * 0.876, 1)
    q.x *= 2 * v - 1
    return q - Z * 0.004, skull, (v, t)


grid(34, 14, floor, palate)
oval(
    head + V((0, -0.262, 0.054)),
    X * 0.059,
    Y * 0.089 + Z * (-0.043),
    Z * 0.012,
    pink,
    jaw,
    19,
    9,
)
for i in range(13):
    u = 0.101 + i * 0.067
    for j in range(12):
        a = (j - 5.5 + 0.471 * (i % 2)) * 0.256
        p = skullpoint(u, a)
        if abs(p.y - head.y + 0.168) < 0.069 and abs(p.z - head.z - 0.098) < 0.054:
            continue

        def plate(t, v):
            q = skullpoint(u + 0.081 * (t - 0.5), a + (v - 0.5) * 0.303)
            n = V((sin(a), 0.291 * cos(a), cos(a)))
            return (
                q + n * (0.002 + 0.006 * sin(pi * t) * sin(pi * v)),
                skull,
                tex(389 + 75 * u + 7 * v, 157 - 27 * u + 7 * t),
            )

        grid(4, 4, plate, front, True)
for s in sides:
    k = f".{s}"

    def furl(t, v):
        a = seam(0.082 + 0.232 * t, s)
        return a - X * s * 0.026 - Z * 0.039 * v, mix("Head", "Jaw", v), (t, v)

    grid(9, 6, furl, palate)
    tube(lambda t: seam(0.157 + 0.776 * t, s), 0.0058, skull, lip, 27, 6)
    tube(lambda t: mandible(t, 0.246 * s)[0] + Z * 0.019, 0.005, jaw, sand, 24, 6)
    for j in range(13):
        t = 0.212 + 0.052 * j
        p = seam(t, s)
        oval(
            p + Z * 0.017,
            X * 0.009,
            Y * 0.024 + Z * (-0.011),
            Z * 0.014,
            front,
            skull,
            10,
            6,
            tex(398 + 4 * j, 158 - j),
        )
        q = p - X * s * 0.017
        bristle(q, -Z * 0.028 - Y * 0.003, 0.0061, skull, ivory)
    begin = len(verts)
    # Bronzed orbital plates and round, deep-set eyes.
    w = group("Eye" + k)
    p = eyes[s]
    d = V((s * 0.902, -0.397, 0.144)).normalized()
    x = Z.cross(d).normalized()
    y = d.cross(x)
    oval(p, x * 0.059, y * 0.049, d * 0.033, lip, skull, 18, 12)
    bead(p + d * 0.016, 0.039, iris, w, 21)
    oval(p + d * 0.049, x * 0.023, y * 0.025, d * 0.011, black, w, 21, 15)
    for j in range(19):
        a = tau * j / 19
        r = x * cos(a) + y * sin(a)
        line(
            p + d * 0.049 + r * 0.021,
            p + d * 0.035 + r * 0.033,
            0.00097,
            w,
            gilt,
            4,
            4,
            d * 0.002,
        )
    for j in (1, -1):

        def lid(t):
            return (
                p
                + x * cos(t * pi) * 0.053
                + y * (0.028 * j * sin(pi * t) + s * 0.015 * cos(pi * t))
                + d * (0.026 + 0.016 * sin(pi * t))
            )

        tube(lid, 0.0069, skull, lip, 19, 6)
        tube(lambda t: lid(t) + y * 0.014 * j, 0.0119, skull, sand, 19, 6)
        if j == 1:
            tube(
                lambda t: lid(t) + y * 0.031 - d * 0.009,
                lambda t: 0.014 + 0.011 * sin(pi * t),
                skull,
                pale,
                19,
                7,
            )
    bead(p + d * 0.058 + y * 0.011 - x * 0.008, 0.0069, white, w)
    bead(p + d * 0.057 + y * 0.015 + x * 0.005, 0.0031, white, w)
    for i in range(begin, len(verts)):
        verts[i] = p + (verts[i] - p) * 0.82
    for q, r in [
        (skullpoint(0.724, 0.986 * s) + d * 0.006, 0.014),
        (head + V((s * 0.161, -0.018, 0.019)), 0.024),
    ]:
        oval(q, x * r, y * r * 0.779, d * 0.012, black, skull, 15, 9)
        tube(
            lambda t: q + r * (x * cos(tau * t) + y * 0.86 * sin(tau * t)) + d * 0.004,
            0.0037,
            skull,
            sand,
            17,
            5,
        )


# Side channels rise together with the midline. Even when the chin
# presses flat, both sides of the jaw still reveal the warning.
for s in sides:
    x = X * s
    for heat in (False, True):
        w = group(f"Trace.{s}") if heat else skull

        def cheekline(u):
            return (
                seam(0.113 + 0.754 * u, s) + Z * 0.011 + x * (-0.018 if heat else 0.001)
            )

        tube(
            cheekline, 0.0068 if heat else 0.0021, w, phosphor if heat else vein, 29, 6
        )
        for j in range(7):
            u = 0.052 + 0.113 * j
            line(
                cheekline(u),
                cheekline(u + 0.042) + Z * 0.026 - Y * 0.008,
                0.0043 if heat else 0.0023,
                w,
                phosphor if heat else vein,
                4,
                5,
                x * 0.003,
            )

        def nerve(t, a):
            return trunk(t, s * a, -0.031 if heat else 0.013)

        def skinbind(t):
            return tuple(
                (f"Gill.{s}" if b == "Neck" and heat else b, val)
                for b, val in tendon(t)
            )

        def divide(a, b, r):
            def at(t):
                u, v = a.lerp(b, t)
                return nerve(u, v + 0.021 * sin(t * pi) * cos(6 * t))

            tube(
                at,
                lambda t: r * (1 - 0.338 * t),
                lambda t: skinbind(a.lerp(b, t).x),
                phosphor if heat else vein,
                19,
                6,
            )

        divide(V((0.129, 1.785)), V((2.304, 2.519)), 0.009 if heat else 0.0057)
        for j in range(6):
            a = V((0.431 + j * 0.317, 1.887 + j * 0.107))
            b = a + V((-0.364, -0.33 - 0.069 * j))
            divide(a, b, 0.0065 if heat else 0.0039)
            divide(
                a.lerp(b, 0.53),
                a.lerp(b, 0.53) + V((0.136, -0.419)),
                0.0051 if heat else 0.0033,
            )
            divide(a, a + V((-0.182, 0.306)), 0.0041 if heat else 0.003)


def pouch(t, v):
    p = (hinge - Y * 0.081).lerp(neck, t)
    a = (2 * v - 1) * 1.739
    r = 0.147 + 0.058 * t
    p += V(
        (
            r * sin(a),
            -0.092 * cos(a) - 0.007 * cos(v * 38),
            -0.063 - 0.047 * sin(pi * t),
        )
    )
    # Follow the inner rim of the moving jaw right up to the hinge.
    m = 2 * v - 1
    rim = mandible(0.546 - 0.295 * m * m, 0.5 - 0.196 * m)[0]
    rim.z += 0.009
    blend = ease(t / 0.365)
    return (
        p.lerp(rim, 1 - blend),
        mix("Jaw", "Dewlap", blend),
        tex(439 + 17 * v - 68 * t, 156 + 89 * t),
    )


grid(23, 28, pouch, front, True)
for edge in (0, 1):

    def cheek(t, u):
        p, w, uv = pouch(t, edge)
        q = hinge.lerp(neck, t) + Z * 0.018
        return p.lerp(q, u), w, uv

    grid(18, 5, cheek, sand, edge == 1)


# A pale branching lacuna beneath the chin. The emissive channel moves
# just through the skin at peak pressure, following the same jaw weights.
def vessel(a, b, r, sign):
    def at(t, hot):
        u, v = a.lerp(b, t)
        v += sign * 0.011 * sin(pi * t) * sin(t * 6)
        q, w, _ = pouch(u, v)
        n = V((sin((v - 0.5) * 2.34), -0.87, -0.49)).normalized()
        if hot:
            bind = tuple(("Gular" if label == "Dewlap" else label, k) for label, k in w)
            return q - n * 0.016, bind
        return q + n * 0.004, w

    for hot in (False, True):
        tube(
            lambda t: at(t, hot)[0],
            lambda t: r * (1 - 0.431 * t),
            lambda t: at(t, hot)[1],
            phosphor if hot else vein,
            13,
            6,
        )


vessel(V((0.994, 0.5)), V((0.023, 0.5)), 0.012, 1)
for s in sides:
    for j in range(5):
        t = 0.984 - 0.141 * j
        v = 0.489 - 0.047 * j
        start = V((t, 0.5))
        mid = V((t - 0.154, 0.5 + s * v * 0.572))
        end = V((t - 0.301, 0.5 + s * v))
        vessel(start, mid, 0.0081, s)
        vessel(mid, end, 0.0061, -s)
        for k in range(4):
            q = start.lerp(end, 0.326 + 0.174 * k)
            v1 = q + V((-0.136, s * (0.091 if k % 2 else -0.048)))
            v1.x = max(0.013, v1.x)
            vessel(q, v1, 0.0038, s)
            if k % 2:
                vessel(
                    q.lerp(v1, 0.64),
                    q.lerp(v1, 0.64) + V((-0.036, -s * 0.051)),
                    0.0027,
                    -s,
                )
mesh = bpy.data.meshes.new("Shale plates")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Slate Vein Skitter · Hearthmere Underways", mesh)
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
actor.modifiers.new("Pressure", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=90, Move=32, Attack=72, Hit=18, Victory=70, Yield=50)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    idle = name == "Idle"
    run = name == "Move"

    def cue(a, b, c, d):
        return beat("Attack", a / 72, b / 72, c / 72, d / 72)

    gaze = beat("Idle", 0.166, 0.291, 0.394, 0.591)
    flick = beat("Idle", 0.547, 0.704, 0.736, 0.923)
    breath = idle * sin(p)
    stride = run * cos(p)
    pump = run * sin(2 * p)
    lower = cue(0, 15, 20, 30)
    light = cue(5, 17, 22, 31)
    openjaw = cue(17, 28, 30, 41)
    advance = cue(19, 33, 33, 63)
    jab = cue(27, 33, 33, 43)
    drag = cue(33, 41, 44, 58)
    hurt = beat("Hit", 0, 0.198, 0.318, 0.734)
    fold = beat("Hit", 0.113, 0.441, 0.571, 0.981)
    rise = beat("Victory", 0.037, 0.267, 0.804, 0.964)
    flash = beat("Victory", 0.13, 0.343, 0.502, 0.731)
    droop = beat("Yield", 0.048, 0.592)
    rest = beat("Yield", 0.368, 0.937)
    shift = V(
        (
            0.034 * breath
            - 0.042 * stride
            + 0.082 * lower
            - 0.064 * drag
            + 0.103 * hurt
            + 0.051 * flash
            - 0.051 * rest,
            0.017 * breath
            + 0.066 * lower
            - 0.722 * advance
            - 0.089 * jab
            + 0.052 * drag
            + 0.098 * hurt
            + 0.127 * rise
            + 0.088 * rest,
            0,
        )
    )
    spin = Q(
        Z,
        0.022 * breath
        + 0.142 * stride
        - 0.106 * lower
        + 0.237 * drag
        - 0.223 * hurt
        + 0.192 * flash
        + 0.087 * rest,
    )
    key("Root", spin, shift)
    key(
        "Neck",
        Q(
            X,
            0.067 * breath
            + 0.181 * run
            + 0.086 * pump
            + 0.691 * lower
            + 0.537 * advance
            + 0.227 * jab
            - 0.237 * drag
            - 0.227 * hurt
            + 0.461 * fold
            - 0.123 * rise
            + 0.123 * flash * sin(4 * p)
            + 0.719 * droop
            + 0.108 * rest,
        )
        @ Q(
            Z,
            0.172 * gaze
            - 0.159 * flick
            - 0.118 * stride
            - 0.167 * lower
            - 0.144 * drag
            + 0.348 * hurt
            + 0.287 * flash
            + 0.314 * rest,
        ),
        V((0, 0, -0.194 * lower - 0.201 * rest)),
    )
    key(
        "Head",
        Q(
            X,
            -0.044 * breath
            - 0.039 * pump
            - 0.323 * lower
            - 0.137 * advance
            + 0.051 * jab
            - 0.124 * hurt
            + 0.16 * fold
            - 0.14 * flash
            + 0.094 * rest,
        )
        @ Q(
            Z,
            0.384 * gaze
            - 0.179 * flick
            - 0.141 * stride
            + 0.116 * lower
            - 0.263 * drag
            - 0.114 * hurt
            - 0.382 * flash
            - 0.144 * rest,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.013
            + 0.051 * flick
            + 0.027 * run
            + 0.567 * openjaw
            - 0.288 * jab
            + 0.201 * hurt
            + 0.473 * flash
            + 0.094 * flash * sin(4 * p)
            + 0.062 * rest,
        ),
    )
    key(
        "Dewlap",
        Q(
            X,
            0.049 * breath
            + 0.071 * pump
            + 0.147 * light
            + 0.129 * openjaw
            - 0.073 * jab
            + 0.146 * hurt
            - 0.111 * flash
            - 0.182 * droop,
        ),
    )
    key(
        "Gular",
        Q(
            X,
            0.009 * breath
            + 0.023 * light
            + 0.016 * pump
            - 0.031 * hurt
            + 0.024 * flash
            - 0.024 * droop,
        ),
        V((0, -0.022, -0.016)) * (light + 0.962 * flash + 0.126 * hurt),
    )
    for s in sides:
        flux = light + 0.962 * flash + 0.123 * hurt
        key(f"Gill.{s}", Q(), V((s * 0.059, 0, -0.012)) * flux)
        key(f"Trace.{s}", Q(), V((s * 0.031, 0, 0)) * flux)
        key(
            f"Eye.{s}",
            Q(
                Z,
                0.234 * gaze
                - 0.191 * flick
                - 0.157 * stride
                + 0.181 * lower
                - 0.141 * openjaw
                - 0.236 * hurt
                + 0.141 * rise
                + 0.092 * droop,
            ),
        )
    for i in range(18):
        ripple = cue(18 + 0.413 * i, 26 + 0.461 * i, 33 + 0.21 * i, 54 + 0.48 * i)
        key(
            tag(i),
            Q(
                Z,
                0.014 * idle * sin(p - 0.271 * i)
                - 0.036 * run * cos(p - 0.42 * i)
                + 0.018 * lower
                - 0.039 * ripple
                + 0.024 * drag
                + 0.034 * hurt
                + 0.021 * rise * sin(2 * p - 0.33 * i)
                - 0.036 * rest,
            ),
        )
    # Fore and hind plant in diagonals. At least one full pair bears weight
    # throughout the advance and again through the braking sidestep.
    for n, (a, b, h, s, end) in legs.items():
        phase = p + pi * (s * end < 0)
        step = max(0, sin(phase)) ** 2 * run
        gain = lift = 0
        if name == "Attack":
            for i in range(2):
                off = 3.5 * (s * end > 0)
                take = ease((f - 19 - i * 7 - off) / 3.5)
                back = ease((f - 42 - i * 11 - (5.5 if off == 0 else 0)) / 5.5)
                gain += 0.382 * (take - back)
                lift += sin(pi * take) + sin(pi * back)
        target = h + V(
            (
                s * (0.043 * step + 0.054 * droop),
                0.165 * cos(phase) * run - gain - 0.098 * droop * end,
                0.114 * step + 0.107 * lift,
            )
        )
        hip = root + shift + spin @ (a - root)
        u = b - a
        v = h - b
        axis = target - hip
        d = axis.normalized()
        slide = d * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= slide
        bias = V((s * 0.791, -end * 0.669, 0.141))
        pole = (bias - d * bias.dot(d)).normalized()
        length = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        elbow = d * length + pole * max(0, u.length_squared - length**2) ** 0.5
        q = u.rotation_difference(elbow)
        lower = v.rotation_difference(axis - elbow)
        key(n, spin.inverted() @ q, spin.inverted() @ slide)
        key(n + ".Lower", q.inverted() @ lower)
        key(n + ".Foot", lower.inverted() @ Q(X, 0.23 * step + 0.141 * lift))


bake(rig, tuple(counts.values()), pose)
