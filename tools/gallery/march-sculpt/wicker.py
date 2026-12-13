"""Thirst Wicker. Bound rushes, bent willow and clattering earthenware."""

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
assert len(scan.data.vertices) == 52832
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(86742)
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
    return x / 600, 1 - y / 600


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


r = rng.uniform
sides = (-1, 1)

root = P(0, 0, 1.217)
legs = {}
head = P(0, 0.146, 2.252)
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


joint("Cage", root, head, "Root")
joint("Head", head, head + Z * 0.25, "Cage")
arms = {}
for s in sides:
    n = f"Leg.{s}"
    a, k, h, toe = legs[n] = (
        P(0.153 * s, 0, 1.224),
        P(0.181 * s, 0.208 + s * 0.088, 0.703),
        P(0.231 * s, s * 0.134, 0.146),
        P(0.244 * s, 0.22 + s * 0.134, 0.042),
    )
    joint(n, a, k, "Root")
    joint(n + ".Lower", k, h, n)
    joint(n + ".Foot", h, toe, n + ".Lower")
    n = f"Arm.{s}"
    a, e, h, d = arms[s] = (
        P(0.365 * s, 0.08, 2.139),
        P(0.642 * s, -0.08, 1.63),
        P(0.721 * s, 0.147, 1.044),
        P(0.718 * s, 0.19, 0.894),
    )
    joint(n, a, e, "Cage")
    joint(n + ".Lower", e, h, n)
    joint(n + ".Hand", h, d, n + ".Lower")
    joint(n + ".Tips", d, d - Z * 0.262, n + ".Hand")
cups = [
    ("Head", 0.034, 0.471, 2.658, 0.137, 0.29),
    ("Cage", -0.29, 0.245, 2.158, 0.09, -0.38),
    ("Cage", 0.379, 0.221, 2.08, 0.061, 0.49),
    ("Cage", -0.197, 0.26, 1.807, 0.075, 0),
    ("Cage", 0.177, 0.241, 1.554, 0.084, -0.37),
    ("Cage", 0.093, 0.271, 1.373, 0.062, 0.51),
    ("Cage", -0.238, -0.193, 2.191, 0.092, 0.32),
    ("Cage", 0.25, -0.227, 1.877, 0.084, -0.63),
    ("Cage", -0.131, -0.23, 1.435, 0.067, -0.13),
    ("Leg.-1", -0.299, 0.129, 1.207, 0.088, 0.181),
    ("Leg.-1", -0.327, -0.135, 1.01, 0.072, -0.366),
    ("Leg.1", 0.347, 0.293, 0.921, 0.073, -0.33),
    ("Leg.1.Lower", 0.21, 0.345, 0.571, 0.061, 0.427),
    ("Arm.-1.Lower", -0.702, 0.15, 1.472, 0.066, -0.196),
    ("Arm.1", 0.603, -0.202, 1.931, 0.059, 0.471),
]
for i, (parent, x, d, z, *_) in enumerate(cups):
    a = P(x, d, z)
    joint(f"Cup.{i}", a, a - Z * 0.095, parent)
bpy.ops.object.mode_set(mode="OBJECT")
front = paint("Sun split willow", folder / "march-concepts/thirst_wicker.webp")
rear = paint("Rush", folder / "march-back-paintings/thirst_wicker-rear.webp")
tar = material("Tar", (0.034, 0.012, 0.006))
fiber = material("Bast", (0.351, 0.176, 0.076))
dark = material("Heartwood", (0.104, 0.043, 0.016))
straw = material("Thatch", (0.524, 0.294, 0.128))
clay = material("Cracked porcelain", (0.624, 0.481, 0.362))
rim = material("Chips", (0.842, 0.731, 0.544))
inside = material("Tea stains", (0.237, 0.117, 0.059))
reed = [front, rear, front, rear, fiber, dark, tar, straw]


def rod(points, size, w, mat=None, n=6, end=0.38, k=5):
    mat = mat or rng.choice(reed)
    tex = patch(r(295, 339), r(78, 269), r(4, 14), r(76, 174))
    tube(
        lambda t: path(points, t),
        lambda t: size * (1 - (1 - end) * t),
        w,
        mat,
        n,
        k,
        tex,
    )


def band(c, x, y, w, radius, loops=2):
    for i in range(loops):
        phi = r(0, tau)
        tube(
            lambda t: c
            + x * cos(tau * t)
            + y * sin(tau * t)
            + x.cross(y).normalized() * radius * (i * 1.45 + sin(tau * t + phi) * 1.6),
            radius,
            w,
            [fiber, front, straw][i % 3],
            16,
            5,
            patch(311, 214, 8, 98),
        )


