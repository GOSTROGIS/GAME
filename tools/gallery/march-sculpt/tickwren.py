"""Tick Wren, Ash Clockmakers. Blender -- <catalog original.glb> <model.glb>."""

import sys, bpy, hashlib, random
from math import pi, tau, sin, cos, exp, atan2
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source = Path(sys.argv[sys.argv.index("--") + 1])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "20fbfca23c6140a5a7d70b1106c99e42f1ad7a2d9b965dc305c177a01aaef5ff"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
# Preserve the winding key, paired pinions and three-segment leg idea.
# The six talons and distal toes in the legacy stage were loose objects.
old = bpy.data.objects["geometry_0"].find_armature()
assert all(n in old.data.bones for n in ("key", "wing.near", "wing.far", "leg.2.3"))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Tick Wren"
joints = rig.data.edit_bones
joints.remove(joints[0])
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(4882)
rand = rng.uniform


def hinge(n, p, parent="Breast", axis=Z):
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


def shell(n, m, fn, c, surf=0, flip=False, noise=0.1):
    start = len(points)
    for i in range(m + 1):
        for j in range(n + 1):
            u, v = i / m, j / n
            p = fn(u, v)
            tint = c(u, v) if callable(c) else c
            colors.append((*shade(tint, rand(1 - noise, 1 + noise)), 1))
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


def ramp(p, q, t, n, r, c):
    # Short curved feather with one raised central ridge, waxy brighter tip.
    x = (q - p).cross(n).normalized()

    def arc(u):
        return p + (q - p) * u + t * sin(pi * u)

    def shade_barb(u, v):
        k = 1 - 0.29 * sin(pi * u) + 0.31 * u**3 + 0.17 * cos(v * tau)
        return shade(c, k)

    shell(
        7,
        6,
        lambda u, v: arc(u)
        + r
        * max(0, sin(pi * u)) ** 0.56
        * (x * cos(v * tau) + n * (0.31 * sin(v * tau) - 0.32 * cos(v * tau) ** 2)),
        shade_barb,
        flip=x.cross(n).dot(q - p) < 0,
        noise=0.26,
    )


def disk(p, axis, r, depth, c):
    a = axis.orthogonal().normalized()
    b = axis.cross(a)
    steps = [(0, -1), (0.87, -1), (1, -0.72), (1, 0.72), (0.87, 1), (0, 1)]

    def face(u, v):
        scale, h = steps[round(u * 5)]
        return p + axis * depth * h + (a * cos(tau * v) + b * sin(tau * v)) * scale * r

    shell(28, 5, face, lambda u, v: shade(c, 1.23 if u in (0.2, 0.8) else 0.93), 1)


def bolt(p, axis, r):
    disk(p, axis, r, r * 0.39, brass)
    v = axis.orthogonal().normalized() * r * 0.65
    u = p + axis * (0.385 * r)
    rod(u - v, u + v, r * 0.102, soot, 1, 2, 6)


soot = (0.022, 0.012, 0.009)
bark = (0.068, 0.038, 0.022)
quill = (0.149, 0.089, 0.047)
cream = (0.62, 0.447, 0.312)
ivory = (0.924, 0.723, 0.547)
brass = (0.62, 0.308, 0.101)
edge = (0.901, 0.48, 0.142)
copper = (0.47, 0.14, 0.043)
umber = (0.189, 0.063, 0.022)
oxide = (0.083, 0.113, 0.084)
body = V((0, 0.006, 0.482))
throat = V((0, -0.165, 0.625))
head = V((0, -0.223, 0.733))
tip = V((0, -0.552, 0.831))
hinge("Breast", body, None)


