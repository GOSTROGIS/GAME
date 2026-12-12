"""Coffin Clicker. Run on the restored Enemy stage in Blender 4.3."""

import bpy, sys, random
import numpy as np
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Coffin Clicker"]
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 30704
rng = random.Random(849)
b = portrait(rig)
front = paint("Chestnut armor", src.parent / "march-concepts/coffin_clicker.webp")
back = paint("Lacquer", src.parent / "march-back-paintings/coffin_clicker-rear.webp")
for mat in (front, back):
    node = mat.node_tree.nodes.get("Principled BSDF")
    tree = mat.node_tree
    base = node.inputs["Base Color"]
    glaze = tree.nodes.new("ShaderNodeMix")
    glaze.data_type = "RGBA"
    glaze.blend_type = "MULTIPLY"
    glaze.inputs[0].default_value = 1.0
    glaze.inputs[7].default_value = (0.718, 0.493, 0.411, 1)
    tree.links.new(base.links[0].from_socket, glaze.inputs[6])
    tree.links.new(glaze.outputs[2], base)
    node.inputs["Roughness"].default_value = 0.462
    node.inputs["Specular IOR Level"].default_value = 0.211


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


nail = material("Pale brass", (0.544, 0.348, 0.197))
nail.roughness = 0.335
nail.metallic = 0.643
edge = material("Exposed brass", (0.68, 0.497, 0.292))
edge.metallic = 0.63
edge.roughness = 0.308
old = material("Tarnish", (0.134, 0.056, 0.022))
old.metallic = 0.376
black = material("Garnet", (0.022, 0.007, 0.005))
black.roughness = 0.123
ink.roughness = 0.167
hair = material("Setae", (0.087, 0.047, 0.028))
root = V((0, 0, 0.425))
eye = V((0, -0.442, 0.414))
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
joint("Head", eye, eye - Y * 0.252 - Z * 0.091, "Root")
joint("Abdomen", stern, stern + Y * 0.329, "Root")
joint("Collar", V((0, -0.162, 0.571)), V((0, -0.45, 0.523)), "Root")
for s in sides:
    k = f".{s}"
    joint(
        "Elytron" + k,
        V((0.013 * s, -0.232, 0.654)),
        V((0.013 * s, 0.165, 0.741)),
        "Root",
    )
    joint(
        "Jaw" + k, V((0.078 * s, -0.704, 0.271)), V((0.046 * s, -0.796, 0.166)), "Head"
    )
    joint(
        "Palp" + k, V((0.114 * s, -0.704, 0.298)), V((0.264 * s, -0.855, 0.243)), "Head"
    )
    joint(
        "Whisker" + k,
        V((0.264 * s, -0.855, 0.243)),
        V((0.334 * s, -1.026, 0.182)),
        "Palp" + k,
    )
    for i in range(3):
        label = f"Leg.{i}.{s}"
        a = V((s * [0.214, 0.271, 0.231][i], [-0.336, -0.082, 0.215][i], 0.301))
        e = V(
            (
                s * [0.424, 0.612, 0.531][i],
                [-0.536, -0.163, 0.377][i],
                0.396 - 0.018 * i,
            )
        )
        w = V((s * [0.523, 0.81, 0.727][i], [-0.822, -0.287, 0.618][i], 0.108))
        h = V((s * [0.578, 0.913, 0.846][i], [-0.94, -0.334, 0.72][i], 0.031))
        hip[label] = (a, e, w, h, i, s)
        joint(label, a, e, "Root")
        joint(label + ".Tibia", e, w, label)
        joint(label + ".Tarsus", w, h, label + ".Tibia")
bpy.ops.object.mode_set(mode="OBJECT")


# Radial joints and plate margins use rounded section profiles. Most of
# the metal nail is buried in its boss, leaving the struck face exposed.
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


def spike(p, d, r, m):
    lathe(
        p,
        d,
        [
            (0, r),
            (0.183 * d.length, r * 0.752),
            (0.677 * d.length, r * 0.242),
            (d.length, 0.00028),
        ],
        m,
        8,
    )


