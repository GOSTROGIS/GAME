"""Axle Crook. The Graven Road | an uneven gait and a turn about the low hip."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 37862
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(14688)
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


front = paint("Road wolf", folder / "march-concepts/axle_crook.webp")
rear = paint("Grizzled pelt", folder / "march-back-paintings/axle_crook-rear.webp")
mane = paint("Ochre ruff", folder / "march-concepts/axle_crook.webp")


def tex(x, y):
    return (x / 560, 1 - y / 560)


for m in (front, rear, mane):
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Specular IOR Level"].default_value = 0.193
    shader.inputs["Roughness"].default_value = 0.764
ink = material("Pupil", (0.006, 0.004, 0.004))
black = material("Black lip", (0.018, 0.011, 0.008))
ash = material("Ash", (0.093, 0.073, 0.064))
straw = material("Sable guard hair", (0.276, 0.177, 0.088))
umber = material("Iron stain", (0.181, 0.074, 0.021))
russet = material("Ruddy ochre", (0.389, 0.168, 0.036))
light = material("Pale guard hair", (0.41, 0.323, 0.246))
bone = material("Fangs", (0.658, 0.506, 0.343))
claw = material("Hooked horn", (0.236, 0.197, 0.162))
darkhorn = material("Claw edge", (0.083, 0.061, 0.049))
nose = material("Wet nose", (0.041, 0.027, 0.021))
skin = material("Old scar", (0.226, 0.096, 0.067))
mouth = material("Open mouth", (0.067, 0.011, 0.009))
tongue = material("Tongue", (0.274, 0.058, 0.045))
eye = material("Golden iris", (0.729, 0.481, 0.138))
reflection = material("Pinpoint reflection", (0.979, 0.937, 0.866))
for m in (ink, nose, tongue, eye):
    m.roughness = 0.164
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


root = V((0, 0.032, 1.14))
neck = V((0, -0.442, 1.154))
head = V((0, -0.911, 0.98))
hinge = head + V((0, -0.065, -0.069))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.128
joint("Neck", neck, head)
joint("Head", head, head - Y * 0.397 - Z * 0.173, "Neck")
joint("Jaw", hinge, hinge - Y * 0.282 - Z * 0.171, "Head")
switch = [
    V(q)
    for q in [
        (0, 0.771, 1.337),
        (0.007, 1.002, 1.093),
        (0.078, 1.169, 0.772),
        (0.108, 1.192, 0.391),
    ]
]
for i in range(3):
    joint(f"Brush.{i}", switch[i], switch[i + 1], "Root" if i == 0 else f"Brush.{i-1}")
sides = (-1, 1)
legs = {}
eyes = {}
for s in sides:
    x = X * s
    k = f".{s}"
    eyes[s] = head + x * 0.104 - Y * 0.189 + Z * 0.031
    joint("Eye" + k, eyes[s], eyes[s] - Y * 0.038, "Head")
    joint(
        "Ear" + k,
        head + x * 0.113 + Z * 0.105,
        head + x * 0.237 + Z * 0.341 + Y * 0.056,
        "Head",
    )
    joint("Ruff" + k, neck + x * 0.179, head + x * 0.191, "Neck")
    for end in sides:
        if end < 0:
            a = V((s * 0.185, -0.442, 1.096))
            b = V((s * 0.319, -0.266, 0.744))
            h = V((s * 0.284, -0.653, 0.314))
            w = V((s * 0.332, -0.763 - s * 0.093, 0.113))
        else:
            a = V((s * 0.192, 0.523, 1.297 - 0.091 * s))
            b = V((s * 0.267, 0.303, 0.846 - 0.041 * s))
            h = V((s * 0.311, 0.823, 0.541 - 0.032 * s))
            w = V((s * 0.34, 0.796 - 0.191 * s, 0.084))
        label = ("Fore" if end < 0 else "Hind") + k
        joint(label, a, b)
        joint(label + ".Lower", b, h, label)
        joint(label + ".Hock", h, w, label + ".Lower")
        joint(label + ".Foot", w, w - Y * 0.167, label + ".Hock")
        legs[label] = a, b, h, w, s, end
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
pelt = [ash, ash, black, nose, straw, ash]
ruff = [umber, umber, russet, straw, ash]


def lock(q, d, r, w, m, fall=0.019):
    out = d.orthogonal().normalized()
    tangent = out.cross(d).normalized()
    flick = rngf(-0.133, 0.133) * d.length

    def fur(t, u):
        a = tau * u
        k = q + d * t + out * flick * sin(7 * t) * t + Z * fall * sin(4 * t)
        return (
            k
            + (out * cos(a) + tangent * 0.496 * sin(a)) * r * ((1 - t) ** 1.33 + 0.011),
            w,
            tex(239 + 8 * sin(a), 176 + 23 * t),
        )

    grid(5, 4, fur, m, True)


def station(rows, t):
    return smooth([V(r) for r in rows], (len(rows) - 1) * t)


# A deep brisket hanging below the shoulder, rising to an offset sacrum.
rows = [
    (-0.701, 1.051, 0.014, 0.016),
    (-0.592, 1.044, 0.223, 0.274),
    (-0.424, 1.037, 0.247, 0.351),
    (-0.207, 1.076, 0.251, 0.368),
    (0.012, 1.123, 0.223, 0.314),
    (0.238, 1.197, 0.186, 0.269),
    (0.482, 1.285, 0.231, 0.245),
    (0.652, 1.306, 0.242, 0.219),
    (0.813, 1.292, 0.146, 0.154),
    (0.886, 1.274, 0.006, 0.007),
]


def back(t, a):
    y, z, r, h = station(rows, t)
    x = r * sin(a) * (1 + 0.037 * cos(t * 42) * sin(a) ** 2)
    return V((x, y, z + h * cos(a) - 0.33 * x * ease((t - 0.461) / 0.351)))


grid(
    51,
    43,
    lambda t, v: (
        back(t, tau * v),
        body,
        tex(259 - 106 * t + 13 * sin(tau * v), 153 - 53 * t - 31 * cos(tau * v)),
    ),
    front,
)
for j in range(506):
    t = rngf(0.06, 0.96)
    a = rngf(-pi, pi)
    q = back(t, a)
    d = V((0.058 * sin(a), rngf(0.064, 0.166), 0.063 * cos(a) + rngf(-0.098, 0.046)))
    lock(q, d, rngf(0.007, 0.029), body, rng.choice(pelt))
for i in range(3):
    w = group(f"Brush.{i}")

    def sweep(t):
        return smooth(switch, i + t)

    tube(
        sweep,
        lambda t: 0.093 - 0.026 * (i + t),
        w,
        rear,
        20,
        13,
        lambda t, v: tex(276 + 18 * cos(v * tau), 174 + 93 * (i + t)),
    )
    for j in range(124):
        t = rng.random()
        a = rngf(0, tau)
        k = V((cos(a), sin(a), 0.051))
        q = sweep(t) + k * 0.053
        d = k * rngf(0.031, 0.089) + Y * 0.032 - Z * rngf(0.103, 0.251)
        lock(q, d, rngf(0.013, 0.039), w, rng.choice(pelt + [straw, umber]))
# Long, windswept ruff. Two lateral masses flex under the moving cheeks.
collar = [
    (-0.279, 1.15, 0.117, 0.153),
    (-0.426, 1.163, 0.274, 0.26),
    (-0.574, 1.139, 0.278, 0.302),
    (-0.746, 1.098, 0.239, 0.286),
    (-0.873, 1.047, 0.187, 0.211),
    (-0.979, 0.991, 0.068, 0.097),
]


def throat(t, a):
    y, z, r, h = station(collar, t)
    return V((r * sin(a), y, z + h * cos(a)))


grid(
    29,
    36,
    lambda t, v: (
        throat(t, v * tau),
        mix("Neck", "Head", ease(t)),
        tex(277 + 86 * t + 12 * sin(tau * v), 196 - 36 * cos(tau * v)),
    ),
    mane,
    True,
)
for s in sides:
    for i in range(379):
        a = s * rngf(0.003, 3.132)
        t = rngf(0.121, 0.958)
        q = throat(t, a)
        outward = V((sin(a), 0.282, cos(a)))
        w = mix("Neck", f"Ruff.{s}", ease(t))
        d = (
            Y * rngf(0.093, 0.211)
            + outward * rngf(0.059, 0.134)
            - Z * (0.149 * sin(a) ** 2)
            + X * s * 0.016
        )
        lock(q, d, rngf(0.011, 0.035), w, rng.choice(ruff), rngf(0.011, 0.027))
        if i % 2 == 0:
            bristle(q, d * 1.315, 0.0061, w, rng.choice(ruff), Z * 0.016)
# Wolf face. Eyes meet over a narrowing nasal bridge and divided nose pad.
mask = [
    (-0.144, 0.031, 0.009, 0.021),
    (-0.071, 0.022, 0.142, 0.149),
    (0.027, 0.016, 0.198, 0.178),
    (0.114, -0.014, 0.174, 0.155),
    (0.186, -0.026, 0.138, 0.128),
    (0.251, -0.068, 0.093, 0.086),
    (0.331, -0.118, 0.081, 0.071),
    (0.417, -0.15, 0.066, 0.047),
    (0.441, -0.151, 0.008, 0.014),
]


def face(t, a):
    y, z, r, h = station(mask, t)
    hollow = (
        0.248
        * ease(1 - abs(y - 0.188) / 0.081)
        * ease(1 - abs(z + h * cos(a) - 0.031) / 0.063)
    )
    q = V((r * sin(a) * (1 - hollow), -y, z + h * cos(a)))
    q.z = max(q.z, -0.078 - 0.316 * y)
    return head + q


grid(
    45,
    45,
    lambda t, v: (
        face(t, tau * v),
        skull,
        tex(388 + 43 * t + 12 * sin(v * tau), 262 + 69 * t - 21 * cos(v * tau)),
    ),
    front,
    True,
)
for s in sides:
    x = X * s
    k = f".{s}"
    n = V((s * 0.659, -0.739, 0.139)).normalized()
    y = Z.cross(n).normalized()
    z = n.cross(y)
    o = eyes[s]
    oval(o, n * 0.031, y * 0.057, z * 0.041, black, skull, 20, 14)
    w = group("Eye" + k)
    oval(o + n * 0.019, n * 0.021, y * 0.031, z * 0.026, eye, w, 22, 14)
    oval(o + n * 0.035, n * 0.012, y * 0.013, z * 0.016, ink, w, 17, 12)
    bead(o + n * 0.047 + z * 0.008 - y * 0.006, 0.0039, reflection, w)
    for j in (-1, 1):

        def lid(t):
            return (
                o
                + n * (0.02 + 0.008 * sin(t * pi))
                + y * 0.046 * cos(t * pi)
                + z * (0.021 * j * sin(pi * t) + 0.015 * s * cos(pi * t))
            )

        tube(lid, 0.0079, skull, black, 23, 7)
        tube(lambda t: lid(t) + z * j * 0.011, 0.0086, skull, ash, 22, 6)
        if j > 0:
            for h in range(4):
                p = o + n * 0.011 - y * s * 0.018 + z * (0.028 + h * 0.006)
                line(
                    p,
                    p + y * s * 0.099 + z * 0.056,
                    lambda t: 0.019 * (1 - t) + 0.004,
                    skull,
                    rng.choice([ash, black]),
                    11,
                    6,
                    n * 0.006,
                )
    for j in range(143):
        t = rngf(0.115, 0.448)
        a = rngf(0.083, 2.267) * s
        q = face(t, a)
        lock(
            q,
            x * rngf(0.036, 0.112)
            + Y * rngf(0.043, 0.111)
            + Z * (0.093 * cos(a) - 0.037),
            rngf(0.007, 0.018),
            skull,
            rng.choice(pelt),
        )
    base = head + x * 0.118 + Z * 0.093
    ear = group("Ear" + k)

    def auricle(t, v, f):
        h = sin(pi * (0.127 + t * 0.873)) ** 0.69
        q = base + V(
            (
                s * (0.134 * t + 0.087 * v * h),
                0.071 * t + 0.051 * abs(v) * h + 0.047 * (1 - f) * h,
                0.269 * t,
            )
        )
        return q, ear, tex(372 + 8 * v, 265 - 46 * t)

    for j in (0, 1):
        grid(
            19,
            13,
            lambda t, v: auricle(t, 2 * v - 1, j),
            front if not j else black,
            (s < 0) == (j == 1),
        )
        tube(
            lambda t: auricle(t, 2 * j - 1, 1)[0],
            lambda t: 0.014 * (1 - t) + 0.003,
            ear,
            ash,
            19,
        )
    for j in range(57):
        t = rngf(0.044, 0.823)
        v = rngf(-0.907, 0.907)
        q = auricle(t, v, 1)[0]
        lock(
            q,
            -Y * 0.034 + Z * rngf(0.029, 0.079),
            0.009,
            ear,
            rng.choice([black, ash, straw, light]),
        )
    o = head + x * 0.031 - Y * 0.426 - Z * 0.147
    oval(o, X * 0.047, Y * 0.039, Z * 0.039, nose, skull, 22, 15)
    oval(o + n * 0.037, n * 0.009, y * 0.014, z * 0.01, ink, skull, 17, 10)
    for j in range(15):
        p = face(0.628 + rngf(0, 0.21), s * rngf(1.278, 1.943))
        bead(p, 0.0031, black, skull)
        bristle(
            p,
            x * rngf(0.069, 0.124) - Y * 0.034 - Z * rngf(0.012, 0.047),
            0.0016,
            skull,
            light,
        )
oval(head - Y * 0.424 - Z * 0.149, X * 0.048, Y * 0.041, Z * 0.041, nose, skull, 18, 13)
line(head - Y * 0.465 - Z * 0.142, head - Y * 0.458 - Z * 0.19, 0.004, skull, ink, 7, 5)


def muzzle(t):
    return head + V((0, -0.049 - 0.352 * t, -0.081 - 0.134 * t))


for side in sides:

    def lip(t):
        return muzzle(t) + X * side * (0.133 - 0.071 * t - 0.017 * t**6)

    tube(lip, 0.012, skull, black, 28, 8)
    for i in range(11):
        t = 0.219 + i * 0.067
        p = lip(t) - X * side * 0.013
        line(
            p,
            p + Y * 0.013 - Z * (0.083 if i == 8 else 0.031),
            lambda u: (0.016 if i == 8 else 0.009) * (1 - u) ** 0.858 + 0.0005,
            skull,
            bone,
            12,
            7,
            -Y * 0.009,
        )
    for j in range(9):
        p = lip(0.171 + j * 0.086) - X * side * 0.026 - Z * 0.041
        line(
            p,
            p + Z * (0.048 if j == 7 else 0.019) - Y * 0.008,
            lambda u: 0.009 * (1 - u) + 0.0003,
            jaw,
            bone,
            9,
            6,
        )
    grid(
        17,
        8,
        lambda t, v: (
            lip(t * 0.351) - Z * 0.047 * v - X * side * 0.018,
            mix("Head", "Jaw", v),
            (t, v),
        ),
        mouth,
    )
grid(
    26,
    12,
    lambda t, v: (
        muzzle(t) + X * (v - 0.5) * (0.246 - 0.113 * t) - Z * 0.005,
        skull,
        (t, v),
    ),
    mouth,
)
tube(
    lambda t: muzzle(t) - Z * 0.054,
    lambda t: 0.077 - 0.043 * t,
    jaw,
    front,
    29,
    17,
    lambda t, v: tex(402 + 19 * t, 334 + 11 * sin(v * tau)),
)
oval(muzzle(0.97) - Z * 0.054, X * 0.039, Y * 0.043, Z * 0.034, ash, jaw)
tube(lambda t: muzzle(t) - Z * 0.013, lambda t: 0.053 - 0.016 * t, jaw, tongue, 16, 11)
# Long, uneven hocks. The weight-bearing front digits wear hooked claws.
for label, (a, b, h, w, s, end) in legs.items():
    fore = end < 0
    for i, (p, q) in enumerate(((a, b), (b, h), (h, w))):
        wt = group(label + ["", ".Lower", ".Hock"][i])
        u, v = ((0.151 if fore else 0.179, 0.096), (0.089, 0.051), (0.057, 0.053))[i]
        d = (q - p).normalized()
        x = d.cross(Y).normalized()
        z = x.cross(d)

        def shank(t, f):
            radius = u * (1 - t) + v * t + (0.031 if i == 0 else 0.013) * sin(pi * t)
            angle = tau * f
            point = p.lerp(q, t) + radius * (
                x * 0.849 * cos(angle) + z * (1 + 0.113 * sin(3 * angle)) * sin(angle)
            )
            return (
                point,
                wt,
                tex(
                    (316 if fore else 157) + 13 * sin(angle),
                    (281 if fore else 155) + 61 * (t + i),
                ),
            )

        grid(22, 21, shank, front, True)
        for node, r in ((p, u), (q, v)):
            oval(
                node,
                X * r * 0.931,
                Y * r,
                Z * r * 1.04,
                front,
                wt,
                17,
                11,
                tex(297, 366) if fore else tex(152, 232),
            )
        for j in range([92, 54, 39][i]):
            t = rngf(0.018, 0.962)
            pt = shank(t, rng.random())[0]
            n = (pt - p.lerp(q, t)).normalized()
            length = rngf(0.049, 0.112) * (1 - 0.219 * i)
            lock(
                pt,
                n * 0.037 + d * length + Y * 0.026,
                0.013,
                wt,
                rng.choice(pelt + [light]),
            )
        if not fore and i == 0:

            def scar(t):
                return (
                    shank(0.061 + 0.752 * t, 0.467 + 0.021 * sin(14 * t))[0]
                    + X * s * 0.016
                )

            tube(scar, 0.007, wt, skin, 28, 7)
            for j in range(9):
                t = 0.031 + j * 0.103
                line(
                    scar(t) - Y * 0.013,
                    scar(t + 0.026) + Y * 0.014,
                    0.0032,
                    wt,
                    nose,
                    4,
                )
    wt = group(label + ".Foot")
    oval(
        w - Z * 0.042 - Y * 0.057,
        X * (0.121 if fore else 0.098),
        Y * 0.141,
        Z * 0.073,
        rear,
        wt,
        21,
        15,
        tex(182, 462),
    )
    for j in range(4):
        a = j - 1.5
        p = (
            w
            + X * a * (0.059 if fore else 0.041)
            - Y * (0.121 - 0.013 * abs(a))
            - Z * 0.049
        )
        d = (X * a * 0.193 - Y).normalized()
        q = p + d * (0.11 if fore else 0.058)
        line(p, q, lambda t: 0.041 + 0.006 * sin(t * 11), wt, front, 12, 9, Z * 0.019)
        oval(q, X * 0.042, Y * 0.048, Z * 0.059, front, wt, 15, 11, tex(383, 438))
        r = 0.158 if fore else 0.067

        def hook(t):
            return (
                q
                + r * d * sin(t * 1.817)
                + Z * ((0.134 if fore else 0.094) * t * (1 - t) - 0.056 * t * t)
            )

        tube(
            hook,
            lambda t: (0.031 if fore else 0.019) * (1 - t) ** 0.741 + 0.0009,
            wt,
            claw,
            18,
            9,
        )
        for side in sides:
            tube(
                lambda t: hook(t) + X * side * 0.021 * (1 - t),
                lambda t: 0.0067 * (1 - t) + 0.00049,
                wt,
                darkhorn,
                14,
                6,
            )
        for i in range(12):
            lock(
                p + X * rngf(-0.021, 0.021) + Z * 0.033,
                d * rngf(0.061, 0.141),
                0.011,
                wt,
                rng.choice(pelt),
            )
    if fore:
        p = w + X * s * 0.084 + Y * 0.027
        line(
            p,
            p + Y * 0.081 - Z * 0.086,
            lambda t: 0.021 * (1 - t) + 0.001,
            wt,
            claw,
            11,
            7,
            -Z * 0.021,
        )
for p in verts:
    if p.z < 0.006:
        p.z = max(0.0004, p.z)
mesh = bpy.data.meshes.new("Hook and hackle")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Axle Crook · The Graven Road", mesh)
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
actor.modifiers.new("Lower hip", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=96, Move=30, Attack=80, Hit=20, Victory=76, Yield=56)


def pose(name, t, p, key, beat):
    def atk(a, b, c, d):
        return beat("Attack", a / 80, b / 80, c / 80, d / 80)

    idle = name == "Idle"
    run = name == "Move"
    pant = idle * sin(2 * p)
    breathe = idle * sin(p)
    nose = beat("Idle", 0.091, 0.347, 0.419, 0.657)
    sniff = beat("Idle", 0.537, 0.713, 0.768, 0.914)
    pace = run * cos(p)
    bob = run * sin(2 * p)
    load = atk(1, 17, 22, 33)
    turn = atk(7, 22, 25, 36)
    forward = atk(21, 36, 36, 62)
    arc = atk(28, 36, 36, 47)
    check = atk(36, 45, 48, 66)
    recoil = beat("Hit", 0, 0.176, 0.287, 0.719)
    stun = beat("Hit", 0.151, 0.492, 0.621, 0.972)
    rise = beat("Victory", 0.041, 0.316, 0.816, 0.984)
    bay = beat("Victory", 0.229, 0.444, 0.591, 0.866)
    tremble = bay * sin(8 * p)
    drop = beat("Yield", 0.046, 0.427)
    rest = beat("Yield", 0.353, 0.858)
    shift = V(
        (
            0.024 * breathe
            + 0.054 * pace
            + 0.153 * load
            - 0.151 * arc
            - 0.126 * check
            + 0.157 * recoil
            - 0.111 * stun
            + 0.173 * rest,
            0.036 * nose
            + 0.152 * load
            - 0.613 * forward
            - 0.063 * arc
            + 0.081 * recoil
            + 0.081 * rise
            + 0.13 * drop
            - 0.087 * rest,
            0.014 * pant
            + 0.043 * bob
            - 0.093 * run
            - 0.184 * load
            - 0.237 * forward
            - 0.077 * check
            + 0.051 * recoil
            - 0.202 * stun
            + 0.054 * rise
            - 0.373 * drop
            - 0.122 * rest,
        )
    )
    spin = (
        Q(
            Z,
            0.093 * pace
            - 0.361 * turn
            + 0.093 * forward
            + 0.248 * check
            - 0.183 * recoil
            + 0.288 * rest,
        )
        @ Q(
            Y,
            0.074 * pace
            + 0.181 * load
            - 0.112 * arc
            - 0.128 * check
            + 0.241 * recoil
            + 0.186 * drop
            + 0.349 * rest,
        )
        @ Q(
            X,
            0.037 * breathe
            + 0.056 * bob
            - 0.147 * load
            + 0.121 * arc
            + 0.085 * check
            - 0.144 * recoil
            + 0.135 * stun
            - 0.191 * rise
            + 0.153 * drop
            - 0.122 * rest,
        )
    )
    key("Root", spin, shift)
    key(
        "Neck",
        Q(
            X,
            0.063 * breathe
            + 0.223 * nose
            - 0.141 * sniff
            + 0.011 * pace
            + 0.067 * bob
            + 0.187 * load
            - 0.249 * arc
            + 0.143 * check
            - 0.094 * recoil
            + 0.187 * stun
            - 0.664 * rise
            - 0.147 * bay
            - 0.233 * drop
            + 0.137 * rest,
        )
        @ Q(
            Z,
            0.342 * nose
            - 0.295 * sniff
            + 0.126 * pace
            + 0.403 * turn
            - 0.167 * forward
            - 0.356 * check
            + 0.273 * recoil
            + 0.316 * bay
            + 0.569 * rest,
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.033 * pant
            + 0.112 * nose
            - 0.067 * sniff
            + 0.093 * bob
            + 0.114 * turn
            - 0.239 * forward
            + 0.071 * arc
            + 0.203 * check
            - 0.242 * recoil
            + 0.102 * stun
            - 0.563 * bay
            + 0.041 * tremble
            + 0.216 * drop
            - 0.163 * rest,
        )
        @ Q(
            Z,
            0.138 * nose
            - 0.126 * sniff
            - 0.123 * pace
            + 0.242 * turn
            - 0.109 * arc
            - 0.179 * recoil
            + 0.167 * stun
            - 0.336 * bay
            + 0.173 * rest,
        )
        @ Q(
            Y,
            0.153 * sniff + 0.257 * load - 0.277 * arc + 0.277 * recoil + 0.615 * rest,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.146
            + 0.051 * pant
            - 0.107 * nose
            + 0.066 * run
            + 0.286 * load
            + 0.494 * forward
            - 0.499 * arc
            + 0.229 * recoil
            + 0.51 * bay
            + 0.091 * tremble
            - 0.091 * rest,
        ),
    )
    for s in sides:
        k = f".{s}"
        twitch = beat(
            "Idle",
            0.456 + s * 0.057,
            0.516 + s * 0.057,
            0.551 + s * 0.057,
            0.615 + s * 0.057,
        )
        key(
            "Eye" + k,
            Q(
                Z,
                0.174 * nose
                - 0.137 * sniff
                - 0.111 * pace
                + 0.413 * turn
                - 0.288 * check
                - 0.164 * recoil
                + 0.143 * bay
                - 0.307 * rest,
            ),
        )
        key(
            "Ear" + k,
            Q(
                X,
                -0.446 * twitch
                - 0.211 * run
                - 0.686 * load
                - 0.439 * arc
                - 0.308 * check
                - 0.414 * recoil
                + 0.173 * rise
                - 0.596 * rest,
            )
            @ Q(
                Y,
                s
                * (
                    0.181 * twitch
                    + 0.091 * bob
                    + 0.441 * turn
                    + 0.313 * stun
                    + 0.176 * bay
                    + 0.368 * drop
                ),
            ),
        )
        key(
            "Ruff" + k,
            Q(
                X,
                0.084 * pant
                + 0.147 * bob
                + 0.168 * load
                + 0.314 * arc
                - 0.123 * check
                - 0.274 * recoil
                + 0.214 * bay
                + 0.107 * rest,
            ),
        )
    parent = spin
    for i in range(3):
        delay = i * 0.587
        sway = idle * sin(p - delay) + run * sin(p * 2 - delay)
        absolute = Q(
            Y,
            0.219 * sway
            - 0.387 * turn
            + 0.25 * arc
            + 0.247 * recoil
            + 0.346 * bay * sin(2 * p - delay)
            - 1.218 * drop
            - 0.364 * rest,
        ) @ Q(
            X,
            0.079 * sway
            + 0.279 * load
            + 0.749 * forward
            + 0.118 * check
            + 0.243 * recoil
            + 0.225 * run
            + 0.312 * stun
            + 0.631 * rise
            + 1.116 * drop,
        )
        key(f"Brush.{i}", parent.inverted() @ absolute)
        parent = absolute
    for label, (a, b, h, w, s, end) in legs.items():
        phase = p + pi * (s * end < 0)
        step = max(0, sin(phase)) ** 2 * run
        turnfoot = 0
        if s > 0 and end < 0:
            lift = atk(10, 25, 31, 44) + atk(44, 49, 50, 59)
            z = 0.479 * lift + 0.204 * arc
            x = 0.326 * turn - 0.367 * arc - 0.311 * check
            y = 0.179 * load - 0.946 * forward - 0.134 * arc + 0.061 * check
            turnfoot = 0.697 * turn - 0.221 * arc - 0.913 * check
        elif s < 0 and end < 0:
            z = 0.217 * (atk(19, 24, 24, 29) + atk(52, 58, 58, 66))
            x = -0.083 * atk(19, 29, 52, 66)
            y = -0.537 * atk(19, 29, 52, 66)
        elif s < 0:
            z = 0.193 * (atk(11, 15, 15, 19) + atk(43, 47, 47, 52))
            x = -0.041 * atk(11, 19, 43, 52)
            y = -0.379 * atk(11, 19, 43, 52)
        else:
            # The low hind paw stays fixed through the entire turn.
            z = x = y = 0
        target = w + V(
            (
                x + s * (0.046 * step + 0.086 * drop),
                y + (0.273 - 0.042 * s) * run * cos(phase) - 0.151 * drop * end,
                z + 0.143 * step,
            )
        )
        # Set the planted metatarsus first. Bound it to a cone the two
        # proximal segments can reach. The high hook paw alone rolls forward.
        hip = root + shift + spin @ (a - root)
        u, v = b - a, h - b
        distal = h - w
        aim = (
            Q(X, -0.929 * arc if s > 0 and end < 0 else 0.173 * run * cos(phase))
            @ distal
        )
        delta = hip - target
        axis = delta.normalized()
        slide = -axis * max(
            0, delta.length - u.length - v.length - distal.length + 0.007
        )
        hip += slide
        delta += slide
        reach = u.length + v.length - 0.005
        limit = (delta.length_squared + aim.length_squared - reach**2) / (
            2 * delta.length
        )
        far = (
            delta.length_squared
            + aim.length_squared
            - (abs(u.length - v.length) + 0.033) ** 2
        ) / (2 * delta.length)
        depth = max(limit, min(far, axis.dot(aim)))
        depth = max(-aim.length + 0.00001, min(aim.length - 0.00001, depth))
        desired = (
            axis * depth
            + (aim - axis * axis.dot(aim)).normalized()
            * max(0, aim.length_squared - depth**2) ** 0.5
        )
        hock = target + desired
        axis = hock - hip
        unit = axis.normalized()
        bias = -Y * end + X * s * 0.43 + Z * (0.22 + 0.47 * rest)
        pole = (bias - unit * unit.dot(bias)).normalized()
        along = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        e = unit * along + pole * max(0, u.length_squared - along**2) ** 0.5
        upper = u.rotation_difference(e)
        lower = v.rotation_difference(axis - e)
        heel = (w - h).rotation_difference(-desired)
        key(label, spin.inverted() @ upper, spin.inverted() @ slide)
        key(label + ".Lower", upper.inverted() @ lower)
        key(label + ".Hock", lower.inverted() @ heel)
        key(
            label + ".Foot",
            heel.inverted() @ Q(Z, turnfoot) @ Q(X, 0.23 * step + 0.366 * z),
        )


bake(rig, tuple(counts.values()), pose)
