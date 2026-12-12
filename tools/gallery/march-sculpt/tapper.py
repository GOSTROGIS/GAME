"""Slag Tapper. Run on the restored Enemy stage in Blender 4.3."""

import bpy, sys, random
import numpy as np
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Slag Tapper"]
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 35779
rng = random.Random(849)
b = portrait(rig)
front = paint("Obsidian", src.parent / "march-concepts/slag_tapper.webp")
back = paint("Cooling crust", src.parent / "march-back-paintings/slag_tapper-rear.webp")
for m in front, back:
    node = m.node_tree.nodes["Principled BSDF"]
    node.inputs["Roughness"].default_value = 0.375
    node.inputs["Metallic"].default_value = 0.31


def tube(fn, r, m, n=18):
    b.tube("Cord", fn, r if callable(r) else lambda t: r, m, n)


def rod(a, c, r, m, n=7):
    tube(lambda u: a.lerp(c, u), r, m, n)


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
dark = material("Chitin", (0.036, 0.022, 0.016))
ink = material("Pupil", (0.004, 0.003, 0.002))

glint = material("Sky reflection", (0.95, 0.93, 0.873))
horn = material("Claw", (0.232, 0.164, 0.102))
russet = material("Chestnut", (0.263, 0.113, 0.073))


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


edge = material("Exposed brass", (0.36, 0.20, 0.116))
edge.metallic = 0.63
edge.roughness = 0.308
old = material("Tarnish", (0.134, 0.056, 0.022))
old.metallic = 0.376
black = material("Garnet", (0.022, 0.007, 0.005))
black.roughness = 0.123
ink.roughness = 0.167
hair = material("Setae", (0.087, 0.047, 0.028))
root = V((0, 0, 0.425))
eye = V((0, -0.422, 0.552))
stern = V((0, 0.243, 0.369))
hip = {}
sides = (-1, 1)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, p, q, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = p
    bone.tail = q
    if parent:
        bone.parent = bones[parent]


joint("Root", root, root + Z * 0.123)
joint("Head", eye, eye - Y * 0.236, "Root")
joint("Abdomen", stern, stern + Y * 0.437, "Root")
joint("Collar", (0, -0.135, 0.72), (0, -0.361, 0.77), "Root")
feelers = {}
for s in sides:
    k = f".{s}"
    joint("Elytron" + k, (s * 0.01, -0.108, 0.887), (s * 0.01, 0.255, 0.792), "Root")
    joint("Jaw" + k, (s * 0.068, -0.662, 0.459), (s * 0.039, -0.782, 0.353), "Head")
    start = V((s * 0.152, -0.653, 0.585))
    tip = start + V((s * 0.154, -0.485, 0.712))
    feelers[s] = start, tip
    joint("Palp" + k, start, tip, "Head")
    joint("Mallet" + k, tip, tip + Z * 0.08, "Palp" + k)
    for i in range(3):
        n = f"Leg.{i}.{s}"
        a = V(
            (s * (0.217, 0.301, 0.25)[i], (-0.33, -0.026, 0.33)[i], 0.421 - 0.062 * i)
        )
        e = V(
            (
                s * (0.457, 0.615, 0.512)[i],
                (-0.519, 0.015, 0.561)[i],
                (0.535, 0.469, 0.413)[i],
            )
        )
        w = V((s * (0.573, 0.791, 0.67)[i], (-0.795, -0.093, 0.767)[i], 0.117))
        h = V((s * (0.603, 0.875, 0.745)[i], (-0.912, -0.144, 0.89)[i], 0.031))
        hip[n] = a, e, w, h, i, s
        joint(n, a, e, "Root")
        joint(n + ".Tibia", e, w, n)
        joint(n + ".Tarsus", w, h, n + ".Tibia")
for i in range(12):
    joint(f"Cinder.{i}", (0, 0, 0.42), (0, 0, 0.435))
bpy.ops.object.mode_set(mode="OBJECT")


def lathe(p, d, rows, m, n=12):
    d = d.normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def surface(u, v):
        z, r = section(rows, v)
        return p + d * z + r * (x * cos(u * tau) + y * sin(u * tau))

    b.grid("Turned", surface, n, (len(rows) - 1) * 2, m)


def bristle(p, d, r=0.002, m=hair):
    drift = V(tuple(rng.uniform(-0.012, 0.012) for _ in range(3)))
    tube(
        lambda t: p + d * t + drift * sin(t * pi), lambda t: r * (1 - t) + 0.00011, m, 4
    )


