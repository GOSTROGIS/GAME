"""Coil Sail Adder. Gloamharbor | crossed hemp, sailmaker’s rings and storm canvas."""

import bpy, sys, random
from math import sin, cos, pi, exp as math_exp
from bisect import bisect_left
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 53472
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(8291)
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


front = paint("Harbor scales", folder / "march-concepts/coil_sail_adder.webp")
back = paint("Tar scales", folder / "march-back-paintings/coil_sail_adder-rear.webp")
for m in (front, back):
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.429
    shader.inputs["Specular IOR Level"].default_value = 0.292
hidebase = material("Hemp undercoat", (0.036, 0.023, 0.019))
iron = material("Socket", (0.043, 0.026, 0.014))
brass = material("Brow", (0.394, 0.256, 0.149))
bright = material("Iris fleck", (0.718, 0.483, 0.201))
soot = material("Nostril", (0.014, 0.009, 0.006))
slate = material("Orbital scales", (0.086, 0.052, 0.037))
amber = material("Umber iris", (0.544, 0.289, 0.034))
white = material("Reflection", (0.945, 0.901, 0.863))
pupil = material("Pupil", (0.006, 0.003, 0.003))
for m in (amber, pupil, white):
    m.roughness = 0.123
ivory = material("Old fang", (0.836, 0.764, 0.701))
ivory.use_nodes = True
ivory.surface_render_method = "BLENDED"
s = ivory.node_tree.nodes["Principled BSDF"]
s.inputs["Roughness"].default_value = 0.123
s.inputs["Alpha"].default_value = 1.0
s.inputs["IOR"].default_value = 1.43
s.inputs["Coat Weight"].default_value = 0.516
glass = material("Fang edge", (0.834, 0.734, 0.584))
glass.roughness = 0.116
gum = material("Gum", (0.394, 0.113, 0.084))
dark = material("Gullet", (0.098, 0.018, 0.009))
tongue = material("Tongue", (0.324, 0.078, 0.046))
leather = material("Braided leather", (0.058, 0.027, 0.011))
fiber = material("Twine", (0.211, 0.08, 0.024))
horn = material("Horn", (0.657, 0.566, 0.439))
shadow = material("Ridge dark", (0.061, 0.035, 0.018))
chip = material("Ridge", (0.527, 0.381, 0.273))
flake = material("Bronze edge", (0.244, 0.149, 0.063))


def tex(x, y):
    return (x / 560, 1 - y / 560)