# Layer buff covert feathers from throat to vent, dark bars at the shoulders.
def coat(p, rx, ry, rz, tint, count, rows, tuft):
    def sample(a, h):
        v = V((sin(a) * cos(h), -cos(a) * cos(h), sin(h)))
        return (
            p + V((v.x * rx, v.y * ry, v.z * rz)),
            V((v.x / rx, v.y / ry, v.z / rz)).normalized(),
        )

    oval(
        p,
        X * rx,
        Y * ry,
        Z * rz,
        lambda u, v: tint(tau * v + pi / 2, pi * (u - 0.5)),
        0,
        40,
        22,
    )
    for i in range(rows):
        h0 = (i + 0.5) * 2.71 / rows - 1.25
        cols = round(count * cos(h0))
        for j in range(cols):
            a = tau * ((j + 0.39 * (i % 2) + rand(-0.15, 0.15)) / cols - 0.5)
            h = h0 + rand(-0.05, 0.05)
            start, n = sample(a, h)
            t = Y - (0.988 - 1.63 * sin(h)) * Z
            d = (t - n * t.dot(n)).normalized()
            length = rand(0.81, 1.31) * tuft
            c = shade(tint(a, h), rand(0.47, 1.54))
            ramp(
                start - length * (d * 0.40 + n * 0.223),
                start + length * (d * 0.793 + n * 0.065),
                n * 0.076 * length,
                n,
                length * rand(0.163, 0.239),
                c,
            )
            # Split tips break the scallop outline at the sides of the face.
            side = n.cross(d)
            start += n * length * 0.087
            for sign in (-1, 1):

                def tuft_line(u):
                    return start + length * (
                        d * (0.17 + 0.687 * u)
                        + side * (sign * 0.103 * u)
                        + n * (0.084 * sin(pi * u) - 0.073 * (1 - u))
                    )

                pipe(
                    tuft_line,
                    lambda u: length * 0.028 * (1 - u),
                    shade(c, 1.279 if sign > 0 else 0.812),
                    0,
                    4,
                    4,
                )
            if j % 3 == 0:
                rod(
                    start + length * 0.053 * n,
                    start + length * (0.704 * d + 0.057 * n),
                    lambda u: 0.017 * length * (1 - u),
                    shade(c, 1.58),
                    0,
                    3,
                    5,
                )


def down(a, h):
    return mix(
        (0.039, 0.022, 0.015),
        cream,
        max(0, min(1, (cos(a) * 0.69 - sin(h) * 0.43 - 0.207) * 1.45)),
    )


coat(body, 0.222, 0.344, 0.252, down, 30, 12, 0.108)
oval(throat, 0.168 * X, 0.183 * Y, 0.187 * Z, bark, 0, 25, 16)
for i in range(5):
    for j in range(13):
        a = (j - 6) * 0.224 + 0.094 * (i % 2)
        n = V((sin(a), -cos(a), 0))
        p = throat + n * (0.167 + 0.014 * cos(i * 0.54)) + Z * (0.093 - i * 0.029)
        ramp(
            p - 0.028 * n,
            p + n * 0.016 - Z * rand(0.082, 0.122) + Y * 0.012,
            n * 0.018,
            n,
            0.022,
            shade(mix(cream, bark, abs(a * 0.54) ** 1.25), rand(0.65, 1.38)),
        )
hinge("Head", throat)


def face(a, h):
    k = abs((a + pi) % tau - pi)
    return mix(
        (0.033, 0.018, 0.009), cream, max(0, min(1, (-h + 0.25 - k * 0.388) * 2.47))
    )


coat(head, 0.16, 0.172, 0.15, face, 24, 10, 0.075)
root = V((0, -0.359, 0.756))
for upper in (1, -1):
    bind("Head")
    if upper < 0:
        hinge("Mandible", root, "Head", X)

    def bill(u, v):
        a = tau * v
        return (
            root.lerp(tip, u)
            + X * (0.042 * (1 - u) ** 0.77 * cos(a))
            + Z
            * upper
            * ((1 - u) ** 0.74 * (0.012 + 0.019 * sin(a)) + 0.009 * sin(u * pi))
        )

    shell(
        20,
        17,
        bill,
        lambda u, v: mix(bark, quill, u + 0.18 * sin(tau * v)),
        1,
        upper < 0,
    )
    for s in (1, -1):
        pipe(
            lambda u: root.lerp(tip, u)
            + (1 - u * 0.998) ** 0.8 * (s * X * 0.036 + Z * upper * 0.008),
            lambda u: 0.0041 * (1 - u),
            quill,
            1,
            12,
            6,
        )