def bundle(a, b, width, w, knots, amount=12):
    axis = (b - a).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)
    for i in range(amount):
        phi = tau * i / amount
        spin = r(-0.91, 0.91)
        reach = r(0.975, 1.112)
        ps = []
        for j in range(5):
            t = j / 4
            angle = phi + t * spin + r(-0.093, 0.093)
            ps.append(
                a.lerp(b, reach * t)
                + (x * cos(angle) + y * sin(angle)) * width * r(0.68, 1.022)
            )
        rod(ps, width * r(0.153, 0.319), w, n=6, end=0.62)
    for t in knots:
        band(a.lerp(b, t), x * width * 1.066, y * width * 1.066, w, 0.009)


for s in sides:
    n = f"Leg.{s}"
    a, k, h, toe = legs[n]
    bundle(a, k, 0.121, group(n), (0.18, 0.72, 0.81), 16)
    bundle(k, h, 0.092, group(n + ".Lower"), (0.114, 0.336, 0.789), 14)
    w = group(n + ".Foot")
    for i in range(22):
        phi = i * tau / 22
        p = h + 0.071 * (X * cos(phi) + F * sin(phi))
        end = P(
            0.235 * s + 0.144 * cos(phi), s * 0.134 + 0.092 + 0.257 * sin(phi), 0.019
        )
        rod(
            [p + Z * r(0.02, 0.085), p.lerp(end, 0.52) - Z * 0.018, end],
            0.018,
            w,
            n=5,
            end=0.382,
        )
    for j in range(-2, 3):
        p = toe + X * (j * 0.048)
        q = p + P(j * 0.017, 0.124 - 0.012 * abs(j), -0.024)
        rod([h + X * (j * 0.034), p, q], 0.027, w, front, n=6, end=0.551)
        oval(q, X * 0.026, Y * 0.042, Z * 0.018, dark, w, 7, 4)
    band(h, X * 0.099, Y * 0.099, w, 0.009, 3)
    n = f"Arm.{s}"
    a, e, h, d = arms[s]
    bundle(a, e, 0.096, group(n), (0.224, 0.751))
    bundle(e, h, 0.081, group(n + ".Lower"), (0.096, 0.388, 0.874))
    bundle(h, d, 0.083, group(n + ".Hand"), (0.413, 0.832), 9)
    if s == -1:
        # The willow on the outer wrist has worked loose beneath the
        # binding. The pale split ends point away from the gripping tips.
        state = rng.getstate()
        w = group(n + ".Hand")
        for j in range(13):
            phi = 0.19 * j - 1.03
            out = s * X * cos(phi) + F * sin(phi)
            width = r(0.005, 0.011)
            start = h.lerp(d, 0.43) + out * 0.069
            turn = start + out * r(0.042, 0.089) - Z * r(0.019, 0.091)
            end = start + out * r(0.083, 0.197) - Z * r(0.193, 0.352)
            hook = end + s * X * r(-0.013, 0.051) - Z * r(0.028, 0.079)
            rod(
                [start, turn, end, hook],
                width,
                w,
                [fiber, straw, tar, rear][j % 4],
                n=15,
                end=0.21,
            )
            if j % 3:
                rod(
                    [
                        end,
                        end.lerp(hook, 0.68) + out * 0.012,
                        hook + out * 0.033 - Z * 0.021,
                    ],
                    width * 0.41,
                    w,
                    straw,
                    n=7,
                    end=0.15,
                )
        rng.setstate(state)
    for j in range(-2, 3):
        w = group(n + ".Tips")
        v = d + P(0.036 * j, 0.021 * cos(j), 0.071)
        b = d + P(0.063 * j, 0.059, -0.109 + 0.016 * abs(j))
        q = b + P(0.018 * j, -0.033, -0.124 + 0.018 * abs(j))
        rod(
            [v, b, q, q + P(-s * 0.034, -0.061, -0.068)],
            0.018,
            w,
            front,
            n=8,
            end=0.142,
            k=6,
        )
        for pt in [b, q]:
            oval(pt, X * 0.021, Y * 0.018, Z * 0.027, dark, w, 6, 4)
            band(pt, X * 0.019, Y * 0.019, w, 0.004, 1)
w = group("Cage")
for s in sides:
    bundle(P(0, 0.092, 2.12), arms[s][0], 0.103, w, (0.545,), 9)


