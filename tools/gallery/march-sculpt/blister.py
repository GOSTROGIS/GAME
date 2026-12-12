"""Oasis Blister. Salt Waste | unequal reservoirs, sand feet and a measured spring."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 51152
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


front = paint("Sand", folder / "march-concepts/oasis_blister.webp")
rear = paint("Warty mantle", folder / "march-back-paintings/oasis_blister-rear.webp")
for m in (front, rear):
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Specular IOR Level"].default_value = 0.31
    shader.inputs["Roughness"].default_value = 0.531


def tex(x, y):
    return (x / 560, 1 - y / 560)


sand = material("Salt", (0.517, 0.352, 0.223))
dust = material("Sienna", (0.234, 0.124, 0.067))
hide = material("Umber", (0.091, 0.047, 0.028))
lip = material("Lip", (0.384, 0.223, 0.139))
ink = material("Mouth", (0.012, 0.006, 0.004))
pupil = material("Pupil", (0.006, 0.003, 0.002))
iris = material("Iris", (0.446, 0.182, 0.039))
gold = material("Iris spark", (0.894, 0.504, 0.126))
glint = material("Eye reflection", (1, 0.957, 0.913))
hoof = material("Black sand", (0.025, 0.016, 0.014))
teal = material("Cistern reflection water", (0.051, 0.228, 0.332))
blue = material("Cistern reflection deep", (0.008, 0.079, 0.258))
fizz = material("Cistern reflection", (0.64, 0.888, 1))
for m in (glint, pupil, iris, teal, blue, fizz):
    m.roughness = 0.183


def glass(name, col, opacity):
    m = material(name, col)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*col, 1)
    bs.inputs["Roughness"].default_value = 0.136
    bs.inputs["Alpha"].default_value = opacity
    return m


bubble = glass("Cistern reflection lens", (0.259, 0.397, 0.465), 0.212)
haze = glass("Throat lens", (0.485, 0.564, 0.561), 0.38)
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


root = V((0, 0.061, 0.669))
head = V((0, -0.433, 1.023))
chin = V((0, -0.606, 0.65))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.169
joint("Head", head, head - Y * 0.241)
joint("Throat", chin, chin - Z * 0.254)
legs = {}
sides = (-1, 1)
for s in sides:
    x = X * s
    k = f".{s}"
    pivot = V((0.689 * s, -0.058, 0.984))
    joint("Cistern" + k, pivot, pivot + Z * 0.242)
    eye = V((0.271 * s, -0.842, 1.281))
    joint("Lid" + k, eye, eye + Z * 0.081, "Head")
    joint("Iris" + k, eye, eye - Y * 0.076, "Head")
    for fore in (True, False):
        label = ("Fore" if fore else "Hind") + k
        a, e, w = [
            V((u * s, v, z))
            for u, v, z in (
                [(0.588, -0.481, 0.682), (0.899, -0.424, 0.421), (0.797, -0.903, 0.124)]
                if fore
                else [
                    (0.494, 0.525, 0.539),
                    (1.044, 0.242, 0.391),
                    (0.973, 0.816, 0.124),
                ]
            )
        ]
        joint(label, a, e)
        joint(label + ".Lower", e, w, label)
        joint(label + ".Foot", w, w - Y * 0.21, label + ".Lower")
        legs[label] = a, e, w, s, fore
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


def belly(u, v):
    a = tau * v
    b = pi * u
    p = root + V(
        (0.882 * cos(a) * sin(b), 0.074 + 0.946 * sin(a) * sin(b), -0.609 * cos(b))
    )
    p.z += 0.034 * sin(b) ** 2 * cos(a * 4) + 0.032 * sin(b) * sin(a)
    return p, body, tex(275 + 143 * cos(a) * sin(b), 357 - 76 * (u - 0.5) - 32 * sin(a))


grid(41, 66, belly, rear)


def wart(p, n, r, w):
    a = n.orthogonal().normalized()
    b = n.cross(a)
    oval(
        p,
        a * r,
        b * r,
        n * r * 0.633,
        rng.choice((hide, dust, rear)),
        w,
        9,
        5,
        tex(318, 311),
    )
    if r > 0.026:
        bead(p + n * r * 0.498 + a * r * 0.163, r * 0.192, sand, w, 6)


for i in range(243):
    u, v = rngf(0.286, 0.91), rngf(-0.096, 0.581)
    p = belly(u, v)[0]
    n = (p - root).normalized()
    wart(p, n, rngf(0.008, 0.047), body)
for s in sides:
    for j in range(3):

        def ridge(t):
            return belly(
                0.31 + 0.61 * t,
                0.25 + s * (0.016 + 0.082 * j) * (0.47 + sin(pi * t) * 0.71),
            )[0]

        tube(
            ridge,
            lambda t: 0.015 + 0.023 * sin(pi * t),
            body,
            rear,
            29,
            9,
            lambda t, v: tex(224 + 34 * v, 376 - 92 * t),
        )


# Inflating gullet with irregular surface vessels and slow beads.
def sac(p, axes, w, r, main=False, deep=False):
    def pos(a, b):
        return (
            p
            + axes[0] * (cos(a) * sin(b))
            + axes[1] * (sin(a) * sin(b))
            - axes[2] * cos(b)
        )

    def membrane(u, v):
        b = u * pi
        a = v * tau
        return pos(a, b), w, tex(201 + 78 * cos(a) * sin(b), 263 + 98 * cos(b))

    if main:
        grid(26, 41, membrane, front)
    else:
        # Interior meniscus below the lens. The last course closes flat on top.
        def water(u, v):
            a = tau * v
            b = min(0.94, u) * (0.634 if deep else 0.571) * pi / 0.94
            q = pos(a, b)
            if u > 0.94:
                q.x, q.y = p.x, p.y
            return (
                p.lerp(q, 0.977),
                w,
                tex(440 + 42 * cos(a) * sin(b), 200 + 53 * cos(b)),
            )

        grid(17, 32, water, blue if deep else teal)
    oval(p, *(v * 1.018 for v in axes), haze if main else bubble, w, 32, 20)
    for i in range(6 if r > 0.231 else 4):
        a = tau * i / (6 if r > 0.231 else 4) + rngf(-0.213, 0.213)
        f = rngf(0.071, 0.263)

        def vein(t):
            return p.lerp(
                pos(
                    a + 0.11 * sin(11 * t + f * 24) + 0.034 * sin(37 * t),
                    pi * (f + 0.66 * t),
                ),
                1.025,
            )

        tube(
            vein,
            lambda t: r * 0.017 * sin(pi * t) ** 0.42 + 0.0003,
            w,
            sand if i % 2 else dust,
            19,
            5,
        )
        for j in range(2):
            b = 0.27 + 0.34 * j + f
            end = p.lerp(pos(a + 0.48, pi * (f + 0.66 * b + 0.046)), 1.025)
            line(
                vein(b),
                end,
                lambda t: r * 0.012 * (1 - t) + 0.0002,
                w,
                sand,
                5,
                4,
                (end - p) * 0.047,
            )
    if not main:
        for j in range(2):
            tube(
                lambda t: p.lerp(
                    pos(
                        -1.29 + 0.417 * t - 0.176 * j,
                        2.371 + 0.081 * sin(pi * t) - j * 0.119,
                    ),
                    1.036,
                ),
                lambda t: r * (0.022 - 0.009 * j) * sin(pi * t) ** 0.56 + 0.0001,
                w,
                fizz,
                10,
                5,
            )
        for i in range(8):
            q = pos(rngf(-pi, pi), rngf(0.539, 1.481))
            bead(p.lerp(q, 0.981), rngf(0.009, 0.033) * r, fizz, w, 6)


sac(chin, (X * 0.562, Y * 0.484, Z * 0.528), group("Throat"), 0.512, True)
for s in sides:
    k = f".{s}"
    pivot = V((0.689 * s, -0.058, 0.984))
    sac(
        pivot, (X * 0.382, Y * 0.401, Z * 0.375), group("Cistern" + k), 0.38, deep=s > 0
    )
    for u, v, z, r in [
        (0.786, -0.264, 0.799, 0.196),
        (0.846, 0.382, 0.824, 0.244),
        (0.601, 0.492, 0.99, 0.141),
        (0.468, 0.147, 1.212, 0.144),
        (0.224, 0.711, 1.171, 0.103),
    ]:
        sac(V((u * s, v, z)), (X * r, Y * r, Z * r), body, r)
sac(V((0, 0.254, 1.282)), (X * 0.299, Y * 0.317, Z * 0.289), body, 0.289)
# A wide spade skull with a snub upturned muzzle.
profile = [
    (-1.108, 0.01, 1.142, 0.012),
    (-1.064, 0.188, 1.144, 0.082),
    (-0.901, 0.389, 1.108, 0.193),
    (-0.716, 0.523, 1.098, 0.271),
    (-0.482, 0.583, 1.035, 0.293),
    (-0.218, 0.474, 1.014, 0.258),
    (0.071, 0.241, 1.067, 0.156),
    (0.162, 0.01, 1.087, 0.016),
]


def crown(u, v):
    y, r, z, h = [smooth(l, u * 7) for l in zip(*profile)]
    a = tau * v
    p = V((r * cos(a), y, z + h * sin(a)))
    return (
        p,
        mix("Head", "Root", ease((u - 0.51) * 2.51)),
        tex(282 + 66 * cos(a) * sin(pi * u), 397 - 84 * u - 38 * sin(a)),
    )


grid(35, 56, crown, rear, True)


def mouth(t):
    x = 2 * t - 1
    return V((x * 0.473, -1.106 + 0.413 * x * x, 1.131 - 0.155 * x * x))


tube(mouth, 0.018, face, ink, 46, 9)
for d in (-1, 1):
    tube(
        lambda t: mouth(t) + Z * d * 0.031 + Y * 0.012,
        lambda t: 0.026 + 0.011 * sin(pi * t * 3) ** 2,
        face,
        lip,
        51,
        9,
    )
    for j in range(27):
        p = mouth((j + 1) / 28) + Z * d * 0.026
        line(
            p - Y * 0.019,
            p - Y * 0.009 + Z * d * rngf(0.013, 0.045),
            0.0021,
            face,
            dust,
        )
for s in sides:
    x = s * X
    k = f".{s}"
    n = (x * 0.61 - Y * 0.786 + Z * 0.132).normalized()
    a = Z.cross(n).normalized()
    b = n.cross(a)
    eye = V((0.271 * s, -0.842, 1.281))
    oval(
        eye + n * (-0.051),
        a * 0.166,
        b * 0.145,
        n * 0.129,
        front,
        face,
        22,
        16,
        tex(370, 322),
    )
    bead(eye, 0.107, ink, face, 21)
    iw = group("Iris" + k)
    oval(eye + n * 0.067, a * 0.091, b * 0.087, n * 0.046, iris, iw, 27, 16)
    for i in range(38):
        h = i * tau / 38
        d = a * cos(h) + b * sin(h)
        line(
            eye + n * 0.111 + d * rngf(0.027, 0.043),
            eye + n * 0.091 + d * 0.076,
            0.0027,
            iw,
            rng.choice([dust, hide, gold]),
            4,
            5,
            n * 0.005,
        )
    oval(eye + n * 0.112, a * 0.076, b * 0.026, n * 0.012, pupil, iw, 26, 12)
    for j in range(2):
        bead(
            eye + n * 0.119 + a * (0.027 + j * 0.016) + b * (0.019 - j * 0.013),
            0.009 / (1 + j),
            glint,
            iw,
        )
    for sign in (-1, 1):
        tube(
            lambda t: eye
            + n * 0.047
            + a * 0.106 * cos(pi * t)
            + b * sign * 0.105 * sin(pi * t),
            lambda t: 0.017 + 0.012 * sin(pi * t),
            face,
            front,
            25,
            9,
            lambda t, v: tex(209 + 19 * t, 164 + 7 * v),
        )

    def cap(u, v):
        d = pi * v
        p = eye + 0.129 * (
            a * cos(d)
            + sin(d) * (b * cos(1.46 * u - 0.607) + n * sin(1.46 * u - 0.607))
        )
        return p, group("Lid" + k), tex(261 + 38 * v, 123 - 18 * u)

    grid(13, 24, cap, front)
    tube(lambda t: cap(1, t)[0], 0.011, group("Lid" + k), dust, 22, 7)
    nose = V((s * 0.123, -1.043, 1.218))
    normal = (x * 0.36 - Y * 0.61 + Z * 0.68).normalized()
    hoop(nose, normal, 0.022, 0.009, face, lip)
    oval(nose, X * 0.021, (Y + Z) * 0.015, normal * 0.006, ink, face)
    cheek = V((s * 0.475, -0.675, 1.125))
    oval(cheek, X * 0.091, Y * 0.127, Z * 0.148, front, face, 21, 12, tex(370, 326))
    hoop(cheek + x * 0.086, x, 0.069, 0.011, face, hide)
    oval(cheek + x * 0.082, Y * 0.061, Z * 0.065, x * 0.011, hide, face)
    for i in range(58):
        u = rngf(0.236, 0.547)
        v = rngf(0.015, 0.248)
        p = crown(u, v if s > 0 else 0.5 - v)[0]
        wart(
            p,
            V((s * cos(v * tau), -0.191, sin(v * tau))).normalized(),
            rngf(0.007, 0.029),
            face,
        )
for i in range(6):
    q = mouth(rngf(0.344, 0.642)) - Z * 0.051
    d = -Z * rngf(0.04, 0.166)
    line(q, q + d, lambda t: 0.003 + 0.009 * (1 - t) ** 4, face, bubble, 9, 6)
    oval(q + d, X * 0.009, Y * 0.009, Z * 0.019, bubble, face)
    bead(q + d - Y * 0.009, 0.003, fizz, face)
for label, (a, e, w, s, fore) in legs.items():
    x = X * s
    lower = label + ".Lower"
    foot = label + ".Foot"
    for j, (p, q, g) in enumerate([(a, e, label), (e, w, lower)]):
        profile = (
            (
                [0.174, 0.221, 0.188, 0.156, 0.127]
                if not j
                else [0.147, 0.171, 0.166, 0.109, 0.081]
            )
            if fore
            else (
                [0.217, 0.279, 0.26, 0.218, 0.173]
                if not j
                else [0.189, 0.201, 0.174, 0.114, 0.086]
            )
        )

        def radius(t):
            return smooth(profile, t * 4) * (1 + 0.047 * sin(t * 39))

        def shaft(t):
            return p.lerp(q, t) + x * (0.04 * sin(pi * t))

        def bone(t):
            return mix(g, foot if j else lower, 0.4 * ease((t - 0.693) * 3.25))

        mat = front if fore else rear
        tube(
            shaft,
            radius,
            bone,
            mat,
            26,
            21,
            lambda t, v: (
                tex(379 - 11 * t + 18 * sin(tau * v), 289 + 74 * t)
                if fore
                else tex(374 + 33 * sin(tau * v), 324 + 85 * t)
            ),
        )
        oval(
            p,
            X * profile[1],
            Y * profile[1],
            Z * profile[1],
            mat,
            group(g),
            17,
            11,
            tex(374, 318),
        )
        for i in range(33):
            t = rngf(0.046, 0.946)
            d = (q - p).normalized()
            n = Q(d, rngf(0, tau)) @ d.orthogonal().normalized()
            wart(shaft(t) + n * radius(t), n, rngf(0.007, 0.024), bone(t))
    fw = group(foot)
    d = (x * (0.27 if fore else 0.916) - Y).normalized()
    b = Z.cross(d)
    palm = w - Z * 0.042 + d * 0.036
    oval(palm, b * 0.154, d * 0.14, Z * 0.0816, hoof, fw, 22, 14)
    oval(w, b * 0.091, d * 0.113, Z * 0.086, hoof, fw)
    for j in range(4 if fore else 5):
        offset = j / (3 if fore else 4) - 0.5
        toe = Q(Z, offset * 1.895) @ d
        origin = palm + b * 0.218 * offset
        end = origin + toe * (0.27 - 0.132 * abs(offset)) - Z * 0.078

        def digit(t):
            return origin.lerp(end, t) + Z * (
                0.028 * sin(pi * t) - 0.011 * sin(tau * t)
            )

        tube(
            digit,
            lambda t: (0.044 + 0.007 * sin(4 * pi * t)) * (1 - t**5) + 0.0005,
            fw,
            hoof,
            16,
            10,
        )
        for i in range(11):
            p = (
                digit(rngf(0.02, 0.72))
                + Z * rngf(0.039, 0.046)
                + b * rngf(-0.012, 0.012)
            )
            bead(p, rngf(0.003, 0.008), rng.choice((sand, hide, dust)), fw, 5)
mesh = bpy.data.meshes.new("Water bearer")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Oasis Blister · Salt Waste Frontier", mesh)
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
actor.modifiers.new("Cisterns", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=92, Move=32, Attack=78, Hit=18, Victory=76, Yield=54)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])

    def atk(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    inhale = sin(p) if name == "Idle" else 0
    walk = name == "Move"
    step = sin(p) * walk
    fill = atk(4, 21, 40, 66)
    crouch = atk(8, 24, 24, 29)
    leap = max(0, 1 - ((f - 30) / 5) ** 2) if name == "Attack" else 0
    reach = atk(25, 35, 43, 73)
    thud = atk(32, 36, 37, 47)
    hit = beat("Hit", 0, 0.226, 0.237, 0.96)
    croak = beat("Victory", 0, 0.257)
    song = sin(3 * p) * croak
    sink = beat("Yield", 0.107, 0.764)
    blink = beat("Idle", 0.426, 0.462, 0.49, 0.547) + hit + sink + atk(31, 34, 37, 43)
    swing = (
        Q(Z, -0.082 * step - 0.124 * fill - 0.217 * reach + 0.207 * hit + 0.199 * sink)
        @ Q(Y, 0.054 * step + 0.074 * fill + 0.101 * thud - 0.163 * hit + 0.031 * song)
        @ Q(
            X,
            -0.036 * inhale
            + 0.057 * crouch
            - 0.173 * leap
            + 0.192 * thud
            - 0.111 * hit
            - 0.107 * croak
            + 0.164 * sink,
        )
    )
    shift = V(
        (
            0.041 * step + 0.063 * fill + 0.319 * reach - 0.086 * hit,
            0.091 * crouch - 0.985 * reach + 0.147 * hit + 0.108 * sink,
            0.021 * inhale
            + 0.036 * step**2
            - 0.042 * crouch
            + 0.302 * leap
            - 0.024 * thud
            + 0.056 * hit
            + 0.089 * croak
            - 0.032 * sink,
        )
    )
    key("Root", swing, shift)
    key(
        "Head",
        Q(
            Z,
            0.069 * inhale + 0.071 * step + 0.241 * reach + 0.144 * hit - 0.216 * croak,
        )
        @ Q(
            X,
            -0.036 * inhale
            + 0.102 * crouch
            + 0.192 * leap
            - 0.197 * hit
            - 0.148 * croak
            + 0.064 * song
            + 0.179 * sink,
        ),
    )

    def inflate(n, size):
        b = rig.pose.bones[n]
        b.scale = (size,) * 3
        b.keyframe_insert("scale", frame=f)

    key("Throat", swing.inverted(), swing.inverted() @ (chin - root) + root - chin)
    inflate(
        "Throat",
        1
        + 0.041 * inhale
        - 0.024 * step
        - 0.113 * crouch
        - 0.172 * thud
        - 0.109 * hit
        + 0.154 * croak
        + 0.095 * song
        - 0.186 * sink,
    )
    for s in sides:
        k = f".{s}"
        n = (X * 0.61 * s - Y * 0.786 + Z * 0.132).normalized()
        key("Lid" + k, Q(Z.cross(n).normalized(), 1.261 * blink))
        key(
            "Iris" + k,
            Q(Z, 0.091 * inhale + 0.129 * step - 0.187 * fill + 0.124 * song)
            @ Q(X, 0.194 * thud - 0.109 * hit),
        )
        load = fill * (0.354 if s > 0 else -0.693)
        ripple = (
            0.042 * inhale
            + 0.066 * step * s
            + 0.091 * song
            + 0.103 * leap
            - 0.121 * thud
            - 0.208 * hit
            - 0.31 * sink
        )
        key(
            "Cistern" + k,
            Q(Y, s * (0.135 * ripple + 0.172 * hit))
            @ Q(X, 0.192 * leap - 0.287 * thud + 0.119 * song),
            V((s * 0.196 * load, -0.171 * load, 0.163 * load + 0.123 * ripple)),
        )
        inflate("Cistern" + k, 1 + load + ripple)
    for label, (a, e, w, s, fore) in legs.items():
        phase = p + pi * (s * (1 if fore else -1) < 0)
        stride = max(0, sin(phase)) ** 2 * walk
        # Two pairs of diagonal recovery steps keep weight on the sand.
        lead = s < 0 if fore else s > 0
        first = 44 if lead else 51
        second = first + 14
        land = (
            atk(25, 33 if fore else 35, first, first + 7) * 0.5
            + atk(25, 33 if fore else 35, second, second + 7) * 0.5
        )
        back = sum(atk(i, i + 3, i + 4, i + 7) for i in (first, second))
        foot = w + V(
            (
                s * 0.024 * stride + 0.38 * land + s * 0.073 * leap,
                0.162 * cos(phase) * walk
                - 0.974 * land
                + (-0.219 if fore else 0.191) * leap,
                0.13 * stride + (0.264 if fore else 0.196) * leap + 0.106 * back,
            )
        )
        start = root + shift + swing @ (a - root)
        u, v = e - a, w - e
        axis = foot - start
        unit = axis.normalized()
        slip = unit * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= slip
        bias = u.normalized() - v.normalized()
        bend = (bias - unit * unit.dot(bias)).normalized()
        length = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        joint = unit * length + bend * max(0, u.length_squared - length**2) ** 0.5
        upper = u.rotation_difference(joint)
        shin = v.rotation_difference(axis - joint)
        key(label, swing.inverted() @ upper, swing.inverted() @ slip)
        key(label + ".Lower", upper.inverted() @ shin)
        key(label + ".Foot", shin.inverted() @ Q(X, 0.186 * stride + 0.211 * leap))


bake(rig, tuple(counts.values()), pose)