def stud(p, d):
    d = d.normalized()
    lathe(p, d, [(-0.013, 0.031), (0.005, 0.029), (0.009, 0.022), (0.011, 0.014)], old)
    lathe(
        p,
        d,
        [
            (0, 0.014),
            (0.016, 0.013),
            (0.037, 0.013),
            (0.054, 0.017),
            (0.056, 0.032),
            (0.062, 0.033),
            (0.068, 0.029),
            (0.072, 0.013),
            (0.073, 0),
        ],
        nail,
        16,
    )
    x = d.orthogonal().normalized()
    y = d.cross(x)
    ring(p + d * 0.059, x * 0.033, y * 0.033, 0.0016, edge, 17)
    ring(p + d * 0.012, x * 0.013, y * 0.013, 0.0013, old, 13)
    a = rng.random() * tau
    f = x * cos(a) + y * sin(a)
    rod(p + d * 0.072 - f * 0.017, p + d * 0.072 + f * 0.023, 0.00146, old, 4)


b.bone = "Root"


def belly(u, v):
    a = tau * u
    r = sin(pi * v) ** 0.753
    return V(
        (0.428 * r * sin(a), 0.006 - 0.524 * cos(pi * v), 0.368 + r * 0.232 * cos(a))
    )


body = cloth(
    "Thorax", belly, 58, 31, front, lambda u, v: (361 + 31 * sin(u * tau), 317 + 47 * v)
)
for i in range(6):
    t = 0.216 + 0.111 * i
    tube(lambda u: belly(u, t), 0.013, dark, 34)
for i in range(219):
    u = rng.uniform(0.215, 0.791)
    p = belly(u, rng.uniform(0.18, 0.92))
    n = V((sin(u * tau), 0, cos(u * tau)))
    bristle(
        p,
        n * rng.uniform(0.014, 0.041) + Y * 0.03 - Z * rng.uniform(0.027, 0.069),
        0.0026,
        old if i % 4 == 0 else hair,
    )


# Each elytron rises about the dorsal hinge. The lightly scalloped lip
# fits over two nested plates at the rear and a mobile collar in front.
def shell(s, u, v):
    a = pi * u
    t = (
        1.549
        - 0.483 * abs(cos(a)) ** 5
        + (0.059 * cos(13 * a) + 0.021 * sin(24 * a)) * v**4
    ) * v
    r = sin(t) * (1 + 0.009 * sin(a * 13 + t * 3) + 0.004 * sin(a * 25 + t * 7))
    return V(
        (
            s * (0.004 + 0.499 * r * sin(a)),
            0.045 - 0.609 * r * cos(a),
            0.346 + 0.437 * cos(t),
        )
    )


def scratch(fn):
    for _ in range(39):
        u, v = rng.uniform(0.042, 0.916), rng.uniform(0.31, 0.908)
        x, y = rng.uniform(-0.026, 0.044), rng.uniform(0.006, 0.072)
        tube(
            lambda t: fn(
                u + t * x + 0.0016 * sin(15 * t), v + y * t + 0.0031 * sin(9 * t)
            ),
            lambda t: 0.0017 * (1 - t) + 0.00016,
            old if rng.random() > 0.286 else horn,
            6,
        )


for s in sides:
    b.bone = f"Elytron.{s}"

    def lid(u, v):
        return shell(s, u, v)

    def patina(u, v):
        a = u * pi
        # The two paintings carry different wear around the shoulders.
        if s == 1:
            return (256 + 54 * u + 9 * sin(a) * v, 179 + 63 * v + 8 * u)
        return (252 + 129 * u - 11 * sin(a) * v, 207 + 42 * v - 11 * u)

    cloth("Elytron", lid, 94, 37, front if s == 1 else back, patina)
    cloth(
        "Elytron return",
        lambda u, v: lid(u, 1) - Z * 0.027 * v - X * (s * 0.009 * v),
        94,
        5,
        back,
        lambda u, v: (299 + 93 * u, 242 + 22 * v),
    )
    for v, r, m in [(1, 0.009, old), (0.989, 0.0043, horn), (0.963, 0.0021, old)]:
        tube(lambda u: lid(u, v), r, m, 132)
    for u in [0, 1]:
        tube(lambda v: lid(u, v), 0.0047, old, 41)
        tube(lambda v: lid(u, v) + Z * 0.0031, 0.0022, horn, 43)
    scratch(lid)
    for u, v in [
        (0.095, 0.658),
        (0.239, 0.336),
        (0.28, 0.691),
        (0.498, 0.47),
        (0.444, 0.832),
        (0.659, 0.648),
        (0.844, 0.332),
        (0.806, 0.814),
        (0.963, 0.754),
    ]:
        p = lid(u, v)
        n = p - V((0, 0.045, 0.346))
        n.y *= 0.643
        n.z *= 1.302
        stud(p, n)