def spark(name, rgb, level):
    m = material(name, rgb)
    m.use_nodes = True
    node = m.node_tree.nodes.get("Principled BSDF")
    node.inputs["Emission Color"].default_value = (*rgb, 1)
    node.inputs["Emission Strength"].default_value = level
    return m


ember = spark("Live fault", (1, 0.131, 0.019), 1.55)
fire = spark("Luminous grit", (1, 0.444, 0.081), 3.1)
r = rng.uniform
b.bone = "Root"


def strata(u, v):
    return shaped(
        [
            (-0.501, 0.534, 0.061, 0.082),
            (-0.304, 0.488, 0.312, 0.212),
            (0.061, 0.429, 0.394, 0.242),
            (0.403, 0.364, 0.322, 0.211),
            (0.686, 0.296, 0.021, 0.039),
        ],
        u,
        v,
    )


body = cloth(
    "Core", strata, 52, 34, back, lambda u, v: (309 + 72 * cos(tau * u), 239 + 91 * v)
)
for j in range(6):
    t = 0.23 + j * 0.119
    b.bone = "Abdomen" if j > 2 else "Root"

    def rib(u, v):
        return strata(u, t + 0.135 * v) + V(
            (sin(tau * u), 0.53 + 0.42 * cos(9 * tau * u), cos(tau * u))
        ) * (0.006 + 0.014 * sin(pi * v) + 0.012 * v + 0.007 * sin(14 * tau * u) * v)

    cloth(
        "Abdominal skirt",
        rib,
        40,
        6,
        back,
        lambda u, v: (
            309 + 62 * cos(tau * u),
            241 + 11 * j + 37 * v + 13 * sin(3 * tau * u),
        ),
    )
    tube(lambda u: rib(u, 1), 0.005, dark, 64)
    # A spiracle sits just below each wing margin. Fine guard hairs rake back.
    for side in (-1, 1):
        c = rib(0.303 * side, 0.67)
        orb(c, (0.013, 0.038, 0.025), dark, 12)
        orb(c + X * side * 0.009, (0.009, 0.028, 0.016), ink, 12)
        ring(c + X * side * 0.01, Y * 0.029, Z * 0.017, 0.0036, old, 16)
        rod(
            c + X * side * 0.019 - Y * 0.016,
            c + X * side * 0.019 + Y * 0.016,
            0.0024,
            ember,
            6,
        )
        for i in range(5):
            v = rib(side * (0.306 + 0.021 * i), 0.876)
            tube(
                lambda f: v + V((side * 0.013, 0.052 + 0.003 * i, -0.033)) * f,
                lambda f: 0.0052 * (1 - f) + 0.0001,
                old,
                5,
            )


# Thin incisions interrupted by pools of light in the crust.
def vein(fn, u, v, du, dv):
    def fissure(t):
        return fn(
            u + du * t + 0.005 * sin(31 * t) + 0.008 * sin(12 * t),
            v + dv * t + 0.007 * sin(14 * t),
        )

    tube(fissure, lambda t: 0.001 + 0.004 * sin(pi * t), ink, 18)
    for j in range(5):
        start = r(0.07, 0.84)
        tube(
            lambda t: fissure(start + t * 0.086) + Z * 0.0048,
            lambda t: 0.0005 + 0.003 * sin(pi * t),
            ember if j % 3 == 0 else old,
            5,
        )


