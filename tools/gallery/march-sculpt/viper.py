"""Organ Pipe Viper. Hollow Abbey | articulated coils, keyed reed stops and jaw."""

import bpy, sys, random
from math import sin, cos, pi, exp as math_exp
from mathutils import Matrix
from bisect import bisect_left
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 43461
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(9336)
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


front = paint("Abbey scales", folder / "march-concepts/organ_pipe_viper.webp")
back = paint(
    "Scorched lozenges", folder / "march-back-paintings/organ_pipe_viper-rear.webp"
)
alloy = front.copy()
alloy.name = "Brass flute"
for m in (front, back, alloy):
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Metallic"].default_value = 0.57 if m == alloy else 0.024
    shader.inputs["Roughness"].default_value = 0.36 if m == alloy else 0.59
    shader.inputs["Specular IOR Level"].default_value = 0.27
iron = material("Saddle", (0.047, 0.031, 0.022))
brass = material("Rolled brass", (0.469, 0.273, 0.091))
bright = material("Highlight", (0.668, 0.478, 0.223))
for m in (iron, brass, bright):
    m.metallic = 0.751
    m.roughness = 0.381
soot = material("Pipe cavity", (0.009, 0.006, 0.005))
slate = material("Scale edge", (0.064, 0.039, 0.025))
amber = material("Amber iris", (0.573, 0.247, 0.041))
white = material("Reflection", (0.96, 0.901, 0.742))
pupil = material("Pupil", (0.008, 0.004, 0.002))
for m in (amber, pupil, white):
    m.roughness = 0.153
ivory = material("Ivory fang", (0.714, 0.573, 0.419))
gum = material("Gum", (0.256, 0.081, 0.061))
dark = material("Gullet", (0.076, 0.017, 0.014))
tongue = material("Tongue", (0.448, 0.126, 0.114))


def glow(tag, rgb, energy):
    m = material(tag, rgb)
    m.use_nodes = True
    s = m.node_tree.nodes["Principled BSDF"]
    s.inputs["Base Color"].default_value = (*rgb, 1)
    s.inputs["Emission Color"].default_value = (*rgb, 1)
    s.inputs["Emission Strength"].default_value = energy
    return m


bass = glow("Bass stop", (0.991, 0.163, 0.012), 3.245)
treble = glow("Reply", (0.893, 0.844, 0.211), 3.877)


def tex(x, y):
    return (x / 627, 1 - y / 627)


# The free end winds twice around the raised sternum. The short taper
# continues through the interrupted row of smaller flutes.
line = [
    V(v)
    for v in [
        (0.861, -0.659, 0.019),
        (0.974, -0.066, 0.049),
        (0.691, 0.562, 0.079),
        (-0.046, 0.767, 0.107),
        (-0.738, 0.473, 0.127),
        (-0.806, -0.286, 0.141),
        (-0.336, -0.782, 0.152),
        (0.318, -0.743, 0.156),
        (0.671, -0.201, 0.153),
        (0.437, 0.257, 0.147),
        (-0.156, 0.363, 0.153),
        (-0.42, -0.007, 0.164),
        (-0.174, -0.36, 0.273),
        (0.05, -0.211, 0.412),
        (0.061, 0.051, 0.591),
        (0.018, 0.236, 0.802),
        (-0.013, 0.229, 1.117),
        (-0.035, 0.124, 1.35),
        (-0.031, -0.121, 1.488),
        (-0.017, -0.398, 1.493),
    ]
]
radii = [
    0.002,
    0.046,
    0.078,
    0.108,
    0.131,
    0.145,
    0.154,
    0.158,
    0.156,
    0.15,
    0.151,
    0.15,
    0.138,
    0.141,
    0.132,
    0.127,
    0.119,
    0.108,
    0.089,
    0.084,
]


def path(t):
    return smooth(line, t)


def tangent(t):
    return (path(t + 0.001) - path(t - 0.001)).normalized()


def axes(t):
    d = tangent(t)
    side = Z.cross(d).normalized()
    if t > 11.87:
        u = ease((t - 11.87) / 1.38)
        side = side.lerp(X, u)
    n = d.cross(side).normalized()
    return n, n.cross(d), d