# Front collar and rear armor nest like overlapping plates of a pinecone.
for west in sides:
    b.bone = "Collar" if west < 0 else "Abdomen"
    for j in range(2):

        def plate(u, v):
            a = (2 * u - 1) * 1.283
            r = 0.353 - 0.065 * j - 0.097 * v
            y = (
                0.18
                + 0.165 * j
                + v * (0.296 - 0.071 * j)
                - 0.064 * (1 - cos(a))
                + 0.01 * sin(a * 8) ** 2
            )
            z = (
                0.341
                - 0.072 * j
                + (0.36 - 0.049 * j) * cos(a)
                - 0.063 * v
                - 0.073 * v**3
                + 0.018 * cos(5 * a) * v
            )
            if west == 1:
                r = 0.427 - 0.109 * j - 0.051 * v
                y = (
                    0.389
                    + 0.161 * j
                    + (0.262 - 0.068 * j) * v
                    - 0.146 * (1 - cos(a))
                    + 0.012 * sin(5 * a) * v
                )
                z = (
                    0.388
                    - 0.115 * j
                    + (0.254 - 0.052 * j) * cos(a)
                    - 0.062 * v
                    - 0.12 * v * v
                    + 0.023 * cos(5 * a) * v
                )
            else:
                y += 0.061 - 0.023 * j
                z += 0.058
            return V((sin(a) * r, west * y, z))

        cloth(
            "Lappet",
            plate,
            52,
            21,
            back,
            lambda u, v: (
                333 + 62 * (2 * u - 1),
                218 + 41 * v + 8 * abs(2 * u - 1) + j * 29,
            ),
        )
        tube(lambda u: plate(u, 1), 0.0087, old, 63)
        tube(lambda u: plate(u, 0.993) + Z * 0.004, 0.0035, horn, 61)
        tube(lambda v: plate(0.5, v), 0.0044, old, 25)
        for sign in sides:
            tube(lambda v: plate(0.5 + 0.006 * sign, v), 0.00182, horn, 23)
        for u in [0, 1]:
            tube(lambda v: plate(u, v), 0.007, old, 23)
        scratch(plate)
b.bone = "Abdomen"
orb(stern + Y * 0.107 - Z * 0.041, (0.269, 0.235, 0.175), dark, 32)


def point(u, v):
    x = u * 2 - 1
    return V(
        (
            x * 0.176 * (1 - v**2),
            0.674 + 0.121 * v - 0.071 * x * x,
            0.406 - 0.214 * v - 0.106 * abs(x) * (1 - v),
        )
    )


cloth(
    "Terminal shield",
    point,
    34,
    12,
    back,
    lambda u, v: (311 + 57 * (2 * u - 1), 351 + 59 * v),
)
for i in (0, 0.5, 1):
    tube(lambda t: point(i, t), 0.0057, old, 18)
for j in range(86):
    a = j * 0.618033 * tau
    p = stern + V((0.243 * sin(a), 0.26 + 0.171 * abs(cos(a)), 0.07 * cos(a) - 0.036))
    bristle(p, V((0.027 * sin(a), 0.027, -rng.uniform(0.041, 0.114))), 0.005)
# Polished face mask with a raised median ridge and cupped eye sockets.
b.bone = "Head"
mask = [
    (-0.801, 0.277, 0, 0),
    (-0.772, 0.289, 0.041, 0.048),
    (-0.713, 0.317, 0.113, 0.091),
    (-0.642, 0.338, 0.144, 0.131),
    (-0.574, 0.363, 0.159, 0.135),
    (-0.494, 0.383, 0.157, 0.137),
    (-0.387, 0.381, 0.106, 0.102),
]