hinge("Beak", tip, "Head")
for s in (1, -1):
    bind("Head")
    oval(
        root + V((0.029 * s, -0.047, 0.029)),
        X * 0.006,
        Y * 0.016,
        Z * 0.006,
        soot,
        0,
        11,
        6,
    )
    normal = V((s * 0.764, -0.628, 0.135)).normalized()
    p = head + V((s * 0.122, -0.092, 0.019))
    tangent = V((s * 0.628, 0.764, 0)).normalized()
    up = tangent.cross(normal) * (-s)
    # Layered eye cup with an amber limbus under a black vitreous dome.
    oval(p, 0.047 * tangent, 0.045 * up, 0.026 * normal, soot, 0, 26, 15)
    ring(p + 0.011 * normal, 0.039 * tangent, 0.036 * up, 0.0043, quill)
    ring(p + 0.018 * normal, 0.033 * tangent, 0.032 * up, 0.0039, bark)
    oval(
        p + 0.013 * normal,
        0.033 * tangent,
        0.032 * up,
        0.025 * normal,
        (0.006, 0.003, 0.002),
        2,
        27,
        15,
    )
    ring(p + 0.028 * normal, 0.025 * tangent, 0.024 * up, 0.0018, umber)
    bead(
        p + 0.0347 * normal + 0.012 * up - 0.008 * tangent, 0.0054, (1, 0.961, 0.889), 2
    )
    bead(p + 0.036 * normal + 0.011 * tangent - 0.005 * up, 0.0023, cream, 2)
    for j in range(10):
        h = j / 9
        a = 0.354 + 1.473 * h
        n = V((sin(a) * s, -cos(a), 0.363)).normalized()
        v = V((cos(a) * s, sin(a), -0.278 * h + 0.072))
        q = head + n * 0.159 + Z * (0.006 + 0.013 * sin(pi * h) - 0.028 * h * h)
        ramp(
            q - 0.014 * n - 0.035 * v,
            q + 0.043 * v - 0.006 * Z,
            n * 0.012,
            n,
            0.006 + 0.007 * sin(pi * h),
            shade(cream, rand(0.54, 1.08)),
        )
        for k in (-1, 1):
            rod(
                q + n * 0.008 + Z * k * 0.007,
                q + v * 0.063 + n * 0.007 - Z * (0.011 + k * 0.004),
                lambda u: 0.0028 * (1 - u),
                shade(cream, rand(0.78, 1.23)),
                0,
                3,
                4,
            )
    # Sliding upper lid travels from under the ivory eyebrow.
    hinge("Lid." + str(s), p, "Head", tangent)

    def lid(u, v):
        a = (v - 0.5) * pi
        h = 0.985 + u * 1.367
        return (
            p
            + 0.035 * tangent * sin(a)
            + 0.041 * cos(a) * (cos(h) * normal + sin(h) * up)
        )

    shell(19, 8, lid, bark, 0, s < 0)
bind("Breast")
# Cuirass, socket and spring barrel. The key actually passes through
# the slotted breast rosette, so both bows can turn clear of the bib.
hub = V((0, -0.342, 0.492))
oval(hub + 0.02 * Y, 0.147 * X, 0.04 * Y, 0.136 * Z, umber, 1, 32, 14)
disk(hub, -Y, 0.096, 0.029, brass)
ring(hub - 0.03 * Y, 0.078 * X, 0.078 * Z, 0.007, edge)
disk(hub - 0.024 * Y, -Y, 0.055, 0.024, soot)
for i in range(12):
    a = tau * i / 12
    ray = X * cos(a) + Z * sin(a)
    bolt(hub + ray * 0.083 - Y * 0.032, -Y, 0.006)
    p = hub + ray * 0.122 + Y * 0.001
    q = hub + ray * 0.082 - Y * 0.015
    rod(p, q, lambda t: 0.012 * sin(t * pi) ** 0.5, brass, 1, 9)
    bolt(p, -Y, 0.008)