def skin(t, a, relief=0):
    n, x, d = axes(t)
    r = smooth(radii, t)
    return path(t) + (n * cos(a) + x * sin(a)) * (
        r * (1 + 0.013 * sin(9 * a + t * 11)) + relief
    )


def basis(x, y):
    x = x.normalized()
    z = x.cross(y).normalized()
    return Matrix((x, z.cross(x), z)).transposed().to_quaternion()


stride = 3
tip = 19 * stride
hip = 12 * stride


def tag(i):
    return "Head" if i >= tip else f"Segment.{i}"


def weight(t):
    x = max(0, min(tip, t * stride))
    i = int(x)
    return mix(tag(i), tag(i + 1), x - i) if i < tip else group("Head")


rest = [path(i / stride) for i in range(tip + 1)]
lengths = [(b - a).length for a, b in zip(rest[hip:], rest[hip + 1 :])]
head = rest[-1]
hinge = head + V((0, -0.082, -0.031))
snout = head + V((0, -0.407, 0.015))
eyes = {}
pipes = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = V((0, 0, 0.12))
bones["Root"].tail = V((0, 0, 0.25))


def joint(n, a, b, parent):
    j = bones.new(n)
    j.head = a
    j.tail = b
    j.parent = bones[parent]


for i, p in enumerate(rest):
    joint(tag(i), p, p + tangent(i / stride) * 0.071, "Root")
joint("Jaw", hinge, hinge - Y * 0.231, "Head")
joint("Tongue", snout + Y * 0.204, snout, "Head")
joint("Fork", snout, snout - Y * 0.104, "Tongue")
for s in (-1, 1):
    k = f".{s}"
    eyes[s] = head + V((s * 0.112, -0.211, 0.052))
    p = eyes[s]
    joint("Eye" + k, p, p - Y * 0.051, "Head")
    p = head + V((s * 0.073, -0.321, -0.022))
    joint("Fang" + k, p, p - Z * 0.097, "Head")
# Each stop is seated in its own collar. The two longest pipes remain
# visible from either side by staggering their bells across the ridge.
for i, (v, h, r, offset) in enumerate(
    [
        (2.02, 0.086, 0.024, 0.04),
        (2.36, 0.111, 0.026, 0.061),
        (2.68, 0.126, 0.03, -0.08),
        (3.01, 0.172, 0.033, 0.11),
        (3.34, 0.203, 0.034, -0.15),
        (3.67, 0.175, 0.031, 0.047),
        (4.01, 0.126, 0.028, -0.08),
        (4.37, 0.089, 0.024, 0.11),
        (7.71, 0.072, 0.023, 0.02),
        (8.01, 0.101, 0.028, 0.08),
        (8.34, 0.112, 0.029, -0.021),
        (8.67, 0.171, 0.033, 0.037),
        (9.0, 0.234, 0.036, -0.082),
        (9.34, 0.153, 0.029, 0.051),
        (9.67, 0.115, 0.027, -0.08),
        (14.37, 0.39, 0.034, -0.851),
        (14.74, 0.578, 0.044, 0.911),
        (15.13, 0.611, 0.041, -1.031),
        (15.51, 0.712, 0.051, 1.074),
        (15.84, 0.849, 0.063, -0.71),
        (16.18, 0.56, 0.049, 0.771),
        (16.58, 0.412, 0.041, -1.122),
        (16.96, 0.276, 0.034, 1.077),
        (17.7, 0.093, 0.027, 0.07),
        (18.13, 0.071, 0.024, -0.16),
        (18.55, 0.054, 0.021, -0.288),
    ]
):
    n, x, d = axes(v)
    p = skin(v, offset, -0.018)
    # A slight outward rake prevents neighboring bells overlapping.
    axis = (Z + X * (0.263 * offset) + Y * (0.22 if i >= 15 else -0.13)).normalized()
    if 15 <= i <= 22:
        axis = (
            Z
            + X * (offset * (0.206 + 0.134 * ((i + 1) % 3)))
            + Y * (0.357 - 0.109 * (i - 18))
        ).normalized()
        if i == 19:
            axis = V((-0.416, 0.228, 1)).normalized()
        if i == 20:
            axis = V((0.515, 0.173, 1)).normalized()
    side = 1 if offset > 0 else -1
    facing = X * side * 0.754 - Y * 0.708
    across = facing.cross(axis).normalized()
    outward = axis.cross(across)
    label = f"Pipe.{i}"
    joint(label, p, p + axis * h, tag(round(v * stride)))
    pipes[label] = (i, v, h, r, p, axis, across, outward)
    if i in (19, 20):
        title = "Bass" if i == 19 else "Treble"
        c = p + axis * h * 0.719
        joint(title, c, c + axis * 0.081, label)
        joint(title + " bell", p + axis * h, p + axis * (h + 0.077), label)