# Twin fluted valves. Each root rises over the shoulder and ends at
# a torn, undercut lip above the staggered ventral plates.
for s in sides:
    b.bone = f"Elytron.{s}"

    def wing(u, v):
        a = u * pi * 0.527
        q = sin(a)
        ripple = (
            0.012 * cos(16 * a + v * 3)
            + 0.007 * sin(a * 37 + v * 14)
            + 0.003 * sin(53 * a - v * 31)
        )
        y, z, w, h = section(
            [
                (-0.21, 0.546, 0.318, 0.312),
                (-0.04, 0.469, 0.435, 0.409),
                (0.27, 0.403, 0.466, 0.399),
                (0.545, 0.319, 0.352, 0.301),
                (0.753, 0.211, 0.153, 0.176),
                (0.819, 0.16, 0.009, 0.052),
            ],
            v,
        )
        notch = (0.045 * sin(15 * a) + 0.012 * sin(42 * a)) * v**4
        return V(
            (
                s * (0.005 + q * (w + ripple)),
                y + 0.066 * q * q * (1 - v) + notch,
                z
                + (h + ripple) * cos(a)
                + 0.029 * sin(15 * v) * q**9
                - 0.06 * q**4 * v,
            )
        )

    cloth(
        "Splintered obsidian",
        wing,
        60,
        61,
        back,
        lambda u, v: (
            307 + s * (17 + 117 * u) * (0.52 + 0.48 * sin(pi * v)),
            144 + 175 * v + 28 * u,
        ),
    )
    for edgefn in [
        lambda t: wing(t, 1),
        lambda t: wing(1, t),
        lambda t: wing(0, t),
        lambda t: wing(t, 0),
    ]:
        cloth(
            "Cooled edge",
            lambda u, v: edgefn(u) - V((0.019 * s, 0, 0.026)) * v,
            52,
            3,
            front,
            lambda u, v: (188 + 91 * u, 261 + 11 * v),
        )
        tube(edgefn, 0.0042, old, 56)
    for j in range(12):
        vein(wing, r(0.08, 0.89), r(0.06, 0.68), r(-0.049, 0.046), r(0.083, 0.279))
    for j in range(55):
        u, v = r(0.02, 0.97), r(0.038, 0.934)
        pt = wing(u, v)
        rad = r(0.003, 0.016)
        orb(pt, (rad, 1.7 * rad, 0.89 * rad), rng.choice([dark, ink, old, horn]), 6)
    b.bone = "Collar"

    def mantle(u, v):
        a = u * 1.376
        q = sin(a)
        d = 0.007 * sin(13 * a + v * 19) + 0.009 * sin(8 * a + v * 6)
        return V(
            (
                s * (0.386 - 0.097 * v + d) * q,
                -0.131 - 0.355 * v + 0.083 * q**2 - 0.068 * v**4 * sin(3 * a) ** 6,
                0.538 + (0.354 - 0.133 * v**2 + d) * cos(a) - 0.041 * q * v,
            )
        )

    cloth(
        "Mantle",
        mantle,
        40,
        32,
        front,
        lambda u, v: (340 + 96 * u, 150 + 49 * v + 25 * u),
    )
    tube(lambda t: mantle(t, 1), 0.013, dark, 48)
    tube(lambda t: mantle(t, 1) + Z * 0.006, 0.005, edge, 42)
    for j in range(5):
        vein(mantle, r(0.14, 0.94), r(0.12, 0.64), -0.08, 0.28)
b.bone = "Head"


def skull(u, v):
    return shaped(
        [
            (-0.371, 0.547, 0.12, 0.11),
            (-0.5, 0.542, 0.246, 0.178),
            (-0.625, 0.519, 0.223, 0.147),
            (-0.715, 0.495, 0.137, 0.113),
            (-0.746, 0.461, 0.001, 0.001),
        ],
        u,
        v,
    )


