"""Rattle Husk. Eight-legged, seed-bearing salt pan arthropod."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material
from stride import plant

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 29147
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(5947)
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
            assert isinstance(w, tuple), (sample, w, mat)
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


F, R = -Y, X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 550, 1 - y / 550


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


r = rng.uniform
sides = (-1, 1)

red = paint("Rust-red chitin", folder / "march-concepts/rattle_husk.webp")
plate = paint("Limestone lamellae", folder / "march-concepts/rattle_husk.webp")
pod = paint("Dry capsules", folder / "march-back-paintings/rattle_husk-rear.webp")
dark = material("Oxblood", (0.036, 0.013, 0.007))
rim = material("Split edges", (0.278, 0.131, 0.063))
seed = material("Rattle seed", (0.305, 0.151, 0.041))
husk = material("Parchment", (0.395, 0.255, 0.141))
salt = material("Salt", (0.468, 0.349, 0.244))
light = material("Salt crystals", (0.716, 0.612, 0.44))
eye = material("Black eye", (0.009, 0.005, 0.004))
eye.roughness = 0.099
seed.roughness = 0.28
root = P(0, 0, 0.491)
head = P(0, 0.529, 0.461)
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.11


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("Head", head, P(0, 0.836, 0.293), "Root")
for s in sides:
    for i in range(4):
        k = 1.5 - i
        n = f"Leg.{i}.{s}"
        a, b, c, e = legs[n] = [
            P(s * x, d, z)
            for x, d, z in [
                (0.267, 0.281 * k, 0.462),
                (0.699 - 0.052 * k * k, 0.46 * k, 0.692),
                (0.931 - 0.046 * k * k, 0.554 * k, 0.256),
                (1.045 - 0.045 * k * k, 0.604 * k, 0.00022),
            ]
        ]
        joint(n, a, b, "Root")
        joint(n + ".Lower", b, c, n)
        joint(n + ".Foot", c, e, n + ".Lower")
    joint(f"Palm.{s}", P(0.209 * s, 0.479, 0.371), P(0.658 * s, 0.903, 0.27), "Root")
    joint(
        f"Nip.{s}", P(0.693 * s, 1.19, 0.221), P(0.439 * s, 1.649, 0.105), f"Palm.{s}"
    )
    joint(f"Jaw.{s}", P(0.079 * s, 0.741, 0.354), P(0.079 * s, 0.948, 0.201), "Head")
# Tail has a short armored root followed by four pods and an open capsule.
chain = [
    P(0, d, z)
    for d, z in [
        (-0.552, 0.55),
        (-0.904, 0.814),
        (-1.012, 1.283),
        (-0.853, 1.72),
        (-0.447, 1.947),
        (0.008, 1.917),
        (0.376, 1.612),
    ]
]
for i in range(6):
    joint(f"Tail.{i}", chain[i], chain[i + 1], f"Tail.{i-1}" if i else "Root")
joint("Seeds", chain[6], chain[6] + P(0, 0.08, -0.195), "Tail.5")
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
skull = group("Head")


def bead(p, r, w, m, n=7):
    oval(p, X * r, Y * r, Z * r, m, w, n, 5)


def stem(a, b, r, w, m, k=7):
    tube(lambda u: a.lerp(b, u), r, w, m, 5, k)


def spine(p, q, r, w, m):
    stem(p, q, lambda u: r * (1 - u) ** 0.75, w, m, 5)


# Lobed seed capsules with split ribs. The final one is hollow, with an
# independently weighted cluster of seeds visible between the dry valves.
for i in range(6):
    w = group(f"Tail.{i}")
    a, b = chain[i : i + 2]
    d = (b - a).normalized()
    v = d.cross(X)
    radius = (0.156, 0.197, 0.184, 0.176, 0.17, 0.172)[i]
    bead(a, 0.113 if i < 4 else 0.092, w, dark, 15)

    def form(t, s):
        r = (
            radius
            * (0.352 + 0.651 * sin(t * pi) ** 0.7)
            * (0.93 + 0.055 * cos(s * 6) + 0.024 * cos(13 * s + 3 * t))
        )
        return a.lerp(b, t) + r * (X * cos(s) + v * sin(s))

    for j in range(6):
        base = tau * j / 6

        def valve(t, u):
            angle = base + tau / 6 * (u - 0.5) * (
                1 - (0.54 if i == 5 else 0.108) * sin(t * pi) ** 1.5
            )
            return (
                form(t, angle),
                w,
                (
                    0.296 + 0.046 * cos(pi * u) + 0.007 * j,
                    0.686 + 0.113 * t + 0.028 * sin(3 * t),
                ),
            )

        grid(14, 7, valve, pod)
        tube(lambda t: valve(t, 0.019)[0], 0.007, w, husk, 15, 5)
        tube(lambda t: valve(t, 0.99)[0], 0.005, w, rim, 14, 5)
        if i < 5:
            q = form(0.712, base)
            spine(q, q + (q - a.lerp(b, 0.712)) * 0.46 + d * 0.064, 0.021, w, rim)
            bead(form(0.293, base), 0.011, w, husk)
        else:
            p = form(0.99, base)
            tube(
                lambda t: p + (p - b) * 1.176 * sin(pi * t) + d * 0.117 * t,
                lambda t: 0.023 * (1 - t),
                w,
                rim,
                10,
            )
    if i < 5:
        oval(
            a.lerp(b, 0.5),
            X * radius * 0.789,
            v * radius * 0.789,
            d * 0.202,
            dark,
            w,
            18,
        )
    for j in range(3):
        tube(lambda t: form(0.055 + j * 0.035, tau * t), 0.01, w, rim, 28, 5)
for j in range(15):
    u = tau * j / 5
    q = chain[5].lerp(chain[6], 0.251 + 0.168 * (j // 5)) + 0.071 * (
        X * cos(u) + v * sin(u)
    )
    bead(q, 0.047, group("Seeds"), seed if j % 2 else dark, 10)
for j in (-1, 0, 1):
    w = group("Seeds")
    end = chain[6] + P(0.073 * j, 0.049, -0.241 + 0.073 * abs(j))
    stem(chain[6], end, 0.006, w, rim)
    bead(end, 0.03, w, seed, 10)
    bead(end + Z * 0.037, 0.016, w, dark)

# Offset rows of raised limestone armor edged with serrations.
oval(root + P(0, -0.041, -0.12), X * 0.298, Y * 0.641, Z * 0.148, pod, body, 36, 19)
for j in range(9):
    h = 0.656 - 0.154 * j
    width = 0.434 * (1 - ((h - 0.017) / 0.832) ** 2) ** 0.52

    def shingle(t, u):
        a = pi * (u * 1.164 - 0.082)
        z = sin(a)
        teeth = cos(8 * a) * (0.007 + 0.028 * t**4)
        point = P(
            -cos(a) * width * (0.92 + 0.12 * t),
            h + 0.147 - 0.251 * t + teeth - 0.052 * z,
            0.446 - 0.212 * h + z * (width * 0.621 + 0.071 * t) + t**4 * abs(teeth),
        )
        return (
            point,
            body,
            uv(266 + 26 * cos(a) + 7 * j, 302 - 13 * j + 12 * t - 14 * z),
        )

    grid(10, 39, shingle, plate)
    tube(lambda u: shingle(0.997, u)[0], 0.008, body, salt, 48)
    for k in range(1, 8):
        q = shingle(1, k / 8)[0]
        spine(
            q,
            q + P(0.024 * (k - 4), -0.053, 0.063 if k % 2 else 0.112),
            0.029,
            body,
            rim if k % 2 else salt,
        )
        bead(q, 0.022, body, salt)
    oval(
        P(0, h, 0.419 - 0.171 * h),
        X * (0.84 * width),
        Y * 0.192,
        Z * 0.169,
        pod,
        body,
        24,
        13,
        (0.41, 0.449),
    )
oval(
    P(0, 0.649, 0.378),
    X * 0.259,
    Y * 0.208,
    Z * 0.151,
    plate,
    skull,
    23,
    13,
    (0.482, 0.456),
)
for s in sides:
    for j in range(3):
        q = P(s * (0.086 + 0.047 * j), 0.803 - 0.032 * j, 0.451 - 0.021 * j)
        bead(q, 0.043 - 0.005 * j, skull, rim, 11)
        bead(q + P(s * 0.006, 0.013, 0.009), 0.035 - 0.004 * j, skull, eye, 14)
        bead(q + P(s * 0.011, 0.036, 0.027), 0.008, skull, light)
    for j in range(2):

        def mouth(t):
            return P(
                s * (0.071 + 0.082 * j + 0.034 * sin(t * pi) - 0.023 * t),
                0.719 + 0.186 * sin(1.632 * t),
                0.364 - 0.171 * t,
            )

        tube(
            mouth,
            lambda u: 0.045 * (1 - u**1.812),
            group(f"Jaw.{s}"),
            rim if j else dark,
            14,
        )

    def armor(p, q, w, width):
        D = (q - p).normalized()
        B = D.orthogonal().normalized()
        C = D.cross(B)

        def fluted(t, u):
            angle = u * tau
            r = (
                width
                * (0.672 + 0.253 * sin(t * pi) + 0.222 * t**2)
                * (0.945 + 0.079 * cos(6 * angle) + 0.034 * sin(27 * t))
            )
            return (
                p.lerp(q, t) + r * (B * cos(angle) + C * sin(angle)),
                w,
                uv(306 + 18 * cos(angle), 393 + 54 * t),
            )

        grid(14, 15, fluted, red)
        for j in range(6):
            tube(lambda t: fluted(t, j / 6)[0], 0.005, w, rim, 12, 4)
            start = fluted(0.792, j / 6)[0]
            spine(
                start,
                start + D * 0.086 + (start - p.lerp(q, 0.792)) * 0.53,
                width * 0.178,
                w,
                rim,
            )
        for t in (0.068, 0.948):
            tube(lambda u: fluted(t, u)[0], 0.006, w, husk, 21, 4)

    for i in range(4):
        n = f"Leg.{i}.{s}"
        a, b, c, e = legs[n]
        w = group(n)
        bead(a, 0.096, w, dark)
        armor(a, b, w, 0.097)
        bead(b, 0.076, w, dark)
        armor(b, c, group(n + ".Lower"), 0.078)
        bead(c, 0.054, group(n + ".Lower"), dark)
        tube(
            lambda t: c.lerp(e, t) + P(0.035 * s, 0, 0.018) * sin(t * pi),
            lambda t: 0.054 * (1 - t) ** 0.94,
            group(n + ".Foot"),
            red,
            16,
            9,
            patch(426, 324, 7, 65),
        )
    w = group(f"Palm.{s}")
    p, q, e, h = [
        P(x * s, d, z)
        for x, d, z in [
            (0.19, 0.451, 0.374),
            (0.55, 0.632, 0.363),
            (0.714, 0.882, 0.294),
            (0.708, 1.231, 0.224),
        ]
    ]
    for a, b, radius in ((p, q, 0.105), (q, e, 0.122), (e, h, 0.153)):
        bead(a, radius * 0.81, w, dark, 10)
        armor(a, b, w, radius)
    oval(h, X * 0.159, Y * 0.167, Z * 0.114, red, w, 20, 13, (0.575, 0.235))
    for moving in (0, 1):
        hand = group(f"Nip.{s}") if moving else w
        line = [
            P(x * s, d, z)
            for x, d, z in (
                [
                    (0.691, 1.188, 0.212),
                    (0.56, 1.287, 0.278),
                    (0.437, 1.473, 0.255),
                    (0.407, 1.631, 0.157),
                ]
                if moving
                else [
                    (0.727, 1.152, 0.203),
                    (0.827, 1.384, 0.183),
                    (0.696, 1.618, 0.133),
                    (0.43, 1.81, 0.083),
                ]
            )
        ]

        def finger(t):
            return path(line, t)

        def gauge(t):
            return (0.083 if moving else 0.132) * (1 - t**1.225)

        tube(finger, gauge, hand, red, 28, 12, patch(305, 404, 21, 44))
        for k in range(6):
            t = 0.301 + 0.091 * k
            direction = P((1 if moving else -1) * s, 0.35, 0.054)
            tip = finger(t) + direction * (gauge(t) + 0.028)
            spine(finger(t), tip, 0.028, hand, rim)
            bead(finger(t) + Z * gauge(t), 0.012, hand, husk)
mesh = bpy.data.meshes.new("Ribbed seed capsules")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Rattle Husk · Salt Waste Frontier", mesh)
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
actor.modifiers.new("Capsules", "ARMATURE").object = rig

import numpy as np
from mathutils import Matrix

from math import atan2

counts = dict(Idle=90, Move=32, Attack=78, Hit=20, Victory=74, Yield=60)


def pose(name, t, p, key, beat):
    f = t * counts[name]

    def attack(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    run = float(name == "Move")
    shake = attack(4, 10, 25, 30)
    brace = attack(23, 29, 32, 41)
    slam = attack(29, 43, 43, 65)
    recover = attack(45, 51, 57, 72)
    step = attack(31, 39, 44, 72)
    win = beat("Victory", 0.032, 0.312, 0.69, 0.98)
    hurt = beat("Hit", 0, 0.212, 0.274, 1)
    fall = beat("Yield", 0.05, 0.809)
    breath = 0.5 * (1 - cos(2 * p))
    shift = P(
        0.017 * run * sin(p),
        0.254 * step - 0.04 * brace - 0.052 * hurt,
        -0.077 * brace
        - 0.114 * fall
        + 0.032 * win
        - 0.025 * slam
        + 0.016 * breath * (1 - shake),
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(X, 0.097 * breath - 0.23 * win + 0.17 * fall + 0.123 * brace)
        @ Q(Z, 0.216 * hurt + 0.097 * sin(p)),
    )
    for s in sides:
        key(f"Jaw.{s}", Q(Z, s * (0.19 * sin(3 * p) + 0.178 * slam)))
        key(
            f"Palm.{s}",
            Q(
                Z,
                s
                * (
                    0.016 * sin(p) * (1 - shake)
                    + 0.162 * slam
                    + 0.079 * fall
                    - 0.17 * hurt
                ),
            )
            @ Q(
                X,
                -0.028
                - 0.115 * brace
                - 0.156 * fall
                - 0.031 * slam
                - 0.477 * win
                - 0.151 * hurt
                - 0.044 * run * breath,
            ),
        )
        key(
            f"Nip.{s}",
            Q(
                Z,
                s * (-0.145 + 0.143 * cos(3 * p)) * (1 - shake)
                + s * (0.144 * slam + 0.146 * fall),
            ),
        )
    for n, (a, b, c, e) in legs.items():
        j = int(n.split(".")[1])
        s = 1 if a.x > 0 else -1
        phase = s * (-1) ** j
        shuffle = attack(29, 36, 45, 59) if phase > 0 else attack(37, 44, 59, 72)
        raisefoot = (
            attack(29, 33, 34, 36) + attack(45, 51, 53, 59)
            if phase > 0
            else attack(37, 40, 41, 44) + attack(59, 64, 66, 72)
        )
        offset = P(
            0.056 * s * fall,
            0.098 * phase * run * cos(p) + 0.254 * shuffle,
            0.121 * run * max(0, phase * sin(p)) ** 2 + 0.089 * raisefoot,
        )
        plant(legs, key, n, offset - shift)
    parent = Q()
    for i, (a, b) in enumerate(zip(chain, chain[1:])):
        rest = atan2(b.z - a.z, a.y - b.y)
        strike = [1.01, 0.49, 0.19, -0.08, -0.53, -1.22][i]
        # Keep the husk clear of the back during the uncoiling swing.
        u = attack(29 + i, 43, 43, 59 + i)
        curl = (rest - strike) * u
        curl += (
            0.096 * sin(p - 0.36 * i) * (1 - u)
            + 0.17 * brace * (i - 1) / 4
            + 0.103 * hurt
        )
        curl += 0.149 * shake * sin(f * 1.961 + i * 0.512) * (i / 5) ** 2
        curl -= 0.164 * recover + 0.132 * win
        rotate = (
            Q(Z, 0.116 * sin(p) * (1 - u) + 0.23 * hurt + 1.096 * fall)
            @ Q(X, curl)
            @ Q(Y, 0.67 * fall)
        )
        key(f"Tail.{i}", parent.inverted() @ rotate)
        parent = rotate
    key(
        "Seeds",
        Q(Y, 0.18 * sin(3 * p) + 0.58 * shake * sin(2.219 * f)) @ Q(X, 0.319 * slam),
    )


bake(rig, tuple(counts.values()), pose)