bpy.ops.object.mode_set(mode="OBJECT")

# Sample skin in arc length, not spline time, to keep the scale pattern
# consistent where the S-bend tightens at the base of the neck.
distance = [0.0]
previous = line[0]
for i in range(1, 1901):
    p = path(i / 100)
    distance.append(distance[-1] + (p - previous).length)
    previous = p


def param(length):
    i = min(1900, max(1, bisect_left(distance, length)))
    return max(
        0,
        min(
            19,
            (i - 1 + (length - distance[i - 1]) / (distance[i] - distance[i - 1]))
            / 100,
        ),
    )


def hide(t, u):
    v = t * 19
    a = tau * u
    return (
        skin(v, a),
        weight(v),
        tex(216 + 51 * cos(a) + 19 * sin(27 * t), 407 + 27 * sin(a) + 17 * cos(t * 31)),
    )


grid(212, 28, hide, back)
# Keeled dorsal diamonds, broken bands of russet, and wide pale scutes
# under the lower jaw. Notches vary with position instead of repeating.
i = 0
travel = 0.022
while travel < distance[-1] - 0.009:
    t = param(travel)
    r = smooth(radii, t)
    step = max(0.032, r * 0.523)
    count = max(7, round(tau * r / (step * 0.812)))
    for j in range(count):
        a = tau * (j + 0.5 * (i % 2)) / count
        belly = cos(a) < -0.527
        color = rng.random()
        ochre = sin(3.01 * a + 0.931 * i) > 0.587
        patch = (242, 459) if ochre else (356, 468)
        if belly:
            patch = (192, 238)
        turn = rng.uniform(-0.036, 0.036)

        def scale(u, v):
            # Taper each scale toward the tail and tuck its front edge in.
            length = travel + step * (0.633 - 1.549 * u)
            q = param(length)
            f = (sin(pi * u) ** 0.628) * (0.977 + 0.13 * sin(tau * u))
            angle = a + turn * u + (2 * v - 1) * f * 3.92 / count
            relief = r * (0.011 + 0.119 * f * (1 - 0.63 * abs(v * 2 - 1)) + 0.037 * u)
            pos = skin(q, angle, relief)
            px, py = patch
            if belly:
                return (
                    pos,
                    weight(q),
                    tex(px + 18 * color + 9 * v, py - 11 * u + 6 * color),
                )
            return (
                pos,
                weight(q),
                (
                    tex(px + 8 * color + 7 * v, py + 9 * u - 1 * color)
                    if ochre
                    else tex(px + 17 * color + 14 * v, py + 13 * u - 14 * color)
                ),
            )

        grid(5, 4, scale, front if belly else back)
    travel += step
    i += 1