cloth(
    "Visor", skull, 48, 33, front, lambda u, v: (422 + 39 * sin(tau * u), 212 + 53 * v)
)
for s in sides:
    k = f".{s}"
    b.bone = "Head"
    socket, cap = feelers[s]
    orb(socket, (0.056, 0.055, 0.054), ink)
    ring(socket - Y * 0.036 + Z * 0.026, X * 0.049, (Y + Z) * 0.034, 0.009, edge)
    p = V((s * 0.182, -0.626, 0.499))
    orb(p, (0.044, 0.053, 0.047), dark)
    orb(p - Y * 0.021 + X * s * 0.012, (0.039, 0.04, 0.029), black)
    for j in range(5):
        orb(
            p
            + X * (s * (0.006 * j + 0.009))
            - Y * (0.057 - 0.002 * j)
            + Z * (0.006 * sin(j)),
            (0.004, 0.008, 0.005),
            ember,
            8,
        )
    orb(p + V((s * 0.027, -0.05, 0.014)), (0.006, 0.006, 0.006), glint, 8)
    for j in range(15):
        t = r(0.51, 0.96)
        bristle(skull(s * r(0.28, 0.394), t), V((s * 0.033, -0.051, -0.046)))
    b.bone = "Jaw" + k

    def fang(u, t):
        a = tau * u
        rad = (0.057 + 0.008 * cos(17 * t)) * (1 - abs(t) ** 1.6)
        return V(
            (
                s * (0.082 + 0.048 * sin(t * pi) - 0.06 * t * t) + cos(a) * rad,
                -0.669 - 0.133 * t + sin(a) * rad,
                0.461 - 0.153 * t * t,
            )
        )

    cloth(
        "Hook",
        fang,
        20,
        25,
        front,
        lambda u, t: (462 + 12 * sin(u * tau), 264 + 43 * t),
    )
    tube(lambda t: fang(0.74, t), lambda t: 0.0036 * (1 - t), edge)
    for j in range(4):
        u = 0.413 + j * 0.108
        bristle(
            fang(0.5 if s == 1 else 0, u), V((-0.036 * s, -0.02, -0.018)), 0.013, old
        )
    b.bone = "Palp" + k

    def axis(t):
        return (
            socket.lerp(cap, t) - Y * 0.042 * sin(pi * t) + X * s * 0.032 * sin(pi * t)
        )

    for i in range(9):
        a = axis(i / 9)
        c = axis((i + 1) / 9)
        d = c - a
        rad = 0.021 + 0.011 * (i / 8) ** 4
        lathe(
            a,
            d,
            [
                (-0.006, 0.015),
                (0.01, rad * 0.75),
                (0.079, rad),
                (0.087, rad * 1.29),
                (0.098, 0.012),
            ],
            dark,
            12,
        )
        lathe(a, d, [(0.075, rad), (0.084, rad * 1.34), (0.089, rad)], edge, 12)
        bristle(a + 0.076 * d.normalized(), V((s * 0.057, 0, 0.029)), 0.011, old)
    b.bone = "Mallet" + k

    # Rounded rectangular striking face with a sunken waist and narrow polished bevel.
    def club(u, v):
        a = tau * u
        x, w = section(
            [
                (-0.144, 0),
                (-0.146, 0.044),
                (-0.131, 0.061),
                (-0.09, 0.056),
                (0, 0.052),
                (0.082, 0.055),
                (0.133, 0.061),
                (0.146, 0.043),
                (0.144, 0),
            ],
            v,
        )

        def soft(f):
            return (1 if f > 0 else -1) * abs(f) ** 0.52

        return (
            cap
            + X * x
            + Y * soft(cos(a)) * w
            + Z * (soft(sin(a)) * w + 0.013 * cos(x * 18) + 0.002 * sin(7 * a + v * 26))
        )

    cloth(
        "Hammer",
        club,
        32,
        40,
        front,
        lambda u, v: (404 + 102 * v, 84 + 9 * sin(tau * u) + 20 * v),
    )
    for x in (0.18, 0.82):
        tube(lambda u: club(u, x + 0.013 * sin(tau * u * 4)), 0.003, edge, 36)
    tube(lambda v: club(0.23, v), 0.003, horn, 32)
    for x in sides:
        tube(
            lambda t: axis(0.912).lerp(cap + X * 0.102 * x, t)
            - Z * (0.015 * sin(pi * t)),
            lambda t: 0.017 + 0.021 * t,
            dark,
        )
    for j in range(15):
        orb(
            club(r(0.04, 0.94), r(0.16, 0.84)),
            (0.005, 0.005, 0.004),
            old if j % 3 else edge,
            6,
        )
