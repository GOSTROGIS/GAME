"""Tithe Sow · Grell’s last supper.
blender -b -t 1 -P tithesow.py -- /tmp/tithe_sow/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    mix,
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(1237)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/tithe_sow.png"
h.front = scale = paint("Red sow", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.641


def ink(label, col, r=0.48, m=0.0, glow=0.0, alpha=1):
    a = material(label, col)
    a.metallic = m
    a.roughness = r
    if glow or alpha < 1:
        a.use_nodes = True
        b = a.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = glow
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            a.surface_render_method = "BLENDED"
    return a


tar = ink("Bitumen", (0.017, 0.011, 0.006), 0.315)
bronze = ink("Dulled bronze", (0.161, 0.079, 0.017), 0.337, 0.611)
brass = ink("Struck brass", (0.44, 0.239, 0.056), 0.347, 0.623)
pink = ink("Tongue", (0.169, 0.063, 0.038))
black = ink("Maw", (0.008, 0.003, 0.001))
eye = ink("Cardinal eye", (0.924, 0.086, 0.018), 0.201, 0.296, 0.218)
pupil = ink("Jet", (0.001, 0.001, 0.001), 0.176)
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 830, 1 - v / 1245


arm = bpy.data.armatures.new("Guest at the table")
rig = h.rig = bpy.data.objects.new("Tithe Sow", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve


def P(x, d, z):
    return X * x + F * d + Z * z


center = P(0, -0.037, 0.798)
neck = P(0, 0.539, 0.969)
head = P(0, 0.806, 0.936)
dish = P(0, 1.17, 0.642)
hinge = P(0, 0.847, 0.703)
tail = P(0, -1.073, 1.047)
root.head = center
root.tail = center + Z * 0.178
joint("Neck", neck, head, "Root")
joint("Head", head, head + F * 0.376 - Z * 0.101, "Neck")
joint("Jaw", hinge, dish, "Head")
joint("Tray", dish, dish + F * 0.216, "Jaw")
joint("Tail", tail, tail + Y * 0.18, "Root")
sidesockets = {}
legs = {}
spoons = []
for s in sides:
    k = f".{s}"
    q = head + P(s * 0.212, 0.044, 0.179)
    joint("Ear" + k, q, q + P(s * 0.164, 0.167, -0.229), "Head")
    joint(
        "Ring" + k,
        q + P(s * 0.164, 0.167, -0.229),
        q + P(s * 0.164, 0.167, -0.303),
        "Ear" + k,
    )
    q = head + P(s * 0.171, 0.226, 0.076)
    joint("Lid" + k, q, q + X * 0.027 * s, "Head")
    cup = dish + P(s * 0.067, 0.133, -0.06)
    spoons.append(cup)
    joint("Spoon" + k, cup, cup + Y * 0.232, "Tray")
    for f in sides:
        label = ("Fore" if f < 0 else "Hind") + k
        if f < 0:
            a, b, c = (
                P(s * 0.279, 0.57, 0.779),
                P(s * 0.356, 0.363, 0.401),
                P(s * 0.377, 0.657 - 0.059 * s, 0.107),
            )
        else:
            a, b, c = (
                P(s * 0.288, -0.784, 0.749),
                P(s * 0.319, -0.534, 0.439),
                P(s * 0.349, -0.896 + 0.058 * s, 0.107),
            )
        joint(label, a, b, "Root")
        joint(label + ".Lower", b, c, label)
        joint(label + ".Foot", c, c + F * 0.089 - Z * 0.067, label + ".Lower")
        legs[label] = a, b, c, s, f
    # A fold of loose skin at each lip hinge keeps the mouth anchored
    # as the upper and lower teeth meet.
    for i in range(6):
        y = 0.719 - i * 0.23
        q = V(
            (
                s * (0.504 - 0.066 * ((i - 2.5) / 2.5) ** 2),
                y,
                0.68 + 0.022 * sin(1.91 * i) + 0.011 * cos(2.63 * i),
            )
        )
        n = f"Gueule.{i}" + k
        sidesockets[n] = q, s, i
        joint(n, q, q + Z * 0.061, "Root")
        for d in sides:
            joint(n + f".{d}", q + Z * 0.079 * d, q + Z * 0.143 * d, "Root")
h.sculpt()
rooted = group("Root")
face = group("Head")
red = layer("Erythema", 0.526, 0.036)
fold = layer("Wrinkled skin", 0.433, 0.093)
muzzle = layer("Muzzle", 0.371, 0.04)
hoof = layer("Cleats", 0.55, 0.056)
bone = layer("Ivory dish", 0.268, 0.141)
copper = layer("Soup spoons", 0.28, 0.381)
deform = ink("Cleft", (0.046, 0.006, 0.004))
blood = ink("Raw lip", (0.158, 0.031, 0.018), 0.326)
wet = ink("Saliva", (0.543, 0.291, 0.182), 0.153, 0.193, 0, 0.434)
socket = ink("Gullet", (0.009, 0.002, 0.001), 0.423)
gum = ink("Palate", (0.169, 0.031, 0.023), 0.462)
flint = ink("Tooth", (0.468, 0.294, 0.134), 0.484)
white = ink("Clouded eye", (0.619, 0.506, 0.351), 0.217, 0.153, 0.097)
pearl = ink("Iris", (0.376, 0.342, 0.286), 0.163)
scar = ink("Scar", (0.267, 0.095, 0.067), 0.512)
grit = ink("Pore", (0.076, 0.018, 0.012), 0.511)
whisk = ink("Stubble", (0.481, 0.263, 0.117), 0.616)
pewter = ink("Pewter", (0.263, 0.181, 0.116), 0.291, 0.539)
gilt = ink("Gilded edge", (0.59, 0.312, 0.077), 0.214, 0.749)
# Rounded shoulders, weight hanging below the flank. The six oral cavities
# have a shallow recess in the trunk on each side.
stations = [
    (-1.048, 0.859, 0.019, 0.026),
    (-0.851, 0.861, 0.334, 0.372),
    (-0.621, 0.869, 0.441, 0.568),
    (-0.418, 0.84, 0.479, 0.631),
    (-0.131, 0.748, 0.521, 0.561),
    (0.272, 0.726, 0.535, 0.562),
    (0.58, 0.756, 0.498, 0.515),
    (0.837, 0.819, 0.434, 0.424),
    (1.066, 0.801, 0.299, 0.339),
    (1.179, 0.802, 0.002, 0.003),
]


def tr(t, v):
    y, z, r, d = profile(stations, t)
    a = tau * v
    zz = z + d * cos(a)
    valley = (
        exp(-(((zz - 0.697) / 0.154) ** 2))
        * ease((y + 0.674) * 7)
        * ease((0.966 - y) * 7)
    )
    r -= valley * 0.079
    r += 0.007 * sin(a * 19 + 29 * t) + 0.004 * cos(27 * t + 6 * a)
    return (
        V((r * sin(a), y, zz)),
        rooted,
        uv(279 + 431 * t, 519 - 197 * cos(a) - 43 * sin(6 * t)),
    )


grid(59, 52, tr, scale)
for s in sides:
    for i in range(10):
        u = 0.146 + 0.071 * i + 0.013 * cos(i * 29)

        def crease(t):
            return tr(
                u + 0.024 * sin(pi * t + 0.48 * i) + 0.011 * cos(5 * t),
                s * (0.06 + 0.026 * cos(i * 6) + (0.079 + 0.051 * sin(i)) * t),
            )[0]

        tube(
            crease,
            lambda t: 0.009 * sin(t * pi),
            rooted,
            red,
            16,
            7,
            lambda t, v: uv(397 + 17 * cos(tau * v), 362 + 129 * t),
        )
    haunch = P(0.283 * s, -0.861, 0.742)
    oval(haunch, X * 0.147, Y * 0.262, Z * 0.315, red, rooted, 22, 12, uv(696, 457))
    for i in range(9):
        q = P(s * 0.233, 0.459 - 0.136 * i, 0.291 + 0.059 * sin(1.06 * i))
        oval(q, X * 0.089, Y * 0.113, Z * 0.062, red, rooted, 11, 7, uv(476, 741))
for i in range(161):
    t, v = rf(0.11, 0.866), rf(0.01, 0.981)
    p = tr(t, v)[0]
    bead(p, rf(0.002, 0.009), rooted, scar if i % 6 == 0 else grit, 6)
pts = [
    tail,
    tail + Y * 0.129 - Z * 0.057,
    tail + Y * 0.208 + Z * 0.067,
    tail + Y * 0.152 + Z * 0.151,
    tail + Y * 0.044 + Z * 0.136,
    tail + Y * 0.053 + Z * 0.072,
    tail + Y * 0.096 + Z * 0.054,
]
tube(
    lambda t: path(pts, t),
    lambda t: 0.044 * (1 - t * 0.809),
    group("Tail"),
    fold,
    34,
    10,
    lambda t, v: uv(758 + 8 * cos(v * tau), 421 - 24 * t),
)
for n, (q, s, i) in sidesockets.items():
    w = group(n)
    oval(q - X * s * 0.019, X * 0.032, Y * 0.076, Z * 0.104, socket, w, 15, 10)
    oval(q - X * s * 0.008 - Z * 0.072, X * 0.021, Y * 0.054, Z * 0.031, gum, w)
    for d in sides:
        name = n + f".{d}"
        lip = group(name)

        def curve(t):
            return (
                q
                + Y * ((t - 0.5) * 0.156 + 0.019 * d * sin(t * pi))
                + Z
                * (
                    d * ((0.107 + 0.009 * cos(2 * i)) * sin(pi * t) ** 0.926 + 0.005)
                    + 0.013 * sin(6 * t + i)
                )
                + X * s * (0.013 * sin(pi * t) + 0.004 * cos(t * 17))
            )

        def bind(t):
            return mix("Root", name, ease(sin(pi * t) * 1.7))

        tube(
            curve,
            lambda t: 0.02 + 0.017 * sin(pi * t) + 0.002 * sin(44 * t),
            bind,
            fold,
            18,
            9,
            lambda t, v: uv(385 + 47 * t, 573 + 13 * sin(v * tau)),
        )
        for j in range(3):
            tube(
                lambda t: curve(t)
                + X * s * (0.023 - 0.009 * j)
                + Z * d * (0.017 * j - 0.014 + 0.013 * sin(t * 18 + j)),
                0.004,
                bind,
                scar if j == 1 else blood,
                15,
                4,
            )
        for j in range(4):
            p = (
                q
                + Y * ((j - 1.5) * 0.021 + 0.011 * d)
                + Z * d * (0.087 - 0.011 * abs(j - 1.5))
                + X * 0.009 * s
            )
            oval(p, X * 0.017, Y * 0.012, Z * 0.018, flint, lip, 7, 5)
        for j in sides:
            p = curve(0.5 + 0.372 * j)
            pts = [
                p + X * 0.013 * s,
                p + Y * 0.029 * j + Z * d * 0.062,
                p + Y * 0.018 * j + Z * d * 0.118 - X * s * 0.025,
                p + Z * d * 0.191 - X * s * 0.068,
            ]
            tube(
                lambda t: path(pts, t),
                lambda t: 0.026 * (1 - t),
                rooted,
                fold,
                12,
                7,
                lambda t, v: uv(384 + 11 * cos(v * tau), 594 - 67 * d * t),
            )
            tube(
                lambda t: p
                + Y * (0.03 * t * j)
                + Z * d * t * 0.123
                - X * s * t * 0.037,
                lambda t: 0.012 * (1 - t),
                rooted,
                red,
                7,
                6,
                lambda t, v: uv(397 + 8 * sin(tau * v), 611 - 71 * t),
            )
    for j in range(2):
        p = q + X * s * 0.029 + Y * rf(-0.033, 0.033) - Z * 0.106
        tube(
            lambda t: p - Z * t * (0.059 + j * 0.047) - X * s * t * 0.032,
            lambda t: 0.003 * (1 - 0.63 * t),
            group(n + ".-1"),
            wet,
            8,
            4,
        )


# The jowls overlap the dish at its hinge, leaving the porcelain free to
# pivot. Wrinkles wrap around the snout rather than ending at its edge.
def nasal(t, v):
    d, z, r, h0 = profile(
        [
            (-0.193, -0.018, 0.261, 0.246),
            (-0.017, 0.034, 0.306, 0.298),
            (0.113, 0.026, 0.277, 0.269),
            (0.214, -0.017, 0.219, 0.196),
            (0.296, -0.024, 0.156, 0.141),
            (0.408, -0.059, 0.119, 0.111),
            (0.492, -0.071, 0.114, 0.088),
            (0.526, -0.074, 0.096, 0.076),
            (0.529, -0.074, 0.003, 0.002),
        ],
        t,
    )
    a = v * tau
    cr = 0.008 * sin(81 * t + 1.49 * cos(a)) * sin(t * pi) ** 2
    w = mix("Neck", "Head", ease(t * 6))
    return (
        head + P((r + cr) * sin(a), d, z + (h0 + cr) * cos(a)),
        w,
        uv(256 - 134 * t + 31 * sin(a), 459 + 62 * t - 72 * cos(a)),
    )


grid(68, 41, nasal, muzzle, True)
oval(
    P(0, 0.61, 0.896),
    X * 0.351,
    Y * 0.323,
    Z * 0.392,
    scale,
    mix("Root", "Neck", 0.74),
    31,
    17,
    uv(346, 394),
)
for j in range(7):
    t = 0.396 + 0.056 * j
    tube(
        lambda u: nasal(t + 0.014 * cos(u * tau), u - 0.5)[0],
        0.009,
        face,
        muzzle,
        22,
        6,
        lambda t, v: uv(172 + 14 * sin(tau * v), 473 + 28 * t),
    )
for s in sides:
    k = f".{s}"
    oval(
        head + P(s * 0.201, 0.013, -0.096),
        X * 0.131,
        Y * 0.251,
        Z * 0.261,
        red,
        face,
        21,
        18,
        uv(259, 508),
    )
    oval(
        head + P(s * 0.116, -0.011, -0.227),
        X * 0.137,
        Y * 0.211,
        Z * 0.238,
        fold,
        mix("Neck", "Head", 0.61),
        19,
        14,
        uv(236, 616),
    )
    for j in range(5):
        a = head + P(s * (0.266 + 0.012 * j), 0.112, 0.104)
        pts = [
            a,
            a + P(s * 0.046, -0.017, -0.173),
            head + P(s * (0.208 + 0.016 * j), 0.147 - 0.031 * j, -0.212),
            head + P(s * 0.118, 0.081 - 0.009 * j, -0.339),
        ]
        tube(
            lambda t: path(pts, t),
            0.022,
            face,
            fold,
            16,
            7,
            lambda t, v: uv(273 + 8 * cos(tau * v), 439 + 146 * t),
        )
    # Recessed nostrils with a thick inner and outer lip and chin whiskers.
    q = head + P(s * 0.052, 0.527, -0.071)
    x = (X - 0.267 * s * Z).normalized()
    y = (Z + 0.267 * s * X).normalized()
    oval(q, x * 0.025, F * 0.011, y * 0.036, socket, face, 17, 8)
    tube(
        lambda t: q + x * 0.031 * sin(tau * t) + y * 0.041 * cos(tau * t) + F * 0.007,
        0.011,
        face,
        muzzle,
        17,
        7,
        lambda t, v: uv(109 + 6 * sin(v * tau), 484 + 23 * t),
    )
    for i in range(41):
        q = head + P(s * rf(0.044, 0.131), rf(0.394, 0.506), rf(-0.126, -0.071))
        p = q + P(s * rf(0.012, 0.082), rf(0.027, 0.057), rf(-0.061, 0.006))
        arc(
            [q, q.lerp(p, 0.57) + Z * 0.017, p],
            lambda t: 0.0017 * (1 - t),
            face,
            whisk if i % 3 else grit,
            6,
            3,
        )
    q = head + P(s * 0.171, 0.226, 0.076)
    n = (X * s * 0.694 + F * 0.721).normalized()
    x = Z.cross(n)
    oval(q, x * 0.069, n * 0.051, Z * 0.06, deform, face, 16)
    oval(q + n * 0.038, x * 0.044, n * 0.036, Z * 0.045, white, face, 19, 10)
    oval(q + n * 0.071, x * 0.022, n * 0.007, Z * 0.021, pearl, face, 14, 7)
    bead(q + n * 0.077 + Z * 0.013 - X * 0.006, 0.007, face, sun)
    for d in sides:
        pts = [
            q - x * 0.051 + n * 0.014,
            q - x * 0.031 + n * 0.051 + Z * d * 0.023,
            q + Z * d * 0.034 + n * 0.054,
            q + x * 0.034 + Z * d * 0.024 + n * 0.047,
            q + x * 0.063 + n * 0.024,
        ]
        for j in range(3):
            tube(
                lambda t: path(pts, t) + Z * d * j * 0.021 - X * s * t * 0.003,
                lambda t: 0.018 - 0.004 * j,
                group("Lid" + k) if d > 0 and j == 0 else face,
                fold,
                16,
                7,
                lambda t, v: uv(217 + 21 * t, 414 + 7 * cos(v * tau)),
            )
    # Floppy ears with a curled leading rim, cartilage fork and bronze ring.
    ew = group("Ear" + k)
    p = head + P(s * 0.212, 0.044, 0.179)

    def auricle(t, v):
        x, d, z, r = profile(
            [
                (0, 0, 0, 0.036),
                (0.076, 0.061, 0.06, 0.076),
                (0.139, 0.097, 0.013, 0.119),
                (0.187, 0.118, -0.086, 0.126),
                (0.18, 0.149, -0.169, 0.063),
                (0.164, 0.167, -0.229, 0.008),
            ],
            t,
        )
        u = sin(tau * v)
        return (
            p
            + P(
                s * (x + 0.666 * r * u),
                d - 0.694 * r * u + 0.018 * cos(tau * v) + r * (u * u - 0.25) * 0.52,
                z + 0.011 * cos(v * tau),
            ),
            ew,
            uv(296 + 31 * u, 376 + 101 * t),
        )

    grid(26, 23, auricle, fold, s < 0)
    for v in (0.25, 0.75, 0.89):
        tube(
            lambda t: auricle(t, v)[0],
            lambda t: 0.017 - 0.009 * t,
            ew,
            red,
            21,
            6,
            lambda t, v: uv(288 + 6 * cos(tau * v), 393 + 39 * t),
        )
    ring(
        p + P(s * 0.164, 0.167, -0.252),
        X * 0.033,
        Z * 0.039,
        0.007,
        group("Ring" + k),
        gilt,
    )
    for j in range(41):
        t, u = rf(0.117, 0.54), rf(0.019, 0.123) * s
        q = nasal(t, u)[0]
        bead(q, rf(0.003, 0.007), face, scar if j % 8 == 0 else grit, 6)
# Scalloped ceramic dish with rolled gilt lip, recessed foot and two
# mismatched spoons. Each can slide and pitch in its own shallow pocket.
tray = group("Tray")


def plate(t, v):
    a = v * tau
    r, z = profile(
        [
            (0.004, -0.093),
            (0.461, -0.079),
            (0.814, -0.056),
            (0.971, 0.019),
            (1, 0.043),
            (0.992, 0.061),
            (0.941, 0.064),
            (0.859, 0.021),
            (0.669, -0.026),
            (0.391, -0.059),
            (0.004, -0.071),
        ],
        t,
    )
    e = 1 + 0.029 * r**3 * cos(16 * a)
    return (
        dish
        + P(
            0.302 * r * sin(a) * e,
            0.353 * r * cos(a) * e,
            z - 0.047 * r * cos(a) + 0.007 * r**3 * cos(16 * a),
        ),
        tray,
        uv(151 + 35 * r * sin(a), 548 + 13 * r * cos(a)),
    )


grid(34, 113, plate, bone)
for u, m, r in (
    (0.53, gilt, 0.008),
    (0.441, gilt, 0.005),
    (0.721, bronze, 0.003),
    (0.123, flint, 0.01),
):
    tube(lambda t: plate(u, t)[0], r, tray, m, 129, 6)
for j in range(16):
    a = j / 16
    for d in sides:
        arc(
            [
                plate(0.354, a)[0],
                plate(0.309, a + 0.013 * d)[0],
                plate(0.27, a + 0.011 * d)[0],
            ],
            0.003,
            tray,
            gilt,
            7,
            5,
        )
for i, s in enumerate(sides):
    cup = spoons[i] + Z * 0.039
    w = group("Spoon" + f".{s}")
    u = (Y + X * 0.326 * s).normalized()
    x = u.cross(Z)

    def spoon(t, v):
        a = v * tau
        r, z = profile(
            [
                (0.006, 0),
                (0.71, 0.009),
                (1, 0.024),
                (0.981, 0.028),
                (0.672, 0.012),
                (0.012, 0.004),
            ],
            t,
        )
        return (
            cup + (x * 0.039 * cos(a) + u * 0.061 * sin(a)) * r + Z * z,
            w,
            uv(83 + 17 * cos(a), 582 + 7 * sin(a)),
        )

    grid(13, 17, spoon, pewter)
    pts = [
        cup + u * 0.056 + Z * 0.023,
        cup + u * 0.104 + Z * 0.012,
        cup + u * 0.243 + Z * 0.038,
        cup + u * (0.283 + 0.021 * i) + Z * 0.051,
    ]
    tube(
        lambda t: path(pts, t),
        lambda t: 0.008 + 0.006 * t**3,
        w,
        copper,
        14,
        7,
        lambda t, v: uv(147 + 31 * t, 568 + 4 * sin(tau * v)),
    )
    oval(pts[-1], x * 0.016, u * 0.027, Z * 0.009, pewter, w)
    ring(pts[-1] + Z * 0.007, x * 0.01, u * 0.016, 0.002, w, gilt, 14, 5)
for label, (a, b, c, s, f) in legs.items():
    upper, lower, foot = [group(label + name) for name in ("", ".Lower", ".Foot")]
    oval(
        a,
        X * 0.184,
        Y * 0.223,
        Z * 0.279,
        fold,
        mix("Root", label, 0.551),
        18,
        16,
        uv(613, 458),
    )
    for j, (u, v, w) in enumerate([(a, b, upper), (b, c, lower)]):
        d = (v - u).normalized()
        x = d.cross(X).normalized()
        y = d.cross(x)

        def shin(t, r):
            alpha = tau * r
            size = (
                0.179
                - 0.067 * j
                - (0.076 if j == 0 else 0.039) * t
                + 0.006 * cos(17 * t)
                + 0.003 * sin(6 * alpha)
            )
            return (
                u.lerp(v, t) + (x * sin(alpha) - y * cos(alpha)) * size,
                w,
                uv(261 + 25 * cos(alpha), 714 + 93 * t),
            )

        grid(17, 19, shin, fold)
        for i in range(4):
            tube(
                lambda t: shin(0.61 + i * 0.083 + 0.021 * sin(t * tau), t)[0],
                0.007,
                w,
                red,
                17,
                5,
                lambda t, v: uv(269 + 13 * sin(tau * v), 742 + 17 * t),
            )
    oval(b, X * 0.096, Y * 0.106, Z * 0.106, red, lower, 14, 11, uv(277, 767))
    oval(c, X * 0.079, Y * 0.086, Z * 0.091, fold, foot, 15, 9, uv(257, 841))
    for side in sides:

        def cloven(t, v):
            a = tau * v
            z, r, b = profile(
                [
                    (0.0, 0.002, 0.034),
                    (0.0, 0.049, 0.043),
                    (0.024, 0.051, 0.044),
                    (0.072, 0.048, 0.036),
                    (0.101, 0.043, 0.014),
                    (0.122, 0.009, 0.009),
                ],
                t,
            )
            q = (
                c
                + Z * (max(0, z) - 0.1065)
                + X * (r * sin(a) + side * (0.036 + 0.021 * (1 - t)))
                + F * (b + 1.71 * r * cos(a))
            )
            return q, foot, uv(239 + 14 * sin(a), 899 - 21 * t)

        grid(12, 13, cloven, hoof)
        p = c + Y * 0.041 + X * 0.053 * side
        tube(
            lambda t: p + t * (Y * 0.069 - Z * 0.076),
            lambda t: 0.024 * (1 - t),
            foot,
            hoof,
            6,
            6,
            lambda t, v: uv(248 + 14 * sin(v * tau), 892 + 21 * t),
        )
h.finish("A dozen empty places")
counts = (92, 28, 80, 24, 96, 76)


def pose(name, t, p, key, beat):
    def at(*f):
        return beat("Attack", *(v / 80 for v in f))

    air = sin(p) * (name == "Idle")
    sniff = beat("Idle", 0.129, 0.307, 0.388, 0.571)
    blink = beat("Idle", 0.233, 0.256, 0.281, 0.301) + beat(
        "Idle", 0.733, 0.756, 0.778, 0.826
    )
    walk = name == "Move"
    sway = sin(p) * walk
    bob = sin(2 * p) * walk
    flinch = sum(at(i - 2, i, i, i + 3) for i in range(8, 24, 3))
    look = at(0, 11, 17, 28)
    lower = at(17, 28, 33, 40)
    rush = at(22, 39, 44, 73)
    scoop = at(33, 42, 43, 57)
    rattle = at(43, 48, 49, 59)
    shock = beat("Hit", 0, 0.176, 0.213, 0.53)
    recoil = beat("Hit", 0.177, 0.47, 0.52, 1)
    feed = beat("Victory", 0.05, 0.237, 0.359, 0.559)
    call = beat("Victory", 0.377, 0.562, 0.684, 0.817)
    chew = beat("Victory", 0.289, 0.327, 0.347, 0.383) + beat(
        "Victory", 0.608, 0.687, 0.716, 0.826
    )
    kneel = beat("Yield", 0.04, 0.469)
    fold = beat("Yield", 0.322, 0.619)
    still = beat("Yield", 0.611, 0.973)
    shift = P(
        0.026 * air
        + 0.031 * sway
        + 0.047 * look
        - 0.063 * shock
        + 0.061 * recoil
        - 0.052 * call
        - 0.086 * fold,
        0.057 * sniff
        - 0.067 * look
        + 0.823 * rush
        - 0.116 * shock
        - 0.051 * recoil
        + 0.079 * feed
        - 0.071 * call
        - 0.044 * kneel,
        0.016 * air
        - 0.033 * walk
        + 0.026 * bob
        - 0.017 * flinch
        - 0.048 * lower
        - 0.041 * rush
        + 0.026 * scoop
        - 0.103 * rattle
        - 0.069 * shock
        - 0.089 * recoil
        - 0.069 * feed
        - 0.043 * chew
        - 0.081 * kneel
        - 0.041 * fold,
    )
    bq = (
        Q(
            Z,
            0.047 * sway
            - 0.061 * look
            + 0.067 * shock
            - 0.081 * recoil
            + 0.103 * call
            + 0.043 * still,
        )
        @ Q(
            Y,
            0.031 * sway
            - 0.029 * flinch
            + 0.108 * shock
            - 0.062 * recoil
            - 0.033 * feed
            - 0.037 * fold,
        )
        @ Q(
            X,
            0.032 * bob
            + 0.056 * lower
            - 0.059 * scoop
            + 0.036 * rattle
            - 0.107 * shock
            + 0.103 * recoil
            + 0.071 * feed
            - 0.077 * call
            + 0.041 * kneel,
        )
    )
    key("Root", bq, shift)
    key(
        "Neck",
        Q(
            X,
            0.032 * air
            + 0.077 * sniff
            + 0.053 * bob
            + 0.039 * flinch
            + 0.121 * lower
            - 0.091 * scoop
            + 0.102 * rattle
            - 0.108 * shock
            + 0.126 * recoil
            + 0.161 * feed
            - 0.167 * call
            + 0.091 * kneel
            + 0.042 * still,
        )
        @ Q(
            Z,
            0.217 * sniff
            + 0.041 * sway
            - 0.213 * look
            + 0.153 * shock
            + 0.169 * call
            - 0.189 * still,
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.047 * air
            + 0.088 * sniff
            + 0.067 * bob
            + 0.043 * flinch
            - 0.084 * look
            + 0.141 * lower
            - 0.128 * scoop
            + 0.058 * rattle
            - 0.149 * shock
            + 0.118 * recoil
            + 0.156 * feed
            - 0.196 * call
            + 0.077 * chew
            + 0.047 * kneel
            + 0.078 * fold,
        )
        @ Q(
            Y,
            0.103 * sniff
            + 0.036 * sway
            - 0.135 * look
            + 0.107 * shock
            - 0.084 * feed
            + 0.076 * still,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.047
            + 0.041 * air
            + 0.084 * sniff
            + 0.037 * bob
            + 0.049 * flinch
            + 0.076 * lower
            - 0.069 * scoop
            + 0.084 * rattle
            + 0.073 * shock
            + 0.12 * recoil
            + 0.041 * feed
            + 0.157 * call
            - 0.066 * chew
            + 0.119 * kneel,
        ),
    )
    key(
        "Tray",
        Q(
            X,
            0.019 * air
            + 0.059 * sniff
            + 0.019 * bob
            + 0.059 * lower
            - 0.046 * scoop
            + 0.044 * rattle
            + 0.094 * shock
            + 0.048 * recoil
            - 0.057 * feed
            + 0.021 * chew
            - 0.109 * fold,
        )
        @ Q(Y, 0.027 * sway + 0.028 * look + 0.057 * shock),
    )
    key(
        "Tail",
        Q(
            Y,
            0.327 * air
            + 0.446 * sniff
            + 0.296 * sway
            + 0.267 * flinch
            + 0.653 * rush
            - 0.617 * rattle
            + 0.266 * shock
            - 0.513 * feed
            + 0.744 * call
            + 0.931 * fold,
        )
        @ Q(
            X,
            0.191 * bob
            + 0.199 * lower
            + 0.167 * scoop
            + 0.098 * recoil
            - 0.302 * still,
        ),
    )
    for s in sides:
        k = f".{s}"
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    -0.081 * air
                    - 0.147 * sniff
                    - 0.163 * sway
                    + 0.133 * flinch
                    - 0.274 * lower
                    + 0.163 * scoop
                    - 0.221 * rattle
                    + 0.379 * shock
                    - 0.148 * recoil
                    + 0.157 * feed
                    - 0.326 * call
                    - 0.199 * fold
                ),
            )
            @ Q(
                Z,
                s
                * (
                    0.26 * sniff
                    + 0.287 * walk
                    + 0.633 * rush
                    - 0.144 * rattle
                    - 0.077 * shock
                    + 0.232 * call
                    + 0.072 * still
                ),
            ),
        )
        key(
            "Ring" + k,
            Q(
                X,
                0.177 * air
                + 0.331 * sniff
                + 0.514 * bob
                + 0.174 * flinch
                + 0.411 * lower
                - 0.392 * scoop
                + 0.341 * rattle
                - 0.641 * shock
                + 0.42 * feed
                - 0.437 * call
                + 0.314 * still,
            ),
        )
        key(
            "Lid" + k,
            Q(
                (X * 0.721 + Y * 0.694 * s).normalized(),
                0.862 * (blink + shock + still)
                + 0.149 * sniff
                + 0.091 * sway
                + 0.142 * flinch
                + 0.196 * lower
                + 0.131 * feed,
            ),
        )
        key(
            "Spoon" + k,
            Q(
                Z,
                s
                * (
                    0.086 * air
                    + 0.111 * sniff
                    + 0.077 * bob
                    + 0.099 * flinch
                    + 0.104 * lower
                    - 0.049 * scoop
                    + 0.214 * shock
                    + 0.102 * feed
                    - 0.141 * call
                    + 0.061 * still
                ),
            ),
            P(
                0,
                0.027 * lower - 0.031 * scoop + 0.033 * recoil + 0.018 * feed,
                0.008 * sniff
                + 0.022 * walk
                + 0.013 * bob
                + 0.019 * flinch
                + 0.043 * scoop
                + 0.024 * rattle
                + 0.053 * shock
                + 0.021 * chew
                + 0.016 * fold,
            ),
        )
    for n, (q, s, i) in sidesockets.items():
        delay = i * 3
        shut = at(3 + delay, 8 + delay, 45 + delay, 55 + delay)
        ripple = sin(p + i * 0.756) * (name == "Idle" or walk)
        clamp = (
            0.069 * shut
            + 0.013 * ripple
            + 0.034 * shock
            - 0.008 * recoil
            + 0.066 * chew
            + 0.033 * fold
            + 0.031 * still
        )
        key(n, Q(), X * s * 0.009 * shut)
        b = rig.pose.bones[n]
        b.scale = (1, max(0.04, 1 - 13.74 * clamp), 1)
        b.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )
        for d in sides:
            key(
                n + f".{d}",
                Q(X, -0.097 * d * clamp),
                P(0.009 * s * shut, 0, -d * clamp),
            )
    for n, (a, b, c, s, f) in legs.items():
        j = 0 if s * f > 0 else 1
        u = (t + 0.5 * j) % 1
        v = u / 0.483
        travel = 0.171 * ((1 - 2 * ease(v)) if v < 1 else (2 * (u - 0.483) / 0.517 - 1))
        lift = 0.121 * sin(pi * v) * walk if v < 1 else 0
        go = 0
        for i in range(2):
            l = 21 + j * 5 + 10 * i
            r = 45 + j * 7 + 14 * i
            go += 0.5 * at(l, l + 5, r, r + 7)
            lift += 0.109 * (at(l, l + 2, l + 3, l + 5) + at(r, r + 3, r + 4, r + 7))
        lift += 0.116 * shock * (s < 0 and f < 0) + 0.117 * feed * (s > 0 and f > 0)
        target = c + V(
            (
                s * (0.092 * kneel + 0.037 * fold),
                travel * walk - 0.824 * go + 0.114 * kneel * f,
                lift,
            )
        )
        top, bottom, offset = solve(
            a,
            b,
            c,
            center + shift + bq @ (a - center),
            target,
            F * f + X * s * (0.278 + 0.419 * kneel),
        )
        key(n, bq.inverted() @ top, bq.inverted() @ offset)
        key(n + ".Lower", top.inverted() @ bottom)
        key(n + ".Foot", bottom.inverted() @ Q(X, 1.114 * lift))


bake(rig, counts, pose)