hinge("Key", hub, "Breast", -Y)
stem = hub - 0.137 * Y
rod(hub, stem, 0.0222, brass, 1, 11, 20)
pipe(
    lambda u: hub
    - 0.029 * Y
    - 0.092 * u * Y
    + 0.022 * (X * cos(39 * u) + Z * sin(39 * u)),
    0.0049,
    umber,
    1,
    96,
    7,
)
disk(stem, -Y, 0.031, 0.017, brass)
for s in (-1, 1):
    h = stem + s * 0.049 * Z
    ring(h, 0.046 * X, 0.045 * Z, 0.014, brass, 38, 10)
    for j in (-1, 1):
        ring(h + Y * j * 0.011, 0.045 * X, 0.045 * Z, 0.0028, edge, 32, 6)
bolt(stem - 0.016 * Y, -Y, 0.016)


# The pinion is a broad cambered plate, with contrasting folded sides
# and veining. Its rib is visible from both sides of the wing.
def feather(p, q, normal, w, bend, mat, metal):
    along = q - p
    side = along.cross(normal).normalized()
    n = side.cross(along).normalized()

    def path(u):
        return p + u * along + bend * sin(pi * u)

    def skin(u, v):
        r = w * max(0.0001, sin(pi * (u**1.59))) ** 0.52
        a = tau * v
        return path(u) + r * (
            side * cos(a) + n * (0.144 * sin(a) - 0.393 * abs(cos(a)))
        )

    def tint(u, v):
        k = abs(cos(tau * v))
        base = shade(mat, 0.81 + 0.422 * u + 0.48 * (k < 0.17))
        if metal:
            base = mix(
                base,
                oxide,
                max(
                    0, min(1, (sin(17 * u + 6 * v) + cos(8 * u + 3 * v) - 0.99) * 0.71)
                ),
            )
            return mix(base, brass, 0.482 * k**6)
        return shade(base, 1 + 0.36 * (sin(21 * u - 1.1 * k) > 0.54))

    shell(10, 14, skin, tint, int(metal), True, 0.28)
    for j in (-1, 1) if metal else (1,):
        pipe(
            lambda u: path(u)
            + n
            * j
            * w
            * 0.144
            * max(0.00001, sin(pi * max(0.00001, u) ** 1.59)) ** 0.52,
            lambda u: (1 - 0.88 * u) * w * 0.084,
            brass if metal else quill,
            int(metal),
            12,
            5,
        )
    if metal:
        for k in range(1, 5):
            for j in (-1, 1):
                h = k * 0.153
                pipe(
                    lambda t: skin(h + t * 0.186, 0.25 + j * 0.206 * t),
                    lambda t: 0.0012 * (1 - 0.68 * t),
                    shade(brass, 0.69),
                    1,
                    4,
                    4,
                )


hinge("Tail", V((0, 0.231, 0.477)))
for i in range(-5, 6):
    j = i / 5
    feather(
        V((0.076 * j, 0.214, 0.417)),
        V((0.154 * j, 0.694 - 0.112 * j * j, 0.687 - 0.119 * j * j)),
        Z,
        0.052,
        Z * -0.028,
        shade(bark, rand(0.78, 1.74)),
        False,
    )
