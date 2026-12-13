"""Whitepan Viper. Salt Waste Frontier | flaked crown, salt crust and raised scutes."""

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
assert len(scan.data.vertices) == 18598
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(7189)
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


front = paint("Bone scales", folder / "march-concepts/whitepan_viper.webp")
back = paint("Gypsum", folder / "march-back-paintings/whitepan_viper-rear.webp")
for m in (front, back):
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.429
    shader.inputs["Specular IOR Level"].default_value = 0.292
hidebase = material("Salt undercoat", (0.423, 0.343, 0.286))
iron = material("Socket", (0.043, 0.026, 0.014))
brass = material("Brow", (0.394, 0.256, 0.149))
bright = material("Iris fleck", (0.718, 0.483, 0.201))
soot = material("Nostril", (0.014, 0.009, 0.006))
slate = material("Orbital scales", (0.437, 0.327, 0.252))
amber = material("Umber iris", (0.168, 0.089, 0.046))
white = material("Reflection", (0.945, 0.901, 0.863))
pupil = material("Pupil", (0.006, 0.003, 0.003))
for m in (amber, pupil, white):
    m.roughness = 0.123
ivory = material("Clear fang", (0.836, 0.764, 0.701))
ivory.use_nodes = True
ivory.surface_render_method = "BLENDED"
s = ivory.node_tree.nodes["Principled BSDF"]
s.inputs["Roughness"].default_value = 0.123
s.inputs["Alpha"].default_value = 0.697
s.inputs["IOR"].default_value = 1.43
s.inputs["Coat Weight"].default_value = 0.516
glass = material("Fang edge", (0.674, 0.749, 0.814))
glass.roughness = 0.116
gum = material("Gum", (0.394, 0.113, 0.084))
dark = material("Gullet", (0.098, 0.018, 0.009))
tongue = material("Tongue", (0.324, 0.078, 0.046))
leather = material("Braided leather", (0.058, 0.027, 0.011))
fiber = material("Twine", (0.211, 0.08, 0.024))
crust = material("Salt crust", (0.657, 0.566, 0.439))
shadow = material("Flint dark", (0.269, 0.154, 0.101))
chip = material("Flint", (0.527, 0.381, 0.273))
flake = material("Chalk edge", (0.814, 0.726, 0.614))


def tex(x, y):
    return (x / 607, 1 - y / 607)