for label, (a, e, w, h, i, s) in hip.items():
    for j, (p, q, r0, r1) in enumerate(
        ((a, e, 0.066, 0.045), (e, w, 0.045, 0.029), (w, h, 0.023, 0.012))
    ):
        b.bone = label + ("", ".Tibia", ".Tarsus")[j]
        d = (q - p).normalized()
        x = Z.cross(d).normalized()
        y = d.cross(x)
        orb(p, (r0 * 1.13, r0 * 1.15, r0 * 1.1), dark, 12)
        rod(p, q, lambda t: 0.77 * (r0 + (r1 - r0) * t), ink)
        count = (2, 3, 2)[j]
        for m in range(count):

            def cuff(u, t):
                angle = u * tau
                u0 = (m + 0.91 * t) / count
                radius = (r0 + (r1 - r0) * u0) * (
                    0.769 + 0.73 * t + 0.235 * sin(pi * t)
                )
                tooth = (0.5 + 0.5 * cos(5 * angle + m)) ** 5
                return (
                    p.lerp(q, u0)
                    + (x * cos(angle) + y * sin(angle))
                    * radius
                    * (1 + 0.25 * tooth * t * t)
                    + d * tooth * t**3 * (0.051 if j < 2 else 0.008)
                )

            cloth(
                "Barb",
                cuff,
                26,
                9,
                back,
                lambda u, t: (175 + 13 * sin(tau * u) - 17 * t, 372 + 58 * t),
            )
            tube(lambda u: cuff(u, 1), 0.0026, edge, 33)
            for f in range(5):
                u = (f - m / tau) / 5
                tube(lambda t: cuff(u, t), 0.002, old, 6)
                bristle(cuff(u, 0.91), d * (0.047 if j < 2 else 0.008), 0.006, horn)
    orb(h, (0.018, 0.019, 0.017), dark)
    for l in sides:
        foot = V((s * 0.734, (-0.69 if i < 2 else 0.69), 0))
        tube(
            lambda t: h
            + (foot * 0.057 + x * l * 0.026) * t
            + Z * (0.012 * sin(t * pi) - 0.031 * t * t),
            lambda t: 0.012 * (1 - t) + 0.00023,
            black,
            14,
        )
        tube(
            lambda t: h
            + (foot * 0.041 + x * l * 0.018) * t
            + Z * (0.014 + 0.004 * sin(t * pi) - 0.024 * t * t),
            lambda t: 0.0023 * (1 - t) + 0.00015,
            horn,
            10,
        )
from portrait import finish

for i in range(12):
    b.bone = f"Cinder.{i}"
    orb(root, (0.008, 0.012, 0.021), fire if i % 2 else ember, 8)
finish(body, rig, None)
body.name = "Glass furnace"
# Keep the hammer face horizontal at contact even though the antenna
# itself travels in an arc. Measure the actual underside after beveling.
floor = min(
    v.co.z
    for v in body.data.vertices
    if body.vertex_groups[v.groups[0].group].name == "Mallet.1"
)
rise = feelers[1][1].z - floor + 0.0002
print("base", rise, max(v.co.z for v in body.data.vertices))
counts = (96, 26, 84, 20, 76, 58)