for s in (-1, 1):
    h = str(s)
    a = V((s * 0.161, -0.085, 0.584))
    elbow = V((s * 0.339, -0.066, 0.661))
    wrist = V((s * 0.468, -0.073, 0.798))
    n = V((s * 0.411, -0.897, 0.118)).normalized()
    hinge("Wing." + h, a)
    oval(
        a + V((0.033 * s, 0.144, -0.05)),
        X * 0.052,
        Y * 0.231,
        Z * 0.113,
        bark,
        0,
        25,
        14,
    )
    for j in range(11):
        v = j / 10
        feather(
            a + V((s * 0.016, -0.017, -v * 0.023)),
            V(
                (
                    s * (0.236 + 0.031 * sin(pi * v)),
                    0.464 - 0.156 * v,
                    0.336 + v * 0.187,
                )
            ),
            s * X,
            0.047,
            V((0.045 * s, 0.035, 0)),
            shade(bark, rand(0.61, 1.35)),
            False,
        )
    for j in (-1, 1):
        p = a + n * j * 0.035
        q = elbow + n * j * 0.035
        rod(p, q, lambda t: 0.015 + 0.013 * cos(pi * t) ** 4, brass, 1, 10, 10)
        bolt(p + n * j * 0.016, n * j, 0.022)
    rod(a - n * 0.068, a + n * 0.068, 0.021, umber)
    hinge("Link." + h, elbow, "Wing." + h)
    crank = elbow + V((s * 0.101, 0.026, -0.014))
    for j in (-1, 1):
        for p, q in ((elbow, crank), (elbow, wrist), (crank, wrist)):
            rod(
                p + n * j * 0.032,
                q + n * j * 0.032,
                0.01 if p == crank or q == crank else 0.018,
                brass,
            )
        bolt(crank + n * j * 0.037, j * n, 0.014)
        bolt(elbow + n * j * 0.053, j * n, 0.017)
    rod(elbow - n * 0.055, elbow + n * 0.055, 0.024, umber)
    rod(crank - n * 0.037, crank + n * 0.037, 0.012, umber)
    hinge("Pinion." + h, wrist, "Link." + h)
    for i in range(12):
        t = i / 11
        angle = 0.517 - t * 2.069
        radius = 0.554 - 0.236 * t
        d = V((s * radius * cos(angle), 0.229 - 0.174 * t, radius * sin(angle)))
        feather(
            wrist + n * (0.0019 * i),
            wrist + d + n * (0.0019 * i),
            n,
            0.062 - 0.018 * t,
            -Z * 0.018,
            shade(copper, rand(0.65, 1.24)),
            True,
        )
    axis = V((s, 0, 0))
    gear = V((0.116 * s, 0.051, 0.061)) + wrist
    for j in (-1, 1):
        g = gear + j * 0.039 * n
        ring(g, axis * 0.125, Z * 0.125, 0.009, brass, 48)
        ring(g, axis * 0.051, Z * 0.051, 0.0085, brass, 28)
        for i in range(14):

            def spoke(a):
                return axis * cos(a) + Z * sin(a)

            d = spoke(tau * i / 14)
            if i % 2 == 0:
                rod(g + d * 0.05, g + d * 0.124, 0.007, brass, 1, 3, 7)
            rod(
                g + d * 0.12,
                g + d * 0.151,
                lambda t: 0.011 * (1 - 0.84 * t),
                brass,
                1,
                3,
                6,
            )
        pipe(
            lambda u: wrist
            + n * j * 0.047
            + axis * 0.448 * u
            + Y * 0.193 * u
            + Z * (0.241 * u + 0.037 * sin(pi * u)),
            lambda u: 0.017 * (1 - 0.731 * u),
            brass,
            1,
            20,
            9,
        )
        bolt(g + j * n * 0.004, j * n, 0.023)
        disk(wrist + 0.051 * j * n, j * n, 0.037, 0.012, umber)
        bolt(wrist + j * n * 0.065, j * n, 0.023)
    rod(wrist - n * 0.054, wrist + n * 0.054, 0.026, brass)
    rod(gear - n * 0.041, gear + n * 0.041, 0.023, brass)
    hinge("Flywheel." + h, gear, "Pinion." + h, n)
    for j in (-1, 1):
        disk(gear + n * 0.035 * j, n * j, 0.035, 0.007, umber)
        for i in range(3):
            d = axis * cos(i * tau / 3) + Z * sin(i * tau / 3)
            bead(gear + n * j * 0.045 + d * 0.026, 0.005, edge, 1)
