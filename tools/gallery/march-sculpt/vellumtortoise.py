"""Vellum Tortoise, Appeal Masons. Blender -- <catalog original.glb> <model.glb>."""

import sys, bpy, hashlib, random
from math import pi, tau, sin, cos, exp, atan2
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source = Path(sys.argv[sys.argv.index("--") + 1])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "cd74dc62afc696097131e4a8855291d87e0befd0f40469fffe6567ee77752779"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
# The old reverse was grooved clay. Fit three complete rings of
# hinged plaster shell and twenty-four individually rolled petitions.
old = bpy.data.objects["geometry_0"].find_armature()
assert all(n in old.data.bones for n in ("plaque", "petition", "skull"))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Vellum Tortoise"
joints = rig.data.edit_bones
joints.remove(joints[0])
coords = []
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(5736)
rand = rng.uniform


def hinge(n, p, parent="Body", axis=Z):
    global joint
    joint = n
    j = joints.new(n)
    j.head = p
    j.tail = p + 0.051 * axis
    if parent:
        j.parent = joints[parent]


def bind(n):
    global joint
    joint = n


def shade(c, k):
    return tuple(t * k for t in c)


def mix(c, d, k):
    return tuple(t * (1 - k) + s * k for t, s in zip(c, d))


def shell(n, m, fn, c, surf=0, flip=False, noise=0.1, uv=None):
    start = len(points)
    for i in range(m + 1):
        for j in range(n + 1):
            u, v = i / m, j / n
            p = fn(u, v)
            tint = c(u, v) if callable(c) else c
            colors.append((*shade(tint, rand(1 - noise, 1 + noise)), 1))
            coords.append(uv(u, v) if uv else (0, 0))
            points.append(p)
            if i < m and j < n:
                a = len(points) - 1
                f = (a, a + 1, a + n + 2, a + n + 1)
                faces.append(f[::-1] if flip else f)
                surfaces.append(surf)
    weights.setdefault(joint, []).extend(range(start, len(points)))


def oval(p, x, y, z, c, surf=0, n=16, m=10):
    shell(
        n,
        m,
        lambda u, v: p
        - z * cos(pi * u)
        + (cos(tau * v) * x + sin(tau * v) * y) * sin(pi * u),
        c,
        surf,
        x.cross(y).dot(z) < 0,
    )