# Weave the basket with opposing helical ribs and a drawn-in waist.
def trunk(t, phi):
    x, y, depth = profile(
        [
            (0.234, 0.154, 0),
            (0.183, 0.151, 0.021),
            (0.262, 0.218, 0.034),
            (0.349, 0.245, 0.078),
            (0.203, 0.14, 0.113),
        ],
        t,
    )
    return P(x * cos(phi), depth + y * sin(phi), 1.177 + 1.087 * t)


for i in range(40):
    phi = tau * i / 40
    spin = r(0.258, 1.255) * (-1) ** i
    ps = [trunk(j / 8, phi + j * spin / 8 + r(-0.056, 0.056)) for j in range(9)]
    rod(ps, r(0.009, 0.024), w, n=12, end=r(0.513, 1.15))
for i in range(10):
    t = r(0.024, 0.915)
    rod(
        [trunk(t + 0.063 * sin(j * pi / 8 + i), j * pi / 8) for j in range(17)],
        0.009,
        w,
        n=23,
        end=0.875,
    )
for s in sides:
    for i in range(19):
        a = P(s * r(0.093, 0.347), r(-0.128, 0.171), r(2.087, 2.234))
        vec = P(s * r(0.22, 0.601), -r(0.032, 0.665), -r(0.09, 0.41))
        rod(
            [
                a,
                a + 0.38 * vec + Z * r(0.04, 0.14),
                a + 0.731 * vec + Z * 0.041,
                a + vec,
            ],
            r(0.007, 0.018),
            w,
            n=7,
            end=0.038,
        )
    for i in range(12):
        a = trunk(r(0.04, 0.213), r(0, tau))
        rod(
            [
                a,
                a + P(0.06 * s, -0.106, -0.098),
                a + P(s * r(0.031, 0.205), -r(0.098, 0.272), -r(0.176, 0.546)),
            ],
            0.013,
            w,
            n=6,
            end=0.042,
        )
w = group("Head")
for i in range(22):
    phi = i * tau / 22
    u = X * cos(phi) + F * sin(phi)
    rod(
        [
            head + u * 0.143 - Z * 0.065,
            head + u * 0.191 + Z * 0.206 + F * 0.059,
            head + u * 0.133 + Z * 0.349 + F * 0.046,
            head + Z * r(0.393, 0.452) + u * 0.096,
        ],
        r(0.011, 0.023),
        w,
        n=9,
    )
for t in [0.044, 0.218, 0.33]:
    band(head + Z * t + F * 0.044, X * 0.181, Y * 0.176, w, 0.01)
# Throw each vessel around a tilted axis, with a missing wedge at the lip.
for i, (_, x, d, z, size, angle) in enumerate(cups):
    w = group(f"Cup.{i}")
    pivot = P(x, d, z)
    out = 1 if d > 0 else -1
    tilt = Q(Y, angle) @ Q(X, out * (0.232 if i == 0 else 0.18))
    u, v, h = [tilt @ a * size for a in (X, Y, Z)]
    foot = pivot - h * 1.847

    def point(a, l, rad):
        return foot + h * l + (u * cos(a) + v * sin(a)) * rad

    for sign in sides:
        rod(
            [
                pivot + P(-0.029 * sign, -out * 0.098, 0.058),
                pivot,
                point(0 if sign == 1 else pi, 1.12, 0.83),
            ],
            0.005,
            w,
            dark,
            n=5,
            end=0.96,
        )
        tube(
            lambda t: point(
                0,
                0.64 + 0.466 * cos(pi * t),
                sign * (0.702 + 0.527 * sin(pi * t)),
            ),
            0.085 * size,
            w,
            clay,
            10,
            5,
        )

    def thrown(t, f):
        a = tau * f
        chip = max(0, 1 - abs(f - (0.768 if out > 0 else 0.211)) * 15)
        rad, l = profile(
            [
                (0.01, 0),
                (0.611, 0.051),
                (0.78, 0.637),
                (0.866, 1.218),
                (0.754, 1.218),
                (0.666, 0.624),
                (0.515, 0.14),
                (0.001, 0.14),
            ],
            t,
        )
        return point(a, l - 0.537 * chip * max(0, l - 0.545), rad), w, (f, t)

    for j in range(7):
        grid(
            1,
            24,
            lambda t, f: thrown((t + j) / 7, f),
            clay if j < 3 else rim if j == 3 else inside,
        )
    for offset in [0, 0.314, -0.73]:
        rod(
            [
                point(-out * pi * 0.5 + offset + b, l, 0.621 + 0.209 * l)
                for b, l in [
                    (0, 1.203),
                    (0.083, 0.939),
                    (-0.118, 0.812),
                    (0.008, 0.596),
                    (-0.065, 0.419),
                ]
            ],
            size * 0.024,
            w,
            tar,
            end=0.362,
            k=4,
        )
