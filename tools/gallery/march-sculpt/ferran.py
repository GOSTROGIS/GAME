"""Ferran Wheal · Marriage leaves.
blender -b -t 1 -P ferran.py -- /tmp/ferran_wheal/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos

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
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(1649)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/pelt_court/ferran_wheal.png"
h.front = scale = paint("Axle smith", art)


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
black = ink("Maw", (0.008, 0.003, 0.001))
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 510, 1 - v / 765


arm = bpy.data.armatures.new("The singing axle")
rig = h.rig = bpy.data.objects.new("Ferran Wheal", arm)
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


axis = P(0, 0, 0.973)
chest = P(0, 0, 1.169)
head = P(0, 0.067, 1.908)
joint("Pelvis", axis, chest, "Root")
joint("Chest", chest, head, "Pelvis")
joint("Head", head, head + Z * 0.15, "Chest")
joint("Jaw", head + P(0, 0.11, -0.02), head + P(0, 0.28, -0.137), "Head")
arms = {}
legs = {}
digits = {}
flask = P(-0.417, 0.591, 1.422)
spout = flask + Z * 0.122
for s in sides:
    a = P(0.372 * s, 0, 1.571)
    b = P(0.491 * s, 0.068, 1.219)
    c = P(-0.493, 0.434, 1.387) if s < 0 else P(0.568, 0.199, 0.924)
    arms[s] = a, b, c
    joint(f"Arm.{s}", a, b, "Chest")
    joint(f"Forearm.{s}", b, c, f"Arm.{s}")
    joint(f"Hand.{s}", c, c + (F if s < 0 else -Z) * 0.14, f"Forearm.{s}")
    pivot = flask if s < 0 else c + P(0.003, 0.013, -0.105)
    joint(f"Grip.{s}", pivot, pivot + Z * 0.1, f"Hand.{s}")
    for i in range(5):
        d = 0.058 - 0.035 * i
        if s < 0:
            points = (
                [
                    P(-0.063, -0.073, d),
                    P(-0.067, -0.007, d),
                    P(-0.052, 0.056, d),
                    P(0.013, 0.061, d - 0.005),
                    P(0.039, 0.058, d - 0.011),
                ]
                if i < 4
                else [
                    P(-0.018, -0.088, 0.012),
                    P(0.033, -0.071, 0.056),
                    P(0.054, -0.019, 0.072),
                    P(0.044, 0.012, 0.075),
                ]
            )
        else:
            points = (
                [
                    P(0, d, -0.012),
                    P(0.008, d, -0.059),
                    P(-0.012, d, -0.118 + i * 0.008),
                    P(-0.056, d, -0.138 + i * 0.01),
                    P(-0.071, d, -0.122 + i * 0.009),
                ]
                if i < 4
                else [
                    P(-0.033, 0.055, 0.077),
                    P(-0.061, 0.089, 0.027),
                    P(-0.066, 0.092, -0.024),
                    P(-0.062, 0.073, -0.056),
                ]
            )
        points = [pivot + p for p in points]
        digits[s, i] = points
        joint(f"Finger.{s}.{i}", points[0], points[1], f"Hand.{s}")
    a = P(0.163 * s, 0, 0.942)
    b = P(0.221 * s, 0.117, 0.575)
    c = P(0.243 * s, -0.053 - 0.083 * s, 0.179)
    legs[s] = a, b, c
    joint(f"Thigh.{s}", a, b, "Pelvis")
    joint(f"Shin.{s}", b, c, f"Thigh.{s}")
    joint(f"Boot.{s}", c, c + F * 0.098, f"Shin.{s}")
    joint(f"Braid.{s}", P(s * 0.13, 0.223, 1.905), P(s * 0.152, 0.267, 1.695), "Head")
    joint(
        f"End.{s}", P(s * 0.152, 0.267, 1.695), P(s * 0.152, 0.285, 1.591), f"Braid.{s}"
    )
    joint(f"Panel.{s}", P(s * 0.161, 0.219, 1.218), P(s * 0.161, 0.243, 0.55), "Pelvis")
    joint(f"Cuff.{s}", arms[s][1], arms[s][1] + F * 0.11, f"Forearm.{s}")
joint("Chamois", P(-0.126, 0.276, 1.218), P(-0.108, 0.274, 0.951), "Pelvis")
joint("Keys", P(-0.173, 0.24, 1.203), P(-0.18, 0.248, 0.81), "Pelvis")
joint("Purse", P(-0.311, 0.079, 1.195), P(-0.34, 0.129, 1.032), "Pelvis")
joint("Bung", spout, spout + Z * 0.04, "Grip.-1")
for i in range(15):
    joint(f"Leaf.{i}", axis, axis + Z * 0.05, "Pelvis")
h.sculpt()

coat = layer("Shag", 0.747, 0.02)
horn = layer("Horn plate", 0.356, 0.053)
apron = layer("Tanned hide", 0.541, 0.017)
linen = layer("Canvas", 0.966, 0)
skin = layer("Creases", 0.576, 0)
gold = ink("Yellow edge", (0.656, 0.322, 0.064), 0.29, 0.553)
iris = ink("Ochre", (0.29, 0.087, 0.017), 0.23, 0.14, 0.25)
nose = ink("Velvet", (0.077, 0.038, 0.026), 0.367)
oil = ink("Wheel oil", (0.453, 0.139, 0.009), 0.181, 0.378, 0.321)
amber = ink("Glass", (0.552, 0.257, 0.079), 0.123, 0.235, 0.16, 0.284)
paper = ink("Banns", (0.918, 0.692, 0.323), 0.453, 0.053, 0.32)
script = ink("Vows", (0.214, 0.035, 0.005), 0.757)
flare = ink("Unspoken", (0.979, 0.549, 0.091), 0.273, 0.265, 1.73)
W = group("Head")
C = group("Chest")
B = group("Pelvis")


def sample(u, v, du=22, dv=51):
    return lambda t, r: uv(u + du * 0.5 * cos(tau * r), v - dv * (t - 0.5))


def stitch(points, r, w, m=brass, n=8, k=5):
    arc(points, r, w, m, n, k)


def loft(p, rows, w, m, box, n=16, k=24, rough=0, exp=1):
    # height, offset along the sagittal plane and two cross-section radii
    x, y, l, d = box

    def at(t, v):
        z, o, rx, ry = profile(rows, t)
        a = tau * v
        u = sin(a)
        g = cos(a)
        frill = 1 + rough * (sin(8 * a + t * 3) + 0.43 * sin(13 * a - 5 * t))
        return (
            p
            + P(
                rx * frill * u * abs(u + 0.000001) ** (exp - 1),
                o + ry * frill * g * abs(g + 0.000001) ** (exp - 1),
                z,
            ),
            w(t) if callable(w) else w,
            uv(x + u * l * 0.5, y + d * (0.5 - t)),
        )

    grid(n, k, at, m)


def lock(p, d, r, normal, w, src=(180, 118), n=6, k=5):
    side = d.cross(normal).normalized()
    bend = rf(-0.61, 0.61)

    def at(t, v):
        rad = r * path([0.41, 1, 0.859, 0.612, 0.014], t)
        off = normal * (sin(pi * t) * 0.71 * rad) + side * (r * bend * t * t)
        a = tau * v
        return (
            p + d * t + off + rad * (side * cos(a) + normal * sin(a) * 0.564),
            w,
            uv(src[0] + 7 * cos(a), src[1] + 32 * t - 12),
        )

    grid(n, k, at, coat, True)


# Nose bridge, orbital plane and chin
loft(
    head,
    [
        (-0.142, 0.129, 0.012, 0.011),
        (-0.109, 0.114, 0.101, 0.083),
        (-0.033, 0.077, 0.142, 0.136),
        (0.032, 0.05, 0.168, 0.132),
        (0.092, 0.019, 0.168, 0.136),
        (0.165, -0.011, 0.168, 0.14),
        (0.221, -0.021, 0.115, 0.134),
        (0.239, -0.021, 0.009, 0.009),
    ],
    W,
    coat,
    (261, 111, 76, 87),
    26,
    38,
    0.017,
)
loft(
    head,
    [
        (-0.113, 0.203, 0.009, 0.013),
        (-0.098, 0.206, 0.077, 0.054),
        (-0.072, 0.219, 0.08, 0.068),
        (-0.034, 0.204, 0.079, 0.077),
        (0.025, 0.161, 0.082, 0.092),
        (0.081, 0.143, 0.091, 0.043),
        (0.099, 0.142, 0.023, 0.015),
    ],
    W,
    skin,
    (278, 91, 33, 36),
    22,
    27,
    0.014,
)
muzzle = head + P(0, 0.271, -0.046)
loft(
    muzzle,
    [
        (-0.049, 0, 0.025, 0.024),
        (-0.032, 0, 0.069, 0.043),
        (-0.009, 0.008, 0.074, 0.047),
        (0.018, 0.005, 0.07, 0.046),
        (0.031, -0.004, 0.053, 0.036),
        (0.032, -0.005, 0.006, 0.009),
    ],
    W,
    nose,
    (1, 1, 0, 0),
    14,
    29,
    0.007,
    0.819,
)
arc(
    [
        muzzle + P(0, 0.055, -0.01),
        muzzle + P(0, 0.05, -0.023),
        muzzle + P(0, 0.042, -0.04),
        muzzle + P(0, 0.014, -0.071),
    ],
    0.002,
    W,
    tar,
)
J = group("Jaw")
oval(
    head + P(0, 0.201, -0.118),
    X * 0.075,
    Y * 0.074,
    Z * 0.04,
    skin,
    J,
    19,
    12,
    uv(268, 125),
)
lip = [
    head + P(x * 0.071, 0.229 + 0.048 * (1 - x * x), -0.111 + 0.006 * (1 - x * x))
    for x in (-1, -0.8, -0.5, 0, 0.5, 0.8, 1)
]
arc(lip, 0.007, J, black, 17)
arc([p - Z * 0.008 + F * 0.001 for p in lip], 0.005, J, nose, 19)
for i in range(48):
    u = rf(-1, 1)
    lock(
        head + P(0.067 * u, 0.239 + 0.032 * (1 - u * u), rf(-0.134, -0.119)),
        P(u * 0.013, rf(-0.004, 0.023), rf(-0.086, -0.047)),
        rf(0.009, 0.017),
        F,
        J,
        (280, 136),
    )
for s in sides:
    out = (s * X * 0.437 + F * 0.9).normalized()
    cross = out.cross(Z)
    nostril = muzzle + P(s * 0.042, 0.050, -0.003)
    oval(nostril, X * 0.018, Z * 0.011, Y * 0.008, black, W)
    arc(
        [
            nostril + P(s * x, d, z)
            for x, d, z in [
                (-0.013, 0.002, -0.01),
                (-0.019, 0.006, 0.001),
                (-0.011, 0.006, 0.013),
                (0.009, 0.003, 0.014),
                (0.019, -0.002, 0.002),
                (0.014, -0.002, -0.008),
            ]
        ],
        0.0042,
        W,
        nose,
        14,
    )
    eye = head + P(0.104 * s, 0.144, 0.046)
    oval(eye - out * 0.009, cross * 0.049, Z * 0.038, out * 0.024, black, W, 20, 12)
    pupil = eye + out * 0.003
    oval(pupil, cross * 0.034, Z * 0.021, out * 0.019, tar, W, 20, 12)
    oval(pupil + out * 0.018, cross * 0.016, Z * 0.015, out * 0.005, iris, W)
    oval(pupil + out * 0.022, cross * 0.014, Z * 0.006, out * 0.002, black, W)
    bead(pupil + out * 0.023 + P(-0.007, 0.001, 0.006), 0.0033, W, sun)
    for j in sides:
        lid = [
            eye
            + cross * s * 0.041 * u
            + out * 0.021 * (1 - u * u)
            + Z * (j * 0.016 * (1 - u * u) + 0.006 * u)
            for u in (-1, -0.7, -0.4, 0, 0.4, 0.7, 1)
        ]
        arc(lid, 0.0045, W, nose)
        tube(
            lambda t: path(lid, t) + j * Z * 0.009,
            lambda t: 0.005 + sin(pi * t) * (0.013 if j > 0 else 0.006),
            W,
            coat,
            14,
            8,
            sample(255, 84),
        )
        arc([p + Z * j * 0.019 - out * 0.003 for p in lid], 0.0021, W, nose)
    for j in range(8):
        lock(
            eye
            + cross * s * (0.041 - 0.009 * j)
            + Z * (0.038 - 0.002 * j)
            + out * 0.012,
            P(s * 0.024, 0.018, 0.012 + rf(0.008, 0.024)),
            0.009,
            out,
            W,
            (264, 87),
        )
    ear = head + P(0.178 * s, 0.002, 0.07)
    oval(ear, X * 0.077, Z * 0.052, Y * 0.027, coat, W, 15, 9, uv(181, 121))
    oval(ear + F * 0.022, X * 0.048, Z * 0.032, Y * 0.014, nose, W)
    ring(ear + F * 0.024, X * 0.054, Z * 0.034, 0.009, W, tar)
    ring(ear + P(s * 0.031, 0.028, -0.024), X * 0.021, Z * 0.024, 0.003, W, brass)
    for i in range(53):
        f = rf(-0.09, 0.121)
        z = rf(-0.143, 0.079)
        lock(
            head + P(s * (0.13 + rf(-0.026, 0.026)), f, z),
            P(0.056 * s, rf(-0.07, 0.052), rf(-0.184, -0.09)),
            rf(0.014, 0.042),
            X * s,
            W,
            (203, 118),
        )

    # Riveted braid with interleaving strands and a short horsehair brush
    def braid(t):
        return head + P(
            s * (0.128 + 0.024 * t + 0.031 * sin(pi * t)),
            0.148 + 0.052 * t + 0.016 * sin(pi * t),
            0.004 - 0.222 * t,
        )

    for i in range(3):

        def weave(t):
            a = 3 * t * tau + i * tau / 3
            return braid(t) + P(0.021 * cos(a), 0.015 * sin(2 * a), 0.001)

        tube(
            weave,
            lambda t: 0.019 - 0.009 * t,
            group(f"Braid.{s}"),
            horn,
            39,
            10,
            sample(220, 143, 12, 45),
        )
        tube(
            lambda t: weave(t) + F * (0.019 - 0.008 * t),
            0.0022,
            group(f"Braid.{s}"),
            coat,
            35,
            4,
            sample(225, 136),
        )
    tip = braid(1)
    b = group(f"End.{s}")
    arc([tip + Z * 0.021, tip - Z * 0.009], 0.026, b, bronze, 5, 16)
    for j in (-1, 0, 1):
        ring(tip + Z * (0.006 + 0.014 * j), X * 0.026, Y * 0.026, 0.003, b, brass, 18)
    for j in range(16):
        a = tau * j / 16
        lock(
            tip - Z * 0.009,
            P(0.024 * cos(a), 0.01 + 0.024 * sin(a), rf(-0.12, -0.076)),
            0.011,
            X * cos(a) + F * sin(a),
            b,
            (223, 146),
        )

    # The folded boss is built as a continuous flattened horn with tapering growth ridges
    def boss(t, v, extra=0):
        x, d, z, a, b = profile(
            [
                (0.006, 0.116, 0.152, 0.049, 0.062),
                (0.039, 0.119, 0.16, 0.062, 0.068),
                (0.092, 0.129, 0.147, 0.053, 0.055),
                (0.133, 0.129, 0.129, 0.045, 0.041),
                (0.165, 0.121, 0.095, 0.036, 0.031),
                (0.208, 0.118, 0.048, 0.041, 0.035),
                (0.277, 0.109, 0.017, 0.039, 0.033),
                (0.348, 0.098, 0.024, 0.029, 0.031),
                (0.389, 0.091, 0.071, 0.019, 0.021),
                (0.387, 0.087, 0.124, 0.011, 0.012),
                (0.358, 0.087, 0.161, 0.0004, 0.0005),
            ],
            t,
        )
        angle = tau * v
        bank = path(
            [0, -0.16, -0.32, -0.57, -0.96, -0.77, -0.21, 0.357, 1.19, 1.86, 2.361], t
        )
        q = 1 + 0.048 * sin(angle * 12 + 7 * t) + 0.025 * sin(187 * t + sin(4 * angle))
        return (
            head
            + P(x * s, d, z)
            + (Z * cos(bank) - s * X * sin(bank)) * cos(angle) * (a * q + extra)
            + F * sin(angle) * (b * q + extra)
        )

    grid(
        89,
        31,
        lambda t, v: (
            boss(t, v),
            W,
            uv(252 - 116 * t, 38 + 42 * ease((t - 0.26) * 4) + 8 * cos(v * tau)),
        ),
        horn,
        s < 0,
    )
    for j in range(20):
        tube(
            lambda v: boss((j + 1) * 0.041 + 0.002 * cos(tau * v * 4 + j), v, 0.0001),
            0.00117,
            W,
            horn,
            20,
            4,
            sample(158, 76, 9, 9),
        )
    for i in range(35):
        a = rf(1.09, 3.27)
        lock(
            head + P(s * 0.14 * sin(a), 0.153 * cos(a), rf(0.107, 0.229)),
            P(s * 0.054, -0.145, rf(-0.127, -0.016)),
            rf(0.018, 0.039),
            Z,
            W,
            (222, 36),
        )


# Coat and apron
def chestblend(t):
    return h.mix("Pelvis", "Chest", ease((t - 0.218) * 4.5))


loft(
    V(),
    [
        (0.818, 0, 0.176, 0.151),
        (0.963, 0, 0.321, 0.236),
        (1.15, 0, 0.311, 0.225),
        (1.246, 0, 0.318, 0.226),
        (1.384, 0, 0.345, 0.229),
        (1.525, 0, 0.375, 0.238),
        (1.614, 0, 0.347, 0.19),
        (1.705, 0.011, 0.235, 0.161),
        (1.832, 0.041, 0.176, 0.157),
        (1.954, 0.041, 0.133, 0.118),
    ],
    chestblend,
    coat,
    (195, 216, 81, 124),
    31,
    39,
    0.021,
)
for i in range(179):
    a = rf(-pi, pi)
    t = rf(0, 1)
    if cos(a) > 0.43 and t > 0.48:
        continue
    r = 0.161 + 0.17 * t
    lock(
        P(r * sin(a), (0.136 + 0.061 * t) * cos(a), 1.916 - 0.347 * t),
        P(0.626 * (0.393 - r) * sin(a), 0.085 * cos(a), rf(-0.337, -0.152)),
        rf(0.021, 0.047),
        P(sin(a), cos(a), 0),
        C,
        (121, 174),
    )
for i in range(126):
    a = rf(1.511, 4.782)
    z = rf(1.16, 1.71)
    lock(
        P(0.334 * sin(a), 0.242 * cos(a), z),
        P(0.066 * sin(a), 0.071 * cos(a), rf(-0.39, -0.179)),
        rf(0.027, 0.047),
        P(sin(a), cos(a), 0),
        C,
        (144, 193),
    )


def bib(t, v):
    width = path([0.30, 0.291, 0.218, 0.161, 0.151], t)
    f = v * 2 - 1
    return P(
        width * f,
        0.248
        - 0.139 * (width * f / 0.354) ** 2
        + 0.004 * cos(21 * v + 6 * t)
        + 0.013 * cos(t * 12 - v * 3),
        1.148 + t * 0.411 + 0.106 * t * f * f,
    )


def bibw(t):
    return h.mix("Pelvis", "Chest", ease(t * 3.2))


grid(
    24,
    29,
    lambda t, v: (
        bib(t, v),
        bibw(t),
        uv(276 + 65 * (v - 0.5), 293 - 47 * t + 4 * sin(v * 7)),
    ),
    apron,
)
for s in sides:
    v = (s + 1) / 2
    tube(lambda t: bib(t, v), 0.006, bibw, apron, 26, 6, sample(248, 267))
    tube(lambda t: bib(t, v - s * 0.028) + F * 0.002, 0.0018, bibw, bronze, 25, 4)
    strap = [
        bib(1, v),
        P(s * 0.169, 0.183, 1.691),
        P(s * 0.192, 0.087, 1.759),
        P(s * 0.186, -0.041, 1.756),
        P(s * 0.148, -0.221, 1.591),
        P(-s * 0.215, -0.263, 1.211),
    ]
    grid(
        35,
        5,
        lambda t, r: (
            path(strap, t) + X * (r - 0.5) * 0.047,
            C,
            uv(313 + r * 17, 275 - 54 * t),
        ),
        apron,
        True,
    )
    for j in sides:
        tube(lambda t: path(strap, t) + X * j * 0.021, 0.003, C, bronze, 29, 5)
    ring(bib(1, v) + F * 0.009, X * 0.019, Z * 0.023, 0.004, C, brass)
    for j in range(3):
        p = bib(0.93 - j * 0.076, v - s * 0.052) + F * 0.006
        bead(p, 0.005, C, brass)
    pivot = bib(0.756, 0.5) + F * 0.031
    stem = [
        pivot + P(s * x, 0, y)
        for x, y in [
            (0, 0),
            (0.009, 0.032),
            (0.04, 0.049),
            (0.052, 0.075),
            (0.048, 0.095),
        ]
    ]
    stitch(stem, lambda t: 0.006 - 0.004 * t, C, gold)
    stitch(
        [stem[1], stem[1] + P(0.024 * s, 0, 0.021), stem[1] + P(0.014 * s, 0, 0.044)],
        0.003,
        C,
        brass,
    )
    stitch(
        [stem[2], stem[2] + P(0.026 * s, 0, 0.014), stem[2] + P(0.027 * s, 0, 0.029)],
        0.003,
        C,
        gold,
    )
    stitch(
        [stem[1], stem[1] + P(0.021 * s, 0, 0.001), stem[1] + P(0.031 * s, 0, 0.009)],
        0.003,
        C,
        gold,
    )
bead(pivot + Z * 0.021, 0.012, C, brass)
bead(pivot + P(0, 0.011, 0.021), 0.006, C, iris)
for s in sides:

    def flap(t, v):
        a = v * 1.411
        z = (
            1.22
            - t
            * (
                0.714
                - 0.091 * v
                - 0.066 * s
                + 0.038 * cos(6 * a + 1)
                + 0.016 * sin(59 * a)
                + 0.008 * cos(179 * a)
            )
            + 0.041 * t**5 * max(0, cos(28 * a + 2 * s)) ** 11
        )
        slit = 0.077 * ease((t - 0.449) * 1.813) * (1 - v)
        return P(
            s * ((0.361 + 0.061 * t) * sin(a) + slit - 0.008),
            (0.254 + 0.078 * t) * cos(a) + 0.013 * sin(12 * a + 6 * t) + 0.026 * t,
            z,
        )

    w = group(f"Panel.{s}")
    grid(
        29,
        72,
        lambda t, v: (
            flap(t, v),
            w,
            uv((288 if s > 0 else 275) + s * 72 * v, 335 + 217 * t),
        ),
        apron,
        s > 0,
    )
    for j in range(2):
        tube(lambda t: flap(t, j), 0.006, w, apron, 26, 6, sample(236, 434))
        tube(lambda t: flap(t, 0.018 + 0.963 * j) + F * 0.003, 0.0018, w, bronze, 29, 4)
    tube(lambda t: flap(1, t), 0.004, w, apron, 95, 4, sample(229, 503))
    for i in range(39):
        p = flap(1, rf(0, 1))
        stitch(
            [p, p + P(rf(-0.013, 0.013), 0.006, rf(-0.029, -0.003))],
            0.002,
            w,
            bronze,
            3,
            4,
        )
loft(
    V(),
    [
        (1.17, 0.012, 0.332, 0.26),
        (1.176, 0.012, 0.345, 0.265),
        (1.204, 0.012, 0.347, 0.265),
        (1.246, 0.012, 0.339, 0.262),
        (1.249, 0.012, 0.317, 0.252),
    ],
    B,
    apron,
    (254, 331, 111, 14),
    12,
    36,
    0.003,
)
for z in (1.177, 1.244):
    ring(P(0, 0.012, z), X * 0.344, Y * 0.264, 0.004, B, bronze, 44)
for i in range(32):
    a = tau * i / 32
    bead(P(0.346 * sin(a), 0.012 + 0.265 * cos(a), 1.21), 0.005, B, brass)
p = P(0.079, 0.278, 1.207)
arc(
    [
        p + P(x, 0, z)
        for x, z in [
            (-0.046, 0),
            (-0.044, -0.041),
            (0.044, -0.041),
            (0.046, 0),
            (0.044, 0.041),
            (-0.044, 0.041),
            (-0.046, 0),
        ]
    ],
    0.007,
    B,
    brass,
    29,
    8,
)
stitch([p - X * 0.017, p + X * 0.049 + F * 0.004], 0.005, B, brass)
for i, z in enumerate((1.136, 1.043, 0.967)):
    ring(
        P(-0.182, 0.279, z),
        X * 0.033,
        (Z * 0.032 if i % 2 == 0 else P(0.003, 0.018, 0.032)),
        0.005,
        group("Keys"),
        brass,
    )
stitch([P(-0.176, 0.257, 1.214), P(-0.181, 0.277, 1.168)], 0.009, B, bronze)
for i in range(3):
    p = P(-0.18 + (i - 1) * 0.014, 0.289, 0.941)
    d = P((i - 1) * 0.031, 0.018, -0.163 + i * 0.021)
    stitch([p, p + d], 0.005, group("Keys"), brass)
    for j in range(2):
        stitch(
            [p + d + Z * 0.012 * j, p + d + Z * 0.012 * j + X * 0.017],
            0.005,
            group("Keys"),
            bronze,
        )


def rag(t, v):
    return P(
        -0.103 + 0.11 * (v - 0.5) + 0.022 * sin(t * 4 + v),
        0.3 + 0.018 * cos(16 * v + 3 * t) + 0.052 * t,
        1.25 - t * (0.269 + 0.077 * cos(5 * v) + 0.012 * sin(39 * v)),
    )


grid(
    20,
    19,
    lambda t, v: (rag(t, v), group("Chamois"), uv(228 + 23 * v, 314 + t * 84)),
    linen,
    True,
)
tube(lambda t: rag(1, t), 0.003, group("Chamois"), brass, 39, 4)
p = P(-0.351, 0.133, 1.032)
loft(
    p,
    [
        (-0.124, 0, 0.008, 0.012),
        (-0.102, 0, 0.086, 0.073),
        (-0.029, 0, 0.103, 0.081),
        (0.044, 0, 0.087, 0.067),
        (0.096, -0.02, 0.033, 0.026),
        (0.132, -0.02, 0.049, 0.043),
    ],
    group("Purse"),
    apron,
    (140, 389, 42, 52),
    17,
    21,
    0.052,
)
for i in range(4):
    ring(
        p + P(0, -0.021, 0.094 + 0.006 * i),
        X * 0.041,
        Y * 0.034,
        0.004,
        group("Purse"),
        bronze,
    )
stitch(
    [p + P(0, -0.017, 0.124), P(-0.306, 0.138, 1.231)], 0.013, group("Purse"), bronze
)
for i in range(51):
    x = rf(-0.13, 0.13)
    lock(
        head + P(x, rf(-0.045, 0.072), rf(0.191, 0.226)),
        P(x * 0.551, -0.17, rf(-0.103, -0.043)),
        rf(0.012, 0.036),
        Z,
        W,
        (168, 164),
    )
for s in sides:
    # Breeches with bunched cuffs, shaggy pastern and independent cloven toes
    a, b, c = legs[s]
    T = group(f"Thigh.{s}")
    S = group(f"Shin.{s}")
    H = group(f"Boot.{s}")

    def knee(t):
        return h.mix(f"Thigh.{s}", f"Shin.{s}", ease((t - 0.431) * 4.85))

    def pleats(t, v):
        u = tau * v
        r = path(
            [
                0.13,
                0.164,
                0.161,
                0.167,
                0.153,
                0.162,
                0.133,
                0.138,
                0.123,
                0.151,
                0.127,
                0.128,
                0.083,
                0.097,
                0.061,
            ],
            t,
        )
        r *= (
            1
            + 0.041 * sin(7 * u + t * 6)
            + 0.029 * cos(10 * u - 5 * t)
            + 0.021 * cos(21 * t + u)
        )
        return (
            path([a + Z * 0.019, b, b.lerp(c, 0.536)], t)
            + P(r * sin(u), r * cos(u), 0.018 * cos(u * 3 + t * 6)),
            knee(t),
            uv(145 + 27 * sin(u), 539 + 86 * t),
        )

    grid(39, 23, pleats, linen, True)
    for j in range(3):
        tube(
            lambda v: pleats(0.906 + 0.025 * j, v)[0],
            0.005,
            S,
            apron,
            28,
            5,
            sample(161, 578),
        )
    tube(
        lambda t: path([b.lerp(c, 0.349), c, c - Z * 0.093], t),
        lambda t: 0.082 + 0.027 * cos(6 * t),
        S,
        coat,
        14,
        16,
        sample(141, 688),
    )
    for i in range(69):
        t = rf(0.471, 0.966)
        r = rf(0, tau)
        out = P(sin(r), cos(r), 0)
        lock(
            b.lerp(c, t) + out * 0.056,
            out * rf(0.027, 0.067) - Z * rf(0.082, 0.139),
            rf(0.011, 0.025),
            out,
            S,
            (147, 680),
        )
    for j in sides:
        toe = c + P(0.048 * j, 0.059, 0)
        loft(
            toe,
            [
                (-0.179, 0.019, 0.051, 0.11),
                (-0.172, 0.018, 0.056, 0.116),
                (-0.132, 0.011, 0.057, 0.109),
                (-0.104, -0.011, 0.055, 0.089),
                (-0.089, -0.026, 0.044, 0.074),
                (-0.047, -0.038, 0.031, 0.045),
                (-0.021, -0.044, 0.014, 0.009),
            ],
            H,
            horn,
            (139 + 13 * j, 721, 22, 26),
            18,
            19,
            0.009,
            0.792,
        )
        for i in range(11):
            d = rf(0.041, 0.096)
            lock(
                toe + P(rf(-0.041, 0.041), 0, -0.046),
                P(0.022 * j, d, -0.075),
                0.016,
                F,
                H,
                (153, 693),
            )
    # The shoulder pelt flares over the layered work sleeve
    a, b, c = arms[s]
    A = group(f"Arm.{s}")
    L = group(f"Forearm.{s}")
    D = group(f"Hand.{s}")
    K = group(f"Cuff.{s}")
    tube(
        lambda t: a.lerp(b, t),
        lambda t: path([0.063, 0.139, 0.156, 0.147, 0.128, 0.132, 0.103], t),
        A,
        linen,
        17,
        18,
        sample(137, 217, 44, 81),
    )
    for i in range(46):
        t = rf(0, tau)
        out = P(sin(t), cos(t), 0)
        lock(
            a + out * 0.073 + Z * rf(0.036, 0.079),
            out * 0.125 + P(s * 0.072, 0, rf(-0.19, -0.068)),
            rf(0.024, 0.046),
            out,
            A,
            (135, 169),
        )
    direction = (c - b).normalized()
    x = direction.cross(Y if s > 0 else Z).normalized()
    y = direction.cross(x)
    tube(
        lambda t: b.lerp(c, t),
        lambda t: path([0.107, 0.118, 0.123, 0.098, 0.082, 0.07], t),
        L,
        coat,
        16,
        19,
        sample(386, 364, 29, 62),
    )
    tube(
        lambda t: b + direction * (0.089 * t - 0.058),
        lambda t: path([0.088, 0.13, 0.137, 0.143, 0.119], t),
        K,
        linen,
        8,
        21,
        sample(135, 222, 41, 23),
    )
    for i in range(5):

        def fold(t):
            a = tau * t
            r = 0.126 + 0.006 * sin(7 * a + i) - 0.004 * i
            return (
                b
                + direction * (0.022 * i - 0.046 + 0.016 * cos(3 * a + i * 0.512))
                + r * (x * sin(a) + y * cos(a))
            )

        tube(fold, 0.017, K, linen, 29, 9, sample(129, 234, 23, 11))
    for i in range(76):
        t = rf(0, 0.76)
        d = rf(0, tau)
        normal = x * sin(d) + y * cos(d)
        lock(
            b.lerp(c, t) + normal * (0.115 - 0.041 * t),
            direction * rf(0.07, 0.106) + normal * 0.021 - Z * 0.042,
            rf(0.012, 0.022),
            normal,
            L,
            (115, 282),
        )
    oval(c, X * 0.073, Y * 0.074, Z * 0.074, skin, D, 16, 10, uv(176, 267))
    for j in range(2):
        ring(
            c - direction * (0.021 + 0.012 * j), x * 0.077, y * 0.077, 0.006, L, bronze
        )
    if s < 0:
        oval(
            c + P(0.006, 0.082, 0.026),
            X * 0.057,
            Y * 0.091,
            Z * 0.089,
            skin,
            D,
            14,
            12,
            uv(166, 267),
        )
        oval(
            c + P(0.045, 0.06, 0.039),
            X * 0.051,
            Y * 0.073,
            Z * 0.054,
            skin,
            D,
            14,
            11,
            uv(176, 269),
        )
    else:
        oval(
            c + P(0, 0.014, -0.065),
            X * 0.053,
            Y * 0.079,
            Z * 0.09,
            skin,
            D,
            17,
            12,
            uv(405, 407),
        )
    for i in range(5):
        w = group(f"Finger.{s}.{i}")
        line = digits[s, i]
        tube(
            lambda t: path(line, t),
            lambda t: path([0.023, 0.019, 0.021, 0.017, 0.018, 0.013, 0.003], t)
            * (1.19 if i == 4 else 1),
            w,
            skin,
            22,
            10,
            sample(181, 252 + i * 4, 23, 14),
        )
        across = (line[-1] - line[-3]).normalized()
        normal = F if s < 0 else -Z
        oval(
            path(line, 0.856) + normal * 0.014,
            across * 0.016,
            normal.cross(across) * 0.012,
            normal * 0.005,
            horn,
            w,
            11,
            7,
            uv(406, 429),
        )
        for j in range(2):
            p = path(line, 0.627 + j * 0.054)
            normal = (F - s * X * 0.4).normalized() if s < 0 else (X - Z).normalized()
            side = Z if s < 0 else F
            stitch(
                [
                    p + normal * 0.013 + side * 0.012,
                    p + normal * 0.018,
                    p + normal * 0.013 - side * 0.012,
                ],
                0.001,
                w,
                nose,
                5,
                4,
            )
# Squared flask, wired neck, cork on a swivel and amber meniscus
G = group("Grip.-1")
rows = [
    (-0.084, 0, 0.002, 0.002),
    (-0.083, 0, 0.044, 0.044),
    (-0.076, 0, 0.05, 0.05),
    (-0.069, 0, 0.049, 0.049),
    (0.054, 0, 0.049, 0.049),
    (0.062, 0, 0.046, 0.046),
    (0.072, 0, 0.023, 0.023),
    (0.081, 0, 0.021, 0.021),
    (0.113, 0, 0.021, 0.021),
    (0.115, 0, 0.025, 0.025),
    (0.122, 0, 0.025, 0.025),
    (0.122, 0, 0.016, 0.016),
]
loft(flask, rows, G, amber, (1, 1, 0, 0), 41, 24, 0, 0.321)
loft(
    flask,
    [
        (-0.076, 0, 0.001, 0.001),
        (-0.075, 0, 0.041, 0.041),
        (-0.061, 0, 0.044, 0.044),
        (0.017, 0, 0.044, 0.044),
        (0.031, 0, 0.043, 0.043),
        (0.029, 0, 0.033, 0.033),
        (0.029, 0, 0.001, 0.001),
    ],
    G,
    oil,
    (1, 1, 0, 0),
    19,
    23,
    0.002,
    0.312,
)
for z in (0.087, 0.093, 0.114, 0.119):
    ring(flask + Z * z, X * 0.024, Y * 0.024, 0.003, G, gold, 19)
for j in sides:
    stitch(
        [
            flask + P(j * 0.044, 0.044, -0.069),
            flask + P(j * 0.044, 0.044, 0.051),
            flask + P(j * 0.036, 0.033, 0.065),
            flask + P(j * 0.016, 0.015, 0.092),
        ],
        0.002,
        G,
        gold,
    )
    arc(
        [flask + P(j * 0.05, 0.013, -0.076), flask + P(j * 0.05, 0.013, 0.056)],
        0.0013,
        G,
        sun,
    )
loft(
    spout,
    [
        (-0.009, 0, 0.016, 0.016),
        (0.007, 0, 0.018, 0.018),
        (0.009, 0, 0.027, 0.027),
        (0.02, 0, 0.026, 0.026),
        (0.021, 0, 0.002, 0.002),
    ],
    group("Bung"),
    horn,
    (199, 201, 13, 13),
    9,
    16,
)
ring(spout + Z * 0.014, X * 0.027, Y * 0.027, 0.002, group("Bung"), brass)
# Marriage leaves streak out of the flask on the arc of the thrown oil
for i in range(15):
    w = group(f"Leaf.{i}")
    if i == 0:
        bead(axis, 0.062, w, flare)
        for j in range(3):
            ring(axis, X * 0.073, Q(X, j * tau / 3) @ Z * 0.073, 0.006, w, oil, 19)
        continue

    def leaf(t, v):
        return axis + P(
            (v - 0.5) * 0.119,
            0.024 * sin(5 * t + 2 * v) + 0.012 * cos(3 * v),
            0.153 * (t - 0.5) + 0.007 * sin(4 * v),
        )

    grid(10, 6, lambda t, v: (leaf(t, v), w, (0, 0)), paper)
    for j in range(4):
        tube(
            lambda t: leaf(0.22 + j * 0.137 + 0.026 * sin(t * 24), 0.13 + 0.616 * t)
            + F * 0.001,
            0.002,
            w,
            script,
            12,
            4,
        )
    tube(lambda t: leaf(0.88, t), 0.005, w, flare, 8, 5)
    bead(leaf(0.25, 0.846) + F * 0.002, 0.012, w, oil)
    for j in range(3):
        p = axis + P(rf(-0.08, 0.08), rf(-0.067, 0.047), rf(0.081, 0.156))
        oval(p, 0.008 * X, 0.008 * Y, 0.026 * Z, oil, w, 7, 4)
h.finish("Axle choir")
counts = (106, 36, 84, 26, 90, 77)
launch = {}


def pose(name, t, p, key, beat):
    frame = round(
        t * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
    )

    def cast(*args):
        return beat("Attack", *(v / 84 for v in args))

    def resize(label, size):
        b = rig.pose.bones[label]
        b.scale = (max(0.0001, size),) * 3
        b.keyframe_insert("scale", frame=frame)

    breath = sin(p) * (name == "Idle")
    inspect = beat("Idle", 0.24, 0.426, 0.563, 0.861)
    step = sin(p) * (name == "Move")
    bob = sin(2 * p) * (name == "Move")
    bend = cast(0, 13, 18, 33)
    pull = cast(8, 25, 27, 36)
    flick = cast(23, 34, 37, 55)
    push = cast(28, 38, 43, 67)
    exhale = cast(42, 56, 61, 84)
    recoil = beat("Hit", 0, 0.217, 0.254, 0.782)
    recover = beat("Hit", 0.292, 0.581, 0.713, 1)
    toast = beat("Victory", 0.12, 0.418, 0.64, 0.938)
    salute = beat("Victory", 0, 0.205, 0.319, 0.786)
    sing = beat("Victory", 0.274, 0.461, 0.572, 0.723)
    yield1 = beat("Yield", 0, 0.414)
    yield2 = beat("Yield", 0.292, 0.875)
    swing = (
        0.018 * breath
        + 0.047 * step
        + 0.121 * pull
        - 0.235 * push
        + 0.14 * exhale
        - 0.25 * recoil
        + 0.247 * recover
        + 0.139 * toast
        - 0.13 * yield2
    )
    shift = P(
        0.041 * step + 0.031 * pull - 0.082 * push + 0.052 * recoil + 0.053 * yield2,
        0.011 * breath - 0.066 * pull + 0.101 * push - 0.102 * recoil - 0.082 * yield1,
        -0.009 * inspect
        - 0.036 * abs(step)
        - 0.067 * bend
        - 0.062 * push
        - 0.052 * recover
        - 0.095 * yield1
        - 0.217 * yield2,
    )
    turn = Q(
        Z,
        0.081 * step
        - 0.143 * pull
        + 0.184 * push
        - 0.164 * recoil
        + 0.095 * toast
        - 0.089 * yield1,
    ) @ Q(Y, 0.041 * step + 0.058 * recoil - 0.041 * toast + 0.071 * yield2)
    spine = Q(
        X,
        0.023 * breath
        + 0.035 * bob
        + 0.061 * bend
        - 0.149 * pull
        + 0.195 * push
        + 0.031 * exhale
        - 0.146 * recoil
        + 0.114 * recover
        - 0.101 * toast
        + 0.195 * yield1
        + 0.113 * yield2,
    ) @ Q(
        Z,
        0.091 * inspect
        - 0.161 * step
        - 0.29 * pull
        + 0.27 * push
        - 0.146 * recoil
        + 0.21 * toast
        - 0.08 * yield1,
    )
    nod = (
        Q(
            Z,
            -0.223 * inspect
            + 0.086 * step
            + 0.217 * pull
            - 0.241 * push
            - 0.154 * recoil
            - 0.178 * toast
            + 0.185 * yield1,
        )
        @ Q(
            X,
            0.049 * breath
            + 0.19 * inspect
            + 0.04 * bob
            + 0.171 * bend
            + 0.087 * pull
            - 0.106 * push
            + 0.118 * exhale
            - 0.237 * recoil
            + 0.208 * recover
            - 0.233 * sing
            + 0.173 * yield1
            + 0.199 * yield2,
        )
        @ Q(Y, 0.104 * inspect + 0.207 * recoil - 0.13 * toast + 0.128 * yield2)
    )
    key("Root")
    key("Pelvis", turn, shift)
    key("Chest", spine)
    key("Head", nod)
    key(
        "Jaw",
        Q(
            X,
            0.033 * breath
            + 0.089 * flick
            + 0.114 * recoil
            + 0.152 * sing * (1 + 0.7 * cos(10 * p))
            + 0.066 * yield1,
        ),
    )
    key("Keys", Q(X, swing) @ Q(Y, swing * 0.751))
    key("Purse", Q(X, -swing) @ Q(Y, 0.101 * pull + 0.086 * push + 0.087 * yield1))
    key(
        "Chamois",
        Q(X, -0.22 * abs(step) - 0.117 * push - 0.46 * yield1 + 0.036 * breath)
        @ Q(Y, -0.148 * step + 0.188 * push + 0.082 * recoil),
    )
    for s in sides:
        a, b, c = legs[s]
        phase = (t + 0.5 * (s < 0)) % 1
        v = min(1, phase / 0.417)
        advance = (
            0.174
            * (2 * ease(v) - 1 if phase < 0.417 else 1 - (phase - 0.417) * 2 / 0.583)
            * (name == "Move")
        )
        lift = 0.122 * sin(pi * v) * (name == "Move") + 0.122 * recoil * (s > 0)
        target = c + P(
            0.088 * s * yield1,
            advance - 0.127 * recoil * (s > 0) - 0.192 * yield1 * (s > 0),
            lift,
        )
        u, v, slide = solve(
            a, b, c, axis + shift + turn @ (a - axis), target, P(0.19 * s, 1, 0.1)
        )
        key(f"Thigh.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Boot.{s}", v.inverted() @ Q(X, 0.76 * lift))
        key(
            f"Panel.{s}",
            Q(
                X,
                -0.72 * max(0, advance)
                - 0.452 * lift
                - 0.111 * push
                - 0.084 * recoil
                - 0.454 * yield1
                - 0.172 * yield2,
            )
            @ Q(
                Y,
                -s
                * (
                    0.029 * breath
                    + 0.086 * bend
                    + 0.066 * pull
                    + 0.078 * push
                    + 0.18 * yield2
                ),
            ),
        )
        key(
            f"Braid.{s}",
            Q(X, -0.851 * nod.to_euler().x - swing - 0.269 * push - 0.117 * yield1)
            @ Q(Y, s * (0.025 * breath + 0.094 * pull + 0.104 * push + 0.215 * yield2)),
        )
        key(
            f"End.{s}",
            Q(X, swing * 0.93 - 0.165 * inspect - 0.117 * exhale - 0.273 * yield1)
            @ Q(Y, -s * 0.115 * swing),
        )
        a, b, c = arms[s]
        if s < 0:
            armq = Q(
                Y,
                0.017 * breath
                + 0.124 * pull
                - 0.203 * push
                + 0.117 * recoil
                + 0.116 * toast
                + 0.051 * yield2,
            ) @ Q(
                X,
                0.046 * breath
                - 0.172 * inspect
                - 0.119 * step
                + 0.758 * pull
                - 0.98 * flick
                - 0.297 * push
                + 0.183 * exhale
                + 0.334 * recoil
                - 0.94 * toast
                + 0.24 * yield2,
            )
            foreq = Q(
                X,
                0.066 * breath
                - 0.094 * inspect
                + 0.079 * step
                - 0.721 * pull
                + 1.365 * flick
                + 0.379 * push
                - 0.181 * recoil
                - 0.193 * sing
                + 0.621 * yield2,
            )
            hand = Q(
                X,
                0.051 * breath
                + 0.042 * step
                - 0.076 * inspect
                - 0.264 * pull
                + 0.88 * flick
                + 0.392 * push
                + 0.037 * exhale
                + 0.413 * recoil
                - 0.237 * toast
                + 0.843 * yield2,
            ) @ Q(
                Y,
                0.162 * bend
                + 0.299 * flick
                - 0.081 * recoil
                + 0.217 * toast
                - 0.244 * yield2,
            )
        else:
            armq = Q(
                Y,
                -0.069 * breath
                - 0.23 * inspect
                - 0.223 * pull
                - 0.42 * push
                - 0.44 * recoil
                - 0.618 * toast
                - 0.379 * yield2,
            ) @ Q(
                X,
                0.044 * breath
                + 0.284 * step
                - 0.25 * pull
                + 0.617 * push
                - 0.418 * recoil
                - 0.336 * salute
                - 0.23 * yield1,
            )
            foreq = Q(
                X,
                -0.096 * breath
                - 0.241 * inspect
                - 0.734 * bend
                - 0.352 * pull
                - 0.418 * recoil
                - 0.96 * salute
                - 0.17 * sing
                - 0.382 * yield2,
            ) @ Q(Z, -0.212 * salute - 0.129 * inspect + 0.066 * step)
            hand = (
                turn
                @ spine
                @ armq
                @ foreq
                @ Q(X, -0.073 * breath + 0.119 * pull - 0.19 * push - 0.282 * salute)
                @ Q(Y, 0.23 * recoil + 0.294 * yield1)
            )
        key(f"Arm.{s}", armq)
        key(f"Forearm.{s}", foreq)
        key(f"Cuff.{s}", Q(X, swing * 0.16))
        key(f"Hand.{s}", (turn @ spine @ armq @ foreq).inverted() @ hand)
        key(f"Grip.{s}")
        if s < 0:
            key(
                "Bung",
                Q(X, -2.451 * cast(15, 25, 61, 78)),
                P(0, -0.034, 0.031) * cast(15, 24, 57, 78),
            )
        for j in range(5):
            curl = (
                0.041 * breath
                + 0.046 * step
                + 0.19 * pull
                + 0.181 * recoil
                - 0.135 * push
                - 0.27 * toast
                + 0.137 * yield1
                - 0.232 * yield2
            )
            key(
                f"Finger.{s}.{j}",
                Q(
                    Y,
                    (-0.326 if j == 4 else 1)
                    * curl
                    * (1 + j * 0.13)
                    * (0.113 if s < 0 else 1),
                ),
            )
        if name == "Attack" and s < 0 and 31 <= frame <= 37:
            launch[frame] = (
                axis
                + shift
                + turn
                @ (
                    chest
                    - axis
                    + spine @ (a - chest + armq @ (b - a + foreq @ (c - b)))
                )
                + hand @ (spout - c)
            )
    # Integrate each drop from its own moving bottle lip. Detach from pelvis while airborne.
    for i in range(15):
        label = f"Leaf.{i}"
        start = 31 + i % 7
        size = cast(start, start + 3, 46 + i % 3, 55 + i % 4)
        q = Q()
        delta = V()
        if size > 0:
            u = min(1, (frame - start) / (44 - start))
            delay = max(0, (frame - 44) / 14)
            a = i * tau / 14 + (frame - 44) * 0.128
            r = (0.53 + 0.194 * delay) * (i > 0)
            end = P(r * cos(a), 2.13 + 0.21 * delay, 0.91 + r * sin(a))
            point = launch[start].lerp(end, u) + Z * (
                0.652 * u * (1 - u) - 0.09 * delay * delay
            )
            delta = turn.inverted() @ (point - axis - shift)
            q = (
                turn.inverted()
                @ Q(Y, pi / 2 - a)
                @ Q(X, 0.321 * sin(a * 3) + delay * 2.7)
            )
        key(label, q, delta)
        resize(label, size)


bake(rig, counts, pose)
