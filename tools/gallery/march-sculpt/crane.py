"""Kelp Cloak Crane. Veil Coast | salt feathers, amber floats and a folding neck."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 42078
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(7861)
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


front = paint("Veil pinions", folder / "march-concepts/kelp_cloak_crane.webp")
rear = paint(
    "Shore feathers", folder / "march-back-paintings/kelp_cloak_crane-rear.webp"
)
wrack = front.copy()
wrack.name = "Storm wrack"
leaf = rear.copy()
leaf.name = "Fronds"
for m in (front, rear, wrack, leaf):
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Specular IOR Level"].default_value = 0.289
    bs.inputs["Roughness"].default_value = 0.391 if m in (wrack, leaf) else 0.569


def tex(x, y):
    return (x / 560, 1 - y / 560)


chalk = material("Chalk bill", (0.691, 0.605, 0.521))
rim = material("Bill seam", (0.154, 0.086, 0.049))
ink = material("Nostril", (0.011, 0.007, 0.004))
black = material("Raven", (0.018, 0.014, 0.013))
slate = material("Gull grey", (0.096, 0.085, 0.074))
grey = material("Pied grey", (0.263, 0.234, 0.214))
white = material("Plume", (0.478, 0.425, 0.394))
talon = material("Claw", (0.052, 0.041, 0.035))
amber = material("Amber float", (0.249, 0.114, 0.031))
edge = material("Ochre edge", (0.271, 0.154, 0.041))
kelp = material("Green stem", (0.065, 0.051, 0.017))
gold = material("Iris", (0.829, 0.473, 0.10))
pupil = material("Pupil", (0.003, 0.002, 0.001))
glint = material("Eye reflection", (0.968, 0.894, 0.829))
for m in (pupil, gold, glint, amber):
    m.roughness = 0.186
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


root = V((0, 0.067, 1.384))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.156
spine = [
    V((0, y, z))
    for y, z in [
        (-0.272, 1.415),
        (-0.427, 1.501),
        (-0.513, 1.658),
        (-0.487, 1.783),
        (-0.373, 1.861),
        (-0.293, 1.946),
        (-0.302, 2.052),
        (-0.407, 2.142),
        (-0.547, 2.154),
    ]
]
for i, (a, b) in enumerate(zip(spine, spine[1:])):
    joint(f"Neck.{i}", a, b, f"Neck.{i-1}" if i else "Root")
head = spine[-1]
joint("Head", head, head - Y * 0.149, "Neck.7")
joint("Crest", head + Z * 0.068, head + Y * 0.293 + Z * 0.061, "Head")
beak = head - Y * 0.108 - Z * 0.046
tip = beak - Y * 0.532 - Z * 0.182
joint("Jaw", beak, tip, "Head")
sides = (-1, 1)
legs = {}
for s in sides:
    x = X * s
    joint(
        f"Wing.{s}",
        root + x * 0.146 - Y * 0.137,
        root + x * 0.209 + Y * 0.212 - Z * 0.065,
    )
    hip = V((s * 0.133, 0.016, 1.289))
    knee = V((s * 0.155, -0.103, 1.019))
    ankle = V((s * 0.181, 0.14, 0.619))
    foot = V((s * 0.21, s * 0.105, 0.079))
    label = f"Leg.{s}"
    joint(label, hip, knee)
    joint(label + ".Shin", knee, ankle, label)
    joint(label + ".Tarsus", ankle, foot, label + ".Shin")
    joint(label + ".Foot", foot, foot - Y * 0.159, label + ".Tarsus")
    legs[label] = hip, knee, ankle, foot, s
# Cut each frond from its own chain, with three overlapping ages of growth.
streamers = {}
for i in range(20):
    s = -1 if i % 2 else 1
    layer = i // 2
    radius = [0.037, 0.136, 0.222, 0.244, 0.261, 0.234, 0.115, 0.051, 0.171, 0.238][
        layer
    ]
    base = V(
        (
            s * radius,
            [
                -0.019,
                -0.038,
                0.018,
                -0.23,
                -0.122,
                -0.019,
                0.143,
                0.229,
                -0.311,
                -0.303,
            ][layer],
            [1.696, 1.675, 1.66, 1.548, 1.593, 1.616, 1.613, 1.527, 1.553, 1.446][
                layer
            ],
        )
    )
    end = V(
        (
            s
            * (
                [0.088, 0.172, 0.294, 0.357, 0.373, 0.364, 0.29, 0.243, 0.152, 0.306][
                    layer
                ]
                + rng.uniform(-0.049, 0.049)
            ),
            [1.312, 1.221, 1.046, 0.17, 0.616, 0.954, 1.193, 1.171, -0.531, -0.38][
                layer
            ]
            + rng.uniform(-0.083, 0.083),
            [0.076, 0.122, 0.289, 0.458, 0.393, 0.552, 0.41, 0.234, 0.728, 0.926][layer]
            + rng.uniform(-0.045, 0.047),
        )
    )
    middle = (
        base.lerp(end, 0.443)
        + Y * (0.113 if layer < 8 else -0.068)
        + Z * (0.295 if layer < 8 else 0.035)
        + X * s * (0.087 if layer >= 2 else 0.036)
    )
    points = (base, middle, end)
    streamers[i] = points
    for j in range(2):
        joint(f"Kelp.{i}.{j}", points[j], points[j + 1], f"Kelp.{i}.0" if j else "Root")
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
face = group("Head")


def plume(p, d, a, w, r, mat, patch=(237, 197), curve=-Z * 0.017, rib=False):
    a = a.normalized()
    n = d.cross(a).normalized()

    def point(t, v):
        width = r * (sin(pi * t) ** 0.757 + 0.007)
        q = (
            p
            + d * t
            + curve * sin(pi * t)
            + a * v * width
            + n * width * (0.24 - 0.42 * abs(v))
        )
        return q, w, tex(patch[0] + 7 * v, patch[1] + 22 * t)

    grid(9 if rib else 6, 4, lambda u, v: point(u, v * 2 - 1), mat)
    if rib:
        tube(
            lambda t: point(t, 0)[0],
            lambda t: 0.0024 * (1 - t) + 0.00014,
            w,
            slate,
            9,
            4,
        )


# A compressed back and round keel leave space under the body for long shins.
def torso(u, v):
    a = tau * v
    y = smooth([-0.471, -0.353, -0.132, 0.193, 0.429, 0.643, 0.836], 6 * u)
    z = smooth([1.408, 1.409, 1.364, 1.342, 1.312, 1.218, 1.156], 6 * u)
    w = smooth([0, 0.209, 0.258, 0.249, 0.192, 0.136, 0], 6 * u)
    h = smooth([0, 0.232, 0.314, 0.322, 0.252, 0.156, 0], 6 * u)
    return (
        V((cos(a) * w, y, z + sin(a) * h)),
        body,
        tex(231 + 24 * cos(a), 163 + 92 * u - 21 * sin(a)),
    )


grid(33, 34, torso, rear, True)
for s in sides:
    x = X * s
    wing = group(f"Wing.{s}")
    oval(
        root + x * 0.215 + Y * 0.057,
        x * 0.114,
        Y * 0.397,
        Z * 0.268,
        rear,
        wing,
        22,
        16,
        tex(226, 225),
    )
    for j in range(4):
        for k in range(8):
            p = V(
                (
                    s * (0.24 + 0.027 * j + 0.018 * sin(k)),
                    0.11 + j * 0.085 - k * 0.054,
                    1.529 - 0.088 * j - 0.022 * cos(k),
                )
            )
            d = V((s * 0.025, 0.509 - 0.045 * j, -0.191 - 0.027 * k))
            plume(
                p,
                d,
                Y * 0.37 + Z,
                wing,
                0.081,
                rear,
                (219 + rngf(-12, 11), 161 + 24 * j),
                x * 0.046,
                True,
            )
    for i in range(24):
        t = i / 23
        p = torso(0.124 + 0.12 * t, 0.559 + 0.198 * t if s < 0 else 0.94 - 0.19 * t)[0]
        plume(
            p,
            -Z * rngf(0.161, 0.238) + Y * 0.045,
            X,
            body,
            0.021,
            front,
            (362, 157),
            x * 0.03 - Y * 0.055,
        )
for i in range(9):
    p = root + Y * 0.355 + Z * 0.018 + X * 0.035 * (i - 4)
    plume(
        p,
        Y * (0.55 - 0.025 * abs(i - 4)) - Z * 0.359,
        X,
        body,
        0.078,
        rear,
        (234, 249),
        Z * 0.06,
        True,
    )


def neckbone(t):
    u = max(0, min(7, t * 8 - 0.5))
    j = min(6, int(u))
    return mix(f"Neck.{j}", f"Neck.{j+1}", u - j)


def throat(t):
    return smooth(spine, t * 8)


def radius(t):
    return smooth([0.194, 0.157, 0.101, 0.081, 0.067, 0.059, 0.056, 0.066, 0.08], t * 8)


tube(
    throat,
    radius,
    neckbone,
    front,
    58,
    22,
    lambda t, v: tex(342 + 10 * sin(v * tau), 52 + 31 * t + 8 * cos(v * tau)),
)
for i in range(15):
    a = tau * i / 15
    for j in range(8):
        t = (j + rngf(0.136, 0.697)) / 8
        n = (throat(t + 0.01) - throat(t - 0.01)).normalized()
        r = X * cos(a) + n.cross(X) * sin(a)
        p = throat(t) + r * radius(t) * 0.926
        d = -n * rngf(0.083, 0.14) + r * rngf(0.036, 0.067)
        plume(
            p,
            d,
            r.cross(n),
            neckbone(t),
            0.016,
            rng.choice([front, grey, rear, white, white]),
            (345, 69) if j % 2 else (226, 173),
            -Z * 0.008,
        )
for s in sides:
    for i in range(13):
        t = 0.061 + i * 0.063
        n = (throat(t + 0.01) - throat(t - 0.01)).normalized()
        d = X * s * 0.713 + n.cross(X) * 0.7
        plume(
            throat(t) + d * radius(t) * 0.91,
            -n * 0.133 + d * 0.048,
            d.cross(n),
            neckbone(t),
            0.024,
            white if i % 3 else grey,
            curve=Z * 0.008,
        )
# Fine skull with inset socket, a sharp dark cheek stripe and interrupted white crest.
oval(head, X * 0.103, Y * 0.171, Z * 0.094, front, face, 29, 18, tex(351, 51))
for s in sides:
    x = X * s
    eye = head + x * 0.081 - Y * 0.052 + Z * 0.016
    n = (x - Y * 0.326 + Z * 0.069).normalized()
    a = Z.cross(n).normalized()
    b = n.cross(a)
    oval(eye - n * 0.012, a * 0.079, b * 0.043, n * 0.026, black, face, 21, 13)
    bead(eye, 0.034, ink, face, 19)
    oval(eye + n * 0.027, a * 0.025, b * 0.024, n * 0.011, gold, face, 22, 13)
    for i in range(26):
        v = a * sin(i * tau / 26) + b * cos(i * tau / 26)
        line(
            eye + n * 0.037 + v * 0.013,
            eye + n * 0.033 + v * 0.021,
            0.0011,
            face,
            rng.choice((rim, amber)),
        )
    bead(eye + n * 0.035 - Y * 0.003, 0.014, pupil, face, 15)
    bead(eye + n * 0.047 + b * 0.005, 0.0041, glint, face, 7)
    tube(
        lambda t: eye
        + n * 0.022
        + a * 0.041 * cos(pi * t)
        + b * 0.018 * sin(pi * t)
        + Z * 0.01,
        0.008,
        face,
        white,
        17,
        6,
    )
    for i in range(7):
        plume(
            eye - n * 0.004 - Z * (0.013 + i * 0.007),
            Y * rngf(0.153, 0.237) + Z * (0.063 - 0.013 * i),
            Z,
            face,
            0.018,
            [black, black, slate, white, grey, white, front][i],
            (346, 32),
            -x * 0.003,
        )
    for j in range(8):
        v = j / 7
        tube(
            lambda t: head
            + x * (0.073 + 0.025 * sin(pi * t))
            + Y * (0.201 * t - 0.104)
            - Z * (0.019 + 0.034 * v + 0.016 * sin(pi * t) - 0.023 * t),
            lambda t: 0.0067 * sin(pi * t) ** 0.68 + 0.0001,
            face,
            slate if j % 3 == 0 else grey if j % 2 else white,
            13,
            5,
        )
    tube(
        lambda t: head
        + x * (0.044 + 0.043 * t)
        - Y * (0.136 - 0.063 * t)
        + Z * (0.011 + 0.014 * t),
        lambda t: 0.012 * sin(pi * t) + 0.0002,
        face,
        black,
        11,
        6,
    )
    nostril = beak - Y * 0.112 + x * 0.046 - Z * 0.002
    oval(nostril, (Y + Z * 0.197) * 0.032, Z * 0.006, x * 0.007, ink, face)
    for j in range(7):
        p = (
            head
            + x * 0.031 * j / 7
            + Z * (0.071 + 0.019 * j / 7)
            - Y * rngf(0.032, 0.088)
        )
        d = Y * (0.162 + 0.012 * j) + x * (j * 0.019) + Z * rngf(0.013, 0.048)
        plume(p, d, X, face, 0.014, white if j % 2 else grey, curve=Z * 0.014)
for i in range(13):
    j = i - 6
    p = head + Y * 0.032 + Z * 0.072 + X * 0.006 * j
    d = Y * rngf(0.276, 0.554) + X * j * 0.039 - Z * rngf(0.014, 0.262)
    plume(
        p, d, X, group("Crest"), rngf(0.009, 0.019), front, (349, 31), Z * 0.092, True
    )
# Mandibles meet on a dark seam, with a brighter dorsal edge.
for s in sides:
    w = face if s > 0 else group("Jaw")

    def bill(u, v):
        h = tau * v
        c = beak.lerp(tip, u) + Z * (0.016 * sin(pi * u))
        r = (1 - u) ** 0.851
        p = (
            c
            + X * cos(h) * 0.057 * r
            + Z * (0.0019 + r * (0.025 + 0.025 * sin(h))) * s * (1 if s > 0 else 0.58)
        )
        return p, w, (u, v)

    grid(29, 16, bill, chalk, s < 0)
    for k in (-1, 1):
        tube(
            lambda u: beak.lerp(tip, u)
            + Z * 0.016 * sin(pi * u)
            + X * k * (1 - u) ** 0.851 * 0.044,
            lambda u: 0.005 * (1 - u) + 0.00022,
            w,
            rim,
            19,
            6,
        )
for label, (hip, knee, ankle, foot, s) in legs.items():
    x = X * s
    for j, (p, q, k, r) in enumerate(
        [
            (hip, knee, label, 0.083),
            (knee, ankle, label + ".Shin", 0.036),
            (ankle, foot, label + ".Tarsus", 0.026),
        ]
    ):
        w = group(k)
        tube(
            lambda t: p.lerp(q, t),
            lambda t: r
            * (0.906 + 0.177 * cos(t * tau) + 0.057 * cos(t * 96))
            * (1 - 0.461 * t if j == 0 else 1),
            w,
            rear if not j else front,
            28,
            11,
            lambda t, v: (
                tex(241 + 15 * sin(tau * v), 237 + 32 * t)
                if j == 0
                else tex(274 + 6 * cos(tau * v), 319 + 93 * t)
            ),
        )
        bead(p, r * 1.286, talon, w, 13)
        if j:
            for z in range(11):
                h = (z + 0.45) / 11
                hoop(
                    p.lerp(q, h),
                    q - p,
                    r * (0.912 + 0.163 * cos(h * tau)),
                    0.0021,
                    w,
                    slate,
                )
        else:
            for t in range(13):
                v = Q(Z, tau * t / 13) @ X
                plume(
                    p.lerp(q, 0.475) + v * 0.049,
                    -Z * 0.273 + v * 0.014,
                    v.cross(Z),
                    w,
                    0.028,
                    rear,
                    (230, 218),
                    v * 0.026,
                )
    fw = group(label + ".Foot")
    bead(foot, 0.043, talon, fw, 12)
    pad = foot - Z * 0.049
    oval(pad, X * 0.055, Y * 0.067, Z * 0.0296, talon, fw, 18, 12)
    for i, angle in enumerate([-0.681, 0.089, 0.763, 3.294]):
        d = Q(Z, angle * s) @ (-Y)

        def digit(t):
            return (
                pad
                + d * [0.226, 0.318, 0.261, 0.12][i] * t
                + Z * (0.007 * sin(3 * pi * t) - 0.01 * t)
            )

        tube(
            digit,
            lambda t: (0.022 + 0.002 * cos(t * 41)) * (1 - 0.61 * t),
            fw,
            front,
            26,
            9,
            lambda t, v: tex(236 + 6 * cos(v * tau), 359 + 51 * t),
        )
        line(
            digit(1),
            digit(1) + d * 0.036 - Z * 0.018,
            lambda t: 0.012 * (1 - t) ** 0.851 + 0.0001,
            fw,
            black,
            8,
            6,
            Z * 0.004,
        )
        for h in (0.28, 0.57, 0.853):
            p = digit(h)
            bead(p, 0.021 * (1 - 0.436 * h), talon, fw, 9)
# Each kelp blade has a central stipe, curling ragged laminae, a blunt
# honey-coloured gas bladder and an irregular line of salt on the wet edge.
for i, points in streamers.items():
    layer = i // 2
    s = -1 if i % 2 else 1
    a, b, c = points
    axis = (c - a).normalized()
    side = (X if layer < 2 or layer == 7 else (Y + Z * 0.384)).normalized()
    side = (side - axis * axis.dot(side)).normalized()
    outer = axis.cross(side)
    width = rngf(0.093, 0.149) if layer < 8 else rngf(0.063, 0.085)

    def strand(t):
        return (
            smooth(points, 2 * t)
            + side * 0.026 * sin(16 * t + i) * sin(pi * t)
            + outer * 0.021 * sin(t * 11 + i)
        )

    def weight(t):
        return mix(f"Kelp.{i}.0", f"Kelp.{i}.1", ease((t - 0.376) / 0.253))

    def bladder(t):
        return strand(t) + X * s * 0.024

    tube(strand, lambda t: 0.012 * (1 - t) + 0.002, weight, kelp, 41, 6)
    for j in range(6 if layer < 5 else 4):
        u = 0.133 * j
        fall = min(1 - u, rngf(0.271, 0.45))
        twist = rngf(-0.922, 0.922)
        scale = rngf(0.62, 1.162)

        def blade(t, v):
            h = u + t * fall
            angle = twist + 0.716 * sin(t * 4 + i)
            x = side * cos(angle) + outer * sin(angle)
            n = axis.cross(x)
            r = width * scale * (sin(pi * t) ** 0.697 + 0.016)
            cut = (
                0.873
                + 0.103 * sin(t * 41 + 0.762 * v)
                + 0.162 * sin(t * 21 - i)
                - 0.178 * max(0, sin(64 * t + j)) ** 8
            )
            p = (
                strand(h)
                + x * v * r * cut
                + n * (r * (0.339 - 0.532 * abs(v)) + 0.017 * sin(21 * t) * v)
            )
            p += X * s * t * 0.032 + Y * t * 0.049
            return (
                p,
                weight(h),
                (
                    tex(236 + 13 * v, 122 + 58 * t)
                    if j % 2
                    else tex(330 + 18 * v, 158 + 86 * t)
                ),
            )

        grid(23, 6, lambda t, v: blade(t, v * 2 - 1), wrack if j % 2 else leaf, s < 0)
        tube(
            lambda t: blade(t, 0)[0],
            lambda t: 0.0038 * (1 - t) + 0.0001,
            lambda t: weight(u + t * fall),
            kelp,
            17,
            4,
        )
        tube(
            lambda t: blade(t, s)[0],
            0.00147,
            lambda t: weight(u + t * fall),
            edge,
            23,
            4,
        )
    if i % 3 != 0:
        for j in range(3):
            t = 0.204 + j * 0.158 + rngf(-0.071, 0.047)
            p = bladder(t) + X * s * 0.036
            line(strand(t - 0.057), p, 0.006, weight(t), kelp)
            oval(p, X * 0.029, Y * 0.029, Z * 0.039, amber, weight(t), 11, 8)
            bead(p + X * s * 0.024 + Z * 0.012, 0.005, edge, weight(t), 6)
# The loose throat collar gathers along the breast.
for j in range(49):
    a = j * tau / 49
    n = V((cos(a), sin(a), 0))
    c = spine[0] + n * 0.126 + Z * rngf(0.039, 0.138)
    plume(
        c,
        n * rngf(0.065, 0.114) - Z * rngf(0.133, 0.253),
        Z.cross(n),
        neckbone(0.062),
        0.024,
        rng.choice((front, rear, grey, slate)),
        (234, 201),
        n * 0.034,
    )
# A crown of young, broad blades closes the gap above the scapulars.
for j in range(17):
    a = tau * j / 17
    x = X * cos(a) + Y * sin(a)
    side = Z.cross(x)
    position = V((0, 0.011, 1.693)) + x * 0.026
    end = position + x * rngf(0.247, 0.339) + Y * 0.162 - Z * rngf(0.152, 0.269)

    def young(t, v):
        p = position.lerp(end, t) + Z * 0.081 * sin(pi * t)
        p += side * (0.09 + 0.013 * cos(t * 33)) * v * sin(pi * t) ** 0.63
        p += Z * (0.023 * cos(pi * v) + 0.009 * sin(32 * t) * v) * sin(pi * t)
        return p, body, tex(228 + 14 * v, 106 + 51 * t)

    grid(18, 8, lambda t, v: young(t, 2 * v - 1), wrack, True)
    tube(lambda t: young(t, 1)[0], 0.0018, body, edge, 19, 4)
    tube(
        lambda t: young(t, 0)[0], lambda t: 0.004 * (1 - t) + 0.0002, body, kelp, 19, 4
    )
mesh = bpy.data.meshes.new("Salt and wrack")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Kelp Cloak Crane · Veil Coast Frontier", mesh)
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
actor.modifiers.new("Strands", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=104, Move=42, Attack=76, Hit=20, Victory=80, Yield=58)


def pose(name, t, p, key, beat):
    def atk(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    breathe = sin(p) if name == "Idle" else 0
    walk = name == "Move"
    step = sin(p) * walk
    gather = atk(6, 24, 28, 36)
    lunge = atk(26, 36, 36, 59)
    stop = atk(36, 39, 41, 49)
    hurt = beat("Hit", 0, 0.213, 0.253, 0.943)
    rise = beat("Victory", 0, 0.377)
    cry = rise * sin(3 * p)
    collapse = beat("Yield", 0.097, 0.871)
    bow = (
        Q(
            X,
            0.023 * breathe
            + 0.037 * step
            - 0.089 * gather
            + 0.176 * lunge
            - 0.176 * hurt
            - 0.135 * rise
            + 0.217 * collapse,
        )
        @ Q(
            Z,
            0.064 * breathe
            - 0.089 * step
            + 0.157 * gather
            - 0.139 * hurt
            + 0.237 * collapse,
        )
        @ Q(Y, 0.046 * step + 0.087 * hurt + 0.173 * collapse)
    )
    shift = V(
        (
            0.026 * breathe + 0.05 * step - 0.082 * hurt + 0.116 * collapse,
            0.041 * step
            + 0.074 * gather
            - 0.489 * lunge
            + 0.119 * hurt
            + 0.037 * collapse,
            0.018 * breathe
            - 0.041 * step**2
            - 0.106 * gather
            - 0.219 * lunge
            - 0.079 * hurt
            + 0.045 * rise
            - 0.491 * collapse,
        )
    )
    key("Root", bow, shift)
    # Neck segments unfurl in proximal order, maintaining the cervical arc.
    parent = bow
    for i, (a, b) in enumerate(zip(spine, spine[1:])):
        u = i / 7
        launch = atk(25 + i * 0.543, 34 + i * 0.277, 36, 51 + i * 1.136)
        act = Q(
            X,
            0.082 * breathe * cos(u * tau)
            + 0.103 * step
            + 0.361 * gather * cos(u * 4)
            - 0.372 * hurt
            - 0.197 * rise
            + 0.52 * collapse,
        ) @ Q(Y, 0.084 * breathe + 0.113 * gather + 0.224 * hurt - 0.456 * collapse)
        direction = V((0, -1, -0.271 - 0.542 * u + 0.092 * sin(pi * u)))
        q = act.slerp((b - a).rotation_difference(direction), launch)
        key(f"Neck.{i}", parent.inverted() @ q)
        parent = q
    aim = Q(
        Z,
        0.261 * breathe
        + 0.079 * step
        - 0.163 * gather
        + 0.242 * hurt
        + 0.294 * rise
        - 0.435 * collapse,
    ) @ Q(
        X,
        0.096 * breathe
        + 0.124 * step
        + 0.532 * gather
        + 0.236 * lunge
        + 0.196 * stop
        - 0.26 * hurt
        - 0.624 * rise
        - 0.079 * cry
        + 0.492 * collapse,
    )
    key("Head", parent.inverted() @ aim)
    key(
        "Crest",
        Q(
            X,
            0.097 * breathe
            + 0.174 * step
            + 0.253 * gather
            - 0.212 * lunge
            + 0.164 * stop
            - 0.292 * hurt
            + 0.371 * rise
            + 0.062 * cry
            - 0.223 * collapse,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.011 * breathe
            + 0.034 * step
            + 0.111 * gather
            + 0.173 * stop
            + 0.183 * hurt
            + 0.241 * rise
            + 0.149 * cry
            + 0.092 * collapse,
        ),
    )
    for s in sides:
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.071 * breathe
                    + 0.13 * step * s
                    + 0.284 * gather
                    + 0.126 * lunge
                    + 0.485 * hurt
                    + 0.531 * rise
                    + 0.149 * cry
                    - 0.183 * collapse
                ),
            ),
        )
    for i in streamers:
        s = -1 if i % 2 else 1
        layer = i // 2
        trailing = layer < 8
        parent = bow
        for j in (0, 1):
            delay = 0.47 * layer + 2.811 * j
            flare = atk(4 + delay, 22 + delay, 32 + delay, 57 + delay)
            wave = (
                0.069 * sin(p - i * 0.637 - j * 0.797)
                if name in ("Move", "Idle")
                else 0
            )
            turn = (0.374 + 0.009 * layer + 0.021 * j) if trailing else -0.505
            lift = 0.096 + 0.009 * layer + 0.051 * j
            lift += (
                turn * flare + 0.132 * lunge + 0.119 * hurt + 0.233 * rise + 0.093 * cry
            )
            lift += (0.524 if trailing else -0.661) * collapse
            # Rotate front tendrils clear of the bill and let the long train float behind.
            if not trailing:
                lift -= 0.361
            q = (
                Q(
                    Z,
                    -s
                    * (
                        wave
                        + 0.081 * step
                        + 0.284 * flare
                        + 0.189 * hurt
                        + 0.137 * rise
                        + 0.197 * collapse
                    )
                    * (0.51 + layer * 0.061),
                )
                @ Q(Y, -s * (0.135 * flare + 0.041 * rise + 0.117 * collapse))
                @ Q(X, lift + wave + 0.068 * step * s)
            )
            key(f"Kelp.{i}.{j}", parent.inverted() @ q)
            parent = q
    for label, (a, k, h, w, s) in legs.items():
        phase = p + (pi if s < 0 else 0)
        stride = max(0, sin(phase)) ** 2 * walk
        forward = atk(21, 33, 46, 65) if s < 0 else 0
        up = (atk(21, 27, 27, 33) + atk(46, 55, 55, 65)) if s < 0 else 0
        target = w + V(
            (
                s * 0.042 * stride,
                0.273 * cos(phase) * walk - 0.516 * forward,
                0.196 * stride + 0.146 * up,
            )
        )
        thigh = Q(
            X,
            0.391 * cos(phase) * walk
            - 0.274 * forward
            - 0.277 * lunge
            - 0.467 * collapse,
        )
        key(label, bow.inverted() @ thigh)
        start = root + shift + bow @ (a - root) + thigh @ (k - a)
        u, v = h - k, w - h
        axis = target - start
        unit = axis.normalized()
        slip = unit * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= slip
        bias = Y + X * s * 0.082
        bend = (bias - unit * unit.dot(bias)).normalized()
        length = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        joint = unit * length + bend * max(0, u.length_squared - length**2) ** 0.5
        shin = u.rotation_difference(joint)
        shin2 = v.rotation_difference(axis - joint)
        key(label + ".Shin", thigh.inverted() @ shin, thigh.inverted() @ slip)
        key(label + ".Tarsus", shin.inverted() @ shin2)
        key(label + ".Foot", shin2.inverted() @ Q(X, 0.211 * stride + 0.117 * up))


bake(rig, tuple(counts.values()), pose)