mesh = bpy.data.meshes.new("Woven ribs")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Thirst Wicker · Salt Waste Frontier", mesh)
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
actor.modifiers.new("Willow", "ARMATURE").object = rig

print("mesh", len(verts), 2 * len(faces))
counts = dict(Idle=116, Move=44, Attack=76, Hit=22, Victory=84, Yield=62)


def pose(name, t, p, key, beat):
    def act(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    run = float(name == "Move")
    sway = sin(p)
    wind = act(1, 21, 26, 38)
    heave = act(25, 36, 41, 58)
    rake = act(29, 40, 45, 69)
    recoil = beat("Hit", 0, 0.22, 0.36, 1)
    bow = beat("Yield", 0.072, 0.888)
    high = beat("Victory", 0.04, 0.363, 0.638, 0.981)
    shift = P(
        0.046 * sway - 0.104 * wind + 0.081 * rake,
        0.187 * heave - 0.05 * wind,
        -0.038 + 0.021 * cos(2 * p) - 0.132 * wind - 0.164 * bow - 0.081 * rake,
    )
    key("Root", Q(), shift)
    roll = 0.068 - 0.194 * wind + 0.116 * rake + 0.062 * sway + 0.186 * recoil
    bend = (
        0.172
        + 0.039 * sin(2 * p)
        - 0.176 * wind
        + 0.395 * rake
        - 0.243 * recoil
        + 0.554 * bow
        - 0.183 * high
    )
    twist = (
        0.099 * sway
        + 0.491 * wind
        - 0.415 * rake
        - 0.421 * act(39, 47, 49, 65)
        - 0.341 * recoil
    )
    key("Cage", Q(Z, twist) @ Q(Y, roll) @ Q(X, bend))
    key(
        "Head",
        Q(Z, -0.64 * twist)
        @ Q(
            X,
            0.077 * sin(3 * p)
            + 0.213 * wind
            - 0.251 * rake
            - 0.336 * bow
            - 0.266 * high,
        ),
    )
    for s in sides:
        n = f"Leg.{s}"
        step = run * max(0, s * sway) ** 2
        offset = P(0, 0.164 * s * run * cos(p), 0.136 * step)
        plant(legs, key, n, offset - shift)
        n = f"Arm.{s}"
        arc = 1 if s > 0 else 0.216
        key(
            n,
            Q(
                Y,
                s
                * (
                    0.113
                    + -1.616 * high
                    - 1.067 * wind * arc
                    - 0.233 * rake
                    - 0.336 * bow
                ),
            )
            @ Q(
                X,
                -0.187
                + 0.082 * sway * s
                - 0.391 * s * run * cos(p)
                + 0.361 * wind * arc
                - (1.314 * heave + 0.165 * rake) * arc
                - 0.445 * high
                + 0.161 * recoil
                - 0.395 * bow,
            ),
        )
        key(
            n + ".Lower",
            Q(
                X,
                -0.133 * sway * s
                - 0.764 * wind * arc
                - 0.477 * high
                - 0.313 * recoil
                - 0.14 * rake,
            )
            @ Q(Z, -s * 0.417 * rake),
        )
        key(
            n + ".Hand",
            Q(X, 0.158 * sin(p - 0.53) + 0.427 * wind - 0.41 * heave + 0.353 * bow),
        )
        key(
            n + ".Tips",
            Q(X, 0.238 * sin(p - 0.842) + 0.637 * rake - 0.669 * high + 0.691 * bow),
        )
    for i in range(len(cups)):
        lag = act(29 + i % 4, 37 + i % 4, 39 + i % 4, 48 + i % 4)
        ring = act(40, 47 + i % 5, 49 + i % 5, 61 + i % 6)
        key(
            f"Cup.{i}",
            Q(
                X,
                0.092 * sin(3 * p + i)
                + 0.21 * run * sin(2 * p + i * 0.32)
                - 0.768 * lag
                + 0.513 * ring
                - 0.344 * recoil
                - 0.281 * bow,
            )
            @ Q(
                Y,
                0.112 * sin(2 * p + i * 0.682)
                + 0.676 * lag
                - 0.434 * ring
                + 0.314 * high,
            ),
        )


bake(rig, tuple(counts.values()), pose)