def casque(u, v):
    p = shaped(mask, u, v)
    aln = cos(tau * u)
    p.z += 0.027 * max(0, aln) ** 17 - 0.008 * cos(7 * tau * u)
    p.x *= 1 - 0.189 * exp(-(((v - 0.393) / 0.116) ** 2) - ((p.z - 0.336) / 0.052) ** 2)
    return p


cloth(
    "Clypeus",
    casque,
    52,
    26,
    front,
    lambda u, v: (182 + 26 * sin(tau * u), 308 - 43 * v - 9 * cos(tau * u)),
)
tube(lambda t: casque(0, t), 0.006, old, 28)
orb(V((0, -0.736, 0.251)), (0.069, 0.052, 0.037), dark, 19)
for i in range(-3, 4):
    p = V((i * 0.011, -0.781, 0.272 - 0.002 * i * i))
    spike(p, V((-0.002 * i, -0.021, -0.034)), 0.007, horn)
    tube(lambda t: p + V((i * 0.002 * t, 0.013 * t, 0.022 * t)), 0.002, old, 8)
for s in sides:
    k = f".{s}"
    b.bone = "Head"
    tube(lambda t: casque(s * (0.03 + 0.093 * sin(pi * t)), t), 0.004, horn, 24)
    n = V((s * 0.712, -0.699, 0.166)).normalized()
    side = Z.cross(n).normalized()
    up = n.cross(side)
    axes = (side, up, n)
    c = V((s * 0.108, -0.697, 0.333))
    orb(c, (0.064, 0.069, 0.034), old, 24, axes)
    ring(c + n * 0.019, side * 0.056, up * 0.059, 0.007, dark)
    orb(c + n * 0.02, (0.053, 0.056, 0.028), ink, 32, axes)
    for i in range(34):
        a = tau * i * 0.61803
        r = 0.928 * ((i + 0.23) / 34) ** 0.5
        axis = n * (1 - r * r) ** 0.5 + (cos(a) * side + sin(a) * up) * r
        p = (
            c
            + n * (0.02 + 0.027 * (1 - r * r) ** 0.5)
            + (0.052 * cos(a) * side + 0.054 * sin(a) * up) * r
        )
        x = axis.cross(up).normalized()
        orb(
            p,
            (0.007, 0.007, 0.0038),
            black if i % 5 else dark,
            7,
            (x, axis.cross(x), axis),
        )
    orb(
        c + n * 0.047 + up * 0.021 - side * 0.012, (0.008, 0.006, 0.003), glint, 9, axes
    )
    orb(c + n * 0.047 + up * 0.012 + side * 0.006, (0.003, 0.003, 0.002), horn, 9, axes)
    for i in range(12):
        p = V((s * (0.021 + i * 0.004), -0.761, 0.289 - 0.004 * i))
        bristle(p, V((s * 0.006, -0.013, -0.054)), 0.004, old)
    b.bone = "Jaw" + k

    def fang(t):
        return V(
            (
                s * (0.079 * (1 - t**3) + 0.021 * sin(pi * t)),
                -0.704 - 0.132 * t**0.694,
                0.271 - 0.133 * t + 0.016 * t**4,
            )
        )

    # Split mandibles taper into a pair of opposed hooks.
    def claw(u, t):
        t = max(0.0001, min(1, t))
        axis = (fang(t + 0.00008) - fang(t - 0.00008)).normalized()
        v = axis.cross(X).normalized()
        w = axis.cross(v)
        r = 0.034 * (1 - t) ** 0.9 + 0.0007
        return fang(t) + r * (v * cos(u * tau) + w * sin(u * tau))

    cloth(
        "Mandible",
        claw,
        16,
        24,
        front,
        lambda u, v: (197 + 8 * sin(u * tau), 378 + 41 * v),
    )
    tube(lambda t: claw(0.168 * s, t), lambda t: 0.004 * (1 - t) + 0.0002, horn, 27)
    for j in range(3):
        spike(fang(0.31 + 0.18 * j), V((-s * 0.038, 0.002, -0.005)), 0.012, old)
    b.bone = "Palp" + k
    p = V((0.114 * s, -0.704, 0.298))
    orb(p, (0.029, 0.033, 0.029), old)
    for j in range(2):
        b.bone = ("Palp" if j == 0 else "Whisker") + k
        q = V((0.264 * s, -0.855, 0.243)) if not j else V((0.334 * s, -1.026, 0.182))

        def feeler(t):
            return p.lerp(q, t) + V(
                (s * 0.009 * sin(pi * t), 0.002, 0.018 * sin(pi * t))
            )

        tube(feeler, lambda t: 0.013 - 0.006 * t, dark, 19)
        for i in range(6):
            t = i / 6
            d = feeler(t + 1 / 6) - feeler(t)
            r = 0.021 - 0.005 * j - 0.004 * t
            lathe(
                feeler(t),
                d,
                [(0, r * 0.58), (0.013, r), (0.023, r * 0.943), (0.031, r * 0.49)],
                old if i % 3 else russet,
                9,
            )
            spike(feeler(t + 0.122), V((0.014 * s, 0.001, -0.031)), 0.008, horn)
        p = q
    tube(
        lambda t: q + V((s * 0.013 * sin(pi * t), -0.056 * t, -0.067 * t * t)),
        lambda t: 0.012 * (1 - t) + 0.00031,
        black,
        15,
    )