# Punched leather bands, brass rivets, rolled rims, dark bores and mouths
# with triangular upper lips. Two movable reed shutters expose the notes.
for label, (i, t, h, r, p, axis, x, n) in pipes.items():
    w = group(label)
    if i not in (16, 18, 20, 22):

        def strap(u, v):
            a = (v - 0.5) * 3.516
            q = t + (u - 0.5) * 0.151 + 0.032 * cos(2 * a)
            return skin(q, a, 0.021), weight(q), tex(276 + 6 * u, 227 + 11 * v)

        grid(4, 24, strap, alloy)
        for k in (-1, 1):
            tube(
                lambda v: strap(0.5 + 0.5 * k, v)[0],
                0.0037,
                lambda v: strap(0.5 + 0.5 * k, v)[1],
                iron,
                26,
            )
            for j in range(3):
                a = k * (0.43 + 0.584 * j)
                q = t + 0.032 * cos(2 * a)
                pos = skin(q, a, 0.026)
                oval(pos, X * 0.008, Y * 0.008, Z * 0.008, bright, weight(q), 7, 4)

    def shaft(u, v):
        a = tau * v
        edge = 1 + 0.031 * cos(8 * a) + 0.019 * cos(23 * a)
        q = p + axis * (h * (u * 1.166 - 0.167)) + r * (x * cos(a) + n * sin(a)) * edge
        return (
            q,
            w,
            tex(
                255 + 13 * u + 8 * cos(a) + 1.8 * sin(u * 13), 119 - 41 * u + 7 * sin(a)
            ),
        )

    grid(18, 23, shaft, alloy)
    for j in [0.037, 0.159, 0.226, 0.938, 0.997]:
        tube(
            lambda u: shaft(j, u)[0],
            r * (0.114 if j in (0.037, 0.997) else 0.068),
            w,
            bright if j in (0.037, 0.997) else brass,
            24,
        )
    bell = p + axis * h

    def bore(u, v):
        return (
            bell
            - axis * 0.001
            + r * (x * cos(tau * v) + n * sin(tau * v)) * (0.927 - u * 0.927),
            w,
            (u, v),
        )

    grid(6, 24, bore, soot)
    tube(
        lambda u: bell + r * 0.846 * (x * cos(tau * u) + n * sin(tau * u)),
        0.0018,
        w,
        brass,
        22,
    )
    if h > 0.109:
        c = p + axis * h * 0.71

        def slot(u, v):
            f = (u - 0.5) * 1.545
            return (
                c
                + (n * cos(f) + x * sin(f)) * r * 1.047
                + axis * r * ((1 - abs(u - 0.5) * 1.08) * 0.851 - (1 - v) * 1.346)
            )

        grid(9, 5, lambda u, v: (slot(u, v), w, (u, v)), soot)
        tube(lambda t: slot(t, 1), r * 0.056, w, bright, 13)
        tube(lambda t: slot(t, 0), r * 0.08, w, brass, 13)
        if i in (19, 20):
            g = group("Bass" if i == 19 else "Treble")
            color = bass if i == 19 else treble
            grid(
                9,
                5,
                lambda u, v: (
                    slot(0.067 + 0.866 * u, 0.06 + 0.824 * v) - n * r * 0.216,
                    g,
                    (u, v),
                ),
                color,
            )
            opening = group("Bass bell" if i == 19 else "Treble bell")
            for j in range(3):
                tube(
                    lambda u: bell
                    - axis * (0.014 + 0.024 * j)
                    + r * (0.791 - 0.101 * j) * (x * cos(tau * u) + n * sin(tau * u)),
                    0.0068 - 0.0013 * j,
                    opening,
                    color,
                    34,
                )
            oval(
                bell - axis * 0.077,
                x * r * 0.827,
                n * r * 0.827,
                axis * 0.013,
                color,
                opening,
                21,
                8,
            )
            for j in range(5):
                a = tau * j / 5
                p0 = bell - axis * 0.053 + r * 0.791 * (x * cos(a) + n * sin(a))
                oval(p0, x * 0.007, n * 0.007, axis * 0.012, color, opening, 11, 6)
# Broad triangular viper skull with inset slit pupils, pits in the upper
# lip, imbricated cheek scales, a mobile lower jaw and folding front fangs.
skull = group("Head")
jaw = group("Jaw")
rows = [
    V((0.079, 0.013, 0.061, 0.053)),
    V((-0.017, 0.008, 0.094, 0.079)),
    V((-0.106, 0.006, 0.161, 0.109)),
    V((-0.177, 0.018, 0.162, 0.107)),
    V((-0.248, 0.016, 0.124, 0.093)),
    V((-0.304, 0.018, 0.104, 0.079)),
    V((-0.383, 0.021, 0.084, 0.064)),
    V((-0.418, 0.019, 0.046, 0.046)),
    V((-0.423, 0.017, 0.003, 0.004)),
]


def face(t, a):
    y, z, r, h = smooth(rows, t * 8)
    p = V((r * sin(a), y, z + h * cos(a)))
    p.z = max(-0.041 + 0.014 * t, p.z)
    p.x *= 1 - 0.116 * math_exp(
        -(((p.y + 0.215) / 0.042) ** 2) - ((p.z - 0.052) / 0.041) ** 2
    )
    return head + p