legs = {}
for s in (-1, 1):
    h = str(s)
    a = V((0.108 * s, -0.032, 0.357))
    k = V((0.149 * s, 0.109, 0.177))
    foot = V((0.163 * s, -0.072, 0.032))
    legs[s] = (a, k, foot)
    hinge("Thigh." + h, a)
    rod(a, k, lambda u: 0.082 - 0.061 * u, bark, 0, 13, 17)
    for i in range(12):
        n = X * cos(tau * i / 12) + Y * sin(tau * i / 12)
        ramp(
            a + 0.044 * n,
            k + Z * 0.016 + 0.024 * n,
            0.019 * n,
            n,
            0.026,
            shade(quill, rand(0.39, 0.89)),
        )
    hinge("Shin." + h, k, "Thigh." + h)
    bead(k, 0.026, bark, 1, 14)
    rod(k, foot, lambda u: 0.012 + 0.009 * cos(u * pi) ** 6, bark, 1, 12, 13)
    axis = (foot - k).normalized()
    for i in range(13):
        t = 0.086 + 0.065 * i
        disk(
            k.lerp(foot, t),
            axis,
            0.013 + 0.007 * cos(pi * t) ** 6,
            0.006,
            shade(quill, rand(0.41, 0.87)),
        )
    hinge("Foot." + h, foot, "Shin." + h)
    oval(foot, 0.025 * X, 0.033 * Y, 0.022 * Z, bark, 1, 15, 8)
    for j in (-1, 0, 1, 2):
        d = (
            V((s * sin(j * 0.539), -cos(j * 0.539), 0))
            if j != 2
            else V((-0.12 * s, 0.993, 0))
        )
        length = [0.167, 0.131, 0.095, 0.123][j]
        toe = foot + 0.011 * d
        hinge(f"Toe.{s}.{j}", toe, "Foot." + h)

        def path(t):
            return toe + d * t * length + Z * (-0.019 * sin(pi * t) - 0.004 * t)

        rod_tip = path(1)
        pipe(path, lambda t: 0.011 - 0.003 * t, bark, 1, 14, 9)
        for i in range(8):
            t = 0.062 + i * 0.124
            bead(
                path(t),
                (0.0111 - 0.003 * t) * (1 + 0.078 * sin(32 * t)),
                shade(quill, rand(0.41, 0.82)),
                1,
                8,
            )
        pipe(
            lambda t: rod_tip
            + 0.049 * t * d
            + Z * (0.013 * sin(pi * t) - 0.0277 * t * t),
            lambda t: 0.0091 * (1 - 0.99 * t),
            soot,
            1,
            12,
            8,
        )
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Gilt vanes and freckled down")
mesh.from_pydata(points, [], faces)
mesh.update()
mesh.polygons.foreach_set("material_index", surfaces)
mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
attr = mesh.color_attributes.new(name="Patina", type="FLOAT_COLOR", domain="POINT")
attr.data.foreach_set("color", [x for col in colors for x in col])
for name, metal, rough in [
    ("Blackthorn", 0.036, 0.746),
    ("Fire copper", 0.663, 0.374),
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
obj = bpy.data.objects.new("Tick Wren · Ash Clockmakers", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = dict(Idle=84, Move=28, Attack=51, Hit=18, Victory=77, Yield=54)


def pose(name, t, phase, key, beat):
    f = t * counts[name]

    def pulse(action, a, b, c, d):
        rate = counts[action]
        return beat(action, a / rate, b / rate, c / rate, d / rate)

    turn = pulse("Idle", 7, 13, 21, 25) - 0.68 * pulse("Idle", 34, 38, 53, 58)
    wink = pulse("Idle", 22, 24, 25, 27) + pulse("Idle", 64, 65, 66, 68)
    moving = name == "Move"
    run = sin(phase) * moving
    bob = sin(phase * 2) ** 2 * moving
    # Double ratchet, spring release, diving strike and two braking beats.
    wind = pulse("Attack", 0, 11, 12, 19)
    flight = pulse("Attack", 12, 19, 35, 43)
    peak = pulse("Attack", 13, 19, 19, 27)
    stab = pulse("Attack", 19, 27, 27, 37)
    brake = pulse("Attack", 27, 33, 34, 42)
    land = pulse("Attack", 40, 44, 44, 51)
    recoil = pulse("Hit", 0, 4, 5, 13)
    rebound = pulse("Hit", 6, 12, 12, 18)
    sing = pulse("Victory", 4, 19, 54, 71)
    trill = sing * sin(10 * phase)
    bow = pulse("Victory", 53, 64, 65, 77)
    ebb = pulse("Yield", 4, 13, 14, 25)
    rest = beat("Yield", 0.312, 0.814)
    twitch = pulse("Yield", 37, 40, 40, 47)
    breath = 0.014 * sin(2 * phase) * (1 - rest) * (1 - flight)
    pitch = (
        breath
        + 0.12 * bob
        + 0.17 * wind
        - 0.215 * peak
        + 0.391 * stab
        - 0.332 * brake
        + 0.139 * land
        - 0.28 * recoil
        + 0.21 * rebound
        - 0.196 * sing
        + 0.306 * bow
        - 0.096 * ebb
        + 0.167 * rest
    )
    bank = (
        0.043 * run
        + 0.062 * turn
        - 0.071 * wind
        + 0.218 * peak
        - 0.174 * brake
        - 0.276 * recoil
        + 0.047 * trill
        + 0.109 * rest
    )
    q = Q(Y, bank) @ Q(X, pitch)
    hq = (
        Q(
            Z,
            0.712 * turn
            + 0.116 * run
            - 0.357 * peak
            + 0.511 * brake
            + 0.247 * recoil
            + 0.286 * sing * sin(phase * 2)
            - 0.378 * rest,
        )
        @ Q(
            X,
            -0.056 * turn
            - 0.127 * wind
            + 0.059 * stab
            + 0.24 * peak
            - 0.11 * brake
            + 0.26 * recoil
            - 0.213 * sing
            + 0.058 * trill
            + 0.393 * rest
            + 0.083 * twitch,
        )
        @ Q(Y, -0.37 * turn - 0.12 * recoil + 0.173 * rest)
    )
    shift = (
        X * (0.026 * run + 0.03 * turn + 0.097 * peak - 0.137 * brake + 0.037 * recoil)
        + Y
        * (
            0.063 * wind
            - 0.174 * peak
            - 0.173 * brake
            + 0.064 * recoil
            - 0.042 * bow
            + 0.039 * rest
        )
        + Z
        * (
            breath
            - 0.047 * bob
            - 0.076 * wind
            + 0.171 * flight
            + 0.381 * peak
            + 0.231 * brake
            - 0.086 * land
            - 0.043 * recoil
            - 0.059 * rebound
            + 0.041 * sing
            - 0.046 * bow
            - 0.125 * rest
            + 0.018 * twitch
        )
    )
    if stab:
        reach = body + q @ (throat - body + hq @ (tip - throat))
        shift.y -= stab * (1.373 + reach.y)
    key("Breast", q, shift)
    key("Head", hq)
    key("Beak")
    key(
        "Mandible",
        Q(
            X,
            0.079 * abs(turn)
            + 0.143 * wind
            + 0.177 * peak
            + 0.11 * recoil
            + 0.184 * sing
            + 0.145 * trill
            + 0.133 * ebb,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.085 * sin(phase)
            - 0.184 * wind
            + 0.26 * peak
            - 0.11 * stab
            + 0.262 * brake
            + 0.155 * recoil
            + 0.132 * sing
            + 0.201 * rest,
        )
        @ Q(
            Z,
            0.183 * turn
            - 0.189 * run
            + 0.234 * peak
            - 0.393 * brake
            + 0.22 * recoil
            + 0.137 * trill,
        ),
    )
    ticks = sum(beat(name, i / 8, (i + 0.31) / 8) for i in range(8))
    ratchet = sum(pulse("Attack", i, i + 3, 15 + i, 23 + i) for i in (0, 4, 8))
    clicks = (
        -(tau / 8) * ticks
        if name in ("Idle", "Move", "Victory")
        else 0.231 * sin(phase * 2)
    )
    spin = (
        clicks
        + 2.089 * ratchet
        - 1.083 * recoil
        + 1.961 * ebb
        - 3.512 * rest
        + 0.174 * twitch
    )
    key("Key", Q(-Y, spin))
    for s, (a, k, foot) in legs.items():
        h = str(s)
        key(
            "Lid." + h,
            Q(
                V((s * 0.628, 0.764, 0)).normalized(),
                s * (1.367 * (wink + recoil + rest) + 0.234 * sing),
            ),
        )
        flap = (
            0.058 * sin(3 * phase)
            + 0.19 * run
            + 0.247 * wind
            - 0.417 * land
            - 0.149 * bow
        )
        if name == "Attack":
            flap += (
                0.601 * flight * cos((f - 18) * pi / 5) - 0.233 * stab + 0.173 * brake
            )
        flap += (
            0.537 * sing * sin(5 * phase)
            - 0.32 * recoil * s
            - 0.247 * rebound
            + 0.216 * ebb
            - 0.598 * rest
            + 0.137 * twitch * s
        )
        fold = (
            0.143 * turn
            + 0.165 * wind
            + 0.135 * run
            + 0.389 * stab
            - 0.119 * brake
            + 0.187 * recoil
            + 0.679 * rest
        )
        key("Wing." + h, Q(Z, s * 0.529 * fold) @ Q(Y, -s * 0.548 * flap))
        key(
            "Link." + h,
            Q(Y, -s * (0.336 * flap - 0.24 * wind + 0.21 * peak))
            @ Q(Z, s * 0.263 * fold),
        )
        key(
            "Pinion." + h,
            Q(Z, s * (0.223 * fold + 0.293 * stab))
            @ Q(
                Y,
                -s
                * (
                    0.354 * flap
                    - 0.311 * wind
                    + 0.113 * sing
                    - 0.342 * rest
                    + 0.143 * recoil
                ),
            )
            @ Q(X, 0.159 * flap - 0.314 * stab),
        )
        key(
            "Flywheel." + h,
            Q(V((s * 0.411, -0.897, 0.118)).normalized(), s * (-spin + flap)),
        )
        # Lock the foot pads on takeoff and touchdown. Aim the hocks
        # backwards as the legs retract, curl opposing digits separately.
        lift = max(0, s * run)
        goal = foot + V(
            (
                s * (0.031 * lift - 0.049 * flight),
                0.092 * s * cos(phase) * moving,
                0.086 * lift,
            )
        )
        hip = body + shift + q @ (a - body)
        goal = goal.lerp(hip + V((s * 0.054, 0.216, -0.18)), flight)
        arm = k - a
        shin = foot - k
        axis = goal - hip
        unit = axis.normalized()
        offset = unit * max(0, axis.length - arm.length - shin.length + 0.002)
        axis -= offset
        pole = Y + 0.134 * s * X
        pole = (pole - unit * unit.dot(pole)).normalized()
        reach = (arm.length_squared - shin.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        knee = unit * reach + pole * max(0, arm.length_squared - reach * reach) ** 0.5
        upper = arm.rotation_difference(knee)
        lower = shin.rotation_difference(axis - knee)
        key("Thigh." + h, q.inverted() @ upper, q.inverted() @ offset)
        key("Shin." + h, upper.inverted() @ lower)
        key("Foot." + h, lower.inverted() @ Q(X, 0.138 * lift + 0.851 * flight**2))
        for j in (-1, 0, 1, 2):
            curl = (0.177 * lift + 0.479 * flight**2) * (1 if j != 2 else -1)
            key(
                f"Toe.{s}.{j}",
                Q(X, curl)
                @ Q(Z, -s * (j if j != 2 else 0) * (0.157 * lift + 0.291 * flight)),
            )


bake(rig, tuple(counts.values()), pose)