def bead(p, r, c, surf=0, n=10):
    oval(p, r * X, r * Y, r * Z, c, surf, n, n // 2 + 1)


def pipe(fn, r, c, surf=1, m=9, n=8):
    frames = []
    for i in range(m + 1):
        u = i / m
        d = (fn(u + 0.0001) - fn(u - 0.0001)).normalized()
        if i == 0:
            a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        a = b.cross(d)
        frames.append((a, b))

    def sample(u, v):
        a, b = frames[round(m * u)]
        return fn(u) + (r(u) if callable(r) else r) * (
            a * cos(tau * v) + b * sin(tau * v)
        )

    shell(n, m, sample, c, surf)


def rod(a, b, r, c, surf=1, m=5, n=9):
    pipe(lambda u: a + (b - a) * u, r, c, surf, m, n)


def ring(p, a, b, r, c, m=30, n=8):
    pipe(lambda u: p + a * cos(tau * u) + b * sin(tau * u), r, c, 1, m, n)


soot = (0.024, 0.012, 0.006)
hide = (0.083, 0.046, 0.022)
sable = (0.076, 0.038, 0.016)
scale = (0.163, 0.093, 0.06)
umber = (0.312, 0.094, 0.043)
stone = (0.341, 0.231, 0.158)
cream = (0.517, 0.392, 0.246)
brass = (0.499, 0.291, 0.112)
edge = (0.88, 0.534, 0.183)
ink = (0.043, 0.087, 0.158)
pewter = (0.131, 0.084, 0.052)
body = V((0, 0.012, 0.482))
hinge("Body", body, None)


def atlas(a, b, c, d):
    def project(u, v):
        x, y = [
            ((1 - v) * a[i] + v * b[i]) * (1 - u) + ((1 - v) * c[i] + v * d[i]) * u
            for i in range(2)
        ]
        return (x / 976, 1 - y / (976 * 2 / 3))

    return project


# Four measured quadrilaterals of inscription, plus flaked ivory,
# blue vellum and carapace scale. The other sides are edge-built.
rose = atlas((482, 24), (571, 28), (459, 84), (629, 98))
leaf = atlas((326, 117), (444, 104), (258, 226), (399, 211))
door = atlas((554, 145), (679, 119), (578, 246), (725, 267))
lime = atlas((400, 218), (511, 215), (382, 289), (536, 332))
paper = atlas((575, 310), (611, 316), (581, 364), (612, 367))
pebbles = atlas((383, 412), (413, 424), (402, 477), (436, 493))


def scute(p, n, t, r, w, h, c, detail=7):
    # Asymmetric overlapping keratin scales, each capped on its own axis.
    x = t.cross(n).normalized()
    y = n.cross(x)

    def point(u, v):
        a = v * tau
        return (
            p
            + n * h * (0.953 - 1.54 * u * u)
            + r * (x * cos(a) * w + y * (sin(a) + 0.33 * u)) * sin(pi * 0.545 * u)
        )

    shell(
        detail,
        3,
        point,
        lambda u, v: shade(
            c, 0.627 + 0.462 * cos(2.19 * u - 0.83) + 0.136 * sin(11 * v)
        ),
        0,
        True,
        0.244,
    )


def armour(p, q, radius, c, columns, rows, n=19, m=20, side=X):
    d = (q - p).normalized()
    y = d.cross(side).normalized()
    x = y.cross(d)

    def point(u, v):
        return p.lerp(q, u) + radius(u) * (x * cos(tau * v) + y * sin(tau * v))

    shell(n, m, point, c, 3, False, 0.297, pebbles)
    for i in range(rows):
        u = (i + 0.5) / rows
        for j in range(columns):
            v = (j + 0.5 * (i % 2) + rand(-0.097, 0.097)) / columns
            k = (point(u, v) - p.lerp(q, u)).normalized()
            size = (q - p).length / rows * rand(0.533, 0.871)
            w = radius(u) * 3.65 / columns
            scute(
                point(u, v),
                k,
                d,
                size,
                w / size,
                min(size, w) * 0.29,
                shade(c, rand(0.66, 1.827)),
            )
    return point


oval(body, 0.671 * X, 0.816 * Y, 0.287 * Z, hide, 0, 42, 22)
# Plastron and imbricated marginal scutes wrap fully beneath the rim.
for j in range(24):
    a = tau * j / 24
    n = X * sin(a) - Y * cos(a)
    side = X * cos(a) + Y * sin(a)
    p = body + V((0.627 * sin(a), -0.787 * cos(a), -0.031))
    oval(
        p, side * 0.112, n * 0.112, Z * 0.087, shade(hide, rand(0.761, 1.561)), 0, 13, 9
    )
    for layer in (0, 1):
        scute(
            p + Z * (0.039 * layer - 0.042) + n * 0.081,
            n,
            side,
            0.106,
            0.812,
            0.039,
            shade(stone, rand(0.518, 0.953)),
            10,
        )
for j in range(10):
    a = j * pi / 5
    p = body + V((0.342 * cos(a), 0.43 * sin(a), -0.235))
    scute(p, -Z, X * cos(a) + Y * sin(a), 0.244, 0.621, 0.047, hide, 12)


def dome(a, t, h=0):
    p = V((0.705 * sin(t) * sin(a), -0.866 * sin(t) * cos(a), 0.754 * cos(t)))
    n = V((p.x / 0.705**2, p.y / 0.866**2, p.z / 0.754**2)).normalized()
    # Cut the nuchal arch high enough for the neck to telescope.
    arch = max(0, (t - 0.71) / 0.99) ** 1.34 * max(0, cos(a)) ** 19
    return body + p + h * n + 0.327 * arch * Z


shell(
    72,
    28,
    lambda u, v: dome(v * tau, pi * 0.516 * u),
    lambda u, v: shade(sable, 1 + 0.242 * sin(19 * u + 7 * v)),
    0,
    True,
)
petitions = []
for row, (count, top, bottom, offset) in enumerate(
    ((6, 0.116, 0.805, 0.48), (8, 0.516, 1.208, 0.12), (10, 0.957, 1.571, 0.325))
):
    step = tau / count
    for j in range(count):
        label = f".{row}.{j}"
        angle = step * (j + offset)
        axis = X * cos(angle) + Y * sin(angle)
        radius = 0.7 * sin((top + bottom) * 0.5)
        level = 0.159 - 0.048 * row
        base = dome(angle, top, 0.061)
        hinge("Plaque" + label, base)

        # Plaster cap over a recessed, chipped terracotta substrate.
        def plaque(u, v, lift=0):
            waviness = 0.006 * sin(25 * u + 13 * v + 3 * j) + 0.003 * sin(
                54 * u + 25 * v
            )
            head = top + 0.041 * (2 * v - 1) ** 2
            end = bottom + 0.097 * (abs(2 * v - 1) ** 2 - 0.56) + 0.039 * (j % 2)
            t = head + (end - head) * u
            a = angle + step * (v - 0.5) * (0.884 - 0.051 * u + 0.061 * sin(pi * u))
            return dome(a, t, level + 0.011 + 0.031 * u + waviness + lift)

        motif = (j + row * 2) % 4
        texture = (leaf, rose, lime, door)[motif]
        shell(17, 16, plaque, cream, 3, True, uv=texture)
        shell(12, 7, lambda u, v: plaque(u, v, -0.041), shade(hide, 0.853), 0)
        for side in (0, 1):
            for across in (0, 1):

                def edge_at(t, h=0):
                    return plaque(side, t, h) if across else plaque(t, side, h)

                shell(
                    3,
                    17,
                    lambda t, u: edge_at(t, -0.041 * u),
                    lambda t, u: mix(stone, umber, u),
                    0,
                    not bool(side ^ across),
                    0.41,
                )
                if not across or side:
                    pipe(lambda t: edge_at(t, -0.007), 0.0047, cream, 0, 16, 5)

                    def inset(t):
                        u = 0.044 + 0.91 * t
                        v = 0.057 + 0.886 * side
                        return plaque(v, u, 0.007) if across else plaque(u, v, 0.007)

                    pipe(inset, 0.0043, cream, 0, 15, 5)
        # Anchor each plate with dark pins at the lower corners.
        for v in (0.081, 0.918):
            bead(plaque(0.904, v, 0.006), 0.021, pewter, 1, 9)
            bead(plaque(0.904, v, 0.018), 0.012, brass, 1, 7)
            rod(
                plaque(0.176, v, -0.029), plaque(0.176, v, -0.161), 0.012, hide, 1, 2, 6
            )
        if motif == 1:
            for i in range(9):
                a = tau * i / 9
                center = plaque(0.532, 0.5, 0.013)
                end = plaque(0.532 + 0.246 * cos(a), 0.5 + 0.293 * sin(a), 0.021)
                n = (plaque(0.532, 0.5, 0.1) - center).normalized()
                d = end - center
                oval(
                    center + d * 0.517,
                    d * 0.537,
                    n.cross(d).normalized() * 0.024,
                    n * 0.018,
                    shade(cream, rand(0.71, 0.96)),
                    0,
                    8,
                    5,
                )
            bead(center, 0.027, stone, 0, 9)
        elif motif == 3:
            for i in range(3):
                x = 0.33 + 0.17 * i

                def arch(t):
                    return plaque(
                        0.32 + 0.446 * abs(t * 2 - 1) ** 2.1,
                        x + 0.082 * (t * 2 - 1),
                        0.012,
                    )

                pipe(arch, 0.0087, stone, 0, 14, 6)
                bead(arch(0), 0.012, cream, 0, 7)
            pipe(
                lambda t: plaque(0.761, 0.218 + 0.583 * t, 0.011),
                0.0073,
                cream,
                0,
                12,
                6,
            )
        else:
            pipe(
                lambda t: plaque(0.277 + 0.552 * t, 0.5 + 0.039 * sin(t * tau), 0.011),
                0.0068,
                stone,
                0,
                12,
                6,
            )
            for i in range(4):
                for sign in (-1, 1):

                    def stem(t):
                        return plaque(
                            0.449 + 0.111 * i - 0.164 * t,
                            0.5 + sign * t * (0.15 + 0.071 * sin(i)),
                            0.01,
                        )

                    pipe(
                        stem,
                        lambda u: 0.004 + 0.008 * sin(pi * u),
                        shade(cream, 0.811),
                        0,
                        7,
                        5,
                    )
        # A separate curved sheet grows into each rolled margin. Both
        # rolls taper slightly, leaving the spiral visible from below.
        a = angle + step * 0.5
        line = X * cos(a) + Y * sin(a)
        hinge("Leaf" + label, dome(a, top, 0.041))
        petitions.append((label, angle, axis, line, row))
        spread = radius * step * 0.154
        roll = 0.037 - 0.003 * row

        def page(u, x, depth=0):
            t = top + 0.047 + (bottom - top + 0.072) * u
            return dome(
                a + x * step * 0.154,
                t,
                level - 0.058 + 0.039 * u + 0.009 * sin(5 * x + 3 * u) + depth,
            )

        shell(9, 14, lambda u, v: page(u, v * 2 - 1), ink, 3, True, uv=paper)
        for sign in (-1, 1):

            def scroll(u, v):
                phi = v * 2.84 * pi
                radius_here = roll * (1 - 0.627 * v) * (0.85 + 0.192 * u)
                x = sign * (1 + radius_here / spread * sin(phi))
                return page(u, x, roll - radius_here * cos(phi))

            shell(
                19,
                11,
                scroll,
                lambda u, v: shade(ink, 1.429 - 0.716 * v),
                0,
                sign > 0,
                0.213,
            )
            pipe(lambda t: scroll(1, t), 0.0032, brass, 1, 19, 5)
            pipe(lambda t: page(t, 0.791 * sign, 0.0029), 0.0027, brass, 1, 13, 4)
        for k in (0, 1):
            pipe(
                lambda t: page(0.967 - 0.06 * k, t * 2 - 1, 0.0037),
                0.0029,
                brass,
                1,
                10,
                5,
            )
# Radial seal atop the six oldest folios.
bind("Body")
seal = V((0, 0.012, 1.398))
oval(seal - 0.031 * Z, 0.173 * X, 0.173 * Y, 0.05 * Z, stone, 0, 38, 10)
ring(seal + 0.009 * Z, X * 0.116, Y * 0.116, 0.008, brass, 30)
for i in range(12):
    d = X * cos(i * pi / 6) + Y * sin(i * pi / 6)
    oval(
        seal + d * 0.059 + 0.016 * Z,
        d * 0.053,
        Z.cross(d) * 0.013,
        Z * 0.014,
        cream,
        0,
        9,
        5,
    )
bead(seal + 0.024 * Z, 0.021, pewter, 1)
base = V((0, -0.537, 0.356))
nape = V((0, -0.791, 0.389))
skull = V((0, -1.012, 0.552))
nose = V((0, -1.335, 0.641))
hinge("Neck", base)
armour(base, nape - 0.094 * Y, lambda t: 0.17 + 0.019 * cos(33 * t), hide, 13, 7)
hinge("Nape", nape, "Neck")
armour(
    nape + Y * 0.122 - Z * 0.061,
    skull + 0.021 * Z,
    lambda t: 0.153 + 0.011 * cos(38 * t),
    scale,
    14,
    8,
)
hinge("Head", skull, "Nape")


# Raised temporal shields finish in a honey-coloured hooked beak.
def profile(t):
    return skull.lerp(nose, t) + Z * (0.058 * sin(pi * t) + 0.017 * t)


def face(t, v):
    a = tau * v
    return (
        profile(t) + X * cos(a) * (0.154 - 0.078 * t) + Z * sin(a) * (0.139 - 0.069 * t)
    )


shell(32, 28, face, scale, 3, False, 0.363, pebbles)
oval(skull, 0.154 * X, 0.126 * Y, 0.139 * Z, hide, 0, 23, 12)
for i in range(8):
    for j in range(13):
        t = 0.024 + i * 0.106
        a = (j - 1) / 21 + 0.021 * (i % 2)
        p = face(t, a)
        n = (p - profile(t)).normalized()
        scute(p, n, -Y, 0.042, 0.963, 0.012, shade(stone, rand(0.393, 1.232)))
for s in (-1, 1):
    bind("Head")
    normal = V((s * 0.843, -0.487, 0.218)).normalized()
    side = V((s * 0.487, 0.843, 0)).normalized()
    up = side.cross(normal) * (-s)
    eye = V((s * 0.103, -1.211, 0.707))
    oval(eye, side * 0.063, up * 0.052, normal * 0.025, hide, 0, 17, 10)
    oval(
        eye + 0.011 * normal,
        side * 0.043,
        up * 0.04,
        normal * 0.036,
        (0.114, 0.046, 0.013),
        2,
        22,
        14,
    )
    oval(
        eye + 0.029 * normal,
        side * 0.027,
        up * 0.028,
        normal * 0.022,
        (0.012, 0.007, 0.003),
        2,
        21,
        12,
    )
    bead(eye + 0.048 * normal - 0.009 * side + 0.012 * up, 0.006, cream, 2, 8)
    bead(eye + 0.047 * normal + 0.014 * side + 0.008 * up, 0.003, stone, 2, 7)
    for j in (-1, 1):
        for k in range(2 if j < 0 else 1):

            def arc(u):
                return (
                    eye
                    + side * (0.049 + 0.014 * k) * cos(pi * u)
                    + up * j * (0.032 + 0.016 * k) * sin(pi * u)
                    + normal * (0.02 - 0.007 * k)
                )

            pipe(
                arc,
                lambda t: 0.006 + 0.003 * sin(pi * t),
                shade(hide, 1 + 0.35 * k),
                0,
                14,
                6,
            )
    for i in range(8):
        a = 0.047 + 0.91 * i / 7
        p = eye + side * 0.057 * cos(pi * a) + up * 0.046 * sin(pi * a) + normal * 0.009
        scute(p, normal, up, 0.023, 1, 0.014, shade(stone, rand(0.532, 0.872)))
    ear = skull + V((s * 0.146, -0.03, 0.034))
    oval(ear, Y * 0.041, Z * 0.037, X * 0.013, umber, 0, 15, 10)
    ring(ear + X * s * 0.006, Y * 0.042, Z * 0.037, 0.009, hide, 24, 6)
    hinge("Lid." + str(s), eye, "Head", side)
    shell(
        17,
        8,
        lambda u, v: eye
        + side * 0.045 * sin(pi * (v - 0.5))
        + 0.054
        * cos(pi * (v - 0.5))
        * (normal * cos(0.798 + 1.49 * u) + up * sin(0.798 + 1.49 * u)),
        scale,
        0,
        s < 0,
    )
bind("Head")
hinge("Beak", nose - Y * 0.057, "Head")


def horn(t, v):
    a = tau * v
    height = 0.115 - 0.073 * t - 0.049 * (1 - t) ** 8
    p = V((0, -1.231 - 0.162 * t, 0.663 - 0.018 * t - 0.023 * t**4))
    return (
        p
        + X * cos(a) * (0.125 - 0.124 * t**2 - 0.041 * (1 - t) ** 7)
        + Z * sin(a) * height
        + Z * (0.024 * (1 - t) * sin(pi * t))
    )


shell(25, 19, horn, lambda u, v: mix(scale, cream, u**1.34), 0, False, 0.22)
for s in (-1, 1):
    p = horn(0.781, 0.168 if s == 1 else 0.332)
    oval(p, s * X * 0.009, Y * 0.014, Z * 0.007, soot, 0, 13, 7)
    for k in range(3):
        pipe(
            lambda t: horn(
                0.588 + 0.27 * t, (0.13 + 0.036 * k) if s == 1 else (0.37 - 0.036 * k)
            ),
            lambda t: 0.0034 * (1 - t * t),
            stone,
            0,
            10,
            5,
        )
    pipe(
        lambda t: V(
            (
                s * (0.056 + 0.068 * sin(t * pi * 0.84)),
                -1.358 + 0.242 * t,
                0.598 - 0.036 * t + 0.012 * sin(6 * t),
            )
        ),
        0.0068,
        soot,
        0,
        16,
        6,
    )
    for i in range(6):
        t = 0.033 + 0.083 * i
        scute(
            horn(t, 0.104 if s == 1 else 0.396),
            V((s * 0.761, -0.047, 0.728)).normalized(),
            -Y,
            0.023,
            1.434,
            0.012,
            shade(stone, rand(0.632, 0.986)),
        )
pipe(
    lambda t: nose + V((0, -0.048 - 0.009 * sin(pi * t), 0.021 - 0.078 * t)),
    lambda t: 0.021 * (1 - 0.883 * t),
    cream,
    0,
    13,
    10,
)
jaw = V((0, -1.081, 0.533))
hinge("Jaw", jaw, "Head")
oval(
    V((0, -1.219, 0.561)),
    X * 0.11,
    -0.172 * Y + 0.028 * Z,
    Z * 0.068,
    shade(scale, 0.827),
    0,
    21,
    14,
)
oval(
    V((0, -1.249, 0.586)),
    X * 0.093,
    -0.124 * Y + 0.027 * Z,
    Z * 0.021,
    shade(umber, 0.433),
    0,
    16,
    9,
)
hinge("Tail", V((0, 0.628, 0.353)))
pipe(
    lambda t: V((0, 0.623 + 0.552 * t, 0.348 - 0.173 * sin(pi * t * 0.859))),
    lambda t: 0.127 * (1 - 0.932 * t),
    hide,
    0,
    25,
    17,
)
for i in range(14):
    t = i / 15
    p = V((0, 0.623 + 0.552 * t, 0.348 - 0.173 * sin(pi * t * 0.859)))
    scute(p + Z * 0.112 * (1 - t), Z, Y, 0.043, 2.73 * (1 - t), 0.016, scale)
legs = {}
for s in (-1, 1):
    for j in (-1, 1):
        label = f".{s}.{j}"
        a = V((s * 0.39, j * 0.482, 0.356))
        elbow = V((s * 0.668, j * 0.61, 0.313))
        foot = V((s * 0.661, j * 0.734, 0.091))
        hinge("Arm" + label, a)
        armour(a, elbow, lambda t: 0.169 - 0.02 * t, hide, 9, 4, side=Z)
        bead(a, 0.153, hide, 0, 14)
        hinge("Shin" + label, elbow, "Arm" + label)
        bead(elbow, 0.145, hide, 0, 16)
        armour(elbow, foot + Z * 0.026, lambda t: 0.148 - 0.036 * t, scale, 12, 5)
        for i in range(9):
            n = (X * s * 0.743 + Y * j * 0.429 + Z * 0.23).normalized()
            p = elbow.lerp(foot, (i + 0.312) / 10) + n * 0.124
            scute(p, n, -Z, 0.046, 0.993, 0.017, stone)
        hinge("Foot" + label, foot, "Shin" + label)
        oval(foot, X * 0.129, Y * 0.137, Z * 0.0907, hide, 0, 18, 14)
        # One flexing toe and a separate hooked ungual for each digit.
        for i in range(4):
            angle = (i - 1.5) * 0.41
            d = X * s * sin(angle + 0.52) + Y * j * cos(angle + 0.52)
            p = foot + d * 0.064 - 0.029 * Z
            q = p + d * (0.096 - 0.011 * (i - 1.5) ** 2)
            hinge(f"Toe{label}.{i}", p, "Foot" + label)
            oval(
                p.lerp(q, 0.483),
                d * 0.08,
                Z.cross(d) * 0.039,
                Z * 0.046,
                hide,
                0,
                10,
                7,
            )
            for k in range(3):
                scute(
                    p.lerp(q, k * 0.34) + Z * 0.034, Z, d, 0.027, 1.413, 0.013, scale, 7
                )
            pipe(
                lambda t: q
                + d * 0.089 * t
                + Z * (0.014 * sin(pi * t) - 0.0614 * t * t),
                lambda t: 0.029 * (1 - 0.982 * t),
                lambda t, v: mix(stone, cream, t * 0.637),
                1,
                11,
                8,
            )
        legs[label] = (s, j, a, elbow, foot)
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Plaques of appeal")
mesh.from_pydata(points, [], faces)
mesh.update()
mesh.polygons.foreach_set("material_index", surfaces)
mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
attr = mesh.color_attributes.new(name="Patina", type="FLOAT_COLOR", domain="POINT")
attr.data.foreach_set("color", [x for col in colors for x in col])
for name, metal, rough in [
    ("Ochre", 0.036, 0.746),
    ("Tarnished brass", 0.663, 0.374),
    ("Vitreous", 0.116, 0.149),
]:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    paint = tree.nodes.new("ShaderNodeVertexColor")
    paint.layer_name = "Patina"
    tree.links.new(paint.outputs["Color"], shader.inputs["Base Color"])
    mesh.materials.append(mat)
obj = bpy.data.objects.new("Vellum Tortoise · Appeal Masons", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
uv = mesh.uv_layers.new(name="Measured vellum")
uv.data.foreach_set("uv", [x for loop in mesh.loops for x in coords[loop.vertex_index]])
mat = bpy.data.materials.new("Illuminated petition")
mat.use_nodes = True
tree = mat.node_tree
shader = tree.nodes.get("Principled BSDF")
shader.inputs["Roughness"].default_value = 0.712
painting = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/appeal_masons/vellum-tortoise-v1.png"
)
folio = tree.nodes.new("ShaderNodeTexImage")
folio.image = bpy.data.images.load(str(painting))
tree.links.new(folio.outputs["Color"], shader.inputs["Base Color"])
mesh.materials.append(mat)
counts = dict(Idle=124, Move=60, Attack=81, Hit=28, Victory=104, Yield=74)


def pose(name, t, phase, key, beat):
    f = t * counts[name]

    def pulse(action, a, b, c, d):
        return beat(action, *(i / counts[action] for i in (a, b, c, d)))

    search = pulse("Idle", 8, 29, 44, 61) - 0.746 * pulse("Idle", 67, 82, 98, 117)
    blink = pulse("Idle", 48, 51, 52, 56) + pulse("Idle", 96, 99, 101, 104)
    walk = name == "Move"
    gait = sin(phase) * walk
    rattle = pulse("Attack", 4, 11, 22, 29)
    draw = pulse("Attack", 6, 28, 31, 42)
    open_jaw = pulse("Attack", 29, 37, 39, 44)
    strike = pulse("Attack", 32, 44, 44, 62)
    check = pulse("Attack", 44, 52, 54, 65)
    settle = pulse("Attack", 59, 68, 69, 81)
    recoil = pulse("Hit", 0, 6, 7, 19)
    shudder = pulse("Hit", 6, 11, 17, 28)
    show = pulse("Victory", 3, 33, 68, 93)
    chant = pulse("Victory", 22, 39, 42, 54) + pulse("Victory", 54, 62, 65, 78)
    bow = pulse("Victory", 61, 82, 84, 102)
    hide = beat("Yield", 0.07, 0.746)
    sigh = pulse("Yield", 4, 17, 18, 37)
    faint = pulse("Yield", 44, 54, 56, 66)
    breath = sin(2 * phase) * (1 - hide) * (1 - strike)
    pitch = (
        0.013 * breath
        - 0.037 * walk * cos(phase * 2)
        - 0.069 * draw
        + 0.058 * strike
        - 0.076 * check
        + 0.057 * settle
        - 0.113 * recoil
        + 0.039 * shudder
        - 0.079 * show
        + 0.084 * bow
        + 0.064 * hide
    )
    turn = (
        0.041 * search
        + 0.063 * gait
        + 0.076 * draw
        - 0.072 * check
        + 0.13 * recoil
        - 0.036 * shudder
        + 0.146 * show * sin(phase)
        - 0.043 * hide
    )
    angle = (
        Q(Z, turn)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.065 * gait
            - 0.079 * draw
            + 0.066 * check
            + 0.123 * recoil
            - 0.034 * shudder
            + 0.073 * show * sin(phase)
            + 0.033 * hide,
        )
    )
    shift = V(
        (
            0.023 * search
            + 0.041 * gait
            - 0.032 * draw
            + 0.049 * check
            + 0.067 * recoil
            - 0.046 * show
            + 0.034 * hide,
            0.062 * draw
            - 0.239 * strike
            - 0.042 * check
            + 0.039 * settle
            + 0.069 * recoil
            - 0.043 * show
            + 0.029 * hide,
            0.009 * breath
            + 0.031 * walk * sin(2 * phase) ** 2
            - 0.063 * draw
            + 0.018 * strike
            - 0.031 * settle
            - 0.051 * recoil
            + 0.052 * show
            - 0.026 * bow
            - 0.082 * hide,
        )
    )
    key("Body", angle, shift)
    key(
        "Tail",
        Q(
            Z,
            0.181 * search
            + 0.332 * gait
            - 0.236 * draw
            + 0.219 * strike
            - 0.198 * check
            + 0.243 * shudder
            + 0.427 * show * sin(phase * 2)
            + 0.031 * faint,
        )
        @ Q(X, 0.122 * draw + 0.093 * strike + 0.114 * show + 0.059 * hide),
        Z * (0.066 * hide + 0.056 * recoil),
    )
    # Fold the first joint under the nuchal scute, then project the beak
    # as the front feet set. Keep overlap as the neck telescopes.
    neck = Q(
        Z,
        0.181 * search
        + 0.101 * gait
        - 0.136 * draw
        + 0.166 * check
        - 0.244 * recoil
        + 0.187 * show * sin(phase),
    ) @ Q(
        X,
        0.033 * breath
        + 0.249 * draw
        - 0.139 * strike
        + 0.107 * check
        + 0.247 * recoil
        - 0.131 * show
        + 0.16 * bow
        + 0.153 * hide,
    )
    nape_q = Q(
        X, 0.119 * draw + 0.073 * strike + 0.11 * shudder - 0.174 * chant + 0.105 * hide
    ) @ Q(Z, 0.104 * search + 0.113 * recoil)
    look = Q(
        Z,
        0.157 * search
        - 0.124 * draw
        - 0.067 * check
        + 0.204 * shudder
        + 0.12 * show * sin(phase)
        + 0.187 * hide,
    ) @ Q(
        X,
        0.03 * breath
        - 0.12 * draw
        - 0.102 * open_jaw
        + 0.121 * strike
        - 0.118 * recoil
        + 0.117 * chant
        + 0.069 * bow
        + 0.131 * hide,
    )
    ad = V(
        (
            0,
            0.133 * draw - 0.096 * strike + 0.135 * recoil + 0.212 * hide,
            -0.049 * draw + 0.014 * strike - 0.062 * recoil + 0.065 * hide,
        )
    )
    slide = Y * (0.039 * draw - 0.072 * strike + 0.052 * recoil + 0.091 * hide)
    key("Neck", neck, ad)
    key("Nape", nape_q, slide)
    key("Head", look)
    key("Beak")
    key(
        "Jaw",
        Q(
            X,
            0.037 * abs(breath)
            + 0.514 * open_jaw
            + 0.083 * check
            + 0.189 * shudder
            + 0.267 * chant
            + 0.136 * sigh,
        ),
    )
    for s in (-1, 1):
        key(
            "Lid." + str(s),
            Q(
                V((s * 0.487, 0.843, 0)).normalized(),
                1.378 * s * (blink + recoil + 0.347 * draw + hide),
            ),
        )
    for label, a, axis, line, row in petitions:
        drift = sin(phase * 2 + a * 3 + row * pi / 2)
        loud = label == ".1.0"
        loose = rattle * (0.51 + 0.49 * cos((f - 11) * 1.414)) if loud else 0
        wave = show * (0.5 + 0.5 * cos(phase * 3 - 2 * a - row)) + 0.321 * open_jaw
        bounce = (check + shudder) * (0.5 + 0.5 * cos(f * 0.913 + a))
        # Rotate about the local hinge at the upper border of each leaf.
        key(
            "Plaque" + label,
            Q(
                axis,
                -(
                    0.011 * drift
                    + 0.324 * loose
                    + 0.091 * wave
                    + 0.064 * bounce
                    - 0.047 * hide
                ),
            ),
        )
        key(
            "Leaf" + label,
            Q(
                line,
                -(
                    0.029 * drift
                    + 0.111 * loose
                    + 0.183 * wave
                    + 0.127 * bounce
                    + 0.074 * strike
                    + 0.067 * faint
                ),
            ),
        )
    for label, (s, j, a, e, w) in legs.items():
        cycle = (t + 0.25 * ((0 if j < 0 else 1) + (2 if s > 0 else 0))) % 1
        gait_lift = walk * max(0, sin(tau * cycle * 2)) ** 2 if cycle < 0.5 else 0
        # Sequential contacts, diagonal pairs offset during the shove.
        start = (32 if j < 0 else 22) + (2 if s > 0 else 0)
        end = (65 if j < 0 else 54) + (2 if s > 0 else 0)
        advance = pulse("Attack", start, start + 8, end - 9, end)
        up = pulse("Attack", start, start + 3, start + 4, start + 8) + pulse(
            "Attack", end - 9, end - 5, end - 4, end
        )
        lift = 0.119 * gait_lift + 0.119 * up
        travel = (
            0.091 * cos(tau * cycle * 2)
            if cycle < 0.5
            else -0.091 * cos((cycle - 0.5) * tau * 2)
        ) * walk
        goal = w + V((s * 0.32 * lift, travel - 0.183 * advance, lift))
        hip = body + shift + angle @ (a - body)
        axis = goal - hip
        d = axis.normalized()
        arm = e - a
        shin = w - e
        diff = d * max(0, axis.length - arm.length - shin.length + 0.002)
        axis -= diff
        pole = Z * 0.727 + X * s * 0.699 - Y * j * 0.254
        pole = (pole - d * d.dot(pole)).normalized()
        reach = (arm.length_squared - shin.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        k = d * reach + pole * max(0, arm.length_squared - reach**2) ** 0.5
        upper = arm.rotation_difference(k)
        lower = shin.rotation_difference(axis - k)
        key("Arm" + label, angle.inverted() @ upper, angle.inverted() @ diff)
        key("Shin" + label, upper.inverted() @ lower)
        key(
            "Foot" + label,
            lower.inverted() @ Q(X, -j * lift * 0.968) @ Q(Z, s * lift * 0.784),
        )
        for i in range(4):
            key(
                f"Toe{label}.{i}",
                Q(X, -j * 0.94 * lift) @ Q(Z, s * j * (i - 1.5) * 0.956 * lift),
            )


bake(rig, tuple(counts.values()), pose)