def cranium(t, u):
    p = face(t, tau * u)
    return (
        p,
        skull,
        tex(138 + 171 * (p.y - head.y) + 17 * p.x, 107 - 109 * (p.z - head.z)),
    )


grid(49, 41, cranium, front)


# Overlapping rostral plate, scaled down to the tip rather than
# stretching the dorsal texture around its forward pole.
def rostrum(u, v):
    a = tau * u
    c = head + V(
        (
            0.054 * cos(a) * sin(v * pi),
            -0.412 - 0.022 * cos(v * pi),
            0.016 + 0.042 * sin(a) * sin(v * pi),
        )
    )
    return c, skull, tex(66 + 152 * c.x, 121 - 148 * (c.z - head.z))


grid(24, 12, rostrum, front)
oval(
    head + V((0, -0.034, -0.029)),
    X * 0.109,
    Y * 0.137,
    Z * 0.069,
    front,
    skull,
    24,
    14,
    tex(123, 119),
)
for i in range(17):
    t = 0.103 + 0.047 * i
    for j in range(12):
        a = (j - 5.5 + 0.45 * (i % 2)) * 0.292
        surface = face(t, a)
        if (
            abs(surface.y - head.y + 0.216) < 0.043
            and abs(surface.z - head.z - 0.055) < 0.038
        ):
            continue
        x = V((cos(a), 0, -sin(a)))
        n = V((sin(a), 0, cos(a)))

        def scute(u, v):
            a1 = a + (v - 0.5) * 0.442 * sin(pi * u) ** 0.674
            p = face(t + 0.071 * (u - 0.5), a1)
            return (
                p + n * (0.007 * (1 - abs(2 * v - 1)) * sin(pi * u) + 0.002),
                skull,
                tex(136 - 53 * t + 7 * v, 103 + 6 * u + 4 * sin(i * 3 + j)),
            )

        grid(5, 4, scute, front)


def seam(t, s):
    t = min(0.933, max(0.132, t))
    p = face(t, 1.719 * s)
    p.z = head.z - 0.035 + 0.011 * t + 0.007 * sin(10 * t)
    return p