# Three independent tripod pairs. Hind tibiae carry a brier of backward
# hooks. The toes articulate separately from the planted claws.
for label, (a, e, w, h, i, s) in hip.items():
    for j, (p, q, r0, r1) in enumerate(
        ((a, e, 0.069, 0.042), (e, w, 0.043, 0.022), (w, h, 0.022, 0.014))
    ):
        b.bone = label + ("", ".Tibia", ".Tarsus")[j]
        d = (q - p).normalized()
        x = Z.cross(d).normalized()
        y = d.cross(x)
        orb(p, (r0 * 1.06, r0 * 1.07, r0 * 1.07), dark)

        def limb(u, t):
            r = (r0 + (r1 - r0) * t) * (
                0.79 + 0.267 * sin(pi * t) + 0.079 * cos(18 * t)
            )
            return p.lerp(q, t) + r * (x * cos(tau * u) + y * sin(tau * u))

        cloth(
            "Tibia",
            limb,
            16,
            23,
            back,
            lambda u, t: (455 + 13 * sin(tau * u) + 49 * t, 378 + 78 * t),
        )
        tube(lambda t: limb(0.243, t), lambda t: 0.0035 * (1 - t) + 0.00084, horn, 16)
        for z in range((2, 5, 4)[j]):
            t = (z + 0.41) / (2, 5, 4)[j]
            r = (r0 + (r1 - r0) * t) * (0.89 + 0.272 * sin(pi * t))
            ring(
                p.lerp(q, t),
                x * r,
                y * r,
                0.0034 if j < 2 else 0.0029,
                old if z % 2 else horn,
                12,
            )
            for side in sides:
                d2 = x * side * 0.71 - y * 0.449 + d * 0.707
                if j == 2:
                    d2.z = 0
                spike(
                    p.lerp(q, t) + x * side * r * 0.756,
                    d2 * (0.033 if j == 2 else 0.069),
                    r * 0.39,
                    old if side == 1 else horn,
                )
                for _ in range(2):
                    bristle(
                        p.lerp(q, t) + x * side * r * 0.75,
                        d2 * rng.uniform(0.047, 0.083),
                        0.0018,
                    )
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
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.name = "Studded chestnut"
# A rolling beetle changes support between hooks, the folded collar and
# the crowns of the studs. Calculate the support height from actual rigid
# geometry, so the nail heads do not cut through the floor on the roll.
points = {g.name: [] for g in body.vertex_groups}
for v in body.data.vertices:
    points[body.vertex_groups[v.groups[0].group].name].append(tuple(v.co))
points = {name: np.asarray(coords) for name, coords in points.items() if coords}
joints = {
    j.name: (j.head_local.copy(), j.parent.name if j.parent else None)
    for j in rig.data.bones
}