# Compress the ground coil toward the back and knot the returning loop
# over the outside turn. The upper body carries a pronounced lateral S.
line = [
    V(q)
    for q in [
        (0.948, 0.429, 0.019),
        (0.552, 0.593, 0.054),
        (-0.109, 0.379, 0.084),
        (-0.352, -0.088, 0.116),
        (-0.067, -0.322, 0.127),
        (0.428, -0.274, 0.141),
        (0.596, 0.097, 0.145),
        (0.291, 0.466, 0.282),
        (-0.313, 0.567, 0.286),
        (-0.744, 0.219, 0.177),
        (-0.779, -0.411, 0.168),
        (-0.316, -0.698, 0.174),
        (0.231, -0.628, 0.267),
        (0.526, -0.276, 0.452),
        (0.362, 0.063, 0.647),
        (0.037, 0.163, 0.829),
        (-0.235, 0.139, 1.078),
        (-0.267, -0.011, 1.277),
        (-0.163, -0.205, 1.384),
        (-0.067, -0.434, 1.392),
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
crystals = {}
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
for i in range(14):
    p = line[13] + V((0.017 * sin(i), 0.019 * cos(i), 0.012 * sin(3 * i)))
    crystals[i] = p
    joint(f"Crust.{i}", p, p + Z * 0.078, "Root")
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
# ventral scutes, and small ochre seam stains break up the bone colour.
travel = 0.036
i = 0
while travel < distance[-1] - 0.006:
    t = param(travel)
    r = smooth(radii, t)
    step = max(0.037, 0.538 * r)
    count = max(8, round(tau * r / (step * 0.849)))
    for j in range(count):
        a = tau * (j + 0.5 * (i % 2)) / count
        keel = ease((cos(a) - 0.421) / 0.561)
        belly = cos(a) < -0.54 and t > 12
        patina = (i + j * 3) % 17 == 0 or (j + 2 * i) % 57 == 0
        mat = back if patina else front
        x, y = (
            (rng.uniform(221, 261), rng.uniform(331, 361))
            if patina
            else (rng.uniform(305, 329), rng.uniform(301, 317))
        )
        if belly:
            x, y = 316, 314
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
        if t > 1:
            # Two cut edges catch light on the underside of the free lip.
            for k in (-1, 1):

                def rim(u):
                    a = 0.468 + 0.503 * u
                    return plate(a, 0.5 + k * 0.491)

                tube(
                    lambda u: rim(u)[0],
                    lambda u: 0.00157 * (1 - 0.36 * u),
                    lambda u: rim(u)[1],
                    shadow if not patina else crust,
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
    V((-0.106, 0.006, 0.184, 0.107)),
    V((-0.177, 0.018, 0.174, 0.104)),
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
        tex(373 - 151 * (p.y - head.y) + 7 * p.x, 112 - 116 * (p.z - head.z)),
    )


grid(49, 41, cranium, front)


# A row of inset scales curves over the rostrum. The paired pits
# remain visible when looking straight down the centre of the lunge.
for j in range(-2, 3):
    p = head + V((j * 0.016, -0.417 + 0.003 * j * j, 0.019))
    oval(p, X * 0.011, Y * 0.009, Z * 0.016, front, skull, 13, 8, tex(391, 99))
for side in (-1, 1):
    p = head + V((side * 0.046, -0.412, 0.029))
    x = V((0.824 * side, 0.553, 0))
    n = V((side * 0.553, -0.824, 0))
    oval(p, x * 0.012, n * 0.009, Z * 0.007, soot, skull, 17, 9)
    tube(
        lambda t: p + n * 0.004 + x * 0.013 * cos(tau * t) + Z * 0.008 * sin(tau * t),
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
    tex(381, 113),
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
                tex(379 + 24 * t + 9 * v, 93 + 10 * u + 4 * sin(i * 3 + j)),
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
            chip if j % 2 else crust,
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
            tex(371 + 19 * v, 108),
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
    # Keep the mouth concentric with the off-axis head throughout the strike.
    p.x = head.x + (p.x - head.x) * (2 * v - 1)
    p.z -= 0.009 * sin(pi * v)
    return p, skull, (t, v)


grid(41, 16, palate, dark)


def chin(t, u):
    a = tau * u
    c = seam(0.182 + 0.727 * t, 1)
    p = V(
        (
            head.x + (c.x - head.x) * 0.901 * sin(a),
            c.y + 0.008,
            c.z - 0.048 + 0.031 * cos(a),
        )
    )
    p.z -= 0.013 * sin(pi * t)
    return p, jaw, tex(367 + 18 * t + 7 * sin(a), 131 + 5 * cos(a))


grid(34, 27, chin, front)
for edge in (0, 1):

    def cap(t, v):
        p = chin(edge, v)[0]
        c = (chin(edge, 0)[0] + chin(edge, 0.5)[0]) * 0.5
        return c.lerp(p, t) - Y * 0.007 * (1 - t), jaw, tex(389 + 9 * t, 109 + 6 * t)

    grid(6, 20, cap, front, edge == 1)
for i in range(12):
    for side in (-1, 1):
        p = chin(0.113 + 0.076 * i, side * 0.261)[0]
        oval(
            p, X * 0.009, Y * 0.021, Z * 0.014, front, jaw, 9, 6, tex(390 + i % 7, 115)
        )
oval(
    head + V((0, -0.349, -0.068)),
    X * 0.077,
    Y * 0.051,
    Z * 0.031,
    front,
    jaw,
    19,
    13,
    tex(374, 126),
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


def facet(points, mat, w):
    if mat not in materials:
        materials.append(mat)
    indices.append(materials.index(mat))
    faces.append(tuple(range(len(verts), len(verts) + len(points))))
    verts.extend(points)
    weights.extend([w] * len(points))
    uvs.extend([(0, 0)] * len(points))


def leatherloop(p, q, w, r=0.007, mat=leather):
    tube(lambda t: p.lerp(q, t), r, w, mat, 4, 7)


# Plaited harness carries five knapped stone points. Facets have opposed
# centres, chipped edges, a narrow haft and crossed waxed thread.
anchors = []
for j, (sx, y, z, h, wide, slope) in enumerate(
    [
        (0, -0.139, 0.162, 0.163, 0.054, 0.284),
        (0.111, -0.063, 0.128, 0.242, 0.089, 0.682),
        (-0.111, -0.046, 0.137, 0.209, 0.078, 0.543),
        (0.074, 0.061, 0.092, 0.182, 0.064, 1.062),
        (-0.132, 0.091, 0.089, 0.211, 0.071, 1.174),
    ]
):
    sign = 0 if sx == 0 else (1 if sx > 0 else -1)
    p = head + V((sx, y, z))
    anchors.append(p)
    d = V((sign * (0.217 + 0.14 * j), sin(slope), cos(slope))).normalized()
    x = V((0.883, -sign * 0.491, 0)).normalized()
    n = d.cross(x).normalized()
    x = n.cross(d)
    leatherloop(p - d * 0.059, p + d * h * 0.516, skull, 0.017)

    def point(t, u, b):
        return p + d * h * t + x * wide * u + n * wide * b

    # A pair of shoulders leads into the long central flake scar.
    outline = [
        (0.072, -0.26),
        (0.094, -0.633),
        (0.17, -0.533),
        (0.126, -0.974),
        (0.274, -0.791),
        (0.324, -0.842),
        (0.424, -0.538),
        (0.456, -0.612),
        (0.556, -0.457),
        (0.618, -0.514),
        (0.732, -0.266),
        (0.753, -0.313),
        (1, 0),
        (0.681, 0.411),
        (0.647, 0.349),
        (0.546, 0.587),
        (0.446, 0.502),
        (0.434, 0.718),
        (0.324, 0.644),
        (0.262, 0.896),
        (0.166, 0.796),
        (0.146, 0.961),
        (0.082, 0.568),
        (0.142, 0.359),
        (0.062, 0.271),
    ]
    # Hand-cut silhouettes. One point has lost its apex and the longest
    # carries a deep flake scar part way down the trailing edge.
    if j == 2:
        outline[11:14] = [(0.887, -0.164), (0.863, 0.073), (0.927, 0.094)]
    elif j == 1:
        outline[9:12] = [(0.57, -0.21), (0.68, -0.347), (0.831, -0.201)]
    elif j == 4:
        outline[14:17] = [(0.646, 0.126), (0.577, 0.392), (0.492, 0.422)]
    outline = [
        (t, u + (0.12, -0.17, 0.13, -0.263, 0.224)[j] * t**2) for t, u in outline
    ]
    rim = [point(t, u, rng.uniform(-0.041, 0.041)) for t, u in outline]
    for face_sign in (-1, 1):
        center = point(0.364, 0, 0.396 * face_sign)
        inner = [
            center.lerp(p0, rng.uniform(0.567, 0.846)) + n * (0.007 * face_sign)
            for p0 in rim
        ]
        for i, q in enumerate(rim):
            k = (i + 1) % len(rim)

            def add(points, m):
                facet(points if face_sign == 1 else points[::-1], m, skull)

            add((q, rim[k], inner[i]), rng.choice([chip, chip, crust, flake]))
            add((inner[i], rim[k], inner[k]), rng.choice([crust, shadow, chip]))
            add(
                (inner[i], inner[k], center),
                rng.choice([chip, chip, chip, shadow, crust]),
            )
    for i in range(4):
        tube(
            lambda t: p
            + d * (0.009 * i - 0.022)
            + 0.022 * (x * cos(t * tau) + n * sin(t * tau)),
            0.0055,
            skull,
            leather if i % 2 else fiber,
            19,
            6,
        )
    for a in (-1, 1):
        start = p + x * 0.042 * a - d * 0.054
        end = p - x * 0.021 * a + d * 0.021
        leatherloop(start, end, skull, 0.0067, fiber)
        leatherloop(start, p - d * 0.052, skull)
for s in (-1, 1):
    i = 1 if s > 0 else 2
    bridle = [
        head + V((s * 0.151, -0.149, 0.042)),
        anchors[0] - Z * 0.026,
        anchors[i] - Z * 0.019,
        anchors[i + 2] - Y * 0.029,
        head + V((s * 0.161, -0.088, 0.002)),
    ]
    for a, b in zip(bridle, bridle[1:]):
        leatherloop(a, b, skull, 0.011)
        tube(
            lambda t: a.lerp(b, t) + 0.011 * (X * cos(29 * t) + Z * sin(29 * t)),
            0.0025,
            skull,
            fiber,
            29,
            5,
        )
leatherloop(anchors[1] - Z * 0.021, anchors[2] - Z * 0.021, skull, 0.011)
# Hopper salt. The outer rim grows fastest, leaving progressively
# smaller square terraces descending to an iron-stained core.
brine = random.Random(32171)


def hopper(p, normal, radius, rise, w):
    h = normal.normalized()
    x = Q(h, brine.uniform(-1.47, 1.47)) @ h.orthogonal().normalized()
    y = h.cross(x)
    aspect = brine.uniform(0.693, 1.117)
    run = x * brine.uniform(-0.26, 0.32) + y * brine.uniform(-0.36, 0.23)
    corners = [x * a + y * aspect * b for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    old = None
    for size, level, tone in [
        (0.799, -0.39, chip),
        (1, 0.937, crust),
        (0.92, 1, flake),
        (0.728, 1, flake),
        (0.728, 0.831, chip),
        (0.426, 0.831, crust),
        (0.426, 0.738, shadow),
    ]:
        ring = [
            p + (run + h) * (rise * level) + corner * (size * radius)
            for corner in corners
        ]
        if old is None:
            facet(ring[::-1], chip, w)
        else:
            for k in range(4):
                a, b, c, d = old[k - 1], old[k], ring[k], ring[k - 1]
                facet((a, b, c), tone, w)
                facet((a, c, d), tone, w)
        old = ring
    facet(ring, chip, w)


# Mineral growth follows the moving keel, clustered where the bridle
# rubs the neck. End each seam in progressively finer salt grains.
for t, a, r in [
    (18.41, 0.761, 0.029),
    (18.24, -0.74, 0.022),
    (18.061, 0.176, 0.036),
    (17.849, 1.113, 0.018),
    (17.619, -0.948, 0.029),
    (17.487, -0.211, 0.024),
    (17.129, 0.746, 0.025),
    (16.711, 0.039, 0.021),
    (16.374, -0.476, 0.016),
    (15.477, 0.284, 0.01),
]:
    for i in range(8):
        q = t - i * r * 1.44 + brine.uniform(-0.032, 0.032)
        v = a + brine.uniform(-0.251, 0.241)
        size = r * (1 - 0.098 * i)
        normal = (skin(q, v) - path(q)).normalized()
        hopper(
            skin(q, v, 0.009),
            normal - tangent(q) * 0.42,
            size,
            size * brine.uniform(0.783, 1.978),
            weight(q),
        )

# Salt plates slide off the back as the compressed neck clears the pan.
# Cluster at the base in the rest mesh, scale and arc separately in motion.
for i, p in crystals.items():
    w = group(f"Crust.{i}")
    for j in range(5):
        q = p + V(
            (
                rng.uniform(-0.046, 0.046),
                rng.uniform(-0.052, 0.052),
                rng.uniform(-0.041, 0.049),
            )
        )
        r = rng.uniform(0.014, 0.062)
        ring = [
            q
            + V(
                (
                    r * cos(tau * k / 6),
                    r * 0.627 * sin(tau * k / 6),
                    rng.uniform(-0.004, 0.004),
                )
            )
            for k in range(6)
        ]
        for k in range(6):
            a = ring[k]
            b = ring[k - 1]
            facet((a, b, q - Z * 0.007), chip, w)
            facet((b, a, q + Z * 0.011), flake if k % 3 else crust, w)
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
    p.x = head.x + (p.x - head.x - 0.02) * (u * 2 - 1)
    p.z -= 0.043 * v
    p.y += 0.014 * sin(pi * u)
    return p, mix("Head", "Jaw", v), (u, v)


grid(21, 12, throat, dark)
for i, (p, row) in enumerate(zip(verts, weights)):
    amount = sum(w for n, w in row if n == "Jaw")
    if amount:
        verts[i] = hinge + Q(X, amount * 0.723) @ (p - hinge)
# Flatten the narrow support patches on the stationary coils. All basal
# motion stays in the horizontal plane, including the sliding walk cycle.
for p in verts:
    if p.z < 0.058:
        p.z = 0.00023 + 0.05777 * max(0, (p.z - 0.014) / 0.044) ** 1.291
mesh = bpy.data.meshes.new("Arrowhead scales")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Whitepan Viper · Salt Waste Frontier", mesh)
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
actor.modifiers.new("Saltern", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    sum(len(f) - 2 for f in faces),
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=88, Move=32, Attack=80, Hit=20, Victory=74, Yield=54)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    idle = name == "Idle"
    move = name == "Move"

    def snap(a, b, c, d):
        return beat("Attack", a / 80, b / 80, c / 80, d / 80)

    taste = beat("Idle", 0.122, 0.203, 0.294, 0.36) + beat(
        "Idle", 0.54, 0.629, 0.671, 0.781
    )
    glance = beat("Idle", 0.281, 0.427, 0.539, 0.786)
    bury = snap(0, 11, 14, 23)
    breakaway = snap(13, 24, 27, 38)
    burst = snap(26, 38, 39, 62)
    latch = snap(35, 39, 42, 48)
    haul = snap(38, 48, 53, 74)
    recoil = beat("Hit", 0, 0.221, 0.268, 0.58)
    stagger = beat("Hit", 0.184, 0.501, 0.61, 0.932)
    claim = beat("Victory", 0, 0.257, 0.729, 0.988)
    twist = beat("Victory", 0.14, 0.396, 0.577, 0.913)
    faint = beat("Yield", 0.027, 0.56)
    settle = beat("Yield", 0.311, 0.974)
    key("Root")
    body = []
    for i, q in enumerate(rest[: hip + 1]):
        w = ease((hip - i) / 8)
        t0 = i / stride
        a = p * 2 + t0 * 0.826
        shift = V(
            (
                0.047 * sin(a) * move + 0.022 * sin(p + t0) * idle,
                0.067 * cos(a) * move,
                0,
            )
        )
        curl = (
            0.069 * bury
            - 0.063 * burst
            + 0.091 * settle
            + 0.053 * twist
            + 0.035 * stagger
        )
        body.append(q + w * (shift + V((curl * q.x, -curl * q.y, 0))))

    # Three real arcs: the low hold under crust, a straightening neck
    # with a reverse bend behind the skull, and the defeated loop.
    def arc(*pts):
        return [line[12]] + [V(q) for q in pts]

    hidden = arc(
        (0.581, -0.489, 0.364),
        (0.692, -0.14, 0.436),
        (0.472, 0.176, 0.487),
        (0.116, 0.227, 0.488),
        (-0.239, 0.067, 0.466),
        (-0.196, -0.194, 0.461),
        (-0.048, -0.374, 0.516),
    )
    strike = arc(
        (0.483, -0.331, 0.512),
        (0.431, -0.166, 0.779),
        (0.199, -0.342, 0.932),
        (0.037, -0.692, 0.908),
        (-0.011, -1.051, 0.854),
        (-0.006, -1.461, 0.817),
        (0, -1.841, 0.769),
    )
    fall = arc(
        (0.584, -0.513, 0.392),
        (0.721, -0.211, 0.379),
        (0.585, 0.066, 0.361),
        (0.246, 0.252, 0.402),
        (-0.031, 0.194, 0.443),
        (-0.354, 0.038, 0.427),
        (-0.462, -0.216, 0.411),
    )
    chain = []
    for i, q in enumerate(rest[hip:]):
        u = i / (tip - hip)
        undulate = sin(2 * p + 1.68 * u) * move
        trail = sin(p + 1.761 * u) * idle
        pull = sin(2.97 * u + 0.64)
        shift = V(
            (
                0.079 * undulate
                + 0.084 * trail
                + 0.086 * glance
                + 0.124 * breakaway * pull
                - 0.227 * haul
                + 0.163 * recoil
                - 0.118 * stagger
                + 0.307 * twist
                - 0.183 * faint,
                0.056 * undulate
                - 0.043 * trail
                + 0.126 * breakaway
                + 0.169 * haul
                + 0.169 * recoil
                + 0.111 * stagger
                + 0.061 * claim
                - 0.11 * faint,
                0.023 * undulate
                + 0.035 * trail
                + 0.203 * breakaway
                - 0.107 * haul
                - 0.076 * recoil
                - 0.196 * stagger
                + 0.173 * claim
                + 0.051 * twist * sin(3 * p)
                - 0.31 * faint,
            )
        )
        a = q + shift * ease(u)
        for pts, amount in ((hidden, bury), (strike, burst), (fall, settle)):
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
                - 0.29 * bury
                + 0.211 * breakaway
                - 0.281 * haul
                + 0.266 * recoil
                - 0.197 * stagger
                + 0.412 * twist
                - 0.236 * settle,
            ) @ Q(
                X,
                -0.071 * idle * sin(p)
                + 0.071 * move * sin(p)
                + 0.063 * bury
                - 0.241 * breakaway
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
        0.494
        + 0.073 * idle * sin(p)
        + 0.081 * taste
        - 0.107 * move
        - 0.361 * bury
        + 0.397 * breakaway
        + 0.302 * burst
        - 0.617 * latch
        - 0.128 * haul
        + 0.209 * recoil
        - 0.284 * stagger
        + 0.296 * claim
        - 0.284 * faint
        - 0.176 * settle
    )
    key("Jaw", Q(X, gape - 0.723))
    for s in (-1, 1):
        key(
            f"Eye.{s}",
            Q(
                Z,
                0.157 * glance
                - 0.141 * move * sin(2 * p)
                + 0.153 * bury
                + 0.062 * burst
                - 0.247 * recoil
                + 0.172 * twist
                - 0.173 * settle,
            ),
        )
        key(f"Fang.{s}", Q(X, 0.738 - 1.167 * gape))
    extend = (
        0.093
        + 0.876 * taste
        + 0.217 * move
        + 0.447 * breakaway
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
    # Pale crust sits directly over the low hood, splits along the centre,
    # flies outward, then settles under the flank to keep the seam invisible.
    for i, home in crystals.items():
        a = tau * i / 14
        up = snap(4, 11, 32 + i % 4, 43 + i % 4)
        travel = snap(13 + i % 5, 33 + i % 5, 51, 60)
        angle = a + 0.15 * sin(i * 11)
        r = 0.091 + 0.142 * (i % 3) / 2 + (0.43 + 0.046 * (i % 4)) * travel
        height = (
            0.621
            + 0.071 * sin(i * 4.23)
            + (0.967 + 0.384 * cos(i * 2.1)) * travel * (1 - travel) * 4
            - 0.49 * travel
        )
        point = V((r * cos(angle) - 0.049, r * sin(angle) - 0.247, height))
        label = f"Crust.{i}"
        key(label, Q(Z, travel * 4.12) @ Q(X, travel * 6.14), up * (point - home))
        b = rig.pose.bones[label]
        b.scale = (0.012 + up * (1.279 - 0.692 * travel),) * 3
        b.keyframe_insert("scale", frame=f)


bake(rig, tuple(counts.values()), pose)