for s in (-1, 1):
    k = f".{s}"
    x = V((s * 0.819, -0.546, 0.211)).normalized()
    y = Z.cross(x).normalized()
    z = x.cross(y)
    p = eyes[s]
    oval(p, x * 0.029, y * 0.046, z * 0.038, iron, skull, 24, 17)
    for i in range(3):

        def brow(t):
            return (
                p
                + x * (0.023 - 0.006 * i)
                + y * (0.048 + 0.007 * i) * cos(pi * t)
                + z * ((0.031 + 0.011 * i) * sin(pi * t) + 0.009 * s * cos(pi * t))
            )

        tube(
            brow,
            lambda u: 0.004 + 0.007 * sin(pi * u),
            skull,
            slate if i != 1 else brass,
            23,
        )
    tube(
        lambda t: p + x * 0.021 + y * 0.046 * cos(pi * t) - z * 0.034 * sin(pi * t),
        0.0067,
        skull,
        slate,
        22,
    )
    eye = group("Eye" + k)
    oval(p + x * 0.021, x * 0.019, y * 0.036, z * 0.031, pupil, eye, 22, 16)
    oval(p + x * 0.032, x * 0.016, y * 0.031, z * 0.027, amber, eye, 24, 18)
    for i in range(28):
        a = tau * i / 28
        d = y * cos(a) + z * sin(a)
        tube(
            lambda t: p + x * (0.049 - 0.008 * t * t) + d * (0.009 + 0.016 * t),
            0.00117,
            eye,
            bright if i % 3 else slate,
            7,
        )
    oval(p + x * 0.044, x * 0.009, y * 0.009, z * 0.024, pupil, eye, 22, 16)
    oval(
        p + x * 0.054 - y * 0.007 + z * 0.009,
        x * 0.003,
        y * 0.005,
        z * 0.004,
        white,
        eye,
        8,
        5,
    )
    oval(
        p + x * 0.054 + y * 0.005 + z * 0.005,
        x * 0.002,
        y * 0.002,
        z * 0.002,
        white,
        eye,
        8,
        5,
    )
    tube(lambda t: seam(0.135 + 0.791 * t, s), 0.0087, skull, slate, 31)
    for i in range(12):
        v = 0.222 + 0.053 * i
        c = seam(v, s)
        oval(
            c + Z * 0.013,
            X * 0.014,
            Y * 0.014,
            Z * 0.016,
            front,
            skull,
            11,
            6,
            tex(76 + 18 * v, 123),
        )
    for i in range(3):
        c = seam(0.652 + 0.087 * i, s) + Z * 0.014 + X * s * 0.012
        oval(c, X * 0.004, Y * 0.006, Z * 0.006, soot, skull, 12, 7)
    for a, t, r in ((1.173, 0.677, 0.012), (0.919, 0.768, 0.008)):
        c = face(t, s * a)
        oval(c + x * 0.004, x * 0.006, y * r, z * r * 0.814, soot, skull, 14, 9)
        tube(
            lambda q: c
            + x * 0.006
            + y * r * cos(tau * q)
            + z * r * 0.886 * sin(tau * q),
            0.0026,
            skull,
            brass,
            18,
        )
    c = head + V((s * 0.073, -0.321, -0.022))

    def fang(t):
        return c + V(
            (s * 0.011 * sin(pi * t), -0.025 * sin(pi * t) + 0.017 * t, -0.147 * t)
        )

    tube(
        fang,
        lambda t: 0.024 * (1 - t) ** 0.778 + 0.00076,
        group("Fang" + k),
        ivory,
        24,
        11,
    )
    oval(c, X * 0.031, Y * 0.038, Z * 0.021, gum, skull)
    for i in range(8):
        p = seam(0.271 + 0.041 * i, s) - X * s * 0.036
        tube(
            lambda t: p + V((s * 0.003 * t, 0.013 * t, -0.037 * t)),
            lambda t: 0.0071 * (1 - t) + 0.00034,
            skull,
            ivory,
            9,
        )


def palate(t, v):
    c = seam(t * 0.803 + 0.129, 1)
    p = c.copy()
    p.x *= 2 * v - 1
    p.z -= 0.009 * sin(pi * v)
    return p, skull, (t, v)


grid(41, 16, palate, dark)


def chin(t, u):
    a = tau * u
    c = seam(0.182 + 0.727 * t, 1)
    p = V((c.x * 0.901 * sin(a), c.y + 0.008, c.z - 0.048 + 0.031 * cos(a)))
    p.z -= 0.013 * sin(pi * t)
    return p, jaw, tex(121 - 38 * t + 10 * sin(a), 136 + 6 * cos(a))


grid(34, 27, chin, front)
oval(
    head + V((0, -0.349, -0.068)),
    X * 0.077,
    Y * 0.051,
    Z * 0.031,
    front,
    jaw,
    19,
    13,
    tex(74, 142),
)
for s in (-1, 1):

    def ridge(t):
        return chin(t, 0.22 * s)[0] + Z * 0.021

    tube(ridge, lambda t: 0.013 - 0.006 * t, jaw, gum, 29)
    for i in range(10):
        p = ridge(0.22 + 0.069 * i) - X * s * 0.011
        tube(
            lambda t: p + V((0, 0.006 * t, 0.022 * t)),
            lambda t: 0.005 * (1 - t) + 0.00023,
            jaw,
            ivory,
            9,
        )


def muscle(t):
    return snout + V((0, 0.252 - 0.302 * t, -0.079 + 0.022 * sin(t * pi) - 0.007 * t))


tube(muscle, lambda t: 0.021 - 0.013 * t, group("Tongue"), tongue, 31, 10)
for s in (-1, 1):

    def ribbon(t):
        return muscle(1) + V(
            (
                s * (0.071 * t - 0.021 * sin(pi * t)),
                -0.191 * t,
                -0.148 * t * t - 0.024 * sin(pi * t),
            )
        )

    tube(ribbon, lambda t: 0.0076 * (1 - t) + 0.00061, group("Fork"), tongue, 27)