def lowest(qs):
    world = {}

    def matrix(name):
        if name not in world:
            origin, parent = joints[name]
            r, v = matrix(parent) if parent else (Q(), V((0, 0, 0)))
            q = r @ qs[name]
            world[name] = (q, v + r @ origin - q @ origin)
        return world[name]

    lower = 1e3
    for name, coords in points.items():
        q, p = matrix(name)
        z = np.einsum("ij,j->i", coords, tuple(q.to_matrix()[2]))
        lower = min(lower, z.min() + p.z)
    return lower


def pose(action, t, p, key, beat):
    qs = {}

    def roll(a, b, c, d):
        return beat("Attack", a / 84, b / 84, c / 84, d / 84)

    idle = sin(p) * (action == "Idle")
    move = action == "Move"
    step = sin(p) * move
    alert = roll(1, 11, 15, 18)
    shake = alert * sin(p * 5)
    snap = roll(15, 18, 19, 26)
    tuck = roll(18, 26, 61, 71)
    sweep = roll(12, 20, 64, 76)
    forward = roll(23, 43, 43, 65)
    rebound = roll(42, 46, 46, 54)
    regain = roll(63, 71, 73, 82)
    hit = beat("Hit", 0, 0.153, 0.193, 0.562)
    flinch = beat("Hit", 0.139, 0.409, 0.528, 1)
    rear = beat("Victory", 0.071, 0.467)
    trill = sin(3 * p) * beat("Victory", 0.263, 0.529, 0.806, 0.958)
    down = beat("Yield", 0.126, 0.712)
    fade = beat("Yield", 0.403, 0.942)
    turn = (
        0.048 * idle
        + 0.039 * step
        - 0.091 * shake
        + 0.23 * hit
        - 0.147 * flinch
        + 0.106 * trill
        - 0.092 * down
    )
    angle = (
        0.019 * idle
        + 0.027 * step
        - 0.137 * alert
        + 0.066 * snap
        + 3.106 * forward
        + 0.137 * rebound
        - 0.087 * regain
        + 0.083 * hit
        - 0.079 * flinch
        - 0.186 * rear
        + 0.029 * down
    )
    tilt = (
        0.017 * idle
        + 0.041 * step
        + 0.037 * shake
        - 0.114 * hit
        + 0.139 * flinch
        + 0.059 * rear
        + 0.073 * down
    )
    spin = qs["Root"] = Q(Z, turn) @ Q(X, angle) @ Q(Y, tilt)
    shift = V(
        (
            0.018 * step + 0.021 * shake - 0.04 * hit + 0.062 * down,
            0.016 * idle + 0.071 * alert - 1.38 * forward + 0.084 * hit + 0.029 * down,
            0.012 * idle
            - 0.026 * step**2
            + 0.049 * alert
            - 0.037 * snap
            - 0.019 * regain
            - 0.036 * hit
            + 0.047 * rear
            - 0.043 * down,
        )
    )
    qs["Head"] = Q(
        Z,
        0.121 * idle
        - 0.071 * step
        + 0.134 * shake
        - 0.174 * hit
        + 0.135 * trill
        + 0.219 * fade,
    ) @ Q(
        X,
        0.037 * idle
        + 0.046 * step
        - 0.218 * alert
        - 0.034 * snap
        + 1.319 * tuck
        - 0.152 * regain
        + 0.057 * flinch
        - 0.112 * rear
        - 0.059 * fade,
    )
    qs["Collar"] = Q(
        X,
        0.022 * idle
        - 0.168 * alert
        + 0.134 * snap
        + 0.691 * tuck
        - 0.136 * rear
        + 0.241 * fade,
    )
    qs["Abdomen"] = Q(
        X,
        0.041 * idle
        + 0.068 * step
        - 0.081 * alert
        + 0.146 * snap
        - 0.513 * tuck
        + 0.181 * flinch
        - 0.19 * rear
        - 0.084 * down,
    )
    for s in sides:
        k = f".{s}"
        wave = sin(p + s * 0.914) * (move or action == "Idle")
        gap = (
            0.027 * idle
            + 0.036 * step
            + 0.58 * alert
            + 0.059 * shake
            - 0.054 * snap
            - 0.069 * tuck
            + 0.091 * regain
            + 0.139 * hit
            + 0.69 * rear
            + 0.141 * trill
            + 0.247 * down
            + s * 0.133 * fade
        )
        qs["Elytron" + k] = Q(Y, -s * gap) @ Q(
            Z, s * (0.131 * alert + 0.233 * rear + 0.062 * down)
        )
        qs["Jaw" + k] = Q(
            Z,
            s
            * (
                0.131 * wave
                + 0.631 * alert
                - 0.114 * snap
                - 0.126 * tuck
                + 0.214 * hit
                + 0.437 * rear
                + 0.208 * trill
                - 0.122 * down
            ),
        ) @ Q(X, 0.386 * tuck)
        qs["Palp" + k] = Q(
            Z,
            s
            * (
                0.132 * wave
                + 0.22 * alert
                + 0.12 * shake
                + 2.26 * sweep
                + 0.271 * hit
                + 0.364 * rear
                + 0.14 * trill
                + 0.227 * fade
            ),
        ) @ Q(
            X,
            -0.07
            + 0.049 * wave
            - 0.463 * alert
            - 0.167 * snap
            - 0.187 * hit
            - 0.19 * flinch
            - 0.19 * rear
            - 0.192 * down,
        )
        qs["Whisker" + k] = Q(
            X,
            0.093 * wave
            + 0.214 * alert
            - 0.19 * shake
            - 0.094 * tuck
            - 0.213 * hit
            + 0.247 * trill
            - 0.067 * fade,
        ) @ Q(
            Z,
            s
            * (
                0.119 * wave
                + 0.532 * alert
                - 0.361 * tuck
                + 0.241 * rear
                - 0.189 * down
            ),
        )
    for name, (a, e, w, h, i, s) in hip.items():
        # Alternating tripods. The lunge folds the tibiae up and over
        # the abdomen, before the front pair catch the return.
        phase = p + (pi if s * (-1) ** i < 0 else 0) + 0.118 * i
        stride = max(0, sin(phase)) ** 2 * move
        fore = i == 0
        target = w + V(
            (
                s * (0.036 * stride + 0.067 * down - 0.027 * rear),
                0.144 * cos(phase) * move + 0.056 * down + 0.095 * rear * fore,
                0.102 * stride
                + 0.072 * alert * fore
                + 0.126 * rear * fore
                + 0.044 * trill * fore,
            )
        )
        start = root + shift + spin @ (a - root)
        u = e - a
        v = w - e
        axis = target - start
        direction = axis.normalized()
        pull = direction * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= pull
        upper = V((s * 0.264, 0.03, 0.927))
        normal = (upper - direction * direction.dot(upper)).normalized()
        d = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        bend = direction * d + normal * max(0, u.length_squared - d * d) ** 0.5
        top = u.rotation_difference(bend)
        lower = v.rotation_difference(axis - bend)
        foot = Q(X, 0.193 * stride - 0.291 * rear * fore)
        folded = spin @ u.rotation_difference(V((s * 0.943, 0.29 * (1 - i), 0.038)))
        folded_lower = spin @ v.rotation_difference(
            V((-s * 0.387, 0.358 * (1 - i), -0.921))
        )
        folded_foot = spin @ (h - w).rotation_difference(
            V((-s * 0.84, 0.3 * (1 - i), 0.269))
        )
        thigh = top.slerp(folded, tuck)
        # Raise each elbow to clear the downward arc of the folding claws.
        thigh = Q((thigh @ u).cross(Z).normalized(), 0.311 * sin(pi * tuck)) @ thigh
        shank = lower.slerp(folded_lower, tuck)
        toe = foot.slerp(folded_foot, tuck)
        qs[name] = spin.inverted() @ thigh
        qs[name + ".Tibia"] = thigh.inverted() @ shank
        qs[name + ".Tarsus"] = shank.inverted() @ toe
    shift.z = 0.00023 - lowest(qs)
    for name, q in qs.items():
        key(name, q, shift if name == "Root" else V((0, 0, 0)))


bake(rig, (90, 24, 84, 18, 60, 48), pose)