def pose(name, t, p, key, beat):
    def tap(a, b, c, d):
        return beat("Attack", a / 84, b / 84, c / 84, d / 84)

    move = name == "Move"
    walk = sin(p) * move
    idle = sin(p) * (name == "Idle")
    left = tap(10, 18, 18, 26)
    right = tap(27, 35, 35, 42)
    both = tap(46, 55, 55, 69)
    lift = tap(1, 9, 10, 16) + tap(19, 25, 27, 32) + 1.53 * tap(36, 45, 46, 54)
    hit = beat("Hit", 0, 0.18, 0.19, 0.712)
    recoil = beat("Hit", 0.2, 0.62, 0.68, 1)
    salute = beat("Victory", 0.054, 0.41)
    drone = beat("Victory", 0.27, 0.46, 0.79, 0.98) * sin(8 * p)
    down = beat("Yield", 0.039, 0.62)
    fade = beat("Yield", 0.357, 0.98)
    impact = left + right + both
    shift = V(
        (
            0.021 * walk + 0.02 * (right - left),
            -0.058 * impact - 0.027 * both + 0.027 * lift + 0.058 * hit,
            0.013 * idle
            - 0.022 * walk**2
            + 0.028 * lift
            - 0.046 * impact
            - 0.028 * hit
            + 0.064 * salute
            - 0.103 * down,
        )
    )
    spin = (
        Q(Z, 0.037 * walk + 0.14 * hit + 0.043 * (right - left))
        @ Q(
            X,
            0.015 * idle
            - 0.041 * lift
            + 0.067 * impact
            + 0.09 * hit
            - 0.064 * recoil
            - 0.143 * salute
            + 0.104 * down,
        )
        @ Q(
            Y,
            0.035 * walk
            - 0.038 * idle
            + 0.076 * (left - right)
            + 0.085 * hit
            + 0.082 * down,
        )
    )
    key("Root", spin, shift)
    nod = Q(
        X,
        0.042 * idle
        + 0.044 * walk
        - 0.115 * lift
        + 0.151 * impact
        - 0.137 * hit
        - 0.069 * salute
        + 0.036 * drone
        + 0.28 * fade,
    ) @ Q(Z, 0.072 * idle + 0.038 * (right - left) + 0.138 * hit)
    key("Head", nod)
    key(
        "Abdomen",
        Q(
            X,
            0.062 * idle
            + 0.067 * walk
            + 0.139 * lift
            - 0.124 * impact
            + 0.243 * hit
            - 0.17 * fade,
        ),
    )
    key(
        "Collar",
        Q(
            X,
            0.034 * idle
            - 0.083 * lift
            + 0.038 * impact
            - 0.154 * salute
            + 0.065 * hit
            + 0.16 * fade,
        ),
    )
    for s in sides:
        k = f".{s}"
        tremor = sin(p + s * 0.7) * (move or name == "Idle")
        key(
            "Elytron" + k,
            Q(
                Y,
                -s
                * (
                    0.015
                    + 0.011 * tremor
                    + 0.134 * lift
                    + 0.564 * salute
                    + 0.084 * drone
                    + 0.139 * hit
                    + (0.142 + s * 0.092) * fade
                ),
            ),
        )
        key(
            "Jaw" + k,
            Q(
                Z,
                s
                * (
                    0.116 * tremor
                    + 0.42 * lift
                    + 0.136 * hit
                    + 0.314 * salute
                    + 0.146 * drone
                    + 0.235 * down
                ),
            ),
        )
        socket, cap = feelers[s]
        origin = root + shift + spin @ (eye - root + nod @ (socket - eye))
        world = spin @ nod
        # The two outside taps mark the edges of the narrow final double blow.
        side = left if s < 0 else right
        reach = side + both
        d = cap - socket
        x = s * (0.525 * (1 - both) + 0.169 * both) - origin.x
        z = rise - origin.z
        goal = V((x, -((d.length_squared - x * x - z * z) ** 0.5), z))
        ready = Q(
            Z,
            s
            * (
                0.142 * tremor
                + 0.266 * hit
                + 0.17 * lift
                + 0.365 * salute
                + 1.05 * down
            ),
        ) @ Q(
            X,
            0.093 * tremor
            - 0.346 * lift
            + 0.22 * recoil
            - 0.23 * salute
            + 0.194 * drone
            + 1.03 * fade,
        )
        swing = ready.slerp((world.inverted() @ d.rotation_difference(goal)), reach)
        key("Palp" + k, swing)
        head = world @ swing
        key(
            "Mallet" + k,
            Q(Y, s * (0.101 + 0.082 * tremor + 0.201 * lift + 0.19 * hit)).slerp(
                head.inverted(), reach
            ),
        )
        if reach == 1:
            print("contact", round(t * 84), s, origin + head @ d)
    for label, (a, e, w, h, i, s) in hip.items():
        phase = p + (pi if s * (-1) ** i < 0 else 0)
        stride = max(0, sin(phase)) ** 2 * move
        fore = i == 0
        target = w + V(
            (
                s * (0.026 * stride + 0.031 * down),
                0.092 * cos(phase) * move,
                0.092 * stride + fore * (0.121 * salute + 0.05 * drone),
            )
        )
        start = root + shift + spin @ (a - root)
        u = e - a
        v = w - e
        axis = target - start
        direction = axis.normalized()
        normal = (u - direction * direction.dot(u)).normalized()
        d = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        top = direction * d + normal * max(0, u.length_squared - d * d) ** 0.5
        upper = u.rotation_difference(top)
        lower = v.rotation_difference(axis - top)
        key(label, spin.inverted() @ upper)
        key(label + ".Tibia", upper.inverted() @ lower)
        key(
            label + ".Tarsus",
            lower.inverted() @ Q(X, 0.157 * stride - 0.27 * fore * salute),
        )
    for i in range(12):
        n = f"Cinder.{i}"
        start = (18, 35, 55)[i // 4]
        f = (84 * t - start) / (10 + i % 3)
        u = max(0, min(1, f)) if name == "Attack" else 0
        angle = 2.41 * i
        point = V(
            (
                (-0.525, 0.525, 0)[i // 4] + cos(angle) * 0.432 * u,
                -1.414 + sin(angle) * 0.316 * u,
                0.031 + (0.79 + 0.061 * i) * u * (1 - u),
            )
        )
        key(
            n,
            Q(X, 8 * u) @ Q(Y, angle * u) if 0 < u < 1 else Q(),
            point - root if 0 < u < 1 else V(),
        )
        bone = rig.pose.bones[n]
        bone.scale = (max(0.00001, sin(pi * u)),) * 3
        bone.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )


bake(rig, counts, pose)