# Flatten the narrow support patches on the stationary coils. All basal
# motion stays in the horizontal plane, including the sliding walk cycle.
for p in verts:
    if p.z < 0.058:
        p.z = 0.00023 + 0.05777 * max(0, (p.z - 0.014) / 0.044) ** 1.291
mesh = bpy.data.meshes.new("Resonant scales")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Organ Pipe Viper · Hollow Abbey", mesh)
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
actor.modifiers.new("Wind chest", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=104, Move=40, Attack=76, Hit=21, Victory=82, Yield=58)


def posed(line, t):
    return smooth(line, t)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    idle = sin(p) * (name == "Idle")
    moving = name == "Move"

    def lunge(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    taste = beat("Idle", 0.149, 0.243, 0.317, 0.439) + beat(
        "Idle", 0.568, 0.661, 0.698, 0.811
    )
    inhale = lunge(0, 7, 12, 21)
    low = lunge(5, 7, 14, 17)
    high = lunge(18, 20, 25, 28)
    tighten = lunge(7, 22, 24, 34)
    start = lunge(23, 34, 38, 63)
    snap = lunge(31, 35, 37, 46)
    recovery = lunge(42, 54, 59, 73)
    hit = beat("Hit", 0, 0.172, 0.194, 0.529)
    shake = beat("Hit", 0.126, 0.424, 0.456, 0.977)
    lift = beat("Victory", 0, 0.318)
    call = beat("Victory", 0.156, 0.392, 0.679, 0.816)
    pulse = sin(3 * p) * call
    bow = beat("Yield", 0, 0.478)
    droop = beat("Yield", 0.287, 0.948)
    key("Root")
    # The first twelve intervals move on the floor in traveling waves.
    # The inner bend is the fixed base of the straight thrust.
    body = []
    for i, q in enumerate(rest[: hip + 1]):
        ease_out = ease((hip - i) / 7)
        wave = sin(p - 1.21 * i / stride)
        curl = 1 + 0.084 * tighten - 0.039 * start + 0.061 * lift - 0.091 * droop
        travel = V((0.057 * wave, 0.029 * cos(p - 0.79 * i / stride), 0)) * moving
        offset = V(
            (
                q.x * (1 / curl - 1) + 0.023 * wave * (name == "Idle"),
                q.y * (curl - 1),
                0,
            )
        )
        body.append(q + ease_out * (travel + offset))
    # A series of target arcs pulls the neck upright, winds the bend and
    # extends it. A backward/forward reach solve preserves vertebra lengths.
    strike = [
        line[12],
        V((0.013, -0.46, 0.552)),
        V((0.047, -0.683, 0.718)),
        V((0.04, -0.903, 0.798)),
        V((0.02, -1.176, 0.817)),
        V((0.012, -1.388, 0.791)),
        V((0, -1.63, 0.77)),
        V((0, -1.849, 0.761)),
    ]
    lowered = [
        line[12],
        V((0.131, -0.266, 0.397)),
        V((0.303, -0.091, 0.461)),
        V((0.369, 0.137, 0.469)),
        V((0.159, 0.328, 0.488)),
        V((-0.116, 0.223, 0.469)),
        V((-0.257, 0.071, 0.417)),
        V((-0.271, -0.183, 0.39)),
    ]
    chain = []
    for i, q in enumerate(rest[hip:]):
        u = i / (tip - hip)
        side = sin(p * 2 + 1.43 * u) * moving
        offset = V(
            (
                0.084 * idle
                + 0.101 * side
                + 0.044 * taste
                + 0.033 * low
                - 0.057 * high
                + 0.129 * hit
                - 0.12 * shake
                + 0.1 * pulse
                - 0.126 * bow,
                0.047 * idle
                + 0.031 * side
                + 0.101 * tighten
                + 0.138 * hit
                + 0.103 * shake
                + 0.079 * recovery
                + 0.09 * lift,
                0.035 * idle
                + 0.026 * side
                + 0.052 * inhale
                - 0.134 * tighten
                - 0.091 * hit
                - 0.211 * shake
                - 0.08 * recovery
                + 0.068 * lift
                + 0.037 * pulse
                - 0.257 * bow,
            )
        )
        point = (q + offset * ease(u)).lerp(posed(strike, i / stride), start)
        chain.append(point.lerp(posed(lowered, i / stride), droop))
    target = chain[-1]
    for _ in range(7):
        chain[-1] = target
        for i in range(len(lengths) - 1, -1, -1):
            chain[i] = (
                chain[i + 1] + (chain[i] - chain[i + 1]).normalized() * lengths[i]
            )
        chain[0] = body[-1]
        for i, h in enumerate(lengths):
            chain[i + 1] = chain[i] + (chain[i + 1] - chain[i]).normalized() * h
    body.extend(chain[1:])
    turns = []
    for i, q in enumerate(body):
        a = max(0, i - 1)
        b = min(tip, i + 1)
        old = rest[b] - rest[a]
        now = body[b] - body[a]
        if i <= hip:
            spin = Q(Z, old.xy.angle_signed(now.xy) * -1)
        else:
            spin = basis(now, X) @ basis(old, X).inverted()
        if i == tip:
            spin = Q(
                Z,
                -0.144 * idle
                + 0.166 * taste
                + 0.081 * moving * sin(p)
                - 0.153 * tighten
                + 0.162 * hit
                - 0.118 * shake
                + 0.138 * pulse
                + 0.137 * droop,
            ) @ Q(
                X,
                0.031 * idle
                - 0.098 * inhale
                + 0.057 * high
                + 0.069 * start
                + 0.079 * snap
                - 0.167 * hit
                + 0.157 * shake
                - 0.104 * lift
                + 0.161 * bow,
            )
        turns.append(spin)
        key(tag(i), spin, q - rest[i])
    gape = (
        0.327
        + 0.047 * idle
        + 0.039 * taste
        + 0.052 * moving * sin(p)
        + 0.212 * low
        + 0.359 * high
        + 0.318 * start
        - 0.519 * snap
        + 0.129 * hit
        - 0.085 * shake
        + 0.273 * call
        - 0.241 * bow
    )
    key("Jaw", Q(X, gape))
    for s in (-1, 1):
        key(
            f"Eye.{s}",
            Q(
                Z,
                -0.162 * idle
                + 0.144 * taste
                - 0.131 * high
                + 0.118 * hit
                - 0.11 * call
                + 0.091 * droop,
            ),
        )
        key(f"Fang.{s}", Q(X, 0.84 - 1.39 * gape))
    extend = taste + 0.18 * moving + 0.57 * low + 0.324 * high + 0.494 * call
    key(
        "Tongue",
        Q(X, 0.071 * sin(8 * p) * extend),
        V((0, 0.023 * (1 - extend), 0.052 * (1 - extend))),
    )
    lingual = rig.pose.bones["Tongue"]
    lingual.scale = (0.231 + 0.769 * extend,) * 3
    lingual.keyframe_insert("scale", frame=f)
    key(
        "Fork",
        Q(Z, 0.239 * sin(8 * p) * extend)
        @ Q(X, 0.158 * sin(12 * p) * extend - 0.483 * (1 - extend)),
    )
    for label, (i, v, h, r, point, axis, x, n) in pipes.items():
        # Keep the long tubes upright on their swivels as the neck uncoils.
        j = round(v * stride)
        tilt = turns[j].inverted().slerp(Q(), 0.34 if 15 <= i <= 22 else 0.79)
        tremor = (
            0.031
            * sin(f * 2.21 + i)
            * ((low if i == 19 else high if i == 20 else 0) + call)
        )
        key(
            label,
            tilt
            @ Q(
                Y,
                tremor
                + 0.019 * idle
                + 0.026 * sin(p + i) * moving
                + 0.043 * hit
                - 0.039 * shake,
            ),
        )
        if i in (19, 20):
            note = low if i == 19 else high
            note += (
                beat("Victory", 0.147, 0.217, 0.33, 0.437)
                if i == 19
                else beat("Victory", 0.378, 0.447, 0.593, 0.751)
            )
            title = "Bass" if i == 19 else "Treble"
            key(title, Q(), n * r * 0.287 * note)
            key(title + " bell", Q(), axis * 0.087 * note)
            bell = rig.pose.bones[title + " bell"]
            bell.scale = (1 + 0.674 * note, 1, 1 + 0.674 * note)
            bell.keyframe_insert("scale", frame=f)


bake(rig, tuple(counts.values()), pose)
