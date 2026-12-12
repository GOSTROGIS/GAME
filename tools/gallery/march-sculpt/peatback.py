"""Peatback Groundling. Run on the restored Enemy stage in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Peatback Groundling"]
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 48900
rng = random.Random(1731)
b = portrait(rig)
front = paint("Fen layer", src.parent / "march-concepts/peatback_groundling.webp")
back = paint(
    "Rootbound peat", src.parent / "march-back-paintings/peatback_groundling-rear.webp"
)


def tube(fn, r, m, n=18):
    b.tube("Cord", fn, r if callable(r) else lambda t: r, m, n)


def ring(p, x, y, r, m, n=32):
    tube(lambda u: p + x * cos(tau * u) + y * sin(tau * u), r, m, n)


def orb(p, r, m, n=16, axes=(X, Y, Z)):
    x, y, z = axes
    return b.grid(
        "Volume",
        lambda t, u: p
        + sin(pi * u) * (x * r[0] * cos(tau * t) + y * r[1] * sin(tau * t))
        + z * r[2] * cos(pi * u),
        n,
        n // 2,
        m,
    )


def cloth(name, fn, n, k, m, pixel):
    obj = b.grid(name, fn, n, k, m)

    def tex(i):
        x, y = pixel((i % (n + 1)) / n, (i // (n + 1)) / k)
        return (x / 627, 1 - y / 627)

    uv(obj, tex)
    return obj


for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
dark = material("Umber", (0.036, 0.022, 0.016))
ink = material("Pupil", (0.004, 0.003, 0.002))

glint = material("Sky reflection", (0.95, 0.93, 0.873))
horn = material("Mottled horn", (0.232, 0.164, 0.102))


def section(rows, t):
    n = len(rows) - 1
    i = max(0, min(n - 1, int(t * n)))
    a, p, q, c = [rows[max(0, min(n, h))] for h in (i - 1, i, i + 1, i + 2)]
    w = t * n - i
    return [
        y
        + 0.5
        * w
        * (z - x + w * (2 * x - 5 * y + 4 * z - h + w * (3 * y - x - 3 * z + h)))
        for x, y, z, h in zip(a, p, q, c)
    ]


def shaped(rows, u, v):
    y, z, width, height = section(rows, v)
    a = u * tau
    return V((sin(a) * width, y, cos(a) * height + z))


for m in (front, back):
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.743
    shader.inputs["Specular IOR Level"].default_value = 0.174
muck = material("Sod", (0.028, 0.013, 0.009))
fibers = material("Exposed peat", (0.109, 0.056, 0.032))
reed = material("Bent grass", (0.125, 0.109, 0.024))
straw = material("Dry straw", (0.254, 0.162, 0.074))
sedge = material("Reed shadow", (0.061, 0.044, 0.012))
bud = material("Cobalt", (0.055, 0.12, 0.347))
petal = material("Flax blue", (0.145, 0.312, 0.738))
white = material("Pollen", (0.769, 0.648, 0.383))
disc = material("Flower eye", (0.752, 0.409, 0.092))
iris = material("Copper", (0.171, 0.074, 0.023))
ink.roughness = 0.158
iris.roughness = 0.214
glint.use_nodes = True
shader = glint.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (0.64, 0.793, 1, 1)
shader.inputs["Emission Strength"].default_value = 0.719


def strand(fn, r, m, n=7):
    def shape(u, v):
        d = (fn(min(1, u + 0.0001)) - fn(max(0, u - 0.0001))).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        return fn(u) + (r(u) if callable(r) else r) * (
            x * cos(tau * v) + y * sin(tau * v)
        )

    b.grid("Rootlet", shape, n, 3, m)


def rod(p, q, r, m, n=4):
    strand(lambda t: p.lerp(q, t), r, m, n)


def smooth(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def grain(p, r, m):
    orb(p, (r, r * 0.81, r * 0.68), m, 6)


# Tangents on an elliptical dome provide local frames for the separate
# cuts of peat. Their profile turns back under a raised, chipped rim.
def dome(a, t):
    r = sin(t)
    return V(
        (
            0.593 * r * sin(a),
            0.066 - 0.759 * r * cos(a),
            0.576
            + 0.733 * cos(t)
            + r**4 * (0.113 * abs(cos(a)) ** 6 + 0.149 * max(0, cos(a)) ** 5),
        )
    )


def frame(a, t):
    tangent = V((0.593 * cos(a), 0.759 * sin(a), 0)).normalized()
    slope = (dome(a, t + 0.01) - dome(a, t - 0.01)).normalized()
    out = slope.cross(tangent).normalized()
    return tangent, out.cross(tangent), out


def square(x, b=0.324):
    return (1 if x >= 0 else -1) * abs(x) ** b


root = V((0, 0.035, 0.637))
neck = V((0, -0.421, 0.589))
head = V((0, -0.884, 0.711))
tail = V((0, 0.624, 0.52))
bow = V((0, -0.466, 0.797))
sides = (-1, 1)
legs = {}
sprigs = {}
eyes = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, p, q, parent=None):
    j = bones.get(name) or bones.new(name)
    j.use_connect = False
    j.head = p
    j.tail = q
    if parent:
        j.parent = bones[parent]


joint("Root", root, root + Z * 0.147)
joint("Neck", neck, head, "Root")
joint("Head", head, head - Y * 0.221 + Z * 0.045, "Root")
joint("Beak", V((0, -0.981, 0.692)), V((0, -1.19, 0.706)), "Head")
joint("Tail", tail, tail + Y * 0.341 - Z * 0.22, "Root")
joint("Dorsal detail", root + Z * 0.062, root + Z * 0.701, "Root")
joint("Fore rim", bow, bow - Y * 0.274, "Dorsal detail")
for s in sides:
    k = f".{s}"
    eyes[s] = V((s * 0.124, -1.091, 0.781))
    joint("Eye" + k, eyes[s], eyes[s] + X * s * 0.042, "Head")
    joint(
        "Weed" + k, V((s * 0.154, -0.959, 0.726)), V((s * 0.176, -0.954, 0.512)), "Head"
    )
    for f in sides:
        fore = f < 0
        label = f"Leg.{s}.{f}"
        a = V((s * 0.356, 0.041 + f * 0.358, 0.541))
        e = V((s * 0.614, 0.041 + f * (0.429 if fore else 0.356), 0.366))
        w = V((s * 0.534, 0.041 + f * 0.608, 0.154))
        h = w - Y * 0.091 - Z * 0.097
        joint(label, a, e, "Root")
        joint(label + ".Lower", e, w, label)
        joint(label + ".Foot", w, h, label + ".Lower")
        legs[label] = (a, e, w, h, s, f)
for j, (a, t) in enumerate(
    [
        (0.231, 0.24),
        (1.49, 0.279),
        (-2.592, 0.216),
        (-0.714, 0.718),
        (0.863, 0.766),
        (1.62, 0.686),
        (-1.392, 1.034),
        (2.097, 0.944),
        (-2.438, 0.974),
        (-0.263, 1.061),
        (2.79, 0.581),
    ]
):
    x, y, z = frame(a, t)
    p = dome(a, t) + z * 0.129
    label = f"Marsh bloom.{j}"
    sprigs[label] = (p, x, y, z, a, t)
    joint(label, p, p + Z * 0.164, "Dorsal detail")
bpy.ops.object.mode_set(mode="OBJECT")


def brick(p, x, y, z, rx, ry, depth, j, i):
    phase = rng.uniform(0, tau)
    lean = rng.uniform(-0.036, 0.036)
    drift = rng.uniform(-0.081, 0.081)
    tex = rng.uniform(-17, 13)

    def block(u, v):
        a = tau * u
        h, r = section(
            [
                (-0.67, 0),
                (-0.59, 0.914),
                (-0.451, 0.978),
                (-0.19, 1.009),
                (0.329, 0.986),
                (0.489, 0.934),
                (0.501, 0.883),
                (0.562, 0.541),
                (0.55, 0),
            ],
            v,
        )
        dx = square(cos(a))
        dy = square(sin(a))
        r *= (
            1
            + 0.018 * sin(17 * a + phase)
            + 0.024 * sin(7 * a + phase + h)
            + 0.013 * sin(13 * a + v * 4)
        )
        jag = 0.013 * sin(13 * a + phase) + 0.009 * cos(9 * a + phase * 2)
        return (
            p
            + r
            * (
                x * rx * (dx + dy * drift) * (1 - dy * 0.066)
                + y * ry * dy
                + z * (jag + lean * dx)
            )
            + z * h * depth
        )

    def texture(u, v):
        d = block(u, v) - p
        return (
            307 + tex + 244 * d.dot(x) + 58 * d.dot(y),
            198 + 49 * d.dot(z) + 129 * d.dot(y) + 21 * d.dot(x),
        )

    cloth("Turf block", block, 34, 12, front, texture)
    for k in range(4):
        u = (k + phase * 0.212) / 4
        strand(
            lambda f: block(u + f * 0.213, 0.716),
            lambda f: 0.0031 * (1 - f * 0.93),
            muck,
            10,
        )
        strand(
            lambda f: block(u + f * 0.123, 0.681),
            lambda f: 0.0019 * (1 - f * 0.946),
            fibers,
            9,
        )
        for h in range(2):
            anchor = block(u + rng.uniform(-0.067, 0.039), rng.uniform(0.444, 0.761))
            grain(anchor, rng.uniform(0.003, 0.012), fibers if h else muck)
    for _ in range(3):
        u = rng.uniform(0.051, 0.469)
        a = block(u, 0.732)
        b0 = block(u + rng.uniform(0.089, 0.247), 0.801)
        c = block(u + 0.37, 0.74)
        strand(
            lambda t: a.lerp(b0, t) + z * 0.006 * sin(3 * pi * t),
            lambda t: 0.0034 * (1 - t) + 0.0007,
            muck,
            9,
        )
        strand(lambda t: b0.lerp(c, t) + z * 0.003 * sin(pi * t), 0.0014, fibers, 9)


b.bone = "Root"
rows = [
    (-0.744, 0.514, 0, 0),
    (-0.665, 0.521, 0.293, 0.161),
    (-0.466, 0.5, 0.481, 0.196),
    (-0.131, 0.52, 0.597, 0.259),
    (0.254, 0.51, 0.584, 0.246),
    (0.527, 0.488, 0.436, 0.224),
    (0.756, 0.497, 0.263, 0.157),
    (0.831, 0.516, 0, 0),
]


def belly(u, v):
    return shaped(rows, u, v)


def belly_uv(u, v):
    p = belly(u, v)
    return 269 + 94 * p.x, 352 - 112 * (p.z - 0.52) + 79 * p.y


body = cloth("Plastron", belly, 49, 28, back, belly_uv)
for i in range(12):
    tube(lambda t: belly((i + 0.16 * sin(t * 14)) / 12, t), 0.0041, dark, 47)
for i in range(7):
    v = 0.189 + 0.091 * i
    tube(lambda t: belly(t, v), 0.0081, dark, 33)
b.bone = "Dorsal detail"
cloth(
    "Peat mantle",
    lambda u, v: dome(tau * u, v * 1.717),
    78,
    31,
    back,
    lambda u, v: (323 + 107 * sin(u * tau), 109 + 203 * v + 49 * cos(u * tau)),
)
for j, (count, t, phase) in enumerate(
    [(11, 1.446, 0), (9, 1.088, 0.39), (7, 0.749, 0.017), (5, 0.427, 0.477)]
):
    for i in range(count):
        a = tau * (i + phase) / count
        angle = t + rng.uniform(-0.044, 0.044)
        x, y, z = frame(a, angle)
        b.bone = "Fore rim" if j == 0 and min(i, count - i) <= 1 else "Dorsal detail"
        turn = Q(z, rng.uniform(-0.184, 0.184))
        x, y = turn @ x, turn @ y
        p = dome(a, angle) + z * rng.uniform(0.057, 0.098)
        width = (
            1.053
            * pi
            * sin(angle)
            * V((0.593 * cos(a), 0.759 * sin(a), 0)).length
            / count
        )
        brick(
            p,
            x,
            y,
            z,
            width,
            rng.uniform(0.151, 0.187),
            rng.uniform(0.158, 0.233),
            j,
            i,
        )
b.bone = "Dorsal detail"
for i in sides:
    brick(V((0.127 * i, -0.025 * i + 0.04, 1.359)), X, Y, Z, 0.154, 0.211, 0.157, 4, i)


# Fibre bundles and twin-rooted blades interrupt the square silhouettes.
def rootlets(p, d, n, amount=4):
    for i in range(amount):
        a = rng.uniform(-0.021, 0.021)
        offset = V((a, 0.016 * sin(8 * i), 0.01))
        reach = rng.uniform(0.66, 1.394)
        phase = i * 8

        def thread(t):
            return (
                p
                + offset
                + (d * reach * t + n * 0.042 * sin(pi * t))
                + V(
                    (
                        0.008 * sin(13 * t + phase),
                        0.005 * cos(9 * t + phase),
                        0.007 * sin(t * 15 + phase),
                    )
                )
            )

        strand(
            thread,
            lambda t: 0.0039 * (1 - t) + 0.00033,
            rng.choice((straw, sedge, reed)),
            12,
        )
        if i % 2 == 0:
            rod(thread(0.513), thread(0.91) + X * 0.031, 0.0015, reed)


def blade(p, d, n):
    side = d.cross(n).normalized()

    def leaf(u, t):
        return (
            p
            + d * t
            + n * 0.024 * sin(pi * t)
            + side * (u - 0.5) * 0.014 * (1 - t) ** 0.76
        )

    b.grid("Sedge blade", leaf, 2, 6, rng.choice([sedge, straw, reed]))


for i in range(53):
    a = i * 0.618033 * tau
    t = [0.367, 0.695, 1.031, 1.345, 1.569][i % 5]
    x, y, z = frame(a, t)
    p = dome(a, t) + z * 0.157
    if t > 0.9:
        rootlets(p, V((0.024 * sin(a), -0.024 * cos(a), -0.133)), z, 3 if i % 3 else 5)
    for _ in range(4):
        d = V(
            (
                rng.uniform(-0.054, 0.054),
                rng.uniform(-0.074, 0.074),
                rng.uniform(0.031, 0.109),
            )
        )
        blade(p, d, x)


# Each five-petalled flower follows a bent stalk with a separate control
# for the wind and the recoil of the carapace.
def bloom(p, d, r):
    n = d.normalized()
    x = n.orthogonal().normalized()
    y = n.cross(x)
    for i in range(5):
        a = i * tau / 5
        out = x * cos(a) + y * sin(a)
        tangent = n.cross(out)

        def flute(u, t):
            return p + r * (
                out * (0.113 + 0.861 * t)
                + tangent * (2 * u - 1) * 0.44 * sin(pi * t**1.37) ** 0.491
                + n * (0.281 * t * t + 0.117 * abs(2 * u - 1))
            )

        b.grid("Forget me not", flute, 4, 6, petal if i % 3 else bud)
    orb(p + n * 0.002, (0.211 * r,) * 3, white, 9)
    orb(p + n * (r * 0.136), (0.146 * r,) * 3, disc, 8)


for label, (p, x, y, z, a, t) in sprigs.items():
    b.bone = label
    outward = V((sin(a), -cos(a), 0))
    for i in range(3):
        d = Z * rng.uniform(0.119, 0.241) + x * (i - 1) * 0.093 + outward * 0.065

        def stalk(u):
            return (
                p + d * u + x * 0.024 * sin(pi * u + i) + outward * 0.022 * sin(pi * u)
            )

        strand(stalk, lambda u: 0.0042 - 0.0026 * u, sedge, 14)
        bloom(
            stalk(1),
            outward + Z * (0.613 + 0.436 * i) + x * 0.653 * (i - 1),
            rng.uniform(0.029, 0.043),
        )
        for j in range(5):
            blade(p, d * 0.577 + x * (j - 2) * 0.043, y)
        n = stalk(0.644)
        q = n + x * 0.033 + Z * 0.053
        rod(n, q, 0.0017, sedge)
        orb(q, (0.007, 0.007, 0.011), bud, 8)
# Wrinkles concertina as the neck slides back under the first course.
b.bone = "Neck"


def esophagus(u, t):
    r = (
        0.213
        - 0.086 * t
        + 0.007 * sin(49 * t + 2 * sin(tau * u))
        + 0.006 * cos(11 * tau * u)
    )
    return (
        neck.lerp(head, t)
        + X * r * sin(tau * u)
        + (Z * 0.96 + Y * 0.257) * r * cos(tau * u)
    )


cloth(
    "Neck",
    esophagus,
    47,
    41,
    front,
    lambda u, v: (381 + 77 * v + 7 * cos(9 * v), 331 + 18 * sin(tau * u) - 21 * v),
)
for i in range(11):
    tube(
        lambda t: esophagus(t, 0.071 + 0.084 * i),
        0.0043,
        horn if i % 3 == 1 else fibers,
        32,
    )
b.bone = "Head"
skull = [
    (-1.239, 0.748, 0, 0),
    (-1.204, 0.762, 0.074, 0.074),
    (-1.149, 0.762, 0.123, 0.102),
    (-1.057, 0.755, 0.146, 0.115),
    (-0.977, 0.73, 0.148, 0.113),
    (-0.873, 0.697, 0.129, 0.103),
    (-0.784, 0.673, 0, 0),
]


def face(u, v):
    a = u * tau
    p = shaped(skull, u, v)
    p.z += 0.011 * max(0, cos(a)) ** 2 * sin(6 * a + v * 7) - 0.015 * sin(a) ** 4
    p.x *= 1 - 0.081 * exp(
        -(((p.y + 1.091) / 0.032) ** 2) - ((p.z - 0.781) / 0.021) ** 2
    )
    return p


cloth(
    "Scuted face",
    face,
    58,
    31,
    front,
    lambda u, v: (473 - 36 * v + 65 * face(u, v).x, 319 - 119 * (face(u, v).z - 0.709)),
)


def scute(p, n, d, r, m=back):
    along = (d - d.dot(n) * n).normalized()
    side = along.cross(n).normalized()
    angle = rng.random()

    def surface(u, t):
        a = u * tau
        width = (1 + 0.066 * cos(5 * a + angle * 7)) * (1 - t**1.73) ** 0.631
        return p + r * (
            width * (side * 0.764 * cos(a) + along * (sin(a) + 0.19 * cos(2 * a)))
            + n * (0.257 * t + 0.071 * width * sin(a))
        )

    cloth(
        "Horn scale",
        surface,
        9,
        4,
        m,
        lambda u, v: (226 + 12 * cos(tau * u), 434 + 18 * v + 11 * sin(tau * u)),
    )


for j in range(31):
    u = (j * 0.618033 % 1 - 0.5) * 0.423
    v = rng.uniform(0.214, 0.796)
    n = V((sin(tau * u), 0, cos(tau * u)))
    scute(face(u, v), n, Y, rng.uniform(0.014, 0.035))
for s in sides:
    k = f".{s}"
    b.bone = "Head"
    x = V((s * 0.826, -0.544, 0.147)).normalized()
    y = Z.cross(x).normalized()
    z = x.cross(y)
    c = eyes[s]
    orb(c, (0.013, 0.037, 0.034), dark, 16, (x, y, z))
    ring(c + x * 0.011, y * 0.031, z * 0.028, 0.0053, fibers)
    for i in range(2):

        def lid(t):
            return (
                c
                + x * 0.013
                + y * 0.039 * (2 * t - 1)
                + z * ((0.024 + 0.008 * i) * sin(t * pi) + 0.003 * sin(t * 7))
            )

        tube(lid, lambda t: 0.0057 * sin(pi * t) + 0.00071, horn if i else dark, 17)
    b.bone = "Eye" + k
    orb(c + x * 0.012, (0.016, 0.026, 0.023), iris, 22, (x, y, z))
    orb(c + x * 0.022, (0.009, 0.017, 0.016), ink, 21, (x, y, z))
    orb(
        c + x * 0.031 - y * 0.006 + z * 0.008,
        (0.002, 0.004, 0.004),
        glint,
        9,
        (x, y, z),
    )
    orb(c + x * 0.031 + y * 0.007, (0.0016, 0.0016, 0.0017), glint, 7)
    b.bone = "Head"
    p = V((0.048 * s, -1.233, 0.795))
    n = V((0.548 * s, -0.826, 0.177)).normalized()
    tangent = Z.cross(n).normalized()

    def nares(u, v):
        a = u * tau
        r = 0.022 * (1 + 0.632 * v) * sin(pi * (0.23 + 0.77 * v))
        return p - n * (0.081 * v) + r * (tangent * cos(a) + Z * sin(a)) - Z * 0.009 * v

    cloth(
        "Nasal bridge",
        nares,
        19,
        12,
        front,
        lambda u, v: (519 - 16 * v + 6 * cos(tau * u), 309 - 8 * sin(tau * u)),
    )
    orb(p, (0.009, 0.011, 0.007), ink, 13, (n, tangent, Z))
    ring(p + n * 0.006, tangent * 0.014, Z * 0.011, 0.0028, horn, 15)
    for j in range(2):

        def wrinkle(t):
            return c + V(
                (
                    s * 0.016,
                    0.034 + 0.129 * t,
                    0.013 * j - 0.041 + 0.021 * sin(t * 4 + j),
                )
            )

        tube(wrinkle, 0.0042, fibers if j == 1 else dark)
    for i in range(14):
        p = V((s * 0.138, rng.uniform(-1.052, -0.934), rng.uniform(0.662, 0.748)))
        scute(p, X * s, Y, 0.017)
    for i in range(9):
        a = i * tau / 9
        p = c + y * 0.041 * cos(a) + z * 0.039 * sin(a)
        scute(p, x, y, 0.011)
    b.bone = "Weed" + k
    for i in range(4):
        p = V((s * 0.141, -0.96 + 0.043 * sin(4 * i), 0.761 - 0.017 * i))
        rootlets(p, V((0.021 * s, 0.018, -0.094 - 0.03 * i)), s * X, 3)
b.bone = "Head"


def seam(t):
    x = 2 * t - 1
    return V(
        (
            0.144 * x,
            -1.265 + 0.215 * x * x - 0.062 * sin(pi * x) ** 2,
            0.735 - 0.054 * x**2 - 0.013 * cos(x * 5),
        )
    )


tube(
    lambda t: seam(t) - Y * 0.004,
    lambda t: 0.002 + 0.0032 * sin(t * pi) ** 0.5,
    ink,
    37,
)


def keratin(u, v):
    p = seam(u)
    x = 2 * u - 1
    return p + V(
        (
            -0.021 * x * v,
            0.112 * v - 0.005 * sin(pi * v),
            0.074 * v + 0.017 * sin(pi * v),
        )
    )


cloth(
    "Hooked beak",
    keratin,
    32,
    12,
    front,
    lambda u, v: (532 + 9 * (2 * u - 1), 302 - 24 * v),
)
tube(lambda t: keratin(t, 0.091), 0.0037, horn, 28)
b.bone = "Beak"


def jaw(u, v):
    a = tau * u
    return V(
        (
            0.117 * sin(a) * sin(pi * v) ** 0.714,
            -1.247 + 0.318 * v,
            0.708 - 0.042 * v + 0.041 * cos(a) * sin(pi * v) ** 0.441,
        )
    )


cloth("Chin", jaw, 36, 17, front, lambda u, v: (533 - 54 * v, 322 + 11 * cos(tau * u)))


def lip(u, v):
    p = seam(u)
    return p.lerp(V((p.x * 0.562, p.y + 0.112, 0.68)), v) + V(
        (0.0, 0.002, -0.013 - 0.031 * sin(pi * v))
    )


cloth("Lower lip", lip, 32, 8, front, lambda u, v: (531 - 14 * u, 316 + 13 * v))
tube(lambda t: lip(t, 0), lambda t: 0.002 + 0.0031 * sin(t * pi) ** 0.5, horn, 29)
for i in range(27):
    a = i * 0.618033 % 1
    p = jaw(a, rng.uniform(0.197, 0.827))
    scute(p, V((sin(tau * a), 0, cos(tau * a))), Y, 0.018)
b.bone = "Tail"


def spur(u, t):
    r = 0.101 * (1 - t) ** 0.74 + 0.003
    return tail + V(
        (
            r * sin(tau * u),
            0.427 * t + 0.031 * cos(tau * u) * r,
            -0.279 * t - 0.052 * t * t + r * cos(tau * u),
        )
    )


cloth(
    "Tapered tail",
    spur,
    21,
    18,
    back,
    lambda u, v: (342 + 11 * sin(u * tau), 367 + 79 * v),
)
for i in range(10):
    tube(
        lambda t: spur(t, 0.119 + 0.086 * i),
        0.0052 - 0.00035 * i,
        horn if i % 3 == 0 else fibers,
        16,
    )
# Protective overlapping scales wrap the legs above flattened soles.
for label, (a, e, w, h, s, f) in legs.items():
    for j, (p, q, r0, r1) in enumerate(
        ((a, e, 0.178, 0.144), (e, w, 0.143, 0.127), (w, h, 0.118, 0.107))
    ):
        b.bone = label + ("", ".Lower", ".Foot")[j]
        d = (q - p).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)

        def muscle(u, v):
            r = (
                r0 * (1 - v)
                + r1 * v
                + 0.009 * sin(pi * v)
                + 0.004 * cos(tau * u * 9 + v * 17)
            )
            off = (x * cos(tau * u) + y * sin(tau * u)) * r
            pt = p.lerp(q, v) + off
            if j == 2:
                pt.z = max(0.007, pt.z)
            return pt

        cloth(
            "Scaled limb",
            muscle,
            24,
            16,
            front,
            lambda u, v: (
                298 + 18 * cos(u * tau),
                377 + 61 * v + 22 * j + 13 * sin(u * tau),
            ),
        )
        if j < 2:

            def elbow(u, v):
                n = V(
                    (
                        cos(u * tau) * sin(v * pi),
                        sin(u * tau) * sin(v * pi),
                        cos(v * pi),
                    )
                )
                h = q + n * r1
                if j == 1:
                    h.z = max(0.008, h.z)
                return h

            cloth(
                "Elbow",
                elbow,
                19,
                9,
                back,
                lambda u, v: (197 + 19 * sin(u * tau), 389 + 43 * v),
            )
            for i in range(29):
                u = 0.618033 * i % 1
                v = 0.123 + 0.846 * i / 29
                h0 = muscle(u, v)
                n = (h0 - p.lerp(q, v)).normalized()
                if h0.z > 0.091:
                    scute(h0, n, d, rng.uniform(0.041, 0.069))
            for i in range(4):
                tube(lambda t: muscle(t, 0.11 + 0.223 * i), 0.0041, fibers, 19)
    b.bone = label + ".Foot"

    def sole(u, t):
        a = tau * u
        return w + V(
            (
                0.147 * cos(a) * sin(pi * t) ** 0.511,
                -0.043 + 0.161 * sin(a) * sin(pi * t) ** 0.511,
                -0.066 + 0.0878 * cos(pi * t),
            )
        )

    cloth(
        "Palm", sole, 28, 14, back, lambda u, v: (201 + 31 * sin(u * tau), 519 + 39 * v)
    )
    for j in range(4):
        x = (j - 1.5) / 1.5
        p = w + V((0.11 * x, -0.181 + 0.026 * x * x, -0.083))
        d = V((0.035 * x, -0.113, -0.064))

        def claw(u, v):
            r = 0.037 * (1 - abs(v) ** 1.715) + 0.0016
            return (
                p
                + v * d
                + V(
                    (
                        r * cos(tau * u),
                        r * 0.614 * sin(tau * u),
                        r * sin(tau * u) + 0.014 * sin(pi * v),
                    )
                )
            )

        cloth(
            "Horn",
            claw,
            11,
            11,
            back,
            lambda u, v: (171 + 6 * sin(tau * u), 551 + 29 * v),
        )
        tube(lambda t: claw(0.251, t), lambda t: 0.0031 * (1 - t) + 0.00029, horn)
        ring(p, X * 0.031, Z * 0.031, 0.0043, dark, 12)
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.name = "Living rampart"
counts = dict(Idle=108, Move=46, Attack=96, Hit=22, Victory=76, Yield=58)


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])

    def atk(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    idle = name == "Idle"
    move = name == "Move"
    slow = sin(p) * idle
    stride = sin(p) * move
    warn = atk(0, 7, 9, 16)
    draw = atk(7, 17, 65, 83)
    brace = atk(12, 24, 28, 38)
    drive = atk(13, 40, 53, 86)
    crash = atk(30, 40, 45, 57)
    press = atk(34, 40, 41, 47)
    release = atk(48, 61, 65, 83)
    shudder = sin((frame - 40) * 1.418) * atk(40, 43, 45, 54)
    hurt = beat("Hit", 0, 0.158, 0.205, 0.542)
    wince = beat("Hit", 0.117, 0.43, 0.48, 1)
    rise = beat("Victory", 0.08, 0.497)
    nod = beat("Victory", 0.364, 0.631, 0.666, 0.899)
    rest = beat("Yield", 0.023, 0.671)
    faint = beat("Yield", 0.281, 0.993)
    shift = V(
        (
            0.042 * stride
            + 0.031 * warn
            - 0.027 * drive
            + 0.041 * hurt
            - 0.042 * wince
            + 0.057 * rise
            - 0.038 * rest,
            0.007 * slow
            + 0.038 * warn
            - 0.719 * drive
            - 0.079 * press
            + 0.063 * hurt
            - 0.026 * rise
            + 0.046 * rest,
            0.008 * slow
            + 0.016 * stride**2
            - 0.049 * brace
            - 0.071 * crash
            - 0.054 * press
            + 0.009 * shudder
            - 0.066 * hurt
            + 0.027 * rise
            - 0.137 * rest,
        )
    )
    pitch = (
        0.012 * slow
        + 0.027 * stride
        + 0.047 * warn
        - 0.061 * brace
        + 0.127 * crash
        - 0.054 * release
        - 0.087 * hurt
        + 0.069 * wince
        - 0.094 * rise
        + 0.066 * nod
        + 0.084 * rest
    )
    spin = (
        Q(
            Z,
            0.035 * slow
            + 0.093 * stride
            - 0.116 * warn
            + 0.047 * drive
            + 0.021 * shudder
            + 0.169 * hurt
            - 0.144 * wince
            - 0.077 * rise
            + 0.081 * rest,
        )
        @ Q(X, pitch)
        @ Q(
            Y,
            0.062 * stride + 0.055 * hurt - 0.069 * wince + 0.046 * rise - 0.071 * rest,
        )
    )
    key("Root", spin, shift)
    key(
        "Dorsal detail",
        Q(
            X,
            0.014 * slow
            + 0.023 * stride
            - 0.036 * warn
            - 0.064 * brace
            + 0.049 * crash
            + 0.012 * shudder
            - 0.051 * hurt
            + 0.04 * nod
            + 0.069 * rest,
        ),
    )
    key(
        "Fore rim",
        Q(
            X,
            0.054 * slow
            + 0.112 * stride
            - 0.098 * warn
            + 0.768 * draw
            + 0.283 * press
            + 0.046 * shudder
            + 0.281 * hurt
            + 0.722 * rest,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.077 * slow
            + 0.137 * stride
            + 0.144 * draw
            + 0.242 * hurt
            - 0.076 * rise
            + 0.084 * rest,
        )
        @ Q(
            Z,
            0.133 * slow + 0.252 * stride - 0.214 * crash + 0.181 * hurt - 0.253 * rise,
        ),
    )
    # Collapse the folded neck along its own axis. Move the rigid skull
    # with its endpoint rather than inheriting nonuniform neck scale.
    length = (
        1
        + 0.04 * slow
        - 0.046 * stride
        + 0.051 * warn
        - 0.894 * draw
        - 0.57 * hurt
        - 0.202 * wince
        + 0.047 * rise
        - 0.911 * rest
    )
    neckq = Q(
        Z, 0.116 * slow - 0.071 * stride + 0.161 * warn + 0.078 * hurt + 0.155 * rise
    ) @ Q(
        X,
        0.026 * slow
        - 0.031 * stride
        - 0.118 * warn
        + 0.128 * draw
        - 0.132 * rise
        + 0.181 * rest,
    )
    key("Neck", neckq)
    b = rig.pose.bones["Neck"]
    b.scale = V((1, length, 1))
    b.keyframe_insert("scale", frame=frame)
    headq = Q(
        Z,
        0.161 * slow
        - 0.073 * stride
        + 0.126 * warn
        + 0.083 * draw
        - 0.088 * hurt
        + 0.233 * rise
        - 0.173 * rest,
    ) @ Q(
        X,
        0.047 * slow
        - 0.065 * stride
        - 0.089 * warn
        + 0.381 * draw
        + 0.161 * press
        + 0.179 * hurt
        + 0.089 * wince
        - 0.118 * rise
        + 0.247 * nod
        + 0.281 * rest,
    )
    key("Head", neckq @ headq, neck + neckq @ ((head - neck) * length) - head)
    key("Beak", Q(X, 0.069 * max(0, slow) + 0.084 * warn + 0.151 * hurt + 0.144 * nod))
    for s in sides:
        k = f".{s}"
        key(
            "Eye" + k,
            Q(
                Z,
                0.137 * slow
                + 0.117 * stride
                - 0.184 * warn
                + 0.154 * draw
                - 0.166 * hurt
                + 0.22 * rise
                + 0.125 * faint,
            ),
        )
        key(
            "Weed" + k,
            Q(
                X,
                0.194 * slow
                + 0.248 * stride
                - 0.158 * warn
                + 0.219 * draw
                + 0.146 * drive
                - 0.283 * press
                + 0.374 * hurt
                + 0.241 * nod
                - 0.247 * faint,
            ),
        )
    for i, label in enumerate(sprigs):
        wave = sin(2 * p + i * 0.517) * idle + sin(p * 2 + i * 0.37) * move
        ring = sin((frame - 39) * 1.311 + i * 0.316) * atk(38, 43, 45, 62)
        key(
            label,
            Q(
                X,
                0.129 * wave
                + 0.096 * warn
                + 0.226 * brace
                - 0.233 * crash
                + 0.364 * ring
                + 0.189 * release
                - 0.263 * hurt
                + 0.217 * wince
                + 0.143 * nod
                - 0.114 * rest,
            )
            @ Q(
                Y,
                0.069 * wave
                + 0.076 * stride
                + 0.143 * ring
                - 0.173 * hurt
                + 0.181 * rise
                + 0.193 * faint,
            ),
        )
    for label, (a, e, w, h, s, f) in legs.items():
        phase = p + (pi if s * f < 0 else 0) + 0.227 * f
        gait = max(0, sin(phase)) ** 2 * move
        # Two sets of diagonal steps, then a sustained four-foot plant.
        advance = 0
        lift = 0
        if name == "Attack":
            for i in range(2):
                start = 12 + 12 * i + (6 if s * f > 0 else 0)
                end = 56 + 12 * i + (6 if s * f > 0 else 0)
                a1 = smooth((frame - start) / 7)
                a2 = smooth((frame - end) / 7)
                advance += 0.3595 * (a1 - a2)
                lift += sin(pi * a1) + sin(pi * a2)
        target = w + V(
            (
                s * 0.016 * gait,
                0.127 * cos(phase) * move - advance,
                0.108 * gait + 0.094 * lift,
            )
        )
        start = root + shift + spin @ (a - root)
        u = e - a
        v = w - e
        axis = target - start
        unit = axis.normalized()
        slide = unit * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= slide
        bias = V((s * 0.864, -0.379 * f, 0.061))
        normal = (bias - unit * unit.dot(bias)).normalized()
        along = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        bend = unit * along + normal * max(0, u.length_squared - along * along) ** 0.5
        top = u.rotation_difference(bend)
        low = v.rotation_difference(axis - bend)
        key(label, spin.inverted() @ top, spin.inverted() @ slide)
        key(label + ".Lower", top.inverted() @ low)
        key(label + ".Foot", low.inverted() @ Q(X, 0.159 * gait + 0.087 * lift))


bake(rig, tuple(counts.values()), pose)