# Compress the ground coil toward the back and knot the returning loop
# over the outside turn. The upper body carries a pronounced lateral S.
line = [
    V(q)
    for q in [
        (0.293, 0.941, 0.015),
        (0.581, 0.601, 0.045),
        (-0.109, 0.379, 0.084),
        (-0.352, -0.088, 0.116),
        (-0.067, -0.322, 0.127),
        (0.428, -0.274, 0.141),
        (0.596, 0.097, 0.145),
        (0.433, 0.492, 0.232),
        (-0.313, 0.567, 0.267),
        (-0.744, 0.219, 0.177),
        (-0.779, -0.411, 0.168),
        (-0.316, -0.698, 0.174),
        (0.231, -0.628, 0.267),
        (0.596, -0.251, 0.37),
        (0.616, 0.215, 0.594),
        (0.265, 0.281, 0.846),
        (-0.076, 0.139, 1.05),
        (-0.113, 0.069, 1.36),
        (-0.071, -0.104, 1.579),
        (0, -0.386, 1.624),
    ]
]
radii = [
    0.004,
    0.053,
    0.079,
    0.101,
    0.124,
    0.139,
    0.143,
    0.151,
    0.153,
    0.158,
    0.161,
    0.166,
    0.163,
    0.157,
    0.141,
    0.13,
    0.124,
    0.119,
    0.113,
    0.101,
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
    eyes[s] = head + V((s * 0.123, -0.228, 0.052))
    p = eyes[s]
    joint("Eye" + k, p, p - Y * 0.051, "Head")
    p = head + V((s * 0.077, -0.341, -0.022))
    joint("Fang" + k, p, p - Z * 0.097, "Head")

# A hood cut on the bias and three overlapping weather flaps.
sails = [(57, head), (54, line[18]), (51, line[17]), (48, line[16])]
for i, (anchor, o) in enumerate(sails):
    for side in (-1, 1):
        label = f"Sail.{i}.{side}"
        joint(label, o, o + X * side * 0.187, tag(anchor))
        if i == 0:
            node = o + V((side * 0.254, 0.069, -0.189))
            joint(f"Pendant.{side}", node, node - Z * 0.24, label)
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
    q = 19 * t
    return skin(q, tau * u), weight(q), (t, u)


grid(232, 32, hide, hidebase)
# Broad overlapping shields. Taller keeled scales along the spine, broad
# ventral scutes, and small ochre seam stains break up the dark ground.
travel = 0.036
i = 0
while travel < distance[-1] - 0.006:
    t = param(travel)
    r = smooth(radii, t)
    step = max(0.037, 0.601 * r)
    count = max(8, round(tau * r / (step * 0.849)))
    for j in range(count):
        a = tau * (j + 0.5 * (i % 2)) / count
        keel = ease((cos(a) - 0.421) / 0.561)
        belly = cos(a) < -0.54 and t > 12
        patina = (i + j * 3) % 17 == 0 or (j + 2 * i) % 57 == 0
        mat = back if patina else front
        x, y = (
            (rng.uniform(161, 203), rng.uniform(368, 401))
            if patina
            else (rng.uniform(196, 219), rng.uniform(392, 419))
        )
        if belly:
            x, y = 430, 247
        roll = rng.uniform(-0.081, 0.081)

        def plate(u, v):
            k = 2 * v - 1
            shape = (sin(pi * u) ** (0.362 if belly else 0.694)) * (
                1.036 + 0.109 * sin(tau * u)
            )
            z = travel + step * (0.512 - u * (1.401 + 0.256 * keel))
            q = param(z)
            angle = a + roll * u + k * shape * 4.216 / count
            h = (
                0.012
                + 0.088 * u
                + shape * (1 - 0.679 * abs(k)) * (0.094 + 0.093 * keel)
            )
            p = skin(q, angle, h * r)
            return p, weight(q), tex(x + 6 * k, y + 9 * u)

        grid(6, 4, plate, mat, True)
        if t > 1 and (i + 3 * j) % 4 == 1:
            # Two cut edges catch light on the underside of the free lip.
            for k in (-1, 1):

                def rim(u):
                    a = 0.468 + 0.503 * u
                    return plate(a, 0.5 + k * 0.491)

                tube(
                    lambda u: rim(u)[0],
                    lambda u: 0.00157 * (1 - 0.36 * u),
                    lambda u: rim(u)[1],
                    shadow if not patina else horn,
                    4,
                    3,
                )
        if keel > 0.647 and t > 2:
            tube(
                lambda u: plate(0.239 + 0.718 * u, 0.5)[0],
                lambda u: r * 0.013 * (1 - u) + 0.00051,
                lambda u: plate(0.239 + 0.718 * u, 0.5)[1],
                flake,
                4,
                3,
            )
        if (i + j * 5) % 8 == 0:
            tube(
                lambda v: plate(0.912, v)[0],
                0.00139,
                lambda v: plate(0.912, v)[1],
                chip,
                5,
                3,
            )
    i += 1
    travel += step
# Broad triangular viper skull with inset slit pupils, pits in the upper
# lip, imbricated cheek scales, a mobile lower jaw and folding front fangs.
skull = group("Head")
jaw = group("Jaw")
rows = [
    V((0.103, 0.013, 0.092, 0.091)),
    V((-0.017, 0.008, 0.128, 0.092)),
    V((-0.106, 0.006, 0.165, 0.114)),
    V((-0.177, 0.018, 0.163, 0.095)),
    V((-0.248, 0.016, 0.139, 0.097)),
    V((-0.304, 0.018, 0.111, 0.082)),
    V((-0.383, 0.021, 0.084, 0.064)),
    V((-0.418, 0.019, 0.046, 0.046)),
    V((-0.423, 0.017, 0.003, 0.004)),
]


def face(t, a):
    y, z, r, h = smooth(rows, t * 8)
    p = V((r * sin(a), y, z + h * cos(a)))
    p.z = max(-0.041 + 0.014 * t, p.z)
    p.x *= 1 - 0.116 * math_exp(
        -(((p.y + 0.228) / 0.046) ** 2) - ((p.z - 0.052) / 0.041) ** 2
    )
    return head + p


def cranium(t, u):
    p = face(t, tau * u)
    return (
        p,
        skull,
        tex(378 - 108 * (p.y - head.y) + 59 * p.x, 67 - 124 * (p.z - head.z)),
    )


grid(49, 41, cranium, front)


# A row of inset scales curves over the rostrum. The paired pits
# remain visible when looking straight down the centre of the lunge.
for j in range(-2, 3):
    p = head + V((j * 0.014, -0.416 + 0.003 * j * j, 0.051 - 0.002 * j * j))
    oval(p, X * 0.011, Y * 0.011, Z * 0.009, iron, skull, 9, 6)
for j in range(-2, 3):
    p = head + V((j * 0.016, -0.422 + 0.003 * j * j, 0.019))
    oval(p, X * 0.011, Y * 0.009, Z * 0.019, slate, skull, 13, 8, tex(437, 72))
for side in (-1, 1):
    p = head + V((side * 0.047, -0.423, 0.029))
    x = V((0.824 * side, 0.553, 0))
    n = V((side * 0.553, -0.824, 0))
    oval(p, x * 0.016, n * 0.012, Z * 0.009, soot, skull, 17, 9)
    tube(
        lambda t: p + n * 0.004 + x * 0.017 * cos(tau * t) + Z * 0.011 * sin(tau * t),
        0.0021,
        skull,
        slate,
        16,
        5,
    )
oval(
    head + V((0, -0.034, -0.029)),
    X * 0.109,
    Y * 0.137,
    Z * 0.069,
    front,
    skull,
    24,
    14,
    tex(392, 72),
)
for i in range(17):
    t = 0.103 + 0.047 * i
    for j in range(12):
        a = (j - 5.5 + 0.45 * (i % 2)) * 0.292
        surface = face(t, a)
        if (
            abs(surface.y - head.y + 0.228) < 0.049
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
                tex(379 + 24 * t + 9 * v, 48 + 9 * u + 4 * sin(i * 3 + j)),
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
    tube(lambda t: seam(0.135 + 0.791 * t, s), 0.0093, skull, chip, 31)
    # Recessed occipital ridge tapers to a blade over the eye.
    for j in range(4):
        p = head + V((s * (0.129 - 0.004 * j), -0.238 + 0.012 * j, 0.077 + 0.008 * j))
        tube(
            lambda t: p
            + V((s * (0.054 * t - 0.011 * t * t), 0.136 * t, 0.024 * sin(pi * t))),
            lambda t: 0.017 * (1 - t) ** 0.827 + 0.0001,
            skull,
            chip if j % 2 else horn,
            14,
            8,
        )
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
            tex(382 + 19 * v, 64),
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
    c = head + V((s * 0.077, -0.341, -0.022))

    def fang(t):
        return c + V(
            (s * 0.011 * sin(pi * t), -0.025 * sin(pi * t) + 0.034 * t * t, -0.172 * t)
        )

    tube(
        fang,
        lambda t: 0.022 * (1 - t) ** 0.708 + 0.00076,
        group("Fang" + k),
        ivory,
        24,
        11,
    )
    for sign in (-1, 1):
        tube(
            lambda t: fang(t)
            + (s * X * 0.836 - Y * sign * 0.517) * (0.022 * (1 - t) ** 0.708),
            lambda t: 0.00237 * (1 - t) + 0.00028,
            group("Fang" + k),
            glass if sign < 0 else white,
            13,
            4,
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
    return p, jaw, tex(376 + 16 * t + 7 * sin(a), 77 + 5 * cos(a))


grid(34, 27, chin, front)
for edge in (0, 1):

    def cap(t, v):
        p = chin(edge, v)[0]
        c = (chin(edge, 0)[0] + chin(edge, 0.5)[0]) * 0.5
        q = c.lerp(p, t) - Y * 0.007 * (1 - t)
        return q, jaw, tex(398 + 231 * q.x, 72 - 187 * (q.z - c.z))

    grid(6, 20, cap, front, edge == 1)
for i in range(12):
    for side in (-1, 1):
        p = chin(0.113 + 0.076 * i, side * 0.261)[0]
        oval(p, X * 0.009, Y * 0.021, Z * 0.014, front, jaw, 9, 6, tex(398 + i % 7, 77))
oval(
    head + V((0, -0.349, -0.068)),
    X * 0.077,
    Y * 0.051,
    Z * 0.031,
    front,
    jaw,
    19,
    13,
    tex(393, 71),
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
    return snout + V((0, 0.252 - 0.298 * t, -0.105 + 0.018 * sin(t * pi) - 0.066 * t))


tube(muscle, lambda t: 0.021 - 0.013 * t, group("Tongue"), tongue, 31, 10)
for s in (-1, 1):

    def ribbon(t):
        return muscle(1) + V(
            (
                s * (0.071 * t - 0.021 * sin(pi * t)),
                -0.163 * t,
                -0.138 * t * t - 0.024 * sin(pi * t),
            )
        )

    tube(ribbon, lambda t: 0.0076 * (1 - t) + 0.00061, group("Fork"), tongue, 27)


# Raised hemp crosses the scale rows with alternating over-under passes.
# Arc-length sampling keeps one twist pitch through all four turns.
thread = material("Bleached hemp", (0.457, 0.275, 0.129))
oak = material("Oxidized eyelet", (0.336, 0.198, 0.081))
oak.metallic = 0.612
navy = paint(
    "Navy sailcloth", folder / "march-back-paintings/coil_sail_adder-rear.webp"
)
navy.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.902
# Pitch-dyed sailcloth retains the painted weave and creases.
tree = navy.node_tree
bsdf = tree.nodes["Principled BSDF"]
bsdf.inputs["Specular IOR Level"].default_value = 0.179
dye = tree.nodes.new("ShaderNodeMix")
dye.data_type = "RGBA"
dye.blend_type = "MULTIPLY"
dye.inputs[0].default_value = 1.0
dye.inputs[7].default_value = (0.18, 0.295, 0.791, 1)
tree.links.new(bsdf.inputs["Base Color"].links[0].from_socket, dye.inputs[6])
tree.links.new(dye.outputs[2], bsdf.inputs["Base Color"])
for side in (-1, 1):
    for lane in (0, 1):

        def rope(u, offset=0):
            length = 0.197 + u * (distance[1698] - 0.197)
            t = param(length)
            a = lane * pi + side * (length * 6.176 + 0.253)
            r = smooth(radii, t)
            layer = 0.021 * sin(length * 12.352 + 0.506 + side * pi * 0.5)
            return skin(t, a + offset, r * (0.18 + side * 0.029 + layer)), weight(t), r

        for i in (-1, 0, 1):
            tube(
                lambda u: rope(u, i * 0.055 + 0.029 * sin(157 * tau * u + i * 2.094))[
                    0
                ],
                lambda u: rope(u)[2] * (0.047 + 0.006 * cos(157 * tau * u + i * 2.094)),
                lambda u: rope(u)[1],
                [fiber, thread, flake][i],
                613,
                4,
            )


def rimring(o, x, z, r, w):
    tube(lambda u: o + r * (cos(tau * u) * x + sin(tau * u) * z), 0.0039, w, oak, 18, 6)


for i, (anchor, o) in enumerate(sails):
    for side in (-1, 1):
        label = f"Sail.{i}.{side}"

        def cloth(u, v):
            # u down the weft, v around the neck from spine to cutaway
            a = (1.91 + 0.24 * sin(pi * u)) * v
            relief = 0.013 * cos(23 * v + 2 * u + i) + 0.005 * cos(51 * v - 1.1 * u + i)
            height = 0.02 * sin(23 * v + i * 3) * u**5
            if i == 0:
                pos = V(
                    (
                        side * (0.117 + 0.158 * u + relief) * sin(a),
                        (0.216 + 0.062 * u + relief) * cos(a)
                        - 0.227 * (1 - u) ** 2 * (0.57 + v * 0.31),
                        0.177 - 0.378 * u - 0.028 * v + height,
                    )
                )
            else:
                r = 0.132 + 0.176 * u + relief
                pos = V(
                    (
                        side * r * sin(a),
                        r * cos(a) + 0.069 * u,
                        0.127 - 0.421 * u + 0.046 * v + height,
                    )
                )
                if i == 1:
                    pos.y += 0.056
                if i == 3:
                    pos.x += 0.223 * u
            w = mix(tag(anchor), label, ease(v * 1.21) * (0.152 + 0.848 * ease(u)))
            return o + pos, w, tex(270 + 37 * v - 21 * u + i * 7, 34 + 56 * u + 9 * v)

        grid(17, 38, cloth, navy, side < 0)
        for h in (0.672, 0.986):
            tube(
                lambda t: cloth(h, t)[0], 0.0038, lambda t: cloth(h, t)[1], fiber, 43, 5
            )
            for j in range(16):
                v = (j + 0.4) / 16
                tube(
                    lambda t: cloth(h - 0.037 + 0.069 * t, v + 0.027 * t)[0],
                    0.0029,
                    lambda t: cloth(h, t * 0 + v)[1],
                    thread,
                    2,
                    4,
                )
        tube(lambda t: cloth(t, 1)[0], 0.0051, lambda t: cloth(t, 1)[1], oak, 21, 5)
        for v in (0.181, 0.542, 0.94):
            q, w, _ = cloth(0.998, v)
            x = (cloth(0.998, v + 0.012)[0] - q).normalized()
            rimring(q - Z * 0.018, x, Z, 0.024, w)
            for j in (-1, 1):
                tube(
                    lambda u: q + j * 0.017 * x - Z * (u * 0.021 - 0.009),
                    0.006,
                    w,
                    leather,
                    2,
                    5,
                )
            if v > 0.81 and i == 0:
                chain = group(f"Pendant.{side}")

                def dropline(t):
                    return q + V(
                        (0.018 * side * sin(pi * t), -0.036 * t, -0.045 - 0.336 * t)
                    )

                for j in range(3):
                    a = tau * j / 3
                    tube(
                        lambda t: dropline(t)
                        + 0.006 * V((cos(a + 46 * t), sin(a + 46 * t), 0)),
                        0.0056,
                        chain,
                        [fiber, thread, flake][j],
                        48,
                        5,
                    )
                rimring(dropline(1) - Z * 0.041, X * 0.77 + Y * 0.58, Z, 0.038, chain)
        for j in range(18):
            v = rng.uniform(0.06, 0.98)
            q, w, _ = cloth(1, v)
            d = V((rng.uniform(-0.019, 0.019), 0.021, rng.uniform(-0.071, -0.016)))
            tube(
                lambda t: q + t * d + X * 0.006 * sin(t * 7),
                lambda t: 0.0024 * (1 - t) + 0.0003,
                w,
                fiber,
                5,
                3,
            )


# Forehead canopy, sewn into the upper hood and cut back at both temples.
def canopy(u, v):
    a = (v - 0.5) * (3.72 - 1.71 * u)
    p = head + V(
        (
            0.228 * sin(a),
            0.093 - 0.429 * u + 0.154 * abs(sin(a)) + 0.009 * cos(17 * a) * u,
            0.184 * cos(a) + 0.019 - 0.029 * u + 0.011 * sin(13 * a + 2 * u),
        )
    )
    return p, skull, tex(263 + 44 * v, 31 + 32 * u)


grid(19, 44, canopy, navy, True)
tube(lambda t: canopy(1, t)[0], 0.006, skull, oak, 51, 6)
for v in (0.185, 0.807, 0.474):
    tube(lambda t: canopy(t, v)[0] + Z * 0.005, 0.004, skull, fiber, 21, 6)
    for j in range(14):
        tube(
            lambda t: canopy((j + 0.4 + 0.31 * t) / 14, v - 0.013 + 0.026 * t)[0]
            + Z * 0.007,
            0.0028,
            skull,
            thread,
            3,
            4,
        )
# Open the jaw in the rest pose with a soft, skin-weighted commissure.
for side in (-1, 1):

    def fold(u, v):
        q = seam(0.196 + 0.227 * u - 0.026 * sin(v * pi), side) - X * side * (
            0.017 + 0.013 * sin(v * pi)
        )
        return q - Z * (0.012 + 0.041 * v), mix("Head", "Jaw", v), (u, v)

    grid(11, 8, fold, tongue)
    for r in (0.182, 0.437, 0.726, 0.964):
        tube(
            lambda t: fold(r, t)[0] + X * side * 0.001,
            0.00291,
            lambda t: mix("Head", "Jaw", t),
            gum,
            9,
            5,
        )
    tube(lambda t: fold(1, t)[0], 0.0051, lambda t: mix("Head", "Jaw", t), gum, 9, 6)


def throat(u, v):
    # Skin between both folds and the soft palate as the jaw opens.
    p = seam(0.281, 1)
    p.x = (p.x - 0.02) * (u * 2 - 1)
    p.z -= 0.043 * v
    p.y += 0.014 * sin(pi * u)
    return p, mix("Head", "Jaw", v), (u, v)


grid(21, 12, throat, dark)
for i, (p, row) in enumerate(zip(verts, weights)):
    amount = sum(w for n, w in row if n == "Jaw")
    if amount:
        verts[i] = hinge + Q(X, amount * 0.114) @ (p - hinge)
# Flatten the narrow support patches on the stationary coils. All basal
# motion stays in the horizontal plane, including the sliding walk cycle.
for p in verts:
    if p.z < 0.058:
        p.z = 0.00023 + 0.05777 * max(0, (p.z - 0.014) / 0.044) ** 1.291
mesh = bpy.data.meshes.new("Arrowhead scales")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Coil Sail Adder · Gloamharbor", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = len(f.vertices) > 3
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Bowsprit", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    sum(len(f) - 2 for f in faces),
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)

counts = dict(Idle=106, Move=44, Attack=82, Hit=20, Victory=84, Yield=58)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)
    idle = name == "Idle"
    move = name == "Move"

    def snap(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    taste = beat("Idle", 0.239, 0.327, 0.373, 0.435) + beat(
        "Idle", 0.621, 0.677, 0.786, 0.899
    )
    glance = beat("Idle", 0.109, 0.392, 0.479, 0.781)
    load = snap(0, 16, 21, 31)
    gust = snap(7, 26, 28, 37)
    burst = snap(27, 37, 37, 63)
    latch = snap(35, 38, 40, 48)
    haul = snap(38, 53, 58, 77)
    recoil = beat("Hit", 0, 0.193, 0.248, 0.624)
    stagger = beat("Hit", 0.141, 0.512, 0.581, 0.999)
    claim = beat("Victory", 0.128, 0.309, 0.982, 1.1)
    twist = beat("Victory", 0.23, 0.571, 0.683, 0.888)
    faint = beat("Yield", 0, 0.421, 0.513, 0.926)
    settle = beat("Yield", 0.281, 0.852)
    key("Root")
    body = []
    for i, q in enumerate(rest[: hip + 1]):
        u = ease((hip - i) / 9)
        phase = p * 2 + i * 0.342
        slide = move * V((0.063 * sin(phase), 0.086 * cos(phase), 0))
        gather = (
            0.152 * gust - 0.09 * burst + 0.063 * recoil - 0.18 * settle + 0.091 * twist
        )
        shift = V(
            (
                -q.x * gather + 0.019 * idle * cos(phase),
                0.052 * idle * sin(p + i * 0.234) - gather * q.y,
                0,
            )
        )
        body.append(q + u * (slide + shift))

    def arc(*pts):
        return [line[12]] + [V(q) for q in pts]

    strike = arc(
        (0.592, -0.264, 0.467),
        (0.511, -0.043, 0.723),
        (0.224, -0.251, 0.967),
        (0.106, -0.642, 0.989),
        (0.008, -1.047, 0.85),
        (0.002, -1.443, 0.771),
        (0, -1.903, 0.709),
    )
    fall = arc(
        (0.618, -0.477, 0.406),
        (0.689, -0.084, 0.394),
        (0.552, 0.227, 0.337),
        (0.176, 0.409, 0.456),
        (-0.157, 0.328, 0.428),
        (-0.336, 0.031, 0.468),
        (-0.367, -0.294, 0.472),
    )
    chain = []
    for i, q in enumerate(rest[hip:]):
        u = i / (tip - hip)
        surge = move * sin(2 * p - 3.26 * u)
        lee = idle * cos(p + 1.07 * u)
        shift = V(
            (
                0.163 * surge
                + 0.077 * lee
                - 0.16 * glance
                - 0.112 * load
                + 0.119 * gust
                - 0.19 * haul
                - 0.224 * recoil
                + 0.116 * stagger
                - 0.452 * twist
                + 0.281 * faint,
                0.077 * surge
                + 0.034 * lee
                + 0.089 * load
                + 0.227 * gust
                + 0.134 * haul
                + 0.136 * recoil
                + 0.04 * claim
                + 0.099 * faint,
                0.061 * surge
                - 0.031 * lee
                - 0.156 * load
                + 0.204 * gust
                - 0.134 * haul
                + 0.025 * recoil
                - 0.206 * stagger
                + 0.245 * claim
                - 0.114 * twist * sin(3 * p)
                - 0.423 * faint,
            )
        )
        a = q + shift * ease(u)
        for pts, amount in ((strike, burst), (fall, settle)):
            a = a.lerp(smooth(pts, i / stride), amount)
        chain.append(a)
    guide = list(chain)
    target = chain[-1]
    for _ in range(12):
        chain[-1] = target
        for i in reversed(range(len(lengths))):
            chain[i] = (
                chain[i + 1] + (chain[i] - chain[i + 1]).normalized() * lengths[i]
            )
        chain[0] = body[-1]
        for i, h in enumerate(lengths):
            chain[i + 1] = chain[i] + (chain[i + 1] - chain[i]).normalized() * h
    # Preserve the low bend over the outer turn. Near the ground the free
    # chain can otherwise invert the first mobile vertebra inside the coil.
    for i in range(1, 9):
        chain[i] = chain[i].lerp(guide[i], settle * ease((9 - i) / 5))
    body.extend(chain[1:])
    for i, q in enumerate(body):
        a = max(0, i - 1)
        b = min(tip, i + 1)
        old = rest[b] - rest[a]
        now = body[b] - body[a]
        if i <= hip:
            turn = Q(Z, -old.xy.angle_signed(now.xy))
        else:
            turn = old.rotation_difference(now)
        if i == tip:
            turn = Q(
                Z,
                0.153 * idle * sin(p)
                - 0.217 * glance
                + 0.121 * move * sin(2 * p)
                - 0.29 * load
                + 0.211 * gust
                - 0.281 * haul
                + 0.266 * recoil
                - 0.197 * stagger
                + -0.516 * twist
                - 0.236 * settle,
            ) @ Q(
                X,
                -0.071 * idle * sin(p)
                + 0.071 * move * sin(p)
                + 0.063 * load
                - 0.241 * gust
                + 0.117 * burst
                + 0.042 * latch
                + 0.172 * haul
                - 0.123 * recoil
                + 0.231 * stagger
                - 0.131 * claim
                + 0.221 * faint,
            )
        key(tag(i), turn, q - rest[i])
    gape = (
        0.166
        + 0.073 * idle * sin(p)
        + 0.081 * taste
        - 0.107 * move
        - 0.067 * load
        + 0.397 * gust
        + 0.877 * burst
        - 0.617 * latch
        - 0.017 * haul
        + 0.209 * recoil
        - 0.122 * stagger
        + 0.461 * claim
        - 0.081 * faint
        - 0.081 * settle
    )
    key("Jaw", Q(X, gape - 0.114))
    for s in (-1, 1):
        key(
            f"Eye.{s}",
            Q(
                Z,
                0.157 * glance
                - 0.141 * move * sin(2 * p)
                + 0.153 * load
                + 0.062 * burst
                - 0.247 * recoil
                + 0.172 * twist
                - 0.173 * settle,
            ),
        )
        key(f"Fang.{s}", Q(X, 0.738 - 1.167 * gape))
    extend = (
        0.322
        + 0.671 * taste
        + 0.217 * move
        + 0.071 * gust
        + 0.683 * claim
        + 0.117 * recoil
        - 0.059 * faint
    )
    key(
        "Tongue",
        Q(X, 0.118 * sin(9 * p) * extend),
        V((0, 0.069 * (1 - extend), 0.074 * (1 - extend))),
    )
    b = rig.pose.bones["Tongue"]
    b.scale = (extend,) * 3
    b.keyframe_insert("scale", frame=f)
    key(
        "Fork",
        Q(Z, 0.269 * sin(8 * p) * extend)
        @ Q(X, 0.093 * sin(11 * p) * extend - 0.417 * (1 - extend)),
    )

    for i, (anchor, o) in enumerate(sails):
        wind = snap(8 + i, 23 + i, 28 + i, 39 + i)
        rebound = snap(31 + i, 41 + i, 43 + i, 61 + i)
        for side in (-1, 1):
            flutter = 0.054 * sin(4 * p - i * 1.7 + side) * idle + 0.119 * move * sin(
                3 * p - i
            )
            amplitude = (
                0.359 * wind
                + 0.128 * claim
                + 0.132 * recoil
                - 0.114 * settle
                + 0.14 * rebound
            )
            key(
                f"Sail.{i}.{side}",
                Q(Y, -side * (amplitude + flutter))
                @ Q(X, 0.36 * rebound + 0.223 * stagger),
                V(
                    (
                        side * (amplitude + 0.051 * wind) * 0.777,
                        0.206 * wind + 0.079 * rebound,
                        0.051 * wind,
                    )
                ),
            )
    for side in (-1, 1):
        key(
            f"Pendant.{side}",
            Q(
                X,
                0.206 * idle * cos(2 * p + side)
                + 0.356 * move * sin(2 * p)
                + 0.581 * gust
                + 0.839 * burst
                - 0.566 * haul
                + 1.63 * settle
                - 0.577 * recoil,
            )
            @ Q(Y, side * (0.241 * twist + 0.171 * load + 0.095 * sin(4 * p) * idle)),
        )


bake(rig, tuple(counts.values()), pose)
